# 首批：退费旅程分析（素养学部）

**先DDL、再提示词数据、再兼容代码、最后仅该agent平台覆盖和该应用消息格式；所有文件仅准备，未执行生产。SOP历史文件在history-sop-do-not-execute，禁止执行。**

application=261425336093323264；agent=261425291830803456；生产仅这一应用共享该agent（prod-vol-candidate-binding.txt）。只切素养旅程，不切精品旅程、SOP、其他应用或知识库。

## 具体执行与回滚

1. 00-precheck.sql前半段核对应用绑定/共享与列状态；当前缺列，01-schema.sql新增兼容nullable MEDIUMTEXT，走审批DDL流程。列已有则不重复ADD。
2. DDL后执行00后半段，导出旧值HEX/哈希与应用绑定作为执行时备份。仅预期NULL适用本补丁；非NULL时停止并重生成基于真实旧值的补丁，不能覆盖。02以十六进制写入精确UTF-8模板，条件限制应用+agent+isdel+旧NULL，事务中要求影响1行及目标哈希后人工COMMIT；否则ROLLBACK。模板不含动态输入。
3. 配置03两个JSON均按键合并增量，不能覆盖整张map；执行前保存最新已发布值及releaseKey，核对草稿无无关变更。先发布兼容代码后才切平台2，format必须同时具备。03仅有上述PROD ID，无TEST ID。
4. 04独立回读：2482字符、SHA256=34bef27068183572d86519a72e49fa55bba3873947618f9ca0b0f8786fde0592。代码SYSTEM_USER_FLAT额外追加一个换行形成外system，数据库保存原文不自行追加，内user仍保留本地原flat。
5. 回滚先按05 JSON说明撤回/恢复这两个目标条目，保留其他并发配置；再执行05 SQL按目标哈希保护恢复原NULL。不同旧值须以执行时备份恢复，不使用本NULL脚本。兼容列不删除，代码回滚不恢复数据或Apollo，已有业务结果不自动删除。旧路回退仍要求Dify应用/平台/凭据存在。

## 当前模型与模板基准

12月1日10:02生产Console素养应用spcAm3oupwKuWRMD8UV_38394780-f10a-4ca2-a7cd-1bc384bcc660，v3，updated_at1789972800，外system2482字符，与历史正式素养模板逐字相同；不是依据描述文字“精品”误选精品应用。当前model=deepseek-v4-flash-0731，enable_thinking=true、stop=[]；当前生产控制面重定向deepseek-flash且无redirectDefaultParams。目标deepseek-flash、thinking.enabled、stream=true、omitMaxTokens=true，不额外强加json_object。有效参数沿用已验收素养旅程，证据prod-suyang-model-redirect.json与suyang-baseline-check.json。空stop不传，不声明原始参数逐字一致。

本地prompt_config=256995455496404992，version字段256995455496404993，auto_use_current_version=1，原core/后处理/动态元数据不修改。当前外system与已验收旧messages外system加换行比较结果见suyang-baseline-check.json。13/13隔离结果复用主Worker已完成材料，不重跑模型。

## 低量依据与状态口径

见prod-call-volume.md/json：有界七日3224、状态1为3224，24h1562；最近队列调用11月30日22:52。主键有界限制保持，不能冒充全平台流量。CallStatusEnum在47b3dcb7明确NOT_CALLED=0、SUCCESS=1、FAILED=2；状态成功不是输出语义质量保证。统计latest_in_cohort是全部扫描队列最大时间，不是统一七日窗口最大时间；24h与七日窗口不同，不混用。

生产DDL/DML、发布、切换均未执行。需实际审批、执行后读回和运行验证，不因免测编排而省略前置。
