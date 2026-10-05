import sys
import ast
import pytest
from unittest.mock import MagicMock
from appGUI.commands.model import Command
from appGUI.commands.registry import (
    CommandRegistry,
    DuplicateCommandIdError,
    DuplicateShortcutError,
)
from appGUI.qt import QtWidgets, QtGui


@pytest.fixture(scope="session")
def qapp():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def test_command_dataclass_execution():
    handler_called = []
    cmd = Command(
        id="test.action",
        label="Test Action",
        shortcut="Ctrl+T",
        handler=lambda: handler_called.append(True)
    )
    assert cmd.id == "test.action"
    assert cmd.label == "Test Action"
    assert cmd.can_execute() is True
    assert cmd.is_toggled() is False

    cmd.execute()
    assert handler_called == [True]


def test_command_disabled_does_not_execute():
    handler_called = []
    enabled = False
    cmd = Command(
        id="test.disabled",
        label="Disabled Action",
        is_enabled=lambda: enabled,
        handler=lambda: handler_called.append(True)
    )
    assert cmd.can_execute() is False
    res = cmd.execute()
    assert res is None
    assert len(handler_called) == 0


def test_registry_registration_and_retrieval():
    reg = CommandRegistry()
    cmd1 = Command(id="file.open", label="Open File", category="File")
    cmd2 = Command(id="file.save", label="Save File", category="File")
    cmd3 = Command(id="edit.undo", label="Undo", category="Edit")

    reg.register(cmd1)
    reg.register(cmd2)
    reg.register(cmd3)

    assert len(reg) == 3
    assert "file.open" in reg
    assert reg.get("file.open") is cmd1
    assert len(reg.by_category("File")) == 2
    assert len(reg.by_category("Edit")) == 1


def test_registry_rejects_duplicate_id():
    reg = CommandRegistry()
    reg.register(Command(id="action.one", label="First"))
    with pytest.raises(DuplicateCommandIdError, match="action.one"):
        reg.register(Command(id="action.one", label="Second"))


def test_registry_duplicate_shortcut_handling():
    reg = CommandRegistry(strict_shortcuts=False)
    reg.register(Command(id="action.one", label="One", shortcut="Ctrl+O"))
    reg.register(Command(id="action.two", label="Two", shortcut="ctrl+o"))

    dupes = reg.detect_duplicate_shortcuts()
    assert "CTRL+O" in dupes
    assert dupes["CTRL+O"] == ["action.one", "action.two"]

    strict_reg = CommandRegistry(strict_shortcuts=True)
    strict_reg.register(Command(id="action.one", label="One", shortcut="Ctrl+S"))
    with pytest.raises(DuplicateShortcutError, match="conflicts with existing command"):
        strict_reg.register(Command(id="action.two", label="Two", shortcut="Ctrl+S"))


def test_registry_find_search():
    reg = CommandRegistry()
    reg.register(Command(id="tool.isolation", label="Isolation Tool", description="Generate PCB isolation tracks"))
    reg.register(Command(id="tool.drilling", label="Drilling Tool", description="Excellon drilling operations"))
    reg.register(Command(id="view.zoom_fit", label="Zoom Fit", description="Fit geometry in canvas"))

    assert len(reg.find("isolation")) == 1
    assert reg.find("isolation")[0].id == "tool.isolation"
    assert len(reg.find("tool")) == 2
    assert len(reg.find("zoom")) == 1
    assert len(reg.find("nonexistent")) == 0


def test_qaction_binding_and_state_refresh(qapp):
    reg = CommandRegistry()
    handler_mock = MagicMock()
    is_active = True
    is_checked = False

    cmd = Command(
        id="view.toggle_grid",
        label="Toggle Grid",
        description="Show or hide canvas grid",
        shortcut="G",
        is_checkable=True,
        is_enabled=lambda: is_active,
        is_checked=lambda: is_checked,
        handler=handler_mock
    )
    reg.register(cmd)

    action = reg.create_action("view.toggle_grid")
    assert isinstance(action, QtGui.QAction)
    assert action.text() == "Toggle Grid"
    assert action.isCheckable() is True
    assert action.isEnabled() is True
    assert action.isChecked() is False

    action.trigger()
    assert handler_mock.call_count == 1

    is_active = False
    is_checked = True
    reg.refresh_state()

    assert action.isEnabled() is False
    assert action.isChecked() is True


def test_command_registry_does_not_import_maingui():
    """Verify that importing appGUI.commands does not import or depend on MainGUI."""
    for module_path in ["appGUI/commands/registry.py", "appGUI/commands/model.py", "appGUI/commands/__init__.py"]:
        with open(module_path, "r", encoding="utf-8-sig") as f:
            tree = ast.parse(f.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert "MainGUI" not in alias.name
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    assert "MainGUI" not in node.module
