#!/usr/bin/env python3
"""OGv2 Modern Campus Rooftop — Round 12->13 Batch A: 6 Modular School Rooftop Tiles & Structures.

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/object-gen-v2/palettes/fable-city.json with:
- Unmistakable 3/4 top-down perspective (25~40% visible top planes, top-left lighting, grounded cast shadows)
- Material-tinted outlines with ZERO #000000 pure black (black == 0)
- 100% palette-locked opaque pixels (pv == 0)
- Strict binary alpha 0 or 255 (av == 0)
- Low-contrast seamless walkable rooftop slab terrain (OKLab dL <= 18.0, adj_dL <= 2.8)
- Horizontally seamless north chain-link safety fence (with alpha=0 diamond sky mesh) & south parapet rail
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "rooftop-ogv2" / "pieces"
SHEET_PATH = ROOT / "tiledata" / "modern-campus" / "rooftop-ogv2" / "sheet_b1_4x.png"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = CLEAR) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [bg for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        im = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


def hhash(x: int, y: int, period: int = 32, salt: int = 0) -> int:
    """Deterministic horizontally-periodic integer hash in 0..255."""
    xm = x % period
    v = (xm * 37 + y * 59 + salt * 97 + (xm * y) * 13) ^ (xm * 17 + y * 23)
    return (v ^ (v >> 4)) & 255


def whash64(x: int, y: int, salt: int = 0) -> int:
    """Deterministic 2D-periodic (64x64 wrap-safe) hash in 0..255."""
    xm = x % 64
    ym = y % 64
    v = (xm * 41 + ym * 67 + salt * 103 + ((xm ^ ym) * 19)) ^ (xm * 11 + ym * 29)
    return (v ^ (v >> 5)) & 255


# ==============================================================================
# 1. mc-roof-floor-terrain.png (64x64 = 4x4 tiles, 100% opaque seamless terrain)
#    Strict Terrain Budget: OKLab dL <= 18.0, mean adj |dL| <= 2.8, 4-edge wrap
# ==============================================================================
def build_roof_floor_terrain() -> Canvas:
    """Weathered waterproof gray-green / slate-concrete school rooftop slabs."""
    # Carefully locked low-contrast rooftop slab sub-palette:
    # Min L = concrete[2] (#706a80, L=53.8), Max L = kuro[6] (#949aa2, L=68.4) -> span = 14.6 dL <= 18.0!
    j_dark = R["concrete"][2]     # L=53.8 expansion joint tar sealant
    j_edge = R["pavement"][3]     # L=55.8 joint recess / weathered edge
    s_damp = R["kuro"][5]         # L=56.8 cool slate damp recess
    u_olive = R["flagstone"][3]   # L=58.2 weathered olive-concrete patina
    u_green = R["midori"][4]      # L=58.3 muted gray-green waterproof urethane patina
    moss_c = R["moss"][3]         # L=59.2 tiny joint-corner moss trace
    c_dark = R["ibushi"][4]       # L=59.3 cool slate-concrete lower mid
    c_mid = R["lane"][2]          # L=60.9 neutral concrete mid
    sheen_d = R["tile"][4]        # L=61.7 rain-damp slate sheen inner
    c_base = R["steel"][4]        # L=63.1 primary cool gray-slate concrete slab
    c_warm = R["concrete"][3]     # L=64.2 light weathered concrete aggregate
    sheen_l = R["kawara"][5]      # L=66.5 faint rain-damp sky reflection glint
    bevel_w = R["flagstone"][4]   # L=68.1 warm gray-green sunlit slab lip
    bevel_c = R["kuro"][6]        # L=68.4 cool sunlit expansion joint lip

    cv = Canvas(64, 64, c_base)

    def p64(x: int, y: int, c: tuple[int, int, int, int]) -> None:
        cv.p(x % 64, y % 64, c)

    def hspan64(x0: int, w: int, y: int, c: tuple[int, int, int, int]) -> None:
        for dx in range(w):
            p64(x0 + dx, y, c)

    # 1) Staggered trowel-smoothed concrete & weathered olive-slate surface weave
    #    Uses staggered 4x2 horizontal masonry/trowel clusters (periodic mod 64, zero rectangular islands)
    for by in range(32):
        y0 = by * 2
        stagger = (by % 2) * 2
        for bx in range(16):
            x0 = bx * 4 + stagger
            h = whash64(bx * 4, by * 2, salt=17)
            if h < 42:
                tone = c_mid
            elif h < 78:
                tone = c_warm
            elif h < 110:
                tone = u_olive
            elif h < 134:
                tone = c_dark
            elif h < 148:
                tone = bevel_w
            else:
                tone = c_base
            for dy in range(2):
                hspan64(x0, 4, y0 + dy, tone)

    # 2) Organic irregular weathered gray-green urethane patina drifts (tapered horizontal scanlines)
    patina_drifts = [
        (6, 7, [(1, 5), (0, 8), (1, 7), (3, 4)]),
        (19, 21, [(1, 4), (0, 6), (2, 4)]),
        (38, 9, [(2, 5), (0, 8), (1, 6), (3, 3)]),
        (50, 22, [(1, 5), (0, 7), (2, 4)]),
        (9, 40, [(2, 5), (0, 8), (1, 6)]),
        (21, 52, [(1, 4), (0, 6), (1, 4)]),
        (39, 43, [(1, 6), (0, 8), (2, 5)]),
        (51, 54, [(1, 4), (0, 6), (2, 3)]),
    ]
    for px0, py0, rows in patina_drifts:
        for dy, (ox, rw) in enumerate(rows):
            hspan64(px0 + ox - 1, rw + 2, py0 + dy, u_olive)
            hspan64(px0 + ox, rw, py0 + dy, u_green if dy < len(rows) - 1 else u_olive)

    # 3) Organic tapered rain-damp sheen puddles reflecting overcast sky (zero boxy edges!)
    puddles = [
        (11, 14, [(2, 4), (0, 7), (1, 5)], (2, 1, 3)),
        (43, 16, [(1, 5), (0, 8), (2, 5)], (2, 1, 4)),
        (13, 47, [(1, 5), (0, 7), (2, 4)], (2, 1, 3)),
        (44, 49, [(1, 4), (0, 6), (1, 4)], (2, 1, 2)),
        (25, 9, [(1, 3), (0, 5)], (1, 1, 2)),
        (56, 37, [(1, 3), (0, 5)], (1, 1, 2)),
    ]
    for dx0, dy0, rows, glint in puddles:
        for dy, (ox, rw) in enumerate(rows):
            hspan64(dx0 + ox - 1, rw + 2, dy0 + dy, s_damp)
            hspan64(dx0 + ox, rw, dy0 + dy, sheen_d)
        gx, gy, gw = glint
        hspan64(dx0 + gx, gw, dy0 + gy, sheen_l)

    # 4) Subtle slab aggregate & trowel speckles (2~3px horizontal micro-strokes)
    accents = [
        (8, 25, 3, c_dark), (23, 13, 2, bevel_c), (17, 27, 3, bevel_w),
        (36, 25, 3, c_dark), (55, 13, 2, bevel_c), (42, 27, 3, c_warm),
        (7, 56, 3, bevel_w), (25, 41, 3, c_dark), (16, 58, 2, bevel_c),
        (38, 57, 3, c_dark), (57, 45, 2, bevel_c), (47, 36, 3, bevel_w),
    ]
    for ax, ay, aw, ac in accents:
        hspan64(ax, aw, ay, ac)

    # 5) Faint 16px hairline control saw-cuts at x in {16, 48} and y in {16, 48}
    for sc in (16, 48):
        for t in range(64):
            if (t % 32) in (0, 1, 31):
                continue
            if ((t // 4) + (sc // 16)) % 3 == 1:
                p64(sc, t, c_dark)
            if ((t // 4) + (sc // 16)) % 3 == 2:
                p64(t, sc, c_dark)

    # 6) Primary 32px Expansion Joint Grid at x in {0, 32} and y in {0, 32}
    for j in (0, 32):
        for t in range(64):
            # Subtle shadow/wear margin before joint (x=31, 63 and y=31, 63)
            pre_c = c_dark if ((t // 5) % 2 == 0) else u_olive
            p64(j - 1, t, pre_c)
            p64(t, j - 1, pre_c)

            # Sunlit slab bevel lip right/below expansion joint (x=1, 33 and y=1, 33)
            seg = (t // 6) % 3
            if seg == 0:
                p64(j + 1, t, bevel_c)
                p64(t, j + 1, bevel_c)
            elif seg == 1:
                p64(j + 1, t, c_warm)
                p64(t, j + 1, bevel_w)
            else:
                p64(j + 1, t, bevel_w)
                p64(t, j + 1, c_warm)

    # Continuous weathered caulk lines along the 32px expansion joints
    for j in (0, 32):
        for t in range(64):
            c_joint = j_dark if ((t // 4) % 3 != 2) else j_edge
            p64(j, t, c_joint)
            p64(t, j, c_joint)

    # Damp intersection corners + tiny authentic moss trace at the 4 slab cross-joints
    for jx in (0, 32):
        for jy in (0, 32):
            p64(jx, jy, j_dark)
            p64(jx + 1, jy + 1, s_damp)
            p64(jx + 2, jy + 1, moss_c)
            p64(jx + 1, jy + 2, moss_c)
            p64(jx + 2, jy + 2, u_olive)
            p64(jx - 1, jy - 1, j_edge)
            p64(jx - 2, jy - 1, u_olive)

    return cv


# ==============================================================================
# 2. mc-roof-stairwell-penthouse.png (80x64 = 5x4 tiles)
#    3/4 concrete stairwell access penthouse:
#    - y=0..23: beveled weathered concrete roof slab with parapet lip, metal exhaust cap, rain stains
#    - y=24..63: gray-beige concrete facade, overhanging metal awning, centered steel exit door
#      (x=32..47, y=40..62) with recessed glass slit & push-bar, left louver vent,
#      bulkhead caged lamp beside door, bolted steel roof-access ladder on right!
# ==============================================================================
def build_stairwell_penthouse() -> Canvas:
    cv = Canvas(80, 64, CLEAR)

    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    gl = R["glass"]
    stn = R["stone"]
    kw = R["kawara"]
    ib = R["ibushi"]
    md = R["midori"]
    yl = R["yellow"]
    cr = R["cream"]

    # 1) Grounded 3/4 top-left-lit cast shadow (right + bottom, strictly binary alpha=255)
    # Right side wall/eaves cast shadow tapering from y=25..62
    for y in range(25, 62):
        reach = 76 + min(3, (y - 25) // 10)
        cv.hline(73, reach, y, pv[1])
        cv.hline(73, min(reach, 75), y, pv[0])
    # Bottom ground contact & drop shadow
    cv.hline(5, 78, 62, pv[0])
    cv.hline(7, 79, 63, pv[1])
    cv.p(5, 63, CLEAR)

    # 2) Top Roof Slab & Parapet Rim (y=1..23, x=2..74 — overhanging wall x=4..72 by 2px!)
    # Outer material-tinted roof outline
    cv.hline(3, 73, 1, c[1])
    cv.vline(2, 2, 23, c[1])
    cv.vline(74, 2, 23, c[0])

    # Sunlit outer parapet coping crown (top, left, right, front)
    cv.hline(3, 73, 2, c[6])
    cv.hline(3, 73, 3, c[5])
    cv.rect(3, 4, 4, 20, c[5])    # left parapet cap top
    cv.rect(72, 4, 73, 20, c[4])  # right parapet cap top

    # Inner parapet drop wall at north & west (casting shadow onto sunken roof slab)
    cv.hline(5, 71, 4, c[1])
    cv.hline(5, 71, 5, c[2])
    cv.vline(5, 5, 19, c[2])
    cv.vline(71, 5, 19, c[4])     # sunlit inner west-facing face of right parapet

    # Sunken inner waterproof roof deck (x=6..70, y=6..19)
    cv.rect(6, 6, 70, 19, ib[4])
    for ry in range(6, 20):
        for rx in range(6, 71):
            h = hhash(rx, ry, period=64, salt=19)
            if h < 45:
                cv.p(rx, ry, st[4])
            elif h < 75:
                cv.p(rx, ry, c[3])
            elif h < 98:
                cv.p(rx, ry, md[4])
    # Expansion joint seams across penthouse roof slab
    cv.vline(38, 6, 19, c[2])
    cv.vline(39, 6, 19, ib[5])
    # Subtle rain stains & ponding around roof corners / scupper drain
    cv.rect(6, 6, 12, 8, c[2])
    cv.rect(6, 16, 13, 19, pv[2])
    cv.rect(7, 17, 10, 18, pv[1])  # roof drain grate
    cv.p(8, 17, st[3])
    cv.p(10, 17, st[3])
    cv.rect(64, 6, 70, 8, c[2])
    cv.rect(62, 17, 70, 19, c[2])

    # Metal Exhaust Cap / Rooftop Mushroom Ventilator on top slab (x=16..28, y=3..15)
    # Cast shadow on roof slab
    cv.rect(23, 11, 30, 15, c[1])
    cv.rect(25, 12, 31, 14, pv[1])
    # Concrete curb base (x=18..26, y=11..15)
    cv.rect(18, 11, 26, 15, c[3])
    cv.hline(18, 26, 11, c[5])
    cv.hline(18, 26, 15, c[1])
    cv.vline(26, 11, 15, c[2])
    # Cylindrical steel vent neck (x=20..24, y=8..12)
    cv.rect(20, 8, 24, 12, st[3])
    cv.vline(20, 8, 12, st[5])
    cv.vline(24, 8, 12, st[1])
    # Conical galvanized exhaust hood dome (x=16..28, y=3..9)
    cv.hline(20, 24, 3, st[1])
    cv.hline(18, 26, 4, st[1])
    cv.hline(19, 25, 4, st[6])
    cv.hline(17, 27, 5, st[5])
    cv.hline(18, 22, 5, R["coolwhite"][5])
    cv.hline(16, 28, 6, st[4])
    cv.hline(17, 21, 6, st[6])
    cv.hline(25, 27, 6, st[2])
    cv.hline(16, 28, 7, st[2])
    cv.hline(17, 22, 7, st[4])
    cv.hline(17, 27, 8, st[0])
    cv.p(16, 6, st[1])
    cv.p(28, 6, st[0])

    # Low Steel Maintenance Junction / Vent Box on right roof deck (x=47..55, y=10..16)
    cv.rect(53, 12, 58, 16, c[1])  # box shadow
    cv.rect(47, 10, 54, 12, st[5])
    cv.hline(47, 54, 10, st[1])
    cv.rect(47, 13, 54, 15, st[3])
    cv.vline(54, 11, 15, st[2])
    cv.hline(47, 54, 16, st[1])

    # Front Parapet Coping & Overhanging Roof Cornice (y=20..24, x=2..74)
    cv.hline(3, 73, 20, c[6])
    cv.hline(3, 73, 21, c[5])
    for jx in (18, 38, 58):
        cv.vline(jx, 20, 23, c[2])
        cv.vline(jx + 1, 20, 21, c[6])
    cv.hline(2, 74, 22, c[3])
    cv.hline(2, 74, 23, c[2])
    cv.vline(2, 20, 23, c[2])
    cv.vline(74, 20, 23, c[0])
    cv.hline(2, 74, 24, c[0])  # crisp cornice drip lip

    # 3) Front Stairwell Concrete Facade (x=4..72, y=25..61)
    cv.rect(4, 25, 72, 61, c[4])
    # Subtle gray-beige weathered school concrete texture
    for wy in range(27, 58):
        for wx in range(6, 70):
            h = hhash(wx, wy, period=80, salt=31)
            if h < 42:
                cv.p(wx, wy, stn[5])
            elif h < 74:
                cv.p(wx, wy, c[3])
            elif h < 92:
                cv.p(wx, wy, R["kinari"][2])

    # Formwork horizontal concrete pour seams & tie-rod dimples
    for sy in (33, 47):
        cv.hline(5, 71, sy, c[3])
        for tx in range(10, 68, 12):
            cv.p(tx, sy - 2, c[2])
            cv.p(tx, sy + 2, c[2])

    # Left sunlit corner pilaster & right shaded corner return + material outlines
    cv.vline(4, 25, 61, c[1])
    cv.vline(5, 27, 58, c[5])
    cv.vline(6, 27, 58, c[5])
    cv.rect(70, 25, 71, 58, c[2])
    cv.vline(72, 25, 61, c[0])

    # Deep eaves shadow under overhanging roof slab (y=25..26) + subtle rain streaks
    cv.hline(5, 71, 25, c[1])
    cv.hline(5, 71, 26, c[2])
    for sx, slen in ((9, 6), (18, 8), (53, 7), (68, 9)):
        for dy in range(slen):
            cv.p(sx, 27 + dy, c[2] if dy < slen // 2 else c[3])

    # Heavy concrete base plinth / curb (y=58..61, x=3..73)
    cv.hline(4, 72, 58, c[5])
    cv.rect(4, 59, 72, 60, pv[3])
    cv.hline(69, 72, 59, pv[2])
    cv.hline(69, 72, 60, pv[2])
    cv.hline(3, 73, 61, c[0])
    cv.vline(3, 59, 61, c[1])
    cv.vline(73, 59, 61, c[0])

    # 4) Left Wall Louver Air Vent (x=10..21, y=36..48)
    # Cast shadow right/below vent frame
    cv.vline(22, 37, 49, c[2])
    cv.hline(11, 22, 49, c[2])
    # Galvanized vent outer flange
    cv.rect(10, 36, 21, 48, st[1])
    cv.hline(10, 20, 36, st[5])
    cv.vline(10, 36, 47, st[5])
    cv.rect(11, 37, 20, 47, st[3])
    # Angled horizontal louver blades + dark shadowed vent gaps
    for ly in (38, 41, 44, 46):
        cv.hline(12, 19, ly, st[5])
        if ly + 1 <= 47:
            cv.hline(12, 19, ly + 1, R["kuro"][1])
    # Faint weathering rain drip below louver corners
    cv.vline(11, 49, 53, stn[3])
    cv.vline(20, 49, 54, c[2])

    # 5) Bulkhead Caged Lamp Beside the Door (x=25..28, y=41..46)
    # Subtle warm ambient glow on concrete around fixture
    cv.rect(24, 40, 29, 47, cr[3])
    # Cast-iron / dark steel oval bulkhead housing & wire cage
    cv.rect(25, 41, 28, 46, st[1])
    cv.p(25, 41, c[3])
    cv.p(28, 41, c[2])
    cv.p(25, 46, c[3])
    cv.p(28, 46, c[2])
    # Glowing amber-warm glass core + horizontal cage bar
    cv.rect(26, 42, 27, 45, yl[4])
    cv.p(26, 42, yl[5])
    cv.p(26, 43, cr[6])
    cv.hline(25, 28, 44, st[2])  # protective cage rib across bulb
    # Electrical conduit pipe feeding lamp from awning
    cv.vline(26, 38, 40, st[2])

    # 6) Protruding Metal Overhang Awning (x=28..51, y=34..39) above Centered Door
    # Diagonal steel support brackets & wall cast shadow
    cv.rect(29, 38, 52, 41, c[1])
    cv.vline(29, 37, 41, st[1])
    cv.vline(50, 37, 41, st[0])
    # 3/4 Sloped Corrugated Galvanized Canopy Top (x=28..51, y=34..37)
    cv.hline(29, 50, 34, st[1])
    cv.rect(28, 35, 51, 36, kw[5])
    cv.hline(29, 49, 35, st[6])
    # Ribbed standing-seam corrugations across canopy top
    for rx in range(30, 50, 4):
        cv.vline(rx, 35, 36, R["coolwhite"][5])
        cv.vline(rx + 1, 35, 36, kw[4])
    # Front vertical awning fascia & drip edge (y=37..38)
    cv.hline(28, 51, 37, st[4])
    cv.hline(28, 51, 38, st[1])
    cv.vline(28, 35, 38, st[2])
    cv.vline(51, 35, 38, st[0])

    # 7) Centered Heavy Galvanized Steel Rooftop Exit Door (col dx=2: x=32..47, y=40..61)
    # Recessed concrete doorway reveal
    cv.vline(31, 39, 60, c[1])
    cv.vline(48, 39, 60, c[5])
    # Steel door frame (x=32..47, y=40..60)
    cv.rect(32, 40, 47, 60, st[1])
    cv.hline(32, 47, 40, st[0])
    cv.vline(32, 40, 59, st[2])

    # Heavy galvanized steel door leaf (x=33..46, y=41..59)
    cv.rect(33, 41, 46, 59, st[3])
    # Top shadow cast onto door by overhanging awning
    cv.hline(33, 46, 41, st[1])
    cv.hline(33, 46, 42, st[2])
    # Crisp 3D stamped door panel bevel
    cv.vline(34, 43, 57, st[4])
    cv.vline(45, 43, 57, st[2])
    # Heavy-duty door hinges on left jamb (x=33)
    for hy in (44, 50, 56):
        cv.p(33, hy, st[5])
        cv.p(33, hy + 1, st[1])

    # Recessed Wire-Glass Vision Slit (x=37..42, y=43..49)
    cv.rect(37, 43, 42, 49, st[1])
    cv.hline(37, 42, 49, st[5])  # sunlit bottom metal glazing bead
    cv.vline(42, 43, 49, st[4])
    cv.rect(38, 44, 41, 48, gl[1])
    cv.p(38, 44, gl[3])
    cv.p(39, 44, gl[5])
    cv.p(38, 45, gl[5])
    cv.p(40, 45, gl[3])
    cv.p(39, 46, gl[4])
    cv.p(41, 46, gl[2])
    cv.p(40, 47, gl[3])
    cv.p(41, 48, gl[2])

    # Horizontal Panic Push-Bar Handle (x=35..45, y=51..52)
    cv.hline(35, 45, 51, st[6])
    cv.hline(35, 45, 52, st[4])
    cv.hline(35, 45, 53, st[1])  # bar drop shadow
    cv.rect(35, 51, 36, 52, st[2])  # left latch mount
    cv.rect(44, 51, 45, 52, st[5])  # right push latch head

    # Lower stainless kickplate (y=57..59) & concrete threshold step (x=31..48, y=60..61)
    cv.rect(34, 57, 45, 58, st[2])
    cv.hline(34, 45, 57, st[4])
    cv.hline(31, 48, 60, c[5])
    cv.hline(31, 48, 61, pv[1])
    cv.p(31, 60, c[3])
    cv.p(48, 60, c[3])

    # 8) Bolted Steel Roof-Access Wall Ladder on the Right Side (x=57..66, y=18..59)
    # Offset wall shadow (shifted +2px right & +1px down onto concrete facade!)
    cv.vline(60, 25, 58, c[2])
    cv.vline(67, 25, 58, c[1])
    for ry in range(26, 59, 4):
        cv.hline(60, 67, ry + 1, c[2])

    # Wall standoff mounting brackets bolted into concrete
    for by in (28, 40, 52):
        cv.rect(57, by, 59, by + 1, st[1])
        cv.rect(64, by, 66, by + 1, st[1])
        cv.p(57, by, st[4])
        cv.p(64, by, st[4])

    # Top curved safety grab-loops rising above parapet coping onto roof (y=18..24)
    cv.hline(58, 60, 18, st[5])
    cv.hline(64, 66, 18, st[5])
    cv.vline(60, 18, 21, st[2])
    cv.vline(66, 18, 21, st[1])

    # Vertical galvanized steel side rails (x=58..59 and x=64..65, y=19..59)
    cv.vline(58, 19, 59, st[6])
    cv.vline(59, 19, 59, st[1])
    cv.vline(64, 19, 59, st[5])
    cv.vline(65, 19, 59, st[0])

    # Horizontal steel rungs every 4px
    for ry in range(26, 59, 4):
        cv.hline(59, 64, ry, st[5])
        if ry + 1 <= 59:
            cv.hline(59, 64, ry + 1, st[1])

    # Upper safety hoop band around top of ladder (y=28..34)
    cv.hline(56, 66, 29, st[4])
    cv.hline(56, 66, 30, st[1])
    cv.vline(56, 29, 34, st[4])
    cv.vline(66, 29, 34, st[2])
    cv.hline(56, 66, 34, st[3])

    return cv


# ==============================================================================
# 3. mc-roof-fence-n.png (32x48 = 2x3 tiles, HORIZONTALLY SEAMLESS x=0..31)
#    Galvanized chain-link school rooftop safety fence above concrete parapet curb:
#    - y=4..7: inward-angled top security rail
#    - y=8..31: tubular steel posts at x=3..4 & x=19..20, crisp horizontal steel rails,
#      open diamond wire-mesh lattice (alpha=255 steel wires + alpha=0 sky openings!)
#    - y=32..47: 3/4 weathered concrete parapet cap & inner face + y=46..47 AO shadow
# ==============================================================================
def build_roof_fence_n() -> Canvas:
    cv = Canvas(32, 48, CLEAR)

    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    md = R["midori"]

    # 1) Open Diagonal Diamond Chain-Link Wire Mesh (y=10..18 and y=21..29)
    # Period-4 diamond lattice: (x+y)%4==0 or (x-y)%4==0 -> 32%4==0, 100% seamless x=31->x=0!
    # Leaves clean 5-pixel '+' diamond sky openings (alpha=0) so stormy sky/city shows through!
    for y in range(10, 30):
        if y in (19, 20):
            continue
        for x in range(32):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                # Twisted wire knuckle intersection
                cv.p(x, y, cw[3] if ((x // 2 + y // 2) % 2 == 0) else st[5])
            elif d1:
                # Sun-catching diagonal wire strand
                cv.p(x, y, st[5] if y < 22 else st[4])
            elif d2:
                # Balanced counter-diagonal galvanized wire strand so diamond ◇ mesh reads crisply
                cv.p(x, y, st[4] if y < 25 else st[3])

    # 2) Inward-Angled Top Security Extension & Tension Wires (y=4..7)
    # Topmost continuous anti-climb pipe at y=4..5 (shifted slightly inward in 3/4 view)
    cv.hline(0, 31, 4, cw[4])
    cv.hline(0, 31, 5, st[2])
    # Taut horizontal security tension wire at y=6 (open sky above & below at y=7!)
    for x in range(32):
        # Periodic tension wire glint with open sky gaps at y=7
        if x % 2 == 0:
            cv.p(x, 6, st[4] if (x % 4 == 0) else st[3])

    # 3) Crisp Horizontal Galvanized Steel Frame Rails
    # Upper main frame pipe (y=8..9)
    cv.hline(0, 31, 8, st[6])
    cv.hline(0, 31, 9, st[1])
    # Middle horizontal stiffening rail (y=19..20)
    cv.hline(0, 31, 19, st[5])
    cv.hline(0, 31, 20, st[2])
    # Lower frame tension rail just above parapet cap (y=30..31)
    cv.hline(0, 31, 30, st[4])
    cv.hline(0, 31, 31, st[1])

    # 4) Vertical Tubular Galvanized Steel Posts at x=3..4 and x=19..20 (exact 16px period!)
    for px in (3, 19):
        # Angled top security bracket arm connecting y=4..8
        cv.p(px - 1, 4, st[6])
        cv.p(px, 4, cw[5])
        cv.p(px + 1, 4, st[2])
        cv.p(px - 1, 5, st[4])
        cv.p(px, 6, st[5])
        cv.p(px + 1, 6, st[1])
        cv.p(px, 7, st[6])
        cv.p(px + 1, 7, st[1])

        # Main vertical tubular post shaft (y=8..33)
        cv.vline(px, 8, 33, st[6])      # sunlit left half of steel tube
        cv.vline(px + 1, 8, 33, st[1])  # shaded right half of steel tube
        # Pipe clamp collar knuckles at rail intersections
        for ky in (8, 19, 30):
            cv.p(px - 1, ky, st[4])
            cv.p(px, ky, cw[5])
            cv.p(px + 1, ky, st[2])
            cv.p(px + 2, ky, st[0])

    # 5) Bottom Row (y=32..47): 3/4 Weathered Concrete Parapet Wall Cap & Inner Face
    # Outer back edge of concrete coping (y=32)
    cv.hline(0, 31, 32, c[1])
    # 3/4 Sunlit Concrete Parapet Top Coping Plane (y=33..35)
    cv.hline(0, 31, 33, c[5])
    cv.hline(0, 31, 34, c[4])
    cv.hline(0, 31, 35, c[6])  # crisp sunlit front bevel of coping

    # Expansion joint score lines across parapet every 16px (x=11, 27)
    for jx in (11, 27):
        cv.p(jx, 32, pv[1])
        cv.vline(jx, 33, 35, c[2])
        cv.vline((jx + 1) % 32, 33, 35, c[6])

    # Bolted steel post base flanges anchored onto concrete coping top (x=2..5 & x=18..21)
    for px in (3, 19):
        cv.hline(px - 1, px + 2, 33, st[5])
        cv.hline(px - 1, px + 2, 34, st[1])
        cv.p(px, 32, st[6])
        cv.p(px + 1, 32, st[1])
        # Small top-left-lit cast shadow from post onto parapet cap
        cv.p(px + 3, 34, c[3])
        cv.p(px + 4, 34, c[3])

    # Parapet coping overhang drip lip (y=36) & under-lip shadow (y=37)
    cv.hline(0, 31, 36, c[1])
    cv.hline(0, 31, 37, c[2])

    # Inner vertical concrete parapet wall (y=38..44) with periodic weathered streaks
    for y in range(38, 45):
        for x in range(32):
            h = hhash(x, y, period=32, salt=43)
            base = c[3] if y < 43 else c[2]
            if x in (11, 27):
                base = c[2]  # expansion joint vertical seam
            elif x in (4, 20) and y < 42:
                base = c[2]  # faint rain drip below post anchor
            elif h < 38:
                base = pv[3]
            elif h < 66 and y < 42:
                base = c[4]
            cv.p(x, y, base)

    # Waterproof urethane cove flashing at wall-to-slab base (y=45)
    for x in range(32):
        cv.p(x, 45, md[3] if (hhash(x, 45, period=32, salt=9) < 150) else pv[2])

    # Solid grounded rooftop contact AO shadow (y=46..47)
    cv.hline(0, 31, 46, pv[1])
    for x in range(32):
        cv.p(x, 47, c[2] if (x % 4 == 2) else pv[2])

    return cv


# ==============================================================================
# 4. mc-roof-fence-s.png (32x32 = 2x2 tiles, HORIZONTALLY SEAMLESS x=0..31)
#    South foreground concrete rooftop parapet wall & tubular steel handrail
#    dropping down over the school building facade edge:
#    - Row 0 (y=0..15): tubular steel handrail + sunlit concrete parapet top coping
#    - Row 1 (y=16..31): darker exterior concrete roof cornice + rain drip shadow edge
# ==============================================================================
def build_roof_fence_s() -> Canvas:
    cv = Canvas(32, 32, CLEAR)

    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    gl = R["glass"]

    # Row 0 (y=0..15): Low Tubular Steel Safety Handrail + Broad Sunlit Concrete Parapet Top
    # y=0 stays CLEAR so rooftop floor shows cleanly right up to the handrail!
    # Upper tubular galvanized steel handrail (y=1..2)
    cv.hline(0, 31, 1, cw[4])
    cv.hline(0, 31, 2, st[1])
    # y=3..4 CLEAR sky/floor gap through railing!
    # Thin mid safety bar at y=5 (y=6 CLEAR gap!)
    cv.hline(0, 31, 5, st[4])

    # Inner parapet base curb shadow line where parapet meets south rooftop floor (y=7)
    cv.hline(0, 31, 7, pv[1])

    # Broad 3/4 Sunlit Concrete Parapet Coping Slab (y=8..13)
    for y in range(8, 14):
        for x in range(32):
            h = hhash(x, y, period=32, salt=61)
            tone = c[5]
            if y == 8:
                tone = c[4]
            elif y == 13:
                tone = c[6]  # crisp sunlit outer front edge
            elif h < 44:
                tone = c[4]
            elif h < 72:
                tone = c[6]
            cv.p(x, y, tone)

    # Coping expansion joint mortar lines at x=11 and x=27 (matching fence-n!)
    for jx in (11, 27):
        cv.vline(jx, 8, 15, c[2])
        cv.vline((jx + 1) % 32, 8, 13, c[6])

    # Vertical steel handrail stanchion posts every 16px at x=3..4 and x=19..20
    for px in (3, 19):
        cv.vline(px, 1, 9, st[6])
        cv.vline(px + 1, 1, 9, st[1])
        cv.p(px, 1, cw[5])
        # Bolted steel base flange on sunlit parapet top (y=9..10) + short cast shadow
        cv.hline(px - 1, px + 2, 9, st[4])
        cv.hline(px - 1, px + 2, 10, st[1])
        cv.p(px + 3, 10, c[3])
        cv.p(px + 4, 10, c[4])

    # Upper cornice step & beveled front lip (y=14..15)
    cv.hline(0, 31, 14, c[3])
    cv.hline(0, 31, 15, c[1])

    # Row 1 (y=16..31): Darker Exterior Concrete Roof Cornice + Rain Drip Shadow Edge
    # Deep eaves overhang shadow band (y=16..17)
    cv.hline(0, 31, 16, pv[0])
    cv.hline(0, 31, 17, c[0])

    # Exterior school building upper spandrel concrete fascia (y=18..24)
    for y in range(18, 25):
        for x in range(32):
            h = hhash(x, y, period=32, salt=77)
            tone = pv[2] if y < 22 else c[2]
            if y == 21:
                # Recessed architectural horizontal reveal groove
                tone = pv[1]
            elif y == 22:
                tone = pv[3]
            elif h < 42:
                tone = c[1]
            elif h < 74:
                tone = pv[3]
            # Authentic vertical rainwater drip stains under parapet joints & posts
            if x in (11, 27) or (x in (4, 20) and y < 21):
                tone = pv[1] if y != 21 else c[0]
            cv.p(x, y, tone)

    # Secondary lower cornice molding belt (y=25..27)
    cv.hline(0, 31, 25, c[4])
    cv.hline(0, 31, 26, pv[2])
    cv.hline(0, 31, 27, pv[0])

    # Rain-drip shadow edge dropping over upper classroom window lintels (y=28..31)
    cv.hline(0, 31, 28, kr[1])
    for x in range(32):
        in_win = (3 <= (x % 16) <= 13)
        if in_win:
            cv.p(x, 29, st[1])
            cv.p(x, 30, gl[1] if (x % 16 in (5, 6)) else gl[0])
            cv.p(x, 31, st[0])
        else:
            # Exterior concrete mullion pier between classroom windows
            cv.p(x, 29, pv[1])
            cv.p(x, 30, pv[2] if (x % 16 == 1) else pv[1])
            cv.p(x, 31, pv[0])

    return cv


# ==============================================================================
# 5. mc-roof-water-tank.png (48x48 = 3x3 tiles)
#    Elevated school rooftop cylindrical/panelized FRP fiberglass water tank:
#    - Rounded coolwhite/light-gray body with steel strapping bands
#    - Top inspection hatch dome (unmistakable 3/4 top plane!)
#    - Galvanized steel I-beam support trestle legs on concrete footing pads
#    - Side steel service ladder & blue/steel intake pipes with cast shadow beneath!
# ==============================================================================
def build_water_tank() -> Canvas:
    cv = Canvas(48, 48, CLEAR)

    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    c = R["concrete"]
    pv = R["pavement"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    rd = R["red"]
    kw = R["kawara"]

    # 1) Ground Cast Shadow beneath elevated trestle & pipes (strictly opaque alpha=255)
    for y in range(36, 46):
        for x in range(8, 45):
            dx = (x - 26.0) / 17.5
            dy = (y - 41.0) / 4.8
            if dx * dx + dy * dy <= 1.0:
                cv.p(x, y, pv[1] if (dx * dx + dy * dy < 0.62) else pv[2])

    # 2) Rear Concrete Footing Pads & Rear Recessed Trestle Legs
    for fx in (12, 27):
        cv.rect(fx, 35, fx + 3, 37, c[2])
        cv.hline(fx, fx + 3, 35, c[4])
        cv.vline(fx + 1, 29, 35, st[2])
        cv.vline(fx + 2, 29, 35, st[0])

    # Diagonal galvanized steel X-bracing under tank cradle (y=31..40, x=11..31)
    for i in range(10):
        x_a = 11 + i * 2
        x_b = 30 - i * 2
        y_br = 31 + i
        cv.p(x_a, y_br, st[3])
        cv.p(x_a + 1, y_br, st[1])
        cv.p(x_b, y_br, st[4])
        cv.p(x_b + 1, y_br, st[1])

    # Front Concrete Footing Pads (front-left x=8..13, front-right x=28..33, y=41..44)
    for fx in (8, 28):
        cv.rect(fx, 41, fx + 5, 43, c[3])
        cv.hline(fx, fx + 5, 41, c[5])
        cv.hline(fx, fx + 5, 44, c[0])
        cv.vline(fx, 41, 44, c[2])
        cv.vline(fx + 5, 41, 44, c[1])

    # Front Galvanized Steel I-Beam Vertical Legs (x=9..12 and x=29..32, y=30..41)
    for lx in (9, 29):
        cv.vline(lx, 30, 41, st[5])      # sunlit left I-beam flange
        cv.vline(lx + 1, 30, 41, st[2])  # recessed web
        cv.vline(lx + 2, 30, 41, st[4])  # right inner flange
        cv.vline(lx + 3, 30, 41, st[0])  # dark right edge
        # Bolted base plate
        cv.hline(lx - 1, lx + 3, 41, st[4])

    # Heavy Horizontal Steel Skid I-Beam Cradle (x=7..35, y=28..31)
    cv.hline(7, 35, 28, st[5])
    cv.hline(7, 35, 29, st[2])
    cv.hline(7, 35, 30, st[4])
    cv.hline(7, 35, 31, st[0])
    for bx in range(9, 34, 4):
        cv.p(bx, 29, st[5])

    # 3) Rounded Cylindrical / Panelized FRP Fiberglass Tank Body (x=7..35, y=4..29)
    # Center cx = 21.0, radius rx = 14.0 -> x = 7..35 (29px diameter)
    cx = 21.0
    rx = 14.0

    # Vertical drum cylinder wall (y=9..28) with elliptical bottom curve (cy_bot=25.5, ry_bot=3.5)
    for x in range(7, 36):
        nx = (x - cx) / rx  # -1.0 .. +1.0
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top_edge = int(round(9.5 + 4.2 * arc))
        y_bot_edge = int(round(25.5 + 3.4 * arc))

        # Smooth 3D cylindrical fiberglass shading (top-left light source)
        if x == 7:
            body_c = cw[0]
        elif x == 35:
            body_c = st[1]
        elif nx < -0.78:
            body_c = cw[2]
        elif nx < -0.52:
            body_c = cw[4]
        elif nx < -0.18:
            body_c = cw[5]  # broad sunlit left-front fiberglass highlight
        elif nx < 0.24:
            body_c = cw[3]
        elif nx < 0.56:
            body_c = cw[2]
        elif nx < 0.82:
            body_c = cw[1]
        else:
            body_c = kw[4] if x == 34 else cw[0]  # core shadow + subtle sky bounce at x=34

        for y in range(9, y_bot_edge + 1):
            cv.p(x, y, body_c)

        # Molded FRP panel horizontal seam groove mid-body + subtle vertical panel ribs
        y_seam = int(round(17.2 + 2.6 * arc))
        if 8 <= x <= 34:
            cv.p(x, y_seam, cw[1] if nx < 0.35 else cw[0])
        if x in (13, 20, 27):
            for y in range(y_top_edge + 1, y_bot_edge):
                cv.p(x, y, cw[2] if nx < 0.1 else cw[1])
                if x + 1 <= 33 and nx < 0.3:
                    cv.p(x + 1, y, cw[5] if nx < -0.1 else cw[4])

        # Bottom curved rim outline
        cv.p(x, y_bot_edge, st[1] if nx >= 0 else cw[0])

    # Two Curved Galvanized Steel Strapping Bands wrapping the cylinder + turnbuckles!
    for band_y0 in (14.6, 21.4):
        for x in range(7, 36):
            nx = (x - cx) / rx
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            yb = int(round(band_y0 + 3.0 * arc))
            if x in (7, 35):
                cv.p(x, yb, st[0])
                cv.p(x, yb + 1, st[0])
            elif nx < -0.15:
                cv.p(x, yb, st[6])
                cv.p(x, yb + 1, st[3])
            elif nx < 0.45:
                cv.p(x, yb, st[4])
                cv.p(x, yb + 1, st[2])
            else:
                cv.p(x, yb, st[2])
                cv.p(x, yb + 1, st[0])
        # Tension turnbuckle clamp at front x=22..24
        yb_mid = int(round(band_y0 + 3.0))
        cv.rect(22, yb_mid, 24, yb_mid + 1, st[5])
        cv.p(23, yb_mid + 1, st[1])

    # 4) Unmistakable 3/4 Top Elliptical FRP Dome Plane (y=5..13, cx=21, cy=9.0, rx=14.1, ry=4.2)
    for y in range(5, 14):
        for x in range(7, 36):
            dx = (x - cx) / 14.1
            dy = (y - 9.0) / 4.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Check if pixel is on the outer 1px perimeter of the ellipse
                is_top_rim = (
                    y == 5
                    or ((x - cx) / 14.1) ** 2 + (((y - 1) - 9.0) / 4.2) ** 2 > 1.0
                )
                is_bot_rim = (
                    ((x - cx) / 14.1) ** 2 + (((y + 1) - 9.0) / 4.2) ** 2 > 1.0
                )
                if is_top_rim and dy < 0.05:
                    cv.p(x, y, cw[0] if dx < 0.35 else st[1])
                elif is_bot_rim and dy >= 0.05:
                    cv.p(x, y, wh[6] if dx < 0.25 else cw[3])
                else:
                    light = -0.65 * dx - 0.55 * dy
                    if light > 0.22:
                        c_top = wh[5]
                    elif light > -0.08:
                        c_top = cw[5]
                    elif light > -0.35:
                        c_top = cw[4]
                    else:
                        c_top = cw[3]
                    if x == 21 or y == 9:
                        c_top = cw[2] if light < 0 else cw[3]
                    cv.p(x, y, c_top)

    # Raised Circular Top Inspection Manhole Hatch Dome (x=17..25, y=2..7)
    cv.rect(22, 5, 26, 8, cw[2])  # hatch shadow on tank dome
    cv.hline(19, 23, 2, st[1])
    cv.hline(18, 24, 3, wh[5])
    cv.p(17, 4, cw[0])
    cv.hline(18, 24, 4, cw[5])
    cv.p(25, 4, st[1])
    cv.hline(17, 25, 5, cw[3])
    cv.hline(18, 21, 5, wh[5])
    cv.hline(18, 24, 6, st[2])
    cv.p(17, 5, st[2])
    cv.p(25, 5, st[1])
    # Hatch hinge & bolt dog-clamps
    cv.p(18, 3, st[4])
    cv.p(24, 4, st[3])
    cv.p(21, 6, st[5])

    # Front Water-Level Sight Tube Gauge (x=15, y=13..25, zero numerals!)
    cv.vline(15, 13, 25, st[2])
    cv.vline(15, 14, 18, gl[6])   # upper air column in glass sight tube
    cv.vline(15, 19, 24, bl[4])   # blue water level inside gauge
    cv.p(15, 19, rd[3])           # tiny red floating level bead
    cv.p(16, 13, st[4])           # top valve cock
    cv.p(16, 25, st[4])           # bottom valve cock

    # 5) Side Steel Service Ladder on Left (x=3..7, y=6..43)
    # Top curved safety arch hooking onto tank crown (y=6..9)
    cv.hline(4, 8, 6, st[5])
    cv.hline(4, 8, 7, st[1])
    # Vertical steel side rails (x=3 and x=6)
    cv.vline(3, 7, 43, st[5])
    cv.vline(4, 7, 43, st[1])
    cv.vline(6, 8, 43, st[4])
    cv.vline(7, 28, 43, st[0])
    # Horizontal rungs every 4px + standoff brackets at straps
    for ry in range(10, 43, 4):
        cv.hline(4, 6, ry, st[6])
        if ry + 1 <= 43:
            cv.hline(4, 6, ry + 1, st[1])
    cv.hline(2, 7, 43, st[2])  # ladder base footpad

    # 6) Blue Insulated Supply Pipe & Steel Overflow Pipe on Right (x=35..43, y=12..44)
    # Upper galvanized steel overflow pipe (exits x=35, y=12 -> elbows down at x=41..42 -> deck y=43)
    cv.hline(35, 41, 12, st[5])
    cv.hline(35, 41, 13, st[1])
    cv.vline(41, 12, 43, st[5])
    cv.vline(42, 13, 43, st[1])

    # Lower blue-insulated water intake/supply riser pipe (exits x=35, y=24 -> x=38..39 -> deck y=44)
    cv.hline(35, 38, 24, bl[4])
    cv.hline(35, 38, 25, bl[2])
    cv.hline(35, 38, 26, nv[0])
    cv.vline(37, 25, 44, bl[1])
    cv.vline(38, 24, 44, bl[4])
    cv.vline(39, 25, 44, bl[2])
    cv.vline(40, 26, 44, nv[0])

    # Red cast-iron gate valve handwheel at x=36..39, y=31..34
    cv.rect(36, 31, 37, 33, rd[3])
    cv.p(36, 31, rd[4])
    cv.p(37, 33, rd[1])
    cv.p(38, 32, st[5])

    # Pipe deck penetration flange collars at y=43..44
    cv.hline(36, 40, 44, st[3])
    cv.hline(40, 43, 43, st[3])
    cv.hline(36, 43, 45, pv[0])

    return cv


# ==============================================================================
# 6. mc-roof-hvac-unit.png (32x32 = 2x2 tiles)
#    Twin industrial rooftop air-conditioning condenser outdoor units on concrete
#    vibration pads: 3/4 louvered sheet-metal housings, dark circular fan grilles,
#    top vent slats, and bundled copper/insulated conduit pipes!
# ==============================================================================
def build_hvac_unit() -> Canvas:
    cv = Canvas(32, 32, CLEAR)

    cw = R["coolwhite"]
    wh = R["white"]
    c = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    kr = R["kuro"]
    og = R["orange"]
    tl = R["teal"]

    # 1) Ground Cast Shadow (right + bottom, strictly opaque alpha=255)
    cv.rect(26, 13, 30, 29, pv[1])
    cv.rect(26, 15, 28, 29, pv[0])
    cv.hline(2, 30, 29, pv[0])
    cv.hline(3, 30, 30, pv[1])

    # 2) Concrete Vibration Sleeper Pads (x=1..26, y=25..28)
    cv.hline(1, 26, 25, c[5])
    cv.hline(1, 26, 26, c[4])
    cv.hline(1, 26, 27, c[2])
    cv.hline(1, 26, 28, c[0])
    cv.vline(1, 25, 28, c[2])
    cv.vline(26, 25, 28, c[0])
    # Expansion split between left & right pad blocks + dark anti-vibration rubber mounts
    cv.vline(13, 25, 28, pv[1])
    for rx in (3, 11, 15, 23):
        cv.rect(rx, 25, rx + 1, 26, kr[1])

    # 3) Twin 3/4 Louvered Sheet-Metal Condenser Housings:
    #    Unit A: x=2..13, y=5..25 (12px wide)
    #    Unit B: x=14..25, y=5..25 (12px wide)
    for idx, x0 in enumerate((2, 14)):
        x1 = x0 + 11

        # 3/4 Top Plane (y=5..10 — 6px deep top lid = ~30% of cabinet height!)
        cv.hline(x0 + 1, x1 - 1, 5, cw[0])
        cv.rect(x0 + 1, 6, x1 - 1, 9, cw[4])
        cv.hline(x0 + 1, x1 - 2, 6, wh[5])
        cv.vline(x0, 6, 10, cw[1])
        cv.vline(x1, 6, 10, st[1])
        # Stamped top service vent slats on lid (y=7, 9)
        cv.hline(x0 + 2, x0 + 8, 7, cw[1])
        cv.hline(x0 + 2, x0 + 8, 8, wh[5])
        cv.hline(x0 + 2, x0 + 8, 9, cw[2])
        # Top-right electrical service cover lid
        cv.rect(x0 + 9, 7, x0 + 10, 9, cw[3])
        # Crisp sunlit front top bezel edge (y=10)
        cv.hline(x0, x1, 10, wh[6])
        cv.p(x0, 10, cw[3])
        cv.p(x1, 10, cw[2])

        # Front Vertical Sheet-Metal Face (y=11..24)
        cv.rect(x0, 11, x1, 24, cw[3])
        cv.vline(x0, 11, 24, cw[1] if idx == 0 else st[1])  # crisp seam between twin units
        cv.vline(x0 + 1, 11, 24, cw[4])                     # sunlit left bevel of cabinet
        cv.vline(x1 - 1, 11, 24, cw[2])                     # right shaded service column
        cv.vline(x1, 11, 24, st[1] if idx == 1 else cw[0])
        cv.hline(x0 + 1, x1 - 1, 24, cw[1])                 # bottom cabinet lip

        # Right-column side service panel louver intake slots (x = x0+9 .. x0+10)
        for ly in range(13, 23, 2):
            cv.hline(x0 + 9, x0 + 10, ly, cw[0])
        # Tiny LED power/run status dot (zero text!)
        cv.p(x0 + 9, 12, tl[3])

        # Dark Circular Condenser Fan Shroud & Wire Guard Grille (center cx=x0+5, cy=17.5, r=4.0)
        fcx = x0 + 5.0
        fcy = 17.5
        for fy in range(13, 23):
            for fx in range(x0 + 1, x0 + 10):
                dist = math.hypot(fx - fcx, fy - fcy)
                if dist <= 3.9:
                    # Deep dark fan cavity (kuro[1] / steel[0] — ZERO #000000!)
                    ang = math.atan2(fy - fcy, fx - fcx)
                    # 3-blade impeller silhouette inside cavity
                    blade = math.sin(3.0 * ang + dist * 0.6) > 0.35
                    if dist <= 1.1:
                        c_fan = st[4]  # central steel spinner hub
                    elif blade and dist <= 3.2:
                        c_fan = st[2]
                    else:
                        c_fan = kr[1] if (fx + fy) % 2 == 0 else st[0]

                    # Crisp protective horizontal wire guard mesh bars every 2px
                    if fy in (15, 17, 19, 21) and (fx - x0) % 2 == 1:
                        c_fan = st[4] if dist < 3.2 else cw[2]
                    cv.p(fx, fy, c_fan)
                elif dist <= 4.5:
                    # Molded circular fan bezel ring (top-left shaded recess, bottom-right lit rim)
                    if (fx - fcx) + (fy - fcy) < 0:
                        cv.p(fx, fy, cw[1])
                    else:
                        cv.p(fx, fy, wh[5])

    # 4) Bundled Copper Refrigerant & White Foam-Insulated Conduit Pipes on Right (x=25..29, y=14..28)
    # Manifold service valves exiting right side of Unit B (x=25..26, y=15, 19)
    cv.p(26, 15, st[4])
    cv.p(26, 18, st[4])

    # Copper liquid line (orange[3..4]) + white insulated suction pipe (white[4]/white[2]) + dark electrical conduit
    cv.hline(26, 27, 15, og[4])
    cv.vline(27, 15, 26, og[3])   # gleaming copper refrigerant pipe
    cv.p(27, 16, og[4])
    cv.p(27, 20, og[4])

    cv.hline(26, 28, 18, wh[5])
    cv.vline(28, 18, 26, wh[4])   # white foam-insulated refrigerant line
    cv.vline(29, 19, 26, st[1])   # dark flexible electrical conduit alongside

    # Steel pipe bundle clamps at y=20, 24
    for cy_clamp in (20, 24):
        cv.hline(27, 29, cy_clamp, st[5])

    # Rooftop deck pipe penetration hood box (x=26..29, y=26..28)
    cv.rect(26, 26, 29, 28, st[3])
    cv.hline(26, 29, 26, st[5])
    cv.hline(26, 29, 28, st[0])

    return cv


# ==============================================================================
# 4x Composite Preview Sheet (tiledata/modern-campus/rooftop-ogv2/sheet_b1_4x.png)
# Shows individual framed 1x slots + full tiled school rooftop over stormy slate-blue sky!
# ==============================================================================
def make_stormy_sky_bg(w: int, h: int) -> Image.Image:
    tl = R["tile"]
    kw = R["kawara"]
    st = R["steel"]
    pv = R["pavement"]

    cv = Canvas(w, h, tl[1])
    # Atmospheric stormy slate-blue sky bands & brooding rain-cloud layers
    for y in range(h):
        if y < 32:
            base = tl[0] if y < 14 else tl[1]
        elif y < 86:
            base = kw[2] if y < 58 else tl[2]
        elif y < 138:
            base = tl[3] if y < 114 else kw[3]
        else:
            base = kw[2]
        cv.hline(0, w - 1, y, base)

    # Soft horizontal stormy cloud streaks (4~14px wide clusters, zero text)
    clouds = [
        (14, 18, 38, 5, kw[2]), (20, 17, 22, 3, tl[2]),
        (96, 24, 48, 6, kw[2]), (106, 22, 26, 3, kw[3]),
        (168, 16, 44, 5, kw[2]),
        (26, 76, 52, 6, kw[3]), (36, 74, 28, 3, tl[4]),
        (118, 82, 64, 7, kw[3]), (132, 80, 32, 3, kw[4]),
        (184, 72, 36, 5, tl[3]),
    ]
    for cx, cy, cw_len, ch_len, cc in clouds:
        cv.rect(cx, cy, cx + cw_len - 1, cy + ch_len - 1, cc)

    # Distant muted city skyline silhouette behind the north chain-link fence (y=108..164)
    skyline = [
        (8, 122, 18, pv[1]), (28, 114, 14, kw[1]), (45, 126, 22, pv[1]),
        (72, 112, 16, kw[1]), (92, 119, 24, pv[1]), (122, 110, 18, kw[1]),
        (144, 123, 20, pv[1]), (168, 115, 16, kw[1]), (188, 120, 24, pv[1]),
    ]
    for bx, by, bw, bc in skyline:
        cv.rect(bx, by, bx + bw - 1, 164, bc)
        # Tiny distant lit apartment window glints showing faintly through chain-link mesh
        for wy in range(by + 4, 158, 6):
            for wx in range(bx + 3, bx + bw - 3, 5):
                if (wx + wy) % 3 == 0:
                    cv.p(wx, wy, st[4])

    return cv.to_image()


def build_preview_sheet(pieces: dict[str, Image.Image]) -> None:
    def paste_alpha(dst: Image.Image, src: Image.Image, x: int, y: int) -> None:
        dst.alpha_composite(src, (x, y))

    frame_c = R["tile"][4]
    w1, h1 = 240, 312
    canvas_1x = make_stormy_sky_bg(w1, h1)
    cpx = canvas_1x.load()

    showcase_slots = [
        ("mc-roof-floor-terrain.png", 8, 8),           # 64x64 -> x=8..71, y=8..71
        ("mc-roof-stairwell-penthouse.png", 78, 8),    # 80x64 -> x=78..157, y=8..71
        ("mc-roof-water-tank.png", 164, 8),            # 48x48 -> x=164..211, y=8..55
        ("mc-roof-fence-n.png", 8, 78),                # 32x48 -> x=8..39, y=78..125
        ("mc-roof-fence-s.png", 48, 78),               # 32x32 -> x=48..79, y=78..109
        ("mc-roof-hvac-unit.png", 88, 78),             # 32x32 -> x=88..119, y=78..109
    ]
    for name, sx, sy in showcase_slots:
        im = pieces[name]
        sw, sh = im.size
        for bx in range(sx - 1, sx + sw + 1):
            if 0 <= bx < w1:
                cpx[bx, sy - 1] = frame_c
                cpx[bx, sy + sh] = frame_c
        for by in range(sy - 1, sy + sh + 1):
            if 0 <= by < h1:
                cpx[sx - 1, by] = frame_c
                cpx[sx + sw, by] = frame_c
        paste_alpha(canvas_1x, im, sx, sy)

    # Full Composite School Rooftop Scene (x=24..215 -> 192px wide = 12 tiles, y=120..304)
    rx0 = 24
    ry_floor = 160  # Rooftop floor spans y=160..287 (192x128 = 3x2 tiled 64x64 masters)

    # 1) Tile mc-roof-floor-terrain.png 3x2 (tests all 4-edge 64x64 wrap seams!)
    floor_im = pieces["mc-roof-floor-terrain.png"]
    for ty in range(2):
        for tx in range(3):
            paste_alpha(canvas_1x, floor_im, rx0 + tx * 64, ry_floor + ty * 64)

    # 2) Tile mc-roof-fence-n.png 6x horizontally along north roof edge (x=24..215, y=128..175)
    #    y=128..159 rises above roof deck into stormy sky/cityline (chain-link diamond holes show sky!),
    #    and y=160..175 sits its concrete parapet curb + y=46..47 AO shadow directly on the roof floor!
    fence_n_im = pieces["mc-roof-fence-n.png"]
    for tx in range(6):
        paste_alpha(canvas_1x, fence_n_im, rx0 + tx * 32, ry_floor - 32)

    # 3) Seat Stairwell Penthouse, Elevated Water Tank, and Twin HVAC Units on the tiled rooftop!
    # Stairwell penthouse (80x64) anchored on left-center roof slab
    paste_alpha(canvas_1x, pieces["mc-roof-stairwell-penthouse.png"], rx0 + 16, ry_floor + 16)
    # Twin HVAC units (32x32) seated beside the stairwell penthouse + second unit cluster
    paste_alpha(canvas_1x, pieces["mc-roof-hvac-unit.png"], rx0 + 100, ry_floor + 46)
    # Elevated FRP Water Tank (48x48) on upper-right roof deck
    paste_alpha(canvas_1x, pieces["mc-roof-water-tank.png"], rx0 + 136, ry_floor + 20)

    # 4) Tile mc-roof-fence-s.png 6x horizontally along south foreground edge (y=272..303)
    #    Row 0 (y=272..287) places the steel handrail & sunlit parapet coping at the south roof edge,
    #    Row 1 (y=288..303) drops the exterior concrete roof cornice & rain-drip shadow down the facade!
    fence_s_im = pieces["mc-roof-fence-s.png"]
    for tx in range(6):
        paste_alpha(canvas_1x, fence_s_im, rx0 + tx * 32, ry_floor + 128 - 16)

    sheet_4x = canvas_1x.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet_4x.save(SHEET_PATH)


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    floor_cv = build_roof_floor_terrain()
    penthouse_cv = build_stairwell_penthouse()
    fence_n_cv = build_roof_fence_n()
    fence_s_cv = build_roof_fence_s()
    water_tank_cv = build_water_tank()
    hvac_cv = build_hvac_unit()

    outputs = [
        ("mc-roof-floor-terrain.png", floor_cv, (64, 64), True),
        ("mc-roof-stairwell-penthouse.png", penthouse_cv, (80, 64), False),
        ("mc-roof-fence-n.png", fence_n_cv, (32, 48), False),
        ("mc-roof-fence-s.png", fence_s_cv, (32, 32), False),
        ("mc-roof-water-tank.png", water_tank_cv, (48, 48), False),
        ("mc-roof-hvac-unit.png", hvac_cv, (32, 32), False),
    ]

    rendered_imgs: dict[str, Image.Image] = {}
    for filename, cv, expected_size, is_terrain in outputs:
        out_path = OUT_DIR / filename
        cv.save(out_path)
        assert (cv.w, cv.h) == expected_size, (
            f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        )
        res = verify_sprite(
            out_path,
            pal,
            forbid_pure_black=True,
            max_oklab_dl=18.0 if is_terrain else None,
            max_adj_dl=2.8 if is_terrain else None,
        )
        print(
            f"[OK] {filename:34s} size={cv.w:2d}x{cv.h:2d} "
            f"opaque={res.opaque_pixels:4d} colors={res.unique_colors:2d} "
            f"pv={res.palette_violations} av={res.alpha_violations} black={res.pure_black_pixels} "
            f"dL={res.oklab_dl_span:.2f} adj={res.adj_oklab_dl:.2f}"
        )
        assert res.ok, f"Verification failed for {filename}: {res.errors}"
        if is_terrain:
            assert res.opaque_pixels == 64 * 64, "Terrain must be 100% opaque!"
        rendered_imgs[filename] = cv.to_image()

    build_preview_sheet(rendered_imgs)
    print(f"[SHEET] {SHEET_PATH}")


if __name__ == "__main__":
    main()
