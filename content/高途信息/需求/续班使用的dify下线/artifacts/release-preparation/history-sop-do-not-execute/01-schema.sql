-- PROD preparation only; execute via approved DDL process after precheck confirms column absent.
ALTER TABLE ees_data.ai_application ADD COLUMN gateway_core_prompt MEDIUMTEXT NULL COMMENT '网关系统提示词';
