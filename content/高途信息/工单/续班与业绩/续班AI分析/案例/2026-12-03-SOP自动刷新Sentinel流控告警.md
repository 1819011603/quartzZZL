# SOP自动刷新 Sentinel 流控告警——批量 MQ 与下游知识点查询放大

## 检索信息

- 状态：待验证
- 关键词：SOP自动刷新,Sentinel,流控,批量MQ,续班AI,query-report-knowledge,select-by-list-mapping-bycache,知识点,线程池
- 关键 ID：Rule 179；Rule 13；ai-renew-refresh_prod；refresh_sop_auto；student-data.168935.17968835766000291
- 记录日期：2026-12-03；最近核验：2026-12-10

## 反馈信息

- 来源：12 月 3 日生产告警历史记录；12 月 10 日飞书反馈再次限流，并提供 trace。附图为 12 月 4 日曲线，不能代表 12 月 10 日状态。

## 现象

告警：`student-data` prod，Sentinel 流控告警，连续发生 3 次，1 分钟内超 5 条异常日志，最近一次 353 条。

```
RecordLog:81 — [Sentinel]resource: FulfillmentSopRecommendAutoRefreshService#doConsume blocked
  Caused by: FlowException, Rule: 179
```

topic：`ai-renew-refresh_prod`，tag：`refresh_sop_auto`，时间：13:58-14:01。

## 结论

**2026-12-10 已验证**：仍是 `ai-renew-refresh_prod` → `FulfillmentSopRecommendAutoRefreshService#doConsume` 的 SOP 自动刷新链路，但这次消费入口已经放行，实际限流在 **jiaoyan-base `/label/query-report-knowledge`，Rule 13**。它与历史 student-data 入口 Rule 179 是不同资源，不能直接比较两处 QPS。

一条刷新消息的完整 trace（关闭慢调用过滤）记录到：`userLessonList` 出站 2 次 → 报告知识点批量接口出站 4 次 → 学科映射出站 26 次、知识点接口出站 26 次（25 次 HTTP 200、1 次 HTTP 429）。这里均按调用方 HTTP span 统计，服务端 span 不再重复计数；这是单条消息的调用量，不是全站 QPS。

**代码已验证的减量点**：student-center 的 `userLessonList` 无条件计算 `knowledgeData`，但其 Feign 响应项及转换代码没有知识点字段，属于为最终不返回的数据触发下游查询。报告服务按课节并行查询，放大了页面整班刷新的压力。优先在该 Feign 入口跳过知识点计算；仅改 `showReport=false` 无效，该参数只控制报告基础行，不控制知识点查询。

本样本在 14:20:34 成功生成 SOP、落库并更新自动刷新状态；不能据此断言其他消息无失败或全量数据完整。当前 Rule 179 / Rule 13 阈值、全日 QPS 与全部告警恢复情况未核实。历史记录的 100 与本次转发的 50/30 是不同时间的描述，不能当作当前配置。

### 2026-12-03 历史入口限流

**触发路径**：老师打开续班工作台页面 → student-center `AiRenewServiceImpl#refreshSopProcess` → `initializeBatchRefresh` → 在线程池里给辅导班**所有活跃学员**各发一条 MQ（`sendOrderedMessage` 批量投递，几乎同时）→ student-data 消费侧瞬时 QPS 超过 Sentinel Rule 179 阈值。

**Rule 179 历史配置**（原记录称 12 月 3 日轻舟页面实查，本次未重查当前值）：

| 字段 | 值 |
|---|---|
| ID | 179 |
| 资源 | `FulfillmentSopRecommendAutoRefreshService#doConsume` |
| 集群模式 | 是（总体阈值） |
| 阈值类型 | QPS |
| **配置阈值** | **100**（2026-12-03 由张泽灵从 20 调高） |
| 操作人 | 张泽灵 |
| 创建时间 | 2025-11-14 |

集群级 QPS 20，student-data 有 18 个 pod，平均每 pod 分摊约 1 QPS。一个辅导班 20-50 人，student-center 批量投递时瞬时远超 20 QPS。

**消费者配置**（Apollo prod 实查）：
- `consumeThreadNums` = 5
- `maxReconsumeTimes` = 10（Suspend 后最多重试 10 次）
- blockHandler：sleep 2 秒后返回 `OrderAction.Suspend`（暂停当前队列 1 秒后重试）

## 历史消息消费范围

12 月 3 日原记录根据 MQ 堆积曲线判断该时段已消费完（阿里云控制台 `GID_FulfillmentSopRecommendAutoRefreshConsumer_prod`，实例 `MQ_INST_1941505946323830_BcfK60rM`，gaotu-fuwu-prod）：

