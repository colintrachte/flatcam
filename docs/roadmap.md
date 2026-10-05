# FlatCAM Evo Beta — Roadmap

> Fork: colintrachte/flatcam (branch `mstanciu_Beta_8.995`)
> Last reviewed: 2026-07-18

Re-prioritized against this fork's own use — a solo fork-and-maintain effort, not upstream's
issue labels or milestone order. Items originate from the jpcgt/Stanciu Bitbucket tracker,
open upstream PRs worth cherry-picking, and gaps found while working the codebase; see
`docs/shipped.md` for what's already landed.

---

## Format convention

`helper_scripts/PMT/route_tasks.py` parses this file; `helper_scripts/PMT/context_pack.py` and
`helper_scripts/PMT/pack_task.py` consume the file lists you write into it. Keep new items
matching this shape:

- **Header line:** `- [ ] **Score <1-5> <medal> · Class <1-3> — <title>**`. `Class <n>`
  must appear in the header line itself, not just the body.
- **`ID:`** is permanent identity: `task_` plus 32 lowercase hexadecimal characters.
  Quest Board assigns IDs to new tasks; migrate legacy items with
  `python helper_scripts/PMT/route_tasks.py --migrate-ids` rather than inventing IDs by hand.
- **`Status:`** is one of `Draft`, `Defined`, `Ready`, `In Progress`, `Blocked`,
  `Verification`, or `Shipped`. Only unblocked `Ready` tasks enter the execution queue.
- Authored task records should state an **`Outcome:`**, one or more **`Acceptance:`**
  conditions, and **`Expected evidence:`**. They may also include rationale, execution
  size and uncertainty, execution requirements, and permanent-ID relationships such as
  **`Blocked by:`**, **`Parent:`**, **`Supersedes:`**, and **`Related:`**.
- **File-list fields** are their own line(s), starting with `  **Implement:**`,
  `  **Context:**`, `  **Write:**`, `  **Read:**`, or `  **Evidence:**`, each a `·`-separated list of
  backtick-quoted paths. Every item needs at least one such line — a routing tool with no
  file list can't route it.
- **`**Route:**`** is a generated annotation, not hand-authored — stamped by
  `route_tasks.py` per `docs/ai-harness.md` §2. Re-run the script after adding or editing
  items rather than filling it in by hand. To pin a route the script can't auto-detect,
  append ` (manual)` to the value, e.g. `**Route:** perplexity (manual)`.
- **`Context Load:`** and **`Chars:`** are likewise generated. Context Load measures
  packaging burden, not labor or duration; author `Execution size` and `Uncertainty`
  separately when those judgments matter.
- When a todo item is marked complete `[x]`, move it to `shipped.md` — do this
  mechanically via `python helper_scripts/PMT/route_tasks.py --complete "<task ID>"`
  rather than hand-editing both files.
- `route_tasks.py --check` exits non-zero if this file's `Route`/`Context Load`/`Chars`
  annotations are stale, without writing anything.

### Writing task descriptions

The prose under each header is what `pack_task.py` drops straight into the model-facing
prompt box — write it as an instruction to the model, not a spec written about the model.
Lead with an imperative verb, state what "done" looks like up front, number ordered steps,
and say plainly when you want the model to act rather than propose.

## Scoring

### Score (1–5)

5 = highest priority.

- **5** — crash, data-loss, or silently-wrong-output risk; protects Class 3 surface
- **3** — expands real capability or fixes a real workflow annoyance
- **1** — polish, or a low-confidence/deferred item

The medal glyph is mechanically derived by `route_tasks.py` from the score (≥4 → 🥇, =3 →
🥈, ≤2 → 🥉) — never hand-typed.

### Class (1–3)

This fork has no separate `REVIEW_TIERS.md` — tiers are defined here directly, since it's a
single-maintainer project:

- **Class 3** — touches G-code/toolpath generation, cut geometry, Z-depth/safety logic, or
  project save/load (data loss risk). Never unattended; author review mandatory before
  merge, plus a live test cut/job where the description calls for it.
