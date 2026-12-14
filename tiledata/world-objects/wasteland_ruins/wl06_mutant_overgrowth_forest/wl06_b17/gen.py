#!/usr/bin/env python3
"""Generator for wasteland_ruins wl06_b17 (2 forest fauna/ecosystem sprites).

Implements OPRN v5 + Derek Yu v3.1 craft laws:
- Multi-lobed 3D clay volumes lit from 45-deg top-left
- Open sunlit top-left crowns (selective outlining, zero #000000)
- Contiguous 3-8px tone clusters (zero 1px salt-and-pepper confetti)
- Chunky 2-5px branches/ribs/roots and clear 35-40% 3/4 top planes
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b17/pieces"
)


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    hi_mat: str | None = None,
    tones: tuple[int, int, int, int] = (0, 1, 3, 5),
    seed: int = 1,
) -> None:
    """Sculpt a chunky 2-5px 3D cylindrical branch/root/rib along (x, y, radius) points."""
    crevice_t, shd_t, base_t, lit_t = tones
    hmat = hi_mat or mat
    painted: dict[tuple[int, int], tuple[float, float, float]] = {}
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for k in range(steps + 1):
            u = k / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ir = int(math.ceil(rad)) + 1
            for py in range(int(cy) - ir, int(cy) + ir + 1):
                for px in range(int(cx) - ir, int(cx) + ir + 1):
                    if 0 <= px < mc.w and 0 <= py < mc.h:
                        dx, dy = (px + 0.5) - cx, (py + 0.5) - cy
                        dist = math.hypot(dx, dy)
                        if dist <= rad:
                            nr = dist / max(rad, 0.35)
                            prev = painted.get((px, py))
                            if prev is None or nr < prev[2]:
                                painted[(px, py)] = (dx / max(rad, 0.35), dy / max(rad, 0.35), nr)

    for (px, py), (nx, ny, nr) in painted.items():
        dot = (-0.68 * nx) + (-0.73 * ny)
        _, ct = tex_cluster(px, py, mat, base_t, s=seed, scale=3, amt=0.25)
        delta = ct - base_t
        if dot > 0.36:
            mc.P(px, py, hmat, max(2, lit_t + (1 if dot > 0.74 and delta >= 0 else 0)))
        elif dot > -0.18:
            mc.P(px, py, mat, max(2, base_t + delta))
        elif dot > -0.58:
            mc.P(px, py, mat, max(1, shd_t + (1 if delta > 0 else 0)))
        else:
            mc.P(px, py, mat, crevice_t if nr > 0.70 else shd_t)


def draw_clay_lobe(
    mc: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    hi_mat: str | None = None,
    undercut: bool = True,
    seed: int = 3,
) -> None:
    """Sculpt one 3D clay lobe with 45-deg top-left lighting and open sunlit crown."""
    t_deep, t_shd, t_mid, t_lit = tones
    hmat = hi_mat or mat
    pts: set[tuple[int, int]] = set()
    for py in range(int(cy - ry - 1), int(cy + ry + 2)):
        for px in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= px < mc.w and 0 <= py < mc.h:
                nx = ((px + 0.5) - cx) / max(rx, 0.5)
                ny = ((py + 0.5) - cy) / max(ry, 0.5)
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    pts.add((px, py))
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    lit = (-0.62 * nx) + (-0.68 * ny) + 0.36 * nz
                    _, cl = tex_cluster(px, py, mat, 3, s=seed, scale=3, amt=0.24)
                    v = lit + (cl - 3) * 0.13
                    if v > 0.50:
                        mc.P(px, py, hmat, t_lit)
                    elif v > 0.05:
                        mc.P(px, py, mat, t_mid)
                    elif v > -0.35:
                        mc.P(px, py, mat, t_shd)
                    else:
                        mc.P(px, py, mat, t_deep)

    if undercut:
        for px, py in pts:
            nx = ((px + 0.5) - cx) / max(rx, 0.5)
            ny = ((py + 0.5) - cy) / max(ry, 0.5)
            if (((px, py + 1) not in pts) or ((px + 1, py) not in pts and nx > 0.22)) and (ny > 0.12 or nx > 0.32):
                mc.P(px, py, mat, t_deep)


def clean_and_selout(mc: MaterialCanvas) -> None:
    """Merge isolated 1px interior dots and apply Derek Yu v3.1 bottom-right selective outlining."""
    for _ in range(2):
        snap = [[mc.get(x, y) for x in range(mc.w)] for y in range(mc.h)]
        for y in range(1, mc.h - 1):
            for x in range(1, mc.w - 1):
                cur = snap[y][x]
                if cur is None:
                    continue
                nbrs = [snap[y - 1][x], snap[y + 1][x], snap[y][x - 1], snap[y][x + 1]]
                if all(n is not None and n != cur for n in nbrs):
                    counts: dict[tuple[str, int], int] = {}
                    for n in nbrs:
                        assert n is not None
                        counts[n] = counts.get(n, 0) + 1
                    best = max(counts.items(), key=lambda kv: kv[1])[0]
                    mc.P(x, y, best[0], best[1])

    snap = [[mc.get(x, y) for x in range(mc.w)] for y in range(mc.h)]
    for y in range(mc.h):
        for x in range(mc.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            mat, t = cur
            up_e = (y == 0) or (snap[y - 1][x] is None)
            lf_e = (x == 0) or (snap[y][x - 1] is None)
            dn_e = (y == mc.h - 1) or (snap[y + 1][x] is None)
            rt_e = (x == mc.w - 1) or (snap[y][x + 1] is None)
            if dn_e and not up_e:
                mc.P(x, y, mat, min(t, 1))
            elif rt_e and not lf_e and not up_e:
                mc.P(x, y, mat, min(t, 1 if mc.ramp_len(mat) >= 6 else 0))
            elif (up_e or lf_e) and not dn_e and not rt_e and t < 2:
                mc.P(x, y, mat, 2)


def build_mutant_hive(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-fauna-mutant-hive (48x64): 3/4 deadwood tree + rusted streetlamp arm + ribbed mutant wasp nest."""
    mc = MaterialCanvas(48, 64, ramps)

    # 1. Back roots + continuous 3px rusted streetlamp column & arched mast arm
    draw_limb(mc, [(13, 50, 2.0), (7, 53, 1.8), (4, 56, 1.5)], "wood", hi_mat="cedar", tones=(0, 1, 3, 5), seed=11)
    draw_limb(mc, [(19, 51, 2.2), (25, 55, 1.9), (30, 57, 1.5)], "wood", hi_mat="cedar", tones=(0, 1, 3, 4), seed=12)

    mc.cyl3(8, 53, 3, 1, 4, "steel", top_t=4, seed=14)
    mc.post(7, 15, 54, "steel", w=3, t=4)
    mc.R(8, 44, 2, 4, "cha", 3)
    mc.R(7, 24, 2, 4, "cha", 4)
    # Diagonal mast brace + curved streetlamp arm + 3/4 cobra-head lamp fixture
    draw_limb(mc, [(9, 20, 1.3), (17, 13, 1.3), (24, 9, 1.2)], "steel", tones=(0, 1, 3, 4), seed=17)
    draw_limb(
        mc,
        [(8, 16, 1.7), (12, 10, 1.7), (19, 7, 1.7), (28, 7, 1.6), (34, 9, 1.5)],
        "steel",
        tones=(1, 2, 4, 6),
        seed=19,
    )
    mc.R(17, 6, 3, 2, "cha", 4)
    mc.R(26, 7, 3, 2, "cha", 3)
    mc.box3(33, 8, 10, 3, 3, "steel", tt=5, ft=2, seed=21)
    mc.R(36, 8, 3, 2, "cha", 4)
    mc.R(35, 12, 6, 2, "glass", 4)
    mc.R(35, 12, 3, 2, "glass", 6)

    # 2. Gnarled 3/4 deadwood trunk & twisting branches wrapping over the streetlamp post
    draw_limb(
        mc,
        [(15, 57, 4.0), (15, 48, 3.6), (14, 38, 3.4), (15, 29, 3.2), (16, 21, 2.9)],
        "wood",
        hi_mat="cedar",
        tones=(0, 2, 3, 5),
        seed=23,
    )
    # Spiral deadwood bough clamping around the steel lamp post
    draw_limb(mc, [(6, 37, 2.0), (11, 34, 2.2), (16, 32, 2.1)], "wood", hi_mat="cedar", tones=(1, 2, 4, 6), seed=24)
    # Flared 3/4 front roots
    draw_limb(mc, [(13, 53, 2.5), (9, 57, 2.1), (6, 58, 1.6)], "wood", hi_mat="cedar", tones=(1, 2, 4, 6), seed=25)
    draw_limb(mc, [(16, 54, 2.6), (17, 58, 2.2), (20, 59, 1.7)], "wood", hi_mat="cedar", tones=(0, 1, 4, 5), seed=26)
    draw_limb(mc, [(18, 52, 2.2), (23, 56, 1.9), (26, 58, 1.5)], "wood", hi_mat="cedar", tones=(0, 1, 3, 5), seed=27)
    mc.VL(15, 41, 10, "darkwood", 1)
    mc.VL(14, 25, 6, "darkwood", 1)

    # Left gnarled deadwood forks & right heavy supporting bough
    draw_limb(mc, [(15, 24, 2.6), (9, 20, 2.2), (5, 16, 1.7), (4, 11, 1.3)], "wood", hi_mat="cedar", tones=(1, 2, 4, 6), seed=29)
    draw_limb(mc, [(11, 20, 1.8), (11, 13, 1.5), (12, 6, 1.3)], "wood", hi_mat="cedar", tones=(1, 2, 4, 6), seed=30)
    draw_limb(
        mc,
        [(16, 21, 2.9), (22, 17, 2.6), (29, 15, 2.4), (38, 16, 1.9), (44, 18, 1.4)],
        "wood",
        hi_mat="cedar",
        tones=(0, 2, 4, 6),
        seed=33,
    )
    draw_limb(mc, [(23, 16, 1.8), (26, 11, 1.4), (28, 5, 1.2)], "wood", hi_mat="cedar", tones=(1, 2, 4, 6), seed=34)

    # Organic mutant moss cushions & rounded shelf fungi on trunk/branches
    draw_clay_lobe(mc, 6.0, 19.5, 3.4, 2.4, "midori", tones=(2, 3, 5, 6), undercut=True, seed=41)
    draw_clay_lobe(mc, 9.2, 21.2, 3.0, 2.2, "midori", tones=(1, 3, 4, 6), undercut=True, seed=42)
    draw_clay_lobe(mc, 12.2, 29.0, 3.2, 2.0, "foliage", tones=(1, 3, 4, 6), undercut=True, seed=43)
    draw_clay_lobe(mc, 17.0, 45.5, 3.3, 2.0, "foliage", tones=(1, 2, 4, 5), undercut=True, seed=44)
    draw_clay_lobe(mc, 11.5, 51.0, 3.4, 2.2, "moss", tones=(1, 2, 4, 5), undercut=True, seed=45)

    # 3. HUGE Ribbed Paper-Clay Mutant Wasp Nest (x=19..43, y=13..50)
    # Sculpted bottom-to-top from 7 overlapping tiered paper-clay envelopes so each upper shell casts a 3/4 rib overhang!
    tiers = [
        # (cx, cy, rx, ry, mat, hi_mat, tones, undercut, seed)
        (31.0, 47.0, 4.4, 3.4, "yellow", "orange", (0, 1, 3, 4), True, 51),
        (31.0, 43.0, 6.8, 4.2, "orange", "yellow", (0, 2, 3, 4), True, 52),
        (31.2, 38.2, 8.8, 4.8, "yellow", "yellow", (0, 2, 3, 5), True, 53),
        (31.0, 33.0, 10.6, 5.2, "orange", "yellow", (0, 2, 4, 5), True, 54),
        (31.0, 27.6, 11.4, 5.4, "yellow", "yellow", (0, 2, 4, 5), True, 55),
        (30.8, 22.4, 10.4, 5.0, "orange", "yellow", (1, 2, 4, 5), True, 56),
        (30.5, 17.8, 8.2, 4.2, "yellow", "yellow", (2, 3, 4, 5), False, 57),
    ]
    for cx, cy, rx, ry, mat, hmat, tones, ucut, sd in tiers:
        draw_clay_lobe(mc, cx, cy, rx, ry, mat, hi_mat=hmat, tones=tones, undercut=ucut, seed=sd)
        # Reinforce sunlit left paper lobe & shaded right overhang per tier
        draw_clay_lobe(mc, cx - rx * 0.34, cy - 0.4, rx * 0.56, ry * 0.82, hmat, tones=(1, 3, 4, 5), undercut=ucut, seed=sd + 20)

    # Fibrous paper-clay collar straps binding hive onto streetlamp arm & upper bough
    draw_clay_lobe(mc, 28.5, 13.5, 4.0, 2.8, "yellow", tones=(2, 3, 4, 5), undercut=False, seed=61)
    draw_clay_lobe(mc, 33.8, 14.2, 3.6, 2.6, "orange", hi_mat="yellow", tones=(1, 2, 3, 4), undercut=False, seed=62)

    # Torn paper flap revealing glowing amber honeycomb cells on upper-right flank (x=32..37, y=20..24)
    mc.R(32, 20, 6, 4, "cha", 5)
    mc.R(33, 20, 4, 2, "aka", 6)
    mc.R(33, 22, 2, 2, "cha", 3)
    mc.R(36, 21, 2, 2, "cha", 2)

    # Asymmetric primary lower-front 3/4 brood entrance tunnel + golden resin lip & drip (x=26..32, y=36..43)
    mc.R(27, 36, 5, 4, "darkwood", 0)
    mc.R(28, 36, 3, 3, "ink", 0)
    mc.HL(27, 35, 5, "cha", 2)
    mc.HL(26, 40, 7, "aka", 6)
    mc.HL(27, 41, 5, "aka", 4)
    mc.R(29, 42, 2, 3, "cha", 6)

    # Secondary small side vent on upper-right tier (asymmetric, avoids face-like symmetry)
    mc.R(37, 28, 3, 3, "ink", 0)
    mc.HL(37, 31, 3, "aka", 5)

    # Two chunky 4x3 mutant wasps clinging to hive ribs
    mc.R(22, 28, 2, 2, "coolwhite", 5)
    mc.R(23, 30, 3, 2, "aka", 5)
    mc.R(24, 29, 2, 1, "ink", 1)
    mc.R(36, 35, 2, 2, "coolwhite", 4)
    mc.R(35, 37, 3, 2, "aka", 5)
    mc.R(35, 36, 2, 1, "ink", 1)

    # Fallen resin-comb chunk & mutant moss grounded beneath the hive plumb line
    draw_clay_lobe(mc, 31.5, 56.5, 3.8, 2.2, "cha", hi_mat="aka", tones=(1, 3, 5, 6), undercut=True, seed=71)
    draw_clay_lobe(mc, 27.5, 57.0, 2.8, 1.8, "midori", tones=(1, 2, 4, 5), undercut=True, seed=72)

    clean_and_selout(mc)
    mc.foot_shadow(5, 58, 31, h=2, mat="ink", t=0)
    return mc


