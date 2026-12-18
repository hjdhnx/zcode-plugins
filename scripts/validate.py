#!/usr/bin/env python3
"""Validate marketplace.json and every plugin in this repository.

Checks:
- marketplace.json required fields, localization, unique kebab-case plugin names
- each entry points to ./plugins/<name> and the directory exists
- plugin manifest (.zcode-plugin/plugin.json) name/version matches the entry
- plugin README.md + README_CN.md exist, at least one skill exists
- icon URL is https; if it points to this repo's raw.githubusercontent.com asset,
  the local file under assets/ must exist and be a valid PNG
- no symlinks, no __pycache__/.pyc, no vendor/toolchain binaries inside plugins/
- every directory under plugins/ is registered (except templates)
Stdlib only. Exit 0 = pass, 1 = fail.
"""

from __future__ import annotations

import json
import re
import struct
import sys
import zlib
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$")
LOCALE = re.compile(r"^[a-z]{2}(-[A-Za-z0-9]+)*$")
CATEGORIES = {
    "developer-tools", "productivity", "utilities", "guides",
    "finance", "legal", "template", "other",
}
TEMPLATE_DIRS = {"example-plugin"}
MAX_PLUGIN_FILES = 2000
MAX_PLUGIN_BYTES = 10 * 1024 * 1024
FORBIDDEN_PARTS = {"__pycache__"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".exe", ".dll", ".so", ".dylib", ".xz", ".bz2", ".zip", ".apk"}

errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def load_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(f"{path.relative_to(ROOT)}: file not found")
    except json.JSONDecodeError as e:
        err(f"{path.relative_to(ROOT)}: invalid JSON: {e}")
    return None


def validate_i18n(label: str, obj: dict, field: str, required: tuple[str, ...]) -> None:
    value = obj.get(field)
    if not value:
        err(f"{label}: missing '{field}'")
        return
    if not isinstance(value, dict):
        err(f"{label}: '{field}' must be an object")
        return
    for locale in required:
        text = value.get(locale)
        if not isinstance(text, str) or not text.strip():
            err(f"{label}: '{field}.{locale}' must be a non-empty string")
    for locale, text in value.items():
        if not isinstance(locale, str) or not LOCALE.match(locale):
            err(f"{label}: '{field}' has invalid locale key '{locale}'")
        if not isinstance(text, str) or not text.strip():
            err(f"{label}: '{field}.{locale}' must be a non-empty string")


def check_png(path: Path) -> str | None:
    try:
        data = path.read_bytes()
    except OSError as e:
        return f"cannot read icon: {e}"
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return "not a PNG file"
    offset = 8
    width = height = 0
    saw_iend = False
    while offset + 12 <= len(data):
        length = int.from_bytes(data[offset:offset + 4], "big")
        end = offset + length + 12
        if end > len(data):
            return "truncated PNG chunk"
        kind = data[offset + 4:offset + 8]
        payload = data[offset + 8:end - 4]
        crc = int.from_bytes(data[end - 4:end], "big")
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != crc:
            return "bad PNG CRC"
        if kind == b"IHDR":
            width, height = struct.unpack(">II", payload[:8])
        if kind == b"IEND":
            saw_iend = True
        offset = end
    if not saw_iend:
        return "missing IEND"
    if width <= 0 or width != height:
        return f"icon must be square (got {width}x{height})"
    return None


def tree_violations(plugin_dir: Path, label: str) -> None:
    if plugin_dir.is_symlink():
        err(f"{label}: directory is a symlink")
        return
    files = total = 0
    for path in sorted(plugin_dir.rglob("*")):
        rel = path.relative_to(plugin_dir).as_posix()
        if path.is_symlink():
            err(f"{label}: {rel} is a symlink (not allowed)")
            continue
        if path.is_dir():
            continue
        files += 1
        total += path.stat().st_size
        parts = set(path.relative_to(plugin_dir).parts)
        if parts & FORBIDDEN_PARTS:
            err(f"{label}: {rel} is Python bytecode cache (not allowed)")
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            err(f"{label}: {rel} is a binary/archive; keep vendor toolchains out of plugin source")
    if files > MAX_PLUGIN_FILES:
        err(f"{label}: {files} files exceeds the {MAX_PLUGIN_FILES} file limit")
    if total > MAX_PLUGIN_BYTES:
        err(f"{label}: {total} bytes exceeds the {MAX_PLUGIN_BYTES} byte limit")


