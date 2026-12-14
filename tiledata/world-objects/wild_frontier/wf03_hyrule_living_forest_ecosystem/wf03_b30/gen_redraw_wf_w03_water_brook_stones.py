#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art redraw of wf-w03-water-brook-stones (32x32 px).

Sculpts a cohesive diagonal 3/4 shallow brook stream-water ribbon/pool cradling
3 staggered chunky beveled mossy river stepping-stones:
- Smooth 3-step azure/teal water surface (zero noisy broken white foam rings)
- 3 staggered river stepping-stones, each with a broad flat sunlit warm-grey/mossy
  3/4 top plane and a distinct 3-4px dark wet vertical front-right side face
- Only 2 clean 3px pale-cyan upstream left water glint arcs
- 100% locked to fable-city.json palette, binary alpha, zero #000000, zero 1px noise
"""

from collections import deque
from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent
    / "pieces"
    / "wf-w03-water-brook-stones.png"
)

# 100% locked to harness/object-gen-v2/palettes/fable-city.json
PALETTE: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # glass ramp (shallow brook water & submerged stone base)
    "d": (0x16, 0x2A, 0x4A, 255),  # #162a4a submerged stone base / lower-right bank
    "w": (0x22, 0x48, 0x68, 255),  # #224868 deeper outer brook water
    "m": (0x34, 0x6A, 0x86, 255),  # #346a86 mid azure-teal stream body
    "s": (0x54, 0x90, 0xA8, 255),  # #5490a8 smooth shallow sunlit flow ribbon
    "g": (0x86, 0xB8, 0xC8, 255),  # #86b8c8 clean pale-cyan upstream water glint arc
    # concrete ramp (warm-grey sunlit top -> cool dark wet vertical side face)
    "K": (0x3A, 0x34, 0x52, 255),  # #3a3452 wet vertical right-side shadow wall
    "D": (0x54, 0x4C, 0x68, 255),  # #544c68 dark wet vertical front stone wall
    "V": (0x70, 0x6A, 0x80, 255),  # #706a80 lit left facet of wet vertical front wall
    "M": (0x90, 0x8A, 0x94, 255),  # #908a94 3/4 top plane mid-tone grain / bevel lip
    "L": (0xB0, 0xAA, 0xA6, 255),  # #b0aaa6 broad flat sunlit warm-grey 3/4 top plane
    "H": (0xCD, 0xC8, 0xBA, 255),  # #cdc8ba sunlit top-left bevel highlight cluster
    # moss ramp (river stone moss patches in 2-5px clusters)
    "z": (0x3A, 0x45, 0x26, 255),  # #3a4526 dark wet moss shoulder tuck
    "y": (0x56, 0x64, 0x32, 255),  # #566432 mid olive moss cluster
    "x": (0x76, 0x86, 0x44, 255),  # #768644 sunlit moss top cluster
}

# 32x32 pixel grid — cohesive natural brook ribbon + 3 staggered 3/4 stepping-stones
GRID: list[str] = [
    "................................",  # 00
    "................wwwwwwwwww......",  # 01
    ".............wwwwmmmmmmmmwww....",  # 02
    "...........wwwmmmmHHHLLLLmmww...",  # 03  Stone 1 top row 1 (y=3..7 = 5px flat top)
    "..........wwmmmsssHHHHLLLxxmmw..",  # 04  Stone 1 top row 2 + moss shoulder
    ".........wwmmsggssHHLLMMLLyyww..",  # 05  Stone 1 top row 3 + upstream glint arc
    ".........wwmmssgssLLLLMMMMyyzw..",  # 06  Stone 1 top row 4 + surface grain cluster
    "........wwmmssssssLLMMMMMMDzzww.",  # 07  Stone 1 top row 5 (front lip)
    ".......wwmmsssssssVVVDDDDDDKKww.",  # 08  Stone 1 wet vertical wall row 1 (y=8..10 = 3px)
    ".......wwmmssssmmmmVVDDDDDDKKww.",  # 09  Stone 1 wet vertical wall row 2
    "......wwmmssssmmmmmmmDDDDDKKwwd.",  # 10  Stone 1 wet vertical wall row 3
    ".....wwmmsssssmmmmmmdddddddmmwd.",  # 11  Clean stream channel + S1 submerged base
    "....wwmmssssxxHHHLLLLmmmmmmmwwd.",  # 12  Stone 2 top row 1 (y=12..16 = 5px, staggered right)
    "....wwmmsssxxyyHHHLLLLLMsssswwd.",  # 13  Stone 2 top row 2
    "...wwmmsssgzyyyHHLLMMLLMMssswwd.",  # 14  Stone 2 top row 3 + upstream glint arc + facet
    "...wwmmssggzzLLLLLLMMMLLKssswwd.",  # 15  Stone 2 top row 4
    "..wwmmsssssssLLLLMMMMMDDKKsswwd.",  # 16  Stone 2 top row 5 (front bevel + right wall)
    "..wwmmsssssssVVVVDDDDDDDKKsmwwd.",  # 17  Stone 2 wet vertical wall row 1 (y=17..20 = 4px)
    "..wmmssssmmmmVVVDDDDDDDDKKsmwwd.",  # 18  Stone 2 wet vertical wall row 2
    ".wwmmsssmmmmmmVVDDDDDDDKKKmmwwd.",  # 19  Stone 2 wet vertical wall row 3
    ".wwmmssHHHLLmmmDDDDDDDKKKmmmwdd.",  # 20  Stone 3 top row 1 (y=20..24 = 5px) + S2 wall row 4
    ".wmmssHHHHLLLmmmddddddddmmmwwd..",  # 21  Stone 3 top row 2 + S2 submerged base
    ".wmmmHHLLLLMMxxmmmmmmssssmmwwd..",  # 22  Stone 3 top row 3 + moss shoulder
    ".wmmmLLLLMMLLxyymmmmmssssmmwwd..",  # 23  Stone 3 top row 4 + surface grain cluster
    ".wwmmLLLLMMMMMyzzmmmssssmmmwdd..",  # 24  Stone 3 top row 5 (front lip)
    "..wmmmVVVDDDDDKKzmmmsssmmmwwd...",  # 25  Stone 3 wet vertical wall row 1 (y=25..28 = 4px)
    "..wwmmVVVDDDDDKKmmmmssmmmmwdd...",  # 26  Stone 3 wet vertical wall row 2
    "...wwmmVVDDDDKKmmmmmmmmmmwwd....",  # 27  Stone 3 wet vertical wall row 3
    "....wwmmDDDDDKKmmmmmmmmmwwdd....",  # 28  Stone 3 wet vertical wall row 4
    ".....wwmmddddddmmmmmmmwwwdd.....",  # 29  Stone 3 submerged base shading
    ".......wwwwwwwwwwwwwwwwddd......",  # 30  Lower-left brook bank edge
    "................................",  # 31
]


def check_clusters(grid: list[str]) -> list[tuple[str, int, int]]:
    """Return any 4-connected opaque color cluster of size == 1 (must be empty)."""
    h, w = len(grid), len(grid[0])
    visited = [[False] * w for _ in range(h)]
    singletons: list[tuple[str, int, int]] = []
    for y in range(h):
        for x in range(w):
            ch = grid[y][x]
            if ch == "." or visited[y][x]:
                continue
            q = deque([(x, y)])
            visited[y][x] = True
            cells = []
            while q:
                cx, cy = q.popleft()
                cells.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx] and grid[ny][nx] == ch:
                        visited[ny][nx] = True
                        q.append((nx, ny))
            if len(cells) == 1:
                singletons.append((ch, cells[0][0], cells[0][1]))
    return singletons


def main() -> None:
    assert len(GRID) == 32, f"Expected 32 rows, got {len(GRID)}"
    for idx, row in enumerate(GRID):
        assert len(row) == 32, f"Row {idx} length {len(row)} != 32"

    singletons = check_clusters(GRID)
    if singletons:
        raise ValueError(f"Found 1px isolated clusters (forbidden): {singletons}")

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        for x, ch in enumerate(row):
            px[x, y] = PALETTE[ch]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} (32x32, 0 singletons, {len(PALETTE) - 1} locked colors)")


if __name__ == "__main__":
    main()
