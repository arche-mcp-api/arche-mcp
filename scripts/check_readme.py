#!/usr/bin/env python3
"""Checks the README and configs against the live Arche MCP manifest.

Fails when the tool counts, tool names or MCP rate limits stated in README.md
no longer match https://api.arche.fi/mcp/manifest, or when a config file is
not valid JSON or points at another server. Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_URL = "https://api.arche.fi/mcp/manifest"
SERVER_URL = "https://api.arche.fi/mcp"
PLAN_NAMES = {
    "free": "Free",
    "developer": "Developer",
    "growth": "Growth",
    "scale": "Scale",
    "enterprise": "Enterprise",
}


def fetch_manifest() -> dict:
    request = urllib.request.Request(MANIFEST_URL, headers={"User-Agent": "arche-mcp-readme-check"})
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    return body.get("data", body)


def check_counts(readme: str, tools: list[dict], errors: list[str]) -> None:
    match = re.search(r"(\d+) tools, (\d+) of them on the Free plan", readme)
    if not match:
        errors.append("README no longer states the tool count as 'N tools, M of them on the Free plan'.")
        return
    total = len(tools)
    free = sum(1 for tool in tools if tool.get("minimum_tier") == "free")
    stated_total, stated_free = int(match.group(1)), int(match.group(2))
    if (stated_total, stated_free) != (total, free):
        errors.append(
            f"README says {stated_total} tools, {stated_free} on Free; the manifest has {total}, {free} on Free."
        )


def check_tool_names(readme: str, tools: list[dict], errors: list[str]) -> None:
    names = {tool["name"] for tool in tools}
    listed = set(re.findall(r"^\| `([a-z0-9_]+)` \|", readme, flags=re.MULTILINE))
    if not listed:
        errors.append("README lists no tools in its tool table.")
    for name in sorted(listed - names):
        errors.append(f"README lists `{name}`, which the manifest no longer has.")


def check_rate_limits(readme: str, rate_limits: list[dict], errors: list[str]) -> None:
    for limit in rate_limits:
        plan = PLAN_NAMES.get(limit["tier"], limit["tier"].title())
        expected = "Negotiated" if limit.get("negotiated") or limit.get("limit") is None else f"{limit['limit']:,}"
        row = re.search(rf"^\| {re.escape(plan)} \| ([^|]+) \|", readme, flags=re.MULTILINE)
        if not row:
            errors.append(f"README's rate-limit table has no row for {plan}.")
        elif row.group(1).strip() != expected:
            errors.append(f"README gives {plan} {row.group(1).strip()} MCP calls a minute; the manifest says {expected}.")


def check_configs(errors: list[str]) -> None:
    for path in sorted((ROOT / "configs").glob("*.json")):
        try:
            config = json.loads(path.read_text())
        except json.JSONDecodeError as error:
            errors.append(f"{path.relative_to(ROOT)} is not valid JSON: {error}")
            continue
        if SERVER_URL not in json.dumps(config):
            errors.append(f"{path.relative_to(ROOT)} does not point at {SERVER_URL}.")


def main() -> int:
    readme = (ROOT / "README.md").read_text()
    manifest = fetch_manifest()
    tools = manifest["tools"]
    errors: list[str] = []
    check_counts(readme, tools, errors)
    check_tool_names(readme, tools, errors)
    check_rate_limits(readme, manifest.get("rate_limits", []), errors)
    check_configs(errors)
    if errors:
        print("README is out of date with the live manifest:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"README matches the live manifest: {len(tools)} tools, rate limits and configs checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
