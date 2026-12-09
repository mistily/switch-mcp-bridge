# SWITCH–Codex Bridge: MCP SDK migration patch

Copy `bridge_server_sdk.py` and `switch_client_sdk.py` into `credential-handover/` beside the existing `credential_provider.py` and `credential_handover.py`.

Install into a dedicated Python environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "mcp>=1,<2" httpx
```

Configure Codex MCP server to launch `.venv\Scripts\python.exe` with `bridge_server_sdk.py` as the argument. Use absolute paths.

The `bridge_health` tool works **without SWITCH credentials**. The upstream tools fail closed until the bridge receives an authenticated handover and the explicit `ALLOWED_TOOLS` policy is configured.

## Not yet integrated

* The authenticated Windows IPC credential delivery is **not implemented**. Do not copy tokens from Codex OAuth files or expose a token-install MCP tool.
* `ALLOWED_TOOLS` is empty by default. Populate it only with reviewed SWITCH tool names. For a first integration, prefer read-only tools; keep `post_message` disabled until approval controls exist.
* The SDK's `streamablehttp_client` call signature is version-dependent; pin and verify the installed MCP SDK version before deployment.
* This patch is a migration scaffold, **not** a tested live SWITCH connection.
* For production, enforce peer-process identity on the handover channel and test protocol initialization, cancellation, SSE behavior, token rotation, and SDK version compatibility.
