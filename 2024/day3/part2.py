from pathlib import Path

if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo_part2"
    file = Path(__file__).parent / "input_real"

    with file.open() as f:
        word = f.read()

    do_index, dont_index = [0], []

    while True:
        try:
            do_index.append(word.index('do()', do_index[-1]+1))
        except ValueError:
            break
    while True:
        try:
            dont_index.append(word.index("don't()", ([0]+dont_index)[-1]+1))
        except ValueError:
            break

    print(do_index)
    print(dont_index)

    counter = 0

    current_index = 0
    while current_index < len(word):
        print(f"Treating: {word}")
        try:
            try:
                current_index = word.index('mul(', current_index) + 4
            except ValueError:
                break
            comma_index = word.index(',', current_index)
            if comma_index - current_index > 3:
                raise ValueError()
            first_number = int(word[current_index:comma_index])
            current_index = comma_index + 1
            bracket_index = word.index(')', current_index)
            if bracket_index - current_index > 3:
                raise ValueError()
            second_number = int(word[current_index:bracket_index])
            current_index = bracket_index + 1

            last_do_index = [i for i in do_index if i < comma_index][-1]
            last_dont_index = ([-1] + [i for i in dont_index if i < comma_index])[-1]
            print(f"{last_do_index=}")
            print(f"{last_dont_index=}")
            if last_do_index > last_dont_index:
                counter += first_number * second_number
                print(f"Multiplying {first_number} by {second_number}")
        except ValueError:
            pass

    print(counter)
