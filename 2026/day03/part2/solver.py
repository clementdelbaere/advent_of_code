from functools import reduce
import itertools
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


def load_as_map(file: Path) -> np.ndarray:
    with file.open() as f:
        return np.array([list(l.strip()) for l in f.readlines()])


def load_as_indexes(file: Path) -> list[tuple[int, int]]:
    indexes = []
    for i, line in enumerate(file.open()):
        for j, char in enumerate(line.strip()):
            if char == "#":
                indexes.append((i, j))
    return indexes


def dist_squared(index_1: tuple[int, int], index_2: tuple[int, int]):
    return (index_2[0] - index_1[0])**2 + (index_2[1] - index_1[1])**2


def produit_scalaire(u: tuple[int, int], v: tuple[int, int]) -> int:
    return u[0] * v[0] + u[1] * v[1]


def vector(p1: tuple[int, int], p2: tuple[int, int]) -> tuple[int, int]:
    return (p2[0] - p1[0], p2[1] - p1[1])


def found_candidate_square(index_i: tuple[int, int], index_j: tuple[int, int]) -> tuple[tuple[int, int], tuple[int, int]] | None:
    xi, yi = index_i[0], index_i[1]
    xj, yj = index_j[0], index_j[1]
    nx, ny = (yj - yi), (xi - xj)
    candidates = [
        ((xi + nx, yi + ny),(xj + nx, yj + ny)),
        ((xi - nx, yi - ny),(xj - nx, yj - ny)),
    ]
    for candidate in candidates:
        if candidate[0][0] > xi and candidate[0][1] >= yi:
            return candidate
    return None


TREE = '#'


def check_tree(map, point: tuple[int, int]) -> bool:
    try:
        return map[*point] == TREE
    except IndexError:
        return False


def count_squares(map: np.ndarray, indexes: list[tuple[int, int]]):
    count = 0
    n = len(indexes)
    # print(f"{indexes=}")
    for i in range(n):
        print(f"{i}/{n}")
        index_i = indexes[i]
        for j in range(i+1, n):
            index_j = indexes[j]
            # print(f"Testing {i=}: {index_i}, {j=}: {index_j}")
            if (candidate := found_candidate_square(index_i, index_j)) is not None and all(check_tree(map, point) for point in candidate):
                # print(f"{index_i=}, {index_j=}, {candidate=}")
                count += 1
                # display(indexes=indexes, map=map, found_indexes=(index_i, index_j, *candidate))
    return count


def display(indexes: list[tuple[int, int]], map: np.ndarray, found_indexes: list[tuple[int, int]] = None):
    max_i, max_j = map.shape[0], map.shape[1]
    x, y = list(zip(*indexes))
    plt.plot(x, y, marker='o', linestyle='None', color='b')
    x_found, y_found = ([], []) if not found_indexes else list(zip(*found_indexes))
    plt.plot(x_found, y_found, marker='o', linestyle='None', color='r')
    plt.xlim(-1, max_i) # Set x-axis
    plt.ylim(-1, max_j) # Set y-axis  
    ax = plt.gca()
    ax.set_aspect('equal', adjustable='box')
    plt.show()


def main():
    datas = [
        (Path(__file__).parent / "input_demo_1", 1),
        (Path(__file__).parent / "input_demo_5", 5),
        (Path(__file__).parent / "input_demo_6", 6),
        (Path(__file__).parent / "input_demo_196", 196),
    ]

    # for folder, result in datas:
    #     files = list(folder.glob("*"))
    #     for file in files:
    #         map, indexes = load_as_map(file),load_as_indexes(file)
    #         nbr = count_squares(map, indexes)
    #         assert nbr == result, f"Expected {result}, got {nbr}"

    file = Path(__file__).parent / "input_real.txt"
    map = load_as_map(file)
    indexes = load_as_indexes(file)
    print(count_squares(map, indexes))


if __name__ == "__main__":
    main()
