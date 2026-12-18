#!/usr/bin/env python3
"""pi04_b02 generator: 8 palette-locked 3/4 tropical trees, bushes & ferns (PI04).

Items authored (pirate-isles.json):
  1. pi-w04-tree-plumeria-bloom     (48x64, 3x4) — cream-and-yellow plumeria flower tree
  2. pi-w04-tree-crimson-flamboyant (64x64, 4x4) — scarlet-orange umbrella canopy flamboyant tree
  3. pi-w04-tree-coastal-pandanus   (48x64, 3x4) — prop-rooted pandanus with spiraled rosettes & orange fruit
  4. pi-w04-tree-driftwood-snag     (48x64, 3x4) — salt-bleached twisted driftwood snag with macaw & rope
  5. pi-w04-bush-red-hibiscus       (32x32, 2x2) — glossy emerald island bush with crimson hibiscus blooms
  6. pi-w04-bush-bird-paradise      (48x32, 3x2) — split monstera leaves with orange-and-blue bird-of-paradise
  7. pi-w04-fern-giant-jungle       (32x32, 2x2) — radiating emerald jungle fern fronds & fiddleheads
  8. pi-w04-bush-lagoon-reeds       (32x32, 2x2) — tropical reed & taro-leaf clump beside damp lagoon stones
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "pi-w04-tree-plumeria-bloom",
    "pi-w04-tree-crimson-flamboyant",
    "pi-w04-tree-coastal-pandanus",
    "pi-w04-tree-driftwood-snag",
    "pi-w04-bush-red-hibiscus",
    "pi-w04-bush-bird-paradise",
    "pi-w04-fern-giant-jungle",
    "pi-w04-bush-lagoon-reeds",
)


# ── Shared Tropical Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky cluster (never 1px confetti)."""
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
    """Sculpt a curved 2-6px 3D root, trunk, or bough with 45-deg top-left lighting."""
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
    accent_mat: str | None = "lawn",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
    crease_mats: tuple[str, ...] = ("foliage", "green", "lawn", "moss", "midori", "red", "orange", "brick", "rooftile"),
) -> None:
    """Sculpt one distinct 3D tropical leaf or blossom lobe with serrated 2-5px tufts & top-left light."""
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
                if g and g[0] in crease_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.15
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
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, sec_mat),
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


def draw_hibiscus(c: MaterialCanvas, cx: int, cy: int, *, big: bool = True) -> None:
    """Sculpt a crimson 5-petal tropical hibiscus flower with pink highlight & yellow stamen."""
    if big:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                tone = 4 if (dx + dy < 0) else 3 if (dx + dy <= 1) else 2
                c.P(cx + dx, cy + dy, "red", tone)
        c.P(cx - 1, cy - 2, "pink", 4)
        c.P(cx - 2, cy - 1, "pink", 4)
        c.P(cx, cy - 1, "red", 5)
        c.P(cx, cy, "red", 1)
        c.P(cx + 1, cy - 1, "yellow", 5)
        c.P(cx, cy, "yellow", 4)
    else:
        c.R(cx - 1, cy - 1, 3, 3, "red", 3)
        c.P(cx - 1, cy - 1, "pink", 4)
        c.P(cx + 1, cy + 1, "red", 1)
        c.P(cx, cy, "yellow", 5)


def draw_plumeria_cluster(c: MaterialCanvas, cx: int, cy: int, *, big: bool = True) -> None:
    """Sculpt a cream-and-golden-yellow 5-petal tropical plumeria blossom cluster."""
    if big:
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (-1, 2), (2, 2)):
            c.R(cx + ox - 1, cy + oy - 1, 3, 2, "cream", 6 if ox + oy <= 0 else 4)
            c.P(cx + ox, cy + oy, "yellow", 5)
        c.R(cx - 1, cy - 1, 3, 3, "white", 6)
        c.R(cx, cy, 2, 2, "orange", 4)
        c.P(cx, cy, "yellow", 5)
    else:
        c.R(cx - 2, cy - 1, 4, 3, "cream", 5)
        c.P(cx - 1, cy - 1, "white", 6)
        c.P(cx, cy, "yellow", 5)
        c.P(cx + 1, cy, "orange", 4)


