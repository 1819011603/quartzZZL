# 链路上游：按接口查询调用方（upLink）

页面 `/#/bigAlarm/appMonitor/gapm?appNid=<应用标识>&environment=prod&activeName=upLink`。

证据级别：2026-12-02 Chrome DevTools 复用本人已登录 Chrome。下方“实测请求”为实际页面触发；其余候选接口未触发，不视为已核验。

|前端方法|HTTP 方法|前端请求路径|
|---|---|---|
|`getPearServiceNameList`|POST|`/qingzhou/gapm/collector/callTrace/getPearServiceNameList`|
|`getPerformanceIpList`|POST|`/qingzhou/gapm/api/performance/ipList`|
|`getCallTraceL1`|POST|`/qingzhou/gapm/collector/callTrace/getCallTraceL1`|
|`getCallTraceL3`|POST（默认，待抓包）|`/qingzhou/gapm/collector/callTrace/getCallTraceL3`|
|`getCallTraceTrendList`|POST|`/qingzhou/gapm/collector/callTrace/getTrendList`|

## 请求与阅读方式

已抓包确认 callType：上游=0，下游=1；不要传 activeName 字符串 upLink/downLink。静态代码的查询模型：serviceName、callType、pearServiceName、url、timeRange、startTime；部分下拉请求额外合并 selectTime。

- 实际请求 serviceName=`student-data`（页面传入已转换应用对象）；页面路由 appNid 则是完整应用标识，两个字段不能混用。
- getPearServiceNameList 查询对端应用候选；getCallTraceL1 返回汇总、接口行以及各接口行的 `subList` 上游列表。2026-12-10 实测展开接口行直接显示 `subList`，没有额外发 L3 请求；不要把这一层误当实例明细。getCallTraceL3 是更细实例查询的候选，趋势按钮调用 getTrendList。
- pearServiceName 是对端服务，pearIp 是对端实例，hostIp 是当前服务实例。上游表的 url 表示当前应用接口，下游表的 url 表示下游应用接口。
- 流控按钮会打开 Sentinel 配置，不属于链路只读查询；不要为了抓接口点击保存。

## Chrome DevTools 实测请求

|方法|路径|请求参数示例|HTTP 状态|
|---|---|---|---|
|POST|`/qingzhou/gapm/collector/callTrace/getPearServiceNameList`|`{"serviceName":"student-data","startTime":1796194800000,"endTime":1796198400000,"timeRange":0,"selectTime":1796196266049,"callType":0}`|200|
|POST|`/qingzhou/gapm/collector/callTrace/getCallTraceL1`|`{"serviceName":"student-data","startTime":1796194800000,"endTime":1796198400000,"timeRange":0,"callType":0}`|200|
|POST|`/qingzhou/gapm/collector/callTrace/getTrendList`|`{"serviceName":"student-data","callType":0,"pearServiceName":"汇总","url":"汇总","startTime":1796194800000,"timeRange":0}`|200|

## 查某个接口是否还有其他使用方

2026-12-10 已用 `student-center` 的 `POST /feign/studyData/userLessonList` 实测。这是 GAPM 的**运行时链路上游**，不是 API 文档、代码知识库或 AI 助手搜索。

1. 当前应用选择**被调用的服务**。查该接口应选择 `student-center`，而非从某条 trace 得到的调用方 `student-data`。
2. 选择环境、时间维度和开始时间；保留“应用”筛选为空，避免先把其他上游排除。
3. “应用接口”选择目标 path；URL 会增加 `selectUrl`。
4. 展开目标接口行，读取“上游应用”、请求数和“共 N 条”。不能把当前应用全部接口的上游下拉候选当成目标接口调用方。
5. 接口行的 `metrics.requestCount` 是总量；`subList[].pearServiceName` 与 `subList[].metrics.requestCount` 才是按上游应用拆分的量。

可直接打开的筛选链接：

- [student-center / userLessonList 链路上游](https://qingzhou.baijia.com/#/bigAlarm/appMonitor/gapm?appNid=baijia.gaotu.Business.operation-workbench.student-center&environment=prod&activeName=upLink&selectUrl=%2Ffeign%2FstudyData%2FuserLessonList)
- [student-data 链路上游](https://qingzhou.baijia.com/#/bigAlarm/appMonitor/gapm?appNid=baijia.gaotu.Business.operation-workbench.student-data&environment=prod&activeName=upLink)

这些链接固定应用、环境与接口，时间以页面实际选择为准；引用证据时另外写明时间窗。

### 已验证的最小只读查询

2026-12-10 Chrome DevTools 抓包确认，并经本机 Cookie 代理独立回读相同结果。`appNid` 是页面应用标识，API 中 `serviceName` 是探针服务名，不能互换。

```bash
curl -sk -x http://127.0.0.1:8888 \
  'https://qingzhou.baijia.com/qingzhou/gapm/collector/callTrace/getCallTraceL1' \
  -H 'content-type: application/json;charset=UTF-8' \
  --data-raw '{"serviceName":"student-center","startTime":1796882400000,"endTime":1796886000000,"timeRange":0,"url":"/feign/studyData/userLessonList","callType":0}'
```

参数含义：

| 参数 | 用法 |
|---|---|
| `serviceName` | 被调用的目标服务；该例为 `student-center` |
| `callType` | `0` 上游；`1` 下游 |
| `url` | 精确接口 path；不要只按 Java 方法名查询 |
| `pearServiceName` | 查全部调用方时不传 |
| `timeRange` | `0` 按小时，`1` 按日，均已实际切换页面并抓包验证；周/月枚举未核实 |
| `startTime` / `endTime` | 毫秒时间戳；例为北京时间 2026-12-10 14:00–15:00。选择小时/日聚合桶，跨多个桶时逐桶查询后合并 |
| `selectUrl` | 页面筛选链接参数；页面抓包 body 同时包含 `selectUrl` 和 `url`，独立回读已确认只传 `url` 即可筛选 |

该例返回 `code=200`，目标接口总请求 `11000`，`subList` 只有 `student-data` 一项、请求 `11000`、错误 `0`；UI 显示“共 1 条”。这是该时间窗的可见上游，不能据此断言永远只有这个使用方。

### 时间窗与空结果边界

- 要确认“是否还有其他使用方”，扩大到有业务覆盖的多个时间桶，再合并 `subList[].pearServiceName`；只看一条 trace 或当前一小时不足以覆盖低频调用。
- **日维度空不等于当天没请求**：2026-12-10 当前日桶返回空，但同日小时桶有数据。尚未完成的聚合、查询保留期和环境都可能影响可见性；遇空应先切小时或换已完成日期核对。
- 本次按日查 12 月 4–9 日有数据，12 月 3 日为空；未核实平台保留期，不能把空结果写成那天无流量。
- GAPM 是探针上报后的聚合记录。未接入、未上报、聚合延迟，以及平台采集/保留范围外的调用不在本查询保证内；报告应写“在指定环境与时间窗内未见其他上游”。
