#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for micro-batch modern_city-b09 (10 items, 48x32).

Every sprite is individually hand-authored with custom 3/4 top-down geometry,
non-boxy silhouettes, upper-left directional lighting, rich material texture,
and strict hunter-gate.json palette & binary alpha compliance.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b09_out"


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
    """Minimal pixel buffer (strictly binary alpha, no shared box templates)."""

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
# 1. mc-in-opus-library-shelf (48x32) - 도서관 서가 ("통로에 선 3칸 나무 서가.")
# ---------------------------------------------------------------------------
def build_library_shelf() -> Canvas:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    ea = P["earth"]
    ku = P["kuro"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    fo = P["foliage"]
    tl = P["teal"]
    og = P["orange"]
    ak = P["aka"]

    # Grounded contact shadow (offset lower-right from upper-left light)
    c.hline(3, 46, 30, ku[1])
    c.hline(4, 45, 31, ku[0])

    # Carved wooden bracket feet (4 pilasters touching floor at y=28..30)
    for fx in (2, 15, 30, 42):
        fw = 4 if fx in (2, 42) else 3
        c.span(fx, 28, fx + fw - 1, 30, dw[1])
        c.span(fx + 1, 28, fx + fw - 2, 29, ch[2])
        c.px(fx + 1, 28, ch[3])
    # Recessed under-skirt shadow gap between feet
    c.hline(6, 14, 29, ku[0])
    c.hline(18, 29, 29, ku[0])
    c.hline(33, 41, 29, ku[0])

    # Overhanging crown cornice + 6px deep 3/4 wooden top deck (x=1..46, y=2..8)
    c.hline(2, 45, 1, dw[1])
    c.vline(1, 2, 7, dw[1])
    c.vline(46, 2, 7, dw[1])
    c.span(2, 2, 45, 6, ch[4])
    # Upper-left sunlit sheen & wood grain streaks across top plane
    c.hline(2, 32, 2, ch[5])
    c.hline(3, 22, 3, ch[5])
    for gx, gy, gc in [
        (5, 4, ea[3]), (6, 4, ea[3]), (7, 4, ch[5]),
        (13, 3, ch[3]), (14, 3, ch[3]), (19, 5, ch[5]), (20, 5, ch[6]),
        (26, 3, ch[3]), (27, 3, ch[3]), (31, 4, ea[2]),
        (38, 5, ch[3]), (39, 5, ch[3]), (42, 3, ch[3]),
    ]:
        c.px(gx, gy, gc)
    # Crisp 1px front crown bevel + 1px cornice overhang shadow
    c.hline(2, 45, 7, ch[6])
    c.hline(35, 45, 7, ch[5])
    c.hline(2, 45, 8, dw[0])

    # Top-of-shelf props breaking roofline silhouette:
    # Left: brass library call-number easel sign ("A3") at x=6..11, y=0..4
    c.span(6, 0, 11, 3, dw[1])
    c.span(7, 1, 10, 2, og[4])
    c.px(7, 1, og[5])
    c.px(8, 2, dw[1])
    c.px(10, 1, wh[6])
    c.hline(6, 11, 4, ch[2])
    # Right: flat stacked reference folios lying on top plane at x=33..41, y=0..5
    c.span(33, 2, 41, 5, rd[1])
    c.span(34, 2, 40, 3, rd[3])
    c.hline(34, 40, 4, wh[5])  # page fore-edge
    c.span(34, 0, 39, 2, nv[2])
    c.hline(35, 38, 0, nv[4])
    c.hline(35, 38, 1, wh[5])

    # Main bookcase carcass (x=2..45, y=9..28)
    c.vline(2, 9, 28, dw[1])
    c.vline(45, 9, 28, dw[0])
    # 4 vertical fluted wooden mullions: x=3..4, x=16..17, x=30..31, x=43..44
    for mx, lit, shd in [(3, ch[4], ch[3]), (16, ch[4], ch[2]), (30, ch[4], ch[2]), (43, ch[3], ch[2])]:
        c.vline(mx, 9, 27, lit)
        c.vline(mx + 1, 9, 27, shd)
    # Brass classification plaques on center mullions
    for mx in (16, 30):
        c.px(mx, 12, og[5])
        c.px(mx + 1, 12, og[3])

    # Recessed dark oak interior back wall across 3 bays:
    # Bay 1: x=5..15, Bay 2: x=18..29, Bay 3: x=32..42
    bays = [(5, 15), (18, 29), (32, 42)]
    for bx0, bx1 in bays:
        c.span(bx0, 9, bx1, 17, dw[0])
        c.hline(bx0, bx1, 9, dw[0])
        c.span(bx0, 20, bx1, 26, dw[0])
        # Middle shelf (2px 3/4 visible lip + underside shadow)
        c.hline(bx0, bx1, 18, ch[5])
        c.hline(bx0, bx1, 19, ch[2])
    # Bottom plinth rail
    c.hline(3, 44, 27, ch[5])
    c.hline(3, 44, 28, ch[2])

    # Helper to draw bespoke individual book spines
    def book(x: int, w: int, y_top: int, y_bot: int, ramp: list, tag: bool = True, band: int = -1) -> None:
        c.vline(x, y_top, y_bot, ramp[3] if len(ramp) > 3 else ramp[-1])
        if w >= 2:
            c.vline(x + 1, y_top, y_bot, ramp[2])
        if w >= 3:
            c.vline(x + 2, y_top, y_bot, ramp[1])
        # Top fore-edge page peek in 3/4 view
        c.hline(x, x + w - 1, y_top, wh[4])
        c.px(x, y_top + 1, ramp[4] if len(ramp) > 4 else ramp[-1])
        if band >= 0 and y_top + band < y_bot:
            c.hline(x, x + w - 1, y_top + band, og[4])
        if tag and y_bot - 1 > y_top + 1:
            c.px(x, y_bot - 1, wh[5])

    # Upper Tier Books (y_bot = 17)
    # Bay 1 (x=5..15): tall encyclopedias + leaning volume
    book(5, 2, 11, 17, nv, tag=True, band=2)
    book(7, 2, 10, 17, rd, tag=True, band=3)
    book(9, 2, 11, 17, fo, tag=False, band=2)
    book(11, 1, 12, 17, ch, tag=True)
    # Leaning teal volume at x=12..15
    c.line(13, 11, 15, 17, tl[3])
    c.line(12, 11, 14, 17, tl[4])
    c.px(13, 11, wh[5])

    # Bay 2 (x=18..29): dense colorful research volumes
    book(18, 2, 10, 17, ch, tag=True, band=2)
    book(20, 2, 11, 17, bl, tag=True)
    book(22, 2, 10, 17, bl, tag=True)
    book(24, 1, 12, 17, ak, tag=False)
    book(25, 2, 10, 17, rd, tag=True, band=2)
    book(27, 3, 11, 17, nv, tag=True, band=3)

    # Bay 3 (x=32..42): books + metal L-bookend + open space
    book(32, 2, 10, 17, fo, tag=True, band=2)
    book(34, 2, 11, 17, rd, tag=True)
    book(36, 2, 12, 17, ch, tag=False, band=2)
    # Steel bookend holding books at x=38..39
    c.vline(38, 13, 17, P["steel"][4])
    c.hline(38, 40, 17, P["steel"][3])
    # Small decorative globe/archival box at x=40..42
    c.span(40, 13, 42, 17, ea[3])
    c.hline(40, 42, 13, wh[4])
    c.px(41, 15, wh[5])

    # Lower Tier Books (y_bot = 26)
    # Bay 1 (x=5..15): heavy oversized art/atlas folios
    book(5, 3, 21, 26, rd, tag=True, band=2)
    book(8, 2, 20, 26, nv, tag=True)
    book(10, 2, 21, 26, nv, tag=True)
    book(12, 2, 20, 26, ch, tag=False, band=2)
    book(14, 2, 22, 26, tl, tag=True)

    # Bay 2 (x=18..29): horizontal stack on left + vertical row on right
    c.span(18, 25, 22, 26, nv[2])
    c.hline(18, 22, 25, nv[4])
    c.span(18, 23, 22, 24, rd[3])
    c.px(22, 24, wh[5])
    c.span(19, 21, 22, 22, ch[5])
    book(23, 2, 20, 26, fo, tag=True, band=2)
    book(25, 2, 21, 26, bl, tag=True)
    book(27, 3, 20, 26, ch, tag=True, band=2)

    # Bay 3 (x=32..42): bound periodicals
    book(32, 2, 21, 26, nv, tag=True)
    book(34, 2, 21, 26, nv, tag=True)
    book(36, 2, 21, 26, nv, tag=True)
    book(38, 2, 20, 26, ak, tag=True, band=2)
    book(40, 3, 21, 26, fo, tag=True, band=2)

    return c


# ---------------------------------------------------------------------------
# 2. mc-in-opus-mci-sofa-n (48x32) - 3인 소파(북향)
# ---------------------------------------------------------------------------
def build_sofa_north() -> Canvas:
    c = Canvas(48, 32)
    nv = P["navy"]
    bl = P["blue"]
    ch = P["cha"]
    dw = P["darkwood"]
    ku = P["kuro"]
    wh = P["white"]
    og = P["orange"]
    tl = P["teal"]

    # Grounded contact shadow under 4 splayed wooden legs & walnut frame
    c.hline(4, 44, 29, ku[1])
    c.hline(3, 45, 30, ku[0])
    c.hline(5, 44, 31, ku[0])

    # 4 mid-century tapered walnut legs (outer legs subtly splayed, y=26..30)
    c.px(5, 26, ch[4]); c.px(6, 26, ch[2])
    c.px(5, 27, ch[4]); c.px(6, 27, ch[2])
    c.px(4, 28, ch[4]); c.px(5, 28, ch[2])
    c.px(4, 29, ch[3]); c.px(5, 29, dw[2])
    c.px(4, 30, ch[2])

    for lx in (17, 29):
        c.vline(lx, 26, 29, ch[3])
        c.vline(lx + 1, 26, 29, dw[2])

    c.px(41, 26, ch[3]); c.px(42, 26, dw[2])
    c.px(41, 27, ch[3]); c.px(42, 27, dw[2])
    c.px(42, 28, ch[3]); c.px(43, 28, dw[1])
    c.px(42, 29, ch[2]); c.px(43, 29, dw[1])
    c.px(43, 30, dw[2])

    # --- U-Shaped North-Facing Plan: Armrests jut NORTH (y=2..24) flanking seat deck (y=4..9) ---
    # Left padded bolster armrest extending North (x=2..7, y=2..24)
    c.hline(3, 6, 2, nv[1])
    c.span(2, 3, 7, 9, nv[4])
    c.hline(3, 6, 3, nv[5])
    c.vline(2, 4, 24, nv[1])
    c.vline(3, 4, 23, nv[4])
    c.vline(4, 5, 23, nv[3])
    c.vline(7, 3, 7, nv[2])  # inner armrest wall dropping to seat

    # Right padded bolster armrest extending North (x=40..45, y=2..24)
    c.hline(41, 44, 2, nv[1])
    c.span(40, 3, 45, 9, nv[3])
    c.hline(41, 44, 3, nv[4])
    c.vline(40, 3, 7, nv[1])  # inner armrest shadow wall
    c.vline(43, 5, 23, nv[2])
    c.vline(44, 4, 23, nv[1])
    c.vline(45, 4, 24, nv[0])

    # North-facing 3-cushion seat deck visible ahead of the backrest (x=8..39, y=4..8)
    for sx0, sx1 in [(8, 17), (18, 29), (30, 39)]:
        c.hline(sx0 + 1, sx1 - 1, 4, nv[1])
        c.span(sx0, 5, sx1, 8, nv[3])
        c.hline(sx0 + 1, sx1 - 1, 5, nv[4])
    c.vline(17, 5, 8, nv[1])
    c.vline(29, 5, 8, nv[1])

    # Cozy angled throw pillows tucked against north inner corners of armrests!
    # Left warm cream-gold pillow (x=8..13, y=2..7)
    c.hline(9, 12, 2, wh[3])
    c.span(8, 3, 13, 6, wh[5])
    c.hline(9, 12, 3, wh[6])
    c.px(10, 4, og[5])
    c.px(11, 5, og[4])
    c.hline(9, 13, 7, nv[1])
    # Right sage-teal accent pillow (x=34..39, y=2..7)
    c.hline(35, 38, 2, tl[2])
    c.span(34, 3, 39, 6, tl[4])
    c.hline(35, 38, 3, tl[5])
    c.px(38, 5, tl[2])
    c.hline(34, 38, 7, nv[1])

    # --- Thick 6px 3/4 Upholstered Backrest Top Plane (x=5..42, y=7..12) ---
    # 3 plump rounded cushion crests across the back
    for bx0, bx1, is_left in [(5, 16, True), (18, 29, False), (31, 42, False)]:
        c.hline(bx0 + 1, bx1 - 1, 7, nv[1])
        c.span(bx0, 8, bx1, 12, nv[4])
        c.hline(bx0 + 1, bx1 - 1, 8, nv[5])
        if is_left:
            c.hline(bx0 + 1, bx1 - 2, 9, bl[5])
        else:
            c.hline(bx0 + 1, bx1 - 2, 9, nv[5])
        # Tailored piping welt along south upper edge of backrest (y=12)
        c.hline(bx0, bx1, 12, bl[5] if bx0 < 30 else nv[5])
    for cx in (17, 30):
        c.px(cx, 8, nv[1])
        c.vline(cx, 9, 12, nv[2])

    # --- Clean, Plush Rear Upholstered Back Face (x=5..42, y=13..24, zero drawer seams!) ---
    c.span(5, 13, 42, 24, nv[2])
    # Smooth upper-left to lower-right fabric volume gradient across each cushion back
    for bx0, bx1, bias in [(5, 16, 1), (18, 29, 1), (31, 42, 0)]:
        c.span(bx0, 13, bx1 - 1, 17 + bias, nv[3])
        c.hline(bx0 + 1, bx1 - 2, 13, nv[4] if bias else nv[3])
        c.span(bx0 + 1, 22, bx1, 24, nv[1])
    # Subtle vertical cushion tailoring grooves only in upper backrest zone (y=13..20) into unified lower deck
    for cx in (17, 30):
        c.vline(cx, 13, 21, nv[1])
        c.px(cx, 22, nv[1])
    c.hline(4, 43, 24, nv[0])

    # Warm walnut perimeter base frame along bottom (x=3..44, y=25..26)
    c.hline(3, 44, 25, ch[5])
    c.hline(31, 44, 25, ch[4])
    c.hline(3, 44, 26, ch[2])
    c.px(2, 25, dw[1])
    c.px(45, 25, dw[0])

    return c


# ---------------------------------------------------------------------------
# 3. mc-in-opus-museum-painting-large (48x32) - 대형 금박 액자 풍경화
# ---------------------------------------------------------------------------
def build_museum_painting() -> Canvas:
    c = Canvas(48, 32)
    ch = P["cha"]
    og = P["orange"]
    ak = P["aka"]
    dw = P["darkwood"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    gl = P["glass"]
    kw = P["kawara"]
    fo = P["foliage"]
    gr = P["green"]
    mi = P["midori"]

    # Wall drop shadow shifted down-right under sculpted gilt frame (x=3..43, y=29..30)
    c.hline(4, 43, 29, ku[1])
    c.hline(5, 42, 30, ku[0])
    c.vline(43, 6, 29, ku[1])

    # Baroque carved gilt frame (x=2..42, y=3..28) with sculpted corner acanthus flourishes
    # Outer dark bronze contour with carved notched silhouette (not a plain rectangle!)
    c.hline(2, 8, 3, ch[1])
    c.hline(19, 25, 3, ch[1])
    c.hline(36, 42, 3, ch[1])
    c.hline(9, 18, 4, ch[1])
    c.hline(26, 35, 4, ch[1])

    c.hline(2, 8, 28, ch[0])
    c.hline(19, 25, 28, ch[0])
    c.hline(36, 42, 28, ch[0])
    c.hline(9, 18, 27, ch[0])
    c.hline(26, 35, 27, ch[0])

    c.vline(2, 3, 8, ch[1])
    c.vline(2, 13, 18, ch[1])
    c.vline(2, 23, 28, ch[1])
    c.vline(3, 9, 12, ch[1])
    c.vline(3, 19, 22, ch[1])

    c.vline(42, 3, 8, ch[0])
    c.vline(42, 13, 18, ch[0])
    c.vline(42, 23, 28, ch[0])
    c.vline(41, 9, 12, ch[0])
    c.vline(41, 19, 22, ch[0])

    # 3/4 Top plane of thick gilt frame (y=4..6) + front molded bevels
    c.span(3, 4, 41, 27, ch[4])
    c.hline(3, 41, 4, ch[6])
    c.hline(4, 40, 5, og[4])
    c.hline(5, 39, 6, ak[7])  # gleaming front gold ridge

    # Carved acanthus gold corner medallions & center crest
    for cx, cy in [(3, 4), (40, 4), (3, 26), (40, 26), (21, 4), (21, 26)]:
        c.px(cx, cy, og[5])
        c.px(cx + 1, cy, ak[7])
        c.px(cx, cy + 1, ch[6])
        c.px(cx + 1, cy + 1, og[3])

    # Left & right fluted gilt moldings
    c.vline(4, 6, 26, og[5])
    c.vline(5, 6, 26, ch[5])
    for by in range(7, 26, 3):
        c.px(4, by, ak[7])
        c.px(40, by, og[4])
    c.vline(39, 6, 26, ch[5])
    c.vline(40, 6, 26, ch[3])

    # Bottom stepped gilt ledge (3/4 inner sill catches light at y=25)
    c.hline(5, 39, 25, og[5])
    c.hline(4, 40, 26, ch[5])
    c.hline(3, 41, 27, ch[2])

    # Inner linen/ivory liner & rabbet shadow around canvas (x=6..38, y=7..24)
    c.hline(6, 38, 7, dw[1])
    c.vline(6, 7, 24, dw[1])
    c.hline(6, 38, 24, wh[4])
    c.vline(38, 8, 24, wh[3])

    # --- Landscape Masterpiece Canvas (x=7..37, y=8..23, 31x16 px) ---
    # Sky gradient (upper azure -> horizon warm mist)
    c.span(7, 8, 37, 10, bl[4])
    c.span(7, 11, 37, 12, bl[5])
    c.span(7, 13, 37, 14, gl[6])
    c.hline(7, 37, 15, wh[5])

    # Soft sunlit clouds
    for cx, cy in [(22, 9), (23, 9), (24, 9), (23, 8), (31, 10), (32, 10), (33, 10), (34, 11)]:
        c.px(cx, cy, wh[6])
    c.hline(22, 25, 10, cw[4])

    # Radiant golden sun at upper-left-center (x=14..17, y=9..12)
    c.span(14, 10, 17, 11, og[5])
    c.span(15, 9, 16, 12, og[5])
    c.px(15, 10, wh[6])
    c.px(16, 10, ak[7])
    c.px(13, 10, ak[7])
    c.px(18, 11, ak[7])

    # Distant blue-violet mountain range (y=12..16)
    mtn = [
        (17, 15), (18, 14), (19, 13), (20, 12), (21, 13), (22, 14), (23, 14),
        (24, 13), (25, 12), (26, 11), (27, 12), (28, 13), (29, 14), (30, 13),
        (31, 12), (32, 13), (33, 14), (34, 15),
    ]
    for mx, my in mtn:
        c.vline(mx, my, 16, kw[5] if mx % 3 != 0 else kw[4])
        c.px(mx, my, wh[5] if my <= 12 else kw[6])

    # Rolling sunlit green hills (midground & foreground, y=15..23)
    for x in range(7, 38):
        hy = 16 if x < 16 else (15 if x < 24 else (16 if x < 31 else 15))
        c.vline(x, hy, 23, gr[3])
        c.px(x, hy, gr[5] if x < 22 else mi[6])
        c.px(x, hy + 1, gr[4])
    # Foreground rich emerald meadow mounds
    c.span(7, 20, 19, 23, fo[3])
    c.hline(8, 18, 19, gr[4])
    c.span(29, 19, 37, 23, fo[4])
    c.hline(30, 37, 18, gr[5])
    c.span(32, 21, 37, 23, fo[2])

    # Winding sapphire-cyan river curving from mountain valley (x=22, y=16) to foreground (x=20..29, y=23)
    river_rows = [
        (16, 22, 23),
        (17, 21, 23),
        (18, 19, 22),
        (19, 18, 22),
        (20, 18, 24),
        (21, 19, 26),
        (22, 20, 28),
        (23, 20, 29),
    ]
    for ry, rx0, rx1 in river_rows:
        c.hline(rx0, rx1, ry, gl[4])
        c.px(rx0, ry, mi[5])  # grassy bank edge
        if rx1 - rx0 >= 3:
            c.px(rx0 + 1, ry, gl[5])
            c.px((rx0 + rx1) // 2, ry, wh[5] if ry % 2 == 0 else gl[6])
            c.px(rx1, ry, gl[3])

    # Lush foreground oak tree cluster on left riverbank (x=8..15, y=11..22)
    c.vline(11, 18, 22, dw[2])
    c.vline(12, 18, 22, ch[3])
    c.px(10, 22, dw[2])
    # Multi-cluster foliage crown (no flat oval)
    c.span(9, 13, 14, 17, fo[2])
    c.span(8, 14, 15, 16, fo[2])
    c.span(10, 11, 13, 14, fo[4])
    c.px(10, 11, gr[5])
    c.px(11, 11, gr[5])
    c.px(9, 13, gr[4])
    c.px(12, 13, fo[5])
    c.px(14, 15, fo[1])
    c.px(15, 16, fo[1])
    # Second smaller cypress/bush on right bank (x=32..35, y=15..19)
    c.vline(33, 15, 19, fo[3])
    c.vline(34, 16, 19, fo[1])
    c.px(33, 15, gr[5])

    # Brass museum gallery picture-light fixture mounted above center (x=17..27, y=0..3)
    c.span(21, 0, 23, 2, ch[2])
    c.px(22, 0, og[5])
    c.hline(17, 27, 1, og[4])
    c.hline(18, 26, 1, ak[7])
    c.hline(17, 27, 2, og[5])
    c.px(17, 2, ch[3])
    c.px(27, 2, ch[3])
    # Subtle warm gallery light wash on upper frame below lamp
    c.hline(18, 26, 4, ak[7])

    # Museum wall placard card next to lower-right of painting (x=44..46, y=21..25)
    c.span(44, 21, 46, 24, wh[5])
    c.hline(44, 46, 21, wh[6])
    c.px(45, 22, ku[3])
    c.px(45, 23, ku[4])
    c.hline(44, 46, 25, ku[1])

    return c


# ---------------------------------------------------------------------------
# 4. mc-in-opus-rest-bottle-shelf (48x32) - 바 백바 술병 선반
# ---------------------------------------------------------------------------
def build_rest_bottle_shelf() -> Canvas:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    og = P["orange"]
    ak = P["aka"]
    ku = P["kuro"]
    wh = P["white"]
    gl = P["glass"]
    rd = P["red"]
    fo = P["foliage"]
    bl = P["blue"]

    # Grounded contact shadow
    c.hline(2, 46, 31, ku[0])
    c.vline(46, 8, 30, ku[0])

    # Stepped architectural dark-walnut crown cornice with central bar crest (y=0..7)
    # Central arched crest pediment (x=15..32, y=0..2)
    c.hline(17, 30, 0, dw[1])
    c.hline(15, 32, 1, dw[1])
    c.hline(16, 31, 1, ch[4])
    c.hline(19, 28, 1, og[4])  # brass inlay strip

    # 5px 3/4 walnut cornice top deck (x=1..46, y=2..6)
    c.hline(2, 45, 2, dw[1])
    c.vline(1, 3, 7, dw[1])
    c.vline(46, 3, 7, dw[0])
    c.span(2, 3, 45, 5, wd[3])
    c.hline(2, 34, 3, wd[4])
    for gx in (6, 13, 22, 31, 39):
        c.px(gx, 4, ch[3])
        c.px(gx + 1, 4, wd[4])
    # Front molding lip + deep cornice shadow
    c.hline(2, 45, 6, ch[4])
    c.hline(16, 31, 6, ch[5])
    c.hline(2, 45, 7, dw[0])

    # Side fluted walnut pilasters with warm brass bar sconces (x=2..4, x=43..45, y=8..27)
    for px0, lit, shd in [(2, wd[3], dw[2]), (43, wd[2], dw[1])]:
        c.vline(px0, 8, 27, dw[1])
        c.vline(px0 + 1, 8, 27, lit)
        c.vline(px0 + 2, 8, 27, shd)
        # Mini warm brass sconce on pilaster
        c.px(px0 + 1, 14, og[5])
        c.px(px0 + 1, 15, ak[7])
        c.px(px0 + 1, 16, ch[4])

    # Warm amber backlit alcove panel (x=5..42, y=8..26)
    # Rich radial/tiered amber backlight glow behind the bottles!
    for y in range(8, 27):
        for x in range(5, 43):
            edge_dist = min(x - 5, 42 - x)
            if y in (8, 14, 21):
                col = og[1] if edge_dist < 2 else og[2]
            elif edge_dist < 2:
                col = og[2]
            elif edge_dist < 5:
                col = og[3]
            else:
                col = og[4] if (y % 7) in (3, 4, 5) else og[3]
            c.px(x, y, col)
    # Extra golden backlight halo behind shelf centers
    for sy in (11, 12, 18, 19, 24, 25):
        c.hline(10, 37, sy, og[5] if sy in (12, 19, 25) else og[4])

    # 3 dark-walnut + brass-rail display shelves:
    # Tier 1 shelf at y=13, Tier 2 shelf at y=20, Lower bar counter plinth at y=27..30
    for sy in (13, 20):
        c.hline(5, 42, sy, ch[5])      # lit 3/4 shelf top with amber reflection
        c.hline(5, 42, sy + 1, dw[1])  # dark walnut shelf front edge

    # Lower back-bar counter base (x=1..46, y=27..30)
    c.hline(1, 46, 27, ch[5])
    c.hline(2, 45, 28, wd[3])
    c.hline(2, 45, 29, dw[2])
    c.hline(2, 45, 30, dw[1])
    for bx in (8, 20, 27, 39):
        c.px(bx, 29, og[4])  # cabinet brass pulls

    # Bespoke miniature bottles of varied shapes (slender, squat decanter, round flask)
    def bottle(x: int, y_base: int, shape: str, body_hi, body_lo, cap_c, label_c=None) -> None:
        if shape == "tall":  # 3px wide, 5px tall
            c.span(x, y_base - 3, x + 2, y_base, body_lo)
            c.vline(x, y_base - 3, y_base, body_hi)
            c.px(x + 1, y_base - 4, cap_c)
            if label_c:
                c.hline(x, x + 1, y_base - 1, label_c)
            c.px(x, y_base - 3, wh[6])
        elif shape == "slender":  # 2px wide, 5px tall
            c.span(x, y_base - 3, x + 1, y_base, body_lo)
            c.vline(x, y_base - 3, y_base, body_hi)
            c.px(x, y_base - 4, cap_c)
            if label_c:
                c.px(x, y_base - 1, label_c)
        elif shape == "decanter":  # 4px wide squat whiskey/cognac bottle
            c.span(x, y_base - 2, x + 3, y_base, body_lo)
            c.hline(x + 1, x + 2, y_base - 3, body_hi)
            c.vline(x, y_base - 2, y_base, body_hi)
            c.hline(x + 1, x + 2, y_base - 4, cap_c)
            if label_c:
                c.hline(x + 1, x + 2, y_base - 1, label_c)
            c.px(x + 1, y_base - 2, wh[6])

    # Top Shelf Bottles (y_base = 12)
    bottle(6, 12, "tall", gl[5], gl[3], wh[5], wh[5])        # Crystal Gin
    bottle(10, 12, "decanter", og[4], og[1], og[5], ak[7])   # Bourbon Decanter
    bottle(15, 12, "tall", fo[5], fo[2], og[4], wh[5])       # Emerald Chartreuse
    bottle(19, 12, "slender", rd[4], rd[1], og[5], wh[5])    # Ruby Vermouth
    bottle(22, 12, "tall", bl[4], bl[1], wh[6], wh[5])       # Sapphire Gin
    bottle(26, 12, "decanter", ch[5], ch[2], og[5], wh[5])   # XO Cognac
    bottle(31, 12, "tall", fo[4], fo[1], rd[3], ak[7])       # Islay Scotch
    bottle(35, 12, "slender", gl[6], gl[4], ku[2], wh[5])    # Craft Vodka
    bottle(38, 12, "tall", rd[3], rd[0], og[4], ak[7])       # Port Wine

    # Middle Shelf Bottles (y_base = 19)
    bottle(6, 19, "decanter", ch[6], og[2], dw[1], wh[5])    # Single Malt
    bottle(11, 19, "tall", rd[4], rd[1], wh[5], wh[5])       # Campari
    bottle(15, 19, "slender", bl[5], bl[2], og[4], wh[6])    # Blue Curacao
    bottle(18, 19, "tall", fo[5], fo[2], wh[5], ak[7])       # Absinthe
    bottle(22, 19, "decanter", gl[5], gl[2], og[5], wh[5])   # Blanco Tequila
    bottle(27, 19, "tall", og[4], og[1], dw[1], wh[5])       # Aged Rum
    bottle(31, 19, "tall", dw[4], dw[1], og[5], ak[7])       # Coffee Liqueur
    bottle(35, 19, "slender", rd[5], rd[2], og[4], wh[5])    # Rose Aperitif
    bottle(38, 19, "tall", fo[4], fo[1], og[5], wh[5])       # Midori Melon

    # Bottom Shelf Bottles + Sparkling Crystal Glassware (y_base = 26)
    bottle(6, 26, "tall", og[4], og[1], og[5], wh[5])        # Rye Whiskey
    bottle(10, 26, "tall", gl[5], gl[3], rd[3], wh[5])       # London Dry Gin
    bottle(14, 26, "decanter", rd[3], rd[0], og[5], ak[7])   # Gran Reserva
    bottle(19, 26, "tall", bl[4], bl[1], wh[5], wh[5])       # Curacao
    bottle(23, 26, "slender", fo[5], fo[2], og[4], wh[5])    # Herbal Liqueur
    bottle(26, 26, "tall", ch[5], ch[2], dw[1], ak[7])       # Amaro
    # Pyramid/row of sparkling crystal rocks & coupe glasses at x=31..41, y=23..26
    for gx in (31, 34, 37, 40):
        c.span(gx, 24, gx + 1, 26, gl[5])
        c.px(gx, 24, wh[6])
        c.px(gx + 1, 26, gl[3])
    for gx in (32, 35, 38):
        c.span(gx, 22, gx + 1, 23, gl[6])
        c.px(gx, 22, wh[6])

    return c


# ---------------------------------------------------------------------------
# 5. mc-in-opus-rest-omakase-counter (48x32) - 히노키 오마카세 카운터
# ---------------------------------------------------------------------------
def build_omakase_counter() -> Canvas:
    c = Canvas(48, 32)
    ch = P["cha"]
    ak = P["aka"]
    cd = P["cedar"]
    dw = P["darkwood"]
    ku = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    rd = P["red"]
    og = P["orange"]
    fo = P["foliage"]
    gr = P["green"]
    mi = P["midori"]
    pk = P["pink"]

    # Dark slate foot-rail & grounded floor contact shadow (y=29..31)
    c.hline(2, 46, 30, ku[1])
    c.hline(3, 45, 31, ku[0])
    c.vline(46, 17, 30, ku[1])

    # Broad, luminous pale-Hinoki cypress 3/4 counter slab (x=1..45, y=6..16 = 11px deep top!)
    c.hline(2, 45, 6, ch[3])
    c.vline(1, 7, 17, ch[3])
    c.vline(45, 7, 17, ch[2])
    c.span(2, 7, 44, 15, ak[7])
    # Subtle pale-hinoki straight wood grain lines
    c.hline(2, 44, 7, ch[7])
    c.hline(2, 44, 10, ch[7])
    c.hline(2, 44, 13, ch[7])
    for gx, gy in [(6, 12), (7, 12), (18, 14), (19, 14), (27, 12), (35, 8), (36, 8), (41, 14)]:
        c.px(gx, gy, ch[6])
    # Thick 2px front bullnose edge of solid single-plank hinoki slab (y=16..17)
    c.hline(2, 44, 16, wh[5])  # crisp upper-edge highlight on chamfered cypress
    c.hline(2, 44, 17, ch[6])
    # Overhang shadow under slab onto front apron (y=18..19)
    c.hline(2, 45, 18, dw[1])
    c.hline(3, 44, 19, ch[2])

    # Kumiko / vertical hinoki slatted front counter facade (x=2..45, y=20..29)
    c.vline(2, 18, 29, dw[2])
    c.vline(45, 18, 29, dw[1])
    for x in range(3, 45):
        if x % 3 == 0:
            c.vline(x, 20, 28, ch[3])  # recessed vertical groove
        elif x % 3 == 1:
            c.vline(x, 20, 28, ch[7] if x < 30 else ch[6])  # lit hinoki slat
        else:
            c.vline(x, 20, 28, ch[5])
    # Dark granite kickboard base (y=29)
    c.hline(2, 45, 29, ku[2])

    # --- Refrigerated Glass Neta Case (x=3..31, y=2..11) on rear of counter ---
    # Drop shadow of neta case on hinoki wood
    c.hline(4, 32, 12, ch[5])
    # Brushed stainless base rail & end pillars of neta case
    c.hline(3, 31, 11, st[2])
    c.hline(4, 30, 10, st[4])
    c.span(3, 3, 4, 10, st[4])
    c.vline(3, 3, 10, st[2])
    c.span(30, 3, 31, 10, st[3])
    c.vline(31, 3, 10, st[1])

    # Clear angled 3/4 glass top hood (y=2..4) & front glass window (y=5..9)
    c.hline(4, 30, 2, st[3])
    c.hline(5, 29, 3, gl[6])
    c.hline(5, 29, 4, wh[6])  # front glass ridge glint
    c.span(5, 5, 29, 9, gl[2])  # chilled interior cavity

    # Fresh green bamboo Sasa leaves lining the chilled bed (y=7..9)
    c.hline(5, 29, 9, fo[3])
    for sx in range(6, 29, 4):
        c.hline(sx, sx + 2, 8, gr[4])
        c.px(sx + 1, 7, fo[5])

    # Color-coded sashimi neta blocks arranged neatly inside case:
    # 1) Hon-maguro Akami & Toro (ruby red, x=6..9, y=6..8)
    c.span(6, 6, 9, 8, rd[2])
    c.hline(6, 8, 6, rd[4])
    c.px(7, 7, rd[5])
    # 2) Marbled Salmon Sake (bright orange + white fat lines, x=11..14, y=6..8)
    c.span(11, 6, 14, 8, og[4])
    c.px(12, 6, wh[6])
    c.px(13, 7, wh[5])
    c.px(11, 8, og[3])
    # 3) Whitefish Tai / Hirame (pearly white + pink sheen, x=16..19, y=6..8)
    c.span(16, 6, 19, 8, wh[5])
    c.hline(16, 18, 6, wh[6])
    c.px(18, 7, pk[4])
    c.px(19, 8, pk[3])
    # 4) Hokkaido Uni in tiny wooden box (golden orange, x=21..24, y=6..8)
    c.span(21, 7, 24, 8, ch[5])
    c.hline(21, 24, 6, og[5])
    c.px(22, 6, og[4])
    c.px(23, 7, og[5])
    # 5) Tamagoyaki golden egg block (x=26..28, y=6..8)
    c.span(26, 6, 28, 8, ak[7])
    c.hline(26, 28, 7, og[4])

    # Crisp diagonal glass reflections over neta window
    c.line(8, 5, 6, 8, gl[6])
    c.px(9, 5, wh[6])
    c.line(20, 5, 18, 8, gl[6])
    c.px(27, 5, wh[6])

    # --- Omakase Guest Place Setting on Right/Front of Hinoki Slab (x=33..43, y=5..15) ---
    # Ceramic celadon green-tea Yunomi cup (x=41..43, y=5..8)
    c.span(41, 5, 43, 8, mi[4])
    c.hline(41, 43, 5, mi[6])
    c.px(42, 5, fo[4])  # hot green matcha tea surface
    c.vline(43, 6, 8, mi[2])

    # Raised dark-cedar / walnut-framed Sushi Geta serving board (x=33..40, y=9..13) for crisp contrast!
    c.hline(33, 40, 9, ch[3])
    c.span(33, 10, 40, 12, ch[5])
    c.vline(33, 10, 12, dw[2])
    c.vline(40, 10, 12, dw[2])
    c.hline(33, 40, 13, dw[1])  # crisp shadow under geta deck
    c.px(34, 13, dw[3])         # left geta foot
    c.px(39, 13, dw[3])         # right geta foot

    # Two jewel-like Nigiri pieces + green wasabi & pink gari on the geta!
    # Ruby Hon-maguro nigiri (x=34..35, y=8..10)
    c.hline(34, 35, 10, wh[6])
    c.hline(34, 35, 9, rd[2])
    c.hline(34, 35, 8, rd[3])
    c.px(34, 8, rd[4])
    # Marbled Coral-Salmon nigiri (x=37..38, y=8..10)
    c.hline(37, 38, 10, wh[6])
    c.hline(37, 38, 9, og[3])
    c.hline(37, 38, 8, og[4])
    c.px(37, 8, wh[6])
    # Tiny pink gari & green wasabi dot on corner of geta
    c.px(39, 11, pk[4])
    c.px(34, 11, gr[4])

    # Black glazed soy sauce dish & ivory chopsticks (x=41..43, y=11..14)
    c.span(41, 11, 43, 13, ku[3])
    c.px(42, 12, dw[0])  # dark shoyu center
    c.hline(34, 39, 14, wh[6])  # chopsticks on rest
    c.px(33, 14, rd[3])         # red lacquer chopstick rest

    return c


# ---------------------------------------------------------------------------
# 6. mc-in-opus-restaurant-booth-set (48x32) - 정찬 부스석
# ---------------------------------------------------------------------------
def build_restaurant_booth_set() -> Canvas:
    c = Canvas(48, 32)
    rd = P["red"]
    br = P["brick"]
    dw = P["darkwood"]
    ch = P["cha"]
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]
    og = P["orange"]
    ak = P["aka"]
    gl = P["glass"]
    st = P["steel"]

    # Grounded contact shadows under left booth, table pedestal, and right booth
    c.hline(2, 14, 29, ku[1])
    c.hline(3, 14, 30, ku[0])
    c.hline(19, 29, 29, ku[1])
    c.hline(18, 30, 30, ku[0])
    c.hline(33, 46, 29, ku[1])
    c.hline(34, 46, 30, ku[0])

    # --- Left High-Back Burgundy Tufted Booth (x=1..13, facing East) ---
    # Walnut outer architectural side panel (x=1..5, y=4..28)
    c.vline(1, 5, 28, dw[0])
    c.span(2, 5, 4, 28, dw[3])
    c.vline(2, 5, 27, ch[3])
    c.hline(2, 6, 4, ch[4])
    # 5px 3/4 burgundy leather backrest top crest (x=2..7, y=2..6)
    c.hline(3, 6, 2, rd[0])
    c.span(2, 3, 7, 6, rd[3])
    c.hline(3, 6, 3, rd[4])
    c.px(7, 3, rd[2])
    # Button-tufted inner backrest face angled right (x=5..8, y=6..16)
    c.span(5, 6, 8, 16, rd[2])
    c.vline(5, 6, 27, dw[2])
    for ty in (8, 11, 14):
        c.px(6, ty, rd[0])      # deep button tuft dimple
        c.px(7, ty - 1, rd[4])  # plump leather diamond highlight
    # Plush 3/4 burgundy seat cushion extending East (x=6..13, y=15..22)
    c.span(6, 15, 12, 19, rd[3])
    c.hline(6, 12, 15, rd[4])
    c.vline(13, 16, 22, rd[1])
    c.span(6, 20, 12, 22, rd[1])
    c.hline(6, 12, 20, rd[2])
    # Dark walnut booth plinth base (x=2..13, y=23..28)
    c.span(5, 23, 13, 28, dw[2])
    c.hline(5, 13, 23, ch[3])
    c.hline(2, 13, 28, dw[1])

    # --- Right High-Back Burgundy Tufted Booth (x=34..46, facing West) ---
    # 5px 3/4 burgundy leather backrest top crest (x=40..45, y=2..6)
    c.hline(41, 44, 2, rd[0])
    c.span(40, 3, 45, 6, rd[3])
    c.hline(40, 43, 3, rd[4])
    # Button-tufted inner backrest facing West (catches upper-left dining lamp light! x=39..42, y=6..16)
    c.span(39, 6, 42, 16, rd[3])
    for ty in (8, 11, 14):
        c.px(40, ty, rd[0])      # button tuft dimple
        c.px(39, ty - 1, rd[4])  # leather tuft highlight
        c.px(41, ty + 1, rd[1])
    # Plush 3/4 burgundy seat cushion extending West (x=34..41, y=15..22)
    c.span(35, 15, 41, 19, rd[3])
    c.hline(35, 40, 15, rd[4])
    c.vline(34, 16, 22, rd[2])
    c.span(35, 20, 41, 22, rd[1])
    # Walnut outer side panel on right (x=42..46, y=4..28)
    c.hline(41, 45, 4, ch[3])
    c.vline(42, 6, 27, ch[3])
    c.span(43, 5, 45, 28, dw[2])
    c.vline(46, 5, 28, dw[0])
    # Dark walnut booth plinth base (x=34..45, y=23..28)
    c.span(34, 23, 42, 28, dw[1])
    c.hline(34, 42, 23, ch[2])
    c.hline(34, 45, 28, dw[0])

    # --- Central White-Tablecloth Fine-Dining Table (x=12..35, y=7..28) ---
    # Central dark-wood pedestal column & weighted base under table (x=20..27, y=24..28)
    c.span(22, 24, 25, 27, dw[2])
    c.vline(22, 24, 27, ch[3])
    c.hline(20, 27, 28, dw[3])
    c.hline(21, 26, 27, ch[3])

    # Deep 11px 3/4 crisp white linen tabletop (x=13..34, y=7..17)
    c.hline(14, 33, 6, cw[2])
    c.vline(12, 8, 22, cw[1])
    c.vline(35, 8, 22, cw[0])
    c.span(13, 7, 34, 17, wh[5])
    c.hline(14, 31, 7, wh[6])
    c.span(14, 8, 28, 14, wh[6])
    # Warm golden light pool cast on tablecloth below center shade lamp
    c.span(21, 8, 26, 11, ak[7])
    c.hline(22, 25, 9, og[5])

    # Crisp tablecloth front fold ridge (y=18) + pleated draped front skirt (y=19..24)
    c.hline(13, 34, 18, wh[6])
    c.span(13, 19, 34, 23, wh[3])
    # Pleated vertical cloth folds & scalloped corner drops
    for fx in (14, 18, 22, 26, 30, 33):
        c.vline(fx, 19, 23, wh[4] if fx < 28 else cw[3])
        c.vline(fx + 1, 19, 23, cw[2])
    c.hline(14, 33, 24, cw[1])
    c.px(13, 24, cw[2])
    c.px(34, 24, cw[1])

    # --- Tabletop Props: Warm Shade Lamp, Plates, Burgundy Napkins & Wine Glasses ---
    # Pleated warm table lamp at rear center (x=21..26, y=2..9)
    c.hline(22, 25, 2, og[3])
    c.span(21, 3, 26, 5, og[5])
    c.px(22, 3, wh[6])
    c.px(23, 4, ak[7])
    c.px(26, 5, og[3])
    c.hline(21, 26, 6, og[4])
    c.vline(23, 7, 8, ch[5])
    c.vline(24, 7, 8, ch[3])
    c.hline(22, 25, 9, ch[5])

    # Left Diner Setting (x=14..19, y=8..15)
    c.span(15, 11, 18, 14, wh[6])  # porcelain plate
    c.hline(15, 18, 11, cw[3])
    c.hline(15, 18, 15, cw[3])
    c.span(16, 12, 17, 13, rd[3])  # folded burgundy napkin on plate
    c.vline(14, 11, 14, st[4])     # silver fork
    # Stemmed ruby-red wine glass (x=18..19, y=7..11)
    c.hline(18, 19, 7, gl[5])
    c.span(18, 8, 19, 9, rd[2])
    c.px(18, 8, rd[4])
    c.px(19, 10, cw[2])
    c.hline(18, 19, 11, cw[3])

    # Right Diner Setting (x=28..33, y=8..15)
    c.span(29, 11, 32, 14, wh[6])  # porcelain plate
    c.hline(29, 32, 11, cw[3])
    c.hline(29, 32, 15, cw[3])
    c.span(30, 12, 31, 13, rd[3])  # folded burgundy napkin
    c.vline(33, 11, 14, st[4])     # silver cutlery
    # Stemmed ruby-red wine glass (x=28..29, y=7..11)
    c.hline(28, 29, 7, gl[5])
    c.span(28, 8, 29, 9, rd[2])
    c.px(28, 8, rd[4])
    c.px(28, 10, cw[2])
    c.hline(28, 29, 11, cw[3])

    return c


# ---------------------------------------------------------------------------
# 7. mc-in-opus-restaurant-table-4p (48x32) - 4인 정찬 식탁
# ---------------------------------------------------------------------------
def build_restaurant_table_4p() -> Canvas:
    c = Canvas(48, 32)
    rd = P["red"]
    dw = P["darkwood"]
    ch = P["cha"]
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]
    og = P["orange"]
    ak = P["aka"]
    gl = P["glass"]
    st = P["steel"]

    # Grounded contact shadow cluster under all 4 chairs & table
    c.hline(4, 44, 28, ku[1])
    c.hline(3, 45, 29, ku[1])
    c.hline(5, 43, 30, ku[0])

    # Helper to draw bespoke 3/4 burgundy velvet dining chairs (left-facing-east or right-facing-west)
    def velvet_chair(x: int, y: int, side: str, is_front: bool) -> None:
        hi = rd[4] if is_front else rd[3]
        mid = rd[3] if is_front else rd[2]
        lo = rd[1] if is_front else rd[0]
        if side == "left":
            c.vline(x + 1, y + 10, y + 15, ch[3])
            c.vline(x + 5, y + 11, y + 16, dw[2])
            c.span(x + 2, y + 8, x + 7, y + 10, mid)
            c.hline(x + 2, x + 6, y + 8, hi)
            c.hline(x + 2, x + 7, y + 11, lo)
            c.hline(x + 1, x + 2, y, rd[0])
            c.span(x, y + 1, x + 3, y + 9, mid)
            c.vline(x + 1, y + 1, y + 8, hi)
            c.vline(x, y + 2, y + 9, lo)
            c.px(x + 2, y + 1, hi)
        else:
            c.vline(x + 2, y + 11, y + 16, ch[3])
            c.vline(x + 6, y + 10, y + 15, dw[1])
            c.span(x, y + 8, x + 5, y + 10, mid)
            c.hline(x + 1, x + 5, y + 8, hi)
            c.hline(x, x + 5, y + 11, lo)
            c.hline(x + 5, x + 6, y, rd[0])
            c.span(x + 4, y + 1, x + 7, y + 9, mid)
            c.vline(x + 4, y + 1, y + 8, hi)
            c.vline(x + 7, y + 2, y + 9, lo)

    # Rear pair of burgundy velvet chairs (drawn BEFORE table for genuine 3/4 depth overlap!)
    velvet_chair(4, 2, "left", is_front=False)
    velvet_chair(36, 2, "right", is_front=False)

    # --- 4-Person White-Tablecloth Table with Single Sleek Lengthwise Burgundy Runner (x=11..36, y=6..28) ---
    # Dark walnut table legs peeking beneath crisp white cloth skirt (y=25..29)
    for lx in (13, 33):
        c.vline(lx, 25, 29, ch[3])
        c.vline(lx + 1, 25, 29, dw[1])
    for lx in (17, 30):
        c.vline(lx, 25, 27, dw[1])

    # Deep 14px 3/4 crisp white tablecloth top plane (x=11..36, y=6..19)
    c.hline(12, 35, 5, cw[2])
    c.vline(10, 7, 24, cw[1])
    c.vline(37, 7, 24, cw[0])
    c.span(11, 6, 36, 19, wh[5])
    c.span(12, 6, 32, 17, wh[6])

    # Single tailored burgundy velvet table runner running horizontally (lengthwise) across center (y=11..13)
    # With short 3px burgundy runner tails draping over left (x=10) & right (x=37) table edges!
    c.span(11, 11, 36, 13, rd[2])
    c.hline(11, 36, 11, rd[3])
    c.hline(11, 36, 13, rd[1])
    for gx in range(12, 36, 3):
        c.px(gx, 11, ch[6])  # delicate gold trim stitch
    c.vline(10, 11, 15, rd[1])
    c.vline(37, 11, 15, rd[0])

    # Pure crisp pleated white linen front tablecloth skirt (y=19..25, zero gift-ribbon cross!)
    c.hline(11, 36, 19, wh[6])
    c.span(11, 20, 36, 24, wh[4])
    for fx in (12, 16, 20, 24, 28, 32, 35):
        c.vline(fx, 20, 24, wh[5] if fx < 28 else wh[4])
        c.vline(fx + 1, 20, 24, cw[2])
    c.hline(12, 35, 25, cw[1])

    # Four Porcelain Place Settings + Four Stemmed Wine Glasses (NW, NE, SW, SE)
    settings = [
        (13, 7, 18, 6),   # NW plate (13..16, 7..9) & ruby wine glass (18..19, 6..8)
        (31, 7, 28, 6),   # NE plate (31..34, 7..9) & ruby wine glass (28..29, 6..8)
        (13, 15, 18, 14), # SW plate (13..16, 15..17) & ruby wine glass (18..19, 14..16)
        (31, 15, 28, 14), # SE plate (31..34, 15..17) & ruby wine glass (28..29, 14..16)
    ]
    for px0, py0, gx, gy in settings:
        c.span(px0, py0, px0 + 3, py0 + 2, wh[6])
        c.hline(px0, px0 + 3, py0, cw[3])
        c.hline(px0, px0 + 3, py0 + 2, cw[3])
        c.px(px0 + 1, py0 + 1, rd[3])  # burgundy napkin fold on plate
        c.px(px0 + 2, py0 + 1, wh[5])
        c.vline(px0 - 1 if px0 < 20 else px0 + 4, py0, py0 + 2, st[4])
        # Stemmed wine glass
        c.px(gx, gy, gl[5])
        c.px(gx + 1, gy, gl[6])
        c.hline(gx, gx + 1, gy + 1, rd[2])
        c.px(gx, gy + 2, cw[2])

    # Central Brass 3-Candle Candelabra standing on the burgundy runner (x=21..26, y=1..13)
    c.hline(22, 25, 13, ch[5])
    c.hline(23, 24, 12, og[5])
    c.vline(23, 7, 12, og[5])
    c.vline(24, 7, 12, ch[4])
    # Curved 3-branch arms (x=21..26, y=6..7)
    c.hline(21, 26, 7, og[5])
    c.px(21, 6, og[4])
    c.px(26, 6, og[4])
    # Three white wax tapers & glowing warm candle flames rising above table!
    for cx, fy in [(21, 2), (23, 1), (26, 2)]:
        c.vline(cx, fy + 2, 5, wh[6])
        c.px(cx, fy + 1, og[5])
        c.px(cx, fy, ak[7])

    # Front pair of burgundy velvet chairs (drawn AFTER table edges for foreground 3/4 layering!)
    velvet_chair(2, 12, "left", is_front=True)
    velvet_chair(38, 12, "right", is_front=True)

    return c


# ---------------------------------------------------------------------------
# 8. mc-in-opus-sento-fuji-mural (48x32) - 후지산 벽화
# ---------------------------------------------------------------------------
def build_sento_fuji_mural() -> Canvas:
    c = Canvas(48, 32)
    ti = P["tile"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    fo = P["foliage"]
    mi = P["midori"]
    gr = P["green"]
    ch = P["cha"]
    og = P["orange"]
    ku = P["kuro"]

    # Wet bathhouse floor shadow
    c.hline(2, 46, 31, ku[0])
    c.vline(46, 4, 30, ku[1])

    # Architectural Sento ceramic tile coping top ledge (3/4 top plane y=1..4)
    c.hline(2, 45, 1, ti[2])
    c.span(2, 2, 45, 3, ti[6])
    c.hline(3, 35, 2, cw[5])
    for jx in range(8, 44, 6):
        c.vline(jx, 2, 4, ti[4])  # ceramic coping grout joints
    c.hline(2, 45, 4, wh[6])      # glazed bullnose front highlight
    c.hline(2, 45, 5, ti[1])      # under-coping shadow onto mural

    # Glazed ceramic side pilaster tiles (x=2..3 and x=44..45, y=5..25)
    c.span(2, 5, 3, 25, ti[5])
    c.vline(2, 5, 25, ti[2])
    c.span(44, 5, 45, 25, ti[4])
    c.vline(45, 5, 25, ti[1])
    for jy in range(9, 25, 4):
        c.px(3, jy, ti[3])
        c.px(44, jy, ti[2])

    # --- Classic Sento Painted Tile Mural of Mt. Fuji & Suruga Bay (x=4..43, y=6..25) ---
    # Bright bathhouse sky gradient (y=6..16)
    c.span(4, 6, 43, 9, bl[5])
    c.span(4, 10, 43, 13, gl[6])
    c.span(4, 14, 43, 16, wh[5])

    # Fluffy morning clouds & two tiny soaring seabirds
    for cx0, cx1, cy in [(6, 13, 8), (8, 12, 7), (35, 41, 9), (37, 40, 8)]:
        c.hline(cx0, cx1, cy, wh[6])
    # Seabird V-silhouettes
    c.px(15, 9, bl[3])
    c.px(16, 10, bl[3])
    c.px(17, 9, bl[3])
    c.px(19, 11, bl[3])
    c.px(20, 11, bl[4])

    # Majestic Mt. Fuji (summit ridge x=24..28 at y=8, sweeping concave slopes x=11..42 down to y=20)
    for dy in range(0, 13):
        y = 8 + dy
        # Graceful concave volcanic curve: narrow near top, flaring broadly at base
        spread = int(2 + dy * 1.05 + (dy * dy) * 0.035)
        lx = max(6, 25 - spread)
        rx = min(43, 27 + spread)
        for x in range(lx, rx + 1):
            # Jagged 4-prong snow cap down to y=13
            is_snow = False
            if dy <= 2:
                is_snow = True
            elif dy == 3 and (x - lx) % 3 != 1:
                is_snow = True
            elif dy == 4 and x in (22, 23, 25, 26, 29, 30):
                is_snow = True
            elif dy == 5 and x in (22, 26, 29):
                is_snow = True

            if is_snow:
                col = wh[6] if x <= 27 else cw[4]
            else:
                # Upper-left sunlit cobalt slope vs shaded indigo right slope
                if x < 24:
                    col = bl[4] if (x + y) % 5 != 0 else bl[3]
                elif x < 29:
                    col = bl[3]
                else:
                    col = bl[2] if x < rx - 2 else nv[2]
            c.px(x, y, col)
        # Soft snow/sky anti-aliased pixel art rim
        c.px(lx, y, wh[6] if dy <= 3 else bl[4])

    # Suruga Bay sparkling water (x=4..43, y=19..25)
    c.span(4, 19, 43, 21, gl[5])
    c.span(4, 22, 43, 25, gl[4])
    c.hline(4, 43, 24, bl[3])
    c.hline(4, 43, 25, gl[3])
    # Crisp white Japanese sento wave crests & water sparkles
    for wx, wy in [(12, 21), (13, 21), (19, 20), (24, 22), (25, 22), (26, 22), (31, 21), (32, 21), (16, 24), (29, 24)]:
        c.px(wx, wy, wh[6])
    # Tiny white sailboat on the bay (x=20..21, y=18..20)
    c.vline(20, 18, 20, wh[6])
    c.px(21, 19, wh[5])
    c.hline(19, 21, 20, ch[3])

    # Miho-no-Matsubara green pine tree headlands jutting in from left & right foreground
    # Left pine grove & rocky spit (x=4..15, y=15..23)
    c.span(4, 21, 14, 22, ch[4])
    c.hline(4, 15, 22, wh[5])  # shoreline surf foam
    # Windswept Japanese black pine canopies
    c.vline(7, 17, 21, ch[2])
    c.vline(11, 18, 21, ch[2])
    c.span(4, 15, 10, 18, fo[2])
    c.span(5, 14, 9, 16, fo[4])
    c.hline(6, 8, 14, gr[4])
    c.span(9, 17, 14, 19, fo[3])
    c.hline(10, 13, 17, fo[5])

    # Right pine headland (x=36..43, y=16..23)
    c.span(37, 21, 43, 22, ch[3])
    c.hline(36, 43, 22, wh[5])
    c.vline(40, 18, 21, ch[2])
    c.span(37, 16, 43, 19, fo[2])
    c.span(38, 16, 42, 17, fo[4])
    c.px(39, 16, gr[4])

    # Subtle glazed ceramic tile grout hint across sky/water (every 8px, very delicate 1-step shift)
    for gx in (12, 20, 28, 36):
        for gy in (7, 11):
            if c.buf[gy][gx] == bl[5]:
                c.px(gx, gy, bl[4])
            elif c.buf[gy][gx] == gl[6]:
                c.px(gx, gy, gl[5])

    # Lower bathhouse tiled dado shelf & washing wall base (x=1..46, y=26..30)
    c.hline(1, 46, 26, cw[5])  # 3/4 protruding tiled shelf top
    c.hline(2, 45, 27, ti[6])
    c.hline(1, 46, 28, wh[5])  # shelf front bullnose
    c.span(2, 29, 45, 30, ti[4])
    c.vline(1, 26, 30, ti[2])
    for jx in range(6, 45, 5):
        c.vline(jx, 29, 30, ti[2])

    # Iconic wooden Hinoki bath bucket (Oke) resting on left corner of the tile shelf (x=4..9, y=23..27)
    c.span(4, 24, 9, 27, ch[6])
    c.hline(5, 8, 23, ch[7])  # elliptical bucket rim
    c.hline(5, 8, 24, ch[4])  # hollow bucket interior
    c.hline(4, 9, 25, og[4])  # copper hoop band
    c.vline(9, 24, 27, ch[4])

    return c


# ---------------------------------------------------------------------------
# 9. mc-in-opus-shrine-shimenawa (48x32) - 시메나와 금줄
# ---------------------------------------------------------------------------
def build_shrine_shimenawa() -> Canvas:
    c = Canvas(48, 32)
    ch = P["cha"]
    ea = P["earth"]
    ak = P["aka"]
    og = P["orange"]
    dw = P["darkwood"]
    wd = P["wood"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    ku = P["kuro"]

    # Left & Right sacred hinoki shrine beam brackets / lintel mounts (x=1..6 and x=41..46, y=2..10)
    for bx0, is_left in [(1, True), (41, False)]:
        c.span(bx0, 2, bx0 + 5, 9, dw[2])
        c.hline(bx0, bx0 + 5, 2, wd[4])
        c.hline(bx0, bx0 + 5, 3, wd[3])
        c.hline(bx0, bx0 + 5, 9, dw[0])
        # Ornate gold shrine Kanagu end-cap fitting
        kx = bx0 if is_left else bx0 + 4
        c.span(kx, 3, kx + 1, 8, og[4])
        c.vline(kx, 3, 7, ak[7])
        # Thick hemp vertical binding rope lashings around beam (y=2..11)
        lx = bx0 + 3 if is_left else bx0 + 1
        c.span(lx, 2, lx + 1, 11, ch[6])
        c.vline(lx + 1, 2, 11, ch[4])

    # Splayed straw fringe ends on left (thick bound butt, x=1..5, y=9..15) & right (wispy tail, x=42..46, y=8..14)
    c.line(4, 9, 1, 13, ch[6])
    c.line(5, 9, 2, 14, ch[7])
    c.line(5, 10, 3, 15, ea[3])
    c.line(4, 10, 2, 12, ch[4])

    c.line(42, 9, 46, 11, ch[7])
    c.line(42, 10, 46, 13, ch[5])
    c.line(41, 10, 45, 14, ea[3])

    # --- Sculpted Tapering Double-Helical Shimenawa Rope (x=5..42) ---
    # Catenary sag + dramatic central swell (thickest in center: 10px thick!)
    import math
    for x in range(5, 43):
        t = (x - 23.5) / 19.0  # -1.0 .. +1.0
        yc = 12.2 - 4.8 * (t * t)
        radius = 4.9 - 2.7 * (t * t)
        y_top = int(round(yc - radius))
        y_bot = int(round(yc + radius))
        for y in range(y_top, y_bot + 1):
            # Diagonal helical rope twist ridges every 5px!
            twist_phase = (x * 2 + y) % 7
            rel_y = (y - y_top) / max(1, (y_bot - y_top))
            if y == y_top or y == y_bot:
                col = ch[2] if y == y_bot else ch[3]
            elif twist_phase == 0:
                col = ch[2]  # deep groove between twisted straw bundles
            elif twist_phase == 1:
                col = ch[4] if rel_y < 0.6 else ch[3]
            elif rel_y < 0.28:
                col = ak[7] if twist_phase in (3, 4) else ch[7]
            elif rel_y < 0.58:
                col = ch[6] if twist_phase in (2, 3, 4) else ea[4]
            elif rel_y < 0.82:
                col = ea[2] if twist_phase != 5 else ch[4]
            else:
                col = ch[2]
            c.px(x, y, col)

    # Extra crisp straw braid highlights along upper twist crests
    for hx in range(8, 40, 4):
        t = (hx - 23.5) / 19.0
        yt = int(round((12.2 - 4.8 * t * t) - (4.9 - 2.7 * t * t))) + 1
        c.px(hx, yt, wh[5] if hx in (20, 24) else ak[7])

    # --- Three Vertical Bound Straw Tassel Tufts (Oko) at x=15..16, x=23..24, x=31..32 ---
    for tx, y0, y1 in [(15, 16, 25), (23, 17, 27), (31, 16, 25)]:
        # Ritual red & white binding band at top of tassel
        c.hline(tx, tx + 1, y0, rd[3])
        c.hline(tx, tx + 1, y0 + 1, wh[6])
        # Vertical straw fibers flaring 1px at bottom
        c.vline(tx, y0 + 2, y1, ch[7])
        c.vline(tx + 1, y0 + 2, y1, ch[5])
        c.px(tx - 1, y1 - 1, ch[6])
        c.px(tx - 1, y1, ea[3])
        c.px(tx + 2, y1, ch[3])

    # --- Four Sacred White Shide Stepped Zigzag Lightning Paper Streamers ---
    # Crisp 4-fold staircase lightning geometry (紙垂) at x=9, x=18, x=27, x=36
    shide_specs = [
        (10, 14),
        (19, 16),
        (28, 16),
        (37, 14),
    ]
    for sx, sy in shide_specs:
        # Step 1 (upper fold tucked under rope: sx..sx+1, sy..sy+2)
        c.span(sx, sy, sx + 1, sy + 2, wh[6])
        c.vline(sx - 1, sy, sy + 2, ku[3])
        c.vline(sx + 2, sy, sy + 2, cw[2])
        # Step 2 (sharp zig LEFT: sx-2..sx, sy+3..sy+5)
        c.span(sx - 2, sy + 3, sx, sy + 5, cw[4])
        c.hline(sx - 2, sx, sy + 3, wh[6])
        c.vline(sx - 3, sy + 3, sy + 5, ku[3])
        c.vline(sx + 1, sy + 3, sy + 5, ku[2])
        # Step 3 (sharp zag RIGHT: sx-1..sx+2, sy+6..sy+8)
        c.span(sx - 1, sy + 6, sx + 1, sy + 8, wh[6])
        c.vline(sx + 2, sy + 6, sy + 8, cw[3])
        c.vline(sx - 2, sy + 6, sy + 8, ku[3])
        # Step 4 (pointed angled lightning tail LEFT-DOWN: sx-3..sx, sy+9..sy+13)
        c.span(sx - 2, sy + 9, sx, sy + 11, cw[5])
        c.hline(sx - 2, sx, sy + 9, wh[6])
        c.hline(sx - 3, sx - 1, sy + 12, wh[5])
        c.px(sx - 3, sy + 13, cw[4])
        c.vline(sx + 1, sy + 9, sy + 11, ku[2])
        c.px(sx, sy + 12, ku[2])

    return c


# ---------------------------------------------------------------------------
# 10. mc-in-opus-studio-light-truss (48x32) - 조명 트러스
# ---------------------------------------------------------------------------
def build_studio_light_truss() -> Canvas:
    c = Canvas(48, 32)
    st = P["steel"]
    ku = P["kuro"]
    ap = P["asphalt"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    og = P["orange"]
    ak = P["aka"]
    gr = P["green"]
    rd = P["red"]

    # Overhead ceiling rigging drop rods & shackles (x=7..8 and x=39..40, y=0..3)
    for rx in (7, 39):
        c.vline(rx, 0, 3, st[5])
        c.vline(rx + 1, 0, 3, st[2])
        c.hline(rx - 1, rx + 2, 2, ku[2])

    # --- 3/4 3D Aluminum Box Truss (x=1..46, y=3..13) ---
    c.hline(4, 43, 9, st[1])
    for vx in range(6, 43, 6):
        c.vline(vx, 4, 9, st[1])

    # Top plane diagonal cross-bracing between rear-top chord (y=3..4) and front-top chord (y=6..7)
    for tx in range(5, 41, 6):
        c.line(tx, 4, tx + 3, 6, st[4])
        c.line(tx + 3, 6, tx + 6, 4, st[3])

    # Front face Warren-truss diagonal web struts between y=7 and y=12
    for fx in range(5, 41, 6):
        c.line(fx, 7, fx + 3, 12, st[5])
        c.line(fx + 1, 7, fx + 4, 12, st[2])
        c.line(fx + 3, 12, fx + 6, 7, st[4])

    # Rear-top tubular aluminum chord (y=3..4)
    c.hline(4, 43, 3, st[2])
    c.hline(4, 43, 4, st[4])

    # Front-top tubular aluminum chord (y=6..7) - brightest 3/4 upper-left specular glint
    c.hline(4, 43, 6, st[6])
    for sx in range(6, 42, 5):
        c.hline(sx, sx + 1, 6, wh[6])
    c.hline(4, 43, 7, st[3])

    # Front-bottom tubular aluminum chord (y=12..13)
    c.hline(4, 43, 12, st[5])
    c.hline(4, 43, 13, st[2])

    # Heavy die-cast corner junction cubes on Left (x=1..4, y=3..13) & Right (x=43..46, y=3..13)
    for jx, is_left in [(1, True), (43, False)]:
        c.span(jx, 3, jx + 3, 6, st[5] if is_left else st[4])
        c.hline(jx, jx + 3, 3, st[2])
        c.hline(jx, jx + 3, 6, wh[5] if is_left else st[6])
        c.span(jx, 7, jx + 3, 13, st[4] if is_left else st[3])
        c.vline(jx if is_left else jx + 3, 3, 13, st[1])
        c.px(jx + 1, 9, ku[1])
        c.px(jx + 2, 11, ku[1])

    # Black DMX / power feeder cable snaking along truss with orange safety ties
    for cx in range(5, 42):
        cy = 5 if (cx // 4) % 2 == 0 else 6
        if cx % 7 == 0:
            c.px(cx, 6, og[4])
        elif cy == 5:
            c.px(cx, 5, ku[1])

    # --- Four Broadcast Studio Barn-Door Fresnel Spotlights (y=13..29) ---
    spots = [
        (5, "cool", gr[4]),
        (15, "warm", rd[4]),
        (25, "cool", gr[4]),
        (35, "warm", gr[4]),
    ]
    for sx, temp, led_col in spots:
        # Heavy C-clamp & looped power cord pigtail (y=12..16)
        c.span(sx + 3, 12, sx + 4, 14, ku[2])
        c.px(sx + 3, 12, st[5])
        c.px(sx + 6, 13, ku[1])
        c.px(sx + 7, 14, ku[1])
        c.px(sx + 6, 15, ku[1])

        # U-shaped steel mounting yoke arms + silver locking thumbscrew knobs (x=sx..sx+7, y=15..20)
        c.hline(sx + 1, sx + 6, 15, st[4])
        c.vline(sx + 1, 15, 20, st[4])
        c.vline(sx + 6, 15, 20, st[2])
        c.px(sx, 19, st[5])      # left yoke locking knob
        c.px(sx + 7, 19, st[3])  # right yoke locking knob

        # DMX ballast box on top + status LED
        c.span(sx + 2, 16, sx + 5, 17, ku[3])
        c.px(sx + 3, 16, led_col)

        # 3/4 Top ribbed cooling barrel of spotlight housing (x=sx+2..sx+5, y=18..20)
        c.span(sx + 2, 18, sx + 5, 20, ap[4])
        c.hline(sx + 2, sx + 4, 18, ap[5])
        c.px(sx + 2, 19, ku[1])
        c.px(sx + 4, 19, ku[1])

        # Open 4-leaf matte charcoal barn doors flaring diagonally outward!
        # Upper trapezoid barn-door hood (y=20..21)
        c.hline(sx + 1, sx + 6, 20, ku[2])
        c.px(sx, 20, ku[3])
        c.px(sx + 7, 20, ku[1])
        # Left & right flared wing barn-door flaps (x=sx-1..sx and x=sx+7..sx+8, y=21..27)
        c.vline(sx, 21, 27, ku[3])
        c.vline(sx - 1, 22, 26, ku[2])
        c.px(sx - 1, 21, ku[4])
        c.vline(sx + 7, 21, 27, ku[1])
        c.vline(sx + 8, 22, 26, ku[0])
        # Lower trapezoid barn-door flap (y=28..29)
        c.hline(sx + 1, sx + 6, 28, ku[2])
        c.hline(sx + 2, sx + 5, 29, ku[0])

        # Front lens bezel (x=sx+1..sx+6, y=21..27)
        c.span(sx + 1, 21, sx + 6, 27, ku[1])
        # Glowing Fresnel Spotlight Lens (x=sx+2..sx+5, y=22..26)
        if temp == "cool":
            c.span(sx + 2, 22, sx + 5, 26, gl[5])
            c.span(sx + 2, 23, sx + 4, 25, gl[6])
            c.span(sx + 3, 23, sx + 4, 24, wh[6])
            c.px(sx + 5, 26, bl[4])
        else:
            c.span(sx + 2, 22, sx + 5, 26, og[4])
            c.span(sx + 2, 23, sx + 4, 25, og[5])
            c.px(sx + 3, 23, wh[6])
            c.px(sx + 4, 23, ak[7])
            c.px(sx + 3, 24, ak[7])
            c.px(sx + 5, 26, og[3])

    return c


BUILDERS = {
    "mc-in-opus-library-shelf": build_library_shelf,
    "mc-in-opus-mci-sofa-n": build_sofa_north,
    "mc-in-opus-museum-painting-large": build_museum_painting,
    "mc-in-opus-rest-bottle-shelf": build_rest_bottle_shelf,
    "mc-in-opus-rest-omakase-counter": build_omakase_counter,
    "mc-in-opus-restaurant-booth-set": build_restaurant_booth_set,
    "mc-in-opus-restaurant-table-4p": build_restaurant_table_4p,
    "mc-in-opus-sento-fuji-mural": build_sento_fuji_mural,
    "mc-in-opus-shrine-shimenawa": build_shrine_shimenawa,
    "mc-in-opus-studio-light-truss": build_studio_light_truss,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, fn in BUILDERS.items():
        canvas = fn()
        assert (canvas.w, canvas.h) == (48, 32), f"{item_id}: bad size {(canvas.w, canvas.h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
