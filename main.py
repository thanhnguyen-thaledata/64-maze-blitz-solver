# 64-Maze Blitz — bidirectional BFS solver (Python 3.13, stdlib only).
#
# Approach (own design; differs from the one-sided layer BFS used by the
# two earlier entrants): level-synchronous bidirectional BFS. Two frontiers
# grow from S and from E over a flat wall-padded grid; each level the
# smaller frontier is expanded. A cell records which side(s) reached it in
# one bytearray (bit 1 = from S, bit 2 = from E) and its exact distance
# from its side in one list (positive = distance from S + 1, negative =
# -(distance from E + 1), 0 = unvisited).
#
# Correctness of the stop rule. Let A, B be the deepest levels reached
# from S and from E. Every cell with distS <= A and distT <= B has been
# found as a meeting cell (whichever side reached it second saw the other
# side's mark). A shortest S-E path of length L <= A + B must pass a cell
# with distS <= A and distT <= B (the cells a = 0..L on the path have
# distT = L - a; the interval [L - B, A] is non-empty exactly when
# L <= A + B), so a meeting of total L is already known. Hence once the
# best meeting total found satisfies best <= A + B, no undiscovered path
# can beat it and best is the answer. If one frontier empties with no
# meeting found, the ends lie in different components -> -1; if a meeting
# was found, the emptied side has visited its whole component including
# the other end, so the meeting at that end already recorded best = dist.
#
# Contract (verified from the kit harness source, grader/program.ts and
# grader/sandbox/types.ts): the entry runs as `python3 -P -s main.py`;
# the case input is the single <id>.in file in MAKEFUN_INPUT_DIR (or
# /input), the answer goes to <id>.out in MAKEFUN_OUTPUT_DIR (or
# /output). Standard input is closed and standard output is unread, so
# this program does file I/O only and never touches stdin/stdout.

import os

INF = 1 << 30
WALL = 35  # ord('#')


def _expand(front, grid, seen, dist, w, nd, base, my, other, forward):
    """Expand one BFS level of `front`.

    `nd` is the distance value stored for newly reached cells (positive
    for the forward side, negative for the backward side); `base` is the
    depth of the cells being generated (A + 1 forward, B + 1 backward).
    `my` / `other` are the seen-bits of this side / the other side.
    Returns (next_frontier, best_meeting_total_in_this_level or INF).
    """
    nxt = []
    ap = nxt.append
    best = INF
    if forward:
        for p in front:
            q = p - w
            if grid[q] != WALL:
                t = seen[q]
                if t == 0:
                    seen[q] = my
                    dist[q] = nd
                    ap(q)
                elif t == other:
                    c = base + (-dist[q] - 1)
                    if c < best:
                        best = c
                    seen[q] = 3
                    dist[q] = nd
            q = p + w
            if grid[q] != WALL:
                t = seen[q]
                if t == 0:
                    seen[q] = my
                    dist[q] = nd
                    ap(q)
                elif t == other:
                    c = base + (-dist[q] - 1)
                    if c < best:
                        best = c
                    seen[q] = 3
                    dist[q] = nd
            q = p - 1
            if grid[q] != WALL:
                t = seen[q]
                if t == 0:
                    seen[q] = my
                    dist[q] = nd
                    ap(q)
                elif t == other:
                    c = base + (-dist[q] - 1)
                    if c < best:
                        best = c
                    seen[q] = 3
                    dist[q] = nd
            q = p + 1
            if grid[q] != WALL:
                t = seen[q]
                if t == 0:
                    seen[q] = my
                    dist[q] = nd
                    ap(q)
                elif t == other:
                    c = base + (-dist[q] - 1)
                    if c < best:
                        best = c
                    seen[q] = 3
                    dist[q] = nd
    else:
        for p in front:
            q = p - w
            if grid[q] != WALL:
                t = seen[q]
                if t == 0:
                    seen[q] = my
                    dist[q] = nd
                    ap(q)
                elif t == other:
                    c = base + (dist[q] - 1)
                    if c < best:
                        best = c
                    seen[q] = 3
                    dist[q] = nd
            q = p + w
            if grid[q] != WALL:
                t = seen[q]
                if t == 0:
                    seen[q] = my
                    dist[q] = nd
                    ap(q)
                elif t == other:
                    c = base + (dist[q] - 1)
                    if c < best:
                        best = c
                    seen[q] = 3
                    dist[q] = nd
            q = p - 1
            if grid[q] != WALL:
                t = seen[q]
                if t == 0:
                    seen[q] = my
                    dist[q] = nd
                    ap(q)
                elif t == other:
                    c = base + (dist[q] - 1)
                    if c < best:
                        best = c
                    seen[q] = 3
                    dist[q] = nd
            q = p + 1
            if grid[q] != WALL:
                t = seen[q]
                if t == 0:
                    seen[q] = my
                    dist[q] = nd
                    ap(q)
                elif t == other:
                    c = base + (dist[q] - 1)
                    if c < best:
                        best = c
                    seen[q] = 3
                    dist[q] = nd
    return nxt, best


