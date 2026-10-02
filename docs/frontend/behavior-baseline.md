# Frontend Behavior Baseline

> Baseline characterization document for FlatCAM EVO frontend modernization.
> Governed by `task_02fc0274af544b5e8f8740411ab1b346`.

This document records observable application behaviors, primary shortcuts, window persistence contracts, and CAM generation invariants before beginning frontend refactoring, command registry migration, or workspace shell prototyping.

---

## 1. Primary Commands and Shortcuts

FlatCAM relies on keyboard shortcuts for high-frequency user actions across File, View, and Tool domains. The command registry (`appGUI/commands/registry.py`) enforces uniqueness and category grouping.

| Command ID | Label | Category | Default Shortcut | Description |
| :--- | :--- | :--- | :--- | :--- |
| `file.new_project` | New Project | File | `Ctrl+N` | Clears workspace and resets project collection |
| `file.open_project` | Open Project | File | `Ctrl+O` | Loads a saved `.FlatCAM` project archive |
| `file.save_project` | Save Project | File | `Ctrl+S` | Saves current project state to disk |
| `file.save_project_as` | Save Project As | File | `Ctrl+Shift+S` | Saves current project under a new filename |
| `file.open_gerber` | Open Gerber | File | `Ctrl+G` | Imports a RS-274X Gerber file |
| `file.open_excellon` | Open Excellon | File | `Ctrl+E` | Imports an Excellon drill file |
| `view.zoom_fit` | Zoom Fit | View | `V` | Fits canvas viewport to all loaded geometries |
| `view.zoom_in` | Zoom In | View | `=` | Zooms canvas in |
| `view.zoom_out` | Zoom Out | View | `-` | Zooms canvas out |
| `view.toggle_grid` | Toggle Grid Lines | View | `Shift+G` | Toggles canvas grid visibility |
| `view.toggle_axis` | Toggle Axis | View | `Shift+A` | Toggles canvas origin axis lines |
| `view.toggle_workspace` | Toggle Workspace | View | `Shift+W` | Toggles drawing sheet bounds overlay |
| `view.tab_project` | Project Tab | View | `1` | Switches left dock notebook to Project tab |
| `view.tab_selected` | Selected Tab | View | `2` | Switches left dock notebook to Selected tab |
| `view.tab_tool` | Tool Tab | View | `3` | Switches left dock notebook to Tool tab |
| `tool.distance` | Distance Tool | Tools | `Ctrl+M` | Activates interactive distance measurement |
| `tool.database` | Tools Database | Tools | `Ctrl+D` | Opens the cutting tools database manager |
| `tool.abort` | Abort All Tasks | Tools | `Ctrl+Alt+X` | Cancels active background worker threads |

---

## 2. Window and Splitter State Persistence

Main window geometry, splitter partitions, toolbar lock status, and layout configurations persist across sessions via Qt `QSettings`:

- **Organization / Application:** `"Open Source"`, `"FlatCAM_EVO"`
- **State Keys:**
  - `splitter_left` (int): Width in pixels of the left notebook panel splitter.
  - `toolbar_lock` (bool): Whether movable toolbars are locked to their docking bands.
  - `layout` (str): Layout mode name (e.g. `"standard"` or `"minimal"`).
  - `window_geometry` (tuple/list): Window bounds `(x, y, width, height)`.

When restoring, the application must handle absent or invalid keys gracefully, falling back to sane defaults without failing startup.

---

## 3. Gerber-to-Isolation Happy Path Invariants

The primary CAM pipeline starts from a parsed Gerber file and generates an isolation routing Geometry object:

1. **Isolation Offset Calculation:**
   $$\text{offset} = \frac{\text{tool\_diameter}}{2.0}$$
   (Preserves the fix from Issue #539: radius offset must be `tooldia / 2.0`, not `tooldia`).

2. **Geometry Generation:**
   - Exterior polygons are offset outward/left: `Polygon.exterior.parallel_offset(offset, side="left")`.
   - Linear tracks and lines are buffered: `LineString.buffer(offset).boundary`.
   - Resulting geometries are non-empty and have valid non-zero boundary lengths.

3. **Resulting Geometry Object Contract:**
   - Name format: `{source_gerber_name}_iso`.
   - `type`: `"Geometry"`.
   - `solid_geometry`: List of offset Shapely geometries.
   - `tools`: Mapping of tool index to tool dict containing `tooldia`, `data` (cut depths, feed rates), and tool `solid_geometry`.

---

## 4. Test Manifest

Executable characterization tests live in `tests/test_frontend_characterization.py`:

| Test Name | Protected Contract / Invariant | Status |
| :--- | :--- | :--- |
| `test_primary_shortcuts_uniqueness_and_registration` | Verifies uniqueness of primary shortcuts and registration in `CommandRegistry` | **PASS** |
| `test_window_and_splitter_state_persistence` | Verifies `QSettings` round-trip for splitters, toolbar lock, layout, and window geometry | **PASS** |
| `test_gerber_to_isolation_happy_path` | Verifies isolation offset formula, geometry offset generation, naming, and tool data contracts | **PASS** |
