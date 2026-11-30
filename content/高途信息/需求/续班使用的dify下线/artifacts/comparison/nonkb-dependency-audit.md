# 非知识库运行时依赖审计

审计日期2026-11-30；固定提交47b3dcb7e5c6bdb4c908821cfe6ddf20d01e476e。git show/git grep读取，未切换master，未调用业务、查部署配置或修改代码配置。下列行号均属于该提交，路径相对于student-data-service/src/main/java/com/gaotu/student/data/。源码只读导出位于/tmp/nonkb-audit-47b3。

## 裁决

13场景在实际解析platformType=2、独立网关凭据有效、本地提示词/动态数据配置完备的条件下，所审调用链没有运行时读取Dify应用、模型或prompt的请求；删除远端Dify应用不会直接破坏这条网关路径。不能据此宣布13项均完成旧平台不可用实测，也不能宣称代码已彻底去除Dify依赖。

发现两项保留的条件依赖：

1. core/agentaccess/AiModelAccessorRouter.java:67，平台为空/未知回落Dify；core/AiApplicationExecutor.java:489优先命令平台，其次Apollo覆盖，最后本地DB平台。因此覆盖撤销且DB仍1、显式命令1，都会再次访问旧平台。不是网关异常自动降级。
2. core/agentaccess/LlmGatewayAccessor.java:192，网关apiKey为空时使用option.accessKey；Executor.java:526仍从本地ai_agent.access_key带入。若该值仍为旧Dify密钥，则存在对旧信息的残留使用并可能网关鉴权失败。即便不会请求Dify，也不满足无条件独立凭据契约。当前部署是否命中不在本轮重新查询范围。

本地ai_application.number、ai_agent.number是student-data映射主键，不等于必须存在的远端Dify应用ID。仍须保留本地应用/agent/prompt配置记录；不能把“可删除远端应用”解释为可删除本地映射行。

## 逐场景入口与裁决

各行均为静态结论：满足上述条件不访问Dify；不是新增运行通过证据。

|场景|入口证据|动态输入/后处理边界|
|---|---|---|
|画像|app/service/syncdata/ai/renewal/RenewalAiCommUserPortraitResultHandle.java:78、95|异步任务进入共用executor，配置驱动取数；结果由本地处理器落库|
|摘要|app/service/syncdata/ai/renewal/RenewalAiCommSummaryResultHandle.java:99、119|同上，含commTag；非compare双路|
|SOP|domain/ai/business/fulfillSop/core/AiSopAnalysisGenerator.java:117、143|本地dynamic generator先生成actualQueryPrompt，V2原样作为单user；已有服务规则上下文并非Dify前置dataset|
|分层高中|app/service/syncdata/ai/renewal/RenewalLiftReasonHandle.java:57、65|按应用映射普通syncRequestTask，响应消费依赖原文本契约|
|分层素养|同上|共享入口但应用配置独立，不能据高中样本认定素养实测通过|
|根因精品|domain/refundless/reasoning/RefundReasoningService.java:205、214|普通syncRequestTask；userQuery=业务content，第四参数extraInfo不是prompt|
|根因素养|同上|本地应用映射/外部system模板须独立保留|
|旅程精品|同上|本地模板须采用当前正式版本，历史TEST模板不是正式模板证明|
|旅程素养|同上|共享代码不证明正文或运行覆盖相同|
|体验精品|同上|本地system+原flat|
|体验素养|同上|本地system+原flat|
|NPS精品|同上|本地system+原flat|
|NPS素养|同上|本地system与精品不同，禁止互相代用|

应用/agent逐项ID及历史trace直接引用同目录format-application-map.md；该文件明确SOP生产应用号缺口，本轮不编造。历史实收仅证明当时输入格式，不当作47b3dcb7不可用实验。

## 共用调用图及数据来源

- domain/ai/manager/repository/impl/AiApplicationAggRepositoryImpl.java:39、81：本地application、agent、prompt_config或prompt_config_history聚合，没有远端应用配置读取。
- domain/ai/core/AiApplicationExecutor.java:230、261、274：查本地聚合，按本地agent号解析覆盖，读取本地gateway_core_prompt，再动态组装。动态claimer及后处理插件目录中未发现Dify访问；其业务服务/数据库依赖仍保留，未展开验证所有外部业务服务内部实现，故不做跨系统绝对无依赖保证。
- domain/ai/core/prompt/DynamicPromptGenerator.java:91：USER_FLAT取原本地flat；SYSTEM_USER_FLAT取本地gatewaySystem加换行及原flat，缺外system直接报错，不向Dify补取。未配format时走结构化消息，可能输入不等价，但不会自动去Dify取模板。
- Executor.java:415、418：V2不注入gateway_core_prompt，保留调用者完整prompt；这是SOP入口所需行为，不能套普通路径重拼。
- core/agentaccess/LlmGatewayAccessor.java:96、149、192：只发配置网关URL，缺messages转单user；model/参数为本地命令/Apollo来源，API key有上述旧字段回退。
- Executor.java:310、322、431：重试复用既定platformType/payload/option，含插件异常重试，没有catch后切回Dify。core/plugin/AiAfterResultPluginManager.java:159按本地插件表执行；DifyResponse只是兼容返回DTO，不代表网络调用。
- 全仓AiAgentAccessHelper引用搜索仅找到DifyAgentAccessor.java:42的实际调用。隔离DifyDatasetRetriever/测试服务明确属于已排除知识库实验，不在这13项普通执行路径。compareAiApplication主动执行旧新两路，不能用它证明旧平台不可用时独立成功。

## 主Worker可决策项

本次审计完成；无需为网关路径删除所有Dify命名DTO。若要求在配置丢失/误配时也绝不依赖旧平台，应对迁移名单采用明确平台约束及独立网关凭据校验，不能将当前静态条件结论包装成此强保证。是否修改由主Worker协调，当前子任务不改代码。

尚须主任务取得每项实际platform/model/format/凭据来源的有效配置证明及旧平台不可用时真实入口成功证据；本轮没有新增trace，也不把历史摘要entry_key或HTTP200算业务通过。生产未推理、未变更，无在途操作。
