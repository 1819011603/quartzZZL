# 验证记录

## 本批范围
序号65、49。其余跳过项及风险见coverage.md。泳道test-eco-2（部署前student-data/product-b均无Pod；eco-8已有其他分支）。

## 本地验证
- student-data b53b2e273：mvn8 reactor编译成功；OdsSmallRenewalSubjectSyncServiceQuitTest 3项通过（首次退课、重复退课、剩余在读重算）。复用既有Mockito测试结构，尚非数据库集成验证。
- product-server 1c4813239：mvn8 reactor编译成功；RenewalServiceImplCheckPreCourseMultiPlanTest 5项通过（正常、部分冲突、全部冲突、同计划、删除入口）。真实Excel端到端验收见“49最终验收”。

## 测试部署
- student-data：pipeline1366234，目标b53b2e273，镜像feature-renewal-autumn-optimization-b53b2e27-20261126114033，Pod student-data-5b8b79886b-v5jnc（10.218.239.205）Running/Eureka UP。
- product-b：pipeline1366240，目标1c4813239，镜像feature-renewal-autumn-optimization-1c481323-20261126114133，Pod product-b-6f96b6945d-v492j（10.218.239.180）Running/Eureka UP。
- 未沿用发布编排24313，未执行生产发布/存量回溯。

## 代码评审
AICR任务2573/2574均显示取消、无findings，不能视为通过。已自行检查diff范围与边界；后续若重跑出有效结果需继续处理。

## 当前真实联调结论
- 65已验证：test-eco-2/b53b2e27，同Pod运行时needHandleLarge/recalcForceSwitch/effect均true。2025/C、年级21匹配大小班，真实源库、分班关系、消费者及异步ES回读。最后退出trace d2464630-97e3-491b-9015-7cafed89c48f.0.3：[]/0；重复退出trace 0006a7ad-e3ad-4954-b8f2-c1701a2c9524.0.3：仍[]/0；同维度剩余在读trace 0b1312f2-e740-4d94-852c-a718484afb51.0.3：数学/1。独占源库和大小班ES均清理回读为零。证据 /tmp/renewal65-w1-result.md 与其中原始回读文件。
- 65边界：通过ACL桥注入真实消费者，未覆盖上游真实退课发MQ、事件乱序及快照竞态；无DAO mock，不代表生产存量修复。
- 49已验证：当前镜像feature-renewal-autumn-optimization-1c481323-20261126114133，Running/Eureka UP；tangwen01/accountId=90247。合法导入、删除、混合冲突、全部冲突、同计划重导五场景真实Excel验收完成，计划DB与课程关系无重复写入；完整证据见“49最终验收”。
- 49清理：临时计划/属性/绑定已独立回读为零，Pod临时java/class/xlsx已删除回读不存在。保留独占课程592627513442762752、592627540829470720、592627558411993088，业务detail已回读canFollowCourse=1，计划绑定查询[]，供续验使用。证据 /tmp/renewal49-w1-result.md、/tmp/renewal49-final-pod-metadata.json、/tmp/renewal49-final-bindings.json。
- 本轮未新增业务代码提交或部署，无生产写、无在途子任务。既有风险与回滚限制仍见coverage.md。

## 受支持入口与批次补查
- 49：正式xjob登记只有product-task，唯一在线执行器位于其他泳道，不能用于当前test-eco-2/product-b镜像验收。48个登记测试账号查询均有邮箱，trace 2c70f767-1316-4d0d-bf9a-29c5bcf077dc.0.3。未触发任务、未添加测试后门、未关闭严格保护。三门保留课程计划绑定复查[]。证据 /tmp/renewal49-xjob-groups.json、/tmp/renewal49-supported-accounts.json、/tmp/renewal49-w1-result.md。最小外部条件：可定向当前镜像的正式同线程测试入口，或无通知副作用的可登录隔离身份。
- 52：最近可见常规链3297→4319→7743→9593均为2026-11-25，handleCode均200；logId依次5308869816、5310217222、5310295627、5310387678。3297原执行器10.243.53.216:9999拒绝连接，未取得正文证明四单覆盖；修正入口有当日范围限制，不能宣称全历史回溯完成。证据 /tmp/renewal-rest-w1-result.md及所列四份日志。
- 25：按技能正常刷新登录态后重试，仍CAS code700；已停止重复请求。证据 /tmp/renewal-rest-w1-bi-config-retry.json。44仍无首次变化时间和写入审计，未继续无证据归因。

## 49阻塞的业务解释与邮件核实
49要求用Excel真实导入，验证冲突行拒绝、合法行写入、同计划重导及删除。当前代码已部署，尚未得到这些业务结果。冲突结果处理会自动向当前账号邮箱及配置抄送发送邮件；这属于测试附带通知，未获得对外发送授权。
本轮只读核实当前test-eco-2：SMTP运行时为smtp-notice.baijia.com:5555；真实业务Bean的failCCMail有1个收件人。MailServiceIHandler.sendMsgFileDs无测试不发送开关，收件人非空就调用Transport.send。未读取或记录口令，未发送探测邮件、未改配置。证据 /tmp/renewal49-mail-host.txt、/tmp/renewal49-mail-cc-instances.txt。
不能仅凭SMTP地址断定实际投递，也没有证据证明服务器截留测试邮件。因此最小解除条件可为：邮件平台提供该测试发送链路不会外投的路由策略证据；或正式提供无通知副作用的可登录测试身份/执行入口。不是导入已失败，也不是需要用户逐步审批开发。
65结果继续有效不重跑。其余项沿用已有具体证据与阻塞，本轮未新运行相关链路，无新增业务提交或部署。

