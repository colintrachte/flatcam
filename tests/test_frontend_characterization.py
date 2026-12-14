"""
Frontend Characterization Tests for FlatCAM.

Protects observable application behavior prior to frontend refactoring:
1. Command registry / shortcut uniqueness across primary actions.
2. Layout and splitter window state persistence via QSettings.
3. Gerber-to-isolation happy path input/output object generation contract.
"""

from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest
from PyQt6 import QtCore, QtGui, QtWidgets
from shapely.geometry import LineString, Polygon

from appGUI.MainGUI import MainGUI
from appObjects.GerberObject import GerberObject
from defaults import AppDefaults
from flatcam_core import AppContextFacade


@pytest.mark.parametrize(("shortcut", "expected"), [
    ("Ctrl+N", call.app.f_handlers.on_file_new_click()),
    ("Ctrl+O", call.app.f_handlers.on_file_open_project()),
    ("Ctrl+S", call.app.f_handlers.on_file_save_project()),
    ("Ctrl+Shift+S", call.app.f_handlers.on_file_save_project_as()),
    ("Ctrl+G", call.app.f_handlers.on_file_open_gerber()),
    ("Ctrl+E", call.app.f_handlers.on_file_open_excellon()),
    ("V", call.app.on_zoom_fit()),
    ("=", call.app.plotcanvas.zoom(0.5, (1, 2))),
    ("-", call.app.plotcanvas.zoom(2, (1, 2))),
    ("Shift+G", call.app.plotcanvas.on_toggle_grid_lines()),
    ("Shift+A", call.app.plotcanvas.on_toggle_axis()),
    ("Shift+W", call.app.on_workspace_toggle()),
    ("1", call.on_select_tab("project")),
    ("2", call.on_select_tab("properties")),
    ("3", call.on_select_tab("tool")),
    ("Ctrl+M", call.app.distance_tool.run()),
    ("Ctrl+D", call.app.on_tools_database()),
    ("Ctrl+Alt+X", call.app.abort_all_tasks()),
])
def test_primary_shortcuts_uniqueness_and_registration(qapp, monkeypatch, shortcut, expected):
    """Verify primary application shortcuts dispatch exactly once to the correct action."""
    window = Mock()
    window.app.call_source = "app"
    window.app.defaults = {"global_zoom_ratio": 2}
    window.app.mouse_pos = (1, 2)
    window.app.collection = SimpleNamespace(get_active=lambda: None, get_selected=list, get_names=list)
    window.plot_tab_area = SimpleNamespace(currentWidget=lambda: SimpleNamespace(objectName=lambda: "plot"))
    key = QtGui.QKeySequence(shortcut)[0]
    monkeypatch.setattr(QtWidgets.QApplication, "keyboardModifiers", key.keyboardModifiers)
    MainGUI.keyPressEvent(window, int(key.key()))
    assert window.mock_calls == [expected]


@pytest.fixture()
def window(qapp, tmp_path):
    # Exercise the real toolbars without booting the renderer, workers or file handlers.
    ui = MainGUI.__new__(MainGUI)
    QtWidgets.QMainWindow.__init__(ui)
    ui.app = SimpleNamespace(
        log=Mock(), resource_location="assets/resources", options={"global_project_at_startup": True}, defaults={}
    )
    ui.window_settings = QtCore.QSettings(str(tmp_path / "window.ini"), QtCore.QSettings.Format.IniFormat)
    ui.lock_action = QtGui.QAction(ui)
    ui.show_text_action = QtGui.QAction(ui)
    for action in (ui.lock_action, ui.show_text_action):
        action.setCheckable(True)
    ui.splitter = QtWidgets.QSplitter()
    ui.splitter.addWidget(QtWidgets.QWidget())
    ui.splitter.addWidget(QtWidgets.QWidget())
    ui.setCentralWidget(ui.splitter)
    ui._create_toolbars()
    ui.populate_toolbars()
    yield ui
    ui.deleteLater()


def test_layout_changes_preserve_actions_and_connections(window):
    action = window.geo_add_simplification_btn
    triggered = Mock()
    action.triggered.connect(triggered)
    for layout in ("compact", "minimal", "standard", "compact", "standard"):
        window.apply_toolbar_layout(layout)
        assert window.geo_edit_toolbar.isHidden() == (layout == "minimal")
        assert window.geo_edit_toolbar.actions().count(action) == 1
        assert window.toolbarfile.actions().count(window.file_open_gerber_btn) == 1
        area = QtCore.Qt.ToolBarArea
        assert window.toolBarArea(window.toolbarfile) == (
            area.LeftToolBarArea if layout == "compact" else area.TopToolBarArea
        )
    action.trigger()
    triggered.assert_called_once()


