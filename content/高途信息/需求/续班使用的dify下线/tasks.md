# 当前任务

## 12 月 7 日待办

- [ ] 精品班退费根因于 16:49:55 切到新链路，生产 Apollo 20261207164954-release。模型 deepseek-v4-flash-0731，stream=true、thinking=enabled，两侧均未传 max_tokens、temperature、top_p、response_format。样本 84211032 的 system 2255 字符、user 3040 字符分别逐字一致。两侧均解析出 directReason 和 5 条 rationales，分类排序有所不同。复测 trace 7ccd3190-aef3-4675-b34b-619b21f07604.0.1。每 10 分钟观察一次，满一小时复核。
  - 17:00 首轮检查，15 笔成功、2 笔待处理、0 笔失败；随后回读的 16 笔成功结果均含 directReason 和 rationales。
  - 17:10 复查，切换以来累计 29 笔成功，结果表中失败和待处理均为 0。

- [x] 生产全量镜像 release-eb9074f4-20261207150540 已核验。主服务 prod 18 个、prod-1 2 个、DWS 16 个、GPS 9 个新版实例就绪。发布提交 eb9074f4 经 MR 1958 合入 master，合并提交 beaf4da6f，四条生产流水线均已收尾。
- [x] 生产 Apollo 已发布并回读画像、摘要的嵌套模板、requiredKeys 和 errorKeys，版本 20261207143037-release。
- [ ] 新版部署后回查正式调用、异常重试和成功回写。两项应用的生产 retry_times 都是 3。
- [x] 青舟免测编排 24797 准出强卡通过。已恢复原提测分支，三服务均部署 d3dad55c。告警 294368、294373 经核对与本次改动无关。后端报告 44495 对已合入的 release 无增量，青舟按通过处理。
- [ ] 其余 9 个非知识库应用逐项核对生产提示词、模型配置和非空样本；收集空输入样本后配置各自模板。
- [ ] 补素养退费旅程真实风险阶段样本。

## 历史任务清单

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
