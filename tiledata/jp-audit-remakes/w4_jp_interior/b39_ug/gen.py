#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 39 (b39_ug).

Generates 6 Gold-standard 3/4 top-down RPG underground subway/sewer interior objects:
  1. jp-ogv2-in-ug-item-firstaid.png (16x16, 1x1) - Molded white plastic first-aid kit
  2. jp-ogv2-in-ug-item-lantern.png  (16x16, 1x1) - Yellow rechargeable work lantern
  3. jp-ogv2-in-ug-item-toolbox.png  (16x16, 1x1) - Chipped red steel mechanic toolbox
  4. jp-ogv2-in-ug-pipe-h.png        (16x16, 1x1) - Horizontal cast-iron pipe (west flange)
  5. jp-ogv2-in-ug-pipe-v.png        (16x16, 1x1) - Vertical cast-iron pipe (north flange)
  6. jp-ogv2-in-ug-puddle.png        (16x16, 1x1) - Dark-blue tunnel floor puddle

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def paint_grid(self, grid: list[list[tuple[int, int, int, int]]]) -> None:
        for y, row in enumerate(grid):
            for x, col in enumerate(row):
                if col is not CLEAR:
                    self.set(x, y, col)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-ug-item-firstaid.png (16x16, 1x1) - 구급함
