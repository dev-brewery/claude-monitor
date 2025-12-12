# Troubleshooting Guide

## Error: "no such host" when connecting Grafana to InfluxDB

**Error message**: `Post "http://influxdb:8086/api/v2/query?org=claude-monitoring": dial tcp: lookup influxdb on 127.0.0.11:53: no such host`

**Cause**: Grafana container can't find InfluxDB on the Docker network. This happens when containers aren't on the same network.

### Solution: Check Docker Network

SSH into your Unraid server and run these commands:

```bash
# 1. Check if containers are running
docker ps | grep claude

# Expected output - all 3 containers should be running:
# claude-grafana
# claude-influxdb
# claude-telegraf

# 2. Check which networks each container is on
docker inspect claude-grafana --format='{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}'
docker inspect claude-influxdb --format='{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}'

# Expected output for BOTH: "claude-monitoring" or "claude-monitoring_claude-monitoring"

# 3. If they're NOT on the same network, recreation is needed
cd /mnt/user/appdata/claude-monitoring
docker-compose down
docker-compose up -d

# 4. Verify network again
docker network ls | grep claude
docker network inspect claude-monitoring_claude-monitoring
```

### Alternative: Use Container IP Address

If the network issue persists, you can bypass DNS by using the container's IP:

```bash
# Get InfluxDB container IP
docker inspect claude-influxdb --format='{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'

# Example output: 172.18.0.2
```

Then in Grafana, instead of `http://influxdb:8086`, use:
- **URL**: `http://172.18.0.2:8086`

### Common Causes

1. **Docker Compose version issues**: Network name might be prefixed
   - Check: `docker network ls`
   - If you see `claude-monitoring_claude-monitoring` instead of `claude-monitoring`, that's normal for newer Docker Compose

2. **Containers started separately**: If you started containers outside of docker-compose
   - Fix: `docker-compose down && docker-compose up -d`

3. **Missing .env file**: Docker Compose didn't load environment variables
   - Verify: `cat /mnt/user/appdata/claude-monitoring/.env`
   - Should contain: `INFLUXDB_PASSWORD` and `INFLUXDB_TOKEN`

## No Basic Auth Needed

InfluxDB v2+ uses **token-based authentication**, NOT basic auth:
- ❌ Don't use username/password in Grafana
- ✅ Use the **Token** field: `g3K5H7jM1n4P6r9T`
- The password in `.env` is only for InfluxDB's web UI login

## Quick Fix Commands

```bash
# Complete reset if nothing works
cd /mnt/user/appdata/claude-monitoring
docker-compose down
docker network prune -f
docker-compose up -d
```
