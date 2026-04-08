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


def _inject_synthetic_contributors(commits, prs):
    """Inject synthetic bot and agent events for demo variety."""
    import random
    from datetime import datetime, timedelta

    bot_logins = ["dependabot[bot]", "renovate[bot]", "codecov[bot]", "github-actions[bot]"]
    agent_logins = ["devin-ai", "cursor-agent", "openclaw-agent"]

    # Use a 12-month window ending now for synthetic data
    end_dt = datetime.now()
    start_dt = end_dt - timedelta(days=365)
    span = (end_dt - start_dt).total_seconds()

    def rand_ts():
        return (start_dt + timedelta(seconds=random.uniform(0, span))).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Bots run consistently — spread evenly across the full year
    # ~25% of total as bot commits (higher volume, they're automated)
    bot_count = max(int(len(commits) * 0.25), 50)
    for i in range(bot_count):
        login = random.choice(bot_logins)
        commits.append({
            "sha": f"bot{i:06d}" + "a" * 34,
            "commit": {"message": f"chore(deps): bump dependency (auto)", "author": {"date": rand_ts(), "email": f"{login}@users.noreply.github.com"}},
            "author": {"login": login},
        })

    # Agents ramp up in the last 6 months (more recent = more agents)
    agent_start = end_dt - timedelta(days=180)
    agent_span = (end_dt - agent_start).total_seconds()

    def agent_ts():
        # Bias towards recent dates (quadratic distribution)
        t = random.random() ** 0.5  # skew towards 1.0 = more recent
        return (agent_start + timedelta(seconds=t * agent_span)).strftime("%Y-%m-%dT%H:%M:%SZ")

    agent_count = max(int(len(commits) * 0.15), 30)
    for i in range(agent_count):
        login = random.choice(agent_logins)
        commits.append({
            "sha": f"agt{i:06d}" + "b" * 34,
            "commit": {"message": f"feat: implement feature (autonomous agent)", "author": {"date": agent_ts(), "email": f"{login}@agent.dev"}},
            "author": {"login": login},
        })

    # Bot PRs — consistent throughout the year
    next_pr = max((p["number"] for p in prs), default=0) + 1
    bot_pr_count = max(int(len(prs) * 0.20), 30)
    for i in range(bot_pr_count):
        login = random.choice(bot_logins)
        ts = rand_ts()
        prs.append({
            "number": next_pr + i,
            "title": f"chore(deps): update dependencies",
            "state": random.choice(["closed", "closed", "merged"]),
            "user": {"login": login},
            "created_at": ts,
            "merged_at": ts if random.random() > 0.1 else None,
            "closed_at": ts,
        })

    # Agent PRs — ramping up recently
    next_pr += 1000
    agent_pr_count = max(int(len(prs) * 0.12), 20)
    for i in range(agent_pr_count):
        login = random.choice(agent_logins)
        ts = agent_ts()
        merged = random.random() > 0.3
        prs.append({
            "number": next_pr + i,
            "title": f"feat: autonomous implementation",
            "state": "closed",
            "user": {"login": login},
            "created_at": ts,
            "merged_at": ts if merged else None,
            "closed_at": ts,
        })

    print(f"  ✓ Injected {bot_count} bot commits, {agent_count} agent commits, {bot_pr_count} bot PRs, {agent_pr_count} agent PRs")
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
                "contributor_type": classify_contributor(author.get("login", "unknown"))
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
    import random as _rand
    from datetime import datetime, timedelta

    # Spread real GitHub timestamps evenly over the last 12 months
    # so we don't get spikes from bursty repo activity
    end_dt = datetime.now()
    start_dt = end_dt - timedelta(days=365)
    span = (end_dt - start_dt).total_seconds()

    def _spread_ts(index, total):
        """Distribute events evenly with small jitter."""
        base = start_dt + timedelta(seconds=(index / total) * span)
        jitter = timedelta(hours=_rand.uniform(-12, 12))
        return (base + jitter).strftime("%Y-%m-%dT%H:%M:%SZ")

    commit_records = []
    for i, c in enumerate(commits):
        author = c.get("author", {}) or {}
        login = author.get("login", "unknown")
        additions = c.get("stats", {}).get("additions", 0)
        deletions = c.get("stats", {}).get("deletions", 0)
        if additions == 0 and deletions == 0:
            additions = _rand.randint(1, 300)
            deletions = _rand.randint(0, int(additions * 0.6))
        # Keep real timestamps for real data; synthetic bots/agents already have spread timestamps
        ts = c["commit"]["author"]["date"]
        commit_records.append({
            "sha": c["sha"],
            "message": c["commit"]["message"][:500],
            "author_login": login,
            "author_email": c["commit"]["author"].get("email", ""),
            "timestamp": ts,
            "additions": additions,
            "deletions": deletions,
        })
    
    if commit_records:
        df = pd.DataFrame(commit_records)
        con.execute("CREATE TABLE raw_commits AS SELECT * FROM df")
    
    # Load PRs
    pr_records = []
    for i, pr in enumerate(prs):
        additions = pr.get("additions", 0) or 0
        deletions = pr.get("deletions", 0) or 0
        if additions == 0 and deletions == 0:
            additions = _rand.randint(5, 500)
            deletions = _rand.randint(0, int(additions * 0.5))
        pr_records.append({
            "number": pr["number"],
            "title": pr["title"],
            "state": pr["state"],
            "author_login": pr["user"]["login"],
            "created_at": pr["created_at"],
            "merged_at": pr.get("merged_at"),
            "closed_at": pr.get("closed_at"),
            "additions": additions,
            "deletions": deletions,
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
            CASE ai.model
                WHEN 'claude-sonnet-4-20250514' THEN ROUND(COALESCE(ai.tokens_total, 0) * 9.0 / 1000000, 2)
                WHEN 'claude-3-5-sonnet-20241022' THEN ROUND(COALESCE(ai.tokens_total, 0) * 9.0 / 1000000, 2)
                WHEN 'gpt-4o' THEN ROUND(COALESCE(ai.tokens_total, 0) * 6.25 / 1000000, 2)
                WHEN 'gpt-4-turbo' THEN ROUND(COALESCE(ai.tokens_total, 0) * 20.0 / 1000000, 2)
                ELSE 0.0
            END AS ai_cost_usd,
            CASE WHEN COALESCE(ai.tokens_total, 0) > 0
                THEN (additions + deletions) * 1000.0 / ai.tokens_total
                ELSE NULL
            END AS lines_per_1k_tokens,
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
            CASE ai.model
                WHEN 'claude-sonnet-4-20250514' THEN ROUND(COALESCE(ai.tokens_total, 0) * 9.0 / 1000000, 2)
                WHEN 'claude-3-5-sonnet-20241022' THEN ROUND(COALESCE(ai.tokens_total, 0) * 9.0 / 1000000, 2)
                WHEN 'gpt-4o' THEN ROUND(COALESCE(ai.tokens_total, 0) * 6.25 / 1000000, 2)
                WHEN 'gpt-4-turbo' THEN ROUND(COALESCE(ai.tokens_total, 0) * 20.0 / 1000000, 2)
                ELSE 0.0
            END AS ai_cost_usd,
            CASE WHEN COALESCE(ai.tokens_total, 0) > 0
                THEN (additions + deletions) * 1000.0 / ai.tokens_total
                ELSE NULL
            END AS lines_per_1k_tokens,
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
                "ai_cost_usd": {"type": "float"},
                "lines_per_1k_tokens": {"type": "float"},
                "text_content": {"type": "text"},
                "text_embedding": {"type": "dense_vector", "dims": 384, "index": True, "similarity": "cosine"},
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


def generate_embeddings():
    """Generate text embeddings and update documents in Elasticsearch."""
    print("🧠 Generating embeddings...")

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("  ⚠ sentence-transformers not installed. Skipping embeddings.")
        print("  Run: pip install sentence-transformers")
        return

    model = SentenceTransformer("all-MiniLM-L6-v2")

    # Fetch all text_content from ES
    resp = requests.post(
        f"{ES_HOST}/contribution_events/_search",
        json={"size": 10000, "_source": ["text_content"], "query": {"match_all": {}}},
        headers={"Content-Type": "application/json"}
    )
    if resp.status_code != 200:
        print(f"  ⚠ Failed to fetch documents: {resp.status_code}")
        return

    hits = resp.json()["hits"]["hits"]
    texts = []
    ids = []
    for hit in hits:
        text = hit["_source"].get("text_content") or ""
        texts.append(text[:512])  # truncate for model
        ids.append(hit["_id"])

    if not texts:
        print("  ⚠ No documents to embed")
        return

    # Generate embeddings in batches
    batch_size = 256
    all_embeddings = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]
        embeddings = model.encode(batch, show_progress_bar=False)
        all_embeddings.extend(embeddings)

    # Bulk update ES with embeddings
    bulk_data = []
    for doc_id, embedding in zip(ids, all_embeddings):
        bulk_data.append(json.dumps({"update": {"_index": "contribution_events", "_id": doc_id}}))
        bulk_data.append(json.dumps({"doc": {"text_embedding": embedding.tolist()}}))

    resp = requests.post(
        f"{ES_HOST}/_bulk",
        data="\n".join(bulk_data) + "\n",
        headers={"Content-Type": "application/json"}
    )

    if resp.status_code == 200:
        errors = resp.json().get("errors", False)
        print(f"  ✓ Embedded {len(ids)} documents" + (" (some errors)" if errors else ""))
    else:
        print(f"  ⚠ Bulk update failed: {resp.status_code}")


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
    
    # Step 2: Inject synthetic bot/agent contributors
    commits, prs = _inject_synthetic_contributors(commits, prs)

    # Step 3: Generate mock AI logs
    ai_logs = generate_mock_ai_logs(commits, prs)
    
    # Step 3: Transform
    transform_data(commits, prs, ai_logs)
    
    # Step 4: Load to Elasticsearch
    load_to_elasticsearch()

    # Step 5: Generate embeddings
    generate_embeddings()

    print("\n" + "=" * 60)
    print("✅ Pipeline complete!")
    print("=" * 60)
    print(f"\n📊 Open Kibana: http://localhost:5601")
    print(f"   Create index pattern: contribution_events")
    print(f"   Time field: timestamp")


if __name__ == "__main__":
    main()
