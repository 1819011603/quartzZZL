# 当前验证结果

## 沟通建议原库复测与工具名映射回退

2026-12-08，以同一条课程时间冲突问题分别查询沟通建议高中（5b040e52）和素养（a195df23）生产原库，均 HTTP 200、3 条非空结果。TEST 可见库列表无这两个名称；降退费测试副本不属于沟通建议。最新降退费工具名映射提交已由 faba04981 回退，Git 文件树与 071a95fca 一致。随后通过 compareAiApplication 实测，高中 trace 8d1646f5-cf96-465a-86cc-70fb4172bbb8.0.3，素养 trace e0562fad-090b-45f4-ac5d-4ec64c4e2f52.0.3。旧侧 PROD LiteLLM 均为豆包两轮，第一轮分别声明各自 dataset，第二轮收到 tool 消息。新侧 TEST LiteLLM 均为 Claude 单轮、无 tools。应用级功能一致性未通过。TEST Apollo 已删除 refund-tool-names 并回读确认，版本 20261208181427-release。


## 精品降退费业务结果再次对比

2026-12-08，测试泳道 test-gtbg-dev-1，通过 compareAiApplication 使用相同输入复测。验收口径为同一案例的最终业务结果一致，允许各用原有知识库。HTTP 200，业务码 0，traceId 为 854e376f-b491-4f65-b5de-3432001c1ca0.0.3。

两侧三个字段均非空，均判断家长愿继续沟通、固定答疑有助挽回。旧侧判「中高」，建议 1 小时内先回复并与家长约定固定时段；新侧判「高」，建议 2 小时内回复并固定每周二、四晚答疑。本次等级和具体承诺有差异。上一轮同输入均为「中高」，两次都纳入验收记录。[本次输入与完整双侧输出](artifacts/comparison/精品业务结果再次对比-20261208.json)


## 精品流式工具调用（2026-12-08）

测试提交 071a95fca，流水线 1388568，Apollo 20261208172239-release，11 项测试通过。业务 trace 9c76b7dd-0e38-4c63-a211-716cb5430a0a.0.3，PROD 旧侧和 TEST 新侧各两轮，均 stream=true、tool_choice=auto，均省略 temperature。首轮 messages 完全一致；第二轮话术分别 1850/1279 字符，挽回成功率均为中高。旧侧绑定 TEST 历史 agent，不能外推生产正式工作流。[实收请求与应用输出](artifacts/comparison/精品流式工具应用实测-20261208.json)


## 2026-12-08 四个知识库应用的生产用量与修复复测

北京时间 11 月 24 日零时至 12 月 8 日 15:48，以生产 ees_data.ai_application_call_task 任务数计。高中问题建议 139656 次，末次 12-08 15:47:34；精品降退费 119782 次，末次 15:37:37；素养降退费 63171 次，末次 15:47:20；素养问题建议 0 次，历史最近 01-20 08:30:05。前三项均抽到生产应用日志。四个生产 agent 的 platform_type 均为 1。PROD/default/application 共核对 56 条发布、14 次路由 map 差异，未出现四个目标 agent。

精品修正提交 ab054c633，测试流水线 1388145，TEST 返回字段校验版本 20261208154504-release。业务对比 trace 358c1f11-e7e0-4ce5-9ad9-a1cdc05109c2.0.3，旧侧两次 LLM 请求，新侧四次（两组 system/user → assistant/tool），最终成功率旧中高、新高；新侧仍需验证重试频率、模型与知识库一致性。


## 精品双轮 TEST 参数对齐复测

2026-12-08：同一查询词、top_k=4，两库以各自检索方式各返回4条，正文完全相同0条；TEST 使用 semantic_search 返回400。TEST 使用旧侧模型编码且省略 temperature，trace ad50f3f1-0754-416d-81a7-a614f3d5f80a.0.3 网关拒绝；切回 deepseek-flash 后省略温度和恢复0.7两次均收到 DSML 工具标记正文，未形成业务JSON。最新 TEST 恢复版本 20261208153737-release，trace 0fc7f5e2-b1f9-485b-9556-320ad2f26ca8.0.3，两端均有两轮实收。前一次成功不能作为稳定准出。


## 精品知识库双轮替换（2026-12-08）

