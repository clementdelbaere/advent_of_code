from pathlib import Path
import dataclasses as dc


@dc.dataclass
class Instruction:
    initial_txt: str
    direction: int
    count: int

    @classmethod
    def from_str(cls, input_str: str) -> 'Instruction':
        return Instruction(
            initial_txt=input_str,
            direction=1 if input_str.startswith("R") else -1,
            count=int(input_str[1:]),
        )

    def __str__(self):
        return self.initial_txt + ": " + str(self.value)

    @property
    def value(self) -> int:
        return self.direction * self.count


@dc.dataclass
class Counter:
    current_value: int
    prev_value: int
    zero_counter: int = 0

    def apply_instruction(self, instruction: Instruction):
        print(instruction)
        current_count_raw = self.current_value + instruction.value

        print(f'{current_count_raw=}')

        turns = abs(current_count_raw // 100)
        print(f"raw_turns:{turns}")
        if current_count_raw < 0 and self.prev_value == 0:
            turns -= 1
        print(f"{turns=}")
        self.current_value = current_count_raw % 100

        # if current_count == 0 or prev_count == 0:
        #     turns = max(0, turns - 1)

        print('--------------------------')
        if self.current_value == 0:
            self.zero_counter += 1
            print(f"Adding 1 because fall on 0")
            turns = max(0, turns - 1)
        if turns != 0:
            self.zero_counter += turns
            print(f"Adding {turns} turns")
        print('--------------------------')

        self.prev_value = self.current_value
        print(f'{self.current_value=}')
        print('#########################')


if __name__ == '__main__':
    counter = Counter(current_value=50, prev_value=50)

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    with open(file) as f:
        for line in f.readlines():
            counter.apply_instruction(Instruction.from_str(line.strip()))

    # while True:
    #     counter.apply_instruction(Instruction.from_str(input('enter new dial: ').strip()))
    #     print(f"{counter.zero_counter=}")

    print(f"{counter.zero_counter=}")