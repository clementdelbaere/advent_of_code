import enum
import math
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable

OPERATOR: dict[str, Callable[[Iterable[int, ]], int]] = {
    '*': math.prod,
    '+': sum,
    '||': lambda lst: int(''.join([str(elem) for elem in lst])),
}


@dc.dataclass
class Equation:
    result: int
    members: tuple[int, ...]

    @classmethod
    def from_line(cls, line: str) -> 'Equation':
        [results_str, members_str] = line.strip().split(':')
        return cls(
            result=int(results_str),
            members=tuple(map(int, members_str.strip().split(' '))),
        )

    def calculate_value(self, value: int, operators: tuple[str, ...]) -> int:
        return OPERATOR[operators[-1]]((value, self.members[len(operators)]))


Node = tuple[int, tuple[str, ...]]

def solve(equation: Equation) -> tuple[bool, tuple[str, ...]]:
    solutions: list[Node] = [(equation.members[0], tuple())]
    while solutions:
        solution = solutions.pop(-1)
        if len(solution[1]) == len(equation.members)-1 and solution[0] == equation.result:
            return True, solution[1]
        elif len(solution[1]) < len(equation.members)-1:
            for operator in OPERATOR:
                operators = solution[1] + (operator,)
                solutions.append((equation.calculate_value(solution[0], operators), operators))
    return False, tuple()


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    with file.open() as f:
        equations = [Equation.from_line(line) for line in f.readlines()]

    counter = sum([e.result for e in equations if solve(e)[0]])
    print(f"{counter=}")
