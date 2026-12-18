#!/usr/bin/env python3
"""SN05 Batch sn05_b08 generator (5 Snow North walkable 3/4 ground decals, decal=True).

Sprites:
  1. sn-w05-flora-reindeer-moss-mat (32x32, 2x2, formClass=C, decal=True)
  2. sn-w05-flora-frost-flower-mat  (32x32, 2x2, formClass=C, decal=True)
  3. sn-w05-flora-pinecone-snow-mat (32x32, 2x2, formClass=C, decal=True)
  4. sn-w05-water-ice-puddle        (32x32, 2x2, formClass=C, decal=True) — blue/teal water animation hooks
  5. sn-w05-flora-slate-snow-steps  (32x32, 2x2, formClass=C, decal=True)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_cluster(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def polish_decal(c: MaterialCanvas, *, protect_mats: set[str] | None = None) -> None:
    """De-confetti, soft ground-decal edge shading (zero heavy outline, zero foot_shadow), and fl <= 0.04."""
    prot = protect_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in prot:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    # Soft bottom-right ground contact lip on non-water/snow decal edges
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in prot or cur[0] in ("white", "coolwhite", "glass", "blue", "teal"):
                continue
            mat, tone = cur
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            up_e = y == 0 or snap[y - 1][x] is None
            if dn_e and not up_e:
                c.P(x, y, mat, min(tone, 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))

    # Break up any flat block so fl <= 0.04
    for step_seed in range(6):
        opaque = sum(1 for y in range(c.h) for x in range(c.w) if c.on(x, y))
        if opaque == 0:
            break
        budget = max(5, int(opaque * 0.034))
        changed = False
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(0, c.h - 1, 2):
            for x in range(0, c.w - 1, 2):
                g0 = snap[y][x]
                if g0 is None:
                    continue
                same = 0
                for yy in range(max(0, y - 2), min(c.h, y + 3)):
                    for xx in range(max(0, x - 2), min(c.w, x + 4)):
                        if snap[yy][xx] == g0:
                            same += 1
                if same > budget:
                    mat, tone = g0
                    n = c.ramp_len(mat)
                    nt = tone - 1 if tone > 1 else min(n - 1, tone + 1)
                    if (x // 2 + y // 2 + step_seed) % 2 == 0:
                        for dy in range(2):
                            for dx in range(2):
                                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] == g0:
                                    c.P(x + dx, y + dy, mat, nt)
                                    changed = True
        if not changed:
            break


def paint_lichen_puff(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    primary: str = "midori",
    secondary: str = "moss",
    seed: int = 1,
) -> None:
    """Paint one scalloped 3/4 reindeer lichen cushion puff with coral-tuft clusters."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            wob = ((h32((cx + dx) // 2, (cy + dy) // 2, seed) % 5) - 2) * 0.09
            if nx * nx + ny * ny + wob > 1.0:
                continue
            px, py = cx + dx, cy + dy
            bx, by = (px + seed) // 2, (py + seed) // 2
            v = h32(bx, by, seed + 17) % 5
            lit = -0.52 * nx - 0.72 * ny + (v - 2) * 0.12
            if ny > 0.58:
                c.P(px, py, secondary, 0 if nx > 0.2 else 1)
            elif lit > 0.45:
                c.P(px, py, "straw" if v == 4 else primary, 4 if v == 4 else 6)
            elif lit > 0.12:
                c.P(px, py, primary if v != 0 else secondary, 5 if v != 0 else 4)
            elif lit > -0.25:
                c.P(px, py, secondary if v % 2 == 0 else primary, 3)
            else:
                c.P(px, py, secondary, 2)


