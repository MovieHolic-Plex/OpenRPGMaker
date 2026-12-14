#!/usr/bin/env python3
"""pi04_b01 generator: 8 palette-locked 3/4 tropical mangrove & palm forest sprites (PI04).

Items authored (pirate-isles.json):
  1. pi-w04-elder-lagoon-waterfall-banyan (80x80, 5x5) — cascading blue/teal waterfall >= 8px
  2. pi-w04-elder-shipwreck-palm          (80x80, 5x5) — twin coconut palms & ship bow + brass lantern
  3. pi-w04-grove-coconut-jungle          (80x64, 5x4) — overlapping stand of 4 coconut palms & jungle leaves
  4. pi-w04-arch-mangrove-hibiscus        (80x64, 5x4) — walkable arch with open 2-tile center (x=24..55, y>=28)
  5. pi-w04-tree-coconut-lean             (64x64, 4x4) — trade-wind curved coconut palm with brown coconuts
  6. pi-w04-tree-mangrove-stilts          (64x64, 4x4) — tangled stilt roots over shallow blue lagoon water
  7. pi-w04-tree-jungle-banana            (48x64, 3x4) — broad wind-split banana palm with bright yellow bunch
  8. pi-w04-tree-island-banyan            (64x64, 4x4) — multi-tiered emerald island banyan with aerial roots
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "pi-w04-elder-lagoon-waterfall-banyan",
    "pi-w04-elder-shipwreck-palm",
    "pi-w04-grove-coconut-jungle",
    "pi-w04-arch-mangrove-hibiscus",
    "pi-w04-tree-coconut-lean",
    "pi-w04-tree-mangrove-stilts",
    "pi-w04-tree-jungle-banana",
    "pi-w04-tree-island-banyan",
)


# ── Shared Tropical Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, foam, or bark cluster (never 1px confetti)."""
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
) -> None:
    """Sculpt one distinct 3D tropical leaf-tuft lobe with serrated 2-5px tufts & top-left light."""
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
                if g and g[0] in ("foliage", "green", "lawn", "moss", "midori", "teal"):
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
    """Paint an organically swaying 2-3px jungle liana or hanging aerial root."""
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


def draw_palm_trunk(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    seed: int = 1,
    lit_mat: str = "straw",
    mid_mat: str = "cedar",
    shd_mat: str = "wood",
) -> None:
    """Curved ringed tropical coconut palm trunk with 45-deg top-left sunlit bark rings."""
    y_top = int(round(pts[0][1]))
    y_bot = int(round(pts[-1][1]))
    for y in range(y_top, y_bot + 1):
        cx, hw = pts[-1][0], pts[-1][2]
        for idx in range(len(pts) - 1):
            xa, ya, wa = pts[idx]
            xb, yb, wb = pts[idx + 1]
            if ya <= y <= yb:
                u = (y - ya) / max(1.0, yb - ya)
                cx = xa + (xb - xa) * u
                hw = wa + (wb - wa) * u
                break
        ring_phase = (y + seed) % 3
        bulge = 0.35 if ring_phase == 1 else 0.0
        x0 = int(round(cx - hw - bulge))
        x1 = int(round(cx + hw + bulge))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if y == y_bot and span >= 6 and (x - x0) in (2, span - 2):
                continue
            u = (x - x0) / span
            if ring_phase == 0:
                # Ring scar groove
                if u < 0.34:
                    c.P(x, y, mid_mat, 3)
                elif u < 0.72:
                    c.P(x, y, shd_mat, 2)
                else:
                    c.P(x, y, "darkwood", 1)
            else:
                if u < 0.28:
                    c.P(x, y, lit_mat, 4 if ring_phase == 1 else 3)
                elif u < 0.58:
                    c.P(x, y, mid_mat, 4 if u < 0.44 else 3)
                elif u < 0.82:
                    c.P(x, y, shd_mat, 3)
                else:
                    c.P(x, y, "darkwood", 1)


def draw_palm_frond(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    pinna_len: float,
    *,
    lit_top: bool = True,
    main_mat: str = "green",
    shd_mat: str = "foliage",
    seed: int = 1,
) -> None:
    """Sculpt a radiating arching serrated 2-5px stepped coconut palm frond (zero oval blob)."""
    rad = math.radians(angle_deg)
    vx, vy = math.cos(rad), math.sin(rad)
    steps = max(9, int(length * 1.55))
    spine: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        px = x0 + vx * length * t
        py = y0 + vy * length * t + droop * (t * t)
        spine.append((px, py, t))

    for idx in range(2, len(spine) - 1, 2):
        px, py, t = spine[idx]
        nx_p, ny_p, _ = spine[min(len(spine) - 1, idx + 1)]
        tx, ty = nx_p - px, ny_p - py
        tl = max(0.01, math.hypot(tx, ty))
        tx, ty = tx / tl, ty / tl
        env = math.sin(math.pi * min(1.0, 0.14 + t * 0.86))
        plen = max(2.2, pinna_len * env)

        for side in (-1.0, 1.0):
            nx, ny = -ty * side, tx * side
            lx = tx * 0.38 + nx * 0.84
            ly = ty * 0.38 + ny * 0.72 + 0.38
            ll = max(0.01, math.hypot(lx, ly))
            lx, ly = lx / ll, ly / ll
            p_steps = max(2, int(round(plen)))
            upper = (ly < 0.16) or (side * vx < 0 and vy < 0.22)
            for s in range(1, p_steps + 1):
                st = s / p_steps
                qx = int(round(px + lx * s))
                qy = int(round(py + ly * s + 0.22 * st * s))
                if s == p_steps:
                    c.P(qx, qy, shd_mat, 1 if qy > y0 + 4 else 2)
                elif lit_top and (upper or t < 0.42):
                    tone = 5 if (s <= 2 and (idx + seed) % 3 != 0) else 4
                    c.P(qx, qy, main_mat, min(c.ramp_len(main_mat) - 1, tone))
                else:
                    c.P(qx, qy, shd_mat, 3 if s < p_steps - 1 else 2)
                # Thicken stepped 2px pinna body so leaflets read as crisp 2-4px clusters
                if s <= max(1, p_steps - 1) and plen >= 3.2:
                    qx2 = int(round(px + lx * s + tx * 0.85))
                    c.P(qx2, qy, main_mat if (lit_top and upper) else shd_mat, 4 if (lit_top and upper) else 2)

    # Central rachis rib (sunlit top-left spine tapering toward frond tip)
    for px, py, t in spine:
        ix, iy = int(round(px)), int(round(py))
        if t > 0.90:
            c.P(ix, iy, shd_mat, 2)
        elif lit_top and t < 0.72:
            c.P(ix, iy, "yellow" if t < 0.32 else main_mat, 4 if t < 0.32 else 5)
            if t < 0.45:
                c.P(ix, iy + 1, main_mat, 4)
        else:
            c.P(ix, iy, main_mat if lit_top else shd_mat, 4 if lit_top else 3)