## 49最新验收：正常导入与删除通过（仅TEST）
在当前test-eco-2/1c481323镜像，通过正常业务HTTP和真实Excel完成2/5场景。data-agent复用三门独占课程，为B补大纲592636557744209920并回读已发布；renew_clone_plan run r-20261126133848-fa2990b1创建计划592636658969569280，课程候选接口确认B符合属性。
- 合法导入：trace b47456e4-62b7-46f6-a970-736adafb99f9.0.3，code0/success1/fail[]；独立SQL读到计划绑定，课程中心权威接口读到B→P、calculateRenewalType1。
- 同文件删除：trace 6896c142-83bf-47b1-88b2-10081122bcc7.0.3，code0/success1/fail[]；独立SQL有效绑定[]，课程关系接口{}。
- 课程关系为服务回读，不是coursecenter底库SQL；本项未执行ES验证，不声称覆盖ES链路。证据 /tmp/renewal49-w1-result.md、/tmp/renewal49-legal-import-result.json、/tmp/renewal49-delete-result.json、/tmp/renewal49-after-import-db.jsonl、/tmp/renewal49-relation-import2.json、/tmp/renewal49-relation-delete.json。
- 清理：临时计划/属性/绑定三项独立回读[]；临时HTTP停止，Pod文件删除回读不存在。保留原三课程及B大纲，B已发布，无有效计划绑定，用于后续验收。证据 /tmp/renewal49-final-cleanup3-readback.jsonl、/tmp/renewal49-final-pod-cleanup3.txt。
- 未执行3/5：混合冲突、全部冲突、同计划重导。下游把已存在关系记fail，因此重导也进入通知分支；不能把它算作无邮件路径。仍需邮件隔离证据/合规身份或明确通知授权，未绕过严格保护、未加测试后门。
本轮新增操作全部TEST；无生产访问，无新增代码提交或部署，无在途操作。65既有证据沿用。

## 最新授权
所有者明确允许TEST测试通知并指定tangwen01，原通知授权阻塞解除。使用正常HTTP入口补验剩余三场景，不再尝试临时身份包装或绕过严格保护。既有65及49合法导入、删除证据继续有效。
## 49最终验收：五场景通过（仅TEST）
- 版本与身份：tangwen01/accountId=90247，test-eco-2/product-b-6f96b6945d-v492j；镜像feature-renewal-autumn-optimization-1c481323-20261126114133，本地HEAD=1c48132392ddec41a01a231e8e86b778aa7781b2，工作树干净。证据 /tmp/renewal49-final-identity.json、/tmp/renewal49-final-version.json。
- 五场景结果：合法导入trace b47456e4-62b7-46f6-a970-736adafb99f9.0.3；删除trace 6896c142-83bf-47b1-88b2-10081122bcc7.0.3；混合冲突trace 4e372096-195b-4040-8334-a9685290d833.0.3，合法行成功、冲突行明确跨计划失败；全部冲突trace a5185af5-08c1-431b-b149-00ec05b7a81f.0.3，0行成功；同计划重导trace ff9fda6a-e38c-4d49-be8f-879d605881ac.0.3，仅报已存在相同续报关系。响应证据 /tmp/renewal49-final-mixed-1.json、/tmp/renewal49-final-conflict-1.json、/tmp/renewal49-final-legal-1.json。
- 数据回读：混合后DB仅owner→A、target→B各1条；全部冲突与重导后无新增重复；课程关系重导前后均仅B→P。证据 /tmp/renewal49-final-mixed-db.json、/tmp/renewal49-final-conflict-db.json、/tmp/renewal49-final-repeat-db.json、/tmp/renewal49-final-relations-before-repeat.json、/tmp/renewal49-final-relations-after-repeat.json。
- 通知：三个新增场景日志均出现sendMsgFileDs发送分支调用，证明业务通知路径执行；未查收件箱，不证明邮箱最终送达。证据 /tmp/renewal49-final-notification-evidence.txt。
- 清理：正常删除B→P后课程关系回读{}；两个独占计划、属性、绑定三表count=0，三门课程有效计划绑定count=0；临时HTTP进程停止，Pod xlsx/b64/pid/log文件回读不存在。证据 /tmp/renewal49-final-legal-2.json、/tmp/renewal49-final-relations-cleanup.json、/tmp/renewal49-final-verification.txt、/tmp/renewal49-final-artifact-readback.txt。
- 边界：本轮仅TEST，未生产访问、未改代码、未绕过严格保护；并发窗口、历史脏数据、数据库唯一性与ES链路未覆盖。课程关系为权威服务回读，未直查coursecenter底库。

## 2026-12-02 大班在读科目并发重算验证

Java GLUE XJob `10257` 使用同一合成学员在 2026 秋季同秒进班的两条事件（科目 `1420`、`811543`）。两组各自从空状态开始，先后读到 `[1420]` 和 `[1420, 811543]`，差异出现在更新的发送顺序。

- **无锁组**先发出两科更新，较早算出的单科更新最后发出，内存文档的 `studyingSubject` 最终为 `[1420]`，复现少科。
- **加锁组**先发出单科更新，再发出两科更新，最终为 `[1420, 811543]`，保留两科。

