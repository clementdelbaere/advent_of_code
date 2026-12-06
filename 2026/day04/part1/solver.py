from functools import reduce
import itertools
from pathlib import Path
import numpy as np
from collections import deque


def load(file: Path) -> list[str]:
    with file.open() as f:
        return [l.strip() for l in f.readlines()]


def check_pattern(barcode: str, pattern: str,) -> bool:
    for i, s in enumerate(barcode):
        if s != '?' and s != pattern[i % len(pattern)]:
            return False
    return True


def get_available_colors(barcode: str) -> list[str]:
    colors = set([s for s in barcode if s != '?'])
    if len(colors) > 0:
        return list(colors)
    return ['r']


def find_possible_pattern(barcode: str) -> str:
    colors = get_available_colors(barcode)
    patterns = deque(colors)
    while True:
        pattern = patterns.popleft()
        if check_pattern(barcode, pattern):
            return pattern
        for c in colors:
            if check_pattern(barcode[:len(pattern)+1], (new_pattern := pattern + c)):
                patterns.append(new_pattern)


def main():
    for barcode, pattern in [
        ('rgbrgbrgbr', 'rgb'),
        ('?rv', 'vr'),
        ('o??v???y', 'ovyvo'),
        ('??bg?v??', 'bvbgbvbg'),
        ('??b?????', 'b'),
        ('???', 'r'),
    ]:
        assert check_pattern(barcode, pattern)

    # file, answer = Path(__file__).parent / "input_demo.txt", 16
    file, answer = Path(__file__).parent / "input_real.txt", 0

    barcodes = load(file)
    count = 0
    for barcode in barcodes:
        pattern = find_possible_pattern(barcode)
        print(f"Found pattern {pattern} for {barcode}")
        count += len(pattern)
    print(f"Result: {count} (target = {answer})")


if __name__ == "__main__":
    main()
