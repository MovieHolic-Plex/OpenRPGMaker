#!/usr/bin/env python3
"""BD_ECO micro-batch bd_eco_b37 generator (OPRN v5 + Derek Yu v3.1 craft)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b37/pieces"


def rmax(mc: MaterialCanvas, mat: str) -> int:
    return mc.ramp_len(mat) - 1


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/blossom/needle cluster (zero 1px confetti)."""
    tone = max(0, min(rmax(mc, mat), t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "red_cedar",
    lit_bias: int = 0,
    dark_right: bool = True,
    max_cap: int | None = None,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk/bough/root segment."""
    hi = min(rmax(mc, mat), max_cap) if max_cap is not None else rmax(mc, mat)
    top_lit, mid_lit, mid_shd = max(2, hi - 1), max(1, hi - 2), max(1, hi - 3)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx, ny = (px - cx) / max(1.0, rad), (py - cy) / max(0.8, rad * 0.72)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.28:
                        tone = top_lit + lit_bias
                    elif rel < 0.60:
                        tone = (top_lit if plate == 0 and rel < 0.44 else mid_lit) + lit_bias
                    elif rel < 0.84:
                        tone = mid_shd + min(0, lit_bias)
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
    mat: str,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
) -> None:
    """Sculpt a jagged stepped 3/4 Keyaki/blossom/leaf lobe from overlapping tuft blocks."""
    hi = rmax(mc, mat)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 3),
        (-2, 0, rx * 2 - 4, ry * 2 - 1),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx, ry - 1),
        (-rx + 2, -1, 5, max(3, ry - 1)),
        (rx - 2, 1, 5, max(3, ry - 1)),
        (-1, -ry + 2, max(4, rx), 4),
        (1, ry - 2, max(4, rx), 4),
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
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    lobe_pts.add((px, py))
    if not lobe_pts:
        return

    if crevice_top:
        for px, py in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] == mat:
                    mc.P(px, py - 1, mat, max(1, g[1] - (1 if g[1] >= hi - 1 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] == mat:
                    mc.P(px - 1, py, mat, max(1, g[1] - 1))

    for px, py in lobe_pts:
        nx = ((px // 3) * 3 + 1 - cx) / max(1.0, float(rx))
        ny = ((py // 2) * 2 + 1 - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 2)) % 3
        score = -0.56 * nx - 0.82 * ny + (jag - 1) * 0.16
        if score > 0.54:
            t = hi if sun_crown else hi - 1
        elif score > 0.16:
            t = hi - 1
        elif score > -0.22:
            t = max(2, hi - 2)
        elif score > -0.58:
            t = max(1, hi - 3)
        else:
            t = 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 17, scale=3, amt=0.25)
        tone = max(1, min(hi, ct))
        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.30) or (is_rt and nx > 0.38 and ny > -0.05):
            tone = 0 if (ny > 0.62 or (nx > 0.62 and ny > 0.24)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        mc.P(px, py, mat, tone)

    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, min(hi, hi + tone_shift)),
        (-1, -ry // 2, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 + 1, 0, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (2, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-1, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 1, 2, 4, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)
            if 2 <= tt <= hi - 1 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)


def sculpt_pine_pad(
    mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int, sun_crown: bool = True, tone_shift: int = 0
) -> None:
    """Sculpt a layered horizontal 3/4 Korean red-pine needle bough pad (serrated needle tufts, NOT cones)."""
    mat = "pine_teal"
    hi = rmax(mc, mat)
    sub_tufts = [
        (-rx + 3, 1, 6, max(3, ry)),
        (-rx // 2, -1, 7, ry + 1),
        (0, -ry // 2 + 1, 8, ry + 1),
        (rx // 2, 0, 7, ry + 1),
        (rx - 3, 1, 6, max(3, ry)),
        (-rx // 3, 1, rx + 2, ry),
        (rx // 4, 2, rx, max(3, ry - 1)),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, tw, th) in enumerate(sub_tufts):
        jx = ((seed + idx * 3) % 3) - 1
        bx, by = cx + ox + jx - tw // 2, cy + oy - th // 2
        for dy in range(th):
            for dx in range(tw):
                if (dy == 0 or dy == th - 1) and (dx == 0 or dx == tw - 1):
                    continue
                if dy == 0 and (dx + idx + seed) % 3 == 1:
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    pts.add((px, py))

    for px, py in pts:
        nx, ny = (px - cx) / max(1.0, float(rx)), (py - cy) / max(1.0, float(ry))
        needle = (((px + seed) // 2) + (py // 2)) % 3
        score = -0.48 * nx - 0.88 * ny + (needle - 1) * 0.15
        t = (hi - 1 if sun_crown else hi - 2) if score > 0.48 else (hi - 2 if score > 0.14 else (hi - 3 if score > -0.22 else (2 if score > -0.55 else 1)))
        tone = max(1, min(hi, t + tone_shift))
        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if is_bot or (is_rt and nx > 0.35 and ny > -0.05):
            tone = 0 if (is_bot and ny > 0.22) or (nx > 0.60 and ny > 0.12) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.15:
            tone = max(tone, (hi - 1) if sun_crown else hi - 2)
        mc.P(px, py, mat, tone)

    paint_tuft(mc, cx - rx // 3, cy - ry // 2 + 1, 4, 2, mat, min(hi, (hi if sun_crown else hi - 2) + tone_shift), shape=seed)
    paint_tuft(mc, cx + 1, cy - ry // 2 + 1, 5, 2, mat, min(hi, (hi - 1 if sun_crown else hi - 2) + tone_shift), shape=seed + 1)
    paint_tuft(mc, cx - rx // 2 - 1, cy, 4, 2, mat, max(2, hi - 3 + tone_shift), shape=seed + 2)


def draw_wisteria_raceme(
    mc: MaterialCanvas,
    x_top: int,
    y_top: int,
    width: int,
    length: int,
    *,
    sway: float,
    top_tone: int,
    bot_tone: int,
    seed: int,
    crevice_left: bool = False,
    dark_right: bool = False,
) -> None:
    """Sculpt a pendulous 3-6px tapered wisteria flower raceme cluster (chunky 2-3px floret tiers)."""
    mat = "wisteria_violet"
    hi = rmax(mc, mat)
    for dy in range(length):
        v = dy / max(1.0, float(length - 1))
        shift_x = int(round(sway * (v ** 1.3)))
        cur_w = 2 if dy > length - 4 else (max(3, width - 2) if dy > length * 0.62 else (max(3, width - 1) if dy > length * 0.32 else width))
        x0, py = x_top + shift_x + (width - cur_w) // 2, y_top + dy
        if not (1 <= py < mc.h - 2):
            continue
        tier = (dy // 3 + seed) % 3
        grad = round(top_tone + (bot_tone - top_tone) * v)
        for dx in range(cur_w):
            px = x0 + dx
            if not (1 <= px < mc.w - 1):
                continue
            tone = grad + (1 if (tier == 0 and dx < cur_w - 1 and v < 0.78) else (-1 if tier == 2 and dx > 0 else 0))
            if dx == 0 and crevice_left and dy > 2:
                tone = min(tone, max(1, grad - 1))
            elif dx == 0 and top_tone >= 5 and v < 0.55:
                tone = min(hi, tone + 1)
            if dx == cur_w - 1 and (dark_right or cur_w >= 4):
                tone = max(0 if (dark_right and v > 0.42) else 1, tone - 1)
            mc.P(px, py, mat, max(0, min(hi, tone)))


def sculpt_mossy_boulder(mc: MaterialCanvas, x0: int, y0: int, w: int, h: int) -> None:
    """Sculpt a true 3/4 boulder (40% flat beveled top plane + shaded front rock faces + moss cap)."""
    top_h = max(4, int(round(h * 0.42)))
    for dy in range(h):
        for dx in range(w):
            if (dy == 0 and (dx < 3 or dx >= w - 3)) or (dy == 1 and (dx < 2 or dx >= w - 2)):
                continue
            if (dy == h - 1 and (dx < 2 or dx >= w - 2)) or ((dx in (0, w - 1)) and (dy < 3 or dy >= h - 2)):
                continue
            if dy < top_h:
                tone = 4 if (dx < w * 0.62 and dy < top_h - 1) or (dy == top_h - 1 and dx < w - 3) else 3
            else:
                tone = (2 if dy < h - 2 else 1) if dx < w * 0.52 else (1 if dx < w * 0.80 else 0)
            mc.P(x0 + dx, y0 + dy, "slate_stone", tone)
    mc.R(x0 + w // 2, y0 + top_h + 1, 2, max(2, h - top_h - 3), "slate_stone", 0)
    paint_tuft(mc, x0 + 5, y0 + 2, 6, 3, "moss_olive", 4, shape=1)
    paint_tuft(mc, x0 + 9, y0 + 3, 6, 3, "moss_olive", 3, shape=2)
    paint_tuft(mc, x0 + 4, y0 + 4, 4, 2, "moss_olive", 2, shape=0)


def scatter_petal_clusters(mc: MaterialCanvas, clusters: list[tuple[int, int, int, str, int]]) -> None:
    for x, y, w, mat, tone in clusters:
        mc.R(x, y, max(2, w), 1, mat, tone)
        if w >= 3:
            mc.R(x + 1, y + 1, w - 1, 1, mat, max(1, tone - 1))


def polish_canvas(mc: MaterialCanvas, max_pinhole_y: int) -> None:
    """Close enclosed 1px pinholes and eliminate accidental 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(max_pinhole_y, mc.h - 1)):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                    if len(nbs) >= 3:
                        b = max(set(nbs), key=nbs.count)
                        fills.append((x, y, b[0], b[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if cur not in nbs and len(nbs) >= 3:
                    b = max(set(nbs), key=nbs.count)
                    updates.append((x, y, b[0], b[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_cherry_wild(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 (3x4) 3/4 wild mountain sakura tree with layered blossom shelves & fallen petals."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_canopy_lobe(mc, 27, 22, 10, 7, mat="cherry_pink", seed=7, tone_shift=-1, sun_crown=False)
    draw_limb(mc, [(25, 53, 2.5), (30, 57, 2.0), (34, 58, 1.5)], mat="red_cedar", lit_bias=-1, max_cap=5)
    draw_limb(mc, [(23, 58, 4.3), (24, 50, 3.8), (23, 42, 3.5), (23, 34, 3.1)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(21, 54, 2.8), (16, 58, 2.1), (13, 59, 1.5)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(24, 55, 2.4), (25, 59, 1.8)], mat="red_cedar", lit_bias=-1, max_cap=5)
    draw_limb(mc, [(22, 36, 2.6), (15, 29, 2.1), (11, 25, 1.7)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(23, 33, 2.5), (23, 24, 2.0)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(25, 35, 2.5), (32, 29, 2.1), (37, 25, 1.7)], mat="red_cedar", lit_bias=-1, max_cap=5)
    mc.R(21, 48, 3, 1, "red_cedar", 5)
    mc.R(21, 42, 3, 1, "red_cedar", 5)
    mc.R(22, 38, 2, 1, "red_cedar", 4)
    paint_tuft(mc, 18, 57, 5, 2, "moss_olive", 3, shape=1)
    paint_tuft(mc, 28, 58, 4, 2, "moss_olive", 2, shape=2)

    for cx, cy, rx, ry, sd, ts, sun in (
        (35, 25, 9, 6, 13, -1, False),
        (13, 25, 9, 6, 19, 0, True),
        (33, 16, 10, 6, 29, 0, False),
        (23, 10, 11, 6, 37, 0, True),
        (14, 16, 10, 6, 43, 0, True),
        (24, 19, 10, 6, 53, 0, True),
        (22, 27, 8, 5, 61, -1, False),
    ):
        sculpt_canopy_lobe(mc, cx, cy, rx, ry, mat="cherry_pink", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    paint_tuft(mc, 17, 29, 5, 3, "lush_green", 3, shape=2)
    paint_tuft(mc, 16, 28, 4, 2, "lush_green", 4, shape=1)
    paint_tuft(mc, 31, 22, 5, 3, "lush_green", 2, shape=3)
    for tx, ty, tw, th in ((19, 6, 5, 3), (24, 6, 5, 3), (10, 13, 5, 3), (15, 13, 5, 3), (8, 22, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "cherry_pink", 5, shape=tx + ty)

    polish_canvas(mc, 54)
    mc.foot_shadow(13, 59, 22, h=2, mat="oak_foliage", t=0)
    scatter_petal_clusters(
        mc,
        [(7, 57, 3, "cherry_pink", 4), (11, 61, 4, "cherry_pink", 5), (28, 61, 3, "cherry_pink", 4), (36, 59, 4, "cherry_pink", 4)],
    )
    return mc


def build_cherry_leaning(ramps: PaletteRamps) -> MaterialCanvas:
    """64x48 (4x3) 3/4 leaning streamside sakura arching over a mossy boulder with pink-cream clusters."""
    mc = MaterialCanvas(64, 48, ramps)
    sculpt_canopy_lobe(mc, 34, 19, 10, 6, mat="cherry_pink", seed=11, tone_shift=-1, sun_crown=False)
    draw_limb(mc, [(13, 38, 2.5), (9, 41, 1.9), (6, 42, 1.4)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(15, 41, 4.1), (18, 34, 3.7), (24, 27, 3.3), (33, 22, 2.8), (43, 22, 2.3)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(23, 27, 2.5), (20, 19, 2.0)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(33, 22, 2.3), (39, 15, 1.9)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(42, 22, 2.1), (50, 25, 1.7)], mat="red_cedar", lit_bias=-1, max_cap=5)

    sculpt_mossy_boulder(mc, 17, 32, 16, 11)
    draw_limb(mc, [(15, 39, 2.6), (17, 43, 2.0)], mat="red_cedar", max_cap=5)
    mc.R(19, 30, 3, 1, "red_cedar", 5)

    for cx, cy, rx, ry, sd, ts, sun in (
        (22, 12, 11, 6, 21, 0, True),
        (13, 18, 8, 6, 27, 0, True),
        (36, 11, 11, 6, 33, 0, True),
        (47, 17, 10, 6, 39, 0, True),
        (52, 23, 8, 5, 45, -1, False),
        (30, 17, 9, 5, 51, 0, True),
    ):
        sculpt_canopy_lobe(mc, cx, cy, rx, ry, mat="cherry_pink", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    # Organic tapered cascading sakura blossom clusters draping over the stream side
    for cx0, cy0, cw, clen, top_t in ((38, 22, 5, 9, 5), (43, 22, 5, 12, 4), (48, 24, 5, 11, 4), (53, 25, 4, 9, 3)):
        for step in range(0, clen, 2):
            w_cur = cw if step < 4 else (max(3, cw - 1) if step < clen - 2 else 2)
            jx = -1 if step == 4 and cx0 % 2 == 0 else (1 if step >= 6 and cx0 % 2 == 1 else 0)
            paint_tuft(mc, cx0 + jx, cy0 + step, w_cur, 3, "cherry_pink", max(1, top_t - (step * 3) // clen), shape=cx0 + step)

    for tx, ty, tw, th in ((18, 7, 5, 2), (23, 8, 4, 2), (33, 6, 5, 2), (44, 12, 5, 2), (9, 14, 4, 2)):
        paint_tuft(mc, tx, ty, tw, th, "birch_cream", 6, shape=tx)
    for tx, ty in ((38, 21), (43, 21), (27, 13)):
        paint_tuft(mc, tx, ty, 4, 2, "birch_cream", 5, shape=ty)
    paint_tuft(mc, 26, 21, 5, 2, "lush_green", 4, shape=1)
    paint_tuft(mc, 45, 20, 4, 2, "lush_green", 3, shape=2)

    polish_canvas(mc, 38)
    mc.foot_shadow(8, 42, 26, h=2, mat="oak_foliage", t=0)
    scatter_petal_clusters(mc, [(35, 42, 4, "cherry_pink", 5), (41, 44, 3, "birch_cream", 5), (47, 41, 4, "cherry_pink", 4)])
    return mc


def build_wisteria_drape(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 (4x4) twisted 3/4 ancient woodland tree with hanging violet wisteria curtains below green tufts."""
    mc = MaterialCanvas(64, 64, ramps)
    for x0, y0, w, ln, sw, tt, bt, sd in (
        (14, 22, 5, 22, -0.6, 3, 1, 1),
        (20, 23, 5, 24, -0.3, 2, 0, 2),
        (36, 23, 5, 24, 0.3, 2, 0, 3),
        (42, 22, 5, 23, 0.7, 2, 0, 4),
        (48, 23, 4, 20, 0.9, 1, 0, 5),
    ):
        draw_wisteria_raceme(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, dark_right=True)

    draw_limb(mc, [(34, 53, 3.0), (40, 57, 2.3), (45, 58, 1.6)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(30, 58, 5.2), (32, 50, 4.6), (29, 42, 4.3), (32, 34, 4.0), (30, 25, 3.5)], mat="oak_bark")
    draw_limb(mc, [(28, 54, 3.3), (22, 58, 2.5), (17, 59, 1.7)], mat="oak_bark")
    draw_limb(mc, [(31, 55, 2.7), (33, 59, 2.0)], mat="oak_bark", lit_bias=-1)
    draw_limb(mc, [(25, 56, 1.8), (33, 48, 1.9), (27, 40, 1.8), (34, 32, 1.8), (28, 25, 1.7)], mat="red_cedar", max_cap=5)
    draw_limb(mc, [(29, 29, 2.9), (20, 23, 2.4), (11, 22, 1.9)], mat="oak_bark")
    draw_limb(mc, [(32, 29, 2.9), (42, 23, 2.4), (52, 22, 1.9)], mat="oak_bark", lit_bias=-1)
    paint_tuft(mc, 23, 57, 6, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 26, 58, 5, 2, "moss_olive", 3, shape=2)

    for cx, cy, rx, ry, sd, ts, sun in (
        (44, 15, 11, 6, 13, -1, False),
        (31, 11, 13, 6, 19, 0, True),
        (19, 14, 11, 6, 29, 0, True),
        (31, 17, 11, 5, 33, 0, True),
        (11, 18, 8, 5, 37, 0, True),
        (52, 18, 8, 5, 41, -1, False),
    ):
        sculpt_canopy_lobe(mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=(sd != 13), sun_crown=sun)

    for x0, y0, w, ln, sw, tt, bt, sd, cl, dr in (
        (6, 21, 5, 21, -0.8, 6, 3, 11, False, False),
        (11, 18, 6, 29, -0.6, 6, 3, 13, True, False),
        (17, 19, 5, 26, -0.3, 5, 2, 15, True, False),
        (22, 18, 5, 21, -0.2, 5, 2, 17, True, True),
        (27, 17, 5, 16, 0.0, 5, 3, 19, False, False),
        (32, 18, 5, 17, 0.2, 4, 2, 21, True, True),
        (37, 19, 5, 23, 0.4, 4, 2, 23, True, True),
        (42, 18, 6, 29, 0.6, 4, 1, 25, True, True),
        (48, 20, 5, 25, 0.8, 3, 1, 27, True, True),
        (53, 21, 5, 20, 1.0, 3, 1, 29, True, True),
    ):
        draw_wisteria_raceme(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, crevice_left=cl, dark_right=dr)

    # Leafy overhang tufts overlapping the top collar of the wisteria curtains (no straight horizontal seam!)
    for tx, ty, tw, th, tt in (
        (10, 19, 5, 3, 4),
        (18, 18, 6, 3, 4),
        (26, 17, 6, 3, 3),
        (35, 18, 6, 3, 3),
        (45, 18, 6, 3, 2),
        (53, 20, 5, 2, 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", tt, shape=tx + ty)

    for tx, ty, tw, th in ((24, 7, 6, 3), (31, 7, 5, 3), (15, 10, 5, 3), (9, 15, 5, 2)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx)
    for tx, ty in ((8, 22), (13, 21), (20, 21), (28, 20)):
        paint_tuft(mc, tx, ty, 3, 2, "wisteria_violet", 6, shape=tx + ty)

    polish_canvas(mc, 52)
    mc.foot_shadow(16, 59, 29, h=2, mat="oak_foliage", t=0)
    scatter_petal_clusters(mc, [(11, 58, 3, "wisteria_violet", 5), (38, 60, 4, "wisteria_violet", 5), (46, 59, 3, "wisteria_violet", 4)])
    return mc


def build_redpine_tall(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 (3x4) majestic 3/4 Korean red-bark pine (Geumgang-song) with terracotta upper trunk & teal pads."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_pine_pad(mc, 29, 21, 10, 4, seed=7, sun_crown=False, tone_shift=-1)
    sculpt_mossy_boulder(mc, 13, 51, 12, 9)
    draw_limb(mc, [(26, 54, 2.7), (32, 58, 2.1), (36, 59, 1.5)], mat="red_cedar", lit_bias=-1, max_cap=3)
    draw_limb(mc, [(21, 55, 2.6), (17, 59, 2.0)], mat="red_cedar", max_cap=4)
    draw_limb(mc, [(24, 58, 4.3), (25, 51, 3.8), (24, 44, 3.4)], mat="red_cedar", max_cap=4)

    draw_limb(mc, [(24, 45, 3.3), (22, 37, 3.0), (25, 29, 2.7), (24, 21, 2.4), (23, 14, 2.0)], mat="terracotta")
    draw_limb(mc, [(22, 36, 2.2), (14, 33, 1.8), (9, 33, 1.5)], mat="terracotta")
    draw_limb(mc, [(25, 29, 2.2), (34, 27, 1.8), (39, 27, 1.5)], mat="terracotta", lit_bias=-1)
    draw_limb(mc, [(24, 21, 2.0), (15, 19, 1.6)], mat="terracotta")
    draw_limb(mc, [(24, 18, 1.9), (32, 16, 1.6)], mat="terracotta", lit_bias=-1)
    mc.R(20, 35, 2, 6, "terracotta", 5)
    mc.R(22, 25, 2, 6, "terracotta", 5)
    mc.R(22, 18, 2, 4, "maple_crimson", 5)

    sculpt_pine_pad(mc, 11, 32, 9, 4, seed=13, sun_crown=True)
    sculpt_pine_pad(mc, 36, 26, 10, 4, seed=21, sun_crown=False)
    sculpt_pine_pad(mc, 13, 18, 10, 4, seed=29, sun_crown=True)
    sculpt_pine_pad(mc, 34, 15, 10, 4, seed=37, sun_crown=False)
    sculpt_pine_pad(mc, 23, 9, 13, 5, seed=45, sun_crown=True)

    polish_canvas(mc, 54)
    mc.foot_shadow(13, 59, 24, h=2, mat="pine_teal", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-tree-cherry-wild": build_cherry_wild,
        "bd-eco-tree-cherry-leaning": build_cherry_leaning,
        "bd-eco-tree-wisteria-drape": build_wisteria_drape,
        "bd-eco-tree-redpine-tall": build_redpine_tall,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
