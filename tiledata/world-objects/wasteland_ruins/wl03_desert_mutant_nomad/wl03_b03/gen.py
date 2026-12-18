#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b03.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b03
Title: 사막 오아시스·황야 고사목·풍차 (10)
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
for _p in (HARNESS_ROOT / "src", HARNESS_ROOT):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_scrub_tuft(
    c: Canvas,
    cx: int,
    cy: int,
    cols: tuple[RGBA, RGBA, RGBA, RGBA, RGBA],
    seed: int = 0,
) -> None:
    """Stamp an irregular notched organic leaf/scrub micro-lobe (NEVER a smooth oval!).

    cols = (outline_dark, deep_sh, mid_tone, bright_tone, top_spec)
    """
    out_c, sh_c, mid_c, hi_c, spec_c = cols
    # Hand-crafted asymmetric multi-pronged pixel masks (jagged notches + stray leaf tips)
    masks_A = [
        "  .#..#   ",
        " .**+**#. ",
        "#*++**+*#.",
        ".*+*@@*+# ",
        " #*@@@#*#.",
        "  #.###.  ",
    ]
    masks_B = [
        " .#...#.  ",
        "#**+.+**# ",
        ".*++*+*@#.",
        " #*+@@*#. ",
        " .#*@@*#  ",
        "   #..#.  ",
    ]
    masks_C = [
        "  #..#..  ",
        " #*++**#. ",
        "#*+*+*+*# ",
        ".*@*+@@*#.",
        " .##*@#.. ",
    ]
    grid = (masks_A, masks_B, masks_C)[seed % 3]
    flip = (seed // 3) % 2 == 1
    gh = len(grid)
    gw = len(grid[0])
    for ry, row in enumerate(grid):
        for rx_i, ch in enumerate(row):
            if ch == " ":
                continue
            rx = (gw - 1 - rx_i) if flip else rx_i
            px_x = cx + rx - gw // 2
            px_y = cy + ry - gh // 2
            if ch == "#":
                c.px(px_x, px_y, out_c)
            elif ch == "@":
                c.px(px_x, px_y, sh_c)
            elif ch == "*":
                c.px(px_x, px_y, mid_c)
            elif ch == "+":
                c.px(px_x, px_y, hi_c)
            elif ch == ".":
                c.px(px_x, px_y, spec_c if ry <= 1 else out_c)


# ---------------------------------------------------------------------------
# 1. wl-w03-oas-spr — 64x48px (4x3, Class A)
# 황무지 오아시스 웅덩이 — Small rocky desert spring basin ringed by scrub grass and stones.
# ---------------------------------------------------------------------------
def make_oas_spr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    cha = R["cha"]
    yel = R["yellow"]
    ert = R["earth"]
    soil = R["soil"]
    tel = R["teal"]
    gls = R["glass"]
    mid = R["midori"]
    mos = R["moss"]

    # Damp sandy desert apron around spring rocks
    for y in range(11, 45):
        for x in range(4, 60):
            dx = (x - 31.5) / 27.5
            dy = (y - 28.0) / 16.0
            wob = 0.08 * math.sin(x * 0.5 + y * 0.7) + 0.06 * math.cos(x * 0.8 - y * 0.4)
            d = dx * dx + dy * dy + wob
            if d <= 0.96:
                c.px(x, y, ert[2] if d < 0.78 else (ert[3] if (x + y) % 2 == 0 else cha[5]))

    # Sunken clear turquoise-teal spring water pool (x=11..52, y=17..37)
    for y in range(16, 38):
        for x in range(11, 53):
            dx = (x - 31.5) / 20.0
            dy = (y - 27.0) / 10.2
            wob = 0.09 * math.sin(x * 0.45 + y * 0.6)
            d = dx * dx + dy * dy + wob
            if d <= 0.92:
                # Submerged inner rock drop-off along top edge for crisp 3/4 basin depth!
                if y < 21 and d > 0.45:
                    col = soil[1] if y < 19 else tel[0]
                elif d > 0.72:
                    col = tel[2]
                elif d > 0.36:
                    col = tel[3] if (x + y) % 4 != 0 else gls[4]
                else:
                    col = tel[4] if y < 28 else gls[3]
                c.px(x, y, col)

    # Shimmering water surface ripples & sunlight glints
    c.hline(23, 30, 24, tel[5])
    c.hline(32, 39, 28, gls[5])
    c.hline(20, 26, 31, tel[4])
    c.px(25, 24, gls[6])
    c.px(35, 28, gls[6])

    # Helper to draw layered 3/4 sandstone boulders around the spring rim
    def draw_rock(cx_r: int, cy_r: int, rw: int, rh: int, tall: bool = False) -> None:
        for ry in range(-rh, rh + 1):
            for rx in range(-rw, rw + 1):
                nx = rx / max(rw, 1)
                ny = ry / max(rh, 1)
                if nx * nx + ny * ny + 0.12 * math.sin(rx + ry * 2) <= 1.0:
                    px_x, px_y = cx_r + rx, cy_r + ry
                    if abs(nx) > 0.82 or abs(ny) > 0.82:
                        col = ink[0]
                    elif ny < -0.25:
                        # 3/4 sunlit flat rock top plane
                        col = yel[4] if nx < 0.2 else cha[6]
                    elif ny < 0.25:
                        col = cha[5] if nx < 0 else cha[4]
                    else:
                        # Front vertical rock face
                        col = cha[3] if tall else soil[2]
                    c.px(px_x, px_y, col)
        c.hline(cx_r - rw // 2, cx_r + rw // 3, cy_r - rh + 1, yel[5])

    # Back elevated springhead rocks (x=13..50, y=9..19) with trickling water spout!
    for rx_c, ry_c, rw, rh in ((16, 17, 6, 4), (25, 13, 7, 5), (36, 13, 7, 5), (46, 17, 6, 4), (10, 23, 5, 4), (52, 23, 5, 4)):
        draw_rock(rx_c, ry_c, rw, rh, tall=True)

    # Trickling spring waterfall pouring between the two back boulders (x=29..32, y=13..22)
    c.rect(29, 13, 32, 21, tel[2])
    c.vline(30, 13, 21, gls[5])
    c.vline(31, 14, 21, tel[4])
    c.px(30, 15, gls[6])
    c.hline(28, 33, 21, gls[6])  # white/cyan splash foam at pool entry!

    # Foreground scalloped stone rim enclosing front of pool (y=34..42)
    for rx_c, ry_c, rw, rh in ((13, 33, 5, 4), (21, 37, 6, 4), (31, 38, 6, 4), (41, 37, 6, 4), (50, 33, 5, 4)):
        draw_rock(rx_c, ry_c, rw, rh, tall=False)

    # Asymmetric spiky scrub grass & oasis reed tufts (NO smooth ovals!)
    tuft_roots = [(9, 19), (19, 13), (44, 13), (54, 29), (15, 39), (46, 39)]
    for idx, (tx, ty) in enumerate(tuft_roots):
        blades = [(-3, -4), (-1, -6), (1, -5), (3, -3)]
        for bx, by in blades:
            c.line(tx, ty, tx + bx, ty + by, mid[3] if bx > 0 else mid[5])
            c.px(tx + bx, ty + by, mid[6] if idx % 2 == 0 else yel[4])
        c.px(tx, ty, mos[1])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-oas-tre — 48x64px (3x4, Class A)
# 뒤틀린 황야 고사목 — Gnarled sun-bleached desert tree with irregular multi-lobed sparse scrub canopy clusters.
# CRITICAL: Organic irregular clustered multi-lobed foliage/branch puffs (NEVER smooth lollipop ovals).
# ---------------------------------------------------------------------------
def make_oas_tre() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ert = R["earth"]
    mid = R["midori"]
    mos = R["moss"]

    # Ground root shadow & dry cracked sand stones (y=55..61)
    for rx in range(11, 38):
        if (rx * 3) % 4 != 0:
            c.px(rx, 59, ink[1])
            c.px(rx, 58, ert[1])
    # Small desert stones wedged between roots
    c.rect(13, 56, 16, 58, ert[3])
    c.px(14, 56, yel[4])
    c.rect(31, 57, 34, 59, ert[2])
    c.px(32, 57, yel[3])

    # Helper to draw gnarled tapering sun-bleached bark segments
    def draw_limb(pts: list[tuple[int, int, int]]) -> None:
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                t = s / steps
                cx_f = x0 + (x1 - x0) * t
                cy_f = y0 + (y1 - y0) * t
                rad = max(1, int(round(r0 + (r1 - r0) * t)))
                ix, iy = int(round(cx_f)), int(round(cy_f))
                for dx in range(-rad, rad + 1):
                    if dx == -rad or dx == rad:
                        col = dwd[0]
                    elif dx < 0:
                        col = yel[4] if (ix + iy) % 3 == 0 else ced[5]  # sun-bleached bark highlight!
                    elif dx == 0:
                        col = ced[3] if (iy % 4 != 0) else wod[2]       # twisted bark fissure
                    else:
                        col = wod[2]
                    c.px(ix + dx, iy, col)

    # Spreading gnarled roots at base
    c.line(20, 54, 11, 59, dwd[0])
    c.line(20, 53, 12, 58, ced[4])
    c.line(25, 54, 36, 59, dwd[0])
    c.line(25, 53, 35, 58, wod[3])
    c.line(22, 55, 21, 60, ced[3])

    # Winding S-curved gnarled trunk & 4 irregular crooked main limbs
    draw_limb([(23, 56, 4), (21, 47, 3), (19, 38, 3), (23, 29, 3)])
    # Left lower crooked bough
    draw_limb([(19, 38, 2), (13, 34, 2), (7, 31, 1)])
    # Upper-left main twisted bough + bare dead snag twig
    draw_limb([(22, 30, 2), (15, 23, 2), (9, 17, 1)])
    c.line(9, 17, 4, 14, dwd[0])
    c.line(5, 14, 7, 12, ced[5])  # bare dead sun-bleached twig tip!
    # Upper-center crooked crown limb
    draw_limb([(23, 29, 2), (25, 19, 2), (22, 10, 1)])
    c.line(22, 10, 19, 5, ced[4])
    c.line(23, 12, 27, 6, wod[3])
    # Right wide reaching bough + downward dead snag
    draw_limb([(24, 30, 2), (32, 25, 2), (39, 19, 1)])
    c.line(34, 25, 41, 28, dwd[0])
    c.line(35, 25, 42, 27, ced[4])
    c.line(39, 19, 44, 15, ced[5])

    # Back-layer darker scrub micro-lobes (behind upper branches for open airy depth!)
    back_cols = (ink[0], mid[1], mid[2], mos[3], mid[4])
    for bx, by, sd in ((14, 19, 1), (26, 14, 4), (34, 21, 2), (18, 12, 5)):
        draw_scrub_tuft(c, bx, by, back_cols, seed=sd)

    # Re-expose key foreground branch forks cutting across back foliage!
    c.line(22, 27, 16, 22, ced[4])
    c.line(24, 26, 31, 23, wod[3])

    # Multi-lobed sparse desert scrub canopy clusters (asymmetric sub-tufts with sky gaps between lobes!)
    fg_cols = (ink[0], mid[2], mid[4], mid[6], yel[4])
    dry_cols = (ink[0], mos[2], mid[4], yel[3], yel[5])

    # Cluster 1: Upper-center ragged crown (3 offset micro-tufts)
    draw_scrub_tuft(c, 20, 9, fg_cols, seed=0)
    draw_scrub_tuft(c, 26, 10, dry_cols, seed=3)
    draw_scrub_tuft(c, 23, 7, fg_cols, seed=2)

    # Cluster 2: Upper-left irregular bough pad (separated by clear sky gap from center & lower-left!)
    draw_scrub_tuft(c, 9, 17, fg_cols, seed=4)
    draw_scrub_tuft(c, 14, 16, dry_cols, seed=1)

    # Cluster 3: Lower-left sparse hanging tuft
    draw_scrub_tuft(c, 8, 30, dry_cols, seed=5)
    draw_scrub_tuft(c, 12, 31, fg_cols, seed=2)

    # Cluster 4: Upper-right windswept multi-pronged scrub cluster
    draw_scrub_tuft(c, 36, 18, fg_cols, seed=3)
    draw_scrub_tuft(c, 41, 19, dry_cols, seed=0)
    draw_scrub_tuft(c, 38, 15, fg_cols, seed=5)

    # Individual ragged stray thorny twigs & single dry leaf pixels breaking outer silhouette
    for sx, sy, col in (
        (3, 14, ced[5]), (18, 4, ced[5]), (28, 5, wod[4]), (44, 14, ced[5]),
        (43, 27, ced[4]), (5, 28, mid[5]), (15, 6, mid[6]), (43, 17, yel[4]),
    ):
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-oas-rib — 64x32px (4x2, Class B)
# 거대 짐승 갈비뼈 화석 — Sun-bleached curving giant beast ribcage half-buried in sand.
# ---------------------------------------------------------------------------
def make_oas_rib() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    cha = R["cha"]
    ert = R["earth"]
    soil = R["soil"]

    # Drifted desert sand mounds burying rib bases & spine (y=19..30)
    for y in range(19, 30):
        for x in range(4, 60):
            dx = (x - 32.0) / 27.5
            dy = (y - 25.0) / 5.2
            wob = 0.12 * math.sin(x * 0.35)
            if dx * dx + dy * dy + wob <= 1.0:
                col = cha[6] if y < 23 else (ert[4] if (x + y) % 2 == 0 else ert[3])
                if y >= 27:
                    col = soil[2]
                c.px(x, y, col)

    # Helper to draw a thick curved bone rib arch from spine (sx, sy) over peak to buried front tip (tx, ty)
    def draw_rib_arch(sx: int, sy: int, px_top: int, py_top: int, tx: int, ty: int, fg: bool) -> None:
        steps = 26
        for i in range(steps + 1):
            t = i / steps
            # Quadratic Bezier curve
            u = 1.0 - t
            bx = int(round(u * u * sx + 2 * u * t * px_top + t * t * tx))
            by = int(round(u * u * sy + 2 * u * t * py_top + t * t * ty))
            if fg:
                # 3px thick foreground bleached bone arch with top-left highlight & dark outline
                c.rect(bx - 1, by - 1, bx + 2, by + 2, ink[0])
            else:
                c.rect(bx - 1, by - 1, bx + 1, by + 1, ink[0])
        for i in range(steps + 1):
            t = i / steps
            u = 1.0 - t
            bx = int(round(u * u * sx + 2 * u * t * px_top + t * t * tx))
            by = int(round(u * u * sy + 2 * u * t * py_top + t * t * ty))
            if fg:
                c.px(bx, by, crm[6] if t < 0.55 else yel[4])
                c.px(bx - 1, by, yel[5] if t < 0.6 else crm[4])
                c.px(bx + 1, by + 1, kin[2])
                c.px(bx, by + 1, crm[4])
            else:
                c.px(bx, by, kin[3] if t < 0.5 else kin[2])

    # Far-side rib row (darker shaded bone arches curving back-left in 3/4 depth)
    far_ribs = [
        (14, 19, 11, 7, 8, 22),
        (23, 18, 20, 5, 16, 22),
        (32, 18, 29, 4, 25, 22),
        (41, 19, 38, 5, 34, 22),
        (50, 20, 47, 8, 43, 23),
    ]
    for r_args in far_ribs:
        draw_rib_arch(*r_args, fg=False)

    # Heavy segmented dorsal spine vertebrae running across center-back (x=9..56, y=16..23)
    for vx in range(10, 55, 5):
        vy = 18 + int(round(1.5 * math.sin((vx - 10) * 0.08)))
        c.rect(vx, vy - 2, vx + 4, vy + 3, ink[0])
        c.rect(vx + 1, vy - 1, vx + 3, vy + 2, yel[4])
        c.hline(vx + 1, vx + 3, vy - 1, crm[6])
        # Dorsal neural spine spur
        c.vline(vx + 2, vy - 4, vy - 2, crm[5])
        c.px(vx + 1, vy - 4, ink[0])
        c.px(vx + 3, vy - 3, ink[0])

    # Foreground rib row (5 massive sun-bleached curving ribs plunging into foreground sand!)
    fg_ribs = [
        (15, 19, 15, 8, 12, 26),
        (24, 18, 25, 5, 21, 27),
        (33, 18, 35, 4, 31, 28),
        (42, 19, 44, 5, 41, 27),
        (51, 20, 53, 8, 51, 26),
    ]
    for idx, r_args in enumerate(fg_ribs):
        if idx == 3:
            # Broken jagged rib stub on 4th rib for weathered fossil storytelling!
            draw_rib_arch(42, 19, 44, 7, 43, 15, fg=True)
            c.px(43, 16, ink[0])
        else:
            draw_rib_arch(*r_args, fg=True)

    # Sand drift overlapping buried foreground rib tips
    for rx_tip, ry_tip in ((12, 26), (21, 27), (31, 28), (51, 26)):
        c.hline(rx_tip - 2, rx_tip + 2, ry_tip, cha[6])
        c.hline(rx_tip - 3, rx_tip + 3, ry_tip + 1, ert[3])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-oas-wml — 48x64px (3x4, Class A)
# 녹슨 양수 풍차 타워 — Tall skeletal rusted windmill tower with battered metal fan blades.
# ---------------------------------------------------------------------------
def make_oas_wml() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    stn = R["stone"]
    ced = R["cedar"]
    wod = R["wood"]
    gls = R["glass"]

    # Ground shadow & stone wellhead plinth (x=8..39, y=54..62)
    c.ellipse(24, 60, 17.0, 2.5, ink[1])
    c.rect(12, 54, 35, 61, ink[0])
    c.rect(13, 55, 34, 57, stn[4])
    c.hline(13, 34, 55, stn[5])
    c.rect(13, 58, 34, 60, stn[2])
    # Cast-iron wellhead pump cylinder & dripping water spout at center base
    c.rect(22, 49, 26, 57, ink[0])
    c.vline(23, 50, 56, cha[5])
    c.vline(24, 50, 56, cha[3])
    c.hline(25, 29, 53, stl[4])
    c.px(29, 54, gls[5])
    c.px(29, 56, gls[6])

    # Tall skeletal 4-legged rusted steel lattice tower tapering from y=56 up to y=18
    # Back two legs (darker steel in 3/4 depth)
    c.line(13, 55, 21, 19, ink[0])
    c.line(14, 55, 22, 19, ibu[2])
    c.line(34, 55, 26, 19, ink[0])
    c.line(33, 55, 25, 19, ibu[2])

    # Vertical iron pump sucker-rod running straight down center of tower
    c.vline(24, 18, 50, cha[4])

    # Lattice X-braces & horizontal girts at y=27, 37, 47
    tiers = [(20, 27, 27), (17, 30, 37), (13, 34, 47)]
    prev_l, prev_r, prev_y = 21, 26, 19
    for xl, xr, ty in tiers:
        c.line(prev_l, prev_y, xr, ty, cha[3])
        c.line(prev_r, prev_y, xl, ty, stl[3])
        c.hline(xl, xr, ty, ink[0])
        c.hline(xl, xr, ty - 1, cha[5] if ty == 37 else stl[4])
        prev_l, prev_r, prev_y = xl, xr, ty

    # Mid-tower 3/4 wooden maintenance platform deck at y=35..38
    c.rect(15, 35, 32, 38, ink[0])
    c.rect(16, 36, 31, 37, ced[4])
    c.hline(16, 31, 36, ced[5])

    # Foreground two main angle-iron legs (lit top-left steel + rust patches)
    c.line(9, 59, 20, 18, ink[0])
    c.line(10, 59, 21, 18, stl[5])
    c.line(11, 59, 21, 19, cha[4])
    c.line(38, 59, 27, 18, ink[0])
    c.line(37, 59, 26, 18, stl[4])
    c.line(36, 59, 26, 19, cha[3])

    # Side ladder rungs up the left leg
    for ly in range(24, 57, 4):
        lx = 20 - (ly - 18) * 10 // 41
        c.hline(lx, lx + 3, ly, stl[5])

    # Top gearbox masthead & weathered sheet-metal tail vane extending right-back (x=24..45, y=9..18)
    c.rect(25, 12, 33, 16, ink[0])
    c.hline(26, 32, 13, stl[5])
    # Trapezoidal battered tail vane fin (x=32..45, y=8..17)
    for vy in range(9, 18):
        x0 = 32
        x1 = 45 if 10 <= vy <= 16 else 43
        c.hline(x0, x1, vy, cha[5] if vy < 13 else cha[4])
        c.px(x0, vy, ink[0])
        c.px(x1, vy, ink[0])
    c.hline(32, 43, 8, ink[0])
    c.hline(32, 43, 17, ink[0])
    # Faded red stripe & bullet-hole notch on tail vane
    c.vline(39, 10, 16, red[4])
    c.vline(40, 10, 16, aka[5])
    c.px(36, 12, None)
    c.px(36, 11, ink[0])

    # Multi-blade galvanized windmill rotor wheel on left-front in 3/4 view (cx=18, cy=15, rx=11, ry=12)
    cx_w, cy_w = 18, 15
    # Outer circular steel rim band
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        rx_p = int(round(cx_w + 10.5 * math.cos(rad)))
        ry_p = int(round(cy_w + 11.5 * math.sin(rad)))
        c.px(rx_p, ry_p, ink[0] if 30 < deg < 210 else stl[4])
        ix_p = int(round(cx_w + 9.6 * math.cos(rad)))
        iy_p = int(round(cy_w + 10.6 * math.sin(rad)))
        c.px(ix_p, iy_p, stl[5] if deg >= 180 else ibu[3])

    # 11 radiating battered metal fan blades (skip 1 angle at deg=120 for authentic missing-blade gap!)
    for idx_b, deg in enumerate(range(0, 360, 30)):
        if deg == 120:
            continue  # broken/missing fan vane!
        rad = math.radians(deg)
        rad_side = math.radians(deg + 11)
        for r_step in range(3, 10):
            bx1 = int(round(cx_w + r_step * 0.95 * math.cos(rad)))
            by1 = int(round(cy_w + r_step * 1.05 * math.sin(rad)))
            bx2 = int(round(cx_w + r_step * 0.95 * math.cos(rad_side)))
            by2 = int(round(cy_w + r_step * 1.05 * math.sin(rad_side)))
            b_col = stl[6] if deg in (180, 210, 240, 270) else (cha[4] if idx_b % 3 == 0 else ibu[4])
            c.px(bx1, by1, ink[0])
            c.px(bx2, by2, b_col)

    # Central rusted iron rotor nose cone hub
    c.ellipse(cx_w, cy_w, 2.8, 3.0, ink[0])
    c.ellipse(cx_w, cy_w, 1.8, 2.0, cha[5])
    c.px(cx_w - 1, cy_w - 1, aka[6])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-oas-trg — 48x32px (3x2, Class B)
# 나무 물구유 통 — Weathered wooden livestock watering trough fed by a rusty pipe.
# ---------------------------------------------------------------------------
def make_oas_trg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stl = R["steel"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    soil = R["soil"]

    # Damp spilled mud puddle & ground shadow underneath trough
    c.ellipse(25, 28, 20.0, 2.8, soil[1])
    c.rect(6, 27, 38, 29, ink[1])

    # Crooked rusted iron standpipe rising on right-back & feeding over trough rim (x=37..44, y=3..27)
    c.rect(40, 4, 43, 27, ink[0])
    c.vline(41, 5, 26, cha[5])
    c.vline(42, 5, 26, cha[3])
    # Horizontal top elbow & brass tap wheel overhanging right end of trough
    c.rect(34, 4, 43, 7, ink[0])
    c.hline(35, 42, 5, stl[5])
    c.hline(35, 42, 6, cha[4])
    c.rect(34, 6, 37, 9, ink[0])
    c.vline(35, 7, 8, cha[5])
    # Red/orange valve turn-handle on pipe
    c.hline(38, 41, 3, R["red"][4])

    # Notched timber cross-leg chocks supporting trough ends (x=7..11, 31..35)
    for lx in (7, 31):
        c.rect(lx, 24, lx + 4, 29, dwd[0])
        c.rect(lx + 1, 25, lx + 3, 28, wod[3])

    # Heavy rectangular wooden watering trough in 3/4 perspective (x=4..39, y=10..26)
    c.rect(4, 10, 39, 26, dwd[0])
    # 3/4 Top wooden rim frame (y=11..18)
    c.rect(5, 11, 38, 18, ced[4])
    c.hline(5, 38, 11, ced[6])
    c.vline(5, 11, 18, ced[5])

    # Shimmering oasis water inside trough basin (x=7..36, y=12..17)
    c.rect(7, 12, 36, 13, wod[1])  # inner back wall shadow above waterline
    c.rect(7, 13, 36, 17, tel[3])
    c.hline(8, 35, 13, tel[2])
    c.hline(9, 22, 15, gls[5])
    c.hline(24, 31, 16, tel[5])

    # Falling water stream from pipe tap + white splash ripple rings at x=35!
    c.vline(35, 9, 15, gls[5])
    c.px(35, 11, gls[6])
    c.hline(33, 36, 15, gls[6])
    c.px(32, 15, tel[5])

    # Front vertical weathered plank wall banded with rusted iron straps (y=19..25)
    c.rect(5, 19, 38, 25, flw[3])
    c.hline(5, 38, 19, ced[4])
    c.hline(5, 38, 22, dwd[1])  # horizontal plank seam
    c.hline(5, 38, 25, wod[2])
    # Damp mossy seepage stain below rim
    c.vline(19, 19, 22, R["moss"][2])
    c.px(20, 20, R["moss"][3])
    # Rusted iron binding straps at ends & center
    for sx in (6, 21, 36):
        c.rect(sx, 11, sx + 1, 25, ink[0])
        c.vline(sx, 11, 18, stl[5])
        c.vline(sx, 19, 25, stl[3])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-oas-cac — 32x48px (2x3, Class A)
# 사막 선인장 군락 — Cluster of ribbed dusty-green desert cacti with spiky arms.
# ---------------------------------------------------------------------------
def make_oas_cac() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    mid = R["midori"]
    fol = R["foliage"]
    mos = R["moss"]
    yel = R["yellow"]
    cha = R["cha"]
    ert = R["earth"]
    pnk = R["pink"]

    # Rocky sandy desert mound base (y=40..46)
    c.ellipse(16, 43, 13.0, 3.0, ink[1])
    c.ellipse(16, 42, 11.5, 2.5, ert[3])
    c.hline(9, 22, 41, cha[6])

    # Helper for pleated ribbed saguaro column segment
    def saguaro_col(cx_s: int, y0: int, y1: int, hw: int) -> None:
        for y in range(y0, y1 + 1):
            w = hw - (1 if y in (y0, y0 + 1) else 0)
            for dx in range(-w, w + 1):
                if dx == -w or dx == w or y == y0:
                    col = ink[0]
                elif dx == -w + 1:
                    col = mid[6]  # sunlit left rib
                elif dx == -1:
                    col = fol[2]  # vertical rib valley groove!
                elif dx == 0:
                    col = mid[5]  # center lit rib crest
                elif dx == 1:
                    col = fol[1]  # right rib groove
                else:
                    col = mid[3]
                c.px(cx_s + dx, y, col)
        c.hline(cx_s - hw + 2, cx_s + hw - 2, y0 + 1, mid[6])

    # Main tall central saguaro trunk (x=12..20, y=7..43)
    saguaro_col(16, 7, 43, 4)

    # Right higher elbow arm (x=20..28, y=13..26)
    c.rect(20, 23, 26, 27, ink[0])
    c.hline(20, 25, 24, mid[5])
    c.hline(20, 25, 25, mid[4])
    c.hline(20, 25, 26, fol[2])
    saguaro_col(25, 13, 26, 3)

    # Left lower elbow arm (x=4..12, y=19..31)
    c.rect(6, 27, 12, 31, ink[0])
    c.hline(7, 12, 28, mid[6])
    c.hline(7, 12, 29, mid[4])
    c.hline(7, 12, 30, fol[2])
    saguaro_col(7, 19, 30, 3)

    # Desert magenta-pink cactus flowers blooming on top of main crown & right arm!
    for fx, fy in ((16, 6), (25, 12)):
        c.rect(fx - 1, fy - 1, fx + 1, fy, pnk[3])
        c.px(fx - 1, fy - 1, pnk[5])
        c.px(fx, fy - 1, yel[5])

    # Crisp pale spine ticks sticking out asymmetrically along cactus ribs
    spines = [
        (11, 11), (11, 16), (21, 10), (21, 18), (21, 33),
        (3, 22), (3, 26), (29, 16), (29, 21), (11, 35),
    ]
    for sx, sy in spines:
        c.px(sx, sy, yel[5])

    # Foreground-left plump ribbed barrel cactus (x=5..13, y=34..44)
    c.ellipse(9, 39, 4.2, 5.0, ink[0])
    for y in range(35, 44):
        for x in range(6, 13):
            if (x - 9) ** 2 / 11.0 + (y - 39) ** 2 / 18.0 <= 1.0:
                c.px(x, y, mid[6] if x == 7 else (fol[2] if x in (8, 10) else mid[4]))
    c.px(9, 34, yel[5])

    # Foreground-right clustered multi-pad prickly-pear lobes (irregular angled pads, x=19..29, y=32..44)
    pads = [(22, 39, 3, 4), (25, 35, 2, 3), (19, 35, 2, 3)]
    for px_c, py_c, pw, ph in pads:
        c.rect(px_c - pw, py_c - ph, px_c + pw, py_c + ph, ink[0])
        c.rect(px_c - pw + 1, py_c - ph + 1, px_c + pw - 1, py_c + ph - 1, mos[3])
        c.hline(px_c - pw + 1, px_c + pw - 1, py_c - ph + 1, mid[6])
        c.px(px_c, py_c - 1, yel[5])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-oas-crn — 32x32px (2x2, Class C)
# 길잡이 돌무덤 케언 — Stacked sun-baked trail marker cairn wrapped in faded cloth.
# ---------------------------------------------------------------------------
def make_oas_crn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    cha = R["cha"]
    yel = R["yellow"]
    stn = R["stone"]
    ert = R["earth"]
    red = R["red"]
    aka = R["aka"]

    # Ground shadow & small scatter pebbles
    c.ellipse(15, 28, 11.5, 2.4, ink[1])
    c.rect(4, 27, 6, 28, ert[3])
    c.px(5, 27, yel[4])
    c.rect(24, 27, 26, 28, stn[3])

    # 6 balanced flat desert stone slabs stacked from bottom (wide) to top (capstone)
    # Each tuple: (cx, y_top, y_bot, half_w, warm_stone)
    slabs = [
        (15, 22, 28, 10, True),
        (15, 18, 23, 8, False),
        (14, 14, 19, 7, True),
        (15, 10, 15, 5, False),
        (15, 7, 11, 4, True),
        (15, 4, 7, 2, True),
    ]
    for cx_s, yt, yb, hw, is_warm in slabs:
        c.rect(cx_s - hw, yt, cx_s + hw, yb, ink[0])
        # Chamfer top corners by 1px for natural stone shape
        c.px(cx_s - hw, yt, None)
        c.px(cx_s + hw, yt, None)
        c.px(cx_s - hw + 1, yt, ink[0])
        c.px(cx_s + hw - 1, yt, ink[0])
        mid_y = yt + max(1, (yb - yt) // 2)
        # 3/4 Sunlit flat top face of stone slab
        top_hi = yel[5] if is_warm else stn[6]
        top_fill = cha[6] if is_warm else stn[4]
        front_fill = cha[4] if is_warm else stn[2]
        front_sh = cha[3] if is_warm else stn[1]
        c.rect(cx_s - hw + 1, yt + 1, cx_s + hw - 1, mid_y, top_fill)
        c.hline(cx_s - hw + 2, cx_s, yt + 1, top_hi)
        # Chiseled front vertical face
        if mid_y + 1 <= yb - 1:
            c.rect(cx_s - hw + 1, mid_y + 1, cx_s + hw - 1, yb - 1, front_fill)
            c.hline(cx_s, cx_s + hw - 1, yb - 1, front_sh)

    # Faded red-ochre nomad trail cloth tied around 3rd/4th stones & fluttering right in wind!
    c.rect(8, 13, 21, 16, ink[0])
    c.hline(9, 20, 14, red[5])
    c.hline(9, 20, 15, red[3])
    # Knot & two tattered fluttering cloth tails streaming right (x=20..29, y=13..20)
    c.rect(19, 13, 22, 17, red[4])
    c.px(20, 14, aka[6])
    # Upper tattered streamer
    c.line(22, 14, 28, 12, ink[0])
    c.line(22, 15, 29, 13, red[4])
    c.px(26, 13, aka[6])
    # Lower hanging streamer
    c.line(21, 16, 26, 19, ink[0])
    c.line(21, 17, 27, 20, red[3])
    c.px(24, 18, aka[5])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-oas-rck — 48x32px (3x2, Class C)
# 소금 껍질 황무지 바위 — Layered eroded sandstone boulder dusted with pale alkali salt.
# ---------------------------------------------------------------------------
def make_oas_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    cha = R["cha"]
    aka = R["aka"]
    ert = R["earth"]
    soil = R["soil"]
    wht = R["white"]
    crm = R["cream"]

    # Pale crusted salt-pan base ring & ground contact shadow (y=24..29)
    for y in range(23, 30):
        for x in range(3, 45):
            dx = (x - 24.0) / 20.5
            dy = (y - 26.5) / 3.2
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, crm[4] if (x + y) % 3 == 0 else (ert[4] if y < 27 else ink[1]))

    # Main wind-eroded stratified sandstone mesa boulder (left-center, x=5..33, y=5..27)
    strata = [
        # (x0, x1, y0, y1) stepped sedimentary ledges from bottom to top
        (5, 33, 21, 27),
        (6, 31, 16, 21),
        (8, 28, 11, 16),
        (10, 24, 6, 11),
    ]
    for idx_s, (x0, x1, y0, y1) in enumerate(strata):
        c.rect(x0, y0, x1, y1, ink[0])
        # Pale alkali salt crust dusting the 3/4 top ledge of each sandstone shelf!
        c.hline(x0 + 1, x1 - 1, y0 + 1, wht[5] if idx_s >= 2 else crm[5])
        c.hline(x0 + 2, x1 - 3, y0 + 2, crm[4] if idx_s % 2 == 0 else aka[6])
        # Warm eroded red-ochre sandstone front vertical strata below shelf
        for y in range(y0 + 3, y1):
            band_col = cha[5] if (y + idx_s) % 2 == 0 else aka[4]
            for x in range(x0 + 1, x1):
                if x > (x0 + x1) // 2 + 3:
                    col = cha[3] if y % 2 == 0 else soil[2]
                else:
                    col = band_col
                c.px(x, y, col)
        # Vertical erosion fissures carving the rock face
        fx = x0 + 5 + idx_s * 3
        if fx < x1 - 2:
            c.vline(fx, y0 + 2, y1 - 1, soil[1])
            c.vline(fx + 1, y0 + 2, y1 - 1, cha[6])

    # Secondary smaller salt-crusted boulder nestled on front-right (x=27..43, y=15..28)
    c.rect(27, 16, 43, 27, ink[0])
    c.rect(29, 14, 40, 17, ink[0])
    c.hline(30, 39, 15, wht[6])
    c.hline(28, 42, 17, crm[5])
    c.rect(28, 18, 42, 26, cha[4])
    c.rect(35, 19, 42, 26, cha[3])
    c.hline(28, 36, 21, aka[5])
    c.hline(28, 41, 25, crm[4])  # white alkali tide-line crust along bottom of rock!
    c.vline(34, 18, 25, soil[1])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-oas-rds — 32x32px (2x2, Class C)
# 마른 갈대·덤불 떨기 — Clump of dry ochre desert scrub grass and reeds.
# CRITICAL: Asymmetric spiky clustered stalks & notched scrub tufts (ZERO smooth ovals!).
# ---------------------------------------------------------------------------
def make_oas_rds() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    yel = R["yellow"]
    cha = R["cha"]
    crm = R["cream"]
    ert = R["earth"]
    soil = R["soil"]
    mid = R["midori"]

    # Irregular sandy root tussock & ground contact shadow (y=25..29)
    for x in range(6, 26):
        if (x * 5) % 4 != 0:
            c.px(x, 28, ink[1])
            c.px(x, 27, soil[1])
    c.hline(9, 22, 26, ert[2])
    c.hline(11, 20, 25, cha[4])

    # Back darker dry reed stalks & arching blades radiating asymmetrically
    back_blades = [
        (13, 25, 6, 14),
        (14, 25, 9, 8),
        (16, 25, 16, 5),
        (18, 25, 23, 9),
        (19, 25, 26, 16),
    ]
    for x0, y0, x1, y1 in back_blades:
        c.line(x0, y0, x1, y1, cha[3])
        c.px(x1, y1, cha[5])

    # Irregular notched lower desert scrub tuft at base (using non-oval jagged micro-clusters)
    scrub_cols = (ink[0], cha[3], mid[3], yel[3], yel[4])
    draw_scrub_tuft(c, 12, 23, scrub_cols, seed=1)
    draw_scrub_tuft(c, 19, 23, scrub_cols, seed=4)

    # Foreground crisp golden-ochre arching grass blades & 3 tall cattail/feather reed stalks!
    fg_blades = [
        (11, 26, 4, 19, yel[4]),
        (12, 26, 7, 12, cha[6]),
        (14, 26, 11, 5, yel[5]),   # left tall reed stalk
        (15, 26, 15, 13, mid[5]),  # hardy olive inner shoot
        (16, 26, 17, 3, yel[4]),   # center tallest reed stalk
        (17, 26, 19, 14, mid[4]),
        (18, 26, 22, 6, cha[6]),   # right tall reed stalk
        (20, 26, 26, 13, cha[5]),
        (21, 26, 28, 20, yel[3]),
    ]
    for x0, y0, x1, y1, col in fg_blades:
        c.line(x0, y0, x1, y1, col)
        # Drooping dry blade tip hook!
        tip_dx = -1 if x1 < 16 else 1
        c.px(x1 + tip_dx, y1 + 1, yel[5] if x1 < 18 else cha[6])

    # Fuzzy dry cattail pods & pale feather-seed plumes on the 3 tallest reed stalks!
    reed_heads = [(11, 6), (17, 4), (22, 7)]
    for hx, hy in reed_heads:
        # Dark brown cattail seed cylinder + fluffy pale cream seed tufts bursting out
        c.vline(hx, hy, hy + 3, cha[2])
        c.vline(hx - 1, hy + 1, hy + 3, cha[4])
        c.px(hx, hy - 1, crm[6])
        c.px(hx - 1, hy, crm[5])
        c.px(hx + 1, hy + 1, yel[5])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-oas-mud — 48x32px (3x2, Class D, decal=True)
# 갈라진 마른 진흙 바닥 — Flat polygonal sun-cracked dry mudflat decal.
# ---------------------------------------------------------------------------
def make_oas_mud() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yel = R["yellow"]
    cha = R["cha"]
    ert = R["earth"]
    soil = R["soil"]
    crm = R["cream"]

    # Voronoi cell centers for crisp polygonal sun-baked clay plates
    seeds = [
        (10, 9), (19, 7), (29, 8), (38, 10),
        (8, 17), (16, 15), (25, 16), (34, 15), (41, 18),
        (12, 24), (21, 23), (30, 24), (38, 24),
    ]

    for y in range(2, 30):
        for x in range(3, 45):
            # Organic non-rectangular mudflat footprint
            nx = (x - 24.0) / 20.5
            ny = (y - 16.0) / 13.5
            wob = 0.09 * math.sin(x * 0.6 + y * 0.5) + 0.07 * math.cos(x * 0.35 - y * 0.8)
            rad_d = nx * nx + ny * ny + wob
            if rad_d > 0.94:
                continue
            if rad_d > 0.82 and (x * 3 + y * 5) % 3 == 0:
                continue  # feathered sandy rim

            # Find nearest and second-nearest Voronoi polygon centers
            dists = sorted(
                ((math.hypot(x - sx, y - sy), idx, sx, sy) for idx, (sx, sy) in enumerate(seeds)),
                key=lambda t: t[0],
            )
            d1, idx1, sx1, sy1 = dists[0]
            d2 = dists[1][0]
            edge_gap = d2 - d1

            if edge_gap < 0.72 and rad_d < 0.82:
                # Deep dark polygonal mud desiccation crack!
                col = soil[0] if edge_gap < 0.38 else soil[1]
            elif edge_gap < 1.45 and rad_d < 0.80:
                # Upturned curled clay polygon rim (top-left lit crust vs shaded bottom-right lip!)
                is_lit_lip = (x >= sx1 and y >= sy1) is False and (x - sx1 + y - sy1) > 0
                if (x < sx1 or y < sy1):
                    col = soil[2]
                else:
                    col = crm[5] if idx1 % 3 == 0 else yel[4]
                # Specifically brighten top-left rim of each clay tile facing top-left sun:
                if (x - sx1) < 0 or (y - sy1) < 0:
                    col = yel[4] if (idx1 % 2 == 0) else crm[4]
                else:
                    col = ert[2]
            else:
                # Sun-baked flat alkali clay interior of each polygon plate
                tone = idx1 % 3
                if tone == 0:
                    col = yel[3]
                elif tone == 1:
                    col = ert[4]
                else:
                    col = cha[6]
                if (x * 7 + y * 11) % 9 == 0:
                    col = ert[3]
            c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-oas-spr", 4, 3, "Class A", make_oas_spr),
    ("wl-w03-oas-tre", 3, 4, "Class A", make_oas_tre),
    ("wl-w03-oas-rib", 4, 2, "Class B", make_oas_rib),
    ("wl-w03-oas-wml", 3, 4, "Class A", make_oas_wml),
    ("wl-w03-oas-trg", 3, 2, "Class B", make_oas_trg),
    ("wl-w03-oas-cac", 2, 3, "Class A", make_oas_cac),
    ("wl-w03-oas-crn", 2, 2, "Class C", make_oas_crn),
    ("wl-w03-oas-rck", 3, 2, "Class C", make_oas_rck),
    ("wl-w03-oas-rds", 2, 2, "Class C", make_oas_rds),
    ("wl-w03-oas-mud", 3, 2, "Class D (decal)", make_oas_mud),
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
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b03 Oasis, Dead Tree & Windmill (4x QA + 1x | wasteland-ruins.json)",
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

        short_id = item_id.replace("wl-w03-", "")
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
