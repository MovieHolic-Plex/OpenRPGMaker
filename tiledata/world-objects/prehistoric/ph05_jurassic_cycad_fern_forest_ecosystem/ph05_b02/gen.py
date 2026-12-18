#!/usr/bin/env python3
"""ph05_b02 generator: 8 palette-locked 3/4 Jurassic trees, palms & flora sprites (PH05).

Items:
  1. ph-w05-tree-swamp-cypress     (64x64, 4x4) - Hook: shallow blue marsh water + hanging moss
  2. ph-w05-tree-volcanic-palm     (64x64, 4x4) - Robust prehistoric fan-palm gripping dark basalt
  3. ph-w05-tree-amber-resin-pine  (48x64, 3x4) - Thick-barked conifer dripping yellow-orange amber
  4. ph-w05-tree-charred-lava-snag (48x64, 3x4) - Blackened volcanic deadwood snag + orange ember cracks
  5. ph-w05-bush-giant-horsetail   (32x48, 2x3) - Jointed Carboniferous Calamites horsetail stalks
  6. ph-w05-bush-rafflesia-giant   (48x32, 3x2) - Massive spotted crimson 5-petal Rafflesia flower
  7. ph-w05-fern-jurassic-fronds   (48x32, 3x2) - Oversized lush green prehistoric fern thicket
  8. ph-w05-bush-cycad-rosette     (32x32, 2x2) - Low spiky green cycad rosette + orange seed core
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Primitives (Derek Yu v3.1 + OPRN v5) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, wart, or scale cluster (never 1px confetti)."""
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
    """Paint one chunky 3-5px stepped leaf/moss tuft (lit top crest + shaded belly)."""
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
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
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
                elif frac <= 0.66:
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
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated 2-5px tufts & top-left light."""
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

    cast_mats = ("foliage", "green", "moss", "midori", "lawn", "teal")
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
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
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
        (-rx // 2, -ry // 2, 4, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, accent_mat or main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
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


def draw_hanging_moss(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    width: int,
    length: int,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    sway: int = 0,
) -> None:
    """Paint a stepped 2-3px hanging swamp-moss curtain with organic leaf nodes."""
    for dy in range(length):
        sx = sway if dy >= (length * 3) // 5 else 0
        w = max(2, width - (1 if dy >= length - 3 else 0))
        bulge = 1 if (2 <= dy <= length - 4 and dy % 5 in (0, 1)) else 0
        py = y_top + dy
        for dx in range(-bulge if sway <= 0 else 0, w + (bulge if sway > 0 else 0)):
            px = x + sx + dx
            is_left = dx <= 0
            if dy < 2:
                c.P(px, py, "moss", lit_t if is_left else mid_t)
            elif dy < length - 3:
                c.P(px, py, "moss" if is_left else "midori", (lit_t if bulge else mid_t) if is_left else shd_t + 1)
            else:
                c.P(px, py, "midori", mid_t if is_left else shd_t)


def draw_pinnate_frond(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    *,
    pinna_len: int = 4,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    rib_mat: str = "green",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    stiff: bool = False,
    seed: int = 7,
) -> None:
    """Sculpt a 3/4 Jurassic fern or cycad pinnate frond with stepped 2-5px leaflet clusters."""
    sampled: list[tuple[float, float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        ln = max(1.0, math.hypot(dx, dy))
        n = max(1, int(round(ln)))
        for k in range(n + (1 if i == len(pts) - 2 else 0)):
            u = k / n
            sampled.append((x0 + dx * u, y0 + dy * u, dx / ln, dy / ln))

    total = max(1, len(sampled) - 1)
    step_stride = 2 if stiff else 3
    for idx in range(1, len(sampled), step_stride):
        px, py, tx, ty = sampled[idx]
        u = idx / total
        taper = math.sin(min(1.0, u * 1.12) * math.pi * 0.88)
        plen = max(2, int(round(pinna_len * (0.45 + 0.65 * taper))))
        nx, ny = -ty, tx
        for side in (-1, 1):
            ang_push = 0.55 if stiff else 0.35
            vx = nx * side + tx * ang_push
            vy = ny * side + ty * (0.25 if stiff else 0.42)
            vlen = max(0.01, math.hypot(vx, vy))
            vx, vy = vx / vlen, vy / vlen
            sun = -0.58 * vx - 0.78 * vy - 0.25 * u
            mat = main_mat if (side > 0 or h32(idx, side + 3, seed) % 3 != 0) else sec_mat
            rmax = c.ramp_len(mat) - 1
            if sun > 0.18:
                lt = min(rmax, top_t)
            elif sun > -0.18:
                lt = min(rmax, mid_t + 1 if top_t >= 5 else mid_t)
            elif sun > -0.48:
                lt = min(rmax, mid_t)
            else:
                lt = min(rmax, shd_t)
            for s in range(1, plen + 1):
                lx = int(round(px + vx * s))
                ly = int(round(py + vy * s))
                bw = 2 if (stiff or s >= plen) else 3
                for oy in range(2):
                    for ox in range(bw):
                        tone = max(0, lt - (1 if (oy == 1 and ox == bw - 1) else 0))
                        c.P(lx + ox - bw // 2, ly + oy, mat, tone)

    rmax_rib = c.ramp_len(rib_mat) - 1
    rmax_shd = c.ramp_len(main_mat) - 1
    for idx, (px, py, _, _) in enumerate(sampled):
        u = idx / total
        ix, iy = int(round(px)), int(round(py))
        c.P(ix, iy, rib_mat, min(rmax_rib, max(2, top_t - (1 if u > 0.62 else 0))))
        if u < 0.82:
            c.P(ix, iy + 1, main_mat, min(rmax_shd, max(1, mid_t - 1)))


def draw_fiddlehead(c: MaterialCanvas, cx: int, cy: int, lean: int = -1) -> None:
    """Paint a coiled golden-green Jurassic fern fiddlehead crozier (4x4 spiral + 2px stem)."""
    c.R(cx, cy + 2, 2, 4, "green", 3)
    c.VL(cx, cy + 2, 4, "green", 4)
    bx = cx + lean
    stamp_pad(c, bx - 1, cy - 2, 4, 4, "green", 4)
    c.R(bx, cy - 2, 2, 2, "yellow", 4)
    c.P(bx + 1, cy - 1, "orange", 4)
    c.P(bx + 1, cy + 1, "foliage", 2)


def draw_volcanic_rock(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mossy: bool = True,
    seed: int = 5,
) -> None:
    """Sculpt a 3/4 faceted dark basalt boulder with lit top plane, bevel, and shaded front."""
    top_h = max(3, int(round(h * 0.44)))
    for dy in range(h):
        trim = 2 if dy in (0, h - 1) and w >= 8 else (1 if dy in (0, 1, h - 1) else 0)
        for dx in range(trim, w - trim):
            px, py = x + dx, y + dy
            fx = dx / max(1, w - 1)
            cl = (h32(px // 3, py // 2, seed) % 3) - 1
            if dy < top_h - 1:
                t = 4 + (1 if fx < 0.38 else 0) + (0 if cl >= 0 else -1)
                c.P(px, py, "kuro", max(2, min(6, t)))
            elif dy == top_h - 1:
                c.P(px, py, "stone" if fx < 0.55 else "kuro", 4 if fx < 0.55 else 3)
            elif dy == top_h:
                c.P(px, py, "asphalt", 1)
            else:
                t = 3 if fx < 0.30 else (2 if fx < 0.68 else 1)
                if cl < 0 and fx > 0.4:
                    t = max(0, t - 1)
                c.P(px, py, "kuro" if fx < 0.75 else "asphalt", t)
    if mossy and w >= 7:
        stamp_pad(c, x + 1, y, max(3, w // 2 - 1), 3, "moss", 4)
        c.HL(x + 2, y + 2, max(2, w // 2 - 2), "foliage", 2)


def organic_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a grounded 2px 3/4 contact shadow broken into stepped 4-6px ink clusters (keeps fl <= 0.03)."""
    for dx in range(w):
        if dx in (0, w - 1):
            c.P(x + dx, y, "ink", 1)
            continue
        band = (dx // 5) % 2
        c.P(x + dx, y, "ink", 0 if band == 0 else 1)
        if 1 < dx < w - 2:
            c.P(x + dx, y + 1, "ink", 1 if band == 0 else 0)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    protect_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
    prot = {"ink"} | (protect_mats or set())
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
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn"}
    water_mats = {"blue", "teal", "coolwhite", "white"}
    glow_mats = {"yellow", "orange", "red"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink" or cell[0] in water_mats or cell[0] in glow_mats:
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
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.46) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 2)))


