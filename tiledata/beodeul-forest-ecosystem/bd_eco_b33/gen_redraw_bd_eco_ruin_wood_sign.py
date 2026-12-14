#!/usr/bin/env python3
"""Standalone blank-slate 3/4 RPG sprite generator for bd-eco-ruin-wood-sign (32x32).

Sculpts a rustic woodland 3/4 timber signpost locked 100% to palette_oak_ecosystem_24.json:
- Sturdy 6px-wide square 3/4 timber post (x=12..17, y=04..27) with a flat sunlit 3/4 beveled
  top cap (y=04..07), lit left wood plane, and dark shaded right wood plane.
- Two staggered 3/4 directional arrow planks (upper-right at y=08..14, lower-left at y=13..19),
  each showing a full-width extruded 2px sunlit 3/4 top thickness plane (zero rim bleed)
  above a darker shaded wooden front face with 2-3px dark carved sign grooves.
- Clean 1x base silhouette: 1 crisp 3/4 beveled grey stone on the left + 1 bright green moss/ivy
  tuft on the right over an opaque 2px grounded contact shadow at y=28..29.
"""

from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent / "pieces" / "bd-eco-ruin-wood-sign.png"
)

# Locked palette tokens from palette_oak_ecosystem_24.json (zero #000000, binary alpha)
PALETTE = {
    ".": (0, 0, 0, 0),
    # Wood / amber ramp
    "W5": (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 brightest bevel highlight
    "W4": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c sunlit wood top plane
    "W3": (0x96, 0x70, 0x42, 255),  # #967042 lit left wood face & arrow top bevel
    "W2": (0x70, 0x50, 0x2E, 255),  # #70502e mid oak / open top-left sel-out
    "W1": (0x4C, 0x36, 0x20, 255),  # #4c3620 shaded right/lower wood face
    "W0": (0x2E, 0x20, 0x16, 255),  # #2e2016 deepest bark sel-out & carved grooves
    # Stone ramp
    "S4": (0xD9, 0xD2, 0xBE, 255),  # #d9d2be sunlit stone top plane
    "S3": (0xB4, 0xC8, 0xB0, 255),  # #b4c8b0 stone top-right bevel
    "S2": (0x92, 0x94, 0x91, 255),  # #929491 lit stone front-left / open edge
    "S1": (0x6F, 0x7C, 0x78, 255),  # #6f7c78 shaded slate stone front
    "S0": (0x2B, 0x39, 0x34, 255),  # #2b3934 dark slate crease & bottom edge
    # Moss / foliage ramp
    "M5": (0x94, 0xB3, 0x53, 255),  # #94b353 bright sunlit moss/ivy highlight
    "M4": (0x58, 0x79, 0x37, 255),  # #587937 lush mid-bright green cluster
    "M3": (0x36, 0x63, 0x24, 255),  # #366324 forest green mid-shade
    "M2": (0x25, 0x4D, 0x2C, 255),  # #254d2c deep moss shade
    "M1": (0x13, 0x31, 0x20, 255),  # #133120 dark moss base
    # Grounded base contact shadow
    "K0": (0x07, 0x1D, 0x1B, 255),  # #071d1b opaque 2px base contact shadow
}

# 32x32 explicit 2-char token grid (every color cluster >= 2px 4-connected)
GRID_32 = [
    # 00  01  02  03  04  05  06  07  08  09  10  11  12  13  14  15  16  17  18  19  20  21  22  23  24  25  26  27  28  29  30  31
    ".   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=00
    ".   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=01
    ".   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=02
    ".   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=03
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W2  W2  W2  W2  W1  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=04 square post cap back edge
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W4  W4  W4  W4  W1  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=05 post 3/4 flat top row 1
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W5  W5  W4  W4  W1  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=06 post 3/4 flat top bevel
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W2  W2  W1  W1  W1  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=07 post cap 1px front lip
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W4  W3  W2  W2  W2  W2  W2  W2  W2  W2  W2  W2  W2  W2  .   .   .   .   .",  # y=08 UR plank top-back edge
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W4  W3  W2  W4  W4  W4  W4  W4  W4  W4  W4  W4  W4  W2  W2  .   .   .   .",  # y=09 UR plank 3/4 top row 1
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W3  W3  W2  W4  W5  W5  W5  W4  W4  W5  W5  W4  W4  W3  W2  W2  .   .   .",  # y=10 UR plank 3/4 top row 2
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W3  W2  W1  W2  W2  W2  W2  W2  W2  W2  W2  W2  W2  W3  W3  W3  W0  .   .",  # y=11 UR plank front + bevel
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W3  W2  W1  W1  W0  W0  W0  W1  W1  W0  W0  W1  W1  W1  W1  W0  W0  .   .",  # y=12 UR plank carved grooves
    ".   .   .   .   .   W2  W2  W2  W2  W2  W2  W2  W2  W2  W2  W1  W1  W1  W1  W1  W1  W1  W1  W1  W1  W1  W1  W0  W0  .   .   .",  # y=13 LL top edge | UR lower
    ".   .   .   .   W2  W2  W4  W4  W4  W4  W4  W4  W4  W4  W2  W0  W0  W0  W0  W0  W0  W0  W0  W0  W0  W0  W0  W0  .   .   .   .",  # y=14 LL 3/4 top 1 | UR sel-out
    ".   .   .   W2  W2  W3  W4  W5  W5  W5  W4  W5  W5  W4  W2  W1  W1  W0  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=15 LL 3/4 top 2 | post R
    ".   .   W2  W2  W3  W3  W2  W2  W2  W2  W2  W2  W2  W2  W1  W1  W1  W0  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=16 LL bevel + front row 1
    ".   .   W1  W1  W1  W1  W1  W0  W0  W0  W1  W0  W0  W1  W1  W1  W1  W0  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=17 LL carved grooves
    ".   .   .   W0  W0  W1  W1  W1  W1  W1  W1  W1  W1  W1  W0  W0  W1  W0  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=18 LL front lower
    ".   .   .   .   W0  W0  W0  W0  W0  W0  W0  W0  W0  W0  W0  W1  W1  W0  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=19 LL bottom sel-out
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W1  W1  W1  W1  W0  .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=20 post shadow under plank
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W3  W3  W2  W1  M4  M4  .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=21 post + ivy tip
    ".   .   .   .   .   .   .   .   .   .   .   .   W2  W4  W3  W2  W1  M5  M5  M5  M4  .   .   .   .   .   .   .   .   .   .   .",  # y=22 post grain + sunlit ivy
    ".   .   .   .   .   .   .   S2  S4  S4  S4  S3  W2  W4  W3  W1  W1  M5  M4  M4  M4  M3  .   .   .   .   .   .   .   .   .   .",  # y=23 stone top | post | ivy
    ".   .   .   .   .   .   S2  S2  S4  S4  S3  S3  S0  W3  W3  W1  W1  M3  M3  M5  M5  M3  M2  .   .   .   .   .   .   .   .   .",  # y=24 stone 3/4 bevel | post | ivy
    ".   .   .   .   .   .   S2  S2  S2  S1  S1  S1  S0  W3  W2  W1  W1  M3  M4  M4  M4  M2  M2  M1  .   .   .   .   .   .   .   .",  # y=25 stone front | post | ivy
    ".   .   .   .   .   .   S1  S1  S1  S1  S0  S0  S0  W3  W2  W1  W0  M2  M2  M3  M3  M2  M1  M1  .   .   .   .   .   .   .   .",  # y=26 stone lower | post | moss
    ".   .   .   .   .   .   .   S0  S0  S0  S0  S0  W2  W2  W2  W1  W0  M1  M1  M1  M1  M1  M1  .   .   .   .   .   .   .   .   .",  # y=27 grounded contact row
    ".   .   .   .   .   .   .   K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  .   .   .   .   .   .   .   .",  # y=28 2px base shadow row 1
    ".   .   .   .   .   .   .   .   K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  K0  .   .   .   .   .   .   .   .   .",  # y=29 2px base shadow row 2
    ".   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=30
    ".   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .   .",  # y=31
]


def build_sprite() -> Image.Image:
    assert len(GRID_32) == 32, f"Expected 32 rows, got {len(GRID_32)}"
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, row_str in enumerate(GRID_32):
        tokens = row_str.split()
        assert len(tokens) == 32, f"Row {y} has {len(tokens)} cols, expected 32"
        for x, tok in enumerate(tokens):
            px[x, y] = PALETTE[tok]
    return img


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = build_sprite()
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
