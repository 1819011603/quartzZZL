# JVM（jvm）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=jvm`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getJvmIpList`|POST（默认，待抓包）|`/qingzhou/gapm/collector/jvm/getIpList`|
|`getJvmList`|POST（默认，待抓包）|`/qingzhou/gapm/collector/jvm/getJvmList`|
|`getPrometheus`|POST（默认，待抓包）|`/qingzhou/gapm/api/prometheus/metric`|
|`getGapmNamespaceList`|POST|`/qingzhou/gapm/api/prometheus/getNamespaceList`|
|`getContainerTypeList`|POST（默认，待抓包）|`/qingzhou/gapm/api/prometheus/getContainerTypeList`|

当前 student-data/prod 页面没有显示此 tab；仅保留前端条件功能候选，不属于本次可见页面已核验范围。
