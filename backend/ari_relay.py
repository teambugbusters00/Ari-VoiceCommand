"""Ari's optional operator-gated text relay. It never executes model output."""
import hmac
import json
import os
import re
from collections import deque
from time import monotonic

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from ari_updates import router as updates_router

PROVIDERS = {
    "openai": "https://api.openai.com/v1/chat/completions",
    "groq": "https://api.groq.com/openai/v1/chat/completions",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
    "zai": "https://api.z.ai/api/paas/v4/chat/completions",
}
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}", re.ASCII)
app = FastAPI(debug=False, docs_url=None, redoc_url=None, openapi_url=None)
_calls = deque()
app.include_router(updates_router)

LANDING = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ari | Windows desktop assistant</title>
<style>
:root{color-scheme:dark;font:1rem/1.55 system-ui;background:#171b1c;color:#e4eae8}
main{max-width:39rem;margin:12vh auto;padding:1.5rem}
h1{font-size:clamp(2rem,8vw,4rem);line-height:1.05;color:#a7efd0;margin:.3em 0}
h2{margin-top:1.8rem} small{color:#bad0c7} a{color:#a7efd0}
</style>
<main><small>ARI · WINDOWS PREVIEW</small><h1>See the target before you act.</h1>
<p>Ari can suggest a highlight on a screenshot you choose, using Ollama on your Windows PC.
The suggestion never clicks, and the screenshot does not go to Render.</p>
<h2>Get the preview</h2>
<p>The Windows preview is unsigned. <a href="https://github.com/teambugbusters00/Ari-VoiceCommand/actions/workflows/ari-ota.yml">Find builds in GitHub Actions</a>
with access to the private repository. This page does not install or update Ari.</p>
<p><a href="/healthz">Backend health</a> · <a href="/v1/capabilities">API capabilities</a></p></main></html>"""


@app.get("/", response_class=HTMLResponse)
async def landing():
    return HTMLResponse(LANDING, headers={"Content-Security-Policy":
        "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"})


@app.middleware("http")
async def public_response_boundary(request: Request, call_next):
    """Keep unmanaged errors and source details out of HTTP responses."""
    try:
        response = await call_next(request)
    except Exception:
        response = JSONResponse({"detail": "Internal server error"}, status_code=500)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.get("/health")
@app.get("/healthz")
async def health():
    return {"status": "ok", "service": "ari-relay"}


@app.get("/v1/capabilities")
async def capabilities():
    """Report what this deploy actually provides, without disclosing any credentials."""
    return {"service": "ari-relay", "text_relay_enabled": len(os.environ.get("ARI_RELAY_TOKEN", "")) >= 32,
            "hosted_desktop_model": False, "desktop_actions_remote": False, "screen_upload": False}


@app.post("/v1/chat/completions")
async def complete(request: Request):
    token = os.environ.get("ARI_RELAY_TOKEN", "")
    candidate = request.headers.get("X-Ari-Relay-Token", "")
    if len(token) < 32:
        raise HTTPException(503, "Ari relay disabled")
    if len(candidate) > 512 or not hmac.compare_digest(token.encode(), candidate.encode()):
        raise HTTPException(401, "Not authorized for Ari relay")
    upstream = PROVIDERS.get(request.headers.get("X-Ari-Provider", ""))
    if not upstream:
        raise HTTPException(400, "Unknown provider")
    key = request.headers.get("Authorization", "")
    if not re.fullmatch(r"Bearer [!-~]{12,512}", key, re.ASCII):
        raise HTTPException(401, "Provider key required")
    if request.url.query:
        raise HTTPException(400, "Query parameters unsupported")
    raw = bytearray()
    async for chunk in request.stream():
        if len(raw) + len(chunk) > 24576:
            raise HTTPException(413, "Request too large")
        raw.extend(chunk)
    try:
        payload = json.loads(raw)
    except (ValueError, RecursionError):
        raise HTTPException(400, "Invalid JSON") from None
    if (not isinstance(payload, dict)
            or set(payload) - {"model", "messages", "temperature", "max_tokens"}
            or not isinstance(payload.get("model"), str)
            or not MODEL.fullmatch(payload["model"])):
        raise HTTPException(400, "Invalid model or request fields")
    messages = payload.get("messages")
    if not isinstance(messages, list) or not 1 <= len(messages) <= 20:
        raise HTTPException(400, "Invalid messages")
    for msg in messages:
        if (not isinstance(msg, dict) or set(msg) != {"role", "content"}
                or msg["role"] not in ("system", "user", "assistant")
                or not isinstance(msg["content"], str) or not 1 <= len(msg["content"]) <= 4096):
            raise HTTPException(400, "Only bounded text messages are supported")
    temperature = payload.get("temperature", 0.2)
    max_tokens = payload.get("max_tokens", 512)
    if type(temperature) not in (int, float) or not 0 <= temperature <= 2:
        raise HTTPException(400, "Invalid temperature")
    if type(max_tokens) is not int or not 1 <= max_tokens <= 1024:
        raise HTTPException(400, "Invalid token limit")
    now = monotonic()
    while _calls and _calls[0] <= now - 60:
        _calls.popleft()
    if len(_calls) >= 30:
        raise HTTPException(429, "Ari relay rate limit reached")
    _calls.append(now)
    body = dict(model=payload["model"], messages=messages, temperature=temperature, max_tokens=max_tokens)
    try:
        async with httpx.AsyncClient(timeout=20.0, follow_redirects=False, trust_env=False) as client:
            async with client.stream("POST", upstream,
                                     headers={"Authorization": key, "Accept-Encoding": "identity"},
                                     json=body) as result:
                if result.status_code in (401, 403):
                    raise HTTPException(502, "Provider rejected credentials or model access")
                if result.status_code != 200:
                    raise HTTPException(502, "Provider request unsuccessful")
                output = bytearray()
                async for chunk in result.aiter_bytes():
                    if len(output) + len(chunk) > 65536:
                        raise HTTPException(502, "Provider response too large")
                    output.extend(chunk)
        content = json.loads(output)["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content or len(content) > 16384:
            raise ValueError
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError, RecursionError):
        raise HTTPException(502, "Provider temporarily unavailable or invalid response") from None
    return {"choices": [{"message": {"role": "assistant", "content": content}}]}
