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

BOX_LEFT = "["
BOX_RIGHT = "]"


SCALED_ICON = {
    WALL: WALL + WALL,
    BOX: BOX_LEFT + BOX_RIGHT,
    VOID: VOID + VOID,
    ROBOT: ROBOT + VOID
}


def scale_line(l: str) -> str:
    for small, big in SCALED_ICON.items():
        l = l.replace(small, big)
    return l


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
        return cls(np.array([list(scale_line(l.strip())) for l in lines]))

    @property
    def robot_position(self) -> Position:
        return tuple(map(int, np.array(np.where(self.map == ROBOT)).flatten()))

    def move(self, direction: str) -> bool:
        positions = [[self.robot_position]]
        while any(self.map[*position] in [BOX_LEFT, BOX_RIGHT, ROBOT] for position in positions[-1]):
            new_positions = []
            for position in positions[-1]:
                if self.map[*position] == ROBOT:
                    new_positions.append(add(position, DIRECTIONS[direction]))
                elif self.map[*position] == BOX_LEFT:
                    for new_position in [add(position, DIRECTIONS[direction]), add(add(position, DIRECTIONS[direction]), DIRECTIONS[RIGHT])]:
                        if new_position not in positions[-1]:
                            new_positions.append(new_position)
                elif self.map[*position] == BOX_RIGHT:
                    for new_position in [add(position, DIRECTIONS[direction]), add(add(position, DIRECTIONS[direction]), DIRECTIONS[LEFT])]:
                        if new_position not in positions[-1]:
                            new_positions.append(new_position)
                elif self.map[*position] == VOID:
                    pass
                elif self.map[*position] == WALL:
                    print("Cannot move")
                    return False
                else:
                    raise NotImplementedError()
            if any(self.map[*position] == WALL for position in new_positions):
                    print("Cannot move")
                    return False
            positions.append(new_positions)

        to_move = []
        # Move
        while len(positions) > 1:
            to_move.extend(positions.pop(-1))
        to_move_index_values = [
            (position, self.map[*subtract(position, DIRECTIONS[direction])]) for position in to_move
        ]
        for position, value in to_move_index_values:
            self.map[*position] = value
            if (old_position := subtract(position, DIRECTIONS[direction])) not in to_move:
                self.map[*old_position] = VOID
        assert len(positions[-1]) == 1
        self.map[*positions[0][0]] = VOID
        return True

    @property
    def value(self) -> int:
        boxes = np.where(self.map == BOX_LEFT)
        return 100 * sum(boxes[0]) + sum(boxes[1])

    def print(self):
        for i in range(self.map.shape[0]):
            print(''.join([self.map[i, j] for j in range(self.map.shape[1])]))


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 0
    # file, solution = Path(__file__).parent / "input_demo_2", 9021
    # file, solution = Path(__file__).parent / "input_demo_3", 618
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
