# 非知识库场景上线建议（2026-11-30）

## 当前判断

13 个非知识库场景已有 TEST 对照证据，范围覆盖画像、摘要、分层、服务 SOP、退费根因、旅程、课程体验和 NPS。各项完整 messages 均已逐字相等；画像、摘要和两种分层另核对了 thinking 的有效状态。输出文本仍可能因模型采样不同而变化，不能用单次文本差异判断迁移失败。

这批场景的证据是有限 TEST 样本，不等于生产全量流量、所有模型参数和所有异常分支都已闭合。生产未切换，知识库场景和问题建议两库继续待办。

## 推荐明天优先开启

推荐 **服务 SOP 分析**。理由是：完整旧新 messages 已逐字一致；已有 TEST 实收 trace `c2b1755e-1ceb-4859-8488-423c73f52b03.0.3`；自动身份和费用头已通过同链路证据核对；它的既有样本不含知识库检索；旧Dify应用删除后运行是否完全独立，尚需对完整调用路径及测试页补证，不能仅从messages相等推出。

开启前应确认 TEST 已验证的配置在目标环境按 application/agent 正确映射，网关模型与 response_format 配置已回读，并准备按 trace 检查首批请求的 messages、模型、thinking、usage 和业务解析结果。建议先小流量观察，再扩大范围。

## 其他非知识库场景

用户画像、沟通摘要、高中/素养分层、精品/素养根因、旅程、课程体验、NPS 均已有有限 TEST 证据（高中/素养降退费建议属于知识库工作流，不计入本批）。画像和摘要的 thinking 已按当前生产模型基准核对；分层的有效 thinking 为关闭。它们可以作为后续开启候选，但本报告不把有限样本扩大为生产全量通过，也不把随机输出差异当作缺陷。

## 上线限制

本批新链路不得运行时读取 Dify 应用、Dify 工作流、Dify dataset 或 Dify 返回的配置。保留历史 Dify application/agent UUID 仅用于映射和追溯；旧应用未来删除不应影响已迁移链路。本轮没有删除旧应用，也没有开启生产开关。

四个正式知识库应用继续使用 Dify。问题建议高中/素养的真实工具循环、降退费知识库的生产召回等价性以及生产 Pod 自动接入仍未完成，不能随本批上线。

## 证据与剩余风险

主要证据为 `artifacts/comparison/final-15-verification.md`、`final-15-comparisons.json`、`thinking-related-verification.md`、`refund-identity-association.json` 和 `sop-auto-http.json`。当前代码分支为 `feature-xuban-dify-offline`，关键消息格式修正 commit `56b53f3c5`，工作流测试入口 commit `47b3dcb7e`。

剩余风险包括生产流量与 TEST 样本差异、模型随机输出、部分 HTTP 参数与旧 Dify 不同、生产异常重试/超时分支未全量验证。历史生产凭据创建的所有者授权原话及原始检索驱动加载实现仍未找到；这些缺口不阻塞本批非知识库场景，但阻塞知识库正式迁移结论。

## 本轮未完成项

本轮只复核历史证据和Git记录，未完成测试页当前结果核验、完整运行时依赖审计及旧应用不可用条件下的TEST验证。因此SOP仅为优先候选，尚不能认定已满足最新独立性标准或直接上线。条件未变的历史样本可复用，但配置现值未核实，不能宣称13项按新标准全部完成。

## 新标准验证进展

本轮只读目标泳道核验：student-data / test-gtbg-dev-1，logicEnv=dev，Pod student-data-64fb9795f8-l59hj，IP10.218.248.73，commit47b3dcb7，Running/Eureka UP；未重复部署。

分支代码检查：AiModelAccessorRouter对platformType=2选择网关；null或未知类型仍回落Dify。LlmGatewayAccessor收到非2xx抛业务异常，不在此访问器内回调Dify。这是局部源码事实，尚未完成所有业务入口及配置的独立性审计。

