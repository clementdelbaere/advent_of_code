import itertools
import math
from enum import Enum
from functools import cached_property
from pathlib import Path
import dataclasses as dc

import numpy as np
import networkx as nx
import matplotlib.pyplot as plt


@dc.dataclass
class Button:
    indexes: tuple[int, ...]

    @classmethod
    def from_str(cls, block: str):
        return cls(tuple(int(c) for c in block.strip('()').split(",")))


@dc.dataclass(frozen=True)
class State:
    toggled: list[bool]

    def apply(self, button: Button) -> 'State':
        toggled = self.toggled.copy()
        for i in button.indexes:
            toggled[i] = not toggled[i]
        return State(toggled)

    @cached_property
    def hash(self) -> str:
        return ''.join(['#' if t else '.' for t in self.toggled])

    def __eq__(self, other):
        return all([t1==t2 for t1, t2 in zip(self.toggled, other.toggled)])


@dc.dataclass
class Solver:
    size: int
    buttons: list[Button]
    final_state: State

    @classmethod
    def from_line(cls, line: str):
        blocks = line.strip().split(" ")
        final_state_str = blocks[0].strip('[]')
        return cls(
            size = len(final_state_str),
            final_state = State([c=="#" for c in final_state_str]),
            buttons=[Button.from_str(block) for block in blocks[1:-1]]
        )

    @cached_property
    def init_state(self) -> State:
        return State([False] * self.size)

    def solve(self) -> int:
        states_queue = [(0, self.init_state)]
        state_register = {self.init_state.hash}
        while states_queue:
            depth, state = states_queue.pop(0)
            if state == self.final_state:
                return depth
            for button in self.buttons:
                if (new_state := state.apply(button)).hash not in state_register:
                    states_queue.append((depth+1, new_state))
                    state_register.add(new_state.hash)
        return -1


@dc.dataclass
class BundleSolver:
    lines: list[str]
    count: int = 0

    @classmethod
    def from_file(cls, file: Path):
        with file.open() as f:
            return cls(f.readlines())

    def solve(self) -> int:
        for i, line in enumerate(self.lines):
            print(f"Solving line {i+1}: {line}")
            solver = Solver.from_line(line)
            self.count += solver.solve()
        return self.count


if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo"
    file_real = Path(__file__).parent / "input_real"

    # bundle_solver = BundleSolver.from_file(file_demo)
    bundle_solver = BundleSolver.from_file(file_real)

    print(f"{bundle_solver.solve()=}")
