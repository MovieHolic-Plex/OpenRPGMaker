#!/usr/bin/env python3
"""occult_zombie oz05_b18 micro-batch generator (OPRN v5 + Derek Yu v3.1).

Generates ONLY the 2 target sprites without overwriting other pre-existing PNGs:
  - oz-w05-ruin-jangseung-pair (32x48): 숲입구 썩어가는 목장승 쌍
  - oz-w05-fauna-crow-totem    (32x32): 짚인형 걸린 저주 나뭇가지
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Callable, Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest/oz05_b18/pieces"


def sculpt_lobes(
    c: MaterialCanvas,
    lobes: Sequence[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    open_sunlit_rim: bool = True,
) -> None:
    """Sculpt overlapping 3D clay ellipsoid lobes lit from 45-deg top-left."""
    t_deep, t_shd, t_mid, t_lit = tones
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                dx = (x + 0.5 - cx) / max(0.5, rx)
                dy = (y + 0.5 - cy) / max(0.5, ry)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (idx, dx, dy, d)

    for (x, y), (_idx, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = (-0.65 * dx - 0.76 * dy) * 0.82 + nz * 0.36
        t = t_lit if lit > 0.54 else t_mid if lit > 0.04 else t_shd if lit > -0.42 else t_deep
        c.P(x, y, mat, t)

    for (x, y), (idx, dx, dy, _d) in pts.items():
        above = pts.get((x, y - 1))
        left = pts.get((x - 1, y))
        if above and above[0] != idx and dy < -0.25:
            c.P(x, y - 1, mat, t_deep)
        elif left and left[0] != idx and dx < -0.25 and dy > 0.0:
            c.P(x - 1, y, mat, min(t_shd, t_deep + 1))

    for (x, y), (_idx, _dx, dy, _d) in pts.items():
        up_out = (x, y - 1) not in pts
        lf_out = (x - 1, y) not in pts
        dn_out = (x, y + 1) not in pts
        rt_out = (x + 1, y) not in pts
        if dn_out or (rt_out and dy > -0.25):
            c.P(x, y, mat, t_deep)
        elif not open_sunlit_rim and (up_out or lf_out):
            c.P(x, y, mat, t_shd)


def paint_weathered_timber(
    c: MaterialCanvas,
    cx_fn: Callable[[int], float],
    y0: int,
    y1: int,
    hw_fn: Callable[[int], float],
    *,
    seed: int = 1,
) -> None:
    """Sculpt a gnarled 3/4 cylindrical timber column with sel-out & bark clusters."""
    for y in range(y0, y1):
        cx = cx_fn(y)
        hw = hw_fn(y)
        xl, xr = int(round(cx - hw)), int(round(cx + hw))
        span = max(2, xr - xl + 1)
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1.0, span - 1.0)
            if x == xl:
                mat, tone = "wood", 3  # sunlit left edge (mid-dark sel-out)
            elif x == xr:
                mat, tone = "darkwood", 1  # shaded right sel-out
            elif u < 0.28:
                mat, tone = "cedar", 4
            elif u < 0.55:
                mat, tone = "cha", 4
            elif u < 0.78:
                mat, tone = "wood", 3
            else:
                mat, tone = "wood", 2
            if x not in (xl, xr):
                _, ct = tex_cluster(x, y, mat, tone, s=seed, scale=3, amt=0.30)
                tone = max(1, min(5, ct))
            c.P(x, y, mat, tone)


def draw_top_cap_34(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    rim_mat: str = "wood",
    core_mat: str = "cedar",
    lip_h: int = 2,
) -> None:
    """Paint a clear 30-45% 3/4 elliptical wooden cap/stump top plane + bevel + lip."""
    for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
        nx = (x + 0.5 - cx) / max(0.5, rx)
        if abs(nx) <= 1.0:
            by = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            for ly in range(1, lip_h + 1):
                if ly == 1:
                    c.P(x, by + ly, "darkwood", 1 if nx >= -0.2 else 2)
                else:
                    c.P(x, by + ly, rim_mat, 3 if nx < -0.35 else 2 if nx < 0.25 else 1)

    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x + 0.5 - cx) / max(0.5, rx)
            dy = (y + 0.5 - cy) / max(0.5, ry)
            d = dx * dx + dy * dy
            if d <= 1.02:
                if d > 0.74:
                    if dy > 0.15 and dx < 0.45:
                        c.P(x, y, core_mat, 6)
                    elif dx < 0.0:
                        c.P(x, y, rim_mat, 4)
                    else:
                        c.P(x, y, "darkwood", 2)
                elif d < 0.20:
                    c.P(x, y, "cha", 4)
                elif dx + dy < -0.15:
                    c.P(x, y, core_mat, 6)
                else:
                    c.P(x, y, core_mat, 5)


def build_jangseung_pair(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-ruin-jangseung-pair (32x48): 숲입구 썩어가는 목장승 쌍."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Shared mossy forest earth mound
    sculpt_lobes(
        c,
        [(8.5, 42.5, 6.2, 2.5), (16.0, 43.0, 5.5, 2.3), (23.5, 43.2, 6.2, 2.5)],
        "soil",
        tones=(0, 1, 3, 4),
    )

    # 2. Left Guardian Post (천하대장군, slightly leaning organic log x=3..14, y=4..43)
    paint_weathered_timber(
        c,
        lambda y: 8.6 + (0.3 if 20 <= y <= 33 else 0.0),
        8,
        43,
        lambda y: 5.0 if y < 13 else 4.6 if y not in (31, 32) else 4.2,
        seed=11,
    )
    # Carved Samo winged wooden crown seated directly on post top
    c.R(2, 9, 2, 3, "wood", 4)
    c.P(2, 11, "wood", 2)
    c.R(14, 9, 2, 3, "wood", 2)
    c.P(15, 10, "darkwood", 1)
    draw_top_cap_34(c, 8.6, 7.6, 5.1, 2.3, rim_mat="wood", core_mat="cedar", lip_h=2)

    # Sculpted 3D relief guardian face (left)
    c.HL(4, 12, 9, "cedar", 5)
    c.HL(5, 12, 4, "cedar", 6)
    c.HL(4, 13, 10, "cha", 4)
    c.P(8, 12, "darkwood", 2)
    c.P(9, 13, "darkwood", 1)
    c.HL(4, 14, 10, "darkwood", 1)
    for ex, lit_t in ((4, 6), (10, 5)):
        c.R(ex, 15, 3, 3, "cha", 4)
        c.P(ex, 15, "cedar", lit_t)
        c.P(ex + 1, 15, "cedar", lit_t - 1)
        c.P(ex + 1, 16, "darkwood", 0)
        c.P(ex + 2, 17, "darkwood", 1)
    c.R(7, 15, 3, 5, "cha", 5)
    c.R(7, 16, 2, 3, "cedar", 6)
    c.R(9, 17, 2, 3, "wood", 3)
    c.P(6, 18, "cedar", 5)
    c.HL(7, 20, 4, "darkwood", 1)
    c.R(5, 21, 8, 4, "darkwood", 0)
    c.HL(5, 21, 7, "maple", 3)
    c.R(5, 22, 2, 2, "yellow", 4)
    c.R(8, 22, 2, 2, "yellow", 4)
    c.R(11, 22, 2, 2, "yellow", 3)
    c.HL(5, 25, 8, "cedar", 4)
    for bx, bt in ((5, 4), (7, 5), (9, 3), (11, 2)):
        c.R(bx, 26, 2, 2, "wood", bt)
    c.VL(7, 26, 2, "darkwood", 1)
    c.VL(10, 26, 2, "darkwood", 1)

    # Recessed carved trunk tablet + lower rot split
    c.R(7, 30, 4, 10, "wood", 2)
    c.VL(6, 30, 10, "cedar", 4)
    for iy in (31, 34, 37):
        c.R(8, iy, 2, 2, "darkwood", 0)
        c.P(7, iy, "maple", 2)
    c.R(10, 35, 2, 6, "darkwood", 1)
    c.VL(11, 37, 5, "darkwood", 0)

    # 3. Right Guardian Post (지하여장군, shorter & leaning slightly inward x=18..29, y=8..44)
    paint_weathered_timber(
        c,
        lambda y: 23.6 - (0.3 if y < 22 else 0.0),
        12,
        44,
        lambda y: 4.8 if y < 17 else 4.5 if y not in (34, 35) else 4.2,
        seed=27,
    )
    draw_top_cap_34(c, 23.3, 11.2, 4.7, 2.2, rim_mat="wood", core_mat="cha", lip_h=2)

    # Sculpted 3D relief guardian face (right)
    c.HL(19, 15, 4, "cedar", 5)
    c.HL(24, 15, 4, "cha", 4)
    c.HL(19, 16, 9, "darkwood", 1)
    for ex, lit_t in ((19, 6), (25, 5)):
        c.R(ex, 17, 3, 3, "cha", 4)
        c.P(ex, 17, "cedar", lit_t)
        c.P(ex + 1, 18, "darkwood", 0)
        c.P(ex + 2, 19, "darkwood", 1)
    c.R(22, 17, 3, 5, "cha", 5)
    c.R(22, 18, 2, 3, "cedar", 6)
    c.VL(25, 19, 3, "wood", 2)
    c.HL(22, 22, 4, "darkwood", 1)
    c.R(19, 21, 2, 2, "maple", 4)
    c.P(19, 21, "red", 4)
    c.R(26, 21, 2, 2, "maple", 3)
    c.R(20, 24, 7, 3, "darkwood", 0)
    c.R(20, 24, 2, 2, "yellow", 4)
    c.R(23, 25, 2, 2, "yellow", 4)
    c.R(25, 24, 2, 2, "yellow", 3)
    c.HL(20, 27, 7, "cha", 4)
    c.HL(21, 28, 6, "darkwood", 1)

    # Deep rot hollow + pale decay shelf fungi on shaded right side
    c.R(24, 36, 3, 6, "darkwood", 0)
    c.VL(23, 36, 6, "darkwood", 1)
    c.HL(24, 42, 3, "cedar", 4)
    c.R(28, 16, 3, 2, "orange", 5)
    c.HL(28, 17, 3, "orange", 2)
    c.R(27, 19, 3, 2, "orange", 4)
    c.HL(27, 20, 3, "orange", 1)

    # 4. Ritual Geumjul Straw Rope & Hanging Hanji/Talisman Strips (2-3px chunky)
    c.R(4, 28, 10, 2, "yellow", 3)
    c.HL(4, 28, 7, "yellow", 5)
    c.R(11, 29, 3, 1, "yellow", 1)
    c.R(13, 29, 3, 2, "yellow", 4)
    c.R(15, 30, 4, 2, "yellow", 3)
    c.HL(15, 31, 4, "yellow", 1)
    c.R(19, 30, 10, 2, "yellow", 3)
    c.HL(19, 30, 7, "yellow", 5)
    c.R(26, 31, 3, 1, "yellow", 1)
    c.R(15, 32, 3, 5, "cream", 5)
    c.VL(15, 32, 4, "cream", 6)
    c.VL(17, 33, 4, "cream", 2)
    c.R(15, 37, 2, 2, "cream", 4)
    c.R(20, 32, 3, 5, "yellow", 4)
    c.VL(20, 32, 4, "yellow", 5)
    c.R(21, 33, 1, 3, "red", 3)
    c.P(20, 34, "red", 3)

    # 5. Multi-lobed 3/4 Moss Crowns & Base Stones (open sunlit top-left sel-out!)
    sculpt_lobes(
        c,
        [(5.8, 5.8, 2.7, 2.0), (8.6, 5.2, 2.9, 2.1), (11.2, 6.2, 2.2, 1.8), (4.5, 7.2, 2.0, 1.5)],
        "midori",
        tones=(1, 3, 5, 6),
        open_sunlit_rim=True,
    )
    sculpt_lobes(
        c,
        [(23.8, 9.4, 2.6, 1.9), (26.3, 10.0, 2.5, 2.0), (27.4, 11.6, 2.0, 1.7)],
        "moss",
        tones=(1, 2, 4, 5),
        open_sunlit_rim=True,
    )
    sculpt_lobes(c, [(5.5, 39.5, 2.6, 2.1), (7.8, 41.2, 2.8, 2.0)], "midori", tones=(1, 3, 5, 6))
    sculpt_lobes(c, [(13.5, 42.5, 3.2, 2.1), (16.5, 42.0, 2.6, 1.9)], "stone", tones=(1, 2, 4, 5))
    sculpt_lobes(
        c,
        [(19.8, 41.8, 2.8, 2.0), (22.5, 42.8, 2.6, 1.8), (27.5, 42.5, 2.5, 1.9)],
        "moss",
        tones=(1, 2, 4, 5),
    )

    c.foot_shadow(3, 44, 27, h=2, mat="ink", t=0)
    c.foot_shadow(4, 45, 25, h=2, mat="ink", t=0)
    return c


def build_crow_totem(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-fauna-crow-totem (32x32): 짚인형 걸린 저주 나뭇가지."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Root soil mound
    sculpt_lobes(c, [(17.5, 27.2, 4.2, 2.0), (23.0, 27.4, 4.5, 2.0)], "soil", tones=(0, 1, 3, 4))

    # 2. Gnarled 3/4 Deadwood Post (x=17..25, y=3..28) + clear 3/4 top cut plane
    paint_weathered_timber(
        c,
        lambda y: 21.0 + 0.35 * math.sin(y * 0.32),
        4,
        28,
        lambda y: 3.3 if y < 10 else 3.2 if y < 22 else 3.4 + (y - 21) * 0.55,
        seed=41,
    )
    draw_top_cap_34(c, 21.2, 3.8, 3.4, 1.8, rim_mat="wood", core_mat="cedar", lip_h=2)

    c.R(15, 25, 3, 3, "wood", 4)
    c.P(15, 25, "cedar", 5)
    c.R(20, 25, 3, 4, "cha", 3)
    c.VL(20, 25, 3, "cedar", 4)
    c.R(25, 26, 3, 3, "wood", 2)
    c.VL(27, 26, 3, "darkwood", 0)
    c.R(20, 15, 3, 4, "darkwood", 0)
    c.VL(19, 15, 4, "darkwood", 1)
    c.HL(20, 19, 3, "cedar", 4)

    # 3. Crooked 4px-thick 3/4 Deadwood Limb + upward snag
    for lx, rx_end, ly, lh in ((15, 19, 7, 4), (11, 16, 6, 4), (7, 12, 5, 4), (4, 8, 6, 4)):
        w = rx_end - lx
        c.R(lx, ly, w, lh, "wood", 3)
        c.HL(lx, ly, w, "cedar", 5)
        c.HL(lx, ly + 1, w, "cha", 4)
        c.HL(lx, ly + lh - 1, w, "darkwood", 0)
    c.R(11, 3, 3, 3, "wood", 3)
    c.VL(11, 3, 3, "cedar", 5)
    c.VL(13, 3, 3, "darkwood", 1)
    c.R(11, 2, 3, 2, "cedar", 6)
    c.P(13, 3, "cha", 4)
    c.R(3, 7, 2, 3, "wood", 4)
    c.P(3, 7, "cedar", 5)
    c.P(4, 9, "darkwood", 0)

    # 4. Cohesive Dark Crow-Feather Tuft lashed to right fork (x=19..30, y=6..19)
    c.R(19, 8, 6, 3, "red", 3)
    c.HL(19, 8, 4, "red", 4)
    c.HL(20, 10, 5, "yellow", 4)
    c.P(24, 10, "yellow", 2)
    # Overlapping 3-4px raven plumes (glossy kawara blue-slate sheen + kuro deep shadow)
    c.R(24, 7, 6, 3, "kawara", 2)
    c.HL(25, 6, 4, "kawara", 5)
    c.HL(24, 7, 5, "kawara", 4)
    c.HL(25, 9, 5, "kuro", 1)
    c.R(24, 10, 7, 3, "kawara", 2)
    c.HL(24, 10, 6, "kawara", 4)
    c.P(30, 11, "kawara", 3)
    c.HL(24, 12, 6, "kuro", 0)
    c.R(23, 13, 6, 3, "kawara", 1)
    c.HL(23, 13, 5, "kawara", 3)
    c.HL(24, 15, 5, "kuro", 0)
    c.R(22, 15, 4, 4, "kawara", 2)
    c.VL(22, 15, 4, "kawara", 3)
    c.VL(25, 16, 3, "kuro", 0)
    c.R(23, 19, 2, 2, "kuro", 1)

    # 5. Bound Straw Effigy (짚인형, hanging from left limb x=3..14, y=5..26)
    c.R(8, 5, 2, 7, "yellow", 4)
    c.VL(9, 6, 6, "yellow", 2)
    sculpt_lobes(c, [(9.0, 13.3, 3.1, 2.5)], "yellow", tones=(0, 2, 4, 5), open_sunlit_rim=True)
    c.HL(7, 15, 4, "red", 2)
    c.P(7, 15, "red", 4)

    c.R(3, 16, 12, 3, "yellow", 3)
    c.HL(3, 16, 10, "yellow", 5)
    c.HL(4, 18, 11, "yellow", 1)
    c.P(3, 18, "straw", 3)
    c.P(14, 16, "yellow", 4)
    c.P(14, 18, "yellow", 0)

    c.R(6, 16, 6, 6, "yellow", 3)
    c.VL(6, 16, 6, "yellow", 4)
    c.VL(11, 17, 5, "yellow", 1)
    c.R(6, 17, 6, 2, "red", 3)
    c.R(6, 17, 3, 1, "red", 4)
    c.R(7, 20, 4, 2, "maple", 2)
    c.R(8, 18, 2, 4, "cream", 6)
    c.P(9, 19, "red", 3)
    c.P(8, 20, "red", 3)

    c.R(5, 22, 3, 4, "yellow", 3)
    c.VL(5, 22, 4, "yellow", 5)
    c.VL(7, 22, 4, "yellow", 1)
    c.R(5, 25, 2, 2, "yellow", 4)
    c.P(6, 26, "yellow", 1)

    c.R(10, 22, 3, 4, "yellow", 2)
    c.VL(10, 22, 4, "yellow", 4)
    c.VL(12, 22, 4, "yellow", 0)
    c.R(11, 25, 2, 2, "yellow", 2)
    c.P(12, 26, "yellow", 0)

    # 6. Base Moss & 3/4 Stone + Grounded Contact Shadows
    sculpt_lobes(c, [(14.5, 27.5, 2.6, 1.8)], "stone", tones=(1, 2, 4, 5))
    sculpt_lobes(
        c,
        [(18.0, 27.5, 2.5, 1.7), (23.8, 27.2, 2.8, 1.9), (21.5, 23.8, 2.2, 1.6)],
        "midori",
        tones=(1, 3, 5, 6),
    )
    c.foot_shadow(13, 28, 16, h=2, mat="ink", t=0)
    c.foot_shadow(14, 29, 14, h=2, mat="ink", t=0)
    c.foot_shadow(6, 28, 7, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for filename, builder in (
        ("oz-w05-ruin-jangseung-pair.png", build_jangseung_pair),
        ("oz-w05-fauna-crow-totem.png", build_crow_totem),
    ):
        out_path = OUT_DIR / filename
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
