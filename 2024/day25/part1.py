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
from networkx.classes import neighbors


@dc.dataclass(frozen=True)
class Key:
    heights: list[int]

    @classmethod
    def from_lines(cls, lines: list[str]) -> 'Key':
        heights = [0] * len(lines[0])
        for line in reversed(lines[:-1]):
            for i in range(len(line)):
                if line[i] == '#':
                    heights[i] += 1
        return cls(heights)



@dc.dataclass(frozen=True)
class Lock:
    heights: list[int]

    @classmethod
    def from_lines(cls, lines: list[str]) -> 'Lock':
        heights = [0] * len(lines[0])
        for line in lines[1:]:
            for i in range(len(line)):
                if line[i] == '#':
                    heights[i] += 1
        return cls(heights)


keys: list[Key] = []
locks: list[Lock] = []


def load_block(lines: list[str]):
    if lines[0].count('.') == len(lines[0]):
        keys.append(Key.from_lines(lines))
    else:
        locks.append(Lock.from_lines(lines))



def load_file(file: Path):
    with file.open() as f:
        while True:
            lines = []
            while (line:=f.readline()) not in ['\n', '']:
                lines.append(line.strip())
            load_block(lines)
            if not line:
                break


def overlap(lock: Lock, key: Key) -> bool:
    return any((l+k)>5 for l, k in zip(lock.heights, key.heights))


def get_output_number() -> int:
    ok_counter = 0
    for lock in locks:
        for key in keys:
            if not overlap(lock, key):
                ok_counter += 1
    return ok_counter


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 3
    file, solution = Path(__file__).parent / "input_real", 0

    load_file(file)
    res = get_output_number()
    print(res)
    print(res==solution)
