# Unraid Deployment Instructions - STEP BY STEP

## CRITICAL: Two Separate Shares

1. **appdata share** (already exists on cache): `/mnt/user/appdata/claude-monitoring/`
   - Contains: docker-compose.yml, telegraf.conf ONLY

2. **claude-monitor share** (NEW, on dedicated SSD): `/mnt/user/claude-monitor/`
   - Contains: ALL data (logs, InfluxDB, Grafana)

## Step 1: Create Dedicated Data Share

1. Unraid Web UI → **Settings → Shares → Add Share**
2. Share name: `claude-monitor`
3. Primary storage: **Your dedicated SSD disk**
4. Cache: No
5. Click **Add Share**

## Step 2: Create Directory Structure on Unraid

```bash
# SSH into Unraid server, then run:

# Config location (cache drive)
mkdir -p /mnt/user/appdata/claude-monitoring/telegraf
mkdir -p /mnt/user/appdata/claude-monitoring/influxdb

# Data location (dedicated SSD)
mkdir -p /mnt/user/claude-monitor/logs/hooks
mkdir -p /mnt/user/claude-monitor/logs/sessions
mkdir -p /mnt/user/claude-monitor/logs/mcp-tools
mkdir -p /mnt/user/claude-monitor/influxdb
mkdir -p /mnt/user/claude-monitor/grafana

# Set permissions
chown -R nobody:users /mnt/user/appdata/claude-monitoring
chown -R nobody:users /mnt/user/claude-monitor
chmod -R 755 /mnt/user/appdata/claude-monitoring
chmod -R 755 /mnt/user/claude-monitor
```

## Step 3: Copy Configuration Files

```bash
# Still in SSH on Unraid:

# Copy telegraf.conf (from this repo's unraid/telegraf/telegraf.conf)
# You can use nano to create it:
nano /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf
# Paste the contents from unraid/telegraf/telegraf.conf, save and exit

# Copy docker-compose.yml
nano /mnt/user/appdata/claude-monitoring/docker-compose.yml
# Paste the contents from unraid/docker-compose.yml, save and exit
```

## Step 4: Generate Token and Update Configs

```bash
# Generate strong token
openssl rand -base64 32
# Copy this token!
```

Edit BOTH files to replace `GENERATE_STRONG_TOKEN_HERE`:

```bash
# Edit docker-compose.yml
nano /mnt/user/appdata/claude-monitoring/docker-compose.yml
# Find line: - DOCKER_INFLUXDB_INIT_ADMIN_TOKEN=GENERATE_STRONG_TOKEN_HERE
# Replace with your token

# Edit telegraf.conf
nano /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf
# Find line: token = "GENERATE_STRONG_TOKEN_HERE"
# Replace with the SAME token
```

## Step 5: Verify File Structure

```bash
# Check config files exist
ls -lah /mnt/user/appdata/claude-monitoring/
# Should show:
# - docker-compose.yml
# - telegraf/
#   - telegraf.conf

ls -lah /mnt/user/appdata/claude-monitoring/telegraf/
# Should show:
# - telegraf.conf (NOT a directory!)

# Check data directories exist
ls -lah /mnt/user/claude-monitor/
# Should show:
# - logs/
# - influxdb/
# - grafana/
```

## Step 6: Deploy Stack

### Option A: Docker Compose Manager Plugin

1. Unraid Web UI → **Docker** tab
2. Install **Docker Compose Manager** if not installed
3. Click **Add New Stack**
4. Stack name: `claude-monitoring`
5. Compose file path: `/mnt/user/appdata/claude-monitoring/docker-compose.yml`
6. Click **Compose Up**

### Option B: Command Line

```bash
cd /mnt/user/appdata/claude-monitoring
docker-compose up -d
```

## Step 7: Verify Deployment

```bash
# Check all containers running
docker ps | grep claude

# Should see 3 containers:
# - claude-influxdb
# - claude-telegraf
# - claude-grafana

# Check for errors
docker logs claude-influxdb
docker logs claude-telegraf
docker logs claude-grafana
```

## Step 8: Access Services

- Grafana: `http://YOUR-UNRAID-IP:3006` (admin/admin)
- InfluxDB: `http://YOUR-UNRAID-IP:8086` (admin/changeme123!)

## Troubleshooting

### Error: "not a directory" for telegraf.conf

**Cause**: telegraf.conf didn't exist, Docker created it as directory

**Fix**:
```bash
# Stop stack
cd /mnt/user/appdata/claude-monitoring
docker-compose down

# Remove wrong directory
rm -rf /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf

# Create correct file
nano /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf
# Paste contents, save

# Restart
docker-compose up -d
```

### Permission Errors

```bash
# Fix all permissions
chown -R nobody:users /mnt/user/appdata/claude-monitoring
chown -R nobody:users /mnt/user/claude-monitor
chmod -R 755 /mnt/user/appdata/claude-monitoring
chmod -R 755 /mnt/user/claude-monitor
```

### Container Won't Start

```bash
# Check logs
docker logs claude-CONTAINER-NAME

# Common issues:
# 1. Token mismatch between docker-compose.yml and telegraf.conf
# 2. telegraf.conf is a directory instead of file
# 3. Permissions on /mnt/user/claude-monitor/
```

## What Goes Where - FINAL REFERENCE

```
/mnt/user/appdata/claude-monitoring/     ← Config on CACHE DRIVE
├── docker-compose.yml                    ← Stack definition
├── telegraf/
│   └── telegraf.conf                     ← Telegraf config FILE
└── influxdb/                             ← InfluxDB creates config here on init

/mnt/user/claude-monitor/                 ← Data on DEDICATED SSD
├── logs/                                 ← Your hook logs go here
│   ├── hooks/                            ← PreToolUse, PostToolUse logs
│   ├── sessions/                         ← SessionEnd logs
│   └── mcp-tools/                        ← MCP tool usage logs
├── influxdb/                             ← InfluxDB time-series database
└── grafana/                              ← Grafana dashboards
```

## After Deployment: Configure Hooks

On your dev machine, edit `.claude/hooks/send_event.py`:

```python
# Windows
LOG_BASE = Path(r"\\YOUR-UNRAID-IP\claude-monitor\logs")

# Linux/Mac
LOG_BASE = Path("/mnt/unraid/claude-monitor/logs")
```

Test by running a Claude Code command - logs should appear in `/mnt/user/claude-monitor/logs/hooks/`
