import copy
import enum
import itertools
import math
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable
import numpy as np
from matplotlib import pyplot as plt, transforms


import random

def get_random_color():
    return (random.random(), random.random(), random.random())


@dc.dataclass(frozen=True)
class Position:
    i: int
    j: int

    def __eq__(self, other: 'Position') -> bool:
        return self.i == other.i and self.j == other.j

    def __add__(self, other: 'Position') -> 'Position':
        return Position(i=self.i + other.i, j=self.j + other.j)

    def __sub__(self, other: 'Position') -> 'Position':
        return Position(i=self.i - other.i, j=self.j - other.j)

    def abs(self) -> 'Position':
        return Position(i=abs(self.i), j=abs(self.j))

    def distance(self, other: 'Position') -> float:
        return math.sqrt((self.i - other.i) ** 2 + (self.j - other.j) ** 2)

    @cached_property
    def tuple(self) -> tuple[int, int]:
        return self.i, self.j

    def __repr__(self):
        return f"({self.i}, {self.j})"


@dc.dataclass(frozen=True)
class Edge:
    p_in: Position
    p_out: Position

    def is_aligned_with(self, other: 'Edge') -> bool:
        return (
            self.p_in.distance(other.p_in) == 1.
            and self.p_out.distance(other.p_out) == 1. and
            self.p_in != other.p_out and self.p_out != other.p_in
        )

    def is_anti_aligned_with(self, other: 'Edge') -> bool:
        return (
            self.p_in.distance(other.p_out) == 1.
            and self.p_out.distance(other.p_in) == 1. and
            self.p_in != other.p_in and self.p_out != other.p_out
        )

    def scalar(self, other: 'Edge') -> float:
        u, v = self.p_out - self.p_in, other.p_out - other.p_in
        return u.i * v.i + u.j * v.j

    def is_corner_with(self, other: 'Edge') -> bool:
        return (
            self.scalar(other) == 0.
            and (
                self.p_in == other.p_in
                or self.p_out == other.p_out
            )
        )

    def __repr__(self):
        return f"({self.p_in}/{self.p_out})"

    def get_contour(self) -> tuple[list[float], list[float]]:
        if self.p_in.i == self.p_out.i:
            return [self.p_in.i - .5, self.p_in.i + .5], [(self.p_in.j + self.p_out.j) / 2] * 2
        else:
            return [(self.p_in.i + self.p_out.i) / 2] * 2, [self.p_in.j - .5, self.p_in.j + .5]


@dc.dataclass(frozen=True)
class Fence:
    edges: list[Edge]
    shape: tuple[int, int]

    def count_sides(self, display=False) -> int:
        if display:
            self.plot()
        count = len(self.edges)
        for e1, e2 in zip(self.edges, self.edges[1:] + [self.edges[0]]):
            if e1.is_aligned_with(e2):
                count -= 1
        return count

    def plot(self):
        fig, ax = plt.subplots()
        ax.set_xlim(-1, self.shape[0]+1)
        ax.set_ylim(-self.shape[1]-1, 1)
        for edge in self.edges:
            ax.plot(*edge.get_contour(), color='black', linewidth=1, transform=transforms.Affine2D().rotate_deg(-90) + plt.gca().transData)
        ax.set_aspect('equal', adjustable='box')
        plt.show()


@dc.dataclass(frozen=True)
class Region:
    character: str
    indexes: list[Position]
    fences: list[Fence] = dc.field(default_factory=list)
    shape: tuple[int, int] = None

    @cached_property
    def area(self) -> int:
        return len(self.indexes)

    @cached_property
    def shared_edges(self) -> list[Edge]:
        return [
            Edge(p, q) for p, q in itertools.product(self.indexes, repeat=2)
            if p != q and (p.i == q.i and abs(p.j - q.j) ==  1) or (p.j == q.j and abs(p.i - q.i) ==  1)
        ]

    @cached_property
    def perimeter_edges(self) -> list[Edge]:
        perimeter_edges = []
        for p in self.indexes:
            for dp in [Position(1, 0), Position(-1, 0), Position(0, 1), Position(0, -1)]:
                if (q := p + dp) not in self.indexes:
                    perimeter_edges.append(Edge(p_in=p, p_out=q))
        return perimeter_edges

    @staticmethod
    def get_following_edges(edge: Edge, edges: list[Edge], display=False) -> list[Edge]:
        if display:
            print(f"Looking for following edges of {edge}")
            print(f"In {edges}")
        corners, aligned = [], []
        for e in edges:
            if edge.is_aligned_with(e):
                aligned.append(e)
                if display:
                    print(f"{e} is aligned with {edge}")
            if edge.is_corner_with(e):
                corners.append(e)
                if display:
                    print(f"{e} is corner with {edge}")
        return corners + aligned

    @staticmethod
    def select_complicated_corners(previous_edge: Edge, current_edge: Edge, following_edges: list[Edge]) -> Edge:
        assert len(following_edges) == 2
        if following_edges[0].is_anti_aligned_with(following_edges[1]):
            return next(filter(lambda e: e.p_in == current_edge.p_in, following_edges))
        if all([e.is_corner_with(current_edge) or e.is_aligned_with(current_edge) or e.is_corner_with(previous_edge) or e.is_anti_aligned_with(previous_edge) for e in following_edges]):
            return next(filter(lambda e: not (e.is_corner_with(previous_edge) or e.is_anti_aligned_with(previous_edge)), following_edges))
        return

    def build_fences(self, display=False):
        edges_to_process = copy.deepcopy(self.perimeter_edges)
        while edges_to_process:
            new_fence = Fence([(edges_to_process.pop(0))], shape=self.shape)
            while len(following_edges := self.get_following_edges(new_fence.edges[-1], edges_to_process, display)) > 0:
                if display:
                    new_fence.plot()
                if len(following_edges) == 1 or (len(following_edges) >= 2 and len(new_fence.edges) == 1):
                    following_edge = following_edges[0]
                elif len(following_edges) == 2:
                    following_edge = self.select_complicated_corners(previous_edge=new_fence.edges[-2], current_edge=new_fence.edges[-1], following_edges=following_edges)
                    if following_edge is None:
                        break
                else:
                    raise RuntimeError(f"This should not happen ({self.character=}, {self.indexes=}, {following_edges=}, {new_fence.edges=})")
                new_fence.edges.append(following_edge)
                edges_to_process.remove(following_edge)
            self.fences.append(new_fence)

    def plot(self):
        fig, ax = plt.subplots()
        for fence in self.fences:
            color = get_random_color()
            for edge in fence.edges:
                ax.plot(*edge.get_contour(), color=color, linewidth=1, transform=transforms.Affine2D().rotate_deg(-90) + plt.gca().transData)
        ax.set_aspect('equal', adjustable='box')
        plt.show()

    @cached_property
    def perimeter(self) -> int:
        return 4 * self.area - len(self.shared_edges)

    def cost(self) -> int:
        return self.area * self.perimeter

    def other_cost(self) -> int:
        # for f in self.fences:
        #     f.plot()
        fence_value = sum(map(Fence.count_sides, self.fences))
        return self.area * fence_value


