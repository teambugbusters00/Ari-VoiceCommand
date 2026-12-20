"""Ari's read-only OTA client; checks and downloads, but never executes installers."""
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

SITE = "https://ari-voicecommand.onrender.com"
STORAGE = {"release-assets.githubusercontent.com", "objects.githubusercontent.com"}
SEMVER = re.compile(r"(?:0|[1-9][0-9]{0,3})\.(?:0|[1-9][0-9]{0,3})\.(?:0|[1-9][0-9]{0,3})", re.ASCII)
MAX = 64 * 1024 * 1024

try:
    from ari_build_version import VERSION
except ImportError:
    VERSION = "0.0.0"


class ReleaseRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old, new = urlsplit(req.full_url), urlsplit(newurl)
        if (old.netloc != urlsplit(SITE).netloc or old.path != "/download"
                or new.scheme != "https" or new.netloc not in STORAGE or new.fragment):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def updater():
    return build_opener(ProxyHandler({}), ReleaseRedirect())


def validate(value):
    if not isinstance(value, dict):
        raise ValueError("Invalid update")
    version, digest, size = value.get("version"), value.get("sha256"), value.get("bytes")
    if (not isinstance(version, str) or not SEMVER.fullmatch(version)
            or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or type(size) is not int or not 0 < size <= MAX
            or value.get("download") != "/download?version=" + version):
        raise ValueError("Invalid update")
    return version, digest, size


def check_latest():
    with updater().open(SITE + "/v1/updates/windows", timeout=12) as response:
        raw = response.read(8193)
    if len(raw) > 8192:
        raise ValueError("Invalid update")
    data = json.loads(raw)
    version, _, _ = validate(data)
    return data if tuple(map(int, version.split("."))) > tuple(map(int, VERSION.split("."))) else None


def download_update(data, destination):
    version, digest, size = validate(data)
    output = Path(destination)
    fd, temporary = tempfile.mkstemp(prefix="ari-download-", suffix=".part", dir=output.parent)
    count, verify = 0, hashlib.sha256()
    try:
        with os.fdopen(fd, "wb") as file:
            req = Request(urljoin(SITE, "/download?version=" + version), headers={"Accept-Encoding": "identity"})
            with updater().open(req, timeout=30) as remote:
                while block := remote.read(1024 * 128):
                    count += len(block)
                    if count > size:
                        raise ValueError("Update too large")
                    verify.update(block)
                    file.write(block)
        if count != size or verify.hexdigest() != digest:
            raise ValueError("Update checksum mismatch")
        os.replace(temporary, output)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return str(output)
