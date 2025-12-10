"""
Advent of Code 2025
Day 9: Movie Theater
https://adventofcode.com/2025/day/9
"""

from typing import Iterable, Literal

from tqdm import tqdm

from common.canvas import Canvas
from common.file import relative_path
from common.heading import Heading
from common.iteration import dgroupby_pairs, pairs, separate, zip1
from common.rect import Rect

Pos = tuple[int, int]


def part_1(red_tiles: Iterable[Pos]) -> int:
    """
    You slide down the firepole in the corner of the playground and land in the North Pole base
    movie theater!

    The movie theater has a big tile floor with an interesting pattern. Elves here are redecorating
    the theater by switching out some of the square tiles in the big grid they form. Some of the
    tiles are **red**; the Elves would like to find the largest rectangle that uses red tiles for
    two of its opposite corners. They even have a list of where the red tiles are located in the
    grid (your puzzle input).

    For example:

        >>> example = red_tiles_from_text('''
        ...     7,1
        ...     11,1
        ...     11,7
        ...     9,7
        ...     9,5
        ...     2,5
        ...     2,3
        ...     7,3
        ... ''')
        >>> example
        [(7, 1), (11, 1), (11, 7), (9, 7), (9, 5), (2, 5), (2, 3), (7, 3)]

    Showing red tiles as `#` and other tiles as `·`, the above arrangement of red tiles would look
    like this:

        >>> bounds = Rect.at_origin(14, 9)
        >>> draw_floor(example, bounds=bounds)
        ··············
        ·······#···#··
        ··············
        ··#····#······
        ··············
        ··#······#····
        ··············
        ·········#·#··
        ··············

    You can choose any two red tiles as the opposite corners of your rectangle; your goal is to find
    the largest rectangle possible.

    For example, you could make a rectangle (shown as `O`) with an area of `24`:

        >>> rect_1 = Rect((2, 5), (9, 7))
        >>> rect_1.area
        24
        >>> draw_floor(example, highlight=rect_1, bounds=bounds)
        ··············
        ·······#···#··
        ··············
        ··#····#······
        ··············
        ··OOOOOOOO····
        ··OOOOOOOO····
        ··OOOOOOOO·#··
        ··············

    Or, you could make a rectangle with area `35`:

        >>> rect_2 = Rect((7, 1), (11, 7))
        >>> rect_2.area
        35
        >>> draw_floor(example, highlight=rect_2, bounds=bounds)
        ··············
        ·······OOOOO··
        ·······OOOOO··
        ··#····OOOOO··
        ·······OOOOO··
        ··#····OOOOO··
        ·······OOOOO··
        ·······OOOOO··
        ··············

    You could even make a thin rectangle with an area of only `6`:

        >>> rect_3 = Rect((7, 3), (2, 3))
        >>> rect_3.area
        6
        >>> draw_floor(example, highlight=rect_3, bounds=bounds)
        ··············
        ·······#···#··
        ··············
        ··OOOOOO······
        ··············
        ··#······#····
        ··············
        ·········#·#··
        ··············

    Ultimately, the largest rectangle you can make in this example has area **`50`**. One way to do
    this is:

        >>> rect_4 = largest_rectangle(example)
        >>> rect_4
        Rect((2, 1), (11, 5))
        >>> rect_4.area
        50
        >>> draw_floor(example, highlight=rect_4, bounds=bounds)
        ··············
        ··OOOOOOOOOO··
        ··OOOOOOOOOO··
        ··OOOOOOOOOO··
        ··OOOOOOOOOO··
        ··OOOOOOOOOO··
        ··············
        ·········#·#··
        ··············

    Using two red tiles as opposite corners, **what is the largest area of any rectangle you can
    make?**

        >>> part_1(example)
        part 1: the largest rectangle has area 50
        50
    """

    result = largest_rectangle(red_tiles).area

    print(f"part 1: the largest rectangle has area {result}")
    return result


