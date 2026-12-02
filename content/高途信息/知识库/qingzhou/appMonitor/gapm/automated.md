# 自助分析（automated）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=automated`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getAutomatedList`|POST|`/qingzhou/gapm/api/selfHelp/performance/list`|
|`getAutomatedDetail`|POST（默认，待抓包）|`/qingzhou/gapm/api/selfHelp/performance/detail`|
|`getAutomatedCountDetail`|POST（默认，待抓包）|`/qingzhou/gapm/api/selfHelp/performance/spanList`|
|`getAutomatedIpList`|POST|`/qingzhou/gapm/api/selfHelp/performance/ipList`|
|`getOpNameList`|POST（默认，待抓包）|`/qingzhou/gapm/api/selfHelp/performance/nameList`|
|`getOpTypeList`|POST（默认，待抓包）|`/qingzhou/gapm/api/selfHelp/performance/typeList`|

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/gapm/api/selfHelp/performance/ipList`|`{"serviceName":"student-data","aggregateName":false,"startTime":1796195400000,"endTime":1796196360000}`|200|
|POST|`/qingzhou/gapm/api/selfHelp/performance/list`|`{"serviceName":"student-data","aggregateName":false,"startTime":1796195400000,"endTime":1796196360000}`|200|
|GET|`/qingzhou/gapm/api/trace/open/propertiesMapping`|`无`|200|
