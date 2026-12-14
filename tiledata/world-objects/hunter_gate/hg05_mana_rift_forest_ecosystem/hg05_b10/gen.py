#!/usr/bin/env python3
"""Hunter Gate hg05_b10 generator — Mana Rift Forest Ecosystem (2 sprites, <= 480 lines)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b10/pieces"


def cfield(x: int, y: int, scale: int = 3, seed: int = 1) -> float:
    """Coherent 3-4px block field in [-0.5, 0.5] (zero 1px noise)."""
    bx = (x + (y // scale) % 2) // scale
    by = y // scale
    return (h32(bx, by, seed) % 1000) / 1000.0 - 0.5


def clean_orphans(cv: MaterialCanvas, passes: int = 2) -> None:
    """Absorb any 1px isolated tone speckles into contiguous >=2-3px clusters."""
    for _ in range(passes):
        fixes: list[tuple[int, int, str, int]] = []
        for y in range(cv.h):
            for x in range(cv.w):
                cur = cv.get(x, y)
                if cur is None:
                    continue
                nbs = [g for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := cv.get(x + dx, y + dy)) is not None]
                if len(nbs) >= 3 and all(g != cur for g in nbs):
                    same_m = sorted(t for m, t in nbs if m == cur[0])
                    if len(same_m) >= 2:
                        fixes.append((x, y, cur[0], same_m[len(same_m) // 2]))
        for x, y, m, t in fixes:
            cv.P(x, y, m, t)


def paint_limb(
    cv: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    tones: tuple[int, int, int, int],
) -> None:
    """Chunky 2-6px tapered 3D cylinder trunk/branch/root (lit, mid, shd, dark)."""
    lit_t, mid_t, shd_t, dark_t = tones
    samples: list[tuple[float, float, float]] = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for k in range(steps + 1):
            u = k / steps
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u))

    hit: dict[tuple[int, int], tuple[float, float]] = {}
    for cx, cy, r in samples:
        ir = int(math.ceil(r)) + 1
        for py in range(max(0, int(cy) - ir), min(cv.h, int(cy) + ir + 1)):
            for px in range(max(0, int(cx) - ir), min(cv.w, int(cx) + ir + 1)):
                dx, dy = (px + 0.5 - cx) / max(0.8, r), (py + 0.5 - cy) / max(0.8, r)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0 and (px, py) not in hit or (d2 <= 1.0 and d2 < hit[(px, py)][0]):
                    hit[(px, py)] = (d2, dx * 0.80 + dy * 0.38)

    for (px, py), (_, side) in hit.items():
        on_br = (px + 1, py) not in hit or (px, py + 1) not in hit
        on_tl = (px - 1, py) not in hit and (px, py - 1) not in hit
        t = dark_t if (on_br and side > 0.08) else lit_t if (side < -0.26 or on_tl) else mid_t if side < 0.28 else shd_t
        cv.P(px, py, mat, t)


def paint_outcrop_34(
    cv: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    front_h: int,
    top_mat: str,
    side_mat: str,
    top_t: int,
    side_t: int,
    seed: int,
) -> None:
    """Organic 3/4 boulder/root mound with clear 35-45% top plane + beveled vertical face."""
    top_pts: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - ry - 2)), min(cv.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(cv.w, int(cx + rx + 3))):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            ak = int((math.atan2(dy, dx) + math.pi) * 3.5)
            wob = ((h32(ak, seed, 17) % 100) / 100.0 - 0.5) * 0.24
            if dx * dx + dy * dy <= 1.0 + wob:
                top_pts.add((x, y))

    for x, y in sorted(top_pts, key=lambda p: p[1]):
        if (x, y + 1) not in top_pts:
            nx = (x - cx) / max(1.0, rx)
            lh = max(2, int(round(front_h * (1.05 - 0.30 * abs(nx)))))
            for dy in range(1, lh + 1):
                py = y + dy
                if py >= cv.h:
                    break
                _, ct = tex_cluster(x, py, side_mat, side_t, s=seed + 29, scale=3, amt=0.34)
                t = max(1, side_t - 1) if dy == 1 else max(0, side_t - 2) if dy == lh else ct + (1 if nx < -0.35 else -1 if nx > 0.35 else 0)
                cv.P(x, py, side_mat, max(0, min(cv.ramp_len(side_mat) - 1, t)))

    nt = cv.ramp_len(top_mat)
    for x, y in top_pts:
        _, ct = tex_cluster(x, y, top_mat, top_t, s=seed + 7, scale=3, amt=0.36)
        fe, be, re = (x, y + 1) not in top_pts, (x, y - 1) not in top_pts, (x + 1, y) not in top_pts
        t = min(nt - 1, top_t + 1) if (fe and not re) else max(1, top_t - 1) if (be or re) else ct
        cv.P(x, y, top_mat, t)


def paint_canopy_lobe(
    cv: MaterialCanvas,
    subballs: list[tuple[float, float, float, float]],
    mat: str,
    tones: tuple[int, int, int, int],
    *,
    tip_mat: str | None = None,
    tip_tones: tuple[int, int, int] | None = None,
    tip_thresh: float = 0.26,
    crevice_t: int = 0,
    seed: int = 0,
) -> None:
    """Multi-clump 3D leaf mass (keyaki cluster grammar) with open sunlit sel-out crowns."""
    xs, ys = [b[0] for b in subballs], [b[1] for b in subballs]
    mrx, mry = max(b[2] for b in subballs) + 3, max(b[3] for b in subballs) + 3
    cx_all, cy_all = sum(xs) / len(xs), sum(ys) / len(ys)
    sx = max(5.5, (max(xs) - min(xs)) * 0.5 + mrx * 0.72)
    sy = max(4.5, (max(ys) - min(ys)) * 0.5 + mry * 0.72)

    mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(max(0, int(min(ys) - mry)), min(cv.h, int(max(ys) + mry) + 1)):
        for x in range(max(0, int(min(xs) - mrx)), min(cv.w, int(max(xs) + mrx) + 1)):
            best_d, bn = 9.0, (0.0, 0.0)
            for bx, by, rx, ry in subballs:
                dx, dy = (x + 0.5 - bx) / rx, (y + 0.5 - by) / ry
                d = dx * dx + dy * dy
                if d < best_d:
                    best_d, bn = d, (dx, dy)
            if best_d <= 1.0 + cfield(x, y, scale=3, seed=seed + 13) * 0.24:
                gx, gy = (x + 0.5 - cx_all) / sx, (y + 0.5 - cy_all) / sy
                nx, ny = gx * 0.52 + bn[0] * 0.48, gy * 0.55 + bn[1] * 0.45
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, best_d * 0.78)))
                mask[(x, y)] = (nx, ny, nz)

    pts = set(mask.keys())
    for x, y in pts:
        for ox, oy in ((0, 1), (0, 2), (1, 1)):
            tx, ty = x + ox, y + oy
            if (tx, ty) not in pts and cv.on(tx, ty):
                prev = cv.get(tx, ty)
                if prev is not None and prev[0] != "ink":
                    cv.P(tx, ty, prev[0], max(0, prev[1] - (2 if oy == 1 else 1)))

    c_shd, c_mid, c_lit, c_hi = tones
    for (x, y), (nx, ny, nz) in mask.items():
        cl3 = cfield(x, y, scale=3, seed=seed + 41)
        cl4 = cfield(x + 2, y + 1, scale=4, seed=seed + 83)
        lit = (-0.62 * nx - 0.76 * ny) + nz * 0.28 + cl3 * 0.46 + cl4 * 0.22

        up_out, lf_out = (x, y - 1) not in pts, (x - 1, y) not in pts
        dn_out, rt_out = (x, y + 1) not in pts, (x + 1, y) not in pts
        tip_score = (-0.52 * nx - 0.78 * ny) + cl3 * 0.52
        is_tip = tip_mat is not None and tip_tones is not None and tip_score > tip_thresh

        if dn_out and not up_out and (ny > 0.12 or nx > 0.22):
            cv.P(x, y, mat, crevice_t if ny > 0.46 else c_shd)
        elif rt_out and ny > 0.02 and not up_out:
            cv.P(x, y, mat, c_shd)
        elif (up_out or lf_out) and (nx + ny < 0.18):
            if is_tip and tip_mat and tip_tones:
                cv.P(x, y, tip_mat, tip_tones[2] if lit > 0.68 else tip_tones[1])
            else:
                cv.P(x, y, mat, c_hi if lit > 0.62 else c_lit)
        elif is_tip and tip_mat and tip_tones:
            cv.P(x, y, tip_mat, tip_tones[2] if lit > 0.72 else tip_tones[1] if lit > 0.30 else tip_tones[0])
        else:
            cv.P(x, y, mat, c_hi if lit > 0.66 else c_lit if lit > 0.20 else c_mid if lit > -0.22 else c_shd)


def paint_crystal(cv: MaterialCanvas, bx: int, by: int, tx: int, ty: int, hw: float, mat: str, hi_mat: str) -> None:
    """Chunky 3-6px faceted 3/4 crystal prism with lit top bevel and shaded lower-right facet."""
    vx, vy = tx - bx, ty - by
    ln = max(2.0, math.hypot(vx, vy))
    ux, uy = vx / ln, vy / ln
    nx, ny = (-uy, ux) if -uy <= 0 else (uy, -ux)
    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(max(0, int(min(by, ty) - hw - 2)), min(cv.h, int(max(by, ty) + hw + 3))):
        for x in range(max(0, int(min(bx, tx) - hw - 2)), min(cv.w, int(max(bx, tx) + hw + 3))):
            rx, ry = x + 0.5 - bx, y + 0.5 - by
            al = (rx * ux + ry * uy) / ln
            if -0.04 <= al <= 1.04:
                wh = hw * (1.0 if al < 0.66 else max(0.30, (1.05 - al) / 0.39))
                ac = rx * nx + ry * ny
                if abs(ac) <= wh:
                    pts[(x, y)] = (al, ac / max(0.6, wh))

    nm, nhi = cv.ramp_len(mat), cv.ramp_len(hi_mat)
    for (x, y), (al, sd) in pts.items():
        if al < 0.13 or ((x, y + 1) not in pts and (x + 1, y) not in pts):
            cv.P(x, y, mat, 0 if al < 0.07 else 1)
        elif al > 0.72 and sd >= -0.22:
            cv.P(x, y, hi_mat, nhi - 2 if sd < 0.25 else nhi - 1)
        elif sd >= 0.12:
            cv.P(x, y, mat, min(nm - 1, 4 if al > 0.42 else 3))
        elif sd >= -0.35:
            cv.P(x, y, mat, 3 if al > 0.48 else 2)
        else:
            cv.P(x, y, mat, 1)


def add_contact_shadow(cv: MaterialCanvas, y_min: int = 51) -> None:
    """Grounded 2px opaque foot_shadow strictly beneath grounded base pixels."""
    base_edges = [(x, y) for y in range(y_min, cv.h - 2) for x in range(cv.w) if cv.on(x, y) and not cv.on(x, y + 1)]
    for x, y in base_edges:
        cv.foot_shadow(x, y + 1, 1, h=2, mat="ink", t=0)


def build_redgate_copse(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-grove-redgate-copse (80x64): charred darkwood trunks, crimson-tipped foliage lobes, red mana crystals."""
    cv = MaterialCanvas(80, 64, ramps)

    # Organic staggered scorched basalt outcrops & root shelves (distinct 3/4 top planes, not a uniform oval tray)
    paint_outcrop_34(cv, 19, 53, 11.5, 4.0, 4, "asphalt", "kuro", 3, 2, seed=101)
    paint_outcrop_34(cv, 41, 51, 14.5, 4.8, 5, "darkwood", "kuro", 3, 2, seed=202)
    paint_outcrop_34(cv, 62, 54, 11.0, 3.8, 4, "asphalt", "kuro", 3, 2, seed=303)

    # Glowing 2px red mana fissure across center scorched root shelf
    for x, y in ((36, 50), (37, 50), (38, 51), (39, 51), (40, 52), (45, 51), (46, 52)):
        cv.R(x, y, 2, 2, "red", 2)
        cv.P(x, y, "red", 4)

    # Back forest canopy lobes (deep dark-emerald mana foliage with crimson-corrupted upper tips)
    paint_canopy_lobe(cv, [(22, 19, 11, 8.5), (31, 16, 10, 8)], "foliage", (0, 1, 2, 3), tip_mat="maple", tip_tones=(2, 3, 4), tip_thresh=0.22, seed=11)
    paint_canopy_lobe(cv, [(53, 19, 11.5, 8.5), (62, 23, 9.5, 7.5)], "foliage", (0, 1, 2, 3), tip_mat="maple", tip_tones=(2, 3, 4), tip_thresh=0.24, seed=22)

    # Three gnarled charred darkwood trunks + chunky 3-4px surface roots & branches
    paint_limb(cv, [(13, 55, 2.0), (19, 52, 2.7), (21, 41, 2.9), (19, 29, 2.4)], "darkwood", (4, 3, 1, 0))
    paint_limb(cv, [(20, 36, 2.0), (14, 30, 1.6)], "darkwood", (4, 2, 1, 0))
    paint_limb(cv, [(67, 56, 2.0), (60, 52, 2.8), (58, 41, 2.9), (60, 29, 2.4)], "darkwood", (4, 3, 1, 0))
    paint_limb(cv, [(58, 36, 2.0), (65, 30, 1.6)], "darkwood", (4, 2, 1, 0))
    # Hero center charred rift trunk + thick roots
    paint_limb(cv, [(30, 56, 2.2), (37, 52, 3.2), (40, 48, 4.0)], "darkwood", (5, 3, 1, 0))
    paint_limb(cv, [(50, 56, 2.1), (44, 52, 3.1), (40, 48, 3.8)], "darkwood", (4, 2, 1, 0))
    paint_limb(cv, [(40, 50, 4.2), (39, 38, 3.7), (40, 25, 3.2)], "darkwood", (5, 3, 1, 0))
    paint_limb(cv, [(39, 34, 2.3), (31, 26, 1.9)], "darkwood", (4, 3, 1, 0))
    paint_limb(cv, [(41, 33, 2.3), (49, 26, 1.9)], "darkwood", (4, 2, 1, 0))

    # Deep charred bark crevices + glowing crimson mana rift scar on main trunk
    for vx, vy, vh in ((41, 32, 17), (21, 36, 14), (59, 36, 14)):
        cv.VL(vx, vy, vh, "darkwood", 0)
    for dy in range(10):
        sx, sy = 38 + (dy // 4), 36 + dy
        cv.R(sx, sy, 2, 2, "red", 2 if dy % 3 == 0 else 3)
        if dy in (2, 5, 6):
            cv.P(sx, sy, "red", 4)

    # Six overlapping 3D foliage lobes: rich dark-emerald body + vivid crimson-tipped outer leaf clusters
    paint_canopy_lobe(cv, [(12, 29, 8.5, 6.8), (19, 27, 9.0, 7.2), (16, 33, 7.5, 5.8)], "foliage", (1, 2, 3, 4), tip_mat="red", tip_tones=(2, 3, 4), tip_thresh=0.14, seed=33)
    paint_canopy_lobe(cv, [(60, 28, 9.0, 7.2), (68, 31, 8.5, 6.8), (62, 34, 7.5, 5.8)], "foliage", (0, 1, 3, 4), tip_mat="maple", tip_tones=(2, 3, 4), tip_thresh=0.18, seed=44)
    paint_canopy_lobe(cv, [(24, 17, 9.5, 7.5), (31, 19, 8.5, 6.8), (19, 21, 7.8, 6.2)], "foliage", (1, 2, 3, 5), tip_mat="red", tip_tones=(2, 3, 4), tip_thresh=0.04, seed=55)
    paint_canopy_lobe(cv, [(48, 22, 9.5, 7.2), (55, 20, 8.5, 6.8), (44, 25, 8.0, 6.2)], "foliage", (1, 2, 3, 4), tip_mat="red", tip_tones=(2, 3, 4), tip_thresh=0.10, seed=66)
    paint_canopy_lobe(cv, [(34, 22, 8.5, 6.5), (41, 23, 8.0, 6.0)], "foliage", (0, 2, 3, 4), tip_mat="maple", tip_tones=(2, 3, 4), tip_thresh=0.15, seed=71)
    paint_canopy_lobe(cv, [(36, 10, 9.0, 6.8), (44, 12, 8.5, 6.5), (39, 15, 8.5, 6.2)], "foliage", (1, 2, 4, 5), tip_mat="red", tip_tones=(2, 3, 4), tip_thresh=-0.04, seed=77)

    # Jagged 3/4 red mana crystal prisms erupting from roots & flanks (3-6px thick faceted shards)
    for args in (
        (14, 54, 7, 41, 2.6),
        (18, 55, 13, 45, 2.2),
        (24, 55, 23, 46, 1.9),
        (33, 56, 29, 45, 2.4),
        (36, 57, 37, 48, 2.0),
        (63, 55, 71, 41, 2.7),
        (59, 56, 65, 46, 2.2),
        (51, 56, 54, 48, 1.9),
    ):
        paint_crystal(cv, *args, "red", "red")
    # Crisp pink-crimson specular tips on primary crystal spires (2-3px clusters)
    cv.R(9, 43, 2, 2, "pink", 4)
    cv.R(30, 47, 2, 2, "pink", 4)
    cv.R(68, 43, 2, 2, "pink", 4)

    paint_outcrop_34(cv, 16, 56, 4.8, 2.0, 3, "stone", "asphalt", 3, 2, seed=401)
    paint_outcrop_34(cv, 62, 57, 4.8, 2.0, 3, "stone", "asphalt", 3, 2, seed=402)

    clean_orphans(cv, passes=2)
    add_contact_shadow(cv, y_min=52)
    return cv


def build_birch_glade(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-grove-birch-glade (80x64): 4 slender silver-white trunks, layered mint-teal canopies, mossy stone slab."""
    cv = MaterialCanvas(80, 64, ramps)

    # Natural mossy root mounds under outer trunks (separate organic clumps, not one flat podium)
    paint_outcrop_34(cv, 16, 53, 8.5, 3.4, 3, "moss", "stone", 3, 2, seed=501)
    paint_outcrop_34(cv, 63, 53, 8.5, 3.4, 3, "moss", "stone", 3, 2, seed=502)
    paint_outcrop_34(cv, 39, 48, 13.0, 3.8, 3, "moss", "stone", 2, 1, seed=503)

    # Prominent 3/4 Mossy Stone Slab at glade base (clear ~45% top plane: 28x6 top + 1px bevel + 4px front cliff)
    cv.box3(25, 49, 30, 6, 4, "stone", tt=5, ft=2, back=True, edge=True, grain=True, seed=510)
    cv.VL(39, 55, 4, "stone", 1)
    cv.HL(33, 51, 9, "coolwhite", 4)
    cv.HL(42, 52, 6, "teal", 4)
    cv.HL(43, 52, 3, "teal", 5)

    # Chunky 3D moss cushions draped over the stone slab corners & left edge
    paint_canopy_lobe(cv, [(28, 50, 4.8, 2.6), (32, 49, 3.8, 2.2)], "moss", (1, 3, 4, 5), crevice_t=1, seed=520)
    paint_canopy_lobe(cv, [(51, 51, 4.5, 2.5), (53, 53, 3.5, 2.4)], "moss", (1, 2, 4, 5), crevice_t=1, seed=521)

    # Deep back canopy mass (fills upper glade depth behind inner trunks so there is no hollow archway window)
    paint_canopy_lobe(cv, [(26, 22, 11.5, 8.5), (37, 23, 11.5, 8.5), (48, 22, 11.0, 8.5)], "foliage", (0, 1, 2, 4), crevice_t=0, seed=601)
    paint_canopy_lobe(cv, [(38, 30, 10.5, 6.8), (45, 29, 9.5, 6.5)], "teal", (0, 1, 2, 3), crevice_t=0, seed=603)

    # Four slender 3/4 silver-white birch trunks staggered naturally across glade depth (4-5px wide)
    trunks = [
        ([(14, 54, 2.3), (16, 48, 2.1), (17, 37, 2.0), (16, 26, 1.8)], (33, 39, 46, 50)),
        ([(29, 49, 2.2), (30, 39, 2.0), (29, 24, 1.8)], (29, 35, 42)),
        ([(47, 48, 2.1), (48, 38, 1.9), (47, 23, 1.8)], (28, 34, 41)),
        ([(64, 54, 2.3), (62, 48, 2.1), (61, 37, 2.0), (62, 26, 1.8)], (32, 38, 45, 49)),
    ]
    for b_pts in (
        [(17, 34, 1.6), (11, 27, 1.4)],
        [(30, 32, 1.6), (24, 25, 1.4)],
        [(30, 34, 1.5), (36, 27, 1.4)],
        [(48, 32, 1.6), (54, 25, 1.4)],
        [(61, 34, 1.6), (67, 28, 1.4)],
    ):
        paint_limb(cv, b_pts, "coolwhite", (5, 3, 1, 0))

    for t_pts, knots in trunks:
        paint_limb(cv, t_pts, "coolwhite", (5, 4, 2, 0))
        bx, by = int(t_pts[0][0]), int(t_pts[0][1])
        cv.R(bx - 2, by - 1, 4, 2, "steel", 2)
        cv.P(bx - 2, by - 1, "moss", 3)
        tx_m = int(round(t_pts[1][0]))
        for ky in knots:
            cv.HL(tx_m - 1, ky, 2, "steel", 1)
            if ky % 2 == 0:
                cv.P(tx_m + 1, ky, "steel", 0)
        for sy in range(int(t_pts[-1][1]) + 3, by - 3):
            for sx in range(tx_m - 3, tx_m + 1):
                g = cv.get(sx, sy)
                if g is not None and g[0] == "coolwhite":
                    if g[1] >= 4:
                        cv.P(sx, sy, "white", 6)
                    break

    # Small mint-teal mana crystals flanking the mossy stone slab
    paint_crystal(cv, 23, 55, 20, 48, 2.0, "teal", "glass")
    paint_crystal(cv, 57, 55, 60, 48, 2.0, "teal", "glass")

    # Seven layered Mint-Teal 3D leaf canopy lobes (crisp keyaki-style leaf clusters, open sunlit crowns)
    paint_canopy_lobe(cv, [(12, 26, 9.0, 7.0), (19, 24, 8.8, 6.8), (15, 30, 7.5, 5.8)], "teal", (1, 2, 4, 5), tip_mat="foliage", tip_tones=(4, 5, 6), tip_thresh=0.22, seed=611)
    paint_canopy_lobe(cv, [(61, 25, 9.0, 7.0), (68, 28, 8.5, 6.5), (63, 31, 7.5, 5.8)], "foliage", (1, 2, 4, 5), tip_mat="teal", tip_tones=(3, 4, 5), tip_thresh=0.20, seed=622)
    paint_canopy_lobe(cv, [(24, 16, 9.2, 7.2), (31, 18, 8.8, 6.8), (20, 20, 7.8, 6.0)], "foliage", (1, 3, 4, 6), tip_mat="teal", tip_tones=(3, 4, 5), tip_thresh=0.16, seed=633)
    paint_canopy_lobe(cv, [(49, 17, 9.2, 7.2), (56, 19, 8.8, 6.8), (45, 21, 7.8, 6.0)], "teal", (1, 2, 3, 5), tip_mat="foliage", tip_tones=(4, 5, 6), tip_thresh=0.20, seed=644)
    paint_canopy_lobe(cv, [(35, 21, 8.5, 6.4), (42, 22, 8.2, 6.2)], "foliage", (1, 2, 4, 5), tip_mat="teal", tip_tones=(3, 4, 5), tip_thresh=0.18, seed=655)
    paint_canopy_lobe(cv, [(33, 10, 8.8, 6.6), (40, 9, 8.5, 6.5), (45, 12, 8.0, 6.2)], "teal", (1, 3, 4, 5), tip_mat="foliage", tip_tones=(4, 5, 6), tip_thresh=0.12, seed=666)

    clean_orphans(cv, passes=2)
    add_contact_shadow(cv, y_min=51)
    return cv


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, fn in (
        ("hg-w05-grove-redgate-copse.png", build_redgate_copse),
        ("hg-w05-grove-birch-glade.png", build_birch_glade),
    ):
        p = OUT_DIR / name
        cv = fn(ramps)
        cv.save(p)
        print(f"Wrote {p} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
