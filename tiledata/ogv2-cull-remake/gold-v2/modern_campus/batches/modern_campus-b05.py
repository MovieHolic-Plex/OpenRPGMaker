#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for micro-batch modern_campus-b05 (10 items).

Every sprite is individually hand-crafted with bespoke 3/4 top-down orthographic geometry,
distinct non-boxy silhouettes, upper-left directional lighting, rich school/campus material detail,
and strict hunter-gate.json palette & binary alpha compliance (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_campus-b05_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Direct RGBA pixel canvas (binary alpha only, zero generic box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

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
# 1. mc-in-sc-bookshelf (32x32) — 도서실 키 큰 나무 벽 서가 2칸 (4단 책등)
# ---------------------------------------------------------------------------
def draw_bookshelf() -> Canvas:
    c = Canvas(32, 32)
    ch = P["cha"]
    dw = P["darkwood"]
    sh = P["kuro"][0]

    # Ground contact shadow & notched kickbase silhouette
    c.hline(1, 31, 31, sh)

    # Crown cornice overhang (x=0..31 at y=2..6) for library silhouette & horizontal tiling
    c.hline(1, 30, 1, ch[1])
    c.span(0, 2, 31, 5, ch[5])
    c.hline(1, 30, 2, ch[6])
    # Subtle wood grain & center joinery seam on 5px 3/4 top plane
    for gx, gy in [(4, 3), (5, 3), (12, 4), (13, 4), (20, 3), (21, 3), (26, 4), (27, 4)]:
        c.px(gx, gy, ch[4])
    c.vline(15, 2, 5, ch[3])
    c.vline(16, 2, 5, ch[6])
    # Small horizontal reference volume & brass bookend resting on top-left of crown
    c.span(5, 0, 10, 2, P["navy"][2])
    c.hline(5, 10, 1, P["navy"][4])
    c.hline(6, 9, 0, P["navy"][1])
    c.hline(6, 10, 2, P["white"][5])
    c.px(11, 1, P["orange"][4])
    c.px(11, 2, P["orange"][3])

    # Crown front bullnose edge & eave shadow
    c.hline(0, 31, 6, ch[7])
    c.px(0, 6, ch[3])
    c.px(31, 6, ch[2])
    c.hline(0, 31, 7, ch[2])
    c.px(0, 7, ch[0])
    c.px(31, 7, ch[0])

    # Main vertical cabinet carcass (x=1..30, y=8..29) — 1px inset under overhanging crown
    c.span(1, 8, 30, 28, dw[0])
    # Outer pilasters & center stile (x=1..2, x=15..16, x=29..30)
    c.vline(1, 8, 30, ch[1])
    c.vline(2, 8, 29, ch[4])
    c.vline(15, 8, 29, ch[3])
    c.vline(16, 8, 29, ch[5])
    c.vline(29, 8, 29, ch[3])
    c.vline(30, 8, 30, ch[1])

    # 4 shelf planks (y=12, 17, 22, and plinth 28)
    for sy in (12, 17, 22):
        c.hline(2, 29, sy, ch[5])
        c.px(15, sy, ch[4])
        c.px(16, sy, ch[6])

    # Clean, crisp book spine painter (leaves 1px dark shelf recess at top, clean solid spines,
    # minimal selective accent bands so spines read clearly without confetti speckle)
    def paint_books(x_start: int, y_bot: int, specs: list[tuple[int, int, list, bool]]) -> None:
        x = x_start
        for w_bk, h_bk, ramp, has_band in specs:
            y_top = y_bot - h_bk + 1
            for dx in range(w_bk):
                tone = ramp[4] if dx == 0 else ramp[3]
                c.vline(x + dx, y_top, y_bot, tone)
            # Subtle top edge highlight on first column only
            c.px(x, y_top, ramp[5] if len(ramp) > 5 else ramp[-1])
            if has_band and h_bk >= 4:
                bcol = P["orange"][5] if ramp in (P["navy"], P["red"]) else P["cream"][5]
                c.hline(x, x + w_bk - 1, y_top + 1, bcol)
            x += w_bk

    # Tier 1 (bay y=8..11; keep y=8 dark recess on most books, max h=3..4)
    paint_books(3, 11, [
        (2, 3, P["red"], False),
        (2, 4, P["navy"], True),
        (2, 3, P["cream"], False),
        (2, 3, P["green"], False),
        (2, 4, P["blue"], False),
        (2, 3, P["cha"], False),
    ])
    paint_books(17, 11, [
        (2, 3, P["teal"], False),
        (3, 4, P["maple"], True),
        (2, 3, P["cream"], False),
        (2, 3, P["navy"], False),
        (3, 4, P["cha"], False),
    ])

    # Tier 2 (bay y=13..16) — leaning book on left, horizontal mini-stack on right
    paint_books(3, 16, [
        (2, 3, P["blue"], False),
        (3, 4, P["navy"], True),
        (2, 3, P["orange"], False),
        (2, 4, P["red"], False),
    ])
    c.line(12, 14, 13, 16, P["green"][4])
    c.line(13, 14, 14, 16, P["green"][3])

    paint_books(17, 16, [
        (2, 4, P["midori"], True),
        (2, 3, P["white"], False),
        (3, 4, P["brick"], False),
    ])
    # Neat horizontal stacked books at x=24..28
    c.hline(24, 28, 16, P["navy"][3])
    c.hline(24, 28, 15, P["cream"][5])

    # Tier 3 (bay y=18..21)
    paint_books(3, 21, [
        (3, 4, P["cha"], True),
        (2, 3, P["teal"], False),
        (2, 4, P["red"], False),
        (2, 3, P["cream"], False),
        (3, 4, P["navy"], True),
    ])
    paint_books(17, 21, [
        (2, 4, P["red"], True),
        (2, 4, P["red"], True),
        (2, 3, P["blue"], False),
        (2, 3, P["white"], False),
        (2, 4, P["green"], False),
        (2, 3, P["orange"], False),
    ])

    # Tier 4 (bay y=23..27 — tall encyclopedias & bound sets, h=4..5)
    paint_books(3, 27, [
        (3, 4, P["navy"], True),
        (3, 4, P["navy"], True),
        (2, 4, P["maple"], False),
        (2, 5, P["midori"], True),
        (2, 4, P["cha"], False),
    ])
    paint_books(17, 27, [
        (2, 4, P["brick"], True),
        (2, 4, P["blue"], False),
        (3, 5, P["teal"], True),
        (3, 4, P["red"], True),
        (2, 4, P["orange"], False),
    ])

    # Bottom plinth & carved bracket feet (non-boxy bottom contour)
    c.hline(1, 30, 28, ch[5])
    c.hline(1, 30, 29, ch[3])
    c.px(1, 28, ch[1])
    c.px(30, 28, ch[1])
    c.hline(5, 13, 30, sh)
    c.hline(18, 26, 30, sh)
    for fx0, fx1 in [(1, 4), (14, 17), (27, 30)]:
        c.hline(fx0, fx1, 30, ch[2])
        c.px(fx0, 30, ch[1])
        c.px(fx1, 30, ch[1])
    c.px(31, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-in-sc-instrument-shelf (32x32) — 음악실 악기 선반 (작은북·탬버린·실로폰·악기 상자)
# ---------------------------------------------------------------------------
def draw_instrument_shelf() -> Canvas:
    c = Canvas(32, 32)
    ch = P["cha"]
    dw = P["darkwood"]
    st = P["steel"]
    sh = P["kuro"][0]

    # Contact shadow under open feet
    c.hline(3, 29, 31, sh)
    c.hline(2, 30, 30, sh)

    # 5px 3/4 wooden top shelf (y=3..7)
    c.hline(3, 28, 2, ch[1])
    c.span(2, 3, 29, 6, ch[5])
    c.hline(3, 28, 3, ch[6])
    c.px(2, 3, ch[2])
    c.px(29, 3, ch[2])
    c.hline(19, 25, 5, ch[4])
    # Pyramid wooden metronome sitting on top-left to break top silhouette!
    c.vline(7, 0, 4, ch[1])
    c.vline(8, 0, 4, ch[5])
    c.vline(9, 1, 4, ch[2])
    c.px(8, 2, P["orange"][5])  # brass pendulum weight
    c.px(6, 4, ch[2])
    c.px(10, 4, ch[1])

    # Top shelf front lip (y=7) & under-eave shadow (y=8)
    c.hline(2, 29, 7, ch[7])
    c.px(2, 7, ch[2])
    c.px(29, 7, ch[1])
    c.hline(2, 29, 8, ch[2])

    # Open-backed warm dark interior (y=9..27) + side posts + center divider (x=17)
    c.span(3, 9, 28, 27, dw[1])
    c.hline(4, 27, 9, dw[0])
    c.vline(2, 4, 30, ch[1])
    c.vline(3, 8, 29, ch[4])
    c.vline(17, 9, 27, ch[3])
    c.vline(28, 8, 29, ch[3])
    c.vline(29, 4, 30, ch[1])

    # Middle shelf plank (y=18..19)
    c.hline(3, 28, 18, ch[6])
    c.hline(3, 28, 19, ch[3])
    c.hline(4, 16, 20, dw[0])
    c.hline(18, 27, 20, dw[0])

    # --- UPPER LEFT BAY (x=4..16, y=9..17): Snare Drum (작은북: 흰 가죽·빨간 몸통) ---
    c.hline(7, 13, 10, st[5])
    c.hline(6, 14, 11, P["white"][6])
    c.px(5, 11, st[4])
    c.px(15, 11, st[3])
    c.hline(6, 14, 12, P["white"][5])
    c.hline(7, 13, 13, st[6])
    c.px(5, 12, st[4])
    c.px(15, 12, st[2])
    # Crossed drumsticks resting on white drumhead
    c.px(8, 10, ch[6])
    c.px(9, 11, ch[7])
    c.px(11, 11, ch[6])
    c.px(12, 10, ch[7])
    # Red drum body + chrome vertical tension lugs
    for dy in range(14, 17):
        c.px(5, dy, P["red"][1])
        c.px(6, dy, P["red"][3])
        c.hline(7, 11, dy, P["red"][4] if dy == 14 else P["red"][3])
        c.hline(12, 14, dy, P["red"][2])
        c.px(15, dy, P["red"][0])
    for lx in (7, 10, 13):
        c.vline(lx, 14, 16, st[6] if lx < 13 else st[4])
    c.hline(6, 14, 17, st[4])
    c.px(7, 17, st[6])

    # --- UPPER RIGHT BAY (x=18..27, y=10..17): Tambourine (탬버린) ---
    # Round tilted tambourine with cream head, warm wood rim & bright brass jingles
    c.hline(21, 24, 10, ch[5])
    c.hline(20, 25, 11, P["cream"][6])
    c.hline(19, 26, 12, P["cream"][6])
    c.hline(19, 26, 13, P["cream"][5])
    c.hline(19, 26, 14, P["cream"][4])
    c.hline(20, 25, 15, ch[5])
    c.hline(21, 24, 16, ch[3])
    # Curved wood rim sides & bottom grip hole
    for rx, ry in [(19, 11), (19, 15), (26, 11), (26, 15), (18, 13), (27, 13)]:
        c.px(rx, ry, ch[4])
    c.px(22, 16, dw[0])  # thumb grip notch
    # Glinting brass jingle pairs around hoop
    for jx, jy in [(20, 10), (25, 10), (18, 12), (27, 12), (19, 16), (26, 16)]:
        c.px(jx, jy, P["orange"][5])

    # --- LOWER LEFT BAY (x=4..16, y=21..27): Xylophone (실로폰: 3/4 사다리꼴 색 건반) ---
    # Angled 3/4 trapezoidal resonator frame + colorful horizontal/stepped tone bars + mallets
    # Wooden end cheeks & front resonator rail (y=26..27)
    c.vline(4, 22, 27, ch[4])
    c.vline(16, 23, 26, ch[3])
    c.hline(4, 16, 26, ch[3])
    c.hline(4, 12, 27, ch[2])
    # 6 distinct chromatic bars seen in 3/4 top perspective (taller on left, shorter on right, 1px gap!)
    xylo_keys = [
        (5, 22, 25, P["red"][4], P["red"][2]),
        (7, 22, 25, P["orange"][4], P["orange"][2]),
        (9, 22, 25, P["orange"][5], P["orange"][3]),
        (11, 23, 25, P["green"][4], P["green"][2]),
        (13, 23, 25, P["blue"][5], P["blue"][3]),
        (15, 23, 25, P["pink"][4], P["pink"][2]),
    ]
    for kx, ky0, ky1, ktop, kfront in xylo_keys:
        c.vline(kx, ky0, ky1 - 1, ktop)
        c.px(kx, ky1, kfront)  # 1px front bar thickness
        # Dark gap column between xylophone bars so it never blurs into books
        if kx + 1 < 16:
            c.vline(kx + 1, ky0, ky1, dw[0])
            c.px(kx + 1, ky0 + 1, ch[4])  # underlying wooden rail peeking between bars!
    # Crossed mallets with bright round ball heads resting in front/top
    c.hline(6, 10, 21, ch[6])
    c.px(11, 21, P["orange"][5])
    c.hline(9, 13, 27, ch[6])
    c.px(14, 27, P["orange"][5])

    # --- LOWER RIGHT BAY (x=18..27, y=21..27): Hard Instrument Case (악기 상자) ---
    c.span(19, 21, 26, 23, P["navy"][3])
    c.hline(19, 26, 21, P["navy"][4])
    c.hline(19, 26, 24, P["navy"][2])
    c.span(19, 25, 26, 27, P["navy"][1])
    c.vline(18, 22, 27, P["navy"][0])
    c.vline(27, 22, 27, P["navy"][0])
    c.px(20, 24, st[6])
    c.px(25, 24, st[6])
    c.hline(22, 23, 24, ch[5])
    c.hline(22, 23, 25, P["kuro"][0])

    # Bottom shelf rail (y=28) & open wooden legs (y=29..30)
    c.hline(2, 29, 28, ch[5])
    c.hline(3, 28, 29, ch[2])
    c.hline(5, 15, 29, sh)
    c.hline(19, 26, 29, sh)
    c.hline(5, 15, 30, CLEAR)
    c.hline(19, 26, 30, CLEAR)
    for fx0, fx1 in [(2, 4), (16, 18), (27, 29)]:
        c.span(fx0, 29, fx1, 30, ch[3])
        c.vline(fx0, 29, 30, ch[1])
        c.hline(fx0, fx1, 31, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-in-sc-notice-board (32x32) — 교실 코르크 게시판 2칸 (색종이·빨간 압정)
# ---------------------------------------------------------------------------
def draw_notice_board() -> Canvas:
    c = Canvas(32, 32)
    ch = P["cha"]
    ea = P["earth"]
    st = P["steel"]
    sh = P["kuro"][0]

    # Wall mounting brackets breaking upper silhouette (x=6..7, x=24..25 at y=0..1)
    for bx in (6, 24):
        c.span(bx, 0, bx + 1, 1, st[4])
        c.px(bx, 0, st[6])
        c.px(bx + 1, 1, st[1])

    # Clear 3/4 wooden upper frame ledge (2px top surface y=2..3 + bright front lip y=4 + inner shadow y=5..6)
    c.hline(2, 29, 2, ch[1])
    c.hline(1, 30, 3, ch[5])
    c.hline(2, 29, 3, ch[6])
    c.hline(1, 30, 4, ch[7])
    c.px(1, 4, ch[3])
    c.px(30, 4, ch[2])
    c.hline(1, 30, 5, ch[3])

    # Side wooden frame stiles (x=1..2, x=29..30, y=3..25)
    c.vline(1, 3, 25, ch[1])
    c.vline(2, 5, 25, ch[4])
    c.vline(29, 5, 25, ch[3])
    c.vline(30, 3, 26, ch[1])

    # Textured warm cork surface (x=3..28, y=6..25)
    for y in range(6, 26):
        for x in range(3, 29):
            v = ((x * 7 + y * 13) ^ (x * 3)) % 7
            col = ea[2] if v in (0, 1) else (ch[4] if v in (2, 3, 4) else ea[3])
            c.px(x, y, col)
    c.hline(3, 28, 6, ch[2])
    c.vline(3, 6, 25, ch[2])

    def pin_sheet(x0: int, y0: int, x1: int, y1: int, paper, shade, rule, pin_x: int) -> None:
        c.hline(x0 + 1, x1 + 1, y1 + 1, ch[1])
        c.vline(x1 + 1, y0 + 1, y1 + 1, ch[1])
        c.span(x0, y0, x1, y1, paper)
        c.hline(x0, x1, y1, shade)
        for ry in range(y0 + 2, y1, 2):
            end_x = x1 - 1 if (ry - y0) % 4 != 0 else max(x0 + 1, x1 - 2)
            if x0 + 1 <= end_x:
                c.hline(x0 + 1, end_x, ry, rule)
        c.px(pin_x, y0, P["red"][4])
        c.px(pin_x, y0 + 1, P["red"][2])

    # Varied colored notices with red pushpins & grey lines only (zero text)
    pin_sheet(4, 8, 11, 17, P["white"][6], P["white"][4], P["concrete"][3], 7)
    c.px(11, 17, P["white"][3])
    pin_sheet(13, 7, 19, 13, P["orange"][5], P["cha"][6], P["concrete"][2], 16)
    pin_sheet(21, 8, 27, 18, P["glass"][6], P["blue"][5], P["tile"][3], 24)
    pin_sheet(12, 15, 19, 23, P["pink"][5], P["pink"][4], P["concrete"][2], 15)
    pin_sheet(5, 19, 9, 23, P["cream"][6], P["cream"][4], P["concrete"][3], 7)
    pin_sheet(22, 20, 26, 23, P["cha"][7], P["orange"][4], P["concrete"][2], 24)

    # Protruding 3/4 wooden bottom accessory ledge (2px top surface y=25..26 + front apron y=27..28)
    c.hline(0, 31, 25, ch[5])
    c.hline(0, 31, 26, ch[7])
    c.px(0, 25, ch[2])
    c.px(31, 25, ch[2])
    c.px(0, 26, ch[3])
    c.px(31, 26, ch[2])
    # Tiny pin box & spare pushpins resting on bottom tray
    c.span(20, 24, 22, 25, P["blue"][4])
    c.px(21, 24, P["white"][6])
    c.px(9, 25, P["red"][4])
    c.px(11, 25, P["green"][4])

    c.hline(0, 31, 27, ch[4])
    c.hline(1, 30, 28, ch[1])
    c.hline(2, 30, 29, sh)
    c.hline(3, 29, 30, P["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 4. mc-in-sc-shoe-locker (32x32) — 학교 신발장(下駄箱) 5열×4단 + 흰 실내화
# ---------------------------------------------------------------------------
def draw_shoe_locker() -> Canvas:
    c = Canvas(32, 32)
    st = P["steel"]
    ib = P["ibushi"]
    wh = P["white"]
    sh = P["kuro"][0]

    c.hline(1, 31, 31, sh)

    # Class A 1.5m freestanding steel shoe locker: clear 6px 3/4 top plane (y=2..7)
    c.hline(1, 30, 1, st[1])
    c.span(0, 2, 30, 7, ib[5])
    c.hline(1, 29, 2, ib[6])
    c.vline(0, 2, 29, st[1])
    c.vline(30, 2, 30, st[1])
    # Stamped recessed steel stiffening panels on 3/4 top surface
    for px0, px1 in [(3, 13), (17, 27)]:
        c.hline(px0, px1, 4, st[3])
        c.hline(px0, px1, 5, ib[4])
        c.hline(px0, px1, 6, ib[6])
    # Forgotten blue uwabaki shoe-bag lying casually on top-right corner
    c.span(21, 1, 26, 4, P["blue"][3])
    c.hline(22, 25, 1, P["blue"][4])
    c.hline(22, 26, 4, P["blue"][1])
    c.px(20, 2, wh[5])

    # Front top edge (y=8) & eave shadow (y=9)
    c.hline(0, 30, 8, ib[7])
    c.px(0, 8, st[2])
    c.px(30, 8, st[2])
    c.hline(1, 29, 9, st[1])

    # 5 columns x 4 tiers grid across x=0..30, y=10..29
    col_starts = [1, 7, 13, 19, 25]
    tier_tops = [10, 15, 20, 25]

    c.span(1, 10, 29, 28, st[0])
    for dx in (6, 12, 18, 24):
        c.vline(dx, 9, 29, ib[5])
    for sy in (14, 19, 24, 29):
        c.hline(1, 29, sy, ib[6] if sy < 29 else ib[5])
        for dx in (6, 12, 18, 24):
            c.px(dx, sy, ib[4])
            if sy < 29:
                c.px(dx, sy + 1, st[3])  # subtle under-lip divider shadow for 3D pocket depth

    toe_colors = [P["red"][3], P["blue"][4], P["green"][3], P["navy"][3]]
    empty_slots = {(0, 3), (2, 1)}
    loafer_slots = {(3, 4)}

    for r_idx, ty in enumerate(tier_tops):
        toe_c = toe_colors[r_idx]
        for c_idx, cx in enumerate(col_starts):
            c.hline(cx, cx + 4, ty, st[0])
            c.hline(cx, cx + 4, ty + 1, st[1])
            c.hline(cx, cx + 4, ty + 2, st[2])
            c.hline(cx, cx + 4, ty + 3, st[3])
            if (r_idx, c_idx) in empty_slots:
                continue
            if (r_idx, c_idx) in loafer_slots:
                for sx in (cx, cx + 3):
                    c.px(sx, ty + 2, P["cha"][3])
                    c.px(sx + 1, ty + 2, P["cha"][4])
                    c.px(sx, ty + 3, P["cha"][5])
                    c.px(sx + 1, ty + 3, P["cha"][4])
                continue
            for sx in (cx, cx + 3):
                c.px(sx, ty + 2, wh[4])
                c.px(sx + 1, ty + 2, wh[5])
                c.px(sx, ty + 3, wh[6])
                c.px(sx + 1, ty + 3, toe_c)

    c.hline(4, 11, 30, sh)
    c.hline(19, 26, 30, sh)
    for fx0, fx1 in [(0, 3), (12, 18), (27, 30)]:
        c.hline(fx0, fx1, 30, st[3])
        c.px(fx0, 30, st[1])
        c.px(fx1, 30, st[1])
    c.vline(31, 29, 31, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-in-sc-whiteboard (32x32) — 교무실 일정 화이트보드 (달력 격자·자석·마커 받침)
# ---------------------------------------------------------------------------
def draw_whiteboard() -> Canvas:
    c = Canvas(32, 32)
    st = P["steel"]
    ib = P["ibushi"]
    wh = P["white"]
    ku = P["kuro"]
    sh = ku[0]

    # Metal hanging rings at top (x=7, x=24, y=0..1) breaking top edge
    for hx in (7, 24):
        c.px(hx, 0, ib[6])
        c.px(hx, 1, st[3])

    # Brushed aluminum 3/4 top frame (2px top surface y=2..3 + bright front bevel y=4)
    c.hline(3, 28, 2, st[2])
    c.hline(3, 28, 3, ib[5])
    c.hline(3, 28, 4, ib[7])
    c.hline(3, 28, 5, ib[4])
    # Molded dark ABS corner protectors (2x2 at all 4 corners)
    for cx, cy in [(1, 2), (29, 2), (1, 23), (29, 23)]:
        c.span(cx, cy, cx + 1, cy + 1, ku[2])
        c.px(cx, cy, ku[3])

    # Left & right aluminum frame rails (x=1..2, x=29..30, y=4..23)
    c.vline(1, 4, 23, st[2])
    c.vline(2, 4, 23, ib[6])
    c.vline(29, 4, 23, ib[5])
    c.vline(30, 4, 23, st[2])

    # Glossy enamel white board surface (x=3..28, y=6..24)
    c.span(3, 6, 28, 24, wh[6])
    c.hline(3, 28, 6, wh[3])
    c.vline(3, 6, 24, wh[4])

    # Clean monthly calendar schedule grid (검정·빨강 마커 격자 칸, 글자·숫자 없이 선과 점뿐!)
    # Crisp fine marker grid so calendar cells read bright, clean, and unmistakable
    for gy in (8, 12, 16, 20, 23):
        c.hline(5, 26, gy, wh[2] if gy > 8 else ku[3])
    # Red marker header divider line below day-of-week header row (y=10) + red Sunday left column!
    c.hline(5, 26, 10, P["red"][3])
    for gx in (5, 9, 13, 17, 21, 26):
        c.vline(gx, 8, 23, P["red"][3] if gx in (5, 9) else wh[2])
    # Top outer border crispness
    c.hline(5, 26, 8, ku[3])
    c.vline(26, 8, 23, ku[3])

    # Non-text marker schedule bars (black & red lines) inside calendar cells
    c.hline(10, 12, 14, ku[2])
    c.hline(14, 16, 14, P["red"][3])
    c.hline(22, 25, 14, ku[2])
    c.hline(6, 8, 18, P["red"][3])
    c.hline(18, 20, 18, ku[2])
    c.hline(10, 12, 22, ku[2])
    c.hline(22, 24, 22, ku[2])

    # Colorful round button magnets (색 자석) with crisp contrast
    magnets = [
        (7, 9, P["red"][4]),
        (11, 9, P["blue"][4]),
        (15, 13, P["orange"][4]),
        (19, 17, P["green"][4]),
        (23, 17, P["red"][4]),
        (15, 21, P["blue"][4]),
    ]
    for mx, my, mcol in magnets:
        c.px(mx, my, mcol)

    # Protruding 3/4 aluminum marker tray across bottom (x=0..31, y=25..27)
    c.hline(0, 31, 25, ib[6])
    c.hline(0, 31, 26, ib[7])
    c.hline(1, 30, 27, st[3])
    c.px(0, 25, st[3])
    c.px(31, 25, st[3])
    c.px(0, 26, st[2])
    c.px(31, 26, st[2])

    # Blue magnetic eraser + black & red dry-erase markers sitting in tray
    c.span(6, 23, 9, 24, P["blue"][4])
    c.hline(6, 9, 23, P["blue"][5])
    c.hline(6, 9, 25, ku[1])
    c.hline(13, 16, 25, wh[6])
    c.px(17, 25, ku[1])
    c.hline(20, 23, 25, wh[6])
    c.px(24, 25, P["red"][3])

    # Crisp wall cast shadow underneath protruding marker tray
    c.hline(2, 30, 28, sh)
    c.hline(3, 29, 29, P["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 6. mc-in-sc-piano (32x48) — 그랜드 피아노 (날개 뚜껑·흰/검은 건반·다리 셋·페달)
# ---------------------------------------------------------------------------
def draw_piano() -> Canvas:
    c = Canvas(32, 48)
    ku = P["kuro"]
    wh = P["white"]
    br = P["orange"]  # warm brass for pedals, casters, hinges
    sh = P["asphalt"][0]

    # Floor contact shadows:
    # 1) Under the rear-right third leg supporting the upper-right rounded wing (y=24..25)
    c.hline(25, 29, 24, sh)
    c.hline(26, 30, 25, sh)
    # 2) Connecting front legs & central pedal lyre at bottom (y=44..46)
    c.hline(11, 18, 44, sh)
    c.hline(4, 26, 45, sh)
    c.hline(3, 27, 46, sh)

    # Wing-shaped grand piano body scanlines (y=3..26)
    # Straight bass spine on left (x=3); rounded wing curve on top-right ("오른쪽 위가 둥글다", xr=29)
    # sweeping inward to x=19..21 at S-curve waist (y=13..24) so the rear third leg at x=26..28
    # stands 100% unobstructed below the upper-right tail!
    wing_right: dict[int, tuple[int, int]] = {
        3: (11, 23),
        4: (7, 26),
        5: (5, 28),
        6: (4, 29),
        7: (3, 29),
        8: (3, 29),
        9: (3, 29),
        10: (3, 28),
        11: (3, 27),
        12: (3, 25),
        13: (3, 23),
        14: (3, 21),
        15: (3, 20),
        16: (3, 19),
        17: (3, 19),
        18: (3, 19),
        19: (3, 20),
        20: (3, 21),
        21: (3, 22),
        22: (3, 23),
        23: (3, 24),
        24: (3, 25),
        25: (3, 25),
        26: (3, 25),
    }

    # Rear-right third leg ("다리 셋") dropping from upper-right wing rim (y=14..23 + brass caster y=24)
    c.vline(26, 14, 23, ku[0])
    c.vline(27, 14, 23, ku[2])
    c.vline(28, 14, 23, ku[0])
    c.hline(26, 28, 16, ku[3])  # turned leg collar
    c.px(27, 24, br[5])         # gleaming rear brass caster

    # 4px deep vertical curved piano case rim below the lid (rich 3/4 body thickness!)
    for y_lid, (xl, xr) in wing_right.items():
        for dy in range(1, 5):
            yy = y_lid + dy
            c.hline(xl, xr, yy, ku[1])
            c.px(xl, yy, ku[0])
            c.px(xr, yy, ku[0])
            if xl + 1 <= xr - 1:
                c.px(xl + 1, yy, ku[2])

    # Glossy ebony wing-shaped top lid (y=3..26)
    for y, (xl, xr) in wing_right.items():
        c.hline(xl, xr, y, ku[2])
        c.px(xl, y, ku[0])
        c.px(xr, y, ku[0])
        if y in (3, 4):
            c.hline(xl + 1, xr - 1, y, ku[4])
        else:
            c.px(xl + 1, y, ku[4])
            if xr - 1 > xl + 1:
                c.px(xr - 1, y, ku[3] if y < 12 else ku[1])

    # Smooth broad glossy lacquer reflection sweep across lid ("덮개 위 하이라이트")
    for sy in range(5, 18):
        cx = 22 - (sy - 5)
        for dx in (-2, -1, 0, 1, 2):
            px_x = cx + dx
            if c.get(px_x, sy) == ku[2]:
                c.px(px_x, sy, ku[4] if dx in (-1, 0) else ku[3])
        if c.get(cx, sy) in (ku[3], ku[4]):
            c.px(cx, sy, ku[5])
    for sx, sy in [(8, 5), (7, 6), (6, 7), (6, 8)]:
        c.px(sx, sy, ku[5])

    # Brass lid hinges along left spine & lid front bevel seam (y=25..26)
    c.px(4, 9, br[4])
    c.px(4, 18, br[4])
    c.hline(4, 24, 25, ku[4])
    c.hline(3, 25, 26, ku[0])

    # Upright music desk (보면대) & open 2-page white sheet-music score (y=21..25)
    c.span(8, 22, 21, 25, ku[1])
    c.hline(8, 21, 22, ku[3])
    c.span(10, 21, 14, 25, wh[6])
    c.span(15, 21, 19, 25, wh[5])
    c.vline(14, 21, 25, wh[3])
    for mx in (11, 12, 16, 17):
        c.px(mx, 22, wh[2])
        c.px(mx, 24, wh[2])

    # Protruding keyboard cheek blocks & keybed (x=2..26, y=27..34)
    c.span(2, 27, 26, 34, ku[1])
    c.vline(2, 27, 34, ku[0])
    c.vline(26, 27, 34, ku[0])
    c.span(3, 27, 4, 31, ku[3])
    c.span(24, 27, 25, 31, ku[2])
    c.hline(5, 23, 27, ku[3])

    # Piano keyboard (남쪽에 흰·검은 건반: x=5..23, y=28..31)
    for kx in range(5, 24):
        col = wh[6] if kx % 2 == 1 else wh[5]
        c.vline(kx, 28, 30, col)
        c.px(kx, 31, wh[3])
    for bx in (6, 8, 11, 13, 15, 18, 20, 22):
        c.vline(bx, 28, 29, ku[0])

    # Keybed front apron (y=32..34) with brass lock keyhole
    c.hline(3, 25, 32, ku[3])
    c.hline(3, 25, 33, ku[1])
    c.hline(3, 25, 34, ku[0])
    c.px(14, 33, br[4])

    # --- FRONT TWO LEGS & SYMMETRIC CENTER PEDAL LYRE (y=35..45) ---
    # Front-left turned leg (x=3..5)
    c.vline(3, 35, 44, ku[0])
    c.vline(4, 35, 44, ku[3])
    c.vline(5, 35, 44, ku[1])
    c.hline(3, 5, 36, ku[4])
    c.px(4, 45, br[5])

    # Front-right turned leg (x=23..25)
    c.vline(23, 35, 44, ku[0])
    c.vline(24, 35, 44, ku[2])
    c.vline(25, 35, 44, ku[0])
    c.hline(23, 25, 36, ku[3])
    c.px(24, 45, br[4])

    # Clean symmetrical center pedal lyre & 3 bright brass pedals (x=12..17, y=35..44)
    c.vline(13, 35, 42, ku[2])
    c.vline(16, 35, 42, ku[2])
    c.vline(14, 35, 42, ku[0])
    c.vline(15, 35, 42, ku[0])
    c.hline(12, 17, 36, ku[3])
    c.hline(12, 17, 43, ku[2])
    c.hline(12, 17, 44, ku[0])
    c.px(12, 44, br[5])
    c.px(14, 44, br[5])
    c.px(17, 44, br[5])
    return c


# ---------------------------------------------------------------------------
# 7. mc-in-sc-stairwell-down (32x48) — 학교 내려가는 계단통(북·동·서 쇠 난간, 남쪽 입구)
# ---------------------------------------------------------------------------
def draw_stairwell_down() -> Canvas:
    c = Canvas(32, 48)
    co = P["concrete"]
    ap = P["asphalt"]
    st = P["steel"]
    ib = P["ibushi"]
    ink = P["ink"]

    # Floor curb footprint: x=1..30, y=14..46 (2x2 concrete stairwell curb + north railing y=2..14)
    c.hline(1, 30, 46, ap[1])
    c.vline(30, 15, 46, ap[1])

    # Concrete floor curb framing North (y=14..16), West (x=1..4), East (x=27..30)
    c.span(1, 14, 29, 16, co[5])
    c.hline(1, 29, 14, co[6])
    c.span(1, 14, 4, 45, co[5])
    c.vline(1, 14, 45, co[2])
    c.span(27, 14, 29, 45, co[4])
    c.vline(29, 14, 45, co[1])

    # Inner stairwell shaft (x=5..26, y=17..45)
    c.span(5, 17, 6, 42, co[1])   # shadowed west inner concrete stringer wall
    c.span(25, 17, 26, 42, co[3]) # lit east inner concrete stringer wall
    c.vline(25, 17, 42, co[2])

    # North end deep dark void & vertical headwall ("북쪽 끝은 검은 구멍 벽")
    c.span(5, 17, 26, 20, co[1])
    c.hline(5, 26, 17, ap[1])
    c.span(7, 20, 24, 24, ink[0])
    c.hline(7, 24, 20, ap[0])

    # 7 descending concrete steps from SOUTH (y=45, bright) to NORTH (y=25, dark)
    steps = [
        (43, 45, 5, 26, co[5], co[6], P["orange"][4]),
        (40, 42, 6, 25, co[4], co[5], P["orange"][3]),
        (37, 39, 6, 25, co[3], co[4], None),
        (34, 36, 7, 24, co[2], co[3], None),
        (31, 33, 7, 24, co[1], co[2], None),
        (28, 30, 7, 24, ap[2], co[1], None),
        (25, 27, 7, 24, ap[1], ap[2], None),
    ]
    for yt, yb, sx0, sx1, tcol, ncol, slip in steps:
        c.span(sx0, yt, sx1, yb, tcol)
        c.hline(sx0, sx1, yt, ncol)
        if slip is not None:
            for tx in range(sx0 + 1, sx1, 2):
                c.px(tx, yt, slip)
        if yb < 45:
            c.hline(sx0, sx1, yb, ap[0] if yt < 32 else ap[1])
        c.px(sx0, yt + 1, ap[1] if yt >= 34 else ink[0])

    c.hline(5, 26, 46, co[3])

    # --- THREE-SIDED TUBULAR IRON RAILING (북·동·서 쇠 난간, 남쪽만 열린 입구) ---
    # 1) North horizontal railing standing 12px tall above north curb (x=2..29, y=2..14)
    c.hline(2, 29, 2, ib[7])
    c.hline(2, 29, 3, st[4])
    c.hline(3, 28, 8, st[4])
    c.hline(3, 28, 12, st[3])
    for bx in (6, 10, 14, 17, 21, 25):
        c.vline(bx, 4, 14, st[3] if bx % 2 == 0 else st[4])
        c.px(bx, 14, st[1])

    # 2) West & East 3D side railings:
    # Top steel handrail runs vertically in orthographic 3/4 along x=2 (west) & x=28 (east) from y=2..33,
    # while concrete curb at x=4 / x=27 shows horizontal baluster anchors & cast post shadows!
    # West side railing (handrail x=2..3, y=2..33; south newel post drops y=33..45!)
    c.vline(2, 2, 33, ib[7])
    c.vline(3, 3, 33, st[4])
    for py in (19, 24, 29):
        c.px(4, py, st[1])      # baluster anchor socket on west concrete curb
        c.px(4, py + 1, co[3])  # tiny cast shadow on curb
    # West south-end vertical newel post + short safety return stub (x=2..5, y=33..45)
    c.hline(2, 5, 33, ib[7])
    c.hline(2, 5, 38, st[4])
    c.vline(2, 34, 44, st[2])
    c.vline(3, 34, 44, ib[5])
    c.vline(5, 34, 44, st[3])
    c.hline(2, 5, 45, st[1])

    # East side railing (handrail x=28..29, y=2..33; south newel post drops y=33..45!)
    c.vline(28, 3, 33, ib[6])
    c.vline(29, 2, 33, st[3])
    for py in (19, 24, 29):
        c.px(27, py, st[1])
    c.hline(26, 29, 33, ib[7])
    c.hline(26, 29, 38, st[4])
    c.vline(26, 34, 44, st[3])
    c.vline(28, 34, 44, ib[5])
    c.vline(29, 34, 44, st[1])
    c.hline(26, 29, 45, st[1])
    return c


# ---------------------------------------------------------------------------
# 8. mc-in-sc-back-locker (48x32) — 교실 뒤 낮은 학급 사물함 3칸(6열×2단 + 가방 둘)
# ---------------------------------------------------------------------------
def draw_back_locker() -> Canvas:
    c = Canvas(48, 32)
    ch = P["cha"]
    dw = P["darkwood"]
    sh = P["kuro"][0]

    c.hline(1, 47, 31, sh)

    # Low 0.9m wooden cubby cabinet (y=8..30, x=0..46)
    c.hline(1, 45, 7, ch[1])
    c.span(0, 8, 46, 13, ch[5])
    c.hline(1, 45, 8, ch[6])
    c.vline(0, 8, 29, ch[1])
    c.vline(46, 8, 30, ch[1])
    c.vline(15, 8, 13, ch[4])
    c.vline(31, 8, 13, ch[4])
    for gx, gy in [(3, 10), (4, 10), (20, 11), (21, 11), (22, 11), (40, 10), (41, 10)]:
        c.px(gx, gy, ch[4])

    # Two student bags resting on top plane ("윗면에 가방 둘") breaking top silhouette!
    # Bag 1 (left, x=6..14, y=3..11): Navy school shoulder bag with silver zipper & strap
    c.hline(7, 15, 12, ch[3])
    c.span(6, 5, 14, 11, P["navy"][2])
    c.span(7, 4, 13, 6, P["navy"][4])
    c.hline(8, 12, 3, P["navy"][1])
    c.vline(6, 5, 11, P["navy"][0])
    c.vline(14, 5, 11, P["navy"][0])
    c.hline(7, 13, 7, P["steel"][6])
    c.hline(8, 12, 9, P["white"][5])
    c.px(10, 9, P["orange"][5])  # brass buckle

    # Bag 2 (right-center, x=28..37, y=2..11): Crimson sporty backpack/duffel
    c.hline(29, 38, 12, ch[3])
    c.span(28, 4, 37, 11, P["red"][2])
    c.span(29, 3, 36, 6, P["red"][4])
    c.hline(31, 34, 2, P["red"][1])
    c.vline(28, 5, 11, P["red"][0])
    c.vline(37, 5, 11, P["red"][0])
    c.vline(31, 4, 11, P["cream"][5])
    c.vline(35, 4, 11, P["cream"][5])
    c.hline(32, 34, 8, P["kuro"][1])
    c.px(33, 5, P["steel"][6])  # top zipper pull

    # Top counter front bullnose edge (y=14) & under-lip shadow (y=15)
    c.hline(0, 46, 14, ch[7])
    c.px(0, 14, ch[2])
    c.px(46, 14, ch[2])
    c.hline(1, 45, 15, ch[2])

    # 6 columns x 2 tiers open cubbies across x=1..45, y=16..28
    c.span(1, 16, 45, 28, dw[0])
    for sx in (1, 8, 15, 16, 23, 30, 31, 38, 45):
        c.vline(sx, 15, 28, ch[4] if sx not in (15, 30) else ch[3])
    c.hline(1, 45, 22, ch[5])
    c.hline(1, 45, 28, ch[5])
    c.hline(1, 45, 29, ch[3])

    col_spans = [(2, 7), (9, 14), (17, 22), (24, 29), (32, 37), (39, 44)]
    for cx0, cx1 in col_spans:
        c.hline(cx0, cx1, 20, dw[2])
        c.hline(cx0, cx1, 21, ch[2])
        c.hline(cx0, cx1, 26, dw[2])
        c.hline(cx0, cx1, 27, ch[2])

    # Tier 0 student items (PE uniforms, stacked books, lunch pouch, recorder, sweater)
    c.span(3, 19, 6, 21, P["blue"][4])
    c.hline(3, 6, 18, P["white"][6])
    c.hline(9, 13, 21, P["navy"][3])
    c.hline(9, 13, 20, P["white"][5])
    c.hline(10, 13, 19, P["red"][3])
    c.span(18, 18, 21, 21, P["orange"][4])
    c.hline(18, 21, 18, P["orange"][5])
    c.px(19, 17, P["white"][5])
    c.hline(25, 28, 21, P["teal"][4])
    c.span(33, 19, 36, 21, P["pink"][4])
    c.hline(33, 36, 19, P["pink"][5])
    c.hline(39, 43, 21, P["green"][3])
    c.span(40, 19, 42, 20, P["blue"][5])

    # Tier 1 student items
    c.span(3, 24, 6, 27, P["red"][3])
    c.hline(3, 6, 24, P["red"][4])
    c.span(17, 25, 21, 27, P["navy"][3])
    c.hline(18, 21, 24, P["white"][6])
    c.span(25, 24, 28, 27, P["blue"][3])
    c.px(26, 25, P["orange"][5])
    c.hline(32, 36, 27, P["cha"][5])
    c.hline(33, 36, 26, P["white"][6])
    c.span(40, 24, 43, 27, P["teal"][3])
    c.hline(40, 43, 24, P["teal"][4])

    c.hline(1, 45, 30, sh)
    for fx0, fx1 in [(0, 3), (14, 17), (29, 32), (43, 46)]:
        c.hline(fx0, fx1, 30, ch[2])
        c.px(fx0, 30, ch[1])
        c.px(fx1, 30, ch[1])
    c.vline(47, 29, 31, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-in-sc-washstand (48x32) — 복도 스테인리스 수세대 3칸(수도관·꼭지 넷·개수통·다리)
# ---------------------------------------------------------------------------
def draw_washstand() -> Canvas:
    c = Canvas(48, 32)
    st = P["steel"]
    ib = P["ibushi"]
    wh = P["white"]
    gl = P["glass"]
    sh = P["kuro"][0]

    # Ground contact shadow pads under legs & drainpipe (open floor air between legs!)
    c.hline(3, 45, 30, sh)
    c.hline(2, 7, 31, sh)
    c.hline(21, 27, 31, sh)
    c.hline(41, 46, 31, sh)

    # Stainless backsplash mounting strip & horizontal galvanized water supply pipe (y=4..9)
    c.span(3, 6, 44, 9, ib[4])
    c.hline(3, 44, 6, ib[5])
    c.vline(2, 6, 9, st[2])
    c.vline(45, 6, 9, st[2])
    # Exposed horizontal iron water pipe ("벽을 따라 가는 쇠 수도관", y=4..5) + mounting clamps
    c.hline(4, 43, 4, ib[7])
    c.hline(4, 43, 5, st[3])
    for clamp_x in (5, 23, 42):
        c.vline(clamp_x, 3, 6, st[4])
        c.px(clamp_x, 3, ib[6])

    # Long stainless-steel trough basin (길쭉한 은색 개수통, x=2..45, y=10..21)
    # Crisp high-contrast bright rolled outer rim vs deep dark recessed inner trough!
    c.hline(2, 45, 10, ib[7])
    c.hline(3, 44, 11, ib[5])
    c.span(2, 10, 3, 17, ib[7])
    c.span(44, 10, 45, 17, ib[6])
    c.vline(1, 11, 21, st[1])
    c.vline(46, 11, 21, st[1])

    # Deep recessed dark trough interior ("안쪽 어둡고 테두리 밝다", x=4..43, y=12..15)
    c.hline(4, 43, 12, st[0])  # sharp inner overhang shadow under rear rim
    c.hline(4, 43, 13, st[1])
    c.hline(4, 43, 14, st[2])
    c.hline(4, 43, 15, st[1])
    c.vline(4, 12, 15, st[0])
    c.vline(5, 12, 15, st[1])
    c.vline(43, 12, 15, st[3])
    for wx in (9, 10, 18, 19, 29, 30, 38):
        c.px(wx, 14, gl[4])
    c.hline(14, 15, 14, st[0])
    c.hline(33, 34, 14, st[0])

    # --- FOUR CHROME FAUCETS ("수도꼭지 넷") arching forward in 3D at x=9, 18, 29, 38 ---
    for idx, fx in enumerate((9, 18, 29, 38)):
        c.px(fx, 2, wh[6])            # cross-handle top glint
        c.px(fx - 1, 3, ib[6])
        c.px(fx + 1, 3, ib[5])
        c.px(fx, 3, P["blue"][4])     # cold-water blue cap
        c.px(fx, 4, ib[7])            # T-collar on pipe
        c.vline(fx + 1, 5, 8, st[2])  # cast shadow of spout on backsplash!
        c.vline(fx, 5, 7, ib[6])      # vertical neck
        c.px(fx - 1, 7, wh[6])        # curved gooseneck arch forward!
        c.px(fx - 1, 8, ib[7])
        c.px(fx - 1, 9, wh[6])        # nozzle tip overhanging trough
        c.px(fx - 1, 10, st[4])
        if idx == 1:
            c.px(fx - 1, 12, gl[6])   # falling water drop glint

    # Blue soap bar in orange mesh net hanging at x=23..24, y=7..9
    c.px(23, 7, P["orange"][4])
    c.px(23, 8, P["orange"][5])
    c.px(23, 9, gl[5])
    c.px(24, 9, P["blue"][4])

    # Bright gleaming front rolled rim of trough (y=16..17)
    c.hline(2, 45, 16, wh[6])
    c.hline(2, 45, 17, ib[6])
    c.px(2, 16, ib[7])
    c.px(45, 16, ib[5])

    # Brushed stainless front apron skirt (앞판, y=18..21)
    c.hline(2, 45, 18, ib[4])
    c.hline(2, 45, 19, ib[5])
    c.hline(2, 45, 20, st[3])
    c.hline(2, 45, 21, st[1])
    for sx in (11, 12, 26, 27, 37):
        c.px(sx, 18, ib[6])
        c.px(sx - 1, 19, ib[6])

    # Open tubular steel legs & S-trap drain plumbing (y=22..30)
    for rlx in (6, 41):
        c.vline(rlx, 22, 27, st[1])
        c.px(rlx, 28, sh)
    c.hline(4, 43, 26, st[2])
    for flx in (3, 23, 43):
        c.vline(flx, 22, 29, ib[6])
        c.vline(flx + 1, 22, 29, st[2])
        c.hline(flx, flx + 1, 30, st[0])
    c.hline(14, 34, 23, st[3])
    c.vline(14, 22, 23, st[2])
    c.vline(33, 22, 23, st[2])
    c.vline(20, 23, 27, st[4])
    c.px(21, 27, st[2])
    c.vline(22, 25, 29, st[3])
    return c


# ---------------------------------------------------------------------------
# 10. mc-in-sc-blackboard (64x32) — 교실 앞 칠판 4칸(짙은 녹색 판·나무 틀·분필 받침)
# ---------------------------------------------------------------------------
def draw_blackboard() -> Canvas:
    c = Canvas(64, 32)
    ch = P["cha"]
    md = P["midori"]
    gr = P["green"]
    st = P["steel"]
    wh = P["white"]
    sh = P["kuro"][0]

    # Top center mounting speaker/clip bracket & hanging tabs breaking top silhouette (y=0..1)
    c.span(30, 0, 33, 1, st[4])
    c.hline(30, 33, 0, P["ibushi"][6])
    for mx in (10, 53):
        c.px(mx, 1, st[4])

    # Clear 3/4 wooden top frame rail (2px top surface y=2..3 + bright front lip y=4 + bevel y=5)
    c.hline(1, 62, 2, ch[1])
    c.hline(1, 62, 3, ch[5])
    c.hline(2, 61, 3, ch[6])
    c.hline(1, 62, 4, ch[7])
    c.px(1, 4, ch[3])
    c.px(62, 4, ch[2])
    c.hline(1, 62, 5, ch[4])

    # Left & right wooden side frames (x=1..2, x=61..62, y=3..24)
    c.vline(1, 3, 24, ch[1])
    c.vline(2, 5, 24, ch[5])
    c.vline(61, 5, 24, ch[4])
    c.vline(62, 3, 24, ch[1])

    # Deep dark slate-green chalkboard surface (x=3..60, y=6..24)
    for y in range(6, 25):
        for x in range(3, 61):
            dist = abs(x - 28) + abs(y - 14) * 2
            if 12 < x < 50 and 9 < y < 21 and ((x * 5 + y * 3) % 5 in (0, 1)) and dist < 28:
                col = md[2]
            elif (x + y * 2) % 11 == 0:
                col = gr[1]
            else:
                col = md[1]
            c.px(x, y, col)

    c.hline(3, 60, 6, md[0])
    c.vline(3, 6, 24, md[0])
    c.vline(16, 7, 24, md[0])
    c.vline(47, 7, 24, md[0])

    # Chalk lines & geometric circles only ("판 위엔 분필 선과 동그라미 몇 개뿐, 글자 없음")
    c.hline(6, 13, 10, wh[5])
    c.hline(6, 12, 13, wh[3])
    c.hline(6, 14, 16, P["orange"][5])
    c.hline(6, 11, 19, wh[3])

    c.vline(20, 9, 21, wh[3])
    c.hline(19, 31, 20, wh[3])
    c.line(20, 20, 28, 11, wh[5])
    c.vline(28, 11, 20, wh[4])
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        ox = int(round(36 + 4.0 * math.cos(rad)))
        oy = int(round(14 + 3.5 * math.sin(rad)))
        c.px(ox, oy, P["orange"][5])
    for deg in range(0, 360, 20):
        rad = math.radians(deg)
        ox = int(round(41 + 3.0 * math.cos(rad)))
        oy = int(round(15 + 3.0 * math.sin(rad)))
        c.px(ox, oy, wh[5])
    c.hline(32, 36, 14, P["red"][4])

    c.hline(50, 58, 10, wh[4])
    for ry, dcol in [(13, P["red"][4]), (16, wh[5]), (19, P["orange"][5]), (22, wh[4])]:
        c.px(50, ry, dcol)
        c.hline(52, 57, ry, wh[3])

    # Protruding 3/4 chalk tray & dust trough ("아래 분필 받침", x=0..63, y=25..28)
    c.hline(0, 63, 25, ch[6])
    c.hline(1, 62, 26, st[4])
    c.hline(0, 63, 27, ch[5])
    c.hline(1, 62, 28, ch[2])
    c.vline(0, 25, 27, ch[2])
    c.vline(63, 25, 27, ch[1])

    # Board erasers (지우개) & white/red/yellow chalk sticks (흰·빨강·노랑 분필)
    for ex in (18, 43):
        c.hline(ex, ex + 4, 23, P["orange"][4])
        c.hline(ex, ex + 4, 24, P["orange"][3])
        c.hline(ex, ex + 4, 25, wh[4])
    c.hline(25, 27, 25, wh[6])
    c.hline(30, 31, 25, P["red"][4])
    c.hline(34, 36, 25, P["orange"][5])
    c.hline(39, 40, 25, wh[6])
    c.span(53, 24, 56, 25, P["blue"][3])
    c.hline(53, 56, 23, wh[6])
    c.px(55, 23, P["orange"][5])

    c.hline(2, 62, 29, sh)
    c.hline(3, 61, 30, P["ink"][1])
    return c


GENERATORS = {
    "mc-in-sc-bookshelf": (32, 32, draw_bookshelf),
    "mc-in-sc-instrument-shelf": (32, 32, draw_instrument_shelf),
    "mc-in-sc-notice-board": (32, 32, draw_notice_board),
    "mc-in-sc-shoe-locker": (32, 32, draw_shoe_locker),
    "mc-in-sc-whiteboard": (32, 32, draw_whiteboard),
    "mc-in-sc-piano": (32, 48, draw_piano),
    "mc-in-sc-stairwell-down": (32, 48, draw_stairwell_down),
    "mc-in-sc-back-locker": (48, 32, draw_back_locker),
    "mc-in-sc-washstand": (48, 32, draw_washstand),
    "mc-in-sc-blackboard": (64, 32, draw_blackboard),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, (ew, eh, fn) in GENERATORS.items():
        canvas = fn()
        assert (canvas.w, canvas.h) == (ew, eh), f"Size mismatch for {item_id}"
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
