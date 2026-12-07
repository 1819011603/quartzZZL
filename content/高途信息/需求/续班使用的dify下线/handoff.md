---
title: 续班使用的dify下线 · 交接给其他 AI 执行的 prod 待办
tags: [需求, 交接]
---

# 交接：prod 上线执行清单（续班/退费 Dify 下线 → LLM 网关）

> 最新状态见 [12 月 7 日生产快照及测试验收](README.md#12-月-7-日线上快照与当前进展)，后续操作见[当前待办](tasks.md)。

> 历史发布清单，不能直接执行：当前测试仅有样本证据，生产降退费工作流前置检索尚未替代。以 README 最新复核及逐场景清单为准。
> 详细背景：[`README.md`](README.md) · 逐应用对比 [`artifacts/compare-detail.md`](artifacts/compare-detail.md) · 模型映射 [`artifacts/llm-gateway-model-mapping.md`](artifacts/llm-gateway-model-mapping.md) · 知识库评估 [`artifacts/dify-kb-eval.md`](artifacts/dify-kb-eval.md) · 提示词归档 [`artifacts/dify-refund-prompts/`](artifacts/dify-refund-prompts/)

## 0. 一句话
把无前置知识库的 **13 个生产应用**切到公司 LLM 网关（caller `gps-ai`）；用 Apollo `ai.agent.accessor.override.map` 按应用控制，可回退。**4 个有前置知识库/检索的应用（问题建议-高中/素养、降退费精品/素养）保留 Dify，不迁**。

## 1. 已定结论（不要改）
- 切换粒度：`ai_agent.number`；开关走 **Apollo `ai.agent.accessor.override.map`**（`{name, platformType:2, model, params}`）。
- 模型：续班 `doubao-seed-2-0-lite-260428`；**退费 `deepseek-flash`**（= 网关控制面 `redirectToModelCode` 官方接管值）。
- 返回格式：续班按应用配置：分层原因用text；其他JSON场景按契约配置；**退费不带**。
- 参数（`params`）按应用对齐 Dify 的 `completion_params`：退费根因/旅程/降退费 `enable_thinking:true`；各应用 `stop:[]`；素养服务建议加 `temperature:0.7`。
- **退费提示词**用新列 `ai_application.gateway_core_prompt`（应用级，仅 `platform_type=2` 时作 system 提示词）；老链路(Dify)仍读 `prompt_config.core_prompt` 保持原样（可回退、老链路零变化）。
- **不要对齐 Dify 的消息结构**（试过、无收益、已回退），保持：`system=完整指令`、`user=数据`。
- 已发布降退费工作流有前置知识检索，单LLM节点不等于无检索；旧tools扫描结论不可作放行依据。

## 2. prod 待办（按序）

### T-11a　DDL 工单：给 prod `ai_application` 加列
```sql
ALTER TABLE ai_application ADD COLUMN gateway_core_prompt text NULL
  COMMENT '新链路(网关)system提示词，仅platform_type=2时使用' AFTER prompt_config_version_number;
```
（test 已直连加过；prod 走 DDL 工单）
> **改到 `ai_application`（应用级）**：每个 agent 恰好 1 个 app，可逐应用给不同提示词；`prompt_config` 那版已废弃（prod 上 10 个退费应用只落到 3 个共享 pc，挂 pc 无法按应用区分）。
> 代码读取：`AiApplication`/`AiApplicationBO.gatewayCorePrompt`、`AiApplicationMapper.xml`、`AiApplicationExecutor`（主路径，`platformType==2` 时取，为空回落 `prompt_config.core_prompt`）。

### T-11b　迁 prod 退费提示词到 `ai_application.gateway_core_prompt`
按 **`ai_application.number`** 逐应用写入（每应用一条）。内容取自 [`artifacts/dify-refund-prompts/`](artifacts/dify-refund-prompts/)；**按学部取对应文件**（根因/旅程/课程体验 两学部**同文**；**NPS 素养≠精品**；降退费两学部近乎相同）。

| 应用（ai_agent name） | ai_agent.number | ai_application.number | 提示词文件 |
|-|-|-|-|
| 退费根因分析(素养学部) | 261424983727715328 | 261425035474903040 | 素养退费根因.pre_prompt.txt |
| 退费根因分析(精品班学部) | 256995079971961856 | 256995936629163008 | 精品退费根因.pre_prompt.txt |
| 退费NPS分析(素养学部) | 261424755557579776 | 261424803504732160 | 素养课程NPS.pre_prompt.txt |
| 退费NPS分析(精品班学部) | 256995228385317888 | 256996044560210944 | 精品课程NPS.pre_prompt.txt |
| 退费旅程分析(素养学部) | 261425291830803456 | 261425336093323264 | 素养退费旅程.pre_prompt.txt |
| 退费旅程分析(精品班学部) | 256994902246699008 | 256995767298823168 | 精品退费旅程.pre_prompt.txt |
| 退费课程体验分析(素养学部) | 261425172233344000 | 261425205028651008 | 素养课程体验.pre_prompt.txt |
| 退费课程体验分析(精品班学部) | 256994989452607488 | 256995860148134912 | 精品课程体验.pre_prompt.txt |
| 降退费服务建议（素养学部） | 261424592068814848 | 261424650482886656 | 素养降退费工作流.nodes.txt |
| 降退费服务建议（精品班学部） | 256995156763347968 | 256995990719977472 | 精品降退费工作流.nodes.txt |

> 取 `ai_application.number`：`select ap.number from ees_data.ai_application ap where ap.ai_agent_number=<agent_num>`（prod 每 agent 恰 1 个 app）。
> **写入要求（关键）**：只写 `ai_application.gateway_core_prompt`，**`prompt_config.core_prompt` 不动**；**不走 `updatePromptConfig` 接口**（提示词不在 pc 上，无 afterProcessor 回传问题）。prod 只读连接 `user_dynamic_rw`（Apollo PROD `jdbc-mysql` namespace）。

### T-12　gps-ai prod 路由（工单）
2026-12-04 按 caller `gps-ai` 和完整 modelCode 核对两个环境：

| 用途 | modelCode | 测试 | 线上 |
|---|---|---|---|
| 续班 | `doubao-seed-2-0-lite-260428` | 正常，路由 37268 | 正常，路由 37274 |
| 精品根因、旅程、课程体验、NPS；素养根因、旅程、课程体验 | `deepseek-flash` | 正常，路由 37277 | 工单 6367 已创建，待审批 |
| 素养 NPS | `deepseek-v4-flash-0731` | 正常，路由 24983 | 正常，路由 33566 |

按 [13 个迁移场景测试记录](artifacts/comparison/nonkb-isolation-results.md) 的网关请求逐项复核，豆包覆盖画像、摘要、服务 SOP、高中分层、素养分层共 5 项，另外两个请求编码分别覆盖 7 项和 1 项。四个继续使用 Dify 的知识库应用暂缓迁移。

线上申请沿用测试路由 37277 的配置。历史工单 5547 对应另一模型编码 `deepseek-v4.1-flash-1017`。审批后在 [gps-ai 路由页](https://ai.baijia.com/ai-service/access/gps-ai/route?bussScene=gps%E5%9C%BA%E6%99%AF-AI%E5%BA%94%E7%94%A8%E5%BC%80%E5%8F%91) 选择线上环境，按完整编码 `deepseek-flash` 核验状态和路由 ID。也可用 llm-gateway-admin 的 `gateway_admin.py routes --env prod --caller gps-ai` 回读。

### T-13　代码发布
分支 `feature-xuban-dify-offline`（MR `!1796`，合 `release`）→ 发镜像。
> 顺序：**T-11a → T-11b → T-12 → T-13 → T-09**；否则发版后退费会缺提示词/路由。

### T-09　发正式 Apollo 配置（**代码上线后**才发）
当前 prod `ai.agent.accessor.override.map` = `{}`（全走老链路，零影响）。上线后改为下面 15 条并发布：
```json
{"256917438512284672":{"name":"用户画像","platformType":2,"model":"doubao-seed-2-0-lite-260428","params":{"response_format":{"type":"json_object"},"stop":[]}},"257085994022484992":{"name":"沟通摘要","platformType":2,"model":"doubao-seed-2-0-lite-260428","params":{"response_format":{"type":"json_object"},"stop":[]}},"256919048417231872":{"name":"服务SOP分析","platformType":2,"model":"doubao-seed-2-0-lite-260428","params":{"response_format":{"type":"json_object"},"stop":[]}},"263057785613229056":{"name":"续班分层原因分析-高中","platformType":2,"model":"doubao-seed-2-0-lite-260428","params":{"response_format":{"type":"json_object"},"stop":[]}},"263080101791455232":{"name":"续班分层原因分析-素养","platformType":2,"model":"doubao-seed-2-0-lite-260428","params":{"response_format":{"type":"json_object"},"stop":[]}},"261424983727715328":{"name":"退费根因分析(素养学部)","platformType":2,"model":"deepseek-flash","params":{"enable_thinking":true,"stop":[]}},"256995079971961856":{"name":"退费根因分析(精品班学部)","platformType":2,"model":"deepseek-flash","params":{"enable_thinking":true,"stop":[]}},"261424755557579776":{"name":"退费NPS分析(素养学部)","platformType":2,"model":"deepseek-flash","params":{"stop":[]}},"256995228385317888":{"name":"退费NPS分析(精品班学部)","platformType":2,"model":"deepseek-flash","params":{"stop":[]}},"261425291830803456":{"name":"退费旅程分析(素养学部)","platformType":2,"model":"deepseek-flash","params":{"enable_thinking":true,"stop":[]}},"256994902246699008":{"name":"退费旅程分析(精品班学部)","platformType":2,"model":"deepseek-flash","params":{"enable_thinking":true,"stop":[]}},"261425172233344000":{"name":"退费课程体验分析(素养学部)","platformType":2,"model":"deepseek-flash","params":{"stop":[]}},"256994989452607488":{"name":"退费课程体验分析(精品班学部)","platformType":2,"model":"deepseek-flash","params":{"stop":[]}},"261424592068814848":{"name":"降退费服务建议（素养学部）","platformType":2,"model":"deepseek-flash","params":{"enable_thinking":true,"stop":[]}},"256995156763347968":{"name":"降退费服务建议（精品班学部）","platformType":2,"model":"deepseek-flash","params":{"enable_thinking":true,"stop":[]}}}
```

### T-13b　发布后逐个复验 + 回填
用对比接口逐个 `compare`（见第 4 节），核对结构/关键字段；回填迁移表 tab（https://gaotuedu.feishu.cn/sheets/T9lhsNwL4hzovStIDVDcyy8znRf?sheet=Fn06qE ）与 [`tasks.md`](tasks.md)。

## 3. 坑（必看）
- **`沟通摘要-test`/`用户画像-test` 的 compare 必须传 `commTag`**（context 里，如 `0`），否则 claimer 不出数据 → 误判“不一致”。
- **退费 apps 的 compare**：数据走 `params[1]`（userQuery 传退费内容）。
- `aiApplicationName` 传 **ai_application 名**（如「生成沟通建议-高中」），不是 agent 名。
- 大 ID（clazzNumber/userId）传**字符串**，避免 JSON 精度截断。
- 网关响应框架 = 新链路是否生效：`event=litellm_proxy/...`（新）vs `message`（老 Dify）。
- 快速定位网关真实请求参数：litellm 日志在 **SLS**（`service=litellm`, `logType=app`, 按 traceId/`grep="Chat_completion request"`）。

## 4. 验证命令（对比接口，一次出两侧）
```bash
curl -sk -x "${AGENT_PROXY_URL:-http://127.0.0.1:8888}" \
  'https://test-fuwu.baijia.com/bgwApi/student-data/test/acl/compare/service' \
  -H 'content-type: application/json' -H 'traffic-env: test-gtbg-dev-1' -H 'identification: microLessonStudent' \
  --data-raw '{"serviceNameAndMethodName":"com.gaotu.student.data.domain.ai.manager.service.impl.AiApplicationTestServiceImpl#compareAiApplication","params":["沟通摘要-test","","test",{"clazzNumber":"585960582537144320","userId":"7658127801","commTag":0}]}'
```
（prod 复验把 host 换 prod、去掉 `traffic-env`）

## 5. 不在本次范围
- **`生成沟通建议-高中`（问题建议-高中 `256918735665808384`）/ `生成沟通建议-素养`（问题建议-素养 `256918818763359232`）——保留 Dify，不迁**。原因（给领导口径）：
  1. 这两个应用在 Dify 上是 **agent-chat + function_call 且绑定了 Dify 知识库（dataset）**；Dify 把知识库**注册成一个工具**交给模型，**由模型运行时自己发起检索**，Dify 做**向量检索 + rerank**，再把命中的话术片段**回灌**给模型。**知识不在提示词里，而在「运行时检索」这一步**。
  2. 我们迁移的目标链路（公司 LLM 网关）是**标准单次 chat completion**：只发 `system`（指令）+ `user`（数据），**没有工具/检索能力** → 直接切会**丢掉知识库检索**、答案不再基于话术库，**属有损替换**，不能做。
  3. 对比其余 15 个应用：无知识库（`tools` 全空、无 dataset），提示词可完整搬到 student-data，**历史结构对比不构成无损证据，生产工作流的前置检索须另核对**。差别就在**知识库**。
  4. **不是完全没法做**：这两个知识库其实是 **Teable 结构化话术表**（高中 ~10.4 万字 / 素养 ~4.8K 字，字段：问题类型/适用课程/标准回复/评分标准…），student-data 已有 `TableApiDataHolder` 取数能力，可「先判问题类型+课程 → 从 Teable 取话术 → 拼进 prompt」等价复刻（不需向量库）——但**属额外开发、须单独立项，本期未做**。
  - **结论：本期 15 个切网关、这 2 个留 Dify，故 Dify 在这 2 个应用上暂不能完全下线**。评估明细见 [`artifacts/dify-kb-eval.md`](artifacts/dify-kb-eval.md)。
- `我家子涵最近学的怎么样`（Dify「二讲回复」；归属待定）
- ~~退费「素养/精品班」共用同一 `prompt_config` 的应用~~ —— **已由「改挂 `ai_application`（应用级）」解决**（2026-10-28）。

## 原需求与调用次数复核（2026-11-23）

原始17个生产应用，问题建议高中/素养与降退费精品/素养共4个明确保留Dify，本轮目标13个不变。本轮TEST10样本不是生产10/15/17项通过。9个旧/新各单次；仅TEST通用降退费旧2次、新1次，已核实它绑定【废弃】agent-chat。

生产精品/素养降退费目标为已发布advanced-chat：代码提取→知识检索→单LLM生成。不是两轮LLM；仍需迁移前置检索与context注入。撤回此前把TEST废弃两轮外推生产的口径；生产检索缺口依据已发布图而非TEST两轮。重试/compare双路/不同阶段不算内部多轮。

可支持TEST单次替换试验：画像、摘要、SOP V2、修正后的分层、课程体验、NPS本模板、修正后的素养服务建议本模板。根因弱样本与旅程指令差异不能列业务验收通过。生产学部与流程准入未全验，尤其素养TEST一次不代表生产可去掉检索。

详见[调用次数与证据](artifacts/expanded-scope/call-count-evidence.md)、[原材料对照](artifacts/expanded-renewal/source-scope.md)、[生产与废弃绑定](artifacts/expanded-refund/deprecated-binding.md)。本次未改路由/代码/生产；知识库保留决定已落实，未建设替代检索。
