#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for micro-batch modern_city-b18 (10 items).

Every sprite is individually hand-authored with custom 3/4 top-down orthographic
geometry, distinct non-boxy silhouettes, upper-left directional lighting, rich
material texture, and strict hunter-gate.json palette & binary alpha compliance.
Zero generic box templates are used.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b18_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    """Minimal pixel buffer (strictly binary alpha, zero shared box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            for x in range(xa, xb + 1):
                self.buf[y][x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def span(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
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
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(path)


# ---------------------------------------------------------------------------
# 1. mc-in-r10-mart-veg-pyramid (48x32) - 채소 피라미드 매대(3칸)
#    세 칸 나무 매대 - 양배추·당근 단·토마토 피라미드 + 가격표 + 하단 예비 상자/자루
# ---------------------------------------------------------------------------
def build_mart_veg_pyramid() -> Canvas:
    c = Canvas(48, 32)
    ch = P["cha"]
    dw = P["darkwood"]
    ea = P["earth"]
    fo = P["foliage"]
    gr = P["green"]
    md = P["midori"]
    og = P["orange"]
    ak = P["aka"]
    rd = P["red"]
    mp = P["maple"]
    pk = P["pink"]
    wh = P["white"]
    ku = P["kuro"]
    st = P["steel"]

    # Grounded contact shadow shifted lower-right
    c.hline(3, 45, 29, ku[1])
    c.hline(2, 46, 30, ku[0])
    c.hline(4, 45, 31, ku[0])

    # Open lower crate storage recess (x=4..43, y=21..27)
    c.span(4, 21, 43, 27, dw[0])
    c.hline(4, 43, 27, ch[3])
    c.hline(4, 43, 28, dw[1])

    # Lower bay contents:
    # Left spare slatted wood crate with extra cabbage heads (x=5..14, y=22..26)
    c.span(5, 23, 14, 26, ch[3])
    c.hline(5, 14, 23, ch[5])
    c.hline(5, 14, 25, dw[1])
    c.vline(5, 23, 26, ch[1])
    c.vline(14, 23, 26, ch[1])
    for gx in (7, 11):
        c.span(gx, 21, gx + 2, 22, gr[3])
        c.px(gx, 21, gr[5])

    # Center twin tied burlap root sacks (x=16..28, y=22..26)
    for sx0, sx1 in [(18, 23), (24, 28)]:
        c.span(sx0, 23, sx1, 26, ea[2])
        c.hline(sx0 + 1, sx1 - 1, 22, ea[4])
        c.hline(sx0, sx1 - 1, 24, ea[3])
        c.px(sx0 + 2, 21, ea[5])
        c.hline(sx0 + 1, sx1 - 1, 23, rd[3])  # red twine tie

    # Right spare slatted crate with extra tomatoes (x=32..42, y=22..26)
    c.span(32, 23, 42, 26, ch[3])
    c.hline(32, 42, 23, ch[5])
    c.hline(32, 42, 25, dw[1])
    c.vline(32, 23, 26, ch[1])
    c.vline(42, 23, 26, ch[1])
    for tx in (34, 38):
        c.span(tx, 21, tx + 2, 22, rd[3])
        c.px(tx, 21, rd[5])

    # Four sturdy vertical oak timber posts (parallel outer verticals, zero trapezoid)
    c.vline(2, 5, 29, dw[1])
    c.vline(3, 5, 29, ch[5])
    c.vline(4, 16, 29, ch[3])
    c.vline(16, 5, 29, ch[4])
    c.vline(17, 5, 29, ch[2])
    c.vline(30, 5, 29, ch[4])
    c.vline(31, 5, 29, ch[2])
    c.vline(43, 16, 29, ch[4])
    c.vline(44, 5, 29, ch[2])
    c.vline(45, 5, 29, dw[0])

    # Back wooden headboard rail (3px 3/4 top thickness y=4..6) & recessed dark trough
    c.hline(2, 45, 4, dw[1])
    c.hline(3, 44, 5, ch[6])
    c.hline(3, 44, 6, ch[4])
    c.span(4, 7, 15, 15, dw[1])
    c.span(18, 7, 29, 15, dw[1])
    c.span(32, 7, 43, 15, dw[1])

    # Internal wooden bay dividers stepping forward in 3/4 view (x=16..17, x=30..31)
    for dx in (16, 30):
        c.vline(dx, 5, 16, ch[5])
        c.vline(dx + 1, 5, 16, ch[2])
        c.px(dx, 5, ch[7])

    # --- BAY 1 (x=4..15): Stepped Green Cabbage Pyramid ---
    def draw_cabbage(cx: int, cy: int, r: int = 2) -> None:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 1:
                    col = gr[3]
                    if dx + dy <= -2:
                        col = gr[5]
                    elif dx + dy == -1:
                        col = gr[4]
                    elif dx + dy >= 2:
                        col = fo[1]
                    elif dy >= 1:
                        col = fo[2]
                    c.px(cx + dx, cy + dy, col)
        c.px(cx - 1, cy - 1, md[7])
        c.px(cx, cy - 1, gr[5])
        c.px(cx, cy, md[6])
        c.px(cx + 1, cy + 1, fo[3])

    draw_cabbage(8, 4, 2)
    draw_cabbage(12, 5, 2)
    draw_cabbage(6, 9, 2)
    draw_cabbage(10, 8, 2)
    draw_cabbage(13, 9, 2)
    draw_cabbage(6, 13, 2)
    draw_cabbage(10, 13, 2)
    draw_cabbage(14, 13, 2)

    # --- BAY 2 (x=18..29): Tapered Bundled Fresh Carrots Pyramid ---
    def carrot_bunch(x0: int, y0: int, w_body: int = 7) -> None:
        # Tapered conical orange carrots pointing left, feathery green tops on right
        c.hline(x0 + 2, x0 + w_body - 1, y0, og[5])
        c.hline(x0, x0 + w_body - 1, y0 + 1, og[4])
        c.px(x0, y0 + 1, og[3])  # pointed carrot tip
        c.hline(x0 + 1, x0 + w_body - 1, y0 + 2, og[3])
        c.hline(x0 + 2, x0 + w_body - 2, y0 + 3, og[1])
        # Root growth rings & warm highlight
        c.px(x0 + 3, y0 + 1, ak[6])
        c.px(x0 + 5, y0 + 2, og[2])
        # Crisp white paper binding tape around bundle
        c.vline(x0 + w_body - 2, y0, y0 + 2, wh[6])
        c.px(x0 + w_body - 2, y0 + 3, wh[3])
        # Feathery green carrot foliage tufting right
        tx = x0 + w_body
        c.px(tx, y0 - 1, gr[5])
        c.px(tx, y0, gr[4])
        c.px(tx + 1, y0, fo[5])
        c.px(tx, y0 + 1, fo[4])
        c.px(tx + 1, y0 + 1, fo[2])

    carrot_bunch(20, 3, 7)
    carrot_bunch(18, 7, 7)
    carrot_bunch(21, 8, 6)
    carrot_bunch(18, 12, 7)
    carrot_bunch(21, 12, 6)

    # --- BAY 3 (x=32..43): Nested 3D Glossy Red Tomato Pyramid ---
    def draw_tomato(cx: int, cy: int, shaded: bool = False) -> None:
        if shaded:
            c.span(cx - 1, cy - 1, cx + 2, cy + 2, mp[2])
            c.px(cx, cy - 1, rd[3])
            c.px(cx + 1, cy - 1, gr[2])
            return
        c.hline(cx, cx + 1, cy - 1, rd[4])
        c.hline(cx - 1, cx + 2, cy, rd[3])
        c.hline(cx - 1, cx + 2, cy + 1, mp[3])
        c.hline(cx, cx + 1, cy + 2, mp[1])
        c.px(cx - 1, cy, rd[4])
        c.px(cx, cy, pk[5])          # glossy upper-left highlight
        c.px(cx + 2, cy + 1, mp[1])
        c.px(cx + 1, cy - 1, gr[4])  # crisp green calyx star

    # Backfill nestled tomatoes so pyramid has zero hollow horizontal gaps!
    draw_tomato(35, 6, shaded=True)
    draw_tomato(39, 6, shaded=True)
    draw_tomato(34, 11, shaded=True)
    draw_tomato(37, 11, shaded=True)
    draw_tomato(41, 11, shaded=True)
    # Apex tomatoes breaking upper silhouette (y=2..6)
    draw_tomato(37, 4)
    # Second tier (2 tomatoes)
    draw_tomato(35, 7)
    draw_tomato(39, 7)
    # Third tier (3 tomatoes)
    draw_tomato(34, 10)
    draw_tomato(37, 10)
    draw_tomato(41, 10)
    # Front base tier (4 tomatoes nestled behind wooden rail)
    draw_tomato(33, 13)
    draw_tomato(36, 13)
    draw_tomato(39, 13)
    draw_tomato(42, 13)

    # --- Front 3/4 Timber Retaining Lip & Hanging Price Tags (y=16..20) ---
    c.hline(2, 45, 16, ch[7])
    c.hline(2, 45, 17, ch[5])
    c.hline(2, 45, 18, ch[4])
    c.hline(2, 45, 19, ch[3])
    c.hline(2, 45, 20, dw[1])
    for kx in (6, 14, 26, 34, 42):
        c.px(kx, 18, ch[2])
        c.px(kx + 1, 17, ch[6])

    # Three clipped market price cards
    for px0, accent in [(7, gr[3]), (21, og[4]), (35, rd[3])]:
        c.hline(px0 + 1, px0 + 3, 16, st[5])
        c.span(px0, 17, px0 + 4, 20, wh[6])
        c.hline(px0, px0 + 4, 17, accent)
        c.px(px0 + 1, 19, ku[2])
        c.px(px0 + 3, 19, ku[2])
        c.hline(px0, px0 + 4, 21, dw[0])

    return c


# ---------------------------------------------------------------------------
# 2. mc-in-r10-train-cab-desk (48x32) - 운전대 계기판(3칸)
#    속도·압력계, 주간 제어기 T 손잡이, ATS 모니터, 시각표 꽂이가 있는 검은 경사 콘솔(북향)
# ---------------------------------------------------------------------------
def build_train_cab_desk() -> Canvas:
    c = Canvas(48, 32)
    ku = P["kuro"]
    ib = P["ibushi"]
    st = P["steel"]
    ik = P["ink"]
    gl = P["glass"]
    wh = P["white"]
    rd = P["red"]
    og = P["orange"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    ch = P["cha"]

    # Grounded contact shadow under left & right steel pedestals
    c.hline(3, 15, 29, ku[1])
    c.hline(2, 16, 30, ku[0])
    c.hline(32, 45, 29, ku[1])
    c.hline(32, 46, 30, ku[0])
    c.hline(16, 31, 28, ku[0])

    # --- Lower Console Pedestals & Recessed Driver Knee-Well (y=21..29) ---
    c.span(15, 21, 32, 27, ik[0])
    c.hline(15, 32, 21, ku[0])
    # Angled steel deadman foot treadle & horn pedal inside knee-well
    c.span(20, 25, 26, 27, st[3])
    c.hline(20, 26, 25, st[5])
    c.hline(20, 26, 28, ku[0])
    c.span(17, 26, 18, 27, og[4])

    # Left steel equipment pedestal (x=3..14, y=21..29)
    c.span(3, 21, 14, 29, ib[2])
    c.vline(3, 21, 29, ku[0])
    c.vline(4, 21, 28, ib[4])
    c.vline(14, 21, 29, ku[1])
    for vy in (23, 25, 27):
        c.hline(6, 11, vy, ku[0])
    c.span(11, 22, 12, 23, og[5])

    # Right steel breaker pedestal (x=33..44, y=21..29)
    c.span(33, 21, 44, 29, ib[2])
    c.vline(33, 21, 29, ku[1])
    c.vline(34, 21, 28, ib[3])
    c.vline(44, 21, 29, ku[0])
    c.span(36, 23, 41, 27, ib[1])
    c.hline(36, 41, 23, ku[0])
    c.px(37, 25, st[5])

    # --- Sculpted Upper Pods: Binnacle Hood + ATS Monitor + Timetable Stand ---
    # 1) Left-Center Hooded Gauge Binnacle (x=4..25, y=2..13)
    # 5px deep 3/4 top matte-charcoal cowl (y=2..6)
    c.hline(6, 23, 2, ku[1])
    c.span(5, 3, 24, 6, ku[3])
    c.hline(6, 23, 3, ku[5])
    c.hline(5, 22, 4, ku[4])
    c.hline(4, 25, 6, ku[6])
    c.hline(4, 25, 7, ku[0])
    c.vline(4, 4, 13, ku[1])
    c.vline(25, 4, 13, ku[0])

    # Recessed dark instrument cluster panel (x=5..24, y=8..13)
    c.span(5, 8, 24, 13, ik[0])
    # Circular analog speedometer cleanly visible above T-handle! (x=6..12, y=8..13)
    c.span(7, 8, 11, 13, wh[5])
    c.span(6, 9, 12, 12, wh[5])
    c.span(7, 9, 11, 12, gl[1])
    c.px(7, 9, gl[6])
    c.px(9, 9, wh[6])
    c.px(11, 9, gl[5])
    c.line(9, 11, 11, 9, rd[4])    # red speed needle
    c.px(9, 11, wh[6])

    # Dual air-brake pressure gauges (압력계, x=14..17 & x=19..22, y=9..12)
    for gx, needle_c in [(14, rd[4]), (19, og[5])]:
        c.span(gx, 9, gx + 3, 12, wh[5])
        c.span(gx + 1, 10, gx + 2, 11, wh[6])
        c.px(gx + 1, 10, needle_c)
        c.px(gx + 2, 11, ku[2])
    c.px(14, 8, gr[5])
    c.px(16, 8, gr[4])
    c.px(19, 8, og[5])
    c.px(21, 8, tl[5])
    c.px(23, 10, rd[4])

    # 2) Right-Center ATS Monitor Pod (x=26..37, y=4..14)
    c.hline(27, 36, 4, ku[1])
    c.span(26, 5, 37, 6, ku[4])
    c.hline(27, 36, 5, ku[5])
    c.span(26, 7, 37, 14, ku[2])
    c.vline(37, 5, 14, ku[0])
    # Glowing ATS LCD screen (x=28..35, y=8..13)
    c.span(28, 8, 35, 13, gl[0])
    c.hline(29, 34, 9, tl[5])
    c.hline(29, 32, 11, gr[4])
    c.hline(33, 34, 11, og[5])
    c.px(29, 12, wh[6])
    c.px(31, 12, wh[5])
    c.px(34, 12, gl[5])

    # 3) Upright Angled Timetable Holder (시각표 꽂이, x=38..45, y=2..14)
    c.span(38, 3, 45, 14, st[3])
    c.hline(39, 44, 2, st[5])
    c.vline(38, 3, 14, st[5])
    c.vline(45, 3, 14, ku[0])
    c.span(39, 4, 44, 13, wh[6])
    c.hline(39, 44, 4, bl[3])
    for sy in (6, 8, 10, 12):
        c.hline(40, 43, sy, st[4])
    c.px(40, 8, rd[3])
    c.px(41, 3, st[6])

    # --- Deep 7px 3/4 Sloped Master Control Deck (x=2..45, y=14..20) ---
    c.span(2, 14, 45, 19, ku[3])
    c.hline(3, 44, 14, ku[4])
    c.hline(2, 45, 19, ku[5])
    c.hline(2, 45, 20, ku[0])
    c.vline(2, 14, 20, ku[1])
    c.vline(45, 14, 20, ku[0])

    # Iconic T-Handle Master Controller (주간 제어기 T 손잡이) cleanly positioned on left deck!
    c.span(6, 16, 12, 18, ku[1])   # recessed notched quadrant gate
    c.vline(9, 15, 18, st[6])      # central chrome shaft
    c.vline(10, 15, 18, st[4])
    # Sculpted wide T-bar grip at y=14..15 with chrome crossbar & dark rubber grips
    c.hline(5, 13, 14, ku[6])
    c.hline(5, 13, 15, ku[1])
    c.hline(8, 10, 14, wh[6])      # gleaming chrome T-joint center
    c.px(5, 14, st[5]); c.px(13, 14, st[4])
    c.hline(6, 12, 19, ku[1])

    # Center control pushbuttons, emergency stop mushroom & cab radio handset (x=15..29)
    for bx, bc in [(16, gr[4]), (18, wh[6]), (20, og[5]), (22, bl[4])]:
        c.px(bx, 16, bc)
        c.px(bx, 17, ku[1])
    c.span(24, 16, 25, 17, rd[4])
    c.px(24, 16, rd[5])
    c.hline(24, 25, 18, og[5])
    c.span(27, 15, 29, 18, ku[1])
    c.vline(28, 15, 18, ku[4])

    # Right brake valve lever & reverser key switch (x=32..42)
    c.span(32, 16, 36, 18, st[2])
    c.line(34, 17, 38, 15, st[6])
    c.span(37, 14, 39, 15, ch[5])
    c.px(38, 14, ch[7])
    c.px(41, 16, st[6])
    c.px(42, 17, gr[4])

    return c


# ---------------------------------------------------------------------------
# 3. mc-in-r10-train-cab-windshield (48x32) - 운전실 전면 유리창
#    와이퍼 자국 유리 너머 터널 입구로 모이는 선로와 신호등, 위 행선 표시
# ---------------------------------------------------------------------------
def build_train_cab_windshield() -> Canvas:
    c = Canvas(48, 32)
    ku = P["kuro"]
    ib = P["ibushi"]
    st = P["steel"]
    ik = P["ink"]
    gl = P["glass"]
    tl = P["teal"]
    ti = P["tile"]
    co = P["concrete"]
    pv = P["pavement"]
    wh = P["white"]
    og = P["orange"]
    gr = P["green"]
    rd = P["red"]

    # --- Overhead Cab Bulkhead & LED Destination Display (y=1..8) ---
    c.hline(2, 45, 1, ku[1])
    c.span(1, 2, 46, 3, ku[4])
    c.hline(2, 45, 2, ib[5])
    c.span(1, 4, 46, 8, ku[2])
    c.hline(1, 46, 4, ku[3])
    c.hline(1, 46, 8, ku[0])

    c.hline(4, 11, 6, ku[4]);  c.hline(4, 11, 7, ku[0])
    c.hline(36, 43, 6, ku[4]); c.hline(36, 43, 7, ku[0])

    # Overhead LED Destination & Train Number Display (위 행선 표시, x=13..34, y=3..7)
    c.span(13, 3, 34, 7, ik[0])
    c.hline(13, 34, 3, st[3])
    c.span(15, 4, 18, 6, og[4])
    c.px(16, 5, wh[6])
    c.px(17, 5, og[5])
    for tx in (20, 21, 23, 25, 26, 28, 30, 31):
        c.px(tx, 4, tl[5])
        c.px(tx, 6, tl[4])
    for tx in (20, 22, 23, 25, 27, 28, 29, 31, 32):
        c.px(tx, 5, wh[6])

    # --- Heavy Armored Cab Frame Pillars (y=9..27) ---
    c.span(1, 9, 4, 27, ku[2])
    c.vline(1, 2, 29, ku[0])
    c.vline(2, 9, 27, ku[4])
    c.vline(4, 9, 27, ku[0])

    c.span(43, 9, 46, 27, ku[2])
    c.vline(43, 9, 27, ku[0])
    c.vline(45, 9, 27, ku[1])
    c.vline(46, 2, 29, ku[0])

    # --- Exterior Scene Through Panoramic Glass (x=5..42, y=9..26) ---
    c.span(5, 9, 42, 15, ti[3])
    c.hline(5, 42, 9, gl[2])
    # Sloped concrete approach retaining walls left & right
    c.span(5, 14, 14, 24, co[1])
    c.span(32, 14, 42, 24, co[1])
    for wy in (16, 19, 22):
        c.hline(5, 13, wy, pv[1])
        c.hline(33, 42, wy, pv[1])
    # Gravel trackbed ballast (y=21..26)
    c.span(5, 21, 42, 26, pv[2])
    for bx in range(6, 42, 3):
        c.px(bx, 23, pv[1])
        c.px(bx + 1, 25, pv[3])

    # Rounded Arched Concrete Tunnel Portal (터널 입구, x=14..32, y=10..22)
    c.span(14, 12, 32, 22, co[3])
    c.hline(16, 30, 10, co[4])
    c.hline(15, 31, 11, co[3])
    c.span(22, 10, 24, 12, co[5])  # arch keystone
    c.vline(14, 12, 22, pv[1])
    c.vline(32, 12, 22, pv[0])

    # Rounded pitch-dark Tunnel Mouth receding inward (x=17..29, y=13..22)
    c.span(17, 15, 29, 22, ik[0])
    c.hline(19, 27, 13, ik[0])
    c.hline(18, 28, 14, ik[0])
    # Concrete arch voussoir bevel around curved mouth
    c.px(18, 13, pv[1]); c.px(28, 13, pv[1])
    c.px(17, 14, pv[1]); c.px(29, 14, pv[1])
    # Distant tunnel wall guide lights receding inside
    c.px(20, 15, tl[4]); c.px(22, 17, tl[3])
    c.px(26, 15, tl[4]); c.px(24, 17, tl[3])

    # Converging Railway Tracks with distinct alternating Crossties (모이는 선로)
    for ty, sx0, sx1 in [(26, 9, 37), (24, 14, 32), (22, 18, 28), (20, 21, 25)]:
        c.hline(sx0, sx1, ty, pv[0])   # distinct horizontal wooden/concrete sleepers!
    for ty, sx0, sx1 in [(25, 12, 34), (23, 16, 30), (21, 20, 26)]:
        c.hline(sx0, sx1, ty, pv[2])   # gravel ballast visible between sleepers!
    # Gleaming twin steel rails converging into tunnel vanishing point
    c.line(10, 26, 21, 19, st[6])
    c.line(11, 26, 21, 20, st[4])
    c.line(36, 26, 25, 19, st[6])
    c.line(35, 26, 25, 20, st[4])

    # Trackside Railway Signal Mast & Glowing Green Aspect (신호등, x=7..11, y=11..24)
    c.vline(9, 17, 25, ku[0])
    c.vline(10, 17, 25, st[2])
    c.span(8, 11, 11, 17, ku[0])
    c.hline(8, 11, 11, ku[2])
    c.px(9, 12, rd[2])
    c.px(9, 14, og[2])
    c.span(9, 15, 10, 16, gr[5])
    c.px(9, 15, wh[6])
    c.px(7, 15, gr[3])
    c.px(12, 15, gr[3])

    # Misted outer corners & Swept Wiper Arcs (와이퍼 자국)
    for wx, wy in [(5, 14), (6, 12), (8, 11), (10, 10), (13, 10), (25, 10), (28, 11), (30, 12), (32, 14)]:
        c.px(wx, wy, gl[5])
    for mx, my in [(5, 9), (6, 9), (7, 9), (5, 10), (6, 10), (5, 11), (31, 9), (32, 9), (32, 10)]:
        c.px(mx, my, gl[4])
    for wx, wy in [(36, 13), (38, 11), (40, 11), (42, 13)]:
        c.px(wx, wy, gl[5])
    c.line(15, 12, 12, 15, gl[6])
    c.line(38, 14, 36, 16, gl[6])

    # Asymmetric cab window mullion (x=33..34)
    c.vline(33, 9, 27, ku[1])
    c.vline(34, 9, 27, ku[3])

    # Pantograph Windshield Wiper Blades resting on glass
    c.span(18, 25, 20, 26, ku[1])
    c.line(19, 25, 14, 16, ku[1])
    c.vline(14, 12, 20, ku[0])
    c.px(14, 15, st[4])
    c.px(39, 26, ku[1])
    c.line(39, 25, 38, 17, ku[1])
    c.vline(38, 14, 20, ku[0])

    # --- 3/4 Interior Cab Window Sill Ledge (y=27..30) ---
    c.hline(1, 46, 27, ib[5])
    c.hline(1, 46, 28, ib[4])
    for vx in range(7, 41, 5):
        c.hline(vx, vx + 2, 28, ku[1])
    c.hline(1, 46, 29, ku[2])
    c.hline(2, 45, 30, ku[0])

    return c


# ---------------------------------------------------------------------------
# 4. mc-in-r10-train-seat7-blue-n (64x32) - 7인석 롱시트 파랑(북향)
#    남쪽 벽 파랑 모켓 7인석 - 등받이가 보이고 북쪽을 본다 (2+3+2 폴·유리 칸막이)
# ---------------------------------------------------------------------------
def build_train_seat7_blue_n() -> Canvas:
    c = Canvas(64, 32)
    bl = P["blue"]
    nv = P["navy"]
    st = P["steel"]
    ib = P["ibushi"]
    gl = P["glass"]
    wh = P["white"]
    ku = P["kuro"]
    tl = P["teal"]

    # Grounded contact shadow along south floor base
    c.hline(2, 61, 29, ku[1])
    c.hline(1, 62, 30, ku[0])
    c.hline(3, 61, 31, ku[0])

    # --- Curved Stainless & Frosted-Glass Draught Partitions (소데시키리, x=1..4 & x=59..62) ---
    # Jutting NORTH (y=2..28) flanking the 7-passenger seat deck
    c.hline(2, 3, 2, st[5])
    c.span(1, 3, 4, 24, st[4])
    c.vline(1, 3, 29, ku[1])
    c.vline(2, 3, 28, st[6])
    c.span(2, 4, 3, 9, gl[5])      # frosted cyan glass upper baffle
    c.vline(2, 4, 8, gl[6])
    c.vline(4, 3, 11, st[2])

    c.hline(60, 61, 2, st[4])
    c.span(59, 3, 62, 24, st[3])
    c.vline(59, 3, 11, ku[1])
    c.span(60, 4, 61, 9, gl[4])
    c.px(60, 4, gl[6])
    c.vline(61, 3, 28, st[4])
    c.vline(62, 3, 29, ku[0])

    # --- North-Projecting 7-Passenger Blue Moquette Seat Deck (x=5..58, y=4..10) ---
    seats = [(5, 11), (13, 19), (21, 27), (29, 35), (37, 43), (45, 51), (53, 58)]
    for idx, (sx0, sx1) in enumerate(seats):
        c.hline(sx0 + 1, sx1 - 1, 4, nv[1])
        c.hline(sx0, sx1, 5, bl[5])            # north waterfall knee-roll highlight
        c.span(sx0, 6, sx1, 10, bl[3])
        c.hline(sx0 + 1, sx1 - 1, 6, bl[4])
        c.hline(sx0 + 1, sx1 - 1, 8, nv[3])    # contoured bucket pan hollow
        c.px(sx0 + 2, 7, tl[5] if idx % 2 == 0 else bl[5])
        c.px(sx1 - 2, 9, bl[4])
        c.hline(sx0, sx1, 10, nv[2])

    for dx in (12, 20, 28, 36, 44, 52):
        c.vline(dx, 5, 10, nv[1])

    # --- Thick 6px 3/4 Upholstered 7-Bay Backrest Top Crest (x=5..58, y=10..15) ---
    for idx, (sx0, sx1) in enumerate(seats):
        c.hline(sx0 + 1, sx1 - 1, 10, nv[1])
        c.span(sx0, 11, sx1, 15, bl[4])
        c.hline(sx0 + 1, sx1 - 1, 11, bl[5])   # sunlit upper-left headrest roll
        if idx < 4:
            c.px(sx0 + 2, 11, wh[5])
        c.hline(sx0, sx1, 14, bl[3])
        c.hline(sx0, sx1, 15, bl[5])           # tailored south piping welt

    for dx in (12, 20, 28, 36, 44, 52):
        c.px(dx, 11, nv[1])
        c.vline(dx, 12, 15, nv[2])

    # --- South Rear Upholstered Backrest Face (y=16..24, like gold sofa-n!) ---
    c.hline(4, 59, 16, nv[1])
    c.span(4, 17, 59, 23, nv[2])
    for sx0, sx1 in seats:
        c.span(sx0 + 1, 18, sx1 - 1, 22, nv[3])
        c.hline(sx0 + 1, sx1 - 1, 22, bl[2])
    for dx in (12, 20, 28, 36, 44, 52):
        c.vline(dx, 16, 23, nv[1])

    # Brushed stainless lower seat-frame rail (y=24)
    c.hline(2, 61, 24, st[5])

    # Twin Chrome Grab-Pole Stanchions at 2 | 3 | 2 subway divisions (x=20 & x=44)
    for px_pole in (20, 44):
        c.vline(px_pole, 2, 24, st[5])
        c.px(px_pole, 2, wh[6])
        c.px(px_pole + 1, 3, st[2])
        c.px(px_pole, 11, wh[6])

    # --- Recessed Commuter Under-Seat Heater Louver Grille & Pedestals (y=25..29) ---
    c.span(3, 25, 60, 29, ku[0])
    for gx0, gx1 in [(6, 18), (23, 41), (46, 57)]:
        c.span(gx0, 26, gx1, 28, ib[2])
        for lx in range(gx0 + 1, gx1, 2):
            c.vline(lx, 26, 28, ku[0])
    for fx in (3, 19, 43, 59):
        c.span(fx, 25, fx + 1, 29, st[4])
        c.vline(fx + 1, 25, 29, st[2])

    return c


# ---------------------------------------------------------------------------
# 5. mc-in-r10-train-seat7-green-n (64x32) - 7인석 롱시트 초록(북향)
#    남쪽 벽 초록 모켓 7인석 - 등받이와 창턱 레일이 보이고 북쪽 통로를 본다
# ---------------------------------------------------------------------------
def build_train_seat7_green_n() -> Canvas:
    c = Canvas(64, 32)
    gr = P["green"]
    fo = P["foliage"]
    md = P["midori"]
    ch = P["cha"]
    dw = P["darkwood"]
    st = P["steel"]
    wh = P["white"]
    ku = P["kuro"]

    # Grounded contact shadow
    c.hline(2, 61, 29, ku[1])
    c.hline(1, 62, 30, ku[0])
    c.hline(3, 61, 31, ku[0])

    # --- Classic Curved Chrome Pipe End-Armrests & Mahogany Cheeks (x=2..4 & x=59..61) ---
    c.hline(2, 4, 3, st[6])
    c.vline(2, 4, 14, st[5])
    c.vline(3, 5, 14, dw[3])
    c.vline(4, 4, 13, fo[1])
    c.vline(2, 18, 29, dw[1])
    c.vline(3, 18, 28, ch[4])

    c.hline(59, 61, 3, st[5])
    c.vline(59, 4, 13, fo[0])
    c.vline(60, 5, 14, dw[2])
    c.vline(61, 4, 14, st[4])
    c.vline(60, 18, 28, ch[3])
    c.vline(61, 18, 29, dw[0])

    # --- North-Projecting 7-Passenger Plush Emerald Moquette Deck (x=5..58, y=4..10) ---
    seats = [(5, 11), (13, 19), (21, 27), (29, 35), (37, 43), (45, 51), (53, 58)]
    for sx0, sx1 in seats:
        c.hline(sx0 + 1, sx1 - 1, 4, fo[1])
        c.hline(sx0, sx1, 5, gr[4])
        c.span(sx0, 6, sx1, 10, fo[4])
        c.hline(sx0 + 1, sx1 - 1, 6, gr[4])
        mid_x = (sx0 + sx1) // 2
        c.vline(mid_x, 6, 9, fo[2])            # classic tufted pleat rib
        c.px(mid_x - 1, 7, gr[5])
        c.px(mid_x + 1, 7, md[5])
        c.hline(sx0, sx1, 10, fo[2])

    for dx in (12, 20, 28, 36, 44, 52):
        c.vline(dx, 5, 10, fo[0])

    # --- Plump 5px 3/4 Green Moquette Backrest Top Roll (x=5..58, y=10..14) ---
    for idx, (sx0, sx1) in enumerate(seats):
        c.hline(sx0 + 1, sx1 - 1, 10, fo[1])
        c.span(sx0, 11, sx1, 14, gr[3])
        c.hline(sx0 + 1, sx1 - 1, 11, gr[5] if idx < 5 else md[6])
        c.hline(sx0, sx1, 12, gr[4])
        c.hline(sx0, sx1, 14, fo[3])
        c.px((sx0 + sx1) // 2, 12, fo[2])

    for dx in (12, 20, 28, 36, 44, 52):
        c.px(dx, 11, fo[0])
        c.vline(dx, 12, 14, fo[1])

    for px_clip in (20, 44):
        c.px(px_clip, 5, wh[6])
        c.vline(px_clip, 11, 14, st[5])

    # --- Overhanging 3/4 South Window-Sill Rail (창턱 레일, x=1..62, y=15..18) ---
    c.hline(1, 62, 15, ch[6])      # warm mahogany window-sill ledge
    c.hline(1, 62, 16, st[4])      # recessed aluminum window sash track rail
    for wx in (10, 24, 39, 53):
        c.hline(wx, wx + 2, 16, ku[1])
        c.px(wx - 1, 16, wh[6])
    c.hline(1, 62, 17, ch[7])      # sunlit 3/4 bullnose front sill edge
    c.hline(1, 62, 18, ch[3])      # sill lip
    c.vline(1, 15, 18, dw[1])
    c.vline(62, 15, 18, dw[0])

    # --- Rich Dark-Olive & Mahogany Seat-Back Rear Wainscot (y=19..24) ---
    c.hline(3, 60, 19, dw[0])      # eave shadow under window-sill rail
    c.span(4, 20, 59, 23, fo[1])
    for sx0, sx1 in seats:
        c.span(sx0 + 1, 20, sx1 - 1, 22, md[2])
        c.hline(sx0 + 1, sx1 - 1, 22, fo[3])
    for dx in (12, 20, 28, 36, 44, 52):
        c.vline(dx, 20, 23, dw[1])
    c.hline(3, 60, 24, ch[4])      # mahogany lower seat rail

    # --- Classic Recessed Under-Seat Radiator Heater Grille & Cast Legs (y=25..29) ---
    c.span(3, 25, 60, 29, md[0])
    for gx0, gx1 in [(6, 15), (19, 30), (34, 45), (49, 57)]:
        for lx in range(gx0, gx1 + 1, 2):
            c.vline(lx, 26, 28, ku[0])
            c.px(lx + 1, 27, md[3])
    for fx in (3, 16, 31, 47, 59):
        c.span(fx, 25, fx + 1, 29, st[3])
        c.vline(fx, 25, 29, st[5])

    return c


# ---------------------------------------------------------------------------
# 6. mc-in-r10b-hosp-anesthesia (16x32) - 마취기
#    모니터를 올린 마취기 - 유량계 관, 검은 벨로스, 아래 파란 산소·초록 아산화질소 통
# ---------------------------------------------------------------------------
def build_hosp_anesthesia() -> Canvas:
    c = Canvas(16, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    ik = P["ink"]
    gl = P["glass"]
    bl = P["blue"]
    gr = P["green"]
    tl = P["teal"]
    og = P["orange"]
    rd = P["red"]

    # Grounded contact shadow
    c.hline(2, 14, 30, ku[0])
    c.hline(3, 13, 31, ku[0])

    # --- Top Patient Vital-Signs Monitor (x=5..13, y=1..7) ---
    c.hline(6, 12, 1, cw[3])
    c.hline(5, 13, 2, wh[6])
    c.span(5, 3, 13, 7, ku[2])
    c.vline(5, 2, 7, cw[4])
    c.vline(13, 2, 7, ku[0])
    c.span(6, 3, 12, 6, ik[0])
    c.px(6, 4, gr[4]); c.px(7, 4, gr[5]); c.px(8, 3, wh[6]); c.px(9, 5, gr[4]); c.px(10, 4, gr[5])
    c.hline(6, 10, 6, tl[5])
    c.px(12, 4, og[5])
    c.px(12, 6, gr[5])
    c.span(8, 8, 10, 8, st[3])

    # --- Left Side-Mounted Glass Bellows Dome (검은 벨로스, x=1..5, y=7..15) ---
    c.hline(2, 4, 7, st[5])
    c.span(1, 8, 5, 14, gl[4])
    c.vline(1, 8, 14, gl[3])
    c.vline(5, 8, 14, gl[2])
    # Distinct pleated black accordion bellows inside clear dome (x=2..4, y=9..14)
    for by in (9, 11, 13):
        c.hline(2, 4, by, ku[0])
    for by in (10, 12, 14):
        c.hline(2, 4, by, ku[2])
    c.vline(2, 8, 9, gl[6])        # crisp glass dome specular glint
    c.hline(1, 5, 15, st[4])

    # --- Right Flowmeter Tube Bank & Vaporizer (유량계 관, x=6..14, y=9..15) ---
    c.span(6, 9, 14, 15, cw[4])
    c.hline(6, 14, 9, wh[6])
    c.vline(14, 9, 15, cw[1])
    c.span(7, 10, 12, 14, ik[0])
    c.vline(8, 10, 13, gl[5]);  c.px(8, 11, wh[6]);  c.px(8, 14, bl[4])
    c.vline(10, 10, 13, gl[5]); c.px(10, 12, wh[6]); c.px(10, 14, gr[4])
    c.vline(12, 10, 13, gl[4]); c.px(12, 10, wh[6]); c.px(12, 14, wh[5])
    c.span(13, 12, 14, 14, rd[3])
    c.px(13, 12, og[5])

    # --- 3/4 Work Tray & Corrugated Breathing Hose (x=2..14, y=16..18) ---
    c.hline(2, 14, 16, wh[6])
    c.hline(2, 14, 17, cw[4])
    c.hline(2, 14, 18, st[2])
    c.vline(1, 16, 20, tl[4])
    c.px(1, 17, tl[5])
    c.px(1, 19, tl[2])
    c.px(2, 21, tl[3])

    # --- Open Lower Chassis with Blue O2 & Green N2O Gas Cylinders (y=19..28) ---
    c.span(2, 19, 13, 27, ik[0])
    c.vline(2, 19, 28, st[4])
    c.vline(13, 19, 28, st[2])

    # Left Blue Oxygen Cylinder (파란 산소 통, x=3..7, y=19..27)
    c.px(5, 19, st[6])
    c.hline(4, 6, 20, wh[5])
    c.vline(3, 21, 27, bl[2])
    c.vline(4, 21, 27, bl[5])
    c.vline(5, 21, 27, bl[4])
    c.vline(6, 21, 27, bl[2])
    c.vline(7, 21, 27, bl[0])

    # Right Green Nitrous Oxide Cylinder (초록 아산화질소 통, x=8..12, y=19..27)
    c.px(10, 19, st[6])
    c.hline(9, 11, 20, gr[5])
    c.vline(8, 21, 27, gr[2])
    c.vline(9, 21, 27, gr[5])
    c.vline(10, 21, 27, gr[3])
    c.vline(11, 21, 27, gr[2])
    c.vline(12, 21, 27, gr[0])
    c.hline(3, 12, 24, st[4])

    # Rolling Steel Base & Locking Medical Casters (y=28..30)
    c.hline(2, 13, 28, st[5])
    c.span(2, 29, 4, 30, ku[2]);   c.px(3, 29, st[5])
    c.span(11, 29, 13, 30, ku[1]); c.px(12, 29, st[4])

    return c


# ---------------------------------------------------------------------------
# 7. mc-in-r10b-hosp-crash-cart (16x32) - 응급 카트
#    서랍 붙은 빨간 카트, 위에 제세동기와 패들 + 옆 손잡이·샤프스 통
# ---------------------------------------------------------------------------
def build_hosp_crash_cart() -> Canvas:
    c = Canvas(16, 32)
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    ik = P["ink"]
    gr = P["green"]
    og = P["orange"]
    bl = P["blue"]

    # Grounded contact shadow
    c.hline(2, 14, 30, ku[0])
    c.hline(3, 13, 31, ku[0])

    # --- Top Portable Defibrillator & Holstered Shock Paddles (제세동기와 패들, y=2..9) ---
    c.hline(6, 9, 2, ku[3])
    c.hline(4, 11, 3, wh[6])
    c.span(4, 4, 11, 9, cw[4])
    c.vline(4, 4, 9, wh[5])
    c.vline(11, 4, 9, cw[1])
    # Crisp dark ECG screen with clean green QRS spike (x=5..9, y=5..7)
    c.span(5, 5, 9, 7, ik[0])
    c.px(5, 6, gr[4]); c.px(6, 6, gr[5]); c.px(7, 5, wh[6]); c.px(8, 7, gr[4]); c.px(9, 6, gr[5])
    # Energy dial & red shock button on right bezel
    c.px(10, 5, og[5])
    c.px(10, 7, rd[4])
    c.hline(5, 10, 8, ku[2])

    # Twin External Shock Paddles (패들) docked on left (x=2..3) & right (x=12..13)
    c.hline(2, 3, 4, og[5])
    c.hline(2, 3, 5, rd[4])
    c.hline(2, 3, 6, st[6])
    c.px(2, 7, st[4]); c.px(2, 8, ku[2]); c.px(3, 9, ku[1])

    c.hline(12, 13, 4, og[5])
    c.hline(12, 13, 5, rd[3])
    c.hline(12, 13, 6, st[5])
    c.px(13, 7, st[3]); c.px(13, 8, ku[1]); c.px(12, 9, ku[1])

    # --- Deep 4px 3/4 Stainless/White Raised-Rim Cart Top Tray (x=2..13, y=10..13) ---
    c.span(2, 10, 13, 12, cw[5])
    c.hline(3, 12, 10, cw[3])
    c.hline(2, 13, 12, wh[6])
    c.hline(2, 13, 13, rd[4])

    # Left ergonomic tubular push-handle (x=0..1, y=12..16)
    c.px(1, 12, st[5])
    c.vline(0, 13, 15, st[6])
    c.px(1, 16, st[3])

    # Right clip-on yellow/orange sharps container (x=14, y=15..19)
    c.px(14, 15, rd[4])
    c.vline(14, 16, 19, og[5])
    c.px(14, 20, og[2])

    # --- Scarlet Red Multi-Drawer Cabinet Body (x=2..13, y=14..26) ---
    c.vline(2, 13, 26, ku[2])
    c.vline(13, 13, 26, ku[0])

    # Drawer 1 (y=14..16)
    c.span(3, 14, 12, 15, rd[4])
    c.hline(5, 10, 15, st[5])
    c.px(4, 14, bl[4])
    c.hline(3, 12, 16, mp[1])

    # Drawer 2 (y=17..19)
    c.span(3, 17, 12, 18, rd[3])
    c.px(3, 17, rd[4])
    c.hline(5, 10, 18, st[5])
    c.px(4, 17, og[5])
    c.hline(3, 12, 19, mp[1])

    # Drawer 3 (y=20..22)
    c.span(3, 20, 12, 21, rd[3])
    c.px(3, 20, rd[4])
    c.hline(5, 10, 21, st[5])
    c.px(4, 20, gr[4])
    c.hline(3, 12, 22, mp[1])

    # Deep Drawer 4 (y=23..26) with crisp white emergency cross emblem
    c.span(3, 23, 12, 26, rd[2])
    c.vline(3, 23, 26, rd[4])
    c.hline(4, 7, 24, st[4])
    c.px(10, 23, wh[6])
    c.hline(9, 11, 24, wh[6])
    c.px(10, 25, wh[6])

    # --- Wrap-Around Rubber Bumper Base & Swivel Casters (y=27..30) ---
    c.hline(1, 14, 27, ku[3])
    c.hline(1, 14, 28, ku[1])
    c.span(2, 29, 4, 30, ku[2]);   c.px(2, 29, rd[4]); c.px(3, 29, st[5])
    c.span(11, 29, 13, 30, ku[1]); c.px(13, 29, rd[3]); c.px(12, 29, st[4])

    return c


# ---------------------------------------------------------------------------
# 8. mc-in-r10b-hosp-iv-pump (16x32) - 수액 펌프 걸대
#    식염수 팩을 건 걸대에 초록 표시 수액 펌프, 다섯 바퀴 받침
# ---------------------------------------------------------------------------
def build_hosp_iv_pump() -> Canvas:
    c = Canvas(16, 32)
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    gr = P["green"]
    tl = P["teal"]
    og = P["orange"]
    ku = P["kuro"]
    ik = P["ink"]

    # --- Top Rams-Horn Twin Chrome Hooks (y=1..3) ---
    c.hline(4, 6, 1, st[6])
    c.px(3, 2, st[5]); c.px(4, 2, wh[6])
    c.hline(9, 11, 1, st[5])
    c.px(12, 2, st[4])

    # Central Chrome Telescoping Pole (x=7..8, y=1..25)
    c.vline(7, 1, 25, st[6])
    c.vline(8, 1, 25, st[3])
    c.px(7, 2, wh[6])
    c.px(7, 9, wh[6])
    c.px(7, 20, bl[5]); c.px(8, 20, bl[3])

    # --- Hanging Saline Bag on Left Hook (식염수 팩, x=2..6, y=3..11) ---
    c.px(4, 3, gl[5])
    c.span(2, 4, 6, 10, gl[4])
    c.vline(2, 4, 9, gl[6])
    c.vline(6, 5, 10, gl[2])
    c.hline(3, 5, 4, wh[6])
    c.span(3, 6, 5, 8, wh[6])
    c.hline(3, 5, 6, bl[4])
    c.px(4, 8, st[4])
    c.px(4, 11, gl[5])
    c.px(4, 12, wh[6])

    # Secondary small medication bottle on right hook (x=10..12, y=3..7)
    c.px(11, 3, gl[5])
    c.span(10, 4, 12, 7, gl[3])
    c.px(10, 5, gl[6])
    c.hline(10, 12, 6, wh[5])
    c.px(11, 8, tl[4])

    # --- Pole-Clamped Infusion Pump with Glowing Green Display (초록 표시 수액 펌프, x=5..12, y=12..18) ---
    c.hline(6, 11, 12, cw[3])
    c.hline(5, 12, 13, wh[6])
    c.span(5, 14, 12, 18, cw[4])
    c.vline(5, 13, 18, wh[5])
    c.vline(12, 13, 18, cw[1])
    c.span(6, 14, 10, 16, ik[0])
    c.hline(7, 9, 15, gr[5])
    c.px(6, 15, gr[4])
    c.px(10, 14, gr[5])
    c.px(6, 17, bl[4])
    c.px(8, 17, og[5])
    c.px(10, 17, st[4])
    c.hline(5, 12, 18, cw[2])

    # Flexible IV tubing routing into & looping out of pump
    c.px(5, 12, gl[5])
    c.line(11, 9, 9, 11, gl[4])
    c.px(6, 19, gl[5])
    c.px(5, 20, gl[5])
    c.px(4, 21, gl[4])
    c.px(4, 22, gl[5])
    c.px(5, 23, gl[3])

    # --- 5-Wheel Spider Base in 3/4 Perspective (다섯 바퀴 받침, y=24..31) ---
    # Central spider hub (x=6..9, y=24..25)
    c.hline(6, 9, 24, st[5])
    c.hline(6, 9, 25, ku[3])

    # 5 clearly separated radial legs & 5 countable caster wheels:
    # 1) Back-left caster (x=3..4, y=26..27)
    c.px(5, 25, st[3]); c.px(4, 25, st[4])
    c.px(3, 26, st[4]); c.px(3, 27, ku[1]); c.px(4, 27, ku[0])

    # 2) Back-right caster (x=11..12, y=26..27)
    c.px(10, 25, st[3]); c.px(11, 25, st[3])
    c.px(12, 26, st[3]); c.px(12, 27, ku[1]); c.px(11, 27, ku[0])

    # 3) Front-left caster (x=1..2, y=28..30)
    c.line(6, 26, 2, 28, st[5])
    c.px(1, 28, st[6])
    c.span(1, 29, 2, 30, ku[2])
    c.px(2, 30, ku[0])

    # 4) Front-right caster (x=13..14, y=28..30)
    c.line(9, 26, 13, 28, st[4])
    c.px(14, 28, st[5])
    c.span(13, 29, 14, 30, ku[2])
    c.px(13, 30, ku[0])

    # 5) Front-center caster (x=7..8, y=29..31)
    c.vline(7, 26, 28, st[6])
    c.vline(8, 26, 28, st[3])
    c.px(7, 29, wh[6]); c.px(8, 29, st[4])
    c.span(7, 30, 8, 31, ku[2])
    c.px(6, 31, ku[0]); c.px(9, 31, ku[0])

    return c


# ---------------------------------------------------------------------------
# 9. mc-in-r10b-hosp-ticket-dispenser (16x32) - 번호표 발급기
#    빨간 머리 LED 번호와 표 나오는 홈, 흰 받침
# ---------------------------------------------------------------------------
def build_hosp_ticket_dispenser() -> Canvas:
    c = Canvas(16, 32)
    rd = P["red"]
    mp = P["maple"]
    pk = P["pink"]
    og = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["teal"]
    ku = P["kuro"]
    ik = P["ink"]

    # Grounded contact shadow
    c.hline(3, 14, 30, ku[0])
    c.hline(4, 13, 31, ku[0])

    # --- Sculpted Crimson-Red Head Unit (빨간 머리, x=3..12, y=2..11) ---
    # 4px deep 3/4 rounded crimson top plane (y=2..5)
    c.hline(4, 11, 2, mp[2])
    c.span(3, 3, 12, 5, rd[4])
    c.hline(4, 11, 3, rd[5])
    c.hline(4, 10, 5, pk[4])
    c.vline(3, 3, 11, rd[3])
    c.vline(12, 3, 11, mp[1])

    # Red head front face & Recessed LED Queue Number Display (LED 번호, x=4..11, y=6..10)
    c.span(3, 6, 12, 11, rd[3])
    c.vline(12, 6, 11, mp[1])
    c.span(4, 6, 11, 10, ik[0])
    # Cleanly separated glowing 7-segment queue number "18" (x=5 strip + x=8..10 digit)
    c.vline(5, 7, 9, og[5])        # digit '1'
    c.span(8, 7, 10, 9, og[5])     # digit '8' outer
    c.px(9, 8, rd[4])              # middle bar of '8'
    c.px(8, 7, wh[6])              # hot LED glint

    # --- Protruding 3/4 User Console Deck & Ticket Dispense Slot (표 나오는 홈, x=2..13, y=11..13) ---
    c.hline(2, 13, 11, wh[6])
    c.hline(2, 13, 12, cw[5])
    c.hline(2, 13, 13, cw[3])
    c.px(2, 12, cw[2]); c.px(13, 12, cw[1])
    # Glowing teal "발급" push-button on left (x=4..5, y=12)
    c.hline(4, 5, 12, tl[5])
    c.hline(4, 5, 13, tl[3])
    # Dark horizontal ticket exit slot (x=7..11, y=13)
    c.hline(7, 11, 13, ku[0])

    # --- Sculpted White Pedestal Stand (흰 받침, x=3..12, y=14..27) ---
    c.span(3, 14, 12, 27, cw[4])
    c.hline(3, 12, 14, cw[2])
    c.vline(3, 14, 27, cw[1])
    c.vline(4, 15, 27, wh[6])
    c.vline(5, 15, 27, wh[5])
    c.vline(10, 15, 27, cw[3])
    c.vline(11, 15, 27, cw[2])
    c.vline(12, 14, 27, cw[0])

    # Emerging Crisp White Paper Queue Ticket poking out of slot! (x=8..10, y=14..16)
    c.vline(7, 14, 16, cw[2])      # crisp shadow contrast around white paper tongue
    c.span(8, 14, 10, 16, wh[6])
    c.px(9, 15, rd[4])             # printed red queue number stamp on ticket!
    c.vline(11, 14, 16, cw[1])
    c.hline(8, 10, 17, cw[1])      # cast shadow below paper ticket

    # Hospital teal cross badge & paper-roll access door seam
    c.px(7, 19, tl[4])
    c.hline(6, 8, 20, tl[4])
    c.px(7, 21, tl[3])
    c.hline(5, 10, 23, cw[2])
    c.vline(5, 23, 26, cw[3])
    c.vline(10, 23, 26, cw[2])
    c.px(9, 25, st[3])

    # --- Flared Weighted Stainless/White Base Plinth (x=2..13, y=28..29) ---
    c.hline(2, 13, 28, wh[6])
    c.hline(2, 13, 29, st[3])
    c.px(2, 29, st[4]); c.px(13, 29, ku[1])

    return c


# ---------------------------------------------------------------------------
# 10. mc-in-r10b-hosp-surgical-lamp (32x32) - 천장 수술 무영등(2칸)
#     천장 마운트에서 두 갈래로 뻗은 둥근 무영등 - 수술대 위에 그려지고 아래로 지나간다
# ---------------------------------------------------------------------------
def build_hosp_surgical_lamp() -> Canvas:
    c = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]

    # --- 3/4 Elliptical Ceiling Canopy Mount & Central Spindle (x=11..20, y=1..9) ---
    c.hline(13, 18, 1, st[2])
    c.hline(11, 20, 2, wh[6])
    c.hline(11, 20, 3, cw[4])
    c.hline(12, 19, 4, st[3])
    c.px(12, 2, st[3]); c.px(19, 2, st[2])

    c.vline(14, 5, 8, st[5])
    c.vline(15, 5, 8, wh[6])
    c.vline(16, 5, 8, st[3])
    c.vline(17, 5, 8, st[1])
    c.span(13, 7, 18, 9, ku[2])
    c.hline(14, 17, 7, st[4])

    def draw_surgical_dome(cx: float, cy: float, rx: float, ry: float, hx: int, hy0: int, hy1: int) -> None:
        x_min, x_max = int(cx - rx - 1), int(cx + rx + 1)
        y_min, y_max = int(cy - ry - 1), int(cy + ry + 1)
        top_split = int(cy - ry * 0.22)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 >= 0.74:
                        # Clean surgical teal/steel perimeter bumper bezel
                        c.px(x, y, tl[3] if y <= top_split + 1 else st[2])
                    elif y <= top_split:
                        # Smooth 3/4 convex white/silver dome cap
                        c.px(x, y, wh[6] if x <= cx else cw[4])
                    else:
                        # Luminous shadowless LED optical diffuser face
                        c.px(x, y, gl[5] if (x + y) % 2 == 0 else gl[6])

        # Dome crown highlight & gimbal mount cap
        c.hline(int(cx - 2), int(cx + 2), int(cy - ry + 1), wh[6])
        c.px(hx, int(cy - ry), ku[2])
        # Bright white surgical LED reflector pods arranged in a clean ring
        ix, iy = int(round(cx)), int(round(cy + 1))
        for px_off, py_off in [(-3, -1), (0, -1), (3, -1), (-3, 1), (3, 1), (0, 2)]:
            c.px(ix + px_off, iy + py_off, wh[6])
        # Central sterile autoclavable positioning handle jutting down
        c.span(hx, hy0, hx + 1, hy0 + 1, st[4])
        c.vline(hx, hy0 + 2, hy1, tl[5])
        c.vline(hx + 1, hy0 + 2, hy1, tl[2])
        c.px(hx, hy1, gr[4])

    # --- Branch 1 (Left): Articulated Arm -> Primary Circular Lamp Dome ---
    c.line(13, 7, 6, 9, wh[6])
    c.line(13, 8, 6, 10, cw[4])
    c.line(13, 9, 7, 11, st[2])
    c.span(5, 9, 6, 11, ku[2])
    c.px(5, 9, st[5])
    c.vline(6, 11, 13, st[5])
    c.hline(6, 9, 12, st[4])
    draw_surgical_dome(8.5, 18.0, 6.4, 5.0, 8, 20, 25)

    # --- Branch 2 (Right): Articulated Arm -> Secondary Circular Lamp Dome ---
    c.line(18, 7, 26, 10, wh[6])
    c.line(18, 8, 26, 11, cw[3])
    c.line(18, 9, 25, 12, st[2])
    c.span(26, 10, 27, 12, ku[2])
    c.px(26, 10, st[5])
    c.vline(26, 13, 15, st[3])
    c.hline(23, 26, 14, st[4])
    draw_surgical_dome(23.0, 20.0, 6.0, 4.8, 23, 22, 27)

    return c


BUILDERS = [
    ("mc-in-r10-mart-veg-pyramid", 48, 32, build_mart_veg_pyramid),
    ("mc-in-r10-train-cab-desk", 48, 32, build_train_cab_desk),
    ("mc-in-r10-train-cab-windshield", 48, 32, build_train_cab_windshield),
    ("mc-in-r10-train-seat7-blue-n", 64, 32, build_train_seat7_blue_n),
    ("mc-in-r10-train-seat7-green-n", 64, 32, build_train_seat7_green_n),
    ("mc-in-r10b-hosp-anesthesia", 16, 32, build_hosp_anesthesia),
    ("mc-in-r10b-hosp-crash-cart", 16, 32, build_hosp_crash_cart),
    ("mc-in-r10b-hosp-iv-pump", 16, 32, build_hosp_iv_pump),
    ("mc-in-r10b-hosp-ticket-dispenser", 16, 32, build_hosp_ticket_dispenser),
    ("mc-in-r10b-hosp-surgical-lamp", 32, 32, build_hosp_surgical_lamp),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, w, h, fn in BUILDERS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (w, h), f"Size mismatch for {item_id}: {(canvas.w, canvas.h)} != {(w, h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({w}x{h})")


if __name__ == "__main__":
    main()
