#!/usr/bin/env python3
"""Extract unpinned Firefox tabs from sessionstore backups."""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any, Dict, List

import lz4.block
import lz4.frame


MOZ_LZ4_HEADER = b"mozLz40\0"
INTERNAL_PREFIXES = ("about:", "moz-extension:", "chrome:", "resource:")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Extract unpinned Firefox tabs from sessionstore backups.",
    )
    parser.add_argument(
        "-p",
        "--profile-dir",
        default="~/.mozilla/firefox/default",
        help="Firefox profile directory (default: %(default)s)",
    )
    parser.add_argument(
        "-s",
        "--session-file",
        default="sessionstore-backups/recovery.jsonlz4",
        help="Sessionstore file path, relative to profile dir by default.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="-",
        help="Output JSON file, or '-' for stdout (default: %(default)s)",
    )
    return parser.parse_args()


def resolve_session_path(profile_dir: str, session_file: str) -> Path:
    """Resolve the sessionstore file path."""
    base_dir = Path(profile_dir).expanduser()
    session_path = Path(session_file)
    if not session_path.is_absolute():
        session_path = base_dir / session_path
    return session_path


def load_session_json(session_path: Path) -> Dict[str, Any]:
    """Load and parse the sessionstore JSON from an LZ4 file."""
    data = session_path.read_bytes()
    if data.startswith(MOZ_LZ4_HEADER):
        body = data[len(MOZ_LZ4_HEADER) :]
        if len(body) < 4:
            raise RuntimeError("Invalid mozlz4 data: missing size header")
        size = struct.unpack("<I", body[:4])[0]
        try:
            raw = lz4.block.decompress(body[4:], uncompressed_size=size)
        except Exception as exc:  # pylint: disable=broad-except
            raise RuntimeError(f"Failed to decompress mozlz4 data: {exc}") from exc
    else:
        try:
            raw = lz4.frame.decompress(data)
        except Exception as exc:  # pylint: disable=broad-except
            raise RuntimeError(f"Failed to decompress LZ4 data: {exc}") from exc
    try:
        return json.loads(raw.decode("utf-8"))
    except Exception as exc:  # pylint: disable=broad-except
        raise RuntimeError(f"Failed to parse JSON: {exc}") from exc


def extract_tabs(payload: Dict[str, Any]) -> List[Dict[str, str]]:
    """Extract unpinned tab title/url pairs."""
    tabs_out: List[Dict[str, str]] = []
    for window in payload.get("windows", []):
        for tab in window.get("tabs", []):
            if tab.get("pinned"):
                continue
            entries = tab.get("entries", [])
            if not entries:
                continue
            index = tab.get("index", len(entries))
            if not isinstance(index, int) or index < 1:
                index = len(entries)
            index = min(index, len(entries))
            entry = entries[index - 1]
            url = entry.get("url") or tab.get("userTypedValue") or tab.get("url")
            title = entry.get("title") or tab.get("title") or ""
            if not url:
                continue
            if url.startswith(INTERNAL_PREFIXES):
                continue
            tabs_out.append({"title": title, "url": url})
    return tabs_out


def write_output(output_target: str, tabs_out: List[Dict[str, str]]) -> None:
    """Write tab data to JSON file or stdout."""
    payload = json.dumps(tabs_out, indent=2, ensure_ascii=False) + "\n"
    if output_target == "-":
        sys.stdout.write(payload)
        return
    output_path = Path(output_target).expanduser()
    output_path.write_text(payload, encoding="utf-8")


def main() -> int:
    """Run the extraction workflow."""
    args = parse_args()
    session_path = resolve_session_path(args.profile_dir, args.session_file)
    if not session_path.is_file():
        sys.stderr.write(f"Sessionstore file not found: {session_path}\n")
        return 1
    try:
        payload = load_session_json(session_path)
        tabs_out = extract_tabs(payload)
        write_output(args.output, tabs_out)
    except RuntimeError as exc:
        sys.stderr.write(f"{exc}\n")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
