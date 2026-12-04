from functools import reduce
from pathlib import Path


def load(file: Path) -> list[int]:
    with file.open() as f:
        return [int(line.strip()) for line in f]


def count_frequencies(numbers: list[int]) -> dict[int, int]:
    unique_numbers = set(numbers)
    frequencies = {}
    for n in unique_numbers:
        frequencies[n] = numbers.count(n)
    return frequencies


def ordered_frequencies(frequencies: dict[int, int]) -> list[tuple[int, int]]:
    return dict(sorted(frequencies.items(), key=lambda item: item[1], reverse=False))


def multiply_frequencies(frequencies: dict[int, int]) -> int:
    return reduce(lambda x, y: x * y, list(frequencies.keys())[:3])


def main():
    # file, result = Path(__file__).parent / "input_demo.txt", 193050
    file, result = Path(__file__).parent / "input_real.txt", 0

    numbers = load(file)
    frequencies = count_frequencies(numbers)
    ordered = ordered_frequencies(frequencies)
    print(ordered)
    multiplied = multiply_frequencies(ordered)
    print(multiplied)
    print(result)
    


if __name__ == "__main__":
    main()
