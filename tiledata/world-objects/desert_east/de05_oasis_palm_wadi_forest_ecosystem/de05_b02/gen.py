#!/usr/bin/env python3
"""de05_b02 generator: 8 palette-locked 3/4 desert oasis trees, cacti & shrubs (DE05).

Items:
  1. de-w05-tree-wadi-fig            (48x64, 3x4) — gnarled pale-barked desert fig gripping sandstone boulder
  2. de-w05-tree-bloom-tamarisk      (48x64, 3x4) — feathery desert tamarisk crowned with pink blossom plumes
  3. de-w05-tree-saguaro-giant       (32x64, 2x4) — ribbed 3/4 columnar saguaro with 2 upturned arms & crown flowers
  4. de-w05-tree-sun-bleached-snag   (48x64, 3x4) — twisted sun-bleached cream snag + sandstone + succulent
  5. de-w05-bush-prickly-pear        (32x32, 2x2) — chunky green cactus pads + red prickly-pear fruits + yellow blooms
  6. de-w05-bush-bougainvillea-bloom (32x32, 2x2) — vibrant oasis shrub overflowing with crimson-pink blossoms
  7. de-w05-bush-agave-rosette       (32x32, 2x2) — radiating 3/4 thick blue-green spiky agave on sandy stone
  8. de-w05-bush-papyrus-reeds       (32x32, 2x2) — waterside green papyrus stalks with feathery umbel heads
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


# ── Shared Sculpting Helpers (OPRN v5 + Derek Yu v3.1) ────────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky cluster with clipped outer corners (zero 1px confetti)."""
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
    """Sculpt a curved 3-6px 3D root, trunk, or bough with 45-deg top-left lighting."""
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
                if frac <= 0.32:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def draw_sandstone_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    top_mat: str = "straw",
    front_mat: str = "rooftile",
    shd_mat: str = "soil",
    seed: int = 11,
) -> None:
    """Sculpt a layered 3/4 warm desert sandstone boulder/ledge with eroded strata."""
    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 10) else (1 if dy in (0, top_h - 1) else 0)
        jl = h32(dy, 1, seed) % 2
        jr = h32(dy, 2, seed) % 2
        x0 = x + inset + jl
        x1 = x + w - inset - jr
        for px in range(x0, max(x0 + 2, x1)):
            nx = (px - x) / max(1.0, float(w - 1))
            mat, bt = tex_cluster(px, y + dy, top_mat, 5 if nx < 0.55 else 4, s=seed, scale=2, amt=0.36)
            if dy == top_h - 1 and nx < 0.70 and (px // 3) % 3 != 1:
                bt = min(c.ramp_len(mat) - 1, 5)
            c.P(px, y + dy, mat, bt)

    for dy in range(front_h):
        py = y + top_h + dy
        inset = 1 if (dy == front_h - 1 and w >= 8) else 0
        jl = h32(dy + 13, 3, seed) % 2
        jr = h32(dy + 17, 4, seed) % 2
        x0 = x + inset + jl
        x1 = x + w - inset - jr
        band = dy // 2
        for px in range(x0, max(x0 + 2, x1)):
            nx = (px - x) / max(1.0, float(w - 1))
            if dy == 0:
                c.P(px, py, shd_mat if (px // 3) % 3 != 2 else front_mat, 2 if nx < 0.5 else 1)
                continue
            if nx < 0.28:
                mat = "cedar" if band % 2 == 0 else front_mat
                t = 4
            elif nx < 0.65:
                mat = front_mat if (px // 2 + band) % 2 == 0 else "cedar"
                t = 3
            elif nx < 0.85:
                mat, t = shd_mat, 2
            else:
                mat, t = shd_mat, 1
            if dy % 3 == 2:
                mat, t = shd_mat, max(1, t - 1)
            c.P(px, py, mat, t)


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
    """Sculpt one distinct 3D serrated leaf/blossom lobe with own 45-deg top-left lighting."""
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
                if g and g[0] in ("foliage", "green", "moss", "midori", "teal", "pink", "red"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.16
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
        (-rx // 2, -ry // 2, 3, 2, top_t, accent_mat or main_mat),
        (-1, -ry + 2, 3, 2, top_t, accent_mat or main_mat),
        (1, -ry // 2 + 1, 3, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 3, 2, mid_t + (1 if top_t >= 5 else 0), main_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    foliage_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 45-deg top-left selective outline."""
    fmats = foliage_mats or {"foliage", "green", "moss", "midori", "teal", "pink", "red", "yellow"}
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
            if mat in fmats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.68 and y < c.h * 0.52) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, 2))


# ── Item Builders (de05_b02) ──────────────────────────────────────────────────


def build_tree_wadi_fig(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-tree-wadi-fig (48x64): Gnarled 3/4 pale-barked desert fig gripping a sandstone boulder."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear shaded olive-emerald fig bough pockets
    sculpt_tuft_lobe(c, 12, 24, 9, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=11)
    sculpt_tuft_lobe(c, 36, 25, 9, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=12)

    # 2. Layered 3/4 Warm Wadi Sandstone Boulder (x=9..39, y=38..58 — 7px top plane + 13px eroded front!)
    draw_sandstone_boulder(c, 9, 38, 30, 7, 13, top_mat="straw", front_mat="rooftile", shd_mat="soil", seed=15)
    stamp_pad(c, 6, 54, 6, 4, "moss", 4)
    stamp_pad(c, 36, 54, 6, 4, "foliage", 3)

    # 3. Gnarled Pale-Barked Desert Fig Trunk & Strangler Roots Clamping Over Sandstone Boulder
    thick_limb(c, [(21, 34, 5), (13, 27, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=2, horiz=True)
    thick_limb(c, [(27, 34, 5), (35, 28, 4)], "kinari", "stone", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(23, 28, 6), (24, 38, 7)], "cream", "kinari", "stone", lit_t=6, mid_t=4, shd_t=2)

    # Thick pale strangler roots snaking across 3/4 boulder top -> knuckle bevel -> clamping down rock face!
    thick_limb(c, [(21, 37, 4), (16, 42, 4), (14, 45, 4), (13, 57, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(24, 38, 4), (24, 45, 4), (25, 58, 4)], "cream", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 37, 4), (33, 42, 4), (35, 46, 3), (35, 57, 3)], "kinari", "stone", "wood", lit_t=4, mid_t=2, shd_t=1)

    # 4. Broad Sculpted Desert Fig Leaf Tufts + Tiny Ripe Purple-Crimson Wild Figs
    sculpt_tuft_lobe(c, 10, 22, 8, 5, main_mat="foliage", sec_mat="moss", accent_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=21)
    sculpt_tuft_lobe(c, 38, 23, 8, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=22)
    sculpt_tuft_lobe(c, 24, 24, 10, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=23)

    sculpt_tuft_lobe(c, 15, 15, 9, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=24)
    sculpt_tuft_lobe(c, 33, 16, 9, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=25)
    sculpt_tuft_lobe(c, 24, 9, 10, 5, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=26)
    stamp_pad(c, 17, 6, 5, 3, "foliage", 6)

    # Small 2x2 paired purple-red wild wadi figs tucked under leaf clusters
    for fx, fy in ((14, 24), (27, 25), (33, 21), (19, 17)):
        c.R(fx, fy, 2, 2, "maple", 3)
        c.P(fx, fy, "pink", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 58, 30, h=2, mat="ink", t=0)
    return c


def build_tree_bloom_tamarisk(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-tree-bloom-tamarisk (48x64): Feathery 3/4 desert tamarisk crowned with pink blossom plumes."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear feathery blue-green needle-foliage pockets
    sculpt_tuft_lobe(c, 13, 27, 8, 6, main_mat="midori", sec_mat="teal", top_t=4, mid_t=2, shd_t=1, seed=101)
    sculpt_tuft_lobe(c, 35, 28, 8, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=102)

    # 2. Sandy Desert Stone Root Base & Leaning Wind-Swept Darkwood/Cedar Trunk
    draw_sandstone_boulder(c, 11, 52, 26, 3, 4, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=103)
    thick_limb(c, [(22, 41, 4), (13, 31, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 40, 4), (35, 32, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(25, 34, 5), (23, 45, 6), (21, 54, 6)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 49, 4), (30, 55, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 3. Feathery Glaucous Blue-Green Tamarisk Sprays Beneath & Around Pink Plumes
    sculpt_tuft_lobe(c, 11, 25, 8, 5, main_mat="midori", sec_mat="teal", accent_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 37, 26, 8, 5, main_mat="midori", sec_mat="teal", top_t=4, mid_t=3, shd_t=1, seed=112)
    sculpt_tuft_lobe(c, 24, 27, 9, 5, main_mat="midori", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=113)
    # Cascading feathery tamarisk plume tips (2x3 stepped tassels)
    for tx, ty, tm, tt in ((6, 28, "midori", 4), (16, 31, "teal", 3), (31, 31, "midori", 3), (40, 29, "midori", 3)):
        c.R(tx, ty, 2, 4, tm, tt)
        c.HL(tx, ty + 3, 2, "teal", 2)

    # 4. Billowing Soft Rose-Pink Tamarisk Blossom Plumes Crowning the Canopy!
    sculpt_tuft_lobe(c, 13, 18, 9, 5, main_mat="pink", sec_mat="kinari", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=121)
    sculpt_tuft_lobe(c, 34, 19, 9, 5, main_mat="pink", sec_mat="red", accent_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=122)
    sculpt_tuft_lobe(c, 24, 18, 10, 5, main_mat="pink", sec_mat="kinari", accent_mat="pink", top_t=5, mid_t=4, shd_t=2, seed=123)

    sculpt_tuft_lobe(c, 18, 11, 8, 5, main_mat="pink", sec_mat="kinari", top_t=5, mid_t=4, shd_t=2, seed=124)
    sculpt_tuft_lobe(c, 29, 11, 8, 5, main_mat="pink", sec_mat="red", top_t=5, mid_t=3, shd_t=1, seed=125)
    stamp_pad(c, 15, 7, 5, 2, "kinari", 5)
    stamp_pad(c, 10, 15, 4, 2, "pink", 5)

    # Fallen pink blossom drift & grass tuft at base
    stamp_pad(c, 13, 55, 5, 2, "pink", 4)
    stamp_pad(c, 31, 54, 5, 3, "midori", 4)

    cleanup_confetti_and_selout(c, foliage_mats={"midori", "teal", "foliage", "pink", "kinari", "red"})
    c.foot_shadow(10, 57, 28, h=2, mat="ink", t=0)
    return c


def draw_saguaro_column(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    y_bot: int,
    half_w: int,
    *,
    is_right_arm: bool = False,
) -> None:
    """Sculpt a 3/4 fluted vertical saguaro cactus column with pleated vertical ribs & areole spines."""
    span_h = max(1, y_bot - y_top)
    for py in range(y_top, y_bot + 1):
        # Rounded dome cap over top 3 rows
        dome_trim = 2 if (py == y_top and half_w >= 4) else (1 if py <= y_top + 1 else 0)
        hw = max(2, half_w - dome_trim)
        vy = (py - y_top) / float(span_h)
        band = (py - y_top) // 4
        for dx in range(-hw, hw + 1):
            px = cx + dx
            nx = dx / max(1.0, float(half_w))
            # Vertical pleated rib flutes every 2px + natural top-to-bottom 3/4 value step!
            is_groove = ((dx + half_w) % 2 == 1) and (-hw + 1 <= dx <= hw - 1)
            v_drop = 1 if (vy > 0.62 and band % 2 == 1) else 0
            if py <= y_top + 1 and nx < 0.25:
                mat, tone = "foliage", 6 if not is_right_arm else 5
            elif nx < -0.50:
                use_moss = (band % 3 == 1)
                mat = "moss" if use_moss else "foliage"
                tone = (5 if not is_right_arm else 4) - v_drop
            elif nx < -0.05:
                if is_groove:
                    mat, tone = ("teal" if band % 3 == 2 else "green"), 3 - v_drop
                else:
                    mat = "foliage" if band % 4 != 3 else "green"
                    tone = (5 if mat == "foliage" else 4) - (1 if is_right_arm else 0) - v_drop
            elif nx < 0.48:
                mat = "teal" if is_groove else ("green" if band % 3 != 2 else "foliage")
                tone = (2 if is_groove else 3) - (1 if vy > 0.78 and not is_groove else 0)
            else:
                mat = "teal" if band % 3 != 1 else "green"
                tone = 1
            # Woody basal corking near ground collar
            if py >= y_bot - 3 and not is_right_arm:
                mat = "straw" if nx < 0 else "wood"
                tone = 3 if nx < 0 else 2
            c.P(px, py, mat, max(1, tone))

    # Paired 2px pale spine/areole tufts along sunlit rib ridges (every 5px vertically)
    for py in range(y_top + 4, y_bot - 3, 5):
        c.HL(cx - max(2, half_w - 1), py, 2, "cream", 5)
        if half_w >= 4:
            c.HL(cx, py + 2, 2, "moss", 5)


def draw_cactus_crown_flowers(c: MaterialCanvas, cx: int, cy: int) -> None:
    """Paint bright yellow-and-pink saguaro crown blossoms on 3/4 column dome."""
    c.R(cx - 3, cy - 2, 3, 2, "pink", 4)
    c.R(cx - 2, cy - 3, 3, 2, "yellow", 5)
    c.R(cx + 1, cy - 2, 3, 2, "pink", 3)
    c.HL(cx, cy - 2, 2, "orange", 4)


def build_tree_saguaro_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-tree-saguaro-giant (32x64): Sculpted 3/4 ribbed emerald columnar cactus + 2 arms + blooms."""
    c = MaterialCanvas(32, 64, ramps)

    # 1. Warm Desert Sandstone & Gravel Base (x=4..27, y=53..59 -> occupies bottom row across both columns!)
    draw_sandstone_boulder(c, 5, 53, 22, 3, 4, top_mat="straw", front_mat="rooftile", shd_mat="soil", seed=301)
    stamp_pad(c, 3, 55, 5, 3, "moss", 4)
    stamp_pad(c, 23, 55, 5, 3, "straw", 4)

    # 2. Left Upturned Saguaro Arm (elbow at y=36..39, vertical arm x=3..9, y=21..39 -> occupies rx=0, ry=1..2)
    # Horizontal curved elbow bridge from x=6..12 at y=35..39
    for py in range(35, 40):
        for px in range(5, 13):
            tone = 5 if py == 35 else (4 if py <= 37 else 2)
            c.P(px, py, "foliage" if py <= 36 else "green", tone)
    draw_saguaro_column(c, 6, 20, 38, 3, is_right_arm=False)
    draw_cactus_crown_flowers(c, 6, 20)

    # 3. Right Upturned Saguaro Arm (elbow at y=29..33, vertical arm x=22..28, y=14..32 -> occupies rx=1, ry=0..2)
    for py in range(29, 34):
        for px in range(19, 27):
            tone = 4 if py == 29 else (3 if py <= 31 else 1)
            c.P(px, py, "green" if py <= 31 else "teal", tone)
    draw_saguaro_column(c, 25, 14, 32, 3, is_right_arm=True)
    draw_cactus_crown_flowers(c, 25, 14)

    # 4. Towering Central Ribbed Saguaro Column (cx=15, half_w=4 -> x=11..19, y=6..55 -> occupies both rx=0 & rx=1 in ry=0..3!)
    draw_saguaro_column(c, 15, 6, 55, 4, is_right_arm=False)
    draw_cactus_crown_flowers(c, 15, 6)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 58, 22, h=2, mat="ink", t=0)
    return c


def build_tree_sun_bleached_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-tree-sun-bleached-snag (48x64): Twisted cream-wood desert snag + sandstone + succulent."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Layered Red-Ochre Desert Sandstone Outcrop Base (x=7..41, y=47..58)
    draw_sandstone_boulder(c, 8, 47, 32, 5, 7, top_mat="straw", front_mat="brick", shd_mat="soil", seed=401)

    # 2. Sun-Bleached Twisted Cream-Wood Snag Trunk & Forked Dead Boughs
    # Back-right jagged bleached bough (y=10..33)
    thick_limb(c, [(25, 33, 5), (32, 24, 4), (38, 16, 3), (42, 11, 2)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(33, 23, 3), (39, 24, 2)], "kinari", "stone", "wood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Tall sweeping left-center bleached antlers (y=6..34)
    thick_limb(c, [(22, 34, 6), (16, 24, 5), (12, 14, 3), (8, 8, 2)], "cream", "cream", "kinari", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(17, 22, 4), (21, 13, 3), (24, 6, 2)], "cream", "kinari", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(13, 18, 3), (6, 20, 2)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # Gnarled sun-bleached main trunk with weathered wood grain splits & dark hollow (y=30..55)
    for py in range(30, 56):
        sway = int(round(math.sin((py - 30) * 0.20) * 2.2))
        tf = max(0.0, (py - 40) / 15.0)
        xl = int(round(19 - 4 * tf)) + sway
        xr = int(round(28 + 4 * tf)) + sway
        w = max(5, xr - xl + 1)
        for px in range(xl, xr + 1):
            fx = (px - xl) / max(1, w - 1)
            grain = (py // 3 + px) % 4
            if fx < 0.30:
                c.P(px, py, "cream", 6 if fx < 0.16 else 5)
            elif fx < 0.62:
                c.P(px, py, "kinari" if grain != 0 else "straw", 4 if grain != 2 else 3)
            elif fx < 0.84:
                c.P(px, py, "stone", 2)
            else:
                c.P(px, py, "wood", 1)

    # Deep weathered spiral bark fissure & hollow cavity
    c.R(23, 38, 3, 8, "darkwood", 1)
    c.VL(22, 38, 8, "cream", 5)
    # Bleached root claws gripping the red sandstone
    thick_limb(c, [(19, 49, 4), (13, 55, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 49, 4), (34, 55, 4)], "kinari", "stone", "wood", lit_t=4, mid_t=2, shd_t=1)

    # 3. Hardy Blue-Green Desert Agave/Succulent Rosette & Bright Orange Desert Bloom at Base!
    for bx, by, bw, bh, bm, bt in (
        (29, 44, 4, 3, "teal", 4),
        (33, 43, 3, 4, "green", 4),
        (36, 45, 4, 3, "teal", 3),
        (31, 46, 5, 3, "foliage", 5),
        (35, 47, 4, 3, "green", 2),
    ):
        stamp_pad(c, bx, by, bw, bh, bm, bt)
    # Sunny orange-yellow succulent flower spike
    c.R(33, 40, 3, 3, "orange", 4)
    c.HL(33, 40, 2, "yellow", 5)
    stamp_pad(c, 10, 46, 5, 3, "moss", 4)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 58, 32, h=2, mat="ink", t=0)
    return c


def draw_opuntia_pad(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    tilt: float = 0.0,
    shade_bias: int = 0,
    seed: int = 1,
) -> None:
    """Sculpt a thick 3/4 beveled prickly-pear cactus cladode paddle with spine tufts (zero flat fillRect)."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            # Tilted paddle silhouette (slightly narrower at base, broader near upper half)
            tx = dx - dy * tilt
            taper = 1.08 if dy < 0 else 0.90
            nx = tx / max(1.0, rx * taper)
            ny = dy / max(1.0, float(ry))
            d = nx * nx + ny * ny
            if d > 1.0:
                continue
            # 3/4 thick top-left rim bevel vs sculpted inner paddle face
            if d >= 0.68 and (nx < 0.25 and ny < 0.15):
                mat, tone = "foliage", max(3, 5 + shade_bias)
            elif d >= 0.72 and (nx > 0.20 or ny > 0.35):
                mat, tone = "teal", max(1, 2 + min(0, shade_bias))
            else:
                cl = (h32((cx + dx) // 2, (cy + dy) // 2, seed) % 3) - 1
                if nx + ny < -0.25:
                    mat = "foliage" if cl >= 0 else "green"
                    tone = max(2, 4 + shade_bias + (1 if cl > 0 else 0))
                elif nx + ny < 0.35:
                    mat = "green" if cl <= 0 else "foliage"
                    tone = max(2, 3 + shade_bias)
                else:
                    mat, tone = "teal" if cl < 0 else "green", max(1, 2 + shade_bias)
            c.P(cx + dx, cy + dy, mat, min(c.ramp_len(mat) - 1, tone))

    # 2px cream spine-areole clusters on paddle face
    c.HL(cx - 1, cy - 1, 2, "cream", 5 if shade_bias >= 0 else 4)


def draw_prickly_tuna(c: MaterialCanvas, x: int, y: int, *, bloom: bool = False) -> None:
    """Paint a glossy 3x3 ruby prickly-pear fruit ('tuna') or sunny yellow cactus cup flower."""
    if bloom:
        c.R(x, y, 3, 3, "yellow", 4)
        c.HL(x, y, 2, "yellow", 5)
        c.P(x + 1, y + 1, "orange", 4)
        c.P(x + 2, y + 2, "orange", 3)
    else:
        c.R(x, y, 3, 3, "red", 3)
        c.HL(x, y, 2, "red", 5)
        c.P(x + 2, y + 2, "maple", 2)


def build_bush_prickly_pear(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-bush-prickly-pear (32x32): 3/4 cluster of chunky green cactus pads + red fruits + yellow blooms."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Warm Sandy Desert Stone Base (x=4..27, y=23..28)
    draw_sandstone_boulder(c, 5, 23, 22, 2, 4, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=501)

    # 2. Rear Tier of 3/4 Cactus Pads
    draw_opuntia_pad(c, 11, 13, 4, 5, tilt=-0.20, shade_bias=-1, seed=511)
    draw_opuntia_pad(c, 21, 13, 4, 5, tilt=0.22, shade_bias=-1, seed=512)

    # 3. Mid & Front Overlapping Chunky Cactus Pads (occupying all 4 quadrants rx=0..1, ry=0..1!)
    draw_opuntia_pad(c, 16, 19, 5, 5, tilt=0.0, shade_bias=0, seed=513)
    draw_opuntia_pad(c, 8, 19, 4, 4, tilt=-0.28, shade_bias=0, seed=514)
    draw_opuntia_pad(c, 23, 20, 4, 4, tilt=0.28, shade_bias=-1, seed=515)
    draw_opuntia_pad(c, 15, 10, 4, 4, tilt=0.05, shade_bias=1, seed=516)

    # 4. Glossy Crimson Prickly-Pear Tunas & Sunny Yellow Blooms Crowning Upper Pads!
    draw_prickly_tuna(c, 8, 6, bloom=False)
    draw_prickly_tuna(c, 13, 4, bloom=True)
    draw_prickly_tuna(c, 17, 5, bloom=False)
    draw_prickly_tuna(c, 22, 7, bloom=True)
    draw_prickly_tuna(c, 5, 13, bloom=False)
    draw_prickly_tuna(c, 25, 14, bloom=False)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 28, 10, h=2, mat="ink", t=0)
    c.foot_shadow(17, 28, 10, h=2, mat="ink", t=0)
    return c


def build_bush_bougainvillea_bloom(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-bush-bougainvillea-bloom (32x32): Vibrant 3/4 oasis shrub overflowing with crimson-pink blossoms."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Woody Basal Stems & Sandstone Rim (y=22..28)
    draw_sandstone_boulder(c, 6, 24, 20, 2, 3, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=601)
    thick_limb(c, [(13, 25, 3), (10, 19, 2)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(19, 25, 3), (22, 19, 2)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 2. Rich Deep-Emerald Oasis Foliage Mound Base (x=3..28, y=11..25)
    sculpt_tuft_lobe(c, 10, 19, 7, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=611)
    sculpt_tuft_lobe(c, 22, 20, 7, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=612)
    sculpt_tuft_lobe(c, 16, 15, 8, 5, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=613)

    # 3. Overflowing Crimson-Magenta-Pink Bougainvillea Bract Cascades!
    sculpt_tuft_lobe(c, 10, 12, 6, 4, main_mat="pink", sec_mat="red", accent_mat="pink", top_t=5, mid_t=4, shd_t=2, seed=621)
    sculpt_tuft_lobe(c, 21, 13, 6, 4, main_mat="pink", sec_mat="maple", accent_mat="red", top_t=4, mid_t=3, shd_t=1, seed=622)
    sculpt_tuft_lobe(c, 16, 8, 7, 4, main_mat="pink", sec_mat="red", accent_mat="kinari", top_t=5, mid_t=4, shd_t=2, seed=623)
    sculpt_tuft_lobe(c, 16, 18, 6, 4, main_mat="red", sec_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=624)

    # Tiny paired cream-yellow star centers & bright bract highlights
    c.HL(13, 7, 2, "yellow", 5)
    c.HL(9, 12, 2, "kinari", 5)
    c.HL(19, 12, 2, "yellow", 4)
    stamp_pad(c, 6, 17, 3, 2, "pink", 4)
    stamp_pad(c, 22, 18, 3, 2, "red", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    return c


def draw_agave_blade(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    arch: float,
    w_mid: float,
    lit_bias: int = 0,
    is_back: bool = False,
) -> None:
    """Sculpt one thick fleshy 3/4 glaucous blue-green agave leaf with marginal teeth & terminal spine."""
    steps = 14
    vx, vy = x1 - x0, y1 - y0
    vlen = max(1.0, math.hypot(vx, vy))
    nx_p, ny_p = -vy / vlen, vx / vlen
    if nx_p * (-0.7) + ny_p * (-0.7) < 0:
        nx_p, ny_p = -nx_p, -ny_p

    for i in range(steps + 1):
        u = i / steps
        sx = x0 + vx * u
        sy = y0 + vy * u - math.sin(u * math.pi) * arch
        hw = max(0.9, w_mid * math.sin(math.pi * min(1.0, 0.18 + 0.82 * u)))
        r = int(math.ceil(hw + 0.6))
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                along = (dx * vx + dy * vy) / vlen
                across = dx * nx_p + dy * ny_p
                if abs(along) <= 0.95 and abs(across) <= hw:
                    na = across / max(0.8, hw)
                    if is_back:
                        mat = "midori" if na > 0 else "teal"
                        tone = (4 if na > 0.25 else 3) if na > -0.3 else 1
                    else:
                        tip_boost = 1 if (u > 0.58 and int(u * 6) % 2 == 1) else 0
                        if na > 0.32:
                            mat, tone = "midori", min(6, 5 + max(0, lit_bias) + tip_boost)
                        elif na > -0.25:
                            mat = "green" if tip_boost else "teal"
                            tone = max(2, 4 + lit_bias - tip_boost)
                        else:
                            mat, tone = "teal", max(1, 2 + min(0, lit_bias))
                    c.P(int(round(sx)) + dx, int(round(sy)) + dy, mat, tone)

    # Sharp dark-reddish terminal agave spine tip (2px paired so zero confetti!)
    tx, ty = int(round(x1)), int(round(y1))
    c.P(tx, ty, "brick", 3)
    c.P(tx + (1 if x1 >= x0 else -1), ty, "rooftile", 2)


def build_bush_agave_rosette(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-bush-agave-rosette (32x32): Radiating 3/4 thick blue-green spiky agave leaves on sandy stone."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Warm Sandy Desert Stone Base (x=4..27, y=22..28)
    draw_sandstone_boulder(c, 5, 22, 22, 3, 4, top_mat="straw", front_mat="rooftile", shd_mat="soil", seed=701)

    cx, cy = 16.0, 21.0
    # 2. Back-Row Upright & Diagonal Glaucous Agave Blades
    draw_agave_blade(c, cx - 1, cy - 2, 7, 8, arch=1.8, w_mid=2.3, lit_bias=0, is_back=True)
    draw_agave_blade(c, cx, cy - 3, 15, 5, arch=1.0, w_mid=2.5, lit_bias=1, is_back=True)
    draw_agave_blade(c, cx + 1, cy - 2, 24, 8, arch=1.8, w_mid=2.3, lit_bias=-1, is_back=True)

    # 3. Mid-Lateral Wide Radiating Spiky Blades
    draw_agave_blade(c, cx - 2, cy - 1, 3, 15, arch=2.4, w_mid=2.6, lit_bias=1)
    draw_agave_blade(c, cx + 2, cy - 1, 28, 16, arch=2.4, w_mid=2.6, lit_bias=-1)
    draw_agave_blade(c, cx - 1, cy - 2, 11, 7, arch=1.4, w_mid=2.5, lit_bias=1)
    draw_agave_blade(c, cx + 1, cy - 2, 20, 8, arch=1.4, w_mid=2.4, lit_bias=0)

    # 4. Front 3/4 Foreshortened Blades Arching Forward Over the Sandstone Rim + Central Bud Spear
    draw_agave_blade(c, cx - 2, cy, 6, 23, arch=2.0, w_mid=2.5, lit_bias=0)
    draw_agave_blade(c, cx + 2, cy, 25, 23, arch=2.0, w_mid=2.5, lit_bias=-1)
    draw_agave_blade(c, cx, cy, 15, 25, arch=1.5, w_mid=2.6, lit_bias=0)
    # Central tightly furled upright agave heart spear
    draw_agave_blade(c, cx, cy - 1, 16, 9, arch=0.5, w_mid=2.2, lit_bias=1)

    cleanup_confetti_and_selout(c, foliage_mats={"teal", "midori", "green"})
    c.foot_shadow(5, 27, 7, h=2, mat="ink", t=0)
    c.foot_shadow(13, 27, 6, h=2, mat="ink", t=0)
    c.foot_shadow(20, 27, 7, h=2, mat="ink", t=0)
    return c


def draw_papyrus_umbel(c: MaterialCanvas, hx: int, hy: int, rx: int, ry: int, *, lit_bias: int = 0) -> None:
    """Sculpt a fanned 3/4 feathery green-and-golden-straw papyrus umbel crown."""
    # Brown bract cup at top of triangular stalk
    c.R(hx - 1, hy + 1, 3, 2, "wood", 3)
    c.P(hx - 1, hy + 1, "cedar", 4)
    # Radiating feathery umbel rays (stepped 2-3px clusters, sunlit chartreuse top-left + golden straw tips!)
    for row in range(-ry, 2):
        ny = (row + ry) / max(1.0, float(ry + 1))
        span = max(2, int(round(rx * math.sin(min(1.0, 0.25 + 0.75 * ny) * math.pi * 0.62))))
        for dx in range(-span, span + 1):
            px, py = hx + dx, hy + row
            ray = (dx + ry + row) % 3
            if row == -ry and ray == 1 and abs(dx) < span:
                # Feathery crown serration notch!
                continue
            if row <= -ry + 1:
                mat = "straw" if ray == 0 else "foliage"
                tone = min(c.ramp_len(mat) - 1, (5 if dx <= 0 else 4) + max(0, lit_bias))
            elif dx < -1:
                mat = "foliage" if ray != 0 else "moss"
                tone = max(3, 5 + lit_bias)
            elif dx <= 2:
                mat = "green" if ray == 0 else "foliage"
                tone = max(2, 4 + lit_bias)
            else:
                mat, tone = "green", max(1, 2 + min(0, lit_bias))
            c.P(px, py, mat, tone)


def build_bush_papyrus_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-bush-papyrus-reeds (32x32): 3/4 waterside green papyrus stalks with feathery umbel heads."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp Waterside Sandstone, Turquoise Seep & Sheathed Reed Base (x=5..26, y=23..28)
    draw_sandstone_boulder(c, 5, 23, 22, 2, 4, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=801)
    # Sparkling turquoise oasis water seep beside reed roots
    stamp_pad(c, 7, 25, 6, 2, "teal", 4)
    c.HL(8, 25, 3, "teal", 5)

    # 2. Five Splaying 3/4 Triangular Green Papyrus Culm Stalks (2-3px wide so crisp & sturdy!)
    stalks = [
        ((13, 24), (8, 12), 0),
        ((15, 24), (14, 8), 1),
        ((17, 24), (21, 9), 0),
        ((19, 24), (25, 14), -1),
        ((15, 25), (12, 16), 0),
    ]
    for (bx, by), (tx, ty), lb in stalks:
        steps = max(1, abs(by - ty))
        for s in range(steps + 1):
            u = s / steps
            px = int(round(bx + (tx - bx) * u))
            py = int(round(by + (ty - by) * u))
            if s <= 3:
                # Papery reddish-brown basal culm sheath
                c.P(px, py, "cedar", 4)
                c.P(px + 1, py, "wood", 2)
            else:
                c.P(px, py, "foliage", max(3, 4 + lb))
                c.P(px + 1, py, "green", max(1, 2 + lb))

    # Basal sedge leaf blades arching out left & right
    stamp_pad(c, 6, 21, 5, 3, "foliage", 4)
    stamp_pad(c, 21, 21, 5, 3, "green", 3)

    # 3. Layered Feathery Papyrus Umbel Heads (back-to-front!)
    draw_papyrus_umbel(c, 8, 11, 5, 4, lit_bias=0)
    draw_papyrus_umbel(c, 25, 13, 5, 4, lit_bias=-1)
    draw_papyrus_umbel(c, 14, 7, 6, 4, lit_bias=1)
    draw_papyrus_umbel(c, 21, 9, 5, 4, lit_bias=0)
    draw_papyrus_umbel(c, 12, 15, 5, 3, lit_bias=1)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 28, 10, h=2, mat="ink", t=0)
    c.foot_shadow(17, 28, 10, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "de-w05-tree-wadi-fig": build_tree_wadi_fig,
    "de-w05-tree-bloom-tamarisk": build_tree_bloom_tamarisk,
    "de-w05-tree-saguaro-giant": build_tree_saguaro_giant,
    "de-w05-tree-sun-bleached-snag": build_tree_sun_bleached_snag,
    "de-w05-bush-prickly-pear": build_bush_prickly_pear,
    "de-w05-bush-bougainvillea-bloom": build_bush_bougainvillea_bloom,
    "de-w05-bush-agave-rosette": build_bush_agave_rosette,
    "de-w05-bush-papyrus-reeds": build_bush_papyrus_reeds,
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
