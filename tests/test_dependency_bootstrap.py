import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from appCommon import DependencyBootstrap


def test_missing_startup_dependencies_reports_only_unavailable_modules():
    missing = DependencyBootstrap.missing_startup_dependencies(
        find_spec=lambda name: None if name == "rasterio" else object()
    )

    assert missing == ["rasterio"]


def test_dependency_repair_runs_requirements_and_writes_marker(monkeypatch, tmp_path):
    repo_root = tmp_path
    (repo_root / "requirements.txt").write_text("rasterio")
    requirements_path = repo_root / "requirements.txt"
    calls = []
    marker_writes = []
    import_checks = iter([["rasterio"], []])

    monkeypatch.setattr(DependencyBootstrap, "dependency_repair_needed", lambda *args: True)
    monkeypatch.setattr(DependencyBootstrap, "can_repair_current_environment", lambda: True)
    monkeypatch.setattr(
        DependencyBootstrap,
        "missing_startup_dependencies",
        lambda: next(import_checks),
    )
    monkeypatch.setattr(
        DependencyBootstrap.Path,
        "write_text",
        lambda self, value, encoding: marker_writes.append((self, value, encoding)),
    )

    def runner(command, cwd, check):
        calls.append((command, cwd, check))
        return SimpleNamespace(returncode=0)

    success, detail = DependencyBootstrap.repair_dependencies(repo_root, runner=runner)

    assert success is True
    assert detail == "dependencies installed"
    assert calls[0][0][-2:] == ["-r", str(requirements_path)]
    assert calls[0][1] == str(repo_root)
    assert marker_writes[0][1] == DependencyBootstrap.requirements_fingerprint(requirements_path)
    assert marker_writes[0][2] == "ascii"


def test_dependency_repair_does_not_modify_system_python(monkeypatch, tmp_path):
    (tmp_path / "requirements.txt").write_text("rasterio")
    monkeypatch.setattr(DependencyBootstrap, "missing_startup_dependencies", lambda: ["rasterio"])
    monkeypatch.setattr(DependencyBootstrap, "dependency_repair_needed", lambda *args: True)
    monkeypatch.setattr(DependencyBootstrap, "can_repair_current_environment", lambda: False)

    success, detail = DependencyBootstrap.repair_dependencies(tmp_path)

    assert success is False
    assert "virtual environment" in detail


def test_desktop_does_not_repair_optional_packages_or_unmarked_environments(tmp_path, monkeypatch):
    missing = DependencyBootstrap.missing_startup_dependencies(
        find_spec=lambda name: None if name in {"fastapi", "uvicorn", "ortools"} else object()
    )
    assert missing == []
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("rasterio")
    monkeypatch.setattr(sys, "prefix", str(tmp_path))
    monkeypatch.setattr(DependencyBootstrap, "missing_startup_dependencies", lambda: missing)
    runner = Mock()
    assert DependencyBootstrap.repair_dependencies(tmp_path, runner=runner)[0]
    runner.assert_not_called()
    marker = tmp_path / ".flatcam-requirements.sha256"
    marker.write_text(DependencyBootstrap.requirements_fingerprint(requirements))
    assert not DependencyBootstrap.dependency_repair_needed(requirements, marker, missing)
    requirements.write_text("rasterio\nshapely")
    assert DependencyBootstrap.dependency_repair_needed(requirements, marker, missing)


@pytest.mark.parametrize("frozen", [True, False])
def test_portable_config_uses_application_root(tmp_path, monkeypatch, frozen):
    from appCommon import paths

    root = tmp_path / "Flat CAM"
    config = root / "config"
    config.mkdir(parents=True)
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.setattr(paths.sys, "frozen", frozen, raising=False)
    monkeypatch.setattr(paths.sys, "executable", str(root / "FlatCAM.exe" if frozen else tmp_path / "python.exe"))
    monkeypatch.setattr(paths, "__file__", str(root / "appCommon" / "paths.py"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "user"))
    monkeypatch.chdir(tmp_path)
    assert paths.startup_paths() == (tmp_path / "user" / "FlatCAM", False)
    (config / "configuration.txt").write_text("portable=True\nheadless=True\n")
    assert paths.startup_paths() == (config, True)
    (config / "configuration.txt").write_text("portable=invalid\nheadless=False\n")
    assert paths.startup_paths() == (tmp_path / "user" / "FlatCAM", False)


def test_missing_tracing_packages_leave_raster_import_available(monkeypatch):
    from appPlugins.ToolImage import ToolImage

    monkeypatch.setitem(sys.modules, "svgtrace", None)
    tool = Mock()
    tool.ui.import_mode_radio.get_value.return_value = "trace"
    ToolImage.on_file_importimage(tool)
    tool.app.inform.emit.assert_called_once()
    tool.app.worker_task.emit.assert_not_called()
    tool.ui.import_mode_radio.get_value.return_value = "raster"
    monkeypatch.setattr("PyQt6.QtWidgets.QFileDialog.getOpenFileName", lambda **kwargs: ("image.png", ""))
    ToolImage.on_file_importimage(tool)
    tool.app.worker_task.emit.assert_called_once()
    assert tool.app.worker_task.emit.call_args.args[0]["params"][:2] == ["image.png", "raster"]
