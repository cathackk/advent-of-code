"""
Advent of Code 2025
Day 11: Reactor
https://adventofcode.com/2025/day/11
"""

from functools import lru_cache
from typing import Iterable

from common.file import relative_path
from common.text import parse_line, join_and


def part_1(devices: 'DevicesDict', start: str = 'you', target: str = 'out') -> int:
    """
    You hear some loud beeping coming from a hatch in the floor of the factory, so you decide to
    check it out. Inside, you find several large electrical conduits and a ladder.

    Climbing down the ladder, you discover the source of the beeping: a large, toroidal reactor
    which powers the factory above. Some Elves here are hurriedly running between the reactor and
    a nearby server rack, apparently trying to fix something.

    One of the Elves notices you and rushes over. "It's a good thing you're here! We just installed
    a new **server rack**, but we aren't having any luck getting the reactor to communicate with
    it!" You glance around the room and see a tangle of cables and devices running from the server
    rack to the reactor. She rushes off, returning a moment later with a list of the devices and
    their outputs (your puzzle input).

    For example:

        >>> example = devices_from_text('''
        ...     aaa: you hhh
        ...     you: bbb ccc
        ...     bbb: ddd eee
        ...     ccc: ddd eee fff
        ...     ddd: ggg
        ...     eee: out
        ...     fff: out
        ...     ggg: out
        ...     hhh: ccc fff iii
        ...     iii: out
        ... ''')

    Each line gives the name of a device followed by a list of the devices to which its outputs are
    attached. So, `bbb: ddd eee` means that device `bbb` has two outputs, one leading to device
    `ddd` and the other leading to device `eee`.

        >>> example  # doctest: +NORMALIZE_WHITESPACE
        {'aaa': ['you', 'hhh'], 'you': ['bbb', 'ccc'], 'bbb': ['ddd', 'eee'],
         'ccc': ['ddd', 'eee', 'fff'], 'ddd': ['ggg'], 'eee': ['out'], 'fff': ['out'],
         'ggg': ['out'], 'hhh': ['ccc', 'fff', 'iii'], 'iii': ['out']}

    The Elves are pretty sure that the issue isn't due to any specific device, but rather that the
    issue is triggered by data following some specific **path** through the devices. Data only ever
    flows from a device through its outputs; it can't flow backwards.

    After dividing up the work, the Elves would like you to focus on the devices starting with the
    one next to you (an Elf hastily attaches a label which just says **`you`**) and ending with the
    main output to the reactor (which is the device with the label **`out`**).

    To help the Elves figure out which path is causing the issue, they need you to find **every**
    path from `you` to `out`.

    In this example, these are all of the paths from `you` to `out`:

        >>> list(paths(example, start='you', target='out'))  # doctest: +NORMALIZE_WHITESPACE
        [['you', 'bbb', 'ddd', 'ggg', 'out'],
         ['you', 'bbb', 'eee', 'out'],
         ['you', 'ccc', 'ddd', 'ggg', 'out'],
         ['you', 'ccc', 'eee', 'out'],
         ['you', 'ccc', 'fff', 'out']]

    In total, there are 5 different paths leading from you to out.

        >>> len(_)
        5

    **How many different paths lead from `you` to `out`?**

        >>> part_1(example)
        part 1: there are 5 different paths from 'you' to 'out'
        5
    """

    result = count_paths(devices, start=start, target=target)

    print(f"part 1: there are {result} different paths from {start!r} to {target!r}")
    return result


