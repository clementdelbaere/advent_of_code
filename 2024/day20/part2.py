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
from typing import Callable, Iterable, Literal, ClassVar, Mapping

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


def get_cheat_distance(cheat: Cheat) -> int:
    diff = subtract(cheat[0], cheat[1])
    return abs(diff[0]) + abs(diff[1])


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

    def print(self, destination: Position, show_distances: bool = False) -> None:
        print('-' * self.shape[1])
        for i in range(self.shape[0]):
            if show_distances:
                print(''.join([
                str(self.plan[i, j])*(len(str(self.max_distance)) if show_distances else 1) if (not show_distances or self.distance_map[destination][i, j]==self.max_distance) else str(self.distance_map[destination][i, j]).zfill(len(str(self.max_distance)))
                for j in range(self.shape[1])]))

    @cached_property
    def max_distance(self) -> int:
        return int(math.prod(self.shape) * 2)

    @cached_property
    def distance_map(self) -> dict[Position, np.ndarray]:
        return {p: np.ones(self.shape, dtype=int) * self.max_distance for p in [self.start_position, self.end_position]}

    def is_in(self, position: Position) -> bool:
        return 0 <= position[0] < self.shape[0] and 0 <= position[1] < self.shape[1]

    def get_neighbour_not_treated(self, position: Position, destination: Position) -> list[Position]:
        neighbours = []
        for direction in DIRECTIONS:
            if (
                    (
                            (self.is_in(new_position := add(position, direction)) and self.plan[*new_position] != WALL)
                            or new_position == (self.end_position if destination == self.start_position else self.start_position)
                    )
                and self.distance_map[destination][*new_position] == self.max_distance):
                neighbours.append(new_position)
        return neighbours

    def find_shortest(self, start_position: Position, destination: Position, display: bool = False) -> int | None:
        positions_to_treat: set[Position] = {start_position}
        distance = 0
        while len(positions_to_treat) > 0:
            for position in positions_to_treat:
                self.distance_map[destination][*position] = distance
                if self.distance_map[destination][*destination] < self.max_distance:
                    if display:
                        self.print(destination, show_distances=True)
                    return int(self.distance_map[destination][*destination])
            positions_to_treat = set(itertools.chain(*[self.get_neighbour_not_treated(position, destination) for position in positions_to_treat]))
            distance += 1
        return None

    def get_possible_cheats(self) -> set[Cheat]:
        walkable_positions, wall_positions = [], []
        for position in itertools.product(range(self.shape[0]), range(self.shape[1])):
            if self.plan[*position] == WALL:
                wall_positions.append(position)
            else:
                walkable_positions.append(position)
        return set(
            cheat
            for cheat in itertools.product(walkable_positions, walkable_positions)
            if get_cheat_distance(cheat) <= 20
            and cheat[0] != cheat[1]
        )

    def get_shorter_mapping(self, threshold: int) -> dict[int, int]:
        no_cheat_shortest = self.find_shortest(self.start_position, self.end_position, display=False)
        assert self.find_shortest(self.end_position, self.start_position, display=False) == no_cheat_shortest
        print(f"{no_cheat_shortest=}")
        cheats_mapping = defaultdict(lambda: [])
        possible_cheats = self.get_possible_cheats()
        n=len(possible_cheats)
        for i, cheat in enumerate(possible_cheats):
            print(f"\r{i}/{n}", flush=True, end='')
            start_to_cheat = int(self.distance_map[self.end_position][cheat[0]])
            cheat_to_end = int(self.distance_map[self.start_position][cheat[1]])
            distance = start_to_cheat + get_cheat_distance(cheat) + cheat_to_end
            if distance <= no_cheat_shortest - threshold:
                cheats_mapping[no_cheat_shortest - distance].append(cheat)
        print()
        return {k: len(v) for k, v in sorted(cheats_mapping.items())}


solutions_demo = {
    50: 32,
    52: 31,
    54: 29,
    56: 39,
    58: 25,
    60: 23,
    62: 20,
    64: 19,
    66: 12,
    68: 14,
    70: 12,
    72: 22,
    74: 4,
    76: 3,
}


if __name__ == '__main__':
    # file, solution, threshold = Path(__file__).parent / "input_demo_1", solutions_demo, 50
    file, solution, threshold = Path(__file__).parent / "input_real", {}, 100

    maze = Maze.from_file(file)

    shorter_mapping = maze.get_shorter_mapping(threshold=threshold)

    print(shorter_mapping)

    for k, v in shorter_mapping.items():
        if v == 1:
            print(f"There is one cheat that saves {k} picoseconds.")
        else:
            print(f"There are {v} cheats that save {k} picoseconds.")

    for k, v in solution.items():
        assert v == shorter_mapping[k]

    # assert sum(solution.values())==sum(shorter_mapping.values())
    print(sum(shorter_mapping.values()))
