#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass pixel generator for Wave 3 Batch 09 (b09_prop-wall).

Generates 6 Gold-standard 3/4 top-down Japanese outdoor assets for `jp-city`:
  1. jp-ogv2-prop-wall-board.png    (16x32,  1x2)  - Weathered cedar plank fence (seamless horizontally)
  2. jp-ogv2-prop-wall-hedge.png    (16x32,  1x2)  - Manicured garden hedge over concrete block base (seamless horizontally)
  3. jp-ogv2-prop-wall-tsuiji.png   (16x32,  1x2)  - Temple earthen-plaster tsuijibei wall w/ kawara cap (seamless horizontally)
  4. jp-ogv2-prop-yuyake-stairs.png (240x80, 15x5) - Yanaka "Yuyake Dandan" sunset stairs w/ brick walls & dual handrails
  5. jp-ogv2-rail-xing-bars.png     (16x64,  1x4)  - Japanese fumikiri crossing post, lamps, crossbuck & striped barrier arm
  6. jp-ogv2-recipe-big-setback.png (160x224,10x14)- Multi-story Japanese commercial-residential setback building

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pure black pixels).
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
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Render a crisp 1-bit pixel glyph/icon with optional 1px drop shadow."""
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch != ".":
                        self.set(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    self.set(x0 + dx, y0 + dy, fg)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-prop-wall-board.png (16x32, 1x2)
#    Japanese Weathered Cedar Plank Fence (Yamato-bei) — Horizontally Seamless
# =============================================================================
def gen_wall_board() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    stone, flag, moss, kuro, steel = R["stone"], R["flagstone"], R["moss"], R["kuro"], R["steel"]

    # --- 1. Slanted 3/4 Dark Cedar Coping Cap Rail (Kasagi, y=4..9, x=0..15) ---
    # Back top edge (y=4)
    for x in range(16):
        c.set(x, 4, dw[1] if x != 8 else dw[0])
    # Visible 3/4 slanted top plane of weathered cedar cap board (y=5..7)
    for x in range(16):
        if x == 8:
            # Carpentry scarf-joint across the kasagi cap
            c.set(x, 5, wood[1])
            c.set(x, 6, wood[2])
            c.set(x, 7, dw[2])
        else:
            g = (x * 5 + 3) % 7
            c.set(x, 5, cedar[4] if g in (0, 2, 5) else wood[5])
            c.set(x, 6, cedar[5] if g in (1, 3, 4) else cedar[4])
            c.set(x, 7, cedar[3] if g in (0, 4) else wood[4])
    # Subtle moss/lichen patina speck on weathered cap top
    c.set(3, 5, moss[2])
    c.set(4, 5, moss[3])
    c.set(13, 6, moss[2])
    # Front lip thickness of cap rail (y=8) + deep eave overhang shadow (y=9)
    for x in range(16):
        c.set(x, 8, dw[2] if x != 8 else dw[0])
        c.set(x, 9, dw[0])

    # --- 2. Vertical Weathered Cedar Planks (Yamato-bari, y=10..25, x=0..15) ---
    # 4 planks of 4px pitch: x = [0,1,2 | 3], [4,5,6 | 7], [8,9,10 | 11], [12,13,14 | 15]
    # x=3,7,11,15 are recessed overlap shadow grooves so x=15 -> x=0 wraps seamlessly!
    plank_palettes = [
        (cedar[4], cedar[3], wood[4]),   # Plank 0: warm sunlit cedar
        (wood[5], wood[4], wood[3]),     # Plank 1: slightly deeper aged cedar
        (cedar[5], cedar[3], cha[4]),    # Plank 2: golden weathered cedar
        (cha[5], wood[4], cha[3]),       # Plank 3: warm tea-brown cedar
    ]
    for p_idx in range(4):
        bx = p_idx * 4
        c_hi, c_mid, c_sh = plank_palettes[p_idx]
        for y in range(10, 26):
            # Vertical wood grain & lower rain-splash darkening
            if y == 10:
                # Just below eave shadow
                c.set(bx, y, wood[3])
                c.set(bx + 1, y, wood[2])
                c.set(bx + 2, y, wood[1])
                c.set(bx + 3, y, dw[0])
            elif y >= 24:
                # Damp weathered bottom skirt above stone plinth
                c.set(bx, y, wood[3] if y == 24 else wood[2])
                c.set(bx + 1, y, wood[2] if y == 24 else dw[3])
                c.set(bx + 2, y, wood[1] if y == 24 else dw[2])
                c.set(bx + 3, y, dw[0])
            else:
                grain = ((y * 3) + p_idx * 5) % 6
                left_c = c_hi if grain != 0 else c_mid
                mid_c = c_mid if grain not in (1, 4) else (c_hi if grain == 1 else c_sh)
                right_c = c_sh if grain != 2 else wood[2]
                c.set(bx, y, left_c)
                c.set(bx + 1, y, mid_c)
                c.set(bx + 2, y, right_c)
                c.set(bx + 3, y, dw[1] if (y % 4 != 0) else dw[0])

    # Authentic cedar wood knots (fushi) on Plank 1 & Plank 3
    c.set(5, 13, wood[1])
    c.set(5, 12, cedar[4])
    c.set(13, 20, wood[1])
    c.set(13, 19, cha[5])
    # Damp moss hint at plank base
    c.set(2, 25, moss[1])
    c.set(10, 25, moss[2])

    # Horizontal tie-battens (oshi-buchi) at y=15..16 and y=22..23 (continuous horizontally!)
    for ry in (15, 22):
        for x in range(16):
            is_groove = (x % 4 == 3)
            c.set(x, ry, cedar[4] if not is_groove else wood[3])
            c.set(x, ry + 1, wood[2] if not is_groove else dw[2])
            # Cast 1px shadow below batten in the plank grooves
            if ry + 2 <= 25 and is_groove:
                c.set(x, ry + 2, dw[0])
        # Oxidized iron nail heads centered on each plank (x=1, 5, 9, 13)
        for nx in (1, 5, 9, 13):
            c.set(nx, ry + 1, kuro[1])
            c.set(nx, ry, steel[3] if nx in (1, 9) else cedar[5])

    # --- 3. Dressed Stone Footing (Nobe-ishi Plinth, y=26..29, x=0..15) ---
    # 8px cut stone blocks (joints at x=7 and x=15 -> seamless across 16px!)
    for x in range(16):
        is_joint = x in (7, 15)
        # y=26: 3/4 stone ledge top catching top-left sun
        c.set(x, 26, stone[2] if is_joint else (stone[5] if (x % 8) < 5 else stone[4]))
        # y=27..28: Chiseled vertical granite/Oya-stone face
        if is_joint:
            c.set(x, 27, stone[1])
            c.set(x, 28, stone[0])
        else:
            bx = x % 8
            c.set(x, 27, stone[4] if bx in (0, 1, 3) else (flag[3] if bx == 5 else stone[3]))
            c.set(x, 28, stone[3] if bx < 3 else stone[2])
        # y=29: Dark grounded stone sill
        c.set(x, 29, stone[0] if is_joint else stone[1])
    # Subtle damp moss on stone footing
    c.set(6, 28, moss[2])
    c.set(14, 28, moss[1])

    # --- 4. Seamless Opaque Ground Contact Shadow (y=30..31, x=0..15) ---
    c.hline(0, 15, 30, R["ink"][0])
    c.hline(0, 15, 31, R["ink"][1])

    return c.save("jp-ogv2-prop-wall-board.png")


# =============================================================================
# 2. jp-ogv2-prop-wall-hedge.png (16x32, 1x2)
#    Tall Manicured Japanese Residential Hedge over Concrete Block Base (Seamless)
# =============================================================================
def gen_wall_hedge() -> Path:
    c = Canvas(16, 32)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    conc, pav = R["concrete"], R["pavement"]
    wood, dw, pnk, red = R["wood"], R["darkwood"], R["pink"], R["red"]

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G1, G2, G3, G4 = grn[1], grn[2], grn[3], grn[4]
    M3, M4, M5 = moss[3], moss[4], moss[5]
    _ = CLEAR

    # Pixel-sculpted 22-row multi-cluster karikomi foliage (y=3..24, x=0..15)
    # Carefully wrapped across x=15 -> x=0 so side-by-side tiling has zero vertical seam!
    # - y=3..10: 3/4 sunlit top plane (~36% of foliage height) with 2-4px leaf clusters
    # - y=11..12: sunlit 3/4 brow ridge overhanging shaded crevices
    # - y=13..24: 3 staggered tiers of vertical leaf clusters & deep fol[0] pockets
    foliage_rows: list[list[tuple[int, int, int, int]]] = [
        # y=3: organic clipped upper leaf tips (cluster straddling 15..0, 4..6, 10..12)
        [F3, F4, _,  _,  F2, F4, F3, _,  _,  F2, F4, F5, F3, _,  _,  F2],
        # y=4: upper crown clusters
        [F5, F6, F4, F2, F4, F6, F5, F3, F2, F4, F6, F6, F4, F2, F3, F4],
        # y=5: rich sunlit 3/4 top plane - row A
        [F6, F5, F4, F3, F5, F6, M4, F4, F3, F5, F6, F5, F3, F4, F5, F5],
        # y=6: top plane leaf pocket separation
        [F4, F3, F5, F6, F5, F4, F3, F5, F6, F4, F3, F4, F5, F6, F4, F3],
        # y=7: mid-top plane w/ fresh young shoot highlights
        [F5, F4, F6, M5, F4, F3, F5, F6, F5, F3, F5, F6, F6, F5, F3, F4],
        # y=8: lower-top plane clusters
        [F4, F5, F5, F4, F2, F4, F6, F5, F4, F2, F4, F5, M4, F4, F2, F3],
        # y=9: front-top sunlit brow catching top-left sun!
        [F6, F6, F5, F3, F4, F6, F6, F5, F3, F4, F6, F5, F4, F3, F4, F5],
        # y=10: 3/4 brow lip & upper cluster undersides
        [F5, F4, F3, F1, F3, F5, F4, F3, F1, F3, F5, F4, F2, F1, F3, F4],
        # y=11: upper vertical wall — shaded pockets under brow + secondary sunlit tops
        [F3, F2, F1, F2, F4, F4, F2, F1, F2, F4, G4, F3, F1, F2, F4, F3],
        # y=12: Tier 1 vertical leaf clusters (3-5px wide)
        [F4, G3, F2, F3, F5, F4, F3, F1, F3, F5, F4, F2, F2, F4, F5, F4],
        # y=13: Tier 1 mid-body
        [F3, F2, F1, F3, F4, G3, F2, F0, F2, F4, G3, F2, F1, F3, F4, F3],
        # y=14: Tier 1 cluster undersides & deep interior pockets
        [F1, F1, F0, F2, F3, F2, F1, F1, F1, F3, F2, F1, F0, F2, F3, F2],
        # y=15: Tier 2 vertical leaf cluster tops
        [F3, F4, F3, F1, F2, F4, F4, F3, F1, F2, F4, F3, F2, F1, F2, F3],
        # y=16: Tier 2 full leaf clusters
        [F4, G3, F3, F2, F3, F4, G3, F2, F0, F3, F4, G2, F2, F1, F3, F4],
        # y=17: Tier 2 shaded undersides
        [F2, F2, F1, F0, F2, F3, F2, F1, F1, F2, F3, F2, F1, F0, F2, F3],
        # y=18: Tier 3 lower foliage cluster tops
        [F1, F3, F3, F2, F1, F2, F3, F3, F2, F0, F2, F3, F2, F2, F1, F1],
        # y=19: Tier 3 mid clusters
        [F2, F3, G2, F2, F0, F2, F3, G2, F1, F1, F3, G2, F2, F1, F0, F2],
        # y=20: Tier 3 deep shaded foliage
        [F1, F2, F1, F1, F0, F1, F2, F1, F0, F1, F2, F1, F1, F0, F1, F1],
        # y=21: Lower clipped hedge skirt
        [F1, F1, F0, F1, F2, F2, F1, F0, F1, F2, F1, F0, F1, F2, F1, F0],
        # y=22: Deep shadow under clipped skirt
        [F0, F1, F0, F0, F1, F1, F0, F0, F1, F1, F0, F0, F1, F1, F0, F0],
    ]
    for idx, row in enumerate(foliage_rows):
        y = 3 + idx
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Tiny seasonal Japanese sazanka (camellia) blossoms nestled in foliage
    c.set(5, 7, pnk[4])
    c.set(6, 7, red[3])
    c.set(13, 15, pnk[4])
    c.set(14, 15, pnk[2])

    # --- Woody Hedge Stems & Clipped Leaf Overhang (y=23..24, x=0..15) ---
    for x in range(16):
        c.set(x, 23, F0)
        c.set(x, 24, dw[0])
    # Overhanging leaf notches at y=23..24
    for lx in (0, 1, 4, 5, 9, 10, 13):
        c.set(lx, 23, F1 if lx in (1, 5, 9) else F0)
        if lx in (1, 5, 10):
            c.set(lx, 24, F0)
    # Woody stems peeking between foliage & concrete curb (x=2..3, 7..8, 12..13)
    for sx in (2, 7, 12):
        c.set(sx, 23, wood[3])
        c.set(sx, 24, wood[4] if sx != 12 else wood[3])
        c.set(sx + 1, 24, wood[1])

    # --- Low Concrete Block Base (CB-Burokku, y=25..29, x=0..15, Seamless!) ---
    # y=25: 3/4 concrete coping top ledge (mortar at x=7, 15)
    for x in range(16):
        if x in (7, 15):
            c.set(x, 25, conc[2])
        elif x in (1, 5, 10):
            # Foliage overhang shadow on ledge
            c.set(x, 25, conc[3])
        else:
            c.set(x, 25, conc[5] if (x % 8) < 4 else conc[4])

    # y=26..27: Course 1 of 8px concrete blocks (x=0..6 + mortar 7, x=8..14 + mortar 15)
    for x in range(16):
        bx = x % 8
        if bx == 7:
            c.set(x, 26, conc[1])
            c.set(x, 27, conc[1])
        else:
            # Subtle recessed block panel dimple at bx in (2, 4)
            c.set(x, 26, conc[4] if bx in (0, 1, 3) else (conc[2] if bx in (2, 4) else conc[3]))
            c.set(x, 27, conc[3] if bx not in (2, 4) else conc[2])

    # Horizontal mortar bed between block courses (staggered running bond below!)
    # y=28..29: Course 2 with running-bond mortar joints at x=3 and x=11 (wraps 12..15+0..2 = 7px!)
    for x in range(16):
        if x in (3, 11):
            c.set(x, 28, conc[1])
            c.set(x, 29, pav[0])
        else:
            c.set(x, 28, conc[2] if x in (0, 4, 8, 12) else conc[3])
            c.set(x, 29, pav[1])
    # Damp garden moss on concrete mortar
    c.set(7, 27, moss[2])
    c.set(3, 28, moss[1])
    c.set(14, 28, moss[2])

    # --- Seamless Opaque Ground Contact Shadow (y=30..31, x=0..15) ---
    c.hline(0, 15, 30, R["ink"][0])
    c.hline(0, 15, 31, R["ink"][1])

    return c.save("jp-ogv2-prop-wall-hedge.png")


# =============================================================================
# 3. jp-ogv2-prop-wall-tsuiji.png (16x32, 1x2)
#    Traditional Temple Tsuijibei Earthen-Plaster Wall w/ Ibushi Kawara Cap
# =============================================================================
def gen_wall_tsuiji() -> Path:
    c = Canvas(16, 32)
    kaw, ibu = R["kawara"], R["ibushi"]
    cream, kin, white, straw = R["cream"], R["kinari"], R["white"], R["straw"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    stone, moss = R["stone"], R["moss"]

    # --- 1. Ibushi Kawara Temple Wall Roof Cap (y=2..11, x=0..15, 4px Tile Pitch!) ---
    # y=2..4: Horizontal kanmuri-gawara / noshi-gawara ridge cap
    for x in range(16):
        is_seam = (x % 4 == 3)
        c.set(x, 2, kaw[1] if not is_seam else kaw[0])
        c.set(x, 3, ibu[6] if (x % 4 in (0, 1)) else (ibu[5] if x % 4 == 2 else ibu[3]))
        c.set(x, 4, kaw[0] if not is_seam else ibu[1])

    # y=5..9: Slanted 3/4 hongawara courses (4 courses across 16px -> 100% seamless!)
    # dx=0,1: convex round marugawara roll | dx=2,3: concave flat hiragawara pan
    for y in range(5, 10):
        for x in range(16):
            dx = x % 4
            if dx == 0:
                # Sunlit left side of round marugawara roll
                col = ibu[6] if y in (6, 8) else ibu[5]
            elif dx == 1:
                # Shaded right slope of round marugawara roll
                col = ibu[4] if y != 7 else ibu[3]
            elif dx == 2:
                # Shadowed left trench of concave hiragawara pan
                col = kaw[0] if y == 7 else kaw[1]
            else:
                # Mid-lit right side of concave hiragawara pan (horizontal tile overlap at y=7)
                col = kaw[1] if y == 7 else (ibu[3] if y < 7 else kaw[3])
            c.set(x, y, col)

    # Delicate temple roof moss tuft on one pan (x=10..11, y=7..8)
    c.set(10, 7, moss[2])
    c.set(11, 7, moss[3])
    c.set(10, 8, moss[1])

    # y=10: Nokigawara eave-end tiles (round manju-gawara crests at dx=0,1 + dark drip edge dx=2,3)
    for x in range(16):
        dx = x % 4
        if dx == 0:
            c.set(x, 10, ibu[6])
        elif dx == 1:
            c.set(x, 10, ibu[4])
        else:
            c.set(x, 10, kaw[0])

    # y=11: Deep temple eave shadow + dark cedar eave beam w/ bracket blocks
    for x in range(16):
        if x in (2, 3, 10, 11):
            c.set(x, 11, wood[2] if x in (2, 10) else wood[1])
        else:
            c.set(x, 11, dw[0])

    # --- 2. Warm Earthen-Plaster Suji-bei Wall w/ 3 Crisp White Rank Bands (y=12..25) ---
    # y=12: Cast eave shadow across top of plaster
    for x in range(16):
        c.set(x, 12, cream[1] if x not in (2, 10) else cream[0])

    # y=13..24: Warm juraku ochre-cream plaster + 3 horizontal recessed white suji stripes
    suji_rows = {15, 18, 21}
    for y in range(13, 25):
        for x in range(16):
            if y in suji_rows:
                # Crisp white lime-plaster rank stripe (suji)
                c.set(x, y, white[6] if ((x + y) % 5 != 0) else cream[6])
            elif (y - 1) in suji_rows:
                # Subtle 1px warm relief shadow directly beneath each suji band
                c.set(x, y, cream[3] if ((x + y) % 4 != 0) else straw[3])
            elif y == 13:
                c.set(x, y, cream[4])
            elif y == 24:
                # Lower dampness patina above timber base sill
                c.set(x, y, cream[2] if x not in (5, 6, 13) else straw[2])
            else:
                # Subtle organic plaster trowel texture
                tex = (x * 7 + y * 3) % 9
                c.set(x, y, cream[5] if tex in (0, 1, 2, 4, 6) else (kin[4] if tex in (3, 7) else cream[4]))

    # Subtle aged rain patina streak near base
    c.set(5, 22, cream[2])
    c.set(5, 23, cream[2])
    c.set(6, 23, kin[2])

    # y=25: Heavy dark cedar ground sill beam (dodai)
    for x in range(16):
        c.set(x, 25, wood[2] if (x % 8 != 7) else dw[1])
    c.set(1, 25, cedar[3])
    c.set(9, 25, cedar[3])

    # --- 3. Dressed Temple Granite Plinth (Kamebara / Kazura-ishi, y=26..29, x=0..15) ---
    for x in range(16):
        is_joint = x in (7, 15)
        bx = x % 8
        # y=26: Crisp sunlit granite top bevel
        c.set(x, 26, stone[3] if is_joint else (stone[6] if bx < 4 else stone[5]))
        # y=27..28: Dressed granite ashlar face
        if is_joint:
            c.set(x, 27, stone[1])
            c.set(x, 28, stone[0])
        else:
            c.set(x, 27, stone[5] if bx in (0, 1) else (stone[4] if bx < 6 else stone[3]))
            c.set(x, 28, stone[3] if bx < 4 else stone[2])
        # y=29: Grounded granite base
        c.set(x, 29, stone[0] if is_joint else stone[1])
    # Temple moss nestled along granite base
    c.set(4, 28, moss[2])
    c.set(5, 28, moss[3])
    c.set(13, 28, moss[2])

    # --- 4. Seamless Opaque Ground Contact Shadow (y=30..31, x=0..15) ---
    c.hline(0, 15, 30, R["ink"][0])
    c.hline(0, 15, 31, R["ink"][1])

    return c.save("jp-ogv2-prop-wall-tsuiji.png")


# =============================================================================
# 4. jp-ogv2-prop-yuyake-stairs.png (240x80, 15x5)
#    Tokyo Yanaka "Yuyake Dandan" Sunset Stairs (15x5 Walkable Shitamachi Stairway)
# =============================================================================
def gen_yuyake_stairs() -> Path:
    c = Canvas(240, 80)
    stone, conc, pav, flag = R["stone"], R["concrete"], R["pavement"], R["flagstone"]
    cream, kin, white = R["cream"], R["kinari"], R["white"]
    brick, roof, aka = R["brick"], R["rooftile"], R["aka"]
    org, yel, red = R["orange"], R["yellow"], R["red"]
    steel, kuro = R["steel"], R["kuro"]
    fol, grn, moss = R["foliage"], R["green"], R["moss"]

    # Geometry:
    # - Central walkable stairway spans x = 22..217 (196px wide!) with subtle 3/4 flare:
    #   Upper threshold (y=0) spans x=26..213 -> Bottom threshold (y=77) spans x=20..219!
    # - Left stepped brick & stone cheek wall: outer x=2..left_inner(y)-1
    # - Right stepped brick & stone cheek wall: right_inner(y)+1..235 (+ shadow x=236..238)
    # - Vertical layout (y=0..79):
    #   * y=0..5:   Upper street threshold landing w/ brick & granite border
    #   * y=6..35:  Upper flight — 5 broad steps (each 6px: 1px sunlit nosing, 3px granite tread, 2px shaded riser)
    #   * y=36..45: Iconic Yanaka mid-landing (10px deep) w/ warm kiln-brick inlay & granite slabs
    #   * y=46..75: Lower flight — 5 broad steps (each 6px: 1px sunlit nosing, 3px granite tread, 2px shaded riser)
    #   * y=76..77: Bottom granite curb nosing
    #   * y=78..79: Opaque ground contact shadow onto Yanaka Ginza street below

    def stair_bounds(y: int) -> tuple[int, int]:
        # Gentle 6px perspective flare from top (y=0) to bottom (y=77)
        flare = (y * 6) // 78
        return 26 - flare, 213 + flare

    def warm_tread_tone(x: int, y: int, base_bright: bool = False) -> tuple[int, int, int, int]:
        # Subtle top-left golden sunset warmth -> cooler afternoon stone toward right
        h = (x * 7 + y * 13) % 11
        if x < 95:
            if base_bright:
                return cream[6] if h < 7 else kin[5]
            return cream[4] if h in (0, 3, 7) else (stone[6] if h in (1, 5) else stone[5])
        elif x < 165:
            if base_bright:
                return stone[6] if h < 6 else cream[5]
            return stone[5] if h in (0, 2, 4, 8) else (cream[3] if h == 6 else stone[4])
        else:
            if base_bright:
                return stone[6] if h < 4 else conc[5]
            return stone[4] if h in (0, 3, 6, 9) else conc[4]

    # --- 1. Paint Upper Landing, 10 Steps, Mid-Landing & Bottom Curb ---
    # Upper street threshold (y=0..5)
    for y in range(0, 6):
        lx, rx = stair_bounds(y)
        for x in range(lx, rx + 1):
            if y == 0:
                col = stone[4] if (x % 20 != 0) else stone[2]
            elif y in (1, 2):
                # Warm sunset brick inlay band at top of Yuyake Dandan
                is_bj = (x % 8 == 0)
                col = stone[3] if is_bj else (brick[5] if x < 130 else brick[4])
            elif y in (3, 4):
                is_sj = (x % 20 == 0)
                col = stone[3] if is_sj else warm_tread_tone(x, y)
            else:
                # Crisp front nosing of top landing (y=5)
                col = warm_tread_tone(x, y, base_bright=True)
            c.set(x, y, col)

    # Helper to paint one 6px step starting at top_y (riser of previous step is above, or this step has tread + riser)
    # Each 6px band (s_y .. s_y+5):
    #   dy=0,1: Deep shaded vertical riser of the step above! (dy=0 darkest under overhang, dy=1 lower riser)
    #   dy=2,3: Horizontal granite slab tread (with staggered ashlar joints & subtle center wear)
    #   dy=4:   Warm terracotta/brass safety nosing tile strip + granite edge
    #   dy=5:   Bright sunlit front stone nosing lip overhanging next riser!
    step_starts = [6, 12, 18, 24, 30, 46, 52, 58, 64, 70]
    for s_idx, sy in enumerate(step_starts):
        joint_offset = (s_idx * 9) % 18
        for dy in range(6):
            y = sy + dy
            lx, rx = stair_bounds(y)
            for x in range(lx, rx + 1):
                is_joint = ((x + joint_offset) % 18 == 0)
                # Left cheek wall casts a 4px diagonal shadow onto left edge of step!
                in_left_wall_shadow = (x < lx + 5 - (dy // 2))
                if dy == 0:
                    # Deep riser shadow directly beneath overhanging nosing
                    col = stone[0] if (is_joint or in_left_wall_shadow) else stone[1]
                elif dy == 1:
                    # Lower vertical riser face (with mortar joint & subtle moss near walls)
                    if x < lx + 4 and ((x + s_idx) % 3 == 0):
                        col = moss[2]
                    elif x > rx - 4 and ((x + s_idx) % 4 == 0):
                        col = moss[1]
                    elif is_joint or in_left_wall_shadow:
                        col = stone[1]
                    else:
                        col = stone[2] if x < 145 else pav[2]
                elif dy in (2, 3):
                    # Horizontal granite tread
                    if in_left_wall_shadow:
                        col = stone[2] if dy == 2 else stone[3]
                    elif is_joint:
                        col = stone[3]
                    else:
                        col = warm_tread_tone(x, y)
                        if dy == 2 and ((x + s_idx * 5) % 13 == 0):
                            col = stone[3]  # subtle weathered granite speckle
                elif dy == 4:
                    # Yanaka brick/terracotta step-edge accent strip along tread front
                    if in_left_wall_shadow:
                        col = brick[2]
                    elif (x % 6) in (0, 5):
                        col = stone[4]
                    else:
                        col = roof[5] if x < 120 else brick[5]
                else:
                    # dy == 5: Crisp sunlit granite nosing lip!
                    if in_left_wall_shadow:
                        col = stone[3]
                    elif is_joint:
                        col = stone[4]
                    else:
                        col = warm_tread_tone(x, y, base_bright=True)
                c.set(x, y, col)

    # --- Mid-Landing (y=36..45, 10px deep!) ---
    # y=36..37: Riser of step 5 | y=38..44: Wide paved mid-landing w/ brick border | y=45: Bright nosing!
    for y in range(36, 46):
        lx, rx = stair_bounds(y)
        dy = y - 36
        for x in range(lx, rx + 1):
            in_left_wall_shadow = (x < lx + 5)
            is_joint = ((x + 7) % 20 == 0)
            if dy == 0:
                col = stone[0] if (is_joint or in_left_wall_shadow) else stone[1]
            elif dy == 1:
                col = stone[1] if (is_joint or in_left_wall_shadow) else stone[2]
            elif dy in (4, 5):
                # Decorative Yanaka sunset kiln-brick inlay band across mid-landing!
                if in_left_wall_shadow:
                    col = brick[2]
                elif x % 8 == 0:
                    col = cream[3]
                else:
                    col = brick[5] if ((x // 8 + dy) % 2 == 0 and x < 150) else brick[4]
            elif dy == 9:
                col = stone[3] if in_left_wall_shadow else warm_tread_tone(x, y, base_bright=True)
            else:
                if in_left_wall_shadow:
                    col = stone[3]
                elif is_joint or (dy == 7 and x % 10 == 0):
                    col = stone[3]
                else:
                    col = warm_tread_tone(x, y)
            c.set(x, y, col)

    # --- Bottom Threshold Step & Street Contact Shadow (y=76..79) ---
    for y in (76, 77):
        lx, rx = stair_bounds(y)
        for x in range(lx, rx + 1):
            is_joint = ((x + 4) % 18 == 0)
            if y == 76:
                c.set(x, y, stone[0] if is_joint else stone[1])
            else:
                c.set(x, y, stone[1] if is_joint else stone[2])
    # Full-width ground contact shadow at bottom of stairway (y=78..79)
    c.hline(3, 237, 78, R["ink"][0])
    c.hline(5, 238, 79, R["ink"][1])

    # --- 2. Stepped Masonry & Kiln-Brick Side Cheek Walls (Left & Right) ---
    # Stepped in 3 architectural tiers matching Upper Flight (y=1..27), Mid-Landing (y=25..51), Lower Flight (y=49..77)
    tiers = [
        (1, 27, 4),    # Tier 1 (upper)
        (25, 51, 3),   # Tier 2 (middle, slightly wider toward camera)
        (49, 77, 2),   # Tier 3 (lower, widest at street)
    ]

    for t_idx, (ty0, ty1, outer_margin) in enumerate(tiers):
        # --- LEFT CHEEK WALL ---
        for y in range(ty0, ty1 + 1):
            lx_inner, _ = stair_bounds(y)
            wx0 = outer_margin
            wx1 = lx_inner - 1
            local_y = y - ty0
            for x in range(wx0, wx1 + 1):
                if local_y == 0:
                    # Back/top outline of tier
                    col = brick[1] if (x not in (wx0, wx1)) else stone[1]
                elif local_y <= 6:
                    # Crisp 3/4 Top Coping Surface in Warm Kiln Brick + Granite Pier End!
                    if x in (wx0, wx1):
                        col = stone[2] if x == wx1 else brick[2]
                    elif ty0 == 1 and local_y <= 5 and x < wx0 + 8:
                        # Dressed granite corner pier cap
                        col = stone[6] if local_y <= 3 else stone[5]
                    else:
                        # Brick coping courses (4px brick pitch)
                        is_mortar = (x % 4 == 0) or (local_y == 6)
                        if local_y == 6:
                            col = brick[2]  # front lip bevel of brick coping
                        elif is_mortar:
                            col = cream[3]
                        else:
                            col = roof[5] if local_y <= 2 else (brick[5] if (x // 4) % 2 == 0 else brick[4])
                else:
                    # Vertical Masonry Face of Left Cheek Wall (running-bond stone blocks)
                    course = (y // 5)
                    is_h_mortar = (y % 5 == 0)
                    is_v_mortar = ((x + (course % 2) * 5) % 10 == 0)
                    if x == wx0:
                        col = stone[1]  # outer left material-tinted edge
                    elif x == wx1:
                        col = stone[0]  # shaded inner cheek edge facing away from top-left sun
                    elif x >= wx1 - 2:
                        # Inner cheek return bevel in shade
                        col = stone[1] if is_h_mortar else stone[2]
                    elif local_y == 7:
                        col = stone[1]  # coping overhang shadow
                    elif is_h_mortar or is_v_mortar:
                        col = stone[2]
                    else:
                        col = stone[5] if (x < wx0 + 6 and (course + x) % 3 != 0) else stone[4]
                c.set(x, y, col)

        # --- RIGHT CHEEK WALL ---
        for y in range(ty0, ty1 + 1):
            _, rx_inner = stair_bounds(y)
            wx0 = rx_inner + 1
            wx1 = 239 - outer_margin - 3  # leaves 3px on far right for 3/4 cast shadow!
            local_y = y - ty0
            for x in range(wx0, wx1 + 1):
                if local_y == 0:
                    col = brick[1] if (x not in (wx0, wx1)) else stone[1]
                elif local_y <= 6:
                    # 3/4 Top Brick Coping Surface
                    if x == wx0:
                        col = brick[3]
                    elif x == wx1:
                        col = brick[1]
                    elif ty0 == 1 and local_y <= 5 and x > wx1 - 8:
                        col = stone[5] if local_y <= 3 else stone[4]
                    else:
                        is_mortar = (x % 4 == 0) or (local_y == 6)
                        if local_y == 6:
                            col = brick[2]
                        elif is_mortar:
                            col = cream[2]
                        else:
                            col = brick[5] if local_y <= 2 else (brick[4] if (x // 4) % 2 == 0 else aka[4])
                else:
                    # Vertical Masonry Face of Right Cheek Wall:
                    # Inner cheek (wx0..wx0+2) faces top-left sunlight! Outer right edge (wx1-1..wx1) is shaded!
                    course = (y // 5)
                    is_h_mortar = (y % 5 == 0)
                    is_v_mortar = ((x + (course % 2) * 5) % 10 == 0)
                    if x == wx0:
                        col = stone[3]
                    elif x <= wx0 + 2:
                        # Sunlit inner cheek bevel!
                        col = stone[4] if is_h_mortar else stone[6]
                    elif x == wx1:
                        col = stone[0]
                    elif x == wx1 - 1:
                        col = stone[2]
                    elif local_y == 7:
                        col = stone[1]
                    elif is_h_mortar or is_v_mortar:
                        col = stone[2]
                    else:
                        col = stone[4] if ((x + course) % 4 != 0) else flag[3]
                c.set(x, y, col)

    # Right-side outer 3/4 ground shadow along right cheek wall (y=5..79)
    for y in range(5, 79):
        # Find rightmost opaque wall pixel on this row
        rx_wall = 235
        while rx_wall > 220 and c.get(rx_wall, y)[3] == 0:
            rx_wall -= 1
        c.shadow(rx_wall + 1, y, inner=True)
        c.shadow(rx_wall + 2, y, inner=True)
        c.shadow(rx_wall + 3, y, inner=False)

    # --- 3. Cozy Yanaka Patina: Trailing Ivy, Moss & Terracotta Flower Planters ---
    def draw_ivy_patch(cx: int, cy: int, w_iv: int, h_iv: int) -> None:
        for dy in range(h_iv):
            for dx in range(w_iv):
                # Scalloped organic trailing vine silhouette
                if (dx + dy * 2) % 5 == 0 and (dx in (0, w_iv - 1) or dy == h_iv - 1):
                    continue
                if dy == h_iv - 1 and dx % 3 == 1:
                    continue
                tone = (dx * 3 + dy * 5) % 7
                if dy < 2 and dx < w_iv - 2:
                    col = fol[5] if tone < 4 else fol[6]
                elif tone in (0, 3):
                    col = fol[4]
                elif tone in (1, 5):
                    col = fol[2]
                else:
                    col = fol[1] if dy > h_iv - 3 else grn[3]
                c.set(cx + dx, cy + dy, col)

    # Cascading ivy on Left Tier 1->2 step & Right Tier 2->3 step
    draw_ivy_patch(6, 22, 10, 9)
    draw_ivy_patch(223, 46, 10, 10)
    # Damp moss patches at cheek wall base corners
    draw_ivy_patch(4, 71, 6, 5)
    draw_ivy_patch(228, 72, 5, 4)

    # Cozy Sunset Marigold Terracotta Planters perched on Mid-Landing Cheek Walls!
    def draw_planter(px: int, py: int) -> None:
        # Terracotta pot (8x4 at py+3..py+6)
        c.hline(px, px + 7, py + 3, brick[5])
        c.set(px + 7, py + 3, brick[2])
        for dy in (4, 5):
            for dx in range(1, 7):
                c.set(px + dx, py + dy, brick[4] if dx < 4 else (brick[3] if dx < 6 else brick[1]))
        c.hline(px + 1, px + 6, py + 6, brick[1])
        # Lush green leaves & sunset orange/gold blossoms (py..py+2)
        leaf_coords = [
            (1, 2, fol[4]), (2, 2, fol[5]), (3, 2, fol[3]), (4, 2, fol[5]), (5, 2, fol[2]), (6, 2, fol[1]),
            (1, 1, fol[5]), (2, 1, fol[6]), (3, 1, fol[4]), (4, 1, fol[3]), (5, 1, fol[4]), (6, 1, fol[2]),
            (2, 0, fol[4]), (4, 0, fol[5]),
        ]
        for dx, dy, lc in leaf_coords:
            c.set(px + dx, py + dy, lc)
        # Warm blossoms
        c.set(px + 2, py + 1, org[5])
        c.set(px + 3, py, yel[5])
        c.set(px + 5, py + 1, red[4])
        c.set(px + 4, py + 2, org[4])

    draw_planter(9, 25)
    draw_planter(222, 25)

    # --- 4. Dual Side Steel Handrails + Iconic Central Dividing Handrail ---
    # Three rails descending from y=4 to y=74:
    #   - Left side rail (near left cheek wall: x = lx_inner + 3)
    #   - Central double-post dividing handrail (x = 119..120 — signature Yuyake Dandan center rail!)
    #   - Right side rail (near right cheek wall: x = rx_inner - 4)
    stanchion_ys = [8, 20, 33, 43, 54, 66, 74]

    def rail_xs_at(y: int) -> tuple[int, int, int]:
        lx, rx = stair_bounds(y)
        return lx + 3, 119, rx - 4

    # First draw vertical steel stanchion posts + diagonal 3/4 cast shadows on treads!
    for py_foot in stanchion_ys:
        lx_r, cx_r, rx_r = rail_xs_at(py_foot)
        for rx_pos in (lx_r, cx_r, rx_r):
            # Base flange plate on stone tread
            c.hline(rx_pos - 1, rx_pos + 1, py_foot, kuro[2])
            c.set(rx_pos - 1, py_foot, steel[3])
            # Diagonal 3/4 post shadow cast bottom-right onto stone steps (4px)
            for s_step in range(1, 5):
                sx = rx_pos + s_step
                sy = py_foot - (1 if s_step <= 2 else 0)
                cur = c.get(sx, sy)
                if cur in (stone[6], stone[5], stone[4], cream[6], cream[5], cream[4], kin[5], conc[4], conc[5]):
                    c.set(sx, sy, stone[2])
                elif cur in (brick[5], brick[4], roof[5]):
                    c.set(sx, sy, brick[2])
            # Vertical tubular steel stanchion post (6px tall from foot up to rail)
            for dy in range(1, 7):
                c.set(rx_pos, py_foot - dy, steel[4] if dy > 2 else steel[3])
                c.set(rx_pos + 1, py_foot - dy, kuro[1])

    # Continuous brushed stainless/painted handrail tubes over the stanchions (y=2..70)
    for y in range(2, 70):
        # Map rail height 6px above stair surface (y_surf = y + 6)
        y_surf = min(75, y + 6)
        lx_r, cx_r, rx_r = rail_xs_at(y_surf)
        is_landing_flat = (36 <= y_surf <= 45)
        for rx_pos in (lx_r, cx_r, rx_r):
            # Sunlit top-left stainless tube + dark steel underside edge
            c.set(rx_pos - 1, y, steel[3] if not is_landing_flat else steel[4])
            c.set(rx_pos, y, steel[6] if (y % 5 != 0) else white[6])
            c.set(rx_pos + 1, y, kuro[2] if not is_landing_flat else steel[2])

    # Curved gooseneck end-loops at top (y=2..4) and bottom (y=69..73) of all 3 rails
    for rx_top in rail_xs_at(8):
        c.hline(rx_top - 1, rx_top + 1, 2, steel[5])
        c.set(rx_top + 1, 3, kuro[2])
    for rx_bot in rail_xs_at(74):
        c.set(rx_bot, 70, steel[6])
        c.set(rx_bot + 1, 70, steel[4])
        c.set(rx_bot + 1, 71, steel[3])
        c.set(rx_bot + 1, 72, kuro[2])

    return c.save("jp-ogv2-prop-yuyake-stairs.png")


# =============================================================================
# 5. jp-ogv2-rail-xing-bars.png (16x64, 1x4)
#    Japanese Railway Crossing (Fumikiri) Warning Post, Lamps, Crossbuck & Arm
# =============================================================================
def gen_rail_xing_bars() -> Path:
    c = Canvas(16, 64)
    yel, org, red = R["yellow"], R["orange"], R["red"]
    kuro, steel, conc, stone, white = R["kuro"], R["steel"], R["concrete"], R["stone"], R["white"]

    # --- 1. Opaque Ground Contact Shadow & Concrete Foundation (y=55..63) ---
    for x in range(2, 16):
        c.shadow(x, 62, inner=(x <= 13))
    for x in range(3, 15):
        c.shadow(x, 63, inner=False)
    c.shadow(14, 60, inner=True)
    c.shadow(14, 61, inner=True)
    c.shadow(15, 61, inner=False)

    # Concrete pedestal foundation (x=2..12, y=56..61)
    # 3/4 top bevel of concrete base (y=56..57)
    c.hline(3, 11, 56, conc[5])
    c.set(2, 56, conc[3])
    c.set(12, 56, conc[2])
    c.hline(2, 12, 57, conc[4])
    c.set(2, 57, conc[5])
    c.set(12, 57, conc[1])
    # Anchor bolts on concrete pad
    c.set(3, 57, steel[3])
    c.set(10, 57, steel[2])
    # Front face of concrete foundation w/ yellow-kuro hazard corner markings (y=58..61)
    for y in range(58, 62):
        for x in range(2, 13):
            if y == 61:
                col = stone[0] if x > 3 else stone[1]
            elif x in (2, 12):
                col = conc[2] if x == 2 else conc[0]
            elif y in (58, 59) and x in (3, 4, 10, 11):
                # Hazard corner stripes on base
                col = yel[4] if ((x + y) % 2 == 0) else kuro[1]
            else:
                col = conc[3] if x < 8 else conc[2]
            c.set(x, y, col)

    # --- 2. Main Yellow & Kuro Striped Signal Mast (x=5..7, y=9..56) ---
    for y in range(9, 57):
        in_yellow_band = ((y // 4) % 2 == 0)
        if in_yellow_band:
            c.set(5, y, yel[5])
            c.set(6, y, yel[4])
            c.set(7, y, org[2])
        else:
            c.set(5, y, kuro[3])
            c.set(6, y, kuro[1])
            c.set(7, y, kuro[0])

    # Top acoustic warning bell / speaker cap (x=4..8, y=6..9)
    c.hline(5, 7, 6, steel[5])
    c.hline(4, 8, 7, steel[6])
    c.set(4, 7, steel[4])
    c.set(8, 7, steel[2])
    c.hline(4, 8, 8, steel[3])
    c.set(8, 8, kuro[1])
    c.hline(5, 7, 9, kuro[0])

    # --- 3. Motorized Barrier Housing Box (Shadanki, x=2..10, y=42..55) & Counterweight ---
    # 3/4 top lid of yellow steel motor cabinet (y=42..44)
    c.hline(3, 9, 42, kuro[1])
    c.hline(2, 10, 43, yel[5])
    c.set(2, 43, org[3])
    c.set(10, 43, kuro[1])
    c.hline(2, 10, 44, yel[4])
    c.set(2, 44, yel[5])
    c.set(10, 44, org[1])

    # Vertical cabinet body (y=45..55, x=2..10)
    for y in range(45, 56):
        for x in range(2, 11):
            if y == 55:
                col = kuro[0]
            elif x == 2:
                col = org[2] if y > 45 else yel[3]
            elif x == 10:
                col = kuro[0]
            elif x == 9:
                col = org[2]
            elif y in (47, 49, 51) and 4 <= x <= 7:
                # Louvered ventilation slots on inspection door
                col = org[1]
            else:
                col = yel[4] if x <= 5 else yel[3]
            c.set(x, y, col)
    # Silver inspection latch
    c.set(8, 50, steel[6])
    c.set(8, 51, steel[3])

    # Heavy cast-iron counterweight arm on right/bottom of pivot (x=10..15, y=46..51)
    c.rect(10, 47, 14, 50, kuro[2])
    c.hline(11, 14, 47, kuro[4])
    c.vline(14, 47, 50, kuro[0])
    c.hline(11, 14, 50, kuro[0])

    # --- 4. Raised / Steeply-Angled Yellow & Kuro Striped Barrier Arm (y=1..46, x=10..14) ---
    # Rises from pivot hub at (10..11, 44..46) up-right to tip at (12..14, 1..4)
    for y in range(1, 46):
        # Gentle steep angle: x_arm shifts from 10 (at y=45) to 13 (at y=1)
        x_arm = 10 + ((45 - y) * 3) // 44
        if y <= 3:
            # Red & white reflective tip cap of fumikiri pole!
            c.set(x_arm, y, white[6] if y == 2 else red[4])
            c.set(x_arm + 1, y, white[4] if y == 2 else red[3])
            c.set(x_arm + 2, y, kuro[1])
        else:
            # Crisp 3px alternating yellow & kuro hazard stripes
            is_yel = (((y - 4) // 3) % 2 == 0)
            if is_yel:
                c.set(x_arm, y, yel[5])
                c.set(x_arm + 1, y, yel[4])
                c.set(x_arm + 2, y, org[2])
            else:
                c.set(x_arm, y, kuro[3])
                c.set(x_arm + 1, y, kuro[1])
                c.set(x_arm + 2, y, kuro[0])

    # Circular steel pivot hub clamp at (9..12, 44..47)
    for dy in range(-1, 3):
        for dx in range(-1, 3):
            px_h, py_h = 10 + dx, 45 + dy
            if dx in (-1, 2) and dy in (-1, 2):
                continue
            if dx in (-1, 2) or dy in (-1, 2):
                c.set(px_h, py_h, kuro[1])
            else:
                c.set(px_h, py_h, steel[6] if (dx == 0 and dy == 0) else steel[4])

    # --- 5. Iconic Yellow & Kuro Crossbuck "X" Sign (y=13..23, x=1..11) ---
    # Sculpted 11x11 railway crossbuck centered at (6, 18)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            dist_diag1 = abs(dx - dy)
            dist_diag2 = abs(dx + dy)
            d = min(dist_diag1, dist_diag2)
            ax, ay = 6 + dx, 18 + dy
            if max(abs(dx), abs(dy)) == 5 and d <= 1:
                c.set(ax, ay, kuro[0])
            elif d == 2 and max(abs(dx), abs(dy)) <= 4:
                # Dark kuro border around X blades
                c.set(ax, ay, kuro[0])
            elif d <= 1 and max(abs(dx), abs(dy)) <= 4:
                # Alternating yellow & kuro chevron hazard pattern along X arms!
                band = (abs(dx) + abs(dy))
                if band in (2, 3, 6, 7):
                    c.set(ax, ay, yel[5] if dx <= 0 else yel[4])
                else:
                    c.set(ax, ay, kuro[1] if d == 0 else kuro[0])
    # Center steel mounting bolt on crossbuck
    c.set(6, 18, steel[6])

    # --- 6. Twin Red Flashing Warning Lamps (Keihoutou) + Direction Indicator (y=26..39) ---
    # Horizontal lamp crossbar bracket (y=29..30, x=2..10)
    c.hline(2, 10, 29, steel[4])
    c.hline(2, 10, 30, kuro[1])

    # Left circular hooded lamp (center 2..3, y=27..33) & Right circular hooded lamp (center 8..9, y=27..33)
    def draw_signal_lamp(lx: int, ly: int, active_bright: bool) -> None:
        # 5x6 hooded signal lamp at lx..lx+4, ly..ly+5
        # Top curved black sun-visor hood (ly..ly+1)
        c.hline(lx + 1, lx + 3, ly, kuro[3])
        c.set(lx + 1, ly, steel[4])
        c.hline(lx, lx + 4, ly + 1, kuro[0])
        # Lamp housing sides + glowing red lens (ly+2..ly+4)
        for ry in range(ly + 2, ly + 5):
            c.set(lx, ry, kuro[1])
            c.set(lx + 4, ry, kuro[0])
            for rx in range(lx + 1, lx + 4):
                if active_bright:
                    # Brightly flashing ruby-orange lamp!
                    if rx == lx + 2 and ry == ly + 3:
                        col = yel[5]
                    elif rx == lx + 2 or ry == ly + 3:
                        col = red[5]
                    else:
                        col = red[3]
                else:
                    # Alternating dimmer ruby lens w/ glass glint
                    if rx == lx + 1 and ry == ly + 2:
                        col = red[4]
                    elif rx == lx + 2 and ry == ly + 3:
                        col = red[2]
                    else:
                        col = red[1]
                c.set(rx, ry, col)
        # Bottom backing rim (ly+5)
        c.hline(lx + 1, lx + 3, ly + 5, kuro[0])

    draw_signal_lamp(0, 27, active_bright=True)
    draw_signal_lamp(7, 27, active_bright=False)

    # Compact black LED train-direction indicator box below lamps (x=3..9, y=35..39)
    c.rect(3, 35, 9, 39, kuro[0])
    c.hline(4, 8, 35, steel[3])
    c.rect(4, 36, 8, 38, kuro[1])
    # Illuminated orange left-arrow indicator inside box!
    c.set(5, 37, org[5])
    c.set(6, 37, org[4])
    c.set(6, 36, org[3])
    c.set(6, 38, org[3])

    return c.save("jp-ogv2-rail-xing-bars.png")


# =============================================================================
# 6. jp-ogv2-recipe-big-setback.png (160x224, 10x14)
#    Multi-Story Japanese Commercial-Residential Setback Building (10x14!)
# =============================================================================
def gen_big_setback() -> Path:
    c = Canvas(160, 224)
    conc, pav, asph = R["concrete"], R["pavement"], R["asphalt"]
    steel, kuro, tile, glass, kaw = R["steel"], R["kuro"], R["tile"], R["glass"], R["kawara"]
    white, cw, cream, kin = R["white"], R["coolwhite"], R["cream"], R["kinari"]
    stone, wood, cedar, dw = R["stone"], R["wood"], R["cedar"], R["darkwood"]
    brick, roof, aka = R["brick"], R["rooftile"], R["aka"]
    red, org, yel, grn, fol = R["red"], R["orange"], R["yellow"], R["green"], R["foliage"]
    blue, navy, teal, pnk = R["blue"], R["navy"], R["teal"], R["pink"]

    # =========================================================================
    # MASSING OVERVIEW (160x224, 10x14 tiles; entrance aligned to tx=4,5 = x=64..95):
    # - y=2..30,  x=22..135 : Upper Setback Penthouse 3/4 Roof (FRP water tank, elevator doghouse, AC units)
    # - y=31..60, x=22..135 : 5F Setback Residential/Studio Facade (ivory mosaic tile + 3 wide balcony windows)
    # - y=52..76, x=4..153  : 4F Stepped Setback 3/4 Terrace Deck + Potted Trees + Glass/Aluminum Balustrade
    # - y=77..109,x=4..153  : 4F Warm Buff Porcelain-Tile Facade w/ 4 Recessed Mullioned Windows & AC
    # - y=110..143,x=4..153 : 3F Rich Terracotta Renga-Tile Facade w/ Juliet Balconies + Vertical Sode-Kanban Sign
    # - y=144..221,x=4..153 : 1F Shitamachi Commercial Base:
    #     * Left (x=6..61):   Bakery & Kissaten w/ wooden fascia sign, sky-blue striped 3/4 awning & pastry showcase
    #     * Center (x=62..96): Dressed Granite Lobby Portal (tx=4,5!) w/ copper canopy, brass doors & red mat
    #     * Right (x=97..151): Stationery/Zakka Shop w/ red fascia sign, sky-blue striped awning & drink vending machine
    # - x=154..158 & y=222..223: Crisp 3/4 opaque right-side & bottom ground contact shadows
    # =========================================================================

    # --- 0. Cast Right-Side & Ground Contact Shadows First (underneath everything) ---
    # Upper penthouse right shadow (x=136..139, y=8..58)
    for y in range(8, 59):
        c.shadow(136, y, inner=True)
        c.shadow(137, y, inner=True)
        c.shadow(138, y, inner=False)
    # Main lower building right-side 3/4 shadow (x=154..158, y=58..222)
    for y in range(58, 223):
        c.shadow(154, y, inner=True)
        c.shadow(155, y, inner=True)
        c.shadow(156, y, inner=True)
        c.shadow(157, y, inner=False)
        if y >= 62:
            c.shadow(158, y, inner=False)
    # Bottom ground contact shadow along sidewalk curb (y=222..223, x=6..158)
    for x in range(6, 158):
        c.shadow(x, 222, inner=(x <= 155))
    for x in range(8, 157):
        c.shadow(x, 223, inner=False)

    # =========================================================================
    # ZONE A: UPPER SETBACK PENTHOUSE 3/4 ROOFTOP & EQUIPMENT (y=2..30, x=22..135)
    # =========================================================================
    # Outer parapet shell (x=22..135, y=5..30)
    c.rect(22, 5, 135, 30, conc[1])
    # Top/left/right parapet metal coping flashing (2px wide)
    c.hline(23, 134, 5, conc[2])
    c.hline(23, 134, 6, cw[4])
    c.vline(22, 6, 29, conc[2])
    c.vline(23, 6, 29, cw[4])
    c.vline(134, 6, 29, conc[4])
    c.vline(135, 6, 29, conc[0])

    # Inner back parapet wall visible in 3/4 view (y=7..10)
    c.rect(24, 7, 133, 9, conc[2])
    c.hline(24, 133, 10, asph[0])

    # Textured elastomeric/asphalt roof slab (x=24..133, y=11..27) w/ expansion grid seams
    for y in range(11, 28):
        for x in range(24, 134):
            if (x - 24) % 18 == 0 or (y - 11) % 8 == 0:
                col = asph[2]
            else:
                tex = (x * 11 + y * 7) % 13
                col = asph[4] if tex in (0, 3, 8) else (asph[3] if tex != 5 else pav[2])
            c.set(x, y, col)

    # Front penthouse parapet coping (y=28..30) + cornice shadow onto 5F wall
    c.hline(22, 135, 28, conc[3])
    c.hline(22, 135, 29, cw[5])
    c.set(22, 29, conc[3])
    c.set(135, 29, conc[1])
    c.hline(22, 135, 30, conc[4])

    # --- Equipment 1: Elevated FRP Cream Water Tank (Jusuikan, x=28..54, y=2..23) ---
    # Roof cast shadow under & right of tank
    c.rect(30, 18, 58, 24, asph[0])
    # Steel support frame legs (y=18..23)
    for lx in (30, 38, 46, 52):
        c.vline(lx, 18, 23, steel[3])
        c.vline(lx + 1, 18, 23, kuro[1])
    c.hline(30, 53, 20, steel[2])
    # Cubic FRP tank body (x=29..53, y=2..18): 3/4 top lid (y=2..6) + ribbed front panels (y=7..18)
    c.rect(29, 2, 53, 18, cream[1])
    c.rect(30, 3, 52, 6, cream[6])
    c.hline(30, 52, 6, cream[4])
    # Manhole inspection hatch on top of FRP tank (x=38..44, y=3..5)
    c.rect(38, 3, 44, 5, steel[4])
    c.hline(39, 43, 3, steel[6])
    # Molded modular FRP panel grid on front face (y=7..17, 3x2 panels)
    for py in (7, 13):
        for px_t in (30, 38, 46):
            pw = 6 if px_t < 46 else 6
            c.rect(px_t, py, px_t + pw, py + 4, cream[5] if px_t < 46 else cream[4])
            c.hline(px_t, px_t + pw, py, white[6] if px_t < 46 else cream[5])
            c.vline(px_t + pw, py, py + 4, cream[2])
            c.hline(px_t, px_t + pw, py + 4, cream[3])
    # Side maintenance ladder (x=27..28, y=4..22) + blue water supply pipe (x=54..56, y=10..24)
    for ly in range(4, 23):
        c.set(27, ly, steel[5])
        if ly % 3 == 0:
            c.set(28, ly, steel[4])
    c.vline(55, 11, 24, blue[4])
    c.vline(56, 11, 24, blue[2])
    c.set(55, 14, red[4])  # red shutoff valve wheel!

    # --- Equipment 2: Elevator/Stair Penthouse Doghouse (x=64..86, y=4..22) ---
    c.rect(66, 10, 90, 24, asph[0])  # roof shadow
    c.rect(64, 4, 86, 6, cw[5])       # concrete roof slab overhang
    c.hline(64, 86, 4, conc[2])
    c.hline(64, 86, 7, tile[1])
    c.rect(65, 8, 85, 22, tile[4])
    # Subtle tile coursing on doghouse + recessed steel roof-access door (x=73..80, y=11..22)
    for y in range(8, 23, 3):
        c.hline(65, 85, y, tile[3])
    c.vline(84, 8, 22, tile[2])
    c.vline(85, 8, 22, tile[0])
    c.rect(73, 11, 80, 22, steel[1])
    c.rect(74, 12, 79, 21, steel[3])
    c.hline(75, 78, 14, steel[1])
    c.hline(75, 78, 16, steel[1])
    c.set(78, 17, yel[4])  # brass door handle

    # --- Equipment 3: Twin Commercial Rooftop AC Units + Duct + TV Antenna (x=94..131) ---
    for ax in (94, 111):
        c.rect(ax + 2, 13, ax + 16, 23, asph[0])  # shadow
        c.rect(ax, 10, ax + 14, 21, cw[1])
        c.rect(ax + 1, 11, ax + 13, 12, cw[5])    # 3/4 top lid
        c.rect(ax + 1, 13, ax + 13, 20, cw[4])    # front body
        # Dark circular condenser fan grille (x=ax+2..ax+8, y=14..19)
        for fy in range(14, 20):
            for fx in range(ax + 2, ax + 9):
                if fx in (ax + 2, ax + 8) and fy in (14, 19):
                    continue
                c.set(fx, fy, kuro[0] if ((fx + fy) % 2 == 0) else kuro[2])
        c.hline(ax + 3, ax + 7, 16, steel[4])  # fan blade glint
        c.vline(ax + 5, 15, 18, steel[4])
        # Control panel louvers & green status LED on right side of AC unit
        c.set(ax + 11, 14, grn[4])
        c.hline(ax + 10, ax + 12, 16, cw[2])
        c.hline(ax + 10, ax + 12, 18, cw[2])

    # Galvanized ventilation duct in foreground of roof (x=96..124, y=23..26)
    c.rect(96, 23, 124, 24, steel[5])
    c.rect(96, 25, 124, 26, steel[3])
    for dx_s in (102, 110, 118):
        c.vline(dx_s, 23, 26, steel[2])

    # Rooftop VHF/UHF Antenna Mast on right parapet (x=128..133, y=1..14)
    c.vline(130, 1, 14, steel[5])
    c.hline(127, 133, 3, steel[4])
    c.hline(128, 132, 6, steel[4])
    c.hline(126, 134, 9, steel[3])

    # =========================================================================
    # ZONE B: 5F SETBACK RESIDENCE / STUDIO FACADE (y=31..58, x=22..135)
    # =========================================================================
    for y in range(31, 59):
        for x in range(22, 136):
            if x == 22:
                col = cream[2]
            elif x == 135:
                col = cream[0]
            elif x >= 133:
                col = cream[2]
            elif y <= 32:
                col = cream[2] if y == 31 else cream[3]  # cornice overhang shadow
            else:
                # Crisp 4x2 ivory ceramic mosaic tile coursing
                is_seam = ((y - 31) % 3 == 0) or ((x - 22) % 5 == 0)
                col = cream[4] if is_seam else (cream[5] if x < 95 else kin[4])
            c.set(x, y, col)

    # 3 Wide Recessed 5F Apartment Sliding Windows (y=35..55)
    p5_windows = [
        (30, 56, "sky"),
        (65, 92, "warm"),
        (101, 127, "curtain"),
    ]
    for wx0, wx1, style in p5_windows:
        # Deep recessed tile reveal
        c.rect(wx0, 35, wx1, 55, stone[1])
        c.hline(wx0, wx1, 35, stone[0])
        # Aluminum frame
        c.rect(wx0 + 1, 36, wx1 - 1, 54, steel[4])
        mid_x = (wx0 + wx1) // 2
        # Left & right sliding glass panes
        for px0, px1 in [(wx0 + 2, mid_x - 1), (mid_x + 1, wx1 - 2)]:
            for y in range(37, 54):
                for x in range(px0, px1 + 1):
                    if y == 41:
                        col = steel[3]  # upper transom bar
                    elif style == "warm":
                        # Warm glowing studio apartment interior!
                        if y < 41:
                            col = yel[4] if (x + y) % 3 != 0 else org[4]
                        elif x in (px0, px1):
                            col = org[3]  # warm curtain edge
                        else:
                            col = yel[5] if (y < 47 and abs(x - (px0 + px1) // 2) <= 2) else org[4]
                    elif style == "curtain":
                        if x <= px0 + 2 or x >= px1 - 2:
                            col = cream[5] if (x % 2 == 0) else cream[3]
                        else:
                            col = glass[2] if (x + y) % 7 != 0 else glass[4]
                    else:
                        # Crisp sky reflection gradient + specular band
                        diag = (x - px0) + (y - 37)
                        if diag in (4, 5):
                            col = glass[6]
                        elif diag == 6:
                            col = glass[5]
                        elif y < 44:
                            col = glass[2]
                        else:
                            col = glass[3]
                    c.set(x, y, col)

    # =========================================================================
    # ZONE C: 4F STEPPED SETBACK 3/4 TERRACE DECK & BALUSTRADE (y=53..76, x=4..153)
    # =========================================================================
    # Side wing back parapets where building steps out on left (x=4..22) and right (x=135..153)
    for sx0, sx1 in [(4, 22), (135, 153)]:
        c.rect(sx0, 53, sx1, 57, conc[2])
        c.hline(sx0 + 1, sx1 - 1, 53, conc[1])
        c.hline(sx0 + 1, sx1 - 1, 54, cw[5])

    # Continuous 3/4 Setback Terrace Patio Floor (x=5..152, y=56..70)
    for y in range(56, 71):
        for x in range(5, 153):
            # Keep 5F wall footprint intact for y <= 57, x=22..135
            if y <= 57 and 22 <= x <= 135:
                continue
            is_grid = ((x - 5) % 8 == 0) or ((y - 56) % 4 == 0)
            # Shadow right below 5F setback wall (y=58..59, x=22..137)
            if y in (58, 59) and 22 <= x <= 137:
                col = stone[2] if is_grid else stone[3]
            elif is_grid:
                col = stone[3]
            else:
                col = roof[6] if ((x // 8 + y // 4) % 2 == 0) else cream[4]
            c.set(x, y, col)

    # Side parapet walls enclosing left (x=4..5) and right (x=152..153) of terrace
    c.vline(4, 54, 76, conc[2])
    c.vline(5, 54, 70, cw[4])
    c.vline(152, 54, 70, conc[4])
    c.vline(153, 54, 76, conc[0])

    # Lush Potted Terrace Trees & Planters on the Setback Deck!
    def draw_terrace_shrub(tx: int, ty: int, tall: bool = True) -> None:
        # Brick/terracotta planter box (ty+6..ty+9)
        c.rect(tx + 1, ty + 6, tx + 8, ty + 9, brick[3])
        c.hline(tx + 1, tx + 8, ty + 6, brick[5])
        c.vline(tx + 8, ty + 6, ty + 9, brick[1])
        # Multi-cluster green canopy
        y_start = ty if tall else ty + 2
        for dy in range(y_start - ty, 6):
            for dx in range(0, 10):
                if (dx in (0, 9) and dy < 2) or (dx in (0, 9) and dy == 5):
                    continue
                if dy == (y_start - ty) and dx in (0, 1, 8, 9):
                    continue
                if dx < 5 and dy < 3:
                    col = fol[6] if (dx + dy) % 2 == 0 else fol[5]
                elif dx < 7 and dy < 5:
                    col = fol[4] if (dx + dy) % 3 != 0 else grn[3]
                else:
                    col = fol[2] if dx < 8 else fol[1]
                c.set(tx + dx, ty + dy, col)

    draw_terrace_shrub(8, 56, tall=True)
    draw_terrace_shrub(57, 57, tall=False)
    draw_terrace_shrub(95, 57, tall=False)
    draw_terrace_shrub(139, 56, tall=True)

    # Front Terrace Balustrade: Frosted Glass Panels + Aluminum Top Rail + Concrete Coping (y=67..76)
    c.hline(4, 153, 67, steel[6])  # bright aluminum top handrail!
    c.set(4, 67, steel[3])
    c.set(153, 67, kuro[1])
    for y in range(68, 72):
        for x in range(5, 153):
            if (x - 5) % 12 == 0:
                c.set(x, y, kuro[2])  # vertical stanchion post
            else:
                # Frosted blue-green safety glass balustrade panel
                c.set(x, y, glass[5] if ((x + y) % 5 == 0) else glass[4])
    # Concrete terrace slab fascia & drip cornice (y=72..76)
    c.hline(4, 153, 72, cw[5])
    c.hline(4, 153, 73, conc[5])
    c.hline(4, 153, 74, conc[4])
    c.hline(4, 153, 75, conc[2])
    c.hline(4, 153, 76, stone[1])
    c.vline(4, 72, 76, conc[2])
    c.vline(153, 72, 76, conc[0])

    # =========================================================================
    # ZONE D1: 4F WARM BUFF PORCELAIN-TILE FACADE (y=77..109, x=4..153)
    # =========================================================================
    pilaster_ranges = [(4, 11), (41, 45), (77, 81), (113, 117), (147, 153)]

    def in_pilaster(x: int) -> tuple[bool, int]:
        for idx, (p0, p1) in enumerate(pilaster_ranges):
            if p0 <= x <= p1:
                return True, x - p0
        return False, -1

    for y in range(77, 107):
        for x in range(4, 154):
            is_pil, pdx = in_pilaster(x)
            if x == 4:
                col = stone[2]
            elif x == 153:
                col = stone[0]
            elif x >= 151:
                col = stone[2]
            elif y == 77:
                col = stone[1]  # terrace cornice shadow
            elif is_pil:
                # Slightly proud vertical architectural pilaster pier
                col = cream[6] if pdx == 0 else (stone[3] if x >= 149 else cream[5])
                if (y - 77) % 6 == 0:
                    col = stone[4]
            else:
                # Recessed warm buff 4x3 porcelain tile spandrel wall
                is_seam = ((y - 77) % 3 == 0) or ((x - 4) % 4 == 0)
                col = stone[4] if is_seam else (cream[4] if x < 105 else stone[5])
            c.set(x, y, col)

    # 4 Deep-Recessed 4F Aluminum-Mullioned Windows (y=81..101)
    bays_x = [(14, 38), (48, 74), (84, 110), (120, 144)]

    def draw_mullion_window(wx0: int, wx1: int, wy0: int, wy1: int, mode: str) -> None:
        # Deep dark reveal header & left jamb + sunlit bottom concrete sill
        c.rect(wx0, wy0, wx1, wy1, stone[0])
        c.rect(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, steel[4])
        mid_x = (wx0 + wx1) // 2
        transom_y = wy0 + 6
        c.vline(mid_x, wy0 + 1, wy1 - 1, steel[5])
        c.vline(mid_x + 1, wy0 + 1, wy1 - 1, kuro[2])
        c.hline(wx0 + 1, wx1 - 1, transom_y, steel[5])

        for px0, px1 in [(wx0 + 2, mid_x - 1), (mid_x + 2, wx1 - 2)]:
            # Upper transom glass
            for y in range(wy0 + 2, transom_y):
                for x in range(px0, px1 + 1):
                    if mode == "office_lit":
                        c.set(x, y, yel[5] if (x + y) % 4 != 0 else org[4])
                    else:
                        c.set(x, y, glass[3] if (x - px0 + y - wy0) != 4 else glass[6])
            # Main lower sash glass
            for y in range(transom_y + 1, wy1 - 1):
                for x in range(px0, px1 + 1):
                    if mode == "blinds":
                        if y < transom_y + 6:
                            # Crisp horizontal venetian blinds
                            c.set(x, y, cream[5] if (y % 2 == 0) else cream[2])
                        else:
                            c.set(x, y, glass[1] if (x + y) % 6 != 0 else glass[3])
                    elif mode == "office_lit":
                        # Warm glowing office/clinic w/ ceiling light & bookshelf silhouette
                        if y == transom_y + 2 and (px0 + 2 <= x <= px1 - 2):
                            c.set(x, y, white[6])
                        elif y >= wy1 - 5 and (x - px0) % 3 == 0:
                            c.set(x, y, wood[3])
                        else:
                            c.set(x, y, yel[4] if y < wy1 - 4 else org[4])
                    elif mode == "cool_sky":
                        d = (x - px0) + (y - transom_y)
                        c.set(x, y, glass[6] if d in (5, 6) else (glass[4] if d == 7 else (glass[2] if y < wy1 - 5 else glass[1])))
                    else:  # warm_curtain
                        if x <= px0 + 2 or x >= px1 - 2:
                            c.set(x, y, kin[5] if x % 2 == 0 else kin[3])
                        else:
                            c.set(x, y, org[3] if y > wy1 - 6 else yel[3])

        # Projecting concrete windowsill (wy1..wy1+1) + shadow (wy1+2)
        c.hline(wx0 - 1, wx1 + 1, wy1, cw[5])
        c.hline(wx0 - 1, wx1 + 1, wy1 + 1, conc[3])
        c.hline(wx0, wx1 + 1, wy1 + 2, stone[2])

    modes_4f = ["blinds", "office_lit", "cool_sky", "warm_curtain"]
    for idx, (bx0, bx1) in enumerate(bays_x):
        draw_mullion_window(bx0, bx1, 81, 101, modes_4f[idx])

    # Potted greenery on Bay 1 sill & Flowerbox on Bay 4 sill + Wall AC beside Bay 3!
    for gx in (18, 25, 32):
        c.rect(gx, 99, gx + 2, 100, brick[4])
        c.rect(gx, 97, gx + 2, 98, fol[5])
        c.set(gx + 2, 98, fol[2])
    c.rect(123, 99, 141, 101, brick[3])
    for fx in range(123, 142):
        c.set(fx, 98, fol[5] if fx % 2 == 0 else fol[3])
        if fx % 4 == 1:
            c.set(fx, 97, pnk[4] if fx < 133 else yel[5])
    # Compact wall-mounted outdoor AC unit on Bay 3 right corner (x=101..111, y=95..103)
    c.rect(101, 95, 111, 103, cw[4])
    c.hline(101, 111, 95, cw[5])
    c.rect(102, 97, 106, 101, kuro[1])
    c.set(104, 99, steel[4])

    # Moulded inter-story stringcourse cornice between 4F & 3F (y=107..110)
    c.hline(4, 153, 107, cw[5])
    c.hline(4, 153, 108, conc[4])
    c.hline(4, 153, 109, conc[2])
    c.hline(4, 153, 110, brick[0])

    # =========================================================================
    # ZONE D2: 3F RICH TERRACOTTA RENGA-TILE FACADE & JULIET BALCONIES (y=111..143)
    # =========================================================================
    for y in range(111, 142):
        course = (y - 111) // 3
        is_h_seam = ((y - 111) % 3 == 0)
        for x in range(4, 154):
            is_pil, pdx = in_pilaster(x)
            if x == 4:
                col = stone[2]
            elif x == 153:
                col = brick[0]
            elif is_pil and x <= 11 or (is_pil and x >= 147):
                # Corner stone quoins / end piers
                col = stone[5] if x < 11 else (stone[3] if x < 151 else stone[2])
                if (y - 111) % 6 == 0:
                    col = stone[3] if x < 11 else stone[1]
            elif is_pil:
                # Warm brick pilaster pier
                col = brick[6] if pdx == 0 else brick[5]
                if is_h_seam:
                    col = brick[3]
            else:
                is_v_seam = ((x + (course % 2) * 3) % 6 == 0)
                if is_h_seam or is_v_seam:
                    col = brick[2]
                else:
                    h = (x * 5 + course * 7) % 7
                    col = brick[5] if h in (0, 3) else (aka[4] if h in (1, 5) else brick[4])
            c.set(x, y, col)

    # 4 Tall 3F Recessed Windows + Wrought-Iron Juliet Balconies (y=114..137)
    modes_3f = ["office_lit", "cool_sky", "blinds", "warm_curtain"]
    for idx, (bx0, bx1) in enumerate(bays_x):
        draw_mullion_window(bx0, bx1, 114, 136, modes_3f[idx])
        # Projecting dark wrought-iron Juliet balcony rail across lower window (y=129..136)
        c.hline(bx0 - 1, bx1 + 1, 129, steel[5])
        c.hline(bx0 - 1, bx1 + 1, 130, kuro[1])
        c.hline(bx0 - 1, bx1 + 1, 136, kuro[1])
        for rx_b in range(bx0, bx1 + 1, 3):
            c.vline(rx_b, 130, 136, kuro[1])

    # Projecting Illuminated Vertical Sleeve Signboard (Sode-Kanban) on Right Facade (x=145..154, y=92..136)
    # Steel mounting brackets at y=96 & y=131
    c.hline(143, 146, 96, kuro[1])
    c.hline(143, 146, 97, steel[4])
    c.hline(143, 146, 131, kuro[1])
    c.hline(143, 146, 132, steel[4])
    c.rect(146, 92, 154, 136, kuro[1])
    c.rect(147, 93, 153, 135, cream[6])
    c.vline(153, 93, 135, cream[4])
    # Top red logo emblem + crisp vertical pixel characters inside sleeve sign!
    c.rect(148, 95, 152, 101, red[4])
    c.set(150, 97, white[6])
    c.hline(149, 151, 98, white[6])
    c.set(150, 99, white[6])
    sode_glyphs = [
        # 「谷」 motif
        ["..#..", ".#.#.", "#...#", ".###.", "#...#", ".###."],
        # 「中」 motif
        ["..#..", "#####", "#.#.#", "#####", "..#..", "..#.."],
        # 「ビ」 motif
        ["#..##", "#....", "###..", "#....", "####."],
        # 「ル」 motif
        [".#.#.", ".#.#.", ".#.#.", "#..##", "..##."],
    ]
    gy = 104
    for glyph in sode_glyphs:
        c.bitmap(148, gy, glyph, navy[1])
        gy += len(glyph) + 2

    # Heavy granite commercial entablature cornice separating 3F from 1F Shopfronts (y=142..145)
    c.hline(4, 153, 142, stone[6])
    c.hline(4, 153, 143, stone[5])
    c.hline(4, 153, 144, stone[3])
    c.hline(4, 153, 145, stone[1])

    # =========================================================================
    # ZONE E: 1F BUSTLING JAPANESE SHOPFRONTS & CENTRAL LOBBY (y=146..221)
    # =========================================================================
    # Dressed Granite Structural Piers framing Left Shop (x=4..8), Central Portal (x=61..66, 91..96), Right Pier (x=149..153)
    for y in range(146, 219):
        is_course = ((y - 146) % 8 == 0)
        for p0, p1 in [(4, 8), (61, 66), (91, 96), (149, 153)]:
            for x in range(p0, p1 + 1):
                if x == 4:
                    col = stone[2]
                elif x == 153:
                    col = stone[0]
                elif x >= 151:
                    col = stone[2]
                elif is_course:
                    col = stone[3]
                else:
                    col = stone[6] if x == p0 else (stone[5] if x < p1 else stone[4])
                c.set(x, y, col)

    # Vertical PVC Rainwater Downspout along right pier (x=150..151, y=76..218 — tabako reference craft!)
    for y in range(76, 219):
        if y % 16 == 0:
            c.set(149, y, kuro[2])
            c.set(150, y, steel[5])
            c.set(151, y, kuro[2])
        else:
            c.set(150, y, steel[5])
            c.set(151, y, steel[3])

    # -------------------------------------------------------------------------
    # E1. LEFT SHOPFRONT (x=9..60, y=146..218): "PAN & COFFEE" SHitamachi Bakery
    # -------------------------------------------------------------------------
    # Signboard Fascia (x=9..60, y=146..160, 15px tall!)
    c.rect(9, 146, 60, 160, cedar[2])
    c.hline(9, 60, 146, cedar[5])
    c.hline(9, 60, 160, wood[1])
    c.rect(11, 148, 58, 158, navy[1])
    c.hline(11, 58, 148, navy[0])
    # Crisp 1x readable Japanese fascia lettering: 「パン・茶房」
    bakery_sign = [
        ".#...#.###..#....#........#..#...#######.",
        ".#..#..#..#.#....#.......#####.....#...#.",
        "#..#.......#.....#....##..#..#...#######.",
        "#..#.......#....#.....##...##....#..#....",
        "#...#.....#....#.........######..#######.",
        "...#.....#...##............#.....#..#..#.",
        "..#....##..............#..###.#.#...####.",
    ]
    c.bitmap(15, 150, bakery_sign, cream[6], shadow=org[2])
    # 3 Warm brass gooseneck sign lamps along top of bakery sign
    for lx_s in (18, 34, 50):
        c.set(lx_s, 145, kuro[2])
        c.hline(lx_s - 1, lx_s + 1, 146, yel[5])
        c.hline(lx_s - 1, lx_s + 1, 147, org[4])

    # 3/4 Striped Sky-Blue & Cream Canvas Awning (x=8..60, y=161..175 — honors "하늘색 차양"!)
    for y in range(161, 176):
        dy = y - 161
        for x in range(8, 61):
            stripe = ((x - 8) // 4) % 2
            if dy <= 10:
                # Slanted 3/4 canvas top face!
                if dy == 0:
                    col = blue[2] if stripe == 0 else white[3]
                elif stripe == 0:
                    col = glass[5] if dy in (2, 3, 4) else blue[4]
                else:
                    col = white[6] if dy in (2, 3, 4) else cream[5]
            elif dy == 11:
                # Crisp front fold crease
                col = blue[5] if stripe == 0 else white[6]
            elif dy <= 13:
                # Vertical scalloped valance skirt
                col = blue[3] if stripe == 0 else cream[4]
            else:
                # Scalloped bottom notches at y=175
                if ((x - 8) % 4) in (0, 3):
                    continue
                col = blue[2] if stripe == 0 else cream[3]
            c.set(x, y, col)
    # Cast shadow right below awning (y=176..177)
    c.rect(9, 176, 60, 177, dw[0])

    # Warm Timber Bakery Showcase & Sliding Wood-Glass Door (x=9..60, y=178..218)
    c.rect(9, 178, 60, 218, wood[2])
    # Left sliding lattice shop door (x=11..23, y=180..218)
    c.rect(11, 180, 23, 218, cedar[3])
    c.rect(12, 181, 22, 203, yel[4])  # glowing warm interior through upper door lattice!
    for gx_d in (14, 17, 20):
        c.vline(gx_d, 181, 203, wood[2])
    for gy_d in (186, 192, 198):
        c.hline(12, 22, gy_d, wood[2])
    c.set(21, 205, steel[5])  # door pull

    # Wide Illuminated Bakery Display Window (x=25..58, y=180..203) + Cedar Wainscot Dado (y=204..218)
    c.rect(25, 180, 58, 203, org[2])
    c.hline(26, 57, 181, yel[5])  # warm showcase strip light!
    c.rect(26, 182, 57, 202, org[1])
    # Two warm display shelves packed with golden breads, croissants & strawberry shortcakes!
    for sy_sh in (190, 198):
        c.hline(26, 57, sy_sh, cedar[5])
        c.hline(26, 57, sy_sh + 1, wood[2])
    # Row 1 pastries (y=186..189): golden loaves, melonpan, baguettes
    for px_p, col_top, col_b in [
        (28, yel[5], org[4]), (34, org[5], cedar[4]), (40, cream[6], yel[4]),
        (46, org[4], org[3]), (52, yel[5], org[4]),
    ]:
        c.hline(px_p, px_p + 3, 187, col_top)
        c.rect(px_p, 188, px_p + 3, 189, col_b)
    # Row 2 cakes & pastries (y=194..197): strawberry cakes & tarts!
    for px_p, icing, berry in [
        (28, white[6], red[4]), (35, yel[5], org[4]), (42, white[6], red[5]), (49, cream[5], cedar[3]),
    ]:
        c.rect(px_p, 195, px_p + 4, 197, icing)
        c.set(px_p + 2, 194, berry)
        c.hline(px_p, px_p + 4, 197, cream[4])
    # Subtle diagonal window glass glint
    for d_gl in range(6):
        c.set(27 + d_gl, 183 + d_gl, white[6])
        c.set(50 + d_gl, 183 + d_gl, cream[6])

    # Vertical fluted cedar wainscot dado below bakery window (x=25..58, y=204..218)
    c.hline(24, 59, 203, cedar[5])
    c.hline(24, 59, 204, wood[3])
    for y in range(205, 219):
        for x in range(25, 59):
            c.set(x, y, cedar[4] if (x % 3 == 0) else (cedar[3] if x % 3 == 1 else wood[2]))

    # Sidewalk wooden A-frame chalkboard menu in front of left pier (x=6..13, y=205..219)
    c.rect(6, 205, 13, 218, cedar[4])
    c.rect(7, 206, 12, 215, kuro[1])
    c.hline(8, 11, 208, yel[5])
    c.hline(8, 11, 210, white[5])
    c.hline(8, 10, 212, white[5])

    # -------------------------------------------------------------------------
    # E2. CENTRAL BUILDING LOBBY ENTRANCE (x=66..91, y=146..220 — Tile Cols 4 & 5!)
    # -------------------------------------------------------------------------
    # Upper architectural lobby spandrel & building crest above canopy (y=146..158, x=66..91)
    c.rect(66, 146, 91, 158, stone[4])
    c.rect(69, 148, 88, 156, navy[1])
    c.hline(69, 88, 148, yel[4])
    c.hline(69, 88, 156, yel[3])
    # Building address / emblem "2-14" inside brass-rimmed transom plaque
    addr_bmp = [
        "###....#.#..#",
        "..#...##.#..#",
        "###....#.####",
        "#......#....#",
        "###....#....#",
    ]
    c.bitmap(72, 150, addr_bmp, yel[5])

    # Projecting 3/4 Dark Copper / Kawara Entrance Canopy (x=60..97, y=159..170)
    c.hline(61, 96, 159, kaw[1])
    for y in range(160, 168):
        for x in range(60, 98):
            if x in (60, 97):
                col = kaw[1]
            elif (x - 60) % 5 == 0:
                col = kaw[3]  # standing-seam copper/metal roof ribs!
            else:
                col = kaw[5] if y <= 163 else kaw[4]
            c.set(x, y, col)
    # Brass-trimmed canopy fascia + warm recessed downlights underneath (y=168..171)
    c.hline(60, 97, 168, yel[4])
    c.hline(60, 97, 169, kuro[2])
    c.rect(66, 170, 91, 172, dw[0])
    for lx_c in (71, 79, 86):
        c.hline(lx_c - 1, lx_c + 1, 170, yel[5])
        c.hline(lx_c - 1, lx_c + 1, 171, org[4])

    # Glowing Transom Window (y=173..181) + Double Brass-and-Cedar Lobby Doors (x=67..90, y=182..218)
    c.rect(67, 173, 90, 181, wood[3])
    c.rect(68, 174, 89, 180, yel[4])
    c.hline(73, 84, 176, white[6])  # warm lobby chandelier glow!
    c.vline(78, 174, 180, wood[3])
    c.vline(79, 174, 180, wood[2])

    # Double Entrance Doors (left leaf x=68..78, right leaf x=79..89, y=182..217)
    c.rect(67, 182, 90, 217, cedar[3])
    c.vline(78, 182, 217, dw[1])
    c.vline(79, 182, 217, cedar[4])
    for dx0, dx1 in [(69, 76), (81, 88)]:
        # Warm inviting lobby glass panel (y=184..208) + brass kickplate (y=210..216)
        for y in range(184, 209):
            for x in range(dx0, dx1 + 1):
                diag = (x - dx0) + (y - 184)
                if diag in (6, 7):
                    col = white[6]
                elif y < 194:
                    col = yel[5]
                else:
                    col = org[4] if (x + y) % 5 != 0 else yel[4]
                c.set(x, y, col)
        # Vertical brass push handle
        hx_b = 76 if dx0 == 69 else 81
        c.vline(hx_b, 195, 203, yel[5])
        # Brass kickplate at door bottom
        c.rect(dx0, 211, dx1, 216, yel[3])
        c.hline(dx0, dx1, 211, yel[5])

    # Brass tenant directory plaque on left granite pier (x=62..65, y=186..196) & Intercom on right pier
    c.rect(62, 186, 65, 196, yel[3])
    c.rect(63, 187, 64, 195, kuro[2])
    for ty_p in (188, 190, 192, 194):
        c.hline(63, 64, ty_p, yel[5])
    c.rect(92, 190, 94, 195, steel[4])
    c.set(93, 191, grn[4])

    # -------------------------------------------------------------------------
    # E3. RIGHT SHOPFRONT (x=97..149, y=146..218): "ZAKKA & BOOKS" + VENDING MACHINE
    # -------------------------------------------------------------------------
    # Lacquered Crimson Signboard Fascia (x=97..149, y=146..160)
    c.rect(97, 146, 149, 160, aka[1])
    c.hline(97, 149, 146, yel[4])
    c.hline(97, 149, 160, aka[0])
    c.rect(99, 148, 147, 158, red[2])
    # Crisp 1x Japanese shop lettering: 「文具・本」
    zakka_sign = [
        "...#.....######........#...",
        "#######..#....#........#...",
        ".#...#...######....#######.",
        "..#.#....#....#.......###..",
        "...#.....######......#.#.#.",
        "..#.#.....#..#......#..#..#",
        "##...##..##..##....#...#...",
    ]
    c.bitmap(104, 150, zakka_sign, white[6], shadow=red[0])

    # Matching Sky-Blue & Cream 3/4 Striped Awning over Book/Zakka Window (x=97..131, y=161..175)
    for y in range(161, 176):
        dy = y - 161
        for x in range(97, 132):
            stripe = ((x - 97) // 4) % 2
            if dy <= 10:
                if dy == 0:
                    col = blue[2] if stripe == 0 else white[3]
                elif stripe == 0:
                    col = glass[5] if dy in (2, 3, 4) else blue[4]
                else:
                    col = white[6] if dy in (2, 3, 4) else cream[5]
            elif dy == 11:
                col = blue[5] if stripe == 0 else white[6]
            elif dy <= 13:
                col = blue[3] if stripe == 0 else cream[4]
            else:
                if ((x - 97) % 4) in (0, 3):
                    continue
                col = blue[2] if stripe == 0 else cream[3]
            c.set(x, y, col)
    c.rect(97, 176, 131, 177, dw[0])

    # Illuminated Book & Zakka Display Window (x=98..130, y=178..203) + Retro Teal Mosaic Tile Dado (y=204..218)
    c.rect(98, 178, 130, 203, wood[3])
    c.hline(99, 129, 179, yel[5])
    c.rect(99, 180, 129, 202, dw[1])
    for sy_b in (189, 198):
        c.hline(99, 129, sy_b, cedar[5])
        c.hline(99, 129, sy_b + 1, wood[2])
    # Colorful Japanese book spines & zakka ceramics on the two shelves!
    book_cols = [red[4], blue[4], yel[5], grn[4], cream[6], org[4], teal[4], pnk[4]]
    for bx_i, bx_pos in enumerate(range(101, 128, 2)):
        bc = book_cols[bx_i % len(book_cols)]
        bh = 5 if (bx_i % 3 != 0) else 4
        c.vline(bx_pos, 189 - bh, 188, bc)
        c.vline(bx_pos, 198 - bh, 197, book_cols[(bx_i + 3) % len(book_cols)])
    # Retro Showa/Yanaka teal ceramic tile dado (x=98..130, y=204..218 — tabako reference nod!)
    c.hline(98, 130, 203, cedar[5])
    for y in range(204, 219):
        for x in range(98, 131):
            if (x - 98) % 3 == 0 or (y - 204) % 3 == 0:
                c.set(x, y, teal[1])
            else:
                c.set(x, y, teal[4] if ((x + y) % 4 == 0) else teal[3])

    # Iconic Recessed Japanese Drink Vending Machine (Jihanki, x=132..148, y=172..218)
    c.rect(132, 172, 148, 218, kuro[0])  # recessed alcove shadow
    c.rect(133, 174, 147, 218, cw[4])    # white steel cabinet
    c.vline(147, 174, 218, cw[2])
    # Red top header banner (y=175..179)
    c.rect(134, 175, 146, 179, red[4])
    c.hline(135, 145, 177, white[6])
    # Illuminated drink sample window (x=135..145, y=181..197)
    c.rect(135, 181, 145, 197, navy[0])
    c.hline(136, 144, 182, white[6])  # fluorescent top tube
    can_cols = [red[4], blue[4], grn[4], org[4], yel[5]]
    for row_y, shift in [(184, 0), (191, 2)]:
        for ci, cx_can in enumerate(range(136, 145, 2)):
            cc = can_cols[(ci + shift) % len(can_cols)]
            c.vline(cx_can, row_y, row_y + 3, cc)
            c.set(cx_can, row_y, white[6])  # pull-tab glint
        c.hline(136, 144, row_y + 4, steel[4])  # price button bar
    # Coin slot, bill acceptor & glowing button indicator (y=200..204)
    c.rect(135, 200, 138, 203, yel[4])
    c.rect(140, 200, 145, 203, kuro[2])
    c.set(141, 201, grn[4])
    c.set(143, 201, red[4])
    # Dark drink retrieval flap at bottom (x=135..145, y=207..214)
    c.rect(135, 207, 145, 214, kuro[1])
    c.hline(136, 144, 208, steel[3])

    # -------------------------------------------------------------------------
    # E4. FULL-WIDTH GRANITE SIDEWALK CURB & CENTRAL WELCOME MAT (y=218..221)
    # -------------------------------------------------------------------------
    for y in range(218, 222):
        for x in range(4, 154):
            is_j = (x % 16 == 0)
            if y == 218:
                c.set(x, y, stone[4] if is_j else stone[6])
            elif y in (219, 220):
                c.set(x, y, stone[3] if is_j else stone[5])
            else:
                c.set(x, y, stone[1] if is_j else stone[2])

    # Red lobby welcome mat & flushed granite step centered at tx=4,5 (x=66..91, y=217..220)!
    c.rect(68, 217, 89, 220, red[2])
    c.rect(69, 218, 88, 219, red[3])
    c.hline(66, 91, 221, stone[3])

    return c.save("jp-ogv2-recipe-big-setback.png")


def main() -> None:
    outputs = [
        gen_wall_board(),
        gen_wall_hedge(),
        gen_wall_tsuiji(),
        gen_yuyake_stairs(),
        gen_rail_xing_bars(),
        gen_big_setback(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
