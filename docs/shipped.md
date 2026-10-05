# FlatCAM Evo Beta — Shipped

Completed items moved out of `docs/roadmap.md`, in the same header/body format minus the
generated `Route`/`Effort`/`Chars` lines (see `docs/roadmap.md`'s format-convention section
— those stop mattering once a task is done). New completions should land here via
`python helper_scripts/PMT/route_tasks.py --complete "<title fragment>"`, not by hand-editing
both files.

---

## Critical Crashes

- [x] **Score 5 🥇 · Class 3 — Fix crash milling drill slots (Issue #619)**
      Zero-length slots crashed the app during drill-slot milling. Fixed 2026-06-19: added
      a zero-length slot guard in `process_slot_as_drills()`.

  **Implement:** `appPlugins/ToolDrilling.py`

- [x] **Score 5 🥇 · Class 2 — Fix corner-marker crash on toggle in Gerber folder (Issue #500)**
      Toggling corner markers in a Gerber folder crashed the app. Fixed 2026-06-19:
      disconnect signals before `clear_ui` in `ToolFiducials.set_tool_ui()`.

  **Implement:** `appPlugins/ToolFiducials.py`

- [x] **Score 5 🥇 · Class 2 — Fix Gerber editor delete-aperture and polygonize crashes (Issue #529)**
      The Delete Aperture button did nothing, and Polygonize crashed the editor. Fixed
      2026-06-19: corrected the delete handler (#529a) and guarded non-Polygon solids in
      polygonize (#529b).

  **Implement:** `appEditors/appGerberEditor.py`

---

## Major PCB Workflow Bugs

- [x] **Score 3 🥈 · Class 2 — Fix KiCad v7 octagonal pad rendering (Issue #687)**
      KiCad v7 octagonal pads rendered distorted. Fixed 2026-06-19:
      `ApertureMacro.default2zero(4, mods)` → `default2zero(6, mods)`.

  **Implement:** `camlib.py`

- [x] **Score 5 🥇 · Class 2 — Stop rejecting valid RS-274-X Gerber files (Issue #688)**
      Valid Gerber files were rejected as "probably not a Gerber file". Fixed 2026-06-19:
      relaxed the rejection condition to only fail when `buff_length == 0 AND area == 0`.

  **Implement:** `appParsers/ParseGerber.py`

- [x] **Score 5 🥇 · Class 2 — Fix NCC "no NCC Geometry" errors (Issue #605 / #505)**
      Fixed 2026-06-19: guarded `isinstance(solid_geometry, list)` before calling
      `.buffer(0)` in the NCC tool.

  **Implement:** `appPlugins/ToolNCC.py`

- [x] **Score 5 🥇 · Class 3 — Fix tool moving XY before lifting to safe Z mid-job (Issue #604)**
      The tool moved in XY before lifting to safe Z during exclusion-zone traversal — a
      crash-into-copper risk. Fixed 2026-06-19: swapped the order in `camlib.py`'s
      exclusion-zone traversal to lift Z at the current position first, then rapid XY.

  **Implement:** `camlib.py`

- [x] **Score 3 🥈 · Class 2 — Fix milling target combo box defaulting to first file (Issue #526)**
      The milling target combo box defaulted to the first file instead of the selected
      object. Fixed 2026-06-19: wrapped `target_radio.set_value` in `blockSignals` in
      `ToolMilling.set_tool_ui()`.

  **Implement:** `appPlugins/ToolMilling.py`

- [x] **Score 3 🥈 · Class 2 — Fix Extract Plugin source selector jumping to wrong object (Issue #528)**
      Fixed 2026-06-19: added an `if obj and obj.kind == 'gerber':` guard in
      `ToolExtract.set_tool_ui()`.

  **Implement:** `appPlugins/ToolExtract.py`

- [x] **Score 3 🥈 · Class 2 — Fix TclCommandMillDrills tool-list string parsing (Issue #561)**
      Fixed 2026-06-19: replaced the decrement counter with a `found_dias` set; also fixed
      the docstring example.

  **Implement:** `tclCommands/TclCommandMillDrills.py`

---

## Upstream PRs Applied

- [x] **Score 3 🥈 · Class 2 — Apply two items from PR #355 (partial)**
      `int()` cast around `IndexToNode()` for NumPy 2.x compatibility (fixed 2026-06-19),
      plus `tclCommands/__init__.py` importlib modernization (already done in a prior
      session).

  **Implement:** `camlib.py` · `tclCommands/__init__.py`

---

## Quality of Life

- [x] **Score 1 🥉 · Class 1 — Add default preprocessor setting for Excellon jobs (Issue #549)**
      No default preprocessor was set for Excellon jobs in Preferences. Fixed 2026-06-19:
      call `set_value` after `addItems` in `ToolsDrillPrefGroupUI.py`.

  **Implement:** `appGUI/preferences/tools/ToolsDrillPrefGroupUI.py`

- [x] **Score 1 🥉 · Class 1 — Confirm units display case is correct (Issue #405)**
      Reported units displayed as "5.4MM" instead of "5.4 mm". Already fixed: all
      preprocessors call `.lower()` on the units string.

  **Context:** `preprocessors/default.py`

- [x] **Score 1 🥉 · Class 1 — Add conda environment.yml (Issue #684)**
      No conda `environment.yml` existed for conda users. Fixed 2026-06-19: created
      `environment.yml` with conda-forge packages including GDAL.

  **Write:** `environment.yml`

---

## Legacy fixes (pre-tracking)

Fixes recorded before this roadmap/shipped convention existed. Carried over as-is from the
old `TODO.md` "Previously Fixed" table rather than reformatted — several bundle multiple
unrelated changes under one date and don't resolve to a clean single file list.

| When | What |
|---|---|
| 2026-06-19 | #619: zero-length slot crash in `ToolDrilling.process_slot_as_drills()` |
| 2026-06-19 | #500: ToolFiducials signals-before-clear_ui crash |
| 2026-06-19 | #529: Gerber editor delete handler + polygonize non-Polygon crash |
| 2026-06-19 | #687: `ApertureMacro.default2zero(4)` → `default2zero(6)` (octagonal pads) |
| 2026-06-19 | #688: Gerber parser over-rejection of region-only files |
| 2026-06-19 | #605/#505: NCC `list.buffer(0)` AttributeError |
| 2026-06-19 | #604: XY rapid before Z-lift in exclusion zone traversal |
| 2026-06-19 | #526: ToolMilling target combo wipe-on-open |
| 2026-06-19 | #528: ToolExtract selector ignores non-Gerber active objects |
| 2026-06-19 | #561: TclCommandMillDrills docstring + counter logic |
| 2026-06-19 | #549: Excellon preprocessor preference set_value |
| 2026-06-19 | PR #355: `int()` cast around `IndexToNode()` for NumPy 2.x |
| 2026-06-19 | #684: `environment.yml` created for conda users |
| 2026-06-19 | #405: confirmed already fixed (`.lower()` on units in all preprocessors) |
| 2026-06-17 | Misspellings fixed across 14 files (`toogle`, `curent`, `overriden`, `rectange`, `lenghtx`/`lenghty`, etc.) |
| 2026-06-17 | Default G-code save extension changed from `.nc` to `.gcode` |
| 2026-06-17 | Legacy project blocking dialog removed; replaced with non-blocking status-bar warning |
| 2026-06-14 | `FCLabel` startup crash: `QtCore.Signal` → `pyqtSignal` |
| 2026-06-14 | JSON project save crash on `inf`/`nan` float values (`appHandlers/appIO.py`) |
| 2026-06-14 | Panelize while-loop underflow (columns/rows reaching 0 under constrain mode) |
| 2026-06-14 | `SourceFileLoader.load_module()` → `importlib.util` in `appPreProcessor.py` |
| 2026-06-14 | `requirements.txt` cleaned: vispy pinned `<0.17`, `ortools>=9.0`, `six` removed, GDAL noted |
| Before fork | Tool-delete crash (8.994), Shapely 2.x API, NumPy deprecations, thread-safety, GRBL_11 G21/G90/G94 |

- [x] **Score 5 🥇 · Class 3 — Fix isolation tool path offset inconsistency (Issue #539)**
  **ID:** task_f5e91baa4d595421cd39536f136299ed
  **Status:** Shipped
  **Outcome:** Isolation and rest-machining paths calculate the same tool offset.
  **Acceptance:** All four isolation divisors use `2.0`, with no contradictory offset formula remaining.
  **Expected evidence:** Focused test results plus a reviewed live test-cut comparison showing no regression.
      `ToolIsolation` uses a `2.0000001` divisor in its iso_offset formula while the
      rest-machining path uses `2.0`. Change all four occurrences to `2.0` so both paths
      agree. Deliberately deferred until now — subtle, affects cut quality, needs a live
      test cut to confirm no regression before merging.

  **Implement:** `appPlugins/ToolIsolation.py`
  **Context:** `camlib.py`

- [x] **Score 3 🥈 · Class 3 — Investigate cutout multi-depth wrong output (Issue #591)**
  **ID:** task_8a6ef86f7a8cdf74b07bdec9c2b31843
  **Status:** Shipped
  **Outcome:** Issue #591 has a reproducible failing case or a documented not-a-bug conclusion.
  **Acceptance:** A representative multi-depth cutout is traced through every depth pass before any code change is made.
  **Expected evidence:** Reproduction inputs, generated output, and pass-by-pass findings or a not-a-bug report.
      Reproduce the reported bad multi-depth cutout output. The `while depth > z_cut:` loop
      in the cutout path looks correct on inspection (exits when depth equals z_cut) — this
      may be a user config issue rather than a code bug. Get a real reproduction case before
      touching the code; if no repro surfaces, close as not-a-bug.

  **Implement:** `appPlugins/ToolCutOut.py`
  **Context:** `camlib.py`

- [x] **Score 3 🥈 · Class 2 — Fix aperture size edit blocked by DIM parameters (Issue #682)**
  **ID:** task_87ac772ada9a38981c4de0a3191b27c2
  **Status:** Shipped
  **Outcome:** Gerber apertures with DIM parameters can be edited immediately after initialization.
  **Acceptance:** Initializing the editor applies the current aperture-type index and enables the expected size controls.
  **Expected evidence:** A focused regression test or recorded UI reproduction showing DIM and non-DIM apertures remain editable.
      In the Gerber editor, aperture editing is blocked whenever the aperture has DIM
      parameters, because `on_aptype_changed` isn't called with the current index on init.
      Fix the init path so DIM-parameter apertures are editable like any other.

  **Implement:** `appEditors/appGerberEditor.py`

- [x] **Score 5 🥇 · Class 3 — Add tool size validation against hole size (PR #346)**
  **ID:** task_b1286161de477ab025586fd98edd603d
  **Status:** Shipped
  **Outcome:** Drilling cannot silently generate invalid milling output when the tool is not smaller than the hole.
  **Acceptance:** Tool diameter equal to or greater than hole diameter produces a clear warning or abort before toolpath generation.
  **Expected evidence:** Regression results covering smaller, equal, and larger tool diameters, plus reviewed generated output.
      Milling currently proceeds silently when the tool diameter equals the hole size,
      producing bad output with no warning. Add a check that warns or aborts when tool
      diameter >= hole size. Safety fix — author: Mike Evans.

  **Implement:** `appPlugins/ToolDrilling.py`
  **Context:** `appDatabase.py`

- [x] **Score 3 🥈 · Class 2 — Merge drilling tools when not all found in DB (PR #345)**
  **ID:** task_6256ed686f9131aa52ce69d8d3b052cb
  **Status:** Shipped
  **Outcome:** Excellon tools resolving to one tool-database entry are represented by one merged tool.
  **Acceptance:** A multi-tool input mapped to the same database record creates no phantom duplicate tools.
  **Expected evidence:** Focused regression output showing the source-to-database mapping and final merged tool list.
      When multiple Excellon tools map to one tool-DB entry, the app currently creates
      phantom duplicate tools instead of merging them. Merge tools that resolve to the same
      DB entry. Author: Andrei Besfamilny.

  **Implement:** `appPlugins/ToolDrilling.py`
  **Context:** `appDatabase.py`

- [x] **Score 3 🥈 · Class 2 — Better slot-to-drill distribution + TCL parity (PR #351)**
  **ID:** task_8de7d192de2c690a42325626b40fae65
  **Status:** Shipped
  **Outcome:** Slot drill points are evenly distributed and the TCL command matches the UI behavior.
  **Acceptance:** UI and `drillcncjob` produce equivalent slot points without duplicating the shipped Issue #619 fix.
  **Expected evidence:** Comparative UI/TCL output for representative slots and a duplication review against the existing fix.
      Distribute slot drill points evenly along slot length instead of the current
      distribution, and make the `drillcncjob` TCL command match the UI's slot-handling
      behavior. Also partially overlaps the now-shipped #619 fix — check for duplication
      before applying. Author: phdussud.

  **Implement:** `appPlugins/ToolDrilling.py` · `tclCommands/TclCommandDrillcncjob.py`

- [x] **Score 1 🥉 · Class 2 — Compare nearest-neighbor drill path optimization (PR #352)**
  **ID:** task_197ddc76bc3d5e49f9bd164690d8e744
  **Status:** Shipped
  **Outcome:** The fork has an evidence-based decision on whether PR #352 improves its existing optimizer.
  **Acceptance:** Both algorithms are run on the same representative jobs and compared for path length and runtime.
  **Expected evidence:** A reproducible comparison table and a keep/reject recommendation tied to the measurements.
      PR claims ~75% traverse-distance reduction on its examples. This fork already runs an
      OR-Tools-based optimizer in `camlib.py` (`RoutingIndexManager`/`IndexToNode`) — compare
      both algorithms on a real job before deciding whether this PR adds anything. Author:
      Ben Buxton.

  **Context:** `camlib.py`

- [x] **Score 1 🥉 · Class 1 — Support opening multiple files per format in one dialog (PR #127)**
  **ID:** task_faba00ba3ceb96bb4c50927a90e787f0
  **Status:** Shipped
  **Outcome:** Every relevant open dialog supports multiple files, or PR #127 is documented as obsolete.
  **Acceptance:** Gerber, Excellon, G-Code, and HPGL2 dialog behavior is verified before applying any remaining change.
  **Expected evidence:** UI verification results by format and, if needed, a focused regression test for the missing case.
      QoL: currently files must be opened one at a time in some dialogs. Note the Gerber/
      Excellon/G-Code/HPGL2 open dialogs already call `getOpenFileNames` (plural) in
      `appIO.py` — confirm whether this PR still adds anything before applying. Author:
      Travers Carter.

  **Implement:** `appHandlers/appIO.py`

- [x] **Score 3 🥈 · Class 2 — Fix SVG export missing inner isolation passes (Issue #609)**
  **ID:** task_ce1a0b28ecc8fd949b8c0d50ee89dc18
  **Status:** Shipped
  **Outcome:** SVG export preserves every geometry pass from a multi-pass isolation job.
  **Acceptance:** Exporting a two-pass isolation job includes both inner and outer passes in the SVG.
  **Expected evidence:** A regression test and inspected SVG output containing geometry for every pass.
      Running a 2-pass isolation job and exporting SVG only emits the outermost pass; inner
      passes are missing from the export. Fix `export_svg` so every pass is included.

  **Implement:** `camlib.py`
  **Context:** `appObjects/CNCJobObject.py` · `tclCommands/TclCommandExportSVG.py`

- [x] **Score 1 🥉 · Class 1 — Fix Excellon editor diameter change one-click lag (Issue #530)**
  **ID:** task_82180ff7cc3cf5271b122c66d50900be
  **Status:** Shipped
  **Outcome:** A tool-diameter edit takes effect on the same interaction that changes the value.
  **Acceptance:** The first spinbox change updates the selected tool without requiring a second click.
  **Expected evidence:** A focused signal/slot regression test or recorded UI reproduction before and after the fix.
      Changing a tool's diameter in the Excellon editor takes effect one click late —
      off-by-one in the diameter spinbox's signal/slot wiring. Fix the wiring so the change
      applies immediately.

  **Implement:** `appEditors/appExcEditor.py`

- [x] **Score 1 🥉 · Class 1 — Recognize EasyEDA non-standard .DRL files (Issue #504)**
  **ID:** task_d78410567ec58ee597689476bcc9cb44
  **Status:** Shipped
  **Outcome:** EasyEDA's non-standard `.DRL` variant is recognized and parsed as Excellon input.
  **Acceptance:** A representative EasyEDA file imports successfully without weakening detection for standard Excellon files.
  **Expected evidence:** Parser tests covering the EasyEDA sample, a standard sample, and a non-Excellon rejection case.
      EasyEDA exports Excellon `.DRL` files with a non-standard header, so they're currently
      treated as non-Gerber/rejected. Add header detection for the EasyEDA variant to the
      Excellon parser.

  **Implement:** `appParsers/ParseExcellon.py`

- [x] **Score 1 🥉 · Class 1 — Verify drillcncjob toolchange Z is not hardcoded (Issue #413)**
  **ID:** task_6c522aaf52cc0bb85ef2bf0b2a9bcb3e
  **Status:** Shipped
  **Outcome:** `drillcncjob` demonstrably honors a non-default toolchange Z value.
  **Acceptance:** A live TCL run emits the configured non-default value, or a reproducible defect is isolated before fixing it.
  **Expected evidence:** The TCL invocation, configuration value, and resulting G-code or failure trace.
      Reported: toolchange Z height hardcoded at 0.1 in the `drillcncjob` TCL command.
      Inspection found no hardcoded 0.1 — `toolchangez` already reads from args or
      `options["tools_drill_toolchangez"]`. Confirm with a live TCL run using a non-default
      toolchangez value; likely already fixed or never a real bug, close if confirmed.

  **Implement:** `tclCommands/TclCommandDrillcncjob.py`

- [x] **Score 3 🥈 · Class 1 — Build a distributable Windows installer (cx_Freeze + Inno Setup)**
  **ID:** task_6072e47f1ac62032229350a5a54e1a1d
  **Status:** Shipped
  **Outcome:** FlatCAM can be installed and launched on Windows without a source checkout or development environment.
  **Acceptance:** The installer bundles dynamic preprocessors and required native libraries, installs cleanly, and launches the app.
  **Expected evidence:** Successful cx_Freeze and Inno Setup logs plus a clean-machine install, launch, and basic workflow smoke test.
      Package the app as a distributable Windows installer. Runtime detection hooks
      (`sys.frozen`, `languages_dir_cx_freeze`) already exist in the codebase; a template
      `setup_cx.py` and `flatcam.iss` are documented in `INSTALLER.md` but not yet written.
      Key gotchas to handle: the VisPy private import in `appGUI/VisPyPatches.py`, the
      preprocessors dynamic-load path, and bundling the OR-Tools native DLLs.

  **Write:** `setup_cx.py` · `flatcam.iss`
  **Context:** `INSTALLER.md` · `appGUI/VisPyPatches.py` · `appTranslation.py`

- [x] **Score 3 🥈 · Class 2 — Verify NCC settings default-loading (Issue #696)**
  **ID:** task_267629775c552133ebef73dd39b9e40a
  **Status:** Shipped
  **Outcome:** NCC settings persist across reopen, or the remaining default-loading defect is reproduced precisely.
  **Acceptance:** A fresh project exercises save, close, and reopen with non-default NCC settings before any fix is attempted.
  **Expected evidence:** The test settings and before/after reopen values, with a failure trace if they differ.
      NCC milling settings reportedly revert to wrong defaults on re-open. A Jan 2024
      changelog entry mentions NCC fixes — spot-check the current default-loading code
      against a fresh reopen before assuming this is still broken.

  **Implement:** `appPlugins/ToolNCC.py`

- [x] **Score 1 🥉 · Class 3 — Verify check_zcut() None-return crash is fixed (Issue #567)**
  **ID:** task_fb8d095fc9cbbfed2d742bad7aee01d9
  **Status:** Shipped
  **Outcome:** `check_zcut()` is proven to return a safe value for `zcut=0` on every reachable branch.
  **Acceptance:** The reported arithmetic crash cannot be reproduced, or a failing branch is isolated before changing Z-depth logic.
  **Expected evidence:** Focused branch-coverage results and the returned values or captured failure trace.
      Reported: `check_zcut()` could return `None`, crashing on arithmetic. Current code
      (around `camlib.py:3260`) appears to return a value on every branch. Test with
      `zcut=0` to confirm; if genuinely still reachable, the fix is Class 3 (Z-depth safety
      logic).

  **Implement:** `camlib.py`

- [x] **Score 3 🥈 · Class 3 — Verify 1mm cutout gaps not generated (Issue #532)**
  **ID:** task_6db1fe52113860ecada7cbdaf6cbcf09
  **Status:** Shipped
  **Outcome:** A 1 mm cutout-gap job produces the requested gaps, or the failing configuration is isolated.
  **Acceptance:** Representative 1 mm gap configurations are generated and visually inspected before cut-geometry code changes.
  **Expected evidence:** Input settings and inspected geometry/G-code showing correct gaps or the reproducible omission.
      Reported: cutout gaps aren't generated in some configurations. Check `ToolCutOut`'s
      gap-generation logic against a real 1mm-gap job before assuming this is still broken
      — a fix here directly affects cut geometry.

  **Implement:** `appPlugins/ToolCutOut.py`

- [x] **Score 1 🥉 · Class 1 — Verify pikepdf 10.8.0 API compatibility**
  **ID:** task_3cba42b3da5e480ca1058cd79e2868d2
  **Status:** Shipped
  **Outcome:** Multi-layer PDF import is verified against pikepdf 10.8.0 or its incompatibility is isolated.
  **Acceptance:** A representative multi-layer PDF imports with the expected layers and geometry under pikepdf 10.8.0.
  **Expected evidence:** Dependency version, import output, and layer/geometry verification or the captured API failure.
      `requirements.txt` pins `pikepdf>=2.0`; pikepdf 10.x has changed some APIs since then.
      Test PDF import (`ToolPDF`) against a real multi-layer PDF before assuming it still
      works.

  **Implement:** `appPlugins/ToolPDF.py`
  **Context:** `requirements.txt`

- [x] **Score 3 🥈 · Class 1 — Add a Qt binding compatibility facade**
  **ID:** task_de4d4de89612656a6930c5994ad96e64
  **Status:** Shipped
  **Outcome:** New frontend code depends on one local Qt import surface capable of representing PyQt6 and PySide6 naming differences.
  **Acceptance:** The facade exports the Qt modules and Signal/Slot/Property aliases used by new code, defaults to PyQt6, reports its selected binding, and has import-level tests.
  **Expected evidence:** Focused tests under the installed PyQt6 runtime and a documented list of intentionally unsupported binding-specific APIs.
  **Execution size:** Small
  **Uncertainty:** Low
      Do not bulk-rewrite existing imports or claim PySide6 runtime compatibility in this task.

  **Write:** `appGUI/qt.py` · `tests/test_qt_facade.py`
  **Context:** `requirements.txt` · `appGUI/VisPyPatches.py`

- [x] **Score 5 🥇 · Class 1 — Define semantic frontend design tokens**
  **ID:** task_ea28c14f724cd108db7059b84d99670d
  **Status:** Shipped
  **Outcome:** Light and dark interfaces share one typed vocabulary for color, typography, spacing, radius, density, focus, warning, and destructive states.
  **Acceptance:** Tokens contain no feature-specific names, both themes satisfy documented contrast targets, and a unit test rejects missing or asymmetric token keys.
  **Expected evidence:** Token-schema tests and generated light/dark token tables reviewed without launching the application.
  **Execution size:** Small
  **Uncertainty:** Low
      This task defines values and a stable access API only. It must not restyle existing
      screens or add another third-party theme package.

  **Write:** `appGUI/design/__init__.py` · `appGUI/design/tokens.py` · `tests/test_design_tokens.py`
  **Context:** `defaults.py` · `research/frontend-stack-recommendation-2026-07-18.md`

- [x] **Score 3 🥈 · Class 1 — Build a deterministic UI icon inventory**
  **ID:** task_9aef5cd32aa57a64f916edff3776e1ce
  **Status:** Shipped
  **Outcome:** Maintainers can identify duplicate, unused, missing, raster-only, and dark-theme-specific icons before replacing the icon set.
  **Acceptance:** A read-only script scans Python resource references and both resource directories, emits stable JSON and Markdown summaries, and distinguishes dynamic references it cannot resolve.
  **Expected evidence:** Script tests using a temporary fixture plus a generated inventory committed under `docs/frontend/`.
  **Execution size:** Small
  **Uncertainty:** Low
      Inventory only; do not delete, rename, redraw, or relicense assets.

  **Write:** `helper_scripts/audit_ui_icons.py` · `tests/test_audit_ui_icons.py` · `docs/frontend/icon-inventory.md` · `docs/frontend/icon-inventory.json`
  **Context:** `assets/resources/app.svg`

- [x] **Score 5 🥇 · Class 2 — Add a central application command registry**
  **ID:** task_ad0548bbf75746bc41d7d2090f5f4eac
  **Status:** Shipped
  **Outcome:** Menus, toolbars, shortcuts, context menus, and future command search can consume one toolkit-aware command definition instead of creating disconnected actions.
  **Acceptance:** The registry supports stable IDs, translated labels, icons, shortcuts, checked/enabled predicates, handlers, and duplicate-ID/shortcut detection without importing `MainGUI`.
  **Expected evidence:** Unit tests for registration, state refresh, duplicate rejection, and QAction binding.
  **Execution size:** Small
  **Uncertainty:** Low
      Build the registry and its tests only. Do not migrate legacy actions in this task.

  **Write:** `appGUI/commands/__init__.py` · `appGUI/commands/model.py` · `appGUI/commands/registry.py` · `tests/test_command_registry.py`
  **Context:** `appGUI/qt.py` · `research/frontend-stack-recommendation-2026-07-18.md`

- [x] **Score 5 🥇 · Class 1 — Build the first reusable frontend component primitives**
  **ID:** task_a1d96649d5aedf84e2b5f7ac845fb32b
  **Status:** Shipped
  **Outcome:** New screens use a small consistent set of token-backed section, button, field-row, empty-state, and status-badge components.
  **Acceptance:** Components expose accessible names and focus behavior, support compact and comfortable density, render in both themes, and contain no CAM workflow logic.
  **Expected evidence:** Component tests plus a standalone gallery showing all states in light and dark themes.
  **Execution size:** Medium
  **Uncertainty:** Low
      Use standard Qt widgets through the local facade. Do not modify `GUIElements.py` or
      silently replace legacy controls.

  **Write:** `appGUI/design/components.py` · `appGUI/design/gallery.py` · `tests/test_design_components.py`
  **Context:** `appGUI/design/tokens.py` · `appGUI/qt.py` · `research/frontend-stack-recommendation-2026-07-18.md`

- [x] **Score 5 🥇 · Class 2 — Capture the frontend behavior baseline**
  **ID:** task_02fc0274af544b5e8f8740411ab1b346
  **Status:** Shipped
  **Outcome:** Existing commands, shortcuts, window-state persistence, and the Gerber-to-isolation happy path have executable characterization coverage before UI relocation begins.
  **Acceptance:** Tests assert stable command IDs or labels, shortcut uniqueness, saved splitter/tab state, and the inputs and resulting project objects for one isolation run without asserting pixel layout.
  **Expected evidence:** Focused Qt test results plus a short manifest mapping each protected behavior to its test.
  **Execution size:** Medium
  **Uncertainty:** Medium — legacy construction may require a lightweight application fixture rather than a full startup.
      Preserve behavior, not implementation details. Do not change CAM algorithms or bless
      accidental visual geometry as a permanent contract. Where a full main-window fixture is
      impractical, capture the smallest observable contract and document the remaining gap.

  **Write:** `tests/test_frontend_characterization.py` · `docs/frontend/behavior-baseline.md`
  **Context:** `appGUI/MainGUI.py` · `appMain.py` · `tests/test_gcode_editor_lifecycle.py`
