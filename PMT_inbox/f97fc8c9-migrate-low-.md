**Task ID:** task_f97fc8c9badf8b3b4e9ba0fff15c9540

# Migrate low-risk Qt imports through the facade

<!-- saved 2026-10-02 14:42:30 · slop filter: off · removed 0 chars -->

## 1. Problem Analysis & Constraints
Direct imports of PyQt5.QtCore and QtWidgets throughout preferences and tools prevent clean upgrades to PySide6. The project already owns appGUI/QtFacade.py as an isolation boundary.

## 2. Surgical Implementation Plan
1. Audit imports in appGUI/preferences/PreferencesUIManager.py and general settings
2. Replace direct PyQt5 imports with equivalent symbols from appGUI.QtFacade
3. Run tests/test_qt_facade.py to ensure zero missing attributes or symbol drift

## 3. Target Files & Deliverables
- `appGUI/preferences/PreferencesUIManager.py`
- `appGUI/preferences/general/GeneralAPPSetGroupUI.py`
- `appGUI/QtFacade.py`

## 4. Acceptance Criteria & Verification
- Target preference modules import solely from QtFacade
- FlatCAM launches with zero import errors; pytest tests/test_qt_facade.py passes

**Expected Evidence:** Passing test suite and clean launch verification.
