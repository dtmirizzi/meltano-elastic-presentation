# Seed Data for Demo

This directory contains pre-extracted data from GitHub so the demo works without network access.

## Files

- `github_commits.jsonl` - Commits from openclaw/openclaw
- `github_prs.jsonl` - Pull requests from openclaw/openclaw  
- `ai_audit_logs.jsonl` - Synthetic AI usage logs

## Usage

The `tap-jsonl` extractor reads these files directly:

```bash
meltano run tap-seed-data target-duckdb
```

## Regenerating

To refresh with live data (when off corporate VPN):

```bash
# Extract from GitHub
meltano run tap-github target-jsonl

# Move to seed-data
mv output/*.jsonl seed-data/
```
