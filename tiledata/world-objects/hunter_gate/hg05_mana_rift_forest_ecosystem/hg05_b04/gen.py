#!/usr/bin/env python3
"""Generator for hunter_gate hg05_b04 (4 mana-rift forest trees, OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b04/pieces"


def draw_thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat_lit: str,
    mat_shd: str,
    *,
    t_hi: int = 5,
    t_mid: int = 3,
    t_lo: int = 1,
    furrow_seed: int = 7,
    max_y: int | None = None,
) -> None:
    """Sculpt a chunky (>=2-5px) 3/4 branch/trunk with 45-deg top-left lighting and bark strips."""
    y_cap = (c.h - 1) if max_y is None else max_y
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, r = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ir = int(math.ceil(r)) + 1
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    dist = math.hypot(dx, dy)
                    px, py = int(round(cx + dx)), int(round(cy + dy))
                    if dist > r or py > y_cap:
                        continue
                    n_lit = (-dx * 0.72 - dy * 0.68) / max(r, 0.8)
                    grain = ((px // 2) + (py // 4) + furrow_seed) % 5
                    if dist > r - 0.85 and (dx + dy) > 0.35:
                        c.P(px, py, mat_shd, max(0, t_lo - 1))
                    elif n_lit > 0.34:
                        c.P(px, py, mat_lit, t_hi if grain != 0 else t_hi - 1)
                    elif n_lit > -0.15:
                        c.P(px, py, mat_lit, t_mid if grain != 2 else t_mid + 1)
                    else:
                        c.P(px, py, mat_shd, t_lo + (1 if grain == 4 else 0))


def draw_crystal_prism(
    c: MaterialCanvas,
    bx: int,
    by: int,
    tx: int,
    ty: int,
    half_w: float,
    mat: str,
    *,
    hi_mat: str | None = None,
    socket_mat: str | None = None,
) -> None:
    """Chunky 3-5px 3/4 crystal prism with lit top-left facet, specular ridge, shaded right facet."""
    n = c.ramp_len(mat)
    hmat = hi_mat or mat
    hn = c.ramp_len(hmat)
    vx, vy = tx - bx, ty - by
    ln = max(math.hypot(vx, vy), 1.0)
    nx, ny = -vy / ln, vx / ln
    if nx + ny > 0:
        nx, ny = -nx, -ny
    steps = max(abs(vx), abs(vy), 2) * 2
    for s in range(steps + 1):
        u = s / steps
        w = half_w * (1.0 if u < 0.66 else max(0.30, (1.0 - u) / 0.34))
        cx, cy = bx + vx * u, by + vy * u
        span = int(math.ceil(w)) + 1
        for k in range(-span, span + 1):
            off = k * 0.5
            if abs(off) > w:
                continue
            px, py = int(round(cx + nx * off)), int(round(cy + ny * off))
            if u < 0.16 and socket_mat is not None:
                c.P(px, py, socket_mat, 1 if off > 0 else 0)
            elif u > 0.74 and off >= -0.25:
                c.P(px, py, hmat, hn - 1)
            elif abs(off) <= 0.45:
                c.P(px, py, hmat, hn - (1 if u > 0.35 else 2))
            elif off > 0:
                c.P(px, py, mat, min(n - 1, n - 2))
            else:
                c.P(px, py, mat, max(1, n - 5 if abs(off) > w - 0.65 else n - 4))


def sculpt_foliage_lobes(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float, int]],
    ramp_stops: list[tuple[str, int]],
    *,
    seed: int = 11,
) -> None:
    """Sculpt overlapping 3D clay canopy lobes using explicit 6-stop material-tone progression.

    ramp_stops[0..5]: 0=deepest crevice, 1=dark overhang, 2=shaded belly, 3=mid, 4=lit, 5=sunlit crest.
    """
    lobe_owner: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for idx, (cx, cy, rx, ry, bias) in enumerate(lobes):
        for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(c.w, int(cx + rx + 3))):
                dx = (x + 0.5 - cx) / max(rx, 0.5)
                dy = (y + 0.5 - cy) / max(ry, 0.5)
                ang = int((math.atan2(dy, dx) + math.pi) * 3.4)
                scallop = 0.09 * (((h32(ang, idx, seed) % 5) - 2) / 2.0)
                d = dx * dx + dy * dy
                if d > 1.0 + scallop:
                    continue
                nz = math.sqrt(max(0.0, 1.08 - min(1.08, d)))
                pad = ((h32(x // 3, y // 3, seed + idx * 13) % 5) - 2) * 0.08
                lit = (-dx * 0.58 - dy * 0.68) * 0.78 + nz * 0.36 + bias * 0.13 + pad
                st = 5 if lit > 0.68 else 4 if lit > 0.36 else 3 if lit > 0.04 else 2 if lit > -0.28 else 1
                mat, tone = ramp_stops[st]
                c.P(x, y, mat, tone)
                lobe_owner[(x, y)] = (idx, dx, dy, d)

    # Inter-lobe occlusion crevices where front/upper lobes overhang lower/back lobes
    for (x, y), (idx, _dx, dy, d) in list(lobe_owner.items()):
        if d > 0.60 and dy > 0.16:
            for oy, st in ((1, 0), (2, 1)):
                below = lobe_owner.get((x, y + oy))
                if below is not None and below[0] < idx:
                    c.P(x, y + oy, ramp_stops[st][0], ramp_stops[st][1])

    # Selective outlining (sel-out): open sunlit top-left crowns, dark shaded bottom-right overhangs
    snap = set(lobe_owner.keys())
    for (x, y), (_idx, _dx, dy, _d) in lobe_owner.items():
        dn_out = (x, y + 1) not in snap
        rt_out = (x + 1, y) not in snap
        lf_out = (x - 1, y) not in snap
        if dn_out or (rt_out and dy > -0.05):
            st = 0 if (dn_out and dy > 0.25) else 1
            c.P(x, y, ramp_stops[st][0], ramp_stops[st][1])
        elif rt_out or (lf_out and dy > 0.35):
            c.P(x, y, ramp_stops[2][0], ramp_stops[2][1])


def build_redgate_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-redgate-snag (48x64): Charred twisted snag + glowing crimson crystal cores."""
    c = MaterialCanvas(48, 64, ramps)

    # Cracked dark slate plinth with clear 3/4 top plane
    c.ell(24, 57, 14, 3.8, lambda x, y, dx, dy, d: (
        tex_cluster(x, y, "kuro", 4 if dx + dy < -0.15 else 3, s=5, scale=3, amt=0.25)
    ))
    c.R(12, 58, 24, 2, "kuro", 1)

    # Back-layer crimson crystals erupting behind roots
    draw_crystal_prism(c, 16, 55, 10, 47, 2.0, "red", hi_mat="pink", socket_mat="maple")
    draw_crystal_prism(c, 31, 55, 38, 48, 2.1, "red", hi_mat="pink", socket_mat="maple")

    # Twisted charred main trunk (capped at y=59 so base sits cleanly on plinth)
    trunk_pts = [(24.0, 55.0, 5.2), (22.5, 48.0, 5.0), (21.5, 39.0, 4.8), (23.5, 30.0, 4.4), (23.0, 23.0, 3.7)]
    draw_thick_limb(c, trunk_pts, "wood", "darkwood", t_hi=5, t_mid=3, t_lo=2, furrow_seed=3, max_y=59)

    # 4 gnarled root buttresses (3-4px thick)
    for rpts, hi in (
        ([(20, 52, 2.7), (15, 56, 2.2), (11, 58, 1.6)], 5),
        ([(22, 53, 2.5), (19, 57, 2.1), (17, 59, 1.6)], 4),
        ([(27, 52, 2.7), (32, 56, 2.2), (36, 58, 1.6)], 4),
        ([(25, 54, 2.4), (27, 58, 1.9), (29, 59, 1.5)], 3),
    ):
        draw_thick_limb(c, rpts, "wood", "darkwood", t_hi=hi, t_mid=2, t_lo=1, max_y=59)

    # Jagged >=3px deadwood crown limbs + 3/4 snapped central spire
    limbs = [
        ([(22, 28, 3.1), (15, 22, 2.5), (9, 15, 2.0), (5, 11, 1.5)], 5),
        ([(14, 21, 2.1), (12, 13, 1.7), (14, 8, 1.4)], 5),
        ([(21, 38, 2.8), (13, 35, 2.2), (7, 31, 1.8), (4, 34, 1.4)], 5),
        ([(23, 24, 3.4), (22, 15, 2.8), (24, 8, 2.4)], 5),
        ([(24, 29, 3.2), (32, 23, 2.5), (39, 18, 2.0), (43, 13, 1.5)], 4),
        ([(32, 23, 2.1), (34, 15, 1.7), (31, 9, 1.4)], 4),
        ([(25, 39, 2.7), (34, 36, 2.2), (41, 33, 1.8), (44, 36, 1.4)], 4),
    ]
    for lpts, hi in limbs:
        draw_thick_limb(c, lpts, "wood", "darkwood", t_hi=hi, t_mid=3, t_lo=1)
    # 3/4 broken wood top plane on central spire
    c.ell(24, 7.5, 2.6, 1.6, lambda x, y, dx, dy, d: ("cedar", 4 if dx < 0 else 3))

    # Charred bark crevices & glowing red-gate heartwood rift core
    for fy in range(28, 51, 5):
        c.VL(25, fy, 3, "darkwood", 0)
    c.R(20, 34, 6, 12, "maple", 1)
    c.R(21, 35, 4, 10, "red", 3)
    c.R(22, 36, 2, 8, "red", 5)
    c.R(22, 38, 2, 3, "pink", 5)
    c.VL(20, 35, 9, "maple", 4)

    # Bursting crimson crystal clusters from bark sockets & branch forks
    for bx, by, tx, ty, hw in (
        (21, 36, 14, 29, 1.9), (25, 41, 32, 37, 1.8), (23, 24, 18, 17, 1.8),
        (29, 26, 35, 20, 1.8), (19, 56, 14, 50, 1.9), (28, 56, 34, 50, 2.0),
    ):
        draw_crystal_prism(c, bx, by, tx, ty, hw, "red", hi_mat="pink", socket_mat="maple")

    c.foot_shadow(11, 60, 26, h=2, mat="ink", t=0)
    return c


