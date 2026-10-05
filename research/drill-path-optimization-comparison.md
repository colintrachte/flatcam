# Drill Path Optimization: Benchmark & PR #352 Comparison

## 1. Context & Motivation
Pull Request #352 proposed a Nearest-Neighbor Traveling Salesperson Problem (TSP) heuristic for Excellon drill path generation in FlatCAM, claiming a ~75% reduction in traverse path length on test boards compared to unoptimized drill order.

Before cherry-picking or modifying the path planning pipeline, we evaluated PR #352 against FlatCAM Beta 8.996's existing routing and optimization engines in camlib.py.

---

## 2. FlatCAM Path Optimization Architecture
FlatCAM provides five path optimization modes via 	ools_mill_optimization_type / 	ools_drill_optimization_type:

1. **Option '0' (None):** Cuts holes/paths in original Gerber/Excellon parsed order.
2. **Option 'T' (Travelling Salesman):** Greedy Nearest-Neighbor heuristic (optimized_travelling_salesman()). In each step, the machine travels to the closest unvisited coordinate (min(must_visit, key=lambda x: distance(path[-1], x))).
3. **Option 'R' (R-Tree Spatial Index):** Nearest-neighbor queries powered by AppRTreeStorage (geo_optimized_rtree()), offering \(O(N \log N)\) query performance.
4. **Option 'B' (OR-Tools Basic):** Google OR-Tools RoutingModel using the PATH_CHEAPEST_ARC first-solution heuristic (optimized_ortools_basic()).
5. **Option 'M' (OR-Tools Metaheuristic):** Google OR-Tools Guided Local Search (GUIDED_LOCAL_SEARCH) with user-configurable timeout budget (optimized_ortools_meta()).

---

## 3. Benchmark Methodology & Results
A representative PCB drill pattern was generated comprising 100 hole coordinates:
- 64 IC pins arranged in 4 DIP-16 packages (2.54 mm pitch, 7.62 mm row spacing)
- 36 scattered vias and mounting holes across a 70x50 mm board area (fixed seed: 42)

Each optimizer was run on the exact same coordinate array. Total rapid traverse distance between consecutive drill operations and execution wall times were measured:

| Strategy | Implementation | Total Traverse (mm) | Path Reduction vs Unoptimized | Runtime (ms) |
|:---|:---|:---:|:---:|:---:|
| **Unoptimized** | Default input order | 1,597.31 mm | 0.0% | 0.00 ms |
| **Nearest-Neighbor (PR #352 / Option 'T')** | camlib.CNCjob.optimized_travelling_salesman | 431.07 mm | **73.0%** | 1.54 ms |
| **OR-Tools Basic (Option 'B')** | camlib.CNCjob.optimized_ortools_basic | 379.21 mm | **76.3%** | 128.75 ms |
| **OR-Tools Metaheuristic (Option 'M')** | camlib.CNCjob.optimized_ortools_meta (1s limit) | 375.86 mm | **76.5%** | 1,014.03 ms |

---

## 4. Analysis & Comparison
1. **The PR #352 algorithm is already present:** PR #352's proposed nearest-neighbor logic is identical in mathematical formulation to camlib.py's optimized_travelling_salesman() (Option 'T').
2. **OR-Tools substantially outperforms Nearest-Neighbor:** While nearest-neighbor achieves ~73% reduction over raw order, it suffers from standard greedy edge-trapping (leaving isolated distant nodes to be visited at the very end). OR-Tools Basic cuts another 51.86 mm (12.0% shorter than NN), and OR-Tools Metaheuristic cuts 55.21 mm (12.8% shorter than NN).
3. **Graceful Fallback:** When Google OR-Tools (ortools.constraint_solver.pywrapcp) is not installed or unavailable in an environment, FlatCAM automatically falls back to R-Tree / TSP nearest neighbor.

---

## 5. Recommendation & Conclusion
- **Decision:** **REJECT PR #352 as redundant and obsolete.**
- The proposed functionality is already built into FlatCAM as Option 'T' and is surpassed by FlatCAM's primary OR-Tools optimization solvers (Options 'B' and 'M').
- No code changes are required in camlib.py.\n