# Nurikabe Puzzle Solver

Nurikabe solver in Python using three approaches: Backtracking Search, a Genetic Algorithm (GA) and a Memetic Algorithm (MA = GA + local search).

## Rules
1. Each number is an island of exactly that many land cells (number included).
2. Every island contains exactly one number.
3. All water cells form one connected area.
4. No 2x2 block of water.

## Files
| File | Purpose |
|---|---|
| `grid.py` | Grid creation, clue placement, constants (`unknown=-1, water=0, land=1`) |
| `backtracking.py` | Exact solver: DFS + forced-move propagation + partial-grid pruning, optional time limit, and the `validate_solution` checker |
| `fitness.py` | The one penalty fitness function shared by GA, local search and MA |
| `operators.py` | Selection (tournament, roulette, rank), crossover (uniform, one-point, two-point, none), mutation (bit-flip, swap, adaptive), survivor names |
| `evolution.py` | Shared evolutionary engine; records fitness history per generation |
| `local_search.py` | Hill climbing with flip and swap moves |
| `genetic.py` | GA wrapper (`genetic_algorithm`, `solve_puzzle_ga`, `is_strictly_valid`) |
| `memetic.py` | MA wrapper: same engine plus local search on the best offspring |
| `compare.py` | Benchmark of the three algorithms (CSV + charts in `benchmark_results/`) |
| `experiments.py` | Operator / parameter experiments and GA/MA generation plots (`experiment_results/`) |
| `main.py` / `input_handler.py` | Command-line interface (backtracking) |
| `app.py` | Streamlit GUI with algorithm settings and a fitness curve |
| `test_*.py` | Tests |

## Run
```
pip install -r requirements.txt
streamlit run app.py
python main.py
python compare.py
python experiments.py            # add --quick for a short run
python test_genetic.py && python test_memetic.py && python test_backtracking.py && python test_operators.py
```

## Notes
- Backtracking is exact. Its pruning (forced water, water-connectivity check) cuts the visited nodes by one to two orders of magnitude, but it is still exponential.
- GA and MA are heuristic (a run may fail; re-run). They share encoding, fitness and operators, so the MA vs GA difference is the local search.
- Clue cells that touch orthogonally make a puzzle unsolvable; GA/MA detect this immediately.
- The GUI grid is limited to 9x9; backtracking in the GUI stops after the configured time limit.
