import itertools
import math
from enum import Enum
from functools import cached_property
from pathlib import Path
import dataclasses as dc

import numpy as np
import networkx as nx
import matplotlib.pyplot as plt



@dc.dataclass
class GraphSolver:
    file: Path

    @cached_property
    def graph(self) -> nx.Graph:
        return nx.DiGraph()

    def __post_init__(self):
        with self.file.open() as file:
            for line in file.readlines():
                [start, ends] = line.strip().split(':')
                for end in ends.strip().split(' '):
                    self.graph.add_edge(start, end)

    def display(self):
        nx.draw(self.graph, with_labels=True, font_weight='bold')
        plt.show()

    def count_path(self, start: str, end: str) -> int:
        return len(list(nx.all_simple_paths(self.graph, start, end)))


if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo"
    file_real = Path(__file__).parent / "input_real"

    # graph_solver = GraphSolver(file_demo)
    graph_solver = GraphSolver(file_real)

    # graph_solver.display()

    print(f"{graph_solver.count_path('you', 'out')=}")
