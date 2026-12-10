# 64-maze-blitz-solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/thanhnguyen-thaledata/64-maze-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/thanhnguyen-thaledata/64-maze-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Fastest exact shortest-path solver for batches of 2D grid mazes, written for make.fun's "64-Maze Blitz: Fastest Python Solver Wins" bounty. For each maze it returns the fewest 4-directional steps from `S` to `E`, or `-1` if `E` cannot be reached. Python 3.13, standard library only.

## How it works

Level-synchronous **bidirectional BFS**: two frontiers grow from `S` and from `E` over a flat wall-padded grid, always expanding the smaller frontier (alternating on ties). A cell records which side reached it in one bytearray and its exact distance from that side in one sign-encoded list. When a side generates a cell the other side already visited, the meeting total `distS + distT` is a candidate answer; the search stops as soon as the best candidate is `<= A + B`, where `A` and `B` are the deepest levels reached from each end — no undiscovered path can beat it then (any shorter path would have to cross a cell both sides already reached). If one frontier empties with no meeting found, the ends are in different components and the answer is `-1`.

Corridor-like mazes (serpentine, perfect/braided mazes) get no saving from searching both ends, so if both frontiers stay at most 4 cells for the first 10 levels on each side, the solver restarts that maze as a plain one-sided layer BFS.

## Run it

The program does file I/O only: it reads the single `<id>.in` file in `MAKEFUN_INPUT_DIR` (default `/input`) and writes `<id>.out` to `MAKEFUN_OUTPUT_DIR` (default `/output`). Standard input is closed and standard output is unread by the grader, so the program never uses them.

```sh
mkdir -p input output   # input must hold exactly one <id>.in file
MAKEFUN_INPUT_DIR=input MAKEFUN_OUTPUT_DIR=output python3 main.py
```

Input format: first line `T` (number of mazes); each maze starts with a line `R C`, followed by `R` lines of `C` characters (`.`, `#`, `S`, `E`). Output: one line per maze, the shortest distance or `-1`.

## Verification (local, Python 3.13.18 via uv; the grader uses 3.13.17)

- Kit examples: all 3 byte-identical with the reference outputs; practice test 40 mazes / ~212,000 cells in ~49 ms wall time including interpreter start-up (cap 0.75 s).
- Fuzz: 424 random mazes (random walls, rooms, serpentine, open, pocketed, perfect and braided, up to 120x120) against an independent BFS implementation — 0 mismatches.
- Stress: 22 mazes, 259,200 cells (above the 250,000-cell cap) in ~54–64 ms wall time.
- Durability slices: practice test split in halves, ~34 ms each.

---

<sub>Entered on [make.fun](https://make.fun/?ref=d4cwrxfn&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
