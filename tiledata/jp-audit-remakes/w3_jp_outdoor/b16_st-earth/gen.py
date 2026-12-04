#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 3 Batch 16 (b16_st-earth).

Generates 6 3/4 top-down RPG `jp-city` street earth accents, hedge corners & road patches:
  1. jp-ogv2-st-earth-accent-4.png (16x16, 1x1) - Scattered fine warm pebbles & dry twigs decal
  2. jp-ogv2-st-earth-accent-5.png (16x16, 1x1) - Wind-blown fallen leaf & faint dirt grain decal
  3. jp-ogv2-st-hedge-sl.png       (16x16, 1x1) - Manicured boxwood hedge South-Left/side-left run
  4. jp-ogv2-st-hedge-sr.png       (16x16, 1x1) - Manicured boxwood hedge South-Right/side-right run
  5. jp-ogv2-st-lane-patch.png     (16x16, 1x1) - Asphalt road utility repair patch decal
  6. jp-ogv2-st-lane-trench.png    (32x16, 2x1) - Narrow utility-cable asphalt trench patch decal

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines / calm low-contrast ground overlays (zero #000000 pixels).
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

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-st-earth-accent-4.png (16x16, 1x1)
#    Calm low-contrast earth ground accent decal: scattered fine warm pebbles
#    & dry twigs on transparent background (NO harsh dark outlines, zero holes)
# =============================================================================
def gen_earth_accent_4() -> Path:
    c = Canvas(16, 16)
    ea = R["earth"]    # 0:#604034, 1:#7e5c44, 2:#8d6b4f, 3:#9c7a5a, 4:#a98866, 5:#b89a78
    cd = R["cedar"]    # 3:#9a7048, 4:#b88e5c, 5:#d2ac78
    sw = R["straw"]    # 2:#857644, 3:#aa9c5c
    cr = R["cream"]    # 2:#ab9a78, 3:#cdbd92
    st = R["stone"]    # 3:#928484, 4:#aa9a94

    E0, E1, E2, E3, E4, E5 = ea[0], ea[1], ea[2], ea[3], ea[4], ea[5]
    TW1, TW2, TW3 = cd[3], cd[4], cd[5]
    SW2, SW3 = sw[2], sw[3]
    PB_HI, PB_MD, PB_SH = cr[3], cr[2], st[3]
    ST_MD = st[4]
    _ = CLEAR

    # Clean, hole-free natural scatter:
    #   Main upper-left soil & pebble/twig cluster (x=2..11, y=4..8)
    #   Separate small lower-right warm pebble & twig accent (x=9..13, y=9..11)
    #   Separate tiny fine grit pebble at (x=3..4, y=10..11)
    grid: list[list[tuple[int, int, int, int]]] = [
        [_, _, _, _,  _,  _,   _,   _,   _,   _,   _,  _,  _,  _, _, _],
        [_, _, _, _,  _,  _,   _,   _,   _,   _,   _,  _,  _,  _, _, _],
        [_, _, _, _,  _,  _,   _,   _,   _,   _,   _,  _,  _,  _, _, _],
        # y=3: slender dry twig forked upper tip
        [_, _, _, _,  _,  E4,  E3,  _,   _,   SW3, _,  _,  _,  _, _, _],
        # y=4: upper soil drift & angled dry cedar twig (x=7..10)
        [_, _, _, E3, E2, E2,  E1,  TW3, TW2, E1,  E3, _,  _,  _, _, _],
        # y=5: warm rounded pebble A (x=4..5) + forked twig stem (x=6..9)
        [_, _, E4, E2, PB_HI, ST_MD, TW2, E0, TW1, E0, E2, E4, _, _, _, _],
        # y=6: pebble A soft shadow + calm compacted earth hollow
        [_, _, E3, E1, PB_MD, PB_SH, E0,  E2, E2,  E1, ST_MD, E2, _, _, _, _],
        # y=7: smooth organic soil taper (no enclosed transparent pinholes)
        [_, _, _, E3, E2, E1,  E2,  E3,  E4,  E3,  E2, E3, _,  _, _, _],
        # y=8: gentle separation between upper drift & lower scatter
        [_, _, _, _,  E4, E3,  E3,  _,   _,   _,   _,  _,  _,  _, _, _],
        # y=9: short dry twig 2 (x=8..11) + warm pebble B crown (x=11..12)
        [_, _, _, _,  _,  _,   _,   _,   SW3, TW2, TW1, PB_HI, PB_MD, _, _, _],
        # y=10: tiny left grit stone (x=3..4) + twig/pebble B soft soil contact
        [_, _, _, E5, E2, _,   _,   _,   E3,  E1,  E0,  E1,    E0,    E3, _, _],
        # y=11: calm feathered soil edge under pebble B
        [_, _, _, _,  E3, _,   _,   _,   _,   _,   E3,  E2,    E3,    _,  _, _],
        [_, _, _, _,  _,  _,   _,   _,   _,   _,   _,   _,     _,     _,  _, _],
        [_, _, _, _,  _,  _,   _,   _,   _,   _,   _,   _,     _,     _,  _, _],
        [_, _, _, _,  _,  _,   _,   _,   _,   _,   _,   _,     _,     _,  _, _],
        [_, _, _, _,  _,  _,   _,   _,   _,   _,   _,   _,     _,     _,  _, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-st-earth-accent-4.png")


# =============================================================================
# 2. jp-ogv2-st-earth-accent-5.png (16x16, 1x1)
#    Calm low-contrast earth ground accent decal: subtle wind-blown fallen leaf
#    & faint dirt grain on transparent background (zero interior pinholes)
# =============================================================================
def gen_earth_accent_5() -> Path:
    c = Canvas(16, 16)
    ea = R["earth"]    # 0:#604034, 1:#7e5c44, 2:#8d6b4f, 3:#9c7a5a, 4:#a98866, 5:#b89a78
    sw = R["straw"]    # 2:#857644, 3:#aa9c5c, 4:#cabe7c
    cd = R["cedar"]    # 3:#9a7048, 4:#b88e5c
    ms = R["moss"]     # 2:#566432, 3:#768644, 4:#98a85e

    E0, E1, E2, E3, E4, E5 = ea[0], ea[1], ea[2], ea[3], ea[4], ea[5]
    LF_HI, LF_MD, LF_WM, LF_SH = sw[4], sw[3], cd[4], cd[3]
    M2, M3, M4 = ms[2], ms[3], ms[4]
    _ = CLEAR

    # Two clean wind-blown elements on faint dirt grain (zero enclosed holes):
    #   Left-center: curved warm ochre-russet fallen leaf resting in faint soil ripple (x=3..9, y=5..9)
    #   Upper-right: smaller muted olive-moss wind-blown leaf + fine dirt speck (x=10..13, y=4..7)
    grid: list[list[tuple[int, int, int, int]]] = [
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,  _,  _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,  _,  _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,  _,  _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,  _,  _, _, _],
        # y=4: small wind-blown olive leaf sunlit crown (x=10..12)
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  M4, M4, M3, _, _, _],
        # y=5: faint upper dirt grain + olive leaf shaded lower edge
        [_, _, _, _,  E4, E3,    E2,    E3,    _,     _,  E2, M3, M2, E3, _, _],
        # y=6: warm fallen leaf sunlit upper blade (x=5..8) + olive leaf soil contact
        [_, _, _, E4, E2, LF_HI, LF_HI, LF_MD, E3,    _,  _,  E1, E2, _,  _, _],
        # y=7: main curved fallen leaf midrib & warm russet tip
        [_, _, E3, E5, LF_HI, LF_WM, LF_MD, LF_WM, LF_SH, _,  _,  _,  _,  _, _, _],
        # y=8: delicate petiole stem (x=3) & soft soil shadow under curled leaf
        [_, _, _, E0, E2, LF_SH, E0,    E1,    E0,    E3, _,  cd[4], sw[2], _, _, _],
        # y=9: calm faint dirt grain trailing behind leaf
        [_, _, _, _,  E3, E2,    E2,    E3,    E4,    _,  _,  E2,    E3,    _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,     _,     _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,     _,     _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,     _,     _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,     _,     _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,     _,     _, _, _],
        [_, _, _, _,  _,  _,     _,     _,     _,     _,  _,  _,     _,     _, _, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-st-earth-accent-5.png")


# =============================================================================
# 3. jp-ogv2-st-hedge-sl.png (16x16, 1x1)
#    Japanese residential manicured boxwood hedge South-Left / side-left segment
#    Exact silhouette x=1..11, y=0..15 matching before_strip_4x.png & sw/nw seams!
#    Multi-cluster karikomi leaf pockets, sunlit top-left crown & grounded base shadow.
# =============================================================================
def gen_hedge_sl() -> Path:
    c = Canvas(16, 16)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, ink = R["wood"], R["ink"]

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G1, G2, G3 = grn[1], grn[2], grn[3]
    M4 = moss[4]
    W1, W2 = wood[1], wood[2]
    I0 = ink[0]
    _ = CLEAR

    # Columns x=1..11 (11px wide):
    #   x=1     : clipped west outer foliage rim (F1..F3 following 4 rounded clusters)
    #   x=2..7  : 3/4 sunlit clipped boxwood top crown (4 plump overlapping leaf cushions)
    #   x=8     : 3/4 east brow ridge catching filtered light
    #   x=9..10 : shaded east vertical hedge wall + subtle dark woody twigs in deep pockets
    #   x=11    : grounded base shadow & deep foliage foot (F0 / I0)
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0 (Cluster A upper crown — wraps seamlessly from y=15)
        [_, F2, F5, F6, F5, F4, F3, F4, F3, F2, F1, F0, _, _, _, _],
        # y=1 (Cluster A sunlit peak + secondary right sub-tuft)
        [_, F3, F6, F6, F5, F4, F5, F5, F4, F2, F1, I0, _, _, _, _],
        # y=2 (Cluster A warm mid-crown with moss-green leaf variation)
        [_, F2, F5, M4, F4, F3, F5, F4, F3, G1, F1, F0, _, _, _, _],
        # y=3 (Tucked crevice pocket under Cluster A -> into Cluster B)
        [_, F1, F3, F4, F2, F2, F3, F2, F2, F1, W2, I0, _, _, _, _],
        # y=4 (Cluster B sunlit upper crown)
        [_, F2, F5, F5, F6, F5, F4, F4, F3, F2, W1, F0, _, _, _, _],
        # y=5 (Cluster B plump mid-crown — staggered right tuft)
        [_, F3, F6, F5, F5, M4, F5, F5, F4, F2, F1, I0, _, _, _, _],
        # y=6 (Cluster B lower leaf pockets)
        [_, F2, F4, G3, F4, F3, F4, G2, F3, F1, F0, F0, _, _, _, _],
        # y=7 (Tucked crevice separation between Cluster B & Cluster C)
        [_, F1, F3, F2, F3, F2, F2, F3, F2, F1, F1, I0, _, _, _, _],
        # y=8 (Cluster C sunlit upper-left crown)
        [_, F2, F5, F6, F5, F4, F5, F4, F3, F2, F1, F0, _, _, _, _],
        # y=9 (Cluster C lush multi-tuft body)
        [_, F3, F6, F5, F4, F5, F6, F4, F3, G1, F1, I0, _, _, _, _],
        # y=10 (Cluster C warm lower leaf cluster)
        [_, F2, F4, F4, F3, M4, F4, F3, F2, F1, W2, F0, _, _, _, _],
        # y=11 (Deep leaf pocket crevice under Cluster C)
        [_, F1, F2, F3, F2, F3, F2, F2, F1, F1, W1, I0, _, _, _, _],
        # y=12 (Cluster D sunlit upper crown)
        [_, F2, F4, F5, F6, F5, F4, F4, F3, F2, F1, F0, _, _, _, _],
        # y=13 (Cluster D rich leaf cushion)
        [_, F3, F5, F6, F5, F4, G3, F5, F4, F2, F1, I0, _, _, _, _],
        # y=14 (Cluster D mid-lower foliage tufts)
        [_, F2, F5, F4, F4, F3, F4, F4, F3, G1, F0, F0, _, _, _, _],
        # y=15 (Seamless transition pocket into y=0 / sw corner)
        [_, F2, F4, F4, F3, F2, F4, F3, F2, F1, F1, I0, _, _, _, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-st-hedge-sl.png")


# =============================================================================
# 4. jp-ogv2-st-hedge-sr.png (16x16, 1x1)
#    Matching manicured boxwood hedge South-Right / side-right segment
#    Exact silhouette x=4..14, y=0..15 matching before_strip_4x.png & se/ne seams!
#    Distinct staggered multi-cluster rhythm, strictly top-left lit!
# =============================================================================
def gen_hedge_sr() -> Path:
    c = Canvas(16, 16)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, ink = R["wood"], R["ink"]

    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G1, G2, G3 = grn[1], grn[2], grn[3]
    M4 = moss[4]
    W1, W2 = wood[1], wood[2]
    I0 = ink[0]
    _ = CLEAR

    # Columns x=4..14 (11px wide), strictly top-left lit (NOT mirrored):
    #   x=4     : clipped west inner-yard foliage rim (F1..F3)
    #   x=5..10 : 3/4 sunlit clipped boxwood top crown (staggered cluster phase vs sl)
    #   x=11    : 3/4 east brow ridge
    #   x=12..13: shaded east vertical hedge wall + subtle dark woody twigs
    #   x=14    : grounded base shadow & deep foliage foot (F0 / I0)
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0 (Seamless join with ne y=31 / wraps from y=15)
        [_, _, _, _, F2, F4, F5, F4, F3, F5, F4, F3, F2, F1, F0, _],
        # y=1 (Tucked upper leaf crevice before Cluster 1)
        [_, _, _, _, F1, F3, F4, F2, F3, F4, F3, F2, F1, F1, I0, _],
        # y=2 (Cluster 1 sunlit top-left crown)
        [_, _, _, _, F2, F5, F6, F6, F5, F4, F4, F3, F2, F1, F0, _],
        # y=3 (Cluster 1 plump mid-crown + right sub-cluster)
        [_, _, _, _, F3, F6, F5, M4, F4, F5, F5, F4, G1, F1, I0, _],
        # y=4 (Cluster 1 lower leaf pockets)
        [_, _, _, _, F2, F4, G3, F4, F3, F4, G2, F3, F1, W2, F0, _],
        # y=5 (Crevice pocket between Cluster 1 & Cluster 2)
        [_, _, _, _, F1, F3, F2, F3, F2, F2, F3, F2, F1, W1, I0, _],
        # y=6 (Cluster 2 sunlit upper crown)
        [_, _, _, _, F2, F5, F6, F5, F5, F6, F4, F3, F2, F1, F0, _],
        # y=7 (Cluster 2 rich multi-tuft body)
        [_, _, _, _, F3, F6, F5, F4, M4, F5, F5, F4, F2, F1, I0, _],
        # y=8 (Cluster 2 shaded lower pockets)
        [_, _, _, _, F2, F4, F4, F3, F4, F3, F3, F2, G1, F0, F0, _],
        # y=9 (Crevice pocket between Cluster 2 & Cluster 3)
        [_, _, _, _, F1, F2, F3, F2, F2, F3, F2, F2, F1, F1, I0, _],
        # y=10 (Cluster 3 sunlit upper-left crown)
        [_, _, _, _, F2, F5, F5, F6, F5, F4, F5, F3, F2, F1, F0, _],
        # y=11 (Cluster 3 lush foliage cushion)
        [_, _, _, _, F3, F5, F6, F5, G3, F5, F4, F3, F2, W2, I0, _],
        # y=12 (Cluster 3 lower tufts)
        [_, _, _, _, F2, F4, M4, F4, F3, F4, F3, F2, F1, W1, F0, _],
        # y=13 (Crevice pocket between Cluster 3 & Cluster 4)
        [_, _, _, _, F1, F3, F3, F2, F3, F2, F2, F1, F1, F0, I0, _],
        # y=14 (Cluster 4 sunlit crown leading into bottom seam)
        [_, _, _, _, F2, F5, F6, F5, F4, F5, F4, F3, F2, F1, F0, _],
        # y=15 (Cluster 4 mid-crown — seamless into y=0 / se corner)
        [_, _, _, _, F2, F5, F5, F4, F3, F4, F4, F3, G1, F1, I0, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-st-hedge-sr.png")


# =============================================================================
# 5. jp-ogv2-st-lane-patch.png (16x16, 1x1)
#    Realistic Japanese asphalt road repair patch decal:
#    Smooth saw-cut stepped utility patch (not a flat rectangle, no jagged comb
#    teeth!) with calm dark bitumen tar joint seam & mottled aggregate grain.
# =============================================================================
def gen_lane_patch() -> Path:
    c = Canvas(16, 16)
    tm = R["tarmac"]    # 1:#3a3848, 2:#434151, 3:#4c4a5a, 4:#565464, 5:#615f6e
    ap = R["asphalt"]   # 5:#787684
    ln = R["lane"]      # 0:#6f6a7c, 1:#7c7786
    pv = R["pavement"]  # 3:#767084
    ib = R["ibushi"]    # 3:#5f5f70

    L0, L1 = ln[0], ln[1]
    TS, TB = tm[1], tm[2]
    T3, T4, T5 = tm[3], tm[4], tm[5]
    AG, PV, IB = ap[5], pv[3], ib[3]
    _ = CLEAR

    # Clean L-stepped municipal saw-cut utility patch with chamfered corners:
    #   Upper-left main cut x=2..11, y=3..11 + stepped right valve-neck x=11..13, y=5..9
    #   Smooth continuous outer cut lip (L0/L1), 1px bitumen tar seal (TS/TB),
    #   and calm mottled aggregate tarmac fill (T3..T5, IB, PV, AG).
    grid: list[list[tuple[int, int, int, int]]] = [
        [_, _, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _, _],
        [_, _, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _, _],
        [_, _, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _, _],
        # y=3: smooth north saw-cut lip (x=3..10)
        [_, _, _,  L1, L0, L0, L1, L0, L0, L1, _,  _,  _,  _,  _, _],
        # y=4: north hot-tar joint seam +chamfered shoulders
        [_, _, L1, TS, TS, TB, TS, TS, TB, TS, L0, _,  _,  _,  _, _],
        # y=5: upper tarmac body + stepped east cut shoulder (x=10..12)
        [_, _, L0, TS, T4, AG, T5, T4, IB, T5, TB, L0, L1, _,  _, _],
        # y=6: mottled aggregate interior + east valve-cut extension
        [_, _, L0, TB, T5, T4, T3, PV, T5, T4, T3, TS, TB, L0, _, _],
        # y=7: mid patch compacted tarmac & fine gravel specks
        [_, _, L1, TS, PV, T5, T4, IB, AG, T4, T5, PV, TB, L1, _, _],
        # y=8: lower-mid aggregate texture
        [_, _, L0, TB, T4, IB, T5, T3, T5, T4, IB, T4, TS, L0, _, _],
        # y=9: stepped east return + calm compacted tarmac
        [_, _, L1, TS, T5, AG, T4, PV, T4, T5, TB, TB, L1, _,  _, _],
        # y=10: lower tarmac course & south-east chamfer
        [_, _, _,  L0, TB, T4, IB, T5, AG, T4, TS, L0, _,  _,  _, _],
        # y=11: south tarred saw-cut seam
        [_, _, _,  _,  L1, TB, TS, TB, TB, L0, L1, _,  _,  _,  _, _],
        # y=12: subtle sunlit south saw-cut mineral lip
        [_, _, _,  _,  _,  L1, L0, L1, L1, _,  _,  _,  _,  _,  _, _],
        [_, _, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _, _],
        [_, _, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _, _],
        [_, _, _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _, _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-st-lane-patch.png")


# =============================================================================
# 6. jp-ogv2-st-lane-trench.png (32x16, 2x1)
#    Narrow repaired utility-cable asphalt trench patch running across lane:
#    Smooth diamond-saw-cut stretches (zero comb/zipper teeth!) with gentle
#    two-stage roadwork cold-joint offset & calm mottled asphalt aggregate grain
# =============================================================================
def gen_lane_trench() -> Path:
    c = Canvas(32, 16)
    tm = R["tarmac"]    # 1:#3a3848, 2:#434151, 3:#4c4a5a, 4:#565464, 5:#615f6e
    ap = R["asphalt"]   # 5:#787684
    ln = R["lane"]      # 0:#6f6a7c, 1:#7c7786
    pv = R["pavement"]  # 3:#767084
    ib = R["ibushi"]    # 3:#5f5f70

    L0, L1 = ln[0], ln[1]
    TS, TB = tm[1], tm[2]
    T3, T4, T5 = tm[3], tm[4], tm[5]
    AG, PV, IB = ap[5], pv[3], ib[3]

    # Realistic 2-stage utility trench across lane:
    #   West half-lane cut (x=2..16, y=4..10) + East half-lane cut (x=16..29, y=5..11)
    #   offset by 1px at the x=16 cold-joint overlap — authentic Japanese roadwork
    #   geometry that breaks ruler stiffness cleanly with zero 1px comb teeth!

    # --- West half-lane trench section (x=1..16, y=4..10) ---
    # Smooth north cut lip y=4 (x=3..16)
    for x in range(3, 17):
        c.set(x, 4, L1 if (x % 3 == 0) else L0)
    # North hot-tar overband seam y=5 (x=2..16)
    c.set(2, 5, L1)
    for x in range(3, 17):
        c.set(x, 5, TB if x in (6, 11, 15) else TS)
    # South tarred joint seam y=9 (x=2..15) & south mineral cut lip y=10 (x=3..15)
    c.set(2, 9, L0)
    for x in range(3, 16):
        c.set(x, 9, TS if x in (7, 13) else TB)
        c.set(x, 10, L0 if (x % 3 == 1) else L1)
    # West chamfered end cap (x=1..2, y=6..8)
    c.set(1, 6, L1); c.set(2, 6, TS)
    c.set(1, 7, L0); c.set(2, 7, TB)
    c.set(1, 8, L1); c.set(2, 8, TS)

    # --- East half-lane trench section (x=16..30, y=5..11) ---
    # Smooth north cut lip y=5 (x=17..28)
    for x in range(17, 29):
        c.set(x, 5, L0 if (x % 3 != 0) else L1)
    # North hot-tar overband seam y=6 (x=16..29)
    for x in range(16, 29):
        c.set(x, 6, TB if x in (19, 24, 28) else TS)
    c.set(29, 6, L0)
    # South tarred joint seam y=10 (x=16..29) & south mineral cut lip y=11 (x=16..28)
    for x in range(16, 29):
        c.set(x, 10, TS if x in (18, 25) else TB)
        c.set(x, 11, L1 if (x % 2 == 0) else L0)
    c.set(29, 10, L1)
    # East chamfered end cap (x=29..30, y=7..9)
    c.set(29, 7, TB); c.set(30, 7, L1)
    c.set(29, 8, TS); c.set(30, 8, L0)
    c.set(29, 9, TB); c.set(30, 9, L1)

    # --- Mottled compacted asphalt interior + x=16 transverse tar cold-joint ---
    # West interior rows y=6..8, x=3..15 (13px wide)
    west_rows = {
        6: [T4, AG, T5, T4, IB, T5, T3, PV, T5, T4, AG, T4, IB],
        7: [T5, T4, T3, PV, T5, T4, AG, T4, IB, T5, T3, T5, T4],
        8: [IB, T5, AG, T4, T5, T3, T5, T4, PV, T4, IB, AG, T4],
    }
    for y, cols in west_rows.items():
        for dx, col in enumerate(cols):
            c.set(3 + dx, y, col)

    # Transverse cold-joint tar seam at x=16 (y=6..9) where the two paving passes meet
    c.set(16, 6, TS)
    c.set(16, 7, TB)
    c.set(16, 8, TB)
    c.set(16, 9, TS)

    # East interior rows y=7..9, x=17..28 (12px wide)
    east_rows = {
        7: [T4, PV, T5, T4, T3, AG, T5, IB, T4, T5, PV, T4],
        8: [T5, T4, IB, AG, T5, T4, PV, T5, T3, AG, T4, T5],
        9: [IB, T5, T4, T3, T5, AG, T4, T4, IB, T5, T3, PV],
    }
    for y, cols in east_rows.items():
        for dx, col in enumerate(cols):
            c.set(17 + dx, y, col)

    return c.save("jp-ogv2-st-lane-trench.png")


def main() -> None:
    outputs = [
        gen_earth_accent_4(),
        gen_earth_accent_5(),
        gen_hedge_sl(),
        gen_hedge_sr(),
        gen_lane_patch(),
        gen_lane_trench(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
