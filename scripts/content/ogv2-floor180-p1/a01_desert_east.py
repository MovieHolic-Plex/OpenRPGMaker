#!/usr/bin/env python3
"""Carbon Medium 1-Pass worker A01 (`desert-east`) — 12 sprites (6 seamless 4x4 terrains + 6 landmarks/props).

Run:
  python3 scripts/content/ogv2-floor180-p1/a01_desert_east.py
"""
from __future__ import annotations

import math
from _pal import Canvas, TRANSPARENT, c, verify_and_publish

WORKER_ID = "a01"
THEME_SLUG = "desert-east"
TAU = 2.0 * math.pi


def _hash2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic periodic 64x64 hash in 0..255."""
    xm = x % 64
    ym = y % 64
    n = (xm * 374761393 + ym * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) >> 8) & 0xFF


def _outline_opaque(
    cv: Canvas,
    outline_col: tuple[int, int, int, int] | None = None,
    ignore_cols: set[tuple[int, int, int, int]] | None = None,
) -> None:
    """Wrap opaque pixels (excluding ground contact shadow if specified) with warm umber outline."""
    oc = outline_col or c("soil", 0)
    ign = ignore_cols or set()
    to_set: list[tuple[int, int]] = []
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.get(x, y)[3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < cv.w and 0 <= ny < cv.h:
                        px_c = cv.get(nx, ny)
                        if px_c[3] == 255 and px_c not in ign:
                            to_set.append((x, y))
                            break
    for x, y in to_set:
        cv.px(x, y, oc)


def _warm_contact_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Minimal 1-2px warm desert contact shadow (`earth` 0) only on transparent pixels."""
    sh = c("earth", 0)
    for y in range(max(0, y0), min(cv.h, y1)):
        for x in range(max(0, x0), min(cv.w, x1)):
            if cv.get(x, y)[3] == 0:
                cv.px(x, y, sh)


# ==============================================================================
# PART A — 6 Toroidal Seamless 4x4 (64x64) Ground Terrains
# ==============================================================================

def make_ter_dune_sand() -> Canvas:
    """1. Warm golden wind-rippled desert sand (`straw` 3,4 + warm `cedar` 5,6 crest accents)."""
    cv = Canvas(4, 4, c("straw", 3))
    c_trough = c("straw", 3)
    c_mid = c("cedar", 5)
    c_slope = c("straw", 4)
    c_crest = c("cedar", 6)

    for y in range(64):
        for x in range(64):
            wave_x = 3.2 * math.sin(TAU * x / 64.0 + 0.7) + 1.4 * math.sin(TAU * 2.0 * x / 64.0)
            phase = (TAU * 4.0 * (y + wave_x) / 64.0) + 0.45 * math.sin(TAU * x / 32.0 - TAU * y / 64.0)
            s = math.sin(phase)
            grain = (_hash2(x, y, 11) - 128) / 640.0
            v = s + grain
            if v > 0.78:
                col = c_crest
            elif v > 0.12:
                col = c_slope
            elif v > -0.38:
                col = c_mid
            else:
                col = c_trough
            cv.px(x, y, col)

    for y in range(64):
        for x in range(64):
            if cv.get(x, y) == c_crest:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = (x + dx) % 64, (y + dy) % 64
                    if cv.get(nx, ny) == c_trough:
                        cv.px(nx, ny, c_mid)
    return cv


def make_ter_oasis_water() -> Canvas:
    """2. Calm turquoise oasis water (`teal` 2,3 + `glass` 4 / `blue` 4 buffered shimmer)."""
    cv = Canvas(4, 4, c("teal", 2))
    c_deep = c("teal", 2)
    c_cool = c("glass", 3)
    c_mid = c("teal", 3)
    c_aqua = c("glass", 4)
    c_glint = c("blue", 4)

    for y in range(64):
        for x in range(64):
            sx = x + 4.5 * math.sin(TAU * y / 32.0)
            w1 = math.sin(TAU * (y / 64.0 * 4.0) + 0.55 * math.sin(TAU * sx / 32.0))
            w2 = math.cos(TAU * (x / 64.0 * 2.0 - y / 64.0 * 2.0) + 0.8)
            val = 0.65 * w1 + 0.35 * w2
            if val < -0.32:
                col = c_cool if ((x + y) % 6 == 0) else c_deep
            elif val < 0.22:
                col = c_deep
            elif val < 0.56:
                col = c_mid
            else:
                col = c_aqua
            cv.px(x, y, col)

    ripple_seeds = [(10, 8), (38, 16), (22, 32), (52, 40), (14, 52), (44, 58)]
    for rx, ry in ripple_seeds:
        for dx in range(-4, 5):
            for dy in (-1, 0, 1):
                px_x = (rx + dx) % 64
                px_y = (ry + dy) % 64
                if dy == 0 and abs(dx) <= 2:
                    cv.px(px_x, px_y, c_glint)
                elif cv.get(px_x, px_y) in (c_deep, c_cool):
                    cv.px(px_x, px_y, c_mid)
    return cv


def make_ter_palm_turf() -> Canvas:
    """3. Lush oasis palm turf using `lawn` 1,2,3,4."""
    cv = Canvas(4, 4, c("lawn", 2))
    c_sh = c("lawn", 1)
    c_base = c("lawn", 2)
    c_mid = c("lawn", 3)
    c_hi = c("lawn", 4)

    for y in range(64):
        for x in range(64):
            sw = (
                math.sin(TAU * x / 32.0 + 0.6 * math.cos(TAU * y / 32.0))
                + 0.7 * math.cos(TAU * y / 32.0 - 0.5 * math.sin(TAU * x / 64.0))
            )
            if sw > 0.35:
                cv.px(x, y, c_mid)
            elif sw < -1.05:
                cv.px(x, y, c_sh)
            else:
                cv.px(x, y, c_base)

    tufts = [
        (6, 7), (19, 12), (33, 5), (49, 11), (59, 20),
        (11, 25), (27, 22), (42, 29), (8, 41), (23, 38),
        (37, 45), (54, 39), (15, 56), (31, 53), (47, 58), (61, 51),
    ]
    for tx, ty in tufts:
        for dy in (-1, 0, 1, 2):
            for dx in (-1, 0, 1, 2):
                nx, ny = (tx + dx) % 64, (ty + dy) % 64
                if cv.get(nx, ny) == c_sh:
                    cv.px(nx, ny, c_base)
        cv.px(tx % 64, ty % 64, c_hi)
        cv.px((tx + 1) % 64, (ty + 1) % 64, c_mid)
        cv.px(tx % 64, (ty + 1) % 64, c_mid)
        cv.px((tx - 1) % 64, (ty + 1) % 64, c_mid)
    return cv


def make_ter_sandstone_road() -> Canvas:
    """4. Desert sandstone caravan paver blocks using `kinari` 2,3,4 + `cream` 3."""
    cv = Canvas(4, 4, c("kinari", 3))
    c_joint = c("kinari", 2)
    c_warm = c("cream", 3)
    c_face = c("kinari", 3)
    c_bevel = c("kinari", 4)

    row_splits = [
        [0, 16, 34, 48],
        [8, 24, 42, 56],
        [4, 22, 38, 52],
        [12, 28, 46, 60],
    ]
    for y in range(64):
        course = y // 16
        ry = y % 16
        splits = set(row_splits[course])
        for x in range(64):
            is_h_joint = ry == 0
            is_v_joint = x in splits
            if is_h_joint or is_v_joint:
                cv.px(x, y, c_joint)
            elif ry == 1 and ((x + 1) % 64 not in splits):
                cv.px(x, y, c_bevel if ((x + course * 5) % 3 != 0) else c_face)
            else:
                stone_id = sum(1 for s in row_splits[course] if x >= s) % 4
                base = c_warm if ((stone_id + course) % 3 == 0) else c_face
                h = _hash2(x, y, 41)
                if h < 12 and ry > 2:
                    cv.px(x, y, c_warm)
                elif h > 246 and ry < 13:
                    cv.px(x, y, c_bevel)
                else:
                    cv.px(x, y, base)
    return cv


