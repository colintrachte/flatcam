import pytest
from appEditors.appGerberEditor import AppGerberEditor


def test_aptype_changed_enables_apdim_for_rectangle_and_oblong():
    from unittest.mock import MagicMock
    app = MagicMock()
    app.options = {}
    editor = AppGerberEditor.__new__(AppGerberEditor)
    editor.ui = MagicMock()

    # Index 0: Circle ('C') -> apdim should be disabled, apsize enabled
    editor.on_aptype_changed(0)
    editor.ui.apdim_entry.setDisabled.assert_called_with(True)
    editor.ui.apsize_entry.setDisabled.assert_called_with(False)

    # Index 1: Rectangle ('R') -> apdim should be enabled, apsize disabled
    editor.on_aptype_changed(1)
    editor.ui.apdim_entry.setDisabled.assert_called_with(False)
    editor.ui.apsize_entry.setDisabled.assert_called_with(True)

    # Index 2: Oblong ('O') -> apdim should be enabled, apsize disabled
    editor.on_aptype_changed(2)
    editor.ui.apdim_entry.setDisabled.assert_called_with(False)
    editor.ui.apsize_entry.setDisabled.assert_called_with(True)
