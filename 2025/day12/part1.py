import itertools
import math
from collections import defaultdict
from enum import Enum
from functools import cached_property
from pathlib import Path
import dataclasses as dc

import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from skimage.measure import find_contours


@dc.dataclass(frozen=True)
class Position:
    i: int
    j: int


@dc.dataclass(frozen=True)
class Piece:
    id: int
    occupation: np.ndarray
    rotation: int = 0

    @cached_property
    def size(self) -> tuple[int, int]:
        return self.occupation.shape

    @cached_property
    def nbr_occupied_square(self) -> int:
        return self.occupation.sum()

    @classmethod
    def from_lines(cls, lines: list[str]) -> 'Piece':
        return Piece(
            id=int(lines[0].split(':')[0]),
            occupation=np.array([[c == "#" for c in line] for line in lines[1:]]).transpose()
        )

    @cached_property
    def available_rotations(self) -> tuple[int, ...]:
        known_states = {str(self.occupation)}
        rotation = [0]
        for i in [1, 2, 3]:
            new_occupation = np.rot90(self.occupation, k=i)
            if str(new_occupation) not in known_states:
                known_states.add(str(new_occupation))
                rotation.append(i)
        return tuple(rotation)

    @cached_property
    def rotated_pieces(self) -> dict[int, "Piece"]:
        return {
            rotation: Piece(
                id=self.id,
                occupation=np.rot90(self.occupation.copy(), k=rotation),
                rotation=rotation
            ) for rotation in self.available_rotations
        }

    @cached_property
    def local_occupied_indexes(self) -> list[tuple[int, int]]:
        return [index for index in itertools.product(range(self.size[0]), range(self.size[1])) if self.occupation[index]]

    def get_global_occupied_indexes(self, position: Position) -> list[tuple[int, int]]:
        return [(i+position.i, j+position.j) for i, j in self.local_occupied_indexes]

    @cached_property
    def local_contours(self) -> tuple[list[float], list[float]]:
        all_lines: list[tuple[tuple[float, float], tuple[float, float]]] = []
        for i, j in itertools.product(range(self.size[0]), range(self.size[1])):
            if self.occupation[i, j]:
                positions = []
                for di, dj in [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5), (-0.5, -0.5)]:
                    positions.append((i+di, j+dj))
                for start, end in zip(positions, positions[1:]):
                    if (end, start) in all_lines:
                        all_lines.remove((end, start))
                    else:
                        all_lines.append((start, end))
        line = all_lines.pop(0)
        all_points = [line[0], line[1]]
        while all_points[0] != all_points[-1]:
            all_points.append(next(filter(lambda l: l[0]==all_points[-1], all_lines))[1])
        return [p[0] for p in all_points], [p[1] for p in all_points]

    def get_global_contours(self, position: Position) -> tuple[list[float], list[float]]:
        return [i+position.i for i in self.local_contours[0]], [j+position.j for j in self.local_contours[1]]

    def __repr__(self):
        return (f"Piece id={self.id}, available rotation: {self.available_rotations}\n"
                + "\n".join([''.join(['#' if o else '.' for o in l]) for l in self.occupation.tolist()]))


@dc.dataclass(frozen=True)
class Floor:
    size: tuple[int, int]
    pieces_needed: dict[int, int]

    @classmethod
    def from_line(cls, line: str) -> 'Floor':
        [size_str, pieces_str] = line.split(': ')
        return Floor(
            size=(int(size_str.split('x')[0]), int(size_str.split('x')[1])),
            pieces_needed={i: int(count) for i, count in enumerate(pieces_str.split(' '))}
        )


