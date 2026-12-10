# Agent Kit 知识库操作手册

从一份飞书 Wiki 到业务可用的知识库，需要完成两次授权。同步机器人读取飞书原文，业务 Agent 使用自己的身份检索已启用的库。建库、同步、启用和服务检索各有独立的验收结果。[知识库控制台](https://ai.baijia.com/agent-kit/knowledge) · [平台建库指南](https://gaotuedu.feishu.cn/wiki/Ix7GwV72KiaGXckyRD2cZHxxnUg)

## 从飞书原文到启用

1. **准备来源。** 在飞书个人空间或团队空间中确认要同步的 Wiki 节点。用单篇节点链接可以限定该篇及其子文档的范围。不同学部要分别检索时，各用一个节点。记录原文条数，方便同步后抽查。
2. **给同步机器人授权。** 按平台指南给 KnowledgeHelper 开通对应来源的协作权限。若建库返回 `4030` 并提示“机器人无该飞书知识库的访问权限”，检查机器人对所填节点的权限，再用原链接重试。负责人自己能打开文档，只验证了个人权限。
3. **创建库。** 自动建库统一使用本机命令 `~/.local/bin/agent-kit-kb-create < 建库请求.json`。显式填写负责人域账号 `owner`；缺失或去掉空白后为空，命令会在发送请求前退出。页面建库也须核实负责人后再提交。 打开控制台 →「我的知识库」→「新建知识库」。填写唯一库标识 `kbId`、显示名、Wiki 地址和负责人域账号，按使用范围选择可见性。库标识创建后固定。续班对比库选择「私有」。创建成功后在列表核对名称和 ID。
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

## 同步成功但检索为空时，怎样核对向量

2026-12-09 在同一服务身份、同一 TEST 泳道下复测。下表中的“正文分片”是 OpenViking 导入生成的 Markdown 正文文件，每个库的来源都是一份飞书文档。向量数按每个文件的完整 URI 单独查询，再按库汇总。

| 业务库 | 有向量的正文分片 / 全部分片 | OpenViking 直接检索命中 | 桥调用 Dify / Agent Kit | TEST 复测 traceId |
|---|---:|---:|---:|---|
| 高中沟通建议 | 0 / 38 | 0 | 4 / 0 | `aa81e065-cc34-41b4-8e85-5ad9a03fb06b.0.3` |
| 素养沟通建议 | 0 / 2 | 0 | 4 / 0 | `c4f33b02-f890-4d7b-8f70-2ed88d8ae199.0.3` |
| 降退费服务建议 | 9 / 9 | 4 | 4 / 4 | `39cec4aa-0cfa-4848-92c7-f2fabbec4d63.0.3` |

两个沟通库使用“课程时间和校内作业冲突”，降退费库使用“答疑反馈慢”。素养库能直接读到含“与其他安排时间冲突”的原文，用库内原句检索仍为零。降退费库虽有 4 个命中，Agent Kit 的正文分片可以包含多条话术，逐排名正文仍有差异。

### 为什么页面已经显示同步成功

同步服务使用 `ov add-resource` 异步提交导入，随后通过 `stat` 确认目标已写入。代码注释说明，这个设计用于规避等待 overview 生成时发生的超时。素养库的同步日志记录了 1 篇导入成功，正文也可以读取。向量由后台任务生成，还需独立验证。已确认两个沟通库的正文缺少向量；任务是未提交、仍排队还是执行失败，仍需该 URI 的任务记录才能判定。检查时全局 Semantic-Nodes 队列积压 62,741 项，该数字只描述当时整个服务的负载。[公司导入实现](https://git.baijia.com/GHArch/arch-ai-knowledge/-/blob/c3eb2d9/arch-ai-knowledge-service/src/main/java/com/gaotu/knowledge/client/OpenVikingClient.java#L421)

### 定向补索引与验收

OpenViking v0.4.9 的 `vectors_only` 支持以单个知识库的资源目录为目标，递归处理目录下已有文件。下列命令可分别重建素养库和高中库的向量索引。2026-12-09 已核对 CLI 与源码，实际执行账号的重建权限及执行效果待验证。[OpenViking v0.4.9 资源索引实现](https://github.com/volcengine/OpenViking/blob/v0.4.9/openviking/service/reindex_executor.py#L512-L710)

1. 从目标库列出正文文件，选取一个文件 URI，用 `read` 确认正文可读。按每个正文 URI 查询向量记录数，并记录同一检索词在引擎与 TEST 桥的结果。这组数据用于修复前后对照。
2. 对已确认缺向量的库，可由有索引维护权限的运维身份运行下列命令。当前环境的 OpenViking v0.4.9 CLI 已确认支持 `vectors_only`。先对较小的素养库执行，验证有效后再处理高中库。以下为待执行的修复命令。

   ```sh
   ov reindex viking://resources/renewal-sy-comm --mode vectors_only --wait true
   ov reindex viking://resources/renewal-hs-comm --mode vectors_only --wait true
   ```

3. 保存任务结果，并按同一批 URI 复点。若正文分片未变化，素养应覆盖 2/2、高中应覆盖 38/38。对仍为零的分片，用任务 ID、URI 和执行时间查索引任务的错误与队列状态。
4. 通过上文 `compareKnowledgeRetrieval` 用原查询复测，检查两侧 `ok`、`chunks` 与逐排名 `diff`。有向量后还需核对返回的话术是否适用于同一业务问题，再决定是否切换应用路由。
