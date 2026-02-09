import enum
import itertools
import math
import re
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable, Literal, ClassVar
import numpy as np
import pulp


@dc.dataclass(frozen=True)
class Position:
    x: int
    y: int

    def __eq__(self, other: 'Position') -> bool:
        return self.x == other.x and self.y == other.y

    def __add__(self, other: 'Position') -> 'Position':
        return Position(x=self.x + other.x, y=self.y + other.y)

    def __mul__(self, factor: int) -> 'Position':
        return Position(x=self.x * factor, y=self.y * factor)

    def __repr__(self):
        return f"({self.x}, {self.y})"

    @cached_property
    def vector(self) -> np.ndarray:
        return np.array([self.x, self.y])


ButtonType = Literal["A", "B"]


@dc.dataclass(frozen=True)
class Button:
    type: ButtonType
    action: Position

    @cached_property
    def cost(self) -> int:
        return {
            "A": 3,
            "B": 1,
        }[self.type]

    @cached_property
    def x(self) -> int:
        return self.action.x

    @cached_property
    def y(self) -> int:
        return self.action.y


@dc.dataclass(frozen=True)
class Action:
    count: dict[ButtonType, int]

    def get_cost(self, buttons: Iterable[Button]) -> int:
        return sum(self.count[button.type] * button.cost for button in buttons)

    def get_position(self, buttons: Iterable[Button]) -> Position:
        position = Position(0, 0)
        for button in buttons:
            position += button.action * self.count[button.type]
        return position


@dc.dataclass
class Machine:
    a: Button
    b: Button
    prize: Position

    button_pattern = re.compile(r"Button ([AB]): X\+(\d+), Y\+(\d+)")
    prize_pattern = re.compile(r"Prize: X=(\d+), Y=(\d+)")
    @classmethod
    def from_lines(cls, lines: list[str]) -> 'Machine':
        assert len(lines) == 3
        buttons = []
        for line in lines[:2]:
            letter, x, y = cls.button_pattern.search(line).groups()
            buttons.append(Button(type=letter, action=Position(x=int(x), y=int(y))))
        x, y = cls.prize_pattern.search(lines[2]).groups()
        return cls(*tuple(buttons), prize=Position(x=int(x), y=int(y)) + Position(10000000000000, 10000000000000))

    @property
    def buttons(self) -> Iterable[Button]:
        return self.a, self.b

    @cached_property
    def determinant(self) -> int:
        return self.a.x * self.b.y - self.b.x * self.a.y

    cost: int = None
    def solve(self) -> bool:
        # X = np.linalg.inv(self.matrix) @ self.prize.vector
        X = [
            (self.b.y * self.prize.x - self.b.x * self.prize.y) / self.determinant,
            (self.a.x * self.prize.y - self.a.y * self.prize.x) / self.determinant
        ]
        if all(int(x) == x for x in X):
            solution = Action({
                self.a.type: int(X[0]),
                self.b.type: int(X[1])
            })
            self.cost = solution.get_cost(self.buttons)
            print(f"Solution: {solution}, cost: {self.cost}")
            return True
        return False


def do_the_job(file: Path):
    machines = []
    with open(file) as f:
        while True:
            machines.append(Machine.from_lines([f.readline() for _ in range(3)]))
            if f.readline() != '\n':
                break
    cost = 0
    for machine in machines:
        print(machine)
        if machine.solve():
            cost += machine.cost

    print(f"Resulting cost: {cost}")


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo_1"
    # file = Path(__file__).parent / "input_demo_2"
    file = Path(__file__).parent / "input_real"

    do_the_job(file)