提交 8d707c313，测试流水线 1388033，TEST Apollo 20261208151533-release。精品 compareAiApplication trace ff40057e-da24-45be-885d-df54f4e9776d.0.3：旧侧 PROD LiteLLM、新侧 TEST LiteLLM 均两轮，首轮 messages 完全一致，工具结果分别 1609、1648 字符。新侧 tool_call_id 匹配，返回三个业务字段，成功率中高。当前仅启用 TEST 精品工具配置，生产准出需按新提交重算。[业务返回与四份模型请求](artifacts/comparison/精品双轮应用实测-20261208.json)


## 降退费业务应用补配复测

LiteLLM 实收复核（12 月 8 日）：按下表补配后 trace 分查 prod* 和 test*。精品旧侧两轮，含工具回灌 2126 字符；新侧一轮单 system，消息不等。精品 TEST 旧绑定为废弃 agent。素养两侧单 system 消息逐字相等（1800 字符）；模型编码、thinking 和 user 字段有差异。两项均不能记为完整请求相等。[5 份实收请求](artifacts/comparison/应用对比-LiteLLM请求-20261208.json)


2026-12-08，test-gtbg-dev-1，compareAiApplication。TEST Apollo 版本 20261208145736-release。两个应用映射测试库 0105aec9-ef88-4a45-8f4a-fb1b5a3f12ce，两个 agent 配置 deepseek-flash，两个学部的 gateway_core_prompt 按各自工作流模板写入并回读。对比前网关侧均返回 Claude，精品的三个字段未全部非空。复测网关模型均为 litellm_proxy/deepseek-v4.1-flash。

| 应用 | 补配前 trace | 补配后 trace |
|---|---|---|
| 降退费服务建议（精品） | 30efe22f-0b62-4c5e-bdc1-73f4863070b2.0.3 | 17067ecd-7341-4fff-9bd1-ca359f0b4a5a.0.3 |
| 素养服务建议 | 7bdffea1-bc4f-4509-a83d-f64b4525a7ac.0.3 | b252d660-34a5-49ef-bb12-17fe4f9a3106.0.3 |

两次 HTTP 200、业务码 0；两侧均返回 suggestion、recallSuccessRate、recallReason，成功率均为中高。精品旧侧为 TEST 废弃 agent，生产工作流需参照副本对照。当前记录覆盖应用返回和配置回读，检索片段与排序未做逐条对比。[输入与双侧输出](artifacts/comparison/降退费业务应用补配复测-20261208.json)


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

### 2026-12-08 沟通建议测试副本和业务入口复测

通过 Chrome DevTools 在 TEST 个人空间分别创建高中副本 `f5deacc5-63c5-45fc-a353-f168d63fd8e5` 和素养副本 `c75dc5ba-da3b-4177-b861-3452360d62c9`，上传内容分别取自对应原库的 110 和 6 个启用分段。两个文档的索引状态均为 error，向量模型返回 401 InvalidApiKey（API-key is blocked）。现有 TEST 服务凭据调用两个副本的 retrieve 均返回 403。

测试泳道 test-gtbg-dev-1 对同一问题重跑高中和素养应用。两侧均返回回答，未验证新侧成功召回副本。高中 traceId 为 16029912-5653-4b10-a276-fa77f5d0cdad.0.3，素养为 6238a310-2321-40e9-90af-b2aa9fb3e3c6.0.3。[两侧完整回答](artifacts/comparison/沟通建议网页建库后业务复测-20261208.json)

### 高中和素养沟通建议应用双轮复测（2026-12-08）

测试泳道 test-gtbg-dev-1 已部署 c7913f407。compareAiApplication 同题对比，高中和素养的新旧两侧均实测两轮，首轮声明各自知识库工具，第二轮携带 tool 消息并生成答案。高中 be4c7f6b-e5fe-42ac-984a-193ae9446233.0.3，素养 9ed38270-a7ba-4b7f-86b3-3eaf15207743.0.3。[请求摘要和回答](artifacts/comparison/沟通建议复测诊断-20261208.json)

### Agent Kit 检索对比与应用耗时

四个应用复用检索入口。Apollo 的 `ai.knowledge.retrieve.mode` 默认 `dify`；`diff` 同步请求 Dify，使用相同截取后的查询异步比对 Agent Kit（无排队，线程均忙时跳过），业务使用 Dify 正文；`agent-kit` 使用新库正文。沿用现有检索总开关和环境配置。Agent Kit 的 `ai.knowledge.agent-kit.base-url` 配到网关前缀（含所需 backend-api 前缀），`private-token` 与 `dataset-map` 使用同一配置前缀，映射为 Dify dataset UUID 到已授权 Agent Kit kbId 的 JSON 对象。KnowledgeDiff 日志记录两侧数量、有序正文是否完全相等及每段旧正文首次命中的新排名（0 表示未命中）。

