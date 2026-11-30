# 13项请求内隔离实测完成

目标：dev / test-gtbg-dev-1，student-data-64fb9795f8-l59hj，10.218.248.73；青舟实时镜像 feature-xuban-dify-offline-47b3dcb7-20261125005545。

13/13均经局部Executor调用成功、去除显式platformType，真实DB/Apollo/动态取数及网关依赖不替换。每项已通过返回messageId关联同trace LiteLLM完整请求/响应/usage。摘要使用独立新UUID，未重发原未知关联请求。

隔离对象由new创建；只复制明确依赖，不复制静态字段。Router的新map仅含平台2，fallback为空；平台1/null/999负对照均在Router抛NullPointerException，不具备可调用的旧访问器。这是经授权的null拒绝实现，并非模拟远端超时。

|场景|trace|tokens|结果|
|---|---|---:|---|
|用户画像|student-data.67911.17960407925010019|3661|网关成功，439字符|
|沟通摘要|student-data.67911.17960408417150038|2395|网关成功，371字符|
|服务SOP|student-data.67911.17960408742640055|9818|网关成功，1949字符|
|高中分层|student-data.67911.17960409257320082|4360|网关成功，101字符|
|精品根因|student-data.67911.17960409353860099|2378|网关成功，738字符|
|精品旅程|student-data.67911.17960409476020116|4463|网关成功，1001字符|
|精品课程体验|student-data.67911.17960409728700133|2740|网关成功，313字符|
|精品NPS|student-data.67911.17960409873880150|1288|网关成功，202字符|
|素养分层|student-data.67911.17960409986460175|4363|网关成功，103字符|
|素养根因|student-data.67911.17960410087180192|2333|网关成功，749字符|
|素养旅程|student-data.67911.17960410211180209|4548|网关成功，1002字符|
|素养课程体验|student-data.67911.17960410465640226|3010|网关成功，284字符|
|素养NPS|student-data.67911.17960410634180243|3800|网关成功，2237字符|

清理：Arthas strict由true临时改false，已恢复true并独立回读；共享Router回读平台[1,2]、DifyAccessor仍非空。未改共享bean/map、Apollo、生产或旧应用；无在途业务/脚本。局部对象没有注册到Spring或静态容器，不保证JVM立刻GC；Arthas已stop并独立验证8563拒绝连接。

边界：SOP为历史V2显式prompt，页面自动取数已另有证据，不重跑页面；其他动态取数依赖当前数据，不声称与历史快照messages完全相等；根因弱样本未作输出质量验收；文本格式保留原返回；独立Router不阻断插件直接HTTP、知识库Retriever或模型网关内部路由；结合静态审计，不宣称全网络Dify断开；未实际删除旧应用；生产无变更。

逐项请求、原响应、实收messages、usage、负对照与恢复证据位于nonkb-isolation-evidence/。本次只证明样本范围在旧模型访问器不可用时仍走真实网关，不将其冒充HTTP网络层断网，也不单凭此自动作生产上线放行。

## 最终数据库与退出回读

TEST ees_data只读批量回读13个唯一entryKey：任务13行、结果13行，每键各1行；应用绑定全部匹配、isdel=0、call_status=1/result_type=1（当前枚举成功）。11项落值与返回原文完全一致，精品NPS与既有tryToGetJsonAnswer清理后完全一致（会移除含分析标记的一段文本，未改此既有行为）；素养NPS落值与LiteLLM原始content逐字一致，Arthas终端捕获单字被替换字符污染，原终端文本不作字面相等依据。actual_query和result长度已记录。两表均无messageId列，未伪造数据库messageId比对。

Arthas stop关闭HTTP API，工具报无JSON；独立Pod exec随后确认8563 Connection refused，作为退出实证。strict此前已恢复true。局部对象未注册不保证立即GC。无在途操作，未新增模型调用。证据见nonkb-isolation-evidence/db-verification.json、db-readback*.json、arthas-stop-readback.txt。
