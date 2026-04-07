#!/usr/bin/env python3
"""
Simplified ETL pipeline for the demo.
Extracts GitHub data, generates mock AI logs, transforms, and loads to Elasticsearch.
"""

import json
import os
import requests
import duckdb
import urllib3
from datetime import datetime, timedelta
from pathlib import Path

# Disable SSL warnings for corporate proxies
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Config
GITHUB_REPO = "openclaw/openclaw"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
DB_PATH = "metrics.duckdb"
SKIP_SSL = os.getenv("SKIP_SSL", "true").lower() == "true"

GITHUB_PAGES = int(os.getenv("GITHUB_PAGES", "5"))  # pages to fetch (100 items each)

def _fetch_paginated(url, headers, label):
    """Fetch multiple pages from the GitHub API."""
    items = []
    for page in range(1, GITHUB_PAGES + 1):
        sep = "&" if "?" in url else "?"
        page_url = f"{url}{sep}page={page}&per_page=100"
        try:
            resp = requests.get(page_url, headers=headers, verify=not SKIP_SSL)
            if resp.status_code != 200:
                print(f"  ⚠ {label} page {page}: {resp.status_code}")
                break
            batch = resp.json()
            if not batch:
                break
            items.extend(batch)
        except requests.exceptions.SSLError:
            print(f"  ⚠ SSL error fetching {label} (corporate proxy?)")
            break
    print(f"  ✓ Fetched {len(items)} {label}")
    return items

def fetch_github_data():
    """Fetch commits and PRs from GitHub API."""
    print("📥 Fetching GitHub data...")

    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"

    commits = _fetch_paginated(
        f"https://api.github.com/repos/{GITHUB_REPO}/commits",
        headers, "commits")
    prs = _fetch_paginated(
        f"https://api.github.com/repos/{GITHUB_REPO}/pulls?state=all",
        headers, "PRs")

    return commits, prs


def generate_mock_ai_logs(commits, prs):
    """Generate synthetic AI audit logs matching GitHub data."""
    print("🤖 Generating mock AI audit logs...")
    
    import random
    
    models = ["claude-sonnet-4-20250514", "gpt-4o", "claude-3-5-sonnet-20241022", "gpt-4-turbo"]
    tools = ["read_file", "edit_file", "search_codebase", "run_terminal", "git_diff"]
    
    logs = []
    
    # Generate AI logs for ~40% of commits (AI-assisted)
    for commit in commits:
        if random.random() < 0.4:
            author = commit.get("author", {}) or {}
            logs.append({
                "event_id": f"evt_{commit['sha'][:8]}",
                "timestamp": commit["commit"]["author"]["date"],
                "user_email": commit["commit"]["author"].get("email", "unknown@example.com"),
                "user_login": author.get("login", "unknown"),
                "model": random.choice(models),
                "tokens_input": random.randint(500, 5000),
                "tokens_output": random.randint(200, 3000),
                "tokens_total": 0,  # Will calculate
                "tool_calls": random.sample(tools, random.randint(1, 4)),
                "pr_number": None,
                "contributor_type": "human"  # AI-assisted human
            })
            logs[-1]["tokens_total"] = logs[-1]["tokens_input"] + logs[-1]["tokens_output"]
    
    # Generate AI logs for PRs
    for pr in prs:
        if random.random() < 0.5:
            logs.append({
                "event_id": f"evt_pr{pr['number']}",
                "timestamp": pr["created_at"],
                "user_email": f"{pr['user']['login']}@example.com",
                "user_login": pr["user"]["login"],
                "model": random.choice(models),
                "tokens_input": random.randint(1000, 10000),
                "tokens_output": random.randint(500, 5000),
                "tokens_total": 0,
                "tool_calls": random.sample(tools, random.randint(2, 5)),
                "pr_number": pr["number"],
                "contributor_type": classify_contributor(pr["user"]["login"])
            })
            logs[-1]["tokens_total"] = logs[-1]["tokens_input"] + logs[-1]["tokens_output"]
    
    print(f"  ✓ Generated {len(logs)} AI audit log entries")
    return logs


KNOWN_BOTS = {"dependabot[bot]", "renovate[bot]", "codecov[bot]", "github-actions[bot]"}
KNOWN_AGENTS = {"devin-ai", "cursor-agent", "openclaw-agent", "aider-bot"}

def classify_contributor(login):
    """Classify contributor as human, bot, or agent."""
    if login in KNOWN_BOTS or login.endswith("[bot]"):
        return "bot"
    if login in KNOWN_AGENTS:
        return "agent"
    return "human"


