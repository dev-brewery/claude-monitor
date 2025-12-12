#!/bin/bash
# Emergency Fix Script for Broken Deployment
# Run this on your Unraid server via SSH

echo "=== Claude Monitor Stack Emergency Fix ==="
echo ""

# Step 1: Stop broken stack
echo "Step 1: Stopping containers..."
cd /mnt/user/appdata/claude-monitoring
docker-compose down 2>/dev/null || true

# Step 2: Clean up broken directories
echo "Step 2: Cleaning up incorrect directories..."

# Remove telegraf.conf if it's a directory (Docker created it wrong)
if [ -d "/mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf" ]; then
    echo "  - Removing telegraf.conf directory (should be a file)"
    rm -rf /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf
fi

# Remove any accidentally created /mnt/user/appdata/claude-monitor (typo)
if [ -d "/mnt/user/appdata/claude-monitor" ]; then
    echo "  - Removing /mnt/user/appdata/claude-monitor (wrong location)"
    rm -rf /mnt/user/appdata/claude-monitor
fi

# Step 3: Create correct directory structure
echo "Step 3: Creating correct directory structure..."

# Config directories (cache drive)
mkdir -p /mnt/user/appdata/claude-monitoring/telegraf
mkdir -p /mnt/user/appdata/claude-monitoring/influxdb

# Data directories (dedicated SSD)
mkdir -p /mnt/user/claude-monitor/logs/hooks
mkdir -p /mnt/user/claude-monitor/logs/sessions
mkdir -p /mnt/user/claude-monitor/logs/mcp-tools
mkdir -p /mnt/user/claude-monitor/influxdb
mkdir -p /mnt/user/claude-monitor/grafana

echo "  ✓ Directories created"

# Step 4: Set correct permissions
echo "Step 4: Setting permissions..."
chown -R nobody:users /mnt/user/appdata/claude-monitoring
chown -R nobody:users /mnt/user/claude-monitor
chmod -R 755 /mnt/user/appdata/claude-monitoring
chmod -R 755 /mnt/user/claude-monitor
echo "  ✓ Permissions set"

# Step 5: Verify telegraf.conf exists as FILE
echo "Step 5: Checking telegraf.conf..."
if [ -f "/mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf" ]; then
    echo "  ✓ telegraf.conf exists as file"
else
    echo "  ✗ ERROR: telegraf.conf missing or is not a file!"
    echo ""
    echo "You need to create it:"
    echo "  nano /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf"
    echo "  (Copy contents from unraid/telegraf/telegraf.conf in the repo)"
    exit 1
fi

# Step 6: Verify docker-compose.yml exists
echo "Step 6: Checking docker-compose.yml..."
if [ -f "/mnt/user/appdata/claude-monitoring/docker-compose.yml" ]; then
    echo "  ✓ docker-compose.yml exists"
else
    echo "  ✗ ERROR: docker-compose.yml missing!"
    echo ""
    echo "You need to create it:"
    echo "  nano /mnt/user/appdata/claude-monitoring/docker-compose.yml"
    echo "  (Copy contents from unraid/docker-compose.yml in the repo)"
    exit 1
fi

# Step 7: Verify tokens are set
echo "Step 7: Checking if tokens are configured..."
if grep -q "GENERATE_STRONG_TOKEN_HERE" /mnt/user/appdata/claude-monitoring/docker-compose.yml; then
    echo "  ✗ WARNING: docker-compose.yml still has placeholder token!"
    echo "  Generate token: openssl rand -base64 32"
    echo "  Then edit: nano /mnt/user/appdata/claude-monitoring/docker-compose.yml"
    exit 1
fi

if grep -q "GENERATE_STRONG_TOKEN_HERE" /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf; then
    echo "  ✗ WARNING: telegraf.conf still has placeholder token!"
    echo "  Edit: nano /mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf"
    exit 1
fi

echo "  ✓ Tokens configured"

# Step 8: Show final structure
echo ""
echo "=== Final Directory Structure ==="
echo ""
echo "CONFIG (cache drive):"
ls -lah /mnt/user/appdata/claude-monitoring/ 2>/dev/null
echo ""
ls -lah /mnt/user/appdata/claude-monitoring/telegraf/ 2>/dev/null
echo ""
echo "DATA (dedicated SSD):"
ls -lah /mnt/user/claude-monitor/ 2>/dev/null
echo ""

# Step 9: Ready to deploy
echo "=== Ready to Deploy ==="
echo ""
echo "Run one of these commands:"
echo ""
echo "Option 1 (Command line):"
echo "  cd /mnt/user/appdata/claude-monitoring"
echo "  docker-compose up -d"
echo ""
echo "Option 2 (Docker Compose Manager plugin):"
echo "  1. Open Unraid Web UI → Docker tab"
echo "  2. Docker Compose Manager → Add New Stack"
echo "  3. Stack name: claude-monitoring"
echo "  4. Compose file: /mnt/user/appdata/claude-monitoring/docker-compose.yml"
echo "  5. Click 'Compose Up'"
echo ""
