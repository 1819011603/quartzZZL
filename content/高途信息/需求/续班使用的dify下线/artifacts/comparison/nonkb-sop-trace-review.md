# SOP 页面原请求下游取证

原trace：55ec8dc5-ad04-4b58-92d2-284dd79ed82c.0.3。已取得 service=litellm 的 Chat_completion request 实收，2026-11-30 20:02:16.640，模型 doubao-seed-2-0-lite-260428，stream=true，response_format=json_object。system 1275字符、user 21950字符，完整文本与SHA见 nonkb-sop-trace-evidence/。

LiteLLM Pod：litellm-b8996755-thv6n，镜像 release-537b62fc-20261124182947。原trace_tree证明student-data命中test-gtbg-dev-1及LlmGatewayAccessor，但不含student-data Pod/commit；本次日志检索未取得其精确实例，不能将部署交接47b3dcb7当本trace实证。

原页面返回9项SOP，证明自动取数入口走到真实模型并返回结构化结果；不代表取数完整。trace_tree有9个错误span，涉及AiLearningSituationClaimer、StudentExamInfoClaimer、FirstCallTaskClaimer、RenewalFeaturePromptDataClaimer，明确缺subClazzNumber。不能据此定性迁移缺陷。主worker随后只读接口已查到当前学员subClazzNumber=31298462823089024及assistant accountId=177071，优先采用该事实；此前同值仅见另一学员fixture并不能自行推出本学员关系。主worker补context复验是另一请求，不覆盖或修正本trace历史输入。

本次页面quickTest由当前配置自动取数；历史SOP V2是显式prompt快照。两者数据时间、完整度和入口不同，不能机械比较messages相等，更不能把输入差异归于模型输出随机性。

检索过程：复用/tmp/nonkb-sop-trace-tree.txt指向的完整tree；TEST SLS/TLS按完整trace各查一次，首批100条未涵盖目标。SLS service字段过滤报未建索引，改为全文Chat_completion等关键词，取得单条LiteLLM实收。TLS按Executor/缺字段关键词未命中。未重发业务或改配置；原始返回保留本地文件。当前未取得关联LiteLLM响应usage与student-data实例版本，summary明确列出限制。
