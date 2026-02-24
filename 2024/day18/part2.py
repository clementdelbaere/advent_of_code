import copy
import enum
import itertools
import math
import re
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable, Literal, ClassVar

import numpy as np


Position = tuple[int, int]

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def add(p1: Position, p2: Position) -> Position:
    return p1[0] + p2[0], p1[1] + p2[1]


def subtract(p1: Position, p2: Position) -> Position:
    return p1[0] - p2[0], p1[1] - p2[1]


@dc.dataclass
class Memory:
    size: int
    space: np.ndarray
    bytes: list[Position]

    @cached_property
    def start_position(self) -> Position:
        return 0, 0

    @cached_property
    def end_position(self) -> Position:
        return self.size-1, self.size-1

    @classmethod
    def from_file(cls, file: Path, size: int, number_bytes_fallen: int) -> 'Memory':
        space = np.zeros(shape=(size, size), dtype=bool)
        bytes = []
        with file.open() as f:
            for _ in range(number_bytes_fallen):
                [x, y] = f.readline().strip().split(',')
                bytes.append((x, y))
                space[int(x), int(y)] = True
        return cls(size=size, space=space, bytes=bytes)

    @cached_property
    def max_distance(self) -> int:
        return int(math.pow(self.size, 3))

    @cached_property
    def distance_map(self) -> np.ndarray:
        return np.ones((self.size, self.size), dtype=int) * self.max_distance

    def print(self) -> None:
        print('-' * self.size)
        for i in range(self.size):
            print(''.join([
                '#' if self.space[j, i]
                # else (str(self.distance_map[j, i]) if self.distance_map[j, i] < self.max_distance else '.')
                else ('O' if self.distance_map[j, i] < self.max_distance else '.')
                for j in range(self.size)]))

    def is_in(self, position: Position) -> bool:
        return 0 <= position[0] < self.size and 0 <= position[1] < self.size

    def get_neighbour_not_treated(self, position: Position) -> list[Position]:
        neighbours = []
        for direction in DIRECTIONS:
            if (self.is_in(new_position := add(position, direction))
                and not self.space[*new_position]
                and self.distance_map[*new_position] == self.max_distance):
                neighbours.append(new_position)
        return neighbours

    def find_shortest(self) -> int:
        positions_to_treat = {self.start_position}
        distance = 0
        while len(positions_to_treat) > 0:
            for position in positions_to_treat:
                self.distance_map[*position] = distance
            positions_to_treat = set(itertools.chain(*[self.get_neighbour_not_treated(position) for position in positions_to_treat]))
            distance += 1
        return self.distance_map[*self.end_position]

    def is_finishable(self) -> bool:
        return self.find_shortest() < self.max_distance


if __name__ == '__main__':
    # file, size, starting_bytes_fallen, solution = Path(__file__).parent / "input_demo_1", 7, 12, 22
    file, size, starting_bytes_fallen, solution = Path(__file__).parent / "input_real", 71, 1024, 0

    for number_bytes_fallen in range(starting_bytes_fallen, 4000):
        print(f"\r{number_bytes_fallen=}", flush=True, end='')
        memory = Memory.from_file(file=file, size=size, number_bytes_fallen=number_bytes_fallen)
        if not memory.is_finishable():
            print()
            print(','.join(memory.bytes[-1]))
            break
