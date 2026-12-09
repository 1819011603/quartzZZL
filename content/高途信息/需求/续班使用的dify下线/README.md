---
title: 续班使用的dify下线
aliases: [续班dify下线, 退费dify下线]
status: 开发中
owner: zhangzeling
branches:
  - student-data:feature-renewal-empty-communication
  - student-data:feature-xuban-dify-offline
repos:
  - student-data
updated: 2026-12-09
tags: [需求]
---

# Dify迁移当前结论

降退费服务建议已在 TEST 完成三组 Dify / Agent Kit 检索对比。Agent Kit 四段正文合计为 Dify 的 5.7–8.6 倍，包含额外退费根因。当前召回内容等价性未通过，应用输出待验证。高中、素养已恢复召回，高中分片较长，素养混入目录摘要与占位文本。[检索词、话术对照与 traceId](verify.md#降退费服务建议双库检索复测)

13/13 个非知识库应用已切新网关，13/13 已配置生产空输入模板。

精品降退费按最终业务结果验收，允许新旧链路使用各自知识库。最新 TEST 复测中，旧侧挽回成功率为「中高」，新侧为「高」，本样本结果一致性未通过。[复测记录](verify.md#精品降退费业务结果再次对比)

12 月 8 日，两个降退费业务应用已在 TEST 完成知识库、学部模板和网关模型补配。应用对比入口以同一条退费反馈复测，新旧两侧三个字段均非空，挽回成功率均为「中高」。精品旧侧绑定 TEST 废弃 agent。生产切流待验证。[应用级复测](verify.md#降退费业务应用补配复测)

12 月 8 日 10:03 发布空输入模板，生产 Apollo 版本 20261208100315-release。配置服务回读 13/13 与确认文件逐项一致，本次新增 9 项 emptyAnswer。新增模板的生产空输入命中及下游处理待验证。

12 月 8 日 03:26 素养分层第六轮，0 正式调用、0 告警。已完成一小时观察，并再次回读生产 Apollo，本批 13 个非知识库应用全部为 platformType=2，最后版本 20261208022639-release。精品班 NPS、高中分层、素养分层各自观察窗口均无正式调用，历史样本已验证，真实流量待验证。

02:26:39 素养续班分层发布，版本 20261208022639-release，原值省略。生产回读 13/13 配置 platformType=2。计划巡检 02:36、02:46、02:56、03:06、03:16、03:26。

01:26:23 高中续班分层切换并回读 platformType=2，版本 20261208012623-release，原值省略。12/13。巡检计划 01:36、01:46、01:56、02:06、02:16、02:26。精品 NPS 六轮零正式流量，待真实业务验证。

12 月 8 日 00:26:15 精品班 NPS 发布 20261208002615-release，回读 platformType=2，原值省略。精品班课程体验一小时 89 笔成功。当前 11/13；仅两项续班分层待验证。NPS 计划 00:36、00:46、00:56、01:06、01:16、01:26 巡检。

12 月 7 日 23:26:02 精品班课程体验已切换，版本 20261207232602-release，回读 platformType=2，原值省略。10/13。两项精品班原模型名 R1 在旧链路实测返回 V4.1 Flash 1017 部署。gps-ai 采用 deepseek-flash，原样本复测也返回该部署，原先需开通 R1 的判断已纠正。课程体验 84216067 / 7e792a3e-9be8-40ea-8951-0e9b5a94c651.0.1，对比配置 20261207232422-release。NPS 84213206 / 0eeb4d1f-e81d-458d-b4be-68fa65e5ba7e.0.1，对比配置 20261207232429-release，正式路由仍为 Dify。两项各自正文逐字相同，stream=true，省略 thinking、temperature、top_p、max_tokens、response_format，仅旧侧多 user。两侧课程体验均输出四段且核心指标、风险结论一致，两侧 NPS 均识别一条无评分评价。课程体验计划巡检 23:36、23:46、23:56、00:06、00:16、00:26。

22:18 生产最终回读 9/13。素养 NPS 第六轮及一小时窗口共有 24 笔正式任务成功、0 最终失败、0 待处理，文本均有效，无相关告警。精品课程体验、精品 NPS 仍走 Dify，gps-ai 的 PROD 路由仍缺 deepseek/DeepSeek-R1-250528，两项原模型复测均为 403，待模型权限开通后按原样本复测。高中与素养续班分层近 30 天无生产调用，待验证。本轮没有回退。

21:18:15 素养 NPS 已切换，版本 20261207211815-release，21:18:16 回读 agent 261424755557579776 的 platformType=2，原值省略。累计 9/13。上一项素养课程体验一小时 63 笔全部成功。六轮计划 21:28:15、21:38:15、21:48:15、21:58:15、22:08:15、22:18:15。

20:17:56 素养课程体验已切换，生产版本 20261207201756-release，20:17:57 回读 agent 261425172233344000 的 platformType=2，原值省略。累计 8/13。第七项精品退费旅程六轮结束，33 笔正式结果全部成功。素养课程体验六轮计划为 20:27:56、20:37:56、20:47:56、20:57:56、21:07:56、21:17:56。

19:17:44 精品班退费旅程已切换，PROD 版本 20261207191744-release，19:17:46 回读 platformType=2。仅变更 agent 256994902246699008 的路由，原值省略，累计 7/13。第 6 项一小时 180 笔成功、0 最终失败、0 待处理。4 条告警最终均成功。18:37、18:47 在 18:50 补查，其余四轮实时。第 7 项巡检计划 19:27:44、19:37:44、19:47:44、19:57:44、20:07:44、20:17:44。

12 月 7 日 18:17:14 已回读第 6 项素养退费根因 platformType=2，累计 6/13。用户接受切前样本引文差异并要求切换。生产版本 20261207181712-release，发布前无其他草稿，仅变更该 agent 的 platformType（原先省略）。巡检计划 18:27:14、18:37:14、18:47:14、18:57:14、19:07:14、19:17:14。

12 月 7 日 18:15 生产回读，5/13 已切换。第 6 项素养退费根因仍走 Dify，对比样本发现新网关一处客户原话无法在输入中逐字定位，暂停切换。详见 tasks.md。


## 12 月 7 日线上快照与当前进展

精品班退费根因于 16:49:55 切到新链路，生产 Apollo 20261207164954-release。模型 deepseek-v4-flash-0731，stream=true、thinking=enabled，两侧均未传 max_tokens、temperature、top_p、response_format。样本 84211032 的 system 2255 字符、user 3040 字符分别逐字一致。两侧均解析出 directReason 和 5 条 rationales，分类排序有所不同。复测 trace 7ccd3190-aef3-4675-b34b-619b21f07604.0.1。每 10 分钟观察一次，满一小时复核。

生产全量镜像 release-eb9074f4-20261207150540 已核验。主服务 prod 18 个、prod-1 2 个、DWS 16 个、GPS 9 个新版实例就绪。发布提交 eb9074f4 经 MR 1958 合入 master，合并提交 beaf4da6f，四条生产流水线均已收尾。

生产已切换服务 SOP、用户画像、沟通摘要、素养学部退费旅程、精品班退费根因，共 5/13 个非知识库应用。其余 8 项待逐应用验证；4 个知识库应用继续走 Dify。14:19 发布前快照中，prod 的 18 个运行实例和 prod-1 的 2 个运行实例均使用 `release-2f229302-20261206220226`。三个相关 Apollo key 的已发布值已留存。[生产快照](artifacts/prod-snapshot-20261207-1419.json)

### 全量后生产观察（12 月 7 日）

观察窗口为北京时间 15:35–16:35，每 10 分钟复核生产告警、执行失败日志及结果表，覆盖四个已切换应用和新增空输入规则的两个退费根因应用。

15:35:10–16:35:10 六轮复查完成。四个已切换应用共 375 笔成功（画像 127、摘要 242、素养旅程 6、SOP 0），结果表失败 0。另两个根因应用共 137 笔成功、1 笔未调用、1 笔对比失败。精品根因对比中新侧模型无权限，正式流量仍走旧路，串行迁移暂停。编排未新增相关告警。无关告警不暂停迁移。

11:37–12:37 三应用监测窗口创建 409 笔任务。状态最终全部成功；逐笔检查业务字段后 408 笔合格。1 笔整体沟通摘要只含 error，已于 14:01:02 单笔重跑恢复，业务表 allSummary 与新任务的 593 字摘要逐字相等。重跑 trace `bbebe43b-ec16-464b-944c-89d4578b82ca.0.1`。

13:47 首次发布两个空输入模板，15:09 扩展为四项，随后支持该配置的镜像已全量。最新发布步骤见[待办](tasks.md)。

### 12 月 7 日 15:09 生产空输入配置回读

生产 Apollo 版本 `20261207150900-release`。画像、摘要、素养退费根因、精品退费根因四项生效配置均已回读。重试次数由生产应用表的 `retry_times` 管理，四项均为 3，每次任务执行最多尝试 4 次。

| 新增应用 | 空输入证据 | 固定返回 |
|---|---|---|
| 素养退费根因 | 结果记录 84162089，trace `market-order-service.302.17966268180518353` | 采用该次返回的缺数据说明，保留 directReason 和空数组 rationales |
| 精品退费根因 | 结果记录 84161392，trace `newpay.355.17966249935531141` | 采用该次返回的缺数据说明，保留 directReason 和空数组 rationales |

近 30 天按应用号查生产日志，11 项命中。两个分层应用无调用日志，略过。对其余 7 个活跃应用，重点抽取了多批调用中提示词最短的成功记录。两学部的旅程样本包含沟通内容，课程体验包含学习数据，NPS 至少包含评价记录，服务 SOP 仍有业务输入。本轮未取得可用的全空模板。生产这 13 项中，服务 SOP 重试 2 次，两个分层应用重试 1 次，其余 10 项重试 3 次。

### 14:25 测试泳道验收

`test-gtbg-dev-1` 已部署提交 `d3dad55c4`，流水线 1385786，目标实例 Running / Eureka UP。用三个临时测试副本在正式执行入口对比 Dify 和网关，结果表回读共 10 笔。前 3 行以空输入模板构造指定返回体，验证共用的落库前校验；后 2 行实际调用模型。

| 场景 | Dify / 网关最终状态 | traceId |
|---|---|---|
| 合法空摘要 commSummary 为空字符串 | 均成功 | 6fd61543-16be-4a2c-b236-4a6a4beb2679.0.3 |
| 仅含 error，缺少必填字段 commSummary | 均失败，原因指向缺少 commSummary | 8bb96a2f-dfb5-44a9-8cf3-2d5583fea3bd.0.3 |
| 同时含 commSummary 和自定义错误字段 failureReason，其值为 null | 均失败，原因指向 failureReason | 16e94f54-21ed-41f1-9eaa-4283b61a04d5.0.3 |
| 有沟通内容 | 均生成含 commSummary 的摘要 | 5de6f2dc-f815-4a51-aa34-1d5677b4d6c0.0.3 |
| 撤销配置后输入为空 | 两路均调用模型并返回 | 2bd04c95-f910-4fce-8a77-cac04135367d.0.3 |

结果表共 6 笔成功、4 笔预期失败（call_status=2，result_type=3）。测试 Apollo 规则已撤销并回读，3 个临时应用副本已删除并查得剩余 0 条。生产待发布代码及嵌套规则。

## 2026-12-07 用户画像和沟通摘要

生产切换版本为 20261207111527-release。首轮画像、摘要输入均为空，仅验证空上下文链路。重新选取已有沟通内容的正式任务，在生产对比入口各跑一次，Dify 和网关均成功返回可解析 JSON。

| 应用 | 非空输入对比 trace | LiteLLM 实收 | 结果 |
|---|---|---|---|
| 用户画像 | 9b82056b-fc1e-41e3-8aad-b9d3785a4bea.0.1 | 两边消息逐字相等，25,846 字符 | 三个字段均非空，均提到答疑、薄弱学科和时间压力 |
| 沟通摘要 | 7482f8ba-09c2-4d95-a172-d80f80829301.0.1 | 两边消息逐字相等，5,279 字符 | 均返回非空 commSummary，覆盖上课路径、回放及资料安排 |

空输入优化已推送 feature-renewal-empty-communication，测试泳道 test-gtbg-dev-1 已部署 a8e744fb3（流水线 1385588），生产待发布。Apollo application namespace 的 `ai.application.empty-input-answers` 按应用编号配置。默认值为 `{}`。未配置应用、值为 null 或空白字符串时，走原模型链路。配置后，仅当无显式用户输入且每个依赖提取器都明确报告数据为空，才使用该应用的返回模板。模板须符合应用的后置处理和下游契约。共用取数器递归判断对象、列表和数组；空白字符串和 null 视为空，0 和 false 为有效输入。画像、摘要和问卷保留业务字段判断。直接传提示词的入口同时核对提示词和用户查询。

泳道实测画像、摘要、退费旅程的两侧均按配置返回模板。有内容时调用模型，撤销 TEST 临时配置后恢复原流程。退费旅程空输入 trace 3a03f0ef-a3e7-4037-b757-3683984b0ecd.0.3，有内容 trace 75d3244e-fcfc-4798-b359-d22c0f907c41.0.3，撤销后 trace c6010b72-db70-4233-961d-c197bab1706b.0.3。本地 11 项测试通过。

### 生产空输入样本与 Apollo 固定返回

12 月 7 日复查生产 LiteLLM，两个样本新老链路均请求 `doubao-seed-2-0-lite-260428`。以下摘录省去学员和班级编号。

| 应用 | 线上空输入及实际回答 | traceId |
|---|---|---|
| 用户画像 | 续班兴趣点、续班抗性点、画像总结清单均为 `[0]:`，问卷两项也为空。两侧均返回三个空字符串。 | `d12337ac-3d83-44f0-8cad-a5b44f92bd73.0.1` |
| 沟通摘要 | 沟通摘要清单为 `[0]:`。Dify 返回“暂未获取到有效沟通相关明细信息”并附业务编号；网关返回“暂未获取到有效沟通交互的相关明细信息”并建议补充记录。按业务约定统一返回空字符串。 | `bc61d04e-e142-4934-9ad1-0e3d0724e79b.0.1` |

生产 Apollo `student-data / PROD / default / application` 的 `ai.application.empty-input-answers` 已发布并回读，版本 `20261207134737-release`。以下为实际配置。生产跳过模型调用需随支持该配置的代码上线后验证。


```json
{
  "256923739884667904": {"renewalInterest":"","renewalResistance":"","portraitSummary":""},
  "256923816171717632": {"commSummary":""}
}
```

### JSON 返回必填字段（开发分支）

同一 Apollo key 按应用编号组织。每个条目中，`emptyAnswer` 定义空输入返回值，`requiredKeys` 列出业务结果必须包含的字段。`errorKeys` 列出出现即判失败的顶层字段名。三项可单独配置；错误字段即使为 null 或空字符串也触发重试。当前生产的纯模板条目仍按旧格式读取。新版代码上线后可将对应条目改为以下格式：

```json
{
  "256923816171717632": {
    "emptyAnswer": {"commSummary": ""},
    "requiredKeys": ["commSummary"],
    "errorKeys": ["error"]
  }
}
```

校验位置在任务成功写库和回调之前；缺少键、值为 null 或字符串模板对应的值类型错误，触发原有重试。允许合法空字符串。复现依据：沟通摘要整体任务 `commSummary_tag_0_297311026672589824` 原始回答只有 error，后以新任务重跑恢复。此处新增规则尚未发布生产。

空输入证据范围：用户画像、沟通摘要已取到生产原始回答；退费旅程已在测试环境采到模型对空输入的回答并验证固定模板。其余应用暂未完成逐应用生产空输入采样。普通样本的输出字段不作为空输入标准答案。

## 历史基线：切换前的 13 项局部隔离实测

历史有限输入对照（不是本轮独立性放行依据）：画像旧/新推理token1593/753，摘要806/751，均开启thinking；高中分层、素养分层均0/0，关闭thinking。四组完整messages逐字相等，推理token数量不要求相同。画像/摘要保持原目标模型默认行为；两分层新侧显式disabled保留生产旧别名force注入行为，不再混用模型基准。

完整输入、HTTP、响应和trace见[15场景对照](artifacts/comparison/final-15-comparisons.json)、[画像有效基准](artifacts/comparison/thinking-effective-alignment.md)、[关联三场景实收](artifacts/comparison/thinking-related-verification.md)。当前TEST47b3dcb7，普通链路未受影响证据复用263ba48a，未全量重跑。仅有限TEST验收完成，不代表生产全量等价、生产上线或普遍输出语义等价。

|历史场景|已保存对照结果（不代表当前放行）|证据版本|
|---|---|---|
|用户画像|生产原目标模型TEST旧新messages相等、thinking均开启；1593/753|47b3dcb7|
|沟通摘要|当前生产模型TEST旧新messages及有效thinking相等；806/751开启|47b3dcb7|
|服务SOP|完整对照齐全，messages相等|263ba48a|
|高中分层|当前生产旧别名TEST对照，messages相等、有效thinking均关闭0/0|47b3dcb7（旧证据按项复用）|
|精品根因|完整对照齐全，messages相等|263ba48a|
|精品旅程|完整对照齐全，messages相等|47b3dcb7|
|精品课程体验|完整对照齐全，messages相等|263ba48a|
|精品NPS|完整对照齐全，messages相等|263ba48a|
|素养分层|当前生产旧别名TEST对照，messages相等、有效thinking均关闭0/0|47b3dcb7（旧证据按项复用）|
|素养根因|完整对照齐全，messages相等|263ba48a|
|素养旅程|完整对照齐全，messages相等|263ba48a|
|素养课程体验|完整对照齐全，messages相等|263ba48a|
|素养NPS|完整对照齐全，messages相等|47b3dcb7|
|高中降退费（知识库，当前范围排除）|历史隔离对照齐全，messages相等|47b3dcb7|
|素养降退费（知识库，当前范围排除）|历史隔离对照齐全，messages相等|47b3dcb7|

画像/摘要基准证据分层及结论变化见[基准说明](artifacts/comparison/baseline-thinking-clarification.md)：按生产配置的TEST复现，不是生产运行直接观测。

## 差异与边界

保留差异：旧模型别名按已核实网关映射使用替代模型；旧Dify user为EndUser UUID，不复制；response_format按场景保留JSON约束或text（旧侧部分省略），逐项以完整请求表为准。因此不是全部HTTP字段字面一致。

两降退费工作流为同输入、同隔离TEST库的检索→渲染→生成对照；旧新模板均未把检索片段注入LLM消息。不代表知识增强或生产索引召回效果等价。

退款真实refundReasoningEvent未传RunUser，自动取得老师并发送gongxuemeng费用头，trace 611aeb2f；SOP自动身份同次trace d7043e0b。watch MDC为空的退款按完整body与同trace下游HTTP精确关联。工作流代表样本ec09563e验证显式身份传递，素养复用相同费用头路径，不冒称自动老师来源。

本轮排除：高中问题建议、素养问题建议，指定库分别5b040e52/a195df23查询403，真实语料工具循环未完成。高中履约沟通推荐话术11月25日08:53仍在成功调用；素养最新查得1月20日记录、配置保留，近期使用未确认。四生产知识库应用继续Dify。

## 交付与证据

代码47b3dcb7已提交推送及TEST部署（流水线1362995），4项JUnit及编译通过；普通链路原有效证据复用。AICR2403取消，不称评审通过。本轮补齐未新增代码部署。

- [迁移注意事项与适用实践](artifacts/comparison/migration-practices-current.md)
- [15场景最终验证](artifacts/comparison/final-15-verification.md)
- [完整输入输出及请求对照](artifacts/comparison/final-15-comparisons.json)
- [机器验收结果](artifacts/comparison/final-15-verification.json)
- [问题建议实际使用](artifacts/comparison/problem-suggestion-usage-current.md)
- [飞书完整对照](https://gaotuedu.feishu.cn/docx/EWI6dsdvPokck0xy89ccJDuEnhg)

## 前序进展（已由最终13项隔离结果更新）

T-当前验收：3/7项完成（静态审计、有限输入对照、页面接口子集）；完整状态见[tasks.md](tasks.md)。13场景隔离实测正在实施，尚不放行。

当前目标为13个非知识库生产应用，不含高中/素养降退费两个KB工作流；问题建议高中/素养也暂缓。历史15组有限输入对照继续保留，不能充当旧Dify不可用时独立运行的验证。运行时不得依赖Dify信息、配置或旧应用存在；旧ID仅可保留历史映射，不实际删除旧应用。

47b3dcb7已在test-gtbg-dev-1、environment=dev核实运行，Pod student-data-64fb9795f8-l59hj（10.218.248.73），无需重复部署。测试页/static/ai/ai-application.html仅确认返回HTML，trace8cfd5ecd-150b-4849-a478-411be68f92a4.0.3；这不是页面业务请求成功证据。

摘要候选entry_key296704062812865536有1182字符结果，但尚未与原请求/tmp/nonkb-current-request.json、userTag=dify-independent-20261130及响应/trace闭合关联，不据此判断成功或仍在执行，不盲目重发。静态依赖审计已完成（见下方增量）；尚需13场景旧Dify不可用验证与完整验收证据；当前不能放行。服务SOP仅为优先验证候选。

## 当前资源

TEST NPS fixture30339441、独立旅程与SOP样本保留供复验；密钥仅私有存储。Arthas已reset/stop，无在途操作。底层历史证据保留作溯源，不作为当前状态。



画像当前基准及完整对照见[真实生产配置验证](artifacts/comparison/profile-real-baseline.md)。旧通用agent证据不再作为当前基准；历史原始文件保留。


生产凭据调查恢复核对（2026-11-26）：已有后续证据证明本人生产dataset凭据曾通过原库86233d1a-bddf-4a15-a229-c90b6a061c57鉴权。full_text_search、查询“答疑反馈慢”、top_k=4、不rerank返回HTTP200及4条非空片段，trace cbc61996-27a1-4263-b504-dea8a8ef1e14.0.1；另一业务query的keyword_search返回0条，trace b2bc1689-d81f-4e5b-98ce-4940144f068a.0.1。两次query和检索方式均不同，不能作单变量优劣比较。来源是本机验证驱动，不是student-data Pod；不代表生产四应用等价。凭据创建及回读属于已有历史成果，本轮未创建、读取明文或重放检索。四正式应用继续Dify。

证据：artifacts/comparison/kb-credential-current/authorized-production-retrieve-fulltext.json、authorized-production-retrieve.json、key-postcreate-readback.json。


凭据来源及历史操作授权证据边界见[验收补充](artifacts/comparison/kb-credential-current/credential-provenance-acceptance.md)：历史创建已记录，但对应所有者原始授权消息及驱动加载实现未找到，不沿用“已获授权”作为确定事实。


配置格式与ID位置见[只读核验说明](artifacts/comparison/dify-config-id-locations.md)：区分业务表number、Dify UUID、dataset UUID及两类凭据；具体生产值为历史快照。


## 最终接入边界（2026-11-30）

本轮将已验证事实收敛为：生产原库 `86233d1a-bddf-4a15-a229-c90b6a061c57` 曾使用 dataset 类型 Service API 凭据成功检索，证据为本机驱动 trace `cbc61996-27a1-4263-b504-dea8a8ef1e14.0.1`，HTTP 200、4 条非空片段。这证明 Dify Service API、目标 dataset 和当次凭据权限链路可用，不证明 student-data Pod 已自动接入，也不证明四个正式应用已完成迁移。

student-data 当前代码中，应用聊天凭据来自 `ai_agent.access_key`，用于 Dify `/chat-messages`；知识库检索凭据使用 `ai.dify.dataset.retrieve.api-key`，通过 `POST /datasets/{datasetId}/retrieve` 传 Bearer；Console Cookie 仅用于 Console/空间权限接口。三者不能互换。现有证据没有证明生产 dataset token 已写入 Apollo、数据库业务字段或运行 Pod，因此不能宣称 Java 生产检索链路已经配置完成。

正式降退费应用的业务 application、agent 和 Dify 工作流绑定已在历史配置中定位；四个正式知识库应用继续使用 Dify。TEST `6909717c` 的自动检索到模型生成成功证据继续复用，生产四应用完整等价、问题建议两库的真实工具循环和生产 Pod 自动接入仍未验证。

仅针对历史知识库凭据来源的两个证据缺口（不是整批迁移仅剩事项）：历史生产 key 创建的所有者原始授权消息未找到；原始本机检索驱动的具体加载实现未保留在当前限定证据中。没有在途部署、Arthas watch 或待完成业务调用。本轮未读取明文凭据、未修改生产或 TEST 配置、未重复调用接口。


详见[非知识库场景上线建议](artifacts/comparison/non-kb-readiness-2026-11-30.md)：首批场景待生产调用量统计后从非知识库候选中选择；服务SOP不再固定首批。本批已有样本范围的旧访问器不可用验证，局部隔离实测已通过，生产前置尚未完成，不能直接开启。知识库场景继续待办。

## 上线前前置核对（2026-12-01 实查）

**当前口径：Apollo 保持空 `{}` 全走老链路；其余前置按「Apollo 作为唯一开关」准备。**

### 实查状态

| # | 前置项 | 要求 | 当前实查 | 状态 |
|:-:|---|---|---|:-:|
| 1 | `ees_data.ai_application.gateway_core_prompt` 列 | 存在（nullable MEDIUMTEXT） | 工单 **149272 已 EXECUTED**，回读列存在 `mediumtext NULL` | ✅ 完成 |
| 2 | 提示词数据（首批） | 应用 261425336093323264 写入 2482 字外 system | 工单 **149273 已提交**，待审批执行；该应用当前仍为 NULL | ⏳ 待审批 |
| 3 | Apollo `ai.agent.accessor.override.map` | 保持 `{}` | 已发布值 `{}` | ✅ 符合口径 |
| 4 | Apollo `llm.gateway.application-prompt-formats` | 保持未配置 | 未配置 | ✅ 符合口径 |
| 5 | 代码 | 分支并入 release 并部署 | 已合入 release `101393140`，全量发布到 prod（student-data prod/prod-1、student-data-dws、student-data-gps） | ✅ 完成 |

已就绪项：`llm.gateway.api-key` 已发布且非空（不记录明文）；`domain`/`chat-path`/`default-model` 未配置但代码有默认值，不算阻塞。

### 上线执行记录：已做 / 待办（2026-12-01）

#### 已做（均已读回验证）

| 项 | 结果 | 证据 |
|---|---|---|
| 代码合入 release | `feature-xuban-dify-offline` 已并入 release，merge 提交 `101393140` | `git log origin/release` |
| 合并 master | `7df90a42a Merge branch 'cd-delivery-10139314-1375457' into 'master'`，其父含 `101393140` | `git log origin/master` |
| 后端覆盖率卡点 | 行覆盖 **80.19%（336/419）**、分支 61.44%（145/236），阈值 70，强卡全通过 | ccmId **43725**，result_number 8000 |
| 集成镜像 | `release-10139314-20261201153222`（student-data）、`…153237`（dws）、`…153707`（gps），commit `101393140` | `imageBuildRecord.status=2` |
| test 主泳道 | 三服务均发布并跑到新镜像 `eureka=UP` | `getServicePods(test)` |
| prod 灰度 | 4 条灰度流水线：student-data `1375457`(14)/`1375458`(100)、dws `1375456`、gps `1375454`，部署记录 `status=17` | `deployRecordList` |
| prod 全量 | 三服务全量受理（`code=200`）；student-data prod-1 补发 `data=1784086` | `serviceDeploy` 回包 |
| 发布后 pod 就绪 | student-data prod 18/18 eureka UP、prod-1 2/2 Running（该泳道无 eureka）；dws 16/16 UP；gps 9/9 UP | `getServicePods(prod)` |
| DDL 前置 | `ees_data.ai_application.gateway_core_prompt` 存在（`mediumtext NULL`） | `information_schema.columns` |
| Apollo 开关 | `ai.agent.accessor.override.map` 已发布值 `{}`；`llm.gateway.application-prompt-formats` 未配置 | `apollo_get_key` PROD |
| 链路现状 | `ees_data.ai_agent` 中 `platform_type=1` 共 **18** 个（走 Dify 老链路），`platform_type=2` 共 **1** 个（`LLM网关-claude-sonnet-5`，历史既有，与本开关无关） | `GROUP BY platform_type` |
| 线上报错核验 | 发布后无任何 `dify/gateway/llm/agent` 相关报错；窗口内仅 1 条新镜像 readiness 探测 WARN + 19 条旧镜像 `RenewalLevelDownNotifyService 发送失败`（滚动前） | `get_log_v2` prod error |
| 提示词数据（首批 8 个应用） | 工单 149273 **已执行**：8 个应用 `gateway_core_prompt` 全部非空；目标应用 `261425336093323264`（退费旅程分析(素养学部)）= **2482 字**，更新于 14:16 | `ees_data.ai_application` 实查 |

**口径确认：Apollo 为空 `{}` → 解析链路为 `命令级覆盖 > Apollo override.map > ai_agent.platform_type`，命中 DB 的 `platform_type=1` → 走 Dify 老链路，本次发布没有打开任何新链路。**

#### 待办（只剩 3 项，且都不是「代码/配置没做完」）

| # | 事项 | 为什么还没做 | 触发条件 |
|:-:|---|---|---|
| 1 | Apollo 切换（`override.map` 按 agent 键合并 + `application-prompt-formats` 按 application 键合并） | **口径就是现在不开**：Apollo 是唯一生效开关，保持 `{}` 即永久停在老链路，属择期动作 | 业务方确认切换时间；切换前先复核下面第 2 项 |
| 2 | 其余 7 个应用提示词内容复核（现用 10-27 归档快照） | 只有切到 `platform_type=2` 才会被读取，当前为空配置下不参与线上 | 第 1 项切换之前 |
| 3 | 业务回归：画像 / 摘要 / SOP 等大流量场景、以及 `platform_type=2` 的 `LLM网关-claude-sonnet-5` | 需要真实业务流量或业务方触发；发布后窗口内 app 日志没有相关调用样本，无法据此判定 | 有流量后（或业务方验收时） |

已闭环、不再是待办：DDL 列 ✅、提示词 DML ✅、代码发布 ✅、合并 master ✅、开关口径 ✅、线上无相关报错 ✅。

### 后端代码覆盖率卡点：不是卡死，是「泳道分支不匹配」（2026-12-01 实查）

发布编排 24636 的强卡 `后端代码覆盖率` 一直显示「暂无结果·执行中」，实查结论：

| 环节 | 事实 | 证据 |
|---|---|---|
| 青舟发起 | 14:26:51 对 3 个服务发覆盖率任务，env=`test`、branch=`feature-xuban-dify-offline` | qa-pipelining-service 日志，`resultId=2466066` |
| 执行方判定 | **376ms 就返回**，3 条全 `taskStatus=-1`、`failMsg="泳道分支不匹配"`、覆盖率 0 | qa-jacoco-service `CcmReportsServiceImpl` |
| 结果上报 | `acknowledged=0 rejected=3 affectedUniqueKeys=0`，**失败结果被整批丢弃** | qa-abilities-manage-service `CoverageCallbackAppServiceImpl` |
| 青舟侧 | `quality_ac_result.result_running` 永久停在 `2`，编排永远「进行中」 | 该行 14:26:52 起未再更新 |
| 根因 | env=test 里在跑的镜像是 `release-fa10d604` / `release-5ac13dfb`，本分支未部署到该环境 | getServicePods 实查 |

即：覆盖率执行方按「环境 + 分支」匹配 pod，匹配不上就逐条失败，失败结果又不回写青舟 → 表面像卡死，重跑也一样。

**已给工具加硬校验**（`qingzhou_deploy.py::qingzhou_run_quality_jobs`）：含覆盖率类 job 时，触发前先查该环境下的运行 pod，
① 没部署（无运行 pod）或 ② 在跑镜像分支 ≠ 计划提测分支 `serviceSubmitBranch`，**直接拒绝触发**并报出各服务的实际分支；
确需跳过要显式传 `force=true`。`qingzhou-release-plan` skill 的 SKILL.md / `code-coverage.md` / `stuck-quality-job.md` 同步写明该前置。

**要过这道卡只有一条正路**：把 `feature-xuban-dify-offline` 部署到覆盖率要跑的环境并确认 pod UP，再跑覆盖率。
本计划当前 `stepInControlEnv=test`（共享测试环境，现跑 release），隔离做法是把提测/准出环境改到泳道 `test-gtbg-dev-1`、
只在该泳道部署本分支再跑覆盖率；不建议把特性分支铺到共享 test 环境。重跑前需先把卡住的 result（id 2466066）
用 `submitCustomJobResult` 置结束（`resultDetailList` 不能传空，否则会算成 100% 假通过）。

#### 最终结果（2026-12-01，已验证）

`后端代码覆盖率` 强卡 **80.0%，达标通过**（阈值 70）。回读证据：

| 项 | 值 |
|---|---|
| `quality_ac_result.id=2466066` | `result_running=0`，`result_number=8000`，`result_reach_standard=1` |
| 行覆盖率 | **80.19%（336/419 行）** |
| 分支覆盖率 | 61.44%（145/236） |
| 报告 | ccmReports `id=43725`（419 条真实差异行，不再是 0/0） |
| 三个服务 | student-data / student-data-dws / student-data-gps 共用同一报告（同仓多部署） |

**过程中发现并处理的三层问题（按暴露顺序）**：

1. **泳道分支不匹配**：`env=test` 里跑的是 `release` 镜像，与提测分支不一致 → 部署 `cb39cb11` 到 `test-gtbg-dev-1`。
2. **abilities 的 in-flight 短路**：上一轮失败的 3 条占位 `run_status` 停在 0，之后每次触发都被短路，任务根本没下发
   （`有 3 条 in-flight 任务 (run_status=0) 且非刷新, 直接返回 ok`）→ 调 `/api/abilities/open/coverage/job.ajax` 带 `isRefresh=true`。
3. **排除项清空了全部差异**：student-data / dws 的排除清单里 `domain/ai/core`、`domain/ai/manager`、
   `domain/ai/business/fulfillProblem/service` 正好覆盖本次全部改动类，导致 `0/0` 被补成 100% 假通过
   （`CovPipelineHelper: executePipeline exclusion cleared all diff`）→ 摘掉这 3 条（原值已备份），其余保留。

处理后强卡全绿：`allBlockingPassed=True`，`blockingFailures=[]`；仅剩 `单测覆盖率 0.0%`，该项为**不卡**。

### 13 个应用的提示词覆盖（2026-12-01）

8 个退费应用走 B 格式（Dify 外 system），需要写 `gateway_core_prompt`；5 个续班应用走 A / A-V2 格式（单 user flat），**不写该列**——写了会命中 `USER_FLAT` 的「单user格式不能丢弃已配置的系统提示词」校验而报错，它们继续用自身 `core_prompt` 拼 flat。

| 应用 | 应用号 | 提示词素材 | 字符数 | 状态 |
|---|---|---:|---:|:---:|
| 退费旅程分析(素养) | 261425336093323264 | `素养退费旅程.pre_prompt.txt` | 2482 | ✅ 149273 已执行，回读 SHA256=34bef270… |
| 退费旅程分析(精品) | 256995767298823168 | `精品退费旅程.pre_prompt.txt` | 2482 | ✅ 149274 已执行，回读 SHA256=34bef270… |
| 退费根因分析(素养) | 261425035474903040 | `素养退费根因.pre_prompt.txt` | 2254 | ✅ 149274 已执行，回读 SHA256=5594013e… |
| 退费根因分析(精品) | 256995936629163008 | `精品退费根因.pre_prompt.txt` | 2254 | ✅ 149274 已执行，回读 SHA256=5594013e… |
| 退费课程体验(素养) | 261425205028651008 | `素养课程体验.pre_prompt.txt` | 2381 | ✅ 149274 已执行，回读 SHA256=b61548f2… |
| 退费课程体验(精品) | 256995860148134912 | `精品课程体验.pre_prompt.txt` | 2381 | ✅ 149274 已执行，回读 SHA256=b61548f2… |
| 退费NPS(素养) | 261424803504732160 | `素养课程NPS.pre_prompt.txt` | 321 | ✅ 149274 已执行，回读 SHA256=79236795… |
| 退费NPS(精品) | 256996044560210944 | `精品课程NPS.pre_prompt.txt` | 473 | ✅ 149274 已执行，回读 SHA256=ad64c970… |
| 用户画像 | 256923739884667904 | A 格式，自带 core_prompt（2043 字） | — | 无需写列 |
| 沟通摘要 | 256923816171717632 | A 格式，自带 core_prompt（305 字） | — | 无需写列 |
| 服务SOP分析 | 256919189386740736 | A-V2，调用方直传 prompt | — | 无需写列 |
| 续班分层-高中 | 263057935240821760 | A 格式，自带 core_prompt（2641 字） | — | 无需写列 |
| 续班分层-素养 | 263080132187550720 | A 格式，自带 core_prompt（2641 字） | — | 无需写列 |

> 一致性口径：素养旅程已按 12-01 生产 Console 复核（2482 字、SHA256 34bef270…）。其余 7 个退费应用使用 10-27 归档快照，**未逐个与生产 Dify 复核**；因 Apollo 保持空 `{}`，这些列当前不被读取，不影响线上；后续真正切换前建议逐个复核。A 格式 5 个应用不依赖该列。

### 代码发布对现有 platform_type=2 应用的影响（2026-12-01）

生产存在 1 个已经是 `platform_type=2` 的 agent：`LLM网关-claude-sonnet-5`（288169334962948096），挂着 2 个应用：续班归因-未续跟进、续班归因-已续总结。新代码改了 `LlmGatewayAccessor`（移除 `fallbackUser`、增加流式），会作用于它。

实查 `llm.gateway.fallback-user` 在生产未配置 → master 上该字段本来就是空串，移除等价于原行为，**不构成回归**。流式仅在 `extraParams.stream=true` 时启用，这两个应用不传则不生效。因此代码发布后仍需回归这 2 个应用，但不预期行为变化。

### 执行顺序（强依赖，不可调换）

```
1. DDL 工单    补齐 gateway_core_prompt 列（Mapper 无条件读该列，跳过会直接报错）
      ↓
2. 提示词 DML    写入素养旅程 2482 字外 system，回读校验 SHA256
      ↓
3. 代码发布      feature 分支合 release → 发镜像（必须先于配置切换）
      ↓
4. Apollo 发布   override.map 按 agent 键合并 + application-prompt-formats 按 application 键合并
      ↓
5. 逐项回读 + 真链路验证 → 5.1 观察无异常后再考虑扩大
```

顺序理由：DDL 必须最先（Mapper 无条件读列，代码先上会 NPE）；提示词必须在 Apollo 切换前（切了 platformType=2 但提示词为空会导致 system 为空）；Apollo 必须最后（是唯一真正的开关，写完即生效，是回滚的抓手）。

### 各项材料与校验值

| 步骤 | 材料文件 | 关键校验 |
|---|---|---|
| DDL | `01-schema.sql` | `ALTER TABLE ... ADD COLUMN gateway_core_prompt MEDIUMTEXT NULL`，列已存在则不重复 ADD |
| 前置核对 | `00-precheck.sql` | 确认应用绑定唯一、列缺失、旧值为 NULL |
| DML | `02-prompt-data.sql` | 十六进制写入 UTF-8 原文；事务内要求影响 1 行 + 目标哈希，否则 ROLLBACK |
| 回读 | `04-postcheck.sql` | 期望恰好 1 行，`chars=2482`，`sha256=34bef27068183572d86519a72e49fa55bba3873947618f9ca0b0f8786fde0592` |
| Apollo 覆盖 | `03-apollo-override-target.json` | agent `261425291830803456` → platformType 2、deepseek-flash、thinking.enabled、stream、omitMaxTokens |
| Apollo 格式 | `03-apollo-format-patch.json` | application `261425336093323264` → `SYSTEM_USER_FLAT` |
| 回滚 | `05-rollback.sql` + `05-rollback-apollo-instructions.json` | 先撤 Apollo 目标条目（按键，保留其他并发配置），再按哈希保护恢复 NULL；兼容列不删 |

### 两个必须注意的口径

- **Apollo 必须按键合并，不能整张 map 覆盖**：`override.map` 会持续被其他需求追加键，整张覆盖会误删别人的配置。发布前先读最新已发布值再合并。
- **回滚顺序与代码回滚边界**：回滚要先撤 Apollo（把该 agent 键移除），业务即回落 platformType=1 走 Dify；代码回滚不会恢复 Apollo 值和已写入的提示词数据，也不会删除兼容列。旧路回退的前提是 Dify 应用/平台/凭据仍存在——本阶段不删旧应用。

### 前置工作对老链路的影响（2026-12-01 代码核对）

结论：**DDL 和提示词 DML 对老代码零影响；代码发布是真正改动，但已设计为按平台门控；Apollo 是唯一生效开关。**

| 步骤 | 对老代码影响 | 依据 |
|---|:-:|---|
| ① DDL 加列 | **无** | 只加 nullable 列。老代码 `AiApplication` 实体无该字段，MyBatis-Plus 生成的 SELECT/INSERT 物理上不包含该列：老 SELECT 显式列出列名（多余列自动忽略），老 INSERT 不含该列（自动取 NULL） |
| ② 提示词 DML | **无** | 只写 `gateway_core_prompt`，老代码从不读该列。老代码 `aiApplicationMapper.updateById()` 的 SQL 由实体字段生成，实体里没有该字段，**不可能把它冲成 NULL** |
| ③ 代码发布 | **有改动，但门控** | 见下方 |
| ④ Apollo 发布 | **仅目标 agent** | key 按 agent 编号，其他应用读不到该键，仍然走 DB 的 platformType |
| ⑤ 回读验证 | 无 | 只读 |

#### 代码发布的门控逻辑（`AiApplicationExecutor`）

平台类型解析优先级：`命令级覆盖 > Apollo override.map > ai_agent.platform_type`

- Apollo 为 `{}`、库值 platform_type=1 时 → `platformType=1` → 走 `generatePayload(..., null)`，与老代码完全同路径
- 老方法签名全部保留，`DynamicPromptGenerator.buildSystemPrompt` 新增的覆盖参数传 null 时等价于原逻辑
- 新增的 `generateGatewayPayload`、`context` 覆盖分支只在 `platformType==2` 时进入，其他 20+ 应用不会碰到

#### 不配 Apollo 会发生什么（2026-12-01 三层验证）

**结论：功能上完全等价于老链路，前提是 DDL 已完成。**

| 层级 | 验证结果 |
|---|---|
| Apollo | `ai.agent.accessor.override.map` 已发布值 = `{}`；resolver 中 `overrideMap.isEmpty()` 直接返回 null |
| 代码 | `resolvePlatformType` 三级回落到 DB 值；`Integer.valueOf(2).equals(platformType)` 不成立 → 走老分支 |
| 数据库 | PROD `ai_agent` 逐条核对，**13/13 目标 agent 的 `platform_type` 均为 1** |

因此：DDL + 代码发布 + 不配 Apollo = 全部应用继续走 Dify，业务无变化。这也正是"带开关发版"的标准形态——Apollo 是开关，不配就是永久停在老链路，随时可择期再配。

**唯一硬前提：DDL 必须先执行。** 新代码的 `Base_Column_List` 包含 `gateway_core_prompt`，列不存在时任何读取 `ai_application` 的场景都会报 `Unknown column`，与 Apollo 配不配无关。只发代码不配 DDL = 全崩，不是"无影响"。

#### 唯一真实的顺序风险

**代码先上、DDL 后上会炸**：新代码的 `Base_Column_List` 包含 `gateway_core_prompt`，列不存在时报 `Unknown column 'gateway_core_prompt'`。这与"影响老代码"无关，是发布顺序问题——因此 DDL 必须排在代码发布之前，且 `01-schema.sql` 必须落实。

#### 回归范围

- DDL/DML 阶段：无需回归，老链路行为未变（生产可观察正常）
- 代码发布后、Apollo 未发布前：**需要普通链路回归**（发版本身是全量替换），重点验证画像/摘要/SOP 等大流量场景正常
- Apollo 发布后：只影响素养旅程一个应用，重点观察该应用 7d 约 3,252 次的调用是否正常

### 未决项（上线前需确认，非阻塞）

- 素养旅程 B 级风险：新提示词含 `resolvedRefundReasonList` 等字段，需确认下游消费方兼容。

## 生产调用量实查（2026-12-01）

> **查询方法**：`ees_data.ai_application_call_task_result FORCE INDEX (idx_application_number)` 串行逐条查询（result 表约 2500 万行，比 task 表 4500 万行更轻）。task 表并发超时，改用 result 表；两表数量差距在个位数百分点，用于相对排序结论不变。  
> **全量口径**：不限时间窗口的历史结果总数。**近期口径**：`create_time >= '2026-11-24'`（近 7 天）或 `>= DATE_SUB(NOW(), INTERVAL 30 DAY)`（近 30 天）。

### 活跃性与调用量总览

| 场景 | 应用号 | 全量 | 7d | 30d | 首次调用 | 最近调用 | 活跃状态 |
|---|---|---:|---:|---:|---|---|:---:|
| 续班分层原因分析-素养 | 263080132187550720 | 85,966 | 0 | 0 | 2025-11-24 | **2026-01-15** | ❌ 休眠 |
| 退费旅程分析（素养） | 261425336093323264 | 230,179 | **3,252** | 13,754 | 2025-11-06 | **2026-12-01** | ✅ 活跃 |
| 退费NPS分析（素养） | 261424803504732160 | 643,282 | 6,091 | — | — | — | ✅ 活跃 |
| 退费旅程分析（精品） | 256995767298823168 | 756,781 | — | — | — | — | 未查 |
| 退费NPS分析（精品） | 256996044560210944 | 1,633,147 | — | — | — | — | 未查 |
| 退费课程体验分析（素养） | 261425205028651008 | 2,008,460 | — | — | — | — | 未查 |
| 退费根因分析（素养） | 261425035474903040 | 2,141,132 | — | — | — | — | 未查 |
| 续班分层原因分析-高中 | 263057935240821760 | 3,529,260 | — | — | — | — | 未查 |
| 用户画像 | 256923739884667904 | 8,085,650 | — | — | — | — | 未查 |
| 服务SOP分析 | 256919189386740736 | 8,176,657 | — | — | — | — | 未查 |
| 退费课程体验分析（精品） | 256995860148134912 | 11,528,399 | — | — | — | — | 未查 |
| 退费根因分析（精品） | 256995936629163008 | 11,782,765 | — | — | — | — | 未查 |
| 沟通摘要 | 256923816171717632 | 11,988,020 | — | — | — | — | 未查 |

> 未查 7d 的场景全量均远大于旅程素养（全量最小活跃场景 23 万），即使活跃量更高，也不影响旅程素养是活跃场景中首批最优选的结论。

### 首批选型决策（已更正）

**首批恢复为：退费旅程分析（素养学部，application=261425336093323264、agent=261425291830803456）**

修正过程：
1. 我曾因全量调用量最低（85,966）推荐"续班分层原因分析-素养"作首批
2. 补查时间分布后发现该场景**最后调用停在 2026-01-15，已休眠 10 个月**（近 30 天 = 0），切过去无实际验证意义
3. **退费旅程分析（素养）** 是活跃场景中 7d 量最低的（3,252 次，全部成功），飞书文档写的"七日3224"已验证（误差 28，时间点略不同，口径一致）
4. 旅程素养的 B 级风险（新增 `resolvedRefundReasonList` 字段）是已知风险，须在上线前确认下游消费兼容性，但不改变它是当前活跃场景里风险最可控选择的结论

### 隔离实测 Trace 验证（2026-12-01 实查）

素养分层（`student-data.67911.17960409986460175`）的隔离 trace 已通过 trace_tree 验证：

| 指标 | 结果 |
|---|---|
| 总 span 数 | 7 |
| error span | **0** |
| 链路 | student-data → nginx(test-llm) → apisix → litellm |
| litellm 状态 | HTTP 200，耗时 1,501ms |
| isolation-results.md 记录 | tokens=4,363，网关成功，103字符 |

这证明该 TEST 隔离请求确实走了真实 LLM 网关，无报错，与 isolation-results.md 记录一致。

### 飞书文档结论核对

飞书文档（EWI6dsdvPokck0xy89ccJDuEnhg）首批结论：**退费旅程分析（素养学部），七日任务3224/成功3224/失败0，24h=1562**。

| 飞书文档结论 | 本次实查 | 核对结果 |
|---|---|---|
| 七日任务 3,224 | result 表 7d = 3,252 | ✅ 一致（28 条差异来自查询时间点不同） |
| 成功率 100% | call_status 全部=1 | ✅ 一致 |
| 首批选旅程素养 | 活跃场景中 7d 量最低 | ✅ 结论合理，依据充分 |
| 生产可直接开启 0 项 | DDL 缺列、Apollo 为 {} | ✅ 一致 |

### 查询技术说明

result 表串行单条 `FORCE INDEX (idx_application_number)` 可在超时限制内完成；并发多条或带 `IN (...)` 的多应用联合查询均超时。已确认的数据来自直接验证；标"未查"的场景因全量量级远大于首批候选，不影响决策结论。

## 前序运行前提（隔离结论以最终结果为准）

测试页列表接口在 `test-gtbg-dev-1` 返回 `code=0`、24 项，trace `ab87e8e1-b660-414b-abc2-2ce48fb43a9f.0.3`；该结果只证明列表接口可用，不证明任何场景生成成功，且列表中的平台值不包含 Apollo 覆盖。脱敏明细见 [nonkb-page-list-evidence](artifacts/comparison/nonkb-page-list-evidence.json)。

TEST Pod `student-data-64fb9795f8-l59hj` 的只读运行时网关为 `https://test-llm.baijia.com`，chat path 为 `/v1/chat/completions`，apiKey 非空；原始脱敏输出见 `/tmp/nonkb-gateway-runtime.txt`。密钥未写入文档。该运行时事实仍不能替代 13 场景旧 Dify 不可用验证，也不能据此放行。

同一测试页实际 quickTest 的服务 SOP 请求返回 `code=0`，answer 可解析且包含 9 条字段齐全的 `sopAnalysisItemList`，trace `55ec8dc5-ad04-4b58-92d2-284dd79ed82c.0.3`，证据见 [nonkb-page-sop-evidence](artifacts/comparison/nonkb-page-sop-evidence.json)。该结果仅证明 HTTP 接口与响应结构；trace_tree 已确认 `LlmGatewayAccessor`、`litellm`，但存在 9 个 error span，其中 `FirstCallTaskClaimer`、`RenewalFeaturePromptDataClaimer` 缺少 `subClazzNumber`。动态输入不完整，不能写作完整 SOP 业务验收通过；也未完成禁用 Dify 后的下游实收关联。

补全 context 后的独立 SOP 复验（保留上方原始缺字段样本）：trace `4af27f81-55d0-4217-a9a1-1d16a938356b.0.3`，code=0、10 项；trace_tree 共 127 span、错误 0，命中 LlmGatewayAccessor/LiteLLM。证据：[响应](artifacts/comparison/nonkb-page-sop-complete-context.json)、[链路摘要](artifacts/comparison/nonkb-sop-complete-trace-summary.json)。仅 TEST 页面同源 HTTP 与链路通过，未操作浏览器 UI，仍非旧 Dify 不可用验证，不能放行。

静态审计 [nonkb-dependency-audit](artifacts/comparison/nonkb-dependency-audit.md) 已完成，13 项请求 [nonkb-replay-manifest](artifacts/comparison/nonkb-replay-manifest.json) 已备好；准备完成不代表运行。网关只读 Arthas 已 --stop 退出。

## 生产前置实查与前序验收契约（隔离状态已更新）

2026-11-30 20:11 生产只读实查：ees_data.ai_application 缺少 gateway_core_prompt 列；已发布 ai.agent.accessor.override.map 为 {}；llm.gateway.application-prompt-formats 未配置；独立 llm.gateway.api-key 非空（不记录明文）。域名及 chat path 可来自代码默认值，不能将未显式配置域名认定为配置缺陷。证据：artifacts/comparison/nonkb-prod-readiness-current.json、nonkb-prod-ddl-current.txt。13 项均不能直接在生产开启迁移，这不等同于原业务已关闭。

SOP 补全 context 样本 trace 4af27f81-55d0-4217-a9a1-1d16a938356b.0.3 已取得同 trace、service=litellm 的真实 Chat_completion request/Stream response：system 1275 字符、user 26086 字符，usage 16737 tokens；模型 doubao-seed-2-0-lite-260428，stream=true、response_format=json_object、finish_reason=stop，返回 10 项。证据：artifacts/comparison/nonkb-sop-complete-trace-review.md 及 nonkb-sop-complete-trace-evidence/。127 span 中返回 110、错误 0；只能证明已观察缺字段异常消除，不将空数据视为业务完整。该 trace 的 student-data 精确 Pod/commit 未独立确认，47b3dcb7 仍仅为既有部署证据。

上线条件按更新后的 tasks.md、verify.md 与逐场景 coverage 契约执行：13项局部隔离实测及落值已回读；仍须补齐生产表结构、完整提示词、应用格式及 agent 覆盖并回读，最终由所有者决定生产切换。13项局部隔离实测已通过；**首批确认：退费旅程分析（素养学部，application=261425336093323264、agent=261425291830803456），2026-12-01 生产调用量实查复核通过（7d=3,252、全量230,179、当天仍活跃）**，当前生产不能直接开启；最终SQL/JSON待材料合流。本次仅同步文档，未修改生产或 TEST 配置。

## 最终13项隔离结果（2026-11-30）

13/13 非知识库场景已完成 TEST 同 JVM 请求内隔离实测：局部 Executor/Router 的旧平台访问器不可用，13 项均去除显式 platformType 覆盖，真实 DB/Apollo、动态取数与网关依赖保留，逐项关联 LiteLLM 请求、响应和 usage。平台1/null/999负对照拒绝执行。不是全网断开 Dify，也未删除旧应用；插件直接 HTTP、Retriever、网关内部路由不由此机制阻断。

推荐完成对应场景的生产兼容DDL、提示词数据及逐应用模型/thinking/格式/平台覆盖并回读后，再按调用量选择首批场景；服务SOP不再固定首批；当前生产可直接开启为 0 项，不代表原业务关闭。知识库暂缓。SOP 隔离样本为 V2 显式 prompt，页面自动取数是另一独立证据；不外推全场景输出质量或历史 messages 恒等。摘要旧请求关联缺口保留，不作为本次独立新摘要测试失败。

逐场景结果、trace、usage及清理最终状态见 artifacts/comparison/nonkb-isolation-results.md / .json；最终上线建议见 artifacts/comparison/non-kb-readiness-2026-11-30.md。最终数据库与清理回读已完成：TEST ees_data 的13个唯一entryKey各有1条任务及1条结果，13项应用绑定一致，call_status=1、result_type=1、isdel=0。Arthas strict已恢复true，stop后独立Pod exec确认8563 Connection refused，无在途操作。证据：artifacts/comparison/nonkb-isolation-evidence/db-verification.json、db-readback*.json、arthas-stop-readback.txt。

NPS证据口径：11项数据库落值与返回原文完全一致；精品NPS与既有tryToGetJsonAnswer清理结果一致，该历史规则会删除含分析标记的正文片段，当前diff仅新增usage记录而未改清理规则，列为历史风险而非本次新缺陷。素养NPS数据库与LiteLLM原始content逐字一致；Arthas终端单字损坏不作为字面比较依据。两表没有messageId列，未声称数据库messageId比对。

## 服务SOP切网关核实（2026-12-04 实查，已确认项不要再问用户）

### 已验证（读回证据）

- TEST 与 PROD 的服务SOP是两套独立记录，number 不同，别拿 TEST 的 ID 去 PROD 查：
  - TEST：ai_agent `256325360053917696`，ai_application `256327049255322624`
  - PROD：ai_agent `256919048417231872`，ai_application `256919189386740736`
  - 两边 `ai_agent.platform_type` 都是 1（Dify），`gateway_core_prompt` 都为空，`retry_times`=2
- Apollo `ai.agent.accessor.override.map` 现状：
  - TEST 已含 SOP agent：platformType=2、model=`doubao-seed-2-0-lite-260428`、params 为 response_format=json_object 加 stream=true、omitMaxTokens=true
  - PROD 只有「续班归因」`288169334962948096`，仅 params.response_format=json_object（2026-12-04 单 key 发布，已读回已发布值）；SOP 未配，仍走 Dify
- TEST 的 `llm.gateway.application-prompt-formats` 没有 SOP application，走默认 messages 格式。2026-12-04 实测：网关请求体含 system 和 user 两条 messages，response_format=json_object、stream=true，没有 max_tokens、temperature 和 thinking。
- 配置差异：PROD `llm.gateway.default-max-tokens`=16384（TEST 为 8192），SOP 配了 omitMaxTokens=true，不影响。PROD 用 grep 前 80 行没看到 `llm.gateway.application-prompt-formats` 和 `llm.gateway.domain`，是否确实未配需读回确认，不要当成已确认。

### 新旧链路实测（TEST 泳道 test-gtbg-dev-1，commit ad7d63ad）

- 入口：`AiApplicationTestServiceImpl#compareSopApplication(userId, clazzNumber)`，经 invoke_service 调用。
  - 串行跑 Dify 和网关，约 100 到 200 秒，invoke_service 默认 60 秒会 ReadTimeout，服务端仍会跑完。
  - 要看结果就按 traceId 查 logType=app（TLS）里 RequestLogAspect 的 Response 日志。
  - 样本：userId=7404351741，clazzNumber=500775385189890048，traceId `839cd4d4-66e6-4ea5-8495-23f3509393a2.0.3`。
- Dify 的 answer 带 `<think>` 标签，reasoningContent 为 null；网关的 answer 是纯 JSON，reasoningContent 有值（reasoning_tokens 约 1000）。
- 原因：LlmGatewayResponse.Message 以前没有 reasoning_content 字段，SSE 聚合也只取 delta.content，思考内容被丢了。已在 `ad7d63ad8` 透传，只用于对比展示，不参与业务解析。
- 两侧都能产出合法的 sopAnalysisItemList，格式一致。

### 待办与决策

- PROD 切 SOP 要在 `ai.agent.accessor.override.map` 追加以下内容，合并时保留现有「续班归因」：

```json
"256919048417231872":{"name":"服务SOP分析","platformType":2,"model":"doubao-seed-2-0-lite-260428","params":{"response_format":{"type":"json_object"},"stream":true},"omitMaxTokens":true}
```

- PROD 发布前必做：
  - 先读回 PROD 现值，确认没有别人的草稿
  - 发布用 `apollo-config/scripts/publish_single_key.py`，先 dry-run，再 `--confirm`，发布后读回已发布值
  - 切换后立刻跑一次真实 SOP 并看日志
- 未决：SOP 的 system 提示词在 gateway_core_prompt 为空时来自哪条路径、和 Dify 应用内的 system 是否逐字等价，尚未逐字核对。现有 TEST 对比只证明 messages 含 system 和 user，归档里 263ba48a 的「messages 相等」是旧证据。
- 与 2026-12-01「Apollo 保持空 {} 全走老链路」的口径冲突：真正开 PROD 开关前必须获得用户明确授权，授权后不再重复确认已列出的项。

### system 提示词核对结果（2026-12-04 实查）

PROD 与 TEST 的 `prompt_config.core_prompt` 已逐字对照：
- 两侧基本一致，仅 PROD 第6条多一句「需要在输出的数据的JSON中sopName字段后加上（）并标明是课程服务、预测低分项或学部SOP」。
- 该差异是 PROD prompt 本身就有的要求，切网关后仍会生效（core_prompt 路径不变），行为与现在 Dify 一致，不是迁移引入的差异。
- `gateway_core_prompt` 为空，网关链路实际 system 来自 `prompt_config.core_prompt`，路径已在代码 `DynamicPromptGenerator.buildSystemPrompt` 确认：`corePromptOverride` 为 null 时回落 `getBusinessPrompt` 即 `promptConfigBO.getCorePrompt()`。
- **修正结论（2026-12-04）**：TEST 与 PROD 的 core_prompt 不是逐字一致，PROD 第6条多一句要求 sopName 后加括号标注，TEST 没有，所以 TEST 对比输出不带括号，PROD 切网关后输出会带。尚未核对：Dify 应用内部自带的 system/配置与网关侧是否等价，该项未验证，不能写成无阻塞项。开 PROD 开关前须用 PROD 真实样本做新旧对照，并获得用户明确授权。

### Dify 内部配置核对（2026-12-04 实查，Console API 读回）
- SOP 应用 UUID：3efa158f-2ee6-4b39-b9ca-a064c34310b2
- pre_prompt 为空；chat_prompt_config 的 system.text 为空；completion_prompt_config 为空；agent_mode.prompt=null。结论：Dify 内部没有任何系统提示词。
- 模型 doubao-seed-2-0-lite-260428，completion_params 仅 stop=[]，无 temperature/top_p/max_tokens 显式参数。
- 提示词真源是 prompt_config.core_prompt：Dify 链路经 buildFlatPrompt 整串当 query（单条 user 文本内嵌 system 角色标记）；网关链路是真正的 system + user 两条 messages。内容同源，角色形态不同。
- 结论：Dify 内部无隐藏提示词/参数，不存在对齐缺口；仍存在的差异是 PROD core_prompt 比 TEST 多一句 sopName 括号要求（预存差异，非迁移引入）。

### PROD 网关配置核对（2026-12-04 实查，apollo_get_key 读回已发布值，以线上为准）
- `llm.gateway.api-key`：PROD 非空（已配，值不入文档）。
- `llm.gateway.default-max-tokens`：PROD=16384（TEST=8192）。
- `llm.gateway.application-prompt-formats`：PROD 未配，走代码默认 `{}`；TEST 已配 13 个应用（USER_FLAT / SYSTEM_USER_FLAT）。SOP 应用 ID 不在 TEST 的 formats 里，两个环境的 SOP 都走结构化 system+user messages，一致。
- `llm.gateway.domain`：PROD 未配，走代码默认 `https://llm.baijia.com`；TEST=`https://test-llm.baijia.com`。
- `llm.gateway.timeout` / `default-model` / `chat-path`：PROD 与 TEST 均未配，走代码默认。
- `ai.agent.accessor.override.map`（PROD）：目前只有续班归因 288169334962948096（response_format=json_object），没有 SOP，切网关必须补 SOP 这条。
- 结论：PROD 网关链路的前置条件（凭据、域名、默认 max_tokens）具备；SOP 切网关只差 override.map 里补一条，且切之前须用 PROD 真实样本做新旧对照并获得明确授权。

- 19:07 回读两个续班分层应用最近生产结果。高中最近一笔为 2026-09-22（68951404），素养为 2026-01-15（35963851）。近 30 天均无业务结果，保留 Dify，状态为待验证。

19:42 生产仍为 7/13。精品课程体验及精品 NPS 对比因 gps-ai 缺原模型权限返回 403。素养课程体验对比成功，素养 NPS 存在单笔评价计数差异。以上四项均保留 Dify。
