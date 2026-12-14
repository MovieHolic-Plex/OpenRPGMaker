#!/usr/bin/env python3
"""oz05_b14 generator — occult_zombie cursed ritual forest micro-batch (4 sprites).

Generates ONLY:
  - oz-w05-reeds-mist-sedge.png    (32x32, formClass=A, decal=False)
  - oz-w05-bush-paper-mulberry.png (32x32, formClass=A, decal=False)
  - oz-w05-flora-dead-leaves.png   (32x16, formClass=C, decal=True)
  - oz-w05-sprout-fern-fiddle.png  (16x16, formClass=C, decal=True)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = Path(f"{REPO_ROOT}/harness/object-gen-v2/palettes/occult-zombie.json")
OUT_DIR = Path(
    f"{REPO_ROOT}/tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest/oz05_b14/pieces"
)


def paint_tube_curve(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str,
    lit_tones: tuple[int, int, int],
    shd_mat: str,
    shd_tones: tuple[int, int],
) -> None:
    """Sculpt a chunky (>=2-4px) curved 3D blade, stem, or twig with 45-deg top-left lighting."""
    dense: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(3, int(math.hypot(x1 - x0, y1 - y0) * 3))
        for k in range(steps + 1):
            t = k / steps
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

    pixels: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, r in dense:
        ri = int(math.ceil(r)) + 1
        for py in range(int(cy) - ri, int(cy) + ri + 1):
            for px in range(int(cx) - ri, int(cx) + ri + 1):
                dx = (px + 0.5 - cx) / max(r, 0.85)
                dy = (py + 0.5 - cy) / max(r, 0.85)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pixels.get((px, py))
                    if prev is None or d < prev[2]:
                        pixels[(px, py)] = (dx, dy, d)

    for (px, py), (dx, dy, _d) in pixels.items():
        lit = -dx * 0.66 - dy * 0.75
        on_edge = any((px + ox, py + oy) not in pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_edge and (dx + dy > 0.38):
            c.P(px, py, shd_mat, shd_tones[0] if dx + dy > 0.75 else shd_tones[1])
        elif lit > 0.28:
            c.P(px, py, lit_mat, lit_tones[2])
        elif lit > -0.10:
            c.P(px, py, lit_mat, lit_tones[1])
        elif lit > -0.44:
            c.P(px, py, lit_mat, lit_tones[0])
        else:
            c.P(px, py, shd_mat, shd_tones[1])


def paint_mud_stone(
    c: MaterialCanvas, cx: int, cy: int, rx: float, ry: float, *, moss_cap: bool = True, seed: int = 7
) -> None:
    """Sculpt a 3/4 marsh boulder with a clear 40% sunlit top plane, moss patch, and shaded front."""
    for py in range(int(cy - ry - 1), int(cy + ry + 2)):
        for px in range(int(cx - rx - 1), int(cx + rx + 2)):
            sc = ((h32(px // 2, py // 2, seed) % 3) - 1) * 0.06
            dx = (px + 0.5 - cx) / max(1.0, rx * (1.0 + sc))
            dy = (py + 0.5 - cy) / max(1.0, ry * (1.0 + sc))
            if dx * dx + dy * dy > 1.0:
                continue
            if dy < -0.12:
                mat, t = tex_cluster(px, py, "stone", 5 if dx < 0.15 else 4, s=seed + 3, scale=2, amt=0.28)
                if moss_cap and dx < 0.28 and dy < 0.0:
                    c.P(px, py, "moss", 4 if dx < -0.15 else 3)
                else:
                    c.P(px, py, mat, t)
            elif dy < 0.16:
                c.P(px, py, "stone", 4 if dx < 0.10 else 2)
            else:
                c.P(px, py, "stone" if dy < 0.62 else "soil", 1 if dx < 0.15 else 0)


def build_reeds_mist_sedge(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-reeds-mist-sedge (32x32, formClass=A, decal=False): drooping marsh reeds & mud stones."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp marsh mud bed (y=22..27, no rim halo)
    c.blob([(10, 25, 5.0), (16, 25, 5.6), (22, 25, 4.8)], "soil", base=2, s=17, rim=None)
    c.R(7, 23, 6, 2, "moss", 2)
    c.R(19, 23, 6, 2, "foliage", 1)

    # 2. Deep background dark-teal marsh reed blades (chunky 2-3px wide arches)
    for pts in (
        [(13, 23, 1.4), (11, 15, 1.3), (7, 10, 1.2), (3, 12, 1.0)],
        [(16, 22, 1.5), (16, 13, 1.4), (14, 6, 1.2), (11, 4, 1.0)],
        [(19, 23, 1.5), (21, 15, 1.4), (25, 9, 1.2), (28, 12, 1.0)],
        [(14, 23, 1.3), (18, 16, 1.3), (21, 8, 1.1), (24, 6, 1.0)],
    ):
        paint_tube_curve(c, pts, lit_mat="teal", lit_tones=(1, 2, 3), shd_mat="foliage", shd_tones=(0, 1))

    # 3. Mid & front drooping pale-straw & mist-teal sedge blades (2-3px thick)
    for pts, lmat, ltones, smat, stones in (
        ([(12, 24, 1.5), (9, 18, 1.4), (5, 15, 1.3), (2, 18, 1.0)], "moss", (2, 3, 4), "foliage", (0, 1)),
        ([(15, 23, 1.5), (13, 14, 1.4), (9, 7, 1.3), (5, 8, 1.1)], "straw", (2, 4, 5), "soil", (1, 2)),
        ([(17, 23, 1.5), (19, 13, 1.4), (23, 6, 1.3), (27, 8, 1.1)], "yellow", (2, 3, 4), "soil", (1, 2)),
        ([(20, 24, 1.5), (23, 18, 1.4), (27, 16, 1.3), (29, 19, 1.0)], "teal", (2, 3, 4), "foliage", (0, 1)),
        ([(15, 24, 1.4), (12, 19, 1.3), (8, 18, 1.2), (6, 21, 1.0)], "straw", (2, 3, 4), "soil", (1, 2)),
    ):
        paint_tube_curve(c, pts, lit_mat=lmat, lit_tones=ltones, shd_mat=smat, shd_tones=stones)

    # 4. Drooping sedge seed plumes (chunky 3-4px clusters at reed tips, open sunlit top)
    for px, py, pmat in ((4, 7, "straw"), (10, 3, "yellow"), (25, 7, "straw")):
        c.R(px, py, 4, 2, pmat, 5 if pmat == "straw" else 4)
        c.R(px + 1, py + 1, 3, 2, pmat, 3)
        c.R(px + 1, py + 2, 2, 1, "soil", 2)

    # 5. Foreground 3/4 dark mud stones & wet moss anchoring the reed culms
    paint_mud_stone(c, 10, 25, 4.6, 3.2, moss_cap=True, seed=21)
    paint_mud_stone(c, 21, 25, 4.4, 3.1, moss_cap=True, seed=37)
    paint_mud_stone(c, 16, 26, 3.8, 2.7, moss_cap=False, seed=53)
    c.R(12, 21, 3, 2, "foliage", 0)
    c.R(17, 21, 3, 2, "foliage", 0)
    paint_tube_curve(
        c, [(15, 25, 1.2), (16, 20, 1.2), (19, 18, 1.0)],
        lit_mat="moss", lit_tones=(2, 3, 4), shd_mat="foliage", shd_tones=(0, 1),
    )

    # 6. Grounded 2px opaque contact shadow under stones
    c.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    return c


def build_bush_paper_mulberry(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-bush-paper-mulberry (32x32, formClass=A, decal=False): 3/4 shrub w/ pale bark twigs."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Pale paper-mulberry bark root collar, basal trunks, and outer branch tips (drawn BEHIND canopy!)
    for pts in (
        [(14, 27, 1.8), (12, 22, 1.5), (7, 15, 1.2), (3, 12, 1.0)],
        [(18, 27, 1.8), (20, 22, 1.5), (25, 14, 1.2), (28, 11, 1.0)],
        [(16, 27, 1.7), (16, 18, 1.4), (19, 9, 1.1), (22, 5, 0.95)],
    ):
        paint_tube_curve(c, pts, lit_mat="cedar", lit_tones=(4, 5, 6), shd_mat="wood", shd_tones=(1, 2))

    # 2. Deep under-canopy shadow core for 3D depth between foliage lobes
    c.blob([(10, 18, 5.2), (16, 17, 6.4), (22, 19, 5.2), (15, 21, 5.0)], "foliage", base=1, s=29, rim=0)

    # 3. Sculpt 7 distinct overlapping 3D clay foliage lobes (muted midori + moss, 45-deg top-left lit)
    lobes: list[tuple[list[tuple[float, float, float]], float, int]] = [
        ([(21, 13, 4.6), (24, 15, 3.8)], -0.04, 11),
        ([(9, 13, 4.8), (6, 15, 3.8)], 0.16, 17),
        ([(22, 20, 4.8), (25, 21, 3.8)], -0.26, 23),
        ([(9, 19, 4.6), (6, 20, 3.6)], 0.04, 31),
        ([(16, 20, 4.6), (19, 21, 3.9)], -0.14, 41),
        ([(18, 14, 4.8), (21, 16, 3.8)], 0.10, 47),
        ([(13, 9, 5.2), (16, 10, 4.6), (10, 11, 4.2)], 0.30, 59),
    ]

    canvas_pts: dict[tuple[int, int], tuple[int, float, float, float, float, float]] = {}
    for idx, (blobs, bias, seed) in enumerate(lobes):
        cx_m = sum(b[0] for b in blobs) / len(blobs)
        cy_m = sum(b[1] for b in blobs) / len(blobs)
        sx = max(4.0, (max(b[0] + b[2] for b in blobs) - min(b[0] - b[2] for b in blobs)) * 0.5)
        sy = max(3.5, (max(b[1] + b[2] for b in blobs) - min(b[1] - b[2] for b in blobs)) * 0.5)
        lobe_pts: dict[tuple[int, int], tuple[float, float, float]] = {}
        for bx, by, br in blobs:
            ri = int(math.ceil(br)) + 1
            for py in range(int(by) - ri, int(by) + ri + 1):
                for px in range(int(bx) - ri, int(bx) + ri + 1):
                    sc = ((h32(px // 2, py // 2, seed + 5) % 5) - 2) * 0.06
                    er = max(1.5, br * (1.0 + sc))
                    dx, dy = (px + 0.5 - bx) / er, (py + 0.5 - by) / er
                    d = dx * dx + dy * dy
                    if d <= 1.0 and (px, py) not in lobe_pts:
                        lobe_pts[(px, py)] = (dx, dy, d)
        for (px, py), (ldx, ldy, _ld) in lobe_pts.items():
            canvas_pts[(px, py)] = (idx, (px + 0.5 - cx_m) / sx, (py + 0.5 - cy_m) / sy, ldx, ldy, bias)

    for (px, py), (idx, gx, gy, ldx, ldy, bias) in canvas_pts.items():
        seed = lobes[idx][2]
        glob_x, glob_y = (px - 15.0) / 12.0, (py - 15.0) / 10.0
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, (gx * gx + gy * gy) * 0.72)))
        v = (
            (-glob_x * 0.45 - glob_y * 0.60) * 0.46
            + (-gx * 0.50 - gy * 0.70) * 0.44
            + nz * 0.24
            + (-ldx * 0.28 - ldy * 0.48) * 0.14
            + ((h32(px // 3, py // 2, seed) % 5) - 2) * 0.10
            + bias
        )
        mat, tone = (
            ("midori", 6) if v > 0.72 else
            ("midori", 5) if v > 0.40 else
            ("moss", 4) if v > 0.10 else
            ("moss", 3) if v > -0.18 else
            ("midori", 2) if v > -0.45 else
            ("midori", 1) if v > -0.70 else
            ("foliage", 0)
        )
        c.P(px, py, mat, tone)

    # Broken inter-lobe overhang crevices + selective outer rim (open sunlit top-left crown!)
    for (px, py), (idx, _gx, _gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up = canvas_pts.get((px, py - 1))
        if up is not None and up[0] > idx:
            if px < 11 and (h32(px // 2, py // 2, 73) % 3 == 0):
                c.shift(px, py, -1)
            else:
                c.P(px, py, "midori" if px < 14 else "foliage", 1 if px < 19 else 0)

    for (px, py) in canvas_pts:
        up_o, dn_o = (px, py - 1) not in canvas_pts, (px, py + 1) not in canvas_pts
        lf_o, rt_o = (px - 1, py) not in canvas_pts, (px + 1, py) not in canvas_pts
        if not (up_o or dn_o or lf_o or rt_o):
            continue
        gx, gy = (px - 15.0) / 12.0, (py - 15.0) / 10.0
        if dn_o and gy > 0.15:
            c.P(px, py, "foliage", 0 if gx > -0.25 else 1)
        elif rt_o and gy > 0.0:
            c.P(px, py, "midori", 1)
        elif (up_o or lf_o) and (gx + gy < 0.35):
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, "midori", max(4, cur[1]))

    # 4. Crisp basal pale-bark twig fork & one small inter-lobe twig peek in lower-left notch
    paint_tube_curve(c, [(13, 27, 1.3), (12, 23, 1.15)], lit_mat="cedar", lit_tones=(4, 5, 6), shd_mat="wood", shd_tones=(1, 2))
    paint_tube_curve(c, [(18, 27, 1.3), (19, 24, 1.15)], lit_mat="cedar", lit_tones=(3, 5, 6), shd_mat="wood", shd_tones=(1, 2))
    c.R(12, 16, 2, 2, "cedar", 5)
    c.P(14, 17, "wood", 2)

    # 5. Grounded 2px contact shadow under basal stems & low foliage overhang
    c.foot_shadow(7, 27, 18, h=2, mat="ink", t=0)
    return c


def paint_leaf_packet(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, *, lit_t: int, mid_t: int, shd_mat: str, shd_t: int
) -> None:
    """Paint a chunky (4-6px) foreshortened 3/4 fallen broadleaf cluster with lit top & damp underside."""
    c.R(x + 1, y, max(2, w - 2), max(1, h - 1), mat, lit_t)
    c.R(x, y + 1, w, max(1, h - 2), mat, mid_t)
    c.R(x + 1, y, max(2, w // 2), 1, mat, lit_t)
    c.R(x + 1, y + h - 1, max(2, w - 1), 1, shd_mat, shd_t)


def build_flora_dead_leaves(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-flora-dead-leaves (32x16, formClass=C, decal=True): walkable damp crimson-brown leaves & moss."""
    c = MaterialCanvas(32, 16, ramps)

    # 1. Irregular multi-lobed damp humus & dark moss bed (rim=None so top edge has zero dark halo!)
    c.blob(
        [(7, 9, 4.0), (13, 8, 4.4), (19, 9, 4.6), (25, 8, 3.8), (11, 11, 3.5), (22, 11, 3.4)],
        "soil",
        base=2,
        s=19,
        rim=None,
    )
    for clumps in ([(6, 8, 3.3), (9, 7, 2.9)], [(20, 7, 3.5), (24, 8, 3.1)], [(14, 11, 3.0), (17, 11, 2.7)]):
        c.blob(clumps, "moss", base=2, s=43, rim=None)
    c.R(5, 6, 4, 2, "moss", 3)
    c.R(19, 5, 4, 2, "moss", 3)
    c.R(8, 9, 3, 2, "foliage", 1)
    c.R(22, 9, 4, 2, "foliage", 1)

    # 2. Overlapping drifts of wet brown-crimson & russet fallen broadleaves (chunky 4-6px packets)
    for lx, ly, lw, lh, mat, lt, mt, smat, st in (
        (3, 8, 5, 3, "cha", 4, 3, "soil", 0),
        (10, 4, 6, 3, "cha", 5, 3, "wood", 1),
        (16, 8, 6, 3, "wood", 4, 3, "darkwood", 1),
        (24, 6, 5, 3, "cha", 4, 2, "soil", 0),
        (7, 6, 5, 3, "maple", 4, 3, "maple", 0),
        (14, 5, 5, 3, "brick", 4, 3, "brick", 1),
        (20, 9, 6, 3, "maple", 4, 2, "maple", 0),
        (9, 10, 5, 3, "brick", 3, 2, "soil", 0),
        (12, 6, 5, 3, "maple", 5, 3, "maple", 1),
    ):
        paint_leaf_packet(c, lx, ly, lw, lh, mat, lit_t=lt, mid_t=mt, shd_mat=smat, shd_t=st)

    # 3. Damp fallen pale-bark twig (2px thick) nestled diagonally across the leaf drift
    paint_tube_curve(
        c, [(15, 10, 1.05), (19, 8, 1.05), (23, 7, 0.95)],
        lit_mat="cedar", lit_tones=(3, 4, 5), shd_mat="darkwood", shd_tones=(1, 2),
    )
    return c


