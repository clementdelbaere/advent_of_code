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


all_sequences = set()


def generate_secret_sequences(secret: int, repeat: int) -> dict[tuple[int, int, int, int], int]:
    sequence_mapping = dict()
    sequence = []
    price = secret % 10
    for _ in range(repeat):
        secret = step(secret)
        previous = price
        price = secret % 10
        changes = price - previous
        sequence = (sequence + [changes])[-4:]
        if len(sequence) == 4 and tuple(sequence) not in sequence_mapping:
            sequence_mapping[tuple(sequence)] = price
            all_sequences.add(tuple(sequence))
    return sequence_mapping


def find_optimum_mapping(all_mapping: list[dict[tuple[int, int, int, int], int]]) -> dict[tuple[int, int, int, int], int]:
    return {
        sequence: sum(
            d.get(sequence, 0) for d in all_mapping
        )
        for sequence in all_sequences
    }


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 37327623
    # file, solution = Path(__file__).parent / "input_demo_2", 23
    file, solution = Path(__file__).parent / "input_real", 0

    with file.open() as f:
        codes = [int(line.strip()) for line in f.readlines()]


    mappings = []
    for i, code in enumerate(codes):
        print(f"\rGenerating sequence {i}/{len(codes)}", flush=True, end='')
        mappings.append(generate_secret_sequences(code, repeat=2000))

    print()

    optimum_mapping = find_optimum_mapping(mappings)

    print(max(optimum_mapping.values()))