def _one_sided(grid, w, s, e, n):
    """Plain one-sided layer BFS (fallback for corridor-like mazes)."""
    vis = bytearray(n)
    vis[s] = 1
    front = [s]
    d = 0
    while front:
        nxt = []
        ap = nxt.append
        for p in front:
            q = p - w
            if grid[q] != WALL and not vis[q]:
                if q == e:
                    return d + 1
                vis[q] = 1
                ap(q)
            q = p + w
            if grid[q] != WALL and not vis[q]:
                if q == e:
                    return d + 1
                vis[q] = 1
                ap(q)
            q = p - 1
            if grid[q] != WALL and not vis[q]:
                if q == e:
                    return d + 1
                vis[q] = 1
                ap(q)
            q = p + 1
            if grid[q] != WALL and not vis[q]:
                if q == e:
                    return d + 1
                vis[q] = 1
                ap(q)
        front = nxt
        d += 1
    return -1


def solve_maze(grid, w, s, e, n):
    seen = bytearray(n)
    dist = [0] * n
    seen[s] = 1
    dist[s] = 1
    seen[e] = 2
    dist[e] = -1
    f = [s]
    b = [e]
    a = 0  # deepest forward level reached
    bb = 0  # deepest backward level reached
    best = INF
    alt = True  # tie-break: alternate sides when frontiers are equal
    tiny = True  # every frontier so far had <= 4 cells (corridor-like)
    while f and b:
        if len(f) < len(b) or (len(f) == len(b) and alt):
            alt = False
            f, c = _expand(f, grid, seen, dist, w, a + 2, a + 1, 1, 2, True)
            a += 1
            if len(f) > 4:
                tiny = False
            if c < best:
                best = c
            if best <= a + bb:
                return best
        else:
            alt = True
            b, c = _expand(b, grid, seen, dist, w, -(bb + 2), bb + 1, 2, 1, False)
            bb += 1
            if len(b) > 4:
                tiny = False
            if c < best:
                best = c
            if best <= a + bb:
                return best
        # Corridor-like maze: both frontiers stayed tiny for 10 levels
        # each. Bidirectional search pays meeting-check overhead for no
        # saving here (measured: ~1.4x slower than one-sided on
        # serpentine corridors), so restart as plain one-sided BFS.
        if tiny and a >= 10 and bb >= 10:
            return _one_sided(grid, w, s, e, n)
    return best if best != INF else -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    case = names[0]
    with open(os.path.join(in_dir, case), "rb") as fh:
        data = fh.read()
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        w = c + 2
        n = (r + 2) * w
        grid = bytearray(b"#" * n)
        for rr in range(r):
            row = toks[i]
            i += 1
            grid[(rr + 1) * w + 1:(rr + 1) * w + 1 + c] = row
        s = grid.index(83)  # 'S'
        e = grid.index(69)  # 'E'
        out.append(str(solve_maze(grid, w, s, e, n)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case[:-3] + ".out"), "wb") as fh:
        fh.write(("\n".join(out) + "\n").encode())


if __name__ == "__main__":
    main()
