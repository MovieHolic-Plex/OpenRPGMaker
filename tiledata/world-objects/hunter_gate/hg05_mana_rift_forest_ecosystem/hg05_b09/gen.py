#!/usr/bin/env python3
"""HG05 Micro-Batch 09 generator — hg-w05-grove-spore-thicket (96x80, 6x5 tiles).

OPRN v5 + Derek Yu v3.1 mode:
- Multi-layered 3/4 dense dungeon grove mixing tall teal-emerald canopy crowns,
  gnarled mana-veined trunks, giant sapphire mushroom caps, and glowing ferns.
- Selective outlining (open sunlit top-left crowns, shaded bottom-right overhangs),
  contiguous 3-7px organic clusters, chunky >=2-5px stalks/roots/fronds, 2px foot_shadow.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, rnd, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/hunter-gate.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_canopy_lobe(
    c: MaterialCanvas,
    sub_spheres: list[tuple[float, float, float, float]],
    mat: str,
    *,
    accent_mat: str | None = None,
    base_tone: int = 3,
    seed: int = 1,
    cast_dark_below_y: float | None = None,
) -> None:
    """Sculpt overlapping 3D foliage lobes with organic 2-4px leaf clusters & v3.1 sel-out."""
    n = c.ramp_len(mat)
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for idx, (cx, cy, rx, ry) in enumerate(sub_spheres):
        for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
                dx = (x + 0.5 - cx) / max(rx, 0.1)
                dy = (y + 0.5 - cy) / max(ry, 0.1)
                ang = int((math.atan2(dy, dx) + math.pi) * 2.8)
                wobble = ((h32(ang, idx, seed + 17) % 5) - 2) * 0.04
                d = dx * dx + dy * dy
                if d <= 0.97 + wobble:
                    prev = pts.get((x, y))
                    if prev is None or idx >= prev[0]:
                        pts[(x, y)] = (idx, dx, dy, min(1.0, d))

    for (x, y), (idx, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d * 0.86))
        sun = (-0.60 * dx - 0.75 * dy) * 0.80 + (nz - 0.44) * 0.55
        # Smooth multi-pixel organic leaf cluster field (2x2 + 3x3 coherent clumps, zero 1px speckle)
        clump = (rnd(x // 2, y // 2, seed + idx * 7) - 0.5) * 0.34 + (rnd((x + 1) // 3, y // 3, seed + 53) - 0.5) * 0.24
        val = sun + clump - (0.32 if (cast_dark_below_y is not None and y > cast_dark_below_y) else 0.0)
        dt = 2 if val > 0.58 else 1 if val > 0.22 else 0 if val > -0.15 else -1 if val > -0.48 else -2
        t = max(0, min(n - 1, base_tone + dt))
        if accent_mat is not None and val > 0.52 and (h32(x // 3, y // 2, seed + 91) % 3 == 0):
            an = c.ramp_len(accent_mat)
            c.P(x, y, accent_mat, min(an - 1, an - 2 if val < 0.78 else an - 1))
        else:
            c.P(x, y, mat, t)

    # Soft 3D inter-lobe occlusion crease (steps down 1-2 tones without harsh black comic lines in sunlit zones)
    for (x, y), (idx, _dx, dy, d) in pts.items():
        if d > 0.66 and dy < -0.12:
            for ox, oy in ((0, -1), (-1, -1)):
                nb = pts.get((x + ox, y + oy))
                if nb is not None and nb[0] < idx:
                    g = c.get(x + ox, y + oy)
                    if g is not None:
                        floor_t = 2 if y < 22 else 1
                        c.P(x + ox, y + oy, g[0], max(floor_t, g[1] - 1))

    # Selective outlining: open sunlit top-left crowns; dark shade strictly on bottom-right overhangs
    for (x, y), (_idx, dx, dy, _d) in pts.items():
        up_o, dn_o = (x, y - 1) not in pts, (x, y + 1) not in pts
        lf_o, rt_o = (x - 1, y) not in pts, (x + 1, y) not in pts
        if not (up_o or dn_o or lf_o or rt_o):
            continue
        g = c.get(x, y)
        if g is None:
            continue
        gm, gt = g
        gn = c.ramp_len(gm)
        if dn_o or (rt_o and dy > 0.08):
            c.P(x, y, gm, 0 if dy > 0.38 else min(gt, 1))
        elif (up_o and dx < 0.28) or (lf_o and dy < 0.28):
            c.P(x, y, gm, max(3, min(gn - 2, gt)))
        else:
            c.P(x, y, gm, min(gt, 2))


def paint_gnarled_trunk(
    c: MaterialCanvas,
    cx_top: float,
    y_top: int,
    cx_bot: float,
    y_bot: int,
    w_top: float,
    w_bot: float,
    *,
    roots: list[tuple[int, int, int, int]],
    seed: int = 7,
) -> None:
    """3/4 furrowed mana-rift tree trunk with chunky buttress roots & 2px glowing cyan bark fissure."""
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / span
        cx = cx_top + (cx_bot - cx_top) * u + math.sin(u * 3.1 + seed) * 1.1
        hw = 0.5 * (w_top + (w_bot - w_top) * u) + (max(0.0, u - 0.62) / 0.38) ** 1.7 * 4.2
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        under = y < y_top + 6
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, hw)
            t = 2 if x == x0 else 0 if x == x1 else (4 if nx < -0.28 else 3 if nx < 0.22 else 2 if nx < 0.62 else 1)
            if (((x - x0) // 2 + (y // 5)) % 4 == 1) and x0 + 1 < x < x1 - 1:
                t = max(1, t - 1)
            c.P(x, y, "wood", max(0, t - (2 if under else 0)))

    for rx0, ry0, rx1, ry1 in roots:
        steps = max(abs(rx1 - rx0), abs(ry1 - ry0), 1)
        for k in range(steps + 1):
            u = k / steps
            px = int(round(rx0 + (rx1 - rx0) * u))
            py = int(round(ry0 + (ry1 - ry0) * u + math.sin(u * math.pi) * 0.7))
            th = 4 if u < 0.55 else 3
            c.P(px, py - 1, "wood", 4 if rx1 <= rx0 else 3)
            for dy in range(th - 1):
                c.P(px, py + dy, "wood", 3 if dy == 0 else 1)
            c.P(px, py + th - 1, "wood", 0)

    vy0, vy1 = y_top + 5, y_bot - 2
    for y in range(vy0, vy1 + 1):
        u = (y - vy0) / max(1, vy1 - vy0)
        vx = int(round(cx_top + (cx_bot - cx_top) * u - 1.0 + math.sin(u * 4.2) * 1.2))
        c.P(vx, y, "glass", 6 if 0.2 < u < 0.8 else 5)
        c.P(vx + 1, y, "glass", 4)
        if c.on(vx - 1, y):
            c.P(vx - 1, y, "teal", 3)


def paint_mossy_boulder(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 3) -> None:
    """Grounded 3/4 slate boulder with ~40% lit mossy top plane & shaded front cliff face."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx, dy = (x - cx) / max(1.0, rx), (y - cy) / max(1.0, ry)
            if dx * dx + dy * dy > 0.96:
                continue
            if dy < -0.10:
                _, t = tex_cluster(x, y, "stone", 4 if dx < 0.25 else 3, s=seed, scale=3, amt=0.25)
                c.P(x, y, "moss" if (dy < -0.30 and dx < 0.38) else "stone", (4 if dx < -0.05 else 3) if dy < -0.30 and dx < 0.38 else t)
            elif abs(dy + 0.10) < 0.15:
                c.P(x, y, "moss" if dx < 0.15 else "stone", 4 if dx < 0.3 else 3)
            else:
                c.P(x, y, "stone", 2 if dx < -0.15 else 1 if dx < 0.45 else 0)


