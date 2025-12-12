#!/usr/bin/env python3
"""
PreToolUse Hook: Logs all tool invocations before execution.
Critical for tracking subagent launches and MCP tool calls.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

# Import our logging utility
sys.path.insert(0, str(Path(__file__).parent))
from send_event import write_hook_event, write_mcp_event

def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get("tool_name")
    tool_input = input_data.get("tool_input", {})
    session_id = input_data.get("session_id")

    # Build event structure
    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "hook_event_name": "PreToolUse",
        "session_id": session_id,
        "tool_name": tool_name,
    }

    # Extract subagent type if this is a Task tool launch
    if tool_name == "Task":
        event["subagent_type"] = tool_input.get("subagent_type", "unknown")
        event["subagent_description"] = tool_input.get("description", "")
        event["subagent_model"] = tool_input.get("model", "default")

    # Track MCP tool invocations separately for usage analysis
    if tool_name.startswith("mcp__"):
        # Extract MCP server name (e.g., "mcp__docker__list_containers" -> "docker")
        parts = tool_name.split("__")
        mcp_server = parts[1] if len(parts) >= 2 else "unknown"

        mcp_event = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "mcp_server_name": mcp_server,
            "tool_name": tool_name,
            "session_id": session_id,
            "invocation_count": 1,
        }
        write_mcp_event(mcp_event)

    # Write to hooks log
    write_hook_event(event, "PreToolUse")

    # Don't block execution
    sys.exit(0)

if __name__ == "__main__":
    main()
