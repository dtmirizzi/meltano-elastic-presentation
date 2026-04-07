# Meltano + Elastic: Developer Metrics in the AI Era

> **Presentation for:** Joint Elastic Silicon Valley User Group & Bay Area Apache Kafka Meetup  
> **Date:** April 2026  
> **Duration:** 30 min (25 + Q&A)  
> **Presenter:** DT Mirizzi - Maintainer of [target-elasticsearch](https://hub.meltano.com/loaders/target-elasticsearch/)

## 🎯 Abstract

Five years ago, SPACE and DORA metrics told us most of what we wanted to know about developer productivity. Today, our contribution graphs are lying to us. When a PR shows one author but actually involved a human, GitHub Copilot, Claude, and Dependabot—who wrote the code?

This talk revisits developer metrics for the AI era. We'll build a complete observability pipeline using **Meltano** (ETL), **DuckDB** (transforms), and **Elasticsearch** (search + viz) to track traditional DORA metrics alongside new AI-era metrics: tokens per PR, agent attribution, and human-AI collaboration patterns.

**Live demo included.** All code open source.

## 📊 The Metrics Problem

### Traditional (DORA/SPACE) - What We Had
- Deployment Frequency
- Lead Time for Changes  
- Mean Time to Recovery
- Change Failure Rate
- Contributor Activity

### AI-Era - What We Need
- **Identity Attribution**: Human vs Bot vs Agent
- **Token Economics**: Tokens per PR, per feature
- **AI Efficiency**: Lines changed per 1K tokens
- **True Collaboration**: All contributors to a change (human + AI)
- **Model Distribution**: Which AI models drive your codebase

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Data Sources  │     │   Transform     │     │   Search/Viz    │
├─────────────────┤     ├─────────────────┤     ├─────────────────┤
│ • GitHub API    │────▶│                 │────▶│                 │
│   (OpenClaw)    │     │    DuckDB       │     │  Elasticsearch  │
│                 │     │                 │     │                 │
│ • AI Audit Logs │────▶│  Denormalize    │────▶│  + Embeddings   │
│   (Anthropic-   │     │  + Enrich       │     │                 │
│    style)       │     │  + Classify     │     │    Kibana       │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                                               │
        └───────────── Meltano (orchestration) ─────────┘
```

## 📁 Repository Structure

```
meltano-elastic-presentation/
├── slides/                    # Slidev presentation
│   ├── slides.md
│   └── package.json
├── demo/
│   ├── docker-compose.yml     # Full stack: meltano, elastic, kibana
│   ├── meltano/               # ETL configuration
│   │   ├── meltano.yml
│   │   └── extract/           # Custom extractors
│   ├── transforms/            # DuckDB SQL transforms
│   │   ├── 01_stage_github.sql
│   │   ├── 02_stage_ai_logs.sql
│   │   ├── 03_enrich_identity.sql
│   │   ├── 04_denormalize.sql
│   │   └── 05_generate_embeddings.sql
│   ├── dashboards/            # Kibana saved objects
│   │   ├── traditional_dora.ndjson
│   │   └── ai_era_metrics.ndjson
│   ├── mock-data/             # Synthetic data generators
│   │   ├── samples/
│   │   ├── generate_ai_logs.py
│   │   └── enrich_github_data.py
│   └── backup/                # Pre-loaded indices for demo fallback
└── README.md
```

## 🚀 Quick Start

```bash
cd demo
docker-compose up -d

# Run ETL pipeline
docker-compose exec meltano meltano run tap-github target-duckdb
docker-compose exec meltano meltano run tap-jsonl target-duckdb
docker-compose exec meltano meltano invoke dbt:run
docker-compose exec meltano meltano run tap-duckdb target-elasticsearch

# Open Kibana
open http://localhost:5601
```

## 📺 Presentation Outline

### 1. Hook (2 min)
*"5 years ago I gave a talk on Meltano + Elastic. The world has changed. Our metrics haven't."*

### 2. Traditional Metrics - DORA/SPACE (5 min)
- The four DORA metrics
- Why they worked (pre-AI)
- **Demo**: Traditional dashboard with OpenClaw data
- **Limitation**: "Look at this contributor leaderboard..."

### 3. The Identity Problem (5 min)
- "Who wrote this code?" is no longer simple
- The taxonomy: Humans, Bots, Agents, AI-Assisted Humans
- Your contribution graph is lying to you
- **Demo**: Show a PR with hidden AI contributions

### 4. AI-Era Metrics (6 min)
- Token economics: Tokens/PR, Tokens/Feature
- Agent vs Human attribution
- New efficiency metrics: output quality per token
- Adapting DORA: "Time to first AI assist", "Human oversight %"

### 5. Live Demo - Build It Yourself (5 min)
- Meltano extracting from GitHub + AI audit logs
- DuckDB transforms → denormalized model with identity classification
- Elasticsearch with dense embeddings for semantic search
- **Dashboard tour**: Traditional → AI-Era view
- Semantic search: "Find PRs similar to this one"

### 6. Call to Action (2 min)
- Architecture diagram
- Open source stack, all in Docker
- Link to this repo
- "Your metrics need to evolve with your tools"

## 🔍 Data Model

### Denormalized `contribution_events` Index

```json
{
  "event_id": "commit_abc123",
  "event_type": "commit",
  "timestamp": "2026-03-28T14:32:15Z",
  "repo": "openclaw/openclaw",
  
  "contributor": {
    "id": "usr_steipete",
    "login": "steipete",
    "email": "steipete@openclaw.dev",
    "type": "human",
    "org": "openclaw",
    "team": "core"
  },
  
  "traditional_metrics": {
    "lines_added": 47,
    "lines_deleted": 12,
    "files_changed": 3,
    "time_to_merge_hours": 4.2,
    "review_cycles": 1
  },
  
  "ai_metrics": {
    "ai_assisted": true,
    "tokens_input": 2847,
    "tokens_output": 1203,
    "tokens_total": 4050,
    "model": "claude-sonnet-4-20250514",
    "tool_calls": ["read_file", "edit_file", "run_terminal"],
    "session_id": "sess_pr59760_01"
  },
  
  "embeddings": {
    "commit_message_vector": [0.023, -0.041, ...],  
    "code_change_vector": [0.012, 0.089, ...]
  }
}
```

### Identity Classification Rules

| Type | Detection |
|------|-----------|
| `bot` | Login ends with `[bot]` OR in known list (dependabot, renovate, codecov-bot, github-actions) |
| `agent` | Synthetic agent contributors (devin-ai, cursor-agent, openclaw-agent) |
| `human` | All others |
| `ai_assisted` | Event flag - matched via AI audit log join on user_id + timestamp window |

## 📈 Visualizations

### Traditional Dashboards (showing limitations)
- T1: Deployment Frequency (gauge)
- T2: Lead Time for Changes (gauge)
- T3: Mean Time to Recovery (gauge)
- T4: Change Failure Rate (gauge)
- T5: Commits Over Time (line)
- T6: PR Cycle Time (histogram)
- T7: Contributor Leaderboard (table) ⚠️ *Bots dominate*
- T8: Code Churn by Author (bar)

### AI-Era Dashboards
- A1: Identity Breakdown (pie) - Human vs Bot vs Agent
- A2: Tokens Consumed Over Time (line by model)
- A3: Tokens Per PR (histogram)
- A4: AI-Assisted vs Pure Human (stacked bar)
- A5: True Attribution (sankey) - All contributors per PR
- A6: Lines Changed per 1K Tokens (gauge)
- A7: Model Usage Distribution (pie)
- A8: Agent Session Timeline (timeline)
- A9: Human Oversight Required % (gauge)
- A10: DORA Metrics - Humans Only (filtered gauges)

### Semantic Search
- S1: PR/Commit semantic search (search bar + results)
- S2: Similar contributions finder (KNN panel)

## 🛠️ Tech Stack

- **[Meltano](https://meltano.com/)** - ELT orchestration
- **[target-elasticsearch](https://hub.meltano.com/loaders/target-elasticsearch/)** - Elasticsearch loader for Meltano *(maintained by the presenter)*
- **[DuckDB](https://duckdb.org/)** - In-process transforms
- **[Elasticsearch](https://www.elastic.co/)** - Search + vector store
- **[Kibana](https://www.elastic.co/kibana)** - Visualization
- **[Slidev](https://sli.dev/)** - Presentation slides
- **[OpenClaw](https://github.com/openclaw/openclaw)** - Real GitHub data source

## 📄 License

MIT

## 👤 Author

DT Mirizzi - [dtizzal.com](https://dtizzal.com)
