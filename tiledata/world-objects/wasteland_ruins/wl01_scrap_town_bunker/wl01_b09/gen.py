#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b09.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b09
Title: 폐교·폐도서관 피난처 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def outline_opaque(self, col: RGBA) -> None:
        """Add a 4-connected 1px non-black colored outline around existing opaque pixels."""
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    if (
                        (x > 0 and snap[y, x - 1] == 255)
                        or (x + 1 < self.w and snap[y, x + 1] == 255)
                        or (y > 0 and snap[y - 1, x] == 255)
                        or (y + 1 < self.h and snap[y + 1, x] == 255)
                    ):
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w01-ref-shf — 64x32px (4x2, Class B)
# 쓰러진 도서관 책장 — Toppled wooden bookcase spilling dusty weathered volumes.
# ---------------------------------------------------------------------------
def make_ref_shf() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    brk = R["brick"]
    nav = R["navy"]
    mid = R["midori"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]

    # Floor contact shadow under toppled bookcase & spilled books
    c.rect(3, 25, 59, 29, ink[1])

    # Toppled oak bookcase lying horizontally face-up on floor (x=4..49, y=5..26)
    # 3/4 view: open shelf bays visible on top plane (y=6..19), front wooden flank face (y=20..26)
    c.rect(4, 5, 49, 26, dwd[0])
    # Outer wooden frame rim on top plane
    c.rect(5, 6, 48, 19, ced[4])
    c.hline(5, 48, 6, ced[5])
    # Front vertical flank board of fallen bookcase (y=20..25)
    c.rect(5, 20, 48, 25, wod[3])
    c.hline(5, 48, 20, flw[4])
    c.hline(5, 48, 23, wod[2])
    c.hline(5, 48, 25, dwd[1])
    # Cracked splintered corner at right end of bookcase
    c.rect(46, 6, 49, 10, None)
    c.px(45, 7, dwd[0])
    c.px(46, 9, dwd[0])
    c.px(47, 10, ced[4])

    # 4 recessed shelf compartments facing upward (x=7..15, 18..26, 29..37, 40..46)
    bays = [(7, 15), (18, 26), (29, 37), (40, 46)]
    book_palettes = [brk, nav, mid, cha]
    for b_idx, (bx0, bx1) in enumerate(bays):
        # Dark recessed back-board inside bay
        c.rect(bx0, 8, bx1, 17, dwd[1])
        c.hline(bx0, bx1, 8, dwd[0])
        # Vertical shelf divider plank between bays
        if b_idx > 0:
            c.rect(bx0 - 2, 7, bx0 - 1, 18, flw[4])
            c.vline(bx0 - 2, 7, 18, ced[5])

        # Tilted & stacked dusty volumes still wedged inside each bay
        for k in range(3):
            vx = bx0 + 1 + k * 2
            if vx + 1 <= bx1:
                bpal = book_palettes[(b_idx + k) % len(book_palettes)]
                vy0 = 9 + ((b_idx + k) % 2)
                c.rect(vx, vy0, vx + 1, 17, bpal[3])
                c.px(vx, vy0, crm[4])  # cream page block top edge!
                c.px(vx + 1, vy0 + 2, yel[4])  # gold spine band

    # Spilled dusty books & open pages tumbling out across the right & front floor (x=35..60, y=13..29)
    spilled_books = [
        (48, 13, 54, 17, brk, True),
        (52, 18, 59, 22, nav, False),
        (45, 22, 52, 26, mid, True),
        (53, 24, 60, 28, cha, False),
        (34, 23, 41, 27, brk, False),
        (19, 24, 26, 28, nav, True),
    ]
    for x0, y0, x1, y1, bpal, pages_left in spilled_books:
        c.rect(x0, y0, x1, y1, dwd[0])
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 2, bpal[4])
        c.hline(x0 + 1, x1 - 1, y0 + 1, bpal[5])
        # Visible cream page thickness along front/side edge
        if pages_left:
            c.hline(x0 + 1, x1 - 2, y1 - 1, crm[5])
        else:
            c.hline(x0 + 2, x1 - 1, y1 - 1, yel[4])

    # One splayed-open white/yellowed book at (50, 10..14)
    c.rect(50, 9, 57, 14, dwd[0])
    c.rect(51, 10, 53, 13, crm[5])
    c.rect(54, 10, 56, 13, yel[4])
    c.vline(53, 10, 13, yel[2])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-ref-bar — 64x32px (4x2, Class B)
