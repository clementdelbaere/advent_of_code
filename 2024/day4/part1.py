from functools import cached_property
from pathlib import Path
import dataclasses as dc
import numpy as np


WORD = ['X', 'M', 'A', 'S']


@dc.dataclass
class Table:
    letters: np.ndarray
    used_letters: np.ndarray = None

    def __post_init__(self):
        if self.used_letters is None:
            self.used_letters = np.zeros(self.letters.shape, dtype=bool)

    @cached_property
    def size(self) -> tuple[int, int]:
        return self.letters.shape

    @classmethod
    def from_file(cls, path: Path) -> 'Table':
        with path.open() as f:
            return cls(np.array([[c for c in line.strip()] for line in f.readlines()]))

    def get_rotated_table(self) -> 'Table':
        return Table(letters=np.rot90(self.letters),used_letters=np.rot90(self.used_letters))

    def print_used_letters(self):
        print('_______________________')
        for i in range(self.letters.shape[0]):
            print(''.join([self.letters[i, j] if self.used_letters[i, j] else '.' for j in range(self.letters.shape[1])]))

    def count_word(self) -> int:
        count = 0
        for di, dj in [(0, 1), (1, 1)]:
            for i, j in zip(*np.where(self.letters==WORD[0])):
                # input('Treat next W')
                letters_to_found = WORD.copy()
                indexes = []
                while len(letters_to_found) > 0 and i < self.size[0] and j < self.size[1]:
                    if self.letters[i, j] == letters_to_found[0]:
                        # print(f'Found {letters_to_found[0]} at position ({i}, {j})')
                        indexes.append((int(i), int(j)))
                        letters_to_found.pop(0)
                        if len(letters_to_found) == 0:
                            for k, l in indexes:
                                self.used_letters[k, l] = True
                            count += 1
                            print(f"Found Word at {indexes}")

                    else:
                        break
                    i += di
                    j += dj
                # self.print_used_letters()
        print(f"Found {count} words")
        return count


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    counter = 0
    table = Table.from_file(file)
    for _ in range(4):
        table = table.get_rotated_table()
        counter += table.count_word()
        table.print_used_letters()


    print(f"{counter=}")