def build_flora_reindeer_moss_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-flora-reindeer-moss-mat (32x32, decal=True): Pale-sage and mint reindeer lichen ground cushion."""
    c = MaterialCanvas(32, 32, ramps)

    # Organic scattered cluster of 5 spongy reindeer-lichen cushions across all 4 16x16 cells (~50% transparent)
    paint_lichen_puff(c, 9, 9, 6, 4, primary="midori", secondary="moss", seed=11)
    paint_lichen_puff(c, 22, 8, 5, 4, primary="moss", secondary="midori", seed=23)
    paint_lichen_puff(c, 15, 15, 7, 5, primary="midori", secondary="moss", seed=37)
    paint_lichen_puff(c, 8, 23, 5, 4, primary="moss", secondary="midori", seed=49)
    paint_lichen_puff(c, 22, 22, 6, 4, primary="midori", secondary="moss", seed=61)

    # Tiny frosted snow crumbs nestled in lichen hollows (>=2x2 clusters)
    for sx, sy, sw in ((6, 6, 3), (13, 12, 3), (20, 19, 3)):
        c.R(sx, sy, sw, 2, "coolwhite", 5)
        c.R(sx, sy, 2, 1, "white", 6)

    polish_decal(c)
    return c


def paint_snowdrop_clump(c: MaterialCanvas, cx: int, cy: int, *, seed: int = 1) -> None:
    """Paint a low 3/4 boreal frost-flower / snowdrop rosette with crisp white-and-cyan blossoms."""
    # radiating frosted winter leaves
    stamp_cluster(c, cx - 4, cy - 1, 9, 5, "foliage", 2)
    c.R(cx - 4, cy - 1, 4, 2, "moss", 3)
    c.R(cx + 1, cy, 4, 2, "foliage", 3)
    c.R(cx - 2, cy + 2, 5, 2, "foliage", 1)
    # Small snow cushion at rosette base
    c.R(cx - 3, cy + 1, 3, 2, "coolwhite", 4)
    # 2 nodding white-and-cyan snowdrop bells (>=2x2 crisp blossoms)
    c.R(cx - 2, cy - 3, 3, 2, "white", 6)
    c.R(cx - 1, cy - 1, 2, 2, "teal", 5)
    c.R(cx + 2, cy - 2, 2, 2, "coolwhite", 5)
    c.R(cx + 2, cy, 2, 2, "glass", 5)


def build_flora_frost_flower_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-flora-frost-flower-mat (32x32, decal=True): Tiny crisp white-and-cyan snowdrop blossoms."""
    c = MaterialCanvas(32, 32, ramps)

    # Asymmetric organic scatter across all 4 cells (sweeping main drift + unequal satellite tufts, zero X-grid!)
    stamp_cluster(c, 6, 9, 13, 8, "moss", 2)
    stamp_cluster(c, 12, 14, 12, 7, "foliage", 2)
    paint_snowdrop_clump(c, 10, 11, seed=13)
    paint_snowdrop_clump(c, 17, 16, seed=24)
    paint_snowdrop_clump(c, 24, 8, seed=35)
    paint_snowdrop_clump(c, 8, 24, seed=46)
    paint_snowdrop_clump(c, 23, 24, seed=57)

    # Extra crisp white-and-cyan blossoms inside the main diagonal cluster
    c.R(13, 11, 3, 2, "white", 6)
    c.R(14, 13, 2, 2, "teal", 5)
    c.R(19, 20, 3, 2, "coolwhite", 5)

    polish_decal(c, protect_mats={"white", "teal", "glass"})
    return c


def paint_pinecone(c: MaterialCanvas, x: int, y: int, *, horiz: bool = False) -> None:
    """Paint a chunky 3/4 scaled brown spruce/pinecone with sunlit woody scales & snow dust."""
    w, h = (6, 4) if horiz else (5, 5)
    stamp_cluster(c, x, y, w, h, "darkwood", 1)
    c.R(x + 1, y + 1, w - 2, h - 2, "wood", 3)
    c.R(x + 1, y, 2, 2, "cha", 5)
    c.R(x + 2, y + 1, 2, 2, "floorwood", 4)
    c.R(x, y, 2, 2, "coolwhite", 5)


