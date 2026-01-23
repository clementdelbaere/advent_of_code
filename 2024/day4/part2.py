from functools import cached_property
from pathlib import Path
import dataclasses as dc
import numpy as np


WORD = ['X', 'M', 'A', 'S']


CORNERS = {
    (-1, -1): 'M',
    (-1, 1): 'S',
    (1, -1): 'M',
    (1, 1): 'S',
}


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

    def print_letters(self, used: bool):
        print('_______________________')
        for i in range(self.letters.shape[0]):
            print(''.join([self.letters[i, j] if self.used_letters[i, j] or not used else '.' for j in range(self.letters.shape[1])]))

    def count_crosses(self) -> int:
        count = 0
        for i, j in zip(*np.where(self.letters=='A')):
            print(f"Found A at {i, j}")
            global_indexes = {
                (i+ind[0], j+ind[1]): letter
                for ind, letter in CORNERS.items()
            }
            if all([0<=ind[0]<self.size[0] for ind in global_indexes]) and all([0<=ind[1]<self.size[1] for ind in global_indexes]):
                print("All corners reachable")
                if all(self.letters[ind]==letter for ind, letter in global_indexes.items()):
                    print("All corners valid")
                    count += 1
                    for ind in global_indexes:
                        print(ind)
                        self.used_letters[ind] = True
                    self.used_letters[i, j] = True
        print(f"Found {count} crosses")
        return count


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    counter = 0
    table = Table.from_file(file)
    table.print_letters(used=False)
    for _ in range(4):
        table = table.get_rotated_table()
        counter += table.count_crosses()
        table.print_letters(used=True)

    print(f"{counter=}")
