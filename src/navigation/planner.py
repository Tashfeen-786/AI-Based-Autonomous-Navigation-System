"""Deterministic A* search on a four-connected occupancy grid."""
from __future__ import annotations

from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from time import perf_counter
from typing import Iterable

Cell = tuple[int, int]  # (column, row)


@dataclass(frozen=True)
class PlanResult:
    found: bool
    path: tuple[Cell, ...]
    explored: frozenset[Cell]
    planning_ms: float
    reason: str = ""

    @property
    def path_length(self) -> int:
        return max(0, len(self.path) - 1)

    def as_dict(self) -> dict:
        return {
            "found": self.found,
            "path": [list(cell) for cell in self.path],
            "explored": [list(cell) for cell in sorted(self.explored, key=lambda p: (p[1], p[0]))],
            "explored_count": len(self.explored),
            "path_length": self.path_length,
            "planning_ms": round(self.planning_ms, 3),
            "reason": self.reason,
        }


def astar(width: int, height: int, start: Cell, goal: Cell,
          obstacles: Iterable[Cell]) -> PlanResult:
    """Find an optimal four-directional path using Manhattan distance.

    Cells are (x, y), the origin is top-left, and movement cost is 1 per cell.
    Invalid dimensions/coordinates are reported as a normal no-path result.
    """
    started = perf_counter()
    try:
        blocked = {tuple(cell) if isinstance(cell, list) else cell for cell in obstacles}
    except (TypeError, ValueError):
        blocked = set()
        malformed_obstacles = True
    else:
        malformed_obstacles = any(not isinstance(cell, tuple) or len(cell) != 2 for cell in blocked)

    def result(found: bool, path=(), explored=frozenset(), reason="") -> PlanResult:
        return PlanResult(found, tuple(path), frozenset(explored),
                          (perf_counter() - started) * 1000, reason)

    if not isinstance(width, int) or not isinstance(height, int) or width < 1 or height < 1 or width > 500 or height > 500:
        return result(False, reason="Grid dimensions must be between 1 and 500 cells.")
    if malformed_obstacles or any(len(cell) != 2 or any(not isinstance(v, int) or isinstance(v, bool) for v in cell) for cell in blocked):
        return result(False, reason="Obstacle cells must be integer grid coordinates.")

    def valid(cell: Cell) -> bool:
        return (isinstance(cell, (tuple, list)) and len(cell) == 2
                and all(isinstance(v, int) and not isinstance(v, bool) for v in cell)
                and 0 <= cell[0] < width and 0 <= cell[1] < height)

    if not valid(start) or not valid(goal):
        return result(False, reason="Start and goal must be valid in-bounds grid coordinates.")
    start, goal = tuple(start), tuple(goal)
    if start in blocked:
        return result(False, reason="The start position is occupied by an obstacle.")
    if goal in blocked:
        return result(False, reason="The destination is occupied by an obstacle.")
    if start == goal:
        return result(True, (start,), reason="Start is already at the destination.")

    def heuristic(cell: Cell) -> int:
        return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])

    frontier = []
    sequence = count()
    heappush(frontier, (heuristic(start), 0, next(sequence), start))
    came_from: dict[Cell, Cell] = {}
    cost_so_far: dict[Cell, int] = {start: 0}
    explored: set[Cell] = set()
    directions = ((0, -1), (1, 0), (0, 1), (-1, 0))

    while frontier:
        _, cost, _, current = heappop(frontier)
        if cost != cost_so_far.get(current):
            continue
        explored.add(current)
        if current == goal:
            path = [goal]
            while path[-1] != start:
                path.append(came_from[path[-1]])
            path.reverse()
            return result(True, path, explored)
        for dx, dy in directions:
            neighbor = (current[0] + dx, current[1] + dy)
            if not (0 <= neighbor[0] < width and 0 <= neighbor[1] < height) or neighbor in blocked:
                continue
            new_cost = cost + 1
            if new_cost < cost_so_far.get(neighbor, 1 << 60):
                cost_so_far[neighbor] = new_cost
                came_from[neighbor] = current
                heappush(frontier, (new_cost + heuristic(neighbor), new_cost, next(sequence), neighbor))

    return result(False, explored=explored, reason="No traversable route connects the selected start and destination.")
