**Task ID:** task_b2a51ae161917cc9b7549e98560500f7

# Extract window layout persistence into a service

<!-- saved 2026-10-02 14:42:30 · slop filter: off · removed 0 chars -->

## 1. Problem Analysis & Constraints
Window geometry, splitter positions, and dock states are currently directly serialized inside appMain.py (FlatCAMApp), creating high coupling between application lifecycle and GUI persistence.

## 2. Surgical Implementation Plan
1. Create LayoutPersistenceService in appGUI/preferences/PreferencesUIManager.py
2. Move save_window_state() and restore_window_state() into the service
3. Retain identical QSettings keys so existing user layouts load without migration issues
4. Add automated test verifying geometry save/restore round-trip

## 3. Target Files & Deliverables
- `appGUI/preferences/PreferencesUIManager.py`
- `appMain.py`
- `tests/test_layout_persistence.py`

## 4. Acceptance Criteria & Verification
- Window layout serializes and restores cleanly across sessions
- Zero QSettings key drift

**Expected Evidence:** Automated round-trip test in pytest.
