---
title: 秋季续班问题优化
aliases: []
status: 开发中
owner: zhangzeling
branches:
  - student-data:feature-renewal-autumn-optimization
  - student-data:feature-renewal-studying-subject-consistency-r
  - student-center:feature-renewal-autumn-optimization
  - product-server:feature-renewal-autumn-optimization
  - performance-attribution:feature-renewal-autumn-optimization
  - fe:feature-clazz-renewal-recall
updated: 2026-12-09
tags: [需求]
---
# 秋季续班问题优化

## 需求摘要

范围以两份 PRD 为准（2026-12-09 重读）：

- [【PRD】续班高优问题](https://gaotuedu.feishu.cn/wiki/Z17Xw1yVeiDreMke9pHcxQ71nsb)（revision 223）：第 1 条在读科目、第 2 条主讲/班主任状态、第 3 条删除计划解绑、第 5 条批量绑定校验；第 4 条原文已划掉。
- [【PRD】可续和判单回溯转交业务操作](https://gaotuedu.feishu.cn/wiki/NWCpwtwQfiuMuQktdY7cn2gUndg)（revision 687）：订单可续回溯、班级可续回溯、业绩回溯。

序号 44 问卷不同步、52 退费重报分母不在两份 PRD 内；业绩回溯按用户 2026-12-09 确认本期不做。班级可续回溯页面为云帆 `/ark/app-yunfan/clazzRecall`。技术方案见 [技术方案.md](技术方案.md)。

## 当前状态与卡点

| | |
|---|---|
| 阶段 | 开发中：代码与 TEST 验收大部分完成，全部待合 release/上线；前端与生产配置未闭环 |
| 进度 | T 3/11 · R 0/0 · C 0/0；Q 21 项（本期做 19）：已完成 4 / 进行中 13 / 未开始 0 / 阻塞 2 / 不做 2 |
| 部署泳道 | test-eco-2（发布计划 24736：8 个后端服务 + 2 个前端服务，尚未进入上线流程） |
| 当前卡点 | release 合入授权；PROD Apollo/百川；外部依赖：前端弹窗、门神 tag |
| 最近更新 | 2026-12-09：重读两份 PRD、复核四仓库 release 包含关系、PROD Apollo 与发布计划门禁，按 Q-/E 编号重整本文 |

**2026-12-09 快照。** 四个后端仓库的功能分支都已包含各自修复，并在 2026-12-08 把 `origin/release` 合回（student-data `995443109`、student-center `f9a63fda5`、product-server `947078134`、performance-attribution `8e96400d0`），但 **release 分支均不包含任何修复提交**（逐提交 `git merge-base --is-ancestor` 全部 NO）。发布计划 24736 仍 step=0：后端准入覆盖率 66.0% 已过，`USER_CASE` 0%、`ESAI_CR` 0% 未过，准出未执行。PROD Apollo/application 四个审批配置均未配，TEST 已配。

- **PRD1-1 在读科目（17/65）**：65 `b53b2e273` TEST 三场景通过；17 `99fe4afaa` 锁模拟验证，真实 ES 未验；**未合 release**。
- **PRD1-2 主讲/班主任（68）**：确认调课/转辅导班 + 权限口径所致，属正常，不改代码。
- **PRD1-3 删除计划（6）**：`1599199c8`+`ff901246f` TEST 实单与造数逐项回读通过；**未合 release**；二次确认弹窗与删后列表未验（前端）。
- **PRD1-5 批量绑定（49）**：`1c4813239` TEST 五场景真实 Excel 通过；PRD rev223 图注新增的「弹窗展示成功/失败数量」未验，邮件仅验发送分支；**未合 release**。
- **PRD2 订单/班级可续回溯（3）**：TEST 订单 221、班级 244、驳回 245、撤回 246、附件 SHA-256、状态多选筛选、汇总邮件发送日志、免审批白名单、审批详情模板均已验；2026-12-09 班级 260 走通「审批中→审批通过→处理成功」并开箱核对结果附件；**未合 release**；订单侧收件箱/附件未核；PROD 配置与门神 tag 未做。
- **PRD2 业绩回溯（4）**：用户 2026-12-09 确认**本期不做**；backType=1 未实单。
- **小班统计问卷改读 ES**：student-center `52c56b9da`，TEST 51 用例新旧 0 差异；PROD 前需存量回溯；未合 release。
- **25 / 44 / 52**：25 随 PRD 划掉；44、52 不在 PRD，已取消。

无生产写。

## 需求条目与覆盖

- **要解决的问题**：秋季续班服务在读科目/学员状态不准、删除续班计划留脏绑定、批量绑定前置课程跨计划冲突；绩效回溯由产研手工执行，需转交业务并接百川审批。
- **给谁用**：学生运营、绩效运营、续班班主任与主讲；报告读者据此判断能否上线、还缺哪些验收和外部配置。
- **判定做完的标准**：release 上线后，PRD 所列字段、删除级联、批量绑定校验、两个可续回溯入口及状态/邮件/权限在 PROD 可观察结果符合 PRD；业绩回溯按产品最终范围判定。

| # | 来源 | 条目（原文要点） | 本期 | 落点 / 不做的理由 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| Q-1 | PRD1 §1 | 大班续班服务 12 个在读科目/科目数字段准确（在读、系列课同年级、专题课同年级、小班在读、续班、续班扩科及各自同年级） | 做 | 65 退最后小班清空 + 17 联报并发串行重算；student-data 分支 | E2,E3 | 进行中 |
| Q-2 | PRD1 §1 | 小班续班服务 7 个在读科目/科目数字段准确（小班/大班在读及数量、大小班扩科、小班/大班续班） | 做 | 同一重算链路，随 Q-1 修复 | E2,E3 | 进行中 |
| Q-3 | PRD1 §2 | 小班续班服务中，主讲与班主任看到的学员状态一致 | 做 | 不改代码：状态按「班级×学员」存一份；差异来自权限口径、调课多条记录、班级下拉截断，2026-11-30 已确认属正常 | E11 | 已完成 |
| Q-4 | PRD1 §3.1 | 删除计划时删除：前后置课程及续班/预报名关系、问卷全部配置、预报名全部配置、正式续班推荐等 | 做 | product-server 级联软删；按已定共识只删本计划前置作为前置的续报关系，保留 `questionnaire_record` | E4 | 进行中 |
| Q-5 | PRD1 §3.2 | 删除计划二次确认弹窗改为新文案（含 4 条删除项） | 做 | 前端团队承接；用户 2026-12-09 确认不在本人范围，承接人与排期未提供 | E15 | 阻塞 |
| Q-6 | PRD1 §5 | 批量绑定前置课程校验跨计划已存在，冲突行失败；文案「一个课程只能在一个续班计划里做为前置课程」 | 做 | `1c4813239` 校验 + `1599199c8` 文案；TEST 五场景通过 | E5 | 进行中 |
| Q-7 | PRD1 §5 图注 | 批量绑定提交后页面弹窗展示成功/失败条目数量；存在逐行失败时向操作人绑定邮箱发送结果明细 | 做 | 后端邮件发送分支 TEST 日志已出现；前端弹窗由前端团队承接（不在本人范围）；收件箱与附件未核 | E5,E16 | 进行中 |
| Q-8 | PRD1 §4（原文划线） | 续班过程报表按三级部门统计，无续班班级或无锁可续时分母为 0 | 不做 | PRD rev223 原文已划掉；确认依据为产品侧 PRD 修订 | E12 | 不做 |
| Q-9 | PRD2 订单 | 订单可续回溯上传校验后对接百川审批，审批通过自动回溯；1 文件 1 审批流 | 做 | performance-attribution；TEST 订单 221 实单通过 | E7 | 进行中 |
| Q-10 | PRD2 订单 | 状态流转：审批中、审批不通过（驳回/终止/撤回）、处理中、处理成功、处理失败 | 做 | TEST 221/245/246 覆盖通过、驳回、撤回 | E7 | 进行中 |
| Q-11 | PRD2 订单 | 回溯状态筛选，多选，默认空 | 做 | TEST `statusCodes=[2,3]`、`[]`、`[999]` 已验证 | E8 | 进行中 |
| Q-12 | PRD2 订单 | 同操作人存在审批中/处理中任务时禁止再次上传；审批不通过/处理失败可再次触发并重新走审批 | 做 | TEST 242 拦截通过；订单重新上传生成新审批，原单重试口径按代码核对 | E7,E8 | 进行中 |
| Q-13 | PRD2 订单 | 处理完向操作人发结果邮件，附件含订单编号/可续截止时间/状态/失败原因，指定文案 | 做 | 记录 229 结果邮件已收到并开箱核对：附件 `订单可续回溯结果-11515997.xlsx`，四列 订单编号/可续截止时间/回溯状态/失败原因；有效行 `398961263402025735 / 2030-10-29 21:05:55 / 处理成功`，无效行 `398961263402029999 / 处理失败 / 订单号不正确` | E8,E23 | 已完成 |
| Q-14 | PRD2 订单 | 沿用现有权限 tag（`gaotu_judge_Order_Backtracking`） | 做 | tag 已确认，订单入口继续沿用 | E9 | 已完成 |
| Q-15 | PRD2 班级 | 班级可续回溯从速搭完整迁到 OES-绩效参数，点击触发后对接百川审批，审批通过自动回溯 | 做 | 页面为云帆 `/ark/app-yunfan/clazzRecall`（TEST `test-mi.gaotu100.com`）；后端上传/建单/触发已用 zhangzeling 登录态直连通过（记录 260 → 审批中）；浏览器已加载 `feature-clazz-renewal-recall` 构建，但 OES「绩效参数」菜单无入口、直连仍跳任务中心；PROD 页面与门神 tag 未验 | E7,E8,E18,E19 | 进行中 |
| Q-16 | PRD2 班级 | 班级状态流转（待处理→审批中→…）及状态多选筛选，成功文案「处理成功」 | 做 | TEST 244/245/246/248-253 已验；2026-12-09 新建 260 触发后待处理→审批中 | E7,E8,E19 | 进行中 |
| Q-17 | PRD2 班级 | 同操作人存在审批中/处理中任务时禁止再次触发；处理失败/审批不通过可再次触发并重新走审批 | 做 | TEST 242/253 拦截与再次触发已验 | E7,E8 | 进行中 |
| Q-18 | PRD2 班级 | 处理完向操作人发结果邮件，附件含班级 id/状态/失败原因 | 做 | 记录 260 结果邮件已收到并开箱核对：附件名 `班级可续回溯结果-260.xlsx`，sheet「回溯结果」三列 班级ID/回溯状态/失败原因，行为 `516022144300281856 / 处理成功 / 空`，与接口回读一致 | E8,E22 | 已完成 |
| Q-19 | PRD2 班级 | 新增页面权限 tag，走门神权限控制 | 做 | 权限 tag 由配置方负责（永诗线上配置）；用户 2026-12-09 确认不在本人范围，tag 值待交付 | E9 | 阻塞 |
| Q-20 | PRD2 业绩 | 业绩回溯从速搭迁到 OES，接百川审批，状态/筛选/邮件/权限同班级 | 不做 | 用户 2026-12-09 确认本期不做；backType=1 未实单，后续恢复另立需求 | E10 | 不做 |
| Q-21 | 待办表（非两份 PRD） | 小班续班统计问卷提交数改读 ES | 做 | student-center `52c56b9da`；开关默认 true，PROD 前需存量回溯 | E13 | 进行中 |

## 契约

- **接口**：回溯新增免鉴权回调 `POST /feignPerformance/internal/baichuan/audit/callback`（header `traffic-env`）；列表新增 `statusCodes`（订单）/`backStatusCode`（班级），省略或空数组=全部；班级沿用 `/snowball/back/{list,upload,create,trigger}`，订单沿用 `/get/order/canRenewal`、`/file/upload`、`/upload/back/canRenewal/byOrder`。
- **数据**：删除计划只做软删；`questionnaire_record` 保留；不新增 DDL。
- **配置**：performance-attribution TEST/application 已配 `attribution.back.approval.process.key`、`can.renewal.back.approval.process.key`、`blocks.audit.config.callBackUrl`、`renewal.back.approval.exempt.accounts=["wangyongshi"]`；PROD 四项均未配。小班统计开关 `small.renewal.statistic.questionnaire.es.switch` 默认 true、`small.renewal.statistic.es.size` 默认 10000。

| 上线项 | 涉及 | 工单/说明 |
|---|---|---|
| Apollo | 是 | PROD 四个审批 key 未配；TEST 已配 |
| ES | 是 | 在读科目写续班/大班索引；小班问卷统计读小班宽表 ES |
| MySQL DDL | 否 | 只软删，无表结构变更 |
| MQ | 否 | 删除计划不发 MQ；锁超时依赖既有有序重投 |
| 代课接口权限 | 是 | 回溯新页面门神 tag 待交付 |

## 下一步

1. **合 release（需明确授权）**：四个后端仓库把功能分支合入 release，触发发布计划 24736；上线后逐项回读 Q-1/2/4/6/9-18/21。
2. **补上线门禁**：`USER_CASE` 与 `ESAI_CR` 均 0%，需补齐；准出覆盖率未执行。
3. **3 生产化（本人范围）**：PROD Apollo 四个 key；百川 PROD 建流程与免鉴权回调域名；云帆 `clazzRecall` 的 PROD 后端入口。
4. **外部依赖跟催（不在本人范围）**：前端二次确认/删后列表、批量绑定结果弹窗；门神 tag 值交付与线上配置。
5. **Q-21 生产前**：对小班存量问卷状态做回溯，否则 2026-03-19 前提交的老计划计数会变少。

## 待确认

- **前端承接（Q-5/Q-7 弹窗）**：用户 2026-12-09 确认不在本人范围；由前端团队承接，承接人与排期待项目侧确认。
- **权限 tag（Q-19）**：用户 2026-12-09 确认不在本人范围；由配置方/永诗负责，tag 值与线上配置待交付。
- **3 产品确认项**：可续回溯审批期间是否互斥；部分行校验失败是部分提交还是整份退回；驳回后能否原单重发；班级申请人是否等于上传人；审批人是否看明细。
- **PRD 文案冲突**：班级申请事项原文写「订单可续回溯」，实现按业务对象展示「班级可续回溯」；PRD 对班级「处理中可触发」与「处理中禁止再点」表述冲突，实现按禁止在途重复执行。

## 证据与核实日期

- E1 四个后端仓库修复均未进 release —— `git merge-base --is-ancestor` 对 `b53b2e273`/`99fe4afaa`/`1a73125c1`/`52c56b9da`/`1c4813239`/`1599199c8`/`ff901246f`/`d94e1dc6c`/`9ef9426ac`/`9323e42d1`/`5bcdd6f0e` 全部返回 NO；分支 HEAD 分别为 student-data `995443109`、student-center `f9a63fda5`、product-server `947078134`、performance-attribution `8e96400d0` —— 核实于 2026-12-09
- E2 65 小班退课后清空：TEST 最后退出、重复退出、剩余在读三场景 ES 回读通过，数据已清理 —— verify.md 2026-11-26 三条 trace 及 `/tmp/renewal65-w1-result.md` —— 2026-11-26
- E3 17 联报并发少算：无锁组复现单科、加锁组保留双科；仅 JVM 锁模拟，test-eco-1/7 真实 ES 写入未验 —— verify.md 2026-12-02 及执行日志 2662556302 —— 2026-12-02
- E4 6 删除计划：实单 + 造数逐项回读通过；已删流程残留清理、预报名解绑/重绑闭环通过；前端未验 —— verify.md 2026-12-07 —— 2026-12-07
- E5 49 批量绑定：合法导入、删除、混合冲突、全部冲突、同计划重导五场景真实 Excel 通过；冲突通知发送分支执行，收件箱未验 —— verify.md 2026-11-26/27 —— 2026-11-26
- E6 PRD1 rev223 第 5 条图注要求「弹窗展示成功/失败条目数量 + 失败逐行邮件明细」；归档无弹窗验收记录 —— `lark-cli docs +fetch` PRD1 revision 223 —— 2026-12-09
- E7 3 可续回溯 TEST：订单 221、班级 244 通过；驳回 245、撤回 246、附件 SHA-256 复验通过；班级 248 失败后 249 复验通过 —— verify.md 2026-12-03/04/08 —— 2026-12-08
- E8 3 TEST：状态多选筛选、结果邮件发送日志 rows=1/2、免审批白名单、审批详情两行模板 —— verify.md 2026-12-08 —— 2026-12-08
- E9 权限与 Apollo：订单 tag `gaotu_judge_Order_Backtracking` 已确认；TEST/application 四个审批 key 命中，PROD/application 四个 key 均未命中 —— `apollo_get_key` 实测 —— 2026-12-09
- E10 业绩回溯本期不做（用户 2026-12-09 确认）；backType=1 未实单 —— 用户口述 —— 2026-12-09
- E11 68 状态一致：文档 `_id=clazzNumber-userId` 按班级×学员存一份；2026-10-16 两角色同接口逐条一致；差异来自权限口径/调课多条/下拉截断 —— 技术方案 2.2-2.3 及案例 —— 2026-11-30
- E12 PRD1 第 4 条（三级部门）原文已划线 —— `lark-cli docs +fetch` PRD1 revision 223 —— 2026-12-09
- E13 小班问卷 ES：单测 3/3、51 用例新旧 0 差异；TEST GLUE 10266 回溯 43 对后复测 0 差异 —— verify.md 2026-12-03 —— 2026-12-03
- E14 发布计划 24736：8 个后端服务 + 2 个前端服务，submit 分支 `feature-renewal-autumn-optimization`（前端 `feature-clazz-renewal-recall`），step=0；后端准入覆盖率 66.0% 已过，`USER_CASE` 0%、`ESAI_CR` 0%、准出未执行 —— 青舟 `qingzhou_get_release_plan` / `qingzhou_get_code_coverage` —— 2026-12-09
- E15 删除计划二次确认弹窗与删后列表展示未验（前端） —— verify.md 2026-12-07 —— 2026-12-07
- E16 回溯结果邮件仅验 JavaMailSender 返回后的业务日志；收件箱投递与附件开箱未核 —— verify.md 2026-12-08 —— 2026-12-08
- E17 班级可续回溯页面为云帆 `/ark/app-yunfan/clazzRecall`，TEST 地址 `https://test-mi.gaotu100.com/ark/app-yunfan/clazzRecall` —— 用户提供 —— 2026-12-09
- E18 页面入口未生效：无 `_app_br_` 时 test-mi 返回 `feature-master-sync#30e43296` 壳；浏览器带 `_app_br_=ark#feature-clazz-renewal-recall#1271fbac` 时构建为 recall 分支，但 OES「绩效参数」菜单仅「课节配置」，直连 `clazzRecall` 仍跳任务中心。后端 list/trigger 直连正常 —— curl + 浏览器快照 + 接口实测 —— 2026-12-09
- E19 2026-12-09 以 zhangzeling 浏览器登录态直连：上传 `11515977_2gz9zmpj.xlsx`，创建班级可续回溯记录 260（`uploadUserEmailPrefix=zhangzeling`），`trigger` 返回「审批中」，回读 `backStatusCode=4`；`/snowball/back/list` 与 `/trigger` 均 200/code0 —— 直连接口实测 —— 2026-12-09
- E20 班级记录 260 经百川审批通过后回调执行，回读 `backStatus=处理成功`、`backStatusCode=2`；zhangzeling 名下完成「审批中→处理成功」全链路 —— `/snowball/back/list` 回读 —— 2026-12-09
- E21 订单可续回溯多场景（zhangzeling，test-eco-2）：订单号不存在→记录 227 处理失败(订单号不正确)；可续时间早于开课→228 处理失败(可续截止时间必须大于开课时间)；混合单→229 审批中 + 230 处理失败(订单号不正确)，229 审批通过后回读处理成功；229 审批中期间再提交返回「存在审批中或处理中任务，不可再次上传」；单文件多行一次提交（fid 11516002，4 行）→ 231 审批中 + 232/233/234 同批处理失败；状态筛选 `[3]/[4]/[6]/[]/[999]/[3,4]` 均符合预期 —— 直连接口实测 —— 2026-12-09
- E22 班级 260 结果邮件已收到并开箱：附件 `班级可续回溯结果-260.xlsx`，sheet「回溯结果」列 班级ID/回溯状态/失败原因，内容 `516022144300281856 | 处理成功 | 空`，与接口回读一致 —— 邮件附件核对 —— 2026-12-09
- E23 订单 229 结果邮件已收到并开箱：附件 `订单可续回溯结果-11515997.xlsx`（sheet「回溯结果」）四列 订单编号/可续截止时间/回溯状态/失败原因；`398961263402025735 / 2030-10-29 21:05:55 / 处理成功 / 空`、`398961263402029999 / 2030-10-29 21:05:55 / 处理失败 / 订单号不正确` —— 邮件附件核对 —— 2026-12-09

## 导航

- [逐项核查与验收](coverage.md)
- [执行任务](tasks.md)
- [证据入口](links.md)
- [决策记录](changelog.md)
- [本批验证与部署](verify.md)
- [技术方案](技术方案.md)（飞书：https://gaotuedu.feishu.cn/docx/CN99dYPjSolrBhxSwhLcfj1LnLc ，暂在个人知识库）
