# 知识库历史接入边界（2026-11-30）

本轮将已验证事实收敛为：生产原库 `86233d1a-bddf-4a15-a229-c90b6a061c57` 曾使用 dataset 类型 Service API 凭据成功检索，证据为本机驱动 trace `cbc61996-27a1-4263-b504-dea8a8ef1e14.0.1`，HTTP 200、4 条非空片段。这证明 Dify Service API、目标 dataset 和当次凭据权限链路可用，不证明 student-data Pod 已自动接入，也不证明四个正式应用已完成迁移。

student-data 当前代码中，应用聊天凭据来自 `ai_agent.access_key`，用于 Dify `/chat-messages`；知识库检索凭据使用 `ai.dify.dataset.retrieve.api-key`，通过 `POST /datasets/{datasetId}/retrieve` 传 Bearer；Console Cookie 仅用于 Console/空间权限接口。三者不能互换。现有证据没有证明生产 dataset token 已写入 Apollo、数据库业务字段或运行 Pod，因此不能宣称 Java 生产检索链路已经配置完成。

正式降退费应用的业务 application、agent 和 Dify 工作流绑定已在历史配置中定位；四个正式知识库应用继续使用 Dify。TEST `6909717c` 的自动检索到模型生成成功证据继续复用，生产四应用完整等价、问题建议两库的真实工具循环和生产 Pod 自动接入仍未验证。

本知识库历史调查记录的两项缺口：历史生产 key 创建的所有者原始授权消息未找到；原始本机检索驱动的具体加载实现未保留在当前限定证据中。没有在途部署、Arthas watch 或待完成业务调用。本轮未读取明文凭据、未修改生产或 TEST 配置、未重复调用接口。
