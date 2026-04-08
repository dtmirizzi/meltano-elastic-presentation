#!/usr/bin/env python3
"""
RAG search over contribution_events using Elasticsearch KNN + Claude.

Usage:
    python search.py "Which contributors have the highest slop rate?"
    python search.py "Find PRs related to refactoring"
    python search.py "Who uses the most AI tokens?"
"""

import json
import os
import sys
import requests

ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
INDEX = "contribution_events"


def semantic_search(query, k=20):
    """KNN search using dense vector embeddings."""
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("sentence-transformers not installed, falling back to keyword search")
        return keyword_search(query, k)

    model = SentenceTransformer("all-MiniLM-L6-v2")
    query_embedding = model.encode(query).tolist()

    resp = requests.post(
        f"{ES_HOST}/{INDEX}/_search",
        json={
            "size": k,
            "knn": {
                "field": "text_embedding",
                "query_vector": query_embedding,
                "k": k,
                "num_candidates": k * 5
            },
            "_source": {
                "excludes": ["text_embedding"]
            }
        },
        headers={"Content-Type": "application/json"}
    )

    if resp.status_code != 200:
        print(f"KNN search failed ({resp.status_code}), falling back to keyword search")
        return keyword_search(query, k)

    return resp.json()["hits"]["hits"]


def keyword_search(query, k=20):
    """Fallback keyword search."""
    resp = requests.post(
        f"{ES_HOST}/{INDEX}/_search",
        json={
            "size": k,
            "query": {"match": {"text_content": query}},
            "_source": {"excludes": ["text_embedding"]}
        },
        headers={"Content-Type": "application/json"}
    )
    return resp.json()["hits"]["hits"]


def get_index_stats():
    """Get aggregate stats to give the LLM broader context."""
    resp = requests.post(
        f"{ES_HOST}/{INDEX}/_search",
        json={
            "size": 0,
            "aggs": {
                "by_type": {"terms": {"field": "contributor_type"}},
                "total_tokens": {"sum": {"field": "ai_tokens_total"}},
                "total_cost": {"sum": {"field": "ai_cost_usd"}},
                "models": {"terms": {"field": "ai_model", "size": 10}},
                "slop_rate": {"avg": {"field": "is_slop"}},
                "top_contributors": {
                    "terms": {"field": "contributor_login", "size": 10},
                    "aggs": {
                        "tokens": {"sum": {"field": "ai_tokens_total"}},
                        "cost": {"sum": {"field": "ai_cost_usd"}},
                        "type": {"terms": {"field": "contributor_type"}},
                        "slop_count": {"filter": {"term": {"is_slop": True}}}
                    }
                }
            }
        },
        headers={"Content-Type": "application/json"}
    )
    return resp.json().get("aggregations", {})


def ask_claude(question, search_results, stats):
    """Send question + context to Claude API."""
    if not ANTHROPIC_API_KEY:
        print("\nNo ANTHROPIC_API_KEY set. Showing retrieved context instead.\n")
        print("=== Retrieved Documents ===")
        for hit in search_results[:5]:
            src = hit["_source"]
            print(f"  [{src.get('event_type')}] {src.get('contributor_login')} "
                  f"({src.get('contributor_type')}) - {src.get('text_content', '')[:80]}")
            print(f"    tokens={src.get('ai_tokens_total',0)} cost=${src.get('ai_cost_usd',0):.2f} "
                  f"slop={src.get('is_slop')} model={src.get('ai_model')}")
        print("\n=== Aggregate Stats ===")
        print(json.dumps(stats, indent=2, default=str))
        return

    # Build context
    docs_context = []
    for hit in search_results:
        src = hit["_source"]
        docs_context.append(json.dumps(src, default=str))

    context = f"""You are analyzing developer contribution metrics from an Elasticsearch index.

=== Aggregate Stats ===
{json.dumps(stats, indent=2, default=str)}

=== Relevant Documents ({len(search_results)} results) ===
{chr(10).join(docs_context)}
"""

    resp = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        },
        json={
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 1024,
            "messages": [
                {"role": "user", "content": f"{context}\n\nQuestion: {question}"}
            ]
        }
    )

    if resp.status_code == 200:
        answer = resp.json()["content"][0]["text"]
        print(f"\n{answer}")
    else:
        print(f"Claude API error: {resp.status_code} - {resp.text}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python search.py \"your question here\"")
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    print(f"🔍 Question: {question}")

    print("📊 Fetching index stats...")
    stats = get_index_stats()

    print("🔎 Searching contribution events...")
    results = semantic_search(question)
    print(f"  ✓ Found {len(results)} relevant documents")

    ask_claude(question, results, stats)


if __name__ == "__main__":
    main()
