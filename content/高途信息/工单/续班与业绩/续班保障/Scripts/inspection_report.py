#!/usr/bin/env python3
"""Refresh the existing TT 12/11 inspection doc from its two Feishu sheets.

Run after the preheat and student sheet jobs finish. Without --apply the script
only reads the two sheets, validates coverage and prints the report paragraphs.
"""
import argparse
import json
import re
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree
from xml.sax.saxutils import escape

REPORT = "KCUIdzebKoeU9HxdCIecFGgsnXb"
PREHEAT = "Rjtos6VfAhrpW5tji1KcyCCSnAc"
STUDENTS = "NiRCs8OVnhwGkvtPywFcEVtCnmh"
PLANS = {"18504616568160704": ("暑整秋", "100873"), "18503794180227520": ("整秋寒", "HxuFrJ")}
SECTIONS = ["结论", "续班计划配置", "学员范围与口径", "购物车推荐巡检结果", "待确认"]
LOG_USERS = {"18504616568160704": 8726, "18503794180227520": 3159}
RUN = "12/10 TT 正式报名"


def lark(*argv):
    result = subprocess.run(["lark-cli", *argv, "--as", "user"], text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"{argv[0]} {argv[1]} failed: " + result.stderr[:300])
    response = json.loads(result.stdout)
    if not response.get("ok"):
        raise RuntimeError(f"{argv[0]} {argv[1]} failed")
    return response["data"]


def sheet_rows(book, tab, last_column, size):
    sheets = lark("sheets", "+info", "--spreadsheet-token", book)["sheets"]["sheets"]
    last = next(s["grid_properties"]["row_count"] for s in sheets if s["sheet_id"] == tab)
    for start in range(2, last + 1, size):
        area = f"A{start}:{last_column}{min(start + size - 1, last)}"
        data = lark("sheets", "+cells-get", "--spreadsheet-token", book, "--sheet-id", tab,
                    "--range", area, "--include", "value,comment", "--max-chars", "1950000")
        ranges = data["ranges"]
        if data["has_more"] or len(ranges) != 1 or ranges[0].get("truncated"):
            raise ValueError(f"读取 {tab} {area} 未返回完整区间")
        yield from ranges[0]["cells"]


def collect_plan(plan):
    _, tab = PLANS[plan]
    states = {}
    for uid, renewal, cell in sheet_rows(PREHEAT, tab, "C", 80):
        user = uid.get("value")
        if not user and not renewal.get("value"):
            continue
        if str(renewal.get("value")) != plan or (plan, str(user)) in states:
            raise ValueError(f"计划 {plan} 含错误计划号或重复学员")
        raw = cell.get("value")
        if raw:
            if "mergedPure" not in raw:
                raise ValueError(f"计划 {plan} 的 C 列含有不符合本轮 V2 大班格式的数据")
            state = "命中"
        elif any(token in cell.get("note", "") for token in ("TTL=-2", "导出记录明确返回空键")):
            state = "缺键"
        else:
            state = "待采集"
        states[plan, str(user)] = state
    return states


def collect_roster():
    people = set()
    cache = {}
    samples = set()
    for row in sheet_rows(STUDENTS, "a84255", "J", 180):
        values = [str(cell.get("value", "")) for cell in row]
        plan_text, user, audit = values[0], values[1], values[9]
        if not user and not plan_text:
            continue
        if not user.isdigit() or user in people:
            raise ValueError("学员清单存在无效或重复学员行")
        people.add(user)
        plans = set(plan_text.splitlines())
        for line in audit.splitlines():
            plan = next(iter(plans)) if len(plans) == 1 else line.partition(" ")[0]
            if plan not in plans or plan not in PLANS:
                raise ValueError("学员清单的计划关联需要核对")
            key = plan, user
            for state in ("命中", "缺键"):
                if "缓存" + state in line:
                    if key in cache:
                        raise ValueError("学员清单的缓存记录重复")
                    cache[key] = state
            if "样本纯续双路径一致" in line:
                samples.add(key)
    return people, cache, samples


