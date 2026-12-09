# 决策记录

- 2026-11-26：范围固定为WsXIH3的9项；已存在修复复用原分支和TAPD，不重复开发；状态冲突以具体提交与发布证据为准。只完成排查与优化需求建档，不将实现待办宣称完成。

- 2026-11-26：按用户要求弃用旧编排，统一新分支开发；eco-8有其他分支，选无实例的eco-2。65/49提交部署完成；明确区分本地测试、冒烟和未完成的业务联调。风险及回滚写入coverage.md。
- 2026-11-26：所有者明确允许TEST测试通知并指定tangwen01后，49完成合法导入、删除、混合冲突、全部冲突、同计划重导五场景真实验收并清理测试数据；52按所有者最新要求本轮先不做，仅保留既有指定四单子集证据。
- 2026-11-30：范围改为以两份 PRD 为准；补入漏登的序号 17（即 11-12 联报并发少算案例，Redis 锁 + MQ 重投修复）；44 按用户要求先不做；25 随 PRD 划掉取消；3/4 恢复为待开发；6 因 PRD 删除「保留课程侧关系」要求而解除阻塞；68 结论为按 PRD 字面无法通过代码实现，原因写入技术方案第二节。
- 2026-11-30：68 确认为调课/转辅导班与权限口径导致，属正常，不改代码。6 删除计划：只删本计划前置课程作为前置的续报关系（course_relation_map relation_number=前置、relation_type=1）；原 delete 不发 MQ，按用户要求保持不发；保留 questionnaire_record。
- 2026-12-03：小班续班统计「问卷提交数」改读小班宽表 ES `renewalQuestionnaireStatus=3`（按班级+学员去重），不再逐班串行调 teacher-tool；开关 `small.renewal.statistic.questionnaire.es.switch` 默认 true、false 回退旧逻辑；统计拉取条数 `small.renewal.statistic.es.size` 默认 10000。student-center 分支 feature-renewal-autumn-optimization（worktree wt-renewal-optimization-center，base origin/release）commit 52c56b9da。已知差异：2026-03-19 小班 ES 问卷同步上线前提交的问卷 ES 无状态，老计划切换后计数会变少。
- 2026-12-03（续）：全量对比 51 用例（14 个老师 × 单班/全部班）新旧 questionnaireCount 首轮 14 处差异，全部集中在 2026-03-19 前提交问卷的 3 个老班（ES 无状态）。新建 TEST GLUE job 10266（小班问卷状态回溯，官方 DataHelperV2 计算链 + AdsSmallClazzUserSyncUpdateService#handleForSmallByDimensionMap 写回，空参数/超500守卫已验）回溯 43 对班级-学员后 ES 状态 dist=3:12/1:31，复测 51 用例 0 差异。生产上量前需对存量小班做同样回溯（prod 12724 只回大班）。

