#!/usr/bin/env python3
"""
Gold-Standard object-gen-v2 Remake — Batch jp_city-b17 (10 items)
Hand-crafted pixel-level Pillow generator locked strictly to fable-city.json.
Every sprite authored with Form-Class 3/4 physical depth, rounded organic silhouettes,
top-left light -> bottom-right shadow volume, material grain, and dark-ramp outlines.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "jp_city-b17_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            cols.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255))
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

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.set(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-in-sh-scale-table (32x16) — 저울 작업대
#    채소가게 뒷방 작업대 2칸. 접시저울과 눈금판이 놓인 나무 상판, 한쪽에 당근·무 다발.
# ---------------------------------------------------------------------------
def make_sh_scale_table() -> None:
    c = Canvas(32, 16)
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    fl = R["foliage"]
    gr = R["green"]
    og = R["orange"]
    rd = R["red"]
    ink = R["ink"]

    # Ground shadow under table & legs (bottom-right offset)
    c.hline(3, 30, 15, ink[0])
    c.hline(3, 29, 14, ink[0])

    # Rear legs (depth-offset slightly higher & darker) + lower wooden stretcher shelf
    c.rect(4, 11, 5, 13, wd[1])
    c.rect(25, 11, 26, 13, wd[1])
    c.hline(5, 26, 12, wd[2])
    c.hline(5, 26, 13, wd[1])
    # Folded kraft paper bags / wooden box tucked on lower stretcher
    c.rect(12, 11, 18, 12, cd[2])
    c.hline(12, 17, 11, cd[4])

    # Front legs (brighter cedar left highlight, dark wood outline)
    for lx in (2, 27):
        c.vline(lx, 10, 14, wd[0])
        c.vline(lx + 1, 10, 14, cd[4] if lx == 2 else cd[3])
        c.vline(lx + 2, 10, 14, wd[3] if lx == 2 else wd[2])
        c.set(lx + 1, 14, wd[1])
    c.vline(30, 10, 14, wd[0])

    # Table body outline with subtle 1px corner chamfers + 3/4 horizontal plank tabletop (y=3..8, 6px deep!)
    c.hline(2, 29, 2, wd[0])
    c.vline(1, 3, 10, wd[0])
    c.vline(30, 3, 10, wd[0])

    # Tabletop cedar planks with warm wood grain & plank seam
    c.rect(2, 3, 29, 7, cd[4])
    c.hline(2, 28, 3, cd[5])
    c.vline(2, 3, 7, cd[5])
    c.hline(3, 29, 5, cd[3])  # horizontal plank seam
    for gx in (12, 16, 22):
        c.set(gx, 4, cd[3])
    c.vline(29, 3, 7, cd[3])

    # 1px crisp front bevel lip at y=8
    c.hline(2, 29, 8, cd[6])
    c.set(29, 8, cd[4])

    # Eave shadow + vertical wooden front apron (y=9..10)
    c.hline(2, 29, 9, wd[3])
    c.hline(3, 15, 9, wd[4])
    c.hline(2, 29, 10, wd[1])

    # --- Prop 1 (Left x=3..11): Vintage Japanese green dial scale + steel weighing pan ---
    c.rect(4, 6, 11, 7, cd[2])  # contact shadow
    # Wide curved stainless weighing pan on top (y=0..2)
    c.hline(4, 10, 0, st[2])
    c.hline(3, 11, 1, st[6])
    c.set(3, 1, cw[5])
    c.set(4, 1, wh[6])
    c.set(11, 1, st[3])
    c.hline(4, 10, 2, st[4])
    c.set(7, 2, st[2])
    # Scale teal-green housing (3/4 mini-box y=3..7)
    c.rect(5, 3, 10, 7, tl[2])
    c.hline(5, 10, 3, tl[4])
    c.vline(5, 3, 6, tl[3])
    c.vline(10, 3, 7, tl[0])
    c.hline(5, 10, 7, tl[0])
    # Round white dial plate (x=6..9, y=4..6) with red pointer needle
    c.rect(6, 4, 9, 6, wh[6])
    c.set(6, 4, cw[4])
    c.set(9, 6, cw[3])
    c.set(7, 5, rd[3])
    c.set(8, 4, rd[2])

    # --- Prop 2 (Center x=12..16): Trimming board & paring knife ---
    c.rect(12, 5, 16, 7, cr[4])
    c.hline(12, 15, 5, cr[6])
    c.hline(12, 16, 7, wd[2])
    c.set(13, 6, wd[1])   # dark handle
    c.set(14, 6, wh[6])   # gleaming steel blade
    c.set(15, 6, st[4])

    # --- Prop 3 (Right x=17..28): Plump Daikon radish & Carrots bundle with leafy tops ---
    c.hline(17, 28, 7, cd[2])
    c.hline(18, 27, 6, cd[2])

    # Crisp dark separation shadow behind white daikon so it pops off cedar top
    c.hline(18, 23, 2, wd[2])
    # Plump white Daikon root (x=17..23, y=3..5)
    c.hline(18, 22, 3, wh[6])
    c.hline(17, 22, 4, cw[5])
    c.hline(18, 22, 5, cw[3])
    c.set(16, 4, cw[4])   # tapered root tip
    c.set(22, 3, gr[4])   # pale green daikon neck
    c.set(23, 3, gr[3])
    c.set(23, 4, gr[2])

    # Lush leafy daikon & carrot greens spilling right/up (x=24..28, y=1..6)
    c.rect(24, 2, 27, 5, fl[3])
    c.set(25, 1, fl[5])
    c.set(26, 1, fl[4])
    c.set(24, 2, fl[6])
    c.set(27, 2, fl[4])
    c.set(28, 3, fl[2])
    c.set(25, 3, fl[5])
    c.set(26, 4, gr[3])
    c.set(28, 5, fl[1])
    c.set(24, 5, fl[2])

    # Two bright orange carrots nestled in front (x=18..24, y=5..7)
    c.hline(19, 24, 5, og[4])
    c.set(20, 5, og[5])
    c.set(21, 5, og[5])
    c.hline(18, 23, 6, og[3])
    c.set(17, 6, rd[3])
    c.set(19, 6, og[4])
    c.set(23, 6, rd[2])

    c.save("jp-in-sh-scale-table")


# ---------------------------------------------------------------------------
# 2. jp-in-sh-book-island (32x32) — 양면 서가(서점)
#    서점 가운데 섬 서가 2칸. 양면 책 선반에 위에 색 간판 띠. 벽 서가보다 낮다(1.4m).
# ---------------------------------------------------------------------------
def make_sh_book_island() -> None:
    c = Canvas(32, 32)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]
    ak = R["aka"]
    og = R["orange"]
    yl = R["yellow"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    md = R["midori"]
    pk = R["pink"]
    ink = R["ink"]

    # Ground shadow (bottom-right offset)
    c.hline(3, 30, 30, ink[0])
    c.vline(30, 10, 30, ink[0])

    # Low 1.4m island outer wooden frame (y=6..29, leaving y=0..3 open air)
    c.rect(2, 6, 29, 29, dw[1])
    c.set(2, 6, TRANSPARENT)
    c.set(29, 6, TRANSPARENT)

    # 3/4 Horizontal Wooden Top Deck of double-sided island (y=6..11, 6px deep!)
    c.rect(3, 7, 28, 10, cd[4])
    c.hline(3, 28, 7, cd[5])
    c.vline(3, 7, 10, cd[5])
    # Subtle natural wood grain along front top deck
    c.hline(4, 27, 9, cd[4])
    for gx in (6, 13, 19, 25):
        c.set(gx, 9, cd[3])
        c.set(gx + 1, 10, cd[5])

    # Far-side books peeking slightly behind center sign spine (double-sided cue!)
    back_books = [nv[3], rd[3], cr[4], tl[3], yl[3], ak[3], bl[3], md[4], pk[3], nv[4]]
    for i, col in enumerate(back_books):
        bx = 5 + i * 2
        c.set(bx, 5, dw[1])
        c.set(bx + 1, 5, dw[1])
        c.set(bx, 6, col)
        c.set(bx + 1, 6, col)

    # Center Category Sign Strip ("색 간판 띠") with chamfered top corners (y=3..8, x=4..27)
    c.rect(4, 3, 27, 8, dw[0])
    c.set(4, 3, TRANSPARENT)
    c.set(27, 3, TRANSPARENT)
    c.hline(5, 26, 4, cd[5])  # 3/4 top edge of wooden sign frame
    # Left section sign: warm terracotta/aka & Right section sign: deep bookstore teal
    c.rect(5, 5, 15, 7, ak[3])
    c.hline(5, 15, 5, ak[4])
    for gx in (7, 9, 12, 13):
        c.set(gx, 6, cr[6])
    c.vline(15, 5, 7, dw[1])
    c.rect(16, 5, 26, 7, tl[2])
    c.hline(16, 26, 5, tl[3])
    for gx in (18, 20, 21, 24):
        c.set(gx, 6, wh[6])
    # Cast shadow of center sign strip onto front wooden deck + one neat POP stack on left
    c.hline(4, 27, 8, cd[2])
    c.rect(7, 9, 10, 10, cr[5])
    c.set(7, 9, rd[4])
    c.set(11, 10, cd[2])

    # Crisp 1px front bevel lip of wooden top deck (y=11) + eave shadow (y=12)
    c.hline(2, 29, 11, cd[6])
    c.set(2, 11, dw[1])
    c.set(29, 11, dw[1])
    c.hline(3, 28, 12, dw[0])

    # Side wooden pilasters & center divider post
    c.rect(2, 12, 3, 28, cd[3])
    c.vline(2, 7, 29, dw[0])
    c.rect(28, 12, 29, 28, wd[3])
    c.vline(29, 7, 29, dw[0])
    c.rect(15, 12, 16, 27, cd[3])
    c.vline(16, 12, 27, wd[3])

    # --- Tier 1 (Upper book bay y=13..19, wooden shelf plank at y=20) ---
    c.rect(4, 13, 14, 19, dw[0])
    c.rect(17, 13, 27, 19, dw[0])

    t1_left = [
        (4, 14, nv[4], nv[2]),
        (5, 14, nv[3], cr[5]),
        (6, 15, rd[4], rd[2]),
        (7, 14, cr[5], cr[3]),
        (8, 14, tl[4], tl[2]),
        (9, 15, yl[4], og[3]),
    ]
    for bx, top_y, hi, mid in t1_left:
        c.vline(bx, top_y, 19, hi)
        c.set(bx, top_y + 2, cr[5] if hi != cr[5] else nv[2])
        c.set(bx, 19, mid)
    # Face-out book cover on display stand (x=11..14, y=14..19)
    c.rect(11, 14, 14, 19, cr[5])
    c.hline(11, 14, 14, cr[6])
    c.rect(12, 15, 13, 17, pk[3])
    c.set(12, 15, yl[4])

    # Right upper bay: face-out teal artbook + varied vertical spines
    c.rect(17, 14, 20, 19, tl[4])
    c.hline(17, 20, 14, tl[5])
    c.rect(18, 15, 19, 17, cr[5])
    t1_right = [
        (22, 15, og[4], og[2]),
        (23, 14, wh[5], wh[3]),
        (24, 14, ak[4], ak[2]),
        (25, 15, md[5], md[3]),
        (26, 14, nv[4], nv[2]),
        (27, 14, bl[4], bl[2]),
    ]
    for bx, top_y, hi, mid in t1_right:
        c.vline(bx, top_y, 19, hi)
        c.set(bx, top_y + 2, yl[4] if hi != wh[5] else rd[3])
        c.set(bx, 19, mid)

    # Middle shelf plank (y=20) + shadow (y=21)
    c.hline(4, 14, 20, cd[5])
    c.hline(17, 27, 20, cd[4])
    c.hline(4, 14, 21, dw[0])
    c.hline(17, 27, 21, dw[0])

    # --- Tier 2 (Lower book bay y=21..27, taller artbooks/encyclopedias) ---
    c.rect(4, 21, 14, 27, dw[0])
    c.rect(17, 21, 27, 27, dw[0])

    t2_left = [
        (4, 22, ak[4], ak[2]),
        (5, 22, ak[3], cr[4]),
        (6, 22, cr[5], cr[3]),
        (7, 23, md[5], md[3]),
        (8, 22, nv[4], nv[2]),
        (9, 22, nv[3], yl[4]),
        (10, 23, og[4], og[2]),
        (11, 22, bl[4], bl[2]),
        (12, 22, wh[5], wh[3]),
        (13, 23, pk[4], pk[2]),
        (14, 22, tl[3], tl[1]),
    ]
    for bx, top_y, hi, band in t2_left:
        c.vline(bx, top_y, 27, hi)
        c.set(bx, top_y + 2, band)
        c.set(bx, 27, dw[2])

    t2_right = [
        (17, 22, yl[4], og[3]),
        (18, 22, cr[5], rd[3]),
        (19, 23, tl[4], wh[5]),
        (20, 22, rd[4], cr[5]),
        (21, 22, nv[4], nv[2]),
        (22, 22, nv[3], bl[4]),
        (23, 23, md[4], cr[5]),
        (24, 22, pk[4], pk[2]),
    ]
    for bx, top_y, hi, band in t2_right:
        c.vline(bx, top_y, 27, hi)
        c.set(bx, top_y + 2, band)
        c.set(bx, 27, dw[2])
    # Horizontal stacked thick artbooks on lower right (x=25..27, y=24..27)
    c.hline(25, 27, 24, cr[5])
    c.hline(25, 27, 25, rd[3])
    c.hline(25, 27, 26, wh[5])
    c.hline(25, 27, 27, nv[3])

    # Bottom shelf lip (y=28) + dark recessed wooden kickplate (y=29)
    c.hline(3, 28, 28, cd[4])
    c.hline(3, 28, 29, wd[1])
    c.hline(2, 29, 29, dw[0])

    c.save("jp-in-sh-book-island")


# ---------------------------------------------------------------------------
# 3. jp-in-sh-bucket-row (32x32) — 꽃 양동이 줄
#    꽃집 뒷방 바닥에 한 줄로 놓인 양동이 네 개. 줄기가 길게 솟고 꽃이 크게 핀 것과 봉오리가 섞였다.
# ---------------------------------------------------------------------------
def draw_cylinder_bucket(
    c: Canvas,
    x0: int,
    y_top: int,
    w: int,
    h: int,
    ramp: list[tuple[int, int, int, int]],
    water_col: tuple[int, int, int, int],
) -> None:
    """Draw a 3/4 cylindrical florist bucket with a true 4px elliptical mouth & vertical shading."""
    c.hline(x0 + 1, x0 + w - 1, y_top + h, R["ink"][0])
    c.hline(x0 + 2, x0 + w, y_top + h + 1, R["ink"][0])

    for dy in range(2, h):
        y = y_top + dy
        inset = 1 if dy >= h - 3 else 0
        lx = x0 + inset
        rx = x0 + w - 1 - inset
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                c.set(x, y, ramp[0])
            else:
                rel = (x - lx) / max(1, (rx - lx))
                if rel < 0.28:
                    col = ramp[4]
                elif rel < 0.48:
                    col = ramp[5]
                elif rel < 0.75:
                    col = ramp[3]
                else:
                    col = ramp[1]
                if dy == (h // 2 + 1) and x not in (lx, rx):
                    col = ramp[2] if rel >= 0.6 else ramp[4]
                c.set(x, y, col)
    c.hline(x0 + 1, x0 + w - 2, y_top + h - 1, ramp[0])

    # 4px Elliptical 3/4 mouth at y_top .. y_top+3
    c.hline(x0 + 1, x0 + w - 2, y_top, ramp[3])
    c.set(x0, y_top + 1, ramp[0])
    c.set(x0 + w - 1, y_top + 1, ramp[0])
    c.hline(x0 + 1, x0 + w - 2, y_top + 1, water_col)
    c.hline(x0 + 1, x0 + w - 2, y_top + 2, water_col)
    c.set(x0, y_top + 2, ramp[0])
    c.set(x0 + w - 1, y_top + 2, ramp[0])
    c.hline(x0 + 1, x0 + w - 2, y_top + 3, ramp[5])
    c.set(x0 + w - 2, y_top + 3, ramp[3])


def make_sh_bucket_row() -> None:
    c = Canvas(32, 32)
    st = R["steel"]
    kr = R["kuro"]
    md = R["midori"]
    fl = R["foliage"]
    gr = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    ak = R["aka"]
    pk = R["pink"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]

    # Four cylindrical buckets in a row across back-room floor
    draw_cylinder_bucket(c, 1, 18, 7, 11, st, tl[0])
    draw_cylinder_bucket(c, 8, 19, 8, 11, kr, fl[0])
    draw_cylinder_bucket(c, 16, 18, 7, 11, st, tl[0])
    draw_cylinder_bucket(c, 23, 19, 8, 11, md, fl[0])

    # --- Bucket 1 (x=1..7): Tall Sunflowers (1 large open bloom + 2 angled stems & buds + broad leaves) ---
    for y in range(7, 20):
        c.set(4, y, fl[4])
    for x, y in [(3, 19), (3, 18), (3, 17), (3, 16), (2, 15), (2, 14), (2, 13), (3, 12), (3, 11), (3, 10)]:
        c.set(x, y, fl[2])
    for x, y in [(5, 19), (5, 18), (6, 17), (6, 16), (6, 15), (6, 14), (6, 13), (6, 12), (6, 11), (6, 10)]:
        c.set(x, y, fl[3])
    # Broad sunflower leaves arching out at mid-stem & bucket mouth
    c.rect(1, 15, 2, 16, fl[4])
    c.set(1, 15, fl[5])
    c.rect(5, 13, 7, 14, fl[4])
    c.set(7, 14, fl[2])
    c.set(2, 17, fl[3])
    c.set(6, 18, fl[2])
    # Large open sunflower at (3..4, 5..6)
    for dx, dy in [(-1, -2), (0, -2), (1, -2), (-2, -1), (2, -1), (-2, 0), (2, 0), (-1, 1), (0, 1), (1, 1)]:
        c.set(4 + dx, 6 + dy, yl[4] if dx <= 0 and dy <= 0 else yl[3])
    c.set(3, 4, yl[5])
    c.rect(3, 5, 4, 6, og[1])
    c.set(4, 6, R["wood"][1])
    # Two sunflower buds (one upper-right, one mid-left)
    c.set(6, 8, yl[5])
    c.set(7, 8, yl[3])
    c.set(6, 9, fl[4])
    c.set(7, 9, fl[2])
    c.set(2, 9, yl[4])
    c.set(2, 10, fl[4])

    # --- Bucket 2 (x=8..15): Long-stemmed Red Roses (2 open blooms + 3 buds + serrated rose leaves) ---
    for y in range(6, 21):
        c.set(12, y, fl[4])
    for x, y in [(10, 20), (10, 19), (10, 18), (10, 17), (10, 16), (10, 15), (10, 14), (10, 13), (10, 12), (10, 11), (10, 10), (10, 9)]:
        c.set(x, y, fl[3])
    for x, y in [(13, 20), (13, 19), (13, 18), (14, 17), (14, 16), (14, 15), (14, 14), (14, 13), (14, 12), (14, 11)]:
        c.set(x, y, fl[2])
    # Rose leaves branching naturally
    c.set(9, 16, fl[4])
    c.set(8, 15, fl[5])
    c.set(11, 14, fl[5])
    c.set(11, 17, fl[2])
    c.set(14, 18, fl[3])
    c.set(15, 14, fl[3])
    # Big open crimson rose #1 at (12, 5)
    c.rect(11, 4, 13, 6, rd[3])
    c.set(11, 4, rd[5])
    c.set(12, 4, rd[4])
    c.set(12, 5, rd[1])
    c.set(13, 6, rd[1])
    c.set(10, 5, rd[4])
    # Open rose #2 at (10, 8)
    c.rect(9, 7, 11, 9, ak[4])
    c.set(9, 7, rd[5])
    c.set(10, 8, rd[1])
    # Tight crimson rose buds at (14, 9..10) and (13, 12..13)
    c.set(14, 9, rd[5])
    c.set(14, 10, rd[3])
    c.set(15, 10, fl[3])
    c.set(13, 12, rd[4])
    c.set(13, 13, fl[4])

    # --- Bucket 3 (x=16..22): Tall Pink/White Oriental Lilies (big star bloom + 3 pointed buds) ---
    for y in range(7, 20):
        c.set(19, y, fl[4])
    for y in range(10, 20):
        c.set(18, y, gr[3])
    for x, y in [(20, 19), (20, 18), (21, 17), (21, 16), (21, 15), (21, 14), (21, 13), (21, 12), (21, 11), (21, 10), (21, 9), (21, 8), (21, 7), (21, 6)]:
        c.set(x, y, fl[3])
    # Slender lance-shaped lily leaves arching sideways
    c.set(17, 16, gr[4])
    c.set(16, 15, gr[5])
    c.set(17, 13, fl[4])
    c.set(20, 14, fl[5])
    c.set(22, 13, fl[3])
    c.set(22, 16, fl[2])
    # Large open pink-and-white star lily at (18..20, 7..10)
    c.set(18, 6, wh[6])
    c.set(17, 8, wh[6])
    c.set(16, 8, pk[4])
    c.set(20, 8, wh[5])
    c.set(18, 10, pk[4])
    c.rect(18, 7, 19, 9, pk[4])
    c.set(18, 7, pk[5])
    c.set(19, 8, yl[4])
    # Pointed pink lily buds at (21, 3..5), (17, 4..5), and (22, 10..11)
    c.set(21, 3, pk[5])
    c.set(21, 4, pk[3])
    c.set(22, 4, pk[2])
    c.set(21, 5, gr[4])
    c.set(17, 4, pk[5])
    c.set(17, 5, gr[3])
    c.set(18, 5, fl[3])
    c.set(22, 10, pk[4])
    c.set(22, 11, fl[4])

    # --- Bucket 4 (x=23..30): Blue Hydrangea + Tall Delphinium spikes & buds + Eucalyptus ---
    for y in range(8, 21):
        c.set(26, y, fl[4])
    for y in range(9, 21):
        c.set(28, y, fl[3])
    for y in range(12, 21):
        c.set(25, y, md[4])
    # Silvery eucalyptus leaves
    c.set(24, 16, md[5])
    c.set(23, 15, md[6])
    c.set(24, 13, md[5])
    c.set(27, 15, fl[5])
    c.set(29, 16, md[4])
    c.set(30, 15, md[3])
    # Lush blue hydrangea head at (24..27, 7..10)
    c.rect(24, 7, 27, 10, bl[3])
    c.set(24, 7, bl[5])
    c.set(25, 7, R["coolwhite"][5])
    c.set(26, 8, bl[4])
    c.set(25, 9, nv[3])
    c.set(27, 10, nv[2])
    c.set(24, 10, bl[2])
    # Tall vertical delphinium flower spike & top buds at (28..29, 3..9)
    c.set(28, 3, fl[5])
    c.set(28, 4, bl[5])
    c.set(29, 5, bl[4])
    c.set(28, 6, nv[4])
    c.set(29, 7, bl[3])
    c.set(30, 8, nv[3])
    c.set(29, 11, bl[4])  # lower side floret bud

    c.save("jp-in-sh-bucket-row")


# ---------------------------------------------------------------------------
# 4. jp-in-sh-drug-island (32x32) — 약 섬 선반
#    약국 가운데 양면 섬 선반 2칸. 위에 초록 간판 띠, 약 상자가 3단.
# ---------------------------------------------------------------------------
def make_sh_drug_island() -> None:
    c = Canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gr = R["green"]
    bl = R["blue"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    ink = R["ink"]

    # Ground shadow
    c.hline(3, 30, 30, ink[0])
    c.vline(30, 9, 30, ink[0])

    # White metal pharmacy gondola body (x=2..29, y=5..29)
    c.rect(2, 5, 29, 29, st[0])
    c.set(2, 5, TRANSPARENT)
    c.set(29, 5, TRANSPARENT)

    # Far-side top medicine caps peeking behind the green sign strip (double-sided cue)
    for bx, col in [(5, bl[4]), (8, wh[5]), (11, og[4]), (19, gr[4]), (22, wh[5]), (25, pk[4])]:
        c.rect(bx, 5, bx + 1, 6, col)

    # 3/4 Horizontal Metal Top Deck (y=6..10, 5px deep)
    c.rect(3, 6, 28, 9, cw[4])
    c.hline(3, 28, 6, wh[6])
    c.vline(3, 6, 9, wh[6])
    c.hline(15, 16, 8, cw[3])  # center top seam

    # Double-sided Green Pharmacy Header Sign Strip ("위에 초록 간판 띠") with chamfered corners
    c.rect(4, 3, 27, 7, gr[0])
    c.set(4, 3, TRANSPARENT)
    c.set(27, 3, TRANSPARENT)
    c.hline(5, 26, 3, gr[4])
    c.rect(5, 4, 26, 6, gr[2])
    c.hline(5, 26, 4, gr[3])
    # Crisp white pharmacy cross (+) on left + category ticks
    c.set(7, 4, wh[6])
    c.hline(6, 8, 5, wh[6])
    c.set(7, 6, wh[6])
    for gx in (11, 12, 14, 15, 19, 21, 22, 24):
        c.set(gx, 5, wh[6])
    c.vline(17, 4, 6, gr[1])
    # Cast shadow of green sign onto white metal top deck + neat promo vitamin tray on right
    c.hline(4, 27, 8, cw[2])
    c.rect(21, 8, 25, 9, yl[4])
    c.hline(21, 25, 8, yl[5])

    # Front lip of 3/4 top shelf (y=10)
    c.hline(2, 29, 10, wh[6])
    c.set(2, 10, st[1])
    c.set(29, 10, st[1])

    # Side metal uprights & center divider post
    c.rect(2, 11, 3, 28, cw[3])
    c.vline(2, 6, 29, st[0])
    c.rect(28, 11, 29, 28, cw[2])
    c.vline(29, 6, 29, st[0])
    c.rect(15, 11, 16, 27, cw[3])
    c.vline(16, 11, 27, st[2])

    def draw_med_tier(y_back: int, y_shelf: int, left_boxes: list, right_boxes: list) -> None:
        c.rect(4, y_back, 14, y_shelf - 1, st[1])
        c.rect(17, y_back, 27, y_shelf - 1, st[1])
        c.hline(4, 14, y_back, st[0])
        c.hline(17, 27, y_back, st[0])

        for bx, bw, bh, body_c, sh_c, band_c in left_boxes + right_boxes:
            top = y_shelf - bh
            c.rect(bx, top, bx + bw - 1, y_shelf - 1, body_c)
            # Right 1px box depth shading so each medicine box has 3D crispness
            if bw >= 3:
                c.vline(bx + bw - 1, top + 1, y_shelf - 1, sh_c)
            c.hline(bx, bx + bw - 1, top, band_c)
            if bh >= 4 and bw >= 2:
                c.set(bx, top + 2, band_c)

        c.hline(4, 14, y_shelf, wh[5])
        c.hline(17, 27, y_shelf, cw[4])
        for tx in (5, 9, 12, 18, 22, 25):
            c.set(tx, y_shelf, yl[4])

    # Tier 1 (y=11..15, shelf lip y=16)
    draw_med_tier(
        11,
        16,
        left_boxes=[
            (4, 3, 4, wh[6], cw[3], bl[3]),
            (8, 3, 4, wh[6], cw[3], og[3]),
            (12, 2, 3, cw[5], cw[3], tl[3]),
        ],
        right_boxes=[
            (17, 3, 4, wh[6], cw[3], gr[3]),
            (21, 2, 4, yl[4], yl[3], rd[3]),
            (24, 3, 4, wh[6], cw[3], bl[4]),
        ],
    )

    # Tier 2 (y=17..21, shelf lip y=22)
    draw_med_tier(
        17,
        22,
        left_boxes=[
            (4, 2, 4, og[4], og[3], wh[6]),
            (7, 3, 4, wh[6], cw[3], rd[3]),
            (11, 3, 4, wh[6], cw[3], gr[3]),
        ],
        right_boxes=[
            (17, 3, 4, wh[6], cw[3], pk[3]),
            (21, 3, 4, tl[4], tl[2], wh[6]),
            (25, 2, 4, wh[6], cw[3], yl[3]),
        ],
    )

    # Tier 3 (y=23..27, base shelf y=28)
    draw_med_tier(
        23,
        28,
        left_boxes=[
            (4, 4, 4, wh[6], cw[3], bl[3]),
            (9, 5, 4, cw[5], cw[3], gr[2]),
        ],
        right_boxes=[
            (17, 4, 4, R["cream"][5], R["cream"][3], og[3]),
            (22, 5, 4, wh[6], cw[3], tl[3]),
        ],
    )

    # Recessed dark steel kickplate at y=29
    c.hline(3, 28, 29, st[1])
    c.set(2, 29, st[0])
    c.set(29, 29, st[0])

    c.save("jp-in-sh-drug-island")


# ---------------------------------------------------------------------------
# 5. jp-in-sh-flower-buckets (32x32) — 꽃 양동이 계단
#    꽃집 앞 3단 계단 진열 2칸. 단마다 양철 양동이와 색색 꽃 덩이, 줄기가 보인다. 뒤가 높고 앞이 낮다.
# ---------------------------------------------------------------------------
def draw_organic_bouquet_bucket(
    c: Canvas,
    bx: int,
    by: int,
    bw: int,
    bh: int,
    petals: list[tuple[int, int, tuple[int, int, int, int]]],
    wrap_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw a galvanized tin bucket with visible green stems and an organic cluster of distinct blossoms."""
    st = R["steel"]
    fl = R["foliage"]
    gr = R["green"]

    # Galvanized tin bucket cylinder
    for dy in range(1, bh):
        y = by + dy
        for x in range(bx, bx + bw):
            if x == bx or x == bx + bw - 1:
                c.set(x, y, st[1])
            elif x == bx + 1:
                c.set(x, y, st[4])
            elif x == bx + 2:
                c.set(x, y, st[6])
            elif x == bx + bw - 2:
                c.set(x, y, st[2])
            else:
                c.set(x, y, st[3])
    c.hline(bx + 1, bx + bw - 2, by + bh - 1, st[0])
    # Curved elliptical tin mouth rim (by..by+1)
    c.hline(bx + 1, bx + bw - 2, by + 1, st[5])
    c.hline(bx + 1, bx + bw - 2, by, fl[0])

    # Optional kraft/white bouquet sleeve cone flaring slightly at bucket top
    if wrap_col is not None:
        c.set(bx, by - 1, wrap_col)
        c.set(bx + bw - 1, by - 1, wrap_col)

    # Visible lush green stems & foliage rising out of bucket mouth (by-2 .. by)
    for sx in range(bx + 1, bx + bw - 1):
        c.set(sx, by, fl[2] if sx % 2 == 0 else gr[3])
        c.set(sx, by - 1, fl[4] if sx % 2 == 1 else fl[3])
        c.set(sx, by - 2, fl[3] if sx % 2 == 0 else fl[1])
    c.set(bx, by - 2, fl[4])
    c.set(bx + bw - 1, by - 2, fl[2])

    # Organic hand-placed blossom cluster
    for dx, dy, col in petals:
        c.set(bx + dx, by + dy, col)