- **Class 2** — UI/editor logic, plugin behavior, TCL commands — wrong output is visible
  and correctable, not silently baked into a job. AI may propose and stage; author approves
  before merge.
- **Class 1** — packaging, preferences, docs, parsers for cosmetic/metadata fields. AI may
  merge if tests/build pass and the change stays confined to this class.

When a change spans classes, it takes the bar of the highest class it touches.

### Context Load (generated, not hand-typed)

```
context_load = max(1, round(total_files * total_text_chars / 1000))
```

This is a context-packaging score only. It is not an estimate of implementation effort.

---

## How this roadmap is organized

Grouped by the fork-and-maintain triage categories from the old `TODO.md`: **Major PCB
Workflow Bugs** (Class 2/3 correctness) → **Upstream PRs** (cherry-pick candidates) →
**Quality of Life** (Class 1/2 polish) → **Windows Installer** (packaging) →
**Verification Needed** (confirm-before-fixing items — read first, only reclassify to a
code change once reproduced).

---

## 1. Major PCB Workflow Bugs

_Correctness bugs in the core Gerber/Excellon/G-code pipeline — highest score, since a
silent wrong-output bug here damages physical boards._

---

## 2. Upstream PRs Worth Applying

_Open PRs on the upstream tracker worth cherry-picking into this fork, re-scored against
this fork's own priorities._

---

## 3. Quality of Life

---

## 4. Windows Installer

---

## 5. Verification Needed

_These may already be fixed — confirm with a real reproduction before spending time on a
code change. Class reflects what a fix would touch if the bug is confirmed real, not the
verification step itself._

---

## 6. Frontend Modernization

_Modernize the desktop experience without changing CAM output. The execution strategy is
incremental: characterize behavior, introduce narrow seams, build one end-to-end workflow,
and compare alternative UI technologies only after the same behavior can be exercised through
stable commands and view models. A dependency is recorded only when work cannot be safely
started against an agreed interface or mock._

### 6.1 Independent foundations

### 6.2 Parallel implementation seams