@dc.dataclass
class Farm:
    map: np.ndarray
    regions: list[Region] = dc.field(default_factory=list)

    @cached_property
    def shape(self) -> tuple[int, int]:
        return self.map.shape

    def position_valid(self, position: Position) -> bool:
        return 0 <= position.i < self.shape[0] and 0 <= position.j < self.shape[1]

    @cached_property
    def assigned_map(self) -> np.ndarray:
        return np.zeros(self.shape, dtype=bool)

    def get_unassigned_position(self) -> Position | None:
        indexes = np.where(~self.assigned_map)
        if len(indexes[0]) == 0:
            return None
        return Position(int(indexes[0][0]), int(indexes[1][0]))

    @classmethod
    def from_file(cls, file: Path) -> "Farm":
        with file.open() as f:
            return cls(np.array([list(line.strip()) for line in f.readlines()]))

    def print(self):
        for i in range(self.shape[0]):
            print(''.join([self.map[i, j] for j in range(self.shape[1])]))

    def create_regions(self):
        while (unassigned_position := self.get_unassigned_position()) is not None:
            character=str(self.map[*unassigned_position.tuple])
            indexes = []
            to_visit = [unassigned_position]
            while len(to_visit) != 0:
                garden_to_test = to_visit.pop()
                if self.position_valid(garden_to_test) and self.map[*garden_to_test.tuple] == character and garden_to_test not in indexes:
                    indexes.append(garden_to_test)
                    self.assigned_map[*garden_to_test.tuple] = True
                    for dp in [Position(1, 0), Position(-1, 0), Position(0, 1), Position(0, -1)]:
                        to_visit.append((garden_to_test + dp))
            self.regions.append(Region(character=character, indexes=indexes, shape=self.shape))

    def create_fences(self):
        for region in self.regions:
            region.build_fences()

    def get_cost(self) -> int:
        return sum(map(Region.cost, self.regions))

    def get_other_cost(self) -> int:
        cost = 0
        for region in self.regions:
            cost += region.other_cost()
        return cost

    def plot(self):
        fig, ax = plt.subplots()
        for region in self.regions:
            print(f"Plotting: {region}")
            color = get_random_color()
            for fence in region.fences:
                for edge in fence.edges:
                    ax.plot(*edge.get_contour(), color=color, linewidth=1, transform=transforms.Affine2D().rotate_deg(-90) + plt.gca().transData)
        ax.set_aspect('equal', adjustable='box')
        plt.show()


def do_the_job(file: Path, answer: int):
    farm = Farm.from_file(file)
    farm.print()
    farm.create_regions()
    farm.create_fences()
    # print(f"{farm.get_cost()=}")
    cost = farm.get_other_cost()
    print(f"{cost=}, {'Valid' if cost == answer else 'Invalid'}")
    farm.plot()


if __name__ == '__main__':

    for (file, answer) in [
        # (Path(__file__).parent / "input_demo_1", 80),
        # (Path(__file__).parent / "input_demo_2", 436),
        # (Path(__file__).parent / "input_demo_3", 1206),
        # (Path(__file__).parent / "input_demo_4", 236),
        # (Path(__file__).parent / "input_demo_5", 368),
        # (Path(__file__).parent / "input_demo_6", 946),
        # (Path(__file__).parent / "input_demo_7", 164),
        # (Path(__file__).parent / "input_demo_8", 36),
        # (Path(__file__).parent / "input_demo_10", 164),
        # (Path(__file__).parent / "input_demo_11", 36),
        # (Path(__file__).parent / "input_demo_12", 236),
        # (Path(__file__).parent / "input_demo_13", 220),
        # (Path(__file__).parent / "input_demo_14", 100),
        # (Path(__file__).parent / "input_demo_15", 64),
        # (Path(__file__).parent / "input_demo_16", 324),
        # (Path(__file__).parent / "input_demo_17", 492),
        # (Path(__file__).parent / "input_demo_18", 108),
        (Path(__file__).parent / "input_real", 0)
    ]:
        do_the_job(file, answer)
