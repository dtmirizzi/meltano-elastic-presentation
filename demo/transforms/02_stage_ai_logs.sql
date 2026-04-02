-- 02_stage_ai_logs.sql
-- Stage AI audit logs for enrichment

CREATE OR REPLACE TABLE staging.ai_audit_logs AS
SELECT
    event_id,
    timestamp::timestamp AS event_timestamp,
    event_type,
    user_id,
    user_email,
    organization_id,
    model AS ai_model,
    tokens_input,
    tokens_output,
    tokens_total,
    session_id,
    tool_calls,
    request_context.repo AS repo,
    request_context.pr_number AS pr_number,
    request_context.branch AS branch,
    request_context.file_paths AS file_paths,
    response_metadata.stop_reason AS stop_reason,
    response_metadata.latency_ms AS latency_ms
FROM raw.ai_audit_logs;

-- Aggregate sessions for per-PR stats
CREATE OR REPLACE TABLE staging.ai_sessions_by_pr AS
SELECT
    user_id,
    user_email,
    repo,
    pr_number,
    session_id,
    MIN(event_timestamp) AS session_start,
    MAX(event_timestamp) AS session_end,
    SUM(tokens_input) AS total_tokens_input,
    SUM(tokens_output) AS total_tokens_output,
    SUM(tokens_total) AS total_tokens,
    COUNT(*) AS api_calls_count,
    ARRAY_AGG(DISTINCT ai_model) AS models_used,
    LIST(DISTINCT UNNEST(tool_calls)) AS all_tool_calls
FROM staging.ai_audit_logs
WHERE pr_number IS NOT NULL
GROUP BY user_id, user_email, repo, pr_number, session_id;

-- Aggregate by user+time window for commit matching
CREATE OR REPLACE TABLE staging.ai_activity_windows AS
SELECT
    user_email,
    DATE_TRUNC('hour', event_timestamp) AS activity_hour,
    SUM(tokens_total) AS tokens_in_hour,
    COUNT(*) AS calls_in_hour,
    ARRAY_AGG(DISTINCT ai_model) AS models_in_hour,
    ARRAY_AGG(DISTINCT session_id) AS sessions_in_hour
FROM staging.ai_audit_logs
GROUP BY user_email, DATE_TRUNC('hour', event_timestamp);
