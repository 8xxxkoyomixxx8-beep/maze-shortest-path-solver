# maze-shortest-path-solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/8xxxkoyomixxx8-beep/maze-shortest-path-solver/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/8xxxkoyomixxx8-beep/maze-shortest-path-solver/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A Python 3.13 maze shortest-path solver that picks its search per maze. Moderate, open grids run bit-parallel breadth-first search: the whole grid is one Python integer, one bit per cell plus a guard bit per row so shifts never wrap, and a whole BFS level is a few big-integer shifts and ANDs in C. Large, dense or far-apart grids (perfect mazes, long winding corridors, big open fields) run an exact byte-grid BFS over the raw input bytes, padded with wall rows and newlines turned to walls so the inner loop needs no bounds checks, because its cost grows with cells reached rather than path length times grid size. A bit search that outruns a level budget falls back to the byte search, so no shape is slow. Verified byte-exact on all three public examples and against an independent oracle on 3,012 generated mazes (random walls at every density, serpentines, perfect mazes over 300,000 cells, wall lines, single rows and columns, unreachable exits), deterministic across runs, with the practice test finishing in about 0.08 s including interpreter start locally.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