- [ ] **Score 3 🥈 · Class 2 — Migrate file and project actions to the command registry**
  **ID:** task_777c9c9f7c611234d664fbb31329a8be
  **Status:** Ready
  **Outcome:** Open, import, save, save-as, close, and project-object actions are defined once while preserving their current menus, shortcuts, handlers, and enablement.
  **Acceptance:** No migrated command is constructed twice, characterization tests remain green, and legacy saved GUI state still restores without warnings.
  **Expected evidence:** Command-registry and frontend-characterization results plus an old/new action manifest showing parity.
  **Execution size:** Medium
  **Uncertainty:** Medium
      Move one action group only. Do not reorganize menus, alter labels, or introduce the
      command palette in this task.

  **Implement:** `appGUI/MainGUI.py` · `appMain.py`
  **Context:** `appGUI/commands/registry.py` · `tests/test_frontend_characterization.py`
  **Route:** claude
  **Context Load:** 2603
  **Chars:** ~650,654 text total (largest: appMain.py ~364,059) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 3 🥈 · Class 2 — Migrate view and canvas actions to the command registry**
  **ID:** task_0c5d9c3ef31067084128745b884f856e
  **Status:** Ready
  **Outcome:** Zoom, fit, replot, clear, panel visibility, grid, axis, HUD, and workspace-view actions share registry definitions without changing canvas behavior.
  **Acceptance:** Existing shortcuts and checked states remain synchronized across menu and toolbar representations, with no VisPy drawing code moved.
  **Expected evidence:** Focused command tests and a recorded UI smoke run covering every migrated checked state.
  **Execution size:** Medium
  **Uncertainty:** Medium
      Keep this independent from file/project command migration except for the shared
      registry API, so both action groups can be implemented and reviewed separately.

  **Implement:** `appGUI/MainGUI.py` · `appMain.py`
  **Context:** `appGUI/commands/registry.py` · `appGUI/PlotCanvas.py` · `tests/test_frontend_characterization.py`
  **Route:** claude
  **Context Load:** 3388
  **Chars:** ~677,657 text total (largest: appMain.py ~364,059) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 3 🥈 · Class 1 — Migrate low-risk Qt imports through the facade**
  **ID:** task_f97fc8c9badf8b3b4e9ba0fff15c9540
  **Status:** Ready
  **Outcome:** A bounded set of non-canvas GUI modules proves that the compatibility facade can replace direct PyQt6 imports mechanically.
  **Acceptance:** Only import and binding-name changes are made, public behavior is unchanged, and targeted startup/layout tests pass under PyQt6.
  **Expected evidence:** A zero-functional-diff review plus focused tests importing and instantiating each migrated module.
  **Execution size:** Small
  **Uncertainty:** Low
      Limit the batch to the named files. Do not touch VisPy canvas modules, `MainGUI.py`,
      `GUIElements.py`, plugins, preferences, or editors.

  **Implement:** `appGUI/ColumnarFlowLayout.py` · `appGUI/StartupSplash.py`
  **Context:** `appGUI/qt.py` · `tests/test_startup_diagnostics.py`
  **Route:** kimi
  **Context Load:** 181
  **Chars:** ~45,291 text total (largest: appGUI/StartupSplash.py ~29,081) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 3 🥈 · Class 2 — Extract window layout persistence into a service**
  **ID:** task_b2a51ae161917cc9b7549e98560500f7
  **Status:** Ready
  **Outcome:** Main-window geometry, dock/toolbar state, splitter sizes, and reset behavior are owned by a focused service rather than scattered QSettings calls.
  **Acceptance:** Existing settings keys remain compatible, corrupt or absent state falls back safely, and save/restore/reset are covered without launching CAM operations.
  **Expected evidence:** Service unit tests plus characterization results against a temporary QSettings scope.
  **Execution size:** Medium
  **Uncertainty:** Medium
      Preserve key names and defaults. Do not redesign the layout in this extraction task.

  **Write:** `appGUI/workspace/window_state.py` · `tests/test_window_state.py`
  **Implement:** `appGUI/MainGUI.py`
  **Context:** `tests/test_frontend_characterization.py`
  **Route:** claude
  **Context Load:** 1122
  **Chars:** ~280,384 text total (largest: appGUI/MainGUI.py ~272,843) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

### 6.3 Workspace shell and golden workflow

