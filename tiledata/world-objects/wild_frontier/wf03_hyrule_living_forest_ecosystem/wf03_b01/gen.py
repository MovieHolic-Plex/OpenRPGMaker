#!/usr/bin/env python3
"""wf03_b01 generator: Faron Kapok & Zonai Ruin Banyan (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = ("wf-w03-tree-faron-kapok", "wf-w03-tree-zonai-banyan")


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, moss, or bark cluster (never 1px confetti)."""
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
    """Sculpt a curved 3-6px 3D root or bough with 45-deg top-left lighting."""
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
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated tufts & own top-left light."""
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

    # Serrated 3-5px outer leaf-tuft tabs so silhouette never looks like a smooth oval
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

    # Deep inter-lobe cast crease onto previously painted lobes below/right
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "moss", "midori"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    # Chunky 3x2 stepped directional shading per lobe (4 distinct value zones)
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

    # Stamp crisp overlapping leaf-fan clusters inside EVERY lobe so even right lobes read 3D
    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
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
    """Paint an organically swaying 2-3px moss vine or young aerial root."""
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


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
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
    foliage_mats = {"foliage", "green", "moss", "midori"}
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
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.44) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


def build_faron_kapok(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-faron-kapok (64x80): Towering 3/4 Faron jungle kapok tree."""
    c = MaterialCanvas(64, 80, ramps)

    # 1. Rear shaded jungle canopy pockets behind wide limbs
    sculpt_tuft_lobe(c, 19, 34, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=11)
    sculpt_tuft_lobe(c, 45, 35, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=12)

    # 2. Back flared buttress fins (higher Y = deeper 3/4 ground plane) + lush root-pocket ferns
    thick_limb(c, [(26, 53, 5), (18, 63, 5), (10, 71, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 53, 5), (45, 63, 5), (53, 72, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    stamp_pad(c, 11, 66, 6, 3, "green", 3)
    stamp_pad(c, 9, 68, 4, 2, "foliage", 4)
    stamp_pad(c, 47, 67, 6, 3, "green", 2)
    stamp_pad(c, 50, 69, 4, 2, "foliage", 3)

    # 3. Towering trunk column & thick spreading upper kapok limbs
    thick_limb(c, [(29, 43, 6), (20, 34, 5), (11, 29, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 43, 6), (44, 35, 5), (52, 30, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    for y in range(37, 76):
        tf = max(0.0, (y - 49) / 25.0)
        xl, xr = int(round(25 - 5 * tf)), int(round(38 + 5 * tf))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = (y // 5 + x // 3) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate == 0 else "wood", 5 if fx < 0.14 else 4)
            elif fx < 0.52:
                c.P(x, y, "wood", 4 if plate == 1 else 3)
            elif fx < 0.78:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)

    # Deep vertical buttress bark grooves & dark root-arch hollows (grounded cleanly to y=75)
    c.R(31, 44, 2, 16, "wood", 1)
    c.R(35, 42, 2, 21, "darkwood", 1)
    c.R(20, 67, 7, 9, "darkwood", 0)
    c.R(36, 67, 7, 9, "darkwood", 0)

    # 4. Sweeping 3D front buttress fins (asymmetric staggered Y-depth!)
    thick_limb(c, [(27, 54, 6), (22, 65, 6), (17, 73, 5), (15, 76, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 56, 5), (31, 67, 5), (30, 76, 6)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 55, 6), (41, 65, 5), (46, 73, 5), (48, 75, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    # Damp Faron moss pads & root-crotch ferns bridging root toes seamlessly
    stamp_pad(c, 25, 46, 5, 4, "moss", 3)
    stamp_pad(c, 26, 45, 3, 2, "moss", 4)
    stamp_pad(c, 21, 72, 6, 4, "foliage", 2)
    stamp_pad(c, 22, 72, 4, 2, "moss", 3)
    stamp_pad(c, 36, 72, 6, 4, "green", 1)
    stamp_pad(c, 29, 64, 4, 3, "moss", 3)

    # 5. Organically swaying 2-3px hanging moss lianas beneath outer tiered boughs
    draw_curved_vine(c, [(7, 33), (8, 44), (7, 55)], width=2, mat_l="moss", mat_r="foliage", lit_t=5, tuft_at=(7, 43))
    draw_curved_vine(c, [(15, 36), (16, 44), (15, 51)], width=3, mat_l="foliage", mat_r="green", lit_t=4, tuft_at=(15, 43))
    draw_curved_vine(c, [(47, 36), (48, 47), (47, 57)], width=3, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(47, 46))
    draw_curved_vine(c, [(55, 33), (54, 42), (55, 49)], width=2, mat_l="moss", mat_r="green", lit_t=3, tuft_at=(54, 41))

    # 6. Multi-tiered emerald kapok crown (distinct separated bough silhouettes + upper umbrella crown!)
    # Lower-mid spreading lateral bough pads (wide wings at y=22..37)
    sculpt_tuft_lobe(c, 12, 29, 10, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=21)
    sculpt_tuft_lobe(c, 52, 30, 10, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=22)
    sculpt_tuft_lobe(c, 31, 33, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=23)

    # Mid-tier rainforest shelves (stepped inward slightly to create classic tiered kapok notch!)
    sculpt_tuft_lobe(c, 17, 20, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=24)
    sculpt_tuft_lobe(c, 46, 21, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=25)
    sculpt_tuft_lobe(c, 32, 22, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=26)

    # Upper sunlit umbrella crown tier (distinct top-left, top-right, and apex lobes!)
    sculpt_tuft_lobe(c, 22, 11, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=27)
    sculpt_tuft_lobe(c, 41, 12, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=28)
    sculpt_tuft_lobe(c, 31, 7, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=29)

    cleanup_confetti_and_selout(c)

    # 7. Grounded 2px opaque foot_shadow
    c.foot_shadow(9, 72, 8, h=2, mat="ink", t=0)
    c.foot_shadow(47, 73, 8, h=2, mat="ink", t=0)
    c.foot_shadow(14, 76, 36, h=2, mat="ink", t=0)
    return c


def build_zonai_banyan(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-zonai-banyan (64x64): Broad banyan canopy whose aerial roots grip a carved mossy stone block."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear shaded bough pockets & horizontal banyan limbs supporting aerial prop roots
    sculpt_tuft_lobe(c, 17, 23, 11, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=31)
    sculpt_tuft_lobe(c, 47, 24, 11, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=32)
    thick_limb(c, [(27, 29, 5), (18, 26, 4), (10, 26, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(37, 29, 5), (46, 27, 4), (54, 27, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    # Organically curved outer aerial prop roots descending from lateral limbs to mossy root feet
    thick_limb(c, [(11, 25, 3), (12, 36, 3), (10, 47, 3), (9, 57, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(11, 46, 3), (12, 56, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    c.R(9, 52, 4, 5, "darkwood", 1)
    stamp_pad(c, 7, 56, 7, 3, "wood", 3)
    c.HL(8, 56, 4, "cedar", 4)

    thick_limb(c, [(53, 27, 3), (52, 37, 3), (54, 47, 3), (55, 56, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(53, 45, 3), (52, 55, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    c.R(52, 51, 4, 5, "darkwood", 0)
    stamp_pad(c, 50, 55, 7, 3, "wood", 2)

    # Short swaying young aerial root tendrils under far wing tips (2px thick)
    draw_curved_vine(c, [(5, 24), (6, 31), (5, 37)], width=2, mat_l="cedar", mat_r="wood", lit_t=4, shd_t=1)
    draw_curved_vine(c, [(58, 25), (57, 32), (58, 38)], width=2, mat_l="wood", mat_r="darkwood", lit_t=3, shd_t=1)

    # 2. Carved Mossy Zonai Ruin Stone Block (x=15..49, y=35..59 -> 10px 3/4 top plane = 40% top!)
    c.box3(15, 35, 35, 10, 15, "flagstone", tt=4, ft=2, seed=44)
    c.R(15, 35, 2, 2, None)
    c.R(48, 35, 2, 2, None)
    c.F(17, 36, 30, 8, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "flagstone", 4, s=71, scale=4, amt=0.34))
    c.HL(17, 44, 31, "stone", 5)      # 1px sunlit front bevel
    c.HL(16, 45, 32, "flagstone", 1)  # 1px overhang lip shadow
    c.R(45, 45, 5, 15, "flagstone", 1)
    c.R(47, 46, 3, 14, "stone", 0)
    c.R(14, 58, 36, 2, "flagstone", 2)
    c.HL(14, 58, 30, "stone", 3)
    c.R(45, 58, 5, 2, "stone", 0)

    # Carved Zonai geometric spiral/eye relief panel (x=23..37, y=47..57)
    c.R(23, 47, 15, 10, "flagstone", 1)
    c.R(24, 48, 13, 8, "stone", 3)
    c.R(25, 49, 11, 2, "stone", 0)
    c.R(25, 54, 11, 2, "stone", 0)
    c.R(25, 49, 2, 7, "stone", 0)
    c.R(34, 49, 2, 7, "stone", 0)
    c.HL(26, 56, 10, "flagstone", 4)
    c.R(29, 51, 3, 3, "teal", 3)
    c.R(29, 51, 2, 2, "teal", 4)
    c.R(27, 51, 2, 3, "midori", 3)
    c.R(32, 51, 2, 3, "midori", 2)

    # Thick velvety moss cushions blanketing portions of the 3/4 stone top slab & plinth
    stamp_pad(c, 16, 35, 9, 5, "moss", 4)
    stamp_pad(c, 17, 35, 6, 3, "moss", 5)
    c.HL(17, 39, 7, "foliage", 2)
    stamp_pad(c, 41, 36, 7, 5, "moss", 3)
    stamp_pad(c, 42, 36, 4, 3, "moss", 4)
    stamp_pad(c, 15, 56, 5, 3, "moss", 3)
    stamp_pad(c, 33, 57, 5, 3, "moss", 2)

    # 3. Braided banyan trunk & chunky 4-5px strangler roots clamping OVER the stone block
    c.R(25, 23, 14, 7, "foliage", 0)
    thick_limb(c, [(26, 36, 6), (28, 29, 6), (22, 23, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 36, 6), (34, 29, 6), (42, 24, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(31, 37, 5), (31, 27, 5)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)

    # Front-left strangler root: snakes over 3/4 top -> sunlit knuckle over bevel -> grips stone left face
    thick_limb(c, [(26, 35, 5), (22, 40, 4), (19, 44, 4), (19, 53, 4), (18, 60, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    stamp_pad(c, 18, 43, 4, 3, "cedar", 5)
    c.VL(22, 46, 13, "stone", 0)
    thick_limb(c, [(19, 52, 3), (15, 59, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)

    # Front-right strangler root framing the Zonai relief
    thick_limb(c, [(35, 35, 5), (38, 40, 4), (40, 44, 4), (40, 53, 4), (41, 60, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 38, 43, 4, 2, "cedar", 4)
    c.VL(43, 46, 13, "stone", 0)

    # Right-corner root clamp
    thick_limb(c, [(39, 35, 4), (45, 39, 4), (47, 45, 4), (48, 59, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 4. Scalloped broad 3/4 banyan canopy (8 distinct overlapping Keyaki tuft lobes, zero flat bottom bar!)
    sculpt_tuft_lobe(c, 10, 19, 9, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=41)
    sculpt_tuft_lobe(c, 53, 20, 9, 6, main_mat="midori", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=42)
    sculpt_tuft_lobe(c, 24, 21, 9, 6, main_mat="foliage", sec_mat="midori", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=43)
    sculpt_tuft_lobe(c, 39, 22, 9, 6, main_mat="foliage", sec_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=44)

    sculpt_tuft_lobe(c, 18, 13, 10, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=45)
    sculpt_tuft_lobe(c, 45, 14, 10, 6, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=46)
    sculpt_tuft_lobe(c, 32, 14, 11, 6, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=47)

    sculpt_tuft_lobe(c, 25, 8, 9, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=48)
    sculpt_tuft_lobe(c, 37, 8, 9, 5, main_mat="foliage", sec_mat="midori", top_t=5, mid_t=4, shd_t=1, seed=49)

    cleanup_confetti_and_selout(c)

    # 5. Grounded 2px opaque foot_shadow
    c.foot_shadow(7, 58, 8, h=2, mat="ink", t=0)
    c.foot_shadow(50, 57, 8, h=2, mat="ink", t=0)
    c.foot_shadow(14, 60, 36, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "wf-w03-tree-faron-kapok": build_faron_kapok,
        "wf-w03-tree-zonai-banyan": build_zonai_banyan,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