def draw_coconut_cluster(c: MaterialCanvas, cx: int, cy: int, count: int = 3) -> None:
    """Cluster of plump 3x3 brown/amber coconuts tucked beneath the palm crown."""
    offsets = [(-3, 1, 5), (2, 1, 4), (-1, 3, 5), (3, 3, 4)][:count]
    for ox, oy, hi_t in offsets:
        x, y = cx + ox, cy + oy
        c.R(x - 1, y - 1, 3, 3, "cha", 3)
        c.P(x - 1, y - 1, "cha", hi_t)
        c.P(x, y - 1, "cha", 4)
        c.P(x + 1, y + 1, "darkwood", 1)
        c.P(x, y + 1, "cha", 2)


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


def draw_broad_banana_leaf(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    half_w: float,
    *,
    lit: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt a broad 3/4 tropical banana/monstera paddle leaf with wind-split notches & bright midrib."""
    rad = math.radians(angle_deg)
    vx, vy = math.cos(rad), math.sin(rad)
    steps = max(8, int(length * 1.6))
    rib: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        px = x0 + vx * length * t
        py = y0 + vy * length * t + droop * (t * t)
        rib.append((px, py, t))

    for idx in range(1, len(rib)):
        px, py, t = rib[idx]
        p0x, p0y, _ = rib[idx - 1]
        tx, ty = px - p0x, py - p0y
        tl = max(0.01, math.hypot(tx, ty))
        nx, ny = -ty / tl, tx / tl
        env = math.sin(math.pi * min(1.0, 0.15 + t * 0.82))
        w = max(1.5, half_w * env)
        # Wind-split notch every ~5 steps
        split_side = 1 if (idx in (steps // 2, steps // 2 + 1) and seed % 2 == 0) else (
            -1 if (idx in (steps * 2 // 3, steps * 2 // 3 + 1) and seed % 2 == 1) else 0
        )
        iw = int(round(w))
        for side in (-1, 1):
            max_s = max(1, iw - (2 if side == split_side else 0))
            upper = (ny * side < 0) or (side * vx < 0 and vy < 0.2)
            for s in range(1, max_s + 1):
                qx = int(round(px + nx * side * s))
                qy = int(round(py + ny * side * s))
                for ox, oy in ((0, 0), (1 if abs(tx) < 0.7 else 0, 1 if abs(ty) < 0.7 else 0)):
                    if s == max_s:
                        c.P(qx + ox, qy + oy, "foliage", 2 if lit else 1)
                    elif lit and upper:
                        c.P(qx + ox, qy + oy, "green", 5 if s <= 2 else 4)
                    else:
                        c.P(qx + ox, qy + oy, "lawn" if lit else "foliage", 4 if lit else 2)

    # Central midrib vein
    for px, py, t in rib:
        ix, iy = int(round(px)), int(round(py))
        if t < 0.85:
            c.P(ix, iy, "yellow" if (lit and t < 0.45) else "green", 4 if (lit and t < 0.45) else 5)
        else:
            c.P(ix, iy, "foliage", 3)


def draw_sandy_moss_island(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 1) -> None:
    """Sculpt a 3/4 tropical coral-sand & jungle moss root hummock."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            jag = 0.12 * math.sin(x * 1.4 + seed) + 0.08 * math.cos(y * 1.9 + seed)
            d = math.hypot(dx, dy)
            if d <= 1.0 + jag:
                bx, by = x // 3, y // 2
                v = h32(bx, by, seed) % 4
                if dy < -0.18:
                    c.P(x, y, "moss" if v != 0 else "green", 4 if dx < 0.1 else 3)
                elif dx + dy < 0.12:
                    c.P(x, y, "yellow" if v != 1 else "straw", 4)
                elif dy < 0.48:
                    c.P(x, y, "straw" if v % 2 == 0 else "earth", 3)
                else:
                    c.P(x, y, "soil", 2)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    foliage_mats: set[str] | None = None,
    skip_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outline."""
    fmats = foliage_mats or {"foliage", "green", "lawn", "moss", "midori"}
    protect = skip_mats or {"ink", "red", "pink", "yellow", "orange", "coolwhite", "white"}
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
            elif mat in ("blue", "teal"):
                if dn_e or rt_e:
                    c.P(x, y, mat, min(tone, 1))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(1, min(tone, 3)))


# ── 8 Sprite Builders for pi04_b01 ────────────────────────────────────────────


def build_elder_lagoon_waterfall_banyan(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-elder-lagoon-waterfall-banyan (80x80): Banyan gripping basalt cliff + cascading azure waterfall."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded banyan bough pockets
    sculpt_tuft_lobe(c, 18, 29, 13, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 61, 30, 12, 7, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=102)

    # 2. Volcanic 3/4 basalt cliff crag (x=14..68, y=34..74) with 12px 3/4 top terrace
    c.box3(16, 35, 50, 12, 24, "flagstone", tt=4, ft=2, seed=11)
    c.R(16, 35, 4, 2, None)
    c.R(62, 35, 4, 3, None)
    # Stepped lower-left & lower-right basalt rock outcrops
    c.box3(10, 52, 14, 7, 15, "stone", tt=4, ft=2, seed=13)
    c.box3(56, 50, 14, 7, 17, "flagstone", tt=3, ft=1, seed=15)
    # Columnar volcanic basalt vertical fractures & dark crag niches
    for rx, ry, rw, rh, mt, tn in (
        (22, 48, 3, 21, "kuro", 1),
        (31, 47, 4, 23, "asphalt", 1),
        (53, 47, 3, 22, "kuro", 1),
        (61, 57, 4, 15, "kuro", 0),
        (25, 48, 5, 19, "stone", 3),
        (50, 48, 3, 18, "stone", 2),
    ):
        c.R(rx, ry, rw, rh, mt, tn)
    c.F(18, 36, 18, 9, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", 4, s=23, scale=3, amt=0.34))

    # 3. Upper 3/4 lagoon pool -> cliff lip -> 28px vertical cascading blue/teal waterfall -> lower lagoon basin!
    # Upper lagoon basin on basalt terrace (x=35..56, y=36..45)
    for y in range(36, 46):
        for x in range(35, 57):
            if (x in (35, 56) and y in (36, 45)):
                continue
            band = (x // 3 + y // 2) % 3
            c.P(x, y, "blue" if band != 0 else "teal", 4 if y < 41 else 3)
    c.HL(37, 38, 8, "teal", 5)
    c.HL(44, 41, 7, "coolwhite", 5)
    # Lower emerald-azure splash lagoon pool (x=29..62, y=64..76)
    for y in range(64, 77):
        inset = 3 if y in (64, 76) else 1 if y in (65, 75) else 0
        for x in range(29 + inset, 63 - inset):
            d_center = abs(x - 44) + abs(y - 69) * 1.5
            if d_center < 8:
                c.P(x, y, "teal", 5 if (x + y) % 3 != 0 else 4)
            elif d_center < 14:
                c.P(x, y, "blue", 4 if y < 71 else 3)
            else:
                c.P(x, y, "blue" if (x // 2 + y) % 2 == 0 else "teal", 2)
    # Basalt rim stones framing the lower splash pool
    for sx, sy, sw in ((27, 73, 6), (34, 75, 7), (53, 75, 7), (59, 72, 6)):
        stamp_pad(c, sx, sy, sw, 3, "stone", 3)
        c.HL(sx + 1, sy, sw - 2, "stone", 4)

    # Vertical waterfall chute (x=37..50, y=43..70 -> 28px continuous vertical blue/teal water run!)
    for y in range(43, 71):
        for x in range(37, 51):
            col_band = x - 37
            step_wave = (y // 3 + col_band // 2) % 4
            if col_band in (0, 13):
                c.P(x, y, "blue", 2 if col_band == 13 else 3)
            elif col_band in (2, 3, 7, 8):
                # Pure blue/teal vertical ribbons >= 26px tall
                c.P(x, y, "blue" if col_band in (2, 7) else "teal", 4 if step_wave != 0 else 5)
            elif col_band in (5, 6) and step_wave in (0, 1):
                c.P(x, y, "coolwhite", 5)
            elif col_band in (10, 11):
                c.P(x, y, "blue", 3 if step_wave < 2 else 4)
            else:
                c.P(x, y, "teal", 4 if step_wave < 2 else 3)
    # Waterfall crest foam & base splash spray (chunky 2-4px pads)
    stamp_pad(c, 38, 43, 5, 2, "coolwhite", 5)
    stamp_pad(c, 44, 44, 5, 2, "white", 6)
    stamp_pad(c, 36, 66, 6, 3, "coolwhite", 5)
    stamp_pad(c, 43, 67, 6, 3, "white", 6)
    stamp_pad(c, 39, 69, 9, 2, "teal", 5)
    c.HL(35, 72, 16, "blue", 5)

    # 4. Lush emerald moss pads on basalt ledges
    for mx, my, mw, mh, mt in (
        (17, 35, 10, 5, 4),
        (54, 36, 9, 5, 3),
        (11, 51, 8, 4, 4),
        (57, 50, 8, 4, 3),
        (27, 63, 6, 3, 4),
    ):
        stamp_pad(c, mx, my, mw, mh, "moss", mt)
        c.HL(mx + 1, my, max(2, mw - 3), "green", min(5, mt + 1))

    # 5. Towering braided banyan trunk & thick strangler roots clamping over the basalt cliff
    thick_limb(c, [(24, 34, 8), (22, 24, 7), (14, 19, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 34, 7), (36, 24, 6), (52, 21, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    # Main strangler roots snaking down the left cliff face & over the waterfall rim
    thick_limb(c, [(22, 33, 6), (18, 43, 6), (16, 56, 5), (13, 72, 6)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 34, 6), (27, 45, 5), (25, 60, 5), (22, 74, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(33, 34, 5), (34, 44, 4), (33, 57, 4), (31, 67, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(50, 26, 4), (54, 36, 4), (56, 48, 4), (60, 68, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Swaying hanging aerial roots from wide outer boughs
    draw_curved_vine(c, [(7, 25), (8, 39), (7, 52)], width=2, mat_l="cedar", mat_r="wood", lit_t=4, shd_t=1)
    draw_curved_vine(c, [(12, 27), (13, 38), (12, 48)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(12, 39))
    draw_curved_vine(c, [(67, 27), (68, 41), (67, 54)], width=2, mat_l="wood", mat_r="darkwood", lit_t=3, shd_t=1)
    draw_curved_vine(c, [(72, 25), (71, 37), (72, 47)], width=2, mat_l="moss", mat_r="foliage", lit_t=3, tuft_at=(71, 38))

    # 6. Multi-tiered emerald island banyan canopy (10 scalloped lobes)
    sculpt_tuft_lobe(c, 11, 24, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 68, 25, 10, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=112)
    sculpt_tuft_lobe(c, 27, 26, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=113)
    sculpt_tuft_lobe(c, 50, 25, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=114)

    sculpt_tuft_lobe(c, 17, 16, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 60, 17, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=116)
    sculpt_tuft_lobe(c, 38, 17, 14, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=117)

    sculpt_tuft_lobe(c, 25, 9, 11, 6, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=118)
    sculpt_tuft_lobe(c, 51, 10, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=119)
    sculpt_tuft_lobe(c, 38, 7, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=120)

    # Tropical hibiscus & orchid blooms on the mossy banyan crotch & pool bank
    draw_hibiscus(c, 21, 45, big=True)
    draw_hibiscus(c, 26, 49, big=False)
    draw_hibiscus(c, 62, 65, big=True)
    stamp_pad(c, 12, 71, 7, 4, "green", 4)
    stamp_pad(c, 63, 69, 7, 4, "foliage", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 75, 58, h=2, mat="ink", t=0)
    return c


def build_elder_shipwreck_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-elder-shipwreck-palm (80x80): Twin coconut palms & strangler roots enveloping ship bow & brass lantern."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Coral-sand & mossy jungle floor mound (x=10..68, y=60..75)
    draw_sandy_moss_island(c, 38, 68, 27, 7, seed=201)
    stamp_pad(c, 12, 65, 8, 4, "stone", 3)
    c.HL(13, 65, 5, "stone", 5)

    # 2. Rear jungle monstera/banana broad leaves behind the shipwreck hull
    for ang, ln, hw in ((-150, 16, 4.0), (-115, 15, 4.2), (-45, 16, 4.0)):
        draw_broad_banana_leaf(c, 36, 54, ang, ln, 4.5, hw, lit=False, seed=203)

    # 3. Weathered 3/4 wooden shipwreck bow hull & angled bowsprit (x=18..73, y=38..72)
    # 3/4 curved hull side planks rising toward prow on the right (x=20..62, y=47..71)
    for y in range(47, 72):
        prow_shift = int(round((71 - y) * 0.45))
        xl = 19 + max(0, (y - 60) // 2)
        xr = min(65, 53 + prow_shift)
        for x in range(xl, xr + 1):
            plank_row = (y - 47) % 4
            u = (x - xl) / max(1, xr - xl)
            if y <= 51 + (x - xl) // 8:
                # 3/4 top foredeck & gunwale rail plane!
                c.P(x, y, "floorwood" if (x // 4 + y) % 2 == 0 else "cedar", 4 if u < 0.6 else 3)
            elif plank_row == 0:
                c.P(x, y, "darkwood", 1)
            else:
                mat = "floorwood" if u < 0.45 else "wood"
                tone = 4 if u < 0.25 else 3 if u < 0.62 else 2 if u < 0.85 else 1
                c.P(x, y, mat, tone)
    # Iron hull strake & prow stempost band + dark hull breach
    c.R(34, 58, 8, 7, "darkwood", 0)
    c.HL(24, 55, 32, "kuro", 2)
    for bx in (27, 35, 43, 51):
        c.R(bx, 55, 2, 2, "steel", 4)
    thick_limb(c, [(52, 70, 4), (58, 58, 4), (64, 46, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    # Angled wooden bowsprit spar jutting top-right (x=58..74, y=39..48)
    thick_limb(c, [(56, 49, 5), (65, 44, 4), (73, 39, 3)], "floorwood", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    # Coiled hemp rigging rope on bowsprit
    c.R(62, 43, 3, 4, "straw", 4)
    c.R(68, 39, 3, 4, "yellow", 4)

    # 4. Glowing amber brass ship's lantern hanging from the bowsprit! (x=66..74, y=44..58)
    c.VL(70, 43, 4, "kuro", 2)
    c.R(68, 47, 5, 2, "rooftile", 5)  # brass cap
    c.P(69, 46, "yellow", 5)
    c.R(67, 49, 7, 6, "orange", 4)    # warm glowing lantern glass
    c.R(68, 50, 5, 4, "yellow", 5)
    c.R(69, 51, 3, 2, "cream", 6)     # hot flame core
    c.VL(67, 49, 6, "rooftile", 3)
    c.VL(73, 49, 6, "rooftile", 2)
    c.R(68, 55, 5, 2, "rooftile", 4)  # brass base

    # 5. Twin towering curved coconut palm trunks & strangler roots enveloping the hull!
    # Strangler roots clamping across the ship planks
    thick_limb(c, [(29, 46, 5), (26, 56, 4), (22, 69, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 48, 4), (39, 57, 4), (42, 70, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(45, 50, 4), (49, 60, 4), (51, 71, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Companion right-leaning coconut palm trunk -> crown at (53, 25)
    draw_palm_trunk(
        c,
        [(53, 25, 2.3), (48, 36, 2.6), (44, 48, 3.0), (43, 60, 3.4)],
        seed=211,
    )
    # Hero tall left-sweeping coconut palm trunk -> crown at (27, 17)
    draw_palm_trunk(
        c,
        [(27, 17, 2.5), (24, 30, 2.8), (26, 43, 3.2), (30, 56, 3.6), (31, 69, 4.2)],
        seed=212,
    )

    # 6. Radiating serrated 2-5px palm frond crowns + plump brown coconut clusters!
    # Right companion crown (53, 25)
    for ang, ln, dr, pl in ((-155, 17, 5, 4.0), (-25, 18, 5, 4.0), (22, 18, 7, 4.2)):
        draw_palm_frond(c, 53, 25, ang, ln, dr, pl, lit_top=False, main_mat="lawn", shd_mat="foliage", seed=221)
    draw_coconut_cluster(c, 53, 26, count=3)
    for ang, ln, dr, pl in ((-125, 18, 4, 4.2), (-78, 17, 3, 4.0), (-45, 19, 4, 4.3), (150, 17, 6, 4.0), (5, 19, 6, 4.2)):
        draw_palm_frond(c, 53, 24, ang, ln, dr, pl, lit_top=True, main_mat="green", shd_mat="foliage", seed=222)

    # Tall hero left crown (27, 17)
    for ang, ln, dr, pl in ((-160, 20, 6, 4.4), (-20, 20, 5, 4.4), (145, 19, 8, 4.5), (30, 19, 8, 4.4)):
        draw_palm_frond(c, 27, 17, ang, ln, dr, pl, lit_top=False, main_mat="lawn", shd_mat="foliage", seed=223)
    draw_coconut_cluster(c, 27, 18, count=4)
    for ang, ln, dr, pl in (
        (-138, 21, 5, 4.8),
        (-102, 18, 3, 4.4),
        (-62, 19, 3, 4.4),
        (-28, 21, 5, 4.6),
        (168, 20, 6, 4.6),
        (12, 20, 6, 4.5),
    ):
        draw_palm_frond(c, 27, 16, ang, ln, dr, pl, lit_top=True, main_mat="green", shd_mat="foliage", seed=224)

    # Foreground jungle ferns & crimson hibiscus growing on the wreck prow
    sculpt_tuft_lobe(c, 19, 66, 8, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=231)
    sculpt_tuft_lobe(c, 57, 67, 7, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=232)
    draw_hibiscus(c, 47, 53, big=True)
    draw_hibiscus(c, 22, 63, big=False)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(12, 73, 54, h=2, mat="ink", t=0)
    return c


def build_grove_coconut_jungle(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-grove-coconut-jungle (80x64): Lush overlapping stand of 4 leaning coconut palms & jungle leaves."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Grounded jungle moss & sandy hummock across 5-tile base (x=9..71, y=48..60)
    draw_sandy_moss_island(c, 40, 55, 29, 5, seed=301)

    # 2. Rear undergrowth jungle broad leaves & shaded fern lobes
    sculpt_tuft_lobe(c, 25, 49, 10, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=302)
    sculpt_tuft_lobe(c, 54, 49, 10, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=303)
    draw_broad_banana_leaf(c, 18, 52, -155, 13, 4.0, 3.6, lit=True, seed=304)
    draw_broad_banana_leaf(c, 62, 52, -25, 13, 4.0, 3.6, lit=True, seed=305)

    # 3. Four leaning ringed coconut palm trunks (staggered Y-bases & crown heights!)
    # Palm 1 (back-left, leaning far left): base (24, 53) -> crown (15, 23)
    draw_palm_trunk(c, [(15, 23, 2.0), (18, 34, 2.3), (22, 44, 2.6), (24, 53, 3.0)], seed=311)
    # Palm 4 (back-right, leaning far right): base (56, 54) -> crown (65, 24)
    draw_palm_trunk(c, [(65, 24, 2.0), (62, 35, 2.3), (58, 45, 2.6), (56, 54, 3.0)], seed=312)
    # Palm 2 (front-left hero tall): base (35, 57) -> crown (30, 14)
    draw_palm_trunk(c, [(30, 14, 2.3), (29, 27, 2.6), (32, 42, 3.0), (35, 57, 3.5)], seed=313)
    # Palm 3 (front-right tall): base (46, 58) -> crown (50, 17)
    draw_palm_trunk(c, [(50, 17, 2.2), (50, 30, 2.5), (48, 44, 2.9), (46, 58, 3.4)], seed=314)

    # 4. Outer flanking palm crowns first (15, 23) & (65, 24)
    for cx_p, cy_p, sd in ((15, 23, 321), (65, 24, 322)):
        for ang, ln, dr, pl in ((-162, 13, 5, 3.4), (-18, 13, 5, 3.4), (150, 13, 6, 3.4), (28, 13, 6, 3.4)):
            draw_palm_frond(c, cx_p, cy_p, ang, ln, dr, pl, lit_top=False, main_mat="lawn", shd_mat="foliage", seed=sd)
        draw_coconut_cluster(c, cx_p, cy_p + 1, count=2)
        for ang, ln, dr, pl in ((-135, 14, 4, 3.6), (-85, 13, 3, 3.5), (-42, 14, 4, 3.6), (172, 13, 5, 3.5), (8, 13, 5, 3.5)):
            draw_palm_frond(c, cx_p, cy_p - 1, ang, ln, dr, pl, lit_top=True, main_mat="green", shd_mat="foliage", seed=sd + 5)

    # 5. Central tall palm crowns (30, 14) & (50, 17) overlapping above!
    for cx_p, cy_p, sd in ((50, 17, 331), (30, 14, 335)):
        for ang, ln, dr, pl in ((-158, 16, 5, 4.0), (-22, 16, 5, 4.0), (148, 15, 7, 4.0), (32, 15, 7, 4.0)):
            draw_palm_frond(c, cx_p, cy_p, ang, ln, dr, pl, lit_top=False, main_mat="lawn", shd_mat="foliage", seed=sd)
        draw_coconut_cluster(c, cx_p, cy_p + 1, count=3)
        for ang, ln, dr, pl in ((-135, 17, 4, 4.2), (-95, 14, 2.5, 3.8), (-55, 15, 3, 4.0), (-25, 17, 4, 4.2), (170, 16, 5, 4.0), (10, 16, 5, 4.0)):
            draw_palm_frond(c, cx_p, cy_p - 1, ang, ln, dr, pl, lit_top=True, main_mat="green", shd_mat="foliage", seed=sd + 3)

    # 6. Lush foreground jungle monstera/taro clusters & red hibiscus blooms at base
    sculpt_tuft_lobe(c, 16, 53, 8, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=341)
    sculpt_tuft_lobe(c, 40, 54, 9, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=342)
    sculpt_tuft_lobe(c, 63, 53, 8, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=343)
    draw_hibiscus(c, 22, 52, big=True)
    draw_hibiscus(c, 44, 53, big=False)
    draw_hibiscus(c, 58, 52, big=True)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 58, h=2, mat="ink", t=0)
    return c


def build_arch_mangrove_hibiscus(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-arch-mangrove-hibiscus (80x64): Walkable 3/4 mangrove & hibiscus arch (clear x=24..55, y>=28)."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Left & right damp lagoon stone & shallow teal water bases (strictly outside x=24..55!)
    for bx0, bx1, sd in ((3, 23, 401), (56, 76, 402)):
        for y in range(52, 60):
            for x in range(bx0 + 1, bx1):
                c.P(x, y, "blue" if (x + y) % 3 == 0 else "teal", 4 if y < 56 else 3)
        c.HL(bx0 + 3, 54, 6, "coolwhite", 5)
        stamp_pad(c, bx0 + 1, 56, 7, 4, "stone", 3)
        c.HL(bx0 + 2, 56, 4, "stone", 4)
        stamp_pad(c, bx1 - 8, 57, 7, 3, "flagstone", 3)

    # 2. Tangled 3/4 arching mangrove stilt-root side columns (distinct left vs right geometry!)
    # Left pillar (x=4..22, y=18..58)
    thick_limb(c, [(13, 18, 6), (12, 30, 6), (11, 43, 5), (7, 57, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(15, 28, 4), (19, 41, 4), (20, 56, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(10, 35, 3), (5, 46, 3), (5, 56, 3)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(13, 39, 3), (14, 57, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Right pillar (x=57..75, y=18..58) — non-mirrored asymmetric root braid
    thick_limb(c, [(65, 19, 6), (67, 31, 6), (69, 44, 5), (73, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(63, 26, 4), (59, 39, 4), (59, 56, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(67, 36, 3), (64, 48, 3), (65, 57, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(70, 34, 3), (74, 46, 3), (75, 55, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Overhead intertwined mangrove arch boughs spanning cleanly above y=28 (y=9..23)
    thick_limb(
        c,
        [(13, 21, 6), (22, 14, 5), (39, 11, 5), (57, 14, 5), (66, 21, 6)],
        "cedar",
        "wood",
        "darkwood",
        lit_t=5,
        mid_t=3,
        shd_t=1,
        horiz=True,
    )
    thick_limb(
        c,
        [(16, 24, 4), (27, 18, 4), (42, 16, 4), (54, 19, 4), (63, 24, 4)],
        "wood",
        "wood",
        "darkwood",
        lit_t=4,
        mid_t=2,
        shd_t=1,
        horiz=True,
    )

    # 4. Lush emerald jungle foliage lobes along the upper arch & outer shoulders
    sculpt_tuft_lobe(c, 13, 22, 9, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=411)
    sculpt_tuft_lobe(c, 66, 23, 9, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=412)
    sculpt_tuft_lobe(c, 11, 35, 7, 6, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=413)
    sculpt_tuft_lobe(c, 68, 36, 7, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=414)

    # Upper arch bridge canopy lobes (kept strictly within y <= 26!)
    sculpt_tuft_lobe(c, 22, 14, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=415)
    sculpt_tuft_lobe(c, 57, 15, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=416)
    sculpt_tuft_lobe(c, 33, 12, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=417)
    sculpt_tuft_lobe(c, 47, 13, 9, 6, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=418)
    sculpt_tuft_lobe(c, 40, 9, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=419)

    # Outer hanging vines on the left & right pillars (x <= 21 and x >= 58) + short top vine tassels (y <= 26)
    draw_curved_vine(c, [(6, 28), (5, 38), (6, 48)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(5, 40))
    draw_curved_vine(c, [(19, 25), (20, 34), (19, 43)], width=2, mat_l="green", mat_r="foliage", lit_t=4)
    draw_curved_vine(c, [(60, 25), (59, 34), (60, 42)], width=2, mat_l="moss", mat_r="foliage", lit_t=3)
    draw_curved_vine(c, [(73, 29), (74, 39), (73, 49)], width=2, mat_l="moss", mat_r="foliage", lit_t=3, tuft_at=(73, 41))
    stamp_pad(c, 28, 22, 4, 4, "moss", 4)
    stamp_pad(c, 48, 22, 4, 4, "green", 4)

    # 5. Vibrant crimson hibiscus blooms framing the tropical arch!
    for hx, hy, bg in (
        (13, 19, True),
        (24, 13, True),
        (36, 11, True),
        (45, 14, False),
        (55, 14, True),
        (65, 21, True),
        (10, 34, True),
        (69, 36, False),
    ):
        draw_hibiscus(c, hx, hy, big=bg)

    # Strictly clear open 2-tile center walkway BEFORE & AFTER selout (`x=24..55, y>=28`)
    c.R(24, 28, 32, 36, None)
    cleanup_confetti_and_selout(c)
    c.foot_shadow(4, 59, 19, h=2, mat="ink", t=0)
    c.foot_shadow(57, 59, 19, h=2, mat="ink", t=0)
    c.R(24, 28, 32, 36, None)

    for yy in range(28, 64):
        for xx in range(24, 56):
            assert not c.on(xx, yy), f"Walkway violation at ({xx},{yy})"
    return c


def build_tree_coconut_lean(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-tree-coconut-lean (64x64): Iconic 3/4 trade-wind curved coconut palm with brown coconuts."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Coral-sand & mossy beach hummock across bottom cells (x=10..53, y=50..60)
    draw_sandy_moss_island(c, 28, 55, 19, 5, seed=501)
    stamp_pad(c, 42, 53, 8, 4, "stone", 4)
    c.HL(43, 53, 5, "cream", 5)  # coral limestone accent rock
    # Lush coastal fern tufts at trunk base (spanning left & right lower quadrants so 4x4 mask is balanced)
    sculpt_tuft_lobe(c, 15, 52, 7, 4, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=502)
    sculpt_tuft_lobe(c, 37, 53, 7, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=503)

    # 2. Trade-wind C-curved ringed coconut palm trunk: base (22, 55) -> sweep left (19, 41) -> lean right crown (35, 20)
    draw_palm_trunk(
        c,
        [(35, 20, 2.3), (28, 30, 2.6), (21, 42, 3.0), (23, 55, 3.8)],
        seed=510,
    )
    # Climbing emerald epiphyte vinepad on mid trunk (occupies mid cells naturally)
    stamp_pad(c, 19, 39, 5, 4, "green", 4)
    stamp_pad(c, 20, 41, 4, 3, "foliage", 2)

    # 3. Shaded rear palm fronds (radiating into all 4 upper/mid cells)
    rear_fronds = (
        (-162, 22, 7, 4.4),
        (-20, 21, 6, 4.4),
        (146, 22, 9, 4.5),
        (32, 21, 9, 4.4),
    )
    for ang, ln, dr, pl in rear_fronds:
        draw_palm_frond(c, 35, 20, ang, ln, dr, pl, lit_top=False, main_mat="lawn", shd_mat="foliage", seed=521)

    # 4. Plump brown coconuts tucked directly beneath the crown heart
    draw_coconut_cluster(c, 35, 21, count=4)

    # 5. Sunlit arching upper & lateral serrated 2-5px emerald palm fronds
    lit_fronds = (
        (-138, 22, 5, 4.8),
        (-102, 17, 3, 4.3),
        (-62, 18, 3, 4.3),
        (-28, 21, 5, 4.6),
        (168, 23, 7, 4.6),
        (12, 21, 7, 4.6),
    )
    for ang, ln, dr, pl in lit_fronds:
        draw_palm_frond(c, 35, 19, ang, ln, dr, pl, lit_top=True, main_mat="green", shd_mat="foliage", seed=525)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 40, h=2, mat="ink", t=0)
    return c


def build_tree_mangrove_stilts(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-tree-mangrove-stilts (64x64): Coastal mangrove perched on arching stilt roots over shallow blue water."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Shallow 3/4 azure-turquoise lagoon water pool across bottom (x=6..57, y=47..60)
    for y in range(47, 61):
        ry_n = (y - 53.5) / 7.2
        span = int(round(26 * math.sqrt(max(0.0, 1.0 - ry_n * ry_n * 0.88))))
        for x in range(32 - span, 32 + span + 1):
            bx, by = x // 3, y // 2
            v = h32(bx, by, 601) % 4
            if abs(y - 53) <= 2 and abs(x - 30) <= 10:
                c.P(x, y, "blue", 3 if v != 0 else 2)  # shadow under root cage
            elif y < 51:
                c.P(x, y, "teal" if v < 2 else "blue", 4)
            elif y < 57:
                c.P(x, y, "blue", 4 if v != 0 else 5)
            else:
                c.P(x, y, "blue", 2 if y >= 59 else 3)

    # 2. Rear stilt root arches stepping into shallow blue water (leaving open blue water gaps!)
    thick_limb(c, [(28, 37, 3), (20, 43, 3), (14, 53, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(35, 37, 3), (44, 43, 3), (50, 53, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(31, 39, 3), (27, 47, 3), (26, 55, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Forked mangrove trunk & lateral boughs (x=22..42, y=22..39)
    thick_limb(c, [(31, 38, 6), (30, 29, 5), (20, 22, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(33, 37, 5), (35, 29, 5), (45, 23, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # 4. Foreground arching spider-like stilt roots plunging into lagoon water!
    thick_limb(c, [(29, 36, 4), (18, 41, 4), (11, 49, 3), (10, 56, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(30, 38, 4), (22, 45, 3), (19, 57, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(33, 38, 4), (35, 47, 3), (36, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 36, 4), (45, 42, 4), (52, 50, 3), (53, 56, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(41, 43, 3), (44, 57, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Crisp coolwhite/blue water ripple rings around submerged stilt toes!
    for rx, ry in ((9, 56), (18, 57), (25, 55), (35, 58), (43, 57), (52, 56)):
        c.HL(rx - 1, ry + 1, 5, "coolwhite", 5)
        c.HL(rx, ry + 2, 4, "blue", 5)

    # Hanging green mangrove propagules (torpedo seed pods) under outer limbs
    for px, py in ((13, 27), (23, 29), (42, 29), (51, 28)):
        c.VL(px, py, 5, "green", 4)
        c.VL(px + 1, py + 1, 5, "foliage", 2)

    # 5. Multi-tiered glossy emerald mangrove canopy (7 scalloped 2-5px tuft lobes)
    sculpt_tuft_lobe(c, 13, 22, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=611)
    sculpt_tuft_lobe(c, 50, 23, 9, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=612)
    sculpt_tuft_lobe(c, 31, 24, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=613)

    sculpt_tuft_lobe(c, 20, 14, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=614)
    sculpt_tuft_lobe(c, 43, 15, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=615)
    sculpt_tuft_lobe(c, 32, 15, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=616)
    sculpt_tuft_lobe(c, 31, 8, 10, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=617)

    cleanup_confetti_and_selout(c)
    return c


def build_tree_jungle_banana(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-tree-jungle-banana (48x64): Broad-bladed tropical banana palm bearing a bright yellow banana bunch."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Damp jungle soil & mossy root clump (x=8..39, y=52..60) + small side sucker shoot
    draw_sandy_moss_island(c, 24, 56, 14, 4, seed=701)
    sculpt_tuft_lobe(c, 13, 53, 6, 4, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=702)
    sculpt_tuft_lobe(c, 34, 54, 6, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=703)

    # 2. Fibrous green-and-tan sheathed banana pseudostem (x=20..28, y=24..56)
    for y in range(24, 57):
        flare = 1 if y > 47 else 0
        xl, xr = 21 - flare, 27 + flare
        span = max(1, xr - xl)
        sheath = (y // 4) % 3
        for x in range(xl, xr + 1):
            u = (x - xl) / span
            if u < 0.30:
                c.P(x, y, "midori" if sheath != 0 else "moss", 5 if u < 0.16 else 4)
            elif u < 0.62:
                c.P(x, y, "moss" if sheath != 1 else "cedar", 3)
            elif u < 0.85:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1)
    # Young side pup shoot at right base
    draw_broad_banana_leaf(c, 30, 50, -35, 11, 3.0, 2.8, lit=True, seed=705)

    # 3. Rear shaded broad banana paddles (spanning all 3 horizontal columns!)
    for ang, ln, dr, hw, sd in (
        (-152, 19, 6.0, 4.4, 711),
        (-28, 19, 6.0, 4.4, 712),
        (152, 18, 8.0, 4.2, 713),
        (28, 18, 8.0, 4.2, 714),
    ):
        draw_broad_banana_leaf(c, 24, 24, ang, ln, dr, hw, lit=False, seed=sd)

    # 4. Prominent curved bright yellow banana bunch + drooping crimson flower bell! (x=13..22, y=26..42)
    thick_limb(c, [(22, 25, 3), (18, 28, 3), (17, 38, 2)], "moss", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    # Three stacked hands of bright yellow/orange bananas
    for hand_y, hx0 in ((28, 14), (31, 13), (34, 14)):
        for k in range(4):
            bx = hx0 + k * 2
            c.VL(bx, hand_y, 4, "yellow", 5 if k < 2 else 4)
            c.P(bx + 1, hand_y + 1, "orange", 4 if k < 2 else 3)
            c.P(bx, hand_y + 3, "orange", 3)
    # Drooping crimson-purple banana blossom heart below the bunch
    c.R(16, 39, 3, 4, "red", 3)
    c.P(16, 39, "pink", 4)
    c.P(18, 41, "maple", 1)
    c.P(17, 43, "red", 2)

    # 5. Sunlit upper & sweeping lateral wind-split broad banana paddles
    for ang, ln, dr, hw, sd in (
        (-132, 20, 4.5, 4.8, 721),
        (-92, 17, 2.5, 4.5, 722),
        (-52, 19, 4.0, 4.8, 723),
        (170, 19, 6.5, 4.6, 724),
        (10, 19, 6.5, 4.6, 725),
    ):
        draw_broad_banana_leaf(c, 24, 22, ang, ln, dr, hw, lit=True, seed=sd)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 59, 28, h=2, mat="ink", t=0)
    return c


def build_tree_island_banyan(ramps: PaletteRamps) -> MaterialCanvas:
    """pi-w04-tree-island-banyan (64x64): Broad 3/4 multi-tiered emerald jungle banyan with hanging aerial roots."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear shaded banyan bough pockets & horizontal lateral limbs
    sculpt_tuft_lobe(c, 16, 24, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=801)
    sculpt_tuft_lobe(c, 48, 25, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=802)
    thick_limb(c, [(28, 30, 5), (18, 26, 4), (10, 26, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 30, 5), (46, 27, 4), (54, 27, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    # 2. Mossy volcanic basalt root rocks at base (x=14..50, y=49..58)
    stamp_pad(c, 16, 51, 11, 6, "stone", 3)
    c.HL(17, 51, 7, "stone", 4)
    stamp_pad(c, 37, 52, 11, 6, "flagstone", 2)
    stamp_pad(c, 17, 50, 7, 3, "moss", 4)
    stamp_pad(c, 39, 51, 6, 3, "moss", 3)

    # 3. Braided island banyan trunk & sweeping buttress roots (x=13..51, y=28..59)
    thick_limb(c, [(28, 32, 6), (25, 44, 6), (19, 54, 5), (14, 58, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 31, 6), (31, 45, 5), (30, 58, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 32, 6), (39, 44, 6), (45, 54, 5), (49, 58, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    c.R(23, 51, 5, 7, "darkwood", 0)
    c.R(35, 51, 5, 7, "darkwood", 0)

    # Outer grounded aerial prop-root columns + swaying young aerial root tendrils
    thick_limb(c, [(11, 26, 3), (12, 39, 3), (10, 56, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(53, 27, 3), (52, 40, 3), (54, 56, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    draw_curved_vine(c, [(6, 25), (7, 34), (6, 43)], width=2, mat_l="cedar", mat_r="wood", lit_t=4, shd_t=1)
    draw_curved_vine(c, [(17, 27), (18, 36), (17, 44)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(17, 36))
    draw_curved_vine(c, [(46, 28), (45, 37), (46, 45)], width=2, mat_l="moss", mat_r="foliage", lit_t=3, tuft_at=(45, 37))
    draw_curved_vine(c, [(58, 26), (57, 35), (58, 43)], width=2, mat_l="wood", mat_r="darkwood", lit_t=3, shd_t=1)

    # Root-pocket emerald jungle ferns
    sculpt_tuft_lobe(c, 24, 55, 6, 4, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=805)
    sculpt_tuft_lobe(c, 39, 56, 6, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=806)

    # 4. Multi-tiered scalloped 3/4 emerald banyan crown (9 distinct tuft lobes)
    sculpt_tuft_lobe(c, 11, 21, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=811)
    sculpt_tuft_lobe(c, 53, 22, 9, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=812)
    sculpt_tuft_lobe(c, 25, 23, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=813)
    sculpt_tuft_lobe(c, 39, 23, 9, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=814)

    sculpt_tuft_lobe(c, 18, 14, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=815)
    sculpt_tuft_lobe(c, 45, 15, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=816)
    sculpt_tuft_lobe(c, 32, 15, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=817)

    sculpt_tuft_lobe(c, 25, 8, 9, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=818)
    sculpt_tuft_lobe(c, 38, 9, 9, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=819)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 57, 8, h=2, mat="ink", t=0)
    c.foot_shadow(49, 57, 8, h=2, mat="ink", t=0)
    c.foot_shadow(13, 59, 38, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "pi-w04-elder-lagoon-waterfall-banyan": build_elder_lagoon_waterfall_banyan,
        "pi-w04-elder-shipwreck-palm": build_elder_shipwreck_palm,
        "pi-w04-grove-coconut-jungle": build_grove_coconut_jungle,
        "pi-w04-arch-mangrove-hibiscus": build_arch_mangrove_hibiscus,
        "pi-w04-tree-coconut-lean": build_tree_coconut_lean,
        "pi-w04-tree-mangrove-stilts": build_tree_mangrove_stilts,
        "pi-w04-tree-jungle-banana": build_tree_jungle_banana,
        "pi-w04-tree-island-banyan": build_tree_island_banyan,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
