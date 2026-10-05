**Task ID:** task_777c9c9f7c611234d664fbb31329a8be

# Migrate file and project actions to the command registry

<!-- saved 2026-10-02 14:42:30 · slop filter: off · removed 0 chars -->

## 1. Problem Analysis & Constraints
File menu actions (Open Gerber, Open Excellon, Save Project) are wired via manual signal connections scattered across FlatCAMApp, hindering headless automation and shortcut customization.

## 2. Surgical Implementation Plan
1. Register file actions in CommandRegistry (id, label, icon, shortcut, execute handler)
2. Rewire appMain.py menus and toolbars to consume registered commands
3. Verify all open/save dialogs trigger properly through registry dispatch

## 3. Target Files & Deliverables
- `appMain.py`
- `appHandlers/appIO.py`
- `tests/test_command_registry.py`

## 4. Acceptance Criteria & Verification
- File actions execute identically whether triggered via menu, shortcut, or registry dispatch
- pytest tests/test_command_registry.py passes

**Expected Evidence:** Passing command registry test suite.
