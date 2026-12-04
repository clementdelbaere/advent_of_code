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


def optimize_program(program: str) -> str:
    return ''.join(sorted(program, key=lambda str_to: (PATTERN.index(str_to) - 1 ) % len(PATTERN), reverse=True))


def main():
    # datas = [
    #     ("rybryb", 'rrbbyy', 32),
    #     ("vrvbvg", 'rvvvbg', 33),
    #     ("groovyyoyo", '', 55),
    #     ("roygbvroygbvroygbv", '', 103),
    # ]

    datas = [
        (load((Path(__file__)).parent / "input_real.txt"), '', 0),
    ]
    
    for program, target, result in datas:
        print(program)
        optimized = optimize_program(program)
        total_distance = compute_total_distance(optimized)
        print(f"{result = }")
        print(f"{total_distance = }")
        print(f"{optimized = }")
        print(f"{target = }")




if __name__ == "__main__":
    main()
