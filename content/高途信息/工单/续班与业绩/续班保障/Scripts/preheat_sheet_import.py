"""将 TT 12/11 两计划的订单候选及 Redis 原值归档至原预热表。
使用 --snapshot-dir 续读已落盘的 JSONL，支持 --context 完成 DMS GET/TTL。
默认核对候选与快照。--apply 写表后回读，--verify 复核表内已有原值。
传入单个 JSONL 可继续按现有表行局部导入。
"""
import argparse
import json
import re
import sys
import tempfile
from datetime import datetime
import subprocess
from pathlib import Path

WORKBOOK = "Rjtos6VfAhrpW5tji1KcyCCSnAc"
TABS = {"18504616568160704": "100873", "18503794180227520": "HxuFrJ"}
KEY = re.compile(r"renewal:preheat:(\d+):(\d+)")
MISSING_NOTE = "DMS 实查缺键（TTL=-2），该键没有可归档的 Redis 原值。"
MAX_CELL_LENGTH = 50000


# Fastjson may emit unquoted numeric map keys. Skip quoted strings while
# normalizing a validation copy so the original Redis value stays byte-for-byte intact.
FASTJSON_TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|(?P<number>[0-9]+)(?=\s*:)')


def parse_cache_value(raw):
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        normalized = FASTJSON_TOKEN.sub(
            lambda item: f'"{item["number"]}"' if item["number"] is not None else item[0],
            raw,
        )
        return json.loads(normalized)


def load_export(path):
    records = {}
    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            if not line.strip():
                continue
            obj = json.loads(line)
            match = KEY.fullmatch(obj["key"])
            if not match or match[1] not in TABS or match.groups() in records:
                raise ValueError(f"第 {number} 行的键重复或超出本轮范围")
            raw = obj["value"]
            if raw is not None:
                # Validate the stored object, but write its original string verbatim.
                if not isinstance(raw, str) or len(raw.encode("utf-16-le")) // 2 > MAX_CELL_LENGTH:
                    raise ValueError(f"第 {number} 行无法作为完整文本写入单元格")
                detail = parse_cache_value(raw)
                if not isinstance(detail, dict) or not detail or not all(
                    str(key).isdigit() and isinstance(item, dict) for key, item in detail.items()
                ):
                    raise ValueError(f"第 {number} 行与这两个大班计划的缓存对象结构不符")
            records[match.groups()] = raw
    if not records:
        raise ValueError("导出文件没有记录")
    return records


def call(command, args, cells=None):
    argv = ["lark-cli", "sheets", command, "--as", "user", "--spreadsheet-token", WORKBOOK, *args]
    payload = None
    if cells is not None:
        argv.extend(["--cells", "-"])
        payload = json.dumps(cells, ensure_ascii=False)
    result = subprocess.run(argv, input=payload, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"{command} failed (exit {result.returncode})")
    return json.loads(result.stdout)["data"]


def read(tab, area, include="value"):
    data = call("+cells-get", ["--sheet-id", tab, "--range", area, "--include", include,
                               "--max-chars", "1900000"])
    if data["has_more"] or data["ranges"][0].get("truncated"):
        raise RuntimeError(f"读回 {tab} {area} 时结果被截断")
    return data["ranges"][0]["cells"]


def load_rows(plans):
    meta = call("+info", [])["sheets"]["sheets"]
    counts = {sheet["sheet_id"]: sheet["grid_properties"]["row_count"] for sheet in meta}
    rows = {}
    for plan in plans:
        tab = TABS[plan]
        header = [c.get("value") for c in read(tab, "A1:C1")[0]]
        if header != ["学员ID", "续班计划ID", "原始返回数据"]:
            raise ValueError("目标表表头已变化")
        for start in range(2, counts[tab] + 1, 500):
            end = min(counts[tab], start + 499)
            for index, (learner, renewal) in enumerate(read(tab, f"A{start}:B{end}"), start):
                uid, tag = str(learner.get("value", "")), str(renewal.get("value", ""))
                if not uid and not tag:
                    continue
                if tag != plan or not uid.isdigit() or (plan, uid) in rows:
                    raise ValueError(f"第 {index} 行的学员与计划关联异常")
                rows[plan, uid] = index
    return rows