def part_2(
    devices: 'DevicesDict',
    start: str = 'svr',
    target: str = 'out',
    required: tuple[str, ...] = ('dac', 'fft'),
) -> int:
    """
    Thanks in part to your analysis, the Elves have figured out a little bit about the issue.
    They now know that the problematic data path passes through both `dac` (a digital-to-analog
    converter) and `fft` (a device which performs a fast Fourier transform).

    They're still not sure which specific path is the problem, and so they now need you to find
    every path from `svr` (the server rack) to `out`. However, the paths you find must all also
    visit both `dac` **and** `fft` (in any order).

    For example:

        >>> example = devices_from_file('data/11-example.txt')

    This new list of devices contains many paths from `svr` to `out`:

        >>> list(paths(example, start='svr', target='out'))  # doctest: +NORMALIZE_WHITESPACE
        [['svr', 'aaa', 'fft', 'ccc', 'ddd', 'hub', 'fff', 'ggg', 'out'],
         ['svr', 'aaa', 'fft', 'ccc', 'ddd', 'hub', 'fff', 'hhh', 'out'],
         ['svr', 'aaa', 'fft', 'ccc', 'eee', 'dac', 'fff', 'ggg', 'out'],
         ['svr', 'aaa', 'fft', 'ccc', 'eee', 'dac', 'fff', 'hhh', 'out'],
         ['svr', 'bbb', 'tty', 'ccc', 'ddd', 'hub', 'fff', 'ggg', 'out'],
         ['svr', 'bbb', 'tty', 'ccc', 'ddd', 'hub', 'fff', 'hhh', 'out'],
         ['svr', 'bbb', 'tty', 'ccc', 'eee', 'dac', 'fff', 'ggg', 'out'],
         ['svr', 'bbb', 'tty', 'ccc', 'eee', 'dac', 'fff', 'hhh', 'out']]

    However, only **`2`** paths from `svr` to `out` visit both `dac` and `fft`:

        >>> list(paths(example, start='svr', target='out', required=['dac', 'fft']))
        ... # doctest: +NORMALIZE_WHITESPACE
        [['svr', 'aaa', 'fft', 'ccc', 'eee', 'dac', 'fff', 'ggg', 'out'],
         ['svr', 'aaa', 'fft', 'ccc', 'eee', 'dac', 'fff', 'hhh', 'out']]
        >>> len(_)
        2

    Find all of the paths that lead from svr to out.
    **How many of those paths visit both `dac` and `fft`?**

        >>> part_2(example)
        part 2: there are 2 paths from 'svr' to 'out' via 'dac' and 'fft'
        2
    """

    result = count_paths(devices, start=start, target=target, required=required)

    required_str = join_and(repr(node) for node in required)
    print(f"part 2: there are {result} paths from {start!r} to {target!r} via {required_str}")
    return result


Device = tuple[str, list[str]]
DevicesDict = dict[str, list[str]]


def paths(
    devices: DevicesDict,
    start: str,
    target: str,
    required: Iterable[str] = None,
) -> Iterable[list[str]]:
    required_set = frozenset(required) if required is not None else None

    if start == target:
        yield [start]
        return

    for node in devices[start]:
        # note that `required` is not passed down: filtering happens only at the first level
        for subpath in paths(devices, start=node, target=target, required=None):
            path = [start] + subpath
            if required_set is None or required_set.issubset(path):
                yield path


def count_paths(devices: DevicesDict, start: str, target: str, required: Iterable[str] = ()) -> int:
    required_set = frozenset(required)

    @lru_cache(maxsize=None)
    def count(from_: str, to: str) -> tuple[int, int]:
        # returns:
        # - paths total between `from_` and `to`
        # - the number of the required nodes visited in the "best" branch

        if to in devices[from_]:
            return 1, int(to in required_set)

        max_met_count = 0
        total_paths_count = 0

        for inter in devices[from_]:
            paths_0, met_0 = count(from_, inter)
            paths_1, met_1 = count(inter, to)

            met_count = met_0 + met_1
            if met_count > max_met_count:
                max_met_count = met_count
                total_paths_count = 0
            if met_count == max_met_count:
                total_paths_count += (paths_0 * paths_1)

        return total_paths_count, max_met_count

    path_count, met_nodes_count = count(start, target)

    if met_nodes_count > len(required_set):
        raise ValueError(f"visited too many required nodes ({met_nodes_count})")

    if met_nodes_count < len(required_set):
        # no path with all the required nodes
        return 0

    return path_count


def devices_from_file(fn: str) -> DevicesDict:
    return dict(devices_from_lines(open(relative_path(__file__, fn))))


def devices_from_text(text: str) -> DevicesDict:
    return dict(devices_from_lines(text.strip().splitlines()))


def devices_from_lines(lines: Iterable[str]) -> Iterable[Device]:
    # `aaa: you hhh`
    for line in lines:
        inp, outs = parse_line(line.strip(), "$: $")
        yield inp, outs.split()


def main(input_fn: str = 'data/11-input.txt') -> tuple[int, int]:
    devices = devices_from_file(input_fn)
    result_1 = part_1(devices)
    result_2 = part_2(devices)
    return result_1, result_2


if __name__ == '__main__':
    main()
