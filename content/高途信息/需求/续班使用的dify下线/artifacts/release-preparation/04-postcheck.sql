SELECT number,name,ai_agent_number,CHAR_LENGTH(gateway_core_prompt) AS chars,SHA2(gateway_core_prompt,256) AS sha256 FROM ees_data.ai_application WHERE number=261425336093323264 AND ai_agent_number=261425291830803456 AND isdel=0;
-- Expected exactly one row, chars=2482, sha256=34bef27068183572d86519a72e49fa55bba3873947618f9ca0b0f8786fde0592
