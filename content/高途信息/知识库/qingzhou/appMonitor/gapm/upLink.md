# 链路上游（upLink）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=upLink`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getPearServiceNameList`|POST|`/qingzhou/gapm/collector/callTrace/getPearServiceNameList`|
|`getPerformanceIpList`|POST|`/qingzhou/gapm/api/performance/ipList`|
|`getCallTraceL1`|POST|`/qingzhou/gapm/collector/callTrace/getCallTraceL1`|
|`getCallTraceL3`|POST（默认，待抓包）|`/qingzhou/gapm/collector/callTrace/getCallTraceL3`|
|`getCallTraceTrendList`|POST|`/qingzhou/gapm/collector/callTrace/getTrendList`|

## 请求与阅读方式

已抓包确认 callType：上游=0，下游=1；不要传 activeName 字符串 upLink/downLink。静态代码的查询模型：serviceName、callType、pearServiceName、url、timeRange、startTime；部分下拉请求额外合并 selectTime。

- 实际请求 serviceName=`student-data`（页面传入已转换应用对象）；页面路由 appNid 则是完整应用标识，两个字段不能混用。
- getPearServiceNameList 查询对端应用；getCallTraceL1 查汇总/一级列表；展开接口行会调用 getCallTraceL3 查询实例层明细；趋势按钮调用 getTrendList。
- pearServiceName 是对端服务，pearIp 是对端实例，hostIp 是当前服务实例。上游表的 url 表示当前应用接口，下游表的 url 表示下游应用接口。
- 流控按钮会打开 Sentinel 配置，不属于链路只读查询；不要为了抓接口点击保存。

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/gapm/collector/callTrace/getPearServiceNameList`|`{"serviceName":"student-data","startTime":1796194800000,"endTime":1796198400000,"timeRange":0,"selectTime":1796196266049,"callType":0}`|200|
|POST|`/qingzhou/gapm/collector/callTrace/getCallTraceL1`|`{"serviceName":"student-data","startTime":1796194800000,"endTime":1796198400000,"timeRange":0,"callType":0}`|200|
|POST|`/qingzhou/gapm/collector/callTrace/getTrendList`|`{"serviceName":"student-data","callType":0,"pearServiceName":"汇总","url":"汇总","startTime":1796194800000,"timeRange":0}`|200|
