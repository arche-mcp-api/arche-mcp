#!/usr/bin/env bash
# Adds Arche to Claude Code. Export your key first: export ARCHE_API_KEY=...
claude mcp add --transport http \
  arche https://api.arche.fi/mcp \
  --header "X-Api-Key: $ARCHE_API_KEY"
