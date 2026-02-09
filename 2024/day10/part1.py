import enum
import itertools
import math
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable
import numpy as np


Position = tuple[int, int]


@dc.dataclass(frozen=True)
class TopoMap:
    map: np.ndarray

    @cached_property
    def shape(self) -> tuple[int, int]:
        return self.map.shape

    @classmethod
    def from_file(cls, file: Path) -> 'Map':
        with file.open() as f:
            return cls(np.array([list(map(int, line.strip())) for line in f.readlines()]))

    def print(self, path_ids: list[Position] = None):
        print(self.map)
        if path_ids is None:
            path_ids = list(itertools.product(range(self.shape[0]), range(self.shape[1])))
        for i in range(self.shape[0]):
            print(''.join([str(self.map[i, j]) if (i, j) in path_ids else '.' for j in range(self.shape[1])]))

    @cached_property
    def trailheads(self) -> dict[Position, set[Position]]:
        return {
            position: set()
            for position in itertools.product(range(self.shape[0]), range(self.shape[1]))
            if self.map[*position] == 0
        }

    def get_next_move(self, position: Position) -> list[Position]:
        next_moves = []
        for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_position = position[0] + di, position[1] + dj
            if (0 <= new_position[0] < self.shape[0]
                and 0 <= new_position[1] < self.shape[1]
                and self.map[*new_position] == self.map[*position] + 1):
                next_moves.append(new_position)
        return next_moves

    def _propagate_trail(self, origin: Position, current: Position) -> None:
        if self.map[*current] == 9:
            self.trailheads[origin].add(current)
            return
        for next_position in self.get_next_move(current):
            self._propagate_trail(origin, next_position)

    def propagate_all_trails(self):
        for head in self.trailheads:
            self._propagate_trail(origin=head, current=head)

if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    topo_map = TopoMap.from_file(file)
    topo_map.propagate_all_trails()
    print(topo_map.trailheads)
    print(sum(map(len, topo_map.trailheads.values())))
    # topo_map.print()

