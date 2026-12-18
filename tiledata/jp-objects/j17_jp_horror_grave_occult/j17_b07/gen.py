#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b07
(퇴마·고서점·골동품·수사 보드 10종:
 고서적 책장·사건 수사 코르크보드·골동품 유리장·저주 VHS 선반·푸른 영혼 화로·
 오후다 제작 작업대·봉인 영혼 유리병 철창·보라 비단 납골함·사영기 삼각대와 EMF·흩어진 부적 데칼)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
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
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(rx, 0.01)) ** 2 + ((y - cy) / max(ry, 0.01)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j17-occult-bookshf (4x3 = 64x48, Class A)
# Crammed dark-wood Japanese occult archive bookshelf packed with
# thread-bound folklore tomes, scrolls and sealed glass jars.
# ---------------------------------------------------------------------------
def gen_occult_bookshf() -> None:
    c = PixelCanvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    nv = P["navy"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    cr = P["cream"]
    st = P["straw"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    wh = P["white"]
    sn = P["stone"]

    # Ground contact shadow (offset bottom-right from top-left light)
    c.rect(5, 44, 60, 46, kr[0])
    c.hline(7, 59, 46, ik[0])

    # --- CLASS A 7PX DEEP 3/4 TOP CORNICE PLANE (x=4..59, y=3..9) ---
    c.rect(4, 3, 59, 9, dw[3])
    c.box(4, 3, 59, 9, dw[0])
    c.rect(5, 4, 58, 8, dw[4])
    c.hline(5, 58, 4, wd[3])
    # Subtle wood grain streaks & dust patches across top plane
    for gx, gy in ((9, 5), (10, 5), (22, 6), (23, 6), (39, 5), (40, 5), (50, 7), (51, 7)):
        c.px(gx, gy, wd[4])
    for dx, dy in ((15, 7), (34, 6), (54, 5)):
        c.px(dx, dy, sn[2])

    # Small flat archive folio & rolled scroll resting on top-left & top-right of top plane
    # Left folio book lying flat (x=8..16, y=4..7)
    c.rect(8, 4, 16, 6, nv[1])
    c.hline(8, 15, 4, nv[3])
    c.hline(9, 16, 7, cr[4])  # page fore-edge
    c.px(16, 5, cr[3])
    c.px(11, 5, yl[4])        # title slip (daisen)
    # Right rolled scroll lying on top plane (x=44..54, y=5..7)
    c.hline(45, 53, 5, cr[5])
    c.hline(45, 53, 6, st[3])
    c.px(44, 6, rd[3])        # scroll roller tip
    c.px(54, 6, rd[3])
    c.vline(49, 5, 6, rd[4])  # crimson tying cord

    # Crisp 1px front cornice highlight (y=9) + 1px overhang shadow (y=10)
    c.hline(5, 58, 9, wd[4])
    c.hline(8, 42, 9, wd[5])
    c.hline(4, 59, 10, dw[0])

    # --- MAIN BOOKCASE BODY & VERTICAL STILES (x=4..59, y=11..44) ---
    c.rect(4, 11, 59, 43, dw[0])
    # Left stile (x=4..6), Center divider post (x=31..32), Right stile (x=57..59)
    for sx1, sx2 in ((4, 6), (31, 32), (57, 59)):
        c.rect(sx1, 11, sx2, 43, dw[2])
        c.vline(sx1, 11, 43, dw[0])
        c.vline(sx2, 11, 43, dw[0])
    c.vline(5, 11, 42, wd[3])
    c.vline(31, 11, 42, wd[2])
    c.vline(58, 11, 42, dw[3])

    # Lower plinth & carved bracket feet (y=41..44)
    c.rect(4, 41, 59, 43, dw[2])
    c.hline(5, 58, 41, wd[3])
    c.hline(4, 59, 43, dw[0])
    for fx1, fx2 in ((5, 9), (29, 34), (54, 58)):
        c.rect(fx1, 43, fx2, 44, dw[2])
        c.hline(fx1, fx2, 44, dw[0])

    # Three dark recessed shelf cavities:
    #   Row 1: y=11..19 (shelf plank at y=20..21)
    #   Row 2: y=22..30 (shelf plank at y=31..32)
    #   Row 3: y=33..40
    for sy in (20, 31):
        c.hline(6, 30, sy, wd[4])      # 3/4 shelf plank top edge
        c.hline(33, 57, sy, wd[4])
        c.hline(6, 30, sy + 1, dw[2])  # shelf plank front face
        c.hline(33, 57, sy + 1, dw[2])

    # Deep dark back panel inside all 6 bays
    for by1, by2 in ((11, 19), (22, 30), (33, 40)):
        c.rect(7, by1, 30, by2, ik[0])
        c.rect(33, by1, 56, by2, ik[0])
        c.hline(7, 30, by1, dw[0])
        c.hline(33, 56, by1, dw[0])

    # Helper: Japanese thread-bound wahon tome standing vertically with 3/4 page-top cap
    def draw_tome(x: int, w: int, y_top: int, y_bot: int, spine_hi: RGBA, spine_lo: RGBA, stitch: bool = True) -> None:
        # 1px 3/4 top edge of white/cream pages receding into shelf
        c.hline(x, x + w - 1, y_top, cr[4])
        # Spine vertical body
        c.rect(x, y_top + 1, x + w - 1, y_bot, spine_hi)
        if w >= 2:
            c.vline(x + w - 1, y_top + 1, y_bot, spine_lo)
        if stitch:
            # Traditional 4-hole Japanese wahon white thread binding ticks & paper title strip
            c.px(x, y_top + 2, wh[5])
            c.px(x, y_bot - 1, wh[5])
            if y_bot - y_top >= 6:
                c.vline(x, y_top + 3, y_top + 4, cr[5])

    # Helper: Sealed occult glass specimen jar inside shelf
    def draw_jar(x: int, y_bot: int, fluid_hi: RGBA, fluid_lo: RGBA) -> None:
        # Jar dimensions: 5px wide (x..x+4), 7px tall (y_bot-6..y_bot)
        yt = y_bot - 6
        # Cork/wood lid + yellow ofuda paper seal pasted over top
        c.hline(x + 1, x + 3, yt, yl[4])
        c.px(x + 2, yt, rd[3])
        c.hline(x + 1, x + 3, yt + 1, wd[3])
        # Glass jar shoulders & body
        c.rect(x, yt + 2, x + 4, y_bot, gl[2])
        c.vline(x, yt + 2, y_bot, gl[4])
        c.vline(x + 4, yt + 2, y_bot, gl[1])
        # Preserved specimen core floating inside fluid
        c.rect(x + 1, yt + 3, x + 3, y_bot - 1, fluid_lo)
        c.px(x + 2, yt + 4, fluid_hi)
        c.px(x + 1, yt + 2, gl[6])  # specular glass glint
        c.hline(x + 1, x + 3, y_bot, gl[1])

    # --- BAY 1 (Top-Left, x=7..30, y=11..19): Thread-bound indigo/crimson folklore tomes + jar ---
    tomes_b1 = [
        (7, 3, 12, nv[3], nv[1]),
        (10, 2, 13, nv[2], nv[0]),
        (12, 3, 12, mp[3], mp[1]),
        (15, 2, 13, dw[4], dw[2]),
        (17, 3, 12, nv[4], nv[2]),
        (20, 3, 13, rd[2], rd[0]),
    ]
    for tx, tw, ty, hi, lo in tomes_b1:
        draw_tome(tx, tw, ty, 19, hi, lo)
    # Sealed cyan-green specimen jar at right of Bay 1 (x=24..28)
    draw_jar(24, 19, tl[5], tl[2])

    # --- BAY 2 (Top-Right, x=33..56, y=11..19): Honeycomb pigeonhole of rolled scrolls + jars ---
    # Wooden scroll cubby divider at x=45
    c.vline(45, 12, 19, dw[3])
    c.hline(33, 44, 15, dw[3])
    # Rolled scroll ends peeking out in 3/4 (round parchment ends with crimson/navy centers)
    scroll_ends = [
        (34, 13, cr[5], rd[3]), (37, 13, st[4], nv[2]), (40, 13, cr[4], rd[4]), (43, 13, st[5], dw[1]),
        (34, 17, st[4], rd[3]), (37, 17, cr[5], dw[1]), (40, 17, st[3], rd[3]), (43, 17, cr[4], nv[2]),
    ]
    for sx, sy, sc_rim, sc_core in scroll_ends:
        c.rect(sx, sy, sx + 1, sy + 1, sc_rim)
        c.px(sx + 1, sy + 1, sc_core)
    # Twin sealed specimen jars on right side of Bay 2 (x=46..50, x=51..55)
    draw_jar(46, 19, gr[5], gr[2])
    draw_jar(51, 19, rd[4], mp[1])

    # --- BAY 3 (Mid-Left, x=7..30, y=22..30): Dense row of ancient wahon encyclopedias & leaning tome ---
    tomes_b3 = [
        (7, 2, 23, dw[5], dw[2]),
        (9, 3, 23, nv[3], nv[1]),
        (12, 2, 24, st[3], st[1]),
        (14, 3, 23, nv[2], nv[0]),
        (17, 3, 23, mp[4], mp[2]),
        (20, 2, 24, cd[4], cd[2]),
        (22, 3, 23, nv[3], nv[1]),
    ]
    for tx, tw, ty, hi, lo in tomes_b3:
        draw_tome(tx, tw, ty, 30, hi, lo)
    # Leaning tome on right of Bay 3 (x=26..29)
    c.line(26, 24, 29, 30, rd[3])
    c.line(27, 24, 30, 30, rd[2])
    c.px(26, 23, cr[4])

    # --- BAY 4 (Mid-Right, x=33..56, y=22..30): Stacked flat grimoires + jar + hanging talisman ---
    # Horizontal stack of 3 thick bound folklore codices (x=34..43, y=24..30)
    c.rect(34, 28, 43, 30, nv[2])
    c.hline(35, 42, 29, cr[4])
    c.rect(34, 26, 42, 27, mp[3])
    c.hline(35, 41, 27, cr[5])
    c.rect(35, 24, 42, 25, dw[4])
    c.hline(35, 42, 24, cr[3])
    # Sealed amber/spirit jar in center (x=45..49)
    draw_jar(45, 30, yl[5], yl[2])
    # Vertical dark grimoires on far right (x=51..56)
    draw_tome(51, 3, 23, 30, nv[2], nv[0])
    draw_tome(54, 2, 24, 30, dw[4], dw[2])

    # --- BAY 5 (Bot-Left, x=7..30, y=33..40): Heavy oversized folio volumes & wooden scroll box ---
    tomes_b5 = [
        (7, 3, 34, mp[2], mp[0]),
        (10, 3, 34, nv[3], nv[1]),
        (13, 3, 34, nv[2], nv[0]),
        (16, 2, 35, st[4], st[2]),
        (18, 3, 34, dw[4], dw[2]),
    ]
    for tx, tw, ty, hi, lo in tomes_b5:
        draw_tome(tx, tw, ty, 40, hi, lo)
    # Sealed Paulownia wooden scroll box (kiribako) tied with red cord (x=22..29, y=35..40)
    c.rect(22, 35, 29, 40, cd[4])
    c.hline(22, 29, 35, cd[5])
    c.vline(29, 35, 40, cd[2])
    c.vline(25, 35, 40, rd[3])
    c.hline(22, 29, 37, rd[3])

    # --- BAY 6 (Bot-Right, x=33..56, y=33..40): Tomes, tied scroll bundle & glowing cyan jar ---
    draw_tome(33, 3, 34, 40, nv[3], nv[1])
    draw_tome(36, 2, 35, 40, mp[3], mp[1])
    draw_tome(38, 3, 34, 40, dw[4], dw[1])
    # Stacked scroll tubes (x=42..49, y=36..40)
    for sx, sy in ((42, 38), (45, 38), (48, 38), (43, 36), (46, 36)):
        c.rect(sx, sy, sx + 2, sy + 1, cr[4])
        c.px(sx + 1, sy + 1, rd[3])
    draw_jar(51, 40, gl[6], tl[3])

    # Yellow sealing ofuda talisman pasted onto center divider post (x=30..33, y=18..24)
    c.rect(30, 18, 33, 24, yl[4])
    c.hline(30, 32, 18, yl[5])
    c.vline(33, 19, 24, yl[2])
    c.px(31, 19, rd[4])
    c.px(32, 21, rd[3])
    c.px(31, 22, rd[4])
    c.px(31, 23, kr[1])

    # Subtle dusty cobweb filaments at top-left shelf corner (x=7..10, y=11..13)
    c.px(7, 11, sn[4])
    c.px(8, 11, sn[3])
    c.px(7, 12, sn[3])

    c.save("jp-j17-occult-bookshf")


# ---------------------------------------------------------------------------
# 2. jp-j17-mystery-pinbd (4x2 = 64x32, Class A)
# Detective and occult investigation corkboard covered with clipped Japanese
# newspaper articles, monochrome photos and crimson yarn threads.
# ---------------------------------------------------------------------------
def gen_mystery_pinbd() -> None:
    c = PixelCanvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    kr = P["kuro"]
    ik = P["ink"]
    cr = P["cream"]
    kn = P["kinari"]
    cw = P["coolwhite"]
    wh = P["white"]
    kw = P["kawara"]
    st = P["steel"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    tl = P["teal"]

    # Ground / wall-base shadow underneath freestanding/wall-mounted investigation board unit
    c.rect(4, 29, 60, 30, kr[0])

    # --- CLASS A 5PX DEEP 3/4 TOP WOODEN HEADER BEAM / ARCHIVE CORNICE (x=3..60, y=2..6) ---
    c.rect(3, 2, 60, 6, dw[3])
    c.box(3, 2, 60, 6, dw[0])
    c.rect(4, 3, 59, 5, wd[3])
    c.hline(4, 59, 3, wd[4])
    # Small case-file folder & brass magnifier resting flat on the 3/4 top header shelf
    c.rect(10, 3, 18, 5, cr[3])
    c.hline(10, 17, 3, cr[5])
    c.px(13, 4, rd[3])  # "極秘" red stamp mark on folder
    c.hline(46, 49, 4, yl[4])  # small brass pin case on top right
    # Crisp 1px front bevel highlight (y=6) + 1px overhang shadow onto corkboard (y=7)
    c.hline(4, 59, 6, cd[4])
    c.hline(3, 60, 7, dw[0])

    # Outer dark-timber side frames (x=3..5 and x=58..60, y=7..28)
    for fx1, fx2 in ((3, 5), (58, 60)):
        c.rect(fx1, 7, fx2, 28, dw[2])
        c.vline(fx1, 7, 28, dw[0])
        c.vline(fx2, 7, 28, dw[0])
    c.vline(4, 8, 26, wd[3])
    c.vline(59, 8, 26, dw[3])

    # --- WARM TEXTURED CORKBOARD INTERIOR (x=6..57, y=8..25) ---
    for cy in range(8, 26):
        for cx in range(6, 58):
            h = (cx * 7 + cy * 13) % 11
            if h in (0, 1):
                tone = wd[3]
            elif h in (2, 3, 4):
                tone = cd[2]
            elif h in (5, 6):
                tone = ch[3]
            else:
                tone = wd[2]
            c.px(cx, cy, tone)
    # Top & left inner frame shadow on cork
    c.hline(6, 57, 8, dw[1])
    c.vline(6, 8, 25, dw[1])

    # --- PINNED NEWSPAPER ARTICLES, MONOCHROME PHOTOS & OCCULT CLUES (NO LIVE PEOPLE) ---

    # 1. Left Large Yellowed Japanese Newspaper Clipping (x=8..19, y=10..19)
    c.rect(8, 10, 19, 19, cr[5])
    c.vline(19, 11, 19, cr[2])
    c.hline(9, 19, 19, dw[1])  # paper drop shadow
    # Bold dark ink Japanese newspaper vertical/horizontal headline bar
    c.rect(9, 11, 18, 12, kr[1])
    c.px(11, 11, cr[5])
    c.px(15, 12, cr[5])
    # Monochrome inset photo of dark shrine gate + vertical text columns
    c.rect(9, 14, 13, 17, kw[1])
    c.hline(10, 12, 15, kw[4])  # tiny torii crossbar silhouette
    c.vline(10, 15, 17, kw[3])
    c.vline(12, 15, 17, kw[3])
    for vx in (15, 17):
        c.vline(vx, 14, 18, kr[3])
        c.px(vx, 16, cr[4])

    # 2. Lower-Left Torn Yellow Note / Missing-Date Slip (x=11..17, y=20..24)
    c.rect(11, 20, 17, 24, yl[4])
    c.hline(11, 16, 20, yl[5])
    c.hline(12, 15, 22, kr[2])
    c.px(16, 23, rd[3])

    # 3. Top-Center Monochrome Spirit Photo #1 — Cursed Forest Well (x=22..29, y=9..16)
    c.rect(22, 9, 29, 16, wh[5])      # white photo paper border
    c.rect(23, 10, 28, 14, kr[0])     # dark B&W photo emulsion
    c.hline(24, 27, 12, kw[4])        # eerie glowing stone well rim in B&W
    c.rect(24, 13, 27, 14, kw[2])
    c.px(25, 11, cw[4])               # ghostly pale wisp rising from well

    # 4. Center Occult Pentagram / Shrine Map Diagram Sheet (x=26..38, y=15..24)
    c.rect(26, 15, 38, 24, kn[4])
    c.hline(26, 37, 15, kn[5])
    c.vline(38, 16, 24, kn[2])
    # Drawn contour/river line & red circled occult ritual locus
    c.line(27, 22, 37, 17, kw[3])
    c.box(30, 18, 34, 22, rd[3])
    c.px(32, 20, rd[4])
    c.px(28, 17, kr[2])
    c.px(36, 22, kr[2])

    # 5. Top-Right Newspaper Clipping #2 (x=33..43, y=9..14)
    c.rect(33, 9, 43, 14, cr[4])
    c.hline(33, 42, 9, cr[6])
    c.hline(34, 41, 10, kr[1])
    c.hline(34, 42, 12, kw[3])
    c.hline(34, 39, 13, kw[2])

    # 6. Right Monochrome Photo #2 — Dark Mountain Torii / Tunnel (x=45..53, y=10..17)
    c.rect(45, 10, 53, 17, cw[4])
    c.rect(46, 11, 52, 15, kr[1])
    c.hline(47, 51, 12, kw[5])
    c.vline(48, 12, 15, kw[4])
    c.vline(50, 12, 15, kw[4])
    c.px(49, 14, kr[0])

    # 7. Far-Right Pinned Yellow Exorcism Ofuda Talisman & Small Snapshot (x=42..55, y=18..24)
    c.rect(52, 18, 55, 24, yl[4])
    c.vline(52, 18, 23, yl[5])
    c.px(53, 20, rd[3])
    c.px(54, 22, rd[3])

    c.rect(42, 19, 49, 24, wh[4])
    c.rect(43, 20, 48, 22, ik[0])
    c.px(45, 21, cw[4])
    c.px(46, 21, kw[4])

    # --- CRISSCROSSING CRIMSON INVESTIGATION YARN THREADS & PUSHPINS ---
    pin_coords = [
        (13, 10),  # left newspaper
        (14, 20),  # lower-left yellow note
        (25, 9),   # well photo
        (32, 16),  # center map hub
        (38, 9),   # top-right clipping
        (49, 10),  # torii photo
        (45, 19),  # bottom-right photo
        (53, 18),  # ofuda slip
    ]
    yarn_edges = [
        ((13, 10), (25, 9)),
        ((13, 10), (32, 16)),
        ((14, 20), (32, 16)),
        ((25, 9), (32, 16)),
        ((38, 9), (32, 16)),
        ((38, 9), (49, 10)),
        ((49, 10), (32, 16)),
        ((32, 16), (45, 19)),
        ((49, 10), (53, 18)),
        ((45, 19), (53, 18)),
    ]
    for (x1, y1), (x2, y2) in yarn_edges:
        c.line(x1, y1, x2, y2, rd[3])
    # Highlight center hub threads slightly brighter crimson so network pops at 1x
    c.line(25, 9, 32, 16, rd[4])
    c.line(32, 16, 49, 10, rd[4])

    # Colored pushpin heads on top of threads
    for idx, (px_x, px_y) in enumerate(pin_coords):
        if idx in (0, 3, 5):
            c.px(px_x, px_y, rd[5])
        elif idx in (2, 7):
            c.px(px_x, px_y, yl[5])
        else:
            c.px(px_x, px_y, tl[4])

    # --- PROJECTING 3/4 LOWER EVIDENCE TRAY LEDGE (x=4..59, y=26..29) ---
    c.hline(4, 59, 26, wd[4])   # tray 3/4 top plane row 1
    c.hline(4, 59, 27, cd[4])   # tray 3/4 top plane front lip
    # White chalk stick, red marker & brass pin tin sitting in tray
    c.hline(12, 16, 26, wh[5])
    c.hline(28, 32, 26, rd[4])
    c.rect(46, 25, 49, 26, yl[4])
    # Tray front face & bottom frame border
    c.hline(3, 60, 28, dw[2])
    c.hline(3, 60, 29, dw[0])

    c.save("jp-j17-mystery-pinbd")


# ---------------------------------------------------------------------------
# 3. jp-j17-curio-glass-cab (3x3 = 48x48, Class A)
# Dusty antique-shop glass curio cabinet displaying wooden masks,
# bronze mirrors, ceremonial bells and sealed clay urns.
# ---------------------------------------------------------------------------
def gen_curio_glass_cab() -> None:
    c = PixelCanvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    gl = P["glass"]
    yl = P["yellow"]
    st = P["straw"]
    cr = P["cream"]
    rd = P["red"]
    tl = P["teal"]
    sl = P["soil"]
    br = P["brick"]
    sn = P["stone"]

    # Ground contact shadow
    c.rect(6, 44, 43, 46, kr[0])

    # --- CLASS A 7PX DEEP 3/4 TOP CROWN PLANE (x=5..42, y=3..9) ---
    c.rect(5, 3, 42, 9, dw[3])
    c.box(5, 3, 42, 9, dw[0])
    c.rect(6, 4, 41, 8, dw[4])
    c.hline(6, 41, 4, wd[3])
    # Antique brass corner inlays & subtle dust patches on flat top plane
    for bx in (6, 41):
        c.px(bx, 4, yl[3])
        c.px(bx, 8, yl[4])
    for dx, dy in ((13, 6), (14, 6), (29, 5), (35, 7)):
        c.px(dx, dy, sn[2])
    # Crisp 1px front cornice highlight (y=9) + 1px overhang shadow (y=10)
    c.hline(6, 41, 9, wd[4])
    c.hline(10, 34, 9, wd[5])
    c.hline(5, 42, 10, dw[0])

    # --- GLASS VITRINE DISPLAY CASE BODY (x=6..41, y=11..35) ---
    c.rect(6, 11, 41, 35, dw[2])
    c.vline(6, 11, 44, dw[0])
    c.vline(41, 11, 44, dw[0])
    c.vline(7, 11, 35, wd[3])
    c.vline(40, 11, 35, dw[3])

    # Left glass pane cavity (x=8..22, y=12..34) & Right glass pane cavity (x=25..39, y=12..34)
    c.rect(8, 12, 22, 34, ik[0])
    c.rect(25, 12, 39, 34, ik[0])
    # Faint dark-teal antique glass tint along interior borders
    c.box(8, 12, 22, 34, gl[0])
    c.box(25, 12, 39, 34, gl[0])

    # Interior wooden middle display shelf (y=23..24) visible inside both glass doors
    c.hline(8, 22, 23, wd[3])
    c.hline(25, 39, 23, wd[3])
    c.hline(8, 22, 24, dw[1])
    c.hline(25, 39, 24, dw[1])

    # --- ARTIFACTS ON UPPER DISPLAY SHELF (y=13..22) ---
    # 1. Pale Noh / Kitsune Fox Wooden Mask on stand (Left pane, x=9..14, y=14..22)
    c.vline(11, 20, 22, dw[3])       # wooden display peg
    c.hline(10, 12, 22, dw[4])
    c.rect(10, 15, 13, 19, cr[5])    # carved white-lacquer wooden mask face
    c.hline(10, 13, 14, cr[6])
    c.px(9, 14, cr[4])               # pointed fox/demon ear left
    c.px(14, 14, cr[4])              # pointed ear right
    c.px(10, 16, kr[0])              # narrow dark eye slit
    c.px(13, 16, kr[0])
    c.px(10, 15, rd[3])              # crimson mask paint accents
    c.px(13, 15, rd[3])
    c.hline(11, 12, 19, rd[3])
    c.hline(11, 12, 20, cr[3])       # tapered chin

    # 2. Carved Crimson/Wood Hannya/Tengu Mask (Left pane right side, x=16..21, y=15..22)
    c.vline(18, 20, 22, dw[3])
    c.rect(17, 16, 20, 20, rd[3])
    c.hline(17, 20, 15, rd[4])
    c.px(16, 14, cr[5])              # small ivory horn left
    c.px(21, 14, cr[5])              # small ivory horn right
    c.px(17, 17, yl[5])              # gleaming gilded eyes
    c.px(20, 17, yl[5])
    c.hline(18, 19, 19, kr[0])       # grimacing mouth

    # 3. Patinaed Ancient Bronze Mirror (Shinju-kyo) on carved wood stand (Right pane, x=26..33, y=14..22)
    c.hline(27, 32, 22, wd[3])       # wooden cradle feet
    c.px(28, 21, dw[4])
    c.px(31, 21, dw[4])
    c.ellipse_fill(29.5, 17.5, 3.2, 3.2, tl[2])   # verdigris bronze disc
    c.ellipse_fill(29.5, 17.5, 2.1, 2.1, tl[4])   # polished bronze mirror face
    c.px(28, 16, gl[6])                           # mirror glint
    c.px(29, 14, yl[3])                           # tarnished brass rim boss
    c.px(30, 18, yl[2])

    # 4. Small Brass Ceremonial Suzu Handbell beside mirror (Right pane, x=35..38, y=16..22)
    c.vline(36, 19, 22, rd[3])       # red lacquered handle & silk tassel
    c.px(37, 21, cr[5])
    c.rect(35, 16, 37, 18, yl[4])    # tiered brass bell cluster
    c.px(36, 15, yl[5])
    c.px(37, 18, yl[2])

    # --- ARTIFACTS ON LOWER DISPLAY SHELF (y=25..34) ---
    # 5. Sealed Clay Urn #1 wrapped with hemp rope & yellow ofuda lid seal (Left pane, x=10..15, y=26..34)
    c.hline(11, 14, 26, yl[4])       # yellow ofuda sealing paper draped over urn mouth
    c.px(12, 26, rd[3])
    c.px(11, 27, yl[4])              # hanging paper flap
    c.rect(10, 28, 15, 33, sl[3])    # clay urn belly
    c.vline(10, 29, 32, sl[4])
    c.vline(15, 29, 32, sl[1])
    c.hline(10, 15, 30, st[4])       # hemp rope binding around waist
    c.hline(11, 14, 34, sl[2])

    # 6. Standing Ceremonial Bronze Temple Bell (Bonsho/Rei) (Left pane, x=17..21, y=27..34)
    c.px(19, 27, yl[5])
    c.rect(18, 28, 20, 29, yl[4])
    c.rect(17, 30, 21, 33, yl[3])
    c.vline(18, 30, 33, yl[5])
    c.hline(17, 21, 34, yl[2])

    # 7. Large Sealed Terracotta Cursed Reliquary Jar (Right pane, x=27..33, y=26..34)
    c.hline(28, 32, 26, yl[5])       # top sealing talisman cap
    c.px(30, 26, rd[4])
    c.hline(28, 32, 27, br[3])
    c.rect(27, 28, 33, 33, br[4])
    c.vline(27, 28, 33, br[5])
    c.vline(33, 28, 33, br[2])
    c.hline(27, 33, 30, cr[4])       # white shimenawa rope cord
    c.vline(30, 27, 31, yl[4])       # vertical ofuda strip hanging down belly
    c.px(30, 29, rd[3])
    c.hline(28, 32, 34, br[2])

    # 8. Tiny Jade/Bronze Ritual Cup (Right pane, x=35..38, y=30..34)
    c.rect(35, 31, 38, 33, tl[3])
    c.hline(35, 38, 30, tl[5])
    c.hline(36, 37, 34, tl[1])

    # --- CENTER DOUBLE-DOOR WOOD MULLION, BRASS HANDLES & GLASS GLINTS ---
    c.rect(23, 11, 24, 35, dw[2])
    c.vline(23, 11, 35, wd[3])
    c.vline(24, 11, 35, dw[0])
    # Twin antique brass door knobs
    c.px(22, 23, yl[5])
    c.px(25, 23, yl[4])

    # Crisp diagonal glass reflection streaks OVER the glass panes (binary alpha!)
    for gx, gy in ((9, 14), (10, 13), (11, 12), (9, 28), (10, 27), (26, 15), (27, 14), (28, 13), (36, 28), (37, 27)):
        c.px(gx, gy, gl[5])
    c.px(10, 12, gl[6])
    c.px(27, 13, gl[6])
    # Dusty cobweb corner inside upper-right glass frame
    c.px(39, 12, sn[4])
    c.px(38, 12, sn[3])
    c.px(39, 13, sn[3])

    # --- LOWER SOLID WOODEN DRAWER BASE & BRACKET FEET (y=36..44) ---
    c.hline(6, 41, 36, wd[4])        # slight 1px waist molding ledge
    c.rect(6, 37, 41, 42, dw[2])
    # Two recessed antique drawers (left x=8..22, right x=25..39)
    for dx1, dx2 in ((8, 22), (25, 39)):
        c.box(dx1, 38, dx2, 41, dw[0])
        c.rect(dx1 + 1, 39, dx2 - 1, 40, dw[3])
        mx = (dx1 + dx2) // 2
        c.hline(mx - 1, mx + 1, 39, yl[4])  # brass bail pull
        c.px(mx, 39, yl[5])
    c.hline(5, 42, 42, dw[1])
    c.hline(5, 42, 43, dw[0])
    # Carved bracket feet at corners
    for fx1, fx2 in ((6, 10), (37, 41)):
        c.rect(fx1, 43, fx2, 44, dw[2])
        c.hline(fx1, fx2, 44, dw[0])

    c.save("jp-j17-curio-glass-cab")


# ---------------------------------------------------------------------------
# 4. jp-j17-vhs-cursed-shf (3x2 = 48x32, Class B)
# Retro wooden shelf stacked with unmarked black VHS video cassettes,
# a dusty 90s camcorder and flickering tiny monitor.
# ---------------------------------------------------------------------------
def gen_vhs_cursed_shf() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    kw = P["kawara"]
    st = P["steel"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]

    # Ground contact shadow
    c.rect(4, 29, 44, 30, kr[0])

    # --- STURDY RETRO 2-TIER WOODEN AV RACK (x=3..44, y=9..29) ---
    # 6px deep 3/4 wooden top shelf plane (y=9..14)
    c.rect(3, 9, 44, 14, dw[3])
    c.box(3, 9, 44, 14, dw[0])
    c.rect(4, 10, 43, 13, wd[3])
    c.hline(4, 43, 10, wd[4])
    # Crisp 1px front lip highlight (y=14) + 1px overhang shadow (y=15)
    c.hline(4, 43, 14, cd[4])
    c.hline(3, 44, 15, dw[0])

    # Side wooden panels & dark lower VHS storage bay (y=16..28)
    c.rect(3, 16, 44, 28, dw[0])
    for sx1, sx2 in ((3, 5), (42, 44)):
        c.rect(sx1, 15, sx2, 28, dw[2])
        c.vline(sx1, 15, 29, dw[0])
        c.vline(sx2, 15, 29, dw[0])
    c.vline(4, 16, 27, wd[3])
    c.vline(43, 16, 27, dw[3])

    # Dark recessed lower shelf cavity (x=6..41, y=16..26) + bottom shelf plank (y=27..28)
    c.rect(6, 16, 41, 26, ik[0])
    c.hline(6, 41, 27, wd[3])
    c.hline(4, 43, 28, dw[2])
    c.hline(3, 44, 29, dw[0])

    # --- TOP-SHELF PROP 1: FLICKERING TINY 90S CRT FIELD MONITOR (x=5..18, y=2..12) ---
    # Boxy dark charcoal CRT casing with 3px 3/4 top hood (y=2..4)
    c.rect(6, 2, 17, 4, kr[3])
    c.hline(6, 17, 2, kr[1])
    c.hline(6, 17, 4, kr[4])      # front bezel top edge
    c.rect(5, 4, 18, 12, kr[2])
    c.box(5, 4, 18, 12, kr[0])
    c.vline(6, 4, 11, kr[3])
    # Glowing flickering cursed static screen (x=7..15, y=5..10): ominous white ring in cyan static!
    c.rect(7, 5, 15, 10, gl[2])
    for sy in range(5, 11):
        for sx in range(7, 16):
            if (sx * 3 + sy * 5) % 4 == 0:
                c.px(sx, sy, gl[4])
    # Iconic eerie glowing pale-cyan circle ("cursed video ring") centered on tiny CRT!
    c.box(9, 6, 13, 9, cw[5])
    c.px(9, 6, gl[4])
    c.px(13, 6, gl[4])
    c.px(9, 9, gl[4])
    c.px(13, 9, gl[4])
    c.rect(10, 7, 12, 8, kr[0])
    # Tiny monitor control knobs & green power LED on right bezel (x=16..17)
    c.px(16, 6, st[4])
    c.px(16, 8, st[3])
    c.px(16, 10, gr[4])

    # Black AV RCA cable snaking from monitor toward camcorder along tabletop (x=18..22, y=11..12)
    c.hline(18, 22, 12, kr[0])
    c.px(19, 11, yl[4])           # yellow composite video RCA plug
    c.px(21, 11, wh[4])           # white mono audio plug

    # --- TOP-SHELF PROP 2: DUSTY 90S HI8 / VHS-C CAMCORDER (x=22..33, y=5..12) ---
    # Main dark-steel/charcoal camcorder body (x=24..33, y=6..11) with 3/4 top carry handle
    c.hline(26, 31, 5, kr[3])     # top carry strap/handle bar
    c.px(26, 6, kr[1])
    c.px(31, 6, kr[1])
    c.rect(24, 6, 33, 11, st[2])
    c.hline(24, 32, 6, st[4])     # 3/4 top bevel of camcorder body
    c.box(24, 6, 33, 11, kr[0])
    c.rect(26, 8, 30, 10, kr[2])  # side cassette compartment door
    c.px(32, 7, rd[4])            # red standby REC indicator dot
    # Forward-left projecting round optical zoom lens barrel (x=21..24, y=7..10)
    c.rect(21, 7, 24, 10, kr[1])
    c.hline(21, 24, 7, st[3])
    c.rect(21, 8, 22, 9, gl[2])
    c.px(21, 8, gl[6])            # glass objective glint
    # Small top-rear electronic viewfinder eyepiece (x=32..34, y=5..6)
    c.rect(32, 5, 34, 6, kr[2])
    c.px(34, 5, kr[4])

    # --- TOP-SHELF PROP 3: 2 FLAT UNMARKED BLACK VHS TAPES ON RIGHT (x=35..42, y=7..12) ---
    c.rect(35, 10, 42, 12, kr[1])
    c.hline(36, 41, 11, cw[4])    # blank white spine sticker #1
    c.rect(35, 7, 42, 9, kr[2])
    c.hline(35, 42, 7, kr[3])     # 3/4 top face of upper VHS cassette
    c.px(37, 8, cw[3])            # tiny tape spool window
    c.px(40, 8, cw[3])
    c.hline(36, 41, 9, wh[5])     # blank white spine sticker #2 with ominous red slash
    c.px(38, 9, rd[4])

    # --- LOWER SHELF BAY: CRAMMED UNMARKED BLACK VHS CASSETTES (x=6..41, y=16..26) ---
    # Left section (x=6..26): 10 upright unmarked black VHS spines standing side by side
    for idx, vx in enumerate(range(7, 27, 2)):
        y_top = 17 if idx % 3 != 1 else 18
        # 1px 3/4 cassette top edge
        c.hline(vx, vx + 1, y_top, kr[3])
        # Black plastic VHS spine
        c.vline(vx, y_top + 1, 26, kr[2])
        c.vline(vx + 1, y_top + 1, 26, kr[0])
        # Stark unmarked white spine label strip (with occasional eerie red tally mark)
        if idx != 4:
            c.vline(vx, y_top + 3, y_top + 6, cw[4] if idx % 2 == 0 else wh[5])
            if idx in (2, 7):
                c.px(vx, y_top + 4, rd[3])
        else:
            # One tape ominously tagged with a yellow talisman strip!
            c.vline(vx, y_top + 2, y_top + 6, yl[4])
            c.px(vx, y_top + 4, rd[4])

    # Right section (x=28..40): Two horizontal stacks of black VHS cassettes + spilled magnetic tape ribbon!
    for stack_x in (28, 35):
        for sy_idx, sy in enumerate((24, 22, 20, 18)):
            if stack_x == 35 and sy == 18:
                continue
            c.rect(stack_x, sy, stack_x + 5, sy + 1, kr[1] if sy_idx % 2 == 0 else kr[2])
            c.hline(stack_x + 1, stack_x + 4, sy + 1, cw[4] if (stack_x + sy) % 4 == 0 else kr[3])
        # 3/4 top surface on topmost horizontal cassette in each stack
        top_y = 17 if stack_x == 28 else 19
        c.hline(stack_x, stack_x + 5, top_y, kr[3])
        c.px(stack_x + 1, top_y, cw[2])
        c.px(stack_x + 4, top_y, cw[2])

    # Tangled dark-brown/glossy magnetic VHS tape ribbon spilling out over bottom front shelf edge!
    c.px(31, 25, kr[0])
    c.px(32, 26, kw[2])
    c.px(31, 27, kr[0])
    c.px(32, 28, kw[3])
    c.px(33, 28, kr[0])

    c.save("jp-j17-vhs-cursed-shf")


# ---------------------------------------------------------------------------
# 5. jp-j17-ritual-brazier (2x2 = 32x32, Class B)
# Heavy cast-iron tripod Japanese ritual brazier burning eerie pale
# blue-violet spirit embers.
# ---------------------------------------------------------------------------
def gen_ritual_brazier() -> None:
    c = PixelCanvas(32, 32)
    kr = P["kuro"]
    ik = P["ink"]
    ib = P["ibushi"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]
    rd = P["red"]

    # Ground contact shadow with faint eerie deep-indigo glow rim
    c.ellipse_fill(16.0, 28.0, 10.5, 2.6, kr[0])
    c.ellipse_fill(15.5, 27.8, 7.5, 1.6, nv[0])

    # Rear center tripod leg (depth-offset higher & darker, x=15..16, y=23..26)
    c.rect(15, 23, 16, 26, kr[1])
    c.px(15, 26, ib[1])

    # --- HEAVY CAST-IRON CAULDRON / HIBACHI BRAZIER BOWL (x=5..26, y=10..24) ---
    # Bowl rounded lower belly
    c.ellipse_fill(15.5, 18.5, 10.2, 5.8, ib[1])
    c.ellipse_fill(15.2, 18.0, 9.2, 4.8, ib[2])
    # Cast-iron bowl outline in dark kuro[0] (material dark, NOT #000000)
    for x in range(6, 26):
        c.px(x, 23 if 9 <= x <= 22 else 22, kr[0])
    c.vline(5, 13, 20, kr[0])
    c.vline(26, 13, 20, kr[0])

    # Raised decorative cast-iron waist band & iron studs across front belly (y=18..20)
    c.hline(6, 25, 18, ib[3])
    c.hline(6, 25, 19, kr[1])
    for sx in (8, 12, 16, 20, 23):
        c.px(sx, 18, st[4])
        # Faint blue firelight reflecting on upper iron studs
        if sx in (12, 16, 20):
            c.px(sx, 17, bl[2])

    # Twin forged iron side ring handles (left x=3..5, right x=26..28, y=15..19)
    c.box(3, 15, 5, 18, ib[2])
    c.px(3, 15, st[4])
    c.px(4, 16, TRANSPARENT)
    c.px(4, 17, TRANSPARENT)

    c.box(26, 15, 28, 18, ib[1])
    c.px(28, 15, ib[3])
    c.px(27, 16, TRANSPARENT)
    c.px(27, 17, TRANSPARENT)

    # Small frayed yellow ofuda ward charm tied to front-left of iron brazier
    c.rect(9, 19, 10, 22, yl[4])
    c.px(9, 19, yl[5])
    c.px(10, 21, rd[3])

    # --- TWO SPLAYED FRONT CAST-IRON TRIPOD LEGS (y=21..29) ---
    # Front-left clawed iron leg (x=6..9, y=21..29)
    c.rect(7, 21, 9, 26, ib[2])
    c.vline(7, 21, 27, st[3])
    c.rect(6, 26, 8, 28, ib[2])
    c.px(6, 27, st[4])
    c.hline(6, 8, 29, kr[0])

    # Front-right clawed iron leg (x=22..25, y=21..29)
    c.rect(22, 21, 24, 26, ib[1])
    c.vline(23, 21, 27, ib[3])
    c.rect(23, 26, 25, 28, ib[1])
    c.px(24, 27, ib[3])
    c.hline(23, 25, 29, kr[0])

    # --- 7PX TALL 3/4 ELLIPTICAL BOWL RIM & SPIRIT ASH BED (y=9..15) ---
    # Outer thick cast-iron rim ellipse (lit cool blue-steel from inner spirit fire!)
    c.ellipse_fill(15.5, 12.5, 10.5, 3.6, ib[3])
    c.ellipse_fill(15.5, 12.5, 9.6, 2.9, ib[1])
    # Inner glowing rim reflection
    c.hline(9, 22, 9, ib[4])
    c.hline(8, 23, 15, st[4])
    c.hline(11, 20, 16, ib[3])

    # Dark ritual charcoal & spirit-ash bed inside bowl (x=7..24, y=11..14)
    c.ellipse_fill(15.5, 12.7, 8.4, 2.3, nv[0])
    for ax, ay in ((9, 12), (11, 13), (20, 13), (22, 12), (14, 14), (18, 14)):
        c.px(ax, ay, nv[2])
    for ex, ey in ((12, 13), (15, 14), (17, 13), (19, 12)):
        c.px(ex, ey, bl[4])

    # --- EERIE PALE BLUE-VIOLET SPIRIT EMBERS & GHOST FLAMES (y=1..14) ---
    # 1. Outer violet-indigo spectral aura tongues (ink[2] / navy[2..4])
    violet_pts = [
        (10, 11), (10, 10), (11, 9), (11, 8), (12, 7), (13, 6), (14, 5), (15, 4), (16, 3),
        (21, 11), (21, 10), (20, 9), (20, 8), (19, 7), (18, 6), (17, 5), (16, 4),
        (8, 12), (9, 11), (22, 11), (23, 12),
    ]
    for vx, vy in violet_pts:
        c.px(vx, vy, ik[2] if vy < 8 else nv[2])
    c.rect(11, 8, 20, 12, nv[3])
    c.rect(13, 5, 18, 9, nv[4])
    c.px(11, 6, nv[3])   # left licking flame tip
    c.px(20, 7, nv[3])   # right licking flame tip

    # 2. Mid pale-blue spirit fire tongues (blue[3..5])
    c.rect(12, 8, 19, 12, bl[3])
    c.rect(13, 6, 18, 11, bl[4])
    c.vline(15, 4, 11, bl[5])
    c.vline(16, 5, 11, bl[5])
    c.px(12, 7, bl[4])
    c.px(19, 8, bl[4])

    # 3. Incandescent cyan-white ghostly spirit core (glass[5..6] + coolwhite[5] + white[6])
    c.rect(14, 8, 17, 12, gl[5])
    c.rect(14, 9, 17, 11, gl[6])
    c.vline(15, 6, 11, cw[5])
    c.px(15, 10, wh[6])
    c.px(16, 9, cw[5])

    # 4. Detached floating hitodama spirit sparks drifting upward (y=1..5)
    c.px(16, 2, bl[5])
    c.px(15, 1, nv[4])
    c.px(11, 4, bl[4])
    c.px(20, 4, nv[4])
    c.px(21, 3, gl[5])

    c.save("jp-j17-ritual-brazier")


# ---------------------------------------------------------------------------
# 6. jp-j17-amulet-worktbl (4x2 = 64x32, Class B)
# Exorcist craft table spread with yellow brush-painted ofuda slips,
# vermilion cinnabar inkstone, bamboo brush and wooden stamp.
# ---------------------------------------------------------------------------
def gen_amulet_worktbl() -> None:
    c = PixelCanvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    yl = P["yellow"]
    rd = P["red"]
    st = P["straw"]
    cr = P["cream"]
    cw = P["coolwhite"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow underneath table legs
    c.rect(5, 28, 59, 30, kr[0])
    c.rect(7, 26, 57, 28, ik[0])

    # Rear table legs (depth-offset shorter & darker, y=19..25)
    for rx in (8, 54):
        c.rect(rx, 19, rx + 2, 25, dw[1])
        c.vline(rx, 19, 25, dw[2])

    # Lower wooden stretcher crossbar linking side legs
    c.hline(8, 55, 24, dw[2])
    c.hline(8, 55, 25, dw[0])

    # --- CLASS B 10PX DEEP 3/4 EXORCIST CRAFT TABLETOP (x=3..60, y=5..14) ---
    c.rect(3, 5, 60, 14, dw[3])
    c.box(3, 5, 60, 14, dw[0])
    c.rect(4, 6, 59, 13, wd[3])
    c.hline(4, 59, 6, wd[4])
    # Warm plank seam & wood grain lines across tabletop
    c.hline(4, 59, 9, dw[3])
    for gx, gy in ((12, 7), (13, 7), (36, 8), (37, 8), (52, 12), (53, 12)):
        c.px(gx, gy, wd[4])

    # Crisp 1px front tabletop edge highlight (y=14) + front apron & supply drawers (y=15..19)
    c.hline(4, 59, 14, cd[4])
    c.hline(3, 60, 15, dw[0])
    c.rect(5, 16, 58, 19, dw[2])
    c.hline(5, 58, 19, dw[0])

    # Two under-table talisman supply drawers with brass pulls (one slightly cracked with yellow paper visible!)
    c.box(10, 16, 28, 18, dw[0])
    c.rect(11, 17, 27, 17, dw[3])
    c.hline(18, 20, 17, yl[4])

    c.box(35, 16, 53, 18, dw[0])
    c.rect(36, 17, 52, 17, dw[3])
    c.hline(37, 40, 16, yl[4])    # yellow ofuda paper peeking from right drawer!
    c.hline(43, 45, 17, yl[5])

    # Front table legs (brighter & descending to y=29, x=5..7 and x=56..58)
    for lx in (5, 56):
        c.rect(lx, 16, lx + 2, 29, dw[2])
        c.vline(lx, 16, 28, wd[3])
        c.vline(lx + 2, 16, 29, dw[0])
        c.hline(lx, lx + 2, 29, dw[0])

    # --- TABLETOP CRAFT ITEMS (y=3..13) ---

    # 1. Left: Neat Stack of Yellow Ofuda Talisman Slips + Brass Bar Paperweight (x=7..16, y=7..13)
    c.rect(7, 8, 15, 12, yl[3])   # paper stack thickness shadow
    c.rect(7, 7, 15, 11, yl[4])   # top yellow talisman sheet
    c.hline(7, 14, 7, yl[5])
    # Vermilion runes painted on top sheet
    c.px(9, 9, rd[3])
    c.px(11, 9, rd[4])
    c.px(13, 9, rd[3])
    # Gleaming brass bar paperweight across left end of stack
    c.vline(8, 7, 11, yl[5])
    c.px(8, 9, st[5])

    # 2. Center: Dark Felt Calligraphy Pad with Two Active Ofuda Slips Being Painted (x=19..37, y=6..13)
    c.rect(19, 6, 37, 13, kr[1])
    c.box(19, 6, 37, 13, kr[0])
    # Finished vertical yellow ofuda slip #1 (x=21..25, y=7..12)
    c.rect(21, 7, 25, 12, yl[4])
    c.vline(21, 7, 11, yl[5])
    for ry in (8, 9, 10, 11):
        c.px(23, ry, rd[4] if ry % 2 == 0 else rd[3])
    c.px(22, 8, rd[4])            # red temple seal impression at top

    # Active horizontal/angled yellow ofuda slip #2 mid-lettering (x=27..35, y=8..11)
    c.rect(27, 8, 35, 11, yl[5])
    c.hline(27, 35, 11, yl[3])
    c.px(28, 9, rd[4])
    c.px(30, 9, rd[4])
    c.px(30, 10, rd[3])
    c.px(32, 9, rd[4])
    c.px(34, 10, rd[4])           # fresh wet cinnabar stamp mark

    # 3. Right-Center: Carved Slate Inkstone (Suzuri) Filled with Vermilion Cinnabar Ink (x=39..46, y=7..12)
    c.rect(39, 7, 46, 12, kr[2])
    c.box(39, 7, 46, 12, kr[0])
    c.hline(40, 45, 7, kr[4])     # slate bevel
    # Vermilion cinnabar ink pool (shu-zumi) gleaming inside inkstone well!
    c.rect(40, 8, 43, 11, rd[3])
    c.rect(41, 8, 42, 9, rd[4])
    c.px(41, 8, rd[5])            # wet specular ink highlight
    # Half-ground red cinnabar inkstick resting across right lip of inkstone
    c.rect(44, 8, 46, 10, rd[2])
    c.px(45, 8, rd[4])

    # 4. Right: Bamboo Calligraphy Brush (Fude) on Porcelain Rest (x=48..53, y=7..13)
    c.rect(49, 10, 51, 11, cw[4]) # tiny blue-white porcelain brush rest
    # Diagonal/angled bamboo brush shaft with red-dipped white hair tip pointing toward inkstone
    c.line(48, 12, 53, 7, st[4])
    c.px(50, 10, st[2])           # bamboo node ring
    c.px(52, 8, st[5])
    c.px(47, 12, cr[5])           # white goat-hair brush belly
    c.px(46, 12, rd[4])           # vermilion cinnabar-loaded brush tip!

    # 5. Far-Right: Carved Upright Wooden Seal Stamp (Inkan/Hanko) & Cinnabar Pad Dish (x=54..58, y=3..12)
    # Round white porcelain cinnabar paste dish (shuniku) at (x=54..57, y=10..12)
    c.rect(54, 10, 57, 12, wh[5])
    c.rect(55, 10, 56, 11, rd[4])
    # Upright carved boxwood temple block stamp standing beside dish (x=55..58, y=3..8)
    c.rect(55, 3, 58, 8, cd[4])
    c.hline(55, 58, 3, cd[5])     # 3/4 top cap of wooden stamp handle
    c.vline(58, 4, 8, cd[2])
    c.hline(55, 58, 8, rd[3])     # red cinnabar ink staining bottom face of stamp!

    c.save("jp-j17-amulet-worktbl")


# ---------------------------------------------------------------------------
# 7. jp-j17-caged-spirit-jr (2x3 = 32x48, Class A)
# Dark wrought-iron containment cage stand enclosing a glowing sealed
# cyan-flame glass spirit jar wrapped in rope.
# ---------------------------------------------------------------------------
def gen_caged_spirit_jr() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    ik = P["ink"]
    ib = P["ibushi"]
    st = P["steel"]
    dw = P["darkwood"]
    wd = P["wood"]
    gl = P["glass"]
    tl = P["teal"]
    cw = P["coolwhite"]
    wh = P["white"]
    sr = P["straw"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]

    # Ground contact shadow
    c.ellipse_fill(16.0, 44.5, 11.0, 2.3, kr[0])
    c.rect(6, 44, 26, 45, kr[0])

    # --- LOWER HEAVY IRON-BOUND CONTAINMENT PEDESTAL BASE (x=5..26, y=33..44) ---
    # 5px deep 3/4 iron-and-timber pedestal deck (y=33..37)
    c.rect(5, 33, 26, 37, ib[2])
    c.box(5, 33, 26, 37, kr[0])
    c.rect(6, 34, 25, 36, ib[3])
    # Cyan glow from jar illuminating center of pedestal top deck!
    c.ellipse_fill(15.5, 35.0, 5.5, 1.5, tl[1])
    c.hline(12, 19, 35, tl[2])
    # Crisp 1px front bevel highlight (y=37) + overhang shadow (y=38)
    c.hline(6, 25, 37, st[4])
    c.hline(5, 26, 38, kr[0])

    # Pedestal vertical front body (y=39..43) + heavy iron corner feet (y=43..44)
    c.rect(6, 39, 25, 43, dw[2])
    c.vline(6, 39, 44, kr[0])
    c.vline(25, 39, 44, kr[0])
    c.box(8, 39, 23, 42, kr[1])
    # Riveted iron corners & tarnished brass padlock on front of base
    for rx in (7, 24):
        c.vline(rx, 39, 43, ib[3])
    c.rect(14, 39, 17, 41, yl[3])
    c.px(15, 39, yl[5])
    c.hline(5, 26, 43, ib[1])
    for fx1, fx2 in ((5, 8), (23, 26)):
        c.rect(fx1, 43, fx2, 44, ib[2])
        c.hline(fx1, fx2, 44, kr[0])

    # --- REAR WROUGHT-IRON CAGE BARS (drawn BEFORE glass jar for true depth!) ---
    for rbx in (10, 15, 21):
        c.vline(rbx, 10, 34, kr[1])

    # --- GLOWING SEALED CYAN-FLAME GLASS SPIRIT JAR WRAPPED IN ROPE (x=10..21, y=13..35) ---
    # 1. Paper-and-cork sealed jar mouth (x=12..19, y=13..16)
    c.rect(12, 13, 19, 15, cr[4])     # white-yellow sealing paper cap over stopper
    c.hline(13, 18, 13, yl[5])        # 3/4 top cap highlight
    c.px(15, 13, rd[4])               # red vermilion seal stamp on top
    c.px(12, 15, yl[4])               # paper skirt flap left
    c.px(19, 15, yl[3])               # paper skirt flap right

    # 2. Translucent dark-cyan glass jar body (x=10..21, y=17..34) with elliptical 3/4 shoulder & base
    c.ellipse_fill(15.5, 18.5, 5.5, 2.2, gl[3])   # 4px+ 3/4 glass shoulder ellipse!
    c.rect(10, 19, 21, 33, gl[2])
    c.ellipse_fill(15.5, 33.2, 5.5, 1.8, gl[1])   # rounded jar bottom resting on deck
    # Crisp dark-glass outlines (glass[0], NO black) & left specular highlight strip
    c.vline(10, 18, 33, gl[0])
    c.vline(21, 18, 33, gl[0])
    c.vline(11, 19, 32, gl[4])
    c.px(11, 18, gl[6])

    # 3. Swirling Incandescent Cyan Spirit Flame (Hitodama) Trapped Inside Jar (x=12..19, y=19..32)
    c.ellipse_fill(15.5, 27.5, 3.6, 4.2, tl[3])
    c.ellipse_fill(15.5, 27.8, 2.5, 3.0, tl[4])
    c.rect(14, 26, 17, 29, gl[6])
    c.rect(15, 27, 16, 28, wh[6])     # brilliant white-cyan spirit core!
    # Wispy spirit flame tail curling upward toward jar neck (y=20..25)
    c.px(16, 25, gl[6])
    c.px(17, 24, tl[5])
    c.px(16, 23, tl[5])
    c.px(15, 22, gl[5])
    c.px(15, 21, tl[4])
    c.px(13, 24, tl[4])               # secondary tiny orbiting wisp

    # 4. Hemp Shimenawa Sealing Rope Bound Around Jar Neck & Waist + Yellow Ofuda Tag
    # Neck hemp rope collar (y=16..17)
    c.hline(12, 19, 16, sr[4])
    c.hline(12, 19, 17, sr[2])
    c.px(13, 16, cr[5])
    c.px(17, 16, cr[5])
    # Crossed waist hemp rope harness (y=24..25 & diagonal knot)
    c.hline(10, 21, 25, sr[3])
    for rx in range(11, 21, 2):
        c.px(rx, 25, sr[5])           # twisted hemp rope strand highlights
    c.px(15, 24, sr[4])
    c.px(16, 26, sr[3])

    # --- WROUGHT-IRON CONTAINMENT CAGE FRAME & CLASS A 6PX 3/4 TOP CAP (x=6..25, y=2..36) ---
    # Forged iron top suspension ring / finial (x=14..17, y=2..5)
    c.box(14, 2, 17, 5, ib[3])
    c.px(14, 2, st[5])
    c.px(15, 3, TRANSPARENT)
    c.px(16, 3, TRANSPARENT)

    # 6px deep 3/4 wrought-iron cage crown plate (x=6..25, y=5..10)
    c.rect(6, 5, 25, 10, ib[2])
    c.box(6, 5, 25, 10, kr[0])
    c.rect(7, 6, 24, 9, ib[3])
    c.hline(7, 24, 6, st[4])
    # Four iron corner rivets on top crown plate
    for rx, ry in ((8, 6), (23, 6), (8, 9), (23, 9)):
        c.px(rx, ry, st[5])
    # Crisp 1px front top-plate edge (y=10) + shadow (y=11)
    c.hline(7, 24, 10, st[4])
    c.hline(6, 25, 11, kr[0])

    # Front & corner heavy wrought-iron vertical containment bars (x=6..7, 12, 19, 24..25)
    # Outer corner angle-iron posts
    c.vline(6, 11, 35, kr[0])
    c.vline(7, 11, 35, st[3])
    c.vline(24, 11, 35, ib[3])
    c.vline(25, 11, 35, kr[0])
    # Two front vertical cage bars passing IN FRONT OF the glowing jar (x=12 and x=19)
    for fbx in (12, 19):
        c.vline(fbx, 11, 35, ib[1])
        # Rim-lit cyan inner edge on front iron bars where the spirit flame shines from behind!
        c.vline(fbx + (1 if fbx == 12 else -1), 22, 30, tl[2])
        c.px(fbx, 15, st[3])
        c.px(fbx, 32, st[3])

    # Mid-height wrought-iron horizontal binding hoop (y=21..22)
    c.hline(6, 25, 21, st[3])
    c.hline(6, 25, 22, kr[0])
    for rvx in (7, 12, 19, 24):
        c.px(rvx, 21, st[5])

    # Hanging yellow exorcism ofuda ward affixed to front-left cage hoop (x=7..9, y=22..27)
    c.rect(7, 22, 9, 27, yl[4])
    c.px(7, 22, yl[5])
    c.px(8, 24, rd[4])
    c.px(8, 26, rd[3])

    c.save("jp-j17-caged-spirit-jr")


# ---------------------------------------------------------------------------
# 8. jp-j17-bone-reliquary (3x2 = 48x32, Class B)
# Dark weathered Japanese temple wooden reliquary chest draped with
# deep purple brocade cloth and brass corner fittings.
# ---------------------------------------------------------------------------
def gen_bone_reliquary() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    nv = P["navy"]
    pk = P["pink"]
    mp = P["maple"]
    yl = P["yellow"]
    st = P["straw"]
    rd = P["red"]
    sn = P["stone"]

    # Ground contact shadow
    c.rect(5, 28, 43, 30, kr[0])

    # --- TEMPLE KARABITSU RELIQUARY COFFER LID: 8PX DEEP 3/4 TOP PLANE (x=5..42, y=5..12) ---
    c.rect(5, 5, 42, 12, dw[3])
    c.box(5, 5, 42, 12, dw[0])
    c.rect(6, 6, 41, 11, dw[4])
    c.hline(6, 41, 6, wd[3])
    # Weathered wood grain & age patina streaks on exposed left/right lid top
    for gx, gy in ((9, 8), (10, 8), (12, 10), (35, 7), (36, 7), (38, 10)):
        c.px(gx, gy, wd[4])
    for wx, wy in ((8, 10), (39, 8)):
        c.px(wx, wy, sn[2])

    # Crisp overhanging lid front rim (y=12..13) + 1px shadow onto chest body (y=14)
    c.hline(6, 41, 12, wd[4])
    c.hline(5, 42, 13, dw[2])
    c.hline(5, 42, 14, dw[0])

    # --- CHEST BODY & TEMPLE TRESTLE FEET (x=6..41, y=15..28) ---
    c.rect(6, 15, 41, 25, dw[2])
    c.vline(6, 15, 28, dw[0])
    c.vline(41, 15, 28, dw[0])
    c.vline(7, 15, 25, wd[2])
    c.vline(40, 15, 25, dw[1])

    # Recessed front wood panels left & right of central brocade apron
    c.box(8, 16, 15, 23, dw[0])
    c.rect(9, 17, 14, 22, dw[3])
    c.box(32, 16, 39, 23, dw[0])
    c.rect(33, 17, 38, 22, dw[3])

    # Traditional karabitsu vertical fluted pillar legs + lower base rail (y=25..28)
    c.hline(6, 41, 25, dw[1])
    c.hline(6, 41, 26, dw[0])
    for fx1, fx2 in ((6, 10), (22, 25), (37, 41)):
        c.rect(fx1, 25, fx2, 28, dw[2])
        c.vline(fx1 + 1, 25, 27, wd[3])
        c.hline(fx1, fx2, 28, dw[0])

    # Side iron/brass pole-carrying rings mounted at x=4..5 and x=42..43 (y=18..21)
    for rx, hi_x in ((4, 4), (42, 43)):
        c.rect(rx, 18, rx + 1, 21, yl[2])
        c.px(hi_x, 18, yl[4])

    # --- DEEP PURPLE SILK BROCADE ALTAR CLOTH (UCHISHIKI) DRAPED OVER TOP & FRONT ---
    # 1. Top plane purple brocade runner (x=16..31, y=5..12)
    c.rect(16, 5, 31, 12, ik[1])
    c.vline(16, 5, 12, ik[0])
    c.vline(31, 5, 12, ik[0])
    c.rect(17, 6, 30, 11, ik[2])
    # Rich plum-purple & indigo woven silk sheen + gold-thread diamond pattern on top
    for by in range(6, 12):
        for bx in range(17, 31):
            if (bx + by) % 4 == 0:
                c.px(bx, by, pk[1])
            elif (bx - by) % 4 == 0:
                c.px(bx, by, nv[2])
    # Gold brocade border lines & central lotus/diamond crest on top plane
    c.vline(18, 6, 11, yl[3])
    c.vline(29, 6, 11, yl[3])
    c.px(23, 8, yl[5])
    c.px(24, 8, yl[4])
    c.px(23, 9, yl[4])
    c.px(24, 9, yl[5])

    # Front fold over lid lip (x=16..31, y=12..14)
    c.hline(17, 30, 12, pk[2])   # lit purple silk fold highlight!
    c.hline(16, 31, 13, ik[2])
    c.hline(16, 31, 14, ik[0])

    # 2. Pointed Ceremonial Triangular Brocade Apron Hanging Down Front (x=16..31, y=15..24)
    for dy in range(15, 24):
        inset = max(0, dy - 16)
        xL = 16 + inset
        xR = 31 - inset
        if xL <= xR:
            c.hline(xL, xR, dy, ik[2])
            c.px(xL, dy, pk[1])       # silk left edge highlight
            c.px(xR, dy, ik[0])       # silk right drop shadow
            if xL + 1 <= xR - 1 and dy < 22:
                c.px(xL + 1, dy, yl[4])  # gold trim border down triangular flap
                c.px(xR - 1, dy, yl[3])

    # Embroidered gold Sanskrit/temple floral crest & hanging gold silk tassel at tip (x=23..24)
    c.rect(23, 18, 24, 19, yl[5])
    c.px(22, 18, yl[4])
    c.px(25, 18, yl[4])
    c.vline(23, 23, 25, yl[4])        # central gold tassel hanging from point
    c.px(24, 24, yl[5])

    # --- ENGRAVED BRASS CORNER FITTINGS (KANAGU) & SEALED FRONT LOCKPLATE ---
    # Four top-plane lid brass corner brackets
    for cx1, cy1 in ((5, 5), (40, 5), (5, 10), (40, 10)):
        c.rect(cx1, cy1, cx1 + 2, cy1 + 2, yl[3])
        c.px(cx1 + 1, cy1 + 1, yl[5])
    # Lid front lip brass corner wraps & mid-straps
    for bx in (5, 6, 41, 42):
        c.vline(bx, 12, 13, yl[4])
    # Chest body upper & lower brass corner plates
    for bx1, bx2 in ((6, 8), (39, 41)):
        c.rect(bx1, 15, bx2, 17, yl[3])
        c.px(bx1 + 1, 15, yl[5])
        c.rect(bx1, 23, bx2, 25, yl[3])
        c.px(bx1 + 1, 24, yl[4])

    # Ornate tarnished brass front lockplate & crimson sealing cord peeking at top of apron (x=22..25, y=14..16)
    c.rect(22, 14, 25, 16, yl[4])
    c.px(23, 14, yl[5])
    c.px(23, 16, rd[4])
    c.px(24, 16, rd[3])

    c.save("jp-j17-bone-reliquary")


# ---------------------------------------------------------------------------
# 9. jp-j17-spirit-camera-t (2x3 = 32x48, Class A)
# Vintage tripod-mounted bellows film spirit camera standing beside a tiny
# glowing green EMF anomaly meter stand.
# ---------------------------------------------------------------------------
def gen_spirit_camera_t() -> None:
    c = PixelCanvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    st = P["steel"]
    yl = P["yellow"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    fl = P["foliage"]
    rd = P["red"]
    wh = P["white"]

    # Ground contact shadows under tripod legs & adjacent EMF meter stand
    c.ellipse_fill(12.0, 44.0, 9.0, 2.2, kr[0])
    c.ellipse_fill(25.5, 44.0, 4.2, 1.6, kr[0])

    # --- WOODEN & BRASS CAMERA TRIPOD LEGS (y=19..45) ---
    # Rear tripod leg (depth-offset higher & darker, x=11..12 -> x=12, y=20..40)
    c.line(11, 20, 12, 40, dw[1])
    c.line(12, 20, 13, 40, dw[0])
    c.px(12, 40, yl[2])               # brass spike ferrule

    # Front-left splayed wooden tripod leg (x=9,20 -> x=4,44)
    c.line(9, 20, 4, 44, wd[3])
    c.line(10, 20, 5, 44, dw[2])
    c.px(6, 32, yl[4])                # mid-leg brass extension clamp
    c.px(4, 44, yl[4])                # brass foot tip

    # Front-right splayed wooden tripod leg (x=14,20 -> x=19,44)
    c.line(13, 20, 18, 44, wd[3])
    c.line(14, 20, 19, 44, dw[2])
    c.px(16, 32, yl[3])
    c.px(19, 44, yl[4])

    # Machined brass pan-tilt tripod head & wooden flatbed rail (x=8..17, y=18..20)
    c.rect(9, 19, 14, 20, yl[3])
    c.px(10, 19, yl[5])
    c.hline(7, 18, 18, wd[4])         # projecting camera wooden bed track

    # --- VINTAGE BELLOWS SPIRIT CAMERA (SHAEIKI / FATAL-FRAME STYLE, x=3..19, y=3..18) ---
    # Draped dark purple-black cloth focusing hood hanging off rear-left (x=4..6, y=9..17)
    c.rect(4, 10, 6, 16, ik[1])
    c.vline(4, 11, 16, ik[2])
    c.vline(6, 10, 17, ik[0])
    c.px(5, 17, ik[1])

    # Mahogany Rear Film-Plate Box (x=6..14, y=6..17) with 4px 3/4 Top Plane (y=6..9)
    c.rect(6, 6, 14, 9, wd[3])
    c.box(6, 6, 14, 9, dw[0])
    c.rect(7, 7, 13, 8, wd[4])
    c.hline(8, 12, 6, yl[4])          # top brass carry handle & spirit bubble
    c.hline(7, 13, 9, cd[4])          # front top bevel highlight
    # Rear mahogany box body & brass corner brackets (y=10..17)
    c.rect(6, 10, 14, 17, dw[3])
    c.box(6, 10, 14, 17, dw[0])
    c.px(7, 10, yl[4])
    c.px(7, 17, yl[3])

    # Vintage Round Chrome Magnesium-Flash Dish mounted top-left (x=3..7, y=3..8)
    c.ellipse_fill(5.0, 5.5, 2.3, 2.3, st[4])
    c.ellipse_fill(5.0, 5.5, 1.3, 1.3, st[6])
    c.px(5, 5, wh[6])                 # flash bulb center
    c.px(6, 8, yl[3])                 # brass flash bracket stem

    # Accordion Black-Leather Pleated Bellows Extending Forward-Right in 3/4 (x=10..17, y=9..17)
    for bx in range(10, 17):
        pleat_hi = kr[3] if bx % 2 == 0 else kr[1]
        pleat_top = kr[4] if bx % 2 == 0 else kr[2]
        c.px(bx, 9, pleat_top)        # 3/4 top pleated ridge!
        c.vline(bx, 10, 16, pleat_hi)
        c.px(bx, 17, kr[0])

    # Front Mahogany & Brass Lens Standard + Glowing Cyan Spirit-Sensing Glass Lens (x=13..19, y=10..17)
    c.rect(14, 10, 19, 17, dw[2])
    c.hline(14, 19, 10, wd[4])
    c.box(14, 10, 19, 17, dw[0])
    # Gleaming brass objective lens barrel (x=15..19, y=11..16)
    c.rect(15, 11, 19, 16, yl[3])
    c.hline(15, 18, 11, yl[5])
    c.vline(15, 11, 15, yl[4])
    # Deep spectral cyan-blue coated glass lens interior!
    c.rect(16, 12, 18, 15, gl[2])
    c.px(16, 12, gl[6])               # sharp white-cyan lens reflection
    c.px(17, 13, tl[4])
    c.px(18, 15, gl[4])

    # --- TINY GLOWING GREEN EMF ANOMALY METER STAND BESIDE CAMERA (x=22..29, y=19..44) ---
    # Weighted 3/4 round steel mini-stand base (x=22..29, y=42..44)
    c.ellipse_fill(25.5, 43.0, 3.6, 1.3, st[2])
    c.hline(23, 28, 42, st[4])
    # Telescoping dark chrome stand rod (x=25..26, y=32..42)
    c.vline(25, 32, 42, st[4])
    c.vline(26, 32, 42, st[1])
    c.px(25, 37, st[6])               # locking collar

    # Whip sensor antenna rising from top-right of EMF meter (x=28, y=18..23)
    c.vline(28, 19, 23, st[4])
    c.px(28, 18, rd[4])               # tiny red antenna tip cap

    # Compact Boxy EMF Anomaly Detector Housing (x=22..29, y=23..32)
    # 3px 3/4 top cap (y=23..25)
    c.rect(22, 23, 29, 25, st[3])
    c.hline(23, 28, 23, st[4])
    c.hline(23, 28, 25, st[5])
    # Front meter face (y=26..32)
    c.rect(22, 26, 29, 32, kr[2])
    c.box(22, 23, 29, 32, kr[0])
    # Glowing Eerie Green EMF Waveform Screen & Spiking Anomaly LED Bar!
    c.rect(23, 26, 28, 29, gr[0])
    c.px(23, 28, gr[4])
    c.px(24, 27, gr[5])
    c.px(25, 28, gr[4])
    c.px(26, 26, fl[6])               # bright lime-green anomaly spike!
    c.px(27, 27, gr[5])
    c.px(28, 27, rd[4])               # red overload LED warning dot!
    # Meter range dial & green status LED at bottom (y=30..31)
    c.px(24, 30, gr[5])
    c.rect(26, 30, 27, 31, st[4])

    c.save("jp-j17-spirit-camera-t")


# ---------------------------------------------------------------------------
# 10. jp-j17-scattered-ofuda (3x2 = 48x32, Class C)
# Walkable ground decal of torn yellow-and-red Japanese exorcism paper
# talismans scattered across dusty boards.
# ---------------------------------------------------------------------------
def gen_scattered_ofuda() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    sn = P["stone"]
    kr = P["kuro"]
    ik = P["ink"]
    yl = P["yellow"]
    rd = P["red"]
    cr = P["cream"]
    cw = P["coolwhite"]
    wh = P["white"]

    # --- LOW-CONTRAST DUSTY DARK-WOOD FLOORBOARD PATCH (Walkable Class C Decal) ---
    # Ragged tapered plank silhouette so it blends seamlessly onto wooden indoor floors
    plank_rows = [
        (4, 7, 8, 40),
        (8, 11, 5, 43),
        (12, 15, 3, 44),
        (16, 19, 4, 44),
        (20, 23, 5, 42),
        (24, 27, 9, 39),
    ]
    for idx, (y1, y2, x1, x2) in enumerate(plank_rows):
        base = dw[2] if idx % 2 == 0 else dw[3]
        grain = dw[3] if idx % 2 == 0 else wd[2]
        c.rect(x1, y1, x2, y2, base)
        c.hline(x1, x2, y2, dw[1])    # subtle low-contrast plank seam
        for gx in range(x1 + 3, x2 - 2, 6):
            c.px(gx, y1 + 1, grain)
            c.px(gx + 1, y1 + 2, dw[2])
        # Staggered vertical plank end joint
        jx = 14 + (idx * 11) % 22
        if x1 + 3 < jx < x2 - 3:
            c.vline(jx, y1, y2, dw[1])
        # Tapered end pixels
        c.px(x1, y1, dw[1])
        c.px(x2, y1, dw[1])

    # Subtle dusty grey motes & a dark scorch mark where a seal burned through!
    for dx, dy in ((11, 6), (12, 6), (35, 9), (28, 25), (16, 24), (39, 18)):
        c.px(dx, dy, sn[2])
    c.ellipse_fill(23.5, 16.0, 4.2, 2.2, dw[0])
    c.ellipse_fill(23.5, 16.0, 2.4, 1.2, kr[0])

    # --- SCATTERED & TORN YELLOW-AND-RED EXORCISM OFUDA TALISMANS ---

    # 1. Upper-Left Horizontal Yellow Ofuda with Vermilion Seal & Jagged Torn Right Edge (x=9..17, y=8..11)
    c.rect(9, 8, 16, 10, yl[4])
    c.hline(9, 15, 8, yl[5])
    c.hline(9, 16, 11, dw[0])         # thin contact shadow on board
    c.px(10, 9, rd[4])                # red vermilion top stamp
    c.px(12, 9, rd[3])
    c.px(14, 9, rd[4])
    c.px(13, 10, kr[1])               # brush ink stroke
    c.px(16, 8, dw[2])                # jagged tear notch
    c.px(16, 10, yl[2])

    # 2. Center Severed-in-Half Cursed Ofuda Pair Lying Across the Scorch Mark!
    # Left burned half (x=18..22, y=14..17)
    c.rect(18, 14, 21, 16, yl[4])
    c.hline(18, 20, 14, yl[5])
    c.px(19, 15, rd[4])
    c.px(20, 15, rd[3])
    c.vline(22, 14, 16, dw[1])        # charred black-brown tear edge!
    c.px(21, 16, rd[1])
    # Right severed half shifted diagonally (x=25..29, y=15..18)
    c.rect(25, 15, 29, 17, yl[4])
    c.vline(25, 15, 17, dw[1])        # matching charred tear edge!
    c.hline(26, 29, 15, yl[5])
    c.px(27, 16, rd[4])
    c.px(28, 16, kr[1])
    c.hline(25, 29, 18, dw[0])

    # 3. Upper-Right Diagonal / Angled Crimson-Backed Special Sealing Talisman (x=30..36, y=6..11)
    c.line(30, 8, 35, 6, rd[4])
    c.line(30, 9, 36, 7, rd[3])
    c.line(31, 10, 36, 8, rd[3])
    c.px(32, 8, yl[5])                # gold/yellow brush glyph on red ofuda
    c.px(34, 7, yl[4])

    # 4. Mid-Right Vertical Yellow Ofuda Overlapping a Cream Talisman (x=34..40, y=13..21)
    # Underlying cream/white ofuda angled horizontally (x=32..39, y=17..19)
    c.rect(32, 17, 39, 19, cr[4])
    c.hline(32, 38, 17, cr[5])
    c.px(33, 18, rd[3])
    c.px(38, 18, rd[3])
    # Overlapping vertical yellow ofuda (x=35..37, y=13..20)
    c.rect(35, 13, 37, 20, yl[4])
    c.vline(35, 13, 19, yl[5])
    c.vline(38, 14, 20, dw[0])        # 1px paper overlap shadow
    c.px(36, 14, rd[4])               # vermilion crest
    c.px(36, 16, rd[3])
    c.px(36, 18, kr[1])
    c.px(37, 20, dw[3])               # torn bottom corner

    # 5. Lower-Left Vertical Yellow Ofuda + Torn Corner Scrap (x=11..19, y=18..25)
    c.rect(12, 18, 14, 24, yl[4])
    c.vline(12, 18, 23, yl[5])
    c.px(13, 19, rd[4])
    c.px(13, 21, rd[3])
    c.px(13, 23, rd[4])
    # Tiny torn yellow fragment nearby (x=17..19, y=22..23)
    c.rect(17, 22, 19, 23, yl[3])
    c.px(18, 22, rd[3])

    # 6. Lower-Center White Shide Zigzag Paper Lightning Strip & Red Thread (x=23..31, y=21..25)
    c.rect(23, 22, 25, 23, wh[5])
    c.rect(25, 23, 27, 24, cw[4])
    c.rect(27, 21, 29, 22, wh[5])
    c.line(21, 24, 24, 21, rd[3])     # snapped crimson binding cord

    c.save("jp-j17-scattered-ofuda")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-occult-bookshf", 4, 3, "A"),
    ("jp-j17-mystery-pinbd", 4, 2, "A"),
    ("jp-j17-curio-glass-cab", 3, 3, "A"),
    ("jp-j17-vhs-cursed-shf", 3, 2, "B"),
    ("jp-j17-ritual-brazier", 2, 2, "B"),
    ("jp-j17-amulet-worktbl", 4, 2, "B"),
    ("jp-j17-caged-spirit-jr", 2, 3, "A"),
    ("jp-j17-bone-reliquary", 3, 2, "B"),
    ("jp-j17-spirit-camera-t", 2, 3, "A"),
    ("jp-j17-scattered-ofuda", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 320
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J17 Japanese Horror & Occult - Batch j17_b07 Exorcism, Occult Bookstore, Antiques & Investigation Board (4x QA + 1x | fable-city.json)",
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
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (256 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j17-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_occult_bookshf()
    gen_mystery_pinbd()
    gen_curio_glass_cab()
    gen_vhs_cursed_shf()
    gen_ritual_brazier()
    gen_amulet_worktbl()
    gen_caged_spirit_jr()
    gen_bone_reliquary()
    gen_spirit_camera_t()
    gen_scattered_ofuda()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