def make_sh_flower_buckets() -> None:
    c = Canvas(32, 32)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    fl = R["foliage"]
    rd = R["red"]
    ak = R["aka"]
    pk = R["pink"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    ink = R["ink"]

    # Ground shadow under stepped stand
    c.hline(2, 30, 30, ink[0])
    c.hline(3, 30, 31, ink[0])

    # Stepped wooden rack: Tier 3 (back, x=3..28), Tier 2 (mid, x=2..29), Tier 1 (front, x=1..30)
    # Note: symmetric stepped rack width (1px wider per lower front step) shows unmistakable 3-step structure!
    c.rect(3, 7, 28, 13, dw[0])
    c.rect(2, 14, 29, 21, dw[0])
    c.rect(1, 21, 30, 29, dw[0])

    # --- Tier 3 (Back / Highest Step, x=3..28): step plank at y=12..13, 4 varied tin buckets ---
    c.vline(3, 7, 13, cd[3])
    c.vline(28, 7, 13, wd[2])
    c.hline(3, 28, 12, cd[5])
    c.hline(3, 28, 13, wd[2])

    # T3-1 (x=4..9): Crimson roses cluster (varied heights)
    draw_organic_bouquet_bucket(
        c, 4, 8, 6, 4,
        petals=[
            (1, -5, rd[5]), (2, -5, rd[4]), (4, -4, rd[5]),
            (0, -4, rd[4]), (1, -4, rd[2]), (2, -4, rd[3]), (3, -4, fl[4]), (4, -3, rd[3]), (5, -3, rd[2]),
            (1, -3, rd[3]), (2, -3, ak[4]), (3, -3, rd[1]), (4, -2, rd[1]),
        ],
    )
    # T3-2 (x=10..15): Tall sunny yellow mimosa/sunflowers
    draw_organic_bouquet_bucket(
        c, 10, 8, 6, 4,
        petals=[
            (2, -6, yl[5]), (3, -6, yl[4]),
            (1, -5, yl[5]), (2, -5, og[2]), (3, -5, yl[3]), (4, -5, yl[5]),
            (0, -4, yl[4]), (1, -4, yl[3]), (2, -4, fl[4]), (3, -4, yl[4]), (4, -4, og[3]), (5, -4, yl[3]),
            (1, -3, yl[4]), (3, -3, yl[3]), (4, -3, fl[3]),
        ],
    )
    # T3-3 (x=16..21): Crisp white baby's breath & lilies in kraft wrap
    draw_organic_bouquet_bucket(
        c, 16, 8, 6, 4,
        petals=[
            (1, -5, wh[6]), (3, -6, wh[6]), (4, -5, cw[5]),
            (0, -4, wh[6]), (1, -4, yl[4]), (2, -5, wh[5]), (3, -4, wh[6]), (4, -4, yl[4]), (5, -4, cw[4]),
            (1, -3, cw[5]), (2, -3, wh[6]), (3, -3, cw[3]), (4, -3, wh[5]),
        ],
        wrap_col=cd[5],
    )
    # T3-4 (x=22..27): Soft sakura pink carnations
    draw_organic_bouquet_bucket(
        c, 22, 8, 6, 4,
        petals=[
            (1, -5, pk[5]), (2, -5, pk[4]), (4, -5, pk[5]),
            (0, -4, pk[4]), (1, -4, pk[3]), (2, -4, wh[6]), (3, -4, pk[4]), (4, -4, pk[2]), (5, -3, pk[2]),
            (1, -3, pk[3]), (2, -3, pk[2]), (3, -3, fl[4]), (4, -3, pk[3]),
        ],
    )

    # --- Tier 2 (Middle Step, x=2..29): staggered 4 tin buckets (offset 1px & varied widths), step plank y=20 ---
    c.vline(2, 14, 21, cd[4])
    c.vline(29, 14, 21, wd[2])
    c.hline(2, 29, 19, cd[4])  # visible 3/4 horizontal wooden step surface!
    c.hline(2, 29, 20, cd[5])
    c.hline(2, 29, 21, wd[2])

    # T2-1 (x=3..8): Bright orange gerbera daisies
    draw_organic_bouquet_bucket(
        c, 3, 15, 6, 5,
        petals=[
            (1, -5, og[5]), (2, -5, og[4]), (4, -4, yl[5]),
            (0, -4, og[4]), (1, -4, rd[2]), (2, -4, og[5]), (3, -4, og[4]), (4, -3, og[3]), (5, -3, rd[2]),
            (1, -3, og[3]), (2, -3, fl[4]), (3, -3, yl[4]),
        ],
    )
    # T2-2 (x=9..15, wider 7px bucket): Lush blue & lavender hydrangeas
    draw_organic_bouquet_bucket(
        c, 9, 15, 7, 5,
        petals=[
            (1, -5, bl[5]), (2, -5, cw[5]), (3, -5, bl[4]), (4, -5, bl[5]),
            (1, -4, bl[4]), (2, -4, bl[3]), (3, -4, nv[3]), (4, -4, cw[5]), (5, -4, bl[3]),
            (0, -3, bl[4]), (1, -3, nv[3]), (2, -3, bl[4]), (3, -3, bl[3]), (4, -3, nv[2]), (5, -3, bl[2]),
        ],
    )
    # T2-3 (x=17..22): Coral-pink tulips (upright cup blooms)
    draw_organic_bouquet_bucket(
        c, 17, 15, 6, 5,
        petals=[
            (1, -5, pk[5]), (3, -6, ak[5]), (4, -4, pk[5]),
            (1, -4, ak[4]), (2, -4, fl[4]), (3, -5, ak[4]), (4, -3, ak[3]),
            (0, -3, pk[4]), (1, -3, ak[2]), (3, -4, rd[2]), (5, -3, fl[3]),
        ],
        wrap_col=wh[5],
    )
    # T2-4 (x=23..28): Mint/teal & white asters
    draw_organic_bouquet_bucket(
        c, 23, 15, 6, 5,
        petals=[
            (1, -5, wh[6]), (2, -5, tl[5]), (4, -5, tl[4]),
            (0, -4, tl[5]), (1, -4, yl[4]), (2, -4, tl[3]), (3, -4, wh[6]), (4, -4, yl[4]), (5, -4, tl[3]),
            (1, -3, tl[4]), (2, -3, fl[4]), (3, -3, tl[3]), (4, -3, tl[2]),
        ],
    )

    # --- Tier 1 (Front / Lowest Step, x=1..30): visible 3/4 step plank y=26..28, tall front tin buckets ---
    c.vline(1, 21, 29, dw[0])
    c.vline(2, 21, 29, cd[4])
    c.vline(29, 21, 29, wd[2])
    c.vline(30, 21, 29, dw[0])
    c.hline(2, 28, 26, cd[4])
    c.hline(2, 28, 27, cd[6])
    c.set(29, 26, wd[2])
    c.set(29, 27, wd[3])
    c.hline(2, 29, 28, wd[3])
    c.hline(1, 30, 29, ink[0])
    c.rect(2, 28, 4, 29, cd[3])
    c.rect(27, 28, 29, 29, wd[2])

    # T1-1 (x=2..8, 7px bucket): Fluffy pink peonies
    draw_organic_bouquet_bucket(
        c, 2, 22, 7, 6,
        petals=[
            (1, -5, pk[5]), (2, -5, wh[6]), (4, -5, pk[5]), (5, -4, pk[4]),
            (1, -4, pk[4]), (2, -4, pk[3]), (3, -4, pk[5]), (4, -4, pk[3]), (5, -3, pk[2]),
            (0, -3, pk[4]), (1, -3, pk[2]), (2, -3, fl[4]), (3, -3, pk[4]), (4, -3, pk[2]),
        ],
    )
    # T1-2 (x=9..14): Scarlet & orange poppies
    draw_organic_bouquet_bucket(
        c, 9, 22, 6, 6,
        petals=[
            (1, -5, rd[5]), (3, -5, og[5]),
            (0, -4, rd[4]), (1, -4, dw[1]), (2, -4, rd[3]), (3, -4, og[4]), (4, -4, rd[4]),
            (1, -3, rd[3]), (2, -3, fl[4]), (3, -3, rd[2]), (4, -3, ak[2]),
        ],
    )
    # T1-3 (x=15..21, 7px bucket): Golden sunflowers & chamomile
    draw_organic_bouquet_bucket(
        c, 15, 22, 7, 6,
        petals=[
            (1, -5, yl[5]), (2, -5, yl[4]), (4, -5, wh[6]), (5, -5, yl[5]),
            (0, -4, yl[4]), (1, -4, wd[2]), (2, -4, yl[5]), (3, -4, fl[4]), (4, -4, yl[4]), (5, -4, og[3]),
            (1, -3, yl[3]), (2, -3, og[3]), (4, -3, wh[5]), (5, -3, yl[3]),
        ],
    )
    # T1-4 (x=22..28, 7px bucket): Lavender-pink & cream sweetpea bouquet in kraft paper
    draw_organic_bouquet_bucket(
        c, 22, 22, 7, 6,
        petals=[
            (2, -5, wh[6]), (3, -5, pk[5]), (5, -4, cr[6]),
            (1, -4, cr[6]), (2, -4, pk[4]), (3, -4, wh[5]), (4, -4, pk[4]), (5, -3, pk[2]),
            (1, -3, pk[3]), (2, -3, cr[5]), (3, -3, fl[4]), (4, -3, pk[3]),
        ],
        wrap_col=cr[4],
    )

    c.save("jp-in-sh-flower-buckets")


# ---------------------------------------------------------------------------
# 6. jp-in-sh-veg-stand (32x32) — 채소 경사 진열대
#    채소가게 3단 경사 진열대 2칸. 뒤 단이 높고 앞 단이 낮아 입구 쪽으로 쏟아져 나온다.
#    광주리마다 초록·빨강·주황 채소 덩이.
# ---------------------------------------------------------------------------
def draw_woven_basket(c: Canvas, x1: int, y1: int, x2: int, y2: int) -> None:
    """Draw a slanted woven straw/cedar produce basket rim and front weave."""
    sw = R["straw"]
    wd = R["wood"]
    c.rect(x1, y1, x2, y2, wd[1])
    for x in range(x1, x2 + 1):
        c.set(x, y2 - 1, sw[4] if x % 2 == 0 else sw[3])
        c.set(x, y2, sw[2] if x % 2 == 0 else sw[3])


def make_sh_veg_stand() -> None:
    c = Canvas(32, 32)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sw = R["straw"]
    fl = R["foliage"]
    gr = R["green"]
    rd = R["red"]
    ak = R["aka"]
    og = R["orange"]
    yl = R["yellow"]
    nv = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    ink = R["ink"]

    # Ground shadow
    c.hline(2, 30, 30, ink[0])
    c.vline(30, 7, 30, ink[0])

    # Sturdy wooden yaoya rack frame (x=1..29, y=2..29) with 5px 3/4 wooden top canopy rail (y=2..6)
    c.rect(1, 2, 29, 29, dw[0])
    c.set(1, 2, TRANSPARENT)
    c.set(29, 2, TRANSPARENT)
    # 5px 3/4 horizontal wooden top header board (y=3..6 + lip)
    c.rect(2, 3, 28, 5, cd[4])
    c.hline(2, 28, 3, cd[5])
    c.hline(2, 28, 5, cd[6])  # crisp front lip of top wooden rail
    c.hline(2, 28, 6, wd[2])

    # Vertical wooden side rails
    c.vline(2, 4, 28, cd[4])
    c.vline(28, 4, 28, wd[3])

    # --- Tier 3 (High Rear Slanted Row y=6..12): 3 woven baskets ---
    draw_woven_basket(c, 3, 6, 10, 12)
    draw_woven_basket(c, 12, 6, 19, 12)
    draw_woven_basket(c, 21, 6, 27, 12)
    # Basket 3A (Left): Plump green cabbages / hakusai heads
    for cx, cy in [(4, 7), (7, 7), (5, 9), (8, 9)]:
        c.rect(cx, cy, cx + 1, cy + 1, fl[5])
        c.set(cx, cy, fl[6])
        c.set(cx + 1, cy + 1, fl[3])
    # Basket 3B (Center): Ripe red tomatoes with green stems + tiny clipped yaoya price tag
    for tx, ty in [(13, 7), (16, 7), (12, 9), (15, 8), (17, 9)]:
        c.rect(tx, ty, tx + 1, ty + 1, rd[3])
        c.set(tx, ty, rd[5])
        c.set(tx + 1, ty, fl[4])
    c.rect(17, 6, 19, 7, cr[6])
    c.set(18, 6, rd[3])
    # Basket 3C (Right): Sweet yellow corn / citrus mound
    for yx, yy in [(22, 7), (25, 7), (21, 9), (24, 9)]:
        c.rect(yx, yy, yx + 1, yy + 1, yl[4])
        c.set(yx, yy, yl[5])
        c.set(yx + 1, yy + 1, og[3])

    # Wooden batten divider lip at y=13
    c.hline(2, 28, 13, cd[5])

    # --- Tier 2 (Middle Slanted Row y=14..20): spilling forward! ---
    draw_woven_basket(c, 3, 14, 10, 20)
    draw_woven_basket(c, 12, 14, 19, 20)
    draw_woven_basket(c, 21, 14, 27, 20)
    # Basket 2A (Left): Bright orange carrots & mini pumpkins + price card
    for ox, oy in [(3, 15), (6, 15), (4, 17), (7, 17)]:
        c.rect(ox, oy, ox + 2, oy + 1, og[4])
        c.set(ox, oy, og[5])
        c.set(ox + 2, oy, fl[4])
        c.set(ox + 1, oy + 1, og[2])
    c.rect(8, 13, 10, 14, cr[6])
    c.set(9, 13, rd[3])
    # Basket 2B (Center): Crisp green broccoli crowns & spinach bunches
    for gx, gy in [(12, 15), (15, 14), (17, 15), (13, 17), (16, 17)]:
        c.rect(gx, gy, gx + 1, gy + 1, fl[3])
        c.set(gx, gy, fl[5])
        c.set(gx + 1, gy + 1, fl[1])
    # Basket 2C (Right): Glossy red bell peppers / apples
    for rx, ry in [(21, 15), (24, 15), (22, 17), (25, 17)]:
        c.rect(rx, ry, rx + 1, ry + 1, ak[4])
        c.set(rx, ry, rd[5])
        c.set(rx + 1, ry + 1, rd[1])

    # Wooden batten divider lip at y=21
    c.hline(2, 28, 21, cd[5])

    # --- Tier 1 (Lowest Front Row y=22..27): jutting forward toward entrance ---
    draw_woven_basket(c, 3, 22, 10, 27)
    draw_woven_basket(c, 12, 22, 19, 27)
    draw_woven_basket(c, 21, 22, 27, 27)
    # Basket 1A (Left): Diagonal tapered white Daikon radishes & green negi leeks spilling over front!
    c.set(4, 25, wh[6])
    c.set(5, 24, wh[6])
    c.set(6, 23, cw[5])
    c.set(7, 22, gr[4])
    c.set(8, 22, fl[5])
    c.set(5, 26, cw[4])
    c.set(6, 25, wh[6])
    c.set(7, 24, cw[4])
    c.set(8, 23, gr[4])
    c.set(9, 22, fl[4])
    c.set(3, 24, fl[4])
    c.set(4, 23, gr[4])
    c.set(9, 24, fl[3])
    # Basket 1B (Center): Earthy golden potatoes & onions
    for px, py in [(13, 22), (16, 22), (12, 24), (15, 24), (17, 24)]:
        c.rect(px, py, px + 1, py + 1, sw[4])
        c.set(px, py, cr[5])
        c.set(px + 1, py + 1, cd[2])
    # Basket 1C (Right): Rounded deep purple eggplants + bright orange persimmons
    c.rect(21, 23, 23, 25, nv[2])
    c.set(22, 22, fl[3])
    c.set(21, 23, nv[5])  # glossy eggplant specular oval
    c.set(22, 23, nv[4])
    c.set(23, 25, nv[1])
    c.rect(24, 23, 26, 25, og[4])
    c.set(24, 23, og[5])
    c.set(25, 22, fl[4])
    c.set(26, 25, rd[3])

    # Front wooden retain rail (y=27) + sturdy wooden legs & under-stand shadow (y=28..29)
    c.hline(2, 28, 27, cd[6])
    c.hline(2, 28, 28, wd[3])
    c.rect(5, 29, 12, 29, ink[0])
    c.rect(18, 29, 25, 29, ink[0])
    c.rect(2, 28, 4, 29, cd[3])
    c.rect(13, 28, 17, 29, wd[2])
    c.rect(26, 28, 28, 29, wd[2])

    c.save("jp-in-sh-veg-stand")


# ---------------------------------------------------------------------------
# 7. jp-in-shower-faucet (16x16) — 샤워·수전
#    벽 걸이 샤워 수전 — 수도꼭지 두 개와 샤워 헤드가 달린 봉. 욕실 벽면 윗줄(욕조 위).
# ---------------------------------------------------------------------------
def make_shower_faucet() -> None:
    c = Canvas(16, 16)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]
    bl = R["blue"]

    # Vertical chrome slide bar ("봉") on x=10..11, y=1..11 with wall mounting brackets
    c.rect(9, 1, 12, 2, st[1])
    c.set(10, 1, wh[6])
    c.set(11, 1, st[4])
    c.rect(9, 7, 12, 8, st[1])
    c.set(10, 7, cw[5])
    for y in range(2, 11):
        c.set(10, y, wh[6] if y < 6 else cw[5])
        c.set(11, y, st[3])
        c.set(12, y, st[0])

    # Sleek angled chrome shower head ("샤워 헤드") on top cradle (x=5..10, y=1..5)
    c.hline(6, 8, 0, st[0])
    c.set(5, 1, st[0])
    c.hline(6, 8, 1, wh[6])
    c.set(9, 1, st[1])
    c.set(5, 2, st[0])
    c.set(6, 2, cw[5])
    c.set(7, 2, st[3])  # dark spray plate
    c.set(8, 2, cw[5])
    c.set(9, 2, st[4])
    c.set(6, 3, st[1])
    c.set(7, 3, st[2])
    c.set(8, 3, cw[4])  # wand handle leading into hose
    c.set(9, 4, st[4])

    # Flexible silver shower hose looping cleanly down-right to mixer bottom
    hose_pts = [
        (12, 4, st[3]),
        (13, 5, cw[4]),
        (13, 6, st[4]),
        (13, 7, cw[4]),
        (13, 8, st[3]),
        (13, 9, st[4]),
        (13, 10, st[3]),
        (12, 11, cw[4]),
        (11, 12, st[4]),
        (10, 13, st[3]),
        (9, 13, st[2]),
    ]
    for hx, hy, hc in hose_pts:
        c.set(hx, hy, hc)
        if c.get(hx + 1, hy) == TRANSPARENT:
            c.set(hx + 1, hy, st[0])
    c.hline(9, 11, 14, st[0])

    # Horizontal wall-mounted chrome mixer body + TWO faucet taps ("수도꼭지 두 개", x=1..10, y=8..14)
    c.rect(1, 9, 10, 13, st[0])
    c.set(1, 9, TRANSPARENT)
    c.hline(2, 9, 10, wh[6])
    c.hline(2, 9, 11, cw[4])
    c.hline(2, 9, 12, st[3])

    # Left Hot Faucet Tap (x=2..3, y=8..10) with crisp red dot
    c.hline(2, 3, 7, st[0])
    c.rect(2, 8, 3, 9, wh[6])
    c.set(1, 8, st[0])
    c.set(4, 8, st[1])
    c.set(2, 10, rd[4])
    c.set(3, 9, st[4])

    # Right Cold Faucet Tap (x=8..9, y=8..10) with crisp blue dot
    c.hline(8, 9, 7, st[0])
    c.rect(8, 8, 9, 9, wh[6])
    c.set(7, 8, st[1])
    c.set(8, 10, bl[4])
    c.set(9, 9, st[4])

    # Downward central bath spout (x=5..6, y=12..14)
    c.set(5, 12, wh[6])
    c.set(6, 12, st[4])
    c.set(5, 13, cw[4])
    c.set(6, 13, st[2])
    c.set(4, 13, st[0])
    c.set(7, 13, st[0])
    c.set(5, 14, st[0])
    c.set(6, 14, st[0])

    c.save("jp-in-shower-faucet")


