#!/usr/bin/env python3
"""DE05 de05_b04 generator: Bioluminescent Mirage Crystals, Clay Cylinder Beehives,
Sunken Blue Amphora Ruin, & 5 Walkable Oasis/Desert Ground Decals.

Sprites (8, locked to fable-city.json):
  1. de-w05-fungi-mirage-crystal-glow (32x32, 2x2, formClass=A) [bright teal/blue glow hook]
  2. de-w05-craft-honey-clay-hives    (48x32, 3x2, formClass=B) [bright yellow honey hook]
  3. de-w05-ruin-sunken-jar-mosaic    (32x32, 2x2, formClass=B)
  4. de-w05-flora-palm-frond-mat      (32x32, 2x2, formClass=C, decal=True)
  5. de-w05-flora-bougainvillea-mat   (32x32, 2x2, formClass=C, decal=True)
  6. de-w05-water-oasis-puddle        (32x32, 2x2, formClass=C, decal=True) [blue water hook + basePng for v02]
  7. de-w05-flora-sandstone-steps     (32x32, 2x2, formClass=C, decal=True)
  8. de-w05-flora-desert-succulent-mat(32x32, 2x2, formClass=C, decal=True)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2x2 chamfered cluster block (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def sculpt_sandstone_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    top_mat: str = "cream",
    warm_mat: str = "straw",
    face_mat: str = "cedar",
    shd_mat: str = "cha",
    tt: int = 5,
    ft: int = 4,
    seed: int = 1,
) -> None:
    """Sculpt a warm 3/4 desert sandstone block/slab with clear horizontal top plane, sunlit bevel, & strata."""
    nt = c.ramp_len(top_mat)
    hi = min(nt - 1, tt + 1)

    for dy in range(top_h):
        inset_l = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        inset_r = 2 if (dy == 0 and w >= 8) else (1 if (dy == 1 and w >= 10) else 0)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + dy
            m_cur = warm_mat if (h32(wx // 3, wy // 2, seed + 7) % 3 == 0) else top_mat
            tb = min(c.ramp_len(m_cur) - 2, tt - (1 if dx > (w * 2) // 3 else 0))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 13, scale=3, amt=0.32)
            c.P(wx, wy, m_cur, max(2, min(c.ramp_len(m_cur) - 1, t)))

    if w >= 6 and top_h >= 3:
        stamp_pad(c, x + 2, y + 1, max(3, (w * 2) // 5), max(2, top_h // 2), top_mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), top_mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + top_h + dy
            rt_shd = dx >= (w * 2) // 3
            if dy == 0:
                c.P(wx, wy, shd_mat, 3 if not rt_shd else 2)
            else:
                m_cur = shd_mat if (rt_shd or (h32(wx // 4, wy // 2, seed + 29) % 3 == 0)) else face_mat
                tb = (ft - 2) if rt_shd else (ft - 1 if dy >= front_h - 2 else ft)
                tb = max(1, min(c.ramp_len(m_cur) - 2, tb))
                _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 41, scale=3, amt=0.34)
                c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))


def paint_oasis_moss(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, cool: bool = False, seed: int = 1) -> None:
    """Paint a damp 3/4 oasis moss/succulent cushion in 2-4px stepped clusters."""
    mat_a = "green" if cool else "moss"
    mat_b = "teal" if cool else "foliage"
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            mat = mat_b if (h32(wx // 3, wy // 2, seed) % 3 == 0) else mat_a
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 2)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 17, scale=3, amt=0.32)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, mat_a, 5)


def paint_spans_clustered(
    c: MaterialCanvas,
    x_off: int,
    y_off: int,
    spans: list[tuple[int, int]],
    mat_a: str,
    mat_b: str,
    base_t: int,
    *,
    seed: int = 1,
) -> None:
    """Paint an organic ground decal patch using 2-4px clusters (never flat solid bars)."""
    h = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        for dx in range(x0, x1 + 1):
            wx, wy = x_off + dx, y_off + dy
            mat = mat_b if (h32(wx // 3, wy // 2, seed) % 3 == 0) else mat_a
            n = c.ramp_len(mat)
            tb = max(1, min(n - 2, base_t + (1 if dy == 0 else (-1 if dy == h - 1 else 0))))
            _, t = tex_cluster(wx, wy, mat, tb, s=seed + 13, scale=3, amt=0.38)
            c.P(wx, wy, mat, max(0, min(n - 1, t)))


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque shadow modulated across ink/soil tones (ONLY for non-decals!)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 4 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("soil", 0) if band == 1 else ("ink", 1))
                c.P(px, py, mat, tone)


def polish_solid(c: MaterialCanvas, *, preserve_mats: tuple[str, ...] = ("ink", "yellow", "orange")) -> None:
    """Eliminate 1px isolated speckles and apply directional bottom-right sel-out on solid props."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in preserve_mats:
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
    cy_mid = c.h * 0.50
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in preserve_mats:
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


