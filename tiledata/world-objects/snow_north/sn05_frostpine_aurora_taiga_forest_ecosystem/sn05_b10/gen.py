#!/usr/bin/env python3
"""SN05 Batch sn05_b10 generator (8 non-mirrored sibling variants -v2/-v3 of sn05_b05 & sn05_b08).

Sprites:
  1. sn-w05-rock-snow-boulder-v2       (48x48, 3x3, formClass=B, basePng=sn05_b05/pieces/sn-w05-rock-snow-boulder.png)
  2. sn-w05-rock-snow-boulder-v3       (48x48, 3x3, formClass=B, basePng=sn05_b05/pieces/sn-w05-rock-snow-boulder.png)
  3. sn-w05-log-snow-hollow-v2         (48x32, 3x2, formClass=B, basePng=sn05_b05/pieces/sn-w05-log-snow-hollow.png)
  4. sn-w05-log-snow-hollow-v3         (48x32, 3x2, formClass=B, basePng=sn05_b05/pieces/sn-w05-log-snow-hollow.png)
  5. sn-w05-flora-reindeer-moss-mat-v2 (32x32, 2x2, formClass=C, decal=True, basePng=sn05_b08/pieces/sn-w05-flora-reindeer-moss-mat.png)
  6. sn-w05-flora-reindeer-moss-mat-v3 (32x32, 2x2, formClass=C, decal=True, basePng=sn05_b08/pieces/sn-w05-flora-reindeer-moss-mat.png)
  7. sn-w05-water-ice-puddle-v2        (32x32, 2x2, formClass=C, decal=True, basePng=sn05_b08/pieces/sn-w05-water-ice-puddle.png)
  8. sn-w05-water-ice-puddle-v3        (32x32, 2x2, formClass=C, decal=True, basePng=sn05_b08/pieces/sn-w05-water-ice-puddle.png)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/snow-north.json"
PACK_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def sync_base_cell_mask(c: MaterialCanvas, base_rel: str) -> None:
    """Clear every 16x16 cell that is empty in basePng and assert exact 16x16 occupied cell-mask match."""
    base_path = PACK_ROOT / base_rel
    if not base_path.is_file():
        raise FileNotFoundError(f"Missing required basePng: {base_path}")
    with Image.open(base_path) as im:
        rgba = im.convert("RGBA")
        if (rgba.width, rgba.height) != (c.w, c.h):
            raise ValueError(f"Variant size {c.w}x{c.h} != basePng size {rgba.width}x{rgba.height}")
        tw, th = c.w // 16, c.h // 16
        px = rgba.load()
        base_occ: set[tuple[int, int]] = set()
        for cy in range(th):
            for cx in range(tw):
                occ = False
                for dy in range(16):
                    for dx in range(16):
                        if px[cx * 16 + dx, cy * 16 + dy][3] > 0:
                            occ = True
                            break
                    if occ:
                        break
                if occ:
                    base_occ.add((cx, cy))
                else:
                    # Strictly clear empty 16x16 cell in variant
                    c.R(cx * 16, cy * 16, 16, 16, None)

    var_occ: set[tuple[int, int]] = set()
    for cy in range(c.h // 16):
        for cx in range(c.w // 16):
            if any(c.on(cx * 16 + dx, cy * 16 + dy) for dy in range(16) for dx in range(16)):
                var_occ.add((cx, cy))
    if var_occ != base_occ:
        raise AssertionError(f"Occupied 16x16 cell mask mismatch vs {base_rel}: got {sorted(var_occ)} != {sorted(base_occ)}")


def stamp_cluster(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 4,
    mid_t: int = 2,
    shd_t: int = 0,
) -> None:
    for i in range(len(pts) - 1):
        x0, y0, w0 = pts[i]
        x1, y1, w1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + 1):
            u = k / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            r = w * 0.52
            ir = int(math.ceil(r))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r + 0.15:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        bias = -0.65 * dx - 0.75 * dy
                        if bias > 0.25:
                            c.P(px, py, mat_lit, lit_t)
                        elif bias > -0.35:
                            c.P(px, py, mat_mid, mid_t)
                        else:
                            c.P(px, py, mat_shd, shd_t)


def sculpt_rock_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    sec_mat: str | None = None,
    tt: int = 5,
    ft: int = 3,
    seed: int = 1,
) -> None:
    smat = sec_mat or mat
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset = 3 if (dy == 0 and w >= 14) else (2 if (dy in (0, top_h - 1) and w >= 9) else (1 if dy in (0, top_h - 1) else 0))
        rw = max(2, w - inset * 2)
        for dx in range(rw):
            px, py = x + inset + dx, y + dy
            bx, by = (px + seed) // 3, (py + seed) // 2
            m_use = smat if (h32(bx, by, seed + 5) % 4 == 0) else mat
            _, ct = tex_cluster(px, py, m_use, tt, s=seed + 11, scale=3, amt=0.36)
            if dx < rw * 0.35 and dy < top_h * 0.6:
                ct = min(c.ramp_len(m_use) - 1, ct + 1)
            elif dx > rw * 0.75:
                ct = max(1, ct - 1)
            c.P(px, py, m_use, ct)

    if w >= 6 and top_h >= 3:
        stamp_cluster(c, x + 2, y + 1, max(2, w // 3), 2, mat, hi)
    for dx in range(1, max(2, w - 2)):
        c.P(x + dx, y + top_h - 1, mat, hi if dx < (w * 2) // 3 else tt)

    for dy in range(front_h):
        inset_l = 2 if (dy == front_h - 1 and w >= 12) else (1 if (dy >= front_h - 2 and w >= 6) else 0)
        inset_r = 2 if (dy >= front_h - 1 and w >= 10) else (1 if (dy >= front_h - 3 and w >= 7) else 0)
        rw = max(2, w - inset_l - inset_r)
        for dx in range(rw):
            px, py = x + inset_l + dx, y + top_h + dy
            fx = dx / max(1.0, float(rw - 1))
            bx, by = px // 3, py // 2
            m_use = smat if (h32(bx, by, seed + 29) % 4 == 0) else mat
            base_t = (ft + 1) if fx < 0.28 else (ft if fx < 0.65 else sh)
            if dy >= front_h - 2:
                base_t = max(0, base_t - 1)
            _, ct = tex_cluster(px, py, m_use, base_t, s=seed + 37, scale=3, amt=0.35)
            c.P(px, py, m_use, max(0, min(c.ramp_len(m_use) - 1, ct)))

    if front_h >= 2:
        for dx in range(1, max(2, w - 2)):
            c.P(x + dx, y + top_h, smat, sh if dx < w // 2 else dp)
        rw_sh = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw_sh):
                px, py = x + w - rw_sh - 1 + dx, y + top_h + dy
                if c.on(px, py):
                    _, ct = tex_cluster(px, py, smat, dp, s=seed + 53, scale=2, amt=0.32)
                    c.P(px, py, smat, max(0, ct))


def paint_snow_cap(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    lobes: tuple[tuple[int, int, int], ...],
    *,
    seed: int = 7,
) -> None:
    for dy in range(top_h):
        inset = 3 if (dy == 0 and w >= 16) else (2 if (dy in (0, top_h - 1) and w >= 10) else (1 if dy in (0, top_h - 1) else 0))
        rw = max(2, w - inset * 2)
        for dx in range(rw):
            px, py = x + inset + dx, y + dy
            fx = dx / max(1.0, float(rw - 1))
            fy = dy / max(1.0, float(top_h - 1))
            bx, by = (px + seed) // 3, (py + seed) // 2
            jitter = ((h32(bx, by, seed + 19) % 3) - 1) * 0.16
            lit = (1.0 - fx) * 0.58 + (1.0 - fy) * 0.42 + jitter
            if lit > 0.74:
                c.P(px, py, "white", 6)
            elif lit > 0.56:
                c.P(px, py, "coolwhite", 5)
            elif lit > 0.36:
                c.P(px, py, "white", 4)
            else:
                c.P(px, py, "coolwhite", 3)

    for lx, lw, lh in lobes:
        for dy in range(lh):
            in_x = 1 if (dy == lh - 1 and lw >= 4) else 0
            for dx in range(in_x, max(in_x + 2, lw - in_x)):
                px, py = x + lx + dx, y + top_h - 1 + dy
                if dy == 0:
                    c.P(px, py, "coolwhite", 5 if dx < lw // 2 else 4)
                elif dy == lh - 1:
                    c.P(px, py, "coolwhite", 2)
                else:
                    c.P(px, py, "coolwhite", 4 if dx < lw // 2 else 3)
        for dx in range(lw):
            px, py = x + lx + dx, y + top_h - 1 + lh
            g = c.get(px, py)
            if g is not None and g[0] not in ("white", "coolwhite", "ink"):
                c.P(px, py, g[0], max(0, min(1, g[1] - 2)))

    for dx in range(1, max(2, w - 1)):
        px, py = x + dx, y + top_h
        g_below = c.get(px, py)
        g_cur = c.get(px, py - 1)
        if g_cur and g_cur[0] in ("white", "coolwhite") and g_below and g_below[0] not in ("white", "coolwhite"):
            c.P(px, py - 1, "coolwhite", 2)
            c.P(px, py, g_below[0], max(0, min(1, g_below[1] - 2)))


def paint_lichen_patch(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, mat: str = "midori", bright: bool = True, seed: int = 3) -> None:
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == h - 1 and w >= 4) else 0
        for dx in range(in_l, max(in_l + 2, w - in_r)):
            px, py = x + dx, y + dy
            bx, by = (px + seed) // 2, (py + seed) // 2
            v = h32(bx, by, seed + 41) % 4
            if dy == h - 1:
                c.P(px, py, "moss", 1)
            elif bright and dx < w // 2 and dy <= h // 2:
                c.P(px, py, mat, 5 if v >= 2 else 4)
            else:
                c.P(px, py, "moss" if v == 0 else mat, 3 if v >= 1 else 2)


def paint_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 13) -> None:
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge_penumbra = dx < inset + 3 or dx >= w - inset - 3 or (dy == h - 1 and (dx // 5 + seed) % 2 == 0)
                tone = 1 if (edge_penumbra or ((dx + seed) // 6) % 3 == 0) else 0
                c.P(px, py, "ink", tone)


def polish_solid(c: MaterialCanvas, *, protect_mats: set[str] | None = None) -> None:
    prot = protect_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in prot or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink" or cur[0] in prot:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == 0 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if dn_e:
                c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, 1))
            elif (up_e or lf_e) and mat in ("white", "coolwhite") and tone >= c.ramp_len(mat) - 1:
                if x > c.w * 0.62 or y > c.h * 0.55:
                    c.P(x, y, "coolwhite", 3)

    for step_seed in range(6):
        opaque = sum(1 for y in range(c.h) for x in range(c.w) if c.on(x, y))
        if opaque == 0:
            break
        budget = max(6, int(opaque * 0.036))
        changed = False
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(0, c.h - 1, 2):
            for x in range(0, c.w - 2, 3):
                g0 = snap[y][x]
                if g0 is None or g0[0] == "ink":
                    continue
                same = 0
                for yy in range(max(0, y - 2), min(c.h, y + 4)):
                    for xx in range(max(0, x - 2), min(c.w, x + 5)):
                        if snap[yy][xx] == g0:
                            same += 1
                if same > budget:
                    mat, tone = g0
                    n = c.ramp_len(mat)
                    nt = tone - 1 if tone > 1 else min(n - 1, tone + 1)
                    if (x // 3 + y // 2 + step_seed) % 2 == 0:
                        for dy in range(2):
                            for dx in range(2):
                                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] == g0:
                                    c.P(x + dx, y + dy, mat, nt)
                                    changed = True
        if not changed:
            break


def polish_decal(c: MaterialCanvas, *, protect_mats: set[str] | None = None) -> None:
    prot = protect_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in prot:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in prot or cur[0] in ("white", "coolwhite", "glass", "blue", "teal"):
                continue
            mat, tone = cur
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            up_e = y == 0 or snap[y - 1][x] is None
            if dn_e and not up_e:
                c.P(x, y, mat, min(tone, 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))

    for step_seed in range(6):
        opaque = sum(1 for y in range(c.h) for x in range(c.w) if c.on(x, y))
        if opaque == 0:
            break
        budget = max(5, int(opaque * 0.034))
        changed = False
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(0, c.h - 1, 2):
            for x in range(0, c.w - 1, 2):
                g0 = snap[y][x]
                if g0 is None:
                    continue
                same = 0
                for yy in range(max(0, y - 2), min(c.h, y + 3)):
                    for xx in range(max(0, x - 2), min(c.w, x + 4)):
                        if snap[yy][xx] == g0:
                            same += 1
                if same > budget:
                    mat, tone = g0
                    n = c.ramp_len(mat)
                    nt = tone - 1 if tone > 1 else min(n - 1, tone + 1)
                    if (x // 2 + y // 2 + step_seed) % 2 == 0:
                        for dy in range(2):
                            for dx in range(2):
                                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] == g0:
                                    c.P(x + dx, y + dy, mat, nt)
                                    changed = True
        if not changed:
            break


# ─────────────────────────────────────────────────────────────────────────────
# 1 & 2. sn-w05-rock-snow-boulder-v2 & -v3 (48x48)
# ─────────────────────────────────────────────────────────────────────────────


def build_rock_snow_boulder_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Split twin-crag cold-slate boulder (high right spire + broad stepped left terrace + frost cleft)."""
    c = MaterialCanvas(48, 48, ramps)

    # Upper-left low shoulder + tall upper-right crag tower (distinct asymmetric silhouette vs v1!)
    sculpt_rock_lobe(c, 4, 10, 18, 8, 16, "stone", sec_mat="pavement", tt=5, ft=3, seed=101)
    sculpt_rock_lobe(c, 18, 5, 25, 9, 19, "ibushi", sec_mat="kuro", tt=5, ft=3, seed=113)

    # Broad stepped lower-left terrace slab & lower-right buttress
    sculpt_rock_lobe(c, 3, 21, 22, 8, 13, "stone", sec_mat="ibushi", tt=5, ft=3, seed=127)
    sculpt_rock_lobe(c, 22, 19, 22, 8, 15, "kuro", sec_mat="ibushi", tt=4, ft=2, seed=139)
    sculpt_rock_lobe(c, 13, 29, 20, 5, 8, "pavement", sec_mat="kuro", tt=4, ft=2, seed=149)

    # Deep diagonal frost-split cleft dividing left terrace & right tower
    for k in range(16):
        cx = 20 + k // 3
        cy = 18 + k
        c.R(cx, cy, 2, 2, "kuro", 0)
        c.P(cx - 1, cy, "stone", 4)

    # Distinct twin snow caps + terrace snow pillow + lichen on right toe
    paint_snow_cap(c, 19, 3, 23, 8, lobes=((2, 7, 4), (11, 6, 4), (18, 4, 2)), seed=157)
    paint_snow_cap(c, 5, 9, 14, 6, lobes=((1, 5, 3), (8, 4, 2)), seed=163)
    paint_snow_cap(c, 4, 20, 17, 6, lobes=((2, 6, 3), (10, 5, 3)), seed=173)
    paint_lichen_patch(c, 28, 33, 9, 4, mat="midori", bright=False, seed=181)

    polish_solid(c)
    paint_foot_shadow(c, 4, 42, 40, h=2, seed=191)
    sync_base_cell_mask(c, "sn05_b05/pieces/sn-w05-rock-snow-boulder.png")
    return c


