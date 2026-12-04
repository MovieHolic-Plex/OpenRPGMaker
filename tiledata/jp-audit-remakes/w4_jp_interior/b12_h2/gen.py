#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b12_h2.

Generates 6 Showa/traditional Japanese home 1x1 (16x16) 3/4 top-down RPG props:
  1. jp-ogv2-in-h2-garden-step.png       (16x16, 1x1) - Engawa garden granite stepping stone
  2. jp-ogv2-in-h2-genkan-door-steel.png (16x16, 1x1) - Mansion steel genkan threshold & jambs
  3. jp-ogv2-in-h2-hibachi.png           (16x16, 1x1) - Blue-and-white sometsuke ceramic hibachi
  4. jp-ogv2-in-h2-planter.png           (16x16, 1x1) - Veranda terracotta planter with lush foliage
  5. jp-ogv2-in-h2-railing-metal.png     (16x16, 1x1) - Horizontally tileable open-bar steel railing
  6. jp-ogv2-in-h2-sandals.png           (16x16, 1x1) - Pair of molded Showa veranda slippers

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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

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
# 1. jp-ogv2-in-h2-garden-step.png (16x16) - Engawa Granite Stepping Stone
# =============================================================================
def gen_garden_step() -> Path:
    c = Canvas(16, 16)
    st = R["stone"]
    fl = R["flagstone"]
    cn = R["concrete"]
    pv = R["pavement"]
    ms = R["moss"]
    fo = R["foliage"]
    ik = R["ink"]
    _ = CLEAR

    S0, S1, S2, S3, S4, S5, S6 = st[0], st[1], st[2], st[3], st[4], st[5], st[6]
    F0, F1, F2, F3, F4, F5 = fl[0], fl[1], fl[2], fl[3], fl[4], fl[5]
    C5, C6 = cn[5], cn[6]
    P1, P4 = pv[1], pv[4]
    M2, M3, M4 = ms[2], ms[3], ms[4]
    G1 = fo[1]
    I0, I1 = ik[0], ik[1]

    # Organic Mikage granite stepping slab (kutsu-nugi-ishi / tobi-ishi):
    # - y=2..8: Sunlit 3/4 dressed granite top surface with speckled mineral flecks
    # - y=8..9: Crisp front-top granite bevel ridge
    # - y=9..12: Chiseled vertical 3/4 boulder skirt + velvety garden moss in base clefts
    # - y=13..14 & x=14: Grounded bottom-right contact shadow
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..1
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=2: softly rounded natural granite back rim
        [_,  _,  _,  _,  S2, S2, S2, S1, S1, S1, S0, _,  _,  _,  _,  _],
        # y=3: upper sunlit dressed granite plane
        [_,  _,  S2, S5, C6, S6, S5, F5, S5, S4, S3, S1, _,  _,  _,  _],
        # y=4: broad Mikage granite top with subtle mineral flecks
        [_,  S2, S5, C6, S6, P4, S6, S5, C5, S4, F4, S3, S1, _,  _,  _],
        # y=5: mid-top granite slab
        [_,  S2, S6, S6, F5, S6, C6, S5, S4, P4, S4, S3, S1, S0, _,  _],
        # y=6: wide boulder waist
        [_,  S2, S5, C6, S5, S6, S5, F4, S5, S4, F4, S3, S2, S0, _,  _],
        # y=7: lower-top dressed plane approaching front bevel
        [_,  S1, S4, S5, S6, F5, S5, C5, S4, F4, S4, S2, S1, S0, I1, _],
        # y=8: crisp sunlit 3/4 front-top granite lip
        [_,  S1, S3, S5, C6, S6, S5, F5, S5, S4, S3, S2, P1, S0, I0, _],
        # y=9: upper chiseled vertical rock face (3/4 thickness)
        [_,  S0, F3, S3, F4, S3, S2, F3, S2, F2, S2, S1, P1, S0, I0, _],
        # y=10: mid rugged vertical rock skirt with mineral clefts & left moss tuft
        [_,  _,  M4, F3, S2, F2, S1, S2, F2, S1, F2, P1, S0, I0, I1, _],
        # y=11: lower boulder base + mossy garden pockets
        [_,  _,  M3, M4, F2, S2, F1, S1, S1, F1, M3, S1, S0, I0, I1, _],
        # y=12: grounded stone base outline + moss seam
        [_,  _,  G1, M2, F0, S0, F0, S0, S0, F0, M2, S0, I0, I0, _,  _],
        # y=13: opaque ground contact shadow
        [_,  _,  _,  I1, I0, I0, I0, I0, I0, I0, I0, I0, I1, _,  _,  _],
        # y=14: soft outer shadow taper
        [_,  _,  _,  _,  _,  I1, I1, I1, I1, I1, I1, _,  _,  _,  _,  _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-h2-garden-step.png")


# =============================================================================
# 2. jp-ogv2-in-h2-genkan-door-steel.png (16x16) - Mansion Steel Genkan Sill
# =============================================================================
def gen_genkan_door_steel() -> Path:
    c = Canvas(16, 16)
    sl = R["steel"]
    ib = R["ibushi"]
    kr = R["kuro"]
    cw = R["coolwhite"]
    pv = R["pavement"]
    cn = R["concrete"]
    yl = R["yellow"]
    ik = R["ink"]
    _ = CLEAR

    T0, T1, T2, T3, T4, T5, T6 = sl[0], sl[1], sl[2], sl[3], sl[4], sl[5], sl[6]
    B1, B2, B3, B4, B5 = ib[1], ib[2], ib[3], ib[4], ib[5]
    K0, K1, K2 = kr[0], kr[1], kr[2]
    W4, W5 = cw[4], cw[5]
    P2, P3, P4 = pv[2], pv[3], pv[4]
    C3, C4 = cn[3], cn[4]
    Y2, Y3, Y4 = yl[2], yl[3], yl[4]
    I0, I1 = ik[0], ik[1]

    # Architectural 3/4 Showa mansion steel genkan doorway threshold & jambs:
    # - Left (x=1..3) & Right (x=12..14) heavy painted-steel door frame jambs (문틀)
    #   with 3/4 cut-away square cross-section top caps (y=2..4) and barrel hinges
    # - Center (x=4..11): concrete flush apron (y=4..5), raised brushed stainless
    #   kutsuzuri threshold plate (y=6..9) with brass latch strike & screws,
    #   dark rubber weatherstrip seal channel (y=10), and sloped steel kick-sill (y=11..13)
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..1
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=2: back steel outline of cut-away left & right door jambs
        [_,  T1, T1, T1, _,  _,  _,  _,  _,  _,  _,  _,  T1, T1, T0, _],
        # y=3: sunlit 3/4 square-tube cross-section top caps of steel jambs
        [_,  T2, T6, T4, _,  _,  _,  _,  _,  _,  _,  _,  T3, T5, T1, _],
        # y=4: jamb front-top bevels + inner concrete genkan threshold edge
        [_,  T2, T5, B4, P2, P3, P3, P3, P3, P3, P2, B2, T4, T3, T0, _],
        # y=5: jamb upper face + concrete/mortar flush lip before steel sill
        [_,  T1, B4, B2, P4, C4, C4, P4, C3, P4, P3, K1, B3, B1, K0, _],
        # y=6: left barrel hinge knuckle + back bevel of raised stainless sill
        [_,  T1, B4, T6, T2, T4, T4, T3, T3, T4, T2, K1, B3, B1, K0, I1],
        # y=7: brushed stainless sill deck + mounting screws (x=5,10) + brass latch strike (x=7..8)
        [_,  T1, B3, T4, T6, T2, W5, Y4, Y3, T5, T2, T4, B3, B1, K0, I0],
        # y=8: wide brushed stainless steel tread with diagonal metallic sheen
        [_,  T1, B4, B2, W5, T6, T5, K1, Y2, W4, T5, T3, B2, B1, K0, I0],
        # y=9: crisp sunlit anti-slip ribbed front bevel of stainless threshold
        [_,  T1, B3, B2, T6, T5, T6, T5, T6, T5, T4, T3, B2, B1, K0, I0],
        # y=10: lower barrel hinge + deep rubber weatherstrip seal channel
        [_,  T1, B3, T6, K0, K0, T0, K0, K0, T0, K0, K0, B2, B1, K0, I0],
        # y=11: lower stepped painted-steel exterior kick-sill top bevel
        [_,  T1, B3, T4, B5, B4, T4, B4, B4, T3, B3, B2, B2, B1, K0, I0],
        # y=12: vertical front riser of steel threshold step
        [_,  T0, B2, B1, B3, B3, B2, B2, B2, B2, B1, B1, B1, K1, K0, I0],
        # y=13: grounded dark steel base edge
        [_,  K0, K1, K0, T0, T0, T0, T0, T0, T0, T0, K0, K1, K0, I0, I1],
        # y=14: opaque ground contact shadow
        [_,  _,  I1, I0, I0, I0, I0, I0, I0, I0, I0, I0, I0, I0, I1, _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-h2-genkan-door-steel.png")


# =============================================================================
# 3. jp-ogv2-in-h2-hibachi.png (16x16) - Blue-Patterned Ceramic Hibachi
# =============================================================================
def gen_hibachi() -> Path:
    c = Canvas(16, 16)
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    ik = R["ink"]
    _ = CLEAR

    W5, W6 = wh[5], wh[6]
    C2, C3, C4, C5 = cw[2], cw[3], cw[4], cw[5]
    B2, B3, B4, B5 = bl[2], bl[3], bl[4], bl[5]
    N0, N1, N2, N3 = nv[0], nv[1], nv[2], nv[3]
    A1, A2, A3, A4 = st[1], st[2], st[3], st[4]
    G4 = cn[4]
    K0 = kr[0]
    D0, D1, D2 = dw[0], dw[1], dw[2]
    U2, U3 = wd[2], wd[3]
    R2, R3, R4 = rd[2], rd[3], rd[4]
    O3, O4 = og[3], og[4]
    Y3, Y4, Y5 = yl[3], yl[4], yl[5]
    M4 = cr[4]
    I0, I1 = ik[0], ik[1]

    # Plump Showa Sometsuke (blue-and-white porcelain) round hibachi brazier:
    # - y=2..7: Thick glazed rolled porcelain mouth enclosing fine wood-ash (wara-bai),
    #   binchotan charcoal chunks, glowing red/orange/yellow embers, & brass hibashi tongs
    # - y=8..12: Glossy barrel-bellied white porcelain with hand-painted cobalt karakusa scroll
    # - y=13: Carved dark-wood hibachi stand ring (daiwa) + bottom-right shadow
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..1
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=2: glazed back rim outline
        [_,  _,  _,  _,  N2, B2, B2, B2, N2, N2, N1, _,  _,  _,  _,  _],
        # y=3: sunlit porcelain back lip + brass hibashi tong tip at x=10
        [_,  _,  N2, W5, W6, C5, A1, A1, A1, Y3, C4, N2, _,  _,  _,  _],
        # y=4: recessed ash bed + dark binchotan charcoal + ember glow + brass hibashi
        [_,  _,  B2, W6, A3, A4, K0, R3, O4, Y4, A2, C3, N1, _,  _,  _],
        # y=5: glowing heart of charcoal embers (yellow/orange/red) in soft ash
        [_,  N2, W5, A4, G4, K0, O4, Y5, R4, K0, A3, C3, B2, N0, _,  _],
        # y=6: warm ash front pocket catching ember light
        [_,  N2, W6, C5, A3, M4, R2, O3, A3, A2, C4, B5, N2, N0, _,  _],
        # y=7: thick rolled white porcelain front lip
        [_,  B2, B4, W6, W6, W6, W5, C5, C4, C3, B4, B2, N1, N0, _,  _],
        # y=8: cobalt-blue sometsuke neck band under rolled rim
        [_,  N2, B4, B5, B3, B4, B2, B3, B2, N3, B2, N2, N1, N0, I1, _],
        # y=9: plump glazed porcelain belly + specular highlight (x=3) + cobalt scroll
        [_,  N2, C5, W6, B3, W5, B4, C4, N3, C3, B3, C2, N1, N0, I0, _],
        # y=10: mid-belly cobalt karakusa/plum arabesque pattern
        [_,  N1, C4, W6, W5, B3, B2, W5, B3, B2, C2, B2, N1, N0, I0, _],
        # y=11: tapering lower porcelain belly + cobalt wave border
        [_,  _,  N1, B4, C4, W5, C4, B3, C3, B2, N2, N1, N0, I0, I1, _],
        # y=12: glazed foot ring resting in dark-wood base rim
        [_,  _,  _,  N0, B2, B3, B2, N2, N2, N1, N0, N0, I0, I1, _,  _],
        # y=13: carved dark-wood hibachi stand feet (daiwa) + shadow
        [_,  _,  _,  D1, U3, U2, D2, D1, U2, D1, D0, I0, I0, _,  _,  _],
        # y=14: opaque ground contact shadow
        [_,  _,  _,  _,  I1, I0, I0, I0, I0, I0, I0, I1, _,  _,  _,  _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-h2-hibachi.png")


# =============================================================================
# 4. jp-ogv2-in-h2-planter.png (16x16) - Veranda Terracotta Planter
# =============================================================================
def gen_planter() -> Path:
    c = Canvas(16, 16)
    fo = R["foliage"]
    gr = R["green"]
    ms = R["moss"]
    br = R["brick"]
    ak = R["aka"]
    og = R["orange"]
    so = R["soil"]
    wd = R["wood"]
    ik = R["ink"]
    _ = CLEAR

    F0, F1, F2, F3, F4, F5, F6 = fo[0], fo[1], fo[2], fo[3], fo[4], fo[5], fo[6]
    G2, G3, G4 = gr[2], gr[3], gr[4]
    M4 = ms[4]
    B0, B1, B2, B3, B4, B5, B6 = br[0], br[1], br[2], br[3], br[4], br[5], br[6]
    A5, A6 = ak[5], ak[6]
    O3 = og[3]
    L1, L2 = so[1], so[2]
    W0, W1 = wd[0], wd[1]
    I0, I1 = ik[0], ik[1]

    # Lush veranda foliage plant in unglazed terracotta pot + drip saucer:
    # - y=1..8: 5 multi-layered botanical leaf clusters (sunlit top-left shoots,
    #   emerald mid-pockets, deep foliage crevices; zero lollipop blob!)
    # - y=8: Dark potting soil peeking beneath overhanging leaf tips
    # - y=8..12: Cylindrical terracotta pot with rolled collar rim & under-rim shadow
    # - y=13..14: Terracotta water saucer (ukezara) + bottom-right ground shadow
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1: delicate upper leaf shoots
        [_,  _,  _,  _,  _,  F2, F5, F4, _,  F2, F3, _,  _,  _,  _,  _],
        # y=2: sunlit top-left & crown foliage clusters
        [_,  _,  _,  F2, F5, F6, F6, F4, F2, F5, F5, F2, _,  _,  _,  _],
        # y=3: rich multi-cluster canopy with moss-green & emerald separation
        [_,  _,  F2, F5, F6, M4, F4, F2, F4, F6, G4, F3, F1, _,  _,  _],
        # y=4: spreading side fronds + central leaf pocket
        [_,  F2, F5, F6, F4, F2, F5, F6, F5, F3, F4, F4, F2, F0, _,  _],
        # y=5: lush mid-canopy clusters
        [_,  F1, F4, G4, F3, F4, F6, G4, F4, F1, F3, G3, F2, F0, _,  _],
        # y=6: lower overhanging leaf clusters + deep crevices
        [_,  _,  F1, F3, F2, F5, F5, F3, F1, F3, F4, F2, F1, _,  _,  _],
        # y=7: drooping front leaf tips over dark potting soil & back pot rim
        [_,  _,  F0, F4, F3, F1, F4, F2, L2, F2, F3, F1, F0, _,  _,  _],
        # y=8: rolled terracotta pot collar rim + rich soil & leaf overlap
        [_,  _,  B2, B6, A6, F2, L1, L2, B5, O3, B4, B3, B1, _,  _,  _],
        # y=9: thick 3/4 cylindrical terracotta collar front face
        [_,  _,  B1, B6, B5, A5, B5, B4, O3, B4, B3, B2, B0, _,  _,  _],
        # y=10: crisp cast shadow right beneath rolled terracotta collar
        [_,  _,  _,  B2, B3, B3, B2, B2, B2, B1, B1, B0, _,  _,  _,  _],
        # y=11: tapering unglazed clay pot body (sunlit left, shaded right)
        [_,  _,  _,  B1, A6, B5, B5, B4, B4, B3, B2, B0, _,  I1, _,  _],
        # y=12: lower tapered pot wall meeting saucer cavity
        [_,  _,  _,  B1, B5, B4, B4, B3, B2, B2, B1, B0, I0, I1, _,  _],
        # y=13: wider terracotta drip saucer (ukezara) rim
        [_,  _,  B1, B6, B5, W1, B4, B4, B3, W1, B2, B1, B0, I0, _,  _],
        # y=14: grounded saucer base + bottom-right contact shadow
        [_,  _,  _,  W0, B1, B1, B0, B0, B0, B0, W0, I0, I0, I1, _,  _],
        # y=15: soft shadow edge
        [_,  _,  _,  _,  _,  I1, I0, I0, I0, I1, I1, _,  _,  _,  _,  _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-h2-planter.png")


# =============================================================================
# 5. jp-ogv2-in-h2-railing-metal.png (16x16) - Veranda Steel Railing
# =============================================================================
def gen_railing_metal() -> Path:
    c = Canvas(16, 16)
    sl = R["steel"]
    ib = R["ibushi"]
    kr = R["kuro"]
    cw = R["coolwhite"]
    ik = R["ink"]
    _ = CLEAR

    T0, T1, T2, T3, T4, T5, T6 = sl[0], sl[1], sl[2], sl[3], sl[4], sl[5], sl[6]
    B2, B3, B5 = ib[2], ib[3], ib[5]
    K0, K1 = kr[0], kr[1]
    W4 = cw[4]
    I0, I1 = ik[0], ik[1]

    # Horizontally tileable (x=0..15) Showa steel veranda vertical-bar railing:
    # - y=2..5: Continuous 3/4 boxed-steel top handrail (wide sunlit top plane + front bevel)
    # - y=6..11: 4 vertical 2px steel balusters at x=(1..2),(5..6),(9..10),(13..14)
    #   with genuine CLEAR (0,0,0,0) transparent 2px slots between every bar
    #   (x=15 + x=0 wraps to an exact 2px transparent gap!) so the floor shows through!
    # - y=12..13: Continuous 3/4 lower horizontal rail
    # - y=14..15: Anchor stanchions at x=(1..2) & (9..10) + crisp contact shadow, open floor between
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..1
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=2: dark steel back edge of handrail (seamless x=0..15)
        [T1, T1, T2, T1, T1, T1, T2, T1, T1, T1, T2, T1, T1, T1, T2, T1],
        # y=3: wide sunlit 3/4 flat top surface of steel handrail
        [T5, T6, W4, T6, T6, T5, T6, T6, T4, T6, W4, T6, T5, T6, T5, T5],
        # y=4: crisp front-top metallic bevel ridge (pipe joint seam at x=8)
        [T4, T5, T5, T4, T5, T4, T5, T4, T3, T5, T5, T4, T5, T4, T4, T4],
        # y=5: shaded underside lip of top handrail
        [T1, T2, K1, T1, T1, T2, K1, T1, K1, T2, K1, T1, T1, T2, K1, T1],
        # y=6: upper baluster weld collars under handrail shadow (CLEAR floor gaps between!)
        [_,  T3, T1, _,  _,  T3, T1, _,  _,  T3, T1, _,  _,  T3, T1, _],
        # y=7: sunlit upper vertical square-tube balusters
        [_,  T5, T2, _,  _,  T5, T2, _,  _,  T5, T2, _,  _,  T5, T2, _],
        # y=8: mid vertical balusters with brushed steel sheen
        [_,  T5, B2, _,  _,  T4, B2, _,  _,  T5, B2, _,  _,  T4, B2, _],
        # y=9: mid-lower vertical balusters
        [_,  T4, T2, _,  _,  B5, T2, _,  _,  T4, T2, _,  _,  B5, T2, _],
        # y=10: lower vertical balusters
        [_,  T4, T1, _,  _,  T4, T1, _,  _,  T4, T1, _,  _,  T4, T1, _],
        # y=11: baluster base welds meeting lower rail
        [_,  T3, T1, _,  _,  T3, T1, _,  _,  T3, T1, _,  _,  T3, T1, _],
        # y=12: 3/4 sunlit top bevel of lower horizontal rail (bright between bars!)
        [T5, T4, T2, T6, T5, T4, T2, T5, T5, T4, T2, T6, T5, T4, T2, T5],
        # y=13: shaded front/underside of lower horizontal rail
        [T1, B2, K1, T1, T1, B2, K1, T1, K1, B2, K1, T1, T1, B2, K1, T1],
        # y=14: veranda curb mounting stanchions + 1px contact shadows (open floor between!)
        [_,  T4, T1, I0, _,  _,  _,  _,  _,  T4, T1, I0, _,  _,  _,  _],
        # y=15: bolted steel foot flanges + shadow
        [_,  B3, K0, I1, _,  _,  _,  _,  _,  B3, K0, I1, _,  _,  _,  _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-h2-railing-metal.png")


# =============================================================================
# 6. jp-ogv2-in-h2-sandals.png (16x16) - Showa Veranda Slippers (Pair)
# =============================================================================
def gen_sandals() -> Path:
    c = Canvas(16, 16)
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    cr = R["cream"]
    sw = R["straw"]
    kr = R["kuro"]
    ik = R["ink"]
    _ = CLEAR

    E1, E2, E3, E4, E5 = tl[1], tl[2], tl[3], tl[4], tl[5]
    B1, B2, B3, B4 = bl[1], bl[2], bl[3], bl[4]
    N0, N1 = nv[0], nv[1]
    W5 = wh[5]
    C2, C3, C4, C5 = cr[2], cr[3], cr[4], cr[5]
    S3, S4 = sw[3], sw[4]
    K0 = kr[0]
    I0, I1 = ik[0], ik[1]

    # Neat pair of molded Showa celadon-blue veranda slippers (tsukkake sandals):
    # - Left sandal at x=1..6, y=3..12; Right sandal at x=8..13, y=4..13 (natural 1px stagger!)
    # - Plump 3/4 arched molded double-band vamp strap (top-left specular gleam),
    #   crisp dark foot-entry cavity right below the arch, warm contoured cream-tan
    #   cushioned heel footbed, 3/4 rubber sole heel thickness, & grounded shadows
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..2
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=3: Left sandal rounded toe bumper
        [_,  _,  E2, B4, E4, B2, _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=4: Left sunlit upper vamp strap + Right sandal rounded toe bumper
        [_,  E2, E5, W5, E5, B3, N1, _,  _,  E2, B4, E4, B2, _,  _,  _],
        # y=5: Left molded strap groove + Right sunlit upper vamp strap
        [_,  E3, E5, E3, B4, B2, N1, _,  E2, E5, W5, E5, B3, N1, _,  _],
        # y=6: Left high instep arch + Right molded strap groove
        [_,  E2, E5, E4, B3, B2, N0, _,  E3, E5, E3, B4, B2, N1, _,  _],
        # y=7: Left dark foot-entry cavity under strap! + Right high instep arch
        [_,  E1, N1, I0, I0, N1, N0, I1, E2, E5, E4, B3, B2, N0, _,  _],
        # y=8: Left emerging footbed + Right dark foot-entry cavity under strap!
        [_,  B2, C4, C3, C2, B2, N0, I0, E1, N1, I0, I0, N1, N0, I1, _],
        # y=9: Left contoured cushioned insole + Right emerging footbed
        [_,  B3, C5, C4, S3, C3, N0, I0, B2, C4, C3, C2, B2, N0, I0, _],
        # y=10: Left embossed heel pad + Right contoured cushioned insole
        [_,  B2, C5, S4, S3, C2, N0, I0, B3, C4, C5, S3, C3, N0, I0, _],
        # y=11: Left rounded heel cup + Right embossed heel pad
        [_,  N1, C4, C3, C2, B1, N0, I0, B2, C5, S4, S3, C2, N0, I0, _],
        # y=12: Left 3/4 rubber outsole thickness + Right rounded heel cup
        [_,  _,  N1, B2, N1, K0, I0, _,  N1, C4, C3, C2, B1, N0, I0, _],
        # y=13: Left heel shadow + Right 3/4 rubber outsole thickness
        [_,  _,  _,  I0, I0, I1, I1, _,  _,  N1, B2, N1, K0, I0, I1, _],
        # y=14: Right heel ground contact shadow
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  I0, I0, I1, I1, _,  _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-h2-sandals.png")


def main() -> None:
    outputs = [
        gen_garden_step(),
        gen_genkan_door_steel(),
        gen_hibachi(),
        gen_planter(),
        gen_railing_metal(),
        gen_sandals(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
