# 隔离实例现成入口核查

2026-11-30，仅本地工具与既有记录只读；未部署、未查生产、未修改配置/helper。

结论：已找到其他TEST泳道的历史实例记录及现成泳道查询/镜像复用工具；未找到本需求已经准备好的专用独占隔离实例，也未找到固定提交47b3dcb7的请求级Dify阻断开关。独占性未核实是证据缺口，不是外部阻塞或权限不足。

## 实际依据

- `remaining-current-runs/current-pods.txt`存有8个student-data历史Running/UP实例，包括test-gtbg-dev-2 (student-data-669b6cd9f-fstvr, 10.218.249.162)及test-eco-1/3/5/8/9/10。该记录的dev-1为10.218.249.191，已与当前主Worker提供10.218.248.73不同，明确不能当当前库存或空闲证明。没有分支/commit/使用者/独占信息。
- 本地`~/.local/mcp-servers/qingzhou_deploy.py:1776`有qingzhou_env_branch；`:190`有qingzhou_get_env_id；`:1840`有qingzhou_redeploy，可显式dry_run=true查看复用镜像请求。默认redeploy会写，不能省dry_run。镜像复用能力不证明目标泳道空闲；本轮均未执行。
- `~/.local/mcp-servers/baijia_invoke.py:766`的_pick_instance按泳道后缀/metadata匹配，找不到则取首个UP；`:779`invoke_feign没有指定Pod IP参数。因此传traffic_env不能作为严格隔离保证，必须检查实际返回目标。ACL登录失败还可能回退网关，需核对最终实例。
- 固定提交`domain/ai/core/agentaccess/AiAgentAccessHelper.java:33、43、62`使用共享domain拼/chat-messages，未从请求头/ThreadLocal/command读取Dify地址或故障注入标记。同步方法参数仅accessKey/prompt/userTag/runUser。`SyncRequestTaskCommand`平台覆盖只是选路，不阻断Dify；不能用platform=2冒充不可用实验。
- deploy-image、baijia-invoke技能仅提供部署、泳道和直连能力，没有描述按单请求阻断指定外呼的能力。当前网关apiKey非空由主WorkerArthas证据确认，已stop；本轮不重复读取。

## 最小可操作路径

1. 优先复用当前已部署47b3dcb7的dev-1进行网关正常路径证据收集，不改共享helper；这只能证明正常配置独立调用路径，不是Dify不可用实验。
2. 若必须做真实不可用实验：先用现成只读env_branch/Pod查询确认候选dev-2或其他TEST泳道当前分支、版本与用途。已有记录足以提供候选，尚不足选定独占目标。核实后可按显式镜像复用路径准备专用实例，并在该隔离实例配置不可达Dify地址；本轮范围禁止执行部署或配置写，故只给路径，不宣称已准备好。
3. 不新增实例的请求级故障注入目前无现成入口证据；若选此路径，需要主Worker另行实现TEST限定、请求限定的失败钩子（命中旧访问器直接失败），且异步链路显式传播标记。不能使用共享字段短暂改坏再恢复来假装请求隔离。

本任务交付为能力核查，已完成。需主Worker选择复用核实后的隔离泳道或实现请求级钩子；不是要求用户重新授权。无在途操作。
