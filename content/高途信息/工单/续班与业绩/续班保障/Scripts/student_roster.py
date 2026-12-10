#!/usr/bin/env python3
"""从学籍、正式花名册、购物车实测结果和 Redis 快照生成一人一行的学员清单。
--collect 从已授权 DMS MySQL 和 ES 重新取学籍。常规重跑用 --snapshot-dir 复用快照。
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
from pathlib import Path

from preheat_sheet_import import parse_cache_value

DEFAULT_PLANS = ['18504616568160704', '18503794180227520']
HEADER = ['续班计划', '学员（user_id）', '可续标记', '前置课程', '前置班级(clazz_number)',
          '前置辅导班(subclazz_number)', '在班状态', '购物车推荐课程数', '购物车结果', '预热一致性']
CLASS_STATES = {'1': '在班', '2': '已失效', '3': '待付款'}
FLAG_ENUM = (Path.home() / 'IdeaProjects/JavaProject/student-data/student-data-service/src/main/java/com/'
             'gaotu/student/data/enums/CanRenewalStatusEnum.java')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save_json(path, content):
    tmp = path.with_suffix('.partial')
    tmp.write_text(json.dumps(content, ensure_ascii=False), encoding='utf-8')
    tmp.replace(path)


def collect_snapshot(directory, plans):
    """从两个生产只读集群和正式 ES 花名册逐批取数，所有源校验成功后发布快照。"""
    sys.path.insert(0, str(Path.home() / '.local/mcp-servers'))
    sys.path.insert(0, str(Path.home() / '.claude/skills-cold/es-apply'))
    from mysql_query import run_query
    from esworkorder.commands import _run_dsl

    def query(cluster, sql):
        result = run_query(cluster, 'gaotu', sql, 'prod').get('data') or {}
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
    flags = {}
    keys = sorted({f'{sub}-{uid}' for _, _, sub, uid, _ in snapshot['roster']})
    for i in range(0, len(keys), 250):
        batch = keys[i:i+250]
        request = {'size': len(batch), 'track_total_hits': True, 'query': {'ids': {'values': batch}},
                   '_source': ['canRenewal']}
        for attempt in range(6):
            reply = _run_dsl('es-cn-smw4b9m200004w3hn', 'GET', '/ads_large_subclazz_user_index/_search',
                             request, '核对续班保障清单的可续标记')
            data = reply.get('data') or {}
            hits = data.get('hits')
            if hits and not data.get('timed_out') and not data.get('_shards', {}).get('failed'):
                total = hits['total']
                count = total['value'] if isinstance(total, dict) else total
                result = {r['_id']: r.get('_source', {}).get('canRenewal') for r in hits['hits']}
                if len(result) == count and result.keys() <= set(batch):
                    flags.update(result)
                    break
            time.sleep(1 + attempt)
        else:
            raise RuntimeError(f'正式花名册第 {i//250+1} 批查询未成功')
    snapshot['flags'] = flags
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    # A single atomic file keeps a refreshed set of sources together.
    save_json(directory/'student_roster_snapshot.json', snapshot)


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
                tm = re.search(r'\d\d:\d\d:\d\d', record['read_at'])[0]
                raw = record['value']
                if raw is None:
                    cache[key] = tm + ' 缓存缺键'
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
                cache[key] = f'{tm} 缓存命中，纯续 {len(skus)} 条'
                statuses['hit'] += 1
                if key in samples:
                    expected = Counter(map(str, samples[key]['v2_pure']))
                    statuses['matched_archived' if Counter(map(str, skus)) == expected else 'different_archived'] += 1
    if set(cache) != candidates:
        raise ValueError(f'Redis 导出覆盖了 {len(cache)}/{len(candidates)} 个候选键')
    return cache, statuses


def prepare(args):
    bundle = args.snapshot_dir/'student_roster_snapshot.json'
    sources = read_json(bundle) if bundle.is_file() else {
        key: read_json(args.snapshot_dir/(key+'.json')) for key in ('courses', 'orders', 'roster', 'flags')}
    courses, flags = sources['courses'], sources['flags']
    names = dict(re.findall(r'\w+\((\d+), "([^"]+)"\)', args.flag_enum.read_text()))
    names['0'] = '无判定记录'
    if {p for p, _ in courses.values()} != set(args.plan):
        raise ValueError('计划参数与快照不符')
    candidates = {(courses[c][0], u) for c, _, _, u, _ in sources['orders']}
    samples = {}
    for record in read_json(args.samples):
        key = str(record['plan']), str(record['user'])
        if key in samples or key not in candidates:
            raise ValueError('样本键重复或超出本次名单')
        samples[key] = record
    cache, summary = load_cache(args.redis_dir, candidates, samples)
    users = defaultdict(lambda: defaultdict(list))
    for c, t, sub, uid, st in sources['roster']:
        users[uid][(c, t)].append((sub, st))
    class_keys = {(courses[c][0], uid) for uid, classes in users.items() for c, _ in classes}
    if candidates - class_keys:
        raise ValueError('存在无学籍对应的订单候选，需要核对两个来源')
    first = list(dict.fromkeys(u for _, u in samples))
    result = []
    for uid in first + sorted(users.keys()-set(first), key=int):
        associations = []
        for (c, clazz), classes in sorted(users[uid].items(), key=lambda item: (courses[item[0][0]][0], item[0])):
            plan, course_name = courses[c]
            active = [(s, st) for s, st in classes if st == '1']
            for sub, st in sorted(active or classes):
                k = f'{sub}-{uid}'
                flag = flags.get(k)
                if k not in flags:
                    label = '花名册无记录'
                elif flag is None:
                    label = '花名册未返回 canRenewal'
                else:
                    label = f'{flag}-{names.get(str(flag), "状态代码")}'
                associations.append([plan, label, f'{course_name}（{c}）', clazz, sub, CLASS_STATES.get(st, '状态 '+st)])
        cols = ['\n'.join(v) for v in zip(*associations)]
        evidence = []
        plans = sorted({r[0] for r in associations})
        for plan in plans:
            key = plan, uid
            sample = samples.get(key)
            count, observation = '未采集', '未采集'
            compare = '实时一致性未验证'
            if sample and sample.get('code') == 0 and isinstance(sample.get('v2_pure'), list):
                pure = sample['v2_pure']
                total = sample.get('v2_total_count')
                count = str(total) if total is not None else f'总数未采集（纯续 {len(pure)}）'
                if total is not None or pure:
                    observation = '有推荐' if (total or pure) else '无推荐'
                if isinstance(sample.get('v1_pure'), list) and (sample.get('same') in (True, False)):
                    compare = args.sample_label + ('纯续双路径一致' if sample['same'] else '纯续双路径有差异')
            if key not in candidates:
                state = '仅失效学籍，本次未查缓存与实时结果' if all(r[5]=='已失效' for r in associations if r[0]==plan) else '订单候选范围外，本次未查缓存与实时结果'
            else:
                state = cache.get(key, '缓存未回读')+'。'+compare+'。'
            evidence.append((count, observation, state))
        hj = []
        for index in range(3):
            values = [e[index] for e in evidence]
            if len(plans) > 1 and (index == 2 or any(v != '未采集' for v in values)):
                hj.append('\n'.join(f'{p} {v}' for p, v in zip(plans, values)))
            else:
                hj.append(values[0])
        result.append([cols[0], uid, *cols[1:], *hj])
    summary.update({'students':len(result), 'order_candidate_pairs':len(candidates), 'historical_samples':len(samples)})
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


def check_sheet(args, wanted):
    tabs = sheet_call(args, '+info')['sheets']['sheets']
    current = next(s for s in tabs if s['sheet_id'] == args.tab)
    count = current['grid_properties']['row_count']
    if sheet_rows(args, 'A1:J1') != [HEADER]:
        raise ValueError('目标页签表头不符')
    notes = {
        'H1': '全量推荐数按当次购物车的纯续、扩科、加购明细合计。12/10 历史 16 人只归档纯续 SKU 数；下方以“纯续”标明该次有证据的数量。',
        'J1': '12/10 DMS 回读的时间、键状态与 mergedPure.entries 的纯续条目数。旧样本的双路径一致性按 14 时的两份 SKU 多重集记录。',
    }
    for index, (area, note) in zip((7, 9), notes.items()):
        if args.apply:
            sheet_call(args, '+cells-set', '--range', area, cells=[[{'value': HEADER[index], 'note': note}]])
        header = sheet_call(args, '+cells-get', '--range', area, '--include', 'value,comment')
        if header['ranges'][0]['cells'][0][0].get('note') != note:
            raise ValueError(f'{area} 证据口径与已写备注不一致')
    if count > len(wanted)+1:
        for start in range(len(wanted)+2, count+1, 300):
            extra = sheet_rows(args, f'A{start}:J{min(start+299,count)}')
            if any(any(v for v in row) for row in extra):
                raise ValueError('目标表包含来源清单以外的尾行')
    while count < len(wanted)+1:
        if not args.apply:
            raise ValueError('现有表的行数不足')
        insert = min(len(wanted)+1-count, 2000)
        sheet_call(args,'+dim-insert','--position',str(count+1),'--count',str(insert))
        count += insert
    for i in range(0,len(wanted),180):
        batch = wanted[i:i+180]
        start, end = i+2, i+len(batch)+1
        area = f'A{start}:J{end}'
        found = sheet_rows(args, area)
        if found == batch:
            continue
        if not args.apply:
            raise ValueError(f'{area} 与数据源不符')
        if any(old[1] and old[1] != new[1] for old,new in zip(found,batch,strict=True)):
            raise ValueError(f'{area} 学员顺序已变，保留目标表已有行')
        sheet_call(args, '+cells-set', '--range', area, cells=[[{'value':v} for v in row] for row in batch])
        if sheet_rows(args, area) != batch:
            raise ValueError(f'{area} 写入后回读不符')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot-dir', type=Path, required=True, help='本轮 MySQL/ES 快照目录')
    parser.add_argument('--collect', action='store_true', help='通过已授权 DMS 采集学籍、订单、正式花名册')
    parser.add_argument('--samples', type=Path, required=True, help='受控巡检样本 JSON 数组，含 plan、user、v1_pure、v2_pure、code、same')
    parser.add_argument('--sample-label',default='14 时样本',help='实测时间说明')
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
    if args.apply or args.verify:
        check_sheet(args, rows)
        summary['verified_cells'] = 10*len(rows)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()
