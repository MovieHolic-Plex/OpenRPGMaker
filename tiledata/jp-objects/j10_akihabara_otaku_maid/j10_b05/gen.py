#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Akihabara, Otaku, Game Shop, Gacha & Maid Cafe — Batch j10_b05
(만화방·동인지 서점·애니굿즈샵 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned tables, booths, racks & displays!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
"""

from __future__ import annotations

import json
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
        y_max = int(cy + ry + 2)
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


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_book_cover(
    c: Canvas,
    x1: int,
    y1: int,
    w: int,
    h: int,
    ramp: list[RGBA],
    accent: RGBA,
    obi: RGBA | None = None,
) -> None:
    """Draws a crisp miniature face-out manga/light-novel book cover with top page thickness."""
    wh = P["white"]
    x2 = x1 + w - 1
    y2 = y1 + h - 1
    # 1px white top page block edge for 3/4 thickness
    c.hline(x1, x2, y1, wh[5])
    c.set(x2, y1, wh[3])
    # Main front cover
    c.fill_rect(x1, y1 + 1, x2, y2, ramp[3])
    c.vline(x1, y1 + 1, y2, ramp[4])  # left spine highlight
    c.vline(x2, y1 + 1, y2, ramp[1])  # right edge shade
    # Header title bar & center emblem
    if w >= 5 and h >= 6:
        c.hline(x1 + 1, x2 - 1, y1 + 2, wh[6])
        c.fill_rect(x1 + 1, y1 + 4, x2 - 1, y2 - 1, ramp[2])
        c.set(x1 + 2, y1 + 4, accent)
        c.set(x1 + 3, y1 + 5, accent)
        c.set(x1 + 2, y1 + 5, wh[6])
    if obi is not None and h >= 6:
        c.hline(x1, x2, y2 - 1, obi)
        c.set(x1 + 1, y2 - 1, wh[6])


def _draw_pop_tag(c: Canvas, x: int, y: int, w: int = 5) -> None:
    """Draws an iconic Akiba bookstore bright-yellow POP tag with red accent."""
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    c.fill_rect(x, y, x + w - 1, y + 2, yl[5])
    c.hline(x, x + w - 1, y + 2, yl[3])
    c.set(x + 1, y + 1, rd[3])
    if w >= 5:
        c.set(x + 2, y + 1, rd[3])
        c.set(x + 3, y + 1, wh[6])


# ==============================================================================
# 1. jp-j10-manga-store-rack (64x48, 4x3, Class A)
# Tall Akiba manga shop display shelving lined with colorful anime book covers,
# yellow POP tags and stacked volumes.
# ==============================================================================
def gen_manga_store_rack() -> None:
    c = Canvas(64, 48)
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    pk = P["pink"]
    gr = P["green"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    cd = P["cedar"]
    kr = P["kuro"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow under wide bookstore gondola (x=2..61, y=43..46)
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Class A Deep 3/4 Gondola Canopy Top Plane (x=3..60, y=2..9, 8px total)
    _draw_top_plane(c, 3, 2, 60, 9, nv[0], nv[2], nv[3], bl[3], bl[4], nv[1])
    # Top canopy recessed yellow/white Akiba signage trim inlay
    c.stroke_rect(6, 3, 57, 6, yl[4])
    c.hline(7, 56, 4, bl[5])

    # 3. Bold Akiba Bookstore Header Sign Fascia (x=3..60, y=10..14)
    c.fill_rect(3, 10, 60, 14, yl[4])
    c.stroke_rect(3, 10, 60, 14, nv[0])
    c.hline(4, 59, 11, yl[5])
    # Left crimson "NEW / 新刊" badge block
    c.fill_rect(5, 11, 16, 13, rd[3])
    c.hline(6, 8, 12, wh[6])
    c.hline(10, 12, 12, wh[6])
    c.set(14, 12, yl[5])
    # Center navy pixel title bars & right blue "COMIC" pill
    for bx in (20, 25, 31, 36):
        c.fill_rect(bx, 11, bx + 3, 13, nv[1])
        c.set(bx + 1, 12, nv[4])
    c.fill_rect(45, 11, 58, 13, bl[3])
    c.hline(47, 56, 12, wh[6])
    c.set(51, 12, bl[3])

    # 4. Main Shelving Frame & Side Uprights (x=3..60, y=15..34)
    c.fill_rect(3, 15, 60, 34, ink[0])
    # Outer vertical steel/navy uprights & center divider post
    for ux in (3, 4, 31, 32, 59, 60):
        col = nv[0] if ux in (3, 60) else (nv[3] if ux in (4, 31) else nv[2])
        c.vline(ux, 15, 34, col)

    # --- Tier 1 (y=15..23): Face-Out Featured Manga & Light Novel Covers ---
    # Back LED light strip glow under header
    c.hline(5, 30, 15, cr[5])
    c.hline(33, 58, 15, cr[5])
    # Left bay: 4 face-out covers (x=6, 12, 18, 24)
    _draw_book_cover(c, 6, 16, 5, 7, rd, yl[5], obi=yl[4])
    _draw_book_cover(c, 12, 16, 5, 7, tl, wh[6], obi=pk[4])
    _draw_book_cover(c, 18, 16, 5, 7, bl, yl[4], obi=wh[5])
    _draw_book_cover(c, 24, 16, 5, 7, pk, yl[5], obi=yl[4])
    # Right bay: 4 face-out covers (x=34, 40, 46, 52)
    _draw_book_cover(c, 34, 16, 5, 7, or_, wh[6], obi=rd[3])
    _draw_book_cover(c, 40, 16, 5, 7, gr, yl[5], obi=wh[5])
    _draw_book_cover(c, 46, 16, 5, 7, nv, tl[5], obi=yl[4])
    _draw_book_cover(c, 52, 16, 5, 7, rd, wh[6], obi=tl[4])

    # Shelf Ledge 1 (y=23..24) + Protruding Yellow POP Tags
    c.hline(4, 59, 23, cd[5])
    c.hline(4, 59, 24, cd[2])
    _draw_pop_tag(c, 10, 22, 5)
    _draw_pop_tag(c, 23, 22, 5)
    _draw_pop_tag(c, 39, 22, 5)
    _draw_pop_tag(c, 51, 22, 5)

    # --- Tier 2 (y=25..33): Dense Numbered Manga Spines + Face-Out Special Editions ---
    # Left bay: Dense multi-volume color-coded tankobon spine sets (x=6..23) + 1 face-out box (x=25..29)
    spine_sets_l = [
        (6, 9, rd),
        (10, 14, bl),
        (15, 18, yl),
        (19, 23, tl),
    ]
    for sx1, sx2, sramp in spine_sets_l:
        for sx in range(sx1, sx2 + 1):
            c.set(sx, 26, wh[5])  # top page edge
            scol = sramp[4] if (sx - sx1) % 2 == 0 else sramp[3]
            c.vline(sx, 27, 32, scol)
            c.set(sx, 28, wh[6])  # volume number label dot on spine
            c.set(sx, 31, sramp[2])
    _draw_book_cover(c, 25, 26, 5, 7, or_, yl[5], obi=wh[6])

    # Right bay: 1 face-out cover (x=34..38) + dense colorful manga spines (x=40..57)
    _draw_book_cover(c, 34, 26, 5, 7, pk, tl[5], obi=yl[4])
    spine_sets_r = [
        (40, 44, gr),
        (45, 48, pk),
        (49, 53, nv),
        (54, 57, or_),
    ]
    for sx1, sx2, sramp in spine_sets_r:
        for sx in range(sx1, sx2 + 1):
            c.set(sx, 26, wh[5])
            scol = sramp[4] if (sx - sx1) % 2 == 0 else sramp[3]
            c.vline(sx, 27, 32, scol)
            c.set(sx, 28, yl[5])
            c.set(sx, 31, sramp[2])

    # Shelf Ledge 2 (y=33..34) + POP recommendation cards
    c.hline(4, 59, 33, cd[5])
    c.hline(4, 59, 34, cd[2])
    _draw_pop_tag(c, 16, 32, 5)
    _draw_pop_tag(c, 44, 32, 5)

    # 5. Stepped-Out Lower Hirazumi (Flat-Stack) Platform Base (x=2..61, y=35..44)
    # 5px 3/4 platform surface (y=35..39) stepping 1px forward
    _draw_top_plane(c, 2, 35, 61, 40, nv[0], cd[3], cd[4], cd[5], cd[6], nv[1])

    # Flat-stacked new-release manga piles resting on lower platform (y=34..39)
    stacks = [
        (5, 11, rd, yl[4]),
        (13, 19, bl, wh[6]),
        (21, 27, gr, yl[5]),
        (29, 35, pk, tl[4]),
        (37, 43, or_, wh[6]),
        (45, 51, tl, yl[4]),
        (53, 58, yl, rd[3]),
    ]
    for bx1, bx2, bramp, bacc in stacks:
        # Top cover of flat stack (y=34..36)
        c.fill_rect(bx1, 34, bx2, 36, bramp[3])
        c.hline(bx1, bx2, 34, bramp[4])
        c.set(bx1 + 1, 35, wh[6])
        c.set(bx1 + 2, 35, bacc)
        # 2px thick white paper block front edge (y=37..38) + shadow line
        c.hline(bx1, bx2, 37, wh[6])
        c.hline(bx1, bx2, 38, cr[4])
        c.vline(bx2, 35, 38, bramp[1])

    # Gondola Base Plinth & Yellow Promo Strip (x=2..61, y=41..44)
    c.fill_rect(2, 41, 61, 44, nv[2])
    c.stroke_rect(2, 41, 61, 44, nv[0])
    c.hline(4, 59, 42, yl[4])
    for dx in range(10, 56, 12):
        c.hline(dx, dx + 3, 42, rd[3])
    c.hline(3, 60, 43, kr[1])

    c.save("jp-j10-manga-store-rack")


# ==============================================================================
# 2. jp-j10-doujin-table-disp (64x32, 4x2, Class B)
# Long white-clothed doujinshi bookstore display table arranged with upright
# illustrated zines, price cards and stack dividers. NO people.
# ==============================================================================
def gen_doujin_table_disp() -> None:
    c = Canvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    rd = P["red"]
    pk = P["pink"]
    tl = P["teal"]
    gr = P["green"]
    or_ = P["orange"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]
    cr = P["cream"]

    # 1. Ground contact shadow under long display table (x=2..61, y=27..30)
    c.shadow_rect(2, 27, 61, 30, pv[0], pv[1])

    # Dark folding metal table legs peeking slightly under tablecloth hem (y=27..29)
    for lx in (6, 20, 43, 57):
        c.fill_rect(lx, 27, lx + 1, 29, kr[1])
        c.set(lx, 28, kr[3])

    # 2. White Pleated Tablecloth Front Skirt (x=3..60, y=18..27)
    for y in range(18, 28):
        for x in range(3, 61):
            if x in (3, 60) or y == 27:
                c.set(x, y, cw[0])
            else:
                pleat = (x - 4) % 6
                if pleat == 0:
                    col = cw[2]
                elif pleat == 1:
                    col = wh[6] if x < 42 else wh[5]
                elif pleat in (2, 3):
                    col = wh[5] if x < 44 else cw[4]
                else:
                    col = cw[3]
                if y == 18:
                    col = cw[2]  # soft shadow right under tabletop lip
                c.set(x, y, col)

    # Pinned Akiba Doujinshi Circle / Section Banner on Front Tablecloth (x=19..44, y=20..25)
    c.fill_rect(19, 20, 44, 25, bl[2])
    c.stroke_rect(19, 20, 44, 25, nv[0])
    c.hline(20, 43, 21, bl[4])
    # Red "新刊 / NEW" corner flag on left of cloth sign
    c.fill_rect(20, 21, 25, 24, rd[3])
    c.hline(21, 24, 22, yl[5])
    c.set(22, 23, wh[6])
    # Crisp white/yellow pixel lettering blocks on blue banner
    for tx in (28, 32, 36, 40):
        c.hline(tx, tx + 2, 22, wh[6])
        c.hline(tx, tx + 1, 23, yl[4])

    # 3. Deep 3/4 White-Clothed Tabletop Surface (x=3..60, y=8..17, 10px total!)
    _draw_top_plane(c, 3, 8, 60, 17, cw[0], cw[3], cw[4], wh[5], wh[6], cw[1])
    # Blue table runner mat strip across middle of white cloth for crisp visual contrast
    c.fill_rect(5, 10, 58, 14, bl[5])
    c.hline(5, 58, 10, bl[3])

    # 4. Five Compartments of Doujinshi Zines: Upright Sample Easels + Flat Stacks + Acrylic Dividers
    # Clear cyan-tinted acrylic L-dividers separating the 5 zine slots
    for dx in (15, 26, 37, 48):
        c.vline(dx, 6, 15, gl[5])
        c.set(dx, 6, wh[6])
        c.set(dx + 1, 14, cw[2])

    slots = [
        (6, pk, yl[5], rd[3]),     # Slot 1: Pastel pink romance zine
        (17, bl, tl[5], yl[4]),    # Slot 2: Azure mecha/sci-fi zine
        (28, gr, yl[5], wh[6]),    # Slot 3: Fantasy adventure zine
        (39, rd, yl[5], yl[4]),    # Slot 4: Action crimson zine
        (50, tl, pk[5], wh[6]),    # Slot 5: Idol cyan zine
    ]

    for sx, sramp, sacc, tag_acc in slots:
        # (A) Back row: Upright sample zine on wire easel stand (x=sx..sx+5, y=2..9, Class B slim 1px top!)
        # Dark wire stand back support tip
        c.set(sx + 2, 1, kr[2])
        c.set(sx + 3, 1, kr[2])
        _draw_book_cover(c, sx, 2, 6, 8, sramp, sacc, obi=wh[6])
        # Tiny wire front lip prongs at y=9
        c.set(sx + 1, 9, kr[1])
        c.set(sx + 4, 9, kr[1])

        # Upright yellow price card ("500円") clipped right beside the easel (x=sx+6..sx+7, y=5..8)
        c.fill_rect(sx + 6, 5, sx + 7, 8, yl[5])
        c.hline(sx + 6, sx + 7, 8, yl[3])
        c.set(sx + 6, 6, tag_acc)

        # (B) Front row: Flat-stacked B5 zine booklets on tabletop (x=sx..sx+6, y=11..15)
        c.fill_rect(sx, 11, sx + 6, 13, sramp[3])
        c.hline(sx, sx + 6, 11, sramp[4])
        c.set(sx + 1, 12, wh[6])
        c.set(sx + 3, 12, sacc)
        # Crisp white paper stack edge at front (y=14..15)
        c.hline(sx, sx + 6, 14, wh[6])
        c.hline(sx, sx + 6, 15, cr[4])

    c.save("jp-j10-doujin-table-disp")


# ==============================================================================
# 3. jp-j10-acrylic-stand-rk (48x48, 3x3, Class A)
# Illuminated pegboard anime goods display rack hung with rows of colorful
# character acrylic stands, badges and clear files.
# ==============================================================================
def gen_acrylic_stand_rk() -> None:
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    or_ = P["orange"]
    gl = P["glass"]
    st = P["steel"]
    pv = P["pavement"]

    # 1. Ground contact shadow (x=3..44, y=43..46)
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Class A Illuminated Goods Rack Top Canopy (x=4..43, y=2..9, 8px total)
    _draw_top_plane(c, 4, 2, 43, 9, nv[0], cw[3], cw[4], wh[5], wh[6], nv[1])
    # Cyan/blue top accent frame
    c.stroke_rect(7, 3, 40, 6, bl[4])
    c.hline(8, 39, 4, tl[5])

    # 3. Backlit Header Sign Strip (x=4..43, y=10..13)
    c.fill_rect(4, 10, 43, 13, bl[3])
    c.stroke_rect(4, 10, 43, 13, nv[0])
    c.hline(5, 42, 11, tl[4])
    # Colorful goods category icon pills ("ACRYLIC / BADGE / FILE")
    c.fill_rect(6, 11, 13, 12, yl[5])
    c.set(8, 11, rd[3])
    c.fill_rect(16, 11, 31, 12, wh[6])
    for gx in range(18, 30, 3):
        c.set(gx, 11, bl[3])
        c.set(gx + 1, 12, pk[3])
    c.fill_rect(34, 11, 41, 12, pk[4])
    c.set(37, 11, wh[6])

    # 4. Illuminated Pegboard Main Frame & Recessed Wall (x=4..43, y=14..37)
    c.fill_rect(4, 14, 43, 37, cw[4])
    c.stroke_rect(4, 14, 43, 37, nv[0])
    # White side vertical pillars + glowing cyan inner LED edge strips
    c.vline(5, 14, 37, wh[6])
    c.vline(6, 14, 37, gl[6])
    c.vline(41, 14, 37, gl[5])
    c.vline(42, 14, 37, cw[3])

    # Pegboard subtle peg-hole grid texture (x=7..40, y=15..36)
    c.fill_rect(7, 14, 40, 37, wh[5])
    for py in range(15, 37, 3):
        for px in range(8, 40, 3):
            c.set(px, py, cw[2])

    # --- Row 1 (y=15..22): 4 Hung Blister-Packed Character Acrylic Stands ---
    stand_specs = [
        (8, pk, yl[5]),
        (16, bl, tl[5]),
        (24, yl, rd[3]),
        (32, gr, yl[5]),
    ]
    for sx, sramp, sacc in stand_specs:
        # Peg hook + colored header hang-tab (x=sx..sx+6, y=15..16)
        c.hline(sx + 1, sx + 5, 15, sramp[3])
        c.set(sx + 3, 15, st[2])  # metal peg hook tip
        # Clear acrylic blister backing card (x=sx..sx+6, y=16..22)
        c.fill_rect(sx, 16, sx + 6, 22, gl[6])
        c.stroke_rect(sx, 16, sx + 6, 22, gl[4])
        # Die-cut clear-edged acrylic standee silhouette + circular base plate inside!
        c.vline(sx + 3, 17, 20, sramp[3])
        c.vline(sx + 2, 18, 20, sramp[4])
        c.set(sx + 3, 17, sacc)
        c.set(sx + 4, 19, sramp[2])
        # Acrylic pedestal disc at bottom of blister
        c.hline(sx + 1, sx + 5, 21, sramp[4])
        c.set(sx + 1, 17, wh[6])  # clear plastic gleam

    # Thin chrome shelf wire / peg divider shadow at y=23
    c.hline(7, 40, 23, cw[2])

    # --- Row 2 (y=24..29): 5 Shiny Foil Tin Can Badges (캔배지) in Clear Packs ---
    badge_specs = [
        (8, rd, yl[5]),
        (14, tl, wh[6]),
        (21, yl, rd[3]),
        (28, pk, wh[6]),
        (34, bl, yl[5]),
    ]
    for bx, bramp, bacc in badge_specs:
        # Backing square card (5x5)
        c.fill_rect(bx, 24, bx + 4, 29, cw[5])
        c.set(bx + 2, 24, st[2])  # peg hook
        # Round 5x5 metallic foil pin badge (y=25..29)
        c.hline(bx + 1, bx + 3, 25, bramp[4])
        c.fill_rect(bx, 26, bx + 4, 28, bramp[3])
        c.hline(bx + 1, bx + 3, 29, bramp[1])
        # Diagonal holographic foil sparkle & emblem dot
        c.set(bx + 1, 26, wh[6])
        c.set(bx + 2, 27, bacc)
        c.set(bx + 3, 28, bramp[4])

    # --- Row 3 (y=31..37): 4 Glossy Illustrated A4 Clear Files behind Acrylic Retainer ---
    file_specs = [
        (8, bl, yl[5]),
        (16, or_, wh[6]),
        (24, pk, tl[5]),
        (32, tl, yl[4]),
    ]
    for fx, framp, facc in file_specs:
        c.fill_rect(fx, 31, fx + 6, 37, framp[3])
        c.stroke_rect(fx, 31, fx + 6, 37, framp[1])
        c.hline(fx + 1, fx + 5, 32, framp[4])
        # Diagonal glossy polypropylene sheen + tiny yellow price sticker
        c.set(fx + 1, 32, wh[6])
        c.set(fx + 2, 33, wh[6])
        c.set(fx + 3, 34, facc)
        c.set(fx + 4, 35, facc)
        c.set(fx + 5, 36, yl[5])
    # Clear acrylic front retainer bar across clear files (y=35)
    for rx in range(7, 41):
        if rx % 2 == 0:
            c.set(rx, 36, gl[6])

    # 5. Stepped-Out Lower Stock Cabinet Base (x=3..44, y=38..44)
    _draw_top_plane(c, 3, 38, 44, 41, nv[0], cw[3], cw[4], wh[5], wh[6], nv[1])
    c.fill_rect(3, 41, 44, 44, bl[3])
    c.stroke_rect(3, 41, 44, 44, nv[0])
    # Twin white storage drawer fronts with silver pulls
    c.fill_rect(6, 42, 22, 43, wh[5])
    c.hline(12, 16, 42, st[3])
    c.fill_rect(25, 42, 41, 43, wh[5])
    c.hline(31, 35, 42, st[3])

    c.save("jp-j10-acrylic-stand-rk")


# ==============================================================================
# 4. jp-j10-dakimakura-rack (48x48, 3x3, Class A)
# Tall shop display frame hanging three colorful vertical anime art tapestries
# and rolled poster tubes below.
# ==============================================================================
def gen_dakimakura_rack() -> None:
    c = Canvas(48, 48)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    cd = P["cedar"]
    pv = P["pavement"]
    gl = P["glass"]

    # 1. Ground contact shadow (x=3..44, y=43..46)
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Class A Dark Steel Display Frame Canopy & Spotlight Hood (x=4..43, y=2..8, 7px total)
    _draw_top_plane(c, 4, 2, 43, 8, kr[0], kr[2], kr[3], kr[4], st[5], kr[1])
    # Three clip-on gallery spotlights mounted along front canopy edge
    for lx in (11, 23, 35):
        c.fill_rect(lx, 6, lx + 2, 8, st[5])
        c.set(lx + 1, 8, yl[5])

    # 3. Display Backdrop & Side Steel Frame Uprights (x=4..43, y=9..31)
    c.fill_rect(4, 9, 43, 31, kr[2])
    c.vline(4, 9, 31, kr[0])
    c.vline(5, 9, 31, st[4])
    c.vline(42, 9, 31, st[3])
    c.vline(43, 9, 31, kr[0])
    # Horizontal chrome hanging rail across top (y=9)
    c.hline(6, 41, 9, st[5])

    # --- Three Vertical Hanging B2 Anime Art Tapestries (y=10..30) ---
    # Tapestry 1 (Left, x=7..16): Pastel Sakura & Winged Star Crest Tapestry
    c.set(11, 9, wh[6])  # hanging cord hook
    c.set(12, 9, wh[6])
    c.hline(7, 16, 10, wh[6])  # top white plastic tapestry pipe
    c.fill_rect(7, 11, 16, 29, pk[4])
    c.vline(7, 11, 29, pk[5])
    c.vline(16, 11, 29, pk[2])
    # Upper cream sky & golden star-wing emblem
    c.fill_rect(8, 12, 15, 17, cr[6])
    c.hline(9, 14, 15, yl[4])
    c.vline(11, 13, 17, yl[5])
    c.vline(12, 13, 17, yl[4])
    c.set(9, 14, wh[6])
    c.set(14, 14, wh[6])
    # Falling sakura blossom petals & bottom title logo strip
    for px, py in ((9, 20), (13, 19), (11, 23), (14, 24), (8, 25)):
        c.set(px, py, wh[6])
        c.set(px + 1, py, pk[5])
    c.fill_rect(8, 27, 15, 28, rd[3])
    c.hline(9, 14, 27, wh[6])
    c.hline(7, 16, 30, wh[5])  # bottom weight pipe

    # Tapestry 2 (Center, x=19..28): Azure Mecha / Astral Crystal Sword Key Visual
    c.set(23, 9, wh[6])
    c.set(24, 9, wh[6])
    c.hline(19, 28, 10, kr[1])  # black plastic tapestry pipe
    c.fill_rect(19, 11, 28, 29, nv[2])
    c.vline(19, 11, 29, bl[4])
    c.vline(28, 11, 29, nv[0])
    # Glowing full moon halo & diagonal cyan crystal blade motif
    c.fill_ellipse(23.5, 16.0, 3.2, 3.0, bl[4])
    c.fill_ellipse(23.5, 16.0, 2.1, 2.0, yl[5])
    c.line(21, 24, 26, 13, tl[5])
    c.line(22, 24, 26, 14, wh[6])
    c.hline(21, 24, 22, yl[4])  # sword crossguard
    # Crisp cyan/white title block at bottom
    c.fill_rect(20, 26, 27, 28, bl[3])
    c.hline(21, 26, 27, wh[6])
    c.hline(19, 28, 30, kr[1])  # bottom weight pipe

    # Tapestry 3 (Right, x=31..40): Crimson & Gold Dragon-Sun Festival Visual + SAMPLE tag
    c.set(35, 9, wh[6])
    c.set(36, 9, wh[6])
    c.hline(31, 40, 10, wh[6])
    c.fill_rect(31, 11, 40, 29, rd[2])
    c.vline(31, 11, 29, rd[4])
    c.vline(40, 11, 29, rd[0])
    # Warm orange/gold sun disk & stylized flame spiral
    c.fill_rect(32, 12, 39, 20, or_[3])
    c.fill_ellipse(35.5, 16.0, 2.6, 2.6, yl[5])
    c.set(35, 15, wh[6])
    c.line(32, 24, 38, 19, yl[4])
    c.line(33, 25, 39, 21, or_[5])
    # Yellow "見本 / SAMPLE" corner sticker tag at bottom-right
    c.fill_rect(35, 26, 39, 28, yl[5])
    c.set(36, 27, rd[3])
    c.set(38, 27, rd[3])
    c.hline(31, 40, 30, wh[5])

    # 4. Lower Rolled B2 Poster Tube Bin (x=3..44, y=32..44)
    # Bin 3/4 rectangular open rim (x=3..44, y=32..36)
    c.fill_rect(3, 32, 44, 36, kr[1])
    c.hline(3, 44, 32, st[4])
    c.vline(3, 32, 44, kr[0])
    c.vline(44, 32, 44, kr[0])

    # Packed Upright Rolled Poster Tubes & Kraft Cardboard Cylinders Sticking Out (y=30..36)
    # Each tube is 3-4px wide with a crisp 3/4 circular/oval cap or rolled paper spiral top!
    tubes = [
        (5, 31, rd[4], rd[3], wh[6]),      # Red-capped plastic tube
        (9, 30, cd[5], cd[4], cr[6]),      # Kraft cardboard poster tube
        (13, 32, bl[5], bl[3], wh[6]),     # Blue rolled glossy poster
        (17, 30, wh[6], cw[4], pk[4]),     # White rolled B2 poster with pink band
        (21, 31, yl[5], yl[3], rd[3]),     # Yellow capped tube
        (25, 30, tl[5], tl[3], wh[6]),     # Cyan rolled poster
        (29, 31, cd[5], cd[4], yl[5]),     # Kraft tube 2
        (33, 30, pk[5], pk[3], wh[6]),     # Pink rolled poster
        (37, 32, gl[6], gl[4], bl[3]),     # Clear plastic poster sleeve
        (40, 31, wh[6], cw[4], or_[4]),    # White rolled poster
    ]
    for tx, ty, cap_hi, body_col, ring_col in tubes:
        # 2px top elliptical cap of rolled tube
        c.hline(tx, tx + 2, ty, cap_hi)
        c.set(tx + 1, ty, ring_col)  # spiral center hole / cap dot
        # Vertical cylinder body down into the bin (ty+1..36)
        c.vline(tx, ty + 1, 36, cap_hi)
        c.vline(tx + 1, ty + 1, 36, body_col)
        c.vline(tx + 2, ty + 1, 36, kr[1])

    # Front rim bar of poster bin (y=36..37) + Front Bin Panel with "B2 POSTER" Sign (y=38..44)
    c.hline(4, 43, 36, st[5])
    c.hline(4, 43, 37, kr[1])
    c.fill_rect(3, 38, 44, 44, nv[2])
    c.stroke_rect(3, 38, 44, 44, kr[0])
    # Bold Yellow & Red "B2 POSTER" Promo Placard on Bin Front (x=10..37, y=39..42)
    c.fill_rect(10, 39, 37, 42, yl[4])
    c.hline(10, 37, 39, yl[5])
    c.fill_rect(11, 40, 16, 41, rd[3])
    c.set(12, 40, wh[6])
    c.set(14, 41, wh[6])
    for px in range(19, 35, 3):
        c.fill_rect(px, 40, px + 1, 41, nv[1])

    c.save("jp-j10-dakimakura-rack")


# ==============================================================================
# 5. jp-j10-manga-cafe-booth (48x48, 3x3, Class A)
# Unmanned Japanese internet/manga cafe partitioned private booth with desk
# PC monitor, cushioned reclining chair and manga stack. NO people.
# ==============================================================================
def gen_manga_cafe_booth() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    pk = P["pink"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    pv = P["pavement"]

    # 1. Ground contact shadow under partitioned booth perimeter (x=2..45, y=43..46)
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # 2. Cozy Low-Contrast Padded Floor Mat Inside Booth (x=7..40, y=15..43)
    for y in range(15, 44):
        for x in range(7, 41):
            col = dw[3] if ((x + y) % 4 != 0) else dw[4]
            if y < 22:
                col = dw[2]  # under-desk shadow zone
            c.set(x, y, col)
    c.hline(25, 40, 43, dw[1])  # front threshold trim at open doorway

    # 3. Class A Partition Walls in True 3/4 Perspective (U-shaped + left half-front)
    # Back Partition Wall Top Plane (x=3..44, y=2..8, 7px total: 5px top + bevel + eave)
    _draw_top_plane(c, 3, 2, 44, 8, dw[0], wd[3], wd[4], cd[4], cd[5], dw[1], grain=True)
    # Back wall interior vertical wood wainscoting visible above desk (x=7..40, y=9..14)
    c.fill_rect(7, 9, 40, 14, wd[3])
    for gx in range(11, 40, 6):
        c.vline(gx, 9, 14, wd[2])
    # Small framed cafe Wi-Fi / rules notice plaque on back wall (x=8..13, y=9..12)
    c.fill_rect(8, 9, 13, 12, cr[5])
    c.stroke_rect(8, 9, 13, 12, wd[1])
    c.hline(9, 12, 10, bl[3])
    c.hline(9, 12, 11, wd[3])

    # Built-in Computer Desk Spanning Booth Interior (x=7..40, y=13..21)
    _draw_top_plane(c, 7, 13, 40, 19, dw[0], cd[3], cd[4], cd[5], cd[6], dw[1])
    # Desk front apron & under-desk PC tower on left (x=8..13, y=20..27)
    c.hline(7, 40, 20, wd[2])
    c.fill_rect(8, 20, 13, 27, kr[2])
    c.stroke_rect(8, 20, 13, 27, kr[0])
    c.set(10, 22, tl[5])  # glowing cyan PC power LED
    c.set(10, 24, st[4])

    # --- Desk Props: Slim Widescreen PC Monitor, Keyboard, Mouse, Manga Stack & Soda Cup ---
    # Monitor stand foot (x=19..23, y=14..15)
    c.hline(19, 23, 15, st[3])
    c.vline(21, 13, 14, st[4])
    # Slim Widescreen LCD Monitor (x=15..27, y=6..13 — Class B slim 1px top bezel, NO thick CRT top!)
    c.fill_rect(15, 6, 27, 13, kr[1])
    c.hline(15, 27, 6, kr[4])  # crisp 1px top bezel rim highlight
    # Glowing Net-Cafe Media Portal Screen (x=16..26, y=7..12)
    c.fill_rect(16, 7, 26, 12, bl[2])
    c.hline(16, 26, 7, tl[4])  # top browser bar
    # Tiny colorful anime/manga thumbnail tiles on monitor
    c.fill_rect(17, 9, 19, 11, pk[4])
    c.fill_rect(20, 9, 22, 11, yl[4])
    c.fill_rect(23, 9, 25, 11, tl[5])
    c.set(17, 8, wh[6])

    # Black keyboard (x=16..25, y=16..17) + glowing gaming mouse (x=27, y=16..17)
    c.fill_rect(16, 16, 25, 17, kr[1])
    c.hline(17, 24, 16, kr[4])
    c.set(27, 16, kr[2])
    c.set(27, 17, tl[5])

    # Covered Drink-Bar Cup with Straw on Coaster (x=29..31, y=13..16)
    c.hline(29, 31, 16, or_[4])  # cork coaster
    c.fill_rect(29, 14, 31, 15, wh[6])
    c.hline(29, 31, 13, pk[4])  # lid
    c.set(30, 12, rd[4])        # straw

    # Stacked Manga Volumes on Right Side of Desk (x=33..39, y=10..17)
    # Stack 1 (back-right, 4 volumes tall)
    c.fill_rect(33, 10, 37, 12, rd[3])
    c.hline(33, 37, 10, rd[4])
    c.set(34, 11, yl[5])
    c.hline(33, 37, 13, wh[6])
    c.hline(33, 37, 14, cr[4])
    # Stack 2 (front-right, 3 volumes tall)
    c.fill_rect(35, 13, 39, 15, tl[3])
    c.hline(35, 39, 13, tl[4])
    c.set(36, 14, wh[6])
    c.hline(35, 39, 16, wh[6])
    c.hline(35, 39, 17, cr[4])

    # 4. Unmanned Plush Reclining Leather Net-Cafe Armchair (x=18..30, y=23..40)
    # Unobstructed in open booth floor so seat, armrests, headrest & 5-star caster base all read!
    c.shadow_oval(24.0, 39.5, 6.5, 2.3, dw[0], dw[1])
    # 5-star rolling caster base underneath (y=36..40)
    c.vline(24, 35, 38, st[4])
    c.hline(20, 28, 38, st[3])
    for wx, wy in ((19, 39), (24, 40), (29, 39), (21, 37), (27, 37)):
        c.set(wx, wy, kr[0])
        c.set(wx, wy - 1, st[5])

    # Deep 3/4 Padded Seat Cushion jutting north toward PC desk (x=19..29, y=23..29)
    c.fill_rect(19, 23, 29, 29, kr[3])
    c.stroke_rect(19, 23, 29, 29, kr[0])
    c.hline(20, 28, 24, kr[4])  # top highlight on plush leather seat
    c.set(22, 26, kr[2])        # quilted seat tuft dimples
    c.set(26, 26, kr[2])

    # Left & Right Padded Armrests with 3/4 Top Caps (x=18..20 & x=28..30, y=25..32)
    for ax in (18, 28):
        c.fill_rect(ax, 25, ax + 2, 29, kr[4])
        c.stroke_rect(ax, 25, ax + 2, 32, kr[0])
        c.set(ax + 1, 26, kr[5])
        c.set(ax + 1, 31, kr[2])

    # Reclined Quilted High-Back Cushion & Headrest Top Cap (x=19..29, y=28..36)
    _draw_top_plane(c, 19, 28, 29, 33, kr[0], kr[2], kr[3], kr[4], kr[5], kr[1])
    c.fill_rect(19, 33, 29, 36, kr[2])
    c.stroke_rect(19, 33, 29, 36, kr[0])
    c.hline(21, 27, 30, or_[4])  # sporty orange accent piping on headrest
    c.hline(21, 27, 34, kr[3])

    # Neat pair of empty cafe guest slippers waiting on right doorway mat (x=33..38, y=37..40)
    for sx in (33, 36):
        c.fill_rect(sx, 37, sx + 1, 40, cd[4])
        c.hline(sx, sx + 1, 38, cr[5])  # slipper strap

    # 5. Side & Front-Left Partition Walls Framing the Booth (Class A Top Thickness!)
    # Left Side Wall Top Cap running north-to-south (x=3..7, y=3..35)
    c.fill_rect(3, 3, 7, 35, cd[4])
    c.vline(3, 2, 43, dw[0])
    c.vline(4, 3, 35, cd[5])
    c.vline(7, 7, 31, dw[0])

    # Right Side Wall Top Cap running north-to-south (x=40..44, y=3..35) + Front Post Face (y=36..43)
    c.fill_rect(40, 3, 44, 35, cd[4])
    c.vline(40, 7, 43, dw[0])
    c.vline(41, 3, 35, cd[5])
    c.vline(44, 2, 43, dw[0])
    c.hline(40, 44, 35, cd[6])  # front bevel of right wall cap
    c.fill_rect(41, 36, 43, 42, wd[3])
    c.hline(40, 44, 43, dw[0])
    # Hanging black headphones on right wall hook inside booth (x=38..39, y=27..30)
    c.set(39, 27, st[5])
    c.vline(38, 28, 30, kr[1])
    c.set(39, 29, bl[4])

    # Front-Left Half-Partition Wall (x=3..16, y=31..43) leaving x=17..39 open view into booth!
    _draw_top_plane(c, 3, 31, 16, 36, dw[0], wd[3], cd[4], cd[5], cd[6], dw[1])
    # Seamless L-corner merge between left side wall top and front-left wall top
    c.fill_rect(4, 30, 6, 34, cd[4])
    c.vline(4, 30, 34, cd[5])
    # Front vertical wood panel of front-left partition (x=3..16, y=37..43)
    c.fill_rect(3, 37, 16, 43, wd[3])
    c.stroke_rect(3, 37, 16, 43, dw[0])
    c.hline(4, 15, 37, wd[4])
    # Glowing Orange/White Booth Number Plaque "[07]" on front-left partition
    c.fill_rect(6, 38, 14, 41, or_[4])
    c.stroke_rect(6, 38, 14, 41, dw[0])
    c.fill_rect(7, 39, 9, 40, wh[6])
    c.set(8, 39, or_[3])
    c.hline(11, 13, 39, wh[6])
    c.set(12, 40, wh[6])

    c.save("jp-j10-manga-cafe-booth")


# ==============================================================================
# 6. jp-j10-drink-bar-netcafe (48x48, 3x3, Class A)
# Japanese manga-cafe self-serve stainless drink-bar dispenser with juice/soda
# taps, ice chute, soft-serve spout and cup stack.
# ==============================================================================
def gen_drink_bar_netcafe() -> None:
    c = Canvas(48, 48)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]
    gl = P["glass"]

    # 1. Ground contact shadow (x=3..44, y=43..46)
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Left/Center Tall Multi-Tap Soda & Juice Dispenser Tower (x=5..27, y=2..26, Class A)
    # 6px deep 3/4 brushed stainless & dark ABS top cap (y=2..8)
    _draw_top_plane(c, 5, 2, 27, 8, st[0], st[3], st[4], st[5], st[6], st[1])
    # Vent louver slots on machine top
    for vx in range(8, 25, 4):
        c.hline(vx, vx + 2, 4, st[2])

    # Illuminated Backlit Flavor Marquee Panel (x=5..27, y=9..15)
    c.fill_rect(5, 9, 27, 15, kr[1])
    c.stroke_rect(5, 9, 27, 15, st[0])
    # Glowing cyan/white "DRINK BAR" top strip (y=10..11)
    c.fill_rect(6, 10, 26, 11, tl[4])
    for tx in (8, 12, 16, 21, 24):
        c.set(tx, 10, wh[6])
    # 5 illuminated flavor selection buttons/icons (y=12..14): Cola, Orange, Melon, Lemon, Calpis
    flavors = [
        (7, rd[3], wh[6]),
        (11, or_[4], yl[5]),
        (15, gr[4], gr[5]),
        (19, yl[4], wh[6]),
        (23, bl[4], gl[6]),
    ]
    for fx, fcol, fhi in flavors:
        c.fill_rect(fx, 12, fx + 2, 14, fcol)
        c.set(fx, 12, fhi)

    # Recessed Stainless Dispensing Alcove, Ice Chute & 5 Soda Taps (x=5..27, y=16..25)
    c.fill_rect(5, 16, 27, 25, st[2])
    c.vline(5, 16, 25, st[0])
    c.vline(6, 16, 24, st[4])
    c.vline(26, 16, 24, st[3])
    c.vline(27, 16, 25, st[0])
    # Center black ABS ice chute funnel (x=15..17, y=16..20) + 5 soda nozzle spouts
    for fx, fcol, _ in flavors:
        if fx == 15:
            c.fill_rect(15, 16, 17, 19, kr[0])
            c.set(16, 17, gl[6])  # ice cube icon dot
            c.set(16, 20, st[5])  # chute lip
        else:
            c.fill_rect(fx, 16, fx + 2, 17, kr[1])
            c.set(fx + 1, 16, fcol)
            c.set(fx + 1, 18, st[5])  # nozzle spout
            c.vline(fx + 1, 19, 21, st[3])  # push lever

    # 3. Right Side Soft-Serve Ice Cream Unit (x=28..36, y=4..25) & Cup Stacker (x=37..42)
    # Soft-serve machine Class A top cap (x=28..36, y=4..9)
    _draw_top_plane(c, 28, 4, 36, 9, st[0], st[3], st[4], cw[4], wh[6], st[1])
    c.fill_rect(28, 10, 36, 25, cw[4])
    c.stroke_rect(28, 10, 36, 25, st[0])
    # Cute pink/cream soft-serve swirl decal on front panel (x=30..34, y=11..15)
    c.fill_rect(30, 11, 34, 15, pk[4])
    c.set(32, 11, wh[6])
    c.hline(31, 33, 12, wh[6])
    c.hline(31, 33, 13, wh[5])
    c.set(32, 14, or_[4])  # waffle cone bottom
    # Extruder pull handle & star nozzle above drip cup bay (y=16..23)
    c.fill_rect(29, 17, 35, 24, st[2])
    c.vline(32, 16, 19, kr[1])  # pull lever handle
    c.set(32, 16, rd[4])        # red knob ball
    c.hline(31, 33, 20, st[5])  # star spout

    # Tall Stacked Cup & Straw Organizer Rack on Far Right (x=37..42, y=6..25)
    c.fill_rect(37, 9, 42, 25, kr[2])
    c.stroke_rect(37, 9, 42, 25, kr[0])
    c.hline(37, 42, 9, st[5])  # stainless holder collar rim
    # Stack 1 (x=38..39, y=6..23): Nested white paper cups rising from left slot
    c.hline(38, 39, 6, wh[6])
    for cy in range(7, 24):
        c.hline(38, 39, cy, wh[6] if cy % 2 == 0 else cw[3])
    # Stack 2 (x=40..41, y=8..23): Nested clear plastic cold cups + colorful straws at top!
    c.set(40, 6, gr[4])
    c.set(41, 6, pk[4])
    c.set(40, 7, yl[5])
    c.set(41, 7, tl[5])
    for cy in range(8, 24):
        c.hline(40, 41, cy, gl[6] if cy % 2 == 0 else gl[4])
    # Chrome retention rings around cup tubes at y=14 and y=20
    c.hline(37, 42, 14, st[4])
    c.hline(37, 42, 20, st[4])

    # 4. Protruding 3/4 Counter Ledge with Perforated Stainless Drip Grate (x=4..43, y=24..29)
    _draw_top_plane(c, 4, 24, 43, 29, st[0], st[3], st[4], st[5], st[6], st[1])
    # Perforated stainless steel drip drain grate under soda & soft-serve spouts (x=6..35, y=25..26)
    c.fill_rect(6, 25, 35, 26, st[2])
    for gx in range(7, 35, 2):
        c.set(gx, 25, kr[1])
        c.set(gx + 1, 26, st[5])

    # 5. Lower Wood-and-Steel Net-Cafe Service Cabinet Base (x=4..43, y=30..44)
    c.fill_rect(4, 30, 43, 44, wd[3])
    c.stroke_rect(4, 30, 43, 44, wd[0])
    # Left & Right recessed cedar cabinet doors
    c.fill_rect(6, 31, 22, 41, cd[4])
    c.stroke_rect(6, 31, 22, 41, wd[1])
    c.vline(20, 34, 37, st[5])  # chrome door pull
    c.fill_rect(25, 31, 41, 41, cd[4])
    c.stroke_rect(25, 31, 41, 41, wd[1])
    c.vline(27, 34, 37, st[5])

    # Cheerful Green & Yellow "FREE DRINK" Sign Plaque on Left Door (x=8..18, y=33..38)
    c.fill_rect(8, 33, 18, 38, gr[3])
    c.stroke_rect(8, 33, 18, 38, gr[1])
    c.hline(9, 17, 34, yl[5])
    c.hline(10, 16, 36, wh[6])
    # Stainless steel kickplate toe-kick at y=42..43
    c.hline(5, 42, 42, st[3])
    c.hline(5, 42, 43, kr[1])

    c.save("jp-j10-drink-bar-netcafe")


# ==============================================================================
# 7. jp-j10-cd-bluray-listen (48x32, 3x2, Class B)
# Akiba music shop listening station displaying anime soundtrack CDs,
# headphones on hooks and mini player buttons.
# ==============================================================================
def gen_cd_bluray_listen() -> None:
    c = Canvas(48, 32)
    yl = P["yellow"]
    rd = P["red"]
    kr = P["kuro"]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Ground contact shadow (x=3..44, y=27..30)
    c.shadow_rect(3, 27, 44, 30, pv[0], pv[1])

    # 2. Akiba Music-Shop Yellow & Charcoal Top Header Cap (x=5..42, y=2..7, 6px Class B top!)
    _draw_top_plane(c, 5, 2, 42, 7, kr[0], yl[3], yl[4], yl[5], wh[6], kr[1])
    # Red "LISTEN / 試聴" badge inset on top front rim
    c.hline(6, 14, 5, rd[3])
    c.set(8, 5, wh[6])
    c.set(11, 5, wh[6])

    # 3. Featured Anime OST CD & Blu-ray Jacket Showcase Backboard (x=5..42, y=8..14)
    c.fill_rect(5, 8, 42, 14, kr[2])
    c.vline(5, 8, 14, kr[0])
    c.vline(42, 8, 14, kr[0])

    # Disc 1 (Left, x=7..15, y=8..14): Blue Anime Blu-ray Slipcase + Shiny Silver Disc Peeking Out!
    c.fill_rect(7, 8, 12, 14, bl[3])
    c.hline(7, 12, 8, bl[5])  # Blu-ray blue header band
    c.set(8, 10, wh[6])
    c.set(9, 11, tl[5])
    c.vline(7, 8, 14, yl[4])  # Japanese obi spine strip
    # Half-exposed holographic CD/BD disc on right of case (x=13..15, y=9..13)
    c.fill_rect(13, 9, 14, 13, cw[5])
    c.set(15, 10, gl[6])
    c.set(15, 12, pk[5])
    c.set(13, 11, kr[2])      # disc spindle hole

    # Disc 2 (Center, x=19..28, y=8..14): Magenta Idol Anisong Limited CD Jewel Case + POP tag
    c.fill_rect(20, 8, 27, 14, pk[3])
    c.vline(20, 8, 14, wh[6])  # clear jewel case spine
    c.hline(21, 26, 9, pk[5])
    c.set(23, 11, yl[5])
    c.set(24, 11, wh[6])
    c.fill_rect(25, 12, 28, 14, yl[5])  # mini yellow "NEW!" POP sticker
    c.set(26, 13, rd[3])

    # Disc 3 (Right, x=32..40, y=8..14): Emerald & Gold RPG Soundtrack 2-CD Box
    c.fill_rect(32, 8, 39, 14, gr[3])
    c.vline(32, 8, 14, yl[4])  # gold obi strip
    c.hline(33, 38, 9, gr[5])
    c.set(35, 11, yl[5])
    c.set(36, 12, wh[6])

    # 4. Projecting 3/4 Listening Counter Deck & Twin Digital Disc Players (x=4..43, y=15..20)
    _draw_top_plane(c, 4, 15, 43, 20, kr[0], kr[3], st[4], st[5], yl[5], kr[1])

    # Two Compact Brushed-Metal Digital CD Listening Units on Deck (x=8..19 & x=28..39, y=15..18)
    for px in (8, 28):
        c.fill_rect(px, 15, px + 11, 18, kr[1])
        c.hline(px, px + 11, 15, st[5])
        # Glowing cyan LCD track display ("TRK 01")
        c.fill_rect(px + 1, 16, px + 5, 17, tl[4])
        c.set(px + 2, 16, wh[6])
        c.set(px + 4, 17, tl[5])
        # Play (green), Skip (yellow), Volume (silver) tactile buttons
        c.set(px + 7, 16, gr[4])
        c.set(px + 9, 16, yl[5])
        c.set(px + 10, 16, st[5])
        c.hline(px + 7, px + 10, 17, st[3])

    # Center tracklist guide sheet card resting between the two players (x=21..26, y=15..18)
    c.fill_rect(21, 15, 26, 18, wh[6])
    c.hline(22, 25, 16, rd[3])
    c.hline(22, 25, 17, kr[3])

    # 5. Lower Kiosk Cabinet Base & Over-Ear Studio Headphones on Chrome Hooks (x=5..42, y=21..28)
    c.fill_rect(5, 21, 42, 28, nv[1])
    c.stroke_rect(5, 21, 42, 28, kr[0])
    # Center promotional yellow/red graphic poster inset on lower cabinet (x=17..30, y=22..26)
    c.fill_rect(17, 22, 30, 26, yl[4])
    c.stroke_rect(17, 22, 30, 26, rd[3])
    c.hline(19, 28, 23, rd[3])
    c.hline(19, 26, 25, nv[1])

    # Two Chunky Over-Ear Studio Headphones Hanging on Front Chrome Hooks (x=8..14 & x=33..39, y=20..27)
    for hx in (8, 33):
        # Chrome hook protruding under counter lip
        c.hline(hx + 2, hx + 4, 20, st[6])
        # Arched padded black headband (y=21..23)
        c.hline(hx + 1, hx + 5, 21, kr[3])
        c.set(hx + 3, 21, st[5])
        c.vline(hx, 22, 24, kr[2])
        c.vline(hx + 6, 22, 24, kr[2])
        # Thick cushioned left & right earcups turned inward (y=24..26) with L(blue)/R(red) accents
        c.fill_rect(hx, 24, hx + 2, 26, kr[1])
        c.set(hx + 1, 25, bl[4])
        c.set(hx + 2, 25, st[4])  # grey earpad cushion
        c.fill_rect(hx + 4, 24, hx + 6, 26, kr[1])
        c.set(hx + 5, 25, rd[4])
        c.set(hx + 4, 25, st[4])
        # Coiled headphone cord looping up to player jack
        c.vline(hx + 3, 18, 20, kr[0])

    c.save("jp-j10-cd-bluray-listen")


# ==============================================================================
# 8. jp-j10-vinyl-cosplay-rack (48x48, 3x3, Class A)
# Akiba cosplay boutique display rack with vibrant wigs on foam heads and
# neatly hung fantasy/sailor costume outfits. (ZERO living people: blank white
# styrofoam wig forms + empty clothes on wire hangers!)
# ==============================================================================
def gen_vinyl_cosplay_rack() -> None:
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    kr = P["kuro"]
    st = P["steel"]
    cd = P["cedar"]
    pv = P["pavement"]
    gl = P["glass"]

    # 1. Ground contact shadow (x=3..44, y=43..46)
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])
    # 4 small boutique rack caster wheels at y=44
    for wx in (6, 17, 30, 41):
        c.fill_rect(wx, 43, wx + 1, 44, kr[1])
        c.set(wx, 43, st[4])

    # 2. Class A Boutique Display Rack Top Canopy (x=4..43, y=2..8, 7px total)
    _draw_top_plane(c, 4, 2, 43, 8, pk[0], pk[3], pk[4], pk[5], wh[6], pk[1])
    # Cream & gold boutique trim line on canopy top
    c.stroke_rect(7, 3, 40, 5, cr[6])

    # Boutique Side Pillars & Soft Dark Backing Panel (x=4..43, y=9..37)
    c.fill_rect(4, 9, 43, 37, kr[1])
    c.vline(4, 9, 37, pk[0])
    c.vline(5, 9, 37, wh[6])
    c.vline(6, 9, 37, cw[3])
    c.vline(41, 9, 37, cw[3])
    c.vline(42, 9, 37, wh[5])
    c.vline(43, 9, 37, pk[0])

    # 3. Upper Wig Display Shelf: 3 Vibrant Cosplay Wigs on Blank White Styrofoam Stands (y=9..19)
    # Warm LED backing strip behind wigs
    c.hline(7, 40, 9, cr[5])

    # Wig 1 (Left, x=8..16, y=10..17): Electric Cyan Twin-Tail Idol Wig on Blank White Foam Stand
    # White styrofoam pedestal neck & blank smooth foam oval (NO eyes/mouth!)
    c.hline(11, 13, 17, cw[3])
    c.fill_rect(11, 13, 13, 16, wh[6])
    c.vline(13, 13, 16, cw[3])
    # Cyan hair crown, bangs & twin-tails draping left & right
    c.hline(10, 14, 10, tl[5])
    c.hline(9, 15, 11, tl[4])
    c.hline(10, 14, 12, tl[4])
    c.set(11, 10, wh[6])  # glossy wig sheen
    c.vline(8, 11, 17, tl[4])   # left long twin-tail
    c.vline(9, 12, 16, tl[5])
    c.vline(15, 12, 16, tl[3])  # right long twin-tail
    c.vline(16, 11, 17, tl[2])
    c.set(9, 11, pk[4])         # hair tie clip
    c.set(15, 11, pk[4])

    # Wig 2 (Center, x=20..27, y=10..17): Pastel-Pink Hime-Bob Wig on Blank White Foam Stand
    c.hline(22, 25, 17, cw[3])
    c.fill_rect(22, 13, 25, 16, wh[6])
    c.vline(25, 13, 16, cw[3])
    c.hline(21, 26, 10, pk[5])
    c.hline(20, 27, 11, pk[4])
    c.hline(21, 26, 12, pk[4])
    c.vline(20, 12, 16, pk[4])
    c.vline(27, 12, 16, pk[3])
    c.set(22, 10, wh[6])
    c.set(21, 11, rd[3])        # crimson ribbon hairpin

    # Wig 3 (Right, x=31..39, y=10..17): Spiky Golden-Blonde Hero Wig on Blank White Foam Stand
    c.hline(34, 36, 17, cw[3])
    c.fill_rect(34, 13, 36, 16, wh[6])
    c.vline(36, 13, 16, cw[3])
    # Spiky golden bangs & crown tufts
    c.set(32, 9, yl[5])
    c.set(35, 9, yl[5])
    c.set(38, 9, yl[4])
    c.hline(32, 38, 10, yl[5])
    c.hline(31, 39, 11, yl[4])
    c.hline(32, 38, 12, yl[4])
    c.vline(32, 12, 15, yl[4])
    c.vline(38, 12, 15, or_[3])

    # Wig Shelf Ledge (y=18..19) + Yellow Price Tags
    c.hline(6, 41, 18, wh[6])
    c.hline(6, 41, 19, cw[2])
    _draw_pop_tag(c, 10, 18, 4)
    _draw_pop_tag(c, 22, 18, 4)
    _draw_pop_tag(c, 33, 18, 4)

    # 4. Chrome Garment Hanging Rail (y=21) & 3 Neatly Hung Cosplay Costumes (y=20..36)
    c.hline(7, 40, 21, st[5])
    c.hline(7, 24, 21, st[6])
    for hx in (12, 23, 35):
        c.set(hx, 20, st[6])
        c.hline(hx - 2, hx + 2, 22, st[4])  # coat hanger shoulders

    # Costume 1 (Left, x=8..16, y=23..36): Classic Navy & White Sailor Uniform Set on Hanger
    # White sailor blouse + blue striped sailor collar + red chest ribbon
    c.fill_rect(8, 23, 16, 29, wh[6])
    c.vline(8, 23, 28, cw[4])   # left sleeve
    c.vline(16, 23, 28, cw[3])  # right sleeve
    c.hline(9, 15, 23, bl[3])   # blue sailor collar
    c.hline(10, 14, 24, bl[4])
    c.set(12, 25, rd[3])        # red chest bow knot
    c.set(11, 26, rd[4])
    c.set(13, 26, rd[3])
    # Pleated navy skirt hung below waist (y=30..35)
    for sx in range(9, 16):
        c.vline(sx, 30, 35, nv[3] if sx % 2 == 0 else nv[1])
    c.hline(9, 15, 35, wh[6])   # white hem stripe

    # Costume 2 (Center, x=19..28, y=23..36): Frilly Black & White Akiba Maid Dress on Hanger
    c.fill_rect(20, 23, 27, 29, kr[1])
    c.vline(19, 23, 26, wh[6])  # puff sleeve cuff L
    c.vline(28, 23, 26, cw[4])  # puff sleeve cuff R
    # White ruffled maid pinafore apron & pink ribbon bow
    c.fill_rect(22, 24, 25, 34, wh[6])
    c.hline(21, 26, 29, pk[4])  # pink waist sash
    # Flared black skirt sides & white lace hem ruffle (y=30..36)
    c.fill_rect(19, 30, 21, 35, kr[2])
    c.fill_rect(26, 30, 28, 35, kr[1])
    for lx in range(19, 29):
        c.set(lx, 35 + (lx % 2), wh[6])

    # Costume 3 (Right, x=31..39, y=23..36): Crimson & Gold Fantasy RPG Mage Cloak & Tunic
    c.fill_rect(31, 23, 39, 35, rd[2])
    c.vline(31, 23, 35, rd[4])  # cloak drape left highlight
    c.vline(39, 23, 35, rd[0])
    # Gold pauldrons / collar trim & inner cream tunic + leather belt
    c.hline(31, 39, 23, yl[5])
    c.hline(32, 38, 24, yl[4])
    c.fill_rect(34, 25, 36, 34, cr[6])
    c.set(35, 25, tl[5])        # cyan gem brooch
    c.hline(33, 37, 29, cd[3])  # leather belt
    c.set(35, 29, yl[5])        # gold buckle
    # Clear vinyl garment tag hanging at x=38, y=27..28
    c.fill_rect(38, 27, 39, 28, gl[6])

    # 5. Lower Boutique Base Deck with Accessory Shoe Boxes (x=4..43, y=38..43)
    _draw_top_plane(c, 4, 38, 43, 41, pk[0], cw[3], cw[4], wh[5], wh[6], pk[1])
    # Two neat boutique accessory/boot boxes resting on lower deck ledge (y=37..39)
    c.fill_rect(8, 37, 16, 39, pk[4])
    c.hline(8, 16, 37, wh[6])
    c.fill_rect(31, 37, 39, 39, bl[4])
    c.hline(31, 39, 37, yl[5])
    # Front base apron (y=42..43)
    c.fill_rect(4, 41, 43, 43, pk[3])
    c.stroke_rect(4, 41, 43, 43, pk[0])
    c.hline(6, 41, 42, cr[6])

    c.save("jp-j10-vinyl-cosplay-rack")


# ==============================================================================
# 9. jp-j10-bookshop-basket-st (32x32, 2x2, Class B)
# Neat stack of bright yellow Akiba bookstore shopping baskets resting on a
# compact wheeled metal frame.
# ==============================================================================
def gen_bookshop_basket_st() -> None:
    c = Canvas(32, 32)
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    wh = P["white"]
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]

    # 1. Ground contact shadow under rolling basket stand (x=5..26, y=26..30)
    c.shadow_oval(15.8, 28.0, 10.5, 2.8, pv[0], pv[1])

    # 2. Compact Tubular Chrome Rolling Frame & 4 Caster Wheels (3/4 depth offset!)
    # Back caster wheels (higher at y=25..26, darker steel/kuro)
    for bx in (8, 22):
        c.fill_rect(bx, 25, bx + 1, 26, kr[0])
        c.set(bx, 25, st[3])

    # Front swivel caster wheels (lower at y=27..29, brighter chrome fork + wheel)
    for fx in (7, 23):
        c.hline(fx, fx + 1, 27, st[5])
        c.fill_rect(fx, 28, fx + 1, 29, kr[1])
        c.set(fx, 28, kr[3])

    # Chrome wire base cradle frame (x=6..25, y=22..27)
    c.vline(7, 21, 27, st[5])
    c.vline(8, 21, 26, st[2])
    c.vline(23, 21, 26, st[2])
    c.vline(24, 21, 27, st[4])
    c.hline(7, 24, 25, st[5])
    c.hline(7, 24, 26, st[1])

    # 3. Stack of 6 Nested Bright Yellow Plastic Bookstore Baskets (x=6..25, y=4..24)
    # Bottom-most basket tapered lower body & ventilated mesh wall (x=8..23, y=19..24)
    c.fill_rect(8, 19, 23, 24, yl[4])
    c.vline(8, 19, 24, or_[1])
    c.vline(9, 19, 24, yl[5])
    c.vline(22, 19, 24, or_[3])
    c.vline(23, 19, 24, or_[1])
    c.hline(8, 23, 24, or_[1])
    # Mesh diamond/grid ventilation dots & store logo sticker ("BOOK") on front face
    for vx in (10, 20, 21):
        for vy in (21, 23):
            c.set(vx, vy, or_[2])
    # Crisp white & red Akiba bookstore sticker plate in center (x=12..19, y=21..23)
    c.fill_rect(12, 21, 19, 23, wh[6])
    c.hline(13, 18, 22, rd[3])
    c.set(15, 22, yl[5])

    # Nested Stacked Basket Collar Rims (5 lower rims at y=13, 15, 17, 19, 21 — 2px pitch)
    for ry in (19, 17, 15, 13):
        # Upper lip of nested basket rim (x=6..25)
        c.set(6, ry, or_[1])
        c.set(25, ry, or_[1])
        c.hline(7, 19, ry, yl[5])
        c.hline(20, 24, ry, yl[4])
        # Under-rim shadow crease (y=ry+1) + dark grey handle hinge tabs on left/right
        c.set(7, ry + 1, or_[1])
        c.set(24, ry + 1, or_[1])
        c.hline(8, 18, ry + 1, yl[3])
        c.hline(19, 23, ry + 1, or_[3])
        c.set(11, ry, kr[2])  # nested black handle hinge clip L
        c.set(20, ry, kr[2])  # nested black handle hinge clip R

    # 4. Top-Most Open Yellow Basket Rim & Hollow 3/4 Interior (x=5..26, y=4..12, 9px deep!)
    # Outer molded plastic rim outline
    c.hline(7, 24, 4, or_[1])
    c.hline(7, 24, 12, or_[0])
    c.vline(5, 6, 10, or_[1])
    c.vline(26, 6, 10, or_[1])
    c.set(6, 5, or_[1])
    c.set(25, 5, or_[1])
    c.set(6, 11, or_[1])
    c.set(25, 11, or_[0])

    # Thick bright-yellow plastic rim top bevel (1-2px ring around hollow opening)
    c.hline(7, 24, 5, yl[5])
    c.hline(7, 20, 11, yl[5])
    c.hline(21, 24, 11, yl[4])
    c.vline(6, 6, 10, yl[5])
    c.vline(25, 6, 10, yl[4])

    # Hollow Basket Interior Wall & Mesh Bottom Visible in 3/4 View (x=7..24, y=6..10)
    c.fill_rect(7, 6, 24, 10, or_[2])
    # North inner wall lit slightly by top-left light (y=6..8), deep inner shadow on left/top crease
    c.hline(7, 24, 6, or_[1])
    for iy in range(7, 11):
        for ix in range(7, 25):
            if (ix + iy) % 2 == 0:
                c.set(ix, iy, yl[2] if ix > 11 else or_[2])
            else:
                c.set(ix, iy, or_[3] if ix > 13 else or_[1])

    # Two Folded Dark-Grey Plastic Carry Handles Resting Inward Across Top Rim!
    # Back handle folded inward (y=6..7) & Front handle folded inward (y=9..10)
    c.hline(10, 21, 7, kr[2])
    c.hline(11, 19, 7, kr[4])
    c.set(10, 6, st[4])
    c.set(21, 6, st[4])

    c.hline(10, 21, 10, kr[1])
    c.hline(11, 19, 9, kr[3])
    c.hline(13, 18, 9, st[5])  # center grip sleeve highlight
    c.set(10, 10, st[4])
    c.set(21, 10, st[4])

    c.save("jp-j10-bookshop-basket-st")


# ==============================================================================
# 10. jp-j10-comic-new-banner (48x32, 3x2, Class A)
# Bright red-and-yellow Akiba anime store promotional banner rack advertising
# new manga volumes and bonus art cards.
# ==============================================================================
def gen_comic_new_banner() -> None:
    c = Canvas(48, 32)
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Ground contact shadow under weighted promotional kiosk base (x=3..44, y=27..30)
    c.shadow_rect(3, 27, 44, 30, pv[0], pv[1])

    # 2. Class A Deep 3/4 Red-and-Yellow Signbox Top Canopy (x=5..42, y=2..8, 7px total)
    _draw_top_plane(c, 5, 2, 42, 8, rd[0], rd[2], rd[3], rd[4], or_[5], rd[1])
    # Golden-yellow top inlay frame on canopy roof
    c.stroke_rect(8, 3, 39, 5, yl[4])
    c.hline(9, 38, 4, yl[5])

    # 3. High-Energy Akiba Promotional Display Body (x=5..42, y=9..23)
    c.fill_rect(5, 9, 42, 23, rd[3])
    c.stroke_rect(5, 9, 42, 23, rd[0])
    c.vline(6, 9, 22, rd[4])

    # Top Yellow Campaign Banner Strip ("NEW COMIC & FAIR!", x=7..40, y=9..12)
    c.fill_rect(7, 9, 40, 12, yl[5])
    c.hline(7, 40, 12, or_[3])
    # Bold crimson & white pixel campaign lettering blocks
    c.fill_rect(8, 10, 14, 11, rd[3])
    c.set(9, 10, wh[6])
    c.set(12, 11, wh[6])
    for lx in (17, 21, 25, 29):
        c.fill_rect(lx, 10, lx + 2, 11, rd[2])
    # Flashing star burst on right of banner strip
    c.fill_rect(34, 10, 39, 11, rd[3])
    c.set(36, 10, yl[5])
    c.set(37, 11, wh[6])

    # --- Left Panel (x=7..23, y=13..22): Featured Vol.1 Manga Poster + Flyer Pocket ---
    c.fill_rect(7, 13, 23, 22, wh[6])
    c.stroke_rect(7, 13, 23, 22, rd[1])
    # Featured Vol.1 Cover Art Poster (x=8..16, y=14..21): Vivid blue/cyan sky & golden star crest
    c.fill_rect(8, 14, 16, 21, bl[3])
    c.hline(8, 16, 14, tl[5])
    c.fill_rect(10, 16, 14, 19, yl[5])
    c.set(12, 15, wh[6])
    c.set(12, 17, rd[3])
    c.hline(9, 15, 20, wh[6])
    # Overlapping yellow starburst "第1巻!" sticker at top-right of cover
    c.fill_rect(15, 14, 18, 16, yl[5])
    c.set(16, 15, rd[3])
    # Clear Acrylic Free-Leaflet Pocket (x=18..22, y=17..21) stocked with mini flyers
    c.fill_rect(18, 17, 22, 21, pk[4])
    c.hline(18, 22, 17, wh[6])
    c.stroke_rect(18, 19, 22, 21, gl[5])
    c.set(19, 19, gl[6])

    # --- Right Panel (x=25..40, y=13..22): "特典" Bonus Art Cards Fan Showcase ---
    c.fill_rect(25, 13, 40, 22, nv[1])
    c.stroke_rect(25, 13, 40, 22, nv[0])
    # Yellow "BONUS / 特典" header tag inside dark navy showcase
    c.fill_rect(26, 14, 33, 15, yl[4])
    c.set(27, 14, rd[3])
    c.set(30, 14, rd[3])
    # Three fanned white-bordered bonus illustration bromide cards (pink, cyan, gold)
    # Card 1 (leftmost)
    c.fill_rect(26, 17, 30, 21, wh[6])
    c.fill_rect(27, 18, 29, 20, pk[4])
    c.set(27, 18, wh[6])
    # Card 2 (center, slightly higher)
    c.fill_rect(31, 16, 35, 20, wh[6])
    c.fill_rect(32, 17, 34, 19, tl[4])
    c.set(33, 17, yl[5])
    # Card 3 (rightmost)
    c.fill_rect(35, 17, 39, 21, wh[6])
    c.fill_rect(36, 18, 38, 20, or_[4])
    c.set(37, 18, yl[5])

    # 4. Sturdy Stepped-Out 3/4 Weighted Display Base Plinth (x=4..43, y=24..29)
    _draw_top_plane(c, 4, 24, 43, 27, kr[0], kr[3], st[4], yl[4], yl[5], kr[1])
    c.fill_rect(4, 27, 43, 28, rd[2])
    c.stroke_rect(4, 27, 43, 28, kr[0])
    c.hline(6, 41, 27, rd[4])
    # Four sturdy dark steel stabilizer feet pads at y=29
    for fx in (6, 16, 30, 40):
        c.hline(fx, fx + 1, 29, kr[1])

    c.save("jp-j10-comic-new-banner")


ITEMS = [
    ("jp-j10-manga-store-rack", 4, 3, "A"),
    ("jp-j10-doujin-table-disp", 4, 2, "B"),
    ("jp-j10-acrylic-stand-rk", 3, 3, "A"),
    ("jp-j10-dakimakura-rack", 3, 3, "A"),
    ("jp-j10-manga-cafe-booth", 3, 3, "A"),
    ("jp-j10-drink-bar-netcafe", 3, 3, "A"),
    ("jp-j10-cd-bluray-listen", 3, 2, "B"),
    ("jp-j10-vinyl-cosplay-rack", 3, 3, "A"),
    ("jp-j10-bookshop-basket-st", 2, 2, "B"),
    ("jp-j10-comic-new-banner", 3, 2, "A"),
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
        "J10 Akihabara Manga Shop, Doujinshi, Net-Cafe & Anime Goods - Batch j10_b05 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j10-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_manga_store_rack()
    gen_doujin_table_disp()
    gen_acrylic_stand_rk()
    gen_dakimakura_rack()
    gen_manga_cafe_booth()
    gen_drink_bar_netcafe()
    gen_cd_bluray_listen()
    gen_vinyl_cosplay_rack()
    gen_bookshop_basket_st()
    gen_comic_new_banner()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