# 책상 바리케이드 벽 — Piled school desks and chairs lashed together as shelter barricade.
# ---------------------------------------------------------------------------
def make_ref_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stl = R["steel"]
    ibu = R["ibushi"]
    yel = R["yellow"]
    blu = R["blue"]
    cha = R["cha"]

    # Ground shadow across 64px barricade span
    c.rect(3, 27, 60, 29, ink[1])

    # Upper overturned school chair legs sticking up at back-left & back-right!
    for cx_l in (13, 19, 44, 50):
        c.rect(cx_l, 3, cx_l + 2, 13, ink[0])
        c.vline(cx_l + 1, 4, 12, stl[5])

    # Left School Desk (x=4..23, y=11..28) — upright 3/4 view angled slightly
    c.rect(4, 11, 23, 18, dwd[0])
    c.rect(5, 12, 22, 16, flw[4])
    c.hline(5, 22, 12, ced[5])
    c.hline(7, 15, 13, dwd[1])  # pencil groove on desktop!
    # Under-desk metal bookbox & tubular steel legs
    c.rect(5, 18, 22, 21, ibu[3])
    for lx in (5, 20):
        c.rect(lx, 21, lx + 2, 28, ink[0])
        c.vline(lx + 1, 21, 27, stl[4])

    # Right School Desk (x=40..59, y=12..28) — tilted forward with wooden chair wedged on top
    c.rect(40, 12, 59, 19, dwd[0])
    c.rect(41, 13, 58, 17, ced[4])
    c.hline(41, 58, 13, ced[5])
    c.rect(41, 19, 58, 22, ibu[2])
    for lx in (42, 56):
        c.rect(lx, 22, lx + 2, 28, ink[0])
        c.vline(lx + 1, 22, 27, stl[4])
    # Overturned wooden chair seat & backrest wedged atop right desk (x=43..54, y=7..14)
    c.rect(43, 8, 53, 13, dwd[0])
    c.rect(44, 9, 52, 12, wod[4])
    c.hline(44, 52, 9, flw[4])

    # Center Stacked Desk (x=20..43, y=8..28): base desk + upside-down desk stacked on top!
    # Lower center desk
    c.rect(20, 16, 43, 28, dwd[0])
    c.rect(21, 17, 42, 20, flw[3])
    c.rect(21, 21, 42, 24, wod[2])
    for lx in (22, 28, 35, 40):
        c.vline(lx, 24, 28, stl[3])
        c.vline(lx - 1, 24, 28, ink[0])

    # Upper overturned desk resting on its wooden desktop (x=21..42, y=7..17)
    c.rect(21, 10, 42, 17, dwd[0])
    c.rect(22, 11, 41, 14, ced[5])  # underside/top wood slab
    c.rect(22, 15, 41, 16, wod[3])
    # Upward-pointing steel desk legs & crossbar frame
    for ux in (23, 39):
        c.rect(ux, 3, ux + 2, 11, ink[0])
        c.vline(ux + 1, 4, 10, stl[5])
    c.rect(23, 6, 41, 8, ink[0])
    c.hline(24, 40, 7, stl[4])

    # Blue tarp patch & thick hemp rope lashing binding the whole desk barricade together!
    c.rect(27, 13, 35, 20, ink[0])
    c.rect(28, 14, 34, 19, blu[3])
    c.hline(28, 34, 14, blu[4])
    # Diagonal hemp rope bindings across left-center & center-right joints
    for rx0, ry0, rx1, ry1 in ((18, 11, 25, 25), (21, 24, 28, 11), (36, 11, 44, 25)):
        c.line(rx0, ry0, rx1, ry1, cha[6])
        c.line(rx0 + 1, ry0, rx1 + 1, ry1, yel[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-ref-chk — 64x48px (4x3, Class A)
# 금이 간 칠판·피난 메모 — Wall-framed green chalkboard covered in chalk survival tallies.
# ---------------------------------------------------------------------------
def make_ref_chk() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    mid = R["midori"]
    mos = R["moss"]
    wht = R["white"]
    yel = R["yellow"]
    red = R["red"]
    stl = R["steel"]

    # Rolling classroom stand T-feet in 3/4 view (y=39..46)
    c.rect(4, 43, 59, 45, ink[1])
    for fx in (6, 51):
        # 3/4 T-foot horizontal base bar + caster wheels
        c.rect(fx, 40, fx + 6, 44, ink[0])
        c.rect(fx + 1, 41, fx + 5, 42, stl[4])
        c.px(fx + 1, 45, ink[0])
        c.px(fx + 5, 45, ink[0])
        # Vertical side support post rising up to mid-board pivot
        c.rect(fx + 2, 18, fx + 4, 41, ink[0])
        c.vline(fx + 3, 19, 40, stl[4])
    # Lower horizontal steel stabilizer stretcher bar
    c.rect(9, 39, 54, 41, ink[0])
    c.hline(10, 53, 40, stl[3])

    # Heavy oak chalkboard frame (x=8..55, y=5..36)
    c.rect(8, 5, 55, 36, dwd[0])
    # Distinct 3/4 top wooden frame plane (y=6..8)
    c.rect(9, 6, 54, 8, ced[5])
    c.hline(9, 54, 8, flw[4])
    # Side oak frame stiles
    c.rect(9, 8, 11, 34, flw[3])
    c.rect(52, 8, 54, 34, wod[3])

    # Slate-green chalkboard writing surface (x=12..51, y=9..32)
    c.rect(12, 9, 51, 32, mid[2])
    # Subtle chalk-dust wipe clouds on slate
    for sy in range(10, 32):
        for sx in range(13, 51):
            if (sx * 3 + sy * 5) % 11 == 0:
                c.px(sx, sy, mos[2])
            elif sx > 38 and sy > 20 and (sx + sy) % 3 == 0:
                c.px(sx, sy, mid[1])

    # Jagged diagonal crack splitting across right side of slate board!
    c.line(39, 9, 44, 21, mid[0])
    c.line(44, 21, 49, 31, mid[0])
    c.line(44, 21, 41, 27, mid[0])
    c.px(40, 11, mos[3])
    c.px(45, 22, mos[3])

    # White chalk 5-bar survival day tally marks (upper-left x=15..32, y=12..16)
    for grp_x in (15, 22, 29):
        for tx in range(grp_x, grp_x + 4):
            if (tx - grp_x) != 2:
                c.vline(tx, 12, 16, wht[5])
        c.line(grp_x - 1, 16, grp_x + 4, 12, wht[6])

    # Chalk zone diagram / radio frequency & "SOS / SHELTER" text ticks below tallies
    c.hline(15, 26, 20, yel[5])
    c.hline(15, 23, 22, wht[4])
    c.hline(15, 28, 25, wht[4])
    # Drawn arrow & safe-shelter house glyph in chalk at center (x=31..37, y=19..26)
    c.line(31, 22, 34, 19, wht[5])
    c.line(34, 19, 37, 22, wht[5])
    c.frame(32, 22, 36, 26, wht[4])

    # Pinned yellow & white paper shelter memos taped to board corners!
    # Bottom-left memo sheet
    c.rect(14, 26, 20, 31, dwd[0])
    c.rect(15, 27, 19, 30, yel[4])
    c.px(17, 27, red[4])  # red thumbtack
    # Upper-right survival notice
    c.rect(44, 11, 50, 17, dwd[0])
    c.rect(45, 12, 49, 16, wht[5])
    c.hline(46, 48, 14, red[3])
    c.px(47, 12, red[4])

    # Projecting 3/4 front wooden chalk-ledge tray (x=7..56, y=33..37)
    c.rect(7, 33, 56, 37, dwd[0])
    c.hline(8, 55, 34, ced[5])
    c.hline(8, 55, 35, flw[4])
    c.hline(8, 55, 36, wod[2])
    # Felt blackboard eraser + white & yellow chalk sticks resting on tray!
    c.rect(22, 32, 27, 34, dwd[0])
    c.hline(23, 26, 33, red[3])
    c.hline(31, 34, 34, wht[6])
    c.hline(37, 39, 34, yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-ref-bag — 48x32px (3x2, Class C)
# 피난민 침낭·담요 자리 — Cluster of rolled-out sleeping bags, backpacks, and lantern.
# ---------------------------------------------------------------------------
def make_ref_bag() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    mid = R["midori"]
    tel = R["teal"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    red = R["red"]

    # Flattened cardboard & tarp insulating ground mat beneath sleeping bags (x=4..43, y=9..29)
    c.rect(5, 11, 43, 29, dwd[0])
    c.rect(6, 12, 42, 28, ced[3])
    c.hline(6, 42, 12, ced[4])

    # Back-left chunky khaki survivor backpack leaning upright (x=3..16, y=3..18)
    c.rect(3, 4, 15, 18, ink[0])
    # Rolled green foam mat strapped atop backpack!
    c.rect(4, 3, 14, 7, ink[0])
    c.rect(5, 4, 13, 6, mid[5])
    c.hline(5, 13, 4, mid[6])
    # Main canvas rucksack body & front pouch + brass buckles
    c.rect(4, 8, 14, 17, yel[2])
    c.rect(5, 8, 13, 11, yel[3])  # top flap plane
    c.rect(5, 13, 13, 16, cha[4])  # front cargo pocket
    c.px(7, 11, cha[7])
    c.px(11, 11, cha[7])

    # Top/Back Sleeping Bag #1: Quilted olive-teal mummy bag laid horizontally (x=13..41, y=9..19)
    c.rect(13, 9, 41, 19, ink[0])
    # Cream pillow tucked into hood on left (x=14..20, y=10..17)
    c.rect(14, 10, 20, 17, tel[2])
    c.rect(15, 11, 19, 16, crm[5])
    c.hline(15, 19, 11, crm[6])
    # Quilted puffy baffles along body of teal sleeping bag (x=21..40, y=10..18)
    for x in range(21, 41):
        is_seam = (x - 21) % 4 == 0
        for y in range(10, 19):
            if is_seam:
                col = tel[1]
            elif y < 13:
                col = tel[4]
            elif y < 16:
                col = tel[3]
            else:
                col = tel[2]
            c.px(x, y, col)

    # Front Sleeping Bag #2: Patched maroon-brick wool bedroll & blanket (x=10..38, y=18..29)
    c.rect(10, 18, 38, 29, ink[0])
    # Rolled khaki pillow on left (x=11..17, y=19..27)
    c.rect(11, 19, 17, 27, yel[3])
    c.hline(11, 17, 19, yel[4])
    # Maroon quilted blanket with folded tan sheet cuff & stitched patch
    c.rect(18, 19, 20, 27, crm[4])  # folded top sheet cuff
    for x in range(21, 38):
        is_seam = (x - 21) % 5 == 0
        for y in range(19, 28):
            if is_seam:
                col = brk[1]
            elif y < 22:
                col = brk[5]
            elif y < 25:
                col = brk[4]
            else:
                col = brk[2]
            c.px(x, y, col)
    # Stitched khaki patch on blanket
    c.rect(27, 21, 31, 24, yel[3])
    c.frame(27, 21, 31, 24, brk[2])

    # Foreground-right: Glowing warm brass survivor camp lantern (x=39..45, y=18..28)
    # Warm light reflection on corner of tarp
    c.rect(38, 25, 44, 28, cha[4])
    # Lantern base, glowing glass globe & brass cap + wire bail
    c.rect(39, 19, 45, 28, ink[0])
    c.hline(40, 44, 18, stl[4] if "stl" in locals() else R["steel"][4])
    c.hline(40, 44, 20, cha[6])  # top brass hat
    # Bright glowing amber-white lantern glass core!
    c.rect(40, 21, 44, 25, aka[6])
    c.rect(41, 22, 43, 24, yel[5])
    c.px(40, 23, red[4])
    c.px(44, 23, red[4])
    c.rect(40, 26, 44, 27, cha[5])  # brass fuel fount base

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-ref-drp — 48x32px (3x2, Class C)
# 구호품 낙하산 보급 상자 — Battered white-and-orange relief supply crate with folded chute.
# ---------------------------------------------------------------------------
def make_ref_drp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    aka = R["aka"]
    red = R["red"]
    cha = R["cha"]
    blu = R["blue"]

    # Ground contact shadow
    c.rect(3, 27, 45, 29, ink[1])

    # Right side: Crumpled & folded white-and-orange silk relief parachute canopy (x=28..45, y=12..28)
    c.ellipse(36.5, 20.5, 8.8, 7.8, ink[0])
    for y in range(13, 28):
        for x in range(28, 45):
            dx = (x - 36.5) / 7.8
            dy = (y - 20.5) / 6.8
            if dx * dx + dy * dy <= 1.0:
                # Alternating orange & white silk gores with cloth fold creases
                gore = ((x - 28) + (y - 13) // 2) // 4
                is_fold = (x + y * 2) % 5 == 0
                if gore % 2 == 0:
                    col = wht[3] if is_fold else (wht[5] if dy < 0 else cwh[3])
                else:
                    col = red[3] if is_fold else (aka[6] if dy < 0 else aka[5])
                c.px(x, y, col)

    # Left-Center: Heavy air-dropped relief supply crate (x=4..30, y=7..28) in 3/4 view
    c.rect(4, 7, 30, 28, ink[0])

    # Distinct 3/4 top lid plane (x=5..29, y=8..15)
    c.rect(5, 8, 29, 15, cwh[4])
    c.hline(5, 29, 8, wht[6])
    # High-visibility international orange corner chevrons on top lid!
    c.rect(5, 8, 10, 10, aka[6])
    c.rect(24, 8, 29, 10, aka[6])
    c.rect(5, 13, 10, 15, aka[5])
    c.rect(24, 13, 29, 15, aka[5])
    # Blue relief cross / UN-style emblem on center of white lid
    c.hline(15, 19, 11, blu[3])
    c.vline(17, 10, 13, blu[3])

    # Front vertical armored wall of relief crate (x=5..29, y=16..27)
    c.rect(5, 16, 29, 27, cwh[3])
    c.hline(5, 29, 16, cwh[4])
    # Orange hazard stripe band & red relief cross on front wall
    c.rect(5, 18, 29, 20, aka[5])
    c.rect(14, 17, 20, 23, wht[5])
    c.hline(15, 19, 20, red[4])
    c.vline(17, 18, 22, red[4])

    # Heavy gunmetal steel corner bumpers, ratchet straps & mud scuffs along bottom
    for sx in (5, 27):
        c.rect(sx, 16, sx + 2, 27, stl[2])
        c.vline(sx + 1, 16, 26, stl[4])
    for strap_x in (10, 24):
        c.vline(strap_x, 8, 27, kur[2])
        c.px(strap_x, 16, stl[5])  # metal buckle at rim
    # Dirt/rust scuffs at bottom edge
    c.hline(8, 26, 27, cha[3])
    c.px(12, 26, cha[4])
    c.px(21, 26, cha[3])

    # Tangled dark nylon parachute suspension cords linking crate D-rings to folded chute!
    c.line(28, 11, 34, 15, kur[1])
    c.line(29, 16, 36, 18, kur[2])
    c.line(29, 23, 35, 25, kur[1])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-ref-glb — 32x48px (2x3, Class A)
# 먼지 낀 지구본 스탠드 — Tilted brass-framed classroom globe on a cracked wooden base.
# ---------------------------------------------------------------------------
def make_ref_glb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    gls = R["glass"]
    til = R["tile"]
    yel = R["yellow"]
    mid = R["midori"]

    # Ground shadow
    c.ellipse(15.5, 43.5, 9.5, 2.5, ink[1])

    # Stepped cracked wooden pedestal base in 3/4 view (y=37..45)
    c.ellipse(15.5, 42, 8.5, 3.0, dwd[0])
    c.ellipse(15.5, 41.5, 7.5, 2.2, wod[3])
    c.ellipse(15.5, 39.5, 6.2, 2.2, dwd[0])
    c.ellipse(15.5, 39.2, 5.2, 1.5, flw[4])
    # Visible crack splitting front-right of wooden base!
    c.line(17, 39, 20, 43, dwd[0])
    c.px(18, 41, ced[5])

    # Turned wooden pedestal column rising to brass socket (x=13..18, y=26..39)
    c.rect(13, 26, 18, 39, dwd[0])
    for y in range(27, 39):
        w_bulge = 1 if y in (30, 31, 35) else 0
        if w_bulge:
            c.px(12, y, dwd[0])
            c.px(19, y, dwd[0])
            c.px(13, y, ced[5])
            c.px(18, y, wod[2])
        c.px(14, y, ced[4])
        c.px(15, y, flw[4])
        c.px(16, y, wod[3])
        c.px(17, y, wod[2])

    # Tarnished C-shaped brass meridian ring cradling the tilted globe (cx=16, cy=15, r=10.5)
    for ang_deg in range(-105, 125, 4):
        rad = math.radians(ang_deg)
        bx = int(round(15.5 + 10.2 * math.sin(rad)))
        by = int(round(15.5 + 10.2 * math.cos(rad)))
        # Meridian wraps around right & bottom & top pole
        if bx >= 13 or by <= 7 or by >= 23:
            c.rect(bx - 1, by - 1, bx + 1, by + 1, ink[0])
    for ang_deg in range(-102, 122, 4):
        rad = math.radians(ang_deg)
        bx = int(round(15.5 + 10.2 * math.sin(rad)))
        by = int(round(15.5 + 10.2 * math.cos(rad)))
        if bx >= 13 or by <= 7 or by >= 23:
            c.px(bx, by, cha[7] if by < 15 else cha[5])

    # Tilted dusty terrestrial classroom globe sphere (cx=15, cy=15.5, r=8.2)
    c.ellipse(15, 15.5, 8.6, 8.6, ink[0])
    for y in range(7, 25):
        for x in range(7, 24):
            dx = (x - 15.0) / 7.6
            dy = (y - 15.5) / 7.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Top-left spherical lighting + continent landmass mask + dust cap
                lit = -(dx * 0.65 + dy * 0.65)  # +1 top-left, -1 bottom-right
                is_land = (
                    (-0.55 < dx < 0.05 and -0.45 < dy < 0.35)
                    or (0.15 < dx < 0.65 and -0.20 < dy < 0.50)
                    or (-0.25 < dx < 0.35 and -0.75 < dy < -0.35)
                )
                if dy < -0.58 and dx < 0.25:
                    # Dusty pale ash layer settled on upper hemisphere!
                    col = yel[5] if lit > 0.3 else yel[3]
                elif is_land:
                    if lit > 0.25:
                        col = yel[4]
                    elif lit > -0.2:
                        col = mid[5]
                    else:
                        col = mid[3]
                else:
                    # Faded vintage blue-teal oceans
                    if lit > 0.45:
                        col = gls[5]
                    elif lit > 0.0:
                        col = gls[4]
                    elif lit > -0.4:
                        col = til[3]
                    else:
                        col = til[1]
                c.px(x, y, col)

    # Tilted equatorial brass/red line & North/South brass axis pins
    c.line(8, 17, 22, 14, cha[5])
    c.px(13, 6, cha[7])
    c.px(17, 25, cha[6])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-ref-trp — 48x48px (3x3, Class A)
# 깨진 진열장 케이스 — Shattered wooden trophy display cabinet with empty glass shelves.
# ---------------------------------------------------------------------------
def make_ref_trp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    gls = R["glass"]
    wht = R["white"]
    cha = R["cha"]
    pav = R["pavement"]

    # Ground shadow & scattered broken glass shards in front of cabinet (y=42..47)
    c.rect(5, 42, 42, 44, ink[1])
    shard_pts = [
        (11, 45, gls[6]), (12, 45, gls[4]), (16, 46, wht[6]), (19, 44, gls[5]),
        (24, 45, wht[6]), (25, 46, gls[5]), (30, 45, gls[6]), (35, 46, gls[4]),
    ]
    for sx, sy, scol in shard_pts:
        c.px(sx, sy, scol)

    # Tall oak trophy cabinet outer body (x=6..41, y=4..43)
    c.rect(6, 4, 41, 43, dwd[0])

    # Distinct 3/4 top wooden cornice plane with dust layer (x=7..40, y=5..10)
    c.rect(7, 5, 40, 9, ced[4])
    c.hline(7, 40, 5, ced[5])
    c.hline(9, 36, 6, pav[4])  # grey dust film on cabinet roof
    c.hline(7, 40, 10, wod[2])  # cornice overhang shadow

    # Lower wooden base cabinet drawers (x=7..40, y=35..42)
    c.rect(7, 35, 40, 42, wod[3])
    c.hline(7, 40, 35, flw[4])
    c.frame(9, 37, 22, 41, dwd[1])
    c.frame(25, 37, 38, 41, dwd[1])
    c.px(15, 39, cha[6])  # brass drawer pulls
    c.px(31, 39, cha[6])

    # Wooden side stiles & center mullion frame around shattered glass doors (y=11..34)
    c.rect(7, 11, 9, 34, flw[3])
    c.rect(38, 11, 40, 34, wod[3])
    c.rect(23, 11, 24, 34, wod[2])

    # Dark velvet/wood interior cavity behind broken doors (x=10..22 and x=25..37, y=11..34)
    c.rect(10, 11, 22, 34, dwd[1])
    c.rect(25, 11, 37, 34, dwd[1])

    # Two horizontal blue-glass interior shelves (one cracked/tilted on right!)
    # Upper shelf y=19
    c.hline(10, 22, 19, gls[5])
    c.hline(10, 22, 20, gls[3])
    c.hline(25, 37, 19, gls[4])
    # Lower shelf y=27 (right bay shelf collapsed diagonally!)
    c.hline(10, 22, 27, gls[5])
    c.line(25, 27, 37, 31, gls[4])

    # Lonely tarnished brass championship trophy cup left on upper-left shelf (x=14..18, y=13..18)
    c.rect(15, 17, 17, 18, dwd[3])  # plinth
    c.vline(16, 16, 17, cha[5])
    c.rect(14, 13, 18, 15, cha[6])
    c.px(15, 13, cha[7])
    c.px(13, 14, cha[5])  # cup ear handles
    c.px(19, 14, cha[4])

    # Toppled tarnished medal plaque lying at bottom of right bay (x=28..33, y=32..34)
    c.rect(28, 32, 33, 34, ced[3])
    c.px(30, 33, cha[6])

    # Jagged triangular shattered door-glass remnants clinging to top/bottom/side corners!
    glass_jags = [
        # Left pane top-left & bottom-left jagged triangles
        (10, 11, 15, 11), (10, 12, 13, 12), (10, 13, 12, 13), (10, 14, 10, 14),
        (10, 32, 11, 32), (10, 33, 13, 33), (10, 34, 16, 34),
        (20, 11, 22, 11), (21, 12, 22, 12),
        # Right pane jagged shards
        (33, 11, 37, 11), (35, 12, 37, 12), (36, 13, 37, 13),
        (25, 33, 27, 33), (25, 34, 29, 34),
        (35, 32, 37, 32), (34, 33, 37, 33), (32, 34, 37, 34),
    ]
    for x0, y0, x1, y1 in glass_jags:
        c.hline(x0, x1, y0, gls[5])
        c.px(x1 if x0 == 10 else x0, y0, wht[6])  # bright razor glass edge glint!

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-ref-brd — 48x48px (3x3, Class A)
# 찢어진 실종자 게시판 — Cork noticeboard covered in yellowed flyers and pinned photos.
# ---------------------------------------------------------------------------
def make_ref_brd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]

    # Ground shadow & sturdy timber legs with 3/4 foot skids (y=37..46)
    c.rect(5, 43, 42, 45, ink[1])
    for lx in (6, 38):
        c.rect(lx, 9, lx + 3, 45, dwd[0])
        c.vline(lx + 1, 10, 44, flw[4])
        c.vline(lx + 2, 10, 44, wod[3])

    # Sloped 3/4 wooden weather-hood roof overhanging top of noticeboard (x=4..43, y=3..10)
    c.rect(4, 3, 43, 10, dwd[0])
    c.rect(5, 4, 42, 8, ced[4])
    c.hline(5, 42, 4, ced[5])
    c.hline(5, 42, 6, wod[3])  # roof shingle seam
    c.hline(5, 42, 9, wod[2])

    # Framed corkboard panel (x=8..39, y=10..37)
    c.rect(8, 10, 39, 37, dwd[0])
    c.frame(9, 11, 38, 36, flw[3])
    # Warm textured cork interior (x=10..37, y=12..35)
    for y in range(12, 36):
        for x in range(10, 38):
            col = cha[4] if (x * 3 + y * 5) % 3 != 0 else org[2]
            if (x + y) % 7 == 0:
                col = cha[3]
            c.px(x, y, col)

    # Faded blue "MISSING / SHELTER" header strip across top of corkboard (x=12..35, y=13..15)
    c.rect(12, 13, 35, 15, blu[2])
    c.hline(14, 33, 14, wht[5])

    # Overlapping yellowed flyers, missing-person Polaroids & torn notes!
    flyers = [
        (11, 17, 17, 24, yel[4], True),   # Polaroid photo 1
        (19, 17, 26, 25, crm[5], True),   # Large missing poster
        (28, 17, 35, 23, yel[3], False),  # Text notice
        (12, 26, 19, 33, wht[5], False),  # Torn note (missing bottom-right corner)
        (21, 27, 27, 34, yel[4], True),   # Polaroid photo 2
        (29, 25, 36, 33, crm[4], False),  # Handwritten list
    ]
    for x0, y0, x1, y1, pcol, has_photo in flyers:
        c.rect(x0, y0, x1, y1, pcol)
        # Drop shadow on right & bottom 1px
        c.vline(x1 + 1, y0 + 1, y1 + 1, cha[2])
        c.hline(x0 + 1, x1 + 1, y1 + 1, cha[2])
        # Colored pushpin at top center
        pin_x = (x0 + x1) // 2
        c.px(pin_x, y0, red[4] if (x0 + y0) % 2 == 0 else blu[4])
        if has_photo:
            # Dark portrait silhouette square inside flyer
            c.rect(x0 + 1, y0 + 2, x1 - 1, y0 + 4, dwd[2])
            c.hline(x0 + 1, x1 - 1, y1 - 1, yel[2])
        else:
            for ty in range(y0 + 2, y1, 2):
                c.hline(x0 + 1, x1 - 1, ty, wod[3])

    # Torn jagged notch on bottom-left flyer + red string linking two clues
    c.px(19, 33, cha[4])
    c.px(18, 33, cha[4])
    c.line(14, 17, 24, 27, red[3])

    # Lower wooden shelf ledge holding candle stub / tin cup of pins (x=8..39, y=36..39)
    c.rect(8, 36, 39, 39, dwd[0])
    c.hline(9, 38, 37, ced[5])
    c.hline(9, 38, 38, wod[3])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-ref-stv — 32x32px (2x2, Class C)
# 간이 난로·주전자 — Small salvaged tin stove with smoke pipe and dented kettle.
# ---------------------------------------------------------------------------
def make_ref_stv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]
    til = R["tile"]
    stn = R["stone"]

    # Fireproof slate hearth pad on floor (3/4 slab x=3..28, y=24..30)
    c.rect(3, 24, 28, 30, ink[0])
    c.rect(4, 25, 27, 27, stn[3])
    c.hline(4, 27, 25, stn[4])
    c.rect(4, 28, 27, 29, stn[1])

    # Vertical galvanized stovepipe chimney rising at back-right (x=20..25, y=1..15)
    c.rect(20, 1, 25, 15, ink[0])
    for y in range(2, 15):
        c.px(21, y, ibu[5])
        c.px(22, y, stl[5])
        c.px(23, y, ibu[3])
        c.px(24, y, kur[2])
    # Stovepipe joint seam & brass damper key at y=7
    c.hline(21, 24, 7, ink[1])
    c.hline(25, 27, 7, cha[6])
    # Top elliptical pipe opening
    c.hline(21, 24, 1, kur[1])

    # Squat salvaged tin/cast-iron box stove body (x=6..24, y=12..26)
    c.rect(6, 12, 24, 26, ink[0])
    # Short iron legs at corners onto hearth pad
    for lx in (7, 22):
        c.rect(lx, 25, lx + 1, 28, ink[0])
        c.px(lx, 26, kur[4])

    # Distinct 3/4 flat cast-iron stove cooktop plane (x=7..23, y=13..16)
    c.rect(7, 13, 23, 16, kur[4])
    c.hline(7, 23, 13, stl[5])
    # Rusty heat ring around burner plate
    c.ellipse(13, 14.5, 4.2, 1.4, cha[4])

    # Stove front wall with glowing slotted firebox door & ash lip (x=7..23, y=17..25)
    c.rect(7, 17, 23, 25, kur[2])
    c.hline(7, 23, 17, kur[3])
    # Hinged firebox door with 3 glowing hot orange-yellow draft slots!
    c.frame(9, 18, 19, 24, ink[0])
    c.rect(10, 19, 18, 23, kur[3])
    for gx in (11, 14, 17):
        c.vline(gx, 20, 22, aka[7])
        c.px(gx, 21, yel[5])
        c.px(gx, 22, red[4])
    # Rust patches on right side of tin stove
    c.rect(20, 19, 22, 23, cha[3])
    c.px(21, 20, cha[5])

    # Dented blue-enamel / copper tea kettle perched on left-center of stove top (x=8..18, y=6..15)
    # Curved black iron bail handle over kettle lid
    c.frame(10, 6, 15, 9, ink[0])
    c.hline(11, 14, 6, stl[4])
    c.rect(11, 7, 14, 8, None)
    # Kettle dome body
    c.ellipse(12.5, 11.5, 4.2, 3.2, ink[0])
    c.ellipse(12.5, 11.5, 3.2, 2.3, til[4])
    c.ellipse(11.8, 10.8, 1.8, 1.3, til[6])
    # Brass lid knob & angled pouring spout on left + tiny white steam puff!
    c.px(12, 8, cha[7])
    c.line(9, 12, 6, 9, ink[0])
    c.line(9, 11, 7, 9, til[5])
    c.px(5, 7, R["white"][5])
    c.px(4, 5, R["white"][4])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-ref-bks — 48x32px (3x2, Class D, decal=True)
# 흩어진 고서·종이 바닥 — Flat scattered torn pages and dust decal.
# ---------------------------------------------------------------------------
def make_ref_bks() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    ert = R["earth"]
    dwd = R["darkwood"]
    wod = R["wood"]
    crm = R["cream"]
    yel = R["yellow"]
    brk = R["brick"]
    nav = R["navy"]

    # Soft organic dusty classroom/library floor patch (ground-flush decal)
    for y in range(3, 29):
        for x in range(4, 44):
            dx = (x - 23.5) / 19.5
            dy = (y - 15.5) / 12.5
            wobble = 0.11 * math.sin(x * 0.65 + y * 0.8) + 0.08 * math.cos(x * 0.9 - y * 0.5)
            if dx * dx + dy * dy + wobble <= 0.92:
                col = pav[2] if (x + y * 2) % 3 != 0 else ert[1]
                if (x * 5 + y * 3) % 11 == 0:
                    col = pav[3]
                c.px(x, y, col)

    # Scattered flat yellowed & cream loose torn pages across the dust
    pages = [
        (8, 8, 14, 12, crm[5], True),
        (17, 5, 23, 9, yel[4], False),
        (33, 7, 39, 12, crm[4], True),
        (6, 18, 12, 23, yel[4], False),
        (26, 21, 33, 26, crm[5], True),
        (36, 17, 42, 22, yel[3], False),
        (17, 22, 23, 26, yel[5], True),
    ]
    for x0, y0, x1, y1, pcol, dog_ear in pages:
        c.rect(x0, y0, x1, y1, pcol)
        c.hline(x0, x1, y1 + 1, pav[1])  # subtle 1px floor shadow under paper edge
        # Faint 1px printed text lines
        for ty in range(y0 + 1, y1, 2):
            c.hline(x0 + 1, x1 - 1, ty, wod[3])
        if dog_ear:
            c.px(x1, y0, pav[2])
            c.px(x1 - 1, y0 + 1, crm[6])

    # Flat splayed-open maroon hardcover book near center-left (x=13..24, y=12..19)
    c.rect(13, 12, 24, 19, dwd[0])
    c.rect(14, 13, 23, 18, brk[3])  # maroon cover border
    c.rect(14, 13, 18, 17, crm[5])  # left open page
    c.rect(19, 13, 23, 17, yel[4])  # right open page
    c.vline(18, 13, 17, wod[2])     # center spine gutter
    c.hline(15, 17, 15, wod[3])
    c.hline(20, 22, 15, wod[3])

    # Second flat closed navy textbook lying skewed at center-right (x=26..34, y=12..17)
    c.rect(26, 12, 34, 17, dwd[0])
    c.rect(27, 13, 33, 15, nav[3])
    c.hline(27, 33, 13, nav[4])
    c.hline(27, 33, 16, crm[4])  # page edge

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-ref-shf", 4, 2, "Class B", make_ref_shf),
    ("wl-w01-ref-bar", 4, 2, "Class B", make_ref_bar),
    ("wl-w01-ref-chk", 4, 3, "Class A", make_ref_chk),
    ("wl-w01-ref-bag", 3, 2, "Class C", make_ref_bag),
    ("wl-w01-ref-drp", 3, 2, "Class C", make_ref_drp),
    ("wl-w01-ref-glb", 2, 3, "Class A", make_ref_glb),
    ("wl-w01-ref-trp", 3, 3, "Class A", make_ref_trp),
    ("wl-w01-ref-brd", 3, 3, "Class A", make_ref_brd),
    ("wl-w01-ref-stv", 2, 2, "Class C", make_ref_stv),
    ("wl-w01-ref-bks", 3, 2, "Class D (decal)", make_ref_bks),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b09 Ruined School & Library Shelter (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
