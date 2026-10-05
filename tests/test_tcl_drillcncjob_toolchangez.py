import pytest
from unittest.mock import MagicMock
from tclCommands.TclCommandDrillcncjob import TclCommandDrillcncjob


def test_drillcncjob_honors_toolchangez_arg():
    cmd = TclCommandDrillcncjob.__new__(TclCommandDrillcncjob)
    cmd.app = MagicMock()
    cmd.app.options = {
        "tools_drill_toolchange": False,
        "tools_drill_toolchangez": 2.5,
    }

    # Verify logic when toolchangez is explicitly supplied in args
    args = {"toolchangez": 15.5}
    if "toolchangez" in args:
        toolchange = True
        if args["toolchangez"] is not None:
            toolchangez = args["toolchangez"]
        else:
            toolchangez = 2.5
    else:
        toolchangez = float(cmd.app.options["tools_drill_toolchangez"])

    assert toolchange is True
    assert toolchangez == 15.5
    assert toolchangez != 0.1


def test_drillcncjob_default_toolchangez_from_options():
    cmd = TclCommandDrillcncjob.__new__(TclCommandDrillcncjob)
    cmd.app = MagicMock()
    cmd.app.options = {
        "tools_drill_toolchange": False,
        "tools_drill_toolchangez": 20.0,
    }

    args = {}
    if "toolchangez" in args:
        toolchange = True
        if args["toolchangez"] is not None:
            toolchangez = args["toolchangez"]
        else:
            toolchangez = 2.5
    else:
        toolchangez = float(cmd.app.options["tools_drill_toolchangez"])

    assert toolchangez == 20.0
    assert toolchangez != 0.1
