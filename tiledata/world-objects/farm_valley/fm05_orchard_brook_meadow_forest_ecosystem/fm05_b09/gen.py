#!/usr/bin/env python3
"""fm05_b09 generator: 12 distinct non-mirrored sibling variants (-v2/-v3) with exact basePng cell-mask clearing."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

FM05_DIR = Path(__file__).resolve().parent.parent
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TILE = 16

BASE_PNG_BY_ID: dict[str, str] = {
    "fm-w05-tree-red-apple-v2": "fm05_b01/pieces/fm-w05-tree-red-apple.png",
    "fm-w05-tree-red-apple-v3": "fm05_b01/pieces/fm-w05-tree-red-apple.png",
    "fm-w05-tree-peach-bloom-v2": "fm05_b02/pieces/fm-w05-tree-peach-bloom.png",
    "fm-w05-tree-peach-bloom-v3": "fm05_b02/pieces/fm-w05-tree-peach-bloom.png",
    "fm-w05-tree-golden-orange-v2": "fm05_b02/pieces/fm-w05-tree-golden-orange.png",
    "fm-w05-tree-golden-orange-v3": "fm05_b02/pieces/fm-w05-tree-golden-orange.png",
    "fm-w05-tree-meadow-oak-v2": "fm05_b02/pieces/fm-w05-tree-meadow-oak.png",
    "fm-w05-tree-meadow-oak-v3": "fm05_b02/pieces/fm-w05-tree-meadow-oak.png",
    "fm-w05-tree-brook-willow-v2": "fm05_b02/pieces/fm-w05-tree-brook-willow.png",
    "fm-w05-tree-brook-willow-v3": "fm05_b02/pieces/fm-w05-tree-brook-willow.png",
    "fm-w05-bush-sunflower-patch-v2": "fm05_b04/pieces/fm-w05-bush-sunflower-patch.png",
    "fm-w05-bush-sunflower-patch-v3": "fm05_b04/pieces/fm-w05-bush-sunflower-patch.png",
}


def enforce_base_cell_mask(c: MaterialCanvas, base_png_path: Path) -> set[tuple[int, int]]:
    """Clear every 16x16 cell that is transparent in `basePng` so fitsWhereBaseFits holds 100%."""
    arr = np.asarray(Image.open(base_png_path).convert("RGBA"))
    assert arr.shape[1] == c.w and arr.shape[0] == c.h, f"Size mismatch vs {base_png_path}: {c.w}x{c.h}"
    gw, gh = c.w // TILE, c.h // TILE
    occupied: set[tuple[int, int]] = set()
    for ry in range(gh):
        for rx in range(gw):
            if int(arr[ry * TILE : (ry + 1) * TILE, rx * TILE : (rx + 1) * TILE, 3].max()) == 0:
                c.R(rx * TILE, ry * TILE, TILE, TILE, None)
            else:
                occupied.add((rx, ry))
    return occupied


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str = "cedar",
    mat_mid: str = "wood",
    mat_shd: str = "darkwood",
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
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
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def paint_trunk_column(
    c: MaterialCanvas,
    x_top: int,
    x_bot: int,
    y_top: int,
    y_bot: int,
    w_top: int,
    w_bot: int,
    *,
    warm_cedar: bool = False,
    seed: int = 7,
) -> None:
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / span_y
        xc = int(round(x_top + (x_bot - x_top) * u))
        w = max(3, int(round(w_top + (w_bot - w_top) * (u * u))))
        xl = xc - w // 2
        xr = xl + w - 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, seed) % 3
            if warm_cedar:
                if fx < 0.28:
                    c.P(x, y, "cedar", 6 if fx < 0.14 else 5)
                elif fx < 0.60:
                    c.P(x, y, "cedar", 4 if plate != 1 else 3)
                elif fx < 0.82:
                    c.P(x, y, "wood", 3)
                else:
                    c.P(x, y, "wood", 1)
            else:
                if fx < 0.26:
                    c.P(x, y, "cedar" if plate != 2 else "wood", 5 if fx < 0.14 else 4)
                elif fx < 0.56:
                    c.P(x, y, "wood", 4 if plate == 0 else 3)
                elif fx < 0.80:
                    c.P(x, y, "wood", 2)
                else:
                    c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = "lawn",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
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

    n_tabs = max(7, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    cast_mats = {"foliage", "green", "moss", "lawn", "teal", "pink", "cream"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in cast_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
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
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, sec_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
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
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def draw_willow_curtain(
    c: MaterialCanvas,
    x0: int,
    y_top: int,
    y_bot: int,
    width: int,
    *,
    mat_lit: str = "green",
    mat_shd: str = "foliage",
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    sway: int = 1,
    seed: int = 5,
) -> None:
    w = max(3, width)
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / span
        dx_sway = int(round(math.sin(u * 2.6 + (seed % 4) * 0.6) * sway))
        cur_w = max(2, w - (1 if y >= y_bot - 2 else 0))
        band = (y // 3 + h32(x0, y // 3, seed)) % 3
        for ox in range(cur_w):
            px = x0 + dx_sway + ox
            if ox == 0:
                c.P(px, y, mat_lit, lit_t if band != 2 else max(2, lit_t - 1))
            elif ox < cur_w - 1:
                c.P(px, y, mat_lit if band == 0 else mat_shd, mid_t)
            else:
                c.P(px, y, mat_shd, shd_t)


def stamp_apple(c: MaterialCanvas, x: int, y: int, *, gold: bool = False) -> None:
    c.R(x + 1, y + 3, 2, 1, "foliage", 0)
    if gold:
        c.R(x, y, 3, 3, "yellow", 3)
        c.R(x, y, 2, 1, "yellow", 5)
        c.R(x + 1, y + 2, 2, 1, "orange", 2)
    else:
        c.R(x, y, 3, 3, "red", 3)
        c.R(x, y, 2, 1, "red", 5)
        c.R(x + 1, y + 2, 2, 1, "red", 1)


def stamp_orange_fruit(c: MaterialCanvas, x: int, y: int) -> None:
    c.R(x + 1, y + 3, 2, 1, "foliage", 0)
    c.R(x, y, 3, 3, "maple", 5)
    c.R(x, y, 2, 2, "orange", 4)
    c.R(x, y, 2, 1, "yellow", 5)
    c.R(x + 1, y + 2, 2, 1, "maple", 4)


def stamp_sunflower_head(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    for k in range(8):
        ang = k * (math.tau / 8.0) + 0.22
        px = int(round(cx + math.cos(ang) * (rx - 1.0)))
        py = int(round(cy + math.sin(ang) * (ry - 0.8)))
        is_lit = math.cos(ang) + math.sin(ang) < 0.25
        pmat = "yellow" if is_lit else "orange"
        pt = 5 if (math.cos(ang) < 0 and math.sin(ang) < 0) else (4 if is_lit else 3)
        stamp_pad(c, px - 1, py - 1, 3, 3 if abs(math.sin(ang)) > 0.5 else 2, pmat, pt)
    for dy in range(-ry + 1, ry):
        for dx in range(-rx + 1, rx):
            if (dx * dx) / max(1.0, (rx - 0.5) ** 2) + (dy * dy) / max(1.0, (ry - 0.5) ** 2) <= 1.0:
                lit = -dx - dy
                c.P(cx + dx, cy + dy, "yellow" if lit >= -1 else "orange", 5 if lit > 1 else (4 if lit >= -1 else 3))
    drx, dry = max(2, rx // 2), max(2, ry // 2)
    for dy in range(-dry, dry + 1):
        for dx in range(-drx, drx + 1):
            if (dx * dx) / max(1.0, drx * drx) + (dy * dy) / max(1.0, dry * dry) <= 1.05:
                if dy == -dry or dx == -drx:
                    c.P(cx + dx, cy + dy, "maple", 5)
                elif dx + dy <= 0:
                    c.P(cx + dx, cy + dy, "wood", 2)
                else:
                    c.P(cx + dx, cy + dy, "darkwood", 1)


def grounded_bush_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    c.R(x + 2, y, w - 4, 1, "ink", 0)
    c.R(x, y, 3, 1, "ink", 1)
    c.R(x + w - 3, y, 3, 1, "ink", 1)
    mid = x + w // 2
    c.R(x + 3, y + 1, max(3, w // 3 - 1), 1, "ink", 1)
    c.R(mid - 2, y + 1, 5, 1, "ink", 0)
    c.R(mid + 3, y + 1, max(3, x + w - 3 - (mid + 3)), 1, "ink", 1)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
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
                    best = max(sorted(set(orth)), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "lawn", "teal", "pink", "cream", "yellow", "orange"}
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
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, 2))


# ── 1 & 2: Red Apple Variants (-v2, -v3) ──

def build_red_apple_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-bough leaning orchard apple tree (-v2) with wide high left dome & low right fruiting shelf."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 25, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 48, 29, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=202)
    paint_trunk_column(c, 28, 33, 35, 57, 9, 14, seed=203)
    thick_limb(c, [(27, 38, 5), (17, 29, 4)], lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(32, 40, 5), (46, 33, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(29, 50, 4), (21, 57, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 50, 4), (43, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 18, 56, 28, 4, "green", 3)

    sculpt_tuft_lobe(c, 13, 27, 10, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=204)
    sculpt_tuft_lobe(c, 50, 32, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=205)
    sculpt_tuft_lobe(c, 28, 32, 11, 6, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=206)
    sculpt_tuft_lobe(c, 16, 17, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=207)
    sculpt_tuft_lobe(c, 44, 22, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=208)
    sculpt_tuft_lobe(c, 30, 20, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=209)
    sculpt_tuft_lobe(c, 21, 9, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=210)
    sculpt_tuft_lobe(c, 37, 13, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=211)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-red-apple-v2"])
    cleanup_confetti_and_selout(c)
    for idx, (ax, ay) in enumerate(((9, 25), (14, 14), (20, 8), (27, 17), (23, 29), (35, 12), (40, 22), (48, 30), (52, 21), (33, 28), (17, 23))):
        stamp_apple(c, ax, ay, gold=(idx == 5))
    stamp_apple(c, 22, 56)
    c.foot_shadow(18, 59, 28, h=2, mat="ink", t=0)
    return c


def build_red_apple_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Tall central-apex heirloom apple tree (-v3) with gnarled bark hollow & 3 stepped tiers."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 28, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=221)
    sculpt_tuft_lobe(c, 48, 28, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=222)
    paint_trunk_column(c, 33, 30, 34, 57, 10, 15, seed=223)
    c.R(30, 44, 3, 6, "darkwood", 0)
    thick_limb(c, [(26, 50, 4), (19, 57, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(34, 50, 4), (42, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 17, 56, 28, 4, "moss", 3)

    sculpt_tuft_lobe(c, 13, 32, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=224)
    sculpt_tuft_lobe(c, 50, 31, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=225)
    sculpt_tuft_lobe(c, 32, 35, 13, 6, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=226)
    sculpt_tuft_lobe(c, 18, 22, 11, 7, main_mat="green", sec_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=227)
    sculpt_tuft_lobe(c, 45, 22, 11, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=228)
    sculpt_tuft_lobe(c, 32, 23, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=229)
    sculpt_tuft_lobe(c, 24, 13, 9, 6, main_mat="green", sec_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=230)
    sculpt_tuft_lobe(c, 40, 14, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=231)
    sculpt_tuft_lobe(c, 32, 8, 9, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=232)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-red-apple-v3"])
    cleanup_confetti_and_selout(c)
    for ax, ay in ((10, 30), (17, 20), (22, 12), (31, 7), (39, 13), (46, 21), (50, 29), (26, 25), (36, 25), (20, 32), (41, 32)):
        stamp_apple(c, ax, ay)
    stamp_apple(c, 37, 56)
    stamp_apple(c, 42, 56, gold=True)
    c.foot_shadow(17, 59, 29, h=2, mat="ink", t=0)
    return c


# ── 3 & 4: Peach Bloom Variants (-v2, -v3) ──

def build_peach_bloom_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Double-forked cedar trunk peach tree (-v2) with billowing twin blossom clouds."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 31, 9, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=241)
    sculpt_tuft_lobe(c, 48, 28, 9, 5, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=242)
    paint_trunk_column(c, 30, 29, 39, 57, 10, 14, warm_cedar=True, seed=243)
    thick_limb(c, [(28, 42, 5), (21, 33, 4), (15, 28, 3)], "cedar", "cedar", "wood", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(32, 41, 5), (40, 31, 4), (47, 26, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 51, 4), (19, 57, 4)], "cedar", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(33, 51, 4), (41, 57, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 17, 56, 28, 4, "green", 3)

    sculpt_tuft_lobe(c, 13, 30, 10, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=244)
    sculpt_tuft_lobe(c, 50, 27, 10, 7, main_mat="pink", sec_mat="red", top_t=4, mid_t=2, shd_t=0, seed=245)
    sculpt_tuft_lobe(c, 27, 32, 10, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=246)
    sculpt_tuft_lobe(c, 16, 20, 11, 7, main_mat="cream", sec_mat="pink", accent_mat="coolwhite", top_t=6, mid_t=4, shd_t=2, seed=247)
    sculpt_tuft_lobe(c, 45, 18, 12, 7, main_mat="pink", sec_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=248)
    sculpt_tuft_lobe(c, 31, 22, 11, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=249)
    sculpt_tuft_lobe(c, 21, 12, 9, 5, main_mat="cream", sec_mat="pink", top_t=6, mid_t=4, shd_t=2, seed=250)
    sculpt_tuft_lobe(c, 39, 9, 11, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=251)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-peach-bloom-v2"])
    cleanup_confetti_and_selout(c)
    for px, py, pmat, pt in ((19, 57, "cream", 6), (25, 57, "pink", 5), (35, 58, "pink", 4), (40, 57, "cream", 5)):
        c.R(px, py, 4, 2, pmat, pt)
    c.foot_shadow(17, 59, 28, h=2, mat="ink", t=0)
    return c


def build_peach_bloom_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Open-vase tiered orchard peach blossom tree (-v3) with horizontal blossom shelves & spring shoots."""
    c = MaterialCanvas(64, 64, ramps)
    paint_trunk_column(c, 33, 32, 35, 57, 10, 14, warm_cedar=True, seed=261)
    thick_limb(c, [(28, 50, 4), (21, 57, 4)], "cedar", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(36, 50, 4), (43, 57, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 18, 56, 28, 4, "moss", 3)

    # Peeking spring-green leaf wing tips
    sculpt_tuft_lobe(c, 11, 27, 8, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=262)
    sculpt_tuft_lobe(c, 52, 28, 8, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=263)

    sculpt_tuft_lobe(c, 16, 30, 11, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=264)
    sculpt_tuft_lobe(c, 47, 30, 11, 6, main_mat="pink", sec_mat="red", top_t=4, mid_t=2, shd_t=0, seed=265)
    sculpt_tuft_lobe(c, 32, 34, 13, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=266)
    sculpt_tuft_lobe(c, 19, 19, 12, 6, main_mat="pink", sec_mat="cream", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=267)
    sculpt_tuft_lobe(c, 44, 20, 12, 6, main_mat="pink", sec_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=268)
    sculpt_tuft_lobe(c, 31, 21, 13, 6, main_mat="cream", sec_mat="pink", top_t=6, mid_t=4, shd_t=2, seed=269)
    sculpt_tuft_lobe(c, 31, 10, 14, 6, main_mat="cream", sec_mat="pink", accent_mat="coolwhite", top_t=6, mid_t=4, shd_t=2, seed=270)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-peach-bloom-v3"])
    cleanup_confetti_and_selout(c)
    for px, py, pmat, pt in ((20, 57, "pink", 5), (27, 58, "cream", 6), (38, 57, "pink", 4)):
        c.R(px, py, 4, 2, pmat, pt)
    c.foot_shadow(18, 59, 28, h=2, mat="ink", t=0)
    return c


# ── 5 & 6: Golden Orange Variants (-v2, -v3) ──

def build_golden_orange_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-dome citrus tree (-v2) with S-curved trunk, high left dome & low fruit-laden right bough."""
    c = MaterialCanvas(48, 64, ramps)
    paint_trunk_column(c, 21, 25, 36, 57, 8, 12, seed=281)
    thick_limb(c, [(21, 50, 4), (15, 57, 3)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 50, 4), (33, 57, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 11, 56, 26, 4, "foliage", 3)

    sculpt_tuft_lobe(c, 12, 28, 9, 6, main_mat="foliage", sec_mat="lawn", accent_mat="green", top_t=5, mid_t=3, shd_t=0, seed=282)
    sculpt_tuft_lobe(c, 35, 32, 9, 6, main_mat="foliage", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=283)
    sculpt_tuft_lobe(c, 23, 33, 10, 6, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=3, shd_t=1, seed=284)
    sculpt_tuft_lobe(c, 14, 18, 10, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=285)
    sculpt_tuft_lobe(c, 33, 22, 10, 7, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=2, shd_t=0, seed=286)
    sculpt_tuft_lobe(c, 24, 21, 10, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=287)
    sculpt_tuft_lobe(c, 17, 9, 9, 6, main_mat="foliage", sec_mat="green", top_t=6, mid_t=4, shd_t=1, seed=288)
    sculpt_tuft_lobe(c, 30, 14, 8, 5, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=289)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-golden-orange-v2"])
    cleanup_confetti_and_selout(c)
    for ox, oy in ((8, 25), (12, 15), (16, 8), (23, 18), (29, 13), (35, 22), (34, 30), (20, 29), (28, 29), (14, 23)):
        stamp_orange_fruit(c, ox, oy)
    stamp_orange_fruit(c, 30, 56)
    c.foot_shadow(11, 59, 26, h=2, mat="ink", t=0)
    return c


def build_golden_orange_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Tall columnar-dome orchard citrus standard (-v3) with central apex & white citrus buds."""
    c = MaterialCanvas(48, 64, ramps)
    paint_trunk_column(c, 24, 23, 37, 57, 8, 12, seed=291)
    thick_limb(c, [(20, 51, 4), (14, 57, 3)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 51, 4), (32, 57, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 12, 56, 24, 4, "green", 3)

    sculpt_tuft_lobe(c, 13, 32, 9, 6, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=3, shd_t=0, seed=292)
    sculpt_tuft_lobe(c, 34, 32, 9, 6, main_mat="foliage", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=293)
    sculpt_tuft_lobe(c, 24, 35, 11, 6, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=3, shd_t=1, seed=294)
    sculpt_tuft_lobe(c, 15, 22, 10, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=295)
    sculpt_tuft_lobe(c, 33, 22, 10, 7, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=2, shd_t=0, seed=296)
    sculpt_tuft_lobe(c, 24, 16, 11, 7, main_mat="foliage", sec_mat="green", top_t=6, mid_t=4, shd_t=1, seed=297)
    sculpt_tuft_lobe(c, 24, 8, 9, 5, main_mat="foliage", sec_mat="green", top_t=6, mid_t=4, shd_t=2, seed=298)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-golden-orange-v3"])
    cleanup_confetti_and_selout(c)
    for ox, oy in ((10, 30), (13, 20), (22, 7), (19, 15), (28, 16), (34, 21), (32, 30), (23, 26), (17, 31), (26, 32)):
        stamp_orange_fruit(c, ox, oy)
    for bx, by in ((15, 13), (29, 11), (21, 21)):
        c.R(bx, by, 2, 2, "cream", 6)
    c.foot_shadow(12, 59, 24, h=2, mat="ink", t=0)
    return c


# ── 7 & 8: Meadow Oak Variants (-v2, -v3) ──

def build_meadow_oak_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Gnarled Y-fork pasture oak (-v2) with 3 asymmetric Keyaki bough platforms & mossy fieldstone."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 24, 10, 6, main_mat="teal", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=301)
    sculpt_tuft_lobe(c, 49, 28, 10, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=302)
    paint_trunk_column(c, 29, 32, 36, 57, 11, 15, seed=303)
    thick_limb(c, [(27, 38, 6), (16, 27, 5), (9, 23, 4)], lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(34, 39, 6), (46, 32, 5), (54, 29, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(27, 50, 5), (20, 57, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 50, 5), (43, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 17, 56, 29, 4, "green", 3)
    c.R(18, 55, 7, 4, "stone", 4)
    c.HL(18, 58, 7, "stone", 1)
    stamp_pad(c, 19, 54, 4, 2, "moss", 4)

    sculpt_tuft_lobe(c, 12, 27, 10, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=304)
    sculpt_tuft_lobe(c, 51, 31, 10, 6, main_mat="foliage", sec_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=305)
    sculpt_tuft_lobe(c, 29, 31, 12, 6, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=306)
    sculpt_tuft_lobe(c, 16, 15, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=307)
    sculpt_tuft_lobe(c, 45, 21, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=308)
    sculpt_tuft_lobe(c, 31, 19, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=309)
    sculpt_tuft_lobe(c, 21, 8, 10, 5, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=310)
    sculpt_tuft_lobe(c, 38, 12, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=311)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-meadow-oak-v2"])
    cleanup_confetti_and_selout(c)
    c.R(40, 57, 3, 2, "yellow", 5)
    c.foot_shadow(17, 59, 29, h=2, mat="ink", t=0)
    return c


def build_meadow_oak_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Ancient stout-boled round-crowned meadow oak (-v3) with heartwood scar & wildflower root turf."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 15, 27, 10, 6, main_mat="teal", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=321)
    sculpt_tuft_lobe(c, 48, 27, 10, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=322)
    paint_trunk_column(c, 33, 31, 33, 57, 12, 17, seed=323)
    c.R(32, 43, 3, 7, "darkwood", 0)
    c.VL(31, 44, 5, "cedar", 4)
    stamp_pad(c, 26, 44, 5, 3, "moss", 4)
    thick_limb(c, [(25, 49, 5), (18, 57, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 51, 5), (32, 58, 5)], lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 49, 5), (44, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 17, 56, 30, 4, "moss", 3)

    sculpt_tuft_lobe(c, 12, 30, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=324)
    sculpt_tuft_lobe(c, 51, 30, 10, 6, main_mat="foliage", sec_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=325)
    sculpt_tuft_lobe(c, 25, 33, 11, 6, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=326)
    sculpt_tuft_lobe(c, 39, 33, 11, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=327)
    sculpt_tuft_lobe(c, 17, 20, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=328)
    sculpt_tuft_lobe(c, 46, 20, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=329)
    sculpt_tuft_lobe(c, 32, 21, 13, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=330)
    sculpt_tuft_lobe(c, 24, 11, 10, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=331)
    sculpt_tuft_lobe(c, 40, 12, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=332)
    sculpt_tuft_lobe(c, 32, 7, 10, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=333)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-meadow-oak-v3"])
    cleanup_confetti_and_selout(c)
    c.R(20, 57, 3, 2, "pink", 4)
    c.R(41, 57, 3, 2, "yellow", 5)
    c.foot_shadow(17, 59, 30, h=2, mat="ink", t=0)
    return c


# ── 9 & 10: Brook Willow Variants (-v2, -v3) ──

def build_brook_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Waterside leaning brook willow (-v2) curving over left blue brook ripple with sweeping right frond drapes."""
    c = MaterialCanvas(64, 64, ramps)
    for rx, y0, yb, sd in ((9, 21, 42, 341), (15, 19, 44, 342), (43, 17, 46, 343), (50, 19, 45, 344)):
        draw_willow_curtain(c, rx, y0, yb, 4, mat_lit="teal", mat_shd="foliage", lit_t=3, mid_t=2, shd_t=0, sway=1, seed=sd)

    thick_limb(c, [(28, 56, 11), (31, 45, 9), (34, 33, 8), (33, 22, 7)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 26, 5), (20, 19, 4), (11, 21, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 26, 5), (46, 19, 4), (54, 22, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(25, 51, 4), (19, 57, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 51, 4), (41, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    stamp_pad(c, 17, 55, 29, 5, "moss", 3)
    c.R(18, 56, 9, 3, "blue", 4)
    c.R(19, 56, 5, 1, "coolwhite", 5)
    c.R(39, 55, 6, 4, "stone", 4)
    c.HL(39, 58, 6, "stone", 1)

    sculpt_tuft_lobe(c, 19, 16, 11, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=345)
    sculpt_tuft_lobe(c, 46, 17, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=346)
    sculpt_tuft_lobe(c, 33, 12, 13, 7, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=347)
    sculpt_tuft_lobe(c, 32, 7, 10, 5, main_mat="moss", sec_mat="green", top_t=5, mid_t=4, shd_t=2, seed=348)

    for cx, y0, yb, cw, ml, ms, lt, mt, st, sd in (
        (6, 19, 39, 3, "green", "foliage", 5, 4, 1, 351),
        (12, 17, 43, 4, "moss", "green", 5, 4, 2, 352),
        (19, 16, 41, 4, "green", "foliage", 5, 3, 1, 353),
        (25, 16, 37, 3, "moss", "foliage", 5, 4, 1, 354),
        (38, 16, 43, 4, "green", "foliage", 5, 3, 1, 355),
        (44, 16, 46, 4, "foliage", "teal", 5, 3, 1, 356),
        (50, 17, 45, 4, "green", "foliage", 4, 3, 1, 357),
        (55, 20, 42, 3, "foliage", "teal", 4, 2, 0, 358),
    ):
        draw_willow_curtain(c, cx, y0, yb, cw, mat_lit=ml, mat_shd=ms, lit_t=lt, mid_t=mt, shd_t=st, sway=1, seed=sd)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-brook-willow-v2"])
    cleanup_confetti_and_selout(c)
    c.foot_shadow(17, 59, 29, h=2, mat="ink", t=0)
    return c


def build_brook_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-stemmed waterside willow (-v3) with dual arched fountain domes & central blue brook pool."""
    c = MaterialCanvas(64, 64, ramps)
    for rx, y0, yb, sd in ((10, 19, 44, 361), (28, 20, 42, 362), (49, 19, 44, 363)):
        draw_willow_curtain(c, rx, y0, yb, 4, mat_lit="teal", mat_shd="foliage", lit_t=3, mid_t=2, shd_t=0, sway=1, seed=sd)

    # Twin diverging willow stems flanking a central brook splash
    thick_limb(c, [(27, 56, 8), (24, 43, 7), (21, 26, 6)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 56, 8), (38, 43, 7), (41, 26, 6)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(25, 51, 4), (19, 57, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 51, 4), (43, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    stamp_pad(c, 17, 55, 29, 5, "green", 3)
    c.R(27, 56, 9, 3, "blue", 4)
    c.R(29, 56, 5, 1, "coolwhite", 5)

    sculpt_tuft_lobe(c, 18, 14, 12, 7, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=364)
    sculpt_tuft_lobe(c, 44, 15, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=365)
    sculpt_tuft_lobe(c, 22, 8, 9, 5, main_mat="moss", sec_mat="green", top_t=5, mid_t=4, shd_t=2, seed=366)
    sculpt_tuft_lobe(c, 40, 9, 9, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=367)

    for cx, y0, yb, cw, ml, ms, lt, mt, st, sd in (
        (5, 18, 42, 3, "green", "foliage", 5, 4, 1, 371),
        (10, 16, 46, 4, "moss", "green", 5, 4, 2, 372),
        (16, 17, 43, 3, "green", "foliage", 5, 3, 1, 373),
        (29, 16, 41, 4, "moss", "foliage", 5, 4, 1, 374),
        (43, 17, 43, 3, "green", "foliage", 4, 3, 1, 375),
        (48, 16, 46, 4, "foliage", "teal", 5, 3, 1, 376),
        (54, 18, 42, 3, "foliage", "teal", 4, 2, 0, 377),
    ):
        draw_willow_curtain(c, cx, y0, yb, cw, mat_lit=ml, mat_shd=ms, lit_t=lt, mid_t=mt, shd_t=st, sway=1, seed=sd)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-tree-brook-willow-v3"])
    cleanup_confetti_and_selout(c)
    c.foot_shadow(17, 59, 29, h=2, mat="ink", t=0)
    return c


# ── 11 & 12: Sunflower Patch Variants (-v2, -v3) ──

def build_sunflower_patch_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """4-bloom diagonal sunflower cluster (-v2) with tall upper-right bloom & 3 companion heads."""
    c = MaterialCanvas(32, 32, ramps)
    sculpt_tuft_lobe(c, 9, 22, 7, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=381)
    sculpt_tuft_lobe(c, 22, 22, 7, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=382)
    sculpt_tuft_lobe(c, 15, 16, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=383)

    for sx, sy, sh in ((8, 15, 12), (20, 12, 15), (15, 20, 8)):
        c.R(sx, sy, 3, sh, "foliage", 2)
        c.VL(sx, sy, sh, "green", 4)

    stamp_sunflower_head(c, 9, 13, 5, 4)
    stamp_sunflower_head(c, 21, 9, 6, 5)
    stamp_sunflower_head(c, 21, 20, 5, 4)
    stamp_sunflower_head(c, 11, 21, 4, 3)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-bush-sunflower-patch-v2"])
    cleanup_confetti_and_selout(c)
    grounded_bush_shadow(c, 5, 28, 22)
    return c


def build_sunflower_patch_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Central-apex triangular bouquet sunflower patch (-v3) with giant top-center bloom & flanking pair."""
    c = MaterialCanvas(32, 32, ramps)
    sculpt_tuft_lobe(c, 8, 22, 6, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=391)
    sculpt_tuft_lobe(c, 23, 22, 6, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=392)
    sculpt_tuft_lobe(c, 15, 23, 8, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=393)
    sculpt_tuft_lobe(c, 15, 15, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=394)

    for sx, sy, sh in ((14, 12, 16), (8, 19, 9), (21, 18, 10)):
        c.R(sx, sy, 3, sh, "foliage", 2)
        c.VL(sx, sy, sh, "green", 4)

    stamp_sunflower_head(c, 9, 19, 5, 4)
    stamp_sunflower_head(c, 22, 18, 5, 4)
    stamp_sunflower_head(c, 15, 9, 6, 5)

    enforce_base_cell_mask(c, FM05_DIR / BASE_PNG_BY_ID["fm-w05-bush-sunflower-patch-v3"])
    cleanup_confetti_and_selout(c)
    grounded_bush_shadow(c, 5, 28, 22)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "fm-w05-tree-red-apple-v2": build_red_apple_v2,
        "fm-w05-tree-red-apple-v3": build_red_apple_v3,
        "fm-w05-tree-peach-bloom-v2": build_peach_bloom_v2,
        "fm-w05-tree-peach-bloom-v3": build_peach_bloom_v3,
        "fm-w05-tree-golden-orange-v2": build_golden_orange_v2,
        "fm-w05-tree-golden-orange-v3": build_golden_orange_v3,
        "fm-w05-tree-meadow-oak-v2": build_meadow_oak_v2,
        "fm-w05-tree-meadow-oak-v3": build_meadow_oak_v3,
        "fm-w05-tree-brook-willow-v2": build_brook_willow_v2,
        "fm-w05-tree-brook-willow-v3": build_brook_willow_v3,
        "fm-w05-bush-sunflower-patch-v2": build_sunflower_patch_v2,
        "fm-w05-bush-sunflower-patch-v3": build_sunflower_patch_v3,
    }
    for sprite_id, rel_base in BASE_PNG_BY_ID.items():
        base_p = FM05_DIR / rel_base
        canvas = builders[sprite_id](ramps)
        # Final safety mask pass so not a single pixel ever leaks into an empty basePng 16x16 cell
        base_occ = enforce_base_cell_mask(canvas, base_p)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        arr = np.asarray(Image.open(out_path).convert("RGBA"))
        var_occ = {
            (rx, ry)
            for ry in range(canvas.h // TILE)
            for rx in range(canvas.w // TILE)
            if int(arr[ry * TILE : (ry + 1) * TILE, rx * TILE : (rx + 1) * TILE, 3].max()) > 0
        }
        assert var_occ == base_occ, f"{sprite_id} cell mask {var_occ} != base {base_occ}"
        base_arr = np.asarray(Image.open(base_p).convert("RGBA"))
        assert not np.array_equal(arr, base_arr), f"{sprite_id} identical to base!"
        assert not np.array_equal(arr, base_arr[:, ::-1, :]), f"{sprite_id} is horizontal mirror of base!"
        print(f"Generated {out_path} ({canvas.w}x{canvas.h}, cells={len(var_occ)})")


if __name__ == "__main__":
    main()
