# 2021, Day 19: Beacon Scanner

**Category:** Point cloud registration, 3D geometry, constraint satisfaction
**Difficulty:** Extreme
**Key concepts:** Rotation groups, difference-vector fingerprinting, greedy graph assembly
**See also:** 2020/20 (Jurassic Jigsaw), 2021/22 (Reactor Reboot), 2022/22 (Monkey Map)

---

## The Puzzle

Scanners are scattered through a dark ocean trench. Each scanner detects
beacons within 1000 units on each axis and reports their positions — but only
*relative to itself*. Worse, each scanner is randomly rotated into one of 24
possible orientations. You don't know where any scanner is. You don't know
which way it's facing.

Your only anchor: if two scanners can both see at least 12 of the same beacons,
you can figure out their relative position and orientation. Chain enough of
these overlaps together, and you can reconstruct a global map of all beacons.

**Part 1:** How many unique beacons exist?
**Part 2:** What's the largest Manhattan distance between any two scanners?

---

## The Problem, Formalized

Strip away the ocean narrative, and we have:

> Given *n* sets of 3D points, each in an unknown coordinate system related
> to a shared global frame by an unknown rigid transformation (rotation +
> translation), and given that sufficiently overlapping point sets share at
> least 12 points, recover all transformations and compute the union of all
> point sets.

This is **3D point cloud registration** — a fundamental problem in robotics,
computer vision, and structural biology. The AoC variant is actually a clean
special case: rotations are restricted to the 24 axis-aligned orientations
(the rotation group of a cube), and we need exact matches rather than
approximate ones.

---

## The 24 Rotations

Hold a die in front of you. It can face any of 6 directions (the face pointing
at you), and for each facing, you can rotate it 4 ways around that axis. That
gives 6 x 4 = 24 orientations.

In coordinates, a rotation is an axis permutation with optional sign flips.
The identity is `(x, y, z) -> (x, y, z)`. A 90-degree turn around the z-axis
is `(x, y, z) -> (y, -x, z)`. And so on.

Not all combinations are valid. There are 3! permutations of axes and 2^3 sign
choices, giving 48 total — but half of those are *reflections* (mirror images),
not rotations. We need only the 24 with even parity.

The solution represents each rotation as three signed integers:

```
Rotation(1, 2, 3)     =  x->x,  y->y,  z->z   (identity)
Rotation(-1, 3, 2)    =  x->-x, y->z,  z->y
Rotation(3, -1, -2)   =  x->z,  y->-x, z->-y
```

The sign encodes flipping; the magnitude encodes which original axis maps to
which new axis. To filter out reflections, the code computes parity:

```
parity = (number_of_axis_swaps + number_of_sign_flips) mod 2
```

A rotation has even parity; a reflection has odd. This is the same determinant
test from linear algebra (`det(R) = +1` for rotations, `-1` for reflections),
but computed combinatorially from the permutation structure.

```python
ROTATIONS = list(Rotation.all(mirrored=False))
assert len(ROTATIONS) == 24
```

### Why not rotation matrices?

You could represent each rotation as a 3x3 matrix and use matrix-vector
multiplication. It would work. But for axis-aligned rotations, a matrix is
mostly zeros — the structure is wasted. The permutation-plus-sign
representation reduces `apply()` to three array lookups and three
multiplications:

```python
def apply(self, vector):
    xyz = (vector.x, vector.y, vector.z)
    return Vector3(
        xyz[self.new_x_from_index] * self.new_x_sgn,
        xyz[self.new_y_from_index] * self.new_y_sgn,
        xyz[self.new_z_from_index] * self.new_z_sgn
    )
```

No matrix allocation, no dot products, no floating point. For a function
called thousands of times during matching, this matters.

---

## The Matching Problem

Here is the core challenge. Given two readings — say, 25 beacons each — we
need to determine:

1. **Which rotation** aligns reading B to reading A's coordinate system
2. **Which translation** shifts B's origin to overlap with A
3. **Whether** they overlap at all (at least 12 shared beacons)

### The naive approach

For each of the 24 rotations, rotate all of B's beacons. Then for each pair
`(a, b)` where `a` is from A and `b` is from rotated B, compute translation
`t = a - b` and check how many beacons in B, when shifted by `t`, land on
beacons in A.

```
24 rotations  x  25 beacons in A  x  25 beacons in B  =  15,000 candidates
```

Each candidate requires checking all 25 of B's beacons against A's beacon set.
That's 15,000 x 25 = 375,000 set lookups per scanner pair. With ~30 scanners
and O(n^2) pairs, we'd do roughly 375,000 x 450 ≈ 170 million lookups. Slow,
but not impossibly so.

