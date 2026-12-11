#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b10.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b10
Title: 폐기된 놀이공원·유원지 잔해 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for p_cand in (HARNESS_ROOT, HARNESS_ROOT / "src"):
    if p_cand.exists() and str(p_cand) not in sys.path:
        sys.path.insert(0, str(p_cand))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[k])), int(round(xs[k + 1])), y, col)

    def outline_opaque(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    if (
                        (x > 0 and snap[y, x - 1] == 255)
                        or (x + 1 < self.w and snap[y, x + 1] == 255)
                        or (y > 0 and snap[y - 1, x] == 255)
                        or (y + 1 < self.h and snap[y + 1, x] == 255)
                    ):
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w02-prk-hrs — 32x48px (2x3, Class A)
# 녹슨 회전목마 목마 기둥 — Chipped painted carousel horse skewered on a bent brass pole.
# ---------------------------------------------------------------------------
def make_prk_hrs() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wod = R["wood"]
    crm = R["cream"]
    cha = R["cha"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]

    # Circular broken carousel platform base disk (x=6..25, y=40..45)
    c.ellipse(15.5, 43, 9.5, 2.6, wod[2])
    c.ellipse(15.5, 42, 9.2, 2.2, wod[4])
    c.ellipse(15.5, 41.6, 5.0, 1.3, cha[5])

    # Bent spiral brass pole rising from base through horse torso to top (kinked left above y=18)
    for y in range(3, 42):
        bx = 16 if y >= 19 else 16 - (19 - y) // 4
        twist = cha[7] if (y % 3 == 0) else cha[5]
        c.px(bx, y, twist)
        c.px(bx + 1, y, cha[3])
    c.rect(11, 2, 14, 4, cha[6])  # top brass finial

    # Carved Carousel Horse Body in 3/4 leaping pose (facing left, x=4..27, y=12..36)
    # Torso barrel
    c.ellipse(16.5, 24, 7.5, 4.2, crm[4])
    c.ellipse(16.0, 23, 6.8, 3.0, crm[5])
    # Arched neck & sculpted head on left (x=5..13, y=13..24)
    c.poly([(11, 24), (7, 17), (10, 13), (14, 19)], crm[5])
    c.poly([(5, 18), (9, 13), (12, 16), (7, 20)], crm[5])
    c.px(9, 12, crm[6])  # ear
    c.px(10, 12, crm[4])
    c.px(8, 16, ink[0])  # hollow painted eye
    # Sculpted golden-tan mane & flowing chipped tail on right
    for my in range(14, 21):
        c.px(11 + (my - 14) // 2, my, yel[4])
        c.px(12 + (my - 14) // 2, my, cha[5])
    c.poly([(23, 22), (27, 24), (26, 31), (24, 29)], yel[3])
    c.line(24, 23, 26, 28, yel[5])

    # Tucked prancing front legs & extended hind legs (with dark hooves)
    c.line(10, 26, 6, 30, crm[4])
    c.line(6, 30, 8, 34, crm[3])
    c.px(8, 34, wod[1])
    c.line(12, 27, 9, 32, crm[2])
    c.px(9, 33, wod[1])

    c.line(21, 26, 24, 32, crm[3])
    c.line(24, 32, 23, 36, crm[2])
    c.px(23, 36, wod[1])
    c.line(19, 27, 20, 34, crm[2])
    c.px(20, 35, wod[1])

    # Faded carnival pink-and-crimson saddle blanket, gold trim & bridle strap
    c.rect(13, 20, 19, 25, pnk[3])
    c.hline(13, 19, 20, pnk[4])
    c.frame(13, 20, 19, 25, cha[6])
    c.line(6, 18, 11, 16, red[3])

    # Chipped paint flakes revealing raw brown wood underneath
    c.rect(19, 23, 21, 24, wod[3])
    c.px(11, 23, wod[3])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-prk-tik — 48x48px (3x3, Class A)
# 기울어진 매표소 부스 — Faded striped amusement park ticket booth with cracked window.
# ---------------------------------------------------------------------------
def make_prk_tik() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wod = R["wood"]
    crm = R["cream"]
    red = R["red"]
    rft = R["rooftile"]
    til = R["tile"]
    gls = R["glass"]
    cha = R["cha"]
    yel = R["yellow"]

    # Ground shadow & wooden deck plinth (x=6..41, y=41..45)
    c.rect(6, 43, 42, 45, ink[1])
    c.rect(7, 41, 40, 44, wod[2])
    c.hline(7, 40, 41, wod[4])

    # Pitched Carnival Striped Roof Canopy (3/4 hipped/pyramidal awning, x=4..43, y=4..17)
    for y in range(5, 16):
        t = (y - 5) / 10.0
        half = int(round(6 + t * 13))
        x0 = 23 - half
        x1 = 24 + half
        for x in range(x0, x1 + 1):
            stripe = ((x - 23) // 3) % 2 == 0
            if stripe:
                col = rft[4] if x < 24 else rft[3]
            else:
                col = crm[5] if x < 24 else crm[3]
            c.px(x, y, col)
    # Top finial spire
    c.rect(23, 2, 24, 5, cha[6])
    # Scalloped carnival valance fringe along awning front lip (y=15..17)
    for x in range(5, 43):
        is_red = ((x - 5) // 3) % 2 == 0
        col = red[3] if is_red else crm[4]
        c.px(x, 16, col)
        if (x % 3) != 2:
            c.px(x, 17, col)

    # Booth Cabin Walls (slightly leaning 1px right toward top, x=8..39, y=18..41)
    # Left 3/4 side wall (x=8..12) + Front wall (x=13..39)
    c.rect(8, 18, 12, 41, crm[3])
    c.rect(13, 18, 39, 41, crm[2])

    # Lower Carnival Striped Wainscot (y=31..41) with peeling paint & wood rot
    for x in range(8, 40):
        in_side = x <= 12
        is_stripe = ((x - 8) // 3) % 2 == 0
        for y in range(32, 41):
            if is_stripe:
                col = til[4] if in_side else til[3]
            else:
                col = crm[4] if in_side else crm[3]
            c.px(x, y, col)
    c.rect(16, 36, 19, 39, wod[2])  # peeled paint exposing wood
    c.rect(32, 34, 35, 38, cha[3])

    # Upper Ticket Window & Brass Speak-Grille + Jutting 3/4 Counter Ledge
    c.rect(15, 19, 36, 29, ink[0])
    c.rect(16, 20, 35, 28, gls[1])
    # Cracked glass shards & circular brass speak-grille with ticket slot
    c.line(16, 20, 22, 25, gls[5])
    c.line(22, 25, 20, 28, gls[4])
    c.line(31, 20, 35, 24, gls[4])
    c.ellipse(26, 24, 2.5, 2.5, cha[5])
    c.px(26, 24, ink[0])
    c.rect(24, 27, 28, 28, ink[0])

    # Jutting 3/4 wooden ticket shelf (x=13..38, y=29..31) with stray yellow ticket stub
    c.rect(13, 29, 38, 31, wod[4])
    c.hline(13, 38, 29, R["cedar"][5])
    c.rect(19, 29, 21, 30, yel[5])

    # Faded "TICKETS" header placard under awning
    c.rect(17, 18, 34, 19, yel[4])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-prk-bmp — 48x32px (3x2, Class B)
# 방치된 범퍼카 잔해 — Rusted bumper car with cracked rubber rim and bent trolley mast.
# ---------------------------------------------------------------------------
def make_prk_bmp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    tel = R["teal"]
    crm = R["cream"]
    cha = R["cha"]
    stl = R["steel"]
    yel = R["yellow"]
    rft = R["rooftile"]

    # Ground shadow
    c.ellipse(23.5, 26, 19.5, 4.0, ink[1])

    # Thick Oversized Cracked Rubber Bumper Skirt around base (x=4..42, y=18..28)
    c.ellipse(23, 23, 19.0, 5.2, kur[1])
    c.ellipse(23, 22, 18.5, 4.5, kur[3])
    c.ellipse(23, 23.5, 18.0, 3.8, kur[2])
    # Missing rubber chunks & dusty scuffs on bumper ring
    c.rect(13, 25, 15, 27, asp[3])
    c.rect(31, 24, 33, 26, ink[0])

    # Retro Rounded Fiberglass Bumper-Car Body in 3/4 view (x=7..39, y=11..23)
    c.ellipse(23, 18, 16.0, 5.8, tel[3])
    c.ellipse(21, 16.5, 14.5, 4.8, tel[4])
    # Cream racing stripe across nose & side
    c.hline(9, 20, 18, crm[5])
    c.hline(10, 22, 19, crm[3])
    # Heavy oxidized rust patches eating into fiberglass/sheet-metal hood
    c.rect(12, 15, 16, 17, cha[4])
    c.px(13, 15, cha[6])
    c.rect(28, 19, 33, 21, cha[3])

    # Chrome nose grille & single round Cyclops headlight on front-left nose (x=7..12, y=15..21)
    c.rect(8, 18, 11, 21, stl[4])
    c.ellipse(10, 15, 2.2, 2.2, stl[5])
    c.px(9, 15, yel[5])

    # Open Cockpit Tub (x=19..33, y=12..18) with cracked red vinyl seatback & steering wheel
    c.ellipse(26, 15.5, 7.0, 3.2, kur[0])
    # Cracked burgundy seat backrest on right of cockpit
    c.poly([(28, 11), (33, 12), (33, 17), (28, 17)], rft[3])
    c.hline(29, 32, 11, rft[5])
    # Angled steering column & wheel on left of cockpit
    c.line(19, 16, 22, 13, stl[4])
    c.ellipse(22, 12.5, 2.2, 1.4, kur[3])

    # Bent Spring-Loaded Power Trolley Mast rising from rear tail (x=35..42, y=2..15)
    c.rect(35, 13, 37, 16, cha[4])  # spring base
    c.line(36, 13, 38, 6, stl[4])
    c.line(38, 6, 42, 3, stl[5])    # kinked upper rod
    c.rect(41, 2, 43, 4, cha[6])    # brass ceiling collector shoe

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-prk-crt — 48x48px (3x3, Class A)
# 부서진 팝콘·솜사탕 수레 — Weathered wheeled snack cart with shattered glass canopy.
# ---------------------------------------------------------------------------
def make_prk_crt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    aka = R["aka"]
    red = R["red"]
    crm = R["cream"]
    cha = R["cha"]
    gls = R["glass"]
    pnk = R["pink"]
    yel = R["yellow"]
    stl = R["steel"]
    wod = R["wood"]

    # Ground shadow
    c.rect(6, 42, 42, 45, ink[1])

    # Striped Metal Canopy Roof (3/4 top deck y=5..10 + scalloped red/cream trim y=11..13)
    c.poly([(9, 5), (35, 5), (38, 10), (6, 10)], red[3])
    for sx in range(9, 36, 4):
        c.rect(sx, 6, sx + 1, 10, crm[5])
    c.hline(9, 35, 5, crm[5])
    for x in range(6, 39):
        col = red[4] if ((x // 2) % 2 == 0) else crm[4]
        c.px(x, 11, col)
        if x % 2 == 0:
            c.px(x, 12, col)

    # Shattered Glass Display Enclosure (x=7..37, y=13..25) with 4 brass corner posts
    c.rect(8, 13, 36, 25, gls[0])  # dark interior shadow
    for px_c in (7, 13, 36):
        c.vline(px_c, 13, 25, cha[6])
        c.vline(px_c + 1, 13, 25, cha[4])

    # Rusted popcorn kettle & faded pink cotton-candy puff remnant inside glass box
    c.rect(17, 14, 22, 19, stl[4])
    c.hline(17, 22, 14, red[4])
    c.vline(19, 13, 14, stl[3])
    # Stale spilled popcorn heap on inner deck
    c.ellipse(19, 23.5, 4.0, 1.5, yel[4])
    c.px(18, 23, yel[5])
    # Dusty pink cotton-candy cone stand on right of case
    c.ellipse(29, 19, 3.0, 2.4, pnk[3])
    c.px(28, 18, pnk[4])
    c.vline(29, 21, 24, crm[4])

    # Jagged broken glass shards remaining around display frame perimeter
    c.poly([(15, 13), (21, 13), (17, 18), (15, 21)], gls[4])
    c.line(15, 14, 19, 17, gls[6])
    c.poly([(31, 25), (35, 19), (35, 25)], gls[3])
    c.poly([(9, 13), (12, 13), (10, 19)], gls[4])

    # Lower Painted Wooden Cart Box (3/4 left face x=7..12 + front face x=13..37, y=26..38)
    c.rect(6, 25, 38, 26, cha[5])  # brass counter trim
    c.rect(7, 27, 12, 38, aka[5])
    c.rect(13, 27, 37, 38, aka[4])
    # Cream decorative inset panel on front with chipped rust corners
    c.rect(16, 29, 33, 35, crm[4])
    c.frame(16, 29, 33, 35, cha[5])
    c.rect(28, 33, 32, 36, cha[3])

    # Brass push-bar handle on right + iron drop-stand leg (x=37..43, y=24..43)
    c.hline(38, 42, 25, cha[6])
    c.vline(42, 25, 29, cha[5])
    c.hline(38, 42, 29, cha[3])
    c.vline(34, 38, 43, stl[3])
    c.hline(32, 36, 43, stl[4])

    # Large Spoked Carnival Wagon Wheel in foreground left (cx=15, cy=39, r=6)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        c.line(15, 39, int(round(15 + 5 * math.cos(rad))), int(round(39 + 5 * math.sin(rad))), cha[4])
    for a in range(0, 360, 10):
        rad = math.radians(a)
        rx = int(round(15 + 5.6 * math.cos(rad)))
        ry = int(round(39 + 5.6 * math.sin(rad)))
        c.px(rx, ry, cha[6] if ry < 39 else wod[2])
    c.ellipse(15, 39, 1.8, 1.8, stl[5])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-prk-cln — 32x48px (2x3, Class A)
# 빛바랜 광대 안내 표지판 — Peeling painted wooden carnival directional sign post.
# ---------------------------------------------------------------------------
def make_prk_cln() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wod = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    red = R["red"]
    tel = R["teal"]
    pnk = R["pink"]
    yel = R["yellow"]
    mos = R["moss"]

    # Cracked concrete collar & weeds at base (x=9..22, y=40..45)
    c.rect(8, 43, 23, 45, ink[1])
    c.rect(10, 40, 21, 44, R["concrete"][3])
    c.hline(10, 21, 40, R["concrete"][4])
    c.px(9, 42, mos[3])
    c.px(10, 41, mos[4])
    c.px(21, 42, mos[3])

    # Weathered Wooden Sign Post (x=14..17, y=16..41)
    c.rect(14, 16, 17, 41, wod[3])
    c.vline(14, 16, 41, ced[4])
    c.vline(17, 16, 41, wod[1])

    # Top Cut-Out Wooden Clown Head Signboard (x=7..24, y=3..17)
    # Faded teal side hair puffs + ruffled collar
    c.ellipse(9, 10, 2.8, 3.2, tel[3])
    c.px(8, 8, tel[4])
    c.ellipse(22, 10, 2.8, 3.2, tel[2])
    c.ellipse(15.5, 16, 6.5, 2.0, tel[4])
    # Pointed carnival hat on top
    c.poly([(12, 6), (15, 2), (19, 6)], pnk[3])
    c.px(15, 2, yel[5])
    # Peeling white-painted wooden clown face
    c.ellipse(15.5, 10.5, 5.2, 5.0, crm[4])
    c.ellipse(14.8, 9.5, 4.0, 3.8, crm[5])
    # Peeled paint patch showing dark wood grain on cheek
    c.rect(17, 8, 19, 10, wod[3])
    # Hollow dark eyes, chipped red bulb nose, eerie crooked painted grin
    c.px(13, 9, ink[0])
    c.px(18, 9, ink[0])
    c.rect(15, 10, 16, 11, red[4])
    c.hline(13, 18, 13, red[3])
    c.px(12, 12, red[3])
    c.px(19, 12, red[3])

    # Upper Crooked Arrow Plank pointing Right (x=6..26, y=20..26, faded yellow)
    c.poly([(6, 21), (22, 20), (26, 23), (22, 26), (6, 26)], yel[4])
    c.hline(6, 21, 20, yel[5])
    for lx in (9, 12, 15, 18):
        c.rect(lx, 22, lx + 1, 24, red[3])
    c.rect(7, 24, 9, 25, wod[3])  # chipped corner

    # Lower Crooked Arrow Plank pointing Left (x=5..25, y=29..35, faded carnival pink)
    c.poly([(9, 29), (25, 30), (25, 35), (9, 35), (5, 32)], pnk[3])
    c.hline(9, 24, 29, pnk[4])
    for lx in (11, 14, 17, 20):
        c.rect(lx, 31, lx + 1, 33, crm[5])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-prk-rll — 64x48px (4x3, Class A)
# 끊어진 롤러코스터 레일 — Twisted rusted tubular steel roller-coaster track section.
# ---------------------------------------------------------------------------
def make_prk_rll() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    con = R["concrete"]
    til = R["tile"]
    stl = R["steel"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]

    # Ground shadows under two support stanchions & snapped right rubble
    c.rect(7, 42, 57, 45, ink[1])

    # Two Concrete Footers & Rusted Blue-Gray Tubular Support Columns (x=11..16 & x=36..41)
    for col_x, top_y in ((11, 18), (36, 24)):
        # Concrete pier base
        c.rect(col_x - 2, 39, col_x + 6, 44, con[3])
        c.hline(col_x - 2, col_x + 6, 39, con[5])
        c.rect(col_x - 2, 42, col_x + 6, 44, con[1])
        # Tubular steel column
        c.rect(col_x, top_y, col_x + 4, 39, til[2])
        c.vline(col_x + 1, top_y, 39, til[4])
        c.vline(col_x + 2, top_y, 39, til[3])
        c.rect(col_x + 1, top_y + 7, col_x + 3, top_y + 10, cha[3])

    # Diagonal sway brace between columns
    c.line(15, 36, 36, 27, til[3])
    c.line(15, 37, 36, 28, cha[2])

    # Roller-Coaster Box/Tri-Tube Spine & Twin Running Rails arching & snapping on right!
    def track_ys(x: int) -> tuple[int, int, int]:
        # Returns (back_rail_y, front_rail_y, lower_spine_y)
        t = (x - 4) / 50.0
        arch = int(round(8 + 14 * (t ** 1.35) - 3 * math.sin(t * 3.14)))
        return arch, arch + 5, arch + 10

    # Triangular cross-ties connecting back rail, front rail, and lower spine every 5px
    for tx in range(6, 53, 5):
        yb, yf, ys = track_ys(tx)
        c.line(tx, yb, tx - 1, ys, stl[3])
        c.line(tx, yf, tx - 1, ys, cha[4])
        c.line(tx, yb, tx, yf, stl[4])

    # Lower thick steel spine tube (x=4..52)
    for x in range(4, 53):
        _, _, ys = track_ys(x)
        c.px(x, ys - 1, til[5])
        c.px(x, ys, til[3])
        c.px(x, ys + 1, cha[2])

    # Back tubular running rail & Front tubular running rail (faded carnival red flaking to rust!)
    for x in range(4, 55):
        yb, yf, _ = track_ys(x)
        rust_spot = (x % 7 in (0, 1))
        # Back rail
        c.px(x, yb - 1, cha[5] if rust_spot else aka[6])
        c.px(x, yb, cha[3] if rust_spot else red[3])
        # Front rail
        c.px(x, yf - 1, cha[6] if rust_spot else aka[6])
        c.px(x, yf, cha[4] if rust_spot else red[4])
        c.px(x, yf + 1, aka[2])

    # Violently twisted, snapped rail ends jutting out on the right (x=53..60) + fallen debris below
    yb_e, yf_e, ys_e = track_ys(53)
    c.line(53, yb_e, 59, yb_e - 3, cha[5])
    c.line(53, yb_e + 1, 59, yb_e - 2, red[3])
    c.line(54, yf_e, 60, yf_e + 3, cha[4])
    c.line(52, ys_e, 57, ys_e + 4, til[3])

    # Fallen broken rail chunk & concrete rubble on ground at bottom-right (x=46..59, y=38..44)
    c.poly([(47, 40), (55, 38), (59, 41), (57, 44), (46, 44)], con[3])
    c.line(48, 42, 57, 40, red[3])
    c.line(48, 41, 57, 39, cha[5])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-prk-arc — 32x48px (2x3, Class A)
# 고장난 오락실 게임기 — Smashed retro arcade cabinet with dangling joystick and dust.
# ---------------------------------------------------------------------------
def make_prk_arc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    tel = R["teal"]
    yel = R["yellow"]
    pnk = R["pink"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    stl = R["steel"]
    cha = R["cha"]

    # Base shadow
    c.rect(5, 43, 26, 45, ink[1])

    # Upright Arcade Cabinet Silhouette: Left 3/4 side cheek (x=6..9) + Front body (x=10..25)
    # 3/4 Top flat roof plane (y=4..8)
    c.poly([(8, 4), (24, 4), (25, 8), (6, 8)], kur[4])
    c.hline(8, 24, 4, kur[5])

    # Left wooden/laminate side panel with retro faded teal-and-yellow lightning stripe art
    c.rect(6, 8, 9, 43, kur[2])
    c.vline(6, 8, 43, kur[4])
    c.vline(7, 15, 36, tel[3])
    c.vline(8, 20, 38, yel[4])

    # Overhanging Marquee Header Box (x=10..25, y=8..12)
    c.rect(10, 8, 25, 12, yel[4])
    c.hline(11, 24, 9, yel[5])
    for mx in (12, 15, 18, 21):
        c.rect(mx, 10, mx + 1, 11, pnk[3])

    # Recessed CRT Monitor Bezel & Smashed Picture Tube (x=10..25, y=13..24)
    c.rect(10, 13, 25, 24, kur[1])
    c.rect(12, 14, 23, 23, kur[0])
    # Jagged cyan glass shards around smashed CRT hole + exposed copper yoke in center
    c.poly([(12, 14), (17, 14), (14, 18), (12, 20)], gls[3])
    c.line(12, 14, 15, 17, gls[5])
    c.poly([(20, 23), (23, 18), (23, 23)], gls[3])
    c.px(18, 19, cha[5])  # exposed copper coil inside broken CRT

    # Jutting 3/4 Control Panel Deck (x=9..26, y=24..28)
    c.rect(9, 24, 26, 27, kur[4])
    c.hline(9, 26, 24, stl[5])
    c.px(19, 25, red[4])
    c.px(21, 26, blu[4])
    c.px(23, 25, yel[5])

    # Lower Front Cabinet & Pried-Open Rusted Coin Door (x=10..25, y=28..43)
    c.rect(10, 28, 25, 43, kur[2])
    c.rect(14, 32, 21, 41, kur[0])  # dark open coin box cavity
    c.rect(20, 32, 23, 41, cha[3])  # bent rusty coin door swung open to right
    c.px(17, 35, red[3])            # dead coin-reject button

    # Broken Red-Ball Joystick dangling down front on tangled wires (x=12..14, y=26..35)
    c.px(13, 26, kur[0])
    c.vline(13, 27, 32, red[4])
    c.px(12, 30, yel[4])
    c.rect(12, 33, 14, 35, red[4])
    c.px(12, 33, red[5])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-prk-bnc — 48x32px (3x2, Class B)
# 잡초 자란 공원 벤치 — Warped wooden slat park bench with rusted iron armrests.
# ---------------------------------------------------------------------------
def make_prk_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    mid = R["midori"]
    cha = R["cha"]
    mos = R["moss"]
    fol = R["foliage"]
    lwn = R["lawn"]

    # Ground shadow & overgrown weeds underneath bench
    c.rect(5, 26, 42, 28, ink[1])
    for wx in (8, 14, 23, 31, 39):
        c.ellipse(wx, 26, 2.5, 1.8, mos[2])
        c.px(wx - 1, 24, fol[3])
        c.px(wx, 25, lwn[3])

    # Cast-iron side frames, back uprights, and scrolled armrests (left x=6..8, right x=39..41)
    for ix in (6, 39):
        c.rect(ix, 7, ix + 2, 27, kur[2])
        c.vline(ix, 7, 27, kur[4])
        # Rust corrosion on iron armrests & legs
        c.rect(ix - 1, 14, ix + 3, 16, cha[3])
        c.hline(ix - 1, ix + 2, 14, cha[5])
        c.px(ix + 1, 24, cha[4])

    # Center rusted iron spine brace
    c.vline(23, 8, 25, cha[2])

    # Three Warped Wooden Backrest Slats (y=8..9, y=11..12, y=14..15 — middle slat snapped!)
    for sy in (8, 14):
        for x in range(8, 40):
            warp = 1 if (18 <= x <= 29 and sy == 8) else 0
            col = mid[4] if (x % 7 < 3) else ced[4]  # peeling park-green paint over wood!
            c.px(x, sy + warp, col)
            c.px(x, sy + 1 + warp, wod[3])
    # Snapped middle backrest slat with jagged gap at x=21..26
    for x in range(8, 21):
        c.px(x, 11 + (x - 8) // 7, ced[4])
        c.px(x, 12 + (x - 8) // 7, wod[2])
    for x in range(26, 40):
        c.px(x, 12 - (x - 26) // 8, mid[3])
        c.px(x, 13 - (x - 26) // 8, wod[2])

    # Distinct 3/4 Horizontal Seat Plane (y=17..22)
    c.rect(6, 17, 41, 21, wod[3])
    for sy, col_hi in ((17, ced[5]), (19, mid[4]), (21, ced[4])):
        for x in range(7, 41):
            c.px(x, sy, mid[4] if ((x + sy) % 6 < 2) else col_hi)
    c.hline(6, 41, 22, wod[1])  # front seat thickness edge

    # Tall wasteland weed tuft growing right up through broken middle of bench!
    c.vline(24, 15, 25, fol[2])
    c.px(23, 14, lwn[4])
    c.px(25, 16, lwn[3])
    c.px(22, 17, mos[4])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-prk-trh — 32x32px (2x2, Class C)
# 찌그러진 공원 쓰레기통 — Overturned metal dome park trash can spilling rusty tins.
# ---------------------------------------------------------------------------
def make_prk_trh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    mid = R["midori"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]
    crm = R["cream"]
    yel = R["yellow"]
    kur = R["kuro"]

    # Ground shadow
    c.rect(3, 24, 28, 27, ink[1])

    # Detached Dome-Top Lid lying on ground at bottom-left (x=2..10, y=17..26)
    c.ellipse(6, 22, 3.8, 4.2, mid[3])
    c.ellipse(5.5, 21.5, 2.6, 3.0, mid[5])
    c.rect(6, 20, 8, 23, kur[1])  # swinging flap slot

    # Overturned Ribbed Park Trash Cylinder lying horizontally in 3/4 angle (x=6..22, y=9..23)
    for x in range(7, 22):
        dent = 1 if (12 <= x <= 16) else 0
        for y in range(9 + dent, 23):
            ny = (y - 16.0) / 6.5
            if ny < -0.45:
                col = mid[5]
            elif ny < 0.1:
                col = mid[4]
            elif ny < 0.55:
                col = mid[2]
            else:
                col = mid[1]
            if (y % 3 == 0) and x not in (7, 21):
                col = mid[6] if ny < 0 else mid[1]
            c.px(x, y, col)

    # Rust patch & rolled steel rim around open trash mouth on right (cx=21, cy=16)
    c.rect(12, 12, 16, 15, cha[4])
    c.ellipse(21, 16, 2.8, 6.8, stl[4])
    c.ellipse(21.3, 16, 2.0, 5.6, kur[0])  # dark hollow interior

    # Spilled Crushed Red Soda Tins, Rusty Cans & Paper Wrappers on right (x=20..29, y=17..27)
    # Red-and-white soda can
    c.rect(22, 18, 25, 20, red[4])
    c.px(23, 18, crm[5])
    # Rusted tin can
    c.rect(25, 22, 28, 24, cha[4])
    c.px(25, 22, stl[5])
    # Crumpled yellow food wrapper & extra tin inside mouth
    c.rect(20, 23, 22, 25, yel[4])
    c.px(21, 23, yel[5])
    c.rect(20, 15, 22, 17, cha[5])

    c.outline_opaque(ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-prk-til — 48x32px (3x2, Class D, decal=True)
# 빛바랜 광장 보도블록 — Faded cracked amusement plaza paving tile decal.
# ---------------------------------------------------------------------------
def make_prk_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    rft = R["rooftile"]
    crm = R["cream"]
    til = R["tile"]
    yel = R["yellow"]
    soil = R["soil"]
    mos = R["moss"]

    # Irregular weathered plaza island mask (organic torn tile layout, NO outer bounding rectangle!)
    tile_colors = [rft[4], crm[3], til[4], yel[3]]
    active_cells = {
        (1, 0), (2, 0), (3, 0),
        (0, 1), (1, 1), (2, 1), (3, 1), (4, 1),
        (0, 2), (1, 2), (2, 2), (3, 2), (4, 2),
        (1, 3), (2, 3), (4, 3),
    }

    # Each decorative carnival paver block is 8x6 px in 3/4 perspective
    ox, oy = 4, 4
    for gx, gy in active_cells:
        x0 = ox + gx * 8
        y0 = oy + gy * 6
        # Missing broken tile at (2, 2) exposes dusty wasteland soil!
        if (gx, gy) == (2, 2):
            c.rect(x0 + 1, y0 + 1, x0 + 6, y0 + 4, soil[2])
            c.px(x0 + 2, y0 + 2, soil[3])
            c.px(x0 + 5, y0 + 3, soil[1])
            continue

        base_col = tile_colors[(gx + gy) % 4]
        # Mortar joint border + chamfered pastel stone paver
        c.rect(x0, y0, x0 + 7, y0 + 5, pav[1])
        c.rect(x0 + 1, y0 + 1, x0 + 6, y0 + 4, base_col)
        # Subtle top-left bevel highlight
        c.hline(x0 + 1, x0 + 5, y0 + 1, crm[4] if base_col == crm[3] else base_col)
        c.px(x0 + 1, y0 + 1, crm[5])
        c.hline(x0 + 1, x0 + 6, y0 + 4, pav[2])

    # Jagged diagonal crack cutting across paving stones + tiny moss tufts in mortar seams
    c.line(13, 9, 25, 17, pav[0])
    c.line(25, 17, 34, 22, pav[0])
    for mx, my in ((12, 10), (20, 16), (35, 15), (28, 21), (13, 21)):
        c.px(mx, my, mos[3])
        c.px(mx + 1, my, mos[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-prk-hrs", 2, 3, "Class A", make_prk_hrs),
    ("wl-w02-prk-tik", 3, 3, "Class A", make_prk_tik),
    ("wl-w02-prk-bmp", 3, 2, "Class B", make_prk_bmp),
    ("wl-w02-prk-crt", 3, 3, "Class A", make_prk_crt),
    ("wl-w02-prk-cln", 2, 3, "Class A", make_prk_cln),
    ("wl-w02-prk-rll", 4, 3, "Class A", make_prk_rll),
    ("wl-w02-prk-arc", 2, 3, "Class A", make_prk_arc),
    ("wl-w02-prk-bnc", 3, 2, "Class B", make_prk_bnc),
    ("wl-w02-prk-trh", 2, 2, "Class C", make_prk_trh),
    ("wl-w02-prk-til", 3, 2, "Class D (decal)", make_prk_til),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, np.ndarray]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b10 Abandoned Amusement Park Ruins (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, buf) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.fromarray(buf, mode="RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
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
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, np.ndarray]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, canvas.buf))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
