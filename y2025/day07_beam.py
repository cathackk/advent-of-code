"""
Advent of Code 2025
Day 7: Laboratories
https://adventofcode.com/2025/day/7
"""

from collections import Counter
from typing import Iterable, Iterator

from common.canvas import Canvas
from common.file import relative_path
from common.iteration import counts_total, unique
from common.rect import Rect


def part_1(splitters: Iterable[str]) -> int:
    """
    You thank the cephalopods for the help and exit the trash compactor, finding yourself in the
    familiar halls of a North Pole research wing.

    Based on the large sign that says "teleporter hub", they seem to be researching
    **teleportation**; you can't help but try it for yourself and step onto the large yellow
    teleporter pad.

    Suddenly, you find yourself in an unfamiliar room! The room has no doors; the only way out is
    the teleporter. Unfortunately, the teleporter seems to be leaking magic smoke.

    Since this is a teleporter lab, there are lots of spare parts, manuals, and diagnostic equipment
    lying around. After connecting one of the diagnostic tools, it helpfully displays error code
    `0H-N0`, which apparently means that there's an issue with one of the tachyon manifolds.

    You quickly locate a diagram of the tachyon manifold (your puzzle input). A tachyon beam enters
    the manifold at the location marked `S`; tachyon beams always move **downward**. Tachyon beams
    pass freely through empty space (`.`). However, if a tachyon beam encounters a splitter (`^`),
    the beam is stopped; instead, a new tachyon beam continues from the immediate left and from the
    immediate right of the splitter.

    For example:

        >>> example = splitters_from_text('''
        ...     .......S.......
        ...     ...............
        ...     .......^.......
        ...     ...............
        ...     ......^.^......
        ...     ...............
        ...     .....^.^.^.....
        ...     ...............
        ...     ....^.^...^....
        ...     ...............
        ...     ...^.^...^.^...
        ...     ...............
        ...     ..^...^.....^..
        ...     ...............
        ...     .^.^.^.^.^...^.
        ...     ...............
        ... ''')
        >>> example
        ['^', '^.^', '^.^.^', '^.^...^', '^.^...^.^', '^...^.....^', '^.^.^.^.^...^']

    In this example, the incoming tachyon beam (`|`) extends downward from `S` until it reaches the
    first splitter:

        >>> draw_manifold(example, beams=1)
        ·······S·······
        ·······|·······
        ·······^·······
        ···············
        ······^·^······
        ···············
        ·····^·^·^·····
        ···············
        ····^·^···^····
        ···············
        ···^·^···^·^···
        ···············
        ··^···^·····^··
        ···············
        ·^·^·^·^·^···^·
        ···············

    At that point, the original beam stops, and two new beams are emitted from the splitter
    (drawn as `*` here):

        >>> draw_manifold(example, beams=2)
        ·······S·······
        ·······|·······
        ······|*|······
        ···············
        ······^·^······
        ···············
        ·····^·^·^·····
        ···············
        ····^·^···^····
        ···············
        ···^·^···^·^···
        ···············
        ··^···^·····^··
        ···············
        ·^·^·^·^·^···^·
        ···············

    Those beams continue downward until they reach more splitters:

        >>> draw_manifold(example, beams=3)
        ·······S·······
        ·······|·······
        ······|*|······
        ······|·|······
        ······^·^······
        ···············
        ·····^·^·^·····
        ···············
        ····^·^···^····
        ···············
        ···^·^···^·^···
        ···············
        ··^···^·····^··
        ···············
        ·^·^·^·^·^···^·
        ···············

    At this point, the two splitters create a total of only **three** tachyon beams, since they are
    both dumping tachyons into the same place between them:

        >>> draw_manifold(example, beams=4)
        ·······S·······
        ·······|·······
        ······|*|······
        ······|·|······
        ·····|*|*|·····
        ···············
        ·····^·^·^·····
        ···············
        ····^·^···^····
        ···············
        ···^·^···^·^···
        ···············
        ··^···^·····^··
        ···············
        ·^·^·^·^·^···^·
        ···············

    This process continues until all of the tachyon beams reach a splitter or exit the manifold:

        >>> draw_manifold(example)
        ·······S·······
        ·······|·······
        ······|*|······
        ······|·|······
        ·····|*|*|·····
        ·····|·|·|·····
        ····|*|*|*|····
        ····|·|·|·|····
        ···|*|*|||*|···
        ···|·|·|||·|···
        ··|*|*|||*|*|··
        ··|·|·|||·|·|··
        ·|*|||*||·||*|·
        ·|·|||·||·||·|·
        |*|*|*|*|^|||*|
        |·|·|·|·|·|||·|

    To repair the teleporter, you first need to understand the beam-splitting properties of the
    tachyon manifold. In this example, a tachyon beam is split a total of **`21`** times.

        >>> count_splits(example)
        21

    Analyze your manifold diagram. How many times will the beam be split?

        >>> part_1(example)
        part 1: the beam will be split 21 times
        21
    """

    result = count_splits(splitters)

    print(f"part 1: the beam will be split {result} times")
    return result


