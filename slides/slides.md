---
theme: default
title: Developer Metrics in the AI Era
info: |
  ## Meltano + Elastic: Developer Metrics in the AI Era
  
  Building observability for human-AI collaboration
author: DT Mirizzi
keywords: meltano,elasticsearch,dora,metrics,ai,developer-productivity
exportFilename: meltano-elastic-ai-metrics
highlighter: shiki
drawings:
  persist: false
transition: fade-out
mdc: true
---

<style>
@import url('https://fonts.googleapis.com/css2?family=Courier+Prime:wght@400;700&display=swap');

:root {
  --slidev-theme-primary: #2dc7ff;
  --slidev-theme-background: #0a0a0a;
}

/* --- CRT / Terminal effect --- */

/* Scanlines overlay */
.slidev-layout::before {
  content: '';
  position: absolute;
  inset: 0;
  background: repeating-linear-gradient(
    to bottom,
    transparent 0px,
    transparent 1px,
    rgba(0, 0, 0, 0.12) 1px,
    rgba(0, 0, 0, 0.12) 2px
  );
  pointer-events: none;
  z-index: 10;
}

/* Vignette overlay */
.slidev-layout::after {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(
    ellipse at center,
    transparent 50%,
    rgba(0, 0, 0, 0.55) 100%
  );
  pointer-events: none;
  z-index: 10;
}

.slidev-layout {
  background: linear-gradient(rgba(0, 0, 0, 0.9), rgba(0, 0, 0, 0.9)), url('/background.jpg') center/cover no-repeat fixed !important;
  color: rgba(255, 255, 255, 0.87);
  font-family: 'Courier Prime', 'Courier New', monospace;
  position: relative;
  text-shadow: 0 0 6px rgba(45, 199, 255, 0.35);
}

h1, h2, h3 {
  color: #ffffff;
  font-family: 'Courier Prime', 'Courier New', monospace;
  text-shadow: 0 0 10px rgba(45, 199, 255, 0.5), 0 0 20px rgba(45, 199, 255, 0.2);
}

a {
  color: #2dc7ff;
  text-shadow: 0 0 8px rgba(45, 199, 255, 0.6);
}

code {
  background: rgba(255, 255, 255, 0.1);
  color: #2dc7ff;
  text-shadow: 0 0 6px rgba(45, 199, 255, 0.5);
}

pre, .slidev-code {
  font-size: 0.65rem !important;
  line-height: 1.3 !important;
  text-shadow: 0 0 4px rgba(45, 199, 255, 0.3);
}

.shiki,
.slidev-code,
pre.slidev-code,
pre.shiki {
  background: rgba(0, 0, 0, 0.8) !important;
  background-color: rgba(0, 0, 0, 0.8) !important;
  border-radius: 6px;
  padding: 1em !important;
}

.slidev-code-wrapper {
  overflow-x: auto !important;
}

.arch-diagram pre,
.arch-diagram .slidev-code {
  font-size: 1.3rem !important;
  line-height: 1.4 !important;
}

.audit-log pre,
.audit-log .slidev-code {
  font-size: 0.55rem !important;
  line-height: 1.3 !important;
}

.highlight {
  color: #2dc7ff;
  text-shadow: 0 0 8px rgba(45, 199, 255, 0.6);
}

.dim {
  color: rgba(255, 255, 255, 0.5);
  text-shadow: none;
}

.warn {
  color: #ff6b6b;
}

.success {
  color: #69db7c;
}
</style>

# Developer Metrics in the AI Era

<div class="pt-12">
  <span class="dim">Meltano + DuckDB + Elasticsearch</span>
</div>

<div class="abs-br m-6 flex gap-2">
  <span class="dim">DT Mirizzi</span>
  <span class="dim">•</span>
  <span class="dim">April 2026</span>
</div>

---

# About Me

<div class="grid grid-cols-[200px_1fr] gap-8 items-center">

<div>
<img src="/dt-headshot.jpg" class="rounded-full w-48 h-48 object-cover border-2 border-white/20" />
</div>

<div>

### DT Mirizzi

