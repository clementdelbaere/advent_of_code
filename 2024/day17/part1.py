import copy
import enum
import itertools
import math
import re
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable, Literal, ClassVar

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

    def run(self) -> str:
        while self.step():
            pass
        return self.get_output()

    def get_output(self) -> str:
        return ','.join(map(str, self.output))


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", "4,6,3,5,6,3,5,2,1,0"
    file, solution = Path(__file__).parent / "input_real", 0

    computer = Computer.from_file(file)
    print(computer)
    result = computer.run()
    print(f"{result=}")
    print(f"{result==solution=}")

