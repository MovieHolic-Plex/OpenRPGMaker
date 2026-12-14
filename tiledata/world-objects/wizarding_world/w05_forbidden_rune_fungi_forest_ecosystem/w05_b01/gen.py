#!/usr/bin/env python3
"""w05_b01 generator: 8 palette-locked 3/4 wizarding forest landmarks & trees (OPRN v5 + Derek Yu v3.1).

Items:
  1. wz-w05-elder-rune-waterfall-oak (80x80, 5x5) - Ancient rune oak + cascading silver-blue waterfall
  2. wz-w05-elder-owl-apiary-tree    (80x80, 5x5) - Hollow ancient oak + candlelit study + golden beehive + owl
  3. wz-w05-grove-forbidden-firs     (80x64, 5x4) - Stand of 4 towering dark-teal firs + blue spore moss
  4. wz-w05-arch-rune-briar          (80x64, 5x4) - Walkable living arch (open x=24..55, y>=28) + runes + roses
  5. wz-w05-tree-ancient-rune-oak    (64x64, 4x4) - Broad emerald/teal oak + glowing cyan bark rune
  6. wz-w05-tree-silver-unicorn-birch(48x64, 3x4) - White-barked birch + seafoam-mint leaf shelves
  7. wz-w05-tree-whomping-willow     (64x64, 4x4) - Muscular knotted willow + drooping curtains + root hollow
  8. wz-w05-tree-amethyst-maple      (64x64, 4x4) - Multi-lobed crimson-pink maple + glowing petal drifts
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
    """Paint a stepped 2-5px chunky leaf, moss, flower, or bark cluster (never 1px confetti)."""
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
    """Sculpt a curved 3-7px 3D root or bough with 45-deg top-left lighting."""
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
    crevice_mats: tuple[str, ...] = ("foliage", "green", "moss", "midori", "teal", "pink", "maple", "red", "aka"),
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
                if g and g[0] in crevice_mats:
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


def draw_mossy_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    moss_mat: str = "moss",
    moss_hi: int = 4,
    moss_lo: int = 3,
    moss_left: bool = True,
) -> None:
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
    if h >= 6:
        c.VL(x + max(2, int(w * 0.52)), y + top_h, max(2, h - top_h - 1), "stone", 1)
    mx = x + 3 if moss_left else x + w // 2
    draw_tuft(c, mx, y + 1, max(4, w // 2), 3, moss_mat, moss_hi, moss_lo, crest_dx=-1)


def draw_curved_vine(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    width: int = 2,
    mat_l: str = "moss",
    mat_r: str = "foliage",
    lit_t: int = 4,
    shd_t: int = 1,
    tuft_at: tuple[int, int] | None = None,
) -> None:
    """Paint an organically swaying 2-3px hanging moss liana or briar vine."""
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dy_tot = max(1, abs(y1 - y0))
        for s in range(dy_tot + 1):
            x = int(round(x0 + (x1 - x0) * s / dy_tot))
            y = int(round(y0 + (y1 - y0) * s / dy_tot))
            w = 2 if (width == 3 and idx == len(pts) - 2 and s > dy_tot - 3) else width
            c.P(x, y, mat_l, lit_t if idx == 0 else max(2, lit_t - 1))
            if w == 3:
                c.P(x + 1, y, mat_l, max(2, lit_t - 1))
            c.P(x + w - 1, y, mat_r, shd_t)
    if tuft_at is not None:
        stamp_pad(c, tuft_at[0] - 1, tuft_at[1], 4, 3, mat_l, lit_t)
        c.HL(tuft_at[0], tuft_at[1] + 2, 3, mat_r, shd_t)


def draw_cyan_rune_glyph(c: MaterialCanvas, x: int, y: int, variant: int = 0) -> None:
    """Etch a chunky glowing cyan arcane rune into a dark bark/stone recess (zero 1px noise)."""
    c.R(x - 1, y - 1, 8, 10, "darkwood", 0)
    c.R(x, y, 6, 8, "teal", 2)
    if variant == 0:
        # Diamond-staff elder rune
        c.R(x + 2, y, 2, 8, "teal", 5)
        c.R(x, y + 2, 6, 2, "teal", 4)
        c.R(x + 1, y + 1, 4, 2, "teal", 5)
        c.R(x + 1, y + 5, 4, 2, "blue", 4)
        c.R(x + 2, y + 2, 2, 3, "coolwhite", 5)
    elif variant == 1:
        # Crescent-bind rune
        c.R(x + 1, y, 4, 2, "teal", 5)
        c.R(x, y + 2, 2, 4, "teal", 5)
        c.R(x + 2, y + 3, 4, 2, "teal", 4)
        c.R(x + 1, y + 6, 4, 2, "blue", 4)
        c.R(x + 1, y + 2, 2, 2, "coolwhite", 5)
    else:
        # Forked starlight rune
        c.R(x, y, 2, 3, "teal", 5)
        c.R(x + 4, y, 2, 3, "teal", 4)
        c.R(x + 1, y + 2, 4, 2, "teal", 5)
        c.R(x + 2, y + 4, 2, 4, "blue", 4)
        c.R(x + 2, y + 2, 2, 2, "coolwhite", 5)


def paint_small_glow_mushroom(c: MaterialCanvas, cx: int, y_bot: int, *, tall: bool = False, blue_cap: bool = False) -> None:
    """Paint a chunky 3/4 glowing cyan/blue toadstool at ancient tree roots."""
    sh = 4 if tall else 3
    c.R(cx - 1, y_bot - sh, 2, sh, "cream", 5)
    c.VL(cx, y_bot - sh, sh, "coolwhite", 3)
    cap_mat = "blue" if blue_cap else "teal"
    cy = y_bot - sh
    c.HL(cx - 2, cy - 2, 4, cap_mat, 5)
    c.HL(cx - 3, cy - 1, 6, cap_mat, 4)
    c.HL(cx - 3, cy - 1, 3, cap_mat, 5)
    c.HL(cx - 2, cy, 5, cap_mat, 2)
    c.R(cx - 1, cy - 2, 2, 2, "coolwhite", 5)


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
        "teal", "blue", "glass", "pink", "red", "maple", "aka",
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
            elif mat not in ("coolwhite", "yellow", "white", "cream"):
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


# ── 1. wz-w05-elder-rune-waterfall-oak (80x80, 5x5) ──────────────────────────


def build_elder_rune_waterfall_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """Monumental 3/4 ancient wizard oak carved with glowing cyan runes, overhanging a cascading silver-blue waterfall."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded bough lobes
    sculpt_tuft_lobe(c, 22, 31, 14, 8, main_mat="green", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 58, 32, 14, 8, main_mat="midori", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=102)

    # 2. Carved 3/4 mossy moonstone cliff ledge on right-center supporting the enchanted spring & waterfall
    c.box3(41, 38, 29, 9, 28, "flagstone", tt=4, ft=2, seed=15)
    c.F(43, 39, 25, 7, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", 4, s=21, scale=3, amt=0.35))
    draw_mossy_boulder(c, 61, 56, 13, 12, moss_mat="moss", moss_left=False)
    draw_mossy_boulder(c, 36, 58, 11, 11, moss_mat="teal", moss_hi=3, moss_lo=2, moss_left=True)
    stamp_pad(c, 42, 38, 8, 4, "moss", 4)
    stamp_pad(c, 62, 39, 7, 4, "moss", 3)

    # 3. Upper spring basin & CASCADING SILVER-BLUE WATERFALL (y=41..71 => 30px vertical water run!)
    # Upper brimming spring pool on the 3/4 cliff top (x=48..63, y=40..46)
    c.R(48, 40, 15, 6, "blue", 3)
    c.R(49, 41, 13, 4, "teal", 4)
    c.HL(50, 41, 9, "teal", 5)
    c.HL(51, 43, 7, "coolwhite", 5)

    # Plunging multi-stream waterfall curtain (x=49..62, y=45..71 -> 27px vertical fall + intermediate rock shelf splash!)
    for wy in range(45, 72):
        for wx in range(49, 63):
            rel = wx - 49
            band = (wy // 3 + rel // 2) % 4
            if rel in (0, 13):
                c.P(wx, wy, "blue", 2 if rel == 0 else 1)
            elif rel in (2, 3, 8, 9):
                c.P(wx, wy, "teal", 5 if band in (0, 1) else 4)
            elif rel in (4, 5):
                c.P(wx, wy, "coolwhite" if band == 0 else "glass", 5 if band == 0 else 6)
            elif rel in (6, 7):
                c.P(wx, wy, "blue", 4 if band != 2 else 5)
            else:
                c.P(wx, wy, "teal" if band < 2 else "blue", 3)

    # Mid-fall mossy rock step & silver-cyan foam crest (y=56..58)
    c.R(47, 56, 4, 3, "stone", 3)
    c.R(61, 56, 4, 3, "stone", 2)
    c.R(49, 55, 13, 2, "coolwhite", 5)
    c.HL(50, 57, 11, "teal", 5)

    # Plunge pool at base of waterfall (x=40..73, y=68..76) with shimmering cyan ripples & foam
    for py in range(68, 76):
        ins = 3 if py in (68, 75) else (1 if py in (69, 74) else 0)
        for px in range(40 + ins, 74 - ins):
            if py == 68 or py == 75:
                c.P(px, py, "stone", 3 if py == 68 else 1)
            else:
                w_band = ((px // 3) + py) % 4
                c.P(px, py, "blue" if w_band < 2 else "teal", 3 if w_band in (0, 2) else 4)
    # Waterfall impact foam cushion
    c.R(48, 69, 15, 3, "teal", 5)
    c.R(50, 70, 11, 2, "coolwhite", 5)
    c.HL(44, 72, 7, "glass", 6)
    c.HL(61, 73, 7, "teal", 5)

    # 4. Monumental Ancient Wizard Oak Trunk (left-center x=14..42, y=34..74) overhanging the waterfall!
    thick_limb(c, [(26, 39, 7), (15, 31, 6), (8, 26, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 39, 7), (49, 32, 6), (63, 29, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    for y in range(34, 74):
        tf = max(0.0, (y - 48) / 24.0)
        sway = -1 if y < 48 else 0
        xl = int(round(19 - 7 * tf + sway))
        xr = int(round(37 + 6 * tf))
        w = max(6, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 3, y // 5, 41) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate != 2 else "wood", 5 if fx < 0.13 else 4)
            elif fx < 0.54:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)

    # Sweeping 3D root buttresses gripping both forest ground and the waterfall cliff!
    thick_limb(c, [(21, 56, 6), (14, 66, 6), (8, 74, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 58, 6), (25, 69, 6), (23, 76, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 55, 6), (41, 63, 5), (45, 69, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    c.R(15, 68, 7, 7, "darkwood", 0)
    c.R(31, 67, 7, 7, "darkwood", 0)

    # Glowing CYAN RUNES carved into the monumental oak bark & cliff keystone!
    draw_cyan_rune_glyph(c, 25, 45, variant=0)
    draw_cyan_rune_glyph(c, 22, 57, variant=1)
    c.R(43, 47, 4, 6, "teal", 4)
    c.R(44, 48, 2, 4, "coolwhite", 5)

    # Moss pads & glowing wizard mushrooms around roots
    stamp_pad(c, 13, 71, 7, 4, "moss", 4)
    stamp_pad(c, 29, 72, 7, 4, "teal", 3)
    paint_small_glow_mushroom(c, 12, 73, tall=True, blue_cap=False)
    paint_small_glow_mushroom(c, 17, 75, tall=False, blue_cap=True)
    paint_small_glow_mushroom(c, 37, 74, tall=False, blue_cap=False)

    # Swaying enchanted cyan-tipped moss lianas over the waterfall
    draw_curved_vine(c, [(55, 31), (56, 38), (55, 44)], width=2, mat_l="teal", mat_r="green", lit_t=5, shd_t=2)
    draw_curved_vine(c, [(68, 30), (69, 40), (68, 49)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(68, 41))
    draw_curved_vine(c, [(10, 29), (11, 40), (10, 49)], width=2, mat_l="moss", mat_r="green", lit_t=4, tuft_at=(10, 40))

    # 5. Monumental 3-tier emerald & arcane-teal Keyaki crown (y=3..38)
    sculpt_tuft_lobe(c, 14, 26, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 65, 27, 12, 7, main_mat="green", sec_mat="teal", accent_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=112)
    sculpt_tuft_lobe(c, 39, 29, 14, 7, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=113)

    sculpt_tuft_lobe(c, 21, 18, 13, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=114)
    sculpt_tuft_lobe(c, 57, 19, 13, 7, main_mat="foliage", sec_mat="teal", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 39, 19, 14, 7, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=116)

    sculpt_tuft_lobe(c, 27, 10, 12, 6, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=117)
    sculpt_tuft_lobe(c, 50, 11, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=118)
    sculpt_tuft_lobe(c, 38, 7, 12, 5, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=2, seed=119)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(7, 75, 66, h=2, mat="ink", t=0)
    return c


# ── 2. wz-w05-elder-owl-apiary-tree (80x80, 5x5) ─────────────────────────────


def build_elder_owl_apiary_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """Massive 3/4 hollow ancient oak with warm candlelit wizard study nook, hanging golden beehive, and glowing mushrooms."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded bough pockets & sturdy lateral limbs (right limb holds golden beehive, left holds wizard owl!)
    sculpt_tuft_lobe(c, 19, 30, 13, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 60, 31, 13, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=202)

    thick_limb(c, [(31, 41, 7), (19, 36, 6), (11, 35, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(47, 41, 7), (58, 36, 6), (68, 35, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    # 2. Massive hollow ancient oak trunk (x=21..56, y=35..75)
    for y in range(35, 75):
        tf = max(0.0, (y - 47) / 26.0)
        xl = int(round(25 - 8 * tf))
        xr = int(round(52 + 8 * tf))
        w = max(8, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 3, y // 5, 77) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate != 2 else "wood", 5 if fx < 0.13 else 4)
            elif fx < 0.54:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)

    # Flared root buttresses framing the study doorway
    thick_limb(c, [(25, 55, 6), (17, 66, 6), (11, 75, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(30, 57, 5), (26, 68, 5), (24, 76, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(48, 57, 5), (51, 68, 5), (53, 76, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(52, 55, 6), (60, 66, 6), (66, 75, 5)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. WARM CANDLELIT WIZARD STUDY NOOK inside the grand arched trunk hollow (x=30..47, y=48..74)
    for hy in range(48, 75):
        arch_shrink = max(0, (53 - hy)) if hy < 53 else 0
        hx0, hx1 = 30 + arch_shrink, 47 - arch_shrink
        for hx in range(hx0, hx1 + 1):
            # Warm candlelit amber/floorwood interior gradient radiating from candle at (36, 59)
            dist = math.hypot(hx - 36.5, hy - 59.5)
            if hx in (hx0, hx1) or hy == 48:
                c.P(hx, hy, "darkwood", 1 if hx == hx0 else 0)
            elif dist < 4.8:
                c.P(hx, hy, "orange", 4 if dist < 2.8 else 3)
            elif dist < 8.0:
                c.P(hx, hy, "floorwood", 4 if dist < 6.2 else 3)
            else:
                c.P(hx, hy, "darkwood", 2 if hy > 68 else 1)

    # Study wooden desk, open grimoire scroll, potion phial & bright flickering candle!
    c.R(32, 63, 13, 3, "floorwood", 4)
    c.HL(32, 63, 13, "yellow", 4)       # Warm candlelit desk top edge
    c.R(32, 66, 3, 7, "wood", 2)         # Left desk leg
    c.R(42, 66, 3, 7, "darkwood", 1)     # Right desk leg
    c.R(31, 72, 16, 3, "floorwood", 3)   # Warm lit wooden study threshold step
    c.HL(32, 72, 13, "cedar", 5)
    # Open spellbook on desk (x=38..43, y=60..62)
    c.R(38, 61, 6, 2, "cream", 6)
    c.P(40, 61, "red", 3)
    # Wax candle + bright golden-yellow flame at (34..36, 57..62)
    c.R(34, 59, 2, 4, "cream", 5)
    c.R(34, 56, 2, 3, "yellow", 5)
    c.P(35, 55, "orange", 4)
    c.P(34, 57, "white", 6)
    # Tiny upper book shelf inside hollow
    c.HL(33, 53, 11, "wood", 3)
    c.R(34, 50, 2, 3, "red", 4)
    c.R(36, 50, 2, 3, "blue", 4)
    c.R(39, 51, 3, 2, "teal", 4)

    # 4. HANGING BRIGHT YELLOW GOLDEN BEEHIVE under right lateral bough (x=57..68, y=38..53)
    c.R(62, 36, 2, 3, "straw", 4)  # Sturdy hanging rope
    hive_tiers = [
        (39, 59, 8, 5, 4),
        (41, 57, 12, 5, 4),
        (43, 56, 14, 5, 3),
        (45, 56, 14, 4, 3),
        (47, 57, 12, 4, 2),
        (49, 59, 8, 3, 2),
    ]
    for hy, hx, hw, yt_hi, yt_lo in hive_tiers:
        for dx in range(hw):
            frac = dx / max(1, hw - 1)
            tone = yt_hi if frac < 0.45 else (yt_lo if frac < 0.78 else max(1, yt_lo - 1))
            c.P(hx + dx, hy, "yellow", tone)
            c.P(hx + dx, hy + 1, "orange" if dx > hw // 2 else "yellow", max(1, tone - 1))
    # Dark hive entrance hole + dripping golden honey + 2x2 orbiting golden bees!
    c.R(62, 45, 3, 3, "darkwood", 0)
    c.HL(61, 44, 4, "yellow", 5)
    c.R(60, 51, 2, 3, "yellow", 5)  # Luminous honey drip
    c.R(53, 41, 2, 2, "yellow", 5)  # Orbiting bee 1
    c.P(54, 40, "white", 6)
    c.R(71, 44, 2, 2, "yellow", 5)  # Orbiting bee 2
    c.P(72, 43, "white", 6)

    # 5. Perched Wizard Owl on left bough (x=13..19, y=28..36)
    c.R(14, 29, 5, 7, "cedar", 4)
    c.R(15, 31, 3, 4, "cream", 5)
    c.R(13, 28, 6, 3, "wood", 4)
    c.P(14, 29, "yellow", 5)
    c.P(17, 29, "yellow", 5)
    c.P(15, 30, "orange", 4)

    # 6. Moss cushions & glowing cyan/blue wizard mushrooms on the roots!
    stamp_pad(c, 13, 71, 8, 4, "moss", 4)
    stamp_pad(c, 56, 71, 9, 4, "moss", 3)
    paint_small_glow_mushroom(c, 16, 73, tall=True, blue_cap=False)
    paint_small_glow_mushroom(c, 21, 75, tall=False, blue_cap=True)
    paint_small_glow_mushroom(c, 58, 73, tall=True, blue_cap=True)
    paint_small_glow_mushroom(c, 63, 75, tall=False, blue_cap=False)

    # 7. Lush multi-tiered ancient oak canopy (y=3..35, keeping beehive & owl silhouettes clearly visible!)
    sculpt_tuft_lobe(c, 14, 22, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 65, 23, 12, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=212)
    sculpt_tuft_lobe(c, 39, 28, 15, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=213)

    sculpt_tuft_lobe(c, 22, 15, 13, 7, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=214)
    sculpt_tuft_lobe(c, 56, 16, 13, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=215)
    sculpt_tuft_lobe(c, 39, 17, 14, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=216)

    sculpt_tuft_lobe(c, 28, 9, 11, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=217)
    sculpt_tuft_lobe(c, 50, 10, 11, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=218)
    sculpt_tuft_lobe(c, 39, 6, 12, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=219)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 76, 60, h=2, mat="ink", t=0)
    return c


# ── 3. wz-w05-grove-forbidden-firs (80x64, 5x4) ──────────────────────────────


def paint_enchanted_fir_cone(
    c: MaterialCanvas,
    cx: int,
    y_apex: int,
    y_skirt: int,
    max_hw: int,
    *,
    lit_bias: int = 0,
    seed: int = 1,
) -> None:
    """Paint one 3/4 towering dark-teal enchanted fir with 5-6 stepped needle tiers."""
    # Trunk base
    for ty in range(y_skirt - 6, y_skirt + 8):
        fl = max(0, (ty - y_skirt) // 2)
        for tx in range(cx - 2 - fl, cx + 3 + fl):
            fx = (tx - (cx - 2 - fl)) / max(1, 4 + 2 * fl)
            c.P(tx, ty, "wood" if fx < 0.6 else "darkwood", 4 if fx < 0.28 else (2 if fx < 0.65 else 1))

    n_tiers = 5 if (y_skirt - y_apex) < 38 else 6
    span = y_skirt - y_apex
    for idx in range(n_tiers - 1, -1, -1):
        # Paint bottom tiers first or top tiers? Actually bottom-to-top with cast shadow under each upper skirt!
        pass
    # Build tier list from bottom (largest) to top (apex) so upper tiers overlap & cast shadow on lower tiers!
    for idx in range(n_tiers):
        # idx=0 is lowest widest tier, idx=n_tiers-1 is apex
        f_top = 1.0 - (idx + 1) / n_tiers
        f_bot = 1.0 - idx / n_tiers + (0.14 if idx > 0 else 0.0)
        yt = y_apex + int(round(span * f_top * 0.86))
        yb = y_apex + int(round(span * min(1.0, f_bot)))
        hw = max(4, int(round(3 + (max_hw - 3) * (min(1.0, f_bot) ** 0.88))))
        th = max(4, yb - yt)

        # Cast dark inter-tier shadow onto lower needle skirt
        if idx > 0:
            for sx in range(cx - hw + 1, cx + hw):
                dn = (sx - cx) / max(1.0, hw)
                sy0 = yb + int(round(1.8 * (1.0 - dn * dn)))
                for sy in (sy0, sy0 + 1):
                    g = c.get(sx, sy)
                    if g and g[0] in ("midori", "teal", "green", "blue"):
                        c.P(sx, sy, "midori", 0 if sy == sy0 else 1)

        for y in range(yt, yb):
            tp = (y - yt) / max(1.0, th - 1)
            chw = max(2, int(round(2 + (hw - 2) * (tp ** 0.85))))
            for x in range(cx - chw, cx + chw + 1):
                nx = (x - cx) / max(1.0, chw)
                py = y + int(round(1.8 * (1.0 - nx * nx) * tp))
                lit = -nx * 0.68 + (0.36 - tp * 0.48) + lit_bias * 0.14
                if lit > 0.42:
                    c.P(x, py, "teal" if (x + idx) % 3 == 0 else "midori", min(6, 5 + max(0, lit_bias)))
                elif lit > 0.12:
                    c.P(x, py, "midori", 4)
                elif lit > -0.20:
                    use_t = ((x // 3) + idx + seed) % 2 == 0
                    c.P(x, py, "teal" if use_t else "midori", 2 if use_t else 3)
                elif lit > -0.50:
                    c.P(x, py, "midori", 1)
                else:
                    c.P(x, py, "blue" if (y + idx) % 3 == 0 else "midori", 0)

        # Chunky serrated needle-tuft tabs along skirt hem
        nb = max(3, hw // 3 + 1)
        for b in range(nb):
            u = -1.0 + 2.0 * b / max(1, nb - 1) if nb > 1 else 0.0
            bx = cx + int(round(u * (hw - 2)))
            by = yb - 1 + int(round(1.8 * (1.0 - u * u)))
            if u < -0.2:
                draw_tuft(c, bx, by - 1, 4, 3, "teal", 4, 3, crest_dx=-1)
            elif u < 0.3:
                draw_tuft(c, bx, by - 1, 4, 3, "midori", 4, 2)
            else:
                draw_tuft(c, bx, by - 1, 3, 3, "midori", 2, 0, crest_dx=1)

    c.R(cx - 1, y_apex, 2, 3, "teal", 4)
    c.P(cx + 1, y_apex + 1, "midori", 2)


def build_grove_forbidden_firs(ramps: PaletteRamps) -> MaterialCanvas:
    """Brooding 3/4 stand of 4 towering dark-teal enchanted firs with glowing blue spore moss at their roots."""
    c = MaterialCanvas(80, 64, ramps)

    # Back two towering firs (higher on Y ground plane: y_skirt=46..47)
    paint_enchanted_fir_cone(c, 32, 3, 46, 15, lit_bias=0, seed=11)
    paint_enchanted_fir_cone(c, 52, 6, 47, 14, lit_bias=-1, seed=22)

    # Mossy forest floor boulders bridging the grove
    draw_mossy_boulder(c, 37, 48, 13, 9, moss_mat="teal", moss_hi=4, moss_lo=2, moss_left=True)
    draw_mossy_boulder(c, 21, 50, 11, 8, moss_mat="blue", moss_hi=4, moss_lo=2, moss_left=True)

    # Front two flanking firs (lower on Y ground plane: y_skirt=50..51)
    paint_enchanted_fir_cone(c, 15, 11, 50, 13, lit_bias=1, seed=33)
    paint_enchanted_fir_cone(c, 66, 13, 51, 12, lit_bias=-1, seed=44)

    # Glowing blue & cyan spore moss cushions + tiny bioluminescent spore caps across all 4 root bases!
    spore_pads = [
        (8, 55, 7, 3, "blue", 4), (11, 54, 4, 2, "teal", 5),
        (25, 54, 8, 4, "teal", 3), (27, 54, 4, 2, "blue", 5),
        (41, 55, 9, 3, "blue", 3), (43, 54, 5, 2, "teal", 5),
        (58, 56, 8, 3, "teal", 3), (61, 55, 4, 2, "blue", 4),
        (17, 56, 6, 3, "moss", 3), (50, 54, 6, 3, "moss", 2),
    ]
    for sx, sy, sw, sh, smat, st in spore_pads:
        stamp_pad(c, sx, sy, sw, sh, smat, st)
    c.R(13, 55, 2, 2, "coolwhite", 5)
    c.R(29, 54, 2, 2, "coolwhite", 5)
    c.R(45, 54, 2, 2, "coolwhite", 5)
    paint_small_glow_mushroom(c, 36, 58, tall=False, blue_cap=True)
    paint_small_glow_mushroom(c, 56, 58, tall=False, blue_cap=False)

    cleanup_confetti_and_selout(c, foliage_mats={"midori", "teal", "moss"})
    c.foot_shadow(7, 58, 66, h=2, mat="ink", t=0)
    return c


# ── 4. wz-w05-arch-rune-briar (80x64, 5x4) ───────────────────────────────────


def paint_briar_rose(c: MaterialCanvas, cx: int, cy: int, *, bright: bool = True) -> None:
    """Paint a chunky 4x3 pink-violet enchanted briar rose blossom (zero 1px speckles)."""
    c.R(cx - 2, cy - 1, 4, 3, "pink", 4 if bright else 3)
    c.R(cx - 2, cy - 1, 2, 2, "pink", 5 if bright else 4)
    c.R(cx, cy, 2, 2, "maple", 3 if bright else 2)
    c.P(cx - 1, cy, "cream", 6 if bright else 5)
    c.P(cx + 1, cy + 1, "pink", 1)


def build_arch_rune_briar(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 living archway of twisted oak boughs, glowing cyan rune stones, and pink-violet briar roses.

    HOOK: Open 2-tile center walkway strictly clear at x=24..55, y>=28!
    """
    c = MaterialCanvas(80, 64, ramps)

    # 1. Left & right carved 3/4 rune-stone plinth pillars (strictly outside x=24..55!)
    # Left stone plinth: x=6..21, y=36..58
    c.box3(6, 36, 16, 7, 16, "flagstone", tt=4, ft=2, seed=51)
    draw_cyan_rune_glyph(c, 11, 45, variant=0)
    stamp_pad(c, 6, 35, 7, 4, "moss", 4)

    # Right stone plinth: x=58..73, y=37..58
    c.box3(58, 37, 16, 7, 15, "flagstone", tt=4, ft=2, seed=52)
    draw_cyan_rune_glyph(c, 63, 46, variant=2)
    stamp_pad(c, 66, 36, 7, 4, "moss", 3)

    # 2. Twisted ancient oak trunks gripping the rune stones & arching overhead (y <= 26 in center!)
    # Left gnarled oak trunk & roots (x=3..22)
    thick_limb(c, [(8, 58, 5), (7, 44, 6), (11, 28, 6), (20, 19, 6), (34, 15, 6), (45, 15, 6)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(19, 58, 4), (20, 45, 4), (17, 30, 5), (26, 21, 5), (40, 18, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # Right gnarled oak trunk & roots (x=57..76)
    thick_limb(c, [(71, 58, 5), (72, 44, 6), (68, 28, 6), (59, 19, 6), (45, 15, 6)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(59, 58, 4), (59, 45, 4), (62, 30, 5), (53, 21, 5), (40, 18, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Flared outer root toes
    stamp_pad(c, 3, 56, 6, 3, "cedar", 4)
    stamp_pad(c, 17, 57, 6, 3, "wood", 3)
    stamp_pad(c, 57, 57, 6, 3, "wood", 2)
    stamp_pad(c, 71, 56, 6, 3, "darkwood", 1)

    # 3. Overhead living bough canopy lobes (kept cleanly above y=26 in the center x=24..55!)
    sculpt_tuft_lobe(c, 12, 22, 10, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=301)
    sculpt_tuft_lobe(c, 67, 23, 10, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=302)
    sculpt_tuft_lobe(c, 22, 13, 11, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=303)
    sculpt_tuft_lobe(c, 57, 14, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=304)
    sculpt_tuft_lobe(c, 33, 10, 10, 6, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=305)
    sculpt_tuft_lobe(c, 47, 11, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=306)

    # Glowing cyan keystone rune stone nestled in the top center arch crown (x=37..42, y=14..23)
    c.R(36, 14, 8, 9, "stone", 2)
    c.R(37, 15, 6, 7, "teal", 4)
    c.R(38, 16, 4, 5, "teal", 5)
    c.R(39, 17, 2, 3, "coolwhite", 5)

    # Climbing thorny briar vines & lush pink-violet enchanted briar roses on pillars & arch!
    stamp_pad(c, 4, 43, 5, 6, "foliage", 3)
    stamp_pad(c, 18, 39, 5, 5, "green", 3)
    stamp_pad(c, 57, 40, 5, 5, "green", 2)
    stamp_pad(c, 71, 44, 5, 6, "foliage", 2)

    roses = [
        (10, 21, True), (19, 14, True), (28, 11, True), (32, 19, True),
        (48, 18, False), (52, 11, True), (61, 15, False), (69, 22, False),
        (6, 46, True), (19, 41, True), (59, 42, False), (73, 47, False),
        (8, 56, True), (71, 55, False),
    ]
    for rx, ry, br in roses:
        paint_briar_rose(c, rx, ry, bright=br)

    cleanup_confetti_and_selout(c)

    # Grounded 2px foot shadows ONLY under left & right pillars
    c.foot_shadow(3, 59, 20, h=2, mat="ink", t=0)
    c.foot_shadow(57, 59, 20, h=2, mat="ink", t=0)

    # Enforce strict walkable 2-tile center corridor: x=24..55, y>=28 completely transparent!
    c.R(24, 28, 32, 36, None)
    return c


# ── 5. wz-w05-tree-ancient-rune-oak (64x64, 4x4) ─────────────────────────────


def build_ancient_rune_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """Broad 3/4 emerald-and-teal canopy oak with glowing cyan arcane glyph etched into gnarled darkwood bark."""
    c = MaterialCanvas(64, 64, ramps)

    # Rear shaded bough lobes
    sculpt_tuft_lobe(c, 15, 25, 11, 6, main_mat="green", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=401)
    sculpt_tuft_lobe(c, 49, 26, 11, 6, main_mat="midori", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=402)

    # Spreading limbs & gnarled darkwood/oak trunk (x=22..41, y=31..57)
    thick_limb(c, [(27, 34, 6), (17, 28, 5), (10, 25, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(37, 34, 6), (47, 29, 5), (54, 26, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    for y in range(31, 58):
        tf = max(0.0, (y - 43) / 14.0)
        xl, xr = int(round(24 - 6 * tf)), int(round(39 + 6 * tf))
        w = max(5, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 3, y // 4, 88) % 3
            if fx < 0.25:
                c.P(x, y, "cedar" if plate == 0 else "wood", 5 if fx < 0.14 else 4)
            elif fx < 0.55:
                c.P(x, y, "wood", 3 if plate != 1 else 4)
            elif fx < 0.80:
                c.P(x, y, "darkwood", 3)
            else:
                c.P(x, y, "darkwood", 1)

    # Flared root buttresses spanning into outer columns (x=10..53, y=50..59 -> occupies all 4x4 cells!)
    thick_limb(c, [(24, 48, 5), (16, 54, 5), (10, 58, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 50, 5), (29, 58, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(39, 48, 5), (47, 54, 5), (53, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Etched glowing cyan arcane rune glyph in trunk heart + mossy root pads & hanging arcane lianas
    draw_cyan_rune_glyph(c, 29, 40, variant=0)
    draw_curved_vine(c, [(10, 26), (11, 34), (10, 41)], width=2, mat_l="teal", mat_r="moss", lit_t=4, shd_t=2)
    draw_curved_vine(c, [(53, 27), (52, 35), (53, 42)], width=2, mat_l="moss", mat_r="green", lit_t=4, shd_t=1)
    stamp_pad(c, 11, 55, 6, 4, "moss", 4)
    stamp_pad(c, 20, 55, 6, 4, "teal", 3)
    stamp_pad(c, 42, 55, 7, 4, "moss", 3)
    paint_small_glow_mushroom(c, 15, 58, tall=False, blue_cap=False)

    # Broad 8-lobe emerald-and-teal Keyaki canopy (y=3..35)
    sculpt_tuft_lobe(c, 12, 21, 10, 6, main_mat="foliage", sec_mat="teal", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=411)
    sculpt_tuft_lobe(c, 52, 22, 10, 6, main_mat="green", sec_mat="teal", top_t=4, mid_t=2, shd_t=1, seed=412)
    sculpt_tuft_lobe(c, 25, 24, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=413)
    sculpt_tuft_lobe(c, 39, 24, 10, 6, main_mat="green", sec_mat="teal", top_t=4, mid_t=3, shd_t=1, seed=414)

    sculpt_tuft_lobe(c, 18, 14, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=415)
    sculpt_tuft_lobe(c, 45, 15, 11, 6, main_mat="green", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=416)
    sculpt_tuft_lobe(c, 32, 15, 11, 6, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=417)

    sculpt_tuft_lobe(c, 26, 8, 10, 5, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=418)
    sculpt_tuft_lobe(c, 38, 9, 9, 5, main_mat="green", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=419)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 46, h=2, mat="ink", t=0)
    return c


# ── 6. wz-w05-tree-silver-unicorn-birch (48x64, 3x4) ─────────────────────────


def paint_birch_shaft(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    notches: list[tuple[int, int, int]],
) -> None:
    """Sculpt a luminous white-barked enchanted birch trunk with dark horizontal lenticel notches."""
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
                px, py = int(round(cx)) + o, int(round(cy))
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.34:
                    c.P(px, py, "white", 6)
                elif frac <= 0.66:
                    c.P(px, py, "white", 5)
                elif frac <= 0.86:
                    c.P(px, py, "coolwhite", 3)
                else:
                    c.P(px, py, "coolwhite", 1)
    for nx, ny, nw in notches:
        c.HL(nx, ny, nw, "kuro", 2)
        c.HL(nx, ny + 1, max(2, nw - 1), "coolwhite", 2)


def build_silver_unicorn_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """Luminous 3/4 white-barked enchanted birch with seafoam-and-mint shimmering leaf shelves."""
    c = MaterialCanvas(48, 64, ramps)

    # Rear seafoam foliage pockets
    sculpt_tuft_lobe(c, 14, 24, 9, 5, main_mat="midori", sec_mat="teal", top_t=4, mid_t=2, shd_t=1, seed=501)
    sculpt_tuft_lobe(c, 35, 25, 9, 5, main_mat="midori", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=502)

    # Graceful forked white birch limbs & main trunk + flaring silver roots into all 3 bottom tiles (x=9..38)
    paint_birch_shaft(
        c,
        [(15, 23, 3), (21, 32, 4), (23, 44, 6), (23, 55, 7)],
        notches=[(21, 35, 3), (20, 41, 3), (23, 47, 3), (21, 52, 4)],
    )
    paint_birch_shaft(
        c,
        [(33, 24, 3), (26, 33, 4)],
        notches=[(29, 28, 2)],
    )
    thick_limb(c, [(21, 52, 4), (14, 56, 4), (9, 58, 3)], "white", "coolwhite", "coolwhite", lit_t=6, mid_t=4, shd_t=1)
    thick_limb(c, [(26, 52, 4), (33, 56, 4), (38, 58, 3)], "white", "coolwhite", "coolwhite", lit_t=5, mid_t=3, shd_t=1)

    # Shimmering mint moss & fallen silver-cyan leaves at roots
    stamp_pad(c, 9, 55, 6, 3, "teal", 4)
    stamp_pad(c, 20, 56, 7, 3, "midori", 5)
    stamp_pad(c, 33, 55, 6, 3, "teal", 3)
    c.R(12, 56, 2, 2, "coolwhite", 5)
    c.R(35, 56, 2, 2, "coolwhite", 4)

    # Tiered seafoam-and-mint shimmering leaf shelves (y=3..31)
    sculpt_tuft_lobe(c, 11, 21, 8, 5, main_mat="teal", sec_mat="midori", accent_mat="green", top_t=5, mid_t=4, shd_t=1, seed=511)
    sculpt_tuft_lobe(c, 37, 22, 8, 5, main_mat="midori", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=512)
    sculpt_tuft_lobe(c, 24, 23, 10, 5, main_mat="teal", sec_mat="green", accent_mat="midori", top_t=5, mid_t=4, shd_t=1, seed=513)

    sculpt_tuft_lobe(c, 15, 14, 9, 5, main_mat="teal", sec_mat="midori", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=514)
    sculpt_tuft_lobe(c, 33, 15, 9, 5, main_mat="green", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=515)
    sculpt_tuft_lobe(c, 24, 15, 9, 5, main_mat="teal", sec_mat="midori", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=516)

    sculpt_tuft_lobe(c, 23, 8, 10, 5, main_mat="midori", sec_mat="teal", accent_mat="coolwhite", top_t=6, mid_t=5, shd_t=2, seed=517)
    # Shimmering moonlit mint crests
    draw_tuft(c, 19, 6, 4, 2, "coolwhite", 5, 4, crest_dx=-1)
    draw_tuft(c, 11, 12, 4, 2, "coolwhite", 5, 4, crest_dx=-1)
    draw_tuft(c, 28, 13, 4, 2, "teal", 5, 4, crest_dx=-1)

    cleanup_confetti_and_selout(c, foliage_mats={"teal", "midori", "green"})
    c.foot_shadow(8, 59, 13, h=2, mat="ink", t=0)
    c.foot_shadow(23, 59, 17, h=2, mat="ink", t=0)
    c.P(21, 59, "ink", 1)
    c.P(22, 59, "ink", 1)
    return c


# ── 7. wz-w05-tree-whomping-willow (64x64, 4x4) ──────────────────────────────


def draw_willow_curtain(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    width: int,
    length: int,
    *,
    lit_mat: str = "moss",
    mid_mat: str = "foliage",
    shd_mat: str = "green",
    sway_dir: int = 0,
) -> None:
    """Paint an organic stepped 2-4px drooping willow frond curtain with sway & chunky leaf nodes."""
    for dy in range(length):
        shift = sway_dir if dy >= (length * 3) // 5 else 0
        w = width if dy < length - 4 else max(2, width - 1)
        bulge = 1 if (3 <= dy <= length - 5 and (dy % 5 in (0, 1))) else 0
        py = y_top + dy
        for dx in range(-bulge if sway_dir <= 0 else 0, w + (bulge if sway_dir > 0 else 0)):
            px = x + shift + dx
            is_left = dx <= 0
            if dy < 3:
                c.P(px, py, lit_mat if is_left else mid_mat, 5 if is_left else 4)
            elif dy < length - 4:
                if is_left and bulge:
                    c.P(px, py, lit_mat, 5)
                elif is_left:
                    c.P(px, py, mid_mat, 4)
                elif dx < w - 1:
                    c.P(px, py, mid_mat, 2)
                else:
                    c.P(px, py, shd_mat, 1)
            else:
                c.P(px, py, mid_mat if is_left else shd_mat, 2 if is_left else 1)


def build_whomping_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """Muscular 3/4 knotted trunk with sweeping emerald-and-olive drooping willow curtains and root hollow."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear willow curtain backdrop for lush 3D volume
    for rx, ry, rl in [(9, 22, 26), (16, 21, 25), (46, 22, 26), (52, 23, 25)]:
        draw_willow_curtain(c, rx, ry, 3, rl, lit_mat="foliage", mid_mat="green", shd_mat="green", sway_dir=-1 if rx < 32 else 1)

    # 2. Muscular knotted brawler trunk with heavy club burls & secret root hollow!
    thick_limb(c, [(27, 30, 6), (16, 22, 6), (8, 20, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(37, 30, 6), (48, 23, 6), (55, 21, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    for y in range(25, 58):
        knot = 3 if 33 <= y <= 40 else (2 if 43 <= y <= 48 else 0)
        tf = max(0.0, (y - 44) / 13.0)
        xl = int(round(23 - knot // 2 - 7 * tf))
        xr = int(round(40 + knot - 1 + 7 * tf))
        w = max(6, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 3, y // 3, 63) % 3
            if fx < 0.26:
                c.P(x, y, "cedar", 5 if fx < 0.14 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1)

    # Bulbous knuckle-burl bosses on the muscular trunk
    stamp_pad(c, 20, 34, 6, 5, "cedar", 5)
    c.HL(21, 38, 5, "wood", 2)
    stamp_pad(c, 37, 36, 6, 5, "wood", 3)
    c.HL(38, 40, 5, "darkwood", 1)

    # Flared muscular roots into outer columns (x=9..54, y=51..59) + secret dark root hollow!
    thick_limb(c, [(23, 49, 5), (15, 55, 5), (10, 58, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(40, 49, 5), (48, 55, 5), (53, 58, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    c.R(28, 49, 8, 9, "darkwood", 0)
    c.HL(29, 48, 6, "wood", 1)
    stamp_pad(c, 11, 55, 6, 3, "moss", 4)
    stamp_pad(c, 46, 55, 6, 3, "moss", 3)

    # 3. Upper emerald-and-olive Keyaki dome lobes + cascading foreground willow curtains!
    sculpt_tuft_lobe(c, 14, 17, 10, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=611)
    sculpt_tuft_lobe(c, 50, 18, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=612)
    sculpt_tuft_lobe(c, 32, 18, 12, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=613)
    sculpt_tuft_lobe(c, 22, 10, 10, 5, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=614)
    sculpt_tuft_lobe(c, 41, 11, 10, 5, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=615)
    sculpt_tuft_lobe(c, 31, 7, 10, 5, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=616)

    # Sweeping foreground willow curtains framing the muscular trunk & hollow without hiding them!
    fg_curtains = [
        (5, 19, 3, 28, -1),
        (12, 20, 4, 30, -1),
        (19, 21, 3, 18, -1),
        (27, 21, 3, 12, 0),
        (36, 21, 3, 13, 0),
        (43, 21, 3, 19, 1),
        (49, 20, 4, 30, 1),
        (56, 20, 3, 27, 1),
    ]
    for cx, cy, cw, cl, sw in fg_curtains:
        draw_willow_curtain(c, cx, cy, cw, cl, lit_mat="moss", mid_mat="foliage", shd_mat="green", sway_dir=sw)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 46, h=2, mat="ink", t=0)
    return c


# ── 8. wz-w05-tree-amethyst-maple (64x64, 4x4) ───────────────────────────────


def paint_petal_drift(c: MaterialCanvas, x: int, y: int, w: int, *, bright: bool = True) -> None:
    """Paint a 3/4 mounded crimson-and-pink fallen petal drift cushion."""
    c.HL(x + 2, y, max(3, w - 4), "pink", 5 if bright else 4)
    c.HL(x + 1, y + 1, max(3, w - 2), "pink", 4 if bright else 3)
    c.HL(x + 1, y + 1, max(2, (w - 2) // 2), "cream", 5)
    c.HL(x, y + 2, w, "maple", 3 if bright else 2)


def build_amethyst_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 multi-lobed crimson-and-pink enchanted autumn tree shedding glowing petals."""
    c = MaterialCanvas(64, 64, ramps)

    # Rear shaded crimson-plum lobes
    sculpt_tuft_lobe(c, 15, 25, 10, 6, main_mat="maple", sec_mat="pink", top_t=3, mid_t=2, shd_t=0, seed=701)
    sculpt_tuft_lobe(c, 49, 26, 10, 6, main_mat="maple", sec_mat="rooftile", top_t=3, mid_t=1, shd_t=0, seed=702)

    # Gnarled dark plum-brown maple trunk & branches (x=23..40, y=31..57)
    thick_limb(c, [(28, 35, 5), (18, 28, 5), (11, 25, 4)], "cha", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 35, 5), (46, 29, 5), (53, 26, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    for y in range(32, 58):
        tf = max(0.0, (y - 44) / 13.0)
        sw = 1 if 38 <= y <= 45 else 0
        xl, xr = int(round(25 - 6 * tf + sw)), int(round(38 + 6 * tf + sw))
        w = max(5, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 3, y // 4, 95) % 3
            if fx < 0.25:
                c.P(x, y, "cha", 5 if fx < 0.14 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "darkwood", 3)
            else:
                c.P(x, y, "darkwood", 1)

    thick_limb(c, [(25, 49, 5), (16, 55, 4), (10, 58, 4)], "cha", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 49, 5), (47, 55, 4), (53, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Multi-lobed crimson-and-pink enchanted autumn crown (y=3..35)
    sculpt_tuft_lobe(c, 12, 22, 10, 6, main_mat="pink", sec_mat="maple", accent_mat="red", top_t=5, mid_t=3, shd_t=1, seed=711)
    sculpt_tuft_lobe(c, 52, 23, 10, 6, main_mat="maple", sec_mat="pink", top_t=4, mid_t=2, shd_t=1, seed=712)
    sculpt_tuft_lobe(c, 25, 24, 10, 6, main_mat="pink", sec_mat="red", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=713)
    sculpt_tuft_lobe(c, 39, 25, 10, 6, main_mat="maple", sec_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=714)

    sculpt_tuft_lobe(c, 18, 14, 11, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=715)
    sculpt_tuft_lobe(c, 45, 15, 11, 6, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=716)
    sculpt_tuft_lobe(c, 32, 15, 11, 6, main_mat="pink", sec_mat="maple", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=717)

    sculpt_tuft_lobe(c, 25, 8, 10, 5, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=2, seed=718)
    sculpt_tuft_lobe(c, 38, 9, 9, 5, main_mat="red", sec_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=719)

    # Shedding glowing petals mid-air (chunky 2x2 / 3x2 clusters) & mounded fallen petal drifts on mossy ground!
    for px, py, pmat, pt in [(10, 35, "pink", 5), (17, 42, "cream", 6), (46, 38, "pink", 4), (53, 44, "red", 4)]:
        c.R(px, py, 2, 2, pmat, pt)
    stamp_pad(c, 18, 54, 7, 4, "moss", 3)
    stamp_pad(c, 39, 54, 7, 4, "moss", 2)
    paint_petal_drift(c, 8, 56, 11, bright=True)
    paint_petal_drift(c, 26, 56, 11, bright=True)
    paint_petal_drift(c, 45, 56, 10, bright=False)

    cleanup_confetti_and_selout(c, foliage_mats={"pink", "maple", "red", "moss"})
    c.foot_shadow(8, 59, 48, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "wz-w05-elder-rune-waterfall-oak": build_elder_rune_waterfall_oak,
    "wz-w05-elder-owl-apiary-tree": build_elder_owl_apiary_tree,
    "wz-w05-grove-forbidden-firs": build_grove_forbidden_firs,
    "wz-w05-arch-rune-briar": build_arch_rune_briar,
    "wz-w05-tree-ancient-rune-oak": build_ancient_rune_oak,
    "wz-w05-tree-silver-unicorn-birch": build_silver_unicorn_birch,
    "wz-w05-tree-whomping-willow": build_whomping_willow,
    "wz-w05-tree-amethyst-maple": build_amethyst_maple,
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
