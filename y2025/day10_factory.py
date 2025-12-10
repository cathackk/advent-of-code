"""
Advent of Code 2025
Day 10: Factory
https://adventofcode.com/2025/day/10
"""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, Self

from common.file import relative_path
from common.graph import shortest_path
from common.logging import ilog
from common.text import parse_line, strip_fixes


def part_1(machines: Iterable['Machine']) -> int:
    """
    Just across the hall, you find a large factory. Fortunately, the Elves here have plenty of time
    to decorate. Unfortunately, it's because the factory machines are all offline, and none of the
    Elves can figure out the initialization procedure.

    The Elves do have the manual for the machines, but the section detailing the initialization
    procedure was eaten by a Shiba Inu. All that remains of the manual are some indicator light
    diagrams, button wiring schematics, and joltage requirements for each machine.

    For example:

        >>> example = Machine.many_from_text('''
        ...     [.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}
        ...     [...#.] (0,2,3,4) (2,3) (0,4) (0,1,2) (1,2,3,4) {7,5,12,7,2}
        ...     [.###.#] (0,1,2,3,4) (0,3,4) (0,1,2,4,5) (1,2) {10,11,11,5,10,5}
        ... ''')

    The manual describes one machine per line.

        >>> len(example)
        3

    Each line contains a single indicator light diagram in `[`square brackets`]`, one or more button
    wiring schematics in `(`parentheses`)`, and joltage requirements in `{`curly braces`}`.

    To start a machine, its **indicator lights** must match those shown in the diagram, where `.`
    means **off** and `#` means **on**. The machine has the number of indicator lights shown, but
    its indicator lights are all **initially off**.

    So, an indicator light diagram like `[.##.]` means that the machine has four indicator lights
    which are initially off and that the goal is to simultaneously configure the first light to be
    off, the second light to be on, the third to be on, and the fourth to be off.

        >>> m0 = example[0]
        >>> m0.target_lights
        [False, True, True, False]

    You can **toggle** the state of indicator lights by pushing any of the listed **buttons**. Each
    button lists which indicator lights it toggles, where `0` means the first light, `1` means the
    second light, and so on.

        >>> m0.buttons
        [(3,), (1, 3), (2,), (2, 3), (0, 2), (0, 1)]

    When you push a button, each listed indicator light either turns on (if it was off) or turns off
    (if it was on). You have to push each button an integer number of times; there's no such thing
    as "0.5 presses" (nor can you push a button a negative number of times).

    So, a button wiring schematic like `(0,3,4)` means that each time you push that button,
    the first, fourth, and fifth indicator lights would all toggle between on and off. If the
    indicator lights were `[#.....]`, pushing the button would change them to be `[...##.]` instead.

    Because none of the machines are running, the joltage requirements are irrelevant and can be
    safely ignored.

        >>> m0.target_joltage
        (3, 5, 4, 7)

    You can push each button as many times as you like. However, to save on time, you will need to
    determine the **fewest total** presses required to correctly configure all indicator lights for
    all machines in your list.

    There are a few ways to correctly configure the first machine:

        >>> m0.press_buttons(m0.buttons[:3])
        [False, True, True, False]
        >>> _ == m0.target_lights
        True
        >>> m0.does_turn_on([(1, 3), (2, 3), (0, 1), (0, 1)])
        True
        >>> m0.does_turn_on(b for b in m0.buttons if b != (1, 3))
        True

    However, the fewest button presses required is **`2`**. One way to do this is by pressing the
    last two buttons once each:

        >>> fewest_presses_lights(m0)
        [(1, 3), (2, 3)]
        >>> m0.does_turn_on(_)
        True

    The second machine can be configured with as few as **`3`** button presses:

        >>> example[1]  # doctest: +NORMALIZE_WHITESPACE
        Machine(buttons=[(0, 2, 3, 4), (2, 3), (0, 4), (0, 1, 2), (1, 2, 3, 4)],
                target_lights=[False, False, False, True, False],
                target_joltage=(7, 5, 12, 7, 2))

    One way to achieve this is by pressing the last three buttons once each:

        >>> fewest_presses_lights(example[1])
        [(0, 4), (0, 1, 2), (1, 2, 3, 4)]
        >>> len(_)
        3

    The third machine has a total of six indicator lights that need to be configured correctly:

        >>> example[2]  # doctest: +NORMALIZE_WHITESPACE
        Machine(buttons=[(0, 1, 2, 3, 4), (0, 3, 4), (0, 1, 2, 4, 5), (1, 2)],
                target_lights=[False, True, True, True, False, True],
                target_joltage=(10, 11, 11, 5, 10, 5))

    The fewest presses required to correctly configure it is **`2`**; one way to do this is:

        >>> fewest_presses_lights(example[2])
        [(0, 3, 4), (0, 1, 2, 4, 5)]
        >>> len(_)
        2

    So, the fewest button presses required to correctly configure the indicator lights on all of the
    machines is:

        >>> 2 + 3 + 2
        7

    Analyze each machine's indicator light diagram and button wiring schematics.
    **What is the fewest button presses required to correctly configure the indicator lights on all
    of the machines?**

        >>> part_1(example)
        part 1: you need to press 7 buttons
        7
    """

    result = sum(len(fewest_presses_lights(machine)) for machine in machines)

    print(f"part 1: you need to press {result} buttons")
    return result


