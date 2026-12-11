#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b09.

World: hunter_gate / Category: hg03_dungeon_rift_dimensions / Batch: hg03_b09
Title: 원시 밀림·독성 마수 던전 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "hunter-gate.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Organic multi-lobed foliage puff helper (Keyaki standard — ZERO smooth ovals)
# ---------------------------------------------------------------------------
def draw_emerald_leaf_puff(
    c: Canvas,
    cx: int,
    cy: int,
    rw: int,
    rh: int,
    *,
    light_shift: int = 0,
    seed: int = 7,
) -> None:
    """Sculpt an irregular multi-tufted emerald leaf cluster puff with jagged leaf teeth.

    Uses discrete overlapping mini-tuft sub-clusters and deterministic jagged edge teeth
    so no smooth elliptical contour ever forms.
    """
    fol = R["foliage"]
    lwn = R["lawn"]

    # Sub-tuft offsets creating bumpy multi-lobed silhouette around (cx, cy)
    sub_tufts = [
        (-rw + 3, -1, max(3, rw // 2), max(3, rh // 2)),
        (rw - 3, 0, max(3, rw // 2), max(3, rh // 2)),
        (-2, -rh + 2, max(3, (rw * 2) // 3), max(3, rh // 2)),
        (2, -rh + 3, max(3, rw // 2), max(3, rh // 2)),
        (0, rh - 3, max(3, (rw * 2) // 3), max(3, rh // 2)),
        (-rw // 2, rh // 2 - 1, max(2, rw // 2), max(2, rh // 2)),
        (rw // 2, rh // 2, max(2, rw // 2), max(2, rh // 2)),
        (0, 0, max(3, rw - 2), max(3, rh - 2)),
    ]

    mask: set[tuple[int, int]] = set()
    for ox, oy, trw, trh in sub_tufts:
        tcx = cx + ox
        tcy = cy + oy
        for y in range(tcy - trh - 1, tcy + trh + 2):
            for x in range(tcx - trw - 1, tcx + trw + 2):
                dx = (x - tcx) / max(1.0, float(trw))
                dy = (y - tcy) / max(1.0, float(trh))
                # Jagged leaf-tooth perturbation (2-3px clustered notches, not smooth curve)
                ang_bucket = ((x // 2) * 7 + (y // 2) * 13 + seed) % 7
                tooth = -0.16 if ang_bucket in (0, 3) else (0.14 if ang_bucket == 5 else 0.0)
                if dx * dx + dy * dy <= 1.0 + tooth:
                    if 0 <= x < c.w and 0 <= y < c.h:
                        mask.add((x, y))

    if not mask:
        return

    # 1) Dark emerald crease / outer shadow rim (`fol[0]` / `fol[1]`) separating overlapping lobes
    for x, y in mask:
        is_border = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            # Top-left rim gets dark-mid emerald so crown stays leafy, bottom-right gets deep crevice fol[0]
            if (x - cx) + (y - cy) < -2:
                c.px(x, y, fol[1])
            else:
                c.px(x, y, fol[0])

    # 2) Interior clustered leaf pockets (2-4px tufts, top-left sunlit crown, cool deep lower-right pockets)
    for x, y in mask:
        is_border = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            continue
        nx = (x - cx) / max(1.0, float(rw))
        ny = (y - cy) / max(1.0, float(rh))
        # Directional light score (-1.4 sunlit top-left .. +1.4 shaded bottom-right)
        lit = -(0.65 * nx + 0.85 * ny)
        # 2x2 leaf tuft texture modulation
        tuft = (((x // 2) * 5 + (y // 2) * 9 + seed) % 5) - 2  # -2..+2
        score = lit + tuft * 0.16 + light_shift * 0.25

        if score > 0.72:
            col = fol[6] if ((x + y + seed) % 3 == 0) else fol[5]
        elif score > 0.34:
            col = fol[5] if tuft >= 0 else lwn[4]
        elif score > -0.05:
            col = fol[4] if tuft >= 0 else lwn[2]
        elif score > -0.45:
            col = fol[3] if tuft >= 0 else fol[2]
        else:
            col = fol[1]
        c.px(x, y, col)

    # 3) Distinct crisp 2-3px leaf-tip highlights on top-left crown tufts
    for tx, ty in (
        (cx - rw // 2, cy - rh // 2),
        (cx - 2, cy - rh + 3),
        (cx - rw + 4, cy - 2),
        (cx + 2, cy - rh // 2 + 1),
    ):
        if (tx, ty) in mask and light_shift >= 0:
            c.px(tx, ty, fol[5])
            if (tx + 1, ty) in mask:
                c.px(tx + 1, ty, fol[5] if light_shift == 0 else fol[6])
            if (tx, ty + 1) in mask:
                c.px(tx, ty + 1, fol[4])


# ---------------------------------------------------------------------------
# 1. hg-w03-jng-msh — 48x48 (3x3, Class A)
# 거대 발광 포자 버섯 (Bioluminescent teal-and-violet dungeon mushroom cluster)
# ---------------------------------------------------------------------------
def draw_mushroom(
    c: Canvas,
    cx: int,
    cap_y: int,
    cap_rx: int,
    cap_ry: int,
    stalk_bot: int,
    stalk_w: int,
    tilt: int,
) -> None:
    nav = R["navy"]
    pnk = R["pink"]
    brk = R["brick"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    kaw = R["kawara"]

    # Curved fibrous stalk with pale violet-cream ridges
    for y in range(cap_y + cap_ry - 1, stalk_bot + 1):
        t = (y - (cap_y + cap_ry - 1)) / max(1, stalk_bot - (cap_y + cap_ry - 1))
        scx = cx + int(round(tilt * math.sin(t * math.pi * 0.7)))
        hw = stalk_w + (1 if t > 0.75 else 0)
        for x in range(scx - hw, scx + hw + 1):
            if x == scx - hw:
                col = kaw[1]
            elif x == scx + hw:
                col = nav[0]
            elif x < scx:
                col = crm[5] if y > cap_y + cap_ry + 2 else kaw[3]
            elif x == scx:
                col = crm[4] if y > cap_y + cap_ry + 2 else kaw[2]
            else:
                col = kaw[4] if y > cap_y + cap_ry + 3 else kaw[2]
            c.px(x, y, col)

    # 3/4 Underside bioluminescent gill ring visible beneath cap rim
    gill_cy = cap_y + cap_ry - 1
    for y in range(gill_cy - 2, gill_cy + 3):
        for x in range(cx - cap_rx + 1, cx + cap_rx):
            dx = (x - cx) / max(1.0, float(cap_rx - 1))
            dy = (y - gill_cy) / 2.6
            if dx * dx + dy * dy <= 1.0:
                if abs(x - cx) % 2 == 0:
                    c.px(x, y, tel[3] if x < cx else tel[2])
                else:
                    c.px(x, y, nav[1])

    # Domed 3/4 violet-indigo mushroom cap with scalloped organic skirt
    for y in range(cap_y - cap_ry, cap_y + cap_ry):
        for x in range(cx - cap_rx - 1, cx + cap_rx + 2):
            dx = (x - cx) / max(1.0, float(cap_rx))
            # Slightly taller upper dome, flatter wavy front brim
            ry_eff = cap_ry * (1.05 if y < cap_y else 0.78)
            dy = (y - cap_y) / max(1.0, ry_eff)
            wave = 0.08 * math.sin((x - cx) * 0.9) if y >= cap_y else 0.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0 + wave:
                is_edge = d2 > 0.78 + wave
                lit = -(0.6 * dx + 0.75 * dy)
                if is_edge:
                    if y >= cap_y + int(ry_eff * 0.45):
                        # Glowing cyan-teal rim lip along front cap margin!
                        col = tel[4] if x < cx else tel[3]
                    else:
                        col = nav[0] if x > cx else nav[1]
                else:
                    if lit > 0.45:
                        col = pnk[3]
                    elif lit > 0.12:
                        col = pnk[2]
                    elif lit > -0.25:
                        col = brk[2] if ((x + y) % 4 != 0) else nav[3]
                    else:
                        col = nav[1]
                c.px(x, y, col)

    # Glowing bioluminescent teal-cyan warts/spots across the 3/4 cap dome
    spots = [
        (cx - cap_rx // 2, cap_y - cap_ry // 2, 2),
        (cx + 1, cap_y - (cap_ry * 2) // 3, 2),
        (cx - 2, cap_y - 1, 2),
        (cx + cap_rx // 2 - 1, cap_y - 2, 1),
        (cx - cap_rx + 3, cap_y + 1, 1),
        (cx + 3, cap_y + 2, 1),
    ]
    for sx, sy, sr in spots:
        if sr == 2:
            c.rect(sx - 1, sy, sx + 1, sy + 1, tel[4])
            c.hline(sx, sx + 1, sy - 1, tel[3])
            c.px(sx, sy, gls[6])
            c.px(sx - 1, sy, tel[5])
        else:
            c.px(sx, sy, tel[5])
            c.px(sx + 1, sy, tel[3])
            c.px(sx, sy, wht[6] if sx < cx else tel[5])


def make_jng_msh() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    mos = R["moss"]
    fol = R["foliage"]
    dw = R["darkwood"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    pnk = R["pink"]

    # Mossy root bed + contact shadow (y=36..46)
    c.shadow_under(6, 43, 43, 46, dw[0])
    c.ellipse(24, 41, 18, 5, mos[0])
    c.ellipse(23, 40, 16, 4, fol[1])
    for mx, my, mc in [
        (9, 40, mos[2]), (11, 39, fol[3]), (14, 42, mos[1]), (20, 43, fol[2]),
        (28, 42, mos[2]), (35, 41, fol[2]), (38, 40, mos[1]), (16, 38, fol[3]),
    ]:
        c.rect(mx, my, mx + 2, my + 1, mc)

    # Back-right medium mushroom
    draw_mushroom(c, cx=33, cap_y=20, cap_rx=10, cap_ry=7, stalk_bot=40, stalk_w=2, tilt=-1)
    # Hero tall central-left mushroom
    draw_mushroom(c, cx=19, cap_y=12, cap_rx=13, cap_ry=9, stalk_bot=41, stalk_w=3, tilt=2)
    # Front-left smaller young spore mushroom
    draw_mushroom(c, cx=11, cap_y=29, cap_rx=7, cap_ry=5, stalk_bot=42, stalk_w=2, tilt=-1)
    # Tiny glowing sprout mushrooms at front-right base
    c.vline(28, 37, 42, pnk[3])
    c.rect(26, 35, 30, 37, pnk[2])
    c.hline(27, 29, 35, tel[5])
    c.px(28, 35, wht[6])

    # Floating luminous spore motes around caps
    for sx, sy, col in [
        (5, 16, tel[4]), (8, 7, tel[5]), (35, 8, gls[6]), (42, 17, tel[4]),
        (40, 29, tel[5]), (26, 26, wht[6]), (4, 26, tel[3]), (31, 4, tel[4]),
    ]:
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-jng-tre — 64x64 (4x4, Class A)
# 거대 밀림 마수림 나무 — CRITICAL: irregular multi-lobed emerald foliage puffs!
# ---------------------------------------------------------------------------
def make_jng_tre() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]

    # Ground contact shadow & mossy forest floor mound (y=55..62)
    c.shadow_under(12, 54, 57, 62, dw[0])
    c.ellipse(32, 58, 19, 4, fol[0])
    for rx, ry, rw in [(15, 57, 4), (21, 59, 5), (37, 59, 6), (45, 57, 4)]:
        c.rect(rx, ry, rx + rw, ry + 1, mos[1])
        c.px(rx + 1, ry, fol[3])

    # Gnarled furrowed trunk & splayed primeval buttress roots (y=34..60)
    # Main trunk column (x=26..37, y=32..57)
    for y in range(30, 58):
        flare = max(0, (y - 45) // 2)
        lx = 26 - flare
        rx = 37 + flare
        for x in range(lx, rx + 1):
            rel = x - lx
            w_span = max(1, rx - lx)
            if x == lx or x == rx:
                col = dw[0]
            elif rel <= w_span // 4:
                col = wod[4] if (y + x) % 5 != 0 else ced[3]
            elif rel <= w_span // 2:
                col = wod[3] if (x % 3 != 0) else dw[2]
            elif rel <= (w_span * 3) // 4:
                col = dw[3] if (y % 4 != 0) else dw[1]
            else:
                col = dw[1]
            c.px(x, y, col)

    # Splayed gnarled buttress root claws gripping the ground
    root_paths = [
        [(25, 50), (20, 55), (14, 59), (18, 60), (26, 55)],
        [(29, 52), (26, 58), (23, 61), (27, 61), (31, 56)],
        [(34, 52), (37, 58), (41, 61), (44, 60), (38, 54)],
        [(38, 49), (45, 55), (50, 58), (47, 59), (38, 53)],
    ]
    for pts in root_paths:
        c.poly(pts, dw[2])
        c.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], wod[4])
        c.line(pts[1][0], pts[1][1], pts[2][0], pts[2][1], wod[3])
        c.line(pts[2][0], pts[2][1], pts[3][0], pts[3][1], dw[0])

    # Dark bark hollow & glowing moss patches on trunk
    c.rect(30, 44, 33, 49, dw[0])
    c.vline(29, 45, 48, wod[3])
    c.px(31, 46, tel[3])
    c.px(32, 47, tel[4])
    for mx, my in [(26, 41), (27, 42), (35, 51), (22, 56), (42, 56)]:
        c.px(mx, my, fol[3])
        c.px(mx + 1, my, mos[2])

    # Upper spreading gnarled limbs reaching into canopy
    c.poly([(27, 34), (16, 24), (19, 21), (30, 31)], dw[2])
    c.poly([(36, 34), (47, 23), (44, 20), (33, 31)], dw[1])

    # --- Irregular Clustered Multi-Lobed Emerald Canopy (10 distinct puffs!) ---
    # Back / lower-shadow puffs drawn first so front sunlit lobes overlap with deep crevices
    draw_emerald_leaf_puff(c, cx=13, cy=31, rw=10, rh=8, light_shift=-1, seed=11)  # lower-left drooping bough
    draw_emerald_leaf_puff(c, cx=51, cy=32, rw=10, rh=8, light_shift=-2, seed=19)  # lower-right shaded bough
    draw_emerald_leaf_puff(c, cx=48, cy=19, rw=11, rh=9, light_shift=-1, seed=23)  # upper-right bough
    draw_emerald_leaf_puff(c, cx=33, cy=35, rw=11, rh=7, light_shift=-1, seed=29)  # lower-center overhang

    # Deep dark interior branch gap glimpse between mid-lobes (preserves organic depth)
    c.rect(28, 23, 35, 28, fol[0])
    c.line(29, 27, 25, 22, dw[2])
    c.line(34, 27, 38, 22, dw[1])

    # Mid-layer irregular puffs
    draw_emerald_leaf_puff(c, cx=16, cy=19, rw=11, rh=9, light_shift=1, seed=31)   # upper-left sunlit bough
    draw_emerald_leaf_puff(c, cx=41, cy=27, rw=11, rh=8, light_shift=-1, seed=37)  # mid-right lobe
    draw_emerald_leaf_puff(c, cx=21, cy=28, rw=11, rh=8, light_shift=0, seed=41)   # mid-left-front lobe

    # Crown apex & forward hero puffs (asymmetric multi-peaked silhouette!)
    draw_emerald_leaf_puff(c, cx=38, cy=12, rw=10, rh=8, light_shift=0, seed=43)   # right crown sub-peak
    draw_emerald_leaf_puff(c, cx=27, cy=10, rw=11, rh=8, light_shift=1, seed=47)   # top-left sunlit apex crown
    draw_emerald_leaf_puff(c, cx=30, cy=21, rw=10, rh=7, light_shift=1, seed=53)   # central sunlit forward puff

    # Hanging primeval jungle liana vines & luminescent spore blossoms draping from boughs
    vines = [
        (11, 36, 47, False),
        (15, 37, 44, True),
        (46, 37, 49, True),
        (52, 36, 45, False),
        (23, 36, 42, False),
    ]
    for vx, vy0, vy1, has_spore in vines:
        for vy in range(vy0, vy1 + 1):
            sway = 1 if ((vy // 3) % 2 == 1) else 0
            c.px(vx + sway, vy, fol[1] if vy % 2 == 0 else mos[2])
            if vy % 3 == 1:
                c.px(vx + sway - 1, vy, fol[3])
        if has_spore:
            c.px(vx, vy1 + 1, tel[4])
            c.px(vx, vy1 + 2, gls[6])

    # Subtle glowing bioluminescent jungle spore flecks tucked in canopy crevices
    for sx, sy in [(18, 24), (35, 17), (43, 29), (24, 14), (12, 29)]:
        c.px(sx, sy, tel[4])
        c.px(sx + 1, sy, tel[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-jng-flw — 48x48 (3x3, Class A)
# 거대 식충 마수 꽃 (Open toothed crimson-and-violet giant carnivorous flower pod)
# ---------------------------------------------------------------------------
def make_jng_flw() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    fol = R["foliage"]
    mos = R["moss"]
    red = R["red"]
    pnk = R["pink"]
    brk = R["brick"]
    nav = R["navy"]
    grn = R["green"]
    tel = R["teal"]
    crm = R["cream"]
    wht = R["white"]
    dw = R["darkwood"]

    # Ground contact shadow
    c.shadow_under(7, 42, 42, 45, dw[0])

    # Writhing thorny dark-emerald basal leaves & coiled tendrils (y=28..44)
    leaf_blades = [
        [(22, 37), (6, 33), (3, 38), (13, 42)],   # left jagged leaf
        [(26, 37), (41, 32), (44, 38), (34, 42)], # right jagged leaf
        [(20, 39), (10, 44), (18, 46), (24, 41)], # front-left leaf
        [(27, 39), (37, 44), (30, 46), (24, 41)], # front-right leaf
        [(18, 33), (5, 22), (10, 20), (21, 30)],  # upper-left sepal leaf
        [(30, 33), (42, 21), (37, 19), (27, 30)], # upper-right sepal leaf
    ]
    for pts in leaf_blades:
        c.poly(pts, fol[1])
        c.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], fol[4])
        c.line(pts[1][0], pts[1][1], pts[2][0], pts[2][1], fol[2])
        c.line(pts[2][0], pts[2][1], pts[3][0], pts[3][1], fol[0])

    # Thick 5 splayed spotted crimson-violet outer petals around the central maw
    petals = [
        [(24, 18), (16, 4), (24, 2), (32, 4)],     # north crown petal
        [(20, 20), (4, 10), (3, 18), (15, 25)],    # upper-left petal
        [(28, 20), (43, 10), (44, 18), (33, 25)],  # upper-right petal
        [(19, 26), (5, 28), (9, 36), (21, 33)],    # lower-left petal
        [(29, 26), (42, 28), (38, 36), (27, 33)],  # lower-right petal
    ]
    for i, pts in enumerate(petals):
        base_col = red[2] if i in (0, 1, 3) else red[1]
        c.poly(pts, base_col)
        c.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], red[3] if i < 3 else brk[3])
        c.line(pts[1][0], pts[1][1], pts[2][0], pts[2][1], red[0])
        c.line(pts[2][0], pts[2][1], pts[3][0], pts[3][1], red[0])

    # Spotted warts on petals
    for sx, sy in [(23, 6), (26, 8), (9, 14), (12, 17), (37, 14), (35, 18), (11, 31), (36, 31)]:
        c.rect(sx, sy, sx + 1, sy + 1, pnk[4])
        c.px(sx, sy, pnk[5])

    # Bulbous veined front pod belly (3/4 front face below maw, x=13..34, y=22..40)
    for y in range(22, 41):
        for x in range(13, 35):
            dx = (x - 23.5) / 10.5
            dy = (y - 30.0) / 10.5
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy > 0.80:
                    col = brk[0]
                elif x < 21:
                    col = brk[3] if (x + y) % 4 != 0 else red[2]
                elif x < 27:
                    col = brk[2] if (x % 3 != 0) else nav[1]
                else:
                    col = brk[1]
                c.px(x, y, col)

    # 3/4 Gaping Maw Lip & Acidic Pool (center=(24, 21), rx=11, ry=7)
    c.ellipse(24, 21, 11, 7, red[3])
    c.ellipse(24, 21, 9, 5, nav[0])
    # Bubbling luminous green-cyan digestive acid deep inside throat
    c.ellipse(24, 22, 7, 3, tel[2])
    c.ellipse(24, 22, 5, 2, grn[4])
    c.px(22, 22, grn[5])
    c.px(25, 21, tel[5])
    c.px(23, 22, wht[6])

    # Writhing violet lure tongue emerging from throat center
    c.line(24, 23, 27, 17, pnk[3])
    c.line(27, 17, 29, 15, pnk[4])
    c.px(29, 14, tel[5])

    # Sharp ivory fangs ringing the upper and lower 3/4 jaw rim!
    upper_fangs = [16, 19, 22, 25, 28, 31]
    for fx in upper_fangs:
        fy = 16 if 19 <= fx <= 28 else 18
        c.px(fx, fy, crm[5])
        c.px(fx, fy + 1, wht[6])
        c.px(fx, fy + 2, crm[4])
    lower_fangs = [17, 20, 23, 26, 29]
    for fx in lower_fangs:
        fy = 26 if 20 <= fx <= 26 else 25
        c.px(fx, fy, crm[4])
        c.px(fx, fy - 1, wht[6])

    # Thick fleshy front lip highlight
    c.hline(18, 29, 27, pnk[3])
    c.hline(20, 27, 28, red[2])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-jng-rck — 48x32 (3x2, Class C)
# 덩굴 감긴 이끼 바위 (Damp jungle boulder wrapped in gnarled roots and moss)
# ---------------------------------------------------------------------------
def make_jng_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    fol = R["foliage"]
    mos = R["moss"]
    dw = R["darkwood"]
    wod = R["wood"]
    tel = R["teal"]

    # Ground contact shadow
    c.shadow_under(5, 44, 27, 30, dw[0])

    # Main 3/4 boulder silhouette (broad top plane y=5..15, faceted cliff front y=15..28)
    rock_pts = [
        (11, 6), (24, 4), (36, 6), (43, 12),
        (44, 22), (38, 28), (19, 29), (7, 26), (4, 18), (6, 10),
    ]
    c.poly(rock_pts, stn[1])

    # Sculpt faceted 3/4 stone planes (top sunlit table + 3 vertical front facets)
    top_pts = [(11, 7), (24, 5), (35, 7), (40, 12), (31, 15), (15, 15), (8, 11)]
    c.poly(top_pts, stn[4])
    c.poly([(12, 7), (24, 5), (29, 9), (16, 12), (9, 10)], stn[5])

    # Left-front lit facet
    c.poly([(7, 12), (16, 15), (18, 27), (8, 25), (5, 18)], stn[3])
    # Center cliff facet
    c.poly([(16, 15), (31, 15), (30, 28), (18, 28)], flg[2])
    # Right shaded facet
    c.poly([(31, 15), (41, 12), (43, 21), (37, 27), (30, 28)], stn[1])

    # Rock fissure cracks & crisp bevel highlights
    c.line(15, 15, 31, 15, stn[5])
    c.line(23, 16, 21, 26, stn[0])
    c.line(33, 15, 35, 24, stn[0])

    # Thick velvety multi-lobed emerald moss blanket draped over top-left crown
    draw_emerald_leaf_puff(c, cx=16, cy=9, rw=8, rh=5, light_shift=1, seed=5)
    draw_emerald_leaf_puff(c, cx=26, cy=8, rw=7, rh=4, light_shift=0, seed=13)
    draw_emerald_leaf_puff(c, cx=11, cy=14, rw=6, rh=4, light_shift=0, seed=17)

    # Gnarled strangler roots snaking across boulder crown and gripping front rock face
    root_lines = [
        [(20, 6), (24, 12), (26, 19), (25, 28)],
        [(28, 7), (33, 13), (37, 20), (39, 27)],
        [(13, 12), (15, 18), (12, 24), (10, 28)],
    ]
    for pts in root_lines:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0 + 1, y0, x1 + 1, y1, dw[0])
            c.line(x0, y0, x1, y1, wod[3])
            c.px(x0, y0, wod[4])

    # Damp moss & glowing cyan cave lichen flecks tucked into crevices
    for mx, my in [(22, 20), (31, 17), (16, 24), (36, 25), (8, 22)]:
        c.rect(mx, my, mx + 2, my + 1, mos[2])
    for lx, ly in [(21, 18), (27, 14), (14, 19), (34, 19)]:
        c.px(lx, ly, tel[4])
        c.px(lx + 1, ly, tel[5])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-jng-bog — 48x32 (3x2, Class B)
# 독성 늪지 기포 분출구 (Mucky rocky pool bubbling with luminous toxic green-violet gas)
# ---------------------------------------------------------------------------
def make_jng_bog() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    dw = R["darkwood"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    nav = R["navy"]
    pnk = R["pink"]
    brk = R["brick"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(4, 44, 27, 30, dw[0])

    # 3/4 Craggy mud-and-stone basin outer wall (x=3..44, y=7..29)
    c.ellipse(24, 19, 21, 10, stn[0])
    c.ellipse(24, 18, 20, 9, stn[1])
    # Craggy rocks & moss tufts around outer basin rim
    rim_rocks = [
        (7, 13, 6, 4, stn[3]), (14, 8, 7, 3, stn[4]), (25, 7, 8, 3, stn[3]),
        (36, 10, 6, 4, stn[2]), (39, 17, 6, 5, stn[1]), (5, 19, 6, 5, stn[2]),
        (11, 24, 9, 4, stn[2]), (22, 25, 10, 4, stn[1]), (33, 23, 8, 4, stn[1]),
    ]
    for rx, ry, rw, rh, rc in rim_rocks:
        c.ellipse(rx + rw // 2, ry + rh // 2, rw // 2, rh // 2, rc)
        c.px(rx + 1, ry + 1, mos[2] if rx < 28 else stn[3])

    # North inner retaining wall (3/4 depth drop into pool, 3px tall dark wet rock)
    c.ellipse(24, 18, 16, 6, dw[0])
    c.ellipse(24, 19, 16, 6, nav[0])

    # Churning toxic green-violet sludge surface (center=(24, 19), rx=15, ry=5.5)
    for y in range(13, 26):
        for x in range(8, 41):
            dx = (x - 24.0) / 15.2
            dy = (y - 19.2) / 5.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                swirl = math.sin(x * 0.45 + y * 0.8)
                if d2 > 0.76:
                    col = tel[1] if swirl >= 0 else brk[1]
                elif swirl > 0.35:
                    col = grn[4] if d2 < 0.4 else grn[3]
                elif swirl > -0.25:
                    col = tel[3] if y < 20 else grn[2]
                else:
                    # Toxic violet oil slick streaks
                    col = pnk[2] if d2 < 0.45 else nav[2]
                c.px(x, y, col)

    # 3D Glowing Gas Blisters / Bubbles rising from the bog!
    # Large intact dome bubble (left-center, x=16..21, y=15..19)
    c.ellipse(18, 17, 3, 2, grn[3])
    c.ellipse(18, 17, 2, 1, grn[5])
    c.px(17, 16, wht[6])
    c.px(19, 18, pnk[3])

    # Medium intact violet-green bubble (right, x=29..33, y=18..21)
    c.ellipse(31, 19, 2, 2, pnk[3])
    c.px(31, 19, grn[5])
    c.px(30, 18, wht[6])

    # Small bubble front-center
    c.rect(23, 21, 25, 22, grn[4])
    c.px(23, 21, grn[5])

    # Bursting gas bubble crater + rising toxic green-violet vapor wisps (y=2..15)!
    c.ellipse(25, 16, 3, 1, grn[5])
    c.hline(24, 26, 16, nav[1])
    vapor_pts = [
        (25, 13, grn[5]), (24, 12, grn[4]), (26, 11, pnk[4]),
        (25, 9, tel[5]), (23, 8, pnk[3]), (24, 6, grn[5]),
        (17, 12, tel[4]), (16, 10, pnk[3]), (32, 14, grn[4]), (33, 12, pnk[4]),
    ]
    for vx, vy, vc in vapor_pts:
        c.px(vx, vy, vc)

    # Mossy slime patches dripping over front rocky lip
    for mx, my in [(15, 25), (16, 26), (27, 25), (28, 26), (9, 21)]:
        c.px(mx, my, fol[3])
        c.px(mx, my + 1, mos[1])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-jng-idl — 32x48 (2x3, Class A)
# 덩굴 덮인 밀림 석상 우상 (Weathered mossy jungle totem idol with faint glowing blue eyes)
# ---------------------------------------------------------------------------
def make_jng_idl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    flg = R["flagstone"]
    fol = R["foliage"]
    mos = R["moss"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    dw = R["darkwood"]

    # Ground contact shadow
    c.shadow_under(5, 28, 43, 46, dw[0])

    # Stepped carved stone plinth (x=4..27, y=35..44)
    c.rect(4, 38, 27, 44, stn[0])
    c.rect(5, 36, 26, 38, stn[4])  # 3/4 visible plinth top ledge
    c.hline(5, 25, 36, stn[5])
    c.rect(5, 39, 26, 43, flg[2])
    c.vline(5, 39, 43, stn[3])
    c.vline(26, 39, 43, stn[1])
    # Carved geometric step pattern on plinth front
    for gx in range(8, 24, 4):
        c.rect(gx, 40, gx + 1, 42, stn[1])

    # Squat primal deity torso & folded clawed stone arms (x=6..25, y=23..36)
    c.rect(6, 23, 25, 36, stn[0])
    c.rect(7, 24, 24, 35, stn[2])
    c.vline(7, 24, 35, stn[4])
    c.vline(8, 24, 35, stn[3])
    c.vline(24, 24, 35, stn[1])
    # Folded stone arms clutching a glowing rune medallion on chest
    c.rect(8, 27, 13, 32, stn[3])
    c.rect(18, 27, 23, 32, flg[2])
    c.hline(8, 23, 33, stn[0])
    # Faint glowing cyan chest glyph
    c.rect(14, 28, 17, 31, stn[1])
    c.px(15, 29, gls[5])
    c.px(16, 29, blu[4])
    c.px(15, 30, blu[3])

    # Oversized carved totem mask head + 3/4 stepped headdress crown (x=5..26, y=4..23)
    # Headdress crown top plane (y=4..10)
    c.poly([(8, 4), (23, 4), (26, 9), (5, 9)], stn[4])
    c.hline(9, 22, 5, stn[5])
    # Stepped crest ears / horns on headdress
    c.rect(5, 7, 8, 13, stn[3])
    c.rect(23, 7, 26, 13, stn[2])
    c.frame(5, 7, 8, 13, stn[0])
    c.frame(23, 7, 26, 13, stn[0])

    # Carved mask front face (x=7..24, y=9..23)
    c.rect(7, 9, 24, 23, stn[0])
    c.rect(8, 10, 23, 22, stn[3])
    c.rect(16, 10, 23, 22, flg[2])  # right half slightly shaded
    # Deep overhanging stone brow ridge
    c.hline(8, 23, 12, stn[5])
    c.hline(8, 23, 13, stn[0])

    # Faintly glowing blue-cyan rune eyes under brow!
    # Left eye (x=10..13, y=14..15)
    c.rect(10, 14, 13, 15, blu[2])
    c.px(11, 14, gls[6])
    c.px(12, 14, wht[6])
    c.px(11, 15, blu[4])
    # Right eye (x=18..21, y=14..15)
    c.rect(18, 14, 21, 15, blu[2])
    c.px(19, 14, gls[6])
    c.px(20, 14, gls[5])
    c.px(19, 15, blu[4])

    # Broad flat totem nose & grimacing fanged stone mouth
    c.rect(14, 14, 17, 18, stn[4])
    c.vline(17, 14, 18, stn[1])
    c.rect(10, 19, 21, 22, stn[0])
    for fx in (11, 14, 17, 20):
        c.px(fx, 20, stn[5])
        c.px(fx, 21, stn[3])

    # Weathered cracks, thick moss cap on right shoulder/crown, and creeping vine!
    c.line(11, 6, 13, 11, stn[1])
    draw_emerald_leaf_puff(c, cx=21, cy=7, rw=5, rh=4, light_shift=0, seed=9)
    draw_emerald_leaf_puff(c, cx=9, cy=36, rw=4, rh=3, light_shift=1, seed=15)
    # Creeping vine snaking diagonally from right crown down across torso to base
    vine_pts = [(23, 10), (24, 16), (22, 22), (19, 26), (21, 33), (23, 40)]
    for i in range(len(vine_pts) - 1):
        c.line(vine_pts[i][0], vine_pts[i][1], vine_pts[i + 1][0], vine_pts[i + 1][1], fol[2])
        c.px(vine_pts[i][0] - 1, vine_pts[i][1], mos[3])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-jng-log — 64x32 (4x2, Class B)
# 속 빈 거목 통나무 다리 (Massive mossy fallen hollow tree trunk serving as a jungle path)
# ---------------------------------------------------------------------------
def make_jng_log() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    eth = R["earth"]
    fol = R["foliage"]
    mos = R["moss"]
    tel = R["teal"]
    pnk = R["pink"]
    gls = R["glass"]

    # Ground contact shadow beneath fallen trunk
    c.shadow_under(4, 60, 26, 29, dw[0])

    # Cylindrical 3/4 fallen trunk body (x=4..59, y=6..26)
    for x in range(4, 60):
        # Slight natural sag/organic contour along 64px span
        sag = 1 if 22 <= x <= 42 else 0
        # Splintered jagged silhouette at left and right broken ends
        y_top = 6 + sag
        y_bot = 26 + sag
        if x < 9:
            notch = (9 - x) // 2
            y_top += notch if (x % 2 == 0) else 0
        if x > 55:
            notch = (x - 55) // 2
            y_bot -= notch if (x % 2 == 1) else 0

        for y in range(y_top, min(30, y_bot + 1)):
            rel_y = y - y_top
            span = max(1, y_bot - y_top)
            if y == y_top or y == y_bot:
                col = dw[0]
            elif rel_y <= 3:
                # Top-left sunlit bark ridge
                col = wod[5] if ((x + y) % 6 != 0) else ced[4]
            elif rel_y <= 8:
                # Walkable top bark table
                col = wod[4] if (x % 7 != 0) else wod[3]
            elif rel_y <= 13:
                # Front upper bark face with horizontal bark furrows
                col = wod[3] if ((y + x // 5) % 3 != 0) else dw[2]
            elif rel_y <= 17:
                col = dw[3] if ((x + y * 2) % 4 != 0) else dw[1]
            else:
                # Under-belly deep bark shadow
                col = dw[1]
            c.px(x, y, col)

    # Dark hollow interior mouth on the left end (3/4 oblique opening at x=3..11, y=8..25)
    c.ellipse(7, 17, 4, 8, eth[3])   # splintered heartwood ring
    c.ellipse(7, 17, 3, 6, dw[0])    # deep hollow tunnel shadow
    c.vline(4, 12, 22, eth[4])       # sunlit outer heartwood rim
    # Right end partial hollow opening glimpse + broken root stubs (x=55..60, y=9..24)
    c.ellipse(58, 17, 3, 7, eth[2])
    c.ellipse(59, 17, 2, 5, dw[0])

    # Broken knot hole in mid-front bark revealing dark hollow core + glowing eyes/spores!
    c.ellipse(36, 19, 4, 3, eth[2])
    c.ellipse(36, 19, 3, 2, dw[0])
    c.px(35, 19, tel[4])
    c.px(37, 19, tel[5])

    # Lush walkable emerald moss blanket carpeting the 3/4 top deck of the log
    for mx, mw, seed in [(13, 14, 3), (29, 12, 11), (44, 10, 19)]:
        for y in range(6, 14):
            for x in range(mx, mx + mw):
                dx = (x - (mx + mw / 2)) / (mw / 2)
                dy = (y - 9.5) / 3.8
                jagged = 0.18 if ((x * 3 + y * 5 + seed) % 4 == 0) else 0.0
                if dx * dx + dy * dy <= 1.0 + jagged:
                    if y <= 8:
                        c.px(x, y, fol[5] if (x + y) % 2 == 0 else fol[4])
                    elif y <= 11:
                        c.px(x, y, fol[3] if (x % 3 != 0) else mos[3])
                    else:
                        c.px(x, y, fol[1])

    # Bioluminescent bracket shelf fungi clinging to front bark face
    for fx, fy in [(18, 18), (21, 21), (46, 17), (49, 20)]:
        c.hline(fx, fx + 3, fy, tel[5])
        c.hline(fx + 1, fx + 2, fy - 1, gls[6])
        c.hline(fx, fx + 3, fy + 1, pnk[2])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-jng-pod — 32x48 (2x3, Class A)
# 발광 꽃봉오리 등불 줄기 (Arching jungle stalk suspending a bright glowing cyan spore pod)
# ---------------------------------------------------------------------------
def make_jng_pod() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    fol = R["foliage"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    wht = R["white"]
    dw = R["darkwood"]

    # Ground contact shadow & rooted jungle bulb mound (y=38..46)
    c.shadow_under(5, 25, 43, 46, dw[0])
    c.ellipse(13, 42, 8, 3, fol[0])
    # Curled basal fern fronds around root bulb
    c.poly([(12, 41), (3, 36), (5, 42), (12, 43)], fol[2])
    c.poly([(14, 41), (23, 37), (21, 43), (14, 43)], fol[1])
    c.line(12, 41, 4, 37, fol[4])
    c.line(14, 41, 22, 38, fol[3])

    # Thick segmented arching stalk rising on left and curving over to x=22 (y=6..42)
    stalk_pts: list[tuple[int, int]] = []
    for i in range(42):
        t = i / 41.0
        if t < 0.68:
            # Rise gracefully up-left then bow right
            u = t / 0.68
            sx = int(round(13 - 4.5 * math.sin(u * math.pi * 0.85) + 4.0 * (u * u)))
            sy = int(round(41 - u * 33))
        else:
            # Shepherd's-crook arch over to x=22, y=14
            u = (t - 0.68) / 0.32
            ang = math.pi + u * math.pi * 0.95
            sx = int(round(17.5 + 5.0 * math.cos(ang)))
            sy = int(round(11.0 + 4.5 * math.sin(ang)))
        stalk_pts.append((sx, sy))

    for idx, (sx, sy) in enumerate(stalk_pts):
        thick = 2 if idx < 18 else 1
        for dx in range(-thick, thick + 1):
            if dx == -thick:
                col = fol[4]
            elif dx == thick:
                col = fol[0]
            else:
                col = fol[2] if (idx % 5 != 0) else mos[3]
            c.px(sx + dx, sy, col)
        # Small thorny bracts along outer curve
        if idx in (8, 16, 24):
            c.px(sx - thick - 1, sy - 1, fol[5])
            c.px(sx - thick - 1, sy, fol[1])

    # Hanging Bioluminescent Spore Lantern Pod suspended at (cx=22, cy=22, y=14..30)!
    px_c, py_c = 22, 22
    # Outer soft cyan aura specks (strictly binary alpha!)
    for ax, ay in [(15, 20), (29, 21), (17, 29), (26, 30), (21, 33), (23, 36)]:
        c.px(ax, ay, tel[4] if ay < 32 else tel[5])

    # Translucent ribbed glowing cyan lantern pod body (rx=5, ry=7)
    for y in range(py_c - 7, py_c + 8):
        for x in range(px_c - 5, px_c + 6):
            dx = (x - px_c) / 5.0
            # Tapered teardrop lantern shape
            ry_w = 5.0 if y >= py_c else 4.2
            rx_eff = 5.0 * (1.0 - 0.25 * abs(y - py_c) / 7.5)
            dx_t = (x - px_c) / max(1.5, rx_eff)
            dy = (y - py_c) / 7.2
            d2 = dx_t * dx_t + dy * dy
            if d2 <= 1.0:
                if d2 > 0.72:
                    col = blu[3] if x > px_c else tel[3]
                elif d2 > 0.36:
                    # Vertical luminous ribs
                    col = tel[5] if (x - px_c) % 2 == 0 else gls[5]
                elif d2 > 0.12:
                    col = gls[6]
                else:
                    col = wht[6]
                c.px(x, y, col)

    # Dark-emerald sepal calyx claws gripping the top of the glowing pod (y=13..18)
    for cx_off in (-3, 0, 3):
        c.vline(px_c + cx_off, 14, 17, fol[1])
        c.px(px_c + cx_off, 14, fol[4])
    c.hline(px_c - 2, px_c + 2, 14, fol[2])
    # Glowing spore tip droplet at bottom apex of pod
    c.px(px_c, py_c + 8, tel[4])
    c.px(px_c, py_c + 9, wht[6])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-jng-brb — 64x32 (4x2, Class B)
# 가시 덩굴 자연 방벽 (Dense tangled wall of dark thorny jungle brambles and blossoms)
# ---------------------------------------------------------------------------
def make_jng_brb() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wod = R["wood"]
    fol = R["foliage"]
    mos = R["moss"]
    red = R["red"]
    pnk = R["pink"]
    crm = R["cream"]
    tel = R["teal"]

    # Ground contact shadow across 4-tile span
    c.shadow_under(3, 61, 27, 30, dw[0])

    # Dense dark interior thicket backing so barrier feels solid & impenetrable (x=4..59, y=9..27)
    for idx, (cx, cy, rw, rh) in enumerate([
        (11, 19, 8, 8), (22, 17, 9, 9), (33, 18, 10, 9), (44, 17, 9, 9), (53, 19, 8, 8),
        (16, 13, 7, 6), (28, 12, 8, 6), (40, 12, 8, 6), (50, 14, 7, 6),
    ]):
        draw_emerald_leaf_puff(c, cx=cx, cy=cy, rw=rw, rh=rh, light_shift=-1 if idx < 5 else 0, seed=idx * 7 + 3)

    # Intertwined gnarled thorny briar canes weaving across top and front of hedge
    canes = [
        [(3, 25), (12, 14), (24, 21), (37, 11), (49, 22), (60, 15)],
        [(5, 16), (17, 25), (29, 13), (42, 24), (54, 13), (60, 24)],
        [(8, 27), (20, 18), (33, 26), (46, 16), (57, 27)],
    ]
    for c_idx, pts in enumerate(canes):
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0 + 1, x1, y1 + 1, dw[0])
            c.line(x0, y0, x1, y1, wod[3] if c_idx == 0 else dw[3])
            # Wicked pale-ivory & blood-tipped thorns jutting every 4px!
            mx = (x0 + x1) // 2
            my = (y0 + y1) // 2
            c.px(mx, my - 2, crm[5])
            c.px(mx, my - 1, wod[4])
            c.px(x0 + 2, y0 - 1, crm[4])

    # Jagged crown thorn spikes jutting above top silhouette (y=4..10)
    for sx, sy in [(10, 8), (16, 5), (23, 7), (29, 4), (37, 5), (43, 6), (50, 7), (56, 9)]:
        c.line(sx, sy + 3, sx - 1, sy, dw[2])
        c.px(sx - 1, sy, crm[5])
        c.px(sx, sy + 1, mos[2])

    # Toxic crimson-violet bramble blossoms nestled in the thorny barrier
    blossoms = [(14, 16), (27, 19), (38, 14), (48, 20), (55, 15)]
    for bx, by in blossoms:
        c.rect(bx - 1, by - 1, bx + 1, by + 1, red[2])
        c.px(bx - 1, by - 1, pnk[4])
        c.px(bx + 1, by - 1, pnk[3])
        c.px(bx - 1, by + 1, red[3])
        c.px(bx, by, tel[5])  # glowing cyan stamen core

    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-jng-mos — 48x32 (3x2, Class D, decal=True)
# 발광 포자 이끼 바닥 (Flat damp moss decal speckled with glowing teal spores)
# ---------------------------------------------------------------------------
def make_jng_mos() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    mos = R["moss"]
    fol = R["foliage"]
    mid = R["midori"]
    tar = R["tarmac"]
    tel = R["teal"]
    gls = R["glass"]

    # Flat walkable organic ground decal — zero drop shadow, irregular scalloped moss lobes
    lobes = [
        (23, 16, 18, 10),
        (12, 14, 9, 7),
        (35, 17, 10, 7),
        (18, 22, 10, 6),
        (30, 11, 9, 6),
    ]
    mask: set[tuple[int, int]] = set()
    for cx, cy, rx, ry in lobes:
        for y in range(max(1, cy - ry - 1), min(31, cy + ry + 2)):
            for x in range(max(1, cx - rx - 1), min(47, cx + rx + 2)):
                dx = (x - cx) / float(rx)
                dy = (y - cy) / float(ry)
                jagged = 0.16 if (((x // 2) * 7 + (y // 2) * 11) % 5 in (0, 2)) else -0.08
                if dx * dx + dy * dy <= 1.0 + jagged:
                    mask.add((x, y))

    # Calm low-contrast damp moss & slate stones across decal interior
    for x, y in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        patch = ((x // 3) * 5 + (y // 2) * 9) % 7
        if is_edge:
            c.px(x, y, mos[0] if patch < 4 else fol[1])
        else:
            if patch in (0, 1):
                c.px(x, y, fol[2])
            elif patch in (2, 3):
                c.px(x, y, mos[1])
            elif patch == 4:
                c.px(x, y, mos[2])
            elif patch == 5:
                c.px(x, y, mid[2])
            else:
                # Damp cavern stone peeking through moss mat
                c.px(x, y, tar[1])

    # Delicate bioluminescent mycelial threads & glowing teal spore speckles
    threads = [
        [(13, 14), (18, 15), (23, 13), (28, 15)],
        [(20, 18), (25, 20), (32, 18), (37, 19)],
    ]
    for pts in threads:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], tel[1])

    spores = [
        (11, 13, tel[3]), (15, 16, tel[4]), (19, 12, tel[5]), (23, 16, gls[5]),
        (27, 12, tel[4]), (31, 15, tel[5]), (36, 16, tel[3]), (17, 21, tel[4]),
        (25, 22, tel[5]), (33, 20, tel[4]), (9, 16, tel[2]), (40, 18, tel[3]),
    ]
    for sx, sy, sc in spores:
        if (sx, sy) in mask:
            c.px(sx, sy, sc)
            if (sx + 1, sy) in mask and sc in (tel[5], gls[5]):
                c.px(sx + 1, sy, tel[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-jng-msh", 3, 3, "Class A", make_jng_msh),
    ("hg-w03-jng-tre", 4, 4, "Class A", make_jng_tre),
    ("hg-w03-jng-flw", 3, 3, "Class A", make_jng_flw),
    ("hg-w03-jng-rck", 3, 2, "Class C", make_jng_rck),
    ("hg-w03-jng-bog", 3, 2, "Class B", make_jng_bog),
    ("hg-w03-jng-idl", 2, 3, "Class A", make_jng_idl),
    ("hg-w03-jng-log", 4, 2, "Class B", make_jng_log),
    ("hg-w03-jng-pod", 2, 3, "Class A", make_jng_pod),
    ("hg-w03-jng-brb", 4, 2, "Class B", make_jng_brb),
    ("hg-w03-jng-mos", 3, 2, "Class D (decal)", make_jng_mos),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 310
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b09 Primeval Spore Jungle (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 36), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 20),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) colors={rep.unique_colors}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
