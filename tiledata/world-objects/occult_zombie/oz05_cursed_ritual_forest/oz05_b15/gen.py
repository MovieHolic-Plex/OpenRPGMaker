#!/usr/bin/env python3
"""OZ05 Micro-Batch 15 (`oz05_b15`) — Cursed Ritual Forest Fungi Ecosystem (4 sprites).

OPRN v5 + Derek Yu v3.1 craft mode (<= 480 lines):
- Multi-lobed 3D clay volumes lit from 45-deg top-left (zero lollipop circles or flat boxes)
- Directional selective outlining (`sel-out` on shaded bottom-right/crevices; open sunlit top-left crowns)
- Contiguous 2-6px value clusters (zero 1px salt-and-pepper noise, zero #000000)
- Chunky 2-5px stalks/roots/drips and clear 30-45% 3/4 top planes
"""
from __future__ import annotations

import math
from pathlib import Path
import sys
from typing import Callable, Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest/oz05_b15/pieces"


def sculpt_clay_lobes(
    mc: MaterialCanvas,
    lobes: Sequence[tuple[float, float, float, float]],
    mat: str,
    *,
    base: int = 3,
    light: tuple[float, float] = (-0.65, -0.76),
    selout_br: bool = True,
    crease: bool = True,
) -> set[tuple[int, int]]:
    """Sculpt overlapping 3D elliptical clay lobes with contiguous value steps and bottom-right sel-out."""
    n = mc.ramp_len(mat)
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(max(0, int(cx * 0 + cy - ry - 1)), min(mc.h, int(math.ceil(cy + ry + 1)) + 1)):
            for x in range(max(0, int(cx - rx - 1)), min(mc.w, int(math.ceil(cx + rx + 1)) + 1)):
                dx = (x + 0.5 - cx) / max(rx, 0.25)
                dy = (y + 0.5 - cy) / max(ry, 0.25)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, d)

    lx, ly = light
    for (x, y), (k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = (dx * lx + dy * ly) * 0.82 + nz * 0.44
        macro = (((x // 3) * 7 + (y // 2) * 13 + k * 5) % 5 - 2) * 0.05
        v = lit + macro
        dt = 2 if v > 0.68 else 1 if v > 0.28 else 0 if v > -0.14 else -1 if v > -0.52 else -2
        mc.P(x, y, mat, max(0, min(n - 1, base + dt)))

    if crease:
        for (x, y), (k, _, _, d) in pts.items():
            if d > 0.58:
                for ox, oy in ((0, -1), (-1, 0)):
                    nb = pts.get((x + ox, y + oy))
                    if nb is not None and nb[0] < k:
                        g = mc.get(x + ox, y + oy)
                        if g is not None:
                            mc.P(x + ox, y + oy, g[0], max(0, g[1] - 2))

    if selout_br:
        shd_t = 0 if n <= 5 else 1
        for (x, y), (_, _, dy, _) in pts.items():
            up_out = (x, y - 1) not in pts
            dn_out = (x, y + 1) not in pts
            rt_out = (x + 1, y) not in pts
            if dn_out:
                mc.P(x, y, mat, 0 if (rt_out or dy > 0.35) else shd_t)
            elif rt_out and not up_out:
                mc.P(x, y, mat, shd_t)
    return set(pts.keys())


def draw_stalk_34(
    mc: MaterialCanvas,
    y0: int,
    y1: int,
    x_fn: Callable[[int], float],
    w: int,
    mat: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    under_cap: int = 2,
) -> None:
    """Chunky 2-4px curved 3/4 mushroom stalk with lit left, mid core, shaded right, and cap cast shadow."""
    w = max(2, int(w))
    n = mc.ramp_len(mat)
    for y in range(int(y0), int(y1) + 1):
        x_left = int(round(x_fn(y))) - w // 2
        for i in range(w):
            t = lit_t if i == 0 else (shd_t if i == w - 1 else (min(n - 1, lit_t) if (i == 1 and w >= 4) else mid_t))
            if (y - y0) < under_cap:
                t = max(0, t - (2 if y == y0 else 1))
            mc.P(x_left + i, y, mat, t)


def draw_cap_34(
    mc: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    base: int = 2,
    glossy: bool = False,
    warts_mat: str | None = None,
    gill_mat: str | None = None,
) -> None:
    """Multi-lobed 3/4 mushroom cap showing clear 35-45% top plane, open sunlit crown, and dark gill crease."""
    n = mc.ramp_len(mat)
    lobes = [
        (cx - rx * 0.28, cy + ry * 0.14, rx * 0.72, ry * 0.78),
        (cx + rx * 0.26, cy + ry * 0.18, rx * 0.74, ry * 0.76),
        (cx - rx * 0.08, cy - ry * 0.16, rx * 0.80, ry * 0.76),
        (cx, cy + ry * 0.05, rx * 0.92, ry * 0.88),
    ]
    pts = sculpt_clay_lobes(mc, lobes, mat, base=base, selout_br=True, crease=False)
    g_mat = gill_mat or mat
    for (x, y) in pts:
        nx = (x + 0.5 - cx) / max(rx, 0.5)
        ny = (y + 0.5 - cy) / max(ry, 0.5)
        if (x, y + 1) not in pts and ny > 0.25:
            mc.P(x, y, g_mat, 0)
        elif (x, y + 2) not in pts and ny > 0.45 and nx > -0.4:
            mc.P(x, y, mat, 1)
        elif -0.60 <= nx <= 0.16 and -0.66 <= ny <= -0.06:
            g = mc.get(x, y)
            if g is not None:
                mc.P(x, y, mat, max(g[1], min(n - 2, base + 1)))

    if glossy and rx >= 3.2:
        mc.R(int(round(cx - rx * 0.36)), int(round(cy - ry * 0.34)), 2 if rx < 5.2 else 3, 2, mat, min(n - 1, base + 2))

    if warts_mat is not None and rx >= 3.8:
        wn = mc.ramp_len(warts_mat)
        for ox, oy, wt in ((-0.42, -0.16, wn - 1), (0.16, -0.30, wn - 2), (0.34, 0.10, max(2, wn - 3))):
            wx, wy = int(round(cx + rx * ox)), int(round(cy + ry * oy))
            if (wx, wy) in pts and (wx + 1, wy) in pts:
                mc.R(wx, wy, 2, 1, warts_mat, wt)


def paint_cluster_patch(mc: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, mat: str, base: int, seed: int) -> None:
    """Organic moss/soil patch shaded with 3px cluster grain and zero dark halo (walkable decal blend)."""
    n = mc.ramp_len(mat)
    for y in range(max(0, int(cy - ry - 1)), min(mc.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(mc.w, int(cx + rx + 2))):
            dx = (x + 0.5 - cx) / max(rx, 0.5)
            dy = (y + 0.5 - cy) / max(ry, 0.5)
            if dx * dx + dy * dy <= 1.0:
                _, t = tex_cluster(x, y, mat, base, s=seed, scale=3, amt=0.34)
                t += -1 if dy > 0.55 else (1 if (dy < -0.45 and dx < 0.25) else 0)
                mc.P(x, y, mat, max(0, min(n - 1, t)))


def build_blood_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """1. `oz-w05-fungi-blood-ring` (48x48, formClass=C, decal=True) — walkable crimson fairy ring."""
    mc = MaterialCanvas(48, 48, ramps)
    ring_nodes = [
        (23, 12, 6.8, 3.8, "moss", 2, 11), (15, 14, 6.4, 4.2, "foliage", 1, 17),
        (32, 14, 6.5, 4.0, "moss", 2, 23), (9, 20, 6.0, 4.6, "moss", 2, 29),
        (39, 21, 5.8, 4.6, "foliage", 1, 31), (9, 28, 6.2, 4.6, "soil", 1, 37),
        (38, 29, 6.2, 4.5, "moss", 2, 41), (13, 35, 6.8, 4.2, "moss", 2, 47),
        (34, 36, 6.6, 4.2, "foliage", 1, 53), (21, 39, 7.2, 4.0, "moss", 2, 59),
        (28, 39, 6.5, 3.9, "soil", 1, 61),
    ]
    for cx, cy, rx, ry, mat, base, sd in ring_nodes:
        paint_cluster_patch(mc, cx, cy, rx, ry, mat, base, sd)

    # Subtle inner damp moss tufts (center stays clean, open & walkable)
    paint_cluster_patch(mc, 18, 22, 3.2, 2.0, "moss", 1, 71)
    paint_cluster_patch(mc, 30, 28, 3.0, 1.9, "foliage", 1, 73)
    mc.R(16, 30, 2, 2, "moss", 3)
    mc.R(32, 18, 2, 2, "moss", 3)

    # Y-sorted stout 3/4 arterial-crimson mushrooms rooted into the dark moss ring (no foot_shadow on decal)
    ring_fungi = [
        (23.0, 9.5, 4.4, 2.9, 4, 3, 0.0, "red", "cream"),
        (28.5, 11.2, 3.0, 2.1, 3, 2, 0.2, "maple", None),
        (14.0, 12.0, 5.0, 3.3, 5, 3, -0.15, "red", "cream"),
        (34.5, 13.0, 4.5, 3.0, 5, 3, 0.15, "maple", "kinari"),
        (8.5, 19.5, 4.8, 3.2, 5, 3, -0.2, "maple", "cream"),
        (12.8, 22.8, 3.1, 2.2, 3, 2, 0.1, "red", None),
        (39.5, 21.0, 4.6, 3.1, 5, 3, 0.2, "red", "cream"),
        (35.8, 24.2, 3.2, 2.2, 3, 2, -0.1, "maple", None),
        (10.5, 30.5, 5.2, 3.4, 5, 4, -0.1, "red", "cream"),
        (35.5, 31.5, 4.8, 3.2, 5, 3, 0.15, "maple", "cream"),
        (26.5, 35.0, 3.8, 2.6, 4, 3, 0.1, "maple", None),
        (20.5, 35.2, 5.1, 3.4, 5, 4, -0.1, "red", "cream"),
    ]
    for cx, cy, rx, ry, sh, sw, lean, cmat, wmat in ring_fungi:
        sy0 = int(round(cy + ry * 0.55))
        sy1 = sy0 + sh
        draw_stalk_34(mc, sy0, sy1, lambda y, c=cx, yt=sy0, k=lean: c + (y - yt) * k, sw, "cream", lit_t=6, mid_t=4, shd_t=1)
        mc.R(int(round(cx)) - sw // 2 - 1, sy1, sw + 2, 2, "moss", 2)
        mc.R(int(round(cx)) - sw // 2, sy1 + 1, sw + 1, 1, "foliage", 1)
        draw_cap_34(mc, cx, cy, rx, ry, cmat, base=2, glossy=True, warts_mat=wmat, gill_mat="maple")
    return mc


def build_corpse_cap(ramps: PaletteRamps) -> MaterialCanvas:
    """2. `oz-w05-fungi-corpse-cap` (32x32, formClass=A, decal=False) — glossy Reishi shelf & poison caps."""
    mc = MaterialCanvas(32, 32, ramps)
    sculpt_clay_lobes(mc, [(11.0, 24.2, 7.2, 3.8), (20.5, 24.4, 7.4, 3.8), (16.5, 22.2, 7.8, 4.4)], "darkwood", base=3)
    sculpt_clay_lobes(mc, [(9.5, 23.2, 5.2, 2.6), (21.5, 23.8, 5.2, 2.6), (15.5, 25.5, 6.0, 2.4)], "moss", base=2)
    mc.R(5, 25, 4, 2, "wood", 3)
    mc.R(5, 26, 4, 1, "darkwood", 1)

    # 1) Back-left tall arterial-crimson poison toadstool (thick 4px stalk + cream annulus skirt)
    draw_stalk_34(mc, 11, 22, lambda y: 10.5 - (y - 11) * 0.08, 4, "kinari", lit_t=5, mid_t=3, shd_t=1)
    mc.R(8, 15, 5, 1, "cream", 5)
    mc.R(8, 16, 5, 1, "kinari", 2)
    draw_cap_34(mc, 11.0, 8.5, 6.6, 4.4, "red", base=2, glossy=True, warts_mat="cream", gill_mat="maple")

    # 2) Center-right Hero Glossy Lingzhi / Reishi shelf fan (`영지버섯`) emerging from rotting log chunk
    draw_stalk_34(mc, 17, 22, lambda y: 20.0 + (y - 17) * 0.15, 4, "maple", lit_t=3, mid_t=1, shd_t=0)
    shelf_pts = sculpt_clay_lobes(
        mc, [(17.5, 14.2, 5.6, 3.8), (22.5, 14.8, 5.8, 3.9), (20.0, 13.0, 6.8, 4.0)], "maple", base=3, selout_br=False
    )
    for (x, y) in sorted(shelf_pts):
        dn1, dn2 = (x, y + 1) not in shelf_pts, (x, y + 2) not in shelf_pts
        side = (x + 1, y) not in shelf_pts or (x - 1, y) not in shelf_pts
        if dn1 and y >= 13:
            mc.P(x, y, "maple", 0)
        elif (dn2 and y >= 13) or (side and y >= 12):
            mc.P(x, y, "cream" if x < 21 else "yellow", 5 if x < 22 else 4)
    mc.R(16, 11, 6, 2, "red", 3)
    mc.R(16, 11, 3, 2, "orange", 5)
    mc.R(19, 13, 5, 2, "aka", 4)

    # 3) Lower-left overlapping smaller Reishi bracket
    sub_shelf = sculpt_clay_lobes(mc, [(7.5, 19.5, 4.2, 2.6), (10.5, 19.8, 4.0, 2.6)], "maple", base=3, selout_br=False)
    for (x, y) in sub_shelf:
        if (x, y + 1) not in sub_shelf and y >= 19:
            mc.P(x, y, "darkwood", 0)
        elif (x, y + 2) not in sub_shelf and y >= 19:
            mc.P(x, y, "cream", 5)
    mc.R(6, 18, 3, 2, "red", 4)

    # 4) Front-center & front-right stout young poison caps overlapping Reishi stem base
    draw_stalk_34(mc, 22, 26, lambda y: 15.5, 3, "cream", lit_t=5, mid_t=3, shd_t=1, under_cap=1)
    draw_cap_34(mc, 15.5, 20.8, 4.1, 2.8, "red", base=2, glossy=True, warts_mat="cream", gill_mat="maple")
    draw_stalk_34(mc, 22, 25, lambda y: 23.0, 3, "kinari", lit_t=5, mid_t=3, shd_t=1, under_cap=1)
    draw_cap_34(mc, 23.0, 20.6, 3.8, 2.6, "maple", base=3, glossy=True, warts_mat="cream", gill_mat="darkwood")

    mc.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    return mc


def build_ghost_lantern(ramps: PaletteRamps) -> MaterialCanvas:
    """3. `oz-w05-fungi-ghost-lantern` (32x32, formClass=A, decal=False) — glowing cyan fungi under rock overhang."""
    mc = MaterialCanvas(32, 32, ramps)

    # Mossy 3/4 granite rock overhang + deep dark sheltered alcove underneath
    sculpt_clay_lobes(mc, [(23.5, 17.5, 5.5, 7.5), (18.5, 16.0, 7.5, 6.8), (11.5, 15.5, 6.8, 5.8)], "kuro", base=1)
    sculpt_clay_lobes(mc, [(13.5, 18.8, 7.2, 6.2), (18.0, 19.5, 5.8, 5.5)], "ink", base=0, selout_br=False, crease=False)
    mc.R(21, 15, 3, 5, "teal", 1)
    mc.R(22, 17, 2, 3, "teal", 2)
    sculpt_clay_lobes(mc, [(25.0, 18.5, 3.6, 6.2), (23.8, 23.0, 4.0, 3.8)], "stone", base=2)

    # Stepped chiseled 3/4 granite overhang brow + multi-lobed mossy top plane
    sculpt_clay_lobes(mc, [(10.5, 9.8, 6.6, 4.0), (18.2, 9.2, 7.4, 4.5), (24.5, 11.4, 5.0, 4.2)], "stone", base=3)
    sculpt_clay_lobes(mc, [(9.5, 11.5, 4.5, 1.8), (16.5, 11.2, 5.2, 1.9), (22.5, 12.2, 4.0, 1.8)], "pavement", base=2)
    sculpt_clay_lobes(
        mc,
        [(10.5, 7.2, 5.8, 3.2), (17.5, 6.8, 6.4, 3.4), (23.0, 8.2, 4.5, 2.8), (7.5, 9.4, 3.5, 2.4)],
        "moss",
        base=3,
        selout_br=False,
    )
    mc.R(7, 10, 2, 3, "foliage", 2)
    mc.R(14, 10, 2, 2, "moss", 2)
    mc.R(22, 10, 2, 3, "foliage", 1)

    # Damp mossy stone floor with reflected cyan glow
    sculpt_clay_lobes(mc, [(11.0, 26.2, 6.8, 2.6), (20.5, 26.0, 7.0, 2.8)], "moss", base=1)
    mc.R(9, 26, 11, 2, "teal", 1)

    # Cluster of 6 eerie pale-cyan/mint bioluminescent mushrooms with curved 2-3px stalks
    lanterns = [
        (8.5, 17.2, 3.8, 2.7, 25, 2, 0.25, "teal"),
        (19.2, 17.8, 4.2, 2.9, 25, 3, -0.20, "foliage"),
        (13.2, 14.6, 4.9, 3.4, 26, 3, 0.10, "teal"),
        (14.8, 21.4, 3.9, 2.6, 27, 3, -0.15, "glass"),
        (6.8, 22.8, 2.9, 2.1, 27, 2, 0.30, "teal"),
        (20.8, 22.8, 3.1, 2.1, 27, 2, -0.20, "foliage"),
    ]
    for cx, cy, rx, ry, sy1, sw, lean, cmat in lanterns:
        sy0 = int(round(cy + ry * 0.50))
        draw_stalk_34(mc, sy0, sy1, lambda y, c=cx, yt=sy0, k=lean: c + (y - yt) * k, sw, "glass", lit_t=6, mid_t=4, shd_t=2, under_cap=1)
        mc.R(int(round(cx + (sy1 - sy0) * lean)) - 1, sy1, sw + 1, 1, "teal", 2)
        draw_cap_34(mc, cx, cy, rx, ry, cmat, base=4, gill_mat="teal")
        gx, gy, gw = int(round(cx - rx * 0.35)), int(round(cy - ry * 0.32)), (3 if rx >= 4.0 else 2)
        mc.R(gx, gy, gw, 2, "glass", 6)
        mc.R(gx, gy, max(2, gw - 1), 1, "coolwhite", 5)

    mc.foot_shadow(5, 28, 23, h=2, mat="ink", t=0)
    return mc


def draw_inkcap_34(
    mc: MaterialCanvas,
    cx: int,
    y_top: int,
    cap_w: int,
    cap_h: int,
    stalk_y1: int,
    stalk_w: int,
    *,
    mat: str = "cream",
    flared: bool = False,
    lean: int = 0,
    drip_side: int = -1,
) -> None:
    """Tall conical 3/4 pale-grey shaggy inkcap with melting black-ink skirt and free-hanging 2px ink drips."""
    y_brim = y_top + cap_h - 1
    draw_stalk_34(
        mc, y_brim - 1, stalk_y1, lambda y: cx + (lean if y > y_brim else 0), stalk_w, "kinari", lit_t=5, mid_t=3, shd_t=1
    )
    n = mc.ramp_len(mat)
    for dy in range(cap_h):
        y = y_top + dy
        rw = max(2, cap_w - 3) if dy == 0 else (max(3, cap_w - 2) if dy == 1 else (cap_w + 1 if (flared and dy >= cap_h - 2) else cap_w - (1 if dy < cap_h // 2 else 0)))
        x0 = cx - rw // 2
        for i in range(rw):
            nx = (i + 0.5) / max(1.0, rw)
            if dy >= cap_h - 2:
                ink_mat = "kawara" if (i < rw // 2 and dy == cap_h - 2) else "kuro"
                mc.P(x0 + i, y, ink_mat, 2 if (nx < 0.35 and dy == cap_h - 2) else (1 if nx < 0.7 else 0))
            else:
                tone = (n - 1 if nx < 0.42 else n - 2) if (dy <= 1 and nx < 0.68) else (n - 2 if nx < 0.34 else (n - 3 if nx < 0.72 else max(1, n - 5)))
                mc.P(x0 + i, y, mat, max(1, min(n - 1, tone)))

    if cap_w >= 5 and cap_h >= 6:
        mc.R(cx - 1, y_top + 2, 2, 1, "concrete", 4)
        mc.R(cx, y_top + 4, 2, 1, "ibushi", 3)
    if drip_side != 0:
        dx = (cx - cap_w // 2) if drip_side < 0 else (cx + (cap_w + 1) // 2 - 1)
        mc.R(dx, y_brim, 2, 2, "kuro", 0)


def build_inkcap_clump(ramps: PaletteRamps) -> MaterialCanvas:
    """4. `oz-w05-fungi-inkcap-clump` (32x16, formClass=B, decal=False) — row of tall dripping inkcaps."""
    mc = MaterialCanvas(32, 16, ramps)
    sculpt_clay_lobes(mc, [(8.5, 12.8, 5.8, 1.8), (16.5, 12.6, 6.8, 1.9), (24.5, 12.8, 5.4, 1.8)], "moss", base=2)
    mc.R(8, 13, 5, 1, "kuro", 1)
    mc.R(19, 13, 6, 1, "kuro", 0)

    # Staggered row of 5 well-spaced tall 3/4 pale-grey dripping inkcaps (no overlapping black holes on white stalks)
    draw_inkcap_34(mc, 16, 3, 5, 6, 13, 2, mat="ibushi", flared=False, drip_side=0)
    draw_inkcap_34(mc, 5, 5, 5, 5, 13, 2, mat="cream", flared=False, lean=-1, drip_side=-1)
    draw_inkcap_34(mc, 26, 4, 5, 6, 13, 2, mat="ibushi", flared=False, lean=1, drip_side=1)
    draw_inkcap_34(mc, 10, 1, 6, 8, 13, 3, mat="cream", flared=True, drip_side=-1)
    draw_inkcap_34(mc, 21, 2, 6, 7, 13, 3, mat="concrete", flared=True, drip_side=1)

    mc.foot_shadow(4, 14, 24, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "oz-w05-fungi-blood-ring": build_blood_ring,
        "oz-w05-fungi-corpse-cap": build_corpse_cap,
        "oz-w05-fungi-ghost-lantern": build_ghost_lantern,
        "oz-w05-fungi-inkcap-clump": build_inkcap_clump,
    }
    for slug, builder in targets.items():
        mc = builder(ramps)
        mc.save(OUT_DIR / f"{slug}.png")
        print(f"Generated {slug}.png ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
