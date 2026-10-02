"""
FlatCAM Command System.
"""

from appGUI.commands.model import Command
from appGUI.commands.registry import (
    CommandRegistry,
    DuplicateCommandIdError,
    DuplicateShortcutError,
    default_registry,
)

__all__ = [
    "Command",
    "CommandRegistry",
    "DuplicateCommandIdError",
    "DuplicateShortcutError",
    "default_registry",
]
