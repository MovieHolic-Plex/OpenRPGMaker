#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b05
(야외 25m 학교 수영장 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow; Class C flat decals)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry - 0 + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# 1. jp-j09-pool-starting-blk (48x32, 3x2, Class B)
# 수영장 스타트대 1·2번 블록 (흰색·파란색 경사 FRP 스타트대 1번·2번 쌍, 젖은 콘크리트 데크 볼트 고정)
# ==============================================================================
def gen_pool_starting_blk() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    sl = P["steel"]
    cc = P["concrete"]
    pv = P["pavement"]
    kr = P["kuro"]

    def draw_one_block(bx: int, num: int) -> None:
        # bx is left X of 19px-wide block unit (bx..bx+18)
        # Wet poolside deck contact shadow & concrete anchor pad
        c.shadow_rect(bx, 24, bx + 19, 29, pv[0], pv[1])

        # Wet concrete mounting pad slab (bx+1..bx+17, y=23..28)
        c.fill_rect(bx + 1, 23, bx + 17, 27, cc[2])
        c.hline(bx + 2, bx + 16, 23, cc[4])
        c.hline(bx + 2, bx + 16, 24, cc[5])
        c.hline(bx + 2, bx + 16, 27, cc[1])
        c.hline(bx + 1, bx + 17, 28, pv[0])
        # Subtle wet water puddle glint on deck pad
        c.hline(bx + 2, bx + 4, 26, gl[4])
        c.set(bx + 3, 25, gl[5])

        # Bolted steel flange base plate (bx+3..bx+15, y=22..26)
        c.fill_rect(bx + 3, 22, bx + 15, 25, sl[2])
        c.hline(bx + 4, bx + 14, 22, cw[4])
        c.hline(bx + 4, bx + 14, 23, cw[3])
        c.hline(bx + 4, bx + 14, 25, sl[1])
        # 4 corner stainless anchor bolts
        for ax, ay in ((bx + 4, 23), (bx + 14, 23), (bx + 4, 24), (bx + 14, 24)):
            c.set(ax, ay, sl[1])
            c.set(ax, ay - 1, wh[6])

        # White fiberglass column pedestal (bx+4..bx+14, y=13..23)
        c.fill_rect(bx + 4, 13, bx + 14, 23, sl[1])
        for py in range(14, 23):
            for px in range(bx + 5, bx + 14):
                col = wh[5] if px <= bx + 10 else cw[3]
                if px == bx + 5:
                    col = wh[6]
                elif px == bx + 13:
                    col = cw[2]
                c.set(px, py, col)
        # Top under-lip shadow from overhanging blue platform
        c.hline(bx + 5, bx + 13, 14, cw[1])

        # Bold lane number ("1" or "2") painted on front white fiberglass panel (y=15..20)
        nc = nv[2]
        cx = bx + 9
        if num == 1:
            c.set(cx - 1, 16, nc)
            c.vline(cx, 15, 20, nc)
            c.vline(cx + 1, 15, 20, bl[2])
            c.hline(cx - 1, cx + 2, 20, nc)
        else:
            c.hline(cx - 1, cx + 1, 15, nc)
            c.set(cx - 2, 16, nc)
            c.set(cx + 2, 16, nc)
            c.set(cx + 1, 17, nc)
            c.set(cx, 18, nc)
            c.set(cx - 1, 19, nc)
            c.hline(cx - 2, cx + 2, 20, nc)

        # Horizontal stainless-steel backstroke starting grab bar (bx+2..bx+16, y=21..22)
        c.vline(bx + 3, 20, 22, sl[2])
        c.vline(bx + 15, 20, 22, sl[2])
        c.hline(bx + 2, bx + 16, 21, sl[6])
        c.hline(bx + 3, bx + 15, 22, sl[2])
        c.set(bx + 2, 22, sl[1])
        c.set(bx + 16, 22, sl[1])

        # Angled 3/4 fiberglass starting top platform (bx+1..bx+17, y=4..13)
        # Sloped trapezoid: slightly narrower back edge (bx+2..bx+16 at y=4..6), wider front lip (bx+1..bx+17 at y=9..13)
        for ty in range(4, 12):
            inset = 1 if ty <= 6 else 0
            lx = bx + 1 + inset
            rx = bx + 17 - inset
            for tx in range(lx, rx + 1):
                if tx in (lx, rx) or ty == 4:
                    c.set(tx, ty, nv[1])
                elif tx in (lx + 1, rx - 1) or ty == 5:
                    # Crisp white FRP rim framing the non-slip blue tread pad
                    c.set(tx, ty, wh[6] if (tx < bx + 11 or ty == 5) else cw[3])
                else:
                    # Angled blue non-slip grip pad with top-left light gradient & fine grip dots
                    base_b = bl[4] if (tx + (ty - 5) * 2 < bx + 14) else bl[3]
                    if (tx + ty) % 3 == 0:
                        base_b = bl[2] if base_b == bl[3] else bl[5]
                    c.set(tx, ty, base_b)

        # Front white-and-blue fiberglass platform lip face (y=11..13)
        c.hline(bx + 2, bx + 16, 11, wh[6])
        c.set(bx + 1, 11, nv[1])
        c.set(bx + 17, 11, nv[1])
        c.hline(bx + 2, bx + 16, 12, bl[3])
        c.hline(bx + 3, bx + 10, 12, bl[4])
        c.set(bx + 1, 12, nv[1])
        c.set(bx + 17, 12, nv[1])
        c.hline(bx + 2, bx + 16, 13, kr[1])

    draw_one_block(3, 1)
    draw_one_block(25, 2)

    c.save("jp-j09-pool-starting-blk")


