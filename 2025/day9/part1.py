import itertools
import math
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np
import networkx as nx
import matplotlib.pyplot as plt


@dc.dataclass
class Position:
    x: int
    y: int

    def surface(self, other: 'Position') -> int:
        return (abs(self.x-other.x) + 1) * (abs(self.y-other.y) + 1)


@dc.dataclass
class Floor:
    red_tiles: dict[int, Position]
    possible_squares: np.ndarray = None

    @classmethod
    def from_file(cls, file) -> 'Floor':
        with file.open() as f:
            return cls(dict(enumerate([Position(int(line.strip().split(',')[0]), int(line.strip().split(',')[1])) for line in f.readlines()])))

    def compute_surfaces(self):
        self.possible_squares = np.zeros((len(self.red_tiles), len(self.red_tiles)))
        for i, j in itertools.product(range(len(self.red_tiles)), range(len(self.red_tiles))):
            if i < j:
                surface = self.red_tiles[i].surface(self.red_tiles[j])
                self.possible_squares[i, j] = surface
                self.possible_squares[j, i] = surface

    def get_value(self):
        return np.amax(self.possible_squares)


if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo"
    file_real = Path(__file__).parent / "input_real"

    # floor = Floor.from_file(file_demo)
    floor = Floor.from_file(file_real)

    floor.compute_surfaces()
    print(floor.get_value())
