#!/usr/bin/env python3
"""Worker W14 — `hunter-gate` Terrains (6x 4x4 seamless low-contrast) & Dimensional Rift Gates (6x).

Produces 12 strict `fable-city.json` 3/4 pixel-art assets via `_pal.py` and writes `/tmp/preview_w14.png` (3x).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from _pal import RAMPS, TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402
from objectgen_v2.palette import verify_sprite  # noqa: E402


# ---------------------------------------------------------------------------
# Helpers for crisp 3/4 pixel sculpting & toroidal (mod 64) ground synthesis
# ---------------------------------------------------------------------------

def _hash2(x: int, y: int, seed: int = 17) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    v = ((v >> 13) ^ v) * 1274126177
    return (v ^ (v >> 16)) & 0xFFFF


def _line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int], thick: int = 1) -> None:
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = round(x0 + (x1 - x0) * i / steps)
        y = round(y0 + (y1 - y0) * i / steps)
        if thick <= 1:
            cv.px(x, y, col)
        else:
            r0 = -(thick // 2)
            r1 = r0 + thick
            cv.rect(x + r0, y + r0, x + r1, y + r1, col)


def _poly_fill(cv: Canvas, pts: list[tuple[float, float]], col: tuple[int, int, int, int]) -> None:
    ys = [p[1] for p in pts]
    y_min = max(0, int(math.floor(min(ys))))
    y_max = min(cv.h - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y_min, y_max + 1):
        py = y + 0.5
        xs: list[float] = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= py < y2) or (y2 <= py < y1):
                xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[k] - 0.5)))
            xb = min(cv.w, int(math.floor(xs[k + 1] + 0.5)) + 1)
            for x in range(xa, xb):
                cv.px(x, y, col)


# ===========================================================================
# PART 1 — 6 Seamless 4x4 (64x64) Low-Contrast Terrains (`place="ground"`)
# ===========================================================================

def make_plaza_granite() -> Canvas:
    """hg-ter-plaza-granite: 헌터 협회 광장 화강석 바닥 (ONLY lane[0..4], 8px courses, dL <= 14)."""
    cv = Canvas(4, 4, c("lane", 2))
    for y in range(64):
        row = y // 8
        ry = y % 8
        is_trim_row = row in (0, 4)
        slab_w = 8 if is_trim_row else 16
        off = 0 if is_trim_row else ((row % 2) * 8)
        for x in range(64):
            sx = (x + off) % 64
            slab_i = sx // slab_w
            rx = sx % slab_w
            h = _hash2(slab_i, row, 11)
            base_idx = 3 if ((slab_i + row) % 3 == 0 or is_trim_row) else 2

            if ry == 7:
                # Soft 1-step horizontal mortar with crisp T-junction anchor
                col = c("lane", 0 if rx in (0, slab_w - 1) else 1)
            elif rx == 0:
                col = c("lane", 1)
            elif ry == 0 and 2 <= rx <= slab_w - 3 and ((rx + h) % 3 != 0):
                # Partial top-left specular bevel (~6-7% of total pixels)
                col = c("lane", 4)
            else:
                col = c("lane", base_idx)
            cv.px(x, y, col)

    # Subtle clustered mineral granite speckles (2x1 / 3x1 runs, strictly lane[2..3])
    for row in range(8):
        for k in range(4):
            gx = (k * 16 + row * 7 + 3) % 64
            gy = row * 8 + 3 + ((k + row) % 3)
            tone = 3 if (k + row) % 2 == 0 else 2
            for dx in range(3):
                px = (gx + dx) % 64
                if gy % 8 not in (0, 7):
                    cv.px(px, gy, c("lane", tone))
    return cv


def make_city_asphalt() -> Canvas:
    """hg-ter-city-asphalt: 도심 통제 구역 아스팔트 도로 (ONLY tarmac[1..4], dL <= 14.4)."""
    cv = Canvas(4, 4, c("tarmac", 2))
    # Subtle rolled-asphalt compaction bands (wheel-track wear & crown)
    for y in range(64):
        for x in range(64):
            # Periodic coarse block field (4x2 cells -> mod 64 seamless)
            bx = (x // 4) % 16
            by = (y // 2) % 32
            h = _hash2(bx, by, 29)
            band = (y in range(10, 22)) or (y in range(42, 54))
            if band and (h % 5 in (0, 1)):
                idx = 1
            elif not band and (h % 6 == 0):
                idx = 3
            else:
                idx = 2
            cv.px(x, y, c("tarmac", idx))

    # 2-4px horizontal aggregate runs (tarmac[3] & sparse sunlit tarmac[4] buffered in tarmac[3])
    for i in range(44):
        ax = (_hash2(i, 3, 41)) % 64
        ay = (_hash2(i, 9, 41)) % 64
        run = 3 + (i % 2)
        for dx in range(run):
            cv.px((ax + dx) % 64, ay, c("tarmac", 3))
        if i % 4 == 0:
            cv.px((ax + 1) % 64, ay, c("tarmac", 4))
            cv.px((ax + 2) % 64, ay, c("tarmac", 4))

    # Seamless tar-sealed hairline road crack wrapping (x=0..63, y periodic mod 64)
    crack_offsets = [
        0, 0, 1, 1, 1, 2, 2, 3, 3, 3, 2, 2, 1, 1, 1, 2,
        2, 3, 4, 4, 4, 3, 3, 2, 2, 1, 1, 0, 0, -1, -1, -1,
        -2, -2, -2, -1, -1, 0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0,
        -1, -1, -2, -2, -1, -1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0,
    ]
    for x in range(64):
        cy = (28 + crack_offsets[x]) % 64
        cv.px(x, cy, c("tarmac", 1))
        if x % 3 != 0:
            cv.px(x, (cy + 1) % 64, c("tarmac", 3))
    return cv


def make_abyss_slate() -> Canvas:
    """hg-ter-abyss-slate: 차원 던전 내부 암회색 현무암 판석 (ONLY tarmac[0..3], dL <= 14)."""
    cv = Canvas(4, 4, c("tarmac", 1))
    # Irregular-yet-periodic cleaved basalt block widths summing to 64px
    row_spans = [
        [0, 18, 34, 48, 64],
        [0, 12, 30, 44, 64],
        [0, 20, 36, 52, 64],
        [0, 14, 28, 46, 64],
        [0, 16, 34, 50, 64],
        [0, 10, 26, 44, 64],
        [0, 18, 32, 50, 64],
        [0, 12, 28, 46, 64],
    ]
    for y in range(64):
        row = y // 8
        ry = y % 8
        cuts = row_spans[row]
        off = (row * 8) % 64
        for x in range(64):
            sx = (x + off) % 64
            bi = 0
            for k in range(len(cuts) - 1):
                if cuts[k] <= sx < cuts[k + 1]:
                    bi = k
                    break
            x0, x1 = cuts[bi], cuts[bi + 1]
            rx = sx - x0
            bw = x1 - x0
            slab_tone = 2 if ((bi + row) % 2 == 0) else 1

            # Cleaved diagonal corner notch + mortar fissure in tarmac[0]
            if ry == 7 or rx == 0 or (ry == 6 and rx in (0, bw - 1)) or (ry == 0 and rx == bw - 1):
                col = c("tarmac", 0)
            elif ry == 0 and 2 <= rx <= bw - 3:
                col = c("tarmac", 3)
            elif ry == 1 and 2 <= rx <= 5 and slab_tone == 2:
                col = c("tarmac", 3)
            else:
                col = c("tarmac", slab_tone)
            cv.px(x, y, col)

    # Subtle internal laminar step lines inside larger basalt slabs
    for row in range(8):
        off = (row * 8) % 64
        cuts = row_spans[row]
        for bi in (0, 2):
            mid_x = cuts[bi] + 4
            for dx in range(6):
                px = (mid_x + dx - off) % 64
                py = row * 8 + 4
                cv.px(px, py, c("tarmac", 2))
                cv.px(px, py - 1, c("tarmac", 1))
    return cv


def make_mana_cavern() -> Canvas:
    """hg-ter-mana-cavern: 마정석 광산 청회색 암반 바닥 (ONLY tile[1..3], dL <= 18, adj <= 2.8)."""
    # Angular cleaved slate bedrock strata (stepped rock ledges, zero oval pills; tile[1] buffered from tile[3]).
    grid = [[2 for _ in range(64)] for _ in range(64)]

    # 6 stepped geological strata courses wrapping seamlessly mod 64 in X & Y
    strata_y = [
        [9, 9, 10, 10, 11, 11, 10, 10, 9, 8, 8, 9, 10, 10, 9, 9],
        [20, 21, 21, 22, 22, 21, 20, 20, 19, 19, 20, 21, 21, 20, 20, 20],
        [31, 31, 30, 30, 31, 32, 32, 33, 32, 31, 31, 30, 30, 31, 32, 31],
        [42, 43, 43, 42, 41, 41, 42, 43, 44, 43, 42, 42, 43, 43, 42, 42],
        [53, 52, 52, 53, 54, 54, 53, 52, 52, 53, 54, 53, 52, 52, 53, 53],
    ]
    # Add a 6th wrap-around ledge around y=62/0
    strata_y.append([63, 63, 0, 0, 63, 62, 62, 63, 0, 0, 63, 63, 62, 62, 63, 63])

    for li, ledge in enumerate(strata_y):
        for bx in range(16):
            ly = ledge[bx]
            for dx in range(4):
                x = (bx * 4 + dx) % 64
                # 2px dark step shadow under the cleaved rock lip (tile[1])
                grid[ly % 64][x] = 1
                grid[(ly + 1) % 64][x] = 1
                # Broad cleaved sunlit slate terrace 3..6px below the upper crevice (tile[3])
                if (bx + li) % 3 != 0:
                    for ty in range(3, 6):
                        grid[(ly + ty) % 64][x] = 3

    # Stepped vertical/diagonal fracture seams in tile[1] breaking up long ledges
    for li, vx0 in enumerate((14, 38, 54, 26, 46, 8)):
        base_y = li * 10 + 2
        for dy in range(7):
            gx = (vx0 + (dy // 2)) % 64
            gy = (base_y + dy) % 64
            grid[gy][gx] = 1
            grid[gy][(gx + 1) % 64] = 1

    # Strictly enforce 1px tile[2] buffer between tile[1] and tile[3] (toroidal 8-neighbors)
    for y in range(64):
        for x in range(64):
            if grid[y][x] == 1:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = (y + dy) % 64, (x + dx) % 64
                        if grid[ny][nx] == 3:
                            grid[ny][nx] = 2

    cv = Canvas(4, 4)
    for y in range(64):
        for x in range(64):
            cv.px(x, y, c("tile", grid[y][x]))
    return cv


def make_void_fissure() -> Canvas:
    """hg-ter-void-fissure: 심연 마기 액체 해자 (ONLY navy[1..3], passage='blocked')."""
    # Crisp Beodeul-style sinuous horizontal liquid-mana currents & twin spiral eddies (zero cow-spot blobs!)
    grid = [[2 for _ in range(64)] for _ in range(64)]
    tau = 2.0 * math.pi

    for y in range(64):
        for x in range(64):
            # Horizontal-biased sinuous dark-mana wave currents (4 wave periods per 64px vertically)
            phase = (y / 16.0) * tau + 0.85 * math.sin((x / 32.0) * tau + (y / 64.0) * tau)
            s = math.sin(phase)
            if s < -0.52:
                grid[y][x] = 1
            elif s > 0.58 and ((x // 4 + y // 8) % 3 != 0):
                grid[y][x] = 3

    # Carve two crisp pixel-stepped abyssal vortex spirals (centered at (20, 20) & (52, 52))
    for vcx, vcy in ((20, 20), (52, 52)):
        for y in range(vcy - 11, vcy + 12):
            for x in range(vcx - 14, vcx + 15):
                dx = (x - vcx) / 13.0
                dy = (y - vcy) / 10.0
                r = math.hypot(dx, dy)
                if r <= 1.0:
                    ang = math.atan2(dy, dx)
                    arm = math.sin(2.0 * ang + 6.5 * r)
                    gx, gy = x % 64, y % 64
                    if r < 0.28:
                        grid[gy][gx] = 1
                    elif arm > 0.48:
                        grid[gy][gx] = 3
                    elif arm < -0.45:
                        grid[gy][gx] = 1
                    else:
                        grid[gy][gx] = 2

    # Enforce 4-neighbor navy[2] transition buffer between navy[1] & navy[3]
    for y in range(64):
        for x in range(64):
            if grid[y][x] == 3:
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if grid[(y + dy) % 64][(x + dx) % 64] == 1:
                        grid[y][x] = 2
                        break

    cv = Canvas(4, 4)
    for y in range(64):
        for x in range(64):
            cv.px(x, y, c("navy", grid[y][x]))
    return cv


def make_guild_marble() -> Canvas:
    """hg-ter-guild-marble: 협회 본부 백색 대리석 실내 타일 (ONLY coolwhite[3..5], dL <= 12)."""
    cv = Canvas(4, 4, c("coolwhite", 4))
    for ty in range(4):
        for tx in range(4):
            ox, oy = tx * 16, ty * 16
            # Fine 1px silver-grey marble grout lines
            cv.hline(ox, ox + 16, oy + 15, c("coolwhite", 3))
            cv.vline(ox + 15, oy, oy + 16, c("coolwhite", 3))
            # Subtle corner diamond pin at tile intersections
            cv.px(ox + 14, oy + 14, c("coolwhite", 3))
            cv.px(ox, oy + 14, c("coolwhite", 3))
            cv.px(ox + 14, oy, c("coolwhite", 3))

            # Top-left polished marble specular gleam (coolwhite[5])
            cv.hline(ox + 1, ox + 12, oy + 1, c("coolwhite", 5))
            cv.hline(ox + 1, ox + 8, oy + 2, c("coolwhite", 5))
            cv.vline(ox + 1, oy + 1, oy + 10, c("coolwhite", 5))
            if (tx + ty) % 2 == 0:
                # Soft diagonal reflection band across polished slab
                for k in range(7):
                    cv.rect(ox + 3 + k, oy + 8 - k, ox + 5 + k, oy + 10 - k, c("coolwhite", 5))

            # Delicate natural diagonal marble veins (coolwhite[3])
            if (tx * 3 + ty) % 2 == 0:
                vx, vy = ox + 3, oy + 12
                for step in range(8):
                    cv.px(vx + step, vy - (step * 3) // 4, c("coolwhite", 3))
            else:
                vx, vy = ox + 5, oy + 4
                for step in range(7):
                    cv.px(vx + step, vy + (step * 2) // 3, c("coolwhite", 3))
    return cv


# ===========================================================================
# PART 2 — 6 Hunter-Gate Structures, Vehicles & Props
# ===========================================================================

def _draw_crystal_spire(
    cv: Canvas,
    bx: int,
    by: int,
    w: int,
    h: int,
    tilt: int,
    ramp_dark: str,
    ramp_main: str,
    ramp_hi: str,
) -> None:
    """Sculpt a faceted 3/4 crystal obelisk with sunlit top-left bevel & dark right shadow face."""
    tx = bx + w // 2 + tilt
    ty = by - h
    left_pts = [(tx, ty), (bx + w // 2, by - 2), (bx, by - 5), (bx + max(1, tilt // 2), by - h * 0.68)]
    right_pts = [(tx, ty), (bx + w - max(0, -tilt // 2), by - h * 0.62), (bx + w, by - 4), (bx + w // 2, by - 2)]
    top_bevel = [(tx, ty), (bx + max(1, tilt // 2), by - h * 0.68), (bx + w // 2, by - h * 0.56), (bx + w - max(0, -tilt // 2), by - h * 0.62)]

    _poly_fill(cv, left_pts, c(ramp_main, 3))
    _poly_fill(cv, right_pts, c(ramp_dark, 1))
    _poly_fill(cv, top_bevel, c(ramp_hi, 4))

    # Crisp material-colored outer edges & bright central ridge
    _line(cv, tx, ty, bx + max(1, tilt // 2), int(by - h * 0.68), c(ramp_dark, 0))
    _line(cv, bx + max(1, tilt // 2), int(by - h * 0.68), bx, by - 5, c(ramp_dark, 0))
    _line(cv, bx, by - 5, bx + w // 2, by - 2, c(ramp_dark, 0))
    _line(cv, tx, ty, bx + w - max(0, -tilt // 2), int(by - h * 0.62), c(ramp_dark, 0))
    _line(cv, bx + w - max(0, -tilt // 2), int(by - h * 0.62), bx + w, by - 4, c(ramp_dark, 0))
    _line(cv, bx + w, by - 4, bx + w // 2, by - 2, c(ramp_dark, 0))
    # Specular crystal ridge
    _line(cv, tx, ty + 1, bx + w // 2, int(by - h * 0.55), c(ramp_hi, 5))
    _line(cv, bx + w // 2, int(by - h * 0.55), bx + w // 2, by - 3, c(ramp_main, 4))


def make_red_gate_srank() -> Canvas:
    """hg-str-red-gate-srank (6x6 = 96x96): S급 진홍 차원 균열 대게이트."""
    cv = Canvas(6, 6)

    # 1. Ground contact shadow & shattered city asphalt crater base (y=62..93)
    cv.ellipse_fill(49, 80, 42, 13, c("asphalt", 0))
    cv.ellipse_fill(48, 78, 39, 12, c("asphalt", 1))
    # Glowing crimson magma-mana fissures under torn asphalt
    cv.ellipse_fill(48, 76, 31, 9, c("maple", 2))
    for ang_deg in (15, 48, 132, 165, 202, 245, 295, 338):
        rad = math.radians(ang_deg)
        x1 = int(48 + math.cos(rad) * 36)
        y1 = int(76 + math.sin(rad) * 11)
        _line(cv, 48, 76, x1, y1, c("red", 3), thick=2)
        _line(cv, 48, 76, int(48 + math.cos(rad) * 26), int(76 + math.sin(rad) * 8), c("orange", 4), thick=1)

    # Upheaved 3/4 asphalt & concrete slabs around crater rim (top plane + dark front edge)
    slabs = [
        [(7, 77), (22, 72), (27, 78), (11, 83)],
        [(16, 84), (34, 80), (38, 87), (20, 91)],
        [(58, 81), (77, 77), (82, 85), (62, 89)],
        [(70, 72), (88, 76), (84, 83), (67, 78)],
        [(39, 84), (56, 84), (58, 90), (37, 90)],
    ]
    for pts in slabs:
        bot = [(x, y + 4) for (x, y) in pts]
        _poly_fill(cv, [pts[2], pts[3], bot[3], bot[2]], c("asphalt", 0))
        _poly_fill(cv, [pts[1], pts[2], bot[2], bot[1]], c("asphalt", 1))
        _poly_fill(cv, pts, c("pavement", 3))
        _line(cv, int(pts[0][0]), int(pts[0][1]), int(pts[1][0]), int(pts[1][1]), c("pavement", 4))

    # Yellow road line fragment on broken left slab for instant "city street" read!
    _line(cv, 11, 78, 22, 75, c("yellow", 3), thick=2)

    # 2. Outer jagged reality-tear silhouette & obsidian portal rim (cx=48, cy=44)
    cv.ellipse_fill(48, 45, 29, 35, c("ink", 0))
    cv.ellipse_fill(48, 45, 26, 32, c("maple", 1))
    # Jagged rift spikes tearing into space around crown
    crown_spikes = [
        [(48, 3), (43, 15), (53, 15)],
        [(31, 9), (33, 22), (41, 16)],
        [(65, 9), (55, 16), (63, 22)],
        [(18, 24), (25, 33), (29, 24)],
        [(78, 24), (67, 24), (71, 33)],
    ]
    for sp in crown_spikes:
        _poly_fill(cv, sp, c("maple", 0))
        _line(cv, int(sp[0][0]), int(sp[0][1]), int(sp[1][0]), int(sp[1][1]), c("red", 3))

    # 3. Warped S-Rank Space-Time Crimson Vortex (spiral arms in polar coords)
    cx, cy = 48.0, 45.0
    for y in range(13, 78):
        for x in range(20, 77):
            dx = (x - cx) / 24.0
            dy = (y - cy) / 30.0
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue
            theta = math.atan2(dy, dx)
            swirl = math.sin(3.0 * theta + 7.5 * r - 1.2)
            if r < 0.14:
                col = c("ink", 0)  # Singularity void pupil
            elif r < 0.24:
                col = c("yellow", 5) if swirl > -0.3 else c("orange", 4)
            elif r < 0.42:
                col = c("orange", 4) if swirl > 0.15 else (c("red", 4) if swirl > -0.35 else c("maple", 2))
            elif r < 0.68:
                col = c("red", 4) if swirl > 0.35 else (c("red", 2) if swirl > -0.2 else c("maple", 1))
            elif r < 0.88:
                col = c("red", 2) if swirl > 0.3 else (c("maple", 1) if swirl > -0.3 else c("ink", 0))
            else:
                col = c("maple", 0) if swirl > 0.0 else c("ink", 0)
            cv.px(x, y, col)

    # 4. Flanking Dark-Crimson Mana Crystal Pillars (3/4 faceted obelisks)
    _draw_crystal_spire(cv, 10, 77, 15, 52, -4, "maple", "red", "red")
    _draw_crystal_spire(cv, 71, 77, 15, 52, 4, "maple", "red", "red")
    _draw_crystal_spire(cv, 18, 82, 11, 34, -2, "ink", "maple", "red")
    _draw_crystal_spire(cv, 67, 82, 11, 34, 2, "ink", "maple", "red")
    _draw_crystal_spire(cv, 5, 82, 8, 22, -3, "maple", "red", "orange")
    _draw_crystal_spire(cv, 83, 82, 8, 22, 3, "maple", "red", "orange")

    # 5. Levitating Asphalt & Crimson-Lit Rock Debris around upper rift
    debris = [
        (8, 18, 9, 6),
        (15, 36, 7, 5),
        (80, 15, 9, 6),
        (79, 38, 7, 5),
        (24, 7, 6, 4),
        (68, 6, 6, 4),
    ]
    for dx, dy, dw, dh in debris:
        # 3/4 floating rock: top plane stone/pavement, dark body, crimson underglow!
        cv.rect(dx, dy + 2, dx + dw, dy + dh + 2, c("asphalt", 1))
        cv.rect(dx + 1, dy, dx + dw - 1, dy + 3, c("pavement", 3))
        cv.hline(dx + 1, dx + dw - 2, dy, c("pavement", 4))
        cv.hline(dx + 1, dx + dw - 1, dy + dh + 1, c("red", 3))
        cv.px(dx + dw // 2, dy + dh + 2, c("orange", 4))

    # Jagged branching crimson mana lightning forks & floating embers near rift rim
    for pts_bolt in (
        [(16, 26), (20, 21), (19, 18), (25, 15), (27, 19)],
        [(80, 26), (75, 22), (77, 18), (71, 15), (69, 19)],
        [(48, 5), (46, 9), (50, 12), (47, 16)],
    ):
        for bi in range(len(pts_bolt) - 1):
            col_b = c("orange", 4) if bi % 2 == 0 else c("red", 5)
            _line(cv, pts_bolt[bi][0], pts_bolt[bi][1], pts_bolt[bi + 1][0], pts_bolt[bi + 1][1], col_b)
    for ex, ey in ((26, 28), (70, 29), (33, 13), (63, 13), (40, 8), (56, 8)):
        cv.rect(ex, ey, ex + 2, ey + 2, c("orange", 5))
    return cv


def make_blue_gate_arank() -> Canvas:
    """hg-str-blue-gate-arank (5x5 = 80x80): 청록·푸른 마력이 일렁이는 A급 차원 포털 게이트."""
    cv = Canvas(5, 5)

    # 1. Stepped 3/4 plaza threshold plinth & contact shadow (y=58..77)
    cv.ellipse_fill(41, 69, 34, 9, c("asphalt", 0))
    # Lower octagonal stone slab
    _poly_fill(cv, [(10, 67), (22, 61), (58, 61), (70, 67), (58, 73), (22, 73)], c("pavement", 3))
    _poly_fill(cv, [(10, 67), (22, 73), (22, 77), (10, 71)], c("pavement", 1))
    _poly_fill(cv, [(22, 73), (58, 73), (58, 77), (22, 77)], c("pavement", 1))
    _poly_fill(cv, [(58, 73), (70, 67), (70, 71), (58, 77)], c("pavement", 0))
    cv.hline(22, 58, 61, c("pavement", 5))
    cv.hline(22, 58, 73, c("pavement", 4))
    # Glowing cyan mana rune groove across threshold
    cv.hline(25, 55, 67, c("teal", 4))
    cv.hline(30, 50, 68, c("coolwhite", 5))

    # 2. Luminous Crystal Archway / Outer Rim (cx=40, cy=38)
    cx, cy = 40.0, 38.0
    for y in range(5, 68):
        for x in range(10, 70):
            dx = (x - cx) / 27.0
            dy = (y - cy) / 31.0
            r = math.hypot(dx, dy)
            if 0.78 <= r <= 1.03 and y <= 66:
                ang = math.atan2(dy, dx)
                seg = int((ang + math.pi) / (math.pi / 7.0))
                # Top-left lit 3/4 crystal facets along the arch
                if r > 0.96:
                    col = c("navy", 0)
                elif y < 22 and r < 0.92:
                    col = c("teal", 5) if seg % 2 == 0 else c("blue", 5)
                elif x < 40:
                    col = c("teal", 4) if seg % 2 == 0 else c("blue", 4)
                else:
                    col = c("blue", 2) if seg % 2 == 0 else c("navy", 2)
                cv.px(x, y, col)

    # Crown & shoulder faceted crystal clusters on the arch
    _draw_crystal_spire(cv, 36, 15, 8, 12, 0, "navy", "teal", "coolwhite")
    _draw_crystal_spire(cv, 11, 66, 11, 28, -3, "navy", "blue", "teal")
    _draw_crystal_spire(cv, 58, 66, 11, 28, 3, "navy", "blue", "teal")
    _draw_crystal_spire(cv, 16, 40, 8, 16, -3, "navy", "teal", "coolwhite")
    _draw_crystal_spire(cv, 56, 40, 8, 16, 3, "navy", "teal", "coolwhite")

    # 3. Inner Swirling Azure-Teal Vortex + Concentric Mana Ring
    for y in range(13, 64):
        for x in range(18, 63):
            dx = (x - cx) / 21.0
            dy = (y - cy) / 25.0
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue
            theta = math.atan2(dy, dx)
            swirl = math.sin(3.0 * theta - 7.0 * r + 0.8)
            # Crisp concentric mana ring at r ~ 0.76
            if 0.72 <= r <= 0.80:
                node = abs(math.sin(6.0 * theta)) > 0.85
                col = c("coolwhite", 5) if node else c("teal", 4)
            elif r < 0.16:
                col = c("coolwhite", 5)
            elif r < 0.30:
                col = c("teal", 5) if swirl > -0.2 else c("glass", 5)
            elif r < 0.52:
                col = c("teal", 4) if swirl > 0.25 else (c("blue", 4) if swirl > -0.25 else c("blue", 2))
            elif r < 0.72:
                col = c("blue", 3) if swirl > 0.3 else (c("blue", 1) if swirl > -0.2 else c("navy", 1))
            else:
                col = c("navy", 1) if swirl > 0.0 else c("navy", 0)
            cv.px(x, y, col)

    # Rising luminous mana motes (2x2 & 1x2)
    for mx, my, col in [
        (9, 26, c("teal", 5)), (70, 24, c("teal", 5)),
        (13, 14, c("blue", 5)), (66, 15, c("blue", 5)),
        (24, 6, c("coolwhite", 5)), (55, 7, c("teal", 4)),
    ]:
        cv.rect(mx, my, mx + 2, my + 2, col)
    return cv


def make_mana_suppression_pylon() -> Canvas:
    """hg-str-mana-suppression-pylon (2x4 = 32x64): 협회 마력 봉인 파일럿 제어탑."""
    cv = Canvas(2, 4)

    # 1. Ground contact shadow & heavy stabilizer cables (y=50..62)
    cv.ellipse_fill(17, 57, 14, 5, c("asphalt", 0))
    # Coiled high-voltage mana cables left & right with cyan node couplers
    _line(cv, 2, 58, 9, 55, c("kuro", 1), thick=2)
    _line(cv, 23, 55, 30, 59, c("kuro", 1), thick=2)
    cv.rect(4, 57, 6, 59, c("teal", 4))
    cv.rect(26, 57, 28, 59, c("teal", 4))

    # 2. Octagonal Heavy Base Pedestal with 3/4 Top Plate & Hazard Stripe (y=43..58)
    _poly_fill(cv, [(5, 49), (10, 45), (22, 45), (27, 49), (23, 53), (9, 53)], c("steel", 3))
    cv.hline(10, 22, 45, c("steel", 5))
    cv.rect(8, 52, 24, 58, c("kuro", 1))
    cv.hline(8, 24, 52, c("steel", 4))
    # Yellow/dark hazard warning band across front plinth
    for x in range(9, 23):
        cv.px(x, 54, c("yellow", 4) if ((x // 2) % 2 == 0) else c("kuro", 0))
        cv.px(x, 55, c("yellow", 3) if (((x + 1) // 2) % 2 == 0) else c("kuro", 0))
    # Corner outrigger feet
    cv.outline_box(4, 51, 8, 57, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(24, 51, 28, 57, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))

    # 3. Lower Control Console Collar (y=36..47)
    cv.outline_box(8, 37, 24, 47, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    cv.rect(10, 39, 18, 44, c("ink", 0))  # Mini readout screen
    cv.hline(11, 17, 40, c("teal", 4))
    cv.hline(11, 15, 42, c("green", 4))
    cv.px(20, 40, c("red", 4))
    cv.px(20, 42, c("teal", 5))

    # 4. Glowing Blue Mana Containment Core Cylinder (y=14..38)
    cv.rect(10, 14, 22, 38, c("navy", 1))
    cv.rect(11, 15, 21, 37, c("blue", 2))
    cv.rect(12, 15, 20, 37, c("blue", 4))
    cv.rect(14, 15, 18, 37, c("teal", 4))
    cv.rect(15, 16, 17, 36, c("coolwhite", 5))
    # Horizontal brass/amber suppression ring clamps
    for ry in (19, 26, 33):
        cv.rect(9, ry, 23, ry + 2, c("kuro", 1))
        cv.hline(10, 22, ry, c("yellow", 4))
    # Outer vertical steel containment ribs (left lit, right shaded)
    cv.rect(8, 13, 11, 38, c("kuro", 2))
    cv.vline(9, 14, 37, c("steel", 5))
    cv.rect(21, 13, 24, 38, c("kuro", 1))
    cv.vline(21, 14, 37, c("steel", 3))

    # 5. 3/4 Top Emitter Cap & Three Suppression Prongs (y=2..15)
    _poly_fill(cv, [(7, 11), (11, 7), (21, 7), (25, 11), (21, 14), (11, 14)], c("steel", 4))
    cv.hline(11, 21, 7, c("steel", 6))
    cv.hline(7, 25, 14, c("kuro", 0))
    # Recessed glowing emitter dish on top plane
    cv.rect(12, 9, 20, 12, c("teal", 4))
    cv.rect(14, 10, 18, 11, c("coolwhite", 5))
    # Three vertical emitter prongs + arc spark
    cv.rect(9, 3, 11, 10, c("steel", 4))
    cv.vline(9, 3, 9, c("steel", 6))
    cv.rect(21, 3, 23, 10, c("steel", 3))
    cv.rect(15, 1, 17, 9, c("steel", 5))
    cv.rect(15, 1, 17, 3, c("teal", 5))
    cv.px(10, 2, c("teal", 4))
    cv.px(22, 2, c("teal", 4))
    return cv


def make_gate_scanner_truck() -> Canvas:
    """hg-veh-gate-scanner-truck (5x2 = 80x32, urbanClass='truck-side'): 협회 특수 관측 트럭."""
    cv = Canvas(5, 2)

    # 1. Solid Ground Contact Shadow (anchored to mc-prop-kr-porter-blue-r 80x32)
    cv.rect(6, 28, 77, 31, c("asphalt", 0))
    cv.rect(4, 27, 75, 29, c("kuro", 0))

    # 2. Rear Tactical Sensor Shelter Box (x=4..50, y=7..25) — 30%+ visible 3/4 roof!
    # Roof top plane (y=7..12)
    cv.outline_box(5, 7, 50, 13, c("coolwhite", 4), c("navy", 1), hi=c("coolwhite", 5))
    cv.rect(7, 8, 48, 12, c("coolwhite", 3))
    cv.hline(7, 48, 8, c("coolwhite", 5))

    # Shelter front/side vertical body (y=12..25) — crisp Association White + Navy/Cyan livery
    cv.outline_box(4, 12, 50, 25, c("coolwhite", 3), c("navy", 0), hi=c("coolwhite", 5))
    # Lower tactical navy skirt + cyan-gold Association stripe
    cv.rect(5, 20, 49, 24, c("navy", 2))
    cv.hline(5, 49, 19, c("teal", 4))
    cv.hline(5, 49, 20, c("blue", 4))
    cv.rect(6, 14, 11, 18, c("yellow", 4))  # Association emblem badge on rear quarter
    cv.rect(7, 15, 10, 17, c("navy", 1))

    # Recessed Mana Wavelength Oscilloscope Window (x=14..30, y=14..19)
    cv.outline_box(14, 13, 31, 19, c("ink", 0), c("kuro", 2))
    wave_y = [16, 16, 15, 17, 14, 18, 14, 17, 15, 16, 16, 15, 16, 16, 16]
    for idx_w, wy in enumerate(wave_y):
        cv.px(15 + idx_w, wy, c("teal", 5) if wy <= 15 else c("green", 4))

    # Compartment door seam, handle & cooling louvers (x=33..47)
    cv.vline(33, 13, 24, c("navy", 1))
    cv.vline(42, 13, 24, c("navy", 1))
    cv.rect(35, 17, 37, 18, c("kuro", 1))
    for ly in (14, 16):
        cv.hline(44, 48, ly, c("steel", 2))

    # Rear tail-lamp & bumper step
    cv.rect(4, 20, 6, 24, c("red", 4))
    cv.px(4, 20, c("orange", 4))

    # 3. Forward 3/4 Cab (x=51..75, y=7..25) — authentic Korean 1-ton snub-nose Porter silhouette!
    # Cab 3/4 roof plane (x=51..66, y=7..12)
    _poly_fill(cv, [(51, 12), (52, 7), (65, 7), (68, 12)], c("coolwhite", 4))
    cv.hline(52, 66, 7, c("navy", 1))
    cv.hline(53, 65, 8, c("coolwhite", 5))
    # Steep cab-over windshield (x=65..73, y=8..17)
    _poly_fill(cv, [(65, 8), (68, 8), (73, 16), (67, 16)], c("glass", 1))
    _line(cv, 67, 10, 71, 15, c("glass", 5))
    _line(cv, 68, 8, 73, 16, c("navy", 0))
    # Snub-nose cab door & front vertical bumper face
    _poly_fill(cv, [(51, 12), (68, 12), (74, 16), (75, 25), (51, 25)], c("coolwhite", 3))
    cv.rect(51, 20, 74, 24, c("navy", 2))
    cv.hline(51, 74, 19, c("teal", 4))
    cv.hline(51, 75, 24, c("navy", 0))
    cv.vline(50, 12, 25, c("kuro", 0))  # Crisp cab/box separation gap
    cv.vline(74, 16, 25, c("navy", 0))
    # Side window with crisp diagonal glass reflection
    cv.outline_box(53, 12, 65, 18, c("glass", 1), c("navy", 0))
    _line(cv, 55, 16, 59, 13, c("glass", 5))
    _line(cv, 58, 16, 62, 13, c("glass", 4))
    # Side mirror, door handle, vertical Porter headlight & amber signal
    cv.rect(64, 14, 66, 18, c("kuro", 0))
    cv.rect(54, 19, 57, 20, c("kuro", 0))
    cv.rect(72, 17, 74, 22, c("coolwhite", 5))
    cv.rect(72, 17, 74, 18, c("orange", 4))
    cv.rect(68, 20, 70, 21, c("orange", 4))
    cv.rect(72, 22, 75, 25, c("kuro", 1))

    # 4. Rooftop Parabolic Radar Dish & Mana Wavelength Sensor Mast (y=1..9)
    # Rotating gimbal pedestal + crisp 3/4 concave radar dish (x=11..25, y=1..9)
    cv.outline_box(15, 6, 21, 10, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    _poly_fill(cv, [(12, 5), (14, 1), (21, 1), (23, 5), (19, 7), (14, 7)], c("steel", 5))
    _poly_fill(cv, [(14, 5), (16, 2), (20, 2), (22, 5), (19, 6), (15, 6)], c("coolwhite", 5))
    cv.hline(14, 21, 1, c("navy", 1))
    _line(cv, 18, 4, 24, 2, c("kuro", 0))  # Feed horn boom pointing forward-up
    cv.rect(23, 1, 25, 3, c("teal", 5))     # Glowing mana feed sensor

    # Mana crystal loop sensor array & whip antenna (x=31..46, y=1..9)
    cv.outline_box(31, 5, 43, 9, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(33, 1, 41, 6, c("teal", 4), c("navy", 1))
    cv.rect(35, 2, 39, 5, c("coolwhite", 5))
    cv.vline(46, 1, 9, c("steel", 4))
    cv.px(46, 1, c("yellow", 4))

    # Cab roof emergency strobe bar (x=55..61, y=4..7)
    cv.rect(55, 6, 61, 7, c("kuro", 1))
    cv.rect(55, 4, 58, 6, c("blue", 4))
    cv.rect(58, 4, 61, 6, c("teal", 5))

    # 5. Undercarriage Generator Pod & Wheel Arches + Alloy Rims
    cv.outline_box(28, 24, 46, 28, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    for wx in (19, 62):
        cv.ellipse_fill(wx, 25, 6, 5, c("kuro", 0))
        cv.ellipse_fill(wx, 26, 5, 4, c("kuro", 1))
        cv.ellipse_fill(wx, 26, 3, 2, c("steel", 4))
        cv.px(wx, 26, c("kuro", 0))
    return cv


def make_control_barricade() -> Canvas:
    """hg-prop-control-barricade (4x2 = 64x32): '출입통제' 방호 바리케이드 + 경광등."""
    cv = Canvas(4, 2)

    # 1. Ground Contact Shadow & Weighted Ballast Feet (y=25..31)
    cv.rect(3, 28, 62, 31, c("asphalt", 0))
    for fx in (3, 52):
        # 3/4 weighted rubber/steel foot pad
        cv.outline_box(fx, 24, fx + 9, 30, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    # Steel lower cross-pipe & center support strut
    cv.rect(11, 25, 53, 27, c("kuro", 1))
    cv.hline(11, 53, 25, c("steel", 3))
    cv.rect(30, 23, 34, 29, c("kuro", 2))

    # 2. Left & Right Armored Stanchion Posts (x=4..10, x=54..60, y=6..26)
    for sx in (4, 54):
        cv.outline_box(sx, 6, sx + 6, 26, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
        cv.vline(sx + 1, 7, 25, c("steel", 4))

    # Twin Warning Strobe Beacons on top of posts (left Red, right Blue/Red)
    # Left red strobe
    cv.rect(5, 5, 9, 7, c("kuro", 1))
    cv.outline_box(5, 1, 9, 6, c("red", 4), c("maple", 1))
    cv.rect(6, 2, 8, 4, c("orange", 5))
    cv.px(6, 2, c("coolwhite", 5))
    # Right blue-mana/emergency strobe
    cv.rect(55, 5, 59, 7, c("kuro", 1))
    cv.outline_box(55, 1, 59, 6, c("blue", 4), c("navy", 1))
    cv.rect(56, 2, 58, 4, c("teal", 5))
    cv.px(56, 2, c("coolwhite", 5))

    # 3. 3/4 Angled Top Hazard Chevron Rail (x=9..55, y=6..10)
    cv.outline_box(9, 6, 55, 10, c("yellow", 4), c("kuro", 0))
    for x in range(10, 54):
        stripe = ((x + 1) // 3) % 2 == 0
        cv.px(x, 7, c("yellow", 5) if stripe else c("kuro", 1))
        cv.px(x, 8, c("yellow", 4) if ((x // 3) % 2 == 0) else c("kuro", 1))

    # 4. High-Visibility Yellow Signboard Band (x=9..55, y=9..24) + Crisp '출입통제' Glyphs!
    cv.outline_box(9, 9, 55, 25, c("yellow", 4), c("kuro", 0), hi=c("yellow", 5), sh=c("yellow", 3))

    glyphs = [
        # 출 (8x12)
        (13, [
            "...##...",
            ".######.",
            ".#....#.",
            "........",
            "########",
            "...##...",
            "........",
            ".######.",
            "......#.",
            ".######.",
            ".#......",
            ".######.",
        ]),
        # 입 (8x12)
        (22, [
            ".###..##",
            "#...#.##",
            "#...#.##",
            "#...#.##",
            ".###..##",
            "......##",
            "........",
            ".#....#.",
            ".#....#.",
            ".######.",
            ".#....#.",
            ".######.",
        ]),
        # 통 (8x12)
        (31, [
            ".######.",
            ".#......",
            ".#####..",
            ".#......",
            ".######.",
            "........",
            "...##...",
            "########",
            "........",
            "..####..",
            ".#....#.",
            "..####..",
        ]),
        # 제 (9x12)
        (40, [
            "......#.#",
            "#####.#.#",
            "..#...#.#",
            "..#...#.#",
            ".#.#..#.#",
            ".#.#.##.#",
            "#...#.#.#",
            "#...#.#.#",
            "#...#.#.#",
            "......#.#",
            "......#.#",
            "......#.#",
        ]),
    ]
    for gx, rows in glyphs:
        for ry, line in enumerate(rows):
            for rx, ch in enumerate(line):
                if ch == "#":
                    cv.px(gx + rx, 11 + ry, c("ink", 0))
    return cv


def make_portable_floodlight() -> Canvas:
    """hg-prop-portable-floodlight (2x3 = 32x48): 고출력 발전기 삼각대 투광등."""
    cv = Canvas(2, 3)

    # 1. Ground Contact Shadow & Splayed Tripod Stabilizer Legs (y=29..46)
    cv.ellipse_fill(16, 43, 13, 4, c("asphalt", 0))
    # Tripod legs: left, right, front-center
    _line(cv, 15, 29, 4, 43, c("kuro", 0), thick=2)
    _line(cv, 15, 29, 4, 42, c("steel", 4), thick=1)
    _line(cv, 16, 29, 28, 43, c("kuro", 0), thick=2)
    _line(cv, 16, 29, 27, 42, c("steel", 3), thick=1)
    cv.rect(14, 29, 18, 45, c("kuro", 1))
    cv.vline(15, 29, 44, c("steel", 4))
    # Rubber foot pads
    for fx, fy in ((2, 42), (26, 42), (13, 44)):
        cv.outline_box(fx, fy, fx + 5, fy + 3, c("kuro", 2), c("kuro", 0), hi=c("steel", 3))

    # 2. Portable Yellow Industrial Generator Unit at Base (x=5..21, y=32..43)
    # 3/4 top hood (y=32..36)
    cv.outline_box(5, 32, 20, 36, c("yellow", 4), c("kuro", 0), hi=c("yellow", 5))
    cv.rect(7, 33, 10, 35, c("red", 3))  # Fuel tank cap
    # Generator front body (y=35..43)
    cv.outline_box(5, 35, 20, 43, c("yellow", 3), c("kuro", 0), sh=c("yellow", 2))
    cv.rect(7, 37, 14, 41, c("kuro", 1))  # Dark engine grille + recoil starter
    cv.hline(8, 13, 38, c("steel", 3))
    cv.hline(8, 13, 40, c("steel", 2))
    cv.px(16, 38, c("green", 4))          # Power indicator LED
    cv.px(17, 38, c("teal", 4))

    # 3. Telescoping Chrome Mast & Coiled Power Cable (x=14..18, y=15..32)
    cv.rect(14, 15, 18, 32, c("kuro", 0))
    cv.vline(15, 15, 32, c("steel", 6))
    cv.vline(16, 15, 32, c("steel", 4))
    # Yellow height-adjustment locking collars
    for cy in (20, 26):
        cv.rect(13, cy, 19, cy + 2, c("yellow", 4))
        cv.hline(13, 19, cy + 1, c("kuro", 0))
    # Spiraling black power cord
    for py in (18, 22, 24, 28, 30):
        cv.px(13, py, c("kuro", 1))
        cv.px(18, py + 1, c("kuro", 1))

    # 4. Dual High-Output LED Floodlight Head Bar (x=2..30, y=3..16)
    # T-bar mounting bracket
    cv.outline_box(6, 14, 26, 17, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    # Twin floodlight housings (left x=2..15, right x=17..30) with visible 3/4 top cooling fins!
    for lx in (2, 17):
        # 3/4 top heat-sink hood (y=3..6)
        cv.outline_box(lx, 3, lx + 13, 7, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
        for fx in range(lx + 2, lx + 11, 2):
            cv.px(fx, 4, c("kuro", 1))
        # Floodlight reflector face (y=6..15)
        cv.outline_box(lx, 6, lx + 13, 15, c("kuro", 1), c("kuro", 0))
        cv.rect(lx + 1, 7, lx + 12, 14, c("glass", 5))
        cv.rect(lx + 2, 8, lx + 11, 13, c("coolwhite", 5))
        cv.rect(lx + 3, 9, lx + 10, 12, c("white", 6))
        # Warm halogen/LED diode focal strip
        cv.hline(lx + 4, lx + 9, 10, c("yellow", 5))
    return cv


# ===========================================================================
# Verification, Publishing & 3x Preview Sheet (`/tmp/preview_w14.png`)
# ===========================================================================

def _assert_ramp_subset(cv: Canvas, name: str, ramp: str, lo: int, hi: int, max_dl: float, max_adj: float = 3.2) -> None:
    allowed = {(r, g, b) for (r, g, b, _) in RAMPS[ramp][lo : hi + 1]}
    for y in range(cv.h):
        for x in range(cv.w):
            r, g, b, a = cv.get(x, y)
            assert a == 255, f"{name}: ground pixel ({x},{y}) not opaque"
            assert (r, g, b) in allowed, f"{name}: pixel {(r,g,b)} outside {ramp}[{lo}..{hi}]"
    tmp = Path(f"/tmp/_chk_{name}.png")
    cv.save(tmp)
    rep = verify_sprite(tmp, forbid_pure_black=True, max_oklab_dl=max_dl, max_adj_dl=max_adj)
    tmp.unlink(missing_ok=True)
    assert rep.ok, f"{name} failed strict check: {rep.errors} (dL={rep.oklab_dl_span:.2f}, adj={rep.adj_oklab_dl:.2f})"


def build_preview_3x(items: list[dict], out_path: Path) -> None:
    scale = 3
    pad = 18
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w = 310
    cell_h = 330
    sheet = Image.new("RGBA", (cols * cell_w + pad, rows * cell_h + pad), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        gx = (idx % cols) * cell_w + pad
        gy = (idx // cols) * cell_h + pad
        draw.rectangle([gx, gy, gx + cell_w - pad, gy + cell_h - pad], fill=(42, 44, 58, 255), outline=(76, 80, 98, 255))
        im = it["canvas"].im
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        ix = gx + (cell_w - pad - up.width) // 2
        iy = gy + 28 + (cell_h - pad - 36 - up.height) // 2
        # Checkerboard backing for non-ground transparency check
        if it.get("place") != "ground":
            for cy in range(0, up.height, 12):
                for cx in range(0, up.width, 12):
                    ch_col = (54, 56, 72, 255) if ((cx // 12 + cy // 12) % 2 == 0) else (46, 48, 62, 255)
                    draw.rectangle([ix + cx, iy + cy, min(ix + up.width, ix + cx + 12), min(iy + up.height, iy + cy + 12)], fill=ch_col)
        sheet.alpha_composite(up, (ix, iy))
        label = f"{it['id']} ({it['w']}x{it['h']})"
        draw.text((gx + 8, gy + 7), label, fill=(230, 234, 242, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"Wrote 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    c_granite = make_plaza_granite()
    c_asphalt = make_city_asphalt()
    c_slate = make_abyss_slate()
    c_cavern = make_mana_cavern()
    c_void = make_void_fissure()
    c_marble = make_guild_marble()

    _assert_ramp_subset(c_granite, "hg-ter-plaza-granite", "lane", 0, 4, max_dl=14.0)
    _assert_ramp_subset(c_asphalt, "hg-ter-city-asphalt", "tarmac", 1, 4, max_dl=14.4)
    _assert_ramp_subset(c_slate, "hg-ter-abyss-slate", "tarmac", 0, 3, max_dl=14.0)
    _assert_ramp_subset(c_cavern, "hg-ter-mana-cavern", "tile", 1, 3, max_dl=18.0, max_adj=2.8)
    _assert_ramp_subset(c_void, "hg-ter-void-fissure", "navy", 1, 3, max_dl=17.0)
    _assert_ramp_subset(c_marble, "hg-ter-guild-marble", "coolwhite", 3, 5, max_dl=12.1)

    items: list[dict] = [
        {
            "id": "hg-ter-plaza-granite",
            "name": "헌터 협회 광장 화강석 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["hunter-gate", "terrain", "plaza", "granite", "stone"],
            "description": "헌터 협회 광장의 저대비 화강석 장대석 포장 바닥 (8px 단 높이, 4x4 심리스).",
            "canvas": c_granite,
        },
        {
            "id": "hg-ter-city-asphalt",
            "name": "도심 통제 구역 아스팔트 도로",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["hunter-gate", "terrain", "asphalt", "road", "urban"],
            "description": "게이트 발생으로 통제된 도심 구역의 다짐 아스팔트 노면 (4x4 심리스).",
            "canvas": c_asphalt,
        },
        {
            "id": "hg-ter-abyss-slate",
            "name": "차원 던전 내부 암회색 현무암 판석",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["hunter-gate", "terrain", "dungeon", "slate", "basalt"],
            "description": "차원 균열 던전 회랑의 중후한 암회색 현무암 판석 바닥 (4x4 심리스).",
            "canvas": c_slate,
        },
        {
            "id": "hg-ter-mana-cavern",
            "name": "마정석 광산 청회색 암반 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["hunter-gate", "terrain", "cavern", "mana", "bedrock"],
            "description": "마정석 채굴 동굴의 층리형 청회색 점판암 암반 바닥 (4x4 심리스).",
            "canvas": c_cavern,
        },
        {
            "id": "hg-ter-void-fissure",
            "name": "심연 마기 액체 해자",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["hunter-gate", "terrain", "void", "miasma", "water"],
            "description": "일렁이는 심연 마기가 흐르는 통행 불가 액체 해자 지형 (4x4 심리스).",
            "canvas": c_void,
        },
        {
            "id": "hg-ter-guild-marble",
            "name": "협회 본부 백색 대리석 실내 타일",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["hunter-gate", "terrain", "indoor", "marble", "guild"],
            "description": "헌터 협회 및 대형 길드 본부 로비의 광택 백색 대리석 실내 바닥 (4x4 심리스).",
            "canvas": c_marble,
        },
        {
            "id": "hg-str-red-gate-srank",
            "name": "S급 진홍 차원 균열 대게이트",
            "type": "structure",
            "w": 6,
            "h": 6,
            "tags": ["hunter-gate", "gate", "red-gate", "s-rank", "portal", "boss"],
            "description": "도심 아스팔트를 찢고 솟은 S급 진홍 차원 균열 대게이트(일그러진 시공 소용돌이·검붉은 결정 기둥·부유 암석 파편).",
            "canvas": make_red_gate_srank(),
        },
        {
            "id": "hg-str-blue-gate-arank",
            "name": "A급 청색 차원 포털 게이트",
            "type": "structure",
            "w": 5,
            "h": 5,
            "tags": ["hunter-gate", "gate", "blue-gate", "a-rank", "portal", "mana"],
            "description": "청록·푸른 마력이 일렁이는 A급 차원 포털 게이트(마력 고리·발광 수정 테두리).",
            "canvas": make_blue_gate_arank(),
        },
        {
            "id": "hg-str-mana-suppression-pylon",
            "name": "협회 마력 봉인 파일럿 제어탑",
            "type": "structure",
            "w": 2,
            "h": 4,
            "tags": ["hunter-gate", "pylon", "mana", "suppression", "device"],
            "description": "게이트 폭주를 억제하는 헌터 협회 마력 봉인 파일럿 제어탑(청색 플라즈마 코어·고압 케이블).",
            "canvas": make_mana_suppression_pylon(),
        },
        {
            "id": "hg-veh-gate-scanner-truck",
            "name": "협회 게이트 파장 관측 트럭",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "urbanClass": "truck-side",
            "tags": ["hunter-gate", "vehicle", "truck", "scanner", "radar"],
            "description": "옥상 레이더 안테나와 마력 파장 계측기를 얹은 헌터 협회 특수 관측 트럭 (5x2 표준 트럭 규격).",
            "canvas": make_gate_scanner_truck(),
        },
        {
            "id": "hg-prop-control-barricade",
            "name": "협회 출입통제 방호 바리케이드",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["hunter-gate", "barricade", "control", "warning", "urban"],
            "description": "노란 통제선('출입통제')과 적·청 경광등이 달린 헌터 협회 방호 바리케이드.",
            "canvas": make_control_barricade(),
        },
        {
            "id": "hg-prop-portable-floodlight",
            "name": "고출력 발전기 삼각대 투광등",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["hunter-gate", "floodlight", "generator", "light", "equipment"],
            "description": "게이트 입구를 비추는 휴대용 발전기 일체형 고출력 삼각대 투광등.",
            "canvas": make_portable_floodlight(),
        },
    ]

    verify_and_publish("w14", "hunter-gate", items)
    build_preview_3x(items, Path("/tmp/preview_w14.png"))


if __name__ == "__main__":
    main()
