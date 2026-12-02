# 应用配置（appConfig）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=appConfig`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getAppConfig`|POST|`/qingzhou/gapm/agent/config/searchConfig`|

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/gapm/agent/config/searchConfig`|`{"serviceId":"baijia.gaotu.Business.operation-workbench.student-data","eurekaName":"student-data"}`|200|
