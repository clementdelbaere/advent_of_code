from pathlib import Path


if __name__ == '__main__':

    # file = Path(__file__).parent / "input_demo"
    file = Path(__file__).parent / "input_real"

    with file.open() as f:
        word = f.read()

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
            counter += first_number * second_number
            print(f"Multiplying {first_number} by {second_number}")
        except ValueError:
            pass

    print(counter)