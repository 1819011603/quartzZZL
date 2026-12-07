# 好友关系延迟校验 MQ 堆积告警排查

> 适用症状：CMDB 高优预警「rocketmq - 消息堆积量(Group)」告警对象为
> `GID_friend_relation_delay_check_prod`（应用 counseling-workbench.student-data-dws），
> 或同链路的 `GID_student_data_relation_summary_prod` / `GID_student-data_ods_sync_user_teacher_prod` 一起堆积。

## 消费链路（谁在消费、上下游是谁）

```
[机器人/关系上游事件]
  ├─ gaotu_link_tutorWechat_task_prod (TutorWechatConsumer, 老师绑微信事件)
  │    └─ tutorWechatInfoSync: 每条事件分页遍历该机器人【全部好友】
  │         └─ updateWechatAndRelation(每对师生一次)
  │              └─ 发 delay_wechat_relation_summary_prod (10s 延迟, tag wechat_summary)
  │                   └─ FriendWechatRelationSummaryConsumer (GID_student_data_relation_summary_prod)
  │                        └─ friendWechatRelationSummary(每对师生)
  │                             ├─ 发 friend_relation_delay_check_prod (5min 延迟) ← 告警的 topic
  │                             │    └─ FriendRelationDelayCheckConsumer (GID_friend_relation_delay_check_prod)
  │                             │         └─ delayCheckFriendRelation: 查 3 张表 + 【每条一次 LINKUP RPC】
  │                             │              └─ 异常 ReconsumeLater(最多 10 次)
  │                             └─ 发 user_teacher_relation_event (关系变更事件)
  │                                  ├─ DwsUserTeacherConsumer (GID_student-data_ods_sync_user_teacher_prod, 大班花名册)
  │                                  ├─ DwsSmallUserTeacherConsumer (小班花名册)
  │                                  ├─ IntimacySyncConsumer (GID_student_data_service_intimacy_calculate_prod, ES+亲密度)
  │                                  └─ AdsSubclazzUserSyncConsumer 等 ES 花名册链
  ├─ ss-msg-friend-add (SSFriendAddConsumer, 加好友) → 延迟加好友 → friendRelationDelaySyncV2 → updateWechatAndRelation
  ├─ ss-msg-friend-remark-change (SSFriendRemarkConsumer, 备注) → wechatRemarkSync → updateWechatAndRelation
  └─ ss-id-mapping-result (SSUserMappingConsumer, 用户绑定映射) → userWechatInfoSync → updateWechatAndRelation
```

放大点：
- **tutorWechatInfoSync 是乘法器**：1 条绑微信事件 ≈ 该机器人全部好友数（几百~几千）次关系重算。
- 写放大保护：summary/check 消息均有 Redis 按 (accountId,userId) 10 分钟去重
  （`delay.check.friend.relation.cache.time` 默认 600s），但只在「同一对师生反复重算」时生效，挡不住「大量不同对」。
- 校验消费失败会 ReconsumeLater ≤10 次（`delay.check.friend.relation.retryTimes` 默认 10），LINKUP 慢时堆积加速。

## 关键 Apollo（student-data / PROD / application）

| key | 线上值 | 含义 |
|---|---|---|
| `delay.check.friend.relation.topic` | friend_relation_delay_check_prod | 告警 topic |
| `delay.check.friend.relation.group` | GID_friend_relation_delay_check_prod | 告警 group |
| `delay.check.friend.relation.time` | 300000 | 校验消息延迟 5 分钟（born+5min 才投递） |
| `delay.check.friend.relation.consume.nums` | 3 | 每 pod 消费线程数（16 pod ≈ 48 并发） |
| `delay.check.friend.relation.switch` | true | 生产端总开关（置 false 停发新校验消息） |
| `delay.check.friend.relation.consume.switch` | 未配(默认true) | 消费端开关（置 false 直接 Commit 清堆积） |
| `new.sql.interface.diff.switch` | 未配(默认true) | 校验时是否真调 LINKUP 比对（关掉则只查库） |

## 排查步骤（按序，工具见 reference_rocketmq_console_query / mcpcli aliyun_console）

1. **堆积曲线定起涨点**：`ons_group_backlog_curve -k group_id=GID_friend_relation_delay_check_prod -k instance_id=MQ_INST_1941505946323830_BcfK60rM -k region=cn-beijing`。
   曲线是 10 分钟粒度，起涨点 = 生产洪峰 born 时间减 5 分钟延迟。
