# 续班保障 · 续班购物车预热（v2 新链路）与一致性对比 SOP

> **只解决**：正式报名/大续班前，把「续班购物车推荐」提前算好写进缓存，并证明**预热结果 = 实时结果**。
> 关联：[续班大促压测保障流程](续班大促压测保障流程.md)、需求归档 `【A-续班-20261102】企微封禁优化 + EM纯续推荐范围调整`。
> 首次沉淀：2026-12-10（TT 12-11 正式报名，两计划 11885 人）。

## 一、一句话流程

```
确认开关 → 查计划落点 → 触发 xjob 13509（传 renewal_number 数组）
        → 看日志 userCount / done → 调试域名跑 v1(读缓存) vs v2(实时) 对比
```

## 二、前置检查（都是只读，别跳过）

| # | 查什么 | 怎么查 | 判据 |
|---|---|---|---|
| 1 | 预热/读取开关 | `apollo_get_key` cart.gaotu100.com / PROD：`renewal.preheat.v2.enabled`、`renewal.recommend.v2.enabled`、`renewal.preheat.v2.prefix.enabled` | 前两个 `true`；prefix **未配=默认 false**，写真实 key `renewal:preheat:{plan}:{user}`（线上 C 端读的就是它）。prefix=true 只用于测试隔离 |
| 2 | 任务是否存在/是否在跑 | `xjob_list_jobs -k handler=RenewalV2JobHandler -k env=prod` | job **13509**（cart.gaotu100.com，jobGroup 596「库存/购物车」）。`triggerStatus 0=已停止`：**线上默认不跑，必须手动触发** |
| 3 | 执行器在线 | `xjob_list_groups -k keyword=库存 -k env=prod` | 取 `addresses` 里在线 IP 拼 `:9999`，离线地址会 triggerCode=500 |
| 4 | 计划 ID 是什么 | `gaotu.process_config`（cluster 71 / gaotu） | 群里给的「续班计划ID」是 **`renewal_number`**，不是 `number`（流程号）。每个 renewal_number 通常有 type=3 / type=2 两条 process |
| 5 | 会不会被 Job 跳过 | 代码 `RenewalV2JobHandler:67-80` | 4 条：`renewalMasterDTO` 为空、`preCourseList` 为空、`renewalLinkActivityDTO.activityNumber` 为空、`isTestData=1`。活动号查 `gaotu.renewal_link_activity`（按 process_number） |
| 6 | 传参能不能留空 | 代码 `RenewalV2JobHandler:51-57` | **留空=跑全量**（`RenewalBizMapper.ListRenewalNumber`：node_config `type=3` 且 `begin < now+24h`、`end >= now`）。定向预热**必须**显式传数组 |

## 三、触发预热（PROD）

```bash
cd ~/.local/mcp-servers
./mcpcli.py xjob_admin xjob_trigger_job -k job_id=13509 -k env=prod \
  -k execute_address=10.243.12.183:9999 \
  -k 'executor_param=["<计划A>","<计划B>"]' -k confirm=true
```

- 参数是 **JSON 数组字符串**，元素为 renewal_number（大数不加引号会被截断，务必写成字符串）。
- 一次传多个计划 = 同一台机器**串行**跑完；两个计划量大且要并行时，拆成两次触发、各指定不同执行器 IP（job 默认路由「第一个」）。
- 触发的 `code 200` 只是**调度成功**，业务结果看 `xjob_job_logs` 的 `handleCode`（0 进行中 / 200 成功 / 500 失败）。
- 实测吞吐（2026-12-10）：**8726 人 ≈ 55s**，3159 人 ≈ 20s；两计划合计 11885 人、约 75s。
- 注意 cart 的 CPU：全量计划一次跑会拉高 cart CPU，压测前跑要跟扩容计划对齐。

## 四、验证预热真的落库

两条独立证据，缺一不可：

1. **服务端日志**（SLS，`queryStr='"<计划号>" AND messages: preheat'`）：
   - `renewal-v2 preheat plan users, renewalNumber=..., userCount=N` → 这次到底覆盖多少人
   - `renewal-v2 preheat plan done, renewalNumber=...` → 计划跑完
   - 出现 `skip, renewalNumber=...` → 被上面 4 条之一挡掉，看同一行的 dto
2. **抽样回读**：调调试接口（见下）看 `preheatCache.keyExists=true`、`ttlSeconds`（TTL 上限 **26h**，也就是预热只保一天）。

> `userCount` 与业务口径（如「1.8w」）对不上时先别下结论：预热范围是「前置课的**已付**订单用户」，和报名人次、可续人数不是同一个口径。

