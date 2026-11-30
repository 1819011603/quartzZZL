# 13 场景 Dify 不可用验证设计（未实施）

版本：47b3dcb7e5c6bdb4c908821cfe6ddf20d01e476e。本轮仅 git show/git grep 与既有证据读取，没有容器操作、业务请求或配置写入。

## 结论与选择

最小故障注入是仅在目标 TEST JVM 将 AiAgentAccessHelper.domain 暂时设为经确认未监听的 127.0.0.1 端口，并使用同 JVM 的真实入口执行13项。不能仅靠 traffic-env 推断命中，也不能将这一测试称为所有 Dify 网络出口全部断开。要达到“不影响知识库”，必须保证目标 JVM 在验证窗口无其他旧平台生成/知识库业务流量；做不到就使用隔离 TEST 实例，而不是对共享实例直接改字段。独立 Service API 检索字段不变，但旧平台知识库工作流也可能经过 helper，仍会受影响。

## 源码证据

以下均为 student-data-service/src/main/java/com/gaotu/student/data/ 下相对路径，读取的是指定提交而非工作区：

- domain/ai/core/agentaccess/AiAgentAccessHelper.java:33-45：domain 配置默认指向 dify-open；query 拼接 /chat-messages，jsonPost 发 HTTP。
- domain/ai/core/agentaccess/DifyAgentAccessor.java:36-44：platformType=1 委托该 helper。
- domain/ai/business/fulfillProblem/service/DifyDatasetRetriever.java:33-44,89-90：独立 baseUrl、RestTemplate，路径 /datasets/{datasetId}/retrieve。更改 helper 不覆盖该出口。
- domain/ai/core/agentaccess/LlmGatewayAccessor.java:58-59,96-101：独立 llm.gateway.domain，并不读取 helper.domain。
- domain/ai/core/AiApplicationExecutor.java:229-279,311：从本地应用聚合取配置，按平台生成提示词并路由；V2 :129-145 接受显式 prompt。
- 全仓源码按 dify-open、dify.baijia、chat-messages、workflows/run、AiAgentAccessHelper.jsonPost 搜索，明确命中的直接 Dify HTTP 出口为上述 helper 与 retriever。此为静态搜索结论，不覆盖依赖 jar、远程数据插件内部 HTTP 或模型网关服务内部路由。

## 执行步骤（交主 Worker 执行，本报告未执行）

1. 明确 namespace=test-gtbg-dev-1、environment=dev，重新核对目标 commit、Pod UID、IP、JVM PID。任务上下文目标是 student-data-64fb9795f8-l59hj / 10.218.248.73，但不能沿用为当时实时证据。保留变更前 helper.domain 原值、类加载器 hash、实例数、llm 网关域名；不要输出 key、整个 bean 或参数对象。
2. 先确定隔离窗口和实例独占条件。仅单 Pod 也不代表无其他请求。不能保障时改用专用实例；不要修改共享 Apollo、DNS、hosts 或防火墙，避免知识库目标一起失效。
3. 准备恢复独立通道，读取并保存原 domain 字符串。选定本机拒绝端口如 18999，先在目标 Pod 验证无监听且连接立即拒绝（不能只凭端口惯例）。检查 JVM 系统代理不会将 loopback 转发外部。不要启动可能接收 Authorization 的调试 HTTP 服务。
4. 在同一个已确认类加载器上用 Arthas vmtool 精确访问实例。示意命令如下，CLASS_HASH、ORIGINAL_DOMAIN 必须替换为现场值，实例数不是1时停止选择并核对，不能对所有实例批量写：

```text
sc -d com.gaotu.student.data.domain.ai.core.agentaccess.AiAgentAccessHelper
vmtool --action getInstances -c CLASS_HASH --className com.gaotu.student.data.domain.ai.core.agentaccess.AiAgentAccessHelper --limit 2 --express 'instances.length'
vmtool --action getInstances -c CLASS_HASH --className com.gaotu.student.data.domain.ai.core.agentaccess.AiAgentAccessHelper --limit 1 --express 'instances[0].domain'
vmtool --action getInstances -c CLASS_HASH --className com.gaotu.student.data.domain.ai.core.agentaccess.AiAgentAccessHelper --limit 1 --express 'instances[0].domain="http://127.0.0.1:18999"'
```

