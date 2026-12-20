"""A single remembered profile, encrypted for the current Windows user."""
import ctypes
import json
import os
import tempfile
from ctypes import wintypes
from pathlib import Path

FIELDS = {"provider", "model", "key", "language"}


class Blob(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.c_void_p)]


def dpapi(value, encrypt):
    if os.name != "nt":
        raise OSError("Secure key storage is available on Windows only")
    source = ctypes.create_string_buffer(value)
    incoming = Blob(len(value), ctypes.addressof(source))
    outgoing = Blob()
    crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    free = kernel.LocalFree
    free.argtypes = [ctypes.c_void_p]
    free.restype = ctypes.c_void_p
    transform = crypt.CryptProtectData if encrypt else crypt.CryptUnprotectData
    transform.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p,
                          ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    transform.restype = wintypes.BOOL
    try:
        if not transform(ctypes.byref(incoming), None, None, None, None, 1, ctypes.byref(outgoing)):
            raise ctypes.WinError(ctypes.get_last_error())
        return ctypes.string_at(outgoing.data, outgoing.size)
    finally:
        ctypes.memset(ctypes.addressof(source), 0, len(value))
        if outgoing.data:
            ctypes.memset(outgoing.data, 0, outgoing.size)
            free(outgoing.data)


class ProfileStore:
    def __init__(self, path=None):
        folder = os.environ.get("LOCALAPPDATA")
        self.path = Path(path) if path else (
            Path(folder) / "AriPreview" / "profile.dpapi" if folder and os.name == "nt" else None)

    def load(self):
        if self.path is None or not self.path.is_file():
            return None
        with self.path.open("rb") as file:
            data = file.read(16385)
        if not 0 < len(data) <= 16384:
            raise ValueError("Invalid saved profile")
        profile = json.loads(dpapi(data, False))
        if not isinstance(profile, dict) or set(profile) != FIELDS or any(
                not isinstance(v, str) or len(v) > 4096 for v in profile.values()):
            raise ValueError("Invalid saved profile")
        return profile

    def save(self, profile):
        if self.path is None:
            raise OSError("Secure storage unavailable")
        encrypted = dpapi(json.dumps({k: profile[k] for k in FIELDS}).encode(), True)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(dir=self.path.parent, prefix=".profile-")
        try:
            with os.fdopen(fd, "wb") as file:
                file.write(encrypted)
            os.replace(name, self.path)
        finally:
            Path(name).unlink(missing_ok=True)

    def forget(self):
        if self.path:
            self.path.unlink(missing_ok=True)
