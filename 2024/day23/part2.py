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


graph = nx.Graph()


def load_datas(file: Path):
    with open(file) as f:
        for line in f.readlines():
            n1, n2 = line.strip().split('-')
            graph.add_edge(n1, n2)


def show_graph():
    nx.draw(graph, with_labels=True, font_weight='bold')
    plt.show()


def get_largest_subset() -> str:
    return ','.join(sorted(max(nx.find_cliques(graph), key=len)))


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo_1"
    file = Path(__file__).parent / "input_real"

    load_datas(file)
    # show_graph()

    print(get_largest_subset())
