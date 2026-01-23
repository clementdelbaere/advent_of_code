from functools import cached_property
from pathlib import Path
import dataclasses as dc

import networkx as nx
import numpy as np
from matplotlib import pyplot as plt


@dc.dataclass
class Rule:
    first: int
    second: int

    @classmethod
    def from_str(cls, s: str):
        return cls(*map(int, s.strip().split("|")))


@dc.dataclass
class Book:
    pages: list[int]

    @classmethod
    def from_str(cls, s: str):
        return cls(list(map(int, s.strip().split(","))))

    def concerned_rules(self, rules: list[Rule], page: int = None) -> list[Rule]:
        if page is None:
            return [rule for rule in rules if rule.first in self.pages and rule.second in self.pages]
        return [
            rule for rule in rules
            if (rule.first in self.pages and rule.second == page)
            or (rule.second in self.pages and rule.first == page)
        ]

    def _is_valid(self, rule: Rule) -> bool:
        return self.pages.index(rule.first) < self.pages.index(rule.second)

    def is_valid(self, rules: list[Rule]) -> bool:
        for rule in self.concerned_rules(rules):
            if not self._is_valid(rule):
                return False
        return True

    def get_middle_page(self) -> int:
        return self.pages[int(len(self.pages) / 2)]


@dc.dataclass
class PagesStructure:
    book: Book
    rules: list[Rule]

    def __post_init__(self):
        self.populate_graph()

    @cached_property
    def graph(self) -> nx.DiGraph:
        return nx.DiGraph()

    def populate_graph(self):
        for page in self.book.pages:
            self.graph.add_node(page)
        for rule in self.book.concerned_rules(self.rules):
            self.graph.add_edge(rule.first, rule.second)

    def get_ordered_book(self) -> Book:
        return Book(list(nx.topological_sort(self.graph)))

    def display(self):
        nx.draw(self.graph, with_labels=True, font_weight='bold')
        plt.show()


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    rules: list[Rule] = []
    books: list[Book] = []

    with file.open() as f:
        while (line:=f.readline()).strip() != '':
            rules.append(Rule.from_str(line))
        while (line:=f.readline()).strip() != '':
            books.append(Book.from_str(line))

    print(f"{len(rules)=}")
    print(f"{len(books)=}")

    invalid_books = [book for book in books if not book.is_valid(rules)]

    print(f"{len(invalid_books)=}")

    value = 0
    for book in invalid_books:
        structure = PagesStructure(book=book, rules=rules)
        # structure.display()
        valid_book = structure.get_ordered_book()
        value += valid_book.get_middle_page()

    print(f"{value=}")
