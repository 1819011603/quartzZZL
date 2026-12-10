## 2026-12-10 PROD 正式报名预热（TT 小学直播：暑整秋 + 整秋寒）

- **背景**：TT 小学直播渠道 12/11 10:00 开启正式报名（窗口至 12/20 24:00，量级 1.8w），需提前给两个续班计划做购物车预热。
- **计划**：暑整秋 `18504616568160704`（process 18504851691536832/type3、18504905149383552/type2；活动号 592124359395512320；前置课 11 门）；整秋寒 `18503794180227520`（process 18503954516411264/type3、18504525153173952/type2；活动号 592124715387084800；前置课 10 门）。两者均大班、productType=23 联报、无关联从计划。
- **开关（PROD 实读）**：`renewal.preheat.v2.enabled=true`、`renewal.recommend.v2.enabled=true`、`renewal.preheat.v2.prefix.enabled` 未配置（默认 false → 写真实 key `renewal:preheat:{plan}:{user}`）。
- **执行**：xjob 13509 `RenewalV2JobHandler`（jobGroup 596，此前 triggerStatus=0 已停止、近 7 天无调度），单台 `10.243.12.183:9999`，参数 `["18504616568160704","18503794180227520"]`，`handleCode=200 成功`。日志：暑整秋 `userCount=8726`（14:12:55→14:13:50 done）、整秋寒 `userCount=3159`（14:14:09），合计 11885。
- **一致性对比**：`POST https://api.gaotu.cn/cart/test/renewal/debugInfo`（调试域名，免登录）`path=both` 一次取 v1（老链路读预热缓存）与 v2（实时现算）。样本按前置课已付订单各取 8 人：纯续 `productSkuNumber` 多重集 **16/16 一致**，预热 key 命中 16/16，TTL≈93300s。脚本已沉淀 `工单/续班与业绩/续班保障/Scripts/preheat_compare.py`，SOP 见 `续班保障/排查/续班购物车预热与一致性对比SOP.md`。
- **已验证·12/10 14 时快照**：`renewal.preheat.compare.enabled` 在 PROD 当时仅成功暂存草稿 `true`，`apollo_release` 被 403 拒绝（账号 zhangzeling 对 cart/PROD 无发布权限，负责人 lijianxiang），故内置 `checkConsistency` 未启用，改用 v1/v2 双路径对比；线上读路径开关全程未动。
- **待确认**：①预热覆盖 11885 与业务口径 1.8w 的口径差异（预热=前置课已付用户，非报名人次）；②业务窗口 12/11 10:00–12/20 24:00 与库内 type=3 报名节点 11-24 14:01→12-21 23:59 不一致；③TTL 26h，窗口跨 10 天需每日重刷或恢复 job 13509 调度。

### 12/10 收尾复核（北京时间）

