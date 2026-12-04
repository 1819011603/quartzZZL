# SOP自动刷新 Sentinel 流控告警——进页面触发辅导班批量 MQ 瞬时超 QPS

## 检索信息

- 状态：已解决
- 关键词：SOP自动刷新,Sentinel,流控,批量MQ
- 关键 ID：Rule 179；ai-renew-refresh_prod；refresh_sop_auto
- 记录日期：2026-12-03

## 反馈信息

- 来源：原记录中的生产告警与排查结果，详见下方现象与关键证据。

## 现象

告警：`student-data` prod，Sentinel 流控告警，连续发生 3 次，1 分钟内超 5 条异常日志，最近一次 353 条。

```
RecordLog:81 — [Sentinel]resource: FulfillmentSopRecommendAutoRefreshService#doConsume blocked
  Caused by: FlowException, Rule: 179
```

topic：`ai-renew-refresh_prod`，tag：`refresh_sop_auto`，时间：13:58-14:01。

## 结论

**触发路径**：老师打开续班工作台页面 → student-center `AiRenewServiceImpl#refreshSopProcess` → `initializeBatchRefresh` → 在线程池里给辅导班**所有活跃学员**各发一条 MQ（`sendOrderedMessage` 批量投递，几乎同时）→ student-data 消费侧瞬时 QPS 超过 Sentinel Rule 179 阈值。

**Rule 179 配置**（轻舟流量防护页面实查）：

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

## 是否有数据丢失

**无**。MQ 堆积曲线（阿里云控制台 `GID_FulfillmentSopRecommendAutoRefreshConsumer_prod`，实例 `MQ_INST_1941505946323830_BcfK60rM`，gaotu-fuwu-prod）：

13:00-14:30 整段时间堆积量**始终为 0**，当前 backlog = 0。流控触发的消息在重试窗口内全部消费完毕。

## 当前状态与处置

原记录记载：2026-12-03 14:53 已调高阈值；后续告警是否持续消除未另行复核。

### 原处置记录与建议

**已处置（2026-12-03 14:53）**：Rule 179 阈值已从 20 调高到 **100**（集群级 QPS，经轻舟流量防护页面编辑，操作人张泽灵），后续该告警应消除。

如仍有零星触发，再考虑 student-center 侧 `initializeBatchRefresh` 批量 `sendOrderedMessage` 之间加 100ms 间隔打散瞬时 burst。

## 轻舟页面

- 流控规则：`https://qingzhou.baijia.com/#/myApp/flowProtection?appNid=baijia.gaotu.Business.operation-workbench.student-data`（「流控规则」tab，搜 FulfillmentSop）
- 容器伸缩：`https://qingzhou.baijia.com/#/myApp/podFlexible?appNid=baijia.gaotu.Business.operation-workbench.student-data`（prod-BJ-Ali1 有定时扩容，17:30 起 18 副本）

## 关键证据

以下保留原记录的标识与证据；本次仅规范文档格式，未重新查询线上。

| 字段 | 值 |
|---|---|
| topic | ai-renew-refresh_prod |
| tag | refresh_sop_auto |
| consumer group | GID_FulfillmentSopRecommendAutoRefreshConsumer_prod |
| MQ 实例 | MQ_INST_1941505946323830_BcfK60rM（gaotu-fuwu-prod） |
| Sentinel Rule | 179，集群总体 QPS；调整前 20，2026-12-03 14:53 调整为 100 |
| 生产方 | student-center `AiRenewServiceImpl#initializeBatchRefresh` |

## 涉及系统

- student-data、student-center、Sentinel、阿里云 ONS
