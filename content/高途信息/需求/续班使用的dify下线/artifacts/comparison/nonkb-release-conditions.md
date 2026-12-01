# 13非知识库上线条件核对

## 当前有效状态（2026-12-01）

本报告当前口径已覆盖此前 11 月 30 日历史快照：13/13 TEST 请求内隔离及下游/数据库回读已完成，Arthas strict 已恢复且 stop 后 8563 端口拒绝连接；这证明样本范围内旧模型访问器不可用时仍可走真实网关，不是全网断开 Dify。生产尚未执行 DDL、提示词数据、Apollo 覆盖、发布回读或生产推理，当前可直接开启 0 项。

首批不再固定为服务 SOP。正在统计生产调用量后从 13 个非知识库场景选择低量候选；服务 SOP 的历史页面/V2证据仅作为候选材料，不构成最终选型。知识库四应用继续暂缓。

生产前置按场景执行：Mapper 无条件读取 `gateway_core_prompt` 时，兼容 DDL 必须先于代码；再准备目标场景完整本地提示词/动态依赖，按 PROD agent 配置 `ai.agent.accessor.override.map` 及需要的 `llm.gateway.application-prompt-formats`，发布后逐项回读并验证真实链路。首批 SOP 材料的 `02-prompt-data.sql` 无 DML、format patch 为空增量，不得误写成需执行的 DML或整键覆盖；其他 12 项仍需各自数据与格式核对。

生产模型基准已闭合：2026-12-01 09:53 只读确认服务 SOP 当前 model 为 `doubao-seed-2-0-lite-260428`，与已验收迁移基准一致；原 params `stop=[]`，新增 `json_object` 属结构约束差异，旧别名仍重定向同目标且无 `redirectDefaultParams`。不再将模型来源列为待确认。

