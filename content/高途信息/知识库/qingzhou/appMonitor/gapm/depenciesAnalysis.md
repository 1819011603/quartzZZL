# 依赖分析（depenciesAnalysis）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=depenciesAnalysis`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|

实际依赖拓扑入口是 `/qingzhou/mc/green/topology/list`；不要用问题分析的 fulltopo/cmdbtopo 代替此页。

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|GET|`/qingzhou/gapm/agent/heartbeat/getEnvNameList`|`无`|200|
|POST|`/qingzhou/mc/green/topology/list`|`{"id":"defaultstudent-data","serviceEnv":"default","serviceName":"student-data","recentHours":1,"layerCount":1,"entryName":""}`|200|
