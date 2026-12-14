#!/usr/bin/env python3
"""FM05 fm05_b07 generator: Apple Basket Stump, Redcap Fungi Ring, Firefly Cattails, Waystone Lantern & Cairn Milestone.

Sprites (5):
  - fm-w05-craft-apple-basket-stump (32x32, 2x2, formClass=B)
  - fm-w05-fungi-redcap-ring        (32x32, 2x2, formClass=A)
  - fm-w05-fauna-firefly-cattails   (32x32, 2x2, formClass=A)  [bright yellow fireflies hook]
  - fm-w05-ruin-waystone-lantern    (32x48, 2x3, formClass=B)  [vivid orange/yellow lantern flame hook]
  - fm-w05-rock-cairn-milestone     (32x32, 2x2, formClass=B)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2x2 chamfered cluster block."""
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
    """Sculpt a curved 2-5px 3D stem, root, or brace with 45-deg top-left lighting."""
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
                if frac <= 0.34:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_stone_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    warm_mat: str | None = None,
    tt: int = 5,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a flat-topped 3/4 stone slab with clear horizontal top plane, bevel, and shaded front."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 10) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            m_cur = warm_mat if (warm_mat and h32(wx // 3, wy // 2, seed + 5) % 4 == 0) else mat
            tb = min(c.ramp_len(m_cur) - 2, tt)
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 11, scale=3, amt=0.30)
            c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))
    if w >= 5 and top_h >= 2:
        stamp_pad(c, x + 1, y + 1, max(2, (w * 2) // 5), max(2, top_h // 2), mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), mat, hi)
    for dy in range(front_h):
        inset = 1 if (dy == front_h - 1 and w >= 6) else 0
        bt = sh if dy == front_h - 1 else ft
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + top_h + dy
            bias = -1 if dx >= (w * 2) // 3 else 0
            m_cur = warm_mat if (warm_mat and h32(wx // 4, wy // 2, seed + 19) % 4 == 0) else mat
            tb = max(0, min(c.ramp_len(m_cur) - 2, bt + bias))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 29, scale=3, amt=0.30)
            c.P(wx, wy, m_cur, max(0, min(c.ramp_len(m_cur) - 1, t)))


def paint_moss_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a thick 3/4 velvet moss/grass cushion."""
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            mat = "foliage" if (h32(wx // 3, wy // 2, seed) % 3 == 0) else "moss"
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 2)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 13, scale=3, amt=0.30)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, "moss", 5)


def paint_apple_34(c: MaterialCanvas, x: int, y: int, *, gold: bool = False) -> None:
    """Paint a glossy 4x4 3/4 ripe red or golden orchard apple."""
    if gold:
        c.HL(x + 1, y, 2, "yellow", 5)
        c.P(x, y + 1, "yellow", 5)
        c.P(x + 1, y + 1, "white", 6)
        c.HL(x + 2, y + 1, 2, "yellow", 4)
        c.HL(x, y + 2, 2, "yellow", 4)
        c.HL(x + 2, y + 2, 2, "orange", 3)
        c.HL(x + 1, y + 3, 2, "orange", 2)
    else:
        c.HL(x + 1, y, 2, "red", 4)
        c.P(x, y + 1, "red", 4)
        c.P(x + 1, y + 1, "cream", 6)
        c.HL(x + 2, y + 1, 2, "red", 3)
        c.HL(x, y + 2, 2, "red", 3)
        c.HL(x + 2, y + 2, 2, "maple", 3)
        c.HL(x + 1, y + 3, 2, "red", 1)


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque shadow modulated across ink/pavement tones."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 4 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("ink", 1) if band == 1 else ("pavement", 0))
                c.P(px, py, mat, tone)


def polish_canvas(c: MaterialCanvas) -> None:
    """Remove 1px isolated confetti and apply directional bottom-right sel-out."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None:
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
    cy_mid = c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in ("ink", "yellow", "orange"):
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if dn_e or (rt_e and not up_e and y >= cy_mid):
                floor_t = 1 if (x // 3) % 2 == 0 else 0
                c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))


def build_craft_apple_basket_stump(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-craft-apple-basket-stump (32x32): 3/4 woven wicker basket overflowing with red & gold apples beside stump."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Left-rear low 3/4 orchard wood stump (x=2..17, y=7..24) with clear horizontal heartwood top plane
    for y in range(10, 24):
        flare = max(0, (y - 18)) // 2
        xl, xr = 4 - flare, 16 + flare
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            if fx < 0.30:
                c.P(x, y, "cedar", 4)
            elif fx < 0.68:
                c.P(x, y, "wood", 3 if (x + y) // 2 % 2 == 0 else 2)
            else:
                c.P(x, y, "darkwood", 1)

    # Stump 3/4 horizontal heartwood top plane (y=7..12)
    for y in range(7, 13):
        for x in range(4, 17):
            dx = (x - 10.0) / 6.4
            dy = (y - 9.5) / 2.8
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.76:
                    c.P(x, y, "straw" if dy > 0.2 else "wood", 5 if dy > 0.2 else 3)
                elif 0.30 <= d <= 0.55:
                    c.P(x, y, "cha", 5)
                else:
                    c.P(x, y, "straw", 5 if dx < 0 else 4)

    paint_moss_pad(c, 3, 18, 6, 4, seed=19)
    # Ripe red apple + green leaf perched on the stump top plane!
    c.HL(9, 4, 3, "green", 4)
    paint_apple_34(c, 7, 5, gold=False)

    # 2. Right-foreground 3/4 cylindrical woven wicker basket (x=11..29, y=14..28)
    for y in range(17, 28):
        inset = 1 if y >= 25 else 0
        xl, xr = 12 + inset, 28 - inset
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            weave = ((x // 2) + (y // 2)) % 2 == 0
            mat = "cha" if weave else "floorwood"
            if fx < 0.32:
                tone = 6 if mat == "cha" else 5
            elif fx < 0.70:
                tone = 5 if mat == "cha" else 3
            else:
                tone = 3 if mat == "cha" else 1
            c.P(x, y, mat, tone)

    # Overflowing mound of glossy red & gold orchard apples + fresh leaves inside basket top (y=10..17)
    paint_apple_34(c, 15, 10, gold=False)
    paint_apple_34(c, 20, 10, gold=True)
    c.R(18, 9, 3, 2, "green", 5)
    paint_apple_34(c, 12, 12, gold=True)
    paint_apple_34(c, 17, 12, gold=False)
    paint_apple_34(c, 23, 12, gold=False)
    paint_apple_34(c, 15, 14, gold=True)
    paint_apple_34(c, 20, 14, gold=False)
    c.R(25, 13, 3, 2, "foliage", 5)

    # Thick braided 3/4 front wicker rim curving under the apple heap + side loop handles
    for x in range(11, 30):
        ry = 16 + (1 if 15 <= x <= 25 else 0)
        c.P(x, ry, "straw", 5 if x < 23 else 4)
        c.P(x, ry + 1, "cha", 4 if x < 23 else 2)
    c.R(10, 17, 2, 3, "cha", 5)
    c.R(28, 17, 2, 3, "cha", 3)

    # Spilled golden apple & grass tuft on meadow ground at front-left
    paint_moss_pad(c, 5, 23, 7, 4, seed=37)
    paint_apple_34(c, 7, 23, gold=True)

    polish_canvas(c)
    clustered_foot_shadow(c, 3, 24, 9, h=2, seed=3)
    clustered_foot_shadow(c, 6, 27, 23, h=2, seed=8)
    return c


def paint_toadstool_34(
    c: MaterialCanvas,
    cx: int,
    cap_y: int,
    rx: int,
    cap_h: int,
    stem_h: int,
    *,
    spots: tuple[tuple[int, int, int, int], ...],
) -> None:
    """Sculpt one plump 3/4 red-capped white-spotted toadstool with cream stalk & gill shadow."""
    # 1. Sturdy shaded 3/4 cream/kinari stalk
    sw = max(3, rx - 2)
    sx0 = cx - sw // 2
    sy0 = cap_y + cap_h - 1
    for dy in range(stem_h):
        flare = 1 if dy >= stem_h - 2 else 0
        for dx in range(-flare, sw + flare):
            fx = (dx + flare) / max(1, sw + flare * 2 - 1)
            if dy <= 1:
                # Under-cap gill cast shadow!
                c.P(sx0 + dx, sy0 + dy, "kinari", 2 if fx < 0.5 else 1)
            elif fx < 0.36:
                c.P(sx0 + dx, sy0 + dy, "cream", 6)
            elif fx < 0.72:
                c.P(sx0 + dx, sy0 + dy, "cream", 4)
            else:
                c.P(sx0 + dx, sy0 + dy, "kinari", 2)

    # 2. Plump 3/4 red Amanita dome cap (sunlit top-left red/pink, shaded right/bottom maple)
    for dy in range(cap_h):
        ny = (dy - cap_h * 0.58) / max(1.0, cap_h * 0.62)
        span = rx if dy >= cap_h - 2 else max(2, int(round(rx * math.sqrt(max(0.08, 1.0 - ny * ny * 0.85)))))
        if dy == cap_h - 1:
            span = max(2, rx - 1)
        for dx in range(-span, span + 1):
            nx = dx / max(1.0, float(rx))
            lit = -0.58 * nx - 0.74 * (dy / max(1.0, float(cap_h - 1)) - 0.45)
            if dy == cap_h - 1:
                c.P(cx + dx, cap_y + dy, "maple", 2 if nx < 0.2 else 1)
            elif lit > 0.34:
                c.P(cx + dx, cap_y + dy, "red", 5)
            elif lit > 0.02:
                c.P(cx + dx, cap_y + dy, "red", 4)
            elif lit > -0.32:
                c.P(cx + dx, cap_y + dy, "red", 3)
            else:
                c.P(cx + dx, cap_y + dy, "maple", 3 if nx < 0.6 else 2)

    # 3. Foreshortened >=2x2 white/cream cap spots
    for ox, oy, sw_s, sh_s in spots:
        for dy in range(sh_s):
            for dx in range(sw_s):
                px, py = cx + ox + dx, cap_y + oy + dy
                if c.on(px, py):
                    bright = (ox + dx) <= 1 and (oy + dy) < cap_h - 2
                    c.P(px, py, "white" if bright else "cream", 6 if bright else 4)


def build_fungi_redcap_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-fungi-redcap-ring (32x32): 3/4 trio of red-capped white-spotted toadstools in green grass."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Rear meadow grass tufts & mossy fairy-ring cushion
    for gx, gy, gw, gh, mat, t in (
        (3, 18, 9, 6, "foliage", 3),
        (13, 17, 10, 6, "green", 3),
        (21, 19, 8, 6, "foliage", 2),
    ):
        stamp_pad(c, gx, gy, gw, gh, mat, t)
    paint_moss_pad(c, 4, 21, 24, 6, seed=23)

    # 2. Asymmetric trio of charming 3/4 red-capped white-spotted toadstools
    # Hero left-upper toadstool
    paint_toadstool_34(
        c, 11, 5, rx=7, cap_h=9, stem_h=11,
        spots=((-5, 3, 3, 2), (-1, 1, 3, 2), (2, 4, 3, 2)),
    )
    # Companion right toadstool
    paint_toadstool_34(
        c, 23, 10, rx=5, cap_h=7, stem_h=9,
        spots=((-3, 2, 2, 2), (1, 3, 2, 2)),
    )
    # Cute small foreground button toadstool
    paint_toadstool_34(
        c, 15, 18, rx=4, cap_h=5, stem_h=5,
        spots=((-2, 1, 2, 2), (1, 2, 2, 2)),
    )

    # 3. Foreground sunlit grass blades & tiny yellow buttercup embracing toadstool stems
    for bx, by, bh in ((5, 22, 5), (8, 23, 5), (19, 23, 5), (26, 22, 5)):
        c.R(bx, by, 2, bh, "green", 5 if bx < 18 else 4)
        c.VL(bx + 1, by + 1, bh - 1, "foliage", 3)
    c.R(6, 24, 3, 2, "yellow", 5)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 27, 24, h=2, seed=5)
    return c


def draw_reed_blade(c: MaterialCanvas, pts: list[tuple[int, int, int]], mat: str, lit: int, mid: int, shd: int) -> None:
    """Paint a curving 2-4px wide 3/4 cattail reed blade [(y, x, w), ...]."""
    for py, px, bw in pts:
        c.P(px, py, mat, lit)
        if bw == 2:
            c.P(px + 1, py, mat, mid)
        elif bw >= 3:
            c.P(px + 1, py, mat, mid)
            c.HL(px + 2, py, bw - 2, mat, shd)


def draw_cattail_head(c: MaterialCanvas, x: int, y_top: int, head_h: int, y_base: int, *, w: int = 3) -> None:
    """Paint a 3/4 cylindrical brown velvet cattail spike + straw tip + 2px stalk."""
    c.VL(x + 1, y_top - 2, 2, "straw", 5)
    for py in range(y_top + head_h, y_base + 1):
        c.P(x + 1, py, "foliage", 4)
        c.P(x + 2, py, "foliage", 2)
    for dy in range(head_h):
        py = y_top + dy
        c.P(x, py, "cedar", 5 if dy < 3 else 4)
        c.P(x + 1, py, "wood", 4 if dy < head_h - 1 else 3)
        if w >= 3:
            c.P(x + 2, py, "darkwood", 2 if dy < head_h - 1 else 1)


def paint_firefly_glow(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a warm glowing firefly (2x2 bright yellow core + warm yellow/orange halo, zero 1px speckle)."""
    c.R(x, y, 4, 3, "orange", 4)
    c.R(x, y, 3, 2, "yellow", 4)
    c.R(x + 1, y, 2, 2, "yellow", 5)


def build_fauna_firefly_cattails(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-fauna-firefly-cattails (32x32): 3/4 evening creekside cattail reeds twinkling with golden fireflies."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Back cool-teal & deep-green evening reed blades
    for bl in (
        [(8, 5, 2), (9, 6, 2), (10, 6, 3), (11, 7, 3), (12, 7, 3), (13, 8, 3), (14, 8, 3), (15, 9, 3), (16, 9, 3), (17, 10, 3), (18, 10, 3), (19, 10, 3), (20, 10, 3), (21, 10, 3)],
        [(6, 15, 2), (7, 15, 2), (8, 15, 3), (9, 15, 3), (10, 15, 3), (11, 15, 3), (12, 14, 3), (13, 14, 3), (14, 14, 3), (15, 14, 3), (16, 14, 3), (17, 14, 3), (18, 14, 3), (19, 14, 3), (20, 14, 3), (21, 14, 3)],
        [(9, 25, 2), (10, 24, 3), (11, 24, 3), (12, 23, 3), (13, 23, 3), (14, 22, 3), (15, 22, 3), (16, 21, 3), (17, 21, 3), (18, 21, 3), (19, 20, 3), (20, 20, 3), (21, 20, 3)],
    ):
        draw_reed_blade(c, bl, "teal", 4, 3, 1)

    # 2. Mid-foreground lush green sword-blades & 3 staggered 3/4 cattail spikes
    for bl in (
        [(12, 3, 2), (13, 4, 3), (14, 5, 3), (15, 6, 3), (16, 6, 3), (17, 7, 3), (18, 7, 3), (19, 8, 3), (20, 8, 3), (21, 9, 3), (22, 9, 3)],
        [(5, 11, 2), (6, 11, 3), (7, 11, 3), (8, 11, 3), (9, 12, 3), (10, 12, 3), (11, 12, 3), (12, 12, 3), (13, 12, 3), (14, 12, 3), (15, 12, 3), (16, 12, 3), (17, 12, 3), (18, 12, 3), (19, 12, 3), (20, 12, 3), (21, 12, 3), (22, 12, 3)],
        [(6, 19, 2), (7, 19, 3), (8, 18, 3), (9, 18, 3), (10, 18, 3), (11, 18, 3), (12, 17, 3), (13, 17, 3), (14, 17, 3), (15, 17, 3), (16, 17, 3), (17, 17, 3), (18, 17, 3), (19, 17, 3), (20, 17, 3), (21, 17, 3), (22, 17, 3)],
        [(13, 27, 2), (14, 26, 3), (15, 25, 3), (16, 24, 3), (17, 24, 3), (18, 23, 3), (19, 23, 3), (20, 22, 3), (21, 22, 3), (22, 22, 3)],
    ):
        draw_reed_blade(c, bl, "foliage", 5, 4, 2)

    draw_cattail_head(c, 8, 7, 7, 22, w=3)
    draw_cattail_head(c, 15, 5, 8, 22, w=3)
    draw_cattail_head(c, 21, 10, 6, 22, w=3)

    # 3. Damp creekside pebbles, moss & shimmering evening water edge at base
    c.R(5, 23, 22, 4, "blue", 2)
    c.HL(8, 25, 6, "blue", 4)
    c.HL(18, 25, 5, "yellow", 4)  # firefly reflection shimmer on water!
    sculpt_stone_34(c, 4, 21, 8, 3, 4, "ibushi", tt=5, ft=2, seed=17)
    sculpt_stone_34(c, 12, 22, 9, 3, 4, "stone", tt=5, ft=2, seed=29)
    sculpt_stone_34(c, 21, 21, 7, 3, 4, "kawara", tt=4, ft=2, seed=41)
    paint_moss_pad(c, 10, 21, 6, 3, seed=53)

    # 4. Warm twinkling golden yellow fireflies (chunky luminous cores + amber halos!)
    paint_firefly_glow(c, 3, 6)
    paint_firefly_glow(c, 19, 3)
    paint_firefly_glow(c, 25, 8)
    paint_firefly_glow(c, 11, 15)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 27, 24, h=2, seed=7)
    return c


def build_ruin_waystone_lantern(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-ruin-waystone-lantern (32x48): 3/4 rustic timber post hanging a glowing amber farm lantern."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Mossy 3/4 fieldstone waystone plinth at base (x=3..24, y=32..44) with clear 5px top slab
    sculpt_stone_34(c, 4, 32, 18, 5, 7, "stone", warm_mat="earth", tt=5, ft=2, seed=19)
    sculpt_stone_34(c, 18, 35, 10, 4, 5, "flagstone", warm_mat="soil", tt=4, ft=2, seed=31)
    # Warm amber lantern glow cast onto the 3/4 waystone top plane!
    stamp_pad(c, 17, 35, 6, 3, "orange", 4)
    c.R(19, 35, 3, 2, "yellow", 4)
    paint_moss_pad(c, 4, 31, 8, 4, seed=43)
    paint_moss_pad(c, 14, 40, 8, 4, seed=57)
    c.R(6, 41, 3, 2, "pink", 5)
    c.R(22, 41, 3, 2, "yellow", 5)

    # 2. Sturdy 3/4 chamfered oak timber post (x=8..13, y=5..35) + top cross-arm & diagonal brace
    # Diagonal mortised knee brace (x=13..20, y=10..17)
    thick_limb(c, [(13, 16, 3), (16, 13, 3), (19, 10, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # Vertical post shaft
    for y in range(6, 35):
        for dx in range(6):
            x = 8 + dx
            if dx <= 1:
                mat = "cedar"
                t = 5 if dx == 0 else 4
            elif dx <= 3:
                mat = "wood"
                _, t = tex_cluster(x, y, "wood", 3, s=61, scale=4, amt=0.28)
            else:
                mat = "darkwood"
                t = 2 if dx == 4 else 1
            # Warm lantern spill along right face of post at y=15..26!
            if dx in (4, 5) and 15 <= y <= 25:
                mat, t = ("cha", 6 if dx == 5 else 4)
            c.P(x, y, mat, max(0, min(c.ramp_len(mat) - 1, t)))
    # Post 3/4 horizontal top cap (y=4..6)
    c.box3(7, 4, 8, 2, 2, "cedar", tt=5, ft=3, seed=71)

    # Horizontal projecting timber arm (x=6..27, y=7..11) with clear 2px 3/4 top plane
    c.box3(6, 7, 21, 2, 3, "floorwood", tt=4, ft=2, seed=83)
    c.R(6, 7, 2, 4, "wood", 3)

    # 3. Hanging 3/4 iron-and-amber-glass farm lantern (x=18..28, y=11..27)
    # Iron chain & suspension ring
    c.R(22, 11, 2, 3, "kuro", 3)
    c.VL(22, 11, 3, "steel", 5)

    # Lantern 3/4 pitched iron hood (y=14..18)
    c.R(21, 14, 4, 2, "steel", 5)
    c.R(19, 16, 8, 2, "kuro", 3)
    c.HL(19, 16, 5, "steel", 5)
    c.HL(18, 18, 10, "kuro", 2)

    # Vivid glowing orange & yellow lantern glass chamber (x=19..27, y=19..25)
    c.R(19, 19, 8, 6, "orange", 4)
    c.R(20, 19, 6, 5, "orange", 5)
    c.R(21, 20, 4, 4, "yellow", 4)
    c.R(22, 20, 3, 3, "yellow", 5)
    c.HL(22, 21, 2, "white", 6)
    # Corner iron mullions & bottom lantern tray
    c.VL(19, 19, 6, "kuro", 3)
    c.VL(26, 19, 6, "kuro", 1)
    c.R(18, 25, 10, 2, "kuro", 2)
    c.HL(18, 25, 6, "steel", 4)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 44, 24, h=2, seed=11)
    return c


def build_rock_cairn_milestone(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-rock-cairn-milestone (32x32): 3/4 stacked fieldstone cairn wrapped with wildflowers."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Tier 1 wide grounded 3/4 base stone slab (x=4..28, y=20..28 -> 4px top + 4px front)
    sculpt_stone_34(c, 4, 20, 24, 4, 4, "stone", warm_mat="earth", tt=5, ft=2, seed=13)

    # 2. Tier 2 mid-lower balanced fieldstone slab + cast shadow onto Tier 1
    c.HL(7, 21, 18, "pavement", 1)
    sculpt_stone_34(c, 6, 14, 20, 4, 3, "flagstone", warm_mat="stone", tt=5, ft=2, seed=29)

    # 3. Lush wildflower & moss garland wrapping diagonally across Tier 1 & Tier 2
    paint_moss_pad(c, 5, 19, 10, 4, seed=41)
    paint_moss_pad(c, 15, 21, 11, 4, seed=53)
    paint_moss_pad(c, 7, 13, 8, 3, seed=67)

    # 4. Tier 3 mid-upper rounded river cobble + cast shadow onto Tier 2
    c.HL(10, 15, 13, "flagstone", 1)
    sculpt_stone_34(c, 9, 9, 14, 3, 3, "concrete", warm_mat="stone", tt=5, ft=3, seed=73)

    # 5. Tier 4 crowning 3/4 milestone capstone + cast shadow onto Tier 3
    c.HL(12, 9, 9, "stone", 1)
    sculpt_stone_34(c, 11, 4, 10, 3, 2, "ibushi", warm_mat="stone", tt=6, ft=3, seed=89)

    # 6. Cheerful meadow wildflowers (pink, yellow, white) blooming along the cairn garland
    # Pink blossom left-mid
    c.R(7, 18, 3, 3, "pink", 5)
    c.P(8, 19, "yellow", 5)
    # White daisy front-center
    c.R(15, 22, 3, 3, "white", 6)
    c.P(16, 23, "yellow", 5)
    # Golden buttercup right-base & left-upper
    c.R(22, 22, 3, 2, "yellow", 5)
    c.R(9, 13, 3, 2, "yellow", 5)
    c.R(21, 16, 3, 2, "pink", 4)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 28, 24, h=2, seed=9)
    return c


BUILDERS = (
    ("fm-w05-craft-apple-basket-stump", build_craft_apple_basket_stump),
    ("fm-w05-fungi-redcap-ring", build_fungi_redcap_ring),
    ("fm-w05-fauna-firefly-cattails", build_fauna_firefly_cattails),
    ("fm-w05-ruin-waystone-lantern", build_ruin_waystone_lantern),
    ("fm-w05-rock-cairn-milestone", build_rock_cairn_milestone),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS:
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
