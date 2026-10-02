"""
Application Command Model for FlatCAM.

Provides structured, toolkit-aware command specifications decoupled from UI layout.
"""

from dataclasses import dataclass
from typing import Callable, Optional, Any
from appGUI.qt import QtGui, QtWidgets, QtCore


@dataclass
class Command:
    """
    Specification for an application command.

    Attributes:
        id: Unique stable identifier (e.g. 'file.open_gerber', 'view.zoom_fit').
        label: Human-readable display text.
        description: Extended description or tooltip.
        category: Logical grouping (e.g. 'File', 'Edit', 'View', 'Tools').
        shortcut: Optional keyboard shortcut sequence string (e.g. 'Ctrl+O').
        icon_name: Optional icon filename or resource name (e.g. 'zoom_fit32.png').
        handler: Callable executed when the command is invoked.
        is_enabled: Optional predicate returning whether the command is active.
        is_checked: Optional predicate returning whether the command is toggled on.
        is_checkable: Whether the command acts as a toggle.
        danger_level: Safety classification ('normal', 'destructive', 'irreversible').
    """
    id: str
    label: str
    description: str = ""
    category: str = "General"
    shortcut: Optional[str] = None
    icon_name: Optional[str] = None
    handler: Optional[Callable[[], Any]] = None
    is_enabled: Optional[Callable[[], bool]] = None
    is_checked: Optional[Callable[[], bool]] = None
    is_checkable: bool = False
    danger_level: str = "normal"

    def execute(self) -> Any:
        """Execute the command handler if defined and enabled."""
        if self.is_enabled and not self.is_enabled():
            return None
        if self.handler:
            return self.handler()
        return None

    def can_execute(self) -> bool:
        """Check if command is currently executable."""
        if self.is_enabled:
            return bool(self.is_enabled())
        return True

    def is_toggled(self) -> bool:
        """Check current toggle state."""
        if self.is_checked:
            return bool(self.is_checked())
        return False
