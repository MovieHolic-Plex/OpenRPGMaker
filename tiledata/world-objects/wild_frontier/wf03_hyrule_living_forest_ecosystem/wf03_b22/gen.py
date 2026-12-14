#!/usr/bin/env python3
"""wf03_b22 generator: Hollow Log Tunnel, Uprooted Rootball, Nurse Log & Giant Ring Stump (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "wf-w03-log-crawl-tunnel",
    "wf-w03-log-uprooted-rootball",
    "wf-w03-log-shroom-nurse",
    "wf-w03-stump-giant-ring",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, moss, or stone cluster (zero 1px confetti)."""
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
    """Sculpt a curved 2-6px 3D root, branch, or buttress with 45-deg top-left lighting."""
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
                c.P(px, py, mat_lit if frac <= 0.32 else mat_mid if frac <= 0.68 else mat_shd,
                    lit_t if frac <= 0.32 else mid_t if frac <= 0.68 else shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *,
    main_mat: str = "moss", sec_mat: str = "foliage", top_t: int = 5, mid_t: int = 3, shd_t: int = 1, seed: int = 1,
) -> None:
    """Sculpt a Keyaki-style stepped 3D moss/foliage lobe with 3-5px outer tufts & top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        if span >= 1:
            band = (row + ry) // 2
            for x in range(cx - span + (h32(band, 1, seed) % 3) - 1, cx + span + (h32(band, 2, seed) % 3)):
                mask.add((x, cy + row))
    n_tabs = max(5, rx + ry)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.08
        tx, ty = int(round(cx + math.cos(ang) * (rx - 0.4))), int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 2 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))
    for (x, y) in mask:
        for ox, oy in ((0, 1), (1, 1), (0, 2)):
            if (x + ox, y + oy) not in mask and c.on(x + ox, y + oy):
                g = c.get(x + ox, y + oy)
                if g and g[0] != "ink":
                    c.P(x + ox, y + oy, g[0], min(g[1], 1))
    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx, ny = (x - cx) / max(1.0, float(rx)), (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        lit = -0.55 * nx - 0.80 * ny + ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat, rmax = (sec_mat, n_sec - 1) if use_sec else (main_mat, n_main - 1)
        t = shd_t if (ny > 0.50 or lit < -0.42) else max(shd_t, mid_t - 1) if lit < -0.05 else mid_t if lit < 0.35 else max(mid_t, top_t - 1)
        c.P(x, y, mat, max(0, min(rmax, t)))
    for ox, oy, fw, fh, ft in ((-rx // 2, -ry // 2, 3, 2, top_t), (0, -ry + 1, 3, 2, top_t), (-1, 0, 3, 2, mid_t + 1)):
        tone = max(1, min(n_main - 1, ft))
        for dy in range(fh):
            for dx in range(fw):
                if (cx + ox + dx, cy + oy + dy) in mask:
                    c.P(cx + ox + dx, cy + oy + dy, main_mat, tone)


def draw_fern_frond(c: MaterialCanvas, x0: int, y0: int, dx_end: int, dy_end: int, *, mat: str = "green") -> None:
    """Paint a chunky 2-3px arching 3/4 fern frond with stepped side pinnae."""
    steps = max(abs(dx_end), abs(dy_end), 3)
    for k in range(steps + 1):
        u = k / steps
        px = int(round(x0 + dx_end * u))
        py = int(round(y0 + dy_end * (u * u * 0.65 + u * 0.35)))
        t_top = 5 if u < 0.45 else 4 if u < 0.8 else 3
        c.P(px, py, mat, t_top)
        c.P(px + (1 if dx_end >= 0 else -1), py, mat, max(2, t_top - 1))
        c.P(px, py + 1, "foliage", 1 if u > 0.3 else 2)
        if k in (2, 4, 6) and k < steps:
            stamp_pad(c, px + (-1 if (k // 2) % 2 == 0 else 1) - 1, py, 2, 2, mat, max(3, t_top))


def sculpt_fallen_trunk(
    c: MaterialCanvas, x0: float, y0: float, rx0: float, ry0: float,
    x1: float, y1: float, rx1: float, ry1: float, *, seed: int = 7,
) -> None:
    """Sweep a 3/4 fallen giant tree cylinder from rear (x1,y1) to front (x0,y0) with 38% sunlit dorsal plane."""
    steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 8)
    for k in range(steps + 1):
        u = 1.0 - (k / steps)
        cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        rx, ry = rx0 + (rx1 - rx0) * u, ry0 + (ry1 - ry0) * u
        seg = int(u * 14)
        for dy in range(-int(ry) - 1, int(ry) + 2):
            ny = dy / max(1.0, ry)
            if abs(ny) > 1.0:
                continue
            half_w = rx * math.sqrt(max(0.0, 1.0 - ny * ny)) + (max(0.0, ny - 0.45) * 2.4)
            rib = ((h32(seg, int(ny * 4) + 6, seed) % 3) - 1) * 0.4
            for dx in range(-int(half_w - rib) - 1, int(half_w + rib) + 1):
                px, py = int(round(cx + dx)), int(round(cy + dy))
                nx = dx / max(1.0, rx)
                plate = h32(px // 5, (py + px // 3) // 2, seed) % 5
                fissure = ((py + px // 4) % 4 == 0) and (h32(px // 4, py // 2, seed + 9) % 3 != 0)
                if ny < -0.22:
                    mat = "cedar" if plate in (0, 1) else "wood"
                    t = min(6, (5 if (ny < -0.52 and nx < 0.35) else 4) + (1 if plate == 4 and ny < -0.4 else 0))
                    if fissure:
                        mat, t = "wood", 2
                elif ny < 0.36:
                    mat, t = ("cha" if plate == 0 else "wood"), (4 if ny < -0.05 else 3)
                    if fissure:
                        mat, t = "wood", (1 if ny > 0.1 else 2)
                else:
                    mat, t = ("darkwood" if ny > 0.68 else "wood"), (1 if ny > 0.62 else 2)
                c.P(px, py, mat, t)


def grounded_shadow(c: MaterialCanvas, x0: int, x1: int, min_y: int) -> None:
    """Drop a continuous 2px opaque grounded contact shadow directly beneath the resting underside."""
    for x in range(max(0, x0), min(c.w, x1)):
        bot = -1
        for y in range(c.h - 1, min_y - 1, -1):
            g = c.get(x, y)
            if g is not None and g[0] != "ink":
                bot = y
                break
        if bot >= min_y:
            for dy in (1, 2):
                if bot + dy < c.h and not c.on(x, bot + dy):
                    c.P(x, bot + dy, "ink", 0)


def cleanup_and_selout(c: MaterialCanvas) -> None:
    """Eliminate 1px orphan confetti and apply Derek Yu v3.1 selective outlining."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [snap[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    soft = {"foliage", "green", "moss", "lawn", "yellow", "orange", "cream", "kinari", "pink"}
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
            if mat in soft:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 1))
                elif up_e:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(1, min(tone, 3)))