def test_layout_selector_saves_names_and_preserves_snap_settings(window, monkeypatch):
    # App reads command line options at import time.
    monkeypatch.setattr("sys.argv", ["flatcam.py"])
    from appMain import App

    app = Mock(ui=window)
    window.general_pref_form = Mock()
    window.grid_snap_btn = QtGui.QAction(window)
    window.grid_snap_btn.setCheckable(True)
    combo = window.general_pref_form.general_gui_group.layout_combo
    for index, name in ((1, "compact"), (0, "standard")):
        combo.get_value.return_value = name
        App.on_layout(app, index)
        assert window.window_settings.value("layout") == name
        assert not window.grid_snap_btn.isChecked()


def test_saved_toolbar_locations_survive_layout_changes(window):
    window.apply_toolbar_layout("compact")
    window.window_settings.setValue("layout", "compact")
    window.save_window_state()
    window.apply_toolbar_layout("standard")
    window.restore_window_state()
    assert window.toolBarArea(window.toolbarfile) == QtCore.Qt.ToolBarArea.LeftToolBarArea
    assert window.toolBarArea(window.geo_edit_toolbar) == QtCore.Qt.ToolBarArea.RightToolBarArea


@pytest.mark.parametrize("lock", [True, False])
def test_window_and_splitter_state_persistence(window, lock):
    """Verify window splitter and layout settings persist and restore via QSettings."""
    settings = window.window_settings
    settings.setValue("layout", "standard")
    window.setGeometry(100, 100, 1024, 768)
    window.splitter.resize(1024, 768)
    window.splitter.setSizes([280, 744 - window.splitter.handleWidth()])
    window.lock_action.setChecked(lock)
    window.save_window_state()
    window.setGeometry(10, 10, 800, 400)
    window.splitter.setSizes([1, 1])
    window.lock_action.setChecked(not lock)
    window.window_settings = QtCore.QSettings(settings.fileName(), QtCore.QSettings.Format.IniFormat)
    window.restore_window_state()
    assert window.geometry().getRect() == (100, 100, 1024, 768)
    assert window.lock_action.isChecked() is lock
    assert window.toolbarfile.isMovable() is not lock
    assert window.splitter.sizes()[0] == 280
    assert window.window_settings.value("layout") == "standard"
    window.app.options["global_project_at_startup"] = False
    window.restore_window_state()
    assert window.splitter.sizes()[0] == 0


def test_invalid_window_settings_fall_back(window):
    for key in ("splitter_left", "window_geometry", "saved_gui_state", "layout"):
        window.window_settings.setValue(key, "bad data")
    window.restore_window_state()
    assert window.geometry().getRect() == (100, 100, 800, 400)
    assert window.window_settings.value("layout") == "standard"
    assert window.splitter.sizes()[0] > 0


def test_gerber_to_isolation_happy_path(ctx):
    """
    Characterize the Gerber-to-isolation workflow contract:
    Given a Gerber object with polygonal geometry, running isolation generates
    an isolation geometry with expected offset and name suffix.
    """
    # Use the real parser and desktop envelope calculation, capturing only
    # registration of the resulting Geometry object in the desktop collection.
    gerber = AppContextFacade(ctx, extra_config=AppDefaults.factory_defaults).make_gerber()
    gerber.obj_options = {"name": "test_board.gbr"}
    gerber.iso_type = 2
    gerber.solid_geometry = [
        Polygon([(10, 10), (30, 10), (30, 30), (10, 30)]),
        LineString([(40, 10), (40, 50)]),
    ]
    gerber.generate_envelope = GerberObject.generate_envelope.__get__(gerber)
    created = SimpleNamespace(obj_options={})

    def new_object(kind, name, initialize, plot):
        assert kind == "geometry"
        created.obj_options["name"] = name
        assert initialize(created, gerber.app) != "fail"

    gerber.app.app_obj = SimpleNamespace(new_object=new_object)
    # One pass, tool dia 0.2mm -> offset 0.1mm (Issue #539).
    GerberObject.isolate(gerber, dia=0.2, passes=1, overlap=0, combine=True, milling_type="cv", plot=False)
    assert created.obj_options["name"] == "test_board.gbr_iso"
    assert len(created.solid_geometry) == 2
    assert all(not geo.is_empty and geo.length > 0 for geo in created.solid_geometry)
    assert min(geo.bounds[0] for geo in created.solid_geometry) == pytest.approx(9.9)
    assert created.tools[1]["tooldia"] == 0.2
    assert created.tools[1]["solid_geometry"] == created.solid_geometry
