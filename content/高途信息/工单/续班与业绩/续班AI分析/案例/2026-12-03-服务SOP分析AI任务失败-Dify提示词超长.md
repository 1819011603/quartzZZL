# 服务SOP分析AI任务全部失败——Dify 提示词拼接后超出豆包输入限制

## 检索信息

- 状态：待处理
- 关键词：服务SOP分析,AI任务失败,Dify,提示词超长
- 关键 ID：application=256919189386740736；agent=256919048417231872
- 记录日期：2026-12-03

## 反馈信息

- 来源：原记录中的生产告警与排查结果，详见下方现象与关键证据。

## 现象

告警：`student-data` prod，1 分钟内出现超过 3 条异常日志，报 `AI应用任务所有重试都失败`。

```
AiApplicationExecutor:465 — AI应用任务所有重试都失败，
  调用句柄: 296953282391194624, 应用编号: 256919189386740736, 重试次数: 2
```

13:49-13:52 三分钟内 6 次失败，同应用 92 次成功（失败率约 6%）。

## 结论

**应用**：服务SOP分析（`number=256919189386740736`，agent `256919048417231872`，`platform_type=1` Dify 老链路）

**链路**：student-data → dify-open.baijia.com → litellm → 豆包 Seed 2.0 Lite（doubao-seed-2-0-lite-260428）

**错误**：litellm 返回 400
```
Total tokens of multi-modal content and text exceed max message tokens
```

豆包 Seed 2.0 Lite 上下文窗口 256K，但单次请求输入有更严格限制。

**直接原因**：
- 业务侧 `user_query` 只有 **4594 字节**（SOP 服务节点 JSON）
- Dify workflow 把 user_query + 系统提示词 + 额外数据拼接成 **1.1-1.7 MB** 发给模型（250-380 倍膨胀）
- 6 次失败调用的 `actual_query` 长度：1,759,074 / 1,160,878 / 1,637,352 字节不等（同一输入拼出不同大小，说明系统提示词里动态注入了学员/班级信息）
- litellm 重试 2 次仍失败，`doubao-seed-2-0-lite-260428` 无 fallback 配置

**Dify 应用配置**（`app-24zd0Lp1Xt5wbBaEQvDDDKyY`）：
- 模型：Doubao-Seed-2.0-lite 260428  
- 知识库：页面显示无配置  
- 代码侧 `DifyAgentAccessHelper`：每次调用 `conversation_id=null`（新会话），**无历史累积**，膨胀全部来自系统提示词动态拼接

## 当前状态与处置

原记录已定位根因，列出的配置优化/fallback/切网关均为建议，没有已实施及验证记录。

### 原处置记录与建议

1. **治标（Dify 配置）**：进 Dify 后台调整系统提示词，压缩动态注入内容，或限制拼接数据量
2. **治本（litellm fallback）**：给 `doubao-seed-2-0-lite-260428` 配置 fallback 模型，超长时自动切到更大输入限制的模型
3. **切网关**：给该 agent 加 `override.map` 切到 LLM 网关（需先准备好 `gateway_core_prompt`）

## 关键证据

以下保留原记录的标识与证据；本次仅规范文档格式，未重新查询线上。

| 字段 | 值 |
|---|---|
| application number | 256919189386740736 |
| agent number | 256919048417231872 |
| Dify app key | app-24zd0Lp1Xt5wbBaEQvDDDKyY |
| 失败 entry_key 样本 | 296953139451442176、296953282391194624 等 |
| 模型 | doubao-seed-2-0-lite-260428 |

## 涉及系统

- student-data、Dify、litellm、豆包模型
