import pytest
import json
from pathlib import Path
from helper_scripts.audit_ui_icons import audit_icons, format_markdown


def test_audit_icons_fixture(tmp_path):
    # Setup mock assets
    light_dir = tmp_path / "assets" / "resources"
    dark_dir = light_dir / "dark_resources"
    light_dir.mkdir(parents=True)
    dark_dir.mkdir(parents=True)

    # Icons
    (light_dir / "common.png").write_text("fake png")
    (dark_dir / "common.png").write_text("fake dark png")

    (light_dir / "light_only.svg").write_text("fake svg")
    (dark_dir / "dark_only.png").write_text("fake dark png")

    (light_dir / "unused.png").write_text("unused")

    # Python source referencing icons
    src_dir = tmp_path / "appGUI"
    src_dir.mkdir()
    (src_dir / "ui.py").write_text("""
icon1 = "common.png"
icon2 = 'assets/resources/light_only.svg'
dynamic = "prefix_%s.png"
""")

    summary = audit_icons(tmp_path)
    counts = summary["counts"]

    assert counts["total_unique_disk_icons"] == 4  # common.png, light_only.svg, dark_only.png, unused.png
    assert counts["in_both_themes"] == 1  # common.png
    assert counts["light_only"] == 2  # light_only.svg, unused.png
    assert counts["dark_only"] == 1  # dark_only.png
    assert "common.png" in summary["referenced_icons"]
    assert "light_only.svg" in summary["referenced_icons"]
    assert "unused.png" in summary["unreferenced_icons"]
    assert any("%s" in p for p in summary["unresolved_dynamic"])

    md = format_markdown(summary)
    assert "# FlatCAM UI Icon Inventory" in md
    assert "common.png" not in md  # common is in both, not in light-only or unreferenced
    assert "unused.png" in md
