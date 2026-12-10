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
   - `renewal-v2 preheat plan users, renewalNumber=..., userCount=N` → 本计划进入逐人处理前的去重候选人数
   - `renewal-v2 preheat plan done, renewalNumber=...` → 计划跑完
   - 出现 `skip, renewalNumber=...` → 被上面 4 条之一挡掉，看同一行的 dto
2. **抽样回读**：调调试接口（见下）看 `preheatCache.keyExists=true`、`ttlSeconds`（TTL 上限 **26h**，也就是预热只保一天）。

> `userCount` 与业务口径（如「1.8w」）对不上时先别下结论：先按业务要求统计前置课已付订单用户，并对照运行版本的订单状态集合、逐计划去重方式与跨计划交集。业务侧另行确认分母。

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

### 普通购物车返回、强制实时计算与 Apollo

**已验证（cart 生产版本 `a2b5d249`）**：学员清单脚本自行对比 Redis 与实时结果，无需发布 `renewal.preheat.compare.enabled`。

| 清单字段 | 数据来源与判定 |
|---|---|
| H 购物车推荐课程数 | 使用能确认所属计划和学员的成功实时购物车回包，记录 `gradeClazzList` 数组长度。仅有 SKU 或其他明细计数时，H 保留“未采集”。 |
| I 购物车结果 | 按有效购物车回包的纯续、扩科明细判有无推荐，加购不计。部分结果按实际证据标记。全退班豁免见下节。 |
| K、L 两条链路耗时 | 从该计划学员对应的实际回包中分别读 `realtimeCostMs` 和 `preheatCostMs`，单位毫秒。缺失留空，有效零值计入实测。 |
| J 预热一致性 | 普通 C 端的 `getRenewalDetailForC` 在 V2 打开时传入 `skipPreheatRead=false`，允许读预热快照。独立计算的一侧取 `getRenewalDetailForCForced` 的成功 V2 结果，该方法传入 `skipPreheatRead=true`。按同一计划和学员，将实时纯续 SKU 与 Redis `mergedPure.entries` 中的纯续 SKU 按出现次数比较。两侧齐备才能填“一致”或“不一致”。 |
| 服务内置比较 | 独立入口 `GET /cart/web/renewal/preheatCompare` 和调试接口的 `checkConsistency=true` 都受 `renewal.preheat.compare.enabled` 控制。V2 比对流程先强制实时计算，再对目标学员预热，再读预热路径并比较。已有键也会经过预热；有纯续条目时覆盖值并重置 TTL，条目为空时删除该计划和学员的键。检查先前批次留下的缓存时，用 DMS 归档原值对照独立实时结果。 |

证据见 `RenewalV2Service.getRenewalDetailForC / getRenewalDetailForCForced`、`RenewalDebugService.computePath / checkConsistency` 和 [学员清单脚本](../Scripts/student_roster.py)。12/10 回读时有 17 个计划学员组合具备两侧证据，17 组一致。用户举例的计划与本轮两个 TT 计划不同，未对该示例请求做线上复验。

服务端已产生的生产对比回执可以用学员清单脚本的 `--compare-export` 导入。JSONL 每行提供 `env`、`plan`、`user`、`observed_at`、`trace_id`、`request`、`response`，其中 `env` 为 `prod`。脚本按计划和学员核对回执身份，分别汇总本次重新预热的对比和原缓存的对比结果。

### 全部前置班已退班时的无推荐提醒

按续班计划号和学员 ID 核对该计划全部前置课程的有效学籍关联。关联至少有一条、状态全部为退班，且该学员成功回包确认纯续和扩科均为 0 时，H 按实时返回的年级组数填写，I 记“无推荐（本计划前置班均已退班）”。计入实测和正常无推荐，跳过无推荐提醒。同一学员在另一个计划的状态独立判断。仅有退班记录而缺少成功回包时，H 和 I 保留“未采集”。J 继续按原缓存与实时纯续 SKU 的证据判定。

