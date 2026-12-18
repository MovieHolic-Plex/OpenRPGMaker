#!/usr/bin/env python3
"""Generator for hunter_gate forest ecosystem micro-batch hg05_b21 (4 sprites).

OPRN v5 + Derek Yu v3.1 craft mode (locked hunter-gate.json palette).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b21/pieces"


def paint_clay_lobes(
    mc: MaterialCanvas,
    lobes: Sequence[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
) -> None:
    """Sculpt overlapping 3D clay lobes with contiguous value bands and open sunlit crowns."""
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if 0 <= x < mc.w and 0 <= y < mc.h:
                    dx = (x + 0.5 - cx) / max(rx, 0.5)
                    dy = (y + 0.5 - cy) / max(ry, 0.5)
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        pts[(x, y)] = (k, dx, dy, d)

    t_deep, t_shd, t_mid, t_lit = tones
    for (x, y), (_, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = (-0.62 * dx - 0.78 * dy) * 0.80 + nz * 0.42
        t = t_lit if lit > 0.56 else t_mid if lit > 0.12 else t_shd if lit > -0.26 else t_deep
        mc.P(x, y, mat, t)

    for (x, y), (k, dx, dy, d) in pts.items():
        nb = pts.get((x, y - 1))
        if nb and nb[0] < k and d > 0.55 and dy < -0.1:
            mc.P(x, y - 1, mat, t_deep)
        nb_l = pts.get((x - 1, y))
        if nb_l and nb_l[0] < k and d > 0.60 and dx < -0.1:
            mc.P(x - 1, y, mat, t_shd)

    for (x, y), (_, dx, dy, _) in pts.items():
        if (x, y + 1) not in pts and dy > 0.15:
            mc.P(x, y, mat, t_deep)
        elif (x + 1, y) not in pts and dx > 0.25 and dy > -0.25:
            mc.P(x, y, mat, t_shd if dy < 0.2 else t_deep)


def draw_chunky_tube(
    mc: MaterialCanvas,
    waypoints: Sequence[tuple[float, float]],
    radius: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
) -> None:
    """Draw a 3-5px thick root, leg, or vine with 45-deg top-left lit ridge and shaded belly."""
    samples: list[tuple[float, float]] = []
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / steps
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))

    r2 = radius * radius
    hit: dict[tuple[int, int], tuple[float, float]] = {}
    for sx, sy in samples:
        for y in range(int(sy - radius - 1), int(sy + radius + 2)):
            for x in range(int(sx - radius - 1), int(sx + radius + 2)):
                if 0 <= x < mc.w and 0 <= y < mc.h:
                    dx, dy = x + 0.5 - sx, y + 0.5 - sy
                    d2 = dx * dx + dy * dy
                    if d2 <= r2:
                        prev = hit.get((x, y))
                        if prev is None or d2 < (prev[0] ** 2 + prev[1] ** 2):
                            hit[(x, y)] = (dx / max(radius, 0.5), dy / max(radius, 0.5))

    t0, t1, t2, t3 = tones
    for (x, y), (nx, ny) in hit.items():
        lit = -0.65 * nx - 0.75 * ny
        mc.P(x, y, mat, t3 if lit > 0.35 else t2 if lit > -0.08 else t1 if lit > -0.45 else t0)


def apply_directional_selout(mc: MaterialCanvas) -> None:
    """Selective silhouette outlining: keep top-left sunlit edges open, ground bottom-right."""
    snap = [[mc.get(x, y) for x in range(mc.w)] for y in range(mc.h)]
    for y in range(mc.h):
        for x in range(mc.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            mat, t = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == mc.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == mc.w - 1 or snap[y][x + 1] is None
            if dn_e:
                mc.P(x, y, mat, min(t, 1))
            elif rt_e and not up_e:
                mc.P(x, y, mat, min(t, 1 if y > mc.h // 2 else 2))
            elif lf_e and not up_e and y > (mc.h * 2) // 3:
                mc.P(x, y, mat, min(t, 2))


def build_rock_basalt_shards(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-rock-basalt-shards (32x16, 2x1): Cluster of three 3/4 beveled basalt stones w/ teal moss."""
    mc = MaterialCanvas(32, 16, ramps)

    # Stone 1 (left-back beveled basalt prism, x=2..11, y=4..13)
    mc.poly([(3, 4), (10, 4), (11, 7), (2, 7)], lambda x, y: ("kuro", 5 if x < 7 else 4))
    mc.HL(3, 7, 8, "kuro", 6)
    mc.poly([(2, 7), (8, 7), (8, 13), (2, 12)], lambda x, y: ("kuro", 3 if y < 11 else 2))
    mc.poly([(8, 7), (11, 7), (11, 13), (8, 13)], lambda x, y: ("kuro", 1))

    # Stone 2 (center tall columnar basalt boulder, x=11..23, y=2..14)
    mc.poly(
        [(13, 2), (21, 2), (23, 6), (18, 7), (11, 6)],
        lambda x, y: tex_cluster(x, y, "kuro", 5, s=17, scale=3, amt=0.30),
    )
    mc.HL(12, 6, 7, "kuro", 6)
    mc.poly([(11, 6), (18, 7), (18, 14), (11, 13)], lambda x, y: ("kuro", 4 if x < 15 and y < 11 else 3))
    mc.VL(15, 7, 6, "kuro", 2)
    mc.VL(16, 7, 6, "kuro", 4)
    mc.poly([(18, 7), (23, 6), (23, 14), (18, 14)], lambda x, y: ("kuro", 2 if y < 10 else 1))

    # Stone 3 (front-right angled basalt shard, x=21..30, y=6..14) + front-left basalt wedge
    mc.poly([(22, 6), (29, 7), (30, 9), (21, 9)], lambda x, y: ("ibushi", 5 if x < 26 else 4))
    mc.HL(22, 9, 7, "ibushi", 6)
    mc.poly([(21, 9), (27, 9), (27, 14), (21, 14)], lambda x, y: ("kuro", 3 if y < 12 else 2))
    mc.poly([(27, 9), (30, 9), (30, 13), (27, 14)], lambda x, y: ("kuro", 1))
    mc.poly([(5, 9), (10, 9), (11, 11), (4, 11)], lambda x, y: ("ibushi", 4))
    mc.R(4, 11, 4, 3, "kuro", 3)
    mc.R(8, 11, 3, 3, "kuro", 1)

    # Teal moss caps crowning each of the 3 basalt top planes (leaving beveled stone lips visible)
    paint_clay_lobes(
        mc,
        [
            (15.2, 2.8, 3.2, 1.9),
            (18.6, 3.2, 2.9, 1.9),
            (16.8, 4.3, 2.4, 1.6),
            (5.8, 4.4, 2.8, 1.7),
            (8.2, 4.8, 2.2, 1.5),
            (25.2, 7.0, 2.4, 1.5),
        ],
        "teal",
        tones=(1, 2, 4, 5),
    )
    apply_directional_selout(mc)
    mc.foot_shadow(3, 13, 27, h=2, mat="ink", t=0)
    mc.foot_shadow(9, 14, 19, h=2, mat="ink", t=0)
    return mc


