import itertools
import math
import time
from enum import Enum
from pathlib import Path
import dataclasses as dc
import shapely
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
    zone_polygon: shapely.geometry.Polygon = None
    possible_squares: np.ndarray = None

    def __post_init__(self):
        self.zone_polygon = shapely.geometry.Polygon([(p.x, p.y) for p in self.red_tiles.values()])

    @classmethod
    def from_file(cls, file) -> 'Floor':
        with file.open() as f:
            return cls(dict(enumerate([Position(int(line.strip().split(',')[0]), int(line.strip().split(',')[1])) for line in f.readlines()])))

    def get_contain_polygon(self, i: int, j: int) -> shapely.geometry.Polygon:
        a, b = self.red_tiles[i], self.red_tiles[j]
        return shapely.geometry.Polygon((
            (min(a.x, b.x), min(a.y, b.y)),
            (max(a.x, b.x), min(a.y, b.y)),
            (max(a.x, b.x), max(a.y, b.y)),
            (min(a.x, b.x), max(a.y, b.y))
        ))

    # def is_square_valid(self, i: int, j: int) -> bool:
    #     a, b = tuple(self.red_tiles[i] for i in self.get_indexes_of_max())
    #     corners = (
    #         Position(min(a.x, b.x), min(a.y, b.y)),
    #         Position(max(a.x, b.x), min(a.y, b.y)),
    #         Position(max(a.x, b.x), max(a.y, b.y)),
    #         Position(min(a.x, b.x), max(a.y, b.y)),
    #         Position(min(a.x, b.x), min(a.y, b.y)),
    #     )
    #     for k in range(len(self.red_tiles)):
    #         l = (k + 1) % len(self.red_tiles)
    #         for c1, c2 in zip(corners, corners[1:]):
    #             if intersect(c1, c2, self.red_tiles[k], self.red_tiles[l]):
    #                 print(f"Intersection between {c1, c2} and {(self.red_tiles[i], self.red_tiles[j])}")
    #                 return False
    #     return True

    def compute_surfaces(self):
        self.possible_squares = np.zeros((len(self.red_tiles), len(self.red_tiles)), dtype=int)
        for i, j in itertools.product(range(len(self.red_tiles)), range(len(self.red_tiles))):
            if i < j:
                rectangle = self.get_contain_polygon(i, j)
                surface = self.red_tiles[i].surface(self.red_tiles[j])
                # print(f"Processing: {self.red_tiles[i]} --> {self.red_tiles[j]} (surface: {surface})")
                if rectangle.within(self.zone_polygon):
                    # print("Valid!")
                    self.possible_squares[i, j] = surface
                # self.possible_squares[i, j] = surface
        # print(self.possible_squares)

    def get_max(self) -> int:
        return np.amax(self.possible_squares)

    def get_indexes_of_max(self) -> tuple[int, int]:
        return tuple(int(ind) for ind in np.unravel_index(self.possible_squares.argmax(), self.possible_squares.shape))

    def print_floor(self):
        plt.plot(
            *self.zone_polygon.exterior.xy,
            color='red',
            marker='o',
        )
        plt.plot(
            *self.get_contain_polygon(*self.get_indexes_of_max()).exterior.xy,
            color='blue',
            marker='',
        )
        plt.show()


if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo"
    file_demo2 = Path(__file__).parent / "input_demo_2"
    file_real = Path(__file__).parent / "input_real"

    # floor = Floor.from_file(file_demo)
    floor = Floor.from_file(file_real)

    floor.compute_surfaces()
    floor.print_floor()
    print(floor.get_max())
