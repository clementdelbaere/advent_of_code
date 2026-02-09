import copy
import enum
import itertools
import math
import re
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable, Literal, ClassVar
from unittest import case

import numpy as np


Opcode = int
Operand = int


@dc.dataclass
class Program:
    codes: tuple[int, ...]

    @classmethod
    def from_line(cls, line: str) -> 'Program':
        return cls(tuple(int(code) for code in line.strip('Program: ').split(',')))

    def get_instruction_and_operand(self, pointer: int) -> tuple[Opcode, Operand] | tuple[None, None]:
        if pointer >= len(self.codes):
            return None, None
        return self.codes[pointer], self.codes[pointer + 1]

    def as_str(self) -> str:
        return ','.join(map(str, self.codes))

    def targets(self, group_by: int) -> list[str]:
        return [','.join(map(str, (self.codes[i + j] for j in range(group_by)))) for i in range(0, len(self.codes), group_by)]


@dc.dataclass
class Computer:
    program: Program
    registers: dict[str, int]
    pointer: int = 0

    output: list[int] = dc.field(default_factory=list)

    register_pattern = re.compile(r"Register\s+([A-Z]):\s+(\d+)")

    @classmethod
    def from_file(cls, file: Path) -> 'Computer':
        register_lines, program_lines = [], []
        with file.open() as f:
            while (line := f.readline()).strip() != '':
                register_lines.append(line.strip())
            while (line := f.readline()).strip() != '':
                program_lines.append(line.strip())
        registers = {}
        for line in register_lines:
            letter, value = cls.register_pattern.search(line).groups()
            registers[letter] = int(value)
        return cls(
            program=Program.from_line(program_lines[0]),
            registers=registers,
        )

    def get_combo_operand(self, operand: Operand) -> int:
        match operand:
            case 0 | 1 | 2 | 3:
                return operand
            case 4:
                return self.registers['A']
            case 5:
                return self.registers['B']
            case 6:
                return self.registers['C']
            case _:
                raise NotImplementedError

    def adv(self, operand: Operand) -> None:
        self.registers['A'] = int(self.registers['A'] / math.pow(2, self.get_combo_operand(operand)))

    def bxl(self, operand: Operand) -> None:
        self.registers['B'] = self.registers['B'] ^ operand

    def bst(self, operand: Operand) -> None:
        self.registers['B'] = self.get_combo_operand(operand) % 8

    def jnz(self, operand: Operand) -> None:
        if self.registers['A'] != 0:
            self.pointer = operand

    def bxc(self, operand: Operand) -> None:
        self.registers['B'] = self.registers['B'] ^ self.registers['C']

    def out(self, operand: Operand) -> None:
        self.output.append(self.get_combo_operand(operand) % 8)

    def bdv(self, operand: Operand) -> None:
        self.registers['B'] = int(self.registers['A'] / math.pow(2, self.get_combo_operand(operand)))

    def cdv(self, operand: Operand) -> None:
        self.registers['C'] = int(self.registers['A'] / math.pow(2, self.get_combo_operand(operand)))

    @cached_property
    def instructions(self) -> dict[Opcode, Callable[[Operand,], None]]:
        return {
            0: self.adv,
            1: self.bxl,
            2: self.bst,
            3: self.jnz,
            4: self.bxc,
            5: self.out,
            6: self.bdv,
            7: self.cdv,
        }

    def step(self) -> bool:
        instruction, operand = self.program.get_instruction_and_operand(pointer=self.pointer)
        if instruction is None:
            return False
        self.pointer += 2
        self.instructions[instruction](operand)
        return True

    def run(self, a: int = None) -> str:
        if a:
            self.registers['A'] = a
        while self.step():
            pass
        return self.get_output()

    def get_output(self) -> str:
        return ','.join(map(str, self.output))



def bin_to_int(num: str) -> int:
    return int(num, 2)

def int_to_bin(num: int) -> str:
    return bin(num)[2:].zfill(2)


@dc.dataclass
class Solver:
    file: Path
    group_by: int

    @property
    def computer(self) -> Computer:
        return Computer.from_file(file)

    @cached_property
    def wanted_results(self) -> list[str]:
        return list(reversed(self.computer.program.targets(self.group_by)))

    @cached_property
    def wanted_results_as_str(self) -> str:
        return self.computer.program.as_str()

    @cached_property
    def max_depth(self) -> int:
        return len(self.wanted_results)

    def run_for_a_bin(self, a: str) -> str:
        return self.computer.run(a=bin_to_int(a))

    def find_a_for_part(self, prefix: str, wanted_result: str, group_by: int) -> list[str]:
        # print(f"Looking for {wanted_result}")
        solutions: list[str] = []
        for added_part in map(''.join, itertools.product(['000', '001', '010', '011', '100', '101', '110', '111'], repeat=group_by)):
            a = prefix + added_part
            # print(f"testing: {a}")
            result = self.run_for_a_bin(a)
            # print(f"A: {a}: {result}")
            if result.startswith(wanted_result):
                # print(f"Found {a} for {wanted_result=}")
                solutions.append(a)
        return solutions

    def test_solution(self, a: str) -> bool:
        return self.run_for_a_bin(a) == self.wanted_results_as_str

    def solve(self) -> str | None:
        a_solution = math.inf
        solutions_to_explore = [('', 0)]
        while solutions_to_explore:
            a, depth = solutions_to_explore.pop()
            if depth < self.max_depth:
                for new_a in self.find_a_for_part(prefix=a, wanted_result=self.wanted_results[depth], group_by=self.group_by):
                    solutions_to_explore.extend([(new_a, depth + 1)])
            elif self.test_solution(a):
                print(f"Found solution: {a} ({bin_to_int(a)})")
                a_solution = min(a_solution, bin_to_int(a))
        return a_solution


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", "4,6,3,5,6,3,5,2,1,0"
    # file, solution = Path(__file__).parent / "input_demo_2", 117440
    file, solution = Path(__file__).parent / "input_real", 0

    solver = Solver(
        file=file,
        group_by=1
    )

    print(f"Solution: {solver.solve()}")
