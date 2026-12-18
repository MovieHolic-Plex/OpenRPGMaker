#!/usr/bin/env python3
"""Generator for hunter_gate forest ecosystem micro-batch hg05_b22 (4 sprites, <= 480 lines)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b22/pieces"


def cfield(x: int, y: int, scale: int = 3, seed: int = 1) -> float:
    """Coherent 3-4px block field in [-0.5, 0.5] (zero 1px noise)."""
    return (h32((x + (y // scale) % 2) // scale, y // scale, seed) % 1000) / 1000.0 - 0.5


def clean_orphans(cv: MaterialCanvas, passes: int = 2) -> None:
    """Absorb isolated 1px tone speckles into contiguous >=2-3px clusters."""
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


def sculpt_lobe(
    cv: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    *,
    sel_rim: int | None = 1,
    open_sunlit: bool = True,
    crevice_top: bool = False,
) -> None:
    """Sculpt one 3/4 elliptical clay lobe with 45-deg top-left lighting and sel-out."""
    t_deep, t_lo, t_hi, t_bright = tones
    vals: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 2))):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
            dx, dy = (x + 0.5 - cx) / max(rx, 0.01), (y + 0.5 - cy) / max(ry, 0.01)
            d = dx * dx + dy * dy + 0.06 * math.sin(dx * 2.3 + dy * 1.7)
            if d <= 1.0:
                vals[(x, y)] = (dx, dy, d)

    pts = set(vals.keys())
    for (x, y), (dx, dy, d) in vals.items():
        lit = (-0.58 * dx - 0.72 * dy) * 0.78 + math.sqrt(max(0.0, 1.0 - min(1.0, d))) * 0.36
        cv.P(x, y, mat, t_bright if lit > 0.44 else t_hi if lit > 0.04 else t_lo if lit > -0.34 else t_deep)

    if crevice_top:
        for (x, y), (_, dy, _) in vals.items():
            if (x, y - 1) not in pts and dy < -0.15 and (g := cv.get(x, y - 1)) is not None and g[0] != "ink":
                cv.P(x, y - 1, g[0], max(0, g[1] - 2))

    if sel_rim is not None:
        for (x, y), (dx, dy, _) in vals.items():
            if any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                if not (open_sunlit and (dx + dy * 1.15) < 0.12):
                    cur = cv.get(x, y)
                    cv.P(x, y, mat, min(cur[1] if cur else t_lo, sel_rim))


def paint_limb(cv: MaterialCanvas, pts: list[tuple[float, float, float]], mat: str, tones: tuple[int, int, int, int]) -> None:
    """Chunky 2-8px tapered 3D cylinder trunk/bough/root/twig (lit, mid, shd, dark)."""
    lit_t, mid_t, shd_t, dark_t = tones
    samples: list[tuple[float, float, float]] = []
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.8))
        for k in range(steps + 1):
            u = k / steps
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u))

    hit: dict[tuple[int, int], tuple[float, float]] = {}
    for cx, cy, r in samples:
        ir = int(math.ceil(r)) + 1
        for py in range(max(0, int(cy) - ir), min(cv.h, int(cy) + ir + 1)):
            for px in range(max(0, int(cx) - ir), min(cv.w, int(cx) + ir + 1)):
                dx, dy = (px + 0.5 - cx) / max(0.75, r), (py + 0.5 - cy) / max(0.75, r)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0 and ((px, py) not in hit or d2 < hit[(px, py)][0]):
                    hit[(px, py)] = (d2, dx * 0.78 + dy * 0.42)

    for (px, py), (_, side) in hit.items():
        on_br = (px + 1, py) not in hit or (px, py + 1) not in hit
        on_tl = (px - 1, py) not in hit and (px, py - 1) not in hit
        t = dark_t if (on_br and side > 0.08) else lit_t if (side < -0.25 or on_tl) else mid_t if side < 0.28 else shd_t
        cv.P(px, py, mat, t)


def sculpt_stone_34(
    cv: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, mat: str = "kuro",
    *, top_t: int = 4, front_t: int = 2, rim_t: int = 0, seed: int = 1,
) -> None:
    """Chunky 3/4 slate stone with clear 35-45% horizontal top plane, bevel, and shaded front."""
    for dy in range(top_h):
        ins = 1 if (dy == 0 and w >= 5) else 0
        for dx in range(ins, w - ins):
            _, tt = tex_cluster(x + dx, y + dy, mat, top_t, s=seed, scale=3, amt=0.26)
            cv.P(x + dx, y + dy, mat, tt)
    if w >= 4:
        cv.HL(x + 1, y + top_h - 1, w - 2, mat, min(cv.ramp_len(mat) - 1, top_t + 1))
    for dy in range(front_h):
        ins = 1 if (dy == front_h - 1 and w >= 6) else 0
        for dx in range(ins, w - ins):
            t = front_t + (1 if dx < w // 3 else 0 if dx < (2 * w) // 3 else -1)
            cv.P(x + dx, y + top_h + dy, mat, rim_t if dy == front_h - 1 else max(0, t))
    for dy in range(1, top_h + front_h - 1):
        cv.P(x + w - 1, y + dy, mat, rim_t)


def paint_canopy_lobe(
    cv: MaterialCanvas, subballs: list[tuple[float, float, float, float]], mat: str, tones: tuple[int, int, int, int],
    *, tip_mat: str | None = None, tip_tones: tuple[int, int, int] | None = None, seed: int = 0,
) -> None:
    """Multi-clump 3D foliage mass (keyaki cluster grammar) with open sunlit sel-out crowns."""
    xs, ys = [b[0] for b in subballs], [b[1] for b in subballs]
    mrx, mry = max(b[2] for b in subballs) + 3, max(b[3] for b in subballs) + 3
    cx_all, cy_all = sum(xs) / len(xs), sum(ys) / len(ys)
    sx = max(5.0, (max(xs) - min(xs)) * 0.5 + mrx * 0.72)
    sy = max(4.2, (max(ys) - min(ys)) * 0.5 + mry * 0.72)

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
                mask[(x, y)] = (nx, ny, math.sqrt(max(0.05, 1.0 - min(0.95, best_d * 0.78))))

    pts = set(mask.keys())
    for x, y in pts:
        for ox, oy in ((0, 1), (0, 2), (1, 1)):
            if (x + ox, y + oy) not in pts and (prev := cv.get(x + ox, y + oy)) is not None and prev[0] != "ink":
                cv.P(x + ox, y + oy, prev[0], max(0, prev[1] - (2 if oy == 1 else 1)))

    c_shd, c_mid, c_lit, c_hi = tones
    for (x, y), (nx, ny, nz) in mask.items():
        cl3 = cfield(x, y, scale=3, seed=seed + 41)
        lit = (-0.62 * nx - 0.76 * ny) + nz * 0.28 + cl3 * 0.50
        up_out, lf_out = (x, y - 1) not in pts, (x - 1, y) not in pts
        dn_out, rt_out = (x, y + 1) not in pts, (x + 1, y) not in pts
        is_tip = tip_mat is not None and tip_tones is not None and ((-0.52 * nx - 0.78 * ny) + cl3 * 0.48 > 0.28)
        if dn_out and not up_out and (ny > 0.12 or nx > 0.22):
            cv.P(x, y, mat, 0 if ny > 0.46 else c_shd)
        elif rt_out and ny > 0.02 and not up_out:
            cv.P(x, y, mat, c_shd)
        elif (up_out or lf_out) and (nx + ny < 0.18):
            cv.P(x, y, tip_mat, tip_tones[2] if lit > 0.68 else tip_tones[1]) if (is_tip and tip_mat and tip_tones) else cv.P(x, y, mat, c_hi if lit > 0.62 else c_lit)
        elif is_tip and tip_mat and tip_tones:
            cv.P(x, y, tip_mat, tip_tones[2] if lit > 0.72 else tip_tones[1] if lit > 0.30 else tip_tones[0])
        else:
            cv.P(x, y, mat, c_hi if lit > 0.66 else c_lit if lit > 0.20 else c_mid if lit > -0.22 else c_shd)


def add_contact_shadow(cv: MaterialCanvas, y_min: int) -> None:
    """Grounded 2px opaque foot_shadow strictly beneath grounded base pixels."""
    for x, y in [(x, y) for y in range(y_min, cv.h - 2) for x in range(cv.w) if cv.on(x, y) and not cv.on(x, y + 1)]:
        cv.foot_shadow(x, y + 1, 1, h=2, mat="ink", t=0)


def build_ruin_warn_post(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-ruin-warn-post (32x32): Moss-draped 3/4 steel warning signpost & broken barrier bar in ferns."""
    cv = MaterialCanvas(32, 32, ramps)
    sculpt_lobe(cv, 19.0, 20.5, 5.2, 3.8, "foliage", (0, 1, 3, 4), sel_rim=0)
    sculpt_stone_34(cv, 19, 22, 8, 3, 3, "kuro", seed=14)

    cv.box3(5, 19, 9, top=3, front=5, mat="concrete", tt=4, ft=2, seed=7)
    cv.R(6, 26, 7, 2, "pavement", 1)
    cv.post(8, 12, 20, "steel", w=4, t=4)
    cv.box3(11, 15, 5, top=2, front=3, mat="steel", tt=5, ft=3, seed=19)

    # Broken 3/4 striped steel barrier bar slanting down-right into ferns (4px thick)
    for k in range(14):
        bx, by = 14 + k, 16 + (k * 7) // 13
        st = (k // 3) % 2 == 0
        m_bar = "orange" if st else "coolwhite"
        cv.P(bx, by, m_bar, 5)
        cv.P(bx, by + 1, m_bar, 4 if st else 3)
        cv.P(bx, by + 2, "orange" if st else "steel", 2)
        cv.P(bx, by + 3, "kuro", 1)
    cv.R(26, 23, 2, 2, "steel", 2)

    # 3/4 steel warning signboard (3/4 top cap + dark display face + amber/cyan gate warning)
    cv.box3(3, 3, 13, top=3, front=8, mat="steel", tt=5, ft=3, seed=23)
    cv.R(4, 7, 11, 6, "kuro", 1)
    cv.R(5, 8, 9, 2, "orange", 4)
    cv.R(5, 8, 4, 1, "orange", 5)
    cv.R(6, 10, 3, 2, "glass", 6)
    cv.R(9, 10, 4, 2, "blue", 4)

    sculpt_lobe(cv, 6.2, 4.2, 3.4, 2.2, "moss", (1, 3, 4, 5), sel_rim=None)
    cv.R(4, 6, 3, 2, "moss", 3)
    sculpt_lobe(cv, 7.0, 19.5, 3.2, 2.0, "teal", (1, 3, 4, 5), sel_rim=None)

    for pts, fm, ft in (
        ([(15, 27), (13, 23), (10, 21)], "foliage", (5, 4, 2, 0)),
        ([(17, 27), (18, 22), (16, 18)], "teal", (5, 4, 2, 1)),
        ([(20, 27), (22, 22), (25, 19)], "foliage", (6, 4, 2, 0)),
        ([(22, 28), (26, 24), (29, 22)], "teal", (5, 3, 2, 0)),
        ([(6, 27), (4, 24), (2, 22)], "foliage", (5, 4, 2, 1)),
    ):
        paint_limb(cv, [(x, y, 1.35) for x, y in pts], fm, ft)

    clean_orphans(cv, 1)
    add_contact_shadow(cv, 24)
    return cv


def build_fauna_silk_cocoon(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fauna-silk-cocoon (48x48): 3/4 dead dungeon trunk in thick coolwhite webs & pale-blue cocoon."""
    cv = MaterialCanvas(48, 48, ramps)
    sculpt_stone_34(cv, 8, 36, 12, 4, 4, "kuro", seed=31)
    sculpt_stone_34(cv, 20, 37, 14, 3, 4, "stone", seed=47)

    # Thick draped coolwhite silk webbing hammocks spanning trunk fork
    cv.poly(
        [(18, 14), (37, 14), (34, 25), (20, 27)],
        lambda x, y: tex_cluster(x, y, "coolwhite", 2 if (x + y) % 5 < 2 else 3, s=5, scale=3, amt=0.32),
    )
    cv.poly([(19, 28), (32, 29), (28, 37), (18, 35)], lambda x, y: tex_cluster(x, y, "coolwhite", 2, s=9, scale=3, amt=0.30))

    # Gnarled dead dungeon trunk, broken left branch, overarching right bough & roots
    paint_limb(cv, [(7, 42, 1.8), (13, 38, 2.8), (17, 34, 3.8)], "darkwood", (4, 3, 1, 0))
    paint_limb(cv, [(30, 42, 1.8), (23, 38, 2.7), (18, 34, 3.6)], "darkwood", (4, 2, 1, 0))
    paint_limb(cv, [(17, 36, 4.4), (16, 25, 4.0), (15, 15, 3.5), (13, 9, 2.8)], "wood", (5, 3, 2, 0))
    paint_limb(cv, [(15, 22, 2.3), (9, 18, 1.7), (6, 19, 1.4)], "wood", (5, 3, 2, 0))
    paint_limb(cv, [(17, 17, 3.2), (25, 12, 2.8), (34, 12, 2.4), (41, 16, 1.8)], "wood", (5, 4, 2, 0))
    paint_limb(cv, [(19, 25, 2.2), (25, 22, 1.6)], "darkwood", (4, 3, 1, 0))

    # 3/4 snapped pale-cedar top plane on dead snag + bark crevices
    sculpt_lobe(cv, 13.0, 8.2, 3.2, 1.8, "cedar", (2, 4, 5, 6), sel_rim=None)
    cv.VL(16, 20, 14, "darkwood", 0)
    cv.VL(18, 24, 11, "darkwood", 1)

    # Chunky 2-3px coolwhite silk suspension cables & cradle strands
    for wpts in (
        [(15, 12), (23, 14), (31, 16)],
        [(31, 13), (31, 18)],
        [(36, 13), (33, 18)],
        [(9, 19), (13, 23), (15, 26)],
        [(18, 32), (25, 33), (30, 33)],
    ):
        paint_limb(cv, [(x, y, 1.25) for x, y in wpts], "coolwhite", (5, 4, 2, 1))

    sculpt_lobe(cv, 19.5, 20.5, 2.8, 3.4, "coolwhite", (1, 3, 4, 5), sel_rim=1)

    # Suspended pale-blue monster cocoon (12x18 ribbed spindle with luminous cyan core)
    sculpt_lobe(cv, 31.5, 26.0, 5.8, 8.8, "blue", (1, 2, 4, 5), sel_rim=1)
    sculpt_lobe(cv, 30.8, 23.5, 4.6, 6.2, "glass", (2, 4, 5, 6), sel_rim=None)
    for ry, rw in ((18, 6), (22, 9), (27, 10), (31, 7)):
        rx0 = 31 - rw // 2
        cv.HL(rx0, ry, rw, "coolwhite", 5)
        cv.HL(rx0 + 1, ry + 1, rw - 1, "coolwhite", 3)
        cv.P(rx0 + rw - 1, ry + 1, "tile", 2)
    cv.R(29, 24, 4, 3, "glass", 6)
    cv.R(31, 25, 3, 2, "teal", 5)

    sculpt_lobe(cv, 11.0, 36.5, 3.4, 2.0, "moss", (1, 3, 4, 5), sel_rim=None)
    sculpt_lobe(cv, 28.0, 37.5, 3.2, 1.8, "teal", (1, 3, 4, 5), sel_rim=None)
    clean_orphans(cv, 1)
    add_contact_shadow(cv, 38)
    return cv


def build_fauna_hornet_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fauna-hornet-tree (48x64): 3/4 gnarled tree with tiered hexagonal teal-and-amber crystal hive."""
    cv = MaterialCanvas(48, 64, ramps)

    # Connected 3/4 root-and-slate base + amber mana-honey drip pool beneath hive
    sculpt_stone_34(cv, 7, 52, 12, 3, 4, "kuro", seed=61)
    sculpt_stone_34(cv, 24, 53, 13, 3, 4, "kuro", seed=73)
    cv.R(29, 53, 5, 2, "orange", 4)
    cv.R(30, 53, 3, 1, "orange", 5)

    paint_canopy_lobe(cv, [(13, 17, 9.5, 7.5), (24, 14, 10.0, 7.5)], "foliage", (0, 1, 2, 3), seed=11)
    paint_canopy_lobe(cv, [(34, 17, 9.0, 7.0)], "foliage", (0, 1, 2, 3), seed=19)

    # Gnarled trunk, buttress roots gripping both stones, and thick right bough
    paint_limb(cv, [(8, 57, 2.0), (14, 53, 3.0), (18, 48, 4.0)], "darkwood", (4, 3, 1, 0))
    paint_limb(cv, [(28, 57, 1.9), (22, 53, 3.0), (19, 48, 3.8)], "darkwood", (4, 2, 1, 0))
    paint_limb(cv, [(18, 50, 4.4), (17, 39, 4.1), (18, 27, 3.8)], "wood", (5, 3, 2, 0))
    paint_limb(cv, [(19, 28, 3.2), (29, 26, 2.9), (39, 27, 2.3)], "wood", (5, 4, 2, 0))
    cv.VL(18, 33, 15, "darkwood", 1)
    cv.VL(20, 35, 13, "darkwood", 0)
    sculpt_lobe(cv, 10.5, 52.5, 3.2, 2.0, "moss", (1, 3, 4, 5), sel_rim=None)

    paint_canopy_lobe(cv, [(10, 21, 7.2, 5.8), (18, 21, 7.5, 5.5)], "foliage", (1, 2, 4, 5), seed=29)
    paint_canopy_lobe(cv, [(34, 20, 8.2, 5.8), (40, 22, 5.8, 4.8)], "foliage", (1, 2, 3, 5), seed=37)
    paint_canopy_lobe(cv, [(13, 12, 8.5, 6.5), (23, 10, 9.2, 6.8)], "foliage", (2, 3, 5, 6), tip_mat="teal", tip_tones=(3, 4, 5), seed=43)
    paint_canopy_lobe(cv, [(31, 13, 7.8, 5.8)], "foliage", (1, 3, 4, 6), tip_mat="teal", tip_tones=(3, 4, 5), seed=53)

    # Heavy 3-tiered hexagonal teal-and-amber crystal hive hanging from thick right bough
    cv.R(31, 27, 4, 3, "cha", 3)
    cv.VL(31, 27, 3, "orange", 4)
    for tx, ty, tw, top_h, wall_h in ((27, 29, 11, 2, 4), (24, 34, 17, 3, 6), (26, 42, 13, 2, 5)):
        f1, f2 = tw // 3, (2 * tw) // 3
        for dy in range(top_h):
            ins = 2 if dy == 0 else 1
            for dx in range(ins, tw - ins):
                m_top = "glass" if dx < f1 else "teal"
                t_top = 6 if (dx < f1 and dy == top_h - 1) else 5 if dx < f2 else 3
                cv.P(tx + dx, ty + dy, m_top, t_top)
        for dy in range(wall_h):
            ins = 1 if dy == wall_h - 1 else 0
            for dx in range(ins, tw - ins):
                t = 4 if dx < f1 else 3 if dx < f2 else 1
                if dy == 0:
                    t = max(1, t - 1)
                if dx == tw - 1 - ins or dy == wall_h - 1:
                    t = min(t, 1)
                cv.P(tx + dx, ty + top_h + dy, "teal", t)

    cv.R(30, 48, 5, 2, "teal", 2)
    cv.R(31, 48, 2, 2, "glass", 5)
    cv.R(31, 50, 3, 1, "teal", 1)
    cv.R(22, 37, 3, 2, "glass", 6)
    cv.R(40, 38, 3, 2, "teal", 2)

    for cx, cy in ((29, 31), (33, 31), (26, 38), (31, 38), (36, 38), (28, 44), (33, 44)):
        cv.HL(cx, cy, 3, "cha", 1)
        cv.R(cx, cy + 1, 3, 2, "orange", 4)
        cv.P(cx, cy + 1, "orange", 5)
        cv.P(cx + 2, cy + 2, "orange", 2)

    clean_orphans(cv, 1)
    add_contact_shadow(cv, 54)
    return cv


def paint_monster_egg(cv: MaterialCanvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Chunky 3D dark-armored monster egg with open sunlit crown & 2px glowing cyan mana veins."""
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dy = (y + 0.5 - cy) / ry
            taper = 1.0 - 0.22 * (-dy) if dy < 0 else 1.0 + 0.06 * dy
            dx = (x + 0.5 - cx) / max(1.0, rx * taper)
            if (d := dx * dx + dy * dy) <= 1.0:
                pts[(x, y)] = (dx, dy, d)

    mask = set(pts.keys())
    for (x, y), (dx, dy, d) in pts.items():
        lit = (-0.60 * dx - 0.72 * dy) * 0.78 + math.sqrt(max(0.0, 1.0 - d)) * 0.35
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and (dx + dy * 1.1) > 0.12:
            cv.P(x, y, "navy", 0 if dy > 0.30 else 1)
        elif lit > 0.54:
            cv.P(x, y, "tile", 5)
        elif lit > 0.16:
            cv.P(x, y, "tile", 3)
        elif lit > -0.22:
            cv.P(x, y, "navy", 2)
        else:
            cv.P(x, y, "navy", 1)

    ix, iy = int(round(cx)), int(round(cy))
    for vx, vy, vm, vt in (
        (ix - 2, iy - 2, "glass", 6),
        (ix - 1, iy - 1, "glass", 6),
        (ix - 1, iy, "teal", 5),
        (ix, iy + 1, "teal", 4),
        (ix + 1, iy - 1, "glass", 5),
    ):
        for ox in (0, 1):
            if (vx + ox, vy) in mask:
                cv.P(vx + ox, vy, vm, vt if ox == 0 else max(4, vt - 1))


def build_fauna_boss_eggs(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fauna-boss-eggs (32x32, formClass=B): 3/4 twig-and-moss nest with 3 cyan-veined monster eggs."""
    cv = MaterialCanvas(32, 32, ramps)
    paint_limb(cv, [(5, 19, 2.2), (9, 14, 2.4), (16, 12, 2.5), (23, 14, 2.4), (27, 19, 2.2)], "darkwood", (5, 3, 2, 0))
    sculpt_lobe(cv, 9.0, 14.2, 3.6, 2.2, "moss", (1, 3, 4, 5), sel_rim=None)
    sculpt_lobe(cv, 22.5, 14.5, 3.4, 2.2, "foliage", (1, 2, 4, 5), sel_rim=1)

    sculpt_lobe(cv, 16.0, 18.5, 9.5, 4.8, "darkwood", (0, 0, 1, 2), sel_rim=0, open_sunlit=False)
    cv.R(11, 17, 10, 4, "teal", 1)

    paint_monster_egg(cv, 15.2, 11.8, 4.8, 6.2)
    paint_monster_egg(cv, 21.4, 14.8, 4.3, 5.2)
    paint_monster_egg(cv, 10.0, 15.2, 4.4, 5.3)

    sculpt_stone_34(cv, 22, 21, 7, 3, 3, "kuro", seed=81)
    paint_limb(cv, [(4, 20, 2.2), (8, 24, 2.6), (16, 26, 2.8), (23, 24, 2.5), (27, 20, 2.0)], "wood", (5, 4, 2, 0))
    paint_limb(cv, [(6, 23, 2.0), (13, 22, 2.2), (21, 23, 2.1)], "cedar", (5, 3, 2, 1))
    paint_limb(cv, [(9, 26, 1.8), (17, 24, 2.0), (24, 26, 1.7)], "darkwood", (4, 3, 1, 0))

    sculpt_lobe(cv, 6.8, 22.0, 3.6, 2.4, "moss", (1, 3, 4, 5), sel_rim=None)
    sculpt_lobe(cv, 15.8, 25.2, 4.0, 2.2, "foliage", (1, 2, 4, 5), sel_rim=1)
    sculpt_lobe(cv, 24.5, 21.5, 3.0, 1.9, "teal", (1, 3, 4, 5), sel_rim=None)

    clean_orphans(cv, 1)
    add_contact_shadow(cv, 24)
    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "hg-w05-ruin-warn-post": build_ruin_warn_post,
        "hg-w05-fauna-silk-cocoon": build_fauna_silk_cocoon,
        "hg-w05-fauna-hornet-tree": build_fauna_hornet_tree,
        "hg-w05-fauna-boss-eggs": build_fauna_boss_eggs,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
