#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b01 (10 items).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every item is individually crafted with bespoke 3/4 top-down orthographic geometry.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b01_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. pi-anchor (32x16) — Large forged iron ship anchor with tilted oak stock & rope
# ---------------------------------------------------------------------------
def draw_pi_anchor() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    iron0, iron1, iron2, iron3, iron4, iron5, iron6 = P["steel"]
    rust1, rust2, rust3 = P["brick"][2], P["brick"][3], P["brick"][4]
    wd0, wd1, wd2, wd3, wd4, wd5, wd6, _ = P["cha"]
    rp1, rp2, rp3, rp4, rp5 = (
        P["yellow"][1],
        P["yellow"][2],
        P["yellow"][3],
        P["yellow"][4],
        P["yellow"][5],
    )

    # Grounded contact shadow following the anchor arms, stock & rope
    for x, y in [
        (2, 14), (3, 14), (4, 14), (5, 13), (6, 12), (7, 12),
        (8, 14), (9, 14), (10, 14), (11, 13),
        (12, 10), (13, 10), (14, 10), (15, 10), (16, 10), (17, 10), (18, 10), (19, 10),
        (19, 14), (20, 15), (21, 15), (22, 15), (23, 15), (24, 14), (25, 14),
        (26, 13), (27, 12), (28, 11), (29, 10), (30, 9),
        (20, 4), (21, 4), (22, 5), (23, 5), (24, 6), (25, 7),
    ]:
        c.set(x, y, sh)

    # Braided hemp hawser rope curving neatly from left shackle ring onto ground (x=1..6, y=9..13)
    for x, y, col in [
        (1, 11, rp3), (1, 12, rp4), (1, 13, rp2),
        (2, 10, rp4), (2, 11, rp2), (2, 12, rp5), (2, 13, rp3),
        (3, 12, rp4), (3, 13, rp2),
        (4, 11, rp5), (4, 12, rp3),
    ]:
        c.set(x, y, col)

    # Forged iron shackle ring on left (x=3..7, y=6..11)
    for x, y, col in [
        (4, 6, iron4), (5, 6, iron6), (6, 6, iron4),
        (3, 7, iron5), (7, 7, iron3),
        (3, 8, iron5), (7, 8, iron2),
        (3, 9, iron4), (7, 9, iron2),
        (3, 10, iron2), (7, 10, iron1),
        (4, 11, iron2), (5, 11, iron1), (6, 11, iron0),
    ]:
        c.set(x, y, col)

    # Upper crescent arm & sharp arrowhead fluke (x=18..28, y=1..7)
    for x, y, col in [
        (19, 1, iron5), (20, 1, iron6), (21, 1, iron4),
        (18, 2, iron6), (19, 2, iron5), (20, 2, iron4), (21, 2, iron4), (22, 2, iron3),
        (19, 3, iron3), (20, 3, iron3), (21, 3, rust2), (22, 3, iron4), (23, 3, iron4), (24, 3, iron3),
        (21, 4, iron2), (22, 4, iron2), (23, 4, iron3), (24, 4, iron5), (25, 4, iron4),
        (24, 5, iron2), (25, 5, iron4), (26, 5, iron5), (27, 5, iron3),
        (25, 6, iron2), (26, 6, iron4), (27, 6, iron5), (28, 6, iron3),
    ]:
        c.set(x, y, col)

    # Heavy central forged iron shank (x=8..28, y=7..9) + pointed crown bill at x=29..30
    for x in range(8, 29):
        c.set(x, 7, iron5 if x % 4 != 2 else iron6)
        c.set(x, 8, iron3 if x % 5 != 1 else rust2)
        c.set(x, 9, iron1 if x % 6 != 3 else rust1)
    # Pointed anchor crown (x=27..30, y=7..10)
    c.set(28, 7, iron5)
    c.set(29, 7, iron4)
    c.set(28, 8, iron4)
    c.set(29, 8, iron5)
    c.set(30, 8, iron3)
    c.set(27, 8, rust3)
    c.set(28, 9, iron2)
    c.set(29, 9, iron1)

    # Continuous tilted oak anchor stock (crossbar angled smoothly from upper-right to lower-left)
    stock_rows = [
        (2, 11, 12, True),
        (3, 10, 13, False),
        (4, 10, 13, False),
        (5, 10, 12, "hoop"),
        (6, 9, 12, False),
        (9, 8, 11, False),
        (10, 8, 11, "hoop"),
        (11, 8, 11, False),
        (12, 8, 10, "end"),
        (13, 8, 10, "end_low"),
    ]
    for y, sx0, sx1, kind in stock_rows:
        if kind is True:
            c.hline(sx0, sx1, y, wd6)
        elif kind == "hoop":
            c.set(sx0, y, iron5)
            for sx in range(sx0 + 1, sx1):
                c.set(sx, y, iron4)
            c.set(sx1, y, iron1)
        elif kind == "end":
            c.hline(sx0, sx1, y, wd3)
            c.set(sx0, y, wd5)
        elif kind == "end_low":
            c.hline(sx0, sx1, y, wd1)
        else:
            c.set(sx0, y, wd6)
            for sx in range(sx0 + 1, sx1):
                c.set(sx, y, wd4 if sx == sx0 + 1 else wd3)
            c.set(sx1, y, wd1)

    # Forged iron collar clamping stock & shank intersection (x=9..12, y=7..9)
    c.hline(9, 11, 7, iron6)
    c.hline(9, 11, 8, iron4)
    c.set(12, 8, iron2)
    c.hline(9, 11, 9, iron2)

    # Lower foreground crescent arm & broad arrowhead fluke (x=18..28, y=10..14)
    for x, y, col in [
        (26, 10, iron4), (27, 10, iron4), (28, 10, iron2),
        (24, 11, iron5), (25, 11, iron4), (26, 11, rust3), (27, 11, iron2),
        (20, 11, iron5), (21, 11, iron6), (22, 11, iron4),
        (19, 12, iron6), (20, 12, iron5), (21, 12, iron4), (22, 12, iron5),
        (23, 12, iron4), (24, 12, iron4), (25, 12, iron3), (26, 12, iron1),
        (18, 13, iron5), (19, 13, iron4), (20, 13, iron3), (21, 13, rust2),
        (22, 13, iron3), (23, 13, iron2), (24, 13, iron2), (25, 13, iron1),
        (19, 14, iron2), (20, 14, iron2), (21, 14, iron1), (22, 14, iron1), (23, 14, iron0),
    ]:
        c.set(x, y, col)

    # Rope turn looped tightly through shackle ring (x=5..6, y=8..10)
    c.set(5, 9, rp5)
    c.set(5, 10, rp4)
    c.set(6, 8, rp4)
    c.set(6, 9, rp2)

    c.save("pi-anchor")


