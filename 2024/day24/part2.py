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


operators = {
    'AND': lambda a, b: a & b,
    'XOR': lambda a, b: a ^ b,
    'OR': lambda a, b: a | b,
}


def load_file(file: Path) -> nx.DiGraph:
    graph = nx.DiGraph()
    with file.open() as f:
        while (line := f.readline()) != '\n':
            name, val = line.strip().split(': ')
            graph.add_node(name, value=int(val))
        while (line := f.readline()) != '':
            in_1, operator, in_2, _, output = line.strip().split(' ')
            for n in in_1, in_2, output:
                if n not in graph.nodes:
                    graph.add_node(n)
            for e in (in_1, output), (in_2, output):
                graph.add_edge(*e, operator=operator)
    return graph


def plot_graph(graph: nx.DiGraph):
    nx.draw(graph, with_labels=True, font_weight='bold')
    plt.show()


def run_calculation(graph: nx.DiGraph) -> str:
    for node in nx.topological_sort(graph):
        predecessors = list(graph.predecessors(node))
        pred_values = [graph.nodes[pred]['value'] for pred in predecessors]
        if pred_values:
            graph.nodes[node]['value'] = operators[graph.get_edge_data(predecessors[0], node)['operator']](*pred_values)
    return get_bin_number('z', graph)


def get_bin_number(prefix: str, graph: nx.DiGraph) -> str:
    res_str = ''
    for node in sorted(filter(lambda n: n.startswith(prefix), graph.nodes), reverse=True):
        res_str += str(graph.nodes[node]['value'])
    return res_str


def bin_to_int(num: str) -> int:
    return int(num, 2)


def int_to_bin(num: int, size: int) -> str:
    return bin(num)[2:].zfill(size)


def get_wanted_z(graph: nx.DiGraph) -> str:
    z_length = len(list(filter(lambda n: n.startswith('z'), graph.nodes)))
    # return int_to_bin(bin_to_int(get_bin_number('x', graph)) + bin_to_int(get_bin_number('y', graph)), z_length)
    return int_to_bin(bin_to_int(get_bin_number('x', graph)) & bin_to_int(get_bin_number('y', graph)), z_length)


def validate_graph(graph: nx.DiGraph) -> bool:
    return get_wanted_z(graph) == get_bin_number('z', graph)


def get_invalid_outputs(graph: nx.DiGraph) -> list[str]:
    wanted_z = get_wanted_z(graph)
    actual_z = get_bin_number('z', graph)
    return [
        'z' + str(i).zfill(2)
        for i in range(len(wanted_z))
        if wanted_z[i] != actual_z[i]
    ]


def apply_swap(graph: nx.DiGraph, swaps: tuple[tuple[str, str], ...]) -> nx.DiGraph:
    for n1, n2 in swaps:
        pred_1 = list(graph.predecessors(n1))
        pred_2 = list(graph.predecessors(n2))
        operator = ''
        for n, pred in [(n1, pred_1), (n2, pred_2)]:
            for p in pred:
                operator = graph.get_edge_data(p, n)['operator']
                graph.remove_edge(p, n)
        for n, pred in [(n1, pred_2), (n2, pred_1)]:
            for p in pred:
                graph.add_edge(p, n, operator=operator)
    return graph


def get_swaps(graph: nx.DiGraph, nbr_swap: int) -> Iterable[tuple[tuple[str, str], ...]]:
    swappable_nodes = list(filter(lambda n: not (n.startswith('x') or n.startswith('y')), graph.nodes))
    possible_single_swaps = itertools.combinations(swappable_nodes, 2)
    return itertools.combinations(possible_single_swaps, nbr_swap)


def format_swap(swap: tuple[tuple[str, str], ...]) -> str:
    lst = []
    for a in swap:
        lst.extend(a)
    return ','.join(sorted(lst))


def solve(graph: nx.DiGraph, nbr_swap: int) -> str:
    # for swap in get_swaps(graph, nbr_swap=nbr_swap):
    for swap in ((('z05', 'z02'), ('z01', 'z00')),):
        print(swap, format_swap(swap))
        graph = apply_swap(graph, swap)
        if validate_graph(graph):
            print(f"Winning swap: {swap}")
            return
        graph = apply_swap(graph, swap)
    print('aaaa')

if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 4
    # file, solution = Path(__file__).parent / "input_demo_2", 2024
    # file, nbr_swap, solution = Path(__file__).parent / "input_demo_3", 2, "z00,z01,z02,z05"
    file, nbr_swap, solution = Path(__file__).parent / "input_demo_4", 2, "z00,z01,z02,z05"
    # file, nbr_swap, solution = Path(__file__).parent / "input_real", 4, ""

    graph = load_file(file)
    res = run_calculation(graph)
    print(f"{res=}")
    print(f"{bin_to_int(res)=}")
    print(f"{validate_graph(graph)=}")

    solve(graph, nbr_swap)

    # target = get_number('x', values) + get_number('y', values)
    # print(f"{target=}")
    #
    # res = run_calculation()
    # print(res)
    # print(res==solution)
