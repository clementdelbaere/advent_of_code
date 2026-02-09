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


MAX_ACTIONS = 100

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
    buttons: tuple[Button]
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
        return cls(buttons=tuple(buttons), prize=Position(x=int(x), y=int(y)))

    def possible_actions(self) -> Iterable[Action]:
        for t in itertools.product(range(MAX_ACTIONS), repeat=len(self.buttons)):
            yield Action({button.type: count for button, count in zip(self.buttons, t)})

    cost: int = None
    def solve(self) -> bool:
        min_cost = math.inf
        solution: Action | None = None
        for candidate in self.possible_actions():
            if candidate.get_position(self.buttons) == self.prize and (cost := candidate.get_cost(self.buttons)) < min_cost:
                solution = candidate
                min_cost = cost
        if solution is not None:
            self.cost = min_cost
            print(f"Found solution: {solution} at cost: {min_cost}")
            return True
        else:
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
        if machine.solve():
            cost += machine.cost

    print(f"Resulting cost: {cost}")


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo_1"
    file = Path(__file__).parent / "input_real"

    do_the_job(file)
