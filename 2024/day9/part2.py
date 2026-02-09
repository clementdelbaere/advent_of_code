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
        return sum(map(lambda x: x * (self.id or 0), range(index, index+self.size)))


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
        print(self.segments)
        print(''.join([segment.to_str() for segment in self.segments]))

    _last_id_treated: int = math.inf
    def _next_segment(self) -> tuple[int | None, Segment | None]:
        for i in range(len(self.segments) - 1, -1, -1):
            if not self.segments[i].is_void() and self.segments[i].id < self._last_id_treated:
                self._last_id_treated = self.segments[i].id
                return i, self.segments.pop(i)
        return None, None

    def _first_fitting_void(self, size: int, max_index: int) -> tuple[int | None, Segment | None]:
        for i in range(max_index):
            if self.segments[i].is_void() and self.segments[i].size >= size:
                return i, self.segments.pop(i)
        return None, None

    def _organisation_step(self):
        segment_index, segment = self._next_segment()
        if segment_index is None:
            raise StopIteration
        void_index, void_segment = self._first_fitting_void(size=segment.size, max_index=segment_index)
        if void_index is None:
            self.segments.insert(segment_index, segment)
            return
        new_void_segment = None
        segment_to_insert, segment_to_replace = None, Segment(size=segment.size)
        if void_segment.size > segment.size:
            _, new_void_segment = void_segment.cut(segment.size)
            segment_to_insert = segment
        elif void_segment.size == segment.size:
            segment_to_insert = segment
        else:
            raise NotImplementedError()
        self.segments.insert(segment_index-1, segment_to_replace)
        if new_void_segment:
            self.segments.insert(void_index, new_void_segment)
        if segment_to_insert:
            self.segments.insert(void_index, segment_to_insert)

    def organize_segments(self):
        self.print()
        while True:
            try:
                self._organisation_step()
                # self.print()
                # input('uykdcbsdbc')
            except StopIteration:
                print("Finished")
                return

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
