import copy
import enum
import itertools
import math
import re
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

numeric_table = [
    [7, 8, 9],
    [4, 5, 6],
    [1, 2, 3],
    [None, 0, A],
]

direction_table = [
    [None, UP, A],
    [LEFT, DOWN, RIGHT],
]


@dc.dataclass(frozen=True)
class KeyPad:
    input_data: list[list[str]]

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
        return [''.join(lst) for lst in itertools.product(*paths)]

    def execute(self, path: list | str) -> str:
        pressed_buttons = ''
        current_node = A
        for direction in path:
            if direction == A:
                pressed_buttons += current_node
            else:
                current_node = {self.graph.get_edge_data(*e)['direction']: e[1] for e in self.graph.out_edges(current_node)}[direction]
        return pressed_buttons


@dc.dataclass
class Machine:

    @cached_property
    def numeric_keypad(self) -> KeyPad:
        return KeyPad(numeric_table)

    @cached_property
    def direction_keypad(self) -> KeyPad:
        return KeyPad(direction_table)

    @cached_property
    def chain(self) -> tuple[KeyPad, ...]:
        return (
            self.direction_keypad,
            self.direction_keypad,
            self.direction_keypad,
            self.numeric_keypad,
        )

    @cached_property
    def reverse_chain(self) -> tuple[KeyPad, ...]:
        return tuple(self.chain[::-1])

    def execute(self, path: list | str) -> str:
        for keypad in self.chain:
            path = keypad.execute(path)
        return path

    def solve(self, code: str) -> int:
        print(f"Solving {code}")
        paths_to_treat = [code]
        for keypad in self.reverse_chain:
            new_paths_to_treat = []
            for p in paths_to_treat:
                new_paths_to_treat.extend(keypad.get_possibles_paths(p))
            paths_to_treat = new_paths_to_treat
        shortest = min(paths_to_treat, key=len)
        print(f"Found {shortest}")
        print(f"Giving: {self.execute(shortest)}")
        assert self.execute(shortest) == code
        return len(shortest)


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 126384
    # file, solution = Path(__file__).parent / "input_real", 0
    file, number_of_directional_keypads, solution = Path(__file__).parent / "input_real", 3, 0

    with open(file) as f:
        codes = [str(line.strip()) for line in f.readlines()]

    machine = Machine()

    # machine.execute('<vA<AA>>^AvAA<^A>A<v<A>>^AvA^A<vA>^A<v<A>^A>AAvA^A<v<A>A>^AAAvA<^A>A')

    # res = machine.numeric_keypad.get_possibles_paths('029A')

    counter = 0
    for code in codes:
        l = machine.solve(code)
        v = int(code.strip(A))
        print(f"Length: {l}, value: {v}")
        counter += l * v

    print(f"{counter = }")
    print(f"{counter==solution = }")
