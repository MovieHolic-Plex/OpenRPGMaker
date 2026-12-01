#!/usr/bin/env python3
"""Carbon Medium 1-Pass Worker A02 — `sengoku-edo` Architecture & Terrains (18 pieces).

Authors:
- Part A: 6 toroidal-seamless 4x4 (64x64px) low-contrast ground terrains (`place="ground"`,
  passing `--max-oklab-dl 20.0 --max-adj-dl 3.2`)
- Part B: 6 Sengoku/Edo signature 3/4 top-down buildings (`kawara` sloped roofs, `shachihoko`,
  `chidori`/`karahafu` gables, `shikkui` white plaster, `ishigaki` stone bases, south entrances)
- Part C: 6 fortification, bridge, shrine & street structures/props
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parents[2]
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


def _h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic periodic-safe integer hash."""
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    v = ((v >> 13) ^ v) * 1274126177
    return (v ^ (v >> 16)) & 0xFFFF


# ==============================================================================
# SHARED SENGOKU / EDO ARCHITECTURAL HELPERS
# ==============================================================================


def draw_kawara_slope(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    flare: int = 3,
    seed: int = 11,
    ridge: bool = True,
    ramp: str = "kawara",
) -> None:
    """Draw a rich 3/4 sloped Japanese kawara roof tier with interlocking tiles, ridge & nokigawara eaves."""
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / max(1, h - 1)
        # Concave Japanese roof curve flaring outward toward the eaves
        dx = int(round(flare * (t ** 1.35)))
        lx = x0 - dx
        rx = x1 + dx
        ry = (y - y0) % 4
        row_i = (y - y0) // 4

        for x in range(lx, rx):
            if x == lx or x == rx - 1:
                # Curved verge / bargeboard tile edge (`keraba`)
                cv.px(x, y, c(ramp, 1))
                continue
            if x == lx + 1:
                cv.px(x, y, c(ramp, 5))
                continue
            if x == rx - 2:
                cv.px(x, y, c(ramp, 2))
                continue

            # Vertical interlocking sangawara / hongawara ribs every 4px
            col_mod = (x - lx) % 4
            col_id = (x - lx) // 4
            hv = _h2(col_id, row_i, seed) % 13
            shade_shift = 1 if hv == 0 else (-1 if hv == 1 else 0)
            # Subtle top-to-bottom light falloff across slope
            base_mid = 4 if t < 0.42 else 3

            if y == y1 - 1:
                # Dark under-eave shadow lip
                cv.px(x, y, c(ramp, 0))
            elif y == y1 - 2:
                # Round nokigawara eave end-caps catching light
                cv.px(x, y, c(ramp, 6 if col_mod in (1, 2) else 2))
            elif y == y1 - 3:
                cv.px(x, y, c(ramp, 4 if col_mod in (1, 2) else 1))
            else:
                if col_mod == 0:
                    # Deep vertical channel between rounded tile rolls
                    idx = max(1, 2 + (0 if ry < 3 else -1))
                elif col_mod == 1:
                    # Sunlit left roll crest
                    idx = min(6, base_mid + 1 + shade_shift + (1 if ry == 0 else 0))
                elif col_mod == 2:
                    # Mid tile body
                    idx = max(2, min(6, base_mid + shade_shift - (1 if ry == 3 else 0)))
                else:
                    # Right roll shadow
                    idx = max(1, base_mid - 1 - (1 if ry == 3 else 0))
                cv.px(x, y, c(ramp, idx))

    if ridge and y1 - y0 >= 6:
        # Stacked ornamental main ridge (`mune` / `noshi-gawara`)
        rx0, rx1 = x0 - 1, x1 + 1
        cv.hline(rx0, rx1, y0, c(ramp, 1))
        cv.hline(rx0, rx1, y0 + 1, c(ramp, 6))
        cv.hline(rx0, rx1, y0 + 2, c(ramp, 4))
        cv.hline(rx0, rx1, y0 + 3, c(ramp, 1))
        for x in range(rx0 + 2, rx1 - 2, 4):
            cv.px(x, y0 + 1, c(ramp, 7))
            cv.px(x + 1, y0 + 2, c(ramp, 2))


def draw_shachihoko(cv: Canvas, x: int, y_base: int, facing_right: bool = True) -> None:
    """Draw a golden castle shachihoko (tiger-headed carp finial) rising from ridge end."""
    d = 1 if facing_right else -1
    # Dark outline silhouette + gleaming gold scales
    pts_dark = [
        (0, 0), (d, 0), (-d, 0),
        (0, -1), (-d, -1), (d, -1),
        (0, -2), (-d, -2),
        (-d, -3), (0, -3),
        (-d, -4), (0, -4),
        (0, -5), (d, -5),
    ]
    for dx, dy in pts_dark:
        cv.px(x + dx, y_base + dy, c("yellow", 1))
    # Bright gold body & upturned tail fin
    cv.px(x, y_base, c("yellow", 3))
    cv.px(x + d, y_base, c("yellow", 4))
    cv.px(x, y_base - 1, c("yellow", 4))
    cv.px(x - d, y_base - 1, c("yellow", 3))
    cv.px(x, y_base - 2, c("yellow", 5))
    cv.px(x - d, y_base - 2, c("yellow", 4))
    cv.px(x - d, y_base - 3, c("yellow", 5))
    cv.px(x, y_base - 4, c("yellow", 5))
    cv.px(x + d, y_base - 5, c("yellow", 4))


def draw_onigawara(cv: Canvas, x: int, y_base: int) -> None:
    """Draw grey-silver horned onigawara ridge-end tile."""
    cv.rect(x - 1, y_base - 3, x + 2, y_base + 1, c("kawara", 1))
    cv.rect(x - 1, y_base - 2, x + 2, y_base, c("kawara", 5))
    cv.px(x, y_base - 3, c("kawara", 7))
    cv.px(x, y_base - 1, c("kawara", 2))


def draw_chidori_gable(
    cv: Canvas,
    cx: int,
    y_peak: int,
    half_w: int,
    h: int,
    *,
    gold_pendant: bool = True,
) -> None:
    """Draw a triangular Sengoku `chidori-hafu` dormer gable with bargeboards & white plaster tympanum."""
    for dy in range(h):
        span = int(round((dy / max(1, h - 1)) * half_w))
        y = y_peak + dy
        lx, rx = cx - span, cx + span
        # Outer kawara roof trim
        cv.px(lx - 1, y, c("kawara", 0))
        cv.px(rx + 1, y, c("kawara", 0))
        cv.px(lx, y, c("kawara", 6))
        cv.px(rx, y, c("kawara", 4))
        if span >= 2:
            cv.px(lx + 1, y, c("darkwood", 1))
            cv.px(rx - 1, y, c("darkwood", 1))
        if span >= 3:
            # Crisp white shikkui gable infill
            cv.hline(lx + 2, rx - 1, y, c("white", 5 if dy < h - 2 else 3))
    # Dark bargeboard base shadow
    cv.hline(cx - half_w, cx + half_w + 1, y_peak + h, c("darkwood", 1))
    # Ornamental `gegyo` pendant under apex
    if h >= 5:
        cv.px(cx, y_peak + 2, c("yellow", 4) if gold_pendant else c("white", 6))
        cv.px(cx, y_peak + 3, c("yellow", 3) if gold_pendant else c("kawara", 6))
        if h >= 7:
            cv.rect(cx - 1, y_peak + h - 3, cx + 2, y_peak + h - 1, c("darkwood", 2))


