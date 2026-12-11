#!/usr/bin/env python3
"""Strict 1-Pass 3/4 pixel-art generator for Cyberpunk City batch cp03_b07.

World: cyberpunk_city / Wave: cp03_slum_transit_vehicles / Batch: cp03_b07
Title: 메가시티 공원·인공 연못·디지털 광장 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + cyan/LED accents)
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

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            p = self.buf[y, x]
            return (int(p[0]), int(p[1]), int(p[2]), int(p[3]))
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, x1_or_y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        y0 = x1_or_y0
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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


# ---------------------------------------------------------------------------
# 1. cp-w03-prk-fnt (4x3 = 64x48, Class A)
# 네온 수중 조명 현대식 계단 분수대
# Geometric slate-and-glass urban fountain glowing cyan under cascading water sheets.
# ---------------------------------------------------------------------------
def make_prk_fnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow + cyan underwater light spill on plaza ground
    c.rect(5, 43, 58, 45, asp[0])
    c.hline(8, 55, 46, asp[1])
    c.hline(14, 49, 45, gls[1])
    c.hline(22, 41, 46, tea[0])

    # --- 1) Lower Architectural Stepped Slate Basin (x=3..60, y=19..44) ---
    c.rect(3, 19, 60, 43, kur[0])
    # Chamfered geometric corners
    for cx, cy in (
        (3, 19), (4, 19), (3, 20),
        (60, 19), (59, 19), (60, 20),
        (3, 43), (4, 43), (3, 42),
        (60, 43), (59, 43), (60, 42),
    ):
        c.px(cx, cy, None)

    # Top plane of outer slate coping rim (y=20..36)
    c.rect(4, 20, 59, 36, kaw[3])
    c.hline(5, 52, 20, ibu[5])      # top-left sunlit slate rim
    c.vline(4, 20, 35, ibu[5])
    c.hline(5, 58, 21, kaw[4])
    # Left & right broad coping decks (x=4..7 and x=56..59)
    c.rect(5, 21, 7, 35, kaw[4])
    c.rect(56, 21, 58, 35, kaw[2])
    # Slate masonry joint lines on coping
    for jx in (14, 26, 37, 49):
        c.vline(jx, 20, 22, kur[2])
        c.vline(jx, 35, 37, kur[2])
    c.hline(4, 7, 28, kur[2])
    c.hline(56, 59, 28, kur[2])

    # Recessed inner slate pool wall visible at back & sides (x=8..55, y=22..34)
    c.rect(8, 22, 55, 34, kur[1])
    c.hline(8, 55, 22, kur[0])
    c.hline(8, 55, 23, kaw[1])

    # Glowing cyan submerged LED pool water (x=8..55, y=24..34)
    c.rect(8, 24, 55, 34, gls[3])
    c.rect(9, 25, 54, 33, gls[4])
    # Underwater perimeter neon LED tube glow inside basin
    c.frame(9, 25, 54, 33, tea[4])
    c.hline(10, 53, 25, gls[5])
    c.hline(10, 53, 33, gls[6])
    # Deep corner water shading + glowing ripples
    for wx in (8, 9, 54, 55):
        c.vline(wx, 24, 27, gls[2])
    for rx, ry, rl in ((10, 28, 4), (11, 31, 5), (48, 28, 5), (47, 31, 5), (22, 32, 7), (35, 32, 7)):
        c.hline(rx, rx + rl - 1, ry, gls[6])
    c.px(12, 28, whi[6])
    c.px(50, 31, whi[6])

    # Front outer slate coping lip (y=35..37) + Front vertical slate wall (y=38..43)
    c.hline(4, 59, 35, ibu[5])
    c.hline(4, 59, 36, kaw[4])
    c.hline(4, 59, 37, kur[1])
    c.rect(4, 38, 59, 42, kaw[2])
    c.rect(50, 38, 59, 42, kur[2])  # right-side directional shade
    # Recessed horizontal cyan architectural LED channel in front slate wall (y=40)
    c.hline(8, 55, 39, kur[0])
    c.hline(8, 55, 40, gls[5])
    c.hline(14, 49, 40, gls[6])
    for lx in (18, 31, 44):
        c.px(lx, 40, whi[6])
    c.hline(5, 58, 42, kur[1])
    for jx in (14, 26, 37, 49):
        c.vline(jx, 38, 42, kur[1])

    # --- 2) Middle Stepped Slate-and-Glass Terrace (x=12..51, y=11..29) ---
    c.rect(12, 11, 51, 29, kur[0])
    c.px(12, 11, None)
    c.px(51, 11, None)

    # Top plane of middle terrace (x=13..50, y=12..20)
    c.rect(13, 12, 50, 20, kaw[4])
    c.hline(13, 46, 12, ibu[6])
    c.vline(13, 12, 20, ibu[5])
    # Flanking dark-slate vertical wing piers (x=13..16 and x=47..50, y=21..28)
    c.rect(13, 21, 16, 28, kaw[3])
    c.vline(13, 21, 28, kaw[4])
    c.vline(16, 21, 28, kur[1])
    c.rect(47, 21, 50, 28, kur[2])
    c.vline(47, 21, 28, kaw[2])
    # Small glowing cyan accent slots on wing piers
    c.hline(14, 15, 25, gls[5])
    c.hline(48, 49, 25, tea[4])

    # Middle water tray (x=16..47, y=14..20)
    c.rect(16, 14, 47, 20, kur[1])
    c.rect(17, 15, 46, 20, gls[4])
    c.hline(17, 46, 16, tea[4])
    c.hline(17, 46, 19, gls[5])

    # Backlit Cyan Glass Weir & Cascading Water Sheet (x=17..46, y=20..29)
    # Crisp chrome-glass spillover lip at y=20..21
    c.hline(17, 46, 20, cwh[5])
    c.hline(17, 46, 21, gls[6])
    # Vertical cascading sheet of luminous water falling into lower pool (y=22..29)
    c.rect(17, 22, 46, 29, gls[4])
    for wx in range(17, 47):
        mod = (wx - 17) % 5
        if mod == 0:
            c.vline(wx, 22, 28, gls[6])
            c.px(wx, 23, whi[6])
        elif mod == 1:
            c.vline(wx, 22, 28, gls[5])
        elif mod == 2:
            c.vline(wx, 22, 28, tea[4])
        elif mod == 3:
            c.vline(wx, 22, 28, gls[5])
            c.px(wx, 26, cwh[5])
        else:
            c.vline(wx, 22, 28, gls[3])
    # Frothy white waterfall splash line at base of middle cascade (y=29..30)
    c.hline(16, 47, 29, gls[6])
    for fx in range(17, 47, 2):
        c.px(fx, 29, whi[6])
        c.px(fx + 1, 30, gls[6])
    for fx in (19, 25, 31, 38, 44):
        c.px(fx, 30, whi[6])

    # --- 3) Upper Central Monolith Fountain Crown (x=21..42, y=3..16) ---
    c.rect(21, 4, 42, 16, kur[0])
    c.px(21, 4, None)
    c.px(42, 4, None)
    # Brushed steel & dark slate monolith top plane (y=5..9)
    c.rect(22, 5, 41, 9, kaw[4])
    c.hline(22, 38, 5, stl[6])
    c.vline(22, 5, 15, kaw[4])
    c.vline(41, 5, 15, kur[2])
    # Side slate cheeks of upper tier (x=22..24 and x=39..41, y=10..15)
    c.rect(22, 10, 24, 15, kaw[3])
    c.rect(39, 10, 41, 15, kur[2])

    # Upper glowing jet basin (x=25..38, y=6..9) + sculpted bubbling fountain jets (y=1..7)
    c.rect(25, 6, 38, 9, gls[5])
    c.hline(26, 37, 7, gls[6])
    # Three crisp low architectural bubbling water jets (x=27, 31..32, 36)
    # Center main plume
    c.rect(30, 1, 33, 6, gls[5])
    c.vline(31, 1, 6, whi[6])
    c.vline(32, 2, 6, gls[6])
    c.px(29, 3, gls[6])
    c.px(34, 3, gls[6])
    # Left & right flanking mini bubbling jets
    c.rect(26, 3, 28, 6, gls[5])
    c.vline(27, 3, 6, whi[6])
    c.rect(35, 3, 37, 6, gls[5])
    c.vline(36, 3, 6, whi[6])

    # Upper glass waterfall sheet spilling into middle terrace (x=25..38, y=10..16)
    c.hline(25, 38, 10, whi[6])
    c.rect(25, 11, 38, 15, gls[5])
    for wx in (26, 29, 32, 35, 37):
        c.vline(wx, 11, 15, gls[6])
        c.px(wx, 12, whi[6])
    for wx in (28, 34):
        c.vline(wx, 11, 15, tea[4])
    # Upper splash foam on middle water tray (y=15..16)
    c.hline(24, 39, 16, gls[6])
    for fx in (25, 28, 31, 33, 36, 38):
        c.px(fx, 16, whi[6])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w03-prk-tree (3x4 = 48x64, Class A)
# LED 테두리 플랜터 도시 가로수
# Clustered multi-lobed lush city maple tree planted in an illuminated concrete ring.
# (Natural organic clustered leaf lobes with dappled light/mid/shadow leaves, NEVER a flat oval)
# ---------------------------------------------------------------------------
def _draw_maple_lobe(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tier: str,
    seed: int,
    uplight: bool = False,
) -> None:
    """Paint one organic multi-tufted maple foliage bough with scalloped edges and dappled leaf clumps."""
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    tea = R["teal"]

    # Build organic irregular silhouette from 5 overlapping offset sub-tufts (never a smooth oval)
    sub_tufts = [
        (cx, cy, rx, ry),
        (cx - max(2, rx // 2), cy + 1, max(3, int(rx * 0.65)), max(3, int(ry * 0.72))),
        (cx + max(2, rx // 2), cy + 1, max(3, int(rx * 0.62)), max(3, int(ry * 0.70))),
        (cx - max(1, rx // 3), cy - max(2, ry // 2), max(3, int(rx * 0.58)), max(3, int(ry * 0.60))),
        (cx + max(1, rx // 4), cy - max(1, ry // 3), max(3, int(rx * 0.52)), max(3, int(ry * 0.58))),
    ]

    mask: set[tuple[int, int]] = set()
    x0 = max(1, cx - rx - 4)
    x1 = min(c.w - 2, cx + rx + 4)
    y0 = max(1, cy - ry - 4)
    y1 = min(c.h - 2, cy + ry + 4)

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            inside = False
            for tcx, tcy, trx, try_ in sub_tufts:
                dx = (x - tcx) / max(trx, 1.0)
                dy = (y - tcy) / max(try_, 1.0)
                # Scalloped maple leaf-tuft wobble along perimeter
                wobble = 0.12 * (((x * 7 + y * 13 + seed * 5) % 5) - 2) / 2.0
                if dx * dx + dy * dy <= 1.0 + wobble:
                    inside = True
                    break
            if inside:
                mask.add((x, y))

    if not mask:
        return

    # Palette tiers: back (deep shadow boughs), mid (rich volume), crown (sun-drenched upper-left lobes)
    if tier == "back":
        c_out, c_shd, c_mid, c_lit, c_hi = fol[0], fol[1], fol[2], fol[3], lwn[3]
    elif tier == "mid":
        c_out, c_shd, c_mid, c_lit, c_hi = fol[0], fol[1], fol[3], fol[4], fol[5]
    else:  # crown
        c_out, c_shd, c_mid, c_lit, c_hi = fol[0], fol[2], fol[4], fol[5], fol[6]

    for (x, y) in mask:
        is_border = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        # Normalized position inside lobe (-1..+1), top-left is (-,-)
        nx = (x - cx) / max(rx, 1.0)
        ny = (y - cy) / max(ry, 1.0)
        light_val = -0.55 * nx - 0.70 * ny

        # Clustered 2x2 / 3x2 leaf-clump pattern (dappled leaves, not flat bands or single-pixel noise)
        clump = ((x // 2) * 5 + (y // 2) * 7 + seed * 3) % 7
        micro = (x + y * 2 + seed) % 4
        dapple = 0.24 if clump in (0, 3) else (-0.22 if clump in (2, 5) else 0.04)
        if micro == 0:
            dapple += 0.10
        score = light_val + dapple

        if is_border:
            # Top-left leaf tips catch dark-green outline; bottom-right gets deep shadow crevice outline
            if ny < -0.35 and nx < 0.25 and tier != "back":
                col = fol[1] if tier == "mid" else fol[2]
            elif uplight and ny > 0.55 and ((x + seed) % 3 != 0):
                col = tea[1]  # faint cyan LED uplight grazing underside leaf tips
            else:
                col = c_out
        else:
            if uplight and ny > 0.48 and clump in (0, 3, 6):
                col = tea[2] if ny > 0.65 else grn[2]
            elif score > 0.52:
                col = c_hi if (tier == "crown" or micro in (0, 1)) else c_lit
            elif score > 0.14:
                col = c_lit
            elif score > -0.24:
                col = c_mid
            else:
                col = c_shd

        c.px(x, y, col)

    # Hand-stamp 3px maple leaf-star highlight clusters on sun-facing upper-left quadrant of the bough
    if tier in ("mid", "crown"):
        hx = cx - max(2, rx // 3)
        hy = cy - max(2, ry // 3)
        hi_col = fol[6] if tier == "crown" else fol[5]
        acc_col = grn[5] if tier == "crown" else lwn[4]
        for ox, oy, hc in ((0, 0, hi_col), (-1, 0, hi_col), (0, -1, hi_col), (1, 1, acc_col), (-2, 2, c_lit)):
            if (hx + ox, hy + oy) in mask and (hx + ox - 1, hy + oy) in mask:
                c.px(hx + ox, hy + oy, hc)


def make_prk_tree() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    con = R["concrete"]
    ibu = R["ibushi"]
    soi = R["soil"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Illuminated Concrete Planter Ring (x=7..40, y=45..61) ---
    c.ellipse(23.5, 58.5, 17.5, 4.2, asp[0])
    c.ellipse(23.5, 59.0, 15.5, 3.2, asp[1])
    c.hline(14, 33, 61, gls[1])  # cyan LED ground halo

    # Outer precast concrete cylinder body (x=8..39, y=45..60)
    # Build 3/4 cylindrical ring: top ellipse at cy=49.5, bottom ellipse at cy=56.5
    for dy in range(0, 8):
        c.ellipse(23.5, 49.5 + dy, 15.5, 4.5, kur[0])
    # Shaded front vertical curved concrete wall (y=50..59)
    for y in range(50, 60):
        for x in range(9, 39):
            if c.get(x, y)[3] == 255 and c.get(x, y + 1)[3] == 255:
                # Cylindrical horizontal shading from top-left light
                if x < 15:
                    col = con[4]
                elif x < 24:
                    col = con[3]
                elif x < 32:
                    col = con[2]
                else:
                    col = con[1]
                c.px(x, y, col)

    # Precast architectural vertical expansion joints on concrete ring
    for jx in (14, 23, 32):
        for jy in range(53, 60):
            if c.get(jx, jy)[3] == 255 and c.get(jx, jy + 1)[3] == 255:
                c.px(jx, jy, con[0])

    # Continuous recessed glowing cyan LED strip wrapping the concrete planter waist
    for x in range(10, 38):
        curve_y = 55 + int(round(2.2 * (1.0 - ((x - 23.5) / 15.0) ** 2)))
        if c.get(x, curve_y)[3] == 255:
            c.px(x, curve_y - 1, con[0])
            if 15 <= x <= 29:
                c.px(x, curve_y, whi[6] if x in (19, 24) else gls[6])
            elif 12 <= x <= 34:
                c.px(x, curve_y, gls[5])
            else:
                c.px(x, curve_y, tea[3])

    # Top concrete ring rim plane (cy=49.5, rx=15.5, ry=4.5)
    c.ellipse(23.5, 49.5, 14.6, 3.8, con[5])
    # Top-left bright concrete highlight arc along outer rim
    for x in range(10, 35):
        for y in range(45, 53):
            if c.get(x, y) == con[5] and (x < 26 and y < 51):
                c.px(x, y, con[6] if (x < 20 and y < 49) else ibu[6])

    # Inner dark soil bed + embedded inner cyan uplight ring around tree roots
    c.ellipse(23.5, 49.6, 10.8, 2.5, kur[0])
    c.ellipse(23.5, 49.7, 9.8, 2.0, soi[1])
    for sx, sy, sc in (
        (15, 50, gls[5]), (16, 50, gls[6]), (18, 51, tea[4]),
        (29, 51, tea[4]), (31, 50, gls[5]), (32, 50, tea[3]),
        (17, 49, fol[3]), (30, 49, fol[2]), (20, 51, soi[2]), (27, 51, soi[0]),
    ):
        c.px(sx, sy, sc)

    # --- 2) Organic Flared Maple Trunk, Buttress Roots & Forked Boughs (y=27..51) ---
    # Trunk outline & flared root base
    c.rect(20, 32, 27, 50, wod[0])
    c.rect(19, 45, 28, 50, wod[0])
    c.rect(18, 48, 29, 50, wod[0])
    c.px(17, 50, wod[0])
    c.px(30, 50, wod[0])

    # Bark shading (sunlit warm cedar-brown left ridge, mid bark grooves, deep right shadow + cyan root bounce)
    for y in range(32, 51):
        c.px(21, y, ced[4] if y < 44 else ced[3])
        c.px(22, y, wod[4] if (y % 4 != 0) else wod[2])
        c.px(23, y, wod[3])
        c.px(24, y, wod[2] if (y % 3 != 0) else wod[1])
        c.px(25, y, wod[1])
        c.px(26, y, wod[1] if y < 46 else tea[1])  # subtle cyan uplight reflection on lower trunk
    # Root flares into soil
    c.line(21, 45, 18, 50, ced[3])
    c.line(22, 46, 20, 51, wod[3])
    c.line(25, 46, 28, 50, wod[2])
    c.px(19, 50, tea[2])
    c.px(28, 50, tea[2])

    # Forking upper limbs reaching into the multi-lobed canopy (visible in canopy gaps!)
    for bx, by in ((19, 34), (17, 32), (15, 30), (14, 29)):
        c.rect(bx, by, bx + 2, by + 2, wod[0])
        c.px(bx + 1, by, ced[3])
        c.px(bx + 1, by + 1, wod[2])
    for bx, by in ((27, 35), (29, 33), (31, 31), (32, 30)):
        c.rect(bx, by, bx + 2, by + 2, wod[0])
        c.px(bx, by + 1, wod[2])
        c.px(bx + 1, by + 1, wod[1])

    # --- 3) Multi-Lobed Clustered Maple Canopy (x=2..45, y=2..38) ---
    # Layer A: Deep back & lower hanging boughs (with subtle cyan LED uplight on lowest undersides)
    _draw_maple_lobe(c, cx=11, cy=30, rx=7, ry=5, tier="back", seed=1, uplight=True)
    _draw_maple_lobe(c, cx=36, cy=31, rx=7, ry=5, tier="back", seed=2, uplight=True)
    _draw_maple_lobe(c, cx=24, cy=33, rx=6, ry=4, tier="back", seed=3, uplight=True)
    _draw_maple_lobe(c, cx=39, cy=21, rx=6, ry=6, tier="back", seed=4, uplight=False)

    # Re-expose small peek of forked branch bark at lower crotch so canopy breathes naturally
    c.px(19, 34, wod[2])
    c.px(20, 35, ced[3])
    c.px(27, 35, wod[1])

    # Layer B: Mid-crown wide spreading maple boughs (distinct left, center-right, upper-right clusters)
    _draw_maple_lobe(c, cx=9, cy=21, rx=7, ry=6, tier="mid", seed=5)
    _draw_maple_lobe(c, cx=34, cy=23, rx=8, ry=6, tier="mid", seed=6)
    _draw_maple_lobe(c, cx=21, cy=25, rx=8, ry=6, tier="mid", seed=7)
    _draw_maple_lobe(c, cx=31, cy=13, rx=8, ry=6, tier="mid", seed=8)

    # Layer C: Sun-catching foreground & upper-left crown lobes
    _draw_maple_lobe(c, cx=14, cy=14, rx=8, ry=6, tier="crown", seed=9)
    _draw_maple_lobe(c, cx=23, cy=8, rx=8, ry=5, tier="crown", seed=10)
    _draw_maple_lobe(c, cx=25, cy=18, rx=7, ry=5, tier="crown", seed=11)

    # Crisp inter-lobe shadow crevices so individual boughs read as 3D clustered masses, never a flat blob
    crevices = [
        (16, 22), (17, 23), (18, 23), (15, 27), (16, 28),
        (29, 21), (30, 22), (31, 22), (28, 27), (29, 28),
        (21, 13), (22, 14), (28, 15), (29, 16),
    ]
    for qx, qy in crevices:
        if c.get(qx, qy)[3] == 255:
            c.px(qx, qy, fol[1])
        if c.get(qx + 1, qy + 1)[3] == 255:
            c.px(qx + 1, qy + 1, fol[0])

    # Extra hand-placed bright young maple leaf tips along sunlit top-left crown silhouette
    for lx, ly, lc in (
        (18, 4, fol[6]), (19, 4, grn[5]), (22, 3, fol[6]),
        (9, 11, fol[6]), (10, 11, grn[5]), (6, 17, fol[5]),
        (21, 16, fol[6]), (22, 16, grn[5]),
    ):
        if c.get(lx, ly)[3] == 255:
            c.px(lx, ly, lc)

    return c


# ---------------------------------------------------------------------------
# 3. cp-w03-prk-holo (2x4 = 32x64, Class A)
# 광장 중앙 홀로그램 기념비 오벨리스크
# Brushed dark-steel obelisk projecting shifting luminous cyan geometric ribbons.
# ---------------------------------------------------------------------------
def _draw_holo_ribbon_segment(
    c: Canvas,
    pts: list[tuple[int, int]],
    thickness: int = 3,
    bright_top: bool = True,
) -> None:
    """Paint a crisp luminous cyan geometric holographic ribbon segment with binary alpha."""
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]

    # Outer dark-cyan containment rim so hologram pops cleanly on any map tile
    for (x, y) in pts:
        for dy in range(-1, thickness + 1):
            c.px(x, y + dy, gls[1])
        c.px(x - 1, y, gls[1])
        c.px(x + 1, y + thickness - 1, gls[1])

    # Luminous holographic body with scanline/lattice shimmer
    for idx, (x, y) in enumerate(pts):
        for dy in range(thickness):
            if dy == 0 and bright_top:
                col = whi[6] if (idx % 4 == 1) else gls[6]
            elif dy == thickness - 1:
                col = tea[4] if (idx % 2 == 0) else gls[4]
            else:
                col = gls[5] if ((x + y) % 2 == 0) else tea[5]
            c.px(x, y + dy, col)


def make_prk_holo() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow + cyan holographic floor spill
    c.rect(4, 59, 27, 61, asp[0])
    c.hline(6, 25, 62, asp[1])
    c.hline(8, 23, 61, gls[1])

    # --- 1) Back-Half of Orbiting Holographic Ribbons (behind obelisk shaft!) ---
    back_upper = [(x, 15 + (x - 4) // 3) for x in range(4, 28)]
    _draw_holo_ribbon_segment(c, back_upper, thickness=2, bright_top=False)
    back_lower = [(x, 38 - (x - 4) // 3) for x in range(4, 28)]
    _draw_holo_ribbon_segment(c, back_lower, thickness=2, bright_top=False)

    # --- 2) Stepped Dark-Granite & Brushed-Steel Plaza Pedestal (x=4..27, y=47..60) ---
    # Lower monument plinth (x=4..27, y=52..60)
    c.rect(4, 52, 27, 60, kur[0])
    c.px(4, 52, None)
    c.px(27, 52, None)
    # 3/4 top bevel of lower plinth (y=53..55)
    c.rect(5, 53, 26, 55, kaw[4])
    c.hline(5, 22, 53, ibu[5])
    c.vline(5, 53, 59, kaw[4])
    # Front face of plinth (y=56..59)
    c.rect(5, 56, 26, 59, kaw[2])
    c.rect(19, 56, 26, 59, kur[2])
    # Recessed glowing cyan commemorative strip on front pedestal
    c.rect(9, 57, 22, 58, kur[0])
    c.hline(10, 21, 57, gls[6])
    c.px(12, 57, whi[6])
    c.px(19, 57, whi[6])

    # Upper Holographic Emitter Collar (x=7..24, y=47..53)
    c.rect(7, 47, 24, 53, kur[0])
    c.rect(8, 48, 23, 50, stl[4])
    c.hline(8, 20, 48, ibu[6])
    # Upward cyan projector lenses around the obelisk base
    for lx in (9, 10, 21, 22):
        c.px(lx, 49, gls[6])
    c.px(9, 49, whi[6])
    c.px(22, 49, whi[6])
    c.rect(8, 51, 23, 52, kur[2])
    c.hline(9, 22, 51, stl[2])

    # --- 3) Brushed Dark-Steel Tapered Obelisk Shaft & 3/4 Pyramidion Apex (x=10..21, y=7..48) ---
    # Main shaft (tapers subtly from x=10..21 below y=26 to x=11..20 above y=26)
    for y in range(11, 49):
        xl = 10 if y >= 24 else 11
        xr = 21 if y >= 24 else 20
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            if x in (15, 16):
                # Central recessed glowing cyan energy core channel
                c.px(x, y, whi[6] if (x == 15 and y % 5 == 0) else (gls[6] if x == 15 else tea[4]))
            elif x < 15:
                # Left sunlit brushed dark-steel face
                col = stl[4] if x == xl + 1 else kaw[3]
                if y % 8 == 0:
                    col = kur[1]  # machined horizontal panel seam
                c.px(x, y, col)
            else:
                # Right shaded brushed dark-steel face (3/4 thickness)
                col = kur[2] if x == 17 else kur[1]
                if y % 8 == 0:
                    col = kur[0]
                c.px(x, y, col)

    # 3/4 Beveled Pyramidion Apex Cap (y=6..10)
    apex_rows = [
        (6, 15, 16),
        (7, 14, 17),
        (8, 13, 18),
        (9, 12, 19),
        (10, 11, 20),
    ]
    for ay, ax0, ax1 in apex_rows:
        c.px(ax0, ay, kur[0])
        c.px(ax1, ay, kur[0])
        for ax in range(ax0 + 1, ax1):
            if ax <= 15:
                c.px(ax, ay, stl[5] if ax == ax0 + 1 else kaw[4])
            else:
                c.px(ax, ay, kaw[2])
    c.px(15, 8, gls[6])
    c.px(15, 9, whi[6])

    # --- 4) Front-Crossing Shifting Luminous Cyan Geometric Ribbons & Floating Holo-Crown ---
    # Floating holographic diamond/prism emblem hovering at apex (x=11..20, y=1..6)
    c.rect(14, 1, 17, 5, gls[1])
    c.rect(12, 2, 19, 4, gls[1])
    c.hline(13, 18, 3, gls[6])
    c.vline(15, 1, 5, whi[6])
    c.vline(16, 1, 5, tea[5])
    # Orbiting mini halo nodes flanking apex
    for nx, ny in ((8, 4), (9, 3), (22, 3), (23, 4)):
        c.rect(nx, ny, nx + 1, ny + 1, gls[1])
        c.px(nx, ny, gls[6])
    c.px(9, 3, whi[6])

    # Ribbon 1 (upper sweeping diagonal chevron ribbon wrapping front-left to front-right, y=16..24)
    rib1 = [(x, 22 - (x - 3) // 3) for x in range(3, 29)]
    _draw_holo_ribbon_segment(c, rib1, thickness=3, bright_top=True)

    # Ribbon 2 (mid counter-sweeping geometric ribbon crossing front-left to lower-right, y=26..35)
    rib2 = [(x, 26 + (x - 2) // 3) for x in range(2, 30)]
    _draw_holo_ribbon_segment(c, rib2, thickness=3, bright_top=True)

    # Ribbon 3 (lower tight angular data band near emitter base, y=38..44)
    rib3 = [(x, 43 - (x - 5) // 4) for x in range(5, 27)]
    _draw_holo_ribbon_segment(c, rib3, thickness=2, bright_top=True)

    # Floating crisp geometric holographic wireframe nodes/sparkles around the ribbons
    for gx, gy, gc in (
        (3, 14, gls[6]), (4, 14, whi[6]),
        (27, 21, gls[6]), (28, 21, tea[5]),
        (3, 33, tea[5]), (4, 33, gls[6]),
        (26, 12, gls[5]), (6, 41, whi[6]),
    ):
        c.rect(gx - 1, gy - 1, gx + 1, gy + 1, gls[1])
        c.px(gx, gy, gc)

    return c


# ---------------------------------------------------------------------------
# 4. cp-w03-prk-bnch (3x2 = 48x32, Class A)
# 목재·메탈 곡선형 스마트 공원 벤치
# Modern slatted timber-and-steel park bench with built-in glowing USB charging port.
# ---------------------------------------------------------------------------
def make_prk_bnch() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stl = R["steel"]
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath bench legs & seat overhang
    c.rect(4, 26, 43, 28, asp[0])
    c.hline(6, 41, 29, asp[1])
    c.hline(19, 28, 28, gls[1])  # subtle cyan glow under smart USB console

    # --- 1) Back-Support Dark-Steel Spine Uprights (x=8..10, 22..25, 37..39) ---
    for sx in (8, 23, 38):
        c.rect(sx, 5, sx + 1, 25, kur[0])

    # --- 2) Gently Curved Ergonomic Slatted Timber Backrest (x=5..42, y=5..14) ---
    # Slight architectural bow in 3/4 perspective: center is 1px higher (arched curve) than outer wings
    for x in range(5, 43):
        arch = 0 if 13 <= x <= 34 else 1
        y_top = 5 + arch
        # Outline top & bottom of backrest assembly
        c.px(x, y_top, wod[0])
        c.px(x, y_top + 8, wod[0])

        # Slat 1 (top warm cedar slat, 2px tall)
        c.px(x, y_top + 1, ced[6] if x < 28 else ced[5])
        c.px(x, y_top + 2, ced[4] if x < 34 else ced[3])
        # Gap 1
        c.px(x, y_top + 3, kur[1] if x in (8, 9, 23, 24, 38, 39) else wod[1])
        # Slat 2 (mid cedar slat, 2px tall)
        c.px(x, y_top + 4, ced[5] if x < 26 else ced[4])
        c.px(x, y_top + 5, flw[4] if x < 34 else ced[3])
        # Gap 2
        c.px(x, y_top + 6, kur[1] if x in (8, 9, 23, 24, 38, 39) else wod[1])
        # Slat 3 (lower backrest slat, 1px)
        c.px(x, y_top + 7, ced[4] if x < 30 else ced[2])

        # Wood grain knots & dark-steel bolt studs along spine lines
        if x in (9, 24, 38):
            c.px(x, y_top + 2, stl[4])
            c.px(x, y_top + 5, stl[3])
        elif (x * 7) % 11 == 0:
            c.px(x, y_top + 2, flw[3])
            c.px(x, y_top + 4, ced[3])

    # Left & right vertical backrest end caps
    c.vline(5, 6, 14, wod[0])
    c.vline(42, 6, 14, wod[0])

    # --- 3) 3/4 Horizontal Slatted Timber Seat Deck (x=5..42, y=14..21) ---
    c.rect(5, 14, 42, 21, wod[0])
    for x in range(6, 42):
        # Slight front curve matching backrest
        c.px(x, 15, ced[5] if x < 30 else ced[4])   # rear seat slat
        c.px(x, 16, wod[1])                         # slat groove
        c.px(x, 17, ced[6] if x < 24 else ced[5])   # middle sunlit seat slat
        c.px(x, 18, flw[4] if x < 32 else ced[3])
        c.px(x, 19, wod[1])                         # slat groove
        c.px(x, 20, ced[4] if x < 30 else ced[3])   # front bullnose timber lip
        c.px(x, 21, wod[2])                         # front timber thickness

    # --- 4) Built-In Central Smart USB Charging Console (x=20..27, y=14..23) ---
    c.rect(20, 14, 27, 23, kur[0])
    # Brushed steel top console plate flush/slightly raised on seat center (y=15..19)
    c.rect(21, 15, 26, 19, stl[4])
    c.hline(21, 25, 15, ibu[6])  # top-left chrome highlight
    # Wireless smart-pad ring on top deck (x=22..25, y=16..18)
    c.rect(22, 16, 25, 18, kur[2])
    c.hline(23, 24, 17, tea[4])
    # Front slanted smart panel with dual glowing cyan USB-C ports (y=20..22)
    c.rect(21, 20, 26, 22, kur[2])
    c.px(22, 21, whi[6])         # USB port 1 (active glowing cyan-white)
    c.px(23, 21, gls[6])
    c.px(25, 21, gls[6])         # USB port 2 (glowing cyan)
    c.px(24, 21, kur[0])         # divider between ports

    # --- 5) Under-Seat Steel Apron, LED Guide Strip & Curved Metal Armrests/Legs ---
    # Under-seat dark-steel beam (x=7..40, y=22..23) with recessed smart-park cyan LED strip
    c.rect(7, 22, 40, 23, kur[1])
    c.hline(10, 19, 22, gls[5])
    c.hline(28, 37, 22, gls[5])
    c.px(14, 22, gls[6])
    c.px(33, 22, gls[6])

    # Center steel support leg (x=22..25, y=23..27)
    c.rect(22, 23, 25, 27, kur[0])
    c.vline(23, 23, 26, stl[3])
    c.vline(24, 23, 26, kur[2])

    # Left Curved Brushed-Steel Armrest & Grounded Leg (x=3..8, y=11..27)
    c.rect(3, 12, 7, 27, kur[0])
    c.px(3, 12, None)
    # Curved top armrest sweep (y=11..14)
    c.hline(4, 7, 11, kur[0])
    c.hline(4, 7, 12, stl[6])
    c.hline(4, 6, 13, stl[4])
    # Vertical curved front leg & footplate (x=4..6, y=14..27)
    c.vline(4, 14, 26, stl[4])
    c.vline(5, 14, 26, kaw[3])
    c.vline(6, 14, 26, kur[2])
    c.rect(3, 26, 8, 27, kur[0])
    c.hline(4, 7, 26, stl[3])

    # Right Curved Brushed-Steel Armrest & Grounded Leg (x=40..44, y=11..27)
    c.rect(40, 12, 44, 27, kur[0])
    c.px(44, 12, None)
    c.hline(40, 43, 11, kur[0])
    c.hline(40, 43, 12, stl[5])
    c.hline(41, 43, 13, kaw[3])
    c.vline(41, 14, 26, stl[3])
    c.vline(42, 14, 26, kur[2])
    c.vline(43, 14, 26, kur[1])
    c.rect(39, 26, 44, 27, kur[0])
    c.hline(40, 43, 26, stl[2])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w03-prk-perg (4x3 = 64x48, Class A)
# 태양광 유리 지붕 미니 공원 파고라
# Sleek dark-steel urban shade canopy with tinted solar glass roof slats.
# ---------------------------------------------------------------------------
def make_prk_perg() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stl = R["steel"]
    con = R["concrete"]
    gls = R["glass"]
    nav = R["navy"]
    blu = R["blue"]
    tea = R["teal"]
    grn = R["green"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # --- 1) Slatted Canopy Floor Shadow & Back Structural Columns (3/4 Depth) ---
    # Dappled slatted shade band on ground between back posts (y=35) and front posts (y=44)
    c.rect(8, 35, 55, 37, asp[0])
    for sy in (39, 41, 43):
        c.hline(6, 57, sy, asp[1])
    c.rect(3, 43, 11, 45, asp[0])
    c.rect(52, 43, 60, 45, asp[0])

    # Back-Left Column (x=9..12, y=19..36) & Back-Right Column (x=51..54, y=19..36)
    for bx in (9, 51):
        c.rect(bx, 19, bx + 3, 36, kur[0])
        c.vline(bx + 1, 20, 34, kaw[3] if bx == 9 else kur[2])
        c.vline(bx + 2, 20, 34, kur[2] if bx == 9 else kur[1])
        # Concrete anchor foot
        c.rect(bx - 1, 34, bx + 4, 36, kur[0])
        c.hline(bx, bx + 3, 35, con[3])

    # Rear horizontal tie-beam visible under upper roof edge (x=12..51, y=20..21)
    c.hline(12, 51, 20, kur[0])
    c.hline(12, 51, 21, kur[1])

    # --- 2) Foreground Dark-Steel I-Beam Columns & Solar Inverter Pod (y=19..44) ---
    # Front-Left Column (x=4..8, y=19..44)
    c.rect(4, 19, 8, 44, kur[0])
    c.vline(5, 20, 41, stl[4])
    c.vline(6, 20, 41, kaw[3])
    c.vline(7, 20, 41, kur[2])
    # Integrated vertical cyan solar-charge gauge LED on front-left post (y=25..33)
    c.vline(6, 25, 33, kur[0])
    c.vline(6, 26, 32, gls[5])
    c.px(6, 26, whi[6])
    c.px(6, 27, gls[6])
    # Bolted granite/steel base shoe (x=3..9, y=41..44)
    c.rect(3, 41, 9, 44, kur[0])
    c.hline(4, 8, 42, ibu[5])
    c.hline(4, 8, 43, stl[3])

    # Compact Solar Micro-Inverter & Park Wi-Fi Pod mounted on inner left column (x=8..12, y=26..33)
    c.rect(8, 26, 12, 33, kur[0])
    c.rect(9, 27, 11, 32, stl[3])
    c.hline(9, 11, 27, ibu[5])
    c.px(10, 29, grn[5])  # active green grid-feed LED
    c.px(10, 31, gls[6])  # cyan telemetry LED

    # Front-Right Column (x=55..59, y=19..44)
    c.rect(55, 19, 59, 44, kur[0])
    c.vline(56, 20, 41, kaw[3])
    c.vline(57, 20, 41, kur[2])
    c.vline(58, 20, 41, kur[1])
    # Integrated vertical cyan solar-charge gauge LED on front-right post
    c.vline(57, 25, 33, kur[0])
    c.vline(57, 26, 32, tea[4])
    c.px(57, 26, gls[6])
    # Base shoe
    c.rect(54, 41, 60, 44, kur[0])
    c.hline(55, 59, 42, stl[4])
    c.hline(55, 59, 43, kur[2])

    # --- 3) 3/4 Cantilevered Dark-Steel Roof Frame & Tinted Solar Glass Slats (x=2..61, y=3..20) ---
    c.rect(2, 3, 61, 20, kur[0])
    for cx, cy in ((2, 3), (61, 3), (2, 20), (61, 20)):
        c.px(cx, cy, None)

    # Top structural steel perimeter rim (y=4..16)
    c.hline(3, 60, 4, ibu[6])       # bright top-left steel edge
    c.vline(3, 4, 16, ibu[5])
    c.vline(4, 5, 16, kaw[4])
    c.vline(59, 5, 16, kur[2])
    c.vline(60, 4, 16, kur[1])
    # Central steel spine rafter dividing left and right solar arrays (x=31..32, y=4..16)
    c.vline(31, 4, 16, stl[4])
    c.vline(32, 4, 16, kur[2])

    # Tinted Photovoltaic Solar Glass Louver Slats (4 horizontal louvered glass rows across left & right bays!)
    # Rows at y=(5..6), y=(8..9), y=(11..12), y=(14..15), separated by 1px louver shade gaps at y=7, 10, 13
    bay_ranges = [(5, 30), (33, 58)]
    slat_rows = [(5, 6), (8, 9), (11, 12), (14, 15)]

    for bx0, bx1 in bay_ranges:
        # 1px dark louver gaps between solar glass slats
        for gy in (7, 10, 13):
            c.hline(bx0, bx1, gy, kur[0])
            # Intermediate steel sub-purlins crossing the slats at 1/3 and 2/3 width
            p1 = bx0 + 8
            p2 = bx0 + 17
            c.px(p1, gy, kur[2])
            c.px(p2, gy, kur[2])

        for r_idx, (sy0, sy1) in enumerate(slat_rows):
            for x in range(bx0, bx1 + 1):
                # Sub-purlin dividers every 9px forming crisp solar cell modules
                if (x - bx0) in (8, 17):
                    c.px(x, sy0, stl[4])
                    c.px(x, sy1, kaw[2])
                    continue

                # Diagonal top-left sky & sunlight reflection streak across tinted blue-teal photovoltaic glass
                diag = x + sy0 * 2
                if diag % 13 in (3, 4):
                    top_c = gls[6] if diag % 13 == 3 else gls[5]
                    bot_c = gls[4]
                elif diag % 13 == 5:
                    top_c = cwh[5] if (bx0 == 5 and r_idx < 2) else gls[4]
                    bot_c = blu[2]
                else:
                    # Deep photovoltaic solar wafer tint with subtle silver micro-grid
                    top_c = gls[2] if ((x - bx0) % 3 != 0) else blu[2]
                    bot_c = nav[1] if ((x - bx0) % 3 != 0) else gls[1]
                c.px(x, sy0, top_c)
                c.px(x, sy1, bot_c)

    # Top-left bright specular glint on front-left solar glass corner
    c.px(7, 5, whi[6])
    c.px(8, 5, gls[6])
    c.px(10, 8, whi[6])

    # Front Horizontal Dark-Steel Fascia Girder & Integrated Park Downlight Strip (y=16..20)
    c.hline(3, 60, 16, stl[5])      # sharp front roof bevel highlight
    c.hline(3, 60, 17, kaw[3])
    c.hline(3, 60, 18, kur[2])
    # Recessed linear cyan-white LED park downlight along underside of front girder (y=19)
    c.hline(3, 60, 19, kur[1])
    for lx0, lx1 in ((9, 28), (35, 54)):
        c.hline(lx0, lx1, 19, gls[5])
        c.hline(lx0 + 4, lx1 - 4, 19, gls[6])
    c.px(18, 19, whi[6])
    c.px(44, 19, whi[6])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w03-prk-bike (4x2 = 64x32, Class A)
# 공유 전기 자전거 도킹 스테이션
# Row of four illuminated smart-docking e-bikes in matching cyan-and-black frames.
# ---------------------------------------------------------------------------
def _draw_docked_ebike(c: Canvas, bx: int, status_green: bool = False) -> None:
    """Draw one 3/4 angled cyan-and-black shared e-bike locked into its illuminated smart-dock bollard."""
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # 1) Illuminated Smart-Docking Bollard (x=bx..bx+3, y=5..22, behind/left of front wheel)
    c.rect(bx, 6, bx + 3, 22, kur[0])
    c.px(bx, 6, None)
    # Slanted NFC smart-reader head (y=6..10)
    c.hline(bx + 1, bx + 2, 6, ibu[5])
    led_hi = grn[5] if status_green else gls[6]
    led_mid = grn[3] if status_green else tea[4]
    c.px(bx + 1, 7, whi[6])
    c.px(bx + 2, 7, led_hi)
    c.hline(bx + 1, bx + 2, 8, led_mid)
    # Dark brushed-steel bollard post & front wheel electromagnetic clamp (y=9..21)
    c.vline(bx + 1, 9, 21, stl[3])
    c.vline(bx + 2, 9, 21, kur[2])
    c.rect(bx + 2, 15, bx + 4, 17, kur[1])  # wheel lock jaw

    # 2) Front Wheel (3/4 foreshortened tire at x=bx+2..bx+6, y=13..22)
    c.rect(bx + 2, 14, bx + 6, 21, kur[0])
    c.px(bx + 2, 14, None)
    c.px(bx + 6, 14, None)
    c.px(bx + 2, 21, None)
    c.px(bx + 6, 21, None)
    # Inner wheel hub & cyan rim accent
    c.rect(bx + 3, 16, bx + 5, 19, asp[2])
    c.px(bx + 4, 17, stl[5])
    c.px(bx + 4, 15, gls[5])

    # 3) Rear Wheel + Matching Cyan Aero Mudguard (x=bx+7..bx+12, y=16..25)
    c.rect(bx + 7, 17, bx + 12, 25, kur[0])
    c.px(bx + 7, 17, None)
    c.px(bx + 12, 17, None)
    c.px(bx + 7, 25, None)
    c.px(bx + 12, 25, None)
    # Cyan curved rear fender over top of rear tire (y=16..18)
    c.hline(bx + 8, bx + 11, 16, gls[6])
    c.px(bx + 12, 17, tea[4])
    c.px(bx + 12, 18, red[4])  # tiny crimson LED tail reflector!
    # Rear hub motor core
    c.rect(bx + 8, 19, bx + 10, 23, asp[2])
    c.rect(bx + 9, 20, bx + 10, 22, stl[4])
    c.px(bx + 9, 21, whi[5])

    # 4) Hydroformed Cyan-and-Black E-Bike Frame, Battery Pack, Fork, Saddle & Handlebars
    # Front fork & headtube (x=bx+4..bx+5, y=9..16)
    c.vline(bx + 4, 9, 16, kur[1])
    c.vline(bx + 5, 10, 15, gls[6])

    # Handlebars with black grips & glowing cyan center smart-meter (x=bx+2..bx+7, y=7..9)
    c.hline(bx + 2, bx + 7, 8, kur[0])
    c.px(bx + 2, 8, kur[2])
    c.px(bx + 7, 8, kur[2])
    c.px(bx + 4, 7, whi[6])   # handlebar LED headlight / display
    c.px(bx + 5, 8, gls[6])

    # Thick diagonal hydroformed CYAN down-tube + matte-BLACK removable battery pack
    # Spans from headtube (bx+5, 11) down to bottom-bracket crank motor (bx+8, 20)
    c.line(bx + 5, 11, bx + 8, 19, gls[6])
    c.line(bx + 5, 12, bx + 8, 20, gls[5])
    c.line(bx + 6, 12, bx + 8, 18, kur[1])  # integrated black lithium battery top-mount!
    c.px(bx + 6, 11, whi[6])                # crisp top-left frame specular highlight

    # Seat-tube, step-through rear stay & black mid-drive motor housing (bx+7..bx+10)
    c.rect(bx + 7, 19, bx + 9, 21, kur[1])  # mid-drive motor casing
    c.px(bx + 8, 20, stl[4])                # crank hub
    c.vline(bx + 9, 13, 19, gls[5])         # cyan seat-tube
    c.vline(bx + 8, 13, 18, tea[3])

    # Black ergonomic saddle on seatpost (x=bx+8..bx+11, y=11..12)
    c.hline(bx + 8, bx + 11, 11, kur[0])
    c.hline(bx + 8, bx + 10, 12, kur[1])
    c.px(bx + 9, 11, stl[3])


def make_prk_bike() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stl = R["steel"]
    pav = R["pavement"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(2, 27, 61, 29, asp[0])
    c.hline(4, 59, 30, asp[1])

    # --- 1) Low Beveled Dark-Steel & Concrete Smart-Docking Base Rail (x=2..61, y=21..28) ---
    c.rect(2, 21, 61, 28, kur[0])
    c.px(2, 21, None)
    c.px(61, 21, None)
    # 3/4 Top deck of docking platform (y=22..25)
    c.rect(3, 22, 60, 25, pav[2])
    c.hline(3, 56, 22, stl[4])
    # Recessed wheel-guide channels & glowing cyan dock status strips on front curb (y=26..27)
    c.rect(3, 26, 60, 27, kur[2])
    for slot_x in (6, 20, 34, 48):
        # Dark wheel slot groove on deck
        c.rect(slot_x + 2, 23, slot_x + 11, 25, kur[1])
        # Front curb glowing cyan dock LED bar
        c.hline(slot_x + 1, slot_x + 9, 26, gls[5])
        c.hline(slot_x + 3, slot_x + 7, 26, gls[6])
        c.px(slot_x + 5, 26, whi[6])

    # Power/data conduit cap on far-left end of docking rail (x=3..5, y=18..25)
    c.rect(3, 19, 5, 25, kur[0])
    c.px(4, 20, ibu[5])
    c.px(4, 21, tea[4])

    # --- 2) Four Matching Cyan-and-Black Smart-Docking E-Bikes (x=6, 20, 34, 48) ---
    for idx, slot_x in enumerate((6, 20, 34, 48)):
        _draw_docked_ebike(c, slot_x, status_green=(idx == 2))

    return c


# ---------------------------------------------------------------------------
# 7. cp-w03-prk-flow (3x2 = 48x32, Class B)
# 인공 조명 아래 원형 도시 화단
# Low illuminated granite planter overflowing with bright crimson and white city blooms.
# ---------------------------------------------------------------------------
def _draw_bloom_cluster(c: Canvas, cx: int, cy: int, kind: str) -> None:
    """Stamp a crisp 3-5px multi-petal crimson or white flower head with shaded petals & stamen."""
    red = R["red"]
    map_ = R["maple"]
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]

    if kind == "crimson":
        # Rich 4-tone crimson petals + golden-warm center
        c.px(cx, cy - 1, red[4])
        c.px(cx - 1, cy, red[5])
        c.px(cx, cy, yel[5])
        c.px(cx + 1, cy, red[3])
        c.px(cx, cy + 1, map_[3])
        c.px(cx - 1, cy - 1, red[4])
        c.px(cx + 1, cy + 1, map_[2])
    elif kind == "crimson_sm":
        c.px(cx, cy, red[5])
        c.px(cx - 1, cy, red[4])
        c.px(cx, cy + 1, map_[3])
        c.px(cx + 1, cy, red[3])
    elif kind == "white":
        # Crisp bright white petals + cool shadow petal + warm yellow stamen
        c.px(cx, cy - 1, whi[6])
        c.px(cx - 1, cy, whi[6])
        c.px(cx, cy, yel[4])
        c.px(cx + 1, cy, whi[4])
        c.px(cx, cy + 1, cwh[3])
        c.px(cx - 1, cy + 1, whi[5])
    else:  # white_sm
        c.px(cx, cy, whi[6])
        c.px(cx - 1, cy, whi[5])
        c.px(cx, cy + 1, cwh[3])
        c.px(cx + 1, cy, yel[5])


def make_prk_flow() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    con = R["concrete"]
    sto = R["stone"]
    ibu = R["ibushi"]
    soi = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow + soft LED under-glow
    c.ellipse(23.5, 26.5, 20.0, 3.8, asp[0])
    c.ellipse(23.5, 27.2, 17.5, 2.8, asp[1])
    c.hline(14, 33, 28, gls[1])

    # --- 1) Low Illuminated Circular/Elliptical Dressed-Granite Planter (x=4..43, y=12..27) ---
    for dy in range(0, 8):
        c.ellipse(23.5, 17.5 + dy, 19.5, 5.5, kur[0])

    # Front vertical curved granite block wall (y=18..26)
    for y in range(18, 27):
        for x in range(5, 43):
            if c.get(x, y)[3] == 255 and c.get(x, y + 1)[3] == 255:
                if x < 14:
                    col = con[4]
                elif x < 24:
                    col = sto[4]
                elif x < 34:
                    col = con[2]
                else:
                    col = sto[1]
                # Subtle granite speckle
                if (x * 5 + y * 3) % 7 == 0 and x < 34:
                    col = ibu[5] if x < 18 else con[1]
                c.px(x, y, col)

    # Dressed granite masonry block joints on curved wall
    for jx in (11, 19, 28, 36):
        for jy in range(21, 27):
            if c.get(jx, jy)[3] == 255 and c.get(jx, jy + 1)[3] == 255:
                c.px(jx, jy, sto[0])

    # Continuous recessed glowing architectural LED strip wrapping the curved granite planter
    for x in range(7, 41):
        ly = 22 + int(round(2.6 * (1.0 - ((x - 23.5) / 19.0) ** 2)))
        if c.get(x, ly)[3] == 255:
            c.px(x, ly - 1, kur[1])
            if 15 <= x <= 32:
                c.px(x, ly, whi[6] if x in (18, 24, 29) else gls[6])
            elif 10 <= x <= 37:
                c.px(x, ly, gls[5])
            else:
                c.px(x, ly, tea[3])

    # Top granite coping rim (cy=17.5, rx=18.5, ry=4.8)
    c.ellipse(23.5, 17.5, 18.5, 4.8, con[5])
    for x in range(5, 42):
        for y in range(12, 22):
            if c.get(x, y) == con[5] and x < 26 and y < 19:
                c.px(x, y, con[6] if x < 18 else ibu[6])

    # Dark rich garden soil basin inside rim
    c.ellipse(23.5, 17.2, 15.6, 3.6, soi[0])
    c.ellipse(23.5, 17.2, 14.8, 3.1, soi[1])

    # --- 2) Lush Overflowing Garden Foliage Bed + Trailing Rim Leaves (x=5..42, y=4..22) ---
    # Domed mound built from overlapping organic leaf tufts (rich deep foliage shadows + sunlit top-left)
    mound_lobes = [
        (13, 15, 7.5, 4.5),
        (34, 15, 7.5, 4.5),
        (24, 16, 11.0, 4.8),
        (17, 11, 8.0, 5.0),
        (30, 11, 8.0, 5.0),
        (23, 9, 8.5, 5.2),
    ]
    fol_mask: set[tuple[int, int]] = set()
    for y in range(3, 22):
        for x in range(5, 43):
            for mcx, mcy, mrx, mry in mound_lobes:
                dx = (x - mcx) / mrx
                dy = (y - mcy) / mry
                wob = 0.14 * (((x * 11 + y * 7) % 5) - 2) / 2.0
                if dx * dx + dy * dy <= 1.0 + wob:
                    fol_mask.add((x, y))
                    break

    # Add 3 trailing leaf cascades spilling organically over the front granite coping rim!
    for tx0, ty0 in ((11, 19), (22, 20), (33, 19)):
        for dx, dy in ((0, 0), (1, 0), (2, 0), (1, 1), (0, 1), (2, 1), (1, 2)):
            fol_mask.add((tx0 + dx, ty0 + dy))

    for (x, y) in fol_mask:
        border = (
            (x - 1, y) not in fol_mask
            or (x + 1, y) not in fol_mask
            or (x, y - 1) not in fol_mask
            or (x, y + 1) not in fol_mask
        )
        clump = ((x // 2) * 3 + (y // 2) * 5) % 6
        if border:
            c.px(x, y, fol[1] if (y < 11 and x < 28) else fol[0])
        else:
            light = -0.04 * (x - 23) - 0.09 * (y - 12) + (0.22 if clump in (0, 3) else -0.15)
            if light > 0.35:
                c.px(x, y, fol[5] if (x + y) % 2 == 0 else lwn[5])
            elif light > 0.05:
                c.px(x, y, fol[4])
            elif light > -0.22:
                c.px(x, y, fol[3])
            else:
                c.px(x, y, fol[1] if clump == 2 else fol[2])

    # Tiny built-in warm/cyan inner rim micro-spotlights peeking at front soil edge
    for sx, sy in ((9, 17), (38, 17)):
        c.px(sx, sy, cwh[5])
        c.px(sx, sy - 1, gls[6])

    # --- 3) Abundant Drifts of Bright Crimson & Crisp White City Blooms ---
    # Arranged in natural sweeping botanical clusters across the domed foliage mound
    blooms = [
        # Upper-left & crown crimson drift
        (16, 8, "crimson"), (20, 7, "crimson"), (13, 11, "crimson_sm"),
        (24, 9, "crimson"), (19, 12, "crimson_sm"),
        # Upper-right & mid-left crisp white drift
        (28, 8, "white"), (32, 10, "white"), (25, 6, "white_sm"),
        (10, 14, "white"), (14, 15, "white_sm"),
        # Front-center & lower-right mixed crimson + white showcase blooms
        (22, 14, "crimson"), (26, 13, "white"), (30, 15, "crimson"),
        (35, 13, "crimson_sm"), (37, 15, "white_sm"),
        (17, 16, "crimson"), (24, 17, "white"), (29, 17, "crimson_sm"),
        # Trailing rim accent buds
        (12, 19, "crimson_sm"), (34, 19, "white_sm"),
    ]
    for bx, by, bkind in blooms:
        _draw_bloom_cluster(c, bx, by, bkind)

    return c


# ---------------------------------------------------------------------------
# 8. cp-w03-prk-info (2x3 = 32x48, Class A)
# 광장 미세먼지·날씨 전광판 기둥
# Tall sleek display totem showing glowing teal air-quality icons and city time.
# ---------------------------------------------------------------------------
def make_prk_info() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stl = R["steel"]
    nav = R["navy"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    yel = R["yellow"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow + teal screen floor bounce
    c.rect(5, 43, 26, 45, asp[0])
    c.hline(7, 24, 46, asp[1])
    c.hline(9, 21, 45, tea[0])

    # --- 1) Heavy Bolted 3/4 Base Plinth (x=6..25, y=38..44) ---
    c.rect(6, 38, 25, 44, kur[0])
    c.px(6, 38, None)
    c.px(25, 38, None)
    # 3/4 Top bevel of plinth (y=39..40)
    c.hline(7, 24, 39, ibu[5])
    c.hline(7, 24, 40, kaw[3])
    # Front base skirt (y=41..43) + right shaded cheek
    c.rect(7, 41, 21, 43, kur[2])
    c.rect(22, 40, 24, 43, kur[1])
    # Recessed glowing teal air-status strip along front plinth (y=42)
    c.hline(9, 19, 42, tea[4])
    c.hline(11, 17, 42, tea[5])
    c.px(14, 42, whi[6])

    # --- 2) Rooftop Micro-Anemometer & Particulate Air-Sensor Dome (x=12..19, y=1..4) ---
    c.rect(12, 1, 19, 4, kur[0])
    c.px(12, 1, None)
    c.px(19, 1, None)
    c.hline(13, 18, 2, stl[5])
    c.hline(13, 18, 3, tea[5])  # glowing teal 360-degree air intake sensor ring
    c.px(14, 3, whi[6])

    # --- 3) Tall Sleek 3/4 Brushed Dark-Steel Totem Monolith (x=7..24, y=4..39) ---
    c.rect(7, 4, 24, 39, kur[0])
    c.px(7, 4, None)
    c.px(24, 4, None)

    # 3/4 Visible Top Roof Cap (x=8..23, y=5..6)
    c.hline(8, 22, 5, ibu[6])
    c.hline(8, 23, 6, kaw[4])

    # Front metal chassis bezel (x=8..20, y=7..38) + 3/4 Right Side Thickness Cheek (x=21..23, y=6..38)
    c.rect(8, 7, 20, 38, kaw[3])
    c.vline(8, 7, 38, stl[4])       # crisp left vertical highlight edge
    c.vline(21, 6, 38, kur[0])      # front/side corner seam
    c.rect(22, 6, 23, 38, kur[2])   # 3/4 shaded right side plane
    c.vline(23, 7, 38, kur[1])
    # Side vertical cyan edge-accent strip & air sampling vents on 3/4 side cheek
    c.vline(22, 10, 30, tea[3])
    for vy in (12, 18, 24):
        c.px(22, vy, gls[5])

    # --- 4) High-Contrast Glowing OLED Totem Screen (x=9..19, y=8..32) ---
    c.rect(9, 8, 19, 32, nav[0])
    c.frame(9, 8, 19, 32, gls[1])

    # [Section A] City Time Header (y=9..14): crisp pixel micro-clock "20:48"
    c.hline(10, 18, 14, gls[2])  # thin divider line
    # Digit '2' (x=10..11, y=10..12)
    c.hline(10, 11, 10, whi[6])
    c.px(11, 11, gls[6])
    c.hline(10, 11, 12, whi[6])
    # Digit '0' (x=12..13) — keep 1px gap or compact 2px micro-font:
    # Let's place 4 clean 1-2px micro-glyphs with colon at x=14!
    # Clear y=10..13 inside screen first for razor-sharp readable clock:
    c.rect(10, 9, 18, 13, nav[0])
    # '2' at x=10..11, y=9..12
    c.hline(10, 11, 9, whi[6])
    c.px(11, 10, whi[6])
    c.px(10, 11, gls[6])
    c.hline(10, 11, 12, whi[6])
    # '0' at x=13, y=9..12
    c.vline(13, 9, 12, gls[6])
    c.px(13, 9, whi[6])
    # ':' colon at x=14 (subtle teal pulse dots at y=10, 12) -> shift right digits to x=16, 18!
    c.px(15, 10, tea[5])
    c.px(15, 12, tea[5])
    # '4' at x=16..17 -> compact '4' & '5'
    c.vline(16, 9, 11, gls[6])
    c.vline(18, 9, 12, whi[6])
    c.px(17, 11, whi[6])

    # [Section B] Weather Widget (y=15..22): Warm Sun + Crisp Cloud + Temp Bar
    # Golden sun peeking at upper-left (x=11..13, y=16..18)
    c.rect(11, 16, 13, 18, yel[4])
    c.px(12, 17, yel[5])
    c.px(10, 17, yel[3])
    c.px(12, 15, yel[3])
    # Glowing white-cyan cloud icon overlapping lower-right of sun (x=12..17, y=17..20)
    c.rect(13, 18, 17, 20, gls[5])
    c.rect(12, 19, 17, 20, cwh[5])
    c.hline(14, 16, 18, whi[6])
    # Subtle breeze / humidity lines at y=21
    c.hline(11, 14, 21, tea[4])
    c.hline(16, 18, 21, gls[4])
    c.hline(10, 18, 22, gls[2])  # section divider

    # [Section C] Glowing Teal Air-Quality Index (AQI / PM2.5) Leaf & Ring Gauge (y=23..31)
    # Glowing teal circular AQI gauge ring on left (x=10..14, y=24..28)
    c.rect(10, 24, 14, 28, tea[4])
    c.px(10, 24, nav[0])
    c.px(14, 24, nav[0])
    c.px(10, 28, nav[0])
    c.px(14, 28, nav[0])
    c.rect(11, 25, 13, 27, nav[0])
    # Bright teal/green clean-air leaf spark inside ring
    c.px(12, 26, grn[5])
    c.px(13, 25, whi[6])
    c.px(11, 24, tea[5])
    # Right-side PM2.5 / O2 segmented telemetry bars (x=16..18, y=24..28)
    c.hline(16, 18, 24, whi[6])
    c.hline(16, 18, 26, tea[5])
    c.hline(16, 17, 28, grn[4])
    # Bottom AQI status bar ("CLEAN" glowing teal-green bar at y=30)
    c.hline(10, 18, 30, tea[5])
    c.hline(11, 15, 30, grn[5])

    # --- 5) Lower Brushed-Steel Air-Sampling Grille & NFC Info Tap (x=9..19, y=33..37) ---
    c.rect(9, 33, 19, 37, stl[2])
    for gy in (34, 36):
        c.hline(10, 15, gy, kur[0])
    # Glowing cyan pedestrian tap/audio button on lower right
    c.rect(17, 34, 18, 36, kur[0])
    c.px(17, 35, gls[6])
    c.px(18, 35, tea[4])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w03-prk-drink (2x2 = 32x32, Class A)
# 스테인리스 공공 음수대·반려봇 급수
# Minimalist chrome drinking fountain with glowing cyan filtration ring.
# ---------------------------------------------------------------------------
def make_prk_drink() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 27, 28, 29, asp[0])
    c.hline(6, 26, 30, asp[1])

    # --- 1) Flush Stainless-Steel Floor Plate & Drain Grille (x=5..27, y=23..28) ---
    c.rect(5, 23, 27, 28, kur[0])
    c.px(5, 23, None)
    c.px(27, 23, None)
    c.rect(6, 24, 26, 26, stl[4])
    c.hline(6, 22, 24, ibu[6])
    c.hline(6, 26, 27, stl[2])
    # Recessed floor drain slots in center-right of plate
    for dx in (18, 20):
        c.px(dx, 26, kur[1])

    # --- 2) Main Minimalist Brushed-Chrome Cylindrical Pedestal (x=6..18, y=4..26) ---
    c.rect(6, 5, 18, 26, kur[0])
    c.px(6, 5, None)
    c.px(18, 5, None)

    # Vertical cylindrical chrome shading on main column (x=7..17, y=13..25)
    for y in range(13, 26):
        c.px(7, y, stl[4])
        c.px(8, y, stl[5])
        c.px(9, y, cwh[5])      # bright polished chrome specular reflection band
        c.px(10, y, stl[6])
        c.px(11, y, stl[4])
        c.px(12, y, stl[3])
        c.px(13, y, kaw[3])
        c.px(14, y, kaw[2])
        c.px(15, y, stl[2])
        c.px(16, y, stl[1])
        c.px(17, y, kur[2])

    # Recessed UV-Cyan Water Filtration Window & Touchless Sensor on Front Shaft (x=10..14, y=15..20)
    c.rect(10, 15, 14, 20, kur[1])
    c.rect(11, 16, 13, 19, gls[2])
    c.vline(12, 16, 19, gls[6])  # glowing cyan UV filter core tube
    c.px(12, 17, whi[6])
    c.px(11, 18, tea[4])

    # --- 3) 360-Degree Glowing Cyan Filtration Collar Ring (x=6..18, y=11..12) ---
    c.hline(6, 18, 10, kur[1])
    c.hline(7, 17, 11, gls[6])
    c.px(8, 11, whi[6])
    c.px(9, 11, whi[6])
    c.px(16, 11, tea[4])
    c.px(17, 11, gls[3])
    c.hline(7, 17, 12, tea[4])
    c.hline(8, 13, 12, gls[5])

    # --- 4) 3/4 Concave Chrome Top Drinking Basin & Sparkling Arched Water Jet (y=3..10) ---
    # Outer polished chrome rim
    c.rect(7, 5, 17, 9, cwh[5])
    c.hline(8, 16, 4, kur[0])
    c.hline(8, 15, 5, whi[6])
    # Concave inner stainless basin (x=8..16, y=6..8)
    c.rect(8, 6, 16, 8, stl[3])
    c.hline(9, 15, 7, kaw[3])
    c.px(13, 7, kur[1])          # central basin drain hole
    c.hline(7, 17, 9, stl[5])    # front chrome basin lip

    # Chrome bubbler nozzle on left rim (x=8..9, y=3..6) + sparkling arched water stream!
    c.rect(8, 4, 9, 6, kur[1])
    c.px(8, 4, whi[6])
    # Arched water jet curving from nozzle (9,3) into drain (13,6)
    c.px(10, 3, whi[6])
    c.px(11, 3, gls[6])
    c.px(12, 4, whi[6])
    c.px(13, 5, gls[6])
    c.px(13, 6, gls[5])

    # --- 5) Side Cantilevered Low Companion-Bot / Pet Hydration Bowl (x=17..27, y=17..25) ---
    # Connecting stainless bracket arm at x=17..19, y=20..23
    c.rect(17, 18, 27, 25, kur[0])
    c.px(27, 18, None)
    c.px(27, 25, None)
    # 3/4 Low round chrome bowl rim (x=18..26, y=18..21)
    c.rect(18, 18, 26, 21, stl[5])
    c.hline(19, 25, 18, whi[6])
    # Shimmering filtered cyan water inside pet/companion-bot dish (x=19..25, y=19..20)
    c.rect(19, 19, 25, 20, gls[5])
    c.hline(20, 23, 19, gls[6])
    c.px(21, 19, whi[6])
    # Mini cyan LED ring & chrome skirt on lower pet bowl (y=22..24)
    c.hline(18, 26, 22, gls[5])
    c.px(20, 22, whi[6])
    c.px(25, 22, tea[3])
    c.hline(18, 26, 23, stl[4])
    c.hline(18, 25, 24, kaw[2])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w03-prk-path (3x2 = 48x32, Class C, decal)
# 발광 LED 라인 박힌 광장 보도블록(바닥)
# Walkable clean grey plaza paving slabs inlaid with thin glowing cyan light strips.
# (Flat walkable ground decal: NO vertical front wall, NO drop shadow, stepped slab edges)
# ---------------------------------------------------------------------------
def make_prk_path() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    pav = R["pavement"]
    con = R["concrete"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]

    # Architectural interlocking plaza slab cluster with stepped outer perimeter
    # (blends cleanly onto walkable plaza ground tiles with zero vertical extrusion)
    slabs = [
        # Top row of interlocking precision-cut granite slabs
        (3, 2, 15, 9, pav[4]),
        (17, 1, 30, 9, pav[5]),
        (32, 2, 44, 9, pav[4]),
        # Middle staggered course
        (1, 11, 11, 20, pav[5]),
        (13, 11, 25, 20, ibu[5]),
        (27, 11, 36, 20, pav[4]),
        (38, 11, 46, 20, pav[5]),
        # Bottom course
        (4, 22, 16, 29, pav[4]),
        (18, 22, 31, 30, pav[5]),
        (33, 22, 44, 29, ibu[5]),
    ]

    # 1) Paint mortar bed under slab cluster so joints connect seamlessly without holes
    c.rect(4, 2, 43, 29, pav[1])
    c.rect(1, 11, 46, 20, pav[1])
    c.rect(17, 1, 30, 30, pav[1])

    # 2) Paint individual clean grey granite paving slabs with 1px top-left stone bevel & fine grain
    for (x0, y0, x1, y1, base_col) in slabs:
        # 1px flush dark stone border around slab
        c.frame(x0, y0, x1, y1, pav[1])
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, base_col)
        # Subtle 1px top-left inner chamfer sheen (flat walkable stone bevel)
        c.hline(x0 + 1, x1 - 2, y0 + 1, con[5] if base_col == pav[4] else ibu[6])
        c.vline(x0 + 1, y0 + 1, y1 - 2, con[5] if base_col == pav[4] else ibu[6])
        # Subtle bottom-right slab edge tone
        c.hline(x0 + 2, x1 - 1, y1 - 1, pav[3])
        # Fine minimalist granite mineral speckles (clean urban plaza slabs, never noisy)
        for sy in range(y0 + 2, y1 - 1):
            for sx in range(x0 + 2, x1 - 1):
                h = (sx * 13 + sy * 19) % 23
                if h == 0:
                    c.px(sx, sy, pav[3])
                elif h == 7:
                    c.px(sx, sy, con[5])

    # 3) Inlaid Flush Glowing Cyan LED Light Strips recessed into the precision slab channels
    # Two horizontal guide channels at y=10 and y=21 + stepped circuit cross-links at x=16 (upper), x=26 (mid), x=17/32 (lower)
    # First lay 1px brushed dark-metal flush channel housing around LED strips
    c.hline(2, 45, 10, kur[2])
    c.hline(3, 44, 21, kur[2])

    # Upper glowing cyan LED strip (y=10, x=4..43)
    for x in range(4, 44):
        col = gls[6] if (10 <= x <= 37) else gls[5]
        if x in (12, 26, 35):
            col = whi[6]
        c.px(x, 10, col)
    # Soft 1px cyan diffuser glint kissing adjacent stone bevel
    for x in range(8, 40, 3):
        c.px(x, 9, gls[3])

    # Lower glowing cyan LED strip (y=21, x=5..42)
    for x in range(5, 43):
        col = gls[6] if (11 <= x <= 36) else tea[4]
        if x in (16, 26, 32):
            col = whi[6]
        c.px(x, 21, col)
    for x in range(9, 39, 3):
        c.px(x, 20, tea[2])

    # Vertical inlaid cyan circuit cross-strips along selected slab joints
    # Upper-left cross-link (x=16, y=3..10)
    c.vline(16, 3, 9, gls[5])
    c.vline(16, 5, 9, gls[6])
    # Center-mid cross-link connecting upper & lower LED lines (x=26, y=10..21)
    c.vline(26, 10, 21, gls[6])
    c.px(26, 15, whi[6])
    # Lower-right cross-link (x=32, y=21..28)
    c.vline(32, 21, 28, tea[4])
    c.vline(32, 22, 26, gls[5])

    # Flush geometric node markers at circuit intersections ((16,10), (26,10), (26,21), (32,21))
    for nx, ny in ((16, 10), (26, 10), (26, 21), (32, 21)):
        c.rect(nx - 1, ny - 1, nx + 1, ny + 1, tea[3])
        c.px(nx - 1, ny, gls[6])
        c.px(nx + 1, ny, gls[6])
        c.px(nx, ny - 1, gls[6])
        c.px(nx, ny + 1, gls[6])
        c.px(nx, ny, whi[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w03-prk-fnt", 4, 3, "Class A", make_prk_fnt),
    ("cp-w03-prk-tree", 3, 4, "Class A", make_prk_tree),
    ("cp-w03-prk-holo", 2, 4, "Class A", make_prk_holo),
    ("cp-w03-prk-bnch", 3, 2, "Class A", make_prk_bnch),
    ("cp-w03-prk-perg", 4, 3, "Class A", make_prk_perg),
    ("cp-w03-prk-bike", 4, 2, "Class A", make_prk_bike),
    ("cp-w03-prk-flow", 3, 2, "Class B", make_prk_flow),
    ("cp-w03-prk-info", 2, 3, "Class A", make_prk_info),
    ("cp-w03-prk-drink", 2, 2, "Class A", make_prk_drink),
    ("cp-w03-prk-path", 3, 2, "Class C (decal)", make_prk_path),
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
    cell_w, cell_h = 310, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Cyberpunk City cp03_slum_transit_vehicles - Batch cp03_b07 Megacity Park, Pond & Digital Plaza (4x QA + 1x | fable-city.json)",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 28, 44, 255), outline=(64, 66, 96, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 42, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 52, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 70, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 70, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 96, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 42, 62, 255), outline=(92, 98, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 196, 255))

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