- [ ] **Score 5 🥇 · Class 1 — Build an isolated modern workspace shell prototype**
  **ID:** task_9cd4932d30bbf23710d82cfc8d02b33d
  **Status:** Ready
  **Outcome:** A non-production Qt Widgets prototype demonstrates the target project navigator, canvas host slot, contextual inspector, compact command bar, and task/status drawer.
  **Acceptance:** The shell resizes from 1280×720 through 4K, supports keyboard focus traversal and both density modes, and uses placeholders rather than importing `appMain` or VisPy.
  **Expected evidence:** Automated layout assertions and reviewed screenshots in light and dark themes at three viewport sizes.
  **Execution size:** Medium
  **Uncertainty:** Low
      This is an isolated prototype. It may use fake models and handlers but must use the
      production token/component APIs so it can be integrated rather than discarded.

  **Write:** `appGUI/workspace/__init__.py` · `appGUI/workspace/shell.py` · `tests/test_workspace_shell.py`
  **Context:** `appGUI/design/components.py` · `appGUI/commands/registry.py` · `research/frontend-stack-recommendation-2026-07-18.md`
  **Route:** kimi
  **Context Load:** 194
  **Chars:** ~32,369 text total (largest: research/frontend-stack-recommendation-2026-07-18.md ~13,795) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 5 🥇 · Class 2 — Wire the workspace shell behind an opt-in feature flag**
  **ID:** task_58e5f64b932af3db186eac8085580f26
  **Status:** Blocked
  **Blocked by:** task_9cd4932d30bbf23710d82cfc8d02b33d
  **Blocked by:** task_b2a51ae161917cc9b7549e98560500f7
  **Outcome:** Maintainers can launch either the legacy shell or the modern shell over the same project collection and VisPy canvas without changing the default experience.
  **Acceptance:** The flag defaults off, both shells open the same project and canvas, switching shells requires restart, and legacy saved window state is neither overwritten nor misread by the new shell.
  **Expected evidence:** Startup and project-open smoke results for both flag values plus screenshot comparison of the shared canvas content.
  **Execution size:** Large
  **Uncertainty:** High — current widget ownership and canvas parenting may expose hidden coupling.
      Stop and document the ownership boundary if integration requires duplicating project
      state or changing VisPy rendering. Do not fall back to two diverging application models.

  **Implement:** `appMain.py` · `appGUI/MainGUI.py` · `defaults.py`
  **Context:** `appGUI/workspace/shell.py` · `appGUI/workspace/window_state.py` · `tests/test_frontend_characterization.py`
  **Route:** claude
  **Context Load:** 4130
  **Chars:** ~688,324 text total (largest: appMain.py ~364,059) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 5 🥇 · Class 2 — Specify the isolation workflow view-model contract**
  **ID:** task_8a132b4fc5bdb30dd33332aa039aabee
  **Status:** Ready
  **Outcome:** The isolation workflow has a reviewed toolkit-neutral state, intent, validation, progress, and result contract before its widgets are replaced.
  **Acceptance:** The contract covers source selection, tool table editing, basic/advanced fields, validation messages, cancellation, progress, generated geometry, and every existing option consumed by the happy path.
  **Expected evidence:** A field/intent/result mapping with current code citations and explicit unresolved cases; no production-code change.
  **Execution size:** Medium
  **Uncertainty:** Medium
      Separate observed behavior from proposed behavior. Do not simplify or rename persisted
      option keys in the contract.

  **Write:** `docs/frontend/isolation-workflow-contract.md`
  **Context:** `appPlugins/ToolIsolation.py` · `defaults.py` · `tests/test_tool_isolation_defaults.py`
  **Route:** claude
  **Context Load:** 898
  **Chars:** ~224,500 text total (largest: appPlugins/ToolIsolation.py ~179,385) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 5 🥇 · Class 2 — Implement the isolation workflow view model**
  **ID:** task_18f5bdea25b7e2aa765099cdb2e93aa2
  **Status:** Blocked
  **Blocked by:** task_8a132b4fc5bdb30dd33332aa039aabee
  **Outcome:** Isolation state, validation, and operation intents can be exercised without constructing the isolation QWidget panel.
  **Acceptance:** The view model maps every contracted option bidirectionally, emits deterministic validation and progress state, and delegates geometry generation through an injected adapter rather than reimplementing it.
  **Expected evidence:** Unit tests using a fake generation adapter plus parity tests for defaults and option serialization.
  **Execution size:** Medium
  **Uncertainty:** Medium
      Do not move or modify geometry algorithms. Any behavior not covered by the contract is
      reported for review rather than guessed.

  **Write:** `appGUI/workflows/__init__.py` · `appGUI/workflows/isolation.py` · `tests/test_isolation_view_model.py`
  **Context:** `docs/frontend/isolation-workflow-contract.md` · `defaults.py`
  **Route:** kimi
  **Context Load:** 219
  **Chars:** ~43,881 text total (largest: defaults.py ~43,881) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 5 🥇 · Class 2 — Build the modern isolation workflow panel**
  **ID:** task_86945ddc6be840a170fa6b6afb28e637
  **Status:** Blocked
  **Blocked by:** task_18f5bdea25b7e2aa765099cdb2e93aa2
  **Outcome:** The new inspector panel presents isolation as a clear staged workflow with progressive disclosure while consuming only the view-model contract.
  **Acceptance:** Source, tools, cut parameters, preview/generate action, inline validation, progress, cancellation, and advanced disclosure are keyboard accessible and do not import `ToolIsolation` directly.
  **Expected evidence:** Panel tests against a fake view model plus reviewed light/dark screenshots at compact and comfortable density.
  **Execution size:** Medium
  **Uncertainty:** Low
      No real geometry generation or project mutation belongs in the panel.

  **Write:** `appGUI/workflows/isolation_panel.py` · `tests/test_isolation_panel.py`
  **Context:** `appGUI/workflows/isolation.py` · `appGUI/design/components.py` · `docs/frontend/isolation-workflow-contract.md` · `research/frontend-stack-recommendation-2026-07-18.md`
  **Route:** kimi
  **Context Load:** 157
  **Chars:** ~26,158 text total (largest: research/frontend-stack-recommendation-2026-07-18.md ~13,795) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 5 🥇 · Class 2 — Integrate and verify the modern Gerber-to-isolation vertical slice**
  **ID:** task_95562ad7d3c169502b643926d6a158bc
  **Status:** Blocked
  **Blocked by:** task_58e5f64b932af3db186eac8085580f26
  **Blocked by:** task_86945ddc6be840a170fa6b6afb28e637
  **Outcome:** With the feature flag enabled, a user can import a Gerber, configure isolation, preview/generate geometry, and obtain output equivalent to the legacy workflow.
  **Acceptance:** Representative basic, advanced, multi-tool, validation-error, cancel, and retry cases produce equivalent project state and geometry; the legacy path remains available.
  **Expected evidence:** Automated equivalence results, recorded UI run, reviewed geometry overlays, and a list of intentionally changed interactions.
  **Execution size:** Large
  **Uncertainty:** High
      This is a human/senior integration boundary. Compilation and tests do not establish
      machining safety; generated geometry requires explicit visual review and no physical
      operation is authorized by this task.

  **Implement:** `appPlugins/ToolIsolation.py` · `appGUI/workspace/shell.py` · `appMain.py`
  **Write:** `research/frontend-vertical-slice-results.md`
  **Context:** `appGUI/workflows/isolation.py` · `appGUI/workflows/isolation_panel.py` · `tests/test_frontend_characterization.py`
  **Route:** claude
  **Context Load:** 3857
  **Chars:** ~550,985 text total (largest: appMain.py ~364,059) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

