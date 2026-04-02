#!/usr/bin/env python3
"""
05_generate_embeddings.py

Generate dense embeddings for commit messages and PR descriptions
using sentence-transformers, then store back in DuckDB for Elasticsearch.
"""

import duckdb
import os
from sentence_transformers import SentenceTransformer
import numpy as np

# Config
DUCKDB_PATH = os.getenv('DUCKDB_PATH', '/duckdb/metrics.duckdb')
MODEL_NAME = 'all-MiniLM-L6-v2'  # Fast, good quality, 384 dimensions
BATCH_SIZE = 100

def main():
    print(f"Loading embedding model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)
    
    print(f"Connecting to DuckDB: {DUCKDB_PATH}")
    con = duckdb.connect(DUCKDB_PATH)
    
    # Get events that need embeddings
    events = con.execute("""
        SELECT event_id, text_content 
        FROM final.contribution_events_enriched
        WHERE text_content IS NOT NULL 
        AND text_content != ''
    """).fetchall()
    
    print(f"Generating embeddings for {len(events)} events...")
    
    # Process in batches
    results = []
    for i in range(0, len(events), BATCH_SIZE):
        batch = events[i:i+BATCH_SIZE]
        event_ids = [e[0] for e in batch]
        texts = [e[1] for e in batch]
        
        # Generate embeddings
        embeddings = model.encode(texts, show_progress_bar=False)
        
        for event_id, embedding in zip(event_ids, embeddings):
            results.append((event_id, embedding.tolist()))
        
        if (i + BATCH_SIZE) % 500 == 0:
            print(f"  Processed {min(i + BATCH_SIZE, len(events))}/{len(events)}")
    
    print(f"Generated {len(results)} embeddings")
    
    # Create embeddings table
    con.execute("DROP TABLE IF EXISTS final.event_embeddings")
    con.execute("""
        CREATE TABLE final.event_embeddings (
            event_id VARCHAR PRIMARY KEY,
            embedding FLOAT[384]
        )
    """)
    
    # Insert embeddings
    con.executemany(
        "INSERT INTO final.event_embeddings VALUES (?, ?)",
        results
    )
    
    # Create final table with embeddings for Elasticsearch
    print("Creating final export table with embeddings...")
    con.execute("""
        CREATE OR REPLACE TABLE final.contribution_events_for_elastic AS
        SELECT 
            e.*,
            emb.embedding AS text_embedding
        FROM final.contribution_events_enriched e
        LEFT JOIN final.event_embeddings emb ON e.event_id = emb.event_id
    """)
    
    count = con.execute("SELECT COUNT(*) FROM final.contribution_events_for_elastic").fetchone()[0]
    print(f"Created final table with {count} events ready for Elasticsearch")
    
    con.close()
    print("Done!")

if __name__ == "__main__":
    main()
