import itertools
import math
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np


@dc.dataclass
class Calculator:
    numbers: list[list[int]]
    operators: list[str]
    result: int = 0

    @classmethod
    def from_file(cls, file: Path) -> 'Calculator':
        with open(file) as f:
            lines = np.array([list(line.strip('\n')) for line in f.readlines()]).transpose()

        operators = lines[:,-1].tolist()
        while ' ' in operators:
            operators.remove(' ')

        numbers = []
        temp_lst = []
        for n_array in lines[:,:-1]:
            n_str = ''.join(n_array.tolist())
            try:
                temp_lst.append(int(n_str))
            except ValueError:
                numbers.append(temp_lst)
                temp_lst = []
        numbers.append(temp_lst)

        return cls(numbers=numbers, operators=operators)


    def do_the_operation(self) -> int:
        for i, operator in enumerate(self.operators):
            match operator:
                case '+':
                    self.result += sum(self.numbers[i])
                case '*':
                    self.result += math.prod(self.numbers[i])
                case _:
                    print(f"Unknown operation: {operator}")
        return self.result


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    calculator = Calculator.from_file(file)
    print(calculator.do_the_operation())
