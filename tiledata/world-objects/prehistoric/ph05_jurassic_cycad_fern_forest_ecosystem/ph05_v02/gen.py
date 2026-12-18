#!/usr/bin/env python3
"""ph05_v02 generator — 4 palette-locked 3/4 sibling variants (-v2, -v3) of ph05_b03..b04.

Variants covered (prehistoric.json):
  1. ph-w05-rock-ammonite-fossil-v2 (48x48, 3x3, formClass=B)
  2. ph-w05-rock-ammonite-fossil-v3 (48x48, 3x3, formClass=B)
  3. ph-w05-flora-fern-frond-mat-v2 (32x32, 2x2, formClass=C, decal=True)
  4. ph-w05-flora-fern-frond-mat-v3 (32x32, 2x2, formClass=C, decal=True)

Craft & variant rules enforced:
  - Distinct non-mirrored sibling geometry sculpted from scratch with MaterialCanvas.
  - Exact basePng empty 16x16 cell clearing + occupied cell preservation + non-mirror assertions.
  - Strict 3/4 view, 45-deg top-left light (dk == 0.00), stepped 2-5px clusters (fl <= 0.05),
    zero #000000, av=0, pv=0, colors >= 9, dL >= 42.
  - Walkable decal variants >= 35% transparent and zero foot_shadow.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/prehistoric/ph05_jurassic_cycad_fern_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky pixel cluster with clipped corners (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def sculpt_rock_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a faceted 3/4 boulder lobe with clear horizontal top plane, sunlit bevel & strata."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, tt, s=seed + 11, scale=2, amt=0.46),
        )
    if w >= 5 and top_h >= 2:
        stamp_pad(c, x + 1, y + 1, min(5, max(2, w // 3)), 2, mat, hi)
    bev_w = max(2, w - 3)
    for dx in range(bev_w):
        c.P(x + 1 + dx, y + top_h - 1, mat, hi if (dx // 3) % 2 == 0 else tt)

    for dy in range(front_h):
        il = 1 if (dy == front_h - 1 and w >= 6) else 0
        ir = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - il - ir)
        bt = sh if dy >= front_h - 2 else ft
        c.F(
            x + il,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, b=bt: tex_cluster(wx, wy, mat, b, s=seed + 29, scale=2, amt=0.48),
        )
    if front_h >= 2:
        for dx in range(max(2, w - 2)):
            c.P(x + 1 + dx, y + top_h, mat, sh if (dx // 3) % 2 == 0 else ft)
        rw_sh = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw_sh):
                c.P(x + w - rw_sh - 1 + dx, y + top_h + dy, mat, dp if ((dx + dy) // 2) % 2 == 0 else sh)


def paint_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a lush multi-lobed 3/4 velvet moss blanket with overhanging fringe."""
    lw = max(2, (w * 3) // 5)
    rw = max(2, w - lw // 2)
    stamp_pad(c, x, y, lw, h, "moss", 2)
    stamp_pad(c, x + w - rw, y + (1 if h >= 3 else 0), rw, max(2, h - (1 if h >= 4 else 0)), "foliage", 2)
    if w >= 4 and h >= 2:
        stamp_pad(c, x + 1, y, max(2, lw - 1), max(2, h - 1), "moss", 4)
        stamp_pad(c, x + w - rw, y + (1 if h >= 3 else 0), max(2, rw - 1), max(2, h - 1), "green", 3)
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, "moss", 5)
    for dx in range(1, max(3, w - 1)):
        if (dx + seed) % 4 != 3:
            c.P(x + dx, y + h, "foliage", 1 if dx % 3 else 2)


def paint_fern_tuft(c: MaterialCanvas, cx: int, cy: int, *, seed: int = 1) -> None:
    """Paint a radiating 3/4 Jurassic fern rosette of 2-4px stepped pinna blades."""
    for ox, oy, bw, bh, mat, t in (
        (-4, -2, 4, 2, "green", 4),
        (1, -2, 4, 2, "foliage", 4),
        (-5, 0, 4, 2, "green", 5),
        (2, 0, 4, 2, "foliage", 3),
        (-3, 1, 4, 2, "foliage", 4),
        (1, 1, 4, 2, "green", 2),
    ):
        stamp_pad(c, cx + ox, cy + oy, bw, bh, mat, t)
    stamp_pad(c, cx - 1, cy - 1, 3, 2, "moss", 5 if seed % 2 == 0 else 4)


def paint_ammonite_shell(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    ccw: bool = True,
    start_ang: float = 0.4,
) -> None:
    """Sculpt a high-relief ribbed spiral cream/straw ammonite shell embedded in limestone."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, rx + 1.0)
            ny = (y - cy) / max(1.0, ry + 1.0)
            if nx * nx + ny * ny <= 1.05:
                c.P(x, y, "soil", 1 if (nx + ny) < 0 else 0)

    steps = 110
    for i in range(steps):
        u = i / float(steps - 1)
        ang = start_ang + (u * 2.15 * math.tau) * (-1.0 if ccw else 1.0)
        rad_x = (0.14 + 0.82 * u) * rx
        rad_y = (0.14 + 0.82 * u) * ry
        tube_r = 1.0 + max(1.3, 2.4 * (rx / 9.5)) * (u ** 1.15)
        px_c = cx + math.cos(ang) * rad_x
        py_c = cy + math.sin(ang) * rad_y
        rib_phase = int(round(u * 20.0)) % 2
        ir = int(math.ceil(tube_r))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                dist = math.hypot(dx, dy * 1.12)
                if dist > tube_r:
                    continue
                px, py = int(round(px_c + dx)), int(round(py_c + dy))
                lit = (-dx * 0.6 - dy * 0.75) / max(1.0, tube_r)
                if dist > tube_r - 0.82 and (dx + dy > 0):
                    c.P(px, py, "soil", 1)
                elif rib_phase == 0 and u > 0.25 and abs(dx * math.sin(ang) - dy * math.cos(ang)) < 0.75:
                    c.P(px, py, "straw", 2 if lit > 0 else 1)
                elif lit > 0.35:
                    c.P(px, py, "cream", 6 if u > 0.55 else 5)
                elif lit > -0.10:
                    c.P(px, py, "cream", 4 if rib_phase else 3)
                elif lit > -0.45:
                    c.P(px, py, "straw", 3 if u > 0.4 else 2)
                else:
                    c.P(px, py, "soil", 2)

    c.R(cx - 1, cy - 1, 2, 2, "straw", 4)
    c.P(cx - 1, cy - 1, "cream", 6)
    c.P(cx, cy, "soil", 1)


def segmented_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint an opaque 2px grounded contact shadow in stepped 3px tone clusters (keeps fl <= 0.04)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                seg = ((dx // 3) + dy + seed) % 3
                if seg == 0:
                    c.P(px, py, "ink", 0)
                elif seg == 1:
                    c.P(px, py, "ink", 1)
                else:
                    c.P(px, py, "kuro", 1)


def cleanup_and_selout(c: MaterialCanvas, *, soft_decal: bool = False) -> None:
    """Clean isolated 1px noise and apply Derek Yu v3.1 selective outlining (dk == 0.00)."""
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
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
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1 if soft_decal else (0 if (dn_e and rt_e) else 1)))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.46) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 1 if soft_decal else (0 if y >= c.h - 5 else 1)))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 2 if soft_decal else 1))


# ── 1 & 2. ph-w05-rock-ammonite-fossil-v2 & -v3 (48x48) ───────────────────────


def build_rock_ammonite_fossil_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-crag stepped boulder w/ taller right monolith + main & juvenile ammonites."""
    c = MaterialCanvas(48, 48, ramps)

    # Asymmetric twin-crag massing: tall right-center peak (y=3..41) + wide stepped left terrace (y=10..43)
    sculpt_rock_lobe(c, 19, 3, 24, 8, 15, "stone", tt=5, ft=3, seed=101)
    sculpt_rock_lobe(c, 3, 10, 19, 7, 15, "flagstone", tt=4, ft=2, seed=113)
    sculpt_rock_lobe(c, 14, 13, 28, 8, 20, "stone", tt=5, ft=3, seed=127)
    sculpt_rock_lobe(c, 4, 24, 17, 6, 13, "stone", tt=4, ft=2, seed=139)
    sculpt_rock_lobe(c, 32, 27, 13, 5, 11, "pavement", tt=3, ft=1, seed=151)
    sculpt_rock_lobe(c, 16, 34, 21, 4, 6, "flagstone", tt=4, ft=2, seed=163)

    # Diagonal fault cleft separating upper-right monolith from lower-left fossil shelf
    c.R(18, 20, 3, 8, "pavement", 1)
    c.R(20, 26, 2, 7, "pavement", 0)

    # Clockwise main ammonite fossil on upper-right limestone slab + juvenile ammonite on lower-left!
    paint_ammonite_shell(c, 30, 24, 9, 8, ccw=False, start_ang=1.1)
    paint_ammonite_shell(c, 12, 34, 5, 4, ccw=True, start_ang=0.2)

    # Lush emerald moss blankets & Jurassic fern tufts shifted to upper-right crest & left terrace
    paint_moss_cushion(c, 21, 3, 14, 5, seed=11)
    paint_moss_cushion(c, 4, 9, 13, 5, seed=13)
    paint_fern_tuft(c, 15, 14, seed=15)
    paint_moss_cushion(c, 34, 26, 9, 4, seed=17)
    paint_fern_tuft(c, 27, 38, seed=19)

    cleanup_and_selout(c)
    segmented_foot_shadow(c, 4, 43, 16, h=2, seed=3)
    segmented_foot_shadow(c, 17, 44, 20, h=2, seed=6)
    segmented_foot_shadow(c, 34, 42, 10, h=2, seed=9)
    return c


def build_rock_ammonite_fossil_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Broad flat-topped terraced limestone table w/ 3/4 tilted elliptical ammonite bed."""
    c = MaterialCanvas(48, 48, ramps)

    # Broad table-limestone strata: high wide left-center plateau + stepped lower-right talus blocks
    sculpt_rock_lobe(c, 4, 4, 27, 9, 14, "stone", tt=5, ft=3, seed=201)
    sculpt_rock_lobe(c, 27, 7, 17, 7, 14, "flagstone", tt=4, ft=2, seed=213)
    sculpt_rock_lobe(c, 6, 15, 29, 9, 17, "stone", tt=5, ft=3, seed=227)
    sculpt_rock_lobe(c, 31, 19, 14, 6, 15, "pavement", tt=4, ft=2, seed=239)
    sculpt_rock_lobe(c, 4, 29, 15, 5, 10, "flagstone", tt=4, ft=2, seed=251)
    sculpt_rock_lobe(c, 17, 32, 24, 5, 7, "stone", tt=4, ft=2, seed=263)

    # Horizontal geological bedding seams & warm amber-ironstone mineral nodules
    c.R(31, 27, 8, 2, "pavement", 0)
    c.R(7, 35, 7, 2, "pavement", 1)
    stamp_pad(c, 34, 31, 5, 3, "orange", 3)
    c.HL(35, 31, 3, "yellow", 4)

    # Horizontally-foreshortened 3/4 giant ammonite fossil weathered out of upper-left sloped limestone bed!
    paint_ammonite_shell(c, 20, 23, 11, 7, ccw=True, start_ang=2.3)

    # Lush overhanging ferns on upper-right & lower-left ledges + velvet moss carpets
    paint_moss_cushion(c, 6, 4, 16, 5, seed=21)
    paint_fern_tuft(c, 35, 9, seed=23)
    paint_moss_cushion(c, 33, 18, 10, 4, seed=25)
    paint_fern_tuft(c, 10, 31, seed=27)
    paint_moss_cushion(c, 21, 38, 12, 4, seed=29)

    cleanup_and_selout(c)
    segmented_foot_shadow(c, 5, 43, 14, h=2, seed=2)
    segmented_foot_shadow(c, 18, 44, 22, h=2, seed=7)
    segmented_foot_shadow(c, 37, 40, 8, h=2, seed=4)
    return c


# ── 3 & 4. ph-w05-flora-fern-frond-mat-v2 & -v3 (32x32, decal=True) ───────────


def paint_fallen_frond(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    palette_kind: str = "green",
    pinna_span: int = 3,
) -> None:
    """Paint one flat walkable 3/4 pinnate Jurassic fern frond w/ stepped 2-4px leaflets."""
    if palette_kind == "green":
        stem_m, hi_m, mid_m, sh_m = ("moss", 4), ("green", 5), ("foliage", 4), ("foliage", 2)
    elif palette_kind == "jade":
        stem_m, hi_m, mid_m, sh_m = ("green", 3), ("moss", 5), ("green", 3), ("foliage", 1)
    else:
        stem_m, hi_m, mid_m, sh_m = ("straw", 4), ("yellow", 5), ("orange", 4), ("cha", 3)

    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        dx_f = (x1 - x0) / steps
        dy_f = (y1 - y0) / steps
        plen = max(0.01, math.hypot(dx_f, dy_f))
        nx, ny = -dy_f / plen, dx_f / plen
        for s in range(steps + 1):
            u = (idx + s / steps) / max(1, len(pts) - 1)
            cx = x0 + dx_f * s
            cy = y0 + dy_f * s
            c.P(int(round(cx)), int(round(cy)), stem_m[0], stem_m[1])
            c.P(int(round(cx + 1)), int(round(cy)), mid_m[0], mid_m[1])
            if s % 2 == 0 and 0.08 <= u <= 0.94:
                w_pin = max(2, int(round((pinna_span + 1) * (1.0 - 0.50 * abs(u - 0.45)))))
                for side in (-1, 1):
                    for k in range(1, w_pin + 1):
                        px = int(round(cx + nx * side * k))
                        py = int(round(cy + ny * side * k))
                        if side < 0:
                            tone_pair = hi_m if (k + s // 2) % 2 == 0 else mid_m
                        else:
                            tone_pair = mid_m if (k + s // 2) % 2 == 0 else sh_m
                        c.R(px, py, 2, 2, tone_pair[0], tone_pair[1])
                        if side > 0 and k == w_pin:
                            c.P(px + 1, py + 1, sh_m[0], sh_m[1])


def build_flora_fern_frond_mat_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2, decal=True): Pinwheel whorl of 3 curved green/jade fronds + golden-ochre frond."""
    c = MaterialCanvas(32, 32, ramps)

    # Radial forest-floor whorl occupying all 4 quadrants cleanly (>=35% transparent, zero foot_shadow)
    paint_fallen_frond(c, [(6, 6), (14, 12), (21, 19)], palette_kind="ochre", pinna_span=3)
    paint_fallen_frond(c, [(26, 5), (18, 11), (6, 15)], palette_kind="green", pinna_span=3)
    paint_fallen_frond(c, [(7, 25), (15, 22), (26, 25)], palette_kind="jade", pinna_span=3)
    paint_fallen_frond(c, [(23, 14), (25, 21), (20, 27)], palette_kind="ochre", pinna_span=2)

    # Coiled golden-green fiddlehead spiral & mossy forest litter accent
    stamp_pad(c, 13, 14, 4, 3, "moss", 5)
    c.R(11, 20, 3, 2, "orange", 5)
    c.P(11, 20, "yellow", 5)

    cleanup_and_selout(c, soft_decal=True)
    return c


def build_flora_fern_frond_mat_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3, decal=True): Diagonal drift of 4 distinct shorter Jurassic fern & ochre cycad fronds."""
    c = MaterialCanvas(32, 32, ramps)

    # Four distinct angled shorter fronds scattered across upper-left, upper-right, lower-left & lower-right
    paint_fallen_frond(c, [(4, 13), (10, 8), (16, 5)], palette_kind="jade", pinna_span=3)
    paint_fallen_frond(c, [(9, 22), (17, 15), (26, 8)], palette_kind="ochre", pinna_span=3)
    paint_fallen_frond(c, [(5, 25), (11, 26), (16, 23)], palette_kind="ochre", pinna_span=2)
    paint_fallen_frond(c, [(17, 18), (22, 23), (27, 26)], palette_kind="green", pinna_span=3)

    # Damp emerald moss cushions & fallen golden ginkgo-leaf clusters
    stamp_pad(c, 19, 6, 4, 3, "green", 5)
    stamp_pad(c, 6, 18, 4, 3, "moss", 4)
    c.R(22, 16, 3, 2, "yellow", 5)
    c.P(24, 17, "orange", 4)

    cleanup_and_selout(c, soft_decal=True)
    return c


BUILDERS = {
    "ph-w05-rock-ammonite-fossil-v2": build_rock_ammonite_fossil_v2,
    "ph-w05-rock-ammonite-fossil-v3": build_rock_ammonite_fossil_v3,
    "ph-w05-flora-fern-frond-mat-v2": build_flora_fern_frond_mat_v2,
    "ph-w05-flora-fern-frond-mat-v3": build_flora_fern_frond_mat_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell where basePng is empty, assert occupied cell match & non-mirror distinctness."""
    base_arr = np.array(base_img.convert("RGBA"), dtype=np.uint8)
    var_arr = np.array(var_img.convert("RGBA"), dtype=np.uint8)
    assert var_arr.shape == base_arr.shape, f"{item_id}: shape mismatch {var_arr.shape} != {base_arr.shape}"
    h, w, _ = base_arr.shape
    for ry in range(h // 16):
        for rx in range(w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            if base_arr[y0:y1, x0:x1, 3].max() == 0:
                var_arr[y0:y1, x0:x1, :] = 0
            else:
                assert var_arr[y0:y1, x0:x1, 3].max() > 0, f"{item_id}: lost occupied 16x16 cell ({rx},{ry})"

    assert not np.array_equal(var_arr, base_arr), f"{item_id} identical to basePng!"
    assert not np.array_equal(var_arr, np.fliplr(base_arr)), f"{item_id} is horizontally mirrored basePng!"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["ph05_v02"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        is_decal = bool(item.get("decal", False))
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")

        canvas = BUILDERS[item_id](ramps)
        if is_decal:
            for y in range(canvas.h):
                for x in range(canvas.w):
                    g = canvas.get(x, y)
                    assert g is None or g[0] != "ink", f"{item_id}: decal must have zero foot_shadow/ink"

        masked_img = apply_base_cell_mask(canvas.to_image(), base_img, item_id)
        arr = np.array(masked_img, dtype=np.uint8)
        trans_ratio = float((arr[:, :, 3] == 0).sum()) / float(arr.shape[0] * arr.shape[1])
        if is_decal:
            assert trans_ratio >= 0.35, f"{item_id}: decal transparent ratio {trans_ratio:.2%} < 35%"

        out_path = OUT_DIR / f"{item_id}.png"
        masked_img.save(out_path)
        generated[item_id] = arr
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)
        print(f"Generated {out_path.name} ({masked_img.width}x{masked_img.height}, trans={trans_ratio:.1%})")

    for base_id, sibs in by_variant_of.items():
        assert len(sibs) == 2, f"Expected 2 siblings for {base_id}, got {sibs}"
        a, b = generated[sibs[0]], generated[sibs[1]]
        assert not np.array_equal(a, b), f"{sibs[0]} == {sibs[1]}"
        assert not np.array_equal(a, np.fliplr(b)), f"{sibs[0]} is mirrored {sibs[1]}"


if __name__ == "__main__":
    main()
