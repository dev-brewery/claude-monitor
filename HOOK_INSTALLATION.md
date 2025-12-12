# Installing Claude Code Hooks for Monitoring

The `.claude` folder in this repository contains **portable hooks** that you can copy into any Claude Code project to track token usage and costs.

## Quick Setup

### Step 1: Copy Hooks to Your Project

```powershell
# From Windows PowerShell:
# Navigate to the project you want to monitor
cd C:\path\to\your\project

# Copy the .claude folder from claude-monitor
Copy-Item -Recurse C:\home\repos\claude-monitor\.claude .
```

### Step 2: Configure Unraid Server Path

Edit `.claude\hooks\send_event.py` in your project and update line 21:

```python
# Change this line to point to YOUR Unraid server
LOG_BASE = Path(r"\\YOUR-UNRAID-IP\claude-monitor\logs")

# Example:
LOG_BASE = Path(r"\\192.168.1.115\claude-monitor\logs")
```

### Step 3: Start Using Claude Code

That's it! Now when you use Claude Code in that project, the hooks will automatically:
- Log every tool call (file edits, searches, etc.)
- Track token usage and costs
- Record subagent activity
- Send data to your Grafana dashboard

## What Gets Tracked

### Agent Names & Types
The hooks automatically capture:
- **Tool name**: `write_to_file`, `replace_file_content`, `view_file`, etc.
- **Subagent type**: When using task delegation (if available in transcript)
- **Session ID**: Unique identifier per Claude Code session
- **Model**: Which Claude model is being used

### Token Data
For each API call:
- Input tokens
- Output tokens
- Cache read tokens (prompt caching)
- Cache creation tokens
- **Calculated cost in USD**

### Performance Metrics
- Duration of each tool invocation
- Whether code reviewer blocked the change
- Session-level aggregates

## Grafana Queries to See Agent Names

Once data is flowing, use these queries:

### Token Usage by Tool Name
```flux
from(bucket: "claude-tokens")
  |> range(start: -24h)
  |> filter(fn: (r) => r._measurement == "claude_hook_events")
  |> filter(fn: (r) => r._field == "cost_usd")
  |> group(columns: ["tool_name"])
  |> sum()
  |> sort(columns: ["_value"], desc: true)
```

**Visualization**: Table or Pie Chart
**Shows**: Which tools (agents/actions) cost the most

### Activity Timeline
```flux
from(bucket: "claude-tokens")
  |> range(start: -1h)
  |> filter(fn: (r) => r._measurement == "claude_hook_events")
  |> filter(fn: (r) => r._field == "tokens_output")
```

**Visualization**: Time Series Graph
**Shows**: When Claude Code is active and how much it's writing

### Session Costs
```flux
from(bucket: "claude-tokens")
  |> range(start: -7d)
  |> filter(fn: (r) => r._measurement == "claude_hook_events")
  |> filter(fn: (r) => r._field == "cost_usd")
  |> group(columns: ["session_id"])
  |> sum()
  |> sort(columns: ["_value"], desc: true)
  |> limit(n: 10)
```

**Visualization**: Table
**Shows**: Top 10 most expensive coding sessions

## Files in `.claude` Folder

| File | Purpose |
|------|---------|
| `settings.json` | Registers hooks with Claude Code |
| `hooks/send_event.py` | Core logging utility |
| `hooks/post_tool_use.py` | Captures token usage (CRITICAL) |
| `hooks/pre_tool_use.py` | Logs tool invocations |
| `hooks/subagent_stop.py` | Tracks subagent completion |
| `hooks/session_end.py` | Session-level summaries |

## Agent Name Visibility

**Current Support**:
- ✅ Tool names (shows what action: file edit, search, etc.)
- ✅ Session IDs (groups related activity)
- ✅ Model names (which Claude model)
- ⚠️ Subagent labels (limited - depends on Claude Code transcript format)

**Why Limited Subagent Names?**
Claude Code's transcript format doesn't always expose friendly "agent names" in a structured way. The hooks extract what's available:
- When task delegation is used, some metadata may appear
- Tool names give you functional insight (e.g., "write_to_file" vs "view_file")
- Session grouping shows related work

**Enhancement Opportunity**: 
You could modify `post_tool_use.py` to parse specific patterns from tool responses if Claude Code embeds agent identifiers in its output.

## Testing the Hooks

Run the test data generator:
```powershell
cd C:\home\repos\claude-monitor
python test-data-generator.py
```

This creates sample data so you can test Grafana dashboards before real usage.

## Multiple Projects

You can monitor multiple projects simultaneously:
1. Copy `.claude` folder to each project
2. All projects write to the same Unraid server
3. Use `session_id` tag in Grafana to filter by project/session
4. Optionally add a custom tag for project name (requires modifying hooks)

## Troubleshooting

**No data appearing in Grafana?**
1. Check logs are being written: `dir \\192.168.1.115\claude-monitor\logs\hooks`
2. Verify Telegraf is running: `docker ps | grep telegraf`
3. Check Telegraf logs: `docker logs claude-telegraf`
4. Ensure time range in Grafana matches recent activity

**Permission errors writing logs?**
- Ensure Windows can access `\\YOUR-UNRAID-IP\claude-monitor\logs`
- Test: `echo test > \\192.168.1.115\claude-monitor\logs\test.txt`
- Fix Unraid permissions: `chmod 777 /mnt/user/claude-monitor/logs`