# ==============================================================================
# 2. jp-j09-pool-lane-divider (64x16, 4x1, Class C)
# 수영장 부표 레인 로프 (수면 위 빨강·하양·파랑 소파용 원반 부표가 꿰어진 수영장 코스 로프 데칼)
# ==============================================================================
def gen_pool_lane_divider() -> None:
    c = Canvas(64, 16)
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    sl = P["steel"]
    gl = P["glass"]

    # Subtle water-surface contact ripple strips just around the floating buoys (Class C water decal)
    for x in range(4, 60):
        if x % 3 != 1:
            c.set(x, 12, gl[2] if (x % 2 == 0) else gl[3])
        if x % 7 == 0:
            c.set(x, 3, gl[5])
        if x % 9 == 4:
            c.set(x, 13, gl[5])
    for wx in (11, 25, 39, 51):
        c.set(wx, 12, wh[6])
        c.set(wx + 1, 12, gl[6])

    # Stainless-steel wall hook & tension spring assemblies on left (x=0..4) and right (x=59..63)
    c.hline(0, 63, 7, sl[2])
    c.hline(0, 63, 8, sl[1])
    # Left turnbuckle & coil spring
    c.stroke_rect(0, 6, 2, 9, sl[1])
    c.set(1, 7, wh[6])
    c.set(3, 6, sl[5])
    c.set(3, 9, sl[2])
    c.set(4, 7, sl[6])
    # Right turnbuckle & coil spring
    c.stroke_rect(61, 6, 63, 9, sl[1])
    c.set(62, 7, wh[6])
    c.set(60, 6, sl[5])
    c.set(60, 9, sl[2])
    c.set(59, 7, sl[6])

    # 18 ribbed 3px-wide anti-wave turbine buoy discs spanning x=5..58 (54px)
    # Authentic Japanese 25m pool lane color coding:
    # 4 red end-warning discs -> alternating 3 white / 3 blue / 1 yellow center marker / 3 blue / 3 white -> 1 red
    disc_types = [
        "R", "R", "R", "R",
        "W", "W", "B", "B", "W",
        "Y",
        "W", "B", "B", "W", "W",
        "R", "R", "R",
    ]
    ramps = {
        "R": (rd[0], rd[1], rd[3], rd[4], rd[5]),
        "W": (cw[0], cw[2], cw[4], wh[5], wh[6]),
        "B": (nv[0], bl[1], bl[3], bl[4], bl[5]),
        "Y": (yl[0], yl[2], yl[3], yl[4], yl[5]),
    }

    for i, kind in enumerate(disc_types):
        dx = 5 + i * 3  # dx, dx+1, dx+2
        out, dk, md, lt, hi = ramps[kind]

        # Outer turbine rim (dx..dx+2, y=4..11)
        # Left column dx: lit bevel; center column dx+1: raised outer flange ring; right column dx+2: shaded groove
        c.set(dx, 4, out)
        c.set(dx + 1, 4, out)
        c.set(dx + 2, 4, out)

        c.set(dx, 5, lt)
        c.set(dx + 1, 5, hi)
        c.set(dx + 2, 5, md)

        c.set(dx, 6, hi)
        c.set(dx + 1, 6, hi)
        c.set(dx + 2, 6, dk)

        c.set(dx, 7, lt)
        c.set(dx + 1, 7, md)
        c.set(dx + 2, 7, out)

        c.set(dx, 8, md)
        c.set(dx + 1, 8, lt)
        c.set(dx + 2, 8, dk)

        c.set(dx, 9, dk)
        c.set(dx + 1, 9, md)
        c.set(dx + 2, 9, out)

        c.set(dx, 10, out)
        c.set(dx + 1, 10, dk)
        c.set(dx + 2, 10, out)

        # Submerged lower rim reflection in pool water at y=11
        c.set(dx + 1, 11, gl[2] if kind != "R" else rd[1])

    c.save("jp-j09-pool-lane-divider")


