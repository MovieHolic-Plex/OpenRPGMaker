#!/usr/bin/env python3
"""Generate wild_frontier wf03_b02 forest ecosystem micro-batch (2 sprites, 64x64).

Derek Yu v3.1 + OPRN v5 craft laws:
- Stepped Keyaki tuft clusters (zero MaterialCanvas.blob() / smooth radial rings)
- Selective outlining (sunlit top-left crowns stay bright; darks only on BR overhangs & crevices)
- Chunky 2-5px branches/roots/fronds, 3-8px contiguous clusters, zero 1px confetti, zero #000000
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/fable-city.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_tuft_block(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a chunky stepped pixel tuft (2-6px) with clipped corners when >=4x3."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            mc.P(x + dx, y + dy, mat, t)


def sculpt_stepped_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: list[tuple[str, int]],
    *,
    crevice: tuple[str, int],
    jog_seed: int = 0,
    undercut_top: bool = False,
) -> None:
    """Sculpt a 3D stepped Keyaki foliage/blossom lobe out of chunky 3-6px tufts.

    `tones` ordered [0]=deep_br_shadow, [1]=shade, [2]=mid, [3]=lit, [4]=crown_hi.
    Uses quantized stepped row spans and discrete chunky tuft stamps (never radial rings).
    Sunlit top-left edges stay bright (selective outlining); bottom-right gets overhang shade.
    """
    if undercut_top:
        for dx in range(-rx + 2, rx - 1):
            for uy in range(cy - ry - 1, cy - ry + 2):
                if mc.on(cx + dx, uy):
                    mc.P(cx + dx, uy, crevice[0], crevice[1])

    for band in range(-ry, ry + 1, 2):
        ny = band / float(max(1, ry))
        ay = abs(ny)
        if ay < 0.30:
            half_w = rx
        elif ay < 0.58:
            half_w = rx - 2
        elif ay < 0.82:
            half_w = max(4, rx - 4)
        else:
            half_w = max(3, rx - 7)

        b_idx = (band // 2) + jog_seed
        left_jog = 1 if (b_idx % 3 == 0 and ay < 0.75) else 0
        right_jog = 1 if ((b_idx + 1) % 3 == 0 and ay < 0.75) else 0
        x0 = cx - half_w + left_jog
        x1 = cx + half_w - right_jog
        if x1 - x0 < 3:
            continue

        for dy in (0, 1):
            py = cy + band + dy
            if py > cy + ry:
                continue
            span = x1 - x0 + 1
            for i in range(span):
                px = x0 + i
                bx = (px - cx) // 3
                by = (py - cy) // 2
                diag = bx * 0.55 + by * 0.85
                if diag <= -2.0:
                    mat, t = tones[4]
                elif diag <= -0.6:
                    mat, t = tones[3]
                elif diag <= 0.8:
                    mat, t = tones[2]
                elif diag <= 1.9:
                    mat, t = tones[1]
                else:
                    mat, t = tones[0]

                is_bot = py >= cy + ry - 1 or (dy == 1 and ay >= 0.74 and i > span // 3)
                is_rt = i >= span - 1 and ny > -0.10
                if is_bot and i > span // 4:
                    mat, t = tones[0]
                elif is_rt:
                    mat, t = tones[0] if ny > 0.25 else tones[1]
                mc.P(px, py, mat, t)

    tuft_specs = [
        (-rx // 2 - 1, -ry // 2 - 1, 5, 3, tones[4]),
        (-2, -ry + 1, 5, 2, tones[4]),
        (-rx + 2, -2, 4, 3, tones[3]),
        (1, -ry // 2 + 1, 5, 3, tones[3]),
        (-rx // 2, 1, 5, 3, tones[2]),
        (rx // 3 - 1, -2, 4, 3, tones[2]),
        (-3, ry // 2 - 1, 5, 2, tones[1]),
        (rx // 3 - 1, ry // 3, 4, 3, tones[1]),
    ]
    for ox, oy, tw, th, (tmat, tt) in tuft_specs:
        tx, ty = cx + ox, cy + oy
        if mc.on(tx + 1, ty + 1):
            paint_tuft_block(mc, tx, ty, tw, th, tmat, tt)


def paint_thick_limb(
    mc: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    mat: str,
    *,
    lit_t: int,
    mid_t: int,
    shd_t: int,
    drk_t: int,
) -> None:
    """Paint a chunky 3-5px thick 3/4 branch or root with lit top-left & shaded bottom-right."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        horizontal = abs(x1 - x0) > abs(y1 - y0)
        for s in range(steps + 1):
            px = round(x0 + (x1 - x0) * s / steps)
            py = round(y0 + (y1 - y0) * s / steps)
            w = max(2, round(w0 + (w1 - w0) * s / steps))
            if horizontal:
                for k in range(w):
                    t = lit_t if k == 0 else mid_t if k < w - 1 else drk_t
                    mc.P(px, py + k, mat, t)
            else:
                for k in range(w):
                    t = lit_t if k == 0 else mid_t if k < w - 2 else shd_t if k == w - 2 else drk_t
                    mc.P(px + k, py, mat, t)


