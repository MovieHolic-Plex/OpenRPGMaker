#!/usr/bin/env python3
"""Blank-slate fresh 16x16 redraw for wf-w03-fauna-acorn-cache.

3 bold, oversized chunky acorns (dark chestnut brown caps + bright warm
golden-amber nut bodies lit from 45-deg top-left) nestled inside a low
U-shaped 3/4 mossy slate rock pocket with a clean 2px grounded base shadow.
100% locked to fable-city.json with zero 1px isolated clusters.
"""

from collections import deque
from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent
    / "pieces"
    / "wf-w03-fauna-acorn-cache.png"
)

# Locked hex colors from harness/object-gen-v2/palettes/fable-city.json
PAL = {
    ".": (0, 0, 0, 0),
    # Acorn caps (wood ramp — 3 distinct steps)
    "C3": (0x7E, 0x55, 0x36, 255),  # #7e5536 wood[4] top-left lit cap bevel
    "C2": (0x63, 0x3F, 0x2E, 255),  # #633f2e wood[3] mid chestnut cap
    "C1": (0x33, 0x20, 0x2A, 255),  # #33202a wood[1] dark brown cap rim/shadow
    # Acorn nut bodies (orange ramp — 4 distinct steps)
    "A3": (0xF6, 0xCC, 0x7C, 255),  # #f6cc7c orange[5] bright golden-cream highlight
    "A2": (0xE8, 0xA4, 0x48, 255),  # #e8a448 orange[4] warm golden-amber body
    "A1": (0xD0, 0x7A, 0x2C, 255),  # #d07a2c orange[3] rich amber mid-shade
    "A0": (0x78, 0x34, 0x20, 255),  # #783420 orange[1] deep russet core/separation shadow
    # Forest green moss rim (foliage ramp — 4 distinct steps)
    "M3": (0x73, 0xB8, 0x3E, 255),  # #73b83e foliage[5] top-left lit moss highlight
    "M2": (0x4B, 0x8C, 0x3C, 255),  # #4b8c3c foliage[4] lush moss mid
    "M1": (0x2F, 0x6A, 0x36, 255),  # #2f6a36 foliage[3] moss shade
    "M0": (0x16, 0x34, 0x28, 255),  # #163428 foliage[1] deep moss underside lip
    # Beveled 3/4 slate stone U-pocket (kuro ramp — 4 distinct steps)
    "S3": (0x72, 0x76, 0x85, 255),  # #727685 kuro[5] top-lit stone bevel
    "S2": (0x57, 0x5A, 0x6C, 255),  # #575a6c kuro[4] upper stone face
    "S1": (0x41, 0x42, 0x57, 255),  # #414257 kuro[3] lower stone face
    "S0": (0x20, 0x1E, 0x30, 255),  # #201e30 kuro[1] dark slate lower lip
    # Grounded 2px contact shadow (ink[0])
    "SH": (0x1A, 0x12, 0x26, 255),  # #1a1226 ink[0]
}

GRID = [
    # 00   01   02   03   04   05   06   07   08   09   10   11   12   13   14   15
    [".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],  # y00
    [".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],  # y01
    [".", ".", ".", ".", ".", ".", "C3", "C2", "C2", ".", ".", ".", ".", ".", ".", "."],  # y02
    [".", ".", ".", ".", ".", "C3", "C3", "C2", "C1", "C1", ".", ".", ".", ".", ".", "."],  # y03
    [".", ".", ".", ".", ".", "A3", "A2", "A2", "A1", "A1", ".", ".", ".", ".", ".", "."],  # y04
    [".", ".", ".", ".", ".", "A3", "A2", "A1", "A1", "C3", "C2", "C2", ".", ".", ".", "."],  # y05
    [".", ".", ".", ".", "C3", "C2", "C1", "A1", "C3", "C3", "C2", "C1", "C1", "M2", ".", "."],  # y06
    [".", ".", "M3", "C3", "C3", "C2", "C1", "C1", "A3", "A3", "A2", "A1", "A0", "M2", "M2", "."],  # y07
    [".", "M3", "M3", "A3", "A3", "A2", "A1", "A0", "A3", "A2", "A2", "A1", "A0", "M0", "M0", "."],  # y08
    [".", "M2", "M2", "A3", "A2", "A2", "A1", "A0", "A2", "A2", "A1", "A0", "A0", "S3", "S2", "."],  # y09
    [".", "M1", "M1", "A2", "A2", "A1", "A0", "A0", "S3", "A1", "A1", "A0", "S3", "S3", "S2", "."],  # y10
    [".", ".", "S3", "S3", "A1", "A1", "A0", "S3", "S3", "S3", "S2", "S2", "S1", "S1", ".", "."],  # y11
    [".", ".", "S2", "S2", "S2", "S2", "S1", "S1", "S1", "S1", "S0", "S0", "S0", "S0", ".", "."],  # y12
    [".", ".", "SH", "SH", "SH", "SH", "SH", "SH", "SH", "SH", "SH", "SH", "SH", "SH", ".", "."],  # y13
    [".", ".", ".", "SH", "SH", "SH", "SH", "SH", "SH", "SH", "SH", "SH", "SH", ".", ".", "."],  # y14
    [".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],  # y15
]


def assert_no_1px_clusters(grid: list[list[str]]) -> None:
    h = len(grid)
    w = len(grid[0])
    seen = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            tok = grid[y][x]
            if tok == "." or seen[y][x]:
                continue
            q = deque([(x, y)])
            seen[y][x] = True
            comp = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and grid[ny][nx] == tok:
                        seen[ny][nx] = True
                        q.append((nx, ny))
            if len(comp) < 2:
                raise AssertionError(f"1px isolated cluster for {tok} at {comp}")


def main() -> None:
    assert len(GRID) == 16 and all(len(row) == 16 for row in GRID)
    assert_no_1px_clusters(GRID)

    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        for x, tok in enumerate(row):
            px[x, y] = PAL[tok]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
