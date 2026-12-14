#!/usr/bin/env python3
"""Blank-slate fresh 3/4 redraw of oz-w05-fungi-inkcap-clump (32x16 px = 2x1 tiles).

Sculpture:
- 4 varied-size 3/4 bell-shaped pale-grey inkcap mushrooms arranged in an elliptical
  3/4 cluster on a foreshortened dark mossy soil mound:
  * 2 back mushrooms higher (B1 at y=2..10, B2 at y=3..11)
  * 2 foreground mushrooms overlapping lower (F1 at y=6..12, F2 at y=5..12 + base y=13..14)
- Each cap exhibits a sunlit top-left 3/4 dome plane, curved dark ink-dripping lower
  gill rim, chunky 3px stem, open top-left sel-out, 2-5px stepped material clusters
  (zero 1px orphan speckle), and a 2px grounded base contact shadow at y=13..14.
- 100% palette-locked to occult-zombie.json (zero #000000, binary alpha 0|255).
"""

from collections import deque
import json
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_PATH = (
    ROOT
    / "tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest/oz05_b15/pieces/oz-w05-fungi-inkcap-clump.png"
)

PAL = {
    # Pale-grey inkcap cap & deliquescing ink gill ramp
    "H": "#e3e8ed",  # cream[5] sunlit top-left 3/4 dome highlight
    "L": "#d1d7dd",  # cream[4] lit upper-left dome plane
    "M": "#b9bfc5",  # cream[3] mid pale-grey bell body
    "G": "#969da4",  # cream[2] cool grey right/lower bell slope
    "S": "#5a626b",  # ibushi[3] open top-left sel-out
    "D": "#414852",  # ibushi[2] shaded slate right contour
    "P": "#2a2c4a",  # kawara[1] deliquescing purple-slate ink margin
    "K": "#1e2835",  # ink[1] dark ink gill rim & overlap occlusion
    "I": "#0f1723",  # ink[0] dripping ink & upper grounded shadow
    # Chunky fibrous stems (3 value steps)
    "w": "#d7dbdf",  # kinari[4] lit left stem column
    "c": "#a4aab0",  # kinari[2] mid stem column
    "v": "#5c626a",  # kinari[0] shaded right stem column
    # Foreshortened cursed forest mossy soil mound
    "f": "#688674",  # moss[3] sunlit moss tuft
    "m": "#4a6458",  # moss[2] mid damp moss
    "n": "#32453f",  # moss[1] shaded dark moss & left mound sel-out
    "t": "#70605e",  # soil[3] lit damp soil clod
    "e": "#544545",  # soil[2] mid humus soil
    "u": "#3b2c32",  # soil[1] dark shaded forest soil
    "d": "#251d24",  # soil[0] deep earth base lip
    # Grounded base contact shadow
    "z": "#0e141e",  # kuro[0] deepest grounded contact shadow
}

GRID = [
    "................................",  # y=00
    "................................",  # y=01
    "..........SSMMM.................",  # y=02  B1 tall bell crown
    ".........SHHLLMGD...SSMMM.......",  # y=03  B1 upper dome, B2 conical crown
    "........SSHLLMMGD...SHHLGD......",  # y=04  B1 dome, B2 upper cone
    "........SMMMGGKKSSSSKKLLGDD.....",  # y=05  F2 crown overlaps B1 & B2
    ".....SSSSPPPIIISHHLLGDMMPPD.....",  # y=06  F1 crown overlaps B1; F2 dome
    "....SHHLGDPIIISSHLLMGDDPPII.....",  # y=07  F1 dome, B1 ink lip, F2 flare, B2 ink rim
    "....SHLLGDmwcvGGMMMMKKDPII......",  # y=08  F1 mid, moss, B1 3px stem, F2 skirt, B2 lip
    "....PPKKIImwcvPPPPKKKIIwcIff....",  # y=09  F1 ink rim, B1 stem, F2 ink rim, B2 2px stem+drip
    "...nfKKIImmwcvtKKIIIIIewcffmm...",  # y=10  mound back, F1 lip, B1 root, F2 lip, B2 stem
    "...nffwcmmmeettmmwcvIeewcmmmn...",  # y=11  mound mid, F1 2px stem, F2 3px stem+drip, B2 root
    "....mmwcuuueennmmwcvdduuuddnn...",  # y=12  mound front lip, F1 & F2 stem roots
    ".....ddIIIIIIIIIIIIIIIIIIdd.....",  # y=13  2px elliptical grounded base shadow (upper)
    "........zzzzzzzzzzzzzzzz........",  # y=14  2px elliptical grounded base shadow (lower)
    "................................",  # y=15
]


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_allowed_hexes() -> set[str]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed: set[str] = set()
    for colors in data["ramps"].values():
        for c in colors:
            allowed.add(c.lower())
    return allowed


def main() -> None:
    assert len(GRID) == 16, f"Expected 16 rows, got {len(GRID)}"
    for y, row in enumerate(GRID):
        assert len(row) == 32, f"Row {y} has length {len(row)}, expected 32"

    allowed = load_allowed_hexes()
    for token, hx in PAL.items():
        assert hx.lower() in allowed, f"Token {token} ({hx}) not in occult-zombie.json"
        assert hx.lower() != "#000000", "Pure black forbidden"

    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    for y, row in enumerate(GRID):
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = hex_to_rgba(PAL[ch])

    # Self-check: zero 1px isolated color speckles (every opaque pixel in >=2px 4-connected cluster)
    visited = set()
    singles = []
    for y in range(16):
        for x in range(32):
            c = px[x, y]
            if c[3] == 0 or (x, y) in visited:
                continue
            q = deque([(x, y)])
            visited.add((x, y))
            comp = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < 32 and 0 <= ny < 16 and (nx, ny) not in visited and px[nx, ny] == c:
                        visited.add((nx, ny))
                        q.append((nx, ny))
            if len(comp) == 1:
                singles.append((comp[0], GRID[comp[0][1]][comp[0][0]]))
    assert not singles, f"Found 1px isolated color clusters: {singles}"

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
