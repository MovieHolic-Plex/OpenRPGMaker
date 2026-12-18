#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art redraw of wf-w03-water-fairy-spring (48x48).

Sculpts a lush 3/4 mossy tiered stone fairy spring pool locked 100% to fable-city.json:
- Upper-back stepped 3/4 mossy boulder ledge (y=03..18) with clear sunlit stone top
  planes, an upper spring catch-pool, and a carved concave stone channel/lip.
- Tapered, arching 3/4 spring cascade (6px carved lip -> 4px arched waist -> 8-10px
  foamy plunge) feeding a curved 3/4 elliptical white-cyan splash ripple ring (zero
  rigid vertical pipe bar).
- Wide 3/4 elliptical crystal azure-cyan rock basin (25px wide x 14px tall, y=17..31)
  with deep teal shaded north bank under rim overhang, brighter cyan-aqua center, and
  staggered floating pink/white blossom petals.
- Chunky beveled 3/4 stone rim boulders with sunlit top planes, tall front stone faces,
  velvety moss pads, forest fern tufts, open top-left sel-out, and 2px base shadow.
"""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT_PNG = HERE / "pieces" / "wf-w03-water-fairy-spring.png"
PALETTE_JSON = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "harness/object-gen-v2/palettes/fable-city.json"
)

# 100% locked to fable-city.json hex values (zero #000000).
PAL: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # Grounded shadow & deep crevice ink
    "k": (0x1A, 0x12, 0x26, 255),  # ink[0] #1a1226
    "d": (0x2B, 0x20, 0x3F, 255),  # stone[0] / ink[1] #2b203f
    # Stone ramp
    "s": (0x4A, 0x3A, 0x52, 255),  # stone[1] #4a3a52
    "S": (0x6D, 0x63, 0x63, 255),  # stone[2] #6d6363
    "r": (0x92, 0x84, 0x84, 255),  # stone[3] #928484
    "R": (0xAA, 0x9A, 0x94, 255),  # stone[4] #aa9a94
    "L": (0xC4, 0xB8, 0xAC, 255),  # stone[5] #c4b8ac
    "H": (0xDC, 0xD4, 0xC4, 255),  # stone[6] #dcd4c4
    # Moss ramp
    "n": (0x23, 0x2A, 0x1C, 255),  # moss[0] #232a1c
    "m": (0x3A, 0x45, 0x26, 255),  # moss[1] #3a4526
    "M": (0x56, 0x64, 0x32, 255),  # moss[2] #566432
    "g": (0x76, 0x86, 0x44, 255),  # moss[3] #768644
    "G": (0x98, 0xA8, 0x5E, 255),  # moss[4] #98a85e
    "Y": (0xBC, 0xC8, 0x84, 255),  # moss[5] #bcc884
    # Fern foliage ramp
    "e": (0x0E, 0x20, 0x24, 255),  # foliage[0] #0e2024
    "f": (0x16, 0x34, 0x28, 255),  # foliage[1] #163428
    "F": (0x20, 0x4C, 0x2C, 255),  # foliage[2] #204c2c
    "v": (0x2F, 0x6A, 0x36, 255),  # foliage[3] #2f6a36
    "V": (0x4B, 0x8C, 0x3C, 255),  # foliage[4] #4b8c3c
    "J": (0x73, 0xB8, 0x3E, 255),  # foliage[5] #73b83e
    "A": (0xA4, 0xD4, 0x68, 255),  # foliage[6] #a4d468
    # Crystal spring water & cascade (teal + glass + coolwhite)
    "u": (0x0C, 0x2A, 0x34, 255),  # teal[0] #0c2a34
    "U": (0x14, 0x4A, 0x50, 255),  # teal[1] #144a50
    "b": (0x22, 0x48, 0x68, 255),  # glass[2] #224868
    "t": (0x20, 0x70, 0x6C, 255),  # teal[2] #20706c
    "B": (0x34, 0x6A, 0x86, 255),  # glass[3] #346a86
    "T": (0x3C, 0x98, 0x88, 255),  # teal[3] #3c9888
    "c": (0x54, 0x90, 0xA8, 255),  # glass[4] #5490a8
    "q": (0x6C, 0xBC, 0xA0, 255),  # teal[4] #6cbca0
    "C": (0x86, 0xB8, 0xC8, 255),  # glass[5] #86b8c8
    "Q": (0xA4, 0xDC, 0xC0, 255),  # teal[5] #a4dcc0
    "W": (0xC4, 0xE0, 0xE4, 255),  # glass[6] #c4e0e4
    "Z": (0xEE, 0xF2, 0xF2, 255),  # coolwhite[5] #eef2f2
    # Blossom petals & sanctuary buds (pink)
    "p": (0xC4, 0x70, 0x88, 255),  # pink[3] #c47088
    "P": (0xE0, 0x9A, 0xA8, 255),  # pink[4] #e09aa8
    "I": (0xF4, 0xC8, 0xCC, 255),  # pink[5] #f4c8cc
}

# 48x48 hand-sculpted 3/4 pixel grid (zero 1px noise speckles).
#         0         1         2         3         4
#         012345678901234567890123456789012345678901234567
GRID: list[str] = [
    "................................................",  # 00
    "................................................",  # 01
    "................................................",  # 02
    "............MMGGYYGG............................",  # 03
    "..........MMGGYYGGGssHHHLLRR....................",  # 04
    ".........MggGGggMMHHHLLLRRRRssMMGGmm............",  # 05
    "........MMgGGGMMHHLLLLssddddsGGGGggmm...........",  # 06
    "........mmMMMMHHLLLLRsddUUUUdsHLLLggmm..........",  # 07
    "........ssHHLLHHLLLRsdUUttTTdsHLLLLggm..........",  # 08
    ".......ssHHHLLLLHHHssdUttTccdsHRLLLLgMm.........",  # 09
    ".......sHHLLLLRRHLLsddttccCCBLRRLLLLgMm..JJVV...",  # 10
    "......FFsrrrrSSSrLLsdcWWZZCCBLRRRRRRSmd.JJVVvv..",  # 11
    "....AAJJvrrrrSSSSrrsdcWWZZWCBSRRRRSSSdFFVVvvff..",  # 12
    "..AAJJVVvFFSSSSSSrrsddWWZWCBdSSSSSSssdFFVVvvff..",  # 13
    "..AJJVVvvFFIIPPSSrrsdddCCWcdsSSSSsssddfFvvffee..",  # 14
    "..FFVVvvff..PPppsSSsddSSWccdsSSSsssddffFFffee...",  # 15
    "...FFvvff.sHHLLssSSsddCZZWBBdSSsssddsHHLLffee...",  # 16
    "....ffff.sHHHLLssdddduCCZWWCCBBdddssHHLLLRfe....",  # 17
    "........sHHLLLRsdduuuccCZZWZZWCbbuusRLLLLRs.....",  # 18
    ".......sHHLLLRsdUUUttccCWWZZWWCcctUUsRLLLLRs....",  # 19
    "......sHHLLRRsdUUtTTWWccqqQQqqccWWtUUsRGGGgRs...",  # 20
    ".....sHHLYYGGsdUtTTCCWqqQQQQQQqqWCCTtUsGGGgSsd..",  # 21
    "....sHHLYYGGGsdUtTTCccCCWWWWWWCCccCTtUsGggmSsd..",  # 22
    "...sHHLLYGGggsdubtTTccqqQQQQQQqqccTTtbusggmmSsd.",  # 23
    "...sHLLLggMMMsdubtTCCccqqQQQQqqccCCTtbusmmSSssd.",  # 24
    "...sHLLLgMMSSsdubtTTccqqQQccIIccccTTtbusSSSSssd.",  # 25
    "...sLLLRRSSSSsdUbtTTTccCCCCccPPccTTTtbUsSSSssdd.",  # 26
    "...srrRRRSSSSsdUbbtTTIIcccccqqccTTTTbbUsSSssdd..",  # 27
    "...srrrrSSSSssdsHLRbtTPPPcccccTTTTtbbLRsssdd....",  # 28
    "....ssrrSSSssdsHHLRbbtTTTTTTTTTTTtbbLLLRssd.....",  # 29
    "....ddssSSssdsHHLYYGbbttttPPttttbbLLGGGgssd.....",  # 30
    "....kkddsssdsHHLYYGGGRRttttppptRRLGGGggMssd.....",  # 31
    ".....kkddddsHHLLYGGggRRHHHHHHHHHHRLLggMMMmssd...",  # 32
    ".......AAJJsHLLLggMMMRRHLLLLLLLLRRRRgMMMmmSsd...",  # 33
    ".....AAJVVvffsLLRRRRRssLLLLLLLLRRRRggMMmmSSssJJ.",  # 34
    "....AAJVVvvffsrrRRRRssdrrrrrrSSSSSSgMMmmSSSssJV.",  # 35
    "....FFVVvvIIprrrSSSSssdrrrrrrSSSSSSmmSSSSssddVV.",  # 36
    ".....FFvvfPPprrSSSSssddSSrrrrSSSSSSsSSSSssddfvv.",  # 37
    "......ffffssrrrSSSssddSSSSrrSSSSsssSSSssddffvv..",  # 38
    ".......kkddssssSSSSssddSSSSSSSSssssddsssddffee..",  # 39
    "........kkkddddssssddddssssSSSSssssdddddddffe...",  # 40
    "..........kkkkkddddddddddddssssssssddddkkkkkk...",  # 41
    ".............kkkkkkkkkkkkddddddddkkkkkkkk.......",  # 42
    "..................kkkkkkkkkkkkkkkkkk............",  # 43
    "................................................",  # 44
    "................................................",  # 45
    "................................................",  # 46
    "................................................",  # 47
]


def load_allowed_palette() -> set[tuple[int, int, int]]:
    data = json.loads(PALETTE_JSON.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int]] = set()
    for hex_list in data["ramps"].values():
        for h in hex_list:
            h = h.lstrip("#")
            allowed.add((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))
    return allowed


def check_8conn_singles(img: Image.Image) -> list[tuple[int, int, str]]:
    """Return any 8-connected single-pixel (size == 1) opaque color speckles."""
    w, h = img.size
    px = img.load()
    visited = [[False] * w for _ in range(h)]
    singles: list[tuple[int, int, str]] = []
    dirs = [
        (-1, -1), (0, -1), (1, -1),
        (-1, 0),           (1, 0),
        (-1, 1),  (0, 1),  (1, 1),
    ]
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if c[3] == 0 or visited[y][x]:
                continue
            comp: list[tuple[int, int]] = []
            q: deque[tuple[int, int]] = deque([(x, y)])
            visited[y][x] = True
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in dirs:
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                        if px[nx, ny] == c:
                            visited[ny][nx] = True
                            q.append((nx, ny))
            if len(comp) == 1:
                singles.append((x, y, f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"))
    return singles


def main() -> None:
    assert len(GRID) == 48, f"Expected 48 rows, got {len(GRID)}"
    allowed = load_allowed_palette()
    for sym, rgba in PAL.items():
        if sym == ".":
            continue
        rgb = rgba[:3]
        assert rgb != (0, 0, 0), f"Pure black forbidden: {sym}"
        assert rgb in allowed, f"Color {rgb} for '{sym}' not in fable-city.json"

    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        assert len(row) == 48, f"Row {y} has length {len(row)}, expected 48"
        for x, ch in enumerate(row):
            assert ch in PAL, f"Unknown symbol '{ch}' at ({x}, {y})"
            px[x, y] = PAL[ch]

    singles = check_8conn_singles(img)
    assert not singles, f"Found 8-connected 1px speckles: {singles}"
    print("[OK] Zero 8-connected 1px noise speckles (100% clusters >= 2px)!")

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PNG)
    print(f"Wrote {OUT_PNG} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