- 2026-12-07：按最新代码与配置核对并刷新快照。确认 65(`b53b2e273`)、49(`1c4813239`)、3/4(performance-attribution `d94e1dc6c`)、问卷 ES 统计(`52c56b9da`)、17(`99fe4afaa`) 均未合 release/master；6(`1599199c8`) 是 product-server 分支 HEAD、在 49 验收镜像之后、未部署联调。TEST Apollo 三个 key 已配、PROD 三个 key 均未配。百川回调方案定稿为 `/feignPerformance/**` 免鉴权路由 + `traffic-env` 头，驳回/撤回路径均已实单验证；生产仍需 PROD 网关入口、百川 PROD 流程与接口、Apollo 配置。
- 2026-12-08：审批详情「申请事项 / 申请详情」两行确认**纯模板侧实现，不改业务代码**。申请事项用表单设计里的静态文本组件（待办已验证显示）；申请详情绑定存储表 `upload_file` 附件列显示本单 Excel。业务提交报文实测只有 `upload_file` 一列，详情页标签布局取自模板、值取自该列，二者不冲突。存储表额外保留的 `recall_detail`（大文本）模板未引用，留作后续放明细链接。云帆详情链接已按需求从两个模板撤回并重新发布，历史实例不回填。口径记入技术方案 5.4。
- 2026-12-09：重读两份 PRD（续班高优 revision 223、回溯 revision 687），复核四仓库 release 包含关系与 PROD Apollo：全部修复仍未合 release；PROD/application 四项审批配置未配，TEST 已配；发布计划 24736 step=0，后端准入覆盖率 66.0% 通过，`USER_CASE`/`ESAI_CR` 0%。按 skill 将需求拆为 Q-1～Q-21 并补 E 证据表。发现两处口径问题：①PRD1 rev223 第 5 条图注要求「批量绑定后弹窗展示成功/失败数量 + 失败逐行邮件明细」，归档只验了邮件发送分支，弹窗未验（Q-7）；②业绩回溯在 PRD 范围内，README 旧文「本期不做」与 tasks T-8「阻塞待产品确认」冲突，暂按阻塞登记（Q-20）。
- 2026-12-09（续）：用户明确班级可续回溯页面为云帆 `/ark/app-yunfan/clazzRecall`（TEST `https://test-mi.gaotu100.com/ark/app-yunfan/clazzRecall`），业绩回溯本期不做。Q-15 补页面入口；Q-20 由阻塞改为不做，T-8 取消；阻塞项仅剩 Q-19 门神 tag。
- 2026-12-09（续）：用户明确**前端和权限 tag 不在本人范围**。Q-5 由未开始改为阻塞（前端团队承接）、Q-19 标注配置方/永诗负责、Q-7 仅保留后端邮件部分；T-14 改为阻塞，T-15 移除门神 tag。归档继续跟踪外部依赖，但不再计为本人待办。
- 2026-12-09（续）：用张泽灵登录态直调 test-eco-2 回溯接口。`/snowball/back/list` 返回 200/code0/250 条；`/snowball/back/trigger` 对审批中记录 255 返回「审批中」，验证登录态、路由与状态守卫。页面 `test-mi.../ark/app-yunfan/clazzRecall` 返回 UMI 壳但当前构建 `feature-master-sync#30e43296` 不含 `clazzRecall` 路由，空白属前端未部署 `feature-clazz-renewal-recall`，不是后端或登录态问题。未真触发待处理记录，避免以他人名义发起百川审批。
- 2026-12-09（续）：用浏览器 zhangzeling 的 Cookie 直连完成班级可续回溯建单与触发。上传 `11515977_2gz9zmpj.xlsx`，创建记录 260（上传人 zhangzeling，班级 `516022144300281856`），trigger 返回「审批中」，回读 `backStatusCode=4`。浏览器已加载 `feature-clazz-renewal-recall` 构建，但 OES「绩效参数」菜单只有「课节配置」，直连页面仍跳任务中心，页面入口未生效。切登录态前误建 258、259 两条 tangwen01 记录，未触发。

- 2026-12-09（续）：班级记录 260 经百川审批通过后回调执行完成，回读 `backStatusCode=2`（处理成功）。订单侧用 zhangzeling 登录态直连提交 4 个场景：订单号不存在(227)、可续时间早于开课(228)、混合单(229 审批中/230 失败)、在途拦截，均符合预期；状态多选筛选 `[3]/[4]/[6]/[]/[999]/[3,4]` 逐项验证。自造最小 xlsx 会触发 EasyExcel NPE，测试文件改用 openpyxl 生成。
- 2026-12-09（续）：班级 260 结果邮件已收到并开箱，附件 `班级可续回溯结果-260.xlsx` 内容 `516022144300281856 / 处理成功 / 空`，与接口回读一致；Q-18 由进行中改为已完成（无需审批的失败批次同理走结果邮件，但订单侧附件尚未开箱）。
- 2026-12-09（续）：订单回溯改为单文件多行提交，fid 11516002 一次提交 4 笔（1 有效 + 3 不存在），记录 231 审批中、232-234 同批处理失败；此前 229 已审批通过并回读处理成功。
- 2026-12-09（续）：订单 229 结果邮件附件开箱核对，四列字段、成功/失败行文案与 PRD 一致，Q-13 改为已完成。结果附件验收在班级与订单两侧均已闭环；邮件标题/正文文案仍未核。