# ---------------------------------------------------------------------------
# 2. pi-bamboo-raft (32x16) — Lashed bamboo raft with supply crate & paddle
# ---------------------------------------------------------------------------
def draw_pi_bamboo_raft() -> None:
    c = Canvas(32, 16)
    water_sh = P["glass"][0]
    ink0 = P["ink"][0]
    bm_hi = P["yellow"][5]
    bm_top = P["yellow"][4]
    bm_mid = P["yellow"][3]
    bm_low = P["yellow"][2]
    bm_sh = P["yellow"][1]
    gr_mid = P["midori"][5]
    gr_low = P["midori"][3]
    rp_hi, rp_mid, rp_dark = P["straw"][4], P["cha"][5], P["cha"][2]
    wd = P["cha"]

    poles = [
        (3, 28, 2),
        (2, 30, 4),
        (3, 29, 6),
        (1, 30, 8),
        (2, 29, 10),
        (3, 28, 12),
    ]

    # Crisp waterline contact shadow beneath staggered pole tips and front pole
    for x0, x1, y0 in poles:
        c.set(x0, y0 + 2, water_sh)
        c.set(x1 + 1, y0 + 1, water_sh)
        c.set(x1, y0 + 2, water_sh)
    c.hline(3, 28, 14, ink0)
    c.hline(5, 27, 15, water_sh)

    # Individual cylindrical bamboo poles with growth nodes & hollow cut ends
    for idx, (x0, x1, y0) in enumerate(poles):
        top_c = bm_top if idx % 2 == 0 else gr_mid
        bot_c = bm_mid if idx % 2 == 0 else gr_low
        if idx == 0:
            top_c = bm_hi
        for x in range(x0 + 1, x1):
            c.set(x, y0, top_c)
            c.set(x, y0 + 1, bot_c if idx < 5 else bm_low)
        offset = (idx * 5 + 3) % 7
        for nx in range(x0 + 4 + offset, x1 - 2, 7):
            c.set(nx, y0, bm_mid)
            c.set(nx, y0 + 1, bm_sh)
            if nx + 1 < x1:
                c.set(nx + 1, y0, bm_hi)
        c.set(x0, y0, bm_mid)
        c.set(x0, y0 + 1, bm_sh)
        c.set(x1, y0, bm_low)
        c.set(x1, y0 + 1, ink0)

    # Front-most bamboo pole 3/4 front face at y=13..14
    c.hline(4, 27, 13, bm_low)
    for nx in range(9, 26, 7):
        c.set(nx, 13, bm_sh)
    c.hline(4, 27, 14, bm_sh)

    # Transverse bamboo cross-poles & crisscross hemp lashings (x=6..7 and x=24..25)
    for bx in (6, 24):
        c.vline(bx, 2, 13, bm_top)
        c.vline(bx + 1, 2, 13, bm_low)
        c.set(bx, 1, bm_hi)
        c.set(bx + 1, 1, bm_mid)
        c.set(bx, 14, bm_sh)
        c.set(bx + 1, 14, ink0)
        for py in (2, 4, 6, 8, 10, 12):
            c.set(bx, py, rp_hi)
            c.set(bx + 1, py + 1, rp_mid)
            c.set(bx, py + 1, rp_dark)

    # Small lashed wooden cargo crate on left-center (x=9..16, y=2..10)
    c.hline(10, 17, 10, bm_sh)
    c.vline(17, 4, 10, bm_sh)
    # 3/4 Top lid (y=2..5 -> 4px deep!)
    c.hline(9, 16, 2, wd[2])
    c.hline(10, 15, 3, wd[6])
    c.hline(10, 15, 4, wd[5])
    c.hline(9, 16, 5, wd[7])  # crisp bright front lid rim
    c.set(9, 3, wd[2])
    c.set(16, 3, wd[1])
    c.set(9, 4, wd[2])
    c.set(16, 4, wd[1])
    c.set(9, 5, wd[4])
    c.set(16, 5, wd[3])
    # Crate front face (y=6..9)
    c.hline(9, 16, 6, wd[1])
    for y in range(7, 9):
        c.set(9, y, wd[1])
        c.hline(10, 15, y, wd[4] if y == 7 else wd[3])
        c.set(16, y, wd[0])
    c.hline(9, 16, 9, wd[1])
    # Crisscross hemp rope tie + center knot on crate!
    c.vline(12, 2, 9, P["yellow"][4])
    c.vline(13, 2, 9, P["yellow"][3])
    c.hline(10, 15, 4, P["yellow"][4])
    c.set(12, 4, P["yellow"][5])  # bright rope knot
    c.set(12, 6, P["yellow"][2])
    c.set(13, 6, P["yellow"][1])

    # Carved wooden paddle lying diagonally across right side (x=18..29, y=3..14)
    # Dark separation shadow on raft beneath shaft & blade so paddle pops crisply!
    for sx, sy in [
        (19, 6), (20, 7), (21, 8), (22, 9), (23, 10),
        (24, 11), (25, 12), (26, 13), (27, 14), (28, 14), (29, 14),
        (26, 9), (27, 10), (28, 11), (29, 12), (30, 13),
    ]:
        c.set(sx, sy, wd[1])

    # T-grip handle at (18..19, 3..5)
    c.set(18, 4, wd[7])
    c.set(19, 3, wd[7])
    c.set(18, 5, wd[4])
    c.set(19, 4, wd[5])
    # Shaft from (19,4) to (24,9)
    for i in range(1, 6):
        c.set(19 + i, 4 + i, wd[6])
        c.set(19 + i, 5 + i, wd[3])
    # Broad bevelled oar blade (x=24..29, y=9..13) with crisp outline & bright center ridge
    for x, y, col in [
        (24, 9, wd[6]), (25, 9, wd[7]),
        (24, 10, wd[4]), (25, 10, wd[6]), (26, 10, wd[7]), (27, 10, wd[5]),
        (25, 11, wd[3]), (26, 11, wd[5]), (27, 11, wd[7]), (28, 11, wd[5]),
        (26, 12, wd[2]), (27, 12, wd[4]), (28, 12, wd[6]), (29, 12, wd[4]),
        (27, 13, wd[2]), (28, 13, wd[4]), (29, 13, wd[3]),
    ]:
        c.set(x, y, col)

    c.save("pi-bamboo-raft")