def build_ruin_gate_monolith(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-ruin-gate-monolith (48x48, 3x3): Tilted dark-steel/stone monolith w/ roots, moss & blue emblem."""
    mc = MaterialCanvas(48, 48, ramps)

    # Cracked 3/4 stone plinth (x=7..41, y=33..44)
    mc.poly(
        [(10, 33), (37, 33), (41, 38), (7, 38)],
        lambda x, y: tex_cluster(x, y, "flagstone", 4 if x < 28 else 3, s=23, scale=4, amt=0.35),
    )
    mc.HL(8, 38, 32, "stone", 5)
    mc.R(7, 39, 24, 5, "flagstone", 2)
    mc.R(31, 39, 10, 5, "flagstone", 1)
    mc.F(8, 39, 22, 4, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "flagstone", 2, s=31, scale=4, amt=0.35))
    mc.HL(8, 39, 32, "flagstone", 1)
    mc.VL(19, 34, 10, "flagstone", 1)
    mc.VL(30, 35, 9, "flagstone", 0)

    # Tilted 3/4 dark-steel & stone monolith (7px deep 3/4 top face + 5px lit left thickness)
    mc.poly([(14, 4), (31, 5), (36, 10), (18, 10)], lambda x, y: ("steel", 5 if x < 26 else 4))
    mc.poly([(29, 5), (35, 7), (36, 11), (30, 10)], lambda x, y: ("stone", 4 if y < 8 else 3))
    mc.HL(18, 10, 14, "steel", 6)
    mc.poly([(14, 4), (18, 10), (16, 36), (11, 35)], lambda x, y: ("stone", 5 if y < 20 else 4))
    mc.poly(
        [(18, 10), (35, 11), (33, 36), (16, 36)],
        lambda x, y: tex_cluster(x, y, "kuro", 3 if x < 27 else 2, s=41, scale=4, amt=0.30),
    )
    mc.poly([(16, 10), (19, 10), (17, 36), (15, 36)], lambda x, y: ("stone", 3 if y < 26 else 2))
    mc.poly([(32, 11), (35, 11), (33, 36), (30, 36)], lambda x, y: ("stone", 2 if y < 24 else 1))
    mc.poly([(35, 10), (37, 11), (35, 36), (33, 36)], lambda x, y: ("kuro", 1))

    # Glowing blue Gate emblem recessed in center plate (x=20..30, y=14..28)
    mc.R(20, 14, 10, 14, "navy", 1)
    mc.HL(20, 14, 10, "navy", 0)
    mc.VL(20, 14, 14, "navy", 0)
    mc.R(23, 15, 4, 2, "blue", 4)
    mc.R(21, 17, 8, 2, "blue", 4)
    mc.R(20, 19, 10, 4, "blue", 3)
    mc.R(21, 23, 8, 2, "blue", 4)
    mc.R(23, 25, 4, 2, "blue", 3)
    mc.R(22, 18, 6, 6, "blue", 5)
    mc.R(23, 18, 4, 5, "glass", 5)
    mc.R(24, 19, 2, 3, "glass", 6)
    mc.line(18, 28, 30, 31, "kuro", 1)
    mc.line(18, 29, 27, 31, "steel", 4)

    # Gnarled 3-4px tree roots + multi-lobed moss/foliage clusters
    draw_chunky_tube(mc, [(5, 43), (11, 39), (15, 33), (19, 29), (22, 32)], 1.9, "wood", tones=(1, 2, 4, 5))
    draw_chunky_tube(mc, [(12, 43), (16, 38), (15, 26), (17, 22)], 1.6, "cedar", tones=(1, 2, 4, 5))
    draw_chunky_tube(mc, [(42, 43), (36, 39), (32, 33), (28, 35), (26, 42)], 1.8, "wood", tones=(1, 2, 3, 5))
    paint_clay_lobes(
        mc,
        [(14.0, 5.5, 4.2, 3.0), (18.5, 5.0, 4.5, 3.0), (23.0, 6.2, 3.8, 2.6), (12.5, 9.5, 3.8, 3.2), (16.5, 9.8, 3.5, 2.8)],
        "foliage",
        tones=(1, 3, 4, 6),
    )
    paint_clay_lobes(
        mc,
        [(9.0, 36.5, 4.2, 3.0), (13.0, 38.0, 3.8, 2.8), (37.5, 37.0, 4.4, 3.0), (34.0, 39.5, 3.6, 2.6), (31.5, 9.5, 3.0, 2.2)],
        "teal",
        tones=(1, 2, 4, 5),
    )

    apply_directional_selout(mc)
    mc.foot_shadow(6, 44, 36, h=2, mat="ink", t=0)
    mc.foot_shadow(10, 45, 28, h=2, mat="ink", t=0)
    return mc


def build_ruin_survey_beacon(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-ruin-survey-beacon (32x48, 2x3): Weathered 3/4 steel tripod beacon w/ vines & cyan lens."""
    mc = MaterialCanvas(32, 48, ramps)

    # Chunky 3-4px brushed-steel tripod legs + cross-brace + 3/4 footpads
    draw_chunky_tube(mc, [(16, 24), (16, 39)], 1.6, "steel", tones=(0, 1, 2, 3))
    mc.box3(14, 38, 5, 2, 2, "steel", tt=3, ft=1, grain=False)
    mc.R(10, 31, 12, 3, "steel", 2)
    mc.HL(10, 31, 12, "steel", 4)
    mc.HL(10, 33, 12, "steel", 1)
    draw_chunky_tube(mc, [(12, 23), (9, 32), (6, 42)], 1.8, "steel", tones=(1, 2, 4, 5))
    mc.box3(3, 41, 6, 2, 2, "steel", tt=5, ft=2, grain=False)
    draw_chunky_tube(mc, [(20, 23), (23, 32), (26, 42)], 1.8, "steel", tones=(1, 2, 3, 5))
    mc.box3(23, 41, 6, 2, 2, "steel", tt=4, ft=2, grain=False)

    # 3/4 Brushed-Steel Sensor Head (7px top plane y=5..11 = 37% of head height)
    mc.box3(19, 2, 4, 2, 4, "steel", tt=5, ft=3, grain=False)
    mc.box3(7, 5, 18, 7, 12, "steel", tt=5, ft=3, seed=19)
    mc.R(8, 20, 16, 4, "navy", 2)
    mc.HL(8, 20, 16, "coolwhite", 4)
    mc.R(11, 23, 10, 3, "steel", 2)
    mc.HL(11, 23, 10, "steel", 4)

    # Recessed flickering cyan lens bay
    mc.R(9, 12, 14, 8, "steel", 1)
    mc.R(10, 13, 12, 6, "glass", 2)
    mc.HL(10, 13, 12, "glass", 1)
    mc.R(11, 14, 7, 4, "teal", 4)
    mc.R(12, 14, 5, 3, "teal", 5)
    mc.R(12, 14, 3, 2, "glass", 6)
    mc.R(16, 16, 2, 2, "blue", 5)
    mc.R(20, 15, 2, 2, "orange", 4)
    mc.P(20, 15, "orange", 5)

    # Coiling forest vines (3px thick) & leafy moss clusters
    draw_chunky_tube(mc, [(5, 41), (9, 35), (14, 31), (11, 24), (8, 17), (10, 9)], 1.5, "foliage", tones=(1, 2, 4, 5))
    draw_chunky_tube(mc, [(25, 40), (22, 33), (18, 27)], 1.4, "moss", tones=(1, 2, 3, 5))
    paint_clay_lobes(
        mc,
        [(9.5, 6.8, 3.6, 2.4), (13.2, 6.2, 3.2, 2.2), (8.2, 10.2, 2.8, 2.4), (6.5, 39.5, 3.4, 2.4), (25.5, 39.8, 3.4, 2.4)],
        "foliage",
        tones=(1, 3, 4, 6),
    )

    apply_directional_selout(mc)
    mc.R(20, 1, 2, 2, "teal", 5)  # emissive antenna beacon LED stays un-darkened
    mc.foot_shadow(2, 44, 9, h=2, mat="ink", t=0)
    mc.foot_shadow(13, 41, 7, h=2, mat="ink", t=0)
    mc.foot_shadow(21, 44, 9, h=2, mat="ink", t=0)
    return mc


def build_ruin_root_altar(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-ruin-root-altar (48x32, 3x2): 3/4 cracked flagstone altar w/ gnarled roots & cyan mana bowl."""
    mc = MaterialCanvas(48, 32, ramps)

    # Stepped dais & twin 3/4 stone pillar supports with shaded central alcove
    mc.box3(6, 23, 36, 3, 3, "flagstone", tt=3, ft=1, seed=7)
    mc.box3(10, 20, 10, 2, 7, "stone", tt=3, ft=2, seed=11)
    mc.box3(28, 20, 10, 2, 7, "stone", tt=3, ft=2, seed=13)
    mc.R(20, 21, 8, 6, "flagstone", 0)
    mc.R(21, 22, 6, 4, "ink", 1)

    # Broad 3/4 cracked flagstone altar slab (9px deep top plane y=9..17 + 4px front apron)
    mc.poly(
        [(10, 9), (38, 9), (41, 17), (7, 17)],
        lambda x, y: tex_cluster(x, y, "flagstone", 4 if x < 30 else 3, s=53, scale=4, amt=0.36),
    )
    mc.HL(8, 17, 21, "stone", 6)
    mc.HL(31, 17, 9, "stone", 5)
    mc.VL(18, 10, 7, "flagstone", 2)
    mc.VL(19, 10, 7, "stone", 5)
    mc.F(7, 18, 34, 4, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "flagstone", 2 if lx < 24 else 1, s=61, scale=3, amt=0.30))
    mc.HL(7, 18, 34, "flagstone", 1)
    for rx in (13, 22, 33):
        mc.R(rx, 19, 3, 2, "teal", 3)
        mc.P(rx, 19, "teal", 4)
    mc.line(29, 9, 31, 17, "flagstone", 0)
    mc.line(30, 10, 32, 21, "flagstone", 1)
    mc.VL(32, 12, 6, "stone", 5)

    # Small 3/4 cyan mana bowl on altar center + cool bounce light
    mc.R(18, 12, 12, 3, "tile", 4)
    mc.cyl3(24, 7, 5, 2, 5, "kuro", top_t=4, seed=9)
    mc.R(21, 6, 7, 3, "teal", 4)
    mc.R(22, 6, 5, 2, "teal", 5)
    mc.R(22, 6, 3, 2, "glass", 6)

    # Gnarled 3-5px tree roots embracing left and right altar corners + moss cushions
    draw_chunky_tube(mc, [(3, 27), (7, 23), (10, 16), (14, 12), (17, 14)], 2.1, "wood", tones=(1, 2, 4, 6))
    draw_chunky_tube(mc, [(8, 28), (12, 24), (15, 19), (19, 21)], 1.7, "cedar", tones=(1, 2, 4, 5))
    draw_chunky_tube(mc, [(44, 27), (40, 22), (37, 15), (34, 12)], 2.0, "wood", tones=(1, 2, 4, 5))
    draw_chunky_tube(mc, [(39, 28), (35, 24), (31, 20)], 1.7, "cedar", tones=(1, 2, 3, 5))
    paint_clay_lobes(
        mc,
        [(10.5, 11.5, 3.4, 2.2), (13.5, 10.8, 2.8, 2.0), (6.0, 25.5, 3.6, 2.4), (37.5, 11.8, 3.2, 2.1), (41.5, 25.8, 3.5, 2.3)],
        "moss",
        tones=(1, 2, 4, 5),
    )

    apply_directional_selout(mc)
    # Emissive cyan mana crest above bowl painted after selout so glow has zero dark border
    mc.R(23, 4, 3, 2, "teal", 5)
    mc.R(23, 3, 2, 2, "glass", 6)
    mc.foot_shadow(3, 28, 42, h=2, mat="ink", t=0)
    mc.foot_shadow(8, 29, 32, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "hg-w05-rock-basalt-shards.png": build_rock_basalt_shards,
        "hg-w05-ruin-gate-monolith.png": build_ruin_gate_monolith,
        "hg-w05-ruin-survey-beacon.png": build_ruin_survey_beacon,
        "hg-w05-ruin-root-altar.png": build_ruin_root_altar,
    }
    for filename, builder in targets.items():
        out_path = OUT_DIR / filename
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
