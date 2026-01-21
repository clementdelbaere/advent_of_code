from pathlib import Path
import dataclasses as dc
from itertools import combinations


@dc.dataclass
class Bank:
    batteries: list[str]

    @classmethod
    def from_str(cls, s: str) -> 'Bank':
        return Bank(batteries=[batterie for batterie in s])

    def find_max(self) -> int:
        max_joltage = 0
        for batteries in combinations(self.batteries, 2):
            if (joltage := int(''.join(batteries))) > max_joltage:
                max_joltage = joltage
        return max_joltage


if __name__ == '__main__':

    file = Path(__file__).parent / "input_demo"
    # file = Path(__file__).parent / "input_real"

    counter = 0
    with open(file) as f:
        for line in f.readlines():
            bank = Bank.from_str(line.strip())
            max_joltage = bank.find_max()
            print(f"Bank: {line.strip()}, found max: {max_joltage}")
            counter += max_joltage

    print(counter)