2. **爆炸半径**：`ons_group_backlog_top -k instance_id=... -k region=cn-beijing`。
   summary / ods_sync_user_teacher / tlu_learn_delay 同涨 ⇒ 上游关系重算风暴；只有 delay_check 涨 ⇒ LINKUP 消费变慢。
3. **区分新消息 vs 重试**：`ons_message_list` 按 topic 采样看 `reconsumeTimes` 分布——全 0 是生产洪峰，>0 占多是消费失败重试。
4. **错误日志**：get_log_v2 serviceName=student-data-dws logType=error，查
   `FriendRelationDelayCheckConsumer:59`（消费失败）与 `LinkRelationAclService:90`（SocketTimeout → 调 LINKUP.GAOTU100.COM 失败）。
   LINKUP 超时既可能是堆积的结果（被打垮），也可能是堆积的原因。
5. **找生产洪峰源头**（案例 2026-12-07 的实锤方法）：对上游四个事件 topic 分时段比消息量（`ons_message_list` 的 matchedInWindow，
   `limit=1` 只要计数），基线 vs 告警时段，谁爆增谁是源头：
   - `gaotu_link_tutorWechat_task_prod`（实例 `MQ_INST_1941505946323830_Bay8En7I`，乘法器，重点）
   - `ss-msg-friend-add`、`ss-msg-friend-remark-change`、`ss-id-mapping-result`（实例 `MQ_INST_1941505946323830_BbSi3Pog`）
   记得同时拉**前几晚同时段**做基线——判断是「每晚固定任务」还是「今晚新异常」。
6. **定性到操作人**（tutorWechat create 风暴专用）：
   - `ons_message_list` 看 bornHost → 定位发的 pod；`ons_message_trace` 看生产方（默认组看不出应用，要靠 bornHost+日志）。
   - **arch-xjob-admin 审计日志是关键证据源**：`get_log_v2` queryStr=`<Handler名>`（如 SyncStormSunDeviceHandler）全服务全文搜，
     能拿到 `loginUser: xxx uri: /jobinfo/update ...` 的完整配置改动记录（谁、几点、什么参数）。
   - `get_log_v2` serviceName=`linkup-gaotu100-com`（**不是** linkup/gaotu_link）查 linkup 日志；XxlJobExecutor register 行可确认新版本滚动时间线。
   - 拿 linkup 仓库（`qingzhou_get_service_info -k service_code=gaotu_link` 返回 gitCloneCmd）看发布 commit 和触发链路代码。
   - `trace_tree` 反查 HTTP 绑定的调用方（如 wxaide-web-serve `/user-robot/queryAndAdd` → damai `/tongbao/tutor/manualBind` → linkup bind）。
7. 产出定性：上游事件风暴（找 gaotu_link/urobot 侧根因，归属对方团队）/ 自身消费变慢（LINKUP）/ 定时任务批量触发（xjob jobGroup 530 的 23 点统计任务）。

## 已知坑

- **get_log_v2 的 grep 只扫服务端前 100 条**：风暴期 100 条 ≈ 亚秒级日志，大窗口 grep 0 命中不代表没发生，必须收窄窗口。
- **mesh sidecar 日志会刷屏 app 日志流**（`uqun/mesh` Http1 行），风暴期业务日志被淹没，grep 空结果先想到这个。
- queryStr 带中文短语会被分词成 OR 匹配到无关巨型日志，别用；`serviceName + grep` 收窄窗口更可靠。
- 延迟消息 born=生产时间、store=投递时间：`delay.check` born+5min、summary born+10s，对时间轴时要减延迟。
- `timingTriggerOverallIntimacy` 把亲密度重算定时到**次日 01:00-04:20**（afterTodayStart=25h + hash%200min，均未配走默认）：
   `GID_student_data_composite_intimacy_calculate_prod` 凌晨堆 140 万属每日常规波次，凌晨看完会自然消掉，别误判成本次事故。

## 处置手段（线上变更需用户授权后才执行）

- 止血源头：找 gaotu_link/urobot 停/降上游事件（归属对方团队）。
- 停止生产新校验消息：`delay.check.friend.relation.switch=false`（写放大 Redis 键 10 分钟过期后即不再有新消息）。
- 快速清堆积：`delay.check.friend.relation.consume.switch=false`（消费直接 Commit，**会丢校验**，确认不影响业务再动）。
- 提吞吐：`delay.check.friend.relation.consume.nums` 调大、扩 dws pod 数。
