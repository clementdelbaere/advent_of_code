import enum
import itertools
import math
import re
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable, Literal, ClassVar
import numpy as np


ROBOT = "@"
VOID = "."
BOX = "O"
WALL = "#"


UP = '^'
DOWN = 'v'
LEFT = '<'
RIGHT = '>'


DIRECTIONS = {
    UP: (-1, 0),
    DOWN: (1, 0),
    LEFT: (0, -1),
    RIGHT: (0, 1),
}


Position = tuple[int, int]


def add(p1: Position, p2: Position) -> Position:
    return p1[0] + p2[0], p1[1] + p2[1]

def subtract(p1: Position, p2: Position) -> Position:
    return p1[0] - p2[0], p1[1] - p2[1]


@dc.dataclass
class Room:
    map: np.ndarray

    @classmethod
    def from_file(cls, lines: Iterable[str]) -> 'Room':
        return cls(np.array([list(l.strip()) for l in lines]))

    @property
    def robot_position(self) -> Position:
        return tuple(map(int, np.array(np.where(self.map == ROBOT)).flatten()))

    def move(self, direction: str) -> bool:
        position = self.robot_position
        while self.map[*position] in [BOX, ROBOT]:
            position = add(position, DIRECTIONS[direction])
        if self.map[*position] == WALL:
            print("Cannot move")
            return False
        if self.map[*position] != VOID:
            raise RuntimeError("This should not happen")
        # Move
        while self.map[*position] != ROBOT:
            self.map[*position] = BOX
            position = subtract(position, DIRECTIONS[direction])
        self.map[*position] = VOID
        self.map[*add(position, DIRECTIONS[direction])] = ROBOT
        return True

    @property
    def value(self) -> int:
        boxes = np.where(self.map == BOX)
        return 100 * sum(boxes[0]) + sum(boxes[1])

    def print(self):
        for i in range(self.map.shape[0]):
            print(''.join([self.map[i, j] for j in range(self.map.shape[1])]))


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 2028
    # file, solution = Path(__file__).parent / "input_demo_2", 10092
    file, solution = Path(__file__).parent / "input_real", 0

    map_lines, movement_lines = [], []

    with file.open() as f:
        while (line := f.readline()).strip() != '':
            map_lines.append(line)
        while (line := f.readline()).strip() != '':
            movement_lines.append(line.strip())
    movements = ''.join(movement_lines)

    room = Room.from_file(map_lines)

    room.print()
    for movement in movements:
        print(f"Apply movement {movement}")
        # input(f"Apply movement {movement}")
        room.move(movement)
        # room.print()
    print(f"{room.value=}")
    print(f"{room.value==solution}")