@dc.dataclass(frozen=True)
class Canva:
    floor: Floor
    placed_pieces_count: dict[int, int] = dc.field(default_factory=lambda: defaultdict(lambda: 0))
    placed_pieces: list[tuple[Position, Piece]] = dc.field(default_factory=list)

    @cached_property
    def current_occupation(self) -> np.ndarray:
        return np.zeros(self.floor.size, dtype=np.bool)

    def can_add_piece(self, position: Position, piece: Piece) -> bool:
        for i, j in piece.get_global_occupied_indexes(position):
            if not (0 <= i < self.floor.size[0] and 0 <= j < self.floor.size[1]):
                return False
            if self.current_occupation[i, j]:
                return False
        return True

    def add_piece(self, position: Position, piece: Piece) -> None:
        for i, j in piece.get_global_occupied_indexes(position):
            self.current_occupation[i, j] = True
        self.placed_pieces.append((position, piece))
        self.placed_pieces_count[piece.id] += 1

    def remove_piece(self, position: Position, piece: Piece) -> None:
        for i, j in piece.get_global_occupied_indexes(position):
            self.current_occupation[i, j] = False
        self.placed_pieces.remove((position, piece))
        self.placed_pieces_count[piece.id] -= 1

    def get_pieces_to_place(self) -> list[int]:
        return [i for i, count_needed in self.floor.pieces_needed.items() if self.placed_pieces_count[i] < count_needed]

    def display(self):
        fig, ax = plt.subplots()
        form_category_display = np.ones(self.floor.size, dtype=np.int_) * 6
        for position, piece in self.placed_pieces:
            for i, j in piece.get_global_occupied_indexes(position):
                form_category_display[i, j] = piece.id
            ax.plot(*piece.get_global_contours(position), color="black", linewidth=1)
        cmap = ListedColormap(["purple", "blue", "green", "red", "yellow", 'orange', 'white'])
        ax.imshow(form_category_display.transpose(), cmap=cmap)
        plt.show()


@dc.dataclass
class BinPacking:
    file: Path
    pieces: dict[int, Piece] = None
    floors: list[Floor] = None
    possible_floors_counter: int = 0

    def __post_init__(self):
        with self.file.open() as file:
            blocks = file.read().split('\n\n')
        self.pieces = {p.id: p for p in [Piece.from_lines(lines=block.split('\n')) for block in blocks[:-1]]}
        self.floors = [Floor.from_line(line=line) for line in blocks[-1].split('\n')]

    def print(self):
        for piece in self.pieces.values():
            print(piece)
        print(self.floors)

    def solve(self) -> int:
        self.possible_floors_counter = 0
        for floor in self.floors:
            if sum(floor.pieces_needed.values()) * 9 <= math.prod(floor.size):
                # possible sans rien imbriquer
                self.possible_floors_counter += 1
            elif sum(quantity*self.pieces[i].nbr_occupied_square for i, quantity in floor.pieces_needed.items()) > math.prod(floor.size):
                # Impossible meme en perfect
                pass
            else:
                print('aaaaaa')
        return self.possible_floors_counter

    def fake_solution(self):
        canva0 = Canva(self.floors[0])
        print(f"{canva0=}")
        for piece_i, piece_rot, position in [
            (4, 1, Position(0, 0)),
            (4, 3, Position(1, 1)),
        ]:
            print(f"Adding piece: {piece_i}, rotation: {piece_rot}, position: {position}")
            assert canva0.can_add_piece(position, self.pieces[piece_i].rotated_pieces[piece_rot])
            canva0.add_piece(position, self.pieces[piece_i].rotated_pieces[piece_rot])
            print(canva0.current_occupation)
            canva0.display()
        canva1 = Canva(self.floors[1])
        for piece_i, piece_rot, position in [
            (0, 0, Position(4, 0)),
            (4, 2, Position(1, 1)),
            (5, 1, Position(8, 2)),
            (4, 0, Position(0, 2)),
            (5, 1, Position(9, 0)),
            (2, 0, Position(6, 0)),
        ]:
            print(f"Adding piece: {piece_i}, rotation: {piece_rot}, position: {position}")
            assert canva1.can_add_piece(position, self.pieces[piece_i].rotated_pieces[piece_rot])
            canva1.add_piece(position, self.pieces[piece_i].rotated_pieces[piece_rot])
            print(canva1.current_occupation)
            canva1.display()


if __name__ == '__main__':

    file_demo = Path(__file__).parent / "input_demo"
    file_real = Path(__file__).parent / "input_real"

    # bin_packing = BinPacking(file_demo)
    bin_packing = BinPacking(file_real)

    # bin_packing.print()

    # bin_packing.fake_solution()

    print(f"{bin_packing.solve()=}")