def part_2(machines: Iterable['Machine']) -> int:
    """
    All of the machines are starting to come online! Now, it's time to worry about the joltage
    requirements.

    Each machine needs to be configured to **exactly the specified joltage levels** to function
    properly. Below the buttons on each machine is a big lever that you can use to switch the
    buttons from configuring the indicator lights to increasing the joltage levels. (Ignore the
    indicator light diagrams.)

    The machines each have a set of **numeric counters** tracking its joltage levels, one counter
    per joltage requirement. The counters are all **initially set to zero**.

    So, joltage requirements like `{3,5,4,7}` mean that the machine has four counters which are
    initially `0` and that the goal is to simultaneously configure the first counter to be `3`,
    the second counter to be `5`, the third to be `4`, and the fourth to be `7`.

    The button wiring schematics are still relevant: in this new joltage configuration mode, each
    button now indicates which counters it affects, where `0` means the first counter, `1` means the
    second counter, and so on. When you push a button, each listed counter is **increased by `1`**.

    So, a button wiring schematic like `(1,3)` means that each time you push that button, the second
    and fourth counters would each increase by `1`. If the current joltage levels were `{0,1,2,3}`,
    pushing the button would change them to be `{0,2,2,4}`.

    You can push each button as many times as you like. However, your finger is getting sore from
    all the button pushing, and so you will need to determine the **fewest total presses** required
    to correctly configure each machine's joltage level counters to match the specified joltage
    requirements.

    Consider again the example from before:

        >>> example = Machine.many_from_file('data/10-example.txt')

    Configuring the first machine's counters requires a minimum of **`10`** button presses:

        >>> fewest_presses_joltage(example[0])
        Counter({(2, 3): 4, (0, 1): 3, (1, 3): 2, (3,): 1})
        >>> _.total()
        10


    Configuring the second machine's counters requires a minimum of **`12`** button presses:

        >>> fewest_presses_joltage(example[1])  # doctest: +NORMALIZE_WHITESPACE
        Counter({(2, 3): 5, (0, 1, 2): 5, (0, 2, 3, 4): 2})
        >>> _.total()
        12

    Configuring the third machine's counters requires a minimum of **`11`** button presses:

        >>> fewest_presses_joltage(example[2])
        Counter({(0, 1, 2, 3, 4): 5, (0, 1, 2, 4, 5): 5, (1, 2): 1})
        >>> _.total()
        11

    So, the fewest button presses required to correctly configure the joltage level counters on all
    of the machines is:

        >>> 10 + 12 + 11
        33

    Analyze each machine's joltage requirements and button wiring schematics.
    **What is the fewest button presses required to correctly configure the joltage level counters
    on all of the machines?**

        >>> part_2(example)
        part 2: you need to press 33 buttons
        33
    """

    result = sum(
        fewest_presses_joltage(machine).total()
        for machine in ilog(machines)
    )

    print(f"part 2: you need to press {result} buttons")
    return result


Button = tuple[int, ...]
Joltage = tuple[int, ...]


@dataclass(frozen=True)
class Machine:
    buttons: list[Button]
    target_lights: list[bool]
    target_joltage: Joltage

    def press_buttons(self, presses: Iterable[Button]) -> list[bool]:
        lights = [False] * len(self.target_lights)
        for button in presses:
            for index in button:
                lights[index] = not lights[index]
        return lights

    def does_turn_on(self, presses: Iterable[Button]) -> bool:
        return self.press_buttons(presses) == self.target_lights

    @classmethod
    def many_from_file(cls, fn: str) -> list[Self]:
        return list(cls.many_from_lines(open(relative_path(__file__, fn))))

    @classmethod
    def many_from_text(cls, text: str) -> list[Self]:
        return list(cls.many_from_lines(text.strip().splitlines()))

    @classmethod
    def many_from_lines(cls, lines: Iterable[str]) -> Iterable[Self]:
        return (cls.from_line(line.strip()) for line in lines)

    @classmethod
    def from_line(cls, line: str) -> Self:
        # `[.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}`
        splits = line.split()
        assert len(splits) >= 3

        return cls(
            buttons=[
                tuple(int(v) for v in strip_fixes(button_str, '(', ')').split(','))
                for button_str in splits[1:-1]
            ],
            target_lights=[char == '#' for char in strip_fixes(splits[0], '[', ']')],
            target_joltage=tuple(int(v) for v in strip_fixes(splits[-1], '{', '}').split(',')),
        )


def fewest_presses_lights(machine: Machine) -> list[Button]:
    return next(
        list(pressed)
        for count in range(1, len(machine.buttons) + 1)
        for pressed in combinations(machine.buttons, count)
        if machine.does_turn_on(pressed)
    )


def fewest_presses_joltage(machine: Machine) -> Counter[Button]:
    def presses(joltage: Joltage) -> Iterable[tuple[Joltage, Button, int]]:
        for button in machine.buttons:
            next_joltage = list(joltage)
            for index in button:
                next_joltage[index] += 1
            if all(val <= limit for val, limit in zip(next_joltage, machine.target_joltage)):
                yield (tuple(next_joltage), button, 1)

    _, buttons = shortest_path(
        start=(0,) * len(machine.target_joltage),
        target=machine.target_joltage,
        edges=presses,
    )
    return Counter(buttons)


def main(input_fn: str = 'data/10-input.txt') -> tuple[int, int]:
    machines = Machine.many_from_file(input_fn)
    result_1 = part_1(machines)
    result_2 = part_2(machines)
    return result_1, result_2


if __name__ == '__main__':
    main()