def build_bone_nest(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-fauna-bone-nest (32x32): 3/4 circular nest woven from thick branches, scrap ribs, and spotted eggs."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back woven deadwood rim (darker bark tones so pale bone ribs & eggs pop!)
    draw_limb(mc, [(4, 14, 2.2), (9, 9, 2.3), (16, 8, 2.2)], "wood", hi_mat="cedar", tones=(0, 1, 3, 4), seed=101)
    draw_limb(mc, [(15, 8, 2.2), (22, 9, 2.3), (27, 14, 2.1)], "wood", tones=(0, 1, 2, 4), seed=102)

    # 2. Back protruding bleached bone ribs & rusted steel scrap ribs (chunky 2-3px curved cage prongs)
    draw_limb(mc, [(5, 13, 1.6), (4, 8, 1.5), (7, 5, 1.3)], "yellow", hi_mat="cream", tones=(1, 2, 4, 5), seed=105)
    draw_limb(mc, [(15, 9, 1.6), (15, 5, 1.5), (17, 3, 1.3)], "steel", tones=(1, 2, 4, 6), seed=106)
    mc.R(15, 6, 2, 2, "cha", 4)
    draw_limb(mc, [(25, 13, 1.6), (27, 8, 1.5), (25, 5, 1.3)], "steel", tones=(0, 1, 3, 5), seed=107)
    mc.R(26, 8, 2, 2, "aka", 4)

    # 3. Deep recessed 3/4 inner nest bowl hollow (38% top plane, dark moss/twigs contrasting eggs)
    for py in range(10, 21):
        for px in range(6, 26):
            nx = (px - 15.5) / 10.0
            ny = (py - 15.2) / 5.4
            if nx * nx + ny * ny <= 1.0:
                mat = "moss" if ((px // 3 + py // 3) % 3 == 0) else "darkwood"
                mc.P(px, py, mat, 1 if ny < 0.2 else 2)

    # 4. Three distinct, well-separated 3D spotted monster-bird eggs inside the dark bowl
    def paint_egg(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        mat: str,
        hi_mat: str,
        tones: tuple[int, int, int, int],
        spots: list[tuple[int, int, int, int, str, int]],
    ) -> None:
        draw_clay_lobe(mc, cx, cy, rx, ry, mat, hi_mat=hi_mat, tones=tones, undercut=True, seed=int(cx * 11))
        for sx, sy, sw, sh, smat, st in spots:
            for dy in range(sh):
                for dx in range(sw):
                    if mc.on(sx + dx, sy + dy):
                        mc.P(sx + dx, sy + dy, smat, st)

    # Egg 1 (back-left warm bone-ochre egg + dark teal blotch)
    paint_egg(10.5, 13.5, 3.2, 3.8, "yellow", "cream", (1, 2, 4, 5), [(9, 12, 2, 2, "teal", 2), (11, 15, 2, 2, "foliage", 2)])
    # Egg 2 (back-right mutant sage-green egg + rust-crimson blotches)
    paint_egg(20.5, 13.5, 3.2, 3.8, "midori", "midori", (1, 3, 5, 7), [(20, 11, 2, 2, "brick", 2), (21, 14, 2, 2, "brick", 1)])
    # Crisp dark separation crevice around front hero egg before painting it
    mc.R(12, 12, 7, 7, "darkwood", 1)
    # Egg 3 (front-center pale ash-cream hero egg + rust-plum & teal spots)
    paint_egg(15.5, 15.5, 3.4, 4.0, "cream", "white", (1, 2, 4, 6), [(14, 13, 2, 2, "rooftile", 2), (16, 16, 2, 2, "teal", 2)])

    # 5. Interlocking chunky front & side woven deadwood logs + front bone/scrap ribs
    draw_limb(mc, [(2, 19, 1.5), (5, 16, 2.1), (9, 20, 2.2), (14, 22, 2.0)], "wood", hi_mat="cedar", tones=(0, 1, 3, 5), seed=121)
    draw_limb(mc, [(29, 19, 1.5), (26, 16, 2.1), (22, 20, 2.2), (17, 22, 2.0)], "wood", tones=(0, 1, 2, 4), seed=122)
    draw_limb(mc, [(4, 23, 1.9), (10, 25, 2.2), (17, 25, 2.2)], "floorwood", tones=(0, 1, 3, 4), seed=123)
    draw_limb(mc, [(14, 25, 2.2), (21, 25, 2.2), (27, 23, 1.8)], "wood", tones=(0, 1, 2, 4), seed=124)
    draw_limb(mc, [(8, 19, 1.7), (14, 21, 1.9), (21, 20, 1.8)], "cedar", tones=(1, 2, 3, 5), seed=125)

    # Wedged oxidized teal/rust scrap metal plate on front-right weave + moss tuft on left
    mc.R(21, 21, 5, 3, "teal", 3)
    mc.HL(21, 21, 4, "teal", 5)
    mc.R(24, 22, 2, 2, "cha", 4)
    draw_clay_lobe(mc, 8.0, 21.0, 2.3, 1.7, "midori", tones=(1, 3, 4, 6), undercut=True, seed=127)

    # Front-left curved bleached bone rib & front-right curved steel scrap rib cradling the bowl
    draw_limb(mc, [(10, 25, 1.5), (6, 21, 1.6), (6, 16, 1.3)], "yellow", hi_mat="cream", tones=(1, 2, 4, 5), seed=131)
    draw_limb(mc, [(21, 25, 1.5), (25, 21, 1.6), (25, 16, 1.3)], "steel", tones=(0, 2, 4, 6), seed=132)

    clean_and_selout(mc)
    mc.foot_shadow(5, 27, 22, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for filename, builder in (
        ("wl-w06-fauna-mutant-hive.png", build_mutant_hive),
        ("wl-w06-fauna-bone-nest.png", build_bone_nest),
    ):
        canvas = builder(ramps)
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
