#!/usr/bin/env python3
"""wf03_b17 generator: Thousand-Year Inosculated Twin Elder Tree (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = ("wf-w03-elder-twin-fused",)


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
    """Sculpt a curved 3-7px 3D root, graft bridge, or bough with 45-deg top-left lighting."""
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
    accent_mat: str | None = "moss",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated tufts & own 45-deg light."""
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

    # Serrated 3-5px outer leaf-tuft tabs so silhouette never reads as a smooth oval
    n_tabs = max(8, (rx + ry) // 2 + 2)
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

    # Deep inter-lobe cast crease onto previously painted foliage below/right
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "moss", "midori", "teal"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    # Chunky 3x2 stepped directional shading per lobe (4 distinct value steps)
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

    # Stamp crisp overlapping leaf-fan clusters inside every lobe for chunky 3D volume
    fan_offsets = [
        (-rx // 2, -ry // 2, 5, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, accent_mat or main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), sec_mat),
        (-rx // 2 + 1, 0, 5, 3, min(n_main - 1, mid_t + 1), main_mat),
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
    mat_r: str = "green",
    lit_t: int = 4,
    shd_t: int = 1,
    tuft_at: tuple[int, int] | None = None,
) -> None:
    """Paint an organically swaying 2-3px moss liana beneath ancient emerald boughs."""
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


def paint_trunk_column(
    c: MaterialCanvas,
    y0: int,
    y1: int,
    cx_fn,
    hw_fn,
    *,
    lit_boost: int = 0,
    inner_side: str = "right",
    seed: int = 7,
) -> None:
    """Sculpt a thick gnarled 3/4 elder trunk shaft with chunky vertical bark plates & inner wall."""
    for y in range(y0, y1 + 1):
        cx = cx_fn(y)
        hw = hw_fn(y)
        xl, xr = int(round(cx - hw)), int(round(cx + hw))
        w = max(5, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 3, y // 5, seed) % 3
            if fx < 0.22:
                mat = "cedar" if (plate != 2 or lit_boost >= 0) else "wood"
                t = max(2, min(5, (5 if fx < 0.12 else 4) + lit_boost))
            elif fx < 0.54:
                mat = "wood"
                t = max(2, min(5, (4 if plate == 0 else 3) + lit_boost))
            elif fx < 0.80:
                mat = "wood"
                t = max(1, 2 + min(0, lit_boost))
            else:
                mat = "darkwood" if fx > 0.88 else "wood"
                t = 0 if (fx > 0.92 and lit_boost < 0) else 1
            c.P(x, y, mat, t)
        # 3/4 inner arch side-wall return thickness
        if inner_side == "right" and y >= 53:
            c.P(xr - 1, y, "darkwood", 1)
            c.P(xr, y, "darkwood", 0)
        elif inner_side == "left" and y >= 51:
            c.P(xl, y, "cedar", 4)
            c.P(xl + 1, y, "wood", 3)


def draw_shide_streamer(c: MaterialCanvas, x: int, y: int, *, bright: bool = True, seal: bool = False) -> None:
    """Paint a chunky 3-4px wide stepped sacred paper shide/talisman streamer (zero 1px lines)."""
    hi = 6 if bright else 5
    mid = 5 if bright else 4
    shd = 2 if bright else 1
    if seal:
        # 4px wide cream talisman plaque with 2px red cinnabar seal header & glyph strip
        c.R(x, y, 4, 8, "cream", mid)
        c.VL(x, y, 8, "cream", hi)
        c.VL(x + 3, y, 8, "cream", shd)
        c.HL(x, y + 7, 4, "cream", shd)
        c.R(x + 1, y + 1, 2, 2, "red", 4)
        c.R(x + 1, y + 4, 2, 2, "red", 2)
    else:
        # Stepped 3px zigzag shide folds (2x3 + 3x3 + 3x3 chunky folds)
        c.R(x, y, 3, 3, "white", hi)
        c.P(x + 2, y + 2, "coolwhite", shd)
        c.R(x + 1, y + 2, 3, 3, "white", mid)
        c.VL(x + 1, y + 2, 3, "white", hi)
        c.P(x + 3, y + 4, "coolwhite", shd)
        c.R(x, y + 4, 3, 3, "white", mid)
        c.VL(x, y + 4, 2, "white", hi)
        c.HL(x, y + 6, 3, "coolwhite", shd)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
    protected = {"ink", "white", "coolwhite", "cream", "red", "straw"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in protected:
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
    foliage_mats = {"foliage", "green", "moss", "midori", "teal"}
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
                    floor_t = 3 if (x < c.w * 0.68 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            elif mat in {"white", "coolwhite", "cream", "straw", "red"}:
                if dn_e or rt_e:
                    c.P(x, y, mat, min(tone, 1))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 8 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


def build_elder_twin_fused(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-elder-twin-fused (80x80): Two thick 3/4 trunks fused into one vast emerald canopy with sacred rope."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Deep rear emerald under-canopy pockets framing the upper twin boughs
    sculpt_tuft_lobe(c, 20, 35, 13, 8, main_mat="green", sec_mat="midori", accent_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 40, 36, 13, 7, main_mat="green", sec_mat="foliage", accent_mat=None, top_t=3, mid_t=1, shd_t=0, seed=102)
    sculpt_tuft_lobe(c, 60, 36, 13, 8, main_mat="midori", sec_mat="green", accent_mat=None, top_t=3, mid_t=1, shd_t=0, seed=103)

    # 2. Staggered 3/4 back root buttresses & forest-floor fern cushions (right trunk sits 4px deeper in Y!)
    thick_limb(c, [(23, 59, 5), (15, 67, 5), (9, 72, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(57, 56, 5), (65, 64, 5), (71, 69, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 10, 68, 6, 3, "green", 3)
    stamp_pad(c, 9, 69, 4, 2, "moss", 4)
    stamp_pad(c, 65, 65, 6, 3, "green", 2)
    stamp_pad(c, 67, 66, 4, 2, "foliage", 3)

    # 3. Deeper Back-Right Elder Trunk (staggered base at y=71..72, x~53 -> leaning inward to x~48 at crown)
    thick_limb(c, [(50, 44, 6), (60, 36, 5), (68, 32, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(47, 43, 6), (42, 36, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    paint_trunk_column(
        c,
        40,
        71,
        cx_fn=lambda y: 48.0 + (y - 40) * 0.18,
        hw_fn=lambda y: 5.5 + max(0.0, (y - 58) * 0.28),
        lit_boost=-1,
        inner_side="left",
        seed=19,
    )
    # Gnarled bark furrows & warm shelf-fungus bracket on deeper right trunk
    c.R(53, 45, 2, 19, "darkwood", 1)
    c.R(51, 65, 6, 7, "darkwood", 0)
    thick_limb(c, [(49, 58, 5), (46, 66, 5), (45, 71, 5)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(53, 59, 5), (55, 67, 5), (56, 72, 5)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(57, 58, 5), (62, 66, 5), (66, 71, 5)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 58, 57, 4, 2, "orange", 4)
    c.HL(58, 59, 4, "wood", 1)
    stamp_pad(c, 49, 68, 5, 3, "moss", 3)
    stamp_pad(c, 59, 68, 5, 3, "green", 1)

    # 4. Closer Front-Left Elder Trunk (staggered forward to y=75..76, x~26 -> rising inward to x~31)
    thick_limb(c, [(28, 45, 7), (18, 36, 5), (10, 31, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(32, 44, 6), (37, 36, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    paint_trunk_column(
        c,
        40,
        75,
        cx_fn=lambda y: 31.0 - (y - 40) * 0.15,
        hw_fn=lambda y: 6.0 + max(0.0, (y - 61) * 0.30),
        lit_boost=0,
        inner_side="right",
        seed=13,
    )
    c.R(26, 46, 2, 18, "wood", 1)
    c.R(30, 44, 2, 17, "darkwood", 1)
    c.R(22, 68, 6, 8, "darkwood", 0)
    thick_limb(c, [(23, 60, 6), (18, 69, 6), (14, 75, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=4, shd_t=1)
    thick_limb(c, [(27, 61, 5), (26, 70, 5), (25, 76, 6)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 60, 5), (34, 69, 5), (36, 74, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # 5. Inosculated Twin Graft Bridge (`연리지`, x=29..51, y=46..55) with 3/4 top plane & shaded soffit!
    # Diagonal living wood fusion limb slanted in 3/4 depth from front-left (y=49) to back-right (y=47)
    thick_limb(
        c,
        [(29, 50, 7), (36, 49, 7), (43, 48, 7), (50, 47, 7)],
        "cedar",
        "wood",
        "darkwood",
        lit_t=5,
        mid_t=3,
        shd_t=1,
        horiz=True,
    )
    # Thick 2-3px dark soffit underside of the fused arch + swollen bark graft callus knots
    for x in range(32, 48):
        sy = 53 - (x - 32) // 7
        c.P(x, sy, "wood", 1)
        c.P(x, sy + 1, "darkwood", 0)
    stamp_pad(c, 30, 47, 5, 3, "cedar", 4)
    stamp_pad(c, 45, 45, 5, 3, "wood", 3)
    # Lush sunlit moss saddle resting on the 3/4 top plane of the fused `연리지` bridge
    stamp_pad(c, 35, 45, 8, 3, "moss", 4)
    stamp_pad(c, 36, 45, 5, 2, "moss", 5)

    # Moss cushions & root-pocket ferns across the ancient front roots
    stamp_pad(c, 21, 47, 5, 3, "moss", 4)
    stamp_pad(c, 22, 46, 3, 2, "moss", 5)
    stamp_pad(c, 19, 72, 6, 4, "foliage", 3)
    stamp_pad(c, 20, 72, 4, 2, "moss", 4)
    stamp_pad(c, 28, 72, 6, 4, "green", 2)
    stamp_pad(c, 23, 63, 4, 3, "moss", 3)

    # 6. Sacred Shimenawa Rope (`금줄`, 3px thick braided straw) snugly wrapping BOTH fused twin trunks!
    for x in range(22, 57):
        u = (x - 22) / 34.0
        sag = math.sin(u * math.pi) * 2.3
        ry = int(round(52.0 - u * 2.5 + sag))
        twist = ((x + ry) // 3) % 3
        top_t = 5 if (x < 46 and twist != 2) else 4
        mid_t = 4 if twist == 0 else 3
        c.P(x, ry, "straw", top_t)
        c.P(x, ry + 1, "straw", mid_t)
        c.P(x, ry + 2, "straw", 2 if twist == 1 else 1)
        if x in (22, 56):
            c.P(x, ry - 1, "straw", 4 if x == 22 else 2)
        if c.on(x, ry + 3):
            c.P(x, ry + 3, "darkwood", 0)

    # Sacred central braided straw knot + crimson cinnabar tie over the fused heart (x=38..42, y=50..55)
    c.R(38, 51, 5, 4, "straw", 4)
    c.R(38, 51, 3, 2, "straw", 5)
    c.HL(38, 54, 5, "straw", 2)
    c.R(39, 52, 3, 2, "red", 3)
    c.P(39, 52, "red", 4)

    # Chunky 3-4px sacred paper shide & sealed talisman tags hanging along the staggered twin rope
    draw_shide_streamer(c, 24, 55, bright=True, seal=False)
    draw_shide_streamer(c, 32, 56, bright=True, seal=False)
    draw_shide_streamer(c, 39, 55, bright=True, seal=True)
    draw_shide_streamer(c, 52, 53, bright=False, seal=False)

    # 7. Swaying 2-3px hanging moss lianas dripping asymmetrically from outer emerald boughs
    draw_curved_vine(c, [(8, 35), (9, 46), (8, 56)], width=2, mat_l="moss", mat_r="green", lit_t=5, tuft_at=(8, 45))
    draw_curved_vine(c, [(15, 38), (16, 45), (15, 51)], width=2, mat_l="foliage", mat_r="green", lit_t=4)
    draw_curved_vine(c, [(65, 37), (66, 46), (65, 54)], width=3, mat_l="moss", mat_r="green", lit_t=4, tuft_at=(65, 45))
    draw_curved_vine(c, [(72, 34), (71, 43), (72, 50)], width=2, mat_l="foliage", mat_r="midori", lit_t=3)

    # 8. Vast Multi-Layered Emerald Canopy (10 distinct overlapping 3D Keyaki leaf-tuft lobes across 3 tiers!)
    # Tier 1: Wide spreading lower emerald bough lobes (scalloped bottom, x=3..77, y=24..40)
    sculpt_tuft_lobe(c, 14, 31, 11, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=201)
    sculpt_tuft_lobe(c, 66, 32, 11, 7, main_mat="green", sec_mat="midori", accent_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=202)
    sculpt_tuft_lobe(c, 30, 34, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=203)
    sculpt_tuft_lobe(c, 50, 35, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=204)

    # Tier 2: Broad mid-canopy emerald shelves stepped inward with deep overhang shadow creases
    sculpt_tuft_lobe(c, 19, 21, 13, 8, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=205)
    sculpt_tuft_lobe(c, 60, 22, 13, 8, main_mat="green", sec_mat="foliage", accent_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=206)
    sculpt_tuft_lobe(c, 40, 23, 14, 8, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=207)

    # Tier 3: Towering sunlit emerald elder crown dome (top-left, top-right, and apex lobes)
    sculpt_tuft_lobe(c, 27, 13, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=208)
    sculpt_tuft_lobe(c, 52, 14, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=209)
    sculpt_tuft_lobe(c, 39, 8, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=210)

    # Extra chunky sunlit emerald & golden-moss leaf fans along the upper-left crown crest
    stamp_pad(c, 20, 9, 5, 2, "foliage", 6)
    stamp_pad(c, 33, 4, 6, 2, "foliage", 6)
    stamp_pad(c, 35, 6, 5, 2, "green", 5)
    stamp_pad(c, 13, 17, 5, 2, "foliage", 6)
    stamp_pad(c, 22, 18, 5, 3, "green", 4)

    cleanup_confetti_and_selout(c)

    # 9. Grounded 2px opaque foot_shadow under each staggered 3/4 root base (leaving central arch gap open!)
    c.foot_shadow(8, 73, 7, h=2, mat="ink", t=0)
    c.foot_shadow(13, 76, 25, h=2, mat="ink", t=0)
    c.foot_shadow(44, 72, 24, h=2, mat="ink", t=0)
    c.foot_shadow(66, 70, 7, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "wf-w03-elder-twin-fused": build_elder_twin_fused,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