def paint_fiddlehead_scroll(
    c: MaterialCanvas,
    stem_pts: list[tuple[float, float, float]],
    coil_cx: int,
    coil_cy: int,
    coil_r: int,
    *,
    curl_dir: int = 1,
    bright: bool = True,
) -> None:
    """Sculpt a chunky 2-3px fern stem topped with a coiled 3D fiddlehead crozier head."""
    paint_tube_curve(
        c, stem_pts, lit_mat="midori", lit_tones=(3, 4, 5 if bright else 4), shd_mat="foliage", shd_tones=(1, 2)
    )
    for dy in range(-coil_r, coil_r + 1):
        for dx in range(-coil_r, coil_r + 1):
            if dx * dx + dy * dy <= coil_r * coil_r + 1:
                px, py = coil_cx + dx, coil_cy + dy
                if dx + dy <= -1:
                    c.P(px, py, "midori", 6 if (bright and dx <= 0 and dy <= -1) else 5)
                elif dx + dy <= 0:
                    c.P(px, py, "green" if bright else "midori", 4)
                elif dy >= coil_r - 1 and dx >= 0:
                    c.P(px, py, "foliage", 1)
                else:
                    c.P(px, py, "midori", 3)
    c.P(coil_cx + (0 if curl_dir > 0 else -1), coil_cy, "foliage", 1)
    c.P(coil_cx + (1 if curl_dir > 0 else 0), coil_cy + 1, "foliage", 0)
    c.P(coil_cx - 1, coil_cy - 1, "midori", 6 if bright else 5)