def write_batch(plan, first, batch, verify_only=False):
    tab = TABS[plan]
    end = first + len(batch) - 1
    previous = read(tab, f"A{first}:C{end}", "value,comment")
    cells = []
    for (learner, renewal, cell), (uid, raw) in zip(previous, batch, strict=True):
        if str(learner.get("value")) != uid or str(renewal.get("value")) != plan:
            raise ValueError(f"{tab} 行序已改变")
        expected = raw or ""
        note = cell.get("note", "")
        if raw is None and MISSING_NOTE not in note:
            note = (note + "\n" + MISSING_NOTE).strip()
        if raw is not None:
            note = "\n".join(line for line in note.splitlines() if line != MISSING_NOTE)
        cells.append([{"value": expected, "note": note}])
    area = f"C{first}:C{end}"
    current = [[row[2]] for row in previous]
    if all((got.get("value") or "") == want["value"] and
           (got.get("note") or "") == want["note"]
           for (got,), (want,) in zip(current, cells, strict=True)):
        return
    if verify_only:
        raise ValueError(f"{tab} {area} 与原值或缺键备注不符")
    call("+cells-set", ["--sheet-id", tab, "--range", area], cells)
    actual = read(tab, area, "value,comment")
    for (got,), (want,) in zip(actual, cells, strict=True):
        if got.get("value", "") != want["value"] or got.get("note", "") != want["note"]:
            raise RuntimeError(f"{tab} {area} 原文或备注回读不一致")


def process_cells(records, rows, verify_only=False):
    for plan in TABS:
        pending = []
        size = 0
        for index, uid, raw in sorted((rows[p, uid], uid, raw) for (p, uid), raw in records.items() if p == plan):
            length = len((raw or "").encode())
            if pending and (index != first + len(pending) or size + length > 140000 or len(pending) >= 150):
                write_batch(plan, first, pending, verify_only)
                pending, size = [], 0
            if not pending:
                first = index
            pending.append((uid, raw))
            size += length
        if pending:
            write_batch(plan, first, pending, verify_only)
    print("飞书原文及缺键备注已逐批回读")


def mysql_rows(cluster_id, sql):
    """Use the same permission-checked PROD MySQL service as mysql_query."""
    sys.path.insert(0, str(Path.home() / ".local/mcp-servers"))
    from mysql_query import run_query

    result = run_query(cluster_id, "gaotu", sql, "prod")
    data = result.get("data") or {}
    if data.get("no_permission") or not data.get("results"):
        raise RuntimeError(f"PROD MySQL {cluster_id} 无可读结果，{data.get('msg', '')}")
    return data["results"][0]["values"]


def order_candidates():
    plan_list = ",".join(TABS)
    relation = mysql_rows(71, f"SELECT renew_master_number,pre_course_number "
                              f"FROM gaotu.renew_master_course_relation WHERE isdel=0 "
                              f"AND renew_master_number IN ({plan_list})")
    courses = {p: set() for p in TABS}
    for p, course in relation:
        courses[str(p)].add(int(course))
    if any(not group for group in courses.values()):
        raise ValueError("计划无有效前置课程")
    keys = set()
    for plan, group in courses.items():
        condition = "course_number IN (" + ",".join(map(str, sorted(group))) + ") AND order_status IN (2,7)"
        expected = int(mysql_rows(298, f"SELECT COUNT(DISTINCT user_id) FROM gaotu.order_info WHERE {condition}")[0][0])
        cursor = -1
        users = set()
        while len(users) < expected:
            page = mysql_rows(298, f"SELECT DISTINCT user_id FROM gaotu.order_info WHERE {condition} "
                                   f"AND user_id>{cursor} ORDER BY user_id LIMIT 700")
            if not page or int(page[-1][0]) <= cursor:
                raise RuntimeError("订单去重结果在分页过程中变化，请重新取数")
            cursor = int(page[-1][0])
            users.update(str(row[0]) for row in page)
        if len(users) != expected:
            raise RuntimeError("订单明细与去重总数不符")
        keys.update((plan, uid) for uid in users)
    return keys


