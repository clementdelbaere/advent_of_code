import enum
import itertools
import math
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable
import numpy as np


@dc.dataclass(frozen=True)
class Segment:
    size: int
    id: int = None

    def __post_init__(self):
        if self.size <= 0:
            raise ValueError(f"Segment size {self.size=}")

    def is_void(self) -> bool:
        return self.id is None

    def to_str(self) -> str:
        return ''.join(['.' if self.is_void() else str(self.id)] * self.size)

    def cut(self, size) -> tuple['Segment', 'Segment']:
        if size >= self.size:
            raise ValueError(f"Cut {size} to high ({self.size=})")
        return (
            Segment(size=size, id=self.id),
            Segment(size=self.size-size, id=self.id)
        )

    def value(self, index: int) -> int:
        return sum(map(lambda x: x * self.id, range(index, index+self.size)))


@dc.dataclass
class Disk:
    segments: list[Segment]

    @classmethod
    def from_line(cls, line: str) -> 'Disk':
        segments = []
        for i, block in enumerate(line.strip()):
            try:
                segments.append(Segment(
                    size=int(block),
                    id=int(i / 2) if i % 2 == 0 else None
                ))
            except ValueError:
                pass
        return cls(segments)

    def print(self):
        # print(self.segments)
        print(''.join([segment.to_str() for segment in self.segments]))

    _last_index: int = 0
    def _first_void(self) -> tuple[int, Segment]:
        for i in range(self._last_index, len(self.segments)):
            if self.segments[i].is_void():
                self._last_index = i
                return i, self.segments.pop(i)
        raise StopIteration()

    def _organisation_step(self):
        void_index, void_segment = self._first_void()
        segment = self.segments.pop()
        new_void_segment = None
        segment_to_insert, segment_to_append = None, None
        if void_segment.size > segment.size:
            _, new_void_segment = void_segment.cut(segment.size)
            segment_to_insert = segment
        elif void_segment.size == segment.size:
            segment_to_insert = segment
        else:
            segment_to_insert, segment_to_append = segment.cut(void_segment.size)
        if new_void_segment:
            self.segments.insert(void_index, new_void_segment)
        if segment_to_insert:
            self.segments.insert(void_index, segment_to_insert)
        if segment_to_append:
            self.segments.append(segment_to_append)

    def organize_segments(self):
        self.print()
        while True:
            try:
                self._organisation_step()
                # self.print()
                # input('hzdbcjhsdbc')
            except StopIteration:
                break
        print("Finished")

    def checksum(self) -> int:
        index = 0
        checksum = 0
        for segment in self.segments:
            checksum += segment.value(index)
            index += segment.size
        return checksum


if __name__ == '__main__':
    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    with file.open() as f:
        disk = Disk.from_line(file.read_text().strip())

    disk.organize_segments()
    print(f"{disk.checksum()=}")