### 6.4 Evidence-based stack checkpoints

- [ ] **Score 3 🥈 · Class 1 — Run a PySide6 compatibility and packaging spike**
  **ID:** task_4b78493aceb484a7f5fca8f1b8fd9bb3
  **Status:** Blocked
  **Blocked by:** task_9cd4932d30bbf23710d82cfc8d02b33d
  **Outcome:** The project has measured evidence for or against migrating from PyQt6 to the official PySide6 binding.
  **Acceptance:** An isolated environment imports the facade-selected binding, starts the shell prototype, hosts a VisPy canvas, runs representative tests, and produces a disposable Windows package attempt without changing production defaults.
  **Expected evidence:** Versioned command log, compatibility failures by category, package size/startup measurements, licensing questions, and a keep/defer recommendation.
  **Execution size:** Medium
  **Uncertainty:** Medium
      Keep experimental dependencies and generated packages out of production requirements.
      Licensing findings are inputs for counsel, not legal conclusions.

  **Write:** `research/pyside6-compatibility-spike.md`
  **Context:** `appGUI/qt.py` · `appGUI/VisPyPatches.py` · `appGUI/workspace/shell.py` · `requirements.txt`
  **Route:** kimi
  **Context Load:** 46
  **Chars:** ~9,111 text total (largest: appGUI/VisPyPatches.py ~5,237) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 3 🥈 · Class 1 — Benchmark a Qt Quick workspace shell spike**
  **ID:** task_ce6091623c73812a22a3f701e8aa81ca
  **Status:** Blocked
  **Blocked by:** task_9cd4932d30bbf23710d82cfc8d02b33d
  **Outcome:** Widgets and Qt Quick are compared using the same shell structure and representative canvas-host workload rather than generic demos.
  **Acceptance:** A disposable QML shell measures startup, idle memory, resize latency, focus/accessibility behavior, and VisPy embedding or composition constraints on the target Windows system.
  **Expected evidence:** Reproducible benchmark commands, results table, screenshots, and a keep/defer recommendation with failures retained.
  **Execution size:** Medium
  **Uncertainty:** High — VisPy and QQuickWidget composition may invalidate the hybrid approach.
      Keep the spike outside production startup and packaging. Do not port workflow logic to
      QML or use animation quality as the sole decision criterion.

  **Write:** `experiments/qml_workspace/Main.qml` · `experiments/qml_workspace/run.py` · `research/qml-workspace-benchmark.md`
  **Context:** `appGUI/workspace/shell.py` · `appGUI/PlotCanvas.py` · `research/frontend-stack-recommendation-2026-07-18.md`
  **Route:** kimi
  **Context Load:** 245
  **Chars:** ~40,798 text total (largest: appGUI/PlotCanvas.py ~27,003) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

