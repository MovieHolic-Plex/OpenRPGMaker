#!/usr/bin/env python3
"""BD_ECO variant micro-batch bd_eco_b100 generator (OPRN v5 + Derek Yu v3.1 craft).

Generates distinct sibling individual variants (-v2 & -v3) for:
  - bd-eco-tree-maple-crimson (48x64, 3x4)
  - bd-eco-tree-maple-sunset  (48x48, 3x3)
  - bd-eco-tree-oak-russet    (64x64, 4x4, cell (3,3) transparent)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b100/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/moss cluster (zero 1px noise, zero smooth circles)."""
    hi = mc.ramp_len(mat) - 1
    tone = max(0, min(hi, t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            elif w >= 5 and h == 2 and ((dy == 0 and dx == w - 1) or (dy == 1 and dx == 0)) and shape % 2 == 0:
                continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def paint_serrated_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, mat: str, t: int, dir_x: int = -1) -> None:
    """Paint a crisp serrated 3-5px maple leaf-shelf point jutting outward."""
    hi = mc.ramp_len(mat) - 1
    tone = max(0, min(hi, t))
    half = w // 2
    for dy in range(3):
        shift = dir_x * (1 - dy) if dy < 2 else 0
        span = w if dy == 1 else max(2, w - 1)
        for dx in range(span):
            mc.P(cx - half + shift + dx, cy - 1 + dy, mat, tone if dy < 2 else max(1, tone - 1))


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    max_tone: int = 4,
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, or root flare."""
    hi = min(mc.ramp_len(mat) - 1, max_tone)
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
                    nx = (px - cx) / max(0.9, rad)
                    ny = (py - cy) / max(0.75, rad * 0.7)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.26:
                        tone = hi + lit_bias
                    elif rel < 0.56:
                        tone = (hi if (plate == 0 and rel < 0.40) else hi - 1) + lit_bias
                    elif rel < 0.80:
                        tone = max(1, hi - 2) + min(0, lit_bias)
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
    serrated: bool = False,
    outer_bottom: bool = True,
) -> set[tuple[int, int]]:
    """Sculpt a jagged stepped Keyaki/Maple/Oak 3/4 foliage lobe (zero radial blob/ellipse domes)."""
    hi = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 4, ry * 2 - 4),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry - 1),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry - 1),
        (-rx // 2 + 1, ry // 2 - 1, rx - 1, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx - 1, ry - 1),
        (-rx + 2, -1, 5, max(3, ry - 1)),
        (rx - 2, 1, 5, max(3, ry - 1)),
        (-3, -ry + 1, max(4, rx - 2), 4),
        (3, -ry + 2, max(4, rx - 3), 3),
        (-rx // 3 - 1, ry - 1, 5, 3),
        (rx // 3 + 1, ry - 2, 5, 3),
    ]
    if serrated:
        blocks.extend([
            (-rx + 1, 1, 4, 3),
            (rx - 1, 0, 4, 3),
            (-rx // 2 - 2, -ry + 2, 5, 3),
            (rx // 2 + 1, ry - 1, 5, 3),
        ])

    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 1 else 0
        jy = ((seed + idx * 3) % 2) if idx >= 7 else 0
        w_c, h_c = max(3, bw), max(3, bh)
        bx, by = cx + ox + jx - w_c // 2, cy + oy + jy - h_c // 2
        for dy in range(h_c):
            for dx in range(w_c):
                if (dy in (0, h_c - 1)) and (dx in (0, w_c - 1)):
                    continue
                if w_c >= 7 and (dy in (0, h_c - 1)) and (dx in (1, w_c - 2)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    lobe_pts.add((px, py))

    if not lobe_pts:
        return lobe_pts

    if crevice_top:
        for (px, py) in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] not in ("oak_bark", "red_cedar", "slate_stone"):
                    mc.P(px, py - 1, g[0], max(1, g[1] - (1 if g[1] >= hi - 1 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] not in ("oak_bark", "red_cedar", "slate_stone"):
                    mc.P(px - 1, py, g[0], max(1, g[1] - 1))

    for (px, py) in lobe_pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 3)) % 3
        score = -0.58 * nx - 0.80 * ny + (jag - 1) * 0.18
        if hi >= 6:
            t = (
                (6 if sun_crown else 5)
                if score > 0.58
                else (5 if sun_crown else 4)
                if score > 0.24
                else 4
                if score > -0.08
                else 3
                if score > -0.38
                else 2
                if score > -0.66
                else 1
            )
        else:
            t = (
                (5 if sun_crown else 4)
                if score > 0.55
                else 4
                if score > 0.16
                else 3
                if score > -0.22
                else 2
                if score > -0.58
                else 1
            )

        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 17, scale=3, amt=0.25)
        tone = max(1, min(hi, ct))

        is_bot = (px, py + 1) not in lobe_pts
        is_rt = (px + 1, py) not in lobe_pts
        is_top = (px, py - 1) not in lobe_pts
        is_lf = (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.30) or (is_rt and nx > 0.38 and ny > -0.05):
            if outer_bottom and (ny > 0.64 or (nx > 0.64 and ny > 0.26)):
                tone = 0
            else:
                tone = min(tone, 1 if outer_bottom else 2)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else (hi - 2))
        mc.P(px, py, mat, tone)

    top_hi = min(hi, hi + tone_shift) if sun_crown else max(2, hi - 1 + tone_shift)
    mid_hi = max(2, min(hi, hi - 1 + tone_shift))
    mid_core = max(2, min(hi - 1, hi - 2 + tone_shift))
    low_sh = max(1, min(hi - 2, 2 + tone_shift))
    for idx, (ox, oy, tw, th, tt) in enumerate([
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, top_hi),
        (-1, -ry // 2, 5, 3, top_hi),
        (-rx // 2 + 1, 0, 5, 3, mid_hi),
        (2, -1, 5, 3, mid_hi),
        (-2, 2, 5, 3, mid_core),
        (rx // 2 - 1, 2, 4, 3, low_sh),
    ]):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)
            if 2 <= tt <= hi - 1 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)
    return lobe_pts


def paint_fallen_leaf_pad(mc: MaterialCanvas, cx: int, cy: int, w: int, mat: str, t_top: int, t_rim: int) -> None:
    """Paint a flat 2:1 foreshortened horizontal fallen-leaf mat on ground (1px dark front rim)."""
    x0 = cx - w // 2
    mc.HL(x0 + 1, cy, max(2, w - 2), mat, t_top)
    mc.HL(x0, cy + 1, w, mat, max(1, t_top - 1))
    mc.HL(x0 + 1, cy + 2, max(2, w - 2), mat, t_rim)


def sculpt_root_stone(mc: MaterialCanvas, x0: int, y0: int, w: int, h: int, *, moss: bool = True) -> None:
    """Sculpt a compact 3/4 beveled slate root stone (~42% sunlit top plane + shaded front)."""
    top_h = max(2, int(round(h * 0.44)))
    for dy in range(h):
        for dx in range(w):
            if (dy == 0 or dy == h - 1) and (dx == 0 or dx == w - 1):
                continue
            if dy == 0 and w >= 7 and (dx == 1 or dx == w - 2):
                continue
            if dy < top_h:
                tone = 4 if dx < w * 0.62 else 3
            else:
                tone = 2 if dx < w * 0.48 else (1 if dx < w * 0.78 else 0)
            mc.P(x0 + dx, y0 + dy, "slate_stone", tone)
    if moss:
        paint_tuft(mc, x0 + max(2, w // 3), y0 + 1, min(5, max(3, w - 2)), 2, "moss_olive", 4, shape=1)
        paint_tuft(mc, x0 + max(3, w // 2), y0 + 2, min(4, max(3, w - 3)), 2, "moss_olive", 3, shape=2)


def polish_canvas(mc: MaterialCanvas, max_y: int) -> None:
    """Close accidental 1-2px interior canopy pinholes and remove 1px isolated speckles."""
    for _ in range(3):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, max_y)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                valid = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in valid if g is not None]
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
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in nbs if g is not None]
                if valid == []:
                    mc.P(x, y, None)
                elif cur not in valid and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def save_with_base_cell_mask(mc: MaterialCanvas, base_rel_png: str, out_path: Path) -> None:
    """Enforce basePng 16x16 cell mask so kitLook.ts fitsWhereBaseFits passes 100%."""
    base_im = Image.open(ECO_ROOT / base_rel_png).convert("RGBA")
    base_arr = np.array(base_im)
    bw, bh = base_im.size
    assert (mc.w, mc.h) == (bw, bh), f"Size mismatch: {(mc.w, mc.h)} != {(bw, bh)}"
    cw, ch = bw // 16, bh // 16

    for ry in range(ch):
        for rx in range(cw):
            if base_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max() == 0:
                for py in range(ry * 16, (ry + 1) * 16):
                    for px in range(rx * 16, (rx + 1) * 16):
                        mc.P(px, py, None)

    mc.save(out_path)

    # Also enforce directly via PIL RGBA array before final write as belt-and-suspenders check
    out_im = Image.open(out_path).convert("RGBA")
    out_arr = np.array(out_im)
    for ry in range(ch):
        for rx in range(cw):
            base_has = base_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max() > 0
            if not base_has:
                out_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, :] = 0
            out_has = out_arr[ry * 16 : (ry + 1) * 16, rx * 16 : (rx + 1) * 16, 3].max() > 0
            assert out_has == base_has, f"{out_path.name} cell ({rx},{ry}) occupancy {out_has} != base {base_has}"
    Image.fromarray(out_arr, "RGBA").save(out_path)


def build_maple_crimson_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 sibling B: opposite S-lean trunk, low right crimson shelf, high sunlit left-peaked crown."""
    mc = MaterialCanvas(48, 64, ramps)

    sculpt_canopy_lobe(mc, 20, 23, 9, 5, mat="maple_crimson", seed=17, tone_shift=-1, sun_crown=False, serrated=True)

    # Opposite S-curve trunk (sweeps right at root collar, bows left through mid-stem, rises to left peak)
    draw_limb(mc, [(27, 55, 2.3), (32, 58, 1.8), (36, 59, 1.3)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(
        mc,
        [(25, 58, 3.6), (26, 51, 3.1), (24, 43, 2.7), (21, 34, 2.4), (23, 24, 2.0), (20, 12, 1.6)],
        mat="red_cedar",
        max_tone=4,
    )
    draw_limb(mc, [(23, 55, 2.5), (17, 58, 1.8), (12, 59, 1.3)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(25, 56, 2.2), (24, 60, 1.6)], mat="red_cedar", max_tone=4, lit_bias=-1)
    # Low sweeping RIGHT bough + higher LEFT bough (opposite of base)
    draw_limb(mc, [(25, 44, 2.2), (32, 39, 1.8), (38, 36, 1.4)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(21, 35, 2.1), (14, 31, 1.7), (9, 29, 1.4)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(23, 25, 1.9), (32, 20, 1.5)], mat="red_cedar", max_tone=4, lit_bias=-1)
    mc.R(25, 48, 2, 3, "red_cedar", 0)

    paint_tuft(mc, 29, 57, 5, 2, "moss_olive", 3, shape=2)
    paint_tuft(mc, 28, 56, 3, 2, "moss_olive", 4, shape=1)
    paint_fallen_leaf_pad(mc, 13, 58, 6, "maple_crimson", 5, 2)
    paint_fallen_leaf_pad(mc, 34, 58, 6, "maple_crimson", 4, 1)

    # Tiered serrated red-orange / scarlet-crimson shelves in counter-asymmetric layout
    sculpt_canopy_lobe(mc, 36, 36, 9, 5, mat="maple_crimson", seed=23, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True)
    sculpt_canopy_lobe(mc, 11, 30, 9, 5, mat="maple_crimson", seed=29, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True)
    sculpt_canopy_lobe(mc, 35, 23, 9, 5, mat="maple_crimson", seed=37, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True)
    sculpt_canopy_lobe(mc, 14, 18, 9, 5, mat="maple_crimson", seed=43, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 31, 13, 9, 5, mat="maple_crimson", seed=49, tone_shift=0, crevice_top=True, sun_crown=False, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 19, 10, 10, 5, mat="maple_crimson", seed=57, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)

    for sx, sy, st, dx in (
        (15, 6, 6, -1), (21, 6, 6, -1), (8, 15, 6, -1), (6, 28, 5, -1),
        (15, 27, 5, 1), (28, 10, 5, -1), (36, 11, 4, 1), (41, 22, 3, 1), (42, 35, 2, 1),
    ):
        paint_serrated_tuft(mc, sx, sy, 5, "maple_crimson", st, dir_x=dx)

    mc.R(21, 28, 2, 3, "red_cedar", 2)
    mc.R(22, 28, 2, 3, "red_cedar", 0)

    polish_canvas(mc, max_y=45)
    mc.foot_shadow(13, 60, 22, h=2, mat="maple_crimson", t=0)
    return mc


def build_maple_crimson_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 sibling C: twin-forked gnarled mountain maple with central bark window & mossy root stone."""
    mc = MaterialCanvas(48, 64, ramps)

    sculpt_canopy_lobe(mc, 24, 21, 10, 5, mat="maple_crimson", seed=19, tone_shift=-1, sun_crown=False, serrated=True)

    # Compact gnarled base splitting into wide Y-forked twin trunks
    sculpt_root_stone(mc, 12, 54, 7, 5, moss=True)
    draw_limb(mc, [(26, 54, 2.3), (31, 58, 1.8), (35, 59, 1.3)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(24, 58, 3.8), (24, 50, 3.3), (24, 43, 2.9)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(21, 55, 2.3), (17, 58, 1.7), (12, 59, 1.3)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(24, 56, 2.2), (25, 60, 1.6)], mat="red_cedar", max_tone=4, lit_bias=-1)
    # Twin Y-fork boughs framing central open air/bark pocket
    draw_limb(mc, [(23, 43, 2.4), (16, 36, 2.0), (11, 31, 1.6), (15, 20, 1.4)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(25, 43, 2.3), (32, 36, 1.9), (36, 29, 1.6), (32, 19, 1.4)], mat="red_cedar", max_tone=4, lit_bias=-1)
    mc.R(24, 47, 2, 4, "red_cedar", 0)

    paint_fallen_leaf_pad(mc, 34, 58, 6, "maple_crimson", 4, 1)
    paint_fallen_leaf_pad(mc, 20, 59, 5, "maple_crimson", 5, 2)

    # Multi-tiered pagoda-like serrated crimson shelves
    sculpt_canopy_lobe(mc, 11, 35, 8, 5, mat="maple_crimson", seed=25, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True)
    sculpt_canopy_lobe(mc, 36, 34, 9, 5, mat="maple_crimson", seed=31, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True)
    sculpt_canopy_lobe(mc, 24, 26, 8, 5, mat="maple_crimson", seed=35, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True)
    sculpt_canopy_lobe(mc, 35, 20, 9, 5, mat="maple_crimson", seed=41, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 13, 20, 9, 5, mat="maple_crimson", seed=47, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 31, 12, 8, 5, mat="maple_crimson", seed=53, tone_shift=0, crevice_top=True, sun_crown=False, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 17, 12, 9, 5, mat="maple_crimson", seed=61, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 24, 9, 8, 5, mat="maple_crimson", seed=67, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)

    for sx, sy, st, dx in (
        (20, 5, 6, -1), (12, 9, 6, -1), (7, 18, 6, -1), (6, 33, 5, -1),
        (28, 6, 5, 1), (36, 10, 4, 1), (41, 19, 3, 1), (42, 33, 2, 1),
    ):
        paint_serrated_tuft(mc, sx, sy, 5, "maple_crimson", st, dir_x=dx)

    polish_canvas(mc, max_y=45)
    mc.foot_shadow(13, 60, 23, h=2, mat="maple_crimson", t=0)
    return mc


def build_maple_sunset_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 sibling B: right-sweeping trunk & high right-center amber peak cascading into left/lower crimson."""
    mc = MaterialCanvas(48, 48, ramps)

    sculpt_canopy_lobe(mc, 24, 21, 10, 6, mat="maple_crimson", seed=13, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 22, 28, 9, 5, mat="maple_crimson", seed=17, tone_shift=-1, sun_crown=False, serrated=True)

    # Opposite rightward-leaning gnarled trunk (still lit 45-deg top-left!)
    draw_limb(mc, [(24, 40, 2.1), (30, 43, 1.6), (35, 44, 1.2)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(22, 43, 3.4), (23, 37, 2.9), (26, 30, 2.5), (29, 21, 2.0)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(20, 41, 2.3), (15, 44, 1.7), (12, 44, 1.3)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(22, 42, 2.0), (23, 45, 1.5)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(23, 34, 2.1), (15, 30, 1.7), (10, 28, 1.3)], mat="red_cedar", max_tone=4)

    paint_tuft(mc, 18, 42, 4, 2, "moss_olive", 3, shape=1)
    paint_fallen_leaf_pad(mc, 13, 43, 5, "maple_crimson", 5, 2)
    paint_fallen_leaf_pad(mc, 34, 43, 6, "autumn_amber", 4, 1)

    # Deep scarlet-crimson lower boughs (sweeping wider on left, tucked on right)
    sculpt_canopy_lobe(mc, 36, 27, 9, 5, mat="maple_crimson", seed=23, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True)
    sculpt_canopy_lobe(mc, 11, 27, 9, 5, mat="maple_crimson", seed=29, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True)
    sculpt_canopy_lobe(mc, 23, 28, 9, 5, mat="maple_crimson", seed=37, tone_shift=0, crevice_top=True, sun_crown=False, serrated=True)

    # Mid diagonal transition (crimson left-mid pocket + warm amber upper-mid shelves)
    sculpt_canopy_lobe(mc, 13, 19, 8, 5, mat="maple_crimson", seed=43, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 34, 19, 9, 5, mat="autumn_amber", seed=47, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 17, 13, 8, 5, mat="autumn_amber", seed=53, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 29, 10, 10, 5, mat="autumn_amber", seed=59, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)

    for tx, ty, tw, th, tm, tt in (
        (24, 16, 6, 3, "autumn_amber", 4), (17, 17, 5, 3, "autumn_amber", 4),
        (15, 22, 6, 3, "maple_crimson", 5), (25, 22, 6, 3, "maple_crimson", 5), (33, 23, 5, 3, "maple_crimson", 4),
    ):
        paint_tuft(mc, tx, ty, tw, th, tm, tt, shape=tx + ty)

    for sx, sy, mat_s, st, dx in (
        (24, 6, "ginkgo_gold", 5, -1), (31, 6, "autumn_amber", 5, -1), (12, 10, "ginkgo_gold", 5, -1),
        (37, 12, "autumn_amber", 4, 1), (6, 25, "maple_crimson", 5, -1), (42, 26, "maple_crimson", 2, 1),
    ):
        paint_serrated_tuft(mc, sx, sy, 5, mat_s, st, dir_x=dx)

    mc.R(25, 29, 2, 2, "red_cedar", 2)
    mc.R(26, 30, 2, 2, "red_cedar", 0)

    polish_canvas(mc, max_y=37)
    mc.foot_shadow(13, 44, 22, h=2, mat="maple_crimson", t=0)
    return mc


def build_maple_sunset_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 sibling C: twin-crowned forked sunset maple with saddle notch & mossy root stone."""
    mc = MaterialCanvas(48, 48, ramps)

    sculpt_canopy_lobe(mc, 24, 21, 10, 5, mat="maple_crimson", seed=19, tone_shift=-1, sun_crown=False)

    # Compact forked gnarled trunk + mossy slate stone at right root
    sculpt_root_stone(mc, 29, 39, 7, 5, moss=True)
    draw_limb(mc, [(26, 40, 2.0), (31, 43, 1.5), (36, 44, 1.2)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(24, 43, 3.6), (24, 36, 3.0)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(22, 40, 2.3), (16, 43, 1.7), (12, 44, 1.3)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(24, 42, 2.0), (24, 45, 1.5)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(23, 36, 2.3), (15, 29, 1.8), (12, 21, 1.5)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(25, 36, 2.2), (33, 29, 1.8), (35, 21, 1.5)], mat="red_cedar", max_tone=4, lit_bias=-1)

    paint_fallen_leaf_pad(mc, 13, 43, 6, "autumn_amber", 5, 2)

    # Lower crimson bough skirt
    sculpt_canopy_lobe(mc, 36, 26, 9, 5, mat="maple_crimson", seed=27, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True)
    sculpt_canopy_lobe(mc, 11, 26, 9, 5, mat="maple_crimson", seed=33, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True)
    sculpt_canopy_lobe(mc, 24, 27, 8, 5, mat="maple_crimson", seed=39, tone_shift=0, crevice_top=True, sun_crown=False, serrated=True)

    # Twin sunset upper domes with cohesive mid-tier amber-to-crimson bridge & central saddle
    sculpt_canopy_lobe(mc, 14, 19, 8, 5, mat="maple_crimson", seed=42, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 34, 19, 8, 5, mat="maple_crimson", seed=44, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 24, 18, 8, 5, mat="autumn_amber", seed=45, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 34, 13, 9, 5, mat="autumn_amber", seed=51, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 14, 11, 9, 6, mat="autumn_amber", seed=57, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)

    for tx, ty, tw, th, tm, tt in (
        (13, 8, 5, 3, "ginkgo_gold", 5), (22, 21, 6, 3, "maple_crimson", 5),
        (14, 21, 5, 3, "maple_crimson", 5), (32, 20, 6, 3, "maple_crimson", 4),
    ):
        paint_tuft(mc, tx, ty, tw, th, tm, tt, shape=tx + ty)

    for sx, sy, mat_s, st, dx in (
        (11, 7, "ginkgo_gold", 5, -1), (17, 7, "autumn_amber", 5, -1), (31, 9, "autumn_amber", 4, -1),
        (38, 11, "autumn_amber", 4, 1), (6, 24, "maple_crimson", 5, -1), (42, 25, "maple_crimson", 2, 1),
    ):
        paint_serrated_tuft(mc, sx, sy, 5, mat_s, st, dir_x=dx)

    mc.R(23, 32, 2, 3, "red_cedar", 0)

    polish_canvas(mc, max_y=36)
    mc.foot_shadow(13, 44, 23, h=2, mat="maple_crimson", t=0)
    return mc


def build_oak_russet_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 sibling B: windswept right-rooted veteran russet oak with sweeping left limb & high right crown.

    Respects base cell mask: cell (3,3) [x=48..63, y=48..63] is 100% transparent, all other 15 cells occupied.
    """
    mc = MaterialCanvas(64, 64, ramps)

    sculpt_canopy_lobe(mc, 25, 26, 11, 7, mat="autumn_amber", seed=11, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 40, 26, 11, 7, mat="autumn_amber", seed=17, tone_shift=-1, crevice_top=True, sun_crown=False)

    # Mossy slate boulder tucked at left root buttress (occupies (0,3) and (1,3))
    sculpt_root_stone(mc, 13, 53, 9, 6, moss=True)

    # Asymmetric veteran oak trunk shifted right-of-center (all roots stay x <= 45 so (3,3) stays clear!)
    draw_limb(mc, [(37, 53, 2.8), (41, 57, 2.2), (44, 58, 1.5)], mat="oak_bark", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(34, 57, 5.4), (33, 49, 4.8), (31, 41, 4.3), (29, 33, 3.7)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(30, 54, 3.4), (24, 58, 2.5), (19, 59, 1.7)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(33, 56, 2.7), (31, 60, 2.0)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(35, 55, 2.7), (38, 59, 2.0)], mat="oak_bark", max_tone=4, lit_bias=-1)
    # Sweeping low left limb + high ascending right-center crown limbs
    draw_limb(mc, [(29, 41, 3.5), (19, 35, 2.8), (11, 30, 2.2)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(30, 37, 3.1), (26, 26, 2.5), (22, 18, 2.0)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(33, 39, 3.4), (41, 31, 2.8), (48, 24, 2.1)], mat="oak_bark", max_tone=4, lit_bias=-1)

    mc.R(32, 45, 3, 5, "oak_bark", 0)
    mc.R(30, 44, 2, 4, "oak_bark", 3)
    paint_fallen_leaf_pad(mc, 41, 58, 6, "autumn_amber", 4, 1)
    paint_fallen_leaf_pad(mc, 24, 59, 6, "ginkgo_gold", 4, 1)

    # Asymmetric russet-bronze canopy: low left sweep + tall right-center patriarch crown
    sculpt_canopy_lobe(mc, 50, 28, 9, 7, mat="autumn_amber", seed=21, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 38, 29, 10, 6, mat="autumn_amber", seed=27, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 13, 29, 10, 7, mat="autumn_amber", seed=33, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 26, 28, 9, 6, mat="autumn_amber", seed=39, tone_shift=0, crevice_top=True, sun_crown=False)

    sculpt_canopy_lobe(mc, 46, 17, 10, 7, mat="autumn_amber", seed=43, tone_shift=0, crevice_top=True, sun_crown=False, outer_bottom=False)
    sculpt_canopy_lobe(mc, 14, 19, 10, 7, mat="autumn_amber", seed=49, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 23, 14, 10, 7, mat="autumn_amber", seed=55, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 36, 10, 12, 7, mat="autumn_amber", seed=61, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 30, 20, 11, 7, mat="autumn_amber", seed=67, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)

    for idx, (tx, ty, tw, th, tm, tt) in enumerate([
        (30, 6, 6, 3, "autumn_amber", 5), (37, 7, 6, 3, "autumn_amber", 5),
        (18, 10, 6, 3, "ginkgo_gold", 4), (9, 15, 6, 3, "autumn_amber", 5),
        (26, 15, 6, 3, "autumn_amber", 4), (44, 12, 6, 3, "autumn_amber", 4),
        (38, 16, 6, 3, "oak_bark", 4), (16, 24, 6, 3, "oak_bark", 4),
        (8, 26, 5, 3, "autumn_amber", 4), (31, 23, 6, 3, "autumn_amber", 3),
        (42, 24, 5, 3, "terracotta", 4), (49, 25, 5, 3, "autumn_amber", 2),
    ]):
        paint_tuft(mc, tx, ty, tw, th, tm, tt, shape=idx + 5)

    mc.R(19, 29, 3, 2, "oak_bark", 2)
    mc.R(20, 30, 3, 2, "oak_bark", 0)
    mc.R(41, 27, 3, 2, "oak_bark", 0)

    polish_canvas(mc, max_y=44)
    mc.foot_shadow(15, 59, 29, h=2, mat="oak_bark", t=0)
    mc.foot_shadow(22, 60, 19, h=2, mat="oak_bark", t=0)
    return mc


def build_oak_russet_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 sibling C: twin-trunked ancient russet oak with central bark window & dual-peak bronze canopy.

    Respects base cell mask: cell (3,3) [x=48..63, y=48..63] is 100% transparent, all other 15 cells occupied.
    """
    mc = MaterialCanvas(64, 64, ramps)

    sculpt_canopy_lobe(mc, 22, 27, 10, 7, mat="autumn_amber", seed=13, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 32, 29, 9, 6, mat="autumn_amber", seed=16, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 42, 27, 10, 7, mat="autumn_amber", seed=19, tone_shift=-1, crevice_top=True, sun_crown=False)

    # Fused ancient root collar splitting low into TWO thick curved gnarled trunks (bark hollow x=28..33, y=36..45)
    draw_limb(mc, [(35, 53, 2.9), (40, 57, 2.3), (44, 58, 1.5)], mat="oak_bark", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(26, 53, 3.2), (20, 57, 2.4), (14, 59, 1.6)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(30, 57, 5.8), (30, 50, 5.2)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(27, 49, 3.7), (22, 42, 3.2), (20, 33, 2.7), (14, 26, 2.1)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(33, 49, 3.6), (39, 42, 3.1), (42, 33, 2.6), (48, 26, 2.0)], mat="oak_bark", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(29, 56, 2.6), (26, 60, 1.9)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(33, 56, 2.6), (36, 60, 1.9)], mat="oak_bark", max_tone=4, lit_bias=-1)

    paint_tuft(mc, 29, 55, 6, 3, "moss_olive", 3, shape=1)
    paint_tuft(mc, 28, 54, 4, 2, "moss_olive", 4, shape=2)
    paint_fallen_leaf_pad(mc, 15, 58, 6, "autumn_amber", 5, 2)
    paint_fallen_leaf_pad(mc, 41, 58, 6, "ginkgo_gold", 3, 1)

    # Twin-crowned broad russet-bronze canopy with central saddle & open lower bark fork glimpse
    sculpt_canopy_lobe(mc, 50, 29, 9, 7, mat="autumn_amber", seed=23, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 13, 29, 10, 7, mat="autumn_amber", seed=29, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 40, 28, 9, 6, mat="autumn_amber", seed=35, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 23, 28, 9, 6, mat="autumn_amber", seed=41, tone_shift=0, crevice_top=True, sun_crown=False)

    sculpt_canopy_lobe(mc, 48, 19, 9, 7, mat="autumn_amber", seed=45, tone_shift=-1, crevice_top=True, sun_crown=False, outer_bottom=False)
    sculpt_canopy_lobe(mc, 13, 19, 10, 7, mat="autumn_amber", seed=51, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 31, 19, 10, 7, mat="autumn_amber", seed=57, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 43, 12, 10, 7, mat="autumn_amber", seed=63, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 20, 11, 11, 7, mat="autumn_amber", seed=69, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)

    for idx, (tx, ty, tw, th, tm, tt) in enumerate([
        (15, 7, 6, 3, "autumn_amber", 5), (22, 7, 6, 3, "ginkgo_gold", 4),
        (39, 8, 6, 3, "autumn_amber", 5), (46, 10, 5, 3, "autumn_amber", 4),
        (8, 16, 6, 3, "autumn_amber", 5), (29, 15, 6, 3, "autumn_amber", 4),
        (19, 21, 6, 3, "oak_bark", 4), (36, 17, 6, 3, "oak_bark", 4),
        (26, 24, 5, 3, "terracotta", 4), (42, 23, 6, 3, "terracotta", 3),
        (10, 27, 5, 3, "autumn_amber", 3), (50, 26, 5, 3, "autumn_amber", 2),
    ]):
        paint_tuft(mc, tx, ty, tw, th, tm, tt, shape=idx + 2)

    polish_canvas(mc, max_y=44)
    mc.foot_shadow(15, 59, 30, h=2, mat="oak_bark", t=0)
    mc.foot_shadow(22, 60, 18, h=2, mat="oak_bark", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    specs = (
        ("bd-eco-tree-maple-crimson-v2", "bd_eco_b36/pieces/bd-eco-tree-maple-crimson.png", build_maple_crimson_v2),
        ("bd-eco-tree-maple-crimson-v3", "bd_eco_b36/pieces/bd-eco-tree-maple-crimson.png", build_maple_crimson_v3),
        ("bd-eco-tree-maple-sunset-v2", "bd_eco_b36/pieces/bd-eco-tree-maple-sunset.png", build_maple_sunset_v2),
        ("bd-eco-tree-maple-sunset-v3", "bd_eco_b36/pieces/bd-eco-tree-maple-sunset.png", build_maple_sunset_v3),
        ("bd-eco-tree-oak-russet-v2", "bd_eco_b36/pieces/bd-eco-tree-oak-russet.png", build_oak_russet_v2),
        ("bd-eco-tree-oak-russet-v3", "bd_eco_b36/pieces/bd-eco-tree-oak-russet.png", build_oak_russet_v3),
    )
    for sprite_id, base_rel, builder in specs:
        out_path = OUT_DIR / f"{sprite_id}.png"
        mc = builder(ramps)
        save_with_base_cell_mask(mc, base_rel, out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
