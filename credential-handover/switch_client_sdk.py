"""SWITCH-facing MCP SDK Streamable HTTP client.

Each operation opens a fresh SDK session. This avoids reusing stale session IDs
when credentials rotate. It trades efficiency for predictable lease behavior.
"""
from __future__ import annotations

from typing import Any
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from credential_provider import CredentialProvider


class SwitchConnectionError(RuntimeError):
    pass


class SwitchSDKClient:
    def __init__(self, credentials: CredentialProvider, *, timeout: float = 15.0):
        self.credentials = credentials
        self.timeout = timeout

    async def _invoke(self, operation: str, *, name: str = "", arguments: dict[str, Any] | None = None):
        lease = self.credentials.current()
        headers = lease.authorization_header()
        try:
            async with httpx.AsyncClient(headers=headers, timeout=self.timeout, trust_env=False) as http_client:
                async with streamablehttp_client(lease.endpoint, http_client=http_client) as (read, write, _):
                    async with ClientSession(read, write) as session:
                        await session.initialize()
                        if operation == "list":
                            response = await session.list_tools()
                            return [t.model_dump(mode="json") for t in response.tools]
                        response = await session.call_tool(name, arguments or {})
                        return response.model_dump(mode="json")
        except Exception as exc:
            # Never include upstream exception text: it might contain secrets.
            raise SwitchConnectionError("SWITCH MCP connection failed") from None

    async def list_tools(self) -> list[dict[str, Any]]:
        return await self._invoke("list")

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return await self._invoke("call", name=name, arguments=arguments)