应用对比方法 compareAiApplication 的 timing 返回 difyMs、gatewayMs、totalMs，单位为毫秒。旧链路、新链路串行调用，diff 模式下 gatewayMs 只计入对比任务提交，后台检索耗时单独见 KnowledgeDiff.agentKitMs。本轮桥调用计时仅覆盖知识库检索。

### 降退费服务建议双库检索复测

2026-12-09 在 `test-gtbg-dev-1` 调用 `DifyDatasetRetriever#compareKnowledgeRetrieval`，参数依次为 Dify dataset `0105aec9-ef88-4a45-8f4a-fb1b5a3f12ce`、下表检索词、`refund`。三次均为两侧成功、各返回 4 段，`status=different`。三次的 `matchingRanks` 均为全零，表示 Dify 返回的整段正文均未在 Agent Kit 的四段中找到完全相同的整段。

| 检索词 | 按话术序号核对两侧正文 | 耗时 Dify / Agent Kit（毫秒） | 桥 traceId |
|---|---|---:|---|
| 答疑反馈慢 | 两侧都有 #12「沟通答疑及时性」。Dify 第 3 段命中，Agent Kit 第 1 段以 #12 开头，同时含 #13–15。 | 439 / 676 | `d5048cab-6a2d-4629-b9e9-af8cdaef5ac5.0.3` |
| 上课时间和学校安排冲突 | 两侧第 1 段都有 #21「学校安排和课程安排冲突」。Dify 直接从 #21 开始，Agent Kit 从 #19 开始，#21 出现在该段后部。 | 306 / 446 | `85de3913-f977-48ee-bc74-9b07cfea3012.0.3` |
| 孩子跟不上课程进度 | 含进度处理建议的 #31「其他竞品机构」在 Dify 第 1 段、Agent Kit 第 4 段。两侧都含这条建议，但首段给模型的业务依据不同。 | 340 / 400 | `5fd1ba92-7e30-4be2-9d1d-bec43f82a94d.0.3` |

答疑与排课冲突两例均召回了对应根因的话术，分片大小和排序存在差异。三组样例中，Dify 单段为 202–484 字符，Agent Kit 单段为 1900–3233 字符。按四段原文字符数求和，答疑反馈慢为 1318 / 10649、排课冲突为 1284 / 11025、课程进度为 1734 / 9932（Dify / Agent Kit）。答疑反馈慢的 Agent Kit 四段出现 15 个二级分类标题，包括多次更换二讲、区域版本差异、排课冲突。课程进度的 Agent Kit 首段实际包含「进度差距大-过快&过慢」，不能仅凭 #31 的名次判定相关性。两侧召回内容等价性未通过，暂不建议直接切换。应用最终建议待验证。沟通建议复测见下节。

### 高中与素养沟通建议双库检索复测

2026-12-09 使用同一 TEST 泳道 `test-gtbg-dev-1` 和 `compareKnowledgeRetrieval`，分别传对应 dataset 与 `communication`。四次双侧成功，各返回 4 段，均为 `different`。字符数按各侧四段正文长度求和。

| 库 | 检索词 | Dify / Agent Kit 字符数 | 召回内容 | traceId |
|---|---|---:|---|---|
| 高中 | 课程时间和校内作业冲突 | 3633 / 11308 | 两侧四段均以「报名多科导致时间紧张」开头 | `eb68cbbc-21fe-432f-bd17-18f2331a1b47.0.3` |
| 高中 | 孩子对课程不感兴趣 | 2554 / 12121 | 两侧四段均以「孩子不想学」开头 | `1efe266b-bd37-45a8-9123-74ab9837cfa1.0.3` |
| 素养 | 课程时间和校内作业冲突 | 3602 / 5456 | 两侧首段均命中时间冲突。Agent Kit 第三段为目录占位文本，第四段为目录介绍 | `4e743867-adf7-4c5e-9773-b2526d8436c5.0.3` |
| 素养 | 孩子对课程不感兴趣 | 3602 / 5456 | Dify 首段命中孩子意愿度；Agent Kit 首段从时间问题开始，另含兴趣相关内容，第三、四段仍为目录内容 | `e8fa7606-2402-4091-b854-f6f150182ae0.0.3` |

本次验证知识库召回，应用最终建议尚未在这四次请求中验证。
