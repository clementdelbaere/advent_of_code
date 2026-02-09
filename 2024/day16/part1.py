import copy
import enum
import itertools
import math
import re
from functools import cached_property
from pathlib import Path
import dataclasses as dc
from typing import Callable, Iterable, Literal, ClassVar
import numpy as np


START = 'S'
END = 'E'
VOID = "."
WALL = "#"

Position = tuple[int, int]
Orientation = Literal['^', 'v', '<', '>']

NORTH: Orientation = '^'
SOUTH: Orientation = 'v'
WEST: Orientation = '<'
EST: Orientation = '>'


DIRECTIONS = {
    NORTH: (-1, 0),
    SOUTH: (1, 0),
    WEST: (0, -1),
    EST: (0, 1),
}


def add(p1: Position, p2: Position) -> Position:
    return p1[0] + p2[0], p1[1] + p2[1]

def subtract(p1: Position, p2: Position) -> Position:
    return p1[0] - p2[0], p1[1] - p2[1]


Action = Literal['Forward', 'Clockwise', 'CounterClockwise']


FORWARD: Action = 'Forward'
CLOCKWISE: Action = 'Clockwise'
COUNTERCLOCKWISE: Action = 'CounterClockwise'




ROTATIONS: dict[Action, list[Orientation]] = {
    CLOCKWISE: [NORTH, EST, SOUTH, WEST],
    COUNTERCLOCKWISE: [NORTH, WEST, SOUTH, EST],
}


def rotate(orientation: Orientation, way: Literal['Clockwise', 'CounterClockwise']) -> Orientation:
    return ROTATIONS[way][(ROTATIONS[way].index(orientation)+1)%4]


COST_PER_ACTION = {
    FORWARD: 1,
    CLOCKWISE: 1000,
    COUNTERCLOCKWISE: 1000,
}


@dc.dataclass(frozen=True)
class Pose:
    position: Position
    orientation: Orientation

    def apply_action(self, action: Action) -> 'Pose':
        if action == FORWARD:
            return Pose(position=add(self.position, DIRECTIONS[self.orientation]), orientation=self.orientation)
        return Pose(position=self.position, orientation=rotate(self.orientation, action))

    def __eq__(self, other: 'Pose') -> bool:
        return self.position == other.position and self.orientation == other.orientation

    def __hash__(self):
        return hash((self.position, self.orientation))


@dc.dataclass(frozen=True)
class Trajectory:
    poses: tuple[Pose, ...]
    inputs: tuple[Action, ...] = tuple()

    def __post_init__(self):
        assert len(self.inputs) + 1 == len(self.poses)

    @cached_property
    def last_pose(self) -> Pose:
        return self.poses[-1]

    @cached_property
    def last_position(self) -> Position:
        return self.last_pose.position

    @cached_property
    def cost(self) -> int:
        return sum(map(COST_PER_ACTION.get, self.inputs))

    def __eq__(self, other: 'Trajectory') -> bool:
        return self.inputs == other.inputs

    def apply_action(self, action: Action) -> 'Trajectory':
        return Trajectory(inputs=self.inputs + (action,), poses=self.poses + (self.poses[-1].apply_action(action),))

    def get_children_trajectories(self) -> list['Trajectory']:
        return [self.apply_action(action=action) for action in [FORWARD, CLOCKWISE, COUNTERCLOCKWISE]]


@dc.dataclass
class Maze:
    map: np.ndarray

    @classmethod
    def from_file(cls, file: Path) -> 'Maze':
        with file.open() as f:
            return cls(np.array([list(l.strip()) for l in f.readlines()]))

    @cached_property
    def start_position(self) -> Position:
        return tuple(map(int, np.array(np.where(self.map == START)).flatten()))

    @cached_property
    def start_pose(self) -> Pose:
        return Pose(position=self.start_position, orientation=EST)

    @cached_property
    def end_position(self) -> Position:
        return tuple(map(int, np.array(np.where(self.map == END)).flatten()))

    known_inputs_costs: dict[Pose, int] = dc.field(default_factory=dict)

    def solve(self) -> Trajectory | None:
        trajectories = [Trajectory(poses=(self.start_pose,))]
        winning_trajectories = []
        while trajectories:
            print(f"\rWining: {len(winning_trajectories)}, Testing: {len(trajectories)}", flush=True, end='')
            trajectory = min(trajectories, key=lambda t: t.cost)
            trajectories.remove(trajectory)
            if trajectory.last_position == self.end_position:
                winning_trajectories.append(trajectory)
            for children in trajectory.get_children_trajectories():
                if self.map[*children.last_position] != WALL:
                    if children.last_pose not in self.known_inputs_costs or self.known_inputs_costs[children.last_pose] > children.cost:
                        trajectories.append(children)
                        self.known_inputs_costs[children.last_pose] = children.cost
        print()
        to_return = min(winning_trajectories, key=lambda t: t.cost)
        self.print(to_return)
        return to_return

    def print(self, trajectory: Trajectory = None) -> None:
        map = copy.deepcopy(self.map)
        if trajectory:
            for pose in trajectory.poses:
                if pose.position not in [self.start_position, self.end_position]:
                    map[*pose.position] = pose.orientation
        for i in range(map.shape[0]):
            print(''.join([map[i, j] for j in range(map.shape[1])]))


if __name__ == '__main__':
    # file, solution = Path(__file__).parent / "input_demo_1", 7036
    # file, solution = Path(__file__).parent / "input_demo_2", 11048
    # file, solution = Path(__file__).parent / "input_demo_3", 21148
    # file, solution = Path(__file__).parent / "input_demo_4", 4013
    file, solution = Path(__file__).parent / "input_real", 0

    maze = Maze.from_file(file)
    maze.print()
    cost = maze.solve().cost
    print(f"{cost=}")
    print(f"{cost==solution=}")


    # TEST_TRAJECTORY = Trajectory(poses=(maze.start_pose,))
    # TEST_INPUTS = [
    #     COUNTERCLOCKWISE,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     CLOCKWISE,
    #     FORWARD,
    #     FORWARD,
    #     COUNTERCLOCKWISE,
    #     FORWARD,
    #     FORWARD,
    #     CLOCKWISE,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     CLOCKWISE,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     COUNTERCLOCKWISE,
    #     FORWARD,
    #     FORWARD,
    #     COUNTERCLOCKWISE,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    #     FORWARD,
    # ]
    # for i in TEST_INPUTS:
    #     TEST_TRAJECTORY = TEST_TRAJECTORY.apply_action(i)
    #
    # maze.print(TEST_TRAJECTORY)