# ---------------------------------------------------------------------------
# 8. jp-in-sofa-e (16x48) — 소파(동향)
#    2인 소파 옆모습(1×2). 동쪽을 보고 앉는다. 등받이 세로띠가 서쪽, 좌석 윗면이 길게 보인다.
# ---------------------------------------------------------------------------
def make_sofa_e() -> None:
    c = Canvas(16, 48)
    md = R["midori"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    og = R["orange"]
    ink = R["ink"]

    # Ground shadow (bottom-right offset)
    c.hline(2, 14, 46, ink[0])
    c.hline(3, 14, 45, ink[0])
    c.vline(14, 18, 45, ink[0])

    # Tapered oak/cedar legs (y=43..45)
    c.rect(2, 43, 4, 45, wd[0])
    c.vline(3, 43, 45, cd[4])
    c.set(4, 43, cd[2])
    c.rect(11, 43, 13, 45, wd[0])
    c.vline(12, 43, 45, cd[3])

    # Rear (North) Armrest (x=5..13, y=11..16) with rounded right corner
    c.rect(5, 11, 13, 16, md[0])
    c.set(13, 11, TRANSPARENT)
    c.hline(6, 11, 12, md[6])
    c.set(12, 12, md[4])
    c.hline(6, 12, 13, md[5])
    c.hline(6, 12, 14, md[4])
    c.hline(6, 12, 15, md[2])

    # Long 2-Seater Plush Seat Cushions facing East (x=5..13, y=16..34)
    c.rect(5, 16, 13, 34, md[0])

    # North Seat Cushion (y=16..24): rounded plump front profile
    c.rect(6, 16, 12, 24, md[4])
    c.hline(6, 11, 16, md[5])
    c.vline(6, 16, 24, md[2])
    c.vline(7, 17, 24, md[3])
    c.vline(12, 17, 23, md[5])
    c.set(10, 20, md[3])
    c.set(10, 21, md[5])

    # Cozy cream & terracotta throw pillow tucked against upper-west backrest
    c.rect(6, 16, 9, 21, cr[3])
    c.rect(6, 16, 8, 20, cr[5])
    c.set(6, 16, cr[6])
    c.set(9, 16, md[3])  # soft pillow top-right curve
    c.set(7, 18, og[4])
    c.set(8, 19, og[3])

    # Crisp cushion division seam at y=25 with 1px plush indent on front-east edge!
    c.hline(6, 12, 25, md[1])
    c.set(12, 25, md[0])
    c.set(13, 25, ink[0])

    # South Seat Cushion (y=26..33)
    c.rect(6, 26, 12, 33, md[4])
    c.hline(7, 11, 26, md[5])
    c.vline(6, 26, 33, md[2])
    c.vline(7, 26, 33, md[3])
    c.vline(12, 27, 33, md[5])
    c.set(10, 29, md[3])
    c.set(10, 30, md[5])

    # East vertical front skirt below cushions
    c.vline(13, 17, 24, md[0])
    c.vline(13, 26, 34, md[0])

    # West Vertical Backrest Band ("등받이 세로띠가 서쪽", x=2..6, y=10..35) with rounded pillow top
    c.rect(2, 10, 6, 35, md[0])
    c.set(2, 10, TRANSPARENT)
    c.set(6, 10, TRANSPARENT)
    # Plump 3/4 top cap & west highlight of backrest
    c.rect(3, 11, 5, 14, md[6])
    c.set(5, 11, md[5])
    c.hline(3, 5, 15, md[5])
    # Upper backrest cushion roll (y=15..24)
    c.vline(3, 15, 24, md[6])
    c.vline(4, 15, 24, md[5])
    c.vline(5, 15, 24, md[3])
    # Backrest mid seam + subtle 1px west indent at y=25
    c.hline(3, 5, 25, md[2])
    c.set(3, 25, md[3])
    # Lower backrest cushion roll (y=26..34)
    c.vline(3, 26, 34, md[6])
    c.vline(4, 26, 34, md[5])
    c.vline(5, 26, 34, md[3])

    # Front (South) Armrest — Class A 3/4 volume (5px parallel top + 1px lip + front vertical face)
    c.rect(2, 34, 13, 42, md[0])
    c.set(13, 34, ink[0])  # soft rounded right-front armrest corner
    c.rect(3, 34, 12, 38, md[5])
    c.hline(3, 11, 34, md[6])
    c.vline(3, 34, 38, md[6])
    c.vline(12, 35, 38, md[4])
    c.set(12, 34, md[0])
    # 1px crisp front edge lip at y=39
    c.hline(3, 12, 39, md[6])
    c.set(12, 39, md[4])
    # Vertical front face of armrest (y=40..41)
    c.hline(3, 12, 40, md[3])
    c.hline(3, 12, 41, md[2])

    # Warm cedar wooden base rail (y=42..43)
    c.hline(2, 13, 42, wd[0])
    c.hline(3, 12, 42, cd[4])
    c.set(12, 42, cd[2])
    c.hline(2, 13, 43, wd[1])

    c.save("jp-in-sofa-e")


# ---------------------------------------------------------------------------
# 9. jp-in-sofa-w (16x48) — 소파(서향)
#    2인 소파 옆모습(1×2). 서쪽을 보고 앉는다. 등받이 세로띠가 동쪽, 좌석 윗면이 길게 보인다.
#    True TOP-LEFT lighting with rounded plush cushion silhouettes.
# ---------------------------------------------------------------------------
def make_sofa_w() -> None:
    c = Canvas(16, 48)
    md = R["midori"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    og = R["orange"]
    ink = R["ink"]

    # Ground shadow (bottom-right offset)
    c.hline(3, 15, 46, ink[0])
    c.hline(3, 14, 45, ink[0])
    c.vline(14, 12, 45, ink[0])

    # Tapered oak/cedar legs (y=43..45)
    c.rect(2, 43, 4, 45, wd[0])
    c.vline(3, 43, 45, cd[4])
    c.rect(11, 43, 13, 45, wd[0])
    c.vline(12, 43, 45, cd[2])

    # Rear (North) Armrest (x=2..10, y=11..16) with rounded left corner
    c.rect(2, 11, 10, 16, md[0])
    c.set(2, 11, TRANSPARENT)
    c.hline(4, 9, 12, md[6])
    c.set(3, 12, md[5])
    c.hline(3, 9, 13, md[5])
    c.hline(3, 9, 14, md[4])
    c.hline(3, 9, 15, md[2])

    # Long 2-Seater Plush Seat Cushions facing West (x=2..10, y=16..34)
    c.rect(2, 16, 10, 34, md[0])

    # North Seat Cushion (y=16..24)
    c.rect(3, 16, 9, 24, md[4])
    c.hline(4, 8, 16, md[6])
    c.vline(3, 17, 23, md[5])
    c.vline(9, 16, 24, md[2])
    c.set(5, 20, md[3])
    c.set(5, 21, md[5])

    # Cozy cream & terracotta throw pillow tucked against upper-east backrest
    c.rect(6, 16, 9, 21, cr[3])
    c.rect(6, 16, 8, 20, cr[5])
    c.set(6, 16, md[4])  # rounded top-left pillow corner
    c.set(7, 16, cr[6])
    c.set(7, 18, og[4])
    c.set(8, 19, og[3])

    # Cushion division seam (y=25) with 1px plush indent on front-west edge!
    c.hline(3, 9, 25, md[1])
    c.set(3, 25, md[0])
    c.set(2, 25, TRANSPARENT)

    # South Seat Cushion (y=26..33)
    c.rect(3, 26, 9, 33, md[4])
    c.hline(4, 8, 26, md[5])
    c.vline(3, 27, 33, md[5])
    c.vline(9, 26, 33, md[2])
    c.set(5, 29, md[3])
    c.set(5, 30, md[5])

    # East Vertical Backrest Band ("등받이 세로띠가 동쪽", x=9..13, y=10..35) with rounded top
    c.rect(9, 10, 13, 35, md[0])
    c.set(9, 10, TRANSPARENT)
    c.set(13, 10, TRANSPARENT)
    c.rect(10, 11, 12, 14, md[5])
    c.vline(10, 11, 14, md[6])
    # Upper backrest roll (y=15..24)
    c.vline(10, 15, 24, md[5])
    c.vline(11, 15, 24, md[4])
    c.vline(12, 15, 24, md[2])
    # Mid seam (y=25)
    c.hline(10, 12, 25, md[1])
    c.set(12, 25, md[0])
    # Lower backrest roll (y=26..34)
    c.vline(10, 26, 34, md[5])
    c.vline(11, 26, 34, md[4])
    c.vline(12, 26, 34, md[2])

    # Front (South) Armrest — Class A 3/4 volume (5px parallel top + 1px lip + front face)
    c.rect(2, 34, 13, 42, md[0])
    c.set(2, 34, TRANSPARENT)
    c.rect(3, 34, 12, 38, md[5])
    c.set(3, 34, md[0])
    c.hline(4, 11, 34, md[6])
    c.vline(3, 35, 38, md[6])
    c.vline(12, 35, 38, md[3])
    # 1px front lip at y=39
    c.hline(3, 11, 39, md[6])
    c.set(12, 39, md[4])
    # Vertical front face (y=40..41)
    c.hline(3, 12, 40, md[3])
    c.hline(3, 12, 41, md[2])
    c.set(12, 40, md[2])

    # Warm cedar wooden base rail (y=42..43)
    c.hline(2, 13, 42, wd[0])
    c.hline(3, 12, 42, cd[4])
    c.set(11, 42, cd[3])
    c.set(12, 42, cd[2])
    c.hline(2, 13, 43, wd[1])

    c.save("jp-in-sofa-w")


# ---------------------------------------------------------------------------
# 10. jp-in-sofa-n (32x32) — 소파(북향)
#     2인 소파. 북쪽(화면 위)을 보고 앉는다. 등받이 뒷면과 윗면이 보이고 좌석은 가려진다.
# ---------------------------------------------------------------------------
def make_sofa_n() -> None:
    c = Canvas(32, 32)
    md = R["midori"]
    cd = R["cedar"]
    wd = R["wood"]
    ink = R["ink"]

    # Ground shadow under sofa & 4 legs
    c.hline(2, 30, 30, ink[0])
    c.hline(3, 30, 29, ink[0])

    # Far (North) wooden legs peeking slightly higher & darker in depth (x=6..7, x=24..25)
    c.rect(6, 27, 7, 28, wd[1])
    c.rect(24, 27, 25, 28, wd[1])

    # Near (South/Rear) tapered oak/cedar legs (x=3..5, x=26..28, y=27..29)
    c.rect(3, 27, 5, 29, wd[0])
    c.vline(4, 27, 29, cd[4])
    c.rect(26, 27, 28, 29, wd[0])
    c.vline(27, 27, 29, cd[3])

    # Left & Right Armrests projecting slightly north (y=9..25) with rounded outer corners
    c.rect(1, 10, 5, 25, md[0])
    c.set(1, 10, TRANSPARENT)
    c.rect(2, 11, 4, 15, md[5])
    c.hline(2, 4, 11, md[6])
    c.vline(2, 11, 24, md[5])
    c.vline(3, 16, 24, md[4])
    c.vline(4, 16, 24, md[3])

    c.rect(26, 10, 30, 25, md[0])
    c.set(30, 10, TRANSPARENT)
    c.rect(27, 11, 29, 15, md[4])
    c.hline(27, 28, 11, md[5])
    c.vline(27, 16, 24, md[3])
    c.vline(28, 16, 24, md[2])
    c.vline(29, 12, 24, md[1])

    # Main 2-Cushion Backrest Body (x=4..27, y=8..25) — seat hidden on north side
    c.rect(4, 8, 27, 25, md[0])
    # Soft pillowy arches on the two backrest cushions (1px chamfer at outer & center-seam tops!)
    for cx in (4, 15, 16, 27):
        c.set(cx, 8, TRANSPARENT)

    # Class A 6px deep 3/4 Backrest Top Surface (y=8..13), split into 2 plump cushions at x=15..16
    # Left backrest top (x=5..14, y=9..13)
    c.rect(5, 9, 14, 12, md[5])
    c.hline(6, 13, 9, md[6])
    c.vline(5, 10, 12, md[6])
    c.vline(15, 9, 13, md[2])
    # Right backrest top (x=17..26, y=9..13)
    c.rect(17, 9, 26, 12, md[5])
    c.hline(18, 25, 9, md[6])
    c.vline(16, 9, 13, md[1])
    c.vline(26, 10, 12, md[4])

    # Crisp 1px rear-top welt lip along y=13
    c.hline(5, 14, 13, md[6])
    c.hline(17, 26, 13, md[5])

    # Tailored Upholstery Rear Vertical Face (y=14..24)
    c.hline(5, 26, 14, md[2])
    c.rect(5, 15, 14, 24, md[3])
    c.rect(17, 15, 26, 24, md[3])
    # Subtle top-left to bottom-right fabric volume gradient across rear panel
    c.rect(5, 15, 11, 19, md[4])
    c.rect(17, 15, 21, 18, md[4])
    c.rect(22, 20, 26, 24, md[2])
    c.hline(5, 26, 24, md[2])
    # Center vertical upholstery seam + tailored horizontal welt seam at y=20
    c.vline(15, 14, 24, md[1])
    c.vline(16, 14, 24, md[4])
    c.hline(5, 14, 20, md[2])
    c.hline(17, 26, 20, md[2])

    # Warm Cedar Oak Base Frame spanning full width (y=25..26, x=2..29)
    c.hline(1, 30, 25, wd[0])
    c.hline(2, 29, 25, cd[4])
    c.hline(3, 16, 25, cd[5])
    c.set(28, 25, cd[2])
    c.set(29, 25, wd[2])
    c.hline(1, 30, 26, wd[0])
    c.hline(2, 29, 26, wd[2])

    c.save("jp-in-sofa-n")


def main() -> None:
    make_sh_scale_table()
    make_sh_book_island()
    make_sh_bucket_row()
    make_sh_drug_island()
    make_sh_flower_buckets()
    make_sh_veg_stand()
    make_shower_faucet()
    make_sofa_e()
    make_sofa_w()
    make_sofa_n()
    print("Generated 10 sprites into", OUT_DIR)


if __name__ == "__main__":
    main()
