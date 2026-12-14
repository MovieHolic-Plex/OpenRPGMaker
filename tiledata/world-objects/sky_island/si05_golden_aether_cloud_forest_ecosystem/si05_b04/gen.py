#!/usr/bin/env python3
"""si05_b04 generator: 8 palette-locked 3/4 sky-island props incl. 5 walkable decals (OPRN v5 + Derek Yu v3.1).

Items:
  1. si-w05-fauna-starwisp-reeds     (32x32, 2x2, formClass A, decal=False)
  2. si-w05-ruin-wing-waystone       (32x48, 2x3, formClass B, decal=False)
  3. si-w05-rock-cloud-moss-trio     (32x32, 2x2, formClass B, decal=False)
  4. si-w05-flora-golden-leaf-carpet (32x32, 2x2, formClass C, decal=True)
  5. si-w05-flora-cloud-petal-mat    (32x32, 2x2, formClass C, decal=True)
  6. si-w05-water-sky-mirror-puddle  (32x32, 2x2, formClass C, decal=True)
  7. si-w05-flora-marble-mosaic-steps(32x32, 2x2, formClass C, decal=True)
  8. si-w05-flora-aether-clover-mat  (32x32, 2x2, formClass C, decal=True)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

DECAL_IDS = {
    "si-w05-flora-golden-leaf-carpet",
    "si-w05-flora-cloud-petal-mat",
    "si-w05-water-sky-mirror-puddle",
    "si-w05-flora-marble-mosaic-steps",
    "si-w05-flora-aether-clover-mat",
}


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky pixel cluster (never 1px salt-and-pepper)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def grounded_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2) -> None:
    """Paint an opaque 2px grounded contact shadow on NON-decal solid items only."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge_dist = min(dx - inset, (w - inset - 1) - dx)
                tone = 1 if (dy == h - 1 and (px // 3) % 2 == 1) or edge_dist < 2 or ((px // 4 + dy) % 3 == 0) else 0
                c.P(px, py, "ink", tone)


def sculpt_marble_mass(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    top_mat: str = "white",
    front_mat: str = "coolwhite",
    shd_mat: str = "stone",
    tt: int = 5,
    ft: int = 3,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 3/4 sky-marble boulder block with clear horizontal top plane & bevel."""
    nt = c.ramp_len(top_mat)
    nf = c.ramp_len(front_mat)
    ns = c.ramp_len(shd_mat)
    hi = min(nt - 1, tt + 1)

    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, top_mat, tt, s=seed + 13, scale=2, amt=0.38),
        )
    if w >= 5 and top_h >= 2:
        stamp_pad(c, x + 1, y + 1, max(2, (w * 2) // 5), max(2, top_h // 2), top_mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), top_mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - inset_l - inset_r)
        use_shd = dy >= front_h - 2
        m = shd_mat if use_shd else front_mat
        bt = max(1, min((ns if use_shd else nf) - 2, ft - (1 if dy >= front_h // 2 else 0)))
        c.F(
            x + inset_l,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, mm=m, b=bt: tex_cluster(wx, wy, mm, b, s=seed + 31, scale=2, amt=0.38),
        )

    if front_h >= 2:
        c.HL(x + 1, y + top_h, max(2, w - 2), shd_mat, max(1, min(ns - 2, ft)))
        rw = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw):
                px = x + w - rw - 1 + dx
                py = y + top_h + dy
                c.P(px, py, shd_mat, 1 if (dx + dy) % 3 == 0 else 2)


def paint_golden_moss(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, gold: bool = True, seed: int = 7) -> None:
    """Paint a stepped 3/4 emerald-and-golden sky-moss pad."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            bx, by = (x + dx) // 2, (y + dy) // 2
            r = h32(bx, by, seed) % 5
            if gold and dy < max(2, (h + 1) // 2) and dx < (w * 3) // 4 and r in (0, 1, 2):
                c.P(x + dx, y + dy, "yellow" if r != 2 else "orange", 4 if dy == 0 else 3)
            else:
                c.P(x + dx, y + dy, "moss" if r % 2 == 0 else "foliage", 4 if dy == 0 else (3 if dy < h - 1 else 2))
    c.HL(x + 1, y + h, max(2, w - 2), "foliage", 1)


def break_large_flat_runs(c: MaterialCanvas) -> None:
    """Break any uniform single-tone blocks with subtle +/-1 step 2px grain so fl <= 0.04."""
    for y in range(0, c.h, 2):
        for x in range(0, c.w, 2):
            g = c.get(x, y)
            if g is None or g[0] == "ink":
                continue
            mat, t = g
            same = 0
            for dy in range(-1, 3):
                for dx in range(-1, 3):
                    if c.get(x + dx, y + dy) == g:
                        same += 1
            if same >= 7:
                n = c.ramp_len(mat)
                nt = t - 1 if t >= n - 1 else (t + 1 if t <= 1 else (t + 1 if (x // 2 + y // 2) % 2 == 0 else t - 1))
                c.P(x, y, mat, max(0, min(n - 1, nt)))
                if c.get(x + 1, y) == g:
                    c.P(x + 1, y, mat, max(0, min(n - 1, nt)))


def cleanup_and_selout(c: MaterialCanvas, *, is_decal: bool = False) -> None:
    """Apply cluster cleanup and Derek Yu v3.1 top-left sunlit selective outline."""
    break_large_flat_runs(c)
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cx_mid, cy_mid = c.w * 0.50, c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if is_decal:
                # Soft ground-hugging decal shading: subtle 3/4 lower-edge thickness without harsh dark ring
                if dn_e and mat not in ("blue", "glass", "teal"):
                    if mat in ("white", "coolwhite", "cream"):
                        c.P(x, y, "stone", 2)
                    else:
                        c.P(x, y, mat, max(1, min(tone, 1)))
                elif rt_e and not up_e and mat not in ("blue", "glass", "teal", "yellow"):
                    c.P(x, y, mat, max(1, min(tone, tone - 1)))
                continue

            if mat in ("yellow", "orange", "teal") and (up_e or lf_e):
                continue
            if dn_e or (rt_e and not up_e and y >= cy_mid - 2):
                floor_t = 0 if y >= c.h - 5 else 1
                if mat in ("white", "coolwhite", "cream"):
                    c.P(x, y, "stone", floor_t + 1)
                else:
                    c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                if mat in ("white", "coolwhite"):
                    c.P(x, y, "coolwhite", min(tone, 2))
                else:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))


# ── 1. si-w05-fauna-starwisp-reeds (32x32, 2x2, decal=False) ───────────────────


def _draw_reed_stalk(
    c: MaterialCanvas,
    x_base: int,
    y_base: int,
    x_tip: int,
    y_tip: int,
    *,
    plume_mat: str = "yellow",
    lit_stalk: bool = True,
) -> None:
    """Paint a 2-3px swaying golden-emerald sky reed with a fluffy 3x5 celestial plume head."""
    steps = max(1, y_base - y_tip)
    for s in range(steps + 1):
        u = s / steps
        rx = int(round(x_base + (x_tip - x_base) * (u ** 1.25)))
        ry = y_base - s
        if u < 0.55:
            c.P(rx, ry, "midori" if lit_stalk else "green", 5 if lit_stalk else 3)
            c.P(rx + 1, ry, "green" if lit_stalk else "foliage", 3 if lit_stalk else 1)
        else:
            c.P(rx, ry, "yellow", 4 if lit_stalk else 3)
            c.P(rx + 1, ry, "midori", 3 if lit_stalk else 2)

    # Fluffy 3-4px golden cattail/feather plume head at tip
    stamp_pad(c, x_tip - 1, y_tip - 1, 3, 5, plume_mat, 4)
    c.R(x_tip - 1, y_tip - 1, 2, 3, "yellow", 5)
    c.R(x_tip, y_tip + 2, 2, 2, "orange", 3)


def build_fauna_starwisp_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 pale-gold reeds twinkling with floating yellow-and-cyan light motes."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Mossy pale sky-pebble & root hummock base (x=5..26, y=22..28)
    sculpt_marble_mass(c, 6, 22, 20, 3, 4, top_mat="coolwhite", front_mat="stone", shd_mat="pavement", tt=4, ft=2, seed=17)
    paint_golden_moss(c, 5, 21, 13, 4, gold=True, seed=21)
    paint_golden_moss(c, 16, 22, 11, 4, gold=False, seed=23)

    # 2. Swaying 3/4 reed blades & staggered golden plumes (5 distinct stalks + arching side blades)
    _draw_reed_stalk(c, 11, 23, 8, 6, plume_mat="yellow", lit_stalk=True)
    _draw_reed_stalk(c, 15, 23, 14, 4, plume_mat="yellow", lit_stalk=True)
    _draw_reed_stalk(c, 19, 24, 22, 7, plume_mat="orange", lit_stalk=False)
    _draw_reed_stalk(c, 9, 24, 5, 13, plume_mat="yellow", lit_stalk=True)
    _draw_reed_stalk(c, 22, 24, 26, 13, plume_mat="orange", lit_stalk=False)

    # Arching 2px lower emerald/gold ribbon leaves at base
    for dx, dy in ((7, 19), (6, 20), (4, 21), (13, 18), (12, 20), (17, 18), (18, 20), (24, 19), (26, 20)):
        c.R(dx, dy, 2, 2, "green" if dx < 16 else "foliage", 4 if dx < 16 else 2)

    # 3. Twinkling floating yellow starwisps & cyan aether light motes!
    # Bright golden-yellow starwisp motes (2x2 / 3x2 glowing cores)
    c.R(3, 7, 2, 2, "yellow", 5)
    c.P(4, 8, "orange", 4)
    c.R(18, 4, 3, 2, "yellow", 5)
    c.P(19, 4, "white", 6)
    c.R(27, 8, 2, 2, "yellow", 5)
    c.P(28, 9, "orange", 4)
    c.R(11, 13, 2, 2, "yellow", 5)

    # Glowing cyan-azure light motes
    c.R(5, 16, 2, 2, "teal", 5)
    c.P(6, 17, "blue", 4)
    c.R(24, 16, 3, 2, "teal", 5)
    c.P(25, 17, "blue", 4)
    c.R(16, 10, 2, 2, "teal", 5)

    cleanup_and_selout(c, is_decal=False)
    grounded_shadow(c, 5, 28, 22, h=2)
    return c


# ── 2. si-w05-ruin-wing-waystone (32x48, 2x3, decal=False) ─────────────────────


def build_ruin_wing_waystone(ramps: PaletteRamps) -> MaterialCanvas:
    """32x48: 3/4 weathered white sky-stone stele carved with a relief wing."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Stepped 3/4 carved marble pedestal plinth (x=4..27, y=34..43)
    sculpt_marble_mass(c, 4, 34, 24, 5, 5, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=31)
    # Upper plinth collar step (x=6..25, y=30..36)
    sculpt_marble_mass(c, 6, 30, 20, 4, 3, top_mat="cream", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=37)

    # 2. Thick 3/4 upright weathered marble stele monolith (x=7..24, y=5..32)
    # 7px-deep horizontal/bevelled 3/4 top cap (y=5..11) + 21px front carved slab (y=12..32)
    sculpt_marble_mass(c, 7, 5, 18, 7, 21, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=43)
    # Weathered asymmetric chip on upper-right corner of stele
    c.R(23, 5, 2, 2, None)
    c.R(21, 6, 3, 2, "stone", 3)

    # Sunlit 3px left stone chamfer thickness & shaded 3px right side wall
    for y in range(11, 32):
        c.P(7, y, "white", 6 if y < 22 else 5)
        c.P(8, y, "cream", 5 if y < 24 else 4)
        c.P(23, y, "stone", 2)
        c.P(24, y, "pavement", 1 if y > 20 else 2)

    # 3. Recessed carved tablet frame (x=10..21, y=13..30) with raised 3D celestial wing relief!
    c.R(10, 13, 12, 18, "stone", 2)
    c.HL(10, 13, 12, "pavement", 1)
    c.VL(10, 13, 18, "stone", 1)

    # Raised 3D white-and-gold celestial wing relief inside frame (sweeping upward left -> right)
    wing_feathers = [
        (11, 24, 4, 4, "cream", 5),   # Wing root shoulder
        (12, 20, 6, 4, "white", 6),   # Mid primary feather tier
        (13, 16, 7, 4, "white", 6),   # Upper primary feather sweep
        (16, 15, 4, 2, "white", 6),   # Wingtip feather crest
        (13, 23, 6, 2, "cream", 5),   # Secondary lower feather
        (14, 26, 4, 2, "coolwhite", 4),
    ]
    for fx, fy, fw, fh, fmat, ft in wing_feathers:
        stamp_pad(c, fx, fy, fw, fh, fmat, ft)
    # Feather separation shadow grooves & golden celestial trim + glowing cyan waystone gem!
    c.HL(13, 19, 6, "stone", 3)
    c.HL(13, 22, 6, "stone", 2)
    c.R(11, 25, 3, 3, "yellow", 5)
    c.P(12, 26, "orange", 4)
    # Glowing cyan aether compass gem above wing
    c.R(11, 15, 2, 3, "teal", 5)
    c.P(12, 16, "blue", 4)

    # 4. Golden & emerald sky-moss draping over top-left stele crown & lower-right plinth
    paint_golden_moss(c, 7, 5, 8, 4, gold=True, seed=53)
    paint_golden_moss(c, 4, 37, 8, 4, gold=True, seed=57)
    paint_golden_moss(c, 19, 38, 8, 4, gold=False, seed=61)

    cleanup_and_selout(c, is_decal=False)
    grounded_shadow(c, 4, 43, 24, h=2)
    return c


# ── 3. si-w05-rock-cloud-moss-trio (32x32, 2x2, decal=False) ───────────────────


def build_rock_cloud_moss_trio(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 cluster of pale sky pebbles capped with emerald and gold moss."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Dominant upper-left pale marble garden stone (x=3..19, y=5..24 -> 6px top plane!)
    sculpt_marble_mass(c, 3, 6, 16, 6, 12, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=11)
    paint_golden_moss(c, 4, 5, 13, 5, gold=True, seed=13)

    # 2. Medium mid-right pale marble stone (x=16..29, y=10..26 -> 5px top plane!)
    sculpt_marble_mass(c, 16, 11, 13, 5, 10, top_mat="cream", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=29)
    paint_golden_moss(c, 17, 10, 10, 4, gold=True, seed=31)

    # 3. Smaller foreground pebble nestled in front-center-left (x=9..21, y=18..28 -> 4px top plane!)
    sculpt_marble_mass(c, 9, 18, 12, 4, 6, top_mat="white", front_mat="cream", shd_mat="stone", tt=5, ft=3, seed=47)
    paint_golden_moss(c, 10, 17, 8, 3, gold=False, seed=53)

    # Tiny glowing golden floret & cyan pebble sparkle tucked in the moss seam
    c.R(14, 17, 2, 2, "yellow", 5)
    c.R(7, 23, 3, 2, "moss", 3)

    cleanup_and_selout(c, is_decal=False)
    grounded_shadow(c, 4, 24, 6, h=2)
    grounded_shadow(c, 9, 28, 13, h=2)
    grounded_shadow(c, 21, 26, 8, h=2)
    return c


# ── 4. si-w05-flora-golden-leaf-carpet (32x32, 2x2, decal=True) ────────────────


def paint_organic_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fn,
) -> None:
    """Paint an elliptical/scalloped 3/4 ground drift lobe (no boxy rectangle corners)."""
    for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            wobble = ((h32(x // 2, y // 2, int(cx * 7 + cy * 13)) % 5) - 2) * 0.08
            if dx * dx + dy * dy <= 1.0 + wobble:
                res = fn(x, y, dx, dy)
                if res is not None:
                    c.P(x, y, res[0], res[1])


def _leaf_shader(seed: int, tone_bias: int = 0):
    def _fn(x: int, y: int, dx: float, dy: float) -> tuple[str, int]:
        r = h32(x // 2, y // 2, seed) % 6
        if dy > 0.58:
            return ("cha" if r % 2 == 0 else "orange", max(1, 2 + tone_bias))
        if dy < -0.38 and dx < 0.45:
            return ("yellow", min(5, 5 + tone_bias))
        if r in (0, 1):
            return ("yellow", max(3, min(5, 4 + tone_bias)))
        if r in (2, 3):
            return ("orange", max(2, min(5, 4 + tone_bias)))
        return ("cha", max(2, min(6, 5 + tone_bias)))

    return _fn


def build_flora_golden_leaf_carpet(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 walkable decal: bright yellow-and-amber fallen leaf drift (>=35% transparent, zero foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    # Low damp moss flecks peeking around leaf drift
    stamp_pad(c, 5, 10, 5, 3, "moss", 3)
    stamp_pad(c, 21, 7, 4, 3, "foliage", 2)
    stamp_pad(c, 7, 22, 5, 3, "foliage", 2)
    stamp_pad(c, 22, 20, 4, 3, "moss", 3)

    # Connected S-curve wind-blown golden leaf drift + 2 organic satellite leaf fans
    lobes = [
        (8.0, 7.5, 5.2, 3.4, 11, 0),
        (14.5, 11.0, 6.2, 3.8, 17, 0),
        (17.5, 16.5, 6.5, 4.0, 29, 0),
        (12.5, 22.0, 6.2, 3.8, 43, 0),
        (23.5, 6.5, 3.8, 2.5, 53, 0),    # Upper-right satellite leaf swirl
        (23.5, 24.0, 4.0, 2.5, 61, -1),  # Bottom-right trailing fan
        (6.5, 17.0, 3.5, 2.4, 67, 0),    # Left eddy fan
    ]
    for cx, cy, rx, ry, sd, tb in lobes:
        paint_organic_lobe(c, cx, cy, rx, ry, _leaf_shader(sd, tb))

    # Crisp sunlit individual 3x2 golden leaf crests & dark amber pockets
    c.R(6, 6, 3, 2, "yellow", 5)
    c.R(14, 14, 4, 2, "yellow", 5)
    c.R(11, 21, 3, 2, "yellow", 5)
    c.R(22, 5, 3, 2, "yellow", 5)
    c.R(17, 18, 3, 2, "cha", 1)
    c.R(13, 12, 3, 2, "cha", 2)
    c.R(23, 24, 2, 2, "wood", 1)

    cleanup_and_selout(c, is_decal=True)
    return c


# ── 5. si-w05-flora-cloud-petal-mat (32x32, 2x2, decal=True) ───────────────────


def _petal_shader(seed: int):
    def _fn(x: int, y: int, dx: float, dy: float) -> tuple[str, int]:
        r = h32(x // 2, y // 2, seed) % 7
        if dy > 0.56 or r == 6:
            return ("foliage" if r % 2 else "green", 2 if dy > 0.56 else 3)
        if r in (0, 1):
            return ("white" if dy < 0.1 else "coolwhite", 6 if dy < 0 else 5)
        if r in (2, 3, 4):
            return ("pink", 5 if dy < -0.1 else (4 if dx < 0.35 else 3))
        return ("pink", 2)

    return _fn


def build_flora_cloud_petal_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 walkable decal: soft pink and white blossom petals scattered on grass."""
    c = MaterialCanvas(32, 32, ramps)

    lobes = [
        (9.0, 8.0, 5.4, 3.4, 11),
        (15.5, 13.0, 6.6, 4.2, 29),
        (22.0, 7.0, 4.4, 2.8, 19),
        (8.5, 19.5, 5.0, 3.2, 37),
        (21.5, 18.5, 5.2, 3.4, 43),
        (15.0, 23.5, 5.8, 3.4, 53),
    ]
    for cx, cy, rx, ry, sd in lobes:
        paint_organic_lobe(c, cx, cy, rx, ry, _petal_shader(sd))

    # Pure cloud-white 3x2 blossom highlights, golden stamen centers & deep turf crevices
    c.R(13, 11, 3, 2, "white", 6)
    c.R(15, 12, 2, 2, "yellow", 5)
    c.R(21, 6, 3, 2, "white", 6)
    c.R(8, 7, 2, 2, "yellow", 5)
    c.R(14, 22, 3, 2, "white", 6)
    c.R(21, 17, 2, 2, "yellow", 4)
    c.R(12, 15, 3, 2, "foliage", 1)
    c.R(16, 25, 3, 2, "foliage", 1)

    cleanup_and_selout(c, is_decal=True)
    return c


# ── 6. si-w05-water-sky-mirror-puddle (32x32, 2x2, decal=True) ─────────────────


def build_water_sky_mirror_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 walkable decal: sky-blue mirror puddle edged with white pebbles."""
    c = MaterialCanvas(32, 32, ramps)

    # Organic two-lobed 3/4 sky-mirror rain puddle across all 4 cells (leaves ~48% transparent border)
    lobes = [
        (13.5, 14.0, 9.5, 7.2),
        (20.0, 18.5, 7.8, 6.2),
    ]
    mask: set[tuple[int, int]] = set()
    for y in range(4, 28):
        for x in range(3, 29):
            d_min = min(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 for cx, cy, rx, ry in lobes)
            if d_min <= 1.0:
                mask.add((x, y))

    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        north_shore = (x, y - 1) not in mask
        north_2 = (x, y - 2) not in mask
        south_shore = (x, y + 1) not in mask
        if north_shore:
            # 1px recessed wet stone shoreline rim at top of puddle (3/4 shallow depth cue!)
            c.P(x, y, "stone", 3 if x < 17 else 2)
        elif north_2:
            c.P(x, y, "blue", 2)
        elif south_shore:
            c.P(x, y, "teal" if x < 18 else "blue", 4)
        else:
            # Sky-blue mirror water with diagonal cloud reflection band
            diag = x + y
            r = h32(x // 2, y // 2, 79) % 5
            if 24 <= diag <= 28:
                c.P(x, y, "white" if diag in (25, 26) else "coolwhite", 6 if diag == 26 else 5)
            elif 29 <= diag <= 32:
                c.P(x, y, "blue", 5)
            elif r == 0:
                c.P(x, y, "teal", 4)
            elif r in (1, 2):
                c.P(x, y, "blue", 4)
            else:
                c.P(x, y, "blue", 3)

    # Small 3/4 white-marble pebbles & damp emerald moss tufts edging the puddle shoreline
    pebbles = [
        (4, 7, 5, 3, "white", 5),
        (21, 7, 5, 3, "cream", 5),
        (3, 18, 5, 3, "white", 5),
        (24, 21, 5, 3, "coolwhite", 4),
        (11, 23, 5, 3, "white", 5),
    ]
    for px, py, pw, ph, pmat, pt in pebbles:
        stamp_pad(c, px, py, pw, ph, pmat, pt)
        c.HL(px + 1, py + ph - 1, max(2, pw - 2), "stone", 2)

    stamp_pad(c, 9, 5, 5, 3, "moss", 3)
    stamp_pad(c, 24, 11, 4, 3, "foliage", 2)
    stamp_pad(c, 7, 21, 4, 3, "moss", 3)

    cleanup_and_selout(c, is_decal=True)
    return c


# ── 7. si-w05-flora-marble-mosaic-steps (32x32, 2x2, decal=True) ───────────────


def _paint_stepping_slab(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, *, seed: int = 1) -> None:
    """Paint one rounded octagonal walkable 3/4 white-marble & gold mosaic stepping stone rimmed with emerald turf."""
    paint_organic_lobe(
        c,
        cx,
        cy + 0.6,
        rx + 1.1,
        ry + 1.0,
        lambda x, y, dx, dy: ("foliage" if dy > 0.25 else ("moss" if (x + y) % 2 == 0 else "green"), 2 if dy > 0.3 else 3),
    )

    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            if dx * dx + dy * dy <= 0.96:
                mat = "white" if (dx + dy < 0.45) else "cream"
                bt = 6 if (dy > 0.48 or (dx < -0.1 and dy < 0.1)) else 5
                t = tex_cluster(x, y, mat, bt, s=seed + 17, scale=2, amt=0.32)[1]
                c.P(x, y, mat, t)
            elif dx * dx + ((y - 1 - cy) / max(1.0, ry)) ** 2 <= 0.96 and y > cy:
                c.P(x, y, "stone", 2)

    mx, my = int(round(cx)) - 1, int(round(cy)) - 1
    c.R(mx, my, 3, 2, "yellow", 5)
    c.P(mx + 2, my + 1, "orange", 4)


def build_flora_marble_mosaic_steps(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 walkable decal: white marble stepping stones rimmed with green turf."""
    c = MaterialCanvas(32, 32, ramps)

    # Four staggered rounded 3/4 garden stepping slabs + soft turf bridges
    _paint_stepping_slab(c, 9.0, 7.5, 4.6, 2.8, seed=11)
    _paint_stepping_slab(c, 22.0, 9.0, 4.5, 2.7, seed=23)
    _paint_stepping_slab(c, 11.5, 17.5, 4.8, 2.9, seed=37)
    _paint_stepping_slab(c, 22.5, 22.0, 4.6, 2.8, seed=53)

    stamp_pad(c, 14, 11, 4, 3, "moss", 3)
    c.R(15, 12, 2, 2, "yellow", 5)
    stamp_pad(c, 16, 19, 4, 3, "green", 3)
    c.R(6, 13, 3, 2, "moss", 4)

    cleanup_and_selout(c, is_decal=True)
    return c


# ── 8. si-w05-flora-aether-clover-mat (32x32, 2x2, decal=True) ─────────────────


def _clover_shader(seed: int):
    def _fn(x: int, y: int, dx: float, dy: float) -> tuple[str, int]:
        r = h32(x // 2, y // 2, seed) % 5
        if dy > 0.58:
            return ("foliage", 1 if dx > 0 else 2)
        if dy < -0.35 and dx < 0.35:
            return ("green" if r % 2 == 0 else "moss", 4)
        if r in (0, 1):
            return ("green", 4 if dy < 0.1 else 3)
        if r == 2:
            return ("moss", 4)
        return ("foliage", 3 if dy < 0.35 else 2)

    return _fn


def build_flora_aether_clover_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 walkable decal: green clover patch dotted with cyan and gold blossoms."""
    c = MaterialCanvas(32, 32, ramps)

    lobes = [
        (9.0, 8.0, 5.2, 3.4, 13),
        (21.5, 8.0, 5.0, 3.3, 21),
        (15.5, 14.0, 6.8, 4.3, 33),
        (8.5, 20.5, 5.0, 3.3, 45),
        (22.5, 19.5, 5.0, 3.3, 57),
        (15.5, 23.5, 5.8, 3.5, 69),
    ]
    for cx, cy, rx, ry, sd in lobes:
        paint_organic_lobe(c, cx, cy, rx, ry, _clover_shader(sd))

    cyan_blooms = [(8, 7), (20, 7), (14, 13), (21, 18), (14, 23)]
    for bx, by in cyan_blooms:
        c.R(bx, by, 3, 2, "teal", 5)
        c.P(bx + 1, by, "white", 6)
        c.P(bx + 2, by + 1, "blue", 4)

    gold_blooms = [(12, 10), (7, 19), (18, 15), (23, 20)]
    for gx, gy in gold_blooms:
        c.R(gx, gy, 2, 2, "yellow", 5)
        c.P(gx + 1, gy + 1, "orange", 4)

    cleanup_and_selout(c, is_decal=True)
    return c


BUILDERS = {
    "si-w05-fauna-starwisp-reeds": build_fauna_starwisp_reeds,
    "si-w05-ruin-wing-waystone": build_ruin_wing_waystone,
    "si-w05-rock-cloud-moss-trio": build_rock_cloud_moss_trio,
    "si-w05-flora-golden-leaf-carpet": build_flora_golden_leaf_carpet,
    "si-w05-flora-cloud-petal-mat": build_flora_cloud_petal_mat,
    "si-w05-water-sky-mirror-puddle": build_water_sky_mirror_puddle,
    "si-w05-flora-marble-mosaic-steps": build_flora_marble_mosaic_steps,
    "si-w05-flora-aether-clover-mat": build_flora_aether_clover_mat,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for item_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        total_px = canvas.w * canvas.h
        opaque_px = sum(1 for y in range(canvas.h) for x in range(canvas.w) if canvas.on(x, y))
        trans_ratio = 1.0 - (opaque_px / total_px)
        if item_id in DECAL_IDS:
            assert trans_ratio >= 0.35, f"Decal {item_id} transparent ratio {trans_ratio:.2%} < 35%!"
            has_ink = any(canvas.get(x, y) and canvas.get(x, y)[0] == "ink" for y in range(canvas.h) for x in range(canvas.w))
            assert not has_ink, f"Decal {item_id} must have zero foot_shadow / ink!"
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}, transparent={trans_ratio:.1%})")


if __name__ == "__main__":
    main()
