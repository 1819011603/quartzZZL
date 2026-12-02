# 告警规则（alarmRule）

页面 `/#/bigAlarm/appMonitor/alarm?appNid=<应用标识>&environment=prod&activeName=alarmRule`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`newGetGapmRuleList`|GET|`/qingzhou/gapm/alarm/rule/green/getRuleList`|
|`newGetDefaultGapmRuleList`|GET|`/qingzhou/gapm/alarm/rule/green/getDefaultRuleList`|
|`getTraceAlarmConfigList`|GET|`/qingzhou/gapm/alarm/manage/green/getTraceAlarmConfigList`|
|`fetchJvmAlarmConfigList`|GET|`/qingzhou/gapm/alarm/manage/green/getJvmAlarmConfigList`|
|`queryMqAlarmRuleByCond`|POST|`/qingzhou/cmdb/green/alarm/queryMqAlarmRuleByCond`|
|`getLogList`|POST|`/qingzhou/tianyan/logsys/bizlogalarm/rule/query`|
|`getLogTemplateList`|POST（默认，待抓包）|`/qingzhou/tianyan/logsys/bizlogalarm/model/query`|
|`getThirdPlateMonitorList`|POST|`/qingzhou/tianyan/logsys/thirdparty/alarm/model/query`|
|`getNightingaleList`|POST（默认，待抓包）|`/qingzhou/tianyan/thirdsys/alarmcenter/thirdparty/nightingale/rule/open/query`|

已实测的死信规则、屏蔽、暂停、操作记录参数和证据统一见 [告警排查方法](../../../青舟告警/告警屏蔽与暂停排查.md)，避免重复维护。

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/tianyan/logsys/bizlogalarm/rule/query`|`{"appId":"baijia.gaotu.Business.operation-workbench.student-data","username":"zhangzeling"}`|200|
|GET|`/qingzhou/gapm/alarm/rule/green/getRuleList`|`{"appId": ["baijia.gaotu.Business.operation-workbench.student-data"]}`|200|
|POST|`/qingzhou/tianyan/logsys/thirdparty/alarm/model/query`|`{"subSys":"prometheusAlarmSys","pageDto":{"pageNum":1,"pageSize":10}}`|200|
|POST|`/qingzhou/cmdb/green/alarm/queryMqAlarmRuleByCond`|`{"appNid":"baijia.gaotu.Business.operation-workbench.student-data","env":"prod"}`|200|
