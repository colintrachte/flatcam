"""
Central Application Command Registry for FlatCAM.

Maintains command definitions, enforces unique IDs and shortcut conflicts,
and binds commands to QActions without coupling to MainGUI.
"""

from typing import Dict, List, Optional, Set, Callable
import logging
from appGUI.commands.model import Command
from appGUI.qt import QtGui, QtWidgets, QtCore

log = logging.getLogger('base')


class DuplicateCommandIdError(ValueError):
    """Raised when registering a command with an existing ID."""
    pass


class DuplicateShortcutError(ValueError):
    """Raised when registering a command with a conflicting shortcut under strict mode."""
    pass


class CommandRegistry:
    """
    Central registry for application commands.
    """

    def __init__(self, strict_shortcuts: bool = False):
        self._commands: Dict[str, Command] = {}
        self._actions: Dict[str, List[QtGui.QAction]] = {}
        self.strict_shortcuts = strict_shortcuts

    def register(self, command: Command) -> Command:
        """
        Register a new command.

        Raises:
            DuplicateCommandIdError: if command.id is already registered.
            DuplicateShortcutError: if command.shortcut conflicts and strict_shortcuts is True.
        """
        if command.id in self._commands:
            raise DuplicateCommandIdError(f"Command ID '{command.id}' is already registered.")

        if command.shortcut:
            norm_shortcut = self.normalize_shortcut(command.shortcut)
            conflicts = [
                existing for existing in self._commands.values()
                if existing.shortcut and self.normalize_shortcut(existing.shortcut) == norm_shortcut
            ]
            if conflicts:
                msg = (f"Shortcut '{command.shortcut}' for command '{command.id}' "
                       f"conflicts with existing command '{conflicts[0].id}'.")
                if self.strict_shortcuts:
                    raise DuplicateShortcutError(msg)
                else:
                    log.warning(msg)

        self._commands[command.id] = command
        return command

    def unregister(self, command_id: str) -> Optional[Command]:
        """Remove a command from the registry."""
        return self._commands.pop(command_id, None)

    def get(self, command_id: str) -> Optional[Command]:
        """Retrieve a command by ID."""
        return self._commands.get(command_id)

    def __contains__(self, command_id: str) -> bool:
        return command_id in self._commands

    def __len__(self) -> int:
        return len(self._commands)

    def all(self) -> List[Command]:
        """Return all registered commands."""
        return list(self._commands.values())

    def by_category(self, category: str) -> List[Command]:
        """Return all commands belonging to the specified category."""
        return [cmd for cmd in self._commands.values() if cmd.category.lower() == category.lower()]

    def find(self, query: str) -> List[Command]:
        """Search commands by id, label, or description (case-insensitive)."""
        q = query.strip().lower()
        if not q:
            return []
        return [
            cmd for cmd in self._commands.values()
            if q in cmd.id.lower() or q in cmd.label.lower() or q in cmd.description.lower()
        ]

    def detect_duplicate_shortcuts(self) -> Dict[str, List[str]]:
        """Return a mapping of normalized shortcut string to list of conflicting command IDs."""
        shortcut_map: Dict[str, List[str]] = {}
        for cmd in self._commands.values():
            if cmd.shortcut:
                norm = self.normalize_shortcut(cmd.shortcut)
                shortcut_map.setdefault(norm, []).append(cmd.id)
        return {sc: ids for sc, ids in shortcut_map.items() if len(ids) > 1}

    @staticmethod
    def normalize_shortcut(shortcut: str) -> str:
        """Normalize shortcut string representation."""
        return shortcut.strip().replace(" ", "").upper()

    def create_action(
        self,
        command_id: str,
        parent: Optional[QtCore.QObject] = None,
        icon_path_resolver: Optional[Callable[[str], str]] = None
    ) -> QtGui.QAction:
        """
        Create and bind a QAction for a registered command.
        """
        cmd = self.get(command_id)
        if not cmd:
            raise KeyError(f"Cannot create action: command '{command_id}' not found.")

        _ = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

        action = QtGui.QAction(cmd.label, parent)
        if cmd.description:
            action.setToolTip(cmd.description)
            action.setStatusTip(cmd.description)

        if cmd.shortcut:
            action.setShortcut(QtGui.QKeySequence(cmd.shortcut))

        if cmd.is_checkable:
            action.setCheckable(True)

        if cmd.icon_name and icon_path_resolver:
            full_path = icon_path_resolver(cmd.icon_name)
            if full_path:
                action.setIcon(QtGui.QIcon(full_path))

        action.setEnabled(cmd.can_execute())
        if cmd.is_checkable:
            action.setChecked(cmd.is_toggled())

        if cmd.handler:
            action.triggered.connect(lambda checked=False: cmd.execute())

        self.bind_action(command_id, action)
        return action

    def bind_action(self, command_id: str, action: QtGui.QAction) -> None:
        """Track a QAction bound to a command for state updates."""
        self._actions.setdefault(command_id, []).append(action)

    def refresh_state(self) -> None:
        """Re-evaluate is_enabled and is_checked predicates across all bound actions."""
        for cmd_id, action_list in self._actions.items():
            cmd = self.get(cmd_id)
            if not cmd:
                continue
            enabled = cmd.can_execute()
            checked = cmd.is_toggled()
            for action in list(action_list):
                try:
                    action.setEnabled(enabled)
                    if cmd.is_checkable:
                        action.setChecked(checked)
                except RuntimeError:
                    action_list.remove(action)


# Global default registry
default_registry = CommandRegistry()