当日 13:00-14:30 堆积量为 0。仅凭 backlog 为 0 不能证明未进死信或业务数据完整；原记录未提供逐消息、死信及业务落库核验。本结论不外推至 12 月 10 日。

## 当前状态与处置

2026-12-10：已定位下游限流和无用查询；student-center 优化已提交 [MR !1580](https://git.baijia.com/gaotu/yunying_workbench/student-center/-/merge_requests/1580)，目标 `release`，当前提交 `fd459bf9c2d8e70c80bace0b07bb75a165aa6d0e`，尚未合并或生产发布。新增专用延迟线程池打散 SOP 自动刷新发送；[免测编排 24866](https://qingzhou.baijia.com/#/publishArrangement/subPublishArrangement/publishPlan/detail?storyId=&pageNum=1&id=24866&action=edit) 只包含 student-center，student-data 本次不加入。测试泳道为原先无 student-center Pod 的 `test-gtbg-dev-3`；新版本已就绪并完成发送及失败重试验证。17:08（CST）准出全部强制卡点通过后已提交上线申请，接口返回200，读回 `releasePlanStep=4`（上线中）；尚未执行生产发布。

实际修改范围：student-center 内部 `UserLessonSituationRequest` 增加 `needKnowledge`（默认 `true`，`null` 仍查询）；`StudyDataClientController.userLessonList` 由 Apollo `studyData.userLesson.feign.skipKnowledge=true` 控制跳过查询，置 `false` 恢复原行为；`StudentStudyDataServiceImpl.userLessonList` 仅显式 `needKnowledge=false` 时跳过 `getLessonKnowledgeMap`，保留练习与直播答题取数。外部 Feign 契约不变。

分支 `feature-renewal-ai-skip-lesson-knowledge`，基于 `origin/release 7003ec0218f0a7cc4bb17defabc205a61ae2a790`。JDK 1.8.0_202 下 9 模块编译及 21 项测试通过（0 失败/错误/跳过），新发送类行覆盖率 54/61（88.52%）。真实 Controller、领域服务、MapStruct、线程池及生产者验证知识点默认兼容、消息格式/优先顺序、批次节奏、延迟封顶、部分任务拒绝时零发送、进度清理及重试。只替代外部 ACL、Redis 和 MQ 基础设施；尚未验证生产下游请求量。

线程池参数均在 Apollo `student-center/application`：`renewal.ai.autoRefresh.sop.send.maxDelayMs=3000`、`renewal.ai.autoRefresh.sop.send.intervalMs=50`、`renewal.ai.autoRefresh.sop.send.batchSize=1`。连同知识点开关共 4 个 key，TEST 已发布并回读，PROD 仅草稿。3 秒仅为计划延迟上限，实际排队和 MQ 发送耗时另计；单 Pod 所有刷新列表共享实际批次间隔，不是集群总 QPS 限流。队列为进程内存，关闭时取消未执行批次，不提供持久化补偿保证；不新增延迟 MQ，保留原 Topic、Tag、单学员报文、发送实例及 shardingKey。[TAPD 任务 1122531521001400553](https://www.tapd.cn/tapd_fe/22531521/task/detail/1122531521001400553) 已完成。

测试部署流水线 `1392886` 成功，目标 Pod `student-center-85b9b48569-pkwxb`（10.218.239.38）运行上述提交且 Eureka UP。容器内真实 `refreshSop` 服务入口验证非法 `batchSize=0` 后进度 Hash、开始时间均不存在；恢复 `batchSize=1` 后同一 3 人辅导班成功重试。`sopRefreshSendScheduler-thread-0` 在 16:49:53.881、16:49:53.957、16:49:54.039 发出 3 条 `ai-renew-refresh_test` 消息并取得 broker ID，间隔 76ms/82ms，原 `refresh_sop_auto` Tag、单学员 JSON 和 shardingKey 保持一致。以上证明发送受理及节奏，不等同于生产效果或消费业务全部完成。新 Pod 直连 Feign 接口返回 10 条总数、当前页 2 条。当前提交 CI `444641` 成功，AICR `3297` 完成 PASS：0 blocking/critical/high/medium，1 low（旧线程池孤儿 Bean 清理建议）。

[准出差异覆盖率报告 44888](https://qa.baijia.com/workbench/code-coverage/ccmReports?id=44888)（基础报告285390）对应 `fd459bf9`：154/178 行，86.52%，超过策略49的70%门槛；分支61.43%。告警、告警覆盖检查、后端代码覆盖率、ESAI-CR均达标，前端无执行服务且通过。平台单测覆盖率0%为非强卡，不能与本地21项测试混为同一口径。告警295480为自动用例参数格式拒绝，295485为测试调用线程classloader问题（已用应用TCCL复验）；均按非bug处理并读回status0，未创建TAPD缺陷。覆盖率耗时原因经执行端日志确认是源码下载、预编译和产物ZIP下载，未重复触发或手工改写覆盖率结果。

### 原处置记录与建议

**历史处置（2026-12-03 14:53）**：原记录称 Rule 179 从 20 调到 **100**（集群级 QPS，操作人张泽灵）；调高入口不能证明下游限流消除。

本轮已在 `initializeBatchRefresh` 接入专用单线程调度池，默认按每批 1 条、50ms 间隔发送；单次及多个请求共用实际发送节奏，达到计划延迟上限后也不集中放行。线上限流是否减少仍需生产发布后观察。

## 轻舟页面

- 流控规则：`https://qingzhou.baijia.com/#/myApp/flowProtection?appNid=baijia.gaotu.Business.operation-workbench.student-data`（「流控规则」tab，搜 FulfillmentSop）
- 容器伸缩：`https://qingzhou.baijia.com/#/myApp/podFlexible?appNid=baijia.gaotu.Business.operation-workbench.student-data`（prod-BJ-Ali1 有定时扩容，17:30 起 18 副本）

## 关键证据

### 2026-12-10 当前取证

- trace `student-data.168935.17968835766000291`（prod/default，2026-12-10 14:19:36.600–14:20:34.929；`trace_tree slow_or_error_only=false, exclude_mq=false`）→ MQ 自动刷新入口执行 58.3 秒，`doConsume` 无 error；2 次课节请求、4 次报告批量请求、26 次学科映射及 26 次知识点请求，其中知识点 1 次 429。
- 日志 `jiaoyan-base RecordLog:81`（prod，2026-12-10 14:19:43.178，同 trace）→ `[Sentinel]resource: /label/query-report-knowledge blocked ... FlowException, Rule: 13`，与调用链 FeignException `Blocked by Sentinel (flow limiting)` 一致。全量查同 trace 时须按 `service` 排除天眼告警转述，避免重复计数。
- 日志 `student-data AiSopAnalysisGenerator:356`（prod，2026-12-10 14:20:34.811，同 trace）→ `SOP分析结果更新并落库成功，分析项目数量: 12`；`FulfillmentSopRecommendCommonService:71` 14:20:34.929 → `updateAutoRefreshSopStatus update_success`。
- 代码 `student-center origin/master c111fb9b14de6be74b0a8047e7111320f6d67f4e`：`StudentStudyDataServiceImpl.java:321` 无条件 `getLessonKnowledgeMap`；`StudyReportAclServiceImpl.java:188` 按课节分批，源码默认每批 20；`StudyDataClientController.java:121` 的转换和 `UserLessonSituationFeignResponse.java:31` 均无知识点字段。源码默认批大小不等于本次已核实的生产配置。
- 代码 `study-report origin/master 0615968a88a39d9f342945cabd85d6ebd2c77283`：`ReportFeignServiceImpl.java:982` 按课节提交 `CompletableFuture.supplyAsync`；`KnowledgeAnalysisServiceImpl.java:1104` 调知识点接口；`JiaoyanBaseFacade.java:51/64` 查学科映射。知识点请求内已批量传 labelIdList，放大维度是课节。
- 代码 `student-data origin/master 391b86e3c`：`LessonStudyClaimer.java:67` 开启 showReport，`:76` 查课节，`:117` 转换不读取知识点。线上日志镜像 `release-370a2351-20261209112020`；相关 Claimer、SOP生成器、DynamicDataParser 文件与 `370a2351` 比较无差异。
- 推断：双 MD5 的完整 Prompt 与触发 Prompt 分别提取动态数据，可能解释本样本重复课节取数；未逐次关联两个调用来源，不将其当作已确认的唯一原因。

### 2026-12-03 原记录

以下为历史标识，本次未重新核验其当日控制台数据。

| 字段 | 值 |
|---|---|
| topic | ai-renew-refresh_prod |
| tag | refresh_sop_auto |
| consumer group | GID_FulfillmentSopRecommendAutoRefreshConsumer_prod |
| MQ 实例 | MQ_INST_1941505946323830_BcfK60rM（gaotu-fuwu-prod） |
| Sentinel Rule | 179，集群总体 QPS；调整前 20，2026-12-03 14:53 调整为 100 |
| 生产方 | student-center `AiRenewServiceImpl#initializeBatchRefresh` |

## 涉及系统

- student-data、student-center、study-report、jiaoyan-base、Sentinel、阿里云 ONS
