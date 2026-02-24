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


def mix_and_prune(secret: int, result: int) -> int:
    return (secret ^ result) % 16777216


@lru_cache(None)
def step(secret: int) -> int:
    secret = mix_and_prune(secret, secret * 64)
    secret = mix_and_prune(secret, int(secret / 32))
    secret = mix_and_prune(secret, secret * 2048)
    return secret


def compute(secret: int, repeat: int) -> int:
    start = secret
    for _ in range(repeat):
        secret = step(secret)
    print(f"{start}: {secret}")
    return secret


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 37327623
    file, solution = Path(__file__).parent / "input_real", 0

    with file.open() as f:
        codes = [int(line.strip()) for line in f.readlines()]

    value = 0
    for code in codes:
        value += compute(code, 2000)

    print(f"{value=}")