【已验证】12/10 18:01:32.532，暑整秋计划示例的两条前置辅导班学籍均为退班。同一 TID `798ca0ad-0ec0-437e-87ef-c673c1ad1aed.0.1` 的成功实时回包省略了课程列表，服务日志记录 `preCourseOrderInfoDTOS-is-empty`，确认推荐数为 0。该学员在整秋寒的学籍仍为在班。[暑整秋学员清单第 15,439 行](https://gaotuedu.feishu.cn/wiki/ZER4w6XHxi8okGkbreLcxVFknFe?sheet=a84255&range=G15439:J15439)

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
- 12/10 交接记录中一次普通 C 端购物车请求返回 700「请重新登录」。判断具体请求时，同时核对业务返回码、响应归属和明细完整性。
- 双 park：两个计划都挂着 `renewal_link` 的联报模板（product_type=23，11 个联报商品），预热按联报口径算，商品数会比纯续多。

### 2026-12-10 TT 收尾核对

- **已验证**　逐计划核对前置课和已付订单后，再计算跨计划去重数。此次状态 2 为 8,729 + 3,159 计划人次，交集 19 人，合计 11,869 人。运行版本大班默认取状态 2、7，复算 8,731 + 3,159。业务公告只给“总量级 1.8w”，统计单位由业务确认。
- **已验证**　SLS 的 `userCount` 是计划内候选人数。此次日志为 8,726 + 3,159，TID `cart_gaotu100_com.41190.17968830757430001`。候选数、计划 done、任务 handleCode 和实际写键分别核验。空推荐可能正常删键，历史 16/16 命中只能代表样本。
- **推断未验证**　暑整秋已付人数比日志多 3 人。若出现此类差额，查 cart 翻页请求和订单计页 SQL 的状态条件，并取得同一执行时段的分页证据。本次未取得分页边界，未证实差额原因。
- **已验证**　业务公告用于开抢值守；按 `p.number=n.process_number` 查配置时，同时列出流程 type 和节点 type。两个计划的 type=3 报名节点挂在 type=2 流程下。业务 12/20 24:00 收口，库内报名节点到 12/21 23:59，是否延长值守须由业务和产品确认。
- **已验证**　调试耗时需写明观测层和样本。此次 SLS nginx 的 35 次 POST 均返回 HTTP 200，均值 261.1 ms、近似 P95 799 ms。16 名预热样本另行核对。历史表内只保留响应摘要，核对在班资格要查班级关系。
- **推断未验证／没做**　若首批键未续刷，按 26h 估算于 12/11 16:13 左右到期。下次刷新应在首批键到期前，完成后回读。每日方案待定；12/11 10:00 实际 RT、错误率和命中待观测。14 时回读 compare 草稿 984952 为 true，发布端当时未配置。12/10 17:11:53 config-server 复核 PROD/default/application 已发布 true，对应发布记录 720603，前版 719303，发布人 tangwen01。

[本次 SQL 与证据](../../../../需求/【A-续班-20261102】企微封禁优化%20+%20EM纯续推荐范围调整/verify.md) · [巡检结论](https://gaotuedu.feishu.cn/wiki/ZXv0waDybiWIRRkmAEAcYzLfncc)

### 12/10 对比接口重热抽样与缺键复查

- 【已验证·TEST 调用】12/10 16:33–16:34，调用 preheatCompare 核对 4 个已建的测试样本。4 次均返回 consistent=true、diffs 为空。纯续＋扩科推荐数分别为 3、3、2、1，本次未出现空购物车。此接口比较本次重新预热与本次实时计算；非空写入覆盖旧键并重置 TTL，空纯续会删除该学员在该计划的键。该项单列为测试环境证据。
- 【已验证·PROD 原缓存】16:33–16:34 各抽一个计划学员，暑整秋的 7 条及整秋寒的 4 条纯续 SKU 均与各自已归档的实时计算结果一致。两键 TTL 为 85,148 秒和 85,226 秒。暑整秋的 6 个已知缺键再次 GET 无数据、TTL=-2；其中学员清单第 17,246 行在 14:13:50.055 有纯续结果为空的执行日志，其余 5 行缺键原因待核。第 17,246 行 I 列已补记“预热纯续为空，实时总数未采集”，其余 5 行 I 列为“未采集”。这 6 行 H 列均为“未采集”，J 列均为“未比对”。此次生产抽查未重新预热，生产覆盖仍为 17 组比对。

### 12/10 学员清单最终统计口径

- 【已验证·全清单缓存与推荐计数】12/10 17:21:35–17:24:20，DMS 在 PROD DB0 对预热候选以外的 5,567 个计划学员组合逐键执行 GET、TTL。暑整秋 5,487 个、整秋寒 80 个都返回无数据且 TTL=-2。连同 15:35–15:40 核对的 11,890 个候选，当日分时读取覆盖 17,457 个组合，11,884 个有缓存原值，5,573 个在读取时缺键。缺键只能确认当时的缓存状态，推荐总数仍取成功的购物车回包。
- H 列写成功实时购物车回包的 `gradeClazzList` 数组长度。一个年级组有多条推荐也只计一组。I 列独立核对各组的纯续和扩科明细，有任一条即为“有推荐”，两类均已确认空才为“无推荐”。J 列比较缓存与独立实时纯续 SKU 的多重集。K、L 分别写同一计划学员实测的 `realtimeCostMs`、`preheatCostMs`（毫秒），缺少任一字段则该格留空，返回 0 毫秒保留 0。
- 【已验证·12/10 清单回读】H 列取得 21 组年级组数，K、L 各有 2 个实测值。第 41 行 H=1，实时 687 ms、预热 11 ms。第 15,439 行 H=0，实时 185 ms、预热 10 ms。第 41 行 17:13 的较早回包实测为 425/13 ms，清单采用较新回包。普通调试请求的网关或链路耗时另行统计。

- **已验证**　清单以续班计划号和学员 ID 为唯一行键，共 17,457 行、14,237 名学员。A 列每行只写一个计划号。多门前置课在同计划内对应展示，G 列按班记录在班或退班。
- **已验证**　可续标记取自 PROD 259 的 gaotu_stat.performance_regular_can_renewal_sign_x.can_renewal_status。按辅导班和学员匹配订单判定，同一键有多条时优先取状态 1、2、8。清单保留的 30,615 条班级关联中，18,239 条有源判定，12,376 条在对应辅导班无判定记录。原 ES 花名册缺少的关联中有 1,782 条在源表查到判定。
- **已验证·12/10 16:54 旧口径快照**　当时 H 列取纯续与扩科明细条数之和。J 列逐计划、逐学员比较 Redis 快照与实时计算的纯续 SKU 多重集，相同为“一致”，有差异为“不一致”，任一侧缺证据为“未比对”。截至 16:54，对 17,457 个计划与学员组合全量核对生产回包。19 行取得购物车总数（0–7），17,438 行尚缺。第 13,752 行常规 C 端回包为纯续 1、扩科 0，TID 为 db493b97-fd0a-4b1f-8f51-db01f7cee939.0.1，仅用于 H 与 I。第 14,335 行的实时响应确认纯续 0、扩科 0，TID 为 4caa5a07-a22a-4037-83ac-322ed53cdea0.0.1。缓存与实时纯续比对 17 行均一致，另 17,440 行未比对。

### 12/10 DMS 全量回读及三份交付

- **已验证**　12/10 15:35:08–15:40:28（北京时间），DMS 在 DB0 逐键核对 11,890 个候选，命中 11,884 个，另 6 个 GET 无数据且 TTL=-2。暑整秋 8,725/8,731，整秋寒 3,159/3,159。完整原值已回填预热表并回读，命中的 mergedPure.entries 共 15,698 条（11,422 + 4,276）。16 个抽样键内的纯续 SKU 与 14 时历史实时结果 16/16 一致。
- **已验证／推断未验证**　6 个缺键均为暑整秋在班学员。按订单状态，5 人有状态 2 的已付订单，1 人仅有状态 7。14:13:50.055 在本次任务 TID cart_gaotu100_com.41190.17968830757430001 查到其中 1 人 conditionExecute end result is empty，运行版本对空纯续删除旧键。其余 5 人缺少当次逐人取数证据，分页差异仍为线索，根因未验证。
- **已验证**　365 天查询权限工单 15654 已完成。初次 34 批 2,380 键由 DMS 页面取回，余下 9,510 键通过同一 DMS HTTPS 接口读取；两张表逐格回读。H 栏的 16 个历史数是纯续条数。完整购物车总课程数还需独立的实时购物车结果，现有全量快照可核对纯续、键存在和缺键。


每个飞书交付物有一个脚本。为新一轮回读指定新快照目录；复核同轮数据可复用其已有快照。Redis 上下文格式和工单路径见冷库 redis-query。三条命令从本手册的同级 Scripts 目录运行。

```bash
~/.local/mcp-servers/venv/bin/python preheat_sheet_import.py --snapshot-dir "$REDIS_SNAPSHOT" --context "$DMS_CONTEXT" --apply
~/.local/mcp-servers/venv/bin/python student_roster.py --collect --snapshot-dir "$ROSTER_SNAPSHOT" --redis-dir "$REDIS_SNAPSHOT" --cart-since "$CART_SINCE" --observations-out "$CART_SAMPLES" --apply
python3 inspection_report.py --apply
```

`CART_SINCE` 是要查的北京时间起点，脚本调用青舟 get_log_v2 分页读取该窗口内已发生的购物车响应。运行时校验请求和返回的计划、学员及状态，再分别从可核实的实时购物车取年级组数、从纯续与扩科明细判有无推荐，并用实时纯续 SKU 与 Redis 比对。 `CART_SAMPLES` 保存通过验证的实测记录、时间和 trace_id。可用 --samples 复用这些记录，或用 --response-export 导入其他授权巡检响应。缺少实时证据时保留已有记录，Redis 的值不能重建实时购物车。首次归档后可复用当次目录，学员脚本省略 --collect，两张表使用 --verify 只读校验。结论脚本直接读两张飞书表，保留原有五节及人工决策，更新汇总并回读。

### 12/10 全量学籍与原始返回数据

- **已验证 · DMS 回读**　12/10 15:12–15:13（北京时间），DMS 的 prod 应用 gaotu-cart 对应实例 gaotu-cart_stock（r-2zee635504fa2f54），页面已选 DB0；Apollo PROD/default 的 redis namespace 已发布 redis.visit.db=0，redis.host 与实例 ID 一致。当前账号张泽灵在 DMS 查询时收到“您暂无权限，是否申请权限？”。本轮取得 Redis 原值 0 条，TTL 未返回，命中数和缺键数均无法统计。两计划 11,890 行仍待原值，既有 16 份 SKU 对比摘要保存在样本单元格备注。 [DMS 查询页](https://sre.baijia.com/dms/redisTools/redisQuery)

- 【已验证】学员清单已按一人一行写入 14,237 行，分 80 批逐格回读 A–J。A–G 涵盖 21 门前置课的学员、课程、班级、辅导班、在班状态与可续标记。查询正式花名册后分别标记有值、无判定记录、花名册无记录。H–J 保留 16 名学员的实测结果，其余显示“未采集”。

- **已验证**　PROD 学籍表按 21 门前置课查得 42,093 条未删除的学籍关系。跨计划去重 14,237 人，在班 11,870 人。暑整秋有学籍 14,218 人、在班 8,731 人，整秋寒有学籍 3,239 人、在班 3,159 人。按计划相加为 17,457 学籍人次，1.8w 是否采用此口径仍待业务确认。逐计划比对，在班集合与当前订单状态 2、7 的学员集合完全一致。
- **已验证**　现有预热表两子表 A/B 合计 11,890 行已逐键回读，暑整秋 8,731、整秋寒 3,159。两个计划共有 20 名重复学员。11/19 表 C 列按前置课组织，包含活动号、班级号、SKU、选中状态和报名状态。12/10 原采样脚本在客户端提取 SKU 并计算 same，再记录缓存是否存在；16 个摘要已移至各自 C 单元格的备注。
- **已验证／没做**　cart 的预热缓存探针只执行 hasKey、getExpire。V2 大班写入的 Redis string 含按课的对象和 mergedPure。未取得本轮原始 value，C 列空白保留为待采集。历史表是否来自直接 Redis 导出仍缺源脚本。知识库脚本 `Scripts/preheat_sheet_import.py` 可校验已授权导出的 key/value JSONL，按计划和学员逐批写入、逐格读回，区分未采集、明确缺键与原值，保留大整数原文。
