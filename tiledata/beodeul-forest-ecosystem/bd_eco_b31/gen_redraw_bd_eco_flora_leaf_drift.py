#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art generator for bd-eco-flora-leaf-drift (32x16).

Sculpts a walkable (decal=True) sweeping crescent-shaped 3/4 drift of overlapping
flat, pointed/lobed fallen autumn oak leaves (5-8px long shingle-layered flat blades
across x=02..29, y=03..14) using locked warm autumn wood/amber tones from
palette_oak_ecosystem_24.json.
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent / "pieces" / "bd-eco-flora-leaf-drift.png"
)

# 100% locked to palette_oak_ecosystem_24.json warm autumn amber / ochre / umber ramp:
PALETTE: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),             # Transparent background (binary alpha 0)
    "L": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c — sunlit pale-amber top leaf planes
    "M": (0xA2, 0x5A, 0x30, 255),  # #a25a30 — warm ochre-brown mid leaf planes & tips
    "W": (0x70, 0x50, 0x2E, 255),  # #70502e — warm oak-brown petioles & tucked bases
    "D": (0x4C, 0x36, 0x20, 255),  # #4c3620 — dark umber 1px under-leaf overlap edges
}

# 32x16 grid (x=00..31, y=00..15): cohesive sweeping 3/4 crescent drift of 7 jagged,
# pointed/lobed 7-8px flat fallen oak leaves shingled from top-left to bottom-right
# across x=02..29, y=03..14. Every leaf tapers to sharp 1px horizontal tips with
# stepped 2-5px clusters, open top-left sel-out, and crisp 1px overlap shadow lines.
GRID_32X16: tuple[str, ...] = (
    # 01234567890123456789012345678901
    "................................",  # y=00
    "................................",  # y=01
    "................................",  # y=02
    "....LLL.........................",  # y=03  Leaf 1 open sunlit upper oak lobe (x=4..6)
    "..LLLLMMM.......................",  # y=04  Leaf 1 sharp left tip (x=2) + flat sunlit blade
    "....MMMDDD..LL..................",  # y=05  Leaf 1 1px crease + Leaf 3 sunlit crest
    "...LLLLMMWWLLLLMM.........LL....",  # y=06  Leaf 2 blade + Leaf 3 blade + Leaf 8 upper lobe
    "..LLLMMMMWWWLLMMMM.....LLLLLMM..",  # y=07  Leaf 2/3 sharp tips + Leaf 8 sharp tip (x=29)
    "....LLMMMMWWWDDDD....WWLLLMMM...",  # y=08  Leaf 2 lower fold + Leaf 3 crease + Leaf 8 fold
    "......DDDLLLLMMMWWLLLLMMMDD.....",  # y=09  Leaf 2 crease + Leaf 4/7 flat blades + 1px tuck
    ".......LLLLMMMMWWWWLLLMMMMM.....",  # y=10  Leaf 4 sharp left tip + Leaf 7 sharp tip (x=26)
    ".........MMMDDDLLLMMDDDDD.......",  # y=11  Leaf 4 crease + Leaf 6 crest + Leaf 7 1px tuck
    ".............LLLLLMMMMM.........",  # y=12  Leaf 6 10px->8px flat blade -> sharp tip (x=22)
    "...............MMMMDDD..........",  # y=13  Leaf 6 stepped lower ochre lobe + 1px rim
    "................DDD.............",  # y=14  Leaf 6 flush 1px underside at crescent apex
    "................................",  # y=15
)


def _audit_craft(grid: tuple[str, ...]) -> None:
    if len(grid) != 16 or any(len(row) != 32 for row in grid):
        raise ValueError("Grid must be strictly 32x16")

    # 1. Verify zero 1px 4-connected color singletons (zero 1px hash noise/flecks)
    visited: set[tuple[int, int]] = set()
    for y in range(16):
        for x in range(32):
            ch = grid[y][x]
            if ch == "." or (x, y) in visited:
                continue
            comp: list[tuple[int, int]] = []
            q: deque[tuple[int, int]] = deque([(x, y)])
            visited.add((x, y))
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < 32 and 0 <= ny < 16 and (nx, ny) not in visited:
                        if grid[ny][nx] == ch:
                            visited.add((nx, ny))
                            q.append((nx, ny))
            if len(comp) < 2:
                raise AssertionError(
                    f"1px isolated singleton of {ch!r} at {comp[0]} (forbidden)"
                )

    # 2. Verify zero enclosed transparent pinholes (all '.' reach border via 4-neighbors)
    ext: set[tuple[int, int]] = set()
    q_bg: deque[tuple[int, int]] = deque()
    for y in range(16):
        for x in range(32):
            if (x in (0, 31) or y in (0, 15)) and grid[y][x] == ".":
                ext.add((x, y))
                q_bg.append((x, y))
    while q_bg:
        cx, cy = q_bg.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < 32 and 0 <= ny < 16 and (nx, ny) not in ext:
                if grid[ny][nx] == ".":
                    ext.add((nx, ny))
                    q_bg.append((nx, ny))
    for y in range(16):
        for x in range(32):
            if grid[y][x] == "." and (x, y) not in ext:
                raise AssertionError(f"Enclosed transparent pinhole at ({x}, {y})")


def build_sprite() -> Image.Image:
    _audit_craft(GRID_32X16)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID_32X16):
        for x, ch in enumerate(row):
            px[x, y] = PALETTE[ch]
    return img


def main() -> None:
    img = build_sprite()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
