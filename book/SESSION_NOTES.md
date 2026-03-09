# AoC Book Project — Session Notes (2026-03-09)

This file captures the full findings and decisions from the initial exploration
session. Transfer this to any machine and feed it to a new Claude Code session
to resume where we left off.

---

## 1. Repository Assessment

### What this repo is

An 11-year Advent of Code solution collection (2015-2025) in Python 3.12,
with 252/275 days solved (91.6%). It's in the top few percent of AoC repos
in terms of polish, consistency, and shared infrastructure.

### What makes it unusual

- **Puzzle text as docstrings.** The complete AoC narrative for each part is
  embedded in `part_1()` / `part_2()` docstrings, with worked examples wired
  as executable doctests. `make doctests` replays every example from every
  puzzle across all years.

- **Mature shared library.** `common/` has 14+ modules grown organically from
  puzzle needs: iteration tools (789 lines), 2D/3D geometry, graph algorithms,
  OCR for ASCII art output, linked lists, spiral coordinates, N-dimensional
  cuboids. Not a kitchen sink — each module has a clear purpose.

- **Professional infrastructure.** CI pipeline (mypy + pylint + doctests),
  auto-generated README via pre-commit hook, CLI runner (`python3 -m meta.run
  --year YYYY --day DD`), direnv for environment management.

- **Consistent conventions across 11 years.** File naming (`dayNN_name.py`),
  data paths (`data/NN-input.txt`), input parsing trio (`from_file` /
  `from_text` / `from_lines`), `main()` returning `(result_1, result_2)`.

### Completion by year

| Year | Days | Status |
|------|------|--------|
| 2015 | 25/25 | Complete |
| 2016 | 25/25 | Complete (+ assembunny.py VM) |
| 2017 | 25/25 | Complete |
| 2018 | 21/25 | Missing days 19-21, 24-25 |
| 2019 | 25/25 | Complete (+ intcode.py VM, excluded from lint) |
| 2020 | 25/25 | Complete |
| 2021 | 25/25 | Complete |
| 2022 | 24/25 | Missing day 16 only |
| 2023 | 21/25 | Missing days 21, 23-25 |
| 2024 | 23/25 | Missing days 16-17, 24 |
| 2025 | 11/25 | In progress |

### Notable gaps correlating with hard puzzles

- 2022/16 (Proboscidea Volcanium) — valve optimization / TSP variant
- 2023/21 (Step Counter) — infinite grid quadratic extrapolation
- 2023/24 (Never Tell Me The Odds) — 3D line intersection system
- 2018/19-21 — later days in an incomplete year

### Code style

- Python 3.12 with modern type hints (NewGenericSyntax)
- Max line length: 100
- Short variable names allowed (x, y, dx, dy, fn, k, n, etc.)
- Doctests as primary test mechanism
- Personalized print output ("part 1: the password is 3")

---

## 2. The Book Idea

### Concept

Convert this repo into a companion AoC computer science book. The self-
documented puzzle narratives + tested solutions + shared library make the
raw material ~80% ready.

### Proposed structure

**Main body: chronological, one chapter per year (2015-2025).**
Each year opens with a "what was new this year" note. Each day gets a section
with tiered depth:

- **Deep dives (~30 landmark puzzles):** Full treatment with diagrams,
  complexity analysis, alternative approaches, real-world connections,
  exercises. ~4-6 pages each.
- **Standard coverage (~120 puzzles):** Solution walkthrough + category tag +
  brief alternatives. ~1-2 pages each.
- **Brief notes (~100 simpler puzzles):** One paragraph pointing to the
  pattern. ~0.25 pages each.

Estimated total: 500-600 pages.

**Front matter: problem type index.**
Groups all 252 puzzles by algorithm/technique. This alone would be a reference
people return to — "I want to practice cycle detection, which puzzles?"

**Appendix: the `common/` library.**
A case study in how shared abstractions emerge from repeated problem-solving.
Trace the lineage of utilities back to the puzzles that inspired them.

### Each day's section contains

