from functools import reduce
import itertools
from pathlib import Path
import numpy as np
from collections import deque


def load(file: Path) -> list[str]:
    with file.open() as f:
        return [l.strip() for l in f.readlines()]

UNKNOWN = '?'

def find_pattern(barcode: str, size: int) -> str | None:
    pattern = [UNKNOWN] * size
    for i, s in enumerate(barcode):
        if s != UNKNOWN and s != pattern[local_i := (i % len(pattern))]:
            if pattern[local_i] == UNKNOWN:
                pattern[local_i] = s
            else:
                return None
    return ''.join(pattern)


def find_possible_pattern(barcode: str) -> str:
    for i in range(1, len(barcode)+1):
        if (pattern := find_pattern(barcode, size=i)) is not None:
            return pattern
    raise NotImplementedError('should not happen')


def main():
    # file, answer = Path(__file__).parent / "input_demo.txt", 16
    file, answer = Path(__file__).parent / "input_real.txt", 0

    barcode = ''.join(load(file))
    pattern = find_possible_pattern(barcode)
    print(f"Found pattern {pattern} for {barcode}")
    print(f"Result: {len(pattern)} (target = {answer})")

if __name__ == "__main__":
    main()
