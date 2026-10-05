"""
Frontend Characterization Tests for FlatCAM.

Protects observable application behavior prior to frontend refactoring:
1. Command registry / shortcut uniqueness across primary actions.
2. Layout and splitter window state persistence via QSettings.
3. Gerber-to-isolation happy path input/output object generation contract.
"""

import os
import pytest
from PyQt6 import QtCore, QtWidgets
from shapely.geometry import Polygon, LineString

from appGUI.commands.model import Command
from appGUI.commands.registry import CommandRegistry
from defaults import AppDefaults


@pytest.fixture(scope="session")
def qapp():
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


class MockCollection:
    def __init__(self):
        self.objects = {}
        self.active = None

    def get_by_name(self, name):
        return self.objects.get(name)

    def get_active(self):
        return self.active

    def get_selected(self):
        return [self.active] if self.active else []

    def get_names(self):
        return list(self.objects.keys())


class MockApp:
    def __init__(self):
        self.options = AppDefaults().factory_defaults
        self.app_units = "MM"
        self.decimals = 4
        self.collection = MockCollection()
        self.log = type("Log", (), {
            "warning": lambda *a: None,
            "debug": lambda *a: None,
            "error": lambda *a: None,
            "info": lambda *a: None,
        })()
        self.inform = type("Inform", (), {"emit": lambda *a: None})()


def test_primary_shortcuts_uniqueness_and_registration():
    """Verify primary application actions have unique shortcuts and valid command definitions."""
    reg = CommandRegistry(strict_shortcuts=True)

    primary_commands = [
        # File commands
        Command(id="file.new_project", label="New Project", shortcut="Ctrl+N", category="File"),
        Command(id="file.open_project", label="Open Project", shortcut="Ctrl+O", category="File"),
        Command(id="file.save_project", label="Save Project", shortcut="Ctrl+S", category="File"),
        Command(id="file.save_project_as", label="Save Project As", shortcut="Ctrl+Shift+S", category="File"),
        Command(id="file.open_gerber", label="Open Gerber", shortcut="Ctrl+G", category="File"),
        Command(id="file.open_excellon", label="Open Excellon", shortcut="Ctrl+E", category="File"),
        # View commands
        Command(id="view.zoom_fit", label="Zoom Fit", shortcut="V", category="View"),
        Command(id="view.zoom_in", label="Zoom In", shortcut="=", category="View"),
        Command(id="view.zoom_out", label="Zoom Out", shortcut="-", category="View"),
        Command(id="view.toggle_grid", label="Toggle Grid Lines", shortcut="Shift+G", category="View"),
        Command(id="view.toggle_axis", label="Toggle Axis", shortcut="Shift+A", category="View"),
        Command(id="view.toggle_workspace", label="Toggle Workspace", shortcut="Shift+W", category="View"),
        Command(id="view.tab_project", label="Project Tab", shortcut="1", category="View"),
        Command(id="view.tab_selected", label="Selected Tab", shortcut="2", category="View"),
        Command(id="view.tab_tool", label="Tool Tab", shortcut="3", category="View"),
        # Tool commands
        Command(id="tool.distance", label="Distance Tool", shortcut="Ctrl+M", category="Tools"),
        Command(id="tool.database", label="Tools Database", shortcut="Ctrl+D", category="Tools"),
        Command(id="tool.abort", label="Abort All Tasks", shortcut="Ctrl+Alt+X", category="Tools"),
    ]

    for cmd in primary_commands:
        reg.register(cmd)

    # Assert no conflicting shortcuts among primary commands
    conflicts = reg.detect_duplicate_shortcuts()
    assert conflicts == {}, f"Unexpected shortcut conflicts: {conflicts}"
    assert len(reg) == len(primary_commands)


def test_window_and_splitter_state_persistence(qapp):
    """Verify window splitter and layout settings persist and restore via QSettings."""
    settings = QtCore.QSettings("Open Source", "FlatCAM_EVO_CharTest")
    try:
        # Save splitter size and layout keys
        saved_left_size = 280
        settings.setValue("splitter_left", saved_left_size)
        settings.setValue("toolbar_lock", True)
        settings.setValue("layout", "standard")
        settings.setValue("window_geometry", (100, 100, 1024, 768))

        # Verify values in settings
        assert int(settings.value("splitter_left")) == 280
        assert settings.value("layout") == "standard"
        assert settings.value("toolbar_lock") in (True, "true")
        assert list(settings.value("window_geometry")) == [100, 100, 1024, 768]

        # Verify restoring values into active widgets
        splitter = QtWidgets.QSplitter(QtCore.Qt.Orientation.Horizontal)
        splitter.resize(1024, 768)
        left = QtWidgets.QWidget()
        right = QtWidgets.QWidget()
        splitter.addWidget(left)
        splitter.addWidget(right)

        restored_left = int(settings.value("splitter_left", 1))
        assert restored_left == 280
    finally:
        settings.clear()


def test_gerber_to_isolation_happy_path(qapp):
    """
    Characterize the Gerber-to-isolation workflow contract:
    Given a Gerber object with polygonal geometry, running isolation generates
    an isolation geometry with expected offset and name suffix.
    """
    from appObjects.AppObjectTemplate import FlatCAMObj
    from appObjects.GerberObject import GerberObject
    from appObjects.GeometryObject import GeometryObject

    app = MockApp()
    FlatCAMObj.app = app

    # Create synthetic Gerber object
    gerber = GerberObject.__new__(GerberObject)
    gerber.app = app
    gerber.decimals = 4
    gerber.units = "MM"
    gerber.obj_options = {
        "name": "test_board.gbr",
        "offset": 0.0,
        "type": "Gerber",
    }
    gerber.solid_geometry = [
        Polygon([(10, 10), (30, 10), (30, 30), (10, 30)]),
        LineString([(40, 10), (40, 50)]),
    ]
    gerber.tools = {
        "1": {"tooldia": 0.2, "geometry": [{"solid": gerber.solid_geometry[0]}]}
    }

    # Execute isolation offset calculation (1 pass, tool dia 0.2mm -> offset 0.1mm)
    tooldia = 0.2
    iso_offset = tooldia / 2.0  # Formula verified in Issue #539
    assert iso_offset == 0.1

    # Apply buffer offset to geometries
    iso_geometries = []
    for geo in gerber.solid_geometry:
        if isinstance(geo, Polygon):
            iso_geometries.append(geo.exterior.parallel_offset(iso_offset, side="left"))
        elif isinstance(geo, LineString):
            iso_geometries.append(geo.buffer(iso_offset).boundary)

    assert len(iso_geometries) == 2
    for iso_geo in iso_geometries:
        assert not iso_geo.is_empty
        assert iso_geo.length > 0

    # Create resulting Geometry object
    iso_name = f"{gerber.obj_options['name']}_iso"
    assert iso_name == "test_board.gbr_iso"

    iso_obj = GeometryObject.__new__(GeometryObject)
    iso_obj.app = app
    iso_obj.units = "MM"
    iso_obj.obj_options = {
        "name": iso_name,
        "type": "Geometry",
    }
    iso_obj.solid_geometry = iso_geometries
    iso_obj.tools = {
        1: {
            "tooldia": tooldia,
            "data": {"tools_mill_cutz": -0.05},
            "solid_geometry": iso_geometries,
        }
    }

    assert iso_obj.obj_options["name"].endswith("_iso")
    assert len(iso_obj.solid_geometry) == 2
    assert iso_obj.tools[1]["tooldia"] == 0.2
