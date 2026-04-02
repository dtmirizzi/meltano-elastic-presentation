#!/bin/bash
# Setup Elasticsearch index with proper mapping

ES_HOST="${ELASTICSEARCH_HOST:-http://localhost:9200}"
INDEX_NAME="contribution_events"

echo "Setting up Elasticsearch index: $INDEX_NAME"

# Delete existing index if it exists
curl -s -X DELETE "$ES_HOST/$INDEX_NAME" > /dev/null 2>&1

# Create index with mapping
curl -s -X PUT "$ES_HOST/$INDEX_NAME" \
  -H "Content-Type: application/json" \
  -d @"$(dirname "$0")/index_mapping.json" | jq .

echo ""
echo "Index $INDEX_NAME created successfully"

# Verify
curl -s "$ES_HOST/$INDEX_NAME/_mapping" | jq '.contribution_events.mappings.properties | keys'
