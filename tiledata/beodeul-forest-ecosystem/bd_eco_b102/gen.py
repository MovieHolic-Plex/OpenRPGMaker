#!/usr/bin/env python3
"""Beodeul Great Forest variant micro-batch bd_eco_b102 generator (OPRN v5 + Derek Yu v3.1).

Generates 6 sibling individual variant sprites (-v2 & -v3):
  - bd-eco-tree-redpine-tall-v2, bd-eco-tree-redpine-tall-v3  (48x64, 3x4)
  - bd-eco-tree-fir-deep-v2,     bd-eco-tree-fir-deep-v3      (48x80, 3x5)
  - bd-eco-tree-cedar-mossy-v2,  bd-eco-tree-cedar-mossy-v3   (48x80, 3x5)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b102/pieces"


def rmax(mc: MaterialCanvas, mat: str) -> int:
    return mc.ramp_len(mat) - 1


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped organic needle/moss cluster (zero 1px noise, zero smooth circles)."""
    tone = max(0, min(rmax(mc, mat), t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 2:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if h >= 3 and dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def draw_cyl_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    lit_bias: int = 0,
    dark_right: bool = True,
    twist_period: int = 0,
    max_t: int | None = None,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, or root buttress."""
    n = mc.ramp_len(mat)
    hi = (n - 2) if max_t is None else min(n - 1, max_t)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.66)), int(math.ceil(cy + rad * 0.66))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.9, rad)
                    ny = (py - cy) / max(0.75, rad * 0.70)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.28:
                        tone = hi + lit_bias
                    elif rel < 0.60:
                        tone = (hi if (plate == 0 and rel < 0.45) else max(1, hi - 1)) + lit_bias
                    elif rel < 0.83:
                        tone = max(1, hi - 2 + min(0, lit_bias))
                    else:
                        tone = 0 if dark_right else 1
                    if twist_period > 0 and (((py + int(rel * 6)) // 2 + idx) % twist_period == 0) and 0.25 < rel < 0.80:
                        tone = max(1, tone - 2)
                    mc.P(px, py, mat, max(0, min(n - 1, tone)))


def sculpt_mossy_boulder(mc: MaterialCanvas, x0: int, y0: int, w: int, h: int, *, seed: int = 1) -> None:
    """Sculpt a 3/4 granite root stone (beveled sunlit top plane + fractured shaded front + moss cap)."""
    top_h = max(3, int(round(h * 0.42)))
    for dy in range(h):
        for dx in range(w):
            if (dy == 0 and (dx < 2 or dx >= w - 2)) or (dy == 1 and (dx < 1 or dx >= w - 1)):
                continue
            if (dy == h - 1 and (dx < 2 or dx >= w - 2)) or (dx in (0, w - 1) and (dy < 2 or dy >= h - 1)):
                continue
            if dy < top_h:
                tone = 4 if (dx < w * 0.62 and dy < top_h - 1) or (dy == top_h - 1 and dx < w - 3) else 3
            else:
                tone = (2 if dy < h - 2 else 1) if dx < w * 0.50 else (1 if dx < w * 0.78 else 0)
            mc.P(x0 + dx, y0 + dy, "slate_stone", tone)
    mc.R(x0 + w // 2, y0 + top_h + 1, 2, max(2, h - top_h - 2), "slate_stone", 0)
    paint_tuft(mc, x0 + max(3, w // 3), y0 + 2, min(6, max(4, w // 2)), 3, "moss_olive", 4, shape=seed)
    paint_tuft(mc, x0 + max(4, (w * 2) // 3), y0 + 3, min(5, max(4, w // 2 - 1)), 2, "moss_olive", 3, shape=seed + 1)


def sculpt_pine_pad(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    sun_crown: bool = True,
    tone_shift: int = 0,
) -> None:
    """Sculpt a layered horizontal 3/4 Korean red-pine needle bough pad (serrated needle tufts, zero cones)."""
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
        if score > 0.48:
            t = hi - 1 if sun_crown else hi - 2
        elif score > 0.14:
            t = hi - 2
        elif score > -0.22:
            t = hi - 3
        elif score > -0.55:
            t = 2
        else:
            t = 1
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


def sculpt_conifer_bough(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    mat: str,
    *,
    droop: int = 2,
    arch_top: int = 2,
    notches: int = 5,
    seed: int = 0,
    tone_bias: int = 0,
    sun_top: bool = True,
    max_cap: int | None = None,
    shadow_mat: str | None = None,
) -> None:
    """Sculpt an arched/stepped 3/4 conifer bough plate with jagged 2-5px serrated needle tufts."""
    n = mc.ramp_len(mat)
    hi_cap = (n - 1) if max_cap is None else min(n - 1, max_cap)
    sh_n = mc.ramp_len(shadow_mat) if shadow_mat else n
    pts: set[tuple[int, int]] = set()

    fc = max(3, notches)
    for k in range(fc):
        u = (k / max(1, fc - 1)) * 2.0 - 1.0
        drop_y = int(round(droop * (1.0 - 0.55 * u * u) - arch_top * (u * u) * 0.35))
        jag_y = ((seed + k * 5) % 3) - 1
        fx = int(round(cx + u * (rx - 2.5)))
        fy = cy + drop_y + jag_y
        fw = max(4, int(round((rx * 2.15) / fc)) + 2)
        fh = max(4, ry + 2 + (1 if abs(u) < 0.5 else 0))
        bx, by = fx - fw // 2, fy - fh // 2
        for dy in range(fh):
            for dx in range(fw):
                if (dy == 0 or dy == fh - 1) and (dx == 0 or dx == fw - 1):
                    continue
                if (dy == 0 or dy == fh - 1) and fw >= 6 and (dx == 1 or dx == fw - 2) and (k + dy + seed) % 2 == 0:
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    pts.add((px, py))

    crest_blocks = [
        (0, -arch_top, max(5, rx), max(3, ry)),
        (-rx // 3, -arch_top + 1, max(5, rx - 1), max(3, ry)),
        (rx // 3, -arch_top + 1, max(5, rx - 2), max(3, ry)),
        (-1, -arch_top - 1, max(4, rx // 2 + 1), 3),
    ]
    for idx, (ox, oy, bw, bh) in enumerate(crest_blocks):
        jx = ((seed + idx * 3) % 3) - 1
        bx, by = cx + ox + jx - bw // 2, cy + oy - bh // 2
        for dy in range(bh):
            for dx in range(bw):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    pts.add((px, py))

    if not pts:
        return

    for (px, py) in pts:
        for sy in (py + 1, py + 2):
            if (px, sy) not in pts and mc.on(px, sy):
                g = mc.get(px, sy)
                if g and g[0] in (mat, shadow_mat, "pine_teal", "oak_foliage", "lush_green", "glow_cyan"):
                    mc.P(px, sy, g[0], max(0, g[1] - (2 if sy == py + 1 else 1)))

    span_y = max(2.0, float(ry + droop + arch_top))
    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / span_y
        jag = (((px + seed) // 3) * 2 + (py // 2)) % 3
        score = -0.55 * nx - 0.82 * ny + (jag - 1) * 0.16
        if score > 0.48:
            bt = hi_cap if sun_top else max(1, hi_cap - 1)
        elif score > 0.12:
            bt = max(1, hi_cap - 1)
        elif score > -0.22:
            bt = max(1, hi_cap - 2)
        elif score > -0.54:
            bt = max(1, hi_cap - 3)
        else:
            bt = max(0, hi_cap - 4)
        _, ct = tex_cluster(px, py, mat, bt + tone_bias, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(hi_cap, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if (is_bot and ny > 0.18) or (is_rt and nx > 0.40 and ny > -0.05):
            tone = 0 if (ny > 0.52 or (nx > 0.62 and ny > 0.18)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.28 and ny <= 0.16:
            tone = max(tone, (hi_cap - 1) if sun_top else max(2, hi_cap - 2))

        if shadow_mat and tone <= 2 and ((px // 3 + py // 2 + seed) % 2 == 0):
            mc.P(px, py, shadow_mat, max(0, min(sh_n - 1, tone)))
        else:
            mc.P(px, py, mat, tone)

    tufts = [
        (-rx // 3, -arch_top, 5, 2, hi_cap if sun_top else max(2, hi_cap - 1)),
        (0, -arch_top + 1, 6, 2, max(2, hi_cap - (0 if sun_top else 1))),
        (-rx // 2 + 2, 0, 5, 2, max(2, hi_cap - 1)),
        (rx // 3, 1, 5, 2, max(1, hi_cap - 2)),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in pts:
            paint_tuft(mc, tx, ty, tw, th, mat, min(hi_cap, max(1, tt + tone_bias)), shape=seed + idx)


def finalize_clean(mc: MaterialCanvas, max_y: int) -> None:
    """Close accidental 1px interior pinholes and eliminate isolated 1px speckles."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, max_y)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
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
                if len(nbs) >= 3 and cur not in nbs:
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def save_with_base_cell_mask(mc: MaterialCanvas, base_rel: str, out_path: Path) -> None:
    """Enforce `fitsWhereBaseFits` 16x16 cell-mask rule against basePng before saving."""
    base_im = Image.open(ECO_ROOT / base_rel).convert("RGBA")
    if (mc.w, mc.h) != base_im.size:
        raise ValueError(f"Size mismatch vs {base_rel}: got {mc.w}x{mc.h}, expected {base_im.size}")

    cw, ch = mc.w // 16, mc.h // 16
    base_occ: list[list[bool]] = []
    for ry in range(ch):
        row_occ: list[bool] = []
        for rx in range(cw):
            cell_a = base_im.crop((rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)).getchannel("A")
            _, max_a = cell_a.getextrema()
            if max_a == 0:
                mc.R(rx * 16, ry * 16, 16, 16, None)
                row_occ.append(False)
            else:
                row_occ.append(True)
        base_occ.append(row_occ)

    mc.save(out_path)

    # Verify saved PNG matches base cell occupancy 100%
    out_im = Image.open(out_path).convert("RGBA")
    for ry in range(ch):
        for rx in range(cw):
            cell_a = out_im.crop((rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)).getchannel("A")
            _, max_a = cell_a.getextrema()
            if not base_occ[ry][rx] and max_a != 0:
                raise RuntimeError(f"{out_path.name}: cell ({rx},{ry}) must be empty to match {base_rel}")
            if base_occ[ry][rx] and max_a == 0:
                raise RuntimeError(f"{out_path.name}: cell ({rx},{ry}) became empty but is occupied in {base_rel}")


# ═══════════════════════════════════════════════════════════════════════════
# 1. bd-eco-tree-redpine-tall (-v2 & -v3, 48x64, empty cell (2,2) preserved)
# ═══════════════════════════════════════════════════════════════════════════


def build_redpine_tall_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: opposite S-lean & twin-forked upper crown, mossy boulder shifted to right root."""
    mc = MaterialCanvas(48, 64, ramps)
    # Shaded rear interior needle shelf behind forked upper trunk
    sculpt_pine_pad(mc, 21, 18, 9, 4, seed=11, sun_crown=False, tone_shift=-1)

    # Mossy granite boulder shifted to lower-right root zone (cell (2,3), x=27..39, y=50..59)
    sculpt_mossy_boulder(mc, 27, 50, 12, 9, seed=3)

    # Dark red_cedar lower trunk & flared roots (opposite lean from v1)
    draw_cyl_limb(mc, [(23, 54, 2.5), (30, 58, 2.0), (35, 59, 1.5)], "red_cedar", lit_bias=-1, max_t=4)
    draw_cyl_limb(mc, [(19, 54, 2.7), (14, 58, 2.1), (10, 59, 1.5)], "red_cedar", max_t=5)
    draw_cyl_limb(mc, [(21, 58, 4.3), (20, 51, 3.8), (22, 44, 3.4)], "red_cedar", max_t=5)
    paint_tuft(mc, 15, 57, 5, 2, "moss_olive", 4, shape=1)

    # Terracotta S-curved upper trunk bowing right -> left -> forking into left & right leaders
    draw_cyl_limb(
        mc,
        [(22, 45, 3.3), (24, 38, 3.0), (20, 30, 2.7), (23, 22, 2.4), (19, 13, 2.0)],
        "terracotta",
        max_t=5,
    )
    draw_cyl_limb(mc, [(21, 36, 2.2), (14, 35, 1.8), (10, 36, 1.5)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(23, 24, 2.1), (32, 24, 1.8), (38, 24, 1.5)], "terracotta", lit_bias=-1, max_t=5)
    draw_cyl_limb(mc, [(20, 26, 2.0), (13, 21, 1.6)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(23, 21, 2.1), (30, 15, 1.8), (35, 13, 1.5)], "terracotta", lit_bias=-1, max_t=5)

    # Sunlit warm terracotta/crimson bark plates on top-left trunk flank
    mc.R(21, 36, 2, 5, "terracotta", 5)
    mc.R(18, 27, 2, 5, "terracotta", 5)
    mc.R(18, 16, 2, 4, "maple_crimson", 5)

    # Horizontal serrated needle pads (cell (2,2) x=32..47, y=32..47 stays 100% clear naturally!)
    sculpt_pine_pad(mc, 12, 36, 9, 4, seed=17, sun_crown=True)
    sculpt_pine_pad(mc, 36, 24, 10, 4, seed=23, sun_crown=False)
    sculpt_pine_pad(mc, 11, 20, 9, 4, seed=31, sun_crown=True)
    sculpt_pine_pad(mc, 34, 13, 11, 4, seed=39, sun_crown=True)
    sculpt_pine_pad(mc, 18, 8, 12, 5, seed=47, sun_crown=True)

    finalize_clean(mc, 54)
    mc.foot_shadow(10, 59, 29, h=2, mat="pine_teal", t=0)
    return mc


def build_redpine_tall_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: gnarled crooked bonsai-like S-trunk with low left sweep & high right-shifted umbrella peak."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_pine_pad(mc, 24, 16, 10, 4, seed=9, sun_crown=False, tone_shift=-1)

    # Low mossy root slab on left + smaller mossy cobble on right root (cell (2,3))
    sculpt_mossy_boulder(mc, 9, 52, 11, 8, seed=5)
    sculpt_mossy_boulder(mc, 30, 53, 9, 7, seed=8)

    # Stout red_cedar buttress base centered slightly right
    draw_cyl_limb(mc, [(27, 54, 2.6), (32, 58, 2.0), (36, 59, 1.5)], "red_cedar", lit_bias=-1, max_t=4)
    draw_cyl_limb(mc, [(22, 54, 2.7), (16, 58, 2.1), (12, 59, 1.5)], "red_cedar", max_t=5)
    draw_cyl_limb(mc, [(25, 58, 4.5), (25, 51, 3.9), (23, 44, 3.5)], "red_cedar", max_t=5)

    # Gnarled crooked terracotta trunk swinging left then sweeping up-right
    draw_cyl_limb(
        mc,
        [(23, 45, 3.4), (18, 38, 3.0), (19, 29, 2.7), (25, 21, 2.4), (28, 12, 2.0)],
        "terracotta",
        twist_period=5,
        max_t=5,
    )
    draw_cyl_limb(mc, [(18, 39, 2.2), (12, 40, 1.7)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(19, 28, 2.1), (12, 25, 1.7)], "terracotta", max_t=5)
    draw_cyl_limb(mc, [(25, 22, 2.2), (34, 21, 1.8), (39, 21, 1.5)], "terracotta", lit_bias=-1, max_t=5)
    draw_cyl_limb(mc, [(23, 21, 2.0), (16, 15, 1.6)], "terracotta", max_t=5)

    mc.R(16, 33, 2, 6, "terracotta", 5)
    mc.R(21, 22, 2, 5, "terracotta", 5)
    mc.R(25, 15, 2, 4, "maple_crimson", 5)

    # Multi-tiered umbrella pads (cell (2,2) stays 100% clear naturally!)
    sculpt_pine_pad(mc, 13, 40, 9, 4, seed=15, sun_crown=True)
    sculpt_pine_pad(mc, 11, 25, 9, 4, seed=25, sun_crown=True)
    sculpt_pine_pad(mc, 36, 21, 10, 4, seed=33, sun_crown=False)
    sculpt_pine_pad(mc, 15, 13, 10, 4, seed=41, sun_crown=True)
    sculpt_pine_pad(mc, 29, 8, 12, 5, seed=53, sun_crown=True)

    finalize_clean(mc, 54)
    mc.foot_shadow(10, 59, 28, h=2, mat="pine_teal", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 2. bd-eco-tree-fir-deep (-v2 & -v3, 48x80, all 15 cells occupied)
# ═══════════════════════════════════════════════════════════════════════════


def build_fir_deep_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: wind-leaning asymmetric alpine fir (apex shifted left, heavy drooping right boughs & root stone)."""
    mc = MaterialCanvas(48, 80, ramps)

    # Mossy mountain stone tucked under right root flare
    sculpt_mossy_boulder(mc, 28, 68, 11, 8, seed=7)

    # Curved root-flared oak_bark trunk leaning from x=25 at base toward x=20 at crown
    draw_cyl_limb(mc, [(27, 69, 2.8), (33, 74, 2.1), (37, 75, 1.5)], "oak_bark", lit_bias=-1)
    draw_cyl_limb(mc, [(22, 68, 3.1), (16, 74, 2.4), (11, 75, 1.6)], "oak_bark")
    draw_cyl_limb(mc, [(25, 75, 4.9), (25, 63, 4.2), (23, 42, 3.2), (21, 18, 2.0)], "oak_bark")
    draw_cyl_limb(mc, [(23, 70, 2.7), (20, 76, 2.1)], "oak_bark")
    paint_tuft(mc, 15, 74, 6, 2, "moss_olive", 4, shape=2)
    paint_tuft(mc, 22, 74, 5, 2, "moss_olive", 3, shape=1)

    # Asymmetric alternating left/right scalloped mountain-fir bough shelves (pine_teal + glow_cyan deep shadows)
    boughs = [
        # (cx, cy, rx, ry, drp, arch, nch, sd, bias, sun)
        (28, 61, 16, 5, 3, 2, 5, 13, -1, False),
        (17, 58, 14, 5, 3, 2, 5, 17, 0, True),
        (24, 62, 13, 4, 2, 2, 5, 19, 0, True),
        (29, 50, 15, 5, 3, 2, 5, 23, -1, True),
        (17, 48, 13, 5, 2, 2, 5, 29, 0, True),
        (27, 40, 14, 4, 2, 2, 5, 37, 0, True),
        (18, 37, 12, 4, 2, 2, 4, 41, 0, True),
        (26, 30, 13, 4, 2, 2, 4, 47, 0, True),
        (18, 27, 11, 4, 2, 2, 4, 53, 0, True),
        (25, 21, 11, 4, 2, 2, 4, 59, 0, True),
        (19, 17, 9, 4, 2, 2, 4, 67, 0, True),
        (23, 13, 11, 4, 1, 2, 4, 71, 0, True),
        (20, 9, 6, 3, 1, 2, 3, 79, 0, True),
    ]
    for cx, cy, rx, ry, drp, arch, nch, sd, bias, sun in boughs:
        sculpt_conifer_bough(
            mc,
            cx,
            cy,
            rx,
            ry,
            "pine_teal",
            droop=drp,
            arch_top=arch,
            notches=nch,
            seed=sd,
            tone_bias=bias,
            sun_top=sun,
            shadow_mat="glow_cyan",
        )

    # Left-leaning spire apex (y=3..8) & subtle trunk peek
    paint_tuft(mc, 20, 6, 5, 3, "pine_teal", 5, shape=2)
    paint_tuft(mc, 19, 4, 3, 2, "pine_teal", 6, shape=1)
    mc.R(21, 6, 2, 2, "glow_cyan", 1)
    mc.R(22, 53, 2, 2, "oak_bark", 2)
    mc.R(21, 33, 2, 2, "oak_bark", 1)

    finalize_clean(mc, max_y=75)
    mc.foot_shadow(11, 76, 28, h=2, mat="pine_teal", t=0)
    return mc


def build_fir_deep_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: ancient forked twin-spire subalpine fir with broad buttressed base & weathered snag stub."""
    mc = MaterialCanvas(48, 80, ramps)

    # Massive buttressed old-growth oak_bark base + weathered lower left deadwood branch stub
    draw_cyl_limb(mc, [(26, 68, 3.1), (33, 74, 2.4), (37, 75, 1.6)], "oak_bark", lit_bias=-1)
    draw_cyl_limb(mc, [(21, 68, 3.3), (15, 74, 2.5), (10, 75, 1.7)], "oak_bark")
    draw_cyl_limb(mc, [(23, 75, 5.2), (23, 62, 4.5), (24, 42, 3.6), (26, 18, 2.2)], "oak_bark")
    draw_cyl_limb(mc, [(22, 34, 2.4), (17, 22, 1.9), (16, 14, 1.5)], "oak_bark")
    draw_cyl_limb(mc, [(19, 65, 2.1), (13, 66, 1.5)], "oak_bark")
    draw_cyl_limb(mc, [(22, 70, 2.8), (19, 76, 2.1)], "oak_bark")
    draw_cyl_limb(mc, [(25, 70, 2.7), (28, 76, 2.0)], "oak_bark", lit_bias=-1)

    paint_tuft(mc, 14, 74, 6, 3, "moss_olive", 4, shape=3)
    paint_tuft(mc, 13, 73, 4, 2, "moss_olive", 5, shape=0)
    paint_tuft(mc, 31, 74, 6, 2, "moss_olive", 3, shape=2)

    # Dense multi-tiered bough masses splitting into secondary left spire (cx=16) & tall right main spire (cx=27)
    boughs = [
        (16, 60, 14, 5, 3, 2, 5, 15, 0, True),
        (31, 59, 14, 5, 3, 2, 5, 19, -1, False),
        (24, 61, 14, 5, 3, 2, 5, 23, 0, True),
        (16, 50, 13, 5, 3, 2, 5, 27, 0, True),
        (31, 49, 13, 5, 3, 2, 5, 31, -1, True),
        (23, 52, 12, 4, 2, 2, 4, 35, 0, True),
        (30, 39, 13, 4, 2, 2, 4, 39, -1, True),
        (16, 40, 12, 4, 2, 2, 4, 43, 0, True),
        (24, 42, 11, 4, 2, 2, 4, 47, 0, True),
        (29, 29, 12, 4, 2, 2, 4, 51, 0, True),
        (16, 30, 11, 4, 2, 2, 4, 55, 0, True),
        # Left secondary spire crown (reaches y=10..15 in cell (0,0))
        (16, 21, 9, 4, 2, 2, 4, 59, 0, True),
        (16, 15, 6, 3, 1, 2, 3, 63, 0, True),
        # Right primary taller spire crown (reaches y=4..15 in cells (1,0) & (2,0))
        (28, 20, 10, 4, 2, 2, 4, 67, 0, True),
        (28, 13, 8, 4, 2, 2, 4, 73, 0, True),
        (27, 8, 5, 3, 1, 2, 3, 77, 0, True),
    ]
    for cx, cy, rx, ry, drp, arch, nch, sd, bias, sun in boughs:
        sculpt_conifer_bough(
            mc,
            cx,
            cy,
            rx,
            ry,
            "pine_teal",
            droop=drp,
            arch_top=arch,
            notches=nch,
            seed=sd,
            tone_bias=bias,
            sun_top=sun,
            shadow_mat="glow_cyan",
        )

    # Distinct twin spire tips: shorter left sub-leader (x=15..17, y=10..12) + taller right leader (x=26..28, y=3..6)
    paint_tuft(mc, 16, 12, 4, 2, "pine_teal", 5, shape=1)
    paint_tuft(mc, 15, 10, 3, 2, "pine_teal", 6, shape=0)
    paint_tuft(mc, 27, 5, 5, 3, "pine_teal", 5, shape=2)
    paint_tuft(mc, 26, 3, 3, 2, "pine_teal", 6, shape=1)
    mc.R(28, 5, 2, 2, "glow_cyan", 1)
    mc.R(23, 46, 2, 2, "oak_bark", 2)

    finalize_clean(mc, max_y=75)
    mc.foot_shadow(10, 76, 28, h=2, mat="pine_teal", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 3. bd-eco-tree-cedar-mossy (-v2 & -v3, 48x80, all 15 cells occupied)
# ═══════════════════════════════════════════════════════════════════════════


def build_cedar_mossy_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: S-curved mossy red-bark cedar with alternating cantilevered emerald shelves & trunk windows."""
    mc = MaterialCanvas(48, 80, ramps)

    # S-curved reddish-bark cedar trunk & wide mossy root buttresses
    draw_cyl_limb(mc, [(25, 64, 3.1), (32, 72, 2.5), (37, 75, 1.7)], "red_cedar", lit_bias=-1)
    draw_cyl_limb(
        mc,
        [(22, 75, 5.2), (20, 60, 4.4), (24, 42, 3.6), (27, 24, 2.8), (26, 11, 2.2)],
        "red_cedar",
    )
    draw_cyl_limb(mc, [(19, 63, 3.4), (13, 72, 2.6), (9, 75, 1.8)], "red_cedar")
    draw_cyl_limb(mc, [(21, 67, 2.9), (18, 75, 2.2)], "red_cedar")
    draw_cyl_limb(mc, [(24, 67, 2.8), (28, 76, 2.1)], "red_cedar", lit_bias=-1)

    # Shifted mossy cushions climbing high up the left root & right buttress
    for mx, my, mw, mh, mmat, mt in (
        (12, 73, 6, 3, "moss_olive", 4),
        (11, 71, 5, 2, "moss_olive", 5),
        (18, 67, 5, 3, "lush_green", 4),
        (19, 62, 5, 3, "moss_olive", 4),
        (26, 72, 6, 3, "moss_olive", 3),
        (33, 74, 6, 2, "moss_olive", 3),
    ):
        paint_tuft(mc, mx, my, mw, mh, mmat, mt, shape=mx + my)

    # Alternating left/right cantilevered dark-emerald cedar shelves
    shelves = [
        (31, 58, 13, 4, "oak_foliage", 4, -1, False, 13),
        (15, 53, 12, 4, "oak_foliage", 5, 0, True, 17),
        (23, 56, 10, 4, "lush_green", 4, 0, True, 19),
        (32, 45, 12, 4, "oak_foliage", 4, -1, True, 23),
        (15, 41, 12, 4, "oak_foliage", 5, 0, True, 29),
        (24, 44, 9, 4, "lush_green", 4, 0, True, 31),
        (16, 29, 11, 4, "oak_foliage", 5, 0, True, 37),
        (32, 32, 11, 4, "oak_foliage", 4, -1, True, 41),
        (24, 33, 9, 4, "lush_green", 4, 0, True, 43),
        (30, 21, 11, 4, "oak_foliage", 4, -1, True, 47),
        (18, 20, 10, 4, "oak_foliage", 5, 0, True, 53),
        (24, 22, 8, 3, "lush_green", 4, 0, True, 57),
        (24, 13, 12, 4, "oak_foliage", 5, 0, True, 61),
        (26, 8, 8, 3, "oak_foliage", 5, 0, True, 67),
    ]
    for cx, cy, rx, ry, mat, cap, bias, sun, sd in shelves:
        sculpt_conifer_bough(
            mc,
            cx,
            cy,
            rx,
            ry,
            mat,
            droop=1,
            arch_top=2,
            notches=4,
            seed=sd,
            tone_bias=bias,
            max_cap=cap,
            sun_top=sun,
            shadow_mat="oak_foliage",
        )

    # Exposed S-curved reddish-bark cedar trunk glimpses between staggered tiers
    mc.R(21, 48, 2, 3, "red_cedar", 4)
    mc.R(23, 48, 2, 3, "red_cedar", 1)
    mc.R(24, 36, 2, 3, "red_cedar", 4)
    mc.R(26, 36, 2, 3, "red_cedar", 1)

    finalize_clean(mc, max_y=75)
    mc.foot_shadow(9, 76, 29, h=2, mat="oak_foliage", t=0)
    return mc


def build_cedar_mossy_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: ancient forked twin-trunk temple cedar with mossy root arch & irregular pagoda crown."""
    mc = MaterialCanvas(48, 80, ramps)

    # Massive buttressed red_cedar base splitting into twin ascending cedar trunks
    draw_cyl_limb(mc, [(27, 64, 3.3), (33, 72, 2.6), (38, 75, 1.8)], "red_cedar", lit_bias=-1)
    draw_cyl_limb(mc, [(20, 63, 3.5), (14, 72, 2.7), (9, 75, 1.8)], "red_cedar")
    draw_cyl_limb(mc, [(24, 75, 5.5), (24, 61, 4.8)], "red_cedar")
    draw_cyl_limb(mc, [(22, 62, 3.4), (19, 46, 3.0), (19, 24, 2.4), (20, 11, 1.9)], "red_cedar")
    draw_cyl_limb(mc, [(26, 62, 3.2), (29, 46, 2.8), (29, 25, 2.2), (28, 13, 1.8)], "red_cedar", lit_bias=-1)
    draw_cyl_limb(mc, [(22, 67, 2.9), (18, 75, 2.2)], "red_cedar")
    draw_cyl_limb(mc, [(26, 67, 2.8), (30, 76, 2.1)], "red_cedar", lit_bias=-1)

    # Rich mossy carpet across the wide root arch & lower fork saddle
    for mx, my, mw, mh, mmat, mt in (
        (13, 72, 6, 3, "moss_olive", 4),
        (12, 71, 4, 2, "moss_olive", 5),
        (23, 63, 6, 3, "lush_green", 4),
        (22, 62, 4, 2, "moss_olive", 5),
        (19, 71, 5, 3, "moss_olive", 4),
        (29, 72, 6, 3, "moss_olive", 3),
        (35, 74, 5, 2, "moss_olive", 2),
    ):
        paint_tuft(mc, mx, my, mw, mh, mmat, mt, shape=mx + my + 1)

    # Broad multi-tiered pagoda cedar shelves spanning twin trunks
    shelves = [
        (33, 56, 12, 4, "oak_foliage", 4, -1, False, 15),
        (14, 55, 12, 4, "oak_foliage", 5, 0, True, 19),
        (24, 58, 11, 4, "lush_green", 4, 0, True, 21),
        (14, 44, 12, 4, "oak_foliage", 5, 0, True, 25),
        (33, 45, 12, 4, "oak_foliage", 4, -1, True, 27),
        (24, 47, 10, 4, "lush_green", 4, 0, True, 31),
        (32, 34, 12, 4, "oak_foliage", 4, -1, True, 35),
        (15, 33, 12, 4, "oak_foliage", 5, 0, True, 39),
        (24, 36, 10, 4, "lush_green", 4, 0, True, 41),
        (16, 22, 10, 4, "oak_foliage", 5, 0, True, 45),
        (31, 23, 10, 4, "oak_foliage", 4, -1, True, 49),
        (24, 25, 9, 3, "lush_green", 4, 0, True, 51),
        (19, 13, 10, 4, "oak_foliage", 5, 0, True, 55),
        (29, 14, 10, 4, "oak_foliage", 4, -1, True, 59),
        (21, 8, 8, 3, "oak_foliage", 5, 0, True, 63),
    ]
    for cx, cy, rx, ry, mat, cap, bias, sun, sd in shelves:
        sculpt_conifer_bough(
            mc,
            cx,
            cy,
            rx,
            ry,
            mat,
            droop=1,
            arch_top=2,
            notches=4,
            seed=sd,
            tone_bias=bias,
            max_cap=cap,
            sun_top=sun,
            shadow_mat="oak_foliage",
        )

    # Twin-trunk red_cedar peek-throughs in shaded mid-canopy gaps
    mc.R(18, 50, 2, 2, "red_cedar", 4)
    mc.R(20, 50, 2, 2, "red_cedar", 1)
    mc.R(28, 50, 2, 2, "red_cedar", 3)
    mc.R(30, 50, 2, 2, "red_cedar", 0)
    mc.R(18, 39, 2, 2, "red_cedar", 4)
    mc.R(28, 39, 2, 2, "red_cedar", 2)

    finalize_clean(mc, max_y=75)
    mc.foot_shadow(9, 76, 30, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-tree-redpine-tall-v2", "bd_eco_b37/pieces/bd-eco-tree-redpine-tall.png", build_redpine_tall_v2),
        ("bd-eco-tree-redpine-tall-v3", "bd_eco_b37/pieces/bd-eco-tree-redpine-tall.png", build_redpine_tall_v3),
        ("bd-eco-tree-fir-deep-v2", "bd_eco_b38/pieces/bd-eco-tree-fir-deep.png", build_fir_deep_v2),
        ("bd-eco-tree-fir-deep-v3", "bd_eco_b38/pieces/bd-eco-tree-fir-deep.png", build_fir_deep_v3),
        ("bd-eco-tree-cedar-mossy-v2", "bd_eco_b38/pieces/bd-eco-tree-cedar-mossy.png", build_cedar_mossy_v2),
        ("bd-eco-tree-cedar-mossy-v3", "bd_eco_b38/pieces/bd-eco-tree-cedar-mossy.png", build_cedar_mossy_v3),
    ]
    for sprite_id, base_rel, builder in targets:
        out_path = OUT_DIR / f"{sprite_id}.png"
        mc = builder(ramps)
        save_with_base_cell_mask(mc, base_rel, out_path)
        print(f"Wrote {out_path} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