def draw_willow_curtain(
    mc: MaterialCanvas,
    x: int,
    y_top: int,
    width: int,
    length: int,
    tones: list[tuple[str, int]],
    *,
    sway_dir: int = 0,
) -> None:
    """Paint an organic stepped 2-4px drooping willow frond ribbon with gentle sway & leaf nodes."""
    for dy in range(length):
        # Stepped 1px sway halfway down so curtains drape naturally instead of stiff bars
        shift = sway_dir if dy >= (length * 3) // 5 else 0
        w = width if dy < length - 4 else max(2, width - 1)
        # Add 1px chunky leaf bulge every 6px along upper/mid strand
        bulge = 1 if (3 <= dy <= length - 6 and (dy % 6 in (0, 1))) else 0
        py = y_top + dy
        for dx in range(-bulge if sway_dir <= 0 else 0, w + (bulge if sway_dir > 0 else 0)):
            px = x + shift + dx
            is_left = dx <= (0 if bulge == 0 or sway_dir > 0 else -1)
            if dy < 3:
                mat, t = tones[3] if is_left else tones[2]
            elif dy < length - 4:
                mat, t = tones[3] if (is_left and bulge) else (tones[2] if is_left else (tones[1] if dx < w - 1 else tones[0]))
            else:
                mat, t = tones[1] if is_left else tones[0]
            mc.P(px, py, mat, t)


