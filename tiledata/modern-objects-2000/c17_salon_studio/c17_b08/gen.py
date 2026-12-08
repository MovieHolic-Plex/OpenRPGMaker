#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c17_b08
화실·웹툰작업실·꽃집(플라워숍)·베이킹클래스 10종
1-Pass Blank-Slate Pixel Art Generator (fable-city.json 100% locked, binary alpha, 0 pure black).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must not exist in palette"

T = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.wt = w_tiles
        self.ht = h_tiles
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), T)
        self.px_access = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return T

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def border(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def shadow(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        sc = c or P["asphalt"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1) and y in (y0, y1)):
                    continue
                if 0 <= x < self.w and 0 <= y < self.h and self.px_access[x, y][3] == 0:
                    self.px_access[x, y] = sc

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def verify_and_save(self, out_path: Path) -> None:
        assert self.img.size == (self.wt * 16, self.ht * 16)
        opaque = 0
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px_access[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    opaque += 1
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        assert opaque > 0, "Empty sprite!"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, "PNG")


# ---------------------------------------------------------------------------
# Helper sub-drawers for shared atelier / florist craft details
# ---------------------------------------------------------------------------

def draw_zinc_pail(cv: Canvas, x0: int, y0: int, w: int, h: int, rim_only: bool = False) -> None:
    """Cylindrical galvanized zinc bucket with 3/4 elliptical top mouth."""
    st = P["steel"]
    ku = P["kuro"]
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    if not rim_only:
        for y in range(y0 + 1, y1 + 1):
            # slight bottom taper on tall buckets
            inset = 1 if (h >= 7 and y >= y1 - 1 and w >= 7) else 0
            lx = x0 + inset
            rx = x1 - inset
            for x in range(lx, rx + 1):
                if x == lx or x == rx:
                    cv.px(x, y, ku[1])
                elif y == y1:
                    cv.px(x, y, ku[1])
                else:
                    rel = (x - lx) / max(1, (rx - lx))
                    if rel < 0.28:
                        cv.px(x, y, st[5])
                    elif rel < 0.55:
                        cv.px(x, y, st[4])
                    elif rel < 0.82:
                        cv.px(x, y, st[3])
                    else:
                        cv.px(x, y, st[2])
        # horizontal rib ring
        if h >= 6:
            ry = y0 + (h // 2) + 1
            for x in range(x0 + 1, x1):
                cv.px(x, ry, st[2])
    # elliptical top rim (2px)
    cv.hline(x0 + 1, x1 - 1, y0, st[5])
    cv.hline(x0, x1, y0 + 1, st[4])
    cv.px(x0, y0 + 1, ku[1])
    cv.px(x1, y0 + 1, ku[1])
    cv.hline(x0 + 1, x1 - 1, y0 + 1, ku[2])
    if w >= 5:
        cv.hline(x0 + 1, x1 - 1, y0 + 2, st[5])


def draw_bouquet_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    bloom_ramp: list[tuple[int, int, int, int]],
    accent_color: tuple[int, int, int, int] | None = None,
    seed: int = 0,
) -> None:
    """Lush multi-clustered 3/4 foliage + flower blossoms (never a flat oval)."""
    fol = P["foliage"]
    # Leafy base cushion
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            dist = (dx * dx) / max(1.0, rx * rx) + (dy * dy) / max(1.0, ry * ry)
            if dist <= 1.05:
                hval = ((dx * 7 + dy * 13 + seed * 5) % 5)
                if dy >= ry - 1 or dx >= rx:
                    c = fol[1]
                elif dy < 0 and dx < 0:
                    c = fol[5] if hval < 2 else fol[4]
                else:
                    c = fol[3] if hval < 3 else fol[2]
                cv.px(cx + dx, cy + dy, c)
    # Distinct 2x2 / 3x2 blossom heads
    offsets = [
        (-rx + 1, -ry + 1),
        (0, -ry),
        (rx - 2, -ry + 1),
        (-rx + 2, 0),
        (1, -1),
        (rx - 1, 0),
        (-1, ry - 1),
    ]
    for idx, (ox, oy) in enumerate(offsets):
        bx = cx + ox
        by = cy + oy
        b_hi = bloom_ramp[min(len(bloom_ramp) - 1, 5)]
        b_mid = bloom_ramp[min(len(bloom_ramp) - 1, 4)]
        b_sh = bloom_ramp[min(len(bloom_ramp) - 1, 2)]
        cv.px(bx, by, b_hi)
        cv.px(bx + 1, by, b_mid)
        cv.px(bx, by + 1, b_mid)
        cv.px(bx + 1, by + 1, b_sh)
        if accent_color is not None and idx % 2 == 0:
            cv.px(bx + 1, by, accent_color)


# ---------------------------------------------------------------------------
# 1. mo2k-c17-artist-easel-oil (2x3 = 32x48, Class C)
# ---------------------------------------------------------------------------
def gen_artist_easel_oil() -> Canvas:
    cv = Canvas(2, 3)
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    wh = P["white"]
    cr = P["cream"]
    st = P["stone"]
    ku = P["kuro"]

    # Ground contact shadow (3/4 bottom-right)
    cv.shadow(6, 43, 28, 46, P["asphalt"][1])
    cv.shadow(13, 38, 19, 42, P["asphalt"][1])

    # Rear angled 3rd stabilizer foot (higher & darker for Class C 3/4 depth)
    cv.rect(14, 34, 17, 39, wd[1])
    cv.vline(14, 34, 39, wd[0])
    cv.vline(17, 34, 39, wd[0])
    cv.hline(14, 17, 39, wd[0])
    cv.vline(15, 34, 38, wd[2])

    # H-frame lower sled feet (left x=6..9, right x=22..25, y=40..45)
    for fx in (6, 22):
        # 3px visible top plane of forward-projecting foot + 2px front
        cv.rect(fx, 39, fx + 3, 45, wd[0])
        cv.rect(fx + 1, 40, fx + 2, 42, cd[4])
        cv.hline(fx + 1, fx + 2, 42, cd[5])
        cv.hline(fx + 1, fx + 2, 43, cd[2])
        cv.hline(fx + 1, fx + 2, 44, wd[2])

    # Heavy lower horizontal H-crossbar (x=9..22, y=40..43)
    cv.rect(9, 40, 22, 43, wd[0])
    cv.hline(9, 22, 41, cd[4])
    cv.hline(9, 22, 42, cd[2])

    # Central vertical ratchet mast (x=14..17, y=2..40)
    cv.rect(14, 2, 17, 40, wd[0])
    cv.vline(15, 3, 39, cd[4])
    cv.vline(16, 3, 39, cd[3])
    # Metal ratchet teeth notches along mast
    for ry in range(33, 40, 2):
        cv.px(15, ry, P["steel"][3])
        cv.px(16, ry, P["steel"][2])
    cv.hline(15, 16, 2, cd[5])

    # Twin H-frame vertical outer posts (x=8..10 and x=21..23, y=4..40)
    for px0 in (8, 21):
        cv.rect(px0, 4, px0 + 2, 40, wd[0])
        cv.vline(px0 + 1, 5, 39, cd[4])
        cv.px(px0 + 1, 4, cd[5])

    # Upper H-crossbar (x=8..23, y=5..7)
    cv.rect(8, 5, 23, 7, wd[0])
    cv.hline(9, 22, 5, cd[5])
    cv.hline(9, 22, 6, cd[3])

    # Stretched Oil Canvas mounted on easel (x=5..26, y=7..28)
    # 2px 3/4 top stretcher thickness edge (y=7..8)
    cv.rect(5, 7, 26, 28, st[1])
    cv.hline(6, 25, 7, wh[5])
    cv.hline(6, 25, 8, cr[4])
    # Front painting canvas area (x=6..25, y=9..27)
    cv.rect(6, 9, 25, 27, cr[6])

    # Left ~65% vibrant half-finished oil painting (sky, sunlit clouds, hills, poppy meadow)
    bl = P["blue"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    fl = P["foliage"]
    pk = P["pink"]
    tl = P["teal"]

    # Painted sky (x=6..19, y=9..16)
    for y in range(9, 17):
        for x in range(6, 20):
            if x == 19 and (y % 2 == 1):
                continue  # ragged brush edge
            if x == 18 and y in (15, 16):
                continue
            tone = bl[5] if y >= 14 else (bl[4] if y >= 11 else bl[3])
            cv.px(x, y, tone)
    # Impasto golden-pink sunlit clouds
    for cx, cy, col in [
        (8, 11, wh[6]), (9, 11, wh[6]), (10, 11, cr[6]), (11, 11, pk[5]),
        (9, 12, cr[5]), (10, 12, yl[5]), (11, 12, pk[4]),
        (14, 10, wh[6]), (15, 10, yl[5]), (16, 10, pk[5]), (15, 11, cr[5]),
        (7, 14, yl[5]), (8, 14, or_[5]), (12, 14, wh[6]), (13, 14, yl[5]),
    ]:
        cv.px(cx, cy, col)

    # Distant teal-violet mountain ridge (x=6..18, y=16..19)
    hill_heights = {6: 17, 7: 16, 8: 15, 9: 16, 10: 17, 11: 17, 12: 16, 13: 15, 14: 15, 15: 16, 16: 17, 17: 17, 18: 18}
    for x, hy in hill_heights.items():
        for y in range(hy, 20):
            cv.px(x, y, tl[4] if y == hy else (tl[3] if x < 13 else P["navy"][4]))

    # Lush oil-painted foreground meadow (x=6..18, y=19..27)
    for y in range(19, 28):
        max_x = 19 if y < 24 else (18 if y < 26 else 17)
        for x in range(6, max_x):
            h = (x * 5 + y * 3) % 4
            if y < 21:
                cv.px(x, y, fl[6] if h < 2 else fl[5])
            elif y < 25:
                cv.px(x, y, fl[4] if h < 2 else fl[3])
            else:
                cv.px(x, y, fl[3] if h == 0 else fl[2])

    # Vibrant red poppies, orange marigolds & sunflower dabs on meadow
    for px_x, px_y, col in [
        (7, 21, rd[4]), (8, 21, rd[5]), (8, 22, rd[3]),
        (11, 20, yl[5]), (12, 20, or_[4]),
        (10, 24, rd[4]), (11, 24, rd[3]), (10, 25, rd[2]),
        (14, 22, pk[4]), (15, 22, pk[5]),
        (13, 25, yl[5]), (14, 25, yl[4]), (16, 23, rd[4]),
        (7, 25, or_[4]), (8, 26, yl[4]),
    ]:
        cv.px(px_x, px_y, col)

    # Unfinished right side of canvas (x=18..25): charcoal/pencil sketch lines & colour dabs!
    for sx, sy in [
        (19, 17), (20, 16), (21, 16), (22, 17), (23, 18), (24, 18),  # sketched hill contour
        (18, 21), (20, 21), (22, 20), (23, 21),  # sketched horizon/tree
        (21, 12), (22, 11), (23, 12), (22, 13),  # sketched sun circle
        (20, 24), (21, 23), (22, 24), (21, 25), (21, 26),  # sketched flower stem
    ]:
        cv.px(sx, sy, st[3])
    # Loose test brushstrokes bridging painted & raw gesso
    cv.px(19, 13, bl[5])
    cv.px(20, 19, fl[5])
    cv.px(19, 23, yl[4])
    cv.px(23, 24, pk[4])

    # Top wooden canvas clamp block (x=13..18, y=5..8)
    cv.rect(13, 5, 18, 8, wd[0])
    cv.rect(14, 6, 17, 7, fw[4])
    cv.hline(14, 17, 6, cd[6])

    # Wide adjustable wooden canvas shelf tray (x=3..28, y=28..33) - 3px 3/4 top + 2px front
    cv.rect(3, 28, 28, 33, wd[0])
    cv.rect(4, 28, 27, 29, cd[4])
    cv.hline(4, 27, 30, cd[6])  # bright front lip edge
    cv.hline(4, 27, 31, cd[3])
    cv.hline(4, 27, 32, wd[3])
    # Colorful atelier paint flecks on wooden tray & legs!
    cv.px(14, 29, rd[4])
    cv.px(16, 31, bl[4])
    cv.px(19, 29, yl[5])
    cv.px(20, 31, fl[5])
    cv.px(9, 36, pk[4])
    cv.px(22, 37, tl[4])

    # Wooden artist palette resting angled on left side of tray (x=2..12, y=27..32)
    cv.ellipse(7, 29.5, 5.0, 2.5, wd[0])
    cv.ellipse(7, 29.3, 4.1, 1.8, cd[5])
    cv.px(4, 30, wd[0])  # thumbhole
    cv.px(6, 28, rd[4])
    cv.px(8, 28, yl[5])
    cv.px(10, 29, bl[4])
    cv.px(9, 30, fl[5])
    cv.px(7, 30, wh[6])

    # Glass mason brush jar resting on right side of tray (x=22..27, y=23..30)
    gl = P["glass"]
    cv.rect(22, 25, 27, 30, gl[2])
    cv.rect(23, 26, 26, 29, gl[5])
    cv.hline(23, 26, 25, gl[6])
    cv.px(23, 28, pk[4])  # tinted brush water
    cv.px(24, 29, tl[4])
    # Upright paintbrushes sticking out of jar (y=19..25)
    cv.vline(23, 20, 25, cd[4])
    cv.px(23, 19, rd[4])
    cv.vline(25, 19, 25, fw[4])
    cv.px(25, 18, yl[5])
    cv.vline(26, 21, 25, ku[2])
    cv.px(26, 20, bl[4])

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c17-paint-cart-art (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------
def gen_paint_cart_art() -> Canvas:
    cv = Canvas(2, 2)
    tl = P["teal"]
    ku = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    pk = P["pink"]
    gn = P["green"]
    cd = P["cedar"]
    gl = P["glass"]

    # Ground contact shadow
    cv.shadow(5, 27, 27, 30, P["asphalt"][1])

    # Rear caster wheels (higher & darker: y=25..27)
    for wx in (8, 22):
        cv.rect(wx, 25, wx + 1, 27, ku[0])
        cv.px(wx, 26, ku[2])

    # Front swivel caster wheels (lower & brighter: y=27..30)
    for wx in (6, 23):
        cv.hline(wx, wx + 2, 27, st[4])
        cv.rect(wx, 28, wx + 2, 30, ku[0])
        cv.px(wx + 1, 28, st[5])
        cv.px(wx + 1, 29, ku[3])

    # Side tubular steel uprights (x=5..6 and x=25..26, y=4..27) in studio mint-teal
    for sx in (5, 25):
        cv.vline(sx - 1 if sx == 5 else sx + 2, 5, 26, tl[0])
        cv.vline(sx, 4, 27, tl[3] if sx == 5 else tl[2])
        cv.vline(sx + 1, 4, 27, tl[1])
        # Curved top handle arch (y=3..4)
        cv.hline(sx, sx + 1, 3, tl[4])
        cv.hline(sx, sx + 1, 2, tl[0])

    # --- BOTTOM TRAY (y=21..26) ---
    cv.rect(6, 21, 25, 26, tl[0])
    cv.rect(7, 21, 24, 23, tl[1])  # recessed dark interior
    # Gesso tub + rolled canvas + varnish bottle inside bottom tray
    cv.rect(8, 19, 12, 23, wh[5])
    cv.hline(8, 12, 19, wh[6])
    cv.hline(9, 11, 21, bl[4])  # blue gesso label
    cv.rect(14, 20, 20, 23, cr[5])  # rolled canvas / pad
    cv.hline(14, 20, 20, wh[6])
    cv.px(17, 21, rd[4])
    cv.rect(21, 19, 23, 23, or_[3])  # amber linseed oil bottle
    cv.px(22, 18, wh[5])
    # Front wall of bottom basket (y=24..26)
    cv.hline(6, 25, 24, tl[4])
    cv.hline(6, 25, 25, tl[2])
    for gx in range(8, 24, 3):
        cv.px(gx, 25, tl[1])
    cv.hline(6, 25, 26, tl[0])

    # --- MIDDLE TRAY (y=13..19) ---
    cv.rect(6, 13, 25, 19, tl[0])
    cv.rect(7, 13, 24, 15, tl[1])  # recessed interior
    # Acrylic paint jars & palette knives inside middle tray
    jar_specs = [
        (7, yl[4], wh[6]),
        (10, rd[4], wh[6]),
        (13, bl[4], st[5]),
        (16, pk[4], wh[6]),
        (19, gn[4], wh[6]),
        (22, P["navy"][4], st[5]),
    ]
    for jx, jcol, capcol in jar_specs:
        cv.rect(jx, 12, jx + 1, 15, jcol)
        cv.hline(jx, jx + 1, 11, capcol)
    # Front wall of middle basket (y=16..18)
    cv.hline(6, 25, 16, tl[4])
    cv.hline(6, 25, 17, tl[3])
    cv.hline(6, 25, 18, tl[2])
    for gx in range(8, 24, 3):
        cv.px(gx, 17, tl[1])
    cv.hline(6, 25, 19, tl[0])

    # Draped paint-stained cream linen rag hanging over right rim (x=22..28, y=16..22)
    cv.rect(23, 16, 27, 21, cr[5])
    cv.vline(22, 16, 19, cr[4])
    cv.vline(27, 17, 22, cr[3])
    cv.px(28, 18, cr[4])
    cv.px(28, 19, cr[3])
    cv.px(24, 17, wh[6])
    cv.px(25, 22, cr[4])
    # Paint smudges on linen rag
    cv.px(24, 18, rd[4])
    cv.px(25, 19, bl[4])
    cv.px(26, 17, yl[4])

    # --- TOP TRAY (y=5..11) ---
    cv.rect(6, 5, 25, 11, tl[0])
    cv.hline(6, 25, 5, tl[3])  # rear rim of top basket
    cv.rect(7, 6, 24, 8, tl[1])  # deep recessed top well

    # Two mason jars of brush-wash water + upright brushes (x=7..14)
    # Jar 1: rose-tinted water (x=7..10, y=4..8)
    cv.rect(7, 4, 10, 8, gl[3])
    cv.rect(8, 5, 9, 8, pk[4])
    cv.px(8, 5, gl[6])
    # Brushes in Jar 1 (y=1..4)
    cv.vline(8, 1, 4, cd[4])
    cv.px(8, 1, rd[4])
    cv.vline(10, 2, 4, cd[5])
    cv.px(10, 1, wh[6])

    # Jar 2: cerulean brush water (x=11..14, y=4..8)
    cv.rect(11, 4, 14, 8, gl[3])
    cv.rect(12, 5, 13, 8, bl[4])
    cv.px(12, 5, gl[6])
    # Brushes in Jar 2 (y=1..4)
    cv.vline(12, 1, 4, ku[2])
    cv.px(12, 1, yl[5])
    cv.vline(13, 2, 4, cd[4])
    cv.px(13, 2, gn[4])

    # Overflowing rainbow paint tubes (x=15..20, y=3..8)
    tubes = [
        (15, rd[4], rd[5]),
        (16, or_[4], or_[5]),
        (17, yl[4], yl[5]),
        (18, gn[4], gn[5]),
        (19, bl[4], bl[5]),
        (20, pk[4], pk[5]),
    ]
    for tx, tc1, tc2 in tubes:
        top_y = 3 if tx % 2 == 1 else 4
        cv.px(tx, top_y, wh[6])  # tiny white screw cap
        cv.vline(tx, top_y + 1, 8, tc1)
        cv.px(tx, top_y + 1, tc2)

    # Silver/blue turpentine solvent tin on right of top tray (x=21..24, y=3..8)
    cv.rect(21, 4, 24, 8, st[3])
    cv.vline(21, 4, 8, st[5])
    cv.hline(21, 24, 4, st[6])
    cv.hline(21, 24, 6, bl[3])
    cv.px(23, 3, rd[4])  # red spout cap

    # Front lip & wall of top basket (y=9..11) overlapping bottom of supplies
    cv.hline(6, 25, 9, tl[5])
    cv.hline(6, 25, 10, tl[3])
    for gx in range(8, 24, 3):
        cv.px(gx, 10, tl[1])
    cv.hline(6, 25, 11, tl[0])

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c17-plaster-cast-sh (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def gen_plaster_cast_sh() -> Canvas:
    cv = Canvas(3, 3)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    ku = P["kuro"]
    nv = P["navy"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]

    # Ground shadow
    cv.shadow(4, 44, 46, 47, P["asphalt"][1])

    # Outer cabinet silhouette (x=3..44, y=2..45) — strictly vertical straight sides!
    cv.rect(3, 2, 44, 45, wd[0])

    # Class A 7px deep flat wooden top plane (y=2..8)
    cv.rect(4, 3, 43, 7, cd[4])
    cv.hline(4, 43, 3, cd[5])
    # Subtle wood grain knots on top plane
    for gx, gy in [(9, 5), (10, 5), (22, 4), (23, 4), (35, 6), (36, 6)]:
        cv.px(gx, gy, cd[3])
    for gx, gy in [(15, 6), (29, 5)]:
        cv.px(gx, gy, cd[5])
    # 1px crisp front highlight edge (y=8) + 2px fascia/eave (y=9..10)
    cv.hline(4, 43, 8, cd[6])
    cv.hline(4, 43, 9, wd[4])
    cv.hline(4, 43, 10, wd[2])

    # Side wooden pilasters (x=4..5 and x=42..43, y=9..44)
    cv.rect(4, 9, 5, 44, wd[4])
    cv.vline(4, 9, 44, cd[4])
    cv.rect(42, 9, 43, 44, wd[3])

    # --- UPPER DISPLAY BAY (y=11..22) ---
    cv.rect(6, 11, 41, 22, dw[1])
    cv.hline(6, 41, 11, dw[0])  # deep eave shadow inside bay
    # Subtle back panel vertical plank lines
    for bx in (18, 31):
        cv.vline(bx, 12, 22, dw[2])

    # Sculpture 1 (Left, x=8..16, y=12..22): Classical AGRIPPA Plaster Bust
    # Pedestal & broad Roman shoulders
    cv.rect(8, 20, 16, 22, cw[3])
    cv.rect(8, 20, 13, 21, wh[5])
    cv.hline(9, 15, 22, cw[2])
    cv.rect(11, 18, 13, 19, wh[4])  # strong neck
    cv.px(13, 19, cw[2])
    # Sculpted Agrippa head (x=9..15, y=12..18)
    cv.rect(10, 12, 14, 17, wh[5])
    cv.vline(9, 13, 16, wh[6])  # strong top-left studio light
    cv.hline(10, 13, 12, wh[6])
    cv.vline(14, 13, 17, cw[3])  # right side form shadow
    cv.vline(15, 14, 16, cw[2])
    # Stern furrowed Agrippa brow & deep eye sockets!
    cv.hline(10, 13, 14, cw[1])
    cv.px(12, 14, wh[6])  # prominent Roman nose bridge
    cv.px(12, 15, wh[6])
    cv.px(11, 16, cw[2])  # mouth shadow
    cv.px(12, 16, cw[2])
    cv.hline(10, 13, 17, wh[5])  # strong square jaw

    # Sculpture 2 (Center, x=20..29, y=12..22): Classical VENUS / JULIEN Plaster Bust
    # Round classical plinth & draped shoulders
    cv.hline(21, 28, 22, cw[2])
    cv.rect(20, 20, 29, 21, wh[5])
    cv.rect(25, 20, 29, 21, cw[3])
    cv.px(20, 20, wh[6])
    cv.rect(23, 18, 26, 19, wh[5])
    cv.px(26, 19, cw[3])
    # Wavy parted hair crown & graceful oval face
    cv.rect(22, 12, 27, 17, wh[5])
    cv.hline(22, 26, 12, wh[6])  # wavy hair crown highlight
    cv.px(24, 12, cw[3])  # center hair part
    cv.vline(21, 13, 15, wh[6])  # wavy hair left
    cv.vline(28, 13, 15, cw[2])  # wavy hair right shadow
    cv.px(23, 15, cw[2])  # gentle eye
    cv.px(26, 15, cw[2])
    cv.px(24, 15, wh[6])  # nose highlight
    cv.px(24, 17, wh[6])  # soft chin
    cv.vline(27, 14, 17, cw[3])

    # Sculpture 3 (Right, x=32..40, y=13..22): Plaster Geometric Solids (Cube + Cone/Cylinder)
    # Tall plaster cone/cylinder behind-right (x=36..40, y=13..22)
    for cy_i, y in enumerate(range(13, 23)):
        half = min(2, (cy_i + 2) // 3)
        lx = 38 - half
        rx = 38 + half
        for x in range(lx, rx + 1):
            cv.px(x, y, wh[6] if x == lx else (wh[4] if x <= 38 else cw[2]))
    # Crisp 3/4 plaster cube in front-left (x=32..37, y=16..22)
    cv.rect(32, 16, 37, 17, wh[6])  # 2px 3/4 top face of cube
    cv.rect(32, 18, 37, 22, wh[4])  # front face
    cv.vline(36, 18, 22, cw[3])
    cv.vline(37, 18, 22, cw[2])

    # Shelf Plank 1 (y=23..25): visible 1px 3/4 top rim + 2px front beam
    cv.hline(6, 41, 23, cd[5])
    cv.hline(6, 41, 24, wd[4])
    cv.hline(6, 41, 25, wd[2])

    # --- MIDDLE BAY (y=26..35) ---
    cv.rect(6, 26, 41, 35, dw[1])
    cv.hline(6, 41, 26, dw[0])

    # Left (x=7..14): Plaster Sphere on plinth + Wooden geometric prism (x=15..18)
    cv.hline(8, 12, 35, cw[2])
    cv.ellipse(10, 31.5, 3.2, 3.2, cw[3])
    cv.ellipse(9.5, 31.0, 2.4, 2.4, wh[5])
    cv.rect(8, 29, 9, 30, wh[6])  # top-left highlight on plaster sphere
    # Small terracotta/wooden study block (x=15..18, y=29..35)
    cv.rect(15, 29, 18, 30, cd[5])
    cv.rect(15, 31, 18, 35, cd[3])
    cv.vline(18, 31, 35, wd[2])

    # Center (x=20..32, y=28..35): Stacked 4절 Charcoal Drawing Sketchpads
    # Top 3/4 cover of top sketchpad (y=28..30)
    cv.rect(20, 28, 32, 30, cr[5])
    cv.hline(20, 32, 28, cr[6])
    cv.hline(22, 30, 29, nv[3])  # navy 'CROQUIS' label band on cover
    cv.px(21, 28, ku[1])  # spiral wire dots
    cv.px(21, 29, ku[1])
    cv.px(21, 30, ku[1])
    # Stacked paper block edges (y=31..35)
    cv.hline(20, 32, 31, wh[6])
    cv.hline(20, 32, 32, cw[3])
    cv.hline(20, 32, 33, cd[4])  # kraft middle pad divider
    cv.hline(20, 32, 34, wh[5])
    cv.hline(20, 32, 35, cw[2])
    cv.px(31, 31, rd[4])  # red bookmark tab

    # Right (x=34..41, y=27..35): Charcoal Tin + Fixative Spray Can
    # Tin cup with willow charcoal sticks & white chalk (x=34..37)
    cv.rect(34, 30, 37, 35, P["brick"][3])
    cv.vline(34, 30, 35, P["brick"][5])
    cv.vline(34, 27, 29, ku[1])  # charcoal stick
    cv.vline(35, 28, 29, wh[6])  # white pastel chalk
    cv.vline(36, 27, 29, ku[2])  # charcoal stick
    cv.px(37, 28, cd[5])  # blending stump
    # Blue fixative spray can (x=38..40, y=28..35)
    cv.rect(38, 30, 40, 35, bl[3])
    cv.vline(38, 30, 35, bl[5])
    cv.hline(38, 40, 32, wh[6])
    cv.rect(38, 28, 40, 29, wh[5])

    # Shelf Plank 2 (y=36..37)
    cv.hline(6, 41, 36, cd[5])
    cv.hline(6, 41, 37, wd[3])

    # --- LOWER STORAGE CUBBIES & DRAWER (y=38..43) ---
    cv.rect(6, 38, 41, 43, dw[1])
    cv.rect(17, 38, 18, 43, wd[3])  # divider 1
    cv.rect(29, 38, 30, 43, wd[3])  # divider 2

    # Left cubby (x=6..16): Rolled white drawing paper tubes (3/4 circular ends)
    for rx, ry in [(8, 41), (11, 41), (14, 41), (9, 39), (13, 39)]:
        cv.rect(rx, ry, rx + 1, ry + 1, wh[5])
        cv.px(rx, ry, wh[6])
        cv.px(rx + 1, ry + 1, cw[3])

    # Middle cubby (x=19..28): Vertical art portfolio folders & canvas boards
    folders = [(19, nv[3]), (20, nv[2]), (21, wh[5]), (22, cd[4]), (23, P["brick"][4]), (24, wh[6]), (25, ku[3]), (26, cd[5]), (27, tl_c := P["teal"][3])]
    for fx, fc in folders:
        cv.vline(fx, 39, 43, fc)

    # Right bay (x=31..41): Closed wooden supply drawer with brass pull
    cv.rect(31, 38, 41, 43, cd[3])
    cv.hline(31, 41, 38, cd[4])
    cv.hline(31, 41, 43, wd[2])
    cv.hline(35, 37, 40, yl[4])
    cv.px(35, 40, yl[5])

    # Base plinth (y=44)
    cv.hline(4, 43, 44, wd[2])

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c17-webtoon-desk (3x2 = 48x32, Class A + Class B slim upper monitors)
# ---------------------------------------------------------------------------
def gen_webtoon_desk() -> Canvas:
    cv = Canvas(3, 2)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    ku = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    kn = P["kinari"]

    # Ground contact shadow
    cv.shadow(3, 28, 46, 30, P["asphalt"][1])

    # --- DESK BASE & LEGS (y=19..29) ---
    # Left dark powder-coated steel leg frame (x=4..6, y=19..29)
    cv.rect(4, 19, 6, 29, ku[0])
    cv.vline(5, 20, 28, ku[3])
    # Rear modesty panel & under-desk cable tray (x=7..31, y=20..24) for clear 3/4 kneehole depth
    cv.rect(7, 20, 31, 23, dw[1])
    cv.hline(7, 31, 24, wd[0])
    # Under-desk power strip / footrest bar (x=9..29, y=26..27)
    cv.hline(7, 31, 26, ku[1])
    cv.hline(12, 20, 26, wh[4])
    cv.px(13, 26, rd[4])  # glowing surge switch

    # Right 3-drawer studio pedestal cabinet (x=32..43, y=19..29) — straight vertical walls
    cv.rect(32, 19, 43, 29, ku[1])
    for dy_idx, dy0 in enumerate((20, 23, 26)):
        cv.rect(33, dy0, 42, dy0 + 1, wh[5] if dy_idx < 2 else wh[4])
        cv.hline(33, 42, dy0 + 2, cw[2])
        cv.hline(37, 39, dy0 + 1, st[3])

    # --- CLASS A DEEP 3/4 BIRCH-OAK DESKTOP (x=2..45, y=9..19) ---
    # 9px deep flat horizontal tabletop (y=9..17) + front apron (y=18..19)
    cv.rect(2, 9, 45, 19, wd[0])
    cv.rect(3, 10, 44, 16, cd[5])
    # Subtle wood grain lines
    for gx, gy in [(6, 12), (7, 12), (14, 15), (15, 15), (36, 11), (37, 11), (41, 14)]:
        cv.px(gx, gy, cd[4])
    cv.hline(3, 44, 17, cd[6])  # crisp 1px front tabletop highlight
    cv.hline(3, 44, 18, cd[3])  # front apron face
    cv.hline(3, 44, 19, wd[2])  # lower apron bevel

    # --- LEFT: ELEVATED 24" REFERENCE MONITOR (x=4..16, y=2..12, Class B slim 1px bezel!) ---
    # Monitor arm post (x=9..11, y=11..13)
    cv.rect(9, 11, 11, 13, ku[1])
    cv.px(10, 12, st[3])
    # Slim 1px bezel monitor frame (NO thick brick top!)
    cv.rect(4, 2, 16, 11, ku[0])
    cv.hline(5, 15, 2, ku[2])  # 1px top bezel highlight
    # Glowing reference screen (x=5..15, y=3..10)
    cv.rect(5, 3, 15, 10, cw[5])
    cv.hline(5, 15, 3, ku[3])  # OS window bar
    # Character turnaround bust & color palette chips on reference monitor
    cv.rect(7, 5, 10, 6, pk[4])  # character pink hair
    cv.rect(7, 7, 10, 8, kn[4])  # face
    cv.rect(6, 9, 11, 10, bl[4])  # jacket
    # Swatch column on right of screen
    cv.px(13, 5, rd[4])
    cv.px(14, 5, rd[4])
    cv.px(13, 6, yl[4])
    cv.px(14, 6, yl[4])
    cv.px(13, 7, tl[4])
    cv.px(14, 7, tl[4])
    cv.px(13, 8, P["navy"][4])
    cv.px(14, 8, P["navy"][4])

    # Wireless Clip Studio shortcut keypad / TourBox on desk left (x=5..13, y=13..16)
    cv.rect(5, 13, 13, 16, ku[1])
    cv.rect(6, 13, 12, 15, ku[3])
    cv.px(7, 14, rd[4])
    cv.px(9, 14, tl[4])
    cv.px(11, 14, wh[6])
    cv.px(7, 15, yl[4])
    cv.px(9, 15, wh[5])
    cv.px(11, 15, st[5])  # dial wheel

    # --- CENTER: ANGLED 24-INCH PEN-DISPLAY DRAWING TABLET (x=17..35, y=4..16) ---
    # Rear angled easel stand ridge (x=19..33, y=4)
    cv.hline(19, 33, 4, ku[2])
    # Cintiq Pro outer body angled toward artist (x=17..35, y=5..16)
    cv.rect(17, 5, 35, 16, ku[0])
    cv.hline(18, 34, 5, ku[3])  # slim top bevel
    # Side express-key bezels (x=18..19 and x=33..34)
    cv.rect(18, 6, 19, 15, ku[2])
    cv.rect(33, 6, 34, 15, ku[2])
    cv.px(18, 8, tl[4])
    cv.px(18, 10, st[4])
    cv.px(34, 8, tl[4])
    cv.px(34, 10, st[4])

    # Bright glowing active webtoon canvas screen (x=20..32, y=6..15)
    cv.rect(20, 6, 32, 15, wh[6])
    # Clip Studio dark UI toolbars (left x=20..21, top y=6)
    cv.hline(20, 32, 6, cw[3])
    cv.rect(20, 6, 21, 15, ku[3])
    # Tiny RGB color wheel in tool palette
    cv.px(20, 8, rd[4])
    cv.px(21, 8, yl[4])
    cv.px(20, 9, bl[4])
    cv.px(21, 9, tl[4])

    # Webtoon comic panels inside active page (x=22..31, y=7..14)!
    # Panel 1 (upper strip y=7..9): dramatic pink/sky background + dialogue bubble
    cv.rect(23, 7, 27, 9, pk[5])
    cv.px(24, 8, pk[3])
    cv.px(25, 8, pk[4])
    cv.rect(29, 7, 31, 9, bl[5])
    cv.hline(22, 31, 10, ku[1])  # crisp panel gutter border
    cv.vline(28, 7, 9, ku[1])

    # Panel 2 (hero lower panel y=11..14): close-up webtoon protagonist + white speech bubble!
    cv.rect(23, 11, 31, 14, cw[5])
    # Protagonist dark hair & expressive peach face
    cv.rect(24, 11, 27, 12, ku[1])
    cv.rect(24, 13, 27, 14, kn[4])
    cv.px(25, 13, bl[3])  # anime eye
    cv.px(27, 13, bl[3])
    # Speech bubble on right of panel
    cv.rect(29, 11, 31, 13, wh[6])
    cv.px(30, 12, ku[2])

    # Weighted round stylus holder & angled digital pen (x=36..38, y=11..16)
    cv.rect(36, 14, 37, 16, ku[1])
    cv.hline(36, 37, 14, st[4])
    cv.px(37, 13, ku[0])
    cv.px(37, 12, st[5])
    cv.px(38, 11, ku[1])

    # --- RIGHT: WOODEN POSE MANNEQUIN & ICED COFFEE (x=38..44, y=4..16) ---
    # Wooden mannequin base on desk (x=38..41, y=13..15) with crisp dark outline against oak top
    cv.rect(38, 14, 41, 15, wd[0])
    cv.hline(39, 40, 14, cd[6])
    cv.px(39, 13, st[4])  # support rod
    # Articulated wooden mannequin body (x=38..41, y=4..12) outlined cleanly
    cv.rect(38, 3, 41, 6, wd[0])
    cv.rect(39, 4, 40, 5, cd[6])  # wooden oval head
    cv.px(39, 6, wd[2])           # neck joint
    cv.rect(38, 7, 41, 10, wd[0])
    cv.rect(39, 7, 40, 9, cd[5])  # torso
    cv.px(37, 6, wd[0])
    cv.px(37, 7, cd[6])           # raised left arm pose
    cv.px(41, 8, cd[5])           # right arm on hip
    cv.vline(39, 10, 12, cd[6])   # left leg highlight
    cv.vline(40, 10, 12, wd[2])   # leg gap/shadow
    cv.vline(41, 10, 12, cd[4])   # right leg

    # Studio ceramic teal mug of iced coffee with red straw (x=41..44, y=11..16)
    cv.rect(41, 12, 44, 16, tl[1])
    cv.rect(42, 13, 43, 15, tl[4])
    cv.px(42, 13, tl[5])
    cv.hline(42, 43, 12, wd[1])   # dark espresso top
    cv.px(44, 10, rd[4])          # red straw
    cv.px(43, 11, rd[4])

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c17-flower-fridge (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def gen_flower_fridge() -> Canvas:
    cv = Canvas(3, 3)
    ku = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    nv = P["navy"]
    fl = P["foliage"]
    gn = P["green"]
    md = P["midori"]
    cd = P["cedar"]

    # Ground contact shadow
    cv.shadow(4, 44, 46, 47, P["asphalt"][1])

    # Outer refrigerator cabinet (x=3..44, y=2..45) — straight vertical walls
    cv.rect(3, 2, 44, 45, ku[0])

    # --- CLASS A 7px DEEP FLAT TOP ROOF (y=2..8) ---
    cv.rect(4, 3, 43, 7, ku[4])
    cv.hline(4, 43, 3, st[4])
    # Rooftop condenser louver unit (x=8..23, y=3..6)
    cv.rect(8, 3, 23, 6, ku[2])
    cv.hline(8, 23, 3, st[5])
    for ly in (4, 5):
        cv.hline(10, 21, ly, ku[1] if ly == 4 else st[3])
    # Crisp 1px front roof highlight edge (y=8)
    cv.hline(4, 43, 8, st[5])

    # --- UPPER HEADER FASCIA & DIGITAL TEMP (y=9..12) ---
    cv.rect(4, 9, 43, 12, ku[2])
    cv.hline(4, 43, 12, ku[0])
    # Warm boutique cream-gold florist signboard inset (x=8..29, y=10..11)
    cv.rect(8, 10, 29, 11, cr[5])
    cv.hline(10, 14, 10, md[2])  # tiny 'FLEUR' pixel lettering motif
    cv.hline(16, 21, 10, md[2])
    cv.hline(23, 27, 10, rd[3])
    # Digital green LED cooler temp gauge '3°C' (x=35..40, y=10..11)
    cv.rect(34, 10, 41, 11, ku[0])
    cv.px(36, 10, gn[5])
    cv.px(37, 10, gn[5])
    cv.px(37, 11, gn[4])
    cv.px(39, 10, gn[5])

    # --- TWIN REFRIGERATED GLASS SHOWCASE DOORS (y=13..39) ---
    # Door frames: left pane x=5..22, center mullion x=23..24, right pane x=25..42
    cv.rect(4, 13, 43, 39, ku[3])
    for px0, px1 in [(6, 22), (25, 41)]:
        # Cool illuminated misty fridge interior
        cv.rect(px0, 14, px1, 38, gl[2])
        cv.hline(px0, px1, 14, wh[6])  # warm-white top LED light tube!
        cv.hline(px0, px1, 15, gl[6])
        cv.rect(px0, 16, px1, 25, gl[3])

    # --- UPPER SHELF BUCKETS OF FRESH FLOWERS (y=16..25) ---
    # Bucket 1 (x=7..13): Velvet Red Roses
    draw_zinc_pail(cv, 7, 21, 7, 5)
    draw_bouquet_cluster(cv, 10, 19, 3, 2, rd, rd[5], seed=1)

    # Bucket 2 (x=15..21): Golden Sunflowers (yellow petals + dark brown centers)
    draw_zinc_pail(cv, 15, 21, 7, 5)
    draw_bouquet_cluster(cv, 18, 19, 3, 2, yl, P["wood"][1], seed=2)

    # Bucket 3 (x=26..32): Blush Pink & Coral Tulips
    draw_zinc_pail(cv, 26, 21, 7, 5)
    draw_bouquet_cluster(cv, 29, 19, 3, 2, pk, or_[4], seed=3)

    # Bucket 4 (x=34..40): Pure White Lilies & Baby's Breath
    draw_zinc_pail(cv, 34, 21, 7, 5)
    draw_bouquet_cluster(cv, 37, 19, 3, 2, wh, yl[4], seed=4)

    # Refrigerated stainless middle shelf bar (y=26)
    cv.hline(6, 22, 26, st[5])
    cv.hline(25, 41, 26, st[5])

    # --- LOWER TIER BUCKETS & WRAPPED BOUQUETS (y=27..38) ---
    # Bucket 5 (x=7..13, y=32..38): Lavender & Blue Hydrangeas
    draw_zinc_pail(cv, 7, 32, 7, 7)
    draw_bouquet_cluster(cv, 10, 29, 3, 3, bl, nv[4], seed=5)

    # Bucket 6 (x=15..21, y=32..38): Orange Gerberas & Marigolds
    draw_zinc_pail(cv, 15, 32, 7, 7)
    draw_bouquet_cluster(cv, 18, 29, 3, 3, or_, yl[5], seed=6)

    # Bucket 7 (x=26..32, y=32..38): Pastel Pink Peonies & Carnations
    draw_zinc_pail(cv, 26, 32, 7, 7)
    draw_bouquet_cluster(cv, 29, 29, 3, 3, pk, cr[6], seed=7)

    # Bucket 8 (x=34..40, y=32..38): Kraft-wrapped Rose & Daisy Gift Bouquets!
    draw_zinc_pail(cv, 34, 33, 7, 6)
    # Kraft paper cone collar
    cv.rect(34, 30, 40, 33, cd[5])
    cv.hline(35, 39, 31, cd[6])
    cv.px(37, 33, rd[4])  # ribbon bow
    draw_bouquet_cluster(cv, 37, 29, 3, 2, rd, wh[6], seed=8)

    # Subtle crisp diagonal glass door reflections (1px glints so glass reads cleanly)
    for gx, gy in [(7, 16), (8, 15), (7, 28), (8, 27), (9, 26), (26, 16), (27, 15), (26, 28), (27, 27)]:
        cv.px(gx, gy, wh[6])

    # Center vertical door mullion & twin silver door handles (hugging mullion cleanly)
    cv.rect(23, 13, 24, 39, ku[2])
    cv.vline(22, 23, 29, st[6])
    cv.vline(25, 23, 29, st[6])
    cv.px(22, 29, ku[1])
    cv.px(25, 29, ku[1])

    # --- LOWER COMPRESSOR VENT BASE (y=40..45) ---
    cv.hline(4, 43, 40, ku[0])
    cv.rect(4, 41, 43, 44, ku[2])
    for vy in (42, 43):
        for vx in range(7, 21, 2):
            cv.px(vx, vy, st[3])
        for vx in range(27, 41, 2):
            cv.px(vx, vy, st[3])

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c17-florist-wrap-tb (4x2 = 64x32, Class A)
# ---------------------------------------------------------------------------
def gen_florist_wrap_tb() -> Canvas:
    cv = Canvas(4, 2)
    wd = P["wood"]
    cd = P["cedar"]
    wh = P["white"]
    kn = P["kinari"]
    cr = P["cream"]
    sw = P["straw"]
    ku = P["kuro"]
    st = P["steel"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    tl = P["teal"]
    bl = P["blue"]
    fl = P["foliage"]
    gn = P["green"]
    md = P["midori"]

    # Ground contact shadow
    cv.shadow(3, 28, 62, 30, P["asphalt"][1])

    # --- COUNTER BODY (x=2..61, y=7..29) — straight vertical ends! ---
    cv.rect(2, 7, 61, 29, wd[0])

    # Rustic white-wood beadboard cabinet front (y=17..28)
    cv.rect(3, 17, 60, 28, wh[5])
    # Shiplap vertical plank grooves on left (x=3..19) & right (x=44..60) cabinet doors
    for sx in range(6, 20, 3):
        cv.vline(sx, 17, 27, kn[2])
        cv.vline(sx + 1, 17, 27, wh[6])
    for sx in range(46, 60, 3):
        cv.vline(sx, 17, 27, kn[2])
        cv.vline(sx + 1, 17, 27, wh[6])
    # Brass door knobs
    cv.px(17, 22, yl[4])
    cv.px(46, 22, yl[4])
    # Base plinth trim
    cv.hline(3, 60, 28, kn[2])

    # Center open storage cubby (x=20..43, y=18..27)
    cv.rect(20, 18, 43, 27, wd[1])
    cv.hline(20, 43, 23, kn[3])  # middle white-wood shelf
    # Upper cubby items: green oasis floral foam bricks + folded pink/cream wrapping sheets
    cv.rect(22, 20, 28, 22, md[4])
    cv.hline(22, 28, 20, md[5])
    cv.rect(30, 20, 36, 22, pk[4])
    cv.hline(30, 36, 20, pk[5])
    cv.rect(37, 20, 41, 22, cr[5])
    # Lower cubby items: two woven wicker baskets + green misting bottle
    for bx in (22, 30):
        cv.rect(bx, 24, bx + 6, 27, sw[3])
        cv.hline(bx, bx + 6, 24, sw[4])
        for wx in range(bx + 1, bx + 6, 2):
            cv.px(wx, 25, sw[2])
            cv.px(wx + 1, 26, sw[2])
    cv.rect(39, 25, 41, 27, gn[4])
    cv.px(40, 24, wh[6])

    # --- CLASS A 9px DEEP NATURAL OAK WORKTOP (x=2..61, y=7..16) ---
    cv.rect(3, 8, 60, 14, cd[4])
    cv.hline(3, 60, 8, cd[5])
    for gx in range(8, 58, 9):
        cv.hline(gx, gx + 3, 10, cd[3])
        cv.hline(gx + 2, gx + 5, 13, cd[5])
    cv.hline(3, 60, 15, cd[6])  # crisp 1px front oak edge
    cv.hline(3, 60, 16, wd[3])  # 1px under-counter eave shadow

    # --- LEFT: KRAFT WRAPPING PAPER ROLL DISPENSER (x=4..16, y=4..13) ---
    # Wrought-iron brackets
    cv.rect(4, 5, 5, 12, ku[1])
    cv.rect(15, 5, 16, 12, ku[1])
    # Fat kraft paper cylinder roll (x=6..14, y=4..10)
    cv.rect(6, 4, 14, 10, sw[3])
    cv.hline(6, 14, 4, sw[5])
    cv.hline(6, 14, 5, sw[4])
    cv.hline(6, 14, 10, cd[2])
    cv.hline(5, 15, 7, ku[2])  # tear cutter bar across front of roll

    # Unrolled kraft wrapping sheet & blush tissue spread across worktop (x=11..33, y=9..14)
    cv.rect(11, 9, 32, 14, sw[4])
    cv.hline(11, 32, 9, sw[5])
    # Angled blush-pink & white tissue sheet layered on top
    cv.rect(15, 9, 30, 13, pk[5])
    cv.rect(17, 10, 28, 12, wh[6])

    # --- FINISHED HAND-TIED BOUQUET RESTING ON WRAPPING PAPER (x=16..31, y=6..14) ---
    # Kraft & tissue bouquet cone pointing lower-right (x=23..31, y=9..14)
    for dx in range(0, 8):
        x = 23 + dx
        y_top = 9 + (dx // 3)
        y_bot = 13 - (dx // 4)
        cv.vline(x, y_top, y_bot, cd[5] if dx < 5 else sw[3])
    # Crimson satin bow around bouquet waist (x=24..26, y=10..13)
    cv.vline(25, 10, 13, rd[4])
    cv.px(24, 12, rd[5])
    cv.px(26, 13, rd[3])
    # Lush rose, ranunculus & eucalyptus bouquet head bursting top-left (x=16..24, y=6..12)
    draw_bouquet_cluster(cv, 20, 9, 4, 3, rd, yl[5], seed=11)
    cv.px(18, 8, pk[5])
    cv.px(21, 7, wh[6])
    cv.px(19, 10, yl[5])

    # --- CENTER FLORIST TOOLS (x=34..42, y=9..14) ---
    # Floral shears (silver blades + red grip loops)
    cv.px(34, 11, st[6])
    cv.px(35, 11, st[5])
    cv.px(35, 12, st[4])
    cv.px(36, 12, rd[4])
    cv.px(37, 11, rd[4])
    cv.px(37, 13, rd[3])
    # Green floral stem tape ring & jute twine ball
    cv.rect(38, 9, 40, 10, gn[4])
    cv.px(39, 9, cd[4])
    cv.rect(39, 12, 41, 14, sw[3])
    cv.px(39, 12, sw[5])
    # Scattered trimmed green leaves
    cv.px(33, 13, fl[4])
    cv.px(34, 14, fl[3])

    # --- RIGHT: 2-TIER STANDING RIBBON SPOOL RACK (x=43..58, y=1..14) ---
    # White-wood upright side frames & top frame bar (x=43..58, y=1..14)
    cv.rect(43, 1, 58, 14, ku[1])
    cv.rect(45, 2, 56, 13, cd[4])  # open oak tabletop showing behind rack
    cv.hline(45, 56, 7, ku[1])     # middle horizontal rack rail
    cv.vline(44, 2, 13, wh[5])
    cv.vline(57, 2, 13, wh[5])
    # Two horizontal wooden dowels (y=4 and y=10) loaded with rainbow satin ribbon spools!
    cv.hline(44, 57, 4, cd[3])
    cv.hline(44, 57, 10, cd[3])

    upper_spools = [
        (45, rd[4], rd[5]),
        (48, pk[4], pk[5]),
        (51, yl[4], yl[5]),
        (54, tl[4], tl[5]),
    ]
    for sx, sc1, sc2 in upper_spools:
        cv.vline(sx, 2, 6, wh[6])  # left round spool flange
        cv.rect(sx + 1, 2, sx + 2, 6, sc1)
        cv.hline(sx + 1, sx + 2, 2, sc2)
        cv.hline(sx + 1, sx + 2, 6, ku[2])

    lower_spools = [
        (45, bl[4], bl[5]),
        (48, cr[5], wh[6]),
        (51, P["orange"][4], P["orange"][5]),
        (54, P["navy"][4], P["navy"][5]),
    ]
    for sx, sc1, sc2 in lower_spools:
        cv.vline(sx, 8, 12, wh[6])
        cv.rect(sx + 1, 8, sx + 2, 12, sc1)
        cv.hline(sx + 1, sx + 2, 8, sc2)
        cv.hline(sx + 1, sx + 2, 12, ku[2])

    # Trailing colorful ribbon tails fluttering onto oak counter
    cv.vline(46, 13, 14, bl[4])
    cv.px(47, 14, bl[5])
    cv.vline(52, 13, 14, P["orange"][4])
    cv.px(55, 13, rd[4])
    cv.px(56, 14, rd[5])

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c17-flower-step-rack (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------
def gen_flower_step_rack() -> Canvas:
    cv = Canvas(3, 2)
    ku = P["kuro"]
    st = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    wh = P["white"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gl = P["glass"]
    md = P["midori"]
    cr = P["cream"]

    # Ground contact shadow
    cv.shadow(3, 29, 46, 31, P["asphalt"][1])

    # Stepped 3-tier wrought-iron & cedar florist stand (strictly vertical sides, zero iso!)
    # Outer vertical iron side frames (x=2..45, y=6..29)
    cv.rect(2, 6, 45, 29, ku[0])
    cv.vline(3, 6, 29, ku[3])
    cv.vline(44, 6, 29, ku[3])
    # Iron feet at y=29..30
    for fx in (3, 23, 42):
        cv.rect(fx, 29, fx + 2, 30, ku[1])

    # --- TIER 3 (BACK / HIGHEST STEP: 5px 3/4 shelf plane y=6..10 + front bar y=11 + riser y=12) ---
    cv.rect(4, 6, 43, 10, cd[4])
    cv.hline(4, 43, 6, cd[5])
    cv.hline(4, 43, 10, cd[6])  # bright 3/4 front plank edge
    cv.hline(4, 43, 11, ku[2])  # iron front retaining bar
    cv.hline(4, 43, 12, ku[0])  # deep step riser shadow
    tier3_specs = [
        (6, nv, bl[4], 1),     # Violet-blue lavender
        (15, wh, yl[4], 2),    # White & gold daisies
        (25, bl, gl[6], 4),    # Sky-blue hydrangeas
        (34, yl, wd[1], 5),    # Golden sunflowers
    ]
    for bx, ramp, acc, sd in tier3_specs:
        draw_zinc_pail(cv, bx, 5, 7, 5)
        draw_bouquet_cluster(cv, bx + 3, 3, 3, 2, ramp, acc, seed=sd)

    # --- TIER 2 (MIDDLE STEP: 5px 3/4 shelf plane y=13..17 + front bar y=18 + riser y=19) ---
    cv.rect(4, 13, 43, 17, cd[4])
    cv.hline(4, 43, 13, cd[5])
    cv.hline(4, 43, 17, cd[6])  # bright 3/4 front plank edge
    cv.hline(4, 43, 18, ku[2])  # iron front retaining bar
    cv.hline(4, 43, 19, ku[0])  # deep step riser shadow
    tier2_specs = [
        (6, pk, wh[6], 6),     # Blush-pink hydrangeas
        (15, or_, yl[5], 7),   # Tangerine gerberas
        (25, nv, pk[4], 9),    # Purple statice & lilac
        (34, rd, cr[6], 10),   # Crimson & coral tulips
    ]
    for bx, ramp, acc, sd in tier2_specs:
        draw_zinc_pail(cv, bx, 12, 7, 5)
        draw_bouquet_cluster(cv, bx + 3, 10, 3, 2, ramp, acc, seed=sd)

    # --- TIER 1 (FRONT / LOWEST STEP: 5px 3/4 shelf plane y=21..25 + front bar y=26..28) ---
    cv.rect(4, 21, 43, 25, cd[5])
    cv.hline(4, 43, 26, cd[6])  # crisp 3/4 front plank lip
    cv.hline(4, 43, 27, st[4])  # iron front retaining rail
    cv.hline(4, 43, 28, ku[1])  # lower iron apron
    tier1_specs = [
        (6, gl, tl[4], 11),    # Pastel blue-mint hydrangeas
        (15, wh, yl[4], 12),   # Crisp white Shasta daisies
        (25, pk, rd[4], 13),   # Pastel pink garden roses
        (34, md, wh[6], 15),   # Eucalyptus & white gypsophila
    ]
    for idx, (bx, ramp, acc, sd) in enumerate(tier1_specs):
        draw_zinc_pail(cv, bx, 19, 7, 7)
        if idx in (0, 2):
            cv.rect(bx + 2, 22, bx + 4, 23, wh[6])  # florist price tag on bucket
        draw_bouquet_cluster(cv, bx + 3, 17, 3, 2, ramp, acc, seed=sd)

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c17-candle-craft-tb (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------
def gen_candle_craft_tb() -> Canvas:
    cv = Canvas(3, 2)
    wd = P["wood"]
    cd = P["cedar"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    kn = P["kinari"]
    ku = P["kuro"]
    st = P["steel"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    nv = P["navy"]
    md = P["midori"]
    rd = P["red"]

    # Ground contact shadow
    cv.shadow(3, 28, 46, 30, P["asphalt"][1])

    # --- BIRCH LEGS & LOWER STORAGE SHELF (y=19..29) ---
    # Four birch legs with front/back 3/4 depth offset
    # Rear legs (darker, y=19..27)
    cv.rect(7, 19, 8, 27, wd[2])
    cv.rect(39, 19, 40, 27, wd[2])
    # Lower storage shelf (x=5..42, y=23..27) — 3px visible 3/4 shelf top
    cv.rect(5, 23, 42, 27, wd[0])
    cv.rect(6, 23, 41, 25, cd[4])
    cv.hline(6, 41, 26, cd[3])
    # Supplies on lower shelf: white soy-wax bags, pink & teal silicone loaf soap molds, kraft boxes
    cv.rect(8, 21, 14, 24, wh[5])
    cv.hline(8, 14, 21, wh[6])
    cv.hline(9, 13, 22, kn[3])
    cv.rect(17, 21, 23, 24, pk[4])  # pink silicone soap mold
    cv.hline(17, 23, 21, pk[5])
    cv.rect(24, 21, 30, 24, tl[4])  # mint silicone soap mold
    cv.hline(24, 30, 21, tl[5])
    cv.rect(33, 20, 39, 24, cd[5])  # kraft gift boxes
    cv.hline(33, 39, 20, cd[6])

    # Front birch legs (brighter, x=4..6 and x=41..43, y=19..29)
    for lx in (4, 41):
        cv.rect(lx, 19, lx + 2, 29, wd[0])
        cv.vline(lx + 1, 20, 28, cd[5])

    # --- CLASS A 10px DEEP CREAM-LINEN & BIRCH WORKBENCH TOP (x=2..45, y=7..19) ---
    cv.rect(2, 7, 45, 19, wd[0])
    cv.rect(3, 8, 44, 15, cr[5])
    cv.hline(3, 44, 8, cr[6])
    cv.hline(3, 44, 16, wh[6])   # crisp 1px front top edge
    cv.hline(3, 44, 17, cd[5])   # warm birch apron
    cv.hline(3, 44, 18, cd[3])

    # --- LEFT: HOT-PLATE WAX MELTER & STAINLESS POURING PITCHER (x=5..14, y=2..15) ---
    # Electric hot-plate base (x=5..14, y=12..15)
    cv.rect(5, 12, 14, 15, ku[1])
    cv.hline(6, 13, 12, ku[3])
    cv.px(7, 14, rd[4])  # glowing red heater LED
    cv.px(12, 14, st[4])  # temp dial
    # Gleaming cylindrical stainless wax pouring pitcher (x=7..13, y=4..13)
    draw_zinc_pail(cv, 7, 4, 7, 9)
    # Melted golden-cream soy wax inside elliptical top mouth (x=8..12, y=5)
    cv.hline(8, 12, 5, cr[6])
    # Black pitcher handle on left (x=5..6, y=6..10)
    cv.vline(5, 6, 10, ku[1])
    cv.px(6, 6, ku[1])
    cv.px(6, 10, ku[1])
    # Angled stainless wax thermometer sticking out top-right (y=2..4)
    cv.px(12, 4, st[5])
    cv.px(13, 3, st[6])
    cv.px(14, 2, rd[4])

    # --- CENTER: SILICONE MOLDS & PASTEL HANDMADE PILLAR CANDLES (x=15..31, y=4..15) ---
    # Terrazzo / birch tray mat (x=15..31, y=11..15) with crisp bottom edge
    cv.rect(15, 11, 31, 15, kn[2])
    cv.rect(16, 11, 30, 14, kn[4])

    # 1) White ribbed silicone cylinder mold filled with yellow wax (x=15..18, y=9..14)
    cv.rect(15, 9, 18, 14, cw[3])
    cv.vline(15, 9, 14, wh[6])
    cv.hline(15, 18, 14, kn[1])  # contact shadow on tray
    cv.hline(16, 17, 9, yl[5])   # yellow poured wax top

    # 2) Tall blush-pink ribbed pillar candle (x=19..22, y=5..13)
    cv.rect(19, 6, 22, 13, pk[4])
    cv.vline(19, 6, 13, pk[5])
    cv.vline(22, 6, 13, pk[2])
    cv.hline(19, 22, 13, kn[1])  # grounding contact shadow
    cv.hline(19, 22, 5, pk[5])   # top ellipse
    cv.px(20, 4, ku[2])          # cotton wick

    # 3) Cozy lit cream soy jar candle with warm glowing flame! (x=23..26, y=5..14)
    cv.rect(23, 8, 26, 14, cr[6])
    cv.vline(23, 8, 13, wh[6])
    cv.vline(26, 8, 14, kn[2])
    cv.hline(23, 26, 14, kn[1])  # grounding contact shadow
    cv.hline(23, 26, 10, cd[4])  # kraft apothecary label
    cv.px(24, 6, or_[4])         # warm candle flame!
    cv.px(24, 5, yl[5])
    cv.px(25, 6, yl[5])

    # 4) Sage-mint pastel bubble cube candle (x=27..30, y=8..14)
    cv.rect(27, 9, 30, 14, tl[4])
    cv.px(27, 9, tl[5])
    cv.px(29, 9, tl[5])
    cv.px(27, 11, tl[5])
    cv.px(29, 11, tl[5])
    cv.vline(30, 9, 14, tl[2])
    cv.hline(27, 30, 14, kn[1])
    cv.px(28, 8, wh[6])  # wick

    # --- RIGHT: AMBER FRAGRANCE OIL BOTTLES & DRIED FLOWERS (x=32..43, y=3..15) ---
    # Wooden mini tier stand (x=32..38, y=9..12)
    cv.rect(32, 9, 38, 12, cd[3])
    cv.hline(32, 38, 12, wd[2])
    # 3 amber-glass essential oil dropper bottles (x=32, 34, 36, y=5..10)
    for ax in (32, 34, 36):
        cv.rect(ax, 7, ax + 1, 10, wd[2])
        cv.px(ax, 8, wh[6])      # tiny white scent label
        cv.px(ax + 1, 7, or_[3]) # amber glint
        cv.px(ax, 6, ku[1])      # black rubber dropper bulb

    # Ceramic vase & bowl of dried lavender, rosebuds & orange slice (x=38..43, y=4..15)
    cv.rect(39, 9, 42, 14, wh[5])
    cv.vline(39, 9, 13, wh[6])
    cv.vline(42, 9, 14, cw[2])
    cv.hline(39, 42, 14, kn[1])  # grounding contact shadow on cream top
    # Dried botanicals bouquet above vase (y=4..8)
    cv.px(39, 6, nv[4])
    cv.px(39, 5, nv[5])
    cv.px(40, 7, md[4])
    cv.px(41, 5, pk[4])
    cv.px(41, 6, pk[5])
    cv.px(42, 6, P["straw"][4])
    cv.px(42, 7, md[5])
    # Dried orange slice on tabletop front-right (x=35..37, y=13..14)
    cv.rect(35, 13, 37, 14, or_[4])
    cv.px(36, 13, yl[5])

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c17-baking-class-is (4x2 = 64x32, Class A)
# ---------------------------------------------------------------------------
def gen_baking_class_is() -> Canvas:
    cv = Canvas(4, 2)
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    md = P["midori"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    ku = P["kuro"]
    st = P["steel"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]

    # Ground contact shadow
    cv.shadow(3, 28, 62, 30, P["asphalt"][1])

    # --- ISLAND BODY (x=2..61, y=6..29) — straight vertical ends! ---
    cv.rect(2, 6, 61, 29, wd[0])

    # Sage-mint & cream Shaker cabinet base (y=18..28)
    cv.rect(3, 18, 60, 28, md[5])
    # Left & right Shaker cabinet doors (x=4..19 and x=44..59)
    for dx0, dx1 in [(4, 11), (12, 19), (44, 51), (52, 59)]:
        cv.border(dx0, 19, dx1, 27, md[3])
        cv.rect(dx0 + 1, 20, dx1 - 1, 26, md[4])
    # Brass knobs
    for kx in (10, 13, 50, 53):
        cv.px(kx, 23, yl[4])

    # Center open baker's sheet-pan & bowl storage bay (x=21..42, y=19..27)
    cv.rect(21, 19, 42, 27, wd[1])
    cv.hline(21, 42, 23, cd[4])
    # Stacked silver aluminum baking trays & copper muffin pan on upper shelf
    cv.hline(23, 31, 21, st[6])
    cv.hline(23, 31, 22, st[4])
    cv.rect(33, 20, 40, 22, or_[3])
    cv.hline(33, 40, 20, or_[4])
    # Ceramic mixing bowls on lower shelf
    cv.rect(23, 25, 29, 27, wh[5])
    cv.hline(23, 29, 25, wh[6])
    cv.rect(32, 24, 39, 27, cr[5])
    cv.hline(32, 39, 24, cr[6])
    # Plinth line
    cv.hline(3, 60, 28, md[3])

    # --- CLASS A 11px DEEP HONEY-OAK BUTCHER-BLOCK ISLAND TOP (x=2..61, y=6..17) ---
    cv.rect(3, 7, 60, 15, cd[5])
    # Subtle butcher-block alternating warm strips
    for by in (8, 11, 14):
        for bx in range(4 + (by % 3) * 2, 58, 8):
            cv.hline(bx, min(59, bx + 4), by, fw[5] if by != 11 else cd[4])
    cv.hline(3, 60, 7, cd[6])
    cv.hline(3, 60, 16, cd[6])  # crisp 1px front highlight edge
    cv.hline(3, 60, 17, cd[3])  # 1px front bevel

    # --- LEFT: RETRO CORAL-RED TILT-HEAD STAND MIXER (x=5..16, y=2..14) ---
    # Mixer base plate (x=6..15, y=12..14)
    cv.rect(6, 12, 15, 14, rd[3])
    cv.hline(6, 15, 13, rd[4])
    # Stainless steel mixing bowl (x=9..15, y=7..13) heaped with whipped white meringue
    draw_zinc_pail(cv, 9, 7, 7, 6)
    cv.hline(10, 14, 7, wh[6])
    cv.hline(10, 13, 6, wh[6])
    # Rear upright column (x=6..8, y=5..13)
    cv.rect(6, 5, 8, 13, rd[4])
    cv.vline(6, 5, 13, rd[5])
    # Rounded glossy tilt-head motor housing overhanging bowl (x=6..14, y=2..6)
    cv.rect(6, 2, 14, 5, rd[4])
    cv.hline(7, 13, 2, rd[5])
    cv.hline(7, 12, 3, pk[5])  # glossy top-left highlight
    cv.hline(6, 14, 5, st[5])  # chrome trim band

    # --- CENTER-LEFT: VEINED MARBLE PASTRY BOARD #1, DOUGH & ROLLING PIN (x=18..31, y=7..15) ---
    cv.rect(18, 8, 31, 14, wh[6])
    cv.vline(31, 8, 14, cw[3])
    cv.hline(18, 31, 15, cd[2])  # crisp 1px marble slab shadow/thickness against oak!
    # Subtle diagonal marble veins
    for vx, vy in [(20, 9), (21, 10), (28, 12), (29, 13)]:
        cv.px(vx, vy, cw[4])
    # Rolled golden butter pastry dough sheet (x=21..28, y=10..13)
    cv.ellipse(24.5, 11.8, 3.8, 1.8, yl[4])
    cv.ellipse(24.2, 11.6, 3.0, 1.3, yl[5])
    cv.px(23, 11, cr[6])
    # Wooden rolling pin with side handles (x=19..29, y=8..9)
    cv.hline(19, 20, 9, wd[2])   # left handle
    cv.hline(28, 29, 9, wd[2])   # right handle
    cv.rect(21, 8, 27, 9, cd[4])
    cv.hline(21, 27, 8, cd[6])
    # Flour dusting specks
    cv.px(19, 13, wh[6])
    cv.px(30, 11, wh[6])

    # --- CENTER-RIGHT: MARBLE PASTRY BOARD #2, FLOUR BOWL & WHISK (x=33..46, y=6..15) ---
    cv.rect(33, 8, 45, 14, wh[6])
    cv.vline(45, 8, 14, cw[3])
    cv.hline(33, 45, 15, cd[2])  # crisp 1px marble slab shadow/thickness against oak!
    cv.px(35, 9, cw[4])
    cv.px(36, 10, cw[4])
    # Cut cookie/scone dough rounds on left of marble board
    for cx, cy in [(35, 12), (38, 11), (37, 13)]:
        cv.rect(cx, cy, cx + 1, cy + 1, yl[5])
        cv.px(cx, cy, cr[6])
    # Stainless flour mixing bowl heaped with snowy flour (x=40..46, y=6..11)
    draw_zinc_pail(cv, 40, 7, 7, 5)
    cv.hline(41, 45, 7, wh[6])
    cv.hline(42, 44, 6, wh[6])
    # Wire balloon whisk (x=39..43, y=13..14)
    cv.hline(39, 40, 13, ku[2])
    cv.hline(41, 43, 13, st[6])
    cv.hline(41, 43, 14, st[4])

    # --- RIGHT: EGGS, PIPING BAG & COOLING RACK OF FRESH CROISSANTS (x=48..59, y=6..15) ---
    # Ceramic bowl of brown & white eggs (x=48..52, y=7..10)
    cv.rect(48, 8, 52, 10, cw[4])
    cv.px(49, 7, cd[5])  # brown egg
    cv.px(50, 7, wh[6])  # white egg
    cv.px(51, 8, cd[6])  # brown egg
    # Pink icing piping bag (x=48..52, y=12..14)
    cv.rect(49, 12, 52, 14, pk[4])
    cv.hline(49, 51, 12, pk[5])
    cv.px(48, 13, st[6])  # metal star nozzle

    # Wire cooling rack with 3 golden baked croissants / berry tarts (x=53..59, y=8..15)
    cv.rect(53, 8, 59, 15, ku[2])
    for wx in range(54, 59, 2):
        cv.vline(wx, 8, 15, st[4])
    for gy in (9, 12):
        cv.rect(54, gy, 58, gy + 1, or_[4])
        cv.px(55, gy, yl[5])
        cv.px(57, gy, rd[4])  # strawberry glaze accent

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c17-calligraphy-desk (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------
def gen_calligraphy_desk() -> Canvas:
    cv = Canvas(3, 2)
    wd = P["wood"]
    dw = P["darkwood"]
    ch = P["cha"]
    wh = P["white"]
    cr = P["cream"]
    ku = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    md = P["midori"]
    sw = P["straw"]

    # Ground contact shadow
    cv.shadow(3, 28, 46, 30, P["asphalt"][1])

    # --- WALNUT LEGS & LOWER SCROLL SHELF (y=20..29) ---
    # Rear legs (darker, y=20..27)
    cv.rect(7, 20, 8, 27, dw[2])
    cv.rect(39, 20, 40, 27, dw[2])
    # Lower wooden stretcher shelf (x=5..42, y=24..27)
    cv.rect(5, 24, 42, 27, dw[0])
    cv.rect(6, 24, 41, 25, ch[4])
    cv.hline(6, 41, 26, wd[3])
    # Rolled white rice-paper scrolls (화선지 두루마리) & celadon bowl on lower shelf
    for sx, band in [(9, rd[4]), (16, nv[3]), (23, rd[3])]:
        cv.rect(sx, 22, sx + 5, 24, wh[5])
        cv.hline(sx, sx + 5, 22, wh[6])
        cv.vline(sx + 2, 22, 24, band)
    cv.rect(32, 22, 37, 24, md[5])
    cv.hline(32, 37, 22, md[6])

    # Front square walnut legs (x=4..6 and x=41..43, y=20..29)
    for lx in (4, 41):
        cv.rect(lx, 20, lx + 2, 29, dw[0])
        cv.vline(lx + 1, 21, 28, ch[4])

    # --- CLASS A 10px DEEP WALNUT/ROSEWOOD CALLIGRAPHY TABLETOP (x=2..45, y=8..20) ---
    cv.rect(2, 8, 45, 20, dw[0])
    cv.rect(3, 9, 44, 16, ch[4])
    cv.hline(3, 44, 9, ch[5])
    # Subtle warm rosewood grain ticks
    for gx, gy in [(5, 12), (6, 12), (35, 11), (36, 11), (30, 15)]:
        cv.px(gx, gy, ch[3])
    cv.hline(3, 44, 17, ch[6])  # crisp 1px front walnut highlight edge
    # Traditional carved front apron with twin shallow drawers & brass pulls (y=18..19)
    cv.hline(3, 44, 18, wd[4])
    cv.hline(3, 44, 19, wd[2])
    cv.hline(14, 16, 18, yl[4])
    cv.hline(31, 33, 18, yl[4])

    # --- LEFT-CENTER: DARK FELT PAD (서예 담요), RICE PAPER, BRASS PAPERWEIGHT & CALLIGRAPHY ---
    # Deep charcoal-navy wool felt pad (x=5..27, y=9..16)
    cv.rect(5, 9, 27, 16, nv[0])
    cv.rect(6, 10, 26, 15, ku[1])

    # Crisp white Mulberry rice paper sheet (화선지, x=7..25, y=10..15)
    cv.rect(7, 10, 25, 15, wh[6])
    cv.hline(7, 25, 15, cr[5])

    # Solid brass bar paperweight (문진, x=10..22, y=9..10)
    cv.hline(10, 22, 9, yl[5])
    cv.hline(10, 22, 10, or_[3])
    cv.px(16, 8, yl[5])  # tiny center brass knob

    # Expressive black sumi-ink brush calligraphy strokes across rice paper!
    for ix, iy in [
        (21, 11), (21, 12), (20, 13), (22, 13), (21, 14),  # right character
        (16, 11), (17, 11), (16, 12), (16, 13), (17, 13),  # middle character
        (12, 11), (13, 12), (12, 13), (11, 14),            # left character
    ]:
        cv.px(ix, iy, ku[0])
    # Crisp 2x2 vermilion red artist seal stamp (낙관) at bottom-left of paper!
    cv.rect(8, 13, 9, 14, rd[4])
    cv.px(8, 13, rd[3])

    # --- MIDDLE-RIGHT: BLACK SLATE INKSTONE (벼루), INKSTICK & CELADON WATER DROPPER ---
    # Carved black slate inkstone (x=28..33, y=10..15)
    cv.rect(28, 10, 33, 15, ku[2])
    cv.rect(29, 11, 32, 14, ku[0])  # glossy black sumi-ink pool
    cv.px(29, 11, st[4])            # wet ink highlight
    # Angled inkstick (먹) resting across lower-right rim of inkstone
    cv.px(32, 13, ku[3])
    cv.px(33, 14, ku[1])
    cv.px(32, 14, yl[4])            # tiny gold-leaf character on inkstick

    # Tiny celadon water dropper (연적, x=34..35, y=9..10)
    cv.rect(34, 9, 35, 10, md[5])
    cv.px(34, 9, md[6])

    # Round porcelain vermilion seal-paste box (인주함, x=34..35, y=13..15)
    cv.rect(34, 13, 35, 15, wh[5])
    cv.px(35, 13, rd[4])
    cv.px(34, 13, wh[6])

    # --- FAR RIGHT: UPRIGHT WOODEN BRUSH-HANGER RACK (필가 / 붓걸이, x=37..45, y=1..15) ---
    # Solid wooden base on tabletop (x=37..45, y=14..15)
    cv.rect(37, 14, 45, 15, dw[1])
    cv.hline(38, 44, 14, ch[4])
    # Twin dark-wood vertical posts (x=37 and x=45, y=2..14)
    cv.vline(37, 2, 14, dw[1])
    cv.vline(45, 2, 14, dw[1])
    # Sculpted top crossbar with upturned traditional finials (x=36..45, y=2)
    cv.hline(36, 45, 2, dw[1])
    cv.hline(38, 44, 2, ch[4])
    cv.px(36, 1, dw[1])
    cv.px(45, 1, dw[1])

    # Three well-spaced hanging bamboo-shaft calligraphy brushes (x=39, 41, 43)
    brushes = [
        (39, 3, 8, wh[6], ku[0]),   # large goat-hair brush dipped in ink
        (41, 3, 7, sw[5], ku[1]),   # medium weasel-hair brush
        (43, 3, 6, wh[5], ku[0]),   # fine detail brush
    ]
    for bx, y_top, y_shaft_end, tip_hi, tip_ink in brushes:
        cv.px(bx, y_top, rd[3])                      # red hanging silk loop
        cv.vline(bx, y_top + 1, y_shaft_end, sw[4])  # bamboo shaft
        cv.px(bx, y_shaft_end + 1, tip_hi)           # brush tuft upper
        cv.px(bx, y_shaft_end + 2, tip_ink)          # ink-dipped brush point

    return cv


ITEMS = [
    ("mo2k-c17-artist-easel-oil", 2, 3, "C", gen_artist_easel_oil),
    ("mo2k-c17-paint-cart-art", 2, 2, "C", gen_paint_cart_art),
    ("mo2k-c17-plaster-cast-sh", 3, 3, "A", gen_plaster_cast_sh),
    ("mo2k-c17-webtoon-desk", 3, 2, "A", gen_webtoon_desk),
    ("mo2k-c17-flower-fridge", 3, 3, "A", gen_flower_fridge),
    ("mo2k-c17-florist-wrap-tb", 4, 2, "A", gen_florist_wrap_tb),
    ("mo2k-c17-flower-step-rack", 3, 2, "A", gen_flower_step_rack),
    ("mo2k-c17-candle-craft-tb", 3, 2, "A", gen_candle_craft_tb),
    ("mo2k-c17-baking-class-is", 4, 2, "A", gen_baking_class_is),
    ("mo2k-c17-calligraphy-desk", 3, 2, "A", gen_calligraphy_desk),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * cell_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "Modern Objects 2000 - c17_b08 (Atelier, Webtoon, Florist & Baking 10) | 4x Nearest QA Sheet | Locked: fable-city.json",
        fill=(232, 234, 240, 255),
        font=font,
    )

    for idx, (item_id, wt, ht, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * (cell_w + 12)
        cy0 = header_h + row * (cell_h + 12)
        cx1 = cx0 + cell_w - 1
        cy1 = cy0 + cell_h - 1

        dr.rectangle([cx0, cy0, cx1, cy1], fill=(37, 40, 52, 255), outline=(72, 78, 98, 255))
        dr.text((cx0 + 10, cy0 + 8), f"{idx + 1}. {item_id}", fill=(240, 242, 248, 255), font=font)
        cls_col = (118, 214, 168, 255) if fcls == "A" else (126, 188, 242, 255)
        dr.text(
            (cx0 + 10, cy0 + 24),
            f"{wt}x{ht} ({wt * 16}x{ht * 16}px)  [Class {fcls}]",
            fill=cls_col,
            font=font,
        )

        # Inner stage area
        st_x0, st_y0 = cx0 + 10, cy0 + 44
        st_x1, st_y1 = cx1 - 10, cy1 - 10
        dr.rectangle([st_x0, st_y0, st_x1, st_y1], fill=(50, 54, 68, 255), outline=(66, 72, 90, 255))

        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        ox = (st_x0 + st_x1 - up.width) // 2
        oy = (st_y0 + st_y1 - up.height) // 2

        # 16x16 (64x64 at 4x) tile grid guide lines behind sprite
        for gx in range(0, up.width + 1, 64):
            dr.line([(ox + gx, oy), (ox + gx, oy + up.height)], fill=(68, 74, 92, 255))
        for gy in range(0, up.height + 1, 64):
            dr.line([(ox, oy + gy), (ox + up.width, oy + gy)], fill=(68, 74, 92, 255))

        sheet.alpha_composite(up, (ox, oy))

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for item_id, wt, ht, fcls, fn in ITEMS:
        cv = fn()
        out_file = PIECES_DIR / f"{item_id}.png"
        cv.verify_and_save(out_file)
        rendered.append((item_id, wt, ht, fcls, cv.img))
        print(f"OK {item_id}.png ({cv.w}x{cv.h})")
    build_preview_4x(rendered)
    print(f"OK preview_4x.png -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
