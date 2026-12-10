#!/usr/bin/env python3
"""续班购物车预热一致性对比（PROD/TEST 通用，走 cart 调试域名，无需登录）。

用法：
  python3 preheat_compare.py --plan 18504616568160704 --plan 18503794180227520 \
      --users-file samples.txt [--domain https://api.gaotu.cn] [--out result.json]

samples.txt 每行：userId<TAB>renewalNumber（TAB 或逗号分隔均可），或只写 userId 并配合 --plan。

原理：POST {domain}/cart/test/renewal/debugInfo，path=both 一次拿两条链路：
  - v1 = 老链路，主计划走预热缓存 renewal:preheat:{plan}:{userId}
  - v2 = 新链路，实时现算（主从合并）
比较两侧纯续（pure）的 productSkuNumber 多重集；同时回读 preheatCache.keyExists/TTL，
确认预热是否真的落到了该学员身上。

注意：
  - 该域名是测试/调试入口，不鉴权；线上业务流量不走这里。
  - 生产环境 preheatCache 是否可读、checkConsistency 是否可用受 Apollo
    renewal.preheat.compare.enabled 控制（默认 false，需发布权限才能开）。
    本脚本不依赖该开关，用 v1/v2 双路径自行对比。
"""
import argparse, collections, json, ssl, sys, urllib.request

def build_opener(proxy):
    ctx = ssl._create_unverified_context()
    handlers = [urllib.request.HTTPSHandler(context=ctx)]
    if proxy:
        handlers.append(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    return urllib.request.build_opener(*handlers)

def debug_info(opener, domain, user, plan, path="both"):
    body = json.dumps({"userId": str(user), "appointUserId": None, "renewalNumber": str(plan),
                       "path": path, "includeBCart": False, "sellerId": None,
                       "checkConsistency": False, "includeBResult": False, "bFromC": 1}).encode()
    req = urllib.request.Request(domain.rstrip("/") + "/cart/test/renewal/debugInfo",
                                 data=body, method="POST",
                                 headers={"content-type": "application/json"})
    with opener.open(req, timeout=180) as r:
        return json.loads(r.read())

def skus(node):
    return [str(x.get("productSkuNumber")) for x in (node or {}).get("pure") or []]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", default="https://api.gaotu.cn")
    ap.add_argument("--proxy", default="http://127.0.0.1:8888")
    ap.add_argument("--plan", action="append", default=[])
    ap.add_argument("--users-file", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    opener = build_opener(args.proxy)
    rows = []
    for line in open(args.users_file, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p for p in line.replace("\t", ",").split(",") if p]
        if len(parts) >= 2:
            rows.append((parts[0], parts[1]))
        elif args.plan:
            rows.append((parts[0], args.plan[0]))
        else:
            print("skip: %s" % line, file=sys.stderr)

    out = []
    for user, plan in rows:
        try:
            resp = debug_info(opener, args.domain, user, plan)
            d = resp.get("data") or {}
            v1, v2 = d.get("v1") or {}, d.get("v2") or {}
            pc = d.get("preheatCache") or {}
            a, b = skus(v1), skus(v2)
            rec = {"plan": plan, "user": user, "code": resp.get("code"),
                   "preheat_key": pc.get("key"), "preheat_exists": pc.get("keyExists"),
                   "preheat_ttl": pc.get("ttlSeconds"),
                   "v1_pure": a, "v2_pure": b,
                   "same": collections.Counter(a) == collections.Counter(b),
                   "only_v1": sorted(set(a) - set(b)), "only_v2": sorted(set(b) - set(a))}
        except Exception as e:  # 单条失败不中断批量
            rec = {"plan": plan, "user": user, "error": repr(e)}
        out.append(rec)
        print(json.dumps(rec, ensure_ascii=False))

    same = sum(1 for r in out if r.get("same"))
    hit = sum(1 for r in out if r.get("preheat_exists"))
    print("\n汇总: 样本 %d, 一致 %d, 预热 key 命中 %d" % (len(out), same, hit))
    if args.out:
        json.dump(out, open(args.out, "w"), ensure_ascii=False, indent=1)
    return 0 if same == len(out) else 1

if __name__ == "__main__":
    sys.exit(main())
