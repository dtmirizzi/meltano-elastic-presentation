#!/usr/bin/env python3
"""
generate_ai_logs.py

Generate synthetic AI audit logs that can be joined with real GitHub data.
Simulates Anthropic-style API usage logs for OpenClaw contributors.
"""

import json
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

# Config
OUTPUT_DIR = Path(__file__).parent / "ai_audit_logs"
NUM_DAYS = 90  # Generate 90 days of data
EVENTS_PER_DAY_RANGE = (50, 200)

# Real OpenClaw contributors (from GitHub API)
CONTRIBUTORS = [
    # Humans (may be AI-assisted)
    {"login": "steipete", "email": "steipete@openclaw.dev", "weight": 0.20, "type": "human"},
    {"login": "vincentkoc", "email": "vincent@openclaw.dev", "weight": 0.12, "type": "human"},
    {"login": "obviyus", "email": "obviyus@openclaw.dev", "weight": 0.08, "type": "human"},
    {"login": "gumadeiras", "email": "gumadeiras@openclaw.dev", "weight": 0.06, "type": "human"},
    {"login": "Takhoffman", "email": "takhoffman@openclaw.dev", "weight": 0.05, "type": "human"},
    {"login": "qkal", "email": "qkal@openclaw.dev", "weight": 0.04, "type": "human"},
    {"login": "linghaoSu", "email": "linghaosu@openclaw.dev", "weight": 0.04, "type": "human"},
    {"login": "openperf", "email": "openperf@openclaw.dev", "weight": 0.04, "type": "human"},
    
    # Bots (rule-based automation)
    {"login": "dependabot[bot]", "email": "dependabot@github.com", "weight": 0.08, "type": "bot"},
    {"login": "renovate[bot]", "email": "renovate@openclaw.dev", "weight": 0.06, "type": "bot"},
    {"login": "codecov[bot]", "email": "codecov@openclaw.dev", "weight": 0.03, "type": "bot"},
    
    # Autonomous Agents (AI-driven, goal-oriented)
    {"login": "openclaw-agent", "email": "agent@openclaw.dev", "weight": 0.08, "type": "agent"},
    {"login": "devin-ai", "email": "devin@openclaw.dev", "weight": 0.06, "type": "agent"},
    {"login": "cursor-agent", "email": "cursor@openclaw.dev", "weight": 0.04, "type": "agent"},
    {"login": "aider-bot", "email": "aider@openclaw.dev", "weight": 0.02, "type": "agent"},
]

MODELS = [
    {"name": "claude-sonnet-4-20250514", "weight": 0.45},
    {"name": "claude-3-5-sonnet-20241022", "weight": 0.15},
    {"name": "gpt-4o", "weight": 0.25},
    {"name": "gpt-4-turbo", "weight": 0.10},
    {"name": "deepseek-coder", "weight": 0.05},
]

TOOL_CALLS = [
    "read_file",
    "edit_file", 
    "search_codebase",
    "run_terminal",
    "list_directory",
    "create_file",
    "delete_file",
    "git_diff",
    "git_commit",
    "run_tests",
]

EVENT_TYPES = [
    "completion.create",
    "chat.create",
    "edit.create",
]

BRANCHES = [
    "main",
    "refactor/telegram-callbacks",
    "fix/task-flow-cli",
    "fix/media-understanding",
    "feature/mcp-integration",
    "deps/typescript-5.4",
    "fix/auth-flow",
    "feature/streaming",
]

FILE_PATHS = [
    "src/telegram/handler.ts",
    "src/telegram/approvals.ts",
    "src/tasks/cli.ts",
    "src/tasks/index.ts",
    "src/media/transcription.ts",
    "src/media/request.ts",
    "src/utils/dns.ts",
    "src/core/agent.ts",
    "src/core/memory.ts",
    "src/mcp/client.ts",
    "package.json",
    "tsconfig.json",
    "README.md",
]


def weighted_choice(items):
    """Choose item based on weight."""
    weights = [item["weight"] for item in items]
    return random.choices(items, weights=weights, k=1)[0]


