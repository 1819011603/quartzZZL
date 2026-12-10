#!/usr/bin/env python3
"""从学籍、订单可续标记源表、购物车实测结果和 Redis 快照生成每计划每学员一行的学员清单。
--collect 从已授权 DMS MySQL 重新取学籍。常规重跑用 --snapshot-dir 复用快照。
缺省通过青舟 get_log_v2 拉取当天的正式 cart 接口响应，--cart-since/--cart-until 可指定北京时间。
--response-export 可直接读取已授权的 PROD SLS get_log_v2 行（JSON 数组或 JSONL），
解析 cart 的调试、C 端 Feign 及预热对比回包。--samples 接受已归档的实测结果。
--compare-export 读取 cart 服务端导出的生产对比回执 JSONL，每行包含 env、plan、user、
observed_at、trace_id、request 和 response。request 与 response 保留原字段；不含认证凭据。
--fill-cart-gaps 按计划与学员键补 H–L。H 数实时年级分组，K、L 取同次生产对比回包中的两段毫秒耗时。
--apply 写既有表并回读，--verify 只读核对 A–L。全量核对使用 --fill-cart-gaps --require-complete，缺少 H–L 任一实测结果时返回退出码 2。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

from preheat_sheet_import import parse_cache_value

DEFAULT_PLANS = ['18504616568160704', '18503794180227520']
HEADER = ['续班计划', '学员（user_id）', '可续标记', '前置课程', '前置班级(clazz_number)',
          '前置辅导班(subclazz_number)', '在班状态', '实时总数', '购物车结果', '预热一致性',
          '实时计算耗时', '缓存耗时']
METRIC_NOTES = {
    7: '实时购物车 gradeClazzList 的长度，每个年级分组计 1。成功空列表为 0，缺少可核实的分组证据记未采集。',
    10: '单位 ms，取生产 preheatCompare 回包的 realtimeCostMs。空白表示未取得该字段。',
    11: '单位 ms，取生产 preheatCompare 回包的 preheatCostMs，表示重新预热后读取并组装缓存路径结果的耗时。空白表示未取得该字段。',
}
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
                if not isinstance(sample.get('v2_pure'), list):
                    sample = sample.get('independent_v2') or {}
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


PREHEAT_EMPTY = '预热纯续为空，实时总数未采集'
REALTIME_EMPTY = '实时纯续为空，扩科未采集'
WITHDRAWN_EMPTY = '无推荐（本计划前置班均已退班）'
RESULT_NOTE = (
    '实时购物车的纯续与扩科都已采集时，合计大于 0 记有推荐，等于 0 记无推荐；'
    '纯续为 0 时同时注明扩科数量。本计划所有前置班均已退班且实测为 0 时记正常无推荐，跳过无推荐提醒。'
    '仅确认实时纯续为 0 时记“实时纯续为空，扩科未采集”。'
    '仅有预热日志证据时记“预热纯续为空，实时总数未采集”。后续取得完整实时结果时更新结论，保留历史证据备注。'
)


def withdrawn_plan_users(courses, roster):
    """A learner can be withdrawn from one plan and still active in another."""
    states = defaultdict(set)
    for course, _, _, user, state in roster:
        states[courses[course][0], user].add(str(state))
    return {key for key, values in states.items() if values == {'2'}}


def cart_result(pure, expand, withdrawn=False):
    if pure is None or expand is None:
        return REALTIME_EMPTY if pure == 0 else None
    if withdrawn and pure == 0 and expand == 0:
        return WITHDRAWN_EMPTY
    label = '有推荐' if pure + expand else '无推荐'
    return label + f'（纯续为空，扩科 {expand}）' if pure == 0 else label


def independent_empty_evidence(args):
    """Keep an explicit preheat-empty service event distinct from a missing Redis key."""
    path = getattr(args, 'preheat_empty_events', None) or args.snapshot_dir / 'preheat_empty_events.json'
    if not path.exists():
        if getattr(args, 'preheat_empty_events', None):
            raise FileNotFoundError(path)
        return {}
    evidence = {}
    for event in read_json(path):
        text = event.get('message', '')
        trace = event.get('trace_id')
        at = event.get('timestamp')
        if (event.get('service') != 'cart-gaotu100-com'
                or not event.get('class', '').startswith('RenewalSinglePlanDetailService:')
                or not trace or not at or f'[TID: {trace}]' not in text
                or 'renewal-preheat-thread' not in text
                or 'conditionExecute end result is empty' not in text):
            continue
        match = re.search(r'\buserId is (\d+),\s*renewalNumber is (\d+)\b', text)
        if not match or match[2] not in args.plan:
            continue
        key = (match[2], match[1])
        if at >= evidence.get(key, {}).get('observed_at', ''):
            evidence[key] = {
                'result': PREHEAT_EMPTY,
                'note': f'PROD SLS {at}，{event["class"]}，conditionExecute end result is empty，TID {trace}。'
                        '该日志只确认当次预热的纯续结果，未给出实时扩科数和购物车总数。',
                'observed_at': at, 'trace_id': trace,
            }
    return evidence


def parse_feign_cart(row):
    """Read the C-side Feign result. Its explicit effective user ID is authoritative."""
    message = row['message']
    params = re.search(r'params\[\{([^}]*)\}\]', message)
    if not params:
        return None
    fields = dict(re.findall(r'(?:^|,\s*)(\w+)=([^,} ]+)', params[1]))
    if str(fields.get('includeBCart', 'false')).lower() != 'false':
        return None
    plan, uid = fields.get('renewalNumber', ''), fields.get('userId', '')
    try:
        body = json.JSONDecoder().raw_decode(message.split('return[', 1)[1])[0]
    except (IndexError,ValueError):
        return None
    if (not plan.isdigit() or not uid.isdigit() or not isinstance(body, dict) or
            str(body.get('renewal_number')) != plan or body.get('status') != 0 or
            not isinstance(body.get('grade_clazz_list'), list)):
        return None
    counts = Counter()
    for group in body['grade_clazz_list']:
        if not isinstance(group, dict) or not isinstance(group.get('clazz_detail_d_t_o_list'), list):
            return None
        for item in group['clazz_detail_d_t_o_list']:
            if not isinstance(item, dict) or item.get('recommend_type') not in (1,2,3):
                return None
            counts[item['recommend_type']] += 1
    trace, stamp = row.get('trace_id'), row.get('timestamp')
    if not trace or not stamp:
        return None
    # Counts support H/I. Never expose these ordinary SKU lists as an independent v2 input for J.
    return {'plan':plan,'user':uid,'code':0,'v2_pure_count':counts[1],'v2_expand_count':counts[2],
            'v2_purchase_count':counts[3],'v2_total_count':sum(counts.values()),'trace_id':trace,
            'grade_count':len(body['grade_clazz_list']), 'grade_trace_id':trace, 'grade_observed_at':stamp,
            'observed_at':stamp,'source':'PROD SLS /feign/renewal/renewalCart 常规 C 端回包'}


def parse_preheat_compare(row):
    """Use only the separately computed realtimeResult and retain the archived Redis baseline for J."""
    message = row['message']
    params = re.search(r'params\[\{([^}]*)\}\]', message)
    if not params:
        return None
    fields = {}
    for field in params[1].split(','):
        name, sep, value = field.strip().partition('=')
        if not sep or name in fields:
            return None
        fields[name] = value.strip()
    try:
        reply = json.JSONDecoder().raw_decode(message.split('return[',1)[1])[0]
    except (IndexError,ValueError):
        return None
    return compare_observation(fields, reply, row.get('timestamp'), row.get('trace_id'), 'PROD SLS')


def pre_course_empty_log(stamp, trace, uid):
    """Verify the early return via the authenticated production cart application log."""
    if not isinstance(trace, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', trace):
        return None
    try:
        at = datetime.fromisoformat(str(stamp))
        if not at.tzinfo:
            at = at.replace(tzinfo=ZoneInfo('Asia/Shanghai'))
    except ValueError:
        return None
    # LogCommonFilter records the response after the business method returns.
    end = int(at.timestamp()) + 1
    query = (f'__tag__:app: "cart-gaotu100-com" AND "{trace}" '
             'AND messages: "preCourseOrderInfoDTOS-is-empty"')
    params = {'env':'prod','backend':'sls','logType':'app','queryStr':query,
              'fromTimestampInSeconds':end-121,'toTimestampInSeconds':end,'limit':100}
    command = [str(Path.home()/'.local/mcp-servers/mcpcli.py'), 'qingzhou_observe', 'get_log_v2']
    for name, value in params.items():
        command.extend(['-k', f'{name}={value}'])
    result = subprocess.run(command, capture_output=True, text=True, timeout=120,
                            env={**os.environ,'MCPCLI_MAX_BYTES':'2000000'})
    header, _, body = result.stdout.partition('\n')
    if result.returncode or not header.startswith('[窗口'):
        raise RuntimeError('可续前置订单为空的生产 SLS 佐证读取失败')
    if body.startswith('命中 0 条'):
        return None
    pattern = re.compile(r'preCourseOrderInfoDTOS-is-empty\s*,\s*userId is (\d+),\s*preCourseNumberSet is \[([0-9, ]+)\]')
    for item in json.loads(body):
        if (item.get('trace_id') != trace or item.get('service') != 'cart-gaotu100-com'
                or not re.fullmatch(r'RenewalSinglePlanDetailService:\d+', item.get('class',''))):
            continue
        match = pattern.search(item.get('message',''))
        if not match or match[1] != uid:
            continue
        seen = datetime.fromisoformat(item['timestamp'])
        if not seen.tzinfo:
            seen = seen.replace(tzinfo=ZoneInfo('Asia/Shanghai'))
        if 0 <= (at - seen).total_seconds() <= 120:
            return {'trace_id':trace, 'observed_at':item['timestamp'], 'class':item['class'],
                    'marker':'preCourseOrderInfoDTOS-is-empty'}
    return None


def compare_observation(fields, reply, stamp, trace, source):
    if str(fields.get('includeBCart', False)).lower() != 'false' or fields.get('sellerId'):
        return None
    if not isinstance(reply, dict) or reply.get('status', 0) != 0 or reply.get('code') != 0:
        return None
    data = reply.get('data')
    if not isinstance(data, dict) or data.get('realtimePath') != 'C 端同结构（强制跳过预热缓存，现网口径）':
        return None
    plan = str(data.get('renewalNumber', ''))
    uid = str(data.get('userId', ''))
    if not uid.isdigit() or not plan.isdigit() or str(fields.get('renewalNumber')) != plan:
        return None
    if str(fields.get('appointUserId',uid)) != uid:
        return None
    cart = data.get('realtimeResult')
    if (not stamp or not trace or not isinstance(cart, dict) or type(cart.get('status')) is not int
            or cart['status'] != 0 or str(cart.get('renewalNumber')) != plan):
        return None
    empty_log = None
    if 'gradeClazzList' in cart:
        grades = cart['gradeClazzList']
        if not isinstance(grades, list):
            return None
    else:
        # A success status by itself cannot explain a missing list. Only the known
        # basic DTO and an independently observed matching early return count as zero.
        if set(cart) - {'renewalNumber','renewalStartTime','renewalEndTime','imageUrl','status'}:
            return None
        empty_log = pre_course_empty_log(stamp, trace, uid)
        if not empty_log:
            return None
        grades = []
    pure = []
    counts = Counter()
    for grade in grades:
        if not isinstance(grade, dict) or not isinstance(grade.get('clazzDetailDTOList'), list):
            return None
        for item in grade['clazzDetailDTOList']:
            if not isinstance(item, dict) or type(item.get('recommendType')) is not int:
                return None
            kind = item['recommendType']
            if kind not in (1,2,3):
                return None
            counts[kind] += 1
            if kind == 1:
                sku = str(item.get('productSkuNumber', ''))
                if not sku.isdigit():
                    return None
                pure.append(sku)
    if not stamp or not trace:
        return None
    obs = {'plan':plan,'user':uid,'code':0,'v2_pure':pure,'v2_expand_count':counts[2],
            'v2_purchase_count':counts[3],'v2_total_count':sum(counts.values()),
            'observed_at':stamp,'trace_id':trace,
            'source':source+' /web/renewal/preheatCompare 强制跳过缓存的 realtimeResult'}
    obs.update(grade_count=len(grades), grade_trace_id=trace, grade_observed_at=stamp)
    for wire_key, field in (('realtimeCostMs','realtime_cost_ms'), ('preheatCostMs','preheat_cost_ms')):
        value = data.get(wire_key)
        if isinstance(value, str) and re.fullmatch(r'[0-9]{1,19}', value):
            value = int(value)
        if type(value) is int and value >= 0:
            obs[field] = value
            obs['cost_trace_id'] = trace
            obs['cost_observed_at'] = stamp
    if empty_log:
        obs['empty_realtime_evidence'] = empty_log
    if type(data.get('preheatTriggered')) is bool:
        obs['refresh_comparison'] = {'triggered':data['preheatTriggered'], 'observed_at':stamp,
                                     'trace_id':trace, 'consistent':None}
        matched, diffs = data.get('consistent'), data.get('diffs')
        if type(matched) is bool and isinstance(diffs, list) and matched == (len(diffs) == 0):
            obs['refresh_comparison']['consistent'] = matched
    return obs


def parse_sls_observation(row):
    """Match the audited request and its response within the same LogCommonFilter event."""
    if row.get('service') != 'cart-gaotu100-com' or row.get('class') != 'LogCommonFilter:73':
        return None
    message = row.get('message') or ''
    if 'response log path[/web/renewal/preheatCompare]' in message:
        return parse_preheat_compare(row)
    if 'response log path[/feign/renewal/renewalCart]' in message:
        return parse_feign_cart(row)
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
    if str(req.get('includeBCart', False)).lower() != 'false':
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
    raw = v2.get('raw')
    if (isinstance(raw, dict) and raw.get('status') == 0 and str(raw.get('renewalNumber')) == plan
            and isinstance(raw.get('gradeClazzList'), list)
            and all(isinstance(group, dict) for group in raw['gradeClazzList'])):
        obs.update(grade_count=len(raw['gradeClazzList']), grade_trace_id=trace, grade_observed_at=when)
    v1 = d.get('v1') or {}
    if v1.get('status') == 0 and isinstance(v1.get('pure'), list):
        before = skus(v1['pure'])
        if before is not None:
            obs.update(v1_pure=before, same=Counter(pure)==Counter(before))
    return obs


def read_cart_logs(plans, since, until, workers=10, sample_keys=None):
    """Query adjacent time windows concurrently; each worker reads its pages in order."""
    if workers < 1 or until <= since:
        raise ValueError('时间窗口或读取线程数无效')
    # Each window is at most an hour; shorter ranges still use the requested parallelism.
    seconds = until - since
    width = min(3600, (seconds + workers - 1) // workers)
    if sample_keys is None:
        windows = [(plans, start, min(until,start+width), ()) for start in range(since, until, width)]
    else:
        windows = []
        for plan in plans:
            users = sorted({uid for plan_id,uid in sample_keys if plan_id == plan})
            for i in range(0,len(users),10):
                windows.append(([plan], since, until, users[i:i+10]))
        if not windows:
            return
    def read_window(bounds):
        # Retrying a whole failed window is safe: its partial result was not published.
        selected_plans, start, end, users = bounds
        for attempt in range(3):
            try:
                return list(read_sls_window(selected_plans, start, end, users))
            except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as exc:
                if attempt == 2:
                    raise RuntimeError(f'SLS 窗口 {start}–{end} 连续 3 次未完整读取') from exc
                time.sleep(2**attempt)
    seen = set()
    max_readers = min(workers, len(windows))
    print(f'SLS 读取窗口 {since}–{until}，子窗口 {len(windows)}，并发上限 {max_readers}', file=sys.stderr, flush=True)
    with ThreadPoolExecutor(max_workers=max_readers) as readers:
        for records in readers.map(read_window, windows):
            for record in records:
                # The next window starts at the same boundary second where the previous
                # one ended. Dedup also tolerates an inclusive end on the DMS proxy.
                key = (record['trace_id'], record['observed_at'], record['source'], record['plan'], record['user'])
                if key not in seen:
                    seen.add(key)
                    yield record


def read_sls_window(plans, since, until, users=()):
    cli = Path.home() / '.local/mcp-servers/mcpcli.py'
    # The response event contains both request and reply. Including zero-result
    # replies matters: filtering for a SKU or gradeClazzList would bias coverage.
    plan_filter = ' OR '.join(f'"{plan}"' for plan in plans)
    query = (f'__tag__:app: "cart-gaotu100-com" AND ({plan_filter}) AND messages: response AND '
             '(messages: totalCount OR messages: "/feign/renewal/renewalCart" OR messages: "/web/renewal/preheatCompare")')
    if users:
        if not all(re.fullmatch(r'[0-9]+', uid) for uid in users):
            raise ValueError('试跑学员 ID 格式无效')
        query += ' AND (' + ' OR '.join(f'"{uid}"' for uid in users) + ')'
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
        latest, earlier = sorted((previous, record),
                                 key=lambda r: str(r.get('observed_at', '')), reverse=True)
        merged = dict(latest)
        # Different endpoints expose different measurements. Retain their timestamps
        # and never pair costs from two compare calls to manufacture a complete pair.
        for fields, stamp_key, trace_key in (
                (('grade_count',), 'grade_observed_at', 'grade_trace_id'),
                (('realtime_cost_ms','preheat_cost_ms'), 'cost_observed_at', 'cost_trace_id')):
            measurements = [r for r in (latest, earlier)
                            if any(type(r.get(f)) is int and r[f] >= 0 for f in fields)]
            if not measurements:
                continue
            selected = max(measurements, key=lambda r: str(r.get(stamp_key,r.get('observed_at',''))))
            for field in fields:
                merged.pop(field, None)
                if type(selected.get(field)) is int and selected[field] >= 0:
                    merged[field] = selected[field]
            merged[stamp_key] = selected.get(stamp_key,selected.get('observed_at'))
            merged[trace_key] = selected.get(trace_key,selected.get('trace_id'))
        if 'refresh_comparison' in earlier:
            earlier_compare = earlier['refresh_comparison']
            if earlier_compare['observed_at'] > merged.get('refresh_comparison', {}).get('observed_at',''):
                merged['refresh_comparison'] = earlier_compare
        # The newest count response and newest independently computed SKU snapshot can differ.
        independent = []
        for item in (latest, earlier):
            for evidence in (item, item.get('independent_v2') or {}):
                if evidence.get('code') == 0 and isinstance(evidence.get('v2_pure'), list):
                    independent.append(evidence)
        if independent and not isinstance(merged.get('v2_pure'), list):
            prior = max(independent, key=lambda item: str(item.get('observed_at','')))
            merged['independent_v2'] = {k:prior[k] for k in ('v2_pure','observed_at','trace_id','code') if k in prior}
        samples[key] = merged

    for path in args.response_export or []:
        with path.open(encoding='utf-8') as file:
            first = file.read(4096).lstrip()
            file.seek(0)
            rows = json.load(file) if first.startswith('[') else (json.loads(row) for row in file if row.strip())
            for row in rows:
                merge(parse_sls_observation(row))
    exports = getattr(args, 'compare_export', None) or []
    for path in exports:
        with path.open(encoding='utf-8') as receipts:
            for number, line in enumerate(receipts, 1):
                if not line.strip():
                    continue
                entry = json.loads(line)
                key = str(entry['plan']), str(entry['user'])
                if entry['env'] != 'prod' or key not in candidates or not isinstance(entry['request'], dict):
                    raise ValueError(f'{path.name} 第 {number} 行不属于本次生产名单')
                record = compare_observation(entry['request'], entry['response'], entry['observed_at'],
                                             entry['trace_id'], 'PROD 服务端导出')
                if not record or (record['plan'],record['user']) != key:
                    raise ValueError(f'{path.name} 第 {number} 行缺少与请求匹配的成功实时回包')
                merge(record)
    if args.cart_since or args.cart_until or not (args.samples or args.response_export or exports):
        since, until = cart_window(args.cart_since, args.cart_until)
        selected = candidates if getattr(args, 'pilot_manifest', None) else None
        for record in read_cart_logs(args.plan, since, until, args.workers, selected):
            merge(record)
    if not samples and not getattr(args, 'fill_cart_gaps', False):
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
    groups = defaultdict(lambda: defaultdict(list))
    for course, clazz, sub, uid, state in sources['roster']:
        groups[courses[course][0], uid][course, clazz].append((sub, state))
    if candidates - groups.keys():
        raise ValueError('存在无学籍对应的订单候选，需要核对两个来源')
    samples = load_observations(args, groups.keys())
    cache, summary = load_cache(args.redis_dir, candidates, samples)
    empty_events = independent_empty_evidence(args)
    withdrawn = withdrawn_plan_users(courses, sources['roster'])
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
        observation = empty_events.get(key, {}).get('result', '未采集')
        if sample.get('code') == 0:
            pure = sku_count(sample, 'v2_pure')
            expand = sku_count(sample, 'v2_expand')
            observation = cart_result(pure, expand, key in withdrawn) or observation
            if sample.get('grade_count') is not None:
                count = str(sample['grade_count'])
                summary['verified_cart_counts'] += 1
        evidence = cache.get(key, '未比对')
        cols = ['\n'.join(values) for values in zip(*associations)]
        timings = [str(sample[k]) if sample.get(k) is not None else ''
                   for k in ('realtime_cost_ms', 'preheat_cost_ms')]
        result.append([plan, uid, *cols, count, observation, evidence, *timings])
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
    for attempt in range(6):
        result = subprocess.run(argv, text=True, input=data, capture_output=True)
        if (not result.returncode or cmd != '+cells-get'
                or '99991400' not in result.stderr or attempt == 5):
            break
        time.sleep(2**attempt)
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
        values = sheet_rows(args, f'A{start}:L{end}')
        if len(values) != end-start+1:
            raise ValueError(f'第 {start} 到 {end} 行读取不完整')
        data.extend(values)
    return data


def load_target_grid(args, capacity, writable):
    """Migrate the previous H definition once; old numbers are retained in cell notes."""
    header = sheet_rows(args, 'A1:L1')[0]
    old = list(HEADER)
    old[7], old[10], old[11] = '购物车推荐课程数', '', ''
    if header != HEADER and header != old:
        raise ValueError('目标页签 A–L 表头不符')
    grid = read_grid(args, capacity)
    if header == HEADER:
        return grid
    if not writable or getattr(args, 'pilot_manifest', None):
        raise ValueError('需通过全表 --fill-cart-gaps 或 --apply 将旧版表头更新到实时总数口径')
    if any(any(row[10:]) for row in grid):
        raise ValueError('K、L 列已含其它数据，请核对页签')
    for rowno, row in enumerate(grid, 2):
        if not row[7].isdigit():
            continue
        area = f'A{rowno}:H{rowno}'
        current = sheet_call(args, '+cells-get', '--range', area, '--include', 'value,formula,comment')['ranges'][0]['cells'][0]
        if [str(cell.get('value','')) for cell in current[:2]] != row[:2]:
            raise ValueError(f'迁移时第 {rowno} 行计划或学员发生变化')
        h = current[7]
        if h.get('formula') or str(h.get('value','')) != row[7]:
            raise ValueError(f'H{rowno} 在迁移期间变化')
        archive = f'旧口径实测值 {row[7]}（纯续与扩科合计）。'
        note = '\n'.join(filter(None, (h.get('note'), archive)))
        address = f'H{rowno}'
        sheet_call(args, '+cells-set', '--range', address, cells=[[{'value':'未采集', 'note':note}]])
        check = sheet_call(args, '+cells-get', '--range', address, '--include', 'value,comment')['ranges'][0]['cells'][0][0]
        if check.get('value') != '未采集' or check.get('note') != note:
            raise ValueError(f'{address} 旧口径迁移回读不符')
        row[7] = '未采集'
    cells = [{'value':HEADER[i], 'note':METRIC_NOTES[i]} if i in METRIC_NOTES else {} for i in range(7,12)]
    sheet_call(args, '+cells-set', '--range', 'H1:L1', cells=[cells])
    if sheet_rows(args, 'A1:L1') != [HEADER]:
        raise ValueError('迁移后 A–L 表头回读不符')
    return grid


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
            if any(row[j].isdigit() and not rendered[j].isdigit() for j in (10,11)):
                raise ValueError(f'第 {index+2} 行已有耗时，请合并该次归档回包后重试')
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
    grid = load_target_grid(args, capacity, args.apply)
    placed = place_rows(grid, wanted)
    while capacity < len(wanted)+1:
        if not args.apply:
            raise ValueError('现有表格尚未扩展到计划学员粒度')
        n = min(len(wanted)+1-capacity, 2000)
        # Insert before the last grid row (valid even if the last row is occupied).
        sheet_call(args, '+dim-insert','--position',str(capacity),'--count',str(n))
        grid[capacity-2:capacity-2] = [['']*len(HEADER) for _ in range(n)]
        capacity += n
        placed = place_rows(grid, wanted)
    for i in range(0,len(grid),180):
        before = grid[i:i+180]
        expected = [placed.get(index, ['']*len(HEADER)) for index in range(i,i+len(before))]
        area = f'A{i+2}:L{i+len(before)+1}'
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
            for j in (7,10,11):
                if values[j].isdigit():
                    row[j]['value'] = int(values[j])
            data.append(row)
        sheet_call(args, '+cells-set', '--range', area, cells=data)
        if sheet_rows(args, area) != expected:
            raise ValueError(f'{area} 写入后回读不符')
    notes = {
        'A1': (0,'每个续班计划和学员组合占一行；同计划内的多段班级、辅导班、状态和标记按相同顺序换行。'),
        'C1': (2,'gaotu_stat.performance_regular_can_renewal_sign_x 的订单可续标记。按辅导班和学员匹配，优先展示可续状态；同优先级的多个代码并列。'),
        'H1': (7, METRIC_NOTES[7]),
        'K1': (10, METRIC_NOTES[10]),
        'L1': (11, METRIC_NOTES[11]),
        'I1': (8, RESULT_NOTE),
        'J1': (9,'按本行续班计划和学员，对比已归档 Redis mergedPure.entries 与实时 v2 的纯续 SKU 多重集。两者齐备时标一致或不一致；缺键、无快照或缺实时纯续证据时标未比对。'),
    }
    for area,(index,note) in notes.items():
        if args.apply:
            sheet_call(args, '+cells-set', '--range', area, cells=[[{'value': HEADER[index], 'note': note}]])
        header = sheet_call(args, '+cells-get', '--range', area, '--include', 'value,comment')
        if header['ranges'][0]['cells'][0][0].get('note') != note:
            raise ValueError(f'{area} 口径备注不符')


def write_cache_notes(args, actual):
    """Attach the timestamped DMS lookup to each pending comparison, preserving existing evidence."""
    evidence = {}
    for directory in (args.redis_dir, args.redis_supplement):
        for path in sorted(directory.glob('*.jsonl')):
            for line in path.read_text(encoding='utf-8').splitlines():
                item = json.loads(line)
                match = re.fullmatch(r'renewal:preheat:(\d+):(\d+)', item['key'])
                if not match or match.groups() not in actual or match.groups() in evidence:
                    raise ValueError(f'{path.name} 的缓存键与学员表不符或重复')
                key = match.groups()
                timestamp = datetime.fromisoformat(item['read_at'])
                raw = item['value']
                if raw is None:
                    if directory == args.redis_supplement and item.get('ttl') != -2:
                        raise ValueError(f'{path.name} 缺键证据不完整')
                    status = 'GET 无数据，TTL=-2' if item.get('ttl') == -2 else 'GET 无数据'
                else:
                    status = 'GET 已取得缓存原值'
                evidence[key] = f'DMS Redis DB0 {timestamp.isoformat()}：{status}。'
    if evidence.keys() != actual.keys():
        raise ValueError('逐键缓存证据尚未覆盖本次学员清单')
    changed = 0
    pending_count = 0
    last = max(actual.values())
    for start in range(2, last + 1, 150):
        end = min(start+149, last)
        area = f'A{start}:J{end}'

        def fetch():
            data = sheet_call(args, '+cells-get', '--range', area, '--include', 'value,comment,formula',
                              '--max-chars', '2000000')
            part = data['ranges'][0]
            if (data['has_more'] or part.get('truncated') or part['row_indices'] != list(range(start,end+1))
                    or part['col_indices'] != list('ABCDEFGHIJ')):
                raise ValueError(f'{area} 数据不完整')
            return part['cells']

        before = fetch()
        patches = []
        for number, row in enumerate(before, start):
            cell = row[9]
            key = tuple(str(c.get('value','')) for c in row[:2])
            patch = {}
            if any(key) and actual.get(key) != number:
                raise ValueError(f'第 {number} 行的计划学员键发生了变化')
            if key in evidence and cell.get('value') == '未比对':
                pending_count += 1
                old = cell.get('note', '')
                if evidence[key] not in old.splitlines():
                    patch['note'] = '\n'.join(filter(None,(old,evidence[key])))
            patches.append([patch])
        edits = sum(bool(patch[0]) for patch in patches)
        if edits:
            sheet_call(args, '+cells-set', '--range', f'J{start}:J{end}', cells=patches)
            for previous, current, patch in zip(before, fetch(), patches):
                if current[:2] != previous[:2] or current[9] != {**previous[9], **patch[0]}:
                    raise ValueError(f'{area} 备注写入后回读不符，须重新核对')
            changed += edits
    return {'pending_with_dms_evidence':pending_count,'new_cache_notes':changed}


def fill_cart_gaps(args):
    """Fill only unsupported H/I/J cells with matching evidence; preserve any existing judgment or count."""
    tabs = sheet_call(args, '+info')['sheets']['sheets']
    metadata = next(tab for tab in tabs if tab['sheet_id'] == args.tab)
    grid = load_target_grid(args, metadata['grid_properties']['row_count'], True)
    actual = {}
    for rowno, row in enumerate(grid, 2):
        if not any(row):
            continue
        key = tuple(row[:2])
        if key[0] not in args.plan or not key[1].isdigit() or key in actual:
            raise ValueError(f'第 {rowno} 行的计划学员键不正确')
        actual[key] = rowno
    require_complete = getattr(args, 'require_complete', False)
    withdrawn = set()
    bundle = args.snapshot_dir/'student_roster_snapshot.json'
    has_roster = bundle.is_file() or all((args.snapshot_dir/(name+'.json')).is_file() for name in ('courses','roster'))
    if args.redis_dir or require_complete or has_roster:
        sources = ['courses']
        if args.redis_dir:
            sources.append('orders')
        if require_complete or has_roster:
            sources.append('roster')
        snapshot = read_json(bundle) if bundle.is_file() else {
            key: read_json(args.snapshot_dir/(key+'.json')) for key in sources
        }
        courses, orders = snapshot['courses'], snapshot.get('orders', [])
        roster = snapshot.get('roster')
        if roster is None and (args.snapshot_dir/'roster.json').exists():
            roster = read_json(args.snapshot_dir/'roster.json')
        if roster is not None:
            withdrawn = withdrawn_plan_users(courses, roster)
        if require_complete:
            roster_keys = {(courses[course][0], uid) for course, _, _, uid, _ in snapshot['roster']
                           if courses[course][0] in args.plan}
            if not roster_keys or set(actual) != roster_keys:
                raise ValueError(f'计划学员名单范围不符：表内缺 {len(roster_keys - actual.keys())} 行，'
                                 f'表内多 {len(actual.keys() - roster_keys)} 行')
    pilot_file = getattr(args, 'pilot_manifest', None)
    if pilot_file:
        selected = {}
        for item in read_json(pilot_file):
            key = str(item['plan']), str(item['user'])
            if key in selected or actual.get(key) != item['sheet_row'] or key not in actual:
                raise ValueError('试跑名单含重复键，或与在线计划、学员及行号不符')
            selected[key] = actual[key]
        if not selected:
            raise ValueError('试跑名单为空')
        actual = selected
    samples = load_observations(args, actual.keys())
    compare = {}
    if args.redis_dir:
        candidates = {(courses[c][0], u) for c, _, _, u, _ in orders}
        compare, _ = load_cache(args.redis_dir, candidates, samples)
    updates = Counter()
    pending = {col:{} for col in 'HIJ'}
    timing_updates = {}
    for key, sample in samples.items():
        if sample.get('code') != 0:
            continue
        rowno = actual[key]
        old = grid[rowno-2]
        pure, expand = sku_count(sample, 'v2_pure'), sku_count(sample, 'v2_expand')
        complete = pure is not None and expand is not None
        if sample.get('grade_count') is not None and old[7] != str(sample['grade_count']):
            stamp = sample.get('grade_observed_at') or sample.get('observed_at','')
            trace = sample.get('grade_trace_id') or sample.get('trace_id','')
            pending['H'][rowno] = (sample['grade_count'], f'实时年级分组数 {stamp}，TID {trace}。')
        times = [sample.get('realtime_cost_ms'), sample.get('preheat_cost_ms')]
        if any(v is not None for v in times):
            if any(v is not None and (type(v) is not int or v < 0) for v in times):
                raise ValueError('运行耗时应为非负整数毫秒')
            stamp = sample.get('cost_observed_at') or sample.get('observed_at')
            trace = sample.get('cost_trace_id') or sample.get('trace_id')
            if not stamp or not trace:
                raise ValueError('运行耗时缺少生产回包时间或 TID')
            timing_updates[rowno] = times, stamp, trace
        replaceable = ('','未采集',PREHEAT_EMPTY,REALTIME_EMPTY) if complete else ('','未采集',PREHEAT_EMPTY)
        fully_withdrawn = key in withdrawn and set(old[6].splitlines()) == {'退班'}
        label = cart_result(pure, expand, fully_withdrawn)
        if label == WITHDRAWN_EMPTY:
            replaceable += ('无推荐', cart_result(0, 0))
        if label is not None and old[8] in replaceable:
            note = ''
            if pure == 0 or old[8] in (PREHEAT_EMPTY, REALTIME_EMPTY):
                stamp, trace = sample.get('observed_at'), sample.get('trace_id')
                if stamp and trace:
                    note = f'实时响应 {stamp}，TID {trace}。{label}。'
            pending['I'][rowno] = (label, note)
        result = compare.get(key)
        if old[9] in ('', '未比对') and result in ('一致','不一致'):
            pending['J'][rowno] = (result, '')
    for key, evidence in independent_empty_evidence(args).items():
        if key not in actual:
            if pilot_file:
                continue
            raise ValueError('空推荐证据指向清单外的计划或学员')
        rowno = actual[key]
        if grid[rowno-2][8] in ('','未采集') and rowno not in pending['I']:
            pending['I'][rowno] = (evidence['result'], evidence['note'])
    for col, pending_values in pending.items():
        idx = ord(col)-ord('A')
        for rowno, (value, note) in sorted(pending_values.items()):
            row_before = grid[rowno-2]
            address = f'{col}{rowno}'
            if sheet_rows(args, f'A{rowno}:B{rowno}')[0] != row_before[:2]:
                raise ValueError(f'{address} 计划学员键在读取后变化')
            def target():
                data = sheet_call(args, '+cells-get', '--range', address, '--include', 'value,comment,formula')
                return data['ranges'][0]['cells'][0][0]
            old = target()
            # Guard user-provided formulas even when their displayed value is blank.
            if old.get('formula') or str(old.get('value', '')) != row_before[idx]:
                raise ValueError(f'{address} 内容在读取后变化或包含公式')
            expected_note = old.get('note', '')
            if col == 'H' and row_before[idx].isdigit():
                previous = re.findall(r'^实时年级分组数 (.+?)，', expected_note, re.MULTILINE)
                current = re.match(r'^实时年级分组数 (.+?)，', note)
                if not current or (previous and max(previous) >= current[1]):
                    continue
                if not previous and '旧口径实测值' not in expected_note:
                    continue
            if note and note not in expected_note:
                expected_note = (expected_note+'\n'+note).strip()
            cell = {'value':value}
            if expected_note:
                cell['note'] = expected_note
            sheet_call(args, '+cells-set', '--range', address, cells=[[cell]])
            check = target()
            if str(check.get('value', '')) != str(value) or check.get('note','') != expected_note:
                raise ValueError(f'{address} 写入后的值或备注与预期不符')
            row_before[idx] = str(value)
            updates[col] += 1
    for rowno, (times, stamp, trace) in timing_updates.items():
        row = grid[rowno-2]
        area = f'K{rowno}:L{rowno}'
        if sheet_rows(args, f'A{rowno}:B{rowno}')[0] != row[:2]:
            raise ValueError(f'{area} 计划学员键在读取后变化')
        cells = sheet_call(args, '+cells-get','--range',area,'--include','value,comment,formula')['ranges'][0]['cells'][0]
        if any(c.get('formula') or str(c.get('value','')) != row[10+j] for j,c in enumerate(cells)):
            raise ValueError(f'{area} 耗时值已变更或有公式')
        new_values = [str(v) if v is not None else '' for v in times]
        if row[10:12] == new_values:
            continue
        # Refresh only timing cells we own, and keep the pair from one response.
        previous = [re.search(r'preheatCompare (.+?)，',c.get('note','')) for c in cells]
        if any(row[10+j] and (not prior or prior[1] > stamp) for j,prior in enumerate(previous)):
            continue
        updated = []
        for j, field in enumerate(('realtimeCostMs','preheatCostMs')):
            note = cells[j].get('note','').splitlines()
            note = [s for s in note if not s.startswith('preheatCompare ')]
            if times[j] is not None:
                note.append(f'preheatCompare {stamp}，{field}，TID {trace}。')
            updated.append({'value':times[j] if times[j] is not None else '', 'note':'\n'.join(note)})
        sheet_call(args, '+cells-set','--range',area,cells=[updated])
        checked = sheet_call(args,'+cells-get','--range',area,'--include','value,comment')['ranges'][0]['cells'][0]
        if any(str(c.get('value','')) != new_values[j] or c.get('note','') != updated[j]['note'] for j,c in enumerate(checked)):
            raise ValueError(f'{area} 的耗时或来源回读不符')
        for j,col in enumerate('KL'):
            updates[col] += row[10+j] != new_values[j]
        row[10:12] = new_values
    rows = [grid[pos-2] for pos in actual.values()]
    zero_review_rows = []
    expected_zero_rows = 0
    for key, rowno in actual.items():
        row = grid[rowno-2]
        if row[8].startswith('无推荐'):
            if key in withdrawn and set(row[6].splitlines()) == {'退班'}:
                expected_zero_rows += 1
            else:
                zero_review_rows.append(rowno)
    by_plan = {plan:{'expected':0, 'complete':0, 'remaining':0} for plan in args.plan}
    for row in rows:
        stats = by_plan[row[0]]
        stats['expected'] += 1
        complete = (row[7].isdigit() and row[8].startswith(('有推荐','无推荐'))
                    and row[9] in ('一致','不一致') and row[10].isdigit() and row[11].isdigit())
        stats['complete' if complete else 'remaining'] += 1
    cache_notes = write_cache_notes(args, actual) if getattr(args, 'redis_supplement', None) else {}
    receipts = [s['refresh_comparison'] for s in samples.values() if 'refresh_comparison' in s]
    refresh_counts = Counter(str(r['consistent']) for r in receipts if r['triggered'])
    return {**cache_notes, 'rows':len(rows), 'evidence_pairs':len(samples),
            'all_withdrawn_no_recommendation':expected_zero_rows, 'no_recommendation_review_rows':zero_review_rows,
            'plans_users_with_compare_receipt':len(receipts), 'after_refresh_comparisons':dict(refresh_counts),
            'updated_H':updates['H'],
            'updated_K':updates['K'], 'updated_L':updates['L'],
            'realtime_timed':sum(r[10].isdigit() for r in rows),'preheat_timed':sum(r[11].isdigit() for r in rows),
            'updated_I':updates['I'], 'updated_J':updates['J'], 'I':dict(Counter(r[8] for r in rows)), 'numeric_H':sum(r[7].isdigit() for r in rows),
            'remaining_H':sum(r[7] in ('', '未采集') for r in rows),
            'J':dict(Counter(r[9] for r in rows)), 'by_plan':by_plan}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot-dir', type=Path, required=True, help='本轮学籍、订单和可续标记源表快照目录')
    parser.add_argument('--collect', action='store_true', help='通过已授权 DMS 采集学籍、订单和可续标记源表')
    parser.add_argument('--preheat-empty-events', type=Path,
                        help='已授权的生产预热空纯续 SLS 日志数组，缺省读取快照目录的 preheat_empty_events.json')
    parser.add_argument('--cart-since', help='采集起始时间，ISO 时间，无偏移时按北京时间')
    parser.add_argument('--cart-until', help='采集截止时间，缺省为当前时间')
    parser.add_argument('--response-export', type=Path, action='append', help='已授权的 PROD SLS 原始日志 JSON 数组或 JSONL，可重复')
    parser.add_argument('--compare-export', type=Path, action='append', help='cart 服务端生产对比回执 JSONL，格式见脚本说明，可重复')
    parser.add_argument('--observations-out', type=Path, help='保存通过核验的时间、TID、SKU 和数量到本地 JSON')
    parser.add_argument('--samples', type=Path, help='受控巡检样本 JSON 数组，含 plan、user、v1_pure、v2_pure、code、same')
    parser.add_argument('--sample-label', help=argparse.SUPPRESS)  # Accept existing invocation syntax.
    parser.add_argument('--redis-dir', type=Path, help='已授权的 DMS key/value/read_at 分批 JSONL 目录')
    parser.add_argument('--redis-supplement', type=Path,
                        help='候选以外的逐键 GET/TTL 归档，与 --redis-dir 配合为 J 列补充逐人读取证据')
    parser.add_argument('--pilot-manifest', type=Path,
                        help='只回填试跑名单，JSON 数组每项为 plan、user、sheet_row')
    parser.add_argument('--workers', type=int, default=10, help='生产 SLS 只读窗口最大并发数（默认 10）')
    parser.add_argument('--plan', action='append', help='renewal_number，可重复')
    parser.add_argument('--flag-enum', type=Path, default=FLAG_ENUM, help='CanRenewalStatusEnum.java')
    parser.add_argument('--book', default='NiRCs8OVnhwGkvtPywFcEVtCnmh')
    parser.add_argument('--tab', default='a84255')
    parser.add_argument('--require-complete', action='store_true', help='逐计划核对学籍名单和 H/I/J 实测覆盖，缺行或缺数据时返回非零')
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--fill-cart-gaps', action='store_true', help='用实测证据更新原表 H–L 并回读')
    options.add_argument('--apply', action='store_true', help='同步现有清单并分批回读 A–L')
    options.add_argument('--verify', action='store_true', help='只读核验现有清单 A–L')
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('--workers 必须大于零')
    args.plan = args.plan or DEFAULT_PLANS
    if not all(re.fullmatch(r'[0-9]+', p) for p in args.plan):
        parser.error('计划号须为十进制数字')
    if args.apply and not args.redis_dir:
        parser.error('回填已归档的清单需指定 --redis-dir 以保留逐键回读证据')
    os.umask(0o077)
    if args.require_complete and not args.fill_cart_gaps:
        parser.error('--require-complete 与 --fill-cart-gaps 一起使用')
    if args.redis_supplement and not (args.fill_cart_gaps and args.redis_dir):
        parser.error('--redis-supplement 需与 --fill-cart-gaps、--redis-dir 同时使用')
    if args.pilot_manifest and (not args.fill_cart_gaps or args.redis_supplement):
        parser.error('--pilot-manifest 用于 --fill-cart-gaps 的定向回包回填，与全量缓存备注选项互斥')
    if args.fill_cart_gaps:
        if args.collect:
            parser.error('--fill-cart-gaps 仅使用已授权证据及既有表行，不需要 --collect')
        coverage = fill_cart_gaps(args)
        print(json.dumps(coverage,ensure_ascii=False), flush=True)
        if args.require_complete and any(plan['remaining'] for plan in coverage['by_plan'].values()):
            raise SystemExit(2)
        return
    if args.collect:
        collect_snapshot(args.snapshot_dir, args.plan)
    rows, summary = prepare(args)
    summary['cart_results'] = dict(Counter(row[8] for row in rows))
    summary['preheat_comparisons'] = dict(Counter(row[9] for row in rows))
    if args.apply or args.verify:
        check_sheet(args, rows)
        summary['verified_cells'] = len(HEADER)*len(rows)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()
