# 问题分析（problemAnalysis）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=problemAnalysis`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getProblemList`|POST（默认，待抓包）|`/qingzhou/gapm/api/problem/list`|
|`getProblemFulltopo`|POST|`/qingzhou/gapm/api/problem/fulltopo`|
|`getProblemCmdbtopo`|POST（默认，待抓包）|`/qingzhou/gapm/api/problem/cmdbtopo`|
|`getProblemIpDistributed`|POST|`/qingzhou/gapm/api/problem/ipDistributed`|
|`getProblemTimeDistributed`|POST|`/qingzhou/gapm/api/problem/timeDistributed`|
|`listName`|POST（默认，待抓包）|`/qingzhou/gapm/api/problem/listName`|
|`getProblemIpList`|POST|`/qingzhou/gapm/api/problem/ipList`|
|`getProblemDetail`|POST（默认，待抓包）|`/qingzhou/gapm/api/problem/detail`|
|`getTypeList`|POST（默认，待抓包）|`/qingzhou/gapm/api/problem/slowErrorConfig`|

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/gapm/agent/config/searchFeConfig`|`{"serviceId":"baijia.gaotu.Business.operation-workbench.student-data","eurekaName":"student-data"}`|200|
|GET|`/qingzhou/gapm/api/trace/open/propertiesMapping`|`{"serviceName": ["student-data"]}`|200|
|POST|`/qingzhou/gapm/api/problem/ipList`|`{"serviceName":"student-data","filter":true,"dimension":0,"timestamp":1796194800000,"startTimestamp":1796194800000,"endTimestamp":1796198400000}`|200|
|POST|`/qingzhou/gapm/api/problem/timeDistributed`|`{"serviceName":"student-data","dimension":0,"timestamp":1796194800000,"startTimestamp":1796194800000,"endTimestamp":1796198400000}`|200|
|POST|`/qingzhou/gapm/api/problem/ipDistributed`|`{"serviceName":"student-data","dimension":0,"timestamp":1796194800000,"startTimestamp":1796194800000,"endTimestamp":1796198400000}`|200|