5. 读回字段，证明故障生效。可在该 JVM 单独调用 helper.query("non-secret-negative-control", "isolation-probe", "isolation-probe", null)，只捕获异常类和本机拒绝连接结果，不用真实 accessKey，不通过平台1执行实际业务。先确认当前 domain 为本机地址，再执行负对照；不成功拒绝就中止全部验证并恢复。该负对照不访问远端 Dify，不进行生产推理。
6. 使用 nonkb-replay-manifest.json 的真实新入口；逐条生成新的唯一 entryKey，留存完整请求、响应头、trace、Pod 身份、字段读回时间和最终任务结果。服务端日志必须证实同一 trace 进入该 Pod/JVM；经网关桥流量若无法固定，使用已验证的目标 Pod 直连入口或专用单实例泳道，不能只根据 traffic-env 或 HTTP200 判命中。普通入口与 V2 参数不得混用，不调用 compareAiApplication（它主动跑旧平台）。
7. 对13条各核对：业务响应非失败、结果解析成功、任务归属对应新 entryKey、TEST LiteLLM 实收 messages/参数及生成响应；以既有同输入历史证据比较 system/user/context，而不是要求输出逐字相同。采集目标实例 helper.query 与 retriever.retrieve 的调用次数/堆栈时只记方法名、计数和 trace，绝不打印 params（其中含凭证）。helper 应零业务命中，retriever 应零命中。观察器负对照计数与13业务计数分开。无日志不独立证明零调用，必须结合观测窗口、路由和故障字段读回。
8. 不论成功、异常或取消，恢复原值并读回逐字符相等：

```text
vmtool --action getInstances -c CLASS_HASH --className com.gaotu.student.data.domain.ai.core.agentaccess.AiAgentAccessHelper --limit 1 --express 'instances[0].domain="ORIGINAL_DOMAIN"'
vmtool --action getInstances -c CLASS_HASH --className com.gaotu.student.data.domain.ai.core.agentaccess.AiAgentAccessHelper --limit 1 --express 'instances[0].domain'
```

恢复命令需按原值正确转义，不用默认生产域名猜测恢复。Arthas reset/退出不会恢复 bean 字段。用独立控制会话在故障会话断开时恢复；若 Pod 已重建，核对新 UID、commit 与配置加载后的值，不能对新实例盲写旧值。恢复未确认不得开放旧平台流量。清除本轮观察器，记录句柄及结束时间。

## 摘要与13项覆盖

摘要历史候选 entry_key=296704062812865536 的1182字符结果关联仍未确定，不作为本次隔离成功证据，也不重复提交 /tmp/nonkb-current-request.json。

全13标准可另建一条明确独立的摘要测试：新 UUID entryKey、新 userTag（如 nonkb-isolation-summary-时间戳），记录应用 number=255551371814636544、业务 context、userQuery 和创建时间。先把它登记为“新增隔离测试，不是旧请求重试”，再由主 Worker 在新标准授权范围内执行。历史原请求继续只读追溯；如仍存在并发可能，应先在隔离实例/专用场景保证互不混淆。manifest 中摘要 replay_allowed=false 保持不改，执行器不能绕过标记自动重放。

其余12项按 manifest，精品旅程必须使用 new-response.json#/request。SOP 原历史请求是 V2 显式 prompt：成功仅证明该显式输入路径不需 Dify，不能代替页面自动模板生成路径。最终要验页面业务入口，至少另补自动生成 SOP/实际选定候选的页面请求，并从同 trace 串到 LiteLLM。13项列表覆盖不等于所有模板组合、数据插件及正常配置自动选路均覆盖；manifest 强制 platformType=2 不能独立证明去掉显式覆盖时仍选择2。

## 结论边界与更强验证

helper 置坏 + 13项成功可证明：这些样本在所观测实例、平台2及当前本地配置下，不依赖旧 Dify 生成 HTTP 出口。结合 retriever 零调用，可支持本轮非知识库范围，但不是全进程网络层禁止所有 Dify 的证明。

旧应用删除后可用还需要静态依赖审计：本地 prompt/model/参数/应用映射完整；不能现场依赖 Dify API拉取配置或凭证。冷启动读取、远程插件、网关后端是否转发Dify不由单字段实验覆盖。不能实际删除旧应用；如需网络层严格断网，只在专用隔离实例实施出口规则，并同时保留数据库、Apollo和TEST模型网关连通，不在共享实例扩大封禁。

本报告不宣称13项已验证，也不据此作上线放行。