def make_ter_canyon_gravel() -> Canvas:
    """5. Warm red-ochre canyon earth (`earth` 1..4 + `cedar` 3) with pebble clusters."""
    cv = Canvas(4, 4, c("earth", 2))
    c_sh = c("earth", 1)
    c_dark = c("earth", 2)
    c_ochre = c("cedar", 3)
    c_mid = c("earth", 3)
    c_hi = c("earth", 4)

    for y in range(64):
        for x in range(64):
            w = (
                math.sin(TAU * (x / 64.0 * 2.0 - y / 64.0))
                + 0.6 * math.cos(TAU * (x / 64.0 + y / 64.0 * 2.0))
            )
            h = _hash2(x, y, 73)
            if w > 0.45:
                cv.px(x, y, c_mid)
            elif w > -0.15:
                cv.px(x, y, c_ochre if h < 90 else c_dark)
            else:
                cv.px(x, y, c_dark)

    pebbles = [
        (7, 6, 3), (24, 10, 2), (43, 8, 3), (57, 15, 2),
        (14, 22, 2), (33, 25, 3), (50, 28, 2), (5, 37, 2),
        (20, 40, 3), (38, 36, 2), (55, 43, 3), (11, 53, 3),
        (29, 56, 2), (46, 54, 2), (61, 59, 2),
    ]
    for px0, py0, pw in pebbles:
        for dx in range(pw):
            cv.px((px0 + dx) % 64, py0 % 64, c_hi if dx < pw - 1 else c_mid)
            cv.px((px0 + dx) % 64, (py0 + 1) % 64, c_mid if dx == 0 else c_sh)
        cv.px((px0 + pw + 2) % 64, (py0 + 1) % 64, c_mid)
        cv.px((px0 + pw + 2) % 64, (py0 + 2) % 64, c_sh)
    return cv


def make_ter_palace_mosaic() -> Canvas:
    """6. Sultan palace geometric blue-teal mosaic floor (`tile` 3,4 + `teal` 2,3 + `blue` 3)."""
    cv = Canvas(4, 4, c("tile", 4))
    c_grout = c("tile", 3)
    c_field = c("tile", 4)
    c_lapis = c("blue", 3)
    c_teal_d = c("teal", 2)
    c_teal_l = c("teal", 3)

    for y in range(64):
        ly = y % 16
        dy = abs(ly - 7.5)
        for x in range(64):
            lx = x % 16
            dx = abs(lx - 7.5)
            manh = dx + dy
            cheb = max(dx, dy)

            if lx == 0 or ly == 0:
                col = c_grout
            elif cheb <= 1.6:
                col = c_teal_l
            elif cheb <= 3.6 and manh <= 5.2:
                col = c_teal_d if cheb > 2.6 else c_teal_l
            elif abs(cheb - 4.5) <= 0.6 or abs(manh - 6.0) <= 0.6:
                col = c_grout
            elif (dx <= 1.6 and dy >= 5.5) or (dy <= 1.6 and dx >= 5.5):
                col = c_lapis
            else:
                col = c_field
            cv.px(x, y, col)
    return cv


# ==============================================================================
# PART B — 6 Rich 3/4 Desert Landmarks & Interiors (Native `desert_east` Harmony)
# ==============================================================================

def _draw_sandstone_terrace(cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 19) -> None:
    """Deep receding 3/4 flat sandstone roof terrace matching `domed-hall` / `palace` grammar:
    raised 3px stone parapet rim on ALL FOUR sides (N/W/E/S) + inner N/W cast shadow + mottled plaster deck.
    """
    umber = c("soil", 0)
    # Outer border
    cv.outline_box(x0, y0, x1, y1, c("cedar", 5), umber)
    # Raised 3px parapet top face on N, S, W, E
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 4, c("cream", 5))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, c("cream", 6))
    cv.rect(x0 + 1, y1 - 4, x1 - 1, y1 - 1, c("cream", 5))
    cv.hline(x0 + 1, x1 - 1, y1 - 4, c("cream", 6))
    cv.hline(x0 + 1, x1 - 1, y1 - 2, c("cedar", 4))
    cv.rect(x0 + 1, y0 + 1, x0 + 4, y1 - 1, c("cream", 5))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, c("cream", 6))
    cv.rect(x1 - 4, y0 + 1, x1 - 1, y1 - 1, c("cedar", 5))

    # Inner recessed terrace floor (`x0+4 .. x1-4`, `y0+4 .. y1-4`)
    ix0, iy0, ix1, iy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 4
    for y in range(iy0, iy1):
        for x in range(ix0, ix1):
            h = _hash2(x, y, seed)
            # Subtle warm mottled adobe/sandstone plaster texture like native `domed-hall`
            if x >= ix1 - 6 and ((x + y) % 2 == 0):
                col = c("cedar", 4)
            elif h < 28:
                col = c("cedar", 4)
            elif h < 85:
                col = c("cream", 3)
            elif h > 224:
                col = c("cream", 5)
            else:
                col = c("cedar", 5)
            cv.px(x, y, col)

    # Crisp inner parapet step + warm sun cast shadow along North and West inner rims
    cv.hline(ix0, ix1, iy0, c("cedar", 2))
    cv.hline(ix0, ix1, iy0 + 1, c("cedar", 3))
    cv.vline(ix0, iy0, iy1, c("cedar", 2))
    cv.vline(ix0 + 1, iy0, iy1, c("cedar", 3))
    # Bright inner highlight where sun hits North face of South parapet & West face of East parapet
    cv.hline(ix0 + 1, ix1, iy1 - 1, c("cream", 5))
    cv.vline(ix1 - 1, iy0 + 1, iy1, c("cream", 4))


