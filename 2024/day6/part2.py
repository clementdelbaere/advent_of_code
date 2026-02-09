import copy
import time
from functools import cached_property
from pathlib import Path
import dataclasses as dc
import numpy as np

Position = tuple[int, int]
Direction = tuple[int, int]

UP: Direction = (-1, 0)
DOWN: Direction = (1, 0)
LEFT: Direction = (0, -1)
RIGHT: Direction = (0, 1)

ROTATIONS = (UP, RIGHT, DOWN, LEFT)

def get_rotation(direction: Direction) -> Direction:
    return ROTATIONS[(ROTATIONS.index(direction) + 1) % len(ROTATIONS)]

WALL = '#'
# NEW_WALL = 'O'

GUARD_DIRECTION = {
    '^': UP,
    'v': DOWN,
    '<': LEFT,
    '>': RIGHT
}

REVERSE_GUARD_DIRECTION = {v: k for k, v in GUARD_DIRECTION.items()}

GUARD_TRAJECTORY = {
    'Z': UP,
    'Q': LEFT,
    'S': DOWN,
    'D': RIGHT,
}

REVERSE_GUARD_TRAJECTORY = {v: k for k, v in GUARD_TRAJECTORY.items()}

VOID = '.'


@dc.dataclass
class Lab:
    map: np.ndarray

    @cached_property
    def shape(self) -> tuple[int, int]:
        return self.map.shape

    @classmethod
    def from_file(cls, path: Path) -> 'Lab':
        with path.open() as f:
            return cls(map=np.array([list(line.strip()) for line in f.readlines()]))

    def get_guard_position_and_direction(self) -> tuple[Position, Direction]:
        position, direction = None, None
        for guard in GUARD_DIRECTION:
            try:
                position = np.where(self.map == guard)
                position = position[0][0], position[1][0]
                direction = GUARD_DIRECTION[guard]
                break
            except IndexError:
                position = None
                direction = None
        assert position is not None, direction is not None
        return position, direction

    def get_next_position(self, position: Position, direction: Direction) -> Position:
        i, j = None, None
        if direction == RIGHT:
            cols = np.where(self.map[position[0], position[1]+1:] == WALL)[0]
            if len(cols):
                i, j = position[0], position[1] + min(cols)
            else:
                i, j = position[0], self.shape[1] - 1
        elif direction == LEFT:
            cols = np.where(self.map[position[0], :position[1]] == WALL)[0]
            if len(cols):
                i, j = position[0], max(cols) + 1
            else:
                i, j = position[0], 0
        elif direction == DOWN:
            cols = np.where(self.map[position[0]+1:, position[1]] == WALL)[0]
            if len(cols):
                i, j = position[0] + min(cols), position[1]
            else:
                i, j = self.shape[0] - 1, position[1]
        elif direction == UP:
            cols = np.where(self.map[:position[0]:, position[1]] == WALL)[0]
            if len(cols):
                i, j = max(cols) + 1, position[1]
            else:
                i, j = 0, position[1]
        return i, j

    def get_next_direction(self, position: Position, direction: Direction) -> Direction:
        while self.map[(position[0] + direction[0], position[1] + direction[1])] == WALL:
            direction = get_rotation(direction)
        return direction

    visited_indexes: set[Position] = dc.field(default_factory=set)
    def add_visited_indexes(self, p1: Position, p2: Position) -> None:
        if p1[0] == p2[0]:
            for j in range(min(p1[1], p2[1]), max(p1[1], p2[1]) + 1):
                self.visited_indexes.add((p1[0], j))
        elif p1[1] == p2[1]:  # segment horizontal
            for i in range(min(p1[0], p2[0]), max(p1[0], p2[0]) + 1):
                self.visited_indexes.add((i, p1[1]))
        else:
            raise ValueError

    def fast_move_and_find_loop(self, display: bool) -> bool:
        while True:
            if display:
                self.print()
            position, direction = self.get_guard_position_and_direction()
            # Translation
            new_position = self.get_next_position(position, direction)
            self.add_visited_indexes(position, new_position)
            # End of map
            if not all((
                0 <= new_position[0] + direction[0] < self.shape[0],
                0 <= new_position[1] + direction[1] < self.shape[1],
            )):
                # print('Exiting map')
                return False
            # Rotation
            new_direction = self.get_next_direction(new_position, direction)

            if self.map[new_position] == REVERSE_GUARD_TRAJECTORY[new_direction]:
                # print('Loop detected')
                return True

            self.map[position] = REVERSE_GUARD_TRAJECTORY[direction]
            self.map[new_position] = REVERSE_GUARD_DIRECTION[new_direction]

    def get_children(self) -> list['Lab']:
        init_map = copy.deepcopy(self.map)
        self.fast_move_and_find_loop(display=False)
        children = []
        for index in self.visited_indexes:
            if init_map[*index] == VOID:
                child = Lab(map=copy.deepcopy(init_map))
                child.map[*index] = WALL
                children.append(child)
        return children

    def print(self):
        print('--------------------')
        for i in range(self.map.shape[0]):
            print(''.join([self.map[i, j] for j in range(self.map.shape[1])]))


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    # file = Path(__file__).parent / "input_demo_loop"
    file = Path(__file__).parent / "input_real"

    lab = Lab.from_file(file)
    counter = 0
    for child in lab.get_children():
        if child.fast_move_and_find_loop(display=False):
            counter += 1
            print(f"\rNumber of possible block: {counter}", flush=True, end='')