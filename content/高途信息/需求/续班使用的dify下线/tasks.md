# 当前任务

当前范围为13个非知识库场景；知识库及两降退费workflow不计入本批。历史15组输入对照不是最新独立性验收。

|事项|状态|证据或剩余条件|
|---|---|---|
|T-01 迁移diff及13场景依赖审计|已完成|artifacts/comparison/nonkb-dependency-audit.md；静态条件结论|
|T-02 下游输入与有效参数对照|已完成（有限样本）|artifacts/comparison/final-15-comparisons.json；仅前13项属于本批|
|T-03 13项旧访问器不可用实际验证|已完成（局部隔离）|nonkb-isolation-results.md/json；非全网断开；13任务/13结果已回读；strict恢复且stop端口拒绝连接|
|T-04 页面同源接口结果|已完成（列表及SOP子集）|SOP完整context trace4af27f81，非浏览器UI或13项页面覆盖|
|T-05 逐场景可开启范围、首选及上线条件|已完成|SOP为生产前置完成后首选，当前可直接开启0项|
|T-06 最终文档同步与回读|已完成|README/tasks/verify/coverage及原飞书已同步；最终revision见本次回读证据|
|T-07 摘要原请求关联|未完成|候选296704062812865536未确切关联，不重发；独立新隔离测试不等同旧请求重试|
|知识库正式迁移|暂缓|按最新要求继续Dify|
|生产切换上线|未执行|不在本轮生产只读授权内|