def polish_decal(c: MaterialCanvas, *, preserve_mats: tuple[str, ...] = ()) -> None:
    """Remove isolated 1px speckles while preserving soft walkable decal edges (ZERO foot_shadow)."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in preserve_mats:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])


# ═══════════════════════════════════════════════════════════════════════════
# 1. de-w05-fungi-mirage-crystal-glow (32x32, formClass=A)
# ═══════════════════════════════════════════════════════════════════════════


def paint_crystal_prism(c: MaterialCanvas, x0: int, y_top: int, w: int, h: int, *, tilt: int = 0) -> None:
    """Sculpt a faceted hexagonal 3/4 cyan-teal & cobalt-blue mirage crystal prism."""
    tip_h = max(3, w // 2 + 1)
    for dy in range(h):
        ox = int(round(tilt * (dy / max(1, h - 1))))
        if dy < tip_h:
            span = max(2, int(round(w * (dy + 1) / tip_h)))
            xl = x0 + (w - span) // 2 + ox
        else:
            span = w
            xl = x0 + ox
        for dx in range(span):
            fx = dx / max(1, span - 1)
            if dy < tip_h and fx < 0.55:
                # Sunlit/glowing top crystal termination facet!
                c.P(xl + dx, y_top + dy, "coolwhite" if fx < 0.28 else "teal", 5)
            elif fx < 0.34:
                # Left glowing cyan-teal prism facet
                c.P(xl + dx, y_top + dy, "teal", 5 if dy < h * 0.6 else 4)
            elif fx < 0.68:
                # Center translucent aqua-glass facet
                c.P(xl + dx, y_top + dy, "glass" if (dy // 3) % 2 == 0 else "teal", 5 if dy < h // 2 else 4)
            else:
                # Right deep cobalt-blue crystal refraction facet
                c.P(xl + dx, y_top + dy, "blue", 4 if dy < tip_h else (3 if dy < h - 3 else 2))


def paint_night_mushroom_34(c: MaterialCanvas, cx: int, cap_y: int, rx: int, cap_h: int, stem_h: int) -> None:
    """Sculpt a 3/4 night-blooming bioluminescent blue-teal desert mushroom cap with glowing spots."""
    sw = max(2, rx - 1)
    sx0 = cx - sw // 2
    sy0 = cap_y + cap_h - 1
    for dy in range(stem_h):
        for dx in range(sw):
            if dy == 0:
                c.P(sx0 + dx, sy0 + dy, "tile", 2)
            else:
                c.P(sx0 + dx, sy0 + dy, "coolwhite" if dx == 0 else "glass", 5 if dx == 0 else 4)
    for dy in range(cap_h):
        ny = (dy - cap_h * 0.55) / max(1.0, cap_h * 0.62)
        span = rx if dy == cap_h - 2 else max(2, int(round(rx * math.sqrt(max(0.10, 1.0 - ny * ny * 0.85)))))
        if dy == cap_h - 1:
            span = max(2, rx - 1)
        for dx in range(-span, span + 1):
            nx = dx / max(1.0, float(rx))
            if dy == cap_h - 1:
                c.P(cx + dx, cap_y + dy, "teal", 5 if abs(nx) < 0.55 else 3)  # glowing bioluminescent gill rim!
            elif nx < -0.25 and dy < cap_h - 2:
                c.P(cx + dx, cap_y + dy, "teal", 5)
            elif nx < 0.30:
                c.P(cx + dx, cap_y + dy, "blue", 5 if dy <= 1 else 4)
            else:
                c.P(cx + dx, cap_y + dy, "blue", 3 if dy < cap_h - 2 else 2)
    # Glowing >=2x2 cyan-white spore spots on cap
    c.R(cx - max(2, rx // 2), cap_y + 1, 2, 2, "coolwhite", 5)
    if rx >= 4:
        c.R(cx + 1, cap_y + 2, 2, 2, "teal", 5)


def build_fungi_mirage_crystal_glow(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-fungi-mirage-crystal-glow (32x32): 3/4 bioluminescent cyan-teal desert crystals & night-blooming caps."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Warm 3/4 desert sandstone outcrop cradle (x=3..28, y=15..27 -> clear 5px horizontal top plane!)
    sculpt_sandstone_34(c, 13, 14, 16, 5, 8, top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="cha", tt=5, ft=3, seed=17)
    sculpt_sandstone_34(c, 3, 19, 13, 4, 5, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="soil", tt=4, ft=3, seed=29)
    # Cyan-teal bioluminescent glow spill cast onto the horizontal sandstone top plane!
    stamp_pad(c, 13, 16, 8, 3, "teal", 4)
    c.R(15, 16, 4, 2, "glass", 5)

    # 2. Cluster of 3 angled faceted 3/4 cyan-teal & blue mirage crystal spires (glow hook!)
    paint_crystal_prism(c, 6, 9, w=5, h=13, tilt=1)     # left angled crystal
    paint_crystal_prism(c, 11, 3, w=6, h=17, tilt=0)    # tall central hero crystal spire
    paint_crystal_prism(c, 17, 8, w=5, h=12, tilt=-1)   # right companion crystal

    # 3. Night-blooming bioluminescent blue-teal desert mushroom caps nestled beside the sandstone
    paint_night_mushroom_34(c, 22, 13, rx=5, cap_h=6, stem_h=6)
    paint_night_mushroom_34(c, 9, 18, rx=4, cap_h=5, stem_h=5)
    paint_night_mushroom_34(c, 16, 20, rx=3, cap_h=4, stem_h=4)

    # Damp oasis moss & 2x2 floating mirage glow mote
    paint_oasis_moss(c, 19, 23, 8, 4, cool=True, seed=41)
    c.R(5, 5, 2, 2, "teal", 5)
    c.R(24, 8, 2, 2, "blue", 5)

    polish_solid(c, preserve_mats=("ink", "teal", "blue", "coolwhite", "glass"))
    clustered_foot_shadow(c, 3, 27, 26, h=2, seed=6)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 2. de-w05-craft-honey-clay-hives (48x32, formClass=B)
# ═══════════════════════════════════════════════════════════════════════════


def paint_clay_hive_cylinder(c: MaterialCanvas, x: int, y: int, length: int, h: int, *, seed: int = 1) -> None:
    """Sculpt a 3/4 horizontal sun-baked terracotta clay cylinder beehive (qadus) dripping bright yellow honey."""
    face_w = 6
    body_w = length - face_w + 1
    # 1. Horizontal 3/4 terracotta cylinder barrel extending up-left to front-right
    # Clear sunlit 3/4 curved upper cylinder top plane (top 4px) + shaded lower terracotta belly!
    for dy in range(h):
        inset = 1 if dy in (0, h - 1) else 0
        for dx in range(inset, body_w):
            wx, wy = x + dx, y + dy
            rib = (dx % 4 == 2)
            if dy <= 1:
                mat_b, tb = ("cream" if not rib else "aka", 5 if dy == 1 else 4)
            elif dy <= 3:
                mat_b, tb = ("aka" if not rib else "cha", 6 if not rib else 5)
            elif dy <= h - 3:
                mat_b, tb = ("brick" if not rib else "aka", 5 if dy == 4 else 4)
            else:
                mat_b, tb = ("brick", 3 if dy == h - 2 else 2)
            _, t = tex_cluster(wx, wy, mat_b, tb, s=seed + 11, scale=3, amt=0.25)
            c.P(wx, wy, mat_b, max(1, min(c.ramp_len(mat_b) - 1, t)))

    # 2. Foreshortened 3/4 circular clay end-plug face on front-right of cylinder + dark bee entrance hole
    cx_f = x + length - 3.2
    cy_f = y + (h - 1) / 2.0
    for py in range(y, y + h):
        for px in range(x + length - face_w, x + length + 1):
            dx_n = (px - cx_f) / 3.0
            dy_n = (py - cy_f) / (h * 0.50)
            d = dx_n * dx_n + dy_n * dy_n
            if d <= 1.06:
                if d >= 0.68:
                    c.P(px, py, "aka" if dy_n < 0 else "brick", 5 if dy_n < 0 else 3)
                else:
                    c.P(px, py, "straw" if dx_n < 0.2 else "cedar", 5 if dy_n < 0.2 else 4)
    # Bee entrance hole in lower-center of clay plug
    hx, hy = int(round(cx_f)) - 1, int(round(cy_f))
    c.R(hx, hy, 2, 2, "ink", 0)

    # 3. Thick glossy golden YELLOW honey dripping from the hive entrance & rim (honey hook!)
    c.R(hx - 1, hy + 2, 3, 3, "yellow", 5)
    c.HL(hx, hy + 3, 3, "yellow", 4)
    c.P(hx + 1, hy + 4, "orange", 4)


def build_craft_honey_clay_hives(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-craft-honey-clay-hives (48x32): 3/4 stacked sun-baked clay cylinder beehives dripping golden honey + bees."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Oasis herb & desert moss cushions flanking the clay apiary bench
    paint_oasis_moss(c, 2, 19, 9, 5, cool=True, seed=13)
    paint_oasis_moss(c, 37, 19, 8, 5, cool=False, seed=27)

    # 2. Low 3/4 sandstone-and-palmwood apiary bench (x=4..43, y=21..27 -> clear 3px horizontal top plane!)
    sculpt_sandstone_34(c, 4, 21, 39, 3, 4, top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="soil", tt=5, ft=3, seed=31)
    # Pooled golden honey puddle on the sandstone bench top!
    c.R(16, 22, 5, 2, "yellow", 5)
    c.R(29, 22, 5, 2, "yellow", 4)

    # 3. Bottom tier: 3 side-by-side 3/4 horizontal sun-baked clay cylinder beehives (y=13..22)
    paint_clay_hive_cylinder(c, 5, 13, length=13, h=9, seed=41)
    paint_clay_hive_cylinder(c, 17, 13, length=13, h=9, seed=53)
    paint_clay_hive_cylinder(c, 29, 13, length=12, h=9, seed=67)

    # 4. Upper stacked tier: 2 nested 3/4 clay cylinder beehives resting in the saddles + sun-shelter reed mat!
    paint_clay_hive_cylinder(c, 10, 6, length=13, h=8, seed=79)
    paint_clay_hive_cylinder(c, 23, 6, length=13, h=8, seed=89)
    # Woven palm-reed sun-mat draped over the top crown of the stacked clay hives (3/4 horizontal plane, y=4..7)
    for x in range(11, 34):
        mat_r = "straw" if (x // 2) % 2 == 0 else "cream"
        c.P(x, 4, mat_r, 5)
        c.P(x, 5, "straw" if mat_r == "cream" else "cha", 5 if x < 26 else 4)
    # Extra rich golden honey cascade dripping down between upper and lower hives!
    c.R(20, 11, 3, 4, "yellow", 5)
    c.P(21, 14, "orange", 4)

    # 5. Glazed turquoise-blue ceramic honey jar overflowing with bright yellow honey at front-right (x=38..44, y=19..26)
    c.R(39, 20, 5, 6, "teal", 4)
    c.VL(39, 20, 6, "teal", 5)
    c.VL(43, 20, 6, "blue", 2)
    c.R(39, 19, 5, 2, "yellow", 5)
    c.R(40, 21, 2, 2, "yellow", 4)

    # 6. Three chunky orbiting golden honeybees (2px yellow body + 1px darkwood stripe + 2px coolwhite wings)
    for bx, by in ((4, 6), (22, 1), (40, 6)):
        c.HL(bx, by, 2, "coolwhite", 5)
        c.HL(bx, by + 1, 2, "yellow", 5)
        c.P(bx + 2, by + 1, "darkwood", 1)

    polish_solid(c, preserve_mats=("ink", "yellow", "orange", "coolwhite"))
    clustered_foot_shadow(c, 4, 27, 40, h=2, seed=8)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 3. de-w05-ruin-sunken-jar-mosaic (32x32, formClass=B)
# ═══════════════════════════════════════════════════════════════════════════


def build_ruin_sunken_jar_mosaic(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-ruin-sunken-jar-mosaic (32x32): 3/4 half-buried glazed blue amphora jar beside carved desert ruin block."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Carved 3/4 ancient desert sandstone ruin block on left-rear (x=3..19, y=5..24 -> wide 6px horizontal mosaic top!)
    sculpt_sandstone_34(c, 3, 5, 16, 6, 13, top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha", tt=5, ft=4, seed=19)
    # Inlaid turquoise, cobalt & gold geometric mosaic pattern on the 3/4 horizontal top slab (y=6..9)
    c.R(6, 6, 10, 3, "cha", 3)
    c.R(7, 7, 3, 2, "teal", 5)
    c.R(10, 7, 2, 2, "yellow", 5)
    c.R(12, 7, 3, 2, "blue", 4)
    # Carved sunken sun-arch relief panel on the sandstone block front face (x=6..14, y=13..21)
    c.R(6, 13, 8, 8, "cha", 2)
    c.R(7, 14, 6, 6, "straw", 4)
    c.R(9, 16, 2, 3, "teal", 4)

    # 2. Tilted, half-buried 3/4 glazed cobalt-blue & turquoise amphora jar on right-foreground (x=14..29, y=10..26)
    # Amphora bulbous body (x=15..28, y=14..25)
    for y in range(14, 26):
        ny = (y - 19.5) / 6.0
        span = int(round(6.5 * math.sqrt(max(0.20, 1.0 - ny * ny * 0.85))))
        cx_j = 21
        for x in range(cx_j - span, cx_j + span + 1):
            fx = (x - (cx_j - span)) / max(1, 2 * span)
            if y in (16, 17):
                # Painted golden-ochre geometric shoulder wave band!
                c.P(x, y, "yellow" if fx < 0.55 else "orange", 5 if fx < 0.4 else 4)
            elif fx < 0.25:
                c.P(x, y, "glass" if y < 20 else "teal", 5)
            elif fx < 0.55:
                c.P(x, y, "blue", 5 if y < 19 else 4)
            elif fx < 0.82:
                c.P(x, y, "blue", 3)
            else:
                c.P(x, y, "navy", 2)

    # Tilted 3/4 flared amphora neck, golden lip rim, & dark hollow interior mouth (x=18..26, y=9..14)
    c.R(19, 11, 6, 3, "blue", 4)
    c.VL(19, 11, 3, "teal", 5)
    c.R(18, 9, 8, 3, "yellow", 5)
    c.HL(19, 10, 6, "ink", 0)       # 3/4 elliptical dark jar opening!
    c.HL(19, 11, 6, "orange", 4)    # front golden rim bevel
    # Curved glazed amphora ear handles flanking the neck
    c.R(16, 12, 2, 4, "teal", 5)
    c.R(26, 12, 2, 4, "blue", 3)

    # 3. Drifted warm desert sand dune bank burying the lower half of the amphora & ruin base (y=21..27)
    for y in range(21, 27):
        xl = 4 if y >= 23 else 11
        xr = 29 - (1 if y == 26 else 0)
        for x in range(xl, xr):
            if y == 21 and (x < 13 or x > 26):
                continue
            mat_s = "cream" if (x < 19 and y <= 23) else ("straw" if (x // 3 + y) % 2 == 0 else "cedar")
            tb = 5 if (x < 18 and y <= 24) else (4 if x < 24 else 3)
            _, t = tex_cluster(x, y, mat_s, tb, s=61, scale=3, amt=0.30)
            c.P(x, y, mat_s, max(2, min(c.ramp_len(mat_s) - 1, t)))

    # Hardy oasis succulent tuft & broken blue pottery sherd on the sand drift
    paint_oasis_moss(c, 4, 21, 7, 4, cool=True, seed=73)
    c.R(12, 24, 3, 2, "blue", 5)

    polish_solid(c, preserve_mats=("ink", "yellow", "orange"))
    clustered_foot_shadow(c, 3, 26, 26, h=2, seed=9)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 4. de-w05-flora-palm-frond-mat (32x32, formClass=C, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def paint_fallen_palm_frond(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    dry: bool = False,
    leaflet_side: int = 0,
) -> None:
    """Paint a fallen 3/4 feather palm frond with curved rachis spine & stepped 2-4px leaflets."""
    rib_mat = "cream" if dry else "straw"
    hi_mat = "straw" if dry else "green"
    lo_mat = "cedar" if dry else "foliage"
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * s / steps))
            py = int(round(y0 + (y1 - y0) * s / steps))
            c.R(px, py, 2, 2, rib_mat, 5)
            k = idx * steps + s
            if k % 3 == 0:
                if leaflet_side <= 0:
                    c.R(px - 2, py - 1, 3, 2, hi_mat, 5 if not dry else 4)
                    c.HL(px - 2, py + 1, 2, lo_mat, 2 if not dry else 3)
                if leaflet_side >= 0:
                    c.R(px + 1, py + 1, 3, 2, lo_mat, 4 if not dry else 3)
                    c.HL(px + 2, py + 3, 2, "foliage" if not dry else "wood", 1)


def paint_date_bunch(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a plump fallen cluster of golden-amber & ripe orange oasis dates (~5x4 px)."""
    c.HL(x + 1, y, 3, "yellow", 5)
    c.P(x, y + 1, "yellow", 5)
    c.P(x + 1, y + 1, "cream", 6)
    c.HL(x + 2, y + 1, 3, "orange", 5)
    c.HL(x, y + 2, 3, "orange", 4)
    c.HL(x + 3, y + 2, 2, "rooftile", 3)
    c.HL(x + 1, y + 3, 3, "wood", 1)


