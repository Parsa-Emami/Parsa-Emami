"""Package the verified profile snapshot without files outside the static site."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat

MANIFEST = "published-build.json"
SHA = re.compile(r"[0-9a-f]{40}\Z")
SAFE_PART = re.compile(r"[A-Za-z0-9_.-]+\Z")
REQUIRED = {"index.html", "404.html"}
SCHEMA_VERSION = 1
SCOPE = "static-github-pages-profile"


def file_manifest(source: Path) -> list[dict[str, str | int]]:
    if not source.is_dir() or source.is_symlink():
        raise ValueError("Static source must be a real directory")
    entries: list[dict[str, str | int]] = []
    for path in sorted(source.rglob("*")):
        relative = path.relative_to(source)
        if not all(SAFE_PART.fullmatch(part) for part in relative.parts):
            raise ValueError(f"Unsupported static asset path: {relative.as_posix()}")
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            continue
        if not stat.S_ISREG(mode):
            raise ValueError(f"Static file must be regular: {relative.as_posix()}")
        if relative.as_posix() == MANIFEST:
            raise ValueError("Static source may not supply the deployment manifest")
        data = path.read_bytes()
        entries.append(
            {"path": relative.as_posix(), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        )
    if not REQUIRED <= {entry["path"] for entry in entries}:
        raise ValueError("Static site is missing a required entry point")
    return entries


def pack(source: Path, output: Path, source_commit: str) -> dict:
    if not SHA.fullmatch(source_commit):
        raise ValueError("Expected a full lowercase Git source SHA")
    if output.exists() or output.is_symlink():
        raise ValueError("Output must be new to prevent stale files")
    if output.resolve().is_relative_to(source.resolve()):
        raise ValueError("Output may not be nested inside the static source")
    files = file_manifest(source)
    shutil.copytree(source, output)
    if file_manifest(output) != files:
        raise ValueError("Packaged files differ from the verified static source")
    record = {"schema_version": SCHEMA_VERSION, "scope": SCOPE, "source_commit": source_commit, "files": files}
    (output / MANIFEST).write_text(
        json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    return record


def verify_smoke(manifest: bytes, home: bytes, expected_sha: str) -> None:
    if not SHA.fullmatch(expected_sha):
        raise ValueError("Expected a full lowercase Git source SHA")
    record = json.loads(manifest)
    if (
        not isinstance(record, dict)
        or record.get("schema_version") != SCHEMA_VERSION
        or record.get("scope") != SCOPE
        or record.get("source_commit") != expected_sha
        or not isinstance(record.get("files"), list)
    ):
        raise ValueError("Published manifest does not identify the expected static snapshot")
    entry = [item for item in record["files"] if isinstance(item, dict) and item.get("path") == "index.html"]
    if len(entry) != 1 or entry[0].get("bytes") != len(home) or entry[0].get("sha256") != hashlib.sha256(home).hexdigest():
        raise ValueError("Published home does not match its manifest")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="op", required=True)
    build = sub.add_parser("pack")
    build.add_argument("source", type=Path)
    build.add_argument("output", type=Path)
    build.add_argument("source_commit")
    smoke = sub.add_parser("smoke")
    smoke.add_argument("manifest", type=Path)
    smoke.add_argument("home", type=Path)
    smoke.add_argument("source_commit")
    args = parser.parse_args()
    try:
        if args.op == "pack":
            report = pack(args.source, args.output, args.source_commit)
            print(f"Packaged {len(report['files'])} files from {args.source_commit}")
        else:
            verify_smoke(args.manifest.read_bytes(), args.home.read_bytes(), args.source_commit)
            print(f"Public manifest and index bytes match {args.source_commit}")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
