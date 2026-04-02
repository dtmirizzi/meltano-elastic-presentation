-- 01_stage_github.sql
-- Stage raw GitHub data into clean tables

-- Commits staging
CREATE OR REPLACE TABLE staging.github_commits AS
SELECT
    sha AS commit_id,
    commit.author.name AS author_name,
    commit.author.email AS author_email,
    commit.author.date AS committed_at,
    commit.message AS message,
    author.login AS author_login,
    author.id AS author_id,
    stats.additions AS lines_added,
    stats.deletions AS lines_deleted,
    ARRAY_LENGTH(files) AS files_changed,
    'openclaw/openclaw' AS repo
FROM raw.commits;

-- Pull Requests staging
CREATE OR REPLACE TABLE staging.github_pull_requests AS
SELECT
    number AS pr_number,
    id AS pr_id,
    title,
    body,
    state,
    user.login AS author_login,
    user.id AS author_id,
    created_at,
    updated_at,
    merged_at,
    closed_at,
    -- Calculate cycle time
    CASE 
        WHEN merged_at IS NOT NULL 
        THEN EXTRACT(EPOCH FROM (merged_at::timestamp - created_at::timestamp)) / 3600.0
        ELSE NULL
    END AS time_to_merge_hours,
    additions AS lines_added,
    deletions AS lines_deleted,
    changed_files AS files_changed,
    review_comments AS review_comments_count,
    commits AS commits_count,
    'openclaw/openclaw' AS repo
FROM raw.pull_requests;

-- Contributors staging
CREATE OR REPLACE TABLE staging.github_contributors AS
SELECT
    login,
    id AS contributor_id,
    type AS github_type,  -- User, Bot, etc.
    contributions AS total_contributions
FROM raw.contributors;

-- Issues staging
CREATE OR REPLACE TABLE staging.github_issues AS
SELECT
    number AS issue_number,
    id AS issue_id,
    title,
    body,
    state,
    user.login AS author_login,
    user.id AS author_id,
    created_at,
    updated_at,
    closed_at,
    CASE 
        WHEN closed_at IS NOT NULL 
        THEN EXTRACT(EPOCH FROM (closed_at::timestamp - created_at::timestamp)) / 3600.0
        ELSE NULL
    END AS time_to_close_hours,
    comments AS comments_count,
    'openclaw/openclaw' AS repo
FROM raw.issues;