证据与发布准备：`artifacts/release-preparation/materials.md`、`requirements-and-scope.md`、`00-precheck.sql`~`05-rollback.sql`；TAPD story [1122531521001399615](https://www.tapd.cn/22531521/story/detail/1122531521001399615)，任务 [1122531521001399616](https://www.tapd.cn/22531521/task/detail/1122531521001399616)；青舟免测编排 [24636](https://qingzhou.baijia.com/#/publishArrangement/subPublishArrangement/publishPlan/detail?storyId=&pageNum=1&id=24636&action=edit) 已创建，包含 student-data 三部署、feature 分支提测、release 上线分支。免测创建不等于审批通过；回滚镜像仍须上线前按生产当前实例重新核对，计划默认回滚值不作为生产证据。

## 逐场景清单

以下“业务状态”仅为上述生产快照能支持的范围。13项迁移平台状态均未知：没有可复用的PROD ai.agent.accessor.override.map当前发布值或逐agent platform_type生效证明。业务开启不能等于平台2已开启。

|场景|生产业务状态（历史）|PROD agent号|待准备格式|模型/thinking约束|
|---|---|---|---|---|
|用户画像|实时启用，T+N关闭；模块未禁用|256917438512284672|USER_FLAT|原目标doubao-seed-2-0-lite-260428，默认thinking开启|
|沟通摘要|实时启用，T+N关闭；模块未禁用|257085994022484992|USER_FLAT|原目标直呼；默认thinking开启|
|服务SOP|模块未禁用；具体触发开关本证据未覆盖|256919048417231872|V2调用方完整prompt|保持SOP独立模型及thinking，不能套1.5 disabled|
|高中分层|映射存在且模块未禁用；触发条件未逐项确认|263057785613229056|USER_FLAT|旧1.5别名有效thinking关闭；新显式disabled、text|
|素养分层|映射存在且模块未禁用；触发条件未逐项确认|263080101791455232|USER_FLAT|旧1.5别名有效thinking关闭；新显式disabled、text|
|根因精品|模块未禁用，预测/异步/fast为true；逐应用实际触发未知|256995079971961856|SYSTEM_USER_FLAT|按各自旧模型与有效参数迁移；不统一套thinking规则|
|根因素养|模块未禁用，预测/异步/fast为true；逐应用实际触发未知|261424983727715328|SYSTEM_USER_FLAT|按各自旧模型与有效参数迁移；不统一套thinking规则|
|旅程精品|模块未禁用，预测/异步/fast为true；逐应用实际触发未知|256994902246699008|SYSTEM_USER_FLAT|按各自旧模型与有效参数迁移；不统一套thinking规则|
|旅程素养|模块未禁用，预测/异步/fast为true；逐应用实际触发未知|261425291830803456|SYSTEM_USER_FLAT|按各自旧模型与有效参数迁移；不统一套thinking规则|
|体验精品|模块未禁用，预测/异步/fast为true；逐应用实际触发未知|256994989452607488|SYSTEM_USER_FLAT|按各自旧模型与有效参数迁移；不统一套thinking规则|
|体验素养|模块未禁用，预测/异步/fast为true；逐应用实际触发未知|261425172233344000|SYSTEM_USER_FLAT|按各自旧模型与有效参数迁移；不统一套thinking规则|
|NPS精品|模块未禁用，预测/异步/fast为true；逐应用实际触发未知|256995228385317888|SYSTEM_USER_FLAT|按各自旧模型与有效参数迁移；不统一套thinking规则|
|NPS素养|模块未禁用，预测/异步/fast为true；逐应用实际触发未知|261424755557579776|SYSTEM_USER_FLAT|按各自旧模型与有效参数迁移；不统一套thinking规则|

所有13项待切平台条件相同：按上表PROD agent号配置platformType=2、各自model/params；不能把TEST agent号原样复制。格式map按PROD application.number键，而非agent号。各应用号见format-application-map.md。本地prompt_config原core/后处理/动态元数据仍保留；B类gateway_core_prompt保存对应生产外system原文，NPS素养与精品不可互用。平台命令覆盖优先于Apollo，Apollo优先DB；撤回覆盖后DB若仍1将回旧平台。

## 上线门槛与建议

1. 生产DDL当前状态待确认：Mapper无条件读列，所以不能靠迁移关闭安全跳过DDL。先DDL及本地模板数据，再兼容代码，最后按单agent切换；本次没有执行任何一步。
2. 生产独立网关domain/apiKey与真实费用身份来源待确认。TEST非空只证明TEST；网关apiKey为空会回退本地agent.accessKey，不能把旧Dify凭据误当独立网关凭据。
3. 13项旧Dify不可用条件实际验证仍未完成；已有有限输入相等及TEST成功不替代该目标。SOP近期trace 4af27f81-55d0-4217-a9a1-1d16a938356b.0.3是优先候选依据，精确Pod/commit尚未独立确认，不能据此宣布可全量上线。
4. 历史模板、format/model/有效thinking需要以各应用版本配套交付；SOP当前同源接口与历史V2格式存在入口差异，不能把一条入口证据无条件替代所有SOP入口。

## 回滚边界

切回Dify要求旧Dify平台、应用、密钥、模型与所需上下文仍存在且可访问。满足“新链路不依赖旧应用”不意味着删除旧应用后还能旧路回滚；本阶段不实际删除。

代码回滚不恢复Apollo已发布值、不恢复本地prompt/agent/application数据，也不撤销已落库的AI结果或外部业务副作用。须分别保留配置发布版本、每行变更前值和数据回滚方案；不得用撤代码替代数据恢复。新增列通常应保留兼容，是否删列必须独立判断，不能随代码回滚自动删。

结论：可推荐SOP作为后续单场景先开候选，尚不能从现有证据宣布任一场景生产切换条件已全部满足。未知项是当前证据缺口，不是已证实权限/外部阻塞。知识库四应用不在本报告范围，不调查、不切换。


## 2026-11-30 20:11 +0800 当前生产只读复核（覆盖上文对应历史未知）

已执行mysql-query DMS结构查询及Apollo config-server已发布application读取，无模型调用、无生产写。证据：`nonkb-prod-ddl-current.txt`、`nonkb-prod-readiness-current.json`（Apollo时间20:11:49+0800）。

|条件|当前实际结果|上线含义|
|---|---|---|
|ees_data.ai_application.gateway_core_prompt|SHOW COLUMNS返回[]，total_count=0|确定缺列，需DDL；当前代码Mapper无条件读取，不能仅关闭开关绕过|
|ai.agent.accessor.override.map|已发布值{}|13个目标agent均无平台2/model/params覆盖；没有“已按迁移配置切换”的依据|
|llm.gateway.application-prompt-formats|application未配置|13项目标格式映射尚未发布；普通路径默认结构化消息，不等于已验收flat包装|
|llm.gateway.domain|application未配置|47b3dcb7代码默认https://llm.baijia.com，不是空地址；仍需按实际生产运行版本确认默认值|
|llm.gateway.chat-path|application未配置|47b3dcb7默认/v1/chat/completions|
|llm.gateway.default-model|application未配置|47b3dcb7默认claude-sonnet-5，不能当13项目标模型已对齐|
|llm.gateway.api-key|已发布、非空=true|已取得生产独立网关配置来源证明；没有输出密钥，也没有推理验证其鉴权有效性|

上述平台/格式缺口对表中13行全部适用；生产DB platform_type本轮未逐项重查，故{}只证明无Apollo覆盖，不能推出全部有效平台均1或均关闭。此处config-server证明已发布，不等于生产每个Pod已加载，未宣称运行时回读。

现在可明确处理的生产前置是补列、准备13项本地模板与应用格式、按PROD agent号准备对应平台/model/params覆盖；不是让owner回答配置是否存在。独立凭据“是否存在”缺口已关闭，鉴权有效性仍未用生产推理验证。既有TEST不可用验证未完成这一主任务边界及回滚限制保持不变。
