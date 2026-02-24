import copy
import enum
import itertools
import math
import re
from abc import abstractmethod, ABC
from collections import defaultdict
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from pprint import pprint
from typing import Callable, Iterable, Literal, ClassVar
import networkx as nx
import numpy as np
from matplotlib import pyplot as plt

Position = tuple[int, int]

UP = '^'
DOWN = 'v'
LEFT = '<'
RIGHT = '>'

A = 'A'

DIRECTION_MAPPING = {
    UP: (-1, 0),
    DOWN: (1, 0),
    LEFT: (0, -1),
    RIGHT: (0, 1),
}


def add(p1: Position, p2: Position) -> Position:
    return p1[0] + p2[0], p1[1] + p2[1]


def distance(p1: Position, p2: Position) -> int:
    return (p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2


#     +---+---+
#     | ^ | A |
# +---+---+---+
# | < | v | > |
# +---+---+---+

# +---+---+---+
# | 7 | 8 | 9 |
# +---+---+---+
# | 4 | 5 | 6 |
# +---+---+---+
# | 1 | 2 | 3 |
# +---+---+---+
#     | 0 | A |
#     +---+---+


@dc.dataclass(frozen=True)
class KeyPad(ABC):
    @abstractmethod
    @cached_property
    def input_data(self) -> list[list[str]]: ...

    @cached_property
    def graph(self) -> nx.DiGraph:
        return nx.DiGraph()

    def __post_init__(self):
        shape = (len(self.input_data), len(self.input_data[0]))
        for i, j in itertools.product(range(shape[0]), range(shape[1])):
            if self.input_data[i][j] is not None:
                self.graph.add_node(str(self.input_data[i][j]))
        for i, j in itertools.product(range(shape[0]), range(shape[1])):
            if self.input_data[i][j] is not None:
                for tag, direction in DIRECTION_MAPPING.items():
                    new_i, new_j = i + direction[0], j + direction[1]
                    if 0 <= new_i < shape[0] and 0 <= new_j < shape[1] and self.input_data[new_i][new_j] is not None:
                        self.graph.add_edge(str(self.input_data[i][j]), str(self.input_data[new_i][new_j]), direction=tag)

    def display(self):
        nx.draw(self.graph, with_labels=True, font_weight='bold')
        plt.show()

    @cached_property
    def out_edges_mapping(self) -> dict[str, dict[str, str]]:
        return {
            node: {
                self.graph.get_edge_data(*e)['direction']: e[1]
                for e in self.graph.out_edges(node)
            }
            for node in self.graph.nodes()
        }

    def execute(self, path: list | str) -> str:
        pressed_buttons = ''
        current_node = A
        for direction in path:
            if direction == A:
                pressed_buttons += current_node
            else:
                current_node = self.out_edges_mapping[current_node][direction]
        return pressed_buttons

    def get_sub_paths(self, start: str, stop: str) -> list[str]:
        return [
            ''.join([
                self.graph.get_edge_data(u, v)["direction"]
                for u, v in zip(nodes, nodes[1:])
            ] + [A])
            for nodes in nx.all_shortest_paths(self.graph, start, stop)
        ]

    def get_possibles_paths(self, path: str) -> list[str]:
        path = A + path
        paths = []
        for start, stop in zip(path, path[1:]):
            paths.append(self.get_sub_paths(start, stop))
        res = [''.join(lst) for lst in itertools.product(*paths)]
        return res


@dc.dataclass(frozen=True)
class NumericKeyPad(KeyPad):
    @cached_property
    def input_data(self) -> list[list[str]]:
        return [
            [7, 8, 9],
            [4, 5, 6],
            [1, 2, 3],
            [None, 0, A],
        ]


class DirectionKeyPad(KeyPad):
    @cached_property
    def input_data(self) -> list[list[str]]:
        return [
        [None, UP, A],
        [LEFT, DOWN, RIGHT],
    ]

    @cached_property
    def indexes(self) -> dict[str, tuple[int, int]]:
        return {
            self.input_data[i][j]: (i, j) for i, j in itertools.product(range(len(self.input_data)), range(len(self.input_data[0])))
        }

    direction_priority = (LEFT, DOWN, UP, RIGHT)
    def get_sub_paths(self, start: str, stop: str) -> list[str]:
        paths = list(nx.all_shortest_paths(self.graph, start, stop))
        if len(paths) > 1:
            start_index = self.indexes[start]
            stop_index = self.indexes[stop]
            if start_index[0] == stop_index[0] or start_index[1] == stop_index[1]:
                raise NotImplementedError(paths)
            opti_path = [start]
            dist = distance(start_index, stop_index)
            while opti_path[-1] != stop:
                next_node_mapping = self.out_edges_mapping[opti_path[-1]]
                for direction in self.direction_priority:
                    if direction in next_node_mapping and (new_dist:=distance(add(self.indexes[opti_path[-1]], DIRECTION_MAPPING[direction]), stop_index)) < dist:
                        dist = new_dist
                        opti_path.append(next_node_mapping[direction])
                        break
            paths = opti_path
            print(f"Found opti path: {opti_path}")
        return [
            ''.join([
                self.graph.get_edge_data(u, v)["direction"]
                for u, v in zip(nodes, nodes[1:])
            ] + [A])
            for nodes in paths
        ]


    @cached_property
    def path_cache(self) -> dict[str, str]:
        return dict()

    def select_path(self, paths: list[str]) -> str:
        res = min(paths, key=lambda p: len(min(self.get_possibles_paths(p), key=len)))
        print(f"Selected {res} among {paths}")
        return res

    def get_path_per_button(self, path_per_button: str) -> str:
        if path_per_button not in self.path_cache:
            print(f"Adding: {path_per_button}")
            paths = self.get_possibles_paths(path_per_button)
            self.path_cache[path_per_button] = self.select_path(paths)
        return self.path_cache[path_per_button]

    @cached_property
    def length_cache(self) -> dict[tuple[str, int], int]:
        return dict()

    def get_length(self, path: str, depth: int) -> int:
        # print(f"Getting length of {path} with depth {depth}")
        if depth == 0:
            return len(path)
        if (path, depth) in self.length_cache:
            return self.length_cache[(path, depth)]
        res = sum(
            self.get_length(self.get_path_per_button(s + A), depth=depth-1)
            for s in path.split(A)[:-1]
        )
        self.length_cache[(path, depth)] = res
        return res


@dc.dataclass
class Machine:

    @cached_property
    def numeric_keypad(self) -> NumericKeyPad:
        return NumericKeyPad()

    number_of_directional_keypads: int
    @cached_property
    def direction_keypad(self) -> DirectionKeyPad:
        return DirectionKeyPad()

    @property
    def chain(self) -> tuple[KeyPad, ...]:
        return (self.direction_keypad, ) * self.number_of_directional_keypads + (self.numeric_keypad,)

    @property
    def reverse_chain(self) -> tuple[KeyPad, ...]:
        return tuple(self.chain[::-1])

    def execute(self, path: list | str, display: bool, depth: int = 0) -> str:
        if display:
            print(f"Executing: {path}, with depth: {depth}")
        for keypad in self.chain[depth:]:
            path = keypad.execute(path)
            if display:
                print(path)
        if display:
            print('##############')
        return path

    def solve(self, code: str) -> int:
        print(f"Solving {code}")
        possibles_paths = self.numeric_keypad.get_possibles_paths(code)
        print(f"First level: {possibles_paths}")
        shortest = min(self.direction_keypad.get_length(p, depth=self.number_of_directional_keypads) for p in possibles_paths)
        return shortest


if __name__ == '__main__':
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_1", 2, 126384
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 5, 31320
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 8, 521246
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 13, 56632476
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 2, 1972
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_1", 15, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 15, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 2, 0
    file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 3, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 4, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 5, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 6, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 7, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 8, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 9, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 10, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 11, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 12, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 13, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 14, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 15, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 16, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 17, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 18, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 19, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 20, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 21, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 22, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 23, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 24, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 25, 0

    with open(file) as f:
        codes = [str(line.strip()) for line in f.readlines()]

    machine = Machine(number_of_directional_keypads=number_of_directional_keypads)

    complexity = 0
    for code in codes:
        l = machine.solve(code)
        v = int(code.strip(A))
        print(f"Length: {l}, value: {v}")
        complexity += l * v

    print(f"{complexity = }")
    print(f"{solution = }")
    print(f"{complexity==solution = }")
