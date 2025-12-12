# Claude Code Monitoring Stack

Complete Grafana + InfluxDB + Telegraf stack for monitoring Claude Code token usage, costs, and agent activity across all your projects.

## What This Is

A **portable monitoring solution** that tracks:
- 💰 Token costs per tool/agent
- 📊 Activity timelines
- 🔍 Session-level analysis
- 📈 Usage trends over time

## Quick Start

### 1. Deploy Stack to Unraid (One-Time Setup)

```bash
# On your Unraid server:
cd /mnt/user/appdata/claude-monitoring

# Copy files from unraid-server/appdata/claude-monitoring/
# - docker-compose.yml
# - .env
# - telegraf/telegraf.conf (if not already there)
# - cleanup-and-reset.sh

# Run cleanup (removes old databases)
chmod +x cleanup-and-reset.sh
./cleanup-and-reset.sh
```

**Access Grafana**: `http://YOUR-UNRAID-IP:3006` (admin/admin)

### 2. Install Hooks in Your Projects

Copy the `.claude` folder to any project you want to monitor:

```powershell
# Windows PowerShell
cd C:\path\to\your\project
Copy-Item -Recurse C:\home\repos\claude-monitor\.claude .
```

Edit `.claude\hooks\send_event.py` and set your Unraid IP:
```python
LOG_BASE = Path(r"\\YOUR-UNRAID-IP\claude-monitor\logs")
```

**Done!** Claude Code will now log activity to your Grafana dashboard.

## Documentation

- **[DEPLOYMENT_FIXED.md](DEPLOYMENT_FIXED.md)** - Detailed Unraid deployment
- **[HOOK_INSTALLATION.md](HOOK_INSTALLATION.md)** - Installing hooks in projects
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and fixes

## Architecture

```
Your Projects with .claude hooks
    ↓ (writes JSONL logs)
Unraid Server: /mnt/user/claude-monitor/logs/
    ↓ (Telegraf tail plugin)
InfluxDB: claude-tokens bucket
    ↓ (Grafana queries)
Dashboards with pie charts & timelines
```

## What You Get

### Real Data Captured
- Tool names (file edits, searches, etc.)
- Token counts (input, output, cache)
- Costs in USD (automatically calculated)
- Session IDs (group related work)
- Timestamps (activity timelines)

### Grafana Visualizations
- 🥧 **Pie charts** - Token costs by tool
- 📈 **Time series** - Activity over time  
- 📊 **Tables** - Top expensive sessions
- 🎯 **Custom queries** - Build your own analysis

## Example Grafana Query

```flux
from(bucket: "claude-tokens")
  |> range(start: -24h)
  |> filter(fn: (r) => r._measurement == "claude_hook_events")
  |> filter(fn: (r) => r._field == "cost_usd")
  |> group(columns: ["tool_name"])
  |> sum()
```

Set visualization to **Pie Chart** to see token costs by tool type.

## Stack Components

| Service | Port | Purpose |
|---------|------|---------|
| Grafana | 3006 | Dashboards & visualization |
| InfluxDB | 8086 | Time-series database |
| Telegraf | - | Log file ingestion |

## Files in This Repo

```
claude-monitor/
├── .claude/                    # Portable hooks (copy to projects)
│   ├── hooks/
│   │   ├── send_event.py       # Core logging
│   │   ├── post_tool_use.py    # Token tracking
│   │   └── ...
│   └── settings.json           # Hook registration
├── unraid-server/              # Server-side files
│   ├── appdata/claude-monitoring/
│   │   ├── docker-compose.yml  # Stack definition
│   │   ├── .env                # Credentials
│   │   └── telegraf/
│   │       └── telegraf.conf   # Log parsing config
│   └── cleanup-and-reset.sh    # Database reset script
├── DEPLOYMENT_FIXED.md         # Server setup guide
├── HOOK_INSTALLATION.md        # Hook setup guide
└── README.md                   # This file
```

## Testing

Generate sample data:
```powershell
cd C:\home\repos\claude-monitor
python test-data-generator.py
```

Then query in Grafana to verify pipeline works.

## Requirements

- Unraid server with Docker
- Windows dev machine with network access to Unraid
- Python 3.x (for hooks)

## License

MIT - Use freely, copy to all your projects!

---

**Built to monitor Claude Code token usage and keep costs under control.**
