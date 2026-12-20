"""Fastest maze shortest-path solver for make.fun (Python 3.13, stdlib only).

Input : the only ``<id>.in`` file in $MAKEFUN_INPUT_DIR (default /input).
        One or more rectangular grids of '#', '.', 'S', 'E', separated by
        exactly one empty line, every line LF-terminated.
Output: ``<id>.out`` in $MAKEFUN_OUTPUT_DIR (default /output), one line per
        maze: the fewest 4-neighbour moves from S to E, or -1.

Strategy, chosen per maze from its size and wall density:

* Bit-parallel breadth-first search.  The whole grid becomes one Python
  integer, one bit per cell plus one always-wall guard bit per row so a
  sideways shift can never wrap onto the next row.  Expanding a whole BFS
  level is then a handful of big-integer shifts and ANDs done in C, which
  is by far the fastest option when the path is not enormous compared to
  the grid (open grids, random walls, lattices, rooms, small mazes).
* Byte-grid breadth-first search.  The raw bytes, padded with a wall row
  above and below and with newlines turned into walls, are searched cell
  by cell with an explicit level queue, marking visited cells as walls.
  Its cost grows with the cells actually reached, not with
  path-length x grid-size, so it wins on perfect mazes and long winding
  corridors, where bit-parallel levels would number in the thousands.

A bit-parallel search that turns out to need far more levels than its
density promised gives up and hands the maze to the byte-grid search, so
no input shape can make the hybrid slower than the plain search by more
than the bounded levels already spent.  Both searches are exact BFS, so
the answer never depends on which one ran.
"""

import os

# Byte -> b'1' for an open cell ('.', 'S', 'E'), b'0' for everything else,
# so int(row.translate(BITS), 2) is a row of the bit grid, parsed in C.
BITS = bytes(49 if c in (46, 83, 69) else 48 for c in range(256))
# Byte -> itself, except newline becomes a wall, for the byte grid.
WALLS = bytes(35 if c == 10 else c for c in range(256))

WALL = 35  # '#'


def solve_bytes(data, width, start, goal):
    """Exact BFS over the raw bytes; `data` keeps its row newlines.

    The stride is width + 1: the newline at the end of each row (turned
    into a wall) blocks sideways wrap-around, and one padding row of
    walls above and below blocks moves off the top and bottom, so the
    inner loop needs no bounds checks at all.
    """
    stride = width + 1
    grid = bytearray(b"#" * stride + data.translate(WALLS) + b"#" * stride)
    start += stride
    goal += stride
    grid[start] = WALL
    wall = WALL  # local binding: the inner loop tests it four times a cell
    queue = [start]
    distance = 0
    while queue:
        distance += 1
        following = []
        append = following.append
        for cell in queue:
            nxt = cell - 1
            if grid[nxt] != wall:
                if nxt == goal:
                    return distance
                grid[nxt] = wall
                append(nxt)
            nxt = cell + 1
            if grid[nxt] != wall:
                if nxt == goal:
                    return distance
                grid[nxt] = wall
                append(nxt)
            nxt = cell - stride
            if grid[nxt] != wall:
                if nxt == goal:
                    return distance
                grid[nxt] = wall
                append(nxt)
            nxt = cell + stride
            if grid[nxt] != wall:
                if nxt == goal:
                    return distance
                grid[nxt] = wall
                append(nxt)
        queue = following
    return -1


def solve_bits(data, rows, width, start, goal, level_budget):
    """Bit-parallel BFS, or None if it outruns `level_budget` levels.

    Each row occupies width + 1 bits: its cells, then one guard bit that
    is 0 in the open mask, so << 1 and >> 1 stay inside their row.
    Row 0 sits in the highest bits; within a row the leftmost cell is the
    highest bit, matching int(binary_row, 2) << 1.
    """
    stride = width + 1
    open_mask = 0
    for row in data.split(b"\n"):
        if row:
            open_mask = (open_mask << stride) | (int(row.translate(BITS), 2) << 1)

    def bit(index):
        row, col = divmod(index, stride)
        return 1 << ((rows - 1 - row) * stride + (width - col))

    frontier = bit(start)
    target = bit(goal)
    visited = frontier
    distance = 0
    while frontier:
        if distance >= level_budget:
            return None
        distance += 1
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & open_mask & ~visited
        if frontier & target:
            return distance
        visited |= frontier
    return -1


def solve(data):
    """Answer for one maze given as bytes without a trailing newline."""
    data += b"\n"
    width = data.find(b"\n")
    rows = len(data) // (width + 1)
    start = data.find(b"S")
    goal = data.find(b"E")
    cells = rows * width

    # Measured on synthetic grids of every shape in the brief: bit levels
    # win while the grid and the path are both moderate, and lose once
    # either grows, because every level touches the whole integer while
    # the byte search only touches cells it reaches.  Dense grids are the
    # perfect mazes whose paths run to thousands of moves whatever their
    # size, and the Manhattan distance is a free lower bound on the path.
    stride = width + 1
    manhattan = abs(start // stride - goal // stride) + abs(
        start % stride - goal % stride
    )
    if cells > 130000 or manhattan > 650:
        return solve_bytes(data, width, start, goal)
    if cells > 20000:
        open_cells = cells - data.count(WALL)
        if open_cells * 5 < cells * 3:  # under 60% open
            return solve_bytes(data, width, start, goal)
        # A winding corridor can still hide a path far longer than the
        # Manhattan bound; cap the levels burned before falling back.
        budget = 850
    else:
        budget = cells + 2  # small grids: bit levels are nearly free
    answer = solve_bits(data, rows, width, start, goal, budget)
    if answer is None:
        return solve_bytes(data, width, start, goal)
    return answer


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = ""
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as handle:
        blob = handle.read()
    answers = []
    for maze in blob.rstrip(b"\n").split(b"\n\n"):
        if maze:
            answers.append(str(solve(maze)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as handle:
        handle.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
