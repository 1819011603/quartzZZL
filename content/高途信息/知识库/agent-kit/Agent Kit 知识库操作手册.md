# Agent Kit 知识库操作手册

从一份飞书 Wiki 到业务可用的知识库，需要完成两次授权。同步机器人读取飞书原文，业务 Agent 使用自己的身份检索已启用的库。建库、同步、启用和服务检索各有独立的验收结果。[知识库控制台](https://ai.baijia.com/agent-kit/knowledge) · [平台建库指南](https://gaotuedu.feishu.cn/wiki/Ix7GwV72KiaGXckyRD2cZHxxnUg)

## 从飞书原文到启用

1. **准备来源。** 在飞书个人空间或团队空间中确认要同步的 Wiki 节点。用单篇节点链接可以限定该篇及其子文档的范围。不同学部要分别检索时，各用一个节点。记录原文条数，方便同步后抽查。
2. **给同步机器人授权。** 按平台指南给 KnowledgeHelper 开通对应来源的协作权限。若建库返回 `4030` 并提示“机器人无该飞书知识库的访问权限”，检查机器人对所填节点的权限，再用原链接重试。负责人自己能打开文档，只验证了个人权限。
3. **创建库。** 打开控制台 →「我的知识库」→「新建知识库」。填写唯一库标识 `kbId`、显示名、Wiki 地址和负责人域账号，按使用范围选择可见性。库标识创建后固定。续班对比库选择「私有」。创建成功后在列表核对名称和 ID。
4. **手动同步。** 打开库详情 →「立即同步」，查看「同步记录」。首次建库后如果显示「建库中」、文档数为 0、任务列表为空，就在这里触发首次同步。已有任务运行时，跟踪原任务；部分成功时，到失败文档列表检查原因。
5. **启用并复核。** 首次同步成功、状态变为「就绪待启用」后，点击「启用」或「上线」。回到列表确认「已启用」，再在「内容浏览」中核对来源文档。续班每库只有一份 Wiki，所以显示 1 篇符合预期；话术条数要到正文里核对。后续修改了原文，可再次「立即同步」。

## 绑定 Agent 并试查

在「Agent 管理」选中业务实际使用的 Agent，在「知识库」页签勾选目标库并保存。也可在知识库控制台的「Agent 绑定」核对绑定关系。自建服务用该 Agent 的知识库令牌，按环境放入服务端凭据配置。使用个人登录态试查只能验证个人可见范围。[Agent Kit 检索接入指南](https://gaotuedu.feishu.cn/wiki/GNH5wAoOEi6G7Pkui20cs2tZnVd)

**终端验证。** 从公司 CLI Hub 安装 `ovkb`。机器身份通过 `QINGZHOU_AGENT_PRIVATE_TOKEN` 注入令牌，再执行以下命令。取同一条命中的 URI 读正文，核对它是否属于预期库，以及正文是否包含所需话术。测试身份需配套使用测试检索服务地址。[CLI 安装入口](https://tech.baijia.com/ai-service/cli-hub/19)

```sh
ovkb find "课程时间和校内作业冲突" --limit 4
ovkb read "<上一步返回的 URI>"
```

**服务调用。** student-data 使用请求头 `x-invoke-private-token`。先调用 `POST /ai-knowledge/agent/env/retrieve/find`，在请求体中显式传 `targetUris`，使同一服务身份可以按请求只查一个已授权库。业务码为 0 且返回命中后，对每个文本命中按原顺序调用 `GET /ai-knowledge/agent/env/retrieve/read?uri=...`，将 URI 作为查询参数编码。该 read 接口的 `data` 是正文。[检索接口源码](https://git.baijia.com/GHArch/arch-ai-knowledge/-/blob/c3eb2d9/arch-ai-knowledge-service/src/main/java/com/gaotu/knowledge/controller/RetrieveController.java)

```json
{
  "query": "课程时间和校内作业冲突",
  "targetUris": ["viking://resources/renewal-hs-comm"],
  "limit": 4
}
```

## 续班实例与故障定位

| 业务库 | Agent Kit kbId | 飞书来源 |
|---|---|---|
| 高中沟通建议 | `renewal-hs-comm` | [高中话术，110 段](https://gaotuedu.feishu.cn/wiki/JSs3wbCABiTN5qk9u8mczeyhn0g) |
| 素养沟通建议 | `renewal-sy-comm` | [素养话术，6 段](https://gaotuedu.feishu.cn/wiki/Pbx8wxnKGidbiEkNuTXcv1d0nuf) |
| 精品、素养降退费服务建议共用 | `renewal-refund` | [降退费话术，69 段](https://gaotuedu.feishu.cn/wiki/Y9j6wQ7DUi2nJmkbz9WcvaAtnKh) |

| 现象 | 下一步 |
|---|---|
| 创建成功后长时间 0 篇，且无同步记录 | 在详情页手动触发首次同步。 |
| 同步成功但状态为「就绪待启用」 | 点击启用，重新读取库状态。 |
| 服务检索返回无权限 | 核对调用环境、令牌所属 Agent 及其绑定的 kbId。建库时的机器人授权与此处的服务授权分别检查。 |
| find 业务码 0、命中为空 | 记录 query 和 targetUris，在「内容浏览」确认文档已同步。使用一条已知存在的话术试查；有命中再验证 read 正文。 |
| TEST 桥返回 incomplete | 查看 dify、agentKit 两侧的 ok、errorType 和 elapsedMs。若本地配置校验失败，先核对 Apollo 已发布值。 |

## TEST 服务身份与 Apollo 配置

1. 新建服务身份时，从「ClaudeCode Agent → 管理Agent → 我的专家 → 新增专家」进入表单，填写名称、英文标识、描述和自定义系统提示词，设置管理员与可见性后点击「创建专家」。本次创建的「续班话术知识库联调」标识为 `student-data-renewal-kb-test`，管理员为张泽灵，关闭公开使用与广场展示。在「知识库」页签绑定高中沟通、素养沟通、降退费服务建议三个私有库并保存。使用同一个 Agent 身份，检索时通过 `targetUris` 指定其中一个库。
2. 在控制台取得该 Agent 的接入令牌，通过凭据管理流程配置到 TEST 的 `ai.knowledge.agent-kit.private-token`。CLI 验证时通过 `QINGZHOU_AGENT_PRIVATE_TOKEN` 注入同一身份。未设置该变量时，CLI 可以回落到当前用户的 cas-cli 登录态。联调测试平台服务时用 `OVKB_PROXY_HOST` 指定对应环境入口。[检索接入指南](https://gaotuedu.feishu.cn/wiki/GNH5wAoOEi6G7Pkui20cs2tZnVd)
3. 在 Apollo 选择 `student-data / TEST / default / application`，核对以下配置并检查发布差异。发布后回读生效值，再在 `test-gtbg-dev-1` 调用下文的对比方法。手动对比可以在业务路由保持 `dify` 时执行。[TEST Apollo](https://apollo-portal.baijia.com/config.html#/appid=student-data&env=TEST&cluster=default)

| Apollo key | 续班 TEST 桥调用使用的配置 | 上次联调记录（2026-12-09） |
|---|---|---|
| `ai.knowledge.agent-kit.base-url` | `https://ai.baijia.com/backend-api`，对应三个私有库实际建立的平台 | 已发布并回读 |
| `ai.knowledge.agent-kit.dataset-map` | 下方 JSON，键为 TEST 应用实际使用的 Dify dataset ID | 已发布并回读 |
| `ai.knowledge.agent-kit.private-token` | 绑定这三个库的业务 Agent 令牌 | 已配置并通过服务身份验证 |
| `ai.knowledge.retrieve.mode` | `diff` 启用业务异步对比，`agent-kit` 切换检索，`dify` 回退 | `diff` 已发布并回读 |

```json
{
  "e42bd3a1-5d29-4a22-81b2-2769f6f313a6": "renewal-hs-comm",
  "ec8576d1-6c9f-4533-b4c3-306659b84e7a": "renewal-sy-comm",
  "0105aec9-ef88-4a45-8f4a-fb1b5a3f12ce": "renewal-refund"
}
```

## student-data 双路对比

TEST 的 `compareKnowledgeRetrieval` 可以直接用同一检索词核对两侧正文，无需切换业务路由。示例用降退费库，沟通建议改用相应的 Dify dataset ID 和 `communication`。

```json
{
  "serviceNameAndMethodName": "com.gaotu.student.data.domain.ai.business.fulfillProblem.service.DifyDatasetRetriever#compareKnowledgeRetrieval",
  "params": ["0105aec9-ef88-4a45-8f4a-fb1b5a3f12ce", "答疑反馈慢", "refund"]
}
```

两侧都成功时，`status=equal` 表示逐段正文与顺序都相同，`different` 时按 `diff[].rank` 对照两侧原文。单侧失败时返回 `incomplete`，成功侧仍保留结果。Apollo 中 `ai.knowledge.retrieve.mode` 支持 `dify`、`diff`（业务返回 Dify，后台异步对比）、`agent-kit`。调用 Agent Kit 还需要配置 `ai.knowledge.agent-kit.base-url`、`dataset-map` 和 `private-token`，后三项共用 `ai.knowledge.agent-kit.` 前缀。[续班替换方案](https://gaotuedu.feishu.cn/docx/KVGCdmDBBo9qErxaOBEcHVbTn8g)

**2026-12-09 验证记录。** 三个私有库均已手动同步并启用，每库 1 篇文档。测试泳道的桥已调通，服务身份绑定三个库后重新对比，两侧调用均成功。用“课程时间和校内作业冲突”查询高中、素养库，Dify 各 4 段，Agent Kit 各 0 段。用“答疑反馈慢”查询降退费库，两侧各 4 段，按排名比较的结果有差异。TEST 当前启用 diff。
