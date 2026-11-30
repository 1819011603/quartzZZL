# SOP 补全context后的下游取证

trace `4af27f81-55d0-4217-a9a1-1d16a938356b.0.3`，TEST test-gtbg-dev-1。已取得同trace、service=litellm的完整 Chat_completion request 和 Stream response。模型 doubao-seed-2-0-lite-260428，返回JSON可解析，sopAnalysisItemList共10项，finish_reason=stop。

请求角色及字符数：[('system', 1275), ('user', 26086)]。参数stream=true、response_format=json_object；usage见独立证据summary.json及litellm-response.json。

调用树spanCount=127，returned=110，errorSpanCount=0；此前失败的AiLearningSituationClaimer、StudentExamInfoClaimer、FirstCallTaskClaimer、RenewalFeaturePromptDataClaimer在本次树中均为error=false。仅说明缺字段异常已消除，不把空数据自动视为业务完整。

相对原缺字段页面样本：system相同=True，user相同=False。context补齐后动态数据改变，输出从9项变10项不能仅用随机性解释。历史V2输入是显式prompt，本次是页面自动取数，不能机械判等。

原缺字段样本原位保留；新证据在nonkb-sop-complete-trace-evidence/。LiteLLM实例litellm-b8996755-np2vw，镜像acr.baijia.com/uqun/litellm:release-537b62fc-20261124182947；student-data精确Pod/commit未在此树和日志中取得，不冒充已核实。

查询为TEST SLS/TLS完整trace与Chat_completion或usage关键词：SLS两条命中，TLS零命中。原文已落盘，提取请求仅白名单模型字段，不输出凭证。本轮没有业务调用、配置修改或在途查询。
