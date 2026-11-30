---
title: 续班使用的dify下线
aliases: [续班dify下线, 退费dify下线]
status: 开发中
owner: zhangzeling
branches:
  - student-data:feature-xuban-dify-offline
repos:
  - student-data
updated: 2026-11-25
tags: [需求]
---

# Dify迁移当前结论

## 当前结论：13个非知识库目标，独立性验收未完成，尚不能放行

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

## 现在什么情况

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


详见[非知识库场景上线建议](artifacts/comparison/non-kb-readiness-2026-11-30.md)：服务SOP仅为优先验证候选；本批运行时不依赖Dify是待证明的验收目标，独立性未验证，不能建议直接开启。知识库场景继续待办。

## 增量运行前提（2026-11-30）

测试页列表接口在 `test-gtbg-dev-1` 返回 `code=0`、24 项，trace `ab87e8e1-b660-414b-abc2-2ce48fb43a9f.0.3`；该结果只证明列表接口可用，不证明任何场景生成成功，且列表中的平台值不包含 Apollo 覆盖。脱敏明细见 [nonkb-page-list-evidence](artifacts/comparison/nonkb-page-list-evidence.json)。

TEST Pod `student-data-64fb9795f8-l59hj` 的只读运行时网关为 `https://test-llm.baijia.com`，chat path 为 `/v1/chat/completions`，apiKey 非空；原始脱敏输出见 `/tmp/nonkb-gateway-runtime.txt`。密钥未写入文档。该运行时事实仍不能替代 13 场景旧 Dify 不可用验证，也不能据此放行。

同一测试页实际 quickTest 的服务 SOP 请求返回 `code=0`，answer 可解析且包含 9 条字段齐全的 `sopAnalysisItemList`，trace `55ec8dc5-ad04-4b58-92d2-284dd79ed82c.0.3`，证据见 [nonkb-page-sop-evidence](artifacts/comparison/nonkb-page-sop-evidence.json)。该结果仅证明 HTTP 接口与响应结构；trace_tree 已确认 `LlmGatewayAccessor`、`litellm`，但存在 9 个 error span，其中 `FirstCallTaskClaimer`、`RenewalFeaturePromptDataClaimer` 缺少 `subClazzNumber`。动态输入不完整，不能写作完整 SOP 业务验收通过；也未完成禁用 Dify 后的下游实收关联。

补全 context 后的独立 SOP 复验（保留上方原始缺字段样本）：trace `4af27f81-55d0-4217-a9a1-1d16a938356b.0.3`，code=0、10 项；trace_tree 共 127 span、错误 0，命中 LlmGatewayAccessor/LiteLLM。证据：[响应](artifacts/comparison/nonkb-page-sop-complete-context.json)、[链路摘要](artifacts/comparison/nonkb-sop-complete-trace-summary.json)。仅 TEST 页面同源 HTTP 与链路通过，未操作浏览器 UI，仍非旧 Dify 不可用验证，不能放行。

静态审计 [nonkb-dependency-audit](artifacts/comparison/nonkb-dependency-audit.md) 已完成，13 项请求 [nonkb-replay-manifest](artifacts/comparison/nonkb-replay-manifest.json) 已备好；准备完成不代表运行。网关只读 Arthas 已 --stop 退出。