# ── Sprite Builders (ph05_b02: 8 items) ──────────────────────────────────────


def build_tree_swamp_cypress(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-tree-swamp-cypress (64x64): Buttress-rooted swamp tree in shallow blue marsh water."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. HOOK: Shallow Blue Marsh Water Pool (x=4..59, y=49..62 -> occupies all 4 bottom cells ry=3!)
    for py in range(49, 63):
        ny = (py - 55.5) / 7.0
        span = int(round(27 * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span < 5:
            continue
        for px in range(32 - span, 32 + span):
            dx = (px - 32) / max(1.0, float(span))
            edge = py in (49, 62) or abs(px - 32) >= span - 2
            wave = (px // 4 + py) % 4
            if edge:
                c.P(px, py, "blue", 1 if (py >= 57 or dx > 0.3) else 2)
            elif 17 <= px <= 46 and 52 <= py <= 58:
                # Submerged dark water reflection beneath buttress root flares
                c.P(px, py, "blue", 1 if px > 32 else 2)
            elif wave == 0 and py < 60:
                c.P(px, py, "blue", 4 if dx < 0.2 else 3)
            elif wave == 2 and dx < 0.35:
                c.P(px, py, "teal", 3)
            else:
                c.P(px, py, "blue", 3 if dx < 0.35 else 2)

    # Floating marsh duckweed/lilypad clusters & bright blue water-ripple rings
    stamp_pad(c, 8, 57, 5, 3, "green", 4)
    stamp_pad(c, 49, 58, 5, 3, "foliage", 3)

    # 2. Rear Hanging Swamp Moss Curtains & Shaded Bough Pockets
    sculpt_tuft_lobe(c, 16, 26, 10, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=901)
    sculpt_tuft_lobe(c, 48, 27, 10, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=902)
    draw_hanging_moss(c, 8, 26, 3, 18, lit_t=4, mid_t=3, shd_t=1, sway=-1)
    draw_hanging_moss(c, 53, 27, 3, 17, lit_t=3, mid_t=2, shd_t=1, sway=1)

    # 3. Fluted Flaring Swamp-Cypress Trunk, Arched Buttress Roots & Emergent Cypress Knees
    thick_limb(c, [(27, 31, 5), (17, 26, 4), (9, 25, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(37, 31, 5), (47, 27, 4), (55, 26, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    for y in range(26, 54):
        tf = max(0.0, (y - 38) / 15.0)
        xl = int(round(26 - 7 * tf))
        xr = int(round(37 + 7 * tf))
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            flute = ((x - 22) // 3) % 3
            if fx < 0.25:
                c.P(x, y, "cedar" if flute != 1 else "wood", 5 if y < 45 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 4 if flute == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2 if flute != 2 else 1)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.90 else 0)

    # Arched buttress root fins wading directly into the shallow blue marsh water (y=44..56)
    c.R(23, 49, 6, 6, "darkwood", 0)
    c.R(35, 49, 6, 6, "darkwood", 0)
    thick_limb(c, [(26, 43, 5), (20, 50, 5), (15, 55, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 45, 5), (30, 52, 5), (29, 57, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 44, 5), (43, 50, 5), (48, 55, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Conical emergent cypress knees poking out of the shallow blue water
    for kx, ky, kh, lit in ((11, 48, 7, True), (46, 51, 6, False), (52, 49, 6, False)):
        for dy in range(kh):
            kw = 2 if dy < 2 else (3 if dy < 4 else 4)
            for dx in range(kw):
                c.P(kx + dx - kw // 2, ky + dy, "cedar" if (lit and dx == 0) else "wood", 4 if dx == 0 else (2 if dx < kw - 1 else 1))
        c.HL(kx - 3, ky + kh, 6, "blue", 5)  # crisp water-surface ripple ring around each knee!

    # Crisp sunlit blue water-line ripples hugging the submerged buttress toes
    c.HL(13, 56, 8, "blue", 5)
    c.HL(26, 58, 9, "blue", 5)
    c.HL(44, 56, 7, "blue", 4)
    c.HL(18, 60, 12, "blue", 4)
    c.HL(35, 59, 10, "teal", 4)

    # Moss pads on root shoulders
    stamp_pad(c, 25, 40, 5, 3, "moss", 4)
    stamp_pad(c, 18, 50, 4, 3, "moss", 4)

    # 4. Flat-Tiered Bayou Swamp-Cypress Crown + Draped Hanging Moss Ribbons (all 4 top/mid cols!)
    sculpt_tuft_lobe(c, 11, 22, 9, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=911)
    sculpt_tuft_lobe(c, 52, 23, 9, 6, main_mat="midori", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=912)
    sculpt_tuft_lobe(c, 25, 24, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=913)
    sculpt_tuft_lobe(c, 39, 25, 10, 6, main_mat="foliage", sec_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=914)

    sculpt_tuft_lobe(c, 16, 14, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=915)
    sculpt_tuft_lobe(c, 47, 15, 11, 6, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=916)
    sculpt_tuft_lobe(c, 32, 15, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=917)

    sculpt_tuft_lobe(c, 23, 8, 9, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=918)
    sculpt_tuft_lobe(c, 40, 9, 9, 5, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=919)

    # Foreground hanging swamp-moss beards trailing below lateral boughs
    draw_hanging_moss(c, 14, 28, 3, 15, lit_t=5, mid_t=4, shd_t=2, sway=-1)
    draw_hanging_moss(c, 22, 29, 2, 12, lit_t=5, mid_t=3, shd_t=1, sway=0)
    draw_hanging_moss(c, 42, 30, 2, 12, lit_t=4, mid_t=3, shd_t=1, sway=0)
    draw_hanging_moss(c, 48, 28, 3, 15, lit_t=4, mid_t=3, shd_t=1, sway=1)

    cleanup_confetti_and_selout(c)
    return c


def _draw_fan_palm_blade(
    c: MaterialCanvas,
    ox: int,
    oy: int,
    dx: float,
    dy: float,
    radius: int,
    *,
    is_lit: bool,
    is_back: bool = False,
) -> None:
    """Sculpt a broad pleated 3/4 prehistoric palmate fan-palm leaf with 5 stepped radiating ribs."""
    # Curved woody-green petiole stalk
    mx, my = int(round(ox + dx * radius * 0.45)), int(round(oy + dy * radius * 0.45))
    thick_limb(
        c,
        [(ox, oy, 3), (mx, my, 2)],
        "green" if is_lit else "foliage",
        "foliage",
        "foliage",
        lit_t=4 if is_lit else 3,
        mid_t=2,
        shd_t=1,
    )
    base_ang = math.atan2(dy, dx)
    # 5 pleated fan fingers radiating from petiole palm-heart (mx, my)
    spread = 0.95
    for k in range(-2, 3):
        ang = base_ang + (k / 2.0) * spread * 0.52
        flen = radius - abs(k)
        for s in range(1, max(3, int(round(flen * 0.68))) + 1):
            px = int(round(mx + math.cos(ang) * s))
            py = int(round(my + math.sin(ang) * s + (0.15 * s if s > 4 else 0)))
            if is_back:
                mat = "midori" if k % 2 == 0 else "foliage"
                t = 3 if (is_lit and k <= 0) else (2 if s < 6 else 1)
            else:
                mat = "lawn" if (is_lit and k <= 0 and s < 6) else ("foliage" if k % 2 == 0 else "green")
                rmax = c.ramp_len(mat) - 1
                t = min(rmax, (5 if k <= 0 else 4) if is_lit else (4 if k < 0 else 3))
                if s >= int(round(flen * 0.55)):
                    t = max(1, t - 1)
            stamp_pad(c, px - 1, py - 1, 3 if s < 5 else 2, 2, mat, t)


def build_tree_volcanic_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-tree-volcanic-palm (64x64): Robust prehistoric fan-palm gripping dark basalt rock."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Angular 3/4 Dark Columnar Basalt Rock Outcrop (x=10..53, y=42..60)
    draw_volcanic_rock(c, 10, 45, 22, 15, mossy=True, seed=1001)
    draw_volcanic_rock(c, 28, 42, 25, 18, mossy=True, seed=1002)
    draw_volcanic_rock(c, 18, 49, 24, 11, mossy=False, seed=1003)
    # Warm volcanic mineral vein & small basal fern on basalt shelf
    c.HL(23, 55, 6, "orange", 3)
    c.HL(24, 54, 4, "yellow", 4)
    draw_pinnate_frond(c, [(14, 56), (9, 51), (4, 52)], pinna_len=2, top_t=5, mid_t=3, shd_t=1, seed=1005)

    # 2. Rear Fan-Palm Blades
    _draw_fan_palm_blade(c, 31, 21, -0.85, -0.55, 18, is_lit=True, is_back=True)
    _draw_fan_palm_blade(c, 33, 21, 0.85, -0.52, 18, is_lit=False, is_back=True)
    _draw_fan_palm_blade(c, 32, 20, -0.25, -0.95, 15, is_lit=True, is_back=True)
    _draw_fan_palm_blade(c, 33, 20, 0.35, -0.92, 15, is_lit=False, is_back=True)

    # 3. Robust Curved Ringed Fan-Palm Trunk + Thick Clamping Roots Over Basalt Bevels
    pts_trunk = [(31, 22, 7), (29, 30, 8), (30, 38, 9), (32, 45, 10)]
    for idx in range(len(pts_trunk) - 1):
        x0, y0, w0 = pts_trunk[idx]
        x1, y1, w1 = pts_trunk[idx + 1]
        dy_tot = max(1, y1 - y0)
        for s in range(dy_tot + 1):
            u = s / dy_tot
            cx = x0 + (x1 - x0) * u
            y = int(round(y0 + (y1 - y0) * u))
            w = int(round(w0 + (w1 - w0) * u))
            xl = int(round(cx - w / 2))
            ring = (y % 3 == 0)
            for dx in range(w):
                fx = dx / max(1, w - 1)
                if ring:
                    c.P(xl + dx, y, "cha" if fx < 0.4 else "darkwood", 4 if fx < 0.4 else 1)
                elif fx < 0.28:
                    c.P(xl + dx, y, "cha", 5)
                elif fx < 0.64:
                    c.P(xl + dx, y, "wood", 4 if (y // 3) % 2 == 0 else 3)
                else:
                    c.P(xl + dx, y, "darkwood", 1 if fx < 0.88 else 0)

    # Clamping anchor roots gripping over the dark basalt rock shoulders!
    thick_limb(c, [(29, 43, 5), (21, 47, 4), (17, 54, 4), (15, 59, 3)], "cha", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 45, 5), (31, 52, 4), (30, 59, 4)], "cha", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 44, 5), (43, 48, 4), (46, 55, 4), (48, 59, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Golden-orange prehistoric palm fruit clusters hanging under crown heart
    stamp_pad(c, 26, 24, 5, 5, "orange", 4)
    c.R(27, 24, 2, 3, "yellow", 5)
    stamp_pad(c, 33, 25, 5, 5, "orange", 3)
    c.R(34, 25, 2, 2, "orange", 5)

    # 4. Broad Pleated 3/4 Foreground Palmate Fan-Palm Blades
    _draw_fan_palm_blade(c, 30, 22, -0.98, -0.08, 20, is_lit=True)
    _draw_fan_palm_blade(c, 34, 22, 0.98, -0.05, 20, is_lit=False)
    _draw_fan_palm_blade(c, 30, 23, -0.74, 0.56, 17, is_lit=True)
    _draw_fan_palm_blade(c, 34, 23, 0.74, 0.58, 17, is_lit=False)
    _draw_fan_palm_blade(c, 32, 23, -0.08, 0.88, 14, is_lit=True)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 9, 60, 45)
    return c


def build_tree_amber_resin_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-tree-amber-resin-pine (48x64): Thick-barked conifer dripping bright yellow-orange amber tears."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Plated Thick-Barked Conifer Trunk + Mossy Roots (x=11..37, y=28..59)
    for y in range(28, 58):
        flare = max(0, (y - 46) // 2)
        xl, xr = 19 - flare, 28 + flare
        w = xr - xl + 1
        for dx in range(w):
            x = xl + dx
            fx = dx / max(1, w - 1)
            plate = ((y // 4) + (dx // 3)) % 3
            if fx < 0.28:
                c.P(x, y, "floorwood" if plate == 0 else "cha", 4)
            elif fx < 0.62:
                c.P(x, y, "cha" if plate == 1 else "wood", 3)
            elif fx < 0.84:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.92 else 0)

    thick_limb(c, [(20, 50, 4), (14, 56, 4), (10, 59, 3)], "cha", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(24, 52, 4), (24, 59, 4)], "cha", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(28, 50, 4), (34, 56, 4), (38, 59, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 9, 56, 6, 3, "moss", 4)
    stamp_pad(c, 33, 57, 6, 3, "moss", 3)

    # 2. Layered 3/4 Conical Prehistoric Pine Needle-Tuft Whorls (y=4..42)
    # Tier 1 (wide lower pine skirt, y=31..43)
    sculpt_tuft_lobe(c, 13, 36, 9, 6, main_mat="foliage", sec_mat="teal", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1101)
    sculpt_tuft_lobe(c, 35, 37, 9, 6, main_mat="foliage", sec_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=1102)
    sculpt_tuft_lobe(c, 24, 38, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1103)

    # Tier 2 (mid pine bough whorl, y=20..32)
    sculpt_tuft_lobe(c, 16, 26, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=1104)
    sculpt_tuft_lobe(c, 32, 27, 9, 6, main_mat="foliage", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1105)
    sculpt_tuft_lobe(c, 24, 27, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=1106)

    # Tier 3 & Conical Spire Apex (y=4..21)
    sculpt_tuft_lobe(c, 19, 17, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=1107)
    sculpt_tuft_lobe(c, 29, 18, 8, 5, main_mat="foliage", sec_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1108)
    sculpt_tuft_lobe(c, 24, 11, 7, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=1109)
    draw_tuft(c, 24, 6, 5, 4, "foliage", 6, 4, crest_dx=-1)

    # 3. Bright Glowing Yellow-Orange Amber Resin Tears Dripping from Trunk Wounds & Pine Boughs!
    # Bark amber fissure & thick bulbous resin stream (x=21..25, y=43..56) + amber nugget on root
    c.R(21, 43, 4, 3, "darkwood", 0)
    for ay in range(44, 56):
        c.P(21, ay, "yellow", 5)
        c.P(22, ay, "orange", 5 if ay < 52 else 4)
        c.P(23, ay, "orange", 3)
    stamp_pad(c, 17, 55, 6, 4, "orange", 4)
    c.R(18, 55, 3, 2, "yellow", 5)

    # Plump hanging golden-orange amber tear droplets beneath pine bough tips!
    amber_tears = [(9, 41, 6), (16, 43, 5), (32, 43, 6), (38, 42, 5), (12, 31, 5), (35, 32, 5)]
    for tx, ty, th in amber_tears:
        c.VL(tx + 1, ty, th - 2, "orange", 4)
        # Plump 3x3 / 3x4 teardrop bulb at bottom of each drip
        c.R(tx, ty + th - 3, 3, 3, "orange", 4)
        c.R(tx, ty + th - 3, 2, 2, "yellow", 5)
        c.P(tx + 2, ty + th - 1, "orange", 2)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 8, 59, 32)
    return c


def build_tree_charred_lava_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-tree-charred-lava-snag (48x64): Blackened volcanic deadwood snag + glowing orange ember cracks."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Craggy Blackened Volcanic Basalt & Cooled Magma Crust Base (x=5..42, y=47..60)
    draw_volcanic_rock(c, 5, 49, 17, 10, mossy=False, seed=1201)
    draw_volcanic_rock(c, 25, 48, 18, 11, mossy=False, seed=1202)
    # One resilient Jurassic green fern tuft on cool far-left stone for prehistoric ecosystem tie-in
    stamp_pad(c, 6, 54, 5, 3, "foliage", 4)
    c.HL(7, 54, 3, "green", 5)

    # 2. Shattered Blackened Volcanic Deadwood Snag & Twisted Claw Limbs (x=5..43, y=6..58)
    # Gnarled deadwood limbs (top-left silver-ash weathered charcoal ridge -> dark charred underside!)
    thick_limb(c, [(20, 29, 5), (12, 22, 4), (6, 15, 3)], "stone", "kuro", "asphalt", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(12, 22, 3), (8, 27, 2)], "kuro", "asphalt", "asphalt", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(22, 21, 5), (18, 12, 4), (15, 6, 3)], "stone", "kuro", "asphalt", lit_t=5, mid_t=2, shd_t=0)
    thick_limb(c, [(27, 25, 5), (35, 18, 4), (41, 11, 3)], "kuro", "kuro", "asphalt", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(28, 34, 4), (36, 31, 3), (42, 33, 2)], "kuro", "asphalt", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)

    # Main jagged split deadwood trunk column (y=19..57)
    for y in range(19, 58):
        flare = max(0, (y - 43) // 2)
        xl = 18 - flare + (1 if y < 27 else 0)
        xr = 29 + flare - (1 if y < 25 else 0)
        w = xr - xl + 1
        for dx in range(w):
            x = xl + dx
            fx = dx / max(1, w - 1)
            char_grain = (y // 3 + dx // 2) % 3
            if fx < 0.22:
                # 45-deg top-left ash-silvered charcoal highlight ridge
                c.P(x, y, "stone" if char_grain == 0 else "kuro", 4 if y < 44 else 3)
            elif fx < 0.54:
                c.P(x, y, "kuro", 3 if char_grain == 1 else 2)
            elif fx < 0.80:
                c.P(x, y, "asphalt", 2 if char_grain == 0 else 1)
            else:
                c.P(x, y, "darkwood" if y > 40 else "kuro", 0)

    # Jagged lightning-shattered hollow split down upper snag crown
    c.R(23, 19, 3, 11, "darkwood", 0)
    c.R(23, 24, 2, 3, "kuro", 1)
    # Charred buttress roots gripping volcanic crust
    thick_limb(c, [(18, 48, 5), (13, 55, 4), (10, 59, 4)], "kuro", "asphalt", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(29, 48, 5), (34, 55, 4), (38, 59, 4)], "kuro", "asphalt", "darkwood", lit_t=3, mid_t=1, shd_t=0)

    # 3. Faint & Vivid Glowing Volcanic Orange-Red Ember Cracks at Base & Lower Split Hollow!
    # Smoldering lower hollow fissure (x=21..27, y=38..58) branching into root magma veins
    c.R(21, 39, 6, 17, "red", 1)
    ember_vein_main = [(23, 37), (22, 41), (24, 45), (23, 50), (21, 55), (18, 58)]
    ember_vein_right = [(24, 46), (27, 51), (31, 56), (34, 58)]
    for vein in (ember_vein_main, ember_vein_right):
        for i in range(len(vein) - 1):
            x0, y0 = vein[i]
            x1, y1 = vein[i + 1]
            steps = max(1, abs(y1 - y0), abs(x1 - x0))
            for s in range(steps + 1):
                px = int(round(x0 + (x1 - x0) * s / steps))
                py = int(round(y0 + (y1 - y0) * s / steps))
                c.R(px - 1, py, 3, 2, "red", 3)
                c.P(px, py, "orange", 5 if py > 46 else 4)
                if py >= 49 and (py % 3 == 0):
                    c.P(px, py, "yellow", 5)

    # Small glowing ember pockets along charred bark cracks
    c.R(18, 45, 2, 3, "orange", 4)
    c.R(28, 43, 2, 3, "red", 4)
    c.P(28, 44, "orange", 5)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange", "red"})
    organic_foot_shadow(c, 6, 59, 36)
    return c


def _draw_horsetail_stalk(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    y_bot: int,
    width: int,
    *,
    is_lit: bool = True,
) -> None:
    """Sculpt one jointed Carboniferous Calamites horsetail stalk + radial leaf whorls + golden spore cone."""
    cone_h = 5
    # 1. Jointed cylindrical emerald stalk with horizontal node rings every 6px
    for y in range(y_top + cone_h, y_bot + 1):
        is_node = ((y - (y_top + cone_h)) % 6 == 0)
        for dx in range(width):
            px = cx - width // 2 + dx
            if is_node:
                c.P(px, y, "darkwood" if dx >= width - 1 else "foliage", 1 if dx > 0 else 2)
            elif dx == 0:
                c.P(px, y, "lawn" if is_lit else "green", 5 if is_lit else 4)
            elif dx < width - 1:
                c.P(px, y, "green" if is_lit else "foliage", 3)
            else:
                c.P(px, y, "foliage", 1)

        # Spiky radial needle-leaf whorls flaring out from every node!
        if is_node and y < y_bot - 3:
            c.HL(cx - width // 2 - 3, y - 1, 3, "green" if is_lit else "foliage", 5 if is_lit else 4)
            c.HL(cx - width // 2 - 2, y, 2, "foliage", 3)
            c.HL(cx + (width + 1) // 2, y - 1, 3, "green", 4 if is_lit else 3)
            c.HL(cx + (width + 1) // 2, y, 2, "foliage", 1)
            c.P(cx, y - 1, "lawn", 5)

    # 2. Golden-ochre strobilus spore cone crowning the stalk tip
    for dy in range(cone_h):
        cw = 2 if dy == 0 else (4 if dy in (2, 3) else 3)
        for dx in range(cw):
            px = cx - cw // 2 + dx
            py = y_top + dy
            if dx == 0:
                c.P(px, py, "yellow", 5 if dy < 3 else 4)
            elif dx < cw - 1:
                c.P(px, py, "orange", 4 if dy % 2 == 0 else 3)
            else:
                c.P(px, py, "cha", 2)


def build_bush_giant_horsetail(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-bush-giant-horsetail (32x48): Jointed emerald prehistoric horsetail stalks rising from damp moss."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Damp 3/4 Mossy Marsh Hummock & Mud Base (x=3..28, y=35..44 -> occupies both bottom cells!)
    stamp_pad(c, 3, 37, 26, 7, "soil", 2)
    stamp_pad(c, 4, 35, 14, 6, "moss", 4)
    stamp_pad(c, 6, 35, 9, 3, "moss", 5)
    stamp_pad(c, 15, 36, 13, 6, "foliage", 3)
    stamp_pad(c, 17, 36, 8, 3, "moss", 4)
    # Damp marsh sheen puddle at front edge
    c.R(10, 42, 11, 2, "teal", 3)
    c.HL(11, 42, 6, "teal", 5)

    # 2. Five Staggered Carboniferous Calamites Horsetail Stalks (occupying all 6 cells of 2x3!)
    # Rear stalks
    _draw_horsetail_stalk(c, 10, 8, 37, 3, is_lit=True)
    _draw_horsetail_stalk(c, 22, 10, 38, 3, is_lit=False)
    # Tall dominant center-left spire + sturdy mid-right & young outer shoots
    _draw_horsetail_stalk(c, 15, 3, 39, 4, is_lit=True)
    _draw_horsetail_stalk(c, 6, 18, 39, 3, is_lit=True)
    _draw_horsetail_stalk(c, 25, 19, 40, 3, is_lit=False)

    # Foreground moss tufts lapping over stalk bases
    draw_tuft(c, 9, 40, 6, 3, "moss", 5, 3, crest_dx=-1)
    draw_tuft(c, 22, 41, 6, 3, "foliage", 4, 2, crest_dx=1)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange", "teal"})
    organic_foot_shadow(c, 4, 44, 24)
    return c


def _draw_rafflesia_petal(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    lit_bias: float = 0.0,
    warts: list[tuple[int, int, int]],
) -> None:
    """Sculpt one thick fleshy 3/4 crimson Rafflesia petal with raised cream-ivory warts."""
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny))))
        if span < 2:
            continue
        for dx in range(-span, span + 1):
            nx = dx / max(1.0, float(rx))
            lit = -0.52 * nx - 0.78 * ny + lit_bias
            is_rim = (abs(dx) >= span - 1) or (abs(dy) == ry)
            if is_rim and (dy > 0 or dx > 1):
                c.P(cx + dx, cy + dy, "maple", 1)
            elif lit > 0.34:
                c.P(cx + dx, cy + dy, "red", 5)
            elif lit > 0.0:
                c.P(cx + dx, cy + dy, "red", 4)
            elif lit > -0.35:
                c.P(cx + dx, cy + dy, "red" if dy <= 0 else "maple", 3)
            else:
                c.P(cx + dx, cy + dy, "maple", 2)

    for wx, wy, sz in warts:
        if sz >= 3:
            c.R(cx + wx, cy + wy, 3, 2, "cream", 5)
            c.HL(cx + wx, cy + wy + 2, 3, "brick", 4)
        else:
            c.R(cx + wx, cy + wy, 2, 2, "cream", 5)
            c.P(cx + wx + 1, cy + wy + 1, "kinari", 3)


def build_bush_rafflesia_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-bush-rafflesia-giant (48x32): Massive spotted crimson-red 5-petal jungle flower in broad leaves."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Dark Woody Host Tetrastigma Vine & Broad Lush Emerald Jungle Leaves (x=2..45, y=4..29)
    thick_limb(c, [(3, 25, 4), (14, 27, 4), (34, 27, 4), (44, 23, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)
    # Broad tropical host leaves framing all 4 corners
    sculpt_tuft_lobe(c, 8, 12, 6, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=1401)
    sculpt_tuft_lobe(c, 39, 13, 6, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1402)
    sculpt_tuft_lobe(c, 7, 23, 6, 4, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=1403)
    sculpt_tuft_lobe(c, 40, 23, 6, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=1404)

    # Unopened dark-crimson spherical Rafflesia bud nestled on upper-right vine (x=37..44, y=5..11)
    stamp_pad(c, 37, 5, 7, 6, "maple", 3)
    stamp_pad(c, 38, 5, 4, 3, "red", 4)
    c.R(39, 5, 2, 2, "aka", 6)

    # 2. Five Foreshortened Fleshy Spotted Crimson Petals (3/4 perspective flower head, cx=23, cy=16)
    # Back-top petal
    _draw_rafflesia_petal(c, 23, 7, 7, 4, lit_bias=0.20, warts=[(-4, -1, 3), (2, -1, 2), (-1, 1, 2)])
    # Upper-left & upper-right lateral petals
    _draw_rafflesia_petal(c, 12, 13, 6, 5, lit_bias=0.25, warts=[(-3, -2, 3), (1, -1, 2), (-2, 1, 2)])
    _draw_rafflesia_petal(c, 34, 14, 6, 5, lit_bias=-0.12, warts=[(-2, -2, 2), (1, -1, 3), (-1, 2, 2)])
    # Front-left & front-right overlapping lower petals
    _draw_rafflesia_petal(c, 16, 23, 7, 5, lit_bias=0.10, warts=[(-4, 0, 3), (1, 1, 3), (-1, -2, 2)])
    _draw_rafflesia_petal(c, 30, 23, 7, 5, lit_bias=-0.18, warts=[(-2, 1, 3), (2, 0, 2), (0, -2, 2)])

    # 3. Sculpted 3/4 Central Diaphragm Collar & Spiked Dark Ramenta Chamber (cx=23, cy=15)
    # Outer raised fleshy diaphragm ring (x=15..31, y=10..21)
    for dy in range(-5, 6):
        ny = dy / 5.5
        span = int(round(8.2 * math.sqrt(max(0.0, 1.0 - ny * ny))))
        for dx in range(-span, span + 1):
            c.P(23 + dx, 15 + dy, "aka" if dy < 0 or dx < 0 else "red", 5 if (dy <= -3 and dx <= 2) else (4 if dy < 2 else 3))
    # Dotted cream rim spots on diaphragm collar
    c.R(18, 11, 2, 2, "cream", 5)
    c.R(23, 10, 2, 2, "cream", 6)
    c.R(27, 12, 2, 2, "cream", 5)
    c.R(17, 17, 2, 2, "cream", 4)
    c.R(28, 17, 2, 2, "kinari", 4)

    # Deep recessed central mouth opening + golden-orange central disk spikes!
    for dy in range(-3, 4):
        span = 5 if abs(dy) <= 1 else (4 if abs(dy) == 2 else 3)
        for dx in range(-span, span + 1):
            c.P(23 + dx, 15 + dy, "darkwood" if dy <= 0 else "maple", 0 if dy <= 0 else 1)
    # Central spiky orange-gold disk processes inside mouth
    c.R(20, 14, 2, 2, "orange", 4)
    c.P(20, 14, "yellow", 5)
    c.R(23, 15, 2, 2, "orange", 5)
    c.P(23, 15, "yellow", 5)
    c.R(26, 14, 2, 2, "orange", 4)

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange", "cream"})
    organic_foot_shadow(c, 5, 28, 38)
    return c


def build_fern_jurassic_fronds(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-fern-jurassic-fronds (48x32): Oversized lush green prehistoric fern thicket."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Scaly Rhizome Crown & Mossy Jungle Litter Base (x=14..34, y=19..28)
    stamp_pad(c, 14, 22, 20, 6, "moss", 3)
    stamp_pad(c, 19, 19, 10, 6, "cha", 3)
    c.R(21, 20, 6, 4, "wood", 2)

    # 2. Rear Arching Pinnate Fern Fronds (occupying all 3 top cells ry=0!)
    rear_fronds = [
        [(21, 18), (13, 10), (4, 6)],
        [(27, 18), (35, 10), (43, 7)],
        [(23, 17), (18, 9), (14, 4)],
        [(25, 17), (30, 9), (34, 4)],
    ]
    for idx, pts in enumerate(rear_fronds):
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=3,
            main_mat="green",
            sec_mat="foliage",
            rib_mat="green",
            top_t=5 if idx in (0, 2) else 4,
            mid_t=3 if idx in (0, 2) else 2,
            shd_t=0,
            seed=1501 + idx * 7,
        )

    # 3. Coiled Golden-Green Fiddlehead Croziers Unfurling at Heart
    draw_fiddlehead(c, 21, 14, lean=-1)
    draw_fiddlehead(c, 26, 15, lean=1)

    # 4. Sweeping Oversized Lateral & Foreground Emerald Fronds (occupying all 3 bottom cells ry=1!)
    front_fronds = [
        [(20, 19), (11, 16), (3, 19)],
        [(28, 19), (37, 16), (44, 20)],
        [(21, 21), (12, 23), (5, 27)],
        [(27, 21), (36, 23), (42, 27)],
        [(24, 21), (23, 25), (22, 28)],
    ]
    for idx, pts in enumerate(front_fronds):
        is_left = idx in (0, 2, 4)
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=4 if idx < 4 else 3,
            main_mat="foliage",
            sec_mat="lawn" if is_left else "green",
            rib_mat="green",
            top_t=6 if is_left else 5,
            mid_t=4 if is_left else 3,
            shd_t=1,
            seed=1520 + idx * 9,
        )

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange"})
    organic_foot_shadow(c, 7, 28, 34)
    return c


def build_bush_cycad_rosette(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-bush-cycad-rosette (32x32): Low spiky green cycad rosette with orange seed core."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Squat Pineapple-Scaled Cycad Caudex Bulb & Mossy Pebbles (x=7..25, y=18..28)
    stamp_pad(c, 6, 23, 20, 5, "moss", 3)
    for y in range(18, 28):
        xl, xr = 10, 21
        for x in range(xl, xr + 1):
            fx = (x - xl) / 11.0
            notch = ((x + (y // 2) * 2) % 3 == 2) and (y % 2 == 1)
            if notch:
                c.P(x, y, "darkwood", 1)
            elif fx < 0.35:
                c.P(x, y, "cha", 5 if y < 23 else 4)
            elif fx < 0.72:
                c.P(x, y, "wood", 3)
            else:
                c.P(x, y, "darkwood", 1)

    # 2. Rear Stiff Spiky Dark-Green Cycad Fronds
    rear_fronds = [
        [(14, 15), (9, 9), (4, 5)],
        [(18, 15), (23, 9), (27, 6)],
        [(15, 14), (13, 8), (11, 3)],
        [(17, 14), (19, 8), (21, 4)],
    ]
    for idx, pts in enumerate(rear_fronds):
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=3,
            main_mat="midori",
            sec_mat="foliage",
            rib_mat="green",
            top_t=5 if idx in (0, 2) else 4,
            mid_t=3 if idx in (0, 2) else 2,
            shd_t=0,
            stiff=True,
            seed=1601 + idx * 5,
        )

    # 3. Glowing Orange-Gold Cycad Seed Cone Core (x=12..19, y=9..18)
    for cy in range(9, 19):
        hw = 2 if cy in (9, 18) else (4 if 12 <= cy <= 16 else 3)
        for dx in range(-hw, hw + 1):
            px = 16 + dx
            fx = (dx + hw) / max(1, 2 * hw)
            if (cy + dx) % 3 == 0 and fx > 0.35:
                c.P(px, cy, "red", 3)
            elif fx < 0.38:
                c.P(px, cy, "yellow", 5 if cy < 15 else 4)
            elif fx < 0.72:
                c.P(px, cy, "orange", 4)
            else:
                c.P(px, cy, "orange", 2)

    # 4. Front & Lateral Spiky Emerald Cycad Fronds
    front_fronds = [
        [(13, 16), (8, 16), (3, 18)],
        [(19, 16), (24, 16), (28, 18)],
        [(13, 18), (9, 22), (4, 26)],
        [(19, 18), (23, 22), (27, 26)],
        [(16, 19), (15, 23), (14, 27)],
    ]
    for idx, pts in enumerate(front_fronds):
        is_left = idx in (0, 2, 4)
        draw_pinnate_frond(
            c,
            pts,
            pinna_len=3,
            main_mat="foliage",
            sec_mat="green" if is_left else "midori",
            rib_mat="green",
            top_t=6 if is_left else 5,
            mid_t=3,
            shd_t=1,
            stiff=True,
            seed=1620 + idx * 7,
        )

    cleanup_confetti_and_selout(c, protect_mats={"yellow", "orange", "red"})
    organic_foot_shadow(c, 6, 28, 20)
    return c


BUILDERS = {
    "ph-w05-tree-swamp-cypress": build_tree_swamp_cypress,
    "ph-w05-tree-volcanic-palm": build_tree_volcanic_palm,
    "ph-w05-tree-amber-resin-pine": build_tree_amber_resin_pine,
    "ph-w05-tree-charred-lava-snag": build_tree_charred_lava_snag,
    "ph-w05-bush-giant-horsetail": build_bush_giant_horsetail,
    "ph-w05-bush-rafflesia-giant": build_bush_rafflesia_giant,
    "ph-w05-fern-jurassic-fronds": build_fern_jurassic_fronds,
    "ph-w05-bush-cycad-rosette": build_bush_cycad_rosette,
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
