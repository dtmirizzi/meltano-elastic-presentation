-- 04_denormalize.sql
-- Create fully denormalized events for Elasticsearch

-- Denormalized commit events
CREATE OR REPLACE TABLE final.contribution_events AS

-- Commits
SELECT
    'commit_' || c.commit_id AS event_id,
    'commit' AS event_type,
    c.committed_at AS timestamp,
    c.repo,
    
    -- Contributor (denormalized)
    c.author_login AS contributor_login,
    COALESCE(ec.contributor_id, 0) AS contributor_id,
    c.author_email AS contributor_email,
    COALESCE(ec.contributor_type, 'human') AS contributor_type,
    COALESCE(ec.org, 'openclaw') AS contributor_org,
    COALESCE(ec.team, 'contributor') AS contributor_team,
    
    -- Traditional metrics
    c.lines_added,
    c.lines_deleted,
    c.files_changed,
    NULL::float AS time_to_merge_hours,
    NULL::int AS review_cycles,
    
    -- AI metrics (joined from activity windows)
    CASE WHEN aw.tokens_in_hour > 0 THEN true ELSE false END AS ai_assisted,
    COALESCE(aw.tokens_in_hour, 0) AS ai_tokens_total,
    0 AS ai_tokens_input,  -- Will be refined per-event
    0 AS ai_tokens_output,
    aw.models_in_hour[1] AS ai_model,
    aw.sessions_in_hour AS ai_sessions,
    NULL::varchar[] AS ai_tool_calls,
    
    -- Text for embeddings
    c.message AS text_content,
    
    -- PR reference (if part of a PR)
    NULL::int AS pr_number

FROM staging.github_commits c
LEFT JOIN staging.enriched_contributors ec 
    ON c.author_login = ec.login
LEFT JOIN staging.ai_activity_windows aw 
    ON c.author_email = aw.user_email 
    AND DATE_TRUNC('hour', c.committed_at::timestamp) = aw.activity_hour

UNION ALL

-- Pull Requests
SELECT
    'pr_' || pr.pr_id AS event_id,
    'pull_request' AS event_type,
    pr.created_at AS timestamp,
    pr.repo,
    
    -- Contributor (denormalized)
    pr.author_login AS contributor_login,
    COALESCE(ec.contributor_id, 0) AS contributor_id,
    ec.email AS contributor_email,
    COALESCE(ec.contributor_type, 'human') AS contributor_type,
    COALESCE(ec.org, 'openclaw') AS contributor_org,
    COALESCE(ec.team, 'contributor') AS contributor_team,
    
    -- Traditional metrics
    pr.lines_added,
    pr.lines_deleted,
    pr.files_changed,
    pr.time_to_merge_hours,
    pr.review_comments_count AS review_cycles,
    
    -- AI metrics (aggregated from PR sessions)
    CASE WHEN asp.total_tokens > 0 THEN true ELSE false END AS ai_assisted,
    COALESCE(asp.total_tokens, 0) AS ai_tokens_total,
    COALESCE(asp.total_tokens_input, 0) AS ai_tokens_input,
    COALESCE(asp.total_tokens_output, 0) AS ai_tokens_output,
    asp.models_used[1] AS ai_model,
    ARRAY[asp.session_id] AS ai_sessions,
    asp.all_tool_calls AS ai_tool_calls,
    
    -- Text for embeddings
    pr.title || ' ' || COALESCE(pr.body, '') AS text_content,
    
    -- PR reference
    pr.pr_number

FROM staging.github_pull_requests pr
LEFT JOIN staging.enriched_contributors ec 
    ON pr.author_login = ec.login
LEFT JOIN staging.ai_sessions_by_pr asp 
    ON ec.email = asp.user_email 
    AND pr.pr_number = asp.pr_number;

-- Create index-ready view with computed fields
CREATE OR REPLACE TABLE final.contribution_events_enriched AS
SELECT
    *,
    -- Computed metrics
    CASE 
        WHEN ai_tokens_total > 0 AND (lines_added + lines_deleted) > 0 
        THEN (lines_added + lines_deleted) * 1000.0 / ai_tokens_total
        ELSE NULL
    END AS lines_per_1k_tokens,
    
    -- Time buckets for aggregation
    DATE_TRUNC('day', timestamp::timestamp) AS event_day,
    DATE_TRUNC('week', timestamp::timestamp) AS event_week,
    DATE_TRUNC('month', timestamp::timestamp) AS event_month,
    
    -- Flags
    contributor_type = 'human' AND ai_assisted AS is_ai_assisted_human,
    contributor_type != 'human' AS is_automated,
    
    -- Slop rate fields (for PRs)
    CASE 
        WHEN event_type = 'pull_request' THEN
            CASE WHEN time_to_merge_hours IS NULL THEN true ELSE false END
        ELSE NULL
    END AS is_slop,  -- PR was closed without merge
    
    CASE 
        WHEN event_type = 'pull_request' THEN
            CASE WHEN time_to_merge_hours IS NOT NULL THEN true ELSE false END
        ELSE NULL
    END AS was_merged
    
FROM final.contribution_events;
