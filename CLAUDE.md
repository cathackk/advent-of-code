# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Advent of Code solutions in Python 3.12, organized by year (`y2015` through `y2025`) with shared utilities in `common/`.

## Commands

```bash
# Run a specific day
make run-day YEAR=2025 DAY=10
# or directly:
python3 -m meta.run --year 2025 --day 10

# Run all days in a year
make run-year YEAR=2025

# Run all checks (mypy + pylint + doctests)
make checks

# Run checks for current year only (faster during development)
make mypy-2025 && make pylint-2025 && make doctests-2025

# Individual checks
make mypy          # type checking
make pylint        # linting
make doctests      # py.test --doctest-modules
```

## Puzzle File Convention

Each puzzle file follows `y{year}/day{NN}_{name}.py` with this structure:

1. **Module docstring**: year, day number, title, AoC URL
2. **`part_1()` / `part_2()`**: solve each part, with the full puzzle description and worked examples embedded as doctests in docstrings
3. **Input parsing functions**: `input_from_file(fn)`, `input_from_text(text)`, `input_from_lines(lines)` — a trio for file, string, and line-iterator input
4. **`main(input_fn='data/NN-input.txt')`**: orchestrates parsing and solving, returns `(result_1, result_2)`
5. **`if __name__ == '__main__': main()`**

Data files go in `y{year}/data/` as `NN-input.txt` and `NN-example.txt`. Use `common.file.relative_path(__file__, fn)` for file access.

See `y2025/day00_template.py` for the skeleton.

## Key Common Utilities

- **`common.iteration`** — `first()`, `last()`, `single_value()`, `minmax()`, `slidingw()`, `chunked()`, `flatten()`, `windowed()`, `take()`, `drop()`
- **`common.text`** — `parse_line()`, `line_groups()`, `strip_fixes()`
- **`common.maths`** — `gcd()`, `lcm()`, `modular_inverse()`, `sgn()`, `ceildiv()`
- **`common.rect`** — `Rect` class for 2D grid bounds with `contains()`, `grow_to_fit()`, `points()`, `rows()`, `cols()`
- **`common.xy` / `common.xyz`** — 2D/3D coordinate helpers
- **`common.heading`** — direction/heading utilities
- **`common.graph`** — Dijkstra's `shortest_path()`
- **`common.canvas`** — drawing/rendering
- **`common.ocr`** — OCR for AoC ASCII art output

## Code Style

- Max line length: 100
- Type hints everywhere (mypy with `NewGenericSyntax` enabled)
- Short variable names are fine: `x`, `y`, `dx`, `dy`, `fn`, `k`, `n`, `r`, `t`, `w`, etc. (see `.pylintrc` good-names)
- Doctests are the primary testing mechanism — both in utility functions and puzzle docstrings
- Year 2019 is excluded from checks (needs rework)
