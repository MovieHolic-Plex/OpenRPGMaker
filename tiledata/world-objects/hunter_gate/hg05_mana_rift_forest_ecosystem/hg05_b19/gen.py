#!/usr/bin/env python3
"""Hunter Gate mana-rift forest ecosystem micro-batch hg05_b19 (4 sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
- Overlapping multi-lobed 3D clay volumes lit from 45-deg top-left (30-45% 3/4 top planes)
- Selective outlining: open sunlit top-left crowns; dark tones reserved for bottom-right & crevices
- Contiguous 3-8px value clusters (zero #000000, zero 1px salt-and-pepper noise)
- Chunky 2-5px stalks, roots, shelf brackets, and faceted mana crystal prisms
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def directional_selout(mc: MaterialCanvas, *, sun_keep_y: int = 3) -> None:
    """Derek Yu v3.1 selective outlining: open sunlit top-left, shaded bottom-right & overhangs."""
    snap = [row[:] for row in mc.m_grid]
    w, h = mc.w, mc.h
    updates: list[tuple[int, int, str, int]] = []
    for y in range(h):
        for x in range(w):
            if snap[y][x] < 0:
                continue
            g = mc.get(x, y)
            if g is None or g[0] == "ink":
                continue
            mat, t = g
            up = y == 0 or snap[y - 1][x] < 0
            dn = y == h - 1 or snap[y + 1][x] < 0
            lf = x == 0 or snap[y][x - 1] < 0
            rt = x == w - 1 or snap[y][x + 1] < 0
            if not (up or dn or lf or rt):
                continue
            n = mc.ramp_len(mat)
            if dn:
                updates.append((x, y, mat, 0 if y >= h - 4 else min(t, 1)))
            elif rt and not up:
                updates.append((x, y, mat, min(t, 1)))
            elif lf and y > (h * 2) // 3 and not up:
                updates.append((x, y, mat, min(t, 2)))
            elif up and y <= sun_keep_y:
                updates.append((x, y, mat, max(t, min(n - 2, 3))))
    for x, y, mat, nt in updates:
        mc.P(x, y, mat, nt)


def poly_clustered(
    mc: MaterialCanvas,
    pts: list[tuple[float, float]],
    mat: str,
    base: int,
    *,
    seed: int = 3,
    scale: int = 4,
    amt: float = 0.34,
) -> None:
    mc.poly(pts, lambda x, y: tex_cluster(x, y, mat, base, s=seed, scale=scale, amt=amt))


def thick_curve(
    mc: MaterialCanvas,
    waypoints: list[tuple[float, float]],
    width: float,
    lit: tuple[str, int],
    mid: tuple[str, int],
    shd: tuple[str, int],
) -> None:
    """Chunky 3-4px organic root or stalk with 45-deg top-left lit/mid/shaded cross-section."""
    half = width / 2.0
    for idx in range(len(waypoints) - 1):
        x0, y0 = waypoints[idx]
        x1, y1 = waypoints[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3), 2)
        dx_s, dy_s = x1 - x0, y1 - y0
        slen = max(0.01, math.hypot(dx_s, dy_s))
        nx, ny = -dy_s / slen, dx_s / slen
        if nx + ny < 0:
            nx, ny = -nx, -ny
        r = int(math.ceil(half)) + 1
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + dx_s * u, y0 + dy_s * u
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    px, py = int(round(cx + ox)), int(round(cy + oy))
                    if math.hypot(px - cx, py - cy) > half + 0.16:
                        continue
                    proj = ((px - cx) * nx + (py - cy) * ny) / max(0.5, half)
                    col = lit if proj < -0.20 else mid if proj < 0.36 else shd
                    mc.P(px, py, col[0], col[1])


def draw_shelf_plate(mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, boost: int = 0) -> None:
    """Broad 3/4 overlapping cyan-cream shelf fungus bracket with 2px glowing front lip & dark gill crease."""
    for dy in range(0, ry + 3):
        for dx in range(-rx, rx + 1):
            if (dx / float(rx)) ** 2 + ((dy - 0.4) / float(ry + 1.5)) ** 2 <= 1.04 and dy >= ry:
                mc.P(cx + dx, cy + dy + 1, "ibushi", 0)
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / float(rx), dy / float(max(1, ry))
            r2 = nx * nx + ny * ny
            if r2 > 1.03:
                continue
            rad = math.sqrt(r2)
            sun = -nx * 0.5 - ny * 0.6
            if rad < 0.50:
                mc.P(cx + dx, cy + dy, "cream", min(6, 4 + boost + (1 if sun > 0.0 else 0)))
            elif rad < 0.80:
                mc.P(cx + dx, cy + dy, "teal", min(5, 4 + boost if sun > -0.1 else 3))
            else:
                mc.P(cx + dx, cy + dy, "glass", min(6, 5 + boost) if (dy >= 0 or dx <= 0) else 4)
    for dx in range(-rx + 1, rx):
        nx = dx / float(rx)
        fy = cy + int(round(ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
        mc.P(cx + dx, fy, "glass", 6 if dx <= rx // 3 else 5)
        mc.P(cx + dx, fy + 1, "teal", 3 if dx < 0 else 1)


def build_fungi_shelf_bracket(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fungi-shelf-bracket (32x16): Low mossy rock layered with broad 3/4 cyan-cream shelf fungus plates."""
    mc = MaterialCanvas(32, 16, ramps)
    # Multi-lobed cool-granite low boulder with broad 3/4 sunlit upper facets
    poly_clustered(mc, [(2, 7), (10, 2), (22, 2), (29, 6), (30, 12), (22, 14), (7, 14), (2, 12)], "stone", 2, seed=11)
    poly_clustered(mc, [(3, 7), (10, 2), (21, 2), (25, 5), (17, 8), (5, 8)], "stone", 5, seed=17, scale=3)
    poly_clustered(mc, [(6, 5), (11, 2), (18, 2), (15, 5), (7, 6)], "stone", 6, seed=19, scale=3)
    poly_clustered(mc, [(20, 6), (29, 6), (30, 12), (22, 14), (16, 12)], "ibushi", 1, seed=23, scale=3)
    mc.line(15, 6, 18, 13, "stone", 0)

    # Dark forest moss cushions on upper-left crest & right rock shoulder
    mc.blob([(5.5, 5.2, 3.0), (8.8, 3.6, 2.4)], "moss", base=3, s=31, rim=None)
    mc.blob([(25.2, 5.6, 2.8), (27.5, 7.8, 2.5), (4.5, 11.2, 2.4)], "foliage", base=2, s=37, rim=None)

    # 4 broad stepped 3/4 shelf brackets cascading down-right across the rock face
    draw_shelf_plate(mc, cx=15, cy=4, rx=5, ry=2, boost=1)
    draw_shelf_plate(mc, cx=8, cy=8, rx=5, ry=2, boost=1)
    draw_shelf_plate(mc, cx=18, cy=8, rx=6, ry=2, boost=1)
    draw_shelf_plate(mc, cx=24, cy=11, rx=5, ry=2, boost=0)

    directional_selout(mc, sun_keep_y=3)
    mc.foot_shadow(4, 14, 25, h=2, mat="ink", t=0)
    return mc


