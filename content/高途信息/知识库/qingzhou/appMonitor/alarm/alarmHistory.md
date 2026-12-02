# 操作记录（alarmHistory）

页面 `/#/bigAlarm/appMonitor/alarm?appNid=<应用标识>&environment=prod&activeName=alarmHistory`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`alarmUserAction`|GET|`/qingzhou/events/event/alarmUserAction`|

已实测的死信规则、屏蔽、暂停、操作记录参数和证据统一见 [告警排查方法](../../../青舟告警/告警屏蔽与暂停排查.md)，避免重复维护。

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|GET|`/qingzhou/events/event/alarmUserAction`|`{"size": ["10"], "num": ["1"], "startTime": ["1796140800000"], "endTime": ["1796227200000"], "appNid": ["baijia.gaotu.Business.operation-workbench.student-data"]}`|200|
