# trace查询（traceQuery）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=traceQuery`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getTraceInfoList`|POST|`/qingzhou/gapm/api/trace/open/traceTree`|
|`getTraceTraceConfig`|GET|`/qingzhou/gapm/api/trace/open/traceConfig`|
|`getStaticTraceTree`|POST（默认，待抓包）|`/qingzhou/gapm/api/trace/open/statisticTraceTree`|
|`getTraceInfoMapping`|GET|`/qingzhou/gapm/api/trace/open/propertiesMapping`|
|`getTraceTopo`|POST（默认，待抓包）|`/qingzhou/gapm/api/trace/open/traceTopology`|

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|GET|`/qingzhou/gapm/api/trace/open/traceConfig`|`{"serviceName": ["student-data"]}`|200|
|GET|`/qingzhou/gapm/api/trace/open/propertiesMapping`|`无`|200|
|POST|`/qingzhou/gapm/api/trace/open/traceTree`|`{"traceId":"arch-qingzhou-gateway.60.17961950715033950","serviceName":"student-data","serviceRelatedOnly":false,"slowOrErrorOnly":true,"costTime":50,"excludeMq":true}`|200|
