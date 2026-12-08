---
title: 秋季续班问题优化
aliases: []
status: 开发中
owner: zhangzeling
branches:
  - student-data:feature-renewal-autumn-optimization
  - product-server:feature-renewal-autumn-optimization
  - student-data:feature-renewal-studying-subject-consistency-r
  - student-center:feature-renewal-autumn-optimization
  - performance-attribution:feature-renewal-autumn-optimization
updated: 2026-12-08
tags: [需求]
---
# 秋季续班问题优化

## 需求摘要
2026-11-30 起范围以两份 PRD 为准：【PRD】续班高优问题（1 在读科目、2 主讲/班主任、3 删除计划解绑、5 批量绑定校验；第 4 条已划掉）与【PRD】可续和判单回溯转交业务操作。序号 44 问卷不同步先不做，52 不在 PRD 内。技术方案见 [技术方案.md](技术方案.md)。

## 现在什么情况
| 阶段 | 开发中（4 项 TEST 已验证待上线，1 项待联调，1 项待合 release） |
|---|---|
| 进度 | 详见下方逐项状态 |

**2026-12-07 快照。** 本轮范围 9 项里，65、49、3/4 已在 test-eco-2 完成真实验收但均未合 release；6 已开发未部署联调；17 在独立分支未合；68 确认无需改码；44、52、25 已按所有者决定取消。另有 student-center 问卷提交数改读 ES（52c56b9da）一并完成 TEST 验证。

- **65 小班退课后仍显示在读**：student-data `b53b2e273`（分支 feature-renewal-autumn-optimization），test-eco-2 完成同维度剩余在读、最后退出、重复退出消费者到 ES 验证，数据已清理；不含上游退课发 MQ。**未合 release、未上线。**
- **49 批量导入前置课程跨计划重复**：product-server `1c4813239`，test-eco-2 完成合法导入、删除、混合冲突、全部冲突、同计划重导 5/5 真实 Excel 验收，计划 DB 与课程关系回读无重复写入；测试数据与 Pod 工件已清理。**未合 release、未上线。**
- **3/4 可续回溯 / 业绩回溯转业务操作**：performance-attribution 分支 feature-renewal-autumn-optimization（原 feature-renewal-backtrack-approval，HEAD `d94e1dc6c`，16 个提交未合 release）。TEST 已配两个百川流程编码与免鉴权回调，订单入口（单 221）与班级入口（单 244）实单通过验收，驳回（245）、撤回（246）路径与附件下载复验均通过。审批详情「申请事项/申请详情」两行由百川模板实现（静态文本 + 绑定 `upload_file` 列），已在待办核对，不改业务代码（技术方案 5.4）。**生产 Apollo、百川 PROD 流程/回调地址、门神权限、邮件与筛选已在 TEST 补验；业绩回溯未验证。**
- **6 删除计划未解绑问卷**：product-server `1599199c8`（分支 HEAD），pipeline 1386276 已部署 test-eco-2；实单删除计划后 13 类对象逐项回读通过，`questionnaire_record` 保留、无关课程关系未误删。**待合 release。**
- **17 在读科目联报并发少算**：student-data `99fe4afaa`（feature-renewal-studying-subject-consistency-r，MR !1835），**未合 release**。
- **68 主讲与班主任学员状态不一致**：确认调课/转辅导班 + 权限口径所致，属正常，不改代码。
- **44 / 52 / 25**：按所有者决定本轮不做或已取消，仅保留既有证据。

无生产写。旧编排 24313 停止使用但未删除；新编排 24736（需测）仍在。详情见 verify.md 与 coverage.md。

## 已定共识
- 已提交、已合入、已发布、配置已启用、存量已修复分别核对。
- 删除计划的关系删除口径按技术方案 3.3：只删 `course_relation_map` 中「本计划前置课程作为前置、relation_type=1」的续报关系；不删这些课程作为后置的关系、不删推荐关系（relation_type=0）、不动其他计划。现行 PRD 已不要求保留课程侧单独配置。
- 本期不把824f7a的其他问题纳入；cart去重修复属于序号69，不在本期9项内。

## 下一步
1. **合 release 排队（代码已就绪，base 已合回）**：2026-12-08 四个仓库均把 `origin/release` 合回功能分支并推送，编译通过：performance-attribution `8e96400d0`、student-data `995443109`、student-center `f9a63fda5`、product-server `947078134`（分支统一 `feature-renewal-autumn-optimization`）。**push 到 release 仍需明确授权**。上线后逐项回读。
2. **6 已完成 TEST 联调**：`1599199c8` 已部署 test-eco-2 并实单验证（详见 verify.md 2026-12-07）。剩余：合 release；前端二次确认弹窗与删后列表展示另行验证。
3. **3/4 生产化**：PROD Apollo 配两个流程编码与 callBackUrl；百川 PROD 建流程/接口（结束回调走生产免鉴权域名）；提供页面 tag 值，永诗负责线上配置；业绩回溯（backType=1）单独验证。
4. **3/4 产品确认项**（见下节）拿到结论后收敛实现。
5. 68：不改代码；44/52/25 保持取消。

## 待确认
- 3/4 需产品确认（详见飞书技术方案「待确认与待办」）：可续回溯审批期间是否互斥；部分行校验失败是部分提交还是整份退回；驳回后能否原单重发；班级/业绩回溯审批申请人（当前=上传人）；审批人是否看明细。
- 业绩回溯：本期不做；后续是否纳入、接口是否与班级可续回溯分开、是否接审批，待产品确认。
- 3/4 外部依赖：百川两个流程编码 **TEST 已取得**（订单 `key74237285874008576`、班级 `key74237268032749568`），PROD 待申请；新页面 tag 值待交付，永诗负责线上配置。订单回溯现有 tag 已确认 `gaotu_judge_Order_Backtracking`；速搭「可续回溯」「业绩回溯」两页现状都调 `/performance/management/snowball/back/{list,upload,create,trigger}`，靠 backType 区分（2 可续 / 1 判单）；文档按业务分开列出。
- 可续回溯两个入口的结果附件邮件、状态多选和班级成功文案已部署 TEST。发送与筛选证据见 verify.md。业绩回溯另行确认。

## 导航
- [逐项核查与验收](coverage.md)
- [执行任务](tasks.md)
- [证据入口](links.md)
- [决策记录](changelog.md)

- [本批验证与部署](verify.md)
- [技术方案](技术方案.md)（飞书：https://gaotuedu.feishu.cn/docx/CN99dYPjSolrBhxSwhLcfj1LnLc ，暂在个人知识库）
