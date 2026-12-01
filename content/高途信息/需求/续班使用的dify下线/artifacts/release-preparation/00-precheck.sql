SHOW CREATE TABLE ees_data.ai_application;
SELECT number,name,ai_agent_number,prompt_config_number,prompt_config_version_number,auto_use_current_version,isdel FROM ees_data.ai_application WHERE number=261425336093323264;
SELECT number,name,isdel FROM ees_data.ai_application WHERE ai_agent_number=261425291830803456;
-- After adding column, export this row as the rollback backup before DML. Expected old value NULL.
SELECT number,HEX(gateway_core_prompt) AS old_prompt_hex,SHA2(gateway_core_prompt,256) AS old_sha256 FROM ees_data.ai_application WHERE number=261425336093323264;
