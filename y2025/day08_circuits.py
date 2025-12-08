"""
Advent of Code 2025
Day 8: Playground
https://adventofcode.com/2025/day/8
"""
from collections.abc import Sized
from math import prod
from typing import Any, Container, Iterable, Self

from common.file import relative_path
from common.iteration import pairs, sorted_counter


Box = tuple[int, int, int]
Connection = tuple[Box, Box]
Circuit = set[Box]


def part_1(boxes: Iterable[Box], steps: int = 1000) -> int:
    """
    Equipped with a new understanding of teleporter maintenance, you confidently step onto the
    repaired teleporter pad.

    You rematerialize on an unfamiliar teleporter pad and find yourself in a vast underground space
    which contains a giant playground!

    Across the playground, a group of Elves are working on setting up an ambitious Christmas
    decoration project. Through careful rigging, they have suspended a large number of small
    electrical junction boxes.

    Their plan is to connect the junction boxes with long strings of lights. Most of the junction
    boxes don't provide electricity; however, when two junction boxes are connected by a string of
    lights, electricity can pass between those two junction boxes.

    The Elves are trying to figure out **which junction boxes to connect** so that electricity can
    reach **every** junction box. They even have a list of all of the junction boxes' positions in
    3D space (your puzzle input).

    For example:

        >>> example_boxes = boxes_from_text('''
        ...     162,817,812
        ...     57,618,57
        ...     906,360,560
        ...     592,479,940
        ...     352,342,300
        ...     466,668,158
        ...     542,29,236
        ...     431,825,988
        ...     739,650,466
        ...     52,470,668
        ...     216,146,977
        ...     819,987,18
        ...     117,168,530
        ...     805,96,715
        ...     346,949,466
        ...     970,615,88
        ...     941,993,340
        ...     862,61,35
        ...     984,92,344
        ...     425,690,689
        ... ''')

    This list describes the position of 20 junction boxes, one per line.

        >>> len(example_boxes)
        20

    Each position is given as `X,Y,Z` coordinates. So, the first junction box in the list is at
    `X=162`, `Y=817`, `Z=812`:

        >>> example_boxes  # doctest: +ELLIPSIS
        [(162, 817, 812), (57, 618, 57), (906, 360, 560), ...]


    To save on string lights, the Elves would like to focus on connecting pairs of junction boxes
    that are **as close together as possible** according to
    [straight-line distance](https://en.wikipedia.org/wiki/Euclidean_distance). In this example,
    the two junction boxes which are closest together are:

        >>> min(pairs(example_boxes), key=distance)
        ((162, 817, 812), (425, 690, 689))

    By connecting these two junction boxes together, because electricity can flow between them, they
    become part of the same **circuit**. After connecting them, there is a single circuit which
    contains two junction boxes, and the remaining 18 junction boxes remain in their own individual
    circuits:

        >>> cs = ConnectionSet(boxes=example_boxes, connections=[_])
        >>> sorted_counter((len(c) for c in cs.circuits), reverse=True)
        {2: 1, 1: 18}

    Now the two junction boxes which are closest together but aren't already directly connected are:

        >>> closest_pair(example_boxes, cs)
        ((162, 817, 812), (431, 825, 988))
        >>> cs.add(_)
        True

    After connecting them, since `162,817,812` is already connected to another junction box, there
    is now a single circuit which contains **three** junction boxes and an additional 17 circuits
    which contain one junction box each:

        >>> sizes_counter(cs.circuits)
        {3: 1, 1: 17}

    The next two junction boxes to connect are:

        >>> closest_pair(example_boxes, cs)
        ((906, 360, 560), (805, 96, 715))
        >>> cs.add(_)
        True

    After connecting them, there is a circuit containing 3 junction boxes, a circuit containing 2
    junction boxes, and 15 circuits which contain one junction box each:

        >>> sizes_counter(cs.circuits)
        {3: 1, 2: 1, 1: 15}

    The next two junction boxes are:

        >>> min(
        ...     (p for p in pairs(example_boxes) if p not in cs.direct_connections),
        ...     key=distance,
        ... )
        ((431, 825, 988), (425, 690, 689))
        >>> pair_4 = _
        >>> pair_4 in cs.direct_connections
        False

    Because these two junction boxes were **already in the same circuit**, nothing happens!

        >>> pair_4 in cs
        True
        >>> cs.add(pair_4)
        False

    This process continues for a while, and the Elves are concerned that they don't have enough
    extension cables for all these circuits. They would like to know how big the circuits will be.

    After making the ten shortest connections, there are 11 circuits:

        >>> sizes_counter(ConnectionSet.build(example_boxes, max_connections=10).circuits)
        {5: 1, 4: 1, 2: 2, 1: 7}

    Multiplying together the sizes of the three largest circuits produces:

        >>> list(_.keys())[:3]
        [5, 4, 2]
        >>> prod(_)
        40

    Your list contains many junction boxes; connect together the **1000** pairs of junction boxes
    which are closest together. Afterward, **what do you get if you multiply together the sizes of
    the three largest circuits?**

        >>> part_1(example_boxes, steps=10)
        part 1: after 10 connections, three largest circuits (5, 4, 2) multiply to 40
        40
    """

    circuits = ConnectionSet.build(boxes, max_connections=steps).circuits
    sizes = tuple(sorted((len(circ) for circ in circuits), reverse=True))
    result = prod(sizes[:3])

    print(
        "part 1:",
        f"after {steps} connections,",
        f"three largest circuits {sizes[:3]} multiply to {result}"
    )
    return result


