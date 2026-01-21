import itertools
import math
from enum import Enum
from functools import cached_property
from pathlib import Path
import dataclasses as dc

import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import pulp


@dc.dataclass
class Solver:
    nbr_of_buttons: int # nbr of button
    buttons: np.ndarray
    nbr_of_counters: int # nbr of counter
    final_counter: list[int]

    @classmethod
    def from_line(cls, line: str):
        blocks = line.strip().split(" ")
        final_counters = [int(c) for c in blocks[-1].strip('{}').split(',')]
        nbr_of_counters = len(final_counters)
        buttons_indexes = [[int(c) for c in block.strip('()').split(",")] for block in blocks[1:-1]]
        nbr_of_buttons = len(buttons_indexes)
        buttons = np.zeros((nbr_of_counters, nbr_of_buttons))
        for j, indexes in enumerate(buttons_indexes):
            for i in indexes:
                buttons[i][j] = 1
        print(f"{final_counters=}")
        print(f"{nbr_of_counters=}")
        print(f"{nbr_of_buttons=}")
        print(f"{buttons=}")
        assert buttons.shape == (nbr_of_counters, nbr_of_buttons)
        return cls(
            nbr_of_buttons=nbr_of_buttons,
            nbr_of_counters=nbr_of_counters,
            final_counter=final_counters,
            buttons=buttons,
        )

    def solve(self) -> int:
        prob = pulp.LpProblem("Buttons_and_counters", pulp.LpMinimize)
        X = [pulp.LpVariable(f"x{j}", lowBound=0, cat="Integer") for j in range(self.nbr_of_buttons)]
        prob += pulp.lpSum(X)
        for i in range(self.nbr_of_counters):
            prob += pulp.lpSum(self.buttons[i, j] * X[j] for j in range(self.nbr_of_buttons)) == self.final_counter[i]
        status = prob.solve(pulp.PULP_CBC_CMD(msg=False))
        print("Status:", pulp.LpStatus[status])
        print("Solution:", [int(x.value()) for x in X])
        print("Somme:", sum(int(x.value()) for x in X))
        return sum(int(x.value()) for x in X)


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
            print(f"Solving line {i+1}: {line.strip()}")
            solver = Solver.from_line(line)
            self.count += solver.solve()
        return self.count


if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo"
    file_real = Path(__file__).parent / "input_real"

    # bundle_solver = BundleSolver.from_file(file_demo)
    bundle_solver = BundleSolver.from_file(file_real)

    print(f"{bundle_solver.solve()=}")
