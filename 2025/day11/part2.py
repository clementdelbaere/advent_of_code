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
    def graph(self) -> nx.DiGraph:
        return nx.DiGraph()

    @cached_property
    def reversed_graph(self) -> nx.DiGraph:
        return self.graph.reverse(copy=False)

    def __post_init__(self):
        with self.file.open() as file:
            for line in file.readlines():
                [start, ends] = line.strip().split(':')
                for end in ends.strip().split(' '):
                    self.graph.add_edge(start, end)

    def count_paths(self, beginning: str, end: str) -> int:
        if end in self.graph.nodes[beginning]:
            return self.graph.nodes[beginning][end]
        if beginning == end:
            result = self.graph.nodes[beginning][end] = 1
        else:
            result = self.graph.nodes[beginning][end] = sum([self.count_paths(child, end) for child in self.graph.successors(beginning)])
        return result

    def compute_all_paths(self, beginning: str, end: str, travel: list[str]) -> int:
        return (
            self.count_paths(beginning, travel[0]) * self.count_paths(travel[0], travel[1]) * self.count_paths(travel[1], end)
        +
            self.count_paths(beginning, travel[1]) * self.count_paths(travel[1], travel[0]) * self.count_paths(
            travel[0], end)
        )

    def display(self, target_node: str = None):
        labels = dict()
        for node in self.graph.nodes:
            labels[node] = f"{node}: {self.graph.nodes[node].get(target_node, '')}"
        nx.draw(self.graph, labels=labels, font_weight='bold')
        plt.show()

    def print(self):
        print(self.graph.nodes)
        print(self.graph.edges)


start_node = "svr"
end_node = "out"
transitory_nodes = ["fft", "dac"]


if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo_part2"
    file_real = Path(__file__).parent / "input_real"

    # graph_solver = GraphSolver(file_demo)
    graph_solver = GraphSolver(file_real)

    graph_solver.print()

    print(graph_solver.compute_all_paths(start_node, end_node, transitory_nodes))

    graph_solver.display(end_node)