def read_candidates(path):
    data = json.loads(path.read_text())
    if set(data) != set(TABS) or any(not isinstance(ids, list) or len(ids) != len(set(ids))
                                    for ids in data.values()):
        raise ValueError("候选列表的计划或人数非法")
    keys = {(p, uid) for p, ids in data.items() for uid in ids}
    if not keys or any(not isinstance(uid, str) or not uid.isdigit() for _, uid in keys):
        raise ValueError("候选学员 ID 的类型或格式无效")
    return keys


def append_users(keys, rows):
    """Append new learners below existing rows, finally re-read the complete key mapping."""
    for plan, tab in TABS.items():
        missing = sorted((uid for p, uid in keys - rows.keys() if p == plan), key=int)
        if not missing:
            continue
        info = call("+workbook-info", [])["sheets"]
        capacity = next(s["row_count"] for s in info if s["sheet_id"] == tab)
        current_rows = sum(p == plan for p, _ in rows)
        extra = max(0, 1 + current_rows + len(missing) - capacity)
        while extra:
            amount = min(extra, 2000)
            call("+dim-insert", ["--sheet-id", tab, "--position", str(capacity), "--count", str(amount)])
            capacity += amount
            extra -= amount
        # Inserting just before the final grid row may shift existing learners.
        used = set(load_rows({plan}).values())
        free = [idx for idx in range(2, capacity + 1) if idx not in used]
        offset = 0
        while offset < len(missing):
            start = free[offset]
            n = 1
            while n < 250 and offset+n < min(len(free), len(missing)) and free[offset+n] == start+n:
                n += 1
            items = [[{"value":uid}, {"value":plan}] for uid in missing[offset:offset+n]]
            call("+cells-set", ["--sheet-id",tab,"--allow-overwrite=false","--range",
                                f"A{start}:B{start+n-1}"], items)
            offset += n
    result = load_rows(TABS)
    if keys - result.keys():
        raise RuntimeError("A/B 候选键回读不齐")
    return result


def snapshot_dir_records(directory):
    records = {}
    for filename in sorted(directory.glob("*.jsonl")):
        part = load_export(filename)
        if records.keys() & part.keys():
            raise ValueError(f"{filename.name} 与其它批次的键重复")
        records.update(part)
    return records


def fetch_missing(context_file, directory, keys):
    """Fetch only keys absent from the JSONL snapshot. Commit each completed batch atomically."""
    sys.path.insert(0, str(Path.home() / ".claude/skills-cold/redis-query/scripts"))
    from redis_query import query
    context = json.loads(context_file.read_text())
    if (context.get("env"), context.get("instance_id"), str(context.get("instance_db"))) != (
            "prod", "r-2zee635504fa2f54", "0"):
        raise ValueError("本次目标为 PROD gaotu-cart_stock DB0")
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    for plan in TABS:
        users = sorted((uid for p, uid in keys if p == plan), key=int)
        for offset in range(0, len(users), 70):
            batch = [f"renewal:preheat:{plan}:{uid}" for uid in users[offset:offset+70]]
            values = query(context, [("GET", key) for key in batch])
            nulls = [key for key, value in zip(batch, values, strict=True)
                     if value in (None, "", "nil", "(nil)", "null", "None", "无数据")]
            if nulls and any(str(t) != "-2" for t in query(context, [("TTL", key) for key in nulls])):
                raise RuntimeError("空 GET 未由 TTL=-2 证实")
            at = datetime.now().astimezone().isoformat(timespec="seconds")
            with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=directory, delete=False) as tmp:
                temporary = Path(tmp.name)
                for key, value in zip(batch, values, strict=True):
                    item = {"key":key, "value":None if key in nulls else value, "read_at":at}
                    tmp.write(json.dumps(item, ensure_ascii=False) + "\n")
            try:
                load_export(temporary)
                temporary.replace(directory / (temporary.name + ".jsonl"))
            finally:
                temporary.unlink(missing_ok=True)


