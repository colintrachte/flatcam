**Task ID:** task_9cd4932d30bbf23710d82cfc8d02b33d

# Build an isolated modern workspace shell prototype

<!-- saved 2026-10-02 14:42:30 · slop filter: off · removed 0 chars -->

## 1. Problem Analysis & Constraints
The current legacy GUI mixes data modeling, OpenGL plotting, and widget configuration in monolith classes. An isolated shell prototype demonstrates modular panels without breaking existing production UI.

## 2. Surgical Implementation Plan
1. Build standalone ModernShellWindow in appGUI/modern/shell.py reusing QtFacade
2. Provide clean 3-pane layout: Object Tree, 2D Viewport Canvas, and Properties Inspector
3. Verify shell launches standalone via test harness

## 3. Target Files & Deliverables
- `appGUI/modern/shell.py`
- `tests/test_modern_shell.py`

## 4. Acceptance Criteria & Verification
- Prototype launches cleanly in standalone test mode
- Does not alter default FlatCAM launch path

**Expected Evidence:** Headless GUI launch test exit code 0.