# ---------------------------------------------------------------------------
# 3. pi-banana (16x32) — Lush tropical banana plant with broad paddle fronds & bunch
# ---------------------------------------------------------------------------
def draw_pi_banana() -> None:
    c = Canvas(16, 32)
    sh = P["foliage"][0]
    f1, f2, f3, f4, f5, _ = P["foliage"][1:]
    g0, g1, g2, g3, g4, g5 = P["green"]
    st1, st2, st3, st4, st5 = (
        P["midori"][2],
        P["midori"][3],
        P["midori"][4],
        P["midori"][5],
        P["midori"][6],
    )
    wd1, wd2, wd3, wd4 = P["cha"][1], P["cha"][2], P["cha"][3], P["cha"][4]
    bn1, bn2, bn3, bn4 = P["orange"][2], P["orange"][3], P["orange"][4], P["orange"][5]
    yl4, yl5 = P["yellow"][4], P["yellow"][5]
    fl0, fl1, fl2, fl3 = P["red"][0], P["red"][2], P["red"][3], P["red"][4]

    # Grounded elliptical contact shadow & base sucker shoot (y=28..30)
    c.hline(4, 12, 29, sh)
    c.hline(5, 12, 30, sh)
    c.hline(5, 11, 28, sh)

    # Organic tapered pseudostem wrapped in overlapping olive & brown leaf sheaths (y=15..29)
    for y in range(15, 29):
        if y < 21:
            # Narrower upper neck (x=7..9)
            c.set(7, y, st4 if y % 3 != 0 else wd4)
            c.set(8, y, st2 if y % 2 == 0 else wd3)
            c.set(9, y, st1 if y % 3 != 1 else wd1)
        else:
            # Slightly wider fibrous base (x=6..10)
            c.set(6, y, wd3 if y % 3 == 0 else st3)
            c.set(7, y, st4 if y % 4 != 2 else st5)
            c.set(8, y, wd2 if y % 3 == 1 else st2)
            c.set(9, y, wd1 if y % 2 == 0 else st1)
            if y >= 26:
                c.set(10, y, wd1)
    c.set(5, 28, wd2)
    c.set(6, 29, wd3)
    c.set(7, 29, st3)
    c.set(8, 29, wd2)
    c.set(9, 29, wd1)
    # Young green banana pup sprout at right base (x=10..12, y=26..28)
    c.set(11, 26, g4)
    c.set(10, 27, g3)
    c.set(11, 27, f3)
    c.set(4, 28, g3)

    # --- LAYERED BROAD TROPICAL PADDLE LEAVES (x=0..15, y=1..19) ---
    # 1) Upper-left arching crown frond (x=1..7, y=1..6)
    for x, y, col in [
        (3, 1, g4), (4, 1, g5), (5, 1, g4),
        (2, 2, g5), (3, 2, yl4), (4, 2, g5), (5, 2, g4), (6, 2, g3),
        (1, 3, g4), (2, 3, g5), (3, 3, g4), (4, 3, yl4), (5, 3, g4), (6, 3, g3), (7, 3, f3),
        (1, 4, g3), (2, 4, g4), (4, 4, g3), (5, 4, g3), (6, 4, g2), (7, 4, f2),
        (2, 5, f3), (5, 5, f3), (6, 5, f2), (7, 5, f2),
    ]:
        c.set(x, y, col)

    # 2) Upper-right arching crown frond (x=8..14, y=1..6)
    for x, y, col in [
        (10, 1, g4), (11, 1, g4), (12, 1, g3),
        (9, 2, g4), (10, 2, g5), (11, 2, yl4), (12, 2, g4), (13, 2, g3),
        (8, 3, g3), (9, 3, g4), (10, 3, yl4), (11, 3, g4), (12, 3, g3), (13, 3, f3), (14, 3, f2),
        (8, 4, g2), (9, 4, g3), (10, 4, g3), (12, 4, f3), (13, 4, f2), (14, 4, f1),
        (8, 5, f2), (9, 5, f2), (13, 5, f1),
    ]:
        c.set(x, y, col)

    # 3) Sweeping broad LEFT paddle frond (x=0..7, y=6..14) with central midrib & torn leaf splits
    for x, y, col in [
        (2, 6, g5), (3, 6, g5), (4, 6, g4), (5, 6, g4),
        (1, 7, g5), (2, 7, g5), (3, 7, yl4), (4, 7, g5), (5, 7, yl4), (6, 7, g4),
        (0, 8, g4), (1, 8, yl4), (2, 8, g5), (3, 8, g4), (4, 8, g4), (5, 8, g3), (6, 8, g3), (7, 8, g2),
        (0, 9, g4), (1, 9, g4), (2, 9, g4), (4, 9, g3), (5, 9, g3), (6, 9, f3), (7, 9, f2),  # split at (3,9)
        (0, 10, g3), (1, 10, g3), (2, 10, f3), (4, 10, f3), (5, 10, f2),
        (0, 11, f3), (1, 11, f2), (4, 11, f2),
        (0, 12, f2),
    ]:
        c.set(x, y, col)

    # 4) Sweeping broad RIGHT paddle frond (x=8..15, y=6..13) with sunlit top & split blade
    for x, y, col in [
        (9, 6, g4), (10, 6, g5), (11, 6, g4), (12, 6, g4), (13, 6, g3),
        (8, 7, g3), (9, 7, yl4), (10, 7, g4), (11, 7, yl4), (12, 7, g4), (13, 7, g3), (14, 7, f3),
        (8, 8, g3), (9, 8, g4), (10, 8, g4), (11, 8, g3), (12, 8, yl4), (13, 8, g3), (14, 8, g2), (15, 8, f2),
        (9, 9, g3), (10, 9, f3), (11, 9, f3), (13, 9, g2), (14, 9, f3), (15, 9, f2),  # split at (12,9)
        (10, 10, f2), (11, 10, f2), (13, 10, f2), (14, 10, f2), (15, 10, f1),
        (14, 11, f1), (15, 11, sh),
    ]:
        c.set(x, y, col)

    # 5) Lower-right drooping broad paddle leaf (x=9..15, y=11..19) giving full tropical volume
    for x, y, col in [
        (9, 11, g3), (10, 11, g3), (11, 12, g3), (12, 13, g3),
        (9, 12, f3), (10, 12, yl4), (11, 13, yl4), (12, 14, g3), (13, 14, f3), (14, 15, f2),
        (9, 13, f2), (10, 13, g3), (11, 14, f3), (12, 15, f3), (13, 15, f2), (14, 16, f2), (15, 17, f1),
        (10, 14, f2), (11, 15, f2), (12, 16, f2), (13, 16, f1), (14, 17, f1), (15, 18, sh),
        (12, 17, f1), (13, 18, sh),
    ]:
        c.set(x, y, col)

    # 6) Lower-left shaded leaf behind banana bunch (x=1..5, y=12..17)
    for x, y, col in [
        (2, 12, g3), (3, 12, g4), (4, 12, f3), (5, 12, f2),
        (1, 13, g4), (2, 13, g3), (3, 13, f3), (4, 13, f2),
        (1, 14, g3), (2, 14, f3), (3, 14, f1),
        (0, 15, f3), (1, 15, f2),
        (0, 16, f1),
    ]:
        c.set(x, y, col)

    # 7) Central foreshortened foreground paddle leaf curving forward over crown (x=5..10, y=5..13)
    for x, y, col in [
        (7, 5, g5), (8, 5, g4),
        (6, 6, g5), (7, 6, yl5), (8, 6, g5), (9, 6, g3),
        (5, 7, g5), (6, 7, g5), (7, 7, yl4), (8, 7, g4), (9, 7, g3),
        (5, 8, g4), (6, 8, g5), (7, 8, yl4), (8, 8, g4), (9, 8, f3),
        (6, 9, g4), (7, 9, g5), (8, 9, g3), (9, 9, f3),
        (6, 10, g4), (7, 10, yl4), (8, 10, g3),
        (6, 11, g3), (7, 11, g4), (8, 11, f2),
        (7, 12, g3),
    ]:
        c.set(x, y, col)

    # --- RIPE GOLDEN BANANA BUNCH ON ARCHING STALK (x=2..6, y=13..23) ---
    # Arching green fruiting stalk emerging from crown at (7,13) over to (5,14)
    c.set(7, 13, st4)
    c.set(6, 13, st5)
    c.set(5, 14, st4)
    # Upper curved hand of bananas (x=2..6, y=15..17)
    for x, y, col in [
        (3, 15, yl5), (4, 15, yl5), (5, 15, bn4), (6, 15, bn3),
        (2, 16, yl5), (3, 16, bn4), (4, 16, yl5), (5, 16, bn3), (6, 16, bn2),
        (2, 17, wd1), (3, 17, bn3), (4, 17, wd1), (5, 17, bn2),
    ]:
        c.set(x, y, col)
    # Lower curved hand of bananas separated by 1px shadow notch (x=3..6, y=18..20)
    for x, y, col in [
        (3, 18, yl5), (4, 18, bn4), (5, 18, bn3),
        (2, 19, yl5), (3, 19, bn4), (4, 19, bn3), (5, 19, bn2), (6, 19, bn1),
        (2, 20, wd1), (3, 20, bn2), (4, 20, wd1), (5, 20, bn1),
    ]:
        c.set(x, y, col)
    # Dangling crimson banana flower heart at bottom tip (x=3..4, y=21..23)
    c.set(4, 21, st3)
    c.set(3, 22, fl3)
    c.set(4, 22, fl1)
    c.set(3, 23, fl0)

    c.save("pi-banana")


