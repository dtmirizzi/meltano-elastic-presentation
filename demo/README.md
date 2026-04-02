# Demo Setup

## Prerequisites

- Docker & Docker Compose
- Python 3.9+
- GitHub Personal Access Token (optional, for live GitHub data)

## Quick Start

### 1. Start Elasticsearch & Kibana

```bash
cd demo
docker-compose up -d elasticsearch kibana
```

Wait for Elasticsearch to be ready:
```bash
curl -s http://localhost:9200/_cluster/health | jq .status
# Should return "green" or "yellow"
```

### 2. Generate Mock Data

```bash
cd mock-data
pip install faker
python generate_ai_logs.py
```

### 3. Option A: Run with Meltano (Full Pipeline)

```bash
# Install Meltano
pip install meltano

# Initialize and install plugins
cd meltano
meltano install

# Set GitHub token (optional)
export GITHUB_TOKEN=your_token_here

# Run the pipeline
meltano run tap-github target-duckdb
meltano run tap-jsonl target-duckdb
python ../transforms/05_generate_embeddings.py
meltano run tap-duckdb target-elasticsearch
```

### 3. Option B: Run with Python Scripts (Simpler)

```bash
# Install dependencies
pip install duckdb elasticsearch sentence-transformers requests

# Run the simplified pipeline
python run_pipeline.py
```

### 4. Open Kibana

```bash
open http://localhost:5601
```

Create index pattern: `contribution_events*` with time field `timestamp`

## Backup Data

If you want to skip the ETL and just load pre-built dashboards:

```bash
# Load backup index
curl -X POST "localhost:9200/_bulk" -H "Content-Type: application/json" --data-binary @backup/contribution_events.ndjson
```

## Troubleshooting

### Elasticsearch not starting
```bash
docker-compose logs elasticsearch
```

### Meltano plugin issues
```bash
meltano install --clean
```
