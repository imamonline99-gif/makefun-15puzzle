# Sliding 15-Puzzle Blitz: Fastest Solver

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/imamonline99-gif/makefun-15puzzle/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/imamonline99-gif/makefun-15puzzle/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Fast optimal solver for the Sliding 15-Puzzle Blitz make.fun bounty.

## Approach

`main.py` runs A* search guided by disjoint additive pattern databases:
the 15 tiles are partitioned into five groups of three, and each table
(built once at start-up with 0-1 BFS) counts only moves of its own tiles,
so the sum over the partition is an admissible heuristic. The same
heuristic is also evaluated on the transposed board and the maximum is
used. Pattern codes are updated incrementally for every generated node,
and A* therefore returns a provably shortest solution.

## Usage

```bash
python3 main.py boards.txt   # or pipe a board on stdin
```

Input is 16 integers (`0` = blank); several boards in one file are solved
one per line. Output is the sequence of tile-move directions
(`U`/`D`/`L`/`R` = direction the tile slides), space separated.
