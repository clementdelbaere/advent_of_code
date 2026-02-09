import copy
import enum
import itertools
import math
import re
from functools import cached_property, partial
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable, Literal, ClassVar

import numpy as np


@dc.dataclass(frozen=True)
class Towel:
    pattern: str


cache: dict[str, int] = dict()


@dc.dataclass(frozen=True)
class Design:
    pattern: str

    def _how_many_possible(self, towels: list[Towel]) -> int:
        if self.pattern == '':
            return 1
        return sum(
            map(
                partial(
                    Design.how_many_possible,
                    towels=towels
                ),
                [
                    Design(self.pattern.removeprefix(towel.pattern))
                    for towel in towels
                    if self.pattern.startswith(towel.pattern)
                ]
            )
        )

    def how_many_possible(self, towels: list[Towel]) -> int:
        if not self.pattern in cache:
            cache[self.pattern] = self._how_many_possible(towels)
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
            counter += design.how_many_possible(towels=self.towels)
        return counter


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 16
    file, solution = Path(__file__).parent / "input_real", 0

    solver = Solver.from_file(file)
    print(f"{solver.solve() = }")
