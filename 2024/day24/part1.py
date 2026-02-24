import copy
import enum
import itertools
import math
import re
from collections import defaultdict
from functools import cached_property, lru_cache
from pathlib import Path
import dataclasses as dc
from pprint import pprint
from typing import Callable, Iterable, Literal, ClassVar
import networkx as nx
import numpy as np
from matplotlib import pyplot as plt
from networkx.classes import neighbors


values: dict[str, int] = dict()


def load_value(line: str):
    name, val = line.strip().split(': ')
    values[name] = int(val)


operators = {
    'AND': lambda a, b: a & b,
    'XOR': lambda a, b: a ^ b,
    'OR': lambda a, b: a | b,
}


@dc.dataclass
class Gates:
    inputs: tuple[str, str]
    output: str
    operator: str

    def get_result(self) -> int:
        return operators[self.operator](values[self.inputs[0]], values[self.inputs[1]])

    @property
    def can_run(self) -> bool:
        return self.inputs[0] in values and self.inputs[1] in values

gates: list[Gates] = list()


def load_operator(line: str):
    in_1, operator, in_2, _, output = line.strip().split(' ')
    gates.append(Gates(inputs=(in_1, in_2), output=output, operator=operator))


def load_file(file: Path):
    with file.open() as f:
        while (line := f.readline()) != '\n':
            load_value(line)
        while (line := f.readline()) != '':
            load_operator(line)


def run_calculation():
    while len(gates) > 0:
        gate = gates.pop(0)
        if gate.can_run:
            values[gate.output] = gate.get_result()
        else:
            gates.append(gate)


def get_output_number() -> int:
    res_str = ''
    for k, v in sorted(((a, b) for a, b in values.items() if a.startswith('z')), reverse=True, key=lambda a: a[0]):
        res_str += str(v)
    return int(res_str, 2)


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 4
    # file, solution = Path(__file__).parent / "input_demo_2", 2024
    file, solution = Path(__file__).parent / "input_real", 0

    load_file(file)
    run_calculation()
    res = get_output_number()
    print(res)
    print(res==solution)
