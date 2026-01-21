import itertools
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np


class Icon(str, Enum):
    SOURCE = "S"
    SPLITTER = "^"
    BEAM = '|'
    VOID = "."


@dc.dataclass
class Grid:
    lines: np.ndarray
    current_line: int = 1
    split_counter: int = 0

    @classmethod
    def from_file(cls, file: Path) -> 'Grid':
        with file.open() as f:
            return cls(np.array([list(line.strip('\n')) for line in f.readlines()]))

    def propagation_step(self):
        print(f"Treating line: {self.current_line}")
        for i, c in enumerate(self.lines[self.current_line]):
            match c:
                case Icon.SPLITTER:
                    if self.lines[self.current_line-1, i] == Icon.BEAM:
                        self.split_counter += 1
                        if i-1 >= 0:
                            self.lines[self.current_line, i-1] = Icon.BEAM.value
                        if i+1 < len(self.lines[self.current_line]):
                            self.lines[self.current_line, i+1] = Icon.BEAM.value
                case Icon.VOID:
                    if self.lines[self.current_line-1, i] in [Icon.BEAM, Icon.SOURCE]:
                        self.lines[self.current_line, i] = Icon.BEAM.value
                case _:
                    print(f"Invalid icon: {c}")
        self.current_line += 1

    def propagate(self) -> None:
        while self.current_line < len(self.lines):
            self.propagation_step()

    def display(self):
        print(self.lines)

    def __eq__(self, other: 'Grid') -> bool:
        return np.all(self.lines == other.lines)


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    grid = Grid.from_file(file)
    grid.propagate()

    print(f"{grid.split_counter = }")

    solution_file = Path(__file__).parent / "solution_demo"
    solution = Grid.from_file(solution_file)
    solution.display()

    print(f"{(grid == solution)=}")