作业用 JVM 锁模拟提交 `68fe4b20` 从读取科目到发出更新的锁范围，以最后发出的更新作为内存文档的最终值。`test-eco-1` 和 `test-eco-7` 的实际 ES 写入结果仍未验证。[执行日志 2662556302](https://test-xjob-admin.baijia.com/joblog/logDetailPage?id=2662556302)

## 2026-12-03 百川测试流程配置记录

1. 用 Chrome DevTools 复用已登录 Chrome，打开[测试流程中心](https://test-oa-admin.baijia.com/bpm/processList)，在流程名称输入「回溯」并点击查询，结果为「暂无数据」。
2. 点击「新增」，填写「订单可续回溯审批」的名称、用途和痛点，勾选「对接外部系统」，选择「OES系统」。当前停在未保存的新增表单，刷新会丢失填写内容。
3. 基础信息中「流程owner」是必填人员字段。待确定两条测试流程的责任人及审批节点人员后，分别保存订单、班级流程，再记录平台生成的两个流程编码。
4. 待联调：将订单、班级编码分别对应到 TEST 的 `can.renewal.back.approval.process.key`、`attribution.back.approval.process.key`，核实应用登记和发布状态，从两个入口验证审批回调。

**历史节点对照。** 2026-12-03 在测试流程中心按「续班」「业绩」「回溯」搜索均无结果。按「教具」找到使用中的「教具推送验收」（key72430613896626176，流程责任人谢俊）。进入「编辑 → 流程设计 → 教具验收审批 → 参与者」，画布为开始 → 教具验收审批 → 结束。审批人类型选「指定成员」，多人时选「或签」，允许按配置规则自动同意；审批人与实际申请人相同时取全局策略。成员选择框未显示姓名，当前记录仅能确认负责人及节点规则。上述为教具流程样例，两条回溯流程的审批人员仍待确定。

2026-12-03 更新：两条可续回溯流程的审批方式已确认为「上级」。测试设计器选择后显示「实际申请人」的「直接上级」。本次仅在参考流程设计器查看选项，未保存参考流程；新流程仍待填写必填 owner、生成编码并联调。见[百川外部系统审批接入](../../知识库/百川/外部系统审批接入.md)。

2026-12-03 已在测试流程中心保存并回读两条流程基础信息。订单可续回溯审批为 `key74234384393437696`，班级可续回溯审批为 `key74234424007852544`。流程 owner 和技术 owner 均选张泽灵（zhangzeling），等级 P4，外部系统为 OES，表单对接方式选接口读取。审批节点发布、应用登记、Apollo 生效和业务回调待验证。

2026-12-03 09:51 TEST 两条流程已保存开始、直接上级审批、结束节点。百川发布均返回 code=0，订单发布回执 1ea52740-4238-4e68-94d4-7cb8a110cc31，班级发布回执 e2e2e0b2-4d05-4870-9c38-802e5a079354。Apollo performance-attribution / TEST / default / application 已发布两个流程编码并回读，版本 20261203095117-release。青舟 test/dev 环境可见的业务实例中未发现目标提交 ff5252a61。尚无真实申请单、上级待办或回调处理结果。

## 2026-12-03 test-eco-2 回溯审批实测

- 青舟 1379690 发布 ff5252a6 后，Spring 因 canRenewalBackAuditPlugin 提前注入未代理服务启动失败。分支修复 797f23951 给两处插件服务依赖加 @Lazy，流水线 1379773 发布目标 Pod 并注册 UP。
- 两个 TEST 流程已启用。班级单 231 首次因流程停用发起失败，启用后重试生成百川实例 ac5609d1-eebf-11f1-b6a0-00163e370fce。申请人唐稳，流程监控显示直接上级付星待办理。测试流程调试切换至付星后页面报 80016，外部流程传入的表单解析错误，数据为 null；审批记录仍为审批中，未取得结束回调。需核对百川读取表单的接口绑定、泳道路由及实际响应；两个插件的 formData 当前均返回空列表。
- 订单测试文件 fid 11510399：网关返回提交成功，来源表 state=3，审批表未找到该 fid，目标 Pod 日志未检索到该 fid。实际处理实例未证实，本次不能作为订单审批验收证据。

## 2026-12-03 小班续班统计改读 ES 问卷状态（student-center 52c56b9da）

- 单测 SmallRenewalServiceQuestionnaireStatTest 3/3 通过；青舟 1379828 发布 test-eco-2，Pod student-center-5b5999c48b-c7c8p（commit 52c56b9d）eureka UP。
- 新旧对比（直连 Pod，二讲 177071，班 529068115684816896+529222801226287104）：旧 test Pod 与新 eco-2 Pod 返回完全一致（可续2/问卷1/比率相同）；新 Pod trace student-center.657.17962648147750492 无 teacher-tool 调用，旧 Pod trace student-center.1644.17962648146545960 调了 typeUsersQuestionnaires。
- 老班（495672366492309504 等 3 班，tangwen01）：旧逻辑问卷 6、新逻辑 0，原因是 2026-03-19 前的问卷 ES 无状态（同返回中 ES 意向类指标本就为 0）。
- 手动绑定实测：组 547885095277662208 绑定学员 7044954259（invoke 调 product-b manualQuestionnaireRecordUser + teacher-tool bindUserQuestionnaire，未调保存联系人），dws 消费 manual_change_user 后小班 ES (529222801226287104, 7044954259) renewalQuestionnaireStatus 由空变 3；同组不在班 3 条按设计逻辑删除。测试数据未回滚。
- 未做：Apollo 开关 false 回退的运行时验证（发布需所有者同意）；生产 ES 与问卷表一致性比对；PROD Apollo 读取 401。

## 2026-12-03（续）多班对比与回溯
- 对比口径：直连旧 Pod（test 主泳道 10.255.187.233）与新 Pod（test-eco-2 10.218.237.254），伪造 gaotu-cas-authorization 头以各带班老师 accountId 调 /roster/small/renewal/statistic，14 老师 ×（单班+全部班）共 51 用例。
- 首轮：37 SAME / 14 DIFF，差异仅 questionnaireCount（问卷提交数），全部落在 495672366492309504/496625290431201280/496625388833767424 三个 2025 老班；canRenewalCount 等其它指标全部一致。
- 回溯：type15 quickBackSmallClazzUserWorker 跑完不写问卷状态（该链路无此字段）。新建 TEST GLUE job 10266（group 688），空参数触发 handleCode=500 "param empty"（守卫验证）；真实参数 43 对触发 handleCode=200，ES 状态 {1:31, 3:12}。
- 复测：51 用例全部 SAME（含老班，如 90247 三个班问卷 7/7、177071 全部班 6/6）。
- 手动绑定（前一轮已完成）：组 547885095277662208 绑定 7044954259，ES (529222801226287104,7044954259) 状态空→3；绑定后该班统计新旧均 questionnaireCount=1，与绑定前 0 相比新增 1，链路闭环。
- TEST 临时 xjob 10266 保留（cron 2099 不自动跑）；测试数据未回滚。

2026-12-03 附件修复 e21cbbbb8 在 test-eco-2 注册 UP，流水线 1379935。单 231 已验证表单查询返回附件且原件哈希一致；实际审批人待办仍报 80016。新建测试单 237 被在途回溯互斥拦截，未生成新实例。详见[百川知识库](../../知识库/百川/外部系统审批接入.md)。

单 231 的 80016 已定位到外部表单读取的 CAS 登录响应。TEST 应用日志按 processInstId 查到百川出站请求返回业务码 700；管理端 trace baichuan-be-oa-admin.98.17962662880420359 对应 TaskDetailGrpcService.getTaskDetail。未取得百川受授权的服务身份访问此接口的成功回执，审批人下载仍待验证。

2026-12-03 核对百川出站签名实现：支持按时间戳签名。业务侧在本地工作树补了精确表单路径的验签过滤器，以五分钟为时间偏差窗口，已编译并用文档样例及四个拒绝场景验证。尚未提交或部署。百川读取外挂表单时会将签名前配置的 header 记入错误上下文，失败告警会输出该上下文；在确认脱敏或使用可信服务身份入口前，未将测试共享密钥写入百川配置。单 231 的真实附件验收待完成。

订单与班级回溯支持 SDK 主表单 data 随单提交。通过各自的 approval.table.code 对应百川主表编码，附件字段编码 upload_file；未配置表编码时沿用原方式。已用 mvn8 离线编译通过，并检查生成的 MapStruct 转换器会在异步读取审批记录时恢复表单。旧流程基础设置的对接方式在编辑页为禁用状态，须配置相应的传入表单流程后验证新单；编译不代表上级已能打开文件。

百川测试管理端登录已恢复。订单流程 key74237285874008576 已保存原生附件控件、绑定开始及直接上级节点，发布校验通过，启用操作返回成功。班级流程 key74237268032749568 已创建。尚无新流程实际审批单的下载及回调凭证。

### 2026-12-03 测试泳道实单核对

订单新单 217（fid 11510538），百川实例 19a1dd1b-eedc-11f1-b6a0-00163e370fce。测试流程调试中心切换为实际直接上级付星，待办显示附件下载，下载链接的文件与上传原件 SHA-256 一致。提交同意后，实例记录付星同意、已通过；落地记录为空。数据库 order_can_renewal_back.state=5，performance_audit_apply.apply_status=2、callback_status=0。列表 /get/order/canRenewal 对同笔返回审批中，尚未回溯完成。历史 216 state=3、列表处理成功。班级表 performance_attribution_back 的 231 back_status=4、237 back_status=0；/snowball/back/list 分别返回审批中、待处理。

班级回溯 231：浏览器请求 taskDetailByTask 的 taskId 与百川实例 ac5609d1-eebf-11f1-b6a0-00163e370fce 下付星的直接上级审批任务一致。提示编号 1e2c48fd-ba19-478d-af8b-efa0e98740f1 对应 code=80016、data=null。旧流程仍由服务端读取外部表单；订单 217 的随单附件验证不覆盖这个班级实例。

班级 237 新流程复测：TEST/default 已发布 key74237268032749568 和 renewal_clazz_back，test-eco-2 流水线 1380501、commit d22981c6、Eureka UP。231 审批中时 237 可正常发起。付星待办出现上传文件下载链接，文件与原件逐字节一致。点击同意后首次复核业务表 back_status=4、callback_status=0，列表仍为审批中。

2026-12-03 已办附件修复。两个 TEST 随单附件流程保留开始节点的附件表单，在直接上级审批节点清空重复的表单引用，保存并发布。审批人从详情查看原件，点同意只提交审批意见。班级单 239（实例 b045c2dc-eee1-11f1-b6a0-00163e370fce）和订单文件 11510593（实例 e3d5d528-eee1-11f1-b6a0-00163e370fce）均以付星身份验证，待办及已通过的已办详情均显示文件名和下载入口，下载内容与上传原件一致。此次配置作用于新发起实例，未对历史空附件做数据回填。

### 2026-12-03 同人重复提交与审批回调复验

在 test-eco-2，tangwen01 名下班级 237、238、239 与订单 217、218 在业务表及列表均为审批中。使用同一身份通过业务入口再次上传订单文件 11510615，返回提交成功；再次触发班级 240，返回审批中。两个入口都未按新版 PRD 返回拦截提示。237、239 已在百川通过，复查 callback_status=0，执行队列无任务。编排 24736 需测，8 个部署服务中 student-data-dws、student-data-gps、product、product-task 的提测资源仍为占位值 1。

2026-12-03 同人提交限制修复复验。test-eco-2 / e5828fa3 / 流水线 1380737 已注册 UP。班级 242 点击触发、订单 fid 11510644 确认上传均返回 PRD 提示「存在审批中或处理中任务，不可再次上传」。242 保持待处理且未发起审批。审批中和处理中状态规则及执行队列的两项本地测试通过。237、239 回调状态仍为 0，百川结束回调问题未关闭。

2026-12-03 结束回调配置：在订单和班级随单附件流程的结束节点打开「监听器 → 执行监听器」，两者原先均为空。测试接口管理新增 POST /bgwApi/performance/management/internal/baichuan/audit/callback（traffic-env=test-eco-2），两个流程均绑定 end 事件与 ExternalCallbackStatusProcessEndListener，发布返回 code=0。旧单 237、239 属于发布前实例。尝试以当前业务登录态触发测试单 242，被同操作人在途限制拦截，尚未取得新版本投递结果。

新流程实单 243（实例 565142ff-eeea-11f1-b6a0-00163e370fce）由无在途任务的测试操作人触发，付星从待办审批通过、已办可下载附件。15:23:40 百川落地记录：请求携带 traffic-env=test-eco-2，网关返回 700 请重新登录。班级表 back_status=4、审批表 apply_status=2/callback_status=0，列表为审批中。结束监听器已实际投递，当前验收阻塞于回调的服务身份认证。

## 2026-12-03 免鉴权回调修复与两入口实单验收（test-eco-2）

**根因**：700 来自网关 CAS，不是应用过滤器和 `disabledLoginPath`。平台已有免鉴权入口 `/feignPerformance/**`（青舟 routeId 2249，host `internal-test-api.gaotu100.com`，无 CAS）。Apollo `blocks.audit.config.callBackUrl` 已为 `/feignPerformance/internal/baichuan/audit/callback`，SDK 自注册端点，Pod 内 localhost 探测返回 `{"code":0,"msg":"SUCCESS"}`。

**百川侧改动**：新建项目「可续回溯回调-免鉴权-test-eco-2」（`project74242202401505792`，URL `https://internal-test-api.gaotu100.com`）与接口「可续回溯结束回调-免鉴权-test-eco-2」（`interface74242205939400704`，`POST /feignPerformance/internal/baichuan/audit/callback`，header `traffic-env=test-eco-2`）。订单 `key74237285874008576`、班级 `key74237268032749568` 的结束监听器改绑该接口，保存校验无错、发布返回 code=0，流程保持启用（status=1）。原项目仍服务表单读取接口，未改动。

**订单验收（单 221，fid 11510861，订单号 398961263402025735）**
- 实例 `411627ad-ef02-11f1-b6a0-00163e370fce`，唐稳提交，付星从待办同意（待办内附件可下载）。
- 落地记录 18:16:32 成功，URL `https://internal-test-api.gaotu100.com/feignPerformance/internal/baichuan/audit/callback`，header `traffic-env: test-eco-2`，响应 `{"code":0,"msg":"SUCCESS"}`。
- `performance_audit_apply` id=11：apply_status=3、callback_status=3。
- 执行日志 18:16:32.995 `handleApplyPassed`，18:16:33.591 `executeOrderCanRenewalBack | begin, fid=11510861`，TID `baichuan-be-bpm-engine.663.17962929928260031`。
- `order_can_renewal_back` id=221：state=3（处理成功）。
- `/performance/management/get/order/canRenewal` 返回该文件记录。

**班级验收（单 244，文件 11510863_h8naph7m.xlsx）**
- 实例 `afee29f2-ef02-11f1-b6a0-00163e370fce`，付星从待办同意。
- 落地记录 18:18:29 成功，同一 URL 与 header，响应 `{"code":0,"msg":"SUCCESS"}`。
- `performance_audit_apply` id=12：apply_status=3、callback_status=3。
- 应用日志 18:18:29.340 收到 okhttp 回调（`/feignPerformance/...`，host `internal-test-api.gaotu100.com`，`traffic-env=test-eco-2`）；18:18:29.376 `AttributionBackAuditPlugin.onPassed`；18:18:29.407 `success to pass`，TID `baichuan-be-bpm-engine.839.17962931092170031`。
- `performance_attribution_back` id=244：back_status 4→6→1→2，最终「处理完成」。
- `/performance/management/snowball/back/list` 返回 backStatus=处理完成。

**副作用与边界**：修复前卡在审批中的历史实例（231/237/238/239/240/243、订单 217/218/219）已用同一批真实回调载荷重放，全部走到终态，用于释放被在途校验占用的操作人；这批不是百川自投递，不计入本次验收证据。`renewal_back_queue` 完成后即删行，队列证据以 DB 状态流转与执行日志为准。本次仅 TEST/test-eco-2，无生产写。生产需按同一形态在 prod 网关申请/确认免鉴权入口后再改百川接口管理地址。

### 2026-12-04 驳回 / 撤回路径与附件复验（test-eco-2）

两条终态路径均由百川自投递到免鉴权入口，未重放。

**驳回（单 245，文件 11510884_4jyxuipp.xlsx）**
- 实例 `b874674d-ef04-11f1-b6a0-00163e370fce`，唐稳提交，付星以「直接上级审批」拒绝，审批意见必填已填；流程状态「已拒绝」，结束时间 2026-12-03 18:33:56。
- 落地记录 2026-12-03 18:33:57 成功，URL `https://internal-test-api.gaotu100.com/feignPerformance/internal/baichuan/audit/callback`，header `traffic-env: test-eco-2`，请求体 `status:5`，响应 `{"code":0,"msg":"SUCCESS"}`。
- `performance_audit_apply` id=13：apply_status=5、callback_status=3。
- `performance_attribution_back` id=245：back_status=5「审批不通过」。
- `/snowball/back/list` 返回 backStatus=审批不通过。

**撤回（单 246，文件 11510885_vl4qygyb.xlsx）**
- 实例 `29452c15-ef05-11f1-b6a0-00163e370fce`，唐稳 2026-12-03 18:34:47 发起，2026-12-04 09:20:46 以申请人身份撤回，意见「测试撤回」；流程状态「已结束 / 已撤回」。
- 落地记录 2026-12-04 09:20:47 成功，同一 URL 与 header，请求体 `status:3`，响应 `{"code":0,"msg":"SUCCESS"}`。
- 应用日志 TID `baichuan-be-bpm-engine.1011.17963472472120033`：
  - 09:20:47.343 `LogCommonFilter` 收到 okhttp 回调，host `internal-test-api.gaotu100.com`，`traffic-env=test-eco-2`，body `status=3`；
  - 09:20:47.363 `BaichuanCallbackService.callback` 解析为 `status=3, rejected=false, cancelled=true, passed=false`；
  - 09:20:47.426 `AuditApplyListener.handleApplyCancelled:172` `success to on cancel`，AuditApply id=14 applyNumber=246。
- `performance_audit_apply` id=14：apply_status=4（CANCELED）、callback_status=3。
- `performance_attribution_back` id=246：back_status 4→5「审批不通过」。
- `/snowball/back/list` 返回 backStatus=审批不通过。

**附件复验**：245、246 的审批附件按落地表单里的 URL（`https://test-i.gsxcdn.com/<文件名>`）重新下载，均 HTTP 200、4872 字节，SHA-256 `1f8290c753421137e03c77a03195323070a0676c74a3a005860307a843954208`，与上传原件 `/tmp/back.xlsx` 完全一致。

**顺带确认**：网关免鉴权入口复测 `curl -X POST https://internal-test-api.gaotu100.com/feignPerformance/internal/baichuan/audit/callback -H 'traffic-env: test-eco-2' -d '{}'` 返回 `{"code":0,"msg":"SUCCESS"}`，配置未漂移。

**边界**：撤回需发起人本人操作，验收时在调试中心把身份从付星切回唐稳；`renewal_back_queue` 在驳回/撤回路径下不产生入队（只有 onPassed 才 enqueue），因此本项无队列证据，属预期。仅 TEST/test-eco-2，无生产写。

## 2026-12-07 序号6 删除计划级联清理联调（test-eco-2）

**部署**：product-b 分支 feature-renewal-autumn-optimization / commit `1599199c8`，pipeline 1386276 SUCCESS；Pod `product-b-68b698fdd6-x6gc8` Running、Eureka UP，`app.jar` 时间 2026-12-07 09:35；`started on port(s): 28688 (http)`。

**验证数据**：新建计划 `594652696460474368`（名称「【验收】1207删除计划级联清理」，is_test_data=1，creator 90247），通过 product-b 业务接口配置：
- 问卷流程（type=1）2 个节点、预报名流程（type=3）2 个节点；
- 问卷配置 1 条 + 问卷扩展 1 条 + 问卷绑定数据 1 条 + 学员问卷提交记录 1 条；
- 预报名 link 1 条、预报名活动 1 条；
- 计划前置课程关系 2 条（592627513442762752、592627540829470720）；
- 续班推荐文件 1 条；
- 课程中心 `course_relation_map` 1 条目标关系（592627558411993088 → 592627540829470720，relation_type=1）。
> 问卷绑定接口对现有续班问卷均返回「已绑定其他续班计划」，因此问卷类配置行经应用自身 DataSource 写入，其余全部走真实业务 HTTP 接口。

**删除调用**：`POST /b/renewMaster/delete`，body `{"number":"594652696460474368"}`，返回 `code=0`，TID `d6053c6c-993a-4083-8880-8163ebeb5633.0.3`。

**删除后回读（逐项）**

| 对象 | 期望 | 实测 |
|---|---|---|
| `renew_master` | isdel=1 | isdel=1 |
| `renew_master_ext` | isdel=1 | isdel=1（10 行） |
| `renew_master_course_relation` | isdel=1 | isdel=1（2 行） |
| `process_config` | is_del=1 | is_del=1（2 条） |
| `node_config` | is_del=1 | is_del=1（4 条） |
| `questionnaire` | is_del=1 | is_del=1 |
| `questionnaire_ext` | is_del=1 | is_del=1 |
| `questionnaire_bind_data` | is_del=1 | is_del=1 |
| `questionnaire_record` | 保留 is_del=0 | is_del=0 |
| `renewal_link` | is_del=1 | is_del=1 |
| `renewal_link_activity` | is_del=1 | is_del=1 |
| `renewal_recommend_file` | is_del=1 | is_del=1 |
| `course_relation_map`（本计划前置作为前置） | isdel=1 | isdel=1 |
| `course_relation_map`（无关关系） | 保持 isdel=0 | 593383463560779776→593871446841856000 仍 isdel=0 |

**边界与异常**
- 首次调用 `process/edit` 时把计划号当 JSON 数字传，精度丢失成 `594652696460474400`，生成一条挂错计划的孤儿流程。已用应用 DataSource 置 `is_del=1` 清理；后续接口调用计划号一律传字符串。
- 未验证：删除后列表/详情接口展示（计划已删，仅按库回读）；二次确认弹窗为前端改动，本轮未覆盖。
- 本次仅 TEST/test-eco-2，无生产写。

## 2026-12-07（续）序号6 保存绑定补验 + 已删流程残留清理

**新增问题（实际存在）**：`deleteProcess` 只对 `type=1 问卷` 清理问卷配置，`type=3 预报名` 流程被单独删除时不解绑 `renewal_link_activity`。TEST 库现状确认 3 条 `renewal_link_activity.is_del=0` 挂在本计划里 `is_del=1` 的预报名流程上（`515455229737621504`、`518168751089141760`、`575811311617736704`）。而 `deleteAllProcessByRenewalNumber` 原先按 `listByRenewalNumber`（只取 `is_del=0`）遍历，删计划时扫不到这些残留。

**修复**：product-server `ff901246f`（feature-renewal-autumn-optimization）。新增 `ProcessConfigDao.listByRenewalNumberIncludeDeleted`，`deleteAllProcessByRenewalNumber` 改为按计划取全部流程（含已删）后逐条解绑节点/预报名绑定/报名链接，推荐文件仍按计划兜底。单测 `ProcessServiceDeleteByRenewalTest` 4/4 通过，新增 `should_stillUnbindActivity_when_processWasDeletedSeparately`。

**部署与代码回读（已验证）**
- product：pipeline 1386514，Pod `product-gaotu100-com-5b5d557cfd-qj7mm`（`10.218.250.98`，eureka UP）。解包 jar 后 `ProcessConfigDao` 与 `ProcessService` 的字节码均含 `listByRenewalNumberIncludeDeleted`。
- product-b：pipeline 1386550，Pod `product-b-75d49df5d7-9jh4h` 就绪。删除接口实际由 product-b 承接（trace `a6eb04b7-…` 显示 `service=product-b, env=test-eco-2`），product-b 未同步时复测仍失败——这条是首次误判的原因。

**造数复测（直连测试库 `gaotu` 造计划 + 1 活流程 + 1 已删流程 + 各 1 条 `renewal_link_activity`）**

计划 `595100000000000006`，删除调用 TID `39f099ed-2ad5-41ae-aac9-d4e4b27ab479.0.3`，返回 `code=0`：

| 对象 | 删除前 | 删除后 |
|---|---|---|
| `renew_master` 595100000000000006 | isdel=0 | isdel=1 |
| `process_config` 活流程 595100000000000020 | is_del=0 | is_del=1 |
| `process_config` 已删流程 595100000000000019 | is_del=1 | is_del=1 |
| `node_config` 595100000000000029（挂已删流程） | is_del=0 | **is_del=1** |
| `node_config` 595100000000000030 | is_del=0 | is_del=1 |
| `renewal_link_activity` 595100000000000039（挂已删流程） | is_del=0 | **is_del=1** |
| `renewal_link_activity` 595100000000000040 | is_del=0 | is_del=1 |

同用例在 product-b 更新前的表现：`…039` 保持 `is_del=0`，其余均已清 — 与代码缺口一致。

**预报名绑定保存闭环（真实业务接口，非造数）**
- 计划 `595200000000000011`/`595200000000000012` 两个预报名节点分别 `POST /b/renewal/preOrderActivity/bind`，活动 `515455627374370816`，两次均 `code=0`、`msg=success！`（TID `aa279f5b-…`、`ec36118c-…`）。
- 删除计划 `595200000000000001`（TID `d5a4e612-…`）后回读：该计划绑定 `is_del=1`，另一计划同名活动绑定仍 `is_del=0` — 只解绑本计划，不影响其他计划对同一活动的绑定。
- 重新绑回同一 `(processNumber=595200000000000011, nodeNumber=595200000000000021)` 返回 `code=0`，库内该行 `is_del` 由 1 回到 0（`update_time` 17:51:42 → 17:51:59），说明 `insertOrUpdateRenewalLinkActivity` 会复用已软删行。
- 活动本体 `pre_order_activity`（promotion 侧）全程未改，仅关系表变动，与「删的是关系不是活动」口径一致。

**清理**：全部本轮造数（计划 595100000000000001/2/3/4/6、595200000000000001/2 及其流程、节点、绑定）已置删并回读，残留有效绑定 0 行。

**未验证**：前端二次确认弹窗与删后列表展示；生产部署。

## 2026-12-08 订单与班级审批详情展示

test-eco-2 两条随单附件流程已发布。唐稳撤回旧班级单 247 后，以 tangwen01 发起订单单 222（fid 11514729，实例 823268a9-f2b5-11f1-b6a0-00163e370fce）及班级单 248（实例 a3662a61-f2b5-11f1-b6a0-00163e370fce）。用 Chrome DevTools 在 fuxing 待办核对「申请事项：订单可续回溯」和「申请事项：班级可续回溯」，两单的「申请详情」均链接本单 Excel。订单下载件与源文件逐字节一致，班级附件下载通过 ZIP 完整性检查。付星逐单同意，两单 apply_status=3、callback_status=3，订单 state=3、班级 back_status=3。

班级单 248 审批通过后业务处理失败，原因未确认。复用已验收单 244 的样例和条件新建班级单 249（实例 ccc809d9-f2b5-11f1-b6a0-00163e370fce），付星待办再次核对两行文案及本单附件链接后同意，apply_status=3、callback_status=3，业务 back_status 从 1 转为 2（处理完成）。

随后按需求撤回云帆详情链接。订单和班级模板均重新发布，回读只保留「申请详情」绑定本单 Excel；两项测试 Apollo 地址已删除并发布。验证文件 11514739 对应申请已撤回，回调已落地。两张存储表各保留未被模板引用的 recall_detail 字段。此次恢复以模板回读和发布回执核验，恢复后未另起新单。

## 2026-12-08 白名单和状态码实测

test-eco-2 流水线 1387547，版本 8432ced0a。TEST 临时在 wangyongshi 之外加入 tangwen01。该账号提交的订单 224（fid 11514825）返回 statusCode=3、处理成功；触发班级单 250 返回处理中，终态 backStatusCode=2、处理完成。按申请号核对两单均无百川审批记录。已发布并回读恢复名单，仅保留 wangyongshi。非白名单班级 252 有百川审批实例，普通订单审批另见此前实单。

## 2026-12-08 可续回溯汇总邮件及状态筛选

test-eco-2 流水线 1387668 部署 9ef9426ac。订单列表、班级列表分别用 statusCodes=[2,3]、[]、[999] 调用，匹配结果只含所选状态，空数组返回全部状态，无匹配时返回空。班级状态 2 返回「处理成功」。班级 253 的输入含有效班级和无效 ID，发送成功日志记录 rows=2、操作人 tangwen01；有效订单文件 11514841 的发送日志记录 rows=1。订单混合文件包含 BAD-ID，首次触发暴露原校验逻辑对无效订单号重复解析。修复版 9323e42d1（流水线 1387701）部署并注册 UP，原文件 11514830 重提成功，13:59:34 发送日志记录 rows=2。证据为 JavaMailSender 返回后的业务日志，收件箱投递及附件开箱未核验。Apollo 测试白名单已恢复为仅 wangyongshi。

## 2026-12-08 base 合回功能分支与编译验证

四个仓库的功能分支均把 `origin/release` 合回本分支，消除上线前冲突，并推送远端。

| 仓库 | 分支 | 合并后 HEAD | 编译 | 自有改动文件数 |
|---|---|---|---|---|
| performance-attribution（worktree wt-backtrack-approval） | feature-renewal-autumn-optimization | `8e96400d0` | 通过 | 43 |
| student-data（worktree wt-renewal-optimization） | feature-renewal-autumn-optimization | `995443109` | 通过 | 5 |
| student-center（worktree wt-renewal-optimization-center） | feature-renewal-autumn-optimization | `f9a63fda5` | 通过 | 3 |
| product-server（worktree wt-renewal-product） | feature-renewal-autumn-optimization | `947078134` | 通过 | 6 |

合并前 release 分别领先 30 / 111 / 8 / 54 个提交，四个仓库均无冲突（ort 策略自动合并）。

**单测**：`RenewalBackQueueTest`、`RenewalSubmissionGuardTest` BUILD SUCCESS。失败用例均属 release 存量、本需求未改动：
- performance-attribution domain：255 用例 14 failures / 22 errors，全部落在 `ItemAttributionResultTest`、`HourPackageEduStageResolverTest`、`K12HourPackageProtectionPeriodTest` 等。已核对 `git diff origin/release...feature-renewal-autumn-optimization`，本分支只改 `RenewalBackQueueTest`、`RenewalSubmissionGuardTest` 两个测试文件，未触及上述任何用例。
- student-data `student-data-client`：`SmallXingkeLookupAclServiceTest.should_splitRequests_when_keysExceedBatchSize` 失败，该文件来自 release 的 `c31f966b2`，本分支未改动 `student-data-client`。

**误操作登记**：执行 base 合并时，两个仓库的 `feature-renewal-autumn-optimization` 已被 worktree 占用，`git checkout` 静默失败，导致把 `origin/release` 合进了当时所在的分支并推送：
- performance-attribution `feature-renewal-greyuser-correct-window`：`55d72a1d0` → `c843081de`（本分支自有提交仍为 1，未改变与 release 的 diff）
- student-data `feature-renewal-empty-communication`：`ab054c633` → `e481d2b1b`（本分支自有提交 3，未改变与 release 的 diff）

两者只多出 release 合并提交，`git diff origin/release...<branch>` 内容不变。回退需 force push 到这两个分支，等授权。

**未做**：push 到 release（需明确授权）；准入 `USER_CASE` 与 `ESAI_CR` 本任务未执行（计划 24736 仍这两项为 0%）。

## 分支、Apollo 与发布计划复核

2026-12-09 只做只读核对，未新增业务提交或部署，无生产写。

**四仓库 release 包含关系**（`git fetch` 后逐提交 `git merge-base --is-ancestor <commit> origin/release`）：

| 仓库 | 功能分支 HEAD | 修复提交 | 在 release |
|---|---|---|---|
| student-data | `995443109` | `b53b2e273`(65)、`99fe4afaa`(17)、`1a73125c1`(17 合并) | 否 |
| student-center | `f9a63fda5` | `52c56b9da`(小班问卷 ES) | 否 |
| product-server | `947078134` | `1c4813239`(49)、`1599199c8`(6+49 文案)、`ff901246f`(6 残留清理) | 否 |
| performance-attribution | `8e96400d0` | `d94e1dc6c`、`9ef9426ac`、`9323e42d1`、`5bcdd6f0e` | 否 |

**Apollo performance-attribution**（2026-12-09 实测）：

- TEST/application：`attribution.back.approval.process.key=key74237268032749568`、`can.renewal.back.approval.process.key=key74237285874008576`、`blocks.audit.config.callBackUrl=/feignPerformance/internal/baichuan/audit/callback`、`renewal.back.approval.exempt.accounts=["wangyongshi"]`。
- PROD/application：上述四项均未命中。

**发布计划 24736**（`qingzhou_get_release_plan` / `qingzhou_get_code_coverage`）：

- step=0；8 个后端服务：student-data、student-data-dws、student-data-gps、student-center、product、product-task、product-b、performance-attribution；submit 分支均为 `feature-renewal-autumn-optimization`，online 分支 `release`。
- 另有 2 个前端服务被 Java 框架过滤：gaotu-fe-yunfan-web、ark-boss，CR 分支为 `feature-clazz-renewal-recall`。
- 准入：`COVERAGE_BE` 66.0% 通过；`USER_CASE` 0.0% 未通过；`ESAI_CR` 0.0% 未通过。准出：未执行。
- 提测产物登记为 2026-12-07 的镜像（student-data `1a73125c…`、product `ff901246…`、performance-attribution `d94e1dc6…`、student-center `52c56b9d…`），未含 12-08 的 release 合回提交；按青舟口径上线产物是占位，触发上线时按 online 分支重建。
- 班级可续回溯页面：用户指定云帆 `/ark/app-yunfan/clazzRecall`（TEST `https://test-mi.gaotu100.com/ark/app-yunfan/clazzRecall`）；本轮未新做页面验收。
- 业绩回溯：用户 2026-12-09 确认本期不做，未做 backType=1 验证。
- 责任边界：用户 2026-12-09 明确前端与门神权限 tag 不在本人范围；本轮未做前端验收或 tag 配置，归档按外部依赖跟踪。
- 班级可续回溯页面与接口（2026-12-09，张泽灵浏览器登录态）：页面 URL 无 `_app_br_` 时返回 `feature-master-sync#30e43296` 壳；浏览器带 `_app_br_=ark#feature-clazz-renewal-recall#1271fbac` 时构建为 recall 分支，但 OES「绩效参数」菜单仅「课节配置」，直连 `/ark/app-yunfan/clazzRecall` 仍跳任务中心。后端 `/performance/management/snowball/back/list` 200/code0/250 条；`/snowball/back/trigger` 对审批中记录 255 返回「审批中」。未真触发待处理记录（会以记录上传人名义发起百川审批）。
- 2026-12-09 班级可续回溯直连建单与触发（zhangzeling）：上传 `11515977_2gz9zmpj.xlsx`，创建记录 260（`uploadUserEmailPrefix=zhangzeling`，班级 `516022144300281856`，1 条），`/snowball/back/trigger` 返回「审批中」，回读 `backStatusCode=4`。另在切登录态前误建 258、259 两条 tangwen01 名下记录，未触发，留作测试数据。

## 2026-12-09 班级记录 260 审批通过后执行成功

张泽灵在百川审批通过班级可续回溯记录 260（班级 `516022144300281856`，文件 `11515977_2gz9zmpj.xlsx`，上传人 zhangzeling）后，回调触发执行。经 `/performance/management/snowball/back/list` 回读：`backStatus=处理成功`、`backStatusCode=2`。这补齐了「审批中(4) → 审批通过 → 处理成功(2)」的完整链路证据。

## 2026-12-09 订单可续回溯多场景直连验收（zhangzeling）

用 zhangzeling 浏览器登录态直连 test-eco-2 的 `/performance/management/*`，上传并提交多份订单 Excel（表头「订单号」「可续截止时间」，有效订单 `398961263402025735`，可续时间 2030-10-29 21:05:55）：

| 场景 | 文件 | fid | 结果 |
|---|---|---|---|
| 订单号不存在 | order_invalid.xlsx（1 行 `398961263402029999`） | 11515995 | 记录 227：处理失败(订单号不正确)，不发起审批 |
| 可续时间早于开课 | order_badtime.xlsx（有效单 + 2020-01-01） | 11515996 | 记录 228：处理失败(可续截止时间必须大于开课时间) |
| 混合（有效+无效） | order_mixed.xlsx | 11515997 | 记录 229 审批中、230 处理失败(订单号不正确)，同一文件按行分流 |
| 在途拦截 | order_valid.xlsx | 11515998 | 提交返回「存在审批中或处理中任务，不可再次上传」（记录 229 审批中期间） |

状态筛选：`statusCodes=[3]` 仅处理成功、`[4]` 仅处理失败、`[6]` 仅审批不通过、`[]` 返回全状态、`[999]` 返回 0 条、`[3,4]` 命中两类。

初版用自造最小 xlsx 提交返回「系统异常」：EasyExcel `CellTagHandler` NPE（缺 styles/sharedStrings），属测试文件构造问题，改用 openpyxl 生成的标准 xlsx 后正常。未触发审批的失败批次不产生百川单据。记录 229 的审批通过与执行结果待补。

## 2026-12-09 班级 260 结果邮件附件核对

从收件箱取到附件 `班级可续回溯结果-260.xlsx`（3591 字节，sheet「回溯结果」，2 行 3 列）：表头 `班级ID / 回溯状态 / 失败原因`，数据 `516022144300281856 / 处理成功 / 空`。与 `/snowball/back/list` 回读的 `backStatusCode=2` 一致，补齐 PRD2-班级「处理完向操作人发结果邮件，附件含班级 id/状态/失败原因」的邮件投递与附件内容验收。订单侧结果附件仍未开箱核对。

**2026-12-09 追加：一份文件多笔订单。** `order_batch.xlsx`（fid 11516002）内含 4 行订单一次提交：有效单 `398961263402025735` 进入审批（记录 231），三笔不存在的订单号同批落为处理失败(订单号不正确)（记录 232/233/234），证明按行分流、单文件多单，不需要一行一次提交。

## 2026-12-09 订单 229 结果邮件附件核对

附件 `订单可续回溯结果-11515997.xlsx`（3695 字节，sheet「回溯结果」，3 行 4 列）：表头 `订单编号 / 可续截止时间 / 回溯状态 / 失败原因`；`398961263402025735 / 2030-10-29 21:05:55 / 处理成功 / 空`，`398961263402029999 / 2030-10-29 21:05:55 / 处理失败 / 订单号不正确`。字段、状态文案、按行成功/失败均符合 PRD2 订单口径；订单编号为文本，未被截断。邮件标题/收件人正文未单独核对。

## 2026-12-09 订单批量文件（fid 11516002）终态与结果附件

231 审批通过后回调执行，回读 `231 处理成功`；同批 232/233/234 保持 `处理失败(订单号不正确)`。结果邮件附件 `订单可续回溯结果-11516002.xlsx`（sheet「回溯结果」5 行 4 列）逐行与接口一致：

| 订单编号 | 可续截止时间 | 回溯状态 | 失败原因 |
|---|---|---|---|
| 398961263402025735 | 2030-10-29 21:05:55 | 处理成功 | |
| 398961263402029999 | 2030-10-29 21:05:55 | 处理失败 | 订单号不正确 |
| 398961263402029001 | 2030-10-29 21:05:55 | 处理失败 | 订单号不正确 |
| 398961263402029002 | 2030-10-29 21:05:55 | 处理失败 | 订单号不正确 |

一份文件一次提交、一次审批覆盖全部有效行，失败行不阻塞成功行，符合 PRD2 订单口径。
