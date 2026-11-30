# 请求内隔离可行性（仅设计，未实施）

基准提交：47b3dcb7e5c6bdb4c908821cfe6ddf20d01e476e。只读 git show 核对，无 JVM 修改、业务调用、部署或配置写入。此方案取代把共享 helper 改域名作为默认方案；原 nonkb-isolation-design.md 仅保留为此前候选分析。

## 判断

可构造“同 JVM 真实依赖集成测试”：new AiApplicationExecutor，复制明确列举的依赖引用与当前配置快照，仅注入新的 AiModelAccessorRouter。新 Router 保留原路由算法，并安装真实 LlmGatewayAccessor 和独立的拒绝 DifyAgentAccessor。这样不修改 Spring 单例，不中断其他请求、不影响共享知识库路由，也不需要独占实例。

但这不是在现有 HTTP 业务入口中已具备的能力；仅凭设计不能说已可直接调用。需要一个仅 TEST 的小型测试 harness，或者经验证的同 JVM 临时测试类加载执行机制。不要把一长串 Arthas OGNL 当作已经验证可执行的集成入口。当前范围不实施、不编译、不加载。

## 构造要点与风险

AiApplicationExecutor.java:52-88 的实例字段应显式复制：

- aiApplicationAggRepository、dynamicPromptGenerator、aiAgentAccessorOverrideResolver；
- aiApplicationCallTaskService、aiApplicationCallTaskResultService、aiAfterResultPluginManager；
- onsMqProducer、fuwuOnsMqProducer、asyncTopic（仅保留依赖完整性，本测试只调用同步入口）；
- applicationPromptFormats：从运行实例读取当前 Apollo 值并复制为新 Map，记录配置指纹。新 Executor 不受 Spring/Apollo 注解自动注入，不复制就会默认为空 Map，导致测试错误地换了消息格式。
- aiModelAccessorRouter：唯一替换依赖，不能复制共享实例。

共享依赖对象仍为真实 Spring bean/proxy，数据库、Apollo resolver、DynamicPromptGenerator、模型网关均不替换。不得修改共享 bean 内部字段或返回的共享配置对象。获取 Executor 来源时要识别 Spring AOP proxy 与实际 target；不要从 CGLIB 外壳读取未注入字段。新 Executor 本身不受代理拦截，类内未见事务注解，但外围 trace、鉴权、切面上下文不因此自动具备。

AiModelAccessorRouter.java:33-49 有 accessorList、具体类型 DifyAgentAccessor 字段以及 final accessorMap。必须 new Router 保留其新建 Map，不复制原 accessorMap 或清空共享 Map。accessorList 使用新 List，含实际 LlmGatewayAccessor 与新 DenyDifyAccessor（继承 DifyAgentAccessor，覆盖 query，在任何网络动作之前计数并抛出固定异常）。difyAgentAccessor 字段也设置为这个拒绝对象，再调用独立 router.init()。只删 platform=1 映射不够：null/未知值会回落 difyAgentAccessor。拒绝对象不能委托 super.query，不能注入真实 helper。

使用实际 Router 而非直接重写 query 的好处是保留 platform=2、1、null、未知值解析行为。固定拒绝异常只携带测试标识，不携带 payload/options/accessKey。记录 denyAttempts，正例成功仍必须断言该值为0，防止重试吞掉先前错误。

## 最小测试流程

1. 重新确认当前运行 commit 与实例，在原 bean 上只读获取依赖；记录代码版本、application/agent绑定与配置指纹，不记录密钥。检查同步后置插件是否有额外业务写入，明确本测试也会创建真实任务和结果记录。
2. 构造独立 router + executor，检查所有依赖非空（配置允许空时例外），共享引用只读身份相同，Router/Map/List 身份与原实例不同。
3. 先在独立 Router 上对 platform=1、null、未知值做负对照：固定拒绝异常且拒绝计数增加，不调用 Executor，避免负对照落业务任务。不得调用真实旧平台验证拒绝。计数清零或换新对象进入正例。
4. 使用13项 manifest 的参数与新的唯一 entryKey；同步调用独立 executor.syncRequestTask 或 V2，应用数据、模型网关均使用真实环境。每场景用独立拒绝计数器，记录调用结果、任务记录、TEST LiteLLM实收和usage。SOP V2保留显式prompt，不假装自动模板路径。
5. 正例首先验证实际配置选择平台2：在独立命令副本中去掉显式 platformType，用真实 Apollo/DB规则选路；保留原manifest强制2结果作为分开的证据。不得仅强制2然后声称正常配置无需Dify。若实际入口本就显式2，则另记真实入口约束。
6. 摘要用明确独立的新测试登记新 entryKey/userTag，不重发未知关联的原请求，不改manifest的禁止重放标记。13场景每项完成才算该测试层覆盖。
7. 每项应满足输出可解析、业务任务成功、Dify拒绝计数0、网关实收与本次调用关联、消息数据来源正确。输出随机性不要求结果逐字相同。测试对象不注册到 Spring，不缓存到静态容器，结束释放引用；无共享状态需要恢复。若临时类加载/观察器有句柄则清理，不能误称 JVM 所有痕迹已自动卸载。

## 现有入口/测试是否可直接复用

- AiApplicationTestServiceImpl.java:30-55 的 quickTestAiApplication 固定使用注入的共享 Executor，没有请求级替换点；compareAiApplication :74-95 会主动运行旧平台，不能作为隔离入口。
- AiApplicationTestController.java:36-47 的 /ai/aiApplicationTest/quickTest/base/test 调用上述 service，接口不接受 Executor/Router。不能短暂替换其字段再恢复，这仍是共享对象变更。
- ACL bridge按bean/方法调用也不自动知道局部new对象。直接调用同 JVM测试对象不能冒充桥已验证。
- GatewayCostIdentityTest.java 仅 new Executor后反射测试费用身份方法，未注入全依赖；GatewaySseReaderTest、LegacyDifyPromptTest也不提供现成真实DB+Apollo集成容器。不能将它们通过视为13项隔离已完成。

最小后续实现选择：独立 TEST harness内构造局部对象，提供受控场景参数，复用真实依赖；拒绝注册替代业务bean。不必为此扩大部署独占实例。若希望完全不部署，先确认现有同JVM执行工具支持编译/加载测试类与真实类加载器依赖，不能假定可行；当前只完成源码层可行性判断。

## 能证明什么，不能证明什么

能证明：当前Executor业务逻辑、真实本地配置/动态提示词/后置解析/网关，在拒绝经Router访问Dify的条件下处理这些样本；失败即说明实际选择或调用仍需要旧访问器。

不能证明：真实HTTP入口鉴权、参数转换、切面、实例路由全部正确；所有Dify网络出口均不可用；动态数据插件或网关内部没有额外Dify依赖；冷启动不拉Dify配置；旧应用已删除。独立Router只拦模型路由这一层，不拦Retriever、插件直接HTTP和远端服务，因此须结合静态依赖审计和同trace调用链。真实HTTP证据应另外正常调用目标页面/业务入口，记录完整请求→实例→Executor→LiteLLM→结果关联，表述为两组互补证据，不能把两组拼成“同一次HTTP请求中Dify网络已断开”。

决策建议：采用局部对象集成测试作为不扰动共享流量的拒绝Dify证据，并单独完成真实HTTP入口验证；不将全进程断网作为本轮默认前提。若验收必须要求同一HTTP请求内隔离，则需要新增仅TEST请求级harness入口，属于小型代码工作，不是现有入口直接支持。本报告不作上线放行。
