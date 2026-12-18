"""Fastest maze shortest-path solver (Python 3.13, standard library only).

Reads the only file in the input directory (several mazes separated by one
empty line) and writes one answer per maze: the fewest 4-directional moves
from S to E, or -1 when E is unreachable.

Per maze, a hybrid of three exact searches, chosen by size and sampled wall
density:
  * a monotone-path check (row bitsets with doubling segment fills): if a
    path that only moves toward E exists, the answer is the Manhattan
    distance, found in about a millisecond even on huge open grids;
  * a whole-grid bitset BFS (the grid as one Python int, the newline of
    each row acting as the padding column) for open / random / looped
    mazes, abandoned early for the byte BFS if its frontier stays sparse
    (long corridors), where a level would cost a full-grid scan;
  * a flat byte-grid BFS over a padded list of ints for perfect mazes,
    serpentine corridors and dense walls, where the frontier is narrow
    and each cell is visited at most once.
"""

import os

_TAB_BIT = bytes.maketrans(b"#\n.SE", b"00111")
_TAB_ROW = bytes.maketrans(b"#.SE", b"0111")
_TAB_BYTE = bytes.maketrans(b"#\n.SE", b"\x01\x01\x00\x00\x00")


def _byte_bfs(m, stride, s, e):
    """Breadth-first search on a padded flat grid (list of ints).

    The maze rows already carry a newline padding column on the right;
    adding one wall row above and below makes every neighbour index safe
    with no bounds checks.  1 = wall or visited, 0 = open and unvisited.
    """
    padded = b"#" * stride + m + b"\n" + b"#" * stride
    d = list(padded.translate(_TAB_BYTE))
    s += stride
    e += stride
    d[s] = 1
    frontier = [s]
    dist = 0
    w = stride
    while frontier:
        nf = []
        app = nf.append
        for p in frontier:
            n = p - 1
            if d[n] == 0:
                d[n] = 1
                app(n)
            n = p + 1
            if d[n] == 0:
                d[n] = 1
                app(n)
            n = p - w
            if d[n] == 0:
                d[n] = 1
                app(n)
            n = p + w
            if d[n] == 0:
                d[n] = 1
                app(n)
        dist += 1
        if d[e]:
            return dist
        frontier = nf
    return -1


def _monotone(m, c, sr, sc, er, ec):
    """True if a path from S to E exists moving only toward E.

    Such a path has exactly Manhattan length, which is optimal.  Rows are
    bitsets; reachability propagates row by row toward E, filling each
    row's open segments toward E's column by doubling shifts.
    """
    rows = m.translate(_TAB_ROW).split(b"\n")
    sbit = 1 << (c - 1 - sc)
    ebit = 1 << (c - 1 - ec)
    reach = 0
    if er >= sr:
        row_idx = range(sr, er + 1)
    else:
        row_idx = range(sr, er - 1, -1)
    right = ec >= sc
    first = True
    for r in row_idx:
        o = int(rows[r], 2)
        x = sbit if first else reach & o
        first = False
        if not x:
            return False
        if right:
            mk = o
            k = 1
            while k < c:
                x |= (x >> k) & mk
                if x == o:
                    break
                mk &= mk >> k
                k <<= 1
        else:
            mk = o
            k = 1
            while k < c:
                x |= (x << k) & mk
                if x == o:
                    break
                mk &= mk << k
                k <<= 1
        reach = x
        if r == er:
            return bool(x & ebit)
    return False


def _bitset_bfs(m, stride, s, e, man, cells):
    """Level-by-level BFS with the whole grid as one Python int bitmask.

    Translating walls/newlines to '0' and open cells to '1' and parsing
    base 2 makes the newline the padding column (stride = C + 1), so
    shifts by 1 and by stride step to the four neighbours and horizontal
    moves can never wrap.  Returns None to signal "frontier too sparse,
    restart with the byte BFS" on corridor-like mazes.
    """
    open_mask = int(m.translate(_TAB_BIT), 2)
    length = len(m)
    f = 1 << (length - 1 - s)
    ebit = 1 << (length - 1 - e)
    avail = open_mask ^ f
    d = 0
    prev_fpc = None
    while f:
        f = ((f << 1) | (f >> 1) | (f << stride) | (f >> stride)) & avail
        d += 1
        if f & ebit:
            return d
        avail ^= f
        if d % 32 == 0 and f:
            fpc = f.bit_count()
            if d < man * 0.9 or d > man * 1.5:
                if fpc <= 24:
                    return None
                if (d >= 128 and prev_fpc is not None and fpc <= 64
                        and fpc <= prev_fpc * 1.25 + 4):
                    return None
            if d > 2 * man and d * cells > 250000000:
                return None
            prev_fpc = fpc
    return -1


def _solve_one(m):
    c = m.find(b"\n")
    if c < 0:
        c = len(m)
        r = 1
    else:
        r = m.count(b"\n") + 1
    stride = c + 1
    s = m.find(b"S")
    e = m.find(b"E")
    sr, sc = divmod(s, stride)
    er, ec = divmod(e, stride)
    man = abs(sr - er) + abs(sc - ec)
    if man == 1:
        return 1
    # An endpoint shut in by walls / grid edges can never be reached.
    for rr, cc, p in ((sr, sc, s), (er, ec, e)):
        if not ((cc > 0 and m[p - 1] != 35)
                or (cc < c - 1 and m[p + 1] != 35)
                or (rr > 0 and m[p - stride] != 35)
                or (rr < r - 1 and m[p + stride] != 35)):
            return -1
    cells = r * c
    if cells <= 8000:
        return _byte_bfs(m, stride, s, e)
    n = len(m)
    if n <= 32768:
        wall_frac = m.count(b"#") / cells
    else:
        sampled = (m[:2048].count(b"#")
                   + m[n // 3:n // 3 + 2048].count(b"#")
                   + m[2 * n // 3:2 * n // 3 + 2048].count(b"#")
                   + m[n - 2048:].count(b"#"))
        wall_frac = sampled / 8192
    if wall_frac >= 0.42:
        # Perfect mazes, dense walls, narrow corridors: narrow frontier.
        return _byte_bfs(m, stride, s, e)
    if sr == er:
        lo, hi = (s, e) if s < e else (e, s)
        if m[lo:hi + 1].count(b"#") == 0:
            return man
    elif sc == ec:
        lo, hi = (s, e) if s < e else (e, s)
        if m[lo:hi + 1:stride].count(b"#") == 0:
            return man
    elif _monotone(m, c, sr, sc, er, ec):
        return man
    if wall_frac < 0.03 and man > 100:
        # Almost no walls yet no monotone path: a barrier, staircase or
        # walled rectangle forces a long detour over a wide frontier.
        # Benchmarked faster with the byte BFS than with bitset levels
        # (e.g. staircase 10.6 vs 17.4 ms, wall-with-gap 16.0 vs 21.4 ms
        # on 250-300k-cell shapes).
        return _byte_bfs(m, stride, s, e)
    ans = _bitset_bfs(m, stride, s, e, man, cells)
    if ans is None:
        return _byte_bfs(m, stride, s, e)
    return ans


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [_solve_one(m) for m in data.split(b"\n\n")] if data else []
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write("".join("%d\n" % a for a in answers).encode())


if __name__ == "__main__":
    main()
