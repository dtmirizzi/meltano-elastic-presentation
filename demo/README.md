# Demo Setup

## Prerequisites

- Docker & Docker Compose
- Python 3.9+ (for running the pipeline)
- GitHub Personal Access Token (optional, for live GitHub data)

## Quick Start

### 1. Start the stack

```bash
cd demo
docker-compose up -d
```

This starts Elasticsearch, Kibana, and an init container that automatically:
- Creates the `contribution_events` index with the full mapping
- Creates the Kibana index pattern (`contribution_events*`)
- Imports pre-built dashboards (Traditional DORA + AI-Era Metrics)

Check init progress:
```bash
docker-compose logs -f init
```

### 2. Run the pipeline (demo step)

```bash
pip install duckdb elasticsearch requests pandas

# Run the simplified pipeline
python run_pipeline.py
```

Or with Meltano:
```bash
export GITHUB_TOKEN=your_token_here
docker-compose exec meltano meltano run tap-github target-duckdb
docker-compose exec meltano meltano run tap-jsonl target-duckdb
docker-compose exec meltano meltano run tap-duckdb target-elasticsearch
```

### 3. Open Kibana

```bash
open http://localhost:5601
```

Dashboards are pre-loaded — go to **Dashboard** in the side nav.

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