测试页探测：GET https://test-fuwu.baijia.com/bgwApi/student-data/ai/ai-application.html，traffic-env=test-gtbg-dev-1，trace632a4b56-ef53-4ff0-82df-1ee573a82122.0.3；HTTP200但业务code404/接口找不到。未触发生成。需继续定位真实页面入口，不把该路径404作为外部阻塞或测试通过。13项旧应用不可用条件下验证尚未执行；没有代码修正依据，未修改代码、配置、数据或旧应用。

本次续接：正确页面为/student-data/static/ai/ai-application.html，返回AI应用管理HTML，trace8cfd5ecd-150b-4849-a478-411be68f92a4.0.3。已只读回读TEST发布覆盖：目标agent平台2、llm.gateway.domain=https://test-llm.baijia.com，以及业务application→agent绑定。未修改配置。

摘要结果追查：TEST ai_application_call_task最新摘要任务296704062812865536，create_time=2026-11-30 19:49:56；结果表call_status=1/result_type=1，result长度1182，update_time=19:50:12。时间及应用与本轮请求吻合，但原HTTP响应与trace未收取，因此仅为关联候选，不以此独立宣称原请求完成。SLS/TLS app日志按entry_key均0命中，指定Pod app.log亦未拿到对应记录。请求/tmp/nonkb-current-request.json保留，未重发。需要继续从请求执行会话或实际路由实例找原trace；尚未实施Dify不可用条件验证。


测试页列表增量：2026-11-30，TEST test-gtbg-dev-1，POST /ai/aiApplication/listAllAgg/base/test 返回 code=0、24项应用聚合，trace `ab87e8e1-b660-414b-abc2-2ce48fb43a9f.0.3`。脱敏回读证据见 [列表证据](nonkb-page-list-evidence.json)。仅证明列表接口，不证明生成或Dify不可用条件通过。13项绑定及请求形态已核对，见 [请求清单](nonkb-replay-manifest.json)；12项准备可执行、摘要保留原请求关联未闭合，不重发。清单准备不等于实际运行验证。


目标实例运行值只读回读：Pod student-data-64fb9795f8-l59hj，47b3dcb7（沿用部署证据），Arthas返回网关 domain=https://test-llm.baijia.com、chatPath=/v1/chat/completions、独立apiKey非空=true；未输出凭据。命令--stop完成，exit=0，证据/tmp/nonkb-gateway-runtime.txt。因此该实例当前不命中空网关凭据回退；不代表生产配置或所有实例。完整静态依赖审计见[依赖审计](nonkb-dependency-audit.md)，结论带平台2及本地配置完备前提，仍无不可用实验结果。


SOP页面同源quickTest增量：trace `55ec8dc5-ad04-4b58-92d2-284dd79ed82c.0.3`，code=0，9条sopAnalysisItemList均有必需字段。调用链确认test-gtbg-dev-1 → LlmGatewayAccessor → litellm，未显式平台覆盖。但本次context缺accountId/subClazzNumber，9个error span暴露部分动态取数失败；所以仅网关自动选路及响应结构通过，不能作为完整SOP业务验收。证据[本次请求结果](nonkb-page-sop-evidence.json)。不以此归因迁移缺陷，未改代码。


SOP样本补全依据：按AiSopAnalysisGenerator.initContext相同方法调用TEST SubClazzHelper#getCurrentUserSubClazzNumber，返回31298462823089024；SubclazzDao#getAssistantsByNumbers返回accountId177071。只读结果/tmp/nonkb-sop-subclazz.json、/tmp/nonkb-sop-assistant.json。已据此补齐context复验同页面入口，原始请求/tmp/nonkb-page-sop-context-request.json；结果以/tmp/nonkb-page-sop-context-result.txt为准，不预先报成功。


SOP补齐context同入口复验：trace `4af27f81-55d0-4217-a9a1-1d16a938356b.0.3`，code=0、10条结果；127个span、errorSpanCount=0，命中LlmGatewayAccessor与LiteLLM。证据[响应](nonkb-page-sop-complete-context.json)、[调用链摘要](nonkb-sop-complete-trace-summary.json)。仅TEST页面同源HTTP入口和调用链通过，未实际浏览器UI操作、未隔离Dify；下游完整请求usage正在只读关联。代码配置未修改，先前不完整样本保留，不混为同一trace。
