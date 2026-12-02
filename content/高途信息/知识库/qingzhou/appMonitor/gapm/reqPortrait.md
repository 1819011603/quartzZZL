# 请求画像（reqPortrait）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=reqPortrait`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`fetchChainList`|POST|`/qingzhou/gapm/api/chain/list`|

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/gapm/api/chain/list`|`{"serviceName":"student-data","startTime":1796194800000,"endTime":1796198400000,"timeRange":0,"selectTime":1796196266049,"dimension":0,"timestamp":1796194800000}`|200|
|POST|`/qingzhou/gapm/api/performance/ipList`|`{"serviceName":"student-data","startTime":1796194800000,"endTime":1796198400000,"timeRange":0,"selectTime":1796196266049,"dimension":0,"timestamp":1796194800000}`|200|
