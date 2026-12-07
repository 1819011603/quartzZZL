# 当前验证结果

## 2026-12-07 降退费生产检索

本机使用同一把 dataset 凭据，按精品与素养两个合成退费原因检索生产共用话术库。两次 HTTP 200，各返回 4 条非空片段。生产 Pod 无凭据请求返回 401。生产 Pod 带凭据检索和正式入口生成待验证。

## 最终13项隔离结果（2026-11-30）

13/13 非知识库场景已完成 TEST 同 JVM 请求内隔离实测：局部 Executor/Router 的旧平台访问器不可用，13 项均去除显式 platformType 覆盖，真实 DB/Apollo、动态取数与网关依赖保留，逐项关联 LiteLLM 请求、响应和 usage。平台1/null/999负对照拒绝执行。不是全网断开 Dify，也未删除旧应用；插件直接 HTTP、Retriever、网关内部路由不由此机制阻断。

推荐完成生产兼容 DDL、gateway_core_prompt 提示词数据及逐应用模型/thinking/格式/平台覆盖并回读后，优先开启服务 SOP；当前生产可直接开启为 0 项，不代表原业务关闭。知识库暂缓。SOP 隔离样本为 V2 显式 prompt，页面自动取数是另一独立证据；不外推全场景输出质量或历史 messages 恒等。摘要旧请求关联缺口保留，不作为本次独立新摘要测试失败。

逐场景结果、trace、usage及清理最终状态见 artifacts/comparison/nonkb-isolation-results.md / .json；最终上线建议见 artifacts/comparison/non-kb-readiness-2026-11-30.md。最终数据库与清理回读已完成：TEST ees_data 的13个唯一entryKey各有1条任务及1条结果，13项应用绑定一致，call_status=1、result_type=1、isdel=0。Arthas strict已恢复true，stop后独立Pod exec确认8563 Connection refused，无在途操作。证据：artifacts/comparison/nonkb-isolation-evidence/db-verification.json、db-readback*.json、arthas-stop-readback.txt。

NPS证据口径：11项数据库落值与返回原文完全一致；精品NPS与既有tryToGetJsonAnswer清理结果一致，该历史规则会删除含分析标记的正文片段，当前diff仅新增usage记录而未改清理规则，列为历史风险而非本次新缺陷。素养NPS数据库与LiteLLM原始content逐字一致；Arthas终端单字损坏不作为字面比较依据。两表没有messageId列，未声称数据库messageId比对。


当前验收范围为13个非知识库场景。下面15项表为历史有限样本对照，两降退费workflow不计入本批；不能据此认定旧Dify不可用验证完成。最新运行进展见[非知识库验收](artifacts/comparison/non-kb-readiness-2026-11-30.md)，逐项请求见[清单](artifacts/comparison/nonkb-replay-manifest.json)。

SOP页面同源HTTP实际验证：trace `4af27f81-55d0-4217-a9a1-1d16a938356b.0.3`，TEST test-gtbg-dev-1，code0/10项，127span无错误，下游实收完整。部署47b3dcb7沿用部署证据；本trace不独立证明精确Pod/commit。未操作浏览器UI、未禁用Dify。




已完成15个有限TEST场景对照，非生产全量上线验收。当前代码47b3dcb7；普通链路复用263ba48a有效证据，未全量重跑。允许确认的替代模型；随机输出不要求逐字一致。

|场景|当前结果|证据版本|
|---|---|---|
|用户画像|完整对照齐全，messages相等|263ba48a|
|沟通摘要|完整对照齐全，messages相等|263ba48a|
|服务SOP|完整对照齐全，messages相等|263ba48a|
|高中分层|完整对照齐全，messages相等|263ba48a|
|精品根因|完整对照齐全，messages相等|263ba48a|
|精品旅程|完整对照齐全，messages相等|47b3dcb7|
|精品课程体验|完整对照齐全，messages相等|263ba48a|
|精品NPS|完整对照齐全，messages相等|263ba48a|
|素养分层|完整对照齐全，messages相等|263ba48a|
|素养根因|完整对照齐全，messages相等|263ba48a|
|素养旅程|完整对照齐全，messages相等|263ba48a|
|素养课程体验|完整对照齐全，messages相等|263ba48a|
|素养NPS|完整对照齐全，messages相等|47b3dcb7|
|高中降退费|完整对照齐全，messages相等|47b3dcb7|
|素养降退费|完整对照齐全，messages相等|47b3dcb7|


完整HTTP及输入输出：[当前对照](artifacts/comparison/final-15-comparisons.json)。身份、配置、资源与限制：[最终报告](artifacts/comparison/final-15-verification.md)。