def paint_mounded_drift(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    *,
    crest_mat: str,
    crest_t: int,
    mid_mat: str,
    mid_t: int,
    lip_mat: str,
    lip_t: int,
) -> None:
    """Paint an organic 3/4 mounded petal/moss drift cushion (stepped silhouette, >=3px thick)."""
    mc.HL(x + 2, y, max(3, w - 4), crest_mat, crest_t)
    mc.HL(x + 1, y + 1, w - 2, mid_mat, mid_t)
    mc.HL(x + 1, y + 1, max(2, (w - 2) // 2), crest_mat, crest_t)
    mc.HL(x, y + 2, w, lip_mat, lip_t)
    mc.HL(x, y + 2, 2, mid_mat, mid_t)


def build_korok_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-korok-willow (64x64): Mystical 3/4 drooping sage-and-emerald willow + lantern hollow."""
    mc = MaterialCanvas(64, 64, ramps)

    back_tones = [("foliage", 1), ("midori", 1), ("midori", 2), ("midori", 3), ("midori", 4)]
    sage_tones = [("midori", 1), ("midori", 2), ("midori", 4), ("midori", 5), ("midori", 6)]
    emer_tones = [("foliage", 1), ("foliage", 2), ("midori", 3), ("foliage", 4), ("midori", 6)]

    # 1. Deep background under-canopy mass & drooping willow curtains behind trunk
    mc.R(19, 18, 26, 13, "foliage", 1)
    for cx, y0, w, ln, sw in [
        (7, 23, 3, 23, -1),
        (11, 21, 4, 28, -1),
        (16, 23, 3, 25, 0),
        (21, 25, 3, 18, 0),
        (41, 25, 3, 19, 0),
        (45, 23, 4, 26, 0),
        (50, 21, 4, 28, 1),
        (55, 24, 3, 22, 1),
    ]:
        draw_willow_curtain(mc, cx, y0, w, ln, back_tones, sway_dir=sw)

    # 2. Gnarled ancient willow trunk, grounded root crotch & flaring buttress roots
    mc.R(25, 53, 14, 5, "darkwood", 1)  # solid shaded root core (prevents hollow pinhole under trunk)
    mc.R(27, 57, 10, 3, "ink", 0)
    paint_thick_limb(mc, [(27, 50, 4), (21, 55, 4), (15, 58, 3)], "wood", lit_t=5, mid_t=3, shd_t=2, drk_t=1)
    paint_thick_limb(mc, [(30, 52, 4), (26, 57, 4), (23, 60, 3)], "wood", lit_t=5, mid_t=4, shd_t=2, drk_t=1)
    paint_thick_limb(mc, [(34, 52, 4), (37, 57, 4), (40, 60, 3)], "wood", lit_t=4, mid_t=3, shd_t=2, drk_t=1)
    paint_thick_limb(mc, [(36, 50, 4), (42, 55, 4), (48, 58, 3)], "wood", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    # Mossy 3/4 root top ridges & forest mist-fern tufts nestled around roots
    paint_tuft_block(mc, 16, 56, 4, 2, "moss", 4)
    paint_tuft_block(mc, 22, 54, 4, 2, "moss", 3)
    paint_tuft_block(mc, 42, 54, 4, 2, "midori", 3)
    paint_tuft_block(mc, 18, 58, 4, 2, "teal", 3)
    paint_tuft_block(mc, 44, 58, 4, 2, "midori", 2)

    # Main gnarled trunk body (x=25..39, y=26..54) with chunky vertical bark plates
    for y in range(26, 55):
        flare = max(0, (y - 46) // 2)
        lx = 26 - flare
        rx = 38 + flare
        span = rx - lx + 1
        for i in range(span):
            px = lx + i
            ridge = ((px - 24) // 3) % 3
            if i <= 1:
                t = 5 if y < 44 else 4
            elif i < span // 2:
                t = 4 if ridge != 1 else 3
            elif i < span - 2:
                t = 3 if ridge == 0 else 2
            else:
                t = 1
            mc.P(px, y, "wood", t)
    # Deep vertical bark crevices & mossy shoulder
    mc.R(31, 28, 2, 7, "wood", 1)
    mc.R(35, 30, 2, 7, "wood", 1)
    mc.R(28, 51, 2, 5, "wood", 2)
    mc.R(34, 52, 2, 5, "wood", 1)
    paint_tuft_block(mc, 25, 32, 3, 5, "moss", 4)
    mc.R(25, 37, 2, 3, "moss", 3)

    # Upper boughs branching into willow crown
    paint_thick_limb(mc, [(27, 30, 4), (20, 25, 4), (14, 22, 3)], "wood", lit_t=5, mid_t=3, shd_t=2, drk_t=1)
    paint_thick_limb(mc, [(35, 30, 4), (42, 25, 4), (48, 22, 3)], "wood", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    # 3. Organic Oval 3/4 Staggered Hollow Knot + Warm Glowing Forest Lantern (x=27..37, y=37..50)
    # Rounded gnarly bark callus rim (clipped corners so it reads as an organic tree knot, not a box)
    mc.HL(29, 37, 6, "wood", 4)
    mc.HL(28, 38, 8, "wood", 4)
    mc.R(27, 39, 10, 9, "wood", 2)
    mc.R(27, 39, 2, 8, "wood", 5)      # sunlit left callus rim
    mc.R(36, 40, 2, 8, "wood", 1)      # shaded right bark rim
    # Recessed 3/4 hollow cavity (staggered Y arch + 2px top soffit + 2px warm-lit inner right wall)
    mc.HL(30, 39, 4, "darkwood", 0)    # curved upper arch soffit
    mc.R(29, 40, 7, 7, "darkwood", 1)
    mc.HL(29, 40, 6, "darkwood", 0)    # under-brow soffit shadow
    mc.R(34, 41, 2, 6, "cha", 4)       # 3/4 inner right wood wall warmed by lantern!
    mc.HL(29, 47, 7, "cha", 5)         # warm lantern-lit 3/4 wooden sill top plane
    mc.HL(28, 48, 8, "cha", 3)         # sill front lip
    mc.HL(29, 49, 6, "wood", 1)        # curved lower knot shadow
    # Tiny lantern inside hollow (chunky 2-4px forms: dark cap + glowing golden-amber core)
    mc.R(31, 40, 2, 1, "kuro", 3)
    mc.R(30, 41, 4, 2, "kuro", 2)
    mc.R(30, 43, 4, 3, "orange", 4)
    mc.R(31, 43, 2, 2, "yellow", 5)
    mc.R(30, 46, 4, 1, "cha", 3)

    # 4. Multi-Lobed 3/4 Stepped Willow Canopy (7 overlapping 3D lobes + cascading front fronds)
    sculpt_stepped_lobe(mc, 18, 17, 11, 8, back_tones, crevice=("foliage", 0), jog_seed=1)
    sculpt_stepped_lobe(mc, 45, 18, 11, 8, back_tones, crevice=("foliage", 0), jog_seed=2)
    sculpt_stepped_lobe(mc, 13, 25, 9, 7, emer_tones, crevice=("foliage", 1), jog_seed=3, undercut_top=True)
    sculpt_stepped_lobe(mc, 50, 26, 9, 7, emer_tones, crevice=("foliage", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 24, 20, 11, 8, sage_tones, crevice=("midori", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 40, 21, 11, 8, emer_tones, crevice=("foliage", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 31, 11, 12, 7, sage_tones, crevice=("midori", 1), jog_seed=0, undercut_top=True)

    # Sunlit top-left crown highlight tufts (selective outlining: bright sage/moss at top-left rim)
    paint_tuft_block(mc, 23, 5, 5, 2, "midori", 6)
    paint_tuft_block(mc, 27, 4, 5, 2, "moss", 5)
    paint_tuft_block(mc, 15, 11, 4, 3, "midori", 6)
    paint_tuft_block(mc, 16, 15, 5, 3, "moss", 5)

    # Front-draping stepped willow frond curtains framing the lantern hollow
    for fx, fy, fw, fl, sw in [
        (5, 27, 3, 18, -1),
        (9, 28, 3, 22, -1),
        (14, 28, 3, 21, 0),
        (19, 27, 3, 16, 0),
        (23, 26, 3, 8, 0),
    ]:
        draw_willow_curtain(mc, fx, fy, fw, fl, sage_tones, sway_dir=sw)
    for fx, fy, fw, fl, sw in [
        (38, 27, 3, 8, 0),
        (42, 28, 3, 16, 0),
        (47, 28, 3, 21, 0),
        (52, 28, 3, 22, 1),
        (56, 27, 3, 17, 1),
    ]:
        draw_willow_curtain(mc, fx, fy, fw, fl, emer_tones, sway_dir=sw)

    # Grounded 2px opaque contact shadow under roots & low mist ferns
    mc.foot_shadow(14, 59, 36, h=2, mat="ink", t=0)
    mc.foot_shadow(19, 61, 25, h=1, mat="ink", t=1)
    return mc


def build_cherry_satori(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-cherry-satori (64x64): Luminous 3/4 pink-and-cream blossom canopy + cedar bark + petal drifts."""
    mc = MaterialCanvas(64, 64, ramps)

    back_blossom = [("brick", 1), ("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4)]
    mid_blossom = [("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4), ("pink", 5)]
    crown_blossom = [("pink", 1), ("pink", 2), ("pink", 4), ("pink", 5), ("kinari", 5)]

    # 1. Deep back blossom under-canopy mass (prevents sky pinholes behind upper bough fork)
    mc.R(18, 16, 28, 14, "pink", 1)
    sculpt_stepped_lobe(mc, 15, 22, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=1)
    sculpt_stepped_lobe(mc, 48, 23, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=2)
    sculpt_stepped_lobe(mc, 32, 19, 13, 8, back_blossom, crevice=("brick", 1), jog_seed=0)

    # 2. Warm Cedar Bark Trunk, Solid Grounded Root Crotch & Sweeping Satori Boughs
    mc.R(26, 53, 12, 5, "wood", 1)  # shaded root-crotch core between spreading cedar roots
    mc.R(26, 57, 12, 3, "ink", 0)
    paint_thick_limb(mc, [(27, 50, 4), (21, 55, 4), (14, 58, 3)], "cedar", lit_t=5, mid_t=3, shd_t=2, drk_t=0)
    paint_thick_limb(mc, [(30, 52, 4), (26, 57, 4), (23, 60, 3)], "cedar", lit_t=5, mid_t=4, shd_t=2, drk_t=1)
    paint_thick_limb(mc, [(34, 52, 4), (38, 57, 4), (41, 60, 3)], "cedar", lit_t=4, mid_t=3, shd_t=1, drk_t=0)
    paint_thick_limb(mc, [(36, 49, 4), (43, 54, 4), (49, 57, 3)], "cedar", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    # Graceful Satori trunk with gentle S-sweep (y=31..54) & warm horizontal cherry-bark lenticel bands
    for y in range(31, 55):
        sway = -1 if y < 41 else 0
        flare = max(0, (y - 47) // 2)
        lx = 27 + sway - flare
        rx = 36 + sway + flare
        span = rx - lx + 1
        band_dark = (y % 5 == 0)
        for i in range(span):
            px = lx + i
            if i == 0:
                t = 5
            elif i < 3:
                t = 4 if not band_dark else 3
            elif i < span - 3:
                t = 3 if not band_dark else 2
            elif i < span - 1:
                t = 2 if not band_dark else 1
            else:
                t = 0
            mc.P(px, y, "cedar", t)
    # Chunky 2-3px cherry bark lenticel knots & shaded fork crotch
    mc.R(29, 38, 3, 2, "cedar", 1)
    mc.R(31, 44, 3, 2, "cedar", 1)
    mc.R(28, 49, 3, 2, "cedar", 4)
    mc.R(29, 32, 4, 3, "wood", 1)

    # Three sweeping 3/4 cedar boughs reaching out under and between the blossom clouds
    paint_thick_limb(mc, [(28, 35, 5), (21, 30, 4), (14, 26, 3)], "cedar", lit_t=5, mid_t=3, shd_t=1, drk_t=0)
    paint_thick_limb(mc, [(31, 33, 4), (30, 26, 4)], "cedar", lit_t=4, mid_t=3, shd_t=1, drk_t=0)
    paint_thick_limb(mc, [(34, 35, 5), (41, 31, 4), (48, 27, 3)], "cedar", lit_t=4, mid_t=2, shd_t=1, drk_t=0)

    # 3. Sculpted Multi-Lobed Pink-and-Cream Blossom Canopy (6 front/top stepped 3D clusters)
    sculpt_stepped_lobe(mc, 12, 26, 9, 7, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 52, 27, 9, 7, mid_blossom, crevice=("brick", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 21, 19, 11, 8, crown_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 43, 21, 11, 8, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 33, 24, 9, 6, mid_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 31, 11, 13, 7, crown_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)

    # Luminous cream-and-blush sunlit crown tufts along 45-deg top-left (zero dark outline on sunlit top!)
    for tx, ty, tw, th, mat, tt in [
        (22, 5, 5, 2, "cream", 6),
        (27, 4, 6, 2, "kinari", 5),
        (19, 7, 5, 3, "kinari", 5),
        (12, 13, 5, 3, "cream", 6),
        (14, 16, 5, 3, "pink", 5),
        (25, 13, 5, 3, "kinari", 5),
        (36, 14, 5, 3, "pink", 5),
        (6, 21, 4, 3, "kinari", 5),
    ]:
        paint_tuft_block(mc, tx, ty, tw, th, mat, tt)

    # Chunky 3-5px overhanging blossom tufts along lower canopy skirt
    for tx, ty, tw, th, mat, tt in [
        (8, 31, 4, 2, "pink", 2),
        (17, 26, 4, 2, "pink", 3),
        (30, 29, 5, 2, "pink", 2),
        (41, 28, 5, 2, "pink", 2),
        (50, 32, 4, 2, "pink", 1),
    ]:
        paint_tuft_block(mc, tx, ty, tw, th, mat, tt)

    # 4. Grounded 3/4 Mounded Petal Drifts & Moss Tufts at the Roots (stepped cushions, ZERO 1px confetti!)
    paint_tuft_block(mc, 19, 55, 4, 2, "moss", 4)
    paint_tuft_block(mc, 43, 55, 4, 2, "moss", 3)

    paint_mounded_drift(mc, 10, 56, 8, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 27, 57, 9, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 43, 57, 8, crest_mat="pink", crest_t=5, mid_mat="pink", mid_t=3, lip_mat="pink", lip_t=2)

    # Grounded 2px opaque contact shadow beneath roots & petal drifts
    mc.foot_shadow(11, 59, 41, h=2, mat="ink", t=0)
    mc.foot_shadow(22, 61, 21, h=1, mat="ink", t=1)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)

    targets = {
        "wf-w03-tree-korok-willow": build_korok_willow,
        "wf-w03-tree-cherry-satori": build_cherry_satori,
    }
    for slug, builder in targets.items():
        out_path = OUT_DIR / f"{slug}.png"
        mc = builder(ramps)
        mc.save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
