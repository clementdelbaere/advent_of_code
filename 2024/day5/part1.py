from functools import cached_property
from pathlib import Path
import dataclasses as dc
import numpy as np


@dc.dataclass
class Rule:
    first: int
    second: int

    @classmethod
    def from_str(cls, s: str):
        return cls(*map(int, s.strip().split("|")))


@dc.dataclass
class Book:
    indexes: list[int]

    @classmethod
    def from_str(cls, s: str):
        return cls(list(map(int, s.strip().split(","))))

    def _is_valid(self, rule: Rule) -> bool:
        try:
            return self.indexes.index(rule.first) < self.indexes.index(rule.second)
        except ValueError:
            return True

    def is_valid(self, rules: list[Rule]) -> bool:
        for rule in rules:
            if not self._is_valid(rule):
                return False
        return True

    def get_middle_page(self) -> int:
        return self.indexes[int(len(self.indexes)/2)]


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    rules = []
    books = []

    with file.open() as f:
        while (line:=f.readline()).strip() != '':
            rules.append(Rule.from_str(line))
        while (line:=f.readline()).strip() != '':
            books.append(Book.from_str(line))

    print(f"{rules=}")
    print(f"{books=}")

    value = 0
    for book in books:
        if book.is_valid(rules):
            value += book.get_middle_page()

    print(f"{value=}")