# =============================================================================
def gen_firstaid() -> Path:
    c = Canvas(16, 16)
    W0, W1, W2, W3, W4, W5, W6 = R["white"]
    CW0, CW1, CW2, CW3, CW4, CW5 = R["coolwhite"]
    S0, S1, S2, S3, S4, S5, S6 = R["steel"]
    K0, K1, K2, K3, K4 = R["kuro"][0], R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4]
    G2, G3, G4, G5 = R["green"][2], R["green"][3], R["green"][4], R["green"][5]
    CR1, CR2 = R["cream"][1], R["cream"][2]
    M4 = R["moss"][4]
    ST3 = R["stone"][3]
    TL1 = R["tile"][1]
    IK0, IK1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    # Molded white ABS first-aid box:
    #   y=1..2 : top dark handle with recessed slot
    #   y=3..6 : 3/4 lid top plane (~36% top face) with green cross & damp smudge
    #   y=7    : clamshell gasket seam + dual silver flip latches (x=4, x=10)
    #   y=8..12: vertical front body with green cross & tunnel water-stain smudges
    #   y=13   : rounded dark base rim
    #   y=14   : bottom-right contact shadow
    grid = [
        # 0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 0
        [_,   _,   _,   _,   _,  S3,  K4,  K3,  K2,  K1,   _,   _,   _,   _,   _,   _],  # 1
        [_,   _,   _,   _,   _,  K2,   _,   _,   _,  K1,   _,   _,   _,   _,   _,   _],  # 2
        [_,   _, CW0, CW1, CW1,  K1, CW1, CW1, CW0,  K0, CW0, CW0,  S1,   _,   _,   _],  # 3
        [_, CW0,  W6, CW5,  W5,  W5,  W5,  G4,  W5,  W4, CW4, CR2,  W3,  S1,   _,   _],  # 4
        [_, CW0,  W6,  W5,  W5,  W5,  G5,  G4,  G3,  W5,  W4, CR2, CW3,  S1,   _,   _],  # 5
        [_, CW0,  W6,  W6,  W6,  W6,  W5,  G3,  W5,  W5,  W4,  W4, CW3,  S1,   _,   _],  # 6
        [_,  S2, CW1, CW0,  S6, CW0, CW0, CW0, CW0, CW0,  S5, CW0,  S2,  S1,   _,   _],  # 7
        [_, CW0,  W5,  W4,  S3,  W4,  W4,  W4,  W4,  W3,  S2, CW3, CW2,  S1, IK1,   _],  # 8
        [_, CW0,  W4,  W4,  W3,  W4,  W4,  G4,  W3,  W3, CW3, CR2, CW2,  S1, IK1,   _],  # 9
        [_,  S2,  W4, CR2,  W3,  W3,  G4,  G3,  G2,  W3, CR2,  M4, CW1,  S1, IK0,   _],  # 10
        [_,  S2, CR2,  M4,  W3,  W2,  W3,  G2,  W2, CW2, CR1, ST3, CW1,  S1, IK0,   _],  # 11
        [_,  S1, CR1, ST3,  W2, CW2, CW2, CW2, CW1, CW1, ST3, CR1, CW0,  S1, IK0,   _],  # 12
        [_,   _, TL1, TL1, TL1, TL1, TL1, TL1, TL1, TL1, TL1,  S1,  S0, IK0, IK1,   _],  # 13
        [_,   _,  _,  IK1, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK1,   _,   _],  # 14
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 15
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-ug-item-firstaid.png")


# =============================================================================
# 2. jp-ogv2-in-ug-item-lantern.png (16x16, 1x1) - 작업 랜턴
# =============================================================================
def gen_lantern() -> Path:
    c = Canvas(16, 16)
    Y0, Y1, Y2, Y3, Y4, Y5 = R["yellow"]
    O0, O1, O2, O3, O4, O5 = R["orange"]
    K0, K1, K2, K3, K4, K5 = R["kuro"][:6]
    W6 = R["white"][6]
    CM6 = R["cream"][6]
    RD3, RD4 = R["red"][3], R["red"][4]
    IK0, IK1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    # Heavy-duty yellow rechargeable work lantern:
    #   y=1..3 : arched black rubber grip handle with through-hole
    #   y=4..6 : 3/4 sunlit safety-yellow top housing + red power button
    #   y=7..12: circular dark bezel (6x6 clipped corners) + bright warm 4x4 beam lens
    #   y=11..13: black rubberized corner bumper feet + warm lit front apron
    #   y=14   : grounded floor contact shadow
    grid = [
        # 0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 0
        [_,   _,   _,   _,   _,   _,  K4,  K3,  K2,  K1,   _,   _,   _,   _,   _,   _],  # 1
        [_,   _,   _,   _,   _,  K3,  K2,   _,   _,  K2,  K1,   _,   _,   _,   _,   _],  # 2
        [_,   _,   _,   _,   _,  K2,   _,   _,   _,   _,  K0,   _,   _,   _,   _,   _],  # 3
        [_,   _,   _,   _,  O1,  K1,  Y4,  Y4,  Y3, RD4,  K0,  Y0,   _,   _,   _,   _],  # 4
        [_,   _,   _,  O1,  Y5,  Y5,  Y4,  Y3,  Y4, RD3,  O3,  Y1,  Y0,   _,   _,   _],  # 5
        [_,   _,   _,  O1,  Y5,  Y5,  Y5,  Y5,  Y4,  Y4,  Y3,  O3,  Y0,   _,   _,   _],  # 6
        [_,   _,   _,  O1,  Y4,  Y4,  K5,  K3,  K2,  K1,  Y3,  O2,  Y0,   _,   _,   _],  # 7
        [_,   _,   _,  O1,  Y4,  K3,  Y4,  Y5,  Y5,  O4,  K1,  O2,  Y0, IK1,   _,   _],  # 8
        [_,   _,   _,  O0,  Y3,  K2,  Y5,  W6, CM6,  Y4,  K1,  Y1,  Y0, IK1,   _,   _],  # 9
        [_,   _,   _,  O0,  O3,  K2,  Y4, CM6,  Y5,  O5,  K0,  O1,  K0, IK0,   _,   _],  # 10
        [_,   _,   _,  K2,  K3,  K1,  O4,  Y4,  O5,  O3,  K0,  K2,  K0, IK0,   _,   _],  # 11
        [_,   _,   _,  K2,  K2,  O3,  K1,  K1,  K0,  K0,  O2,  K1,  K0, IK0,   _,   _],  # 12
        [_,   _,   _,  K1,  K1,  O2,  O4,  Y3,  O4,  O2,  O1,  K1,  K0, IK0,   _,   _],  # 13
        [_,   _,   _,   _, IK1, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK1,   _,   _],  # 14
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 15
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-ug-item-lantern.png")


# =============================================================================
# 3. jp-ogv2-in-ug-item-toolbox.png (16x16, 1x1) - 공구함
# =============================================================================
def gen_toolbox() -> Path:
    c = Canvas(16, 16)
    RD0, RD1, RD2, RD3, RD4, RD5 = R["red"]
    MP0, MP1, MP2, MP3, MP4, MP5 = R["maple"]
    S1, S2, S3, S4, S5, S6 = R["steel"][1:]
    OR1, OR2 = R["orange"][1], R["orange"][2]
    CH0, CH1, CH2, CH3 = R["cha"][:4]
    IK0, IK1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    # Chipped red stamped-steel mechanic toolbox:
    #   y=1..2 : brushed steel top bail handle over recessed lid tray
    #   y=3..6 : pitched/beveled red steel lid with bare-steel chips & corner rust
    #   y=7    : dark lid overhang seam + center steel toggle hasp/latch (x=6..8)
    #   y=8..12: red steel lower body with horizontal rib, chipped steel & corner rust
    #   y=13   : dark bottom seam
    #   y=14   : grounded floor contact shadow
    grid = [
        # 0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 0
        [_,   _,   _,   _,   _,  S2,  S6,  S5,  S4,  S2,   _,   _,   _,   _,   _,   _],  # 1
        [_,   _,   _,   _,   _,  S3,   _,   _,   _,  S1,   _,   _,   _,   _,   _,   _],  # 2
        [_,   _, MP0, OR2, RD2,  S2, RD2, RD2, RD2,  S1,  S3, CH2, MP0,   _,   _,   _],  # 3
        [_, MP0, RD4,  S5,  S3, RD4, RD4, RD4, RD3, RD3, RD3, OR2, RD2, MP0,   _,   _],  # 4
        [_, MP0, RD4, RD3, RD4, RD3, RD3, RD3, RD3, RD2, RD2, CH3, OR1, MP0,   _,   _],  # 5
        [_, RD0, OR2, RD5, RD5, RD5, RD4, RD4, RD4, RD4,  S4, RD3, CH2, MP0,   _,   _],  # 6
        [_, MP0, MP1, MP1, MP1, MP1,  S2,  S6,  S4, MP0, MP0, MP0, CH1, MP0, IK1,   _],  # 7
        [_, MP0, RD3, RD3, RD3, RD2, MP1,  S5,  S2, RD2, RD2,  S4, RD1, MP0, IK1,   _],  # 8
        [_, MP0,  S4,  S2, RD2, RD2, MP0,  S3,  S1, RD2, RD2, RD1, OR1, MP0, IK0,   _],  # 9
        [_, MP0, OR2, RD3, RD3, RD3, RD3, MP1, RD2, RD2, RD2, CH3, OR2, MP0, IK0,   _],  # 10
        [_, CH1, OR1, CH2, MP3, MP3, MP3, MP3, MP3, MP3,  S3, OR1, CH2, MP0, IK0,   _],  # 11
        [_, CH0, CH2, OR1, CH2, MP2, MP2, MP2, MP2, MP2, CH2, OR1, CH1, MP0, IK0,   _],  # 12
        [_,   _, MP0, CH0, MP0, MP0, MP0, MP0, MP0, MP0, MP0, CH0, MP0, IK0, IK1,   _],  # 13
        [_,   _, IK1, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK1,   _,   _],  # 14
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 15
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-ug-item-toolbox.png")


# =============================================================================
# 4. jp-ogv2-in-ug-pipe-h.png (16x16, 1x1) - 큰 관(가로)
# =============================================================================
def gen_pipe_h() -> Path:
    c = Canvas(16, 16)
    S0, S1, S2, S3, S4, S5, S6 = R["steel"]
    IB2, IB3, IB4, IB5 = R["ibushi"][2], R["ibushi"][3], R["ibushi"][4], R["ibushi"][5]
    KW2, KW3, KW4 = R["kawara"][2], R["kawara"][3], R["kawara"][4]
    K0, K1, K2 = R["kuro"][0], R["kuro"][1], R["kuro"][2]
    OR2 = R["orange"][2]
    CH1, CH2, CH3 = R["cha"][1], R["cha"][2], R["cha"][3]
    BK2 = R["brick"][2]
    IK0, IK1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    # East-West 60cm cast-iron tunnel pipe (tiles horizontally x=0..15):
    #   x=0..3, y=1..13 : West bolted flange collar + 3 hex bolts (y=3, 7, 11)
    #   x=3..15, y=3..12: Cylindrical cast-iron barrel (bright top band y=5,
    #                     core shadow y=8..9, subtle floor bounce y=10, rust pits)
    #   x=0..15, y=13..14: Grounded floor shadow
    grid = [
        # 0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 0
        [_,  K2,  S2,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 1
        [K1,  S5,  S4,  K2,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 2
        [S1,  S5,  S6,  S3,  K2,  S1,  K2,  S1,  S1,  K2,  S1,  S1,  K2,  S1,  K2,  S1],  # 3
        [S3,  S6,  S5,  S2,  S4,  S4, IB4,  S4,  S4, IB4,  S4,  S5,  S4, IB4,  S4, IB4],  # 4
        [S4,  S5,  S5,  S3,  S5,  S6,  S6,  S5, IB5, OR2,  S5,  S6,  S6,  S5, IB5,  S5],  # 5
        [S3,  S4,  S4,  S2, KW4,  S4, IB4,  S4, KW4, CH3, OR2,  S4, KW4, IB4,  S4, KW4],  # 6
        [S2,  S3,  S5,  S2,  S3, IB3, KW3,  S3, IB3,  S3, KW3,  S3, IB3, CH3,  S3, IB3],  # 7
        [S1,  S2,  S2,  K0, IB2,  S2, CH2, IB2,  S2,  S2, IB2,  S2,  S2, BK2, IB2,  S2],  # 8
        [K2,  S2,  S1,  K1,  S1,  K2, CH1,  S1,  K2,  S1,  S1,  K2,  S1, CH1,  K2,  S1],  # 9
        [K2,  S1, IB2,  K1, KW2, IB2, KW2,  S1, KW2, IB2, KW2, KW2, IB2, KW2,  S1, KW2],  # 10
        [K1,  K1,  S2,  K0,  K1,  S0,  K1,  K1,  S0,  K1,  K1,  S0,  K1,  K1,  S0,  K1],  # 11
        [K0,  K1,  K1,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0],  # 12
        [K0,  K0,  K0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0, IK0],  # 13
        [IK1, IK0, IK0, IK1, IK1, IK1, IK1, IK1, IK1, IK1, IK1, IK1, IK1, IK1, IK1, IK1],  # 14
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 15
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-ug-pipe-h.png")


# =============================================================================
# 5. jp-ogv2-in-ug-pipe-v.png (16x16, 1x1) - 큰 관(세로)
# =============================================================================
def gen_pipe_v() -> Path:
    c = Canvas(16, 16)
    S0, S1, S2, S3, S4, S5, S6 = R["steel"]
    IB2, IB3, IB4, IB5 = R["ibushi"][2], R["ibushi"][3], R["ibushi"][4], R["ibushi"][5]
    KW2, KW3, KW4 = R["kawara"][2], R["kawara"][3], R["kawara"][4]
    K0, K1, K2 = R["kuro"][0], R["kuro"][1], R["kuro"][2]
    OR2 = R["orange"][2]
    CH1, CH2, CH3 = R["cha"][1], R["cha"][2], R["cha"][3]
    BK2 = R["brick"][2]
    IK0, IK1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    # North-South 60cm cast-iron tunnel pipe (tiles vertically y=0..15):
    #   y=0..3, x=1..13 : North bolted flange collar + 3 hex bolts (x=3, 7, 11)
    #   y=3..15, x=3..12: Cylindrical cast-iron barrel (bright left band x=5,
    #                     dark right side x=8..12, rust pits)
    #   y=0..15, x=13..14: Continuous East/Southeast floor shadow
    grid = [
        # 0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15
        [_,   _,  K1,  S2,  S4,  S5,  S4,  S3,  S2,  S1,  K2,  K1,  K0, IK0, IK1,   _],  # 0
        [_,  K2,  S4,  S6,  S6,  S5,  S4,  S5,  S2,  S2,  S1,  S2,  K0,  K0, IK0,   _],  # 1
        [_,  S2,  S4,  S4,  S5,  S5,  S4,  S2,  K1,  S1, IB2,  K1,  K0,  K0, IK0,   _],  # 2
        [_,   _,  K2,  S2,  S3,  S4,  S3,  S2,  K0,  K2,  K1,  K0,  K0, IK0, IK1,   _],  # 3
        [_,   _,   _,  K2,  S4,  S5, KW4,  S3, IB2,  S1, KW2,  K1,  K0, IK0, IK1,   _],  # 4
        [_,   _,   _,  S1,  S4,  S6,  S4, IB3,  S2,  K2, IB2,  S0,  K0, IK0, IK1,   _],  # 5
        [_,   _,   _,  K2, IB4,  S6, IB4, KW3, CH2, CH1, KW2,  K1,  K0, IK0, IK1,   _],  # 6
        [_,   _,   _,  S1,  S4,  S5,  S4,  S3, IB2,  S1,  S1,  K1,  K0, IK0, IK1,   _],  # 7
        [_,   _,   _,  S1,  S4, IB5, KW4, IB3,  S2,  K2, KW2,  S0,  K0, IK0, IK1,   _],  # 8
        [_,   _,   _,  K2, IB4, OR2, CH3,  S3,  S2,  S1, IB2,  K1,  K0, IK0, IK1,   _],  # 9
        [_,   _,   _,  S1,  S4,  S5, OR2, KW3, IB2,  S1, KW2,  K1,  K0, IK0, IK1,   _],  # 10
        [_,   _,   _,  S1,  S5,  S6,  S4,  S3,  S2,  K2, KW2,  S0,  K0, IK0, IK1,   _],  # 11
        [_,   _,   _,  K2,  S4,  S6, KW4, IB3, BK2,  S1, IB2,  K1,  K0, IK0, IK1,   _],  # 12
        [_,   _,   _,  S1, IB4,  S5, IB4, CH3, CH2, CH1, KW2,  K1,  K0, IK0, IK1,   _],  # 13
        [_,   _,   _,  K2,  S4, IB5,  S4,  S3, IB2,  K2,  S1,  S0,  K0, IK0, IK1,   _],  # 14
        [_,   _,   _,  S1, IB4,  S5, KW4, IB3,  S2,  S1, KW2,  K1,  K0, IK0, IK1,   _],  # 15
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-ug-pipe-v.png")


# =============================================================================
# 6. jp-ogv2-in-ug-puddle.png (16x16, 1x1) - 물웅덩이
# =============================================================================
def gen_puddle() -> Path:
    c = Canvas(16, 16)
    GL0, GL1, GL2, GL3, GL4, GL5, GL6 = R["glass"]
    TL0, TL1, TL2, TL3 = R["tile"][0], R["tile"][1], R["tile"][2], R["tile"][3]
    NV0, NV1 = R["navy"][0], R["navy"][1]
    PV0 = R["pavement"][0]
    CW5 = R["coolwhite"][5]
    _ = CLEAR

    # Shallow dark-blue sewer/subway floor puddle (flush walkable perspective):
    #   - Dark wet concrete meniscus rim (NV0 / GL0 / TL0 / PV0)
    #   - Deep dark-blue pooled water interior (GL0..GL2, TL1..TL2)
    #   - Overhead subway fluorescent ceiling-lamp reflection streak at y=7..8
    #   - Subtle lower surface-tension rim sheen (TL3) + small satellite water bead
    grid = [
        # 0    1    2    3    4    5    6    7    8    9   10   11   12   13   14   15
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 0
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 1
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 2
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 3
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 4
        [_,   _,   _,   _, PV0, NV0, NV0, NV0, TL0, PV0,   _,   _,   _,   _,   _,   _],  # 5
        [_,   _, PV0, NV0, GL0, GL0, GL1, GL0, NV0, NV0, NV0, PV0,   _,   _,   _,   _],  # 6
        [_, PV0, NV0, GL1, GL4, GL6, CW5, GL6, GL5, GL2, GL1, NV0, TL0,   _,   _,   _],  # 7
        [_, TL0, GL0, GL1, GL2, GL3, GL2, GL2, GL2, GL4, GL5, GL2, GL0, PV0,   _,   _],  # 8
        [_, TL0, GL1, TL1, GL1, GL1, TL1, GL1, TL2, GL2, TL2, GL2, TL1, NV0,   _,   _],  # 9
        [_,   _, TL0, GL1, TL2, TL1, GL2, TL2, GL2, TL2, GL2, TL2, GL1, TL0,   _,   _],  # 10
        [_,   _,   _, TL0, NV0, TL2, TL2, TL3, TL3, TL3, TL2, TL1, TL0, PV0,   _,   _],  # 11
        [_,   _,   _,   _, PV0, TL0, TL0, TL0, TL0, TL0, TL0, PV0,   _,   _,   _,   _],  # 12
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 13
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 14
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],  # 15
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-ug-puddle.png")


def main() -> None:
    outputs = [
        gen_firstaid(),
        gen_lantern(),
        gen_toolbox(),
        gen_pipe_h(),
        gen_pipe_v(),
        gen_puddle(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
