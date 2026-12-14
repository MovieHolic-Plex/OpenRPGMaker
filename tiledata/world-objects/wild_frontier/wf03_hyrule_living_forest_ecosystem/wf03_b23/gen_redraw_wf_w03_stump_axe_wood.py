#!/usr/bin/env python3
"""Blank-slate fresh redraw of wf-w03-stump-axe-wood (16x16 px = 1x1 tile).

Sculpts a compact 3/4 cut oak stump locked 100% to fable-city.json:
- Zero mushroom overhang: top cut oval (x=04..12 at y=03..08) flares smoothly
  wider down the fluted bark cylinder (x=03..13 at y=09..10) into root toes
  (x=02..14 at y=11..13).
- Sunlit warm-cream/tan 3/4 horizontal cut-wood top plane with subtle heartwood
  center and crisp 1px dark brown rim bevel at y=08.
- Lit left bark, shaded right bark, tiny green moss cushion on bottom-left root
  (x=02..05, y=11..13), open top-left sel-out, and 2px grounded base shadow
  at y=13..14.
"""

from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent / "pieces" / "wf-w03-stump-axe-wood.png"
)

# All hex colors locked strictly to harness/object-gen-v2/palettes/fable-city.json
PAL = {
    ".": (0, 0, 0, 0),
    # Cut-wood top plane (cream & cedar ramps)
    "H": (0xF2, 0xE8, 0xC4, 255),  # #f2e8c4 cream[5] sunlit top highlight
    "C": (0xE4, 0xD6, 0xA8, 255),  # #e4d6a8 cream[4] warm cream cut wood
    "T": (0xD2, 0xAC, 0x78, 255),  # #d2ac78 cedar[5] warm tan wood ring
    "A": (0xB8, 0x8E, 0x5C, 255),  # #b88e5c cedar[4] subtle heartwood core
    # Oak bark cylinder & flared root toes (wood ramp)
    "L": (0xB8, 0x8C, 0x5C, 255),  # #b88c5c wood[6] sunlit left bark crest
    "W": (0x9B, 0x6F, 0x44, 255),  # #9b6f44 wood[5] warm lit bark & top-left sel-out
    "M": (0x7E, 0x55, 0x36, 255),  # #7e5536 wood[4] mid brown oak bark
    "D": (0x63, 0x3F, 0x2E, 255),  # #633f2e wood[3] bark flute groove / left bevel
    "B": (0x4A, 0x2E, 0x2C, 255),  # #4a2e2c wood[2] crisp rim bevel & right bark
    "K": (0x33, 0x20, 0x2A, 255),  # #33202a wood[1] deep right bark shadow contour
    # Moss cushion on bottom-left root (moss ramp)
    "G": (0x98, 0xA8, 0x5E, 255),  # #98a85e moss[4] sunlit moss top
    "g": (0x76, 0x86, 0x44, 255),  # #768644 moss[3] mid moss cushion
    "m": (0x56, 0x64, 0x32, 255),  # #566432 moss[2] shaded lower moss edge
    # 2px grounded base contact shadow (darkwood & ink ramps)
    "S": (0x22, 0x14, 0x1C, 255),  # #22141c darkwood[1] warm base contact shadow
    "s": (0x1A, 0x12, 0x26, 255),  # #1a1226 ink[0] deep grounded shadow core
}

GRID = [
    "................",  # y=00
    "................",  # y=01
    "................",  # y=02
    "......WWWMM.....",  # y=03 (x=06..10, w=5)  open warm back rim of cut oval
    ".....WHHCCTD....",  # y=04 (x=05..11, w=7)  sunlit cream top-left cut plane
    "....WHHCAATTD...",  # y=05 (x=04..12, w=9)  cut oval equator + 2px heartwood AA
    "....WCCTTTTTB...",  # y=06 (x=04..12, w=9)  lower cut wood plane cream->tan
    "....LDHHCCTBB...",  # y=07 (x=04..12, w=9)  curved front lip + upper side bark
    "....LWDDBBBBK...",  # y=08 (x=04..12, w=9)  crisp 1px dark rim bevel + side bark
    "...WLLMDWMDBBK..",  # y=09 (x=03..13, w=11) bark cylinder flares out w/ flutes
    "...WLWDWMMBDBK..",  # y=10 (x=03..13, w=11) fluted vertical oak bark ridges
    "...GGgDLWMBDBKK.",  # y=11 (x=03..14, w=12) rounded moss top + flared right root
    "..gGGmWLMBKDBKS.",  # y=12 (x=02..14, w=13) plump moss cushion + 3D flared roots
    "..mmSSMDsssBKSS.",  # y=13 (x=02..14, w=13) root toe tips + upper row 2px shadow
    "...SSSSSssssSS..",  # y=14 (x=03..13, w=11) lower row of 2px grounded base shadow
    "................",  # y=15
]


def main() -> None:
    assert len(GRID) == 16, f"Expected 16 rows, got {len(GRID)}"
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        assert len(row) == 16, f"Row {y} length {len(row)} != 16"
        for x, ch in enumerate(row):
            px[x, y] = PAL[ch]
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
