from pathlib import Path
import dataclasses as dc



if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    first_list, second_list = [], []

    with file.open() as f:
        for line in f.readlines():
            nbrs = [int(numbers) for numbers in line.strip().split("   ")]
            first_list.append(nbrs[0])
            second_list.append(nbrs[1])



    print(sum([number*second_list.count(number) for number in first_list]))