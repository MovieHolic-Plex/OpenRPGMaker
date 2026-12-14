#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art redraw of bd-eco-tree-sapling-bushy (32x32).

Sculpts a vibrant 32x32 3/4 bushy young woodland sapling with 3 distinct
overlapping serrated leaf-tuft sub-crowns (upper-left sunlit tuft lobe,
mid-right tuft lobe, lower-front overhang tuft) over a short flared 3/4 brown
stem with splayed root toes, mossy turf base, and 2px grounded contact shadow.
100% locked to palette_oak_ecosystem_24.json with stepped 2-5px clusters and
open top-left sel-out.
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
PALETTE_PATH = HERE.parent / "palette_oak_ecosystem_24.json"
OUT_PATH = HERE / "pieces" / "bd-eco-tree-sapling-bushy.png"

COLOR_MAP: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # Foliage & moss ramp (6 values, 45-deg top-left lit -> deep crevice/shadow)
    "L": (0x94, 0xB3, 0x53, 255),  # #94b353 sunlit olive-chartreuse leaf tuft
    "G": (0x58, 0x79, 0x37, 255),  # #587937 warm mid-light leaf green
    "M": (0x36, 0x63, 0x24, 255),  # #366324 rich mid-green core foliage
    "D": (0x25, 0x4D, 0x2C, 255),  # #254d2c cool deep forest shaded leaf
    "S": (0x13, 0x31, 0x20, 255),  # #133120 dark under-leaf crevice pocket
    "K": (0x07, 0x1D, 0x1B, 255),  # #071d1b bottom-right overhang & 2px shadow
    # Bark ramp (4 values, cylindrical 45-deg top-left bark shading)
    "H": (0x96, 0x70, 0x42, 255),  # #967042 sunlit left bark ridge & root flare
    "B": (0x70, 0x50, 0x2E, 255),  # #70502e warm mid-brown furrowed oak stem
    "W": (0x4C, 0x36, 0x20, 255),  # #4c3620 shaded right-center bark furrow
    "N": (0x2E, 0x20, 0x16, 255),  # #2e2016 dark right bark sel-out & under-branch
}

# Explicit 32x32 discrete stepped 2-5px leaf-tuft sculpture (zero ellipses/blobs)
GRID_32: tuple[str, ...] = (
    "................................",  # 00
    "................................",  # 01
    ".........LLL..GG................",  # 02 serrated upper-left lobe crest
    ".......LLLLLLGGGMM..............",  # 03 open sunlit top-left leaf tufts
    ".....LLLLGGLLGGGMDD.............",  # 04 cohesive sunlit tufts + jagged fingers
    ".....LLGGGMMGGGMMDSS............",  # 05 protruding upper-left leaf tip
    "......GGMMMMGGMMDDS..LLLGG......",  # 06 left notch + sky V-cleft + lobe B crest
    "....LLGGMMDDMMMDDDSSLLLGGMD.....",  # 07 mid-left tuft + inter-lobe crevice + lobe B
    "....GGGMMDDDMMDDDSSLLGGGMMDD....",  # 08 interlocking leaf clusters (non-concentric)
    ".....MMMDDSSSSDDSSSGGGMMMDSS....",  # 09 left notch + arched under-lobe crevice
    "......DDDSSLLSDDKKSGGMMMDDS.....",  # 10 serrated lobe C apex + right notch
    "....LLSSLLLLLSSSGGSSMMMDDDMM....",  # 11 lower-front lobe C sunlit crest emerges
    "...LLLLGLLLLGGLLGGMSSDDDMMMDD...",  # 12 left serrated wing + lobe C sunlit tufts
    "...LGGGGGMMGGGLGGMMDSSSDDDDSS...",  # 13 stepped value planes + lobe B right tuft
    "....GGMMMMDGGMMMGGDDSSDDDSSS....",  # 14 dual side notches + jagged leaf fingers
    ".....MMMDDDMMMDMMMDDKKSSDDDSS...",  # 15 lower-left notch + lobe B lower-right tuft
    "....MMDDDSSMMDDDMSSSKSSSDDSSS...",  # 16 lower-left jutting tuft + deep crevices
    "....DDDSSSDDDSSDDSSKKSSDDKKK....",  # 17 serrated lower leaf clusters & crevices
    ".....SSS.SSDDKKSSSKKSSSKK.......",  # 18 serrated bottom leaf tips & under-wing notch
    ".........KKSSKKSSKKWNKK.........",  # 19 front overhang apron + emerging right branch
    "...........KKWNKK.BWN...........",  # 20 serrated front tips + open V-fork gap
    ".............WN..BBW............",  # 21 clear open V-fork under front canopy
    ".............HBWNN..............",  # 22 45-deg cylindrical stem crotch merge
    ".............HBWN...............",  # 23 sleek young sapling stem (lit left ridge)
    ".............HHBN...............",  # 24 sunlit left bark cluster + diagonal grain
    "............HHBBWN..............",  # 25 graceful organic basal stem flare
    "........GGMMHBBWWNN.............",  # 26 sunlit mossy turf mound + root collar
    ".......GGMMHHWBBWWNNMM..........",  # 27 splayed 3/4 root toes + right moss sprout
    "......DDSSBBWWBBWWWNNDD.........",  # 28 grounded 3/4 root toes & shaded moss
    ".......SSKKKKKWWKKKKKKK.........",  # 29 center root lip + 2px contact shadow (row 1)
    ".........KKKKKKKKKKKKK..........",  # 30 tapered 2px grounded contact shadow (row 2)
    "................................",  # 31
)


def _validate_palette_lock() -> None:
    pal_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed = {
        (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
        for h in pal_data["colors"]
    }
    for key, (r, g, b, a) in COLOR_MAP.items():
        if a == 0:
            continue
        if (r, g, b) not in allowed:
            raise ValueError(f"Color {key!r} #{r:02x}{g:02x}{b:02x} not in {PALETTE_PATH.name}")


def _check_no_1px_noise(grid: tuple[str, ...]) -> list[tuple[int, int, str]]:
    h = len(grid)
    w = len(grid[0])
    visited = [[False] * w for _ in range(h)]
    singletons: list[tuple[int, int, str]] = []
    for y in range(h):
        for x in range(w):
            ch = grid[y][x]
            if ch == "." or visited[y][x]:
                continue
            q: deque[tuple[int, int]] = deque([(x, y)])
            visited[y][x] = True
            comp: list[tuple[int, int]] = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx] and grid[ny][nx] == ch:
                        visited[ny][nx] = True
                        q.append((nx, ny))
            if len(comp) == 1:
                singletons.append((comp[0][0], comp[0][1], ch))
    return singletons


def build() -> Path:
    _validate_palette_lock()
    if len(GRID_32) != 32:
        raise ValueError(f"Expected 32 rows, got {len(GRID_32)}")
    for idx, row in enumerate(GRID_32):
        if len(row) != 32:
            raise ValueError(f"Row {idx} has length {len(row)}, expected 32")

    singletons = _check_no_1px_noise(GRID_32)
    if singletons:
        raise ValueError(f"Found 1px isolated noise clusters: {singletons}")

    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(GRID_32):
        for x, ch in enumerate(row):
            px[x, y] = COLOR_MAP[ch]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} (32x32, 0 isolated 1px clusters)")
    return OUT_PATH


if __name__ == "__main__":
    build()
