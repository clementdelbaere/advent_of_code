import copy
import enum
import itertools
import math
import re
from collections import defaultdict
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from pprint import pprint
from typing import Callable, Iterable, Literal, ClassVar

import numpy as np


VOID = '.'
WALL = '#'
START = 'S'
END = 'E'


Position = tuple[int, int]

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def add(p1: Position, p2: Position) -> Position:
    return p1[0] + p2[0], p1[1] + p2[1]


def subtract(p1: Position, p2: Position) -> Position:
    return p1[0] - p2[0], p1[1] - p2[1]


Cheat = tuple[Position, Position]


@dc.dataclass(frozen=True)
class Maze:
    plan: np.ndarray
    cheat: Cheat = None

    def __post_init__(self):
        self.start_position
        self.end_position
        if self.cheat:
            self.plan[*self.cheat[0]] = VOID
            self.plan[*self.cheat[1]] = VOID

    @classmethod
    def from_file(cls, file: Path, cheat: Cheat=None) -> 'Maze':
        with file.open() as f:
            return cls(plan=np.array([list(line.strip()) for line in f.readlines()]), cheat=cheat)

    @cached_property
    def shape(self) -> tuple[int, int]:
        return self.plan.shape

    @cached_property
    def start_position(self) -> Position:
        return tuple(map(int, np.array(np.where(self.plan == START)).flatten()))

    @cached_property
    def end_position(self) -> Position:
        return tuple(map(int, np.array(np.where(self.plan == END)).flatten()))

    def print(self) -> None:
        print('-' * self.shape[1])
        for i in range(self.shape[0]):
            print(''.join([str(self.plan[i, j]) for j in range(self.shape[1])]))

    @cached_property
    def max_distance(self) -> int:
        return int(math.prod(self.shape) * 2)

    @cached_property
    def distance_map(self) -> np.ndarray:
        return np.ones(self.shape, dtype=int) * self.max_distance

    def is_in(self, position: Position) -> bool:
        return 0 <= position[0] < self.shape[0] and 0 <= position[1] < self.shape[1]

    def get_neighbour_not_treated(self, position: Position) -> list[Position]:
        neighbours = []
        for direction in DIRECTIONS:
            if (self.is_in(new_position := add(position, direction))
                and self.plan[*new_position] != WALL
                and self.distance_map[*new_position] == self.max_distance):
                neighbours.append(new_position)
        return neighbours

    def find_shortest(self) -> int | None:
        positions_to_treat: set[Position] = {self.start_position}
        distance = 0
        while len(positions_to_treat) > 0:
            for position in positions_to_treat:
                self.distance_map[*position] = distance
                if self.distance_map[*self.end_position] < self.max_distance:
                    return self.distance_map[*self.end_position] if self.cheat is None or self.distance_map[*self.cheat[1]] > self.distance_map[*self.cheat[0]] else math.inf
            positions_to_treat = set(itertools.chain(*[self.get_neighbour_not_treated(position) for position in positions_to_treat]))
            distance += 1
        return None

    def get_possible_cheats(self) -> set[Cheat]:
        cheats = set()
        for start_position in itertools.product(range(self.shape[0]), range(self.shape[1])):
            if self.plan[*start_position] != WALL:
                for direction in DIRECTIONS:
                    if self.plan[(end_position:=add(start_position, direction))] == WALL:
                        cheats.add((start_position, end_position))
        return cheats


solutions_demo = {
    2: 14,
    4: 14,
    6: 2,
    8: 4,
    10: 2,
    12: 3,
    20: 1,
    36: 1,
    38: 1,
    40: 1,
    64: 1,
}


if __name__ == '__main__':
    file, solution = Path(__file__).parent / "input_demo_1", solutions_demo
    # file, solution = Path(__file__).parent / "input_real", {}

    maze = Maze.from_file(file)
    maze.print()
    initial_value = maze.find_shortest()
    print(f"No cheat time: {initial_value}")

    shortests = defaultdict(lambda: [])
    counter = 0
    cheats = maze.get_possible_cheats()
    print(f"{len(cheats) = }")
    for i, cheat in enumerate(cheats):
        maze = Maze.from_file(file, cheat)
        print(f"\rTesting: {counter=} (maze: {i})", flush=True, end='')
        if initial_value - (shortest:=maze.find_shortest()) >= 100:
            shortests[int(initial_value - shortest)].append(cheat)
            counter += 1

    for k, v in shortests.items():
        assert v == solution[k]

    print(f"{counter = }")