def draw_fern_frond(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    pinna_w: float,
    *,
    lit: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt an arching serrated 2-4px stepped jungle fern frond."""
    rad = math.radians(angle_deg)
    vx, vy = math.cos(rad), math.sin(rad)
    steps = max(6, int(length * 1.5))
    spine: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        px = x0 + vx * length * t
        py = y0 + vy * length * t + droop * (t * t)
        spine.append((px, py, t))

    for idx in range(1, len(spine), 2):
        px, py, t = spine[idx]
        p0x, p0y, _ = spine[max(0, idx - 1)]
        tx, ty = px - p0x, py - p0y
        tl = max(0.01, math.hypot(tx, ty))
        nx, ny = -ty / tl, tx / tl
        env = math.sin(math.pi * min(1.0, 0.16 + t * 0.82))
        pw = max(1.4, pinna_w * env)
        ipw = int(round(pw))
        for side in (-1, 1):
            upper = (ny * side < 0) or (side * vx < 0 and vy < 0.2)
            for s in range(1, ipw + 1):
                qx = int(round(px + nx * side * s))
                qy = int(round(py + ny * side * s))
                if s == ipw and ipw >= 2:
                    c.P(qx, qy, "foliage", 2 if lit else 1)
                elif lit and upper:
                    c.P(qx, qy, "green", 5 if s == 1 else 4)
                else:
                    c.P(qx, qy, "lawn" if lit else "foliage", 4 if lit else 2)
                if ipw >= 2 and s < ipw:
                    c.P(int(round(qx + tx * 0.7)), int(round(qy + ty * 0.7)), "green" if (lit and upper) else "foliage", 4 if (lit and upper) else 2)

    for px, py, t in spine:
        ix, iy = int(round(px)), int(round(py))
        c.P(ix, iy, "green" if lit else "foliage", 5 if (lit and t < 0.65) else 3)


def draw_monstera_leaf(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    lean_dx: int = 0,
    lit: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt a 3/4 broad split fenestrated monstera paddle leaf."""
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        shift = int(round(lean_dx * ny))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        if span < 1:
            continue
        # Fenestration slit notches on left/right blade flanks!
        notch_l = 2 if (dy in (-1, 0) and rx >= 5) else 0
        notch_r = 2 if (dy in (1, 2) and rx >= 5) else 0
        for dx in range(-span + notch_l, span - notch_r + 1):
            px, py = cx + shift + dx, cy + dy
            if dx == 0 and abs(dy) < ry:
                c.P(px, py, "yellow" if (lit and dy < 1) else "green", 4 if (lit and dy < 1) else 5)
            elif dx in (-span + notch_l, span - notch_r) or dy == ry:
                c.P(px, py, "foliage", 2 if lit else 1)
            elif lit and (dx + dy <= 0):
                c.P(px, py, "green", 5 if (dx < 0 and dy < 0) else 4)
            else:
                c.P(px, py, "lawn" if lit else "foliage", 3 if lit else 2)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    foliage_mats: set[str] | None = None,
    skip_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outline."""
    fmats = foliage_mats or {"foliage", "green", "lawn", "moss", "midori"}
    protect = skip_mats or {"ink", "red", "pink", "yellow", "orange", "cream", "white", "coolwhite", "blue"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in protect:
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
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            elif mat in ("red", "orange", "brick", "rooftile"):
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 2))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(1, min(tone, 3)))


# ── 8 Sprite Builders for pi04_b02 ────────────────────────────────────────────


def build_tree_plumeria_bloom(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-tree-plumeria-bloom (48x64): 3/4 island blossom tree crowned with cream-and-yellow plumeria clusters."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Mossy coral-sand root mound & fallen cream petals (x=10..38, y=53..60)
    for y in range(53, 60):
        span = 13 - abs(y - 56) * 2
        for x in range(24 - span, 24 + span + 1):
            c.P(x, y, "moss" if y < 56 else "straw", 4 if x < 24 else 3)
    stamp_pad(c, 13, 56, 3, 2, "cream", 5)
    stamp_pad(c, 32, 57, 3, 2, "yellow", 5)

    # 2. Smooth pale grey-tan forked tropical plumeria trunk & spreading boughs
    sculpt_tuft_lobe(c, 13, 27, 8, 5, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=1, seed=11)
    sculpt_tuft_lobe(c, 35, 28, 8, 5, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=1, seed=12)

    thick_limb(c, [(23, 57, 6), (23, 45, 5), (24, 35, 5)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 55, 4), (17, 58, 4)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 55, 4), (30, 58, 4)], "cedar", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    # Triple plumeria fork reaching out to leaf rosettes
    thick_limb(c, [(23, 37, 4), (15, 30, 4), (10, 24, 3)], "straw", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 37, 4), (33, 30, 4), (38, 25, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(24, 35, 4), (24, 22, 3)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1)

    # 3. Glossy emerald plumeria leaf whorls (6 distinct 3/4 lobes)
    sculpt_tuft_lobe(c, 11, 23, 8, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=21)
    sculpt_tuft_lobe(c, 37, 24, 8, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=22)
    sculpt_tuft_lobe(c, 24, 25, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=23)
    sculpt_tuft_lobe(c, 16, 15, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=24)
    sculpt_tuft_lobe(c, 32, 16, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=25)
    sculpt_tuft_lobe(c, 24, 10, 9, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=26)

    # 4. Crown of cream-and-yellow plumeria flower clusters nestled across the sunlit whorls!
    for px, py, bg in (
        (10, 20, True),
        (17, 13, True),
        (24, 8, True),
        (32, 13, True),
        (37, 21, True),
        (23, 20, True),
        (15, 25, False),
        (30, 24, False),
    ):
        draw_plumeria_cluster(c, px, py, big=bg)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(12, 59, 24, h=2, mat="ink", t=0)
    return c


def build_tree_crimson_flamboyant(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-tree-crimson-flamboyant (64x64): Vibrant 3/4 umbrella canopy of scarlet-orange blossoms over grey-brown bark."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Mossy root mound studded with fallen scarlet blossom petals (x=14..50, y=53..60)
    for y in range(53, 60):
        span = 17 - abs(y - 56) * 2
        for x in range(32 - span, 32 + span + 1):
            c.P(x, y, "moss" if (x + y) % 3 != 0 else "green", 3 if x > 32 else 4)
    for fx, fy in ((18, 56), (25, 58), (38, 57), (43, 55)):
        stamp_pad(c, fx, fy, 3, 2, "red", 4)
        c.P(fx, fy, "orange", 4)

    # 2. Smooth grey-brown buttressed trunk & wide umbrella limbs (stone + cedar + wood)
    thick_limb(c, [(30, 56, 7), (31, 44, 6), (31, 33, 6)], "stone", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 51, 5), (21, 57, 4)], "stone", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(34, 51, 5), (42, 57, 4)], "cedar", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    # Wide spreading umbrella boughs
    thick_limb(c, [(30, 35, 5), (18, 29, 4), (9, 25, 3)], "stone", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(33, 35, 5), (45, 29, 4), (54, 26, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 3. Feathery bipinnate emerald fern-leaf skirt & hanging dark seedpods under the blossom dome!
    sculpt_tuft_lobe(c, 12, 26, 9, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=101)
    sculpt_tuft_lobe(c, 51, 27, 9, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=102)
    sculpt_tuft_lobe(c, 25, 28, 9, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=103)
    sculpt_tuft_lobe(c, 39, 28, 9, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=104)
    # Hanging royal poinciana woody seedpods
    for sx, sy in ((15, 30), (23, 32), (41, 32), (49, 31)):
        c.R(sx, sy, 2, 6, "darkwood", 2)
        c.VL(sx, sy, 5, "cha", 3)

    # 4. Magnificent 3/4 scarlet-orange umbrella blossom canopy (8 overlapping fiery lobes!)
    sculpt_tuft_lobe(c, 10, 21, 8, 5, main_mat="red", sec_mat="orange", accent_mat="rooftile", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 53, 22, 8, 5, main_mat="brick", sec_mat="red", accent_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=112)
    sculpt_tuft_lobe(c, 23, 22, 10, 6, main_mat="red", sec_mat="orange", accent_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=113)
    sculpt_tuft_lobe(c, 41, 22, 10, 6, main_mat="red", sec_mat="brick", accent_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=114)

    sculpt_tuft_lobe(c, 16, 14, 11, 6, main_mat="orange", sec_mat="red", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=115)
    sculpt_tuft_lobe(c, 47, 15, 11, 6, main_mat="red", sec_mat="orange", accent_mat="rooftile", top_t=5, mid_t=3, shd_t=1, seed=116)
    sculpt_tuft_lobe(c, 32, 15, 12, 6, main_mat="red", sec_mat="orange", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=117)
    sculpt_tuft_lobe(c, 31, 9, 12, 5, main_mat="orange", sec_mat="red", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=118)

    # Bright emerald leaf peeks & golden-orange blossom crest highlights across the umbrella dome
    for lx, ly in ((20, 18), (33, 19), (45, 19), (26, 12)):
        stamp_pad(c, lx, ly, 4, 2, "green", 4)
    for gx, gy in ((14, 11), (26, 7), (35, 8), (19, 14)):
        stamp_pad(c, gx, gy, 4, 2, "orange", 5)
        c.P(gx + 1, gy, "yellow", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(15, 59, 34, h=2, mat="ink", t=0)
    return c


def _draw_pandanus_rosette(c: MaterialCanvas, cx: int, cy: int, radius: float, *, seed: int = 1) -> None:
    """Sculpt a spiky spiraled tropical pandanus (screwpine) sword-leaf rosette."""
    blades = (
        (-160, 1.0, 3.5, True),
        (-128, 0.92, 2.0, True),
        (-92, 0.85, 1.0, True),
        (-54, 0.92, 2.0, True),
        (-20, 1.0, 3.5, True),
        (162, 1.02, 5.0, False),
        (135, 0.92, 5.5, False),
        (45, 0.92, 5.5, False),
        (18, 1.02, 5.0, False),
    )
    for idx, (ang, scale, dr, lit) in enumerate(blades):
        rad = math.radians(ang + ((idx + seed) % 3 - 1) * 4)
        vx, vy = math.cos(rad), math.sin(rad)
        ln = radius * scale
        steps = max(6, int(ln * 1.6))
        for s in range(steps + 1):
            t = s / steps
            # Subtle spiral curl on pandanus sword blades
            curl_x = -vy * (1.4 * t * t)
            px = int(round(cx + vx * ln * t + curl_x))
            py = int(round(cy + vy * ln * t + dr * t * t))
            w = 3 if t < 0.45 else 2 if t < 0.82 else 1
            mat = "green" if lit else "foliage"
            tone = (5 if t < 0.38 else 4) if lit else (3 if t < 0.55 else 2)
            for ox in range(w):
                c.P(px + ox - w // 2, py, mat, tone)
            if w >= 2 and t < 0.7:
                c.P(px, py + 1, "lawn" if lit else "foliage", 3 if lit else 1)
    # Rosette heart
    stamp_pad(c, cx - 2, cy - 1, 4, 3, "green", 5)
    c.P(cx - 1, cy - 1, "yellow", 4)


def _draw_pandanus_fruit(c: MaterialCanvas, cx: int, cy: int) -> None:
    """Sculpt a textured segmented orange-gold pandanus aggregate fruit hanging beneath a rosette."""
    for dy in range(-2, 4):
        w = 3 if dy in (-2, 3) else 5
        for dx in range(-(w // 2), w // 2 + 1):
            px, py = cx + dx, cy + dy
            seg = (dx + dy) % 2 == 0
            if dx < 0 and dy <= 0:
                c.P(px, py, "yellow" if seg else "orange", 5 if seg else 4)
            elif dx + dy <= 1:
                c.P(px, py, "orange", 4 if seg else 3)
            else:
                c.P(px, py, "rooftile" if seg else "orange", 3 if seg else 2)


def build_tree_coastal_pandanus(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-tree-coastal-pandanus (48x64): Prop-rooted pandanus tree with spiky spiraled leaf rosettes & orange fruit."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Coastal coral-sand & stone base (x=9..39, y=53..60)
    for y in range(53, 60):
        span = 14 - abs(y - 56) * 2
        for x in range(24 - span, 24 + span + 1):
            c.P(x, y, "yellow" if (x + y) % 3 != 0 else "straw", 4 if x < 24 else 3)
    stamp_pad(c, 10, 55, 6, 4, "stone", 4)
    stamp_pad(c, 33, 56, 6, 3, "moss", 3)

    # 2. Iconic pyramidal tripod cone of pale ringed pandanus prop roots! (y=42..58)
    for pts, lit_m, shd_m in (
        ([(23, 42, 3), (17, 50, 3), (13, 57, 3)], "straw", "wood"),
        ([(24, 43, 3), (20, 51, 3), (19, 58, 3)], "straw", "cedar"),
        ([(25, 43, 3), (27, 51, 3), (28, 58, 3)], "cedar", "wood"),
        ([(26, 42, 3), (32, 50, 3), (35, 57, 3)], "cedar", "darkwood"),
        ([(24, 44, 2), (24, 57, 3)], "wood", "darkwood"),
    ):
        thick_limb(c, pts, lit_m, "cedar", shd_m, lit_t=4, mid_t=3, shd_t=1)

    # 3. Ringed forked pandanus trunk & 3 upper branch arms (y=19..44)
    thick_limb(c, [(24, 44, 5), (24, 31, 5)], "straw", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1)
    for ry in range(32, 44, 3):
        c.HL(22, ry, 5, "wood", 2)
    thick_limb(c, [(23, 32, 4), (14, 24, 4)], "straw", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 32, 4), (35, 25, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(24, 30, 4), (24, 16, 4)], "straw", "cedar", "wood", lit_t=5, mid_t=3, shd_t=1)

    # 4. Hanging textured orange pandanus fruits tucked right beneath the rosettes!
    _draw_pandanus_fruit(c, 15, 27)
    _draw_pandanus_fruit(c, 33, 28)
    _draw_pandanus_fruit(c, 25, 20)

    # 5. Four spiky spiraled emerald sword-leaf rosettes
    _draw_pandanus_rosette(c, 13, 21, 10.5, seed=301)
    _draw_pandanus_rosette(c, 35, 22, 10.5, seed=302)
    _draw_pandanus_rosette(c, 24, 13, 11.5, seed=303)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 26, h=2, mat="ink", t=0)
    return c


def build_tree_driftwood_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-tree-driftwood-snag (48x64): Salt-bleached twisted driftwood snag with ship rope & scarlet-blue macaw."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Coral limestone rocks, sandy drift mound & coastal grass tufts (x=7..41, y=50..60)
    stamp_pad(c, 9, 53, 11, 6, "stone", 4)
    c.HL(10, 53, 7, "cream", 5)
    stamp_pad(c, 28, 54, 11, 5, "flagstone", 3)
    sculpt_tuft_lobe(c, 14, 56, 6, 3, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=401)
    sculpt_tuft_lobe(c, 34, 56, 6, 3, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=402)

    # 2. Salt-bleached 3/4 twisted driftwood snag trunk & jagged wind-carved boughs!
    # Main S-twisted bleached trunk (cream/straw lit side, cedar mid, wood/darkwood shaded grain)
    thick_limb(
        c,
        [(21, 57, 7), (25, 48, 7), (27, 38, 6), (23, 27, 5), (26, 15, 4), (30, 8, 2)],
        "cream",
        "straw",
        "cedar",
        lit_t=5,
        mid_t=3,
        shd_t=1,
    )
    # Flared bleached root claws gripping coral rocks
    thick_limb(c, [(20, 52, 5), (14, 57, 4), (10, 58, 3)], "cream", "straw", "cedar", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 51, 5), (32, 56, 4), (37, 58, 3)], "straw", "cedar", "wood", lit_t=4, mid_t=2, shd_t=1)
    # Left & right gnarled dead bough arms
    thick_limb(c, [(24, 30, 5), (15, 24, 4), (7, 21, 3)], "cream", "straw", "cedar", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(13, 23, 3), (9, 15, 2)], "cream", "straw", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 36, 5), (36, 31, 4), (42, 26, 3)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(37, 31, 3), (40, 21, 2)], "straw", "cedar", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Dark hollow knot & weathered driftwood grain fissures
    c.R(24, 39, 3, 4, "darkwood", 0)
    c.VL(23, 39, 4, "cedar", 4)
    c.VL(26, 28, 7, "wood", 2)
    c.VL(23, 47, 8, "wood", 2)

    # 3. Coiled weathered hemp ship rope lashed around trunk fork + dangling frayed end (x=22..32, y=32..46)
    for ry in (33, 35, 37):
        c.HL(23, ry, 7, "yellow", 4)
        c.HL(24, ry + 1, 6, "earth", 2)
    c.VL(30, 36, 8, "straw", 4)
    c.VL(31, 37, 8, "earth", 2)
    c.R(29, 43, 3, 3, "yellow", 4)

    # 4. Vivid scarlet-and-cobalt pirate macaw parrot perched on the left driftwood bough! (x=13..22, y=12..31)
    # Long cobalt-blue & crimson tail feathers hanging below the perch bough (y=23..32)
    c.VL(15, 23, 8, "blue", 4)
    c.VL(16, 23, 9, "blue", 3)
    c.VL(17, 23, 7, "red", 3)
    # Plump scarlet breast & head (x=15..20, y=13..22)
    c.R(15, 15, 5, 7, "red", 4)
    c.R(16, 13, 4, 3, "red", 4)
    c.P(16, 13, "red", 5)
    # White facial patch, dark eye & hooked golden-black parrot beak facing right
    c.R(18, 14, 2, 2, "cream", 6)
    c.P(19, 14, "kuro", 0)
    c.R(20, 14, 2, 2, "yellow", 5)
    c.P(21, 15, "kuro", 1)
    # Folded golden-yellow & cobalt-blue macaw wing feathers!
    c.R(14, 17, 3, 2, "yellow", 5)
    c.R(14, 19, 3, 3, "blue", 4)
    c.VL(13, 18, 4, "teal", 4)
    # Claws gripping bough
    c.P(16, 22, "kuro", 2)
    c.P(18, 22, "kuro", 2)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 11, h=2, mat="ink", t=0)
    c.foot_shadow(20, 59, 7, h=1, mat="ink", t=1)
    c.foot_shadow(27, 59, 11, h=2, mat="ink", t=0)
    return c


def build_bush_red_hibiscus(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-bush-red-hibiscus (32x32): 3/4 glossy green island bush studded with big crimson hibiscus flowers."""
    c = MaterialCanvas(32, 32, ramps)

    # Woody island shrub stems peeking underneath
    thick_limb(c, [(13, 27, 3), (11, 21, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(18, 27, 3), (21, 21, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 5 overlapping 3/4 glossy emerald bush lobes filling all 4 16x16 quadrants cleanly
    sculpt_tuft_lobe(c, 9, 19, 7, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=501)
    sculpt_tuft_lobe(c, 23, 20, 7, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=502)
    sculpt_tuft_lobe(c, 16, 21, 8, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=503)
    sculpt_tuft_lobe(c, 11, 11, 8, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=504)
    sculpt_tuft_lobe(c, 21, 12, 8, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=505)

    # Big crimson hibiscus blooms with pink catchlights & protruding yellow stamens
    draw_hibiscus(c, 10, 11, big=True)
    draw_hibiscus(c, 21, 12, big=True)
    draw_hibiscus(c, 15, 19, big=True)
    draw_hibiscus(c, 7, 20, big=False)
    draw_hibiscus(c, 24, 21, big=False)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(6, 27, 20, h=2, mat="ink", t=0)
    return c


def _draw_bird_of_paradise_bloom(c: MaterialCanvas, x: int, y: int, *, flip: int = 1) -> None:
    """Sculpt a crane-like orange-and-blue Bird-of-Paradise flower head on a stiff green stalk."""
    # Stiff green stem
    c.VL(x, y + 3, 8, "green", 4)
    c.VL(x + 1, y + 4, 7, "foliage", 2)
    # Horizontal boat-shaped teal/red-rimmed spathe beak (5px)
    for dx in range(5):
        px = x + dx * flip
        c.P(px, y + 2, "teal", 4 if dx < 3 else 3)
        c.P(px, y + 3, "red" if dx in (1, 2) else "foliage", 3 if dx in (1, 2) else 2)
    # Blazing orange & yellow upright flame crest fans!
    c.VL(x + 1 * flip, y - 2, 4, "orange", 5)
    c.P(x + 1 * flip, y - 3, "yellow", 5)
    c.VL(x + 3 * flip, y - 1, 3, "orange", 4)
    c.P(x + 3 * flip, y - 2, "yellow", 5)
    c.P(x + 2 * flip, y, "orange", 3)
    # Vivid cobalt-blue arrow tongue petal!
    c.P(x + 2 * flip, y + 1, "blue", 5)
    c.P(x + 3 * flip, y + 1, "blue", 4)
    c.P(x + 4 * flip, y, "blue", 4)


def build_bush_bird_paradise(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-bush-bird-paradise (48x32): 3/4 split monstera leaves accented with orange-and-blue bird-of-paradise."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Damp mossy earth base (x=9..39, y=24..28)
    for y in range(24, 29):
        span = 15 - abs(y - 26) * 2
        for x in range(24 - span, 24 + span + 1):
            c.P(x, y, "moss" if y < 26 else "soil", 3 if y < 26 else 2)

    # 2. Rear shaded split monstera paddles
    draw_monstera_leaf(c, 15, 16, 7, 5, lean_dx=-2, lit=False, seed=601)
    draw_monstera_leaf(c, 33, 16, 7, 5, lean_dx=2, lit=False, seed=602)

    # 3. Foreground broad fenestrated 3/4 monstera paddle leaves fanning across 3 tiles!
    draw_monstera_leaf(c, 9, 20, 6, 5, lean_dx=-2, lit=True, seed=603)
    draw_monstera_leaf(c, 39, 21, 6, 5, lean_dx=2, lit=True, seed=604)
    draw_monstera_leaf(c, 19, 21, 7, 5, lean_dx=-1, lit=True, seed=605)
    draw_monstera_leaf(c, 29, 22, 7, 5, lean_dx=1, lit=True, seed=606)
    draw_monstera_leaf(c, 24, 15, 7, 5, lean_dx=0, lit=True, seed=607)

    # 4. Four iconic orange-and-blue Bird-of-Paradise crane blooms rising above the monstera foliage!
    _draw_bird_of_paradise_bloom(c, 12, 9, flip=1)
    _draw_bird_of_paradise_bloom(c, 22, 6, flip=1)
    _draw_bird_of_paradise_bloom(c, 29, 8, flip=-1)
    _draw_bird_of_paradise_bloom(c, 37, 10, flip=-1)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 28, 32, h=2, mat="ink", t=0)
    return c


def build_fern_giant_jungle(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-fern-giant-jungle (32x32): 3/4 lush radiating emerald jungle fern fronds."""
    c = MaterialCanvas(32, 32, ramps)

    # Mossy jungle root crown at center-bottom (x=10..22, y=22..27)
    stamp_pad(c, 11, 22, 10, 5, "moss", 3)
    stamp_pad(c, 13, 21, 6, 4, "soil", 2)

    # Shaded lower/rear radiating fern fronds (reaching into all 4 16x16 quadrants!)
    for ang, ln, dr, pw, sd in (
        (-155, 13, 4.0, 3.0, 701),
        (-25, 13, 4.0, 3.0, 702),
        (145, 12, 4.5, 3.0, 703),
        (35, 12, 4.5, 3.0, 704),
    ):
        draw_fern_frond(c, 16, 19, ang, ln, dr, pw, lit=False, seed=sd)

    # Sunlit arching upper & lateral serrated emerald fern fronds
    for ang, ln, dr, pw, sd in (
        (-130, 14, 3.0, 3.2, 711),
        (-90, 13, 2.0, 3.0, 712),
        (-50, 14, 3.0, 3.2, 713),
        (170, 13, 4.0, 3.2, 714),
        (10, 13, 4.0, 3.2, 715),
        (95, 9, 2.0, 2.8, 716),
    ):
        draw_fern_frond(c, 16, 18, ang, ln, dr, pw, lit=True, seed=sd)

    # Coiled lime-gold fiddlehead spirals unfurling from the fern heart!
    c.VL(15, 13, 6, "midori", 6)
    c.R(13, 12, 3, 2, "yellow", 5)
    c.VL(18, 14, 5, "midori", 5)
    c.R(18, 13, 3, 2, "green", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 27, 16, h=2, mat="ink", t=0)
    return c


def _draw_taro_heart_leaf(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, lit: bool = True) -> None:
    """Sculpt a broad heart-shaped 3/4 tropical taro (elephant-ear) leaf."""
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span < 1:
            continue
        for dx in range(-span, span + 1):
            # Top heart cleft notch
            if dy <= -ry + 1 and abs(dx) <= 1:
                continue
            px, py = cx + dx, cy + dy
            if (dx == 0 and dy >= -1) or (abs(dx) == abs(dy + 1) and dy < 1 and abs(dx) <= 2):
                c.P(px, py, "yellow" if lit else "moss", 4)
            elif abs(dx) == span or dy == ry:
                c.P(px, py, "foliage", 2 if lit else 1)
            elif lit and (dx + dy <= 0):
                c.P(px, py, "green", 5 if dx < 0 else 4)
            else:
                c.P(px, py, "lawn" if lit else "foliage", 4 if lit else 2)


def build_bush_lagoon_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-bush-lagoon-reeds (32x32): 3/4 tropical reed and taro-leaf clump beside damp stones."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Shallow lagoon puddle glint & damp basalt/limestone bank stones (x=4..28, y=21..28)
    for y in range(22, 28):
        for x in range(5, 27):
            if (x - 16) ** 2 / 121.0 + (y - 25) ** 2 / 10.0 <= 1.0:
                c.P(x, y, "blue" if y >= 25 else "teal", 4 if x < 17 else 3)
    c.HL(8, 25, 6, "coolwhite", 5)
    # Damp stones on right-front & left bank
    stamp_pad(c, 18, 21, 9, 6, "stone", 3)
    stamp_pad(c, 22, 23, 4, 3, "flagstone", 2)
    stamp_pad(c, 19, 21, 5, 2, "stone", 5)
    stamp_pad(c, 20, 20, 4, 2, "moss", 4)
    stamp_pad(c, 5, 23, 6, 4, "flagstone", 3)
    c.HL(6, 23, 4, "stone", 4)

    # 2. Tall swaying tropical reed blades & velvety brown cattail/reed seed plumes (x=15..27, y=4..22)
    reed_stalks = (
        (17, 21, 16, 5, True, True),
        (20, 21, 21, 4, True, True),
        (23, 21, 25, 7, False, True),
        (25, 21, 27, 11, False, False),
        (14, 21, 11, 8, True, False),
    )
    for x0, y0, x1, y1, lit, has_plume in reed_stalks:
        steps = max(1, y0 - y1)
        for s in range(steps + 1):
            t = s / steps
            px = int(round(x0 + (x1 - x0) * (t * t)))
            py = int(round(y0 - s))
            c.P(px, py, "green" if lit else "moss", 4 if lit else 3)
            c.P(px + 1, py, "foliage", 2)
        if has_plume:
            # Plump velvety brown reed seed-head
            c.R(x1 - 1, y1 + 2, 3, 5, "cha", 3)
            c.VL(x1 - 1, y1 + 2, 4, "cha", 5)
            c.VL(x1 + 1, y1 + 3, 4, "darkwood", 1)

    # 3. Broad 3/4 tropical taro (elephant-ear) leaf clump on the left/center! (x=4..20, y=10..25)
    _draw_taro_heart_leaf(c, 15, 16, 5, 4, lit=False)
    _draw_taro_heart_leaf(c, 8, 17, 5, 4, lit=True)
    _draw_taro_heart_leaf(c, 13, 21, 5, 4, lit=True)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(6, 28, 7, h=2, mat="ink", t=0)
    c.foot_shadow(13, 28, 5, h=1, mat="ink", t=1)
    c.foot_shadow(18, 28, 8, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "pi-w04-tree-plumeria-bloom": build_tree_plumeria_bloom,
        "pi-w04-tree-crimson-flamboyant": build_tree_crimson_flamboyant,
        "pi-w04-tree-coastal-pandanus": build_tree_coastal_pandanus,
        "pi-w04-tree-driftwood-snag": build_tree_driftwood_snag,
        "pi-w04-bush-red-hibiscus": build_bush_red_hibiscus,
        "pi-w04-bush-bird-paradise": build_bush_bird_paradise,
        "pi-w04-fern-giant-jungle": build_fern_giant_jungle,
        "pi-w04-bush-lagoon-reeds": build_bush_lagoon_reeds,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