def transform_data(commits, prs, ai_logs):
    """Transform and denormalize data using DuckDB."""
    print("🔄 Transforming data with DuckDB...")
    
    con = duckdb.connect(DB_PATH)
    
    # Create tables
    con.execute("DROP TABLE IF EXISTS raw_commits")
    con.execute("DROP TABLE IF EXISTS raw_prs")
    con.execute("DROP TABLE IF EXISTS raw_ai_logs")
    con.execute("DROP TABLE IF EXISTS contribution_events")
    
    # Load commits using pandas
    import pandas as pd
    
    commit_records = []
    for c in commits:
        author = c.get("author", {}) or {}
        commit_records.append({
            "sha": c["sha"],
            "message": c["commit"]["message"][:500],
            "author_login": author.get("login", "unknown"),
            "author_email": c["commit"]["author"].get("email", ""),
            "timestamp": c["commit"]["author"]["date"],
            "additions": c.get("stats", {}).get("additions", 0),
            "deletions": c.get("stats", {}).get("deletions", 0),
        })
    
    if commit_records:
        df = pd.DataFrame(commit_records)
        con.execute("CREATE TABLE raw_commits AS SELECT * FROM df")
    
    # Load PRs
    pr_records = []
    for pr in prs:
        pr_records.append({
            "number": pr["number"],
            "title": pr["title"],
            "state": pr["state"],
            "author_login": pr["user"]["login"],
            "created_at": pr["created_at"],
            "merged_at": pr.get("merged_at"),
            "closed_at": pr.get("closed_at"),
            "additions": pr.get("additions", 0),
            "deletions": pr.get("deletions", 0),
        })
    
    if pr_records:
        df = pd.DataFrame(pr_records)
        con.execute("CREATE TABLE raw_prs AS SELECT * FROM df")
    
    # Load AI logs
    if ai_logs:
        df = pd.DataFrame(ai_logs)
        con.execute("CREATE TABLE raw_ai_logs AS SELECT * FROM df")
    
    # Create denormalized events table (deduplicated joins)
    con.execute("""
        CREATE TABLE contribution_events AS

        -- Commits
        SELECT
            'commit_' || sha AS event_id,
            'commit' AS event_type,
            c.timestamp::timestamp AS timestamp,
            author_login AS contributor_login,
            author_email AS contributor_email,
            CASE
                WHEN author_login LIKE '%[bot]' THEN 'bot'
                WHEN author_login IN ('dependabot', 'renovate', 'codecov') THEN 'bot'
                WHEN author_login IN ('devin-ai', 'cursor-agent', 'openclaw-agent') THEN 'agent'
                ELSE 'human'
            END AS contributor_type,
            additions AS lines_added,
            deletions AS lines_deleted,
            NULL::float AS time_to_merge_hours,
            COALESCE(ai.tokens_total, 0) AS ai_tokens_total,
            ai.model AS ai_model,
            ai.tokens_total > 0 AS ai_assisted,
            message AS text_content,
            NULL::int AS pr_number,
            NULL::boolean AS is_slop,
            NULL::boolean AS was_merged
        FROM raw_commits c
        LEFT JOIN (
            SELECT DISTINCT ON(user_email) *
            FROM raw_ai_logs WHERE pr_number IS NULL
            ORDER BY user_email, tokens_total DESC
        ) ai ON c.author_email = ai.user_email

        UNION ALL

        -- PRs
        SELECT
            'pr_' || number AS event_id,
            'pull_request' AS event_type,
            created_at::timestamp AS timestamp,
            author_login AS contributor_login,
            author_login || '@example.com' AS contributor_email,
            CASE
                WHEN author_login LIKE '%[bot]' THEN 'bot'
                WHEN author_login IN ('dependabot', 'renovate', 'codecov') THEN 'bot'
                WHEN author_login IN ('devin-ai', 'cursor-agent', 'openclaw-agent') THEN 'agent'
                ELSE 'human'
            END AS contributor_type,
            additions AS lines_added,
            deletions AS lines_deleted,
            CASE
                WHEN merged_at IS NOT NULL
                THEN EXTRACT(EPOCH FROM (merged_at::timestamp - created_at::timestamp)) / 3600.0
                ELSE NULL
            END AS time_to_merge_hours,
            COALESCE(ai.tokens_total, 0) AS ai_tokens_total,
            ai.model AS ai_model,
            ai.tokens_total > 0 AS ai_assisted,
            title AS text_content,
            number AS pr_number,
            merged_at IS NULL AND closed_at IS NOT NULL AS is_slop,
            merged_at IS NOT NULL AS was_merged
        FROM raw_prs p
        LEFT JOIN (
            SELECT DISTINCT ON(pr_number) *
            FROM raw_ai_logs WHERE pr_number IS NOT NULL
            ORDER BY pr_number, tokens_total DESC
        ) ai ON p.number = ai.pr_number
    """)
    
    count = con.execute("SELECT COUNT(*) FROM contribution_events").fetchone()[0]
    print(f"  ✓ Created {count} contribution events")
    
    con.close()
    return count


