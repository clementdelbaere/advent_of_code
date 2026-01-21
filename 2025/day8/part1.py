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
    number_of_links: int
    distances: np.ndarray = None
    graph: nx.Graph = dc.field(default_factory=nx.Graph)

    @classmethod
    def from_file(cls, file: Path, number_of_links: int):
        boxes = []
        with file.open() as f:
            for line in f.readlines():
                boxes.append(Box.from_line(line))
        return cls(dict(enumerate(boxes)), number_of_links=number_of_links)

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

    def build_graph(self) -> nx.Graph:
        for i in self.boxes:
            self.graph.add_node(i)
            print(f"Adding node {i}")

        for _ in range(self.number_of_links):
            shortest = self.find_min()
            self.distances[shortest[0], shortest[1]] = math.inf
            self.distances[shortest[1], shortest[0]] = math.inf
            self.graph.add_edge(*shortest)
            print(f"Adding edge between {shortest[0]} and {shortest[1]}")
        print(self.graph.nodes)
        print(self.graph.edges)

    def get_circuits_sizes(self) -> list[int]:
        return [len(sub_graph) for sub_graph in nx.connected_components(self.graph)]

    def get_value(self) -> int:
        return math.prod(sorted(self.get_circuits_sizes(), reverse=True)[:3])

    def plot_graph(self):
        nx.draw(self.graph, with_labels=True, font_weight='bold')
        plt.show()

if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo"
    file_real = Path(__file__).parent / "input_real"

    # space = Space.from_file(file_demo, number_of_links=10)
    space = Space.from_file(file_real, number_of_links=1000)

    space.compute_distances()
    space.build_graph()
    print(space.get_value())
    # space.plot_graph()