def paint_crystal_shard(c: MaterialCanvas, bx: int, by: int, tx: int, ty: int, half_w: int = 2) -> None:
    """Chunky 4-5px faceted cyan mana crystal shard with central specular ridge."""
    steps = max(abs(tx - bx), abs(ty - by), 1)
    for k in range(steps + 1):
        u = k / steps
        cx, cy = bx + (tx - bx) * u, by + (ty - by) * u
        hw = max(1.1, half_w * (1.0 - 0.55 * (u ** 1.6)))
        for ox in range(int(math.floor(-hw)), int(math.ceil(hw)) + 1):
            px, py = int(round(cx + ox)), int(round(cy))
            if u > 0.80:
                c.P(px, py, "glass", 6 if ox <= 0 else 5)
            elif ox < 0:
                c.P(px, py, "glass", 6 if u > 0.45 else 5)
            elif ox == 0:
                c.P(px, py, "coolwhite", 5 if u > 0.35 else 4)
            else:
                c.P(px, py, "glass", 3 if ox == 1 else 2)


def paint_sapphire_mushroom(
    c: MaterialCanvas,
    cx: int,
    cap_cy: int,
    rx: int,
    ry: int,
    stalk_h: int,
    stalk_w: int,
    *,
    tilt: float = 0.0,
    spots: list[tuple[int, int, int, int]],
) -> None:
    """Sculpted 3/4 sapphire mushroom: chunky curved stalk, recessed 3/4 gill crescent, dome cap & glowing spots."""
    # 1. Chunky curved 3/4 stalk (lit left, cool bounce mid, shaded right + under-gill collar shadow)
    stalk_top, stalk_bot = cap_cy + 2, cap_cy + stalk_h
    hw = stalk_w / 2.0
    for y in range(stalk_top, stalk_bot + 1):
        u = (y - stalk_top) / max(1, stalk_bot - stalk_top)
        scx = cx + tilt * u * 2.6 + math.sin(u * 2.2) * 0.6
        cur_hw = hw * (0.88 + 0.30 * (u ** 1.5))
        x0, x1 = int(round(scx - cur_hw)), int(round(scx + cur_hw))
        for x in range(x0, x1 + 1):
            nx = (x - scx) / max(0.8, cur_hw)
            if y <= stalk_top + 2:
                c.P(x, y, "navy", 1 if nx < 0.1 else 0)
            elif x == x0:
                c.P(x, y, "tile", 3)
            elif x == x1 or y == stalk_bot:
                c.P(x, y, "tile", 1)
            elif nx < -0.20:
                c.P(x, y, "cream", 5)
            elif nx < 0.26:
                c.P(x, y, "cream", 4)
            else:
                c.P(x, y, "tile", 4)

    # 2. Foreshortened 3/4 underside gill crescent tucked inside the cap's front rim (tapers cleanly at sides)
    gill_rx = max(3, rx - 2)
    for dx_i in range(-gill_rx, gill_rx + 1):
        nx = dx_i / max(1.0, gill_rx)
        arch_h = int(round((1.0 - nx * nx) * (2.6 if rx >= 12 else 1.8)))
        if arch_h <= 0:
            continue
        y_start = cap_cy + int(round(ry * 0.26))
        rib = (dx_i + 30) % 3
        for dy_i in range(arch_h + 1):
            px, py = cx + dx_i, y_start + dy_i
            if dy_i == arch_h:
                c.P(px, py, "navy", 1)
            elif rib == 0:
                c.P(px, py, "glass", 5 if nx < 0.2 else 4)
            elif rib == 1:
                c.P(px, py, "blue", 3 if nx < 0.25 else 2)
            else:
                c.P(px, py, "navy", 1)

    # 3. Smooth 3/4 sapphire dome cap (no 1px cardinal spikes)
    cap_pts: set[tuple[int, int]] = set()
    for y in range(cap_cy - ry, cap_cy + int(round(ry * 0.36)) + 2):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x + 0.0 - cx) / max(1.0, rx - 0.25)
            dy = (y - cap_cy) / max(1.0, (ry - 0.25) if y <= cap_cy else ry * 0.38)
            if dx * dx + dy * dy <= 0.96:
                cap_pts.add((x, y))

    for (x, y) in cap_pts:
        dx, dy = (x - cx) / max(1.0, rx), (y - cap_cy) / max(1.0, ry)
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx + dy * dy)))
        lit = (-0.58 * dx - 0.72 * dy) * 0.82 + (nz - 0.35) * 0.55
        t = 5 if lit > 0.56 else 4 if lit > 0.18 else 3 if lit > -0.18 else 2 if lit > -0.50 else 1
        c.P(x, y, "blue", t)

    for (x, y) in cap_pts:
        up_o, dn_o = (x, y - 1) not in cap_pts, (x, y + 1) not in cap_pts
        lf_o, rt_o = (x - 1, y) not in cap_pts, (x + 1, y) not in cap_pts
        dx, dy = (x - cx) / max(1.0, rx), (y - cap_cy) / max(1.0, ry)
        if dn_o:
            c.P(x, y, "navy", 1 if dx > 0.15 else 2)
            if (x, y - 1) in cap_pts and dx < 0.45:
                c.P(x, y - 1, "blue", 4 if dx < 0.0 else 3)
        elif rt_o and dy > -0.2:
            c.P(x, y, "navy", 1)
        elif (up_o and dx < 0.32) or lf_o:
            c.P(x, y, "blue", 4 if (dx < 0.0 and dy <= 0.0) else 3)

    # 4. Chunky 2-4px foreshortened glowing cyan spore patches
    for sx, sy, sw, sh in spots:
        for j in range(sh):
            for i in range(sw):
                px, py = cx + sx + i, cap_cy + sy + j
                if (px, py) in cap_pts and (px, py + 1) in cap_pts:
                    core = (i == 0 and j == 0) or (sw >= 3 and i == 1 and j == 0)
                    c.P(px, py, "coolwhite" if core else "glass", 5 if core else 6)


