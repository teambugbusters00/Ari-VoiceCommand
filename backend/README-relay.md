# Ari optional BYOK relay

On Render create a new Web Service rooted at `backend`. Build: `pip install -r requirements-relay.txt`. Start: `uvicorn ari_relay:app --host 0.0.0.0 --port "$PORT" --no-access-log`. Health check: `/healthz`.

Direct provider access is preferred; the optional HTTPS relay is for operators who explicitly trust the deployment. Do not include your relay token in a public installer. If using the relay, generate an independent random token (at least 32 characters), set it in the service's secret environment as `ARI_RELAY_TOKEN`, and securely share it only with authorized users. A deployment without a token serves health only. The relay does not store keys or chat contents, uses no server-side provider account, and sends the user-provided provider key only to the selected upstream. The single worker enforces a shared per-instance rate limit. No cross-origin browser access is enabled. Do not enable request capture or attach a payload-logging proxy.

Request: `POST /v1/chat/completions` with `X-Ari-Relay-Token`, `X-Ari-Provider` (openai, groq, gemini, zai), and `Authorization: Bearer <provider key>`. Body: `{"model":"<model available to your provider account>","messages":[{"role":"user","content":"Hello"}]}`. Optional fields: temperature and max_tokens. The relay supports bounded non-streaming text only, not tools, file access, browser use, or PC actions.

`GET /v1/capabilities` reports whether the optional text relay is configured and confirms that this deployment hosts no desktop model, receives no screen uploads, and does not execute desktop actions.

HTTP serves bounded JSON only. The deployment does not mount the source directory or enable API documentation routes. Unhandled exceptions return generic JSON without stack traces. The relay remains token-gated; public health and capabilities expose only status. This is separate from GitHub visibility: a public repository still exposes its published source.