def main() -> int:
    marketplace = load_json(ROOT / "marketplace.json")
    if marketplace is None:
        print("\n".join(errors))
        return 1

    if not isinstance(marketplace, dict):
        print("FAIL: marketplace.json must be a JSON object")
        return 1

    for field in ("name", "owner", "plugins"):
        if field not in marketplace:
            err(f"marketplace.json: missing required field '{field}'")
    name = marketplace.get("name", "")
    if not re.match(r"^[a-z0-9][a-z0-9._-]{0,127}$", name):
        err("marketplace.json: invalid 'name'")
    if not marketplace.get("description"):
        err("marketplace.json: missing 'description'")
    validate_i18n("marketplace.json", marketplace, "description_i18n", ("en", "zh-CN"))

    entries = marketplace.get("plugins", [])
    if not isinstance(entries, list):
        err("marketplace.json: 'plugins' must be a list")
        entries = []

    seen: set[str] = set()
    registered: set[str] = set()
    owner = marketplace.get("owner", {}).get("name", "")

    for i, entry in enumerate(entries):
        label = f"marketplace.json plugins[{i}]"
        if not isinstance(entry, dict):
            err(f"{label}: entry must be an object")
            continue
        pname = entry.get("name", "")
        if not isinstance(pname, str) or not KEBAB.match(pname):
            err(f"{label}: name must be kebab-case (lowercase letters, digits, hyphens)")
            continue
        label = f"{label} ({pname})"
        if pname in seen:
            err(f"{label}: duplicate plugin name")
        seen.add(pname)

        for field in ("source", "description", "version"):
            if not entry.get(field):
                err(f"{label}: missing '{field}'")
        validate_i18n(label, entry, "description_i18n", ("en", "zh-CN"))

        version = entry.get("version", "")
        if version and not SEMVER.match(version):
            err(f"{label}: version '{version}' is not semver (X.Y.Z)")

        category = entry.get("category")
        if not category:
            err(f"{label}: missing 'category'")
        elif category not in CATEGORIES:
            err(f"{label}: category '{category}' not in allowed set ({', '.join(sorted(CATEGORIES))})")

        source = entry.get("source")
        if source != f"./plugins/{pname}":
            err(f"{label}: source must be exactly ./plugins/{pname}")
            continue
        registered.add(pname)
        plugin_dir = ROOT / "plugins" / pname
        if not plugin_dir.is_dir():
            err(f"{label}: source directory {source} does not exist")
            continue
        tree_violations(plugin_dir, label)

        manifest_path = plugin_dir / ".zcode-plugin" / "plugin.json"
        manifest = load_json(manifest_path)
        if manifest is not None:
            if manifest.get("name") != pname:
                err(f"{label}: plugin.json name '{manifest.get('name')}' does not match")
            if manifest.get("version") != version:
                err(f"{label}: plugin.json version '{manifest.get('version')}' does not match marketplace version '{version}'")
            if not manifest.get("description"):
                err(f"{label}: plugin.json missing 'description'")
            if manifest.get("description_i18n") != entry.get("description_i18n"):
                err(f"{label}: plugin.json description_i18n does not match marketplace entry")

        for doc in ("README.md", "README_CN.md"):
            if not (plugin_dir / doc).is_file():
                err(f"{label}: missing {doc}")

        skills_dir = plugin_dir / "skills"
        skill_docs = list(skills_dir.glob("*/SKILL.md")) if skills_dir.is_dir() else []
        if not skill_docs:
            err(f"{label}: no skills/<name>/SKILL.md found (this marketplace expects skill plugins)")

        icon = entry.get("icon", "")
        if not isinstance(icon, str) or not icon.startswith("https://"):
            err(f"{label}: icon must be an https:// URL")
        if icon:
            prefix = f"https://raw.githubusercontent.com/{owner}/zcode-plugins/main/assets/"
            if icon.startswith(prefix):
                rel = icon[len(prefix):]
                local = (ROOT / "assets" / rel).resolve()
                if not local.is_file():
                    err(f"{label}: icon asset not found at assets/{rel}")
                else:
                    problem = check_png(local)
                    if problem:
                        err(f"{label}: assets/{rel}: {problem}")
            elif icon.startswith("https://cdn.jsdelivr.net/gh/"):
                # https://cdn.jsdelivr.net/gh/<owner>/<repo>@<ref>/assets/<plugin>/icon.png
                parts = icon.split("/")
                if len(parts) >= 8 and parts[6] == "assets":
                    rel = "/".join(parts[7:])
                    local = (ROOT / "assets" / rel).resolve()
                    if not local.is_file():
                        err(f"{label}: icon asset not found at assets/{rel}")
                    else:
                        problem = check_png(local)
                        if problem:
                            err(f"{label}: assets/{rel}: {problem}")

    plugins_root = ROOT / "plugins"
    if plugins_root.is_dir():
        for child in sorted(plugins_root.iterdir()):
            if child.is_dir() and child.name not in registered and child.name not in TEMPLATE_DIRS:
                err(f"plugins/{child.name}: directory not registered in marketplace.json")

    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: {len(entries)} plugin(s) validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
