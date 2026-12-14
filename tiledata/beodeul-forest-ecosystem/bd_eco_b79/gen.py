#!/usr/bin/env python3
"""beodeul_city Great Forest Ecosystem micro-batch bd_eco_b79 (4 sprites).

Craft mode: OPRN v5 + Derek Yu v3.1
- Jagged stepped 2-5px tuft clusters (zero smooth radial blob()/fillEllipse domes)
- Unmistakable 30-45% 3/4 top planes & Y-depth staggering
- Selective outlining (open sunlit top-left crowns) + zero #000000 + zero 1px noise
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b79/pieces"


def paint_tuft(
    mc: MaterialCanvas, x0: int, y0: int, w: int, h: int,
    mat: str, hi: int, mid: int, lo: int, *, nip: int = 0,
) -> None:
    """Paint a corner-nipped 2-6px stepped 3D tuft (sunlit top-left, shaded bottom-right)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 3:
                if (dy == 0 and dx == w - 1) or (dy == h - 1 and dx in (0, w - 1)):
                    continue
                if dy == 0 and dx == 0 and nip % 2 == 1:
                    continue
            elif w >= 4 and h == 2 and dy == 1 and dx == w - 1:
                continue
            t = hi if ((dy == 0 and dx < w - 1) or (dx == 0 and dy < h - 1)) else (
                lo if (dy == h - 1 or (dx == w - 1 and dy > 0)) else mid
            )
            mc.P(x0 + dx, y0 + dy, mat, t)


def clean_speckles(mc: MaterialCanvas, *, keep: set[str] | None = None) -> None:
    """Eliminate accidental 1px single-tone confetti while preserving crisp intentional clusters."""
    prot = keep or set()
    for _ in range(2):
        fixes: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None or cur[0] in prot:
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                op = [g for g in nbs if g is not None]
                if len(op) >= 3 and all(g != cur for g in op):
                    same = [g for g in op if g[0] == cur[0]] or op
                    best = max(set(same), key=same.count)
                    fixes.append((x, y, best[0], best[1]))
        for x, y, m, t in fixes:
            mc.P(x, y, m, t)


