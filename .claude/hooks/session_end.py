#!/usr/bin/env python3
"""
SessionEnd Hook: Aggregate session-level totals.
Parses entire transcript to compute total tokens and cost.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from send_event import write_session_event

def parse_full_transcript(transcript_path: str) -> dict:
    """Parse entire transcript to sum all token usage."""
    if not transcript_path or not Path(transcript_path).exists():
        return {
            "total_tokens": 0,
            "total_cost_usd": 0.0,
            "api_call_count": 0,
        }

    total_input = 0
    total_output = 0
    total_cache_read = 0
    total_cache_creation = 0
    api_calls = 0

    try:
        with open(transcript_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    if entry.get("type") == "api_request" and "usage" in entry:
                        usage = entry["usage"]
                        total_input += usage.get("input_tokens", 0)
                        total_output += usage.get("output_tokens", 0)
                        total_cache_read += usage.get("cache_read_input_tokens", 0)
                        total_cache_creation += usage.get("cache_creation_input_tokens", 0)
                        api_calls += 1
                except json.JSONDecodeError:
                    continue
    except Exception:
        pass

    # Calculate total cost (reuse pricing from post_tool_use.py)
    total_cost = (
        (total_input / 1_000_000) * 3.00 +
        (total_output / 1_000_000) * 15.00 +
        (total_cache_read / 1_000_000) * 0.30 +
        (total_cache_creation / 1_000_000) * 3.75
    )

    return {
        "total_tokens": total_input + total_output + total_cache_read + total_cache_creation,
        "total_tokens_input": total_input,
        "total_tokens_output": total_output,
        "total_cost_usd": round(total_cost, 6),
        "api_call_count": api_calls,
    }

def main():
    input_data = json.load(sys.stdin)

    session_id = input_data.get("session_id")
    transcript_path = input_data.get("transcript_path")
    reason = input_data.get("reason", "completed")

    # Parse full transcript
    session_stats = parse_full_transcript(transcript_path)

    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "session_id": session_id,
        "reason": reason,
        **session_stats,
    }

    write_session_event(event)
    sys.exit(0)

if __name__ == "__main__":
    main()
