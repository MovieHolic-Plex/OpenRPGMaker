#!/usr/bin/env python3
"""mu05_b05 generator — Murim Wuxia Living Forest Ecosystem (5 sprites, OPRN v5 + Derek Yu v3.1).

Targets:
  - mu-w05-bush-lotus-reeds (32x32, 2x2, formClass=A): 3/4 waterside reed blades w/ brown cattails & mist dew
  - mu-w05-bush-thorny-bramble (48x32, 3x2, formClass=A): 3/4 tangled darkwood bramble arch w/ jade leaves & red berries
  - mu-w05-bush-orchid-rock (32x32, 2x2, formClass=A): 3/4 arching wild orchid blades w/ cream blossoms hugging grey rock
  - mu-w05-rock-taihu-moss (48x48, 3x3, formClass=B): 3/4 perforated pale-slate Taihu boulder w/ hollow window & moss cap
  - mu-w05-rock-meditation-slab (48x32, 3x2, formClass=B): Flat-topped 3/4 blue-grey granite meditation slab w/ moss & petals
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "mu-w05-bush-lotus-reeds",
    "mu-w05-bush-thorny-bramble",
    "mu-w05-bush-orchid-rock",
    "mu-w05-rock-taihu-moss",
    "mu-w05-rock-meditation-slab",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, moss, or stone cluster (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1, bright: bool = True) -> None:
    """Sculpt a stepped multi-tone 3/4 emerald moss cushion with top-left catchlight & overhang crease."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == 0 and w >= 5) else (1 if dy == h - 1 and w >= 6 else 0)
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + dy
            fx = dx / max(1, rw - 1)
            if dy == h - 1 and fx > 0.30:
                c.P(px, py, "foliage", 1)
            elif dy == 0 and fx < 0.58 and bright:
                c.P(px, py, "moss", 5 if fx < 0.32 else 4)
            elif fx > 0.78 and dy >= 1:
                c.P(px, py, "foliage", 2)
            else:
                mat = "moss" if ((px // 3 + py // 2 + seed) % 3 != 0) else "foliage"
                base = 4 if (mat == "moss" and fx < 0.55) else 3
                _, t = tex_cluster(px, py, mat, base, s=seed, scale=3, amt=0.28)
                c.P(px, py, mat, t)


def rock_lobe_34(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    top_mat: str = "stone",
    front_mat: str = "kawara",
    top_t: int = 5,
    front_t: int = 3,
    seed: int = 7,
) -> None:
    """Sculpt a 3/4 faceted Jianghu boulder lobe with clear horizontal top plane, 1px bevel, and striated cliff face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (90, 90, 100)]})
    tmp.poly(top_pts, lambda x, y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_top[x] = min(y, col_top.get(x, y))
                col_bot[x] = max(y, col_bot.get(x, y))

    # Vertical 3/4 cliff front plane
    fn_max = c.ramp_len(front_mat) - 1
    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        rag = ((x // 4 + seed) % 3) - 1
        fh = max(2, front_h + rag - (1 if nx > 0.80 else 0))
        base_ft = front_t + (1 if nx < 0.30 else 0 if nx < 0.68 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            if dy == 1:
                t = max(1, base_ft - 1)  # 1px overhang lip shadow beneath bevel
            elif dy == fh:
                t = max(0, base_ft - 2)
            else:
                _, ct = tex_cluster(x, py, front_mat, base_ft, s=seed + 23, scale=3, amt=0.34)
                t = ct
            c.P(x, py, front_mat, max(0, min(fn_max, t)))

    # Horizontal 3/4 top terrace plane
    tn_max = c.ramp_len(top_mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.84:
            t = min(tn_max, top_t + 1)  # crisp 1px sunlit front bevel
        elif y == col_top[x] and nx > 0.42:
            t = max(2, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, top_mat, top_t, s=seed + 11, scale=3, amt=0.32)
            t = ct - (1 if nx > 0.74 else 0)
        c.P(x, y, top_mat, max(2, min(tn_max, t)))


def grounded_shadow(c: MaterialCanvas, spans: list[tuple[int, int, int]]) -> None:
    """Paint an organic 2-tone 2px grounded contact shadow (avoids large uniform flat bars)."""
    for x0, y0, w in spans:
        for dy in range(2):
            ins = 1 if (dy == 1 and w >= 5) else 0
            for dx in range(ins, max(ins, w - ins)):
                px, py = x0 + dx, y0 + dy
                if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                    edge = dx < ins + 2 or dx >= w - ins - 2 or dy == 1
                    mat, tone = ("pavement", 0) if (edge and (dx // 3 + dy) % 2 == 0) else ("ink", 1 if edge else 0)
                    c.P(px, py, mat, tone)


def cleanup_and_selout(c: MaterialCanvas, *, keep_mats: set[str] | None = None) -> None:
    """Merge isolated 1px orphan confetti, then apply Derek Yu v3.1 45-deg directional sel-out."""
    protected = {"ink", "red", "pink", "orange", "cream"} | (keep_mats or set())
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
            if cell is None or cell[0] in ("ink", "pavement"):
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in ("cream", "pink", "red") and up_e:
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e and y > c.h * 0.45):
                    c.P(x, y, mat, min(tone, 1))
                elif up_e and x < c.w * 0.68:
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


def draw_curved_blade(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    xm: float,
    ym: float,
    x1: float,
    y1: float,
    *,
    mat_lit: str = "green",
    mat_shd: str = "foliage",
    t_hi: int = 5,
    t_mid: int = 3,
    t_low: int = 1,
    thick: int = 3,
) -> None:
    """Paint a chunky 2-3px arching reed or orchid sword-blade with sunlit upper rib and shaded underside."""
    steps = max(8, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for k in range(steps + 1):
        u = k / steps
        inv = 1.0 - u
        px = int(round(inv * inv * x0 + 2 * inv * u * xm + u * u * x1))
        py = int(round(inv * inv * y0 + 2 * inv * u * ym + u * u * y1))
        w_cur = 2 if u > 0.78 else thick
        t_top = t_hi if (0.15 <= u <= 0.68) else max(2, t_hi - 1)
        c.P(px, py, mat_lit, t_top)
        c.P(px + (1 if x1 >= x0 else -1), py, mat_lit if u < 0.5 else mat_shd, t_mid)
        if w_cur >= 3:
            c.P(px, py + 1, mat_shd, t_low)


def build_lotus_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-bush-lotus-reeds (32x32): 3/4 waterside reed blades with brown cattail spikes and pale mist dew."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp waterside mud & mossy slate hummock at base (y=21..28, clear 3/4 top mound)
    rock_lobe_34(
        c,
        [(6, 22), (17, 21), (25, 22), (27, 25), (19, 26), (5, 25)],
        3,
        top_mat="soil",
        front_mat="wood",
        top_t=3,
        front_t=1,
        seed=11,
    )
    rock_lobe_34(
        c,
        [(19, 23), (26, 23), (28, 25), (22, 26), (18, 25)],
        3,
        top_mat="stone",
        front_mat="kawara",
        top_t=4,
        front_t=2,
        seed=19,
    )
    paint_moss_cushion(c, 6, 21, 13, 5, seed=5, bright=True)
    paint_moss_cushion(c, 16, 23, 8, 4, seed=9, bright=False)
    # Dark damp root pocket behind front blades
    c.R(10, 17, 12, 6, "foliage", 0)

    # 2. Rear shaded waterside reed blades fanning wide across both left & right quadrants
    rear_blades = [
        (13, 23, 8, 12, 3, 7, "teal", "foliage", 4, 2, 1),
        (18, 23, 23, 12, 29, 8, "foliage", "foliage", 4, 2, 0),
        (15, 22, 13, 11, 10, 3, "green", "foliage", 4, 3, 1),
        (17, 22, 20, 12, 24, 4, "teal", "foliage", 4, 2, 1),
    ]
    for x0, y0, xm, ym, x1, y1, ml, ms, th, tm, tl in rear_blades:
        draw_curved_blade(c, x0, y0, xm, ym, x1, y1, mat_lit=ml, mat_shd=ms, t_hi=th, t_mid=tm, t_low=tl, thick=3)

    # 3. Three plump 3/4 cylindrical brown cattail spikes (부들) on sturdy jointed stems
    cattails = [
        # (stem_x, stem_y0, stem_y1, head_y0, head_h, lean_dx)
        (11, 5, 22, 6, 7, -1),
        (16, 2, 23, 3, 8, 0),
        (22, 6, 23, 7, 7, 1),
    ]
    for sx, sy0, sy1, hy0, hh, ldx in cattails:
        # Pale spikelet tip above cigar head (2px wide so zero 1px noise)
        c.R(sx + ldx, sy0, 2, 2, "straw", 4)
        c.P(sx + ldx, sy0, "cream", 5)
        # Stem below head
        for py in range(hy0 + hh, sy1):
            c.P(sx, py, "green", 4)
            c.P(sx + 1, py, "foliage", 2)
        # Plump velvety brown cattail cylinder (3-4px wide, top-left lit cha/soil, darkwood right edge)
        for dy in range(hh):
            py = hy0 + dy
            hx = sx + (ldx if dy < hh // 2 else 0) - 1
            hw = 3 if dy in (0, hh - 1) else 4
            for dx in range(hw):
                if dy == 0 and dx < 2:
                    c.P(hx + dx, py, "cha", 6)
                elif dx == 0:
                    c.P(hx + dx, py, "cha", 5)
                elif dx == 1:
                    c.P(hx + dx, py, "cha" if dy < hh - 1 else "soil", 3)
                elif dx == 2 and hw == 4:
                    c.P(hx + dx, py, "wood", 2)
                else:
                    c.P(hx + dx, py, "darkwood", 1)

    # 4. Foreground sunlit arching jade reed blades & broad waterside leaves
    front_blades = [
        (12, 24, 6, 17, 2, 15, "green", "foliage", 5, 3, 1),
        (14, 25, 9, 18, 4, 21, "foliage", "green", 6, 4, 2),
        (16, 25, 16, 16, 14, 11, "green", "foliage", 5, 4, 1),
        (18, 25, 23, 18, 28, 16, "foliage", "foliage", 5, 3, 1),
        (19, 25, 24, 20, 29, 22, "teal", "foliage", 4, 3, 1),
    ]
    for x0, y0, xm, ym, x1, y1, ml, ms, th, tm, tl in front_blades:
        draw_curved_blade(c, x0, y0, xm, ym, x1, y1, mat_lit=ml, mat_shd=ms, t_hi=th, t_mid=tm, t_low=tl, thick=3)

    # 5. Pale Jiangnan morning mist dew clusters (2x2 luminous glass/coolwhite droplets on reed arches)
    for dx, dy in ((6, 15), (14, 14), (24, 15), (9, 20)):
        c.R(dx, dy, 2, 2, "glass", 5)
        c.P(dx, dy, "coolwhite", 5)

    cleanup_and_selout(c, keep_mats={"glass", "coolwhite", "cha"})
    grounded_shadow(c, [(5, 28, 23)])
    return c


def thick_cane(c: MaterialCanvas, pts: list[tuple[int, int, int]], *, lit_t: int = 4, mid_t: int = 2, shd_t: int = 0) -> None:
    """Sculpt a gnarled 3-4px darkwood thorny bramble cane with 45-deg top-left wood catchlight."""
    for (x0, y0, w0), (x1, y1, w1) in zip(pts, pts[1:]):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
        horiz = abs(x1 - x0) >= abs(y1 - y0)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            for o in range(w):
                px = int(round(cx)) + (0 if horiz else o - w // 2)
                py = int(round(cy)) + (o - w // 2 if horiz else 0)
                if o == 0:
                    c.P(px, py, "wood", lit_t)
                elif o < w - 1:
                    c.P(px, py, "darkwood", mid_t + 1)
                else:
                    c.P(px, py, "darkwood", shd_t)


def bramble_leaf_tuft(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, top_t: int = 5, seed: int = 1) -> None:
    """Sculpt a serrated 3/4 jade bramble leaf cluster (stepped 2-4px tufts, zero smooth ovals)."""
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = max(2, int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85)))))
        jl = (h32(dy + ry, 1, seed) % 3) - 1
        jr = (h32(dy + ry, 2, seed) % 3) - 1
        x0, x1 = cx - span + jl, cx + span + jr
        for px in range(x0, x1 + 1):
            nx = (px - cx) / max(1.0, float(rx))
            bx, by = px // 3, (cy + dy) // 2
            lit = -0.55 * nx - 0.78 * ny + ((h32(bx, by, seed + 7) % 3) - 1) * 0.15
            mat = "green" if (h32(bx, by, seed + 19) % 3 == 0) else "foliage"
            rmax = c.ramp_len(mat) - 1
            if dy >= ry - 1 or lit < -0.42:
                t = 1 if nx < 0.2 else 0
            elif lit < -0.05:
                t = 2
            elif lit < 0.34:
                t = min(rmax, max(3, top_t - 1))
            else:
                t = min(rmax, top_t)
            c.P(px, cy + dy, mat, t)


def build_thorny_bramble(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-bush-thorny-bramble (48x32): 3/4 tangled darkwood bramble arch with jade leaves and red medicinal berries."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Deep shaded interior hollow under the arched bramble thicket (staggered Y-depth, arch gap visible)
    bramble_leaf_tuft(c, 15, 16, 8, 5, top_t=3, seed=11)
    bramble_leaf_tuft(c, 33, 16, 8, 5, top_t=3, seed=12)
    c.R(17, 17, 14, 9, "darkwood", 0)
    c.R(19, 19, 10, 8, "foliage", 0)

    # 2. Tangled overarching darkwood thorny canes spanning left-to-right (x=3..44, y=6..27)
    thick_cane(c, [(5, 26, 4), (9, 16, 4), (18, 9, 4), (29, 9, 4), (38, 15, 4), (43, 26, 4)], lit_t=5, mid_t=3, shd_t=0)
    thick_cane(c, [(11, 27, 3), (17, 18, 3), (26, 13, 3), (35, 19, 3), (39, 27, 3)], lit_t=4, mid_t=2, shd_t=0)
    thick_cane(c, [(3, 22, 3), (12, 13, 3), (23, 16, 3), (34, 11, 3), (45, 21, 3)], lit_t=5, mid_t=2, shd_t=1)

    # Crisp 2x2 hooked thorns protruding from exposed bramble canes
    for tx, ty, lit in ((6, 19, True), (15, 7, True), (24, 7, True), (32, 7, False), (41, 17, False), (22, 18, True), (28, 17, False)):
        c.R(tx, ty, 2, 2, "cedar" if lit else "wood", 5 if lit else 3)

    # 3. Layered 3/4 jade-emerald bramble foliage tufts crowning the tangled canes (leaving woody arch ribs exposed!)
    tufts = [
        (10, 15, 7, 5, 5, 21),
        (38, 16, 7, 5, 4, 22),
        (18, 10, 7, 5, 6, 23),
        (30, 10, 7, 5, 5, 24),
        (7, 23, 6, 4, 5, 25),
        (15, 23, 6, 4, 5, 26),
        (33, 23, 6, 4, 4, 27),
        (41, 23, 6, 4, 4, 28),
        (24, 13, 6, 4, 5, 29),
    ]
    for cx, cy, rx, ry, tt, sd in tufts:
        bramble_leaf_tuft(c, cx, cy, rx, ry, top_t=tt, seed=sd)

    # Sunlit moss highlights on upper-left crown pads
    stamp_pad(c, 14, 7, 5, 2, "moss", 5)
    stamp_pad(c, 7, 12, 4, 2, "green", 5)

    # 4. Glossy crimson Wuxia medicinal berry clusters (구기자/영과) nestled in dark leaf pockets
    berries = [
        (8, 15, False),
        (16, 10, False),
        (24, 11, False),
        (31, 11, True),
        (13, 22, False),
        (34, 21, True),
        (40, 17, True),
    ]
    for bx, by, shd in berries:
        c.R(bx - 1, by - 1, 5, 2, "foliage", 0)
        c.R(bx, by, 4, 3, "red", 2 if shd else 3)
        c.R(bx, by, 2, 2, "red", 4 if shd else 5)
        c.P(bx, by, "pink", 5)
        c.R(bx + 2, by + 1, 2, 2, "maple", 1)

    cleanup_and_selout(c)
    grounded_shadow(c, [(3, 27, 18), (28, 27, 17)])
    return c


def stamp_orchid_blossom(c: MaterialCanvas, cx: int, cy: int, *, bright: bool = True) -> None:
    """Paint a 5x4 graceful cream-and-pink Jianghu wild orchid blossom (chunky 2px petals, crimson lip)."""
    hi = 6 if bright else 5
    mid = 4 if bright else 3
    c.R(cx - 1, cy - 2, 2, 2, "cream", hi)       # top dorsal petal
    c.R(cx - 2, cy - 1, 2, 2, "cream", hi)       # left wing petal
    c.R(cx + 1, cy - 1, 2, 2, "kinari", mid)     # right wing petal
    c.R(cx - 1, cy + 1, 3, 2, "cream", mid)      # lower labellum apron
    c.R(cx - 1, cy, 2, 2, "pink", 4 if bright else 3)  # fragrant pink-crimson orchid heart
    c.P(cx, cy, "red", 3)


def build_orchid_rock(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-bush-orchid-rock (32x32): 3/4 arching graceful wild orchid blades with cream blossoms hugging a small grey rock."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Rear arching jade orchid blades rising behind the scholar rock
    rear_orchids = [
        (12, 22, 7, 11, 2, 6, "teal", "foliage", 4, 3, 1),
        (14, 21, 13, 9, 10, 3, "green", "foliage", 5, 3, 1),
        (16, 21, 20, 10, 26, 5, "foliage", "foliage", 4, 2, 1),
    ]
    for x0, y0, xm, ym, x1, y1, ml, ms, th, tm, tl in rear_orchids:
        draw_curved_blade(c, x0, y0, xm, ym, x1, y1, mat_lit=ml, mat_shd=ms, t_hi=th, t_mid=tm, t_low=tl, thick=3)

    # 2. Faceted 3/4 blue-grey scholar rock on center-right (x=12..29, y=13..27, clear 42% horizontal top plane!)
    rock_lobe_34(
        c,
        [(14, 13), (24, 12), (29, 15), (26, 19), (16, 19), (12, 16)],
        8,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=31,
    )
    rock_lobe_34(
        c,
        [(19, 19), (28, 18), (30, 21), (26, 23), (18, 22)],
        5,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=5,
        front_t=2,
        seed=43,
    )
    # Chiseled rock cleft & damp moss cushion hugging the rock's left crevice
    c.R(21, 19, 2, 7, "kawara", 1)
    paint_moss_cushion(c, 9, 18, 10, 6, seed=14, bright=True)
    paint_moss_cushion(c, 15, 13, 7, 3, seed=18, bright=True)

    # 3. Graceful foreground arching wild orchid sword-leaves hugging & draping over the rock shoulder
    front_orchids = [
        (11, 23, 5, 16, 2, 18, "green", "foliage", 5, 4, 1),
        (12, 24, 7, 20, 3, 25, "foliage", "foliage", 6, 4, 1),
        (14, 23, 18, 15, 24, 16, "green", "foliage", 5, 3, 1),
        (13, 24, 16, 21, 21, 26, "foliage", "teal", 5, 3, 1),
        (12, 22, 11, 14, 16, 8, "green", "foliage", 5, 4, 2),
    ]
    for x0, y0, xm, ym, x1, y1, ml, ms, th, tm, tl in front_orchids:
        draw_curved_blade(c, x0, y0, xm, ym, x1, y1, mat_lit=ml, mat_shd=ms, t_hi=th, t_mid=tm, t_low=tl, thick=3)

    # 4. Slender flower scape & 3 luminous cream-and-pink wild orchid blossoms (난초 꽃)
    c.line(13, 20, 18, 6, "moss", 4)
    c.line(14, 20, 19, 6, "foliage", 2)
    stamp_orchid_blossom(c, 18, 6, bright=True)
    stamp_orchid_blossom(c, 9, 10, bright=True)
    stamp_orchid_blossom(c, 24, 10, bright=False)

    cleanup_and_selout(c)
    grounded_shadow(c, [(4, 27, 25)])
    return c


def build_taihu_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-rock-taihu-moss (48x48): Sculpted 3/4 perforated pale-slate Taihu garden boulder with hollow window & moss cap."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Broad grounded 3/4 Taihu stone pedestal & lower flanking knees (occupies all 3 bottom tiles cleanly)
    rock_lobe_34(
        c,
        [(5, 29), (18, 28), (22, 33), (17, 37), (4, 35)],
        7,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=101,
    )
    rock_lobe_34(
        c,
        [(26, 28), (41, 27), (44, 32), (39, 36), (25, 35)],
        8,
        top_mat="kawara",
        front_mat="ibushi",
        top_t=5,
        front_t=2,
        seed=107,
    )
    rock_lobe_34(
        c,
        [(13, 33), (33, 32), (36, 37), (30, 40), (12, 39)],
        5,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=113,
    )

    # 2. Left & Right sculpted Taihu vertical piers framing the central hollow window (漏/透)
    # Right/rear pier inner 3/4 jamb wall thickness (visible inside hollow window!)
    c.poly([(25, 16), (30, 15), (30, 34), (25, 33)], lambda x, y: ("kawara", 1 if y < 22 else 2))
    rock_lobe_34(
        c,
        [(28, 13), (41, 12), (44, 17), (40, 22), (29, 20)],
        13,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=127,
    )
    # Left/front pier boulder with broad 3/4 shoulder terrace (x=4..20)
    rock_lobe_34(
        c,
        [(4, 14), (17, 13), (20, 18), (16, 22), (3, 19)],
        14,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=131,
    )

    # 3. Overhanging sculpted Taihu crown arch & upper horizontal terrace (x=8..39, y=3..16 — broad 3/4 top plane!)
    # Dark inner soffit ceiling under the crown bridge
    c.poly([(16, 13), (31, 12), (30, 17), (17, 18)], lambda x, y: ("kawara", 0 if y < 16 else 1))
    rock_lobe_34(
        c,
        [(9, 4), (25, 3), (38, 5), (40, 10), (31, 13), (17, 14), (7, 10)],
        6,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=4,
        seed=139,
    )

    # 4. Carve true perforated Taihu hollow aperture (중앙 투공 창) + secondary water-eroded dimple pocket
    for py in range(19, 31):
        ny = (py - 24.5) / 5.8
        for px in range(18, 28):
            nx = (px - 22.8) / 4.6
            if nx * nx + ny * ny <= 0.96:
                c.P(px, py, None)  # true see-through hollow garden-rock window!
    # Re-establish 2px lit 3/4 left inner jamb wall & sunlit lower window sill bevel inside the perforation
    for py in range(19, 30):
        if not c.on(19, py) and c.on(17, py):
            c.P(18, py, "stone", 4)
            c.P(19, py, "kawara", 3)
    c.HL(19, 30, 7, "stone", 5)     # sunlit horizontal bottom sill of the hollow window
    c.HL(19, 31, 8, "kawara", 2)    # sill overhang shadow

    # Secondary sculpted erosion pocket on upper-right flank (瘦/皱 texture, 3x4 recessed hollow)
    c.R(33, 21, 5, 5, "kawara", 1)
    c.R(34, 22, 3, 3, "ibushi", 0)
    c.HL(34, 26, 4, "stone", 5)

    # Eroded vertical stone fissures (2px wide, zero 1px noise)
    c.R(11, 21, 2, 9, "kawara", 1)
    c.VL(10, 21, 8, "stone", 5)
    c.R(36, 28, 2, 7, "ibushi", 1)

    # 5. Lush emerald Jiangnan moss cap blanketing the upper-left 3/4 terraces & base pockets
    paint_moss_cushion(c, 10, 3, 16, 6, seed=201, bright=True)
    paint_moss_cushion(c, 24, 4, 11, 5, seed=202, bright=True)
    paint_moss_cushion(c, 5, 13, 11, 5, seed=203, bright=True)
    paint_moss_cushion(c, 31, 13, 9, 4, seed=204, bright=False)
    paint_moss_cushion(c, 6, 29, 10, 4, seed=205, bright=True)
    paint_moss_cushion(c, 28, 33, 9, 4, seed=206, bright=False)

    # Hanging 2px jade moss vine tendril dripping into upper-left corner of hollow window
    c.R(20, 15, 2, 5, "foliage", 3)
    c.P(20, 15, "moss", 5)

    cleanup_and_selout(c)
    grounded_shadow(c, [(4, 42, 13), (12, 44, 24), (34, 41, 10)])
    return c


def build_meditation_slab(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-rock-meditation-slab (48x32): Flat-topped 3/4 blue-grey granite meditation boulder with mossy base & plum petals."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Rear-left companion boulder shoulder & broad flat-topped 3/4 granite meditation table (46% visible horizontal top!)
    rock_lobe_34(
        c,
        [(4, 8), (16, 6), (20, 10), (15, 14), (3, 12)],
        11,
        top_mat="kawara",
        front_mat="rooftile",
        top_t=5,
        front_t=3,
        seed=51,
    )

    # Main flat meditation platform slab: top plane y=7..18 (12px tall!), front cliff y=19..26 (8px tall!)
    top_poly = [(8, 8), (22, 6), (39, 7), (45, 11), (43, 16), (34, 18), (13, 18), (6, 14)]
    rock_lobe_34(
        c,
        top_poly,
        8,
        top_mat="stone",
        front_mat="kawara",
        top_t=5,
        front_t=3,
        seed=67,
    )

    # Smooth chiseled meditation seat polish on central horizontal table + subtle stone joint lines
    c.F(
        13,
        9,
        25,
        7,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone" if (wx // 4 + wy // 3) % 3 else "kawara", 5 if lx < 18 else 6, s=79, scale=4, amt=0.25),
    )
    c.HL(13, 17, 22, "stone", 6)     # unmistakable bright 1px sunlit front table bevel
    c.HL(35, 17, 8, "kawara", 6)
    c.HL(12, 18, 30, "rooftile", 1)  # sharp 1px overhang lip crease

    # Natural front-left low step stone for climbing onto the meditation slab (y=20..27)
    rock_lobe_34(
        c,
        [(5, 20), (16, 19), (19, 22), (15, 24), (4, 23)],
        4,
        top_mat="stone",
        front_mat="rooftile",
        top_t=5,
        front_t=2,
        seed=83,
    )

    # Vertical granite cliff clefts along front face (chunky 2px)
    c.R(24, 19, 2, 7, "rooftile", 1)
    c.VL(23, 19, 6, "stone", 4)
    c.R(36, 18, 2, 8, "rooftile", 0)

    # 2. Velvet emerald moss cushions framing back-left corner & damp base crevices
    paint_moss_cushion(c, 5, 7, 10, 5, seed=91, bright=True)
    paint_moss_cushion(c, 37, 8, 7, 4, seed=92, bright=False)
    paint_moss_cushion(c, 18, 24, 11, 4, seed=93, bright=True)
    paint_moss_cushion(c, 37, 23, 8, 4, seed=94, bright=False)

    # 3. Fallen crimson & pale-pink plum blossom petal clusters (홍매화 낙화) resting on the flat slab & mossy base
    petal_clusters = [
        (16, 11, "pink", 5, "red", 3),
        (28, 10, "red", 4, "pink", 5),
        (32, 13, "pink", 4, "cream", 6),
        (10, 21, "red", 4, "pink", 5),
        (29, 25, "pink", 5, "red", 3),
    ]
    for px, py, m1, t1, m2, t2 in petal_clusters:
        c.R(px, py, 3, 2, m1, t1)
        c.R(px + 2, py + 1, 2, 2, m2, t2)

    cleanup_and_selout(c)
    grounded_shadow(c, [(4, 27, 16), (18, 27, 26)])
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "mu-w05-bush-lotus-reeds": build_lotus_reeds,
        "mu-w05-bush-thorny-bramble": build_thorny_bramble,
        "mu-w05-bush-orchid-rock": build_orchid_rock,
        "mu-w05-rock-taihu-moss": build_taihu_moss,
        "mu-w05-rock-meditation-slab": build_meditation_slab,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
