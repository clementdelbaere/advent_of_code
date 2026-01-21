import itertools
import math
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np


@dc.dataclass
class Calculator:
    items: list[list[str]]
    result: int = 0

    @classmethod
    def from_file(cls, file: Path) -> 'Calculator':
        with open(file) as f:
            items = []
            for line in f.readlines():
                lst = line.strip().split(' ')
                while '' in lst:
                    lst.remove('')
                items.append(lst)
        return cls(items)

    def do_the_operation(self) -> int:
        for operation in zip(*self.items):
            match operation[-1]:
                case '+':
                    self.result += sum([int(v) for v in operation[:-1]])
                case '*':
                    self.result += math.prod([int(v) for v in operation[:-1]])
                case _:
                    print(f"Unknown operation: {operation}")
        return self.result


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    calculator = Calculator.from_file(file)
    print(calculator.do_the_operation())