def draw_spore_bulb(mc: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, *, seed: int) -> None:
    """Multi-lobed navy-and-pink glowing spore pod with open sunlit top-left crown & navy husk ribs."""
    mc.blob(
        [
            (cx - rx * 0.24, cy - ry * 0.16, rx * 0.78),
            (cx + rx * 0.28, cy + ry * 0.06, rx * 0.75),
            (cx - rx * 0.05, cy - ry * 0.36, rx * 0.72),
            (cx + rx * 0.05, cy + ry * 0.36, rx * 0.68),
        ],
        "navy",
        base=3,
        s=seed,
        rim=None,
    )
    for y in range(int(cy - ry), int(cy + ry + 1)):
        for x in range(int(cx - rx), int(cx + rx + 1)):
            dx = (x + 0.5 - cx) / max(1.0, rx)
            dy = (y + 0.5 - cy) / max(1.0, ry)
            d = dx * dx + dy * dy
            if d > 0.90:
                continue
            on_rib = (0.04 <= dx - dy * 0.22 <= 0.34) and dy > -0.28
            if dy < -0.26 and dx < 0.45 and d < 0.85:
                mc.P(x, y, "pink", 5 if dx < 0.15 else 4)
            elif not on_rib and dy < 0.44 and d < 0.76:
                mc.P(x, y, "pink", 5 if (dx < -0.10 and dy < 0.05) else 4 if dx < 0.25 else 3)
            elif on_rib:
                mc.P(x, y, "navy", 3 if dy < 0 else 1)
            elif dy >= 0.44:
                mc.P(x, y, "navy", 2 if dx < -0.1 else 0)


