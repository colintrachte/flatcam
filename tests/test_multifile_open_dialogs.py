import pytest
from unittest.mock import MagicMock
from PyQt6 import QtWidgets, QtCore
from appHandlers.appIO import appIO


class MockApp:
    def __init__(self):
        self.last_op_gerber_filter = ''
        self.last_op_excellon_filter = ''
        self.last_op_gcode_filter = ''
        self.last_op_hpgl2_filter = ''
        self.last_op_svg_filter = ''
        self.last_op_dxf_filter = ''
        self.used_time = 0.0
        self.log = type('Log', (), {
            'warning': lambda *a: None,
            'debug': lambda *a: None,
            'error': lambda *a: None,
            'info': lambda *a: None
        })()
        self.inform = type('Inform', (), {'emit': lambda *a: None})()
        self.worker_task = type('WorkerTask', (), {'emit': MagicMock()})()

    def get_last_folder(self):
        return ''


@pytest.mark.parametrize("source", [r"C:\folder name\layer.gbr", "/folder name/layer.gbr", r"mixed/dir\layer.gbr"])
def test_gerber_display_name_accepts_both_path_styles(monkeypatch, source):
    io = MagicMock()
    monkeypatch.setattr("appHandlers.appIO.os.path.exists", lambda path: True)
    appIO.open_gerber(io, source)
    assert io.app.app_obj.new_object.call_args.args[1] == "layer.gbr"
    appIO.open_gerber(io, source, outname="top")
    assert io.app.app_obj.new_object.call_args.args[1] == "top"


def test_gerber_multi_file_open(monkeypatch):
    app = MockApp()
    app_io = appIO.__new__(appIO)
    QtCore.QObject.__init__(app_io)
    app_io.app = app
    app_io.log = app.log
    app_io.inform = app.inform
    app_io.worker_task = app.worker_task
    app_io.open_gerber = MagicMock()

    files = ['board_top.gbr', 'board_bot.gbr', 'board_silk.gbr']
    monkeypatch.setattr(QtWidgets.QFileDialog, 'getOpenFileNames', lambda *args, **kwargs: (files, 'All Files (*.*)'))

    app_io.on_file_open_gerber()

    # Verify worker_task was emitted for every file in the selection
    assert app.worker_task.emit.call_count == 3
    emitted_files = [call[0][0]['params'][0] for call in app.worker_task.emit.call_args_list]
    assert emitted_files == files


def test_excellon_multi_file_open(monkeypatch):
    app = MockApp()
    app_io = appIO.__new__(appIO)
    QtCore.QObject.__init__(app_io)
    app_io.app = app
    app_io.log = app.log
    app_io.inform = app.inform
    app_io.worker_task = app.worker_task
    app_io.open_excellon = MagicMock()

    files = ['drill_plated.drl', 'drill_nonplated.drl']
    monkeypatch.setattr(QtWidgets.QFileDialog, 'getOpenFileNames', lambda *args, **kwargs: (files, 'All Files (*.*)'))

    app_io.on_file_open_excellon()

    assert app.worker_task.emit.call_count == 2
    emitted_files = [call[0][0]['params'][0] for call in app.worker_task.emit.call_args_list]
    assert emitted_files == files


def test_gcode_multi_file_open(monkeypatch):
    app = MockApp()
    app_io = appIO.__new__(appIO)
    QtCore.QObject.__init__(app_io)
    app_io.app = app
    app_io.log = app.log
    app_io.inform = app.inform
    app_io.worker_task = app.worker_task
    app_io.open_gcode = MagicMock()

    files = ['pass1.nc', 'pass2.nc']
    monkeypatch.setattr(QtWidgets.QFileDialog, 'getOpenFileNames', lambda *args, **kwargs: (files, 'All Files (*.*)'))

    app_io.on_file_open_gcode()

    assert app.worker_task.emit.call_count == 2
    emitted_files = [call[0][0]['params'][0] for call in app.worker_task.emit.call_args_list]
    assert emitted_files == files


def test_hpgl2_multi_file_open(monkeypatch):
    app = MockApp()
    app_io = appIO.__new__(appIO)
    QtCore.QObject.__init__(app_io)
    app_io.app = app
    app_io.log = app.log
    app_io.inform = app.inform
    app_io.worker_task = app.worker_task
    app_io.open_hpgl2 = MagicMock()

    files = ['plot1.plt', 'plot2.plt']
    monkeypatch.setattr(QtWidgets.QFileDialog, 'getOpenFileNames', lambda *args, **kwargs: (files, 'All Files (*.*)'))

    app_io.on_file_open_hpgl2()

    assert app.worker_task.emit.call_count == 2
    emitted_files = [call[0][0]['params'][0] for call in app.worker_task.emit.call_args_list]
    assert emitted_files == files
