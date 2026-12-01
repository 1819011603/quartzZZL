# 非知识库迁移验收与上线建议

## 结论

13/13非知识库场景完成同JVM请求内隔离实测：旧模型访问器不可用时，真实本地配置、动态取数及LLM网关仍成功执行。目标TEST test-gtbg-dev-1，Pod student-data-64fb9795f8-l59hj，实时镜像feature-xuban-dify-offline-47b3dcb7-20261125005545。逐场景trace、输入输出和usage见[隔离结果](nonkb-isolation-results.md)及[机器证据](nonkb-isolation-results.json)。13条任务及13条结果已批量回读：应用绑定一致、成功状态、未删除。Arthas strict已恢复，服务已退出并确认端口拒绝连接。

这不是全进程Dify网络断开：局部Executor复制真实依赖，独立Router只保留网关，平台1/null/999负对照直接失败；13项移除显式platformType后成功。插件直接HTTP及网关内部不由此机制阻断，结合[完整静态审计](nonkb-dependency-audit.md)判断本批路径；未实际删除旧应用。

## 优先开启与生产条件

推荐在统计生产调用量后，从低量非知识库候选中选择一个；服务SOP不再固定首批，不固定首批：已有历史V2输入对照、本次旧访问器不可用隔离证据，以及补齐真实context后的页面同源请求和下游实收。当前生产可直接开启范围为**0项**，不是测试失败，而是生产准备未完成。

2026-11-30 20:11只读核实：生产ai_application缺gateway_core_prompt列；已发布agent迁移覆盖为{}，application消息格式未配置；独立网关凭据非空。必须先完成兼容DDL及本地提示词数据，按各正式application/agent填入模型、thinking、格式与平台覆盖，发布并回读，再分应用验证后开启。默认域名可来自代码，不把未显式配置当缺陷。详见[逐场景上线条件](nonkb-release-conditions.md)。本轮不执行生产变更。

切换前保存当前配置；旧路回滚需要旧Dify应用仍存在。本轮保留旧应用。将来删除后不能再以旧路作为回滚手段。代码回滚不会恢复已改配置或已写业务数据。

## 测试页实际覆盖

- HTML入口：/student-data/static/ai/ai-application.html，既有回读有效。
- 列表同源接口：trace ab87e8e1-b660-414b-abc2-2ce48fb43a9f.0.3，code0、24项；[证据](nonkb-page-list-evidence.json)。
- SOP完整context同源quickTest：trace4af27f81-55d0-4217-a9a1-1d16a938356b.0.3，code0、10项，127span无错误；system1275字符、user26086字符、usage16737。见[下游实收](nonkb-sop-complete-trace-review.md)。未操作浏览器UI，未通过页面逐项运行13个场景。
- 原SOP样本缺accountId/subClazzNumber导致部分取数失败、生成仍成功；补齐值来自真实业务取数，复验错误消失。不是迁移代码缺陷，未改代码。

## 等价性与边界

历史13项完整messages及有效thinking对照继续按各自版本复用；本次动态数据可能变化，不要求随机输出文本逐字相等。消息角色、顺序、系统提示词、参数默认值及业务消费契约才是对等判断依据。SOP隔离调用是V2显式prompt，页面自动取数是独立证据，不混称同次HTTP断网。

摘要本次使用独立UUID测试并成功；旧请求/tmp/nonkb-current-request.json与候选296704062812865536仍未确切关联，不重发、不据此报旧请求成功。该关联缺口不影响本次独立测试结论。

四个正式知识库应用及知识库检索继续暂缓，不计入本批13项。没有生产推理、生产写入、前端修改或旧应用删除；本轮无业务代码修正。迁移注意事项见[实践](migration-practices-current.md)。


既有输出风险：精品NPS落库使用原有tryToGetJsonAnswer，可能移除正文中“分析：”后的片段；本次diff该类仅新增usage字段，清理规则未改，不作为本次新增缺陷顺手修改。素养NPS终端捕获一字损坏，DB与LiteLLM完整content逐字一致，验收以后二者为准。