The real cost, though, is that most of this work is wasted. The vast majority
of rotation-translation pairs don't lead anywhere. Can we filter earlier?

### The key insight: difference vectors

Consider two beacons `a1` and `a2` in reading A, and two beacons `b1` and `b2`
in reading B. If `a1` corresponds to `b1` and `a2` corresponds to `b2`, then:

```
a1 - a2 = R(b1 - b2)
```

where `R` is the rotation aligning B to A. In other words, **the vector between
two beacons is preserved under the correct rotation** (up to that rotation).
And crucially, translations cancel out — the difference vector doesn't depend
on where the scanner is.

This means: if we compute all pairwise difference vectors for both readings,
rotate B's differences by some candidate rotation `R`, and intersect the two
sets, the number of matches tells us how promising that rotation is — *before
we even consider translations*.

For 25 beacons, there are `C(25,2) = 300` difference vectors. If 12 beacons
overlap, their differences contribute `C(12,2) = 66` matching vectors. The
code uses this as an early rejection filter:

```python
for rotation in ROTATIONS:
    other_rotated = other.rotated(rotation)
    pairs_overlap = self.pairs.keys() & other_rotated.pairs.keys()
    if len(pairs_overlap) < min_pairs_overlaps:    # < 66
        continue
    # ... only then try translations
```

Dictionary key intersection in Python is O(min(n,m)), so this check is fast.
Most of the 24 rotations fail here instantly.

For the rotations that survive, the matching difference vectors directly
suggest candidate translations — if difference `d` appears in both readings,
the beacon pairs that produced `d` are likely correspondences, and each
correspondence implies a specific translation. The code tries these:

```python
translations = (
    (beacon_self - beacon_other)
    for diff in pairs_overlap
    for beacon_self, _ in self.pairs[diff]
    for beacon_other, _ in other_rotated.pairs[diff]
)
```

Then verifies each by checking full overlap count. The first translation that
produces >= 12 matches wins.

### Visualizing the algorithm

Consider a simplified 2D example with 4 beacons per reading:

```
    Reading A (global frame)        Reading B (local frame, rotated 90 CW)

        b                               c'
        |                               |
    a---+---c                       b'--+--d'
        |                               |
        d                               a'

    Beacons: a(0,2) b(1,3)         Beacons: a'(2,0) b'(1,1)
             c(2,2) d(1,1)                  c'(2,2) d'(3,1)
```

Step 1 — Compute difference vectors for A:

```
    b-a = (1,1)    c-a = (2,0)    d-a = (1,-1)
    c-b = (1,-1)   d-b = (0,-2)   d-c = (-1,-1)
```

Step 2 — Try rotation R = 90 degrees CW: `(x,y) -> (y,-x)`.
Apply R to B's beacons, get rotated differences, and intersect with A's.

Step 3 — Matching differences suggest translation candidates. Verify.

Step 4 — Found: rotation is 90 CW, translation is (0,0). Beacons merge.

---

## The Assembly: Building the Global Map

With pairwise matching solved, the global assembly is a graph problem. Each
scanner is a node. Two scanners share an edge if their readings overlap (>= 12
shared beacons). We need to find a spanning tree and accumulate transformations
along it.

The solution uses a greedy approach:

```python
@classmethod
def build(cls, readings):
    map_ = cls()
    unused_readings = list(readings)

    while unused_readings:
        for reading in unused_readings:
            scanner = map_.place_scanner(reading)
            if scanner is not None:
                unused_readings.remove(reading)
                break
        else:
            raise StopIteration("no more matches found")

    return map_
```

1. Place scanner 0 at the origin with identity rotation (our reference frame).
2. Try to match each unplaced reading against any already-placed reading.
3. When a match is found, the returned rotation + translation tells us the
   new scanner's position. Store the transformed reading in the map.
4. Repeat until all scanners are placed.

This is essentially BFS/DFS over the implicit overlap graph, discovering edges
on demand. It works because AoC guarantees the overlap graph is connected.

### Caching prevents redundant work

The matching function is expensive, and the outer loop re-attempts unplaced
readings each iteration. Without caching, placing scanner 25 might re-test it
against scanners 1-24 (all failing) before finding its match with scanner 0.

The `@lru_cache` on `rotated()` and `match()` eliminates this. Once we've
determined that reading X doesn't match reading Y under any rotation, we never
recompute it.

```python
@lru_cache(maxsize=10_000)
def match(self, other, min_overlaps=12):
    ...
```

