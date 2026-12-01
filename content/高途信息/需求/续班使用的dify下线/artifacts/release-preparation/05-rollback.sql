-- Revert Apollo first; this rollback assumes saved old value was NULL.
START TRANSACTION;
UPDATE ees_data.ai_application SET gateway_core_prompt=NULL WHERE number=261425336093323264 AND ai_agent_number=261425291830803456 AND isdel=0 AND SHA2(gateway_core_prompt,256)='34bef27068183572d86519a72e49fa55bba3873947618f9ca0b0f8786fde0592';
SELECT ROW_COUNT() AS changed_rows; -- require 1, otherwise inspect; no unconditional overwrite
SELECT number,gateway_core_prompt FROM ees_data.ai_application WHERE number=261425336093323264;
-- COMMIT only after reviewing NULL restoration. Retain compatible new column.
