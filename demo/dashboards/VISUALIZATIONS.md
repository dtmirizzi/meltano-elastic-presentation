# Dashboard Visualizations Specification

## Dashboard 1: Traditional DORA Metrics
*Purpose: Show classic metrics and their limitations*

### T1: Deployment Frequency (Gauge)
- **Query**: Count of merged PRs per day/week
- **Visualization**: Gauge with ranges (Elite/High/Medium/Low)
- **Limitation**: Bots inflate this metric

### T2: Lead Time for Changes (Gauge)  
- **Query**: Average `time_to_merge_hours`
- **Visualization**: Gauge (< 1 day = Elite, < 1 week = High, etc.)
- **Limitation**: AI PRs often instant

### T3: Mean Time to Recovery (Gauge)
- **Query**: Average time to close "bug" or "fix" labeled issues
- **Visualization**: Gauge
- **Note**: Would need issue labels - mock this

### T4: Change Failure Rate (Gauge)
- **Query**: % of PRs with "revert" or "hotfix" in title
- **Visualization**: Gauge (< 15% = Elite)
- **Limitation**: Who's accountable?

### T5: Commits Over Time (Line Chart)
- **Query**: Date histogram of commits
- **X-axis**: Date
- **Y-axis**: Commit count
- **Limitation**: Masks identity - all commits look the same

### T6: PR Cycle Time Distribution (Histogram)
- **Query**: Distribution of `time_to_merge_hours`
- **Bins**: 0-1h, 1-4h, 4-24h, 1-3d, 3-7d, 7d+
- **Limitation**: AI-assisted PRs skew left

### T7: Contributor Leaderboard (Table)
- **Query**: Top contributors by commit count
- **Columns**: Login, Commits, Lines Changed
- **⚠️ KEY LIMITATION**: bots will dominate this

### T8: Code Churn by Author (Bar Chart)
- **Query**: Sum of (lines_added + lines_deleted) by contributor
- **Stacked by**: Added vs Deleted
- **Limitation**: AI-assisted hidden

---

## Dashboard 2: AI-Era Metrics
*Purpose: Show the full picture*

### A1: Identity Breakdown (Pie/Donut)
- **Query**: Count by `contributor_type`
- **Segments**: human, bot, agent
- **Colors**: Green (human), Blue (bot), Purple (agent)

### A2: Tokens Consumed Over Time (Line Chart)
- **Query**: Date histogram, sum `ai_tokens_total`
- **Split by**: `ai_model`
- **Y-axis**: Total tokens
- **Insight**: See AI usage trends

### A3: Tokens Per PR (Histogram)
- **Query**: Distribution of `ai_tokens_total` where event_type = 'pull_request'
- **Bins**: 0, 1-1K, 1K-5K, 5K-10K, 10K-50K, 50K+
- **Insight**: Effort distribution

### A4: AI-Assisted vs Pure Human (Stacked Bar)
- **Query**: Count by week, split by `is_ai_assisted_human`
- **Filter**: `contributor_type = 'human'`
- **Stack**: Pure Human vs AI-Assisted Human
- **Insight**: Adoption trend

### A5: True Attribution (Sankey or Data Table)
- **For Sankey**: PR → Contributors (multiple edges)
- **For Table**: PR Number | Human Contributors | Bot Contributors | AI Sessions
- **Query**: Group by `pr_number`, collect contributors
- **Insight**: See all actors on a PR

### A6: Lines Changed per 1K Tokens (Gauge)
- **Query**: Average `lines_per_1k_tokens`
- **Visualization**: Gauge (higher = more efficient)
- **Ranges**: < 10 (low), 10-50 (medium), > 50 (high)

### A7: Model Usage Distribution (Pie)
- **Query**: Count by `ai_model` where `ai_model` is not null
- **Segments**: claude-sonnet-4, gpt-4o, etc.

### A8: Agent Session Timeline (Timeline/TSVB)
- **Query**: Events where `contributor_type = 'agent'`
- **X-axis**: Time
- **Y-axis**: Agent login
- **Bars**: Duration of sessions

### A9: Human Oversight Required % (Gauge)
- **Query**: % of AI-assisted PRs that had human review comments > 0
- **Visualization**: Gauge
- **Note**: Higher = more oversight needed

### A10: DORA Metrics - Humans Only (Gauges)
- **Same as T1-T4 but filtered**: `contributor_type = 'human'`
- **Purpose**: Compare filtered vs unfiltered

### A11: Agent Autonomy Score (Gauge)
- **Query**: % of agent PRs merged without human intervention
- **Visualization**: Gauge (0-100%)
- **Insight**: How independent are your agents?

### A12: Bot vs Agent Comparison (Bar Chart)
- **Query**: Count of events by contributor_type (bot vs agent)
- **Split by**: event_type (commit, PR, review)
- **Insight**: Bots do deps, agents do features

### A13: Agent Task Completion (Table)
- **Query**: PRs where `contributor_type = 'agent'`
- **Columns**: Agent, PR Title, Tokens Used, Human Interventions, Merged
- **Insight**: Per-agent productivity tracking

### A14: Change Failure Rate by Contributor Type (Bar)
- **Query**: % of PRs with revert/hotfix, grouped by contributor_type
- **Bars**: Human, Bot, Agent
- **Insight**: Who introduces more bugs?

### A15: Slop Rate by Contributor Type (Bar)
- **Query**: % of PRs closed without merge, grouped by contributor_type
- **Calculation**: `count(state='closed' AND merged_at IS NULL) / count(*)`
- **Bars**: Human, Bot, Agent, AI-Assisted Human
- **Insight**: AI code quality signal

### A16: Slop Rate Over Time (Line)
- **Query**: Weekly slop rate trend
- **Split by**: contributor_type
- **Y-axis**: % closed without merge
- **Insight**: Is AI quality improving?

### A17: Slop Rate vs Tokens (Scatter)
- **Query**: Per-PR: tokens_total vs was_merged (0/1)
- **X-axis**: Tokens used
- **Y-axis**: Merge rate
- **Insight**: Does more AI effort = better outcomes?

---

## Dashboard 3: Semantic Search
*Purpose: Dense vector search demo*

### S1: Semantic Search Bar
- **Type**: Custom search input + results table
- **Query**: KNN search on `text_embedding`
- **Returns**: Top 10 similar commits/PRs
- **Display**: event_id, contributor, text_content, score

### S2: Similar Contributions Panel
- **Input**: Selected event from S1
- **Query**: KNN neighbors
- **Display**: Related commits/PRs with similarity score

---

## Kibana Setup Notes

### Index Patterns
```
contribution_events-*
```

### Time Field
```
timestamp
```

### Scripted Fields (optional)
```painless
// efficiency_score
if (doc['ai_tokens_total'].size() > 0 && doc['ai_tokens_total'].value > 0) {
  return (doc['lines_added'].value + doc['lines_deleted'].value) * 1000.0 / doc['ai_tokens_total'].value;
}
return 0;
```

### Filters for Dashboard Sections
- **Traditional View**: No filters (show limitation)
- **AI-Era View**: Full data
- **Humans Only**: `contributor_type: human`
- **Automated Only**: `is_automated: true`