# ---------------------------------------------------------------------------
# 4. pi-bar-counter (48x32) — Polished wooden tavern bar counter with props & brass rail
# ---------------------------------------------------------------------------
def draw_pi_bar_counter() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][0]
    dw0, dw1, dw2, _, _, _ = P["darkwood"]
    wd0, wd1, wd2, wd3, wd4, wd5, wd6, wd7 = P["cha"]
    br1, br2, br3, br4 = P["orange"][2], P["orange"][3], P["orange"][4], P["orange"][5]
    gold_hi = P["rooftile"][6]

    # Grounded contact shadow beneath dark wood plinth & offset brass foot rail (y=29..31)
    c.hline(3, 45, 29, dw0)
    c.hline(3, 45, 30, sh)
    c.hline(5, 44, 31, sh)

    # Main counter body silhouette (x=3..44, y=14..28) — vertical straight sides (no trapezoid!)
    c.fill(3, 14, 44, 28, wd2)
    c.vline(3, 14, 28, dw1)
    c.vline(44, 14, 28, dw0)

    # 3/4 Countertop Slab (x=2..45, y=5..13 -> 9px deep horizontal top plane!)
    c.hline(3, 44, 5, dw2)
    c.vline(2, 6, 13, dw1)
    c.vline(45, 6, 13, dw0)
    for y in range(6, 12):
        tone = wd5 if y in (6, 8, 11) else wd4
        c.hline(3, 44, y, tone)
    c.hline(4, 43, 6, wd6)
    for x in range(6, 42, 7):
        c.set(x, 8, wd6)
        c.set(x + 1, 8, wd6)
    c.hline(3, 44, 9, wd3)
    c.hline(4, 18, 10, wd6)
    c.hline(25, 41, 10, wd6)
    # Thick rounded front bullnose lip (y=12..13)
    c.hline(3, 44, 12, wd7)
    c.set(3, 12, wd5)
    c.set(44, 12, wd4)
    c.hline(3, 44, 13, wd5)

    # Deep overhang shadow under the counter bullnose (y=14..15)
    c.hline(3, 44, 14, dw0)
    c.hline(4, 43, 15, dw1)

    # 4 vertical pilasters / stiles framing 3 recessed carved front panels (y=15..26)
    stiles = [(3, 5), (16, 17), (30, 31), (42, 44)]
    for sx0, sx1 in stiles:
        for y in range(15, 26):
            for sx in range(sx0, sx1 + 1):
                if sx == sx0 and sx0 != 3:
                    c.set(sx, y, wd4)
                elif sx == sx1:
                    c.set(sx, y, dw2)
                else:
                    c.set(sx, y, wd3)
        c.set(sx0, 15, wd2)
        if sx0 + 1 <= sx1:
            c.set(sx0 + 1, 15, dw2)
            c.set(sx0 + 1, 16, wd4)
        c.set((sx0 + sx1) // 2, 17, br3)

    # 3 Recessed Wainscot Front Panels: (6..15), (18..29), (32..41), y=16..25
    panels = [(6, 15), (18, 29), (32, 41)]
    for px0, px1 in panels:
        c.hline(px0, px1, 16, dw1)
        c.vline(px0, 16, 25, dw1)
        c.hline(px0, px1, 25, wd4)
        c.vline(px1, 17, 25, wd3)
        c.fill(px0 + 1, 17, px1 - 1, 24, wd2)
        c.hline(px0 + 2, px1 - 2, 18, wd4)
        c.vline(px0 + 2, 18, 23, wd4)
        c.fill(px0 + 3, 19, px1 - 2, 23, wd3)
        for gx in range(px0 + 4, px1 - 2, 3):
            c.vline(gx, 19, 23, wd2)
        c.hline(px0 + 2, px1 - 1, 24, dw2)

    # Recessed dark wood baseboard plinth behind the foot rail (y=26..28)
    c.hline(3, 44, 26, dw2)
    c.hline(3, 44, 27, dw0)  # clear dark shadow gap behind the offset brass tube!
    c.hline(3, 44, 28, dw1)

    # 3D Cylindrical Brass Foot Rail offset in front of plinth (y=28) on 4 brackets!
    brackets = (5, 17, 30, 42)
    for bx in brackets:
        c.set(bx, 27, br2)      # bracket arm coming out from plinth
        c.set(bx + 1, 27, dw0)
        c.set(bx, 29, br1)      # bracket foot post to floor
    # Gleaming horizontal 1px brass rail pipe at y=28 with specular highlights & end caps
    c.set(3, 28, br2)
    c.hline(4, 43, 28, br4)
    for gx in (6, 7, 13, 20, 21, 27, 33, 34, 40):
        c.set(gx, 28, gold_hi)
    for bx in brackets:
        c.set(bx, 28, gold_hi)  # bright collar ring at each bracket
    c.set(44, 28, br2)

    # --- TAVERN PROPS ON THE COUNTERTOP ---
    # 1) Left: Tall green rum bottle (x=7..10, y=1..9) + squat amber bottle (x=12..15, y=4..10)
    c.hline(8, 16, 10, wd2)
    fg = P["foliage"]
    c.hline(8, 9, 1, wd5)
    c.hline(8, 9, 2, fg[4])
    c.hline(8, 9, 3, fg[3])
    c.hline(7, 10, 4, fg[4])
    for y in range(5, 10):
        c.set(7, y, fg[5] if y < 8 else fg[4])
        c.set(8, y, fg[3])
        c.set(9, y, fg[2])
        c.set(10, y, fg[0])
    c.hline(8, 9, 6, P["cream"][5])
    c.hline(8, 9, 7, P["cream"][3])
    c.set(8, 6, P["red"][3])

    c.hline(13, 14, 4, wd6)
    c.hline(13, 14, 5, br3)
    for y in range(6, 10):
        c.set(12, y, br4)
        c.set(13, y, br3)
        c.set(14, y, br2)
        c.set(15, y, P["orange"][0])
    c.set(12, 7, gold_hi)

    # 2) Center-left: Draped linen bartender's rag hanging over the front lip (x=19..24, y=7..15)
    cr = P["cream"]
    c.hline(20, 23, 7, cr[5])
    c.hline(19, 24, 8, cr[6])
    c.hline(19, 24, 9, cr[5])
    c.set(20, 9, P["red"][3])
    c.set(22, 9, P["red"][3])
    c.hline(19, 23, 10, cr[4])
    c.hline(19, 23, 11, cr[5])
    c.hline(19, 22, 12, cr[6])
    c.hline(19, 22, 13, cr[4])
    c.hline(20, 22, 14, cr[3])
    c.set(21, 15, cr[1])

    # 3) Center-right: Wooden ale tankard & pewter grog mug (x=27..36, y=3..11)
    c.hline(27, 30, 4, cr[6])
    c.set(28, 3, cr[6])
    c.set(29, 3, cr[5])
    c.set(27, 5, cr[5])
    c.hline(28, 30, 5, wd5)
    for y in range(6, 10):
        hoop = y in (6, 9)
        c.set(27, y, P["steel"][4] if hoop else wd6)
        c.set(28, y, P["steel"][3] if hoop else wd4)
        c.set(29, y, P["steel"][2] if hoop else wd3)
        c.set(30, y, P["steel"][1] if hoop else wd1)
    c.set(26, 6, wd4)
    c.set(26, 7, wd5)
    c.set(26, 8, wd3)
    c.hline(28, 31, 10, wd2)

    st = P["steel"]
    c.hline(32, 35, 5, cr[6])
    c.set(33, 4, cr[6])
    for y in range(6, 11):
        c.set(32, y, st[6] if y == 7 else st[5])
        c.set(33, y, st[4])
        c.set(34, y, st[3])
        c.set(35, y, st[1])
    c.set(36, 7, st[4])
    c.set(36, 8, st[3])
    c.set(36, 9, st[2])
    c.hline(33, 36, 11, wd2)

    # 4) Right: Stack & scatter of gleaming gold doubloons (x=39..43, y=8..10)
    c.set(39, 8, gold_hi)
    c.set(40, 8, br4)
    c.set(39, 9, br4)
    c.set(40, 9, br2)
    c.set(42, 9, gold_hi)
    c.set(43, 9, br3)
    c.set(41, 10, gold_hi)
    c.set(42, 10, br2)

    c.save("pi-bar-counter")


# ---------------------------------------------------------------------------
# 5. pi-bar-shelf (32x32) — Tavern back-bar hutch with colorful bottles & cupboard
# ---------------------------------------------------------------------------
def draw_pi_bar_shelf() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][0]
    dw0, dw1, dw2, _, _, _ = P["darkwood"]
    wd0, wd1, wd2, wd3, wd4, wd5, wd6, wd7 = P["cha"]
    br2, br3, br4 = P["orange"][2], P["orange"][3], P["orange"][4]
    gold_hi = P["rooftile"][6]

    # Grounded shadow at bottom (y=30..31)
    c.hline(2, 30, 30, dw0)
    c.hline(3, 30, 31, sh)

    # Upper hutch outer frame (x=2..29, y=1..19) — straight vertical sides!
    # 5px deep 3/4 Top Plane (y=1..5) + bright 1px front crown edge (y=6)
    c.hline(2, 29, 1, dw2)
    for y in range(2, 6):
        c.hline(3, 28, y, wd5 if y in (2, 4) else wd4)
    c.hline(5, 26, 3, wd6)
    c.set(11, 4, wd3)
    c.set(21, 2, wd3)
    c.vline(2, 2, 19, dw1)
    c.vline(29, 2, 19, dw0)
    c.hline(2, 29, 6, wd7)
    c.set(2, 6, wd4)
    c.set(29, 6, wd3)
    c.hline(2, 29, 7, wd2)
    c.hline(3, 28, 8, dw0)

    # Hutch side stiles & central divider stile (x=15..16)
    for y in range(8, 20):
        c.set(3, y, wd4)
        c.set(4, y, wd2)
        c.set(15, y, wd4)
        c.set(16, y, wd2)
        c.set(27, y, wd3)
        c.set(28, y, wd1)

    # Recessed dark shelf alcoves
    c.fill(5, 8, 14, 19, dw0)
    c.fill(17, 8, 26, 19, dw0)
    for bx in (7, 10, 13, 19, 22, 25):
        c.vline(bx, 9, 12, dw1)
        c.vline(bx, 15, 18, dw1)

    # Middle shelf plank (y=13..14)
    c.hline(4, 15, 13, wd6)
    c.hline(16, 27, 13, wd6)
    c.hline(5, 14, 14, dw2)
    c.hline(17, 26, 14, dw2)

    # --- ROW 1 BOTTLES (y=8..12) ---
    rd = P["red"]
    c.set(6, 8, wd6)
    c.set(6, 9, rd[4])
    for y in range(10, 13):
        c.set(6, y, rd[5] if y == 10 else (P["cream"][5] if y == 11 else rd[3]))
        c.set(7, y, rd[1])

    fg = P["foliage"]
    c.set(10, 8, wd5)
    c.set(10, 9, fg[4])
    for y in range(10, 13):
        c.set(9, y, fg[5] if y == 10 else fg[4])
        c.set(10, y, fg[3])
        c.set(11, y, fg[1])

    bl = P["blue"]
    c.set(13, 8, P["cream"][5])
    c.set(13, 9, bl[4])
    for y in range(10, 13):
        c.set(13, y, bl[5] if y == 10 else bl[3])
        c.set(14, y, bl[1])

    c.set(18, 8, wd6)
    c.set(18, 9, br4)
    for y in range(10, 13):
        c.set(18, y, gold_hi if y == 10 else br4)
        c.set(19, y, br2)

    tl = P["teal"]
    c.set(21, 8, wd5)
    c.set(21, 9, tl[4])
    for y in range(10, 13):
        c.set(21, y, tl[5] if y == 10 else tl[3])
        c.set(22, y, tl[1])

    st = P["steel"]
    c.set(24, 10, P["cream"][6])
    c.set(25, 10, st[4])
    for y in range(11, 13):
        c.set(24, y, st[5])
        c.set(25, y, st[2])

    # --- ROW 2 BOTTLES & MUGS (y=15..18) ---
    c.set(7, 15, tl[4])
    c.hline(6, 8, 16, tl[5])
    c.set(8, 16, tl[2])
    c.hline(6, 8, 17, P["yellow"][4])
    c.set(8, 17, P["yellow"][2])
    c.hline(6, 8, 18, P["yellow"][3])

    for mx in (10, 13):
        c.set(mx, 16, P["cream"][5])
        c.set(mx + 1, 16, wd4)
        c.set(mx, 17, wd5)
        c.set(mx + 1, 17, wd2)
        c.set(mx, 18, st[3])
        c.set(mx + 1, 18, st[1])

    c.set(18, 15, rd[4])
    for y in range(16, 19):
        c.set(18, y, rd[4] if y != 17 else P["cream"][5])
        c.set(19, y, rd[1])
    c.set(21, 15, wd6)
    for y in range(16, 19):
        c.set(21, y, gold_hi if y == 16 else br4)
        c.set(22, y, br2)
    for y in range(16, 19):
        c.set(24, y, bl[5] if y == 16 else bl[4])
        c.set(25, y, bl[2])

    # --- LOWER CUPBOARD (x=1..30, y=19..29) ---
    c.hline(2, 29, 19, wd5)
    c.hline(1, 30, 20, wd6)
    c.hline(1, 30, 21, wd7)
    c.set(1, 20, dw1)
    c.set(30, 20, dw0)
    c.set(1, 21, wd4)
    c.set(30, 21, wd3)

    c.fill(2, 22, 29, 29, wd3)
    c.hline(2, 29, 22, dw0)
    c.vline(2, 22, 29, dw1)
    c.vline(29, 22, 29, dw0)
    c.vline(15, 23, 28, dw1)
    c.vline(16, 23, 28, wd4)

    for dx0, dx1 in ((4, 14), (17, 27)):
        c.hline(dx0, dx1, 23, dw1)
        c.vline(dx0, 23, 28, dw1)
        c.hline(dx0, dx1, 28, wd4)
        c.vline(dx1, 24, 28, wd4)
        c.fill(dx0 + 1, 24, dx1 - 1, 27, wd2)
        c.hline(dx0 + 2, dx1 - 2, 25, wd4)
        c.fill(dx0 + 2, 26, dx1 - 2, 27, wd3)

    c.set(13, 26, gold_hi)
    c.set(18, 26, br4)
    c.hline(2, 29, 29, dw1)

    c.save("pi-bar-shelf")