def draw_ishigaki(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    batter: int = 4,
    seed: int = 31,
) -> None:
    """Draw battered Sengoku polygonal castle stone wall (`ishigaki`) with sunlit facets & crevices."""
    h = max(1, y1 - y0)
    # Course heights varying slightly (4-5px) for cyclopean stone masonry
    courses: list[tuple[int, int]] = []
    cy = y0
    ci = 0
    while cy < y1:
        ch = 4 if (ci % 2 == 0) else 5
        if cy + ch > y1:
            ch = y1 - cy
        courses.append((cy, ch))
        cy += ch
        ci += 1

    for r_idx, (ry0, rh) in enumerate(courses):
        t_top = (ry0 - y0) / max(1, h)
        t_bot = (ry0 + rh - y0) / max(1, h)
        # Concave fan slope (`ougi-no-koubai`)
        off_top = int(round(batter * (1.0 - (t_top ** 0.85))))
        off_bot = int(round(batter * (1.0 - (t_bot ** 0.85))))
        lx = x0 + off_top
        rx = x1 - off_top

        # Partition row into irregular stone blocks (6..11px wide)
        bx = lx
        b_idx = 0
        while bx < rx:
            bw = 6 + (_h2(b_idx, r_idx, seed) % 6)
            if bx + bw > rx - 3:
                bw = rx - bx
            tone_base = 3 + (_h2(b_idx + 7, r_idx, seed + 3) % 3)  # stone 3..5
            use_flag = (_h2(b_idx, r_idx + 11, seed + 5) % 4) == 0
            ramp = "flagstone" if use_flag else "stone"
            if use_flag:
                tone_base = min(4, tone_base)

            for dy in range(rh):
                y = ry0 + dy
                # Interpolate batter per scanline
                scan_off = int(round(off_top + (off_bot - off_top) * (dy / max(1, rh - 1))))
                slx = x0 + scan_off
                srx = x1 - scan_off
                for x in range(max(slx, bx), min(srx, bx + bw)):
                    if x == slx:
                        # Left battered corner quoin (`sangi-zumi` sunlit edge)
                        cv.px(x, y, c("stone", 1))
                    elif x == slx + 1:
                        cv.px(x, y, c("stone", 6 if dy < rh - 1 else 2))
                    elif x == srx - 1:
                        cv.px(x, y, c("stone", 0))
                    elif x == srx - 2:
                        cv.px(x, y, c("stone", 2))
                    elif dy == rh - 1 or x == bx + bw - 1:
                        # Polygonal mortar crevice
                        cv.px(x, y, c("stone", 1))
                    elif dy == 0 and x < bx + bw - 2:
                        # Top-left sunlit stone bevel
                        cv.px(x, y, c(ramp, min(len(("4" * 6)) if use_flag else 6, tone_base + 1)))
                    elif x == bx and dy > 0:
                        cv.px(x, y, c(ramp, min(5 if use_flag else 6, tone_base + 1)))
                    else:
                        cv.px(x, y, c(ramp, tone_base))
            # Diagonal polygonal corner nick for natural `uchikomi-hagi` stone look
            if bw >= 7 and rh >= 4 and bx + bw < rx - 2:
                cv.px(bx + bw - 2, ry0 + rh - 2, c("stone", 1))
            bx += bw
            b_idx += 1

    # Subtle moss tufts nestled in lower mortar joints
    for mx in range(x0 + 6, x1 - 6, 17):
        my = y1 - 5 - ((mx * 3) % max(2, h // 2))
        if y0 + 2 < my < y1 - 2:
            cv.px(mx, my, c("moss", 2))
            cv.px(mx + 1, my, c("moss", 3))


def draw_koushi_window(cv: Canvas, x0: int, y0: int, x1: int, y1: int, warm_lit: bool = False) -> None:
    """Draw traditional Japanese vertical wooden lattice (`koushi-mado`) window."""
    cv.rect(x0, y0, x1, y1, c("darkwood", 1))
    for x in range(x0 + 1, x1 - 1):
        is_bar = ((x - x0) % 2 == 0)
        for y in range(y0 + 1, y1 - 1):
            if is_bar:
                cv.px(x, y, c("cedar", 3 if y < (y0 + y1) // 2 else 2))
            else:
                if warm_lit:
                    cv.px(x, y, c("yellow", 4 if y < (y0 + y1) // 2 else 3))
                else:
                    cv.px(x, y, c("kuro", 1))
    # Sill & lintel highlight
    cv.hline(x0, x1, y0, c("darkwood", 3))
    cv.hline(x0, x1, y1 - 1, c("cedar", 3))


def draw_chochin(cv: Canvas, cx: int, y_top: int, red_body: bool = True) -> None:
    """Draw a hanging Edo paper lantern (`chochin`) with warm glow & black caps."""
    cv.px(cx, y_top, c("kuro", 1))
    cv.hline(cx - 1, cx + 2, y_top + 1, c("kuro", 1))
    body_hi = c("red", 4) if red_body else c("cream", 6)
    body_mid = c("red", 3) if red_body else c("cream", 4)
    glow = c("yellow", 5) if red_body else c("red", 3)
    for dy in range(2, 6):
        cv.hline(cx - 2, cx + 3, y_top + dy, body_mid)
        cv.px(cx - 1, y_top + dy, body_hi)
    cv.px(cx, y_top + 3, glow)
    cv.px(cx, y_top + 4, glow)
    cv.hline(cx - 1, cx + 2, y_top + 6, c("kuro", 1))


# ==============================================================================
# PART A — 6 TOROIDAL SEAMLESS 4x4 (64x64) GROUND TERRAINS (`place="ground"`)
# Must be 100% opaque and pass `--max-oklab-dl 20.0 --max-adj-dl 3.2`!
# ==============================================================================


def build_ter_packed_earth() -> Canvas:
    """1. `se-f18-ter-packed-earth` (4x4): calm warm packed earth using `earth` 2,3 (+ subtle buffered 1,4)."""
    cv = Canvas(4, 4, bg=c("earth", 2))
    w, h = cv.w, cv.h

    def wrap_rect(x0: int, y0: int, rw: int, rh: int, col: tuple[int, int, int, int]) -> None:
        for dy in range(rh):
            yy = (y0 + dy) % h
            for dx in range(rw):
                cv.px((x0 + dx) % w, yy, col)

    # Smooth toroidal warm packed-earth undulations (`earth` 2 & 3)
    for y in range(h):
        wave_y = int(round(2.5 * math.sin(2.0 * math.pi * y / 32.0)))
        for x in range(w):
            wave_x = int(round(2.5 * math.cos(2.0 * math.pi * x / 32.0)))
            cell = ((x + wave_y) // 4 + (y + wave_x) // 4) % 4
            if cell in (0, 1):
                cv.px(x, y, c("earth", 3))
            else:
                cv.px(x, y, c("earth", 2))

    # Tamped 4x2 & 5x2 footpath clusters (`earth` 3 & `earth` 2)
    for k in range(52):
        px0 = (_h2(k, 3, 101) * 5) % 64
        py0 = (_h2(k, 7, 107) * 3) % 64
        rw = 4 + (k % 3)
        rh = 2 + (k % 2)
        wrap_rect(px0, py0, rw, rh, c("earth", 3 if k % 2 == 0 else 2))

    # Very subtle sun-warmed dust highlights (`earth` 4 buffered inside `earth` 3) & pebbles (`earth` 1 inside `2`)
    for k in range(16):
        hx = (_h2(k, 11, 113) * 7) % 64
        hy = (_h2(k, 13, 127) * 5) % 64
        wrap_rect(hx - 1, hy - 1, 5, 3, c("earth", 3))
        wrap_rect(hx, hy, 3, 1, c("earth", 4))

        sx = (_h2(k, 17, 131) * 3 + 29) % 64
        sy = (_h2(k, 19, 137) * 7 + 17) % 64
        wrap_rect(sx - 1, sy - 1, 4, 3, c("earth", 2))
        wrap_rect(sx, sy, 2, 1, c("earth", 1))

    return cv


def build_ter_moat_water() -> Canvas:
    """2. `se-f18-ter-moat-water` (4x4, blocked): deep calm castle moat water (`teal` 1,2 + `midori` 2,3)."""
    cv = Canvas(4, 4, bg=c("teal", 1))
    w, h = cv.w, cv.h

    def wrap_rect(x0: int, y0: int, rw: int, rh: int, col: tuple[int, int, int, int]) -> None:
        for dy in range(rh):
            yy = (y0 + dy) % h
            for dx in range(rw):
                cv.px((x0 + dx) % w, yy, col)

    # Broad horizontal toroidal water swell bands (period 16px vertically, 32px horizontally)
    for y in range(h):
        for x in range(w):
            phase = (
                y
                + 1.8 * math.sin(2.0 * math.pi * x / 32.0 + 2.0 * math.pi * y / 64.0)
                + 1.0 * math.cos(2.0 * math.pi * x / 64.0)
            ) % 16.0
            if phase < 4.5:
                cv.px(x, y, c("teal", 1))
            elif phase < 7.5:
                cv.px(x, y, c("midori", 2))
            elif phase < 11.5:
                cv.px(x, y, c("midori", 3))
            elif phase < 13.8:
                cv.px(x, y, c("teal", 2))
            else:
                cv.px(x, y, c("midori", 2))

    # Calm horizontal ripple glints (`teal` 2 buffered by `midori` 3)
    for k in range(24):
        rx = (_h2(k, 5, 211) * 5) % 64
        ry = (k * 8 + (_h2(k, 9, 223) % 3)) % 64
        rw = 6 + (k % 4)
        wrap_rect(rx - 1, ry - 1, rw + 2, 3, c("midori", 3))
        wrap_rect(rx, ry, rw, 1, c("teal", 2))

    return cv


def build_ter_castle_cobble() -> Canvas:
    """3. `se-f18-ter-castle-cobble` (4x4): irregular Sengoku stone paving (`flagstone` 2,3 + `stone` 2,3)."""
    cv = Canvas(4, 4, bg=c("flagstone", 3))
    w, h = cv.w, cv.h

    # 8 horizontal courses of 8px height (sum=64), stone widths summing strictly to 64 -> 100% seamless
    widths_even = [13, 10, 12, 9, 11, 9]  # sum = 64
    widths_odd = [10, 12, 9, 13, 10, 10]  # sum = 64

    for row in range(8):
        y0 = row * 8
        widths = widths_even if (row % 2 == 0) else widths_odd
        cx = (row * 23) % 64
        for si, sw in enumerate(widths):
            # Alternate subtle warm/cool Sengoku granite slabs (`flagstone` 3 vs `stone` 2)
            use_stone = ((row * 3 + si) % 3 == 0)
            body_col = c("stone", 2) if use_stone else c("flagstone", 3)
            bevel_col = c("stone", 3) if ((row + si) % 2 == 0) else c("flagstone", 3)
            mortar_col = c("flagstone", 2)

            for dy in range(8):
                yy = (y0 + dy) % h
                # Slight polygonal jog on vertical joint at mid-height
                jog = 1 if (dy >= 4 and (si + row) % 2 == 0) else 0
                for dx in range(sw):
                    xx = (cx + dx + jog) % w
                    if dy == 7 or dx == sw - 1:
                        cv.px(xx, yy, mortar_col)
                    elif (dy == 0 and dx in (0, sw - 2)) or (dy == 6 and dx == 0):
                        # Rounded chamfered stone corners
                        cv.px(xx, yy, mortar_col)
                    elif dy == 0 and 1 <= dx <= sw - 3:
                        cv.px(xx, yy, bevel_col)
                    else:
                        cv.px(xx, yy, body_col)
            cx = (cx + sw) % 64

    return cv


def build_ter_moss_garden() -> Canvas:
    """4. `se-f18-ter-moss-garden` (4x4): velvety Japanese moss turf (`moss` 2,3 + `lawn` 2,3)."""
    cv = Canvas(4, 4, bg=c("lawn", 2))
    w, h = cv.w, cv.h

    def wrap_ellipse(cx: int, cy: int, rx: int, ry: int, col: tuple[int, int, int, int]) -> None:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2 <= 1.0:
                    cv.px((cx + dx) % w, (cy + dy) % h, col)

    # Overlapping soft velvety `sugigoke` moss cushions wrapping seamlessly mod 64
    for gy in range(0, 64, 8):
        shift = ((gy // 8) * 9) % 16
        for gx in range(0, 64, 16):
            cx = (gx + shift + (_h2(gx, gy, 307) % 5)) % 64
            cy = (gy + (_h2(gx, gy, 311) % 4)) % 64
            # Shadow base cushion (`moss` 2), mid velvet (`lawn` 2 / `lawn` 3), sunlit crown (`moss` 3)
            wrap_ellipse(cx + 1, cy + 2, 6, 4, c("moss", 2))
            wrap_ellipse(cx, cy, 6, 4, c("lawn", 3))
            wrap_ellipse(cx - 1, cy - 1, 4, 2, c("moss", 3))

    # Delicate 3x2 moss tuft highlights (`moss` 3) & cool crevices (`moss` 2)
    for k in range(32):
        mx = (_h2(k, 3, 317) * 5) % 64
        my = (_h2(k, 7, 331) * 3) % 64
        col = c("moss", 3) if (k % 2 == 0) else c("lawn", 2)
        for dx in range(3):
            cv.px((mx + dx) % w, my, col)
            if dx < 2:
                cv.px((mx + dx) % w, (my + 1) % h, col)

    return cv


def build_ter_white_gravel() -> Canvas:
    """5. `se-f18-ter-white-gravel` (4x4): raked zen karesansui white-grey gravel (`concrete` 4,5 + `coolwhite` 3)."""
    cv = Canvas(4, 4, bg=c("concrete", 4))
    w, h = cv.w, cv.h

    # Gentle sinusoidal raked zen wave grooves (`samon`), period 8px vertically & 64px horizontally
    for y in range(h):
        for x in range(w):
            # Subtle wave undulation strictly periodic on 64x64 torus
            wave = 1.6 * math.sin(2.0 * math.pi * x / 32.0) + 0.8 * math.cos(2.0 * math.pi * x / 64.0)
            groove = (y + wave) % 8.0
            grit = _h2(x // 3, y // 2, 401) % 7
            if groove < 1.6:
                # Raked trough shadow (`concrete` 4)
                cv.px(x, y, c("concrete", 4))
            elif groove < 3.2:
                # Rising slope
                cv.px(x, y, c("concrete", 5 if grit < 4 else 4))
            elif groove < 5.2:
                # Sunlit raked ridge crest (`concrete` 5 + `coolwhite` 3)
                cv.px(x, y, c("coolwhite", 3 if grit < 3 else 2) if grit in (0, 1) else c("concrete", 5))
            elif groove < 6.7:
                cv.px(x, y, c("concrete", 5 if grit < 3 else 4))
            else:
                cv.px(x, y, c("concrete", 4))

    return cv


def build_ter_tatami_hall() -> Canvas:
    """6. `se-f18-ter-tatami-hall` (4x4): woven ohiroma tatami mats (`straw` 3,4 + buffered `earth` 3 / `lawn` 4 heri).

    NOTE: `straw[4]` (L=79.63) - `earth[3]` (L=60.45) = 19.18 <= 20.0, keeping exact golden-straw tatami
    look while strictly passing `--max-oklab-dl 20.0 --max-adj-dl 3.2`!
    """
    cv = Canvas(4, 4, bg=c("straw", 3))
    w, h = cv.w, cv.h

    # Classic 4x4 tile (64x64px) auspicious `shugi-jiki` tatami mat layout wrapping seamlessly mod 64:
    # Two horizontal 32x16 mats + two vertical 16x32 mats arranged symmetrically on 64x64 torus:
    # Quadrant layout:
    #   (0..32, 0..16): horizontal mat   | (32..48, 0..32): vertical mat | (48..64, 0..32): vertical mat
    #   (0..32, 16..32): horizontal mat  |
    #   (0..16, 32..64): vertical mat    | (16..32, 32..64): vertical mat | (32..64, 32..48): horizontal mat
    #                                                                     | (32..64, 48..64): horizontal mat
    def mat_info(x: int, y: int) -> tuple[bool, int, int, int, int]:
        """Return (is_horizontal, lx, ly, mw, mh) inside its mat."""
        top_half = y < 32
        left_half = x < 32
        if (top_half and left_half) or ((not top_half) and (not left_half)):
            # Horizontal 32x16 mat
            lx = x % 32
            ly = y % 16
            return True, lx, ly, 32, 16
        else:
            # Vertical 16x32 mat
            lx = x % 16
            ly = y % 32
            return False, lx, ly, 16, 32

    for y in range(h):
        for x in range(w):
            horiz, lx, ly, mw, mh = mat_info(x, y)
            if horiz:
                # Horizontal mat: woven brocade `heri` border along top (ly==0) & bottom (ly==mh-1)
                if ly in (0, mh - 1):
                    # Classic green-and-gold brocade `heri` (`lawn` 4 + `midori` 5 + `earth` 3 seam)
                    pat = (lx // 2) % 3
                    if lx in (0, mw - 1):
                        cv.px(x, y, c("earth", 3))
                    elif pat == 0:
                        cv.px(x, y, c("lawn", 4))
                    else:
                        cv.px(x, y, c("midori", 5))
                elif ly in (1, mh - 2) or lx in (0, mw - 1):
                    # Buffered `straw` 3 transition row next to border
                    cv.px(x, y, c("straw", 3))
                else:
                    # Fine igusa reed weave (`straw` 3 & `straw` 4 in calm 3-4px bands)
                    band = (ly // 2 + (lx // 8)) % 2
                    cv.px(x, y, c("straw", 4 if band == 0 else 3))
            else:
                # Vertical mat: woven brocade `heri` border along left (lx==0) & right (lx==mw-1)
                if lx in (0, mw - 1):
                    pat = (ly // 2) % 3
                    if ly in (0, mh - 1):
                        cv.px(x, y, c("earth", 3))
                    elif pat == 0:
                        cv.px(x, y, c("lawn", 4))
                    else:
                        cv.px(x, y, c("midori", 5))
                elif lx in (1, mw - 2) or ly in (0, mh - 1):
                    cv.px(x, y, c("straw", 3))
                else:
                    band = (lx // 2 + (ly // 8)) % 2
                    cv.px(x, y, c("cream", 2 if band == 1 else 2) if band == 99 else c("straw", 4 if band == 1 else 3))

    return cv


# ==============================================================================
# PART B — 6 SENGOKU / EDO SIGNATURE BUILDINGS (`type="building"`)
# ==============================================================================


def build_tenshu_keep() -> Canvas:
    """7. `se-f18-bld-tenshu-keep` (8x7, 128x112): 3-tier castle keep with kawara roofs, golden shachihoko, chidori gables, shikkui walls & ishigaki base."""
    cv = Canvas(8, 7)

    # --- Tier 0: Battered `ishigaki` stone castle foundation (y=82..109, x=6..122) ---
    draw_ishigaki(cv, 6, 82, 122, 109, batter=5, seed=41)
    # Top stone coping ledge under 1st floor
    cv.hline(10, 118, 82, c("stone", 6))
    cv.hline(10, 118, 83, c("stone", 2))

    # --- Tier 1 (1st floor): Broad shikkui + black namako/cedar wainscot (y=68..82, x=14..114) ---
    cv.outline_box(14, 68, 114, 83, c("white", 5), c("darkwood", 1))
    # Eave shadow & right-side 3/4 shading
    cv.hline(15, 113, 69, c("coolwhite", 2))
    cv.hline(15, 113, 70, c("white", 3))
    cv.rect(96, 70, 113, 82, c("white", 3))
    # Dark cedar lower腰板 (`koshi-ita`) wainscot (y=77..82)
    cv.rect(15, 77, 113, 82, c("darkwood", 2))
    cv.hline(15, 113, 77, c("darkwood", 4))
    for vx in range(18, 112, 4):
        cv.vline(vx, 78, 82, c("darkwood", 1))
    # Timber structural pillars & gun loopholes (`sama`) + barred windows on 1F
    for px in (28, 46, 82, 100):
        cv.vline(px, 69, 82, c("darkwood", 1))
    draw_koushi_window(cv, 19, 71, 26, 76, warm_lit=False)
    draw_koushi_window(cv, 32, 71, 42, 76, warm_lit=True)
    draw_koushi_window(cv, 86, 71, 96, 76, warm_lit=True)
    draw_koushi_window(cv, 102, 71, 109, 76, warm_lit=False)
    # Square gun embrasures
    for sx in (50, 76):
        cv.outline_box(sx, 72, sx + 3, 75, c("kuro", 0), c("white", 2))

    # Tier 1 sweeping `mokoshi` kawara skirt roof (y=52..69, x=10..118)
    draw_kawara_slope(cv, 10, 52, 118, 69, flare=4, seed=51, ridge=False)
    # Twin symmetrical `chidori` gables on 1st-tier roof
    draw_chidori_gable(cv, 34, 55, 9, 11, gold_pendant=True)
    draw_chidori_gable(cv, 94, 55, 9, 11, gold_pendant=True)

    # --- Tier 2 (2nd floor): Shikkui white castle wall (y=42..54, x=24..104) ---
    cv.outline_box(24, 42, 104, 54, c("white", 5), c("darkwood", 1))
    cv.hline(25, 103, 43, c("coolwhite", 2))
    cv.rect(88, 44, 103, 53, c("white", 3))
    for px in (40, 56, 72, 88):
        cv.vline(px, 43, 53, c("darkwood", 1))
    for wx in (28, 44, 76, 92):
        draw_koushi_window(cv, wx, 45, wx + 8, 51, warm_lit=(wx in (44, 76)))
    # Central projecting `ishi-otoshi` machicolation & gun slits
    cv.rect(59, 46, 69, 51, c("white", 6))
    cv.px(61, 48, c("kuro", 0))
    cv.px(66, 48, c("kuro", 0))

    # Tier 2 kawara roof (y=27..43, x=20..108) with grand central `chidori-hafu` gable!
    draw_kawara_slope(cv, 20, 27, 108, 43, flare=4, seed=61, ridge=False)
    draw_chidori_gable(cv, 64, 29, 13, 12, gold_pendant=True)
    draw_onigawara(cv, 17, 41)
    draw_onigawara(cv, 111, 41)

    # --- Tier 3 (Top watchtower floor): (y=18..29, x=36..92) ---
    cv.outline_box(36, 18, 92, 29, c("white", 6), c("darkwood", 1))
    cv.hline(37, 91, 19, c("coolwhite", 2))
    cv.rect(80, 20, 91, 28, c("white", 4))
    # Gold-trimmed black lacquer railing & top watch windows
    for wx in (41, 53, 67, 79):
        draw_koushi_window(cv, wx, 21, wx + 8, 26, warm_lit=True)
    cv.hline(35, 93, 27, c("kuro", 1))
    cv.hline(36, 92, 28, c("yellow", 3))

    # Top main `irimoya` kawara roof (y=6..19, x=32..96) + twin golden `shachihoko`!
    draw_kawara_slope(cv, 34, 6, 94, 19, flare=4, seed=71, ridge=True)
    draw_chidori_gable(cv, 64, 9, 8, 8, gold_pendant=True)
    draw_shachihoko(cv, 33, 7, facing_right=False)
    draw_shachihoko(cv, 95, 7, facing_right=True)

    # --- Recessed South Castle Gate in `ishigaki` base + stone steps (x=50..78, y=76..110) ---
    # Heavy stone gate portal & timber `yaguramon` lintel
    cv.rect(48, 76, 80, 109, c("stone", 1))
    cv.rect(49, 77, 53, 108, c("stone", 4))
    cv.rect(75, 77, 79, 108, c("stone", 3))
    # Massive `kabukimon` crossbeam
    cv.outline_box(49, 76, 79, 82, c("darkwood", 3), c("darkwood", 0), hi=c("darkwood", 5))
    # Iron-strapped double castle doors (`kuro` / `darkwood` / `steel` + golden studs)
    cv.outline_box(53, 82, 75, 104, c("darkwood", 2), c("kuro", 0))
    cv.vline(63, 82, 104, c("kuro", 0))
    cv.vline(64, 82, 104, c("darkwood", 4))
    for sy in (85, 90, 95, 100):
        cv.hline(54, 74, sy, c("steel", 2))
        for sx in (56, 60, 67, 71):
            cv.px(sx, sy, c("yellow", 3))
    # Stone castle entrance stairs at south edge
    for st, sy in enumerate((104, 106, 108)):
        cv.hline(51 - st, 77 + st, sy, c("stone", 5 - st))
        cv.hline(51 - st, 77 + st, sy + 1, c("stone", 2))

    # Ground contact shadow (opaque dark base shadow)
    cv.drop_shadow(4, 108, 125, 111, c("kuro", 0))
    cv.drop_shadow(121, 86, 125, 110, c("kuro", 0))
    return cv


def build_otemon_gatehouse() -> Canvas:
    """8. `se-f18-bld-otemon-gatehouse` (8x5, 128x80): long watari-yagura roof over heavy timber-iron gate & stone ramparts."""
    cv = Canvas(8, 5)

    # --- Lower Left & Right Battered `ishigaki` Stone Bastions (y=46..76) ---
    draw_ishigaki(cv, 4, 46, 46, 76, batter=4, seed=81)
    draw_ishigaki(cv, 82, 46, 124, 76, batter=4, seed=89)
    cv.hline(7, 45, 46, c("stone", 6))
    cv.hline(83, 121, 46, c("stone", 6))

    # --- Central Heavy Timber-and-Iron `Otemon` Gateway (x=44..84, y=45..77) ---
    cv.rect(44, 45, 84, 76, c("darkwood", 0))
    # Thick vertical gate pillars (`kagami-bashira`)
    cv.outline_box(45, 46, 51, 76, c("darkwood", 3), c("darkwood", 0))
    cv.outline_box(77, 46, 83, 76, c("darkwood", 2), c("darkwood", 0))
    # Iron pillar shoes (`kanagu`)
    cv.rect(46, 70, 50, 75, c("steel", 2))
    cv.rect(78, 70, 82, 75, c("steel", 2))
    # Heavy horizontal `kabuki` lintel beam with iron brackets
    cv.outline_box(45, 46, 83, 53, c("darkwood", 4), c("darkwood", 0), hi=c("cedar", 3))
    for bx in (48, 57, 64, 70, 79):
        cv.rect(bx, 48, bx + 2, 51, c("steel", 3))
    # Double armored castle gate leaves (`x=51..77, y=53..74`)
    cv.outline_box(51, 53, 77, 74, c("darkwood", 2), c("kuro", 0))
    cv.vline(63, 53, 74, c("kuro", 0))
    cv.vline(64, 53, 74, c("darkwood", 4))
    for sy in (56, 61, 66, 71):
        cv.hline(52, 76, sy, c("steel", 3))
        cv.hline(52, 76, sy + 1, c("steel", 1))
        for sx in (54, 59, 68, 73):
            cv.px(sx, sy, c("yellow", 4))
    # Paved stone threshold road through gate
    cv.rect(46, 74, 82, 78, c("flagstone", 3))
    cv.hline(46, 82, 74, c("stone", 5))
    for gx in range(50, 80, 6):
        cv.vline(gx, 74, 78, c("flagstone", 2))
    # Flanking castle gate `chochin` crest lanterns
    draw_chochin(cv, 48, 54, red_body=False)
    draw_chochin(cv, 80, 54, red_body=False)

    # --- Upper `Watari-Yagura` Long Turret Gallery Wall (y=31..46, x=8..120) ---
    cv.outline_box(8, 31, 120, 47, c("white", 5), c("darkwood", 1))
    cv.hline(9, 119, 32, c("coolwhite", 2))
    cv.rect(104, 33, 119, 46, c("white", 3))
    # Dark cedar timber bay posts
    for px in (24, 42, 64, 86, 104):
        cv.vline(px, 32, 46, c("darkwood", 1))
    # Projecting `ishi-otoshi` machicolation boxes over left & right bastions
    for mx in (13, 107):
        cv.outline_box(mx, 42, mx + 9, 48, c("white", 6), c("darkwood", 1))
        cv.hline(mx + 1, mx + 8, 47, c("kuro", 0))
    # Barred `renji-mado` turret windows & triangular/square `sama` loopholes
    draw_koushi_window(cv, 27, 35, 39, 42, warm_lit=True)
    draw_koushi_window(cv, 46, 35, 60, 42, warm_lit=True)
    draw_koushi_window(cv, 68, 35, 82, 42, warm_lit=True)
    draw_koushi_window(cv, 89, 35, 101, 42, warm_lit=True)
    for sx in (16, 94, 111):
        cv.rect(sx, 36, sx + 2, 39, c("kuro", 0))

    # --- Long `Kawara` Hipped-Gable Roof (y=6..32, x=6..122) + Shachihoko + Central Gable ---
    draw_kawara_slope(cv, 8, 6, 120, 32, flare=4, seed=97, ridge=True)
    draw_chidori_gable(cv, 64, 14, 14, 15, gold_pendant=True)
    draw_shachihoko(cv, 7, 7, facing_right=False)
    draw_shachihoko(cv, 121, 7, facing_right=True)

    cv.drop_shadow(4, 76, 125, 79, c("kuro", 0))
    cv.drop_shadow(122, 49, 126, 78, c("kuro", 0))
    return cv


def build_kabuki_za() -> Canvas:
    """9. `se-f18-bld-kabuki-za` (7x6, 112x96): Edo Kabuki theater with yagura drum turret, nobori banners, chochin lanterns & wooden ticket booth."""
    cv = Canvas(7, 6)

    # --- Main Sloped `Kawara` Roof (y=15..43, x=8..104) ---
    draw_kawara_slope(cv, 10, 15, 102, 43, flare=4, seed=111, ridge=True)
    draw_onigawara(cv, 9, 16)
    draw_onigawara(cv, 103, 16)

    # --- Iconic Rooftop `Yagura` Drum Turret (x=42..70, y=3..24) ---
    # Small kawara canopy over drum tower
    draw_kawara_slope(cv, 43, 3, 69, 10, flare=2, seed=113, ridge=True)
    # Timber frame & festive red/white/black kabuki `maku` curtain wrap
    cv.outline_box(44, 10, 68, 24, c("darkwood", 2), c("darkwood", 0))
    stripe_cols = [c("red", 3), c("white", 6), c("kuro", 1), c("orange", 3), c("white", 6), c("red", 3)]
    for i, sx in enumerate(range(46, 66, 3)):
        cv.rect(sx, 16, min(67, sx + 3), 23, stripe_cols[i % len(stripe_cols)])
    # Round `taiko` drum visible inside open upper bay (`x=52..60, y=11..16`)
    cv.ellipse_fill(56, 13.5, 4.2, 2.8, c("wood", 4))
    cv.ellipse_fill(56, 13.5, 2.8, 2.2, c("cream", 5))
    cv.px(56, 13, c("kuro", 1))
    # Crossed `bonten` ceremonial spears/fronds flanking yagura
    for dx in (-1, 1):
        bx = 56 + dx * 14
        cv.vline(bx, 5, 16, c("straw", 4))
        cv.ellipse_fill(bx, 5, 2.2, 2.2, c("white", 6))

    # --- 2nd Floor Facade: Actor `Kanban` Painted Signboards & Chochin Row (y=43..63, x=10..102) ---
    cv.outline_box(10, 43, 102, 63, c("cedar", 2), c("darkwood", 0))
    cv.hline(11, 101, 44, c("darkwood", 1))
    # 4 colorful framed kabuki `e-kanban` illustrated signboards!
    boards = [
        (14, 33, c("cream", 5), c("red", 3), c("kuro", 1)),
        (36, 54, c("white", 5), c("navy", 3), c("aka", 4)),
        (58, 76, c("cream", 5), c("teal", 2), c("red", 4)),
        (79, 98, c("white", 5), c("orange", 3), c("kuro", 1)),
    ]
    for bx0, bx1, bgc, acc1, acc2 in boards:
        cv.outline_box(bx0, 46, bx1, 56, bgc, c("wood", 1), hi=c("yellow", 3))
        # Stylized actor kimono & kumadori strokes inside signboard
        mid = (bx0 + bx1) // 2
        cv.rect(mid - 3, 49, mid + 4, 55, acc1)
        cv.rect(mid - 2, 47, mid + 2, 50, c("white", 6))
        cv.px(mid - 1, 48, acc2)
        cv.px(mid + 1, 48, acc2)
        cv.hline(bx0 + 2, bx1 - 2, 54, acc2)

    # Lower `hisashi` pent roof (`y=56..63`) + festive row of 7 hanging `chochin` paper lanterns!
    draw_kawara_slope(cv, 9, 56, 103, 63, flare=2, seed=119, ridge=False)
    for idx, lx in enumerate(range(20, 96, 12)):
        draw_chochin(cv, lx, 62, red_body=(idx % 2 == 0))

    # --- Ground Floor Theater Entrance & Wooden `Kido` Ticket Booth (y=63..92, x=10..102) ---
    cv.outline_box(12, 63, 100, 92, c("wood", 2), c("darkwood", 0))
    # Central wide theater entrance (`nezumi-kido` / stage curtain foyer, x=38..74, y=69..92)
    cv.rect(38, 69, 74, 92, c("kuro", 0))
    # Draped crimson/purple kabuki entrance curtain (`agemaku`) with golden crest
    cv.rect(39, 70, 73, 79, c("red", 2))
    for vx in range(41, 72, 4):
        cv.vline(vx, 70, 79, c("red", 4))
    for cx_m in (46, 56, 66):
        cv.rect(cx_m - 1, 73, cx_m + 2, 76, c("yellow", 4))
    # Warm lit foyer wooden floor & step
    cv.rect(40, 88, 72, 92, c("floorwood", 3))
    cv.hline(38, 74, 91, c("stone", 4))

    # Left wooden `fudaba` ticket booth (`x=16..36, y=70..92`) with attendant counter & wooden `maneki` tags
    cv.outline_box(16, 70, 36, 92, c("cedar", 3), c("darkwood", 1))
    cv.rect(18, 72, 34, 81, c("darkwood", 1))
    # Warm lantern & ticket clerk silhouette inside window
    cv.rect(20, 74, 26, 80, c("yellow", 4))
    cv.rect(28, 75, 32, 80, c("aka", 4))
    # Wooden counter shelf (`cedar` 5)
    cv.hline(15, 37, 81, c("cedar", 5))
    cv.hline(15, 37, 82, c("wood", 3))
    # Vertical wooden slats under counter
    for sx in range(18, 35, 3):
        cv.vline(sx, 83, 91, c("darkwood", 1))

    # Right wooden clog-check / program stall (`x=76..96, y=70..92`) with stacked wooden placards
    cv.outline_box(76, 70, 96, 92, c("cedar", 3), c("darkwood", 1))
    for py in (73, 78, 83):
        cv.hline(78, 94, py, c("darkwood", 1))
        for px in range(79, 93, 4):
            cv.rect(px, py + 1, px + 3, py + 4, c("cream", 5 if (px + py) % 2 == 0 else 3))

    # Tall colorful vertical `Nobori` actor banners flanking both sides (`x=3..11` & `x=101..109`, `y=36..93`)!
    nobori_specs = [
        (4, 38, c("red", 3), c("white", 6)),
        (10, 44, c("orange", 3), c("kuro", 1)),
        (97, 44, c("navy", 3), c("white", 6)),
        (103, 38, c("aka", 4), c("yellow", 5)),
    ]
    for nx, ny, bg_n, fg_n in nobori_specs:
        # Bamboo pole
        cv.vline(nx, ny - 2, 93, c("straw", 4))
        cv.hline(nx, nx + 6, ny, c("straw", 4))
        # Vertical cloth banner
        cv.outline_box(nx + 1, ny + 1, nx + 6, 89, bg_n, c("darkwood", 1))
        # Stylized vertical calligraphy strokes on banner
        for ky in range(ny + 4, 85, 6):
            cv.hline(nx + 2, nx + 5, ky, fg_n)
            cv.px(nx + 3, ky + 2, fg_n)
            cv.px(nx + 2, ky + 3, fg_n)

    cv.drop_shadow(4, 92, 109, 95, c("kuro", 0))
    return cv


def build_sento_bathhouse() -> Canvas:
    """10. `se-f18-bld-sento-bathhouse` (7x5, 112x80): Yuya bathhouse with karahafu curved gable, indigo noren & tall steam chimney."""
    cv = Canvas(7, 5)

    # --- Tall Rear Steam Chimney & Clerestory Monitor (`x=84..98, y=2..28`) ---
    cv.outline_box(85, 4, 96, 30, c("ibushi", 2), c("kuro", 0), hi=c("ibushi", 4))
    for by in range(8, 28, 4):
        cv.hline(86, 95, by, c("kuro", 1))
    # Chimney cap & crisp white rising bathhouse steam puffs (`coolwhite`/`white`)
    cv.hline(84, 97, 4, c("kuro", 1))
    cv.hline(84, 97, 5, c("ibushi", 5))
    cv.rect(88, 1, 93, 4, c("coolwhite", 4))
    cv.rect(91, 0, 96, 3, c("white", 6))
    # Raised `yuge-nuki` steam vent monitor on central ridge (`x=42..66, y=3..12`)
    draw_kawara_slope(cv, 43, 3, 65, 10, flare=2, seed=131, ridge=True)
    cv.rect(45, 10, 63, 13, c("darkwood", 2))
    for lx in range(47, 62, 3):
        cv.vline(lx, 10, 13, c("orange", 4))

    # --- Main `Kawara` Sloped Roof (y=12..42, x=8..102) ---
    draw_kawara_slope(cv, 10, 12, 100, 42, flare=4, seed=137, ridge=True)
    draw_onigawara(cv, 9, 13)
    draw_onigawara(cv, 101, 13)

    # --- Signature Undulating `Karahafu` Curved Entrance Gable (`x=30..82, y=24..46`) ---
    for x in range(30, 83):
        u = abs(x - 56) / 26.0
        # Smooth bell/cusp curve (`karahafu`: convex center curving out to upturned eaves)
        arch_y = int(round(24 + 18.0 * (u ** 1.65) - (2.5 * math.sin(math.pi * u) if u > 0.55 else 0.0)))
        arch_y = max(24, min(43, arch_y))
        # Curved kawara cap (3px thick)
        cv.px(x, arch_y - 2, c("kawara", 1))
        cv.px(x, arch_y - 1, c("kawara", 6))
        cv.px(x, arch_y, c("kawara", 3))
        # Dark cedar curved bargeboard + sculpted golden wave/crane ornament underneath
        cv.px(x, arch_y + 1, c("darkwood", 0))
        cv.px(x, arch_y + 2, c("cedar", 4))
        if arch_y + 3 < 45:
            for y in range(arch_y + 3, 45):
                # Carved golden-cedar transom panel (`ranma`) inside karahafu
                cv.px(x, y, c("wood", 2))
    # Sculpted golden wave & crane relief under karahafu apex (`x=46..66, y=30..43`)
    cv.ellipse_fill(56, 36, 7, 4, c("cedar", 4))
    cv.ellipse_fill(56, 36, 4, 2.2, c("yellow", 4))
    cv.px(56, 35, c("yellow", 5))
    for wx in (46, 49, 63, 66):
        cv.rect(wx, 39, wx + 2, 42, c("teal", 4))
    cv.hline(31, 82, 44, c("darkwood", 1))

    # --- Ground Floor Sento Facade (`y=42..76, x=10..100`) ---
    cv.outline_box(10, 42, 100, 76, c("cream", 4), c("darkwood", 1))
    cv.hline(11, 99, 43, c("cream", 1))
    # Cedar lower wainscot (`y=64..75`)
    cv.rect(11, 64, 99, 75, c("cedar", 2))
    cv.hline(11, 99, 64, c("cedar", 4))
    for vx in range(13, 98, 3):
        cv.vline(vx, 65, 75, c("wood", 2))

    # High warm-lit frosted bathhouse clerestory lattice windows on left (men's) & right (women's)
    draw_koushi_window(cv, 14, 47, 32, 58, warm_lit=True)
    draw_koushi_window(cv, 78, 47, 96, 58, warm_lit=True)
    # Wooden vertical `ゆ` (`Yu` = hot water) signboard on left pillar
    cv.outline_box(33, 47, 38, 61, c("cedar", 5), c("darkwood", 1))
    for py in (50, 52, 55, 57):
        cv.hline(34, 37, py, c("darkwood", 0))

    # Central wide Sento entrance (`x=39..73, y=45..76`) with 4-panel Indigo `Noren` Curtain!
    cv.rect(39, 45, 73, 76, c("darkwood", 0))
    # Warm glowing `bandai` foyer visible below noren (`y=61..74`)
    cv.rect(41, 60, 71, 74, c("darkwood", 2))
    cv.rect(44, 62, 53, 73, c("orange", 3))  # Men's entrance glow
    cv.rect(59, 62, 68, 73, c("orange", 3))  # Women's entrance glow
    cv.rect(54, 61, 58, 74, c("cedar", 3))   # Central `bandai` attendant desk partition

    # Bamboo rod & 4 indigo `noren` panels (`navy` 1..4 + crisp `white` 6 wave & crest motif, `y=47..62`)
    cv.hline(40, 72, 47, c("straw", 4))
    panel_xs = [(41, 47), (49, 55), (57, 63), (65, 71)]
    for p_i, (px0, px1) in enumerate(panel_xs):
        cv.rect(px0, 48, px1 + 1, 62, c("navy", 2))
        cv.vline(px0, 48, 62, c("navy", 4))
        cv.vline(px1, 48, 62, c("navy", 1))
        # Crisp white wave line along bottom + white `ゆ` / crest mark in center
        cv.hline(px0 + 1, px1, 59, c("white", 6))
        cv.px(px0 + 2, 58, c("white", 5))
        cv.px(px0 + 4, 60, c("white", 5))
        if p_i in (1, 2):
            cv.rect(px0 + 2, 51, px0 + 5, 55, c("white", 6))
            cv.px(px0 + 3, 52, c("navy", 2))
            cv.px(px0 + 3, 53, c("navy", 2))

    # Stone step threshold & stacked hinoki wooden bath buckets (`oke`) outside!
    cv.rect(39, 74, 73, 77, c("stone", 4))
    cv.hline(39, 73, 74, c("stone", 6))
    # Stacked cypress buckets on left (`x=19..28, y=68..76`)
    for bx, by in ((18, 71), (23, 71), (20, 67)):
        cv.outline_box(bx, by, bx + 5, by + 5, c("cedar", 5), c("wood", 2))
        cv.hline(bx, bx + 5, by + 2, c("steel", 2))  # copper/bamboo hoop

    cv.drop_shadow(6, 76, 104, 79, c("kuro", 0))
    cv.drop_shadow(100, 44, 104, 78, c("kuro", 0))
    return cv


def build_katana_forge() -> Canvas:
    """11. `se-f18-bld-katana-forge` (6x5, 96x80): swordsmith workshop with glowing forge window, water trough & charcoal bundles."""
    cv = Canvas(6, 5)

    # --- Raised Smoke-Vent Monitor (`kemuridashi`, x=24..58, y=2..13) ---
    draw_kawara_slope(cv, 25, 2, 57, 9, flare=2, seed=151, ridge=True)
    cv.outline_box(27, 9, 55, 13, c("darkwood", 2), c("darkwood", 0))
    for lx in range(30, 53, 3):
        cv.px(lx, 10, c("orange", 3))
        cv.px(lx, 11, c("kuro", 0))

    # --- Smoked Dark `Kawara` / `Ibushi` Sloped Workshop Roof (y=11..39, x=6..90) ---
    draw_kawara_slope(cv, 8, 11, 88, 39, flare=3, seed=157, ridge=True, ramp="ibushi")
    draw_onigawara(cv, 7, 12)
    draw_onigawara(cv, 89, 12)

    # --- Timber & Earthen Clay-Plaster Workshop Body (`y=39..74, x=8..88`) ---
    cv.outline_box(8, 39, 88, 74, c("cream", 3), c("darkwood", 0))
    cv.hline(9, 87, 40, c("cream", 1))
    # Heavy dark-timber structural frame & charred `yakisugi` lower siding (`y=60..73`)
    cv.rect(9, 60, 87, 73, c("darkwood", 2))
    cv.hline(9, 87, 60, c("darkwood", 4))
    for vx in range(12, 86, 4):
        cv.vline(vx, 61, 73, c("darkwood", 1))
    for px in (8, 46, 72, 87):
        cv.rect(px, 39, min(88, px + 2), 74, c("darkwood", 1))

    # --- Left Bay: Blazing `Tatara` Sword Forge Window (`x=14..43, y=44..61`)! ---
    # Propped-open wooden top shutter (`shitomido`) casting warm underside glow
    cv.outline_box(12, 41, 45, 45, c("wood", 3), c("darkwood", 0), hi=c("cedar", 4))
    # Deep dark workshop interior + roaring incandescent charcoal furnace!
    cv.outline_box(14, 45, 43, 61, c("kuro", 0), c("darkwood", 1))
    # Brick/clay forge hood on left-center inside window
    cv.rect(16, 47, 31, 59, c("brick", 1))
    cv.ellipse_fill(23.5, 54.5, 6.0, 4.5, c("red", 3))
    cv.ellipse_fill(23.5, 55.0, 4.5, 3.2, c("orange", 4))
    cv.ellipse_fill(23.5, 55.5, 2.8, 2.0, c("yellow", 5))
    # Sparks & steel anvil (`kanashiki`) silhouette in front of fire (`x=33..40, y=53..59`)
    cv.px(28, 50, c("yellow", 5))
    cv.px(31, 49, c("orange", 4))
    cv.rect(33, 54, 40, 56, c("steel", 4))
    cv.rect(34, 56, 39, 60, c("kuro", 1))
    # Warm firelight spilling onto windowsill
    cv.hline(14, 43, 60, c("orange", 3))

    # --- South Entrance (`x=48..71, y=44..74`) with Sacred Swordsmith `Shimenawa` Rope ---
    cv.rect(48, 44, 71, 74, c("darkwood", 0))
    # Twisted straw `shimenawa` + crisp white `shide` paper zigzags over lintel (`y=45..49`)
    cv.hline(49, 70, 45, c("straw", 4))
    cv.hline(50, 69, 46, c("straw", 3))
    for sx in (52, 57, 62, 67):
        cv.px(sx, 47, c("white", 6))
        cv.px(sx + 1, 48, c("white", 6))
        cv.px(sx, 49, c("white", 5))
    # Half-open sliding timber lattice door + stone threshold
    draw_koushi_window(cv, 49, 50, 59, 72, warm_lit=False)
    cv.rect(60, 50, 70, 72, c("darkwood", 1))
    # Hanging katana blank rack silhouette inside doorway
    cv.vline(64, 53, 64, c("steel", 5))
    cv.vline(67, 53, 64, c("steel", 4))
    cv.rect(48, 72, 71, 75, c("stone", 4))

    # --- Exterior Props: Quenching Water Trough (left, `x=11..35, y=64..77`) & Charcoal Bundles (right, `x=73..92, y=61..77`) ---
    # Heavy hewn stone/timber tempering water trough (`mizu-bune`)
    cv.outline_box(11, 65, 35, 77, c("wood", 3), c("darkwood", 0))
    cv.outline_box(12, 66, 34, 73, c("teal", 2), c("wood", 4))
    cv.hline(14, 31, 67, c("teal", 4))
    cv.hline(16, 26, 69, c("teal", 3))
    cv.rect(12, 73, 34, 76, c("wood", 2))

    # Stacked `sumi-dawara` straw-wrapped charcoal bundles on right (`x=73..92, y=61..77`)
    bundles = [(73, 68), (82, 68), (77, 62)]
    for bx, by in bundles:
        cv.outline_box(bx, by, bx + 9, by + 8, c("straw", 3), c("darkwood", 1), hi=c("straw", 4))
        # Exposed black charcoal ends (`kuro` 1..2) & straw binding ropes (`straw` 2)
        cv.rect(bx + 1, by + 2, bx + 3, by + 6, c("kuro", 1))
        cv.px(bx + 2, by + 3, c("kuro", 3))
        cv.vline(bx + 5, by + 1, by + 7, c("straw", 1))
        cv.vline(bx + 7, by + 1, by + 7, c("straw", 1))

    cv.drop_shadow(6, 75, 93, 79, c("kuro", 0))
    return cv


def build_kura_storehouse() -> Canvas:
    """12. `se-f18-bld-kura-storehouse` (5x5, 80x80): Shirokabe white fireproof storehouse with namako-kabe base & iron door."""
    cv = Canvas(5, 5)

    # --- Heavy Stepped `Kawara` Storehouse Roof (`y=4..34, x=6..74`) ---
    draw_kawara_slope(cv, 8, 4, 72, 33, flare=3, seed=173, ridge=True)
    draw_onigawara(cv, 7, 5)
    draw_onigawara(cv, 73, 5)

    # Thick stepped fireproof white plaster cornice (`hachikaki`, `y=33..38, x=7..73`)
    cv.outline_box(7, 33, 73, 36, c("white", 6), c("coolwhite", 1))
    cv.outline_box(9, 36, 71, 39, c("coolwhite", 4), c("coolwhite", 1))

    # --- Thick White `Shikkui` Plaster Upper Wall (`y=39..55, x=10..70`) ---
    cv.outline_box(10, 39, 70, 75, c("white", 6), c("coolwhite", 0))
    # Subtle 3/4 right-wall shading & under-cornice shadow
    cv.hline(11, 69, 40, c("coolwhite", 3))
    cv.rect(58, 41, 69, 55, c("white", 4))
    # Two deep-set iron-shuttered fireproof upper `kura` windows (`x=18..28` & `x=52..62`, `y=43..51`)
    for wx in (17, 53):
        cv.outline_box(wx, 43, wx + 10, 51, c("white", 3), c("coolwhite", 1))
        cv.outline_box(wx + 2, 44, wx + 8, 50, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
        cv.px(wx + 5, 47, c("yellow", 3))

    # --- Classic `Namako-Kabe` Black-Tile & White-Diamond-Joint Base (`y=55..74, x=10..70`) ---
    cv.hline(10, 70, 55, c("kuro", 1))
    for y in range(56, 74):
        dy = y - 56
        for x in range(11, 69):
            dx = x - 11
            # Crisp diagonal raised white plaster joint every 6px (`(dx+dy)%6 == 0` or `(dx-dy)%6 == 0`)
            d1 = (dx + dy) % 6
            d2 = (dx - dy) % 6
            if d1 == 0 or d2 == 0:
                cv.px(x, y, c("white", 6 if x < 58 else 4))
            elif d1 == 1 or d2 == 1:
                cv.px(x, y, c("kuro", 3))
            else:
                cv.px(x, y, c("kuro", 1 if x >= 58 else 2))

    # Stone foundation plinth (`y=73..76, x=9..71`)
    cv.outline_box(9, 73, 71, 76, c("stone", 4), c("stone", 1), hi=c("stone", 6))

    # --- Heavy Stepped Fireproof Double Iron/Lacquer `Kura` Door (`x=28..52, y=49..76`) ---
    # Deep recessed plaster door architrave
    cv.outline_box(27, 48, 53, 75, c("white", 5), c("coolwhite", 0))
    cv.outline_box(29, 50, 51, 75, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    # Double iron-clad kura doors swung slightly open / meeting at center seam + inner wood grille
    cv.vline(39, 50, 74, c("kuro", 0))
    cv.vline(40, 50, 74, c("steel", 4))
    for sy in (54, 60, 66, 71):
        cv.hline(31, 49, sy, c("steel", 3))
    # Heavy brass/iron `jo-mae` kura padlock & crest (`x=38..42, y=61..65`)
    cv.rect(38, 61, 42, 65, c("yellow", 4))
    cv.px(39, 62, c("yellow", 5))
    # Merchant crest (`mon`) above doorway (`y=43..47`)
    cv.ellipse_fill(40, 44.5, 3.2, 2.5, c("kuro", 1))
    cv.px(40, 44, c("white", 6))
    cv.px(39, 45, c("white", 6))
    cv.px(41, 45, c("white", 6))
    # Stepped granite threshold (`x=26..54, y=74..78`)
    cv.outline_box(26, 74, 54, 78, c("stone", 5), c("stone", 1), hi=c("stone", 6))

    cv.drop_shadow(8, 76, 74, 79, c("kuro", 0))
    cv.drop_shadow(70, 39, 74, 78, c("kuro", 0))
    return cv


# ==============================================================================
# PART C — 6 FORTIFICATION, BRIDGE & STREET STRUCTURES / PROPS
# ==============================================================================


def build_ishigaki_wall_h() -> Canvas:
    """13. `se-f18-str-ishigaki-wall-h` (4x3, 64x48): horizontal battered stone rampart + white gun-slit parapet (`tsukiji-bei`)."""
    cv = Canvas(4, 3)

    # Top `kawara` coping rooflet (`y=2..9, x=0..64`, horizontally tileable!)
    for y in range(2, 9):
        for x in range(0, 64):
            col_mod = x % 4
            if y == 2:
                cv.px(x, y, c("kawara", 1))
            elif y == 3:
                cv.px(x, y, c("kawara", 6 if col_mod in (1, 2) else 4))
            elif y in (4, 5, 6):
                cv.px(x, y, c("kawara", 4 if col_mod == 1 else (3 if col_mod == 2 else 2)))
            elif y == 7:
                cv.px(x, y, c("kawara", 6 if col_mod in (1, 2) else 2))
            else:
                cv.px(x, y, c("kawara", 0))

    # White `shikkui` plaster defensive parapet (`y=9..19, x=0..64`) with gun slits (`sama`)
    cv.rect(0, 9, 64, 19, c("white", 5))
    cv.hline(0, 64, 9, c("coolwhite", 2))
    cv.hline(0, 64, 17, c("darkwood", 2))
    cv.hline(0, 64, 18, c("darkwood", 0))
    # Vertical timber bay dividers every 16px
    for px in (0, 16, 32, 48, 63):
        cv.vline(px, 9, 18, c("darkwood", 2))
    # Alternating square (`teppo-zama`) & triangular (`ya-zama`) loopholes
    for bx in (7, 39):
        cv.outline_box(bx, 11, bx + 4, 15, c("kuro", 0), c("coolwhite", 2))
    for tx in (24, 56):
        cv.px(tx, 11, c("kuro", 0))
        cv.hline(tx - 1, tx + 2, 12, c("kuro", 0))
        cv.hline(tx - 2, tx + 3, 13, c("kuro", 0))
        cv.hline(tx - 2, tx + 3, 14, c("coolwhite", 2))

    # Battered polygonal `ishigaki` stone rampart (`y=19..46, x=0..64`, full width!)
    courses = [(19, 5), (24, 5), (29, 6), (35, 5), (40, 6)]
    widths_a = [11, 9, 12, 10, 11, 11]  # sum=64
    widths_b = [9, 12, 10, 11, 12, 10]  # sum=64
    for r_i, (ry0, rh) in enumerate(courses):
        ws = widths_a if (r_i % 2 == 0) else widths_b
        cx = (r_i * 15) % 64
        # Slight visual shading toward base for battered 3D rampart slope
        shade_drop = 1 if r_i >= 3 else 0
        for s_i, sw in enumerate(ws):
            use_flag = ((r_i + s_i) % 3 == 0)
            ramp = "flagstone" if use_flag else "stone"
            base_t = max(2, (3 if use_flag else 4) - shade_drop + ((r_i * 3 + s_i) % 2))
            for dy in range(rh):
                y = ry0 + dy
                for dx in range(sw):
                    x = (cx + dx) % 64
                    if dy == rh - 1 or dx == sw - 1:
                        cv.px(x, y, c("stone", 1))
                    elif dy == 0 and dx < sw - 2:
                        cv.px(x, y, c(ramp, min(5 if use_flag else 6, base_t + 1)))
                    elif dx == 0 and dy > 0:
                        cv.px(x, y, c(ramp, min(5 if use_flag else 6, base_t + 1)))
                    else:
                        cv.px(x, y, c(ramp, base_t))
            cx = (cx + sw) % 64

    cv.drop_shadow(0, 46, 64, 48, c("kuro", 0))
    return cv


def build_ishigaki_wall_v() -> Canvas:
    """14. `se-f18-str-ishigaki-wall-v` (2x4, 32x64): vertical castle rampart section with top walkway & kawara tile coping."""
    cv = Canvas(2, 4)

    # Outer battered `ishigaki` stone toe along left flank (`x=1..6, y=0..62`) & south end (`x=2..29, y=46..62`)
    for y in range(0, 50):
        cv.px(1, y, c("stone", 1))
        cv.px(2, y, c("stone", 5 if (y % 6) < 4 else 2))
        cv.px(3, y, c("stone", 4 if (y % 6) < 5 else 1))
        cv.px(4, y, c("stone", 3))

    # Left outer parapet wall with `kawara` tile coping (`x=4..13, y=0..48`)
    for y in range(0, 48):
        ry = y % 4
        cv.px(4, y, c("kawara", 1))
        cv.px(5, y, c("kawara", 6 if ry < 3 else 3))
        cv.px(6, y, c("kawara", 5 if ry == 0 else 4))
        cv.px(7, y, c("kawara", 7 if ry in (1, 2) else 4))  # central ridge
        cv.px(8, y, c("kawara", 4 if ry < 3 else 2))
        cv.px(9, y, c("kawara", 2))
        cv.px(10, y, c("kawara", 0))
        # Inner white `shikkui` parapet face visible in 3/4 view (`x=11..12`)
        cv.px(11, y, c("white", 5 if (y % 12) not in (5, 6) else 2))
        cv.px(12, y, c("darkwood", 2))

    # Defenders' paved `musha-bashiri` top stone walkway (`x=13..25, y=0..48`)
    for y in range(0, 48):
        row = y // 6
        ry = y % 6
        for x in range(13, 25):
            if ry == 5 or x == 19 and (row % 2 == 0) or x == 17 and (row % 2 == 1):
                cv.px(x, y, c("flagstone", 2))
            elif ry == 0:
                cv.px(x, y, c("stone", 4))
            else:
                cv.px(x, y, c("flagstone", 3))

    # Right inner stone curb & battered side face (`x=25..30, y=0..50`)
    for y in range(0, 50):
        cv.px(25, y, c("stone", 6 if (y % 6) < 5 else 2))
        cv.px(26, y, c("stone", 4))
        cv.px(27, y, c("stone", 3 if (y % 5) < 4 else 1))
        cv.px(28, y, c("stone", 2))
        cv.px(29, y, c("stone", 0))

    # South cross-section / battered `ishigaki` front face (`x=2..29, y=46..62`) so 3/4 vertical depth reads crisply!
    cv.outline_box(4, 45, 13, 52, c("white", 5), c("darkwood", 1))
    cv.hline(4, 13, 45, c("kawara", 5))
    cv.rect(7, 47, 10, 50, c("kuro", 0))  # south gun slit
    draw_ishigaki(cv, 2, 48, 30, 62, batter=2, seed=191)

    cv.drop_shadow(2, 62, 31, 64, c("kuro", 0))
    cv.drop_shadow(29, 2, 31, 63, c("kuro", 0))
    return cv


def build_taiko_bridge_h() -> Canvas:
    """15. `se-f18-str-taiko-bridge-h` (6x3, 96x48): arched vermilion wooden bridge with yellow giboshi caps & walkable deck."""
    cv = Canvas(6, 3)

    def arch_lift(x: int) -> int:
        """Parabolic arch lift (0px at abutments x=6/90, 9px lift at center x=48)."""
        u = (x - 47.5) / 42.0
        if abs(u) >= 1.0:
            return 0
        return int(round(9.0 * (1.0 - u * u)))

    # --- Stone Abutment Piers at Left (`x=0..9`) & Right (`x=87..96`) ---
    for ax0, ax1 in ((0, 9), (87, 96)):
        cv.outline_box(ax0, 14, ax1, 43, c("stone", 4), c("stone", 1), hi=c("stone", 6))
        for ay in (20, 27, 34):
            cv.hline(ax0 + 1, ax1 - 1, ay, c("stone", 2))

    # --- Walkable Arched Wooden Plank Deck + Exposed Curved Red/Timber Arch Ribs (`x=6..90`) ---
    for x in range(6, 90):
        lift = arch_lift(x)
        y_deck_top = 18 - lift
        y_deck_bot = 35 - lift

        # Walkable cedar/floorwood plank deck (`17px` clear 3/4 tread depth)
        is_seam = (x % 4 == 0)
        is_cleat = (x % 8 == 4)
        for y in range(y_deck_top, y_deck_bot):
            if is_seam:
                cv.px(x, y, c("wood", 2))
            elif is_cleat and (y_deck_top + 2 <= y <= y_deck_bot - 3):
                cv.px(x, y, c("cedar", 5))
            else:
                shade = 4 if y < (y_deck_top + y_deck_bot) // 2 else 3
                cv.px(x, y, c("cedar", shade))

        # Exposed curved vermilion bridge side beam (`桁` keta) & dark timber arch underside (`y_deck_bot .. y_deck_bot+7`)
        cv.px(x, y_deck_bot, c("red", 1))
        cv.px(x, y_deck_bot + 1, c("red", 4))
        cv.px(x, y_deck_bot + 2, c("red", 3))
        cv.px(x, y_deck_bot + 3, c("red", 1))
        cv.px(x, y_deck_bot + 4, c("darkwood", 2))
        cv.px(x, y_deck_bot + 5, c("darkwood", 0))

    # Curved timber support struts beneath arch near piers
    for sx in (14, 24, 71, 81):
        sl = arch_lift(sx)
        cv.rect(sx - 1, 39 - sl, sx + 2, 44, c("darkwood", 2))
        cv.vline(sx - 1, 39 - sl, 44, c("darkwood", 4))

    # --- North (Far) Vermilion Lacquered Railing (`kouran`) & Golden `Giboshi` Caps ---
    post_xs = [8, 24, 40, 55, 71, 87]
    for x in range(7, 89):
        lift = arch_lift(x)
        yn = 18 - lift
        # Top rounded `hoko-gi` handrail (`yn-8..yn-6`) & middle `hirageta` rail (`yn-4..yn-3`)
        cv.px(x, yn - 8, c("red", 1))
        cv.px(x, yn - 7, c("red", 5))
        cv.px(x, yn - 6, c("red", 3))
        cv.px(x, yn - 4, c("red", 4))
        cv.px(x, yn - 3, c("red", 2))
        cv.px(x, yn - 1, c("darkwood", 1))
        if x % 6 == 0:
            cv.vline(x, yn - 6, yn, c("red", 2))

    for px in post_xs:
        yn = 18 - arch_lift(px)
        cv.rect(px - 1, yn - 9, px + 2, yn, c("red", 3))
        cv.vline(px - 1, yn - 9, yn, c("red", 4))
        cv.vline(px + 1, yn - 9, yn, c("red", 1))
        # Gleaming bronze-gold `giboshi` jewel onion cap!
        cv.hline(px - 1, px + 2, yn - 10, c("yellow", 2))
        cv.hline(px - 1, px + 2, yn - 11, c("yellow", 4))
        cv.px(px, yn - 12, c("yellow", 5))

    # --- South (Near) Vermilion Lacquered Railing & Golden `Giboshi` Caps ---
    for x in range(7, 89):
        lift = arch_lift(x)
        ys = 35 - lift
        cv.px(x, ys - 8, c("red", 1))
        cv.px(x, ys - 7, c("red", 5))
        cv.px(x, ys - 6, c("red", 3))
        cv.px(x, ys - 4, c("red", 4))
        cv.px(x, ys - 3, c("red", 2))
        if x % 6 == 0:
            cv.vline(x, ys - 6, ys, c("red", 3))

    for px in post_xs:
        ys = 35 - arch_lift(px)
        cv.rect(px - 1, ys - 9, px + 2, ys + 1, c("red", 3))
        cv.vline(px - 1, ys - 9, ys + 1, c("red", 5))
        cv.vline(px + 1, ys - 9, ys + 1, c("red", 1))
        cv.hline(px - 1, px + 2, ys - 10, c("yellow", 2))
        cv.hline(px - 1, px + 2, ys - 11, c("yellow", 4))
        cv.px(px, ys - 12, c("yellow", 5))

    cv.drop_shadow(0, 43, 11, 46, c("kuro", 0))
    cv.drop_shadow(85, 43, 96, 46, c("kuro", 0))
    return cv


def build_hinomi_watchtower() -> Canvas:
    """16. `se-f18-str-hinomi-watchtower` (3x5, 48x80): Edo fire-lookout timber lattice tower with bronze alarm bell & ladder."""
    cv = Canvas(3, 5)

    def bresenham(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            cv.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    # --- Tapered 4-Legged Timber Lattice Tower (`y=24..74`, flaring `x=15..33` -> `x=8..40`) ---
    # Stone corner foundation plinths (`tsuka-ishi`)
    for sx in (6, 12, 32, 38):
        sy = 71 if sx in (12, 32) else 74
        cv.outline_box(sx, sy, sx + 5, sy + 4, c("stone", 4), c("stone", 1), hi=c("stone", 6))

    # Back pair of tapered timber legs (darker for 3D depth)
    for y in range(24, 72):
        t = (y - 24) / 48.0
        blx = int(round(17 - 3.5 * t))
        brx = int(round(30 + 3.5 * t))
        cv.rect(blx, y, blx + 2, y + 1, c("darkwood", 2))
        cv.rect(brx, y, brx + 2, y + 1, c("darkwood", 2))

    # Back & side diagonal X-braces (`darkwood` 3)
    tiers = [(25, 37), (37, 49), (49, 61), (61, 73)]
    for ty0, ty1 in tiers:
        t0 = (ty0 - 24) / 48.0
        t1 = (ty1 - 24) / 48.0
        lx0, rx0 = int(round(15 - 6.0 * t0)), int(round(32 + 6.0 * t0))
        lx1, rx1 = int(round(15 - 6.0 * t1)), int(round(32 + 6.0 * t1))
        # Crisp wooden X-bracing with transparent air in the triangles!
        bresenham(lx0 + 1, ty0, rx1 - 1, ty1, c("wood", 3))
        bresenham(lx0 + 1, ty0 + 1, rx1 - 1, ty1 + 1, c("darkwood", 1))
        bresenham(rx0 - 1, ty0, lx1 + 1, ty1, c("wood", 4))
        bresenham(rx0 - 1, ty0 + 1, lx1 + 1, ty1 + 1, c("darkwood", 1))
        # Horizontal `nuki` cross-beams
        cv.hline(lx1, rx1 + 2, ty1, c("wood", 4))
        cv.hline(lx1, rx1 + 2, ty1 + 1, c("darkwood", 1))

    # Front pair of heavy tapered timber posts (`wood` 4..5 + `darkwood` 0 outline)
    for y in range(24, 75):
        t = (y - 24) / 50.0
        flx = int(round(15 - 6.5 * t))
        frx = int(round(31 + 6.5 * t))
        cv.px(flx, y, c("darkwood", 0))
        cv.px(flx + 1, y, c("cedar", 4))
        cv.px(flx + 2, y, c("wood", 3))
        cv.px(frx, y, c("wood", 4))
        cv.px(frx + 1, y, c("wood", 2))
        cv.px(frx + 2, y, c("darkwood", 0))

    # Steep Wooden Fire-Watch Ladder climbing up front-right (`x=23..29, y=25..76`)
    cv.vline(23, 25, 76, c("cedar", 5))
    cv.vline(24, 25, 76, c("wood", 2))
    cv.vline(28, 25, 76, c("cedar", 5))
    cv.vline(29, 25, 76, c("wood", 2))
    for ry in range(28, 75, 4):
        cv.hline(24, 28, ry, c("cedar", 5))
        cv.hline(24, 28, ry + 1, c("darkwood", 1))

    # Hanging `火の用心` warning chochin lantern at mid-tower (`x=17, y=46`)
    draw_chochin(cv, 17, 45, red_body=True)

    # --- Top Belfry Platform, Railing, Bronze `Hansho` Alarm Bell & `Kawara` Canopy (`y=3..26`) ---
    # Wooden lookout deck (`x=11..37, y=22..26`)
    cv.outline_box(11, 22, 37, 26, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    # Open belfry posts & bronze `hansho` bell (`x=21..27, y=12..20`)
    cv.rect(13, 11, 15, 22, c("wood", 4))
    cv.rect(33, 11, 35, 22, c("wood", 3))
    # Hanging bronze fire bell (`midori` verdigris + `yellow` bronze gleam!)
    cv.vline(24, 10, 13, c("kuro", 1))
    cv.rect(22, 13, 27, 18, c("midori", 3))
    cv.vline(22, 13, 18, c("midori", 5))
    cv.vline(23, 13, 18, c("yellow", 3))
    cv.hline(21, 28, 18, c("midori", 4))
    cv.hline(21, 28, 19, c("kuro", 1))
    # Wooden mallet (`shumoku`) hung beside bell
    cv.hline(28, 32, 16, c("cedar", 5))

    # Lookout wooden handrail (`y=18..22, x=11..37`)
    cv.hline(11, 37, 18, c("cedar", 5))
    cv.hline(11, 37, 19, c("darkwood", 1))
    for bx in range(13, 36, 4):
        cv.vline(bx, 19, 22, c("wood", 3))

    # Four-hipped `hogyo` kawara roof canopy with bronze finial (`y=3..12, x=10..38`)
    draw_kawara_slope(cv, 12, 4, 36, 12, flare=3, seed=211, ridge=False)
    cv.rect(22, 2, 26, 5, c("kawara", 6))
    cv.px(24, 1, c("yellow", 4))

    cv.drop_shadow(6, 76, 43, 79, c("kuro", 0))
    return cv


def build_vermilion_torii() -> Canvas:
    """17. `se-f18-str-vermilion-torii` (5x4, 80x64): classic Myojin torii with curved kuro kasagi, red pillars & shimenawa."""
    cv = Canvas(5, 4)

    # --- Two Octagonal Carved Stone Pedestals (`kamebara`, left `x=15..27`, right `x=53..65`, `y=52..61`) ---
    for px0 in (15, 53):
        cv.outline_box(px0 + 1, 52, px0 + 11, 55, c("kuro", 3), c("kuro", 0), hi=c("kuro", 5))
        cv.outline_box(px0, 55, px0 + 12, 61, c("stone", 4), c("stone", 1), hi=c("stone", 6))
        cv.rect(px0 + 8, 56, px0 + 11, 60, c("stone", 2))

    # --- Cylindrical Vermilion `Hashira` Pillars (left `x=17..25`, right `x=55..63`, `y=13..53`) ---
    for px0 in (17, 55):
        for y in range(13, 53):
            cv.px(px0, y, c("red", 0))
            cv.px(px0 + 1, y, c("red", 3))
            cv.px(px0 + 2, y, c("red", 5))
            cv.px(px0 + 3, y, c("red", 4))
            cv.px(px0 + 4, y, c("red", 3))
            cv.px(px0 + 5, y, c("red", 2))
            cv.px(px0 + 6, y, c("red", 1))
            cv.px(px0 + 7, y, c("red", 0))
        # Black protective base collar (`nemaki`)
        for y in range(46, 53):
            cv.px(px0, y, c("kuro", 0))
            cv.px(px0 + 1, y, c("kuro", 3))
            cv.px(px0 + 2, y, c("kuro", 4))
            for dx in range(3, 6):
                cv.px(px0 + dx, y, c("kuro", 2))
            cv.px(px0 + 6, y, c("kuro", 1))
            cv.px(px0 + 7, y, c("kuro", 0))

    # --- Secondary Tie-Beam (`Nuki`, `y=22..27, x=9..71`) with Black `Kusabi` Wedges ---
    cv.outline_box(9, 22, 71, 27, c("red", 3), c("red", 0), hi=c("red", 5))
    # Black wooden wedges flanking each pillar
    for wx in (15, 25, 53, 63):
        cv.rect(wx, 21, wx + 2, 23, c("kuro", 1))

    # --- Central `Gakuzuka` Strut & Gold-Framed Calligraphy Plaque (`x=36..44, y=13..25`) ---
    cv.outline_box(36, 13, 44, 25, c("kuro", 1), c("kuro", 0))
    cv.outline_box(37, 14, 43, 23, c("kuro", 2), c("yellow", 4))
    cv.px(40, 16, c("yellow", 5))
    cv.hline(39, 42, 18, c("yellow", 5))
    cv.px(40, 20, c("yellow", 4))

    # --- Curved `Myojin` Top Beam (`Kasagi` in `kuro` + `Shimaki` in `red`, `x=2..78`) ---
    for x in range(2, 78):
        u = abs(x - 39.5) / 37.5
        # Graceful upturned wing tips (`sorimashi`) at outer thirds
        lift = int(round(4.5 * ((max(0.0, u - 0.45) / 0.55) ** 1.7)))
        yk = 7 - lift
        # Black copper/kawara-sheathed `kasagi` top beam (5px tall, 3/4 top bevel visible!)
        cv.px(x, yk, c("kuro", 0))
        cv.px(x, yk + 1, c("kuro", 5))
        cv.px(x, yk + 2, c("kuro", 3))
        cv.px(x, yk + 3, c("kuro", 2))
        cv.px(x, yk + 4, c("kuro", 0))
        # Vermilion `shimaki` sub-beam right below kasagi (`x=5..75`)
        if 5 <= x < 75:
            cv.px(x, yk + 5, c("red", 5))
            cv.px(x, yk + 6, c("red", 3))
            cv.px(x, yk + 7, c("red", 1))

    # --- Sacred Twisted Straw `Shimenawa` Rope + 4 White `Shide` Streamers (`x=25..55, y=15..21`) ---
    for x in range(25, 55):
        sag = 1 if 32 <= x <= 48 else 0
        sy = 16 + sag
        braid = (x // 2) % 2
        cv.px(x, sy, c("straw", 5 if braid == 0 else 3))
        cv.px(x, sy + 1, c("straw", 3 if braid == 0 else 2))
    # Tapered shimenawa tassels & white lightning-fold `shide` paper strips
    for sx in (29, 35, 45, 51):
        cv.px(sx, 18, c("white", 6))
        cv.px(sx - 1, 19, c("white", 6))
        cv.px(sx, 20, c("white", 6))
        cv.px(sx + 1, 21, c("white", 5))

    # Contact shadows only around the two stone pedestals (keeping central archway 100% transparent!)
    cv.drop_shadow(14, 60, 29, 63, c("kuro", 0))
    cv.drop_shadow(52, 60, 67, 63, c("kuro", 0))
    return cv


def build_daimyo_kago() -> Canvas:
    """18. `se-f18-prop-daimyo-kago` (4x2, 64x32): black-and-gold lacquered daimyo palanquin with carrying pole & bamboo blinds."""
    cv = Canvas(4, 2)

    # --- Long Heavy Lacquered Carrying Pole (`Nagae`, `x=2..62, y=5..9`) ---
    cv.outline_box(2, 5, 62, 9, c("kuro", 2), c("kuro", 0), hi=c("kuro", 5))
    # Ornate engraved gold `kanagu` metal end-caps & bearer shoulder bindings
    for gx0 in (2, 10, 51, 59):
        cv.rect(gx0, 5, gx0 + 3, 9, c("yellow", 4))
        cv.hline(gx0, gx0 + 3, 5, c("yellow", 5))
        cv.hline(gx0, gx0 + 3, 8, c("yellow", 2))
    # Iron/gold suspension brackets gripping cabin roof (`x=21, 42`)
    for bx in (21, 42):
        cv.rect(bx, 5, bx + 2, 11, c("yellow", 3))
        cv.px(bx, 6, c("yellow", 5))

    # --- Enclosed Black-and-Gold `Urushi` Lacquered Palanquin Cabin (`x=17..47, y=9..28`) ---
    # 3/4 arched lacquer roof top (`y=9..14, x=18..46`)
    cv.outline_box(18, 9, 46, 14, c("kuro", 3), c("kuro", 0), hi=c("kuro", 5))
    cv.hline(19, 45, 11, c("yellow", 3))  # gold roof rib
    # Cabin walls (`x=17..47, y=13..28`) with vermilion lacquer trim & golden corner fittings
    cv.outline_box(17, 13, 47, 28, c("kuro", 1), c("kuro", 0))
    # 3/4 side wall visible on left (`x=17..23`, sunlit) & front long wall (`x=23..47`)
    cv.rect(18, 14, 23, 27, c("kuro", 3))
    cv.vline(23, 13, 28, c("red", 3))
    cv.hline(18, 46, 14, c("red", 3))
    cv.hline(18, 46, 26, c("red", 2))

    # Golden clan `mon` crests on front & side lacquer panels (`x=20, 27, 43`)
    for mx, my in ((20, 20), (26, 21), (43, 21)):
        cv.rect(mx - 1, my - 1, mx + 2, my + 2, c("yellow", 4))
        cv.px(mx, my, c("yellow", 5))

    # Central sliding `hikido` window (`x=29..40, y=15..25`) with half-rolled `sudare` bamboo blinds!
    cv.outline_box(29, 15, 41, 25, c("red", 2), c("yellow", 3))
    # Crimson silk armrest & interior visible in lower half (`y=21..24`)
    cv.rect(30, 21, 40, 24, c("red", 3))
    cv.hline(31, 39, 22, c("red", 4))
    # Fine horizontal `sudare` bamboo blind slats in upper half (`y=16..21`) + red silk tassels
    for sy in range(16, 21):
        cv.hline(30, 40, sy, c("straw", 4 if sy % 2 == 0 else 2))
    cv.vline(33, 16, 22, c("red", 4))
    cv.vline(36, 16, 22, c("red", 4))

    # Golden corner `kanagu` brackets & twin resting skids (`y=27..30`)
    for cx_k in (17, 23, 46):
        cv.px(cx_k, 13, c("yellow", 4))
        cv.px(cx_k, 27, c("yellow", 3))
    cv.outline_box(15, 27, 49, 30, c("darkwood", 3), c("darkwood", 0), hi=c("cedar", 4))

    cv.drop_shadow(14, 29, 51, 31, c("kuro", 0))
    return cv


# ==============================================================================
# MAIN ENTRY POINT — VERIFY & PUBLISH ALL 18 PIECES
# ==============================================================================


def main() -> None:
    items = [
        # Part A — 6 Ground Terrains (4x4, 64x64px, place="ground")
        {
            "id": "se-f18-ter-packed-earth",
            "name": "에도 성하마을 다진 흙바탕",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sengoku-edo", "terrain", "ground", "earth", "road"],
            "description": "성하마을 거리와 마당에 깔리는 차분하고 따스한 다진 흙바탕 심리스 지형",
            "canvas": build_ter_packed_earth(),
        },
        {
            "id": "se-f18-ter-moat-water",
            "name": "성곽 해자 푸른 물",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["sengoku-edo", "terrain", "ground", "water", "moat"],
            "description": "성곽 이시가키 아래 잔잔하게 일렁이는 깊고 푸른 해자 물결 심리스 지형",
            "canvas": build_ter_moat_water(),
        },
        {
            "id": "se-f18-ter-castle-cobble",
            "name": "성곽 자연석 포장길",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sengoku-edo", "terrain", "ground", "cobble", "castle"],
            "description": "불규칙한 다각형 자연석을 맞물려 깐 전국시대 성곽 이시다타미 포장길",
            "canvas": build_ter_castle_cobble(),
        },
        {
            "id": "se-f18-ter-moss-garden",
            "name": "다실 정원 이끼 잔디",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sengoku-edo", "terrain", "ground", "moss", "garden"],
            "description": "다실 노지(露地) 정원의 부드럽고 촉촉한 스기고케 이끼 융단 지형",
            "canvas": build_ter_moss_garden(),
        },
        {
            "id": "se-f18-ter-white-gravel",
            "name": "가레산스이 백사자갈 마당",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sengoku-edo", "terrain", "ground", "gravel", "zen"],
            "description": "갈퀴로 고요한 물결 무늬(사몬)를 낸 가레산스이 선종 백사자갈 마당",
            "canvas": build_ter_white_gravel(),
        },
        {
            "id": "se-f18-ter-tatami-hall",
            "name": "오히로마 다다미 마루",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["sengoku-edo", "terrain", "ground", "tatami", "indoor"],
            "description": "녹색 비단 헤리(가장자리 천)로 마감해 교차 배치한 오히로마 다다미 바닥",
            "canvas": build_ter_tatami_hall(),
        },
        # Part B — 6 Sengoku / Edo Signature Buildings
        {
            "id": "se-f18-bld-tenshu-keep",
            "name": "천수각 본채 3층 성루",
            "type": "building",
            "w": 8,
            "h": 7,
            "tags": ["sengoku-edo", "building", "castle", "tenshu", "keep"],
            "description": "황금 샤치호코와 치도리 박공, 백회벽, 이시가키 석축과 철장 성문을 갖춘 3층 천수각 본채",
            "canvas": build_tenshu_keep(),
        },
        {
            "id": "se-f18-bld-otemon-gatehouse",
            "name": "오테몬 성문 망루채",
            "type": "building",
            "w": 8,
            "h": 5,
            "tags": ["sengoku-edo", "building", "castle", "gatehouse", "otemon"],
            "description": "양쪽 이시가키 석축 사이 육중한 철장 대문 위에 긴 와타리야구라 망루를 얹은 오테몬 성문채",
            "canvas": build_otemon_gatehouse(),
        },
        {
            "id": "se-f18-bld-kabuki-za",
            "name": "에도 가부키 극장 요세",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["sengoku-edo", "building", "theater", "kabuki", "edo"],
            "description": "지붕 위 야구라 북탑과 배우 그림 간판, 형형색색 노보리 깃발·초롱등·목조 매표소가 있는 가부키 극장",
            "canvas": build_kabuki_za(),
        },
        {
            "id": "se-f18-bld-sento-bathhouse",
            "name": "유야 대중목욕탕",
            "type": "building",
            "w": 7,
            "h": 5,
            "tags": ["sengoku-edo", "building", "bathhouse", "sento", "edo"],
            "description": "곡선 카라하후 현관 박공과 남색 노렌 포렴, 수증기 굴뚝을 갖춘 에도 유야 대중목욕탕",
            "canvas": build_sento_bathhouse(),
        },
        {
            "id": "se-f18-bld-katana-forge",
            "name": "도공 대장간 공방",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["sengoku-edo", "building", "forge", "blacksmith", "katana"],
            "description": "시메나와 금줄이 걸린 출입구와 붉게 타오르는 타타라 화덕 창문, 담금질 물통·숯가마니가 놓인 도공 대장간",
            "canvas": build_katana_forge(),
        },
        {
            "id": "se-f18-bld-kura-storehouse",
            "name": "시로카베 백벽 토장 창고",
            "type": "building",
            "w": 5,
            "h": 5,
            "tags": ["sengoku-edo", "building", "storehouse", "kura", "shikkui"],
            "description": "두꺼운 방화 백회벽과 마름모 줄눈 나마코카베 하단, 육중한 철문을 갖춘 시로카베 토장 창고",
            "canvas": build_kura_storehouse(),
        },
        # Part C — 6 Fortification, Bridge & Street Structures / Props
        {
            "id": "se-f18-str-ishigaki-wall-h",
            "name": "이시가키 성벽 가로 구간",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["sengoku-edo", "structure", "wall", "ishigaki", "castle"],
            "description": "총안구가 뚫린 백회 담장(츠키지베이)을 얹은 전국시대 이시가키 성벽 가로 구간",
            "canvas": build_ishigaki_wall_h(),
        },
        {
            "id": "se-f18-str-ishigaki-wall-v",
            "name": "이시가키 성벽 세로 구간",
            "type": "structure",
            "w": 2,
            "h": 4,
            "tags": ["sengoku-edo", "structure", "wall", "ishigaki", "castle"],
            "description": "기와 지붕 담장과 상부 무샤바시리 순찰 통로가 보이는 이시가키 성벽 세로 구간",
            "canvas": build_ishigaki_wall_v(),
        },
        {
            "id": "se-f18-str-taiko-bridge-h",
            "name": "주홍 난간 반달 목교",
            "type": "structure",
            "w": 6,
            "h": 3,
            "tags": ["sengoku-edo", "structure", "bridge", "taiko", "shrine"],
            "description": "황금 기보시 난간 기둥머리와 주홍 옻칠 아치 난간, 보행 가능한 나무 상판을 갖춘 반달 다이코바시 목교",
            "canvas": build_taiko_bridge_h(),
        },
        {
            "id": "se-f18-str-hinomi-watchtower",
            "name": "화재 감시 망루 히노미야구라",
            "type": "structure",
            "w": 3,
            "h": 5,
            "tags": ["sengoku-edo", "structure", "watchtower", "yagura", "edo"],
            "description": "청동 반종(한쇼)과 사다리, 초롱등을 매단 에도 거리 화재 감시 목조 격자 망루",
            "canvas": build_hinomi_watchtower(),
        },
        {
            "id": "se-f18-str-vermilion-torii",
            "name": "대형 주홍 신사 도리이",
            "type": "structure",
            "w": 5,
            "h": 4,
            "tags": ["sengoku-edo", "structure", "torii", "shrine", "gate"],
            "description": "검은 곡선 카사기 상인방과 금테 현판, 시메나와 금줄이 드리워진 주홍 묘진 신사 도리이",
            "canvas": build_vermilion_torii(),
        },
        {
            "id": "se-f18-prop-daimyo-kago",
            "name": "다이묘 행차 가마",
            "type": "prop",
            "w": 4,
            "h": 2,
            "tags": ["sengoku-edo", "prop", "palanquin", "kago", "daimyo"],
            "description": "검은 옻칠과 황금 가문 장식, 긴 가마채와 대나무 발(스다레) 창을 갖춘 다이묘 행차 가마",
            "canvas": build_daimyo_kago(),
        },
    ]

    verify_and_publish("a02", "sengoku-edo", items)


if __name__ == "__main__":
    main()