# ==============================================================================
# 3. jp-j09-pool-metal-ladder (32x32, 2x2, Class B)
# 수영장 스테인리스 입수 사다리 (타일 풀장 가장자리로 수직 하강하는 곡선 크롬 스테인리스 손잡이 사다리)
# ==============================================================================
def gen_pool_metal_ladder() -> None:
    c = Canvas(32, 32)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    tl = P["teal"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Deck contact shadows under the two rear anchor escutcheons (y=11..14)
    c.shadow_oval(10.0, 13.0, 3.2, 1.8, pv[0], pv[1])
    c.shadow_oval(24.0, 13.0, 3.2, 1.8, pv[0], pv[1])

    # Rear bolted stainless escutcheon flange plates anchored into pool deck (x=7..11 & x=21..25, y=11..13)
    for fx in (7, 21):
        c.fill_rect(fx, 11, fx + 4, 13, sl[1])
        c.hline(fx + 1, fx + 3, 11, wh[6])
        c.hline(fx + 1, fx + 3, 12, sl[5])
        c.set(fx + 1, 12, sl[2])
        c.set(fx + 3, 12, sl[2])

    # Draw twin 3/4 curved swan-neck stainless rails:
    # Rear rising post at rb = fx+1..fx+3 (y=5..11), arching forward over y=2..5
    # to front descending ladder rail at rf = fx-2..fx (y=5..29)!
    for fx in (7, 21):
        rb = fx + 1  # rear tube left x (rb..rb+2 = 3px wide: 8..10 and 22..24)
        rf = fx - 2  # front tube left x (rf..rf+2 = 3px wide: 5..7 and 19..21)

        # 1) Rear rising leg (y=5..11, slightly shaded behind front arch)
        for y in range(5, 12):
            c.set(rb, y, sl[1])
            c.set(rb + 1, y, sl[4] if y < 9 else sl[3])
            c.set(rb + 2, y, sl[1])

        # 2) Top 3/4 swan-neck arch curving forward & left from rb (back) to rf (front) at y=2..6
        c.hline(rf + 2, rb + 1, 2, sl[1])
        c.hline(rf + 1, rb + 2, 3, sl[5])
        c.hline(rf + 2, rb, 3, wh[6])  # bright specular chrome crest!
        c.set(rf + 1, 3, sl[1])
        c.set(rb + 2, 3, sl[1])

        c.hline(rf + 1, rb + 1, 4, cw[4])
        c.set(rf + 1, 4, wh[6])
        c.set(rf, 4, sl[1])
        c.set(rb + 2, 4, sl[1])

        c.set(rf, 5, sl[1])
        c.set(rf + 1, 5, wh[6])
        c.set(rf + 2, 5, sl[3])
        c.set(rf + 3, 5, sl[1])

        # 3) Front vertical descending stainless rail (rf..rf+2, y=6..29)
        for y in range(6, 29):
            in_water = y >= 24
            c.set(rf, y, sl[1] if not in_water else tl[0])
            c.set(rf + 1, y, (wh[6] if y % 5 != 0 else sl[6]) if not in_water else gl[5])
            c.set(rf + 2, y, sl[3] if not in_water else gl[3])
            c.set_if_empty(rf + 3, y, sl[1] if not in_water else gl[1])

        # Subtle pool-wall contact shadow hugging right edge of each vertical rail (y=15..27)
        for y in range(15, 28):
            c.set_if_empty(rf + 4, y, pv[1] if y < 24 else gl[2])

        # Black rubber pool-wall bumper cups at bottom tips (y=28..29)
        c.fill_rect(rf, 28, rf + 2, 29, kr[1])
        c.set(rf + 1, 28, kr[3])
        # Subtle cyan water ripple around submerged rail tips
        c.hline(rf, rf + 2, 30, gl[4])

    # Three wide non-slip stainless ladder steps spanning between front rails (x=7..19, y=15..17, 20..22, 25..27)
    for idx, sy in enumerate((15, 20, 25)):
        submerged = idx == 2
        c.vline(7, sy, sy + 2, sl[1])
        c.vline(19, sy, sy + 2, sl[1])
        # Top tread plane (sy..sy+1) + gleaming front edge (sy+2)
        c.hline(8, 18, sy, sl[1] if not submerged else gl[1])
        for sx in range(8, 19):
            if sx in (10, 12, 14, 16):
                c.set(sx, sy + 1, kr[1] if not submerged else gl[1])
            else:
                c.set(sx, sy + 1, sl[5] if not submerged else gl[5])
        c.hline(8, 18, sy + 2, wh[6] if not submerged else gl[6])
        c.set(18, sy + 2, sl[4] if not submerged else gl[4])
        c.hline(8, 18, sy + 3, sl[1] if not submerged else gl[2])

    # Crisp water-line meniscus shimmer right across the submerged lower ladder section (y=24)
    for wx in range(6, 22):
        if c.get(wx, 24)[3] == 0 and wx % 2 == 0:
            c.set(wx, 24, wh[6] if wx % 4 == 0 else gl[5])

    c.save("jp-j09-pool-metal-ladder")


# ==============================================================================
# 4. jp-j09-pool-shower-row (64x48, 4x3, Class A)
# 수영장 야외 냉수 샤워대 ("지옥의 샤워" 아연도금 오버헤드 배관·4연 분사 샤워헤드·젖은 콘크리트 배수조)
# ==============================================================================
def gen_pool_shower_row() -> None:
    c = Canvas(64, 48)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cc = P["concrete"]
    pv = P["pavement"]
    tl_r = P["tile"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    kr = P["kuro"]

    # Ground contact shadow around concrete rinse trough
    c.shadow_rect(3, 34, 60, 45, pv[0], pv[1])

    # --- 1. Sunken Wet Concrete & Blue-Tile Rinse Drainage Trough (x=4..59, y=31..44) ---
    # Outer concrete curb rim (rear wall y=31..34, side walls x=4..7 & x=56..59, front curb y=40..44)
    c.fill_rect(4, 31, 59, 44, cc[1])
    # Rear curb top bevel
    c.hline(5, 58, 31, cc[5])
    c.hline(5, 58, 32, cc[4])
    c.hline(5, 58, 33, cc[2])
    # Left & right side concrete curbs in 3/4 perspective
    for sx1, sx2 in ((4, 7), (56, 59)):
        c.fill_rect(sx1 + 1, 32, sx2 - 1, 40, cc[4])
        c.vline(sx1, 31, 43, cc[0])
        c.vline(sx2, 31, 43, cc[0])

    # Sunken wet sky-blue tiled trough floor (x=8..55, y=34..40)
    for y in range(34, 41):
        for x in range(8, 56):
            if y == 34:
                c.set(x, y, tl_r[1])  # inner north curb drop shadow
            else:
                grout = (x % 4 == 0) or (y == 37)
                if grout:
                    c.set(x, y, tl_r[2])
                else:
                    c.set(x, y, gl[3] if (x + y) % 5 != 0 else gl[4])

    # Central stainless-steel slotted drainage grate trench (x=14..49, y=37..38)
    c.fill_rect(14, 37, 49, 38, sl[4])
    c.stroke_rect(13, 37, 50, 38, sl[1])
    for gx in range(15, 49, 2):
        c.set(gx, 38, kr[1])
        c.set(gx, 37, sl[6])

    # Shimmering splash puddles directly beneath the 4 showerheads (cx = 17, 27, 36, 46)
    for cx in (17, 27, 36, 46):
        c.hline(cx - 2, cx + 2, 36, gl[5])
        c.set(cx, 36, wh[6])
        c.set(cx - 1, 39, gl[5])
        c.set(cx + 1, 35, wh[6])

    # Front concrete step curb (x=4..59, y=40..44)
    c.hline(5, 58, 40, cc[6])  # bright sunlit top front bevel
    c.hline(5, 58, 41, cc[5])
    c.hline(5, 58, 42, cc[3])  # vertical front curb face
    c.hline(5, 58, 43, cc[2])
    # Wet dark water stain & expansion seams on front concrete face
    for jx in (22, 41):
        c.vline(jx, 40, 43, cc[1])
    c.hline(12, 51, 43, cc[1])
    c.hline(4, 59, 44, cc[0])

    # --- 2. Galvanized Steel Overhead Shower Gantry Frame (x=6..57, y=4..35) ---
    # Rear horizontal stabilizer & water supply pipe (x=8..55, y=19..20)
    c.hline(8, 55, 19, sl[5])
    c.hline(8, 55, 20, sl[2])
    c.hline(8, 55, 18, sl[1])

    # Left & Right heavy galvanized vertical portal posts (x=6..8 & x=55..57, y=5..35)
    # Plus slender rear center support post (x=31..32, y=7..34)
    c.vline(31, 7, 34, sl[4])
    c.vline(32, 7, 34, sl[2])
    c.fill_rect(30, 33, 33, 34, sl[1])

    for px in (6, 55):
        # Square bolted base flange on concrete curb (y=33..35)
        c.fill_rect(px - 1, 33, px + 3, 35, sl[1])
        c.hline(px, px + 2, 33, sl[5])
        # Vertical 3px galvanized steel pipe (y=5..33)
        for y in range(6, 34):
            c.set(px, y, sl[1])
            c.set(px + 1, y, wh[6] if y % 7 == 0 else sl[5])
            c.set(px + 2, y, sl[2])
            if px == 6:
                c.set_if_empty(px + 3, y, sl[1])
            else:
                c.set_if_empty(px - 1, y, sl[1])

    # Top horizontal overhead galvanized header pipe (x=6..57, y=4..7)
    c.hline(7, 56, 4, sl[1])
    c.hline(7, 56, 5, wh[6])
    c.hline(7, 56, 6, sl[4])
    c.hline(7, 56, 7, sl[1])
    # Cast-iron corner elbow fittings
    for ex in (6, 54):
        c.fill_rect(ex, 4, ex + 3, 8, sl[2])
        c.stroke_rect(ex, 4, ex + 3, 8, sl[1])
        c.hline(ex + 1, ex + 2, 5, wh[6])

    # Red main shutoff valve wheel on left upright pipe (x=4..9, y=23..27)
    c.fill_rect(4, 24, 6, 26, rd[2])
    c.stroke_rect(3, 23, 6, 27, rd[0])
    c.set(4, 24, rd[5])
    c.set(4, 26, rd[4])
    c.set(5, 25, sl[5])

    # Small blue-and-white school instruction sign plate on left post ("シャワー", x=8..13, y=13..17)
    c.fill_rect(8, 13, 13, 17, wh[5])
    c.stroke_rect(8, 13, 13, 17, bl[1])
    c.hline(9, 12, 14, bl[3])
    c.hline(9, 11, 16, bl[2])

    # --- 3. Four Misting Gooseneck Showerheads & Falling Cold-Water Spray ---
    for cx in (17, 27, 36, 46):
        # T-joint collar on overhead pipe
        c.fill_rect(cx - 1, 4, cx + 1, 8, sl[2])
        c.set(cx, 5, wh[6])
        # Short drop neck (y=8..9)
        c.vline(cx, 8, 9, sl[5])
        c.vline(cx - 1, 8, 9, sl[1])
        c.vline(cx + 1, 8, 9, sl[1])
        # Flared conical galvanized showerhead bell (cx-3..cx+3, y=10..12)
        c.hline(cx - 2, cx + 2, 10, sl[1])
        c.set(cx - 1, 10, wh[6])
        c.set(cx, 10, sl[5])
        c.set(cx + 1, 10, sl[3])
        c.hline(cx - 3, cx + 3, 11, sl[5])
        c.set(cx - 3, 11, sl[1])
        c.set(cx + 3, 11, sl[1])
        c.set(cx - 2, 11, wh[6])
        # Dark perforated nozzle underside at y=12
        c.hline(cx - 2, cx + 2, 12, kr[1])
        c.set(cx - 1, 12, sl[4])
        c.set(cx + 1, 12, sl[4])

        # Delicate pixel mist & cold shower droplets fanning down from y=14..34
        mist_pts = [
            (cx - 1, 14, wh[6]), (cx + 1, 15, gl[5]),
            (cx, 17, gl[6]), (cx - 2, 18, gl[4]), (cx + 2, 18, wh[6]),
            (cx - 1, 21, gl[5]), (cx + 1, 22, gl[6]),
            (cx - 3, 24, gl[4]), (cx, 25, wh[6]), (cx + 3, 25, gl[4]),
            (cx - 2, 28, gl[6]), (cx + 1, 28, gl[5]),
            (cx - 3, 31, gl[5]), (cx, 31, wh[6]), (cx + 2, 32, gl[4]),
            (cx - 1, 34, gl[6]), (cx + 2, 34, wh[6]),
        ]
        for mx, my, mc in mist_pts:
            # Don't overwrite the foreground pipes except letting droplets pass in front of rear pipe
            if my not in (18, 19, 20) or (mx - cx) % 2 == 0:
                c.set(mx, my, mc)

    c.save("jp-j09-pool-shower-row")


# ==============================================================================
# 5. jp-j09-pool-lifeguard-ch (32x48, 2x3, Class A)
# 수영장 안전요원 의자와 튜브 (높은 흰색 철제 감시 의자·사다리 발판·옆에 걸린 주황/흰 구명환, NO people!)
# ==============================================================================
def gen_pool_lifeguard_ch() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    ora = P["orange"]
    rd = P["red"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground contact shadow
    c.shadow_oval(15.0, 43.0, 10.5, 3.0, pv[0], pv[1])

    # --- 1. Recessed Rear White Steel Tower Legs & Cross-Braces (y=18..41) ---
    c.line(10, 18, 8, 40, cw[1])
    c.line(11, 18, 9, 40, cw[3])
    c.line(19, 18, 21, 40, cw[1])
    c.line(18, 18, 20, 40, cw[2])
    # Rear horizontal brace bars
    c.hline(9, 20, 28, cw[1])
    c.hline(8, 21, 36, cw[1])
    # Dark rubber non-slip leg caps on rear legs
    c.fill_rect(8, 40, 9, 41, kr[1])
    c.fill_rect(20, 40, 21, 41, kr[1])

    # Side 3/4 structural struts connecting front & rear legs
    c.line(6, 26, 9, 24, cw[2])
    c.line(6, 35, 8, 33, cw[2])
    c.line(22, 35, 20, 33, cw[2])

    # --- 2. Front Splayed White Tubular Steel Ladder Legs (y=17..44) ---
    # Left front leg (x=7 at y=17 -> x=5 at y=43)
    for y in range(17, 44):
        lx = 7 - (y - 17) // 13
        c.set(lx - 1, y, sl[1])
        c.set(lx, y, wh[6])
        c.set(lx + 1, y, cw[3])
        c.set(lx + 2, y, sl[1])
    # Right front leg (x=21 at y=17 -> x=23 at y=43)
    for y in range(17, 44):
        rx = 21 + (y - 17) // 13
        c.set(rx - 1, y, sl[1])
        c.set(rx, y, wh[5])
        c.set(rx + 1, y, cw[2])
        c.set(rx + 2, y, sl[1])

    # Black rubber deck feet on front legs (y=43..44)
    c.fill_rect(4, 43, 7, 44, kr[1])
    c.set(5, 43, kr[3])
    c.fill_rect(22, 43, 25, 44, kr[1])
    c.set(23, 43, kr[3])

    # Horizontal front boarding ladder rungs (y=28, 33, 38)
    for ry in (28, 33, 38):
        lx = 7 - (ry - 17) // 13 + 2
        rx = 21 + (ry - 17) // 13 - 2
        c.hline(lx, rx, ry - 1, sl[1])
        c.hline(lx, rx, ry, wh[6])
        c.hline(lx, rx, ry + 1, cw[2])

    # Protruding non-slip footrest platform board at y=22..24 (x=6..22)
    c.fill_rect(6, 22, 22, 24, sl[1])
    c.hline(7, 21, 22, bl[4])  # blue non-slip tread surface
    c.hline(7, 21, 23, wh[6])  # crisp white front edge

    # --- 3. Elevated Molded Lookout Seat & Armrests (x=6..23, y=3..18, NO people!) ---
    # Molded white plastic high backrest shell (x=9..20, y=3..13)
    c.fill_rect(9, 3, 20, 13, sl[1])
    c.hline(10, 19, 3, sl[1])
    for y in range(4, 13):
        for x in range(10, 20):
            col = wh[6] if x < 16 else cw[4]
            if y >= 11:
                col = cw[3]  # backrest curve shadow near seat pan
            c.set(x, y, col)
    # Classic blue horizontal pool stripe & cross emblem on empty backrest
    c.hline(11, 18, 6, bl[3])
    c.hline(11, 18, 7, bl[4])

    # Seat pan in 3/4 perspective (x=8..21, y=13..17)
    c.fill_rect(8, 13, 21, 17, sl[1])
    # Sky-blue drained seat cushion/pad on empty seat
    c.fill_rect(9, 13, 20, 15, bl[4])
    c.hline(10, 18, 13, bl[5])
    c.hline(9, 20, 15, bl[2])
    # White front molded seat apron (y=16)
    c.hline(9, 20, 16, wh[6])
    c.set(20, 16, cw[3])

    # Left & Right white tubular steel armrests (x=6..9 & x=20..23, y=9..15)
    # Left armrest with tiny red rescue megaphone/whistle resting on side tray
    c.stroke_rect(6, 10, 9, 15, sl[1])
    c.hline(7, 8, 10, wh[6])
    c.vline(7, 11, 14, wh[5])
    # Small red-and-white coach megaphone resting on left armrest bracket (x=4..7, y=8..10)
    c.fill_rect(4, 8, 6, 10, rd[3])
    c.set(4, 8, rd[5])
    c.set(7, 9, wh[6])

    # Right armrest + steel side hook for life ring
    c.stroke_rect(20, 10, 23, 15, sl[1])
    c.hline(21, 22, 10, wh[5])
    c.vline(22, 11, 14, cw[3])
    c.hline(23, 25, 15, sl[2])

    # --- 4. Iconic Orange-and-White Life Ring Buoy Hanging on Right Side (x=18..29, y=15..27) ---
    rcx, rcy = 23.5, 21.0
    for y in range(15, 28):
        for x in range(18, 30):
            dx = x - rcx
            dy = y - rcy
            dist = math.hypot(dx, dy)
            if 2.3 <= dist <= 5.6:
                # Outer / inner dark outline of torus
                if dist >= 4.8 or dist <= 3.0:
                    c.set(x, y, rd[0])
                else:
                    # 4 white reflective tape bands at top, bottom, left, right
                    is_white_band = (abs(dx) <= 1.1) or (abs(dy) <= 1.1)
                    lit = (dx + dy) < 0.5
                    if is_white_band:
                        c.set(x, y, wh[6] if lit else cw[3])
                    else:
                        c.set(x, y, ora[4] if lit else (ora[3] if dy < 2 else rd[3]))
    # Top hanging strap loop onto steel hook at (23..24, 15)
    c.set(23, 15, sl[5])
    c.set(24, 15, sl[2])

    c.save("jp-j09-pool-lifeguard-ch")


# ==============================================================================
# 6. jp-j09-pool-kickboard-rk (48x32, 3x2, Class B)
# 수영장 킥판 보관 선반 (노랑·분홍·하늘색 EVA 폼 수영 킥판과 풀부이가 가득 꽂힌 플라스틱 파이프 보관함)
# ==============================================================================
def gen_pool_kickboard_rk() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    pk = P["pink"]
    rd = P["red"]
    tl = P["teal"]
    ora = P["orange"]
    gl = P["glass"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground contact shadow
    c.shadow_rect(3, 25, 44, 29, pv[0], pv[1])

    # Four small locking caster wheels under corners (front y=25..28, recessed rear y=23..25)
    for wx in (9, 38):
        c.fill_rect(wx, 23, wx + 1, 25, kr[1])
    for wx in (5, 41):
        c.set(wx, 25, sl[4])
        c.set(wx + 1, 25, sl[2])
        c.fill_rect(wx, 26, wx + 1, 28, kr[1])
        c.set(wx, 27, kr[3])

    # --- 1. Rear PVC Pipe Frame Rails (drawn behind the foam kickboards, x=5..42, y=7..23) ---
    c.hline(6, 41, 7, sl[1])
    c.hline(6, 41, 8, cw[4])
    c.hline(6, 41, 9, sl[1])
    for rvx in (7, 15, 23, 31, 39):
        c.vline(rvx, 9, 23, cw[2])
        c.vline(rvx + 1, 9, 23, sl[1])
    # Slatted bottom PVC floor grid (x=5..42, y=22..24)
    c.fill_rect(5, 22, 42, 24, cw[2])

    # --- 2. Colorful EVA Foam Kickboards & Pull-Buoys Stacked Inside (y=4..23) ---
    # Helper to draw an upright/angled arched tombstone EVA kickboard (5px wide, y_top..23)
    def draw_kickboard(kx: int, ky: int, ramp: tuple[RGBA, RGBA, RGBA, RGBA, RGBA]) -> None:
        out, dk, md, lt, hi = ramp
        # Rounded arch top row ky
        c.hline(kx + 1, kx + 4, ky, out)
        c.hline(kx + 1, kx + 4, ky + 1, hi)
        c.set(kx, ky + 1, out)
        c.set(kx + 5, ky + 1, out)
        for y in range(ky + 2, 24):
            c.set(kx, y, out)
            c.set(kx + 5, y, out)
            c.set(kx + 1, y, hi if y < ky + 8 else lt)
            c.set(kx + 2, y, lt)
            c.set(kx + 3, y, lt if y < ky + 6 else md)
            c.set(kx + 4, y, dk)
        # Signature kickboard hand-grip cutout slot near top
        c.hline(kx + 2, kx + 3, ky + 3, out)

    kb_yellow = (yl[0], yl[2], yl[3], yl[4], yl[5])
    kb_pink = (pk[0], pk[2], pk[3], pk[4], pk[5])
    kb_blue = (nv[0], bl[2], bl[3], bl[4], bl[5])
    kb_cyan = (tl[0], tl[2], gl[4], gl[5], gl[6])

    # Left & Center bays packed with overlapping upright kickboards (x=6..31)
    draw_kickboard(6, 5, kb_yellow)
    draw_kickboard(10, 4, kb_yellow)
    draw_kickboard(14, 5, kb_blue)
    draw_kickboard(18, 4, kb_pink)
    draw_kickboard(22, 5, kb_pink)
    draw_kickboard(26, 4, kb_cyan)

    # Right bay (x=32..41): Horizontal stacked figure-8 EVA foam pull-buoys!
    pull_stacks = [
        (19, bl[3], wh[6], bl[4]),
        (15, ora[3], yl[5], ora[4]),
        (11, bl[3], wh[6], bl[5]),
        (7, pk[3], wh[6], pk[4]),
    ]
    for py, c_bot, c_mid, c_top in pull_stacks:
        # Figure-8 twin-lobe silhouette (left lobe x=32..35, waist x=36, right lobe x=37..40)
        c.hline(33, 40, py, nv[0])
        c.hline(33, 35, py + 1, c_top)
        c.set(36, py + 1, nv[0])  # figure-8 pinched waist
        c.hline(37, 40, py + 1, c_top)
        c.hline(33, 40, py + 2, c_mid)  # contrasting white/yellow foam core stripe
        c.set(36, py + 2, cw[2])
        c.hline(33, 35, py + 3, c_bot)
        c.set(36, py + 3, nv[0])
        c.hline(37, 40, py + 3, c_bot)
        c.set(32, py + 1, nv[0])
        c.set(32, py + 2, nv[0])
        c.set(41, py + 1, nv[0])
        c.set(41, py + 2, nv[0])

    # --- 3. Foreground White PVC Pipe Cage Bars & Blue Corner Joints (x=4..43, y=8..26) ---
    # 3/4 side depth bars sloping from back (y=8) to front (y=11)
    c.line(7, 8, 4, 11, sl[1])
    c.line(7, 9, 5, 11, wh[6])
    c.line(40, 8, 43, 11, sl[1])
    c.line(40, 9, 42, 11, cw[4])

    # Front vertical PVC retaining bars (letting colorful boards peek brightly between them!)
    for vx in (4, 12, 20, 31, 42):
        c.vline(vx, 12, 25, sl[1])
        c.vline(vx + 1, 12, 25, wh[6] if vx < 35 else cw[4])
        if vx in (4, 31, 42):
            c.vline(vx + 2 if vx == 4 else vx - 1, 12, 25, sl[1])

    # Front top horizontal PVC rail (x=4..43, y=11..12)
    c.hline(4, 43, 10, sl[1])
    c.hline(5, 42, 11, wh[6])
    c.hline(5, 42, 12, cw[3])
    c.hline(5, 42, 13, sl[1])

    # Front bottom horizontal PVC base rail (x=4..43, y=24..25)
    c.hline(4, 43, 23, sl[1])
    c.hline(5, 42, 24, wh[6])
    c.hline(5, 42, 25, cw[3])
    c.hline(4, 43, 26, sl[1])

    # Blue molded PVC corner & T-joint couplers
    for jx, jy in ((4, 11), (20, 11), (31, 11), (42, 11), (4, 24), (20, 24), (31, 24), (42, 24)):
        c.fill_rect(jx, jy, jx + 1, jy + 1, bl[3])
        c.set(jx, jy, bl[4])

    c.save("jp-j09-pool-kickboard-rk")


# ==============================================================================
# 7. jp-j09-pool-shade-tent (64x48, 4x3, Class A)
# 수영장 옆 흰 천막 그늘막 (흰색 박공/우진각 지붕 학교 천막과 그늘 아래 파란 의자 2개·접힌 수건 더미, NO people!)
# ==============================================================================
def gen_pool_shade_tent() -> None:
    c = Canvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    cc = P["concrete"]
    pv = P["pavement"]
    bl = P["blue"]
    nv = P["navy"]
    pk = P["pink"]
    gl = P["glass"]
    yl = P["yellow"]

    # Soft wide canopy shade rectangle on pool deck (x=5..58, y=34..45)
    c.shadow_rect(5, 34, 58, 45, pv[0], pv[1])

    # --- 1. Recessed Rear Galvanized Tent Legs & Cast-Iron Foot Weights (y=18..39) ---
    for rlx in (10, 53):
        c.vline(rlx, 18, 38, sl[2])
        c.vline(rlx + 1, 18, 38, sl[1])
        # Heavy grey anchor weight block
        c.fill_rect(rlx - 1, 37, rlx + 2, 39, cc[2])
        c.hline(rlx - 1, rlx + 2, 37, cc[4])

    # --- 2. Shaded Poolside Furniture Under Canopy (NO people!) ---
    # Two classic blue molded-plastic poolside chairs (x=14..23 & x=26..35, y=26..41)
    for chx in (14, 26):
        # Slender steel chair legs (y=35..41)
        c.vline(chx + 1, 35, 41, sl[2])
        c.vline(chx + 2, 35, 40, sl[4])
        c.vline(chx + 7, 35, 40, sl[2])
        c.vline(chx + 8, 35, 41, sl[3])
        # Slotted blue plastic backrest (chx+1..chx+8, y=26..32)
        c.fill_rect(chx + 1, 26, chx + 8, 32, nv[0])
        for y in range(27, 32):
            for x in range(chx + 2, chx + 8):
                c.set(x, y, bl[4] if x < chx + 6 else bl[3])
        # Horizontal ventilation slot in plastic backrest
        c.hline(chx + 3, chx + 6, 29, nv[1])
        # 3/4 blue plastic seat pan (chx..chx+9, y=32..35)
        c.fill_rect(chx, 32, chx + 9, 35, nv[0])
        c.hline(chx + 1, chx + 8, 33, bl[5])
        c.hline(chx + 1, chx + 8, 34, bl[3])

    # Small white poolside bench/table on right (x=39..51, y=32..41)
    # Table legs
    c.vline(40, 35, 41, sl[1])
    c.vline(41, 35, 41, sl[4])
    c.vline(49, 35, 41, sl[3])
    c.vline(50, 35, 41, sl[1])
    c.hline(41, 49, 38, sl[2])
    # Crisp white table top in 3/4 view (x=39..51, y=32..35)
    c.fill_rect(39, 32, 51, 35, sl[1])
    c.hline(40, 50, 33, wh[6])
    c.hline(40, 50, 34, cw[3])

    # Neat stack of folded swimming towels + blue sports drink bottle on table (y=26..32)
    # Bottom sky-blue towel (x=40..46, y=30..32)
    c.fill_rect(40, 30, 46, 31, gl[5])
    c.hline(40, 46, 30, gl[6])
    c.vline(46, 30, 31, gl[3])
    # Middle coral-pink towel (x=40..46, y=28..29)
    c.fill_rect(40, 28, 46, 29, pk[4])
    c.hline(40, 45, 28, pk[5])
    # Top crisp white towel (x=41..46, y=26..27)
    c.fill_rect(41, 26, 46, 27, wh[6])
    c.set(46, 27, cw[3])
    # Small blue sports drink squeeze bottle beside towels (x=48..49, y=27..32)
    c.fill_rect(48, 28, 49, 31, bl[4])
    c.set(48, 29, wh[6])  # label band
    c.set(49, 29, wh[5])
    c.set(48, 27, yl[4])  # cap

    # --- 3. Under-Canopy Steel Truss Bar & Front Tent Legs (y=19..44) ---
    c.hline(7, 56, 20, sl[1])
    c.hline(7, 56, 21, sl[2])
    # Diagonal corner braces
    c.line(7, 24, 11, 20, sl[2])
    c.line(56, 24, 52, 20, sl[2])

    # Front left & right galvanized steel legs (x=5..6 & x=57..58, y=19..43)
    for flx in (5, 57):
        c.vline(flx - 1 if flx == 5 else flx + 2, 19, 43, sl[1])
        c.vline(flx, 19, 43, wh[6] if flx == 5 else sl[5])
        c.vline(flx + 1, 19, 43, sl[3])
        c.vline(flx + 2 if flx == 5 else flx - 1, 19, 43, sl[1])
        # Heavy concrete/iron tent weight block at foot (y=41..44)
        c.fill_rect(flx - 1, 41, flx + 2, 44, sl[1])
        c.hline(flx, flx + 1, 41, cc[5])
        c.fill_rect(flx, 42, flx + 1, 43, cc[3])

    # --- 4. Peaked White Canvas Canopy Roof & Hanging Valance Skirt (x=3..60, y=2..19) ---
    # Hipped peaked geometry: top horizontal ridge (x=21..42 at y=3), flaring out linearly to eaves (x=3..60 at y=14)
    for y in range(3, 15):
        t = (y - 3) / 11.0
        lx = int(round(21 - 18 * t))
        rx = int(round(42 + 18 * t))
        hip_l = int(round(21 - 4 * t))
        hip_r = int(round(42 + 4 * t))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 3:
                c.set(x, y, cw[0])
            elif x < hip_l:
                # Sunlit left hip triangle
                c.set(x, y, wh[6] if y < 11 else wh[5])
            elif x > hip_r:
                # Shaded right hip triangle
                c.set(x, y, cw[3] if x < rx - 2 else cw[2])
            else:
                # Front-facing canvas pitch with subtle seam ribs
                col = wh[6] if (x + y * 2 < 46) else wh[5]
                if x in (hip_l, hip_r, 31):
                    col = cw[4]  # canvas panel seam line
                if y == 4:
                    col = wh[6]
                c.set(x, y, col)

    # Tiny galvanized ridge finials poking at (21, 2) & (42, 2)
    c.set(21, 2, sl[4])
    c.set(42, 2, sl[4])

    # Hanging vertical canvas valance skirt (x=3..60, y=15..19)
    c.hline(3, 60, 15, cw[1])  # crisp eave fold crease
    for y in range(16, 19):
        for x in range(4, 60):
            if x in (17, 31, 46):
                c.set(x, y, cw[3])  # vertical valance panel seams
            elif x >= 47:
                c.set(x, y, cw[4])  # slightly shaded right valance panel
            else:
                c.set(x, y, wh[5] if y < 18 else cw[4])
        c.set(3, y, cw[0])
        c.set(60, y, cw[0])
    # Classic navy school name/number stencil mark on front-right valance panel (x=36..42, y=16..17)
    for sx in (36, 38, 40, 42):
        c.set(sx, 17, nv[2])
    c.hline(3, 60, 19, cw[0])

    c.save("jp-j09-pool-shade-tent")


# ==============================================================================
# 8. jp-j09-pool-footbath-dip (48x32, 3x2, Class C)
# 수영장 소독 발씻기조 (투명하게 반짝이는 소독수가 담긴 하늘색 타일 매립형 수영장 발소독조 바닥 데칼)
# ==============================================================================
def gen_pool_footbath_dip() -> None:
    c = Canvas(48, 32)
    cc = P["concrete"]
    cw = P["coolwhite"]
    wh = P["white"]
    tl_r = P["tile"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    sl = P["steel"]

    # Flush bevelled concrete coping border (x=2..45, y=2..29, rounded outer corners for walkable decal)
    for y in range(2, 30):
        for x in range(2, 46):
            if (x in (2, 45)) and (y in (2, 29)):
                continue
            if x in (2, 45) or y in (2, 29):
                c.set(x, y, cc[2])
            elif y <= 4 or x <= 4:
                c.set(x, y, cc[6] if (x + y < 36) else cc[5])
            else:
                c.set(x, y, cc[5] if y < 27 else cc[4])

    # Grooved blue-grey non-slip entry/exit tread pads on north & south rims (x=15..32, y=3..4 & y=27..28)
    for py in (3, 27):
        c.fill_rect(15, py, 32, py + 1, tl_r[4])
        for gx in range(16, 32, 2):
            c.vline(gx, py, py + 1, tl_r[2])

    # Inner recessed basin rim outline (x=5..42, y=5..26)
    c.stroke_rect(5, 5, 42, 26, tl_r[1])

    # Visible 3/4 north inner sky-blue tiled wall (x=6..41, y=6..9) & west inner wall (x=6..7, y=6..25)
    for y in range(6, 10):
        for x in range(6, 42):
            grout = (x % 4 == 0) or (y == 8)
            if y == 6:
                c.set(x, y, tl_r[1])  # coping lip shadow
            elif grout:
                c.set(x, y, tl_r[2])
            else:
                c.set(x, y, bl[3] if x < 12 else bl[4])
    for y in range(7, 26):
        c.set(6, y, tl_r[2] if y % 3 == 0 else bl[2])
        c.set(7, y, tl_r[3] if y % 3 == 0 else bl[3])

    # Shimmering clear chlorine water filling sunken tiled basin (x=8..41, y=9..25)
    for y in range(9, 26):
        for x in range(8, 42):
            grout = (x % 4 == 0) or (y % 4 == 1)
            if y == 9:
                # Waterline meniscus along north tiled wall
                c.set(x, y, wh[6] if x % 5 in (1, 2) else gl[5])
            elif y == 10 or x == 8:
                # Subtle submerged shadow band along top-left basin wall
                c.set(x, y, gl[2] if grout else gl[3])
            else:
                # Crystal-clear cyan/sky-blue water over submerged mosaic tiles
                if grout:
                    c.set(x, y, gl[3] if (x + y) < 48 else tl[3])
                else:
                    c.set(x, y, gl[5] if (x + y) % 7 != 0 else tl[4])

    # Submerged entry/exit shallow tile step ledges on top (y=11..12) and bottom (y=23..25)
    for sx in range(14, 34):
        if sx % 4 != 0:
            c.set(sx, 11, gl[6])
            c.set(sx, 24, gl[6])
        c.set(sx, 12, gl[3])
        c.set(sx, 23, gl[4])

    # Diagonal shimmering water caustic light ribbons & sparkles across surface
    caustics = [
        (12, 15), (13, 15), (14, 14), (15, 14),
        (22, 17), (23, 17), (24, 16), (25, 16), (26, 16),
        (31, 14), (32, 14), (33, 13),
        (17, 20), (18, 20), (19, 19),
        (28, 21), (29, 21), (30, 20),
    ]
    for cx, cy in caustics:
        c.set(cx, cy, wh[6] if (cx + cy) % 2 == 0 else gl[6])

    # Round stainless-steel floor drain strainer in bottom-right corner (x=37..39, y=21..23)
    c.fill_rect(37, 21, 39, 23, sl[2])
    c.set(37, 21, sl[5])
    c.set(38, 22, tl_r[0])

    # Chrome disinfectant water-inlet spigot on left rim (x=3..7, y=14..16) + concentric ripple
    c.fill_rect(3, 14, 6, 15, sl[5])
    c.hline(3, 6, 14, wh[6])
    c.hline(3, 6, 16, sl[1])
    c.set(7, 15, wh[6])  # trickling water stream
    c.set(9, 14, wh[6])
    c.set(10, 15, gl[6])
    c.set(9, 16, wh[6])

    c.save("jp-j09-pool-footbath-dip")


# ==============================================================================
# 9. jp-j09-pool-clock-pace (32x48, 2x3, Class A)
# 수영장 60초 페이스 시계 (빨강/검정 십자 초침과 15/30/45/60 눈금이 선명한 사각 벽걸이/스탠드형 페이스 시계)
# ==============================================================================
def gen_pool_clock_pace() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    cc = P["concrete"]
    pv = P["pavement"]
    tl_r = P["tile"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    kr = P["kuro"]

    # Ground contact shadow under poolside wall-post pier
    c.shadow_rect(5, 41, 26, 45, pv[0], pv[1])

    # --- 1. Poolside Tiled Wall-Mount Pier & Steel Bracket Base (x=6..25, y=29..44) ---
    # Twin galvanized steel mounting posts & base flanges
    for px in (7, 22):
        c.fill_rect(px, 29, px + 2, 43, sl[1])
        c.vline(px + 1, 30, 42, sl[5])
        c.fill_rect(px - 1, 42, px + 3, 44, sl[2])
        c.hline(px, px + 2, 42, wh[6])

    # Central tiled poolside mounting backing panel between posts (x=10..21, y=29..41)
    c.fill_rect(10, 29, 21, 41, tl_r[2])
    for y in range(30, 41):
        for x in range(10, 22):
            grout = (x % 4 == 1) or (y in (33, 37))
            c.set(x, y, tl_r[3] if grout else cw[4])
    c.hline(10, 21, 29, sl[1])  # shadow directly beneath clock cabinet

    # Blue-and-white poolside depth / interval pace chart plate on pier (x=11..20, y=32..38)
    c.fill_rect(11, 32, 20, 38, wh[6])
    c.stroke_rect(11, 32, 20, 38, bl[2])
    c.hline(12, 19, 33, bl[4])
    c.hline(12, 15, 35, rd[3])
    c.hline(17, 19, 35, nv[2])
    c.hline(12, 18, 37, bl[3])

    # --- 2. Large Square 60-Second Swimming Pace Clock Cabinet (x=3..28, y=3..29) ---
    # 3/4 Top weatherproof galvanized rain-hood visor (x=3..28, y=3..5)
    c.hline(4, 27, 3, sl[1])
    c.hline(3, 28, 4, wh[6])
    c.set(3, 4, sl[1])
    c.set(28, 4, sl[1])
    c.hline(3, 28, 5, sl[4])
    c.set(3, 5, sl[1])
    c.set(28, 5, sl[1])

    # Outer square navy/steel weatherproof bezel (x=3..28, y=6..29)
    c.fill_rect(3, 6, 28, 29, nv[0])
    c.stroke_rect(4, 6, 27, 28, bl[2])
    c.hline(4, 27, 6, bl[4])
    c.vline(4, 6, 28, bl[3])

    # Crisp square white dial face (x=5..26, y=7..27 -> 22x21px!)
    c.fill_rect(5, 7, 26, 27, wh[6])
    # Subtle top-bevel inner shadow at y=7
    c.hline(5, 26, 7, cw[3])
    c.vline(5, 7, 27, cw[4])

    # Quadrant color-coded corner ticks & perimeter 5-second dial markers around center (cx=15.5, cy=17.5)
    # 12 perimeter tick dots on circle r ~ 8.5
    tick_coords = [
        (11, 9), (20, 9),
        (8, 12), (23, 12),
        (8, 23), (23, 23),
        (11, 25), (20, 25),
    ]
    for tx, ty in tick_coords:
        c.set(tx, ty, cw[1])

    # Crisp 3x5 pixel numerals for "60" (top), "15" (right), "30" (bottom), "45" (left)
    DIGITS_3X5 = {
        "0": ["111", "101", "101", "101", "111"],
        "1": ["010", "110", "010", "010", "111"],
        "3": ["111", "001", "111", "001", "111"],
        "4": ["101", "101", "111", "001", "001"],
        "5": ["111", "100", "111", "001", "111"],
        "6": ["111", "100", "111", "101", "111"],
    }

    def draw_num2(txt: str, ox: int, oy: int, col: RGBA) -> None:
        for idx_ch, ch in enumerate(txt):
            pat = DIGITS_3X5[ch]
            dx0 = ox + idx_ch * 4
            for ry_i, row_s in enumerate(pat):
                for rx_i, bit in enumerate(row_s):
                    if bit == "1":
                        c.set(dx0 + rx_i, oy + ry_i, col)

    # Subtle grey quadrant crosshairs through center (x=15..16, y=17)
    c.hline(13, 18, 17, cw[4])
    c.vline(15, 14, 20, cw[4])

    # Cardinal 15 / 30 / 45 / 60 markers
    draw_num2("60", 12, 8, rd[2])   # top center (x=12..18, y=8..12)
    draw_num2("30", 12, 22, nv[1])  # bottom center (x=12..18, y=22..26)
    draw_num2("15", 19, 15, nv[1])  # right (x=19..25, y=15..19)
    draw_num2("45", 6, 15, nv[1])   # left (x=6..12, y=15..19)

    # Iconic 4-Arm Quadrant Sweep Cross Hands radiating from (15..16, 17):
    # 1) Bold RED primary sweep hand pointing up-right (~7 sec: 16,17 -> 20,12)
    c.line(16, 17, 20, 12, rd[3])
    c.line(15, 17, 19, 12, rd[2])
    # 2) Bold DARK-KURO opposite sweep hand pointing down-left (~37 sec: 15,17 -> 11,22)
    c.line(15, 17, 11, 22, kr[0])
    c.line(16, 18, 12, 22, kr[1])
    # 3) Perpendicular YELLOW & GREEN auxiliary quadrant arms (up-left & down-right)
    c.line(15, 16, 11, 13, yl[3])
    c.line(16, 18, 19, 21, gr[3])

    # Gleaming central hub cap (x=15..16, y=17..18)
    c.fill_rect(15, 17, 16, 18, kr[1])
    c.set(15, 17, wh[6])

    c.save("jp-j09-pool-clock-pace")


# ==============================================================================
# 10. jp-j09-pool-fence-screen (64x48, 4x3, Class A)
# 수영장 청록 가림막 펜스 (아연도금 금속 프레임과 세로 청록색 루버 알루미늄 슬랫으로 된 야외 수영장 가림막 담장)
# ==============================================================================
def gen_pool_fence_screen() -> None:
    c = Canvas(64, 48)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cc = P["concrete"]
    pv = P["pavement"]
    tl = P["teal"]
    md = P["midori"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    kr = P["kuro"]

    # Ground contact shadow along fence base
    c.shadow_rect(1, 42, 62, 46, pv[0], pv[1])

    # --- 1. Low Poolside Concrete Foundation Curb (x=2..61, y=35..44) ---
    c.fill_rect(2, 35, 61, 44, cc[0])
    # 3/4 concrete curb top ledge (y=35..37)
    c.hline(3, 60, 35, cc[6])
    c.hline(3, 60, 36, cc[5])
    c.hline(3, 60, 37, cc[4])
    # Vertical front concrete curb face (y=38..43)
    for y in range(38, 44):
        for x in range(3, 61):
            col = cc[3] if y < 41 else cc[2]
            if y == 43:
                col = cc[1]  # wet poolside moisture line at bottom
            if x in (21, 42):
                col = cc[1]  # concrete expansion joint seams
            c.set(x, y, col)
    # Subtle sky-blue pool deck tile edging strip along base
    for tx in range(4, 60, 4):
        c.hline(tx, tx + 2, 43, gl[3])

    # --- 2. Three Bays of Vertical Teal-Green Louvered Aluminum Privacy Slats (y=7..33) ---
    bays = ((5, 20), (23, 40), (43, 58))
    for bx1, bx2 in bays:
        c.fill_rect(bx1, 7, bx2, 33, tl[0])
        for x in range(bx1, bx2 + 1):
            # Each vertical louver blade is 3px wide:
            # col_mod 0 = sunlit angled aluminum edge (tl[4]/tl[5])
            # col_mod 1 = rich teal anodized blade face (tl[3]/tl[2])
            # col_mod 2 = recessed louver shadow gap (tl[0]/md[1])
            mod = (x - bx1) % 3
            for y in range(7, 34):
                # Subtle diagonal sun-sheen band across anodized aluminum slats
                sheen = 26 <= (x + y) <= 34 or 52 <= (x + y) <= 60
                if y == 7:
                    c.set(x, y, tl[1])  # shadow under top galvanized rail
                elif mod == 0:
                    c.set(x, y, tl[5] if sheen else tl[4])
                elif mod == 1:
                    c.set(x, y, tl[4] if sheen else (tl[3] if y < 26 else tl[2]))
                else:
                    c.set(x, y, tl[1] if sheen else tl[0])

    # --- 3. Galvanized Metal Frame Rails & 4 Vertical Structural Posts ---
    # Top, Mid, and Bottom horizontal galvanized frame rails spanning x=4..59
    # Top rail (y=5..6)
    c.hline(4, 59, 4, sl[1])
    c.hline(4, 59, 5, wh[6])
    c.hline(4, 59, 6, sl[4])
    c.hline(4, 59, 7, sl[1])

    # Middle horizontal wind-bracing rail across louvers (y=19..20)
    c.hline(4, 59, 19, sl[5])
    c.hline(4, 59, 20, sl[2])

    # Bottom louver sill rail above concrete curb (y=33..34)
    c.hline(4, 59, 33, sl[5])
    c.hline(4, 59, 34, sl[2])

    # Four sturdy galvanized vertical posts anchored into concrete curb (x=2..4, 20..22, 41..43, 59..61)
    for px in (2, 20, 41, 59):
        # 3D square post cap finial at y=2..3
        c.fill_rect(px, 2, px + 2, 3, sl[1])
        c.set(px + 1, 2, wh[6])
        c.hline(px, px + 2, 3, sl[5])
        # Post shaft (y=4..36)
        for y in range(4, 36):
            c.set(px, y, sl[1])
            c.set(px + 1, y, wh[6] if y % 8 == 0 else sl[5])
            c.set(px + 2, y, sl[2])
        # Bolted steel base flange on concrete curb ledge (y=35..36)
        c.fill_rect(px - 1 if px > 2 else px, 35, px + 3 if px < 59 else px + 2, 36, sl[2])
        c.set(px + 1, 35, wh[6])

    # Classic Japanese school pool enamel notice placard mounted center bay ("立入禁止", x=27..36, y=11..17)
    c.fill_rect(27, 11, 36, 17, wh[6])
    c.stroke_rect(27, 11, 36, 17, sl[1])
    # Tiny red prohibition emblem on left + blue/dark text bars on right
    c.stroke_rect(28, 13, 30, 15, rd[3])
    c.set(29, 14, rd[4])
    c.hline(32, 35, 13, bl[2])
    c.hline(32, 34, 15, kr[2])

    c.save("jp-j09-pool-fence-screen")


ITEMS = [
    ("jp-j09-pool-starting-blk", 3, 2, "B"),
    ("jp-j09-pool-lane-divider", 4, 1, "C"),
    ("jp-j09-pool-metal-ladder", 2, 2, "B"),
    ("jp-j09-pool-shower-row", 4, 3, "A"),
    ("jp-j09-pool-lifeguard-ch", 2, 3, "A"),
    ("jp-j09-pool-kickboard-rk", 3, 2, "B"),
    ("jp-j09-pool-shade-tent", 4, 3, "A"),
    ("jp-j09-pool-footbath-dip", 3, 2, "C"),
    ("jp-j09-pool-clock-pace", 2, 3, "A"),
    ("jp-j09-pool-fence-screen", 4, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 358
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J09 Japanese Outdoor 25m School Swimming Pool - Batch j09_b05 (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (266 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j09-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_pool_starting_blk()
    gen_pool_lane_divider()
    gen_pool_metal_ladder()
    gen_pool_shower_row()
    gen_pool_lifeguard_ch()
    gen_pool_kickboard_rk()
    gen_pool_shade_tent()
    gen_pool_footbath_dip()
    gen_pool_clock_pace()
    gen_pool_fence_screen()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
