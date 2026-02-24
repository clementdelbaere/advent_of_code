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

    def execute(self, path: list | str) -> str:
        pressed_buttons = ''
        current_node = A
        for direction in path:
            if direction == A:
                pressed_buttons += current_node
            else:
                current_node = {self.graph.get_edge_data(*e)['direction']: e[1] for e in self.graph.out_edges(current_node)}[direction]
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
    def cache(self) -> dict[str, str]:
        return dict()

    def select_path(self, paths: list[str]) -> str:
        return min(paths, key=lambda p: len(min(self.get_possibles_paths(p), key=len)))

    def get_path_per_button(self, path_per_button: str) -> str:
        if path_per_button not in self.cache:
            # print(f"Adding: {path_per_button}")
            paths = self.get_possibles_paths(path_per_button)
            self.cache[path_per_button] = self.select_path(paths)
            # print(f"Selected {self.cache[path_per_button]} among {paths}")
        return self.cache[path_per_button]

    def get_optimized_path(self, path: str) -> str:
        # print(f"{path=}")
        paths_per_button = [s + A for s in path.split(A)[:-1]]
        # print(paths_per_button)
        final_path = ''
        for path_per_button in paths_per_button:
            final_path += self.get_path_per_button(path_per_button)
        # print(f"Found: {final_path}")
        return final_path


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

        # for p in possibles_paths:
        #     self.execute(p, display=True, depth=self.number_of_directional_keypads)

        for i in range(self.number_of_directional_keypads):
            print(f"\r{i=}, {len(possibles_paths[0])}", flush=True, end='')
            new_possible_paths = []
            for p in possibles_paths:
                new_possible_paths.append(self.direction_keypad.get_optimized_path(p))
            possibles_paths = new_possible_paths
        shortest = min(possibles_paths, key=len)

        print(f"Found {shortest}")
        assert self.execute(shortest, display=True) == code
        return len(shortest)


if __name__ == '__main__':
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_1", 2, 126384
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 2, 1972
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 5, 31320
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 8, 521246
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 13, 56632476
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_1", 15, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_demo_2", 15, 0
    # file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 25, 0
    file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 2, 0

    with open(file) as f:
        codes = [str(line.strip()) for line in f.readlines()]

    machine = Machine(number_of_directional_keypads=number_of_directional_keypads)

    # # test = '<A^A^>^AvvvA'
    # test = '<A^A^^>AvvvA' # v<<A>^>A<A>A<AAv>A^Av<AAA^>A
    # # test = '<A^A>^^AvvvA'
    #
    # path = machine.direction_keypad.get_optimized_path(test)
    # path = machine.direction_keypad.get_optimized_path(path)
    #
    # machine.execute(path, display=True, depth=number_of_directional_keypads-2)

    # res = machine.numeric_keypad.get_possibles_paths('029A')
    # <vA<AA>>^AvAA<^A>A<v<A>>^AvA^A<vA>^A<v<A>^A>AAvA^A<v<A>A>^AAAvA<^A>A
    # v<<A>>^A<A>AvA<^AA>A<vAAA>^A
    # <A^A>^^AvvvA
    # 029A

    # machine.execute('<vA<AA>>^AvAA<^A>A<v<A>>^AvA^A<vA>^A<v<A>^A>AAvA^A<v<A>A>^AAAvA<^A>A', display=True)
    # machine.execute('v<<A>>^A<A>AvA<^AA>A<vAAA>^A', depth=1, display=True)
    # machine.execute('<A^A>^^AvvvA', depth=2, display=True)

    complexity = 0
    for code in codes:
        l = machine.solve(code)
        v = int(code.strip(A))
        print(f"Length: {l}, value: {v}")
        complexity += l * v

    print(f"{complexity = }")
    print(f"{solution = }")
    print(f"{complexity==solution = }")
