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


POSSIBLE_DIGIT = {
    'one': '1',
    'two': '2',
    'three': '3',
    'four': '4',
    'five': '5',
    'six': '6',
    'seven': '7',
    'eight': '8',
    'nine': '9'
} | {str(i): str(i) for i in range(1, 10)}


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_2", 281
    file, solution = Path(__file__).parent / "input_real", 0

    res = 0
    with file.open() as f:
        for line in f.readlines():
            min_index, min_value = len(line), None
            max_index, max_value = -1, None
            for sub_string, value in POSSIBLE_DIGIT.items():
                indexes = [m.start() for m in re.finditer(sub_string, line)]
                if len(indexes) > 0:
                    if min(indexes) < min_index:
                        min_index = min(indexes)
                        min_value = value
                    if max(indexes) > max_index:
                        max_index = max(indexes)
                        max_value = value
            res += int(min_value + max_value)

    print(res)
    print(res==solution)