def build_flora_pinecone_snow_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-flora-pinecone-snow-mat (32x32, decal=True): Fallen brown pinecones and pine needles dusted with snow."""
    c = MaterialCanvas(32, 32, ramps)

    # Organic curved scatter of fallen pine needle beds & twigs (asymmetric natural drift, ~60% transparent)
    sprays = [
        (4, 8, 12, 7, "foliage", 2),
        (12, 12, 13, 7, "midori", 2),
        (20, 5, 9, 5, "foliage", 1),
        (6, 21, 10, 6, "foliage", 2),
        (19, 21, 10, 6, "midori", 1),
    ]
    for sx, sy, sw, sh, smat, st in sprays:
        stamp_cluster(c, sx, sy, sw, sh, smat, st)
        c.R(sx + 1, sy + 1, max(2, sw // 2), 2, smat, st + 1)

    # Fallen cedar branchlet & asymmetrically clustered pinecones
    c.R(9, 14, 12, 2, "wood", 3)
    c.R(10, 14, 6, 1, "cedar", 4)
    paint_pinecone(c, 6, 9, horiz=True)
    paint_pinecone(c, 15, 13, horiz=False)
    paint_pinecone(c, 22, 6, horiz=True)
    paint_pinecone(c, 9, 22, horiz=True)
    paint_pinecone(c, 21, 22, horiz=False)

    # Soft snow dust cushions resting along needle beds
    for nx, ny, nw in ((5, 8, 5), (14, 11, 5), (21, 5, 3), (20, 21, 4), (7, 21, 4)):
        c.R(nx, ny, nw, 2, "coolwhite", 4)
        c.R(nx, ny, 2, 1, "white", 6)

    polish_decal(c, protect_mats={"cha", "white"})
    return c


def paint_ice_pool_lobe(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float, *, seed: int = 1) -> None:
    """Paint an organic meltwater puddle lobe with crisp white rime-ice rim and blue/teal water."""
    for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            nx = (x + 0.5 - cx) / rx
            ny = (y + 0.5 - cy) / ry
            wob = ((h32(x // 2, y // 2, seed) % 5) - 2) * 0.08
            d = math.sqrt(max(0.0, nx * nx + ny * ny + wob))
            if d > 1.0:
                continue
            bx, by = (x + seed) // 3, (y + seed) // 2
            v = h32(bx, by, seed + 29) % 4
            if d > 0.78:
                # White & frosted rime-ice rim (sunlit top-left brighter)
                sun = (nx + ny < 0.1)
                c.P(x, y, "white" if (sun and v != 0) else "coolwhite", 6 if sun else (4 if v < 2 else 3))
            elif d > 0.63:
                # Translucent submerged ice shelf
                c.P(x, y, "glass" if v % 2 == 0 else "teal", 5 if ny < 0 else 4)
            else:
                # Shallow rippling blue & teal meltwater interior (animation hooks!)
                if v == 0:
                    c.P(x, y, "teal", 4)
                elif v == 1:
                    c.P(x, y, "blue", 4)
                elif v == 2:
                    c.P(x, y, "blue", 3)
                else:
                    c.P(x, y, "blue", 2 if d < 0.35 else 3)


def build_water_ice_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-water-ice-puddle (32x32, decal=True): Walkable 3/4 shallow blue meltwater puddle rimmed with white ice."""
    c = MaterialCanvas(32, 32, ramps)

    # Kidney-shaped main meltwater puddle + smaller satellite melt pocket across all 4 cells (~47% transparent)
    paint_ice_pool_lobe(c, 13.0, 12.5, 9.5, 7.2, seed=17)
    paint_ice_pool_lobe(c, 20.0, 18.5, 8.8, 6.8, seed=31)
    paint_ice_pool_lobe(c, 8.5, 24.0, 5.2, 3.8, seed=47)

    # Re-carve continuous interior water channel where the two main puddle lobes overlap!
    for y in range(11, 21):
        for x in range(11, 23):
            nx, ny = (x - 16.5) / 6.2, (y - 15.5) / 5.0
            if nx * nx + ny * ny <= 1.0:
                bx, by = x // 3, y // 2
                v = h32(bx, by, 73) % 4
                c.P(x, y, "teal" if v == 0 else "blue", 4 if v in (0, 1) else (3 if v == 2 else 1))

    # Crisp specular sky reflection bars & submerged dark pebble shadow for dL >= 42
    c.R(11, 11, 4, 2, "coolwhite", 5)
    c.R(17, 17, 4, 2, "teal", 5)
    c.R(14, 15, 3, 2, "blue", 0)

    polish_decal(c, protect_mats={"blue", "teal", "white"})
    return c


