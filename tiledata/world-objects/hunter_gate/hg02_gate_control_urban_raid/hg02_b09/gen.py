#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG02 batch hg02_b09.

World: hunter_gate
Slug: hg02_gate_control_urban_raid / Batch: hg02_b09
Title: 한강 교량·강변 봉쇄 방어선 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left key light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def fill_bevel_plane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: list[RGBA],
    base_idx: int,
    *,
    seam_step: int = 0,
    vertical_seams: bool = False,
) -> None:
    """Fill a top-left-lit surface plane with subtle directional shading and panel seams."""
    n = len(ramp)
    for y in range(y0, y1 + 1):
        fy = (y - y0) / max(1, y1 - y0)
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            shift = 1 if (fx + fy) < 0.45 else (-1 if (fx + fy) > 1.45 else 0)
            idx = base_idx + shift
            if seam_step > 0:
                if vertical_seams and (x - x0) > 0 and (x - x0) % seam_step == 0:
                    idx -= 1
                elif not vertical_seams and (y - y0) > 0 and (y - y0) % seam_step == 0:
                    idx -= 1
            idx = max(0, min(n - 1, idx))
            c.px(x, y, ramp[idx])


# ---------------------------------------------------------------------------
# 1. hg-w02-riv-anc (3x3, 48x48, Class A)
# 교량 강철 케이블 앵커 블록
# ---------------------------------------------------------------------------
def make_riv_anc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]

    # Ground contact shadow shifted bottom-right
    c.shadow_under(6, 45, 44, 46, kur[0])
    c.shadow_under(8, 46, 46, 46, pav[0])

    # Broad stepped concrete foundation plinth (x=3..44, y=35..45)
    c.outline_rect(3, 35, 44, 45, pav[0])
    fill_bevel_plane(c, 4, 36, 43, 38, con, 4, seam_step=12, vertical_seams=True)
    c.hline(4, 43, 36, con[5])
    fill_bevel_plane(c, 4, 39, 43, 44, con, 2, seam_step=12, vertical_seams=True)
    c.hline(4, 43, 39, pav[1])
    # Hazard chevron kickplate along lower front plinth (x=8..39, y=42..43)
    for hx in range(8, 40):
        stripe = ((hx + 0) // 3) % 2 == 0
        c.px(hx, 42, org[4] if stripe else kur[1])
        stripe2 = ((hx + 1) // 3) % 2 == 0
        c.px(hx, 43, org[3] if stripe2 else kur[0])

    # Main brutalist angled concrete anchor monolith:
    # 3/4 Top deck plane (x=6..41, y=13..22) + Front face (x=6..41, y=23..36)
    c.outline_rect(6, 13, 41, 36, pav[0])
    fill_bevel_plane(c, 7, 14, 40, 21, con, 4, seam_step=11, vertical_seams=True)
    c.hline(7, 40, 14, con[6])
    c.vline(7, 14, 21, con[5])
    c.hline(7, 40, 22, con[2])  # front chamfer ridge

    # Front elevation of concrete anchor block (y=23..35)
    fill_bevel_plane(c, 7, 23, 40, 35, con, 2, seam_step=11, vertical_seams=True)
    c.hline(7, 40, 23, con[5])
    # Buttress cheek ribs on left and right
    c.rect(7, 24, 11, 35, con[3])
    c.vline(12, 24, 35, pav[1])
    c.rect(36, 24, 40, 35, con[1])
    c.vline(35, 24, 35, pav[0])

    # Heavy bolted steel anchor saddle & tension housing on 3/4 top + front slope (x=12..35, y=15..32)
    c.outline_rect(12, 15, 35, 31, stl[0])
    fill_bevel_plane(c, 13, 16, 34, 21, ibu, 5)
    c.hline(13, 34, 16, stl[6])
    fill_bevel_plane(c, 13, 22, 34, 30, stl, 2)
    c.hline(13, 34, 22, stl[5])
    # Rivets along saddle perimeter
    for rx in (14, 19, 24, 29, 33):
        c.px(rx, 17, stl[6])
        c.px(rx, 29, stl[4])

    # Three massive diagonal suspension bridge cables sweeping from upper-left into turnbuckle sockets
    cable_specs = [
        (4, 1, 16, 18),
        (12, 1, 23, 18),
        (20, 1, 30, 18),
    ]
    for x_top, y_top, x_bot, y_bot in cable_specs:
        # Cable outer contour & shaded steel strands
        c.line(x_top - 1, y_top, x_bot - 1, y_bot, stl[0])
        c.line(x_top + 2, y_top, x_bot + 2, y_bot, stl[0])
        c.line(x_top, y_top, x_bot, y_bot, stl[5])
        c.line(x_top + 1, y_top, x_bot + 1, y_bot, stl[3])
        # Diagonal strand wrap highlights
        for step in range(0, 15, 4):
            sx = x_top + ((x_bot - x_top) * step) // 16
            sy = y_top + ((y_bot - y_top) * step) // 16
            c.px(sx, sy, stl[6])
        # Heavy turnbuckle collar socket on anchor face
        c.outline_rect(x_bot - 2, y_bot, x_bot + 3, y_bot + 7, kur[0])
        c.rect(x_bot - 1, y_bot + 1, x_bot + 2, y_bot + 6, kur[3])
        c.vline(x_bot - 1, y_bot + 1, y_bot + 5, stl[5])
        c.hline(x_bot - 1, x_bot + 2, y_bot + 3, kur[1])

    # Hunter mana-tension telemetry box bolted to lower-right front face (x=28..35, y=26..33)
    c.outline_rect(28, 26, 35, 33, kur[0])
    c.rect(29, 27, 34, 32, R["navy"][2])
    c.rect(30, 28, 33, 30, gls[5])
    c.px(30, 28, gls[6])
    c.px(31, 31, tel[4])
    c.px(33, 31, org[4])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w02-riv-pst (3x3, 48x48, Class A)
# 강변 헌터 감시 초소
# ---------------------------------------------------------------------------
def make_riv_pst() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    nav = R["navy"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    pav = R["pavement"]

    # Ground shadow under stilts
    c.shadow_under(5, 44, 44, 46, kur[0])

    # Elevated steel support stilts & cross-bracing (y=35..45, x=5..42)
    for lx in (6, 17, 30, 40):
        c.rect(lx, 35, lx + 2, 45, stl[1])
        c.vline(lx, 35, 44, stl[4])
        c.rect(lx - 1, 44, lx + 3, 45, pav[1])
    # Cross-bracing X bars
    c.line(8, 36, 17, 43, stl[2])
    c.line(17, 36, 8, 43, stl[3])
    c.line(32, 36, 40, 43, stl[2])
    c.line(40, 36, 32, 43, stl[3])
    # Short steel access steps in center-front (x=19..28, y=36..45)
    c.outline_rect(19, 36, 28, 45, kur[0])
    for sy in (38, 41, 44):
        c.hline(20, 27, sy - 1, stl[5])
        c.hline(20, 27, sy, stl[2])

    # Elevated catwalk deck platform (x=3..44, y=32..36)
    c.outline_rect(3, 32, 44, 36, stl[0])
    c.hline(4, 43, 33, stl[5])
    c.hline(4, 43, 34, stl[3])
    c.hline(4, 43, 35, kur[2])

    # Prefab Navy-and-White Guard Cabin Body:
    # 3/4 Roof Plane (x=5..42, y=6..14) + Front/Side Cabin Walls (x=6..41, y=15..33)
    # Antenna whip & glowing cyan beacon on roof
    c.vline(10, 1, 7, stl[3])
    c.px(10, 1, tel[5])
    c.outline_rect(34, 3, 38, 7, nav[0])
    c.rect(35, 4, 37, 6, gls[5])
    c.px(35, 4, wht[6])

    # 3/4 Roof slab with corrugated ribs & compact rooftop HVAC box
    c.outline_rect(5, 6, 42, 14, nav[0])
    fill_bevel_plane(c, 6, 7, 41, 12, cwh, 4, seam_step=5, vertical_seams=True)
    c.hline(6, 41, 7, wht[6])
    c.hline(6, 41, 13, nav[3])  # navy roof fascia trim
    # Rooftop mini AC condenser (x=15..25, y=5..10)
    c.outline_rect(15, 5, 25, 10, stl[0])
    c.rect(16, 6, 24, 8, cwh[4])
    c.hline(16, 24, 6, wht[6])
    c.rect(17, 7, 20, 8, kur[2])  # fan grille
    c.hline(16, 24, 9, stl[3])

    # Main Cabin Elevation (x=6..41, y=15..33)
    c.outline_rect(6, 15, 41, 33, nav[0])
    fill_bevel_plane(c, 7, 15, 40, 32, nav, 2)
    # Crisp white corner & mullion pilasters
    c.rect(7, 15, 9, 32, cwh[4])
    c.vline(7, 15, 32, wht[6])
    c.rect(38, 15, 40, 32, cwh[2])

    # Wrap-around panoramic observation windows (y=17..25)
    # Left window bay (x=10..24)
    c.outline_rect(10, 17, 24, 25, kur[0])
    fill_bevel_plane(c, 11, 18, 23, 24, gls, 3)
    # Interior radar monitor glow & diagonal glass reflection
    c.rect(13, 21, 17, 23, tel[3])
    c.hline(14, 16, 22, tel[5])
    c.line(12, 18, 16, 22, gls[6])
    c.line(18, 18, 21, 21, gls[5])
    c.vline(17, 18, 24, kur[1])  # window mullion

    # Right sliding cabin door with upper window (x=26..36, y=17..32)
    c.outline_rect(26, 17, 36, 32, kur[0])
    c.rect(27, 18, 35, 31, cwh[3])
    c.vline(27, 18, 31, cwh[5])
    c.outline_rect(28, 19, 34, 24, nav[0])
    c.rect(29, 20, 33, 23, gls[4])
    c.px(29, 20, gls[6])
    c.px(34, 26, kur[1])  # door handle
    # Blue Hunter Association stripe across lower cabin (y=27..29)
    c.rect(10, 27, 24, 29, blu[3])
    c.hline(10, 24, 27, gls[5])
    # Mini gold/orange shield emblem
    c.rect(16, 27, 18, 29, org[4])
    c.px(17, 28, org[5])

    # Front safety handrail + orange rescue lifebuoy hung on left rail (x=3..16, y=28..34)
    for px_post in (4, 16, 31, 43):
        c.vline(px_post, 27, 33, stl[4])
    c.hline(4, 18, 27, stl[5])
    c.hline(30, 43, 27, stl[5])

    # Circular orange-and-white life ring on left rail (cx=10, cy=30, r=3)
    c.ellipse(10, 30, 3.2, 3.2, org[3])
    c.ellipse(10, 30, 2.4, 2.4, org[4])
    c.ellipse(10, 30, 1.3, 1.3, nav[2])
    for wx, wy in ((10, 27), (10, 33), (7, 30), (13, 30)):
        c.px(wx, wy, wht[6])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w02-riv-buy (3x2, 48x32, Class B)
# 수중 마력 탐지 부표 랙
# ---------------------------------------------------------------------------
def draw_sonar_buoy(c: Canvas, cx: int, y_top: int) -> None:
    """Draw a plump 3/4 cylindrical bright-orange mana-sonar river buoy (width 13px)."""
    org = R["orange"]
    red = R["red"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    wht = R["white"]

    # Top strobe beacon mast (y_top..y_top+3)
    c.vline(cx, y_top + 1, y_top + 4, stl[4])
    c.rect(cx - 1, y_top, cx + 1, y_top + 1, tel[5])
    c.px(cx - 1, y_top, wht[6])

    # 3/4 Upper solar/telemetry collar cap ellipse (y_top+4..y_top+8)
    c.ellipse(cx, y_top + 6, 4.5, 2.2, kur[0])
    c.ellipse(cx, y_top + 6, 3.6, 1.5, nav[3])
    c.hline(cx - 2, cx + 1, y_top + 5, blu_hi := R["blue"][4])

    # Plump orange float body (x=cx-6..cx+6, y=y_top+8..y_top+20)
    for y in range(y_top + 8, y_top + 21):
        taper = 1 if (y == y_top + 8 or y >= y_top + 19) else 0
        lx, rx = cx - 6 + taper, cx + 6 - taper
        for x in range(lx, rx + 1):
            dx = x - cx
            if x == lx or x == rx or y == y_top + 20:
                col = org[0] if x > cx else red[1]
            elif y in (y_top + 13, y_top + 14):
                # Glowing cyan mana-sonar transducer ring around waist
                col = tel[5] if dx <= -1 else (gls[5] if dx <= 2 else gls[3])
            elif y == y_top + 12 or y == y_top + 15:
                col = kur[1]
            else:
                if dx <= -3:
                    col = org[4]
                elif dx <= 0:
                    col = org[5]
                elif dx <= 3:
                    col = org[3]
                else:
                    col = org[2]
            c.px(x, y, col)
    # Top-left bright specular glint on orange float shoulder
    c.hline(cx - 4, cx - 1, y_top + 9, org[5])
    c.px(cx - 3, y_top + 9, wht[6])


def make_riv_buy() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]

    # Contact shadow
    c.shadow_under(4, 45, 28, 30, kur[0])

    # Galvanized steel cradle base frame (3/4 rectangular skid deck, x=3..44, y=20..29)
    c.outline_rect(3, 21, 44, 29, stl[0])
    fill_bevel_plane(c, 4, 22, 43, 25, ibu, 5)
    c.hline(4, 43, 22, stl[6])
    c.rect(4, 26, 43, 28, stl[2])
    c.hline(4, 43, 26, stl[4])

    # Back upright rack bar (3/4 depth behind buoys, x=5..42, y=10..21)
    c.rect(5, 10, 7, 22, stl[2])
    c.vline(5, 10, 22, stl[5])
    c.rect(40, 10, 42, 22, stl[1])
    c.vline(40, 10, 22, stl[4])
    c.hline(5, 42, 10, stl[5])
    c.hline(5, 42, 11, stl[2])

    # Draw twin bright-orange sonar-mana river buoys nestled in the rack
    draw_sonar_buoy(c, 15, 3)
    draw_sonar_buoy(c, 32, 3)

    # Front steel retaining bar & center divider clamping across the buoys (y=17..28)
    c.rect(23, 12, 24, 28, stl[3])
    c.vline(23, 12, 28, stl[5])
    c.hline(4, 43, 18, stl[5])
    c.hline(4, 43, 19, stl[2])
    # Front corner posts
    c.rect(3, 16, 5, 29, stl[3])
    c.vline(3, 16, 28, stl[5])
    c.rect(42, 16, 44, 29, stl[2])
    c.vline(42, 16, 28, stl[4])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w02-riv-bot (4x2, 64x32, Class B)
# 구조용 고무보트·모터
# ---------------------------------------------------------------------------
def make_riv_bot() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    org = R["orange"]
    red = R["red"]
    kur = R["kuro"]
    stl = R["steel"]
    pav = R["pavement"]
    cwh = R["coolwhite"]
    wht = R["white"]
    blu = R["blue"]
    gls = R["glass"]

    # Ground contact shadow beneath hull
    c.shadow_under(6, 60, 27, 29, kur[0])

    # 3/4 Top-down Inflatable Rescue Zodiac Boat (bow pointing left x=4, stern & outboard right x=55..61)
    # Outer pontoon ring footprint: y=5..27
    for y in range(5, 28):
        # Tapered bow on the left (x0 shifts right near top & bottom)
        dy_mid = abs(y - 16)
        if dy_mid >= 10:
            x0 = 15
        elif dy_mid >= 8:
            x0 = 11
        elif dy_mid >= 6:
            x0 = 8
        elif dy_mid >= 3:
            x0 = 6
        else:
            x0 = 4
        x1 = 53
        for x in range(x0, x1 + 1):
            c.px(x, y, org[3])

    # Sculpt recessed 3/4 slatted aluminum/composite interior deck (x=15..50, y=10..21)
    c.outline_rect(14, 10, 50, 21, kur[1])
    fill_bevel_plane(c, 15, 11, 49, 20, pav, 3, seam_step=4, vertical_seams=True)
    # Interior shadow cast from upper pontoon
    c.hline(15, 49, 11, pav[1])
    c.hline(15, 49, 12, pav[2])

    # Shade upper (far) pontoon tube (y=5..10) & lower (near) pontoon tube (y=21..27) + bow nose
    for x in range(4, 54):
        for y in range(5, 28):
            if c.get_a(x, y) == 0:
                continue
            # Check if inside deck
            if 14 <= x <= 50 and 10 <= y <= 21:
                continue
            is_border = (
                c.get_a(x - 1, y) == 0
                or c.get_a(x + 1, y) == 0
                or c.get_a(x, y - 1) == 0
                or c.get_a(x, y + 1) == 0
            )
            if is_border:
                c.px(x, y, kur[0] if y >= 24 else red[0])
            else:
                # Pontoon cylinder shading + black rubber baffle seams at x=22, 34, 45
                if x in (22, 34, 45):
                    c.px(x, y, kur[2] if y < 16 else kur[1])
                elif y <= 7:
                    c.px(x, y, org[5])
                elif y <= 9:
                    c.px(x, y, org[3])
                elif y in (22, 23):
                    c.px(x, y, org[5])  # sunlit top crest of near tube
                elif y == 24:
                    c.px(x, y, kur[1])  # heavy dark rubber rub-strake along front flank!
                elif y == 25:
                    c.px(x, y, org[3])
                elif y >= 26:
                    c.px(x, y, org[1])
                else:
                    # Bow nose shading
                    c.px(x, y, org[5] if y < 16 else org[3])

    # White grab-line rope & reflective rescue patches along pontoons
    for rx in range(18, 48, 6):
        c.px(rx, 6, wht[6])
        c.px(rx + 1, 6, cwh[4])
        c.px(rx, 23, wht[6])
        c.px(rx + 1, 23, cwh[4])
    # Bow dark rubber bumper patch (x=4..8, y=14..18)
    c.rect(5, 14, 7, 18, kur[2])
    c.px(6, 15, stl[4])

    # Two marine plywood/aluminum thwart benches + orange rescue kit bag inside deck
    for bx in (24, 39):
        c.outline_rect(bx, 10, bx + 4, 21, kur[1])
        c.rect(bx + 1, 11, bx + 3, 20, stl[4])
        c.vline(bx + 1, 11, 20, stl[6])
    # Waterproof white/blue medical/mana rescue case on deck (x=29..36, y=13..18)
    c.outline_rect(29, 13, 36, 18, kur[0])
    c.rect(30, 14, 35, 17, cwh[4])
    c.hline(31, 34, 15, blu[3])
    c.px(32, 15, gls[6])

    # Aluminum oar strapped along top pontoon (x=19..46, y=7..8)
    c.hline(19, 41, 7, stl[5])
    c.rect(41, 6, 46, 8, kur[2])
    c.hline(42, 45, 7, org[4])

    # Heavy transom board (x=51..53, y=9..23) + Outboard Motor on right (x=54..61, y=11..25)
    c.outline_rect(50, 9, 53, 23, kur[0])
    c.rect(51, 10, 52, 22, stl[2])
    # Tiller arm extending into boat
    c.hline(46, 54, 14, kur[1])
    c.hline(46, 49, 13, kur[3])
    # Outboard cowling head (3/4 boxy marine motor)
    c.outline_rect(54, 11, 61, 20, kur[0])
    c.rect(55, 12, 60, 15, kur[4])
    c.hline(55, 60, 12, stl[5])  # top cowling shine
    c.rect(55, 16, 60, 19, kur[2])
    c.hline(56, 59, 16, blu[4])  # Hunter marine blue stripe
    # Lower leg & propeller skeg (x=56..59, y=21..26)
    c.rect(56, 21, 58, 25, kur[1])
    c.vline(56, 21, 24, stl[3])
    c.rect(59, 22, 60, 25, stl[4])  # propeller blades

    return c


# ---------------------------------------------------------------------------
# 5. hg-w02-riv-gat (4x2, 64x32, Class B)
# 교량 차량 차단 게이트
# ---------------------------------------------------------------------------
def make_riv_gat() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    nav = R["navy"]
    stl = R["steel"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    red = R["red"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]

    # Ground contact shadows under concrete base islands & boom
    c.shadow_under(3, 19, 27, 29, kur[0])
    c.shadow_under(51, 61, 26, 28, kur[0])
    c.shadow_under(18, 52, 27, 28, pav[1])

    # Left Heavy Motorized Pedestal Housing (x=3..17, y=6..28)
    # Concrete base pad
    c.outline_rect(2, 23, 18, 28, pav[0])
    c.rect(3, 24, 17, 25, con[4])
    c.rect(3, 26, 17, 27, con[2])
    # Pedestal tower (3/4 top cap y=6..10, front housing y=11..23)
    c.outline_rect(4, 6, 16, 23, nav[0])
    c.rect(5, 7, 15, 10, nav[4])
    c.hline(5, 15, 7, cwh[4])
    fill_bevel_plane(c, 5, 11, 15, 22, nav, 2)
    c.hline(5, 15, 11, nav[4])
    # Crimson emergency strobe dome on top of pedestal (x=8..12, y=2..6)
    c.outline_rect(8, 2, 12, 6, red[0])
    c.rect(9, 3, 11, 5, red[4])
    c.px(9, 3, red[5])
    c.px(10, 3, wht[6])
    # Cyan Hunter RFID scanner panel on pedestal front
    c.outline_rect(6, 13, 10, 17, kur[0])
    c.rect(7, 14, 9, 16, gls[5])
    c.px(7, 14, tel[5])

    # Right Steel Catch-Post & Concrete Pad (x=52..61, y=11..27)
    c.outline_rect(51, 22, 61, 27, pav[0])
    c.rect(52, 23, 60, 24, con[4])
    c.rect(52, 25, 60, 26, con[2])
    c.outline_rect(53, 11, 59, 23, stl[0])
    c.rect(54, 12, 58, 14, stl[5])
    c.rect(54, 15, 58, 22, stl[3])
    c.vline(54, 12, 22, stl[6])
    # Orange hazard reflector on catch post
    c.rect(55, 17, 57, 19, org[4])

    # Reinforced Dual-Beam Highway Blockade Boom Arm (x=13..56, y=13..24)
    # Upper main red-and-white striped boom (y=13..17)
    c.outline_rect(13, 13, 56, 17, kur[0])
    for x in range(14, 56):
        band = ((x - 14) // 4) % 2 == 0
        c.px(x, 14, red[4] if band else wht[6])
        c.px(x, 15, red[3] if band else cwh[4])
        c.px(x, 16, red[1] if band else cwh[2])

    # Folding vertical anti-ram steel skirt lattice + lower rail (x=18..51, y=18..24)
    c.hline(18, 51, 23, stl[4])
    c.hline(18, 51, 24, kur[1])
    for sx in range(20, 51, 5):
        c.vline(sx, 18, 23, stl[3])
        c.vline(sx + 1, 18, 23, kur[1])
    # Center glowing red LED "STOP" warning light pods mounted on boom
    for lx in (27, 39):
        c.outline_rect(lx, 14, lx + 3, 17, red[0])
        c.rect(lx + 1, 15, lx + 2, 16, red[5])

    # Heavy circular pivot hub bolt on pedestal (cx=12, cy=16)
    c.outline_rect(11, 14, 15, 18, kur[0])
    c.rect(12, 15, 14, 17, stl[4])
    c.px(12, 15, stl[6])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w02-riv-lgt (3x3, 48x48, Class A)
# 강변 쌍둥이 투광기 삼각대
# ---------------------------------------------------------------------------
def draw_flood_head(c: Canvas, x0: int, y0: int) -> None:
    """Draw one 16x12 3/4 die-cast LED rescue floodlight head at (x0..x0+15, y0..y0+11)."""
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    org = R["orange"]

    # 3/4 Top heatsink housing plane (y0..y0+3)
    c.outline_rect(x0, y0, x0 + 15, y0 + 11, kur[0])
    c.rect(x0 + 1, y0 + 1, x0 + 14, y0 + 3, kur[4])
    for fx in range(x0 + 2, x0 + 14, 2):
        c.vline(fx, y0 + 1, y0 + 2, stl[5])
    # Front heavy bezel & bright dual-row LED emitter array (y0+4..y0+10)
    c.rect(x0 + 1, y0 + 4, x0 + 14, y0 + 10, kur[2])
    c.outline_rect(x0 + 2, y0 + 5, x0 + 13, y0 + 9, stl[1])
    c.rect(x0 + 3, y0 + 6, x0 + 12, y0 + 8, gls[6])
    # Dazzling pure-white LED emitter cores
    for lx in (x0 + 4, x0 + 7, x0 + 10):
        c.rect(lx, y0 + 6, lx + 1, y0 + 7, wht[6])
    c.hline(x0 + 3, x0 + 12, y0 + 8, cwh[4])
    # Orange side tilt-lock knob
    c.px(x0, y0 + 7, org[4])
    c.px(x0 + 15, y0 + 7, org[3])


def make_riv_lgt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    kur = R["kuro"]
    org = R["orange"]
    gls = R["glass"]

    # Ground contact shadow beneath wide tripod stance
    c.shadow_under(7, 42, 43, 45, kur[0])

    # Wide-stance heavy steel tripod legs radiating from collar (cx=23..24, y=28)
    # Back-right leg
    c.line(24, 29, 36, 40, kur[1])
    c.line(25, 29, 37, 40, stl[3])
    # Front-left leg
    c.line(22, 29, 9, 44, kur[0])
    c.line(23, 29, 10, 44, stl[5])
    c.line(23, 30, 11, 44, kur[2])
    # Front-right leg
    c.line(24, 30, 38, 44, stl[4])
    c.line(25, 29, 39, 44, kur[0])
    # Center spreader struts (y=37)
    c.hline(15, 33, 37, stl[3])
    c.hline(15, 33, 38, kur[1])

    # Rubber tripod foot pads + bright orange ballast sandbags draped across legs
    for fx, fy in ((8, 43), (37, 43), (35, 39)):
        c.rect(fx, fy, fx + 3, fy + 1, kur[1])
        c.hline(fx, fx + 2, fy, stl[4])
    # Orange ballast sandbag over spreader/left leg (x=12..19, y=38..42)
    c.outline_rect(12, 38, 19, 42, org[0])
    c.rect(13, 39, 18, 41, org[3])
    c.hline(13, 18, 39, org[4])

    # Central telescoping chrome & dark-steel mast (x=22..25, y=16..38)
    c.outline_rect(22, 24, 25, 38, kur[0])
    c.vline(23, 25, 37, stl[5])
    c.vline(24, 25, 37, kur[3])
    # Upper chrome mast tube (x=23..24, y=16..24)
    c.vline(23, 16, 24, stl[6])
    c.vline(24, 16, 24, stl[3])
    # Orange locking collar clamp at y=24..25
    c.rect(21, 24, 26, 25, org[4])
    c.px(21, 24, org[5])

    # Horizontal steel T-bar crossbar (x=7..40, y=15..17)
    c.outline_rect(7, 15, 40, 17, kur[0])
    c.hline(8, 39, 16, stl[5])
    # U-brackets mounting the twin floodlights
    for bx in (13, 33):
        c.vline(bx - 3, 12, 15, stl[3])
        c.vline(bx + 4, 12, 15, stl[2])

    # Twin High-Output 3/4 LED Floodlight Heads (left x=6..21, right x=26..41, y=3..14)
    draw_flood_head(c, 6, 3)
    draw_flood_head(c, 26, 3)

    # Coiled power cable & waterproof orange distribution box at base (x=25..32, y=40..44)
    c.line(21, 18, 22, 23, kur[1])
    c.line(25, 35, 27, 40, kur[1])
    c.outline_rect(26, 40, 32, 44, kur[0])
    c.rect(27, 41, 31, 43, org[4])
    c.px(28, 42, gls[6])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w02-riv-pol (2x3, 32x48, Class A)
# 수위·마력 계측기 기둥
# ---------------------------------------------------------------------------
def make_riv_pol() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    org = R["orange"]

    # Ground contact shadow
    c.shadow_under(8, 26, 44, 46, kur[0])

    # Concrete octagonal/square footing pedestal (x=8..23, y=38..45)
    c.outline_rect(8, 38, 23, 45, pav[0])
    c.rect(9, 39, 22, 41, con[5])
    c.hline(9, 22, 39, con[6])
    c.rect(9, 42, 22, 44, con[2])
    # Steel base flange & anchor bolts
    c.outline_rect(12, 36, 19, 39, stl[0])
    c.rect(13, 37, 18, 38, stl[4])

    # Main galvanized vertical mast (x=14..17, y=11..36)
    c.outline_rect(14, 11, 17, 36, stl[0])
    c.vline(15, 12, 35, stl[6])
    c.vline(16, 12, 35, stl[3])

    # Attached graduated river water-level gauge staff on left of pole (x=10..12, y=22..37)
    c.outline_rect(10, 22, 12, 37, kur[0])
    for gy in range(23, 37):
        c.px(11, gy, cwh[5] if (gy % 2 == 0) else blu[3])
    c.hline(12, 14, 25, stl[3])
    c.hline(12, 14, 33, stl[3])

    # Angled 3/4 Solar Panel Array at top of pole (x=6..25, y=3..12)
    # Mini anemometer wind-cup sensor sticking up on right (x=22..25, y=1..5)
    c.vline(23, 1, 5, stl[4])
    c.hline(21, 25, 2, stl[5])
    c.px(21, 2, kur[2])
    c.px(25, 2, kur[2])

    c.outline_rect(6, 4, 24, 12, kur[0])
    c.hline(7, 23, 4, stl[6])  # bright aluminum solar frame top rim
    fill_bevel_plane(c, 7, 5, 23, 11, nav, 2)
    # Photovoltaic cell grid + blue sky sheen
    for sx in (11, 15, 19):
        c.vline(sx, 5, 11, blu[4])
    c.hline(7, 23, 8, blu[4])
    c.line(8, 6, 13, 10, gls[5])
    c.px(9, 6, gls[6])

    # Mid-pole Blue Sensor Telemetry Enclosure Box (x=13..24, y=17..29)
    c.outline_rect(13, 17, 24, 29, nav[0])
    # 3/4 top rain hood of sensor box (y=17..19)
    c.rect(14, 18, 23, 19, blu[4])
    c.hline(14, 23, 18, blu[5])
    # Front door of telemetry box (y=20..28)
    c.rect(14, 20, 23, 28, blu[2])
    c.vline(14, 20, 28, blu[3])
    # Glowing cyan mana/water telemetry OLED screen + status LEDs
    c.outline_rect(15, 21, 21, 25, kur[0])
    c.rect(16, 22, 20, 24, gls[4])
    c.px(16, 23, tel[5])
    c.px(17, 22, tel[5])
    c.px(18, 23, gls[6])
    c.px(19, 22, tel[5])
    c.px(16, 27, tel[4])
    c.px(18, 27, org[4])
    # Armored sensor conduit pipe running down right side into river probe
    c.vline(21, 29, 38, stl[3])
    c.vline(22, 29, 38, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w02-riv-box (3x2, 48x32, Class C)
# 구명조끼·구조 로프 보관함
# ---------------------------------------------------------------------------
def make_riv_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    org = R["orange"]
    red = R["red"]
    mapl = R["maple"]
    cwh = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    blu = R["blue"]

    # Ground contact shadow
    c.shadow_under(5, 44, 27, 29, kur[0])

    # Galvanized steel skid feet raising box off wet concrete (y=25..28)
    for fx in (7, 31):
        c.outline_rect(fx, 25, fx + 5, 28, kur[0])
        c.rect(fx + 1, 26, fx + 4, 27, stl[3])

    # Main Bright-Orange Molded FRP Rescue Locker Chest (x=4..38, y=5..26)
    # 3/4 Ribbed Sloped Hinged Lid Plane (x=4..38, y=5..13)
    c.outline_rect(4, 5, 38, 13, red[0])
    for y in range(6, 13):
        col = org[5] if y <= 8 else (org[4] if y <= 11 else org[3])
        c.hline(5, 37, y, col)
    # Molded structural weather ribs on lid top plane
    for rx in (10, 17, 24, 31):
        c.vline(rx, 6, 11, org[5])
        c.vline(rx + 1, 6, 11, org[2])
    c.hline(5, 37, 6, wht[6])  # crisp top-left specular edge highlight
    c.hline(5, 37, 13, mapl[2])  # lid overhang lip seam

    # Front Locker Elevation (x=5..37, y=14..26)
    c.outline_rect(5, 14, 37, 26, red[0])
    for y in range(14, 26):
        c.hline(6, 36, y, org[3] if y < 21 else org[2])
    c.vline(6, 14, 25, org[4])
    c.hline(6, 36, 14, mapl[1])  # shadow directly beneath lid lip

    # Crisp white reflective stripe & rescue cross/wave emblem across front (x=7..35, y=17..21)
    c.rect(7, 18, 35, 21, cwh[5])
    c.hline(7, 35, 18, wht[6])
    c.hline(7, 35, 21, cwh[3])
    # Blue & orange rescue vest/cross emblem in center (x=18..24, y=17..22)
    c.outline_rect(18, 17, 24, 22, blu[1])
    c.rect(19, 18, 23, 21, blu[3])
    c.hline(20, 22, 19, wht[6])
    c.vline(21, 18, 21, wht[6])

    # Twin stainless toggle latches (x=11, x=30, y=13..16)
    for lx in (11, 30):
        c.outline_rect(lx, 13, lx + 2, 16, kur[0])
        c.vline(lx + 1, 14, 15, stl[6])

    # Classic Circular Orange-and-White Life-Ring Buoy mounted on right side bracket (cx=40, cy=18)
    c.rect(37, 12, 40, 13, stl[3])  # upper hook bracket
    c.ellipse(40, 18, 5.2, 5.6, red[0])
    c.ellipse(40, 18, 4.3, 4.7, org[4])
    # 4 crisp white reflective quadrants on life-ring
    c.rect(39, 14, 41, 15, wht[6])
    c.rect(39, 21, 41, 22, cwh[5])
    c.rect(36, 17, 37, 19, wht[6])
    c.rect(43, 17, 44, 19, cwh[5])
    # Hollow center of life-ring showing dark bracket & locker wall
    c.ellipse(40, 18, 1.8, 2.0, red[0])
    c.px(40, 18, kur[2])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w02-riv-ral (4x2, 64x32, Class B)
# 교량 강철 가드레일
# ---------------------------------------------------------------------------
def make_riv_ral() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    org = R["orange"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow along bridge deck edge
    c.shadow_under(2, 62, 27, 29, kur[0])

    # Heavy 3/4 Concrete Bridge Curb Plinth (x=1..62, y=20..27)
    c.outline_rect(1, 20, 62, 27, pav[0])
    # Visible 3/4 curb top surface (y=21..23)
    fill_bevel_plane(c, 2, 21, 61, 23, con, 4, seam_step=16, vertical_seams=True)
    c.hline(2, 61, 21, con[6])
    # Vertical curb front face (y=24..26) with drainage scupper slots
    fill_bevel_plane(c, 2, 24, 61, 26, con, 2, seam_step=16, vertical_seams=True)
    for sx in (18, 44):
        c.rect(sx, 25, sx + 3, 26, pav[0])

    # Four Galvanized I-Beam Steel Posts anchored to the concrete curb top (x=6, 22, 38, 54)
    post_xs = (6, 22, 38, 54)
    for px0 in post_xs:
        # Bolted baseplate on curb top
        c.outline_rect(px0 - 1, 19, px0 + 4, 22, stl[0])
        c.rect(px0, 20, px0 + 3, 21, stl[4])
        # Post column + 3/4 top cap (y=5..20)
        c.outline_rect(px0, 5, px0 + 3, 20, stl[0])
        c.hline(px0 + 1, px0 + 2, 6, wht[6])  # bright 3/4 post top cap
        c.vline(px0 + 1, 7, 19, stl[5])
        c.vline(px0 + 2, 7, 19, stl[3])

    # Double Corrugated W-Beam Galvanized Highway Guardrail Bands
    # Upper W-beam (y=8..13) and lower secondary rub-rail (y=15..18)
    # Upper corrugated W-beam (x=1..62, y=8..13)
    c.hline(1, 62, 8, stl[0])
    c.hline(1, 62, 9, stl[6])   # sunlit upper W-crest top plane
    c.hline(1, 62, 10, ibu[5])  # upper crest face
    c.hline(1, 62, 11, stl[2])  # deep recessed center W-channel
    c.hline(1, 62, 12, stl[5])  # lower W-crest highlight
    c.hline(1, 62, 13, stl[1])  # bottom edge contour
    c.vline(1, 8, 13, stl[0])
    c.vline(62, 8, 13, stl[0])

    # Lower secondary box rail (x=1..62, y=15..17)
    c.hline(1, 62, 15, stl[5])
    c.hline(1, 62, 16, ibu[4])
    c.hline(1, 62, 17, stl[1])
    c.vline(1, 15, 17, stl[0])
    c.vline(62, 15, 17, stl[0])

    # Splice bolt clusters & high-visibility highway reflectors at each post
    for idx, px0 in enumerate(post_xs):
        c.rect(px0, 10, px0 + 3, 12, ibu[4])
        # Trapezoidal highway reflector inside W-channel (alternating amber-orange and cyan-white)
        if idx % 2 == 0:
            c.rect(px0 + 1, 10, px0 + 2, 11, org[5])
            c.px(px0 + 1, 11, org[3])
        else:
            c.rect(px0 + 1, 10, px0 + 2, 11, gls[6])
            c.px(px0 + 2, 11, gls[4])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w02-riv-wet (3x2, 48x32, Class D, decal=true)
# 젖은 교량 콘크리트 바닥
# ---------------------------------------------------------------------------
def make_riv_wet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    pav = R["pavement"]
    lan = R["lane"]
    til = R["tile"]
    gls = R["glass"]

    # Walkable low-contrast irregular damp concrete bridge deck patch (no harsh rectangular border!)
    for y in range(3, 29):
        for x in range(3, 45):
            # Organic weathered concrete slab footprint with rounded irregular edges
            dx = (x - 23.5) / 20.5
            dy = (y - 15.5) / 12.5
            wobble = 0.08 * (((x * 7 + y * 13) % 5) - 2) / 2.0
            if dx * dx + dy * dy + wobble > 1.0:
                continue
            # Calm low-contrast damp concrete base (tarmac[2..4] + pavement[2])
            grain = ((x // 2) * 5 + (y // 2) * 9) % 7
            col = tar[3] if grain < 4 else (tar[4] if grain < 6 else tar[2])
            c.px(x, y, col)

    # Steel bridge expansion joint seam running horizontally across y=10..11 with subtle tooth ticks
    for x in range(6, 42):
        if c.get_a(x, 10) == 255 and c.get_a(x, 11) == 255:
            c.px(x, 10, tar[1] if (x % 3 != 0) else pav[2])
            c.px(x, 11, pav[2] if (x % 3 != 0) else tar[4])

    # Weathered painted highway dashed lane stripe (calm lane[4..5], x=8..23 and x=30..41, y=20..22)
    for sx0, sx1 in ((8, 22), (30, 40)):
        for y in range(20, 23):
            for x in range(sx0, sx1 + 1):
                if c.get_a(x, y) == 255 and ((x * 3 + y * 5) % 9 != 0):
                    c.px(x, y, lan[5] if y == 20 else lan[3])

    # Irregular shallow rainwater puddle in center-right reflecting cool river sky (low-contrast calm tile/glass)
    for y in range(13, 25):
        for x in range(15, 37):
            dx = (x - 25.5) / 10.0
            dy = (y - 18.0) / 5.2
            lobe = -0.18 if (x > 27 and y > 18) else (0.12 if (x < 20 and y > 20) else 0.0)
            dist = dx * dx + dy * dy + lobe
            if dist <= 0.92 and c.get_a(x, y) == 255:
                if dist > 0.72:
                    c.px(x, y, tar[1])  # wet darkened concrete rim
                elif dist > 0.35:
                    c.px(x, y, til[2])
                else:
                    c.px(x, y, til[3])
    # Subtle 2-3px horizontal sky reflection glints on puddle surface
    c.hline(21, 24, 16, gls[4])
    c.hline(26, 28, 18, til[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-riv-anc", 3, 3, "Class A", make_riv_anc),
    ("hg-w02-riv-pst", 3, 3, "Class A", make_riv_pst),
    ("hg-w02-riv-buy", 3, 2, "Class B", make_riv_buy),
    ("hg-w02-riv-bot", 4, 2, "Class B", make_riv_bot),
    ("hg-w02-riv-gat", 4, 2, "Class B", make_riv_gat),
    ("hg-w02-riv-lgt", 3, 3, "Class A", make_riv_lgt),
    ("hg-w02-riv-pol", 2, 3, "Class A", make_riv_pol),
    ("hg-w02-riv-box", 3, 2, "Class C", make_riv_box),
    ("hg-w02-riv-ral", 4, 2, "Class B", make_riv_ral),
    ("hg-w02-riv-wet", 3, 2, "Class D (decal)", make_riv_wet),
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
    cell_w, cell_h = 300, 286
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b09 Han River Bridge Blockade (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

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
