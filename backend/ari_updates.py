"""Publish only the designated Windows release binary, never private GitHub source."""
import hashlib
import logging
import os
import re
import tempfile
from urllib.parse import urlsplit

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from starlette.background import BackgroundTask

router = APIRouter()
log = logging.getLogger("uvicorn.error")
API = "https://api.github.com/repos/teambugbusters00/Ari-VoiceCommand"
NAME = "Ari-Preview.exe"
TAG = re.compile(r"ari-ota-v((?:0|[1-9][0-9]{0,3})\.(?:0|[1-9][0-9]{0,3})\.(?:0|[1-9][0-9]{0,3}))", re.ASCII)
HASH = re.compile(r"sha256:([a-f0-9]{64})", re.ASCII)
MAX_BYTES = 64 * 1024 * 1024
ASSET_HOSTS = {"release-assets.githubusercontent.com", "objects.githubusercontent.com"}


def token_headers(media="application/vnd.github+json"):
    token = os.environ.get("ARI_OTA_GITHUB_READ_TOKEN", "")
    if not re.fullmatch(r"[!-~]{20,512}", token):
        raise HTTPException(503, "Updates are not configured")
    return {"Authorization": "Bearer " + token, "Accept": media,
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "Ari-Release-Relay/1"}


def choose_release(records, version=None):
    choices = []
    for release in records:
        if not isinstance(release, dict) or release.get("draft") is not False or release.get("prerelease") is not False:
            continue
        tag = TAG.fullmatch(release.get("tag_name", "")) if isinstance(release.get("tag_name"), str) else None
        if tag is None or (version is not None and tag[1] != version):
            continue
        for asset in release.get("assets", []):
            if not isinstance(asset, dict) or asset.get("name") != NAME or asset.get("state") != "uploaded":
                continue
            digest, size, asset_id = asset.get("digest"), asset.get("size"), asset.get("id")
            digest = HASH.fullmatch(digest) if isinstance(digest, str) else None
            if digest and type(size) is int and 0 < size <= MAX_BYTES and type(asset_id) is int and asset_id > 0:
                choices.append((tuple(map(int, tag[1].split("."))), tag[1], size, digest[1], asset_id))
    return max(choices, default=None)


def safe_storage_location(url):
    try:
        p = urlsplit(url)
        return (p.scheme == "https" and p.hostname in ASSET_HOSTS and p.netloc == p.hostname
                and p.path.startswith("/") and p.username is None and not p.fragment
                and not any(ord(c) < 32 for c in url))
    except ValueError:
        return False


async def release_record(version=None):
    headers = token_headers()
    try:
        async with httpx.AsyncClient(timeout=10, trust_env=False, follow_redirects=False) as client:
            response = await client.get(API + "/releases", headers=headers, params={"per_page": 30})
            if response.status_code != 200:
                log.warning("Ari release list returned upstream HTTP %d", response.status_code)
                raise HTTPException(503, "Updates are temporarily unavailable")
            records = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        log.warning("Ari release list could not be read (%s)", type(exc).__name__)
        raise HTTPException(503, "Updates are temporarily unavailable") from None
    release = choose_release(records, version) if isinstance(records, list) else None
    if release is None:
        raise HTTPException(404, "No matching Windows release")
    return release


@router.get("/v1/updates/windows")
async def manifest():
    _, version, size, digest, _ = await release_record()
    return {"version": version, "sha256": digest, "bytes": size, "download": "/download?version=" + version}


@router.get("/download")
async def download(version: str | None = None):
    if version is not None and not TAG.fullmatch("ari-ota-v" + version):
        raise HTTPException(400, "Invalid release version")
    _, _, expected_size, expected_digest, asset_id = await release_record(version)
    tmp_path = None
    try:
        async with httpx.AsyncClient(timeout=10, trust_env=False, follow_redirects=False) as client:
            async with client.stream("GET", API + "/releases/assets/" + str(asset_id),
                    headers=token_headers("application/octet-stream")) as response:
                if response.status_code in (302, 307):
                    location = response.headers.get("Location", "")
                    if safe_storage_location(location):
                        return RedirectResponse(location, status_code=302, headers={"Cache-Control": "no-store"})
                if (response.status_code != 200
                        or response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
                        not in {"application/octet-stream", "application/x-msdownload", "application/vnd.microsoft.portable-executable"}):
                    raise HTTPException(503, "Windows binary temporarily unavailable")
                digest, total = hashlib.sha256(), 0
                with tempfile.NamedTemporaryFile(prefix="ari-update-", delete=False) as output:
                    tmp_path = output.name
                    async for chunk in response.aiter_bytes(chunk_size=65536):
                        total += len(chunk)
                        if total > expected_size:
                            raise HTTPException(503, "Windows binary verification failed")
                        digest.update(chunk)
                        output.write(chunk)
                if total != expected_size or digest.hexdigest() != expected_digest:
                    raise HTTPException(503, "Windows binary verification failed")
        result = FileResponse(tmp_path, media_type="application/octet-stream", filename=NAME,
                              headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
                              background=BackgroundTask(os.unlink, tmp_path))
        tmp_path = None  # FileResponse owns and cleans up the verified file.
        return result
    except (httpx.HTTPError, OSError):
        raise HTTPException(503, "Windows binary temporarily unavailable") from None
    finally:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except FileNotFoundError:
                pass
