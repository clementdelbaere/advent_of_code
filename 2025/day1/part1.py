from dis import Instruction
from pathlib import Path
import dataclasses as dc


# file = Path(__file__).parent / "input_demo"
file = Path(__file__).parent / "input_real"


@dc.dataclass
class Instruction:
    direction: int
    count: int

    @classmethod
    def from_str(cls, input_str: str) -> Instruction:
        return Instruction(
            direction=1 if input_str.startswith("R") else -1,
            count=int(input_str[1:]),
        )

    @property
    def value(self) -> int:
        return self.direction * self.count


if __name__ == '__main__':
    instructions: list[Instruction] = []
    with open(file) as f:
        for line in f.readlines():
            instructions.append(Instruction.from_str(line.strip()))

    current_count = 50
    zero_count = 0
    for i in instructions:
        current_count = (current_count + i.value) % 100
        print(current_count)
        if current_count == 0:
            zero_count += 1

    print(f"{zero_count=}")