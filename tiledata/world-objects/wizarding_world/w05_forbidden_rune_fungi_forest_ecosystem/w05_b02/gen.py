#!/usr/bin/env python3
"""w05_b02 generator: 8 palette-locked 3/4 wizarding trees, giant glowing toadstools & magic flora.

Items:
  1. wz-w05-tree-starlight-spruce     (48x64, 3x4) - Deep-teal spruce + golden & cyan starlight motes
  2. wz-w05-tree-golden-dirigible-plum(48x64, 3x4) - Crooked wizard orchard tree + floating golden-orange fruits
  3. wz-w05-tree-twisted-wandwood     (64x64, 4x4) - Spiral-grained wandwood tree + tiered Keyaki foliage pads
  4. wz-w05-tree-spiderweb-snag       (48x64, 3x4) - Gnarled deadwood snag + white silk webs + cyan magic dew
  5. wz-w05-bush-glow-toadstool-giant (48x48, 3x3) - Oversized bright teal & blue glowing wizard mushrooms
  6. wz-w05-bush-mandrake-trio        (32x32, 2x2) - Purple-rimmed lush green mandrake rosettes in mossy soil
  7. wz-w05-bush-moonflower-shrub     (32x32, 2x2) - Dark-emerald shrub + pale-blue & cream moonflowers
  8. wz-w05-fern-arcane-fiddlehead    (32x32, 2x2) - Curled teal & green fern fronds + golden spore glints
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Derek Yu v3.1 + OPRN v5 Sculpting Primitives ──────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, or bark cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def draw_tuft(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    top_t: int,
    bot_t: int | None = None,
    *,
    crest_dx: int = 0,
) -> None:
    """Paint one chunky 3-5px stepped Keyaki leaf/moss tuft (lit top crest + shaded belly)."""
    bt = max(0, top_t - 1) if bot_t is None else bot_t
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        trim_l = 1 if (dy in (0, h - 1) and w >= 4) else 0
        trim_r = 1 if (dy in (0, h - 1) and w >= 4) else 0
        if dy == 0 and crest_dx < 0 and w >= 5:
            trim_r = 2
        elif dy == 0 and crest_dx > 0 and w >= 5:
            trim_l = 2
        tone = top_t if dy < max(1, (h + 1) // 2) else bt
        for dx in range(trim_l, max(trim_l + 2, w - trim_r)):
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
    """Sculpt a curved 2-6px 3D root, branch, or deadwood bough with 45-deg top-left lighting."""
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
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated 2-5px tufts & own 45-deg light."""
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

    n_tabs = max(7, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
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
                if g and g[0] in ("foliage", "green", "moss", "midori", "teal"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = (h32(bx, by, seed + 31) % 3 == 0)
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.45:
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
        (-2, -ry + 2, 4, 2, top_t, accent_mat or main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), sec_mat),
        (-rx // 2 + 1, 0, 4, 3, mid_t + (1 if top_t >= 5 else 0), main_mat),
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


def draw_mossy_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, moss_mat: str = "moss") -> None:
    """Chunky 3/4 boulder with 42% lit top plane, front bevel, shaded face, and moss cushion."""
    top_h = max(3, int(round(h * 0.42)))
    for dy in range(top_h):
        ins = 2 if dy == 0 else (1 if dy == 1 else 0)
        for dx in range(ins, w - ins):
            t = 5 if (dx < w * 0.55 and dy > 0) else (3 if dx == w - ins - 1 else 4)
            c.P(x + dx, y + dy, "stone", t)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), "stone", 5)
    for dy in range(top_h, h):
        ins = 1 if dy == h - 1 else 0
        for dx in range(ins, w - ins):
            t = 3 if (dx < w * 0.42 and dy < top_h + 2) else (2 if dx < w * 0.72 else 1)
            c.P(x + dx, y + dy, "stone", min(t, 1) if dy == h - 1 else t)
    draw_tuft(c, x + 3, y + 1, max(4, w // 2), 3, moss_mat, 4, 3, crest_dx=-1)


def staggered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a grounded 2px opaque foot shadow broken with ink[1] clusters so fl stays <= 0.03."""
    for dy in range(2):
        inset = 1 if (dy == 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                tone = 1 if ((dx // 5 + dy) % 3 == 1) else 0
                c.P(px, py, "ink", tone)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    foliage_mats: set[str] | None = None,
    protected: set[str] | None = None,
) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
    f_mats = foliage_mats or {"foliage", "green", "moss", "midori", "teal"}
    prot = protected or {
        "ink", "white", "coolwhite", "cream", "yellow", "orange",
        "teal", "blue", "glass", "pink", "red", "maple",
    }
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
            if mat in f_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            elif mat not in ("coolwhite", "yellow", "white", "cream", "glass"):
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


# ── 1. wz-w05-tree-starlight-spruce (48x64, 3x4) ─────────────────────────────


def build_starlight_spruce(ramps: PaletteRamps) -> MaterialCanvas:
    """Tall 3/4 deep-teal spruce dusted with twinkling golden and cyan starlight motes."""
    c = MaterialCanvas(48, 64, ramps)

    # Mossy boulders & flared spruce roots spanning x=9..39, y=50..59 (occupies all 3x4 cells!)
    draw_mossy_boulder(c, 28, 51, 11, 8, moss_mat="teal")
    draw_mossy_boulder(c, 8, 52, 10, 7, moss_mat="moss")

    for y in range(44, 59):
        fl = max(0, (y - 51) // 2)
        x0, x1 = 21 - fl, 27 + fl
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1.0, x1 - x0)
            m, t = ("wood", 4) if rel < 0.32 else (("wood", 3) if rel < 0.65 else ("darkwood", 1))
            c.P(x, y, m, t)

    # 6-tier conical deep-teal spruce crown (y=3..51)
    tiers = [
        (24, 37, 51, 18, 7),
        (24, 29, 43, 15, 6),
        (24, 21, 35, 13, 5),
        (24, 14, 27, 10, 5),
        (24, 8, 19, 8, 4),
        (24, 3, 12, 5, 3),
    ]
    for idx, (cx, y_top, y_bot, hw, nb) in enumerate(tiers):
        th = y_bot - y_top
        if idx > 0:
            for sx in range(cx - hw + 1, cx + hw):
                dn = (sx - cx) / max(1.0, hw)
                drop = int(round(2.2 * (1.0 - dn * dn)))
                for sy in range(y_bot - 1 + drop, y_bot + 1 + drop):
                    g = c.get(sx, sy)
                    if g and g[0] in ("midori", "teal", "blue"):
                        c.P(sx, sy, "teal", 0 if sy == y_bot - 1 + drop else 1)

        for y in range(y_top, y_bot):
            tp = (y - y_top) / max(1.0, th - 1)
            chw = max(2, int(round(2 + (hw - 2) * (tp ** 0.85))))
            for x in range(cx - chw, cx + chw + 1):
                nx = (x - cx) / max(1.0, chw)
                py = y + int(round(2.0 * (1.0 - nx * nx) * tp))
                lit = -nx * 0.68 + (0.38 - tp * 0.50)
                if lit > 0.40:
                    c.P(x, py, "teal", 4)
                elif lit > 0.12:
                    c.P(x, py, "teal" if (x + idx) % 2 == 0 else "midori", 3 if (x + idx) % 2 == 0 else 4)
                elif lit > -0.20:
                    c.P(x, py, "midori" if (x // 3 + idx) % 2 == 0 else "teal", 3 if (x // 3 + idx) % 2 == 0 else 2)
                elif lit > -0.48:
                    c.P(x, py, "teal", 1)
                else:
                    c.P(x, py, "blue" if (y + idx) % 2 == 0 else "teal", 0)

        for b in range(nb):
            u = -1.0 + 2.0 * b / max(1, nb - 1) if nb > 1 else 0.0
            bx = cx + int(round(u * (hw - 2.5)))
            by = y_bot - 2 + int(round(2.1 * (1.0 - u * u)))
            fw = 4 if hw >= 10 else 3
            if u < -0.22:
                draw_tuft(c, bx, by - 2, fw, 3, "teal", 4, 3, crest_dx=-1)
            elif u < 0.25:
                draw_tuft(c, bx, by - 2, fw + 1, 3, "midori", 4, 2)
            else:
                draw_tuft(c, bx, by - 2, fw, 3, "teal", 2, 1, crest_dx=1)

    c.R(23, 2, 2, 3, "teal", 5)

    # Twinkling GOLDEN & CYAN starlight motes dusted across the spruce boughs (chunky 2x2 / 3x2 clusters!)
    gold_motes = [(23, 3), (18, 13), (28, 18), (14, 25), (31, 31), (19, 39), (11, 45)]
    cyan_motes = [(21, 9), (25, 14), (16, 20), (23, 28), (33, 38), (26, 44), (35, 46)]
    for gx, gy in gold_motes:
        c.R(gx, gy, 2, 2, "yellow", 5)
        c.P(gx + 1, gy + 1, "orange", 4)
    for cx_m, cy_m in cyan_motes:
        c.R(cx_m, cy_m, 2, 2, "teal", 5)
        c.P(cx_m, cy_m, "coolwhite", 5)

    cleanup_confetti_and_selout(c, foliage_mats={"teal", "midori"})
    staggered_foot_shadow(c, 8, 59, 32)
    return c


# ── 2. wz-w05-tree-golden-dirigible-plum (48x64, 3x4) ────────────────────────


def paint_dirigible_plum(c: MaterialCanvas, cx: int, cy: int, *, float_up: bool = True) -> None:
    """Paint a plump 4x3 glowing golden-orange wizard fruit with floating curly stem."""
    if float_up:
        c.R(cx, cy + 2, 2, 2, "moss", 4)
    else:
        c.R(cx, cy - 3, 2, 2, "moss", 4)
    c.R(cx - 2, cy - 1, 4, 3, "orange", 4)
    c.R(cx - 2, cy - 1, 3, 2, "yellow", 5)
    c.P(cx - 1, cy - 1, "cream", 6)
    c.P(cx + 1, cy + 1, "red", 3)


def build_golden_dirigible_plum(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 crooked wizard orchard tree bearing floating-stem golden-orange glowing fruits."""
    c = MaterialCanvas(48, 64, ramps)

    # Rear orchard foliage pockets
    sculpt_tuft_lobe(c, 13, 26, 8, 5, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=801)
    sculpt_tuft_lobe(c, 35, 27, 8, 5, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=802)

    # Crooked whimsical S-curved orchard trunk & twisting limbs
    thick_limb(
        c,
        [(22, 26, 5), (27, 34, 6), (20, 44, 6), (24, 54, 7), (24, 58, 9)],
        "cedar", "wood", "darkwood",
        lit_t=5, mid_t=3, shd_t=1,
    )
    thick_limb(c, [(23, 31, 5), (14, 25, 4), (8, 24, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 33, 5), (35, 27, 4), (41, 26, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(21, 53, 4), (13, 57, 4), (9, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 53, 4), (34, 57, 4), (38, 58, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Lush emerald & warm-moss orchard crown lobes (y=4..30)
    sculpt_tuft_lobe(c, 10, 21, 8, 5, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=811)
    sculpt_tuft_lobe(c, 38, 22, 8, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=812)
    sculpt_tuft_lobe(c, 24, 23, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=813)
    sculpt_tuft_lobe(c, 16, 13, 9, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=814)
    sculpt_tuft_lobe(c, 32, 14, 9, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=815)
    sculpt_tuft_lobe(c, 24, 8, 9, 5, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=816)

    # Plump floating-stem & hanging golden-orange glowing dirigible plums!
    plums = [
        (13, 8, True), (32, 9, True), (9, 27, False), (18, 27, False),
        (30, 28, False), (39, 28, False), (24, 16, True),
    ]
    for px, py, fl_up in plums:
        paint_dirigible_plum(c, px, py, float_up=fl_up)

    # Mossy orchard grass & fallen glowing fruit at roots
    stamp_pad(c, 10, 55, 7, 3, "moss", 4)
    stamp_pad(c, 31, 55, 7, 3, "foliage", 3)
    paint_dirigible_plum(c, 15, 56, float_up=True)

    cleanup_confetti_and_selout(c)
    staggered_foot_shadow(c, 8, 59, 32)
    return c


# ── 3. wz-w05-tree-twisted-wandwood (64x64, 4x4) ─────────────────────────────


def build_twisted_wandwood(ramps: PaletteRamps) -> MaterialCanvas:
    """Spiral-grained 3/4 ancient wand-maker tree with tiered lush green Keyaki foliage pads."""
    c = MaterialCanvas(64, 64, ramps)

    # Rear tiered foliage shelf pads
    sculpt_tuft_lobe(c, 14, 29, 10, 5, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=901)
    sculpt_tuft_lobe(c, 50, 28, 10, 5, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=902)

    # Twin helically-braided spiral-grained wandwood trunks + sculptural horizontal bonsai limbs!
    strand_a = [(26, 22, 5), (34, 30, 5), (26, 39, 6), (35, 48, 6), (25, 56, 6), (13, 58, 4)]
    strand_b = [(37, 23, 5), (28, 31, 5), (37, 40, 6), (28, 49, 6), (38, 56, 6), (50, 58, 4)]
    thick_limb(c, strand_b, "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, strand_a, "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)

    # Sweeping horizontal wandwood boughs reaching left & right tiers
    thick_limb(c, [(29, 33, 5), (17, 30, 4), (9, 28, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 32, 5), (47, 29, 4), (55, 27, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(27, 23, 4), (17, 17, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 23, 4), (46, 18, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Subtle glowing wand-core magic sap glints in the spiral bark grooves
    c.R(31, 35, 2, 3, "teal", 5)
    c.R(31, 44, 2, 3, "yellow", 4)
    stamp_pad(c, 15, 55, 7, 3, "moss", 4)
    stamp_pad(c, 42, 55, 7, 3, "moss", 3)

    # Distinct separated horizontal Keyaki bonsai-like foliage pads (clear air/limb notches between tiers!)
    sculpt_tuft_lobe(c, 11, 25, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=911)
    sculpt_tuft_lobe(c, 53, 24, 9, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=912)

    sculpt_tuft_lobe(c, 17, 15, 10, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=913)
    sculpt_tuft_lobe(c, 47, 16, 10, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=914)
    sculpt_tuft_lobe(c, 32, 18, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=915)

    sculpt_tuft_lobe(c, 25, 8, 10, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=916)
    sculpt_tuft_lobe(c, 38, 9, 10, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=917)

    cleanup_confetti_and_selout(c)
    staggered_foot_shadow(c, 11, 59, 42)
    return c


# ── 4. wz-w05-tree-spiderweb-snag (48x64, 3x4) ───────────────────────────────


def paint_silk_web_patch(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    sag: int,
) -> None:
    """Paint a thick 3-5px stepped white acromantula silk web hammock glinting with cyan magic dew."""
    w = max(4, x1 - x0)
    for i in range(w + 1):
        u = i / w
        px = x0 + i
        top_y = int(round(y0 + (y1 - y0) * u + sag * 4.0 * u * (1.0 - u)))
        span_h = 3 + (1 if 0.25 <= u <= 0.75 else 0) + (2 if 0.42 <= u <= 0.58 else 0)
        for dy in range(span_h):
            py = top_y + dy
            if dy == 0:
                c.P(px, py, "white", 6 if u < 0.65 else 5)
            elif dy < span_h - 1:
                band = (i // 2 + dy) % 3
                c.P(px, py, "white" if band != 2 else "coolwhite", 5 if band == 0 else 4)
            else:
                c.P(px, py, "coolwhite", 3)
    # Chunky 2x2 cyan magic dew glints beaded on the web
    mx, my = (x0 + x1) // 2, int(round((y0 + y1) * 0.5 + sag * 0.8)) + 1
    c.R(mx - 1, my, 2, 2, "teal", 5)
    c.P(mx - 1, my, "coolwhite", 5)


def build_spiderweb_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 gnarled deadwood tree draped in thick white silk webs glinting with cyan magic dew."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Gnarled bleached-and-darkwood dead snag trunk & claw-like bare wizard limbs!
    for y in range(24, 58):
        tf = max(0.0, (y - 44) / 13.0)
        lean = -1 if 30 <= y <= 40 else 0
        xl = int(round(19 - 6 * tf + lean))
        xr = int(round(29 + 6 * tf + lean))
        w = max(5, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            grain = h32(x // 2, y // 4, 109) % 3
            if fx < 0.24:
                c.P(x, y, "stone" if grain == 0 else "cedar", 4)
            elif fx < 0.54:
                c.P(x, y, "wood", 3 if grain != 2 else 2)
            elif fx < 0.80:
                c.P(x, y, "darkwood", 3)
            else:
                c.P(x, y, "darkwood", 1)

    # Jagged claw branches reaching upward & outward
    thick_limb(c, [(21, 28, 5), (12, 20, 4), (6, 13, 3), (8, 7, 2)], "stone", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(23, 25, 4), (20, 14, 3), (22, 5, 2)], "stone", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(27, 27, 5), (36, 19, 4), (42, 12, 3), (39, 6, 2)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(19, 36, 4), (10, 33, 3), (5, 35, 2)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(28, 37, 4), (38, 34, 3), (43, 36, 2)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    # Flared claw roots & dark acromantula trunk hollow with eerie cyan eyes/dew
    thick_limb(c, [(19, 50, 4), (11, 56, 4), (7, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(29, 50, 4), (37, 56, 4), (41, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    c.R(21, 38, 6, 10, "darkwood", 0)
    c.R(22, 41, 2, 2, "teal", 5)
    c.R(25, 41, 2, 2, "blue", 4)

    # 2. Thick white silk web hammocks, hanging silk cocoon & cyan magic dew glints!
    paint_silk_web_patch(c, 8, 9, 21, 7, sag=4)
    paint_silk_web_patch(c, 22, 8, 39, 10, sag=5)
    paint_silk_web_patch(c, 7, 17, 19, 26, sag=4)
    paint_silk_web_patch(c, 28, 25, 41, 17, sag=4)
    paint_silk_web_patch(c, 7, 34, 18, 37, sag=3)
    paint_silk_web_patch(c, 29, 37, 41, 35, sag=3)

    # Hanging wrapped white silk cocoon bundle under right fork (x=34..39, y=23..32)
    c.R(36, 21, 2, 3, "coolwhite", 4)
    c.R(34, 24, 5, 7, "white", 5)
    c.VL(34, 24, 7, "white", 6)
    c.VL(38, 24, 7, "coolwhite", 3)
    c.HL(35, 31, 3, "coolwhite", 2)
    c.R(35, 27, 2, 2, "teal", 5)

    # Damp moss & web anchor at roots
    stamp_pad(c, 9, 55, 6, 3, "moss", 3)
    stamp_pad(c, 33, 55, 6, 3, "teal", 3)
    paint_silk_web_patch(c, 11, 53, 21, 55, sag=2)

    cleanup_confetti_and_selout(c)
    staggered_foot_shadow(c, 7, 59, 35)
    return c


# ── 5. wz-w05-bush-glow-toadstool-giant (48x48, 3x3) ─────────────────────────


def paint_stalk(
    c: MaterialCanvas,
    x_top: int,
    y_top: int,
    x_bot: int,
    y_bot: int,
    w_top: int,
    w_bot: int,
) -> None:
    """Chunky 3-7px 3/4 glowing mushroom stalk with lit left side, cream core, coolwhite shade & under-cap shadow."""
    steps = max(1, y_bot - y_top)
    for k in range(steps + 1):
        f = k / steps
        y = y_top + k
        xc = round(x_top + (x_bot - x_top) * f)
        w = max(2, round(w_top + (w_bot - w_top) * f))
        x0 = xc - w // 2
        for i in range(w):
            if k <= 1:
                c.P(x0 + i, y, "teal" if i < w // 2 else "blue", 2 if i < w // 2 else 1)
            elif i == 0:
                c.P(x0 + i, y, "white", 6)
            elif i < max(2, w // 2):
                c.P(x0 + i, y, "cream", 5)
            elif i < w - 1:
                c.P(x0 + i, y, "coolwhite", 3)
            else:
                c.P(x0 + i, y, "coolwhite", 1)


def paint_glow_mushroom_cap(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rows: list[tuple[int, int, int]],
    mat: str,
    *,
    accent_mat: str = "teal",
    spots: list[tuple[int, int, int, int]] | None = None,
    spot_mat: str = "coolwhite",
) -> None:
    """Sculpt a stepped 3/4 bright teal/blue wizard toadstool cap with 40% lit top plane & glowing gills."""
    nr = len(rows)
    for idx, (dy, dx0, w) in enumerate(rows):
        y = cy + dy
        x0 = cx + dx0
        fy = idx / max(1, nr - 1)
        for i in range(w):
            x = x0 + i
            fx = i / max(1, w - 1)
            if idx == nr - 1:
                c.P(x, y, mat, 3 if fx < 0.28 else 1)
            elif fy <= 0.38 and fx <= 0.58:
                c.P(x, y, accent_mat if (fx <= 0.35 and fy <= 0.25) else mat, 5)
            elif fy <= 0.62 and fx <= 0.72:
                _, ct = tex_cluster(x, y, mat, 4, s=cx + cy, scale=3, amt=0.28)
                c.P(x, y, mat, max(3, min(5, ct)))
            elif fx > 0.82 or fy > 0.78:
                c.P(x, y, mat, 1 if (fx > 0.85 and fy > 0.55) else 2)
            else:
                c.P(x, y, mat, 3 if fx < 0.62 else 2)

    if spots:
        for sx, sy, sw, sh in spots:
            for j in range(sh):
                for i in range(sw):
                    px, py = cx + sx + i, cy + sy + j
                    if c.on(px, py):
                        c.P(px, py, spot_mat if (i + j <= (sw + sh) // 2) else accent_mat, 5)

    # Luminous 3/4 underside gill rim
    last_dy, last_dx0, last_w = rows[-1]
    gy = cy + last_dy + 1
    gx0 = cx + last_dx0 + 2
    gw = max(2, last_w - 4)
    for i in range(gw):
        c.P(gx0 + i, gy, "glass" if i >= gw // 2 else "coolwhite", 6 if i < gw // 2 else 4)


def build_bush_glow_toadstool_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 cluster of oversized cyan-and-blue glowing wizard mushrooms over mossy roots.

    HOOK: Bright teal/blue caps occupying all 3x3 (16x16) cells cleanly!
    """
    c = MaterialCanvas(48, 48, ramps)

    # 1. Gnarled mossy darkwood roots & lush forest moss cushions across x=4..43, y=31..43
    thick_limb(c, [(22, 33, 5), (12, 38, 5), (5, 41, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 33, 5), (36, 38, 5), (42, 41, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 6, 36, 10, 5, "moss", 4)
    stamp_pad(c, 17, 38, 13, 5, "foliage", 3)
    stamp_pad(c, 31, 37, 11, 5, "moss", 3)

    # 2. Back-right towering royal-BLUE wizard mushroom (occupies top-right & mid-right cells!)
    cap_tall_blue = [
        (-5, -4, 8), (-4, -6, 12), (-3, -8, 16), (-2, -9, 18),
        (-1, -9, 18), (0, -9, 18), (1, -8, 16),
    ]
    paint_stalk(c, 33, 14, 31, 36, 4, 6)
    paint_glow_mushroom_cap(
        c, 33, 11, cap_tall_blue, "blue", accent_mat="teal",
        spots=[(-5, -3, 3, 2), (1, -4, 3, 2), (3, -1, 2, 2)],
        spot_mat="coolwhite",
    )

    # 3. Giant hero center-left glowing CYAN-TEAL wizard toadstool (occupies top-left, top-mid, mid-left, mid-mid!)
    cap_hero_teal = [
        (-6, -5, 10), (-5, -8, 16), (-4, -10, 20), (-3, -11, 22),
        (-2, -12, 24), (-1, -12, 24), (0, -11, 22), (1, -9, 18),
    ]
    paint_stalk(c, 17, 18, 19, 39, 6, 8)
    paint_glow_mushroom_cap(
        c, 17, 15, cap_hero_teal, "teal", accent_mat="teal",
        spots=[(-7, -3, 3, 2), (-2, -5, 3, 2), (3, -3, 3, 2), (-3, -1, 2, 2)],
        spot_mat="coolwhite",
    )
    # Golden-white bioluminescent core highlights on hero cap
    c.R(11, 12, 2, 2, "yellow", 5)
    c.R(16, 10, 2, 2, "white", 6)

    # 4. Front-right medium bright BLUE-CYAN mushroom & front-left sprouting cyan cap!
    cap_med_blue = [
        (-4, -3, 7), (-3, -5, 11), (-2, -7, 14), (-1, -7, 14), (0, -6, 12),
    ]
    paint_stalk(c, 35, 29, 35, 40, 4, 5)
    paint_glow_mushroom_cap(
        c, 35, 27, cap_med_blue, "blue", accent_mat="teal",
        spots=[(-4, -2, 2, 2), (1, -3, 3, 2)],
        spot_mat="teal",
    )

    cap_sm_teal = [(-3, -3, 6), (-2, -4, 9), (-1, -5, 10), (0, -4, 8)]
    paint_stalk(c, 9, 33, 10, 40, 3, 4)
    paint_glow_mushroom_cap(
        c, 9, 32, cap_sm_teal, "teal", accent_mat="teal",
        spots=[(-2, -2, 2, 2), (1, -1, 2, 2)],
        spot_mat="coolwhite",
    )

    # Foreground moss tufts & glowing spore motes
    draw_tuft(c, 24, 40, 6, 3, "moss", 4, 2)
    c.R(25, 24, 2, 2, "teal", 5)
    c.R(42, 20, 2, 2, "yellow", 5)

    cleanup_confetti_and_selout(c, foliage_mats={"moss", "foliage"})
    staggered_foot_shadow(c, 4, 42, 40)
    return c


# ── 6. wz-w05-bush-mandrake-trio (32x32, 2x2) ────────────────────────────────


def paint_mandrake_rosette(c: MaterialCanvas, cx: int, cy: int, *, scale: int = 1) -> None:
    """Paint one tufty purple-rimmed lush green Mandrake herb rosette + peeking root crown."""
    # Peeking knobby mandrake root neck beneath leaves
    c.R(cx - 2, cy + 2, 5, 4, "cedar", 4)
    c.VL(cx - 2, cy + 2, 4, "cream", 5)
    c.VL(cx + 2, cy + 2, 4, "wood", 2)
    c.P(cx - 1, cy + 3, "darkwood", 1)
    c.P(cx + 1, cy + 3, "darkwood", 1)

    # Purple-plum outer leaf rims ("pink" 1..2 + "maple" 1..2) framing lush green inner blades!
    r = 6 + scale
    leaf_dirs = [(-r, -2, 5, 3), (r - 4, -2, 5, 3), (-r + 1, -5, 5, 3), (r - 5, -5, 5, 3), (-2, -6, 5, 3), (-3, 0, 6, 3)]
    for ox, oy, lw, lh in leaf_dirs:
        stamp_pad(c, cx + ox, cy + oy, lw, lh, "maple" if ox > 0 else "pink", 2 if ox <= 0 else 1)
    inner_leaves = [
        (-r + 1, -2, 4, 2, "foliage", 5),
        (r - 4, -2, 4, 2, "green", 4),
        (-r + 2, -4, 4, 2, "foliage", 6),
        (r - 5, -4, 4, 2, "foliage", 4),
        (-2, -5, 4, 3, "moss", 5),
        (-2, -1, 5, 2, "green", 5),
    ]
    for ox, oy, lw, lh, lmat, lt in inner_leaves:
        stamp_pad(c, cx + ox, cy + oy, lw, lh, lmat, lt)
    # Bright purple-pink central magic bud
    c.R(cx - 1, cy - 2, 2, 2, "pink", 4)


def build_bush_mandrake_trio(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 tufty purple-rimmed lush green magical herb rosettes in mossy forest soil."""
    c = MaterialCanvas(32, 32, ramps)

    # Rich 3/4 forest soil & mossy bed (x=3..28, y=16..27)
    for y in range(17, 28):
        ins = 3 if y in (17, 27) else (1 if y in (18, 26) else 0)
        for x in range(3 + ins, 29 - ins):
            _, st = tex_cluster(x, y, "soil", 3 if x < 16 else 2, s=31, scale=2, amt=0.35)
            c.P(x, y, "soil", max(1, min(4, st)))
    stamp_pad(c, 4, 21, 7, 4, "moss", 4)
    stamp_pad(c, 13, 23, 7, 4, "foliage", 3)
    stamp_pad(c, 21, 21, 7, 4, "moss", 3)

    # Trio of staggered Mandrake rosettes (back-center, front-left, front-right)
    paint_mandrake_rosette(c, 16, 11, scale=1)
    paint_mandrake_rosette(c, 10, 19, scale=0)
    paint_mandrake_rosette(c, 22, 20, scale=0)

    cleanup_confetti_and_selout(c, foliage_mats={"foliage", "green", "moss"})
    staggered_foot_shadow(c, 4, 28, 24)
    return c


# ── 7. wz-w05-bush-moonflower-shrub (32x32, 2x2) ─────────────────────────────


def paint_moonflower(c: MaterialCanvas, cx: int, cy: int, *, blue_tint: bool = True) -> None:
    """Paint a luminous 4x3 pale-blue and cream moonflower blossom with golden stamen."""
    outer = "blue" if blue_tint else "glass"
    c.R(cx - 2, cy - 1, 4, 3, outer, 5)
    c.R(cx - 2, cy - 1, 3, 2, "cream", 6)
    c.P(cx + 1, cy + 1, "blue", 3)
    c.P(cx - 1, cy, "yellow", 5)


def build_bush_moonflower_shrub(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 dark-emerald bush studded with luminous pale-blue and cream blossoms."""
    c = MaterialCanvas(32, 32, ramps)

    # Multi-lobed 3/4 dark-emerald & deep-teal Keyaki shrub mound
    sculpt_tuft_lobe(c, 10, 18, 7, 6, main_mat="green", sec_mat="teal", accent_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=951)
    sculpt_tuft_lobe(c, 22, 19, 7, 6, main_mat="midori", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=952)
    sculpt_tuft_lobe(c, 16, 12, 8, 6, main_mat="green", sec_mat="foliage", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=953)
    sculpt_tuft_lobe(c, 16, 20, 8, 6, main_mat="green", sec_mat="teal", top_t=4, mid_t=3, shd_t=1, seed=954)

    # Mossy base apron
    draw_tuft(c, 9, 25, 6, 3, "moss", 4, 2)
    draw_tuft(c, 22, 25, 6, 3, "teal", 3, 1)

    # 5 luminous pale-blue & cream moonflower blossoms!
    blossoms = [(12, 9, False), (20, 11, True), (8, 17, True), (16, 17, False), (23, 18, True)]
    for bx, by, bt in blossoms:
        paint_moonflower(c, bx, by, blue_tint=bt)

    cleanup_confetti_and_selout(c, foliage_mats={"green", "foliage", "teal", "midori", "moss"})
    staggered_foot_shadow(c, 4, 27, 24)
    return c


# ── 8. wz-w05-fern-arcane-fiddlehead (32x32, 2x2) ────────────────────────────


def paint_fern_frond(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    mat_hi: str = "teal",
    mat_lo: str = "green",
    hi_t: int = 5,
    lo_t: int = 2,
) -> None:
    """Paint a chunky 3-4px arched 3/4 fern frond with stepped pinnae leaflets."""
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            px = round(x0 + (x1 - x0) * s / steps)
            py = round(y0 + (y1 - y0) * s / steps)
            c.R(px - 1, py, 3, 2, mat_hi if s < steps * 0.65 else mat_lo, hi_t if s < steps * 0.45 else max(lo_t, hi_t - 1))
            c.P(px + 1, py + 1, mat_lo, lo_t)


def paint_fiddlehead_coil(c: MaterialCanvas, cx: int, y_base: int, y_coil: int, *, curl_dir: int = 1) -> None:
    """Paint a tall 2-3px fern shoot topped with a 4x4 spiral curled fiddlehead head."""
    for y in range(y_coil + 2, y_base + 1):
        c.P(cx, y, "teal", 4)
        c.P(cx + 1, y, "green", 2)
    # Chunky 4x4 spiral fiddlehead head
    hx = cx - 1 if curl_dir > 0 else cx - 2
    c.R(hx, y_coil - 1, 4, 4, "teal", 5)
    c.R(hx + 1, y_coil, 2, 2, "foliage", 6)
    c.P(hx + (3 if curl_dir > 0 else 0), y_coil + 2, "green", 2)


def build_fern_arcane_fiddlehead(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 curled teal-and-green fern fronds dusted with golden spore glints."""
    c = MaterialCanvas(32, 32, ramps)

    # Dark mossy root crown
    stamp_pad(c, 9, 21, 14, 6, "soil", 2)
    stamp_pad(c, 10, 20, 12, 5, "green", 2)

    # Radial arching 3/4 teal-and-green fern fronds (back fronds first, then front!)
    paint_fern_frond(c, [(14, 20), (9, 13), (5, 11)], mat_hi="teal", mat_lo="midori", hi_t=4, lo_t=2)
    paint_fern_frond(c, [(18, 20), (23, 13), (27, 12)], mat_hi="green", mat_lo="midori", hi_t=4, lo_t=1)
    paint_fern_frond(c, [(13, 22), (7, 19), (4, 21)], mat_hi="foliage", mat_lo="green", hi_t=5, lo_t=2)
    paint_fern_frond(c, [(19, 22), (25, 19), (28, 22)], mat_hi="teal", mat_lo="green", hi_t=4, lo_t=1)
    paint_fern_frond(c, [(15, 23), (11, 25), (8, 26)], mat_hi="foliage", mat_lo="green", hi_t=5, lo_t=2)
    paint_fern_frond(c, [(17, 23), (21, 25), (24, 26)], mat_hi="teal", mat_lo="midori", hi_t=4, lo_t=1)

    # 3 prominent spiral curled fiddlehead shoots rising from the center!
    paint_fiddlehead_coil(c, 15, 21, 6, curl_dir=-1)
    paint_fiddlehead_coil(c, 11, 21, 9, curl_dir=-1)
    paint_fiddlehead_coil(c, 20, 21, 10, curl_dir=1)

    # Glowing 2x2 golden spore glints dusted across fronds & fiddleheads!
    spores = [(6, 13), (15, 5), (24, 14), (9, 22), (21, 22)]
    for sx, sy in spores:
        c.R(sx, sy, 2, 2, "yellow", 5)
        c.P(sx + 1, sy + 1, "orange", 4)

    cleanup_confetti_and_selout(c, foliage_mats={"teal", "green", "foliage", "midori"})
    staggered_foot_shadow(c, 6, 27, 20)
    return c


BUILDERS = {
    "wz-w05-tree-starlight-spruce": build_starlight_spruce,
    "wz-w05-tree-golden-dirigible-plum": build_golden_dirigible_plum,
    "wz-w05-tree-twisted-wandwood": build_twisted_wandwood,
    "wz-w05-tree-spiderweb-snag": build_spiderweb_snag,
    "wz-w05-bush-glow-toadstool-giant": build_bush_glow_toadstool_giant,
    "wz-w05-bush-mandrake-trio": build_bush_mandrake_trio,
    "wz-w05-bush-moonflower-shrub": build_bush_moonflower_shrub,
    "wz-w05-fern-arcane-fiddlehead": build_fern_arcane_fiddlehead,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in BUILDERS.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
