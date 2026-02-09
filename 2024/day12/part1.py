import enum
import itertools
import math
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable
import numpy as np


Position = tuple[int, int]


@dc.dataclass
class Region:
    character: str
    indexes: list[Position] = dc.field(default_factory=list)

    @property
    def area(self) -> int:
        return len(self.indexes)

    @property
    def shared_edges(self) -> int:
        count = 0
        for p, q in itertools.product(self.indexes, repeat=2):
            if p != q:
                if (p[0] == q[0] and p[1] == q[1] - 1) or (p[1] == q[1] and p[0] == q[0] - 1):
                    count += 1
        return count

    @property
    def perimeter(self) -> int:
        return 4 * self.area - 2 * self.shared_edges

    def cost(self) -> int:
        return self.area * self.perimeter


@dc.dataclass
class Farm:
    map: np.ndarray
    regions: list[Region] = dc.field(default_factory=list)

    @cached_property
    def shape(self) -> tuple[int, int]:
        return self.map.shape

    def position_valid(self, position) -> bool:
        return 0 <= position[0] < self.shape[0] and 0 <= position[1] < self.shape[1]

    @cached_property
    def assigned_map(self) -> np.ndarray:
        return np.zeros(self.shape, dtype=bool)

    def get_unassigned_position(self) -> Position | None:
        indexes = np.where(~self.assigned_map)
        if len(indexes[0]) == 0:
            return None
        return int(indexes[0][0]), int(indexes[1][0])

    @classmethod
    def from_file(cls, file: Path) -> "Farm":
        with file.open() as f:
            return cls(np.array([list(line.strip()) for line in f.readlines()]))

    def print(self):
        print(self.map)
        for i in range(self.shape[0]):
            print(''.join([self.map[i, j] for j in range(self.shape[1])]))

    def create_regions(self):
        while (unassigned_position := self.get_unassigned_position()) is not None:
            new_region = Region(character=str(self.map[*unassigned_position]))
            to_visit = [unassigned_position]
            while len(to_visit) != 0:
                garden_to_test = to_visit.pop()
                if self.position_valid(garden_to_test) and self.map[*garden_to_test] == new_region.character and garden_to_test not in new_region.indexes:
                    new_region.indexes.append(garden_to_test)
                    self.assigned_map[*garden_to_test] = True
                    for di, dj in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                        to_visit.append((garden_to_test[0] + di, garden_to_test[1] + dj))
            self.regions.append(new_region)

    def get_cost(self) -> int:
        return sum(map(Region.cost, self.regions))


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo_1"
    # file = Path(__file__).parent / "input_demo_2"
    # file = Path(__file__).parent / "input_demo_3"
    file = Path(__file__).parent / "input_real"

    farm = Farm.from_file(file)
    farm.print()
    farm.create_regions()
    print(f"{farm.get_cost()=}")
