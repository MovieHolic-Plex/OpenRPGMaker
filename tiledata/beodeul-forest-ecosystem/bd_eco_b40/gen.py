#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b40 generator (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b40/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-7px stepped pixel leaf/moss/ivy cluster (zero 1px noise, zero smooth circles)."""
    tone = max(0, min(mc.ramp_len(mat) - 1, t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            elif w >= 3 and h == 2 and dy == 0 and dx == w - 1 and shape % 2 == 1:
                continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk/bough/root segment across any ramp length."""
    n = mc.ramp_len(mat)
    hi = n - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.6), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.85, rad)
                    ny = (py - cy) / max(0.75, rad * 0.68)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.27:
                        tone = (hi - 1 if n >= 7 else hi) + lit_bias
                        if rel < 0.14 and n >= 7 and lit_bias >= 0:
                            tone = hi
                    elif rel < 0.58:
                        mid = (hi - 2 if plate == 0 and rel < 0.43 else hi - 3) if n >= 6 else (3 if plate == 0 and rel < 0.44 else 2)
                        tone = mid + lit_bias
                    elif rel < 0.83:
                        tone = (max(1, hi - 4) if n >= 6 else 1) + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1
                    mc.P(px, py, mat, max(0, min(hi, tone)))


def sculpt_canopy_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "oak_foliage",
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
) -> None:
    """Sculpt a jagged stepped 3/4 Keyaki/Oak foliage lobe from overlapped 2-5px leaf-tuft shelves."""
    hi = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-2, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx, ry - 1),
        (-rx + 3, -1, 5, ry),
        (rx - 3, 1, 5, ry),
        (-2, -ry + 2, rx, 4),
        (1, ry - 2, rx, 4),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        bx, by = cx + ox + jx - bw // 2, cy + oy - bh // 2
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

    if crevice_top:
        for (px, py) in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] in ("oak_foliage", "lush_green"):
                    mc.P(px, py - 1, g[0], max(1, g[1] - (1 if g[1] >= 4 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] in ("oak_foliage", "lush_green"):
                    mc.P(px - 1, py, g[0], max(1, g[1] - 1))

    for (px, py) in lobe_pts:
        nx = ((px // 3) * 3 + 1 - cx) / max(1.0, float(rx))
        ny = ((py // 2) * 2 + 1 - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 3)) % 3
        score = -0.58 * nx - 0.80 * ny + (jag - 1) * 0.16
        t = (hi if sun_crown else hi - 1) if score > 0.55 else (hi - 1 if score > 0.16 else (max(2, hi - 2) if score > -0.22 else (max(1, hi - 3) if score > -0.58 else 1)))
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 17, scale=3, amt=0.26)
        tone = max(1, min(hi, ct))
        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.30) or (is_rt and nx > 0.38 and ny > -0.05):
            tone = 0 if (ny > 0.62 or (nx > 0.62 and ny > 0.25)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else (hi - 2))
        mc.P(px, py, mat, tone)

    tufts = [
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, min(hi, hi + tone_shift)),
        (-1, -ry // 2, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 + 1, 0, 5, 3, max(3, min(hi, hi - 1 + tone_shift))),
        (2, -2, 5, 3, max(3, min(hi, hi - 1 + tone_shift))),
        (-2, 3, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 1, 2, 4, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
        (1, ry // 2 + 1, 5, 2, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)
            if 2 <= tt <= hi - 1 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)


def sculpt_stone_34(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, *, moss: bool = True, seed: int = 0) -> None:
    """Sculpt a 3/4 damp waterside boulder with distinct ~42% sunlit top slab plane + shaded front face."""
    x0, y0 = cx - w // 2, cy - h // 2
    top_h = max(2, int(round(h * 0.42)))
    for dy in range(h):
        for dx in range(w):
            if (dy == 0 or dy == h - 1) and (dx == 0 or dx == w - 1):
                continue
            if dy == 0 and dx == w - 2 and w >= 6:
                continue
            if dy < top_h:
                tone = 5 if (dx < w * 0.55 and dy <= 1) else (4 if dx < w * 0.80 else 3)
            elif dy == top_h:
                tone = 3 if dx < w * 0.45 else 2
            else:
                tone = 2 if dx < w * 0.35 else (1 if dx < w * 0.78 and dy < h - 1 else 0)
            mc.P(x0 + dx, y0 + dy, "slate_stone", tone)
    if moss and w >= 6:
        paint_tuft(mc, cx - 1, y0 + 1, max(4, w - 3), 2, "moss_olive", 4, shape=seed)
        paint_tuft(mc, cx - 2, y0 + 1, max(3, w - 5), 2, "moss_olive", 5, shape=seed + 1)


def paint_shelf_fungus(mc: MaterialCanvas, cx: int, cy: int, w: int) -> None:
    """Paint a 3/4 horizontal bracket polypore shelf (bright cream/ochre top plane + dark rust underside)."""
    x0 = cx - w // 2
    for dx in range(w):
        if w >= 5 and dx == w - 1:
            mc.P(x0 + dx, cy + 1, "fungi_berry", 2)
            continue
        mc.P(x0 + dx, cy, "fungi_berry", 5 if dx < max(2, w // 2) else 4)
        mc.P(x0 + dx, cy + 1, "fungi_berry", 2 if dx < w // 2 else 1)


def polish_canvas(mc: MaterialCanvas, max_pinhole_y: int = 54) -> None:
    """Close accidental 1px interior pinholes and absorb isolated 1px confetti speckles."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(max_pinhole_y, mc.h - 1)):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        b = max(set(valid), key=valid.count)
                        fills.append((x, y, b[0], b[1]))
        for x, y, m, t in fills:
            mc.P(x, y, m, t)
    for _ in range(2):
        upd: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if len(nbs) >= 3 and all(g != cur for g in nbs):
                    b = max(set(nbs), key=nbs.count)
                    upd.append((x, y, b[0], b[1]))
        for x, y, m, t in upd:
            mc.P(x, y, m, t)


def build_alder_roots(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 3/4 waterside alder tree standing on arched stilt-like exposed roots over damp mossy stones."""
    mc = MaterialCanvas(48, 64, ramps)

    # Flat 2:1 foreshortened shallow stream margin & chunky Y-staggered damp mossy boulders under stilts
    for py in range(53, 61):
        for px in range(10, 39):
            if ((px - 24.0) / 14.2) ** 2 + ((py - 57.0) / 4.0) ** 2 <= 1.0:
                mc.P(px, py, "spring_water", 1 if py < 56 else (3 if px < 25 else 2))
    mc.HL(16, 58, 5, "spring_water", 5)
    mc.HL(17, 59, 4, "spring_water", 6)
    mc.HL(27, 59, 4, "spring_water", 5)

    sculpt_stone_34(mc, 24, 51, 11, 7, moss=True, seed=5)
    sculpt_stone_34(mc, 13, 54, 10, 6, moss=True, seed=3)
    sculpt_stone_34(mc, 35, 55, 10, 6, moss=True, seed=7)
    sculpt_stone_34(mc, 23, 56, 8, 5, moss=True, seed=11)

    # Back canopy lobe & back stilt roots straddling the damp stones
    sculpt_canopy_lobe(mc, 32, 18, 10, 7, mat="oak_foliage", seed=13, tone_shift=-1, sun_crown=False)
    draw_limb(mc, [(24, 41, 2.3), (28, 47, 1.8), (29, 53, 1.5)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(25, 40, 2.5), (33, 45, 2.0), (38, 52, 1.7), (40, 58, 1.4)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(21, 41, 2.3), (15, 47, 1.8), (13, 53, 1.5)], mat="oak_bark", lit_bias=-1)

    # Elevated alder trunk & foreground arched stilt legs clasping over the mossy boulders
    draw_limb(mc, [(23, 42, 4.1), (22, 35, 3.6), (22, 26, 3.2)], mat="oak_bark")
    draw_limb(mc, [(21, 32, 2.6), (15, 24, 2.1)], mat="oak_bark")
    draw_limb(mc, [(24, 31, 2.5), (31, 24, 2.0)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(20, 41, 2.8), (12, 45, 2.3), (9, 52, 1.9), (8, 59, 1.5)], mat="oak_bark")
    draw_limb(mc, [(22, 42, 2.7), (18, 49, 2.2), (17, 56, 1.8), (16, 60, 1.5)], mat="oak_bark")
    draw_limb(mc, [(25, 42, 2.6), (31, 49, 2.1), (33, 56, 1.8), (34, 60, 1.5)], mat="oak_bark", lit_bias=-1)

    mc.R(21, 43, 4, 2, "oak_bark", 0)
    paint_tuft(mc, 21, 40, 5, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 20, 39, 3, 2, "moss_olive", 5, shape=2)

    # Multi-lobed waterside alder crown (stepped Keyaki tufts + lush_green upper-left shelves)
    sculpt_canopy_lobe(mc, 23, 11, 11, 7, mat="oak_foliage", seed=19, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 12, 17, 9, 7, mat="oak_foliage", seed=23, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 13, 24, 8, 6, mat="oak_foliage", seed=29, crevice_top=True, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 35, 23, 9, 6, mat="oak_foliage", seed=31, crevice_top=True, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 23, 20, 10, 7, mat="oak_foliage", seed=37, crevice_top=True, sun_crown=True)

    for tx, ty, tw, th, tt in ((19, 7, 5, 3, 6), (25, 8, 5, 3, 5), (10, 13, 5, 3, 6), (16, 14, 5, 3, 5), (22, 16, 5, 3, 5)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", tt, shape=tx + ty)

    polish_canvas(mc, max_pinhole_y=36)
    mc.foot_shadow(7, 60, 35, h=2, mat="oak_foliage", t=0)
    return mc


def build_vine_ivy(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 veteran 3/4 oak whose thick trunk is spiraled by chunky green-and-crimson climbing ivy vines."""
    mc = MaterialCanvas(48, 64, ramps)

    sculpt_canopy_lobe(mc, 33, 16, 10, 7, mat="oak_foliage", seed=41, tone_shift=-1, sun_crown=False)
    draw_limb(mc, [(27, 52, 2.8), (34, 56, 2.2), (39, 58, 1.5)], mat="oak_bark", lit_bias=-1)

    # Organic slightly sinuous veteran oak trunk & buttress roots
    draw_limb(mc, [(24, 57, 5.6), (23, 48, 5.0), (24, 39, 4.7), (23, 27, 4.3)], mat="oak_bark")
    draw_limb(mc, [(20, 53, 3.4), (14, 58, 2.5), (9, 60, 1.7)], mat="oak_bark")
    draw_limb(mc, [(24, 55, 3.1), (23, 60, 2.3)], mat="oak_bark")
    draw_limb(mc, [(27, 54, 3.0), (32, 59, 2.2), (35, 60, 1.6)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(20, 31, 3.2), (12, 24, 2.4)], mat="oak_bark")
    draw_limb(mc, [(26, 30, 3.0), (35, 24, 2.3)], mat="oak_bark", lit_bias=-1)

    # Broad veteran 3/4 oak crown
    sculpt_canopy_lobe(mc, 23, 10, 12, 7, mat="oak_foliage", seed=43, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 11, 16, 9, 7, mat="oak_foliage", seed=47, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 11, 23, 8, 6, mat="oak_foliage", seed=53, crevice_top=True, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 36, 23, 9, 6, mat="oak_foliage", seed=59, crevice_top=True, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 23, 21, 11, 7, mat="oak_foliage", seed=61, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 19, 15, 10, 6, mat="oak_foliage", seed=67, crevice_top=True, sun_crown=True)

    for tx, ty, tw, th in ((18, 6, 6, 3), (25, 7, 5, 3), (9, 12, 5, 3), (16, 13, 6, 3)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx)

    # Three helical climbing woody vine stems + chunky green-and-crimson ivy leaf clusters
    draw_limb(mc, [(13, 58, 1.3), (21, 53, 1.3), (28, 49, 1.2)], mat="red_cedar", lit_bias=-1)
    draw_limb(mc, [(18, 46, 1.3), (24, 41, 1.3), (28, 37, 1.2)], mat="red_cedar", lit_bias=-1)
    draw_limb(mc, [(26, 34, 1.2), (20, 30, 1.3), (15, 27, 1.2)], mat="red_cedar")

    ivy_clusters = [
        (13, 58, 5, 3, "lush_green", 5, 1),
        (17, 56, 5, 3, "lush_green", 6, 2),
        (21, 54, 5, 3, "lush_green", 4, 3),
        (25, 52, 5, 3, "lush_green", 3, 4),
        (28, 50, 4, 3, "lush_green", 2, 5),
        (23, 55, 4, 2, "maple_crimson", 4, 6),
        (18, 46, 5, 3, "lush_green", 5, 7),
        (21, 44, 5, 3, "maple_crimson", 5, 8),
        (23, 43, 4, 2, "maple_crimson", 6, 9),
        (25, 41, 5, 3, "maple_crimson", 4, 10),
        (28, 39, 4, 3, "maple_crimson", 2, 11),
        (26, 43, 4, 2, "autumn_amber", 4, 12),
        (26, 34, 4, 3, "lush_green", 3, 13),
        (23, 32, 5, 3, "maple_crimson", 4, 14),
        (19, 30, 5, 3, "maple_crimson", 5, 15),
        (16, 28, 5, 3, "lush_green", 5, 16),
        (14, 27, 4, 3, "maple_crimson", 6, 17),
        (15, 30, 4, 2, "maple_crimson", 4, 18),
    ]
    for cx, cy, w, h, mat, t, sh in ivy_clusters:
        paint_tuft(mc, cx, cy, w, h, mat, t, shape=sh)

    polish_canvas(mc, max_pinhole_y=55)
    mc.foot_shadow(8, 60, 31, h=2, mat="oak_foliage", t=0)
    return mc


def build_owl_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 3/4 ancient oak featuring a dark mid-trunk hollow cavity where amber owl eyes/feathers peek."""
    mc = MaterialCanvas(48, 64, ramps)

    sculpt_canopy_lobe(mc, 34, 16, 10, 7, mat="oak_foliage", seed=71, tone_shift=-1, sun_crown=False)
    draw_limb(mc, [(28, 52, 3.0), (35, 56, 2.3), (40, 58, 1.6)], mat="oak_bark", lit_bias=-1)

    # Extra-broad ancient gnarled oak trunk extending cleanly into the upper bough canopy (zero neck gap)
    draw_limb(mc, [(24, 57, 6.4), (24, 48, 6.0), (24, 39, 5.8), (24, 25, 4.9)], mat="oak_bark")
    draw_limb(mc, [(19, 53, 3.6), (13, 58, 2.7), (8, 60, 1.8)], mat="oak_bark")
    draw_limb(mc, [(23, 55, 3.3), (22, 60, 2.4)], mat="oak_bark")
    draw_limb(mc, [(28, 54, 3.2), (33, 59, 2.4), (36, 60, 1.7)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(19, 31, 3.3), (11, 24, 2.5)], mat="oak_bark")
    draw_limb(mc, [(28, 31, 3.1), (37, 25, 2.4)], mat="oak_bark", lit_bias=-1)

    paint_tuft(mc, 14, 57, 6, 3, "moss_olive", 4, shape=2)
    paint_tuft(mc, 13, 56, 4, 2, "moss_olive", 5, shape=3)
    paint_tuft(mc, 18, 58, 4, 2, "moss_olive", 3, shape=1)

    # Sheltering green oak boughs arching over the mid-trunk hollow
    sculpt_canopy_lobe(mc, 23, 10, 12, 7, mat="oak_foliage", seed=73, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 11, 16, 9, 7, mat="oak_foliage", seed=79, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 10, 24, 8, 6, mat="oak_foliage", seed=83, crevice_top=True, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 37, 24, 9, 6, mat="oak_foliage", seed=89, crevice_top=True, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 24, 22, 11, 7, mat="oak_foliage", seed=97, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 19, 14, 10, 6, mat="oak_foliage", seed=101, crevice_top=True, sun_crown=True)

    for tx, ty, tw, th in ((18, 6, 6, 3), (25, 7, 5, 3), (9, 12, 5, 3), (17, 13, 6, 3)):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx + 1)

    polish_canvas(mc, max_pinhole_y=55)

    # Sculpted arched 3D mid-trunk hollow cavity (x=19..28, y=35..48) + peeking forest owl
    mc.VL(19, 38, 9, "oak_bark", 4)
    mc.VL(20, 37, 10, "oak_bark", 3)
    mc.HL(22, 35, 4, "oak_bark", 2)
    mc.VL(28, 38, 9, "oak_bark", 0)
    mc.HL(21, 47, 6, "oak_bark", 4)
    mc.HL(20, 48, 8, "oak_bark", 3)

    # Rounded arched hollow vault interior
    mc.R(22, 36, 4, 2, "oak_foliage", 0)
    mc.R(21, 38, 6, 4, "oak_foliage", 0)
    mc.R(21, 42, 6, 5, "oak_bark", 0)

    # Peeking owl: ear-tufted tawny crown, 2x2 glowing amber eyes, warm beak & mottled cream breast feathers
    mc.R(21, 39, 2, 2, "red_cedar", 3)
    mc.R(25, 39, 2, 2, "red_cedar", 2)
    mc.R(22, 40, 4, 2, "red_cedar", 3)
    mc.R(21, 41, 2, 2, "ginkgo_gold", 5)
    mc.R(25, 41, 2, 2, "ginkgo_gold", 4)
    mc.R(23, 41, 2, 2, "oak_bark", 0)
    mc.R(23, 43, 2, 1, "autumn_amber", 4)
    mc.R(22, 44, 3, 3, "birch_cream", 4)
    mc.R(25, 44, 2, 3, "birch_cream", 2)
    mc.R(21, 44, 1, 3, "red_cedar", 3)

    paint_shelf_fungus(mc, 32, 57, 5)
    mc.foot_shadow(7, 60, 33, h=2, mat="oak_foliage", t=0)
    return mc


def build_woodpecker_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """32x64 sculpted 3/4 pale-bark standing snag with tiered woodpecker cavities, shelf fungi & climbing moss."""
    mc = MaterialCanvas(32, 64, ramps)

    # Organic sinuous pale-bark snag roots & tapering cylindrical trunk (birch_cream 0..6)
    draw_limb(mc, [(18, 52, 2.5), (23, 56, 2.0), (27, 58, 1.5)], mat="birch_cream", lit_bias=-1)
    draw_limb(mc, [(16, 56, 5.1), (15, 45, 4.6), (16, 33, 4.2), (15, 21, 3.8), (15, 11, 3.3)], mat="birch_cream")
    draw_limb(mc, [(13, 52, 3.0), (8, 57, 2.2), (4, 59, 1.5)], mat="birch_cream")
    draw_limb(mc, [(16, 54, 2.8), (15, 59, 2.1)], mat="birch_cream")
    draw_limb(mc, [(18, 54, 2.6), (22, 59, 2.0)], mat="birch_cream", lit_bias=-1)

    # Broken deadwood stub limbs with exposed inner heartwood breaks
    draw_limb(mc, [(13, 30, 2.5), (8, 26, 2.0), (6, 24, 1.6)], mat="birch_cream")
    mc.R(5, 23, 2, 3, "oak_bark", 3)
    draw_limb(mc, [(17, 21, 2.3), (22, 18, 1.8), (24, 17, 1.5)], mat="birch_cream", lit_bias=-1)
    mc.R(24, 16, 2, 2, "oak_bark", 2)

    # Splintered 3/4 broken snag spire + oblique hollow sapwood crown
    mc.R(12, 5, 2, 5, "birch_cream", 6)
    mc.R(14, 7, 2, 4, "oak_bark", 4)
    mc.R(16, 8, 2, 4, "oak_bark", 2)
    mc.R(18, 8, 2, 4, "birch_cream", 2)
    mc.R(14, 9, 3, 2, "oak_bark", 0)

    # Cohesive >=2px weathered bark fissures & climbing moss cushions
    mc.R(17, 24, 2, 4, "birch_cream", 2)
    mc.R(18, 35, 2, 4, "birch_cream", 1)
    mc.R(15, 47, 2, 4, "birch_cream", 2)
    for cx, cy, w, h, t, sh in (
        (9, 57, 5, 3, 4, 1),
        (8, 56, 4, 2, 5, 2),
        (13, 55, 5, 3, 3, 3),
        (20, 57, 5, 3, 2, 4),
        (11, 50, 5, 3, 4, 5),
        (10, 49, 3, 2, 5, 6),
        (12, 45, 4, 3, 4, 7),
        (12, 39, 4, 3, 4, 8),
        (13, 34, 3, 2, 5, 9),
    ):
        paint_tuft(mc, cx, cy, w, h, "moss_olive", t, shape=sh)

    polish_canvas(mc, max_pinhole_y=56)

    # Three tiered arched/oval 3/4 woodpecker cavities (rounded crown + dark cavity + chiseled sapwood sill)
    # Upper oval cavity
    mc.R(15, 14, 2, 1, "oak_bark", 1)
    mc.R(14, 15, 3, 3, "oak_bark", 0)
    mc.R(14, 18, 3, 1, "autumn_amber", 4)
    mc.R(13, 15, 1, 3, "oak_bark", 3)
    # Middle larger nesting cavity
    mc.R(14, 26, 2, 2, "oak_bark", 0)
    mc.R(13, 28, 4, 3, "oak_bark", 0)
    mc.R(13, 31, 4, 1, "autumn_amber", 4)
    mc.R(12, 28, 1, 3, "oak_bark", 4)
    # Lower foraging cavity
    mc.R(16, 39, 2, 1, "oak_bark", 1)
    mc.R(15, 40, 3, 3, "oak_bark", 0)
    mc.R(15, 43, 3, 1, "autumn_amber", 3)
    mc.R(14, 40, 1, 3, "oak_bark", 3)

    # Y-staggered 3/4 bracket shelf fungi clusters jutting from trunk sides
    paint_shelf_fungus(mc, 19, 33, 5)
    paint_shelf_fungus(mc, 21, 36, 5)
    paint_shelf_fungus(mc, 11, 46, 5)
    paint_shelf_fungus(mc, 13, 49, 5)

    mc.foot_shadow(4, 59, 24, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-tree-alder-roots": build_alder_roots,
        "bd-eco-tree-vine-ivy": build_vine_ivy,
        "bd-eco-tree-owl-hollow": build_owl_hollow,
        "bd-eco-tree-woodpecker-snag": build_woodpecker_snag,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
