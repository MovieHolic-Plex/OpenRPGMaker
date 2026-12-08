#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 - c13_b02.

Batch c13_b02: 볼라드·가드레일·펜스·도로표지판 10종
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
Perspective: Form-Class A/B/C physical-depth 3/4 top-down orthographic projection.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hv = h.lstrip("#")
            r, g, b = int(hv[0:2], 16), int(hv[2:4], 16), int(hv[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def put(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def put_bg(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.put(x, y, c)

    def ellipse_fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], bg_only: bool = False) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0 + 1) / 2.0)
        ry = max(0.5, (y1 - y0 + 1) / 2.0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.02:
                    if bg_only:
                        self.put_bg(x, y, c)
                    else:
                        self.put(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c13-bollard-steel-3 (48x32, Class C)
# Row of 3 brushed-stainless cylindrical sidewalk bollards banded with bright
# yellow-and-white reflective stripes
# ---------------------------------------------------------------------------
def gen_bollard_steel_3() -> Path:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    orng = R["orange"]
    pv = R["pavement"]
    asph = R["asphalt"]

    centers = [9, 24, 39]
    for cx in centers:
        # Ground cast shadow (down-right from circular base flange)
        c.ellipse_fill(cx - 3, 25, cx + 7, 30, pv[0], bg_only=True)
        c.ellipse_fill(cx - 2, 26, cx + 6, 29, asph[0], bg_only=True)

        # Bolted circular stainless flange plate (11px wide x 5px tall ellipse at y=24..28)
        c.ellipse_fill(cx - 5, 24, cx + 5, 28, st[0])
        c.ellipse_fill(cx - 4, 24, cx + 4, 27, st[3])
        c.hline(cx - 3, cx + 2, 25, st[5])
        c.put(cx - 4, 26, cw[5])
        c.put(cx + 4, 26, st[4])
        c.put(cx, 27, cw[4])

        # Sleek brushed-stainless cylinder shaft: cx-4 .. cx+4 (9px wide, razor-clean vertical walls)
        x0, x1 = cx - 4, cx + 4
        col_steel = [st[0], st[5], wh[6], cw[4], st[4], st[3], st[1], st[2], st[0]]
        col_yellow = [yl[0], yl[4], yl[5], yl[5], yl[4], yl[3], yl[1], yl[2], yl[0]]
        col_white = [cw[0], cw[4], wh[6], wh[6], cw[5], cw[3], cw[1], cw[2], st[0]]
        col_groove = [st[0], st[3], st[5], st[4], st[2], st[1], asph[1], st[1], st[0]]

        for y in range(6, 26):
            for i, x in enumerate(range(x0, x1 + 1)):
                dip = 1 if -2 <= (x - cx) <= 2 else 0
                yb = y - dip
                if yb in (10, 14, 18):
                    col = col_groove[i]
                elif 11 <= yb <= 13:
                    col = col_yellow[i]
                    # Subtle amber-orange micro-reflector accent inside middle row of yellow tape
                    if yb == 12 and (x - cx) in (-1, 1):
                        col = orng[4] if (x - cx) == -1 else orng[3]
                elif 15 <= yb <= 17:
                    col = col_white[i]
                else:
                    col = col_steel[i]
                c.put(x, y, col)

        # Smooth base collar transition onto flange (y=25..26)
        c.hline(cx - 2, cx + 2, 26, st[1])
        c.hline(cx - 3, cx + 3, 25, st[2])
        c.put(cx - 2, 25, st[5])
        c.put(cx - 1, 25, st[4])

        # 3/4 Sleek Brushed-Stainless Oval Top Cap (5px tall: y=4..8, seamless into cylinder!)
        c.hline(cx - 2, cx + 2, 3, st[0])
        c.hline(cx - 3, cx + 3, 4, st[0])
        c.hline(cx - 2, cx + 2, 4, cw[5])
        c.put(cx - 2, 4, wh[6])
        c.put(cx - 1, 4, wh[6])

        c.hline(cx - 4, cx + 4, 5, st[0])
        c.hline(cx - 3, cx + 3, 5, st[5])
        c.put(cx - 2, 5, wh[6])
        c.put(cx - 1, 5, cw[5])
        c.put(cx + 3, 5, st[3])

        # Oval cap lower/front rim (y=6..7) + soft machined bevel (y=8)
        c.hline(cx - 3, cx + 3, 6, cw[4])
        c.put(cx - 2, 6, wh[6])
        c.put(cx + 3, 6, st[3])
        c.hline(cx - 2, cx + 2, 7, cw[5])
        c.put(cx - 1, 7, wh[6])
        c.hline(cx - 2, cx + 2, 8, st[3])
        c.put(cx - 2, 8, st[5])

    return c.save("mo2k-c13-bollard-steel-3")


# ---------------------------------------------------------------------------
# 2. mo2k-c13-bollard-stone-ch (48x32, Class C)
# Pair of carved grey granite plaza bollards linked by a heavy black
# wrought-iron draped security chain
# ---------------------------------------------------------------------------
def gen_bollard_stone_ch() -> Path:
    c = Canvas(48, 32)
    sn = R["stone"]
    cn = R["concrete"]
    ib = R["ibushi"]
    kr = R["kuro"]
    st = R["steel"]
    pv = R["pavement"]
    wh = R["white"]

    # Ground shadow beneath draped chain (3/4 vertical offset on plaza floor y=28..29)
    for x in range(13, 35):
        t = (x - 23.5) / 10.5
        sy = int(round(29 - 1.5 * (t * t)))
        c.put_bg(x, sy, pv[0])

    for cx in (9, 38):
        # Ground contact shadow for granite plinth
        c.rect(cx - 5, 26, cx + 8, 29, pv[0])
        c.put(cx - 5, 29, TRANSPARENT)
        c.put(cx + 8, 26, TRANSPARENT)

        # Stepped carved granite plinth base (y=23..28, cx-6..cx+6 = 13px wide)
        c.hline(cx - 5, cx + 5, 22, sn[0])
        c.hline(cx - 6, cx + 6, 23, sn[0])
        c.hline(cx - 5, cx + 5, 23, cn[5])
        c.hline(cx - 5, cx + 5, 24, cn[6])
        c.put(cx + 4, 24, cn[4])
        c.put(cx + 5, 24, sn[3])
        c.put(cx - 6, 24, sn[0])
        c.put(cx + 6, 24, sn[0])
        for y in range(25, 28):
            c.put(cx - 6, y, sn[0])
            c.put(cx + 6, y, sn[0])
            for dx in range(-5, 6):
                col = cn[4] if dx < -1 else (cn[3] if dx <= 2 else sn[2])
                if (dx + y) % 4 == 0 and dx <= 1:
                    col = ib[5]
                c.put(cx + dx, y, col)
        c.hline(cx - 5, cx + 5, 28, sn[0])

        # Carved granite pillar shaft (y=8..23, cx-5..cx+5 = 11px wide)
        for y in range(8, 23):
            c.put(cx - 5, y, sn[0])
            c.put(cx + 5, y, sn[0])
            for dx in range(-4, 5):
                if dx <= -2:
                    col = cn[5] if (dx + y) % 3 != 0 else sn[5]
                elif dx <= 1:
                    col = cn[4] if (dx * 3 + y) % 4 != 0 else ib[4]
                else:
                    col = sn[2] if (dx + y) % 3 != 0 else cn[1]
                c.put(cx + dx, y, col)
        c.hline(cx - 4, cx + 4, 23, sn[2])
        c.hline(cx - 3, cx + 1, 23, cn[4])

        # Clean 3/4 Sculpted Octagonal/Oval Granite Top Cap (5px top face y=3..7 + lip y=7 + eave y=8)
        c.hline(cx - 3, cx + 3, 3, sn[0])
        c.hline(cx - 4, cx + 4, 4, sn[0])
        c.hline(cx - 3, cx + 3, 4, cn[5])
        c.put(cx - 2, 4, cn[6])
        c.put(cx - 1, 4, cn[6])

        c.hline(cx - 5, cx + 5, 5, sn[0])
        c.hline(cx - 4, cx + 4, 5, cn[5])
        c.hline(cx - 3, cx + 1, 5, cn[6])
        c.put(cx - 2, 5, wh[5])

        c.hline(cx - 4, cx + 4, 6, cn[5])
        c.hline(cx - 3, cx + 2, 6, cn[6])
        c.put(cx + 4, 6, sn[3])

        # Front chamfer lip (y=7) + crisp under-cap carved groove (y=8)
        c.hline(cx - 3, cx + 3, 7, wh[5])
        c.put(cx - 4, 7, cn[5])
        c.put(cx + 3, 7, cn[4])
        c.put(cx + 4, 7, sn[2])
        c.hline(cx - 4, cx + 4, 8, sn[1])
        c.put(cx - 4, 8, sn[2])

        # Wrought-iron forged collar band at y=13..14
        c.hline(cx - 4, cx + 4, 13, kr[1])
        c.hline(cx - 4, cx + 4, 14, kr[2])
        c.put(cx - 3, 13, st[4])
        c.put(cx - 2, 13, kr[5])
        c.put(cx - 2, 14, kr[4])
        outer_dx = -6 if cx < 24 else 6
        c.put(cx + outer_dx, 13, kr[0])
        c.put(cx + outer_dx, 14, kr[3])
        c.put(cx + outer_dx, 15, kr[0])

    # Inner wrought-iron anchor eye-rings facing center (x=14..15 and x=32..33)
    for rx in (14, 32):
        c.rect(rx, 13, rx + 1, 15, kr[0])
        c.put(rx, 14, st[4])

    # Heavy wrought-iron draped catenary security chain from x=15 to x=32, dipping to y=22
    for idx, x in enumerate(range(15, 33)):
        t = (x - 23.5) / 8.5
        y = int(round(22.0 - 7.8 * (t * t)))
        phase = idx % 3
        if phase == 1:
            # Open face-on oval chain link
            c.put(x, y - 1, kr[0])
            c.put(x, y, st[4])
            c.put(x, y + 1, kr[0])  # dark inner link eye contrast
            c.put(x, y + 2, kr[3])
            c.put(x, y + 3, kr[0])
        else:
            # Edge-on connecting chain link
            c.put(x, y - 1, kr[0])
            c.put(x, y, kr[5] if phase == 0 else kr[3])
            c.put(x, y + 1, kr[1])
            c.put(x, y + 2, kr[0])

    return c.save("mo2k-c13-bollard-stone-ch")


# ---------------------------------------------------------------------------
# 3. mo2k-c13-guardrail-ped (48x32, Class C)
# Clean white-and-navy urban sidewalk pedestrian guard fence with geometric
# bar lattice separating road from curb
# ---------------------------------------------------------------------------
def gen_guardrail_ped() -> Path:
    c = Canvas(48, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    st = R["steel"]
    orng = R["orange"]
    yl = R["yellow"]
    pv = R["pavement"]

    post_xs = [3, 22, 41]  # each post 4px wide: px..px+3

    # Ground shadow under posts & subtle broken rail shadow on sidewalk
    for px in post_xs:
        c.rect(px + 1, 28, px + 5, 30, pv[0])
        c.put(px + 5, 28, TRANSPARENT)
    for x in range(8, 41):
        if not (20 <= x <= 26) and x % 2 == 0:
            c.put_bg(x, 29, pv[0])

    # Draw 2 bays of geometric lattice (x=7..21 and x=26..40)
    for bx0, bx1 in ((7, 21), (26, 40)):
        mid = (bx0 + bx1) // 2
        # Top white tubular rail (y=7..10)
        c.hline(bx0, bx1, 7, cw[1])
        c.hline(bx0, bx1, 8, wh[6])
        c.hline(bx0, bx1, 9, cw[4])
        c.hline(bx0, bx1, 10, nv[1])

        # Upper trim bar (y=12..13) & lower tubular rail (y=22..24)
        c.hline(bx0, bx1, 12, wh[5])
        c.hline(bx0, bx1, 13, cw[1])

        c.hline(bx0, bx1, 22, cw[1])
        c.hline(bx0, bx1, 23, wh[6])
        c.hline(bx0, bx1, 24, nv[1])

        # Flanking vertical balusters inside y=14..21
        for vx in (bx0 + 2, bx1 - 2):
            c.vline(vx, 14, 21, wh[5])
            c.vline(vx + 1 if vx < mid else vx - 1, 14, 21, cw[1])
            c.vline(vx, 10, 12, cw[3])

        # Center geometric Navy-and-White diamond emblem lattice
        c.vline(mid, 14, 21, cw[2])
        c.hline(mid - 4, mid + 4, 17, wh[5])
        c.hline(mid - 4, mid + 4, 18, cw[2])
        diamond_pts = [
            (0, -3), (-1, -2), (1, -2), (-2, -1), (2, -1),
            (-3, 0), (3, 0), (-3, 1), (3, 1),
            (-2, 2), (2, 2), (-1, 3), (1, 3), (0, 4),
        ]
        for dx, dy in diamond_pts:
            c.put(mid + dx, 17 + dy, nv[2] if dx <= 0 else nv[1])
        for dy in range(-1, 3):
            w_span = 2 if dy in (0, 1) else 1
            for dx in range(-w_span + 1, w_span):
                c.put(mid + dx, 17 + dy, wh[6] if dx <= 0 else cw[4])
        c.put(mid, 17, nv[3])
        c.put(mid, 18, nv[2])

    # Draw 3 main vertical posts
    for px in post_xs:
        # Bolted 3/4 navy base plate (px-1 .. px+4, y=26..29)
        c.hline(px, px + 3, 26, nv[0])
        c.hline(px - 1, px + 4, 27, nv[4])
        c.put(px - 1, 27, nv[0])
        c.put(px + 4, 27, nv[0])
        c.put(px, 27, st[5])
        c.put(px + 3, 27, st[4])
        c.hline(px - 1, px + 4, 28, nv[2])
        c.put(px - 1, 28, nv[0])
        c.put(px + 4, 28, nv[0])
        c.hline(px, px + 3, 29, nv[0])

        # Lower navy sleeve (y=19..26)
        for y in range(19, 27):
            c.put(px, y, nv[0])
            c.put(px + 1, y, nv[4])
            c.put(px + 2, y, nv[3])
            c.put(px + 3, y, nv[0])
        c.hline(px + 1, px + 2, 19, nv[5])

        # Upper white post body (y=7..18)
        for y in range(7, 19):
            c.put(px, y, cw[0])
            c.put(px + 1, y, wh[6])
            c.put(px + 2, y, cw[3])
            c.put(px + 3, y, nv[1])

        # Navy top-rail collar band (y=8..10) with high-vis amber safety reflector
        for y in range(8, 11):
            c.put(px, y, nv[0])
            c.put(px + 1, y, nv[4])
            c.put(px + 2, y, nv[2])
            c.put(px + 3, y, nv[0])
        c.put(px + 1, 9, yl[5])
        c.put(px + 2, 9, orng[3])

        # 3/4 Domed Navy Top Finial Cap (y=4..6)
        c.hline(px + 1, px + 2, 4, nv[0])
        c.put(px, 5, nv[0])
        c.put(px + 1, 5, nv[5])
        c.put(px + 2, 5, nv[4])
        c.put(px + 3, 5, nv[0])
        c.put(px, 6, nv[0])
        c.put(px + 1, 6, cw[5])
        c.put(px + 2, 6, nv[3])
        c.put(px + 3, 6, nv[0])

    return c.save("mo2k-c13-guardrail-ped")


# ---------------------------------------------------------------------------
# 4. mo2k-c13-schoolzone-fence (48x32, Class C)
# Bright canary-yellow Korean school-zone tubular sidewalk safety railing
# with '30 SCHOOL ZONE' emblem plaque
# ---------------------------------------------------------------------------
def gen_schoolzone_fence() -> Path:
    c = Canvas(48, 32)
    yl = R["yellow"]
    kr = R["kuro"]
    wh = R["white"]
    rd = R["red"]
    nv = R["navy"]
    bl = R["blue"]
    pv = R["pavement"]

    # Ground shadows under outer posts & broken rail shadow
    c.rect(3, 28, 8, 30, pv[0])
    c.rect(43, 28, 47, 30, pv[0])
    for x in range(8, 42):
        if x % 2 == 0:
            c.put_bg(x, 29, pv[0])

    # Top continuous canary-yellow tubular rail (x=5..42, y=6..9)
    c.hline(5, 42, 6, yl[1])
    c.hline(5, 42, 7, yl[5])
    c.hline(5, 42, 8, yl[4])
    c.hline(5, 42, 9, yl[0])
    c.hline(7, 19, 7, wh[6])
    c.hline(28, 39, 7, wh[6])

    # Bottom canary-yellow tubular rail (x=5..42, y=23..25)
    c.hline(5, 42, 23, yl[1])
    c.hline(5, 42, 24, yl[4])
    c.hline(5, 42, 25, yl[0])

    # Left & Right safety bays (x=6..15 and x=32..41)
    for bx0, bx1 in ((6, 15), (32, 41)):
        c.hline(bx0, bx1, 13, yl[4])
        c.hline(bx0, bx1, 14, yl[2])
        for vx in (bx0 + 2, bx0 + 5, bx0 + 8):
            if vx <= bx1 - 1:
                c.vline(vx, 10, 22, yl[4])
                c.vline(vx + 1, 10, 22, yl[1])
                c.put(vx, 10, yl[2])
                c.put(vx, 15, yl[5])

    # Inner vertical frame posts flanking center plaque (x=15..16 and x=31..32)
    for fx in (15, 31):
        c.vline(fx, 9, 23, yl[4])
        c.vline(fx + 1, 9, 23, yl[1])

    # Center '30 SCHOOL ZONE' Korean speed-limit & school-zone emblem plaque (x=17..30, y=9..23)
    c.rect(17, 9, 30, 23, nv[0])
    c.hline(17, 30, 9, yl[5])
    # Blue 'SCHOOL ZONE' top header bar (y=10..11) & yellow bottom label bar (y=22)
    c.rect(18, 10, 29, 11, bl[2])
    for tx in (19, 21, 23, 25, 27, 28):
        c.put(tx, 10, wh[6])
    c.rect(18, 12, 29, 21, wh[6])
    c.hline(18, 29, 22, yl[4])
    for tx in (19, 21, 23, 25, 27, 29):
        c.put(tx, 22, kr[1])

    # Red speed-limit circular ring inside white field (x=18..29, y=12..21)
    c.hline(20, 27, 12, rd[3])
    c.hline(20, 27, 21, rd[2])
    c.vline(18, 14, 19, rd[3])
    c.vline(29, 14, 19, rd[2])
    for px_r, py_r in ((19, 13), (28, 13), (19, 20), (28, 20)):
        c.put(px_r, py_r, rd[3])

    # Razor-sharp '30' digits inside white roundel (y=14..20 -> 7px tall so '3' has wide open counters!):
    # Clear white interior for digits first (x=20..27, y=13..20)
    c.rect(20, 13, 27, 20, wh[6])
    # '3' at x=20..22, y=14..19 (single 1px middle bar at y=16 -> open y=15 and open y=17..18!)
    c.hline(20, 22, 14, kr[0])
    c.put(22, 15, kr[0])
    c.hline(21, 22, 16, kr[0])
    c.put(22, 17, kr[0])
    c.put(22, 18, kr[0])
    c.hline(20, 22, 19, kr[0])
    # '0' at x=25..27, y=14..19
    c.hline(25, 27, 14, kr[0])
    c.vline(25, 14, 19, kr[0])
    c.vline(27, 14, 19, kr[0])
    c.hline(25, 27, 19, kr[0])

    # Outer canary-yellow main posts (x=2..5 and x=42..45)
    for px in (2, 42):
        c.hline(px, px + 3, 26, kr[0])
        c.hline(px - 1, px + 4, 27, yl[4])
        c.put(px - 1, 27, kr[0])
        c.put(px + 4, 27, kr[0])
        c.hline(px - 1, px + 4, 28, kr[2])
        c.put(px - 1, 28, kr[0])
        c.put(px + 4, 28, kr[0])
        c.hline(px, px + 3, 29, kr[0])

        for y in range(6, 26):
            is_hazard_black = (18 <= y <= 24) and ((y // 2) % 2 == 0)
            if is_hazard_black:
                c.put(px, y, kr[0])
                c.put(px + 1, y, kr[2])
                c.put(px + 2, y, kr[1])
                c.put(px + 3, y, kr[0])
            else:
                c.put(px, y, yl[0])
                c.put(px + 1, y, yl[5])
                c.put(px + 2, y, yl[3])
                c.put(px + 3, y, yl[0])

        c.put(px + 1, 8, rd[4])
        c.put(px + 2, 8, rd[3])

        # 3/4 Rounded Yellow Dome Cap (y=3..5)
        c.hline(px + 1, px + 2, 3, yl[0])
        c.put(px, 4, yl[0])
        c.put(px + 1, 4, wh[6])
        c.put(px + 2, 4, yl[4])
        c.put(px + 3, 4, yl[0])
        c.put(px, 5, yl[0])
        c.put(px + 1, 5, yl[5])
        c.put(px + 2, 5, yl[3])
        c.put(px + 3, 5, yl[0])

    return c.save("mo2k-c13-schoolzone-fence")


# ---------------------------------------------------------------------------
# 5. mo2k-c13-convex-road-mir (16x48, Class C)
# Iconic East-Asian street-corner orange-hooded circular convex traffic safety
# mirror mounted on a striped steel pole
# ---------------------------------------------------------------------------
def gen_convex_road_mir() -> Path:
    c = Canvas(16, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    orng = R["orange"]
    yl = R["yellow"]
    kr = R["kuro"]
    gl = R["glass"]
    cn = R["concrete"]
    pv = R["pavement"]

    # Ground contact shadow (down-right)
    c.ellipse_fill(5, 43, 14, 46, pv[0], bg_only=True)

    # 3/4 Concrete Footing Collar (x=4..11, y=41..46)
    c.hline(5, 10, 41, cn[0])
    c.hline(4, 11, 42, cn[5])
    c.put(4, 42, cn[0])
    c.put(11, 42, cn[0])
    c.hline(4, 11, 43, cn[6])
    c.put(4, 43, cn[0])
    c.put(10, 43, cn[4])
    c.put(11, 43, cn[0])
    for y in (44, 45):
        c.put(4, y, cn[0])
        c.put(5, y, cn[4])
        c.put(6, y, cn[4])
        c.put(7, y, cn[3])
        c.put(8, y, cn[3])
        c.put(9, y, cn[2])
        c.put(10, y, cn[1])
        c.put(11, y, cn[0])
    c.hline(5, 10, 46, cn[0])

    # Cylindrical pole (x=6..9, y=16..41) with striped yellow/black sleeve (y=27..40)
    for y in range(16, 42):
        if 27 <= y <= 40:
            band = y // 2
            if band % 2 == 0:
                c.put(6, y, yl[0])
                c.put(7, y, yl[5])
                c.put(8, y, yl[3])
                c.put(9, y, yl[0])
            else:
                c.put(6, y, kr[0])
                c.put(7, y, kr[3])
                c.put(8, y, kr[1])
                c.put(9, y, kr[0])
        else:
            c.put(6, y, st[0])
            c.put(7, y, cw[5])
            c.put(8, y, st[3])
            c.put(9, y, st[0])

    # Auxiliary yellow caution plate on pole (x=5..10, y=19..23)
    c.rect(5, 19, 10, 23, kr[0])
    c.rect(6, 20, 9, 22, yl[4])
    c.hline(7, 8, 21, kr[1])

    # Hand-crafted smooth pixel circle for Orange-Hooded Convex Mirror (x=1..14, y=2..17)
    # 3/4 Top Orange Visor Hood spans y=2..6, overhanging the circular convex glass lens (y=6..15)
    hood_rows = [
        (2, 5, 10),
        (3, 3, 12),
        (4, 2, 13),
        (5, 1, 14),
        (6, 1, 14),
        (7, 1, 14),
        (8, 1, 14),
        (9, 1, 14),
        (10, 1, 14),
        (11, 1, 14),
        (12, 1, 14),
        (13, 2, 13),
        (14, 2, 13),
        (15, 3, 12),
        (16, 5, 10),
    ]
    for y, x0, x1 in hood_rows:
        for x in range(x0, x1 + 1):
            is_edge = (x == x0 or x == x1 or y in (2, 16))
            if is_edge:
                c.put(x, y, orng[0])
            else:
                # 3/4 Top orange hood sunlit surface (y=3..5) & side orange rim
                if y == 3:
                    c.put(x, y, yl[5] if x <= 7 else orng[5])
                elif y == 4:
                    c.put(x, y, orng[5] if x <= 9 else orng[4])
                elif y == 5:
                    c.put(x, y, orng[4] if x <= 8 else orng[3])
                else:
                    c.put(x, y, orng[4] if x <= 7 else orng[2])

    # Dark rubber gasket + circular convex mirror glass (center ~ 7.5, 10.5)
    lens_rows = [
        (5, 5, 10),
        (6, 3, 12),
        (7, 3, 12),
        (8, 2, 13),
        (9, 2, 13),
        (10, 2, 13),
        (11, 2, 13),
        (12, 2, 13),
        (13, 3, 12),
        (14, 3, 12),
        (15, 5, 10),
    ]
    for y, x0, x1 in lens_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (5, 15):
                # Top inner visor shadow (y=5..6) in dark kuro
                c.put(x, y, kr[0])
            else:
                # Convex glass reflection: sky above y=10, horizon at y=10..11, curved dark street below
                if y == 6:
                    c.put(x, y, gl[2])  # orange hood overhang shadow on top of glass!
                elif y <= 9:
                    c.put(x, y, gl[5] if x <= 8 else gl[4])
                elif y == 10:
                    c.put(x, y, gl[3] if 5 <= x <= 10 else gl[2])
                else:
                    c.put(x, y, st[2] if x <= 7 else gl[1])

    # Curved white road center-line + bright convex lens specular arc
    c.put(7, 13, cw[4])
    c.put(8, 12, cw[3])
    c.put(5, 7, wh[6])
    c.put(6, 7, wh[6])
    c.put(4, 8, wh[6])
    c.put(5, 8, gl[6])
    c.put(4, 9, gl[6])
    c.put(10, 13, gl[4])

    return c.save("mo2k-c13-convex-road-mir")


# ---------------------------------------------------------------------------
# 6. mo2k-c13-road-sign-stop (16x48, Class C)
# Galvanized roadside sign pole mounting a bold red octagonal STOP sign above
# a blue one-way directional arrow
# ---------------------------------------------------------------------------
def gen_road_sign_stop() -> Path:
    c = Canvas(16, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]
    bl = R["blue"]
    nv = R["navy"]
    pv = R["pavement"]

    # Ground contact shadow
    c.ellipse_fill(5, 43, 14, 46, pv[0], bg_only=True)

    # Bolted steel base collar (x=4..11, y=42..46)
    c.hline(5, 10, 42, st[0])
    c.hline(4, 11, 43, st[4])
    c.put(4, 43, st[0])
    c.put(11, 43, st[0])
    c.put(5, 43, cw[5])
    c.hline(4, 11, 44, st[2])
    c.put(4, 44, st[0])
    c.put(11, 44, st[0])
    c.hline(5, 10, 45, st[1])
    c.hline(5, 10, 46, st[0])

    # Galvanized steel cylindrical pole (x=6..9, y=1..42)
    for y in range(1, 43):
        c.put(6, y, st[0])
        c.put(7, y, cw[5] if y % 7 != 0 else wh[6])
        c.put(8, y, st[3])
        c.put(9, y, st[0])
    c.hline(7, 8, 0, st[0])
    c.put(7, 1, wh[6])
    c.put(8, 1, st[4])

    # --- Upper Sign: Bold Red Octagonal STOP Sign (x=0..15, y=2..16) ---
    for y in range(2, 17):
        dy = min(y - 2, 16 - y)
        inset = max(0, 4 - dy)
        x0, x1 = inset, 15 - inset
        for x in range(x0, x1 + 1):
            on_outer = (x == x0 or x == x1 or y == 2 or y == 16)
            dy_in = min(y - 3, 15 - y)
            inset_in = max(0, 4 - dy_in) if 3 <= y <= 15 else 99
            in_white_ring = (3 <= y <= 15) and (inset_in <= x <= 15 - inset_in)
            dy_red = min(y - 4, 14 - y)
            inset_red = max(0, 3 - dy_red) if 4 <= y <= 14 else 99
            in_red_core = (4 <= y <= 14) and (inset_red + 1 <= x <= 14 - inset_red)

            if on_outer and not in_white_ring:
                c.put(x, y, st[4] if y == 2 else rd[0])
            elif in_white_ring and not in_red_core:
                c.put(x, y, wh[6] if (x + y) <= 18 else cw[4])
            else:
                c.put(x, y, rd[3] if (x + y) <= 16 else rd[2])

    # Crisp kerned pixel 'STOP' across x=2..13, y=7..11:
    for yy in range(7, 12):
        for xx in range(2, 14):
            c.put(xx, yy, rd[3] if (xx + yy) <= 16 else rd[2])
    # S (x=2..3)
    for px_s, py_s in ((2, 7), (3, 7), (2, 8), (2, 9), (3, 9), (3, 10), (2, 11), (3, 11)):
        c.put(px_s, py_s, wh[6])
    # T (crossbar x=5..7 at y=7, stem x=6 at y=8..11)
    for px_t in (5, 6, 7):
        c.put(px_t, 7, wh[6])
    for py_t in range(8, 12):
        c.put(6, py_t, wh[6])
    # O (3x5 hollow oval at x=8..10, y=7..11)
    for px_o, py_o in ((9, 7), (8, 8), (10, 8), (8, 9), (10, 9), (8, 10), (10, 10), (9, 11)):
        c.put(px_o, py_o, wh[6])
    c.put(8, 7, cw[3])
    c.put(10, 7, cw[3])
    c.put(8, 11, cw[3])
    c.put(10, 11, cw[3])
    # P (x=12..13, y=7..11 — crisp white stem + rounded upper loop)
    for py_p in range(7, 12):
        c.put(12, py_p, wh[6])
    c.put(13, 7, wh[6])
    c.put(13, 8, wh[6])
    c.put(13, 9, cw[4])

    # --- Lower Sign: Blue One-Way Directional Arrow Plaque (x=1..14, y=18..24) ---
    c.rect(1, 18, 14, 24, nv[0])
    c.hline(2, 13, 18, st[5])
    c.rect(2, 19, 13, 23, bl[3])
    for xx in range(8, 14):
        for yy in range(21, 24):
            if 2 <= xx <= 13 and 19 <= yy <= 23:
                c.put(xx, yy, bl[2])
    c.hline(3, 11, 21, wh[6])
    c.hline(9, 10, 20, wh[6])
    c.hline(9, 10, 22, wh[6])
    c.put(9, 19, wh[6])
    c.put(9, 23, wh[6])
    c.put(12, 21, wh[6])

    return c.save("mo2k-c13-road-sign-stop")


# ---------------------------------------------------------------------------
# 7. mo2k-c13-road-sign-blue (48x48, Class C)
# Tall urban intersection highway direction signpost holding crisp
# blue-and-white avenue destination arrow boards
# ---------------------------------------------------------------------------
def gen_road_sign_blue() -> Path:
    c = Canvas(48, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    gr = R["green"]
    yl = R["yellow"]
    cn = R["concrete"]
    pv = R["pavement"]

    # Twin galvanized support posts at x=11..14 and x=33..36 (y=22..45)
    for px in (11, 33):
        c.rect(px, 43, px + 6, 46, pv[0])
        c.put(px + 6, 43, TRANSPARENT)

        # 3/4 Concrete Foundation Plinth (px-1..px+4, y=41..45)
        c.hline(px - 1, px + 4, 41, cn[0])
        c.hline(px - 1, px + 4, 42, cn[6])
        c.put(px - 1, 42, cn[0])
        c.put(px + 4, 42, cn[0])
        c.hline(px - 1, px + 4, 43, cn[4])
        c.put(px, 43, cn[5])
        c.put(px - 1, 43, cn[0])
        c.put(px + 4, 43, cn[0])
        c.hline(px - 1, px + 4, 44, cn[2])
        c.put(px - 1, 44, cn[0])
        c.put(px + 4, 44, cn[0])
        c.hline(px - 1, px + 4, 45, cn[0])

        for y in range(22, 41):
            c.put(px, y, st[0])
            c.put(px + 1, y, cw[5])
            c.put(px + 2, y, st[3])
            c.put(px + 3, y, st[0])
        # Bolted steel flange at y=40..41
        c.hline(px, px + 3, 40, st[5])
        c.hline(px, px + 3, 41, st[1])
        # Under-board shadow on posts
        c.hline(px + 1, px + 2, 32, st[1])
        c.hline(px + 1, px + 2, 33, st[2])

    # Horizontal truss bar between upper and lower boards (y=23..24)
    c.hline(14, 33, 23, st[3])
    c.hline(14, 33, 24, st[0])

    # --- Main Upper Blue Avenue Direction Board (x=3..44, y=2..23 -> 42x22) ---
    c.rect(3, 2, 44, 23, nv[0])
    # 2px 3/4 aluminum top housing rim (y=2..3)
    c.hline(4, 43, 2, st[5])
    c.hline(4, 26, 2, wh[5])
    c.hline(4, 43, 3, st[3])
    c.rect(4, 4, 43, 22, bl[2])
    for yy in range(4, 15):
        for xx in range(4, 31 - (yy - 4)):
            c.put(xx, yy, bl[3])

    # Crisp 1px white inner border
    c.hline(6, 41, 5, wh[6])
    c.hline(6, 41, 21, cw[5])
    c.vline(5, 6, 20, wh[6])
    c.vline(42, 6, 20, cw[5])

    # Left side: Bold White 3-Way Intersection Arrow Diagram (x=8..21, y=7..19)
    c.rect(14, 9, 15, 19, wh[6])
    c.hline(14, 15, 7, wh[6])
    c.hline(13, 16, 8, wh[6])
    c.hline(12, 17, 9, wh[6])
    # Left-turn branch
    c.rect(9, 14, 13, 15, wh[6])
    c.vline(9, 13, 16, wh[6])
    c.put(8, 14, wh[6])
    c.put(8, 15, wh[6])
    # Right-turn branch
    c.rect(16, 12, 20, 13, wh[6])
    c.vline(20, 11, 14, wh[6])
    c.put(21, 12, wh[6])
    c.put(21, 13, wh[6])

    # Green National Route Shield at top-right (x=24..29, y=7..10) with white route tick
    c.rect(24, 7, 29, 10, wh[6])
    c.rect(25, 8, 28, 9, gr[3])
    c.put(26, 8, wh[6])
    c.put(27, 9, wh[6])

    # Varied Hangul-like pixel character glyphs for 3 destinations:
    # 1) Top Straight: '시청 / CITY HALL' (x=31..40, y=7..10)
    for px_g, py_g in ((31, 8), (32, 7), (31, 9), (32, 9), (33, 7), (33, 8), (33, 9),
                       (35, 7), (36, 7), (35, 8), (37, 7), (37, 8), (36, 9), (37, 9)):
        c.put(px_g, py_g, wh[6])
    c.hline(31, 39, 10, bl[5])

    # 2) Middle Right: '강남역 [2]' (x=24..40, y=12..15)
    for px_g, py_g in ((24, 12), (25, 12), (25, 13), (26, 12), (26, 13), (25, 14),
                       (28, 12), (28, 13), (29, 13), (30, 12), (30, 13), (29, 14),
                       (32, 12), (33, 12), (32, 13), (34, 12), (34, 13), (33, 14)):
        c.put(px_g, py_g, wh[6])
    c.rect(36, 12, 40, 14, yl[4])
    c.rect(37, 13, 39, 13, nv[1])
    c.put(38, 13, yl[5])

    # 3) Lower Left-turn dest: '터미널 2km' (x=24..40, y=17..19)
    for px_g, py_g in ((24, 17), (25, 17), (24, 18), (24, 19), (25, 19), (26, 18),
                       (28, 17), (29, 17), (28, 18), (29, 18), (30, 17), (30, 19),
                       (32, 17), (32, 18), (33, 18), (34, 17), (34, 19)):
        c.put(px_g, py_g, wh[6])
    c.put(37, 17, cw[5])
    c.put(38, 18, cw[5])
    c.put(37, 19, cw[5])
    c.put(40, 18, bl[5])
    c.put(40, 19, bl[5])

    # --- Lower Auxiliary Korean Road-Name Blade (x=6..41, y=25..31) ---
    c.rect(6, 25, 41, 31, nv[0])
    c.hline(7, 40, 25, st[5])
    c.rect(7, 26, 40, 30, nv[2])
    c.rect(8, 27, 39, 29, nv[3])
    # Left arrow '<'
    c.put(10, 27, wh[6])
    c.hline(9, 10, 28, wh[6])
    c.put(10, 29, wh[6])
    # Road name Hangul strokes ('중앙대로')
    for gx, gy in ((13, 27), (14, 27), (13, 28), (14, 29),
                   (16, 27), (17, 28), (16, 29), (17, 29),
                   (19, 27), (19, 28), (20, 28), (21, 27), (21, 29),
                   (23, 27), (24, 27), (23, 29), (24, 29)):
        c.put(gx, gy, wh[6])
    c.vline(26, 27, 29, bl[5])
    for gx in (28, 29, 31, 32, 34, 35):
        c.put(gx, 28, yl[5])
    # Right arrow '>'
    c.put(37, 27, wh[6])
    c.hline(37, 38, 28, wh[6])
    c.put(37, 29, wh[6])

    return c.save("mo2k-c13-road-sign-blue")


# ---------------------------------------------------------------------------
# 8. mo2k-c13-highway-median-b (48x32, Class A)
# Interlocking concrete Jersey traffic barrier wall topped with amber
# reflective delineator blades
# STRICT CLASS A: vertical outer ends (x=2, x=45), 5px parallel rectangular
# top ridge (y=7..11) + 2px sunlit lower Jersey flared ledge (y=20..21),
# zero protruding side walls, zero trapezoid!
# ---------------------------------------------------------------------------
def gen_highway_median_b() -> Path:
    c = Canvas(48, 32)
    cn = R["concrete"]
    sn = R["stone"]
    ib = R["ibushi"]
    wh = R["white"]
    orng = R["orange"]
    yl = R["yellow"]
    kr = R["kuro"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground contact shadow (y=29..30)
    c.rect(3, 29, 46, 30, pv[0])
    c.put(3, 30, TRANSPARENT)

    x0, x1 = 2, 45
    c.rect(x0, 7, x1, 28, cn[0])

    # 1) 5px Parallel Rectangular 3/4 Top Ridge Slab (y=7..11, x=3..44)
    c.hline(x0 + 1, x1 - 1, 7, cn[2])
    for y in range(8, 11):
        for x in range(x0 + 1, x1):
            col = cn[5] if x < 33 else cn[4]
            if (x * 5 + y * 3) % 11 == 0:
                col = cn[6]
            elif (x * 7 + y) % 13 == 0:
                col = ib[5]
            c.put(x, y, col)
    # Crisp 1px bright front ridge lip (y=11) + 1px under-ridge shadow (y=12)
    c.hline(x0 + 1, x1 - 1, 11, cn[6])
    c.hline(x0 + 2, 22, 11, wh[5])
    c.hline(25, 37, 11, wh[5])
    c.hline(x0 + 1, x1 - 1, 12, cn[1])

    # 2) Upper Concrete Wall Face (y=13..19)
    for y in range(13, 20):
        for x in range(x0 + 1, x1):
            base = cn[4] if x < 31 else cn[3]
            if (x * 3 + y * 5) % 17 == 0:
                base = sn[3]
            elif (x + y * 2) % 19 == 0:
                base = cn[5]
            c.put(x, y, base)

    # 3) 2px Upward-Facing Sunlit Jersey Crash-Flare Ledge (y=20..21) + Vertical Toe (y=22..27)
    c.hline(x0 + 1, x1 - 1, 20, cn[5])
    c.hline(x0 + 1, x1 - 1, 21, cn[6])
    c.hline(x0 + 2, 22, 21, wh[5])
    c.hline(x0 + 1, x1 - 1, 22, cn[2])
    for y in range(23, 28):
        for x in range(x0 + 1, x1):
            col = cn[3] if y < 26 else cn[2]
            if x >= 34 and y >= 25:
                col = cn[1]
            elif (x * 5 + y) % 14 == 0:
                col = sn[2]
            c.put(x, y, col)

    # Center Precast Interlocking Joint Seam at x=23..24 (across top & front)
    c.vline(23, 8, 27, cn[1])
    c.vline(24, 8, 27, cn[5])
    c.put(23, 11, cn[2])
    c.put(23, 21, cn[2])
    c.rect(23, 15, 24, 17, st[1])
    c.put(24, 16, st[4])

    # Forklift / Drainage Scupper Slots at bottom of each block (y=25..27)
    for sx0, sx1 in ((8, 13), (34, 39)):
        c.rect(sx0, 25, sx1, 27, cn[0])
        c.hline(sx0, sx1, 24, cn[1])
        c.hline(sx0 + 1, sx1 - 1, 26, pv[0])
        c.hline(sx0 + 1, sx1 - 1, 27, pv[0])

    # Yellow-and-black hazard reflective tabs on upper wall face (y=15..16)
    for hx in (6, 28):
        c.rect(hx, 15, hx + 4, 16, kr[1])
        c.put(hx + 1, 15, yl[5])
        c.put(hx, 16, yl[4])
        c.put(hx + 3, 15, yl[5])
        c.put(hx + 2, 16, yl[4])

    # Twin Amber Reflective Delineator Blades bolted onto top ridge (x=11..15 and x=33..37, y=2..9)
    for dx0 in (11, 33):
        c.rect(dx0, 8, dx0 + 4, 9, kr[1])
        c.hline(dx0 + 1, dx0 + 3, 8, kr[3])
        c.put(dx0 + 5, 9, cn[2])
        c.put(dx0 + 5, 10, cn[3])
        c.rect(dx0, 2, dx0 + 4, 7, orng[0])
        c.hline(dx0 + 1, dx0 + 3, 2, yl[5])
        c.rect(dx0 + 1, 3, dx0 + 3, 6, orng[4])
        c.put(dx0 + 1, 3, yl[5])
        c.put(dx0 + 2, 3, yl[5])
        c.put(dx0 + 1, 4, orng[5])
        c.put(dx0 + 3, 5, orng[3])
        c.put(dx0 + 3, 6, orng[2])

    return c.save("mo2k-c13-highway-median-b")


# ---------------------------------------------------------------------------
# 9. mo2k-c13-water-barrier-o (48x32, Class A)
# Linked bright-orange and white plastic water-filled road-diversion barriers
# with reflective chevron bands
# STRICT CLASS A: vertical outer ends (x=2, x=45), 6px parallel rectangular
# top surface (y=7..12), 1px front lip (y=12), zero protruding side walls!
# ---------------------------------------------------------------------------
def gen_water_barrier_o() -> Path:
    c = Canvas(48, 32)
    orng = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    kr = R["kuro"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground contact shadow (y=29..30)
    c.rect(3, 29, 46, 30, pv[0])
    c.put(3, 30, TRANSPARENT)

    # --- Left Module: Safety Orange PE Barrier (x=2..23, y=7..28) ---
    c.rect(2, 7, 23, 28, orng[0])
    c.hline(3, 22, 7, orng[2])
    c.rect(3, 8, 22, 11, orng[4])
    c.hline(3, 18, 8, orng[5])
    c.rect(5, 9, 8, 10, orng[3])
    c.rect(17, 9, 20, 10, orng[3])
    # Black screw-on water fill cap (x=11..14, y=8..10)
    c.rect(11, 8, 14, 10, kr[0])
    c.hline(12, 13, 8, kr[4])
    c.hline(12, 13, 9, kr[2])
    c.hline(3, 22, 12, yl[5])
    c.hline(3, 22, 13, orng[1])

    c.rect(3, 14, 22, 22, orng[3])
    for fx in (6, 12, 18):
        c.vline(fx, 14, 22, orng[2])
        c.vline(fx + 1, 14, 22, orng[4])
    c.hline(3, 22, 23, orng[5])
    c.rect(3, 24, 22, 27, orng[3])
    c.hline(3, 22, 27, orng[2])
    c.rect(6, 26, 9, 27, orng[1])
    c.rect(16, 26, 19, 27, orng[1])
    c.put(20, 25, kr[1])

    # --- Right Module: White PE Barrier (x=24..45, y=7..28) ---
    c.rect(24, 7, 45, 28, cw[0])
    c.hline(25, 44, 7, cw[2])
    c.rect(25, 8, 44, 11, wh[5])
    c.hline(25, 40, 8, wh[6])
    c.rect(27, 9, 30, 10, cw[3])
    c.rect(39, 9, 42, 10, cw[3])
    # Orange screw-on water fill cap
    c.rect(33, 8, 36, 10, orng[1])
    c.hline(34, 35, 8, orng[5])
    c.hline(34, 35, 9, orng[3])
    c.hline(25, 44, 12, wh[6])
    c.hline(25, 44, 13, cw[1])

    c.rect(25, 14, 44, 22, cw[4])
    for fx in (28, 34, 40):
        c.vline(fx, 14, 22, cw[2])
        c.vline(fx + 1, 14, 22, wh[6])
    c.hline(25, 44, 23, wh[6])
    c.rect(25, 24, 44, 27, cw[3])
    c.hline(25, 44, 27, cw[2])
    c.rect(28, 26, 31, 27, cw[1])
    c.rect(38, 26, 41, 27, cw[1])
    c.put(42, 25, orng[2])

    # --- Razor-Sharp 5px Reflective Chevron Band (y=15..19, single-pixel center apex at y=17!) ---
    c.rect(4, 15, 21, 19, wh[6])
    for x in range(4, 22):
        for y in range(15, 20):
            shift = 2 - abs(y - 17)  # 0, 1, 2, 1, 0 -> crisp 45-degree '>' chevron!
            if ((x - shift) // 3) % 2 == 0:
                c.put(x, y, rd[3])
    c.hline(4, 21, 14, orng[1])
    c.hline(4, 21, 20, orng[2])

    c.rect(26, 15, 43, 19, wh[6])
    for x in range(26, 44):
        for y in range(15, 20):
            shift = 2 - abs(y - 17)
            if ((x - shift) // 3) % 2 == 0:
                c.put(x, y, orng[3])
    c.hline(26, 43, 14, cw[2])
    c.hline(26, 43, 20, cw[2])

    # --- Center Interlocking Hinge Lugs & Vertical Steel Locking Pin (x=22..25) ---
    c.rect(22, 8, 25, 10, kr[1])
    c.hline(23, 24, 8, st[5])
    for hy, is_or in ((14, True), (15, True), (17, False), (18, False), (20, True), (21, True), (24, False), (25, False)):
        c.put(23, hy, orng[4] if is_or else wh[5])
        c.put(24, hy, orng[3] if is_or else cw[3])

    return c.save("mo2k-c13-water-barrier-o")


# ---------------------------------------------------------------------------
# 10. mo2k-c13-alley-mirror-lamp (32x32, Class B)
# Charming urban alley wall fixture combining a dark-blue Korean
# street-address plaque with a warm gooseneck wall lamp
# STRICT CLASS B: 3/4 domed gooseneck hood + 2px slim top bevel on wall-mounted
# Korean street-address plaque + warm downward lighting halo!
# ---------------------------------------------------------------------------
def gen_alley_mirror_lamp() -> Path:
    c = Canvas(32, 32)
    nv = R["navy"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    yl = R["yellow"]
    orng = R["orange"]
    kr = R["kuro"]
    st = R["steel"]
    tl = R["teal"]

    # Drop-shadow under & right of wall-mounted Korean address plaque
    c.rect(5, 15, 29, 30, nv[0])
    c.put(29, 15, TRANSPARENT)

    # Slim steel electrical conduit from wall rosette down behind shade into plaque (x=12..13, y=3..13)
    c.vline(12, 3, 13, st[4])
    c.vline(13, 3, 13, kr[1])

    # --- Korean Dark-Blue Street-Address Plaque ('도로명주소 건물번호판', x=4..27, y=13..28) ---
    c.rect(4, 13, 27, 28, nv[0])
    # 2px Class B 3/4 top housing thickness warmed by golden gooseneck lamp directly above
    c.hline(5, 26, 13, nv[4])
    c.hline(9, 22, 13, cr[5])
    c.hline(12, 19, 13, yl[5])
    c.hline(5, 26, 14, nv[3])
    c.hline(10, 21, 14, bl[5])

    # Crisp 1px white inner border (x=5..26, y=15..27)
    c.rect(5, 15, 26, 27, cw[5])
    c.hline(8, 23, 15, cr[6])
    c.hline(6, 25, 27, cw[3])

    # Deep Korean road-name plaque blue/navy field (x=6..25, y=16..26) with warm downward lamp halo!
    for y in range(16, 27):
        for x in range(6, 26):
            dist = abs(x - 16.0) + (y - 15) * 0.88
            if dist < 5.4:
                col = bl[4]
            elif dist < 9.2:
                col = bl[3]
            elif dist < 13.2:
                col = bl[2]
            else:
                col = nv[2]
            c.put(x, y, col)

    # Left vertical sub-column: house emblem + Korean vertical street-name ticks (x=7..10)
    c.vline(11, 16, 26, bl[4])
    c.put(8, 17, cr[6])
    c.hline(7, 9, 18, cr[6])
    c.hline(7, 9, 19, wh[6])
    c.put(8, 19, bl[2])
    c.hline(7, 9, 21, wh[6])
    c.put(8, 22, cw[5])
    c.hline(7, 9, 24, wh[6])
    c.put(7, 25, cw[5])
    c.put(9, 25, cw[5])

    # Bold Building Number '42' on right field (x=13..24, y=17..24)
    # Digit '4'
    for yy in range(17, 22):
        c.put(13, yy, cr[6] if yy <= 19 else wh[6])
    c.hline(13, 17, 21, wh[6])
    for yy in range(17, 25):
        col = cr[6] if yy <= 19 else wh[6]
        c.put(16, yy, col)
        c.put(17, yy, col if yy <= 20 else cw[5])

    # Digit '2'
    c.hline(19, 23, 17, cr[6])
    c.put(19, 18, cr[6])
    c.rect(23, 18, 24, 20, cr[6])
    c.hline(20, 23, 21, wh[6])
    c.rect(19, 21, 20, 23, wh[6])
    c.hline(19, 24, 24, wh[6])

    # English road-name sub-caption line (x=13..24, y=26)
    for xx in (13, 14, 16, 17, 18, 20, 21, 23, 24):
        c.put(xx, 26, bl[5])

    # --- Upper Graceful Gooseneck Wall Security Lamp (y=1..12) ---
    # Wall mounting rosette on upper-left behind curve (x=10..13, y=2..5)
    c.rect(10, 2, 13, 5, kr[0])
    c.rect(11, 3, 12, 4, kr[3])
    c.put(11, 3, st[5])

    # Arched swan-neck pipe curving up from wall rosette (x=11..12, y=2) over top (x=12..16, y=1) down to socket (x=15..16, y=3..4)
    for gx, gy in ((11, 2), (12, 1), (13, 1), (14, 1), (15, 1), (16, 2), (16, 3)):
        c.put(gx, gy, st[5] if gy == 1 else kr[3])
        c.put_bg(gx - 1, gy, kr[0])
        c.put_bg(gx + 1, gy, kr[0])
        c.put_bg(gx, gy - 1, kr[0])
        c.put_bg(gx, gy + 1, kr[0])

    # Brass lamp socket collar (x=14..17, y=4..5)
    c.rect(14, 4, 17, 5, yl[0])
    c.hline(15, 16, 4, yl[4])
    c.put(15, 5, yl[5])
    c.put(16, 5, yl[3])

    # 3/4 Vintage Dark-Teal Enamel Domed Lampshade (x=9..22, y=5..10)
    c.hline(13, 18, 5, kr[0])
    c.hline(11, 20, 6, kr[0])
    c.hline(12, 19, 6, tl[2])
    c.hline(13, 16, 6, tl[3])
    c.put(14, 6, tl[4])

    c.hline(10, 21, 7, kr[0])
    c.hline(11, 20, 7, tl[1])
    c.hline(12, 16, 7, tl[2])
    c.put(13, 7, tl[4])

    c.hline(9, 22, 8, kr[0])
    c.hline(10, 21, 8, tl[1])
    c.hline(11, 16, 8, tl[2])

    # Flared shade rim & glowing warm-golden reflector + incandescent bulb (y=9..12)
    c.hline(9, 22, 9, kr[0])
    c.hline(10, 21, 9, yl[4])
    c.hline(12, 19, 9, yl[5])
    c.hline(10, 21, 10, orng[3])
    c.hline(12, 19, 10, yl[5])
    c.rect(14, 10, 17, 11, cr[6])
    c.hline(13, 18, 11, yl[5])
    c.put(14, 11, cr[6])
    c.put(17, 11, cr[6])
    c.put(13, 11, orng[4])
    c.put(18, 11, orng[4])
    c.hline(14, 17, 12, yl[4])

    return c.save("mo2k-c13-alley-mirror-lamp")


# ---------------------------------------------------------------------------
# Labeled 4x QA Contact Sheet Generator
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c13-bollard-steel-3", "3x2 (48x32) | Class C", gen_bollard_steel_3),
    ("mo2k-c13-bollard-stone-ch", "3x2 (48x32) | Class C", gen_bollard_stone_ch),
    ("mo2k-c13-guardrail-ped", "3x2 (48x32) | Class C", gen_guardrail_ped),
    ("mo2k-c13-schoolzone-fence", "3x2 (48x32) | Class C", gen_schoolzone_fence),
    ("mo2k-c13-convex-road-mir", "1x3 (16x48) | Class C", gen_convex_road_mir),
    ("mo2k-c13-road-sign-stop", "1x3 (16x48) | Class C", gen_road_sign_stop),
    ("mo2k-c13-road-sign-blue", "3x3 (48x48) | Class C", gen_road_sign_blue),
    ("mo2k-c13-highway-median-b", "3x2 (48x32) | Class A", gen_highway_median_b),
    ("mo2k-c13-water-barrier-o", "3x2 (48x32) | Class A", gen_water_barrier_o),
    ("mo2k-c13-alley-mirror-lamp", "2x2 (32x32) | Class B", gen_alley_mirror_lamp),
]


def build_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 244
    cell_h = 264
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * cell_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c13_b02 (Bollards, Guardrails, Fences & Road Signs) | 4x QA Sheet [fable-city locked]",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, meta, png_path) in enumerate(paths):
        r = idx // cols
        col_i = idx % cols
        cx0 = pad + col_i * (cell_w + 12)
        cy0 = header_h + r * (cell_h + 12)

        draw.rectangle([cx0, cy0, cx0 + cell_w, cy0 + cell_h], fill=(58, 56, 72, 255), outline=(96, 95, 110, 255))

        spr = Image.open(png_path).convert("RGBA")
        up = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)

        stage_x = cx0 + (cell_w - up.width) // 2
        stage_y = cy0 + 16 + (196 - up.height) // 2
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + up.width, stage_y + up.height],
            fill=(76, 74, 90, 255),
            outline=(110, 106, 124, 255),
        )
        for gx in range(64, up.width, 64):
            draw.line([(stage_x + gx, stage_y), (stage_x + gx, stage_y + up.height - 1)], fill=(90, 88, 104, 255))
        for gy in range(64, up.height, 64):
            draw.line([(stage_x, stage_y + gy), (stage_x + up.width - 1, stage_y + gy)], fill=(90, 88, 104, 255))

        sheet.alpha_composite(up, (stage_x, stage_y))
        sheet.alpha_composite(spr, (cx0 + cell_w - spr.width - 8, cy0 + 8))

        short_id = item_id.replace("mo2k-c13-", "")
        draw.text((cx0 + 10, cy0 + cell_h - 38), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 10, cy0 + cell_h - 20), meta, fill=(164, 172, 190, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    rendered: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        out = fn()
        rendered.append((item_id, meta, out))
        print(f"Wrote {out.relative_to(REPO_ROOT)}")
    prev = build_preview_4x(rendered)
    print(f"Wrote {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
