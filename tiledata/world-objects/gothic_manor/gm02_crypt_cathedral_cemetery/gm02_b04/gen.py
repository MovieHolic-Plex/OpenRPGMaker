#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b04.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b04
Title: 공동묘지 천사 석상·가고일·십자가 묘비·가족 묘실 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_pointed_arch(c: Canvas, cx: int, y_top: int, y_bot: int, half_w: int, fill_col: RGBA, rim_col: RGBA | None = None) -> None:
    arch_h = max(3, (y_bot - y_top) // 2)
    for y in range(y_top, y_bot + 1):
        if y < y_top + arch_h:
            t = (y - y_top) / max(1, arch_h)
            hw = int(round(half_w * math.sin(t * math.pi * 0.5)))
        else:
            hw = half_w
        c.hline(cx - hw, cx + hw, y, fill_col)
        if rim_col is not None:
            c.px(cx - hw, y, rim_col)
            c.px(cx + hw, y, rim_col)
    if rim_col is not None:
        c.px(cx, y_top, rim_col)


# ---------------------------------------------------------------------------
# 1. gm-w02-cem-ang (3x4 = 48x64, Class A)
# Moss-streaked weeping stone angel monument bowing head over weathered gothic plinth.
# ---------------------------------------------------------------------------
def make_cem_ang() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    cw = R["coolwhite"]
    fl = R["flagstone"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Stepped weathered Gothic plinth base (3/4 top ledge + front carved panels y=37..59)
    c.rect(9, 55, 38, 59, fl[1])
    c.hline(9, 38, 55, st[4])
    c.rect(12, 40, 35, 55, st[2])
    c.vline(12, 40, 55, st[4])
    c.vline(35, 40, 55, fl[0])
    # 3/4 Cornice top slab of plinth (y=37..40)
    c.rect(10, 37, 37, 40, st[4])
    c.hline(10, 37, 37, st[5])
    # Recessed gothic trefoil plaque on plinth front
    c.rect(16, 43, 31, 52, fl[0])
    c.frame(16, 43, 31, 52, st[3])
    c.hline(19, 28, 46, st[4])
    c.hline(20, 27, 49, st[3])

    # Towering Curved Feathered Stone Angel Wings rising behind shoulders (x=5..42, y=3..33)
    # Left Wing (bright top-left light!)
    c.poly([(19, 18), (9, 4), (5, 9), (6, 22), (12, 32), (19, 29)], st[4])
    c.line(18, 17, 9, 4, cw[5])
    c.line(9, 4, 5, 9, st[6])
    # Layered feather tiers on left wing
    for fy_off in (0, 5, 10):
        c.line(8, 10 + fy_off, 17, 19 + fy_off // 2, st[2])
        c.line(8, 11 + fy_off, 17, 20 + fy_off // 2, st[5])
    # Right Wing (shaded right side)
    c.poly([(28, 18), (38, 4), (42, 9), (41, 22), (35, 32), (28, 29)], st[3])
    c.line(29, 17, 38, 4, st[5])
    for fy_off in (0, 5, 10):
        c.line(39, 10 + fy_off, 30, 19 + fy_off // 2, fl[1])
        c.line(39, 11 + fy_off, 30, 20 + fy_off // 2, st[4])

    # Kneeling Weeping Angel Figure & Grief Block atop plinth (x=15..32, y=14..38)
    # Small stone mourning block angel leans upon
    c.rect(16, 23, 31, 37, st[2])
    c.hline(16, 31, 23, st[4])
    # Cascading draped stone gown folds covering knees & spilling onto plinth
    c.poly([(18, 20), (29, 20), (33, 37), (14, 37)], st[4])
    for rx, rcol in ((18, cw[4]), (20, st[2]), (23, st[5]), (25, st[2]), (28, st[3]), (30, fl[1])):
        c.vline(rx, 24, 37, rcol)
    # Bowed head & sculpted hair buried into crossed forearms/hands (cx=23..24, y=14..23)
    c.rect(17, 20, 30, 23, cw[4])  # Folded forearms resting on block
    c.hline(18, 29, 22, st[2])
    c.ellipse(23.5, 17.5, 3.8, 3.5, st[4])  # Bowed head crown & wavy hair
    c.ellipse(23.0, 16.5, 2.5, 2.0, cw[5])
    c.hline(21, 26, 20, st[1])  # Shadow of face hidden in hands

    # Emerald moss streaks weathering wing crests, shoulders & plinth base
    for mx, my in ((9, 5), (10, 6), (7, 13), (38, 5), (22, 15), (12, 38), (13, 39), (33, 55), (34, 56)):
        c.px(mx, my, ms[3])
        c.px(mx, my + 1, ms[2])

    c.outline_silhouette(ink)
    c.shadow_under(9, 38, 60, 61, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-cem-grg (2x3 = 32x48, Class A)
# Crouching horned grey-stone gothic gargoyle perched menacingly atop a fluted pillar.
# ---------------------------------------------------------------------------
def make_cem_grg() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    fl = R["flagstone"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Fluted Gothic Grey-Stone Pillar & 3/4 Square Abacus Cap (y=24..44)
    c.rect(6, 40, 25, 44, fl[1])
    c.hline(6, 25, 40, st[4])
    c.rect(8, 28, 23, 40, st[2])
    for fx, fcol in ((9, st[5]), (11, fl[1]), (13, st[4]), (15, fl[1]), (18, st[3]), (20, fl[0]), (22, fl[1])):
        c.vline(fx, 28, 40, fcol)
    # 3/4 Overhanging Stone Abacus Perch Slab (y=23..28)
    c.rect(5, 23, 26, 26, st[4])
    c.hline(5, 26, 23, st[5])
    c.hline(5, 26, 27, fl[1])

    # Folded Bat-Like Stone Gargoyle Wings rising menacingly behind shoulders (x=3..28, y=3..22)
    # Left bat wing
    c.poly([(13, 14), (6, 3), (3, 9), (5, 19), (11, 22)], fl[2])
    c.line(13, 13, 6, 3, st[5])
    c.line(6, 3, 3, 9, st[4])
    c.line(6, 5, 7, 18, fl[1])  # Wing finger rib
    # Right bat wing
    c.poly([(18, 14), (25, 3), (28, 9), (26, 19), (20, 22)], fl[1])
    c.line(18, 13, 25, 3, st[4])
    c.line(25, 5, 24, 18, fl[0])

    # Crouching Muscular Gargoyle Body, Talons & Horned Snarling Head (x=9..22, y=7..25)
    # Hunched haunches & shoulders
    c.chamfer_rect(10, 11, 21, 22, 2, st[3])
    c.hline(11, 19, 11, st[5])
    # Muscular stone arms & taloned claws gripping front edge of abacus (y=15..25)
    c.rect(10, 15, 12, 23, st[4])
    c.rect(19, 15, 21, 23, st[2])
    for tx in (9, 11, 14, 17, 20, 22):
        c.vline(tx, 23, 25, st[5] if tx < 16 else st[3])

    # Swept-back Stone Horns & Grotesque Snarling Gargoyle Head (cx=15..16, y=7..17)
    c.line(12, 10, 9, 6, st[5])   # Left horn
    c.line(19, 10, 22, 6, st[4])  # Right horn
    c.rect(12, 10, 19, 17, st[3])
    c.hline(13, 18, 10, st[5])
    # Deep glowing/chiseled brow, fierce eyes & fanged maw
    c.px(13, 13, ink)
    c.px(14, 12, st[6])
    c.px(18, 13, ink)
    c.px(17, 12, st[5])
    c.hline(14, 17, 16, ink)
    c.px(14, 15, st[6])  # Left fang
    c.px(17, 15, st[6])  # Right fang
    # Moss spot on pillar corner
    c.px(7, 25, ms[2])
    c.px(8, 26, ms[3])

    c.outline_silhouette(ink)
    c.shadow_under(6, 25, 45, 46, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-cem-crs (2x3 = 32x48, Class A)
# Tall weathered stone ringed gothic cross headstone threaded with dark ivy.
# ---------------------------------------------------------------------------
def make_cem_crs() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    fl = R["flagstone"]
    fo = R["foliage"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Stepped mossy granite base mound (y=36..44)
    c.chamfer_rect(6, 40, 25, 44, 2, fl[1])
    c.hline(8, 23, 40, st[4])
    c.rect(9, 36, 22, 40, st[2])
    c.hline(9, 22, 36, st[4])

    # Ringed Celtic Wheel Halo around cross intersection (cx=15.5, cy=15.5, r=6.5)
    c.ellipse_ring(15.5, 15.5, 6.5, 6.5, st[3], steps=96)
    c.ellipse_ring(15.5, 15.5, 5.5, 5.5, fl[1], steps=96)

    # Tall Tapered Stone Cross Shaft (x=13..18, y=4..36) & Crossbar (x=6..25, y=13..18)
    c.rect(13, 4, 18, 36, st[3])
    c.vline(13, 4, 36, st[5])  # Top-left lit stone edge
    c.vline(18, 4, 36, fl[1])  # Shaded right edge
    c.hline(13, 18, 4, st[6])  # 3/4 Top plane of cross head
    c.rect(6, 13, 25, 18, st[3])
    c.hline(6, 25, 13, st[5])  # 3/4 Top plane of horizontal arms
    c.hline(6, 25, 18, fl[1])

    # Carved Celtic interlace grooves & central boss medallion
    c.vline(15, 7, 33, fl[1])
    c.vline(16, 7, 33, st[4])
    c.hline(8, 23, 15, fl[1])
    c.ellipse(15.5, 15.5, 2.2, 2.2, st[5])
    c.px(15, 15, st[6])

    # Dark Churchyard Ivy Vines & Leaves threading around shaft and cross arm!
    ivy_path = [
        (10, 41), (11, 39), (12, 37), (13, 34), (15, 31), (17, 28),
        (18, 25), (16, 22), (14, 19), (11, 16), (9, 14), (19, 14), (21, 12),
    ]
    for ix, iy in ivy_path:
        c.px(ix, iy, fo[2])
        c.px(ix + 1, iy, fo[1])
        if (ix + iy) % 2 == 0:
            c.px(ix - 1, iy - 1, fo[4])
    # Moss along base
    for mx in (7, 8, 21, 22, 23):
        c.px(mx, 42, ms[2])

    c.outline_silhouette(ink)
    c.shadow_under(6, 25, 45, 46, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-cem-obe (2x4 = 32x64, Class A)
# Mossy cracked granite cemetery obelisk standing behind tiny iron rail edging.
# ---------------------------------------------------------------------------
def make_cem_obe() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    sl = R["steel"]
    ms = R["moss"]
    ink = kr[0]

    # Low stone plot curb (3/4 rectangle footprint x=4..27, y=50..59)
    c.rect(4, 55, 27, 59, fl[1])
    c.hline(4, 27, 55, st[4])
    c.vline(4, 50, 58, st[3])
    c.vline(27, 50, 58, fl[1])

    # Stepped Granite Pedestal Plinth (x=9..22, y=40..55)
    c.rect(8, 49, 23, 55, fl[2])
    c.hline(8, 23, 49, st[4])
    c.rect(10, 40, 21, 49, st[2])
    c.vline(10, 40, 49, st[4])
    c.vline(21, 40, 49, fl[0])
    c.hline(9, 22, 39, st[5])  # Moulded pedestal cap
    # Carved noble crest panel on pedestal
    c.frame(12, 42, 19, 47, fl[0])
    c.px(15, 44, st[5])

    # Soaring Tapered 4-Sided Granite Obelisk Shaft (y=9..39) & Pyramidion Tip (y=2..9)
    # 3/4 view shows bright left-front bevel face & shaded right face!
    for y in range(9, 39):
        t = (y - 9) / 30.0
        hw = 3 + int(round(t * 2.2))
        cx_mid = 15
        c.hline(cx_mid - hw, cx_mid, y, st[4])          # Lit left-front facet
        c.hline(cx_mid + 1, cx_mid + hw, y, st[2])       # Shaded right facet
        c.px(cx_mid - hw, y, st[5])
        c.px(cx_mid + hw, y, fl[1])
    # Sharp Pyramidion Apex (y=2..8)
    c.poly([(12, 9), (15.5, 2), (16, 9)], st[6])
    c.poly([(16, 9), (15.5, 2), (19, 9)], st[3])

    # Weathering cracks & emerald moss streaks on obelisk
    c.line(13, 18, 16, 23, fl[0])
    c.line(17, 29, 14, 34, fl[0])
    for mx, my in ((13, 12), (14, 13), (17, 36), (18, 37), (10, 50), (11, 51)):
        c.px(mx, my, ms[3])
        c.px(mx, my + 1, ms[2])

    # Tiny Spiked Black Wrought-Iron Plot Rail Edging in front of obelisk (x=5..26, y=48..55)
    c.hline(5, 26, 50, kr[2])
    c.hline(5, 26, 54, kr[2])
    for rx in range(5, 27, 3):
        c.vline(rx, 48, 55, kr[2])
        c.px(rx, 47, sl[5])  # Tiny spear tip finial

    c.outline_silhouette(ink)
    c.shadow_under(4, 27, 60, 61, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-cem-mau (4x4 = 64x64, Class A)
# Mini vaulted limestone family mausoleum with pointed iron-barred door and stone cross.
# ---------------------------------------------------------------------------
def make_cem_mau() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    fl = R["flagstone"]
    rt = R["rooftile"]
    kr = R["kuro"]
    sl = R["steel"]
    fo = R["foliage"]
    ms = R["moss"]
    ink = kr[0]

    # Stepped stone foundation & front entrance threshold steps (y=53..60)
    c.rect(5, 54, 58, 59, fl[1])
    c.hline(5, 58, 54, st[4])
    c.rect(20, 56, 43, 60, st[3])
    c.hline(20, 43, 56, st[5])

    # Thick Ashlar Limestone Mausoleum Walls & Corner Buttress Piers (x=7..56, y=22..54)
    c.rect(7, 22, 56, 54, st[2])
    # Ashlar masonry courses across stone facade
    for ay in range(27, 53, 6):
        c.hline(8, 55, ay, fl[1])
        for ax in range(13 + (ay % 12), 54, 10):
            c.vline(ax, ay, min(53, ay + 6), fl[1])
    # Corner gothic buttress pilasters (left x=6..12, right x=51..57)
    for bx0, lit in ((6, True), (51, False)):
        c.rect(bx0, 21, bx0 + 6, 54, st[3] if lit else fl[2])
        c.vline(bx0, 21, 54, st[5] if lit else st[3])
        c.vline(bx0 + 6, 21, 54, fl[1] if lit else fl[0])
        # Buttress pinnacle finials
        c.poly([(bx0 + 1, 21), (bx0 + 3, 14), (bx0 + 5, 21)], st[4])
        c.px(bx0 + 3, 13, st[6])

    # Steep 3/4 Pitched Stone Vault Roof + Front Gothic Gable Pediment (y=8..23)
    # Visible top slate/stone roof plane behind front gable!
    c.poly([(7, 21), (15, 9), (48, 9), (56, 21)], rt[3])
    c.hline(15, 48, 9, st[5])  # Roof ridge crest
    for ry in (12, 15, 18):
        c.hline(11, 52, ry, rt[1])
    # Sculpted Front Limestone Gable Pediment rising in center (x=14..49, y=8..23)
    c.poly([(14, 23), (31.5, 8), (49, 23)], st[3])
    c.line(14, 23, 31, 8, st[6])
    c.line(32, 8, 49, 23, st[4])
    c.hline(13, 50, 23, st[5])
    c.hline(13, 50, 24, fl[0])
    # Carved quatrefoil family escutcheon in gable tympanum
    c.ellipse(31.5, 17.5, 3.2, 3.2, fl[1])
    c.px(31, 17, st[5])
    c.px(32, 17, st[4])

    # Carved Stone Gothic Cross crowning gable apex (x=31..32, y=1..8)
    c.vline(31, 1, 8, st[6])
    c.vline(32, 1, 8, st[3])
    c.hline(29, 34, 3, st[6])

    # Pointed-Arch Mausoleum Portal with Black Wrought-Iron Barred Crypt Door (x=22..41, y=27..55)
    draw_pointed_arch(c, 31, 26, 55, 10, st[4], st[5])
    draw_pointed_arch(c, 32, 26, 55, 10, st[3], fl[1])
    draw_pointed_arch(c, 31, 29, 55, 7, ink, fl[0])  # Pitch-dark crypt interior behind iron bars
    # Wrought-iron vertical bars & cross-rails over dark vault opening
    for gx in (26, 29, 31, 32, 34, 37):
        c.vline(gx, 31 if gx in (31, 32) else 34, 55, kr[3])
        if gx in (29, 34):
            c.vline(gx, 35, 52, sl[4])
    c.hline(25, 38, 39, kr[3])
    c.hline(25, 38, 49, kr[3])
    c.rect(30, 43, 33, 45, sl[5])  # Iron lock plate

    # Creeping dark ivy & moss weathering left roof slope & buttress base
    for ix, iy in ((11, 22), (12, 24), (10, 26), (9, 29), (8, 51), (9, 52), (52, 52), (53, 53)):
        c.px(ix, iy, fo[2])
        c.px(ix + 1, iy + 1, ms[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 58, 61, 62, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-cem-tmb (3x2 = 48x32, Class B)
# Weathered chest-tomb monument with carved gothic panels and wilted rose bouquet.
# ---------------------------------------------------------------------------
def make_cem_tmb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fl = R["flagstone"]
    rd = R["red"]
    mp = R["maple"]
    ms = R["moss"]
    fo = R["foliage"]
    ink = R["kuro"][0]

    # Mossy weathered base plinth (y=24..28)
    c.rect(4, 25, 43, 28, fl[1])
    c.hline(4, 43, 25, st[4])

    # Carved Gothic Chest-Tomb front elevation (x=6..41, y=14..25)
    c.rect(6, 14, 41, 25, st[2])
    c.vline(6, 14, 25, st[4])
    c.vline(41, 14, 25, fl[0])
    # Three recessed Gothic quatrefoil panels along front wall
    for px0 in (9, 20, 31):
        c.rect(px0, 16, px0 + 7, 23, fl[0])
        c.frame(px0, 16, px0 + 7, 23, st[3])
        c.px(px0 + 3, 19, st[4])
        c.px(px0 + 4, 19, st[3])

    # Wide Bevelled 3/4 Stone Ledger Top Slab (x=4..43, y=5..14)
    c.rect(4, 5, 43, 12, st[4])
    c.rect(6, 6, 41, 11, st[5])
    c.hline(4, 43, 5, st[6])
    c.hline(4, 43, 13, st[2])
    c.hline(4, 43, 14, fl[0])
    # Chiseled cross & epitaph lines across left half of top ledger
    c.hline(9, 21, 8, st[3])
    c.vline(13, 7, 10, st[3])
    # Weathering crack & moss patches
    c.line(25, 6, 27, 12, fl[1])
    for mx, my in ((7, 26), (8, 27), (38, 12), (39, 25)):
        c.px(mx, my, ms[3])

    # Wilted Crimson Rose Bouquet resting diagonally on right half of top slab (x=27..38, y=6..11)
    c.line(27, 10, 34, 8, fo[1])
    c.line(28, 11, 35, 9, fo[2])
    for rx, ry, rcol in ((33, 7, rd[3]), (35, 7, mp[2]), (34, 9, rd[4]), (36, 8, mp[1]), (32, 9, rd[2])):
        c.rect(rx, ry, rx + 1, ry + 1, rcol)
    c.px(34, 8, rd[5])

    c.outline_silhouette(ink)
    c.shadow_under(4, 43, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-cem-til (3x2 = 48x32, Class B)
# Cluster of three crooked mossy vintage tombstones emerging from dark churchyard grass.
# ---------------------------------------------------------------------------
def make_cem_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fl = R["flagstone"]
    fo = R["foliage"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Mound of dark churchyard turf at base (x=4..43, y=22..28)
    c.chamfer_rect(4, 23, 43, 28, 3, fo[0])
    c.chamfer_rect(6, 22, 41, 26, 2, fo[1])

    # 1) Left Headstone: Rounded tablet leaning left (x=5..15, y=8..25) with 3/4 side thickness
    c.poly([(5, 10), (13, 9), (15, 25), (7, 25)], st[3])
    c.poly([(13, 9), (15, 10), (17, 25), (15, 25)], fl[1])  # 3/4 right thickness
    c.hline(7, 12, 8, st[5])
    c.hline(8, 12, 13, fl[1])  # Engraved lines
    c.hline(8, 13, 16, fl[1])
    c.px(7, 9, ms[3])

    # 2) Center Tall Gothic Pointed Headstone (upright/slight tilt right, x=19..30, y=3..25)
    draw_pointed_arch(c, 24, 3, 25, 5, st[4], st[5])
    c.vline(29, 8, 25, fl[1])   # 3/4 side depth edge
    c.vline(30, 9, 25, fl[0])
    # Chiseled gothic cross & moss cap on center tombstone
    c.vline(24, 8, 18, fl[1])
    c.hline(22, 26, 11, fl[1])
    c.px(23, 8, st[6])
    c.px(22, 5, ms[3])
    c.px(21, 6, ms[2])

    # 3) Right Short Cracked Slab leaning right (x=33..43, y=11..25)
    c.poly([(34, 11), (42, 13), (40, 25), (32, 25)], st[2])
    c.line(34, 11, 42, 13, st[5])  # 3/4 top edge
    c.line(38, 12, 36, 18, fl[0])  # Crack notch
    c.hline(35, 39, 17, fl[0])

    # Foreground dark churchyard grass blades lapping over bases of all 3 stones
    for gx in range(6, 42, 2):
        gh = 2 + (gx * 3) % 3
        c.vline(gx, 26 - gh, 26, fo[3] if gx % 4 == 0 else fo[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 42, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-cem-rep (3x4 = 48x64, Class A)
# Hooded weathered stone grim-reaper funerary statue holding carved scythe on plinth.
# ---------------------------------------------------------------------------
def make_cem_rep() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    fl = R["flagstone"]
    cw = R["coolwhite"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Cracked weathered Gothic stone plinth (x=11..36, y=42..59)
    c.rect(10, 55, 37, 59, fl[1])
    c.hline(10, 37, 55, st[4])
    c.rect(13, 44, 34, 55, st[2])
    c.vline(13, 44, 55, st[4])
    c.vline(34, 44, 55, fl[0])
    # 3/4 Plinth top slab (y=41..44)
    c.rect(11, 41, 36, 44, st[4])
    c.hline(11, 36, 41, st[5])
    # Tiny carved skull emblem on front of plinth
    c.rect(22, 47, 25, 50, st[4])
    c.px(22, 49, fl[0])
    c.px(25, 49, fl[0])

    # Hooded Grim Reaper Statue Draped Cloak & Cowl (x=14..31, y=9..41)
    # Flowing stone robe widening down onto plinth
    c.poly([(19, 15), (27, 15), (31, 41), (14, 41)], st[3])
    # Deep vertical gothic drapery folds
    for fx, fcol in ((16, st[5]), (18, st[4]), (20, fl[1]), (22, st[4]), (25, fl[1]), (28, fl[2])):
        c.vline(fx, 18, 41, fcol)
    # Pointed Stone Hood & Pitch-Dark Shadow Void hiding Reaper's visage (cx=22, y=8..17)
    c.poly([(17, 16), (22, 7), (28, 16)], st[4])
    c.line(17, 16, 22, 7, st[6])
    c.rect(20, 11, 24, 16, ink)  # Hollow dark hood void
    c.px(22, 13, cw[4])          # Faint skeletal nasal bone glint inside hood!
    c.hline(21, 23, 15, st[3])   # Skeletal jaw teeth hint

    # Carved Stone Scythe Pole & Sweeping Curved Scythe Blade overhead (x=8..35, y=3..41)
    # Long stone snath shaft clasped by skeletal stone hands at x=31
    c.vline(31, 6, 41, st[5])
    c.vline(32, 6, 41, fl[2])
    # Skeletal stone hands clasping shaft (y=21 and y=28)
    c.rect(28, 20, 32, 22, cw[4])
    c.rect(27, 27, 32, 29, st[5])
    # Dramatic crescent stone scythe blade sweeping left across y=3..10
    c.poly([(33, 6), (22, 3), (11, 6), (8, 11), (15, 8), (24, 6), (33, 8)], st[5])
    c.line(33, 6, 22, 3, cw[5])
    c.line(22, 3, 11, 6, cw[5])
    c.line(8, 11, 15, 8, st[3])

    # Moss spots on hood shoulder & plinth
    c.px(18, 16, ms[3])
    c.px(12, 42, ms[2])
    c.px(33, 56, ms[2])

    c.outline_silhouette(ink)
    c.shadow_under(10, 37, 60, 61, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-cem-flw (3x2 = 48x32, Class B)
# Fresh dark-earth grave mound topped with stone cross and bright crimson rose wreath.
# ---------------------------------------------------------------------------
def make_cem_flw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fl = R["flagstone"]
    so = R["soil"]
    fo = R["foliage"]
    rd = R["red"]
    mp = R["maple"]
    ink = R["kuro"][0]

    # Turf rim & Freshly Mounded 3/4 Dark-Earth Grave Tumulus (x=12..43, y=13..28)
    c.ellipse(28.0, 21.5, 15.5, 6.5, fo[1])
    c.ellipse(28.0, 21.0, 14.2, 5.6, so[1])
    c.ellipse(27.5, 19.5, 12.0, 4.2, so[2])
    c.ellipse(26.5, 18.2, 9.0, 2.8, so[3])
    # Crumbly fresh loam clod texture across earth mound
    for lx, ly, lcol in ((17, 21, so[4]), (21, 23, so[0]), (26, 24, so[0]), (34, 22, so[0]), (38, 20, so[2]), (23, 17, so[4])):
        c.px(lx, ly, lcol)

    # Carved Stone Cross Headstone at head (left end) of grave mound (x=5..14, y=4..24)
    c.rect(8, 4, 11, 24, st[4])
    c.vline(8, 4, 24, st[5])
    c.vline(11, 4, 24, fl[1])
    c.rect(5, 9, 14, 12, st[4])
    c.hline(5, 14, 9, st[6])
    c.hline(5, 14, 12, fl[1])

    # Vibrant Circular Crimson Rose Wreath resting in 3/4 perspective atop earth mound (cx=28, cy=19)
    c.ellipse(28.0, 19.0, 6.2, 3.4, fo[2])
    c.ellipse(28.0, 19.0, 2.6, 1.3, so[2])  # Center hollow of wreath showing dark soil
    # Bright crimson & burgundy rose blossoms ringing the wreath
    roses = [
        (23, 18, rd[4]), (25, 16, rd[3]), (28, 16, rd[4]), (31, 16, mp[3]),
        (33, 18, rd[3]), (32, 20, mp[2]), (29, 21, rd[4]), (26, 21, rd[3]), (24, 20, mp[3]),
    ]
    for rx, ry, rcol in roses:
        c.rect(rx, ry, rx + 1, ry + 1, rcol)
        c.px(rx, ry, rd[5] if rcol == rd[4] else rd[4])
    # Trailing crimson mourning ribbons down front of mound
    c.line(28, 22, 26, 25, mp[2])
    c.line(29, 22, 31, 25, rd[2])

    c.outline_silhouette(ink)
    c.shadow_under(6, 43, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-cem-urn (2x3 = 32x48, Class A)
# Classical draped mourning urn sculpture on mossy square cemetery pedestal.
# ---------------------------------------------------------------------------
def make_cem_urn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    fl = R["flagstone"]
    cw = R["coolwhite"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Mossy stepped square limestone pedestal (y=25..44)
    c.rect(6, 40, 25, 44, fl[1])
    c.hline(6, 25, 40, st[4])
    c.rect(8, 28, 23, 40, st[2])
    c.vline(8, 28, 40, st[4])
    c.vline(23, 28, 40, fl[0])
    # 3/4 Square cornice top slab of pedestal (y=25..28)
    c.rect(7, 25, 24, 28, st[4])
    c.hline(7, 24, 25, st[5])
    # Recessed inscription tablet on front of pedestal
    c.frame(10, 30, 21, 38, fl[0])
    c.hline(12, 19, 33, st[4])
    c.hline(13, 18, 35, st[3])

    # Classical Carved Stone Funerary Urn atop pedestal (x=10..21, y=6..25)
    c.rect(13, 21, 18, 25, st[3])  # Urn stem
    c.chamfer_rect(10, 11, 21, 21, 3, st[3])
    c.vline(11, 13, 19, st[5])
    c.vline(13, 12, 20, cw[4])
    c.ellipse(15.5, 10.5, 5.0, 2.0, st[5])
    c.poly([(13, 10), (15.5, 5), (18, 10)], st[4])
    c.px(15, 4, cw[5])  # Flame finial

    # Sculpted Stone Mourning Pall / Shroud Cloth asymmetrically draped over top-right of urn!
    c.poly([(13, 6), (20, 8), (23, 17), (22, 29), (17, 27), (16, 14)], cw[4])
    c.line(13, 6, 19, 8, cw[5])
    # Pleated cloth folds hanging down right flank over pedestal cornice
    for fx, fcol in ((17, st[4]), (19, cw[5]), (20, st[3]), (22, fl[2])):
        c.vline(fx, 11, 27, fcol)

    # Churchyard moss patches on pedestal corners
    for mx, my in ((8, 26), (9, 27), (7, 41), (8, 42), (22, 39)):
        c.px(mx, my, ms[3])
        c.px(mx, my + 1, ms[2])

    c.outline_silhouette(ink)
    c.shadow_under(6, 25, 45, 46, R["ink"][1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-cem-ang", 3, 4, "A", make_cem_ang),
    ("gm-w02-cem-grg", 2, 3, "A", make_cem_grg),
    ("gm-w02-cem-crs", 2, 3, "A", make_cem_crs),
    ("gm-w02-cem-obe", 2, 4, "A", make_cem_obe),
    ("gm-w02-cem-mau", 4, 4, "A", make_cem_mau),
    ("gm-w02-cem-tmb", 3, 2, "B", make_cem_tmb),
    ("gm-w02-cem-til", 3, 2, "B", make_cem_til),
    ("gm-w02-cem-rep", 3, 4, "A", make_cem_rep),
    ("gm-w02-cem-flw", 3, 2, "B", make_cem_flw),
    ("gm-w02-cem-urn", 2, 3, "A", make_cem_urn),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 368, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM02 Gothic Manor - Batch gm02_b04 Weeping Angel, Gargoyle, Mausoleum & Cemetery Monuments (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 45, 255),
            outline=(68, 78, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 116, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 44, 58, 255), outline=(110, 122, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(234, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(168, 180, 200, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("gm02_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
