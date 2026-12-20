# Local MCP Server

When `mcp_server_enabled` is enabled, Ari accepts JSON-RPC requests at `http://127.0.0.1:8765/mcp`. Set `mcp_server_port` to use a different local port. Keep the service on loopback; it is not a remote-control endpoint.

## Required Environment Variables

Enabling the setting alone is not sufficient.

| Variable | Purpose | If unset |
|---|---|---|
| `ARI_MCP_TOKEN` | Token matched against every request's `Authorization` header. | Requests return **503**. |
| `ARI_MCP_ALLOWED_PATHS` | Roots accessible to file tools; use a semicolon (`;`) between Windows roots. | `ari_read_file` and `ari_write_file` reject all paths. |

Set these for the current PowerShell session. Use a randomly generated token and a narrowly scoped folder that you own.

```powershell
$env:ARI_MCP_TOKEN = "replace-with-a-long-random-token"
$env:ARI_MCP_ALLOWED_PATHS = "C:\Users\me\Documents\AriWork"
```

For a persistent setting, use the Windows user environment and start a new terminal. Do not put tokens in source files or committed settings.

## Request Format

All requests require `Authorization: Bearer <ARI_MCP_TOKEN>`. To list available tools from your own computer:

```powershell
$body = '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8765/mcp" -Headers @{ Authorization = "Bearer $env:ARI_MCP_TOKEN" } -ContentType "application/json" -Body $body
```

For example, `ari_read_file` accepts a `path` and optional `start_line` and `end_line`. Keep file access inside folders you explicitly allow.

## Access Control

- `Host` must be `127.0.0.1`, `localhost`, or `[::1]` and match the configured port (**403** otherwise).
- When provided, `Origin` must match the corresponding `http://` loopback address (**403** otherwise).
- The `Authorization` token must match `ARI_MCP_TOKEN` (**401** otherwise).
- File paths must resolve under a root in `ARI_MCP_ALLOWED_PATHS`. Otherwise, the server returns `File path is outside MCP allowed paths`.

## Supported Tools

| Tool | Description |
|---|---|
| `ari_tts` | Reads text aloud in Ari's voice. |
| `ari_notify` | Displays a local notification. |
| `ari_open_app` | Launches a local application. |
| `ari_take_screenshot` | Captures a screenshot and returns it as base64. |
| `ari_get_system_info` | Returns CPU, memory, and running app information. |
| `ari_read_file` | Reads a file within an allowed root, optionally by line range. |
| `ari_write_file` | Writes within an allowed root in `overwrite` or `append` mode. |

Approve sensitive operations deliberately. Do not forward this service through public tunnels or share its token with untrusted tools.
