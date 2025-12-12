#!/usr/bin/env python3
"""
Core logging utility for Claude Code monitoring.
Writes structured JSON to log files for Telegraf ingestion.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

# IMPORTANT: Configure this path to point to your Unraid DATA share (not appdata!)
# The data share is on a dedicated SSD for optimal write performance
#
# Option 1 (Windows SMB): Path(r"\\UNRAID-SERVER\claude-monitor\logs")
# Option 2 (Linux/Mac SMB): Path("/mnt/unraid/claude-monitor/logs")
# Option 3 (Local dev with sync): Path.home() / "claude-monitoring" / "logs"
#
# For testing, you can use a local path, then sync to Unraid later:
# Windows: robocopy LOCAL_PATH \\UNRAID-SERVER\claude-monitor\logs /MIR
# Linux/Mac: rsync -avz LOCAL_PATH/ user@unraid:/mnt/user/claude-monitor/logs/
LOG_BASE = Path(r"\\192.168.1.115\claude-monitor\logs")  # Write directly to Unraid server

def write_hook_event(event_data: dict, event_type: str):
    """Write hook event to JSONL file for Telegraf tail input."""
    log_file = LOG_BASE / "hooks" / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Add timestamp if not present
    if "timestamp" not in event_data:
        event_data["timestamp"] = datetime.utcnow().isoformat() + "Z"

    # Append to daily rotating log file
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(event_data) + "\n")

def write_session_event(event_data: dict):
    """Write session summary to JSONL file."""
    log_file = LOG_BASE / "sessions" / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    log_file.parent.mkdir(parents=True, exist_ok=True)

    if "timestamp" not in event_data:
        event_data["timestamp"] = datetime.utcnow().isoformat() + "Z"

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(event_data) + "\n")

def write_mcp_event(event_data: dict):
    """Write MCP tool usage to JSONL file."""
    log_file = LOG_BASE / "mcp-tools" / f"{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    log_file.parent.mkdir(parents=True, exist_ok=True)

    if "timestamp" not in event_data:
        event_data["timestamp"] = datetime.utcnow().isoformat() + "Z"

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(event_data) + "\n")

if __name__ == "__main__":
    # Read stdin from Claude Code hook
    input_data = json.load(sys.stdin)
    event_type = input_data.get("hook_event_name", "unknown")

    # Route to appropriate log file
    if event_type in ["SessionStart", "SessionEnd"]:
        write_session_event(input_data)
    else:
        write_hook_event(input_data, event_type)

    # Exit successfully (don't block Claude Code execution)
    sys.exit(0)
