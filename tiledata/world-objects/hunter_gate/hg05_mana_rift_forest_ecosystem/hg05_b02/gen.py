#!/usr/bin/env python3
"""Hunter Gate mana-rift forest ecosystem micro-batch hg05_b02 (2 sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
  - hg-w05-tree-prism-pine (48x64): Tiered 3/4 dark-teal pine with glowing cyan crystal frost tips & cool-slate bark.
  - hg-w05-tree-mana-birch (32x64): Twin silver-barked 3/4 birch trunks with navy bark eyes, seafoam-mint canopy & glowing blue root runes.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b02/pieces"


def paint_clay_lobe(
    c: MaterialCanvas,
    ellipses: list[tuple[float, float, float, float]],
    tones: list[tuple[str, int]],
    *,
    light: tuple[float, float] = (-0.62, -0.78),
    crevice_under: bool = True,
    frost_crest: bool = False,
    seed: int = 0,
) -> set[tuple[int, int]]:
    """Sculpt a multi-ellipsoid 3D clay mass with contiguous 3-6px clusters & directional sel-out.

    `tones` has 5 ordered (mat, step) entries from [0]=deepest overhang shadow -> [4]=brightest top-left highlight.
    Never wraps sunlit top-left crowns in dark outlines.
    """
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for idx, (cx, cy, rx, ry) in enumerate(ellipses):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(c.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(c.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x + 0.5 - cx) / max(rx, 0.5)
                dy = (y + 0.5 - cy) / max(ry, 0.5)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pts.get((x, y))
                    if prev is None or d < prev[3] * 0.92 or idx > prev[0]:
                        pts[(x, y)] = (idx, dx, dy, d)

    lx, ly = light
    filled = set(pts.keys())
    for (x, y), (idx, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        macro = ((h32(x // 3, y // 3, seed + idx * 17) % 100) / 100.0 - 0.5) * 0.28
        lit = (dx * lx + dy * ly) * 0.82 + nz * 0.36 + macro
        if frost_crest and lit > 0.74 and dy < -0.15:
            c.P(x, y, "glass", 6 if dx < -0.1 else 5)
            continue
        if frost_crest and lit > 0.56 and dy < 0.05:
            c.P(x, y, "glass", 5 if dx < 0.0 else 4)
            continue
        if lit > 0.66:
            ti = 4
        elif lit > 0.30:
            ti = 3
        elif lit > -0.08:
            ti = 2
        elif lit > -0.44:
            ti = 1
        else:
            ti = 0
        mat, step = tones[ti]
        c.P(x, y, mat, step)

    # Directional sel-out: ONLY shaded bottom/right overhangs get dark step 0/1;
    # sunlit top-left crowns stay open and luminous.
    for (x, y), (_idx, dx, dy, _d) in pts.items():
        dn_out = (x, y + 1) not in filled
        rt_out = (x + 1, y) not in filled
        up_out = (x, y - 1) not in filled
        lf_out = (x - 1, y) not in filled
        if dn_out and dy > 0.15:
            mat, step = tones[0]
            c.P(x, y, mat, step)
        elif rt_out and dx > 0.25 and not up_out:
            mat, step = tones[0 if dy > 0.1 else 1]
            c.P(x, y, mat, step)
        elif (up_out or lf_out) and (dx * lx + dy * ly) > 0.25:
            g = c.get(x, y)
            if g is not None and g[0] == "glass":
                c.P(x, y, "glass", 6 if up_out and dx < 0.1 else 5)
            else:
                mat, step = tones[3]
                c.P(x, y, mat, step)

    # Cast 1-2px crevice shadow onto pre-existing foliage directly underneath this lobe's bottom overhang
    if crevice_under:
        for (x, y), (_idx, _dx, dy, _d) in pts.items():
            if dy > 0.25 and (x, y + 1) not in filled:
                for sy in (y + 1, y + 2):
                    if (x, sy) not in filled and c.on(x, sy):
                        g = c.get(x, sy)
                        if g and g[0] in ("foliage", "teal", "green", "lawn", "midori", "glass"):
                            c.P(x, sy, tones[0][0], tones[0][1])
    return filled


def paint_thick_segment(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r0: float,
    r1: float,
    mat: str,
    tones: tuple[int, int, int, int],
) -> None:
    """Chunky 3/4 cylindrical limb/trunk/root segment (lit left/top, mid core, shaded right/bottom)."""
    t_dark, t_shd, t_mid, t_lit = tones
    steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 4)
    pts: dict[tuple[int, int], float] = {}
    vx, vy = x1 - x0, y1 - y0
    nx_l, ny_l = -0.707, -0.707
    for s in range(steps + 1):
        u = s / steps
        cx = x0 + vx * u
        cy = y0 + vy * u
        r = r0 + (r1 - r0) * u
        ir = int(math.ceil(r + 1))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                px, py = int(round(cx)) + dx, int(round(cy)) + dy
                if not (0 <= px < c.w and 0 <= py < c.h):
                    continue
                ddx = (px + 0.5 - cx) / max(r, 0.5)
                ddy = (py + 0.5 - cy) / max(r, 0.5)
                if ddx * ddx + ddy * ddy <= 1.0:
                    proj = ddx * nx_l + ddy * ny_l
                    prev = pts.get((px, py))
                    if prev is None or proj > prev:
                        pts[(px, py)] = proj
    for (px, py), proj in pts.items():
        if proj > 0.36:
            t = t_lit
        elif proj > -0.12:
            t = t_mid
        elif proj > -0.52:
            t = t_shd
        else:
            t = t_dark
        c.P(px, py, mat, t)


def paint_prism_shard(
    c: MaterialCanvas,
    bx: int,
    by: int,
    tx: int,
    ty: int,
    half_w: int,
) -> None:
    """Chunky (>=3-5px) faceted 3/4 mana crystal prism with lit top-left facet & shaded right facet."""
    h = max(2, by - ty)
    for step in range(h + 1):
        u = step / max(1, h)
        cy = by - step
        cx = round(bx + (tx - bx) * u)
        hw = max(1, round(half_w * (1.0 - 0.50 * (u ** 1.4))))
        for dx in range(-hw, hw + 1):
            px = cx + dx
            if u > 0.80:
                c.P(px, cy, "glass", 6 if dx <= 0 else 5)
            elif dx < 0:
                c.P(px, cy, "glass", 6 if (dx == -hw or u > 0.5) else 5)
            elif dx == 0:
                c.P(px, cy, "glass", 6 if u > 0.35 else 4)
            else:
                c.P(px, cy, "glass", 2 if (dx == hw and u < 0.72) else 3)


def build_prism_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-prism-pine (48x64): Tiered 3/4 dark-teal pine dusted with glowing cyan crystal frost tips."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Dark cool-slate trunk & chunky 3/4 buttress roots (kuro ramp: 0 darkest .. 7 brightest)
    paint_thick_segment(c, 21.5, 54.0, 13.5, 59.0, 2.6, 1.7, "kuro", (1, 2, 4, 5))
    paint_thick_segment(c, 26.0, 54.0, 34.5, 59.0, 2.5, 1.7, "kuro", (0, 1, 3, 4))
    paint_thick_segment(c, 23.5, 54.5, 22.5, 60.0, 2.6, 1.8, "kuro", (1, 2, 3, 5))
    # Continuous central trunk + inner dark-pine spine up to y=12 (prevents any sky holes between tiers!)
    paint_thick_segment(c, 24.0, 56.0, 24.0, 12.0, 4.4, 2.2, "kuro", (0, 1, 3, 5))
    paint_thick_segment(c, 24.0, 41.0, 24.0, 13.0, 11.5, 4.5, "foliage", (0, 0, 1, 1))

    # Contiguous 3-5px vertical slate-bark plates & deep bark crevices on lower visible trunk
    c.R(20, 46, 2, 9, "kuro", 5)
    c.R(22, 46, 2, 10, "kuro", 3)
    c.R(24, 47, 2, 9, "kuro", 1)
    c.R(26, 46, 2, 10, "kuro", 2)
    c.R(27, 47, 2, 8, "kuro", 0)
    c.R(19, 43, 10, 3, "kuro", 0)

    # Basal prism mana-crystal outcrops flanking the cool-slate roots
    paint_prism_shard(c, 15, 58, 11, 50, 2)
    paint_prism_shard(c, 18, 59, 16, 53, 2)
    paint_prism_shard(c, 32, 59, 36, 52, 2)

    pine_low = [("foliage", 0), ("foliage", 1), ("teal", 1), ("teal", 2), ("teal", 3)]
    pine_mid = [("foliage", 0), ("foliage", 1), ("foliage", 2), ("teal", 2), ("teal", 4)]
    pine_top = [("foliage", 1), ("teal", 1), ("teal", 2), ("teal", 3), ("teal", 4)]

    # 2. Tier 1 (Lowest widest 3/4 conifer skirt, y=34..49, bowing forward in center)
    paint_clay_lobe(c, [(10.0, 40.5, 6.5, 4.8), (6.8, 42.6, 4.6, 3.4)], pine_low, frost_crest=True, crevice_under=False, seed=11)
    paint_clay_lobe(c, [(38.0, 41.0, 6.3, 4.8), (41.0, 43.0, 4.4, 3.3)], pine_low, crevice_under=False, seed=13)
    paint_clay_lobe(c, [(16.5, 42.8, 6.8, 5.0), (13.0, 44.8, 4.6, 3.3)], pine_low, frost_crest=True, crevice_under=False, seed=17)
    paint_clay_lobe(c, [(31.5, 43.0, 6.8, 5.0), (35.0, 45.0, 4.5, 3.3)], pine_low, crevice_under=False, seed=19)
    paint_clay_lobe(
        c,
        [(24.0, 44.0, 7.4, 5.2), (20.2, 45.4, 4.8, 3.4), (27.8, 45.4, 4.8, 3.4)],
        pine_low,
        frost_crest=True,
        crevice_under=False,
        seed=23,
    )

    # 3. Tier 2 (Lower-mid 3/4 bough whorl, y=24..38, overlapping Tier 1 solidly)
    paint_clay_lobe(c, [(12.2, 31.2, 6.2, 4.8), (9.2, 33.2, 4.4, 3.3)], pine_mid, frost_crest=True, seed=31)
    paint_clay_lobe(c, [(35.8, 31.6, 6.2, 4.8), (38.6, 33.6, 4.4, 3.3)], pine_mid, seed=37)
    paint_clay_lobe(c, [(18.2, 33.2, 6.4, 4.9), (14.8, 34.8, 4.4, 3.2)], pine_mid, frost_crest=True, seed=41)
    paint_clay_lobe(c, [(29.8, 33.4, 6.4, 4.9), (33.2, 35.0, 4.4, 3.2)], pine_mid, seed=43)
    paint_clay_lobe(c, [(24.0, 34.2, 6.8, 5.0), (21.2, 35.5, 4.4, 3.2)], pine_mid, frost_crest=True, seed=47)

    # 4. Tier 3 (Upper-mid 3/4 bough whorl, y=14..27)
    paint_clay_lobe(c, [(15.2, 21.5, 5.8, 4.6), (12.4, 23.4, 4.0, 3.2)], pine_top, frost_crest=True, seed=53)
    paint_clay_lobe(c, [(32.8, 22.0, 5.8, 4.6), (35.4, 23.8, 4.0, 3.2)], pine_mid, seed=59)
    paint_clay_lobe(c, [(20.2, 23.0, 5.8, 4.6), (27.8, 23.2, 5.8, 4.6)], pine_top, frost_crest=True, seed=61)
    paint_clay_lobe(c, [(24.0, 23.8, 6.2, 4.7)], pine_top, frost_crest=True, seed=67)

    # 5. Tier 4 (Crown whorl + small crystalline frost spire tip, y=3..17)
    paint_clay_lobe(c, [(19.2, 13.5, 5.0, 4.2), (16.5, 15.2, 3.8, 3.0)], pine_top, frost_crest=True, seed=71)
    paint_clay_lobe(c, [(28.8, 14.0, 5.0, 4.2), (31.5, 15.6, 3.8, 3.0)], pine_mid, seed=73)
    paint_clay_lobe(c, [(24.0, 11.8, 5.4, 4.6), (24.0, 8.6, 3.8, 3.4)], pine_top, frost_crest=True, seed=79)

    # Crisp 3-4px prism crystal buds crowning the apex and outer bough tips (organic angled shards)
    paint_prism_shard(c, 24, 7, 24, 3, 1)
    crystal_buds = [
        (7, 41),
        (39, 41),
        (10, 31),
        (36, 32),
        (13, 21),
        (33, 22),
        (17, 12),
        (29, 13),
    ]
    for bx, by in crystal_buds:
        sun = bx < 24
        c.R(bx, by, 3, 2, "glass", 6 if sun else 5)
        c.R(bx + (0 if sun else 1), by + 2, 2, 1, "glass", 4 if sun else 3)

    # Grounded 2px opaque contact shadow under roots & basal crystals
    c.foot_shadow(10, 59, 28, h=2, mat="ink", t=0)
    c.foot_shadow(13, 60, 22, h=2, mat="ink", t=0)
    return c


def build_mana_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-mana-birch (32x64): Twin silver-barked 3/4 birch trunks, navy eyes, seafoam canopy, blue root runes."""
    c = MaterialCanvas(32, 64, ramps)

    # 1. Fused silver-barked root collar & 3/4 flared buttress roots
    paint_thick_segment(c, 13.5, 53.0, 6.5, 58.5, 2.7, 1.8, "coolwhite", (0, 2, 3, 5))
    paint_thick_segment(c, 18.5, 53.0, 25.5, 58.5, 2.6, 1.7, "coolwhite", (0, 1, 2, 4))
    paint_thick_segment(c, 16.0, 53.5, 15.5, 59.8, 2.8, 1.9, "coolwhite", (0, 2, 3, 5))
    paint_thick_segment(c, 16.0, 55.0, 15.8, 48.5, 4.6, 4.2, "coolwhite", (0, 2, 3, 5))

    # 2. Twin arching silver birch trunks with clear daylight gap between them (y=24..49)
    paint_thick_segment(c, 13.5, 49.5, 11.2, 36.0, 2.9, 2.6, "coolwhite", (1, 2, 4, 5))
    paint_thick_segment(c, 11.2, 36.0, 10.5, 23.0, 2.5, 2.1, "coolwhite", (1, 2, 4, 5))
    paint_thick_segment(c, 10.5, 28.0, 7.0, 21.0, 1.9, 1.5, "coolwhite", (1, 2, 4, 5))

    paint_thick_segment(c, 18.2, 49.8, 20.4, 37.5, 2.5, 2.2, "coolwhite", (0, 1, 3, 4))
    paint_thick_segment(c, 20.4, 37.5, 21.2, 26.0, 2.2, 1.8, "coolwhite", (0, 1, 3, 4))

    # Crisp pure-silver catchlight strips along sunlit left edge of trunks (white[6])
    for y in range(29, 49):
        for x in range(8, 13):
            if c.on(x, y):
                c.P(x, y, "white", 6)
                break
    for y in range(32, 49):
        for x in range(17, 21):
            if c.on(x, y):
                c.P(x, y, "coolwhite", 5)
                break

    # Under-canopy cast shadow across tops of both trunks
    for y in range(24, 31):
        for x in range(6, 25):
            if c.on(x, y):
                c.P(x, y, "coolwhite", 0 if y < 28 else 1)

    # 3. Dark navy birch bark eyes / lenticel scars (2-4px wide horizontal markings)
    bark_eyes = [
        (10, 32, 3),
        (12, 36, 3),
        (9, 40, 3),
        (11, 45, 4),
        (19, 34, 3),
        (20, 39, 3),
        (18, 44, 3),
    ]
    for ex, ey, ew in bark_eyes:
        for dx in range(ew):
            if c.on(ex + dx, ey):
                c.P(ex + dx, ey, "navy", 1 if dx > 0 else 2)
            if c.on(ex + dx, ey + 1) and dx < ew - 1:
                c.P(ex + dx, ey + 1, "coolwhite", 2)

    # 4. Organic diagonally-branching glowing blue root runes following the 3/4 root flares (2-3px chunky veins)
    rune_grooves = [
        (14, 49, 4, 6),
        (12, 53, 3, 3),
        (9, 55, 4, 3),
        (17, 53, 3, 3),
        (19, 55, 4, 3),
        (14, 55, 4, 4),
    ]
    for rx, ry, rw, rh in rune_grooves:
        for dy in range(rh):
            for dx in range(rw):
                if c.on(rx + dx, ry + dy):
                    c.P(rx + dx, ry + dy, "navy", 1)
    # Glowing mana-blue rune channels + cyan core node
    c.R(15, 49, 2, 9, "blue", 5)
    c.R(14, 51, 4, 2, "blue", 5)
    c.R(15, 51, 2, 2, "glass", 6)
    c.R(12, 54, 3, 2, "blue", 4)
    c.R(10, 56, 3, 2, "blue", 5)
    c.R(17, 54, 3, 2, "blue", 4)
    c.R(19, 56, 3, 2, "blue", 5)

    # 5. Seafoam-mint multi-lobed 3/4 birch canopy (7 overlapping 3D clay leaf masses, y=2..35)
    mint_shd = [("teal", 0), ("teal", 1), ("teal", 2), ("teal", 3), ("teal", 4)]
    mint_mid = [("teal", 0), ("teal", 1), ("teal", 3), ("teal", 4), ("teal", 5)]
    mint_sun = [("teal", 1), ("teal", 2), ("teal", 3), ("teal", 4), ("teal", 5)]

    paint_clay_lobe(c, [(23.5, 25.5, 6.2, 5.2), (26.0, 28.0, 4.4, 3.8)], mint_shd, crevice_under=False, seed=101)
    paint_clay_lobe(c, [(7.5, 24.5, 5.8, 5.0), (5.2, 27.2, 4.2, 3.6)], mint_mid, crevice_under=False, seed=107)
    paint_clay_lobe(c, [(16.0, 23.0, 6.5, 5.0)], mint_shd, crevice_under=False, seed=113)
    paint_clay_lobe(c, [(22.5, 16.5, 6.4, 5.4), (25.5, 18.8, 4.4, 3.8)], mint_mid, seed=127)
    paint_clay_lobe(c, [(9.0, 15.8, 6.6, 5.5), (5.8, 18.2, 4.5, 3.8)], mint_sun, seed=131)
    paint_clay_lobe(c, [(15.8, 18.8, 6.6, 5.2), (13.2, 20.5, 4.6, 3.6)], mint_mid, seed=137)
    paint_clay_lobe(
        c,
        [(15.5, 9.5, 7.2, 6.0), (12.0, 10.8, 5.2, 4.4), (19.5, 11.2, 5.0, 4.2)],
        mint_sun,
        seed=149,
    )

    # Contiguous 3-5px luminous seafoam-ice crown highlights & leaf tufts
    leaf_crests = [
        (10, 5, 4, 2, "glass", 6),
        (15, 4, 4, 2, "teal", 5),
        (8, 7, 4, 2, "foliage", 6),
        (4, 14, 4, 2, "glass", 6),
        (8, 13, 4, 2, "foliage", 6),
        (13, 15, 4, 2, "teal", 5),
        (20, 13, 3, 2, "foliage", 5),
        (4, 23, 3, 2, "teal", 5),
    ]
    for lx, ly, lw, lh, lmat, lt in leaf_crests:
        for dy in range(lh):
            for dx in range(lw):
                if c.on(lx + dx, ly + dy) and (dy == 0 or dx < lw - 1):
                    c.P(lx + dx, ly + dy, lmat, lt)

    # Grounded 2px opaque contact shadow under the fused root base
    c.foot_shadow(6, 59, 21, h=2, mat="ink", t=0)
    c.foot_shadow(9, 60, 15, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _ = tex_cluster

    targets = {
        "hg-w05-tree-prism-pine": build_prism_pine,
        "hg-w05-tree-mana-birch": build_mana_birch,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
