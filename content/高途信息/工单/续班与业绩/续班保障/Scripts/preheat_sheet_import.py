"""Import an existing Redis export into the two TT 12/11 plan tabs.

Input is JSONL with key and value. value must be the original JSON string, or
null for a confirmed missing key. Each key must belong to an existing sheet row.
Without --apply, check the keys and value formats without modifying the sheets.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

WORKBOOK = "Rjtos6VfAhrpW5tji1KcyCCSnAc"
TABS = {"18504616568160704": "100873", "18503794180227520": "HxuFrJ"}
KEY = re.compile(r"renewal:preheat:(\d+):(\d+)")
MISSING_NOTE = "导出记录明确返回空键。"
MAX_CELL_LENGTH = 50000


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
                detail = json.loads(raw)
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


def write_batch(plan, first, batch):
    tab = TABS[plan]
    end = first + len(batch) - 1
    previous = read(tab, f"A{first}:C{end}", "value,comment")
    cells = []
    for (learner, renewal, cell), (uid, raw) in zip(previous, batch, strict=True):
        if str(learner.get("value")) != uid or str(renewal.get("value")) != plan:
            raise ValueError(f"{tab} 行序已改变")
        expected = raw or ""
        if cell.get("value", "") not in ("", expected):
            raise ValueError(f"{tab} 已有不同原值，需确认快照时点")
        note = cell.get("note", "")
        if raw is None and MISSING_NOTE not in note:
            note = (note + "\n" + MISSING_NOTE).strip()
        if raw is not None and MISSING_NOTE in note:
            raise ValueError(f"{tab} 有另一时点的明确缺键记录")
        cells.append([{"value": expected, "note": note}])
    area = f"C{first}:C{end}"
    call("+cells-set", ["--sheet-id", tab, "--range", area], cells)
    actual = read(tab, area, "value,comment")
    for (got,), (want,) in zip(actual, cells, strict=True):
        if got.get("value", "") != want["value"] or got.get("note", "") != want["note"]:
            raise RuntimeError(f"{tab} {area} 原文或备注回读不一致")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="只读导出的 UTF-8 JSONL 文件")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    records = load_export(args.export)
    rows = load_rows({plan for plan, uid in records})
    unknown = records.keys() - rows.keys()
    if unknown:
        raise ValueError(f"{len(unknown)} 个导出键未找到对应学员行，未开始写入")
    print(f"已匹配 {len(records)} 个键，其中明确缺失 {sum(v is None for v in records.values())} 个")
    if not args.apply:
        return
    for plan in TABS:
        pending = []
        size = 0
        for index, uid, raw in sorted((rows[p, uid], uid, raw) for (p, uid), raw in records.items() if p == plan):
            length = len((raw or "").encode())
            if pending and (index != first + len(pending) or size + length > 140000 or len(pending) >= 150):
                write_batch(plan, first, pending)
                pending, size = [], 0
            if not pending:
                first = index
            pending.append((uid, raw))
            size += length
        if pending:
            write_batch(plan, first, pending)
    print("全部输入记录已逐批写入并回读")


if __name__ == "__main__":
    main()
