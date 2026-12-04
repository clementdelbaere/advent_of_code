from functools import reduce
from pathlib import Path


def load(file: Path) -> list[int]:
    with file.open() as f:
        return f.readline().strip()


PATTERN = "roygbv"


def compute_distance(str_from: str, str_to: str):
    idx_from = PATTERN.index(str_from)
    idx_to = PATTERN.index(str_to)
    return (idx_to - idx_from - 1 ) % len(PATTERN) + 1


def compute_total_distance(program: str) -> int:
    total_distance = 0
    program = PATTERN[0] + program
    for i, j in zip(program, program[1:]):
        dist = compute_distance(i, j)
        total_distance += dist
    return total_distance


def main():
    # datas = [
    #     (Path(__file__).parent / "input_demo1.txt", 16),
    #     (Path(__file__).parent / "input_demo2.txt", 11),
    #     (Path(__file__).parent / "input_demo3.txt", 30),
    #     (Path(__file__).parent / "input_demo4.txt", 35),
    # ]

    datas = [
        (Path(__file__).parent / "input_real.txt", 0),
    ]
    
    for file, result in datas:
        program = load(file)
        print(program)
        total_distance = compute_total_distance(program)
        print(f"{result = }")
        print(f"{total_distance = }")




if __name__ == "__main__":
    main()
