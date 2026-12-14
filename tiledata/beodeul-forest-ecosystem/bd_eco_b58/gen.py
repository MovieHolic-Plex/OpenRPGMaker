#!/usr/bin/env python3
"""BD_ECO micro-batch bd_eco_b58 generator (OPRN v5 + Derek Yu v3.1 craft).

Target:
  - bd-eco-elder-roman-ruin (96x96 px = 6x6 tiles): Colossal 3/4 banyan-like
    ancient oak whose thick roots envelop broken Roman marble columns and a
    mossy stone pediment.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b58/pieces"


def paint_tuft(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    t: int,
    shape: int = 0,
) -> None:
    """Paint a crisp 3-7px stepped pixel leaf/moss cluster (zero 1px noise, zero smooth circles)."""
    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_banyan_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    dark_right: bool = True,
    cast_shadow_on: tuple[str, ...] = (),
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, or strangler root."""
    max_t = mc.ramp_len(mat) - 1
    painted: set[tuple[int, int]] = set()
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        dx_seg = x1 - x0
        dy_seg = y1 - y0
        horiz_bias = abs(dx_seg) > abs(dy_seg) * 1.25
        steps = max(int(math.hypot(dx_seg, dy_seg) * 2.8), 2)
        for s in range(steps + 1):
            u = s / steps
            cx = x0 + dx_seg * u
            cy = y0 + dy_seg * u
            rad = r0 + (r1 - r0) * u
            ix0 = int(math.floor(cx - rad))
            ix1 = int(math.ceil(cx + rad))
            ry = rad * (0.82 if horiz_bias else 0.68)
            iy0 = int(math.floor(cy - ry))
            iy1 = int(math.ceil(cy + ry))
            span_x = max(1.0, float(ix1 - ix0))
            span_y = max(1.0, float(iy1 - iy0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.85, rad)
                    ny = (py - cy) / max(0.75, ry)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    # 45-deg top-left cylindrical lighting + chunky bark plates
                    rel_x = (px - ix0) / span_x
                    rel_y = (py - iy0) / span_y
                    rel = (0.42 * rel_x + 0.58 * rel_y) if horiz_bias else (0.76 * rel_x + 0.24 * rel_y)
                    plate = ((py // 4) + (px // 3)) % 3
                    if rel < 0.24:
                        tone = 4 + lit_bias
                    elif rel < 0.50:
                        tone = (4 if plate == 0 and rel < 0.36 else 3) + lit_bias
                    elif rel < 0.74:
                        tone = (2 if plate != 2 else 1) + min(0, lit_bias)
                    elif rel < 0.89:
                        tone = 1
                    else:
                        tone = 0 if dark_right else 1
                    mc.P(px, py, mat, max(0, min(max_t, tone)))
                    painted.add((px, py))

    # Contact occlusion shadow where strangler roots wrap directly across stone/marble ruins
    if cast_shadow_on:
        for (px, py) in painted:
            for ox, oy in ((1, 1), (0, 1), (1, 0)):
                tx, ty = px + ox, py + oy
                if (tx, ty) not in painted:
                    g = mc.get(tx, ty)
                    if g and g[0] in cast_shadow_on:
                        mc.P(tx, ty, g[0], max(0, g[1] - 2))


def draw_fluted_roman_column(
    mc: MaterialCanvas,
    cx: int,
    y_top: int,
    rx: int,
    ry: int,
    shaft_h: int,
    *,
    broken_right: bool = True,
) -> None:
    """Sculpt a standing broken 3/4 fluted Roman marble column + stepped plinth base."""
    # 1. Moulded 3/4 square stone plinth & torus base (unmistakable 3/4 top ledge)
    plinth_y = y_top + shaft_h - 1
    mc.box3(cx - rx - 2, plinth_y, (rx + 2) * 2 + 1, top=3, front=4, mat="slate_stone", tt=4, ft=2, seed=31)
    mc.box3(cx - rx - 1, plinth_y - 2, (rx + 1) * 2 + 1, top=2, front=2, mat="roman_marble", tt=5, ft=3, seed=37)

    # 2. Cylindrical 3/4 fluted marble shaft (45-deg top-left lit cylinder + vertical 2px flutes)
    for dy in range(shaft_h):
        py = y_top + dy
        for dx in range(-rx, rx + 1):
            px = cx + dx
            nx = dx / float(max(1, rx))
            # Stepped diagonal fracture notch at upper-right of broken shaft
            if broken_right and dx >= 2 and dy < (dx - 1) * 2 - 1:
                continue
            bot_curve = int(round((ry - 1) * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if dy > shaft_h - 3 + bot_curve:
                continue
            if dx == -rx:
                tone = 4
            elif dx == rx:
                tone = 0
            else:
                if nx < -0.45:
                    base_t = 5
                elif nx < 0.05:
                    base_t = 4
                elif nx < 0.48:
                    base_t = 3
                else:
                    base_t = 1
                # Fluted vertical channels every 3px (chunky >=2px readable bands)
                flute = (dx + rx) % 3
                if flute == 1 and dy > ry + 1 and dy < shaft_h - 2:
                    base_t = max(1, base_t - 1)
                # Subtle horizontal drum joint seam midway down the column
                if dy in (shaft_h // 2, shaft_h // 2 + 1) and flute != 0:
                    base_t = max(1, base_t - (1 if dy == shaft_h // 2 else 0))
                tone = base_t
            mc.P(px, py, "roman_marble", tone)

    # 3. Unmistakable 3/4 elliptical broken top plane (35%+ top-surface readability)
    for dy in range(-ry, ry + 2):
        for dx in range(-rx, rx + 1):
            # Stepped broken fracture shelf on right half of the column top
            y_off = 2 if (broken_right and dx >= 2) else (1 if (broken_right and dx == 1) else 0)
            d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
            if d <= 1.05:
                px, py = cx + dx, y_top + dy + y_off
                if dy == ry or (d >= 0.76 and dy > 0 and dx < rx - 1):
                    tone = 6  # Crisp sunlit 1px front rim bevel
                elif d >= 0.80 and dy <= 0:
                    tone = 3  # Far rim edge (no dark ring on sunlit top-left!)
                elif dx >= 2 and broken_right:
                    tone = 4  # Recessed fractured stone shelf
                elif dx <= 0 and dy <= 0:
                    tone = 6  # Brightest sunlit top-left marble plane
                else:
                    tone = 5
                mc.P(px, py, "roman_marble", tone)
    # 2px fracture step riser between higher left break and lower right break
    if broken_right:
        mc.R(cx + 1, y_top - 1, 2, 3, "roman_marble", 2)


def draw_sunken_pediment_ruin(mc: MaterialCanvas) -> None:
    """Sculpt a mossy broken Roman temple pediment + cracked architrave enveloped by roots."""
    # Deep cavernous hollow beneath the cracked temple entablature (banyan root cave)
    mc.R(38, 73, 30, 11, "oak_foliage", 0)
    mc.R(41, 71, 24, 3, "oak_bark", 0)

    # 1. Left & Right broken 3/4 architrave + stylobate blocks (split at x=52..56 by central root!)
    # Left architrave block (x=34..52, y=69..83) -> 4px 3/4 top ledge + carved front frieze
    mc.box3(34, 77, 18, top=3, front=4, mat="slate_stone", tt=3, ft=1, seed=41)
    mc.box3(35, 69, 17, top=4, front=6, mat="roman_marble", tt=5, ft=3, seed=43)
    # Carved dentil relief blocks along left frieze (2x2 chunky stone teeth, zero 1px noise)
    for dx in range(37, 50, 4):
        mc.R(dx, 74, 2, 2, "roman_marble", 1)
        mc.R(dx + 2, 74, 2, 2, "roman_marble", 4)

    # Right architrave block (x=56..73, y=70..85, slightly sunken Y+1 for ancient ruin tilt)
    mc.box3(56, 78, 17, top=3, front=4, mat="slate_stone", tt=3, ft=1, seed=47)
    mc.box3(56, 70, 16, top=4, front=6, mat="roman_marble", tt=4, ft=2, seed=53)
    for dx in range(58, 70, 4):
        mc.R(dx, 75, 2, 2, "roman_marble", 1)
        mc.R(dx + 2, 75, 2, 2, "roman_marble", 3)

    # 2. Recessed triangular pediment tympanum front face (x=37..69, apex=(53, 57), base_y=69)
    apex_x, apex_y, base_y = 53, 57, 69
    half_span = 16
    for py in range(apex_y, base_y + 1):
        u = (py - apex_y) / max(1.0, float(base_y - apex_y))
        hw = int(round(half_span * u))
        for px in range(apex_x - hw, apex_x + hw + 1):
            # Overhang shadow directly beneath raking cornice + cool slate stone recess
            _, ct = tex_cluster(px, py, "slate_stone", 2 if px < apex_x else 1, s=61, scale=3, amt=0.25)
            if py <= apex_y + 2 or abs(px - apex_x) >= hw - 1:
                ct = min(ct, 1)
            mc.P(px, py, "slate_stone", max(0, min(3, ct)))

    # Chunky carved Roman sun-medallion & stepped eagle-wing relief inside tympanum
    mc.R(51, 63, 5, 4, "roman_marble", 3)
    mc.R(51, 63, 3, 2, "roman_marble", 5)
    mc.R(46, 65, 4, 2, "roman_marble", 3)
    mc.R(44, 66, 3, 2, "roman_marble", 4)
    mc.R(57, 65, 4, 2, "roman_marble", 2)
    mc.R(60, 66, 3, 2, "roman_marble", 2)

    # 3. Sloped 3/4 Raking Pediment Roof Slabs (5px deep receding 3/4 top roof plane + 2px cornice fascia!)
    # Back roof ridge apex at (53, 51), front cornice apex at (53, 56) -> unmistakable 3/4 roof top surface!
    for dx in range(-19, 20):
        px = apex_x + dx
        slope_drop = int(round(abs(dx) * 0.68))
        # Broken weathered notch near right eave
        if dx in (11, 12):
            slope_drop += 1
        y_back = 51 + slope_drop
        y_front_bevel = y_back + 4
        is_left_slope = dx <= 0
        # 5px deep 3/4 top roof slab
        for ry_off in range(5):
            py = y_back + ry_off
            if ry_off == 0:
                t = 4 if is_left_slope else 3  # Far back roof edge (clean sel-out, never pitch black)
            elif ry_off == 4:
                t = 6 if is_left_slope else 5  # Crisp 1px front cornice bevel
            else:
                base_top = 5 if is_left_slope else 4
                _, t = tex_cluster(px, py, "roman_marble", base_top, s=71, scale=3, amt=0.24)
                if is_left_slope and ry_off in (1, 2) and dx > -15:
                    t = min(6, t + 1)
            mc.P(px, py, "roman_marble", max(2, min(6, t)))
        # 2px moulded front cornice fascia + 1px dark under-cornice soffit lip
        mc.P(px, y_front_bevel + 1, "roman_marble", 3 if is_left_slope else 2)
        mc.P(px, y_front_bevel + 2, "roman_marble", 1 if is_left_slope else 0)

    # Lush stepped moss cushions growing across the 3/4 pediment roof slopes & broken architrave
    moss_pads = [
        (42, 59, 6, 3, 4),
        (41, 58, 4, 2, 5),
        (60, 58, 7, 3, 3),
        (59, 57, 5, 2, 4),
        (65, 62, 6, 3, 2),
        (40, 70, 6, 3, 4),
        (64, 71, 6, 3, 3),
    ]
    for mx, my, mw, mh, mt in moss_pads:
        paint_tuft(mc, mx, my, mw, mh, "moss_olive", mt, shape=mx + my)


def draw_fallen_column_drum(mc: MaterialCanvas, x0: int, y0: int) -> None:
    """Sculpt a foreground Y-staggered toppled fluted Roman column drum (x0..x0+18, y0..y0+13)."""
    # Horizontal-angled 3/4 cylinder barrel (broad lit 3/4 top surface + fluted curved front)
    drum_len = 15
    ry_v = 5
    for lx in range(drum_len):
        px = x0 + 3 + lx
        y_shift = lx // 5  # Slight 3/4 perspective tilt toward front-right
        cy = y0 + 6 + y_shift
        for dy in range(-ry_v, ry_v + 1):
            py = cy + dy
            ny = dy / float(ry_v)
            if lx >= drum_len - 2 and abs(dy) >= ry_v:
                continue
            if dy == -ry_v:
                tone = 4
            elif dy == ry_v:
                tone = 0
            elif ny < -0.35:
                tone = 6 if (lx % 4 != 3) else 5  # Broad sunlit 3/4 upper barrel plane
            elif ny < 0.15:
                tone = 5 if (dy != -1) else 4  # Longitudinal marble flute ridge
            elif ny < 0.55:
                tone = 3 if (dy != 2) else 2
            else:
                tone = 1
            mc.P(px, py, "roman_marble", tone)

    # Elliptical 3/4 fractured cross-section face on the front-left end of the fallen drum
    ecx, ecy = x0 + 3, y0 + 6
    erx, ery = 3, 5
    for dy in range(-ery, ery + 1):
        for dx in range(-erx, erx + 1):
            d = (dx / float(erx)) ** 2 + (dy / float(ery)) ** 2
            if d <= 1.08:
                px, py = ecx + dx, ecy + dy
                if d >= 0.72:
                    tone = 6 if (dx <= 0 and dy <= 1) else (1 if dy >= 3 else 4)
                elif dx <= 0 and dy <= 0:
                    tone = 5
                else:
                    tone = 3
                mc.P(px, py, "roman_marble", tone)

    # Moss tuft & weathered crack clinging to the toppled marble drum
    paint_tuft(mc, x0 + 11, y0 + 3, 6, 3, "moss_olive", 4, shape=3)
    paint_tuft(mc, x0 + 13, y0 + 4, 5, 2, "moss_olive", 3, shape=2)


def sculpt_oak_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
) -> None:
    """Sculpt a jagged stepped Keyaki/Oak foliage lobe (2-6px leaf-tuft shelves, ZERO radial blobs)."""
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-2, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx, ry - 1),
        (-rx + 3, -1, 7, ry),
        (rx - 3, 1, 7, ry),
        (-2, -ry + 2, rx + 1, 5),
        (2, ry - 2, rx + 1, 5),
        (-rx // 3, -ry + 1, max(5, rx // 2 + 2), 4),
        (rx // 3, -ry + 2, max(5, rx // 2 + 1), 4),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        jy = ((seed + idx * 3) % 2) if idx >= 6 else 0
        bx = cx + ox + jx - bw // 2
        by = cy + oy + jy - bh // 2
        for dy in range(max(3, bh)):
            for dx in range(max(4, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                if bw >= 7 and (dy == 0 or dy == bh - 1) and (dx == 1 or dx == bw - 2):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 1:
                    lobe_pts.add((px, py))

    if not lobe_pts:
        return

    # Deep inter-lobe shadow pockets separating foreground leaf shelves from background lobes
    if crevice_top:
        for (px, py) in lobe_pts:
            for oy in (-1, -2):
                if (px, py + oy) not in lobe_pts and mc.on(px, py + oy):
                    g = mc.get(px, py + oy)
                    if g and g[0] == "oak_foliage":
                        drop = 1 if (g[1] >= 4 and oy == -2) else 2
                        mc.P(px, py + oy, "oak_foliage", max(1, g[1] - drop))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 2:
                g = mc.get(px - 1, py)
                if g and g[0] == "oak_foliage":
                    mc.P(px - 1, py, "oak_foliage", max(1, g[1] - 1))

    # Quantized 45-deg top-left stepped leaf-tuft planes (zero dark outline on sunlit top-left!)
    for (px, py) in lobe_pts:
        qx = (px // 3) * 3 + 1
        qy = (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 3)) % 3
        shelf = (jag - 1) * 0.16
        score = -0.56 * nx - 0.82 * ny + shelf
        if score > 0.54:
            t = 5 if sun_crown else 4
        elif score > 0.15:
            t = 4
        elif score > -0.22:
            t = 3
        elif score > -0.58:
            t = 2
        else:
            t = 1
        _, ct = tex_cluster(px, py, "oak_foliage", t + tone_shift, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in lobe_pts
        is_rt = (px + 1, py) not in lobe_pts
        is_top = (px, py - 1) not in lobe_pts
        is_lf = (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.28) or (is_rt and nx > 0.36 and ny > -0.05):
            tone = 0 if (ny > 0.60 or (nx > 0.60 and ny > 0.24)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, 4 if sun_crown else 3)
        mc.P(px, py, "oak_foliage", tone)

    # Crisp foreground Keyaki leaf-tuft shelves (4-7px wide stepped clusters)
    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 7, 3, min(5, 5 + tone_shift)),
        (-1, -ry // 2, 7, 3, min(5, 5 + tone_shift)),
        (-rx // 2, 0, 6, 3, max(3, min(5, 4 + tone_shift))),
        (3, -2, 6, 3, max(3, min(5, 4 + tone_shift))),
        (-3, 3, 7, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 1, 2, 6, 3, max(1, min(3, 2 + tone_shift))),
        (1, ry // 2 + 1, 7, 3, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, "oak_foliage", tt, shape=seed + idx)
            if 2 <= tt <= 4 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 5, 2, "oak_foliage", max(1, tt - 1), shape=idx)


def fill_tiny_pinholes(mc: MaterialCanvas, max_y: int = 86) -> None:
    """Close accidental 1px interior transparent pinholes surrounded by >=3 opaque neighbors."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, max_y)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in nbs if g is not None]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Eliminate any accidental 1px single-tone confetti while preserving >=2px crisp clusters."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs: list[tuple[str, int]] = []
                same = 0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    g = mc.get(x + ox, y + oy)
                    if g is not None:
                        nbs.append(g)
                        if g == cur:
                            same += 1
                if same == 0 and len(nbs) >= 3:
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_elder_roman_ruin(ramps: PaletteRamps) -> MaterialCanvas:
    """96x96 colossal 3/4 banyan-oak swallowing broken Roman marble columns & mossy pediment."""
    mc = MaterialCanvas(96, 96, ramps)
    ruin_mats = ("roman_marble", "slate_stone")

    # 1. Deep shaded back-canopy foliage masses behind boughs & upper trunk
    sculpt_oak_lobe(mc, 47, 29, 20, 10, seed=7, tone_shift=-2, sun_crown=False)
    sculpt_oak_lobe(mc, 26, 33, 15, 9, seed=11, tone_shift=-2, sun_crown=False)
    sculpt_oak_lobe(mc, 69, 34, 16, 9, seed=15, tone_shift=-2, sun_crown=False)

    # 2. Background banyan aerial prop-roots & rear trunk buttresses
    draw_banyan_limb(mc, [(17, 41, 2.6), (13, 56, 2.3), (10, 72, 2.2), (7, 83, 1.7)], lit_bias=-1)
    draw_banyan_limb(mc, [(76, 39, 2.8), (78, 54, 2.4), (80, 69, 2.2), (83, 77, 1.8)], lit_bias=-1)
    draw_banyan_limb(mc, [(62, 43, 3.8), (66, 54, 3.4), (71, 67, 3.0)], lit_bias=-1)

    # 3. Back-Left Standing Broken Fluted Roman Marble Column (Y-depth layer 1: base y=84)
    draw_fluted_roman_column(mc, cx=21, y_top=50, rx=6, ry=3, shaft_h=28, broken_right=True)
    paint_tuft(mc, 16, 76, 5, 2, "moss_olive", 4, shape=1)

    # 4. Mid-Ground Sunken Mossy Roman Stone Pediment & Split Architrave (Y-depth layer 2: base y=85)
    draw_sunken_pediment_ruin(mc)

    # 5. Colossal Gnarled Banyan-Oak Central Trunk, Arched Boughs & Enveloping Strangler Roots!
    # Massive central gnarled trunk core & wide lateral boughs
    draw_banyan_limb(
        mc,
        [(44, 52, 8.2), (43, 44, 7.6), (44, 36, 6.8), (45, 28, 5.6)],
        lit_bias=0,
    )
    # Gnarled left & right primary boughs supporting the colossal canopy
    draw_banyan_limb(mc, [(39, 39, 5.2), (29, 34, 4.4), (19, 31, 3.5)])
    draw_banyan_limb(mc, [(49, 40, 5.0), (61, 36, 4.3), (73, 34, 3.4)], lit_bias=-1)
    draw_banyan_limb(mc, [(44, 33, 4.5), (38, 23, 3.6)])
    draw_banyan_limb(mc, [(47, 34, 4.2), (55, 24, 3.4)], lit_bias=-1)

    # Deep gnarled bark hollow & ancient knot on the colossal central trunk
    mc.R(43, 41, 4, 5, "oak_bark", 0)
    mc.R(41, 40, 2, 5, "oak_bark", 3)
    mc.R(47, 42, 2, 4, "oak_bark", 1)

    # Strangler Root A: Coils from left trunk OVER the broken Roman column shaft & down to earth!
    draw_banyan_limb(
        mc,
        [(36, 46, 4.2), (28, 53, 3.4), (21, 61, 2.9), (16, 70, 2.6), (12, 81, 2.3), (9, 86, 1.8)],
        cast_shadow_on=ruin_mats,
    )
    # Strangler Root B: Grips inner-right shoulder & plinth of the standing Roman column
    draw_banyan_limb(
        mc,
        [(38, 49, 3.8), (31, 59, 3.1), (28, 71, 2.8), (26, 82, 2.5), (23, 88, 1.8)],
        lit_bias=-1,
        cast_shadow_on=ruin_mats,
    )
    # Strangler Root C: Thick central-left buttress clamping over the left pediment slope & cornice!
    draw_banyan_limb(
        mc,
        [(41, 48, 4.8), (37, 57, 4.0), (35, 68, 3.6), (37, 79, 3.3), (33, 88, 2.5), (29, 90, 1.8)],
        cast_shadow_on=ruin_mats,
    )
    # Strangler Root D: Creeping over the pediment apex & wedging straight through the split architrave!
    draw_banyan_limb(
        mc,
        [(48, 48, 4.2), (52, 54, 3.3), (54, 62, 2.8), (54, 73, 3.1), (53, 84, 2.8), (49, 90, 2.0)],
        cast_shadow_on=ruin_mats,
    )
    draw_banyan_limb(
        mc,
        [(54, 77, 2.5), (58, 86, 2.2), (62, 90, 1.6)],
        lit_bias=-1,
        cast_shadow_on=ruin_mats,
    )
    # Strangler Root E: Heavy right banyan root-buttress straddling right pediment slope
    draw_banyan_limb(
        mc,
        [(52, 47, 4.6), (62, 53, 3.8), (69, 62, 3.4), (72, 73, 3.1)],
        lit_bias=-1,
        cast_shadow_on=ruin_mats,
    )

    # 6. Foreground-Right Toppled Fluted Column Drum (Y-depth layer 3: closest y=75..89)
    draw_fallen_column_drum(mc, x0=67, y0=75)
    # Foreground root tip embracing the fallen marble drum
    draw_banyan_limb(
        mc,
        [(71, 71, 2.9), (74, 77, 2.4), (79, 85, 2.1), (84, 90, 1.6)],
        lit_bias=-1,
        cast_shadow_on=ruin_mats,
    )

    # Lush woodland moss cushions & golden-cap forest mushroom pair in the shaded root hollow
    for mx, my, mw, mh, mt in (
        (14, 84, 6, 3, 4),
        (36, 86, 7, 3, 4),
        (35, 85, 5, 2, 5),
        (51, 87, 6, 3, 3),
        (65, 85, 6, 3, 3),
    ):
        paint_tuft(mc, mx, my, mw, mh, "moss_olive", mt, shape=mx)
    # Chunky 2-mushroom accent tucked inside the dark banyan hollow (echoing Beodeul style-sheet!)
    mc.R(45, 82, 4, 2, "fungi_berry", 4)
    mc.R(45, 81, 3, 1, "fungi_berry", 5)
    mc.R(46, 84, 2, 3, "fungi_berry", 5)
    mc.R(49, 84, 3, 2, "fungi_berry", 3)
    mc.R(50, 86, 2, 2, "fungi_berry", 5)

    # 7. Monumental Multi-Tiered Banyan-Oak Canopy (10 overlapping jagged stepped Keyaki tuft lobes)
    # Back-right & lower lateral canopy wings
    sculpt_oak_lobe(mc, 78, 29, 13, 9, seed=21, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_oak_lobe(mc, 81, 38, 11, 8, seed=27, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_oak_lobe(mc, 15, 31, 12, 8, seed=33, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_oak_lobe(mc, 13, 23, 11, 8, seed=39, tone_shift=0, crevice_top=True, sun_crown=True)

    # Mid-crown spreading bough shelves
    sculpt_oak_lobe(mc, 65, 20, 15, 9, seed=45, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_oak_lobe(mc, 63, 30, 15, 9, seed=51, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_oak_lobe(mc, 27, 17, 15, 9, seed=57, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_oak_lobe(mc, 29, 27, 15, 9, seed=63, tone_shift=0, crevice_top=True, sun_crown=True)

    # Towering upper-center ancient oak summit & foreground heart lobe
    sculpt_oak_lobe(mc, 46, 13, 17, 9, seed=69, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_oak_lobe(mc, 45, 24, 16, 9, seed=75, tone_shift=0, crevice_top=True, sun_crown=True)

    # Hanging mossy banyan foliage beard tufts & peek-through sturdy bough glimpses
    for bx, by in ((25, 31), (43, 31), (63, 33)):
        mc.R(bx, by, 3, 2, "oak_bark", 2)
        mc.R(bx + 1, by + 1, 3, 2, "oak_bark", 0)
    for vx, vy, vw, vh, vt in ((9, 36, 4, 5, 3), (12, 38, 3, 4, 2), (85, 43, 4, 5, 1), (60, 38, 4, 4, 2)):
        paint_tuft(mc, vx, vy, vw, vh, "oak_foliage", vt, shape=vx)

    # Crisp sunlit 45-deg upper-left Keyaki crown tuft highlights (ZERO dark outline on top-left!)
    sun_tufts = [
        (39, 7, 7, 3),
        (47, 8, 7, 3),
        (21, 11, 7, 3),
        (28, 12, 6, 3),
        (10, 18, 6, 3),
        (16, 19, 6, 3),
        (37, 18, 7, 3),
        (59, 14, 7, 3),
    ]
    for tx, ty, tw, th in sun_tufts:
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=88)
    clean_isolated_speckles(mc)

    # Staggered 2px grounded contact shadows following the 3/4 Y-depth footprint (no rectangular box!)
    mc.foot_shadow(7, 85, 22, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(28, 89, 37, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(66, 88, 22, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_elder_roman_ruin(ramps)
    out_path = OUT_DIR / "bd-eco-elder-roman-ruin.png"
    canvas.save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
