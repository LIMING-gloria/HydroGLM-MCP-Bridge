#!/usr/bin/env python3
"""Build an allow-listed source ZIP; never package user credentials or configs."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit
import zipfile

from server import SERVER_VERSION

ROOT = Path(__file__).resolve().parent
ROOT_FILES = (
    "README.md", "RELEASE_NOTES.md", "CHANGELOG.md", "LICENSE", "SECURITY.md",
    ".gitignore", "server.py", "configure_key.py", "generate_config.py",
    "diagnose.py", "probe_chat.py", "build_release.py",
    ".github/workflows/tests.yml", ".github/workflows/release.yml",
)
PATTERNS = ("docs/*.md", "examples/*.json", "examples/*.toml", "tests/test_*.py",
            "agent-setup/*.md")
INSTALL_FILES = ("server.py", "generate_config.py", "configure_key.py", "diagnose.py")
RAW_REPOSITORY = "https://raw.githubusercontent.com/LIMING-gloria/HydroGLM-MCP-Bridge"
LONG_KEY = re.compile(rb"\bsk-[A-Za-z0-9_-]{32,}\b")
LINK = re.compile(r"(?<!!)\[[^\]\n]*\]\(([^)\n]+)\)")


def release_files(root: Path = ROOT) -> list[Path]:
    paths = {root / name for name in ROOT_FILES}
    for pattern in PATTERNS:
        paths.update(root.glob(pattern))
    for path in paths:
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing file or symlink is not allowed: {path.relative_to(root)}")
    return sorted(paths, key=lambda path: path.relative_to(root).as_posix())


def validate_content(relative: str, data: bytes, root: Path = ROOT) -> None:
    # Only report the file name, never the matching secret or line.
    private_key_marker = b"-----BEGIN " + b"PRIVATE KEY-----"
    if LONG_KEY.search(data) or private_key_marker in data:
        raise ValueError(f"Possible credential found: {relative}")
    if str(root).encode("utf-8") in data:
        raise ValueError(f"Local project path found: {relative}")


def check_markdown(path: Path, text: str, root: Path = ROOT,
                   included: set[str] | None = None) -> None:
    if sum(line.lstrip().startswith("```") for line in text.splitlines()) % 2:
        raise ValueError(f"Unclosed code fence: {path.relative_to(root)}")
    for raw in LINK.findall(text):
        target = raw.strip().split(' "', 1)[0].strip("<>")
        parts = urlsplit(target)
        if parts.scheme or not parts.path:
            continue
        resolved = (path.parent / unquote(parts.path)).resolve()
        if not resolved.is_relative_to(root.resolve()) or not resolved.is_file():
            raise ValueError(f"Broken local link in {path.relative_to(root)}: {target}")
        relative = resolved.relative_to(root.resolve()).as_posix()
        if included is not None and relative not in included:
            raise ValueError(f"Link target is not included in release: {relative}")


def git_output(*arguments: str) -> bytes:
    try:
        return subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True,
                              check=True).stdout
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"Could not verify Git release with git {arguments[0]}") from exc


def installation_manifest(tag: str, contents: dict[str, bytes]) -> dict:
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag) or tag != f"v{SERVER_VERSION}":
        raise ValueError(f"Release tag must match the server version v{SERVER_VERSION}")
    revision = git_output("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}").decode("ascii").strip()
    if revision != git_output("rev-parse", "HEAD").decode("ascii").strip():
        raise ValueError("The checked-out commit does not match the release tag")
    for path, data in contents.items():
        if git_output("show", f"{revision}:{path}") != data:
            raise ValueError(f"File differs from the release commit: {path}")
    return {
        "schemaVersion": "hydroglm.agent-setup.v1",
        "release": SERVER_VERSION,
        "revision": revision,
        "files": [
            {
                "path": path,
                "sizeBytes": len(contents[path]),
                "sha256": hashlib.sha256(contents[path]).hexdigest(),
                "url": f"{RAW_REPOSITORY}/{revision}/{path}",
            }
            for path in INSTALL_FILES
        ],
    }


def build(output_dir: Path, tag: str | None = None) -> dict:
    files = release_files()
    included = {path.relative_to(ROOT).as_posix() for path in files}
    contents = {}
    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        data = path.read_bytes()
        validate_content(relative, data)
        if path.suffix == ".md":
            check_markdown(path, data.decode("utf-8"), included=included)
        contents[relative] = data
    install_report = installation_manifest(tag, contents) if tag is not None else None

    output_dir.mkdir(parents=True, exist_ok=True)
    basename = f"HydroGLM-MCP-Bridge-v{SERVER_VERSION}"
    archive = output_dir / f"{basename}.zip"
    manifest = output_dir / f"{basename}.manifest.json"
    checksum_file = output_dir / f"{basename}.sha256"
    install_file = output_dir / "manifest.json"
    artifacts = [archive, manifest, checksum_file]
    if install_report is not None:
        artifacts.append(install_file)
    if any(path.exists() for path in artifacts):
        raise ValueError("Release files already exist; select a new --output-dir")

    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as zipped:
        for relative, data in contents.items():
            info = zipfile.ZipInfo(f"HydroGLM-MCP-Bridge/{relative}")
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            zipped.writestr(info, data)
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    report = {
        "version": SERVER_VERSION,
        "archive": archive.name,
        "archive_sha256": checksum,
        "file_count": len(contents),
        "files": [
            {"path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            for name, data in contents.items()
        ],
    }
    manifest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    checksum_file.write_text(f"{checksum}  {archive.name}\n", encoding="utf-8")
    if install_report is not None:
        install_file.write_text(json.dumps(install_report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    parser.add_argument("--tag", help="Verify a checked-out release tag and produce the install manifest")
    args = parser.parse_args()
    try:
        report = build(args.output_dir.resolve(), args.tag)
    except (OSError, ValueError, UnicodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps({key: value for key, value in report.items() if key != "files"},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
