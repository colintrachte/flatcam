**Task ID:** task_4b78493aceb484a7f5fca8f1b8fd9bb3

# Run a PySide6 compatibility and packaging spike

<!-- saved 2026-10-02 14:42:30 · slop filter: off · removed 0 chars -->

## 1. Problem Analysis & Constraints
To prepare for long-term Qt6 support, an automated spike must audit all imports, signals, and QOpenGLWidget bindings against PySide6 without forcing immediate migration.

## 2. Surgical Implementation Plan
1. Create research/pyside6_compatibility_report.py auditing codebase imports and API incompatibilities
2. Test loading core non-GUI geometry modules (camlib.py) under PySide6 environment
3. Generate actionable gap report

## 3. Target Files & Deliverables
- `research/pyside6_compatibility_report.py`
- `docs/research/pyside6_spike_results.md`

## 4. Acceptance Criteria & Verification
- Audit script enumerates all incompatible PyQt5 API calls with line numbers
- Report identifies required shim adjustments in QtFacade

**Expected Evidence:** Completed report artifact in repository docs.
