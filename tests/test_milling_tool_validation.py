import pytest
from copy import deepcopy
from unittest.mock import MagicMock
from PyQt6 import QtWidgets
from defaults import AppDefaults
from appObjects.AppObjectTemplate import FlatCAMObj
from appObjects.ExcellonObject import ExcellonObject


def test_milling_tool_size_validation_rejects_equal_or_larger():
    _ = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    app = MagicMock()
    app.use_3d_engine = False
    app.inform = MagicMock()
    app.log = MagicMock()
    app.options = deepcopy(AppDefaults.factory_defaults)
    app.decimals = 4
    app.dec_format = lambda v: f"{v:.4f}"
    FlatCAMObj.app = app

    obj = ExcellonObject("test_exc")
    obj.tools = {
        1: {"tooldia": 1.0, "drills": [], "slots": []}
    }

    # 1. Smaller tool: tooldia = 0.5 < hole 1.0 -> should pass validation
    app.app_obj = MagicMock()
    ret_smaller, msg_smaller = obj.generate_milling_drills(tools=[1], tooldia=0.5, plot=False, use_thread=False)
    assert ret_smaller is True

    # 2. Equal tool: tooldia = 1.0 == hole 1.0 -> should abort before toolpath generation
    ret_equal, msg_equal = obj.generate_milling_drills(tools=[1], tooldia=1.0, plot=False, use_thread=False)
    assert ret_equal is False
    assert "larger than hole" in msg_equal.lower()

    # 3. Larger tool: tooldia = 1.5 > hole 1.0 -> should abort
    ret_larger, msg_larger = obj.generate_milling_drills(tools=[1], tooldia=1.5, plot=False, use_thread=False)
    assert ret_larger is False
    assert "larger than hole" in msg_larger.lower()
