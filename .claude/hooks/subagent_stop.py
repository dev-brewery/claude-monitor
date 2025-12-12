#!/usr/bin/env python3
"""
SubagentStop Hook: Logs when subagents complete their tasks.
Useful for measuring subagent duration and overall session structure.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from send_event import write_hook_event

def main():
    input_data = json.load(sys.stdin)

    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "hook_event_name": "SubagentStop",
        "session_id": input_data.get("session_id"),
        "reason": input_data.get("reason", "completed"),
    }

    write_hook_event(event, "SubagentStop")
    sys.exit(0)

if __name__ == "__main__":
    main()
