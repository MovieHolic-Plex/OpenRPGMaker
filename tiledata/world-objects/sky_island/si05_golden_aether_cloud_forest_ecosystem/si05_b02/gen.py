#!/usr/bin/env python3
"""si05_b02 generator: 8 palette-locked 3/4 sky-island medium/small trees, shrubs, and fern plumes.

Items (sky-island.json):
  1. si-w05-tree-weeping-starlight    (64x64, 4x4) — trailing seafoam-and-gold willow curtains w/ glowing cyan tips
  2. si-w05-tree-sunburst-maple       (48x64, 3x4) — warm coral-orange and gold tiered canopy tree
  3. si-w05-tree-wind-column-cypress  (32x64, 2x4) — tall crisp emerald cypress spire swaying in sky breeze
  4. si-w05-tree-floating-root-sapling(32x48, 2x3) — young golden-leafed sapling gripping a small pale sky-stone
  5. si-w05-bush-cloud-puff-shrub     (32x32, 2x2) — rounded green shrub topped w/ coolwhite & pale-blue blossoms
  6. si-w05-bush-golden-nectar-berry  (32x32, 2x2) — emerald bush studded w/ glowing yellow-orange nectar berries
  7. si-w05-bush-sky-hydrangea        (32x32, 2x2) — lush shrub covered in sky-blue and white hydrangea clusters
  8. si-w05-fern-feather-plume        (32x32, 2x2) — graceful mint-and-emerald fern plumes
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "si-w05-tree-weeping-starlight",
    "si-w05-tree-sunburst-maple",
    "si-w05-tree-wind-column-cypress",
    "si-w05-tree-floating-root-sapling",
    "si-w05-bush-cloud-puff-shrub",
    "si-w05-bush-golden-nectar-berry",
    "si-w05-bush-sky-hydrangea",
    "si-w05-fern-feather-plume",
)

ALL_CROWN_MATS = {
    "foliage",
    "green",
    "moss",
    "midori",
    "teal",
    "yellow",
    "orange",
    "cha",
    "pink",
    "coolwhite",
    "white",
    "red",
    "aka",
    "maple",
    "blue",
}


# ── Shared Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, blossom, moss, or stone cluster."""
    w, h = max(2, int(w)), max(2, int(h))
    rmax = c.ramp_len(mat) - 1
    tone = max(0, min(rmax, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, tone)


def draw_leaf_fan(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    top_t: int,
    bot_t: int | None = None,
) -> None:
    """Paint a crisp 3-5px stepped leaf/blossom fan with sunlit top crest and shaded belly."""
    rmax = c.ramp_len(mat) - 1
    tt = max(0, min(rmax, top_t))
    bt = max(0, min(rmax, (top_t - 1) if bot_t is None else bot_t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        trim = 1 if (dy in (0, h - 1) and w >= 4) else 0
        tone = tt if dy < max(1, (h + 1) // 2) else bt
        for dx in range(trim, max(trim + 2, w - trim)):
            c.P(x0 + dx, y0 + dy, mat, tone)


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
    """Sculpt a curved 2-6px 3D root or bough with 45-deg top-left lighting."""
    lt = max(0, min(c.ramp_len(mat_lit) - 1, lit_t))
    mt = max(0, min(c.ramp_len(mat_mid) - 1, mid_t))
    st = max(0, min(c.ramp_len(mat_shd) - 1, shd_t))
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
                if frac <= 0.32:
                    c.P(px, py, mat_lit, lt)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mt)
                else:
                    c.P(px, py, mat_shd, st)


def paint_white_trunk(
    c: MaterialCanvas,
    x_center: float,
    y_top: int,
    y_bot: int,
    hw_top: float,
    hw_bot: float,
    *,
    sway_amp: float = 1.0,
    seed: int = 7,
) -> None:
    """Sculpt a smooth cream-white sky-bark trunk with 45-deg top-left cylindrical shading."""
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        ty = (y - y_top) / span
        hw = hw_top + (hw_bot - hw_top) * (ty * ty * 0.72 + ty * 0.28)
        sway = math.sin(ty * 3.1 + seed) * sway_amp
        xl = int(round(x_center + sway - hw))
        xr = int(round(x_center + sway + hw))
        w = max(3, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, seed) % 3
            if fx < 0.25:
                c.P(x, y, "white" if plate != 2 else "cream", 6 if fx < 0.12 else 5)
            elif fx < 0.54:
                c.P(x, y, "cream" if plate == 0 else "kinari", 4)
            elif fx < 0.78:
                c.P(x, y, "kinari" if plate == 1 else "stone", 3)
            else:
                c.P(x, y, "stone", 1 if fx > 0.88 else 2)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    crest_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf/blossom lobe with serrated 2-5px tufts & top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(6, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 2 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ALL_CROWN_MATS:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main = c.ramp_len(main_mat)
    n_sec = c.ramp_len(sec_mat)
    c_mat = crest_mat or main_mat
    n_crest = c.ramp_len(c_mat)

    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.16
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        if lit >= 0.42 and crest_mat is not None and (h32(bx, by, seed + 47) % 3 != 0):
            c.P(x, y, c_mat, min(n_crest - 1, top_t))
            continue
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 3 if rx <= 6 else 4, 2, top_t, c_mat),
        (-1, -ry + 2, 3 if rx <= 6 else 4, 2, top_t, c_mat),
        (1, -ry // 2 + 1, 3, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 3, 2, max(mid_t, top_t - 1), main_mat),
        (1, 1, 3, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    protect_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outlining."""
    pmats = protect_mats or {"ink", "glass"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in pmats:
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
            if cell is None or cell[0] in pmats:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            rmax = c.ramp_len(mat) - 1
            if mat in ALL_CROWN_MATS:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(rmax - 1, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 3))


# ── Sprite Builders (si05_b02) ───────────────────────────────────────────────


def _draw_willow_curtain(
    c: MaterialCanvas,
    x_top: int,
    y_top: int,
    y_bot: int,
    *,
    sway: int = 1,
    width: int = 3,
    is_gold: bool = False,
    lit_level: int = 4,
) -> None:
    """Paint a graceful 2-3px hanging seafoam or gold willow curtain ending in a glowing cyan tip."""
    span = max(1, y_bot - y_top)
    mat_l = "yellow" if is_gold else "teal"
    mat_m = "orange" if is_gold else "foliage"
    for dy in range(span + 1):
        u = dy / span
        dx = int(round(math.sin(u * math.pi) * sway))
        x = x_top + dx
        y = y_top + dy
        band = (dy // 3) % 2
        if dy >= span - 2:
            # Glowing cyan starlight tip (2x3 cluster so it survives confetti cleanup!)
            c.P(x, y, "glass", 6)
            c.P(x + 1, y, "teal", 5)
            if width >= 3 and dy < span:
                c.P(x + 2, y, "teal", 4)
        else:
            c.P(x, y, mat_l, min(c.ramp_len(mat_l) - 1, lit_level + (1 if band == 0 and dy < 6 else 0)))
            if width >= 3:
                c.P(x + 1, y, mat_m, min(c.ramp_len(mat_m) - 1, max(2, lit_level - 1)))
            c.P(x + width - 1, y, "foliage", max(1, lit_level - 2))


def build_tree_weeping_starlight(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-tree-weeping-starlight (64x64): Graceful 3/4 trailing seafoam-and-gold willow curtains w/ glowing cyan tips."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear shaded seafoam willow curtains (deeper plane, darker tones, framing the white trunk!)
    for x0, y1, sw in ((14, 45, -1), (20, 47, -1), (42, 46, 1), (48, 44, 1)):
        _draw_willow_curtain(c, x0, 23, y1, sway=sw, width=3, is_gold=False, lit_level=3)

    # 2. Graceful Arched Cream-White Willow Trunk & Mossy Sky-Stone Base (y=24..59)
    thick_limb(c, [(29, 32, 5), (19, 25, 4), (10, 24, 3)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(35, 32, 5), (45, 26, 4), (53, 25, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    paint_white_trunk(c, 32.0, 27, 58, 3.8, 6.2, sway_amp=1.5, seed=91)
    c.R(34, 36, 2, 16, "stone", 1)
    thick_limb(c, [(28, 48, 4), (21, 55, 4), (15, 59, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(32, 50, 4), (31, 59, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 48, 4), (43, 55, 4), (48, 58, 4)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 13, 55, 7, 3, "teal", 4)
    stamp_pad(c, 43, 55, 7, 3, "moss", 3)
    stamp_pad(c, 24, 57, 5, 2, "yellow", 4)

    # 3. Upper Seafoam-and-Gold Umbrella Dome Crown (y=4..26)
    sculpt_tuft_lobe(c, 12, 21, 9, 6, main_mat="teal", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=901)
    sculpt_tuft_lobe(c, 52, 22, 9, 6, main_mat="teal", sec_mat="foliage", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=902)
    sculpt_tuft_lobe(c, 32, 21, 11, 6, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=903)

    sculpt_tuft_lobe(c, 19, 13, 10, 5, main_mat="teal", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=904)
    sculpt_tuft_lobe(c, 45, 14, 10, 5, main_mat="teal", sec_mat="foliage", crest_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=905)
    sculpt_tuft_lobe(c, 32, 9, 11, 5, main_mat="yellow", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=906)

    # 4. Foreground Cascading Seafoam & Starlight-Gold Willow Curtains w/ Glowing Cyan Tips (staggered lengths!)
    curtains = [
        (6, 23, 47, -1, 3, False, 5),
        (11, 24, 52, -1, 3, True, 5),
        (17, 25, 49, -1, 2, False, 5),
        (24, 25, 44, 0, 3, True, 5),
        (37, 25, 43, 0, 3, False, 4),
        (44, 25, 50, 1, 3, True, 4),
        (50, 24, 52, 1, 3, False, 4),
        (55, 23, 46, 1, 2, False, 4),
    ]
    for x0, yt, yb, sw, wd, gold, lv in curtains:
        _draw_willow_curtain(c, x0, yt, yb, sway=sw, width=wd, is_gold=gold, lit_level=lv)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "glass", "teal"})
    c.foot_shadow(13, 59, 38, h=2, mat="ink", t=0)
    return c


def build_tree_sunburst_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-tree-sunburst-maple (48x64): Warm 3/4 coral-orange and gold tiered canopy tree."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Deep vermilion-maple rear bough pocket
    sculpt_tuft_lobe(c, 15, 28, 8, 5, main_mat="maple", sec_mat="red", crest_mat="red", top_t=4, mid_t=2, shd_t=0, seed=1001)
    sculpt_tuft_lobe(c, 33, 29, 8, 5, main_mat="maple", sec_mat="red", crest_mat="red", top_t=3, mid_t=2, shd_t=0, seed=1002)

    # 2. Smooth Cream-and-Cedar Trunk & Spreading Maple Limbs + Coral Fallen Leaf Base (y=27..59)
    thick_limb(c, [(21, 35, 4), (13, 28, 3), (8, 25, 3)], "cream", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(26, 35, 4), (34, 29, 3), (39, 26, 3)], "cedar", "floorwood", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    paint_white_trunk(c, 23.5, 31, 58, 3.0, 5.2, sway_amp=1.3, seed=103)
    thick_limb(c, [(21, 49, 4), (16, 56, 4), (12, 59, 3)], "white", "cream", "stone", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(26, 49, 4), (31, 56, 4), (35, 58, 3)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 10, 56, 6, 3, "red", 4)
    stamp_pad(c, 19, 57, 6, 3, "orange", 5)
    stamp_pad(c, 31, 56, 6, 3, "orange", 4)

    # 3. Tiered Coral-Orange, Vermilion & Sunburst-Gold Japanese Maple Shelves (7 distinct 3D lobes)
    sculpt_tuft_lobe(c, 11, 25, 8, 5, main_mat="red", sec_mat="maple", crest_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=1011)
    sculpt_tuft_lobe(c, 37, 26, 8, 5, main_mat="red", sec_mat="maple", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=1012)
    sculpt_tuft_lobe(c, 24, 27, 9, 5, main_mat="orange", sec_mat="red", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=1013)

    sculpt_tuft_lobe(c, 15, 16, 9, 5, main_mat="orange", sec_mat="red", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=1014)
    sculpt_tuft_lobe(c, 33, 17, 9, 5, main_mat="orange", sec_mat="aka", crest_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=1015)
    sculpt_tuft_lobe(c, 24, 15, 8, 5, main_mat="orange", sec_mat="red", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=1016)

    sculpt_tuft_lobe(c, 23, 8, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=1017)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 26, h=2, mat="ink", t=0)
    return c


def build_tree_wind_column_cypress(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-tree-wind-column-cypress (32x64): Tall 3/4 crisp emerald cypress spire swaying in high-altitude breeze."""
    c = MaterialCanvas(32, 64, ramps)

    # 1. Pale White Sky-Stone Collar & Short Sturdy Cedar-Cream Trunk Base (y=49..60)
    stamp_pad(c, 6, 54, 8, 4, "coolwhite", 4)
    stamp_pad(c, 18, 55, 8, 4, "stone", 3)
    paint_white_trunk(c, 15.5, 48, 59, 2.2, 3.6, sway_amp=0.4, seed=111)
    stamp_pad(c, 8, 56, 5, 3, "moss", 4)
    stamp_pad(c, 19, 56, 5, 3, "foliage", 3)

    # 2. Windswept Columnar Emerald Cypress Spire (8 stacked upward-swept 3D flame whorls, bottom -> top!)
    whorls = [
        (15, 47, 10, 6, 4, 2, 0, 1101),
        (15, 41, 10, 6, 5, 3, 1, 1102),
        (15, 35, 9, 5, 5, 3, 1, 1103),
        (15, 29, 9, 5, 5, 3, 1, 1104),
        (16, 23, 8, 5, 6, 4, 1, 1105),
        (16, 17, 7, 5, 6, 4, 1, 1106),
        (17, 12, 6, 4, 6, 4, 2, 1107),
        (18, 7, 4, 4, 6, 4, 2, 1108),
    ]
    for cx, cy, rx, ry, tt, mt, st, sd in whorls:
        sculpt_tuft_lobe(
            c,
            cx,
            cy,
            rx,
            ry,
            main_mat="foliage",
            sec_mat="green",
            crest_mat="teal",
            top_t=tt,
            mid_t=mt,
            shd_t=st,
            seed=sd,
        )
    # Windswept curved spire tip & tiny golden sky-cones catching high-altitude sunlight
    c.R(18, 3, 3, 3, "teal", 5)
    c.R(19, 2, 2, 2, "foliage", 6)
    c.R(12, 25, 2, 2, "yellow", 4)
    c.R(13, 37, 2, 2, "orange", 4)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(7, 59, 18, h=2, mat="ink", t=0)
    return c


def build_tree_floating_root_sapling(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-tree-floating-root-sapling (32x48): Young 3/4 golden-leafed sapling gripping a small pale sky-stone."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Small Floating Chiseled 3/4 Pale Sky-Stone (x=7..25, y=30..42 -> 6px 3/4 top + 7px faceted rock belly!)
    for y in range(30, 36):
        inset = max(0, 32 - y) * 2
        for x in range(8 + inset, 24 - inset + 1):
            c.P(x, y, "white" if ((x // 3 + y) % 2 == 0) else "coolwhite", 5 if x < 17 else 4)
    c.HL(9, 35, 14, "white", 6)
    for y in range(36, 43):
        taper = max(0, y - 39) * 2
        for x in range(8 + taper, 24 - taper + 1):
            if x < 14:
                c.P(x, y, "kinari", 4 if y < 40 else 3)
            elif x < 19:
                c.P(x, y, "stone", 3 if y < 40 else 2)
            else:
                c.P(x, y, "flagstone", 1)
    # Tiny glowing cyan crystal seam inside floating sky-stone + emerald moss tuft
    c.R(15, 38, 3, 2, "teal", 5)
    c.P(16, 39, "blue", 4)
    stamp_pad(c, 8, 31, 5, 3, "foliage", 4)

    # 2. Slender Cream-White Sapling Trunk & Roots Clamping Over the Floating Sky-Stone!
    paint_white_trunk(c, 15.5, 19, 33, 1.8, 2.8, sway_amp=1.0, seed=121)
    thick_limb(c, [(14, 31, 3), (10, 35, 3), (10, 41, 2)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(16, 32, 2), (16, 42, 2)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(17, 31, 3), (21, 35, 3), (21, 41, 2)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)

    # 3. Youthful 4-Lobed Golden-Amber & Fresh Sprout Canopy (y=3..24)
    sculpt_tuft_lobe(c, 10, 17, 6, 5, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=1201)
    sculpt_tuft_lobe(c, 22, 18, 6, 5, main_mat="orange", sec_mat="cha", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=1202)
    sculpt_tuft_lobe(c, 16, 14, 7, 5, main_mat="orange", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=1203)
    sculpt_tuft_lobe(c, 15, 8, 6, 4, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=1204)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "teal"})
    # Hovering shadow detached 2px below floating rock tip for subtle levitation read!
    c.foot_shadow(10, 45, 12, h=2, mat="ink", t=0)
    return c


def scalloped_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a two-tone scalloped 2px ground contact shadow (breaks up long flat 1-color bars on 2x2 props)."""
    for dx in range(w):
        px = x + dx
        edge = dx < 2 or dx >= w - 2
        band = (dx // 4) % 2
        if not c.on(px, y):
            c.P(px, y, "ink", 1 if (edge or band == 1) else 0)
        if not edge and (dx // 3) % 3 != 2 and not c.on(px, y + 1):
            c.P(px, y + 1, "ink", 0 if band == 0 else 1)


def _draw_cloud_blossom(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, bright: bool = True) -> None:
    """Paint a fluffy 3D coolwhite & pale-blue cloud-puff blossom dome."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            if (dx * dx) / max(1.0, rx * rx) + (dy * dy) / max(1.0, ry * ry) > 1.05:
                continue
            if dy < 0 and dx <= 0:
                c.P(cx + dx, cy + dy, "white", 6 if bright else 5)
            elif dy <= 0:
                c.P(cx + dx, cy + dy, "coolwhite", 5 if bright else 4)
            elif dx < 0:
                c.P(cx + dx, cy + dy, "coolwhite", 4)
            else:
                c.P(cx + dx, cy + dy, "blue", 5 if dy < ry else 4)


def build_bush_cloud_puff_shrub(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-bush-cloud-puff-shrub (32x32): 3/4 rounded green shrub topped w/ fluffy coolwhite & pale-blue blossoms."""
    c = MaterialCanvas(32, 32, ramps)

    # Woody root stems & white pebble base
    c.R(12, 24, 3, 4, "wood", 2)
    c.R(17, 24, 3, 4, "wood", 1)
    stamp_pad(c, 7, 25, 5, 3, "stone", 4)

    # Multi-lobed rounded 3/4 emerald shrub body (4 overlapping lobes)
    sculpt_tuft_lobe(c, 10, 19, 7, 6, main_mat="foliage", sec_mat="green", crest_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1301)
    sculpt_tuft_lobe(c, 22, 20, 7, 6, main_mat="foliage", sec_mat="green", crest_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=1302)
    sculpt_tuft_lobe(c, 16, 18, 8, 6, main_mat="foliage", sec_mat="green", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1303)
    sculpt_tuft_lobe(c, 15, 11, 8, 5, main_mat="green", sec_mat="foliage", crest_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=1304)

    # 5 Fluffy Coolwhite & Pale-Blue Cloud-Puff Blossom Clusters crowning the shrub
    _draw_cloud_blossom(c, 11, 9, 4, 3, bright=True)
    _draw_cloud_blossom(c, 19, 10, 4, 3, bright=True)
    _draw_cloud_blossom(c, 15, 7, 4, 3, bright=True)
    _draw_cloud_blossom(c, 7, 16, 3, 2, bright=True)
    _draw_cloud_blossom(c, 23, 16, 3, 2, bright=False)

    cleanup_confetti_and_selout(c)
    scalloped_shadow(c, 6, 28, 20)
    return c


def _draw_nectar_berry(c: MaterialCanvas, x: int, y: int, *, big: bool = True) -> None:
    """Paint a glowing 3x3 or 4x3 golden-orange nectar berry cluster with specular pip."""
    w = 4 if big else 3
    c.R(x, y, w, 3, "orange", 4)
    c.R(x, y, 2, 2, "yellow", 5)
    c.P(x + w - 1, y + 2, "red", 3)
    if big:
        c.P(x + 2, y + 2, "orange", 3)


def build_bush_golden_nectar_berry(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-bush-golden-nectar-berry (32x32): 3/4 emerald bush studded w/ glowing yellow-orange nectar berries."""
    c = MaterialCanvas(32, 32, ramps)

    c.R(12, 24, 3, 4, "cedar", 3)
    c.R(17, 24, 3, 4, "wood", 1)

    # Lush 5-lobed deep emerald & jade berry thicket
    sculpt_tuft_lobe(c, 9, 19, 6, 6, main_mat="foliage", sec_mat="green", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1401)
    sculpt_tuft_lobe(c, 23, 20, 6, 6, main_mat="foliage", sec_mat="green", crest_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=1402)
    sculpt_tuft_lobe(c, 16, 20, 7, 6, main_mat="foliage", sec_mat="teal", crest_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1403)
    sculpt_tuft_lobe(c, 12, 12, 7, 5, main_mat="foliage", sec_mat="green", crest_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=1404)
    sculpt_tuft_lobe(c, 20, 13, 7, 5, main_mat="green", sec_mat="foliage", crest_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=1405)

    # 6 Glowing Yellow-Orange Nectar Berry Clusters nestled across sunlit & mid foliage pockets
    _draw_nectar_berry(c, 9, 9, big=True)
    _draw_nectar_berry(c, 18, 10, big=True)
    _draw_nectar_berry(c, 6, 17, big=False)
    _draw_nectar_berry(c, 14, 16, big=True)
    _draw_nectar_berry(c, 22, 18, big=False)
    _draw_nectar_berry(c, 11, 22, big=False)

    cleanup_confetti_and_selout(c)
    scalloped_shadow(c, 6, 28, 20)
    return c


def _draw_hydrangea_head(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, white_dom: bool = False) -> None:
    """Paint a rounded 3D sky-blue and white hydrangea pom-pom cluster out of 2x2 floret quads."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            if (dx * dx) / max(1.0, rx * rx) + (dy * dy) / max(1.0, ry * ry) > 1.06:
                continue
            floret = ((dx + rx) // 2 + (dy + ry) // 2) % 2
            lit = -0.5 * (dx / max(1.0, rx)) - 0.8 * (dy / max(1.0, ry))
            if lit > 0.32:
                c.P(cx + dx, cy + dy, "white" if (white_dom or floret == 0) else "coolwhite", 6 if white_dom else 5)
            elif lit > -0.15:
                c.P(cx + dx, cy + dy, "coolwhite" if (white_dom and floret == 0) else "blue", 5)
            else:
                c.P(cx + dx, cy + dy, "blue", 4 if lit > -0.45 else 3)
    # Tiny glowing cyan-gold hydrangea floret heart
    c.R(cx - 1, cy - 1, 2, 2, "teal" if not white_dom else "yellow", 5)


def build_bush_sky_hydrangea(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-bush-sky-hydrangea (32x32): 3/4 lush shrub covered in sky-blue and white hydrangea clusters."""
    c = MaterialCanvas(32, 32, ramps)

    # Broad serrated emerald hydrangea leaf skirt
    sculpt_tuft_lobe(c, 9, 20, 7, 6, main_mat="foliage", sec_mat="green", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1501)
    sculpt_tuft_lobe(c, 23, 21, 7, 6, main_mat="foliage", sec_mat="green", crest_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=1502)
    sculpt_tuft_lobe(c, 16, 19, 8, 7, main_mat="foliage", sec_mat="teal", crest_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1503)
    sculpt_tuft_lobe(c, 16, 12, 8, 5, main_mat="green", sec_mat="foliage", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1504)

    # 5 Distinct Rounded 3D Sky-Blue & Snow-White Hydrangea Flower Heads
    _draw_hydrangea_head(c, 10, 12, 5, 4, white_dom=False)
    _draw_hydrangea_head(c, 21, 13, 5, 4, white_dom=True)
    _draw_hydrangea_head(c, 15, 8, 5, 3, white_dom=False)
    _draw_hydrangea_head(c, 8, 20, 4, 3, white_dom=True)
    _draw_hydrangea_head(c, 22, 21, 4, 3, white_dom=False)

    cleanup_confetti_and_selout(c)
    scalloped_shadow(c, 6, 28, 20)
    return c


def _draw_fern_plume(
    c: MaterialCanvas,
    hx: int,
    hy: int,
    tx: int,
    ty: int,
    *,
    lift: float = 4.0,
    mat_tip: str = "teal",
    mat_body: str = "foliage",
    lit_t: int = 5,
    shd_t: int = 1,
) -> None:
    """Sculpt one broad arching 3/4 feather-fern plume with stepped 2-4px pinna leaflets."""
    steps = max(8, int(math.hypot(tx - hx, ty - hy) * 1.5))
    for k in range(steps + 1):
        u = k / steps
        arc = -4.0 * lift * u * (1.0 - u)
        px = int(round(hx + (tx - hx) * u))
        py = int(round(hy + (ty - hy) * u + arc))
        # Tapered feather width (widest in middle, feathery tip at u>0.8)
        hw = 2 if (0.18 <= u <= 0.78) else 1
        mat = mat_tip if u > 0.55 else mat_body
        rmax = c.ramp_len(mat) - 1
        # Upper-left sunlit pinnae + lower-right shaded pinnae
        c.P(px, py, mat, min(rmax, lit_t))
        c.P(px - 1, py, mat, min(rmax, lit_t))
        if hw >= 2 and k % 2 == 0:
            c.P(px - 1, py - 1, mat_tip, min(c.ramp_len(mat_tip) - 1, lit_t))
            c.P(px + 1, py + 1, mat_body, max(0, min(c.ramp_len(mat_body) - 1, shd_t)))
        else:
            c.P(px, py + 1, mat_body, max(0, min(c.ramp_len(mat_body) - 1, max(1, lit_t - 2))))


def build_fern_feather_plume(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-fern-feather-plume (32x32): 3/4 graceful mint-and-emerald fern plumes."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Pale Sky-Pebble & Deep Shaded Rosette Base (x=9..23, y=20..28)
    stamp_pad(c, 8, 24, 6, 3, "coolwhite", 4)
    stamp_pad(c, 19, 24, 6, 3, "stone", 3)
    stamp_pad(c, 11, 19, 10, 7, "foliage", 1)

    # 2. Rear High-Arching Shaded Emerald Plumes (y=5..21)
    _draw_fern_plume(c, 15, 21, 7, 7, lift=3.5, mat_tip="teal", mat_body="foliage", lit_t=4, shd_t=1)
    _draw_fern_plume(c, 16, 21, 16, 5, lift=2.0, mat_tip="moss", mat_body="foliage", lit_t=5, shd_t=1)
    _draw_fern_plume(c, 17, 21, 25, 8, lift=3.5, mat_tip="teal", mat_body="green", lit_t=4, shd_t=0)

    # 3. Broad Lateral Mint-and-Seafoam Feather Plumes Sweeping Left & Right
    _draw_fern_plume(c, 14, 22, 4, 15, lift=4.2, mat_tip="teal", mat_body="foliage", lit_t=5, shd_t=1)
    _draw_fern_plume(c, 15, 21, 11, 10, lift=3.0, mat_tip="teal", mat_body="green", lit_t=5, shd_t=1)
    _draw_fern_plume(c, 17, 21, 21, 10, lift=3.0, mat_tip="moss", mat_body="foliage", lit_t=5, shd_t=1)
    _draw_fern_plume(c, 18, 22, 28, 16, lift=4.0, mat_tip="moss", mat_body="foliage", lit_t=4, shd_t=1)

    # 4. Forward-Drooping Sunlit Mint Feather Plumes + Curled Golden Fiddlehead Sprouts
    _draw_fern_plume(c, 14, 23, 6, 25, lift=3.2, mat_tip="teal", mat_body="green", lit_t=5, shd_t=2)
    _draw_fern_plume(c, 18, 23, 25, 25, lift=3.0, mat_tip="teal", mat_body="foliage", lit_t=4, shd_t=1)
    _draw_fern_plume(c, 16, 23, 15, 27, lift=2.2, mat_tip="moss", mat_body="foliage", lit_t=5, shd_t=2)

    # Luminous mint feather tips & 2 curled golden-amber fiddleheads in center crown
    stamp_pad(c, 5, 13, 3, 2, "coolwhite", 5)
    stamp_pad(c, 14, 5, 3, 2, "teal", 5)
    c.R(13, 15, 2, 3, "yellow", 5)
    c.R(17, 16, 2, 3, "orange", 4)

    cleanup_confetti_and_selout(c)
    scalloped_shadow(c, 7, 28, 18)
    return c


BUILDERS = {
    "si-w05-tree-weeping-starlight": build_tree_weeping_starlight,
    "si-w05-tree-sunburst-maple": build_tree_sunburst_maple,
    "si-w05-tree-wind-column-cypress": build_tree_wind_column_cypress,
    "si-w05-tree-floating-root-sapling": build_tree_floating_root_sapling,
    "si-w05-bush-cloud-puff-shrub": build_bush_cloud_puff_shrub,
    "si-w05-bush-golden-nectar-berry": build_bush_golden_nectar_berry,
    "si-w05-bush-sky-hydrangea": build_bush_sky_hydrangea,
    "si-w05-fern-feather-plume": build_fern_feather_plume,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id in TARGETS:
        canvas = BUILDERS[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
