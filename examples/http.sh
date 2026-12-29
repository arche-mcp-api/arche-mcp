#!/usr/bin/env bash
# Calls the Arche MCP server over plain HTTP (JSON-RPC 2.0), no MCP client needed.
# Usage: ARCHE_API_KEY=... ./examples/http.sh
set -euo pipefail
: "${ARCHE_API_KEY:?Set ARCHE_API_KEY to your Arche API key}"

# Resolve a ticker to its SEC CIK.
curl -sS -X POST "https://api.arche.fi/mcp" \
  -H "X-Api-Key: $ARCHE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1,
       "method": "tools/call",
       "params": {"name": "find_company",
                  "arguments": {"view": "resolve_ticker", "ticker": "AAPL"}}}'
echo
