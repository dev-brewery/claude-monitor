#!/usr/bin/env python3
"""
PostToolUse Hook: Captures token usage and costs after tool execution.
This is THE CRITICAL hook for token cost tracking.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from send_event import write_hook_event

def parse_transcript_for_tokens(transcript_path: str) -> dict:
    """
    Parse Claude Code transcript JSONL to extract token usage from latest API call.

    Transcript format (last few lines typically contain usage data):
    {"type": "api_request", "usage": {"input_tokens": 500, "output_tokens": 150, ...}}
    """
    if not transcript_path or not Path(transcript_path).exists():
        return {}

    try:
        # Read last 10 lines (API usage usually in recent lines)
        with open(transcript_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # Search backwards for most recent api_request
        for line in reversed(lines[-10:]):
            try:
                entry = json.loads(line)
                if entry.get("type") == "api_request" and "usage" in entry:
                    usage = entry["usage"]
                    return {
                        "tokens_input": usage.get("input_tokens", 0),
                        "tokens_output": usage.get("output_tokens", 0),
                        "tokens_cache_read": usage.get("cache_read_input_tokens", 0),
                        "tokens_cache_creation": usage.get("cache_creation_input_tokens", 0),
                    }
            except json.JSONDecodeError:
                continue
    except Exception:
        pass

    return {}

def calculate_cost(tokens_input: int, tokens_output: int,
                   tokens_cache_read: int, tokens_cache_creation: int,
                   model: str = "claude-sonnet-4-5") -> float:
    """
    Calculate cost in USD based on Anthropic pricing (Dec 2024).

    Claude Sonnet 4.5:
    - Input: $3.00 / 1M tokens
    - Output: $15.00 / 1M tokens
    - Cache read: $0.30 / 1M tokens
    - Cache write: $3.75 / 1M tokens
    """
    cost = 0.0

    if "sonnet-4-5" in model.lower() or "sonnet-4.5" in model.lower():
        cost += (tokens_input / 1_000_000) * 3.00
        cost += (tokens_output / 1_000_000) * 15.00
        cost += (tokens_cache_read / 1_000_000) * 0.30
        cost += (tokens_cache_creation / 1_000_000) * 3.75
    elif "opus-4-5" in model.lower() or "opus-4.5" in model.lower():
        # Opus 4.5 pricing (if user switches models)
        cost += (tokens_input / 1_000_000) * 15.00
        cost += (tokens_output / 1_000_000) * 75.00
        cost += (tokens_cache_read / 1_000_000) * 1.50
        cost += (tokens_cache_creation / 1_000_000) * 18.75
    elif "haiku" in model.lower():
        # Haiku pricing
        cost += (tokens_input / 1_000_000) * 0.80
        cost += (tokens_output / 1_000_000) * 4.00
        cost += (tokens_cache_read / 1_000_000) * 0.08
        cost += (tokens_cache_creation / 1_000_000) * 1.00

    return round(cost, 6)

def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get("tool_name")
    session_id = input_data.get("session_id")
    transcript_path = input_data.get("transcript_path")
    tool_response = input_data.get("tool_response", {})

    # Parse transcript for token data
    token_data = parse_transcript_for_tokens(transcript_path)

    # Calculate cost
    cost_usd = 0.0
    if token_data:
        cost_usd = calculate_cost(
            token_data.get("tokens_input", 0),
            token_data.get("tokens_output", 0),
            token_data.get("tokens_cache_read", 0),
            token_data.get("tokens_cache_creation", 0),
            model="claude-sonnet-4-5"  # TODO: Extract from transcript if available
        )

    # Build event
    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "hook_event_name": "PostToolUse",
        "session_id": session_id,
        "tool_name": tool_name,
        **token_data,  # Unpack tokens_input, tokens_output, etc.
        "cost_usd": cost_usd,
    }

    # Check if this was a subagent (Task tool)
    if tool_name == "Task":
        # Extract subagent info from tool_response if available
        if isinstance(tool_response, dict) and "output" in tool_response:
            # Response might contain subagent type info
            event["subagent_completed"] = True

    write_hook_event(event, "PostToolUse")
    sys.exit(0)

if __name__ == "__main__":
    main()
