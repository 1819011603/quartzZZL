SHOW CREATE TABLE ees_data.ai_application;
SHOW COLUMNS FROM ees_data.ai_application LIKE 'gateway_core_prompt';
SELECT number,name,ai_agent_number,prompt_config_number,prompt_config_version_number,auto_use_current_version,isdel FROM ees_data.ai_application WHERE name='服务SOP分析';
-- Small configuration table; verify sharing before agent-level switch.
SELECT number,name,ai_agent_number,isdel FROM ees_data.ai_application WHERE ai_agent_number=256919048417231872;