def build_sprout_fern_fiddle(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-sprout-fern-fiddle (16x16, formClass=C, decal=True): walkable 3/4 curled green fern shoots."""
    c = MaterialCanvas(16, 16, ramps)

    # 1. Compact damp moss & basal frond rosette (y=10..14, walkable decal -> NO foot_shadow)
    c.blob([(6, 12, 2.8), (10, 12, 2.7)], "moss", base=2, s=61, rim=None)
    c.R(2, 11, 4, 2, "midori", 3)
    c.R(3, 13, 4, 2, "foliage", 1)
    c.R(10, 12, 4, 2, "midori", 2)
    c.R(9, 13, 4, 2, "foliage", 1)

    # 2. Right mid-height curled fiddlehead shoot + tall hero central-left coiled crozier
    paint_fiddlehead_scroll(
        c, [(9, 12, 1.15), (11, 9, 1.15), (12, 6, 1.05)], coil_cx=11, coil_cy=5, coil_r=2, curl_dir=-1, bright=False
    )
    paint_fiddlehead_scroll(
        c, [(7, 12, 1.25), (6, 8, 1.20), (6, 4, 1.10)], coil_cx=6, coil_cy=3, coil_r=2, curl_dir=1, bright=True
    )

    # 3. Young compact foreground sprout nestled in front-left base for 3/4 depth overlap
    c.R(3, 8, 3, 3, "midori", 5)
    c.R(3, 10, 3, 2, "moss", 3)
    c.P(4, 9, "foliage", 1)
    c.P(5, 10, "foliage", 0)
    c.R(6, 12, 4, 2, "foliage", 0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "oz-w05-reeds-mist-sedge.png": build_reeds_mist_sedge,
        "oz-w05-bush-paper-mulberry.png": build_bush_paper_mulberry,
        "oz-w05-flora-dead-leaves.png": build_flora_dead_leaves,
        "oz-w05-sprout-fern-fiddle.png": build_sprout_fern_fiddle,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