def render():
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {plan: pool.submit(collect_plan, plan) for plan in PLANS}
        roster = pool.submit(collect_roster)
        per_plan = {plan: job.result() for plan, job in futures.items()}
        people, annotated, samples = roster.result()
    states = {key: state for rows in per_plan.values() for key, state in rows.items()}
    if not states or "待采集" in states.values():
        raise ValueError("预热表原值/缺键备注尚待补齐")
    if annotated != states:
        raise ValueError("两张表的计划、学员或缓存状态未完全对齐")
    totals = Counter(states.values())
    both_people = len({user for _, user in states})
    plan_text = []
    for plan, rows in per_plan.items():
        counts = Counter(rows.values())
        plan_text.append(f"{PLANS[plan][0]}共 {len(rows):,} 键，命中 {counts['命中']:,}，缺键 {counts['缺键']:,}，任务日志 userCount={LOG_USERS[plan]}")
    return {
        "首批判断": (f"【已验证】{RUN}两个计划按 {len(states):,} 个候选键回读，Redis 命中 {totals['命中']:,} 个、"
                     f"明确缺键 {totals['缺键']:,} 个。报名前历史样本中 {len(samples)} 个学员与计划组合的纯续 SKU 多重集双路径一致。"),
        "预热表原值": ("【已验证】DMS 的 PROD gaotu-cart_stock / DB0 回读结果已逐键归档。"
                      + "。".join(plan_text) + "。C 列保留 DMS 返回的完整字符串。明确缺键的单元格以备注标记。"),
        "学员清单覆盖": (f"【已验证】学员清单共 {len(people):,} 人，含在班候选 {both_people:,} 人。"
                          f"J 列按计划记录命中、缺键与缓存纯续条目数。{len(samples)} 个历史样本留有两条路径的对比证据。"
                          "购物车总推荐数还包括扩科与加购，完整实时结果尚待采集。")
    }


# Locate the original designated paragraphs on the first run and the managed
# paragraphs thereafter. Preserve tables, history, manual decisions and links.
ANCHORS = {
    "首批判断": "【已验证】两个计划已完成定向预热，16 名样本",
    "预热表原值": "Redis 原值回读（已验证）",
    "学员清单覆盖": "【已验证】学员清单已按一人一行写入",
}
PREFIX = {"首批判断": "【已验证】12/10 TT 正式报名两个计划按",
          "预热表原值": "【已验证】DMS 的 PROD gaotu-cart_stock / DB0 回读结果已逐键归档",
          "学员清单覆盖": "【已验证】学员清单共 "}


def fetch_doc():
    doc = lark("docs", "+fetch", "--doc", REPORT, "--detail", "with-ids")["document"]
    root = ElementTree.fromstring("<root>" + doc["content"] + "</root>")
    if [h.text for h in root.findall("h1")] != SECTIONS:
        raise ValueError("巡检文档目录已变化")
    return doc["revision_id"], root


def update(paragraphs):
    for label, value in paragraphs.items():
        revision, root = fetch_doc()
        matches = [p for p in root.findall("p")
                   if "".join(p.itertext()).startswith((ANCHORS[label], PREFIX[label]))]
        if len(matches) != 1:
            raise ValueError("巡检文档找不到唯一段落：" + label)
        if "".join(matches[0].itertext()) != value:
            content = escape(value)
            if label == "首批判断":
                content = f"<b>{content}</b>"
            result = lark("docs", "+update", "--doc", REPORT, "--command", "block_replace",
                          "--revision-id", str(revision), "--block-id", matches[0].get("id"),
                          "--content", f"<p>{content}</p>")
            if result["result"] != "success":
                raise RuntimeError("巡检文档只完成部分写入：" + label)
    revision, root = fetch_doc()
    actual = {"".join(p.itertext()) for p in root.findall("p")}
    if not set(paragraphs.values()) <= actual:
        raise ValueError("巡检文档回读不一致")
    print(f"已回读巡检文档 revision {revision}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="回写现有巡检结论并重新读取核对")
    args = parser.parse_args()
    paragraphs = render()
    print(json.dumps(paragraphs, ensure_ascii=False, indent=2))
    if args.apply:
        update(paragraphs)
