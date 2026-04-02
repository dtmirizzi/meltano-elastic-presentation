-- 03_enrich_identity.sql
-- Classify contributors by type: human, bot, agent

-- Known bots list
CREATE OR REPLACE TABLE reference.known_bots AS
SELECT * FROM (VALUES
    ('dependabot[bot]'),
    ('dependabot'),
    ('renovate[bot]'),
    ('renovate'),
    ('codecov[bot]'),
    ('codecov'),
    ('github-actions[bot]'),
    ('github-actions'),
    ('semantic-release-bot'),
    ('greenkeeper[bot]'),
    ('snyk-bot'),
    ('imgbot[bot]'),
    ('mergify[bot]'),
    ('stale[bot]'),
    ('allcontributors[bot]'),
    ('vercel[bot]'),
    ('netlify[bot]')
) AS t(login);

-- Known agents (AI coding assistants - synthetic for demo)
CREATE OR REPLACE TABLE reference.known_agents AS
SELECT * FROM (VALUES
    ('devin-ai'),
    ('cursor-agent'),
    ('openclaw-agent'),
    ('aider-bot'),
    ('cody-agent'),
    ('copilot-workspace')
) AS t(login);

-- Email to login mapping (for joining AI logs)
CREATE OR REPLACE TABLE staging.contributor_emails AS
SELECT DISTINCT
    author_login AS login,
    author_email AS email
FROM staging.github_commits
WHERE author_login IS NOT NULL AND author_email IS NOT NULL;

-- Enriched contributors with classification
CREATE OR REPLACE TABLE staging.enriched_contributors AS
SELECT
    c.login,
    c.contributor_id,
    c.total_contributions,
    e.email,
    CASE
        -- Check for [bot] suffix
        WHEN c.login LIKE '%[bot]' THEN 'bot'
        -- Check known bots list
        WHEN EXISTS (SELECT 1 FROM reference.known_bots b WHERE b.login = c.login) THEN 'bot'
        -- Check known agents list
        WHEN EXISTS (SELECT 1 FROM reference.known_agents a WHERE a.login = c.login) THEN 'agent'
        -- GitHub type check
        WHEN c.github_type = 'Bot' THEN 'bot'
        -- Default to human
        ELSE 'human'
    END AS contributor_type,
    -- Organization (could be enriched from GitHub org data)
    'openclaw' AS org,
    -- Team (synthetic for demo)
    CASE
        WHEN c.total_contributions > 1000 THEN 'core'
        WHEN c.total_contributions > 100 THEN 'maintainer'
        ELSE 'contributor'
    END AS team
FROM staging.github_contributors c
LEFT JOIN staging.contributor_emails e ON c.login = e.login;