def build_fungi_violet_pods(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fungi-violet-pods (16x32): Two thick 3px stalks topped with bulbous navy-and-pink spore bulbs."""
    mc = MaterialCanvas(16, 32, ramps)
    mc.blob([(5.5, 27.0, 3.4), (9.8, 27.2, 3.6), (12.2, 28.0, 2.4)], "foliage", base=2, s=41, rim=None)
    mc.blob([(7.0, 26.2, 2.5), (4.0, 27.4, 2.2)], "moss", base=3, s=43, rim=None)

    # Tall left-back 3px stalk + main glowing spore bulb
    thick_curve(mc, [(6.5, 27.5), (5.5, 21.0), (5.5, 15.0), (6.0, 10.5)], 3.1, ("cedar", 5), ("wood", 3), ("darkwood", 1))
    mc.HL(5, 16, 3, "kawara", 4)
    mc.HL(5, 17, 3, "navy", 1)
    draw_spore_bulb(mc, cx=6.2, cy=7.4, rx=4.6, ry=5.2, seed=53)
    mc.HL(5, 12, 4, "navy", 0)

    # Shorter front-right 3px stalk + overlapping second spore bulb
    thick_curve(mc, [(10.2, 28.0), (11.0, 23.5), (10.8, 18.5)], 3.0, ("cedar", 4), ("wood", 2), ("darkwood", 0))
    mc.VL(7, 14, 6, "darkwood", 0)
    draw_spore_bulb(mc, cx=10.6, cy=16.5, rx=3.8, ry=4.3, seed=67)
    mc.HL(9, 20, 4, "navy", 0)

    # Compact basal bud pod at lower-left
    draw_spore_bulb(mc, cx=4.0, cy=24.2, rx=2.3, ry=2.4, seed=71)

    directional_selout(mc, sun_keep_y=4)
    mc.foot_shadow(3, 29, 11, h=2, mat="ink", t=0)
    return mc


def draw_puffball(mc: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, *, pore: tuple[int, int] | None) -> None:
    """Squat 3/4 pale-cyan puffball dome with 35-40% lit top crown & subtle apical ostiole dimple."""
    for y in range(int(cy - ry - 1), int(cy + ry + 1)):
        for x in range(int(cx - rx - 1), int(cx + rx + 1)):
            dx = (x + 0.5 - cx) / max(1.0, rx)
            dy = (y + 0.5 - cy) / max(1.0, ry)
            d = dx * dx + (dy * (0.88 if dy < 0 else 1.12)) ** 2
            if d > 1.0:
                continue
            if dy < -0.20 and dx < 0.40 and d < 0.84:
                mc.P(x, y, "coolwhite" if (dx < 0.0 and dy < -0.34) else "glass", 5 if dx < 0.0 and dy < -0.34 else 6)
            elif dy < 0.26 and dx < 0.48:
                mc.P(x, y, "teal", 5 if dx < 0.0 else 4)
            elif dy < 0.60 and dx < 0.66:
                mc.P(x, y, "glass", 4 if dx < 0 else 3)
            else:
                mc.P(x, y, "teal", 2 if dx < -0.2 else 1)
    if pore is not None:
        mc.P(pore[0], pore[1], "teal", 3)
        mc.P(pore[0] + 1, pore[1], "glass", 4)


def build_fungi_puffball_trio(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fungi-puffball-trio (16x16): Three round 3/4 pale-cyan puffball mushrooms nestled in dark moss."""
    mc = MaterialCanvas(16, 16, ramps)
    mc.blob([(4.5, 11.5, 3.6), (8.5, 11.8, 3.8), (12.0, 11.5, 3.2), (7.5, 9.0, 3.4)], "foliage", base=1, s=83, rim=None)
    mc.blob([(3.2, 10.5, 2.3), (12.8, 10.2, 2.2)], "moss", base=2, s=89, rim=None)

    draw_puffball(mc, cx=5.9, cy=5.3, rx=4.2, ry=3.8, pore=(5, 4))
    mc.line(7, 6, 9, 10, "teal", 0)
    draw_puffball(mc, cx=10.8, cy=8.4, rx=3.6, ry=3.3, pore=(10, 7))
    mc.HL(3, 8, 4, "teal", 1)
    mc.VL(7, 9, 4, "teal", 0)
    draw_puffball(mc, cx=4.6, cy=10.5, rx=2.7, ry=2.4, pore=None)

    # Chunky 2-3px moss blades cradling bases
    mc.R(1, 11, 2, 2, "moss", 3)
    mc.R(6, 12, 3, 2, "foliage", 2)
    mc.R(7, 13, 2, 1, "foliage", 0)
    mc.R(12, 12, 2, 2, "foliage", 1)

    directional_selout(mc, sun_keep_y=3)
    mc.foot_shadow(2, 14, 12, h=2, mat="ink", t=0)
    return mc


def draw_crystal_prism(mc: MaterialCanvas, tip: tuple[float, float], base_pt: tuple[float, float], half_w: float) -> None:
    """Watertight chunky 4-5px faceted cyan mana crystal prism (zero pinhole seams)."""
    tx, ty = tip
    bx, by = base_pt
    dx, dy = tx - bx, ty - by
    slen = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / slen, dx / slen
    if nx + ny < 0:
        nx, ny = -nx, -ny
    l_sh = (tx - dx * 0.25 - nx * half_w, ty - dy * 0.25 - ny * half_w)
    r_sh = (tx - dx * 0.25 + nx * half_w, ty - dy * 0.25 + ny * half_w)
    l_bs = (bx - nx * (half_w * 0.9), by - ny * (half_w * 0.9))
    r_bs = (bx + nx * (half_w * 0.9), by + ny * (half_w * 0.9))

    # 1) Full outer hull first so zero internal transparent gaps can ever form
    mc.poly([tip, l_sh, l_bs, r_bs, r_sh], lambda x, y: ("teal", 3 if y < (ty + by) * 0.45 else 2))
    # 2) Sunlit top-left facet
    mc.poly([tip, l_sh, l_bs, base_pt], lambda x, y: ("glass", 6 if y < (ty + by) * 0.48 else 5))
    # 3) Specular ridge & shaded right edge
    mx, my = tx * 0.55 + bx * 0.45, ty * 0.55 + by * 0.45
    mc.line(int(round(tx)), int(round(ty)), int(round(mx)), int(round(my)), "coolwhite", 5)
    mc.line(int(round(r_sh[0])), int(round(r_sh[1])), int(round(r_bs[0])), int(round(r_bs[1])), "teal", 1)


def build_rock_root_crystal(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-rock-root-crystal (48x48): Massive 3/4 faceted cool-granite boulder gripped by 3px roots & cyan crystal seam."""
    mc = MaterialCanvas(48, 48, ramps)

    # 1) Massive multi-lobed 3/4 granite boulder hull + shaded lower-right cliff faces
    poly_clustered(mc, [(9, 7), (21, 5), (32, 7), (41, 13), (44, 24), (43, 38), (35, 43), (13, 44), (5, 38), (4, 20)], "stone", 2, seed=101, scale=5)
    poly_clustered(mc, [(26, 17), (41, 13), (44, 24), (43, 38), (35, 43), (23, 43), (21, 29)], "ibushi", 2, seed=103, scale=5)
    poly_clustered(mc, [(31, 24), (44, 24), (43, 38), (35, 43), (27, 43)], "ibushi", 1, seed=107, scale=4)

    # 2) Broad 35-40% 3/4 sunlit granite top planes across 4 stepped rock blocks
    poly_clustered(mc, [(9, 8), (21, 5), (30, 7), (27, 16), (17, 19), (8, 15)], "stone", 5, seed=109, scale=4)
    poly_clustered(mc, [(11, 7), (21, 5), (26, 7), (22, 13), (11, 13)], "stone", 6, seed=113, scale=4)
    mc.line(8, 15, 17, 19, "concrete", 6)
    mc.line(8, 16, 17, 20, "stone", 1)

    poly_clustered(mc, [(4, 20), (13, 18), (18, 22), (14, 28), (5, 27)], "stone", 4, seed=127, scale=4)
    mc.line(5, 27, 14, 28, "stone", 5)
    poly_clustered(mc, [(5, 28), (15, 28), (16, 41), (6, 38)], "pavement", 2, seed=131, scale=4)

    poly_clustered(mc, [(28, 11), (38, 12), (41, 17), (33, 21), (26, 18)], "stone", 4, seed=137, scale=4)
    mc.line(26, 18, 33, 21, "stone", 5)
    mc.line(27, 19, 34, 22, "ibushi", 0)

    poly_clustered(mc, [(14, 27), (25, 25), (29, 29), (22, 33), (13, 31)], "stone", 4, seed=139, scale=4)
    mc.line(13, 31, 22, 33, "stone", 5)
    poly_clustered(mc, [(13, 32), (24, 33), (25, 43), (13, 43)], "stone", 2, seed=149, scale=4)
    mc.line(15, 20, 15, 27, "stone", 0)

    # 3) Moss pads perched on upper-left & right ledges
    mc.blob([(9.5, 13.0, 3.4), (13.0, 11.5, 2.8)], "moss", base=3, s=151, rim=None)
    mc.blob([(35.5, 14.5, 3.1), (38.5, 16.5, 2.5), (7.5, 39.0, 2.8)], "foliage", base=2, s=157, rim=None)

    # 4) Glowing cyan mana crystal seam & chunky 4-5px faceted crystal prisms
    thick_curve(mc, [(20.0, 8.0), (23.5, 16.0), (26.0, 25.0), (29.5, 34.0), (31.0, 41.0)], 4.2, ("teal", 1), ("glass", 1), ("glass", 0))
    thick_curve(mc, [(20.5, 9.0), (23.5, 16.5), (26.2, 25.0), (29.5, 34.0), (30.8, 39.5)], 2.2, ("coolwhite", 5), ("glass", 5), ("teal", 3))

    draw_crystal_prism(mc, tip=(27.0, 3.0), base_pt=(22.5, 13.5), half_w=2.8)
    draw_crystal_prism(mc, tip=(33.0, 7.0), base_pt=(25.5, 15.5), half_w=2.5)
    draw_crystal_prism(mc, tip=(17.0, 10.5), base_pt=(21.5, 17.5), half_w=2.2)
    draw_crystal_prism(mc, tip=(33.0, 19.5), base_pt=(25.5, 25.5), half_w=2.6)
    draw_crystal_prism(mc, tip=(36.0, 30.0), base_pt=(28.5, 36.5), half_w=2.6)
    draw_crystal_prism(mc, tip=(25.5, 32.0), base_pt=(29.5, 40.0), half_w=2.2)

    # 5) Gnarled 3-4px tree roots hugging the granite crown & gripping down into the soil
    thick_curve(mc, [(8.5, 10.5), (14.5, 11.5), (13.0, 20.5), (10.5, 30.5), (8.5, 43.0)], 3.3, ("cedar", 5), ("wood", 3), ("darkwood", 0))
    thick_curve(mc, [(10.8, 31.0), (14.5, 37.5), (16.5, 43.5)], 3.0, ("cedar", 4), ("wood", 2), ("darkwood", 0))
    thick_curve(mc, [(14.5, 11.5), (21.0, 16.5), (24.5, 22.5), (22.0, 31.5), (21.5, 43.5)], 3.2, ("cedar", 4), ("wood", 3), ("darkwood", 0))
    thick_curve(mc, [(33.0, 12.5), (38.0, 20.0), (39.5, 30.5), (38.0, 43.0)], 3.1, ("cedar", 4), ("wood", 2), ("darkwood", 0))
    mc.line(15, 13, 14, 21, "darkwood", 0)
    mc.line(24, 23, 23, 32, "darkwood", 0)

    directional_selout(mc, sun_keep_y=4)
    mc.foot_shadow(5, 44, 38, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "hg-w05-fungi-shelf-bracket": build_fungi_shelf_bracket,
        "hg-w05-fungi-violet-pods": build_fungi_violet_pods,
        "hg-w05-fungi-puffball-trio": build_fungi_puffball_trio,
        "hg-w05-rock-root-crystal": build_rock_root_crystal,
    }
    for slug, fn in builders.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{slug}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