def paint_glowing_fern_rosette(c: MaterialCanvas, cx: int, cy: int, fronds: list[tuple[float, float, int]]) -> None:
    """Lush 3/4 bioluminescent dungeon fern clump with chunky 3px arched blades & glowing cyan tips."""
    for dy in range(-2, 3):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 14 and cy + dy <= 75:
                c.P(cx + dx, cy + dy, "foliage", 0 if dy > 0 else 1)

    for dir_x, dir_y, length in fronds:
        for step in range(1, length + 1):
            u = step / max(1, length)
            px = int(round(cx + dir_x * step))
            py = min(74, int(round(cy + dir_y * step + (u * u) * 2.2)))
            sx = 1 if dir_x >= 0 else -1
            if u > 0.72:
                c.P(px, py - 1, "glass", 6)
                c.P(px, py, "teal", 5)
                c.P(px + sx, py, "glass", 5)
                c.P(px, min(75, py + 1), "teal", 2)
            elif u > 0.32:
                c.P(px, py - 1, "teal", 5 if dir_y <= 0 else 4)
                c.P(px, py, "teal", 3)
                c.P(px + sx, py, "foliage", 4)
                c.P(px, min(75, py + 1), "foliage", 1)
            else:
                c.P(px, py - 1, "teal", 3)
                c.P(px, py, "foliage", 2)
                c.P(px, min(75, py + 1), "foliage", 0)


