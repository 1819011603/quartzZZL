# DB连接池（dbPool）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=dbPool`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getOpenIpList`|POST|`/qingzhou/gapm/collector/basic/open/ipList`|
|`getDbSourceList`|POST|`/qingzhou/gapm/collector/basic/open/connection/dbSourceList`|

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/gapm/collector/basic/open/ipList`|`{"serviceName":"student-data","startTime":1796195400000,"endTime":1796196360000,"metricType":1}`|200|
|POST|`/qingzhou/gapm/collector/basic/open/connection/dbSourceList`|`{"serviceName":"student-data","startTime":1796195400000,"endTime":1796196360000,"ip":"10.243.0.39"}`|200|