# ---------------------------------------------------------------------------
# 6. pi-barrel (16x16) — Classic 3/4 oak rum barrel with elliptical lid & iron hoops
# ---------------------------------------------------------------------------
def draw_pi_barrel() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    wd1, wd2, wd3, wd4, wd5, wd6, wd7 = P["cha"][1:]
    st0, st1, st2, st3, st4, st5, st6 = P["steel"]

    # Grounded bottom-right contact shadow (y=14..15)
    c.hline(4, 13, 14, dw0)
    c.hline(5, 13, 15, sh)
    c.set(14, 14, sh)

    # Elliptical top chime & recessed sunlit lid (y=1..5 -> 5px tall ellipse!)
    c.hline(5, 10, 1, dw2)
    c.set(3, 2, dw2)
    c.set(4, 2, wd4)
    c.hline(5, 10, 2, wd7)
    c.set(11, 2, wd4)
    c.set(12, 2, dw1)

    c.set(2, 3, dw2)
    c.set(3, 3, wd5)
    c.hline(4, 11, 3, wd6)
    c.hline(5, 8, 3, wd7)
    c.set(9, 3, dw2)  # dark wooden bung plug
    c.set(10, 3, wd4)
    c.set(12, 3, wd3)
    c.set(13, 3, dw1)

    c.set(3, 4, dw2)
    c.set(4, 4, wd6)
    c.hline(5, 10, 4, wd5)
    c.set(11, 4, wd4)
    c.set(12, 4, dw1)

    # Bright front chime rim at y=5
    c.set(2, 5, dw1)
    c.set(3, 5, wd5)
    c.hline(4, 11, 5, wd7)
    c.set(10, 5, wd5)
    c.set(11, 5, wd4)
    c.set(12, 5, wd2)
    c.set(13, 5, dw0)

    # Bulging stave body (y=6..13) with 1px wood stave band at y=6 above curved hoop!
    row_spans = {
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (2, 13),
        12: (3, 12),
        13: (3, 12),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                col = dw2 if x0 == 2 else dw1
            elif x == x1:
                col = dw0
            elif x <= 4:
                col = wd5 if y != 6 else wd4
            elif x <= 7:
                col = wd4 if y != 6 else wd3
            elif x <= 9:
                col = wd3 if y != 6 else wd2
            elif x <= 11:
                col = wd2 if y != 6 else wd1
            else:
                col = wd1
            if x in (5, 8) and y in (8, 9, 10):
                col = wd3 if x == 5 else wd2
            c.set(x, y, col)

    # Curved upper steel hoop (y=6 at outer edges -> y=7 across center belly)
    c.set(3, 6, st4)
    c.set(12, 6, st1)
    for x, col in [(4, st4), (5, st5), (6, st6), (7, st3), (8, st3), (9, st2), (10, st2), (11, st1)]:
        c.set(x, 7, col)

    # Curved lower steel hoop (y=11 at outer edges -> y=12 across center)
    c.set(3, 11, st4)
    c.set(12, 11, st1)
    for x, col in [(4, st3), (5, st4), (6, st5), (7, st3), (8, st2), (9, st2), (10, st1), (11, st0)]:
        c.set(x, 12, col)

    # Rounded bottom chime edge (y=13..14)
    c.hline(4, 11, 13, wd2)
    c.set(4, 13, wd3)
    c.set(5, 13, wd4)
    c.set(10, 13, wd1)
    c.set(11, 13, dw1)
    c.hline(5, 10, 14, dw1)

    c.save("pi-barrel")


def _paint_cask(
    c: Canvas,
    cx0: int,
    cy0: int,
    wood_ramp: list[tuple[int, int, int, int]],
    rust_tint: bool = False,
) -> None:
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    st0, st1, st2, st3, st4, st5, st6 = P["steel"]
    r2 = P["brick"][2]
    w1, w2, w3, w4, w5, w6 = (
        wood_ramp[1],
        wood_ramp[2],
        wood_ramp[3],
        wood_ramp[4],
        wood_ramp[5],
        wood_ramp[-1],
    )

    c.hline(cx0 + 3, cx0 + 10, cy0, dw2)
    c.set(cx0 + 2, cy0 + 1, dw2)
    c.hline(cx0 + 3, cx0 + 10, cy0 + 1, w6)
    c.set(cx0 + 11, cy0 + 1, dw1)

    c.set(cx0 + 1, cy0 + 2, dw2)
    c.set(cx0 + 2, cy0 + 2, w5)
    c.hline(cx0 + 3, cx0 + 10, cy0 + 2, w6)
    c.set(cx0 + 8, cy0 + 2, dw2)
    c.set(cx0 + 11, cy0 + 2, w3)
    c.set(cx0 + 12, cy0 + 2, dw1)

    c.set(cx0 + 1, cy0 + 3, dw2)
    c.hline(cx0 + 2, cx0 + 11, cy0 + 3, w4)
    c.hline(cx0 + 3, cx0 + 9, cy0 + 3, w5)
    c.set(cx0 + 12, cy0 + 3, dw1)

    c.set(cx0 + 1, cy0 + 4, dw1)
    c.hline(cx0 + 2, cx0 + 11, cy0 + 4, w6)
    c.set(cx0 + 10, cy0 + 4, w4)
    c.set(cx0 + 11, cy0 + 4, w3)
    c.set(cx0 + 12, cy0 + 4, dw0)

    for dy in range(5, 14):
        y = cy0 + dy
        x0 = cx0 if 6 <= dy <= 11 else cx0 + 1
        x1 = cx0 + 13 if 6 <= dy <= 11 else cx0 + 12
        for x in range(x0, x1 + 1):
            rel = x - cx0
            if x == x0:
                col = dw2
            elif x == x1:
                col = dw0
            elif rel <= 3:
                col = w5 if dy != 5 else w4
            elif rel <= 6:
                col = w4 if dy != 5 else w3
            elif rel <= 9:
                col = w3 if dy != 5 else w2
            elif rel <= 11:
                col = w2 if dy != 5 else w1
            else:
                col = w1
            if rel in (4, 8) and dy in (7, 8, 9, 10):
                col = w3 if rel == 4 else w2
            c.set(x, y, col)

    for hy_edge, hy_mid in ((cy0 + 5, cy0 + 6), (cy0 + 10, cy0 + 11)):
        c.set(cx0 + 1, hy_edge, st4)
        c.set(cx0 + 12, hy_edge, st1)
        for dx, hc in [
            (2, st4), (3, st5), (4, st6), (5, r2 if rust_tint else st3),
            (6, st3), (7, st3), (8, st2), (9, r2 if rust_tint else st2), (10, st1), (11, st0),
        ]:
            c.set(cx0 + dx, hy_mid, hc)

    c.hline(cx0 + 2, cx0 + 11, cy0 + 14, dw1)
    c.hline(cx0 + 3, cx0 + 9, cy0 + 13, w2)
    c.set(cx0 + 3, cy0 + 13, w3)


# ---------------------------------------------------------------------------
# 7. pi-barrels (32x32) — Harbor pyramid stack of 3 barrels (2 below, 1 on top)
# ---------------------------------------------------------------------------
def draw_pi_barrels() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][0]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]

    # Grounded shadow under both lower barrels (y=28..31)
    c.hline(3, 15, 29, dw0)
    c.hline(4, 16, 30, sh)
    c.hline(16, 29, 30, dw0)
    c.hline(17, 30, 31, sh)
    c.hline(13, 19, 29, sh)

    # 1) Bottom-left weathered teak cask (x=1..14, y=14..28)
    _paint_cask(c, 1, 14, P["cha"], rust_tint=False)

    # 2) Bottom-right aged dark-oak rum cask staggered 1px lower (x=16..29, y=15..29)
    _paint_cask(c, 16, 15, P["soil"], rust_tint=True)
    # Brass spigot tap on front of bottom-right barrel (x=22..23, y=23..25)
    c.set(22, 23, P["rooftile"][6])
    c.set(23, 23, P["orange"][4])
    c.set(22, 24, P["orange"][3])
    c.set(22, 25, P["glass"][5])

    # Curved elliptical occlusion shadow cast by top barrel onto inner rims of lower barrels!
    cx_mid, cy_mid = 15.5, 16.5
    for y in range(14, 21):
        for x in range(7, 25):
            if c.get(x, y)[3] == 255:
                dist = ((x - cx_mid) / 6.8) ** 2 + ((y - cy_mid) / 3.4) ** 2
                if dist <= 0.72:
                    c.set(x, y, dw0)
                elif dist <= 1.05:
                    c.set(x, y, dw2)

    # Hemp lashing rope chocks & small foreground rope coil at base gap
    rp = P["yellow"]
    c.set(8, 17, rp[5])
    c.set(8, 18, rp[3])
    c.set(23, 17, rp[4])
    c.set(22, 18, rp[3])
    c.hline(14, 16, 27, rp[4])
    c.hline(13, 17, 28, rp[3])
    c.set(14, 28, rp[5])
    c.hline(14, 16, 29, rp[1])

    # 3) Top crowning rum barrel nestled atop the saddle (x=9..22, y=2..16)
    _paint_cask(c, 9, 2, P["cha"], rust_tint=False)
    # Red pirate X rum stencil mark on the front belly of the top barrel
    rd = P["red"]
    c.set(14, 10, rd[3])
    c.set(16, 10, rd[2])
    c.set(15, 11, rd[4])
    c.set(14, 12, rd[3])
    c.set(16, 12, rd[2])

    c.save("pi-barrels")


