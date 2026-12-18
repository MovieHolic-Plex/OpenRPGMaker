#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b64 (4 sprites).

Craft mode: 1-shot OPRN v5 + Derek Yu v3.1 (jagged stepped 2-5px tuft shelves,
true 3/4 top planes, Y-depth staggering, material-tinted sel-out, zero #000000).
"""
from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b64/pieces"


def paint_spans(c: MaterialCanvas, y0: int, rows: list[tuple[int, int, str, int]]) -> None:
    for dy, (x0, x1, mat, tone) in enumerate(rows):
        if x1 >= x0:
            c.HL(x0, y0 + dy, x1 - x0 + 1, mat, tone)


def paint_moss_tufts(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    shelves: list[tuple[int, int, int]],
    *,
    mat: str = "oak_foliage",
) -> None:
    """Paint jagged stepped 2-5px moss/foliage tuft shelves (dy, lx, rx) with open sunlit tops."""
    n = c.ramp_len(mat)
    max_dy = max(dy for dy, _, _ in shelves)
    for dy, lx, rx in shelves:
        y = y0 + dy
        w = max(1, rx - lx + 1)
        for x in range(x0 + lx, x0 + rx + 1):
            fx = (x - (x0 + lx)) / max(1.0, float(w - 1))
            if dy == 0 and fx < 0.76:
                t = n - 1
            elif dy == max_dy and fx > 0.35:
                t = 1
            elif fx < 0.36 and dy <= max_dy // 2:
                t = n - 1 if (x + y) % 3 else n - 2
            elif fx > 0.78:
                t = max(1, n - 4)
            else:
                _, ct = tex_cluster(x, y, mat, n - 3, s=23 + y0, scale=2, amt=0.35)
                t = max(2, min(n - 1, ct))
            c.P(x, y, mat, t)


def draw_rock_34(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "slate_stone",
    moss: str | None = "oak_foliage",
    wet: bool = False,
    crack: bool = False,
    seed: int = 11,
) -> None:
    """Sculpt a natural rounded-polygonal 3/4 boulder (angled top plane + broader front mass)."""
    total_h = top_h + front_h
    n = c.ramp_len(mat)
    for dy in range(total_h):
        y = y0 + dy
        # Organic boulder contour: tapered crown, full mid-body shoulder, nipped bottom corners
        if dy == 0:
            inl, inr = max(2, w // 4), max(2, w // 4)
        elif dy == 1:
            inl, inr = max(1, w // 7), max(1, w // 6)
        elif dy == total_h - 1:
            inl, inr = max(1, w // 6), max(2, w // 5)
        elif dy == total_h - 2 and total_h >= 6:
            inl, inr = 1, 1
        else:
            inl, inr = 0, (1 if (dy < top_h // 2 and w >= 10) else 0)
        lx, rx = x0 + inl, x0 + w - 1 - inr
        if rx < lx:
            continue
        for x in range(lx, rx + 1):
            fx = (x - x0) / max(1.0, float(w - 1))
            # Curved 3/4 facet ridge dips slightly forward near center-left
            ridge_y = top_h - 1 + (1 if 0.22 <= fx <= 0.64 else 0)
            if dy < ridge_y:
                _, ct = tex_cluster(x, y, mat, n - 2, s=seed, scale=3, amt=0.32)
                if fx < 0.42 and dy <= top_h // 2 + 1:
                    t = n - 1
                elif fx > 0.78:
                    t = n - 3
                else:
                    t = max(3, min(n - 1, ct))
            elif dy == ridge_y:
                t = (n - 1 if fx < 0.34 else n - 2) if fx < 0.72 else n - 3
            else:
                wy = dy - ridge_y
                _, wt = tex_cluster(x, y, mat, 2, s=seed + 29, scale=2, amt=0.34)
                if fx < 0.25:
                    t = 3 if wy <= front_h // 2 else 2
                elif fx < 0.66:
                    t = max(1, min(3, wt)) if wy < front_h else 1
                else:
                    t = 1 if wy <= front_h // 2 else 0
                if dy == total_h - 1 and (wet or fx >= 0.36):
                    t = 0
                if crack and x == x0 + w // 2 + (wy // 2):
                    t = max(0, t - 1)
            c.P(x, y, mat, t)

    if moss is not None and w >= 6 and top_h >= 3:
        mw = max(4, (w * 2) // 3)
        shelves = [(0, 2, min(w - 3, mw)), (1, 1, min(w - 2, mw + 1))]
        if top_h >= 4:
            shelves.append((2, 1, min(w - 3, mw - 1)))
        if top_h >= 6:
            shelves.append((3, 3, min(w - 4, mw - 2)))
        paint_moss_tufts(c, x0, y0, shelves, mat=moss)


def draw_fern_frond(c: MaterialCanvas, pts: list[tuple[int, int, int]]) -> None:
    """Paint a serrated 2-3px arching fern frond along (x, y, width) steps."""
    total = max(1, len(pts) - 1)
    for idx, (x, y, w) in enumerate(pts):
        prog = idx / float(total)
        ew = w + (1 if (idx % 2 == 1 and 0 < idx < total) else 0)
        for dx in range(ew):
            if dx == 0:
                c.P(x + dx, y, "lush_green", 6 if prog < 0.65 else 5)
            elif dx < ew - 1:
                c.P(x + dx, y, "lush_green", 5 if prog < 0.55 else 4)
            else:
                c.P(x + dx, y, "oak_foliage", 2 if prog < 0.5 else 1)


def draw_fern_cluster(c: MaterialCanvas, x: int, y: int, *, side: str = "left") -> None:
    c.R(x + 2, y + 4, 3, 2, "oak_foliage", 1)
    if side == "left":
        draw_fern_frond(c, [(x + 4, y + 3, 2), (x + 2, y + 2, 3), (x, y + 1, 3), (x - 2, y + 1, 2)])
        draw_fern_frond(c, [(x + 4, y + 4, 3), (x + 1, y + 4, 3), (x - 1, y + 5, 3), (x - 3, y + 6, 2)])
        draw_fern_frond(c, [(x + 4, y + 5, 2), (x + 2, y + 7, 3), (x + 1, y + 9, 2)])
        draw_fern_frond(c, [(x + 4, y + 2, 2), (x + 3, y, 3), (x + 2, y - 1, 2)])
    else:
        draw_fern_frond(c, [(x + 1, y + 3, 2), (x + 3, y + 2, 3), (x + 5, y + 1, 3), (x + 8, y + 1, 2)])
        draw_fern_frond(c, [(x + 1, y + 4, 3), (x + 4, y + 4, 3), (x + 6, y + 5, 3), (x + 9, y + 6, 2)])
        draw_fern_frond(c, [(x + 1, y + 5, 2), (x + 3, y + 7, 3), (x + 4, y + 9, 2)])
        draw_fern_frond(c, [(x + 1, y + 2, 2), (x + 2, y, 3), (x + 3, y - 1, 2)])


def draw_petal_raft(c: MaterialCanvas, x: int, y: int, *, w: int = 3) -> None:
    """Flat 2:1 foreshortened floating cherry petal cluster with thin water meniscus."""
    c.HL(x, y, w, "cherry_pink", 5)
    c.P(x + w - 1, y, "cherry_pink", 4)
    c.HL(x + 1, y + 1, w, "cherry_pink", 4)
    c.P(x + w, y + 1, "cherry_pink", 3)
    c.HL(x + 1, y + 2, w, "spring_water", 3)


def draw_iris_clump(c: MaterialCanvas, bx: int, by: int, *, lean: int = 1) -> None:
    """Paint fanning 2px marsh iris sword leaves + 3D violet iris blooms with gold throat."""
    paint_moss_tufts(c, bx - 3, by - 2, [(0, 1, 5), (1, 0, 6), (2, 1, 5)], mat="moss_olive")
    # Three fanning tapered 2px sword leaves (left arch, upright center, right arch)
    for dy in range(1, 10):
        y = by - 1 - dy
        lx = bx - 1 - (dy // 2)
        c.P(lx, y, "lush_green", 6 if dy > 5 else 5)
        if dy < 9:
            c.P(lx + 1, y, "oak_foliage", 3)
        rx = bx + 1 + (dy // 2)
        c.P(rx, y, "lush_green", 5 if dy > 5 else 4)
        if dy < 9:
            c.P(rx + 1, y, "oak_foliage", 2)
    for dy in range(1, 12):
        y = by - 1 - dy
        cx = bx + (dy // 5) * lean
        c.P(cx, y, "lush_green", 5)
        c.P(cx + 1, y, "oak_foliage", 3 if dy > 6 else 2)
    # Main 3D violet iris bloom + gold nectar signal
    fx, fy = bx - 1 + lean, by - 14
    c.R(fx, fy, 3, 2, "wisteria_violet", 6)
    c.HL(fx - 1, fy + 2, 5, "wisteria_violet", 4)
    c.P(fx - 1, fy + 2, "wisteria_violet", 5)
    c.HL(fx, fy + 2, 2, "ginkgo_gold", 5)
    c.HL(fx - 1, fy + 3, 2, "wisteria_violet", 3)
    c.HL(fx + 2, fy + 3, 2, "wisteria_violet", 2)
    # Secondary staggered bloom
    sx, sy = bx + 3 * lean, by - 10
    c.R(sx, sy, 2, 2, "wisteria_violet", 6)
    c.R(sx - 1, sy + 2, 3, 2, "wisteria_violet", 3)
    c.P(sx, sy + 2, "ginkgo_gold", 4)


def build_cascade_basin(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-cascade-basin (64x64, 4x4, formClass=B, decal=False)."""
    c = MaterialCanvas(64, 64, ramps)

    # 1) Full 3/4 plunge pool water plane (padded under rock ring -> zero transparent pinholes)
    for y in range(21, 57):
        ny = (y - 39.0) / 18.0
        half = int(round(26.5 * max(0.0, 1.0 - ny * ny) ** 0.5))
        for x in range(32 - half, 32 + half + 1):
            dx, dy = (x - 31.5) / 22.0, (y - 39.5) / 14.5
            r2 = dx * dx + dy * dy
            if dy < -0.62:
                c.P(x, y, "spring_water", 0 if dy < -0.82 else 1)
            elif r2 < 0.30:
                _, gt = tex_cluster(x, y, "spring_water", 1, s=41, scale=4, amt=0.30)
                c.P(x, y, "glow_cyan" if (x // 4 + y // 3) % 3 == 0 else "spring_water", max(1, min(2, gt)))
            elif r2 < 0.56:
                c.P(x, y, "spring_water", 2 if dy < 0.1 else 3)
            elif r2 < 0.78:
                c.P(x, y, "spring_water", 4)
            else:
                c.P(x, y, "spring_water", 5)

    # 2) Upper feeder stream notch + asymmetric staggered 3/4 mossy cliff boulders
    c.R(16, 14, 31, 10, "slate_stone", 0)
    paint_spans(c, 4, [
        (26, 36, "slate_stone", 2), (25, 37, "spring_water", 3),
        (25, 37, "spring_water", 4), (25, 37, "spring_water", 5), (26, 36, "spring_water", 6),
    ])
    # Asymmetric rear cliff masses (hero broad left cliff + twin stepped right boulders)
    draw_rock_34(c, 8, 3, 18, 7, 10, moss="oak_foliage", wet=True, crack=True, seed=11)
    draw_rock_34(c, 37, 3, 15, 6, 9, moss="oak_foliage", wet=True, seed=19)
    draw_rock_34(c, 44, 11, 15, 6, 9, moss="moss_olive", wet=True, crack=True, seed=23)
    draw_rock_34(c, 4, 12, 16, 6, 9, moss="moss_olive", wet=True, seed=29)

    # 3) Organic two-stage cascading waterfall curtain + wet splitter rock (x=23..38, y=8..33)
    c.R(24, 9, 14, 22, "slate_stone", 0)
    for y in range(8, 33):
        shift = (y // 4) % 2
        lx = 26 if y < 20 else 25
        rx = 35 if y < 18 else 36
        c.HL(lx, y, rx - lx + 1, "spring_water", 4)
        c.HL(lx + 1, y, 3, "spring_water", 6 if (y + shift) % 3 else 5)
        c.HL(lx + 4 + shift, y, 3, "glow_cyan" if y >= 19 else "spring_water", 5)
        c.HL(rx - 2, y, 2, "spring_water", 6 if (y // 2) % 2 == 0 else 4)
    # Wet mossy splitter boulder breaking the cascade naturally on mid-left
    draw_rock_34(c, 21, 17, 9, 3, 4, moss="moss_olive", wet=True, seed=37)
    c.HL(25, 20, 5, "spring_water", 6)

    # 4) White-cyan plunge foam boil, 2:1 concentric ripple arcs & floating cherry petals
    paint_spans(c, 31, [
        (24, 38, "spring_water", 5), (22, 40, "spring_water", 6),
        (23, 39, "glow_cyan", 5), (26, 36, "spring_water", 5),
    ])
    c.R(26, 31, 4, 2, "roman_marble", 6)
    c.R(32, 32, 4, 2, "roman_marble", 6)
    for rx, ry, rw, rmat, rt in [
        (19, 34, 4, "spring_water", 5), (39, 34, 4, "spring_water", 5),
        (21, 37, 5, "spring_water", 6), (29, 38, 6, "spring_water", 6), (38, 37, 4, "glow_cyan", 5),
        (17, 41, 4, "glow_cyan", 4), (25, 43, 6, "spring_water", 5), (34, 42, 5, "glow_cyan", 4),
        (27, 47, 6, "spring_water", 5),
    ]:
        c.HL(rx, ry, rw, rmat, rt)
    draw_petal_raft(c, 16, 39, w=3)
    draw_petal_raft(c, 42, 42, w=3)
    draw_petal_raft(c, 36, 46, w=2)

    # 5) Asymmetric overlapping side & foreground bank boulders + arching ferns
    draw_rock_34(c, 3, 24, 12, 5, 7, moss="oak_foliage", wet=True, seed=43)
    draw_fern_cluster(c, 5, 22, side="left")
    draw_rock_34(c, 48, 23, 13, 5, 8, moss="oak_foliage", wet=True, seed=47)
    draw_fern_cluster(c, 52, 22, side="right")

    draw_rock_34(c, 4, 35, 11, 5, 7, moss="moss_olive", wet=True, seed=53)
    draw_rock_34(c, 49, 35, 11, 5, 7, moss="moss_olive", wet=True, seed=59)
    draw_rock_34(c, 7, 45, 14, 5, 6, moss="oak_foliage", crack=True, seed=61)
    draw_rock_34(c, 43, 44, 14, 5, 7, moss="moss_olive", seed=67)
    draw_rock_34(c, 18, 49, 13, 5, 6, moss="moss_olive", seed=71)
    draw_rock_34(c, 34, 49, 12, 5, 6, moss="oak_foliage", seed=73)
    # Lower foreground spillway trickle between front boulders
    paint_spans(c, 52, [
        (30, 34, "spring_water", 5), (30, 34, "spring_water", 6),
        (31, 34, "glow_cyan", 5), (30, 34, "spring_water", 4), (31, 33, "slate_stone", 1),
    ])
    c.foot_shadow(9, 56, 11, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(19, 59, 26, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(44, 56, 11, h=2, mat="oak_foliage", t=0)
    return c


def build_log_ladle_spring(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-log-ladle-spring (48x32, 3x2, formClass=B, decal=False)."""
    c = MaterialCanvas(48, 32, ramps)

    # 1) Cohesive upper-left mossy mountain rock bank overlapping basin flank (zero gap)
    draw_rock_34(c, 3, 2, 19, 7, 9, moss="oak_foliage", crack=True, seed=13)
    draw_rock_34(c, 12, 12, 11, 5, 8, moss="moss_olive", seed=21)
    draw_rock_34(c, 2, 13, 13, 5, 7, moss="moss_olive", seed=29)
    draw_fern_cluster(c, 4, 9, side="left")
    c.R(14, 7, 5, 6, "slate_stone", 0)

    # 2) Carved 3/4 Stone Catch Basin (x=16..43, y=14..29)
    draw_rock_34(c, 16, 14, 28, 10, 5, moss=None, crack=True, seed=37)
    paint_moss_tufts(c, 17, 15, [(0, 1, 5), (1, 0, 6)], mat="moss_olive")
    # Recessed inner stone rim shadow + clear emerald-blue spring water pool (x=20..39, y=16..22)
    paint_spans(c, 16, [
        (21, 38, "slate_stone", 1),
        (20, 39, "spring_water", 1),
        (20, 39, "glow_cyan", 2),
        (20, 39, "spring_water", 3),
        (20, 39, "spring_water", 4),
        (21, 38, "spring_water", 5),
    ])
    c.HL(21, 22, 18, "slate_stone", 5)

    # 3) 3/4 Mossy Hollowed Log Spout (x=13..28, y=7..14) cantilevered over basin
    for dx in range(16):
        x, y = 13 + dx, 7 + (dx // 5)
        c.P(x, y, "oak_bark", 3)
        c.P(x, y + 1, "oak_bark", 1)
        c.P(x, y + 2, "spring_water", 6 if dx % 4 != 3 else 5)
        c.P(x, y + 3, "spring_water", 4 if dx < 13 else 6)
        c.P(x, y + 4, "oak_bark", 4 if dx < 12 else 3)
        c.P(x, y + 5, "oak_bark", 2 if dx < 10 else 1)
        c.P(x, y + 6, "oak_bark", 0)
    paint_moss_tufts(c, 13, 6, [(0, 1, 7), (1, 0, 9), (2, 2, 7)], mat="moss_olive")
    c.P(29, 10, "birch_cream", 4)
    c.VL(29, 13, 2, "birch_cream", 3)

    # 4) Pouring clear water jet + splash collar inside stone basin
    for y in range(11, 20):
        c.P(27, y, "spring_water", 6)
        c.P(28, y, "spring_water", 5 if y % 2 else 6)
        c.P(29, y, "glow_cyan", 5 if y > 16 else 4)
    c.HL(24, 19, 9, "spring_water", 6)
    c.HL(25, 20, 7, "roman_marble", 6)
    c.HL(33, 19, 4, "glow_cyan", 4)

    # 5) Resting Wooden/Gourd Drinking Ladle perched across right stone rim (x=35..45, y=13..19)
    c.HL(36, 15, 4, "autumn_amber", 5)
    c.HL(35, 16, 6, "autumn_amber", 5)
    c.HL(36, 16, 3, "oak_bark", 1)
    c.HL(37, 17, 2, "spring_water", 5)
    c.P(35, 17, "autumn_amber", 5)
    c.P(40, 17, "autumn_amber", 3)
    c.HL(36, 18, 4, "autumn_amber", 3)
    c.HL(36, 19, 4, "oak_bark", 0)
    for k in range(6):
        c.P(40 + k, 15 - (k // 2), "birch_cream", 5)
        c.P(40 + k, 16 - (k // 2), "autumn_amber", 3)

    c.foot_shadow(4, 24, 12, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(18, 29, 24, h=2, mat="oak_foliage", t=0)
    return c


def build_brook_riffle_ew(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-brook-riffle-ew (64x32, 4x2, formClass=B, decal=False)."""
    c = MaterialCanvas(64, 32, ramps)

    # 1) Continuous undulating E-W forest brook + mossy bank bed (zero gaps between rocks & water)
    for x in range(1, 63):
        wave = 1 if 19 <= x <= 45 else (-1 if 6 <= x <= 14 else 0)
        tap = 2 if (x <= 2 or x >= 61) else (1 if (x <= 4 or x >= 59) else 0)
        y0, y1 = 8 + wave + tap, 25 + wave - tap
        for y in range(y0, y1 + 1):
            fy = (y - y0) / max(1.0, float(y1 - y0))
            if fy < 0.22:
                c.P(x, y, "spring_water", 0 if fy < 0.11 else 1)
            elif fy < 0.46:
                c.P(x, y, "glow_cyan" if ((x + y) // 4) % 2 == 0 else "spring_water", 2)
            elif fy < 0.74:
                _, wt = tex_cluster(x, y, "spring_water", 3, s=19, scale=3, amt=0.34)
                c.P(x, y, "spring_water", max(3, min(4, wt)))
            else:
                c.P(x, y, "spring_water", 5 if (x // 5) % 2 == 0 else 4)

    # 2) Asymmetric overlapping North bank boulders, cobbles & overarching ferns
    for bx, by, bw, th, fh, mmat, sd in [
        (2, 4, 12, 4, 5, "moss_olive", 11),
        (11, 2, 16, 5, 6, "oak_foliage", 17),
        (25, 4, 11, 4, 5, "moss_olive", 23),
        (34, 2, 17, 5, 6, "oak_foliage", 29),
        (49, 4, 13, 4, 5, "moss_olive", 37),
    ]:
        draw_rock_34(c, bx, by, bw, th, fh, moss=mmat, wet=True, seed=sd)
    draw_fern_cluster(c, 8, 3, side="left")
    draw_fern_cluster(c, 47, 3, side="right")

    # 3) Varied mid-stream mossy river cobbles + V-shaped white-cyan riffle wakes
    for cx0, cy0, cw, cth, mmat, sd in [
        (15, 13, 7, 3, "moss_olive", 41),
        (29, 15, 9, 3, "oak_foliage", 43),
        (45, 12, 7, 3, "moss_olive", 53),
    ]:
        c.HL(cx0 - 2, cy0 + 3, 3, "spring_water", 6)
        c.HL(cx0 + cw - 1, cy0 + 3, 5, "spring_water", 6)
        c.HL(cx0 + cw - 3, cy0 + 4, 5, "glow_cyan", 5)
        draw_rock_34(c, cx0, cy0, cw, cth, 2, moss=mmat, wet=True, seed=sd)

    for rx, ry, rw, rmat, rt in [
        (4, 15, 5, "spring_water", 6), (8, 18, 5, "glow_cyan", 4),
        (22, 18, 5, "spring_water", 6), (39, 19, 6, "spring_water", 6),
        (53, 17, 6, "spring_water", 6), (55, 15, 4, "glow_cyan", 5),
    ]:
        c.HL(rx, ry, rw, rmat, rt)

    # 4) Asymmetric overlapping South foreground bank boulders, moss cushions & ferns
    for bx, by, bw, th, fh, mmat, sd in [
        (3, 21, 13, 4, 4, "moss_olive", 59),
        (14, 22, 11, 4, 4, "oak_foliage", 61),
        (23, 21, 16, 4, 5, "moss_olive", 67),
        (37, 22, 13, 4, 4, "oak_foliage", 71),
        (48, 20, 13, 4, 5, "moss_olive", 73),
    ]:
        draw_rock_34(c, bx, by, bw, th, fh, moss=mmat, seed=sd)
    draw_fern_frond(c, [(23, 24, 3), (20, 23, 3), (17, 22, 2)])
    draw_fern_frond(c, [(40, 24, 3), (43, 23, 3), (46, 22, 2)])
    c.foot_shadow(6, 27, 51, h=4, mat="oak_foliage", t=0)
    return c


def build_brook_bend(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-water-brook-bend (48x48, 3x3, formClass=B, decal=False)."""
    c = MaterialCanvas(48, 48, ramps)

    # 1) Wide sweeping C-curved 3/4 stream pocket padded well beneath bank boulders (zero gaps)
    for y in range(4, 44):
        if y < 12:
            lx, rx = 7, 23 + (y - 4)
        elif y < 30:
            lx = 10 + int(round(((y - 12) / 18.0) * 3))
            rx = 32 + int(round((1.0 - ((y - 21) / 10.0) ** 2) * 8))
        elif y < 38:
            lx, rx = 10, 36 - (y - 30)
        else:
            lx, rx = 12 + (y - 38) // 2, 27 - (y - 38) // 2
        w = max(1, rx - lx)
        for x in range(lx, rx + 1):
            fx = (x - lx) / float(w)
            if fx > 0.78 or y <= 6:
                c.P(x, y, "spring_water", 0 if fx > 0.90 else 1)
            elif fx > 0.46 and 12 <= y <= 33:
                _, gt = tex_cluster(x, y, "glow_cyan", 2, s=33, scale=3, amt=0.32)
                c.P(x, y, "glow_cyan", max(1, min(3, gt)))
            elif fx > 0.24:
                c.P(x, y, "spring_water", 3 if (x + y) % 5 else 2)
            else:
                c.P(x, y, "spring_water", 5 if fx < 0.14 else 4)

    # 2) Outer (upper-right & right) concave cut-bank of overlapping 3/4 mossy slate boulders
    draw_rock_34(c, 19, 2, 17, 6, 7, moss="oak_foliage", wet=True, crack=True, seed=13)
    draw_rock_34(c, 32, 9, 14, 6, 8, moss="moss_olive", wet=True, seed=29)
    draw_rock_34(c, 33, 21, 13, 6, 8, moss="oak_foliage", wet=True, seed=41)

    # 3) Inner (left) convex point-bar boulders, mid-bend wet slate & curved cyan water glints
    draw_rock_34(c, 2, 3, 11, 5, 6, moss="oak_foliage", wet=True, seed=19)
    draw_rock_34(c, 2, 13, 12, 5, 7, moss="moss_olive", wet=True, seed=57)
    draw_rock_34(c, 3, 24, 13, 5, 7, moss="oak_foliage", wet=True, seed=63)
    draw_rock_34(c, 22, 19, 7, 3, 2, moss="moss_olive", wet=True, seed=51)

    for gx, gy, gw, gmat, gt in [
        (11, 8, 4, "spring_water", 6), (14, 11, 4, "glow_cyan", 5),
        (18, 14, 5, "spring_water", 6), (23, 16, 4, "glow_cyan", 5),
        (29, 20, 4, "glow_cyan", 4), (27, 24, 5, "spring_water", 6),
        (20, 26, 5, "glow_cyan", 5), (24, 29, 5, "spring_water", 6),
        (18, 32, 5, "glow_cyan", 4), (16, 36, 5, "spring_water", 6),
        (17, 40, 4, "glow_cyan", 5),
    ]:
        c.HL(gx, gy, gw, gmat, gt)

    # 4) Foreground pocket rim stones + 2 staggered 3/4 Marsh Iris clumps
    draw_iris_clump(c, 8, 25, lean=1)
    draw_rock_34(c, 4, 34, 12, 5, 6, moss="moss_olive", seed=79)
    draw_rock_34(c, 25, 33, 16, 5, 7, moss="moss_olive", crack=True, seed=71)
    draw_iris_clump(c, 34, 34, lean=-1)
    # Submerged shallow riffle cobble sill at outlet (x=15..25, y=41..44)
    paint_spans(c, 42, [
        (15, 25, "spring_water", 5), (16, 24, "slate_stone", 2), (17, 23, "slate_stone", 0),
    ])
    c.foot_shadow(5, 44, 10, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(26, 44, 14, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-water-cascade-basin.png": build_cascade_basin,
        "bd-eco-water-log-ladle-spring.png": build_log_ladle_spring,
        "bd-eco-water-brook-riffle-ew.png": build_brook_riffle_ew,
        "bd-eco-water-brook-bend.png": build_brook_bend,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