- [ ] **Score 5 🥇 · Class 2 — Decide the maintained frontend stack after the vertical slice**
  **ID:** task_d02d2a442f4a0bc78953d5ceb74f3809
  **Status:** Blocked
  **Blocked by:** task_4b78493aceb484a7f5fca8f1b8fd9bb3
  **Blocked by:** task_ce6091623c73812a22a3f701e8aa81ca
  **Blocked by:** task_95562ad7d3c169502b643926d6a158bc
  **Outcome:** FlatCAM records an evidence-backed ADR choosing PyQt6 Widgets, PySide6 Widgets, Qt Quick, or a deliberately deferred decision for the remainder of the makeover.
  **Acceptance:** The decision compares implementation effort, contributor skill burden, testability, package size, startup and canvas performance, licensing constraints, migration reversibility, and golden-workflow parity.
  **Expected evidence:** A reviewed ADR citing both spikes and vertical-slice measurements, with explicit rejected alternatives and revisit triggers.
  **Execution size:** Small
  **Uncertainty:** Medium
      This is a reviewer-owned decision. AI may assemble evidence and challenge assumptions
      but must not select the stack unattended.

  **Write:** `docs/adr/frontend-stack.md`
  **Context:** `research/frontend-stack-recommendation-2026-07-18.md` · `research/frontend-vertical-slice-results.md` · `research/pyside6-compatibility-spike.md` · `research/qml-workspace-benchmark.md` · `docs/frontend/behavior-baseline.md`
  **Route:** kimi
  **Context Load:** 111
  **Chars:** ~18,541 text total (largest: research/frontend-stack-recommendation-2026-07-18.md ~13,795) — exceeds chatgpt's ~5,000-char inline-paste budget; that file can't go to chatgpt at all

---

## Notes

- **Shipped**: Completed items live in `docs/shipped.md` — moved there via
  `route_tasks.py --complete`, not by hand.
- **Parent repo** (fork lineage): jpcgt (original) → Marius Stanciu FlatCAM Evo Beta →
  dwrobel fork → this repo (`colintrachte/flatcam`, branch `mstanciu_Beta_8.995`). See
  `docs/shipped.md` for the pre-tracking fix log.
- **Do NOT touch**: vendored preprocessors under `preprocessors/` unless a specific bug
  names one; locale `.po`/`.pot` files (translation-managed, not hand-edited); anything
  under `flatcam_core/` without reading `HEADLESS_DECOUPLING_AUDIT.md` first.
- **Build**: no build step for running from source; see `INSTALLER.md` for the Windows
  installer packaging path (cx_Freeze + Inno Setup, not yet implemented — see §4 above).
- **Test framework**: `pytest` (see `tests/`).
- **CI**: none configured yet.
