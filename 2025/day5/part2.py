import itertools
from enum import Enum
from pathlib import Path
import dataclasses as dc

import numpy as np


@dc.dataclass
class WMS:
    intervals: list[tuple[int, int]]

    @classmethod
    def from_file(cls, file: Path) -> 'WMS':
        with open(file) as f:
            lines = [l.strip() for l in f.readlines()]
        return cls(
            [(int(interval.split('-')[0]), int(interval.split('-')[1])) for interval in lines[:lines.index('')]]
        )

    def test_value(self, value):
        for val_min, val_max in self.intervals:
            if val_min <= value <= val_max:
                return True
        return False

    def merge_intervals(self) -> int:
        self.intervals.sort(key=lambda x: x[0])
        print(self.intervals)
        i = 0
        while i < len(self.intervals) - 1:
            if self.intervals[i][1] >= self.intervals[i + 1][0]:
                new_interval = (self.intervals[i][0], max(self.intervals[i][1], self.intervals[i+1][1]))
                self.intervals.pop(i)
                self.intervals.pop(i)
                self.intervals.insert(i, new_interval)
            else:
                i+=1
        print(self.intervals)

    def count_values(self) -> int:
        counter = 0
        for interval in self.intervals:
            counter += interval[1] - interval[0] + 1
        return counter


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    wms = WMS.from_file(file)
    wms.merge_intervals()
    print(wms.count_values())