1. The puzzle distilled (CS core, shorter than AoC's full text)
2. The solution walkthrough (what the repo does, and *why*)
3. Alternative approaches (speedrunner strats, brute force vs elegant)
4. Real-world echoes (where the same algorithm appears outside AoC)
5. Exercises (for deep-dive puzzles)

### Problem type index (draft)

| Category | Example Puzzles |
|----------|----------------|
| Graph search (BFS/DFS/Dijkstra) | 2016/11, 2021/15, 2022/12 |
| Dynamic programming | 2020/10, 2024/10 |
| Constraint satisfaction | 2020/20 (jigsaw), 2020/16 (ticket fields) |
| Point cloud / spatial alignment | 2021/19 (scanners) |
| Simulation with complex rules | 2018/15 (elf combat), 2019 IntCode series |
| Number theory (CRT, mod inverse) | 2019/22 (slam shuffle), 2020/13 |
| 2D pattern matching / OCR | 2020/20 (sea monsters), letter-display days |
| Interval / range manipulation | 2023/05 (seed ranges), 2022/15 |
| Virtual machines / interpreters | 2016 Assembunny, 2019 IntCode |
| Cycle detection | 2017/16, 2022/17, 2023/14 |
| Geometry (2D/3D) | 2021/22 (cuboids), 2022/22 (cube wrapping) |

---

## 3. Puzzles Discussed in Detail

### 2020/20: Jurassic Jigsaw (y2020/day20_jigsaw.py, 683 lines)

- Part 1: Reassemble randomly rotated/flipped image tiles by matching borders
- Part 2: Search for ASCII "sea monster" pattern in the stitched image
- Solution: Greedy constraint-satisfaction assembly + 2D sliding window search
- Notable: Custom tile parser handles side-by-side tile format; 8 orientations
  via `orientations()` generator; `Pattern.highlight()` stamps 'O' on matches
- Deep dive candidate: YES

### 2021/19: Beacon Scanner (y2021/day19_scanners.py, 719 lines)

- Part 1: Align 3D scanner readings with unknown position + rotation
- Part 2: Largest Manhattan distance between scanners (freebie once map built)
- Solution: Difference-vector fingerprinting for fast rotation screening,
  greedy graph assembly with LRU caching
- Notable: Rotation as axis permutation + sign (not matrices), parity filter
  for reflections, tqdm progress bar
- Deep dive candidate: YES — proof-of-concept chapter written
- PoC file: `book/ch2021_day19_beacon_scanner.md`

### Other notoriously hard puzzles identified (candidates for deep dives)

- 2016/11: Radioisotope Thermoelectric Generators (state space BFS)
- 2018/15: Beverage Bandits (simulation with devilish edge cases)
- 2018/23: Experimental Emergency Teleportation (3D optimization)
- 2019/18: Many-Worlds Interpretation (BFS with bitmask keys)
- 2019/22: Slam Shuffle (modular exponentiation on 10^19 cards)
- 2020/13: Shuttle Search (Chinese Remainder Theorem)
- 2021/24: MONAD (reverse-engineering an ALU program)
- 2022/16: Proboscidea Volcanium (TSP variant — missing from repo)
- 2022/22: Monkey Map (cube net folding)
- 2023/21: Step Counter (infinite grid extrapolation — missing from repo)
- 2023/24: Never Tell Me The Odds (3D line system — missing from repo)

---

## 4. Common Library Highlights (for the appendix)

Modules worth featuring in the book, with their "origin puzzle" lineage:

| Module | Lines | Highlight | Likely origin |
|--------|-------|-----------|---------------|
| iteration.py | 789 | `detect_cycle()`, `picking()`, `dgroupby_pairs()` | Cycle puzzles (2017/16 etc.) |
| rect.py | 368 | `HyperCuboid` with N-dim topological `elements_count()` | 2020/17 or 2021/22 (cuboids) |
| ocr.py | 198 | Bidirectional ASCII art font with bitmask encoding | Letter-display puzzles |
| chain.py | 181 | `Circle` class for O(1) circular insert/remove | 2018/09 (Marble Mania) |
| spiral.py | 155 | Bidirectional spiral coordinates with layer math | 2017/03 |
| graph.py | 93 | Dijkstra with callable target predicates | Many pathfinding puzzles |
| maths.py | 161 | `modular_inverse()`, `triangular_root()` with derivation | 2019/22, various |
| text.py | 203 | `parse_line()` with `$` placeholder extraction | Universal input parsing |
| multibuffer.py | 105 | Priority-bucketed buffer for Dijkstra variants | Pathfinding puzzles |

---

## 5. Recommendations for the Repo (from initial review)

### Add
- **ruff** (already in TODO.md) — replaces pylint + formatter, much faster
- **common/grid.py** — unified "parse text block into searchable 2D grid"
- **BFS in common/graph.py** — many puzzles need unweighted shortest path

### Change
- **2019 cleanup** — only year excluded from CI; even partial cleanup would
  close the gap
- **pyproject.toml migration** (already in TODO.md) — consolidate config files
- **Dynamic year discovery in Makefile** — currently hardcoded year lists

---

## 6. Files Created This Session

- `CLAUDE.md` — guidance file for future Claude Code sessions in this repo
- `book/ch2021_day19_beacon_scanner.md` — proof-of-concept deep-dive chapter
- `book/SESSION_NOTES.md` — this file

---

## 7. How to Resume

Feed this file to a new Claude Code session with a prompt like:

> I'm working on converting my AoC solutions repo into a companion CS book.
> Here are the notes from my previous session: [this file].
> Let's continue with [specific next step].

Suggested next steps:
1. **Categorize all 252 puzzles** by problem type for the index
2. **Identify the ~30 deep-dive candidates** and rank them
3. **Draft another chapter** (2019/22 Slam Shuffle or 2020/20 Jurassic Jigsaw
   would pair well with the scanner chapter)
4. **Design the book's front matter** (introduction, how to use this book,
   prerequisites)
5. **Draft a "standard coverage" section** to calibrate the shorter format
