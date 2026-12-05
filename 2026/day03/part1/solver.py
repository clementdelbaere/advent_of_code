from functools import reduce
import itertools
from pathlib import Path
import numpy as np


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


TREE = "#"


def count_squares(map_str: np.ndarray) -> int:
    count = 0
    print(map_str.shape)
    for i, j in itertools.product(range(map_str.shape[0]), range(map_str.shape[1])):
        if map_str[i, j] == TREE:
            for width in range(1, map_str.shape[1] - j ):
                if map_str[i ,(new_j := j + width)] == TREE and (i + width) < map_str.shape[0]:
                    if map_str[(new_i := i + width), j] == map_str[new_i, new_j] == TREE:
                        count += 1
                        print(f"Found one: {i, j, width}")
    return count


def main():
    datas = [
        (Path(__file__).parent / "input_demo_1", 1),
        (Path(__file__).parent / "input_demo_2", 2),
        (Path(__file__).parent / "input_demo_5", 5),
        (Path(__file__).parent / "input_demo_30", 30),
    ]

    for folder, result in datas:
        files = list(folder.glob("*"))
        for file in files:
            map = load_as_map(file)
            print(map)
            # indexes = load_as_indexes(file)
            # print(indexes)
            # print(len(indexes))
            nbr = count_squares(map)
            assert nbr == result, f"Expected {result}, got {nbr}"

    file = Path(__file__).parent / "input_real.txt"
    print(count_squares(load_as_map(file)))


if __name__ == "__main__":
    main()
