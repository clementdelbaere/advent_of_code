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


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    stones = from_file(file)

    print(stones)

    for _ in range(25):
        stones = list(itertools.chain.from_iterable([stone.get_children() for stone in stones]))
        print(stones)

    print(f"{len(stones)=}")
