import itertools
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np


class Icon(str, Enum):
    PAPER = "@"
    REACHABLE = 'x'
    VOID = "."


neighbours = (
    (-1, -1),
    (-1, 0),
    (-1, 1),
    (0, -1),
    (0, 1),
    (1, -1),
    (1, 0),
    (1, 1),
)


REACHABILITY_LIMIT = 4


@dc.dataclass
class Grid:
    lines: np.ndarray

    @classmethod
    def from_lines_str(cls, lines: list[str]):
        return cls(np.array([list(line.strip()) for line in lines]))

    def mark_reachable(self):
        # for i, j in itertools.product(range(self.lines.shape[0]), range(self.lines.shape[1])):
        #     paper_counter = 0
        #     for di, dj in neighbours:
        #         if 0 <= (m := i + di) < self.lines.shape[0] and 0 <= (n := j + dj) < self.lines.shape[1]:
        #             if self.lines[m, n] in [Icon.REACHABLE, Icon.PAPER]:
        #                 paper_counter += 1
        #     if paper_counter < REACHABILITY_LIMIT:
        #         for di, dj in neighbours:
        #             if 0 <= (m := i + di) < self.lines.shape[0] and 0 <= (n := j + dj) < self.lines.shape[1]:
        #                 if self.lines[m, n] == Icon.PAPER:
        #                     self.lines[m, n] = Icon.REACHABLE.value
        #     print(i, j)
        #     print(paper_counter)
        #     print(grid.lines)
        for i, j in itertools.product(range(self.lines.shape[0]), range(self.lines.shape[1])):
            paper_counter = 0
            if self.lines[i, j] == Icon.PAPER:
                for di, dj in neighbours:
                    if 0 <= (m := i + di) < self.lines.shape[0] and 0 <= (n := j + dj) < self.lines.shape[1]:
                        if self.lines[m, n] in [Icon.REACHABLE, Icon.PAPER]:
                            paper_counter += 1
                if paper_counter < REACHABILITY_LIMIT:
                    self.lines[i, j] = Icon.REACHABLE.value

    def number_reachable(self):
        counter = 0
        for i, j in itertools.product(range(self.lines.shape[0]), range(self.lines.shape[1])):
            if self.lines[i, j] == Icon.REACHABLE:
                counter += 1
        return counter

    def __eq__(self, other):
        return np.all(self.lines == other.lines)


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    solution_file = Path(__file__).parent / "solution_demo"
    file = Path(__file__).parent / "input_real"

    with open(file) as f:
        grid = Grid.from_lines_str(f.readlines())
    with open(solution_file) as f:
        solution_grid = Grid.from_lines_str(f.readlines())

    grid.mark_reachable()
    print(grid.number_reachable())

    # print(grid.lines)
    # print(solution_grid.lines)
    print(grid == solution_grid)
