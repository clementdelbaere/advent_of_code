import math
from pathlib import Path
import dataclasses as dc


@dc.dataclass
class Interval:
    start: int
    end: int

    @classmethod
    def from_str(cls, input_str: str) -> 'Interval':
        print(f"'{input_str}'")
        return Interval(
            start=int(input_str.split('-')[0]),
            end=int(input_str.split('-')[1]),
        )

    @staticmethod
    def is_invalid(s: str) -> bool:
        # print(f"### {len(s)=}")
        # print(f"### {int(math.sqrt(len(s)))=}")
        for size in range(1, int(len(s)/2) + 1):
            # print(f"## {size=}")
            # print(f"## {len(s) % size == 0=}")
            # print(f"## {s[:size] * int(len(s) / size)=}")
            if len(s) % size == 0 and s[:size] * int(len(s) / size) == s:
                return True
        return False

    def get_invalid_IDs(self) -> list[int]:
        ids = []
        for i in range(self.start, self.end + 1):
            s = str(i)
            # print(f"##### Testing: {s}")
            if self.is_invalid(s):
                ids.append(i)
                print(f"Found {i}")
        return ids


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    counter = 0
    with open(file) as f:
        for interval_str in f.readline().strip().split(','):
            interval = Interval.from_str(interval_str)
            counter += sum(interval.get_invalid_IDs())
    print(f"{counter=}")

    # Interval(1188511885, 1188511885+1).get_invalid_IDs()
