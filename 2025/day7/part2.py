import copy
import itertools
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np


SOURCE: str = "S"
SPLITTER: str = "^"
BEAM: str = '|'
VOID: str = "."


@dc.dataclass
class Grid:
    lines: np.ndarray
    lines_for_counting: np.ndarray = None
    current_line: int = 1
    split_counter: int = 0

    def __post_init__(self):
        self.lines_for_counting = np.zeros(self.lines.shape)

    @classmethod
    def from_file(cls, file: Path) -> 'Grid':
        with file.open() as f:
            return cls(np.array([list(line.strip('\n')) for line in f.readlines()]))

    def propagation_step(self):
        print(f"Treating line: {self.current_line}")
        for j, c in enumerate(self.lines[self.current_line]):
            if c == SPLITTER:
                if self.lines[self.current_line-1, j] == BEAM:
                    self.split_counter += 1

                    if self.current_line == 10 and j-1==8:
                        print(self.lines_for_counting[self.current_line, j - 1])
                    if self.current_line == 10 and j+1==8:
                        print(self.lines_for_counting[self.current_line, j + 1])

                    if j-1 >= 0:
                        self.lines_for_counting[self.current_line, j-1] += self.lines_for_counting[self.current_line-1, j]
                        # self.lines_for_counting[self.current_line, j-1] += self.lines_for_counting[self.current_line-1, j-1]
                        self.lines[self.current_line, j-1] = BEAM
                    if j+1 < len(self.lines[self.current_line]):
                        self.lines_for_counting[self.current_line, j+1] += self.lines_for_counting[self.current_line-1, j]
                        # self.lines_for_counting[self.current_line, j+1] += self.lines_for_counting[self.current_line-1, j+1]
                        self.lines[self.current_line, j+1] = BEAM

                    if self.current_line == 10 and j-1==8:
                        print(self.lines_for_counting[self.current_line, j - 1])
                    if self.current_line == 10 and j+1==8:
                        print(self.lines_for_counting[self.current_line, j + 1])

            elif c in [VOID, BEAM]:
                if self.lines[self.current_line-1, j] == SOURCE:
                    self.lines_for_counting[self.current_line, j] = 1
                    self.lines[self.current_line, j] = BEAM
                if self.lines[self.current_line-1, j] == BEAM:
                    self.lines_for_counting[self.current_line, j] += self.lines_for_counting[self.current_line-1, j]
                    self.lines[self.current_line, j] = BEAM
            else:
                if self.lines[self.current_line, j-1] != SPLITTER:
                    print(f"Invalid icon: {c} with {self.current_line=} and {j=}")
        self.current_line += 1


    def propagate(self) -> None:
        while self.current_line < len(self.lines):
            self.propagation_step()

    def display(self):
        # print(self.lines)
        print(self.lines_for_counting)

    @property
    def multiverse_count(self) -> int:
        return sum(self.lines_for_counting[-1])

    def __eq__(self, other: 'Grid') -> bool:
        return np.all(self.lines == other.lines)


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    grid = Grid.from_file(file)
    grid.propagate()
    grid.display()
    print(f"{grid.split_counter = }")
    print(f"{grid.multiverse_count = }")

    # solution_file = Path(__file__).parent / "solution_demo"
    # solution = Grid.from_file(solution_file)
    # solution.display()
    #
    # print(f"{(grid == solution)=}")

