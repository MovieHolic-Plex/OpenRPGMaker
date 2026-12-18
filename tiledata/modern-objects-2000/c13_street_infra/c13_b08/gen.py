#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c13_b08
도로 공사·안전·맨홀 작업·우회 시설 10종
1-Pass blank-slate pixel art generator locked 100% to fable-city.json.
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, color)

    def vline(x_self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            x_self.set(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, color)


def draw_beacon(c: Canvas, cx: int, y_top: int) -> None:
    """Flashing amber warning beacon with crisp 3/4 housing & glowing lens."""
    Y = PAL["yellow"]
    O = PAL["orange"]
    K = PAL["kuro"]
    c.hline(cx - 1, cx + 1, y_top, O[2])
    c.set(cx - 2, y_top + 1, O[2])
    c.set(cx - 1, y_top + 1, Y[5])
    c.set(cx, y_top + 1, Y[4])
    c.set(cx + 1, y_top + 1, O[4])
    c.set(cx + 2, y_top + 1, O[1])

    c.set(cx - 2, y_top + 2, O[3])
    c.set(cx - 1, y_top + 2, Y[4])
    c.set(cx, y_top + 2, O[4])
    c.set(cx + 1, y_top + 2, O[3])
    c.set(cx + 2, y_top + 2, O[1])

    c.set(cx - 2, y_top + 3, O[2])
    c.set(cx - 1, y_top + 3, O[3])
    c.set(cx, y_top + 3, O[3])
    c.set(cx + 1, y_top + 3, O[2])
    c.set(cx + 2, y_top + 3, O[0])

    c.hline(cx - 2, cx + 2, y_top + 4, K[2])
    c.set(cx - 2, y_top + 4, K[3])
    c.set(cx + 2, y_top + 4, K[0])
    c.hline(cx - 1, cx + 1, y_top + 5, K[1])


# ---------------------------------------------------------------------------
# 1. mo2k-c13-roadwork-barric (48x32, Class C)
#    도로공사 노란 A형 바리케이드 2개
# ---------------------------------------------------------------------------
def gen_roadwork_barric() -> Image.Image:
    c = Canvas(48, 32)
    Y = PAL["yellow"]
    K = PAL["kuro"]
    S = PAL["steel"]
    A = PAL["asphalt"]
    B = PAL["blue"]
    W = PAL["white"]

    def draw_one_barricade(x0: int, x1: int, beacon_x: int) -> None:
        # Ground contact shadows under back & front A-legs + rail projection
        c.hline(x0 + 1, x1 + 1, 29, A[0])
        c.hline(x0 + 2, x1, 28, A[1])
        c.hline(x0, x0 + 5, 30, A[0])
        c.hline(x1 - 4, x1 + 1, 30, A[0])

        # Back A-frame legs (3/4 depth offset: inset & higher, darker tone)
        bl_x = x0 + 3
        br_x = x1 - 3
        for y in range(16, 27):
            c.set(bl_x, y, K[2])
            c.set(bl_x + 1, y, K[1])
            c.set(br_x - 1, y, K[2])
            c.set(br_x, y, K[1])
        c.hline(bl_x, bl_x + 1, 27, K[0])
        c.hline(br_x - 1, br_x, 27, K[0])

        # Lower horizontal steel tie-bar between front legs (y=22..23)
        c.hline(x0 + 2, x1 - 2, 22, Y[3])
        c.hline(x0 + 2, x1 - 2, 23, Y[1])
        for sx in range(x0 + 3, x1 - 2, 4):
            c.set(sx, 22, K[2])
            c.set(sx + 1, 23, K[1])

        # Front A-frame legs (brighter yellow/steel tubular uprights extending to y=29)
        fl_x = x0 + 1
        fr_x = x1 - 2
        for y in range(8, 29):
            c.set(fl_x, y, Y[4] if y < 25 else K[3])
            c.set(fl_x + 1, y, Y[2] if y < 25 else K[1])
            c.set(fr_x, y, Y[4] if y < 25 else K[3])
            c.set(fr_x + 1, y, Y[1] if y < 25 else K[0])
        c.hline(fl_x, fl_x + 1, 8, Y[5])
        c.hline(fr_x, fr_x + 1, 8, Y[5])
        c.rect(fl_x - 1, 28, fl_x + 1, 29, K[0])
        c.set(fl_x, 28, K[2])
        c.rect(fr_x, 28, fr_x + 2, 29, K[0])
        c.set(fr_x, 28, K[2])

        # Main top hazard board (y=9..17):
        # 2px 3/4 top edge (y=9..10) + 7px vertical chevron face (y=11..17)
        c.hline(x0, x1, 9, K[2])
        for x in range(x0, x1 + 1):
            stripe = ((x - x0) // 3) % 2 == 0
            c.set(x, 10, Y[5] if stripe else K[4])

        for y in range(11, 18):
            for x in range(x0, x1 + 1):
                if y == 17:
                    c.set(x, y, K[0])
                    continue
                if x == x0 or x == x1:
                    c.set(x, y, K[1])
                    continue
                band = ((x - x0) + (y - 11)) // 3
                if band % 2 == 0:
                    tone = Y[4] if y <= 12 else (Y[3] if y <= 15 else Y[2])
                    c.set(x, y, tone)
                else:
                    tone = K[2] if y <= 12 else (K[1] if y <= 15 else K[0])
                    c.set(x, y, tone)

        # Metallic bolt heads fixing rail to uprights
        c.set(fl_x + 1, 13, S[5])
        c.set(fr_x, 13, S[5])

        # Center blue directional lane-diversion arrow sign (`->`) clipped to lower rail
        mx = (x0 + x1) // 2
        c.rect(mx - 4, 19, mx + 4, 24, K[1])
        c.rect(mx - 3, 20, mx + 3, 23, B[3])
        c.hline(mx - 2, mx + 2, 21, W[6])
        c.set(mx + 1, 20, W[6])
        c.set(mx + 1, 22, W[6])
        c.set(mx + 2, 21, W[6])

        # Flashing amber warning beacon on top
        draw_beacon(c, beacon_x, 3)

    draw_one_barricade(2, 21, 6)
    draw_one_barricade(25, 45, 41)

    # Steel coupling latch linking the two barricades in the middle (x=22..24)
    c.set(22, 13, S[3])
    c.set(23, 14, S[5])
    c.set(24, 13, S[2])
    c.set(22, 14, K[1])
    c.set(24, 14, K[1])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c13-traffic-cones-3 (48x32, Class C)
#    주황 라바콘 3개 & 연결 바
# ---------------------------------------------------------------------------
def gen_traffic_cones_3() -> Image.Image:
    c = Canvas(48, 32)
    O = PAL["orange"]
    R = PAL["red"]
    W = PAL["white"]
    CW = PAL["coolwhite"]
    Y = PAL["yellow"]
    K = PAL["kuro"]
    A = PAL["asphalt"]

    centers = [9, 24, 39]

    # Ground contact shadows under all 3 bases + faint bar shadow
    for cx in centers:
        c.rect(cx - 5, 27, cx + 7, 30, A[0])
        c.hline(cx - 6, cx + 6, 28, A[0])
    c.hline(12, 37, 29, A[1])

    # Heavy 3/4 rubber bases
    for cx in centers:
        c.hline(cx - 5, cx + 5, 23, K[2])
        c.rect(cx - 6, 24, cx + 6, 26, K[2])
        c.hline(cx - 5, cx + 4, 24, K[3])
        c.hline(cx - 4, cx + 4, 25, O[1])
        c.hline(cx - 5, cx + 5, 26, K[3])
        c.hline(cx - 6, cx + 6, 27, K[1])
        c.hline(cx - 5, cx + 5, 28, K[0])
        c.set(cx - 5, 25, K[4])
        c.set(cx + 5, 25, K[1])

    # Telescopic yellow/black striped connector bars
    def draw_bar(x0: int, x1: int, y_bar: int) -> None:
        for x in range(x0, x1 + 1):
            stripe = ((x - x0) // 3) % 2 == 0
            c.set(x, y_bar, Y[5] if stripe else K[3])
            c.set(x, y_bar + 1, Y[3] if stripe else K[1])
            c.set(x, y_bar + 2, Y[1] if stripe else K[0])

    draw_bar(11, 22, 9)
    draw_bar(26, 37, 9)

    # 3 tapered fluorescent-orange cones with dual curved reflective white collars
    for cx in centers:
        for y in range(6, 26):
            t = (y - 6) / 19.0
            half_w = int(round(1.4 + t * 3.3))

            for dx in range(-half_w, half_w + 1):
                x = cx + dx
                curve_y = y - (1 if abs(dx) <= 1 else 0)
                in_reflective = (12 <= curve_y <= 14) or (18 <= curve_y <= 19)

                if dx == -half_w:
                    col = CW[2] if in_reflective else R[1]
                elif dx == half_w:
                    col = CW[0] if in_reflective else O[0]
                else:
                    rel = (dx + half_w) / max(2 * half_w, 1)
                    if in_reflective:
                        if rel < 0.35:
                            col = W[6]
                        elif rel < 0.7:
                            col = W[5]
                        else:
                            col = CW[3]
                    else:
                        if rel < 0.3:
                            col = O[4]
                        elif rel < 0.62:
                            col = O[3]
                        elif rel < 0.85:
                            col = R[3]
                        else:
                            col = R[2]
                c.set(x, y, col)

        c.hline(cx - 1, cx + 1, 5, O[5])
        c.set(cx, 6, R[1])

        # Black/yellow ring loop collar sitting around cone neck at y=9..11
        c.hline(cx - 2, cx + 2, 9, K[3])
        c.set(cx - 3, 10, Y[4])
        c.hline(cx - 2, cx + 2, 10, K[1])
        c.set(cx + 3, 10, Y[3])
        c.hline(cx - 2, cx + 2, 11, K[0])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c13-arrow-board-trl (48x48, Class B)
#    도로공사 이동식 LED 화살표 안내판
#    Class B: deep 3/4 wheeled lower trailer deck/battery box + slim 2px bezel upper LED panel
# ---------------------------------------------------------------------------
def gen_arrow_board_trl() -> Image.Image:
    c = Canvas(48, 48)
    Y = PAL["yellow"]
    O = PAL["orange"]
    K = PAL["kuro"]
    S = PAL["steel"]
    A = PAL["asphalt"]
    B = PAL["blue"]
    N = PAL["navy"]
    R = PAL["red"]

    # Ground contact shadow beneath wheeled trailer, tongue, and stabilizer jacks
    c.rect(5, 42, 44, 46, A[0])
    c.hline(3, 45, 44, A[0])
    c.hline(4, 44, 45, A[1])

    # Rear outrigger legs (3/4 depth offset, higher y=40)
    c.vline(7, 34, 40, S[2])
    c.hline(6, 8, 40, K[1])
    c.vline(40, 34, 40, S[2])
    c.hline(39, 41, 40, K[1])

    # Lower Class-A-style trailer chassis & heavy battery enclosure (x=7..40, y=28..39)
    # 6px visible 3/4 horizontal top deck & battery lid (y=28..33)
    c.rect(8, 28, 39, 33, Y[3])
    c.hline(8, 39, 28, K[1])
    c.hline(9, 38, 29, Y[4])
    # Raised central battery/generator chest on trailer deck (x=15..33, y=27..32)
    c.rect(15, 27, 33, 31, Y[4])
    c.hline(15, 33, 27, K[1])
    c.hline(16, 32, 28, Y[5])
    c.hline(15, 33, 32, Y[2])
    # Small dark-blue solar charger module on left side of deck (x=8..13, y=27..31)
    c.rect(8, 27, 13, 31, S[3])
    c.rect(9, 28, 12, 30, N[2])
    c.set(9, 28, B[4])
    c.set(10, 29, B[3])

    # 1px crisp sunlit front deck edge (y=34)
    c.hline(7, 40, 34, Y[5])
    c.set(7, 34, K[1])
    c.set(40, 34, K[1])

    # Front vertical trailer frame & hazard skirt (y=35..39)
    for y in range(35, 40):
        for x in range(7, 41):
            if y == 39 or x in (7, 40):
                c.set(x, y, K[0])
            else:
                stripe = ((x + y) // 3) % 2 == 0
                c.set(x, y, Y[3] if stripe else K[2])
    # Red LED brake/tail reflectors on trailer corners
    c.rect(8, 36, 10, 37, R[3])
    c.set(9, 36, R[4])
    c.rect(37, 36, 39, 37, R[3])
    c.set(38, 36, R[4])

    # Tow hitch tongue extending front-left (x=2..7, y=36..42) + front jack foot
    c.line(2, 39, 7, 37, S[3])
    c.line(2, 40, 7, 38, S[1])
    c.vline(4, 38, 43, S[3])
    c.rect(3, 43, 5, 44, K[0])

    # Front drop-down stabilizer outriggers on left & right corners
    c.vline(6, 36, 43, S[4])
    c.vline(7, 36, 43, S[2])
    c.hline(5, 8, 43, Y[3])
    c.hline(5, 8, 44, K[0])

    c.vline(40, 36, 43, S[4])
    c.vline(41, 36, 43, S[1])
    c.hline(39, 42, 43, Y[3])
    c.hline(39, 42, 44, K[0])

    # Twin heavy road tires with 3/4 wheel-arch fenders
    for wx in (11, 29):
        c.hline(wx, wx + 7, 35, S[4])
        c.hline(wx - 1, wx + 8, 36, K[1])
        c.rect(wx, 37, wx + 7, 44, K[1])
        c.hline(wx + 1, wx + 6, 37, K[2])
        c.hline(wx + 1, wx + 6, 44, K[0])
        c.vline(wx, 38, 43, K[2])
        c.vline(wx + 7, 38, 43, K[0])
        c.rect(wx + 2, 39, wx + 5, 42, S[4])
        c.set(wx + 2, 39, S[5])
        c.set(wx + 3, 40, K[1])
        c.set(wx + 4, 41, S[2])

    # Telescoping center steel mast & side diagonal struts (y=23..28)
    c.rect(21, 23, 26, 28, S[2])
    c.vline(22, 23, 28, S[5])
    c.vline(23, 23, 28, S[4])
    c.vline(25, 23, 28, S[1])
    c.line(15, 23, 19, 28, K[2])
    c.line(32, 23, 28, 28, K[1])

    # Upper Class B slim LED Matrix Signboard (x=4..43, y=2..23)
    # Strictly proportional 2px slim top bezel/rain hood (y=2..3)
    c.hline(5, 42, 2, K[2])
    c.hline(4, 43, 3, Y[4])
    c.set(4, 3, K[1])
    c.set(43, 3, K[1])

    # Yellow industrial outer frame around dark LED matrix (x=4..43, y=4..23)
    c.rect(4, 4, 43, 23, Y[3])
    c.hline(4, 43, 4, Y[5])
    c.hline(4, 43, 23, K[0])
    c.vline(4, 4, 23, K[1])
    c.vline(5, 5, 22, Y[4])
    c.vline(42, 5, 22, Y[2])
    c.vline(43, 4, 23, K[0])

    for cx, cy in ((5, 4), (41, 4), (5, 22), (41, 22)):
        c.set(cx, cy, K[1])
        c.set(cx + 1, cy, K[1])

    # Matte dark anti-glare LED matrix panel interior (x=6..41, y=5..21)
    c.rect(6, 5, 41, 21, K[0])
    c.hline(6, 41, 5, K[1])

    # Subtle unlit LED matrix grid every 2px
    for gy in range(7, 21, 2):
        for gx in range(8, 40, 2):
            c.set(gx, gy, K[1])

    # 3 uniform ultra-crisp glowing amber LED chevron arrows ( >   >   > )
    chevron_xs = [9, 20, 31]
    for bx in chevron_xs:
        offsets = [
            (0, -6),
            (2, -4),
            (4, -2),
            (6, 0),
            (4, 2),
            (2, 4),
            (0, 6),
        ]
        for ox, oy in offsets:
            lx = bx + ox
            ly = 13 + oy
            c.rect(lx - 1, ly - 1, lx + 1, ly + 1, O[3])
            c.set(lx - 1, ly - 1, O[2])
            c.set(lx + 1, ly + 1, O[2])
            c.set(lx, ly, Y[5])
            c.set(lx - 1, ly, Y[4])
            c.set(lx, ly - 1, Y[4])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c13-manhole-guard (32x32, Class C)
#    맨홀 작업 안전펜스 & 환기 송풍기
# ---------------------------------------------------------------------------
def gen_manhole_guard() -> Image.Image:
    c = Canvas(32, 32)
    Y = PAL["yellow"]
    O = PAL["orange"]
    K = PAL["kuro"]
    S = PAL["steel"]
    C = PAL["concrete"]
    A = PAL["asphalt"]
    R = PAL["red"]
    W = PAL["white"]
    INK = PAL["ink"]

    # Ground contact shadows under 3-sided U-cage, open manhole collar, and blower unit
    c.rect(2, 23, 21, 29, A[0])
    c.rect(21, 22, 30, 27, A[0])
    c.hline(4, 28, 29, A[1])

    # Back panel of yellow folding tubular safety U-cage (x=3..19, y=3..18)
    c.vline(3, 4, 19, Y[4])
    c.vline(4, 4, 19, K[1])
    c.vline(18, 4, 18, Y[4])
    c.vline(19, 4, 18, K[1])
    # Top & middle horizontal safety rails on back panel
    c.hline(3, 19, 4, Y[5])
    c.hline(3, 19, 5, Y[2])
    c.hline(4, 18, 11, Y[4])
    c.hline(4, 18, 12, K[1])
    c.hline(4, 18, 17, Y[3])
    # Vertical safety pickets on back panel
    for px in (8, 14):
        c.vline(px, 6, 17, Y[3])
        c.vline(px + 1, 6, 17, K[1])

    # Crisp red/white warning plaque clipped to back panel (x=8..14, y=6..9)
    c.rect(8, 6, 14, 9, W[5])
    c.hline(8, 14, 6, R[3])
    c.set(10, 8, R[3])
    c.set(12, 8, K[1])

    # Open street manhole cast-iron collar & wide dark subterranean shaft in foreground (cx=11.5, cy=24.0)
    c.ellipse_fill(11.5, 24.0, 8.2, 4.8, K[0])
    c.ellipse_fill(11.5, 23.8, 7.4, 4.1, S[3])
    c.ellipse_fill(11.5, 24.0, 6.0, 3.2, INK[0])
    # Visible 3/4 north concrete shaft lining & yellow safety ladder rung inside open pit!
    for x in range(7, 17):
        c.set(x, 21, C[3] if x < 12 else C[2])
        c.set(x, 22, C[1])
    c.hline(9, 12, 23, Y[4])
    c.set(9, 24, S[2])
    c.set(12, 24, S[2])

    # Left & Right 3/4 side wings of yellow U-cage framing the open manhole without blocking its front!
    # Left wing stepping forward from (3, 5) to (2, 9..26)
    c.line(3, 5, 2, 9, Y[5])
    c.vline(2, 9, 26, Y[5])
    c.vline(3, 9, 26, Y[2])
    c.line(3, 12, 2, 16, Y[4])
    c.hline(2, 3, 26, K[0])

    # Right wing stepping forward from (19, 5) to (20, 9..22)
    c.line(19, 5, 20, 9, Y[4])
    c.vline(20, 9, 21, Y[4])
    c.vline(21, 9, 21, K[1])
    c.hline(20, 21, 22, K[0])

    # Portable axial ventilator blower fan unit on right (x=22..29, y=15..25)
    c.hline(24, 27, 14, K[2])
    c.set(24, 15, K[2])
    c.set(27, 15, K[2])
    c.rect(22, 16, 29, 19, Y[4])
    c.hline(22, 29, 16, K[1])
    c.hline(23, 28, 17, Y[5])
    c.rect(22, 20, 29, 24, Y[2])
    c.rect(23, 20, 28, 23, K[1])
    c.rect(24, 21, 27, 22, S[4])
    c.set(25, 21, K[0])
    c.set(23, 25, K[0])
    c.set(28, 25, K[0])

    # Bright fluorescent-orange flexible ribbed ventilation duct arching over right rail into right half of pit!
    duct_pts = [
        (22, 20), (21, 18), (20, 15), (19, 13), (17, 13),
        (16, 15), (15, 18), (15, 21), (15, 23), (15, 24)
    ]
    for i, (dx, dy) in enumerate(duct_pts):
        rib = (i % 2 == 0)
        c.rect(dx - 1, dy - 1, dx + 1, dy + 1, O[3] if rib else R[3])
        c.set(dx - 1, dy - 1, O[5] if rib else O[4])
        c.set(dx, dy - 1, O[4] if rib else O[3])
        c.set(dx + 1, dy + 1, K[1] if rib else O[0])
    # Cuff plunging down into the dark open shaft on right side (leaving x=6..13 dark shaft + ladder wide open!)
    c.hline(14, 16, 25, O[1])
    c.hline(14, 16, 26, INK[0])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c13-temp-traffic-lt (32x48, Class C)
#    공사구간 이동식 태양광 임시신호등
# ---------------------------------------------------------------------------
def gen_temp_traffic_lt() -> Image.Image:
    c = Canvas(32, 48)
    Y = PAL["yellow"]
    O = PAL["orange"]
    R = PAL["red"]
    G = PAL["green"]
    T = PAL["teal"]
    B = PAL["blue"]
    N = PAL["navy"]
    GL = PAL["glass"]
    K = PAL["kuro"]
    S = PAL["steel"]
    A = PAL["asphalt"]

    # Ground contact shadow beneath wheeled battery cart
    c.rect(5, 42, 27, 46, A[0])
    c.hline(4, 28, 44, A[0])
    c.hline(6, 26, 46, A[1])

    # Lower heavy wheeled yellow battery cart base (x=8..23, y=33..43)
    # 5px 3/4 horizontal top lid (y=33..37)
    c.rect(8, 33, 23, 37, Y[3])
    c.hline(8, 23, 33, K[1])
    c.hline(9, 22, 34, Y[4])
    c.rect(13, 34, 18, 36, S[2])
    c.hline(14, 17, 34, S[4])
    # 1px sunlit front lip of battery box (y=38)
    c.hline(8, 23, 38, Y[5])
    # Front vertical battery cabinet face (y=39..43) with hazard chevron band
    c.rect(8, 39, 23, 43, Y[2])
    c.hline(8, 23, 43, K[0])
    c.vline(8, 34, 43, K[1])
    c.vline(23, 34, 43, K[0])
    for x in range(9, 23):
        stripe = ((x - 9) // 2) % 2 == 0
        c.set(x, 40, Y[4] if stripe else K[1])
        c.set(x, 41, Y[3] if stripe else K[0])

    # Side push handles & front stabilizer foot
    c.vline(7, 35, 39, S[3])
    c.vline(24, 35, 39, S[2])
    c.rect(14, 43, 17, 45, K[1])
    c.hline(13, 18, 45, K[0])

    # Twin heavy rubber wheels flanking cart
    for wx in (5, 24):
        c.rect(wx, 38, wx + 2, 45, K[1])
        c.vline(wx, 39, 44, K[2])
        c.vline(wx + 2, 39, 44, K[0])
        c.hline(wx, wx + 2, 45, K[0])
        c.set(wx + 1, 41, S[4])
        c.set(wx + 1, 42, S[3])

    # Galvanized telescoping steel mast (x=14..17, y=27..35) + coiled black cord
    for y in range(27, 35):
        c.set(14, y, S[2])
        c.set(15, y, S[5])
        c.set(16, y, S[3])
        c.set(17, y, S[1])
        if y % 2 == 0:
            c.set(13, y, K[1])

    # Vertical Traffic Signal Head with yellow high-vis border (x=10..21, y=9..27)
    c.hline(11, 20, 9, K[2])
    c.hline(10, 21, 10, Y[4])
    c.rect(10, 11, 21, 27, Y[3])
    c.vline(10, 11, 27, Y[4])
    c.vline(21, 11, 27, K[1])
    c.hline(10, 21, 27, K[0])
    c.rect(11, 11, 20, 26, K[0])

    # Top Lens: Glowing Crimson RED
    c.hline(13, 18, 11, K[3])
    c.rect(13, 12, 18, 15, R[2])
    c.rect(14, 12, 17, 15, R[4])
    c.set(14, 13, O[5])
    c.set(15, 13, R[5])

    # Middle Lens: Amber digital countdown / standby
    c.hline(13, 18, 16, K[3])
    c.rect(13, 17, 18, 20, K[1])
    c.set(14, 18, O[3])
    c.set(14, 19, O[3])
    c.set(16, 18, Y[4])
    c.set(17, 18, O[3])
    c.set(17, 19, Y[4])

    # Bottom Lens: Glowing Emerald GREEN
    c.hline(13, 18, 21, K[3])
    c.rect(13, 22, 18, 25, G[2])
    c.rect(14, 22, 17, 25, G[4])
    c.set(14, 23, G[5])
    c.set(15, 23, T[5])

    # Tilted 3/4 Deep-Navy Photovoltaic Solar Panel on top (x=6..25, y=2..8)
    c.rect(6, 2, 25, 7, S[4])
    c.hline(6, 25, 2, S[5])
    c.hline(6, 25, 8, K[1])  # 1px front lower frame thickness
    c.vline(6, 2, 7, S[5])
    c.vline(25, 2, 8, S[1])
    c.rect(7, 3, 24, 6, N[1])
    # Photovoltaic cell grid lines & crisp thin specular glint
    for sx in (11, 15, 20):
        c.vline(sx, 3, 6, B[3])
    c.hline(7, 24, 5, B[2])
    c.line(8, 6, 11, 3, GL[5])
    c.rect(14, 8, 17, 9, S[2])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c13-steel-road-plate (48x32, Class A)
#    도로 굴착 복공판 철판 & 경사받침
# ---------------------------------------------------------------------------
def gen_steel_road_plate() -> Image.Image:
    c = Canvas(48, 32)
    S = PAL["steel"]
    KW = PAL["kawara"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    R = PAL["red"]
    W = PAL["white"]
    K = PAL["kuro"]
    A = PAL["asphalt"]
    INK = PAL["ink"]

    # Ground & excavated trench seam shadow around heavy steel slab (strictly parallel vertical sides!)
    c.rect(2, 8, 45, 29, A[0])
    c.hline(3, 44, 30, A[1])
    c.hline(4, 43, 29, INK[0])

    # Main Class A rectangular steel road-trench deck plate (x=2..44, y=7..28)
    # Top 3/4 horizontal checker-plate surface (x=2..44, y=7..22 -> 16px deep parallel rectangle!)
    c.rect(2, 7, 44, 22, KW[4])
    c.hline(2, 44, 7, S[1])
    c.vline(2, 7, 27, S[1])
    c.vline(44, 7, 27, K[0])

    # Yellow high-visibility safety paint border around outer 2px perimeter
    c.rect(3, 8, 43, 9, Y[3])
    c.hline(3, 42, 8, Y[4])
    c.rect(3, 8, 4, 22, Y[4])
    c.rect(42, 8, 43, 22, Y[2])
    c.rect(3, 21, 43, 22, Y[4])
    for sx in (11, 12, 24, 25, 31):
        c.set(sx, 9, KW[4])
        c.set(sx + 2, 21, S[3])

    # Inner weathered steel plate texture + 2 interlocking 복공판 H-beam plank seams
    c.rect(5, 10, 41, 20, S[3])
    c.hline(5, 41, 14, S[1])
    c.hline(5, 41, 15, S[4])
    c.vline(23, 10, 20, S[2])
    c.vline(24, 10, 20, S[4])

    # Checker-plate diamond tread glints
    for ty in range(10, 21, 2):
        if ty in (14, 15):
            continue
        offset = 0 if (ty // 2) % 2 == 0 else 2
        for tx in range(6 + offset, 41, 4):
            if tx in (23, 24):
                continue
            c.set(tx, ty, S[5])
            c.set(tx + 1, ty, KW[3])

    # Recessed oval lifting-eye slots near corners
    for lx, ly in ((8, 12), (28, 12), (8, 18), (28, 18)):
        c.hline(lx, lx + 2, ly, K[0])
        c.set(lx + 1, ly + 1, S[5])

    # 1px crisp front top edge of the heavy steel slab (y=23)
    c.hline(2, 44, 23, Y[5])
    c.set(2, 23, S[2])
    c.set(44, 23, K[1])

    # Front vertical slab thickness + bolted black/yellow approach ramp (y=24..28 -> 5px front depth)
    c.hline(2, 44, 24, S[2])
    for y in range(25, 29):
        for x in range(2, 45):
            if y == 28 or x in (2, 44):
                c.set(x, y, K[0])
            else:
                stripe = ((x - 3) // 4) % 2 == 0
                if stripe:
                    c.set(x, y, Y[3] if y == 25 else Y[2])
                else:
                    c.set(x, y, K[2] if y == 25 else K[1])
    for bx in (7, 17, 29, 39):
        c.set(bx, 24, S[5])
    c.rect(5, 25, 6, 26, O[4])
    c.set(5, 25, Y[5])
    c.rect(40, 25, 41, 26, O[4])
    c.set(40, 25, Y[5])

    # Warning orange safety cone seated solidly on back-right of the steel plate (x=33..41, y=4..17)
    c.rect(35, 15, 42, 18, KW[2])
    c.rect(33, 14, 41, 16, K[2])
    c.hline(33, 41, 17, K[0])
    c.hline(34, 40, 15, O[1])
    for y in range(4, 16):
        hw = 1 + (y - 4) // 4
        is_ref = 8 <= y <= 10
        for dx in range(-hw, hw + 1):
            px = 37 + dx
            if dx == -hw:
                col = W[4] if is_ref else R[2]
            elif dx == hw:
                col = W[2] if is_ref else O[0]
            else:
                if is_ref:
                    col = W[6] if dx <= 0 else W[5]
                else:
                    col = O[4] if dx < 0 else (O[3] if dx == 0 else R[3])
            c.set(px, y, col)
    c.hline(36, 38, 4, O[5])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c13-cable-ramp-spd (48x16, Class A)
#    노란·검정 고무 과속방지턱·케이블보호
# ---------------------------------------------------------------------------
def gen_cable_ramp_spd() -> Image.Image:
    c = Canvas(48, 16)
    Y = PAL["yellow"]
    O = PAL["orange"]
    K = PAL["kuro"]
    A = PAL["asphalt"]

    # Ground shadow & thick twin utility cables emerging left (x=0..3) and right (x=44..47)
    c.hline(2, 46, 14, A[0])
    c.hline(0, 3, 9, K[2])
    c.hline(0, 3, 10, K[0])
    c.hline(0, 3, 11, O[3])
    c.hline(0, 3, 12, O[1])

    c.hline(44, 47, 9, K[2])
    c.hline(44, 47, 10, K[0])
    c.hline(44, 47, 11, O[3])
    c.hline(44, 47, 12, O[1])

    # Main modular rubber ramp body (x=3..44, y=2..13) — strictly parallel vertical left/right ends!
    for seg in range(6):
        sx0 = 3 + seg * 7
        sx1 = sx0 + 6
        is_yellow = (seg % 2 == 1)

        c.hline(sx0, sx1, 2, K[0])

        # 5px parallel 3/4 top lid & shoulder plane (y=3..7) with hinge seam at y=4
        for x in range(sx0, sx1 + 1):
            c.set(x, 3, Y[3] if is_yellow else K[3])
            c.set(x, 4, Y[2] if is_yellow else K[1])  # flip-top cable trough hinge groove
            c.set(x, 5, Y[5] if is_yellow else K[4])
            c.set(x, 6, Y[4] if is_yellow else K[3])
            c.set(x, 7, Y[3] if is_yellow else K[2])

        for tx in (sx0 + 1, sx0 + 3, sx0 + 5):
            c.set(tx, 6, Y[5] if is_yellow else K[5])

        # 1px crisp front crown edge (y=8)
        c.hline(sx0, sx1, 8, Y[5] if is_yellow else K[4])

        # 5px front sloped approach face (y=9..13) with molded chevron traction ribs
        for y in range(9, 14):
            for x in range(sx0, sx1 + 1):
                if y == 13:
                    c.set(x, y, K[0])
                else:
                    rib = (((x - sx0) + (y - 9)) % 2 == 0)
                    if is_yellow:
                        base = Y[3] if y <= 10 else (Y[2] if y == 11 else Y[1])
                        if rib and y in (9, 10, 11):
                            base = Y[4] if y <= 10 else Y[3]
                        c.set(x, y, base)
                    else:
                        base = K[2] if y <= 10 else K[1]
                        if rib and y in (9, 10, 11):
                            base = K[3] if y <= 10 else K[2]
                        c.set(x, y, base)

        if seg > 0:
            c.vline(sx0, 3, 12, K[0])

    c.vline(3, 2, 13, K[0])
    c.vline(44, 2, 13, K[0])
    c.set(3, 9, K[1])
    c.set(3, 11, K[1])
    c.set(44, 9, K[1])
    c.set(44, 11, K[1])

    for rx in (8, 22, 36):
        c.set(rx, 11, Y[5])
        c.set(rx + 1, 11, O[4])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c13-work-tent-road (32x32, Class A)
#    통신·전력 맨홀작업 팝업 텐트
# ---------------------------------------------------------------------------
def gen_work_tent_road() -> Image.Image:
    c = Canvas(32, 32)
    O = PAL["orange"]
    R = PAL["red"]
    W = PAL["white"]
    CW = PAL["coolwhite"]
    Y = PAL["yellow"]
    B = PAL["blue"]
    K = PAL["kuro"]
    S = PAL["steel"]
    A = PAL["asphalt"]
    INK = PAL["ink"]

    # Ground contact shadow around tent footprint (strictly parallel vertical walls x=3..28!)
    c.rect(3, 27, 30, 30, A[0])
    c.hline(4, 29, 30, A[1])

    # Class A 3/4 Pop-Up Canopy Roof (x=3..28, y=2..10 -> 9px deep 3/4 top!)
    for y in range(2, 11):
        inset = 2 if y == 2 else (1 if y == 3 else 0)
        x0, x1 = 3 + inset, 28 - inset
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0 or x == x1:
                c.set(x, y, O[1] if (x < 11 or x > 20) else CW[1])
                continue
            if x < 11:
                col = O[4] if y <= 6 else O[3]
                if x <= 6 and y <= 6:
                    col = O[5]
            elif x <= 20:
                col = W[6] if y <= 6 else W[5]
                if x >= 18 and y >= 8:
                    col = W[4]
            else:
                col = O[3] if y <= 6 else O[2]
            c.set(x, y, col)

    # Material-matched diagonal tension seams & pitched central apex cap on 3/4 roof
    for i in range(6):
        lx, ly = 4 + i * 2, 10 - i
        rx, ry = 27 - i * 2, 10 - i
        c.set(lx, ly, O[2] if lx < 11 else CW[2])
        c.set(rx, ry, O[1] if rx > 20 else CW[2])
    c.rect(14, 3, 17, 5, O[3])
    c.hline(14, 17, 3, O[5])
    c.hline(14, 17, 5, R[2])

    # 1px crisp front roof eave valance (y=11) + 1px eave shadow (y=12)
    for x in range(3, 29):
        in_white = 11 <= x <= 20
        c.set(x, 11, W[6] if in_white else O[5])
        c.set(x, 12, CW[2] if in_white else R[1])
    c.set(3, 11, O[1])
    c.set(28, 11, O[0])

    # Front Vertical Tent Walls (x=3..28, y=13..28 -> strictly parallel vertical walls!)
    for y in range(13, 29):
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, O[1])
                continue
            if x == 28:
                c.set(x, y, O[0])
                continue
            if y == 28:
                c.set(x, y, K[0])
                continue

            if y <= 16:
                col = W[5] if x < 16 else W[4]
            elif y == 17:
                col = CW[5]  # reflective silver tape band
            elif y <= 23:
                col = O[4] if x < 12 else (O[3] if x < 22 else O[2])
            elif y == 24:
                col = Y[4]  # high-vis yellow reflective tape
            else:
                col = W[4] if x < 16 else W[3]
            c.set(x, y, col)

    # High-vis hazard triangle badge on left & right upper wall panels
    c.set(6, 14, R[3])
    c.hline(5, 7, 15, R[3])
    c.set(6, 15, Y[5])

    c.set(25, 14, R[3])
    c.hline(24, 26, 15, R[2])
    c.set(25, 15, Y[4])

    # Rolled-back zippered center doorway (x=9..22, y=14..28) revealing dark pit & telecom reel
    for y in range(14, 29):
        half_open = min(6, 2 + (y - 14) // 2)
        lx = 15 - half_open
        rx = 16 + half_open
        for x in range(lx + 1, rx):
            c.set(x, y, INK[0] if y >= 22 else K[0])
        c.set(lx, y, O[4])
        c.set(lx + 1, y, R[2])
        c.set(rx, y, O[2])
        c.set(rx - 1, y, R[1])

    # Interior details: warm LED work lantern + yellow manhole rim + coiled blue/orange fiber cable
    c.rect(15, 15, 16, 17, Y[5])
    c.set(14, 16, Y[3])
    c.set(17, 16, Y[3])

    c.hline(12, 19, 24, S[3])
    c.hline(11, 20, 25, Y[3])
    c.hline(12, 19, 26, INK[0])
    c.hline(12, 19, 27, S[2])

    c.rect(17, 20, 19, 23, B[4])
    c.set(18, 21, K[0])
    c.line(15, 26, 17, 22, O[4])

    # Black weighted corner sandbags anchoring tent base
    c.rect(2, 27, 6, 29, K[2])
    c.hline(3, 5, 27, K[3])
    c.hline(2, 6, 29, K[0])

    c.rect(25, 27, 29, 29, K[1])
    c.hline(26, 28, 27, K[2])
    c.hline(25, 29, 29, K[0])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c13-pipe-stack-road (48x32, Class A)
#    상수도 공사 대형 배수관 적재
# ---------------------------------------------------------------------------
def gen_pipe_stack_road() -> Image.Image:
    c = Canvas(48, 32)
    K = PAL["kuro"]
    O = PAL["orange"]
    R = PAL["red"]
    Y = PAL["yellow"]
    S = PAL["steel"]
    WD = PAL["wood"]
    CD = PAL["cedar"]
    A = PAL["asphalt"]
    INK = PAL["ink"]

    # Ground contact shadow beneath timber skids & pipe stack
    c.rect(3, 25, 45, 30, A[0])
    c.hline(4, 44, 30, A[1])

    # Two heavy wooden timber sleepers under stack + orange wheel-chock wedges
    for sx in (10, 31):
        c.rect(sx, 26, sx + 5, 28, CD[3])
        c.hline(sx, sx + 5, 26, CD[5])
        c.hline(sx, sx + 5, 29, WD[1])
        c.rect(sx, 24, sx + 3, 26, O[3])
        c.hline(sx, sx + 2, 24, O[4])
        c.set(sx, 27, WD[2])

    def draw_ribbed_pipe(x0: int, x1: int, y_top: int, diameter: int, is_orange_outer: bool) -> None:
        y_bot = y_top + diameter - 1
        bell_x = x1 - 4

        for x in range(x0, bell_x + 1):
            is_rib = ((x - x0) % 2 == 0)
            for dy in range(diameter):
                y = y_top + dy
                if dy == 0:
                    col = (O[2] if is_rib else O[1]) if is_orange_outer else (K[2] if is_rib else K[1])
                elif dy == 1:
                    col = (O[5] if is_rib else O[4]) if is_orange_outer else (K[6] if is_rib else K[4])
                elif dy == 2:
                    col = (O[4] if is_rib else O[3]) if is_orange_outer else (K[5] if is_rib else K[3])
                elif dy <= diameter - 3:
                    col = (O[3] if is_rib else R[2]) if is_orange_outer else (K[3] if is_rib else K[2])
                elif dy == diameter - 2:
                    col = (R[2] if is_rib else R[1]) if is_orange_outer else (K[2] if is_rib else K[1])
                else:
                    col = O[0] if is_orange_outer else K[0]
                c.set(x, y, col)

        c.vline(x0, y_top + 1, y_bot - 1, O[2] if is_orange_outer else K[2])

        # Flared coupler bell collar (bell_x - 1 .. bell_x + 1)
        for bx in range(bell_x - 1, bell_x + 2):
            for y in range(y_top, y_bot + 1):
                dy = y - y_top
                if dy in (0, diameter - 1):
                    c.set(bx, y, O[1] if is_orange_outer else K[1])
                elif dy in (1, 2):
                    c.set(bx, y, O[5] if is_orange_outer else K[5])
                else:
                    c.set(bx, y, O[3] if is_orange_outer else K[3])

        # Crisp 4px-wide 3/4 elliptical open pipe mouth at right end showing bright orange HDPE inner wall & dark bore
        for y in range(y_top + 1, y_bot):
            c.set(bell_x + 1, y, O[4])
            c.set(bell_x + 2, y, INK[0])
            c.set(bell_x + 3, y, INK[0])
            c.set(x1, y, O[3] if not is_orange_outer else R[2])
        c.hline(bell_x + 1, x1 - 1, y_top, K[2] if not is_orange_outer else O[2])
        c.hline(bell_x + 1, x1 - 1, y_bot, K[0] if not is_orange_outer else O[0])
        c.hline(bell_x + 2, bell_x + 3, y_top + 1, O[3])
        c.hline(bell_x + 2, bell_x + 3, y_bot - 1, O[2])

    # 3+2 back-to-front pyramid of 5 heavy corrugated pipes
    draw_ribbed_pipe(5, 42, 11, 8, False)
    draw_ribbed_pipe(4, 43, 15, 8, False)
    draw_ribbed_pipe(6, 42, 4, 8, True)
    draw_ribbed_pipe(3, 44, 18, 8, False)
    draw_ribbed_pipe(5, 43, 9, 8, False)
    # Crisp dark valley shadow line separating top-front pipe from bottom-front pipe
    c.hline(5, 39, 17, K[0])

    # Two heavy yellow cargo ratchet straps cinching the 5-pipe bundle to the skids
    for sx in (13, 33):
        for y in range(4, 17):
            c.set(sx, y, Y[5] if y <= 11 else Y[4])
            c.set(sx + 1, y, Y[4] if y <= 11 else Y[3])
        for y in range(17, 27):
            c.set(sx, y, Y[3])
            c.set(sx + 1, y, Y[2])
        c.rect(sx, 18, sx + 1, 20, S[4])
        c.set(sx, 18, S[6])
        c.set(sx + 1, 20, S[1])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c13-road-sign-work (32x32, Class C)
#     전방 공사중·우회 삼각 표지 스탠드
# ---------------------------------------------------------------------------
def gen_road_sign_work() -> Image.Image:
    c = Canvas(32, 32)
    O = PAL["orange"]
    R = PAL["red"]
    Y = PAL["yellow"]
    W = PAL["white"]
    K = PAL["kuro"]
    S = PAL["steel"]
    A = PAL["asphalt"]

    # Ground contact shadow tripod triangle on road surface
    c.hline(4, 27, 29, A[0])
    c.hline(6, 25, 28, A[1])
    c.line(15, 25, 6, 29, A[0])
    c.line(16, 25, 25, 29, A[0])

    # Back center tripod leg (3/4 depth offset: visible between splayed front legs, ends higher at y=26)
    c.vline(15, 20, 26, S[2])
    c.vline(16, 20, 26, S[1])
    c.hline(14, 17, 26, K[0])
    # Small yellow ballast sandbag slung neatly on back leg (x=13..18, y=24..25)
    c.rect(13, 24, 18, 25, Y[3])
    c.hline(14, 17, 24, Y[4])

    # Left & right wide-splayed front galvanized steel tripod legs (y=18..29)
    c.line(12, 18, 5, 28, S[5])
    c.line(13, 18, 6, 28, S[2])
    c.rect(4, 28, 6, 29, K[0])

    c.line(18, 18, 25, 28, S[4])
    c.line(19, 18, 26, 28, S[1])
    c.rect(25, 28, 27, 29, K[0])

    # Horizontal cross-brace bar at y=23
    c.hline(9, 22, 23, S[3])

    # Top mast clamp & small amber flasher at apex (x=14..16, y=0..2)
    c.rect(14, 0, 16, 1, O[4])
    c.set(15, 0, Y[5])
    c.hline(14, 16, 2, K[2])

    # Crisp Orange Diamond Roadwork Warning Placard centered at (cx=15, cy=11, rad=9 -> x=6..24, y=2..20)
    cx, cy, rad = 15, 11, 9
    for y in range(cy - rad, cy + rad + 1):
        rem = rad - abs(y - cy)
        for dx in range(-rem, rem + 1):
            x = cx + dx
            dist = abs(dx) + abs(y - cy)
            if dist == rad:
                c.set(x, y, K[1])
            elif dist == rad - 1:
                c.set(x, y, Y[4] if (dx + (y - cy)) <= 0 else O[4])
            else:
                lit = dx + (y - cy)
                if lit < -3:
                    col = O[4]
                elif lit <= 4:
                    col = O[3]
                else:
                    col = R[3]
                c.set(x, y, col)

    # Crisp iconic black "Worker Digging with Shovel" silhouette centered cleanly inside orange diamond
    # Hard-hat head (x=13..14, y=6..7)
    c.rect(13, 6, 14, 7, K[0])
    # Leaning torso (x=12..14, y=9..11)
    c.set(12, 9, K[0])
    c.set(13, 9, K[0])
    c.set(12, 10, K[0])
    c.set(13, 10, K[0])
    c.set(12, 11, K[0])
    c.set(13, 11, K[0])
    # Two planted legs (left leg x=11 y=12..14, right leg x=14 y=12..14)
    c.vline(11, 12, 14, K[0])
    c.set(12, 12, K[0])
    c.vline(14, 12, 14, K[0])
    # Diagonal shovel handle & blade digging into dirt mound on right
    c.line(11, 10, 16, 13, K[0])
    c.set(16, 14, K[0])
    # Triangular dirt mound on right (x=17..20, y=12..14)
    c.set(18, 12, K[0])
    c.hline(17, 19, 13, K[0])
    c.hline(17, 20, 14, K[0])

    # Compact crisp White Detour Arrow sub-plate directly under diamond apex (x=10..20, y=19..22)
    c.rect(10, 19, 20, 22, K[1])
    c.rect(11, 20, 19, 21, W[6])
    c.hline(12, 18, 20, R[3])
    c.hline(12, 17, 21, R[3])
    c.set(17, 19, K[1])
    c.set(17, 20, R[2])

    return c.img


# ---------------------------------------------------------------------------
# Verification & 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
SPECS = [
    ("mo2k-c13-roadwork-barric", "도로공사 노란 A형 바리케이드 2개", 3, 2, "C", gen_roadwork_barric),
    ("mo2k-c13-traffic-cones-3", "주황 라바콘 3개 & 연결 바", 3, 2, "C", gen_traffic_cones_3),
    ("mo2k-c13-arrow-board-trl", "도로공사 이동식 LED 화살표 안내판", 3, 3, "B", gen_arrow_board_trl),
    ("mo2k-c13-manhole-guard", "맨홀 작업 안전펜스 & 환기 송풍기", 2, 2, "C", gen_manhole_guard),
    ("mo2k-c13-temp-traffic-lt", "공사구간 이동식 태양광 임시신호등", 2, 3, "C", gen_temp_traffic_lt),
    ("mo2k-c13-steel-road-plate", "도로 굴착 복공판 철판 & 경사받침", 3, 2, "A", gen_steel_road_plate),
    ("mo2k-c13-cable-ramp-spd", "노란·검정 고무 과속방지턱·케이블보호", 3, 1, "A", gen_cable_ramp_spd),
    ("mo2k-c13-work-tent-road", "통신·전력 맨홀작업 팝업 텐트", 2, 2, "A", gen_work_tent_road),
    ("mo2k-c13-pipe-stack-road", "상수도 공사 대형 배수관 적재", 3, 2, "A", gen_pipe_stack_road),
    ("mo2k-c13-road-sign-work", "전방 공사중·우회 삼각 표지 스탠드", 2, 2, "C", gen_road_sign_work),
]


def verify_sprite(item_id: str, img: Image.Image, exp_w: int, exp_h: int) -> None:
    assert img.size == (exp_w, exp_h), f"{item_id}: size {img.size} != {(exp_w, exp_h)}"
    px = img.load()
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for y in range(exp_h):
        for x in range(exp_w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                av += 1
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in ALLOWED_RGB:
                pv += 1
    assert pv == 0, f"{item_id}: palette_violations={pv}"
    assert av == 0, f"{item_id}: alpha_violations={av}"
    assert pure_black == 0, f"{item_id}: pure_black={pure_black}"
    assert opaque > 0, f"{item_id}: empty sprite"


def build_preview_4x(rendered: list[tuple[str, str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    card_w = 292
    card_h = 280
    pad = 16
    header_h = 48
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad * 2 + rows * card_h + (rows - 1) * 12

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (26, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)

    font_paths = [
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/NanumSquareRoundB.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    font_title = ImageFont.load_default()
    font_label = ImageFont.load_default()
    font_meta = ImageFont.load_default()
    for fp in font_paths:
        if Path(fp).exists():
            font_title = ImageFont.truetype(fp, 18)
            font_label = ImageFont.truetype(fp, 13)
            font_meta = ImageFont.truetype(fp, 12)
            break

    draw.text(
        (pad, 14),
        "Modern Objects 2000 — c13_b08 (도로 공사·안전·맨홀 작업·우회 시설 10종) [4x QA · fable-city locked]",
        fill=(242, 238, 234, 255),
        font=font_title,
    )

    for idx, (item_id, name_ko, tw, th, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * (card_w + 12)
        cy = header_h + pad + row * (card_h + 12)

        draw.rounded_rectangle(
            [cx, cy, cx + card_w, cy + card_h],
            radius=8,
            fill=(38, 36, 52, 255),
            outline=(76, 74, 96, 255),
            width=1,
        )

        vp_x0, vp_y0 = cx + 12, cy + 12
        vp_w, vp_h = card_w - 24, 204
        cell = 16
        for gy in range(0, vp_h, cell):
            for gx in range(0, vp_w, cell):
                chk = ((gx // cell) + (gy // cell)) % 2 == 0
                bg = (58, 56, 72, 255) if chk else (68, 66, 82, 255)
                draw.rectangle(
                    [vp_x0 + gx, vp_y0 + gy, min(vp_x0 + gx + cell, vp_x0 + vp_w), min(vp_y0 + gy + cell, vp_y0 + vp_h)],
                    fill=bg,
                )

        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        ox = vp_x0 + (vp_w - up.width) // 2
        oy = vp_y0 + (vp_h - up.height) // 2

        draw.rectangle(
            [ox - 1, oy - 1, ox + up.width, oy + up.height],
            outline=(110, 106, 132, 255),
            width=1,
        )
        sheet.alpha_composite(up, (ox, oy))

        ix = vp_x0 + vp_w - img.width - 6
        iy = vp_y0 + 6
        draw.rectangle([ix - 2, iy - 2, ix + img.width + 1, iy + img.height + 1], fill=(28, 26, 44, 255))
        sheet.alpha_composite(img, (ix, iy))

        short_id = item_id.replace("mo2k-c13-", "")
        draw.text((cx + 12, cy + 224), f"{short_id}  [{tw}x{th} · Class {fcls}]", fill=(236, 208, 96, 255), font=font_label)
        draw.text((cx + 12, cy + 246), f"{name_ko} ({img.width}x{img.height}px)", fill=(208, 204, 212, 255), font=font_meta)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for item_id, name_ko, tw, th, fcls, fn in SPECS:
        img = fn()
        verify_sprite(item_id, img, tw * 16, th * 16)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, name_ko, tw, th, fcls, img))
        print(f"OK  {item_id}.png ({img.width}x{img.height}px, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