# ---------------------------------------------------------------------------
# 8. pi-basket (16x16) — Woven rattan basket brimming with mangoes, bananas & coconut
# ---------------------------------------------------------------------------
def draw_pi_basket() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    wk1, wk2, wk3, wk4, wk5, wk6 = (
        P["cha"][1],
        P["cha"][2],
        P["cha"][3],
        P["cha"][4],
        P["cha"][5],
        P["cha"][6],
    )
    yl2, yl3, yl4, yl5 = P["yellow"][2], P["yellow"][3], P["yellow"][4], P["yellow"][5]
    or2, or3, or4, or5 = P["orange"][2], P["orange"][3], P["orange"][4], P["orange"][5]
    rd2, rd3, rd4 = P["red"][2], P["red"][3], P["red"][4]
    g2, g4 = P["green"][2], P["green"][4]

    # Grounded contact shadow (y=14..15)
    c.hline(4, 13, 14, dw0)
    c.hline(5, 13, 15, sh)

    # Back half of elliptical woven basket mouth visible behind fruit (y=4..6)
    c.set(2, 5, yl4)
    c.set(3, 4, wk5)
    c.set(12, 4, wk3)
    c.set(13, 5, wk3)
    # Braided side loop handles at (1, 6..7) and (14, 6..7)
    c.set(1, 6, yl4)
    c.set(1, 7, wk4)
    c.set(14, 6, wk3)
    c.set(14, 7, dw2)

    # 1) Plump sunset-blush Mangoes on upper-left (x=2..6, y=2..6)
    for x, y, col in [
        (4, 2, or5), (5, 2, or4), (3, 2, g4),
        (3, 3, yl5), (4, 3, or5), (5, 3, rd4), (6, 3, rd3),
        (3, 4, or4), (4, 4, rd4), (5, 4, rd3), (6, 4, rd2),
        (2, 5, or5), (3, 5, or4), (4, 5, or3),
        (3, 6, g4), (3, 7, g2),
    ]:
        c.set(x, y, col)

    # 2) Curved bright-yellow Banana bunch on upper-right (x=7..13, y=1..7)
    for x, y, col in [
        (8, 1, wk3), (9, 1, yl5), (10, 1, yl5),
        (8, 2, yl5), (9, 2, yl5), (10, 2, or5), (11, 2, yl4),
        (7, 3, yl5), (8, 3, or5), (9, 3, or4), (10, 3, yl5), (11, 3, or5), (12, 3, yl4),
        (8, 4, or4), (9, 4, or3), (10, 4, or5), (11, 4, or4), (12, 4, or3), (13, 4, dw2),
        (9, 5, yl5), (10, 5, or4), (11, 5, or4), (12, 5, or2),
        (10, 6, or3), (11, 6, or3), (12, 6, dw2),
    ]:
        c.set(x, y, col)

    # 3) Round dark-brown Coconut front-center (x=4..9, y=5..7)
    co0, co1, co2, co3 = P["soil"][0], P["soil"][1], P["soil"][2], P["soil"][3]
    for x, y, col in [
        (5, 5, co3), (6, 5, co3), (7, 5, co2),
        (4, 6, co3), (5, 6, co2), (6, 6, dw0), (7, 6, co2), (8, 6, dw0),
        (4, 7, co2), (5, 7, co1), (6, 7, co1), (7, 7, dw0), (8, 7, co0), (9, 7, co0),
    ]:
        c.set(x, y, col)

    # Crisp sunlit braided front basket rim (y=7..8) clearly framing the elliptical opening!
    for x, y, col in [
        (2, 7, yl5), (13, 7, wk4),
        (2, 8, wk4), (3, 8, yl5), (4, 8, wk6), (5, 8, yl5), (6, 8, wk6),
        (7, 8, yl4), (8, 8, wk5), (9, 8, yl4), (10, 8, wk5), (11, 8, yl3), (12, 8, wk3), (13, 8, dw2),
    ]:
        c.set(x, y, col)

    # Tapering rounded woven wicker basket bowl (y=9..13) with under-rim shadow at y=9
    body_rows = [
        (9, 2, 13),
        (10, 2, 13),
        (11, 3, 12),
        (12, 3, 12),
        (13, 4, 11),
    ]
    for y, x0, x1 in body_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = dw2
            elif x == x1:
                col = dw0
            elif y == 9:
                # Subtle rim overhang shadow
                col = wk3 if x <= 7 else (wk2 if x <= 10 else wk1)
            else:
                checker = (x + y) % 2 == 0
                if x <= 5:
                    col = yl4 if checker else wk5
                elif x <= 8:
                    col = wk5 if checker else wk3
                elif x <= 10:
                    col = wk3 if checker else wk2
                else:
                    col = wk2 if checker else wk1
            c.set(x, y, col)
    c.hline(5, 10, 14, dw1)

    c.save("pi-basket")