## 五、预热 vs 实时一致性对比（prod 安全做法）

**不要**为了对比去关 `renewal.recommend.v2.enabled`（那是全站读路径回退）。用调试域名一次拿两条链路：

```bash
python3 Scripts/preheat_compare.py --plan <计划号> --users-file samples.txt --out result.json
```

- 接口：`POST https://api.gaotu.cn/cart/test/renewal/debugInfo`，**不需要登录**（调试入口，线上业务流量不走它）。
- 请求体：`{"userId","renewalNumber","path":"both","includeBCart":false,"checkConsistency":false,"bFromC":1}`
- `path=both` 一次返回 `data.v1`（老链路，主计划读预热缓存）与 `data.v2`（新链路，实时现算主从合并）。
- 判据：两侧 `pure[].productSkuNumber` **多重集完全一致**；`only_v1/only_v2` 必须为空。
- 已知设计内差异（不算失败）：纯从学员（预热只处理主计划自己的学员）、老链路展示层跳过从计划的 23/51 组合条目。
- 样本来源：按计划的前置课号去订单库捞已付用户（`gaotu.order_info`，cluster 298 / `gaotu-order-prod`，`order_status=2`）。调试接口还能直接看计划配置：拿任意 userId 调一次就能读到 `topology.mainPlan.courseNumbers`（前置课）与 `type`（2=小班、1=大班）。

### 2026-12-10 实测结果（TT 两计划）

| 计划 | 类型 | 前置课 | 预热人数 | 对比样本 | 一致 |
|---|---|---|---|---|---|
| 暑整秋 18504616568160704 | 大班 / 联报23 | 11 门（暑假） | 8726 | 8 | 8/8 |
| 整秋寒 18503794180227520 | 大班 / 联报23 | 10 门（秋） | 3159 | 8 | 8/8 |

16/16 sku 一致，16/16 预热 key 命中（TTL ≈ 93300s）。

## 六、`checkConsistency`（内置一致性校验）用不了时怎么办

调试接口支持 `checkConsistency=true`（返回 `data.compare`，并在内部**触发一次预热写入**），但受 Apollo `renewal.preheat.compare.enabled` 控制，代码默认 **false**：

- 想开就要在 cart.gaotu100.com / PROD 改并**发布**；当前账号 `zhangzeling` 对 cart/PROD **只有改草稿权限、没有发布权限**（`apollo_release` 返回 HTTP 403，负责人 lijianxiang）。
- 所以线上常规做法就是本文第五节的 `path=both` 自行对比，不依赖这个开关。
- 若有人把 `renewal.preheat.compare.enabled` 留成**未发布的草稿**，记得别误发布。

## 七、授权口径（2026-12-10 owner 确认，下次同类不必再问）

在**续班保障/预热**场景下，以下动作已获授权，可直接执行并事后汇报：

1. 只读查 PROD：Apollo 配置、MySQL（product/order/cart 库）、SLS 日志、xjob 调度记录。
2. 触发 PROD xjob **13509** 做定向计划预热（自选在线执行器、显式传 array 参数）。
3. 调用调试域名 `https://api.gaotu.cn/cart/test/renewal/debugInfo` 做取样与一致性对比（只读 + 单用户预热写入）。
4. 临时改 cart/PROD 的 `renewal.preheat.compare.enabled`（草稿层面）；**发布仍受权限限制**，需找负责人。
5. 预热与对比的结论同步进飞书「正式报名-推荐预热」目录与本案例库。

仍然要**先问**的：改 `renewal.recommend.v2.enabled` / `renewal.preheat.v2.enabled` 这类影响线上读路径的开关、启动/停止定时任务、以及任何下单/支付类写操作。

## 八、坑位记录

- **参数留空=全量**，最容易误伤；定向预热一定显式传数组，元素用字符串。
- **计划ID 是 renewal_number**，不是 process_config.number；两者都是十几位大数，肉眼分不出。
- **TTL 26h**：预热只在一天内有效，窗口跨多天时每天都要刷（或恢复 job 13509 的每日 01:30 调度；恢复后空参数=全量，注意 CPU）。
- `/web/renewal/cart?appointUserId=` 在 PROD 走网关会 700「请重新登录」，虽然 `renewal.cart.debug.appoint-user.enabled=true`；取样统一走调试域名，别在网关上折腾。
- 双 park：两个计划都挂着 `renewal_link` 的联报模板（product_type=23，11 个联报商品），预热按联报口径算，商品数会比纯续多。
