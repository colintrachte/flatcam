**Task ID:** task_ce6091623c73812a22a3f701e8aa81ca

# Benchmark a Qt Quick workspace shell spike

<!-- saved 2026-10-02 14:42:30 · slop filter: off · removed 0 chars -->

## 1. Problem Analysis & Constraints
Evaluate whether Qt Quick/QML provides better rendering throughput and touch-friendly controls for CNC toolpath inspection compared to QGraphicsView/VisPy.

## 2. Surgical Implementation Plan
1. Author minimal QML canvas benchmark rendering 10,000 toolpath segments
2. Measure FPS and memory consumption versus existing VisPy canvas baseline
3. Document findings in research report

## 3. Target Files & Deliverables
- `research/benchmarks/qml_toolpath_benchmark.py`
- `docs/research/qml_benchmark_results.md`

## 4. Acceptance Criteria & Verification
- Benchmark outputs measured FPS, CPU%, and memory consumption
- Preserves existing codebase untouched

**Expected Evidence:** Benchmark execution log with measured numbers.
