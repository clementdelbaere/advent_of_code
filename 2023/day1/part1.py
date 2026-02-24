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



if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 142
    file, solution = Path(__file__).parent / "input_real", 0

    res = 0
    with file.open() as f:
        for line in f.readlines():
            digits = list(filter(str.isdigit, line.strip()))
            res += int(''.join((digits[0], digits[-1])))

    print(res)
    print(res==solution)