def build_spore_thicket(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(96, 80, ramps)

    # 1. Deep understory foliage mass bridging the thicket interior
    paint_canopy_lobe(
        c,
        [(48, 30, 17, 13), (36, 36, 15, 11), (61, 36, 16, 12), (49, 43, 20, 11)],
        "foliage",
        base_tone=2,
        seed=11,
        cast_dark_below_y=36,
    )

    # 2. Grounded moss floor mound & 3/4 mossy slate boulders
    mid, half = 48.0, 40.0
    for x in range(8, 89):
        nx = abs(x - mid) / half
        y_top = 75 - int(round((1.0 - nx * nx) * 6.0))
        for y in range(y_top, 76):
            if y >= 74:
                c.P(x, y, "foliage", 0 if y == 75 else 1)
            else:
                _, t = tex_cluster(x, y, "foliage", 3 if x < 54 else 2, s=41, scale=4, amt=0.32)
                c.P(x, y, "foliage", max(1, min(4, t)))
    paint_mossy_boulder(c, 15, 68, 9, 5, seed=5)
    paint_mossy_boulder(c, 45, 70, 10, 5, seed=9)
    paint_mossy_boulder(c, 81, 69, 9, 5, seed=14)

    # 3. Gnarled mana-rift trunks & jutting 4-5px cyan crystal shards
    paint_gnarled_trunk(c, 68, 32, 70, 66, 8, 11, roots=[(66, 62, 58, 69), (73, 62, 81, 68)], seed=19)
    paint_gnarled_trunk(c, 29, 28, 31, 68, 10, 13, roots=[(26, 61, 16, 70), (31, 63, 29, 72), (36, 61, 44, 70)], seed=7)
    paint_crystal_shard(c, 36, 60, 44, 51, half_w=2)
    paint_crystal_shard(c, 39, 64, 46, 58, half_w=2)
    paint_crystal_shard(c, 23, 61, 16, 53, half_w=2)
    paint_crystal_shard(c, 74, 62, 83, 53, half_w=2)

    # 4. Multi-lobed 3/4 tall teal-emerald canopy crowns (7+ overlapping sculpted lobes)
    paint_canopy_lobe(
        c,
        [(69, 16, 13, 9), (59, 22, 12, 9), (79, 23, 12, 9), (68, 26, 14, 10), (82, 31, 10, 8)],
        "foliage",
        accent_mat="teal",
        base_tone=3,
        seed=23,
        cast_dark_below_y=30,
    )
    paint_canopy_lobe(
        c,
        [(49, 19, 12, 8), (44, 25, 11, 8), (55, 26, 11, 8)],
        "teal",
        accent_mat="foliage",
        base_tone=3,
        seed=31,
        cast_dark_below_y=29,
    )
    paint_canopy_lobe(
        c,
        [(29, 12, 13, 8), (17, 19, 12, 9), (39, 18, 12, 9), (13, 28, 10, 8), (26, 25, 14, 10), (37, 29, 12, 8)],
        "foliage",
        accent_mat="teal",
        base_tone=4,
        seed=37,
        cast_dark_below_y=29,
    )

    # 5. Giant & companion sapphire mushroom caps (XL -> L -> M -> S hierarchy)
    paint_sapphire_mushroom(c, 49, 55, 8, 5, 13, 5, tilt=-0.25, spots=[(-4, -2, 3, 2), (2, -1, 2, 2)])
    paint_sapphire_mushroom(
        c, 21, 50, 11, 7, 16, 6, tilt=-0.35, spots=[(-6, -3, 3, 2), (-1, -5, 3, 2), (4, -2, 3, 2), (-3, 0, 2, 2)]
    )
    paint_sapphire_mushroom(
        c,
        63,
        45,
        15,
        9,
        21,
        8,
        tilt=0.30,
        spots=[(-9, -3, 4, 2), (-3, -6, 4, 2), (4, -5, 3, 2), (-2, -1, 3, 2), (7, -1, 3, 2)],
    )
    paint_sapphire_mushroom(c, 79, 56, 8, 5, 12, 5, tilt=0.45, spots=[(-4, -2, 3, 2), (2, -2, 2, 2)])

    # 6. Foreground bioluminescent glowing fern rosettes & rooted 3x2 spore bulbs
    paint_glowing_fern_rosette(
        c, 14, 68, [(-1.0, -0.5, 8), (-0.85, 0.12, 8), (-0.3, -0.75, 7), (0.65, -0.45, 7), (0.95, 0.12, 7), (0.15, 0.38, 5)]
    )
    paint_glowing_fern_rosette(
        c, 39, 69, [(-0.95, -0.45, 8), (-0.75, 0.16, 7), (-0.15, -0.7, 7), (0.8, -0.45, 8), (0.95, 0.15, 7), (0.1, 0.35, 5)]
    )
    paint_glowing_fern_rosette(
        c, 73, 69, [(-0.95, -0.4, 8), (-0.65, 0.18, 7), (0.1, -0.72, 7), (0.95, -0.45, 8), (1.0, 0.12, 8), (0.2, 0.35, 5)]
    )
    for bx, by in ((27, 71), (54, 71), (65, 72)):
        c.R(bx, by, 3, 2, "glass", 5)
        c.P(bx, by, "coolwhite", 5)
        c.HL(bx, by + 2, 3, "teal", 2)

    # 7. Crisp 2px opaque grounded contact shadow along the entire thicket footprint
    for x in range(5, 91):
        for y in range(75, 56, -1):
            if c.on(x, y):
                if y >= 68:
                    c.foot_shadow(x, y + 1, 1, h=2, mat="ink", t=0)
                break

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_spore_thicket(ramps)
    out_path = OUT_DIR / "hg-w05-grove-spore-thicket.png"
    canvas.save(out_path)
    print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
