#!/usr/bin/env python3
"""
Generate test data for Claude Monitor stack
This creates sample JSONL log entries to verify the monitoring pipeline works
"""

import json
from datetime import datetime, timezone
from pathlib import Path
import random

# Configure this to point to your Unraid server's logs share
# Use UNC path for Windows: \\UNRAID-IP\claude-monitor\logs\hooks
LOG_PATH = Path(r"\\192.168.1.115\claude-monitor\logs\hooks")

# Or use local path for testing Telegraf locally
# LOG_PATH = Path("./test-logs/hooks")

def generate_test_events():
    """Generate sample hook events"""
    
    # Ensure directory exists
    LOG_PATH.mkdir(parents=True, exist_ok=True)
    
    # Today's log file
    log_file = LOG_PATH / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    
    # Sample subagent types
    subagent_types = ["implementation", "code_reviewer", "pm_agent", "file_editor"]
    tool_names = ["write_to_file", "replace_file_content", "view_file", "grep_search"]
    
    events = []
    
    # Generate 10 sample events
    for i in range(10):
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "hook_event_name": "PostToolUse",
            "session_id": f"test-session-{random.randint(1, 3)}",
            "tool_name": random.choice(tool_names),
            "subagent_type": random.choice(subagent_types),
            "subagent_model": "claude-3-5-sonnet-20241022",
            "tokens_input": random.randint(1000, 10000),
            "tokens_output": random.randint(500, 5000),
            "tokens_cache_read": random.randint(0, 5000),
            "tokens_cache_creation": random.randint(0, 2000),
            "cost_usd": round(random.uniform(0.01, 0.50), 4),
            "duration_ms": random.randint(500, 5000),
            "blocked": random.choice([True, False])
        }
        events.append(event)
    
    # Write to log file
    with open(log_file, 'a') as f:
        for event in events:
            f.write(json.dumps(event) + '\n')
    
    print(f"✅ Generated {len(events)} test events")
    print(f"📁 Written to: {log_file}")
    print(f"\nSample event:")
    print(json.dumps(events[0], indent=2))
    print(f"\n⏳ Wait 10-30 seconds for Telegraf to pick up the data")
    print(f"🔍 Then query in Grafana:")
    print(f"""
from(bucket: "claude-tokens")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "claude_hook_events")
""")

if __name__ == "__main__":
    # First, update LOG_PATH at the top of this file to point to your Unraid server!
    # Then run: python test-data-generator.py
    
    print("🚀 Claude Monitor Test Data Generator")
    print(f"📍 Target: {LOG_PATH}")
    print()
    
    if not LOG_PATH.exists() and "192.168.1.100" in str(LOG_PATH):
        print("⚠️  WARNING: Update LOG_PATH in this script to point to your Unraid server!")
        print("   Example: LOG_PATH = Path(r'\\\\YOUR-UNRAID-IP\\claude-monitor\\logs\\hooks')")
        exit(1)
    
    generate_test_events()
