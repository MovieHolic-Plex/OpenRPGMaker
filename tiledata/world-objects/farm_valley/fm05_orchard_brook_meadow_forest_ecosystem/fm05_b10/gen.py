#!/usr/bin/env python3
"""FM05 fm05_b10 generator: 8 Distinct Non-Mirrored Sibling Variants (-v2/-v3) of fm05_b05 & fm05_b08 Props/Decals.

Sprites (8):
  - fm-w05-rock-pasture-boulder-v2    (48x32, 3x2, formClass=B) -> base fm05_b05/pieces/fm-w05-rock-pasture-boulder.png
  - fm-w05-rock-pasture-boulder-v3    (48x32, 3x2, formClass=B) -> base fm05_b05/pieces/fm-w05-rock-pasture-boulder.png
  - fm-w05-log-oyster-mushroom-v2     (48x32, 3x2, formClass=B) -> base fm05_b05/pieces/fm-w05-log-oyster-mushroom.png
  - fm-w05-log-oyster-mushroom-v3     (48x32, 3x2, formClass=B) -> base fm05_b05/pieces/fm-w05-log-oyster-mushroom.png
  - fm-w05-flora-clover-daisy-mat-v2  (32x32, 2x2, formClass=C, decal=True) -> base fm05_b08/pieces/fm-w05-flora-clover-daisy-mat.png
  - fm-w05-flora-clover-daisy-mat-v3  (32x32, 2x2, formClass=C, decal=True) -> base fm05_b08/pieces/fm-w05-flora-clover-daisy-mat.png
  - fm-w05-flora-blossom-petal-mat-v2 (32x32, 2x2, formClass=C, decal=True) -> base fm05_b08/pieces/fm-w05-flora-blossom-petal-mat.png
  - fm-w05-flora-blossom-petal-mat-v3 (32x32, 2x2, formClass=C, decal=True) -> base fm05_b08/pieces/fm-w05-flora-blossom-petal-mat.png
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
PACK_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TILE = 16


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2x2 chamfered cluster block."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 2-5px 3D bough or root with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.34:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_rock_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    warm_mat: str | None = None,
    tt: int = 5,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a faceted 3/4 fieldstone boulder lobe with clear horizontal top plane & bevel."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset_l = 2 if (dy == 0 and w >= 8) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        inset_r = 2 if (dy == 0 and w >= 7) else (1 if (dy == 1 and w >= 9) else 0)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + dy
            use_warm = warm_mat is not None and (h32(wx // 4, wy // 2, seed + 5) % 4 == 0)
            m_cur = warm_mat if use_warm else mat
            tb = min(c.ramp_len(m_cur) - 2, tt)
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 13, scale=3, amt=0.32)
            c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))

    if w >= 6 and top_h >= 3:
        stamp_pad(c, x + 2, y + 1, max(3, (w * 2) // 5), max(2, top_h // 2), mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        base_t = sh if dy >= front_h - 2 else ft
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + top_h + dy
            rt_bias = -1 if dx >= (w * 2) // 3 else 0
            use_warm = warm_mat is not None and (h32(wx // 4, wy // 3, seed + 29) % 4 == 0)
            m_cur = warm_mat if use_warm else mat
            tb = max(1, min(c.ramp_len(m_cur) - 2, base_t + rt_bias))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 37, scale=3, amt=0.34)
            c.P(wx, wy, m_cur, max(0, min(c.ramp_len(m_cur) - 1, t)))

    if front_h >= 2:
        c.HL(x + 1, y + top_h, max(2, w - 2), mat, sh)
        rw = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw):
                px, py = x + w - rw - 1 + dx, y + top_h + dy
                if c.on(px, py):
                    c.P(px, py, mat, dp if (dx + dy) % 3 != 0 else sh)


def paint_moss_blanket(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a thick 3/4 velvet moss cushion with multi-tone 3px clusters and overhang shadow."""
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            mat = "foliage" if (h32(wx // 3, wy // 2, seed) % 3 == 0) else "moss"
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 2)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 11, scale=3, amt=0.30)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, "moss", 5)
    for dx in range(1, max(3, w - 1)):
        if c.on(x + dx, y + h):
            c.P(x + dx, y + h, "foliage", 1 if (dx // 3) % 2 == 0 else 2)


def paint_daisy_34(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a crisp 4x4 3/4 white-and-yellow meadow daisy."""
    c.HL(x + 1, y, 2, "white", 6)
    c.P(x, y + 1, "white", 6)
    c.HL(x + 1, y + 1, 2, "yellow", 5)
    c.P(x + 3, y + 1, "cream", 5)
    c.P(x, y + 2, "cream", 5)
    c.P(x + 1, y + 2, "orange", 4)
    c.HL(x + 2, y + 2, 2, "cream", 4)
    c.HL(x + 1, y + 3, 2, "cream", 3)


def paint_oyster_cluster(c: MaterialCanvas, x: int, y: int, w: int, *, tan_tint: bool = False) -> None:
    """Paint a tiered 3/4 fan-shaped oyster mushroom shelf cluster (cream/kinari/straw/cedar)."""
    cap_mat = "straw" if tan_tint else "cream"
    top_t = 5 if tan_tint else 6
    c.HL(x + 1, y, max(2, w - 2), cap_mat, top_t)
    c.HL(x, y + 1, max(3, w - 1), cap_mat, top_t - 1)
    c.P(x + w - 1, y + 1, "kinari", 4)
    c.HL(x, y + 2, max(2, w // 2), "kinari", 4)
    c.HL(x + w // 2, y + 2, max(2, w - w // 2), "cedar", 5)
    c.HL(x + 1, y + 3, max(2, w - 2), "cedar", 3)
    if c.on(x + 1, y + 4):
        c.HL(x + 1, y + 4, max(2, w - 2), "wood", 1)


def paint_spans_clustered(
    c: MaterialCanvas,
    x_off: int,
    y_off: int,
    spans: list[tuple[int, int]],
    mat_a: str,
    mat_b: str,
    base_t: int,
    *,
    seed: int = 1,
) -> None:
    """Paint an organic ground decal patch using 2-4px clusters."""
    h = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        for dx in range(x0, x1 + 1):
            wx, wy = x_off + dx, y_off + dy
            mat = mat_b if (h32(wx // 3, wy // 2, seed) % 3 == 0) else mat_a
            n = c.ramp_len(mat)
            tb = max(1, min(n - 2, base_t + (1 if dy == 0 else (-1 if dy == h - 1 else 0))))
            _, t = tex_cluster(wx, wy, mat, tb, s=seed + 13, scale=3, amt=0.38)
            c.P(wx, wy, mat, max(0, min(n - 1, t)))


def paint_clover_trefoil(c: MaterialCanvas, x: int, y: int, *, four_leaf: bool = False) -> None:
    """Paint a crisp 3/4 three-leaf or four-leaf clover cluster (~7x6 px)."""
    c.HL(x + 1, y, 2, "green", 5)
    c.HL(x, y + 1, 3, "green", 4)
    c.HL(x + 4, y, 2, "foliage", 6)
    c.HL(x + 4, y + 1, 3, "foliage", 4)
    c.HL(x + 2, y + 2, 3, "foliage", 2)
    if four_leaf:
        c.HL(x + 1, y + 3, 2, "green", 4)
        c.HL(x + 4, y + 3, 2, "moss", 4)
        c.HL(x + 1, y + 4, 2, "foliage", 2)
        c.HL(x + 4, y + 4, 2, "foliage", 1)
    else:
        c.HL(x + 2, y + 3, 3, "moss", 5)
        c.HL(x + 1, y + 4, 5, "foliage", 3)
        c.HL(x + 2, y + 5, 3, "foliage", 1)


def paint_orchard_blossom(c: MaterialCanvas, x: int, y: int, *, white_tint: bool = False) -> None:
    """Paint a fallen 4x4 5-petal pink/white orchard blossom."""
    hi_m = "white" if white_tint else "pink"
    lo_m = "pink" if white_tint else "red"
    c.HL(x + 1, y, 2, hi_m, 6 if white_tint else 5)
    c.P(x, y + 1, hi_m, 5)
    c.HL(x + 1, y + 1, 2, "yellow", 5)
    c.P(x + 3, y + 1, "pink", 4)
    c.HL(x, y + 2, 2, "pink", 4)
    c.HL(x + 2, y + 2, 2, lo_m, 3)
    c.HL(x + 1, y + 3, 2, lo_m, 2)


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque shadow modulated across ink/pavement tones."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 4 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("ink", 1) if band == 1 else ("pavement", 0))
                c.P(px, py, mat, tone)


def polish_canvas(c: MaterialCanvas, *, decal: bool = False) -> None:
    """Remove 1px isolated speckles and apply directional sel-out for solid props."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    if decal:
        return

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cy_mid = c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if dn_e or (rt_e and not up_e and y >= cy_mid):
                floor_t = 1 if (x // 3) % 2 == 0 else 0
                c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))


def enforce_base_cell_mask(c: MaterialCanvas, base_rel_path: str) -> None:
    """Clear any 16x16 cell that is empty in basePng and verify occupied cell mask compatibility."""
    base_path = PACK_ROOT / base_rel_path
    if not base_path.is_file():
        raise FileNotFoundError(f"Missing required basePng: {base_path}")
    with Image.open(base_path) as bim:
        rgba = bim.convert("RGBA")
        if rgba.size != (c.w, c.h):
            raise ValueError(f"Size mismatch vs {base_rel_path}: {c.w}x{c.h} != {rgba.size}")
        alpha = rgba.getchannel("A")
        tw, th = c.w // TILE, c.h // TILE
        base_occ: set[tuple[int, int]] = set()
        for ry in range(th):
            for rx in range(tw):
                cell_box = (rx * TILE, ry * TILE, (rx + 1) * TILE, (ry + 1) * TILE)
                if alpha.crop(cell_box).getbbox() is not None:
                    base_occ.add((rx, ry))
                else:
                    c.R(rx * TILE, ry * TILE, TILE, TILE, None)

        var_occ: set[tuple[int, int]] = set()
        for ry in range(th):
            for rx in range(tw):
                if any(c.on(rx * TILE + dx, ry * TILE + dy) for dy in range(TILE) for dx in range(TILE)):
                    var_occ.add((rx, ry))
        if var_occ != base_occ:
            raise ValueError(f"Occupied 16x16 cell mask {sorted(var_occ)} != basePng {sorted(base_occ)}")


def build_rock_pasture_boulder_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-shouldered fieldstone boulder pair with saddle moss & 5 daisies (distinct from base)."""
    c = MaterialCanvas(48, 32, ramps)

    # Broad tabular left boulder + stepped right ledge + central keystone cobble
    sculpt_rock_34(c, 3, 4, 21, 8, 12, "stone", warm_mat="earth", tt=5, ft=3, seed=101)
    sculpt_rock_34(c, 23, 6, 21, 7, 12, "flagstone", warm_mat="soil", tt=4, ft=2, seed=113)
    c.R(22, 12, 2, 10, "pavement", 0)  # deep vertical joint between twin shoulders
    sculpt_rock_34(c, 16, 17, 16, 4, 6, "stone", warm_mat="soil", tt=4, ft=2, seed=127)
    sculpt_rock_34(c, 5, 19, 11, 4, 5, "flagstone", warm_mat="earth", tt=4, ft=2, seed=139)

    # Saddle & shoulder moss blankets
    paint_moss_blanket(c, 6, 3, 13, 5, seed=149)
    paint_moss_blanket(c, 19, 6, 15, 6, seed=157)
    paint_moss_blanket(c, 34, 18, 9, 5, seed=163)

    # 5 meadow daisies in distinct clusters
    for dx, dy in ((9, 3), (23, 6), (29, 8), (8, 21), (36, 19)):
        paint_daisy_34(c, dx, dy)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 26, 13, h=2, seed=11)
    clustered_foot_shadow(c, 16, 27, 17, h=2, seed=15)
    clustered_foot_shadow(c, 32, 25, 12, h=2, seed=19)
    enforce_base_cell_mask(c, "fm05_b05/pieces/fm-w05-rock-pasture-boulder.png")
    return c


def build_rock_pasture_boulder_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Terraced right-peaking three-stone pasture outcrop with left floral shelf (distinct from base & v2)."""
    c = MaterialCanvas(48, 32, ramps)

    # High broad right-center table boulder + wide lower-left mossy terrace slab + front cobbles
    sculpt_rock_34(c, 18, 3, 25, 8, 13, "stone", warm_mat="earth", tt=5, ft=3, seed=211)
    sculpt_rock_34(c, 3, 9, 19, 7, 10, "flagstone", warm_mat="soil", tt=5, ft=2, seed=223)
    c.R(19, 11, 2, 10, "flagstone", 0)
    sculpt_rock_34(c, 8, 19, 15, 4, 5, "stone", warm_mat="earth", tt=4, ft=2, seed=239)
    sculpt_rock_34(c, 27, 18, 16, 4, 6, "flagstone", warm_mat="soil", tt=4, ft=2, seed=251)

    # Diagonal moss cushions flowing from upper-right crest onto left terrace
    paint_moss_blanket(c, 22, 3, 16, 5, seed=263)
    paint_moss_blanket(c, 5, 8, 14, 6, seed=271)
    paint_moss_blanket(c, 24, 21, 9, 4, seed=281)

    # 4 meadow daisies blooming along left terrace & upper crest
    for dx, dy in ((7, 9), (13, 10), (27, 3), (26, 21)):
        paint_daisy_34(c, dx, dy)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 25, 9, h=2, seed=21)
    clustered_foot_shadow(c, 9, 27, 16, h=2, seed=25)
    clustered_foot_shadow(c, 26, 27, 17, h=2, seed=29)
    enforce_base_cell_mask(c, "fm05_b05/pieces/fm-w05-rock-pasture-boulder.png")
    return c


def build_log_oyster_mushroom_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Forked fallen oak log with left-front sawn heartwood face & right forked limbs (non-mirrored top-left light)."""
    c = MaterialCanvas(48, 32, ramps)

    # Upper-left moss/fern cushion + upper-right forked bough occupying (2,0)
    stamp_pad(c, 8, 6, 8, 4, "foliage", 3)
    thick_limb(c, [(29, 13, 6), (36, 8, 5), (43, 5, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    c.R(42, 4, 3, 3, "straw", 4)
    thick_limb(c, [(31, 19, 6), (39, 22, 5), (45, 25, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Main 3/4 oak trunk body (x=7..37) sloping slightly up-right with clear 6px horizontal top bark plane
    for x in range(7, 38):
        y0 = 11 - (x - 7) // 16
        for dy in range(6):
            py = y0 + dy
            mat = "cedar" if ((x // 4 + dy // 2) % 3 != 0) else "floorwood"
            base = 4 if dy == 0 else (5 if dy == 5 else 4 + (1 if dy <= 2 else 0))
            _, t = tex_cluster(x, py, mat, base, s=131, scale=4, amt=0.30)
            c.P(x, py, mat, max(2, min(c.ramp_len(mat) - 1, t)))
        for dy in range(6, 15):
            py = y0 + dy
            if ((x + dy // 2) // 4) % 4 == 0 and dy in (8, 11, 13):
                c.P(x, py, "darkwood", 1 if dy < 13 else 0)
            else:
                bw = 3 if dy <= 8 else (2 if dy <= 11 else 1)
                _, t = tex_cluster(x, py, "wood", bw, s=149, scale=4, amt=0.32)
                c.P(x, py, "wood", max(0, min(5, t)))

    # Oval 3/4 sawn heartwood cross-section on LEFT end (x=3..10, y=11..26), lit from top-left!
    for y in range(11, 27):
        for x in range(3, 11):
            dx = (x - 6.5) / 3.8
            dy = (y - 18.5) / 7.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.76:
                    c.P(x, y, "cedar" if dx < 0 else "wood", 4 if dx < 0 else 2)
                elif 0.34 <= d <= 0.54:
                    c.P(x, y, "cha", 6 if dy < 0 else 4)
                elif d < 0.14:
                    c.P(x, y, "wood", 2)
                else:
                    c.P(x, y, "straw", 5 if (dx < 0 and dy < 0) else 4)

    # Moss blankets & cascading fan-shaped cream/tan oyster mushroom shelves
    paint_moss_blanket(c, 15, 9, 14, 5, seed=167)
    paint_moss_blanket(c, 32, 16, 9, 4, seed=179)

    paint_oyster_cluster(c, 12, 9, 6, tan_tint=True)
    paint_oyster_cluster(c, 25, 8, 7, tan_tint=False)
    paint_oyster_cluster(c, 14, 16, 7, tan_tint=False)
    paint_oyster_cluster(c, 19, 19, 6, tan_tint=True)
    paint_oyster_cluster(c, 27, 15, 7, tan_tint=False)
    paint_oyster_cluster(c, 35, 11, 6, tan_tint=True)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 26, 33, h=2, seed=13)
    clustered_foot_shadow(c, 35, 25, 10, h=2, seed=17)
    enforce_base_cell_mask(c, "fm05_b05/pieces/fm-w05-log-oyster-mushroom.png")
    return c


def build_log_oyster_mushroom_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Split hollow nurse-log with exposed top heartwood trough + front mossy branch billet & oyster rosettes."""
    c = MaterialCanvas(48, 32, ramps)

    # Upper-left & upper-right gnarly root/bough stubs ensuring rich 6-cell silhouette
    thick_limb(c, [(10, 12, 5), (6, 7, 4), (3, 5, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 12, 5), (41, 8, 4), (44, 6, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Wide split nurse-log cylinder (x=4..43, y=9..24) with 6px 3/4 top plane & exposed golden heartwood split
    for x in range(4, 44):
        y0 = 9 + (1 if 18 <= x <= 32 else 0)
        for dy in range(6):
            py = y0 + dy
            if 15 <= x <= 31 and 2 <= dy <= 4:
                # Exposed split heartwood trough along top plane!
                c.P(x, py, "straw" if dy == 4 else "cha", 5 if dy == 4 else (3 if dy == 2 else 4))
            else:
                mat = "cedar" if ((x // 5 + dy) % 2 == 0) else "floorwood"
                _, t = tex_cluster(x, py, mat, 4 if dy < 5 else 5, s=211, scale=3, amt=0.30)
                c.P(x, py, mat, max(2, min(c.ramp_len(mat) - 1, t)))
        for dy in range(6, 15):
            py = y0 + dy
            if ((x + dy) // 4) % 4 == 0 and dy in (8, 10, 13):
                c.P(x, py, "darkwood", 1 if dy < 13 else 0)
            else:
                bw = 3 if dy <= 8 else (2 if dy <= 11 else 1)
                _, t = tex_cluster(x, py, "wood", bw, s=229, scale=4, amt=0.32)
                c.P(x, py, "wood", max(0, min(5, t)))

    # Companion detached mossy oak billet resting in front-right (x=26..44, y=20..27)
    c.box3(26, 20, 18, 3, 4, "wood", tt=4, ft=2, seed=241)
    c.R(42, 21, 3, 5, "straw", 4)

    # Lush moss pads & 7 prolific oyster mushroom rosettes
    paint_moss_blanket(c, 6, 8, 10, 5, seed=257)
    paint_moss_blanket(c, 32, 9, 10, 5, seed=269)
    paint_moss_blanket(c, 8, 22, 9, 4, seed=277)

    paint_oyster_cluster(c, 14, 7, 6, tan_tint=False)
    paint_oyster_cluster(c, 23, 8, 7, tan_tint=True)
    paint_oyster_cluster(c, 8, 15, 7, tan_tint=False)
    paint_oyster_cluster(c, 17, 16, 7, tan_tint=True)
    paint_oyster_cluster(c, 21, 19, 6, tan_tint=False)
    paint_oyster_cluster(c, 33, 14, 7, tan_tint=False)
    paint_oyster_cluster(c, 30, 21, 6, tan_tint=True)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 25, 23, h=2, seed=23)
    clustered_foot_shadow(c, 26, 27, 19, h=2, seed=27)
    enforce_base_cell_mask(c, "fm05_b05/pieces/fm-w05-log-oyster-mushroom.png")
    return c


def build_flora_clover_daisy_mat_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Crescent-wreath clover & daisy decal around open meadow hollow (>=35% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    patches = (
        (3, 2, [(2, 10), (0, 12), (0, 12), (0, 11), (1, 10), (3, 8)], 103),
        (17, 4, [(2, 9), (0, 11), (0, 12), (1, 11), (2, 9), (4, 8)], 117),
        (2, 11, [(2, 8), (0, 10), (0, 10), (0, 10), (1, 9), (3, 7)], 131),
        (5, 20, [(2, 11), (0, 13), (0, 14), (0, 13), (1, 12), (3, 10)], 149),
        (19, 17, [(2, 8), (0, 10), (0, 10), (0, 10), (1, 9), (3, 7)], 163),
    )
    for px, py, spans, s in patches:
        paint_spans_clustered(c, px, py, spans, "foliage", "lawn", 3, seed=s)

    paint_clover_trefoil(c, 5, 2, four_leaf=False)
    paint_clover_trefoil(c, 19, 4, four_leaf=True)
    paint_clover_trefoil(c, 3, 12, four_leaf=True)
    paint_clover_trefoil(c, 7, 20, four_leaf=False)
    paint_clover_trefoil(c, 13, 22, four_leaf=True)
    paint_clover_trefoil(c, 21, 18, four_leaf=False)

    for dx, dy in ((10, 4), (23, 6), (5, 14), (10, 22), (20, 21), (24, 17)):
        paint_daisy_34(c, dx, dy)

    polish_canvas(c, decal=True)
    enforce_base_cell_mask(c, "fm05_b08/pieces/fm-w05-flora-clover-daisy-mat.png")
    return c


def build_flora_clover_daisy_mat_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Diagonal twin-ribbon clover & daisy bouquets across all 4 quadrants (>=35% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    patches = (
        (16, 2, [(2, 10), (0, 12), (0, 13), (0, 12), (1, 11), (3, 9)], 207),
        (3, 5, [(2, 8), (0, 10), (0, 10), (1, 9), (3, 7)], 221),
        (10, 10, [(2, 10), (0, 12), (0, 12), (0, 12), (1, 11), (3, 9)], 233),
        (2, 17, [(2, 10), (0, 12), (0, 13), (0, 12), (1, 11), (2, 10), (4, 8)], 247),
        (18, 20, [(2, 8), (0, 10), (0, 10), (1, 9), (3, 7)], 261),
    )
    for px, py, spans, s in patches:
        paint_spans_clustered(c, px, py, spans, "foliage", "lawn", 3, seed=s)

    paint_clover_trefoil(c, 18, 3, four_leaf=True)
    paint_clover_trefoil(c, 23, 5, four_leaf=False)
    paint_clover_trefoil(c, 4, 6, four_leaf=False)
    paint_clover_trefoil(c, 13, 11, four_leaf=True)
    paint_clover_trefoil(c, 4, 18, four_leaf=True)
    paint_clover_trefoil(c, 9, 20, four_leaf=False)
    paint_clover_trefoil(c, 20, 21, four_leaf=False)

    for dx, dy in ((7, 6), (21, 3), (15, 12), (11, 14), (5, 21), (11, 22), (23, 22)):
        paint_daisy_34(c, dx, dy)

    polish_canvas(c, decal=True)
    enforce_base_cell_mask(c, "fm05_b08/pieces/fm-w05-flora-clover-daisy-mat.png")
    return c


def build_flora_blossom_petal_mat_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Swirling orchard breeze petal eddy decal over shifted meadow grass tufts (>=35% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    grass_tufts = (
        (4, 2, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], 109),
        (18, 5, [(2, 8), (0, 10), (0, 10), (1, 9), (3, 7)], 123),
        (3, 13, [(2, 8), (0, 10), (0, 10), (1, 9), (3, 7)], 137),
        (16, 13, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], 151),
        (8, 21, [(2, 11), (0, 13), (0, 14), (0, 13), (1, 12), (3, 10)], 167),
    )
    for gx, gy, spans, s in grass_tufts:
        paint_spans_clustered(c, gx, gy, spans, "moss", "foliage", 2, seed=s)

    petal_drifts = (
        (6, 3, 4, 2, "pink", 5),
        (10, 4, 4, 2, "white", 6),
        (20, 6, 4, 2, "cream", 6),
        (23, 8, 4, 2, "pink", 4),
        (5, 14, 4, 2, "pink", 5),
        (8, 16, 4, 2, "white", 6),
        (18, 14, 5, 2, "pink", 5),
        (22, 16, 4, 2, "rooftile", 4),
        (10, 22, 5, 2, "pink", 4),
        (15, 23, 4, 2, "white", 6),
        (12, 24, 5, 2, "cream", 6),
        (19, 22, 4, 2, "pink", 5),
    )
    for px, py, pw, ph, pmat, pt in petal_drifts:
        c.R(px, py, pw, ph, pmat, pt)

    paint_orchard_blossom(c, 8, 3, white_tint=True)
    paint_orchard_blossom(c, 21, 6, white_tint=False)
    paint_orchard_blossom(c, 6, 14, white_tint=False)
    paint_orchard_blossom(c, 19, 14, white_tint=True)
    paint_orchard_blossom(c, 13, 22, white_tint=False)

    polish_canvas(c, decal=True)
    enforce_base_cell_mask(c, "fm05_b08/pieces/fm-w05-flora-blossom-petal-mat.png")
    return c


def build_flora_blossom_petal_mat_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin diagonal windrows of fallen pink & cream orchard petals across all 4 quadrants (>=35% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    grass_tufts = (
        (2, 5, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], 213),
        (15, 2, [(2, 10), (0, 12), (0, 12), (1, 11), (3, 9)], 227),
        (9, 11, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], 241),
        (3, 19, [(2, 9), (0, 11), (0, 12), (1, 10), (3, 8)], 257),
        (17, 17, [(2, 10), (0, 12), (0, 12), (0, 11), (1, 10), (3, 8)], 271),
    )
    for gx, gy, spans, s in grass_tufts:
        paint_spans_clustered(c, gx, gy, spans, "moss", "foliage", 2, seed=s)

    petal_drifts = (
        (4, 6, 4, 2, "cream", 6),
        (8, 7, 4, 2, "pink", 5),
        (17, 3, 5, 2, "pink", 5),
        (22, 4, 4, 2, "white", 6),
        (19, 5, 4, 2, "pink", 4),
        (11, 12, 4, 2, "white", 6),
        (14, 13, 4, 2, "pink", 4),
        (5, 20, 5, 2, "pink", 5),
        (9, 22, 4, 2, "white", 6),
        (19, 18, 4, 2, "cream", 6),
        (22, 19, 5, 2, "pink", 5),
        (20, 21, 5, 2, "rooftile", 4),
    )
    for px, py, pw, ph, pmat, pt in petal_drifts:
        c.R(px, py, pw, ph, pmat, pt)

    paint_orchard_blossom(c, 5, 6, white_tint=False)
    paint_orchard_blossom(c, 19, 3, white_tint=False)
    paint_orchard_blossom(c, 12, 11, white_tint=True)
    paint_orchard_blossom(c, 7, 20, white_tint=False)
    paint_orchard_blossom(c, 21, 18, white_tint=True)
    paint_orchard_blossom(c, 24, 20, white_tint=False)

    polish_canvas(c, decal=True)
    enforce_base_cell_mask(c, "fm05_b08/pieces/fm-w05-flora-blossom-petal-mat.png")
    return c


BUILDERS = (
    ("fm-w05-rock-pasture-boulder-v2", build_rock_pasture_boulder_v2),
    ("fm-w05-rock-pasture-boulder-v3", build_rock_pasture_boulder_v3),
    ("fm-w05-log-oyster-mushroom-v2", build_log_oyster_mushroom_v2),
    ("fm-w05-log-oyster-mushroom-v3", build_log_oyster_mushroom_v3),
    ("fm-w05-flora-clover-daisy-mat-v2", build_flora_clover_daisy_mat_v2),
    ("fm-w05-flora-clover-daisy-mat-v3", build_flora_clover_daisy_mat_v3),
    ("fm-w05-flora-blossom-petal-mat-v2", build_flora_blossom_petal_mat_v2),
    ("fm-w05-flora-blossom-petal-mat-v3", build_flora_blossom_petal_mat_v3),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS:
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
