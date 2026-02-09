import copy
import enum
import itertools
import math
import re
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable, Literal, ClassVar

import numpy as np


@dc.dataclass(frozen=True)
class Towel:
    pattern: str


cache: dict[str, bool] = dict()


@dc.dataclass(frozen=True)
class Design:
    pattern: str

    def _is_possible(self, towels: list[Towel]) -> bool:
        print(f"\rTesting: {self.pattern}", flush=True, end='')
        if self.pattern == '':
            return True
        for design in [
            Design(self.pattern.removeprefix(towel.pattern))
            for towel in towels
            if self.pattern.startswith(towel.pattern)
        ]:
            if design.is_possible(towels):
                return True
        return False

    def is_possible(self, towels: list[Towel]) -> bool:
        if not self.pattern in cache:
            cache[self.pattern] = self._is_possible(towels)
        return cache[self.pattern]


@dc.dataclass
class Solver:
    towels: list[Towel]
    designs: list[Design]

    @classmethod
    def from_file(cls, file: Path) -> 'Solver':
        with open(file) as f:
            towels = [Towel(pattern=pattern) for pattern in f.readline().strip().split(', ')]
            f.readline()
            designs = [Design(pattern=line.strip()) for line in f.readlines() if line.strip() != '']
        return cls(towels=towels, designs=designs)

    def solve(self) -> int:
        counter = 0
        for design in self.designs:
            print(f"Testing {design}")
            if design.is_possible(towels=self.towels):
                counter += 1
                print('yes')
            else:
                print('no')
        return counter


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 6
    file, solution = Path(__file__).parent / "input_real", 0

    solver = Solver.from_file(file)
    print(solver.solve())