- Principal Software Engineer @ **Palo Alto Networks**
- Previously **Obsidian Security**
- Maintainer of [`target-elasticsearch`](https://hub.meltano.com/loaders/target-elasticsearch/) for Meltano

</div>

</div>

---

# Five Years Ago...

<v-clicks>

I gave a talk on **Meltano + Elasticsearch** for developer metrics.

I built `target-elasticsearch` for Meltano. <span class="dim">(still maintaining it)</span>

**The why:** We saw a massive decline in productivity across a 200-engineer organization. Leadership wanted answers. We needed to collect the *why*.

SPACE and DORA metrics told us most of what we wanted.

</v-clicks>

---

# SPACE & DORA

<div class="grid grid-cols-2 gap-8">

<div>

### DORA <span class="dim">— DevOps Research & Assessment</span>

- **Deployment Frequency** — how often you ship
- **Lead Time for Changes** — commit to production
- **Mean Time to Recovery** — incident response
- **Change Failure Rate** — % of deploys causing failures

</div>

<div v-click>

### SPACE <span class="dim">— Developer Productivity</span>

- **S**atisfaction & Well-being
- **P**erformance
- **A**ctivity
- **C**ommunication & Collaboration
- **E**fficiency & Flow

</div>

</div>

<div class="mt-8 text-2xl" v-click>

The world has changed.

**Our metrics haven't.**

</div>

---
layout: center
---

# Who wrote this code?

<div class="text-6xl mt-8">

🤷

</div>

---

# The Identity Problem

<div class="grid grid-cols-2 gap-8">
<div>

### Before AI

```
PR #1234
Author: @steipete
```

Simple. One person.

</div>
<div v-click>

### After AI

```
PR #1234
Author: @steipete
  └─ GitHub Copilot (suggestions)
  └─ Claude (refactoring)
  └─ Dependabot (deps)
  └─ Human (review + final edit)
```

**Who gets credit?**

</div>
</div>

---

# Your Contribution Graph is Lying

<div class="grid grid-cols-2 gap-8 mt-8">

<div>
<div class="text-center p-4 border border-white/20 rounded mb-4">
  <div class="text-4xl mb-2">👤</div>
  <div class="font-bold">Human</div>
  <div class="dim text-sm">Traditional contributor</div>
</div>

<div class="text-center p-4 border border-white/20 rounded" v-click>
  <div class="text-4xl mb-2">👤✨</div>
  <div class="font-bold">AI-Assisted Human</div>
  <div class="dim text-sm">Copilot, Claude, ChatGPT</div>
</div>
</div>

<div>
<div class="text-center p-4 border border-blue-500/30 rounded mb-4" v-click>
  <div class="text-4xl mb-2">🤖</div>
  <div class="font-bold">Bot</div>
  <div class="dim text-sm">Rule-based automation</div>
  <div class="dim text-xs mt-1">dependabot, renovate, codecov</div>
</div>

<div class="text-center p-4 border border-purple-500/30 rounded" v-click>
  <div class="text-4xl mb-2">🦾</div>
  <div class="font-bold">Autonomous Agent</div>
  <div class="dim text-sm">AI-driven, goal-oriented</div>
  <div class="dim text-xs mt-1">Devin, OpenClaw, Cursor Agent</div>
</div>
</div>

</div>

---

# Bots vs Agents: Know the Difference

<div class="grid grid-cols-2 gap-8">

<div>

### 🤖 Bots (Rule-Based)

- Triggered by events (schedule, webhook)
- Deterministic behavior
- Single-purpose
- **Examples:**
  - dependabot → "update deps"
  - renovate → "update deps"  
  - codecov → "post coverage"

<div class="mt-4 dim text-sm">Easy to identify: predictable, repetitive</div>

</div>

<div v-click>

### 🦾 Agents (Autonomous AI)

- Goal-driven, multi-step reasoning
- Non-deterministic
- Can write features, fix bugs, refactor
- **Examples:**
  - Devin → "implement auth flow"
  - OpenClaw → "fix this issue"
  - Cursor Agent → "refactor module"

<div class="mt-4 dim text-sm">Harder to track: looks like human work</div>

</div>

</div>

<div class="mt-6 text-center" v-click>

<span class="warn">Agents are the hard problem. They do real engineering.</span>

</div>

---

# DORA Metrics: The Cracks

| Metric | Problem in AI Era |
|--------|-------------------|
| **Deployment Frequency** | <span class="warn">Bots inflate this 10x</span> |
| **Lead Time** | <span class="warn">Agents ship instantly</span> |
| **Change Failure Rate** | <span class="warn">Who's accountable? Human or Agent?</span> |
| **Contributor Leaderboard** | <span class="warn">@dependabot is #1, @devin-ai is #2</span> |

<v-click>

<div class="mt-8 p-4 border border-yellow-500/50 rounded bg-yellow-500/10">

**We're not measuring developer productivity.**

We're measuring **bot activity + agent output + AI token consumption**.

</div>

</v-click>

---

# Slop Rate: The Quality Signal

<div class="grid grid-cols-2 gap-8">

<div>

### What is Slop Rate?

```
Slop Rate = Closed PRs / Total PRs
```

PRs that were **closed without merging**:
- Rejected by reviewers
- Abandoned by author
- Superseded by better solution
- Failed CI/CD permanently

</div>

<div v-click>

### Why It Matters for AI

| Contributor Type | Expected Slop |
|-----------------|---------------|
| Human | ~5-10% |
| Bot | ~1-2% |
| Agent | <span class="warn">???</span> |
| AI-Assisted Human | <span class="warn">???</span> |

<div class="mt-4 text-sm">

High agent slop rate = **poor prompt engineering** or **wrong tool for the job**

</div>

</div>

</div>

<div class="mt-6 text-center" v-click>

<span class="highlight">Track slop rate by contributor type to measure AI code quality</span>

</div>

---
layout: center
---

# We need new metrics.

<div class="mt-4 dim">DORA and SPACE got us here. They won't get us there.</div>

---

# ADAPT Metrics

<div class="dim mb-4">A framework for developer metrics in the AI era</div>

<v-clicks>

- **A**ttribution — Who wrote this? Human, bot, agent, AI-assisted human
- **D**istribution — Which models and tools are driving your codebase
- **A**utonomy — Agent task completion, human intervention rate, slop rate
- **P**roductivity — Lines changed per 1K tokens, efficiency per contributor type
- **T**oken Economics — Tokens per PR, tokens per feature, cost per change

</v-clicks>

---

# The Architecture

<div class="arch-diagram">

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Data Sources  │     │   Transform     │     │   Search/Viz    │
├─────────────────┤     ├─────────────────┤     ├─────────────────┤
│ • GitHub API    │────▶│                 │────▶│                 │
│   (OpenClaw)    │     │    DuckDB       │     │  Elasticsearch  │
│                 │     │                 │     │                 │
│ • AI Audit Logs │────▶│  Denormalize    │────▶│  + Embeddings   │
│   (Anthropic-   │     │  + Enrich       │     │                 │
│    style)       │     │  + Classify     │     │    Kibana       │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                                               │
        └───────────── Meltano (orchestration) ─────────┘
```

</div>

---

# Data Model: Denormalized for Elastic

```json {all|4-9|10-15|16-24}
{
  "event_type": "commit",
  "timestamp": "2026-03-28T14:32:15Z",
  "contributor": {
    "login": "steipete",
    "type": "human",           // human | bot | agent
    "org": "openclaw",
    "team": "core"
  },
  "traditional_metrics": {
    "lines_added": 47,
    "lines_deleted": 12,
    "time_to_merge_hours": 4.2,
    "review_cycles": 1
  },
  "ai_metrics": {
    "ai_assisted": true,
    "tokens_input": 2847,
    "tokens_output": 1203,
    "model": "claude-sonnet-4-20250514",
    "tool_calls": ["read_file", "edit_file"],
    "session_id": "sess_pr59760_01"
  },
  "embeddings": { "commit_message_vector": [...] }
}
```

---

# Identity Classification

```python
def classify_contributor(login: str) -> str:
    # Bots: rule-based automation
    if login.endswith('[bot]'):
        return 'bot'
    if login in KNOWN_BOTS:      # dependabot, renovate, codecov
        return 'bot'
    
    # Agents: autonomous AI (the hard problem)
    if login in KNOWN_AGENTS:    # devin-ai, cursor-agent, openclaw-agent
        return 'agent'
    
    return 'human'

def enrich_event(event, ai_audit_logs) -> dict:
    """Join on user_id + timestamp window"""
    ai_session = find_matching_session(event, ai_audit_logs)
    
    return {
        **event,
        'ai_assisted': ai_session is not None,
        'ai_tokens': ai_session.tokens_total if ai_session else 0,
        'ai_model': ai_session.model if ai_session else None,
        # Agent-specific
        'autonomous': event.contributor_type == 'agent',
        'required_human_review': ai_session.had_intervention if ai_session else False
    }
```

---

# AI Audit Log Format

<div class="audit-log">

```json
{
  "event_id": "evt_a1b2c3d4",
  "timestamp": "2026-03-28T14:32:15Z",
  "user_id": "usr_steipete",
  "model": "claude-sonnet-4-20250514",
  "tokens_input": 2847,
  "tokens_output": 1203,
  "session_id": "sess_pr59760_01",
  "tool_calls": ["read_file", "edit_file", "run_terminal"],
  "pr_number": 59760
}
```

</div>

<div class="mt-4 dim">

Join on `user_id` + timestamp window to enrich GitHub events with AI usage data.

</div>

---

# Collecting Session Metrics

You can't analyze what you don't capture.

<v-clicks>

**Tag every PR and commit with the AI session that produced it.**

```bash
# Claude Code embeds session IDs in commits
Co-Authored-By: Claude (session_id: sess_abc123)
```

```bash
# Or tag PRs via labels / metadata
gh pr create --body "ai_session_id: sess_abc123"
```

- Claude Code exposes session IDs — capture them
- Build hooks that auto-tag commits with session context
- Without this link, AI audit logs are **orphaned data**
- The join key between your git history and token usage is the **session ID**

</v-clicks>

---

# The Transform: DuckDB Denormalization

<div class="audit-log">

```sql
CREATE TABLE contribution_events AS
SELECT
    'commit_' || sha AS event_id,
    'commit' AS event_type,
    c.timestamp::timestamp AS timestamp,
    author_login AS contributor_login,
    CASE
        WHEN author_login LIKE '%[bot]' THEN 'bot'
        WHEN author_login IN ('devin-ai', 'cursor-agent') THEN 'agent'
        ELSE 'human'
    END AS contributor_type,
    additions AS lines_added,
    COALESCE(ai.tokens_total, 0) AS ai_tokens_total,
    ai.model AS ai_model,
    ai.tokens_total > 0 AS ai_assisted
FROM raw_commits c
LEFT JOIN (
    SELECT DISTINCT ON(user_email) *
    FROM raw_ai_logs WHERE pr_number IS NULL
    ORDER BY user_email, tokens_total DESC
) ai ON c.author_email = ai.user_email
```

</div>

---
layout: center
class: text-center
---

# Live Demo

<div class="text-6xl my-8">🚀</div>

**OpenClaw repository + Synthetic AI data**

Traditional Dashboard → AI-Era Dashboard → Semantic Search

---

# Demo: Traditional Dashboard

<div class="text-center dim">

*[Live Kibana Dashboard - Traditional DORA Metrics]*

</div>

<v-clicks>

- DORA gauges look great! ✅
- Commits trending up! 📈
- But wait... look at the **contributor leaderboard** 🤔
- @dependabot has 2x the commits of any human
- @renovate is #3
- What are we actually measuring?

</v-clicks>

---

# Demo: AI-Era Dashboard

<div class="text-center dim">

*[Live Kibana Dashboard - AI-Era Metrics]*

</div>

<v-clicks>

- **Identity Breakdown**: 45% human, 35% bot, 20% AI-assisted
- **Tokens/PR**: Average 4,200 tokens per pull request
- **True Attribution**: PR #59760 → 1 human + 3 AI sessions
- **Model Distribution**: 60% Claude, 30% GPT-4, 10% other
- **DORA (Humans Only)**: Now we see the real velocity

</v-clicks>

---

# Demo: Semantic Search

<div class="text-center dim">

*[Live Kibana - Dense Vector Search]*

</div>

```
Query: "Find PRs that refactored callback handling"
```

<v-click>

Results ranked by semantic similarity, not keyword match.

- PR #59760: "refactor(telegram): centralize approval callback shaping"
- PR #58234: "fix(slack): callback race condition" 
- PR #57891: "refactor: webhook handler consolidation"

**Dense embeddings** generated during ETL, stored in Elasticsearch.

</v-click>

---

# The Transform: DuckDB → Elastic

```sql
-- 04_denormalize.sql
WITH github_events AS (
  SELECT * FROM staging_github
),
ai_sessions AS (
  SELECT * FROM staging_ai_audit_logs
),
enriched AS (
  SELECT 
    g.*,
    classify_contributor(g.login) AS contributor_type,
    COALESCE(a.tokens_total, 0) AS ai_tokens,
    COALESCE(a.model, NULL) AS ai_model,
    a.session_id IS NOT NULL AS ai_assisted
  FROM github_events g
  LEFT JOIN ai_sessions a 
    ON g.user_email = a.user_email
    AND a.timestamp BETWEEN g.timestamp - INTERVAL '1 hour' 
                        AND g.timestamp + INTERVAL '1 hour'
)
SELECT * FROM enriched;
```

---

# Build It Yourself

```bash
# Clone the repo
git clone https://github.com/dtmirizzi/meltano-elastic-presentation

# Start the stack
cd demo && docker-compose up -d

# Run the pipeline
docker-compose exec meltano meltano run tap-github target-duckdb
docker-compose exec meltano meltano run tap-jsonl target-duckdb  
docker-compose exec meltano meltano invoke dbt:run
docker-compose exec meltano meltano run tap-duckdb target-elasticsearch

# Open dashboards
open http://localhost:5601
```

<div class="mt-8 text-center">

**All open source. All in Docker.**

<div class="mt-4 dim text-sm">

`target-elasticsearch` → [hub.meltano.com/loaders/target-elasticsearch](https://hub.meltano.com/loaders/target-elasticsearch/)

</div>

</div>

---

# So What Did We Find?

It was a confluence of issues — not one root cause.

<v-clicks>

- **RTO policies** decreased morale, engagement dropped
- **GitLab runner migration** led to longer build & deployment times
- **Build fragility** compounded — flaky CI eroded trust in the pipeline

</v-clicks>

<div class="mt-6" v-click>

The metrics told the story. Without them, it was all anecdotal.

</div>

---

# Why It Matters More Now

Back then we were measuring **humans and their tools**.

Now we're onboarding **autonomous agents** — contributors that:

<v-clicks>

- Ship code without human initiation
- Don't have morale, but do have failure rates
- Can amplify problems *and* mask them
- Need accountability just like humans do

</v-clicks>

<div class="mt-6 p-3 border border-blue-500/30 rounded bg-blue-500/10" v-click>

If we needed metrics to diagnose a productivity decline across 200 engineers, imagine diagnosing one across **200 engineers + 50 agents**.

</div>

---
layout: center
---

# Key Takeaways

<v-clicks>

1. **DORA metrics still matter** — but they need filtering

2. **Identity is complex now** — human, bot, agent, AI-assisted

3. **Token economics are real** — track AI consumption per feature

4. **Denormalize for Elastic** — enrich at ETL

5. **Semantic search is powerful** — embed everything

</v-clicks>

---
layout: center
class: text-center
---

# Your metrics need to evolve with your tools.

<div class="mt-8 flex justify-center items-center gap-12">

<div>
<img src="/qr-dtizzal.png" alt="dtizzal.com" class="w-32 h-32" />
<div class="dim text-sm mt-2">dtizzal.com</div>
</div>

<div>
<img src="/qr-repo.png" alt="GitHub Repo" class="w-32 h-32" />
<div class="dim text-sm mt-2">Slides + Demo Repo</div>
</div>

<div class="text-left">

**DT Mirizzi**

<div class="dim text-sm mt-2">

🔌 hub.meltano.com/loaders/target-elasticsearch

</div>

</div>

</div>

---
layout: center
class: text-center
---

# Questions?

<div class="text-6xl my-8">🦞</div>

<div class="dim">

The lobster way.

</div>

<div class="mt-8">
<img src="/qr-dtizzal.png" alt="dtizzal.com" class="w-32 h-32 mx-auto opacity-70" />
</div>
