"""Small, UI-independent navigation state machine for route following and replanning."""
from __future__ import annotations
from dataclasses import dataclass, field
from time import perf_counter
from .planner import Cell, astar


@dataclass
class Navigator:
    width: int
    height: int
    start_position: Cell
    goal: Cell
    obstacles: set[Cell] = field(default_factory=set)
    path: list[Cell] = field(default_factory=list)
    index: int = 0
    status: str = "idle"
    replans: int = 0
    collisions: int = 0
    started_at: float | None = None
    elapsed_seconds: float = 0.0

    @property
    def position(self) -> Cell:
        return self.path[self.index] if self.path else self.start_position

    def plan(self):
        result = astar(self.width, self.height, self.position, self.goal, self.obstacles)
        if result.found:
            self.path = list(result.path)
            self.index = 0
            self.status = "ready"
        else:
            self.path = []
            self.status = "blocked"
        return result

    def start(self):
        if not self.path:
            result = self.plan()
            if not result.found:
                return False
        self.status = "running"
        self.started_at = perf_counter()
        return True

    def pause(self):
        if self.status == "running":
            self._accumulate_time()
            self.status = "paused"

    def resume(self):
        if self.status == "paused":
            self.started_at = perf_counter()
            self.status = "running"

    def _accumulate_time(self):
        if self.started_at is not None:
            self.elapsed_seconds += perf_counter() - self.started_at
            self.started_at = None

    def step(self):
        """Advance one grid cell; replan before entering a newly blocked cell."""
        if self.status != "running":
            return self.position
        if self.index + 1 >= len(self.path):
            self.status = "arrived"
            self._accumulate_time()
            return self.position
        next_cell = self.path[self.index + 1]
        if next_cell in self.obstacles:
            self.replans += 1
            result = astar(self.width, self.height, self.position, self.goal, self.obstacles)
            if not result.found:
                self.status = "blocked"
                self._accumulate_time()
                return self.position
            self.path, self.index = list(result.path), 0
            if len(self.path) == 1:
                self.status = "arrived"
                self._accumulate_time()
                return self.position
            next_cell = self.path[1]
        if next_cell in self.obstacles:
            self.collisions += 1
            self.status = "blocked"
            return self.position
        self.index += 1
        if self.position == self.goal:
            self.status = "arrived"
            self._accumulate_time()
        return self.position

    def add_obstacle(self, cell: Cell):
        if cell == self.position or cell == self.goal or cell == self.start_position:
            return False
        self.obstacles.add(cell)
        return True

    def stop(self):
        self._accumulate_time()
        self.status = "stopped"
