import itertools
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np


@dc.dataclass
class WMS:
    intervals: list[tuple[int, int]]
    values: list[int]

    @classmethod
    def from_file(cls, file: Path) -> 'WMS':
        with open(file) as f:
            lines = [l.strip() for l in f.readlines()]
        return cls(
            [(int(interval.split('-')[0]), int(interval.split('-')[1])) for interval in lines[:lines.index('')]],
            [int(val) for val in lines[lines.index('')+1:]]
        )

    def test_value(self, value):
        for val_min, val_max in self.intervals:
            if val_min <= value <= val_max:
                return True
        return False

    def count_all_values(self) -> int:
        counter = 0
        for value in self.values:
            if self.test_value(value):
                counter += 1
        return counter


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    wms = WMS.from_file(file)
    print(wms.count_all_values())
