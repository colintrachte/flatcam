import pytest
from unittest.mock import MagicMock
from appEditors.appExcEditor import AppExcEditor


def test_on_tool_edit_uses_item_changed_directly():
    editor = AppExcEditor.__new__(AppExcEditor)
    editor.ui = MagicMock()
    editor.app = MagicMock()
    editor.units = "MM"
    editor.tool2tooldia = {1: 0.8}
    editor.olddia_newdia = {0.8: 0.8}
    editor.storage_dict = {0.8: MagicMock()}
    editor.storage_dict[0.8].get_objects.return_value = []
    editor.build_ui = MagicMock()
    editor.replot = MagicMock()
    editor.on_tool_delete = MagicMock()

    # Create mock item for column 1 (diameter), row 0, new value "1.2"
    item = MagicMock()
    item.column.return_value = 1
    item.row.return_value = 0
    item.text.return_value = "1.2"

    editor.on_tool_edit(item)

    # Check that tool diameter was updated to 1.2
    assert 1.2 in editor.olddia_newdia
    assert editor.on_tool_delete.called
    assert editor.on_tool_delete.call_args[1]["dia"] == 0.8


def test_on_tool_edit_ignores_non_diameter_columns():
    editor = AppExcEditor.__new__(AppExcEditor)
    editor.ui = MagicMock()
    editor.is_modified = False

    item = MagicMock()
    item.column.return_value = 0  # Column 0 is tool name/id, not diameter

    editor.on_tool_edit(item)

    # Should exit early without disconnecting signals or modifying state
    assert not editor.is_modified
    assert not editor.ui.tools_table_exc.itemChanged.disconnect.called
