\
from collections import deque

def adjacent(grid_size: int, row: int, col: int):
    for d_row, d_col in [(-1,0), (1,0), (0,-1), (0,1)]:
        next_row, next_col = row + d_row, col + d_col
        if 0 <= next_row < grid_size and 0 <= next_col < grid_size:
            yield next_row, next_col

class KB:
    def __init__(self, grid_size: int):
        self.n = grid_size
        # Known sets
        self.safe = set([(0, 0)])
        self.pits = set()
        self.not_pit = set([(0, 0)])
        self.wumpus = None
        self.not_wumpus = set([(0, 0)])
        self.visited = set()
        # Observations
        self.breezes = set()
        self.stenches = set()

    def tell(self, cell, percepts):
        """
        FOL-only rules:
          - No breeze at cell -> all neighbors are NOT pits.
          - No stench at cell -> all neighbors are NOT the wumpus.
          - Breezy cell with exactly one unknown neighbor wrt pits -> that neighbor is a PIT.
          - Stenchy cell with exactly one unknown neighbor wrt wumpus -> that neighbor is THE WUMPUS.
          - Any cell that is both not_pit and not_wumpus is SAFE.
        """
        raise NotImplementedError

    def is_safe(self, cell):
        "Return True iff KB entails cell is safe."
        raise NotImplementedError

def _bfs_next_step(kb: KB, start_cell, target_cells):
    """Return the next step along a shortest path through KB-entailed safe cells to the closest target cell."""
    q = deque([start_cell]); parent = {start_cell: None}
    while q:
        current = q.popleft()
        if current in target_cells:
            path = [current]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            path.reverse()
            return path[1] if len(path) > 1 else None
        cur_row, cur_col = current
        for nbr in adjacent(kb.n, cur_row, cur_col):
            if kb.is_safe(nbr) and nbr not in parent:
                parent[nbr] = current
                q.append(nbr)
    return None

def choose_safe_move(kb: KB, agent_cell):
    """
    AI policy (pure KB):
      1) If any adjacent cell is entailed-safe and unvisited, go there.
      2) Else, backtrack through SAFE cells (via BFS) toward the nearest SAFE cell that borders an unvisited cell.
      3) If none remains, return None (stop).
    """
    raise NotImplementedError