def build_log_crawl_tunnel(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-log-crawl-tunnel (64x48): Huge 3/4 hollow fallen tree trunk framing a dark mossy fern-draped tunnel."""
    c = MaterialCanvas(64, 48, ramps)
    thick_limb(c, [(49, 13, 4), (56, 11, 3), (60, 11, 2)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(50, 25, 4), (58, 24, 3), (61, 25, 2)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    c.ell(53, 19, 6, 8, lambda x, y, dx, dy, d: ("darkwood", 0 if dx < 0.2 else 1))

    sculpt_fallen_trunk(c, 21, 29, 15.0, 12.5, 52, 20, 11.0, 9.5, seed=22)
    thick_limb(c, [(33, 35, 5), (39, 39, 4), (45, 40, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(9, 36, 5), (5, 40, 4), (3, 42, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Oblique 3/4 front-left bark & cut sapwood collar (chunky 3-4px wall thickness)
    for y in range(16, 43):
        for x in range(5, 37):
            dx, dy = (x - 20.5) / 14.5, (y - 29.5) / 11.8
            d = dx * dx + dy * dy + 0.14 * dx * dy
            if 0.56 < d <= 1.02:
                lit = -0.6 * dx - 0.75 * dy
                c.P(x, y, "wood" if d > 0.80 else "cedar",
                    (5 if lit > 0.25 else 3 if lit > -0.2 else 1) if d > 0.80 else (6 if lit > 0.3 else 4 if lit > -0.25 else 2))

    # Staggered 3/4 hollow tunnel bore: upper-left soffit, lit inner right wall & mossy crawl floor
    for y in range(20, 42):
        for x in range(9, 32):
            dx, dy = (x - 20.5) / 10.6, (y - 30.2) / 8.8
            if dx * dx + dy * dy + 0.16 * dx * dy > 1.0:
                continue
            cd = ((x - 22.2) / 6.8) ** 2 + ((y - 28.0) / 5.4) ** 2
            if dy > 0.48:
                mat, tone = tex_cluster(x, y, "soil", 3 if dx > -0.2 else 2, s=41, scale=3)
                if (x + y) % 5 in (0, 1) and dy > 0.62:
                    mat, tone = "moss", 3 if dx > 0 else 2
                c.P(x, y, mat, max(1, tone))
            elif cd <= 1.0:
                c.P(x, y, "ink" if cd < 0.52 else "darkwood", 0 if cd < 0.75 else 1)
            elif dx > 0.22 and dy > -0.35:
                c.P(x, y, "wood" if dx > 0.58 else "darkwood", 3 if dy > 0.05 else 2)
            else:
                c.P(x, y, "darkwood", 0 if dy < -0.3 else 1)

    for lx, ly, rx, ry, m1, m2, sd in (
        (48, 12, 6, 4, "moss", "foliage", 11), (40, 13, 7, 4, "foliage", "moss", 12),
        (31, 15, 8, 5, "moss", "foliage", 13), (22, 17, 8, 4, "moss", "green", 14),
        (13, 20, 6, 4, "foliage", "moss", 15), (36, 20, 6, 3, "moss", "foliage", 16),
    ):
        sculpt_tuft_lobe(c, lx, ly, rx, ry, main_mat=m1, sec_mat=m2, top_t=5, mid_t=3, shd_t=1, seed=sd)
    for fx, fy, fdx, fdy, fm in (
        (14, 20, -4, 7, "green"), (18, 19, -2, 6, "foliage"), (24, 19, 3, 6, "green"),
        (28, 20, 5, 7, "foliage"), (39, 36, -4, 5, "green"), (42, 36, 5, 5, "foliage"),
    ):
        draw_fern_frond(c, fx, fy, fdx, fdy, mat=fm)

    stamp_pad(c, 13, 39, 6, 3, "moss", 3)
    stamp_pad(c, 19, 40, 5, 3, "soil", 3)
    cleanup_and_selout(c)
    grounded_shadow(c, 4, 60, 27)
    return c


def build_log_uprooted_rootball(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-log-uprooted-rootball (64x48): Toppled 3/4 oak trunk with tall vertical earth-and-root disk."""
    c = MaterialCanvas(64, 48, ramps)
    c.ell(17, 40, 13, 4, lambda x, y, dx, dy, d: tex_cluster(x, y, "soil", 1 if dy < 0 else 2, s=51, scale=3))

    for rpts in ([(13, 14, 4), (7, 10, 3), (3, 9, 2)], [(11, 24, 4), (5, 23, 3), (2, 25, 2)], [(12, 33, 4), (6, 37, 3), (3, 39, 2)]):
        thick_limb(c, rpts, "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    # Tall 3/4 tilted earth-and-root disk: 5px sunlit left/top slab thickness + dark torn-soil front-right disk face
    for cx_off, base_mat, sh_shift in ((-5, "earth", 1), (-2, "earth", 0), (1, "soil", -1)):
        dcx, dcy, drx, dry = 18 + cx_off, 24, 8.8, 16.8
        for y in range(6, 42):
            for x in range(5, 30):
                nx, ny = (x - dcx) / drx, (y - dcy) / dry
                if nx * nx + ny * ny <= 1.0 + 0.12 * math.sin(ny * 5.2) + 0.08 * math.cos(nx * 4.0):
                    clod = (h32(x // 3, y // 3, 63 + cx_off) % 3) - 1
                    lit = -0.55 * nx - 0.65 * ny
                    t = (4 if lit > 0.2 else 3 if lit > -0.2 else 2 if lit > -0.55 else 1) + sh_shift + (1 if clod > 0 else 0)
                    c.P(x, y, base_mat, max(1, min(5, t)))

    for sx, sy, st in ((13, 19, 4), (19, 34, 3), (12, 33, 4), (21, 16, 3)):
        stamp_pad(c, sx, sy, 3, 2, "stone", st)

    # Gnarled 3D root web gripping the torn soil face before trunk emergence
    for rpts, hl in (
        ([(22, 25, 5), (18, 15, 4), (15, 7, 3)], False), ([(21, 25, 4), (13, 18, 3), (8, 15, 2)], True),
        ([(21, 27, 4), (12, 28, 3), (7, 30, 2)], True), ([(22, 28, 5), (17, 36, 4), (15, 42, 3)], False),
        ([(24, 28, 4), (26, 36, 3), (28, 42, 2)], False), ([(23, 23, 4), (25, 14, 3), (24, 9, 2)], False),
    ):
        thick_limb(c, rpts, "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=hl)

    for mx, my, rx, ry, m1, m2, sd in ((15, 7, 5, 3, "moss", "foliage", 21), (22, 10, 4, 3, "foliage", "moss", 22), (9, 15, 4, 3, "moss", "green", 23)):
        sculpt_tuft_lobe(c, mx, my, rx, ry, main_mat=m1, sec_mat=m2, top_t=5, mid_t=3, shd_t=1, seed=sd)

    # Toppled 3/4 giant oak trunk emerging from collar (25, 27) down-right to shattered tip (55, 32)
    sculpt_fallen_trunk(c, 55, 32, 6.2, 6.2, 25, 27, 7.8, 7.8, seed=37)
    thick_limb(c, [(21, 22, 5), (27, 23, 4), (33, 24, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(22, 30, 5), (29, 33, 4), (36, 35, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    # Upward broken 3/4 bough snag + right shattered pale heartwood splinters
    thick_limb(c, [(40, 25, 5), (42, 20, 4), (43, 17, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    stamp_pad(c, 41, 16, 4, 2, "cream", 4)
    thick_limb(c, [(53, 28, 4), (58, 28, 3), (61, 29, 2)], "cream", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(53, 32, 4), (59, 33, 3), (61, 34, 2)], "cedar", "cedar", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(52, 36, 3), (57, 37, 2)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    for mx, my, rx, ry, sd in ((30, 21, 5, 3, 31), (37, 23, 4, 3, 32), (48, 25, 5, 3, 33), (44, 38, 4, 2, 34)):
        sculpt_tuft_lobe(c, mx, my, rx, ry, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=sd)
    draw_fern_frond(c, 29, 21, -3, -5, mat="green")
    draw_fern_frond(c, 49, 25, 3, -4, mat="green")

    cleanup_and_selout(c)
    grounded_shadow(c, 5, 60, 32)
    return c


def build_log_shroom_nurse(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-log-shroom-nurse (48x32): Moss-blanketed 3/4 nurse log sprouting amber chanterelles & pale brackets."""
    c = MaterialCanvas(48, 32, ramps)
    sculpt_fallen_trunk(c, 9, 21, 5.5, 6.2, 41, 18, 4.5, 5.2, seed=71)
    c.ell(8.5, 21.0, 4.5, 5.6, lambda x, y, dx, dy, d: ("wood", 4 if dx + dy < 0 else 2) if d > 0.62 else ("cedar", 5 if dx < 0 else 3))
    c.ell(9.0, 21.5, 2.2, 2.8, lambda x, y, dx, dy, d: ("darkwood", 0 if d < 0.55 else 1))

    for mx, my, rx, ry, m1, m2, sd in (
        (38, 14, 5, 3, "moss", "foliage", 81), (31, 14, 6, 4, "foliage", "moss", 82),
        (23, 15, 7, 4, "moss", "lawn", 83), (15, 16, 6, 4, "moss", "foliage", 84), (27, 17, 5, 3, "moss", "foliage", 85),
    ):
        sculpt_tuft_lobe(c, mx, my, rx, ry, main_mat=m1, sec_mat=m2, top_t=5, mid_t=3, shd_t=1, seed=sd)

    # Stepped 3/4 pale bracket mushrooms (conks) jutting from the front bark wall
    for bx, by, bw in ((16, 21, 6), (21, 23, 7), (30, 19, 7), (35, 21, 6)):
        c.HL(bx + 1, by + 2, bw - 1, "darkwood", 1)
        c.HL(bx, by + 1, bw, "kinari", 2)
        c.HL(bx + 1, by + 1, max(2, bw - 3), "cream", 4)
        c.HL(bx, by, bw - 1, "cream", 6)
        c.HL(bx + 1, by - 1, max(2, bw - 3), "kinari", 4)

    # Amber chanterelles (2-3px fluted golden stalks + wavy 3/4 concave trumpet top planes)
    for cx, cap_y, base_y, rx, ry, sw in ((24, 8, 13, 3, 2, 2), (19, 6, 14, 5, 3, 3), (14, 9, 15, 4, 2, 2), (35, 7, 13, 4, 2, 3), (39, 10, 14, 3, 2, 2)):
        for y in range(cap_y + 1, base_y + 1):
            w = sw + (2 if y <= cap_y + 2 else 0)
            xl = cx - w // 2
            for dx in range(w):
                c.P(xl + dx, y, "yellow" if dx == 0 or (dx == 1 and w >= 3) else "orange",
                    (5 if y > cap_y + 1 else 4) if dx == 0 else (4 if y > cap_y + 2 else 3) if dx < w - 1 else 2)
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                nd = (dx / max(1.0, float(rx))) ** 2 + (dy / max(1.0, float(ry))) ** 2
                if nd <= 1.05 + 0.12 * ((dx + dy) % 2):
                    if nd < 0.36:
                        c.P(cx + dx, cap_y + dy, "orange", 3 if dx < 0 else 2)
                    elif dy >= 0 and dx <= 1:
                        c.P(cx + dx, cap_y + dy, "yellow", 5)
                    else:
                        c.P(cx + dx, cap_y + dy, "yellow" if dx < 0 else "orange", 4 if (dx < 0 or dy < 0) else 3)

    stamp_pad(c, 11, 26, 5, 3, "moss", 3)
    stamp_pad(c, 28, 24, 5, 3, "foliage", 3)
    cleanup_and_selout(c)
    grounded_shadow(c, 4, 45, 21)
    return c


def build_stump_giant_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-stump-giant-ring (48x32): Broad 3/4 ancient cut stump with concentric wood-ring top plane, buttresses & clover."""
    c = MaterialCanvas(48, 32, ramps)
    thick_limb(c, [(12, 16, 4), (7, 19, 4), (4, 21, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 16, 4), (41, 19, 4), (44, 21, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    for y in range(10, 28):
        rx = 15.0 + max(0.0, (y - 14) * 0.38)
        for dx in range(-int(rx), int(rx) + 1):
            x, nx = 24 + dx, dx / rx
            if y > 24 + int(round(3.6 * math.sqrt(max(0.0, 1.0 - nx * nx)))):
                continue
            plate = h32(x // 3, y // 4, 91) % 4
            if (abs(dx + 4) <= 2 or abs(dx - 5) <= 2) and y >= 17:
                c.P(x, y, "darkwood", 1 if nx > 0 else 2)
            elif nx < -0.35:
                c.P(x, y, "cedar" if plate == 0 else "wood", 5 if plate < 2 else 4)
            elif nx < 0.28:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            else:
                c.P(x, y, "wood" if nx < 0.7 else "darkwood", 2 if nx < 0.75 else 1)

    for bpts, lm, lt, mt in (
        ([(12, 14, 5), (9, 21, 5), (6, 26, 4)], "cedar", 5, 4), ([(19, 15, 5), (17, 22, 5), (15, 27, 4)], "cedar", 5, 3),
        ([(29, 15, 5), (31, 22, 5), (33, 27, 4)], "wood", 4, 3), ([(36, 14, 5), (39, 21, 4), (42, 26, 3)], "wood", 3, 2),
    ):
        thick_limb(c, bpts, lm, "wood", "darkwood", lit_t=lt, mid_t=mt, shd_t=1)

    # Broad 3/4 cut top plane (~44% height) with organic buttress-lobed contour & concentric stepped wood rings
    for y in range(3, 18):
        for x in range(8, 41):
            dx, dy = (x - 24.0) / 15.2, (y - 10.0) / 6.0
            ang = math.atan2(dy, dx)
            d = math.sqrt(dx * dx + dy * dy) / (1.0 + 0.06 * math.cos(ang * 5.0 - 0.4))
            if 0.36 < dx < 0.60 and dy > 0.48 and abs(dx - 0.48) < (dy - 0.40) * 0.34:
                if y <= 16:
                    c.P(x, y, "darkwood", 1)
                continue
            if d > 1.0:
                continue
            if d > 0.85:
                c.P(x, y, "cedar" if (dy > 0.2 and dx < 0.2) else "wood", 5 if (dx + dy < 0 or (dy > 0.3 and dx < 0)) else 3 if dx < 0.4 else 2)
                if dy > 0.55 and y + 1 < 22:
                    c.P(x, y + 1, "darkwood", 1)
                continue
            rd = math.hypot((x - 23.4) / 12.6, (y - 9.8) / 5.0)
            crack = dx > 0.10 and dy > 0.10 and abs(dy - dx * 0.95) < 0.11
            if crack:
                c.P(x, y, "wood", 2)
            elif rd < 0.18:
                c.P(x, y, "wood", 2 if rd < 0.09 else 3)
            elif 0.34 <= rd <= 0.47 or 0.64 <= rd <= 0.76:
                c.P(x, y, "cedar" if (dx + dy < 0.15) else "wood", 3 if (dx + dy < 0.15) else 4)
            elif rd > 0.86 and dy > 0.15 and dx < 0.45:
                c.P(x, y, "cream", 5)
            else:
                lit_top = dx + dy < -0.15
                c.P(x, y, "cream" if lit_top else "cedar", 4 if lit_top else (6 if dx + dy < 0.35 else 5))

    sculpt_tuft_lobe(c, 11, 9, 4, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=95)
    sculpt_tuft_lobe(c, 24, 24, 4, 3, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=96)
    for cx, cy, sd in ((12, 25, 1), (37, 24, 2)):
        for i, (ox, oy, t) in enumerate(((-3, 0, 4), (1, 0, 3), (-1, -2, 5), (-5, 1, 3), (3, 1, 4))):
            stamp_pad(c, cx + ox, cy + oy, 2, 2, "green" if (i + sd) % 2 == 0 else "foliage", t)
        c.R(cx - 1, cy - 1, 2, 2, "cream", 6)
        c.P(cx, cy, "pink", 4)

    cleanup_and_selout(c)
    grounded_shadow(c, 4, 45, 21)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "wf-w03-log-crawl-tunnel": build_log_crawl_tunnel,
        "wf-w03-log-uprooted-rootball": build_log_uprooted_rootball,
        "wf-w03-log-shroom-nurse": build_log_shroom_nurse,
        "wf-w03-stump-giant-ring": build_stump_giant_ring,
    }
    for slug in TARGETS:
        out_path = OUT_DIR / f"{slug}.png"
        builders[slug](ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
