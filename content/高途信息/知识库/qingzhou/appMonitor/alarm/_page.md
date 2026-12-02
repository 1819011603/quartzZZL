# 青舟应用监控 / 应用告警

路由：`/bigAlarm/appMonitor/alarm`。页面参数 appNid、environment、activeName。student-data appNid=`baijia.gaotu.Business.operation-workbench.student-data`。

来源：2026-12-02 线上前端发布资源与 Chrome DevTools 实际网络请求。通过 `chrome-devtools start --autoConnect` 复用本人日常 Chrome，页面显示张泽灵登录态。告警页当前 8 个 tab 均已打开；已实测页面只读查询，模板导入、编辑、删除、数据同步未执行。 每个 tab 的实测表包含方法、路径、请求参数和 HTTP 状态；HTTP 200 不等于响应一定有数据。

查询沿用 baijia-proxy Cookie 注入；不保存 Cookie、登录令牌或完整业务响应。修改/删除、流控保存、线程 dump 等操作不在普通页面只读核验中执行。

## tab 导航

|activeName|名称|接口清单|
|---|---|---|
|`alarmQuery`|告警查询|[告警查询](alarmQuery.md)|
|`earlyAlarmQuery`|预警查询|[预警查询](earlyAlarmQuery.md)|
|`alarmRule`|告警规则|[告警规则](alarmRule.md)|
|`alarmWay`|预警通知|[预警通知](alarmWay.md)|
|`alarmShield`|告警屏蔽|[告警屏蔽](alarmShield.md)|
|`alarmStop`|告警暂停|[告警暂停](alarmStop.md)|
|`alarmCheck`|告警覆盖自检|[告警覆盖自检](alarmCheck.md)|
|`alarmHistory`|操作记录|[操作记录](alarmHistory.md)|