# ─────────────────────────────────────────────────────────────────────────────
# 1. bd-eco-craft-birdhouse-post (16x32, 1x2, formClass=A, decal=False)
# ─────────────────────────────────────────────────────────────────────────────
def build_birdhouse_post(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(16, 32, ramps)

    # Grounded 2px foot shadow + 3/4 mossy stone collar base (y=25..30)
    mc.HL(4, 29, 9, "oak_foliage", 0)
    mc.HL(5, 30, 7, "oak_foliage", 0)
    mc.R(4, 26, 8, 3, "slate_stone", 2)
    mc.HL(5, 25, 6, "slate_stone", 4)
    mc.HL(4, 26, 4, "slate_stone", 4)
    mc.HL(8, 26, 4, "slate_stone", 3)
    mc.R(9, 27, 3, 2, "slate_stone", 1)
    mc.P(11, 28, "slate_stone", 0)
    mc.HL(5, 29, 6, "slate_stone", 0)
    paint_tuft(mc, 3, 25, 5, 3, "moss_olive", 5, 4, 2, nip=0)
    mc.HL(4, 28, 3, "moss_olive", 1)

    # 45-deg top-left lit cylindrical wooden pole (x=6..9, y=15..28) + brackets
    for y in range(15, 28):
        g = (y // 3) % 2
        mc.P(6, y, "oak_bark", 4 if y < 23 else 3)
        mc.P(7, y, "oak_bark", 3 if g == 0 else 2)
        mc.P(8, y, "oak_bark", 2 if (g == 0 and y < 21) else 1)
        mc.P(9, y, "oak_bark", 0)
    mc.HL(6, 15, 4, "oak_bark", 0)
    mc.HL(6, 16, 4, "oak_bark", 1)
    for px, py, t in [(5, 15, 3), (5, 16, 2), (10, 15, 1), (10, 16, 0)]:
        mc.P(px, py, "oak_bark", t)
    paint_tuft(mc, 5, 19, 4, 3, "moss_olive", 5, 3, 2, nip=1)

    # 3/4 Birdhouse floor tray + protruding front-right perch peg (y=13..15)
    mc.HL(3, 13, 6, "red_cedar", 6)
    mc.HL(9, 13, 4, "red_cedar", 4)
    mc.HL(3, 14, 5, "red_cedar", 3)
    mc.HL(8, 14, 5, "red_cedar", 1)
    mc.P(12, 14, "red_cedar", 0)

    # 3/4 Cabin body: lit left side wall (x=4..5) + front gable wall (x=6..11, y=7..12)
    for y in range(8, 13):
        mc.P(4, y, "red_cedar", 5 if y > 8 else 3)
        mc.P(5, y, "red_cedar", 4 if y > 8 else 2)
        for x in range(6, 11):
            bt = (4 if x <= 8 else 3) - (1 if y == 8 else 0)
            mc.P(x, y, "birch_cream", max(1, bt))
        mc.P(11, y, "red_cedar", 1 if y < 11 else 0)
    mc.HL(8, 7, 2, "birch_cream", 3)   # front gable peak under pitched ridge
    mc.R(8, 9, 2, 2, "red_cedar", 0)   # dark arched entrance hole
    mc.HL(8, 11, 2, "birch_cream", 5)  # lit hole sill + peg mount
    mc.HL(7, 12, 2, "red_cedar", 6)    # tiny perch peg sticking forward

    # True 3/4 Pitched Shingle Roof: broad sunlit left slope (x=2..8) + ridge (x=5..10) + right eave
    for x0, x1, y in [(4, 9, 5), (3, 11, 6), (2, 7, 7), (2, 6, 8)]:
        for x in range(x0, x1 + 1):
            t = 5 if (y == 5 and x <= 7) or x <= 5 else (4 if x <= 8 else 3)
            mc.P(x, y, "terracotta", t)
    # Right sloped gable roof eave overhanging front gable face
    for px, py, t in [
        (9, 5, 4), (10, 6, 3), (11, 6, 2), (10, 7, 2), (11, 7, 2), (12, 7, 1),
        (11, 8, 1), (12, 8, 1), (13, 8, 0), (2, 9, 3), (3, 9, 3), (12, 9, 0), (13, 9, 0),
    ]:
        mc.P(px, py, "terracotta", t)
    paint_tuft(mc, 2, 7, 4, 2, "moss_olive", 5, 4, 2, nip=0)

    # Perched forest bluebird on ridge (x=6..12, y=1..4)
    mc.HL(7, 1, 2, "spring_water", 6)
    mc.HL(7, 2, 3, "spring_water", 5)
    mc.P(6, 2, "ginkgo_gold", 4)
    mc.P(7, 2, "spring_water", 0)
    mc.HL(8, 3, 3, "spring_water", 4)
    mc.HL(9, 4, 2, "spring_water", 2)
    mc.HL(11, 3, 2, "spring_water", 3)
    mc.P(12, 2, "spring_water", 4)
    mc.HL(7, 3, 2, "autumn_amber", 4)
    mc.P(8, 4, "autumn_amber", 3)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 2. bd-eco-craft-charcoal-kiln-mound (48x32, 3x2, formClass=B, decal=False)
# ─────────────────────────────────────────────────────────────────────────────
def draw_log_billet(mc: MaterialCanvas, ex: int, ey: int, length: int = 6) -> None:
    """Draw one 3/4 round firewood billet receding back-left + 3x3 cut heartwood end-grain disc."""
    for s in range(length, 0, -1):
        bx = ex - s
        by = ey - (s + 1) // 3
        mc.HL(bx, by, 2, "oak_bark", 4 if s >= 3 else 3)
        mc.HL(bx, by + 1, 2, "oak_bark", 2)
        mc.HL(bx, by + 2, 2, "oak_bark", 0)
    # 3x3 cut front-right end-grain face with bark collar
    mc.R(ex, ey, 3, 3, "oak_bark", 1)
    mc.P(ex + 2, ey + 2, "oak_bark", 0)
    mc.R(ex, ey, 2, 2, "birch_cream", 5)
    mc.P(ex + 1, ey + 1, "birch_cream", 6)
    mc.P(ex + 2, ey + 1, "ginkgo_gold", 3)


def build_charcoal_kiln_mound(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(48, 32, ramps)

    # Grounded base shadow (y=28..30)
    mc.HL(5, 28, 40, "oak_foliage", 0)
    mc.HL(7, 29, 37, "oak_foliage", 0)
    mc.HL(12, 30, 16, "oak_foliage", 0)

    # Stepped 3/4 clay dome top (y=5..15) + battered dry-stone lower drum (y=14..28)
    cx = 18.0
    for y in range(5, 29):
        if y <= 14:
            tn = (14.5 - y) / 9.5
            hw = int(round(13.8 * math.sqrt(max(0.08, 1.0 - (tn ** 1.85)))))
        else:
            hw = int(round(13.8 + min(1.2, (y - 14) * 0.14) - max(0.0, (y - 25) * 0.8)))
        x0 = max(3, int(round(cx - hw))) + (1 if y in (7, 11) else 0)
        x1 = min(33, int(round(cx + hw))) - (1 if y in (6, 9, 13) else 0)

        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, float(hw))
            # Organic stepped crenellation line between upper clay plaster & lower stone courses
            clay_edge = 14 + (((x // 4) % 3) - 1)
            if y <= clay_edge:
                ny = (y - 11.5) / 8.0
                q = (((x // 4) + (y // 3)) % 3 - 1) * 0.12
                lit = -0.60 * nx - 0.72 * ny + q
                if lit > 0.46:
                    mat, tone = "birch_cream", 5
                elif lit > 0.18:
                    mat, tone = "red_cedar", 6
                elif lit > -0.10:
                    mat, tone = "red_cedar", 5
                elif lit > -0.38:
                    mat, tone = "red_cedar", 4
                else:
                    mat, tone = "red_cedar", 3 if nx < 0.72 else 2
                _, ct = tex_cluster(x, y, mat, tone, s=31, scale=3, amt=0.24)
                mc.P(x, y, mat, min(ct, 2) if (x == x1 and nx > 0.55) else ct)
            else:
                course = (y - 14) // 4
                wy = (y - 14) % 4
                wx = (x + (3 if course % 2 else 0)) % 6
                if wy == 3 or wx == 5:
                    mc.P(x, y, "slate_stone", 1 if nx < -0.25 else 0)
                else:
                    st = 4 if nx < -0.32 else (3 if nx < 0.22 else (2 if nx < 0.65 else 1))
                    if wy == 0 and wx <= 3 and nx < 0.45:
                        st = min(5, st + 1)
                    if x == x1 or y >= 27:
                        st = min(st, 1 if nx < 0.2 else 0)
                    mc.P(x, y, "slate_stone", st)

    # 3/4 Stone Smoke Flue on back-right crown (x=23..28, y=3..8)
    mc.R(23, 5, 6, 4, "slate_stone", 2)
    mc.HL(24, 3, 4, "slate_stone", 4)
    mc.HL(23, 4, 6, "slate_stone", 5)
    mc.R(25, 4, 2, 2, "red_cedar", 0)
    mc.R(27, 6, 2, 3, "slate_stone", 1)
    mc.P(28, 8, "slate_stone", 0)

    # Corner-nipped moss cushions blanketing cool left/upper kiln slopes
    for mx, my, mw, mh, nip in [
        (8, 7, 6, 3, 1), (6, 9, 6, 4, 0), (11, 10, 5, 3, 1),
        (5, 13, 5, 3, 0), (26, 12, 5, 3, 1), (7, 25, 5, 3, 0),
    ]:
        paint_tuft(mc, mx, my, mw, mh, "moss_olive", 5, 4, 2, nip=nip)

    # Projecting 3/4 Stone Arch Firing Vent + Glowing Charcoal Hearth (x=12..24, y=16..29)
    mc.HL(14, 16, 9, "roman_marble", 5)
    mc.HL(13, 17, 7, "roman_marble", 6)
    mc.HL(20, 17, 4, "roman_marble", 4)
    mc.HL(13, 18, 11, "roman_marble", 2)
    for y in range(18, 28):
        mc.P(12, y, "roman_marble", 4 if y < 25 else 3)
        mc.P(13, y, "roman_marble", 5 if y % 3 != 2 else 3)
        mc.P(14, y, "roman_marble", 3 if y % 3 != 2 else 2)
        mc.P(15, y, "roman_marble", 1)
        mc.P(22, y, "roman_marble", 3 if y < 23 else 2)
        mc.P(23, y, "roman_marble", 2 if y % 3 != 2 else 1)
        mc.P(24, y, "roman_marble", 0)
    for y in range(19, 28):
        ax0, ax1 = (16, 20) if y == 19 else (15, 21)
        mc.HL(ax0, y, ax1 - ax0 + 1, "red_cedar", 0)
    mc.HL(16, 24, 5, "maple_crimson", 2)
    mc.HL(16, 25, 5, "maple_crimson", 4)
    mc.HL(17, 25, 3, "autumn_amber", 4)
    mc.HL(16, 26, 5, "maple_crimson", 3)
    mc.HL(17, 26, 2, "autumn_amber", 5)
    mc.HL(15, 27, 7, "red_cedar", 1)
    mc.HL(14, 28, 9, "slate_stone", 1)
    mc.HL(16, 28, 5, "slate_stone", 0)

    # Pyramid of 6 side-by-side 3/4 round firewood billets beside vent (3 bottom, 2 mid, 1 top)
    for ex, ey in [(35, 25), (39, 25), (43, 25), (37, 22), (41, 22), (39, 19)]:
        draw_log_billet(mc, ex, ey, length=6)

    clean_speckles(mc, keep={"autumn_amber", "maple_crimson", "ginkgo_gold"})
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 3. bd-eco-craft-mossy-plank-walk (48x16, 3x1, formClass=C, decal=True)
# ─────────────────────────────────────────────────────────────────────────────
def build_mossy_plank_walk(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(48, 16, ramps)

    # Subtle wetland water/mud meniscus glints at sleeper tips (decal=True -> no box shadow!)
    for wx, wy, ww, wt in [
        (1, 6, 3, 2), (2, 13, 4, 1), (13, 13, 2, 1),
        (24, 13, 2, 1), (34, 13, 2, 2), (43, 6, 3, 2), (43, 13, 4, 1),
    ]:
        mc.HL(wx, wy, ww, "spring_water", wt)

    # Two horizontal mossy round-log sleepers running left-to-right (y=3..5 & y=10..12)
    for sy in (3, 10):
        mc.HL(1, sy, 45, "oak_bark", 3)
        mc.HL(1, sy + 1, 45, "oak_bark", 2)
        mc.HL(2, sy + 2, 44, "oak_bark", 0)
        mc.R(1, sy, 2, 2, "oak_bark", 4)
        mc.R(45, sy, 2, 2, "birch_cream", 4)
        mc.P(46, sy + 2, "oak_bark", 0)
    for mx, my, mw, mh in [
        (1, 2, 4, 3), (1, 9, 4, 3), (12, 3, 3, 3), (23, 10, 3, 3),
        (33, 3, 4, 3), (43, 2, 4, 3), (43, 9, 4, 3),
    ]:
        paint_tuft(mc, mx, my, mw, mh, "moss_olive", 5, 4, 2, nip=mx % 2)

    # Four thick weathered 3/4 crosswise timber planks (flat 10px top plane + 2px front thickness)
    planks = [
        (4, 9, 1, 10, 11, "red_cedar"),
        (14, 9, 2, 10, 23, "oak_bark"),
        (25, 9, 1, 10, 37, "red_cedar"),
        (35, 9, 2, 10, 53, "oak_bark"),
    ]
    for idx, (px0, pw, py0, th, seed, pmat) in enumerate(planks):
        mt = mc.ramp_len(pmat) - 1
        hi, mid, lo = mt - 1, mt - 2, max(1, mt - 3)
        for dy in range(th):
            y = py0 + dy
            for dx in range(pw):
                if dy == 0 and dx in (0, pw - 1) and (idx + dx) % 2 == 0:
                    continue
                x = px0 + dx
                grain = ((dx // 2) + (dy // 4) + seed) % 4
                t = hi if grain in (0, 1) and dx < 5 else (lo if grain == 3 else mid)
                if dx == 0 and dy < th - 1:
                    t = mt
                elif dx == pw - 1:
                    t = lo
                elif dy == th - 1:
                    t = mt if dx < pw - 2 else hi
                mc.P(x, y, pmat, t)

        # Natural weathered lengthwise split-grain groove + treenail pegs over sleepers
        mc.VL(px0 + 4 + (idx % 2), py0 + 2, 5, pmat, lo)
        mc.VL(px0 + 3 + (idx % 2), py0 + 2, 4, pmat, mt)
        for py_peg in (py0 + 2, py0 + th - 3):
            mc.P(px0 + 2, py_peg, "slate_stone", 2)
            mc.P(px0 + pw - 3, py_peg, "slate_stone", 1)

        # 2px front vertical cut thickness + tight 1px ground contact line
        fy = py0 + th
        for dx in range(pw):
            ft = lo if dx < pw // 2 else max(1, lo - 1)
            mc.P(px0 + dx, fy, pmat, ft)
            mc.P(px0 + dx, fy + 1, pmat, max(0, ft - 1))
        if fy + 2 < mc.h:
            mc.HL(px0 + 1, fy + 2, pw - 1, "oak_foliage", 0)

    for mx, my, nip in [(4, 1, 1), (19, 9, 0), (25, 2, 0), (40, 9, 1)]:
        paint_tuft(mc, mx, my, 4, 3, "moss_olive", 5, 4, 2, nip=nip)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 4. bd-eco-bush-azalea-pink (32x32, 2x2, formClass=A, decal=False)
# ─────────────────────────────────────────────────────────────────────────────
def sculpt_shrub_lobe(
    mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int,
    *, seed: int, bias: int = 0, crevice: bool = True,
) -> None:
    """Sculpt a jagged stepped Keyaki-style shrub foliage lobe (zero radial blob rings)."""
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 2),
        (-rx // 2 + 1, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, rx, ry - 1),
        (-rx // 2, ry // 2 - 1, rx, ry),
        (rx // 2, ry // 2 - 1, rx, ry - 1),
        (-rx + 2, 0, 4, ry),
        (rx - 2, 1, 4, ry),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 3) % 3) - 1 if idx >= 2 else 0
        bx, by = cx + ox + jx - bw // 2, cy + oy - bh // 2
        for dy in range(max(2, bh)):
            for dx in range(max(3, bw)):
                if (dy in (0, bh - 1)) and (dx in (0, bw - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 2 <= py < mc.h - 2:
                    pts.add((px, py))

    if crevice:
        for px, py in pts:
            if (px, py - 1) not in pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] in ("lush_green", "oak_foliage", "cherry_pink"):
                    mc.P(px, py - 1, g[0], max(1, g[1] - 1))

    for px, py in pts:
        nx = (((px // 2) * 2 + 1) - cx) / max(1.0, float(rx))
        ny = (((py // 2) * 2 + 1) - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) + (py // 2)) % 3 - 1) * 0.16
        lit = -0.58 * nx - 0.78 * ny + shelf
        t = 5 if lit > 0.48 else (4 if lit > 0.14 else (3 if lit > -0.22 else (2 if lit > -0.56 else 1)))
        _, ct = tex_cluster(px, py, "lush_green", t + bias, s=seed + 13, scale=3, amt=0.25)
        tone = max(1, min(5, ct))
        if ((px, py + 1) not in pts and ny > 0.25) or ((px + 1, py) not in pts and nx > 0.35 and ny > -0.05):
            tone = 0 if (ny > 0.62 or (nx > 0.60 and ny > 0.20)) else min(tone, 1)
        elif ((px, py - 1) not in pts or (px - 1, py) not in pts) and nx <= 0.20 and ny <= 0.20:
            tone = max(tone, 4 + max(0, bias))
        mc.P(px, py, "lush_green", min(6, tone))
    paint_tuft(mc, cx - rx // 2, cy - ry // 2, 5, 3, "lush_green", min(6, 5 + max(0, bias)), 4, 3, nip=seed)


def paint_azalea_drift(mc: MaterialCanvas, x0: int, y0: int, w: int, h: int, lvl: int, nip: int = 0) -> None:
    """Paint an organic stepped multi-petal pink azalea blossom drift (zero 1px bullseye dots)."""
    hi, mid, lo, deep = (5, 4, 3, 2) if lvl >= 2 else ((4, 3, 2, 1) if lvl == 1 else (3, 2, 1, 0))
    paint_tuft(mc, x0, y0, w, h, "cherry_pink", hi, mid, lo, nip=nip)
    if w >= 5:
        paint_tuft(mc, x0 + 2, y0 - 1, w - 2, max(2, h - 1), "cherry_pink", hi, mid, lo, nip=nip + 1)
        mc.HL(x0 + 1, y0 + h - 1, w - 2, "cherry_pink", deep)  # stepped petal overhang fold


def build_azalea_pink_bush(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(32, 32, ramps)

    # Grounded 2px base shadow + gnarled splayed woody root flare & mossy forest floor (y=24..30)
    mc.HL(5, 28, 22, "oak_foliage", 0)
    mc.HL(7, 29, 18, "oak_foliage", 0)
    mc.HL(11, 30, 10, "oak_foliage", 0)
    paint_tuft(mc, 6, 26, 6, 3, "moss_olive", 4, 3, 1, nip=0)
    paint_tuft(mc, 20, 26, 5, 3, "moss_olive", 3, 2, 1, nip=1)

    # Gnarled Y-forked central woody stem + angled side root (not vertical fence posts!)
    for dy, (lx, w) in enumerate([(13, 5), (14, 4), (14, 4), (13, 5), (12, 7)]):
        y = 24 + dy
        mc.P(lx, y, "oak_bark", 3)
        mc.HL(lx + 1, y, max(1, w - 2), "oak_bark", 2 if dy < 3 else 1)
        mc.P(lx + w - 1, y, "oak_bark", 0)

    # Asymmetric 3/4 multi-lobed spreading mountain shrub silhouette (x=2..29, y=4..27)
    for cx, cy, rx, ry, seed, bias, crev in [
        (12, 9, 7, 5, 11, 1, False),   # sunlit upper-left crown
        (20, 10, 7, 5, 23, 0, True),   # upper-right crown
        (7, 16, 6, 5, 37, 1, True),    # broad spreading left bough
        (24, 17, 6, 5, 49, -1, True),  # shaded right bough
        (15, 15, 7, 6, 61, 1, True),   # lush central dome
        (10, 22, 7, 5, 73, 0, True),   # low cascading front-left skirt (dips to y=26)
        (20, 21, 6, 5, 89, -1, True),  # shaded front-right skirt
    ]:
        sculpt_shrub_lobe(mc, cx, cy, rx, ry, seed=seed, bias=bias, crevice=crev)

    # variably-sized stepped pink azalea blossom drifts following 45-deg 3D shrub planes
    for x0, y0, w, h, lvl, nip in [
        (7, 5, 7, 4, 2, 0),    # sweeping sunlit top-left blossom crown drift
        (17, 7, 6, 3, 2, 1),   # upper-right crown drift
        (3, 13, 6, 4, 2, 1),   # sunlit far-left cascading shoulder drift
        (12, 12, 7, 4, 2, 0),  # central hero blossom shelf
        (21, 13, 6, 3, 1, 0),  # mid-right rose cluster
        (6, 19, 6, 4, 1, 1),   # lower-left foreground blossom drift
        (14, 18, 6, 3, 1, 0),  # lower-center blossom cluster
        (22, 18, 6, 4, 0, 1),  # deep-shaded lower-right plum-pink cluster
        (9, 23, 5, 3, 1, 0),   # low skirt overhang cluster
    ]:
        paint_azalea_drift(mc, x0, y0, w, h, lvl, nip=nip)

    # Interlocking green leaf notches framing the blossom drifts + fallen petals on moss
    for lx, ly, hi, mid, lo in [
        (13, 8, 6, 5, 3), (9, 10, 6, 4, 3), (18, 15, 5, 4, 2),
        (11, 17, 5, 3, 2), (19, 22, 3, 2, 1),
    ]:
        paint_tuft(mc, lx, ly, 4, 2, "lush_green", hi, mid, lo, nip=lx % 2)
    mc.HL(7, 28, 3, "cherry_pink", 4)
    mc.HL(21, 28, 2, "cherry_pink", 3)

    clean_speckles(mc)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "bd-eco-craft-birdhouse-post.png": build_birdhouse_post(ramps),
        "bd-eco-craft-charcoal-kiln-mound.png": build_charcoal_kiln_mound(ramps),
        "bd-eco-craft-mossy-plank-walk.png": build_mossy_plank_walk(ramps),
        "bd-eco-bush-azalea-pink.png": build_azalea_pink_bush(ramps),
    }
    for filename, canvas in targets.items():
        canvas.save(OUT_DIR / filename)


if __name__ == "__main__":
    main()
