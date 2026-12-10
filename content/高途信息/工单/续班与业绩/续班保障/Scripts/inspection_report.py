#!/usr/bin/env python3
"""Refresh the existing TT 12/11 inspection doc from its two Feishu sheets.

Run after the preheat and student sheet jobs finish. Without --apply the script
only reads the two sheets, validates coverage and prints the report paragraphs.
"""
import argparse
import json
import re
import subprocess
import time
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
    for attempt in range(6):
        result = subprocess.run(["lark-cli", *argv, "--as", "user"], text=True, capture_output=True)
        if (not result.returncode or argv[:2] != ("sheets", "+cells-get")
                or "99991400" not in result.stderr or attempt == 5):
            break
        time.sleep(2**attempt)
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
    records = set()
    active = set()
    comparisons = Counter()
    cart_results = Counter()
    for row in sheet_rows(STUDENTS, "a84255", "L", 180):
        values = [str(cell.get("value", "")) for cell in row]
        plan, user = values[:2]
        if not plan and not user:
            continue
        key = plan, user
        if plan not in PLANS or not user.isdigit() or key in records:
            raise ValueError("学员清单的计划与学员组合无效或重复")
        records.add(key)
        statuses = set(values[6].splitlines())
        if not statuses or not statuses <= {"在班", "退班"}:
            raise ValueError("本轮学员清单包含未核实的在班状态")
        if "在班" in statuses:
            active.add(key)
        if values[7].isascii() and values[7].isdigit():
            cart_results["H已采集"] += 1
        elif values[7] not in ("", "未采集"):
            raise ValueError("H 列应为实时 gradeClazzList 的长度或未采集")
        result = values[8]
        if result == "无推荐（本计划前置班均已退班）":
            if statuses != {"退班"}:
                raise ValueError("退班无推荐要求本计划前置班均已退班")
            result = "无推荐"
        detail = re.fullmatch(r"(有推荐|无推荐)（纯续为空，扩科 ([0-9]+)）", result)
        if detail:
            result = detail[1]
            if (int(detail[2]) > 0) != (result == "有推荐"):
                raise ValueError("I 列有无推荐与该格的扩科数不符")
        if result not in {"有推荐", "无推荐", "预热纯续为空，实时总数未采集", "实时纯续为空，扩科未采集", "未采集"}:
            raise ValueError("I 列购物车结果无效")
        cart_results[result] += 1
        if result == "无推荐" and statuses == {"退班"}:
            cart_results["全部退班正常无推荐"] += 1
        for column, cost in zip(("realtimeCostMs", "preheatCostMs"), values[10:12]):
            if cost in ("", "未采集"):
                continue
            if not (cost.isascii() and cost.isdigit()):
                raise ValueError(f"{column} 应为实际耗时毫秒数或留空")
            cart_results[column] += 1
        if values[9] not in {"一致", "不一致", "未比对"}:
            raise ValueError("J 列一致性判定无效")
        comparisons[values[9]] += 1
    return records, active, comparisons, cart_results


def render():
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {plan: pool.submit(collect_plan, plan) for plan in PLANS}
        roster = pool.submit(collect_roster)
        per_plan = {plan: job.result() for plan, job in futures.items()}
        records, active, comparisons, cart_results = roster.result()
    states = {key: state for rows in per_plan.values() for key, state in rows.items()}
    if not states or "待采集" in states.values():
        raise ValueError("预热表原值/缺键备注尚待补齐")
    if active != set(states):
        raise ValueError("两张表的在班计划与学员键未完全对齐")
    totals = Counter(states.values())
    both_people = len({user for _, user in states})
    people = {user for _, user in records}
    measured = cart_results["H已采集"]
    withdrawn_empty = cart_results["全部退班正常无推荐"]
    compared = comparisons["一致"] + comparisons["不一致"]
    plan_text = []
    for plan, rows in per_plan.items():
        counts = Counter(rows.values())
        plan_text.append(f"{PLANS[plan][0]}共 {len(rows):,} 键，命中 {counts['命中']:,}，缺键 {counts['缺键']:,}，任务日志 userCount={LOG_USERS[plan]}")
    return {
        "首批判断": (f"【已验证】{RUN}两个计划按 {len(states):,} 个候选键回读，Redis 命中 {totals['命中']:,} 个、"
                     f"明确缺键 {totals['缺键']:,} 个。缓存与实时纯续 SKU 多重集已比对 {compared:,} 个组合，"
                     f"{comparisons['一致']:,} 个一致，{comparisons['不一致']:,} 个不一致。"),
        "预热表原值": ("【已验证】DMS 的 PROD gaotu-cart_stock / DB0 回读结果已逐键归档。"
                      + "。".join(plan_text) + "。C 列保留 DMS 返回的完整字符串。明确缺键的单元格以备注标记。"),
        "学员清单覆盖": (f"【已验证】学员清单共 {len(records):,} 个计划与学员组合，跨计划去重 {len(people):,} 人，"
                          f"其中在班 {both_people:,} 人。每行一个计划和一个学员。在班状态按关联显示在班或退班。"
                          f"H 列按实时购物车 gradeClazzList 的长度统计，{measured:,} 行有实测、{len(records)-measured:,} 行未采集。"
                          f"I 列按纯续与扩科明细判定，有推荐 {cart_results['有推荐']:,} 行，无推荐 {cart_results['无推荐']:,} 行。"
                          f"无推荐中，本计划前置班均已退班的 {withdrawn_empty:,} 行属正常，其余 {cart_results['无推荐'] - withdrawn_empty:,} 行待核。"
                          f"另有 {cart_results['预热纯续为空，实时总数未采集']:,} 行仅确认预热纯续为空，"
                          f"{cart_results['实时纯续为空，扩科未采集']:,} 行仅确认实时纯续为空，{cart_results['未采集']:,} 行未采集 I 列。"
                          f"K 列实时耗时 realtimeCostMs 有 {cart_results['realtimeCostMs']:,} 行实测，"
                          f"L 列预热耗时 preheatCostMs 有 {cart_results['preheatCostMs']:,} 行实测，单位均为毫秒。"
                          f"J 列按缓存与实时纯续 SKU 多重集判定，一致 {comparisons['一致']:,} 行，"
                          f"不一致 {comparisons['不一致']:,} 行，未比对 {comparisons['未比对']:,} 行。")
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
