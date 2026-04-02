#!/bin/bash
set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║  Meltano + Elastic: Developer Metrics in the AI Era   ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Step 1: Generate mock data
echo -e "${YELLOW}[1/5] Generating synthetic AI audit logs...${NC}"
cd mock-data
python3 generate_ai_logs.py
cd ..

# Step 2: Start services
echo -e "${YELLOW}[2/5] Starting Docker services...${NC}"
docker-compose up -d

echo "Waiting for Elasticsearch to be ready..."
until curl -s http://localhost:9200/_cluster/health | grep -q '"status":"green"\|"status":"yellow"'; do
    sleep 2
done
echo -e "${GREEN}Elasticsearch is ready!${NC}"

# Step 3: Setup index
echo -e "${YELLOW}[3/5] Setting up Elasticsearch index...${NC}"
bash elastic/setup_index.sh

# Step 4: Run ETL pipeline
echo -e "${YELLOW}[4/5] Running Meltano ETL pipeline...${NC}"

# If no GitHub token, use backup data
if [ -z "$GITHUB_TOKEN" ]; then
    echo -e "${YELLOW}No GITHUB_TOKEN found. Using backup data...${NC}"
    # Load from backup (to be created)
    # curl -s -X POST "http://localhost:9200/_bulk" ...
else
    echo "Extracting from GitHub..."
    docker-compose exec meltano meltano run tap-github target-duckdb
fi

echo "Extracting AI audit logs..."
docker-compose exec meltano meltano run tap-jsonl target-duckdb

echo "Running transforms..."
docker-compose exec meltano bash -c "cd /transforms && duckdb /duckdb/metrics.duckdb < 01_stage_github.sql"
docker-compose exec meltano bash -c "cd /transforms && duckdb /duckdb/metrics.duckdb < 02_stage_ai_logs.sql"
docker-compose exec meltano bash -c "cd /transforms && duckdb /duckdb/metrics.duckdb < 03_enrich_identity.sql"
docker-compose exec meltano bash -c "cd /transforms && duckdb /duckdb/metrics.duckdb < 04_denormalize.sql"

echo "Generating embeddings..."
docker-compose exec meltano python3 /transforms/05_generate_embeddings.py

echo "Loading to Elasticsearch..."
docker-compose exec meltano meltano run tap-duckdb target-elasticsearch

# Step 5: Open Kibana
echo -e "${YELLOW}[5/5] Opening Kibana...${NC}"
echo ""
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  Demo is ready!${NC}"
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "  Elasticsearch: ${CYAN}http://localhost:9200${NC}"
echo -e "  Kibana:        ${CYAN}http://localhost:5601${NC}"
echo ""
echo -e "  Create index pattern: ${YELLOW}contribution_events*${NC}"
echo -e "  Time field: ${YELLOW}timestamp${NC}"
echo ""

# Try to open browser
if command -v open &> /dev/null; then
    open http://localhost:5601
elif command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:5601
fi
