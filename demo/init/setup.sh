#!/bin/bash
set -e

ES_HOST="${ELASTICSEARCH_HOST:-http://elasticsearch:9200}"
KIBANA_HOST="${KIBANA_HOST:-http://kibana:5601}"
INDEX_NAME="contribution_events"

echo "=== Demo Init ==="

# --- Wait for Elasticsearch ---
echo "Waiting for Elasticsearch..."
until curl -sf "$ES_HOST/_cluster/health" > /dev/null 2>&1; do
    sleep 2
done
echo "Elasticsearch is ready."

# --- Create index with mapping ---
echo "Creating index: $INDEX_NAME"
curl -sf -X DELETE "$ES_HOST/$INDEX_NAME" > /dev/null 2>&1 || true
curl -sf -X PUT "$ES_HOST/$INDEX_NAME" \
    -H "Content-Type: application/json" \
    -d @/init/index_mapping.json > /dev/null
echo "Index created."

# --- Wait for Kibana ---
echo "Waiting for Kibana..."
until curl -sf "$KIBANA_HOST/api/status" > /dev/null 2>&1; do
    sleep 3
done
echo "Kibana is ready."

# --- Import saved objects (index pattern + visualizations + dashboards) ---
echo "Importing Kibana dashboards..."
curl -sf -X POST "$KIBANA_HOST/api/saved_objects/_import?overwrite=true" \
    -H "kbn-xsrf: true" \
    --form file=@/init/dashboards.ndjson > /dev/null
echo "Dashboards imported."

echo ""
echo "=== Init complete ==="
echo "  Elasticsearch: $ES_HOST"
echo "  Kibana:        $KIBANA_HOST"
echo ""
echo "  Run the pipeline to load data, then view dashboards in Kibana."
