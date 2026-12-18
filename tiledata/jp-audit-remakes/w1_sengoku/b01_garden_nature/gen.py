#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w1_sengoku/b01_garden_nature.

Generates 6 Gold-standard 3/4 top-down RPG garden & nature objects for `sengoku-edo`:
  1. se-ogv2-rock-small.png (16x16, 1x1) - Edo garden small mossy stepping-stone cluster
  2. se-ogv2-rock-big.png   (32x32, 2x2) - Edo garden sculpted feature boulder (niwaishi)
  3. se-ogv2-azalea.png     (16x16, 1x1) - Trimmed Japanese azalea bush (tsutsuji)
  4. se-ogv2-bamboo.png     (32x48, 2x3) - Lush Edo bamboo grove cluster
  5. se-ogv2-tsukubai.png   (16x16, 1x1) - Traditional stone water basin (tsukubai)
  6. se-ogv2-well.png       (32x32, 2x2) - Traditional Edo wooden/stone well (ido)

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
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. se-ogv2-rock-small.png (16x16, 1x1) - Edo Garden Mossy Rock Cluster
# =============================================================================
def gen_rock_small() -> Path:
    c = Canvas(16, 16)
    st, fl, pv = R["stone"], R["flagstone"], R["pavement"]
    ms, fo = R["moss"], R["foliage"]
    _ = CLEAR

    S0, S1, S2, S3, S4, S5, S6 = st[0], st[1], st[2], st[3], st[4], st[5], st[6]
    L2, L3, L4, L5 = fl[2], fl[3], fl[4], fl[5]
    P0, P1, P2, P3 = pv[0], pv[1], pv[2], pv[3]
    M1, M2, M3, M4, M5 = ms[1], ms[2], ms[3], ms[4], ms[5]
    F2, F3 = fo[2], fo[3]

    # Asymmetric 3-stone Japanese garden arrangement (sute-ishi cluster):
    #   - Left-back weathered granite rock (x=1..9, y=4..12) with bright 3/4 top facet
    #   - Right nestled companion rock (x=8..14, y=6..12) separated by a mossy cleft
    #   - Front overlapping stepping cobble (x=4..10, y=10..14) + tiny pebble (x=12..13, y=12..13)
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..3 breathing room above low garden rocks
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  S2, S1, M2, _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=4: sunlit crown of primary left stone + moss cushion tip
        [_,  _,  _,  S2, S6, S5, M4, M3, S1, _,  _,  _,  _,  _,  _,  _],
        # y=5: broad 3/4 top plane of primary rock + mossy saddle
        [_,  _,  S2, S6, S6, S5, L5, M5, M3, S1, S2, S1, _,  _,  _,  _],
        # y=6: top facet bevel + right rock sunlit top shoulder
        [_,  S2, S5, S5, L4, S4, M4, F3, M2, P0, S5, L5, S4, S1, _,  _],
        # y=7: chiseled brow ridge on left rock + top plane of right rock
        [_,  S1, S4, L4, S5, S3, S2, M3, P0, S5, S5, L4, S4, P2, S0, _],
        # y=8: shaded vertical facet of left rock + right rock brow
        [_,  S1, S3, P3, S2, P2, S1, P0, S2, S4, L4, S3, P2, P1, S0, _],
        # y=9: front cobble sunlit rim overlapping main cleft
        [_,  S0, P2, S2, S1, S5, S6, L5, S4, S1, P2, P2, P1, S0, _,  _],
        # y=10: front cobble 3/4 top face + moss tuft on right rock base
        [_,  _,  S0, P1, S5, S6, L4, S4, M4, M3, S1, M2, M1, S0, _,  _],
        # y=11: front cobble vertical face + tiny satellite pebble top
        [_,  _,  M3, M2, S3, L3, S3, P2, M3, F2, S0, _,  S4, S2, _,  _],
        # y=12: lower chiseled rock faces & damp base moss
        [_,  _,  M1, S0, S2, P2, P1, S1, M1, S0, _,  _,  S1, S0, _,  _],
        # y=13: grounded front cobble base
        [_,  _,  _,  _,  S0, S1, S0, S0, _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Ground contact shadow (bottom-right, strictly binary alpha)
    for sx, sy, inner in [
        (14, 9, True), (14, 10, True), (15, 10, False),
        (13, 11, True), (14, 11, False),
        (10, 12, True), (11, 12, True), (14, 12, True),
        (3, 13, True), (9, 13, True), (10, 13, True), (11, 13, False), (13, 13, True), (14, 13, False),
        (5, 14, True), (6, 14, True), (7, 14, True), (8, 14, True), (9, 14, False), (10, 14, False),
    ]:
        c.shadow(sx, sy, inner=inner)

    return c.save("se-ogv2-rock-small.png")


# =============================================================================
# 2. se-ogv2-rock-big.png (32x32, 2x2) - Edo Garden Feature Boulder (Niwaishi)
# =============================================================================
def gen_rock_big() -> Path:
    c = Canvas(32, 32)
    st, fl, pv, cn, asp = R["stone"], R["flagstone"], R["pavement"], R["concrete"], R["asphalt"]
    ms, fo = R["moss"], R["foliage"]

    # --- Ground Contact Shadow (bottom & right-side overhang) ---
    for y in range(26, 31):
        for x in range(3, 31):
            if y == 30 and (x < 6 or x > 28):
                continue
            if y == 29 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 28 and x <= 28))
    for y in range(19, 27):
        c.shadow(29, y, inner=(y >= 22))
        if y >= 21:
            c.shadow(30, y, inner=False)

    # --- 1) Primary Tall Landscape Boulder Peak (x=5..22, y=3..26) ---
    # Sculpted polygonal silhouette (asymmetric mountain-stone keiseki profile)
    peak_spans = {
        3:  (10, 15),
        4:  (8, 17),
        5:  (7, 19),
        6:  (6, 20),
        7:  (6, 21),
        8:  (5, 21),
        9:  (5, 22),
        10: (5, 22),
        11: (5, 22),
        12: (5, 22),
        13: (5, 21),
        14: (5, 21),
        15: (5, 21),
        16: (5, 21),
        17: (5, 20),
        18: (5, 20),
        19: (6, 20),
        20: (6, 20),
        21: (6, 19),
        22: (7, 19),
        23: (7, 19),
        24: (8, 19),
        25: (8, 18),
        26: (9, 18),
    }
    for y, (x0, x1) in peak_spans.items():
        for x in range(x0, x1 + 1):
            # Material-tinted stone contour
            if y == 3 or (y == 4 and x in (x0, x1)) or (y == 5 and x in (x0, x1)):
                c.set(x, y, st[2] if x < 14 else st[1])
                continue
            if x == x0:
                c.set(x, y, st[2] if y < 13 else st[1])
                continue
            if x == x1:
                c.set(x, y, st[0])
                continue
            if y == 26:
                c.set(x, y, st[0])
                continue

            # 3/4 Top Sloping Stratified Crown Plane (y=4..12)
            # Brow line steps organically across x: higher on left, dipping toward saddle on right
            brow_y = 11 if x < 10 else (12 if x < 16 else 10)
            if y <= brow_y:
                # Diagonal rock fracture plane dividing upper-left table from central slope
                diag_seam = (x - y == 6)
                if diag_seam:
                    col = st[3] if y < 8 else pv[3]
                elif x + y <= 16:
                    col = st[6] if ((x + y) % 3 != 0) else cn[6]
                elif x + y <= 21:
                    col = st[5] if ((x * 2 + y) % 4 != 0) else fl[5]
                elif x < 17:
                    col = st[4] if (y != brow_y) else st[5]  # sunlit front brow!
                else:
                    col = fl[4] if y < 9 else pv[3]
                c.set(x, y, col)
            else:
                # Sculpted Vertical South Cliff Face (y > brow_y) with 3 angular facets + strata cracks
                fissure_1 = (x == 11 + (y - 12) // 4)
                fissure_2 = (x == 16 + (y - 12) // 5)
                strata_band = (y in (15, 19, 23))
                if fissure_1:
                    col = pv[1] if y < 20 else st[0]
                elif fissure_2:
                    col = st[0]
                elif x < 11 + (y - 12) // 4:
                    # Left sunlit-angled vertical facet
                    col = st[4] if (y <= 14 and not strata_band) else (fl[3] if not strata_band else st[2])
                elif x < 16 + (y - 12) // 5:
                    # Center front vertical facet
                    if y <= 14:
                        col = pv[3]
                    elif strata_band:
                        col = pv[1]
                    else:
                        col = st[3] if ((x + y) % 3 == 0) else pv[2]
                else:
                    # Deep shaded right cliff recess
                    col = pv[1] if y < 19 else asp[1]
                c.set(x, y, col)

    # Crisp specular mineral highlights along top-left chiseled edges
    for hx, hy in [(9, 4), (10, 4), (7, 6), (8, 11), (9, 11), (12, 12), (13, 12)]:
        c.set(hx, hy, st[6])

    # --- 2) Right Stepped Terrace Shoulder Boulder (x=17..28, y=10..27) ---
    right_spans = {
        10: (19, 24),
        11: (18, 26),
        12: (17, 27),
        13: (17, 28),
        14: (17, 28),
        15: (17, 28),
        16: (17, 28),
        17: (17, 28),
        18: (17, 28),
        19: (18, 28),
        20: (18, 28),
        21: (18, 28),
        22: (18, 28),
        23: (18, 27),
        24: (18, 27),
        25: (19, 27),
        26: (19, 26),
        27: (20, 25),
    }
    for y, (x0, x1) in right_spans.items():
        for x in range(x0, x1 + 1):
            if y == 10 or (y == 11 and x in (x0, x1)):
                c.set(x, y, st[1])
                continue
            if x == x0 and y >= 15:
                # Deep vertical overhang crevice between main peak and right shoulder
                c.set(x, y, pv[0] if y < 23 else st[0])
                continue
            if x == x1 or y == 27:
                c.set(x, y, st[0])
                continue

            # 3/4 Top Ledge of Right Shoulder (y=11..16)
            if y <= 16:
                if x < 22 and y <= 14:
                    col = st[5] if ((x + y) % 2 == 0) else fl[5]
                elif y == 16 and x < 25:
                    col = st[5] if x < 22 else fl[4]  # crisp 3/4 ledge lip
                elif x >= 25:
                    col = pv[3] if y < 15 else pv[2]
                else:
                    col = st[4] if ((x + y) % 3 != 0) else fl[4]
                c.set(x, y, col)
            else:
                # Shaded vertical south-east cliff of right terrace (y=17..26)
                crack = (x == 23 and 18 <= y <= 24) or (y == 21 and 20 <= x <= 26)
                if crack:
                    col = st[0]
                elif x < 23:
                    col = pv[2] if y < 21 else (st[2] if y < 24 else pv[1])
                else:
                    col = pv[1] if y < 22 else asp[1]
                c.set(x, y, col)

    # --- 3) Front-Left Companion Foot Stone (Soe-ishi, x=2..13, y=18..28) ---
    foot_spans = {
        18: (5, 10),
        19: (3, 12),
        20: (2, 13),
        21: (2, 13),
        22: (2, 13),
        23: (2, 13),
        24: (2, 13),
        25: (3, 13),
        26: (3, 12),
        27: (4, 11),
        28: (5, 10),
    }
    # Cast shadow / dark cleft behind companion stone onto main cliff
    c.hline(5, 12, 17, st[0])
    c.vline(13, 19, 25, st[0])

    for y, (x0, x1) in foot_spans.items():
        for x in range(x0, x1 + 1):
            if y == 18:
                c.set(x, y, st[1])
            elif x == x0:
                c.set(x, y, st[2] if y <= 22 else st[1])
            elif x == x1 or y == 28:
                c.set(x, y, st[0])
            elif y <= 22:
                # Sunlit 3/4 flat stepping-top of companion boulder
                if x + y <= 25:
                    col = st[6]
                elif y == 22 and x < 10:
                    col = st[5]
                elif x < 10:
                    col = fl[5] if ((x + y) % 2 == 0) else st[5]
                else:
                    col = fl[4]
                c.set(x, y, col)
            else:
                # Front chiseled face (y=23..27)
                if x == 8 and y >= 24:
                    col = pv[1]
                elif x < 8:
                    col = st[3] if y <= 24 else (fl[2] if y == 25 else pv[2])
                else:
                    col = pv[2] if y <= 24 else pv[1]
                c.set(x, y, col)

    # --- 4) Mid-Front Wedge Cobble (x=12..19, y=24..28) & Right Garden Pebbles (x=24..28, y=26..29) ---
    for y in range(24, 29):
        for x in range(12, 20):
            if (y == 24 and x in (12, 18, 19)) or (y == 28 and x in (12, 19)):
                continue
            if y == 24 or x == 12:
                c.set(x, y, st[1])
            elif x == 19 or y == 28:
                c.set(x, y, st[0])
            elif y == 25:
                c.set(x, y, st[5] if x < 16 else fl[4])
            elif y == 26:
                c.set(x, y, fl[3] if x < 16 else pv[2])
            else:
                c.set(x, y, pv[1])

    # Pair of small river pebbles at bottom-right (x=24..28, y=26..29)
    pebble_px = [
        (25, 26, st[4]), (26, 26, st[5]), (27, 26, st[2]),
        (24, 27, st[2]), (25, 27, fl[4]), (26, 27, pv[2]), (27, 27, st[0]),
        (25, 28, st[0]), (26, 28, st[0]), (28, 27, st[4]), (29, 27, st[1]),
        (28, 28, pv[1]), (29, 28, st[0]),
    ]
    for px_x, px_y, pcol in pebble_px:
        c.set(px_x, px_y, pcol)

    # --- 5) Lush Velvety Sugigoke Moss Patches (organic cushions in damp rock clefts) ---
    # Patch A: Upper crown saddle moss cushion (x=12..19, y=5..9)
    moss_a = [
        (13, 5, ms[4]), (14, 5, ms[5]), (15, 5, ms[3]),
        (12, 6, ms[4]), (13, 6, ms[5]), (14, 6, ms[4]), (15, 6, fo[4]), (16, 6, ms[3]), (17, 6, ms[2]),
        (13, 7, ms[3]), (14, 7, fo[3]), (15, 7, ms[4]), (16, 7, ms[3]), (17, 7, fo[2]), (18, 7, ms[1]),
        (15, 8, ms[2]), (16, 8, fo[2]), (17, 8, ms[2]), (18, 8, ms[1]),
    ]
    # Patch B: Terrace joint moss pocket where right shoulder meets cliff (x=16..22, y=10..14)
    moss_b = [
        (17, 10, ms[3]), (18, 10, ms[4]),
        (16, 11, ms[4]), (17, 11, ms[5]), (18, 11, fo[4]), (19, 11, ms[3]),
        (16, 12, ms[3]), (17, 12, fo[3]), (18, 12, ms[4]), (19, 12, ms[3]), (20, 12, ms[2]),
        (17, 13, ms[2]), (18, 13, fo[2]), (19, 13, ms[2]), (20, 13, ms[1]),
    ]
    # Patch C: Lower damp crevice between companion stone and cliff (x=9..15, y=20..25)
    moss_c = [
        (11, 20, ms[4]), (12, 20, ms[3]),
        (10, 21, ms[5]), (11, 21, ms[4]), (12, 21, fo[3]), (13, 21, ms[2]),
        (11, 22, ms[3]), (12, 22, fo[2]), (13, 22, ms[3]), (14, 22, ms[2]),
        (12, 23, ms[2]), (13, 23, ms[1]), (14, 23, fo[2]), (15, 23, ms[1]),
        # Damp base moss tufts along bottom edges
        (4, 26, ms[3]), (5, 26, ms[2]), (5, 27, ms[1]),
        (20, 25, ms[3]), (21, 25, ms[4]), (22, 25, ms[2]),
        (20, 26, ms[2]), (21, 26, fo[2]), (22, 26, ms[1]), (23, 26, ms[1]),
    ]
    for mx, my, mcol in moss_a + moss_b + moss_c:
        c.set(mx, my, mcol)

    return c.save("se-ogv2-rock-big.png")


# =============================================================================
# 3. se-ogv2-azalea.png (16x16, 1x1) - Trimmed Japanese Azalea Bush (Tsutsuji)
# =============================================================================
def gen_azalea() -> Path:
    c = Canvas(16, 16)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    pnk, red = R["pink"], R["red"]
    wood, dw = R["wood"], R["darkwood"]
    _ = CLEAR

    # --- Ground Contact Shadow (y=13..15) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for x in range(4, 14):
        c.shadow(x, 15, inner=False)
    for y in range(10, 14):
        c.shadow(14, y, inner=(y >= 12))
        if y >= 11:
            c.shadow(15, y, inner=False)

    # --- Gnarled Azalea Woody Stems Under Lower Foliage Skirt (y=12..14) ---
    c.rect(3, 12, 12, 13, fol[0])
    for sx, top_c, bot_c in [(4, wood[4], wood[2]), (7, wood[3], wood[1]), (10, wood[3], dw[1])]:
        c.set(sx, 12, top_c)
        c.set(sx, 13, top_c)
        c.set(sx + 1, 13, wood[1])
        c.set(sx, 14, bot_c)

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G2, G3, M4 = grn[2], grn[3], moss[4]
    # Vibrant Satsuki Azalea blossom tones: sunlit blush, rose-pink, coral, deep magenta throat
    P1, P2, P3, P4, P5 = pnk[1], pnk[2], pnk[3], pnk[4], pnk[5]
    C4 = red[4]  # warm coral-vermilion azalea accent

    # Multi-lobed trimmed Satsuki Azalea (NOT a round flat ball: wider 3-cushion silhouette
    # with layered 2-4px leaf tufts + 5 structured multi-tone blossom clusters!)
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0: airy garden clearance
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1: irregular multi-lobed karikomi crown tips
        [_,  _,  _,  F2, F3, F2, _,  F2, P3, P2, _,  _,  _,  _,  _,  _],
        # y=2: sunlit top crown + upper-right blossom cluster #1
        [_,  _,  F2, F5, F6, F5, F3, P4, P5, P4, F4, F2, _,  _,  _,  _],
        # y=3: sunlit 3/4 top canopy + left blossom cluster #2
        [_,  F2, P4, P5, F5, F6, M4, F4, P3, C4, F5, F4, F2, _,  _,  _],
        # y=4: broad 3-lobe upper cushion with deep leaf-pocket separations
        [F2, F4, P5, C4, P3, F4, F3, F5, F6, F4, P4, P5, F3, F1, _,  _],
        # y=5: sunlit 3/4 front brow of azalea mound + right blossom cluster #3
        [F2, F5, F6, P3, F5, P4, P5, F5, F4, F2, P3, C4, P2, F2, F0, _],
        # y=6: brow transition ridge + lush front-left blossom cluster #4
        [F1, F4, F5, F3, P4, P5, C4, P3, F3, F4, F4, P2, F3, F1, F0, _],
        # y=7: upper shaded vertical foliage wall with flower throats & leaf lobes
        [F1, F3, G3, F2, P3, P2, P3, F2, F1, F3, G3, F2, F2, F1, F0, _],
        # y=8: mid vertical wall + lower-right shaded blossom cluster #5
        [F0, F2, F4, F3, F1, F3, F4, P4, P3, F2, F1, P3, P2, F1, F0, _],
        # y=9: rich lower leaf pockets & shaded magenta petal undersides
        [F0, F2, F3, F1, F2, G2, F3, P2, P1, F2, F3, P1, F2, F0, _,  _],
        # y=10: scalloped lower foliage overhang clusters
        [_,  F0, F1, F2, F1, F2, F2, F1, F0, F2, F2, F1, F1, F0, _,  _],
        # y=11: irregular bottom leaf skirt casting shadow over gnarled stems
        [_,  _,  F0, F1, F0, F1, F1, F0, _,  F0, F1, F0, F0, _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Natural lower leaf notches overlapping stems at y=12
    for lx, lcol in [(2, F0), (3, F1), (5, F1), (6, F0), (9, F1), (11, F0), (12, F0)]:
        c.set(lx, 12, lcol)

    return c.save("se-ogv2-azalea.png")


# =============================================================================
# 4. se-ogv2-bamboo.png (32x48, 2x3) - Lush Edo Bamboo Grove Cluster
# =============================================================================
def gen_bamboo() -> Path:
    c = Canvas(32, 48)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    straw, wood, dw, soil = R["straw"], R["wood"], R["darkwood"], R["soil"]
    st = R["stone"]

    # --- 1) Ground Contact Shadow & Mossy Grove Mound Base (y=41..47) ---
    for y in range(43, 47):
        for x in range(4, 29):
            if y == 46 and (x < 7 or x > 26):
                continue
            if y == 43 and (x < 6 or x > 27):
                continue
            c.shadow(x, y, inner=(y <= 45 and 6 <= x <= 26))

    # Mossy garden soil & fallen dry bamboo sheath litter at base (x=5..26, y=42..45)
    for y in range(42, 46):
        for x in range(5, 27):
            if y == 42 and (x < 7 or x > 24):
                continue
            if y == 45 and (x < 6 or x > 25):
                continue
            if y == 45:
                c.set(x, y, moss[0] if x % 3 != 0 else soil[0])
            elif (x + y) % 7 == 0:
                c.set(x, y, straw[2])  # fallen bamboo leaf fleck
            elif x < 14 and y <= 43:
                c.set(x, y, moss[3] if (x + y) % 2 == 0 else fol[3])
            else:
                c.set(x, y, moss[2] if (x + y) % 2 == 0 else moss[1])

    # Small mossy garden stone on left foot of grove (x=4..8, y=41..44)
    rock_px = [
        (5, 41, st[5]), (6, 41, st[4]), (7, 41, st[2]),
        (4, 42, st[2]), (5, 42, st[5]), (6, 42, st[3]), (7, 42, st[1]), (8, 42, st[0]),
        (4, 43, st[1]), (5, 43, st[2]), (6, 43, st[1]), (7, 43, moss[2]), (8, 43, st[0]),
        (5, 44, st[0]), (6, 44, st[0]),
    ]
    for rx, ry, rcol in rock_px:
        c.set(rx, ry, rcol)

    # --- 2) Staggered 6-Culm Jointed Bamboo Grove (back-to-front depth!) ---
    # Helper to paint a segmented cylindrical bamboo culm with pale nodes (fushi)
    def draw_culm(
        x0: int,
        width: int,
        y_top: int,
        y_bot: int,
        cols: list[tuple[int, int, int, int]],
        node_ys: list[int],
        is_back: bool = False,
    ) -> None:
        for y in range(y_top, y_bot + 1):
            # Slight organic taper/lean near top on outer culms
            dx_lean = 0
            if x0 <= 6 and y < 26:
                dx_lean = -1 if y < 22 else 0
            elif x0 >= 24 and y < 25:
                dx_lean = 1 if y < 22 else 0
            xx = x0 + dx_lean

            if y in node_ys:
                # Prominent pale bamboo node ridge (fushi)
                if is_back:
                    for dx in range(width):
                        c.set(xx + dx, y, moss[3] if dx == 0 else fol[2])
                else:
                    c.set(xx, y, straw[5])
                    if width == 3:
                        c.set(xx + 1, y, straw[4])
                        c.set(xx + 2, y, moss[2])
                    else:
                        c.set(xx + 1, y, straw[3])
                continue

            if (y - 1) in node_ys:
                # Crisp dark ring right below each bamboo joint!
                for dx in range(width):
                    c.set(xx + dx, y, fol[0] if is_back else (fol[1] if dx == 0 else fol[0]))
                continue

            # Cylindrical culm internode shading (brighter just above a node!)
            near_node_below = (y + 1) in node_ys
            for dx in range(width):
                col = cols[dx]
                if near_node_below and dx == 0 and not is_back:
                    col = moss[5]
                c.set(xx + dx, y, col)

    # Back-layer recessed dark culms (3 culms for deep grove parallax)
    draw_culm(8,  2, 18, 43, [fol[2], fol[0]], [23, 29, 35, 41], is_back=True)
    draw_culm(14, 2, 14, 43, [grn[2], fol[0]], [20, 26, 32, 38], is_back=True)
    draw_culm(21, 2, 16, 43, [fol[2], fol[0]], [22, 28, 34, 40], is_back=True)

    # Fine diagonal nodal branchlets & mid-stem bamboo leaf sprigs (y=24..35)
    mid_sprigs = [
        # Left outer sprig off culm at y=29..32
        (4, 29, fol[3]), (3, 28, fol[5]), (2, 28, fol[6]), (3, 29, fol[4]), (2, 29, fol[2]),
        (4, 34, fol[2]), (3, 35, fol[4]), (2, 36, fol[3]),
        # Center interstitial leaf tuft at y=26..28
        (13, 26, fol[4]), (14, 25, fol[5]), (15, 26, fol[3]), (13, 27, fol[2]),
        # Right outer sprig off culm at y=27..31
        (27, 28, fol[3]), (28, 27, fol[4]), (29, 28, fol[5]), (30, 29, fol[3]),
        (28, 28, fol[2]), (29, 29, fol[1]),
    ]
    for sx, sy, scol in mid_sprigs:
        c.set(sx, sy, scol)

    # Foreground hero culms (4 crisp sunlit jointed culms!)
    # Culm 1: Left slender culm (x=6..7)
    draw_culm(6,  2, 19, 43, [fol[5], fol[2]], [25, 31, 37])
    c.vline(5, 23, 41, fol[1])  # crisp soft left contour on outer culm
    # Culm 2: Center-left tall hero culm (3px wide, x=10..12)
    draw_culm(10, 3, 13, 44, [fol[6], fol[4], fol[1]], [19, 25, 31, 37, 43])
    # Culm 3: Center-right tall hero culm (3px wide, x=17..19)
    draw_culm(17, 3, 12, 44, [moss[5], fol[4], fol[1]], [17, 23, 29, 35, 41])
    c.vline(20, 18, 43, fol[0])  # deep shadow edge beside right of center hero culm
    # Culm 4: Right foreground culm (2px wide, x=24..25)
    draw_culm(24, 2, 18, 43, [fol[4], fol[2]], [24, 30, 36, 42])
    c.vline(26, 22, 43, fol[0])

    # Cast canopy shadow on upper 2px of culms right beneath foliage skirt
    for cx_s in range(6, 27):
        for cy_s in (20, 21, 22):
            cur = c.get(cx_s, cy_s)
            if cur in (fol[6], fol[5], moss[5], straw[5]):
                c.set(cx_s, cy_s, fol[2])
            elif cur in (fol[4], straw[4]):
                c.set(cx_s, cy_s, fol[1])

    # Iconic Edo Young Bamboo Shoot (Takenoko) sprouting at front-right base (x=21..24, y=39..44)
    takenoko = [
        (22, 39, straw[5]),
        (22, 40, straw[4]), (23, 40, wood[2]),
        (21, 41, wood[3]),  (22, 41, straw[5]), (23, 41, wood[2]),
        (21, 42, straw[4]), (22, 42, wood[3]),  (23, 42, wood[1]), (24, 42, dw[0]),
        (21, 43, wood[2]),  (22, 43, straw[3]), (23, 43, dw[1]),   (24, 43, dw[0]),
        (21, 44, dw[1]),    (22, 44, dw[0]),    (23, 44, dw[0]),
    ]
    for tx, ty, tcol in takenoko:
        c.set(tx, ty, tcol)

    # --- 3) Lush Multi-Layered Lanceolate Bamboo Canopy (y=1..24, x=1..30) ---
    # Helper that paints a feathery bamboo frond cluster: an organic core + radiating
    # pointed lanceolate leaf blades (diagonal/drooping strokes, NEVER round balls!)
    def paint_bamboo_cluster(
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        lit_bias: int = 0,
    ) -> None:
        # 1. Deep shadow backing & mid-foliage body with serrated organic boundary
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                x, y = cx + dx, cy + dy
                # Serrated bamboo-spray metric (creates feathery diagonal notches)
                notch = ((dx * 3 + dy * 5) % 4 == 0)
                norm = (dx * dx) / max(1.0, rx * rx) + (dy * dy) / max(1.0, ry * ry)
                if norm > (0.92 if notch else 1.08):
                    continue
                if norm > 0.78:
                    # Outer contour: sunlit top-left leaf tips vs dark bottom-right tips
                    if dx + dy < -2 and lit_bias >= 0:
                        c.set(x, y, fol[3])
                    elif dy >= 1 or dx >= rx - 1:
                        c.set(x, y, fol[0])
                    else:
                        c.set(x, y, fol[1])
                else:
                    # Interior layered leaf pocket shading
                    illum = -(dx * 0.9 + dy * 1.25) + lit_bias * 1.6
                    stripe = (dx + dy * 2) % 3  # diagonal lanceolate leaf rhythm!
                    if illum > 2.8:
                        col = fol[6] if stripe != 0 else moss[5]
                    elif illum > 1.0:
                        col = fol[5] if stripe == 1 else fol[4]
                    elif illum > -1.2:
                        col = fol[4] if stripe == 0 else (grn[3] if stripe == 1 else fol[3])
                    elif illum > -3.0:
                        col = fol[2] if stripe != 2 else fol[1]
                    else:
                        col = fol[1] if stripe == 0 else fol[0]
                    c.set(x, y, col)

        # 2. Crisp pointed lanceolate leaf blades shooting outward from cluster edges!
        blades = [
            # Top-left sunlit arching blades
            (-rx, -1, -1, 0, fol[5], fol[6]),
            (-rx + 1, -ry + 1, -1, -1, fol[5], moss[5]),
            (0, -ry, -1, -1, fol[4], fol[5]),
            # Drooping left lanceolate blades
            (-rx, 1, -1, 1, fol[4], fol[3]),
            (-rx + 1, ry - 1, -1, 1, fol[3], fol[2]),
            # Drooping right lanceolate blades
            (rx, 0, 1, 1, fol[3], fol[2]),
            (rx - 1, -ry + 2, 1, 0, fol[4], fol[3]),
            (rx - 1, ry - 1, 1, 1, fol[2], fol[1]),
            # Hanging lower pointed bamboo tips (classic bamboo silhouette!)
            (-2, ry, -1, 1, fol[2], fol[1]),
            (1, ry, 0, 1, fol[2], fol[0]),
            (3, ry - 1, 1, 1, fol[1], fol[0]),
        ]
        for bx0, by0, sx, sy, c_base, c_tip in blades:
            c.set(cx + bx0, cy + by0, c_base)
            c.set(cx + bx0 + sx, cy + by0 + sy, c_tip if lit_bias >= 0 or c_tip == fol[0] else fol[2])

    # Layer 1 (Back/Lower canopy masses for deep shadow pockets between crowns)
    paint_bamboo_cluster(16, 13, 8, 6, lit_bias=-1)
    paint_bamboo_cluster(8,  17, 6, 5, lit_bias=0)
    paint_bamboo_cluster(23, 17, 6, 5, lit_bias=-1)

    # Reinforce deep interior shadow pockets before painting upper sunlit crowns
    for sy in range(11, 16):
        for sx in range(8, 25):
            if c.get(sx, sy)[3] > 0 and (sx + sy) % 2 == 0:
                c.set(sx, sy, fol[0] if sx > 16 else fol[1])

    # Layer 2 (Mid-upper lateral bamboo frond fans)
    paint_bamboo_cluster(23, 10, 6, 5, lit_bias=0)
    paint_bamboo_cluster(8,  10, 6, 5, lit_bias=1)

    # Carve crisp dark separation pocket under top crown so tiers read distinctly
    for sx, sy in [(11, 9), (12, 10), (13, 10), (14, 10), (18, 9), (19, 10), (20, 10)]:
        c.set(sx, sy, fol[1])

    # Layer 3 (High sunlit apex crown + central-front overlapping spray)
    paint_bamboo_cluster(15, 6,  6, 5, lit_bias=1)
    paint_bamboo_cluster(14, 15, 5, 4, lit_bias=1)

    # Hand-sculpted crisp sunlit bamboo blade highlights (3-4px diagonal strokes) on crown
    blade_accents = [
        # Crown apex sunlit blades
        (12, 2, fol[5]), (13, 2, fol[6]), (14, 1, fol[4]),
        (10, 4, fol[6]), (11, 3, fol[6]), (12, 4, moss[5]),
        (16, 3, fol[5]), (17, 4, fol[6]), (18, 5, fol[4]),
        # Left upper sunlit fan strokes
        (4, 7, fol[6]), (5, 6, fol[6]), (6, 7, moss[5]), (3, 8, fol[5]),
        (5, 9, fol[5]), (6, 8, fol[6]), (7, 9, fol[4]),
        # Center-front overlapping spray strokes
        (11, 13, fol[6]), (12, 12, fol[6]), (13, 13, moss[5]), (10, 14, fol[5]),
        (15, 13, fol[5]), (16, 14, fol[4]), (14, 15, fol[5]),
        # Lower-left sunlit tips
        (4, 15, fol[5]), (5, 14, fol[5]), (6, 15, fol[4]),
        # Right spray sunlit upper edge
        (21, 7, fol[5]), (22, 6, fol[5]), (23, 7, fol[4]),
        (23, 14, fol[4]), (24, 15, fol[3]),
    ]
    for ax, ay, acol in blade_accents:
        c.set(ax, ay, acol)

    return c.save("se-ogv2-bamboo.png")


# =============================================================================
# 5. se-ogv2-tsukubai.png (16x16, 1x1) - Traditional Stone Water Basin
# =============================================================================
def gen_tsukubai() -> Path:
    c = Canvas(16, 16)
    st, fl, pv = R["stone"], R["flagstone"], R["pavement"]
    tl, gl, cw, wh = R["teal"], R["glass"], R["coolwhite"], R["white"]
    ms, fo, sw, cd, wd, kr = R["moss"], R["foliage"], R["straw"], R["cedar"], R["wood"], R["kuro"]
    _ = CLEAR

    S0, S1, S2, S3, S4, S5, S6 = st[0], st[1], st[2], st[3], st[4], st[5], st[6]
    L3, L4, L5 = fl[3], fl[4], fl[5]
    P1, P2 = pv[1], pv[2]
    T1, T2, T3, T4 = tl[1], tl[2], tl[3], tl[4]
    G3, G4, G5, G6 = gl[3], gl[4], gl[5], gl[6]
    W6, C5 = wh[6], cw[5]
    M1, M2, M3, M4 = ms[1], ms[2], ms[3], ms[4]
    F0, F2, F3, F4 = fo[0], fo[2], fo[3], fo[4]
    B2, B3, B4, B5 = sw[2], sw[3], sw[4], sw[5]
    D5, D6, W2 = cd[5], cd[6], wd[2]
    K0, K1 = kr[0], kr[1]

    # Authentic Japanese tea-garden Tsukubai (16x16):
    #   - Right-back bamboo standpipe + kakehi spout tied with black棕櫚縄 (shuro-nawa) cord
    #   - Sparkling 2px water stream splashing into carved granite chozubachi water hollow
    #   - Tiny wooden hishaku ladle resting diagonally across front-left rim
    #   - Mossy granite belly + wet pebble drainage bed (umi)
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0: top of vertical bamboo standpipe
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  B5, B3, _],
        # y=1: upper green bamboo culm
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  F4, F2, F0],
        # y=2: horizontal kakehi bamboo spout tied with dark shuro cord at x=13..14
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  B4, B5, B4, K1, K0, F0],
        # y=3: angled spout arm extending over basin + bamboo standpipe
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  B5, B4, B3, M2, F4, F2, F0],
        # y=4: spout mouth at x=9 + back rim of carved stone basin starting
        [_,  _,  _,  _,  S2, S5, S6, S5, S4, K0, B2, S2, _,  B5, B3, F0],
        # y=5: sunlit 3/4 chiseled stone back rim + sparkling falling water drop at x=9!
        [_,  _,  _,  S2, S6, L5, S1, S1, T1, G6, S4, L4, S1, F3, F2, F0],
        # y=6: carved water hollow (emerald-blue water + white splash ripple at x=8..9!)
        [_,  _,  S2, S6, L5, T2, G3, T3, C5, W6, T2, L4, S1, F3, F2, F0],
        # y=7: clear shimmering water + wooden hishaku ladle cup at x=5..6!
        [_,  _,  S2, S5, T3, D6, B5, G5, G4, T3, G3, S4, S0, M3, F2, F0],
        # y=8: hishaku bamboo handle extending left (x=1..4) + sunlit front stone rim!
        [_,  B5, D5, B4, W2, S5, L5, S5, L4, S4, L4, S3, S0, M2, M1, _],
        # y=9: upper sculpted granite belly + lush velvet moss patch on right shoulder
        [_,  _,  S1, S4, L3, S3, P2, S3, S2, M4, M3, P1, S0, S0, _,  _],
        # y=10: rounded chiseled lower stone + wet pebble sump (umi) + front stone
        [_,  S3, S4, S2, P2, M3, M2, P1, S1, M3, M2, S0, P2, S1, _,  _],
        # y=11: front hearth stone (mae-ishi) on left + mossy base & wet gravel
        [_,  S2, L3, S1, S0, M2, M1, S0, S0, M1, S0, P1, P2, S0, _,  _],
        # y=12: damp gravel drainage rim
        [_,  _,  S0, S0, P2, P1, P2, P1, P2, P1, S0, S0, _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Ground contact shadow (bottom & right-side overhang)
    for sx, sy, inner in [
        (14, 9, True), (15, 9, False),
        (14, 10, True), (15, 10, False),
        (14, 11, True),
        (12, 12, True), (13, 12, True), (14, 12, False),
        (3, 13, True), (4, 13, True), (5, 13, True), (6, 13, True), (7, 13, True),
        (8, 13, True), (9, 13, True), (10, 13, True), (11, 13, True), (12, 13, False),
        (5, 14, False), (6, 14, False), (7, 14, False), (8, 14, False), (9, 14, False), (10, 14, False),
    ]:
        c.shadow(sx, sy, inner=inner)

    return c.save("se-ogv2-tsukubai.png")


# =============================================================================
# 6. se-ogv2-well.png (32x32, 2x2) - Traditional Edo Wooden/Stone Well (Ido)
# =============================================================================
def gen_well() -> Path:
    c = Canvas(32, 32)
    st, fl, pv = R["stone"], R["flagstone"], R["pavement"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    kaw, kuro, steel = R["kawara"], R["kuro"], R["steel"]
    navy, gl, tl, cw = R["navy"], R["glass"], R["teal"], R["coolwhite"]
    ms, fo, sw = R["moss"], R["foliage"], R["straw"]

    # --- 1) Ground Contact Shadow & Wet Flagstone Drainage Apron (y=26..31) ---
    for y in range(28, 32):
        for x in range(3, 31):
            if y == 31 and (x < 6 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(24, 29):
        c.shadow(30, y, inner=(y >= 26))
        if y >= 25:
            c.shadow(31, y, inner=False)

    # Damp Edo granite flagstone apron (tataki, x=3..28, y=27..29)
    for y in range(27, 30):
        for x in range(3, 29):
            if y == 29 and (x == 3 or x == 28):
                continue
            if y == 29:
                c.set(x, y, st[0])
            elif x in (3, 28):
                c.set(x, y, st[1] if x == 3 else st[0])
            elif x in (9, 16, 23):
                c.set(x, y, ms[2] if y == 27 else st[0])  # mossy mortar joints
            else:
                c.set(x, y, fl[3] if (x < 15 and y == 27) else (pv[3] if y == 27 else pv[2]))

    # --- 2) Mossy Stacked-Stone Well Curb (Ishi-izutsu) + Deep Water Interior (y=16..28) ---
    # 3/4 Top Coping Rim (x=5..26, y=16..22) with notched cedar corner caps (igeta)
    # Back stone/cedar coping rim (y=16..17, x=5..26)
    c.hline(6, 25, 16, st[1])
    for x in range(5, 27):
        if x in (5, 26):
            c.set(x, 17, st[2] if x == 5 else st[0])
        elif x < 16:
            c.set(x, 17, st[6] if x % 3 != 0 else fl[5])
        else:
            c.set(x, 17, st[5] if x < 22 else fl[4])

    # Side coping walls (x=5..7 and x=24..26, y=18..21)
    for y in range(18, 22):
        c.set(5, y, st[2] if y < 21 else st[1])
        c.set(6, y, st[5] if y < 20 else fl[4])
        c.set(7, y, st[3])
        c.set(24, y, st[2])
        c.set(25, y, st[4] if y < 20 else fl[3])
        c.set(26, y, st[0])

    # Deep Well Shaft Interior (x=8..23, y=18..20) — unmistakable 3/4 water view!
    # Row y=18: damp dark inner stone wall descending to water surface
    for x in range(8, 24):
        c.set(x, 18, ms[1] if x in (9, 10, 21) else (pv[1] if x < 14 else st[0]))
    # Rows y=19..20: deep spring water with concentric ripple glint around rope!
    water_19 = [navy[0], gl[1], gl[2], tl[2], gl[3], cw[5], gl[5], tl[3], gl[3], gl[2], tl[2], gl[2], gl[1], navy[1], gl[1], navy[0]]
    water_20 = [navy[0], navy[1], gl[1], gl[2], tl[3], gl[5], gl[4], gl[3], tl[2], gl[2], gl[4], gl[3], gl[1], navy[1], navy[0], navy[0]]
    for dx in range(16):
        c.set(8 + dx, 19, water_19[dx])
        c.set(8 + dx, 20, water_20[dx])

    # Sunlit 3/4 Front Stone/Timber Curb Lip (y=21..22, x=5..26)
    for x in range(5, 27):
        if x == 5:
            c.set(x, 21, st[2]); c.set(x, 22, st[1])
        elif x == 26:
            c.set(x, 21, st[0]); c.set(x, 22, st[0])
        else:
            # Wooden igeta wear-plate in center (x=12..19, y=21) where bucket rests, granite on sides!
            if 12 <= x <= 19:
                c.set(x, 21, cedar[6] if x < 16 else cedar[5])
                c.set(x, 22, wood[3] if x < 16 else wood[2])
            else:
                c.set(x, 21, st[6] if x < 12 else st[5])
                c.set(x, 22, fl[4] if x < 12 else st[4])

    # Front Vertical Stacked Granite Curb Wall (y=23..28, x=5..26)
    # 3 staggered courses of dressed Edo stone blocks: (23..24), (25..26), (27..28)
    courses_seams = [
        (23, 24, {10, 16, 22}),
        (25, 26, {8, 13, 19, 23}),
        (27, 28, {11, 17, 22}),
    ]
    for y_top, y_bot, seams in courses_seams:
        for x in range(5, 27):
            if x == 5:
                c.set(x, y_top, st[1])
                c.set(x, y_bot, st[1] if y_bot < 28 else st[0])
            elif x == 26:
                c.set(x, y_top, st[0])
                c.set(x, y_bot, st[0])
            elif x in seams:
                c.set(x, y_top, pv[0])
                c.set(x, y_bot, st[0])
            else:
                # Top-left lit stone course bevel + shaded lower half + mortar line
                lit = x < 15
                if y_top == 23:
                    c.set(x, y_top, st[4] if lit else pv[3])
                    c.set(x, y_bot, fl[3] if lit else pv[2])
                elif y_top == 25:
                    c.set(x, y_top, fl[3] if lit else pv[2])
                    c.set(x, y_bot, pv[2] if lit else pv[1])
                else:
                    c.set(x, y_top, pv[2] if lit else pv[1])
                    c.set(x, y_bot, st[0])

    # Velvety Edo Garden Moss Cushions growing across damp curb joints
    curb_moss = [
        # Left curb moss cascade
        (7, 22, ms[5]), (8, 22, ms[4]), (9, 22, ms[3]),
        (7, 23, ms[4]), (8, 23, fo[3]), (9, 23, ms[4]), (10, 23, ms[2]),
        (8, 24, ms[3]), (9, 24, fo[2]), (10, 24, ms[2]),
        (7, 25, ms[2]), (8, 25, ms[1]),
        # Lower-right damp moss tuft
        (19, 25, ms[3]), (20, 25, ms[4]),
        (18, 26, ms[2]), (19, 26, fo[2]), (20, 26, ms[3]), (21, 26, ms[2]),
        (19, 27, ms[2]), (20, 27, ms[1]), (21, 27, ms[1]),
    ]
    for mx, my, mcol in curb_moss:
        c.set(mx, my, mcol)

    # --- 3) Companion Drawn-Water Wooden Bucket (Oke) Beside Right Base (x=25..29, y=23..28) ---
    # Cast shadow on curb left of bucket
    c.vline(24, 24, 28, st[0])
    # Bucket open 3/4 rim + shimmering water inside (y=23..24)
    c.hline(26, 28, 23, cedar[5])
    c.set(25, 24, wood[2]); c.set(26, 24, gl[5]); c.set(27, 24, tl[3]); c.set(28, 24, gl[3]); c.set(29, 24, wood[1])
    # Cedar staves + dark copper/bamboo hoops (y=25..28)
    c.set(25, 25, kuro[2]); c.set(26, 25, kuro[3]); c.set(27, 25, kuro[2]); c.set(28, 25, kuro[1]); c.set(29, 25, kuro[0])
    c.set(25, 26, wood[2]); c.set(26, 26, cedar[5]); c.set(27, 26, cedar[4]); c.set(28, 26, wood[3]); c.set(29, 26, wood[0])
    c.set(25, 27, kuro[1]); c.set(26, 27, kuro[2]); c.set(27, 27, kuro[1]); c.set(28, 27, kuro[0]); c.set(29, 27, kuro[0])
    c.hline(26, 28, 28, dw[0])

    # --- 4) Twin Upright Cedar Posts (Hashira), Crossbeam, Pulley & Hanging Bucket ---
    # Left pillar (x=6..7, y=9..20) & Right pillar (x=24..25, y=9..20)
    for y in range(9, 21):
        # Left post + outer contour
        c.set(5, y, wood[0])
        c.set(6, y, cedar[5] if y > 10 else wood[2])
        c.set(7, y, wood[3] if y > 10 else dw[1])
        # Right post + outer contour
        c.set(24, y, cedar[4] if y > 10 else wood[2])
        c.set(25, y, wood[2] if y > 10 else dw[1])
        c.set(26, y, wood[0])

    # Iron post-shoe brackets (kanagu) anchoring posts into stone curb at y=19..20
    c.set(6, 19, kuro[3]); c.set(7, 19, kuro[1]); c.set(6, 20, kuro[2]); c.set(7, 20, kuro[0])
    c.set(24, 19, kuro[2]); c.set(25, 19, kuro[1]); c.set(24, 20, kuro[1]); c.set(25, 20, kuro[0])

    # Horizontal cross-tie beam (kasagi, y=9..10, x=8..23) + diagonal corner braces (hijiki)
    c.hline(8, 23, 9, dw[1])
    c.hline(8, 23, 10, wood[3])
    c.set(8, 11, wood[2]); c.set(9, 11, wood[1]); c.set(8, 12, wood[1])
    c.set(23, 11, wood[1]); c.set(22, 11, dw[1]); c.set(23, 12, dw[1])

    # Wooden Pulley Wheel (Kassha, x=14..17, y=10..13) & Iron Axle Strap
    c.set(15, 9, steel[4]); c.set(16, 9, kuro[2])
    c.set(15, 10, steel[5]); c.set(16, 10, kuro[3])
    # Grooved wooden wheel
    c.set(14, 11, wood[4]); c.set(15, 11, cedar[5]); c.set(16, 11, steel[5]); c.set(17, 11, wood[2])
    c.set(14, 12, cedar[5]); c.set(15, 12, wood[3]); c.set(16, 12, wood[2]);  c.set(17, 12, wood[1])
    c.set(15, 13, wood[2]); c.set(16, 13, wood[1])

    # Hemp Well Rope (Tsurube-nawa):
    #   Left line plunging down into well water at x=13 (y=12..19, meets water glint!)
    for ry in range(12, 20):
        c.set(13, ry, sw[5] if ry % 2 == 0 else sw[3])
    #   Right line holding suspended cedar bucket at x=17..18
    c.set(17, 13, sw[4])

    # Suspended Cedar Well Bucket (Tsurube-oke, x=16..20, y=14..18) hovering above shaft!
    # Wooden bail crossbar at y=14
    c.set(17, 14, sw[5]); c.set(18, 14, wood[4])
    # Open 3/4 rim with sparkling drawn water at y=15
    c.set(16, 15, cedar[5]); c.set(17, 15, gl[6]); c.set(18, 15, tl[4]); c.set(19, 15, gl[4]); c.set(20, 15, wood[2])
    # Upper dark hoop at y=16
    c.set(16, 16, kuro[3]); c.set(17, 16, kuro[4]); c.set(18, 16, kuro[2]); c.set(19, 16, kuro[1]); c.set(20, 16, kuro[0])
    # Warm vertical cedar staves at y=17
    c.set(16, 17, cedar[6]); c.set(17, 17, cedar[5]); c.set(18, 17, cedar[4]); c.set(19, 17, wood[3]); c.set(20, 17, wood[1])
    # Lower hoop & bottom rim at y=18
    c.set(16, 18, kuro[2]); c.set(17, 18, wood[3]); c.set(18, 18, wood[2]); c.set(19, 18, kuro[1]); c.set(20, 18, dw[0])

    # --- 5) 3/4 Edo Smoked-Tile (Kawara) & Cedar Gable Canopy Roof (y=1..9, x=2..29) ---
    # Ornamental ridge beam (munagi, y=1..2, x=3..28) + sculpted onigawara end-caps
    c.hline(4, 27, 1, kaw[2])
    for x in range(4, 28):
        c.set(x, 2, kaw[7] if (x < 16 and x % 2 == 0) else (kaw[6] if x < 22 else kaw[5]))
    # Onigawara end-caps at left (x=3..4) and right (x=27..28)
    c.set(3, 1, kaw[5]); c.set(3, 2, kaw[7]); c.set(4, 1, kaw[4])
    c.set(28, 1, kaw[2]); c.set(28, 2, kaw[4]); c.set(27, 1, kaw[3])

    # 3/4 Pitched Front Kawara Roof Slope (y=3..7, x=2..29)
    # Ribbed marugawara (every 3px) + concave hiragawara pans + cedar bargeboards on outer edges
    for y in range(3, 8):
        for x in range(2, 30):
            # Outer cedar gable bargeboards (hafu) at x=2 and x=29
            if x == 2:
                c.set(x, y, wood[1] if y == 3 else (cedar[5] if y < 6 else wood[3]))
                continue
            if x == 29:
                c.set(x, y, wood[0])
                continue
            if x == 3:
                c.set(x, y, cedar[6] if y < 6 else cedar[4])
                continue
            if x == 28:
                c.set(x, y, wood[2] if y < 5 else wood[1])
                continue

            # Ribbed clay kawara tile courses across x=4..27
            lit_shift = 1 if x < 13 else (0 if x < 22 else -1)
            is_rib = (x % 3 == 0)
            is_course_lip = (y in (5, 7))
            if is_rib:
                idx = min(7, max(2, 5 + lit_shift + (1 if y <= 4 else 0)))
                c.set(x, y, kaw[idx])
            elif is_course_lip:
                idx = min(5, max(1, 2 + lit_shift))
                c.set(x, y, kaw[idx])
            else:
                idx = min(6, max(1, 3 + lit_shift + (1 if (x % 3 == 1 and y == 4) else 0)))
                c.set(x, y, kaw[idx])

    # Subtle weathered Edo moss flecks on roof tiles
    c.set(9, 5, ms[4]); c.set(10, 6, ms[3]); c.set(20, 6, ms[3]); c.set(21, 7, ms[2])

    # Overhanging Cedar Eave Fascia & Protruding Rafter Tails (taruki, y=8, x=1..30)
    c.hline(2, 29, 8, dw[1])
    c.set(1, 8, wood[2]); c.set(2, 8, cedar[5])
    c.set(29, 8, wood[1]); c.set(30, 8, dw[0])
    for rx in range(4, 28, 3):
        # Round kawara drip-end (nokimarugawara) + warm cedar rafter tail underneath
        c.set(rx, 8, cedar[6] if rx < 16 else cedar[4])
        c.set(rx + 1, 8, wood[3] if rx < 20 else wood[2])

    return c.save("se-ogv2-well.png")


def main() -> None:
    outputs = [
        gen_rock_small(),
        gen_rock_big(),
        gen_azalea(),
        gen_bamboo(),
        gen_tsukubai(),
        gen_well(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
