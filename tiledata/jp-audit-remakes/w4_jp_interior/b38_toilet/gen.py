#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 38 (b38_toilet).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-toilet-mat.png   (16x16, 1x1) - Lime-green U-shaped plush toilet mat
  2. jp-ogv2-in-toilet-paper.png (16x16, 1x1) - Wall-mounted mini-shelf toilet paper holder
  3. jp-ogv2-in-toilet.png       (16x32, 1x2) - South-facing Japanese western toilet with washlet & tank tap
  4. jp-ogv2-in-towel-rack.png   (16x16, 1x1) - Wall-mounted white towel bar with striped cotton towel
  5. jp-ogv2-in-tv-board.png     (32x32, 2x2) - Low oak TV cabinet (2 doors, 4px top) with widescreen flat TV
  6. jp-ogv2-in-ug-debris.png    (16x16, 1x1) - Walkable scattered wet paper, glinting glass & concrete rubble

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

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground/wall contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def blit_grid(self, grid: list[list[tuple[int, int, int, int]]]) -> None:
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
# 1. jp-ogv2-in-toilet-mat.png (16x16, 1x1) - Lime-Green U-Shaped Toilet Mat
# =============================================================================
def gen_toilet_mat() -> Path:
    c = Canvas(16, 16)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    crm, ink = R["cream"], R["ink"]

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G2, G3, G4, G5 = grn[2], grn[3], grn[4], grn[5]
    M3, M4, M5 = moss[3], moss[4], moss[5]
    C4, C5, C6 = crm[4], crm[5], crm[6]
    S0, S1 = ink[0], ink[1]
    _ = CLEAR

    # U-shaped concave recess at the north edge (x=5..10, y=1..4) hugs the south-facing
    # toilet pedestal (`jp-ogv2-in-toilet`), with plush lime chenille tufts, curved cream
    # woven accent band, corded piping border, and subtle 1px flush floor shadow.
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1 (rounded top tips of left & right plush wings)
        [_,  _,  F2, F3, F2, _,  _,  _,  _,  _,  _,  F2, F2, F1, _,  _],
        # y=2 (sunlit upper wings framing U-recess)
        [_,  F2, G5, F6, F5, F2, _,  _,  _,  _,  F2, F5, M4, F4, F1, _],
        # y=3 (plush chenille wings + inner piped edge)
        [_,  F2, F6, M5, F5, G5, F2, _,  _,  F2, M4, F5, G4, F3, F0, S1],
        # y=4 (concave U-base rim closing around pedestal footprint)
        [_,  F1, F5, F6, M4, F5, G5, F2, F2, F5, F4, M4, F4, G2, F0, S0],
        # y=5 (sunlit corded rim directly below U-notch + tufted pile)
        [_,  F1, G5, F5, F6, M5, G5, M5, F6, M4, F5, F4, G3, F3, F0, S0],
        # y=6 (plush diagonal chenille loop-pile body)
        [_,  F1, F5, M5, F5, G4, F6, F5, M4, F5, G4, F4, M3, G2, F0, S0],
        # y=7 (rich multi-shade lime & moss chenille texture)
        [_,  F1, F6, F5, M4, F5, M5, G4, F5, M4, F4, G3, F3, G2, F0, S0],
        # y=8 (central foot-cushion weave)
        [_,  F1, M4, F5, G4, F5, F4, M4, G4, F4, M3, F4, G2, F2, F0, S0],
        # y=9 (upper rise of curved cream-lime jacquard stripe on wings)
        [_,  F1, F4, C6, M5, F5, G4, F5, F4, G3, M4, C5, F3, F2, F0, S0],
        # y=10 (curved woven cream/ivory botanical stripe following D-hem)
        [_,  F1, F3, M4, C6, C5, M5, G5, M5, C5, C4, M3, G2, F1, S0, _],
        # y=11 (plush lime skirt below stripe, rounding inward at corners)
        [_,  _,  F1, F4, F5, M5, C5, C6, C5, M4, F4, G3, F2, F0, S0, _],
        # y=12 (plump corded front piping + pile thickness)
        [_,  _,  _,  F1, G3, F4, F5, G4, F4, G3, F3, F2, F0, S0, _,  _],
        # y=13 (front rounded mat edge outline + flush shadow)
        [_,  _,  _,  _,  F0, F1, F1, F2, F1, F0, F0, F0, S0, _,  _,  _],
        # y=14 (1px grounded floor contact shadow)
        [_,  _,  _,  _,  _,  S0, S0, S0, S0, S0, S0, S1, _,  _,  _,  _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.blit_grid(grid)
    return c.save("jp-ogv2-in-toilet-mat.png")


# =============================================================================
# 2. jp-ogv2-in-toilet-paper.png (16x16, 1x1) - Wooden-Shelf Paper Holder
# =============================================================================
def gen_toilet_paper() -> Path:
    c = Canvas(16, 16)
    wood, cedar = R["wood"], R["cedar"]
    steel, white, cw = R["steel"], R["white"], R["coolwhite"]
    ink = R["ink"]

    W0, W1, W2, W3, W4 = wood[0], wood[1], wood[2], wood[3], wood[4]
    C3, C4, C5, C6 = cedar[3], cedar[4], cedar[5], cedar[6]
    ST1, ST2, ST3, ST4, ST5, ST6 = steel[1], steel[2], steel[3], steel[4], steel[5], steel[6]
    P3, P4, P5, P6 = white[3], white[4], white[5], white[6]
    CW0, CW1, CW2, CW3, CW4, CW5 = cw[0], cw[1], cw[2], cw[3], cw[4], cw[5]
    S0, S1 = ink[0], ink[1]
    _ = CLEAR

    # Japanese wall-mounted wooden mini-shelf paper holder (棚付き紙巻器):
    #   - y=3..6: 3/4 natural hinoki wood mini-shelf mounted flush on wall
    #   - y=7: brushed chrome tear-flap (紙切り板) & side bracket arms
    #   - y=8..11: plump cylindrical white roll with visible 3/4 right end & brown core tube
    #   - y=9..13: perforated white paper tail sheet hanging cleanly in front
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..2
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=3 (wall-contact back bevel of wooden mini-shelf)
        [_,  _,  W1, W2, C3, W2, C3, C3, W2, C3, W2, W2, W1, _,  _,  _],
        # y=4 (sunlit 3/4 wood grain top plane of mini-shelf)
        [_,  _,  W2, C6, C5, C6, C4, C5, C6, C5, C4, C3, W1, S1, _,  _],
        # y=5 (bright front-top chamfered wooden shelf lip)
        [_,  _,  W2, C6, C6, C5, C6, C5, C4, C5, C4, W4, W0, S0, _,  _],
        # y=6 (front vertical edge thickness of wooden shelf)
        [_,  _,  W0, W3, W4, W3, W2, W3, W2, W2, W1, W1, W0, S0, _,  _],
        # y=7 (chrome side brackets + gleaming metallic paper-cutter hood)
        [_,  _,  _,  ST3, ST5, ST6, CW5, ST5, ST4, ST3, ST2, ST3, S0, S1, _,  _],
        # y=8 (upper curve of white roll + 3/4 right spiral end top)
        [_,  _,  _,  CW1, P6, P6, P6, P5, P5, CW2, CW4, CW1, S0, _,  _,  _],
        # y=9 (bright front sheet crest + hollow brown cardboard core at x=10!)
        [_,  _,  _,  CW1, P6, P6, P5, P5, CW4, CW2, W2, CW2, ST1, S0, _,  _],
        # y=10 (perforated tear line across hanging sheet + lower right roll end)
        [_,  _,  _,  CW0, P5, CW3, P5, CW3, P4, CW1, CW3, CW1, S0, _,  _,  _],
        # y=11 (hanging front paper tail + shaded roll underside on right)
        [_,  _,  _,  _,  CW1, P6, P6, P5, P4, CW1, CW0, ST1, S0, _,  _,  _],
        # y=12 (fluttering lower sheet flap)
        [_,  _,  _,  _,  CW1, P5, P5, CW4, P3, CW1, S0, S1, _,  _,  _,  _],
        # y=13 (crisp bottom edge of hanging toilet paper sheet)
        [_,  _,  _,  _,  _,  CW0, CW1, CW1, CW0, CW0, S0, _,  _,  _,  _,  _],
        # y=14 (subtle wall drop shadow under paper tail)
        [_,  _,  _,  _,  _,  _,  S0, S0, S0, S1, _,  _,  _,  _,  _,  _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.blit_grid(grid)
    return c.save("jp-ogv2-in-toilet-paper.png")


# =============================================================================
# 3. jp-ogv2-in-toilet.png (16x32, 1x2) - South-Facing Japanese Western Toilet
# =============================================================================
def gen_toilet() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, glass, tile = R["steel"], R["glass"], R["tile"]
    crm, pnk, blu, org = R["cream"], R["pink"], R["blue"], R["orange"]
    ink = R["ink"]

    P1, P2, P3, P4, P5, P6 = white[1], white[2], white[3], white[4], white[5], white[6]
    CW0, CW1, CW2, CW3, CW4, CW5 = cw[0], cw[1], cw[2], cw[3], cw[4], cw[5]
    ST1, ST2, ST3, ST4, ST5, ST6 = steel[1], steel[2], steel[3], steel[4], steel[5], steel[6]
    GL5, GL6 = glass[5], glass[6]
    T1 = tile[1]
    CR5 = crm[5]
    PK4, BL4, OR4 = pnk[4], blu[4], org[4]
    S0, S1 = ink[0], ink[1]
    _ = CLEAR

    # South-facing Japanese porcelain toilet against the north wall:
    #   - y=3..5: arched chrome tank-top handwash spout (手洗い管)
    #   - y=5..8: 3/4 porcelain tank lid with recessed water basin
    #   - y=9..15: glazed vertical tank front + right-side chrome flush lever
    #   - y=16: recessed hinge collar
    #   - y=17..25: closed contoured oval lid + seat rim + right-side Washlet control arm
    #   - y=26..29: sculpted bowl belly & tapered floor pedestal + bottom-right shadow
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..2 (top wall clearance matching legacy footprint)
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=3 (chrome arched handwash tap tip at back of tank)
        [_,  _,  _,  _,  _,  _,  _,  ST5, ST3, _,  _,  _,  _,  _,  _,  _],
        # y=4 (tap stem + back porcelain tank rim)
        [_,  _,  _,  _,  CW1, CW0, CW0, ST6, ST2, CW0, CW1, _,  _,  _,  _,  _],
        # y=5 (tank 3/4 top back rim)
        [_,  _,  _,  CW1, P6, P5, CW3, GL6, CW3, P5, P4, ST2, _,  _,  _,  _],
        # y=6 (recessed tank-top handwash basin with water glint)
        [_,  _,  _,  CW1, P6, CW4, GL6, GL5, CW2, CW4, P4, ST2, _,  _,  _,  _],
        # y=7 (sunlit front-top bevel of porcelain tank lid)
        [_,  _,  _,  CW1, P6, P6, P6, P6, P5, P5, CW4, ST2, _,  _,  _,  _],
        # y=8 (crisp seam under tank lid overhang + chrome flush lever top)
        [_,  _,  _,  CW0, CW3, CW3, CW3, CW3, CW2, CW2, CW1, ST2, ST5, _,  _,  _],
        # y=9 (upper vertical tank front + gleaming side flush lever)
        [_,  _,  _,  CW0, P5, P6, P5, P5, P4, CW3, P2, T1, ST6, ST2, _,  _],
        # y=10 (tank front glazed porcelain cylinder-box)
        [_,  _,  _,  CW0, P5, P6, P5, P5, P4, CW3, P2, T1, ST1, _,  _,  _],
        # y=11
        [_,  _,  _,  CW0, P5, P6, P5, P4, P4, CW3, P2, T1, _,  _,  _,  _],
        # y=12
        [_,  _,  _,  CW0, P4, P5, P5, P4, CW3, CW3, P2, T1, _,  _,  _,  _],
        # y=13
        [_,  _,  _,  CW0, P4, P5, P4, P4, CW3, CW2, P1, T1, _,  _,  _,  _],
        # y=14 (lower vertical tank curve)
        [_,  _,  _,  CW0, CW3, P4, P4, CW3, CW2, P2, P1, T1, _,  _,  _,  _],
        # y=15 (tank bottom bevel)
        [_,  _,  _,  _,  CW0, CW2, CW2, CW2, CW1, CW1, T1, _,  _,  _,  _,  _],
        # y=16 (recessed neck + silver lid hinge pins at x=5, 9)
        [_,  _,  _,  _,  CW0, ST5, CW2, CW2, CW1, ST4, CW0, ST2, ST2, _,  _,  _],
        # y=17 (back arc of closed oval lid + Washlet control panel top)
        [_,  _,  _,  CW1, P5, P6, P6, P5, P5, CW4, CW2, CW0, CR5, CR5, ST1, _],
        # y=18 (domed porcelain lid top-left specular + Washlet pink/blue buttons!)
        [_,  _,  _,  CW1, P6, P6, P6, P6, P5, P4, CW3, CW0, PK4, BL4, ST1, _],
        # y=19 (wide oval closed lid + Washlet orange stop button)
        [_,  _,  CW1, P5, P6, P6, P6, P5, P5, CW4, CW3, P2, OR4, CR5, ST1, _],
        # y=20 (mid oval closed lid)
        [_,  _,  CW1, P5, P6, P5, P5, P5, CW4, CW4, CW3, P2, CW2, CW1, ST1, _],
        # y=21 (lower-mid oval lid + Washlet arm underside shadow)
        [_,  _,  CW0, P4, P5, P5, P5, CW4, CW4, CW3, P2, T1, ST1, S0, _,  _],
        # y=22 (front rounded brow of closed lid)
        [_,  _,  _,  CW0, P5, P6, P5, P5, P4, CW3, P2, T1, S0, _,  _,  _],
        # y=23 (lid front lip highlight over seat seam)
        [_,  _,  _,  CW0, CW3, P5, P5, P5, CW4, CW2, T1, S0, _,  _,  _,  _],
        # y=24 (distinct shadow seam between closed lid and lower seat/bowl rim)
        [_,  _,  _,  _,  CW0, CW1, CW2, CW2, CW1, CW0, T1, S0, _,  _,  _,  _],
        # y=25 (visible curved porcelain bowl rim beneath closed lid)
        [_,  _,  _,  _,  CW0, P4, P5, P4, CW3, P2, T1, S0, S1, _,  _,  _],
        # y=26 (tapered porcelain bowl underside belly)
        [_,  _,  _,  _,  CW0, CW3, P4, CW3, CW2, P1, T1, S0, S1, _,  _,  _],
        # y=27 (sculpted central porcelain pedestal column)
        [_,  _,  _,  _,  _,  CW0, P4, CW3, CW2, P1, T1, S0, S1, _,  _,  _],
        # y=28 (pedestal base with porcelain bolt cap at x=6)
        [_,  _,  _,  _,  _,  CW0, P5, CW3, CW2, P1, T1, S0, S1, _,  _,  _],
        # y=29 (grounded porcelain base flange)
        [_,  _,  _,  _,  _,  _,  CW0, CW0, T1, T1, S0, S0, _,  _,  _,  _],
        # y=30 (bottom-right floor contact shadow)
        [_,  _,  _,  _,  _,  _,  _,  S0, S0, S0, S0, S1, _,  _,  _,  _],
        # y=31
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.blit_grid(grid)
    return c.save("jp-ogv2-in-toilet.png")


# =============================================================================
# 4. jp-ogv2-in-towel-rack.png (16x16, 1x1) - White Wall Towel Bar & Towel
# =============================================================================
def gen_towel_rack() -> Path:
    c = Canvas(16, 16)
    white, cw, steel = R["white"], R["coolwhite"], R["steel"]
    blue, navy, crm = R["blue"], R["navy"], R["cream"]
    ink = R["ink"]

    P4, P5, P6 = white[4], white[5], white[6]
    CW0, CW1, CW2, CW3, CW4 = cw[0], cw[1], cw[2], cw[3], cw[4]
    ST1 = steel[1]
    B2, B3, B4, B5 = blue[2], blue[3], blue[4], blue[5]
    N0, N1, N2, N3 = navy[0], navy[1], navy[2], navy[3]
    CR4, CR5 = crm[4], crm[5]
    S0, S1 = ink[0], ink[1]
    _ = CLEAR

    # Wall-mounted white enameled towel bar (`흰 봉`) with porcelain end brackets (x=1, x=14),
    # clearly visible white bar segments on both sides (x=2, x=13), and a soft sky-blue cotton
    # towel (x=3..12) featuring gentle vertical folds, woven white jacquard stripe, and rear layer.
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1 (top caps of left & right white wall brackets)
        [_,  CW1, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  CW1, _],
        # y=2 (white brackets + gleaming white bar + towel top roll wrapping over bar)
        [_,  P6, P6, N2, B5, P6, B5, B4, B5, B5, B4, N1, P6, P5, CW2, _],
        # y=3 (lower edge of white bar + upper sky-blue terrycloth folds)
        [_,  CW3, CW2, N1, B5, B5, B4, B3, B5, B4, B3, N1, CW2, CW1, ST1, S1],
        # y=4 (bracket bases + vertical fabric pleats along hanging towel)
        [_,  CW0, S1, N1, B4, B5, B4, B2, B4, B4, B2, N0, S0, CW0, S0, _],
        # y=5 (plush woven cotton front flap)
        [_,  _,  _,  N1, B4, B5, B3, B2, B4, B3, B2, N0, S0, _,  _,  _],
        # y=6
        [_,  _,  _,  N1, B4, B4, B3, N3, B4, B3, N3, N0, S0, _,  _,  _],
        # y=7 (woven white dobby border stripe - row 1, following cloth folds!)
        [_,  _,  _,  N1, P6, P6, P5, CW3, P6, P5, CW2, N0, S0, _,  _,  _],
        # y=8 (woven white/coolwhite dobby stripe - row 2)
        [_,  _,  _,  N1, P5, CW4, CW4, CW2, P5, CW4, CW1, N0, S0, _,  _,  _],
        # y=9 (lower blue border above front hem)
        [_,  _,  _,  N1, B4, B4, B3, N3, B4, B3, N2, N0, S0, _,  _,  _],
        # y=10 (stitched front towel hem)
        [_,  _,  _,  N0, B3, B4, B3, B2, B3, B2, N2, N0, S0, _,  _,  _],
        # y=11 (front flap bottom outline; rear layer begins peeking underneath)
        [_,  _,  _,  _,  N0, N0, N1, N0, N0, N1, N0, N0, S0, _,  _,  _],
        # y=12 (shaded rear towel flap + cream woven bottom trim peeking below)
        [_,  _,  _,  _,  N0, CR5, CR5, CR4, CR5, CR4, CW3, N0, S0, _,  _,  _],
        # y=13 (rear towel hem outline)
        [_,  _,  _,  _,  _,  N0, N0, N0, N0, N0, N0, N0, S0, _,  _,  _],
        # y=14 (subtle wall cast shadow beneath towel)
        [_,  _,  _,  _,  _,  _,  S0, S0, S0, S0, S0, S0, S1, _,  _,  _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.blit_grid(grid)
    return c.save("jp-ogv2-in-towel-rack.png")


# =============================================================================
# 5. jp-ogv2-in-tv-board.png (32x32, 2x2) - Low Oak TV Board & Widescreen TV
# =============================================================================
def gen_tv_board() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    kuro, steel = R["kuro"], R["steel"]
    glass, tile = R["glass"], R["tile"]
    red = R["red"]

    # --- Ground Contact Shadow (y=29..30, x=3..30 & right side x=30) ---
    for y in range(29, 31):
        for x in range(3, 31):
            if y == 30 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 29))
    for y in range(20, 30):
        c.shadow(30, y, inner=(y >= 24))

    # =========================================================================
    # A. Widescreen Flat-Panel TV Rising on North Wall (x=5..26, y=3..15)
    # =========================================================================
    # Subtle wall drop shadow to the right of the slim TV panel (x=27, y=5..15)
    for y in range(5, 16):
        c.shadow(27, y, inner=False)

    # 3/4 Top Bezel Edge of Slim Panel (y=3, x=5..26)
    c.set(5, 3, kuro[2])
    for x in range(6, 26):
        c.set(x, 3, steel[4] if x < 14 else (kuro[4] if x < 21 else kuro[3]))
    c.set(26, 3, kuro[1])

    # Outer Charcoal Metallic Bezel Frame (x=5..26, y=4..15)
    c.hline(5, 26, 4, kuro[1])
    c.set(5, 4, kuro[3])
    c.set(26, 4, kuro[0])
    for y in range(5, 15):
        c.set(5, y, kuro[2] if y < 11 else kuro[1])
        c.set(26, y, kuro[0])

    # Bottom Chin Bezel (y=15, x=5..26) with Center Silver Badge & Standby LED
    c.hline(5, 26, 15, kuro[1])
    c.set(5, 15, kuro[0])
    c.set(26, 15, kuro[0])
    c.set(15, 15, steel[4])
    c.set(16, 15, steel[3])
    c.set(24, 15, red[4])  # crisp red standby indicator LED

    # Glossy Deep Slate-Glass Widescreen LCD (x=6..25, y=5..14)
    for y in range(5, 15):
        for x in range(6, 26):
            # Subtle diagonal depth gradient across powered-off glossy LCD panel
            d = x + y
            if y == 5 and x < 14:
                col = tile[2]  # subtle inner top bezel rim reflection
            elif d < 17:
                col = tile[1]
            elif d < 26:
                col = tile[0]
            elif d < 32:
                col = glass[0]
            else:
                col = kuro[0]
            c.set(x, y, col)

    # Two Crisp Diagonal Glass Specular Reflection Bands (x=7..18, y=6..13)
    # Main wide sheen band
    sheen_pixels = [
        (11, 6, glass[3]), (12, 6, glass[5]), (13, 6, glass[4]),
        (10, 7, glass[3]), (11, 7, glass[5]), (12, 7, glass[4]),
        (9,  8, glass[2]), (10, 8, glass[4]), (11, 8, glass[3]),
        (8,  9, glass[2]), (9,  9, glass[4]), (10, 9, glass[2]),
        (7, 10, tile[2]),  (8, 10, glass[3]), (9, 10, tile[2]),
        (7, 11, tile[2]),  (8, 11, glass[2]),
        # Secondary thin parallel reflection streak to the right
        (16, 6, glass[3]), (15, 7, glass[3]), (14, 8, glass[2]),
        (13, 9, tile[2]),  (12, 10, tile[2]), (11, 11, tile[1]),
    ]
    for sx, sy, scol in sheen_pixels:
        c.set(sx, sy, scol)

    # =========================================================================
    # B. Low Natural Oak/Keyaki TV Board (x=2..29, y=16..29)
    #    - 4px 3/4 Top Surface: y=16..19 ("윗면은 4px")
    #    - Front Cabinet with 2 Doors: y=20..27 ("앞면은 문 둘")
    #    - Short Tapered Wooden Feet: y=28..29
    # =========================================================================
    # 1) 4px Top Plane (y=16..19, x=2..29)
    # y=16: Back edge along wall
    c.hline(3, 28, 16, wood[3])
    c.set(2, 16, wood[1])
    c.set(29, 16, wood[0])
    for x in range(4, 14):
        c.set(x, 16, cedar[3] if (x % 3 != 0) else wood[3])

    # y=17..18: Warm plank-grained Japanese oak top deck
    for y in (17, 18):
        c.set(2, y, wood[2])
        c.set(29, y, wood[0])
        for x in range(3, 29):
            grain = (x * 3 + y * 2) % 7
            if x < 11:
                col = cedar[6] if grain in (0, 1) else (cedar[5] if grain != 4 else cha[6])
            elif x < 22:
                col = cedar[5] if grain in (0, 2) else (cedar[4] if grain != 5 else wood[5])
            else:
                col = cedar[4] if grain in (1, 3) else wood[4]
            c.set(x, y, col)

    # y=19: Sunlit front-top chamfered wooden bullnose lip (completes 4px top: y=16,17,18,19!)
    c.set(2, 19, wood[2])
    c.set(29, 19, dw[0])
    for x in range(3, 29):
        if x < 15:
            c.set(x, 19, cedar[6] if (x % 5 != 0) else cha[6])
        elif x < 25:
            c.set(x, 19, cedar[5])
        else:
            c.set(x, 19, cedar[4] if x < 28 else wood[3])

    # Sleek Metallic TV Center Neck & Splayed Stand Plate Resting on Board Top (y=16..18)
    # Neck at x=14..17, y=16
    c.set(14, 16, steel[4]); c.set(15, 16, steel[2]); c.set(16, 16, kuro[2]); c.set(17, 16, kuro[0])
    # Brushed-steel stand footplate at x=11..20, y=17
    for x in range(11, 21):
        if x in (11, 12):
            c.set(x, 17, steel[5])
        elif x < 17:
            c.set(x, 17, steel[4])
        elif x < 20:
            c.set(x, 17, steel[2])
        else:
            c.set(x, 17, kuro[1])
    # Crisp 1px cast shadow of TV stand plate onto oak board top at y=18
    for x in range(12, 22):
        c.set(x, 18, wood[2] if x > 16 else wood[3])

    # Tiny sleek black remote control resting on left end of top deck (x=5..6, y=17..18)
    c.set(5, 17, steel[5])  # silver power/d-pad button glint
    c.set(6, 17, kuro[2])
    c.set(5, 18, kuro[1])
    c.set(6, 18, kuro[0])
    c.set(7, 18, wood[3])   # 1px remote shadow on wood

    # 2) Front Cabinet Carcass & Two Framed Louvered Oak Doors (y=20..27, x=2..29)
    # y=20: Recessed shadow seam under front top lip
    c.hline(2, 29, 20, dw[1])
    c.set(2, 20, wood[0]); c.set(29, 20, dw[0])

    # Vertical carcass stiles: left x=2..3, center divider x=15..16, right x=28..29
    for y in range(21, 28):
        c.set(2, y, wood[1])
        c.set(3, y, cedar[4] if y < 26 else cedar[3])
        c.set(15, y, wood[3] if y < 26 else wood[2])
        c.set(16, y, dw[1])
        c.set(28, y, wood[2] if y < 25 else wood[1])
        c.set(29, y, dw[0])

    # Bottom horizontal cabinet apron rail (y=27)
    for x in range(3, 29):
        c.set(x, 27, wood[3] if x < 15 else (wood[2] if x < 25 else wood[1]))

    # Two Symmetric Framed Louver/Wood-Grain Cabinet Doors:
    #   Left Door:  x=4..14, y=21..26 (11px wide x 6px tall)
    #   Right Door: x=17..27, y=21..26 (11px wide x 6px tall)
    for dx0, dx1, is_left in [(4, 14, True), (17, 27, False)]:
        # Door outer perimeter shadow/seam so each door reads unmistakably separate
        c.hline(dx0, dx1, 21, cedar[5] if is_left else cedar[4])  # lit top door rail
        c.set(dx0, 21, cedar[5])
        c.set(dx1, 21, wood[2])
        c.hline(dx0, dx1, 26, dw[2])  # bottom door rail
        for y in range(22, 26):
            c.set(dx0, y, cedar[4] if is_left else cedar[3])  # lit left door stile
            c.set(dx1, y, dw[2] if is_left else dw[1])        # shaded right door stile
            # Recessed horizontal slatted wood louvers inside panel (x=dx0+1..dx1-1)
            for x in range(dx0 + 1, dx1):
                if y in (22, 24):
                    col = wood[4] if (is_left and x < dx1 - 2) else (cedar[3] if is_left else wood[3])
                else:
                    col = wood[2] if is_left else dw[3]
                c.set(x, y, col)

    # Brushed-silver vertical door pulls near the center meeting stiles
    # Left door pull at x=13, y=23..24; Right door pull at x=18, y=23..24
    for hx in (13, 18):
        c.set(hx, 23, steel[6])
        c.set(hx, 24, steel[4])
        c.set(hx + 1, 24, dw[0])  # crisp 1px pull cast shadow

    # 3) Short Tapered Wooden Feet & Under-Cabinet Shadow (y=28..29)
    c.hline(4, 28, 28, R["ink"][0])
    c.hline(5, 27, 29, R["ink"][0])
    # Left foot (x=3..5, y=28..29)
    c.set(3, 28, wood[1]); c.set(4, 28, cedar[4]); c.set(5, 28, wood[2])
    c.set(3, 29, dw[0]);   c.set(4, 29, wood[2]);  c.set(5, 29, dw[1])
    # Center support foot (x=15..16, y=28..29)
    c.set(15, 28, wood[2]); c.set(16, 28, dw[1])
    c.set(15, 29, dw[1]);   c.set(16, 29, dw[0])
    # Right foot (x=26..28, y=28..29)
    c.set(26, 28, wood[3]); c.set(27, 28, wood[1]); c.set(28, 28, dw[0])
    c.set(26, 29, dw[1]);   c.set(27, 29, dw[0])

    return c.save("jp-ogv2-in-tv-board.png")


# =============================================================================
# 6. jp-ogv2-in-ug-debris.png (16x16, 1x1) - Scattered Tunnel Debris (Walkable)
# =============================================================================
def gen_ug_debris() -> Path:
    c = Canvas(16, 16)
    conc, pav = R["concrete"], R["pavement"]
    white, cw, crm, stn = R["white"], R["coolwhite"], R["cream"], R["stone"]
    glass, ink = R["glass"], R["ink"]

    C0, C1, C2, C3, C4, C5 = conc[0], conc[1], conc[2], conc[3], conc[4], conc[5]
    PV0, PV1, PV2, PV3 = pav[0], pav[1], pav[2], pav[3]
    P4, P5, P6 = white[4], white[5], white[6]
    CW4 = cw[4]
    CR5 = crm[5]
    SN3, SN4, SN5 = stn[3], stn[4], stn[5]
    G1, G2, G3, G4, G5, G6 = glass[1], glass[2], glass[3], glass[4], glass[5], glass[6]
    S0 = ink[0]
    _ = CLEAR

    # Walkable underground scatter combining 3 distinct readable materials:
    #   1) Damp crumpled paper sheets (upper-left x=1..6,y=2..6 & lower-left x=1..5,y=10..13)
    #   2) Glinting jagged glass shards (upper-right x=10..13,y=3..5, center x=6..8,y=6..8, lower-right)
    #   3) Fractured concrete spall & rubble chips (lower-right x=9..14,y=8..12 & small pebbles)
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1 (small concrete pebble top-center x=8..9)
        [_,  _,  _,  _,  _,  _,  _,  _,  C4, C2, _,  _,  _,  _,  _,  _],
        # y=2 (damp flyer sheet 1 top edge + pebble shadow)
        [_,  _,  P5, CR5, SN5, _,  _,  _,  PV1, S0, _,  _,  _,  _,  _,  _],
        # y=3 (flyer sheet 1 with faint printed line + glinting glass shard A tip!)
        [_,  P5, SN5, C2, SN4, C3, _,  _,  _,  _,  _,  G5, P6, _,  _,  _],
        # y=4 (water-stained flyer body + angled cyan glass shard A)
        [_,  C4, SN4, SN5, C2, SN3, PV1, _,  _,  _,  G4, G6, G3, G1, _,  _],
        # y=5 (flyer curled damp edge + glass shard A base)
        [_,  _,  PV1, SN3, C2, PV0, S0, _,  _,  _,  _,  G2, G4, G1, _,  _],
        # y=6 (flyer flush shadow + center sparkling glass splinter B)
        [_,  _,  _,  S0, S0, S0, _,  P6, _,  _,  _,  _,  S0, _,  _,  _],
        # y=7 (glass splinter B body)
        [_,  _,  _,  _,  _,  _,  G5, G3, G1, _,  _,  _,  _,  _,  _,  _],
        # y=8 (small glass chip left + main fractured concrete spall top)
        [_,  _,  _,  G6, G3, _,  _,  PV0, _,  _,  C5, C4, C2, _,  _,  _],
        # y=9 (broken concrete spall lit top-left facet)
        [_,  _,  _,  _,  G1, _,  _,  _,  _,  C5, C5, C4, PV3, C1, _,  _],
        # y=10 (soaked paper scrap 2 + stepped concrete spall face)
        [_,  _,  CW4, P4, _,  _,  _,  _,  _,  C4, PV3, C3, C2, C0, S0, _],
        # y=11 (creased damp scrap 2 + concrete spall 1px dark thickness rim)
        [_,  CW4, SN5, C3, SN3, _,  _,  _,  _,  C1, C2, PV1, C0, PV0, S0, _],
        # y=12 (scrap 2 shadow + concrete chip + spall contact shadow)
        [_,  _,  PV1, SN3, PV0, _,  C5, C3, _,  _,  PV0, PV0, S0, S0, _,  _],
        # y=13 (concrete chip base + lower-right glinting glass splinter C)
        [_,  _,  _,  S0, S0, _,  PV2, C1, S0, _,  _,  _,  G6, G4, _,  _],
        # y=14
        [_,  _,  _,  _,  _,  _,  _,  S0, _,  _,  _,  _,  G2, G1, S0, _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.blit_grid(grid)
    return c.save("jp-ogv2-in-ug-debris.png")


def main() -> None:
    outputs = [
        gen_toilet_mat(),
        gen_toilet_paper(),
        gen_toilet(),
        gen_towel_rack(),
        gen_tv_board(),
        gen_ug_debris(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