def part_2(splitters: Iterable[str]) -> int:
    """
    With your analysis of the manifold complete, you begin fixing the teleporter. However, as you
    open the side of the teleporter to replace the broken manifold, you are surprised to discover
    that it isn't a classical tachyon manifold - it's a **quantum tachyon manifold**.

    With a quantum tachyon manifold, only a **single tachyon particle** is sent through the
    manifold. A tachyon particle takes **both** the left and right path of each splitter
    encountered.

    Since this is impossible, the manual recommends the many-worlds interpretation of quantum
    tachyon splitting: each time a particle reaches a splitter, it's actually **time itself** which
    splits. In one timeline, the particle went left, and in the other timeline, the particle went
    right.

    To fix the manifold, what you really need to know is the **number of timelines** active after
    a single particle completes all of its possible journeys through the manifold.

    In the above example, there are many timelines.

        >>> example = splitters_from_file('data/07-example.txt')
        >>> example
        ['^', '^.^', '^.^.^', '^.^...^', '^.^...^.^', '^...^.....^', '^.^.^.^.^...^']

    For instance, there's the timeline where the particle always went left:

        ·······S·······
        ·······|·······
        ······|<·······
        ······|········
        ·····|<·^······
        ·····|·········
        ····|<·^·^·····
        ····|··········
        ···|<·^···^····
        ···|···········
        ··|<·^···^·^···
        ··|············
        ·|<···^·····^··
        ·|·············
        |<·^·^·^·^···^·
        |··············

    Or, there's the timeline where the particle alternated going left and right at each splitter:

        .......S.......
        .......|.......
        ......|<.......
        ......|........
        ......>|^......
        .......|.......
        .....^|<.^.....
        ......|........
        ....^.>|..^....
        .......|.......
        ...^.^.|.^.^...
        .......|.......
        ..^...^|....^..
        .......|.......
        .^.^.^|<.^...^.
        ......|........

    Or, there's the timeline where the particle ends up at the same point as the alternating
    timeline, but takes a totally different path to get there:

        .......S.......
        .......|.......
        ......|<.......
        ......|........
        .....|<.^......
        .....|.........
        ....|<.^.^.....
        ....|..........
        ....>|^...^....
        .....|.........
        ...^.>|..^.^...
        ......|........
        ..^..|<.....^..
        .....|.........
        .^.^.>|^.^...^.
        ......|........

    In this example, in total, the particle ends up on **`40`** different timelines:

        >>> count_timelines(example)
        40

    Apply the many-worlds interpretation of quantum tachyon splitting to your manifold diagram.
    **In total, how many different timelines would a single tachyon particle end up on?**

        >>> part_2(example)
        part 2: there are 40 timelines
        40
    """

    result = count_timelines(splitters)

    print(f"part 2: there are {result} timelines")
    return result


