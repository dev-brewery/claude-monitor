# Volume Structure - Optimized for Unraid SSD Performance

## Overview

The stack uses two separate Unraid shares to optimize performance:

| Share | Location | Purpose | Size | I/O Pattern |
|-------|----------|---------|------|-------------|
| **appdata** | `/mnt/user/appdata/claude-monitoring/` | Config files | <10 MB | Rare writes, frequent reads |
| **claude-monitor** | `/mnt/user/claude-monitor/` | Time-series data | 10+ GB | Heavy continuous writes |

## Why This Matters

### Cache Drive (appdata)
- **Small config files**: telegraf.conf, docker-compose.yml, InfluxDB config
- **Lightweight**: Total config size < 10 MB
- **Ideal for cache**: Frequent reads during container startup, rare writes

### Dedicated SSD (claude-monitor)
- **Heavy write workload**: JSONL log files written every tool invocation
- **Growing data**: InfluxDB time-series database expands continuously
- **I/O intensive**: Telegraf constantly tailing log files, InfluxDB writing metrics
- **Performance critical**: Separate SSD prevents cache drive saturation

## Directory Structure

```
/mnt/user/appdata/claude-monitoring/     (Cache Drive)
├── docker-compose.yml                    # Stack definition
├── telegraf/
│   └── telegraf.conf                     # Telegraf config
└── influxdb/                             # InfluxDB config (init only)
    └── (InfluxDB writes config here on first startup)

/mnt/user/claude-monitor/                 (Dedicated SSD)
├── logs/                                 # Hook output logs (HEAVY WRITES)
│   ├── hooks/
│   │   ├── 2025-12-10.jsonl
│   │   ├── 2025-12-11.jsonl
│   │   └── ...
│   ├── sessions/
│   │   └── 2025-12-10.jsonl
│   └── mcp-tools/
│       └── 2025-12-10.jsonl
├── influxdb/                             # InfluxDB data (HEAVY WRITES)
│   ├── engine/
│   │   └── data/
│   └── wal/
└── grafana/                              # Grafana dashboards (MODERATE WRITES)
    └── grafana.db
```

## Container Volume Mounts

### InfluxDB
```yaml
volumes:
  # DATA: Time-series database (heavy writes)
  - /mnt/user/claude-monitor/influxdb:/var/lib/influxdb2
  # CONFIG: Small init config (light writes)
  - /mnt/user/appdata/claude-monitoring/influxdb:/etc/influxdb2
```

### Telegraf
```yaml
volumes:
  # CONFIG: telegraf.conf (read-only)
  - /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf:/etc/telegraf/telegraf.conf:ro
  # DATA: Log files being tailed (heavy reads)
  - /mnt/user/claude-monitor/logs:/var/log/claude:ro
```

### Grafana
```yaml
volumes:
  # DATA: Dashboard database (moderate writes)
  - /mnt/user/claude-monitor/grafana:/var/lib/grafana
```

## Setup Instructions

### 1. Create Dedicated SSD Share (Unraid Web UI)

1. Navigate to: **Settings → Shares → Add Share**
2. Share name: `claude-monitor`
3. Primary storage: **Select your dedicated SSD** (e.g., `disk1`, `nvme1`, etc.)
4. Secondary storage: None (keep data on SSD only)
5. Cache: No
6. Click **Add Share**

### 2. Verify Share Configuration

```bash
# On Unraid terminal, check share exists
ls -la /mnt/user/claude-monitor/

# Should show empty directory owned by root
```

### 3. Deploy Stack

Follow normal deployment in README.md. Volumes will be created automatically:
- First startup creates directories in both shares
- InfluxDB initializes database in `/mnt/user/claude-monitor/influxdb/`
- Telegraf starts watching `/mnt/user/claude-monitor/logs/`

## Performance Expectations

### Without Dedicated SSD (All on Cache)
- Cache drive can saturate with continuous InfluxDB writes
- Log files compete with other appdata I/O
- Potential container slowdowns during heavy sessions

### With Dedicated SSD (Optimized)
- Log writes isolated to dedicated SSD
- InfluxDB WAL (Write-Ahead Log) has dedicated I/O
- Cache drive remains responsive for other containers
- **~5-10x better write performance** for time-series data

## Disk Usage Estimates

### Initial Setup
- **appdata**: ~5 MB (configs only)
- **claude-monitor**: ~100 MB (empty InfluxDB + Grafana init)

### After 1 Week of Heavy Use
- **appdata**: ~5 MB (unchanged)
- **claude-monitor**: ~2-5 GB
  - Logs: ~500 MB (daily rotation, depends on usage)
  - InfluxDB: ~1-4 GB (time-series data with 52-week retention)
  - Grafana: ~50 MB (dashboards)

### After 1 Year
- **appdata**: ~5 MB (unchanged)
- **claude-monitor**: ~50-100 GB
  - Logs: ~10-20 GB (yearly accumulation if not rotated)
  - InfluxDB: ~30-70 GB (full 52-week retention)
  - Grafana: ~200 MB (dashboard history)

**Recommendation**: Use at least **100 GB** dedicated SSD space for 1 year retention.

## Maintenance

### Log Rotation (Optional)

To prevent log files from growing indefinitely:

```bash
# Add to Unraid User Scripts plugin (run monthly)
#!/bin/bash
# Delete JSONL logs older than 90 days
find /mnt/user/claude-monitor/logs/ -name "*.jsonl" -mtime +90 -delete
```

### InfluxDB Compaction

InfluxDB automatically compacts old data. No manual maintenance needed with 52-week retention policy.

### Backup Strategy

**Config (appdata)**: Include in normal Unraid appdata backups
**Data (claude-monitor)**:
- Option 1: Exclude from backups (regeneratable data)
- Option 2: Backup InfluxDB only (most valuable for historical analysis)
  ```bash
  # Backup InfluxDB bucket
  docker exec claude-influxdb influx backup /backup/
  ```

## Troubleshooting

### "Permission denied" on /mnt/user/claude-monitor/
```bash
# Fix ownership
chown -R 99:100 /mnt/user/claude-monitor/
chmod -R 755 /mnt/user/claude-monitor/
```

### InfluxDB fails to start
```bash
# Check disk space on dedicated SSD
df -h /mnt/user/claude-monitor/

# Check InfluxDB logs
docker logs claude-influxdb --tail 50
```

### Telegraf can't read logs
```bash
# Verify mount inside container
docker exec claude-telegraf ls -la /var/log/claude/hooks/

# Should show .jsonl files
```

## Advanced: Change Dedicated SSD Later

If you need to move to a different SSD:

1. Stop stack: `docker-compose down`
2. Move data: `mv /mnt/user/claude-monitor/ /mnt/diskX/claude-monitor/`
3. Update share settings to point to new disk
4. Start stack: `docker-compose up -d`

InfluxDB and Grafana will resume with existing data.

## Summary

✅ **Config on cache** = Fast container startup, minimal disk usage
✅ **Data on SSD** = Optimal write performance, isolated I/O
✅ **Easy migration** = Data and config completely separated
✅ **Cost effective** = Only heavy-write data uses premium SSD space