def _draw_sandstone_ashlar(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    row_h: int = 6,
    brick_w: int = 12,
    warm_mode: bool = True,
) -> None:
    """Warm native `desert_east` sandstone ashlar elevation with cornice shadow & warm mortar."""
    for y in range(y0, y1):
        ry = (y - y0) % row_h
        r_idx = (y - y0) // row_h
        off = (brick_w // 2) if (r_idx % 2) else 0
        for x in range(x0, x1):
            right_shade = x >= x1 - 5
            if y == y0:
                col = c("cedar", 1)  # shadow right under projecting roof parapet
            elif y == y0 + 1:
                col = c("cedar", 2)
            elif ry == row_h - 1 or ((x - x0 + off) % brick_w == 0):
                col = c("cedar", 2) if warm_mode else c("cream", 1)
            elif ry == 0:
                col = c("cedar", 5) if right_shade else (c("cedar", 6) if warm_mode else c("cream", 5))
            else:
                sv = ((x + off) // brick_w + r_idx * 3) % 5
                if right_shade:
                    col = c("cedar", 3)
                elif warm_mode:
                    col = c("cedar", 3) if sv == 0 else (c("cedar", 5) if sv == 2 else c("cedar", 4))
                else:
                    col = c("cream", 3) if sv == 0 else (c("cream", 5) if sv == 2 else c("cream", 4))
            cv.px(x, y, col)


def _draw_dome_3q(
    cv: Canvas,
    cx: int,
    drum_y: int,
    rx: int,
    ry: int,
    ramp_main: str = "yellow",
    ramp_warm: str = "orange",
    finial_kind: str = "crescent",
) -> None:
    """3/4 dome sitting IN the roof terrace with elliptical drum collar, top oculus ring,
    warm terrace cast shadow to lower-right, and brass finial.
    """
    umber = c("soil", 0)

    # 1. Warm diagonal cast shadow on the surrounding flat roof terrace (lower-right of dome)
    cv.ellipse_fill(cx + 6, drum_y + 2, rx * 0.95, 5.5, c("cedar", 3))
    cv.ellipse_fill(cx + 4, drum_y + 1, rx * 0.82, 4.2, c("cedar", 2))

    # 2. 3/4 cylindrical/octagonal drum collar with elliptical bottom curve sitting on terrace
    for y in range(drum_y - 4, drum_y + 5):
        dy_d = y - drum_y
        if dy_d > 0:
            hw = int(round((rx - 1) * math.sqrt(max(0.0, 1.0 - (dy_d / 5.2) ** 2))))
        else:
            hw = rx - 1
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / max(1.0, float(rx))
            if abs(dx) == hw or dy_d == 4:
                col = c("cedar", 1)
            elif dy_d <= -3:
                col = c("cream", 6 if nx < 0 else 4)
            else:
                col = c("cream", 5) if nx < -0.2 else (c("cream", 4) if nx < 0.35 else c("cedar", 3))
            cv.px(x, y, col)

    # 3. Ribbed 3/4 bulbous hemisphere above drum (`y = drum_y - 4 - ry .. drum_y - 3`)
    base_y = drum_y - 3
    for dy in range(-ry, 1):
        y = base_y + dy
        t = max(0.0, min(1.0, -dy / max(1.0, float(ry))))
        prof = math.sqrt(max(0.0, 1.0 - (t ** 1.82)))
        if t < 0.25:
            prof = min(1.03, prof * (1.0 + 0.05 * math.sin(t / 0.25 * math.pi)))
        hw = int(round(rx * prof))
        for dx in range(-hw, hw + 1):
            x = cx + dx
            nx = dx / max(1.0, float(hw))
            rib = 0.16 * math.sin(nx * math.pi * 6.0)
            light = -0.58 * nx + 0.42 * t + rib
            if abs(dx) == hw or dy == -ry:
                col = umber
            elif light > 0.50:
                col = c(ramp_main, 5)
            elif light > 0.20:
                col = c(ramp_main, 4)
            elif light > -0.06:
                col = c(ramp_main, 3)
            elif light > -0.30:
                col = c(ramp_warm, 3)
            elif light > -0.50:
                col = c(ramp_warm, 2)
            else:
                col = c(ramp_main, 1)
            cv.px(x, y, col)

    # 4. Unmistakable 3/4 elliptical top cap / oculus ring near dome crown (shows top view!)
    top_cy = base_y - ry + 3
    cv.ellipse_fill(cx, top_cy, max(3.5, rx * 0.34), 2.3, c("orange", 2))
    cv.ellipse_fill(cx, top_cy, max(2.2, rx * 0.22), 1.3, c("yellow", 5))

    # 5. Brass Finial (astrolabe rings or crescent spire)
    apex_y = base_y - ry
    if finial_kind == "astrolabe":
        cv.vline(cx, max(1, apex_y - 7), apex_y + 2, c("yellow", 4))
        # Outer brass armillary ring
        for ang_i in range(16):
            ang = TAU * ang_i / 16.0
            rx_a = int(round(cx + 3.6 * math.cos(ang)))
            ry_a = int(round((apex_y - 4) + 2.8 * math.sin(ang)))
            cv.px(rx_a, ry_a, c("yellow", 5 if math.cos(ang) < 0.2 else 3))
        cv.px(cx, apex_y - 4, c("teal", 4))
        cv.px(cx, max(1, apex_y - 7), c("yellow", 5))
    else:
        cv.vline(cx, max(1, apex_y - 5), apex_y + 2, c("yellow", 4))
        cv.rect(cx - 1, apex_y - 2, cx + 2, apex_y, c("orange", 3))
        cv.px(cx - 1, max(1, apex_y - 4), c("yellow", 5))
        cv.px(cx, max(1, apex_y - 5), c("yellow", 5))
        cv.px(cx + 1, max(1, apex_y - 4), c("yellow", 3))


def _draw_closed_double_doors(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    half_w: int,
) -> None:
    """Ornate closed brass-studded double wooden entrance doors (`darkwood`/`wood`/`yellow`)."""
    umber = c("soil", 0)
    for y in range(y_top, y_bot):
        dy = y_top + (half_w - 1) - y
        if dy > 0:
            lim = max(1, int(round(half_w * math.sqrt(max(0.0, 1.0 - (dy / float(half_w)) ** 1.7)))))
        else:
            lim = half_w
        for dx in range(-lim, lim + 1):
            x = cx + dx
            if abs(dx) == lim or (dy > 0 and y == y_top):
                cv.px(x, y, umber)
            elif dx == 0:
                cv.px(x, y, c("darkwood", 0))  # central door meeting seam
            else:
                plank = abs(dx) % 3
                if dx < 0:
                    col = c("wood", 5 if plank == 1 else 4)
                else:
                    col = c("wood", 4 if plank == 1 else 3)
                cv.px(x, y, col)

    # Brass stud rows + twin ring knockers
    for sy in range(y_top + half_w + 1, y_bot - 3, 5):
        for sdx in range(-half_w + 2, half_w - 1, 3):
            if sdx != 0:
                cv.px(cx + sdx, sy, c("yellow", 4 if sdx > 0 else 5))
    kn_y = (y_top + half_w + y_bot) // 2
    for kdx in (-3, 3):
        cv.rect(cx + kdx - 1, kn_y - 1, cx + kdx + 1, kn_y + 2, c("yellow", 4))
        cv.px(cx + kdx - 1, kn_y - 1, c("yellow", 5))


def make_bld_caravanserai_gate() -> Canvas:
    """7. Caravanserai North Courtyard Main Hall (`대상 숙소 카라반사라이 본관 회당`, 8x6 = 128x96):
    Deep 2.5-tile (40px) 3/4 flat sandstone roof terrace with woven shade carpets, central turquoise-gold
    3/4 dome, and closed ornate brass-studded double wooden entrance doors in the central pishtaq arch.
    """
    cv = Canvas(8, 6, TRANSPARENT)
    umber = c("soil", 0)

    # Minimal warm ground contact shadow along base
    _warm_contact_shadow(cv, 4, 93, 125, 95)

    # --- 1. Deep 2.5-Tile (40px) 3/4 Flat Sandstone Roof Terrace (`y=10..50`) ---
    # Left & Right wing terraces (`x=3..125, y=12..50` = 38px deep) + raised central hall terrace (`x=34..94, y=8..48` = 40px deep!)
    _draw_sandstone_terrace(cv, 3, 12, 125, 50, seed=23)
    # Cast shadow of raised central terrace onto right wing deck
    cv.rect(94, 14, 98, 48, c("cedar", 3))
    _draw_sandstone_terrace(cv, 34, 8, 94, 48, seed=31)

    # Woven crimson-gold & lapis shade carpets/mats laid flat on left & right 3/4 roof decks (like `palace`)!
    # Left roof shade carpet + wooden shade canopy posts
    cv.outline_box(10, 19, 28, 39, c("red", 2), c("wood", 2), hi=c("yellow", 4), sh=c("red", 1))
    cv.rect(12, 21, 26, 37, c("red", 3))
    cv.outline_box(14, 24, 24, 34, c("aka", 4), c("yellow", 4))
    # Right roof lapis-turquoise woven carpet + roof vent hatch
    cv.outline_box(100, 19, 118, 39, c("blue", 2), c("wood", 2), hi=c("yellow", 4), sh=c("blue", 1))
    cv.rect(102, 21, 116, 37, c("blue", 3))
    cv.outline_box(104, 24, 114, 34, c("teal", 3), c("yellow", 4))
    # Small wooden roof hatches & water jars on terrace
    cv.outline_box(40, 34, 47, 40, c("wood", 2), umber)
    cv.ellipse_fill(84, 37, 2.8, 2.8, c("brick", 4))
    cv.px(83, 36, c("brick", 5))

    # Central Turquoise-and-Gold 3/4 Dome sitting squarely inside the central roof terrace!
    _draw_dome_3q(cv, cx=64, drum_y=32, rx=16, ry=16, ramp_main="teal", ramp_warm="blue", finial_kind="crescent")
    # Gold chevron/rib inlay highlights on the turquoise dome
    for gx in (-8, -4, 0, 4, 8):
        cv.px(64 + gx, 24 + abs(gx) // 4, c("yellow", 4 if gx <= 0 else 3))

    # --- 2. Warm Sandstone Front Elevation (`y=50..93`) ---
    _draw_sandstone_ashlar(cv, 3, 50, 125, 92, row_h=6, brick_w=12, warm_mode=True)
    cv.vline(3, 12, 92, umber)
    cv.vline(124, 12, 92, umber)

    # Glazed Turquoise & Cobalt Mosaic Frieze across both wings (`y=52..57`)
    for wx0, wx1 in ((5, 36), (92, 123)):
        cv.outline_box(wx0, 52, wx1, 57, c("teal", 3), c("wood", 2))
        for tx in range(wx0 + 2, wx1 - 2, 4):
            cv.rect(tx, 53, tx + 2, 56, c("blue", 3))
            cv.px(tx + 2, 54, c("yellow", 4))

    # Symmetrical Arched Mashrabiya & Teal Windows on Left & Right Courtyard Hall Wings
    for wcx in (14, 26, 102, 114):
        for wy in range(63, 82):
            hw = 4 if wy >= 67 else max(1, 4 - (67 - wy))
            cv.hline(wcx - hw - 1, wcx + hw + 2, wy, c("cream", 5))
            cv.hline(wcx - hw, wcx + hw + 1, wy, umber)
            if hw >= 2 and wy < 81:
                cv.hline(wcx - hw + 1, wcx + hw, wy, c("teal", 2 if (wy % 2) else 3))
        cv.hline(wcx - 5, wcx + 6, 82, c("cream", 5))

    # --- 3. Projecting Central Pishtaq Portal (`x=36..92, y=42..93`) with Closed Double Doors ---
    cv.vline(92, 44, 92, c("cedar", 1))
    cv.outline_box(36, 42, 92, 93, c("cream", 4), umber, hi=c("cream", 6))
    # Outer turquoise & gold mosaic pishtaq border frame (`x=39..89, y=45..92`)
    cv.outline_box(39, 45, 89, 93, c("teal", 3), umber)
    for py in range(47, 92, 4):
        cv.px(41, py, c("yellow", 4))
        cv.px(86, py, c("yellow", 4))
        cv.px(41, py + 2, c("blue", 3))
        cv.px(86, py + 2, c("blue", 3))
    for px_t in range(41, 87, 4):
        cv.px(px_t, 47, c("yellow", 5))
        cv.px(px_t + 2, 47, c("blue", 3))

    # Inner recessed sandy-cream spandrel & pointed horseshoe arch (`x=44..84, y=50..92`)
    cv.outline_box(44, 50, 84, 93, c("cream", 5), umber)
    # Turquoise spandrel arabesque + twin gold medallions
    for y in range(51, 68):
        for x in range(45, 83):
            if (x + y) % 3 == 0:
                cv.px(x, y, c("teal", 4) if x < 64 else c("teal", 3))
            else:
                cv.px(x, y, c("blue", 2))
    for mcx in (49, 78):
        cv.ellipse_fill(mcx, 55, 2.5, 2.5, c("yellow", 4))
        cv.px(mcx - 1, 54, c("yellow", 5))

    # Carved sandstone arch voussoirs framing the recessed portal tympanum (`cx=64, y=54..92`)
    for y in range(54, 93):
        dy = 67 - y
        hw_out = 15 if dy <= 0 else max(2, int(round(15.0 * math.sqrt(max(0.0, 1.0 - (dy / 13.5) ** 1.7)))))
        hw_in = max(0, hw_out - 3)
        for dx in range(-hw_out, hw_out + 1):
            x = 64 + dx
            if abs(dx) >= hw_in:
                ang = (abs(dx) + y) // 3
                cv.px(x, y, c("cream", 6 if dx < 0 else 4) if ang % 2 == 0 else c("cedar", 4))
            else:
                # Carved geometric plaster tympanum above the wooden double doors
                cv.px(x, y, c("cedar", 2) if (x + y) % 2 == 0 else c("cream", 3))

    # Ornate Closed Brass-Studded Double Wooden Entrance Doors (`cx=64, y=63..92, half_w=10`)
    _draw_closed_double_doors(cv, cx=64, y_top=63, y_bot=92, half_w=10)

    # Warm Sandstone Plinth & Entrance Threshold Step (`y=89..94`)
    cv.rect(3, 89, 44, 93, c("cedar", 3))
    cv.rect(84, 89, 125, 93, c("cedar", 3))
    cv.hline(3, 44, 89, c("cream", 5))
    cv.hline(84, 125, 89, c("cream", 4))
    cv.outline_box(48, 90, 80, 94, c("cream", 5), umber, hi=c("cream", 6))

    _outline_opaque(cv, umber, ignore_cols={c("earth", 0)})
    return cv


def make_bld_astrologer_dome() -> Canvas:
    """8. Desert Astrologer's Golden Dome Observatory (`6x6` = `96x96`):
    Modeled directly on native `de-domed-hall`: deep 2-tile+ (`36px`, `y=10..46`) 3/4 receding flat
    sandstone roof terrace with raised parapet rim on N/W/E/S surrounding a centered 3/4 golden brass dome
    (with elliptical top ring + astrolabe finial), + 3-tile (`48px`, `y=46..94`) front sandstone wall & wooden double door.
    """
    cv = Canvas(6, 6, TRANSPARENT)
    umber = c("soil", 0)

    # Minimal warm ground contact shadow
    _warm_contact_shadow(cv, 5, 93, 92, 95)

    # --- 1. Unmistakable Deep 3/4 Receding Flat Sandstone Roof Terrace (`x=4..92, y=10..46` -> 36px deep!) ---
    _draw_sandstone_terrace(cv, 4, 10, 92, 46, seed=57)

    # Observatory details on the broad flat 3/4 roof deck:
    # Brass telescope on wooden tripod on left terrace (`x=12..23, y=22..36`)
    cv.px(15, 35, c("earth", 0))
    cv.px(19, 35, c("earth", 0))
    cv.vline(17, 29, 36, c("wood", 3))
    cv.px(15, 34, c("wood", 2))
    cv.px(19, 34, c("wood", 2))
    for i in range(7):
        cv.rect(13 + i, 28 - (i // 2), 15 + i, 30 - (i // 2), c("yellow", 5 if i < 4 else 3))
    cv.px(12, 29, c("teal", 5))

    # Roof access hatch & celestial star-chart stone slab on right terrace (`x=73..83, y=19..28`)
    cv.outline_box(73, 18, 82, 26, c("wood", 3), umber, hi=c("cedar", 5))
    cv.outline_box(74, 31, 83, 39, c("blue", 2), c("cedar", 2))
    cv.px(78, 35, c("yellow", 5))

    # --- 2. Centered 3/4 Blue-Mosaic Drum + Gadrooned Golden Brass Dome (`cx=48`) ---
    # Warm diagonal dome shadow cast onto the flat sandstone terrace floor (`lower-right`)
    cv.ellipse_fill(55, 34, 20.0, 5.8, c("cedar", 3))
    cv.ellipse_fill(53, 33, 17.5, 4.4, c("cedar", 2))

    # Gadrooned Golden Brass 3/4 Dome (`cx=48, drum_y=27, rx=19, ry=17`) with Elliptical Top Ring + Astrolabe Finial
    _draw_dome_3q(cv, cx=48, drum_y=27, rx=19, ry=17, ramp_main="yellow", ramp_warm="orange", finial_kind="astrolabe")

    # Blue-and-Turquoise Glazed Mosaic Cylindrical Drum (`y=24..35`) cleanly wrapping the dome base!
    for y in range(24, 36):
        dy_d = max(0, y - 30)
        hw = int(round(19.0 * math.sqrt(max(0.0, 1.0 - (dy_d / 6.0) ** 2))))
        for dx in range(-hw, hw + 1):
            x = 48 + dx
            nx = dx / 19.0
            if abs(dx) == hw or y == 35:
                col = umber
            elif y in (24, 25):
                col = c("yellow", 5 if nx < -0.15 else (4 if nx < 0.3 else 2))
            else:
                chk = ((x // 2) + (y // 2)) % 3
                if nx < -0.25:
                    col = c("teal", 4) if chk == 0 else c("blue", 3)
                elif nx < 0.35:
                    col = c("teal", 3) if chk == 0 else c("blue", 2)
                else:
                    col = c("blue", 1)
            cv.px(x, y, col)
    # Three arched celestial windows around the blue mosaic drum
    for dwx in (39, 48, 57):
        cv.rect(dwx - 1, 27, dwx + 2, 32, umber)
        cv.px(dwx, 28, c("yellow", 5))
        cv.px(dwx, 29, c("yellow", 4))

    # Shuttered brass meridian observatory slit on front-right of golden dome (`y=12..22`)
    for sy in range(12, 23):
        sx = 53 + (sy - 12) // 4
        cv.rect(sx, sy, sx + 3, sy + 1, c("wood", 1))
        cv.px(sx - 1, sy, c("yellow", 5))
        cv.px(sx + 1, sy, c("glass", 3))

    # --- 3. 3-Tile (`48px`, `y=46..94`) Carved Sandstone Front Elevation + Central Pishtaq & Wooden Double Door ---
    _draw_sandstone_ashlar(cv, 4, 46, 92, 92, row_h=6, brick_w=12, warm_mode=True)
    cv.vline(4, 10, 92, umber)
    cv.vline(91, 10, 92, umber)

    # Turquoise & gold celestial frieze band across left & right walls (`y=48..53`)
    for wx0, wx1 in ((6, 31), (65, 90)):
        cv.outline_box(wx0, 48, wx1, 53, c("blue", 2), c("wood", 2))
        for fx in range(wx0 + 3, wx1 - 2, 5):
            cv.px(fx, 50, c("yellow", 5))
            cv.px(fx + 2, 50, c("teal", 4))

    # Flanking pointed-arch stained-glass windows (`cx=18` and `cx=78`, `y=60..80`)
    for wcx in (18, 78):
        for wy in range(60, 80):
            hw = 5 if wy >= 65 else max(1, 5 - (65 - wy))
            cv.hline(wcx - hw - 1, wcx + hw + 2, wy, c("cream", 5))
            cv.hline(wcx - hw, wcx + hw + 1, wy, umber)
            if hw >= 2 and wy < 79:
                cv.hline(wcx - hw + 1, wcx + hw, wy, c("teal", 3) if wy < 66 else c("blue", 2))
        cv.px(wcx - 1, 68, c("yellow", 5))
        cv.px(wcx + 1, 73, c("teal", 5))
        cv.hline(wcx - 6, wcx + 7, 80, c("cream", 5))

    # Central Pishtaq Portal (`x=31..65, y=41..93`, rising slightly into south parapet like `domed-hall`!)
    cv.vline(65, 42, 92, c("cedar", 1))
    cv.outline_box(31, 40, 65, 93, c("cream", 4), umber, hi=c("cream", 6))
    # Recessed miniature cornice top on pishtaq (`y=40..47`)
    cv.rect(33, 42, 63, 47, c("cedar", 5))
    cv.hline(33, 63, 42, c("cedar", 2))
    # Glazed turquoise & gold portal arch frame (`x=34..62, y=49..92`)
    cv.outline_box(34, 49, 62, 93, c("teal", 3), umber)
    for py in range(51, 91, 4):
        cv.px(36, py, c("yellow", 5))
        cv.px(59, py, c("yellow", 4))
    cv.outline_box(38, 53, 58, 93, c("cream", 5), umber)
    for y in range(54, 66):
        for x in range(39, 57):
            cv.px(x, y, c("blue", 2) if (x + y) % 2 == 0 else c("teal", 3))

    # Wooden Double Doors at bottom center (`cx=48, y=61..92, half_w=8`)
    _draw_closed_double_doors(cv, cx=48, y_top=61, y_bot=92, half_w=8)
    # Golden sun-disc astronomical emblem on doors
    cv.ellipse_fill(48, 74, 2.8, 2.8, c("yellow", 4))
    cv.px(47, 73, c("yellow", 5))

    # Sandstone plinth & carved threshold step
    cv.rect(4, 89, 31, 93, c("cedar", 3))
    cv.rect(65, 89, 92, 93, c("cedar", 3))
    cv.outline_box(36, 90, 60, 94, c("cream", 5), umber, hi=c("cream", 6))

    _outline_opaque(cv, umber, ignore_cols={c("earth", 0)})
    return cv


def make_bld_spice_emporium() -> Canvas:
    """9. Silk-Road spice emporium: deep 3/4 flat adobe terrace, mashrabiya wood lattice, striped awning & spice sacks (7x5 = 112x80)."""
    cv = Canvas(7, 5, TRANSPARENT)
    umber = c("soil", 0)

    _warm_contact_shadow(cv, 6, 77, 107, 79)

    # --- 1. Deep 3/4 Flat-Terraced Adobe Roof (`x=5..107, y=4..32` = 28px deep!) ---
    _draw_sandstone_terrace(cv, 5, 4, 107, 32, seed=79)

    # Rooftop spice-drying reed mats (red sumac, golden saffron, orange turmeric) + terracotta jars
    for mx, col_a, col_b in ((14, c("red", 3), c("red", 4)), (37, c("yellow", 3), c("yellow", 5)), (60, c("orange", 3), c("orange", 4))):
        cv.outline_box(mx, 11, mx + 18, 23, c("straw", 3), c("wood", 2))
        cv.rect(mx + 2, 13, mx + 16, 21, col_a)
        for sx in range(mx + 3, mx + 15, 3):
            cv.px(sx, 15, col_b)
            cv.px(sx + 1, 18, col_b)
    for jx, jy in ((86, 14), (94, 17)):
        cv.ellipse_fill(jx + 1, jy + 4, 3.2, 2.2, c("cedar", 3))
        cv.ellipse_fill(jx, jy + 2, 3.2, 3.8, c("brick", 4))
        cv.ellipse_fill(jx - 1, jy + 1, 1.5, 2.0, c("brick", 5))
        cv.rect(jx - 2, jy - 2, jx + 2, jy, c("brick", 3))

    # Protruding cedar roof-beam ends under south parapet (`y=31..34`)
    for bx in range(11, 103, 10):
        cv.rect(bx, 31, bx + 3, 34, c("wood", 3))
        cv.px(bx, 31, c("wood", 5))

    # --- 2. Warm Adobe Elevation (`x=5..107, y=32..75`) ---
    _draw_sandstone_ashlar(cv, 5, 32, 107, 75, row_h=6, brick_w=13, warm_mode=True)
    cv.vline(5, 4, 75, umber)
    cv.vline(106, 4, 75, umber)

    # Twin Projecting Carved Mashrabiya Wood Lattice Windows (`x=12..38` and `x=74..100`, `y=35..49`)
    for wx0, wx1 in ((12, 38), (74, 100)):
        cv.rect(wx0 + 1, 49, wx1 + 1, 51, c("cedar", 2))
        cv.outline_box(wx0, 35, wx1, 49, c("wood", 3), umber, hi=c("cedar", 5), sh=c("wood", 1))
        for ly in range(37, 47):
            for lx in range(wx0 + 2, wx1 - 2):
                if (lx + ly) % 2 == 0:
                    cv.px(lx, ly, c("cedar", 4 if lx < (wx0 + wx1) // 2 else 3))
                else:
                    cv.px(lx, ly, c("wood", 1))
        cv.vline((wx0 + wx1) // 2, 36, 48, c("wood", 4))

    # Central Glazed Turquoise & Gold Merchant Signboard (`x=44..68, y=36..47`)
    cv.outline_box(44, 36, 68, 47, c("teal", 2), umber, hi=c("yellow", 4), sh=c("yellow", 2))
    cv.rect(46, 38, 66, 45, c("blue", 1))
    cv.hline(50, 62, 40, c("yellow", 5))
    cv.vline(56, 38, 43, c("yellow", 4))
    cv.px(51, 42, c("orange", 4))
    cv.px(61, 42, c("orange", 4))

    # --- 3. Sloped Striped Bazaar Fabric Awning (`x=3..109, y=50..62`) ---
    stripes = [
        (c("red", 4), c("red", 3), c("red", 2)),
        (c("cream", 6), c("straw", 4), c("straw", 3)),
        (c("teal", 4), c("teal", 3), c("teal", 2)),
        (c("cream", 6), c("straw", 4), c("straw", 3)),
    ]
    for dy in range(10):
        y = 50 + dy
        xl = 5 - (dy // 3)
        xr = 107 + (dy // 3)
        for x in range(xl, xr):
            s_idx = ((x - xl) // 7) % 4
            hi_c, mid_c, sh_c = stripes[s_idx]
            cv.px(x, y, hi_c if dy < 3 else (mid_c if dy < 7 else sh_c))
    for x in range(3, 109):
        s_idx = ((x - 3) // 7) % 4
        _, _, sh_c = stripes[s_idx]
        cv.px(x, 60, sh_c)
        if (x % 4) in (1, 2):
            cv.px(x, 61, sh_c)
            cv.px(x, 62, c("yellow", 4))
    cv.rect(6, 62, 106, 65, c("cedar", 1))

    # Central Arched Wooden Shop Door + Shaded Counter Alcoves
    cv.outline_box(45, 62, 67, 76, c("wood", 3), umber)
    _draw_closed_double_doors(cv, cx=56, y_top=63, y_bot=76, half_w=8)
    cv.rect(11, 63, 41, 73, c("wood", 1))
    cv.rect(71, 63, 101, 73, c("wood", 1))

    # --- 4. Colorful Open Burlap Spice Sacks Out Front (`y=64..77`) ---
    sack_specs = [
        (10, c("red", 3), c("red", 5)),
        (22, c("yellow", 3), c("yellow", 5)),
        (34, c("green", 2), c("green", 4)),
        (68, c("orange", 3), c("orange", 5)),
        (80, c("blue", 2), c("blue", 4)),
        (92, c("red", 2), c("aka", 5)),
    ]
    for sx, sp_sh, sp_hi in sack_specs:
        cv.outline_box(sx, 68, sx + 10, 77, c("straw", 3), umber, hi=c("straw", 4), sh=c("cedar", 2))
        cv.rect(sx + 1, 67, sx + 9, 70, c("straw", 4))
        cv.rect(sx + 2, 66, sx + 8, 69, sp_sh)
        cv.rect(sx + 3, 64, sx + 7, 67, sp_hi)
        cv.hline(sx + 3, sx + 7, 73, c("cedar", 2))

    _outline_opaque(cv, umber, ignore_cols={c("earth", 0)})
    return cv


def make_str_aqueduct_arch_h() -> Canvas:
    """10. Ancient desert sandstone aqueduct arch bridge (`6x3` = `96x48`):
    2px transparent left/right margins (`x=2..94` active!), capped at BOTH left (`x=2..19`) and right (`x=77..94`)
    ends by solid square 3/4 sandstone cistern fountain piers, with the open 3/4 turquoise water trough flowing
    cleanly between them over twin stone arches!
    """
    cv = Canvas(6, 3, TRANSPARENT)
    umber = c("soil", 0)

    # --- 1. Central Raised Aqueduct Trough (`x=18..78, y=5..20`) ---
    # North stone parapet wall (`y=5..9`)
    cv.rect(18, 5, 78, 9, c("cream", 5))
    cv.hline(18, 78, 5, umber)
    cv.hline(18, 78, 6, c("cream", 6))
    cv.hline(18, 78, 8, c("cedar", 2))  # inner shadow above water

    # Open 3/4 turquoise water channel (`x=16..80, y=9..15`) connecting both end cisterns!
    for y in range(9, 16):
        for x in range(16, 80):
            ripple = math.sin(TAU * (x / 20.0) + (y - 9) * 0.7)
            if y == 9:
                col = c("teal", 1)
            elif ripple > 0.65 and y in (11, 13):
                col = c("teal", 5)
            elif ripple > 0.12:
                col = c("teal", 4)
            elif ripple > -0.35:
                col = c("teal", 3)
            else:
                col = c("teal", 2)
            cv.px(x, y, col)

    # South stone parapet wall & cornice (`y=16..21`)
    cv.hline(18, 78, 16, c("cream", 6))
    cv.rect(18, 17, 78, 20, c("cedar", 5))
    cv.hline(18, 78, 20, c("cedar", 2))

    # --- 2. Central Span Spandrel & Twin Semicircular Arches (`x=18..78, y=21..45`) ---
    _draw_sandstone_ashlar(cv, 18, 21, 78, 45, row_h=5, brick_w=10, warm_mode=True)

    # Carve twin open semicircular arches (`cx=31` and `cx=65`, central pier `x=43..53`)
    for acx in (31, 65):
        acy = 35
        rx_void, ry_void = 10.0, 9.5
        for y in range(23, 47):
            for x in range(acx - 13, acx + 14):
                dx = x - acx
                dy = y - acy
                if y <= acy:
                    d_void = math.hypot(dx / rx_void, dy / ry_void)
                    d_ring = math.hypot(dx / (rx_void + 2.8), dy / (ry_void + 2.8))
                else:
                    d_void = abs(dx) / rx_void
                    d_ring = abs(dx) / (rx_void + 2.8)

                if d_void < 1.0:
                    # 3/4 inner barrel-vault thickness visible on left/top inside arch opening
                    dx_b = dx - 3.2
                    dy_b = dy - 1.8
                    in_back = (math.hypot(dx_b / rx_void, dy_b / ry_void) < 1.0) if y <= acy + 2 else (abs(dx_b) / rx_void < 1.0)
                    if not in_back and y < 45:
                        cv.px(x, y, c("cedar", 2 if y > 30 else 1))
                    else:
                        cv.px(x, y, TRANSPARENT)
                elif d_ring <= 1.0 and y < 45:
                    ang = int((math.atan2(dy, dx) + math.pi) * 7.0) if y <= acy else (y // 3)
                    cv.px(x, y, c("cream", 5) if ang % 2 == 0 else c("cedar", 4))

    # Central pier plinth (`x=43..53, y=42..46`)
    cv.outline_box(42, 42, 54, 46, c("cedar", 4), umber, hi=c("cream", 5))
    _warm_contact_shadow(cv, 43, 46, 54, 47)

    # --- 3. Solid Square Sandstone End-Piers / Enclosed Cistern Basins (`x=2..19` and `x=77..94`) ---
    for px0, px1, is_left in ((2, 19, True), (77, 94, False)):
        # 3/4 Top Square Stone Cistern Basin (`y=3..20`) — raised 1-2px above aqueduct wall
        cv.outline_box(px0, 3, px1, 20, c("cream", 5), umber, hi=c("cream", 6), sh=c("cedar", 4))
        # Recessed turquoise water reservoir inside the square stone cistern rim (`px0+3..px1-3, y=6..17`)
        cv.rect(px0 + 3, 6, px1 - 3, 17, c("teal", 3))
        cv.hline(px0 + 3, px1 - 3, 6, c("cedar", 2))   # N inner wall shadow
        cv.vline(px0 + 3, 6, 17, c("teal", 1))         # W inner wall shadow
        cv.rect(px0 + 5, 9, px1 - 4, 15, c("teal", 4))
        # Sparkling fountain bubble / ripple in center of cistern basin
        bcx = (px0 + px1) // 2
        cv.px(bcx, 11, c("teal", 5))
        cv.px(bcx - 1, 12, c("teal", 5))
        # Open sluice notch connecting cistern basin into the central trough (`y=9..15`)
        if is_left:
            cv.rect(px1 - 3, 9, px1, 15, c("teal", 3))
            cv.hline(px1 - 3, px1, 11, c("teal", 4))
        else:
            cv.rect(px0, 9, px0 + 3, 15, c("teal", 3))
            cv.hline(px0, px0 + 3, 11, c("teal", 4))

        # Solid Ashlar Sandstone End-Pier Elevation (`y=20..46`)
        _draw_sandstone_ashlar(cv, px0 + 1, 20, px1 - 1, 43, row_h=5, brick_w=8, warm_mode=True)
        cv.vline(px0 + 1, 20, 45, umber)
        cv.vline(px1 - 2, 20, 45, umber)
        # Carved lion/spout medallion relief on front face of each end-pier
        cv.outline_box(bcx - 3, 26, bcx + 4, 35, c("cream", 4), c("cedar", 2))
        cv.px(bcx, 29, c("yellow", 4))
        cv.vline(bcx, 30, 34, c("teal", 3))
        # Stepped stone plinth base + minimal warm contact shadow
        cv.outline_box(px0, 42, px1, 46, c("cedar", 4), umber, hi=c("cream", 5))
        _warm_contact_shadow(cv, px0 + 1, 46, px1, 47)

    # Ensure 2px left/right margins (`x=0,1` and `x=94,95`) remain strictly transparent!
    cv.rect(0, 0, 2, 48, TRANSPARENT)
    cv.rect(94, 0, 96, 48, TRANSPARENT)

    _outline_opaque(cv, umber, ignore_cols={c("earth", 0)})
    cv.rect(0, 0, 2, 48, TRANSPARENT)
    cv.rect(94, 0, 96, 48, TRANSPARENT)
    return cv


def make_prop_camel_caravan_pack() -> Canvas:
    """11. Resting two-humped caravan camel in 3/4 diagonal view (`3x3` = `48x48`):
    Warm umber outlines, minimal warm contact shadow, and angled 3/4 body clearly exposing the broad
    TOP PLANE of rolled Persian carpets & bulging saddlebags across its back!
    """
    cv = Canvas(3, 3, TRANSPARENT)
    umber = c("soil", 0)

    # Minimal warm desert contact shadow (`earth` 0) directly under resting belly & side parcel
    cv.ellipse_fill(25, 41, 16.0, 3.2, c("earth", 0))

    # --- 1. Resting Camel Body Angled in 3/4 View (front-left chest -> rear-right rump) ---
    cv.ellipse_fill(27, 32, 13.5, 7.5, c("cedar", 4))
    cv.ellipse_fill(23, 30, 10.5, 6.5, c("cedar", 5))
    cv.ellipse_fill(31, 35, 10.0, 5.2, c("cedar", 3))

    # Tucked resting legs folded neatly along front-left & lower flank
    cv.ellipse_fill(16, 37, 5.8, 2.8, c("cedar", 4))
    cv.ellipse_fill(29, 39, 6.5, 2.6, c("cedar", 3))
    cv.rect(11, 37, 14, 39, c("wood", 2))
    cv.rect(23, 39, 26, 41, c("wood", 2))
    # Tail at rear-right (`x=40..42, y=28..36`)
    cv.vline(41, 29, 36, c("cedar", 3))
    cv.rect(40, 35, 42, 38, c("wood", 2))

    # --- 2. Broad 3/4 Saddle Blanket & Bulging Side Saddlebags (`x=15..39, y=15..34`) ---
    # Wide 3/4 top deck of crimson-and-gold woven saddle blanket (`y=16..26`) + hanging side flap (`y=26..34`)
    cv.ellipse_fill(27, 21, 11.5, 5.8, c("red", 4))   # broad lit TOP plane of blanket!
    cv.rect(17, 22, 38, 33, c("red", 3))
    cv.rect(18, 24, 37, 31, c("aka", 4))
    cv.hline(17, 38, 32, c("yellow", 4))
    for tx in range(18, 38, 3):
        cv.px(tx, 33, c("yellow", 5))

    # Bulging leather & woven saddlebag pannier on visible front-left/bottom-left flank (`x=17..35, y=24..32`)
    cv.outline_box(18, 24, 35, 32, c("cedar", 3), c("wood", 1), hi=c("cedar", 5), sh=c("wood", 2))
    cv.hline(19, 34, 27, c("yellow", 4))
    cv.px(23, 28, c("yellow", 5))
    cv.px(30, 28, c("yellow", 5))

    # --- 3. Broad 3/4 TOP PLANE of Three Rolled Persian Carpets Strapped Across Back (`y=10..24`) ---
    # Front-most hump tip peeking ahead of pack (`x=16..21, y=12..17`) & rear hump tip (`x=34..39, y=15..20`)
    cv.ellipse_fill(18, 14, 3.2, 3.5, c("cedar", 5))
    cv.ellipse_fill(36, 17, 3.0, 3.2, c("cedar", 4))

    # Three thick rolled carpets laid transversely in 3/4 view so their BROAD TOP SURFACES (`15x5px` each,
    # stepping down-right in 3/4 perspective!) AND circular spiral cut ends at front-left are prominent!
    carpet_rolls = [
        # (x0, y0, top_hi, top_mid, pat_col, end_ring)
        (18, 10, c("blue", 4), c("blue", 3), c("yellow", 5), c("cream", 5)),
        (21, 14, c("red", 4), c("red", 3), c("yellow", 5), c("straw", 5)),
        (24, 18, c("teal", 4), c("teal", 3), c("orange", 4), c("cream", 5)),
    ]
    for rx0, ry0, c_hi, c_mid, c_pat, c_end in carpet_rolls:
        # Broad 3/4 cylinder top surface (15px wide x 5px deep)
        cv.rect(rx0, ry0, rx0 + 15, ry0 + 3, c_hi)
        cv.rect(rx0, ry0 + 3, rx0 + 15, ry0 + 5, c_mid)
        cv.hline(rx0, rx0 + 15, ry0, umber)
        for px_i in range(rx0 + 3, rx0 + 14, 3):
            cv.px(px_i, ry0 + 1, c_pat)
            cv.px(px_i + 1, ry0 + 2, c_pat)
        # Spiral rolled carpet cut-end facing front-left
        cv.ellipse_fill(rx0, ry0 + 2, 2.4, 2.4, c_end)
        cv.px(rx0, ry0 + 2, c_mid)

    # Leather cinch straps wrapping over the broad carpet top plane
    for sx in (25, 32):
        cv.vline(sx, 10, 25, c("wood", 2))
        cv.px(sx, 12, c("yellow", 4))
        cv.px(sx, 16, c("yellow", 4))

    # Gleaming Brass Water Jugs hanging at side of saddlebag (`x=29..36, y=25..34`)
    cv.ellipse_fill(33, 30, 3.0, 3.5, c("orange", 3))
    cv.ellipse_fill(32, 29, 1.8, 2.2, c("yellow", 4))
    cv.px(32, 28, c("yellow", 5))
    cv.rect(32, 25, 35, 27, c("yellow", 4))

    # --- 4. Curved 3/4 Camel S-Neck & Expressive Head at Upper-Left (`x=5..17, y=9..32`) ---
    for i in range(13):
        nx = 14 - (i // 3)
        ny = 30 - i
        cv.rect(nx - 2, ny - 2, nx + 4, ny + 2, c("cedar", 4))
        cv.rect(nx - 2, ny - 2, nx + 1, ny + 1, c("cedar", 5))
        cv.px(nx - 3, ny + 1, c("cedar", 2))

    cv.ellipse_fill(11, 14, 4.4, 3.2, c("cedar", 5))
    cv.ellipse_fill(7, 15, 3.0, 2.4, c("cedar", 5))
    cv.hline(6, 13, 12, c("cedar", 6))
    cv.rect(12, 9, 14, 12, c("cedar", 4))
    cv.rect(14, 10, 16, 13, c("cedar", 3))
    cv.px(10, 13, umber)
    cv.px(10, 12, c("cream", 6))
    cv.hline(7, 14, 16, c("red", 3))
    cv.px(9, 16, c("yellow", 5))

    # Companion rolled rug & tied spice parcel on ground at front-right (`x=32..43, y=35..43`)
    _warm_contact_shadow(cv, 32, 42, 44, 44)
    cv.outline_box(32, 35, 43, 42, c("teal", 3), umber, hi=c("teal", 4), sh=c("teal", 2))
    cv.vline(37, 35, 42, c("yellow", 4))
    cv.hline(32, 43, 38, c("red", 4))

    _outline_opaque(cv, umber, ignore_cols={c("earth", 0)})
    return cv


def make_in_hookah_divan_lounge() -> Canvas:
    """12. Sultan's crimson-gold silk cushion divan sofa & low brass tray table with turquoise glass hookah (4x3 = 64x48)."""
    cv = Canvas(4, 3, TRANSPARENT)
    umber = c("soil", 0)

    # Minimal warm ground contact shadow
    _warm_contact_shadow(cv, 5, 37, 45, 39)
    cv.ellipse_fill(52, 42, 8.5, 2.2, c("earth", 0))

    # --- Sultan's Crimson-Gold Silk Divan Sofa (`x=3..45, y=6..38`) ---
    cv.outline_box(4, 7, 44, 17, c("wood", 3), umber, hi=c("yellow", 4))
    cv.ellipse_fill(24, 8, 8.0, 3.2, c("wood", 4))
    cv.hline(18, 30, 6, c("yellow", 5))
    for fx in (5, 42):
        cv.rect(fx, 4, fx + 2, 8, c("yellow", 5))

    # Deep 3/4 Tufted Crimson-Damask Silk Seat Plane (`x=5..43, y=16..29`)
    cv.rect(5, 16, 43, 29, c("red", 3))
    cv.rect(6, 17, 42, 27, c("aka", 4))
    for ty in (19, 23):
        for tx in range(9, 40, 6):
            off = 3 if ty == 23 else 0
            cv.px(tx + off, ty, c("yellow", 5))
            cv.px(tx + off + 1, ty + 1, c("red", 2))

    # Front scalloped crimson skirt & gilded apron + turned wooden feet (`y=28..37`)
    cv.rect(5, 28, 43, 34, c("red", 2))
    cv.hline(5, 43, 28, c("yellow", 4))
    for sx in range(7, 42, 4):
        cv.px(sx, 33, c("yellow", 4))
        cv.px(sx, 34, c("yellow", 5))
    for lx in (6, 23, 40):
        cv.rect(lx, 34, lx + 3, 38, c("wood", 3))
        cv.px(lx, 37, c("yellow", 4))

    # Rolled silk bolster armrests (`x=3..9` & `x=39..45`)
    for ax0, ax1 in ((3, 9), (39, 45)):
        cv.outline_box(ax0, 14, ax1, 29, c("red", 3), umber, hi=c("red", 4), sh=c("aka", 2))
        cv.hline(ax0 + 1, ax1 - 1, 21, c("yellow", 4))

    # Jewel-toned silk throw pillows along backrest (`y=9..19`)
    pillows = [
        (8, 10, c("yellow", 4), c("yellow", 5), c("orange", 3)),
        (16, 9, c("teal", 3), c("teal", 5), c("teal", 2)),
        (25, 9, c("red", 4), c("red", 5), c("aka", 3)),
        (33, 10, c("pink", 3), c("pink", 4), c("pink", 2)),
    ]
    for px0, py0, p_mid, p_hi, p_sh in pillows:
        cv.outline_box(px0, py0, px0 + 8, py0 + 10, p_mid, umber, hi=p_hi, sh=p_sh)
        cv.px(px0 + 4, py0 + 5, c("yellow", 5))

    # --- Low Engraved Brass Tray Table (`x=43..61, y=28..42`) ---
    cv.rect(46, 35, 49, 41, c("wood", 3))
    cv.rect(55, 35, 58, 41, c("wood", 2))
    cv.hline(47, 57, 38, c("wood", 4))
    cv.ellipse_fill(52, 33, 9.0, 4.6, c("orange", 3))
    cv.ellipse_fill(52, 32, 7.8, 3.6, c("yellow", 4))
    cv.ellipse_fill(51, 31, 5.2, 2.2, c("yellow", 5))
    cv.rect(45, 30, 48, 33, c("teal", 4))
    cv.px(46, 30, c("yellow", 5))

    # --- Ornate Turquoise Glass Hookah (`x=49..58, y=9..34`) ---
    cv.ellipse_fill(54, 31, 4.2, 3.0, c("teal", 2))
    cv.ellipse_fill(54, 30, 3.2, 2.4, c("teal", 4))
    cv.rect(52, 25, 57, 29, c("glass", 4))
    cv.px(52, 28, c("glass", 6))
    cv.px(53, 30, c("teal", 5))
    cv.hline(51, 58, 33, c("yellow", 4))

    cv.vline(54, 13, 25, c("yellow", 4))
    cv.vline(55, 14, 25, c("orange", 3))
    cv.hline(52, 57, 19, c("yellow", 5))
    cv.hline(51, 58, 14, c("yellow", 4))

    cv.rect(52, 11, 57, 14, c("brick", 4))
    cv.px(53, 9, c("orange", 5))
    cv.px(54, 9, c("red", 4))
    cv.px(54, 10, c("yellow", 5))

    hose_pts = [
        (52, 23), (50, 24), (49, 26), (48, 28), (46, 29),
        (44, 28), (43, 26), (42, 24), (41, 22),
    ]
    for idx, (hx, hy) in enumerate(hose_pts):
        cv.px(hx, hy, c("red", 4) if idx % 2 == 0 else c("yellow", 4))
        cv.px(hx, hy + 1, c("aka", 2))
    cv.rect(39, 20, 42, 22, c("yellow", 5))

    _outline_opaque(cv, umber, ignore_cols={c("earth", 0)})
    return cv


def build_all() -> list[dict]:
    return [
        # Part A — 6 Seamless 4x4 Terrains
        {
            "id": "de-f18-ter-dune-sand",
            "name": "사막 황금 모래언덕 바탕",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["desert-east", "terrain", "sand", "dune", "seamless"],
            "description": "바람결 물결 무늬가 64x64 토로이달로 자연스럽게 이어지는 황금빛 사막 모래언덕 바닥.",
            "canvas": make_ter_dune_sand(),
        },
        {
            "id": "de-f18-ter-oasis-water",
            "name": "오아시스 에메랄드 수면",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["desert-east", "terrain", "oasis", "water", "seamless"],
            "description": "잔잔한 청록빛 에메랄드 물결과 은은한 윤슬이 감도는 오아시스 수면 타일.",
            "canvas": make_ter_oasis_water(),
        },
        {
            "id": "de-f18-ter-palm-turf",
            "name": "오아시스 야자수 풀밭",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["desert-east", "terrain", "oasis", "grass", "turf", "seamless"],
            "description": "오아시스 수변을 따라 푸르게 자라난 부드러운 야자수 풀밭 바닥.",
            "canvas": make_ter_palm_turf(),
        },
        {
            "id": "de-f18-ter-sandstone-road",
            "name": "사암 대상로 포장길",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["desert-east", "terrain", "sandstone", "road", "paver", "seamless"],
            "description": "실크로드 대상들이 오가는 정교한 마름돌 사암 블록 포장 도로.",
            "canvas": make_ter_sandstone_road(),
        },
        {
            "id": "de-f18-ter-canyon-gravel",
            "name": "붉은 협곡 자갈길",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["desert-east", "terrain", "canyon", "gravel", "earth", "seamless"],
            "description": "적황토 협곡 흙바닥 위에 자잘한 자갈 무리가 흩뿌려진 사막 협곡 길.",
            "canvas": make_ter_canyon_gravel(),
        },
        {
            "id": "de-f18-ter-palace-mosaic",
            "name": "술탄 궁전 청록 타일 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["desert-east", "terrain", "palace", "mosaic", "tile", "indoor", "seamless"],
            "description": "8각 청록 별 문양과 청금석 십자 타일이 정교하게 맞물리는 술탄 궁전 실내 모자이크 바닥.",
            "canvas": make_ter_palace_mosaic(),
        },
        # Part B — 6 Rich 3/4 Landmarks & Interiors (VQA Q01 Revised)
        {
            "id": "de-f18-bld-caravanserai-gate",
            "name": "대상 숙소 카라반사라이 본관 회당",
            "type": "building",
            "w": 8,
            "h": 6,
            "tags": ["desert-east", "building", "caravanserai", "hall", "sandstone", "dome"],
            "description": "깊은 3/4 사암 평지붕 테라스와 그늘 융단, 중앙 청록·황금 돔, 닫힌 황동 징 장식 양개 목문을 갖춘 카라반사라이 본관 회당.",
            "canvas": make_bld_caravanserai_gate(),
        },
        {
            "id": "de-f18-bld-astrologer-dome",
            "name": "사막 천문대 황금 돔 탑",
            "type": "building",
            "w": 6,
            "h": 6,
            "tags": ["desert-east", "building", "observatory", "dome", "brass", "sandstone"],
            "description": "넓은 3/4 사암 옥상 난간 테라스 중앙에 아스트롤라베 첨탑이 달린 황금 돔이 솟고 하단 양개 목문이 달린 사막 천문대.",
            "canvas": make_bld_astrologer_dome(),
        },
        {
            "id": "de-f18-bld-spice-emporium",
            "name": "실크로드 향신료 대상관",
            "type": "building",
            "w": 7,
            "h": 5,
            "tags": ["desert-east", "building", "shop", "spice", "bazaar", "mashrabiya"],
            "description": "깊은 3/4 평지붕 건조 매트, 조각 마슈라비야 목재 격자창, 줄무늬 천막과 오색 향신료 자루가 늘어선 실크로드 대상관.",
            "canvas": make_bld_spice_emporium(),
        },
        {
            "id": "de-f18-str-aqueduct-arch-h",
            "name": "고대 사막 수로 아치교",
            "type": "structure",
            "w": 6,
            "h": 3,
            "tags": ["desert-east", "structure", "aqueduct", "arch", "cistern", "sandstone"],
            "description": "양 끝이 사각 사암 저수조 기둥으로 마감되고 그 사이 3/4 상부 수로 홈에 청록 물줄기가 흐르는 고대 사막 쌍아치 수로교.",
            "canvas": make_str_aqueduct_arch_h(),
        },
        {
            "id": "de-f18-prop-camel-caravan-pack",
            "name": "짐 실은 쌍봉낙타와 융단 짐꾸러미",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": ["desert-east", "prop", "camel", "caravan", "carpet", "pack"],
            "description": "넓은 3/4 윗면으로 말린 페르시아 융단 세 필과 안장 자루, 황동 물병이 한눈에 보이는 휴식 중인 대상 낙타.",
            "canvas": make_prop_camel_caravan_pack(),
        },
        {
            "id": "de-f18-in-hookah-divan-lounge",
            "name": "술탄 비단 쿠션 디반과 물담배",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["desert-east", "interior", "divan", "sofa", "hookah", "palace"],
            "description": "따뜻한 암갈색 윤곽선으로 마감한 진홍·황금 비단 디반 소파와 낮은 황동 찻상, 청록 유리 물담배 라운지 세트.",
            "canvas": make_in_hookah_divan_lounge(),
        },
    ]


if __name__ == "__main__":
    verify_and_publish(WORKER_ID, THEME_SLUG, build_all())
