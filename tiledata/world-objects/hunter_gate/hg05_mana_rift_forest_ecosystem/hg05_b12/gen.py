#!/usr/bin/env python3
"""Hunter Gate mana-rift forest ecosystem micro-batch hg05_b12 (1 sprite).

OPRN v5 + Derek Yu v3.1 craft mode:
  - hg-w05-grove-nursery-copse (64x48, 4x3 tiles, formClass=A, decal=False):
    Tight 3/4 cluster of five varied young teal trees and bushes ringing a mossy mana stone.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b12/pieces"


def paint_clay_lobe(
    c: MaterialCanvas,
    ellipses: list[tuple[float, float, float, float]],
    tones: list[tuple[str, int]],
    *,
    light: tuple[float, float] = (-0.62, -0.78),
    crevice_under: bool = True,
    frost_tips: bool = False,
    seed: int = 0,
) -> set[tuple[int, int]]:
    """Sculpt a multi-ellipsoid 3D clay canopy/bush mass with 3-6px clusters & directional sel-out.

    `tones` has 5 ordered (mat, step) entries from [0]=deepest overhang shadow -> [4]=brightest top-left crown.
    Sunlit top-left edges stay open (zero dark outline ring around upper crowns).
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
        # Macro 3x3 world-space cluster offset prevents 1px salt-and-pepper noise
        macro = ((h32(x // 3, y // 3, seed + idx * 19) % 100) / 100.0 - 0.5) * 0.26
        lit = (dx * lx + dy * ly) * 0.82 + nz * 0.36 + macro
        if frost_tips and lit > 0.76 and dy < -0.18:
            c.P(x, y, "glass", 6 if dx < -0.05 else 5)
            continue
        if lit > 0.64:
            ti = 4
        elif lit > 0.28:
            ti = 3
        elif lit > -0.10:
            ti = 2
        elif lit > -0.44:
            ti = 1
        else:
            ti = 0
        mat, step = tones[ti]
        c.P(x, y, mat, step)

    # Selective directional outlining: dark step 0/1 strictly on bottom-right overhangs
    for (x, y), (_idx, dx, dy, _d) in pts.items():
        dn_out = (x, y + 1) not in filled
        rt_out = (x + 1, y) not in filled
        up_out = (x, y - 1) not in filled
        lf_out = (x - 1, y) not in filled
        if dn_out and dy > 0.14:
            c.P(x, y, tones[0][0], tones[0][1])
        elif rt_out and dx > 0.24 and not up_out:
            t_pick = tones[0] if dy > 0.08 else tones[1]
            c.P(x, y, t_pick[0], t_pick[1])
        elif (up_out or lf_out) and (dx * lx + dy * ly) > 0.28:
            g = c.get(x, y)
            if g is not None and g[0] != "glass":
                t_open = tones[4] if (dx * lx + dy * ly) > 0.68 else tones[3]
                c.P(x, y, t_open[0], t_open[1])

    # Cast 1-2px inter-lobe crevice shadow onto pre-existing foliage underneath
    if crevice_under:
        for (x, y), (_idx, _dx, dy, _d) in pts.items():
            if dy > 0.24 and (x, y + 1) not in filled:
                for sy in (y + 1, y + 2):
                    if (x, sy) not in filled and c.on(x, sy):
                        g = c.get(x, sy)
                        if g and g[0] in ("foliage", "teal", "moss", "green", "midori", "lawn"):
                            c.P(x, sy, tones[0][0], tones[0][1])
    return filled


def paint_limb(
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
    """Chunky (>=2-5px) 3/4 cylindrical trunk/root limb with top-left light & shaded right/bottom."""
    t_dark, t_shd, t_mid, t_lit = tones
    steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 4)
    pts: dict[tuple[int, int], float] = {}
    vx, vy = x1 - x0, y1 - y0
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
                    proj = ddx * -0.78 + ddy * -0.62
                    prev = pts.get((px, py))
                    if prev is None or proj > prev:
                        pts[(px, py)] = proj
    for (px, py), proj in pts.items():
        if proj > 0.34:
            t = t_lit
        elif proj > -0.14:
            t = t_mid
        elif proj > -0.52:
            t = t_shd
        else:
            t = t_dark
        c.P(px, py, mat, t)


def paint_crystal_prism(
    c: MaterialCanvas,
    bx: int,
    by: int,
    tx: int,
    ty: int,
    half_w: int,
) -> None:
    """Chunky (3-5px wide) faceted 3/4 cyan mana crystal shard with bright left facet & deep right facet."""
    h = max(2, by - ty)
    for step in range(h + 1):
        u = step / max(1, h)
        cy = by - step
        cx = round(bx + (tx - bx) * u)
        hw = max(1, round(half_w * (1.0 - 0.45 * (u ** 1.35))))
        for dx in range(-hw, hw + 1):
            px = cx + dx
            if u > 0.80:
                c.P(px, cy, "glass", 6 if dx <= 0 else 5)
            elif dx < 0:
                c.P(px, cy, "glass", 6 if (dx == -hw or u > 0.48) else 5)
            elif dx == 0:
                c.P(px, cy, "glass", 5 if u > 0.30 else 4)
            else:
                c.P(px, cy, "blue", 2 if (dx == hw and u < 0.70) else 3)


def paint_mossy_mana_stone(c: MaterialCanvas) -> None:
    """Central 3/4 weathered granite mana boulder (x=23..41, y=24..42) with ~40% top plane, moss blanket & cyan core."""
    # 1. Sculpted polygonal 3/4 boulder body (front/side faces: y=30..42, top plane: y=25..31)
    top_poly = [(26, 25), (36, 25), (40, 28), (39, 31), (25, 31), (23, 28)]
    front_poly = [(23, 28), (25, 31), (39, 31), (41, 34), (40, 41), (35, 43), (26, 43), (23, 39)]

    def shade_stone_front(x: int, y: int) -> tuple[str, int]:
        _, ct = tex_cluster(x, y, "stone", 2, s=31, scale=3, amt=0.32)
        if x >= 37:
            return ("kuro", 1 if y > 37 else 2)
        if x <= 26:
            return ("stone", min(4, ct + 1))
        if y >= 41:
            return ("kuro", 1)
        return ("stone", max(1, min(3, ct)))

    def shade_stone_top(x: int, y: int) -> tuple[str, int]:
        _, ct = tex_cluster(x, y, "stone", 4, s=17, scale=3, amt=0.30)
        if x + y < 55:
            return ("stone", 5)
        return ("stone", max(3, min(5, ct)))

    c.poly(front_poly, shade_stone_front)
    c.poly(top_poly, shade_stone_top)

    # Crisp 3/4 top-to-front 1px bright bevel & 1px under-lip shadow
    c.HL(25, 31, 13, "stone", 5)
    c.HL(26, 31, 7, "stone", 6)
    c.HL(25, 32, 14, "stone", 1)
    c.HL(34, 32, 6, "kuro", 1)
    # Grounded dark crevice along stone base
    c.HL(25, 42, 13, "kuro", 0)
    c.R(37, 39, 3, 3, "kuro", 0)

    # 2. Lush 3/4 velvet moss blanket draped across top-left boulder plane & spilling over front-left lip
    moss_tones = [("foliage", 1), ("moss", 2), ("moss", 3), ("moss", 4), ("foliage", 5)]
    paint_clay_lobe(
        c,
        [(27.8, 27.4, 4.8, 2.8), (31.5, 26.8, 3.6, 2.3), (25.8, 30.0, 2.8, 2.3)],
        moss_tones,
        crevice_under=False,
        seed=91,
    )
    # Re-assert crisp sunlit stone bevel on the exposed front-right half of the 3/4 top plane
    c.HL(30, 31, 9, "stone", 5)
    c.HL(31, 31, 5, "stone", 6)
    c.HL(24, 32, 6, "stone", 1)

    # 3. Embedded glowing cyan-sapphire mana crystal cluster & carved vertical rune vein
    paint_crystal_prism(c, 34, 30, 36, 22, 2)
    paint_crystal_prism(c, 31, 30, 29, 25, 1)
    # Glowing mana fissure channel down the front stone face (chunky 3px wide with bright core & sapphire rim)
    c.R(31, 32, 4, 7, "blue", 2)
    c.R(32, 31, 2, 7, "glass", 5)
    c.R(32, 32, 2, 4, "glass", 6)
    c.R(30, 36, 2, 3, "blue", 3)
    c.P(31, 36, "glass", 5)
    # Soft cyan mana bounce catchlight on adjacent moss & stone bevel
    c.R(28, 29, 2, 2, "teal", 4)
    c.R(35, 31, 3, 1, "glass", 4)


def build_nursery_copse(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-grove-nursery-copse (64x48): Five varied young teal trees & bushes ringing a mossy mana stone."""
    c = MaterialCanvas(64, 48, ramps)

    # Tone palettes (5 distinct steps each: deep crevice -> shaded -> mid -> lit -> sunlit top-left crown)
    deep_teal = [("foliage", 0), ("foliage", 1), ("foliage", 2), ("teal", 2), ("teal", 4)]
    spire_teal = [("foliage", 0), ("teal", 1), ("teal", 2), ("teal", 3), ("teal", 5)]
    emerald_teal = [("foliage", 0), ("foliage", 1), ("foliage", 3), ("foliage", 4), ("foliage", 5)]
    seafoam_teal = [("teal", 0), ("teal", 1), ("teal", 2), ("teal", 3), ("teal", 5)]
    moss_teal = [("foliage", 0), ("moss", 1), ("teal", 2), ("moss", 4), ("teal", 4)]
    shrub_vivid = [("foliage", 0), ("foliage", 2), ("foliage", 3), ("foliage", 5), ("foliage", 6)]

    # ── Grounded forest-loam, deep inner thicket shadow & mossy root ring bed ──
    # Deep shaded forest-interior pocket behind the mana stone prevents awkward white sky pinholes
    paint_clay_lobe(
        c,
        [(25.0, 25.0, 7.5, 5.5), (39.0, 26.0, 7.5, 5.5), (32.0, 24.5, 8.5, 5.5)],
        [("foliage", 0), ("foliage", 0), ("foliage", 0), ("foliage", 1), ("foliage", 1)],
        crevice_under=False,
        seed=3,
    )
    ring_bed = [
        (16.0, 38.0, 10.5, 3.6),
        (32.0, 36.5, 13.5, 4.2),
        (48.0, 39.0, 10.5, 3.6),
        (13.0, 41.5, 9.5, 3.2),
        (50.0, 42.0, 9.5, 3.2),
    ]
    paint_clay_lobe(
        c,
        ring_bed,
        [("foliage", 0), ("foliage", 0), ("moss", 1), ("moss", 2), ("moss", 3)],
        crevice_under=False,
        seed=5,
    )

    # ── PLANT 2 (Back-Center-Right Tallest Spire Conifer Sapling, x~35, y=2..35) ──
    paint_limb(c, 35.0, 35.5, 35.0, 12.0, 2.5, 1.4, "kuro", (0, 1, 3, 4))
    c.R(33, 22, 5, 3, "kuro", 0)
    # 3 tiered conifer bough whorls tapering to a crisp young spire
    paint_clay_lobe(c, [(29.8, 19.8, 6.2, 4.2), (39.8, 20.2, 6.0, 4.2), (34.8, 21.2, 6.8, 4.5)], deep_teal, seed=21)
    paint_clay_lobe(c, [(31.4, 13.4, 5.4, 3.9), (38.2, 13.8, 5.2, 3.9), (34.8, 14.6, 5.8, 4.1)], spire_teal, seed=27)
    paint_clay_lobe(c, [(34.8, 8.0, 4.7, 3.8), (34.8, 4.6, 3.1, 2.8)], spire_teal, seed=33)

    # ── PLANT 1 (Back-Left Broad-Canopy Young Mana Tree, x~18, y=5..37) ──
    paint_limb(c, 18.5, 36.5, 17.5, 19.0, 2.7, 1.8, "wood", (0, 1, 3, 5))
    paint_limb(c, 17.5, 23.0, 13.0, 17.5, 1.8, 1.3, "wood", (0, 1, 3, 4))
    paint_limb(c, 18.2, 23.5, 22.5, 18.5, 1.7, 1.3, "wood", (0, 1, 2, 4))
    paint_limb(c, 17.2, 35.0, 13.0, 38.2, 1.9, 1.3, "wood", (0, 1, 3, 5))
    paint_limb(c, 19.5, 35.2, 23.0, 38.0, 1.8, 1.3, "wood", (0, 1, 2, 4))
    c.R(16, 23, 6, 3, "wood", 0)  # deep canopy shadow on upper trunk
    # Multi-lobed 3D clay crown (back dark lobe + left sunlit lobe + right mid lobe + top crown)
    paint_clay_lobe(c, [(22.5, 17.5, 6.4, 4.8), (18.5, 19.5, 7.2, 4.8)], deep_teal, seed=41)
    paint_clay_lobe(c, [(11.5, 16.2, 6.2, 4.8), (15.5, 18.2, 6.4, 4.6)], emerald_teal, seed=47)
    paint_clay_lobe(c, [(16.8, 11.2, 6.6, 4.8), (21.2, 13.0, 5.4, 4.2)], emerald_teal, seed=53)

    # ── PLANT 3 (Right-Mid Silver-Barked Young Birch Sapling, x~49, y=9..39) ──
    paint_limb(c, 48.5, 38.5, 50.0, 21.0, 2.5, 1.7, "coolwhite", (0, 1, 3, 5))
    paint_limb(c, 49.5, 25.5, 54.0, 20.0, 1.7, 1.3, "coolwhite", (0, 1, 3, 4))
    paint_limb(c, 47.8, 37.2, 44.2, 39.8, 1.8, 1.3, "coolwhite", (0, 1, 3, 4))
    paint_limb(c, 49.8, 37.4, 53.5, 40.0, 1.7, 1.2, "coolwhite", (0, 1, 2, 3))
    # Characteristic 2px dark birch bark lenticel notches & under-canopy cast shadow
    c.R(48, 30, 2, 1, "kuro", 1)
    c.R(49, 34, 2, 1, "kuro", 1)
    c.R(47, 25, 5, 2, "coolwhite", 0)
    # Luminous seafoam-mint multi-lobed birch crown
    paint_clay_lobe(c, [(54.5, 20.5, 6.2, 4.6), (49.5, 21.5, 6.6, 4.6)], deep_teal, seed=61)
    paint_clay_lobe(c, [(45.2, 18.5, 5.8, 4.5), (50.2, 14.5, 6.2, 4.6), (54.8, 16.8, 5.2, 4.0)], seafoam_teal, seed=67)

    # ── CENTRAL FOCAL POINT: Mossy 3/4 Mana Stone nestled inside the sapling ring ──
    paint_mossy_mana_stone(c)

    # ── PLANT 4 (Front-Left Lush Mana-Berry Shrub framing left flank, x=3..23, y=25..43) ──
    paint_limb(c, 13.0, 42.5, 11.5, 36.5, 2.2, 1.6, "wood", (0, 1, 2, 4))
    paint_limb(c, 14.5, 42.5, 17.5, 38.0, 1.9, 1.4, "wood", (0, 1, 2, 3))
    paint_clay_lobe(
        c,
        [(17.5, 36.5, 5.5, 4.4), (9.0, 36.2, 5.8, 4.5), (13.2, 38.2, 6.4, 4.4)],
        emerald_teal,
        seed=71,
    )
    paint_clay_lobe(
        c,
        [(10.8, 31.8, 5.6, 4.3), (15.8, 33.2, 5.0, 3.9)],
        shrub_vivid,
        seed=79,
    )
    # Chunky 2x2 glowing sapphire-cyan mana berry clusters tucked into shrub pockets
    for bx, by in ((9, 33), (15, 35), (12, 37)):
        c.R(bx, by, 2, 2, "blue", 4)
        c.P(bx, by, "glass", 6)
        c.P(bx + 1, by + 1, "blue", 2)

    # ── PLANT 5 (Front-Right Cushion Teal-Moss Copse Bush + Crystal Outcrop, x=41..60, y=27..44) ──
    paint_limb(c, 49.5, 43.0, 51.0, 38.0, 2.1, 1.5, "wood", (0, 1, 2, 4))
    paint_clay_lobe(
        c,
        [(54.2, 38.0, 5.8, 4.3), (45.8, 38.4, 5.4, 4.2), (50.2, 39.6, 6.2, 4.2)],
        deep_teal,
        seed=83,
    )
    paint_clay_lobe(
        c,
        [(47.8, 33.8, 5.4, 4.1), (53.0, 34.5, 5.2, 4.0)],
        moss_teal,
        seed=89,
    )
    # Basal 3-4px cyan crystal spur anchoring right edge of stone & bush
    paint_crystal_prism(c, 42, 42, 44, 35, 2)

    # ── Grounded 2px opaque contact shadow under the entire copse ring & central mana stone ──
    c.foot_shadow(5, 42, 18, h=2, mat="ink", t=0)
    c.foot_shadow(23, 43, 19, h=2, mat="ink", t=0)
    c.foot_shadow(41, 43, 18, h=2, mat="ink", t=0)
    c.foot_shadow(8, 43, 48, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "hg-w05-grove-nursery-copse.png"
    canvas = build_nursery_copse(ramps)
    canvas.save(target)
    print(f"Wrote {target} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