# ---------------------------------------------------------------------------
# 9. pi-bed-straw (32x32) — 3/4 Hut bamboo bed with straw mattress, pillow & patterned blanket
# ---------------------------------------------------------------------------
def draw_pi_bed_straw() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][0]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    bm1, bm2, bm3, bm4, bm5 = (
        P["yellow"][1],
        P["yellow"][2],
        P["yellow"][3],
        P["yellow"][4],
        P["yellow"][5],
    )
    wd1, wd2, wd3, wd4, wd5, wd6 = P["cha"][1:7]
    cr2, cr3, cr4, cr5, cr6 = (
        P["cream"][2],
        P["cream"][3],
        P["cream"][4],
        P["cream"][5],
        P["cream"][6],
    )
    tl0, tl1, tl2, tl3, tl4, tl5 = P["teal"]
    rd2, rd3, rd4 = P["red"][2], P["red"][3], P["red"][4]
    or3, or4, or5 = P["orange"][3], P["orange"][4], P["orange"][5]

    # Grounded under-bed shadow & distinct leg contact pads (y=28..30)
    c.hline(7, 25, 29, sh)
    c.hline(5, 8, 30, sh)
    c.hline(24, 27, 30, sh)

    # --- UPRIGHT NORTH BAMBOO HEADBOARD (head = north, x=5..26, y=1..8) ---
    # Vertical bamboo spindles inside headboard frame (x=10, 14, 17, 21, y=3..6)
    for sx in (10, 14, 17, 21):
        c.vline(sx, 3, 6, bm3)
        c.vline(sx + 1, 3, 6, wd2)
    # Two horizontal bamboo headboard crossbars (y=2..3 and y=6..7)
    for ry in (2, 6):
        c.hline(7, 24, ry, bm4)
        c.hline(7, 24, ry + 1, bm2)
        for nx in (11, 16, 21):
            c.set(nx, ry, bm2)
            c.set(nx, ry + 1, wd2)
    # Left & Right upright bamboo headboard posts (x=5..6 and x=25..26, y=1..9)
    for px0 in (5, 25):
        c.set(px0, 1, bm5)
        c.set(px0 + 1, 1, bm3)
        for y in range(2, 10):
            c.set(px0, y, bm4 if px0 == 5 else bm3)
            c.set(px0 + 1, y, bm2 if px0 == 5 else bm1)
        for ly in (2, 6):
            c.set(px0, ly, wd5)
            c.set(px0 + 1, ly + 1, wd4)
            c.set(px0, ly + 1, wd2)

    # Low horizontal side bamboo rails flanking mattress (x=5..6, x=25..26, y=9..25)
    for y in range(9, 26):
        c.set(4, y, dw2)
        c.set(5, y, bm4 if y % 6 != 0 else bm2)
        c.set(6, y, bm2)
        c.set(25, y, bm3 if y % 6 != 3 else bm1)
        c.set(26, y, bm1)
        c.set(27, y, dw0)

    # --- 3/4 STRAW-STUFFED MATTRESS TOP PLANE (x=7..24, y=8..23) ---
    c.hline(7, 24, 8, wd2)  # headboard shadow onto top of mattress
    for y in range(9, 15):
        for x in range(7, 25):
            weave = (x * 3 + y * 2) % 5
            if weave == 0:
                col = bm5
            elif weave in (1, 2):
                col = bm4
            elif weave == 3:
                col = wd6
            else:
                col = bm3
            if x == 7:
                col = bm4
            elif x == 24:
                col = bm2
            c.set(x, y, col)

    # Stray golden straw wisps poking organically out over the bamboo rails!
    for wx, wy, wc in [
        (4, 11, bm5), (5, 11, bm4), (4, 14, bm4),
        (26, 10, bm4), (27, 11, bm3), (26, 13, bm4),
    ]:
        c.set(wx, wy, wc)

    # Plump Cream Cloth Pillow near north headboard (x=9..22, y=8..12)
    c.hline(10, 22, 13, wd4)  # pillow drop shadow on straw
    c.hline(10, 21, 8, cr4)
    c.set(9, 8, cr5)
    c.set(22, 8, cr3)
    c.hline(9, 22, 9, cr6)
    c.set(9, 9, cr5)
    c.set(22, 9, cr3)
    c.hline(9, 22, 10, cr5)
    c.hline(11, 19, 10, cr6)
    c.hline(9, 22, 11, cr5)
    c.set(13, 11, cr4)
    c.set(14, 11, cr4)
    c.set(18, 11, cr4)
    c.hline(10, 21, 12, cr4)
    c.set(9, 12, cr3)
    c.set(22, 12, cr2)

    # --- PATTERNED ISLAND BLANKET (x=6..25 slightly overlapping side rails! y=14..23 top + y=24..27 drape) ---
    c.hline(7, 24, 14, cr5)  # turned-back linen sheet hem
    c.hline(6, 25, 15, tl4)
    c.set(6, 15, tl3)
    c.set(25, 15, tl2)
    for y in range(16, 24):
        for x in range(6, 26):
            shade = -1 if x >= 21 else (1 if x <= 10 else 0)
            if x == 6:
                col = tl3 if y not in (18, 19, 20, 21) else rd3
            elif x == 25:
                col = tl1 if y not in (18, 19, 20, 21) else rd2
            elif y == 18:
                col = or5 if x < 20 else or4
            elif y in (19, 20):
                zig = (x + y) % 4 == 0
                if zig:
                    col = cr5 if shade >= 0 else cr4
                else:
                    col = rd4 if shade > 0 else (rd3 if shade == 0 else rd2)
            elif y == 21:
                col = or4 if x < 20 else or3
            else:
                col = tl4 if shade > 0 else (tl3 if shade == 0 else tl2)
            c.set(x, y, col)

    # Bright 3/4 front cushion fold of blanket at y=23
    for x in range(7, 25):
        c.set(x, 23, tl5 if x < 20 else tl3)

    # --- FRONT BAMBOO FOOT RAIL, DRAPED BLANKET & CLEAR RAISED LEGS (y=24..29) ---
    c.hline(7, 24, 25, bm4)
    c.hline(7, 24, 26, bm2)
    c.hline(7, 24, 28, dw0)  # dark floor clearance under raised bed frame!

    # Blanket vertical front drape (x=9..22, y=24..27)
    for x in range(9, 23):
        c.set(x, 24, tl2 if x < 20 else tl1)
        c.set(x, 25, rd2 if (x % 2 == 0) else or3)
        c.set(x, 26, tl1 if x < 20 else tl0)
        if x % 2 == 0:
            c.set(x, 27, cr4 if x < 20 else cr2)
        else:
            c.set(x, 27, dw0)

    # Stray straw wisps under front rail
    c.set(7, 27, bm4)
    c.set(8, 27, dw0)
    c.set(23, 27, dw0)
    c.set(24, 27, bm3)

    # Sturdy front bamboo corner posts/legs standing clearly down to y=29 (x=5..6 and x=25..26)
    for lx in (5, 25):
        c.set(lx, 23, bm5)
        c.set(lx + 1, 23, bm3)
        for y in range(24, 30):
            c.set(lx, y, bm4 if lx == 5 else bm3)
            c.set(lx + 1, y, bm2 if lx == 5 else bm1)
        c.set(lx, 25, wd5)
        c.set(lx + 1, 26, wd4)
        c.set(lx, 26, wd2)
        c.set(lx, 29, wd2)
        c.set(lx + 1, 29, dw1)

    c.save("pi-bed-straw")