def load_to_elasticsearch():
    """Load transformed data to Elasticsearch."""
    print("📤 Loading to Elasticsearch...")
    
    con = duckdb.connect(DB_PATH)
    
    # Check ES connection
    try:
        resp = requests.get(f"{ES_HOST}/_cluster/health")
        if resp.status_code != 200:
            print(f"  ⚠ Elasticsearch not available at {ES_HOST}")
            return
    except:
        print(f"  ⚠ Cannot connect to Elasticsearch at {ES_HOST}")
        print("  Run: docker-compose up -d elasticsearch")
        return
    
    # Create index
    mapping = {
        "mappings": {
            "properties": {
                "event_id": {"type": "keyword"},
                "event_type": {"type": "keyword"},
                "timestamp": {"type": "date"},
                "contributor_login": {"type": "keyword"},
                "contributor_email": {"type": "keyword"},
                "contributor_type": {"type": "keyword"},
                "lines_added": {"type": "integer"},
                "lines_deleted": {"type": "integer"},
                "time_to_merge_hours": {"type": "float"},
                "ai_tokens_total": {"type": "integer"},
                "ai_model": {"type": "keyword"},
                "ai_assisted": {"type": "boolean"},
                "text_content": {"type": "text"},
                "pr_number": {"type": "integer"},
                "is_slop": {"type": "boolean"},
                "was_merged": {"type": "boolean"}
            }
        }
    }
    
    # Delete and recreate index
    requests.delete(f"{ES_HOST}/contribution_events")
    resp = requests.put(f"{ES_HOST}/contribution_events", json=mapping)
    
    if resp.status_code not in [200, 201]:
        print(f"  ⚠ Failed to create index: {resp.text}")
        return
    
    # Bulk load
    events = con.execute("SELECT * FROM contribution_events").fetchdf()
    
    bulk_data = []
    for _, row in events.iterrows():
        bulk_data.append(json.dumps({"index": {"_index": "contribution_events", "_id": row["event_id"]}}))
        doc = row.to_dict()
        # Convert NaN/None
        for k, v in doc.items():
            if v != v:  # NaN check
                doc[k] = None
            if isinstance(v, datetime):
                doc[k] = v.isoformat()
        bulk_data.append(json.dumps(doc, default=str))
    
    if bulk_data:
        resp = requests.post(
            f"{ES_HOST}/_bulk",
            data="\n".join(bulk_data) + "\n",
            headers={"Content-Type": "application/json"}
        )
        
        if resp.status_code == 200:
            result = resp.json()
            print(f"  ✓ Loaded {len(events)} documents to Elasticsearch")
            if result.get("errors"):
                print(f"  ⚠ Some errors occurred during bulk load")
        else:
            print(f"  ⚠ Bulk load failed: {resp.status_code}")
    
    con.close()


def main():
    print("=" * 60)
    print("🚀 Meltano + Elastic Demo Pipeline")
    print("=" * 60)
    
    # Step 1: Fetch GitHub data
    commits, prs = fetch_github_data()
    
    if not commits and not prs:
        print("\n⚠ No GitHub data fetched. Using sample data...")
        # Generate minimal sample data
        commits = []
        prs = []
    
    # Step 2: Generate mock AI logs
    ai_logs = generate_mock_ai_logs(commits, prs)
    
    # Step 3: Transform
    transform_data(commits, prs, ai_logs)
    
    # Step 4: Load to Elasticsearch
    load_to_elasticsearch()
    
    print("\n" + "=" * 60)
    print("✅ Pipeline complete!")
    print("=" * 60)
    print(f"\n📊 Open Kibana: http://localhost:5601")
    print(f"   Create index pattern: contribution_events")
    print(f"   Time field: timestamp")


if __name__ == "__main__":
    main()
