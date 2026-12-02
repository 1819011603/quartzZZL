# 实时性能分析（performance）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=performance`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getPerformanceList`|POST|`/qingzhou/gapm/api/performance/list`|
|`getPerformanceListPage`|POST|`/qingzhou/gapm/api/performance/list`|
|`getPerformanceTrend`|POST|`/qingzhou/gapm/api/performance/listTrend`|
|`getPerformanceIpList`|POST|`/qingzhou/gapm/api/performance/ipList`|

## 参数与排查

静态调用样例出现 pageIndex、pageSize、serviceName、dimension、timestamp、type、sortDirect、sortField；部分查询叠加时间窗、IP 和接口筛选。示例 type=http_call、sortField=correctQps，不能把它们硬套到所有调用类型。列表、趋势、IP 下拉应使用一致环境和时间范围。精确参数以登录后抓包为准。

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/gapm/api/performance/ipList`|`{"serviceName":"student-data","dimension":0,"timestamp":1796194800000}`|200|
|POST|`/qingzhou/gapm/api/performance/list`|`{"serviceName":"student-data","dimension":0,"timestamp":1796194800000}`|200|
