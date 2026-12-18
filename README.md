# maze-shortest-path-solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/boboiday/maze-shortest-path-solver/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/boboiday/maze-shortest-path-solver/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A hybrid exact shortest-path solver for grid mazes in pure Python 3.13
(standard library only). For each maze it picks, by size and sampled wall
density, between a monotone-path check with row bitsets (a path that only
moves toward the exit proves the Manhattan distance optimal), a whole-grid
bitset BFS using one Python int as the grid mask (abandoned early if the
frontier stays corridor-narrow), and a flat padded byte-grid BFS for
perfect mazes, serpentine corridors and dense walls. It reads the mazes
from the only file in `/input` and writes one answer line per maze to the
matching file in `/output`.

## Run it

```sh
mkdir -p /tmp/in /tmp/out
cp your-mazes.in /tmp/in/
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
cat /tmp/out/your-mazes.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=xdr8gw0z&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
