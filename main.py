"""Fastest maze shortest-path solver.

Reads the single input file in /input, solves every maze in it with a
level-by-level bidirectional BFS over a padded byte grid, and writes one
answer per maze to the matching file in /output.  If /input does not
exist, falls back to stdin/stdout (handy for local testing).

Each maze is a rectangle of '#', '.', 'S' and 'E' cells.  The answer is
the fewest 4-directional moves from S to E, or -1 when E is unreachable.
"""

import os
import sys

WALL = 35   # '#'
OPEN = 46   # '.'
MARK_A = 97  # 'a' -- visited by the search starting at S
MARK_B = 98  # 'b' -- visited by the search starting at E


def solve_maze(maze):
    """Return the shortest S->E distance for one maze (bytes), or -1."""
    rows = maze.split(b"\n")
    while rows and not rows[-1]:
        rows.pop()
    if not rows:
        return -1
    cols = len(rows[0])
    nrows = len(rows)

    # Locate S and E in the raw bytes.  Rows are rectangular and joined
    # by single newlines, so an index decomposes with stride cols + 1.
    s_idx = maze.find(b"S")
    e_idx = maze.find(b"E")
    s_row, s_col = divmod(s_idx, cols + 1)
    e_row, e_col = divmod(e_idx, cols + 1)

    # Open-grid shortcut: with no walls the Manhattan distance is the
    # answer.  The containment test is a C-speed scan that stops at the
    # first wall, so it costs almost nothing on walled mazes.
    if b"#" not in maze:
        return abs(s_row - e_row) + abs(s_col - e_col)

    # Build a padded grid: a one-cell wall border on every side means
    # neighbour offsets never leave the buffer and need no bounds checks.
    width = cols + 2
    grid = bytearray(b"#" * (width * (nrows + 2)))
    offset = width + 1
    for row in rows:
        grid[offset:offset + cols] = row
        offset += width

    start = (s_row + 1) * width + s_col + 1
    goal = (e_row + 1) * width + e_col + 1
    grid[start] = MARK_A
    grid[goal] = MARK_B

    # Frontiers hold flat grid indices; every cell in a frontier is at
    # the same distance (dist_a / dist_b) from its origin.  Cells are
    # marked when enqueued, so each cell is processed at most once and
    # the only unvisited open byte left in the grid is '.'.
    front_a = [start]
    front_b = [goal]
    dist_a = 0
    dist_b = 0

    # Expand the smaller frontier one whole level at a time.  When an
    # expansion touches the other side's marker, that cell must still be
    # in the other frontier (had it been expanded earlier, it would have
    # claimed this cell or detected the meeting then), so its distance
    # is exactly the other side's current level and the sum below is the
    # true shortest path length.  The two directions are written out
    # separately to keep the inner loop free of tuple packing.
    g = grid
    w = width
    open_cell = OPEN
    mark_a = MARK_A
    mark_b = MARK_B
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            dist_a += 1
            total = dist_a + dist_b
            nxt = []
            append = nxt.append
            for pos in front_a:
                n = pos - 1
                c = g[n]
                if c == open_cell:
                    g[n] = mark_a
                    append(n)
                elif c == mark_b:
                    return total
                n = pos + 1
                c = g[n]
                if c == open_cell:
                    g[n] = mark_a
                    append(n)
                elif c == mark_b:
                    return total
                n = pos - w
                c = g[n]
                if c == open_cell:
                    g[n] = mark_a
                    append(n)
                elif c == mark_b:
                    return total
                n = pos + w
                c = g[n]
                if c == open_cell:
                    g[n] = mark_a
                    append(n)
                elif c == mark_b:
                    return total
            front_a = nxt
        else:
            dist_b += 1
            total = dist_a + dist_b
            nxt = []
            append = nxt.append
            for pos in front_b:
                n = pos - 1
                c = g[n]
                if c == open_cell:
                    g[n] = mark_b
                    append(n)
                elif c == mark_a:
                    return total
                n = pos + 1
                c = g[n]
                if c == open_cell:
                    g[n] = mark_b
                    append(n)
                elif c == mark_a:
                    return total
                n = pos - w
                c = g[n]
                if c == open_cell:
                    g[n] = mark_b
                    append(n)
                elif c == mark_a:
                    return total
                n = pos + w
                c = g[n]
                if c == open_cell:
                    g[n] = mark_b
                    append(n)
                elif c == mark_a:
                    return total
            front_b = nxt
    # A frontier emptied without the searches meeting: unreachable.
    return -1


def solve(data):
    """Solve every maze in the input bytes; return the output bytes."""
    if b"\r" in data:
        data = data.replace(b"\r\n", b"\n")
    answers = []
    append = answers.append
    for maze in data.split(b"\n\n"):
        if maze.strip():
            append(str(solve_maze(maze.strip(b"\n"))))
    return ("\n".join(answers) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        stem = name.rsplit(".", 1)[0] if "." in name else name
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", stem + ".out"), "wb") as fh:
            fh.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
