# 指标分析（metricAnalyse）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=metricAnalyse`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getMetricList`|POST|`/qingzhou/gapm/api/metric/getMetricList`|
|`getTagNameList`|POST|`/qingzhou/gapm/api/metric/getTagNameList`|
|`searchTagValueList`|POST|`/qingzhou/gapm/api/metric/searchTagValueList`|
|`getValueNameList`|POST|`/qingzhou/gapm/api/metric/getValueNameList`|
|`getMetricValueList`|POST|`/qingzhou/gapm/api/metric/getMetricValueList`|
|`getAggFunList`|GET|`/qingzhou/gapm/api/metric/getAggFunList`|
|`getAggMetricValueList`|POST|`/qingzhou/gapm/api/metric/getAggMetricValueList`|
|`getDistributionList`|POST|`/qingzhou/gapm/api/metric/getDistributionList`|

当前 student-data/prod 页面没有显示此 tab；仅保留前端条件功能候选，不属于本次可见页面已核验范围。