def generate_event(timestamp, session_id=None, pr_number=None):
    """Generate a single AI audit log event."""
    contributor = weighted_choice(CONTRIBUTORS)
    model = weighted_choice(MODELS)
    
    # Token counts vary by model and complexity
    base_input = random.randint(500, 5000)
    base_output = random.randint(200, 3000)
    
    # Some sessions are more complex
    complexity = random.choice([1, 1, 1, 2, 2, 3])
    tokens_input = base_input * complexity
    tokens_output = base_output * complexity
    
    # Tool calls
    num_tools = random.choices([0, 1, 2, 3, 4, 5], weights=[0.1, 0.2, 0.3, 0.2, 0.15, 0.05])[0]
    tools = random.sample(TOOL_CALLS, min(num_tools, len(TOOL_CALLS)))
    
    # File paths
    num_files = random.randint(1, 4)
    files = random.sample(FILE_PATHS, min(num_files, len(FILE_PATHS)))
    
    event = {
        "event_id": f"evt_{uuid.uuid4().hex[:12]}",
        "timestamp": timestamp.isoformat() + "Z",
        "event_type": random.choice(EVENT_TYPES),
        "user_id": f"usr_{contributor['login']}",
        "user_email": contributor["email"],
        "organization_id": "org_openclaw",
        "model": model["name"],
        "tokens_input": tokens_input,
        "tokens_output": tokens_output,
        "tokens_total": tokens_input + tokens_output,
        "session_id": session_id or f"sess_{uuid.uuid4().hex[:8]}",
        "tool_calls": tools,
        "request_context": {
            "repo": "openclaw/openclaw",
            "pr_number": pr_number,
            "branch": random.choice(BRANCHES),
            "file_paths": files,
        },
        "response_metadata": {
            "stop_reason": random.choice(["end_turn", "max_tokens", "tool_use"]),
            "latency_ms": random.randint(500, 8000),
        },
    }
    
    return event


def generate_session(start_time):
    """Generate a coding session (multiple events)."""
    session_id = f"sess_{uuid.uuid4().hex[:8]}"
    pr_number = random.choice([None, None, random.randint(59000, 60000)])
    
    num_events = random.randint(1, 15)
    events = []
    
    current_time = start_time
    for _ in range(num_events):
        event = generate_event(current_time, session_id, pr_number)
        events.append(event)
        # Time between events in a session
        current_time += timedelta(minutes=random.randint(1, 20))
    
    return events


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Clear existing files
    for f in OUTPUT_DIR.glob("*.jsonl"):
        f.unlink()
    
    print(f"Generating {NUM_DAYS} days of synthetic AI audit logs...")
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=NUM_DAYS)
    
    total_events = 0
    current_date = start_date
    
    while current_date < end_date:
        # Generate daily file
        date_str = current_date.strftime("%Y-%m-%d")
        output_file = OUTPUT_DIR / f"ai_logs_{date_str}.jsonl"
        
        events_today = random.randint(*EVENTS_PER_DAY_RANGE)
        daily_events = []
        
        # Generate sessions throughout the day
        num_sessions = random.randint(5, 20)
        for _ in range(num_sessions):
            # Random time during work hours (6am - 10pm)
            hour = random.randint(6, 22)
            minute = random.randint(0, 59)
            session_start = current_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            session_events = generate_session(session_start)
            daily_events.extend(session_events)
        
        # Sort by timestamp
        daily_events.sort(key=lambda e: e["timestamp"])
        
        # Write to file
        with open(output_file, "w") as f:
            for event in daily_events:
                f.write(json.dumps(event) + "\n")
        
        total_events += len(daily_events)
        current_date += timedelta(days=1)
    
    print(f"Generated {total_events} events across {NUM_DAYS} days")
    print(f"Output directory: {OUTPUT_DIR}")
    
    # Also write a combined sample file
    sample_file = OUTPUT_DIR.parent / "samples" / "ai_audit_log_generated.jsonl"
    sample_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Take first 100 events as sample
    all_files = sorted(OUTPUT_DIR.glob("*.jsonl"))
    sample_events = []
    for f in all_files[:5]:
        with open(f) as fh:
            for line in fh:
                sample_events.append(json.loads(line))
                if len(sample_events) >= 100:
                    break
        if len(sample_events) >= 100:
            break
    
    with open(sample_file, "w") as f:
        for event in sample_events:
            f.write(json.dumps(event) + "\n")
    
    print(f"Sample file: {sample_file}")


if __name__ == "__main__":
    main()