# ---------------------------------------------------------------------------
# 10. pi-bench (32x16) — Weathered ship-timber harbor bench (5px top plane + 4 offset legs)
# ---------------------------------------------------------------------------
def draw_pi_bench() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    dw0, dw1, dw2 = P["darkwood"][0], P["darkwood"][1], P["darkwood"][2]
    wd1, wd2, wd3, wd4, wd5, wd6, wd7 = P["cha"][1:]
    st1, st2, st3, st4, st5 = P["steel"][1:6]

    # Grounded contact shadow connecting front & back leg pairs (y=12..15)
    c.hline(7, 10, 12, sh)
    c.hline(22, 25, 12, sh)
    c.hline(4, 8, 14, dw0)
    c.hline(5, 9, 15, sh)
    c.hline(24, 28, 14, dw0)
    c.hline(25, 29, 15, sh)
    c.hline(7, 25, 14, sh)

    # Recessed darker BACK legs offset upward & inward in 3/4 depth (x=8..9 and x=22..23, y=9..12)
    for bx in (8, 22):
        for y in range(9, 13):
            c.set(bx, y, wd2)
            c.set(bx + 1, y, dw1)

    # High under-seat timber stretcher & side rungs (y=10) leaving clear air below y=11..13!
    c.hline(6, 25, 10, wd3)
    c.hline(6, 25, 11, dw1)
    # Clear air under middle of bench between front & back legs (x=10..21, y=12..13 transparent!)

    # Sturdy foreground FRONT trestle legs (x=4..6 and x=25..27, y=9..14)
    for fx in (4, 25):
        for y in range(9, 15):
            c.set(fx, y, dw2)
            c.set(fx + 1, y, wd5 if y > 9 else wd3)
            c.set(fx + 2, y, wd2 if fx == 4 else wd1)
        c.set(fx + 1, 14, wd3)
        c.set(fx + 2, 14, dw1)
        # Side mortise rung linking front leg back to rear leg at y=11
        if fx == 4:
            c.set(7, 11, wd2)
        else:
            c.set(24, 11, wd2)

    # --- SEAT TOP PLANE (y=3..7 -> 5px deep 3/4 top plane, view34-guide OK!) ---
    c.hline(3, 28, 2, dw2)
    c.set(2, 3, dw2)
    c.hline(3, 28, 3, wd6)
    c.set(29, 3, dw1)

    c.set(2, 4, dw2)
    c.hline(3, 28, 4, wd5)
    for gx in (8, 9, 17, 18, 24):
        c.set(gx, 4, wd6)
    c.set(29, 4, dw1)

    # Plank gap between rear & front seat timbers (y=5)
    c.set(2, 5, dw2)
    c.hline(3, 28, 5, wd2)
    c.set(11, 5, wd3)
    c.set(20, 5, wd3)
    c.set(29, 5, dw1)

    # Front plank (y=6..7)
    c.set(2, 6, dw2)
    c.hline(3, 28, 6, wd6)
    for gx in (6, 14, 15, 22):
        c.set(gx, 6, wd5)
    c.set(29, 6, dw1)

    c.set(2, 7, dw1)
    c.hline(3, 28, 7, wd5)
    c.set(29, 7, dw0)

    # Crisp 1px bright front edge of seat plank (y=8) + 1px dark underside apron (y=9)
    c.set(2, 8, wd4)
    c.hline(3, 28, 8, wd7)
    c.set(28, 8, wd5)
    c.set(29, 8, wd2)

    c.hline(3, 28, 9, wd2)
    c.set(3, 9, dw1)
    c.set(28, 9, dw1)

    # Wrought-iron ship strap brackets & iron bolts near left & right ends (x=5 and x=26)
    for ix in (5, 26):
        c.set(ix, 3, st4)
        c.set(ix, 4, st5)
        c.set(ix, 5, st2)
        c.set(ix, 6, st4)
        c.set(ix, 7, st5)
        c.set(ix, 8, st3)
        c.set(ix, 9, st1)

    c.save("pi-bench")


def main() -> None:
    draw_pi_anchor()
    draw_pi_bamboo_raft()
    draw_pi_banana()
    draw_pi_bar_counter()
    draw_pi_bar_shelf()
    draw_pi_barrel()
    draw_pi_barrels()
    draw_pi_basket()
    draw_pi_bed_straw()
    draw_pi_bench()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
