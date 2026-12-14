from unittest.mock import MagicMock

import pytest
from PyQt6 import QtWidgets

from appHandlers.appIO import appIO


@pytest.mark.parametrize("source", [r"C:\folder name\layer.gbr", "/folder name/layer.gbr", r"mixed/dir\layer.gbr"])
def test_gerber_display_name_accepts_both_path_styles(monkeypatch, source):
    io = MagicMock()
    monkeypatch.setattr("appHandlers.appIO.os.path.exists", lambda path: True)
    appIO.open_gerber(io, source)
    assert io.app.app_obj.new_object.call_args.args[1] == "layer.gbr"
    appIO.open_gerber(io, source, outname="top")
    assert io.app.app_obj.new_object.call_args.args[1] == "top"


@pytest.mark.parametrize(("kind", "files"), [
    ("gerber", ["board_top.gbr", "board_bot.gbr", "board_silk.gbr"]),
    ("excellon", ["drill_plated.drl", "drill_nonplated.drl"]),
    ("gcode", ["pass1.nc", "pass2.nc"]),
    ("hpgl2", ["plot1.plt", "plot2.plt"]),
])
def test_multi_file_open(monkeypatch, kind, files):
    app = MagicMock(used_time=0.0)
    app.get_last_folder.return_value = ""
    io = appIO(app)
    monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileNames", lambda **kwargs: (files, "All Files (*.*)"))
    getattr(io, f"on_file_open_{kind}")()

    # Verify worker_task was emitted for every file in the selection.
    tasks = [call.args[0] for call in app.worker_task.emit.call_args_list]
    assert len(tasks) == len(files)
    assert [task["params"][0] for task in tasks] == files
    assert all(task["fcn"] == getattr(io, f"open_{kind}") for task in tasks)