def part_2(red_tiles: Iterable[Pos]) -> int:
    """
    The Elves just remembered: they can only switch out tiles that are **red** or **green**.
    So, your rectangle can only include red or green tiles.

    In your list, every red tile is connected to the red tile before and after it by a straight line
    of **green tiles**. The list wraps, so the first red tile is also connected to the last red
    tile. Tiles that are adjacent in your list will always be on either the same row or the same
    column.

    Using the same example as before, the tiles marked `X` would be green:

        >>> example = red_tiles_from_file('data/09-example.txt')
        >>> bounds = Rect.at_origin(14, 9)
        >>> draw_floor(example, green_tiles='lines', bounds=bounds)
        ··············
        ·······#XXX#··
        ·······X···X··
        ··#XXXX#···X··
        ··X········X··
        ··#XXXXXX#·X··
        ·········X·X··
        ·········#X#··
        ··············

    In addition, all of the tiles **inside** this loop of red and green tiles are **also** green.
    So, in this example, these are the green tiles:

        >>> draw_floor(example, green_tiles='fill', bounds=bounds)
        ··············
        ·······#XXX#··
        ·······XXXXX··
        ··#XXXX#XXXX··
        ··XXXXXXXXXX··
        ··#XXXXXX#XX··
        ·········XXX··
        ·········#X#··
        ··············

    The remaining tiles are never red nor green.

    The rectangle you choose still must have red tiles in opposite corners, but any other tiles it
    includes must now be red or green. This significantly limits your options.

    For example, you could make a rectangle out of red and green tiles like this:

        >>> rect_1 = Rect((7, 3), (11, 1))
        >>> rect_1.area
        15
        >>> draw_floor(example, green_tiles='fill', highlight=rect_1, bounds=bounds)
        ··············
        ·······OOOOO··
        ·······OOOOO··
        ··#XXXXOOOOO··
        ··XXXXXXXXXX··
        ··#XXXXXX#XX··
        ·········XXX··
        ·········#X#··
        ··············

    Or, you could make a thin rectangle with an area of `3`:

        >>> rect_2 = Rect((9, 7), (9, 5))
        >>> rect_2.area
        3
        >>> draw_floor(example, green_tiles='fill', highlight=rect_2, bounds=bounds)
        ··············
        ·······#XXX#··
        ·······XXXXX··
        ··#XXXX#XXXX··
        ··XXXXXXXXXX··
        ··#XXXXXXOXX··
        ·········OXX··
        ·········OX#··
        ··············

    The largest rectangle you can make in this example using only red and green tiles has area 24:

        >>> rect_3 = largest_rectangle(example, green_tiles=True)
        >>> rect_3
        Rect((2, 3), (9, 5))
        >>> rect_3.area
        24
        >>> draw_floor(example, green_tiles='fill', highlight=rect_3, bounds=bounds)
        ··············
        ·······#XXX#··
        ·······XXXXX··
        ··OOOOOOOOXX··
        ··OOOOOOOOXX··
        ··OOOOOOOOXX··
        ·········XXX··
        ·········#X#··
        ··············

    Using two red tiles as opposite corners, **what is the largest area of any rectangle you can
    make using only red and green tiles?**

        >>> part_2(example)
        part 2: the largest inner rectangle has area 24
        24
    """

    result = largest_rectangle(red_tiles, green_tiles=True).area

    print(f"part 2: the largest inner rectangle has area {result}")
    return result


def largest_rectangle(red_tiles: Iterable[Pos], green_tiles: bool = False) -> Rect:
    if not green_tiles:
        # part 1
        possible_rects = (Rect(*corner_pair) for corner_pair in pairs(red_tiles))
        return max(possible_rects, key=lambda r: r.area)

    else:
        # part 2
        red_tiles_list = list(red_tiles)
        outside_areas = [area for area, inside in create_grid(red_tiles_list) if not inside]
        possible_rects = (
            rect
            for corner_pair in tqdm(
                pairs(red_tiles_list),
                total=(len(red_tiles_list) * (len(red_tiles_list) - 1)) // 2,
                disable=True,
            )
            if is_inner(rect := Rect(*corner_pair), outside_areas)
        )

        return max(possible_rects, key=lambda r: r.area)


def create_grid(red_tiles: Iterable[Pos]) -> Iterable[tuple[Rect, bool]]:
    red_tiles_list = list(red_tiles)

    # points where the green goes south to the next (higher) y
    vlines = dgroupby_pairs(
        (x_1, range(*sorted([y_1, y_2])))
        for (x_1, y_1), (x_2, y_2) in zip1(red_tiles, wrap=True)
        if x_1 == x_2
    )

    # areas grid
    xs = sorted({x for (x, _) in red_tiles_list})
    ys = sorted({y for (_, y) in red_tiles_list})
    for y_top, y_bottom in zip1(ys):
        inside = False
        line = []
        for x_left, x_right in zip1(xs):
            if any(y_top in rng for rng in vlines[x_left]):
                inside = not inside
            yield Rect((x_left, y_top), (x_right - 1, y_bottom - 1)), inside
            line.append('#' if inside else '.')
        print(''.join(line))


def is_inner(rect: Rect, outside_areas: Iterable[Rect]) -> bool:
    return all(area not in rect for area in outside_areas)


