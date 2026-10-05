import pytest
from unittest.mock import MagicMock
from shapely import Point
from appPlugins.ToolDrilling import ToolDrilling


def test_replace_tools_merges_tools_matching_same_db_diameter():
    tool = ToolDrilling.__new__(ToolDrilling)
    tool.app = MagicMock()
    tool.build_tool_ui = MagicMock()
    tool.blockSignals = MagicMock()
    tool.excellon_obj = MagicMock()

    # Original tools:
    # Tool 1 has dia 0.8 with 2 drills
    # Tool 2 has dia 0.82 with 3 drills
    tool.excellon_tools = {
        1: {
            "tooldia": 0.8,
            "drills": [Point(0, 0), Point(1, 1)],
            "slots": [],
            "data": {},
        },
        2: {
            "tooldia": 0.82,
            "drills": [Point(2, 2), Point(3, 3), Point(4, 4)],
            "slots": [],
            "data": {},
        },
    }

    # DB tool has dia 0.8 with tolerance +- 0.05 (so both 0.8 and 0.82 match)
    tool.tools_db_dict = {
        101: {
            "tooldia": 0.8,
            "data": {
                "tool_target": "Drilling",
                "tol_min": 0.75,
                "tol_max": 0.85,
                "tools_drill_cutz": -1.5,
            }
        }
    }

    tool.replace_tools()

    # Verify merged result has only 1 tool (no phantom duplicates)
    assert len(tool.excellon_tools) == 1
    merged = tool.excellon_tools[1]
    assert merged["tooldia"] == 0.8
    # All 5 drills preserved
    assert len(merged["drills"]) == 5
