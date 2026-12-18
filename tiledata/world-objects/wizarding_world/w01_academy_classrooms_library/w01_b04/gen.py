#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W01 batch w01_b04.

Slug: w01_academy_classrooms_library / Batch: w01_b04
Title: 대도서관 고서적 서가·금서구역·열람대 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w01-lib-tall-shelf (3x3 = 48x48, Class A)
# Towering carved oak bookcase crammed with colorful leather-bound grimoires
# and brass bookends.
# ---------------------------------------------------------------------------
def make_lib_tall_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    mpl = R["maple"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    tel = R["teal"]
    cre = R["cream"]
    stw = R["straw"]
    kaw = R["kawara"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 45, 46, 46, asp[0])
    c.hline(5, 45, 47, asp[1])

    # Main carcass bounding frame (x=2..45, y=3..44)
    c.rect(2, 3, 45, 44, dkw[0])

    # True 3/4 Top Oak Roof Deck (y=3..11 -> 9px flat top + 3px cornice = 12px upper structure)
    c.hline(3, 44, 3, dkw[2])
    c.rect(3, 4, 44, 9, wod[4])
    c.hline(3, 44, 4, ced[4])   # sunlit rear-left bevel
    c.hline(3, 44, 6, wod[3])   # oak roof plank joint 1
    c.hline(3, 44, 8, wod[3])   # oak roof plank joint 2
    # Subtle wood grain & light dust highlights on flat top plane
    for gx, gy, gc in [
        (7, 5, ced[4]), (8, 5, ced[5]), (15, 7, ced[4]), (21, 5, ced[3]),
        (29, 7, ced[4]), (35, 5, ced[3]), (40, 7, wod[2]),
    ]:
        c.px(gx, gy, gc)

    # Molded Gothic Cornice & Carved Finial Crests along front edge (y=1..12)
    c.hline(1, 46, 10, ced[5])  # proud sunlit cornice lip
    c.hline(1, 46, 11, wod[4])  # molded cornice fascia
    c.hline(2, 45, 12, dkw[1])  # deep cornice overhang shadow
    c.px(1, 11, dkw[1])
    c.px(46, 11, dkw[0])

    # Left, Center, Right Gothic Acorn/Spire Finials crowning the pilasters
    for fx in (3, 44):
        c.vline(fx, 2, 4, dkw[1])
        c.px(fx, 2, ced[4])
        c.px(fx, 3, wod[4])
    # Center pointed gothic pediment crest (x=21..26, y=1..5)
    c.rect(22, 3, 25, 9, wod[3])
    c.rect(23, 2, 24, 9, ced[4])
    c.px(23, 1, yel[5])
    c.px(24, 1, yel[3])
    c.hline(21, 26, 9, ced[5])

    # Three Fluted Gothic Pilasters: left (2..4), center (22..25), right (43..45)
    for px0, px1 in ((2, 4), (22, 25), (43, 45)):
        c.rect(px0, 12, px1, 42, wod[3])
        c.vline(px0, 12, 42, dkw[1] if px0 == 2 else dkw[2])
        c.vline(px0 + 1, 12, 42, ced[4])
        if px1 - px0 >= 3:
            c.vline(px0 + 2, 13, 41, dkw[2])  # carved center flute
            c.vline(px1, 12, 42, wod[2])
        else:
            c.vline(px1, 12, 42, dkw[1])
        # Brass capital & base collars on pilasters
        c.hline(px0 + 1, px1 - 1 if px1 > px0 + 1 else px1, 13, yel[4])
        c.hline(px0 + 1, px1 - 1 if px1 > px0 + 1 else px1, 41, yel[3])

    # Helper to populate a shelf row with rich varied grimoires
    def fill_books(bx0: int, y_base: int, specs: list[tuple[int, int, list[tuple[int, int, int, int]], int]]) -> int:
        cx = bx0
        for bw, bh, ramp, band_mode in specs:
            y_top = y_base - bh + 1
            # Book spine shading: sunlit left pixel, mid center, shaded right pixel
            for dx in range(bw):
                if dx == 0:
                    sc = ramp[min(len(ramp) - 1, 4)]
                elif dx == bw - 1:
                    sc = ramp[max(0, 1)]
                else:
                    sc = ramp[min(len(ramp) - 1, 3)]
                c.vline(cx + dx, y_top, y_base, sc)
            # Top edge bevel of book
            c.hline(cx, cx + bw - 1, y_top, ramp[min(len(ramp) - 1, 5)])
            # Gold / brass foil bands on grimoire spines
            if band_mode == 1:
                c.hline(cx, cx + max(0, bw - 2), y_top + 1, yel[4])
                c.hline(cx, cx + max(0, bw - 2), y_base - 1, yel[3])
            elif band_mode == 2:
                c.px(cx, y_top + 2, yel[5])
                c.px(cx, y_base - 2, cre[5])  # tiny spine label
            elif band_mode == 3:
                c.hline(cx, cx + max(0, bw - 2), (y_top + y_base) // 2, yel[4])
            cx += bw
        return cx

    # Twin Gothic Arched Book Bays: Left (5..21) and Right (26..42)
    # 3 Shelf Planks at y=22..23, y=31..32, y=40..41
    for bx0, bx1 in ((5, 21), (26, 42)):
        c.rect(bx0, 13, bx1, 40, dkw[0])  # deep recessed oak back panel
        for sy in (22, 31, 40):
            c.hline(bx0, bx1, sy, ced[4])      # sunlit shelf edge
            c.hline(bx0, bx1, sy + 1, wod[2])  # shelf fascia
            if sy < 40:
                c.hline(bx0, bx1, sy + 2, dkw[0])

    # Shelf 1 Books (y_base = 21, beneath gothic pointed arch spandrels!)
    fill_books(5, 21, [
        (2, 6, red, 1), (3, 7, nav, 2), (2, 8, cha, 1), (2, 8, grn, 3),
        (3, 8, mpl, 1), (2, 7, cre, 0), (3, 6, blu, 1),
    ])
    # Bay R Shelf 1: upright books + leaning tome + gleaming L-shaped brass bookend
    cur_x = fill_books(26, 21, [
        (2, 6, tel, 1), (3, 7, red, 2), (2, 8, wod, 1), (3, 8, nav, 3), (2, 7, stw, 0),
    ])
    # Leaning book (x=38..40) + Brass bookend (x=40..42)
    c.vline(38, 15, 21, mpl[4])
    c.vline(39, 16, 21, mpl[2])
    c.px(38, 17, yel[4])
    c.vline(41, 17, 21, yel[4])  # upright brass bookend plate
    c.vline(40, 18, 21, yel[5])
    c.hline(40, 42, 21, yel[3])  # brass bookend foot

    # Carved Gothic Pointed Arch Spandrels in top of each bay (y=13..17)
    for bx0, bx1 in ((5, 21), (26, 42)):
        arch_steps = [5, 3, 2, 1]
        for dy, sw in enumerate(arch_steps):
            yy = 13 + dy
            c.hline(bx0, bx0 + sw - 1, yy, wod[3])
            c.px(bx0 + sw - 1, yy, ced[4])
            c.hline(bx1 - sw + 1, bx1, yy, wod[2])
            c.px(bx1 - sw + 1, yy, dkw[1])
        c.hline(bx0, bx1, 13, wod[2])
        # Tiny brass trefoil studs in corner spandrels
        c.px(bx0 + 1, 14, yel[4])
        c.px(bx1 - 1, 14, yel[3])

    # Shelf 2 Books (y_base = 30)
    # Bay L: upright grimoires + 2 horizontal stacked leather tomes on right side
    fill_books(5, 30, [
        (3, 7, blu, 1), (2, 6, stw, 2), (2, 7, red, 1), (3, 6, grn, 3),
    ])
    # Horizontal stacked tomes (x=15..21, y=27..30)
    c.rect(15, 29, 21, 30, nav[2])
    c.hline(16, 20, 29, cre[5])  # page fore-edge
    c.rect(15, 27, 20, 28, red[3])
    c.hline(16, 19, 27, red[4])
    c.hline(16, 19, 28, cre[4])
    # Bay R Shelf 2: brass bookend on left + dense heavy grimoires
    c.vline(27, 26, 30, yel[5])
    c.hline(26, 28, 30, yel[3])
    fill_books(28, 30, [
        (3, 7, cha, 1), (2, 6, kaw, 2), (3, 7, mpl, 1), (2, 7, tel, 3),
        (2, 6, cre, 0), (3, 7, blu, 1),
    ])

    # Shelf 3 Books — Heavy Oversized Lower Folios (y_base = 39)
    fill_books(5, 39, [
        (3, 7, mpl, 1), (3, 7, kaw, 3), (2, 6, cre, 2), (3, 7, grn, 1),
        (3, 7, cha, 2), (3, 7, nav, 1),
    ])
    fill_books(26, 39, [
        (3, 7, blu, 2), (3, 7, red, 1), (3, 6, stw, 0), (3, 7, tel, 1),
        (2, 7, wod, 3), (3, 7, mpl, 1),
    ])

    # Gothic Carved Base Plinth & Bracket Feet (y=42..45)
    c.hline(1, 46, 42, ced[4])
    c.rect(2, 43, 45, 44, wod[2])
    # Recessed dark kick panels
    c.rect(7, 43, 20, 44, dkw[1])
    c.rect(27, 43, 40, 44, dkw[1])
    # Bracket feet at left, center, right
    for fx0, fx1 in ((2, 6), (21, 26), (41, 45)):
        c.rect(fx0, 43, fx1, 45, wod[3])
        c.hline(fx0, fx1, 45, dkw[0])
        c.px(fx0 + 1, 43, ced[4])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-lib-rolling-ldr (1x3 = 16x48, Class A)
# Tall slim oak library ladder fitted with brass top hooks and bottom casters.
# ---------------------------------------------------------------------------
def make_lib_rolling_ldr() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow beneath bottom casters
    c.rect(2, 44, 14, 46, asp[0])
    c.hline(3, 13, 47, asp[1])

    # Brass connecting axle tie-bar across top hooks (y=5)
    c.hline(5, 10, 4, yel[4])
    c.hline(5, 10, 5, yel[2])

    # Curved Brass Rail Hooks at Top (left x=3..5, right x=10..12, y=1..8)
    for hx in (3, 10):
        # Shepherd's crook curving over rail in 3/4 depth
        c.hline(hx, hx + 1, 1, yel[5])
        c.px(hx + 2, 1, yel[3])
        c.px(hx, 2, yel[4])
        c.px(hx + 2, 2, yel[2])  # rear tip of hook dropping behind rail
        c.px(hx + 2, 3, yel[1])
        # Brass roller wheel inside hook throat
        c.px(hx + 1, 3, stl[5])
        c.px(hx + 1, 4, stl[3])
        # Brass sleeve collar clamped onto top of oak stringer (y=5..8)
        c.rect(hx, 4, hx + 1, 8, yel[4])
        c.vline(hx + 2, 5, 8, yel[2])
        c.px(hx, 6, yel[5])      # brass rivet glint
        c.px(hx + 1, 7, yel[2])

    # Twin Chamfered Oak Side Stringers (x=3..5 and x=10..12, y=9..41)
    for sx, is_left in ((3, True), (10, False)):
        c.vline(sx, 9, 41, dkw[1] if is_left else wod[2])
        c.vline(sx + 1, 9, 41, ced[5] if is_left else ced[4])
        c.vline(sx + 2, 9, 41, wod[3] if is_left else dkw[0])
        # Subtle wood grain knots
        for gy in (13, 23, 33):
            c.px(sx + 1, gy, ced[3])

    # Diagonal brass reinforcement cross-rods peeking behind middle gap (y=21..25)
    c.px(6, 22, yel[2])
    c.px(7, 23, yel[3])
    c.px(8, 23, yel[3])
    c.px(9, 24, yel[2])

    # 7 Deep 3/4-Perspective Flat Oak Step Treads (y = 10, 15, 20, 25, 30, 35, 40)
    for ty in (10, 15, 20, 25, 30, 35, 40):
        # Visible flat top surface of step tread (2px deep in 3/4 view!)
        c.hline(5, 10, ty, ced[4])
        c.hline(5, 10, ty + 1, ced[5])      # bright sunlit front bullnose
        c.px(7, ty, wod[4])                 # anti-slip tread groove
        c.px(8, ty, wod[4])
        c.hline(5, 10, ty + 2, dkw[1])      # front step fascia / under-shadow
        # Gleaming brass tie-rod nuts on outer side stringers
        c.px(4, ty + 1, yel[5])
        c.px(11, ty + 1, yel[4])

    # Bottom Brass Swivel Caster Forks & Iron Wheels (y=42..45)
    for cx0 in (3, 10):
        # Brass mounting cuff & fork
        c.rect(cx0, 42, cx0 + 2, 43, yel[3])
        c.px(cx0 + 1, 42, yel[5])
        # Dark steel caster wheel
        c.rect(cx0, 44, cx0 + 2, 45, stl[1])
        c.px(cx0 + 1, 44, stl[5])  # axle hub glint
        c.px(cx0 + 1, 45, stl[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-lib-study-table (4x2 = 64x32, Class A)
# Long oak reading table lit by twin emerald glass banker lamps with open
# leather tomes.
# ---------------------------------------------------------------------------
def make_lib_study_table() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    cre = R["cream"]
    sto = R["stone"]
    whi = R["white"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 61, 30, asp[0])
    c.hline(5, 60, 31, asp[1])

    # Recessed rear legs & lower H-stretcher beam (visible under table in 3/4 depth)
    for rlx in (9, 31, 52):
        c.rect(rlx, 21, rlx + 2, 26, dkw[1])
        c.vline(rlx + 1, 22, 25, wod[2])
    c.hline(7, 56, 25, ced[3])   # sunlit top of oak stretcher rail
    c.hline(7, 56, 26, dkw[1])   # shaded underside of stretcher rail

    # Front Carved Apron Skirt with 3 Study Drawers (x=4..59, y=19..22)
    c.hline(4, 59, 19, dkw[0])   # under-tabletop shadow
    c.rect(4, 20, 59, 22, wod[3])
    c.hline(4, 59, 22, dkw[1])
    for dx0, dx1 in ((9, 21), (25, 38), (42, 54)):
        c.frame(dx0, 20, dx1, 21, dkw[2])
        c.hline(dx0 + 1, dx1 - 1, 20, ced[3])
        mx = (dx0 + dx1) // 2
        c.px(mx, 21, yel[5])     # brass drawer pull
        c.px(mx + 1, 21, yel[3])

    # Front Turned Gothic Oak Legs (x=4..7 and x=56..59, y=19..29)
    for lx in (4, 56):
        c.rect(lx, 19, lx + 3, 29, dkw[1])
        c.vline(lx + 1, 20, 27, ced[4])
        c.vline(lx + 2, 20, 27, wod[3])
        c.hline(lx + 1, lx + 2, 24, ced[5])  # turned ring detail
        c.hline(lx + 1, lx + 2, 28, yel[4])  # brass leg ferrule

    # Wide 3/4 Oak Tabletop Plane (x=2..61, y=6..18 -> 13px deep flat top!)
    c.rect(2, 6, 61, 18, dkw[1])
    c.rect(3, 7, 60, 16, wod[4])
    c.hline(3, 60, 7, ced[4])    # rear sunlit miter bevel
    c.vline(3, 7, 16, ced[4])    # left sunlit miter bevel
    c.hline(3, 60, 17, ced[5])   # bright front bullnose lip
    c.hline(3, 60, 18, wod[2])   # front edge thickness

    # Inset warm oak plank reading field & warm pools of golden lamp glow
    c.rect(5, 8, 58, 15, wod[3])
    c.hline(5, 58, 11, wod[2])
    c.hline(5, 58, 14, wod[2])
    # Warm pools of light cast onto oak tabletop beneath the twin banker lamps
    for lx in (19, 44):
        c.ellipse(lx, 12.0, 6.5, 3.0, wod[4])
        c.ellipse(lx, 11.5, 4.0, 2.0, ced[4])

    # Left Station: Open Crimson Leather Tome (x=7..15, y=10..16)
    c.rect(7, 10, 15, 16, red[1])
    c.rect(8, 10, 10, 15, cre[5])   # left page
    c.rect(12, 10, 14, 15, cre[6])  # sunlit right page
    c.vline(11, 10, 15, cre[2])     # spine gutter
    c.px(8, 11, red[3])             # rubricated illuminated initial
    for py in (12, 14):
        c.hline(8, 10, py, sto[3])
        c.hline(12, 14, py, sto[3])
    c.px(11, 16, red[4])            # bookmark ribbon

    # Center Clutter: Stacked Reference Grimoires + Inkwell & Quill + Parchment Note
    # Stacked closed books (x=27..34, y=7..12)
    c.rect(27, 9, 34, 12, nav[2])
    c.hline(28, 33, 11, cre[5])     # fore-edge pages
    c.rect(27, 7, 33, 9, cha[4])
    c.hline(28, 32, 7, cha[5])
    c.hline(28, 32, 9, cre[4])
    # Brass inkwell & white feather quill (x=23..26, y=11..15)
    c.rect(23, 13, 24, 14, yel[4])
    c.px(24, 13, ink[0])
    c.px(24, 12, whi[5])
    c.px(25, 11, whi[6])
    c.px(26, 10, whi[6])
    # Loose parchment note (x=35..39, y=12..15)
    c.rect(35, 12, 39, 15, cre[5])
    c.hline(35, 38, 12, cre[6])
    c.hline(36, 38, 14, sto[3])

    # Right Station: Open Sapphire-Bound Grimoire (x=48..56, y=10..16)
    c.rect(48, 10, 56, 16, nav[1])
    c.rect(49, 10, 51, 15, cre[5])
    c.rect(53, 10, 55, 15, cre[6])
    c.vline(52, 10, 15, cre[2])
    c.frame(53, 11, 55, 13, blu[3])  # arcane diagram square
    c.hline(49, 51, 12, sto[3])
    c.hline(49, 51, 14, sto[3])

    # Twin Iconic Emerald Glass Banker's Lamps (cx=19 and cx=44, y=2..11)
    for lx in (19, 44):
        # Stepped brass pedestal base
        c.hline(lx - 2, lx + 2, 11, dkw[1])
        c.hline(lx - 2, lx + 2, 10, yel[3])
        c.hline(lx - 1, lx + 1, 9, yel[5])
        # Brass twin yoke stem arms
        c.vline(lx - 1, 6, 9, yel[4])
        c.vline(lx + 1, 6, 9, yel[2])
        # Cylindrical Emerald Cased-Glass Shade (lx-4..lx+4, y=2..6)
        c.rect(lx - 4, 2, lx + 4, 6, grn[0])
        c.rect(lx - 3, 3, lx + 3, 5, grn[2])
        c.hline(lx - 3, lx + 2, 3, grn[4])  # top emerald glass curve
        c.hline(lx - 2, lx, 3, grn[5])      # crisp glass specular highlight
        c.px(lx - 3, 4, grn[3])
        # Brass end caps on shade
        c.vline(lx - 4, 3, 5, yel[4])
        c.vline(lx + 4, 3, 5, yel[3])
        # Warm glowing bulb slit underneath emerald shade
        c.hline(lx - 3, lx + 3, 6, yel[5])
        c.hline(lx - 1, lx + 1, 6, cre[6])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-lib-scroll-rack (3x3 = 48x48, Class A)
# Pigeonhole wooden archive cabinet stuffed with rolled parchment scrolls
# tied in red and blue ribbons.
# ---------------------------------------------------------------------------
def make_lib_scroll_rack() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    cre = R["cream"]
    stw = R["straw"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 46, 46, asp[0])
    c.hline(5, 45, 47, asp[1])

    # Main Oak Archive Cabinet Carcass (x=2..45, y=4..44)
    c.rect(2, 4, 45, 44, dkw[0])

    # True 3/4 Top Deck (x=3..44, y=5..11 -> flat oak roof plane + loose scrolls atop!)
    c.rect(3, 5, 44, 10, wod[4])
    c.hline(3, 44, 5, ced[4])
    c.hline(3, 44, 8, wod[3])

    # Loose Rolled Scrolls & Leather Scroll Tube resting on the flat 3/4 top plane (y=3..9)
    # Left top scroll pair (x=7..18, y=5..8)
    c.rect(8, 5, 18, 7, cre[5])
    c.hline(8, 18, 5, cre[6])
    c.hline(8, 18, 8, stw[2])
    c.rect(7, 6, 8, 7, stw[3])   # spiral scroll end
    c.px(7, 6, cre[6])
    c.vline(13, 5, 8, red[3])    # crimson ribbon tie
    c.px(13, 5, red[4])
    # Right top leather scroll cylinder + parchment scroll (x=29..40, y=5..8)
    c.rect(29, 5, 38, 7, cha[3])
    c.hline(30, 37, 5, cha[5])
    c.vline(29, 5, 7, yel[4])    # brass tube cap
    c.vline(38, 5, 7, yel[3])
    c.rect(32, 7, 41, 9, cre[5])
    c.vline(36, 7, 9, blu[3])    # sapphire ribbon tie

    # Molded Front Cornice & Brass Archive Plaque (y=11..13)
    c.hline(1, 46, 11, ced[5])
    c.hline(1, 46, 12, wod[3])
    c.hline(2, 45, 13, dkw[0])
    # Brass nameplate centered on cornice
    c.rect(19, 11, 28, 12, yel[3])
    c.hline(20, 27, 11, yel[5])

    # Outer Carved Oak Side Stiles (x=2..4 and x=42..45)
    c.rect(2, 13, 4, 39, wod[3])
    c.vline(2, 13, 39, dkw[1])
    c.vline(3, 13, 39, ced[4])
    c.rect(42, 13, 45, 39, wod[2])
    c.vline(43, 13, 39, ced[3])
    c.vline(45, 13, 39, dkw[0])

    # 6 Columns x 4 Rows = 24 Pigeonhole Cubbies (x=5..41, y=14..38)
    # Vertical dividers at x = 5, 11, 17, 23, 29, 35, 41 -> 5px cubby widths
    # Horizontal dividers at y = 14, 20, 26, 32, 38 -> 5px cubby heights
    c.rect(5, 14, 41, 38, dkw[0])
    for vx in range(5, 42, 6):
        c.vline(vx, 14, 38, wod[3])
    for hy in range(14, 39, 6):
        c.hline(5, 41, hy, ced[4] if hy > 14 else wod[2])

    # Populate all 24 cubbies with varied rolled parchment scrolls & red/blue ribbons!
    patterns = [
        # (mode, is_red)
        (0, True),  (1, False), (0, False), (2, True),  (0, True),  (1, False),
        (1, True),  (0, False), (2, False), (0, True),  (1, True),  (0, False),
        (0, False), (2, True),  (0, True),  (1, False), (0, False), (2, True),
        (2, False), (0, True),  (1, True),  (0, False), (2, False), (0, True),
    ]
    for row in range(4):
        cy0 = 15 + row * 6
        for col in range(6):
            cx0 = 6 + col * 6
            mode, is_red = patterns[row * 6 + col]
            rib = red if is_red else blu
            if mode == 0:
                # Plump protruding parchment scroll angled slightly forward-left with ribbon knot & tag
                c.rect(cx0 + 1, cy0 + 1, cx0 + 4, cy0 + 3, cre[4])
                c.hline(cx0 + 1, cx0 + 4, cy0 + 1, cre[6])
                # Spiral parchment end-face (3x3)
                c.rect(cx0, cy0 + 2, cx0 + 2, cy0 + 4, cre[5])
                c.px(cx0, cy0 + 2, cre[6])
                c.px(cx0 + 1, cy0 + 3, stw[2])  # dark spiral core
                # Ribbon band + hanging tail
                c.vline(cx0 + 3, cy0 + 1, cy0 + 3, rib[3])
                c.px(cx0 + 3, cy0 + 1, rib[4])
                c.px(cx0 + 3, cy0 + 4, rib[2])
            elif mode == 1:
                # Twin slim scrolls nested side-by-side inside one cubbyhole
                # Upper-left scroll
                c.rect(cx0, cy0 + 1, cx0 + 1, cy0 + 3, cre[5])
                c.px(cx0, cy0 + 1, cre[6])
                c.px(cx0 + 1, cy0 + 2, stw[2])
                c.px(cx0 + 2, cy0 + 1, red[4])
                # Lower-right scroll
                c.rect(cx0 + 2, cy0 + 2, cx0 + 4, cy0 + 4, stw[4])
                c.px(cx0 + 2, cy0 + 2, cre[5])
                c.px(cx0 + 3, cy0 + 3, stw[1])
                c.px(cx0 + 4, cy0 + 2, blu[4])
                # Tiny white catalog slip hanging over lip
                c.px(cx0 + 1, cy0 + 4, whi[6])
            else:
                # Aged golden vellum scroll with wax seal / hanging ribbon over shelf edge
                c.rect(cx0, cy0 + 1, cx0 + 3, cy0 + 3, stw[4])
                c.hline(cx0, cx0 + 3, cy0 + 1, stw[5])
                c.rect(cx0 + 2, cy0 + 2, cx0 + 4, cy0 + 4, cre[5])
                c.px(cx0 + 3, cy0 + 3, stw[2])  # spiral eye
                c.px(cx0 + 1, cy0 + 2, rib[4])  # ribbon/wax seal
                c.px(cx0 + 1, cy0 + 3, rib[3])
                c.px(cx0 + 1, cy0 + 5, rib[3])  # tiny ribbon tail draping onto shelf lip!

    # Lower Archive Map-Drawer Plinth & Bracket Feet (y=39..45)
    c.hline(2, 45, 39, ced[4])
    c.rect(2, 40, 45, 44, wod[3])
    for dx0, dx1 in ((5, 22), (25, 42)):
        c.frame(dx0, 40, dx1, 43, dkw[1])
        c.hline(dx0 + 1, dx1 - 1, 40, ced[4])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 42, yel[4])  # brass cup handle
        c.px(mx, 41, yel[5])
    # Bracket feet
    c.rect(7, 44, 20, 44, dkw[0])
    c.rect(27, 44, 40, 44, dkw[0])
    for fx0, fx1 in ((2, 6), (21, 26), (41, 45)):
        c.hline(fx0, fx1, 44, wod[2])
        c.hline(fx0, fx1, 45, dkw[0])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-lib-chain-lect (2x2 = 32x32, Class A)
# Heavy stone lectern holding an oversized iron-clasped grimoire tethered
# by steel chains.
# ---------------------------------------------------------------------------
def make_lib_chain_lect() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    kur = R["kuro"]
    mpl = R["maple"]
    red = R["red"]
    yel = R["yellow"]
    cre = R["cream"]
    stw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.0, 28.5, 11.5, 2.6, asp[0])
    c.hline(7, 25, 30, asp[1])

    # Stepped Octagonal Carved Stone Plinth Base (x=6..25, y=24..29)
    c.rect(6, 26, 25, 29, pav[0])
    c.rect(7, 26, 24, 28, con[3])
    c.hline(7, 23, 26, con[5])   # sunlit lower plinth step
    c.vline(24, 26, 28, con[1])  # shaded right bevel
    c.rect(8, 24, 23, 25, con[4])
    c.hline(9, 22, 24, con[5])   # sunlit upper plinth step
    c.px(8, 25, pav[1])
    c.px(23, 25, pav[0])

    # Fluted Gothic Stone Pedestal Shaft (x=10..21, y=17..23)
    c.rect(10, 17, 21, 23, pav[0])
    c.rect(11, 17, 20, 23, con[3])
    c.vline(11, 17, 23, con[5])  # sunlit left stone rib
    c.vline(20, 17, 23, con[1])  # shaded right stone rib
    # Recessed gothic trefoil arch on pedestal front
    c.rect(13, 18, 18, 23, pav[1])
    c.vline(15, 19, 23, con[3])
    c.vline(16, 19, 23, pav[2])

    # Slanted Heavy Stone Lectern Book-Rest Slab (x=3..28, y=5..17)
    c.rect(3, 6, 28, 16, pav[0])
    c.rect(4, 6, 27, 15, con[4])
    c.hline(4, 27, 15, con[5])   # raised stone book-stop ledge lip
    c.hline(4, 27, 16, con[2])   # front carved stone fascia
    c.hline(5, 26, 17, pav[0])   # under-slab shadow

    # Oversized Iron-Clasped Forbidden Grimoire resting on the 3/4 slanted lectern (x=5..26, y=3..15)
    # Dark charred-crimson leather cover (3/4 top face y=3..11)
    c.rect(5, 3, 26, 14, kur[0])
    c.rect(6, 4, 25, 11, mpl[2])
    c.hline(6, 24, 4, mpl[4])    # sunlit top edge of cover
    c.vline(6, 4, 11, mpl[4])    # sunlit left spine/edge
    c.rect(7, 5, 24, 10, mpl[1]) # recessed inner cover field
    c.frame(8, 5, 23, 10, mpl[3])

    # Heavy Wrought-Iron & Steel Corner Bosses on all 4 corners of cover
    for cx0, cy0 in ((5, 3), (24, 3), (5, 10), (24, 10)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, stl[4])
        c.px(cx0, cy0, stl[6])
        c.px(cx0 + 2, cy0 + 1, stl[2])

    # Arcane Forbidden Boss Medallion embossed in center of cover (x=13..18, y=6..9)
    c.rect(13, 6, 18, 9, yel[3])
    c.hline(14, 17, 6, yel[5])
    c.rect(14, 7, 17, 8, red[4])  # glowing ruby ward eye
    c.px(15, 7, red[5])

    # Compressed Aged Vellum Page Block along front 3/4 thickness (y=12..14)
    c.rect(6, 12, 25, 13, cre[4])
    c.hline(7, 24, 12, cre[5])
    c.hline(7, 24, 13, stw[3])
    c.hline(6, 25, 14, mpl[1])    # lower leather back cover edge

    # Twin Chunky Wrought-Iron Lock Clasps clamping the forbidden tome shut (x=10..12 & x=19..21)
    for lx in (10, 19):
        c.rect(lx, 10, lx + 2, 15, kur[1])
        c.vline(lx + 1, 10, 14, stl[5])
        c.px(lx + 1, 12, yel[5])  # brass lock pin

    # Heavy Tethered Steel Chains linking grimoire iron rings down to plinth anchor bolts!
    # Iron anchor shackles bolted to stone plinth
    c.rect(6, 26, 8, 27, stl[2])
    c.px(7, 26, stl[5])
    c.rect(23, 26, 25, 27, stl[2])
    c.px(24, 26, stl[5])

    # Left draping steel chain links
    left_chain = [
        (4, 11, True), (3, 12, False), (3, 13, True), (2, 14, False),
        (2, 16, True), (3, 17, False), (3, 19, True), (4, 20, False),
        (4, 22, True), (5, 23, False), (6, 25, True),
    ]
    for cx, cy, hi in left_chain:
        c.px(cx, cy, stl[5] if hi else stl[2])
        c.px(cx + 1, cy, kur[1] if hi else stl[4])

    # Right draping steel chain links
    right_chain = [
        (27, 11, True), (28, 12, False), (28, 13, True), (29, 14, False),
        (29, 16, True), (28, 17, False), (28, 19, True), (27, 20, False),
        (27, 22, True), (26, 23, False), (25, 25, True),
    ]
    for cx, cy, hi in right_chain:
        c.px(cx, cy, stl[4] if hi else kur[1])
        c.px(cx - 1, cy, stl[6] if hi else stl[2])

    # Center chain loop hanging between the two clasps across the front stone lip
    for cx, cy, col in [
        (12, 16, stl[4]), (13, 17, stl[2]), (14, 18, stl[5]), (15, 18, kur[1]),
        (16, 18, stl[5]), (17, 18, stl[2]), (18, 17, stl[5]), (19, 16, stl[3]),
    ]:
        c.px(cx, cy, col)

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-lib-book-pile (2x2 = 32x32, Class A)
# Teetering stacks of thick antique spellbooks, parchment notes, and a brass
# magnifying glass.
# ---------------------------------------------------------------------------
def make_lib_book_pile() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    mpl = R["maple"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    tel = R["teal"]
    yel = R["yellow"]
    cre = R["cream"]
    stw = R["straw"]
    gls = R["glass"]
    whi = R["white"]
    sto = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadow beneath both stacks & dropped front note
    c.rect(3, 27, 30, 29, asp[0])
    c.hline(4, 29, 30, asp[1])

    # Helper to draw a stacked horizontal book in 3/4 view (spine on left, fore-edge pages on right/front)
    def draw_stacked_tome(
        x0: int, x1: int, y0: int, y1: int,
        ramp: list[tuple[int, int, int, int]],
        show_top: bool = False,
    ) -> None:
        c.rect(x0, y0, x1, y1, dkw[0])
        if show_top:
            # Full 3/4 visible top cover + front page block
            c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 3, ramp[3])
            c.hline(x0 + 1, x1 - 1, y0 + 1, ramp[4])
            c.vline(x0 + 1, y0 + 1, y1 - 2, ramp[4])
            # Cream fore-edge pages on front 2 rows
            c.hline(x0 + 3, x1 - 1, y1 - 2, cre[5])
            c.hline(x0 + 3, x1 - 1, y1 - 1, stw[3])
            # Spine curve on left
            c.rect(x0 + 1, y1 - 2, x0 + 2, y1 - 1, ramp[2])
            c.hline(x0 + 1, x1 - 1, y1, ramp[1])
        else:
            # Layered book slice in stack: thin 1px visible upper ledge + spine + page fore-edge
            c.hline(x0 + 1, x1 - 1, y0, ramp[4])
            # Rounded ribbed leather spine on left 4px
            c.rect(x0 + 1, y0 + 1, x0 + 4, y1 - 1, ramp[3])
            c.vline(x0 + 1, y0 + 1, y1 - 1, ramp[4])
            c.vline(x0 + 3, y0 + 1, y1 - 1, yel[4])  # gold spine band!
            # Compressed parchment page block along right/front
            c.rect(x0 + 5, y0 + 1, x1 - 1, y1 - 1, cre[4])
            c.hline(x0 + 5, x1 - 1, y0 + 1, cre[5])
            if y1 - y0 >= 4:
                c.hline(x0 + 5, x1 - 1, y1 - 1, stw[3])
            c.hline(x0 + 1, x1 - 1, y1, ramp[1])

    # --- Right Shorter Stack (3 wide antique spellbooks: x=16..29, y=13..28) ---
    draw_stacked_tome(16, 29, 24, 28, wod, show_top=False)
    draw_stacked_tome(17, 28, 20, 24, tel, show_top=False)
    draw_stacked_tome(16, 29, 13, 20, nav, show_top=True)

    # Parchment study sheet resting diagonally atop the right stack (x=18..27, y=14..18)
    c.rect(19, 14, 27, 17, cre[5])
    c.hline(19, 26, 14, cre[6])
    c.px(18, 15, cre[5])
    c.hline(20, 25, 16, sto[3])

    # Gleaming Brass Magnifying Glass resting atop the parchment & navy tome (x=19..29, y=13..22)
    # Lens rim centered around (22, 16)
    c.rect(20, 14, 24, 18, yel[3])
    c.hline(21, 23, 13, yel[5])
    c.hline(21, 23, 19, yel[2])
    c.vline(19, 15, 17, yel[5])
    c.vline(25, 15, 17, yel[2])
    # Cyan translucent magnifying glass lens
    c.rect(20, 15, 24, 17, gls[4])
    c.hline(21, 23, 14, gls[5])
    c.hline(21, 23, 18, gls[3])
    c.px(21, 15, whi[6])         # crisp lens glint
    c.px(22, 15, gls[6])
    # Turned brass & darkwood handle extending to bottom-right (25,18 -> 29,22)
    c.px(25, 18, yel[4])
    c.px(26, 19, dkw[2])
    c.px(27, 19, cha[4])
    c.px(27, 20, dkw[1])
    c.px(28, 20, cha[4])
    c.px(28, 21, dkw[1])
    c.px(29, 21, yel[4])         # brass pommel tip

    # --- Left Tall Teetering Stack (6 thick spellbooks shifting 1-2px per tier!) ---
    draw_stacked_tome(3, 17, 24, 28, grn, show_top=False)
    draw_stacked_tome(4, 18, 20, 24, blu, show_top=False)
    # Loose parchment bookmark sticking out right of book 2
    c.hline(17, 19, 22, cre[6])
    draw_stacked_tome(2, 16, 16, 20, red, show_top=False)
    # Red silk ribbon tail draping down
    c.vline(11, 19, 22, red[4])
    draw_stacked_tome(4, 17, 12, 16, cha, show_top=False)
    # Parchment slip sticking out left of book 5
    c.rect(1, 10, 4, 11, cre[5])
    c.px(1, 10, cre[6])
    draw_stacked_tome(4, 18, 9, 12, nav, show_top=False)

    # Top Spellbook #6 (x=2..16, y=2..9) — full 3/4 ornate burgundy cover with gold emblem!
    draw_stacked_tome(2, 16, 2, 9, mpl, show_top=True)
    # Gold corner clasps & central arcane diamond on top cover (y=3..6)
    c.px(3, 3, yel[5])
    c.px(15, 3, yel[4])
    c.px(3, 6, yel[5])
    c.px(15, 6, yel[4])
    c.hline(8, 10, 4, yel[5])
    c.hline(8, 10, 5, yel[3])
    c.px(9, 4, cre[6])

    # Loose dropped parchment note on floor in front (x=9..15, y=28..30)
    c.rect(9, 28, 15, 30, cre[5])
    c.hline(9, 14, 28, cre[6])
    c.hline(10, 13, 29, sto[3])
    c.hline(10, 15, 30, sto[2])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-lib-card-cat (3x2 = 48x32, Class A)
# Multi-drawer oak card catalog chest with tiny brass label pulls and index
# ledger on top.
# ---------------------------------------------------------------------------
def make_lib_card_cat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    cre = R["cream"]
    whi = R["white"]
    mpl = R["maple"]
    red = R["red"]
    blu = R["blue"]
    tel = R["teal"]
    sto = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 46, 30, asp[0])
    c.hline(4, 45, 31, asp[1])

    # Main Oak Card Catalog Chest Carcass (x=1..46, y=4..27)
    c.rect(1, 4, 46, 27, dkw[0])

    # True 3/4 Flat Oak Top Plane (x=2..45, y=5..12 -> 8px flat top + cornice lip = 9px)
    c.rect(2, 5, 45, 11, wod[4])
    c.hline(2, 45, 5, ced[4])
    c.vline(2, 5, 11, ced[4])
    c.hline(2, 45, 8, wod[3])    # oak top board seam
    c.hline(1, 46, 12, ced[5])   # bright sunlit front edge lip
    c.hline(1, 46, 13, dkw[0])   # under-lip overhang shadow

    # --- Open Index Ledger Book on Left-Center of Top Plane (x=6..21, y=3..10) ---
    c.rect(6, 3, 21, 10, mpl[1])
    c.rect(7, 4, 13, 9, cre[5])   # left ruled page
    c.rect(15, 4, 20, 9, cre[6])  # sunlit right ruled page
    c.vline(14, 4, 9, cre[2])     # spine crease
    for ly in (5, 7, 8):
        c.hline(8, 12, ly, sto[3])
        c.hline(16, 19, ly, sto[3])
    # Colored alphabetical thumb-tabs along right edge of ledger
    c.px(21, 4, red[4])
    c.px(21, 6, yel[4])
    c.px(21, 8, blu[4])
    # Gold ribbon bookmark hanging over front lip of chest!
    c.vline(13, 10, 13, yel[4])
    c.px(13, 11, yel[5])

    # --- Open Oak Index-Card Sorting Tray & Brass Stamp Holder on Top Right (x=28..42, y=3..10) ---
    c.rect(28, 4, 37, 10, dkw[1])
    c.frame(28, 4, 37, 10, wod[3])
    c.hline(28, 37, 10, ced[4])
    # Packed upright white index cards & colored divider tabs inside tray
    c.rect(29, 3, 36, 8, cre[5])
    c.hline(29, 36, 3, whi[6])
    c.hline(29, 36, 5, cre[3])
    c.hline(29, 36, 7, whi[6])
    c.px(31, 3, red[4])          # red category tab
    c.px(34, 5, tel[4])          # teal category tab
    # Small brass pen/stamp stand beside tray (x=39..42, y=5..9)
    c.rect(39, 7, 42, 9, yel[3])
    c.hline(39, 41, 7, yel[5])
    c.vline(40, 4, 7, dkw[2])
    c.px(40, 4, yel[5])

    # Outer Side Stiles (x=1..2 and x=45..46, y=13..26)
    c.vline(2, 13, 26, ced[4])
    c.vline(45, 13, 26, wod[3])

    # 6 Columns x 3 Rows = 18 Miniature Card-Catalog Drawers (x=4..44, y=14..24)
    # Each drawer is 6px wide x 3px tall, separated by 1px dark oak frame grid
    for row in range(3):
        dy0 = 14 + row * 4
        for col in range(6):
            dx0 = 4 + col * 7
            if row == 1 and col == 3:
                # One drawer pulled slightly open by 1px revealing white index cards!
                c.hline(dx0, dx0 + 5, dy0, whi[6])
                c.hline(dx0, dx0 + 5, dy0 + 1, ced[5])
                c.rect(dx0, dy0 + 2, dx0 + 5, dy0 + 3, wod[4])
                c.px(dx0 + 1, dy0 + 2, yel[4])
                c.px(dx0 + 4, dy0 + 2, yel[3])
                c.hline(dx0 + 2, dx0 + 3, dy0 + 2, cre[6])
                c.hline(dx0 + 2, dx0 + 3, dy0 + 3, yel[4])
            else:
                # Drawer oak face
                c.hline(dx0, dx0 + 5, dy0, ced[4])
                c.rect(dx0, dy0 + 1, dx0 + 5, dy0 + 2, wod[4])
                c.vline(dx0 + 5, dy0, dy0 + 2, wod[2])
                # Miniature brass label-holder frame + 2px ivory card label + pull
                c.px(dx0 + 1, dy0 + 1, yel[4])
                c.px(dx0 + 4, dy0 + 1, yel[3])
                c.hline(dx0 + 2, dx0 + 3, dy0 + 1, cre[6])  # tiny white index label!
                c.hline(dx0 + 2, dx0 + 3, dy0 + 2, yel[4])  # brass finger pull

    # Molded Base Apron & 4 Stout Oak Feet (y=25..29)
    c.hline(1, 46, 25, ced[4])
    c.hline(1, 46, 26, wod[2])
    for fx0, fx1 in ((2, 6), (15, 18), (29, 32), (41, 45)):
        c.rect(fx0, 27, fx1, 29, wod[3])
        c.hline(fx0, fx1, 29, dkw[0])
        c.px(fx0 + 1, 27, ced[4])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-lib-librarian-d (4x2 = 64x32, Class A)
# Curved mahogany librarian reception desk with date stamp, ledger book, and
# stacked returns.
# ---------------------------------------------------------------------------
def make_lib_librarian_d() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dkw = R["darkwood"]
    cha = R["cha"]
    bri = R["brick"]
    yel = R["yellow"]
    stl = R["steel"]
    grn = R["green"]
    red = R["red"]
    blu = R["blue"]
    mpl = R["maple"]
    cre = R["cream"]
    whi = R["white"]
    sto = R["stone"]
    ora = R["orange"]
    asp = R["asphalt"]

    def bow(x: int) -> int:
        u = abs(x - 31.5) / 28.5
        return int(round(4.0 * max(0.0, 1.0 - u * u)))

    # Draw curved bow-front desk column by column across x=3..60
    panel_dividers = {3, 4, 12, 21, 31, 42, 51, 59, 60}
    brass_stud_xs = {12, 21, 31, 42, 51}

    for x in range(3, 61):
        b = bow(x)
        y_rear = 3 + b       # inner concave librarian edge (3..7)
        y_lip = 13 + b       # front convex counter edge (13..17 -> 11px deep 3/4 top!)
        y_bot = 25 + b       # curved plinth base (25..29 -> 12px front elevation!)

        # Curved ground contact shadow
        c.px(x + 1, min(31, y_bot + 1), asp[0])
        c.px(x + 1, min(31, y_bot + 2), asp[1])

        # Cylindrical 3D lighting across convex mahogany curve (top-left daylight)
        if x < 20:
            top_col, face_col, rec_col = cha[5], cha[4], cha[2]
        elif x < 44:
            top_col, face_col, rec_col = cha[4], cha[3], cha[1]
        else:
            top_col, face_col, rec_col = cha[3], cha[2], dkw[1]

        # 3/4 Curved Mahogany Countertop (y_rear .. y_lip)
        c.px(x, y_rear, dkw[1])
        c.vline(x, y_rear + 1, y_lip - 1, top_col)
        c.px(x, y_rear + 1, cha[5] if x < 45 else cha[4])  # rear inner bevel
        if (x + b) % 7 == 0 and 5 < x < 58:
            c.px(x, y_rear + 4, cha[3] if x < 35 else cha[2])  # mahogany grain
        c.px(x, y_lip, cha[6] if x < 46 else cha[5])       # bright curved front bullnose
        c.px(x, y_lip + 1, dkw[0])                         # under-counter overhang shadow

        # Curved Front Gothic Wainscoting Elevation (y_lip+2 .. y_bot)
        if x in (3, 60):
            c.vline(x, y_rear, y_bot, dkw[0])
        elif x in panel_dividers:
            c.vline(x, y_lip + 2, y_bot - 2, face_col)
            if x in brass_stud_xs:
                c.px(x, y_lip + 3, yel[4])                 # brass pilaster rosette stud
        else:
            # Recessed gothic mahogany panel
            c.px(x, y_lip + 2, face_col)
            c.vline(x, y_lip + 3, y_bot - 3, rec_col)
            if (x - 1) in panel_dividers:
                c.vline(x, y_lip + 3, y_bot - 3, dkw[0])   # left inner panel shadow
            elif (x + 1) in panel_dividers:
                c.vline(x, y_lip + 3, y_bot - 3, face_col) # right inner panel catchlight
            c.px(x, y_bot - 2, face_col)

        # Gleaming curved brass kick-rail & dark mahogany plinth toe
        c.px(x, y_bot - 1, yel[4] if x < 36 else yel[3])
        c.px(x, y_bot, dkw[0])

    # Inset dark emerald leather librarian desk blotter in center curve (x=22..40, y=9..15)
    for bx in range(22, 41):
        bb = bow(bx)
        c.vline(bx, 6 + bb, 11 + bb, grn[1])
        c.px(bx, 6 + bb, grn[0])
        c.px(bx, 11 + bb, grn[2])

    # 1. Center: Open Circulation Ledger Book (x=25..36, y=9..15) + Quill
    c.rect(25, 9, 36, 15, mpl[1])
    c.rect(26, 10, 30, 14, cre[5])
    c.rect(32, 10, 35, 14, cre[6])
    c.vline(31, 10, 14, cre[2])
    c.hline(27, 29, 11, sto[3])
    c.hline(27, 29, 13, sto[3])
    c.hline(33, 34, 11, sto[3])
    c.hline(33, 34, 13, red[3])  # red overdue stamp mark!
    # Feather quill in brass holder (x=38..40, y=8..13)
    c.px(38, 13, yel[4])
    c.px(38, 12, whi[5])
    c.px(39, 10, whi[6])
    c.px(39, 11, whi[6])
    c.px(40, 9, whi[6])

    # 2. Left-Center: Librarian Date Stamp & Crimson Ink Pad (x=14..20, y=6..13)
    # Stamp ink pad tray (x=14..17, y=10..12)
    c.rect(14, 10, 17, 12, stl[2])
    c.hline(15, 16, 11, red[3])
    # Upright turned-handle rubber date stamp (x=18..20, y=6..12)
    c.rect(18, 10, 20, 12, stl[4])
    c.px(18, 10, stl[5])
    c.px(19, 9, yel[4])          # brass ferrule
    c.vline(19, 6, 8, dkw[2])    # vertical wood stamp handle
    c.px(18, 6, bri[4])
    c.px(19, 6, cha[6])

    # 3. Right-Center: Brass Service Call Bell (x=42..44, y=11..13)
    c.hline(42, 44, 13, stl[2])
    c.hline(42, 44, 12, yel[4])
    c.px(43, 11, yel[5])

    # 4. Right Wing: Neat Stack of Returned Spellbooks with White Due-Date Slips (x=47..56, y=4..11)
    # Bottom returned emerald tome
    c.rect(47, 9, 56, 11, grn[2])
    c.hline(48, 55, 10, cre[5])
    # Middle returned crimson tome
    c.rect(48, 7, 56, 9, red[2])
    c.hline(49, 55, 8, cre[4])
    c.hline(46, 48, 8, whi[6])   # protruding white return slip!
    # Top returned sapphire tome (showing 3/4 cover)
    c.rect(47, 4, 55, 7, blu[3])
    c.hline(48, 54, 4, blu[4])
    c.hline(48, 54, 6, cre[5])
    c.px(51, 5, yel[4])

    # 5. Left Wing: Small Brass Candlestick Lamp (x=7..10, y=4..9)
    c.hline(7, 10, 9, yel[3])
    c.hline(8, 9, 8, yel[5])
    c.vline(8, 6, 7, cre[6])
    c.px(8, 4, yel[5])           # candle flame
    c.px(8, 5, ora[4])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-lib-iron-gate (3x3 = 48x48, Class A)
# Ornate spiked wrought-iron barrier fence with brass padlock guarding the
# restricted aisle.
# ---------------------------------------------------------------------------
def make_lib_iron_gate() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    pav = R["pavement"]
    yel = R["yellow"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 44, 46, 46, asp[0])
    c.hline(4, 45, 47, asp[1])

    # Carved Stone Threshold Curb across the Restricted Section aisle (x=3..44, y=40..44)
    c.rect(3, 40, 44, 44, pav[0])
    c.rect(4, 40, 43, 42, con[4])
    c.hline(4, 43, 40, con[5])   # sunlit stone sill top edge
    c.hline(4, 43, 43, con[2])   # stone curb front face
    for jx in (15, 32):
        c.vline(jx, 40, 43, con[2])
    c.px(24, 41, kur[0])         # iron drop-bolt socket in stone sill

    # --- Wrought-Iron Fence Panels & Center Arched Double Gate (x=10..37) ---
    def arch_y(x: int) -> int:
        if x <= 14 or x >= 33:
            return 15
        # Gothic pointed arch peaking at center x=23..24 (y=7)
        d = min(abs(x - 23), abs(x - 24))  # 0..9
        table = [7, 8, 9, 10, 11, 12, 13, 14, 14, 15]
        return table[min(d, 9)]

    # Lower & Middle Horizontal Wrought-Iron Rails (2px thick for 3/4 top + front depth)
    for ry in (27, 38):
        c.hline(10, 22, ry, stl[4])
        c.hline(10, 22, ry + 1, kur[1])
        c.hline(25, 37, ry, stl[4])
        c.hline(25, 37, ry + 1, kur[1])

    # Decorative Wrought-Iron C-Scroll Rings nestled between lower bars (y=33..36)
    for rx in (12, 18, 29, 34):
        c.frame(rx, 34, rx + 1, 36, kur[2])
        c.px(rx, 34, stl[3])

    # Sweeping Gothic Pointed Arch Upper Rail (2px thick)
    for x in range(10, 38):
        if x in (23, 24):
            continue
        ay = arch_y(x)
        c.px(x, ay, stl[4])
        c.px(x, ay + 1, kur[1])
        if 15 <= x <= 32:
            c.px(x, ay + 4, stl[3])  # secondary inner gothic arch band!

    # Vertical Spiked Wrought-Iron Pickets & Meeting Gate Stiles
    # Transparent gaps remain between bars so floor shows cleanly through!
    picket_xs = [11, 14, 16, 19, 22, 25, 28, 31, 33, 36]
    for bx in picket_xs:
        ay = arch_y(bx)
        # Vertical bar from arch down to stone sill
        c.vline(bx, ay - 3, 40, stl[4] if bx not in (22, 25) else stl[5])
        if bx in (14, 16, 22, 25, 31, 33):
            # Thicker 2px structural gate frame stiles
            side_x = bx + 1 if bx in (16, 22, 33) else bx - 1
            c.vline(side_x, ay, 40, kur[1])
        # Sharp Silver-Tipped Fleur-de-Lis Spearhead Finial above arch!
        c.px(bx, ay - 4, stl[6])
        c.px(bx, ay - 3, stl[5])
        c.px(bx - 1, ay - 2, stl[3])
        c.px(bx + 1, ay - 2, kur[2])

    # Tall central gothic spire finial at arch apex (x=23..24, y=2..7)
    c.vline(23, 3, 8, stl[5])
    c.vline(24, 3, 8, kur[2])
    c.px(23, 2, stl[6])
    c.px(22, 4, stl[4])
    c.px(25, 4, kur[2])

    # Heavy Iron Gate Hinges linking gate leaves (x=16, 31) to side stiles
    for hy in (19, 35):
        c.hline(14, 17, hy, stl[4])
        c.px(15, hy, yel[4])
        c.hline(30, 33, hy, stl[4])
        c.px(32, hy, yel[4])

    # Forbidden Section Crimson Crest Medallion mounted above lock (x=21..26, y=16..20)
    c.rect(21, 16, 26, 20, kur[0])
    c.frame(21, 16, 26, 20, yel[3])
    c.hline(22, 25, 16, yel[5])
    c.rect(22, 17, 25, 19, red[3])
    c.px(23, 17, red[5])

    # Heavy Steel Chain & Oversized Gleaming Brass Padlock locking the center gate! (x=20..27, y=23..32)
    # Chain loop wrapped tightly around center stiles x=22..25
    c.hline(20, 27, 24, stl[5])
    c.hline(20, 27, 25, kur[1])
    c.px(21, 23, stl[4])
    c.px(26, 23, stl[3])
    # Steel padlock shackle
    c.vline(22, 25, 27, stl[5])
    c.vline(25, 25, 27, stl[3])
    c.hline(23, 24, 24, stl[6])
    # Oversized Brass Padlock Body (x=21..26, y=27..32)
    c.rect(21, 27, 26, 32, yel[1])
    c.rect(21, 27, 25, 31, yel[4])
    c.hline(21, 25, 27, yel[5])  # sunlit brass top bevel
    c.vline(21, 27, 31, yel[5])  # sunlit brass left bevel
    # Dark keyhole slot in center of padlock
    c.px(23, 29, kur[0])
    c.px(24, 29, kur[0])
    c.px(23, 30, kur[0])

    # --- Flanking Gothic Iron-Capped Pier Posts (x=2..9 and x=38..45, y=4..44) ---
    for px0, px1 in ((2, 9), (38, 45)):
        # Main square post shaft (y=11..44)
        c.rect(px0, 11, px1, 44, kur[0])
        # True 3/4 Visible Flat Iron-Stone Cap (y=11..16 -> 6px flat top surface!)
        c.rect(px0 + 1, 12, px1 - 1, 15, ibu[4])
        c.hline(px0 + 1, px1 - 1, 12, ibu[5])
        c.hline(px0, px1, 16, ibu[6])  # crisp protruding front cap lip
        c.hline(px0, px1, 17, kur[0])  # under-cap overhang shadow
        # Gothic fluted post front elevation (y=18..43)
        c.rect(px0 + 1, 18, px1 - 1, 43, kur[2])
        c.vline(px0 + 1, 18, 43, stl[4])  # sunlit left bevel
        c.vline(px0 + 3, 20, 41, kur[0])  # recessed gothic slot
        c.vline(px0 + 4, 20, 41, kur[0])
        # Brass collar bands & plinth base
        c.hline(px0 + 1, px1 - 1, 19, yel[4])
        c.hline(px0 + 1, px1 - 1, 39, yel[3])
        c.rect(px0, 42, px1, 44, kur[1])
        c.hline(px0 + 1, px1 - 1, 42, stl[3])
        # Ornate Wrought-Iron Spire Finial mounted atop the 3/4 flat cap (y=4..13)
        mx = (px0 + px1) // 2
        c.rect(mx - 1, 11, mx + 2, 13, kur[1])
        c.hline(mx, mx + 1, 10, yel[4])
        c.vline(mx, 4, 9, stl[5])
        c.vline(mx + 1, 5, 9, kur[2])
        c.px(mx - 1, 7, stl[4])
        c.px(mx + 2, 7, kur[2])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-lib-parchment-dc (2x1 = 32x16, Class C, decal=True)
# Walkable decal of dropped parchment notes, quill feather, and wax seal scraps.
# ---------------------------------------------------------------------------
def make_lib_parchment_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    cre = R["cream"]
    stw = R["straw"]
    wod = R["wood"]
    sto = R["stone"]
    red = R["red"]
    blu = R["blue"]
    whi = R["white"]
    cwh = R["coolwhite"]
    ink = R["ink"]

    # 1. Main Dropped Parchment Note Sheet on left (x=2..14, y=2..11)
    # Soft 1px contact rim on bottom-right only (no floor background!)
    c.hline(3, 14, 11, sto[1])
    c.vline(14, 4, 11, sto[1])
    c.rect(2, 2, 13, 10, cre[5])
    c.hline(2, 11, 2, cre[6])    # sunlit top edge
    c.vline(2, 2, 10, cre[6])    # sunlit left edge
    c.vline(13, 4, 10, cre[4])
    # Dog-eared curled upper-right corner (x=11..13, y=2..4)
    c.px(12, 2, None)
    c.px(13, 2, None)
    c.px(13, 3, None)
    c.px(11, 3, cre[3])
    c.px(11, 4, whi[6])
    c.px(12, 4, cre[3])
    # Handwritten brown ink script lines & tiny rune sketch
    c.hline(4, 9, 4, wod[3])
    c.hline(4, 10, 6, wod[2])
    c.hline(4, 8, 8, wod[3])
    c.px(5, 9, ink[2])
    # Stamped Crimson Red Wax Seal on lower corner of sheet 1 (x=10..12, y=8..10)
    c.rect(10, 8, 12, 10, red[2])
    c.px(10, 8, red[4])
    c.px(11, 9, red[3])

    # 2. Overlapping Angled Torn Vellum Note on center-right (x=15..25, y=5..12)
    c.hline(16, 25, 12, sto[1])
    c.vline(25, 6, 12, sto[1])
    c.rect(15, 5, 24, 11, stw[4])
    c.hline(15, 23, 5, stw[5])
    c.vline(15, 5, 10, cre[5])
    c.px(24, 8, None)            # torn notch on right edge
    c.px(24, 9, sto[1])
    # Arcane blue & sepia ink notes
    c.hline(17, 22, 7, blu[2])
    c.hline(17, 21, 9, wod[2])

    # 3. Small Rolled/Folded Parchment Scrap at upper-right (x=20..28, y=1..4)
    c.hline(21, 28, 4, sto[1])
    c.rect(20, 1, 28, 3, cre[5])
    c.hline(20, 27, 1, cre[6])
    c.px(20, 2, stw[3])          # folded crease eye
    c.px(25, 2, red[3])          # tiny wax fleck

    # 4. Broken Red Wax Seal Scraps & Crumbs scattered on floor
    # Cracked wax crescent at (5..7, 12..13)
    c.hline(5, 7, 13, sto[1])
    c.px(5, 12, red[4])
    c.px(6, 12, red[2])
    c.px(7, 13, red[3])
    # Second wax crumb cluster at (27..29, 9..11)
    c.rect(27, 9, 28, 10, red[3])
    c.px(27, 9, red[4])
    c.px(28, 11, sto[1])
    c.px(29, 10, red[2])

    # 5. Dropped White Goose Quill Feather lying diagonally across bottom (x=9..22, y=10..14)
    # Ink-stained nib tip at (9, 13)
    c.px(9, 13, ink[0])
    c.px(10, 13, ink[2])
    # Ivory calamus quill shaft (11,13 -> 15,12)
    c.px(11, 13, cre[5])
    c.px(12, 13, cre[6])
    c.px(13, 12, cre[6])
    c.px(14, 12, whi[6])
    # Lush white feather vanes (x=14..21, y=10..13) with natural barb split at x=18
    c.hline(15, 17, 11, whi[6])
    c.hline(19, 21, 10, whi[6])
    c.hline(15, 21, 12, whi[5])
    c.px(18, 11, cwh[3])         # notched feather barb split
    c.hline(14, 19, 13, cwh[4])
    c.px(22, 11, whi[5])
    # Crisp 1px bottom contact shadow under quill feather
    c.hline(10, 14, 14, sto[1])
    c.hline(15, 19, 14, sto[1])
    c.hline(20, 22, 13, sto[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-lib-tall-shelf", 3, 3, "Class A", make_lib_tall_shelf),
    ("wz-w01-lib-rolling-ldr", 1, 3, "Class A", make_lib_rolling_ldr),
    ("wz-w01-lib-study-table", 4, 2, "Class A", make_lib_study_table),
    ("wz-w01-lib-scroll-rack", 3, 3, "Class A", make_lib_scroll_rack),
    ("wz-w01-lib-chain-lect", 2, 2, "Class A", make_lib_chain_lect),
    ("wz-w01-lib-book-pile", 2, 2, "Class A", make_lib_book_pile),
    ("wz-w01-lib-card-cat", 3, 2, "Class A", make_lib_card_cat),
    ("wz-w01-lib-librarian-d", 4, 2, "Class A", make_lib_librarian_d),
    ("wz-w01-lib-iron-gate", 3, 3, "Class A", make_lib_iron_gate),
    ("wz-w01-lib-parchment-dc", 2, 1, "Class C", make_lib_parchment_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Wizarding Academy & Library - Batch w01_b04 Grand Library, Restricted Section & Reading Tables (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
