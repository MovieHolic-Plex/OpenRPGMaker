#!/usr/bin/env python3
"""1-Pass pixel-art generator for Murim Wuxia batch mu03_b04.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b04
Title: 은거 고수 초가집·대나무 오두막·텃밭 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w03-hrm-tbl — 48x32px (3x2, Class A)
# 초가 마당 통나무 차탁·바둑판 — Rustic cut-log courtyard table with inlaid
# wooden Go board and black-white stone bowls.
# ---------------------------------------------------------------------------
def make_hrm_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    wht = R["white"]
    mos = R["moss"]
    mid = R["midori"]

    # Ground contact shadows for central table and left/right stump stools
    c.ellipse(6.5, 25.5, 5.2, 2.2, kur[0])
    c.ellipse(41.0, 25.5, 5.2, 2.2, kur[0])
    c.ellipse(23.5, 27.0, 13.5, 3.2, kur[0])

    # Helper for flanking cut-log stump stools (left & right)
    def draw_stump_stool(cx_s: int, top_y: int, bot_y: int) -> None:
        # Bark cylinder body
        for y in range(top_y + 2, bot_y + 1):
            for x in range(cx_s - 4, cx_s + 5):
                if x in (cx_s - 4, cx_s + 4) or y == bot_y:
                    c.px(x, y, dwd[0])
                elif x == cx_s - 3:
                    c.px(x, y, wod[3])
                elif x == cx_s - 2:
                    c.px(x, y, wod[4] if y % 3 != 0 else wod[2])
                elif x in (cx_s - 1, cx_s):
                    c.px(x, y, wod[2] if (x + y) % 2 == 0 else dwd[3])
                elif x in (cx_s + 1, cx_s + 2):
                    c.px(x, y, dwd[2])
                else:
                    c.px(x, y, dwd[1])
        # Root notch & base moss accent
        c.px(cx_s - 2, bot_y - 1, mos[2])
        c.px(cx_s - 1, bot_y - 1, mos[3])
        c.px(cx_s, bot_y, None)
        # 3/4 Elliptical cut-wood top face with growth ring
        c.ellipse(cx_s, top_y + 2, 4.4, 2.3, dwd[0])
        c.ellipse(cx_s, top_y + 2, 3.4, 1.5, cha[6])
        c.hline(cx_s - 2, cx_s + 1, top_y + 1, cha[7])
        c.px(cx_s, top_y + 2, cha[4])
        c.px(cx_s + 1, top_y + 2, cha[5])

    draw_stump_stool(6, 14, 25)
    draw_stump_stool(41, 14, 25)

    # --- Central Cut-Log Slab Table Legs (two thick split-trunk pedestals) ---
    for lx in (14, 29):
        c.rect(lx, 19, lx + 4, 27, dwd[0])
        for y in range(20, 27):
            c.px(lx + 1, y, wod[3])
            c.px(lx + 2, y, wod[2])
            c.px(lx + 3, y, dwd[2])
        c.px(lx + 1, 26, mos[2])

    # Cross-brace log bar under slab
    c.rect(18, 21, 29, 23, dwd[0])
    c.hline(19, 28, 22, wod[2])

    # --- Thick Live-Edge Log Slab Tabletop (x=11..36, y=5..21) ---
    # Live-edge organic contour
    for y in range(5, 22):
        trim = 0
        if y in (5, 21):
            trim = 3
        elif y in (6, 20):
            trim = 1
        x0, x1 = 11 + trim, 36 - trim
        c.hline(x0, x1, y, dwd[0])

    # Planed warm wood top plane (y=6..17)
    for y in range(6, 18):
        trim = 1 if y == 6 else 0
        x0, x1 = 12 + trim, 35 - trim
        for x in range(x0, x1 + 1):
            col = flw[4]
            if y == 6 or x == x0:
                col = flw[5]
            elif y >= 16:
                col = flw[3]
            elif (x + y * 3) % 7 == 0:
                col = ced[4]
            c.px(x, y, col)

    # Thick rugged bark front vertical face of slab (y=18..20)
    for y in range(18, 21):
        trim = 1 if y == 20 else 0
        for x in range(12 + trim, 36 - trim):
            if y == 18:
                c.px(x, y, cha[4] if x % 4 != 0 else wod[3])  # live-edge sapwood bevel
            elif y == 19:
                c.px(x, y, wod[2] if x % 3 != 0 else dwd[2])
            else:
                c.px(x, y, dwd[1] if x % 2 == 0 else dwd[2])

    # --- Inlaid Golden Wooden Go Board (바둑판, x=18..29, y=7..16) ---
    c.frame(18, 7, 29, 16, dwd[1])
    c.rect(19, 8, 28, 15, cha[6])
    # Top-left golden board highlight
    c.hline(19, 27, 8, cha[7])
    c.vline(19, 8, 14, cha[7])
    # Subtle grid lines on Go board
    for gx in (21, 23, 25, 27):
        c.vline(gx, 9, 14, cha[4])
    for gy in (10, 12, 14):
        c.hline(20, 27, gy, cha[4])
    # Front 1px raised board edge shadow
    c.hline(18, 29, 17, wod[2])

    # Mid-game black & white Go stones (흑백 바둑돌)
    black_stones = [(20, 9), (21, 10), (22, 10), (25, 13), (26, 12), (24, 13), (21, 13)]
    white_stones = [(25, 9), (26, 10), (24, 10), (22, 11), (26, 14), (20, 12)]
    for sx, sy in black_stones:
        c.px(sx, sy, kur[0])
    for sx, sy in white_stones:
        c.px(sx, sy, wht[6])

    # --- Two Round Wooden Go Stone Bowls (바둑통) + Celadon Teacup ---
    # Upper-left bowl (holding white stones, x=13..16, y=8..11)
    c.rect(13, 8, 16, 11, dwd[0])
    c.rect(14, 8, 15, 9, wht[5])
    c.px(14, 8, wht[6])
    c.hline(14, 15, 10, cha[3])

    # Lower-right bowl (holding black stones, x=31..34, y=12..15)
    c.rect(31, 12, 34, 15, dwd[0])
    c.rect(32, 12, 33, 13, kur[1])
    c.px(32, 12, kur[3])
    c.hline(32, 33, 14, cha[3])

    # Upper-right celadon hermit teacup (청자 찻잔, x=31..33, y=7..9)
    c.rect(31, 7, 33, 9, mid[1])
    c.px(32, 7, mid[6])
    c.px(31, 8, mid[5])
    c.px(32, 8, cha[5])  # warm steeped tea
    c.px(33, 8, mid[3])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-hrm-well — 32x48px (2x3, Class A)
# 대나무 두레박 소박한 시골 돌우물 — Mossy fieldstone hermit well with simple
# bamboo crossbeam and wooden bucket.
# ---------------------------------------------------------------------------
def make_hrm_well() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    lwn = R["lawn"]
    mid = R["midori"]
    gls = R["glass"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]

    # Ground shadow & damp mossy base stones
    c.ellipse(15.5, 42.5, 13.5, 4.2, kur[0])
    c.ellipse(15.5, 41.5, 12.2, 3.4, kur[1])

    # --- Cylindrical Fieldstone Well Curb Wall (y=29..43, x=4..27) ---
    for y in range(29, 44):
        half_w = 12
        if y >= 42:
            half_w = 10
        elif y == 41:
            half_w = 11
        x0, x1 = 16 - half_w, 15 + half_w
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 43:
                c.px(x, y, kur[0])
                continue
            # Course mortar horizontal lines at y=34, 38
            row_idx = 0 if y < 34 else (1 if y < 38 else 2)
            stagger = (row_idx % 2) * 3
            is_h_joint = y in (34, 38)
            is_v_joint = ((x + stagger) % 6 == 0)
            if is_h_joint or is_v_joint:
                # Mossy or dark mortar joint
                if (x + y) % 5 == 0 or y >= 39:
                    c.px(x, y, mos[1] if x > 18 else mos[2])
                else:
                    c.px(x, y, kur[1])
            else:
                # Directional cylinder shading across fieldstones
                rel = x - 15.5
                if rel < -5:
                    col = stn[4]
                elif rel < 0:
                    col = stn[5] if y in (30, 35, 39) else stn[4]
                elif rel < 5:
                    col = flg[3] if y % 2 == 0 else stn[3]
                else:
                    col = stn[2] if rel < 8 else stn[1]
                # Creeping moss patches on lower/left damp stones
                if y >= 39 and (x * 3 + y) % 4 == 0:
                    col = mos[3] if rel < 0 else mos[2]
                elif y in (35, 36) and x in (8, 9, 19, 20):
                    col = mos[3] if x < 15 else mos[2]
                c.px(x, y, col)

    # --- 3/4 Elliptical Fieldstone Well Rim & Deep Water Interior ---
    c.ellipse(15.5, 29.0, 12.0, 5.5, kur[0])
    c.ellipse(15.5, 29.0, 11.0, 4.6, stn[4])
    # Top-left bright stone rim stones & radial stone joints
    for angle_deg in range(0, 360, 12):
        rad = math.radians(angle_deg)
        rx_p = int(round(15.5 + math.cos(rad) * 9.6))
        ry_p = int(round(29.0 + math.sin(rad) * 4.0))
        if angle_deg % 48 == 0:
            c.px(rx_p, ry_p, kur[1])
        elif 135 <= angle_deg <= 285:
            c.px(rx_p, ry_p, stn[5])
        elif angle_deg < 90:
            c.px(rx_p, ry_p, stn[2])
    # Moss tufts along rim stones
    for mx, my in ((7, 27), (8, 27), (22, 31), (23, 31), (11, 32), (12, 32)):
        c.px(mx, my, mos[3])
    c.px(7, 26, lwn[3])

    # Inner well shaft shadow & deep spring water
    c.ellipse(15.5, 29.2, 7.8, 3.3, kur[0])
    c.ellipse(15.5, 29.5, 7.0, 2.7, gls[1])
    c.ellipse(15.0, 29.7, 5.2, 1.9, gls[2])
    c.hline(12, 16, 29, gls[4])
    c.hline(14, 18, 30, gls[3])
    c.px(13, 29, gls[5])

    # --- Bamboo Uprights (Left x=5..7, Right x=24..26, y=6..28) ---
    for bx, is_left in ((5, True), (24, False)):
        for y in range(6, 29):
            c.px(bx, y, mid[0])
            c.px(bx + 2, y, mid[0])
            if y in (10, 16, 22):
                # Crisp bamboo node rings
                c.px(bx + 1, y, mid[6] if is_left else mid[5])
                c.px(bx, y, mid[2])
            else:
                c.px(bx + 1, y, mid[5] if is_left else mid[4])
        # Hollow bamboo cut top
        c.hline(bx, bx + 2, 5, mid[1])
        c.px(bx + 1, 5, mid[6])

    # --- Horizontal Bamboo Crossbeam (y=7..9, x=2..29) ---
    c.rect(2, 7, 29, 9, mid[0])
    c.hline(3, 28, 7, mid[6])
    c.hline(3, 28, 8, mid[4])
    # Bamboo nodes on crossbeam
    for nx in (9, 15, 21):
        c.vline(nx, 7, 8, mid[2])
        c.px(nx + 1, 7, mid[7])

    # Hemp rope cross-lashings at post intersections
    for lx in (5, 24):
        c.rect(lx, 7, lx + 2, 9, cha[3])
        c.px(lx + 1, 7, cha[6])
        c.px(lx, 8, cha[5])
        c.px(lx + 2, 8, cha[4])

    # --- Central Wooden Pulley & Hemp Rope ---
    c.rect(14, 9, 17, 13, dwd[0])
    c.rect(15, 10, 16, 12, flw[3])
    c.px(15, 10, cha[6])
    # Vertical taut rope to bucket + secondary rope tied off to right bamboo post
    c.vline(15, 13, 17, cha[5])
    c.vline(16, 13, 17, dwd[1])
    c.line(17, 11, 24, 19, cha[4])
    # Rope coil wrapped on right post (y=19..21)
    c.rect(24, 19, 26, 21, cha[5])
    c.hline(24, 26, 20, cha[3])

    # --- Suspended Wooden Bucket (두레박, x=12..19, y=17..26) ---
    # Iron/wood bail handle
    c.hline(13, 18, 17, dwd[1])
    c.vline(12, 18, 19, dwd[1])
    c.vline(19, 18, 19, dwd[1])
    # Bucket wooden body
    c.rect(12, 19, 19, 26, dwd[0])
    for y in range(20, 26):
        c.px(13, y, cha[6])
        c.px(14, y, cha[5])
        c.px(15, y, cha[4])
        c.px(16, y, flw[2])
        c.px(17, y, flw[1])
        c.px(18, y, dwd[2])
    # Dark iron bucket hoops
    for hy in (21, 24):
        c.hline(13, 18, hy, kur[2])
        c.px(14, hy, kur[4])
    # Shimmering blue water inside bucket rim (y=19..20)
    c.hline(13, 18, 19, cha[6])
    c.hline(14, 17, 20, gls[4])
    c.px(14, 20, gls[6])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-hrm-fenc — 48x32px (3x2, Class A)
# 엮은 대나무 울타리·싸립문 구간 — Hand-tied weathered bamboo garden fence
# and rustic twig wicket gate.
# ---------------------------------------------------------------------------
def make_hrm_fenc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    mid = R["midori"]
    mos = R["moss"]
    lwn = R["lawn"]
    kur = R["kuro"]
    red = R["red"]

    # Ground contact shadow along fence line & gate posts
    c.hline(2, 45, 27, kur[0])
    c.hline(3, 17, 28, kur[0])
    c.hline(30, 44, 28, kur[0])
    for px0 in (3, 16, 31, 44):
        c.ellipse(px0, 27.5, 2.5, 1.5, kur[0])

    # Helper to draw woven split-bamboo wing between x0 and x1
    def draw_bamboo_wing(x0: int, x1: int) -> None:
        # Diagonal lattice weave of weathered golden & olive bamboo strips (y=10..25)
        for y in range(10, 26):
            for x in range(x0, x1 + 1):
                d1 = (x + y) % 4
                d2 = (x - y) % 4
                if d1 == 0 and d2 == 0:
                    c.px(x, y, dwd[0])
                    c.px(x, y - 1 if y > 10 else y, cha[6])
                elif d1 == 0:
                    col = cha[6] if y < 17 else cha[5]
                    c.px(x, y, col)
                    if x + 1 <= x1:
                        c.px(x + 1, y, dwd[1])
                elif d2 == 0:
                    col = mid[5] if y < 17 else mid[4]
                    c.px(x, y, col)
                    if x - 1 >= x0:
                        c.px(x - 1, y, mid[1])

        # Upper & Lower Horizontal Split-Bamboo Binding Rails (y=11..12 and y=22..23)
        for ry in (11, 22):
            c.rect(x0 - 1, ry, x1 + 1, ry + 2, mid[0])
            c.hline(x0, x1, ry, mid[6])
            c.hline(x0, x1, ry + 1, mid[4])
            # Black hemp twine knots every 4px
            for kx in range(x0 + 1, x1, 4):
                c.px(kx, ry, dwd[0])
                c.px(kx, ry + 1, kur[1])
                c.px(kx + 1, ry, cha[5])

    draw_bamboo_wing(5, 14)
    draw_bamboo_wing(33, 42)

    # --- Center Rustic Twig Wicket Gate (싸립문, x=18..29, y=10..26) ---
    # Timber outer gate stile & rails
    c.rect(18, 11, 19, 25, dwd[0])
    c.vline(18, 12, 24, flw[3])
    c.rect(28, 11, 29, 25, dwd[0])
    c.vline(28, 12, 24, flw[3])
    # Top & bottom rustic gate crossbars
    for gy in (13, 22):
        c.rect(18, gy, 29, gy + 2, dwd[0])
        c.hline(19, 28, gy + 1, flw[4] if gy == 13 else flw[3])

    # Vertical woven brushwood/birch twigs (싸리나무 가지, x=20..27, y=10..25)
    for tx in range(20, 28):
        top_t = 10 + (tx % 2)
        for ty in range(top_t, 26):
            if ty in (14, 23):
                # Hemp binding over crossbar
                c.px(tx, ty, cha[6] if tx % 2 == 0 else dwd[1])
            elif tx % 2 == 0:
                c.px(tx, ty, ced[4] if ty < 18 else ced[3])
            else:
                c.px(tx, ty, wod[2] if ty % 3 != 0 else dwd[1])
        c.px(tx, top_t - 1, dwd[0])

    # Diagonal rustic wood brace across wicket gate
    c.line(19, 22, 28, 14, dwd[0])
    c.line(19, 21, 27, 14, cha[5])

    # Hemp hinge loops on left gatepost & wooden latch + red knot charm on right
    for hy in (14, 22):
        c.rect(17, hy, 18, hy + 1, cha[5])
    c.rect(29, 17, 31, 18, cha[6])  # wooden latch bar
    c.px(29, 19, red[3])  # tiny crimson braided pull-cord
    c.px(29, 20, red[4])

    # --- Four Sturdy Upright Bamboo/Log Posts (x=2..4, 15..17, 30..32, 43..45) ---
    post_specs = [
        (2, 7, 27, False),   # Left end bamboo bundle post
        (15, 5, 28, True),   # Left main timber/bamboo gatepost
        (30, 5, 28, True),   # Right main timber/bamboo gatepost
        (43, 7, 27, False),  # Right end bamboo bundle post
    ]
    for px0, py0, py1, is_gatepost in post_specs:
        c.rect(px0, py0, px0 + 2, py1, dwd[0] if is_gatepost else mid[0])
        # 3/4 cut top cap
        c.px(px0 + 1, py0, cha[7] if is_gatepost else mid[7])
        c.hline(px0, px0 + 2, py0 + 1, cha[5] if is_gatepost else mid[5])
        for y in range(py0 + 2, py1):
            if is_gatepost:
                c.px(px0 + 1, y, flw[4] if y < 16 else flw[3])
                if y in (11, 22):
                    c.hline(px0, px0 + 2, y, cha[5])
            else:
                if y in (12, 18, 24):
                    c.px(px0 + 1, y, mid[6])
                else:
                    c.px(px0 + 1, y, mid[5] if y < 18 else mid[4])

    # Small tufts of mountain moss & grass at post bases
    for gx in (2, 5, 14, 16, 31, 33, 42, 45):
        c.px(gx, 26, mos[2])
        c.px(gx, 25, lwn[3] if gx % 2 == 0 else mos[4])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-hrm-herb — 48x32px (3x2, Class B)
# 은거 고수 영초·인삼 가꾸는 밭두둑 — Neat tilled mountain herb garden
# sprouting vibrant red-berried ginseng plants.
# ---------------------------------------------------------------------------
def make_hrm_herb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    sol = R["soil"]
    ear = R["earth"]
    stn = R["stone"]
    mos = R["moss"]
    grn = R["green"]
    fol = R["foliage"]
    lwn = R["lawn"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    dwd = R["darkwood"]

    # Ground base contact rim
    c.rect(3, 6, 44, 28, sol[0])
    c.px(3, 6, None)
    c.px(44, 6, None)
    c.px(3, 28, None)
    c.px(44, 28, None)

    # --- Two Raised 3/4 Tilled Soil Ridges (밭두둑) + Central Furrow ---
    # Back ridge: y=7..15, Central furrow: y=16..17, Front ridge: y=18..26
    for y in range(7, 27):
        for x in range(4, 44):
            if y in (16, 17):
                # Deep shaded central drainage furrow
                col = sol[0] if y == 17 else sol[1]
            elif y < 16:
                # Back ridge (top lit y=8..11, front slope y=12..15)
                if y == 7:
                    col = sol[2]
                elif y <= 10:
                    col = sol[4] if (x * 3 + y) % 4 != 0 else ear[3]
                elif y <= 13:
                    col = sol[3] if (x + y) % 3 != 0 else sol[2]
                else:
                    col = sol[1]
            else:
                # Front ridge (top lit y=18..21, front slope y=22..26)
                if y == 18:
                    col = sol[3]
                elif y <= 21:
                    col = sol[4] if (x * 5 + y) % 4 != 0 else ear[4]
                elif y <= 24:
                    col = sol[3] if (x + y) % 2 == 0 else sol[2]
                else:
                    col = sol[1]
            # Subtle tilled soil clod texture
            if (x * 7 + y * 11) % 13 == 0 and y not in (16, 17):
                col = sol[5] if y in (9, 10, 19, 20) else sol[2]
            c.px(x, y, col)

    # --- Rustic Fieldstone Edging Border around the Herb Plot ---
    # Back stone curb (y=5..7)
    for sx in range(4, 43, 5):
        w_s = 4
        c.rect(sx, 5, sx + w_s, 7, kur[0])
        c.hline(sx + 1, sx + w_s - 1, 5, stn[5])
        c.hline(sx + 1, sx + w_s - 1, 6, stn[3])
    # Left & Right side curb stones
    for sy in (8, 13, 18, 23):
        c.rect(2, sy, 4, sy + 4, kur[0])
        c.px(3, sy + 1, stn[4])
        c.px(3, sy + 2, stn[3])
        c.px(3, sy + 3, mos[2])

        c.rect(43, sy, 45, sy + 4, kur[0])
        c.px(44, sy + 1, stn[3])
        c.px(44, sy + 2, stn[2])
        c.px(44, sy + 3, stn[1])
    # Front stone curb (y=26..29)
    for sx in range(4, 43, 6):
        w_s = 5 if sx < 40 else 4
        c.rect(sx, 26, sx + w_s, 29, kur[0])
        c.hline(sx + 1, sx + w_s - 1, 26, stn[4])
        c.hline(sx + 1, sx + w_s - 1, 27, stn[3] if sx % 12 == 4 else mos[3])
        c.hline(sx + 1, sx + w_s - 1, 28, stn[1])

    # --- Helper to draw Crisp 5-Leaflet Mountain Ginseng with Red Berry Cluster ---
    def draw_ginseng(cx_p: int, cy_p: int) -> None:
        # Soil root shadow
        c.hline(cx_p - 3, cx_p + 3, cy_p + 2, sol[0])
        c.px(cx_p, cy_p + 1, fol[1])
        # Palmate 5-leaflet green rosette
        leaf_pixels = [
            (-3, 0, grn[3]), (-4, 0, grn[2]), (-2, 0, grn[4]),
            (3, 0, grn[2]), (4, 0, grn[1]), (2, 0, grn[3]),
            (-2, -1, grn[4]), (-3, -2, grn[5]), (-1, -1, lwn[4]),
            (2, -1, grn[3]), (3, -2, grn[4]), (1, -1, grn[3]),
            (-1, 1, fol[3]), (-2, 1, grn[2]),
            (1, 1, fol[2]), (2, 1, grn[1]),
            (0, 0, fol[2]),
        ]
        # Dark green leaf silhouette backing
        for dx, dy, _ in leaf_pixels:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if c.get_alpha(cx_p + dx + ox, cy_p + dy + oy) == 255:
                    pass
            c.px(cx_p + dx, cy_p + dy + 1, fol[0])
        for dx, dy, col in leaf_pixels:
            c.px(cx_p + dx, cy_p + dy, col)

        # Central flower stalk & vibrant red ginseng berry umbel (영초 열매)
        c.px(cx_p, cy_p - 1, lwn[4])
        c.px(cx_p, cy_p - 2, mpl[1])
        c.rect(cx_p - 1, cy_p - 4, cx_p + 1, cy_p - 3, mpl[1])
        c.px(cx_p - 1, cy_p - 4, red[4])
        c.px(cx_p, cy_p - 4, red[5])
        c.px(cx_p + 1, cy_p - 4, red[3])
        c.px(cx_p, cy_p - 3, red[3])
        c.px(cx_p - 1, cy_p - 3, red[2])

    # Back ridge 4 thriving ginseng plants
    for gx in (9, 18, 28, 37):
        draw_ginseng(gx, 9)

    # Front ridge 3 larger ginseng plants + wooden herb marker stake on right
    for gx in (10, 21, 31):
        draw_ginseng(gx, 19)

    # Split-bamboo herbalist marker stake at front-right (x=38..40, y=16..24)
    c.rect(38, 16, 40, 23, dwd[0])
    c.vline(39, 17, 22, cha[7])
    c.px(39, 18, dwd[1])  # ink character strokes
    c.px(39, 20, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-hrm-wood — 32x32px (2x2, Class A)
# 처마 밑 쌓아둔 참나무 장작·도끼 — Neat stack of split firewood logs beside
# a chopping block with an embedded axe.
# ---------------------------------------------------------------------------
def make_hrm_wood() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]

    # Ground contact shadow & scattered woodchips
    c.ellipse(11.5, 25.5, 10.0, 2.8, kur[0])
    c.ellipse(23.5, 27.0, 6.2, 2.5, kur[0])
    for wx, wy in ((15, 28), (17, 29), (29, 28), (13, 27)):
        c.px(wx, wy, cha[6])

    # --- Left/Back Stacked Split Oak Firewood Pile (x=2..20, y=9..26) ---
    # Left bracing stake (x=2..3, y=8..26)
    c.rect(2, 8, 3, 26, dwd[0])
    c.vline(2, 9, 25, wod[3])
    c.px(2, 8, cha[6])

    # 3/4 Receding Top Logs (bark & split golden heartwood facets, x=4..19, y=9..15)
    c.rect(4, 9, 19, 15, dwd[0])
    # 3 distinct logs lying back-to-front across top row
    log_bands = [
        (5, 8, wod[3], wod[4], dwd[2]),     # dark oak bark log
        (10, 13, cha[5], cha[7], cha[4]),   # split face-up heartwood log
        (15, 18, wod[2], wod[3], dwd[1]),   # dark oak bark log
    ]
    for lx0, lx1, mid_c, hi_c, sh_c in log_bands:
        for y in range(10, 15):
            shift = (y - 10) // 2
            c.px(lx0 + shift, y, hi_c)
            c.px(lx0 + 1 + shift, y, mid_c)
            c.px(min(18, lx1 + shift), y, sh_c)

    # Front Cut-End Faces of 3 Stacked Tiers of Split Logs (y=14..25)
    def draw_log_end(cx_l: int, cy_l: int, is_semi: bool) -> None:
        c.rect(cx_l - 2, cy_l - 1, cx_l + 1, cy_l + 2, dwd[0])
        c.px(cx_l - 1, cy_l, cha[7])
        c.px(cx_l, cy_l, cha[6])
        c.px(cx_l - 1, cy_l + 1, cha[5])
        c.px(cx_l, cy_l + 1, flw[3] if is_semi else cha[4])

    # Bottom tier (y=23)
    for lx in (6, 10, 14, 18):
        draw_log_end(lx, 23, lx % 4 == 2)
    # Middle tier (y=19)
    for lx in (7, 11, 15, 18):
        draw_log_end(lx, 19, lx % 2 == 1)
    # Top tier front faces (y=15)
    for lx in (6, 11, 16):
        draw_log_end(lx, 15, False)

    # Right bracing stake behind chopping block (x=19..20, y=9..24)
    c.rect(19, 9, 20, 24, dwd[0])
    c.vline(19, 10, 23, wod[2])

    # --- Front-Right Stout Round Chopping Block (모탕, x=18..29, y=15..28) ---
    for y in range(18, 28):
        for x in range(18, 30):
            if x in (18, 29) or y == 27:
                c.px(x, y, dwd[0])
            elif x <= 20:
                c.px(x, y, wod[4] if y % 3 != 0 else wod[2])
            elif x <= 23:
                c.px(x, y, wod[3] if (x + y) % 2 == 0 else wod[2])
            elif x <= 26:
                c.px(x, y, dwd[2])
            else:
                c.px(x, y, dwd[1])
    c.px(18, 27, None)
    c.px(29, 27, None)

    # 3/4 Elliptical Growth-Ring Top of Chopping Block (cx=23.5, cy=17.5)
    c.ellipse(23.5, 17.5, 5.8, 2.6, dwd[0])
    c.ellipse(23.5, 17.5, 4.8, 1.8, cha[6])
    c.hline(20, 25, 16, cha[7])
    c.px(23, 18, cha[4])
    c.px(24, 18, cha[4])

    # --- Embedded Forged-Iron Woodcutter's Axe (x=20..29, y=4..18) ---
    # Heavy iron axe head bitten diagonally into block center (x=20..25, y=12..17)
    c.rect(20, 13, 25, 17, kur[0])
    c.px(20, 13, None)
    # Gleaming sharpened steel bevel at bottom/left bite
    c.hline(21, 24, 16, stl[5])
    c.px(21, 15, stl[6])
    c.px(22, 15, kur[3])
    c.px(23, 15, kur[2])
    c.px(24, 15, kur[1])
    c.hline(22, 24, 14, kur[3])
    c.px(22, 13, kur[4])

    # Curved hardwood axe handle angling up-right (from poll x=23,y=13 to knob x=28,y=5)
    handle_pts = [(23, 13), (24, 12), (24, 11), (25, 10), (26, 9), (26, 8), (27, 7), (28, 6), (28, 5)]
    for hx, hy in handle_pts:
        c.rect(hx - 1, hy - 1, hx + 1, hy + 1, dwd[0])
    for hx, hy in handle_pts:
        c.px(hx, hy, cha[6])
        c.px(hx - 1, hy, cha[7] if hy < 10 else cha[5])
    # End grip swell
    c.px(29, 5, cha[5])
    c.px(29, 6, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-hrm-jar — 48x32px (3x2, Class A)
# 약술·장 담근 옹기 장독대 4개 — Stone terrace holding four glossy brown
# earthenware fermentation crocks.
# ---------------------------------------------------------------------------
def make_hrm_jar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    red = R["red"]
    mpl = R["maple"]
    crm = R["cream"]
    wht = R["white"]

    # Ground shadow beneath raised stone terrace
    c.hline(3, 44, 28, kur[0])
    c.hline(4, 43, 29, kur[0])

    # --- Raised Flagstone Terrace (장독대 석축, x=3..44, y=15..28) ---
    c.rect(3, 15, 44, 28, kur[0])
    c.px(3, 15, None)
    c.px(44, 15, None)
    c.px(3, 28, None)
    c.px(44, 28, None)

    # 3/4 Paved Flagstone Top Plane (y=16..22)
    for y in range(16, 23):
        for x in range(4, 44):
            if y == 16:
                col = stn[5] if x < 34 else stn[4]
            elif y == 19 and x % 11 != 0:
                col = flg[2]  # horizontal slab seam
            elif (x + (3 if y > 19 else 0)) % 10 == 0:
                col = flg[1]  # vertical slab joint
            else:
                col = stn[4] if (x + y) % 5 != 0 else flg[4]
            c.px(x, y, col)

    # Terrace front stone curb wall (y=23..27)
    c.hline(4, 43, 23, stn[5])  # crisp 3/4 front stone bevel highlight
    for y in range(24, 28):
        for x in range(4, 44):
            if x % 8 == 0:
                c.px(x, y, kur[1])
            elif y >= 26 and (x * 3 + y) % 7 == 0:
                c.px(x, y, mos[2])
            else:
                c.px(x, y, stn[3] if x < 28 else stn[2])

    # --- Helper to draw Plump Glossy Brown Onggi Crock ---
    def draw_onggi(cx_j: int, top_y: int, bot_y: int, max_rx: int, cloth_lid: bool, tag: bool) -> None:
        # Jar shadow on flagstone terrace
        c.ellipse(cx_j + 0.5, bot_y, max_rx + 0.8, 1.8, kur[0])
        h_j = bot_y - top_y
        for dy in range(h_j + 1):
            y = top_y + dy
            t = dy / max(h_j, 1)
            # Classic Korean/wuxia bulbous shoulder profile
            if t < 0.16:
                rx = max_rx - 2  # rim/lid neck
            elif t < 0.35:
                rx = max_rx - 1
            elif t < 0.75:
                rx = max_rx      # plump mid-upper belly
            elif t < 0.92:
                rx = max_rx - 1
            else:
                rx = max_rx - 2  # tapered base
            x0, x1 = cx_j - rx, cx_j + rx
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or dy in (0, h_j):
                    c.px(x, y, dwd[0])
                    continue
                rel = (x - cx_j) / max(rx, 1)
                # Glossy chestnut earthenware glaze shading
                if rel < -0.45:
                    col = aka[3]
                elif rel < -0.1:
                    col = aka[5] if 0.22 <= t <= 0.52 else aka[4]
                elif rel < 0.3:
                    col = brk[2] if t < 0.6 else aka[2]
                elif rel < 0.68:
                    col = aka[1]
                else:
                    col = brk[1]  # subtle warm ceramic rim bounce
                c.px(x, y, col)

            # Glaze ash-drip band across upper belly
            if abs(t - 0.36) < 0.06:
                for x in range(x0 + 1, x1):
                    if (x + y) % 2 == 0:
                        c.px(x, y, cha[4] if x < cx_j else dwd[2])

        # Crisp curved glossy specular reflection on upper-left shoulder!
        sh_y = top_y + max(3, int(h_j * 0.28))
        c.px(cx_j - max_rx + 2, sh_y, wht[5])
        c.px(cx_j - max_rx + 2, sh_y + 1, cha[7])
        c.px(cx_j - max_rx + 3, sh_y, cha[6])

        if cloth_lid:
            # Medicinal wine crock sealed with red cloth cover & straw rope tie
            rx_l = max_rx - 1
            c.rect(cx_j - rx_l, top_y, cx_j + rx_l, top_y + 3, mpl[0])
            c.hline(cx_j - rx_l + 1, cx_j + rx_l - 1, top_y + 1, red[4])
            c.px(cx_j - 1, top_y + 1, red[5])
            c.hline(cx_j - rx_l + 1, cx_j + rx_l - 1, top_y + 2, red[3])
            # Braided straw twine tie + ruffled cloth skirt
            c.hline(cx_j - rx_l, cx_j + rx_l, top_y + 3, cha[6])
            for sx in range(cx_j - rx_l + 1, cx_j + rx_l, 2):
                c.px(sx, top_y + 4, red[3])
        else:
            # Glazed ceramic overhanging lid with top knob/pebble
            rx_l = max_rx - 1
            c.rect(cx_j - rx_l, top_y + 1, cx_j + rx_l, top_y + 3, dwd[0])
            c.hline(cx_j - rx_l + 1, cx_j + rx_l - 1, top_y + 1, cha[5])
            c.hline(cx_j - rx_l + 1, cx_j + rx_l - 1, top_y + 2, aka[2])
            c.rect(cx_j - 1, top_y, cx_j + 1, top_y + 1, dwd[0])
            c.px(cx_j, top_y, stn[5])

        if tag:
            # Diamond/square white rice-paper medicinal label pasted on front belly
            ty = top_y + int(h_j * 0.55)
            c.rect(cx_j - 1, ty, cx_j + 1, ty + 2, crm[5])
            c.px(cx_j, ty + 1, red[2])  # red seal mark

    # 1) Back-left large soy-paste onggi (x~11, y=4..19)
    draw_onggi(11, 4, 19, 5, cloth_lid=False, tag=False)
    # 2) Back-right tall medicinal-wine crock with crimson cloth cover & paper label (x~31, y=3..19)
    draw_onggi(31, 3, 19, 5, cloth_lid=True, tag=True)
    # 3) Front-center-left medium glazed crock (x~21, y=8..21)
    draw_onggi(21, 8, 21, 4, cloth_lid=False, tag=True)
    # 4) Front-right compact herb-extract crock with red cloth seal (x~39, y=10..21)
    draw_onggi(39, 10, 21, 3, cloth_lid=True, tag=False)

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-hrm-rack — 48x32px (3x2, Class A)
# 생선·약초·옥수수 매달린 나무 건조대 — Simple timber A-frame drying rack
# hung with golden corn, dried fish, and herbs.
# ---------------------------------------------------------------------------
def make_hrm_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    org = R["orange"]
    mos = R["moss"]
    mid = R["midori"]
    til = R["tile"]
    stl = R["steel"]
    red = R["red"]

    # Ground shadows under left & right A-frame trestles + soft mid drip shadow
    c.ellipse(6.5, 27.0, 4.8, 2.0, kur[0])
    c.ellipse(40.5, 27.0, 4.8, 2.0, kur[0])
    c.hline(8, 39, 27, kur[0])

    # --- Back Slanted A-Frame Legs (slightly darker for 3/4 depth) ---
    # Left back leg: (7, 6) -> (10, 25)
    c.line(7, 6, 10, 25, dwd[0])
    c.line(8, 6, 11, 25, wod[2])
    c.line(9, 6, 12, 25, dwd[0])
    # Right back leg: (40, 6) -> (37, 25)
    c.line(40, 6, 37, 25, dwd[0])
    c.line(39, 6, 36, 25, wod[2])
    c.line(38, 6, 35, 25, dwd[0])

    # Secondary lower back horizontal bar (y=14..15, x=9..38)
    c.rect(9, 14, 38, 15, dwd[0])
    c.hline(10, 37, 14, wod[3])

    # --- Hanging Harvest Items from Main Ridgepole (y=7..23) ---
    # 1) Golden Corn Cobs (옥수수 2다발, x=10..16, y=7..20)
    for cx_c, cy_c in ((11, 9), (15, 10)):
        # Hemp string & pale dry husk top
        c.vline(cx_c, 7, cy_c, cha[5])
        c.px(cx_c - 1, cy_c, cha[7])
        c.px(cx_c + 1, cy_c, cha[6])
        # Plump golden corn cob body
        c.rect(cx_c - 1, cy_c + 1, cx_c + 1, cy_c + 8, org[0])
        for ky in range(cy_c + 1, cy_c + 8):
            c.px(cx_c - 1, ky, org[5] if ky % 2 == 0 else org[4])
            c.px(cx_c, ky, org[4] if ky % 2 == 0 else org[5])
            c.px(cx_c + 1, ky, org[2])
        c.px(cx_c, cy_c + 8, org[3])

    # 2) Inverted Mountain Herb & Ginseng Bundles (약초 묶음, x=19..26, y=7..22)
    for hx_c, hy_len in ((20, 12), (24, 13)):
        # Red herbalist twine loop & pale roots at top
        c.vline(hx_c, 7, 9, red[3])
        c.px(hx_c - 1, 9, cha[7])
        c.px(hx_c, 10, cha[6])
        c.px(hx_c + 1, 9, red[4])
        # Leafy hanging dried sage/mugwort foliage cluster
        for dy in range(3, hy_len):
            yy = 8 + dy
            hw = 2 if 5 <= dy <= hy_len - 2 else 1
            for xx in range(hx_c - hw, hx_c + hw + 1):
                if xx in (hx_c - hw, hx_c + hw) and dy != hy_len - 3:
                    c.px(xx, yy, mid[1])
                elif xx <= hx_c:
                    c.px(xx, yy, mos[4] if (xx + yy) % 2 == 0 else mid[5])
                else:
                    c.px(xx, yy, mos[2])
        c.px(hx_c - 1, 8 + hy_len, mid[2])
        c.px(hx_c + 1, 7 + hy_len, mos[3])

    # 3) Three Silver-Blue Dried Fish (건어물 생선, x=28..35, y=7..21)
    for fx_c, fy_top in ((29, 9), (33, 10)):
        c.vline(fx_c, 7, fy_top, cha[5])
        # Fish head (pointing up on twine) + silver body + forked tail at bottom
        c.rect(fx_c - 1, fy_top, fx_c + 1, fy_top + 7, til[0])
        c.px(fx_c, fy_top, til[4])
        c.px(fx_c - 1, fy_top + 1, kur[0])  # dark eye dot
        for yy in range(fy_top + 2, fy_top + 7):
            c.px(fx_c - 1, yy, stl[6] if yy < fy_top + 5 else til[5])
            c.px(fx_c, yy, til[4])
            c.px(fx_c + 1, yy, til[2])
        # Forked tail fin
        c.px(fx_c - 1, fy_top + 8, til[4])
        c.px(fx_c + 1, fy_top + 8, til[3])
        c.px(fx_c - 1, fy_top + 9, til[1])
        c.px(fx_c + 1, fy_top + 9, til[1])

    # 4) Hanging String of Crimson Dried Peppers / Jujubes on Right (x=36..38)
    c.vline(37, 7, 19, cha[4])
    for py in (9, 11, 13, 15, 17):
        dx = -1 if (py // 2) % 2 == 0 else 1
        c.px(37 + dx, py, red[4] if dx == -1 else red[3])
        c.px(37, py + 1, red[2])

    # --- Main Upper Timber Ridgepole (x=2..45, y=4..6) ---
    c.rect(2, 4, 45, 7, dwd[0])
    c.hline(3, 44, 5, cha[6])
    c.hline(3, 44, 6, flw[3])
    # End grain cut highlights on left pole tip
    c.px(2, 5, cha[7])
    c.px(2, 6, cha[5])

    # --- Front Slanted A-Frame Legs & Cross-Braces (drawn in front for crisp 3/4 overlap) ---
    # Left front leg: (6, 4) -> (3, 27)
    for step in range(24):
        yy = 4 + step
        xx = 6 - (step * 3) // 23
        c.px(xx - 1, yy, dwd[0])
        c.px(xx, yy, flw[4])
        c.px(xx + 1, yy, flw[2])
        c.px(xx + 2, yy, dwd[0])
    # Right front leg: (41, 4) -> (44, 27)
    for step in range(24):
        yy = 4 + step
        xx = 41 + (step * 3) // 23
        c.px(xx - 1, yy, dwd[0])
        c.px(xx, yy, flw[4])
        c.px(xx + 1, yy, flw[2])
        c.px(xx + 2, yy, dwd[0])

    # Front-to-back short A-frame side tie-bars (y=17..18)
    c.rect(5, 17, 10, 18, cha[5])
    c.hline(5, 10, 18, dwd[1])
    c.rect(37, 17, 42, 18, cha[4])
    c.hline(37, 42, 18, dwd[1])

    # Hemp lashing knots at A-frame apexes (x=5..8 and x=39..42, y=4..7)
    for ax in (6, 41):
        c.rect(ax - 1, 4, ax + 1, 7, cha[4])
        c.px(ax - 1, 5, cha[7])
        c.px(ax, 6, cha[6])
        c.px(ax + 1, 6, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-hrm-bed — 48x32px (3x2, Class A)
# 대나무 평상·돗자리 마당 쉼터 — Elevated woven bamboo courtyard veranda
# platform with a straw pillow and gourd.
# ---------------------------------------------------------------------------
def make_hrm_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    mid = R["midori"]
    kin = R["kinari"]
    nav = R["navy"]
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]

    # Ground shadow beneath entire elevated bamboo veranda platform
    c.rect(4, 25, 43, 28, kur[0])
    c.px(4, 28, None)
    c.px(43, 28, None)

    # --- Lower Stretcher Bars & 6 Sturdy Bamboo/Timber Legs ---
    # Front horizontal stretcher rail (x=6..41, y=23..24)
    c.rect(6, 23, 41, 24, dwd[0])
    c.hline(7, 40, 23, mid[4])
    # Three front legs (left x=4..6, center x=22..25, right x=41..43, y=19..28)
    for lx, lw in ((4, 3), (22, 3), (41, 3)):
        c.rect(lx, 19, lx + lw, 28, dwd[0])
        for y in range(20, 28):
            if y == 24:
                c.px(lx + 1, y, mid[6])  # bamboo node
                c.px(lx + 2, y, mid[4])
            else:
                c.px(lx + 1, y, mid[5])
                c.px(lx + 2, y, mid[3])

    # --- Main Rectangular Platform Frame & Slatted Bamboo Deck (x=3..44, y=6..20) ---
    c.rect(3, 6, 44, 20, dwd[0])

    # Front vertical apron frame (y=18..20) — distinct 3/4 front face
    c.hline(4, 43, 18, cha[6])
    for x in range(4, 44):
        c.px(x, 19, cha[4] if x % 6 != 0 else dwd[2])
    c.hline(4, 43, 20, dwd[0])

    # Top outer wooden/bamboo border frame (y=6..17)
    c.hline(4, 43, 7, cha[6])
    c.vline(4, 7, 17, cha[6])
    c.vline(43, 7, 17, cha[4])

    # Split-bamboo slatted deck interior (x=5..42, y=8..17)
    for y in range(8, 18):
        for x in range(5, 43):
            if x % 3 == 0:
                # Crisp vertical bamboo slat groove
                col = mid[2] if y < 15 else mid[1]
            elif x % 3 == 1:
                col = mid[6] if (y + (x // 3) * 2) % 5 != 0 else cha[6]
            else:
                col = mid[5] if y < 14 else mid[4]
            # Bamboo cross-node rings staggered across slats
            if ((x // 3) * 3 + y) % 7 == 0 and x % 3 != 0:
                col = cha[7] if x % 3 == 1 else mid[3]
            c.px(x, y, col)

    # --- Woven Rush Sleeping Mat (돗자리, x=11..34, y=8..16) ---
    # Indigo cloth hem border along left & right edges of mat
    c.rect(11, 8, 34, 16, nav[1])
    c.vline(12, 8, 16, nav[3])
    c.vline(33, 8, 16, nav[2])
    # Fine woven pale straw/rush mat interior (x=13..32, y=8..16)
    for y in range(8, 17):
        for x in range(13, 33):
            if y in (8, 16):
                col = nav[3] if y == 8 else nav[1]
            else:
                col = cha[7] if (x + y) % 2 == 0 else kin[4]
                if x == 23:
                    col = cha[5]  # central mat fold crease
            c.px(x, y, col)
    # Mat cast shadow onto bamboo slats along front/right
    c.hline(12, 34, 17, mid[2])

    # --- Left Woven Straw Box-Pillow (목침/짚베개, x=8..14, y=9..14) ---
    c.rect(8, 9, 14, 14, dwd[0])
    # Top plane of pillow (y=10..11)
    for x in range(9, 14):
        c.px(x, 10, cha[7] if x % 2 == 1 else cha[6])
        c.px(x, 11, cha[6] if x % 2 == 0 else cha[5])
    # Front face of pillow (y=12..13)
    c.hline(9, 13, 12, flw[3])
    c.hline(9, 13, 13, flw[2])
    c.px(15, 13, nav[1])  # contact shadow on mat

    # --- Right Calabash Hermit Wine Gourd with Red Tassel (호리병, x=36..41, y=9..15) ---
    # Gourd shadow on bamboo deck
    c.hline(36, 41, 15, mid[1])
    # Large lower bulb (x=36..39, y=11..14) + smaller upper neck bulb (x=39..41, y=9..11)
    c.ellipse(37.5, 12.5, 2.2, 2.0, dwd[0])
    c.ellipse(37.5, 12.5, 1.4, 1.2, cha[6])
    c.px(37, 12, cha[7])
    c.px(38, 13, org[4])
    # Waist & upper bulb
    c.rect(39, 9, 41, 12, dwd[0])
    c.px(39, 11, red[3])   # red cord tied around gourd waist
    c.px(38, 14, red[4])   # trailing crimson tassel
    c.px(40, 10, cha[7])
    c.px(40, 11, org[4])
    c.px(41, 9, red[4])    # crimson cork stopper at gourd mouth

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-hrm-plum — 64x64px (4x4, Class B)
# 마당 앞 분홍 복사꽃 복숭아나무(클러스터) — Blooming peach tree with rich
# multi-lobed pink blossom canopy and warm bark (overlapping multi-lobed
# organic blossom clouds + gnarled branches, NEVER a smooth oval).
# ---------------------------------------------------------------------------
def make_hrm_plum() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    aka = R["aka"]
    mos = R["moss"]
    lwn = R["lawn"]
    grn = R["green"]
    pnk = R["pink"]
    mpl = R["maple"]
    red = R["red"]
    wht = R["white"]

    # --- Dappled Ground Canopy Shadow & Fallen Pink Petals (y=52..61) ---
    c.ellipse(31.0, 56.5, 20.0, 4.5, kur[0])
    c.ellipse(27.0, 57.5, 14.0, 3.2, kur[0])
    c.ellipse(38.0, 55.5, 12.0, 3.0, kur[1])

    # --- Gnarled Ancient Peach Tree Trunk, Flaring Roots & Crooked Limbs ---
    def draw_bark_seg(x0: int, y0: int, x1: int, y1: int, r0: float, r1: float) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for i in range(steps + 1):
            t = i / steps
            cx_b = x0 + (x1 - x0) * t
            cy_b = y0 + (y1 - y0) * t
            rad = r0 + (r1 - r0) * t
            ir = int(math.ceil(rad)) + 1
            for yy in range(int(cy_b) - ir, int(cy_b) + ir + 1):
                for xx in range(int(cx_b) - ir, int(cx_b) + ir + 1):
                    dist = math.hypot(xx - cx_b, yy - cy_b)
                    if dist <= rad + 0.45:
                        if dist > rad - 0.55:
                            # Preserve inner wood if already painted, only outline empty space
                            if c.get_alpha(xx, yy) == 0 or c.buf[yy, xx, 0] == kur[0][0]:
                                c.px(xx, yy, dwd[0])
                        else:
                            rel = (xx - cx_b) / max(rad, 0.5)
                            if rel < -0.35:
                                col = ced[3] if (xx + yy) % 4 == 0 else wod[4]
                            elif rel < 0.15:
                                col = wod[3] if (yy % 3 != 0) else aka[2]
                            elif rel < 0.55:
                                col = dwd[3]
                            else:
                                col = dwd[1]
                            c.px(xx, yy, col)

    # Flaring gnarled roots gripping mossy earth
    draw_bark_seg(30, 53, 19, 58, 2.4, 0.9)
    draw_bark_seg(31, 54, 27, 60, 2.2, 1.0)
    draw_bark_seg(33, 53, 43, 58, 2.4, 0.9)
    draw_bark_seg(32, 54, 37, 59, 2.0, 0.9)

    # S-curved ancient main trunk leaning left then sweeping up-right
    draw_bark_seg(31, 55, 28, 45, 4.6, 3.8)
    draw_bark_seg(28, 45, 30, 35, 3.8, 3.2)
    # Three major crooked boughs extending into the canopy gaps
    draw_bark_seg(28, 40, 15, 29, 2.6, 1.4)   # Left sweeping bough
    draw_bark_seg(15, 29, 9, 24, 1.4, 0.9)
    draw_bark_seg(30, 35, 28, 20, 2.5, 1.4)   # Upper-center crown bough
    draw_bark_seg(31, 37, 46, 27, 2.6, 1.4)   # Right sweeping bough
    draw_bark_seg(46, 27, 54, 23, 1.4, 0.9)

    # Bark knot hollow & mossy root crevices
    c.rect(28, 46, 29, 48, dwd[0])
    c.px(27, 46, wod[4])
    for mx, my in ((23, 56), (24, 56), (34, 56), (35, 57), (29, 58)):
        c.px(mx, my, mos[3] if mx < 31 else mos[2])

    # Fallen pink peach petals scattered on ground around trunk base
    fallen_petals = [
        (14, 56, pnk[4]), (15, 56, pnk[3]), (17, 59, pnk[5]), (22, 59, pnk[4]),
        (39, 60, pnk[4]), (45, 56, pnk[5]), (48, 58, pnk[3]), (42, 54, pnk[4]),
        (11, 58, pnk[3]), (33, 60, pnk[5]),
    ]
    for px_p, py_p, pcol in fallen_petals:
        c.px(px_p, py_p, pcol)

    # --- Multi-Lobed Overlapping Blossom Clouds (9 asymmetrical organic lobes) ---
    # Ordered back/lower-shadow lobes -> mid lobes -> sunlit crown & foreground floral sprays!
    # Each lobe: (cx, cy, rx, ry, seed_phase, brightness_bias)
    lobes = [
        # Deep back/lower-right & lower-left under-canopy shadow clusters
        (42.0, 30.5, 11.5, 8.0, 1.1, -1),
        (52.5, 25.0, 8.5, 6.8, 2.4, -1),
        (18.5, 31.5, 10.5, 7.5, 3.7, -1),
        # Far-left drooping blossom spray & right upper bough cloud
        (10.0, 23.5, 8.2, 6.8, 0.5, 0),
        (46.5, 17.5, 10.5, 8.0, 4.2, 0),
        # Central-lower lush front cluster (leaves crooked trunk fork visible below y=37!)
        (30.5, 29.0, 10.0, 7.2, 5.1, 0),
        # Upper-right secondary crown dome
        (37.5, 13.5, 11.0, 8.2, 1.9, 0),
        # Sunlit upper-left billow & high crown dome
        (18.5, 15.5, 11.2, 8.5, 2.8, 1),
        (28.0, 10.5, 11.5, 7.8, 0.9, 1),
    ]

    def paint_blossom_lobe(cx_l: float, cy_l: float, rx_l: float, ry_l: float, phase: float, bias: int) -> None:
        x_min = max(1, int(cx_l - rx_l - 3))
        x_max = min(62, int(cx_l + rx_l + 3))
        y_min = max(1, int(cy_l - ry_l - 3))
        y_max = min(45, int(cy_l + ry_l + 3))

        # 1) Organic multi-scalloped petal-tuft boundary mask (breaks any smooth ellipse!)
        mask: set[tuple[int, int]] = set()
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx_l) / rx_l
                dy = (y - cy_l) / ry_l
                ang = math.atan2(dy, dx)
                # Scalloped 5-wave + 9-wave floral silhouette modulation
                wobble = (
                    0.13 * math.sin(5.0 * ang + phase)
                    + 0.08 * math.cos(9.0 * ang - phase * 1.7)
                    + 0.05 * math.sin(13.0 * ang + phase * 0.7)
                )
                r_norm = math.hypot(dx, dy)
                if r_norm <= 1.0 + wobble:
                    mask.add((x, y))

        # 2) Crisp dark plum-wood outline (`pnk[0]` / `mpl[0]`) + directional blossom shading
        for x, y in mask:
            is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            dx = (x - cx_l) / rx_l
            dy = (y - cy_l) / ry_l
            # Top-left 3/4 directional light value (-1.2 dark bottom-right .. +1.2 bright top-left)
            light = (-0.55 * dx - 0.75 * dy) + bias * 0.18
            # Dappled small cluster bumpiness (2-3px floral florets)
            floret = 0.22 * math.sin(x * 1.35 + phase) * math.cos(y * 1.45 - phase)
            val = light + floret

            if is_edge:
                if dy > 0.25 or dx > 0.45:
                    col = mpl[0]  # deep dark plum underside outline
                elif val > 0.35:
                    col = pnk[2]  # soft dark-rose upper sunlit outline
                else:
                    col = pnk[0]
            else:
                if val < -0.45:
                    col = mpl[1] if (x + y) % 3 == 0 else pnk[0]
                elif val < -0.12:
                    col = pnk[1] if (x * 3 + y) % 4 != 0 else red[2]
                elif val < 0.22:
                    col = pnk[2] if (x + y) % 2 == 0 else pnk[3]
                elif val < 0.54:
                    col = pnk[4] if (x + y * 2) % 3 != 0 else pnk[3]
                else:
                    col = pnk[5]
            c.px(x, y, col)

    for cx_l, cy_l, rx_l, ry_l, ph, bi in lobes:
        paint_blossom_lobe(cx_l, cy_l, rx_l, ry_l, ph, bi)

    # --- Carve & Expose Gnarled Dark Interior Branch Forks Peeking Through Canopy ---
    # Two intentional sky/shadow pockets & visible dark crooked branches inside the crown
    branch_peeks = [
        # Left bough fork peeking between upper-left & lower-left clouds
        [(20, 26), (19, 25), (18, 25), (17, 24), (21, 27), (22, 28)],
        # Center-right crooked branch peeking between upper-right & lower-right clouds
        [(37, 24), (38, 23), (39, 23), (40, 22), (36, 25), (38, 24)],
        # High inner fork twig
        [(27, 19), (28, 18), (29, 17), (27, 20)],
    ]
    for pts in branch_peeks:
        for bx, by in pts:
            c.px(bx, by, dwd[1])
            c.px(bx, by + 1, dwd[0])
            c.px(bx - 1, by - 1, mpl[1])  # deep canopy shadow around branch peek

    # --- Hand-Placed 5-Petal Blossom Clusters & Fresh Spring Leaf Shoots ---
    def stamp_blossom(bx: int, by: int, bright: bool) -> None:
        petal = wht[5] if bright else pnk[5]
        sub = pnk[5] if bright else pnk[4]
        c.px(bx, by, red[3])      # crimson stamen center
        c.px(bx - 1, by, petal)
        c.px(bx + 1, by, sub)
        c.px(bx, by - 1, petal)
        c.px(bx, by + 1, sub)

    sunlit_blossoms = [
        (24, 7, True), (29, 8, True), (16, 12, True), (21, 14, True),
        (12, 19, True), (35, 10, True), (43, 14, False), (28, 24, False),
        (33, 27, False), (17, 29, False), (48, 20, False), (23, 19, True),
        (8, 23, False), (53, 23, False), (40, 28, False),
    ]
    for bx, by, br in sunlit_blossoms:
        stamp_blossom(bx, by, br)

    # Tender spring green leaf shoots tucked at branch tips & cluster edges
    leaf_shoots = [
        (7, 20), (14, 10), (26, 5), (39, 8), (52, 16),
        (56, 25), (24, 33), (36, 33), (12, 30), (46, 33),
    ]
    for lx, ly in leaf_shoots:
        c.px(lx, ly, grn[4])
        c.px(lx + 1, ly, lwn[3])
        c.px(lx, ly + 1, grn[1])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-hrm-path — 48x32px (3x2, Class C, decal)
# 낙엽 흩날린 흙길 납작 돌디딤(바닥) — Walkable rustic flat stones set into
# forest earth with scattered pink petals.
# ---------------------------------------------------------------------------
def make_hrm_path() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    ear = R["earth"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    lwn = R["lawn"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    pnk = R["pink"]

    # --- Organic Flat Forest-Earth Trail Patch (Class C decal: ZERO drop shadow!) ---
    # Winding S-curve trail center y_trail(x) across 48x32
    for y in range(3, 29):
        for x in range(2, 46):
            cy_path = 16.0 - 2.8 * math.sin((x - 6.0) / 36.0 * math.pi * 1.4)
            # Tapered left & right trail ends so decal blends seamlessly
            end_taper = 1.0
            if x < 9:
                end_taper = 0.45 + 0.55 * ((x - 2) / 7.0)
            elif x > 38:
                end_taper = 0.45 + 0.55 * ((45 - x) / 7.0)
            half_band = (8.8 + 1.4 * math.sin(x * 0.55 + y * 0.35)) * end_taper
            dist = abs(y - cy_path)
            if dist <= half_band:
                if dist > half_band - 1.3:
                    # Soft mossy/pebbly outer forest trail verge (no hard dark box!)
                    if (x * 3 + y * 5) % 4 == 0:
                        c.px(x, y, mos[2] if y > cy_path else mos[3])
                    elif (x + y) % 3 == 0:
                        c.px(x, y, sol[2])
                else:
                    # Compacted mountain dirt texture
                    n = (x * 7 + y * 13) % 11
                    if n in (0, 1):
                        col = ear[2]
                    elif n in (2, 3, 4):
                        col = sol[3]
                    elif n in (5, 6):
                        col = sol[4]
                    else:
                        col = ear[1]
                    c.px(x, y, col)

    # --- Helper for Flat Embedded Stepping Stones (1px flush rim, walkable flat top) ---
    def draw_flat_stone(cx_s: float, cy_s: float, rx_s: float, ry_s: float, seed: float) -> None:
        pts: set[tuple[int, int]] = set()
        for y in range(int(cy_s - ry_s - 2), int(cy_s + ry_s + 3)):
            for x in range(int(cx_s - rx_s - 2), int(cx_s + rx_s + 3)):
                dx = (x - cx_s) / rx_s
                dy = (y - cy_s) / ry_s
                ang = math.atan2(dy, dx)
                mod = 0.10 * math.sin(3.0 * ang + seed) + 0.07 * math.cos(5.0 * ang - seed)
                if math.hypot(dx, dy) <= 1.0 + mod:
                    pts.add((x, y))

        for x, y in pts:
            on_rim = any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if on_rim:
                # Flush 1px soil-recessed stone seam (never tall vertical wall)
                if y < cy_s and x < cx_s + 1:
                    c.px(x, y, flg[2])
                else:
                    c.px(x, y, stn[1])
            else:
                # Flat weathered slate top with top-left rim bevel highlight
                up_left_inner = (x - 1, y) not in pts or (x, y - 1) not in pts
                if up_left_inner:
                    col = stn[5]
                elif (x * 5 + y * 3) % 9 == 0:
                    col = flg[3]
                else:
                    col = stn[4] if y <= cy_s else flg[4]
                c.px(x, y, col)

    # 4 Staggered Main Flat Stepping Stones + 2 Small Cobbles
    draw_flat_stone(10.0, 17.5, 4.6, 3.2, 0.4)
    draw_flat_stone(19.5, 12.5, 4.8, 3.3, 1.7)
    draw_flat_stone(29.0, 17.0, 5.0, 3.4, 2.9)
    draw_flat_stone(38.5, 13.5, 4.4, 3.1, 4.1)
    # Small natural filler cobbles
    draw_flat_stone(15.5, 20.5, 1.9, 1.4, 0.8)
    draw_flat_stone(34.5, 10.0, 2.0, 1.4, 2.2)

    # Subtle flat weathering hairline crack on center stones + tiny moss encroachment
    c.px(19, 12, flg[2])
    c.px(20, 13, flg[2])
    c.px(28, 17, flg[2])
    c.px(29, 17, flg[2])
    for mx, my in ((7, 19), (14, 15), (24, 13), (32, 19), (41, 15)):
        c.px(mx, my, mos[3])
        c.px(mx, my + 1, lwn[2])

    # --- Scattered Dry Autumn Leaves & Pink Peach Petals ---
    # Crisp 2px dry leaves (golden-brown & russet)
    autumn_leaves = [
        (6, 13, org[4], cha[4]),
        (15, 9, aka[5], aka[3]),
        (23, 19, org[3], cha[5]),
        (34, 21, cha[6], aka[3]),
        (42, 11, org[4], aka[4]),
        (26, 10, cha[6], cha[4]),
    ]
    for lx, ly, c1, c2 in autumn_leaves:
        c.px(lx, ly, c1)
        c.px(lx + 1, ly, c2)

    # Scattered pink peach blossom petals resting across stones & forest earth
    pink_petals = [
        (9, 16, pnk[5]), (12, 21, pnk[4]), (17, 14, pnk[5]), (21, 11, pnk[3]),
        (25, 16, pnk[4]), (30, 15, pnk[5]), (33, 14, pnk[3]), (37, 17, pnk[4]),
        (40, 12, pnk[5]), (13, 11, pnk[4]),
    ]
    for px_p, py_p, pcol in pink_petals:
        c.px(px_p, py_p, pcol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-hrm-tbl", 3, 2, "Class A", make_hrm_tbl),
    ("mu-w03-hrm-well", 2, 3, "Class A", make_hrm_well),
    ("mu-w03-hrm-fenc", 3, 2, "Class A", make_hrm_fenc),
    ("mu-w03-hrm-herb", 3, 2, "Class B", make_hrm_herb),
    ("mu-w03-hrm-wood", 2, 2, "Class A", make_hrm_wood),
    ("mu-w03-hrm-jar", 3, 2, "Class A", make_hrm_jar),
    ("mu-w03-hrm-rack", 3, 2, "Class A", make_hrm_rack),
    ("mu-w03-hrm-bed", 3, 2, "Class A", make_hrm_bed),
    ("mu-w03-hrm-plum", 4, 4, "Class B", make_hrm_plum),
    ("mu-w03-hrm-path", 3, 2, "Class C (decal)", make_hrm_path),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 332, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b04 Hermit Thatch Cottage, Bamboo Hut & Garden (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