### Part 2: a freebie

Once the map is built, every scanner's global position is known. Part 2 asks
for the largest Manhattan distance between any two scanners — a simple
`O(n^2)` loop over pairs:

```python
def most_distant_scanners(self):
    return maxk(
        itertools.combinations(self.scanners, 2),
        key=manhattan_distance
    )
```

The hard work was already done. This is a common AoC pattern: part 1 builds
the data structure, part 2 queries it.

---

## Complexity Analysis

Let `s` = number of scanners (~30), `b` = beacons per scanner (~25).

| Operation | Cost |
|-----------|------|
| Precompute difference vectors per reading | `O(b^2)` = 300 pairs |
| One rotation attempt (dict intersection) | `O(b^2)` |
| One match attempt (all 24 rotations) | `O(24 * b^2)` ~ 7,200 |
| Full build (worst case, each scanner tried against all placed) | `O(s^2 * 24 * b^2)` ~ 15M |
| With caching (each pair tested at most once) | `O(s^2 * 24 * b^2 / 2)` ~ 7.5M |

In practice, most rotations fail the `< 66 pairs` check in microseconds, so
the real runtime is dominated by the few rotations that pass. Total wall time
is typically 5-15 seconds in Python — hence the `tqdm` progress bar in the
solution.

---

## Alternative Approaches

### Rotation-invariant fingerprinting

Instead of trying all 24 rotations, compute a fingerprint that's
rotation-invariant. The *squared distance* between two beacons doesn't change
under rotation. Build a set of all pairwise squared distances per reading, and
intersect those sets. If enough match, the readings likely overlap.

This eliminates the factor-of-24 rotation search from the initial screening,
at the cost of needing a separate step to determine the actual rotation once
a match is confirmed. Several competitive solvers use this approach.

### RANSAC-style sampling

Pick a random pair of beacons from each reading. If they correspond, their
relationship determines the rotation and translation. Check how many other
beacons agree. Repeat with random samples until a good consensus is found.

This is the standard approach in computer vision (RANSAC = Random Sample
Consensus). It works well when the inlier ratio is high — and with 12/25
beacons overlapping (48%), it is.

### Canonical beacon ordering

Sort each reading's beacons by some rotation-invariant property (e.g.,
distance from centroid, number of neighbors within radius *r*). If two
readings share beacons, their sorted orders will partially align. This can
narrow down correspondence candidates before trying rotations.

---

## Real-World Connections

### Simultaneous Localization and Mapping (SLAM)

A robot exploring an unknown environment faces exactly this problem: it takes
sensor readings from unknown positions and must stitch them into a consistent
map. SLAM algorithms in autonomous vehicles, drones, and vacuum robots solve
a continuous version of this puzzle in real time.

### Protein structure alignment

Given two proteins with partially overlapping 3D structures, determine the
rotation and translation that best aligns them. The same difference-vector
fingerprinting trick (called "distance matrix comparison" in bioinformatics)
is used to find candidate alignments before refining with least-squares
fitting.

### Image stitching / panorama creation

When your phone creates a panorama, it matches feature points (the "beacons")
across overlapping photos (the "readings"), determines the transformation
between camera positions, and merges them into one image. The math is the same,
generalized from rigid 3D transforms to projective 2D transforms.

### Archaeology and 3D scanning

Reconstructing a broken artifact from fragments, or building a 3D model from
multiple laser scans taken at different positions. Each scan is a point cloud
in a local coordinate system. The assembly algorithm is a direct parallel —
find overlapping regions, determine transformations, merge.

---

## Exercises

1. **Warm-up.** The solution filters reflections using a parity argument. Prove
   algebraically that `det(R) = (-1)^(swaps + flips)` for axis-aligned
   transformations.

2. **Optimization.** Replace the 24-rotation search with squared-distance
   fingerprinting. How much faster is it on the example input? On the real
   input?

3. **Generalization.** What if rotations weren't restricted to 90-degree
   increments? Sketch an algorithm for arbitrary 3D rotations. (Hint: look up
   the Kabsch algorithm.)

4. **Scaling.** The greedy assembly tries unplaced readings against all placed
   readings. Design a smarter ordering using the distance-fingerprint graph
   to always try the most likely match first.

5. **Visualization.** Using the `common.canvas` module, render the 3D beacon
   map as a 2D projection. Can you spot the trench?

---

*Next: [2021, Day 22: Reactor Reboot](ch2021_day22_reactor_reboot.md) —
where we count lit cubes in overlapping 3D regions using inclusion-exclusion.*