def update_plan_notes(records, first_at, last_at):
    for plan, tab in TABS.items():
        values = [raw for (p, _), raw in records.items() if p == plan]
        if not values:
            continue
        missing = values.count(None)
        note = (
            f"【已验证】PROD gaotu-cart_stock / DB0，{first_at} 至 {last_at}。"
            f"前置课订单候选 {len(values):,} 个键，DMS GET 取到原始字符串 {len(values)-missing:,} 个，"
            f"TTL=-2 确认缺键 {missing} 个。非空单元格保留 Redis 原文。"
            "空值单元格的备注记录缺键证据。第 2–9 行的历史抽样摘要保存在备注。"
        )
        call("+cells-set", ["--sheet-id", tab, "--range", "C1"], [[{"value":"原始返回数据", "note":note}]])
        if read(tab, "C1", "value,comment")[0][0].get("note") != note:
            raise ValueError(f"{tab} 的来源说明回读不一致")


def snapshot_times(directory):
    times = []
    for file in directory.glob("*.jsonl"):
        with file.open() as source:
            times.extend(item["read_at"] for line in source if line.strip()
                         for item in [json.loads(line)] if item.get("read_at"))
    return (min(times), max(times)) if times else ("起始时点未记录", "结束时点未记录")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, nargs="?", help="导入一个现有的完整 Redis 原值 JSONL")
    parser.add_argument("--snapshot-dir", type=Path, help="本次 JSONL 批次目录，支持续取")
    parser.add_argument("--context", type=Path, help="DMS redis_query.py 要求的实例上下文 JSON")
    parser.add_argument("--candidates", type=Path, help="复用本次订单候选 JSON 字典，键为计划号，值为学员 ID 列表")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="回填并回读 A/B/C")
    mode.add_argument("--verify", action="store_true", help="从飞书回读并逐项校验已有 A/B/C")
    args = parser.parse_args()
    if bool(args.export) == bool(args.snapshot_dir):
        parser.error("选择单个 JSONL 或 --snapshot-dir")
    if args.export and (args.context or args.candidates):
        parser.error("整批候选查询或恢复请使用 --snapshot-dir")
    if args.export:
        records = load_export(args.export)
        candidates = set(records)
    else:
        candidates = read_candidates(args.candidates) if args.candidates else order_candidates()
        records = snapshot_dir_records(args.snapshot_dir)
        unknown = records.keys() - candidates
        if unknown:
            raise ValueError(f"当前快照含 {len(unknown)} 个候选范围外的键")
        if candidates - records.keys() and args.context:
            fetch_missing(args.context, args.snapshot_dir, candidates - records.keys())
            records = snapshot_dir_records(args.snapshot_dir)
        if records.keys() != candidates:
            raise ValueError(f"缺少 {len(candidates - records.keys())} 个键的原值或缺键证据，请补充 --context")
    rows = load_rows(TABS)
    if args.apply:
        rows = append_users(candidates, rows)
    elif (args.verify or args.export) and candidates - rows.keys():
        raise ValueError("飞书中缺少订单候选行")
    if args.verify or args.apply:
        process_cells(records, rows, args.verify)
        if args.apply and args.snapshot_dir:
            update_plan_notes(records, *snapshot_times(args.snapshot_dir))
    print(f"候选 {len(candidates)}，已归档 {len(records)}，明确缺键 {sum(v is None for v in records.values())}")


if __name__ == "__main__":
    main()
