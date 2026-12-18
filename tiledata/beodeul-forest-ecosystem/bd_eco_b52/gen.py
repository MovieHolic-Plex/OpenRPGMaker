#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b52 (2 sprites).

Generates ONLY the 2 target PNGs into bd_eco_b52/pieces/<id>.png:
  - bd-eco-arch-roman-overgrown.png (80x64, 5x4 tiles, 버들 덩굴 삼킨 고대 석조아치)
  - bd-eco-elder-golden-ginkgo.png  (96x96, 6x6 tiles, 버들 천년 황금 은행 대거목)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_brick, tex_cluster  # noqa: E402

PALETTE_PATH = f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b52/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft/stone pad with optional corner notches."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    seed: int = 0,
    cast_shadow_on: Sequence[str] = (),
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, or strangling root."""
    n = c.ramp_len(mat)
    hi = n - 1
    drawn: set[tuple[int, int]] = set()
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.72)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 3 + px // 2) % 3
                    if rel < 0.25:
                        tone = hi + lit_bias
                    elif rel < 0.50:
                        tone = (hi if (plate == 0 and rel < 0.36) else hi - 1) + lit_bias
                    elif rel < 0.74:
                        tone = (hi - 2) + lit_bias
                    elif rel < 0.90:
                        tone = max(0, hi - 3) + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(hi, tone)))
                    drawn.add((px, py))
    if cast_shadow_on:
        for px, py in drawn:
            for ox, oy in ((1, 1), (1, 0), (0, 1)):
                if (px + ox, py + oy) not in drawn:
                    g = c.get(px + ox, py + oy)
                    if g and g[0] in cast_shadow_on:
                        c.P(px + ox, py + oy, g[0], max(0, g[1] - 2))


def sculpt_tuft_shelf(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    mat: str,
    *,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
    under_mat: str | None = None,
) -> None:
    """Sculpt a jagged stepped 2-5px leaf/fan-tuft canopy shelf (zero smooth radial blobs)."""
    n = c.ramp_len(mat)
    hi = n - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 6, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 6, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
        (-rx + 3, -ry // 2, 5, 4),
        (rx - 3, ry // 2 - 1, 5, 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        wb, hb = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    # Soft inter-shelf pocket shadow cast onto background foliage above/left
    for px, py in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in (mat, under_mat):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for px, py in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.19
        score = -0.55 * nx - 0.82 * ny + shelf
        if score > 0.50:
            t = hi if sun_crown else hi - 1
        elif score > 0.14:
            t = hi - 1
        elif score > -0.22:
            t = hi - 2
        elif score > -0.58:
            t = max(1, hi - 3)
        else:
            t = max(1, hi - 4)
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(hi, ct))
        use_mat = mat

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts

        if lower_skirt and is_bot and ny > 0.28:
            if under_mat and ny > 0.56 and ((px + seed) // 3) % 2 == 0:
                use_mat, tone = under_mat, 0
            else:
                tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.04:
            if under_mat and lower_skirt and ny > 0.36:
                use_mat, tone = under_mat, 1
            else:
                tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.40:
            if under_mat and (((px + seed) // 4) % 2 == 0):
                use_mat, tone = under_mat, 2 if tone >= 3 else 1
            else:
                tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.26 and ny <= 0.26:
            # Open sunlit top-left crown — ZERO dark sel-out border!
            tone = max(tone, (hi - 1) if sun_crown else (hi - 2))

        c.P(px, py, use_mat, tone)

    # Crisp foreground stepped 4-6px leaf/fan tufts + localized 2-3px inter-tuft clefts
    tufts = [
        (-rx // 2, -ry // 2, 6, 3, min(hi, hi + tone_shift)),
        (0, -ry // 2 - 1, 6, 3, min(hi, hi + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (2, -2, 6, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= hi - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                c_mat = under_mat if (under_mat and tt == 3) else mat
                c_t = 2 if (under_mat and tt == 3) else max(1, tt - 2)
                pad(c, cx + ox + 1, cy + oy + 3, 4, 2, c_mat, c_t, notch=0)


def sculpt_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Sculpt a stepped 2-5px 3/4 moss cushion (sunlit upper-left shelf + rich olive belly, zero blob domes)."""
    pad(c, x, y + 1, w, max(2, h - 1), "moss_olive", 1, notch=12)
    pad(c, x, y, max(3, w - 1), max(2, h - 1), "moss_olive", 2, notch=15)
    if w >= 6 and h >= 3:
        pad(c, x + 1, y, max(3, w - 3), max(2, h - 2), "moss_olive", 3, notch=3)
        pad(c, x + 1, y, max(3, w // 2), 2, "moss_olive", 4, notch=1)
        if w >= 9:
            c.R(x + 2, y, 3, 2, "moss_olive", 5)
            pad(c, x + w // 2 + 1, y + 1, max(3, w // 3), 2, "moss_olive", 4, notch=2)
    elif w >= 4:
        c.R(x + 1, y, max(2, w - 2), 2, "moss_olive", 4 if (seed % 2 == 0) else 3)


def polish_canvas(c: MaterialCanvas, *, keep_open_rect: tuple[int, int, int, int] | None = None, max_y: int = 90) -> None:
    """Close accidental 1px interior pinholes (outside intentional portals) and scrub 1px confetti speckles."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, max_y)):
            for x in range(1, c.w - 1):
                if keep_open_rect and (keep_open_rect[0] <= x < keep_open_rect[2] and keep_open_rect[1] <= y < keep_open_rect[3]):
                    continue
                if not c.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [
                    g for ox in (-1, 0, 1) for oy in (-1, 0, 1)
                    if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None
                ]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_arch_roman_overgrown(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-arch-roman-overgrown (80x64, 5x4): Walkable 3/4 crumbling Roman stone archway consumed by oak roots, ivy & moss."""
    c = MaterialCanvas(80, 64, ramps)
    acx, acy = 39.0, 31.0  # Semi-circular arch spring center (clear walkable opening x=27..51)

    # 1. Receding 3/4 Inner Barrel-Vault Soffit & Right Pier Inner Jamb Reveal (proves deep 3D tunnel volume!)
    for py in range(19, 55):
        for px in range(44, 54):
            if py >= 31:
                if 46 <= px <= 52:
                    # Angled top-left light hitting the lower inner jamb, falling into vault shade higher up
                    base_t = 3 if py > 41 else (2 if py > 34 else 1)
                    mat, t = tex_brick(px, py, "roman_marble", base_t, mortar=("slate_stone", 1), course=5, blen=7, s=9)
                    c.P(px, py, mat, max(1, min(4, t)))
            else:
                dx, dy = px - (acx - 2.5), py - (acy + 1.5)
                r = math.hypot(dx, dy * 1.12)
                if 11.2 <= r <= 17.5 and px >= 27:
                    c.P(px, py, "slate_stone" if dy < -4 else "roman_marble", 0 if dy < -5 else 1)
    c.VL(46, 31, 23, "roman_marble", 4)  # Crisp sunlit inner jamb corner edge
    c.VL(51, 31, 24, "roman_marble", 1)  # Front-inner jamb crease

    # 2. Left & Right Pier Shafts (Y-staggered: Left base y=56, Right base y=58 + 5px shaded 3/4 right side wall!)
    c.F(10, 29, 17, 22, lambda wx, wy, lx, ly: tex_brick(wx, wy, "roman_marble", 4 if lx < 6 else 3, mortar=("roman_marble", 1), course=5, blen=8, s=3))
    c.VL(10, 29, 22, "roman_marble", 5)
    c.VL(26, 29, 22, "roman_marble", 1)

    # Right pier front face (x=51..67) + receding 3/4 shaded right flank (x=68..72)
    c.F(51, 30, 17, 23, lambda wx, wy, lx, ly: tex_brick(wx, wy, "roman_marble", 4 if lx < 5 else 3, mortar=("roman_marble", 1), course=5, blen=8, s=7))
    c.F(68, 28, 5, 24, lambda wx, wy, lx, ly: tex_brick(wx, wy, "slate_stone", 1, mortar=("roman_marble", 0), course=5, blen=6, s=11))
    c.VL(51, 30, 23, "roman_marble", 4)
    c.VL(67, 30, 23, "roman_marble", 2)
    c.VL(72, 28, 24, "roman_marble", 0)

    # 3. Projecting 3/4 Pier Plinths (4px deep sunlit 3/4 top shelf + 4px front masonry base)
    c.box3(7, 48, 21, 4, 4, "roman_marble", tt=5, ft=3, back=False, seed=13)
    c.VL(27, 49, 7, "roman_marble", 1)
    c.HL(7, 55, 21, "roman_marble", 1)

    c.box3(49, 50, 21, 4, 4, "roman_marble", tt=5, ft=3, back=False, seed=17)
    # 3/4 receding right side of right plinth (x=70..74)
    c.poly([(70, 50), (74, 48), (74, 55), (70, 57)], lambda px, py: ("slate_stone", 2 if py < 52 else 1))
    c.HL(49, 57, 21, "roman_marble", 1)

    # 4. Projecting 3/4 Impost Cornice Capitals (visible 3px top planes at arch spring!)
    c.box3(8, 25, 20, 3, 3, "roman_marble", tt=5, ft=3, back=False, seed=21)
    c.box3(50, 26, 19, 3, 3, "roman_marble", tt=5, ft=3, back=False, seed=23)
    c.poly([(69, 26), (73, 24), (73, 29), (69, 31)], lambda px, py: ("slate_stone", 2 if py < 27 else 1))

    # 5. Spandrel Masonry, Radial Roman Voussoir Arch Ring, & Wide 3/4 Entablature Top Deck (y=5..15)
    for py in range(15, 31):
        for px in range(9, 72):
            dx, dy = px - acx, py - acy
            rad = math.hypot(dx, dy * 1.10)
            if py >= 25 and 27 <= px <= 50 and rad < 13.0:
                continue
            if rad < 12.8:
                continue
            # Crumbling upper-right stepped ruin profile (broken down in jagged stone tiers!)
            if (px >= 57 and py < 17) or (px >= 64 and py < 21) or (px >= 69 and py < 24):
                continue
            if px >= 68:
                c.P(px, py, "slate_stone", 1 if (py % 5) else 0)
            elif rad <= 18.8 and dy <= 0.5:
                # Radial wedge-shaped Roman voussoirs + mortar joints
                ang = math.atan2(-dy * 1.10, dx)  # 0 (right) .. pi (left)
                wedge = int((ang / math.pi) * 9.0)
                wedge_pos = ((ang / math.pi) * 9.0) - wedge
                if wedge_pos < 0.11 or abs(rad - 18.5) < 0.7:
                    c.P(px, py, "roman_marble", 1)
                elif abs(rad - 13.3) < 0.8:
                    c.P(px, py, "roman_marble", 5 if dx < 2 else 4)
                else:
                    vt = 5 if (wedge >= 5 and rad < 16.5) else (4 if wedge >= 3 else 3)
                    c.P(px, py, "roman_marble", vt)
            else:
                mat, t = tex_brick(px, py, "roman_marble", 4 if px < 38 else 3, mortar=("roman_marble", 1), course=4, blen=9, s=31)
                c.P(px, py, mat, t)

    # Projecting 3/4 Central Keystone at crown of arch (x=36..42, y=15..22)
    c.box3(36, 15, 7, 2, 6, "roman_marble", tt=6, ft=4, back=False, seed=37)
    c.VL(42, 16, 6, "roman_marble", 1)

    # Wide 10px-deep 3/4 Entablature Stone Top Deck (x=8..56, y=5..14 -> ~40% visible top plane!)
    c.box3(8, 5, 49, 9, 2, "roman_marble", tt=5, ft=3, back=True, seed=41)
    # Stone slab transverse joints & weathered chips across the 3/4 top plane
    for jx in (19, 31, 44):
        c.line(jx, 5, jx - 2, 13, "roman_marble", 2)
        c.line(jx + 1, 6, jx - 1, 13, "roman_marble", 6)
    # Stepped crumbled 3/4 stone tiers on the collapsed right entablature (x=54..71, y=9..23)
    c.box3(54, 9, 10, 6, 3, "roman_marble", tt=4, ft=2, back=True, seed=43)
    c.box3(62, 14, 9, 5, 4, "roman_marble", tt=4, ft=2, back=True, seed=47)
    # Chunky 2-4px stone fracture cracks on pier & spandrel
    c.line(56, 35, 59, 38, "slate_stone", 0)
    c.line(59, 38, 58, 42, "slate_stone", 1)
    c.R(14, 39, 3, 2, "slate_stone", 1)

    # Fallen 3/4 Weathered Roman Marble Block in Right Foreground (x=63..77, y=51..60)
    c.box3(63, 51, 13, 4, 5, "roman_marble", tt=5, ft=3, seed=53)
    c.poly([(76, 51), (78, 50), (78, 58), (76, 59)], lambda px, py: ("slate_stone", 1))
    c.HL(63, 59, 14, "roman_marble", 0)

    # 6. Thick Gnarled 3/4 Cylindrical Oak Roots Consuming the Left Arch & Gripping Masonry
    stone_mats = ("roman_marble", "slate_stone")
    draw_limb(c, [(17, 6, 3.2), (24, 8, 2.8), (32, 10, 2.1), (36, 13, 1.5)], seed=11, cast_shadow_on=stone_mats)
    draw_limb(
        c,
        [(19, 8, 3.4), (17, 17, 3.0), (20, 26, 2.7), (17, 37, 2.6), (14, 48, 2.8), (9, 56, 2.3), (4, 58, 1.6)],
        seed=17,
        cast_shadow_on=stone_mats,
    )
    draw_limb(c, [(23, 10, 2.6), (27, 17, 2.3), (25, 25, 2.0), (23, 34, 1.6)], seed=23, cast_shadow_on=stone_mats)
    draw_limb(c, [(16, 46, 2.5), (21, 53, 2.2), (26, 57, 1.6)], seed=29, cast_shadow_on=stone_mats)
    draw_limb(c, [(13, 49, 2.2), (15, 56, 1.9), (17, 58, 1.5)], seed=31, cast_shadow_on=stone_mats)
    # Root creeping across the right pier base & fallen marble block
    draw_limb(c, [(58, 49, 2.0), (62, 55, 1.9), (66, 59, 1.5)], lit_bias=-1, seed=37, cast_shadow_on=stone_mats)

    # 7. Stepped 2-5px Moss Cushions & Jagged Keyaki-Tuft Cascading Ivy (zero smooth blobs, zero 1px noise!)
    sculpt_moss_cushion(c, 9, 4, 16, 6, seed=2)
    sculpt_moss_cushion(c, 26, 5, 13, 5, seed=3)
    sculpt_moss_cushion(c, 53, 8, 10, 4, seed=4)
    sculpt_moss_cushion(c, 63, 13, 7, 3, seed=5)
    sculpt_moss_cushion(c, 7, 47, 8, 4, seed=6)
    sculpt_moss_cushion(c, 50, 49, 8, 3, seed=7)
    sculpt_moss_cushion(c, 65, 50, 9, 4, seed=8)

    # Jagged stepped ivy leaf-tuft shelves draping over left entablature, arch shoulder, & crumbling right cornice
    sculpt_tuft_shelf(c, 15, 14, 10, 6, "oak_foliage", seed=41, sun_crown=True, lower_skirt=True)
    sculpt_tuft_shelf(c, 26, 15, 8, 5, "lush_green", seed=47, tone_shift=-1, sun_crown=True, lower_skirt=False)
    sculpt_tuft_shelf(c, 11, 22, 7, 5, "oak_foliage", seed=53, sun_crown=True, lower_skirt=True)
    sculpt_tuft_shelf(c, 59, 14, 7, 5, "oak_foliage", seed=59, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # Short stepped 3-5px hanging ivy leaf tendrils framing the upper arch ring (walkable portal stays wide open!)
    for vx, vy, vh, mat_v, hi_t in (
        (23, 20, 9, "oak_foliage", 4),
        (29, 18, 8, "lush_green", 5),
        (46, 17, 7, "oak_foliage", 3),
        (52, 18, 9, "oak_foliage", 3),
    ):
        for step in range(0, vh, 3):
            tw = 4 if step == 0 else (3 if step < vh - 3 else 2)
            tt = max(1, hi_t - (step // 3))
            pad(c, vx + (step % 2), vy + step, tw, 3, mat_v, tt, notch=2)

    # Crisp sunlit top-left crown tufts on upper-left ivy/moss (open to sky, zero dark top-left outline!)
    pad(c, 10, 9, 6, 3, "lush_green", 6, notch=3)
    pad(c, 18, 10, 5, 3, "oak_foliage", 5, notch=1)
    pad(c, 12, 3, 6, 2, "moss_olive", 5, notch=1)

    polish_canvas(c, keep_open_rect=(27, 20, 51, 64), max_y=59)
    c.foot_shadow(4, 57, 24, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(49, 58, 29, h=2, mat="oak_foliage", t=0)
    return c


def paint_leaf_drift(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, lit: bool = True, seed: int = 1) -> None:
    """Paint a flat 2:1 foreshortened horizontal golden ginkgo leaf drift mat + 1px front rim (zero pillow dome)."""
    pts: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - (dy / max(1.0, float(ry))) ** 2))))
        jx = (((dy + seed) * 3) % 3) - 1
        for dx in range(-span + jx, span + jx + 1):
            px, py = cx + dx, cy + dy
            if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                pts.add((px, py))
    for px, py in pts:
        if (px, py + 1) not in pts:
            # 1px warm foreshortened front/lower rim
            c.P(px, py, "autumn_amber" if lit else "ginkgo_gold", 2 if lit else 0)
        else:
            base_t = 4 if (lit and (px - cx) < rx // 3) else (3 if lit else 2)
            _, ct = tex_cluster(px, py, "ginkgo_gold", base_t, s=seed + 23, scale=3, amt=0.32)
            c.P(px, py, "ginkgo_gold", max(2 if lit else 1, min(5 if lit else 4, ct)))


def cast_canopy_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background golden shelves inside an overlapping foreground shelf halo for crisp 3/4 tiering."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0:
                g = c.get(px, py)
                if g and g[0] in ("ginkgo_gold", "autumn_amber"):
                    c.P(px, py, "autumn_amber" if d < 0.55 else g[0], 0 if d < 0.55 else min(g[1], 1))


def build_elder_golden_ginkgo(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-elder-golden-ginkgo (96x96, 6x6): Colossal 1000-yr golden ginkgo patriarch, cavernous roots & leaf drift."""
    c = MaterialCanvas(96, 96, ramps)

    # 1. Grounded Moss Bed & Flat 2:1 Foreshortened Yellow Ginkgo Leaf Drift Mats (y=79..92)
    sculpt_moss_cushion(c, 19, 80, 58, 8, seed=1)
    paint_leaf_drift(c, 26, 86, 13, 4, lit=True, seed=11)
    paint_leaf_drift(c, 48, 88, 12, 4, lit=True, seed=17)
    paint_leaf_drift(c, 69, 86, 12, 4, lit=False, seed=23)
    # Detached flat 2:1 foreshortened fallen golden leaf drift patches flanking the buttresses
    pad(c, 8, 86, 6, 2, "ginkgo_gold", 4, notch=1)
    c.HL(9, 88, 5, "autumn_amber", 2)
    pad(c, 82, 85, 6, 2, "ginkgo_gold", 3, notch=2)
    c.HL(82, 87, 5, "ginkgo_gold", 1)

    # 2. Deep Interior Amber-Gold Back-Canopy Mass behind the Patriarch's Forked Boughs
    for bx, by, brx, bry, sd in ((32, 34, 15, 10, 5), (49, 32, 16, 11, 9), (65, 35, 14, 10, 13)):
        sculpt_tuft_shelf(
            c, bx, by, brx, bry, "ginkgo_gold", seed=sd, tone_shift=-1, sun_crown=False, lower_skirt=True, under_mat="autumn_amber"
        )

    # 3. Colossal 1,000-Year Patriarch Trunk, Splayed Buttresses, Cavernous Root Hollow, & Chichi Burls
    # Back-splayed anchor roots (higher Y = deeper in 3/4 space)
    draw_limb(c, [(41, 71, 4.2), (30, 77, 3.2), (20, 81, 2.2), (14, 83, 1.5)], seed=7)
    draw_limb(c, [(55, 71, 4.0), (66, 77, 3.0), (75, 81, 2.1), (80, 83, 1.5)], lit_bias=-1, seed=9)

    # Massive fluted ancient trunk column (fused multi-ridge 20px waist x=38..58, y=46..78)
    draw_limb(c, [(44, 78, 6.2), (44, 64, 5.8), (45, 50, 5.4)], seed=13)
    draw_limb(c, [(52, 78, 6.0), (52, 64, 5.6), (51, 50, 5.2)], lit_bias=-1, seed=17)
    draw_limb(c, [(48, 76, 6.5), (48, 61, 6.0), (48, 47, 5.5)], seed=19)

    # Deep vertical ancient bark furrows on trunk waist
    c.VL(46, 53, 13, "oak_bark", 1)
    c.VL(47, 55, 11, "red_cedar", 0)
    c.VL(52, 52, 14, "oak_bark", 0)

    # Mighty spreading primary boughs supporting the tiered golden fan shelves
    draw_limb(c, [(43, 53, 4.2), (31, 47, 3.4), (19, 44, 2.6)], seed=21)
    draw_limb(c, [(45, 49, 4.0), (35, 36, 3.3), (25, 25, 2.5)], seed=23)
    draw_limb(c, [(48, 47, 3.9), (45, 32, 3.1), (42, 19, 2.4)], seed=27)
    draw_limb(c, [(51, 48, 3.8), (56, 33, 3.1), (61, 21, 2.4)], lit_bias=-1, seed=29)
    draw_limb(c, [(54, 53, 4.0), (66, 47, 3.3), (77, 44, 2.5)], lit_bias=-1, seed=31)

    # Iconic ancient ginkgo "chichi" (hanging aerial stalactite bark burls under lower boughs!)
    for cx_b, cy_b, bh in ((31, 49, 5), (36, 51, 5), (61, 50, 5), (66, 49, 4)):
        c.R(cx_b, cy_b, 3, bh, "oak_bark", 2 if cx_b < 48 else 1)
        c.VL(cx_b, cy_b, bh - 1, "oak_bark", 3 if cx_b < 48 else 2)
        c.VL(cx_b + 2, cy_b, bh, "oak_bark", 0)
        c.P(cx_b + 1, cy_b + bh, "oak_bark", 0)

    # Four massive forward-sweeping 3/4 Root Buttress Walls framing the Cavernous Hollow
    draw_limb(c, [(41, 61, 4.6), (34, 74, 4.0), (26, 83, 3.2), (18, 87, 2.2)], seed=37)
    draw_limb(c, [(55, 61, 4.5), (62, 74, 3.9), (70, 83, 3.1), (77, 87, 2.1)], lit_bias=-1, seed=41)
    draw_limb(c, [(45, 65, 4.1), (41, 77, 3.6), (37, 87, 2.9), (34, 90, 2.0)], seed=43)
    draw_limb(c, [(51, 65, 4.0), (55, 77, 3.5), (59, 87, 2.8), (62, 90, 2.0)], lit_bias=-1, seed=47)

    # Cavernous Dark Root Hollow at Trunk Base (x=43..53, y=68..85) + Golden Leaves Spilling Out!
    c.poly(
        [(44, 85), (44, 73), (46, 69), (49, 68), (51, 70), (53, 75), (53, 85)],
        lambda px, py: ("red_cedar", 0) if (45 <= px <= 51 and py < 83) else ("oak_bark", 0),
    )
    # 3D sunlit inner-right rim & gnarled arched bark brow over the cavern mouth
    c.VL(43, 72, 13, "oak_bark", 3)
    c.VL(52, 74, 10, "oak_bark", 1)
    pad(c, 45, 67, 7, 3, "oak_bark", 2, notch=3)
    c.HL(45, 69, 7, "red_cedar", 0)
    # Golden ginkgo leaves drifted right into the cavern threshold
    pad(c, 45, 83, 7, 3, "ginkgo_gold", 3, notch=3)
    pad(c, 46, 84, 5, 2, "ginkgo_gold", 4, notch=1)
    c.HL(44, 86, 9, "autumn_amber", 2)

    # Lush moss cushions riding the sunlit root buttress knees
    sculpt_moss_cushion(c, 27, 78, 8, 4, seed=5)
    sculpt_moss_cushion(c, 36, 83, 6, 3, seed=6)
    sculpt_moss_cushion(c, 59, 82, 7, 3, seed=7)

    # 4. Multi-Tiered Jagged Stepped Golden Ginkgo Fan-Tuft Canopy Shelves (12 overlapping 3/4 shelves!)
    # Tier A: Sweeping lower bough skirt shelves (leaving the cavernous trunk fork visible at x=43..53, y=47..56!)
    sculpt_tuft_shelf(c, 18, 43, 13, 7, "ginkgo_gold", seed=51, sun_crown=True, lower_skirt=True, under_mat="autumn_amber")
    sculpt_tuft_shelf(c, 34, 44, 11, 6, "ginkgo_gold", seed=57, sun_crown=True, lower_skirt=True, under_mat="autumn_amber")
    sculpt_tuft_shelf(
        c, 62, 45, 11, 6, "ginkgo_gold", seed=61, tone_shift=-1, sun_crown=False, lower_skirt=True, under_mat="autumn_amber"
    )
    sculpt_tuft_shelf(
        c, 78, 43, 13, 7, "ginkgo_gold", seed=67, tone_shift=-1, sun_crown=False, lower_skirt=True, under_mat="autumn_amber"
    )

    # Inter-tier shadow crevices below the grand mid-canopy shelves
    cast_canopy_crevice(c, 22, 34, 13, 5)
    cast_canopy_crevice(c, 48, 35, 18, 5)
    cast_canopy_crevice(c, 74, 34, 13, 5)

    # Tier B: Broad billowing mid-canopy fan shelves (x=4..91, y=20..40)
    sculpt_tuft_shelf(c, 17, 29, 13, 8, "ginkgo_gold", seed=71, sun_crown=True, lower_skirt=False, under_mat="autumn_amber")
    sculpt_tuft_shelf(c, 37, 30, 14, 8, "ginkgo_gold", seed=77, sun_crown=True, lower_skirt=False, under_mat="autumn_amber")
    sculpt_tuft_shelf(c, 58, 31, 14, 8, "ginkgo_gold", seed=83, sun_crown=True, lower_skirt=False, under_mat="autumn_amber")
    sculpt_tuft_shelf(
        c, 77, 29, 13, 8, "ginkgo_gold", seed=89, tone_shift=-1, sun_crown=False, lower_skirt=True, under_mat="autumn_amber"
    )

    # Inter-tier shadow crevices below the towering sun-drenched upper crown
    cast_canopy_crevice(c, 31, 21, 13, 5)
    cast_canopy_crevice(c, 58, 22, 15, 5)

    # Tier C: Majestic upper patriarch golden fan shelves (y=4..25)
    sculpt_tuft_shelf(c, 25, 18, 13, 7, "ginkgo_gold", seed=97, sun_crown=True, lower_skirt=False, under_mat="autumn_amber")
    sculpt_tuft_shelf(c, 67, 19, 13, 7, "ginkgo_gold", seed=103, sun_crown=True, lower_skirt=False, under_mat="autumn_amber")
    sculpt_tuft_shelf(c, 53, 12, 13, 7, "ginkgo_gold", seed=109, sun_crown=True, lower_skirt=False, under_mat="autumn_amber")
    sculpt_tuft_shelf(c, 39, 11, 14, 7, "ginkgo_gold", seed=113, sun_crown=True, lower_skirt=False, under_mat="autumn_amber")

    # Peek-through ancient dark/lit timber bough elbows inside deep inter-shelf golden pockets
    for bx, by in ((27, 37), (47, 37), (65, 38), (33, 22), (55, 22)):
        c.R(bx, by, 3, 2, "oak_bark", 2)
        c.R(bx + 1, by + 1, 2, 2, "oak_bark", 0)

    # Blazing top-left sunlit golden fan-tuft highlights (ginkgo_gold[5] #f8eca0 — zero dark top-left outline!)
    for tx, ty, tw, th in (
        (31, 5, 7, 3),
        (41, 4, 7, 3),
        (50, 6, 6, 3),
        (17, 12, 6, 3),
        (25, 13, 6, 3),
        (9, 23, 6, 3),
        (29, 24, 6, 3),
        (10, 38, 6, 3),
    ):
        pad(c, tx, ty, tw, th, "ginkgo_gold", 5, notch=3)

    polish_canvas(c, keep_open_rect=(44, 68, 53, 84), max_y=89)
    c.foot_shadow(15, 88, 25, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(34, 90, 30, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(59, 88, 22, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = (
        ("bd-eco-arch-roman-overgrown", build_arch_roman_overgrown),
        ("bd-eco-elder-golden-ginkgo", build_elder_golden_ginkgo),
    )
    for sprite_id, builder in targets:
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
