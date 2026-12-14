import os

import pytest
import flatcam_core.runner as _runner_mod

from flatcam_core import HeadlessAdapter, Project


@pytest.fixture(scope="session")
def qapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    widgets = pytest.importorskip("PyQt6.QtWidgets")
    return widgets.QApplication.instance() or widgets.QApplication([])


@pytest.fixture()
def ctx():
    return HeadlessAdapter(config={"units": "mm"}, logger_name="test")


@pytest.fixture()
def project():
    return Project(name="test-project")


@pytest.fixture()
def clean_handlers(monkeypatch):
    """Reset the module-level handler registry for each test."""
    monkeypatch.setattr(_runner_mod, "_HANDLERS", {})