- **已验证 · 人数**　14:43，PROD 71 用两个计划号筛选 `gaotu.renew_master_course_relation.renew_master_number` 和 `isdel=0`，得到 11+10 门前置课。PROD 298 的 SQL 结果为 **8,729、3,159、11,869、15,700**。计划内人数之和 11,888，跨计划重叠 19 人。按运行版本大班默认订单状态 2、7 复算为 8,731、3,159，其中仅状态 7 为 2、0 人。
- **已验证 · 任务**　执行记录 [5453526221](https://xjob-admin.baijia.com/joblog/logDetailPage?id=5453526221) 的 `handleCode=200`。SLS TID `cart_gaotu100_com.41190.17968830757430001`，`renewal-v2 preheat plan users` 分别记 `userCount=8726`（14:12:55.938）和 `userCount=3159`（14:14:09.085），至各自 done 的耗时为 54.664 和 21.774 秒。userCount 在逐人写入前计数。按计划号与 failed 检索 14:11:00–14:15:10 的 app/error 日志均为 0 条。历史样本 16/16 纯续 SKU 多重集一致，16/16 缓存命中。
- **推断未验证 · 暑整秋差额**　按已付口径比日志多 3 人，按默认状态 2、7 多 5 人。当前已付学员首次付款最晚在 11/26。订单计页限定状态 2、6、7、9，cart 翻页请求仅传课程和分页。暑整秋对应四状态 19,856 行，全状态 24,833 行；整秋寒均为 4,394 行。暂缺当次订单状态快照及分页记录，差额原因和涉及学员尚未验证。请 cart 与订单负责人核实。
- **已验证 · 窗口**　彭小梦 12/10 11:56 的[业务群公告](https://applink.feishu.cn/client/chat/open?openChatId=oc_ae63cc305fca9895bea9484efeb133d5&position=495)指定 12/11 10:00 至 12/20 24:00，仅写“总量级 1.8w”。两计划的流程 type=2 挂节点 type=3（11/24 14:01 至 12/21 23:59），流程 type=3 挂节点 type=4、5（11/24 14:01 至 12/12 23:59）。按公告安排值守，由业务确认分母及去重规则，产品确认对客入口和是否延长值守。
- **已验证 · 调试接口耗时**　12/10 14:16:00–14:19:59，PROD SLS nginx 按域名、debugInfo 路径、POST 聚合 35 次，HTTP 200 共 35 次。request_time 为 5–899 ms，均值 261.1 ms，近似 P95 为 799 ms。窗口聚合无法映射为表内 16 人的逐人 RT。
- **已验证 · 调度与草稿**　13509 的 triggerStatus=0，每日 01:30，参数为空。14 时 compare 草稿 item 984952 为 true，PROD/default/application 当时无已发布值。17:11:53 config-server 回读该键为 true，对应发布记录 720603，前版 719303，发布人 tangwen01。
- **推断未验证 · 续热时点**　按写入时段和 TTL 26h 估算，未经刷新的首批键约在 12/11 16:13 到期。建议 B，12/11–12/20 由 cart 值守每日 09:00 定向执行两计划并核对 handleCode、两计划 done、样本 TTL。若选择 A，需 owner 先批准恢复全量调度并评估 CPU。
- **没做 · 开抢观测**　12/11 10:00 的线上指标和新样本待现场记录。查看 [商品 → cart](https://belong.baijia.com/sla?tab=0) 的请求量、错误率、P99 和样本缓存命中。历史预热表 C 列留存 16 行摘要，学员清单已注明在班资格未核验。[本轮主节点](https://gaotuedu.feishu.cn/wiki/RovZwvzlxi1pEhk7ltIcuRQknsV) · [五节巡检结论](https://gaotuedu.feishu.cn/wiki/ZXv0waDybiWIRRkmAEAcYzLfncc)

订单 SQL（PROD 298，gaotu-order-prod）

```sql
SELECT COUNT(DISTINCT CASE WHEN course_number IN (557881122086834176, 557881123185741824, 557881139459641344, 557882004276897792, 557882005377902592, 559676055078680576, 559676214109822976, 559676330298335232, 559842026238097408, 559844775111450624, 569833032305872896) THEN user_id END) AS summer,
       COUNT(DISTINCT CASE WHEN course_number IN (587415559316967424, 587415644094380032, 587415701002653696, 587415762679894016, 587415829040117760, 587415937072805888, 587416003365834752, 587416081377835008, 587416162845898752, 587416219364145152) THEN user_id END) AS autumn,
       COUNT(DISTINCT user_id) AS unique_users, COUNT(*) AS paid_orders
FROM gaotu.order_info
WHERE order_status = 2
  AND course_number IN (557881122086834176, 557881123185741824, 557881139459641344, 557882004276897792, 557882005377902592, 559676055078680576, 559676214109822976, 559676330298335232, 559842026238097408, 559844775111450624, 569833032305872896, 587415559316967424, 587415644094380032, 587415701002653696, 587415762679894016, 587415829040117760, 587415937072805888, 587416003365834752, 587416081377835008, 587416162845898752, 587416219364145152);
```

节点 SQL（PROD 71，返回 6 行）

```sql
SELECT p.renewal_number, p.number AS process_number, p.type AS process_type,
       n.type AS node_type, n.begin_time, n.end_time
FROM gaotu.process_config p
JOIN gaotu.node_config n ON n.process_number = p.number
WHERE p.renewal_number IN (18504616568160704, 18503794180227520)
  AND p.is_del = 0 AND n.is_del = 0 AND n.type IN (3, 4, 5)
ORDER BY p.renewal_number, p.type, n.type;
```

### 12/10 对比接口重热抽样与缺键复查

- 【已验证·TEST 调用】12/10 16:33–16:34，调用 preheatCompare 核对 4 个已建的测试样本。4 次均返回 consistent=true、diffs 为空。纯续＋扩科推荐数分别为 3、3、2、1，本次未出现空购物车。此接口比较本次重新预热与本次实时计算；非空写入覆盖旧键并重置 TTL，空纯续会删除该学员在该计划的键。该项单列为测试环境证据。
- 【已验证·PROD 原缓存】16:33–16:34 各抽一个计划学员，暑整秋的 7 条及整秋寒的 4 条纯续 SKU 均与各自已归档的实时计算结果一致。两键 TTL 为 85,148 秒和 85,226 秒。暑整秋的 6 个已知缺键再次 GET 无数据、TTL=-2；其中学员清单第 17,246 行在 14:13:50.055 有纯续结果为空的执行日志，其余 5 行缺键原因待核。第 17,246 行 I 列已补记“预热纯续为空，实时总数未采集”，其余 5 行 I 列为“未采集”。这 6 行 H 列均为“未采集”，J 列均为“未比对”。此次生产抽查未重新预热，生产覆盖仍为 17 组比对。

### 12/10 学员清单最终统计口径

- 【已验证】12/10 18:01:32.532，暑整秋计划示例的两条前置辅导班学籍均为退班。同一 TID `798ca0ad-0ec0-437e-87ef-c673c1ad1aed.0.1` 的成功实时回包省略了课程列表，服务日志记录 `preCourseOrderInfoDTOS-is-empty`，确认推荐数为 0。该学员在整秋寒的学籍仍为在班。 属正常无推荐，脚本从提醒清单剔除该行。[暑整秋学员清单第 15,439 行](https://gaotuedu.feishu.cn/wiki/ZER4w6XHxi8okGkbreLcxVFknFe?sheet=a84255&range=G15439:J15439)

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

### 12/10 全量学籍与原始返回数据

- **已验证 · DMS 回读**　12/10 15:12–15:13（北京时间），DMS 的 prod 应用 gaotu-cart 对应实例 gaotu-cart_stock（r-2zee635504fa2f54），页面已选 DB0；Apollo PROD/default 的 redis namespace 已发布 redis.visit.db=0，redis.host 与实例 ID 一致。当前账号张泽灵在 DMS 查询时收到“您暂无权限，是否申请权限？”。本轮取得 Redis 原值 0 条，TTL 未返回，命中数和缺键数均无法统计。两计划 11,890 行仍待原值，既有 16 份 SKU 对比摘要保存在样本单元格备注。 [DMS 查询页](https://sre.baijia.com/dms/redisTools/redisQuery)

- 【已验证】学员清单已按一人一行写入 14,237 行，分 80 批逐格回读 A–J。A–G 涵盖 21 门前置课的学员、课程、班级、辅导班、在班状态与可续标记。查询正式花名册后分别标记有值、无判定记录、花名册无记录。H–J 保留 16 名学员的实测结果，其余显示“未采集”。

- **已验证**　PROD 学籍表按 21 门前置课查得 42,093 条未删除的学籍关系。跨计划去重 14,237 人，在班 11,870 人。暑整秋有学籍 14,218 人、在班 8,731 人，整秋寒有学籍 3,239 人、在班 3,159 人。按计划相加为 17,457 学籍人次，1.8w 是否采用此口径仍待业务确认。逐计划比对，在班集合与当前订单状态 2、7 的学员集合完全一致。
- **已验证**　现有预热表两子表 A/B 合计 11,890 行已逐键回读，暑整秋 8,731、整秋寒 3,159。两个计划共有 20 名重复学员。11/19 表 C 列按前置课组织，包含活动号、班级号、SKU、选中状态和报名状态。12/10 原采样脚本在客户端提取 SKU 并计算 same，再记录缓存是否存在；16 个摘要已移至各自 C 单元格的备注。
- **已验证／没做**　cart 的预热缓存探针只执行 hasKey、getExpire。V2 大班写入的 Redis string 含按课的对象和 mergedPure。未取得本轮原始 value，C 列空白保留为待采集。历史表是否来自直接 Redis 导出仍缺源脚本。知识库脚本 `Scripts/preheat_sheet_import.py` 可校验已授权导出的 key/value JSONL，按计划和学员逐批写入、逐格读回，区分未采集、明确缺键与原值，保留大整数原文。

## 2026-11-14 V2 二轮调整验证（owner 口径：原 key 主+从合并 + renewalRole + 并行化，test-eco-8 @3b49fda6）

- **背景**：owner 纠正设计口径——原 `renewal:preheat:` key 就要记录主+从完整合并信息（v2: 前缀仅测试），47d445da 的拆 key 方案撤回；另要求评估并行化。commit `3b49fda6`：合并值恢复写入原 key（条目 `renewalRole` 1=主/2=从）、resolveRelated 恢复无条件、新线程池 `renewalRelatedPlanExecutor` 并行化 relatedDetails 与 computeMergedPure（顺序保持）。
- **验证全过**：①prefix=false 预热老 key 5 条合并 role=1主+4从（TID 17946706331600008）；②**回退态老链路读合并值 code=0**（51 条目判空跳过，对照 c98c4158 同场景 NPE；TID 17946706444010009）；③V2 实时并行结果与串行完全等价（6 条），耗时 1.06-1.21s vs 串行基线 1.5-1.7s（基线 @47d445da 同日实测）；④BC 售卖过滤保持（J 计划 fromC=1 过滤 saleStatus=50）；⑤prefix=true 写 v2: key 5 条（TID 17946707868170009）；⑥三开关恢复（release 20261114234007）。本地 554 项 539 过（15 失败=基线既有）+ V2/判空 43 项全过。
- 已知口径：回退态同 SKU 纯续+扩科并存=老链路既有去重口径；关联变更后存量合并值 ≤TTL 过期窗口（既有）；并行子线程日志无 TID（与既有并行写法一致）。
- 详情：[修复记录二轮调整节](artifacts/20261114-v2-fix/README.md)。

## 2026-11-14 V2 修复部署验证（T-22，test-eco-8 @47d445da）

- **部署**：pipeline 1345000（模板1）构建成功，新 pod `cart-gaotu100-com-78849dd749-s7vqp`（10.218.238.212）Eureka UP，commit=47d445da 与本地/远端一致。
- **改前复现**（同 pod 前代 @c98c4158，临时 preheat.v2=true+prefix=false）：V2 单用户预热写老 key 合并值 5 条 → C 老链路 `code=1 网络异常`，NPE `RecommendContext:127`（TID `cart_gaotu100_com.293.17946524918130952`）；恢复老值后 code=0（A/B/A）。
- **改后验证 7 项全过**：① prefix=false 预热老 key `entries=1`（主计划纯续，TID 17946536998440006）；② C 老链路读该 key `code=0` 且日志 `renewal-data-from-preheat` 命中（TID 17946537111390006）；③ prefix=true 写 `renewal:preheat:v2:` `entries=5` 合并值（TID 17946537902400007）；④ recommend.v2=true C 端 6 条=纯续5(主1+从4含51组合)+扩科1，与 11-12 矩阵一致；⑤ B(fromC=0) 2 条 / BC(fromC=1) 过滤 saleStatus=50 条目为 1 条（J 545361759016388608/user 654745）；⑥ POST /feign/renewal/preheatByRenewal 进入 RenewalV2JobHandler（TID 17946538329740007，样本 is_test_data=1 按规则 skip）；⑦ 三开关恢复验证前值（release 20261114185739），恢复态 C code=0。
- 本地：全模块 install 通过；cart-app 554 项 539 过（15 失败=基线既有）；V2 更新+新增 43 项全过。
- **未覆盖**：计划级批量预热全量用户（样本被 is_test_data 过滤，单用户级同链路已验）；prod 未动。
- 详情与响应存档：[修复记录](artifacts/20261114-v2-fix/README.md)。

## 2026-11-14 V2 分支完整检查（只读，本地）

> **2026-11-14 晚更正**：本节原记「P0 序列化格式不兼容」已被运行时实证推翻——老写/老读两个
> RedisTemplate 字段经 Spring 泛型匹配实际注入的都是 StringRedisTemplate（arthas 实证），新旧值同为裸 JSON。
> **真实 P0**（同日复现，TID `cart_gaotu100_com.293.17946524918130952`）：prefix=false 时 V2 把合并纯续写进老
> `renewal:preheat:` key，老链路读到从计划组合 SKU（非班级号）条目在 `RecommendContext:127` 解析班级 NPE →
> 接口「网络异常」。A/B/A：老值 code=0 → V2 合并值崩溃 → 恢复老值 code=0。修复见 2026-11-14 V2 修复部署节。

- 对象：cart `feature-renewal-preheat-v2-20261112` @ `c98c4158`（=远端），基线 `af82f18a`（revert 提交 `1f5a9118` 对齐线上 clazzset-dedup 后重做 V2）。未改代码。
- 本地验证：全模块 `mvn8 clean install` 通过；cart-app `mvn8 test` 546 项 531 过，15 失败为基线既有（ExpandSubjectConfigSubBuilderTest 9 + BCartQuerySubBuilderTest 6，反射 `enabled` 字段缺失，两处类与测试本分支 0 改动）；V2 新测试 35/35 过。
- 老路径抽取保真：基线 59 方法 48 逐字一致，6 改动均为 delegation/新 flag 门控，2 缺失为基线死代码；LEGACY_PURE/FULL 分别对齐基线 5 参/7 参行为。
- Apollo 现状：PROD 三个 V2 开关均未配置（默认 false，部署安全）；TEST recommend/preheat=false、prefix=true（对比态）。旧开关 `renewal.pure.relation.enabled` 基线与本分支均无代码引用（死配置）。
- 沿用 11-12 test-eco-8 @68e825e1 运行时验证（7 组主从预热/实时等价、三开关矩阵、计划级 v2 key）；其后 3 个实质提交静态核对为低风险等价改动，HEAD 未重做运行时验证。

## 2026-11-12 Cart 当前分支业务重跑（有未通过项）

- 对照 dedup 审查 `feature-renewal-preheat-small-refactor-20261111` / `da7b9d06`；目标镜像已核验在 test-eco-1，未改代码。
- 已查阅飞书P0 revision449及5计划14关系文档revision7，复用6组计划/学员：36次目标HTTP查询、6次单用户预热、同实例3组缓存/实时对照；本地现有231项聚焦测试通过。
- **运行复现**：从计划组合商品强购true在主入口命中预热后变false；已购小班商品signUp=1但总体allSignUp变0。
- **代码确认、未执行换课**：从主入口更换从计划课程只清owner缓存，入口合并缓存仍保留。
- 非默认年级详情缺失只记契约差异；主计划商品当前停售造成的C/B差异不算回归。当前真实23联报商品、支付、换课写入链路未实测。
- 最新源码复核：本地/远端 `2c6ff967` 相比前轮仅新增54条测试、业务源码未变；本轮7类94项通过，原3项判断仍成立。另代码确认大班入口实时/缓存的跨计划扩科年级科目去重范围不同，尚未真实样本复现，详见同一报告F4。本轮未重放远端业务请求。
- 详细分析、改进建议、样本、trace及证据：[本轮报告](artifacts/20261112-cart-rerun/review.md)。

## 2026-11-11 主从纯续缓存修复全量回归（T-21，test）

- **目标版本**：cart `release-af82f18a-20261111114554` 已在 test 主泳道运行/Eureka UP；针对联报入口专项复测使用 `test-eco-7` Cart Pod `cart-gaotu100-com-7c9d5c75b7-lhjkp`，镜像 `feature-renewal-preheat-small-20261111-53d1cbc1-20261111111132`，Eureka UP。未发生产灰度。
- **C/B 端点与免登录方式已核正**：本机 `invoke_http(project=cart)` 误拼 `test-fuwu.baijia.com/bgwApi/cart` 才触发 CAS 700；`invoke_feign` 直连同一泳道 `10.218.251.68:28688`（镜像 `feature-renewal-preheat-small-20261111-53d1cbc1-20261111111132`）无需 Cookie，详情见本节「Cart 免 Cookie 路由核对」。此前“测试登录态失效”结论撤回。
- **联报入口样本 545361759016388608 / user 654745**：C 端 `GET /web/renewal/cart?...includeBCart=false` trace `cart_gaotu100_com.290.17943722920350610` 返回 code0，SKU `551700015760906241/productType=51`；从计划 `551533000353986560` C 端 trace `cart_gaotu100_com.291.17943722920340606` 同样返回该纯续 SKU。B 实时 `operation/cart?fromC=0` trace `cart_gaotu100_com.297.17943722920270600` 返回 code0、含该 51 商品及主计划 `productType=2` 扩科；B 的 `fromC=1` trace `cart_gaotu100_com.289.17943725397090617` 返回该 51 纯续条目。单用户 XJob 9981 执行器 `10.218.251.68:9999`，log `2542001368` `handleCode=200/success=1/resultCount=1`；预热后 C 端 trace `cart_gaotu100_com.289.17943724350340614` 仍 code0 返回同一 51 商品。以上覆盖联报入口计划(productType=23)携带从计划组合商品(51)，不等于实测到商品条目 productType=23。
- **大班主 + 大班/小班从计划样本 588858850300473344 / user 7658129872**：预热前 C 端 trace `cart_gaotu100_com.293.17943726141090606` 返回纯续 `productType=2`；同输入 B 实时 `operation/cart?fromC=0` trace `cart_gaotu100_com.294.17943726141170596` 返回 2/6004 商品及主计划正常商品。单用户 XJob 9981 log `2542019545` `handleCode=200/success=1/resultCount=2` 后，C 端 trace `cart_gaotu100_com.292.17943726663890603` 返回纯续 `productType=2` SKU `585960755422160896` 与 `productType=6004` SKU `586097025945298944`；`operation/cart?fromC=1` trace `cart_gaotu100_com.297.17943726663810611` 返回相同两件纯续商品。再次以 `fromC=0` 实时查询 trace `cart_gaotu100_com.297.17943729208750617`，仍返回 6004 与实时班级结果。此组覆盖预热前后行为、2/6004 及 B 绕缓存；未触发下单或支付。
- **计划级预热补验**：任务 7508 `RenewalJobHandler` 用本次参数 `[588858850300473344]` 定向执行，TEST log `2542053769` `handleCode=200`；之后学员 `7707220467` C 端 trace `cart_gaotu100_com.297.17943732386280629` 返回纯续 `productType=6004`，B 实时 `fromC=0` trace `cart_gaotu100_com.293.17943732586520626` 返回该 6004 与主计划 `productType=2`。XJob detail 未输出逐用户计数，因此只记录调度终态与接口结果，不把它单独当作计划全量预热覆盖证明。
- **联报条目造数尝试未成功**：data-agent `renew_add_posts` run `r-20261111125748-d603a1f8` 针对从计划 `551533000353986560` 报必填课程属性缺失，`steps=[]`、联报分组因无新班跳过；没有新增班级/联报商品，也没有触碰订单。
- **本地专项分派回归**：重跑 `mvn8 -pl cart-app -Dtest=RenewalServiceSmallMergedCacheTest test`，10/10 通过；包含入口计划类型23只把自身23条目送入 `processClazzSet`、从计划51/6004走类型分派的断言。该用例使用构造DTO，不替代真实23商品的TEST运行态样本。
- **本地回归**：`RenewalServiceSmallMergedCacheTest` 等续班缓存相关 5 个测试类共 47 项通过。`cart-app` 全量 608 项中 15 项失败，集中于 `BCartQuerySubBuilderTest`、`ExpandSubjectConfigSubBuilderTest` 的 setup 反射注入不存在的 `enabled` 字段；与本次修改文件无关，不据此声称全量全绿。
- **仍缺的业务矩阵**：实际商品条目 productType=23、联报入口下 2+6004+51+23 同一缓存混排、计划级预热的逐用户写入回读、关联变化/开关/历史缓存兼容格；需要有必填课程属性齐全的独立续班模板补联报条目，避免把计划入口类型23当商品类型覆盖。当前已有两组用户级预热和 C/B 运行查询，仍不代表完整矩阵通过；T-21 继续进行中。
- **权限边界**：未经用户明确允许，不发生产灰度或全量。

## 2026-11-07 从计划状态变化（已修复并实测）

## 2026-11-09 批量预热与关联缓存修复（T-20，test-eco-4）

- **部署**：泳道 test-eco-4 对计划涉及服务原本无容器。cart `22f8f32d`（流水线1335099）、product-b `5737204b`（1335101）、product `5737204b`（1335106）均已 Eureka UP，镜像 commit 与推送一致。product 首次构建1335100因构建机 JNLP 断连失败（停在 CheckOut，未编译），仅重发该服务一次。product-task 无改动未部署。
- **F1 已验证（运行态）**：大班主计划 `588858850300473344`，前置课与关联大班课已付用户分别为 {7707220467, 7658129872}、{7658127801, 7658129872}。触发 `RenewalService#preheatByRenewalNumber`（trace `cart_gaotu100_com.297.17942208637660010`）后，日志显示预热了 7658127801、7707220467、7658129872 三人，重叠用户只预热一次；其中 7658127801 仅关联课有单。未做修复前同输入的对照运行，旧逻辑缺该用户来自代码与单测（旧代码下该用例失败）。
- **F5 运行态无区分力**：临时复位小班主计划 `586116340522184704` → 大班 `585960797778243584` 的关联（relation id=14 `is_del` 1→0，验证后已改回 1 并读回）。批量预热跑通、`userCount=5`、无报错；但该小班主课用户已包含两个大班课全部已付用户，新旧逻辑结果相同，不能证明补查 order_info 生效。F5 当前证据仅为单测（旧代码下失败）。要补运行证据需构造"仅 order_info 有单"的用户。
- **F2 运行态没做**：通过反射桥直接调 `RenewalMasterRelationService#save` 报「无法获取登录人员信息」（依赖请求线程登录态），该路径已放弃；未做 Redis 版本写失败的故障注入。F2 当前证据为单测。
- **F3 运行态没做**：未注入库存查询异常，证据为单测（旧代码下失败）。
- 测试环境留下的数据：eco-4 对应用户的预热缓存（测试 Redis），不影响业务数据。

## 2026-11-09 Order !2391 完整回滚验证

- 回滚MR：[!2392](https://git.baijia.com/gaotu/order/-/merge_requests/2392)，分支 `feature-revert-order-mr2391-20261109` → `release`，提交 `fad87492bd35346def21e5d79212ee87f855a476`。GitLab独立回读为opened，source/target/head与本地及远端一致；未合并、未部署。
- 使用 `git revert --no-commit -m 1 486b3152` 生成完整逆向改动，仅两个原MR文件；暂存树哈希与合并前 `a9790414` 完全一致，恢复原有班级/课程编号重复校验，删除该MR新增的放行测试。
- `mvn8 -pl order-app -am -DskipTests compile` BUILD SUCCESS。基于本次编译产物用JDK8运行独立校验程序，9项检查通过：不同编号放行、跨模式同课程双向拦截、跨模式同班级拦截、大小班各自同模式重复拦截、已有购物车重复、空输入、降级开关。该程序不纳入MR，保证回滚内容与原MR严格对应；未声称运行全量单测。
- AICR截至创建后查询尚无该分支任务/评审结论，不能写成评审已通过。此前旧release运行对照仍见下节。

## 2026-11-09 Order 新旧版本对照：已实测

- 旧版已部署到空闲的 `test-eco-10`：Order/Order-b 均为历史 release `317482f9`，目标实例均 Running/Eureka UP。与合并前 `a9790414` 仅差 `paving/roads.yaml`，业务代码一致。新版为 dev3 `0cc8ef68`；默认 test 已合入 `486b3152`，未用作旧版对照。
- 使用不同测试学员：旧版 `7704852575`，新版 `7704852569`；共同在售商品大班 `589537362151786496`（2，100分）、小班 `586097025945298944`（6004，0分）。原收费大班 `588861402658267136` 已停止售卖，不能沿用原成功样本作为当前购买预期；未修改共享商品状态/价格。
- **真实购物车：两版均未通过**。固定调用各版本 Order-b `/orderComponent/b/cart/addCart`，大班成功、小班返回 `PAYMENT_SIZE`。旧实例日志明确资金账户 `[66,75]` 不一致。独立DB回读两学员购物车均仅大班；本次代码未修改该支付校验，不将其归因为新代码回归。
- **批量下单：两版均成功**。调用 `/order/boss/facade/batch/createOrder.do`，分别携带对应泳道；旧版创建日志在 `order-b-gaotu100-com-75cd9c7d68-x5t6h`（10.218.237.155）确认，trace `ab1ca201-cad7-4a82-b276-29b04e370dab.0.3`，排除旧版请求回落默认test。该入口结果不能替代购物车链路通过。

| 版本 | 支付单 | 大班订单 | 小班订单 |
|---|---|---|---|
| 旧版317482f9 | 434016293634441483 | 434016293634441995 | 434016293634442507 |
| 新版0cc8ef68 | 434016298995810375 | 434016298995810887 | 434016298995811399 |

- **Mock支付：两版均成功**。固定调用旧 Order 10.218.237.117、新 Order 10.218.250.77 的 `/demo/mockPay?payNumber=...`（TEST内部模拟支付，pay_channel=58；未调用真钱支付或钱鸟网关）。独立DB确认两支付单 `pay_status=1,real_price=100`，各自关联的两业务订单均 `order_status=2`。这是旧版本也支持批量大小班同支付单的直接证据，不能扩展成所有入口或所有商品组合都支持。
- **相同编号规则：运行中校验器构造输入对照**。分别在旧/新Order-b实例执行 `CartSameClazzOrCourseImpl.execute`，不改bean字段、不写商品/关系数据：不同编号两版放行；跨模式同courseNumber旧版 `SAME_COURSE`、新版放行；跨模式同clazzNumber旧版 `SAME_CLAZZ`、新版放行；同模式重复两版仍拦截。此项证明校验规则差异，尚非真实同编号商品的页面购买链路。
- 最终口径：本次Order变更不是新增“大小班一起下单/合并支付”能力，而是解除跨模式相同课程/班级编号的重复拦截；支付账户限制仍独立存在。本轮未关闭支付校验/Apollo，不把批量下单成功写成购物车购买通过。
- 旧版对照泳道保留供复验；测试学员订单与购物车数据保留。详见[版本、请求、DB及运行校验证据](artifacts/20261109-order-comparison.json)。

## 2026-11-09 PROD es_query_config 补数据（待审批）

- 工单 [148118](https://sre.baijia.com/dms/mySql/detail?id=148118&env=/prod-sql)：`ees_data.es_query_config` 补 `continuationService` 的 `studentTags`(basic/necessary)+`studentTagNames`(extra) 共 3 条。待 SRE 审批发布；生效后 `/roster/renewal/page`(continuationService) 应返回 `studentTagNames` 字段，≤5min Caffeine 缓存自动失效。
- 根因（唐稳反馈 traceId `3df09a43-...`）：写侧全成功（DB+ES 145 条 bulk），调用链 0 error、HTTP 200；读侧因 PROD 缺这 3 条配置，`GaiaEsMappingService` 不取 `studentTags`，列恒空。小班 `microContinuationService` 线上 3 条齐全。

## 2026-11-07 缺陷1485167修复与回退验证

- 售卖修复提交 `7f749e65` 已包含在当前Cart `04022be8` 中，部署坐标见上节。[改前后原件与断言](artifacts/20261107-sale-status-fix.json)。TAPD1485167已回读为resolved，等待QA复测，未关闭。
- 根因：大班路径用ClazzDTO.saleStatus=50过滤掉商品SKU.sale_status=40的关联小班；同根因另影响换班列表、筛选项和预热。已统一关联小班的SKU售卖判断；大班原判据、无关联计划和关闭总开关时原逻辑不变。非空关联缓存版本追加sale-v2隔离旧错误预热，不修改普通计划键。
- 漏测原因：既有复核artifacts/20261106-followup-review.md中三个候选班级sale_status均40（含小班586097025945298944），没有覆盖两套状态冲突。210项本地测试0失败，新增在售/非在售/缺SKU/开关/普通计划/旧预热迁移边界；不能把覆盖率当业务正确性证明。
- 原缺陷数据：陈晨7704848531，A589037361072007168、B589164864470188032、C589037362856683520；小班SKU589048589437788160、前课18405861174936317、后课18405861174936327。未修改订单、关系、班级售卖状态或库存。
- 当前10项运行断言通过：A返回大班589041202037415936和小班589048589437788160；B只返回小班；周周7714162980从A只返回小班；B端A返回两门；无关联C计划完整响应与改前一致；换班列表返回小班、筛选项有老师；旧版本缓存隔离、预热及预热后推荐均正确。只统计recommendType=1；A→C已移除，三门结果仅为此前证据，复跑以当前关系为准。
- 回退对照：指定Cart TEST JVM的相关总开关字段临时false，B/C入口均仅返回A自身，只有B资格学员从A返回空；所有字段恢复true并回读后，当前A+B两门推荐恢复。最新恢复trace cart_gaotu100_com.288.17940218688480020。使用ACL调用控制器对应业务方法，不冒称真实学员HTTP/UI发链验证；Apollo已发布值未改。
- 回退配置：四个Apollo应用cart.gaotu100.com、product、product-b、order.gaotu100.com分别配置`renewal.pure.relation.enabled=false`并发布，默认true。Cart控制B/C推荐并集、资格及关联缓存路径；Product C/B控制关联下发/缓存版本；Order关闭跨模式重复校验放行。只能停用这些运行行为，不删除关联数据、不隐藏EM维护入口、不撤销企微标签/备注。`renewal.pure.relation.cache.invalidate.enabled`不是总开关。
- Cart实测Apollo cluster=test-gtbg-dev-3-BJ-Ve1。只读已发布结果：该TEST cluster上Cart=true、Product C未配置、Product B=false、Order未配置；PROD/application查询四应用均未配置key。发布回退前按各实例实际cluster和namespace核对，不把“未配置”当false；本轮只做Cart运行时关闭/恢复，未执行四应用Apollo联动发布。
- 本批修复后的青舟覆盖率尚未重算；下节64%是前一版本已完成报告。未改阈值或排除项。UI矩阵和QA复测仍由测试推进。

## 2026-11-07 后端准入覆盖率

- 发布计划24210、策略37、TEST/test-gtbg-dev-3：`COVERAGE_BE=64%`、`passed=true`、`running=false`，达到真实策略阈值60%。[最终报告与请求证据](artifacts/20261107-coverage-final.json)。
- Product **72.57%（209/288）**，ccm40792；Cart **64.42%（947/1470）**，ccm40793；Order **65.38%（17/26）**，ccm40794；同仓多部署逐行检查均达标。
- 补跑对象：学员7658127801；主计划588858850300473344、小班计划586116340522184704、无关联计划588872241920421888。Cart实际调用7参数getRenewalDetail的新推荐路径；Product真实HTTP执行主计划同集合保存、关联列表及批量/非法编号查询。返回断言通过，主计划关联前后均为585960797778243584和586116340522184704。
- 本轮不改业务代码、阈值、排除项或Apollo；此前本地191项测试通过独立记录，不能计作远端运行覆盖率。幂等保存改变缓存提交版本，未改变关联集合。
- 青舟“刷新”前端处理为读取`getResultSummaryAndDetail`并调用`syncBugStatusByReleasePlanId`，本轮已执行同接口并回读。唯一剩余强卡`USER_CASE=0%`；功能记录72430为88/88、线上回归72431为17/17，冒烟72429为0/17，原因待核实。平台状态不等于本轮实际执行，尚未正式提测。

## 2026-11-06 后端最终生效核验

- 本次后端改动已实际部署到 TEST/test-gtbg-dev-3：cart `4de323d2`、product C/B `455e8ba8`，目标实例均 Eureka UP；cart 首次发布因 Jenkins checkout 连接中断失败，重试后 pipeline 1332530 成功，非代码构建错误。
- cart 定向测试 26 项通过，product 关联测试 16 项通过，order `CartSameClazzOrCourseImplTest` 17 项通过。
- 运行回读：product C 关联计划返回非空版本；无关联计划返回空版本；product-b 关闭纯续开关时保持旧缓存协议；cart 推荐返回主计划+关联计划商品。
- 关联修改后真实预热缓存链路已验证：清空关联后旧预热不再命中，恢复关联并重新预热后命中新结果；无关联老计划保持原缓存键与原规则。
- Order 本次只影响购物车 ADD_CART/CART_DETAIL 的续班跨模式重复校验，未改订单创建、支付、退款等通用订单流程；跨模式加购/下单和同模式重复拦截均已验证。
- 计划编号前端使用文本框按字符串传输，后端 `String` 保留 18 位 ID 与批量精确查询能力，未发现仓内 Long getter 消费者。
- 造数样本已独立回读计划、关联、班级售卖、课节、教师和订单状态；已购用户未再作为未报名样本。

当前需求处于**联调中**：1485167已修复部署并完成接口层回归，等待QA复测；生产配置、QA 用例、历史回溯和部分页面矩阵仍按上线清单推进。

## 本批修复验证（2026-11-06，T-18已完成）

- **最终版本**：TEST/test-gtbg-dev-3，cart1ebd315d（10.218.237.132）、product-b2593dae78（10.218.238.105）、product-c2593dae78（10.218.250.0/26），全部目标实例UP；原MR随推送更新。[版本回读](artifacts/20261106-relation-fix/after/final-versions.json)。
- **改前后同输入**：[9组最终对照](artifacts/20261106-relation-fix/after/comparison.json)：换班报错→返回6004/price0/sign_up1；正反向已购0→1；两已购学员主all_sign_up1；自身小班保持1、未购扩科保持0；主course_numbers未污染。C分支为服务级实测，不称浏览器端到端。
- **缓存**：本地提交/回滚/旧读回填反例11项通过；运行同集合save成功（8b5dd1e4-e2ab-4048-8cc2-888d0f1abf80.0.3），C端读取版本切换、miss→hit均有[日志证据](artifacts/20261106-relation-fix/after/cache-version-evidence.json)。TEST未注入并发故障。
- **受影响旧行为**：本地普通计划null库存不可售/库存异常继续抛出、总开关关闭不补查；关联场景兜底保留。cart65项+product11项均通过，追加字段后相关7项重跑通过（不重复计覆盖）。
- **数据终态**：[独立DB回读](artifacts/20261106-relation-fix/after/db-current.json)与before完全一致，关系集合/两学员订单退款状态未变；无新增支付/退款/库存/Apollo修改，仅同集合save验证缓存。全部部署结束，无待恢复业务数据。
- 本批仅完成T-18；全集保存并发明确不改，order/client不改；其余P0边界仍在T-15。详细改动与限制见[报告](artifacts/20261106-relation-fix/README.md)。

## 关联修改与预热缓存联动（进行中）

2026-11-06 TEST/test-gtbg-dev-3，cart 1ebd315d：真实单用户预热后清空主计划588858850300473344关联，配置已空（trace `cart_gaotu100_com.287.17939638972200038`），但 `corePreheatCache` 仍返回从计划小班586097025945298944（trace `.295.17939638975290037`）；B默认入口fromBCart=true已仅返回主计划。关联全集已恢复并回读，未动订单。原件[缓存基线](artifacts/20261106-cache-invalidation/before/before-cleared-cache.json)。拟增加默认true的Apollo缓存失效开关，让配置/预热键跟随关联提交版本；从未关联的计划保持原缓存键与规则，小班不引入整份推荐结果缓存。已完成实现与TEST验证：真实预热→清空关联→旧预热不命中→恢复→重新预热命中新版本，B端清空后只返回主计划；无关联老计划仍走原缓存键。证据见[缓存失效报告](artifacts/20261106-cache-invalidation/README.md)。Apollo key `renewal.pure.relation.cache.invalidate.enabled` 代码默认true，未配置即启用，false仅回滚。

## 原有排序与筛选兼容性补验（2026-11-06）

当前 cart 1ebd315d 补跑 12 类、125 项聚焦测试，0 失败/错误/跳过，覆盖已购优先、白名单、同科目/同主讲/同时间评分、开课时间及 ID 排序、组合商品、筛选分页、扩科来源及普通计划库存语义。证据：[回归日志](artifacts/20261106-relation-fix/compatibility/regression.log)。MR公共基线与当前类同输入运行确认：原C端展示比较器结果一致；`productList` 实测未购在前、已购沉底、同组保序。owner确认这是原有业务规则，接口排序调用与规则一致，不属于破坏旧逻辑，不应收窄到关联计划。方法级基线的返回顺序差异不等同于产品业务规则变更。方法、输入及原件见[补验结论](artifacts/20261106-relation-fix/README.md#排序与旧逻辑补验2026-11-06)。

## 改前定向运行基线（2026-11-06）

- TEST/test-gtbg-dev-3 当前 cart 镜像 d5729426（IP 10.218.238.95），与 MR284 head 一致；product-b07ba05df、order-b0cc8ef68。证据 [版本](artifacts/20261106-runtime-review/versions.json)。
- 复用主588858850300473344、小班从586116340522184704、学员7707220467和7658129872；DB确认主关联A/B有效，小班后SKU586097025945298944均有order_item/status2/refund0。两班sale40/课节>0/老师非空。没有新造数、订单、支付或修改关联。
- **已复现已购识别不一致**：7707220467在大班主计划返回小班sign_up0/all_sign_up0，自身小班计划返回同SKU sign_up1/all_sign_up1；trace .293.17939592962910012 与 .293.17939593176710014（前缀cart_gaotu100_com）。7658129872亦复现。原件 [主计划](artifacts/20261106-runtime-review/recommend-7707220467.json)、[小班自身](artifacts/20261106-runtime-review/recommend-small-own.json)、[独立DB](artifacts/20261106-runtime-review/db-current.json)。这是当前版本运行事实，覆盖旧“仅静态推断”表述；不推断重复支付一定成功。
- **已复现跨模式换班报错**：相同学员/前后课/SKU，只替换renewalNumber，大班主计划productSelect报“部分商品不存在”，小班自身计划正常返回1件；trace .297.17939593176870012 / .292.17939593176870014。原件 [跨模式](artifacts/20261106-runtime-review/select-cross.json)、[对照](artifacts/20261106-runtime-review/select-small-own.json)。桥rvoCode0不算成功，按errors字段判失败。
- **追加C端计算分支与库存对照**：7参getRenewalDetail同SKU在主计划sign_up0、从计划sign_up1（trace .301.17939593801720014/.293.17939593801680018）；不是浏览器端到端。目标SKU按6004库存18/锁0/已用2，按2报错（.292.17939593801680017/.295.17939593803870015）。主配置回读仍仅自身课。完整结论及优化优先级见[更新审查](artifacts/20261106-mr-diff-review.md)。
- 本轮调用查询方法与独立数据库只读回查；并发保存/事务缓存竞争尚未做运行复现，不将其与上述两项实测等同。

## 2026-11-06 P0 QW-02 小班续班服务页「批量修改企微备注」补验（test）

- **结论（已验证，页面/任务）**：EES 小班续班服务页 `crm/cronus/microClazzRoster?tabKey=continuationService` 勾选 7707218286（班 588506026511294464，续班计划 588506246722727936；与账号 177071 为企微好友，`dws_fuwu_user_teacher_wechat_info` friend=1）→「修改企微备注」（变量＝`${{wkRemark}}`，模板值 `QW02S-${{wkRemark}}`）→ 父任务 `294509612913149952`/子任务 `294509612923635712` 均 status=2、retry=0，真实备注 `cc→QW02S-cc`；再按原值 `cc` 提交恢复 → 父 `294509682327843840`/子 `294509682335183872` 均 status=2、retry=0，延迟回读 ES `ads_small_clazz_user_index_v4`(`_id=588506026511294464-7707218286`, `wechatRemark=["cc"]`, version 3561, 14:36:48) 与 DWS `dws_fuwu_user_teacher_wechat_info`(177071, `wechat_remark=cc`, 14:31:22) 均精确恢复；未选 7707218285 保持空。
- **trace/证据**：修改 `cc2f0432-d264-4c5e-8349-21205305aa8d.0.0`、恢复 `b4c5d366-bdb5-434b-84b6-2c1381402a83.0.0`、好友校验 `3c189276-536d-41f8-ad13-7071b856b217.0.0`；截图与 network 原件见 `artifacts/20261106-p0-qw02-small/`（`evidence.json`）。
- **主样本限制（没在小班续班页走通）**：指定小班 `563487716417804288`（一键班课测试3-axy）无续班计划（`renew_master_course_relation` 无记录、ES `smallRenewalNumber` 空、`smallRoundIdx=0`），在小班续班页计划下拉不可选、搜索 1437223 返回暂无数据；仅按 `clazzNumber`+`smallRenewalRoundFilter=[0]` 直调 `/roster/small/renewal/page` 能返回该学员（trace `24516254-c9da-4d5a-870d-73b25ed86d40.0.3`）。改用同页真实好友备选样本 7707218286，未用大班结果冒充小班。
- **P0 文档**：QW-02「实际/证据」块已写回并回读，block id `doxcnExvyrIA9MNK3Ll0xjIXMqd`（revision 449）。

## 2026-11-06 小班续班服务「微信备注」空白修复验证（test）

- **现象**：改企微备注任务成功（`ees_data.batch_operate_task` 3 条 `process_status=2`、`export_job_task` `task_status=2`），linkup WK 备注与 ES `ads_small_clazz_user_index_v4`(`_id=563487716417804288-1437223`) `wechatRemark=["测试cs122****0001"]` 均有值，但 `/roster/small/renewal/page`(`microContinuationService`) 响应**无 `wechatRemark` 字段**。
- **对照**：同班同数据默认花名册 `/smallClazz/clazzStudentList`(`smallClazzRoster`) 正常返回 `wechatRemark:"测试cs122****0001"`。
- **根因**：`student_field_config` 给 `microContinuationService`/`continuationService` 登记了 `wechatRemark` → `GaiaEsMappingService#getNeedFromEsFields` 把它当 ODS 字段从 ES fetchSource 剔除、又无 DataQueryServiceV2 补值（`SmallWechatRemarkQueryServiceImpl` 注册的是 `smallWechatRemark`）。实测 `getAllFieldNames("microContinuationService")=[wechatRemark,studentTagNames]`。
- **修复+验证**：`DELETE FROM ees_data.student_field_config WHERE identification IN ('microContinuationService','continuationService') AND field_name='wechatRemark'`（affected=2，保留 `studentTagNames`）；回读 `/roster/small/renewal/page` 返回 `"wechatRemark":"测试cs122****0001"`（trace `5c62f89b-2ba4-4dd3-86cc-ac641fc7acde.0.3`），与 ES/默认花名册一致。
- 口径见 [tasks T-16](tasks.md)、[知识库 continuationService](~/githubDir/quartzZZL/content/高途信息/知识库/cronus/microClazzRoster/continuationService.md)、[PROD 配置 diff 更正](artifacts/20261104-owner-ready/prod-config-diff.md)。

## 2026-11-05 P0 v2 精简与验证

- **P0 已重写为 revision325**：正文按「改了什么 → 关键上下文 → 主链路 → 原链路回归 → 影响范围 → 接口改动与关联回归」组织，步骤在前；131653→20114 字符。旧版 revision319 全文与 7 份附件引用存 `artifacts/20261105-p0-concise/feishu-revision-before.xml`，本轮验证证据存 [verification.json](artifacts/20261105-p0-concise/verification.json) 并挂文末。
- **直接改动（已验证）**：关联 list trace `4c82b6f7-fb92-4780-9e57-5c53fea7ffab.0.3`（A+B/admin/status）；save 幂等 trace `042fbf96-6975-45e1-8384-e13025c8b682.0.3`；cart 推荐三计划三商品 trace `cart_gaotu100_com.297.17938914022950422`。
- **关联回归（已验证）**：计划列表名称 `e2b184dd-d11c-4584-8b4c-0b0e29ebfc0d.0.3`、批量 ID `9bf775e4-86d7-4dc3-8d80-0f39cb0f9efb.0.3`、recommendClazzList `e1ab2353-2e4d-44bd-b7e3-eea56d477c89.0.3`、标签字典 `381a4bde-b09b-4501-863a-281c4a83a9df.0.3`、好友校验 `60704748-c9e0-476e-a446-9b53a1ae1788.0.3`。
- **code=35 已定性**：`roster/renewal/default/page` 补 `route.sceneVersionNumber=294310981744470016`（来自页面 getSchema 的 data.sceneVersionNumber）后 code=0、total=19、含 studentTags，trace `149bd5f0-a3b6-43d3-876d-7d28cf4b8591.0.3`；`/page` code=0，trace `5eeecd04-c3b0-466b-9911-27d623a1a35f.0.3`。原 code=35（trace `c97e2058-3679-4e61-a4fb-cd1e9c5144b9.0.3`）是缺参，不是缺陷。小班 sceneVersionNumber=294312775746856960。
- **页面级验证（部分通过）**：chrome-devtools-cli `--autoConnect` 连 owner 已登录 Chrome（无 debug 端口、未新开/重启）。EES 续班服务页加载成功，重置筛选后 19 行；批量选 1 人 →「添加标签」弹窗显示关注程度/报名意向/学员性格/临时标签。network `/roster/renewal/page` trace `7c7384be-e726-4a6a-a8f4-2f12c0f67bdd.0.0`（code=0/total=19/含 studentTags），标签字典 trace `401b4e75-465d-4f47-9cf4-b92379c5c3e7.0.0`；截图与原件在 `artifacts/20261105-p0-concise/page-evidence/`。EM 续班计划管理页加载 296 行，计划ID 588858850300473344 查到「W1-P0-243aa61a-EM独立主计划」，「纯续关联」弹窗显示「已关联续班计划 (2)」A/B；页面点「确定」实际发出 `POST /relation/save`（A/B，code=0，trace `57d3d20f-b921-46ce-aeaa-507ffa6515f5.0.0`），保存后重开仍为「已关联 (2)」。status1 计划 588872241920421888 在页面显示「待开始」，弹窗打开「已关联 (0)」，trace `2107bd48-80af-49bf-b274-07d5fd1d72c7.0.0`。截图 `w1-em-relation-modal.png`、`w1-em-save-result.png`、`w1-status1-modal.png`。备注弹窗点击未出现（选中 7704846439 疑似非好友），按 owner 策略跳过，未写成通过。
- **C 端入口/选品/价格（已验证）**：`getRecommendAppInfo` trace `b3084f50` 返回高途链接并打开（uid 7658127801），页面展示小班商品 `586097025945298944`（¥0）；`productSelectConfirm` trace `90ba9ce9` code=0，`/cart/web/renewal/price` trace `07822e8e` totalPrice=0、totalDiscount=0。点「去结算」未跳订单确认，完整下单/mock 支付未完成；跨模式/支付沿用 round7 接口证据（大班 588861402658267136=100 + 小班=0，支付 433655835275559341）。方法见 [C端验证方法.md](C端验证方法.md)。
- **剩余项定性**：status1 页面、跨学年/学期+有值从扩科、缓存运行态、C 端入口、小班批量第三人/小班备注属本次影响面（接口子集已验证，页面/剩余场景未验）；优惠/异主体、历史回溯非本次代码改动，不在本次验证范围。详见 P0 6.4。
- **skill**：banshan-case 新增「按代码改动写 P0」四规则并同步模板，`verify_skills.sh` 84 条 0 失败。

## round11 当前结果（2026-11-05）

**P0定向补验与文档写回完成，完整业务验收未完成。** 当前25契约/30条未完项以[逐项映射](artifacts/20261105-p0-execution-round11/contract-evidence-mapping.csv)、[双统计](artifacts/20261105-p0-execution-round11/statistics.json)、[交接](artifacts/20261105-p0-execution-round11/handoff.md)为准；下方历史轮次保留其原版本证据，不覆盖本轮新增事实。

- **已验证入口**：小班588506026511294464“【造数】小班续班前置-小学数学-1103-1831”，7707218285空→3→页面筛选/刷新仅本人→恢复空；7707218286保持7。新旧源/页面一致；保存trace `e62074d4-1ecc-4ac3-8bdd-4e906bcfd817.0.0`、恢复 `851ee85a-7815-4d4c-9844-894ea8a6965f.0.0`。QW-B02-002所述入口已验证，不代替小班批量第三未选。
- **已验证子集**：同班大班496625388833767424/bizNumber21YW25CY2A11001“madman-续班-正价-11”，好友654489/轩昂与未选654499；默认/续班分别实际保存相同三变量，姓名轩昂＋真实身份空＋原备注zhangkaiis→轩昂--zhangkaiis，14≤20。两次保存/两次恢复的4组父子任务均status2/retry0，官方原值恢复、未选三关系及标签/颜色/分层不变。[逐页原件](artifacts/20261105-p0-execution-round11/default-comparison.json)。不把好友展示“其他”代替身份变量。
- **版本范围**：TEST/dev3；小班实际保存/筛选路由10.255.176.174:28688，沿用既有release5dce9cdb映射；前端沿用cronus17ee81cc，不称目标feature后端已部署。EM版本product-b07ba05df/cart-a34016fd/order-b0cc8ef68回读，本轮无新增EM业务链路；published查询缓存false不等于运行缓存分支通过。
- **信息完整性**：12卡1完整/2准备/9缺失；原30条5完整/19准备/6缺失。**业务验证**：原30条3个所述入口已验证/20子集/7没做，整卡通过0。信息完整与业务通过分开统计。
- **没做/卡点**：小班2选+第三未选仅有2名受控同班，不能替代；小班好友成功两现有人friend0；默认模板手机号/非空身份/截断及同班多人仍缺。C端暂无已确认带计划/受控学员参数落地入口与绑定C会话；缓存命中回退需当前false开关之外的有效条件；优惠/异主体无已核可用优惠和异账号SKU，现有两SKU均账号12/gaotu、优惠0。保留最小必需项，不把替代接口证据当整链路。具体其余契约未完项见CSV，不重付订单、不清缓存、不跑无参数C根页。
- **建议/外部后续**：历史min(begin_time)全量回溯仍外部后续；跨模式已购展示仅归因/修复建议。全组合/全部老师矩阵、自然26小时等待不升为当前门槛。
- **文档/恢复**：P0 revision319，35份证据+manifest附件上传下载逐字及逐文件SHA256/ZIP CRC通过。[回读凭据](artifacts/20261105-p0-execution-round11/document-closure.json)。标签恢复7/空、空行保留，备注恢复、未选不变，身份Gong177071不变，两新增页56/57已关闭，无在途业务任务或待恢复写入。
- **skill**：专用banshan-case存在；既有源/安装入口和模板本轮逐字/哈希一致，见[回读](artifacts/20261105-p0-execution-round11/skill-reuse-readback.json)。本轮未改skill或重跑84检查；未改业务代码、部署、生产、测试原集、新班/报名/订单或发送消息。

# 当前验证与续接（2026-11-05）

P0原全文revision247验证沿用；round8受影响章节回读revision271，集成与附件回读revision273，最终附件与revision见[集成终态](artifacts/20261105-p0-version-round8/integration-final-state.json)。未重跑旧84条检查。

本轮交付限TEST受控样本与对应执行、P0/skill改写；无业务代码、服务部署、生产写入、对外消息。整体任务仍未全验收。外部P0是逐条判据真相源；本文件记录当前环境/样本/证据与续接限制。

## 改动与证据

- 表达规范：测试侧简洁前置/操作/预期/实际；完整证据集中引用。金额/数量保留真实输入、规则、简短代入、结果，单位/边界/去重/取整按影响说明。筛选范围说明纳入/排除，不伪造数学公式。
- 25项契约、原30条与12卡映射保留；Banshan完整功能120条、线上30、冒烟30只读比较，无可复用执行结果；7处细化并入原卡，没有新增业务规则。见[比较](artifacts/20261105-p0-execution-round7/banshan-comparison.md)。
- banshan-case源/安装入口和模板逐字一致；结构审计及84条路由0失败，真实金额/筛选/缺编号/未测边界走读见[自检](artifacts/20261105-p0-execution-round7/skill-concise-final-check.json)。规则走读不等于业务执行。
- 最新信息完整性：12卡1/2/9；原30条4/19/7，详见[本轮双统计](artifacts/20261105-p0-version-round8/integration-statistics.json)。实际业务结论单列于每卡/原30对账，不以此数字当通过数。

## 已验证：环境与编号

- TEST/test-gtbg-dev-3：product-b07ba05df、cart a34016fd、order/order-b0cc8ef68；17:48实例Running/UP见[versions.json](artifacts/20261105-p0-execution-round7/versions.json)。不把仓库HEAD代替实际版本。
- 企微前端cronus17ee81cc已确认在test-gtbg-dev-3，浏览器资源umi.7054cbb2一致；后端复用TEST现有API，release5dce9cdb/10.255.176.174及df66fed8/10.218.238.176。浏览器实际Gong177071；独立准备账号109942分别取证，不能混归。两后端本轮受控ES查询均成功，详见round8路由证据，不代表全局ES健康。
- 使用的接口没有同名bizId；number对应clazzNumber/选课SKU，bizNumber对应业务编码；数据库主键另列。大班“续班归因-正经前置班-0820”number574882679202260992/bizNumber32YYTS25D6LS11002，course_center.id208807、gaotu.id20503472。小班586097025945298944的number/bizNumber相同、DBid218726只是该样本事实。见[class mapping](artifacts/20261105-p0-execution-round7/qiwei-class-identifier-mapping.json)。英语扩科585963404555053056的班名/bizNumber已在round9核实，数学候选完整编号仍不外推；未用SKU充数。

## 已验证：EM可用样本及实际结果

- 专用主计划588858850300473344/status2关联A585960797778243584、B586116340522184704；过程588864200919560192有效。两班正常工具补真实课节和老师唐稳01/11188041873297121，不直接改发布状态。
- 前班588861397654462464，bizNumber15YW26C6M111001，B测试-五年级语文春季前置B，课588861395571990528，真实课节588863029087723520。后班588861402658267136，bizNumber15YW26XTRO11001，B测试-五年级语文暑假后置1B，课588861400563212288，真实课节588863038271152128；均publish40/sale40，正常订单预览/支付另证可用。见[建班回读](artifacts/20261105-p0-execution-round7/repair-built-classes.json)。
- 前班额外保留辅导班36803939628614144/36803941611078144/36803949969408512；后班36803940198384128/36803942133662208/36803950157890048。list_subclazz吞code1返回[]不能当不存在；DB实际存在，不再次新建。
- 管理边界10保存、重复仍10、11/自关联/status0拒绝均DB回读，最终精确恢复A/B。见[边界](artifacts/20261105-p0-execution-round7/relation-boundaries.json)。status1主正例接口已于round8补验，页面未验。
- 学员7707220467前置订单433654730395222957；先仅主1件，再补B前课真实订单433655675288028077，后推荐2件均未购。学员7658129872补前课订单433655258676199942后有三计划三来源/三个不同商品，同语文不按学科去重。按执行时间复用，不能用购买后的当前状态冒充先前未购。
- 同商品碰撞：7658129872两有效前课临时映射同后置SKU585960755422160896，grade16最终1件；仅新增映射已正常删除并独立回读，其他商品保留。见[碰撞及恢复](artifacts/20261105-p0-execution-round7/collision-observe.json)、[restore](artifacts/20261105-p0-execution-round7/collision-restore.json)。
- 同单：7707220467，商品588861402658267136/type2价格100分、586097025945298944/type6004价格0分，各1、优惠0；100×1+0×1−0=100分（整数分，无额外取整）。支付433655835275559341/pay_status1/real100，同一收款账号12/gaotu；订单433655835275559853与433655835275560365均status2，18:12:15独立DB回读。见[支付回读](artifacts/20261105-p0-execution-round7/dual-payment-readback.json)与[订单](artifacts/20261105-p0-execution-round7/dual-paid-readback.json)。两后课现已购，不可重放未购步骤。
- 缓存主集前后仅自身课、实际推荐3来源；当前published renewal.query.cache.enabled=false，不能称本次覆盖本地缓存分支；没有改Apollo。见[配置](artifacts/20261105-p0-execution-round7/cache-published-config.json)、[实际查询](artifacts/20261105-p0-execution-round7/cache-isolation-runtime.json)。

## 已验证：企微子集及恢复

- 同班真实2+1：目标7704846434/7704846439，对照7704846440，班574882679202260992，辅导班35930167940088064；三人真实已付订单433654889322644001/433655061119763372/433655095481074192及在班status1。
- 批量标签2/2→单人3/2→清空空/空，新旧源表一致，对照仍无行；默认花名册选值取消不写。trace2490b2bb-d793-4568-b2fc-4900f59a7e4f.0.3/7df78fce-b798-49da-ad2a-98813493e9b8.0.3/f868a36f-547b-43fa-8bf7-25fae48adcf4.0.3。空标签行保留，业务值恢复不等于物理恢复无行。
- 真官方好友654489/654500，原备注zhangkaiis/1105修改企微备注；单任务294433185677210624、正确双任务294434116095472640及子任务均成功；实际模板W1-${{wkRemark}}，两人结果正确，未选654499保持，标签/颜色/分层不变。两原备注18:32:33延迟独立回读一致，trace student-center.610.17938747537998677；即时旧读未当恢复。
- Agent错误变量任务294433631114392576触发NPE；原失败保留，仅本轮父子软删is_del1/status0，没有改成功、不当业务回归。见[报告](artifacts/20261105-p0-execution-round7/qiwei-report.md)、[结果](artifacts/20261105-p0-execution-round7/qiwei-results.json)。
- 默认花名册/联系学员×官方私聊/群聊4组合链接均实际显示，两规范打开、返回草稿可编辑后丢弃；没有点击发送，网络结论仅所采窗口。其余入口不算通过。
- 最终浏览器仍Gong177071，trace ad241b1e-7136-42a4-b5db-bda35125981a.0.3；无新cosplay，私有凭据删除、草稿/选中/文档页清理。子任务result9已completed，无在途任务；无待恢复备注。

## 推断未验证／没做与续接

- 历史18:02 ES父熔断5.8GB>5.7GB、trace ab2ed085-38a9-4d94-ae7c-d8119fd1fc54.0.0确实发生；round8已由两实例成功受控筛选纠正当前统一阻塞判断。ID/名称、切换残留与老师联合接口已补子集，物理ES原文档和页面完整矩阵不外推。未调整ES或部署。
- 其余没做：status1管理员页面、真实不同年/学期和有值从扩科、跨年级/纯续扩科碰撞、同号跨模式第三件重复、本地缓存组合/负缓存/故障/关闭、优惠/异主体/C端与其余页面；小班2+1/同班备注页面及默认模板，历史min(begin_time)阈值/回溯。当前并未证明这些都需人工，身份/官方好友已取得不再列人工条件。
- 既有140例聚焦程序结果（20+94+26）沿用原版本证据，不重跑、不当页面/端到端；MR静态结论不当业务运行。
- 保留专用计划、两班/真实课节/老师、额外辅导班及受控订单学员供续接；不退款/删单/关闭共享班。fixture登记已更新两班可售并附业务证据；主关联A/B是预设保留状态，碰撞已恢复，备注恢复，标签空行保留。没有在途父支付/子任务/部署。

## 文档与证据检查

- [本轮278文件证据包](artifacts/20261105-p0-execution-round7/p0-test-evidence-243aa61a-round7.zip)，上传原P0并下载逐字一致，SHA256 f21e810d477a2939c2b152aa3cadc8eaa67cebbfff1dd77f333ae239cbf5c0be；敏感文本文件不分发，manifest说明，未伪称未分发原件已公开。
- 最终外部回读、25契约/30映射/12卡与集中附录、锚点/资源/链接及计算语义结果见[文档核验](artifacts/20261105-p0-execution-round7/document-verification.json)。原两附件保留；这只证明保存/可追溯，不提高业务通过数。

## 本轮集成结果（round8）

- 完整报告：[integration-report.md](artifacts/20261105-p0-version-round8/integration-report.md)。25契约逐点见[CSV](artifacts/20261105-p0-version-round8/contract-evidence-mapping.csv)，原30双统计见[JSON](artifacts/20261105-p0-version-round8/integration-statistics.json)。原30业务证据2条所述入口已验证/21子集/7没做；12卡整卡通过0，不把信息完整数当通过数。
- W1-94f1e3与W1-8a15e8报告及原始JSON/88行CSV均核对。50191功能88/线上17/冒烟17三任务均0执行；31已有/45步骤借鉴/7冲突/5范围外。创建日期与立即失效预期不覆盖min(begin_time)/26小时规则。P0-09缺案等原范围保留；完整逐节点映射已附原P0。
- 待开始计划588872241920421888（开始2026-11-06 19:01+08:00）由管理员90247正常保存从A，DB独立回读；随后正常保存空集并回读，trace554793cb-8220-41c8-86d7-8c2d148b48b1.0.3 / 6ff75cb7-e78d-4073-8676-be39c2d91c07.0.3。新计划/绑定/课程映射登记保留，不重放创建脚本，未来需重核status1。
- cart真实网关已通过：实际绑定test-api.gaotu100.com/cart→route745→10.218.237.47/a34016fd，trace5b7e496d-e6c4-4ebd-a8c5-4d0230140811.0.3、962ms、业务code0。旧fuwu地址落mi_383导致700，不能认定真实cart登录失败；固定Pod漏fromC为空值错误，补0正常。没有代码修复或扩大重试，接口不代替页面。
- 学员7658129872的大班后SKU588861402658267136（bizNumber15YW26XTRO11001/B测试-五年级语文暑假后置1B）可售未购；小班后SKU/bizNumber586097025945298944（dcg-小班扩科排除-数学-后置）有效order_item433534690352694278/status2/refund0，推荐仍signUp0。cart目标提交实际order_info空而order_item有单，来源差异已核，是否本次回归未判；未改代码。不能称双后置均未购。
- 大班标签3仅甲、筛2无残留、叠加其他老师为0；清空后筛2/3为0。release旧熔断实例220ms正例、df66实例127ms清空读取均正常。浏览器Gong单甲保存2（trace b4fa4a42-4b8f-4265-adb3-1724d678703b.0.0）与新旧源表一致，正常恢复空、对照不变；页面选中0。即时读曾旧值，仅将延迟结果作为最终一致证据。
- 两子任务已completed，主Worker无在途业务调用/支付/部署/待恢复操作；TEST对象/空标签行按登记保留，官方备注原值和Gong身份维持恢复状态，无新cosplay或消息。
- 未完成仍是实际执行缺口：小班/默认备注模板、真实跨学年学期及有值从扩科、跨年级保留/第三件重复、C端与其他页面、缓存负值故障/自然26小时、优惠异主体、历史阈值/全量回溯。没有证据证明需提供账号/好友或部署才可推进；跨模式已购展示是否另开修复需决定，历史大数据回溯须按原边界由获授权执行方安排。完整业务验收尚未完成。

- round8附件59份证据＋manifest已上传原P0并下载：SHA256 ddb4b69e3ce3e9ea41e780ce4caa276b6d67447ac9e36d30892208b041756154，逐59条SHA相同，ZIP完整性通过；最终revision273及附件token回读成立。只核受影响内容，未重跑旧检查。

## round9最终边界与新证据

- [边界报告](artifacts/20261105-p0-boundary-round9/boundary-report.md)、[12项边界表](artifacts/20261105-p0-boundary-round9/acceptance-boundary.csv)、[25契约映射](artifacts/20261105-p0-boundary-round9/contract-evidence-mapping.csv)、[双统计](artifacts/20261105-p0-boundary-round9/boundary-statistics.json)和[终态](artifacts/20261105-p0-boundary-round9/final-state.json)为当前结论；round8文件保留为历史原件。
- 新增小班真实页双人保存2，新旧源2/2；原7/空恢复后独立DB/列表一致，筛7仅7707218286、筛2/3为0。班clazzNumber/bizNumber588506026511294464、名称【造数】小班续班前置-小学数学-1103-1831；另一学员7707218285。实际Gong177071，目标前端17ee81cc，保存release5dce9cdb、回读df66fed8，见small-actual-route-proofs.json。原值恢复、新空行保留、测试页关闭；同次第三未选对照和完整单人页面未验。
- 新增7658129872有值从A英语扩科候选1件、主588858850300473344含扩科推荐仍0扩科/3纯续，trace .305.17938822210950335/.296.17938822210960339；无配置/关系写入。getRenewalDetail两个true是getContext/fromBCart，不是开关。不同主从学年学期仍没做。
- 非好友7704846434在实际大班页面被备注入口拒绝，未提交任务；不替代同班好友/默认模板。原官方任务/恢复不重复。
- 必需未完成与可选建议已分开：大小班模板/必要入口、隔离去重/缓存回退/优惠主体最小对照不删除；全矩阵、自然26小时停等、独立加购范围与真实发送不升为本轮门槛。历史min(begin_time)规则外部回溯后续；跨模式已购展示仅独立修复建议，不阻塞文档。
- 当前无在途业务操作/待恢复写入；原测试对象/身份/备注状态不变，无新订单/支付/建课/发布。不把未执行项写成外部阻塞或当前整体通过。

- 最终P0受影响章节回读revision287，边界章节与新附件回读revision289；35份证据+manifest上传/下载逐文件SHA256一致，ZIP CRC通过，详见round9/final-state.json。


## 2026-11-05 round10 定向补验

- **环境/版本/身份**：TEST/test-gtbg-dev-3；cart `a34016fd`；企微默认 TEST `release-5dce9cdb`；Gong/177071。未改业务代码、未部署、未写生产。
- **跨学年/跨年级接口子集**：计划列表真实回读 trace `2cdd67b2-535d-4799-99bc-cbe54a5e9b42.0.3`：主 `588858850300473344`“W1-P0-243aa61a-EM独立主计划”（2026春→2026暑假、五年级）关联小班 `586116340522184704`“dcg-小班扩科排除-计划”（2026春→2027暑假、一年级）。学员 `7658129872` 主计划 `getRenewalDetail` trace `cart_gaotu100_com.296.17938822210960339` 返回纯续 `recommend_type=1` 的 grade16/11/15 三组、扩科0；从计划 `585960797778243584` 同参 trace `cart_gaotu100_com.305.17938822210950335` 有英语扩科 `recommend_type=2` 1件。证明主扩科未被从计划污染、跨年级纯续商品保留；页面/C端及另一方向仍未验。
- **同班小班非好友前置**：班 `588506026511294464`“【造数】小班续班前置-小学数学-1103-1831”，学员 `7707218286/7707218285`。好友列表 trace `e8797efb-8e00-48cb-977d-48ac4b4cf5a3.0.3` 返回 `notFriendCount=2`；备注前置 trace `e63d3075-48a8-4d80-b9b9-46276d6f860c.0.3` 返回 `code=0,resultStatus=false`，未提交任务。默认页结构回读 trace `6f52402e-f3b3-47f4-9960-23f7d95bd76e.0.3`。这只证明非好友拒绝前置，不证明好友成功或默认模板一致。
- **证据包**：`/tmp/w1-p0-243aa61a/round10/round10-evidence.json`；P0附件 `round10-p0-evidence.zip`，file token `HUS1blRw5oamDBxU5VdcYkzKn7d`，SHA256 `c798b5438965d17d405b67ab32b9c018fac8ca39e5581dc101335e416d76ae10`。
- **仍未完成**：小班第三未选对照/完整单人页面；同班好友成功与默认备注模板；缓存回退/优惠/异主体；页面/C端入口；历史 `min(begin_time)` 全量回溯。

## 2026-11-10 管理员权限保留与全局白名单

- 契约：原计划管理员 OR 全局邮箱前缀白名单，继续受原计划状态限制。入口始终展示，无权限置灰；无参 permission 只返回白名单 grant，全列表一次请求。唯一 Apollo key `renewal.pure.relation.admin.email-prefixes`；TEST/default新 key 已由用户发布，config-server回读为 tangwen01；旧 renewal.pure.relation.admin.accounts 未命中（已删除）。PROD/default已暂存tangwen01,zhangzeling,wangyongshi；发布前diff仅此新增。Apollo发布返回HTTP403（zhangzeling无发布权限），config-server未命中新key，尚未生效，需有权限人员发布。
- 本地验证：后端 `5ea561da0` 31项测试/7模块通过；前端 `1a3a4abb` 12项测试通过、相关lint无错误。MR866/134均opened、目标release。
- 前端测试部署：pipeline1336713，模板10，test-eco-4，目标 `1a3a4abb` Pod `gaotu-fe-promotions-78686c86c8-tw846` / `10.218.238.74` Running。真实页面293加载 `umi.5708e986` / `list.451f368147444f615710`；10行入口全部展示，唐稳01/account1706为管理员的第1/4/7行可点击，其余7行disabled。仅1次无参permission（req60），code0、canView=false/canEdit=false，traffic-env=test-eco-4。未保存业务数据。
- 后端测试部署：pipeline1336710，模板1，目标 `5ea561da` Pod `10.218.236.58` 已Running/Eureka UP；空名单时无参global permission为false，页面管理员仍可点击。白名单发布后同一浏览器唐稳01的无参permission（req527）返回code0、canView=true/canEdit=true；10行中8行可操作状态均可点，2行未发布仍按原状态置灰。非管理员计划579985778241837056（管理员弓雪萌/张岳翔）原置灰、加名单后可打开关联抽屉，空关联0条正常；打开后仍只有1次permission请求，未save。桥默认身份与浏览器身份分开，不混算。
- Cart兼容修复：`3e012ec2`/MR291，32项聚焦测试通过。pipeline1336633目标Pod10.218.248.204 Running/Eureka UP；反射桥只读调用 `RenewalService#getCacheKey`，同计划580120868989048832/user7的v1和v2关联版本均返回 `renewal:preheat:580120868989048832:7`，原完整键保持。配置缓存版本逻辑未改。
- 发布编排24298提测产物已同步cart3e012ec2/product-b5ea561da/前端1a3a4abb，五服务及原顺序保留；未生产发布。

## 2026-11-10 单学员预热与实际Redis键核对

- TEST/test-eco-4，cart3e012ec2，目标Pod10.218.248.204 Running/Eureka UP；计划579985778241837056、学员20002。通过 `/web/renewal/preheat` 实际执行单学员预热，HTTP200，trace `cart_gaotu100_com.298.17943066283400994`。
- Redis实读 `renewal:preheat:579985778241837056:20002`，值为前置课579985105158701056→后置班579985190466650112；两个读写模板均能读到，TTL实测92953秒（初始26小时），键无关联版本后缀。
- C端同方法7参/fromBCart=false查询code0返回该纯续后置班，trace `cart_gaotu100_com.296.17943072727981007`；但Pod实测preheatEnabled=false，因此本次推荐走实时计算，不能标为缓存命中。未更改开关。证据：[本轮实测](artifacts/20261110-preheat-key-check.json)。

## 2026-11-10 TEST开启预热缓存读取

- 用户要求开启 TEST；Apollo `cart.gaotu100.com/TEST/application` 的 `preheat.cache.enabled` 已发布为 `true`，Portal 草稿与 config-server 均回读为 true。
- test-eco-4 cart Pod `10.218.248.204` 内 `RenewalService.preheatEnabled=true`；计划579985778241837056/学员20002的推荐接口仍返回后置班579985190466650112，trace `cart_gaotu100_com.291.17943083914781043`。

## 2026-11-11 Cart 免 Cookie 路由核对

- **正确路由**：Cart 是 C 端接口。测试网关为 `https://test-api.gaotu100.com/cart/<接口路径>`，不带 `/bgwApi`；青舟 test `cart.gaotu100.com` `/cart/**` routeId `745`，`StripPrefix = 1`。历史真实网关证据见本文件 2026-11-05 round8：绑定 `test-api.gaotu100.com/cart`，业务 `code=0`。不要将通用 fuwu 基址规则套到 Cart。
- **免 Cookie 后端验证**：`invoke_feign` 使用 `CART.GAOTU100.COM` + `/web/renewal/cart?renewalNumber=545361759016388608&appointUserId=654745&includeBCart=false`，泳道 `test-eco-7`，直连实例 `10.218.251.68:28688`（Pod `cart-gaotu100-com-7c9d5c75b7-lhjkp`），trace `cart_gaotu100_com.293.17943718458860584`，HTTP 200、`code=0`；返回 SKU `551700015760906241`、`productType=51`。说明该后端查询可无 Cookie 直连验证。
- **错误入口对照**：本机 `invoke_http(project=cart)` 仍生成 `https://test-fuwu.baijia.com/bgwApi/cart/...`，落 `mi-gaotu100-com`，trace `7d2bd6d2-0553-4bd2-86a9-bb0e5c4010f8.0.3` 返回 CAS `code=700`；这是路由/域名错误，不是业务登录失败。当前机器直接请求 `test-api.gaotu100.com` 返回 Nginx HTTP 403，记录为本机入口可达性限制，不算 Cart 业务结果；后续免 Cookie 回归用上述 IP 直连。
- 接口只读查询，无数据写入；没有灰度或全量发布。完整商品类型/实时计算与预热矩阵仍按 T-21 记录推进，当前不据单样本标记全量回归通过。

## 2026-11-10 预热合并缓存改造（仅缓存纯续：主+全部从·含大小班）与验证

- **背景**：EM 纯续关联下在线按「主 + 每个有效从」各自读各自预热 key 再合并；从计划若该学员无课则无缓存、每次现算，是「预热了仍慢」的根因（详见工单案例 `续班与业绩/续班推荐加购`）。
- **口径**：**只缓存纯续**（不含扩科/加购/年级/价格），维度不变（计划×学员），**复用老 key** `renewal:preheat:<入口>:<学员>`；**含主+全部有效从、大小班一起**。
- **改动**：cart 分支 `feature-renewal-preheat-merge-plan-20261110`（自 `origin/release`），**MR !293**（opened，目标 release），commit `1bf01ef8`。
  - 预热：把「主 + 全部有效从」的**纯续**一次性算好并成一份 `Map<前置课号, ClazzDetailDTO>`（大班走 `coreHandle`；小班走小班推荐取纯续、按 `beforeCourseNumber` 并入同一 map），写入口老 key，值前缀 `@mergedRenewal@`（区分历史单计划 map 与历史整份结果）；**只预热写**。
  - 在线：标准 C 端请求（`!fromBCart`、大班入口）命中即**只算主计划**的扩科/加购/年级/价格（纯续直接来自缓存 map），**不再另算从计划**；非标准请求/未知标记值走原逻辑；**MISS 不写**；失效沿用 `relationCacheVersion` + `invalidateUserPreheat`（同 key）。
- **部署**：pipeline 1337729，test-gtbg-dev-3，Pod `cart-gaotu100-com-6f64775cc-6t4pg` / `10.218.239.13` Running/Eureka UP，commit `1bf01ef8`。
- **已验证（无损 + 提速，test-gtbg-dev-3）**：
  - 写入：日志 `preheat-merged-renewal-done, renewalNumber=588858850300473344, userId=7658127801, entries=2`（大班六年级 + 小班二年级，**含小班**）。
  - **无损**（同 C 端口径「未命中现算 vs 命中缓存」）：学员 `7658127801` 两边均 `{585960755422160896(大班), 586090628920764416(小班)}`；学员 `7658129872` 两边均 `{585960755422160896, 586097025945298944}`。
  - **提速**：命中 `0.36~0.47s` vs 未命中 `0.94~3.81s`（约 2~8x，视冷热）。
  - **非标准请求不误用**：`/feign/renewal/renewalCart`（fromBCart=true）仍现算，不读该缓存。
  - 注：`feign(fromBCart=true)` 与 C端 `fromBCart=false` 结果本就可能不同（`useLocalStockCache` 等口径），非本次引入，不能作对照基线。
- **历史值兼容**：老 key 若仍是历史单计划 map（无前缀）→ 当未命中；若是上一版整份结果（`@mergedCart@`）→ 也当未命中（不按 map 解析）。**上线后需重跑一次预热**刷新为 `@mergedRenewal@` 纯续 map。
- **过程插曲（已复位）**：排查时用 arthas 调 Redis `delete` 触发该 Pod `JedisConnection.<clinit>` 失败（`ExceptionInInitializerError`），之后该 Pod Redis 调用报「网络异常」；已重新部署复位，后续验证仅用 HTTP。
- 证据：线上 curl / Pod `app.log`（`preheat-merged-renewal-done`）；MR !293。