def build_flora_palm_frond_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-flora-palm-frond-mat (32x32, decal=True): Walkable 3/4 ground decal of fallen green-tan palm fronds & golden dates."""
    c = MaterialCanvas(32, 32, ramps)

    # Soft shaded dry-leaf litter cushions in each quadrant (~54% transparent ground breathing room, zero foot_shadow!)
    pads = (
        (3, 4, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "moss", "straw", 2, 11),
        (17, 3, [(2, 8), (0, 10), (0, 10), (1, 9), (3, 7)], "straw", "cedar", 3, 23),
        (17, 19, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "moss", "foliage", 2, 37),
        (3, 19, [(2, 8), (0, 10), (0, 10), (1, 9), (3, 7)], "cedar", "straw", 3, 49),
    )
    for px, py, spans, ma, mb, bt, s in pads:
        paint_spans_clustered(c, px, py, spans, ma, mb, bt, seed=s)

    # Crisscrossing green & sun-dried tan feather palm fronds spanning all 4 16x16 cells
    paint_fallen_palm_frond(c, [(3, 4), (9, 8), (15, 11)], dry=False, leaflet_side=0)
    paint_fallen_palm_frond(c, [(26, 4), (20, 8), (15, 13)], dry=True, leaflet_side=0)
    paint_fallen_palm_frond(c, [(4, 24), (10, 20), (16, 18)], dry=True, leaflet_side=0)
    paint_fallen_palm_frond(c, [(18, 20), (23, 23), (27, 26)], dry=False, leaflet_side=0)

    # Plump fallen golden-orange date bunches scattered among the fronds
    paint_date_bunch(c, 9, 4)
    paint_date_bunch(c, 22, 8)
    paint_date_bunch(c, 12, 14)
    paint_date_bunch(c, 6, 22)
    paint_date_bunch(c, 21, 18)

    polish_decal(c, preserve_mats=("cream", "yellow", "orange"))
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 5. de-w05-flora-bougainvillea-mat (32x32, formClass=C, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def paint_bougainvillea_bract(c: MaterialCanvas, x: int, y: int, *, crimson: bool = False) -> None:
    """Paint a 3-bract 3/4 crimson-pink bougainvillea paper blossom with tiny cream-gold star center (5x4 px)."""
    hi_m = "red" if crimson else "pink"
    lo_m = "maple" if crimson else "red"
    c.HL(x + 1, y, 3, hi_m, 5)
    c.HL(x, y + 1, 2, hi_m, 5)
    c.P(x + 2, y + 1, "cream", 6)
    c.P(x + 3, y + 1, "yellow", 5)
    c.P(x + 4, y + 1, hi_m, 4)
    c.HL(x, y + 2, 2, hi_m, 4)
    c.HL(x + 2, y + 2, 3, lo_m, 4 if not crimson else 3)
    c.HL(x + 1, y + 3, 3, lo_m, 2)


def build_flora_bougainvillea_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-flora-bougainvillea-mat (32x32, decal=True): Walkable 3/4 scattered crimson-pink blossom petal drift."""
    c = MaterialCanvas(32, 32, ramps)

    # Oasis green leaf & shaded crimson-petal cushions across all 4 quadrants (~52% transparent!)
    beds = (
        (2, 3, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "foliage", "maple", 2, 13),
        (17, 2, [(2, 9), (0, 10), (0, 11), (1, 9), (3, 7)], "maple", "pink", 3, 29),
        (9, 11, [(2, 10), (0, 12), (0, 12), (1, 11), (3, 9)], "foliage", "green", 2, 43),
        (2, 19, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "maple", "foliage", 2, 57),
        (17, 18, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "foliage", "maple", 2, 71),
    )
    for bx, by, spans, ma, mb, bt, s in beds:
        paint_spans_clustered(c, bx, by, spans, ma, mb, bt, seed=s)

    # Wind-drifted 2-4px crimson & magenta-pink petal clusters + crisp green oasis leaves
    drifts = (
        (3, 5, 3, 2, "pink", 5),
        (9, 7, 3, 2, "green", 4),
        (18, 6, 4, 2, "pink", 4),
        (23, 4, 3, 2, "red", 4),
        (10, 14, 3, 2, "green", 5),
        (18, 13, 3, 2, "pink", 5),
        (4, 22, 4, 2, "pink", 4),
        (10, 20, 3, 2, "green", 4),
        (18, 22, 4, 2, "red", 4),
        (23, 20, 3, 2, "pink", 5),
    )
    for dx, dy, dw, dh, dm, dt in drifts:
        c.R(dx, dy, dw, dh, dm, dt)

    # Whole 3-bract crimson & bright-pink bougainvillea blossoms
    paint_bougainvillea_bract(c, 5, 3, crimson=False)
    paint_bougainvillea_bract(c, 19, 2, crimson=True)
    paint_bougainvillea_bract(c, 13, 11, crimson=False)
    paint_bougainvillea_bract(c, 8, 12, crimson=True)
    paint_bougainvillea_bract(c, 5, 19, crimson=True)
    paint_bougainvillea_bract(c, 20, 18, crimson=False)
    paint_bougainvillea_bract(c, 23, 22, crimson=True)

    polish_decal(c, preserve_mats=("cream", "yellow"))
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 6. de-w05-water-oasis-puddle (32x32, formClass=C, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def build_water_oasis_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-water-oasis-puddle (32x32, decal=True): Walkable 3/4 clear blue oasis seep puddle rimmed with green moss.
    Occupies all 4 16x16 cells (basePng for -v2/-v3 in de05_v02).
    """
    c = MaterialCanvas(32, 32, ramps)

    # 1. Organic damp oasis moss & wet sandy-verge rims across all 4 quadrants (~51% transparent!)
    rim_lobes = (
        (2, 3, [(3, 11), (1, 13), (0, 14), (0, 14), (0, 14), (1, 13), (2, 12), (4, 10)], "moss", "foliage", 2, 17),
        (18, 2, [(2, 9), (0, 11), (0, 11), (0, 11), (1, 10), (3, 8)], "straw", "moss", 3, 31),
        (9, 13, [(3, 16), (1, 18), (0, 19), (0, 19), (0, 19), (0, 18), (1, 17), (2, 16), (4, 14), (6, 12)], "moss", "green", 2, 47),
        (2, 20, [(2, 9), (0, 11), (0, 11), (0, 11), (1, 10), (3, 8)], "foliage", "moss", 2, 63),
    )
    for rx, ry, spans, ma, mb, bt, s in rim_lobes:
        paint_spans_clustered(c, rx, ry, spans, ma, mb, bt, seed=s)

    # 2. Clear sparkling BLUE & turquoise oasis spring seep water interior (rich blue hook, fl <= 0.03!)
    water_lobes = (
        (3, 4, [(3, 9), (1, 11), (0, 12), (0, 12), (0, 12), (2, 10)]),
        (19, 3, [(2, 7), (0, 9), (0, 9), (2, 7)]),
        (10, 14, [(3, 14), (1, 16), (0, 17), (0, 17), (0, 17), (0, 16), (1, 15), (3, 13)]),
        (3, 21, [(2, 7), (0, 9), (0, 9), (2, 7)]),
    )
    for wx0, wy0, spans in water_lobes:
        for dy, (x0, x1) in enumerate(spans):
            for dx in range(x0, x1 + 1):
                px, py = wx0 + dx, wy0 + dy
                band = ((px // 3) + (py // 2) + h32(px // 3, py // 2, 59)) % 4
                if dy == 0:
                    c.P(px, py, "teal" if band % 2 == 0 else "blue", 2)
                elif dx in (x0, x1):
                    c.P(px, py, "teal", 4 if band < 2 else 3)
                else:
                    tone = 5 if band == 0 else (4 if band == 1 else (3 if band == 2 else 2))
                    c.P(px, py, "blue", tone)

    # Sky reflection ripples & tiny floating pink bougainvillea petal / emerald duckweed clusters
    c.R(6, 6, 4, 2, "glass", 5)
    c.HL(7, 6, 3, "coolwhite", 5)
    c.R(21, 4, 3, 2, "coolwhite", 5)
    c.R(15, 16, 4, 2, "glass", 5)
    c.HL(16, 16, 3, "coolwhite", 5)
    c.R(21, 19, 4, 2, "glass", 4)
    c.R(5, 22, 3, 2, "glass", 5)

    # Floating oasis pink blossom petal & bright green water-clover leaf
    c.R(12, 19, 3, 2, "pink", 5)
    c.P(13, 19, "white", 6)
    c.R(10, 7, 3, 2, "green", 5)

    polish_decal(c, preserve_mats=("white", "coolwhite", "pink"))
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 7. de-w05-flora-sandstone-steps (32x32, formClass=C, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def paint_stepping_slab_34(c: MaterialCanvas, x: int, y: int, w: int, top_h: int, *, mosaic: bool = True, seed: int = 1) -> None:
    """Sculpt a low walkable 3/4 carved warm sandstone stepping slab (clear horizontal top + 2px front thickness)."""
    sculpt_sandstone_34(
        c, x, y, w, top_h, 2,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=3, seed=seed,
    )
    if mosaic and w >= 9 and top_h >= 5:
        mx, my = x + w // 2 - 2, y + top_h // 2 - 1
        c.R(mx, my, 4, 2, "cha", 3)
        c.R(mx + 1, my, 2, 2, "teal", 4)


def build_flora_sandstone_steps(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-flora-sandstone-steps (32x32, decal=True): Walkable 3/4 warm carved sandstone stepping slabs edged with grass tufts."""
    c = MaterialCanvas(32, 32, ramps)

    # 4 staggered flat-topped 3/4 sandstone stepping stones curving diagonally across the 4 cells (~52% transparent!)
    paint_stepping_slab_34(c, 3, 3, w=11, top_h=5, mosaic=True, seed=13)
    paint_stepping_slab_34(c, 17, 4, w=10, top_h=5, mosaic=False, seed=29)
    paint_stepping_slab_34(c, 15, 16, w=12, top_h=6, mosaic=True, seed=43)
    paint_stepping_slab_34(c, 3, 19, w=10, top_h=5, mosaic=False, seed=59)

    # Lush oasis grass tufts & deep-shaded moss crevices hugging the slab edges (provides rich green + dL >= 42!)
    grass_spots = (
        (2, 8, 5, 3, True, 71),
        (13, 6, 5, 3, False, 79),
        (24, 9, 5, 3, True, 83),
        (12, 20, 4, 3, True, 89),
        (25, 21, 5, 3, False, 97),
        (3, 25, 6, 3, True, 103),
    )
    for gx, gy, gw, gh, cool_b, gs in grass_spots:
        paint_oasis_moss(c, gx, gy, gw, gh, cool=cool_b, seed=gs)
        c.HL(gx + 1, gy + gh - 1, max(2, gw - 2), "foliage", 0)  # deep grass root shadow for crisp contrast

    # Tiny yellow desert buttercup beside stepping stone
    c.R(14, 7, 2, 2, "yellow", 5)
    c.R(26, 21, 2, 2, "yellow", 5)

    polish_decal(c, preserve_mats=("teal", "yellow"))
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 8. de-w05-flora-desert-succulent-mat (32x32, formClass=C, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def paint_succulent_rosette_34(c: MaterialCanvas, cx: int, cy: int, *, large: bool = True, teal_var: bool = True) -> None:
    """Sculpt a chunky 3/4 desert echeveria/agave succulent rosette (zero 1px noise)."""
    m_hi = "teal" if teal_var else "green"
    m_lo = "midori" if teal_var else "foliage"
    if large:
        # Outer radiating fleshy leaves (~9x7 px)
        c.R(cx - 1, cy - 3, 3, 2, m_hi, 5)
        c.R(cx - 4, cy - 1, 3, 3, m_hi, 5)
        c.R(cx + 2, cy - 1, 3, 3, m_hi, 4)
        c.R(cx - 3, cy + 2, 3, 2, m_lo, 3)
        c.R(cx + 1, cy + 2, 3, 2, m_lo, 2)
        c.HL(cx - 1, cy + 3, 3, "foliage", 0)
        # Plump inner rosette crown
        c.R(cx - 1, cy - 1, 3, 3, m_hi, 5)
        c.P(cx, cy, "coolwhite" if teal_var else "moss", 5)
    else:
        c.R(cx - 1, cy - 2, 3, 2, m_hi, 5)
        c.R(cx - 2, cy, 2, 2, m_hi, 4)
        c.R(cx + 1, cy, 2, 2, m_lo, 3)
        c.HL(cx - 1, cy + 2, 3, "foliage", 1)
        c.R(cx - 1, cy - 1, 2, 2, "moss", 5)


def paint_sand_flower_34(c: MaterialCanvas, x: int, y: int, *, coral: bool = False) -> None:
    """Paint a bright 4x4 3/4 golden-yellow or coral-orange desert sand-flower."""
    m_p = "orange" if coral else "yellow"
    c.HL(x + 1, y, 2, m_p, 5)
    c.P(x, y + 1, m_p, 5)
    c.HL(x + 1, y + 1, 2, "white" if coral else "orange", 6 if coral else 4)
    c.P(x + 3, y + 1, m_p, 4)
    c.HL(x, y + 2, 2, m_p, 4)
    c.HL(x + 2, y + 2, 2, "cha", 4)
    c.HL(x + 1, y + 3, 2, "foliage", 1)


def build_flora_desert_succulent_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """de-w05-flora-desert-succulent-mat (32x32, decal=True): Walkable 3/4 cluster of desert succulents & yellow sand-flowers."""
    c = MaterialCanvas(32, 32, ramps)

    # Warm sandy-pebble & low moss cushions across the 4 quadrants (~53% transparent!)
    cushions = (
        (3, 3, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "straw", "moss", 3, 19),
        (17, 3, [(2, 8), (0, 10), (0, 10), (1, 9), (3, 7)], "moss", "cedar", 3, 31),
        (10, 12, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "foliage", "moss", 2, 47),
        (3, 18, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "moss", "straw", 3, 61),
        (17, 18, [(2, 9), (0, 11), (0, 11), (1, 10), (3, 8)], "straw", "moss", 3, 73),
    )
    for cx0, cy0, spans, ma, mb, bt, s in cushions:
        paint_spans_clustered(c, cx0, cy0, spans, ma, mb, bt, seed=s)

    # Plump 3/4 blue-green & jade desert succulent rosettes
    paint_succulent_rosette_34(c, 7, 6, large=True, teal_var=True)
    paint_succulent_rosette_34(c, 22, 6, large=False, teal_var=False)
    paint_succulent_rosette_34(c, 15, 14, large=True, teal_var=False)
    paint_succulent_rosette_34(c, 7, 21, large=False, teal_var=True)
    paint_succulent_rosette_34(c, 22, 21, large=True, teal_var=True)

    # Cheerful golden-yellow & coral desert sand-flowers
    paint_sand_flower_34(c, 11, 4, coral=False)
    paint_sand_flower_34(c, 18, 4, coral=False)
    paint_sand_flower_34(c, 9, 13, coral=True)
    paint_sand_flower_34(c, 19, 13, coral=False)
    paint_sand_flower_34(c, 10, 21, coral=False)
    paint_sand_flower_34(c, 17, 22, coral=True)

    polish_decal(c, preserve_mats=("white", "coolwhite", "yellow", "orange"))
    return c


BUILDERS = (
    ("de-w05-fungi-mirage-crystal-glow", build_fungi_mirage_crystal_glow),
    ("de-w05-craft-honey-clay-hives", build_craft_honey_clay_hives),
    ("de-w05-ruin-sunken-jar-mosaic", build_ruin_sunken_jar_mosaic),
    ("de-w05-flora-palm-frond-mat", build_flora_palm_frond_mat),
    ("de-w05-flora-bougainvillea-mat", build_flora_bougainvillea_mat),
    ("de-w05-water-oasis-puddle", build_water_oasis_puddle),
    ("de-w05-flora-sandstone-steps", build_flora_sandstone_steps),
    ("de-w05-flora-desert-succulent-mat", build_flora_desert_succulent_mat),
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
