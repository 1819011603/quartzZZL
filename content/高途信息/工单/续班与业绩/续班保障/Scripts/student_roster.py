#!/usr/bin/env python3
"""从学籍、订单可续标记源表、购物车实测结果和 Redis 快照生成每计划每学员一行的学员清单。
--collect 从已授权 DMS MySQL 重新取学籍。常规重跑用 --snapshot-dir 复用快照。
缺省通过青舟 get_log_v2 拉取当天的正式 cart 接口响应，--cart-since/--cart-until 可指定北京时间。
--response-export 可直接读取已授权的 PROD SLS get_log_v2 行（JSON 数组或 JSONL），
解析 cart 对 /test/renewal/debugInfo 的原始请求和成功回包。--samples 接受已归档的实测结果。
--apply 写既有表并回读，--verify 只核对现有表。默认只生成和核对本地数据。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

from preheat_sheet_import import parse_cache_value

DEFAULT_PLANS = ['18504616568160704', '18503794180227520']
HEADER = ['续班计划', '学员（user_id）', '可续标记', '前置课程', '前置班级(clazz_number)',
          '前置辅导班(subclazz_number)', '在班状态', '购物车推荐课程数', '购物车结果', '预热一致性']
CLASS_STATES = {'1': '在班', '2': '退班', '3': '待付款'}
FLAG_ENUM = (Path.home() / 'IdeaProjects/JavaProject/student-data/student-data-service/src/main/java/com/'
             'gaotu/student/data/enums/CanRenewalStatusEnum.java')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save_json(path, content):
    tmp = path.with_suffix('.partial')
    tmp.write_text(json.dumps(content, ensure_ascii=False), encoding='utf-8')
    tmp.replace(path)


def collect_snapshot(directory, plans):
    """从三个生产只读 MySQL 集群逐批取数，所有源校验成功后发布快照。"""
    sys.path.insert(0, str(Path.home() / '.local/mcp-servers'))
    from mysql_query import run_query

    def query(cluster, sql, db='gaotu'):
        result = run_query(cluster, db, sql, 'prod').get('data') or {}
        records = result.get('results') or []
        if not records or 'values' not in records[0]:
            raise RuntimeError(f'PROD {cluster} 查询失败')
        return records[0]['values']

    ids = ','.join(plans)
    pairs = query(71, 'SELECT renew_master_number,pre_course_number FROM gaotu.renew_master_course_relation '
                      f'WHERE isdel=0 AND renew_master_number IN ({ids})')
    if not pairs or {str(p) for p, _ in pairs} != set(plans):
        raise ValueError('部分续班计划缺少前置课关系')
    courses = {str(c): str(p) for p, c in pairs}
    if len(courses) != len(set((str(p), str(c)) for p, c in pairs)):
        raise ValueError('计划共享前置课，此版清单需要逐计划导出')
    names = {str(k): v for k, v in query(71, 'SELECT number,name FROM gaotu.course '
                                            f"WHERE number IN ({','.join(courses)})")}
    if set(names) != set(courses):
        raise ValueError('前置课名称缺失')
    snapshot = {'courses': {c: [p, names[c]] for c, p in courses.items()}}
    for name, cluster, table, columns, where in [
        ('roster', 71, 'subclazz_student', 'course_number,clazz_number,subclazz_number,user_id,status', 'isdel=0'),
        ('orders', 298, 'order_info', 'course_number,clazz_number,sub_clazz_number,user_id,order_status', 'order_status IN(2,7)'),
    ]:
        data = []
        for course in courses:
            predicate = f'{where} AND course_number={course}'
            size = int(query(cluster, f'SELECT COUNT(*) FROM gaotu.{table} WHERE {predicate}')[0][0])
            offset = len(data)
            last_id = 0
            while len(data) - offset < size:
                batch = query(cluster, f'SELECT id,{columns} FROM gaotu.{table} WHERE {predicate} '
                                       f'AND id>{last_id} ORDER BY id LIMIT 900')
                if not batch:
                    raise ValueError(f'{table} 分页读取不足')
                data.extend([[str(v) for v in row[1:]] for row in batch])
                last_id = int(batch[-1][0])
            if len(data) - offset != size:
                raise ValueError(f'{table} 记录数在分页期间变化')
        snapshot[name] = data
    snapshot['source_signs'] = collect_signs(snapshot['roster'], query)
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    # A single atomic file keeps a refreshed set of sources together.
    save_json(directory/'student_roster_snapshot.json', snapshot)


def collect_signs(roster, query):
    pairs = {f'{sub}-{uid}' for _, _, sub, uid, _ in roster}
    subs = sorted({sub for _, _, sub, _, _ in roster}, key=int)
    if any(not re.fullmatch(r'[0-9]+', sub) for sub in subs):
        raise ValueError('学籍中的辅导班号格式无效')
    signs = {}
    for i in range(0, len(subs), 8):
        group = ','.join(subs[i:i+8])
        table = 'gaotu_stat.performance_regular_can_renewal_sign_x'
        condition = f'subclazz_number IN ({group})'
        count = int(query(259, f'SELECT COUNT(*) FROM {table} WHERE {condition}', 'gaotu_stat')[0][0])
        offset = 0
        ids = set()
        while offset < count:
            rows = query(259, f'SELECT id,order_number,subclazz_number,user_id,can_renewal_status,'
                              f'can_renewal_term,round_idx,update_time FROM {table} WHERE {condition} '
                              f'ORDER BY subclazz_number,id LIMIT {offset},800', 'gaotu_stat')
            if not rows:
                raise ValueError('可续标记源表分页数不足')
            for row_id, order, sub, user, code, term, round_num, changed_at in rows:
                if row_id in ids:
                    raise ValueError('可续标记源表返回重复主键')
                ids.add(row_id)
                key = f'{sub}-{user}'
                if key in pairs:
                    signs.setdefault(key, []).append([str(order), int(code), str(term), int(round_num),
                                                      str(changed_at), str(row_id)])
            offset += len(rows)
        if offset != count:
            raise ValueError('可续标记源表分页时记录总数变化')
    return signs


def load_cache(folder, candidates, samples):
    cache = {}
    statuses = Counter()
    if folder is None:
        return cache, statuses
    for path in sorted(folder.glob('*.jsonl')):
        with path.open(encoding='utf-8') as source:
            for line in source:
                record = json.loads(line)
                match = re.fullmatch(r'renewal:preheat:(\d+):(\d+)', record['key'])
                if not match or match.groups() not in candidates or match.groups() in cache:
                    raise ValueError('Redis 导出的键重复或超出订单候选范围')
                key = match.groups()
                raw = record['value']
                if raw is None:
                    cache[key] = '未比对'
                    statuses['missing'] += 1
                    continue
                obj = parse_cache_value(raw)
                snapshots = [v['mergedPure'] for v in obj.values() if isinstance(v, dict) and 'mergedPure' in v]
                if len(snapshots) != 1:
                    raise ValueError('缓存缺少唯一的 mergedPure 快照')
                entries = snapshots[0]['entries'].values()
                skus = [v.get('product_sku_number', v.get('productSkuNumber')) for v in entries]
                if None in skus:
                    raise ValueError('缓存纯续条目缺少 SKU')
                statuses['hit'] += 1
                sample = samples.get(key) or {}
                cache[key] = '未比对'
                if sample.get('code') == 0 and isinstance(sample.get('v2_pure'), list):
                    expected = Counter(map(str, sample['v2_pure']))
                    equal = Counter(map(str, skus)) == expected
                    cache[key] = '一致' if equal else '不一致'
                    statuses['matched_archived' if equal else 'different_archived'] += 1
    if set(cache) != candidates:
        raise ValueError(f'Redis 导出覆盖了 {len(cache)}/{len(candidates)} 个候选键')
    return cache, statuses


def sku_count(sample, key):
    items = sample.get(key)
    count = sample.get(key + '_count')
    if count is not None and (type(count) is not int or count < 0):
        raise ValueError(f'{key}_count 应为非负整数')
    if items is None:
        return count
    if not isinstance(items, list) or (count is not None and len(items) != count):
        raise ValueError(f'{key} 明细与数量不符')
    return len(items)


def parse_sls_observation(row):
    """Match the audited request and its response within the same LogCommonFilter event."""
    if row.get('service') != 'cart-gaotu100-com' or row.get('class') != 'LogCommonFilter:73':
        return None
    message = row.get('message') or ''
    if 'response log path[/test/renewal/debugInfo]' not in message:
        return None
    decoder = json.JSONDecoder()
    try:
        req = decoder.raw_decode(message.split(', json[', 1)[1])[0]
        response = decoder.raw_decode(message.split('return[', 1)[1])[0]
    except (IndexError, ValueError):
        return None  # A truncated export has no complete response evidence.
    if not isinstance(req, dict) or not isinstance(response, dict) or response.get('code') != 0:
        return None
    trace = row.get('trace_id') or row.get('traceId')
    when = row.get('timestamp')
    d = response.get('data') or {}
    if not trace or not when or not isinstance(d, dict):
        return None
    uid, plan = str(req.get('userId')), str(req.get('renewalNumber'))
    if not uid.isdigit() or not plan.isdigit() or (str(d.get('userId')), str(d.get('renewalNumber'))) != (uid, plan):
        return None
    v2 = d.get('v2') or {}
    if v2.get('status') != 0 or not all(isinstance(v2.get(k), list) for k in ('pure','expand','purchase')):
        return None
    if sum(len(v2[k]) for k in ('pure','expand','purchase')) != v2.get('totalCount'):
        return None
    def skus(items):
        values = [str(item.get('productSkuNumber')) for item in items if isinstance(item, dict)]
        return values if len(values)==len(items) and all(value.isdigit() for value in values) else None
    pure = skus(v2['pure'])
    if pure is None:
        return None
    obs = {'plan':plan, 'user':uid, 'code':0, 'v2_pure':pure, 'v2_expand_count':len(v2['expand']),
           'v2_purchase_count':len(v2['purchase']), 'v2_total_count':v2['totalCount'],
           'observed_at':when, 'trace_id':trace, 'source':'PROD SLS LogCommonFilter:73'}
    v1 = d.get('v1') or {}
    if v1.get('status') == 0 and isinstance(v1.get('pure'), list):
        before = skus(v1['pure'])
        if before is not None:
            obs.update(v1_pure=before, same=Counter(pure)==Counter(before))
    return obs


def read_cart_logs(plans, since, until):
    """Read existing cart response audit events through the authenticated SLS connector."""
    cli = Path.home() / '.local/mcp-servers/mcpcli.py'
    # The response event contains both request and reply. Including zero-result
    # replies matters: filtering for a SKU or gradeClazzList would bias coverage.
    plan_filter = ' OR '.join(f'"{plan}"' for plan in plans)
    query = f'({plan_filter}) AND messages: response AND messages: totalCount'
    page_size = 20
    offset = 0
    previous_page = None
    while True:
        params = {'env':'prod', 'backend':'sls', 'logType':'app', 'queryStr':query,
                  'fromTimestampInSeconds':since, 'toTimestampInSeconds':until,
                  'limit':page_size, 'offset':offset}
        argv = [str(cli), 'qingzhou_observe', 'get_log_v2']
        for name, value in params.items():
            argv.extend(['-k', f'{name}={value}'])
        run = subprocess.run(argv, capture_output=True, text=True, timeout=120,
                             env={**os.environ, 'MCPCLI_MAX_BYTES':'48000000'})
        if run.returncode:
            raise RuntimeError(f'购物车审计接口读取失败，offset={offset}，退出码 {run.returncode}')
        header, separator, body = run.stdout.partition('\n')
        if not separator or not header.startswith('[窗口'):
            raise ValueError(f'购物车审计接口未返回查询窗口，offset={offset}')
        if body.startswith('命中 0 条'):
            return
        logs = json.loads(body)
        if not isinstance(logs, list) or len(logs) > page_size:
            raise ValueError('购物车审计接口未返回完整日志页')
        signature = [(v.get('trace_id'), v.get('timestamp'), v.get('class')) for v in logs]
        if logs and signature == previous_page:
            raise ValueError('购物车审计接口重复返回同一页')
        for row in logs:
            record = parse_sls_observation(row)
            if record is not None:
                yield record
        if len(logs) < page_size:
            return
        previous_page = signature
        offset += len(logs)


def cart_window(since, until):
    local_zone = ZoneInfo('Asia/Shanghai')
    def local_time(value):
        parsed = datetime.fromisoformat(value)
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=local_zone)
    end = local_time(until) if until else datetime.now(local_zone)
    start = local_time(since) if since else end.astimezone(local_zone).replace(hour=0, minute=0, second=0, microsecond=0)
    if start >= end:
        raise ValueError('购物车采集的起始时间须早于结束时间')
    return int(start.timestamp()), int(end.timestamp())


def load_observations(args, candidates):
    samples = {}
    if args.samples:
        for record in read_json(args.samples):
            key = str(record['plan']), str(record['user'])
            if key in samples or key not in candidates:
                raise ValueError('样本键重复或超出本次名单')
            samples[key] = record
    def merge(record):
        if record is None:
            return
        key = record['plan'], record['user']
        if key not in candidates:
            return
        previous = samples.get(key, {})
        if str(record['observed_at']) >= str(previous.get('observed_at', '')):
            samples[key] = record

    for path in args.response_export or []:
        with path.open(encoding='utf-8') as file:
            first = file.read(4096).lstrip()
            file.seek(0)
            rows = json.load(file) if first.startswith('[') else (json.loads(row) for row in file if row.strip())
            for row in rows:
                merge(parse_sls_observation(row))
    if args.cart_since or args.cart_until or not (args.samples or args.response_export):
        since, until = cart_window(args.cart_since, args.cart_until)
        for record in read_cart_logs(args.plan, since, until):
            merge(record)
    if not samples:
        raise ValueError('指定来源或时间窗口中没有与名单匹配的成功购物车响应，请核对窗口或传入正式响应导出')
    if getattr(args,'observations_out',None):
        save_json(args.observations_out,list(samples.values()))
    return samples


def prepare(args):
    bundle = args.snapshot_dir/'student_roster_snapshot.json'
    sources = read_json(bundle) if bundle.is_file() else {
        key: read_json(args.snapshot_dir/(key+'.json')) for key in ('courses', 'orders', 'roster')}
    courses = sources['courses']
    signs = sources.get('source_signs')
    if signs is None:
        signs = read_json(args.snapshot_dir/'source_signs.json')
    names = dict(re.findall(r'\w+\((\d+), "([^"]+)"\)', args.flag_enum.read_text()))
    names['0'] = '无判定记录'
    if {p for p, _ in courses.values()} != set(args.plan):
        raise ValueError('计划参数与快照不符')
    candidates = {(courses[c][0], u) for c, _, _, u, _ in sources['orders']}
    samples = load_observations(args, candidates)
    cache, summary = load_cache(args.redis_dir, candidates, samples)
    groups = defaultdict(lambda: defaultdict(list))
    for course, clazz, sub, uid, state in sources['roster']:
        groups[courses[course][0], uid][course, clazz].append((sub, state))
    if candidates - groups.keys():
        raise ValueError('存在无学籍对应的订单候选，需要核对两个来源')
    result = []
    for key, classes in groups.items():
        plan, uid = key
        associations = []
        for (course, clazz), relations in sorted(classes.items()):
            active = [(sub, state) for sub, state in relations if state == '1']
            for sub, state in sorted(active or relations):
                flag_key = f'{sub}-{uid}'
                statuses = {int(entry[1]) for entry in signs.get(flag_key, [])}
                chosen = sorted((statuses & {1,2,8}) or statuses)
                label = ' / '.join(f'{n}-{names.get(str(n), "状态代码")}' for n in chosen) or '源表无判定记录'
                associations.append([label, f'{courses[course][1]}（{course}）',
                                     clazz, sub, CLASS_STATES.get(state, '状态 '+state)])
        sample = samples.get(key) or {}
        count = '未采集'
        observation = '未采集'
        if sample.get('code') == 0:
            pure = sku_count(sample, 'v2_pure')
            expand = sku_count(sample, 'v2_expand')
            if pure is not None and expand is not None:
                count = str(pure + expand)
                observation = '有推荐' if pure + expand else '无推荐'
                summary['verified_cart_counts'] += 1
        evidence = cache.get(key, '未比对')
        cols = ['\n'.join(values) for values in zip(*associations)]
        result.append([plan, uid, *cols, count, observation, evidence])
    summary.update({'students':len({row[1] for row in result}), 'plan_user_rows':len(result),
                    'order_candidate_pairs':len(candidates), 'cart_observations':len(samples),
                    'dual_path_samples':sum(isinstance(s.get('v1_pure'), list) and
                                            isinstance(s.get('v2_pure'), list) for s in samples.values())})
    return result, summary


def sheet_call(args, cmd, *flags, cells=None):
    argv = ['lark-cli','sheets',cmd,'--as','user','--spreadsheet-token',args.book]
    if cmd != '+info':
        argv.extend(['--sheet-id',args.tab])
    argv.extend(flags)
    data = None
    if cells is not None:
        argv.extend(['--cells', '-'])
        data = json.dumps(cells, ensure_ascii=False)
    result = subprocess.run(argv, text=True, input=data, capture_output=True)
    if result.returncode:
        raise RuntimeError(f'表格操作失败，{cmd}，退出码 {result.returncode}')
    reply = json.loads(result.stdout)
    if not reply['ok']:
        raise RuntimeError(f'表格返回失败，{cmd}')
    return reply['data']


def sheet_rows(args, area):
    result = sheet_call(args,'+cells-get','--range',area,'--include','value','--max-chars','2000000')
    grid = result['ranges'][0]
    if result['has_more'] or grid.get('truncated'):
        raise ValueError(f'回读不完整，{area}')
    return [[str(c.get('value','')) for c in row] for row in grid['cells']]


def read_grid(args, capacity):
    data = []
    for start in range(2, capacity+1, 240):
        end = min(capacity, start+239)
        values = sheet_rows(args, f'A{start}:J{end}')
        if len(values) != end-start+1:
            raise ValueError(f'第 {start} 到 {end} 行读取不完整')
        data.extend(values)
    return data


def place_rows(grid, wanted):
    """Keep any existing learner on their row, including when resuming a partial split."""
    lookup = {(r[0],r[1]):r for r in wanted}
    if len(lookup) != len(wanted):
        raise ValueError('学籍快照存在重复计划学员键')
    slots = {}
    taken = set()
    for index, row in enumerate(grid):
        if not any(row):
            continue
        plans = row[0].splitlines()
        uid = row[1]
        keys = [(plan,uid) for plan in dict.fromkeys(plans)]
        if not keys or any(key not in lookup for key in keys):
            raise ValueError(f'第 {index+2} 行含来源以外的学员或计划')
        if len(plans) > 1:
            # A legacy row lists one plan per association; check that its class IDs
            # belong to these exact plans before replacing its multi-plan layout.
            classes = row[4].splitlines()
            if len(plans)!=len(classes) or any(
                    clazz not in lookup[plan,uid][4].splitlines() for plan,clazz in zip(plans,classes)):
                raise ValueError(f'第 {index+2} 行的旧计划和班级对应关系异常')
        if len(plans) == 1:
            rendered = lookup[keys[0]]
            if row[7].isdigit() and rendered[7] == '未采集':
                raise ValueError(f'第 {index+2} 行已有推荐数，请合并该次已归档响应后重试')
            if row[9] in ('一致','不一致') and rendered[9] == '未比对':
                raise ValueError(f'第 {index+2} 行已有比对结论，请补齐相应来源后重试')
        primary = keys[0]
        if primary in taken:
            raise ValueError(f'第 {index+2} 行与另一行的计划学员键重复')
        slots[index] = lookup[primary]
        taken.add(primary)
    free = iter(i for i in range(max(len(wanted),len(grid))) if i not in slots)
    for key in sorted(lookup.keys()-taken, key=lambda k:(k[0],int(k[1]))):
        slots[next(free)] = lookup[key]
    return slots


def check_sheet(args, wanted):
    tabs = sheet_call(args, '+info')['sheets']['sheets']
    tab = next(s for s in tabs if s['sheet_id'] == args.tab)
    capacity = tab['grid_properties']['row_count']
    if sheet_rows(args, 'A1:J1') != [HEADER]:
        raise ValueError('目标页签表头不符')
    grid = read_grid(args, capacity)
    placed = place_rows(grid, wanted)
    while capacity < len(wanted)+1:
        if not args.apply:
            raise ValueError('现有表格尚未扩展到计划学员粒度')
        n = min(len(wanted)+1-capacity, 2000)
        # Insert before the last grid row (valid even if the last row is occupied).
        sheet_call(args, '+dim-insert','--position',str(capacity),'--count',str(n))
        grid[capacity-2:capacity-2] = [['']*10 for _ in range(n)]
        capacity += n
        placed = place_rows(grid, wanted)
    for i in range(0,len(grid),180):
        before = grid[i:i+180]
        expected = [placed.get(index, ['']*10) for index in range(i,i+len(before))]
        area = f'A{i+2}:J{i+len(before)+1}'
        if before == expected:
            continue
        if not args.apply:
            raise ValueError(f'{area} 与目标计划学员粒度或数据源不符')
        refreshed = sheet_rows(args, area)
        if refreshed != before:
            raise ValueError(f'{area} 在巡检期间发生变更，请重新运行')
        data = []
        for values in expected:
            row = [{'value': item} for item in values]
            if values[7].isdigit():
                row[7]['value'] = int(values[7])
            data.append(row)
        sheet_call(args, '+cells-set', '--range', area, cells=data)
        if sheet_rows(args, area) != expected:
            raise ValueError(f'{area} 写入后回读不符')
    notes = {
        'A1': (0,'每个续班计划和学员组合占一行；同计划内的多段班级、辅导班、状态和标记按相同顺序换行。'),
        'C1': (2,'gaotu_stat.performance_regular_can_renewal_sign_x 的订单可续标记。按辅导班和学员匹配，优先展示可续状态；同优先级的多个代码并列。'),
        'H1': (7,'购物车推荐课程数取该学员在本计划当次购物车响应的纯续与扩科数量之和。完整两类数量有实测证据才填数字，加购不计入。'),
        'I1': (8,'按 H 列实测总数判断：大于 0 为有推荐，等于 0 为无推荐。未取到完整成功响应的行标为未采集。'),
        'J1': (9,'按本行续班计划和学员，对比已归档 Redis mergedPure.entries 与实时 v2 的纯续 SKU 多重集。两者齐备时标一致或不一致；缺键、无快照或缺实时纯续证据时标未比对。'),
    }
    for area,(index,note) in notes.items():
        if args.apply:
            sheet_call(args, '+cells-set', '--range', area, cells=[[{'value': HEADER[index], 'note': note}]])
        header = sheet_call(args, '+cells-get', '--range', area, '--include', 'value,comment')
        if header['ranges'][0]['cells'][0][0].get('note') != note:
            raise ValueError(f'{area} 口径备注不符')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot-dir', type=Path, required=True, help='本轮学籍、订单和可续标记源表快照目录')
    parser.add_argument('--collect', action='store_true', help='通过已授权 DMS 采集学籍、订单和可续标记源表')
    parser.add_argument('--cart-since', help='采集起始时间，ISO 时间，无偏移时按北京时间')
    parser.add_argument('--cart-until', help='采集截止时间，缺省为当前时间')
    parser.add_argument('--response-export', type=Path, action='append', help='已授权的 PROD SLS 原始日志 JSON 数组或 JSONL，可重复')
    parser.add_argument('--observations-out', type=Path, help='保存通过核验的时间、TID、SKU 和数量到本地 JSON')
    parser.add_argument('--samples', type=Path, help='受控巡检样本 JSON 数组，含 plan、user、v1_pure、v2_pure、code、same')
    parser.add_argument('--sample-label', help=argparse.SUPPRESS)  # Accept existing invocation syntax.
    parser.add_argument('--redis-dir', type=Path, help='已授权的 DMS key/value/read_at 分批 JSONL 目录')
    parser.add_argument('--plan', action='append', help='renewal_number，可重复')
    parser.add_argument('--flag-enum', type=Path, default=FLAG_ENUM, help='CanRenewalStatusEnum.java')
    parser.add_argument('--book', default='NiRCs8OVnhwGkvtPywFcEVtCnmh')
    parser.add_argument('--tab', default='a84255')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--apply', action='store_true', help='同步现有清单并分批回读 A–J')
    options.add_argument('--verify', action='store_true', help='只读核验现有清单 A–J')
    args = parser.parse_args()
    args.plan = args.plan or DEFAULT_PLANS
    if not all(re.fullmatch(r'[0-9]+', p) for p in args.plan):
        parser.error('计划号须为十进制数字')
    if args.apply and not args.redis_dir:
        parser.error('回填已归档的清单需指定 --redis-dir 以保留逐键回读证据')
    os.umask(0o077)
    if args.collect:
        collect_snapshot(args.snapshot_dir, args.plan)
    rows, summary = prepare(args)
    summary['cart_results'] = dict(Counter(row[8] for row in rows))
    summary['preheat_comparisons'] = dict(Counter(row[9] for row in rows))
    if args.apply or args.verify:
        check_sheet(args, rows)
        summary['verified_cells'] = 10*len(rows)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()
