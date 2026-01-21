import contextlib
from pathlib import Path
import dataclasses as dc


@dc.dataclass
class Bank:
    batteries: list[int]
    joltage_size: int = 12
    pile: list[int] = None

    @classmethod
    def from_str(cls, s: str) -> 'Bank':
        return Bank(batteries=[int(batterie) for batterie in s])

    def find_cut_index(self, batterie_value: int) -> int:
        with contextlib.suppress(ValueError):
            return [v < batterie_value for v in self.pile].index(True)
        return len(self.pile)

    def stack(self):
        batterie_value = self.batteries.pop(0)
        cut_index = self.find_cut_index(batterie_value)
        print(f"{cut_index=}")
        if cut_index + 1 + len(self.batteries) < self.joltage_size:
            # il ne reste pas assez de batteries pour remplir la pile
            cut_index = self.joltage_size - len(self.batteries) - 1
            print(f"{cut_index=}")
        self.pile = (self.pile[:cut_index] + [batterie_value])[:self.joltage_size]

    def find_max(self) -> int:
        self.pile = []
        print(f"{self.pile=}")
        print(f"{self.batteries=}")
        while self.batteries:
            # input('###################################')
            self.stack()
            print(f"{self.pile=}")
            print(f"{self.batteries=}")
        print(f"{len(self.pile)=}")
        return int(''.join([str(i) for i in self.pile]))


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    counter = 0
    with open(file) as f:
        for line in f.readlines():
            print(line.strip())
            bank = Bank.from_str(line.strip())
            max_joltage = bank.find_max()
            print(f"Bank: {line.strip()}, found max: {max_joltage}")
            counter += max_joltage

    print(counter)