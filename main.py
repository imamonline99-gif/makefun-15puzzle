"""Fast optimal Sliding 15-Puzzle solver.

A* search guided by disjoint additive pattern databases (three tiles per
table, built once at start-up with 0-1 BFS) plus the same heuristic on the
transposed board.  Each table counts only moves of its own tiles, so the
sum over the partition is admissible and A* returns a shortest solution.

Input : 16 integers (0 = blank), from a file argument, boards.txt, or stdin.
        Several boards (a multiple of 16 integers) are solved one per line.
Output: tile-move directions (U/D/L/R = direction the tile slides),
        space separated, one line per board.
"""
import heapq
import os
import re
import sys
from collections import deque

GOAL = bytes(range(1, 16)) + b"\x00"
GROUPS = ((1, 2, 5), (3, 4, 8), (6, 9, 10), (7, 11, 12), (13, 14, 15))
GROUP_OF = [0] * 16
SLOT_OF = [0] * 16
for _gi, _group in enumerate(GROUPS):
    for _si, _tile in enumerate(_group):
        GROUP_OF[_tile] = _gi
        SLOT_OF[_tile] = _si
MOVES = []
for _cell in range(16):
    _r, _c = divmod(_cell, 4)
    _opts = []
    if _r > 0:
        _opts.append((_cell - 4, "D"))
    if _r < 3:
        _opts.append((_cell + 4, "U"))
    if _c > 0:
        _opts.append((_cell - 1, "R"))
    if _c < 3:
        _opts.append((_cell + 1, "L"))
    MOVES.append(tuple(_opts))
NEIGH = tuple(tuple(nb for nb, _ in opts) for opts in MOVES)
TRANSPOSE = tuple((i % 4) * 4 + i // 4 for i in range(16))
TILE_T = [0] + [TRANSPOSE[t - 1] + 1 for t in range(1, 16)]


def build_table(group):
    """Pattern database for one tile group, indexed by a nibble code:
    blank | pos0<<4 | pos1<<8 | pos2<<12.  Moving the blank through a
    non-pattern tile costs 0; moving a pattern tile costs 1."""
    dist = bytearray(b"\xff" * 65536)
    queue = deque()
    goals = tuple(t - 1 for t in group)
    base = goals[0] << 4 | goals[1] << 8 | goals[2] << 12
    for blank in range(16):
        if blank not in goals:
            dist[base | blank] = 0
            queue.append(base | blank)
    neigh = NEIGH
    while queue:
        code = queue.popleft()
        d = dist[code]
        blank = code & 15
        p0 = (code >> 4) & 15
        p1 = (code >> 8) & 15
        p2 = (code >> 12) & 15
        for nb in neigh[blank]:
            if nb == p0:
                new = (code & ~0xF0) | (blank << 4)
                new = (new & ~15) | nb
                nd = d + 1
                if nd < dist[new]:
                    dist[new] = nd
                    queue.append(new)
            elif nb == p1:
                new = (code & ~0xF00) | (blank << 8)
                new = (new & ~15) | nb
                nd = d + 1
                if nd < dist[new]:
                    dist[new] = nd
                    queue.append(new)
            elif nb == p2:
                new = (code & ~0xF000) | (blank << 12)
                new = (new & ~15) | nb
                nd = d + 1
                if nd < dist[new]:
                    dist[new] = nd
                    queue.append(new)
            else:
                new = (code & ~15) | nb
                if d < dist[new]:
                    dist[new] = d
                    queue.appendleft(new)
    return bytes(dist)


TABLES = [build_table(group) for group in GROUPS]


def initial_codes(board):
    pos = [0] * 16
    for cell, tile in enumerate(board):
        pos[tile] = cell
    codes = []
    for group in GROUPS:
        codes.append(pos[0] | pos[group[0]] << 4 | pos[group[1]] << 8
                     | pos[group[2]] << 12)
    return tuple(codes)


def transposed(board):
    out = bytearray(16)
    for cell, tile in enumerate(board):
        out[TRANSPOSE[cell]] = TILE_T[tile]
    return bytes(out)


def solve(board):
    board = bytes(board)
    if board == GOAL:
        return []
    tiles = [t for t in board if t]
    inv = sum(1 for i in range(15) for j in range(i + 1, 15)
              if tiles[i] > tiles[j])
    if (inv + (4 - board.index(0) // 4)) % 2 == 0:
        return None
    tables = TABLES
    group_of = GROUP_OF
    slot_of = SLOT_OF
    moves = MOVES
    transpose = TRANSPOSE
    tile_t = TILE_T
    codes = initial_codes(board)
    codes_t = initial_codes(transposed(board))
    h = max(sum(t[c] for t, c in zip(tables, codes)),
            sum(t[c] for t, c in zip(tables, codes_t)))
    blank = board.index(0)
    counter = 0
    heap = [(h, 0, counter, board, blank, codes, codes_t)]
    best = {board: 0}
    parent = {board: None}
    push = heapq.heappush
    pop = heapq.heappop
    while heap:
        _f, neg_g, _n, cur, blank, codes, codes_t = pop(heap)
        g = -neg_g
        if g != best.get(cur):
            continue
        ng = g + 1
        for nb, letter in moves[blank]:
            tile = cur[nb]
            nxt = bytearray(cur)
            nxt[blank] = tile
            nxt[nb] = 0
            nxt = bytes(nxt)
            if ng >= best.get(nxt, 999):
                continue
            gi = group_of[tile]
            shift = 4 + 4 * slot_of[tile]
            new_codes = []
            h1 = 0
            for i in range(5):
                code = (codes[i] & ~15) | nb
                if i == gi:
                    code = (code & ~(15 << shift)) | (blank << shift)
                new_codes.append(code)
                h1 += tables[i][code]
            tile2 = tile_t[tile]
            gi2 = group_of[tile2]
            shift2 = 4 + 4 * slot_of[tile2]
            blank2 = transpose[blank]
            nb2 = transpose[nb]
            new_codes_t = []
            h2 = 0
            for i in range(5):
                code = (codes_t[i] & ~15) | nb2
                if i == gi2:
                    code = (code & ~(15 << shift2)) | (blank2 << shift2)
                new_codes_t.append(code)
                h2 += tables[i][code]
            best[nxt] = ng
            parent[nxt] = (cur, letter)
            if nxt == GOAL:
                path = []
                node = nxt
                while parent[node] is not None:
                    prev, step = parent[node]
                    path.append(step)
                    node = prev
                return path[::-1]
            counter += 1
            push(heap, (ng + (h1 if h1 >= h2 else h2), -ng, counter, nxt,
                        nb, tuple(new_codes), tuple(new_codes_t)))
    return None


def main(argv):
    if len(argv) > 1:
        with open(argv[1], "r", encoding="utf-8") as handle:
            text = handle.read()
    elif os.path.exists("boards.txt"):
        with open("boards.txt", "r", encoding="utf-8") as handle:
            text = handle.read()
    else:
        text = sys.stdin.read()
    nums = [int(x) for x in re.findall(r"-?\d+", text)]
    if len(nums) > 16 and (len(nums) - 1) % 16 == 0 \
            and nums[0] == (len(nums) - 1) // 16:
        nums = nums[1:]
    boards = [nums[i:i + 16] for i in range(0, len(nums) - 15, 16)]
    out = []
    for board in boards:
        if 0 not in board and 16 in board:
            board = [0 if t == 16 else t for t in board]
        path = solve(board)
        out.append(" ".join(path) if path else "")
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
