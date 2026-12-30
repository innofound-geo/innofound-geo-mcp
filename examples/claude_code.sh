#!/usr/bin/env bash
set -euo pipefail

: "${INNOFOUND_AGENT_KEY:?Export INNOFOUND_AGENT_KEY=ig_agent_... before running this script}"

claude mcp add --transport http innofound-geo https://www.innofound.com/api/mcp \
  --header "X-Agent-Key: ${INNOFOUND_AGENT_KEY}"

echo "Added innofound-geo remote MCP server. Run 'claude mcp list' to verify."
