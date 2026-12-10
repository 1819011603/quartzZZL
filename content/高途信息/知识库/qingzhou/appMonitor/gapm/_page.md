# 青舟应用监控 / GAPM

路由：`/bigAlarm/appMonitor/gapm`。页面参数 appNid、environment、activeName。student-data appNid=`baijia.gaotu.Business.operation-workbench.student-data`。

来源：2026-12-02 线上前端发布资源与 Chrome DevTools 实际网络请求。通过 `chrome-devtools start --autoConnect` 复用本人日常 Chrome，页面显示张泽灵登录态。当前 student-data/prod 可见 11 个 tab 均已打开，列表请求与上下游趋势、trace 搜索已触发；未显示的条件 tab、实例明细和线程 dump 等未触发接口仍保留为静态候选。 每个 tab 的实测表包含方法、路径、请求参数和 HTTP 状态；HTTP 200 不等于响应一定有数据。

查询沿用 baijia-proxy Cookie 注入；不保存 Cookie、登录令牌或完整业务响应。修改/删除、流控保存、线程 dump 等操作不在普通页面只读核验中执行。

## tab 导航

|activeName|名称|接口清单|
|---|---|---|
|`performance`|实时性能分析|[实时性能分析](performance.md)|
|`upLink`|链路上游|[链路上游](upLink.md)|
|`downLink`|链路下游|[链路下游](downLink.md)|
|`problemAnalysis`|问题分析|[问题分析](problemAnalysis.md)|
|`reqPortrait`|请求画像|[请求画像](reqPortrait.md)|
|`depenciesAnalysis`|依赖分析|[依赖分析](depenciesAnalysis.md)|
|`jvm`|JVM|[JVM](jvm.md)|
|`automated`|自助分析|[自助分析](automated.md)|
|`traceQuery`|trace查询|[trace查询](traceQuery.md)|
|`dbPool`|DB连接池|[DB连接池](dbPool.md)|
|`threadStack`|线程堆栈|[线程堆栈](threadStack.md)|
|`appConfig`|应用配置|[应用配置](appConfig.md)|
|`sessionTrack`|会话追踪|[会话追踪](sessionTrack.md)|
|`sessionSearch`|会话查询|[会话查询](sessionSearch.md)|
|`metricAnalyse`|指标分析|[指标分析](metricAnalyse.md)|
|`funnelAnalyse`|漏斗分析|[漏斗分析](funnelAnalyse.md)|

## 参数与定位要点

- 路由 appNid 为完整应用标识，性能和链路后端 serviceName 为目标探针服务名（已实测 `student-data`、`student-center`）。
- 上游 callType=0，下游=1。按小时实测 timeRange=0；性能 dimension=0、timestamp 为整点毫秒。其他时间维度不能猜枚举。
- trace 查询选择入口服务，关闭 slowOrErrorOnly，costTime=0 可避免过滤正常短调用。
- 查“某个接口有哪些调用方 / 是否有其他使用方”先用 [链路上游](upLink.md)：当前应用选被调用服务，保持上游应用筛选为空，按接口 path 过滤并展开接口行读取 `subList`。2026-12-10 已补 `selectUrl` 直链、最小只读请求、日/小时聚合与查空边界。
- 当前可见 tab：problemAnalysis, performance, upLink, downLink, reqPortrait, automated, depenciesAnalysis, traceQuery, dbPool, threadStack, appConfig。JVM、会话、指标、漏斗属于条件候选，本次未显示。
- 浏览器连接先检查 status 的 args 是否为 --auto-connect，并确认已有日常标签页；默认 --viaCli 连接不是本人 Chrome 的证据。新开独立实例必须使用本地代理携带已有 Cookie，不再要求重复登录；不把 Cookie 写入知识库。
