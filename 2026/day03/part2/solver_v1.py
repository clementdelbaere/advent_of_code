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


# def count_squares(indexes: list[tuple[int, int]], max_i: int, max_j: int):
#     count = 0
#     for i, index_1 in enumerate(indexes):
#         print(f"{i=}, {index_1=}")
#         for j, index_2 in enumerate(indexes[i+1:]):
#             width = dist_squared(index_1, index_2)
#             print(f"{j=}, {index_2=}, {width=}")
#             for k, index_3 in enumerate(indexes[i+j+1:]):
#                 print(f"{k=}, {index_3=}")
#                 if dist_squared(index_1, index_3) == width:
#                     for index_4 in indexes[i+j+k+1:]:
#                         print(f"{index_4=}")
#                         if dist_squared(index_3, index_4) == width and produit_scalaire(vector(index_1, index_4), vector(index_2, index_3)):
#                             print(f"Found")
#                             for i in [index_1, index_2,index_3, index_4]:
#                                 print(i)
#                             display(indexes, max_i, max_j, [index_1, index_2, index_3, index_4])
#                             count += 1
#     return count


def count_squares(indexes: list[tuple[int, int]], max_i: int, max_j: int):
    count = 0
    n = len(indexes)
    widths = set()
    for i in range(n):
        print(f"{i}/{n}")
        index_i = indexes[i]
        # print(f"{i=}, {index_i=}")
        for j in range(i + 1, n):
            index_j = indexes[j]
            i_j = dist_squared(index_i, index_j)
            # print(f"    {j=}, {index_j=}, {i_j=}")
            for k in range(j+1, n):
                index_k = indexes[k]
                i_k = dist_squared(index_i, index_k)
                # print(f"        {k=}, {index_k=}, {i_k=}")
                if i_k == i_j:
                    for l in range(k+1, n):
                        index_l = indexes[l]
                        k_l = dist_squared(index_k, index_l)
                        # print(f"            {l=}, {index_l=}, {k_l=}")
                        if i_j == k_l and dist_squared(index_i, index_l) == dist_squared(index_j, index_k):
                            # print(f"Found")
                            # for i in [index_i, index_j,index_k, index_l]:
                                # print(i)
                            # display(indexes, max_i, max_j, [index_i, index_j, index_k, index_l])
                            count += 1
                            widths.add(i_j)
    print(sorted(widths))
    return count



def display(indexes: list[tuple[int, int]], max_i: int, max_j: int, found_indexes: list[tuple[int, int]] = None):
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
        # (Path(__file__).parent / "input_demo_1", 1),
        # (Path(__file__).parent / "input_demo_5", 5),
        # (Path(__file__).parent / "input_demo_6", 6),
        # (Path(__file__).parent / "input_demo_196", 196),
    ]

    for folder, result in datas:
        files = list(folder.glob("*"))
        for file in files:
            map = load_as_map(file)
            # print(map)
            indexes = load_as_indexes(file)
            print(indexes)
            # display(indexes, max_i=map.shape[0], max_j=map.shape[1])
            # print(len(indexes))
            nbr = count_squares(indexes, max_i=map.shape[0], max_j=map.shape[1])
            assert nbr == result, f"Expected {result}, got {nbr}"

    file = Path(__file__).parent / "input_real.txt"
    map = load_as_map(file)
    print(count_squares(load_as_indexes(file), max_i=map.shape[0], max_j=map.shape[1]))


if __name__ == "__main__":
    main()
