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

2026-12-10：已定位下游限流和无用查询；student-center 优化已提交 [MR !1580](https://git.baijia.com/gaotu/yunying_workbench/student-center/-/merge_requests/1580)，目标 `release`，尚未合并或发布。生产配置未修改，线上效果待发布后验证。

实际修改范围：student-center 内部 `UserLessonSituationRequest` 增加 `needKnowledge`（默认 `true`，`null` 仍查询）；`StudyDataClientController.userLessonList` 设置为 `false`；`StudentStudyDataServiceImpl.userLessonList` 仅显式 `false` 时跳过 `getLessonKnowledgeMap`，保留练习与直播答题取数。外部 Feign 契约不变。

分支 `feature-renewal-ai-skip-lesson-knowledge`，提交 `161a54eba1b5e0ec9769077894fbb91ea4fa708c`，基于 `origin/release 7003ec0218f0a7cc4bb17defabc205a61ae2a790`。JDK 1.8.0_202 下干净编译 9 个关联模块并运行 `StudyDataClientControllerTest`，7 个测试通过（0 失败/错误/跳过）：真实 Controller、领域服务、MapStruct 验证 Feign 跳过知识点、默认/true/null 继续查询、报告分页与其他字段保留及异常行为。仅替代外部 ACL 和 Redis；尚未验证发布后的实际下游请求量。

### 原处置记录与建议

**历史处置（2026-12-03 14:53）**：原记录称 Rule 179 从 20 调到 **100**（集群级 QPS，操作人张泽灵）；调高入口不能证明下游限流消除。

如仍有零星触发，再考虑 student-center 侧 `initializeBatchRefresh` 批量 `sendOrderedMessage` 之间加 100ms 间隔打散瞬时 burst。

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
