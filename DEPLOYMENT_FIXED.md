# Quick Deployment Guide - Claude Monitor Stack Reset

This guide will help you deploy the fixed configuration to your Unraid server and get everything working.

## Changes Made

### ✅ Fixed Issues
1. **Database Lock**: Removed `PUID=99` and `PGID=100` overrides - Grafana now runs as proper user 472
2. **Pie Chart Plugin**: Removed deprecated plugin - **Grafana 11.0.0 has built-in Pie Charts** (better features!)

### 🎨 About Pie Charts
You'll still have **full pie chart support** through Grafana's native visualization:
- **Built-in since Grafana 7.0+**
- More features than the old plugin (legends, tooltips, animations)
- Actively maintained and compatible with Grafana 11
- To use: Add Panel → Select "Pie chart" from visualization types

## Deployment Steps

### Step 1: Copy Files to Unraid Server

From your Windows machine, copy the updated files to your Unraid server:

```powershell
# Using Windows Explorer or WinSCP:
# 1. Navigate to \\YOUR-UNRAID-IP\appdata\claude-monitoring\
# 2. Copy these files from unraid-server/appdata/claude-monitoring/:
#    - docker-compose.yml (overwrite existing)
#    - .env (overwrite existing)
#
# 3. Navigate to \\YOUR-UNRAID-IP\appdata\claude-monitoring\
# 4. Copy cleanup-and-reset.sh from unraid-server/
```

**Or via SSH** (if you prefer command line):

```bash
# SSH into Unraid, then:
cd /mnt/user/appdata/claude-monitoring

# Backup old config
cp docker-compose.yml docker-compose.yml.old

# You'll need to manually copy the new files
# Use nano to paste the new docker-compose.yml content
nano docker-compose.yml
# (Paste content from unraid-server/appdata/claude-monitoring/docker-compose.yml)

# Or use scp from Windows:
# scp c:\home\repos\claude-monitor\unraid-server\appdata\claude-monitoring\docker-compose.yml root@YOUR-UNRAID-IP:/mnt/user/appdata/claude-monitoring/
# scp c:\home\repos\claude-monitor\unraid-server\cleanup-and-reset.sh root@YOUR-UNRAID-IP:/mnt/user/appdata/claude-monitoring/
```

### Step 2: Run Cleanup Script

SSH into your Unraid server and run:

```bash
cd /mnt/user/appdata/claude-monitoring
chmod +x cleanup-and-reset.sh
./cleanup-and-reset.sh
```

The script will:
1. Stop all containers
2. **Delete old databases** (Grafana + InfluxDB)
3. Recreate directories with correct permissions
4. Start the stack with fixed configuration

**Expected output:**
```
=== Claude Monitor Stack - Complete Reset ===
WARNING: This will DELETE all existing Grafana dashboards and InfluxDB data!
Press Ctrl+C to cancel, or Enter to continue...
[Press Enter]

Step 1: Stopping containers...
  ✓ Containers stopped
Step 2: Removing old database files...
  ✓ Old databases removed
Step 3: Recreating directory structure...
  ✓ Directories created
Step 4: Setting correct permissions...
  ✓ Permissions set
Step 5: Verifying configuration files...
  ✓ Configuration files verified
Step 6: Starting stack...
  [container IDs]
Step 7: Checking container status...
  claude-grafana    running
  claude-influxdb   running  
  claude-telegraf   running

=== Reset Complete ===
Access your services:
  - Grafana: http://YOUR-IP:3006
  - InfluxDB: http://YOUR-IP:8086
```

### Step 3: Access Grafana

1. Open browser: `http://YOUR-UNRAID-IP:3006`
2. Login: `admin` / `admin`
3. (Optional) Change password when prompted

### Step 4: Configure InfluxDB Data Source

1. In Grafana: **Configuration** (⚙️) → **Data Sources** → **Add data source**
2. Select **InfluxDB**
3. Configure:
   - **Query Language**: `Flux`
   - **URL**: `http://influxdb:8086`
   - **Organization**: `claude-monitoring`
   - **Token**: `g3K5H7jM1n4P6r9T` (from .env file)
   - **Default Bucket**: `claude-tokens`
4. Click **Save & Test** (should show green ✓)

### Step 5: Test Pie Chart Visualization

1. Create new dashboard: **Dashboards** → **New** → **New Dashboard**
2. Click **Add visualization**
3. Select your InfluxDB data source
4. In the **Panel** dropdown on the right, select **Pie chart** ✨
5. Configure your query (example below)

**Example Query for Pie Chart** (Token usage by subagent type):
```flux
from(bucket: "claude-tokens")
  |> range(start: -24h)
  |> filter(fn: (r) => r._measurement == "claude_hook_events")
  |> filter(fn: (r) => r._field == "cost_usd")
  |> filter(fn: (r) => exists r.subagent_type)
  |> group(columns: ["subagent_type"])
  |> sum()
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker logs claude-grafana
docker logs claude-influxdb
docker logs claude-telegraf

# Common fix: restart
docker-compose restart
```

### Permission errors
```bash
# Fix Grafana permissions
chown -R 472:472 /mnt/user/claude-monitor/grafana

# Fix InfluxDB permissions
chown -R 999:999 /mnt/user/claude-monitor/influxdb
```

### Can't access Grafana UI
- Check firewall: Port 3006 should be open
- Verify container is running: `docker ps | grep grafana`
- Check Unraid doesn't have port conflict

### InfluxDB connection fails in Grafana
- Verify token matches `.env` file
- Check organization name: `claude-monitoring`
- Test InfluxDB is accessible: `curl http://localhost:8086/health`

## What's Different in Fixed Version

| Issue | Old Config | New Config |
|-------|------------|------------|
| Grafana User | `PUID=99, PGID=100` ❌ | `user: "472:472"` ✅ |
| Pie Chart Plugin | `GF_INSTALL_PLUGINS=grafana-piechart-panel` ❌ | Built-in visualization ✅ |
| Database Permissions | Owned by root/nobody | Owned by 472:472 ✅ |

## File Locations Reference

```
/mnt/user/appdata/claude-monitoring/  (Config - Cache Drive)
├── docker-compose.yml                 ← UPDATED
├── .env                               ← Contains tokens
├── telegraf/
│   └── telegraf.conf                  ← Unchanged
└── influxdb/                          ← Auto-created on startup

/mnt/user/claude-monitor/              (Data - Dedicated SSD)
├── logs/                              ← Your hook logs
├── influxdb/                          ← RECREATED (empty)
└── grafana/                           ← RECREATED (empty)
```

## Next Steps After Deployment

1. ✅ Verify all containers running
2. ✅ Access Grafana UI and configure data source
3. ✅ Test creating dashboard with pie chart
4. 📊 Start building your monitoring dashboards
5. 🔧 Configure Claude Code hooks to write logs (see main README.md)

---

**Need help?** Check the main [README.md](file:///c:/home/repos/claude-monitor/README.md) for full documentation.
