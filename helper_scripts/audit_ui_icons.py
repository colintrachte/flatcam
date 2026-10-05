#!/usr/bin/env python
"""
Audit UI Icon Inventory for FlatCAM.

Scans Python source files for icon references and inspects both light
(assets/resources) and dark (assets/resources/dark_resources) icon sets.
Produces deterministic JSON and Markdown inventories.
"""

import os
import re
import json
import argparse
from pathlib import Path
from typing import Dict, Set, List, Any


def audit_icons(repo_root: Path) -> Dict[str, Any]:
    light_dir = repo_root / "assets" / "resources"
    dark_dir = light_dir / "dark_resources"

    light_icons = set()
    if light_dir.is_dir():
        for entry in light_dir.iterdir():
            if entry.is_file() and entry.suffix.lower() in (".png", ".svg", ".ico"):
                light_icons.add(entry.name)

    dark_icons = set()
    if dark_dir.is_dir():
        for entry in dark_dir.iterdir():
            if entry.is_file() and entry.suffix.lower() in (".png", ".svg", ".ico"):
                dark_icons.add(entry.name)

    all_disk_icons = light_icons | dark_icons

    # Scan python files for icon references
    referenced_exact = set()
    unresolved_dynamic = set()

    # Regex for static icon filenames: e.g. "foo_icon.png" or 'bar.svg'
    static_icon_pattern = re.compile(r'[\'"]([a-zA-Z0-9_\-\./\\]+\.(?:png|svg|ico))[\'"]', re.IGNORECASE)
    # Dynamic references with % formatting or f-strings
    dynamic_icon_pattern = re.compile(r'[\'"]([^\'"]*%[^\'"]*\.(?:png|svg|ico))[\'"]', re.IGNORECASE)

    for py_file in repo_root.rglob("*.py"):
        # Skip virtualenvs and build outputs
        parts = set(py_file.parts)
        if any(p in parts for p in (".venv", "venv", "build", "dist", ".git")):
            continue

        try:
            content = py_file.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        for m in static_icon_pattern.finditer(content):
            path_str = m.group(1)
            filename = os.path.basename(path_str)
            referenced_exact.add(filename)

        for m in dynamic_icon_pattern.finditer(content):
            unresolved_dynamic.add(m.group(1))

    both_themes = sorted(list(light_icons & dark_icons))
    light_only = sorted(list(light_icons - dark_icons))
    dark_only = sorted(list(dark_icons - light_icons))

    referenced_on_disk = sorted(list(all_disk_icons & referenced_exact))
    unreferenced_on_disk = sorted(list(all_disk_icons - referenced_exact))

    extensions = {}
    for icon in all_disk_icons:
        ext = os.path.splitext(icon)[1].lower()
        extensions[ext] = extensions.get(ext, 0) + 1

    summary = {
        "counts": {
            "total_unique_disk_icons": len(all_disk_icons),
            "light_icons": len(light_icons),
            "dark_icons": len(dark_icons),
            "in_both_themes": len(both_themes),
            "light_only": len(light_only),
            "dark_only": len(dark_only),
            "referenced_in_code": len(referenced_on_disk),
            "unreferenced_on_disk": len(unreferenced_on_disk),
            "unresolved_dynamic_patterns": len(unresolved_dynamic),
        },
        "extensions": extensions,
        "both_themes": both_themes,
        "light_only": light_only,
        "dark_only": dark_only,
        "referenced_icons": referenced_on_disk,
        "unreferenced_icons": unreferenced_on_disk,
        "unresolved_dynamic": sorted(list(unresolved_dynamic)),
    }
    return summary


def format_markdown(summary: Dict[str, Any]) -> str:
    counts = summary["counts"]
    exts = summary["extensions"]

    md = [
        "# FlatCAM UI Icon Inventory",
        "",
        f"- **Total unique icons on disk:** {counts['total_unique_disk_icons']}",
        f"- **Light theme icons:** {counts['light_icons']}",
        f"- **Dark theme icons:** {counts['dark_icons']}",
        f"- **Icons in both themes:** {counts['in_both_themes']}",
        f"- **Light-only icons (missing dark equivalent):** {counts['light_only']}",
        f"- **Dark-only icons:** {counts['dark_only']}",
        f"- **Directly referenced in code:** {counts['referenced_in_code']}",
        f"- **Unreferenced on disk:** {counts['unreferenced_on_disk']}",
        f"- **Unresolved dynamic references:** {counts['unresolved_dynamic_patterns']}",
        "",
        "## File Types",
        "",
    ]
    for ext, count in sorted(exts.items()):
        md.append(f"- **`{ext}`**: {count}")

    md.extend([
        "",
        "## Light-Only Icons (Missing Dark Equivalent)",
        "",
    ])
    if summary["light_only"]:
        for icon in summary["light_only"][:50]:
            md.append(f"- `{icon}`")
        if len(summary["light_only"]) > 50:
            md.append(f"- ... ({len(summary['light_only']) - 50} more)")
    else:
        md.append("_None_")

    md.extend([
        "",
        "## Unreferenced Icons on Disk",
        "",
    ])
    if summary["unreferenced_icons"]:
        for icon in summary["unreferenced_icons"][:50]:
            md.append(f"- `{icon}`")
        if len(summary["unreferenced_icons"]) > 50:
            md.append(f"- ... ({len(summary['unreferenced_icons']) - 50} more)")
    else:
        md.append("_None_")

    md.extend([
        "",
        "## Unresolved Dynamic References",
        "",
    ])
    if summary["unresolved_dynamic"]:
        for pat in summary["unresolved_dynamic"]:
            md.append(f"- `{pat}`")
    else:
        md.append("_None_")

    return "\n".join(md) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Audit UI Icon Inventory")
    parser.add_argument("--repo-root", default=".", help="Path to repo root")
    parser.add_argument("--output-dir", default="docs/frontend", help="Path to output directory")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    summary = audit_icons(repo_root)

    json_path = out_dir / "icon-inventory.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    md_path = out_dir / "icon-inventory.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(format_markdown(summary))

    print(f"Icon inventory written to {json_path} and {md_path}")


if __name__ == "__main__":
    main()
