import itertools
import math
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np
import networkx as nx
import matplotlib.pyplot as plt


@dc.dataclass
class Box:
    x: int
    y: int
    z: int

    @classmethod
    def from_line(cls, line: str):
        return cls(*(int(s) for s in line.strip().split(',')))

    def distance(self, other: 'Box') -> float:
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2 + (self.z - other.z)**2)


# https://networkx.org/documentation/stable/tutorial.html

@dc.dataclass
class Space:
    boxes: dict[int, Box]
    distances: np.ndarray = None
    graph: nx.Graph = dc.field(default_factory=nx.Graph)

    @classmethod
    def from_file(cls, file: Path):
        boxes = []
        with file.open() as f:
            for line in f.readlines():
                boxes.append(Box.from_line(line))
        return cls(dict(enumerate(boxes)))

    def compute_distances(self):
        self.distances = np.zeros((len(self.boxes), len(self.boxes)))
        for i, j in itertools.product(range(len(self.boxes)), range(len(self.boxes))):
            if i < j:
                distance = self.boxes[i].distance(self.boxes[j])
                self.distances[i, j] = distance
                self.distances[j, i] = distance
            if i == j:
                self.distances[i, j] = math.inf

    def find_min(self) -> tuple[int, int]:
        return tuple(int(ind) for ind in np.unravel_index(self.distances.argmin(), self.distances.shape))

    def build_graph(self) -> int:
        self.compute_distances()
        for i in self.boxes:
            self.graph.add_node(i)
            print(f"Adding node {i}")
        shortest = (-1, -1)
        while not nx.is_connected(self.graph):
            shortest = self.find_min()
            self.distances[shortest[0], shortest[1]] = math.inf
            self.distances[shortest[1], shortest[0]] = math.inf
            self.graph.add_edge(*shortest)
            print(f"Adding edge between {shortest[0]} and {shortest[1]}")
        return self.boxes[shortest[0]].x * self.boxes[shortest[1]].x

    def plot_graph(self):
        nx.draw(self.graph, with_labels=True, font_weight='bold')
        plt.show()

if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo"
    file_real = Path(__file__).parent / "input_real"

    # space = Space.from_file(file_demo)
    space = Space.from_file(file_real)

    print(space.build_graph())