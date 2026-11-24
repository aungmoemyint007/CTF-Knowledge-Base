#!/usr/bin/env python3
"""Read-only CTF artifact triage MCP server. Scope: CTF_WORKSPACE only."""
import hashlib
import os
import re
import subprocess
import zipfile
from pathlib import Path, PurePosixPath

from mcp.server.fastmcp import FastMCP

ROOT = Path(os.environ.get("CTF_WORKSPACE", str(Path.home() / "ctf-lab" / "challenges"))).expanduser().resolve()
ROOT.mkdir(parents=True, exist_ok=True)
mcp = FastMCP("Kali CTF Lab")

def checked_file(name: str) -> Path:
    candidate = (ROOT / name).resolve() if not Path(name).is_absolute() else Path(name).resolve()
    if not candidate.is_relative_to(ROOT):
        raise ValueError("Path is outside CTF_WORKSPACE")
    if not candidate.is_file():
        raise FileNotFoundError("Artifact not found: " + name)
    return candidate

@mcp.tool()
def list_artifacts() -> list[dict]:
    """List at most 200 files in the authorized challenge workspace."""
    out = []
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and not p.is_symlink():
            out.append({"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size})
            if len(out) >= 200:
                break
    return out

@mcp.tool()
def inspect_artifact(path: str) -> dict:
    """SHA-256, size and file(1) classification for one scoped artifact."""
    p = checked_file(path)
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    try:
        kind = subprocess.run(["file", "-b", "--", str(p)], capture_output=True, text=True, timeout=10, check=False).stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        kind = "file utility unavailable"
    return {"path": str(p.relative_to(ROOT)), "size": p.stat().st_size, "sha256": h.hexdigest(), "file_type": kind}

@mcp.tool()
def read_excerpt(path: str, offset: int = 0, length: int = 4096) -> dict:
    """Read a bounded excerpt as UTF-8 replacement text and hex; no execution."""
    p = checked_file(path)
    if offset < 0 or not (1 <= length <= 8192):
        raise ValueError("offset must be nonnegative; length must be 1..8192")
    with p.open("rb") as f:
        f.seek(offset)
        raw = f.read(length)
    return {"path": str(p.relative_to(ROOT)), "offset": offset, "text": raw.decode("utf-8", "replace"), "hex": raw[:256].hex()}

@mcp.tool()
def list_zip_members(path: str) -> list[dict]:
    """Inventory ZIP entries without extracting or following archive paths."""
    p = checked_file(path)
    if p.stat().st_size > 128 * 1024 * 1024:
        raise ValueError("ZIP too large for safe inventory")
    with zipfile.ZipFile(p) as z:
        out = []
        for info in z.infolist()[:200]:
            parts = PurePosixPath(info.filename).parts
            suspicious = info.filename.startswith(("/", "\\")) or ".." in parts or "\\" in info.filename
            out.append({"name": info.filename, "bytes": info.file_size, "compressed": info.compress_size, "unsafe_path": suspicious})
        return out

@mcp.tool()
def flag_candidates(path: str) -> dict:
    """Find flag-shaped strings; every match is UNVERIFIED and may be a decoy."""
    p = checked_file(path)
    if p.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("Use smaller or extracted evidence; max scan size is 16 MiB")
    data = p.read_bytes()
    matches = re.findall(rb"[A-Za-z][A-Za-z0-9_]{1,31}\{[^{}\r\n]{3,160}\}", data)
    unique = list(dict.fromkeys(x.decode("utf-8", "replace") for x in matches))
    return {"path": str(p.relative_to(ROOT)), "verification": "UNVERIFIED: decoys possible", "candidates": unique[:50]}

if __name__ == "__main__":
    mcp.run(transport="stdio")
