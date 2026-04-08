# Demo Setup

## Prerequisites

- Docker & Docker Compose
- Python 3.9+
- GitHub Personal Access Token (optional, increases API rate limit)

## Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/dtmirizzi/meltano-elastic-presentation.git
cd meltano-elastic-presentation/demo
```

### 2. Start the stack

```bash
docker-compose up -d
```

This starts Elasticsearch, Kibana, and an init container that automatically:
- Creates the `contribution_events` index with the full mapping
- Creates the Kibana index pattern (`contribution_events*`)
- Imports pre-built dashboards (Traditional DORA + AI-Era ADAPT Metrics)

Check init progress:
```bash
docker-compose logs -f init
```

### 3. Install Python dependencies

```bash
pip install duckdb elasticsearch requests pandas
```

### 4. (Optional) Set a GitHub token

Without a token you're limited to 60 API requests/hour. With one you get 5,000.

Create a fine-grained token at: **GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens** with "Public repositories (read-only)" access.

```bash
export GITHUB_TOKEN=ghp_yourTokenHere
```

### 5. Run the pipeline

```bash
# Default: 5 pages (500 commits + 500 PRs + synthetic bots/agents)
python run_pipeline.py

# More data (requires token): 10 pages
GITHUB_PAGES=10 python run_pipeline.py
```

The pipeline:
- Fetches commits and PRs from the OpenClaw GitHub repo
- Injects synthetic bot (dependabot, renovate) and agent (devin-ai, cursor-agent) events
- Generates mock AI audit logs with token usage and model attribution
- Transforms and denormalizes everything with DuckDB
- Loads to Elasticsearch with cost and efficiency metrics

### 6. Open Kibana

```bash
open http://localhost:5601
```

Go to **Dashboard** in the side nav. Two dashboards are pre-loaded:
- **Traditional DORA Metrics** — events over time, contributor leaderboard, type breakdown
- **AI-Era Developer Metrics** — ADAPT framework: attribution, distribution, autonomy, productivity, token economics

Set the time picker to **Last 1 year** to see the full data range.

### 7. Reset data

```bash
# Delete all events (keep index + dashboards)
curl -X POST "localhost:9200/contribution_events/_delete_by_query" \
  -H "Content-Type: application/json" \
  -d '{"query":{"match_all":{}}}'

# Re-run the pipeline
python run_pipeline.py
```

## Tear down

```bash
docker-compose down -v
```

## Troubleshooting

### Elasticsearch not starting
```bash
docker-compose logs elasticsearch
```

### Re-run init (reset index + dashboards)
```bash
docker-compose up init
```

### Meltano plugin issues
```bash
docker-compose exec meltano meltano install --clean
```
