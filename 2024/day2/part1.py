from pathlib import Path
import dataclasses as dc


@dc.dataclass
class Report:
    numbers: list[int]

    @classmethod
    def from_line(cls, line: str) -> 'Report':
        return cls(numbers=[int(n) for n in line.strip().split(" ")])

    def is_valid(self) -> bool:
        increasing = None
        for a, b in zip(self.numbers, self.numbers[1:]):
            if not 1 <= abs(a - b) <= 3:
                return False
            if increasing is not None and (a > b) != increasing:
                return False
            else:
                increasing = (a > b)
        return True


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    safe_counter = 0
    with file.open() as f:
        for line in f.readlines():
            report = Report.from_line(line)
            safe_counter += 1 if report.is_valid() else 0

    print(safe_counter)