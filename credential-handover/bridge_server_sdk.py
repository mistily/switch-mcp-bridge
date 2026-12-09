"""Codex-facing MCP STDIO server. Install with: pip install 'mcp>=1,<2'.

Never print to stdout: MCP owns that stream. This server deliberately starts
without SWITCH credentials so Codex initialization remains independent.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
import sys

# Permit imports of the existing credential-handover modules when copied there.
from mcp.server.fastmcp import FastMCP
from credential_provider import CredentialProvider, CredentialError
from switch_client_sdk import SwitchSDKClient, SwitchConnectionError

bridge = FastMCP("switch-mcp-bridge")
credentials = CredentialProvider()
client = SwitchSDKClient(credentials)

# Explicitly permitted upstream tools; set by trusted deployment configuration.
# Empty means no forwarding, not unrestricted forwarding.
ALLOWED_TOOLS: frozenset[str] = frozenset()


@bridge.tool()
def bridge_health() -> dict[str, object]:
    """Report bridge health without requiring a SWITCH connection."""
    try:
        lease = credentials.current()
    except CredentialError:
        return {"status": "ok", "switch_credential": "unavailable"}
    return {"status": "ok", "switch_credential": "installed", "session_id": lease.session_id}


@bridge.tool()
async def switch_list_tools() -> list[dict[str, object]]:
    """List only explicitly allowed SWITCH tools, if connected."""
    tools = await client.list_tools()
    return [t for t in tools if t.get("name") in ALLOWED_TOOLS]


@bridge.tool()
async def switch_call_tool(name: str, arguments: dict[str, object]) -> dict[str, object]:
    """Invoke a permitted SWITCH tool; disallow all others by default."""
    if name not in ALLOWED_TOOLS:
        return {"ok": False, "error": "Tool is not allowed"}
    try:
        return await client.call_tool(name, arguments)
    except (CredentialError, SwitchConnectionError):
        return {"ok": False, "error": "SWITCH connection unavailable"}


if __name__ == "__main__":
    bridge.run(transport="stdio")