def part_2(boxes: Iterable[Box]) -> int:
    """
    The Elves were right; they **definitely** don't have enough extension cables. You'll need to
    keep connecting junction boxes together until they're all in **one large circuit**.

    Continuing the above example, ...

        >>> example_boxes = boxes_from_file('data/08-example.txt')
        >>> len(example_boxes)
        20
        >>> example_boxes  # doctest: +ELLIPSIS
        [(162, 817, 812), (57, 618, 57), (906, 360, 560), ...]

    ... the first connection which causes all of the junction boxes to form a single circuit is:

        >>> cs = ConnectionSet.build(example_boxes)
        >>> cs.last_added
        ((216, 146, 977), (117, 168, 530))

    The Elves need to know how far those junction boxes are from the wall so they can pick the right
    extension cable; multiplying the X coordinates of those two junction boxes produces:

        >>> prod(box[0] for box in _)
        25272

    Continue connecting the closest unconnected pairs of junction boxes together until they're all
    in the same circuit. **What do you get if you multiply together the X coordinates of the last
    two junction boxes you need to connect?**

        >>> part_2(example_boxes)
        part 2: done after connecting 29 boxes with cord length 216 * 117 = 25272
        25272
    """

    cs = ConnectionSet.build(boxes)
    assert len(cs.circuits) == 1
    assert cs.last_added is not None

    x_1, x_2 = tuple(box[0] for box in cs.last_added)
    result = x_1 * x_2

    print(
        "part 2:",
        f"done after connecting {len(cs.direct_connections)} boxes",
        f"with cord length {x_1} * {x_2} = {result}"
    )
    return result


def distance(box_pair: Connection) -> int:
    # no need for sqrt, for comparison it's enough
    return sum((p_1 - p_2) ** 2 for p_1, p_2 in zip(*box_pair))


def closest_pair(boxes: Iterable[Box], connections: Container[Connection]) -> Connection:
    return min((pair for pair in pairs(boxes) if pair not in connections), key=distance)


class ConnectionSet(Container[Connection]):
    def __init__(self, boxes: Iterable[Box] = (), connections: Iterable[Connection] = ()):
        # one circuit per box
        self.circuits = [{box} for box in boxes]
        # explicitly given connections
        self.direct_connections: set[Connection] = set()
        # remember the last added connection
        self.last_added: Connection | None = None

        # initialize connections
        self.update(connections)

    def __contains__(self, conn: Any) -> bool:
        # maybe it was already explicitly given
        if conn in self.direct_connections:
            return True

        # otherwise try to find a set which is a superset of this connection
        for circuit in self.circuits:
            intersection = circuit.intersection(conn)
            if len(intersection) == 2:
                # the circuit is superset -> connection exists
                return True
            if len(intersection) == 1:
                # only one of the boxes is in the circuit -> conection does not exist (early exit)
                return False

        # no circuit with any of the boxes found
        return False

    def update(self, connections: Iterable[Connection]) -> None:
        for conn in connections:
            self.add(conn)

    def add(self, connection: Connection) -> bool:
        if connection in self.direct_connections:
            # already connected directly
            return False

        # remember if there is a connection before we add the direct one
        already_connected_transitively = connection in self

        # add direct connection
        self.direct_connections.add(connection)
        self.last_added = connection

        if already_connected_transitively:
            # no actual change in circuits happened
            return False

        # merge circuits
        circs_to_connect = [circ for circ in self.circuits if circ.intersection(connection)]

        if len(circs_to_connect) == 2:
            # connecting two circuits
            circ_1, circ_2 = circs_to_connect
            self.circuits.remove(circ_1)
            self.circuits.remove(circ_2)
            self.circuits.append(circ_1 | circ_2)

        elif len(circs_to_connect) == 1:
            # update a single circuit
            circs_to_connect[0].update(connection)

        else:
            # none of the boxes was found in a circuit
            # -> add new circuit consisting of only this connection
            self.circuits.append(set(connection))

        # change was applied
        return True

    @classmethod
    def build(cls, boxes: Iterable[Box], max_connections: int = None) -> Self:
        boxes_list = list(boxes)

        pairs_sorted = sorted(pairs(boxes_list), key=distance)
        if max_connections is not None:
            pairs_sorted = pairs_sorted[:max_connections]

        cs = cls(boxes=boxes_list)
        for pair in pairs_sorted:
            cs.add(pair)
            if len(cs.circuits) == 1:
                # all connected into one big circuit -> done
                break

        return cs


def sizes_counter(items: Iterable[Sized]) -> dict[int, int]:
    return sorted_counter((len(item) for item in items), reverse=True)


def boxes_from_file(fn: str) -> list[Box]:
    return list(boxes_from_lines(open(relative_path(__file__, fn))))


def boxes_from_text(text: str) -> list[Box]:
    return list(boxes_from_lines(text.strip().splitlines()))


def boxes_from_lines(lines: Iterable[str]) -> Iterable[Box]:
    for line in lines:
        x, y, z = line.strip().split(',')
        yield (int(x), int(y), int(z))


def main(input_fn: str = 'data/08-input.txt') -> tuple[int, int]:
    boxes = boxes_from_file(input_fn)
    result_1 = part_1(boxes)
    result_2 = part_2(boxes)
    return result_1, result_2


if __name__ == '__main__':
    main()