def paint_flat_slate(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint one walkable flat 3/4 polygonal grey stepping stone edged with snow."""
    # Flat 3/4 slate top face + 1px dark front-bottom slab edge
    for dy in range(h):
        inset = 2 if (dy in (0, h - 1) and w >= 9) else (1 if dy in (0, h - 1) else 0)
        rw = max(3, w - inset * 2)
        for dx in range(rw):
            px, py = x + inset + dx, y + dy
            if dy == h - 1:
                c.P(px, py, "kuro", 1 if dx > rw // 2 else 2)
            else:
                m_use = "stone" if (h32((px + seed) // 3, py // 2, seed) % 3 != 0) else "ibushi"
                _, ct = tex_cluster(px, py, m_use, 4 if dx < rw * 0.6 else 3, s=seed + 19, scale=2, amt=0.35)
                c.P(px, py, m_use, max(2, ct))

    # Crisp snow edging banked along windward upper-left rim of the flat stepping stone
    sw = max(3, (w * 3) // 5)
    c.R(x + 1, y, sw, 2, "coolwhite", 4)
    c.R(x + 1, y, max(2, sw - 1), 1, "white", 6)
    c.R(x, y + 1, 2, max(2, h // 2), "coolwhite", 5)


def build_flora_slate_snow_steps(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-flora-slate-snow-steps (32x32, decal=True): Walkable 3/4 flat grey stepping stones edged with snow."""
    c = MaterialCanvas(32, 32, ramps)

    # 4 staggered flat grey slate stepping stones + 1 small trail stone curving across all 4 cells (~50% transparent)
    paint_flat_slate(c, 3, 4, 11, 7, seed=13)
    paint_flat_slate(c, 17, 6, 11, 7, seed=29)
    paint_flat_slate(c, 8, 14, 12, 7, seed=43)
    paint_flat_slate(c, 17, 22, 12, 7, seed=59)
    paint_flat_slate(c, 4, 22, 9, 6, seed=71)

    # Small taiga moss tufts tucked beside two stepping stones
    c.R(14, 10, 3, 2, "moss", 3)
    c.R(14, 21, 3, 2, "moss", 4)

    polish_decal(c, protect_mats={"white"})
    return c


TARGETS = (
    ("sn-w05-flora-reindeer-moss-mat", build_flora_reindeer_moss_mat),
    ("sn-w05-flora-frost-flower-mat", build_flora_frost_flower_mat),
    ("sn-w05-flora-pinecone-snow-mat", build_flora_pinecone_snow_mat),
    ("sn-w05-water-ice-puddle", build_water_ice_puddle),
    ("sn-w05-flora-slate-snow-steps", build_flora_slate_snow_steps),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in TARGETS:
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        opaque = sum(1 for y in range(canvas.h) for x in range(canvas.w) if canvas.on(x, y))
        trans_pct = 100.0 * (1.0 - opaque / (canvas.w * canvas.h))
        print(f"Generated {out_path} ({canvas.w}x{canvas.h}, transparent={trans_pct:.1f}%)")


if __name__ == "__main__":
    main()