def build_void_cedar(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-void-cedar (48x64): Cool-indigo & deep-teal cedar + navy mana ring around trunk."""
    c = MaterialCanvas(48, 64, ramps)

    # Back half of 3/4 glowing navy mana torus behind trunk
    c.ell(24, 46, 10.5, 3.5, lambda x, y, dx, dy, d: (
        ("navy", 3 if dy < -0.2 else 2) if (0.48 <= d <= 1.0 and dy <= 0.1) else None
    ))

    # Thick furrowed darkwood trunk & grounded root flare (capped at y=59)
    draw_thick_limb(c, [(24, 55, 5.4), (24, 48, 5.0), (24, 38, 4.5)], "wood", "darkwood", t_hi=5, t_mid=3, t_lo=1, max_y=59)
    draw_thick_limb(c, [(20, 52, 2.7), (15, 56, 2.2), (12, 58, 1.6)], "wood", "darkwood", t_hi=5, t_mid=3, t_lo=1, max_y=59)
    draw_thick_limb(c, [(28, 52, 2.7), (33, 56, 2.2), (36, 58, 1.6)], "wood", "darkwood", t_hi=4, t_mid=2, t_lo=1, max_y=59)
    draw_thick_limb(c, [(23, 54, 2.3), (21, 58, 1.8)], "wood", "darkwood", t_hi=4, t_mid=3, t_lo=1, max_y=59)
    for fx, tone in ((21, 4), (23, 1), (25, 2), (27, 0)):
        c.VL(fx, 41, 16, "darkwood" if tone < 3 else "wood", tone)
    # Subtle navy rim-glow reflected onto bark furrows around the ring
    c.VL(20, 44, 7, "navy", 3)
    c.VL(22, 45, 6, "tile", 2)
    c.VL(26, 45, 6, "navy", 2)

    # Front arc of glowing navy-sapphire mana ring wrapping IN FRONT of trunk (3px thick)
    for y in range(45, 52):
        for x in range(12, 37):
            dx, dy = (x + 0.5 - 24.0) / 11.0, (y + 0.5 - 46.2) / 3.8
            d = dx * dx + dy * dy
            if dy >= -0.04 and 0.45 <= d <= 1.04:
                core = abs(d - 0.74)
                if core < 0.11:
                    c.P(x, y, "blue" if dx < 0.25 else "navy", 5)
                elif core < 0.22:
                    c.P(x, y, "navy", 4 if dx < 0.35 else 3)
                else:
                    c.P(x, y, "navy", 2)
    c.R(17, 48, 3, 2, "glass", 5)
    c.R(23, 49, 3, 2, "blue", 5)

    # 9 overlapping 3D cedar bough lobes: organic hue-shift from deep navy-indigo shadows to teal crests
    cedar_stops = [("navy", 0), ("navy", 1), ("navy", 3), ("blue", 3), ("teal", 3), ("teal", 5)]
    cedar_lobes = [
        (13.0, 34.5, 8.8, 6.2, 0),
        (35.0, 35.0, 8.8, 6.2, -2),
        (29.0, 36.5, 9.2, 6.4, -1),
        (19.5, 36.0, 9.4, 6.4, 1),
        (15.5, 24.5, 8.4, 6.0, 1),
        (32.0, 25.0, 8.4, 6.0, -1),
        (23.5, 25.8, 9.6, 6.6, 1),
        (25.5, 14.8, 7.8, 6.2, 0),
        (22.5, 10.5, 7.2, 7.2, 2),
    ]
    sculpt_foliage_lobes(c, cedar_lobes, cedar_stops, seed=23)

    c.R(15, 57, 3, 2, "teal", 3)
    c.R(30, 57, 3, 2, "navy", 3)
    c.foot_shadow(11, 60, 26, h=2, mat="ink", t=0)
    return c


def build_crystal_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-crystal-maple (48x48): Broad crimson-coral maple crown + slate trunk + cyan root crystals."""
    c = MaterialCanvas(48, 48, ramps)

    # Cool slate trunk, forked canopy limbs, and grounded root flare (capped at y=44)
    draw_thick_limb(c, [(24, 40, 4.4), (23.5, 34, 4.0), (24, 27, 3.5)], "ibushi", "kuro", t_hi=5, t_mid=3, t_lo=1, max_y=44)
    draw_thick_limb(c, [(23, 29, 2.5), (15, 23, 2.0), (10, 19, 1.6)], "ibushi", "kuro", t_hi=5, t_mid=3, t_lo=1)
    draw_thick_limb(c, [(25, 29, 2.5), (33, 23, 2.0), (38, 19, 1.6)], "ibushi", "kuro", t_hi=4, t_mid=3, t_lo=1)
    draw_thick_limb(c, [(21, 38, 2.5), (16, 42, 2.0), (13, 43, 1.5)], "ibushi", "kuro", t_hi=5, t_mid=3, t_lo=1, max_y=44)
    draw_thick_limb(c, [(27, 38, 2.5), (32, 42, 2.0), (35, 43, 1.5)], "ibushi", "kuro", t_hi=4, t_mid=2, t_lo=1, max_y=44)
    draw_thick_limb(c, [(24, 39, 2.2), (23, 43, 1.8)], "ibushi", "kuro", t_hi=4, t_mid=3, t_lo=1, max_y=44)

    # Vibrant crimson-and-coral 6-stop ramp progression across 8 sculpted 3D maple lobes
    maple_stops = [("maple", 0), ("maple", 1), ("maple", 3), ("red", 3), ("aka", 5), ("red", 5)]
    maple_lobes = [
        (36.0, 22.0, 8.6, 6.2, -2),
        (11.5, 21.5, 8.6, 6.2, 1),
        (31.5, 25.2, 8.0, 5.4, -1),
        (16.5, 24.8, 7.8, 5.2, 0),
        (33.0, 14.0, 8.8, 6.5, 0),
        (24.5, 10.8, 9.6, 6.8, 1),
        (14.5, 13.0, 9.0, 6.8, 2),
        (23.0, 18.2, 8.8, 5.8, 1),
    ]
    sculpt_foliage_lobes(c, maple_lobes, maple_stops, seed=41)

    # Peek-through slate fork notch under central canopy overhang
    for px, py in ((22, 26), (23, 26), (23, 27), (26, 26), (27, 26)):
        c.P(px, py, "ibushi" if px < 25 else "kuro", 4 if px < 25 else 2)
    c.R(24, 26, 2, 2, "maple", 0)

    # Small cyan mana crystals sprouting at root flare (3-4px thick prisms)
    draw_crystal_prism(c, 16, 43, 11, 37, 1.8, "glass", hi_mat="glass", socket_mat="kuro")
    draw_crystal_prism(c, 18, 43, 16, 39, 1.5, "teal", hi_mat="glass")
    draw_crystal_prism(c, 31, 43, 36, 37, 1.9, "glass", hi_mat="glass", socket_mat="kuro")
    draw_crystal_prism(c, 29, 43, 32, 39, 1.5, "teal", hi_mat="glass")

    c.R(10, 43, 3, 2, "red", 3)
    c.R(36, 43, 3, 2, "maple", 3)
    c.foot_shadow(11, 45, 26, h=2, mat="ink", t=0)
    return c


def draw_umbrella_frond_cap(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    gill_h: int,
    *,
    bias: int = 0,
    seed: int = 51,
) -> None:
    """Sculpt a 3/4 alien frond-umbrella cap: glowing cyan gill underside + radial-ribbed teal dome."""
    for y in range(int(cy), int(cy + ry + gill_h + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x + 0.5 - cx) / max(rx * 0.94, 1.0)
            dy = (y + 0.5 - (cy + gill_h * 0.55)) / max(ry + gill_h * 0.45, 1.0)
            d = dx * dx + dy * dy
            if dy > 0.05 and d <= 1.0:
                rib = (int(round((x - cx) * 0.85)) + seed) % 4
                if d > 0.86:
                    c.P(x, y, "teal", 0)
                elif rib in (0, 1):
                    c.P(x, y, "glass", 6 if (dx < 0.2 and rib == 0) else 5)
                elif rib == 2:
                    c.P(x, y, "teal", 4)
                else:
                    c.P(x, y, "glass", 1)

    pts: set[tuple[int, int]] = set()
    for y in range(int(cy - ry - 2), int(cy + ry * 0.74 + 2)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx, dy = (x + 0.5 - cx) / max(rx, 1.0), (y + 0.5 - cy) / max(ry, 1.0)
            theta = math.atan2(dy, dx)
            d = dx * dx + dy * dy
            if d > 1.0 + 0.08 * math.cos(theta * 7.0 + seed):
                continue
            pts.add((x, y))
            nz = math.sqrt(max(0.0, 1.05 - min(1.05, d)))
            pad = ((h32(x // 3, y // 3, seed) % 3) - 1) * 0.09
            lit = (-dx * 0.55 - dy * 0.65) * 0.75 + nz * 0.40 + bias * 0.12 + pad
            # True 3/4 radial frond ribs fanning from apex toward front scalloped margin
            radial_seam = rx >= 9 and d > 0.24 and dy > -0.25 and abs(math.sin(theta * 3.5 + 0.4)) < 0.13
            if radial_seam:
                c.P(x, y, "foliage", 2 if lit > 0 else 1)
            elif lit > 0.58:
                c.P(x, y, "teal", 5)
            elif lit > 0.24:
                c.P(x, y, "teal", 4)
            elif lit > -0.10:
                c.P(x, y, "foliage", 4)
            else:
                c.P(x, y, "foliage", 2 if lit > -0.35 else 1)

    for (x, y) in pts:
        if (x, y + 1) not in pts and (y + 0.5 - cy) > 0.0:
            c.P(x, y, "teal", 1)
        elif (x + 1, y) not in pts and (x - cx) > rx * 0.45:
            c.P(x, y, "foliage", 1)

    c.R(int(round(cx - rx * 0.32)), int(round(cy - ry * 0.28)), 3, 2, "glass", 6)
    if rx >= 10:
        c.R(int(round(cx + rx * 0.18)), int(round(cy - ry * 0.18)), 3, 2, "teal", 5)


def build_spore_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-spore-palm (48x64): Layered teal frond-caps, glowing cyan gills, ribbed dark trunk."""
    c = MaterialCanvas(48, 64, ramps)

    # Back-right & mid-left secondary stalks + umbrella frond-caps
    draw_thick_limb(c, [(25, 36, 2.5), (31, 29, 2.2), (35, 24, 1.9)], "kawara", "kuro", t_hi=4, t_mid=2, t_lo=1)
    draw_umbrella_frond_cap(c, 35.0, 21.0, 9.5, 4.8, 3, bias=-1, seed=61)
    draw_thick_limb(c, [(22, 35, 2.6), (15, 28, 2.2), (12, 23, 1.9)], "kawara", "kuro", t_hi=5, t_mid=3, t_lo=1)
    draw_umbrella_frond_cap(c, 12.5, 20.5, 9.8, 4.8, 3, bias=1, seed=67)

    # Curved ribbed dark trunk + horizontal 3/4 chitinous ring ribs (capped at y=59)
    trunk_pts = [(24, 54, 4.9), (23, 47, 4.4), (22.5, 38, 4.0), (23.5, 28, 3.5), (24, 18, 3.0)]
    draw_thick_limb(c, trunk_pts, "kawara", "kuro", t_hi=4, t_mid=2, t_lo=1, furrow_seed=19, max_y=59)
    for ry in range(25, 55, 4):
        xc = 23 if (32 <= ry <= 48) else 24
        half = 5 if ry > 49 else 4 if ry > 36 else 3
        c.HL(xc - half, ry, half + 1, "kawara", 5)
        c.HL(xc + 1, ry, half, "kawara", 3)
        c.HL(xc - half, ry + 1, half * 2 + 1, "kuro", 2)
        c.HL(xc - half + 1, ry + 2, half * 2 - 1, "darkwood", 0)

    # Grounded spore-root buttresses + juvenile mini umbrella caps at base
    draw_thick_limb(c, [(20, 53, 2.7), (15, 57, 2.2), (12, 58, 1.6)], "kawara", "kuro", t_hi=4, t_mid=2, t_lo=1, max_y=59)
    draw_thick_limb(c, [(28, 53, 2.7), (33, 57, 2.2), (36, 58, 1.6)], "kawara", "kuro", t_hi=3, t_mid=2, t_lo=1, max_y=59)
    draw_thick_limb(c, [(24, 54, 2.4), (24, 58, 2.0)], "kawara", "kuro", t_hi=3, t_mid=2, t_lo=1, max_y=59)
    c.R(14, 53, 2, 4, "kawara", 3)
    draw_umbrella_frond_cap(c, 15.0, 51.5, 4.5, 2.4, 2, bias=1, seed=71)
    c.R(32, 54, 2, 4, "kuro", 2)
    draw_umbrella_frond_cap(c, 33.0, 52.5, 4.2, 2.3, 2, bias=-1, seed=73)

    # Front-lower overlapping frond-cap & grand upper hero canopy cap
    draw_umbrella_frond_cap(c, 25.0, 26.5, 11.5, 5.2, 3, bias=0, seed=79)
    draw_umbrella_frond_cap(c, 23.5, 12.5, 15.5, 6.8, 4, bias=1, seed=83)
    c.R(21, 19, 6, 3, "kuro", 0)
    c.R(22, 20, 3, 2, "glass", 3)

    c.foot_shadow(11, 60, 26, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "hg-w05-tree-redgate-snag": build_redgate_snag,
        "hg-w05-tree-void-cedar": build_void_cedar,
        "hg-w05-tree-crystal-maple": build_crystal_maple,
        "hg-w05-tree-spore-palm": build_spore_palm,
    }
    for sprite_id, builder in targets.items():
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")


if __name__ == "__main__":
    main()