def build_rock_snow_boulder_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Broad 3-tiered anvil plateau boulder with overhanging front ledge & small hanging icicles."""
    c = MaterialCanvas(48, 48, ramps)

    # Wide flat anvil-like upper plateau spanning across top row of 3 cells
    sculpt_rock_lobe(c, 4, 6, 39, 10, 14, "ibushi", sec_mat="stone", tt=5, ft=3, seed=211)
    # 3 distinct stepped lower rock shelves (left buttress, overhanging center prow, right slab)
    sculpt_rock_lobe(c, 3, 21, 14, 6, 15, "stone", sec_mat="pavement", tt=5, ft=3, seed=223)
    sculpt_rock_lobe(c, 31, 20, 14, 6, 15, "kuro", sec_mat="pavement", tt=4, ft=2, seed=233)
    sculpt_rock_lobe(c, 13, 18, 22, 8, 16, "stone", sec_mat="ibushi", tt=5, ft=3, seed=241)
    sculpt_rock_lobe(c, 17, 34, 15, 4, 5, "pavement", sec_mat="kuro", tt=4, ft=2, seed=251)

    # Horizontal strata seams & 2 chunky crystalline icicles dripping under the center overhang!
    c.R(15, 27, 18, 2, "kuro", 0)
    c.R(6, 30, 8, 2, "kuro", 1)
    c.R(18, 26, 2, 6, "glass", 5)
    c.R(27, 26, 2, 5, "glass", 4)
    c.P(19, 29, "blue", 4)
    c.P(28, 28, "blue", 3)

    # Sweeping plateau snow blanket + side drifts + moss cushion on left ledge
    paint_snow_cap(c, 5, 4, 37, 9, lobes=((2, 8, 4), (13, 8, 3), (24, 8, 4)), seed=263)
    paint_snow_cap(c, 14, 17, 20, 6, lobes=((2, 6, 3), (11, 6, 3)), seed=271)
    paint_lichen_patch(c, 5, 22, 8, 4, mat="moss", bright=True, seed=277)
    paint_snow_cap(c, 32, 34, 10, 4, lobes=((2, 5, 2),), seed=283)

    polish_solid(c, protect_mats={"glass", "blue"})
    paint_foot_shadow(c, 4, 42, 40, h=2, seed=293)
    sync_base_cell_mask(c, "sn05_b05/pieces/sn-w05-rock-snow-boulder.png")
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 3 & 4. sn-w05-log-snow-hollow-v2 & -v3 (48x32)
# ─────────────────────────────────────────────────────────────────────────────


def build_log_snow_hollow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Curved fallen cedar log with front-left hollow opening, mid-spine upright snow snag & right root flare."""
    c = MaterialCanvas(48, 32, ramps)

    # Trunk curving slightly from front-left hollow mouth (x=8) to splayed root flare on right (x=44)
    for col in range(9, 44):
        u = (col - 9) / 34.0
        yc = int(round(19 - u * 2.5))
        ry = 7 if col < 37 else 8
        for dy in range(-ry, ry + 1):
            py = yc + dy
            ny = dy / float(ry)
            bx, by = col // 4, py // 2
            bv = (h32(bx, by, 311) % 3) - 1
            if ny < -0.32:
                c.P(col, py, "cedar", max(2, min(5, 4 + bv)))
            elif ny < 0.28:
                c.P(col, py, "wood", max(1, min(5, 3 + bv)))
            elif ny < 0.74:
                c.P(col, py, "darkwood", max(1, min(4, 2 + bv)))
            else:
                c.P(col, py, "darkwood", 0)

    # Upright broken mid-spine branch snag (x=25..31, y=3..12) + right root toes (occupies all 6 cells!)
    thick_limb(c, [(27, 13, 5), (28, 7, 4), (30, 4, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(40, 15, 5), (44, 10, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(41, 21, 5), (45, 25, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0)

    # Non-mirrored 3/4 top-left-lit hollow opening on front-left end (cx=9, cy=19, rx=6, ry=7)
    for dy in range(-7, 8):
        for dx in range(-6, 7):
            nx, ny = dx / 6.0, dy / 7.0
            d2 = nx * nx + ny * ny
            px, py = 9 + dx, 19 + dy
            if d2 <= 1.05:
                if d2 >= 0.56:
                    # Top-left 45-deg sunlit sapwood rim (left/top bright cha 6, bottom/right floorwood 3!)
                    lit_rim = (-0.65 * nx - 0.72 * ny) > -0.05
                    c.P(px, py, "cha" if lit_rim else "floorwood", 6 if lit_rim else 3)
                else:
                    if ny > 0.25:
                        c.P(px, py, "straw" if dx < 1 else "earth", 4 if dy > 2 else 2)
                    else:
                        c.P(px, py, "darkwood", 1 if dx < 0 else 2)

    paint_lichen_patch(c, 19, 20, 8, 4, mat="moss", bright=True, seed=331)
    paint_snow_cap(c, 7, 7, 20, 7, lobes=((2, 6, 3), (10, 7, 4)), seed=347)
    paint_snow_cap(c, 29, 6, 15, 6, lobes=((2, 6, 3), (9, 4, 2)), seed=359)
    paint_snow_cap(c, 26, 2, 6, 3, lobes=((1, 3, 2),), seed=367)

    polish_solid(c)
    paint_foot_shadow(c, 4, 27, 41, h=2, seed=373)
    sync_base_cell_mask(c, "sn05_b05/pieces/sn-w05-log-snow-hollow.png")
    return c


def build_log_snow_hollow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Split-bark hollow nurse log with breached central skylight cavity, amber bracket fungi & two snow pillows."""
    c = MaterialCanvas(48, 32, ramps)

    # Heavy horizontal nurse log spanning x=3..44, y=9..26 with forked left root buttress
    thick_limb(c, [(9, 13, 5), (4, 8, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(8, 21, 5), (3, 25, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    for col in range(6, 41):
        yc = 18
        ry = 7
        for dy in range(-ry, ry + 1):
            py = yc + dy
            ny = dy / float(ry)
            bv = (h32(col // 3, py // 2, 401) % 3) - 1
            if ny < -0.32:
                c.P(col, py, "cedar", max(2, min(5, 4 + bv)))
            elif ny < 0.28:
                c.P(col, py, "wood", max(1, min(5, 3 + bv)))
            elif ny < 0.74:
                c.P(col, py, "darkwood", max(1, min(4, 2 + bv)))
            else:
                c.P(col, py, "darkwood", 0)

    # Breached mid-log oval splintered skylight hollow (cx=23, cy=16, rx=5, ry=3.5) + right hollow end
    for dy in range(-4, 5):
        for dx in range(-6, 7):
            d2 = (dx / 5.5) ** 2 + (dy / 3.5) ** 2
            if d2 <= 1.05:
                px, py = 23 + dx, 16 + dy
                if d2 >= 0.56:
                    c.P(px, py, "cha" if (dx + dy) < 0 else "floorwood", 5 if dy <= 0 else 3)
                else:
                    c.P(px, py, "straw" if dy >= 1 else "darkwood", 4 if dy >= 1 else 1)

    for dy in range(-6, 7):
        for dx in range(-5, 6):
            nx, ny = dx / 5.0, dy / 6.0
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                px, py = 40 + dx, 18 + dy
                if d2 >= 0.54:
                    lit_rim = (-0.6 * nx - 0.7 * ny) > 0.0
                    c.P(px, py, "cha" if lit_rim else "floorwood", 6 if lit_rim else 3)
                else:
                    c.P(px, py, "earth" if ny > 0.2 else "darkwood", 3 if ny > 0.2 else 1)

    # Warm amber shelf fungi on front bark + two distinct separated snow drift cushions
    c.R(12, 20, 5, 2, "orange", 5)
    c.R(13, 20, 2, 1, "yellow", 4)
    c.R(29, 21, 5, 2, "orange", 4)
    paint_lichen_patch(c, 16, 22, 8, 4, mat="midori", bright=True, seed=419)

    paint_snow_cap(c, 4, 6, 16, 7, lobes=((2, 6, 3), (9, 5, 3)), seed=431)
    paint_snow_cap(c, 27, 7, 16, 6, lobes=((2, 6, 3), (9, 5, 2)), seed=443)

    polish_solid(c, protect_mats={"orange", "yellow"})
    paint_foot_shadow(c, 4, 27, 41, h=2, seed=457)
    sync_base_cell_mask(c, "sn05_b05/pieces/sn-w05-log-snow-hollow.png")
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 5 & 6. sn-w05-flora-reindeer-moss-mat-v2 & -v3 (32x32, decal=True)
# ─────────────────────────────────────────────────────────────────────────────


def paint_lichen_puff(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    primary: str = "midori",
    secondary: str = "moss",
    seed: int = 1,
) -> None:
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            wob = ((h32((cx + dx) // 2, (cy + dy) // 2, seed) % 5) - 2) * 0.09
            if nx * nx + ny * ny + wob > 1.0:
                continue
            px, py = cx + dx, cy + dy
            bx, by = (px + seed) // 2, (py + seed) // 2
            v = h32(bx, by, seed + 17) % 5
            lit = -0.52 * nx - 0.72 * ny + (v - 2) * 0.12
            if ny > 0.58:
                c.P(px, py, secondary, 0 if nx > 0.2 else 1)
            elif lit > 0.45:
                c.P(px, py, "straw" if v == 4 else primary, 4 if v == 4 else 6)
            elif lit > 0.12:
                c.P(px, py, primary if v != 0 else secondary, 5 if v != 0 else 4)
            elif lit > -0.25:
                c.P(px, py, secondary if v % 2 == 0 else primary, 3)
            else:
                c.P(px, py, secondary, 2)


def build_flora_reindeer_moss_mat_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Sweeping crescent arc of reindeer lichen puffs hugging a small frosted slate pebble."""
    c = MaterialCanvas(32, 32, ramps)

    paint_lichen_puff(c, 7, 10, 5, 4, primary="moss", secondary="midori", seed=503)
    paint_lichen_puff(c, 11, 18, 6, 4, primary="midori", secondary="moss", seed=509)
    paint_lichen_puff(c, 19, 23, 6, 4, primary="moss", secondary="midori", seed=521)
    paint_lichen_puff(c, 24, 17, 5, 4, primary="midori", secondary="moss", seed=523)
    paint_lichen_puff(c, 22, 8, 5, 4, primary="midori", secondary="moss", seed=541)

    # Small flat cold-slate cobble nestled inside the crescent curve + snow dust
    stamp_cluster(c, 14, 10, 6, 4, "stone", 4)
    c.HL(15, 13, 4, "kuro", 1)
    c.R(14, 10, 3, 2, "coolwhite", 5)
    c.R(14, 10, 2, 1, "white", 6)
    c.R(9, 16, 3, 2, "coolwhite", 5)

    polish_decal(c, protect_mats={"white"})
    sync_base_cell_mask(c, "sn05_b08/pieces/sn-w05-flora-reindeer-moss-mat.png")
    return c


def build_flora_reindeer_moss_mat_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Asymmetric 4-island reindeer lichen scatter with double lower-left cushion & crimson berry sprig."""
    c = MaterialCanvas(32, 32, ramps)

    paint_lichen_puff(c, 9, 21, 6, 5, primary="midori", secondary="moss", seed=601)
    paint_lichen_puff(c, 15, 24, 5, 3, primary="moss", secondary="midori", seed=607)
    paint_lichen_puff(c, 22, 10, 6, 5, primary="midori", secondary="moss", seed=613)
    paint_lichen_puff(c, 8, 8, 5, 4, primary="moss", secondary="midori", seed=619)
    paint_lichen_puff(c, 24, 23, 5, 3, primary="midori", secondary="moss", seed=631)

    # Hardy winter lingonberry accent & snow crumbs
    c.R(10, 19, 2, 2, "red", 4)
    c.R(20, 8, 3, 2, "coolwhite", 5)
    c.R(20, 8, 2, 1, "white", 6)
    c.R(7, 6, 3, 2, "coolwhite", 4)

    polish_decal(c, protect_mats={"red", "white"})
    sync_base_cell_mask(c, "sn05_b08/pieces/sn-w05-flora-reindeer-moss-mat.png")
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 7 & 8. sn-w05-water-ice-puddle-v2 & -v3 (32x32, decal=True)
# ─────────────────────────────────────────────────────────────────────────────


def paint_ice_pool_lobe(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, *, seed: int = 1) -> None:
    for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            nx = (x + 0.5 - cx) / rx
            ny = (y + 0.5 - cy) / ry
            wob = ((h32(x // 2, y // 2, seed) % 5) - 2) * 0.08
            d = math.sqrt(max(0.0, nx * nx + ny * ny + wob))
            if d > 1.0:
                continue
            bx, by = (x + seed) // 3, (y + seed) // 2
            v = h32(bx, by, seed + 29) % 4
            if d > 0.78:
                sun = (nx + ny < 0.1)
                c.P(x, y, "white" if (sun and v != 0) else "coolwhite", 6 if sun else (4 if v < 2 else 3))
            elif d > 0.63:
                c.P(x, y, "glass" if v % 2 == 0 else "teal", 5 if ny < 0 else 4)
            else:
                if v == 0:
                    c.P(x, y, "teal", 4)
                elif v == 1:
                    c.P(x, y, "blue", 4)
                elif v == 2:
                    c.P(x, y, "blue", 3)
                else:
                    c.P(x, y, "blue", 2 if d < 0.35 else 3)


def build_water_ice_puddle_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Diagonal L-curved meltwater rill from upper-right to lower-left with emergent snow cobble."""
    c = MaterialCanvas(32, 32, ramps)

    paint_ice_pool_lobe(c, 21.5, 10.5, 7.8, 6.2, seed=701)
    paint_ice_pool_lobe(c, 15.5, 17.0, 7.8, 6.0, seed=709)
    paint_ice_pool_lobe(c, 9.5, 22.5, 7.2, 5.5, seed=719)

    # Re-carve seamless interior blue/teal meltwater channel across all 3 overlapping lobes (zero internal white rings!)
    sub_centers = ((21.5, 10.5, 5.0, 3.9), (15.5, 17.0, 5.2, 4.0), (9.5, 22.5, 4.6, 3.5), (18.5, 13.8, 4.6, 3.6), (12.5, 19.8, 4.6, 3.6))
    for y in range(6, 28):
        for x in range(4, 28):
            if any(((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0 for cx, cy, rx, ry in sub_centers):
                v = h32(x // 3, y // 2, 733) % 4
                c.P(x, y, "teal" if v == 0 else "blue", 4 if v in (0, 1) else (3 if v == 2 else 2))

    # Small snow-topped slate cobble sitting in upper-left quadrant (occupies cell (0,0)!)
    stamp_cluster(c, 5, 7, 7, 5, "stone", 4)
    c.HL(6, 11, 5, "kuro", 1)
    c.R(5, 6, 5, 2, "coolwhite", 5)
    c.R(6, 6, 3, 1, "white", 6)

    c.R(19, 10, 4, 2, "coolwhite", 5)
    c.R(9, 22, 3, 2, "blue", 0)

    polish_decal(c, protect_mats={"blue", "teal", "white"})
    sync_base_cell_mask(c, "sn05_b08/pieces/sn-w05-water-ice-puddle.png")
    return c


def build_water_ice_puddle_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Twin separated meltwater thaw pockets bridged by frosted rime ice & floating ice shard."""
    c = MaterialCanvas(32, 32, ramps)

    # Larger triangular-oval thaw pool spanning left & lower-right + distinct circular upper-right pocket
    paint_ice_pool_lobe(c, 11.5, 17.0, 8.8, 7.8, seed=809)
    paint_ice_pool_lobe(c, 20.5, 22.5, 7.2, 5.5, seed=821)
    paint_ice_pool_lobe(c, 22.5, 8.5, 6.2, 5.0, seed=829)
    paint_ice_pool_lobe(c, 8.5, 8.5, 5.2, 4.2, seed=839)

    # Unify lower-left water basin & place a crisp 3x2 floating white ice floe shard inside
    for y in range(14, 22):
        for x in range(8, 17):
            if ((x - 12.0) / 4.8) ** 2 + ((y - 17.5) / 4.2) ** 2 <= 1.0:
                v = h32(x // 2, y // 2, 853) % 3
                c.P(x, y, "teal" if v == 0 else "blue", 4 if v != 2 else 2)
    c.R(11, 16, 3, 2, "white", 6)
    c.R(13, 18, 3, 2, "blue", 0)
    c.R(21, 8, 3, 2, "teal", 5)

    polish_decal(c, protect_mats={"blue", "teal", "white"})
    sync_base_cell_mask(c, "sn05_b08/pieces/sn-w05-water-ice-puddle.png")
    return c


TARGETS = (
    ("sn-w05-rock-snow-boulder-v2", build_rock_snow_boulder_v2, False),
    ("sn-w05-rock-snow-boulder-v3", build_rock_snow_boulder_v3, False),
    ("sn-w05-log-snow-hollow-v2", build_log_snow_hollow_v2, False),
    ("sn-w05-log-snow-hollow-v3", build_log_snow_hollow_v3, False),
    ("sn-w05-flora-reindeer-moss-mat-v2", build_flora_reindeer_moss_mat_v2, True),
    ("sn-w05-flora-reindeer-moss-mat-v3", build_flora_reindeer_moss_mat_v3, True),
    ("sn-w05-water-ice-puddle-v2", build_water_ice_puddle_v2, True),
    ("sn-w05-water-ice-puddle-v3", build_water_ice_puddle_v3, True),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder, is_decal in TARGETS:
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        opaque = sum(1 for y in range(canvas.h) for x in range(canvas.w) if canvas.on(x, y))
        trans_pct = 100.0 * (1.0 - opaque / (canvas.w * canvas.h))
        extra = f", transparent={trans_pct:.1f}%" if is_decal else ""
        print(f"Generated {out_path} ({canvas.w}x{canvas.h}{extra})")


if __name__ == "__main__":
    main()
