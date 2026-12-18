#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM02 batch fm02_b03.

World: farm_valley
Wave: fm02_village_shops_craft / Batch: fm02_b03
Title: 시골 목공소·대장간·도자기 공방 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             top-left warm key light, crisp warm-tinted outlines, Class C flat walkable decal).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def shadow_oval(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_if_empty(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_timber_post(c: Canvas, x: int, y0: int, y1: int, w: int = 3, dark: bool = False) -> None:
    """Draw a crisp 3/4 vertical wooden post with left highlight, mid face, right shade & dark edges."""
    wod = R["darkwood"] if dark else R["wood"]
    cha = R["cha"]
    out = wod[0]
    c.rect(x, y0, x + w - 1, y1, out)
    if w >= 3:
        lit = wod[4] if dark else cha[5]
        mid = wod[3] if dark else wod[4]
        shd = wod[1] if dark else wod[2]
        c.vline(x + 1, y0 + 1, y1 - 1, lit)
        if w == 3:
            c.vline(x + 2, y0 + 1, y1 - 1, shd)
            c.vline(x, y0 + 1, y1 - 1, out)
        else:
            c.vline(x + 2, y0 + 1, y1 - 1, mid)
            c.vline(x + w - 2, y0 + 1, y1 - 1, shd)


# ---------------------------------------------------------------------------
# 1. fm-w02-crf-saw.png (48x32, 3x2, Class A)
# 목공소 원목 각재 절단 작업대·톱:
# Sturdy carpenter workbench with hand saw, wood plane, clamps, and fresh pine planks.
# ---------------------------------------------------------------------------
def make_crf_saw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    flw = R["floorwood"]
    strw = R["straw"]
    yel = R["yellow"]
    stl = R["steel"]
    mpl = R["maple"]
    aka = R["aka"]

    # Ground contact shadow (shifted bottom-right)
    c.shadow_under(6, 45, 27, 29, dwd[0])
    c.hline(7, 44, 30, dwd[0])

    # Rear legs peeking in 3/4 view + lower stretcher shelf (y=21..26)
    draw_timber_post(c, 8, 19, 26, w=3, dark=True)
    draw_timber_post(c, 37, 19, 26, w=3, dark=True)

    # Lower stretcher shelf holding spare sawn pine offcuts (x=9..39, y=22..25)
    c.rect(8, 22, 40, 25, dwd[1])
    c.hline(9, 39, 22, wod[4])
    c.hline(9, 39, 23, wod[3])
    c.hline(9, 39, 24, dwd[2])
    # Stacked pale pine offcuts resting on lower shelf
    c.rect(14, 20, 27, 23, wod[1])
    c.hline(15, 26, 21, strw[4])
    c.hline(15, 26, 22, cha[5])
    c.rect(25, 21, 27, 22, yel[4])  # bright sawn end-grain
    c.rect(28, 21, 35, 23, wod[1])
    c.hline(29, 34, 22, ced[5])

    # Front heavy oak legs (x=5..8, x=39..42, y=18..29)
    for lx in (5, 39):
        c.rect(lx, 18, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 19, 28, wod[5])
        c.vline(lx + 2, 19, 28, wod[3])
        c.px(lx + 1, 23, cha[6])  # mortise peg
        c.hline(lx + 1, lx + 2, 28, wod[2])

    # Thick workbench laminated top slab (x=2..44, top=6..15, front apron=16..19)
    c.rect(2, 6, 44, 19, dwd[0])
    # Top 3/4 work plane (y=7..15): butcher-block laminated oak strips
    for y in range(7, 16):
        tone = flw[4] if (y % 2 == 0) else ced[5]
        if y == 7:
            tone = ced[6]  # top-left sunlit rear bevel
        elif y == 15:
            tone = cha[6]  # bright front brow catching top-left sun
        c.hline(3, 43, y, tone)
        # Laminated board joints & warm wood grain streaks
        for gx in range(7, 42, 6):
            if (gx + y * 3) % 5 == 0:
                c.px(gx, y, flw[3])
            elif (gx + y) % 7 == 0:
                c.px(gx + 2, y, ced[6])

    # Recessed tool trough near back edge (x=5..24, y=8) & bench dog holes
    c.hline(5, 23, 8, wod[2])
    c.hline(5, 23, 9, wod[4])
    for dx in (16, 21, 36):
        c.px(dx, 13, dwd[1])

    # Front apron elevation face (y=16..18)
    c.hline(3, 43, 16, wod[4])
    c.hline(3, 43, 17, wod[3])
    c.hline(3, 43, 18, wod[2])
    # Recessed apron shadow line & bolts
    c.px(7, 17, stl[3])
    c.px(40, 17, stl[3])

    # Front-left carpenter's face vise (x=9..15, y=16..22)
    c.rect(9, 16, 15, 20, dwd[0])
    c.hline(10, 14, 17, cha[5])
    c.hline(10, 14, 18, wod[4])
    c.hline(10, 14, 19, wod[2])
    # Twin steel guide rods + central iron screw hub & wooden T-handle bar
    c.px(10, 20, stl[4])
    c.px(14, 20, stl[4])
    c.rect(11, 18, 13, 20, stl[2])
    c.px(12, 18, stl[5])
    c.line(10, 22, 14, 20, cha[6])  # angled vise tommy bar handle
    c.px(10, 22, cha[7])
    c.px(14, 20, cha[4])

    # Traditional wooden jack plane on left bench top (x=5..14, y=10..14)
    c.shadow_under(6, 15, 14, 14, wod[2])
    c.rect(5, 11, 14, 13, dwd[0])
    c.hline(6, 13, 11, aka[5])  # warm rosewood/cherry plane body top
    c.hline(6, 13, 12, aka[3])  # plane front cheek
    c.px(6, 10, cha[6])         # front horn knob
    c.px(13, 10, cha[5])        # rear tote handle
    # Angled steel plane iron + fresh golden pine curl popping up!
    c.px(9, 10, stl[5])
    c.px(10, 9, stl[6])
    c.px(8, 9, yel[5])
    c.px(7, 8, yel[4])
    c.px(8, 8, strw[5])

    # Fresh pale pine planks clamped on right half of bench (x=19..46, y=9..15)
    # Overhanging right end of bench for clear 3/4 storytelling silhouette
    c.rect(19, 9, 46, 15, wod[1])
    # Back plank (y=10..11)
    c.hline(20, 45, 10, yel[5])
    c.hline(20, 45, 11, strw[4])
    # Front plank being sawn (y=12..14)
    c.hline(20, 45, 12, yel[5])
    c.hline(20, 45, 13, yel[4])
    c.hline(20, 45, 14, cha[5])  # plank front thickness
    # End-grain rings on overhanging right tip (x=45..46)
    c.vline(45, 10, 14, cha[6])
    c.px(45, 10, yel[5])
    c.px(45, 12, yel[5])
    # Subtle pine grain knots
    for kx, ky in [(24, 10), (35, 12), (40, 10), (27, 13)]:
        c.px(kx, ky, cha[6])

    # Forged steel hold-down C-clamp gripping planks to bench at x=21..23
    c.rect(21, 8, 23, 10, stl[1])
    c.px(21, 8, stl[5])
    c.px(22, 8, stl[4])
    c.vline(21, 8, 16, stl[2])
    c.px(21, 12, stl[5])
    c.px(22, 16, stl[4])

    # Saw kerf notch cut partway through the front pine plank at x=31
    c.vline(31, 11, 14, dwd[0])
    c.px(30, 12, yel[5])
    c.px(32, 12, strw[5])

    # Classic steel hand saw angled across the kerf (handle at upper-back, blade cutting down-front)
    # Warm maple D-handle (x=27..31, y=2..7)
    c.rect(27, 2, 31, 6, mpl[0])
    c.rect(28, 3, 30, 5, mpl[4])
    c.px(28, 3, aka[6])
    c.px(29, 4, dwd[1])  # finger hole inside D-handle
    c.px(30, 5, mpl[3])
    # Brass saw-bolts joining handle to blade
    c.px(30, 6, yel[4])
    # Tapered polished steel saw blade slicing through kerf (x=29..34, y=6..17)
    blade_pts = [
        (29, 6), (30, 7), (30, 8), (31, 9), (31, 10),
        (31, 11), (32, 12), (32, 13), (32, 14), (33, 15), (33, 16),
    ]
    for i, (bx, by) in enumerate(blade_pts):
        c.px(bx, by, stl[6] if i % 2 == 0 else stl[5])     # sunlit upper spine
        c.px(bx + 1, by, stl[4])                           # blade flat
        c.px(bx - 1, by + 1, stl[2] if i % 2 == 0 else stl[3])  # serrated tooth edge
    c.px(33, 17, stl[1])  # blade tip emerging slightly below plank kerf!

    # Carpenter's steel L-square resting flat on center bench (x=15..18, y=10..13)
    c.hline(15, 18, 10, stl[5])
    c.vline(15, 10, 13, stl[4])

    # Fresh golden sawdust & tiny curled shavings on bench & floor under kerf
    for sx, sy, col in [
        (30, 15, yel[5]), (33, 15, strw[4]), (31, 26, yel[4]), (32, 27, strw[5]),
        (34, 28, yel[4]), (29, 28, cha[6]), (35, 27, strw[4]), (11, 28, yel[4]),
    ]:
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-crf-lumber.png (64x32, 4x2, Class A)
# 목공소 제재 목재·통나무 적재 랙:
# Heavy timber rack neatly stacked with sawn pale pine boards and cedar beams.
# ---------------------------------------------------------------------------
def make_crf_lumber() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    flw = R["floorwood"]
    strw = R["straw"]
    yel = R["yellow"]
    aka = R["aka"]
    stl = R["steel"]

    # Ground contact shadow under full 4-tile rack
    c.shadow_under(4, 61, 27, 29, dwd[0])
    c.hline(6, 59, 30, dwd[0])

    # 3 heavy dark-oak skid feet & rear stanchion posts (x=7, 31, 54)
    for px in (7, 31, 54):
        # Horizontal floor skid foot projecting front-to-back (y=25..29)
        c.rect(px - 1, 25, px + 3, 29, dwd[0])
        c.hline(px, px + 2, 26, dwd[4])
        c.hline(px, px + 2, 27, dwd[3])
        c.hline(px, px + 2, 28, dwd[2])
        # Rear vertical stanchion post rising to y=2
        draw_timber_post(c, px, 2, 26, w=3, dark=True)
        # Sunlit top end-cap of stanchion post (y=2)
        c.px(px + 1, 2, wod[5])

    # ---- TIER 1 (Bottom heavy tier, y=18..26) ----
    # Left bay (x=3..30): 3 thick square-hewn warm reddish cedar beams
    beam_specs = [
        (3, 29, 18, 21, aka[5], aka[4], aka[2]),   # upper-back cedar beam
        (3, 30, 20, 23, ced[5], flw[3], wod[3]),   # mid cedar beam
        (4, 30, 22, 26, aka[6], aka[4], aka[2]),   # front hero cedar beam
    ]
    for x0, x1, y0, y1, top_c, frt_c, shd_c in beam_specs:
        c.rect(x0, y0, x1, y1, dwd[0])
        c.hline(x0 + 1, x1 - 3, y0 + 1, top_c)
        if y1 - y0 >= 4:
            c.hline(x0 + 1, x1 - 3, y0 + 2, frt_c)
            c.hline(x0 + 1, x1 - 3, y1 - 1, shd_c)
        else:
            c.hline(x0 + 1, x1 - 3, y1 - 1, frt_c)
        # Crisp square end-grain on right face (x1-2..x1-1)
        c.rect(x1 - 2, y0 + 1, x1 - 1, y1 - 1, cha[6])
        c.px(x1 - 2, y0 + 1, yel[4])
        # Wood grain dash
        for gx in range(x0 + 4, x1 - 5, 6):
            c.px(gx, y0 + 1, flw[4])

    # Right bay (x=33..60): 3 rustic unpeeled round timber logs with bright growth-ring ends!
    logs = [
        (33, 58, 18, 22),  # back-top log
        (34, 59, 21, 25),  # back-right log
        (33, 60, 22, 26),  # front foreground log
    ]
    for x0, x1, y0, y1 in logs:
        c.rect(x0, y0, x1, y1, dwd[0])
        # Bark cylinder shading along barrel
        c.hline(x0 + 1, x1 - 4, y0 + 1, wod[5])
        c.hline(x0 + 1, x1 - 4, y0 + 2, wod[3])
        if y1 - y0 >= 4:
            c.hline(x0 + 1, x1 - 4, y1 - 1, dwd[2])
        for bx in range(x0 + 3, x1 - 5, 4):
            c.px(bx, y0 + 1, ced[4])
            c.px(bx + 1, y0 + 2, dwd[2])
        # Circular pale heartwood cut face on right end (x1-3..x1-1, y0+1..y1-1)
        c.rect(x1 - 3, y0 + 1, x1 - 1, y1 - 1, cha[5])
        c.px(x1 - 3, y0 + 1, yel[5])
        c.px(x1 - 2, y0 + 1, strw[5])
        c.px(x1 - 2, y0 + 2, cha[3])  # pith ring center
        c.px(x1 - 1, y0 + 2, yel[4])

    # Middle cantilever rack support arms jutting forward from the 3 posts at y=16..18
    for px in (7, 31, 54):
        c.rect(px - 1, 16, px + 3, 18, dwd[0])
        c.hline(px, px + 2, 17, wod[4])
        c.px(px + 1, 17, stl[4])  # iron bolt plate

    # ---- TIER 2 (Middle main stack, y=10..17): Sticker-stacked pale pine planks ----
    c.rect(3, 10, 60, 17, wod[0])
    # Visible 3/4 sunlit top plane of top pine board (y=11..13)
    c.hline(4, 59, 11, yel[5])
    c.hline(4, 59, 12, strw[5])
    c.hline(4, 59, 13, yel[4])
    # Pine wood grain streaks & knots across the long 56px top board
    for gx in range(7, 57, 7):
        c.hline(gx, gx + 2, 12, yel[4])
        c.px(gx + 4, 11, strw[4])
    for kx in (14, 27, 42, 51):
        c.px(kx, 12, cha[6])
    # Air-drying stacked plank front layers (y=14..16) with dark spacer stickers
    c.hline(4, 59, 14, cha[6])   # board 1 front edge
    c.hline(4, 59, 15, wod[1])   # dark air-gap + spacer stickers
    for sx in range(8, 56, 8):
        c.px(sx, 15, cha[5])     # pale wooden sticker block every 8px
    c.hline(4, 59, 16, yel[4])   # board 2 front edge
    # Right-side cut board ends (x=58..59)
    c.vline(58, 11, 14, cha[7])
    c.vline(59, 11, 16, cha[5])
    c.px(59, 15, wod[1])

    # Iron/hemp bundling straps wrapping Tier 2 stack cleanly in two bays
    for bx in (18, 44):
        c.vline(bx, 10, 17, stl[1])
        c.vline(bx, 11, 13, stl[5])
        c.px(bx, 14, stl[4])
        c.px(bx, 16, stl[3])

    # Upper cantilever rack support arms at y=8..10
    for px in (7, 31, 54):
        c.rect(px - 1, 8, px + 2, 10, dwd[0])
        c.px(px, 9, stl[4])

    # ---- TIER 3 (Upper rack tier, y=4..9): 2 neat bundles of seasoned ash & cedar laths ----
    # Left bundle (x=5..29, y=4..9): warm golden ash boards
    c.rect(5, 4, 29, 9, wod[0])
    c.hline(6, 28, 5, cha[7])
    c.hline(6, 28, 6, cha[6])
    c.hline(6, 28, 7, cha[5])
    c.hline(6, 28, 8, cha[4])
    for sx in (12, 23):
        c.vline(sx, 5, 8, strw[5])  # hemp tie cord
    c.vline(28, 5, 8, yel[5])       # bright end-grain

    # Right bundle (x=34..58, y=4..9): pale cream-pine & cedar trim strips
    c.rect(34, 4, 58, 9, wod[0])
    c.hline(35, 57, 5, ced[6])
    c.hline(35, 57, 6, ced[5])
    c.hline(35, 57, 7, wod[5])
    c.hline(35, 57, 8, ced[3])
    for sx in (40, 51):
        c.vline(sx, 5, 8, strw[5])
    c.vline(57, 5, 8, ced[6])

    # Re-expose front edge of top post tips (x=7, 31, 54 at y=2..4) for unmistakable rack silhouette
    for px in (7, 31, 54):
        draw_timber_post(c, px, 2, 4, w=3, dark=True)
        c.px(px + 1, 2, wod[5])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-crf-forge.png (48x48, 3x3, Class A)
# 마을 대장간 벽돌 화덕·풀무 노:
# Compact rustic brick blacksmith hearth glowing bright orange with leather bellows.
# ---------------------------------------------------------------------------
def draw_brick_wall(
    c: Canvas, x0: int, y0: int, x1: int, y1: int, sunlit_top: bool = False, shade_right: int = 0
) -> None:
    """Fill a region with staggered rustic red-brown running-bond bricks & warm mortar."""
    brk = R["brick"]
    rft = R["rooftile"]
    sol = R["soil"]
    aka = R["aka"]

    for y in range(y0, y1 + 1):
        row = (y - y0) // 3
        is_mortar_h = ((y - y0) % 3 == 2)
        offset = 3 if (row % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if is_mortar_h:
                col = sol[2] if x < x1 - shade_right else sol[1]
            elif ((x - x0 + offset) % 6 == 0):
                col = sol[2] if x < x1 - shade_right else sol[1]
            else:
                b_idx = ((x - x0 + offset) // 6 + row * 3) % 4
                if sunlit_top and y <= y0 + 2:
                    col = brk[5] if b_idx != 0 else aka[5]
                elif x >= x1 - shade_right:
                    col = brk[1] if b_idx % 2 == 0 else rft[1]
                else:
                    if b_idx == 0:
                        col = brk[3]
                    elif b_idx == 1:
                        col = brk[4]
                    elif b_idx == 2:
                        col = aka[3]
                    else:
                        col = rft[3]
                    # Top-left brick highlight fleck
                    if ((y - y0) % 3 == 0) and ((x - x0 + offset) % 6 == 1):
                        col = brk[5]
            c.px(x, y, col)


def make_crf_forge() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    brk = R["brick"]
    stn = R["stone"]
    flg = R["flagstone"]
    stl = R["steel"]
    kur = R["kuro"]
    aka = R["aka"]
    ora = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    sol = R["soil"]

    # Ground contact shadow under masonry hearth & bellows stand
    c.shadow_under(4, 45, 42, 45, dwd[0])
    c.hline(6, 33, 46, dwd[0])

    # ---- 1. Tapered Brick Chimney & Sloped Hood (x=8..28, y=2..21) ----
    # Chimney crown cap (x=10..26, y=2..6) with visible 3/4 dark flue opening
    c.rect(10, 2, 26, 6, brk[0])
    c.hline(11, 25, 3, stn[4])      # stone chimney coping top plane
    c.hline(13, 23, 3, kur[0])      # dark smoky flue mouth
    c.hline(11, 25, 4, stn[5])      # front stone lip catching light
    c.hline(11, 25, 5, brk[4])      # corbel brick course
    # Subtle warm smoke puff pixel at chimney lip
    c.px(17, 1, stn[3])
    c.px(19, 1, stn[4])

    # Upper chimney shaft (x=11..25, y=6..13)
    c.rect(11, 6, 25, 13, brk[0])
    draw_brick_wall(c, 12, 7, 24, 12, sunlit_top=False, shade_right=3)

    # Riveted wrought-iron strap binding chimney throat (x=10..26, y=13..14)
    c.rect(10, 13, 26, 14, stl[0])
    c.hline(11, 24, 13, stl[4])
    c.hline(11, 24, 14, stl[2])
    for rx in (12, 18, 24):
        c.px(rx, 13, stl[6])

    # Flared 3/4 brick forge hood sloping outward (y=15..21, widening from x=9..27 to x=6..30)
    for dy in range(7):
        y = 15 + dy
        spread = dy // 2 + 1
        lx = 10 - spread
        rx = 26 + spread
        c.hline(lx, rx, y, brk[0])
        for x in range(lx + 1, rx):
            if dy == 6:
                # Heavy iron lintel lip along bottom of hood (y=21)
                c.px(x, y, stl[3] if x < 24 else stl[2])
            elif x <= lx + 2:
                c.px(x, y, brk[5] if (x + y) % 2 == 0 else aka[5])
            elif x >= rx - 3:
                c.px(x, y, brk[1])
            else:
                c.px(x, y, brk[4] if ((x + dy * 2) % 4 != 0) else sol[2])
    c.hline(7, 22, 21, stl[4])  # sunlit iron hood brow

    # ---- 2. Main Brick & River-Stone Hearth Table (x=3..32, y=21..44) ----
    c.rect(3, 22, 32, 44, brk[0])

    # Visible 3/4 hearth top deck around the firepit (x=4..31, y=22..31)
    for y in range(22, 32):
        for x in range(4, 32):
            if y == 22:
                col = flg[4]
            elif y == 31:
                col = stn[5] if x < 27 else stn[3]  # sunlit front stone coping edge
            else:
                col = flg[3] if ((x + y) % 5 != 0) else stn[2]
            c.px(x, y, col)
    # Dark shadow directly under overhanging hood back (x=7..29, y=22..23)
    c.hline(7, 29, 22, kur[1])
    c.hline(8, 28, 23, flg[1])

    # Front brick elevation face (x=4..31, y=32..43)
    draw_brick_wall(c, 4, 32, 31, 43, sunlit_top=False, shade_right=4)
    # River-stone corner quoins on left & right pillars of hearth front
    for qy in (33, 37, 41):
        c.rect(4, qy, 6, qy + 1, stn[4])
        c.px(4, qy, stn[5])
        c.rect(29, qy, 31, qy + 1, stn[2])

    # Recessed arched ash-pit & coal storage alcove in front base (x=12..23, y=35..43)
    c.rect(12, 36, 23, 43, brk[0])
    c.hline(13, 22, 35, brk[0])
    # Brick arch lintel stones above alcove
    c.hline(13, 22, 34, brk[5])
    c.px(12, 35, brk[4])
    c.px(23, 35, brk[2])
    # Dark interior alcove + heap of black forge coal & warm fallen ember speck
    c.rect(13, 36, 22, 43, kur[0])
    c.ellipse(17.5, 41.5, 4.2, 2.0, kur[2])
    c.px(16, 40, kur[4])
    c.px(18, 41, kur[3])
    c.px(17, 39, aka[5])  # tiny glowing ember in ash pit

    # ---- 3. Glowing Coal Firebed on Hearth Top (x=8..27, y=23..30) ----
    # Raised cast-iron firepot rim & mound of dark charcoal
    c.ellipse(17.5, 26.5, 8.8, 3.6, kur[0])
    c.ellipse(17.5, 26.5, 7.8, 3.0, kur[1])
    # Outer cherry-red coals
    c.ellipse(17.5, 26.5, 6.2, 2.4, red[2])
    c.ellipse(17.5, 26.3, 5.2, 2.0, aka[4])
    # Bright orange & white-hot core fanned by right-side tuyere!
    c.ellipse(18.0, 26.2, 3.8, 1.5, aka[6])
    c.ellipse(18.2, 26.2, 2.3, 1.0, yel[5])
    # Individual coal chunks interrupting smooth ellipse (crisp pixel texture, zero pillow shading!)
    for cx_p, cy_p, col in [
        (12, 26, kur[2]), (14, 25, red[3]), (15, 27, aka[6]), (17, 25, yel[4]),
        (19, 27, aka[7]), (21, 25, ora[5]), (23, 26, red[3]), (16, 28, kur[1]),
        (20, 24, kur[2]), (22, 27, aka[5]), (13, 27, aka[4]),
    ]:
        c.px(cx_p, cy_p, col)

    # Half-forged iron bar heating in the coals (sticking out front-left x=5..16, y=27..31)
    c.line(6, 30, 14, 27, stl[2])
    c.line(6, 29, 14, 26, stl[5])
    c.px(15, 26, aka[6])  # orange-hot tip buried in coals!
    c.px(16, 26, yel[5])

    # Iron fire poker hanging on left stone lip (x=4..5, y=31..40)
    c.vline(5, 31, 39, stl[2])
    c.px(5, 31, stl[5])
    c.px(6, 39, stl[3])

    # ---- 4. Right-Side Double-Chamber Leather Blacksmith Bellows (x=30..45, y=15..43) ----
    # Timber bellows frame stand (x=34..44, y=30..43)
    draw_timber_post(c, 35, 31, 43, w=2, dark=True)
    draw_timber_post(c, 42, 31, 43, w=2, dark=True)
    c.hline(35, 43, 39, dwd[2])

    # Forged iron tuyere pipe feeding air from bellows nozzle into right wall of firebed (x=28..33, y=26..28)
    c.rect(28, 26, 33, 28, stl[0])
    c.hline(28, 33, 26, stl[5])
    c.hline(28, 33, 27, stl[3])

    # Pear-shaped bellows body (wider rounded rear on right x=44, tapering left to nozzle x=32)
    # Lower & middle pleated tan leather chambers (y=25..33)
    for x in range(32, 45):
        t = (x - 32) / 12.0  # 0.0 at nozzle -> 1.0 at wide rear
        half_w = int(1.2 + 3.2 * (t ** 0.75))
        cy_top = 25
        # Pleated dark/tan leather accordion folds below wooden top paddle
        for y in range(cy_top + 1, cy_top + 5 + half_w // 2):
            fold = ((y - cy_top) % 2 == 0)
            c.px(x, y, cha[2] if fold else cha[4])
        c.px(x, cy_top + 5 + half_w // 2, dwd[0])  # bottom wooden board outline

    # Top wooden bellows paddle in crisp 3/4 perspective (x=32..45, y=21..27)
    for x in range(32, 46):
        t = (x - 32) / 13.0
        ry = 1.0 + 2.8 * (t ** 0.8)
        cy = 24.5
        y_lo = int(cy - ry)
        y_hi = int(cy + ry)
        for y in range(y_lo, y_hi + 1):
            if x == 32 or x == 45 or y == y_lo or y == y_hi:
                c.px(x, y, dwd[0])
            elif y == y_lo + 1:
                c.px(x, y, cha[6])  # sunlit top oak edge
            elif x >= 42 and y >= int(cy):
                c.px(x, y, wod[3])
            else:
                c.px(x, y, cha[5] if (x + y) % 3 != 0 else wod[5])

    # Brass tack rivets along leather seam + circular air-valve hole on top paddle
    for rx, ry in [(35, 24), (38, 23), (41, 22), (43, 24), (41, 26), (37, 26)]:
        c.px(rx, ry, yel[4])
    c.rect(39, 24, 40, 25, dwd[1])  # central leather flapper valve

    # Overhead wooden rocker-arm pump handle pole (x=34..45, y=15..22)
    c.vline(36, 17, 23, dwd[2])     # pivot upright post
    c.vline(37, 17, 23, wod[4])
    c.line(34, 15, 44, 19, dwd[0])  # lever pole outline
    c.line(34, 16, 44, 20, cha[6])  # sunlit ash pump handle
    c.px(41, 20, stl[4])            # iron pull rod down to top paddle
    c.px(41, 21, stl[3])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-crf-anvil.png (32x32, 2x2, Class A)
# 대장간 참나무 받침대 위 강철 모루:
# Heavy steel blacksmith anvil mounted on a banded oak stump beside tongs and hammer.
# ---------------------------------------------------------------------------
def make_crf_anvil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    cw = R["coolwhite"]
    kur = R["kuro"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    strw = R["straw"]
    yel = R["yellow"]

    # Ground contact shadow
    c.shadow_oval(16.0, 27.5, 10.5, 3.0, dwd[0])

    # ---- 1. Massive Peeled Oak Stump Base (x=7..23, y=15..29) ----
    # Flaring root toes at base (y=27..29)
    c.rect(6, 27, 24, 29, dwd[0])
    c.hline(7, 23, 27, wod[3])
    c.hline(8, 22, 28, wod[2])
    c.px(6, 29, None)
    c.px(24, 29, None)
    c.px(11, 28, wod[4])
    c.px(16, 28, dwd[2])

    # Cylindrical rugged oak stump body (x=8..22, y=16..27)
    for y in range(16, 28):
        c.px(8, y, dwd[0])
        c.px(22, y, dwd[0])
        for x in range(9, 22):
            if x <= 11:
                col = ced[4] if (y % 3 != 0) else wod[4]  # sunlit left bark
            elif x <= 16:
                col = wod[4] if ((x + y) % 4 != 0) else wod[3]
            elif x <= 19:
                col = wod[2] if (y % 2 == 0) else wod[3]
            else:
                col = dwd[2]  # deep right cylinder shadow
            # Vertical bark fissures
            if x in (12, 17) and y % 2 == 1:
                col = dwd[1]
            c.px(x, y, col)

    # Pale sawn oak end-grain top plane of stump (visible rim around anvil base, y=15..18)
    c.ellipse(15.0, 16.5, 7.2, 2.3, dwd[0])
    c.ellipse(15.0, 16.5, 6.3, 1.7, cha[6])
    c.hline(10, 19, 16, strw[5])

    # Riveted forged-iron binding hoop tightly clamping stump waist (y=21..22)
    c.rect(8, 21, 22, 22, stl[0])
    c.hline(9, 18, 21, stl[4])
    c.hline(19, 21, 21, stl[2])
    c.hline(9, 17, 22, stl[2])
    c.px(11, 21, stl[6])  # bright rivet left
    c.px(17, 21, stl[5])  # center rivet

    # ---- 2. Heavy Forged London-Pattern Steel Anvil (x=2..27, y=5..17) ----
    # Wide forged anvil feet bolted onto oak stump top (x=9..21, y=14..17)
    c.rect(9, 14, 21, 16, stl[0])
    c.hline(10, 20, 15, stl[3])
    c.hline(10, 15, 14, stl[4])
    c.px(10, 16, stl[5])  # left hold-down iron staple lug
    c.px(20, 16, stl[2])  # right staple lug
    c.hline(12, 18, 17, stl[0])

    # Curved narrow anvil waist (x=11..19, y=10..14)
    c.rect(11, 10, 19, 14, stl[0])
    c.rect(12, 11, 18, 13, stl[2])
    c.vline(12, 11, 13, stl[4])  # sunlit front-left bevel of waist
    c.vline(13, 11, 13, stl[3])
    c.vline(18, 11, 13, stl[1])  # shaded right hollow

    # Tapered conical horn pointing left (x=2..9, y=6..11)
    # Conical silhouette narrowing toward x=2
    for x in range(2, 10):
        if x <= 3:
            y0, y1 = 8, 9
        elif x <= 5:
            y0, y1 = 7, 10
        else:
            y0, y1 = 6, 11
        c.vline(x, y0, y1, stl[0])
        if y1 - y0 >= 2:
            c.px(x, y0 + 1, stl[5] if x >= 5 else stl[4])  # sunlit upper curve of horn
        if y1 - y0 >= 3:
            c.px(x, y0 + 2, stl[3])
        if y1 - y0 >= 4:
            c.px(x, y1 - 1, stl[1])
    c.px(2, 8, stl[4])
    # Cutting step shelf between horn and main face (x=8..9, y=6..9)
    c.px(8, 7, stl[5])
    c.px(9, 7, stl[4])

    # Polished flat top working face + overhanging right heel (x=9..27, y=5..10)
    c.rect(9, 5, 27, 10, stl[0])
    # Top working plane (y=6..8) catching crisp top-left daylight
    c.hline(10, 26, 6, cw[4])   # bright top-rear specular bevel
    c.hline(10, 26, 7, stl[6])  # polished high-carbon steel face
    c.hline(10, 26, 8, stl[5])  # front working plane
    # Front vertical edge of top plate & heel overhang (y=9..10)
    c.hline(10, 26, 9, stl[3])
    c.hline(19, 26, 10, stl[1])  # under-heel overhang shadow
    # Square hardy hole & round pritchel hole on right heel!
    c.rect(22, 7, 23, 7, kur[0])  # hardy hole
    c.px(25, 7, kur[1])           # pritchel hole

    # ---- 3. Blacksmith Cross-Peen Hammer & Tongs ----
    # Cross-peen hammer resting diagonally across right stump rim (handle down-left to head)
    c.line(13, 19, 18, 15, cha[6])
    c.px(13, 19, cha[7])
    c.rect(17, 14, 19, 16, stl[1])
    c.px(17, 14, stl[5])
    c.px(18, 15, stl[4])

    # Long wrought-iron tongs leaning against right side of stump (x=23..28, y=15..28)
    c.line(24, 16, 27, 28, stl[1])
    c.line(25, 16, 26, 28, stl[3])
    # Pincer jaws at top (y=14..16)
    c.px(24, 14, stl[5])
    c.px(26, 14, stl[4])
    c.px(25, 15, yel[4])  # brass/iron pivot rivet

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-crf-quench.png (32x32, 2x2, Class A)
# 대장간 담금질 물통·편자 거치대:
# Iron-hooped oak quenching barrel steaming faintly beside a rack of fresh horseshoes.
# ---------------------------------------------------------------------------
def make_crf_quench() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    cw = R["coolwhite"]
    whi = R["white"]
    aka = R["aka"]

    # Ground contact shadow under barrel & rack + small dark splash puddle
    c.shadow_oval(11.0, 27.5, 8.2, 2.8, dwd[0])
    c.shadow_under(19, 29, 27, 29, dwd[0])
    # Damp water splash puddle on workshop floor between barrel & rack (x=15..19, y=28..29)
    c.hline(16, 19, 29, gls[2])
    c.px(17, 28, gls[4])
    c.px(18, 29, gls[5])

    # ---- 1. Iron-Hooped Oak Quenching Barrel (x=2..18, y=8..28) ----
    # Coopered bulging barrel body (y=11..27)
    for y in range(11, 28):
        bulge = 1 if 15 <= y <= 23 else 0
        lx = 3 - bulge
        rx = 17 + bulge
        if y == 27:
            lx, rx = 4, 16
        c.px(lx, y, dwd[0])
        c.px(rx, y, dwd[0])
        for x in range(lx + 1, rx):
            if y == 27:
                col = dwd[1]
            elif x <= lx + 3:
                col = cha[5] if x == lx + 2 else wod[5]  # sunlit left oak staves
            elif x <= 11:
                col = wod[4]
            elif x <= 14:
                col = wod[3]
            else:
                col = wod[2] if x < rx - 1 else dwd[2]
            # Vertical coopered stave seams every 3px
            if x in (6, 9, 12, 15) and y < 27:
                col = dwd[2] if x >= 12 else wod[2]
            c.px(x, y, col)

    # Two riveted forged-iron barrel hoops (upper hoop y=15..16, lower hoop y=22..23)
    for hy in (15, 22):
        bulge = 1
        lx, rx = 3 - bulge, 17 + bulge
        c.rect(lx, hy, rx, hy + 1, stl[0])
        c.hline(lx + 1, 11, hy, stl[4])
        c.hline(12, rx - 1, hy, stl[2])
        c.hline(lx + 1, 10, hy + 1, stl[3])
        c.px(5, hy, stl[6])   # bright rivet
        c.px(11, hy, stl[5])  # center rivet
        c.px(15, hy, stl[3])

    # 3/4 elliptical open barrel rim & cool quenching water (cx=10, cy=10.5, rx=7.5, ry=3.2)
    c.ellipse(10.0, 10.5, 7.6, 3.3, dwd[0])
    c.ellipse(10.0, 10.5, 6.7, 2.6, cha[5])   # sunlit oak stave rim thickness
    c.ellipse(10.0, 10.7, 5.7, 2.0, gls[1])   # dark barrel interior water shadow
    c.ellipse(10.0, 11.0, 5.0, 1.6, gls[3])   # deep cool quench water
    # Concentric water ripple ring from freshly plunged blade!
    c.hline(7, 13, 11, tea[4])
    c.hline(8, 12, 10, gls[5])
    c.px(9, 11, gls[6])

    # Hot-quenched steel sword/bar handle & tang sticking out of the water at x=8..9, y=5..11
    c.vline(8, 6, 10, stl[1])
    c.vline(9, 6, 10, stl[5])
    c.hline(7, 10, 7, stl[4])   # crossguard
    c.px(8, 5, cha[5])          # pommel grip
    c.px(9, 10, aka[5])         # residual cherry glow right at waterline!

    # Faint crisp pixel steam wisps rising above water (binary alpha 255, light cool-white pixels)
    for sx, sy, col in [
        (6, 7, cw[4]), (6, 6, whi[5]), (7, 4, cw[3]),
        (12, 7, cw[5]), (13, 6, whi[6]), (12, 4, cw[4]), (13, 3, cw[3]),
        (10, 3, whi[5]),
    ]:
        c.px(sx, sy, col)

    # ---- 2. Right-Side Wrought-Iron & Timber Horseshoe Rack (x=19..29, y=10..28) ----
    # Upright rack posts & trestle feet
    c.rect(20, 26, 22, 28, dwd[0])
    c.rect(27, 26, 29, 28, dwd[0])
    c.px(21, 27, wod[4])
    c.px(28, 27, wod[3])
    c.vline(21, 10, 27, dwd[1])
    c.vline(22, 10, 27, wod[4])
    c.vline(28, 10, 27, dwd[1])
    c.vline(29, 10, 27, wod[3])

    # Two horizontal iron hanging bars (y=12 and y=19)
    for by in (12, 19):
        c.hline(20, 29, by, stl[1])
        c.hline(21, 28, by - 1, stl[4])

    # Helper for crisp U-shaped forged horseshoe (3x4 px) hanging on bar
    def draw_horseshoe(hx: int, hy: int, warm: bool = False) -> None:
        c1 = aka[5] if warm else stl[5]
        c2 = aka[3] if warm else stl[3]
        out = dwd[0] if warm else stl[0]
        # Left & right heels pointing down, arch at bottom or hung inverted over peg
        c.vline(hx, hy, hy + 3, c1)
        c.vline(hx + 2, hy, hy + 3, c2)
        c.px(hx + 1, hy + 3, c1)
        c.px(hx + 1, hy, out)  # peg gap inside U

    # Top bar: 2 fresh steel horseshoes (x=22, x=25)
    draw_horseshoe(22, 13, warm=False)
    draw_horseshoe(25, 13, warm=True)   # freshly forged warm-bronze tempered horseshoe!
    # Lower bar: 2 cool steel horseshoes (x=22, x=25)
    draw_horseshoe(22, 20, warm=False)
    draw_horseshoe(25, 20, warm=False)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-crf-wheel.png (32x32, 2x2, Class A)
# 도자기 공방 물레·점토 작업대:
# Wooden potter kick-wheel spinning a wet clay vase beside a sponge and slip bowl.
# ---------------------------------------------------------------------------
def make_crf_wheel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    stn = R["stone"]
    stl = R["steel"]
    crm = R["cream"]
    kin = R["kinari"]
    aka = R["aka"]
    ora = R["orange"]
    yel = R["yellow"]
    sol = R["soil"]

    # Ground contact shadow
    c.shadow_under(4, 29, 27, 29, dwd[0])

    # ---- 1. Heavy Timber Kick-Wheel Frame & Lower Flywheel (x=4..28, y=16..29) ----
    # Back legs & lower stretcher frame
    draw_timber_post(c, 7, 16, 26, w=2, dark=True)
    draw_timber_post(c, 23, 16, 26, w=2, dark=True)
    c.hline(6, 26, 24, dwd[1])

    # Large heavy stone/wood kick-flywheel near floor (cx=13.5, cy=24.5, rx=7.2, ry=2.6)
    c.ellipse(13.5, 24.8, 7.4, 2.7, dwd[0])
    c.ellipse(13.5, 24.5, 6.6, 2.1, stn[3])
    c.ellipse(13.5, 24.2, 5.6, 1.5, stn[4])
    # Flywheel spoke grooves & sunlit rim
    c.hline(9, 17, 23, stn[5])
    c.px(11, 24, stn[1])
    c.px(16, 24, stn[1])

    # Central vertical steel drive spindle connecting kick-flywheel to upper wheel-head
    c.vline(13, 17, 24, stl[2])
    c.vline(14, 17, 24, stl[5])

    # Front timber legs of table (x=4..6, x=25..27, y=17..28)
    for lx in (4, 25):
        c.rect(lx, 17, lx + 2, 28, dwd[0])
        c.vline(lx + 1, 18, 27, wod[5] if lx == 4 else wod[4])

    # Small rustic potter's wooden work stool tucked at front-right/left (x=2..7, y=21..29)
    c.rect(2, 21, 7, 24, dwd[0])
    c.hline(3, 6, 22, cha[6])
    c.hline(3, 6, 23, cha[4])
    c.vline(3, 24, 29, dwd[1])
    c.vline(6, 24, 29, wod[3])

    # ---- 2. Raised Wooden Splash-Pan & Side Tool Shelf (x=3..28, y=8..18) ----
    c.rect(3, 8, 28, 18, dwd[0])
    # Front wooden apron board (y=16..17)
    c.hline(4, 27, 16, wod[4])
    c.hline(4, 27, 17, wod[2])

    # Top splash-pan box (left bay x=4..20, y=9..15) + plank tool deck (right bay x=21..27, y=9..15)
    # Recessed clay-spattered splash pan interior
    c.rect(4, 9, 20, 15, wod[2])
    c.box_outline(4, 9, 20, 15, cha[5])  # sunlit wooden rim around splash pan
    c.hline(5, 19, 10, sol[2])           # shaded inner wall of trough
    # Creamy clay slip spatters inside splash pan
    c.px(6, 13, kin[3])
    c.px(18, 12, aka[5])
    c.px(7, 14, cha[6])

    # Right side wooden tool shelf plane (x=21..27, y=9..15)
    for y in range(9, 16):
        c.hline(21, 27, y, ced[5] if y % 2 == 1 else cha[5])
    c.vline(20, 9, 15, dwd[1])  # divider lip

    # ---- 3. Spinning Wheel-Head & Wet Thrown Terracotta Clay Vase (cx=12.5) ----
    # Circular metal/stone wheel-head disc (cx=12.5, cy=13.0, rx=5.2, ry=2.2)
    c.ellipse(12.5, 13.0, 5.2, 2.2, stl[1])
    c.ellipse(12.5, 12.8, 4.5, 1.7, stn[5])
    c.hline(9, 15, 13, kin[4])  # concentric wet clay slip ring

    # Freshly thrown wet terracotta vase spinning in center (x=9..16, y=3..12)
    # Plump rounded belly (y=7..12), narrow neck (y=5..6), flared lip with 3/4 dark mouth (y=3..4)
    vase_rows = [
        (3, 11, 14),  # flared top lip
        (4, 11, 14),  # upper lip & dark mouth
        (5, 11, 14),  # narrow neck
        (6, 10, 15),  # shoulder
        (7, 9, 16),   # upper belly
        (8, 9, 16),   # widest belly
        (9, 9, 16),   # lower belly
        (10, 10, 15), # taper to foot
        (11, 10, 15), # wet clay foot flared onto wheel-head
    ]
    for vy, vx0, vx1 in vase_rows:
        c.px(vx0, vy, aka[1])
        c.px(vx1, vy, aka[0])
        for vx in range(vx0 + 1, vx1):
            if vy == 3:
                col = aka[6] if vx <= 12 else aka[5]
            elif vy == 4 and vx in (12, 13):
                col = aka[1]  # hollow 3/4 vase mouth opening!
            elif vx == vx0 + 1:
                col = aka[7] if vy in (6, 7, 8) else aka[6]  # glossy wet clay specular streak!
            elif vx == vx0 + 2:
                col = ora[4] if (vy % 2 == 0) else aka[5]    # horizontal throwing rib rings
            elif vx == vx1 - 1:
                col = aka[2]
            else:
                col = aka[4]
            c.px(vx, vy, col)

    # ---- 4. Potter's Slip Bowl, Sea Sponge & Trim Rib on Side Shelf (x=21..27) ----
    # Small bowl of white clay slip/water (x=22..26, y=8..11)
    c.rect(22, 8, 26, 11, sol[0])
    c.hline(23, 25, 8, crm[6])   # white slip surface
    c.hline(23, 25, 9, crm[5])
    c.hline(23, 25, 10, sol[4])  # bowl front exterior

    # Bright golden-yellow potter's sponge (x=22..25, y=12..14)
    c.rect(22, 12, 25, 14, cha[3])
    c.rect(23, 12, 24, 13, yel[4])
    c.px(22, 12, yel[5])
    c.px(24, 13, cha[5])  # sponge pores

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-crf-kiln.png (48x48, 3x3, Class A)
# 도자기 공방 둥근 황토 가마:
# Domed clay-and-brick pottery kiln with arched firebox door and cooling chimney.
# ---------------------------------------------------------------------------
def make_crf_kiln() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cha = R["cha"]
    ora = R["orange"]
    aka = R["aka"]
    brk = R["brick"]
    sol = R["soil"]
    ear = R["earth"]
    stn = R["stone"]
    flg = R["flagstone"]
    stl = R["steel"]
    kur = R["kuro"]
    yel = R["yellow"]
    wod = R["wood"]
    dwd = R["darkwood"]
    strw = R["straw"]

    # Ground contact shadow
    c.shadow_oval(24.5, 42.0, 20.5, 4.5, dwd[0])

    # ---- 1. Circular Cobblestone Plinth Base (x=4..43, y=35..44) ----
    c.ellipse(23.5, 39.5, 19.5, 5.2, stn[0])
    for y in range(35, 45):
        for x in range(4, 44):
            if c.get_a(x, y) == 255:
                dx = (x - 23.5) / 19.5
                dy = (y - 39.5) / 5.2
                if dx * dx + dy * dy <= 0.88:
                    # Cobblestone masonry pattern
                    joint = ((x + (y % 2) * 3) % 5 == 0) or (y % 3 == 0)
                    if joint:
                        c.px(x, y, stn[1])
                    elif x < 18 and y < 41:
                        c.px(x, y, stn[5] if (x + y) % 3 == 0 else flg[4])
                    elif x > 32:
                        c.px(x, y, stn[2])
                    else:
                        c.px(x, y, stn[3] if (x % 2 == 0) else flg[3])

    # ---- 2. Rear-Right Cooling Brick Chimney Stack (x=33..41, y=2..28) ----
    c.rect(33, 4, 41, 28, brk[0])
    draw_brick_wall(c, 34, 5, 40, 27, sunlit_top=False, shade_right=2)
    # Corbeled terracotta chimney cap (x=32..42, y=2..5) with dark 3/4 top flue opening
    c.rect(32, 2, 42, 5, brk[0])
    c.hline(33, 41, 2, aka[6])
    c.hline(35, 39, 3, kur[0])   # open cooling flue top mouth
    c.hline(33, 41, 4, brk[5])
    # Iron damper slide plate sticking out side of chimney at y=13
    c.hline(41, 44, 13, stl[3])
    c.px(44, 13, stl[5])

    # ---- 3. Beehive Domed Ochre-Clay & Brick Pottery Kiln (cx=22.5, y=7..39) ----
    # Beehive profile: broad cylindrical lower drum (y=24..38) curving into hemispherical dome (y=7..24)
    cx = 22.5
    for y in range(7, 39):
        if y < 25:
            # Dome curvature from y=7 (top) down to y=25 (equator)
            ny = (25.0 - y) / 18.0
            rx = 16.5 * ((max(0.0, 1.0 - ny * ny)) ** 0.5)
        else:
            # Slightly battered thick lower clay wall (y=25..38)
            rx = 16.5 + (y - 25) * 0.08
        lx = int(round(cx - rx))
        rx_i = int(round(cx + rx))
        if rx_i <= lx:
            continue
        for x in range(lx, rx_i + 1):
            # Outer warm dark-brown clay contour
            if x == lx or x == rx_i or y == 7 or (y == 38):
                c.px(x, y, cha[0])
                continue
            if y == 8 and (x <= lx + 2 or x >= rx_i - 2):
                c.px(x, y, cha[1])
                continue

            # Normalized 3D dome surface normal approximation for top-left key light (NO pillow shading!)
            nx = (x - cx) / max(rx, 1.0)
            ny_l = (y - 22.0) / 16.0
            light = -0.62 * nx - 0.58 * ny_l + 0.32

            # Horizontal clay plaster coil ribs every 5px
            is_rib = (y in (13, 19, 25, 31))
            if is_rib:
                light -= 0.14
            elif y in (14, 20, 26, 32):
                light += 0.08

            if light >= 0.55:
                col = cha[7] if ((x + y) % 4 != 0) else ora[5]
            elif light >= 0.30:
                col = cha[6] if ((x * 3 + y) % 5 != 0) else ora[4]
            elif light >= 0.06:
                col = cha[5] if ((x + y * 2) % 4 != 0) else ora[3]
            elif light >= -0.20:
                col = cha[4] if ((x + y) % 3 != 0) else ear[2]
            else:
                col = cha[2] if x < rx_i - 2 else cha[1]

            c.px(x, y, col)

    # Exposed weathered red-firebrick patches & side buttresses baked into the clay dome
    brick_patches = [
        (9, 24), (10, 24), (8, 25), (9, 25),
        (30, 18), (31, 18), (31, 19), (32, 19),
        (33, 27), (34, 27), (34, 28), (35, 28),
    ]
    for bx, by in brick_patches:
        if c.get_a(bx, by) == 255:
            c.px(bx, by, brk[4] if bx < 22 else brk[2])

    # Iron tension band encircling kiln waist (y=26..27) to resist firing expansion
    for x in range(6, 39):
        if c.get_a(x, 26) == 255 and c.get_a(x, 27) == 255:
            c.px(x, 26, stl[4] if x < 24 else stl[2])
            c.px(x, 27, stl[1])

    # Two ceramic spy-hole / vent plugs on upper dome (with subtle amber peephole glow)
    for vx, vy in [(14, 16), (29, 16)]:
        c.rect(vx, vy, vx + 2, vy + 2, stn[1])
        c.px(vx, vy, stn[5])
        c.px(vx + 1, vy + 1, aka[6])  # glowing kiln peephole slit!

    # ---- 4. Protruding Arched Brick Firebox Tunnel & Doorway (x=13..31, y=23..42) ----
    # 3/4 Barrel-vaulted brick tunnel top & front arch
    for y in range(23, 43):
        arch_cut = 0
        if y == 23:
            arch_cut = 4
        elif y == 24:
            arch_cut = 2
        elif y == 25:
            arch_cut = 1
        lx = 13 + arch_cut
        rx_i = 31 - arch_cut
        for x in range(lx, rx_i + 1):
            if x == lx or x == rx_i or y == 23 or y == 42:
                c.px(x, y, brk[0])
            elif y <= 26:
                # Sunlit 3/4 top vault of protruding brick tunnel
                c.px(x, y, aka[6] if x < 23 else brk[5])
            else:
                # Front radial brick arch masonry
                joint = ((x + y) % 3 == 0)
                if joint:
                    c.px(x, y, sol[2])
                else:
                    c.px(x, y, brk[4] if x < 24 else brk[3])

    # Recessed arched firebox opening (x=17..27, y=29..42)
    for y in range(29, 42):
        inset = 2 if y == 29 else (1 if y == 30 else 0)
        for x in range(17 + inset, 28 - inset):
            c.px(x, y, kur[0])

    # Stacked refractory firebrick baffle & glowing ceramic-firing embers inside mouth!
    # Glowing orange/gold kiln floor & embers (y=36..41)
    c.rect(18, 37, 26, 41, aka[4])
    c.rect(19, 38, 25, 40, aka[6])
    c.hline(20, 24, 39, yel[5])
    # Checkerboard refractory brick stack dry-blocking half the kiln mouth (so heat glows between gaps!)
    for by in (33, 35, 37, 39):
        for bx in (18, 21, 24):
            if (bx + by) % 2 == 1:
                c.rect(bx, by, bx + 1, by + 1, brk[2])
                c.px(bx, by, aka[5])  # firelit inner edge
    # Visible silhouette of a glowing fired ceramic jar peeking inside upper chamber (x=21..23, y=31..34)
    c.rect(21, 31, 23, 34, aka[5])
    c.px(22, 32, ora[5])

    # Small stack of split cordwood billets beside left stone plinth (x=3..11, y=36..43)
    for lx, ly in [(4, 39), (7, 39), (5, 37)]:
        c.rect(lx, ly, lx + 4, ly + 2, dwd[0])
        c.hline(lx + 1, lx + 2, ly + 1, wod[4])
        c.px(lx + 3, ly + 1, yel[4])  # bright split-wood end grain

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-crf-pot-sh.png (48x48, 3x3, Class A)
# 완성된 청자·테라코타 도자기 선반:
# Wooden workshop shelving displaying glazed ceramic pitchers, bowls, and planters.
# ---------------------------------------------------------------------------
def make_crf_pot_sh() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    flw = R["floorwood"]
    tea = R["teal"]
    mid = R["midori"]
    blu = R["blue"]
    crm = R["cream"]
    whi = R["white"]
    kin = R["kinari"]
    aka = R["aka"]
    ora = R["orange"]
    brk = R["brick"]
    strw = R["straw"]

    # Ground contact shadow
    c.shadow_under(5, 44, 42, 45, dwd[0])

    # ---- 1. Open-Framed 3/4 Rustic Timber Shelving Unit (x=4..43, y=3..44) ----
    # Back upright posts (x=7..8, x=23..24, x=39..40, y=3..39)
    for bx in (7, 23, 39):
        draw_timber_post(c, bx, 3, 40, w=2, dark=True)

    # Diagonal wooden rear X-braces visible through open shelves (adds rich workshop depth!)
    c.line(9, 14, 22, 23, dwd[2])
    c.line(22, 14, 9, 23, dwd[2])
    c.line(25, 14, 38, 23, dwd[2])
    c.line(38, 14, 25, 23, dwd[2])
    c.line(9, 27, 22, 36, dwd[2])
    c.line(25, 27, 38, 36, dwd[2])

    # Helper to draw one 3/4 horizontal wooden shelf slab (visible top depth + front lip)
    def draw_shelf_slab(y_top: int) -> None:
        # y_top..y_top+3 = 3/4 top plank surface, y_top+4..y_top+5 = front edge, y_top+6 = outline
        c.rect(4, y_top, 43, y_top + 6, dwd[0])
        c.hline(5, 42, y_top + 1, ced[5])
        c.hline(5, 42, y_top + 2, flw[4])
        c.hline(5, 42, y_top + 3, ced[6])  # sunlit front plank brow
        c.hline(5, 42, y_top + 4, wod[4])  # front plank elevation
        c.hline(5, 42, y_top + 5, wod[2])
        # Center post notch
        c.vline(23, y_top + 1, y_top + 3, wod[3])

    # Draw bottom, middle, and top shelves back-to-front with their ceramics!

    # ==== BOTTOM SHELF (slab y=34..40, ceramics y=26..37) ====
    draw_shelf_slab(34)
    # 1) Twin wide-rimmed terracotta garden planters (left bay x=8..14 & x=15..21, y=28..37)
    for px, tall in [(8, 0), (15, 1)]:
        y0 = 28 - tall
        c.rect(px, y0, px + 5, 36, aka[0])
        c.hline(px, px + 5, y0, aka[6])       # flared planter rim lip
        c.hline(px + 1, px + 4, y0, aka[1])   # dark hollow planter mouth
        c.hline(px, px + 5, y0 + 1, aka[5])   # embossed terracotta rim band
        c.rect(px + 1, y0 + 2, px + 4, 35, aka[4])
        c.vline(px + 1, y0 + 2, 35, aka[6])   # sunlit left terracotta curve
        c.vline(px + 4, y0 + 2, 35, brk[2])   # shaded right curve
    # 2) Deep cobalt-blue glazed storage crock with wooden lid (right bay x=26..32, y=27..37)
    c.rect(26, 28, 32, 36, blu[0])
    c.rect(27, 29, 31, 35, blu[3])
    c.vline(27, 29, 35, blu[4])
    c.px(27, 30, blu[5])                      # glossy cobalt glaze highlight!
    c.vline(31, 29, 35, blu[1])
    c.hline(27, 31, 28, cha[5])               # snug cork/wood lid
    c.px(29, 27, cha[6])                      # lid knob
    # 3) Pair of pale unglazed bisque-fired clay pots drying at x=34..39, y=30..36
    c.rect(34, 30, 39, 36, cha[2])
    c.rect(35, 31, 38, 35, strw[4])
    c.vline(35, 31, 35, strw[5])
    c.hline(35, 38, 30, cha[6])

    # ==== MIDDLE SHELF (slab y=21..27, ceramics y=14..24) ====
    draw_shelf_slab(21)
    # 1) Two neat stacks of glazed celadon & cobalt-rimmed bowls (x=8..14, y=16..23)
    for sy_b, rim_c, body_c in [(21, tea[5], tea[3]), (19, whi[6], blu[4]), (17, tea[5], tea[4])]:
        c.rect(8, sy_b, 14, sy_b + 2, tea[0])
        c.hline(9, 13, sy_b, rim_c)
        c.hline(9, 13, sy_b + 1, body_c)
    # 2) Plump speckled cream stoneware jar/teapot (x=16..21, y=15..23)
    c.rect(16, 16, 21, 23, kin[0])
    c.rect(17, 17, 20, 22, crm[5])
    c.vline(17, 17, 22, whi[6])
    c.vline(20, 17, 22, crm[3])
    c.hline(17, 20, 19, blu[3])  # folk blue brush band around belly!
    c.hline(17, 20, 15, cha[5])
    # 3) Glossy terracotta wide-bellied water pitcher with handle (x=26..32, y=14..23)
    c.rect(26, 16, 31, 23, aka[0])
    c.rect(27, 17, 30, 22, aka[4])
    c.vline(27, 17, 22, aka[6])
    c.px(27, 18, ora[5])
    c.rect(27, 14, 30, 16, aka[1])
    c.hline(27, 29, 14, aka[6])  # spout lip
    c.px(32, 16, aka[4])         # curved terracotta loop handle
    c.px(32, 17, aka[4])
    c.px(32, 18, aka[3])
    # 4) Twin jade-mint celadon bud vases (x=34..39, y=15..23)
    for vx, vh in [(34, 15), (37, 17)]:
        c.rect(vx, vh, vx + 2, 23, mid[1])
        c.vline(vx + 1, vh + 1, 22, mid[5])
        c.px(vx + 1, vh + 2, mid[7])  # celadon crackle-glaze glint
        c.px(vx + 1, vh, mid[6])

    # ==== TOP SHELF (slab y=8..14, hero ceramics rising cleanly to y=2..11) ====
    draw_shelf_slab(8)
    # 1) Tall hero jade-celadon glazed pitcher (x=8..14, y=2..11)
    c.rect(9, 5, 13, 11, tea[0])
    c.rect(10, 6, 12, 10, tea[4])
    c.vline(10, 4, 10, tea[5])
    c.px(10, 6, mid[7])          # bright celadon gloss!
    c.rect(10, 2, 12, 5, tea[1])
    c.px(10, 2, tea[5])          # pinched pouring spout
    c.px(11, 3, tea[4])
    c.px(14, 4, tea[4])          # graceful celadon ear handle
    c.px(14, 5, tea[4])
    c.px(14, 6, tea[3])
    # 2) Cream & cobalt-striped folk stoneware canister (x=16..21, y=4..11)
    c.rect(16, 4, 21, 11, kin[0])
    c.rect(17, 5, 20, 10, crm[5])
    c.vline(17, 5, 10, whi[6])
    c.hline(17, 20, 7, blu[3])
    c.hline(17, 20, 9, blu[2])
    c.hline(17, 20, 4, crm[6])
    # 3) Tall two-handled terracotta amphora (x=26..32, y=2..11)
    c.rect(27, 5, 31, 11, aka[0])
    c.rect(28, 3, 30, 10, aka[4])
    c.vline(28, 3, 10, aka[6])
    c.px(28, 6, aka[7])
    c.px(26, 4, aka[5])          # left amphora handle
    c.px(26, 5, aka[4])
    c.px(32, 4, aka[3])          # right amphora handle
    c.px(32, 5, aka[2])
    c.hline(28, 30, 2, aka[6])
    # 4) Nested celadon & pink-blush glazed tea cups (x=34..39, y=6..11)
    c.rect(34, 6, 39, 11, tea[0])
    c.hline(35, 38, 6, mid[6])
    c.hline(35, 38, 7, tea[4])
    c.hline(35, 38, 9, mid[6])
    c.hline(35, 38, 10, tea[3])

    # ---- Front Shelving Upright Posts (drawn in foreground so posts frame shelf fronts cleanly!) ----
    # Left, center, and right front posts (x=4..6, x=22..24, x=41..43, y=7..44)
    for fx in (4, 41):
        c.rect(fx, 6, fx + 2, 44, dwd[0])
        c.vline(fx + 1, 7, 43, cha[5] if fx == 4 else wod[4])
        c.px(fx + 1, 6, cha[6])
        # Shelf mortise pegs
        for py in (12, 25, 38):
            c.px(fx + 1, py, cha[7])

    # Front middle divider post (x=23..24, y=7..44)
    c.rect(23, 6, 24, 44, dwd[0])
    c.vline(23, 7, 43, wod[5])
    c.px(23, 6, cha[6])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-crf-loom.png (48x32, 3x2, Class A)
# 직조 공방 원목 베틀·염색 실타래:
# Traditional wooden weaving loom threaded with colorful dyed rural wool yarn.
# ---------------------------------------------------------------------------
def make_crf_loom() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    strw = R["straw"]
    crm = R["cream"]
    whi = R["white"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    grn = R["green"]
    mid = R["midori"]
    stl = R["steel"]

    # Ground contact shadow under loom & yarn basket
    c.shadow_under(4, 37, 27, 29, dwd[0])
    c.shadow_oval(41.5, 27.5, 5.2, 2.5, dwd[0])

    # ---- 1. Back Frame, Warp Roller & Foot Treadles (x=3..36) ----
    # Rear upright posts & side sled runners (x=5..7, x=32..34)
    draw_timber_post(c, 6, 8, 26, w=2, dark=True)
    draw_timber_post(c, 32, 8, 26, w=2, dark=True)
    # Lower horizontal stretcher & 4 wooden foot treadle pedals (x=12..27, y=24..28)
    c.hline(6, 33, 24, dwd[1])
    for tx in (13, 17, 21, 25):
        c.rect(tx, 24, tx + 2, 28, dwd[0])
        c.vline(tx + 1, 25, 27, cha[5] if tx % 2 == 1 else wod[4])
        c.px(tx + 1, 27, cha[6])

    # Rear cylindrical warp beam wrapped in cream wool warp threads (x=7..32, y=9..12)
    c.rect(7, 9, 32, 12, dwd[0])
    c.hline(8, 31, 10, crm[6])
    c.hline(8, 31, 11, strw[4])

    # ---- 2. Horizontal 3/4 Weaving Bed: Taut Warp Threads + Colorful Woven Rug Cloth ----
    # Upper half (y=11..15, x=9..30): taut vertical natural cream warp threads
    c.rect(9, 11, 30, 15, dwd[1])
    for x in range(10, 30):
        col = whi[6] if (x % 2 == 0) else strw[4]
        c.vline(x, 11, 15, col)

    # Wooden boat shuttle carrying crimson weft thread resting at y=14 (x=17..22)
    c.rect(17, 14, 22, 15, dwd[0])
    c.hline(18, 21, 14, cha[6])
    c.px(19, 14, red[4])  # red bobbin inside shuttle!
    c.hline(10, 17, 15, red[4])  # trailing weft pick thread

    # Front half & front cloth roller (x=8..31, y=16..24): freshly woven colorful rural wool textile!
    c.rect(8, 16, 31, 24, dwd[0])
    # Row-by-row folk blanket pattern wrapping over the front breast beam (y=18) down onto cloth roller (y=19..23)
    stripe_rows = [
        (16, red[4], yel[5]),   # crimson & gold diamond pick
        (17, red[3], crm[6]),   # crimson & cream geometric band
        (18, yel[5], cha[5]),   # bright golden-ochre brow over front breast beam!
        (19, mid[5], whi[6]),   # sage meadow green stripe
        (20, blu[4], crm[5]),   # rural indigo blue folk stripe
        (21, blu[3], yel[4]),   # indigo & marigold diamonds
        (22, red[3], red[2]),   # deep madder red border
        (23, crm[4], strw[3]),  # lower cloth roller wrap
    ]
    for ry, c_a, c_b in stripe_rows:
        for x in range(9, 31):
            if ry in (17, 21):
                col = c_b if ((x - 9) % 4 == 1) else c_a
            elif ry == 16:
                col = c_b if ((x - 9) % 4 == 3) else c_a
            else:
                col = c_a if (x < 28) else c_b
            if x >= 29:
                # Subtle right-side cylinder shade on cloth beam
                if col == red[4]:
                    col = red[2]
                elif col == blu[4]:
                    col = blu[2]
            c.px(x, ry, col)

    # ---- 3. Loom Side Timber Frames, Tall Castle Posts, Heddles & Beater Reed ----
    # Left & right sturdy side frames + front posts (x=3..7 and x=31..35, y=15..29)
    for sx in (3, 32):
        c.rect(sx, 15, sx + 3, 29, dwd[0])
        c.vline(sx + 1, 16, 28, cha[5] if sx == 3 else wod[4])
        c.vline(sx + 2, 16, 28, wod[4] if sx == 3 else wod[3])
        c.px(sx + 3 if sx == 3 else sx, 20, stl[4])  # iron cloth-beam ratchet gear!

    # Tall castle uprights (x=5..7, x=31..33, y=2..17) & overhead castle beam (x=4..35, y=2..5)
    for cx_p in (5, 31):
        c.rect(cx_p, 2, cx_p + 2, 17, dwd[0])
        c.vline(cx_p + 1, 3, 16, cha[6] if cx_p == 5 else wod[4])
    c.rect(4, 2, 34, 5, dwd[0])
    c.hline(5, 33, 3, cha[6])
    c.hline(5, 33, 4, wod[4])

    # Hanging heddle harness bar & swinging beater bar across middle of castle (x=8..31, y=8..13)
    # Suspension cords from top beam
    for hx in (12, 26):
        c.vline(hx, 5, 9, strw[5])
    # Upper heddle shaft bar (y=8..9)
    c.hline(8, 30, 8, dwd[0])
    c.hline(8, 30, 9, ced[5])
    # Front beater reed frame (y=11..12) with fine vertical steel reed teeth!
    c.hline(7, 31, 11, cha[6])
    for rx in range(9, 30, 2):
        c.px(rx, 12, stl[4])

    # ---- 4. Right-Side Wicker Basket Overflowing with Colorful Dyed Wool Yarn Skeins (x=36..46, y=16..28) ----
    # Woven wicker basket (x=37..46, y=21..28)
    c.rect(37, 21, 46, 28, dwd[0])
    c.px(37, 28, None)
    c.px(46, 28, None)
    for y in range(22, 28):
        for x in range(38, 46):
            weave = ((x + y) % 2 == 0)
            if y == 22:
                col = cha[6]  # braided basket rim
            elif x >= 44:
                col = cha[3] if weave else wod[2]
            else:
                col = cha[5] if weave else strw[4]
            c.px(x, y, col)

    # Plump dyed rural wool yarn balls & twisted skeins heaped inside & leaning against basket (y=16..22)
    # 1) Madder crimson skein (x=37..40, y=18..21)
    c.ellipse(38.8, 19.5, 2.1, 1.8, red[0])
    c.ellipse(38.8, 19.5, 1.5, 1.3, red[3])
    c.px(38, 19, red[5])
    c.px(39, 19, red[4])
    # 2) Marigold yellow yarn ball (x=41..44, y=17..20)
    c.ellipse(42.5, 18.5, 2.2, 1.8, cha[2])
    c.ellipse(42.5, 18.5, 1.5, 1.3, yel[4])
    c.px(42, 18, yel[5])
    # 3) Rural indigo blue skein (x=43..46, y=19..21)
    c.ellipse(44.3, 20.2, 1.9, 1.5, blu[0])
    c.px(44, 20, blu[4])
    c.px(45, 20, blu[3])
    c.px(44, 19, blu[5])
    # 4) Meadow green yarn ball peeking behind (x=39..42, y=16..18)
    c.rect(39, 16, 41, 18, grn[1])
    c.px(40, 17, grn[4])
    c.px(39, 17, grn[5])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-crf-shav-dc.png (32x32, 2x2, Class C, decal=true)
# 목공소 바닥 대팻밥·톱밥 조각(바닥):
# Walkable workshop floor decal of curled pale pine shavings and sawdust.
# ---------------------------------------------------------------------------
def draw_wood_curl(c: Canvas, cx: int, cy: int, flip: int = 1, warm: bool = False) -> None:
    """Draw a delicate curled wood-plane ribbon shaving lying flat on the floor (Class C decal)."""
    yel = R["yellow"]
    strw = R["straw"]
    cha = R["cha"]
    aka = R["aka"]

    hi = aka[7] if warm else yel[5]
    mid = cha[6] if warm else yel[4]
    shd = cha[4] if warm else strw[3]
    und = cha[2]  # soft warm tan underside shadow (never harsh dark block outline)

    # Soft 1px contact underside shadow
    for ox, oy in [(-1 * flip, 2), (0, 2), (1 * flip, 2), (2 * flip, 1)]:
        c.px_if_empty(cx + ox, cy + oy, und)

    # Spiral ribbon curl (5x4 px footprint)
    pts = [
        (-2 * flip, 0, mid),
        (-2 * flip, 1, shd),
        (-1 * flip, -1, hi),
        (-1 * flip, 1, mid),
        (0, -1, hi),
        (0, 0, shd),   # inner curl hollow shadow
        (0, 1, hi),
        (1 * flip, 0, mid),
        (1 * flip, 1, mid),
        (2 * flip, 0, hi),
    ]
    for ox, oy, col in pts:
        c.px(cx + ox, cy + oy, col)


def make_crf_shav_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yel = R["yellow"]
    strw = R["straw"]
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]

    # Flat walkable sawdust drifts (organic diagonal scatter across center, generous transparency!)
    sawdust_blobs = [
        (11.5, 13.5, 4.5, 2.6),
        (17.5, 16.5, 5.2, 3.0),
        (21.5, 20.0, 3.8, 2.2),
        (9.5, 21.0, 3.2, 1.9),
    ]
    for bx, by, rx, ry in sawdust_blobs:
        for y in range(int(by - ry - 1), int(by + ry + 2)):
            for x in range(int(bx - rx - 1), int(bx + rx + 2)):
                dx = (x - bx) / rx
                dy = (y - by) / ry
                d2 = dx * dx + dy * dy
                # Lace/stipple edge so sawdust feathers naturally onto floor tiles without harsh border
                if d2 <= 0.62 or (d2 <= 1.0 and ((x * 3 + y * 5) % 3 != 0)):
                    mode = (x * 7 + y * 11) % 5
                    if mode == 0:
                        col = yel[4]
                    elif mode == 1:
                        col = strw[4]
                    elif mode == 2:
                        col = cha[6]
                    elif mode == 3:
                        col = strw[3]
                    else:
                        col = cha[5]
                    c.px(x, y, col)

    # Scattered individual fine sawdust specks & tiny pine crumbs around the drifts
    specks = [
        (4, 9, strw[4]), (6, 7, yel[4]), (8, 10, cha[5]), (15, 8, yel[5]), (20, 10, strw[4]),
        (25, 13, cha[6]), (27, 16, strw[4]), (26, 23, yel[4]), (23, 25, strw[3]),
        (16, 24, cha[6]), (12, 26, strw[4]), (6, 24, yel[4]), (5, 17, cha[5]),
        (14, 11, yel[5]), (23, 15, yel[4]), (19, 23, yel[5]), (9, 17, strw[5]),
    ]
    for sx, sy, col in specks:
        c.px(sx, sy, col)

    # 2 small triangular sawn pine wood-chip splinters
    for wx, wy, col_hi, col_sh in [(14, 21, ced[6], wod[4]), (23, 11, yel[5], cha[4])]:
        c.hline(wx, wx + 2, wy, col_hi)
        c.hline(wx + 1, wx + 2, wy + 1, col_sh)
        c.px_if_empty(wx + 1, wy + 2, cha[2])

    # 7 crisp curled wood-plane ribbon shavings scattered organically
    curls = [
        (9, 12, 1, False),
        (16, 13, -1, True),
        (13, 17, 1, False),
        (20, 17, -1, False),
        (23, 21, 1, True),
        (8, 21, -1, False),
        (18, 9, 1, False),
    ]
    for cx, cy, flip, warm in curls:
        draw_wood_curl(c, cx, cy, flip=flip, warm=warm)

    return c


# ---------------------------------------------------------------------------
# Batch Registry, Strict Verification & 4x QA Preview Sheet Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-crf-saw", 3, 2, "Class A", make_crf_saw),
    ("fm-w02-crf-lumber", 4, 2, "Class A", make_crf_lumber),
    ("fm-w02-crf-forge", 3, 3, "Class A", make_crf_forge),
    ("fm-w02-crf-anvil", 2, 2, "Class A", make_crf_anvil),
    ("fm-w02-crf-quench", 2, 2, "Class A", make_crf_quench),
    ("fm-w02-crf-wheel", 2, 2, "Class A", make_crf_wheel),
    ("fm-w02-crf-kiln", 3, 3, "Class A", make_crf_kiln),
    ("fm-w02-crf-pot-sh", 3, 3, "Class A", make_crf_pot_sh),
    ("fm-w02-crf-loom", 3, 2, "Class A", make_crf_loom),
    ("fm-w02-crf-shav-dc", 2, 2, "Class C (decal)", make_crf_shav_dc),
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
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM02 Farm Valley Village Shops & Craft - Batch fm02_b03 Carpenter, Blacksmith & Pottery (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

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
