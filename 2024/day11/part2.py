import enum
import itertools
import math
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable
import numpy as np


@dc.dataclass
class Stone:
    value: int

    def __repr__(self):
        return str(self.value)

    def get_children(self) -> list['Stone']:
        if self.value == 0:
            return [Stone(1)]
        if (length:=len(value_str:=str(self.value))) % 2 == 0:
            return [Stone(int(value_str[:int(length/2)])), Stone(int(value_str[int(length/2):]))]
        return [Stone(self.value * 2024)]


def from_file(file: Path) -> list[Stone]:
    with file.open() as f:
        return [Stone(int(v)) for v in f.readline().strip().split(' ')]


already_visited: dict[tuple[int, int], int] = dict()


def get_number_of_children_stones(stone: Stone, depth: int) -> int:
    if depth == 0:
        return 1
    results = []
    for child in stone.get_children():
        if (child.value, depth) not in already_visited:
            result = get_number_of_children_stones(child, depth - 1)
            results.append(result)
            already_visited[(child.value, depth)] = result
        else:
            results.append( already_visited[(child.value, depth)])
    return sum(results)


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    stones = from_file(file)

    print(stones)

    blink_time = 75

    number = sum(get_number_of_children_stones(stone, blink_time) for stone in stones)

    print(f"{number=}")