def draw_floor(
    red_tiles: Iterable[Pos],
    *,
    green_tiles: Literal['none', 'lines', 'fill'] = 'none',
    highlight: Iterable[Pos] = (),
    bounds: Rect,
) -> None:
    red_tiles_list = list(red_tiles)

    c = Canvas(bounds=bounds)

    if green_tiles in ('lines', 'fill'):
        for corn_1, corn_2 in zip1(red_tiles_list, wrap=True):
            _draw_line(c, corn_1, corn_2, 'X')

    c.draw_many((tile, '#') for tile in red_tiles_list)

    if green_tiles == 'fill':
        _draw_fill(c, 'X')

    c.draw_many((pos, 'O') for pos in highlight)
    c.print(empty_char='·')


def _draw_line(canvas: Canvas, start: Pos, end: Pos, line_char: str) -> None:
    (x_1, y_1), (x_2, y_2) = start, end

    if x_1 == x_2:
        # vertical line
        x = x_1
        y_1, y_2 = sorted((y_1, y_2))
        canvas.draw_many(((x, y), line_char) for y in range(y_1, y_2 + 1))
    elif y_1 == y_2:
        # horizontal line
        x_1, x_2 = sorted((x_1, x_2))
        y = y_1
        canvas.draw_many(((x, y), line_char) for x in range(x_1, x_2 + 1))
    else:
        raise ValueError("only supports straight horizontal or vertical lines")


def _draw_fill(canvas: Canvas, fill_char: str) -> None:
    #  .....
    #  .#XXX
    #  .X...
    #  .X...
    x_0, y_0 = min(canvas.chars.keys())
    assert (x_0 + 1, y_0) in canvas
    assert (x_0, y_0 + 1) in canvas
    assert (init_pos := (x_0 + 1, y_0 + 1)) not in canvas

    to_fill = [init_pos]

    while to_fill:
        pos = to_fill.pop()
        canvas.draw(pos, fill_char)
        to_fill.extend(
            npos
            for heading in Heading
            if (npos := heading.move(pos)) not in canvas
        )



def red_tiles_from_file(fn: str) -> list[Pos]:
    return list(red_tiles_from_lines(open(relative_path(__file__, fn))))


def red_tiles_from_text(text: str) -> list[Pos]:
    return list(red_tiles_from_lines(text.strip().splitlines()))


def red_tiles_from_lines(lines: Iterable[str]) -> Iterable[Pos]:
    for line in lines:
        x, y = line.strip().split(',')
        yield int(x), int(y)


def print_svg(red_tiles: list[Pos], rects: dict[Rect, str], zoom: float = 1.0) -> None:
    bounds = Rect.with_all(red_tiles)
    view_box = " ".join(format(val * zoom, "0.2f") for val in (bounds.left_x, bounds.top_y, bounds.width, bounds.height))

    print(f'<svg xmlns="http://www.w3.org/2000/svg" width="{bounds.width * zoom:0.2f}" height="{bounds.height * zoom:0.2f}" viewBox="{view_box}">')
    print('\t<rect width="100%" height="100%" fill="#f7f7f7"/>')

    points = " ".join(f"{x*zoom:0.2f},{y*zoom:0.2f}" for x, y in red_tiles)
    print(f'\t<polygon fill="#00ef00" points="{points}" />')

    for rect, color in rects.items():
        points_rect = " ".join(
            f"{x*zoom:0.2f},{y*zoom:0.2f}"
            for x, y in (rect.top_left, rect.top_right, rect.bottom_right, rect.bottom_left)
        )
        print(f'\t<polygon fill="#{color}" points="{points_rect}" />')

    print('</svg>')


def main(input_fn: str = 'data/09-input.txt') -> tuple[int, int]:
    red_tiles = red_tiles_from_file(input_fn)
    result_1 = part_1(red_tiles)
    result_2 = part_2(red_tiles)
    # 3055280990 too high
    #  195240525 too low
    #   94501256
    return result_1, result_2


def experiments():
    rts = red_tiles_from_file('data/09-input.txt')
    # rts_top, rts_bottom = separate(rts, lambda p: p[1] < 50_000)
    # pilot_top, pilot_bottom = (94926, 48373), (94926, 50372)
    # assert pilot_top in rts_top
    # assert pilot_bottom in rts_bottom
    # rect_top = max((Rect(pilot_top, corn) for corn in rts_top), key=lambda r: r.area)
    # rect_bottom = max((Rect(pilot_bottom, corn) for corn in rts_bottom), key=lambda r: r.area)
    rect = largest_rectangle(rts, green_tiles=True)

    print_svg(rts, {rect: "ff0000"}, zoom=.01)


if __name__ == '__main__':
    experiments()
    # main()
