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

    def __repr__(self):
        return f"({self.x}, {self.y})"


@dc.dataclass(frozen=True)
class Speed(Position): ...


@dc.dataclass
class Robot:
    position: Position
    speed: Speed

    def move(self, width: int, height: int):
        self.position = Position(
            x=(self.position.x + self.speed.x) % width,
            y=(self.position.y + self.speed.y) % height,
        )


SIMULATION_HORIZON = 100


@dc.dataclass
class Room:
    width: int
    height: int
    robots: list[Robot]

    @classmethod
    def from_file(cls, file: Path, width: int, height: int) -> 'Room':
        with open(file) as f:
            robots = []
            pattern = re.compile(r"p=(-?\d+),(-?\d+)\s+v=(-?\d+),(-?\d+)")
            for line in f.readlines():
                x, y, vx, vy = map(int, pattern.search(line).groups())
                robots.append(Robot(
                    position=Position(x=x, y=y),
                    speed=Speed(x=vx, y=vy),
                ))
        return cls(width=width, height=height, robots=robots)

    def step(self):
        for robot in self.robots:
            robot.move(self.width, self.height)

    def simulate(self, horizon: int):
        for i in range(horizon):
            self.step()
            self.print()

    def get_int_repr(self) -> np.ndarray:
        table = np.zeros((self.height, self.width), dtype=int)
        for robot in self.robots:
            table[robot.position.y][robot.position.x] += 1
        return table

    @property
    def safety_factor(self):
        table = self.get_int_repr()
        return math.prod(np.sum(quadrant) for quadrant in [
            table[:self.height // 2, :self.width // 2],
            table[self.height // 2 + 1:, :self.width // 2],
            table[:self.height // 2, self.width // 2 + 1:],
            table[self.height // 2 + 1:, self.width // 2+1:],
        ])

    def print(self):
        print('-------------------------------')
        table = self.get_int_repr()
        for i in range(self.height):
            print(''.join([str(table[i, j]) if table[i, j] > 0 else '.' for j in range(width)]))
        print('-------------------------------')


if __name__ == '__main__':
    # file, width, height = Path(__file__).parent / "input_demo_1", 11, 7
    # file, width, height = Path(__file__).parent / "input_demo_2", 11, 7
    file, width, height = Path(__file__).parent / "input_real", 101, 103

    room = Room.from_file(file, width, height)
    room.print()
    room.simulate(SIMULATION_HORIZON)
    print(f"{room.safety_factor}")
