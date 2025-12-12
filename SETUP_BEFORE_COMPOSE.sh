#!/bin/bash
# Run this ONCE on the Unraid server BEFORE running docker-compose up.
#
# This script prepares the environment for the claude-monitor stack.
# It assumes you have ALREADY manually created the following two directories:
# - /mnt/user/appdata/claude-monitoring
# - /mnt/user/claude-monitor
#
# And that this script and docker-compose.yml are located in /mnt/user/claude-monitor.
#
# The script will then:
# 1. Create all necessary sub-directories.
# 2. Set appropriate permissions.
# 3. Generate a secure password and token for InfluxDB.
# 4. Create a .env file in /mnt/user/claude-monitor for docker-compose to use.
# 5. Create the telegraf.conf file from scratch and insert the generated token.

echo "=== Claude Monitor Pre-Deployment Setup ==="
echo ""

# Create all sub-directories within the main volumes
echo "Creating sub-directory structure..."
mkdir -p /mnt/user/appdata/claude-monitoring/telegraf
mkdir -p /mnt/user/appdata/claude-monitoring/influxdb
mkdir -p /mnt/user/claude-monitor/logs/hooks
mkdir -p /mnt/user/claude-monitor/logs/sessions
mkdir -p /mnt/user/claude-monitor/logs/mcp-tools
mkdir -p /mnt/user/claude-monitor/influxdb
mkdir -p /mnt/user/claude-monitor/grafana
echo "✓ Sub-directories created"
echo ""

# Set permissions for the main volumes and their contents
echo "Setting permissions..."
chown -R nobody:users /mnt/user/appdata/claude-monitoring
chown -R nobody:users /mnt/user/claude-monitor
chmod -R 755 /mnt/user/appdata/claude-monitoring
chmod -R 755 /mnt/user/claude-monitor
echo "✓ Permissions set"
echo ""

# Generate credentials
echo "Generating InfluxDB credentials..."
INFLUXDB_PASSWORD=$(openssl rand -base64 32 | tr -d /+=)
INFLUXDB_TOKEN=$(openssl rand -base64 32)
echo "✓ Credentials generated"
echo ""

# Create .env file in the same directory the script is in
echo "Creating .env file..."
echo "INFLUXDB_PASSWORD=${INFLUXDB_PASSWORD}" > /mnt/user/claude-monitor/.env
echo "INFLUXDB_TOKEN=${INFLUXDB_TOKEN}" >> /mnt/user/claude-monitor/.env
echo "✓ .env file created"
echo ""

# Create telegraf.conf from scratch and insert the token
echo "Creating and configuring telegraf.conf..."
TELEGRAF_DEST_PATH="/mnt/user/appdata/claude-monitoring/telegraf/telegraf.conf"

# Use a heredoc to write the telegraf configuration
cat > "${TELEGRAF_DEST_PATH}" <<'EOF'
# Telegraf Configuration for Claude Code Token Monitoring
[agent]
  interval = "10s"
  round_interval = true
  metric_batch_size = 1000
  metric_buffer_limit = 10000
  flush_interval = "10s"
  collection_jitter = "0s"
  flush_jitter = "0s"
  precision = ""
  hostname = ""
  omit_hostname = false

###############################################################################
#                            OUTPUT PLUGINS                                   #
###############################################################################
[[outputs.influxdb_v2]]
  urls = ["http://influxdb:8086"]
  token = "GENERATE_STRONG_TOKEN_HERE"
  organization = "claude-monitoring"
  bucket = "claude-tokens"

###############################################################################
#                            INPUT PLUGINS                                    #
###############################################################################
[[inputs.tail]]
  files = ["/var/log/claude/hooks/*.jsonl"]
  from_beginning = false
  watch_method = "inotify"
  data_format = "json_v2"
  [[inputs.tail.json_v2]]
    measurement_name = "claude_hook_events"
    timestamp_path = "timestamp"
    timestamp_format = "2006-01-02T15:04:05.999999999Z07:00"
    [[inputs.tail.json_v2.tag]]
      path = "hook_event_name"
      rename = "hook_event"
    [[inputs.tail.json_v2.tag]]
      path = "session_id"
    [[inputs.tail.json_v2.tag]]
      path = "tool_name"
    [[inputs.tail.json_v2.tag]]
      path = "subagent_type"
      optional = true
    [[inputs.tail.json_v2.tag]]
      path = "subagent_model"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "tokens_input"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "tokens_output"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "tokens_cache_read"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "tokens_cache_creation"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "cost_usd"
      type = "float"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "duration_ms"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "blocked"
      type = "bool"
      optional = true
[[inputs.tail]]
  files = ["/var/log/claude/sessions/*.jsonl"]
  from_beginning = false
  watch_method = "inotify"
  data_format = "json_v2"
  [[inputs.tail.json_v2]]
    measurement_name = "claude_sessions"
    timestamp_path = "timestamp"
    timestamp_format = "2006-01-02T15:04:05.999999999Z07:00"
    [[inputs.tail.json_v2.tag]]
      path = "session_id"
    [[inputs.tail.json_v2.tag]]
      path = "reason"
      rename = "session_end_reason"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "total_tokens"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "total_tokens_input"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "total_tokens_output"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "total_cost_usd"
      type = "float"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "api_call_count"
      type = "int"
      optional = true
    [[inputs.tail.json_v2.field]]
      path = "duration_total_ms"
      type = "int"
      optional = true
[[inputs.tail]]
  files = ["/var/log/claude/mcp-tools/*.jsonl"]
  from_beginning = false
  watch_method = "inotify"
  data_format = "json_v2"
  [[inputs.tail.json_v2]]
    measurement_name = "claude_mcp_tools"
    timestamp_path = "timestamp"
    timestamp_format = "2006-01-02T15:04:05.999999999Z07:00"
    [[inputs.tail.json_v2.tag]]
      path = "mcp_server_name"
    [[inputs.tail.json_v2.tag]]
      path = "tool_name"
    [[inputs.tail.json_v2.tag]]
      path = "session_id"
    [[inputs.tail.json_v2.field]]
      path = "invocation_count"
      type = "int"
      optional = true
EOF

# Now, replace the placeholder token in the newly created file
sed -i "s/GENERATE_STRONG_TOKEN_HERE/${INFLUXDB_TOKEN}/" "${TELEGRAF_DEST_PATH}"
echo "✓ telegraf.conf created and updated"
echo ""

echo "=== Setup Complete ==="
echo "You can now run 'docker-compose up -d' from /mnt/user/claude-monitor"