def count_splits(splitters: Iterable[str]) -> int:
    splits = 0
    beam_xs = [0]

    for sps in splitters:
        splits += sum(1 for x in beam_xs if sps[x] == '^')
        beam_xs = list(unique(
            new_x
            for x in beam_xs
            for new_x in ((x, x+2) if sps[x] == '^' else (x+1,))
        ))

    return splits


def count_timelines(splitters: Iterable[str]) -> int:
    counts = [1]

    for sps in splitters:
        beams_per_x = counts_total(
            (new_x, count)
            for x, count in enumerate(counts)
            if count > 0
            for new_x in ((x, x + 2) if sps[x] == '^' else (x + 1,))
        )
        counts = [beams_per_x.get(x, 0) for x in range(len(counts) + 2)]

    return sum(counts)


def splitters_from_file(fn: str) -> list[str]:
    return list(splitters_from_lines(open(relative_path(__file__, fn))))


def splitters_from_text(text: str) -> list[str]:
    return list(splitters_from_lines(text.strip().splitlines()))


def splitters_from_lines(lines: Iterable[str]) -> Iterator[str]:
    """
    Sample input:

        ...S...  -> 0th line contains only start `S` (apart from `.` spaces)
        .......  -> each odd line contains only spaces
        ...^...  -> each even line contains one or more splitters `^`
        .......
        ..^.^..  -> the splitters are organized in a pyramid shape
        .......
        .^.^.^.  -> the border splitters are always present
        .......
        ^.^...^  -> the inner ones don't have to be always present
        .......
    """

    lines_iter = (line.strip() for line in lines)

    # start line: only do sanity checks
    try:
        start = Counter(next(lines_iter))
    except StopIteration as stop:
        raise ValueError("no lines") from stop

    assert len(start) == 2
    assert start['S'] == 1
    assert '.' in start

    try:
        while True:
            # each odd line contains only spaces
            assert all(char == '.' for char in next(lines_iter))

            # each even line contains one or more splitters
            yield next(lines_iter).strip('.')

    except StopIteration:
        pass


def draw_manifold(splitters: list[str], beams: int | bool = True) -> None:
    width = len(splitters[-1]) + 2
    height = (len(splitters) + 1) * 2
    c = Canvas(bounds=Rect.at_origin(width, height))

    max_beam_y = height if beams is True else int(beams)

    # start
    x_middle = width // 2
    c.draw((x_middle, 0), 'S')

    # initial beam
    if max_beam_y >= 1:
        beam_xs = [x_middle]
        c.draw((x_middle, 1), '|')
    else:
        beam_xs = []

    for level, sps in enumerate(splitters):
        y = (level + 1) * 2

        # drawing splitters
        x_left = width//2 - level
        splitter_xs = {x for x, char in enumerate(sps, start=x_left) if char == '^'}
        c.draw_many(
            ((x, y), ('*' if y <= max_beam_y and x in beam_xs else '^'))
            for x in splitter_xs
        )

        # splitting beams
        if y <= max_beam_y:
            beam_xs = list(
                unique(
                    new_x
                    for old_x in beam_xs
                    for new_x in ((old_x-1, old_x+1) if old_x in splitter_xs else (old_x,))
                )
            )

            # drawing beams among splitters
            c.draw_many(((x, y), '|') for x in beam_xs)

         # drawing beams in empty lines
        if y + 1 <= max_beam_y:
            c.draw_many(((x, y + 1), '|') for x in beam_xs)

    c.print(empty_char='·')


def main(input_fn: str = 'data/07-input.txt') -> tuple[int, int]:
    splitters = splitters_from_file(input_fn)
    result_1 = part_1(splitters)
    result_2 = part_2(splitters)
    return result_1, result_2


if __name__ == '__main__':
    main()
