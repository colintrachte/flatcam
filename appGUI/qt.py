"""
Qt binding compatibility facade for FlatCAM.

Provides a unified import surface for Qt modules and aliases between PyQt6 and PySide6.
Defaults to PyQt6.
"""

import os
import sys

# Binding selection: FLATCAM_QT_BINDING environment variable or default to PyQt6
_requested_binding = os.environ.get("FLATCAM_QT_BINDING", "PyQt6").strip()

QT_BINDING = None

if _requested_binding.lower() in ("pyside6", "pyside"):
    try:
        import PySide6.QtCore as QtCore
        import PySide6.QtGui as QtGui
        import PySide6.QtWidgets as QtWidgets
        QT_BINDING = "PySide6"
    except ImportError:
        pass

if QT_BINDING is None:
    try:
        import PyQt6.QtCore as QtCore
        import PyQt6.QtGui as QtGui
        import PyQt6.QtWidgets as QtWidgets
        QT_BINDING = "PyQt6"
    except ImportError:
        try:
            import PySide6.QtCore as QtCore
            import PySide6.QtGui as QtGui
            import PySide6.QtWidgets as QtWidgets
            QT_BINDING = "PySide6"
        except ImportError as exc:
            raise ImportError("Neither PyQt6 nor PySide6 could be imported.") from exc

# Normalized Signal / Slot / Property aliases
if QT_BINDING == "PyQt6":
    Signal = QtCore.pyqtSignal
    Slot = QtCore.pyqtSlot
    Property = QtCore.pyqtProperty
else:
    Signal = QtCore.Signal
    Slot = QtCore.Slot
    Property = QtCore.Property

# Common namespace shortcut
Qt = QtCore.Qt

def get_binding() -> str:
    """Return the name of the currently active Qt binding ('PyQt6' or 'PySide6')."""
    return QT_BINDING

# Intentionally unsupported binding-specific APIs that new code should not invoke
UNSUPPORTED_APIS = (
    "sip",
    "shiboken6",
    "QtCore.pyqtSignal",
    "QtCore.pyqtSlot",
    "QtCore.pyqtProperty",
    "exec_",
)

__all__ = [
    "QtCore",
    "QtGui",
    "QtWidgets",
    "Qt",
    "Signal",
    "Slot",
    "Property",
    "QT_BINDING",
    "get_binding",
    "UNSUPPORTED_APIS",
]
