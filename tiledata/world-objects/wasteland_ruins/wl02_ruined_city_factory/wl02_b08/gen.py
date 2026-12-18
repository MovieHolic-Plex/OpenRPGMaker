#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b08.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b08
Title: 폐하수도·지하 배수 터널 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional daylight)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w02-sew-pip — 64x48px (4x3, Class A)
# 거대 콘크리트 배수관 — Massive cracked culvert pipe mouth dripping dark green slime.
# ---------------------------------------------------------------------------
def make_sew_pip() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    stn = R["stone"]
    brk = R["brick"]
    cha = R["cha"]
    aka = R["aka"]
    mos = R["moss"]
    mid = R["midori"]
    grn = R["green"]
    fol = R["foliage"]

    # Ground contact shadow + bubbling dark-green slime outflow apron at bottom
    c.ellipse(33.0, 42.2, 28.5, 4.2, ink[0])
    c.ellipse(38.0, 43.2, 18.0, 3.2, fol[0])
    c.ellipse(38.0, 43.0, 15.0, 2.3, grn[1])

    # --- 1) Cracked Concrete & Brick Headwall Wing Abutment Behind Culvert (x=4..22, y=8..38) ---
    c.poly([(5, 16), (22, 6), (22, 36), (5, 38)], stn[0])
    c.poly([(6, 17), (21, 8), (21, 35), (6, 37)], brk[1])
    for by in range(11, 36, 4):
        c.hline(7, 20, by, stn[1])
    c.line(6, 17, 21, 8, con[4])  # sunlit stone coping edge

    # --- 2) Massive 3/4 Cylindrical Concrete Culvert Barrel (back-left (11,17) -> front-right (39,26)) ---
    steps = 26
    for i in range(steps + 1):
        t = i / steps
        cx = 16.0 + t * 22.0
        cy = 18.0 + t * 8.0
        rx = 14.5 + t * 2.0
        ry = 12.0 + t * 2.0
        # Outer dark stone/concrete outline
        c.ellipse(cx, cy, rx, ry, con[0])
        # Shaded concrete cylinder rings (top-left bright concrete[4..5], lower-right shadow concrete[1..2])
        for y in range(max(0, int(cy - ry)), min(47, int(cy + ry) + 1)):
            for x in range(max(0, int(cx - rx)), min(63, int(cx + rx) + 1)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 0.88:
                    light = -0.55 * dx - 0.75 * dy
                    joint = (i in (8, 17))
                    if joint:
                        col = con[1]
                    elif light > 0.35:
                        col = con[5]
                    elif light > 0.05:
                        col = con[4]
                    elif light > -0.30:
                        col = con[3]
                    else:
                        col = con[1]
                    c.px(x, y, col)

    # Thick flared bell-mouth concrete collar at front exit (cx=39.0, cy=26.5, rx=18.2, ry=15.2)
    c.ellipse(39.0, 26.5, 18.2, 15.2, con[0])
    c.ellipse(39.0, 26.5, 17.0, 14.0, con[3])
    c.ellipse(37.8, 25.2, 15.5, 12.6, con[5])
    c.ellipse(39.2, 26.8, 15.8, 13.0, con[2])

    # Deep jagged structural crack & exposed rusted rebar rods on top-left concrete crown!
    c.line(23, 9, 28, 14, con[0])
    c.line(28, 14, 33, 15, con[0])
    c.line(24, 9, 29, 14, con[5])
    # Spalled concrete hole exposing orange-rusted steel rebar grid (x=26..33, y=11..16)
    c.poly([(26, 11), (32, 12), (33, 15), (27, 15)], stn[0])
    c.hline(27, 32, 13, cha[4])
    c.vline(29, 11, 15, aka[5])
    c.vline(31, 12, 15, cha[5])

    # Creeping damp sewer moss patches across barrel top & lower cheek
    for mx, my, mr in ((18, 12, 3.0), (21, 14, 2.5), (34, 13, 3.2), (23, 29, 3.5)):
        c.ellipse(mx, my, mr, 1.6, mos[2])
        c.hline(int(mx - 1), int(mx + 1), int(my), mos[3])

    # --- 3) Dark Hollow Culvert Mouth, Broken Iron Grate Bars & Dripping Green Slime ---
    c.ellipse(39.5, 27.2, 13.2, 10.8, kur[0])
    c.ellipse(40.2, 27.6, 11.8, 9.6, ink[0])
    # Inner concrete ceiling shadow arch inside mouth
    c.hline(32, 46, 18, con[1])
    # Snapped rusted iron security bars hanging down from upper culvert crown
    for bx, blen in ((33, 8), (37, 6), (41, 10), (45, 7), (49, 9)):
        y_start = 18 + abs(bx - 40) // 3
        c.vline(bx, y_start, y_start + blen, kur[0])
        c.vline(bx + 1, y_start, y_start + blen - 1, cha[4])
        c.px(bx + 1, y_start + blen, grn[4])  # green slime droplet hanging from broken bar tip!

    # Viscous Dark-to-Bright Green Slime Stream Flowing Out Culvert Invert & Dripping Over Lip!
    # Interior slime stream pooling in lower pipe invert (y=31..38, x=29..50)
    c.ellipse(39.5, 34.5, 10.5, 3.6, fol[1])
    c.ellipse(39.5, 34.8, 8.8, 2.6, grn[2])
    c.hline(34, 45, 34, grn[4])
    # Thick vertical slime drips cascading over the front concrete invert lip (y=35..44)
    drip_cols = [
        (33, 35, 42), (35, 36, 44), (38, 36, 45), (40, 36, 43),
        (43, 36, 45), (45, 35, 42), (47, 35, 40),
    ]
    for dx, y0, y1 in drip_cols:
        c.vline(dx, y0, y1, fol[2])
        c.vline(dx + 1, y0, y1 - 1, grn[3])
        c.px(dx + 1, y0 + 1, grn[5])
        c.px(dx, y1, grn[4])

    # Bubbling bright green slime highlights in bottom pool (y=42..45)
    c.hline(33, 45, 43, grn[3])
    c.hline(36, 42, 44, grn[4])
    for gx, gy in ((34, 43), (39, 42), (44, 44), (31, 44)):
        c.px(gx, gy, grn[5])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-sew-gat — 64x48px (4x3, Class A)
# 녹슨 하수 수문 격자 — Heavy iron barred sluice gate partially raised on chain.
# ---------------------------------------------------------------------------
def make_sew_gat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    stn = R["stone"]
    brk = R["brick"]
    cha = R["cha"]
    aka = R["aka"]
    mos = R["moss"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]

    # Murky green sewer channel floor & pier shadows at base (y=37..45)
    c.ellipse(32.0, 42.5, 29.0, 3.8, ink[0])
    # Murky green water channel flowing underneath the partially raised sluice gate (x=15..48, y=38..45)
    c.rect(14, 38, 49, 44, fol[0])
    c.rect(16, 39, 47, 43, mid[2])
    c.hline(18, 45, 40, grn[2])
    c.hline(22, 34, 42, grn[4])  # slimy water ripple under gate
    c.hline(37, 44, 41, grn[3])

    # --- 1) Overhead Iron Winch Crossbeam & Chain Pulley Gear Headframe (x=6..57, y=3..11) ---
    c.rect(6, 4, 57, 10, kur[0])
    c.rect(7, 4, 56, 6, stl[3])  # 3/4 top flange of cross-girder
    c.hline(7, 56, 4, stl[5])
    c.rect(7, 7, 56, 9, kur[2])  # front web of girder
    for rx in range(10, 55, 5):
        c.px(rx, 8, cha[5])      # rusted girder rivets

    # Twin toothed chain hoist sheaves mounted atop crossbeam (x=21 and x=42, y=2..9)
    for px0 in (21, 42):
        c.rect(px0 - 3, 2, px0 + 3, 8, kur[0])
        c.rect(px0 - 2, 3, px0 + 2, 7, cha[4])
        c.hline(px0 - 2, px0 + 1, 3, aka[5])
        c.px(px0, 5, stl[5])  # axle pin

    # --- 2) Left & Right Mossy Concrete/Brick Sluice Guide Piers (x=5..16 & x=47..58, y=7..43) ---
    for px0 in (5, 47):
        c.rect(px0, 7, px0 + 11, 43, stn[0])
        # 3/4 Stone Capstone Top Plane (y=7..11)
        c.rect(px0 + 1, 8, px0 + 10, 11, con[4])
        c.hline(px0 + 1, px0 + 10, 8, con[5])
        c.hline(px0 + 1, px0 + 10, 12, stn[0])
        # Front coursed masonry & weathered sewer brick face (y=13..42)
        c.rect(px0 + 1, 13, px0 + 10, 42, con[2])
        for by in range(16, 42, 4):
            c.hline(px0 + 1, px0 + 10, by, stn[1])
            stag = 3 if (by // 4) % 2 == 0 else 6
            c.vline(px0 + stag, by - 3, by, stn[1])
        # Rusted iron vertical U-channel sluice guide slot on inner pier edge
        gx = px0 + 10 if px0 < 30 else px0 + 1
        c.vline(gx, 12, 42, cha[2])
        # Damp green sewer moss creeping up lower pier stones
        c.rect(px0 + 2, 34, px0 + 9, 41, mos[1])
        c.rect(px0 + 3, 36, px0 + 7, 40, mos[3])

    # Dark Sewer Tunnel Arch Backdrop Behind Gate (x=17..46, y=10..38)
    c.rect(17, 10, 46, 38, ink[0])

    # --- 3) Heavy Riveted Iron Barred Sluice Portcullis Jammed Half-Raised (x=16..47, y=13..36) ---
    # Jammed crookedly: left side raised to y=33, right side sagging to y=36!
    def gate_tilt(x: int) -> int:
        return (x - 16) // 11  # 0..2 px crooked sag toward right

    # Vertical heavy forged iron bars (7 bars across opening)
    for bx in range(18, 46, 4):
        yo = gate_tilt(bx)
        yt = 13 + yo
        yb = 34 + yo
        c.rect(bx, yt, bx + 2, yb, kur[0])
        c.vline(bx + 1, yt, yb - 1, stl[3] if bx % 8 == 2 else cha[4])
        c.px(bx + 1, yt, stl[5])
        # Pointed iron spear-shoe tip at bottom of each bar + dripping green slime thread!
        c.px(bx + 1, yb + 1, cha[3])
        if bx in (22, 30, 38, 42):
            c.vline(bx + 1, yb + 2, yb + 4, grn[4])
            c.px(bx + 1, yb + 4, grn[5])

    # Three heavy riveted horizontal iron cross-straps binding the sluice bars
    for base_y in (15, 23, 31):
        for x in range(16, 48):
            yo = gate_tilt(x)
            ry = base_y + yo
            c.px(x, ry - 1, kur[0])
            c.px(x, ry, aka[4] if (x % 4 == 3) else cha[3])
            c.px(x, ry + 1, stl[4] if x % 4 == 3 else cha[2])
            c.px(x, ry + 2, kur[0])

    # Twin Heavy Hoist Chains Connecting Pulleys (y=8) to Sluice Gate Top Strap + Hanging Slack Chain
    for cx_h, yb_h in ((21, 15), (42, 17)):
        for cy_c in range(8, yb_h + 1):
            c.px(cx_h - 1, cy_c, kur[0])
            c.px(cx_h, cy_c, stl[5] if cy_c % 2 == 0 else cha[4])
            c.px(cx_h + 1, cy_c, kur[0])
    # Loose slack loop of chain hanging down right side of right pulley (x=45..47, y=9..24)
    c.vline(45, 9, 23, cha[3])
    c.vline(46, 9, 22, aka[5])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-sew-cat — 64x32px (4x2, Class B)
# 부식된 철제 캣워크 다리 — Narrow rusted steel walkway grating with bent side handrails.
# ---------------------------------------------------------------------------
def make_sew_cat() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    mos = R["moss"]

    # Under-bridge shadow & Twin Rusted I-Beam Support Pilings Below Deck (y=24..29)
    c.ellipse(32.0, 27.5, 28.0, 2.8, ink[0])
    for sx in (11, 51):
        c.rect(sx - 2, 23, sx + 2, 29, kur[0])
        c.vline(sx - 1, 24, 28, stl[3])
        c.vline(sx, 24, 28, cha[3])
        c.px(sx, 27, mos[2])
    # Diagonal under-truss braces
    c.line(13, 27, 21, 23, kur[0])
    c.line(13, 26, 20, 23, cha[3])
    c.line(49, 27, 41, 23, kur[0])
    c.line(49, 26, 42, 23, cha[3])

    # --- 1) Back Safety Handrail with Bent/Damaged Middle Section (x=3..60, y=3..13) ---
    # Vertical stanchion posts along back edge (y=4..12)
    back_posts = [(4, 0), (15, 0), (26, 2), (38, 1), (49, 0), (59, 0)]
    for px_p, bend in back_posts:
        c.line(px_p, 12, px_p + bend, 4 + abs(bend), kur[0])
        c.line(px_p + 1, 12, px_p + 1 + bend, 4 + abs(bend), cha[4] if bend else stl[4])

    # Top handrail pipe & mid-rail (kinked downward between x=22..40!)
    for x in range(4, 60):
        sag = 2 if 23 <= x <= 36 else (1 if 19 <= x <= 41 else 0)
        c.px(x, 4 + sag, stl[5] if x < 22 or x > 39 else aka[5])
        c.px(x, 5 + sag, kur[0])
        if not (28 <= x <= 33):  # snapped gap in mid-rail!
            c.px(x, 8 + sag, cha[4] if sag else stl[3])
            c.px(x, 9 + sag, kur[0])

    # --- 2) 3/4 Open-Mesh Steel Grating Walkway Deck (x=2..61, y=12..21) ---
    c.rect(2, 12, 61, 21, kur[0])
    c.hline(3, 60, 12, ibu[5])  # back curb lip highlight
    for y in range(13, 21):
        for x in range(3, 61):
            # Missing corroded hole in grating at x=30..35, y=15..18!
            if 30 <= x <= 35 and 15 <= y <= 18:
                c.px(x, y, ink[0])
                continue
            # Bolted solid rust-plate patch over left section (x=14..21, y=14..19)
            if 14 <= x <= 21 and 14 <= y <= 19:
                c.px(x, y, cha[4] if y == 14 or x == 14 else cha[3])
                continue
            # Crisp perforated steel diamond-grate mesh pattern
            if (x % 3 == 0) or (y % 2 == 1):
                c.px(x, y, ibu[4] if (x + y) % 4 != 0 else cha[4])
            else:
                c.px(x, y, kur[0])  # dark grating hole void
    # Jagged rust rim around missing deck hole
    c.frame(29, 14, 36, 19, cha[3])
    c.px(30, 14, aka[5])

    # --- 3) Front Side I-Beam Girder, Rusted Kickplate & Bent Front Handrail (y=11..24) ---
    # Front walkway steel side channel & faded yellow/black hazard ends (y=21..24)
    c.rect(2, 21, 61, 24, kur[0])
    c.hline(3, 60, 21, ibu[6])  # crisp 3/4 front deck lip catchlight
    for x in range(3, 61):
        if x < 10 or x > 53:
            col = yel[4] if (x // 2) % 2 == 0 else kur[1]
        elif (x % 7 in (0, 1)):
            col = aka[4]
        else:
            col = cha[3] if x % 3 == 0 else stl[2]
        c.px(x, 22, col)
        c.px(x, 23, kur[2] if col != yel[4] else yel[2])

    # Front safety handrail posts & broken front top rail (leaves broken gap x=34..47 so deck stays super readable!)
    front_posts = [(5, 0), (17, 0), (29, 2), (48, -2), (58, 0)]
    for px_p, bend in front_posts:
        c.line(px_p, 21, px_p + bend, 11 + abs(bend), kur[0])
        c.line(px_p + 1, 21, px_p + 1 + bend, 11 + abs(bend), aka[5] if bend else ibu[5])

    # Left intact-to-bent front rail segment (x=5..32)
    c.line(5, 11, 17, 11, ibu[6])
    c.line(5, 12, 17, 12, kur[0])
    c.line(17, 11, 31, 13, cha[5])
    c.line(17, 12, 31, 14, kur[0])
    c.line(5, 16, 30, 17, cha[3])
    # Right intact end segment (x=46..59, left tip bent downward!)
    c.line(46, 14, 58, 11, ibu[5])
    c.line(46, 15, 58, 12, kur[0])
    c.line(47, 17, 58, 16, stl[3])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-sew-tox — 48x32px (3x2, Class C)
# 독성 폐수 드럼 묶음 — Tipped rusted drums oozing chemical green foam.
# ---------------------------------------------------------------------------
def make_sew_tox() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    grn = R["green"]
    fol = R["foliage"]
    lwn = R["lawn"]

    # Ground contact shadow + Expanding Toxic Chemical Green Spill & Foam Pool (x=10..44, y=20..29)
    c.ellipse(22.0, 25.5, 19.5, 4.0, ink[0])
    c.ellipse(29.0, 25.2, 15.0, 3.8, fol[1])
    c.ellipse(30.0, 25.0, 13.0, 3.0, grn[2])
    c.ellipse(31.0, 24.8, 10.0, 2.2, grn[3])

    # Helper for an upright 3/4 corroded hazard drum (w=11, h=18)
    def draw_upright_drum(x0: int, y0: int, yellow_drum: bool) -> None:
        c.rect(x0, y0 + 2, x0 + 10, y0 + 17, kur[0])
        for y in range(y0 + 3, y0 + 17):
            rib = (y in (y0 + 7, y0 + 12))
            for x in range(x0 + 1, x0 + 10):
                rel = (x - x0) / 10.0
                if yellow_drum:
                    if rib:
                        col = yel[4] if rel < 0.45 else yel[1]
                    elif rel < 0.35:
                        col = yel[4]
                    elif rel < 0.70:
                        col = yel[3]
                    else:
                        col = cha[2]
                else:
                    if rib:
                        col = stl[4] if rel < 0.45 else kur[2]
                    elif rel < 0.35:
                        col = cha[4]
                    elif rel < 0.70:
                        col = stl[2]
                    else:
                        col = kur[1]
                c.px(x, y, col)
        # Rust blotches & hazard stripe
        c.rect(x0 + 5, y0 + 5, x0 + 8, y0 + 9, cha[3])
        c.px(x0 + 6, y0 + 6, aka[5])
        if yellow_drum:
            # Dark hazard trefoil symbol on yellow drum belly
            c.px(x0 + 3, y0 + 9, kur[0])
            c.px(x0 + 5, y0 + 9, kur[0])
            c.px(x0 + 4, y0 + 10, kur[0])
        # 3/4 Elliptical Drum Top Lid + Toxic Slop on Rim
        c.ellipse(x0 + 5.0, y0 + 2.5, 5.2, 2.2, kur[0])
        c.ellipse(x0 + 5.0, y0 + 2.5, 4.2, 1.4, yel[3] if yellow_drum else stl[3])
        c.px(x0 + 3, y0 + 2, grn[4])  # green leak around top bung
        c.px(x0 + 7, y0 + 2, kur[0])

    # Back-left upright corroded yellow chemical drum (x=5..15, y=5..23)
    draw_upright_drum(5, 5, yellow_drum=True)
    # Back-center upright rusted steel/red-rust drum (x=16..26, y=4..22)
    draw_upright_drum(16, 4, yellow_drum=False)
    # Trickle of green chemical slime running down side of left drum
    c.vline(9, 8, 17, grn[3])
    c.px(9, 9, grn[5])

    # --- Foreground Tipped Horizontal Rusted Drum Lying on Side (x=15..36, y=14..26) ---
    # Cylinder body angled slightly toward front-right (open mouth at right cx=34, cy=20.5)
    c.poly([(15, 15), (34, 15), (35, 25), (15, 25)], kur[0])
    for x in range(16, 34):
        rib = (x in (21, 28))
        for y in range(16, 25):
            if y <= 17:
                col = aka[5] if rib else cha[5]
            elif y <= 20:
                col = yel[3] if (22 < x < 28) else cha[4]  # faded yellow hazard band in middle
            elif y <= 22:
                col = cha[3] if not rib else cha[2]
            else:
                col = cha[1]
            c.px(x, y, col)
    # Left rounded closed bottom end of tipped drum
    c.ellipse(16.0, 20.0, 2.2, 5.0, kur[0])
    c.ellipse(16.2, 20.0, 1.4, 4.0, cha[4])

    # Right Open Corroded Drum Mouth Facing Front-Right (cx=34.0, cy=20.2)
    c.ellipse(34.0, 20.2, 3.0, 5.2, kur[0])
    c.ellipse(34.0, 20.2, 2.1, 4.2, ink[0])

    # --- Thick Bubbling Chemical Green Foam Oozing Out of Drum Mouth Into Pool! ---
    foam_blobs = [
        (34.5, 21.8, 2.6, 2.2, grn[3]),
        (36.8, 23.2, 3.4, 2.0, grn[4]),
        (39.5, 24.5, 3.8, 1.8, grn[4]),
        (33.0, 24.5, 3.5, 1.6, lwn[5]),
        (26.0, 25.5, 4.0, 1.4, grn[3]),
    ]
    for fx, fy, rx, ry, fcol in foam_blobs:
        c.ellipse(fx, fy, rx, ry, fcol)
    # Crisp luminous pale-green foam bubble highlights (`grn[5]`)
    for bx, by in ((34, 21), (36, 22), (37, 23), (40, 24), (32, 24), (27, 25), (22, 26), (42, 25)):
        c.px(bx, by, grn[5])
        c.px(bx + 1, by + 1, grn[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-sew-pmp — 48x48px (3x3, Class A)
# 지하 배수 펌프 장치 — Corroded electric sewage pump connected to mossy iron pipes.
# ---------------------------------------------------------------------------
def make_sew_pmp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    tel = R["teal"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mos = R["moss"]
    mid = R["midori"]
    grn = R["green"]
    crm = R["cream"]

    # Ground contact shadow & concrete equipment plinth (x=4..43, y=34..44)
    c.ellipse(24.0, 42.5, 21.0, 3.6, ink[0])
    c.rect(5, 35, 42, 43, con[0])
    c.rect(6, 35, 41, 38, con[4])  # 3/4 concrete pad top plane
    c.hline(6, 41, 35, con[5])
    c.rect(6, 39, 41, 42, con[2])  # front vertical plinth curb
    # Wet green slime leak puddle on right corner of concrete pad & floor
    c.ellipse(36.0, 43.2, 6.0, 2.0, grn[1])
    c.hline(33, 39, 43, grn[3])
    c.px(36, 43, grn[5])

    # --- 1) Vertical Mossy Cast-Iron Riser Pipe & Top Elbow (x=25..44, y=2..23) ---
    # Vertical discharge riser column ascending from pump volute (x=27..33, y=5..22)
    c.rect(27, 4, 33, 22, kur[0])
    for y in range(5, 22):
        c.px(28, y, stl[4])
        c.px(29, y, stl[3])
        c.px(30, y, stl[2])
        c.px(31, y, cha[3] if y % 3 == 0 else kur[2])
        c.px(32, y, kur[1])
    # 90-degree top cast-iron elbow turning right off-frame/into wall flange (x=27..43, y=3..10)
    c.rect(28, 3, 43, 9, kur[0])
    c.hline(28, 42, 4, stl[4])
    c.hline(28, 42, 5, stl[3])
    c.hline(28, 42, 6, cha[3])
    c.hline(28, 42, 7, kur[2])
    # Bolted pipe flanges (at y=14 on vertical riser and x=41..43 at right wall collar)
    c.rect(25, 13, 35, 15, kur[0])
    c.hline(26, 34, 14, cha[5])
    c.rect(41, 2, 44, 10, kur[0])
    c.vline(42, 3, 9, cha[4])
    c.vline(43, 3, 9, stl[4])
    # Lush damp sewer moss draped over upper pipe elbow & flange!
    c.rect(31, 4, 38, 7, mos[2])
    c.hline(32, 37, 4, mos[4])
    c.vline(34, 7, 10, mos[3])
    c.rect(26, 15, 30, 18, mid[3])

    # --- 2) Left Ribbed Electric Drive Motor & Junction Box (x=6..20, y=21..36) ---
    c.rect(6, 21, 19, 36, kur[0])
    # 3/4 Top motor housing & terminal box
    c.rect(7, 22, 18, 25, tel[2])  # oxidized industrial blue-green motor enamel
    c.hline(7, 18, 22, tel[3])
    c.rect(10, 18, 15, 22, kur[0])  # electrical conduit box atop motor
    c.rect(11, 19, 14, 21, cha[4])
    # Ribbed front cooling fins on motor cylinder (y=26..35)
    c.rect(7, 26, 18, 35, tel[1])
    for fy in range(27, 35, 2):
        c.hline(8, 17, fy, kur[1])
        c.hline(8, 15, fy - 1, tel[3])
    # Heavy orange rust patch on motor end-bell
    c.rect(7, 25, 10, 31, cha[3])
    c.px(8, 26, aka[5])
    # Motor coupling shaft guard connecting motor to pump (x=19..22, y=26..33)
    c.rect(19, 26, 22, 33, kur[0])
    c.rect(20, 27, 21, 32, cha[4])

    # --- 3) Central Snail-Shell Centrifugal Volute Pump & Front Suction Pipe (x=22..43, y=18..37) ---
    # Circular cast-iron volute casing
    c.ellipse(29.0, 27.5, 7.5, 8.2, kur[0])
    c.ellipse(29.0, 27.5, 6.4, 7.0, tel[1])
    c.ellipse(28.2, 26.5, 4.8, 5.2, tel[2])
    c.ellipse(27.5, 25.5, 3.0, 3.2, tel[3])
    # Rusted bolt ring around volute face
    for ang_d in range(0, 360, 60):
        rad = math.radians(ang_d)
        bx = int(round(29 + 4.8 * math.cos(rad)))
        by = int(round(27.5 + 5.2 * math.sin(rad)))
        c.px(bx, by, aka[5])

    # Horizontal mossy cast-iron suction intake pipe jutting right (x=31..44, y=26..34)
    c.rect(31, 26, 44, 33, kur[0])
    c.hline(31, 43, 27, stl[4])
    c.hline(31, 43, 28, stl[3])
    c.hline(31, 43, 29, mid[3])  # mossy pipe belly
    c.hline(31, 43, 30, mos[2])
    c.hline(31, 43, 31, kur[1])
    # Leaking bolted intake flange at x=36..38 dripping bright green sewage!
    c.rect(36, 24, 38, 35, kur[0])
    c.vline(37, 25, 34, cha[4])
    c.vline(37, 35, 41, grn[4])  # active green leak thread down onto plinth!
    c.px(37, 38, grn[5])

    # Cracked Round Analog Pressure Gauge Mounted on Thin Pipe Stem (x=18..24, y=10..20)
    c.vline(21, 16, 22, kur[0])
    c.ellipse(21.0, 12.5, 3.6, 3.6, kur[0])
    c.ellipse(21.0, 12.5, 2.6, 2.6, crm[4])
    c.px(20, 11, crm[6])
    c.line(21, 13, 22, 11, red[3])  # red pressure needle

    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-sew-lad — 32x48px (2x3, Class A)
# 하수도 철제 사다리 통로 — Rusted vertical ladder frame anchored to cracked brick shaft.
# ---------------------------------------------------------------------------
def make_sew_lad() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    stn = R["stone"]
    brk = R["brick"]
    cha = R["cha"]
    aka = R["aka"]
    mos = R["moss"]

    # Wet stone landing ledge & ground contact shadow at foot of shaft wall (y=40..46)
    c.ellipse(16.0, 44.0, 13.0, 2.8, ink[0])
    c.rect(4, 41, 27, 44, stn[0])
    c.hline(5, 26, 41, con[3])
    c.hline(5, 26, 42, stn[2])

    # --- 1) Cracked Underground Brick Sewer Shaft Wall Section (x=5..26, y=4..42) ---
    c.rect(5, 4, 26, 41, brk[0])
    # 3/4 Top Concrete Manhole Shaft Rim / Coping Slab (x=4..27, y=4..9)
    c.rect(4, 4, 27, 9, stn[0])
    c.rect(5, 5, 26, 7, con[4])
    c.hline(5, 26, 5, con[5])
    c.hline(5, 26, 8, con[2])

    # Coursed weathered red-brown sewer brickwork on front face (x=6..25, y=10..40)
    for y in range(10, 41):
        course = (y - 10) // 3
        is_mortar = ((y - 10) % 3 == 0)
        for x in range(6, 26):
            stag = 3 if (course % 2 == 0) else 0
            v_joint = ((x + stag) % 6 == 0)
            if is_mortar or v_joint:
                col = stn[1]
            else:
                shade = ((x // 6) + course) % 3
                col = brk[3] if (shade == 0 and x < 18) else (brk[2] if shade != 2 else brk[1])
            c.px(x, y, col)

    # Jagged vertical structural crack splitting bricks on left & damp green moss patches!
    c.line(8, 12, 10, 22, ink[0])
    c.line(10, 22, 8, 31, ink[0])
    c.px(9, 16, con[3])
    for mx, my, mw, mh in ((6, 26, 4, 5), (20, 17, 5, 4), (19, 34, 6, 6), (7, 36, 4, 4)):
        c.rect(mx, my, mx + mw, my + mh, mos[1])
        c.rect(mx + 1, my + 1, mx + mw - 1, my + mh - 1, mos[2])
        c.px(mx + 1, my + 1, mos[4])

    # --- 2) Rusted Iron Vertical Access Ladder & Top Curved Safety Handholds (x=9..22, y=1..44) ---
    # Wall stand-off anchor brackets + cast drop-shadows onto brick wall (offset +2px right, +1px down)
    for by in (12, 24, 36):
        # Bracket anchor plates bolted into brick
        c.rect(9, by - 1, 11, by + 1, kur[0])
        c.rect(20, by - 1, 22, by + 1, kur[0])
        c.px(10, by, cha[4])
        c.px(21, by, cha[4])

    # Cast shadow of vertical rails & rungs onto brick wall (x+2)
    c.vline(13, 10, 40, brk[0])
    c.vline(22, 10, 40, brk[0])
    for ry in range(11, 41, 5):
        c.hline(13, 21, ry + 1, brk[0])

    # Top curved gooseneck grab-handle hoops arching over concrete shaft rim (y=1..9)
    for rx_l in (11, 20):
        c.vline(rx_l - 1, 2, 9, kur[0])
        c.vline(rx_l, 2, 9, aka[5] if rx_l == 11 else cha[4])
        c.hline(rx_l - 1, rx_l + 1, 1, kur[0])
        c.px(rx_l, 2, stl[5])

    # Left & Right Vertical Iron Ladder Stringer Rails (x=10..11 and x=19..20, y=9..44)
    for rx_l in (10, 19):
        c.vline(rx_l, 9, 44, kur[0])
        c.vline(rx_l + 1, 9, 44, cha[4])
        for ry_h in range(10, 43, 6):
            c.px(rx_l + 1, ry_h, aka[5] if rx_l == 10 else stl[4])

    # 7 Horizontal Iron Rungs (rung at y=31 is visibly bent downward from heavy wear!)
    for ry in (11, 16, 21, 26, 31, 36, 41):
        if ry == 31:
            # Bent corroded rung dipping 1px in center
            c.line(11, 31, 15, 32, aka[5])
            c.line(15, 32, 19, 31, cha[4])
            c.line(11, 32, 15, 33, kur[0])
            c.line(15, 33, 19, 32, kur[0])
        else:
            c.hline(12, 18, ry, stl[4] if ry in (11, 21) else aka[5])
            c.hline(12, 18, ry + 1, kur[0])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-sew-fng — 32x32px (2x2, Class C)
# 돌연변이 발광 버섯 군락 — Cluster of oversized pale-green glowing sewer fungi.
# ---------------------------------------------------------------------------
def make_sew_fng() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dwd = R["darkwood"]
    mos = R["moss"]
    mid = R["midori"]
    grn = R["green"]
    fol = R["foliage"]
    tel = R["teal"]

    # Damp mossy rotting sewer sludge mound & contact shadow (x=4..27, y=22..29)
    c.ellipse(16.0, 26.5, 12.5, 3.2, ink[0])
    c.ellipse(16.0, 25.5, 10.8, 2.6, mos[0])
    c.ellipse(15.5, 25.0, 8.8, 1.9, mos[1])
    # Faint green bioluminescent bounce-light glow on wet moss under stalks
    c.hline(10, 21, 25, mid[3])
    c.hline(12, 19, 26, grn[2])

    def draw_mushroom(
        sx_bot: int, sy_bot: int, sx_top: int, sy_top: int, sw: int, rx: float, ry: float
    ) -> None:
        # 1) Curved pale luminous stalk rising from mossy bed up into gill cavity
        steps = max(2, abs(sy_bot - sy_top))
        for i in range(steps + 1):
            t = i / steps
            cx = int(round(sx_bot + (sx_top - sx_bot) * t))
            cy = int(round(sy_bot + (sy_top - sy_bot) * t))
            c.hline(cx - sw, cx + sw, cy, fol[0])
            if sw >= 1:
                c.hline(cx - sw + 1, cx + sw - 1, cy, mid[5] if t > 0.3 else mid[4])
                c.px(cx - sw + 1, cy, mid[7])  # pale glowing stalk highlight
            else:
                c.px(cx, cy, mid[6])

        # 2) Ribbed shadowed gill underside ellipse beneath cap dome
        c.ellipse(sx_top, sy_top + 1.2, rx, ry * 0.55, fol[0])
        c.ellipse(sx_top, sy_top + 1.1, max(1.0, rx - 1.0), max(0.8, ry * 0.42), fol[2])
        for gx in range(int(sx_top - rx + 2), int(sx_top + rx - 1), 2):
            c.px(gx, int(sy_top + 1), fol[1])  # radial gill ribs

        # 3) Bioluminescent Rounded Dome Cap (3/4 top-left lit + glowing pale-green warts)
        for y in range(int(sy_top - ry - 1), int(sy_top + 2)):
            for x in range(int(sx_top - rx - 1), int(sx_top + rx + 2)):
                dx = (x - sx_top) / max(0.5, rx)
                dy = (y - sy_top) / max(0.5, ry)
                # Flatten bottom edge of dome slightly so it sits crisply over gill ring
                if dy > 0.28:
                    continue
                d2 = dx * dx + dy * dy
                if d2 <= 1.05:
                    if d2 > 0.80 or dy > 0.16:
                        col = fol[1]  # deep emerald-teal contour (never pure black!)
                    else:
                        light = -0.5 * dx - 0.7 * dy
                        if light > 0.35:
                            col = grn[4]
                        elif light > 0.0:
                            col = fol[5]
                        else:
                            col = fol[3]
                    c.px(x, y, col)

        # Glowing pale-mint bioluminescent spots (`grn[5]` & `tel[5]`) across cap crown!
        spots = [
            (int(sx_top - rx * 0.38), int(sy_top - ry * 0.45)),
            (int(sx_top + rx * 0.25), int(sy_top - ry * 0.55)),
            (int(sx_top + rx * 0.05), int(sy_top - ry * 0.20)),
        ]
        for spx, spy in spots:
            c.px(spx, spy, grn[5])
            if rx >= 5.5:
                c.px(spx + 1, spy, tel[5])

    # Back-right medium mushroom (leaning right)
    draw_mushroom(18, 24, 22, 13, 1, 5.2, 4.2)
    # Tallest Hero Left-Center Giant Mutant Mushroom
    draw_mushroom(13, 25, 11, 10, 2, 7.2, 5.6)
    # Mid-left small sprout mushroom
    draw_mushroom(8, 25, 6, 18, 1, 3.6, 2.8)
    # Foreground center-right plump mushroom
    draw_mushroom(17, 26, 19, 19, 1, 4.4, 3.3)
    # Tiny foreground baby spore cap at bottom-left
    draw_mushroom(11, 26, 11, 22, 0, 2.5, 2.0)

    # Floating glowing spore motes drifting above the caps (single crisp opaque pixels!)
    for mx, my, mcol in ((5, 9, grn[5]), (17, 4, tel[5]), (26, 7, grn[4]), (27, 16, grn[5])):
        c.px(mx, my, mcol)

    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-sew-whl — 32x48px (2x3, Class A)
# 수문 개폐 대형 밸브 휠 — Pedestal-mounted red rusted gate-valve wheel.
# ---------------------------------------------------------------------------
def make_sew_whl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    mos = R["moss"]

    # Ground contact shadow & bolted concrete floor curb pad (x=6..25, y=38..45)
    c.ellipse(16.0, 43.2, 11.5, 3.0, ink[0])
    c.rect(7, 38, 24, 43, con[0])
    c.rect(8, 38, 23, 40, con[4])  # 3/4 top concrete plinth
    c.hline(8, 23, 38, con[5])
    c.rect(8, 41, 23, 42, con[2])
    c.rect(8, 41, 11, 42, mos[2])  # damp moss on base corner

    # --- 1) Cast-Iron Floor Flange & Tapered Ribbed Valve Stand Pedestal (x=9..22, y=17..39) ---
    # Circular cast-iron base flange bolted to concrete pad (y=36..39)
    c.ellipse(15.5, 38.0, 6.2, 2.0, kur[0])
    c.ellipse(15.5, 37.8, 5.2, 1.3, stl[3])
    for bx in (11, 15, 20):
        c.px(bx, 38, stl[5])

    # Tapered cast-iron pedestal column (x=12..19, y=18..37)
    for y in range(18, 38):
        hw = 3 if y < 27 else 4
        xl, xr = 15 - hw, 16 + hw
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        collar = (y in (21, 29))
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            if collar:
                col = stl[4] if rel < 0.5 else cha[3]
            elif rel < 0.35:
                col = stl[4]
            elif rel < 0.68:
                col = stl[2] if y % 4 != 0 else cha[3]
            else:
                col = kur[1]
            c.px(x, y, col)

    # Vertical brass/steel valve position indicator slot on front of pedestal (y=23..28)
    c.vline(15, 23, 28, kur[0])
    c.px(15, 25, cha[7])  # brass indicator pointer
    # Heavy orange rust patch on pedestal waist
    c.rect(16, 29, 18, 33, cha[4])
    c.px(16, 30, aka[5])

    # --- 2) Large 3/4 Tilted Red Rusted Spoked Gate-Valve Handwheel (cx=15.5, cy=12.5, rx=9.5, ry=6.5) ---
    cx, cy, rx, ry = 15.5, 12.5, 9.6, 6.6

    # Back/lower 1px thickness shadow of heavy iron wheel rim (cy + 1.2)
    for y in range(4, 22):
        for x in range(4, 28):
            dx = (x - cx) / rx
            dy = (y - (cy + 1.2)) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if 0.72 <= d <= 1.02:
                c.px(x, y, mpl[0])

    # 6 Radial Iron Spokes Connecting Hub (cx, cy) to Outer Rim
    for ang_d in (20, 80, 140, 200, 260, 320):
        rad = math.radians(ang_d)
        x_end = int(round(cx + (rx - 1.5) * math.cos(rad)))
        y_end = int(round(cy + (ry - 1.2) * math.sin(rad)))
        c.line(int(cx), int(cy) + 1, x_end, y_end + 1, mpl[0])
        c.line(int(cx), int(cy), x_end, y_end, red[3] if math.sin(rad) < 0 else cha[3])

    # Main 3/4 Elliptical Red-Painted & Rusted Iron Wheel Rim Ring
    for y in range(4, 21):
        for x in range(4, 28):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if 0.70 <= d <= 1.00:
                if d > 0.91 or d < 0.75:
                    col = mpl[0]
                else:
                    # Top-left bright chipped red enamel, right/lower flaky orange-brown rust!
                    rust_zone = ((x > 18 and y < 14) or (x < 11 and y > 13))
                    if rust_zone:
                        col = aka[5] if dy < 0 else cha[3]
                    elif dx + dy < -0.3:
                        col = red[4]
                    elif dy < 0.2:
                        col = red[3]
                    else:
                        col = mpl[2]
                c.px(x, y, col)

    # Central Raised Brass Threaded Rising-Stem Nut & Hub Boss (x=13..18, y=9..15)
    c.ellipse(15.5, 12.5, 3.0, 2.2, mpl[0])
    c.ellipse(15.5, 12.3, 2.1, 1.4, red[3])
    # Threaded brass valve stem sticking 3px up out of hub center!
    c.rect(15, 8, 16, 12, cha[2])
    c.vline(15, 8, 11, cha[7])
    c.px(16, 9, cha[5])

    # Vertical Spinner Knob Handle Projecting Up from Front-Left Rim (x=7..9, y=8..13)
    c.rect(7, 8, 9, 13, kur[0])
    c.vline(8, 8, 12, stl[5])
    c.px(8, 8, aka[6])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-sew-deb — 48x32px (3x2, Class C)
# 하수구 부유 쓰레기 더미 — Tangled driftwood, rusted cans, and grating debris.
# ---------------------------------------------------------------------------
def make_sew_deb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    grn = R["green"]
    mos = R["moss"]
    mid = R["midori"]
    fol = R["foliage"]

    # Wet slimy sewer muck & flotsam shadow base (x=4..43, y=16..29)
    c.ellipse(24.0, 23.5, 20.0, 5.5, ink[0])
    c.ellipse(24.0, 22.8, 18.2, 4.6, mid[0])
    c.ellipse(23.5, 22.5, 15.5, 3.6, mos[1])

    # --- 1) Lower Layer Criss-Crossed Wet Driftwood Planks & Branches ---
    # Long waterlogged timber plank jutting bottom-left to upper-right (7,24 -> 40,12)
    c.poly([(6, 23), (39, 10), (41, 14), (8, 27)], dwd[0])
    c.poly([(7, 23), (39, 11), (40, 13), (8, 26)], wod[3])
    c.line(7, 23, 39, 11, ced[4])
    # Crossed gnarled driftwood log running upper-left to bottom-right (8,11 -> 38,26)
    c.poly([(7, 11), (10, 9), (39, 24), (36, 27)], dwd[0])
    c.poly([(8, 11), (10, 10), (38, 24), (36, 26)], flw[2])
    c.line(9, 10, 38, 24, flw[4])
    # Forked branch twig jutting left (x=4..12, y=14..18)
    c.line(13, 16, 4, 15, dwd[0])
    c.line(13, 15, 5, 14, ced[4])

    # --- 2) Bent Rusted Iron Drain Grating Panel Wedged Diagonally in Center-Right (x=18..35, y=8..21) ---
    grate_pts = [(20, 8), (34, 10), (32, 21), (18, 19)]
    c.poly(grate_pts, kur[0])
    c.poly([(21, 9), (33, 11), (31, 20), (19, 18)], cha[3])
    c.line(20, 9, 33, 11, ibu[5])  # sunlit top steel rim of grate
    # Crisp dark square drainage slots punched across the angled iron grate!
    for gx in range(21, 32, 3):
        for gy in range(11, 19, 3):
            c.rect(gx, gy, gx + 1, gy + 1, ink[0])
            c.px(gx, gy - 1, aka[4])

    # --- 3) Crushed Rusted Tin Cans, Blue Plastic Jug & Green Glass Bottle Caught in Debris ---
    # Crushed rusted red/orange tin can on front-left (x=13..18, y=20..25)
    c.rect(13, 20, 18, 25, kur[0])
    c.rect(14, 21, 17, 24, red[2])
    c.hline(14, 16, 21, red[4])
    c.px(17, 22, ibu[6])  # open tin lid glint

    # Dented blue plastic chemical jug on back-left (x=13..18, y=10..15)
    c.rect(13, 10, 18, 15, blu[0])
    c.rect(14, 11, 17, 14, blu[3])
    c.px(14, 11, blu[5])

    # Broken green glass bottle sticking out front-center (x=23..29, y=21..26)
    c.rect(23, 22, 28, 26, fol[0])
    c.rect(24, 23, 27, 25, grn[3])
    c.px(24, 23, grn[5])
    c.px(28, 24, grn[4])  # bottle neck

    # Rusted soup can on right (x=35..39, y=18..22)
    c.rect(35, 18, 39, 22, kur[0])
    c.rect(36, 19, 38, 21, aka[4])
    c.px(36, 19, aka[6])

    # Tangled wet green sewer algae strands draped over logs & grating
    for ax, ay in ((16, 17), (17, 18), (25, 18), (26, 19), (27, 20), (31, 22), (11, 22)):
        c.px(ax, ay, mos[3])
        c.px(ax, ay + 1, grn[2])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-sew-pdl — 48x32px (3x2, Class D, decal=True)
# 탁한 하수 웅덩이 바닥 — Murky green-brown standing sewer water puddle decal.
# ---------------------------------------------------------------------------
def make_sew_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    soi = R["soil"]
    cha = R["cha"]
    mos = R["moss"]
    mid = R["midori"]
    grn = R["green"]
    fol = R["foliage"]

    # Flat walkable decal: Organic multi-lobed murky green-brown standing sewage puddle
    lobes = [
        (24.0, 16.0, 16.5, 9.2),
        (12.0, 15.0, 8.5, 5.8),
        (35.5, 17.5, 9.2, 5.8),
        (20.0, 21.5, 8.5, 4.2),
    ]

    def field(x: int, y: int) -> float:
        best = 0.0
        for cx, cy, rx, ry in lobes:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 < 1.32:
                best = max(best, 1.32 - d2)
        return best

    for y in range(3, 29):
        for x in range(3, 45):
            f = field(x, y)
            if f <= 0.0:
                continue
            if f < 0.20:
                # Damp stained sewer concrete & brownish-olive silt ring
                c.px(x, y, soi[1] if (x + y) % 3 == 0 else stn[1])
            elif f < 0.35:
                # Slimy brownish-olive scum shoreline
                c.px(x, y, cha[1] if y < 14 else mos[1])
            elif f < 0.72:
                # Murky green-brown standing sewage body
                c.px(x, y, mid[1] if (x // 2 + y) % 4 != 0 else cha[2])
            else:
                # Deeper murky olive-green center
                c.px(x, y, mid[2] if y >= 15 else fol[1])

    # Floating brownish-green scum ribbons & oily sewer surface reflections
    c.hline(14, 21, 13, mid[4])
    c.hline(16, 23, 14, mos[3])
    c.hline(27, 33, 16, cha[3])  # brown sludge swirl
    c.hline(28, 35, 17, mid[3])
    c.hline(18, 25, 20, grn[2])

    # Subtle sewer gas bubbles & pale green scum glints on surface
    for bx, by, bcol in ((15, 13, grn[4]), (22, 16, mid[5]), (31, 15, grn[3]), (36, 18, mid[4]), (19, 20, grn[4])):
        c.px(bx, by, bcol)
        c.px(bx + 1, by + 1, fol[0])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 5x2 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-sew-pip", 4, 3, "Class A", make_sew_pip),
    ("wl-w02-sew-gat", 4, 3, "Class A", make_sew_gat),
    ("wl-w02-sew-cat", 4, 2, "Class B", make_sew_cat),
    ("wl-w02-sew-tox", 3, 2, "Class C", make_sew_tox),
    ("wl-w02-sew-pmp", 3, 3, "Class A", make_sew_pmp),
    ("wl-w02-sew-lad", 2, 3, "Class A", make_sew_lad),
    ("wl-w02-sew-fng", 2, 2, "Class C", make_sew_fng),
    ("wl-w02-sew-whl", 2, 3, "Class A", make_sew_whl),
    ("wl-w02-sew-deb", 3, 2, "Class C", make_sew_deb),
    ("wl-w02-sew-pdl", 3, 2, "Class D (decal)", make_sew_pdl),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b08 Rusted Sewer & Underground Drainage Tunnels (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(66, 76, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 53, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 53, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 173, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify_sprite: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) sha={rep.pixel_sha256[:12]}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
