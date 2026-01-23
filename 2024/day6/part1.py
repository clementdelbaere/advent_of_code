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

GUARD_DIRECTION = {
    '^': UP,
    'v': DOWN,
    '<': LEFT,
    '>': RIGHT
}

DIRECTION_GUARD = {v: k for k, v in GUARD_DIRECTION.items()}

VOID = '.'
VISITED = 'X'

@dc.dataclass
class Lab:
    map: np.ndarray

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

    def move_guard(self) -> bool:
        position, direction = self.get_guard_position_and_direction()
        self.map[position] = VISITED
        try:
            while self.map[new_position:=(position[0] + direction[0], position[1] + direction[1])] == WALL:
                direction = get_rotation(direction)
        except IndexError:
            return True
        self.map[new_position] = DIRECTION_GUARD[direction]
        return False

    def count_visited(self) -> int:
        return int(np.count_nonzero(self.map == VISITED))

    def print(self):
        for i in range(self.map.shape[0]):
            print(''.join([self.map[i, j] for j in range(self.map.shape[1])]))


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    lab = Lab.from_file(file)
    while not lab.move_guard():
        pass
    print(f"{lab.count_visited()}")
