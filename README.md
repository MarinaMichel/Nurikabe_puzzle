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
| `backtracking.py` | Exact solver (DFS + pruning) |
| `genetic.py` | GA: chromosome = one bit per non-clue cell, penalty fitness |
| `memetic.py` | MA: GA + hill-climbing on offspring |
| `compare.py` | Benchmark of the three algorithms |
| `main.py` / `input_handler.py` | Command-line interface |
| `app.py` | Streamlit GUI |
| `test_genetic.py`, `test_memetic.py` | Tests |

## Run
```
pip install streamlit
streamlit run app.py      # GUI
python main.py            # command line
python compare.py         # benchmark
python test_genetic.py && python test_memetic.py
```

## Notes
- Backtracking is exact but exponential: practical up to ~5x5/6x6. GA/MA are heuristic (may fail on a run) but scale better.
- Clue cells that touch orthogonally make a puzzle unsolvable; the GA/MA detect this immediately.
