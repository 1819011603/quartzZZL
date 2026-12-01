# 首批素养学部退费旅程分析上线前置材料（仅准备，未执行；材料待合流）

> 首批对象已由调用量统计改为：退费旅程分析（素养学部），PROD application=261425336093323264，agent=261425291830803456。原下方SOP材料仅作历史候选参考，不能按SOP对象执行；d5f701正在修订最终SQL/JSON，合流完成前不执行本目录旧SOP补丁。


## 先完成这些前置

代码基准47b3dcb7。2026-12-01 09:50 +0800生产只读取证：应用256919189386740736（服务SOP分析），agent256919048417231872；prompt_config256919141614666752，auto_use_current_version=1，版本字段256919141614666753。共享agent查询仅返回该应用，isdel=0。Apollo部门配置仅default=服务SOP分析，覆盖所有已有部门路径且满足业务触发条件的班级；不是单学部灰度。

1. 审批并执行01-schema.sql之前先运行00-precheck.sql，当前SHOW CREATE TABLE确实缺列；新Mapper无条件读取，因此DDL先于代码。MEDIUMTEXT nullable保留旧记录兼容；DDL工单算法/锁策略由数据库发布审核确认，本材料不假定无锁。
2. 核对原本地prompt_config与动态数据依赖继续保留。02-prompt-data.sql明确无DML：生产SOP真实入口AiSopAnalysisGenerator.java:117先生成actualQueryPrompt，:143调用V2；Executor.java:418保留flat，不读gateway_core_prompt，也不使用应用格式map。03-apollo-format-patch.json为空增量，**不要把它作为整键{}覆盖现有其他格式**。
3. 代码发布后，按03-apollo-override-target.json的PROD agent号合并ai.agent.accessor.override.map。当前已发布原值{}，目标文件在当前快照下恰是完整值；执行时再次读取最新值及草稿，只合并此agent，避免覆盖别人配置。未执行发布；不要改部门绑定、业务开关或其他agent。
4. 当前独立网关凭据非空证据见comparison/nonkb-prod-readiness-current.json（11月30）；不在材料包含密钥，执行前仍只确认来源/非空。生产鉴权没有推理验证。

## 准确场景与参数证据

当前首批是素养学部退费旅程分析；其外system DML及SYSTEM_USER_FLAT要求以合流后的最终材料为准，调用者生成业务query和动态上下文，含原服务规则数据；AiSopAnalysisGenerator.knowledgeBase是现有业务表视图配置，不是迁移重新引入Dify前置dataset。保留其原值。源码部门选择:171-197，缺部门路径跳过，default兜底；无二讲身份等既有跳过条件不改变。

生产绑定来自prod-sop-binding.txt，共享影响来自prod-sop-agent-usage.txt；已发布部门映射和原覆盖来自prod-apollo-before.json。SQL查询没有读取access_key。

目标model/params采用已验收TEST SOP有效覆盖：comparison/remaining-current-runs/after-apollo.txt中TEST SOP agent256325360053917696配置。只迁移参数到真实PROD agent号，不迁移TEST ID。model=doubao-seed-2-0-lite-260428，json_object、stream=true、omitMaxTokens=true，不加thinking.disabled。保留comparison/parameter-final-decisions.md明确的SOP response_format差异，不能宣称参数逐字等价。已有13项隔离验证由主Worker提供，本轮不重跑。

**模型基准已于2026-12-01 09:53 +0800只读闭合**：生产Console服务SOP分析应用`spcAm3oupwKuWRMD8UV_3efa158f-2ee6-4b39-b9ca-a064c34310b2`当前配置model.name直接为`doubao-seed-2-0-lite-260428`，provider为openai_api_compatible，completion_params仅stop=[]，updated_at=1789971957。首批补丁模型与当前原配置同名，并非本次主动换模型，不需要借“批准替代映射”解释。证据prod-sop-model-current.json。

历史TEST V2旧请求model为doubao/Doubao-Seed-1-6（trace315c294d-dbc3-4d8f-adc6-e036ad96d1e1.0.3），comparison/strict-v2-model-map.json记录2026-11-24生产控制面version35941已重定向到同一目标；本轮生产控制面只读仍确认此重定向且redirectDefaultParams=null，见prod-sop-redirect-current.json。不能将历史别名当成当前生产应用仍用旧名字的证据。本轮未取得控制面版本号，不编造；以查询时间及应用updated_at标识当前快照。

参数差异明确保留：当前生产completion_params只有空stop列表；目标省略stop，显式stream=true、response_format=json_object、omitMaxTokens=true，未强制thinking。空stop省略不提供终止串；json_object是迁移新增输出结构约束，已有parameter-final-decisions.md裁决与TEST验收支持，不能宣称原新参数完全相等。当前生产配置未显式thinking，不等于关闭；历史旧新SOP推理token非零支持保留默认行为，但未进行本轮生产推理。

SOP新同源接口与V2是否同一首批调用入口，以实际生产触发AiSopAnalysisGenerator V2为准，不能用测试页普通quickTest替代。

## 校验与回滚

执行后04-postcheck.sql验证列存在、本地应用/agent/prompt绑定未变、gateway_core_prompt为NULL（本批未写）。Apollo需回读已发布仅目标agent变化、其他项不变，服务加载后观察对应真实调用trace；生产业务验证需后续单独安排，本轮未执行。

执行前保存最新Apollo完整原值/发布版本，及本地应用与prompt配置数据备份（现有本批不改prompt数据）；快照已保留在本目录。05-rollback-apollo-snapshot.json是本轮读取的{}，不是无条件可覆盖脚本：回滚仅撤销本批目标agent变更，保留并发新增。原平台仍须查实际DB；撤覆盖恢复原路径需要旧Dify应用/平台/凭据持续存在。代码回滚不恢复Apollo或既有AI结果；05-rollback.sql故意不删新增兼容列，也不删除业务结果。

## 首批与后续13项分界

首批仅一个素养学部退费旅程agent（材料待合流，旧SOP段落不作为执行依据），无共享其他应用证据，不顺带开启其他非KB场景或4个知识库场景。普通链路的USER_FLAT/SYSTEM_USER_FLAT以及8项退费外system数据属于后续13项分批材料，不可套SOP V2。旧Dify应用不删除。

本目录全部是可审阅准备文件，生产DDL/DML/Apollo未执行、未上线、未调用生产推理。实际变更前最新值比对及参数基准版本确认不可跳过。
