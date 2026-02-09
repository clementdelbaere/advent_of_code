import enum
import itertools
import math
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable
import numpy as np


Position = tuple[int, int]


def dist(a: Position, b: Position) -> int:
    return (a[0] - b[0])**2 + (a[1] - b[1])**2


def is_on_line(p1: Position, p2: Position, p3: Position) -> bool:
    return (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p2[1] - p1[1]) * (p3[0] - p1[0]) == 0


def is_antinode(antenna_1: Position, antenna_2: Position, antinode: Position) -> bool:
    if is_on_line(antenna_1, antenna_2, antinode):
        d1 = dist(antenna_1, antinode)
        d2 = dist(antenna_2, antinode)
        return d1 == 4 * d2 or d2 == 4 * d1
    return False


@dc.dataclass
class Map:
    map: np.ndarray

    @classmethod
    def from_file(cls, file: Path) -> "Map":
        with file.open() as f:
            return cls(map=np.array([[c if c!='.' else None for c in line.strip()] for line in f.readlines()]))

    @cached_property
    def shape(self) -> tuple[int, int]:
        return self.map.shape

    @cached_property
    def antennas(self) -> dict[str, list[Position]]:
        return {
            frequency: [tuple(line) for line in np.array(np.where(self.map == frequency)).transpose().tolist()]
            for frequency in set(self.map[np.where(self.map != None)])
        }

    def find_antinode(self) -> set[Position]:
        antinodes = set()
        for pos in itertools.product(range(self.shape[0]), range(self.shape[1])):
            for frequency, indexes in self.antennas.items():
                for antenna1, antenna2 in itertools.combinations(indexes, 2):
                    if is_antinode(antenna1, antenna2, pos):
                        antinodes.add(pos)
        return antinodes

    def print(self, antinodes: set[Position] = set()):
        print(self.map.tolist())
        for i in range(self.shape[0]):
            print(''.join([self.map[i, j] or ('#' if (i, j) in antinodes else '.') for j in range(self.shape[1])]))



if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    map = Map.from_file(file)
    antinodes = map.find_antinode()
    map.print()
    print(f"{len(antinodes)} antinodes")

