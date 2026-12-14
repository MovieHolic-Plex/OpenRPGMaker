#!/usr/bin/env python3
"""SN05 Batch sn05_b07 generator (5 Snow North camp craft, frost lantern, glowing fungi & frosted web snag).

Sprites:
  1. sn-w05-craft-nordic-campfire (32x32, 2x2, formClass=B) — vivid orange/yellow flame animation hooks
  2. sn-w05-ruin-frost-lantern    (32x48, 2x3, formClass=B) — vivid orange/yellow flame animation hooks
  3. sn-w05-fungi-aurora-glow     (32x32, 2x2, formClass=A) — bright teal/blue cap animation hooks
  4. sn-w05-fauna-icicle-web-snag (32x32, 2x2, formClass=B) — bright coolwhite web animation hooks
  5. sn-w05-craft-sled-woodpile   (48x32, 3x2, formClass=B)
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


def thick_branch(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 4,
    mid_t: int = 2,
    shd_t: int = 0,
) -> None:
    for i in range(len(pts) - 1):
        x0, y0, w0 = pts[i]
        x1, y1, w1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + 1):
            u = k / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            r = w * 0.52
            ir = int(math.ceil(r))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r + 0.15:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        bias = -0.65 * dx - 0.75 * dy
                        if bias > 0.25:
                            c.P(px, py, mat_lit, lit_t)
                        elif bias > -0.35:
                            c.P(px, py, mat_mid, mid_t)
                        else:
                            c.P(px, py, mat_shd, shd_t)


def sculpt_rock_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    sec_mat: str | None = None,
    tt: int = 5,
    ft: int = 3,
    seed: int = 1,
) -> None:
    smat = sec_mat or mat
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset = 2 if (dy in (0, top_h - 1) and w >= 9) else (1 if dy in (0, top_h - 1) else 0)
        rw = max(2, w - inset * 2)
        for dx in range(rw):
            px, py = x + inset + dx, y + dy
            bx, by = (px + seed) // 3, (py + seed) // 2
            m_use = smat if (h32(bx, by, seed + 5) % 4 == 0) else mat
            _, ct = tex_cluster(px, py, m_use, tt, s=seed + 11, scale=3, amt=0.35)
            if dx < rw * 0.35 and dy < top_h * 0.6:
                ct = min(c.ramp_len(m_use) - 1, ct + 1)
            elif dx > rw * 0.75:
                ct = max(1, ct - 1)
            c.P(px, py, m_use, ct)

    if w >= 6 and top_h >= 3:
        stamp_cluster(c, x + 2, y + 1, max(2, w // 3), 2, mat, hi)
    for dx in range(1, max(2, w - 2)):
        c.P(x + dx, y + top_h - 1, mat, hi if dx < (w * 2) // 3 else tt)

    for dy in range(front_h):
        inset_l = 1 if (dy >= front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - inset_l - inset_r)
        for dx in range(rw):
            px, py = x + inset_l + dx, y + top_h + dy
            fx = dx / max(1.0, float(rw - 1))
            bx, by = px // 3, py // 2
            m_use = smat if (h32(bx, by, seed + 29) % 4 == 0) else mat
            base_t = (ft + 1) if fx < 0.28 else (ft if fx < 0.65 else sh)
            if dy >= front_h - 2:
                base_t = max(0, base_t - 1)
            _, ct = tex_cluster(px, py, m_use, base_t, s=seed + 37, scale=3, amt=0.35)
            c.P(px, py, m_use, max(0, min(c.ramp_len(m_use) - 1, ct)))

    if front_h >= 2:
        for dx in range(1, max(2, w - 2)):
            c.P(x + dx, y + top_h, smat, sh if dx < w // 2 else dp)


def paint_snow_cap(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    lobes: tuple[tuple[int, int, int], ...],
    *,
    seed: int = 7,
) -> None:
    for dy in range(top_h):
        inset = 2 if (dy in (0, top_h - 1) and w >= 10) else (1 if dy in (0, top_h - 1) else 0)
        rw = max(2, w - inset * 2)
        for dx in range(rw):
            px, py = x + inset + dx, y + dy
            fx = dx / max(1.0, float(rw - 1))
            fy = dy / max(1.0, float(top_h - 1))
            bx, by = (px + seed) // 3, (py + seed) // 2
            jitter = ((h32(bx, by, seed + 19) % 3) - 1) * 0.16
            lit = (1.0 - fx) * 0.58 + (1.0 - fy) * 0.42 + jitter
            if lit > 0.74:
                c.P(px, py, "white", 6)
            elif lit > 0.56:
                c.P(px, py, "coolwhite", 5)
            elif lit > 0.36:
                c.P(px, py, "white", 4)
            else:
                c.P(px, py, "coolwhite", 3)

    for lx, lw, lh in lobes:
        for dy in range(lh):
            in_x = 1 if (dy == lh - 1 and lw >= 4) else 0
            for dx in range(in_x, max(in_x + 2, lw - in_x)):
                px, py = x + lx + dx, y + top_h - 1 + dy
                if dy == 0:
                    c.P(px, py, "coolwhite", 5 if dx < lw // 2 else 4)
                elif dy == lh - 1:
                    c.P(px, py, "coolwhite", 2)
                else:
                    c.P(px, py, "coolwhite", 4 if dx < lw // 2 else 3)
        for dx in range(lw):
            px, py = x + lx + dx, y + top_h - 1 + lh
            g = c.get(px, py)
            if g is not None and g[0] not in ("white", "coolwhite", "ink", "orange", "yellow", "teal", "blue"):
                c.P(px, py, g[0], max(0, min(1, g[1] - 2)))

    for dx in range(1, max(2, w - 1)):
        px, py = x + dx, y + top_h
        g_below = c.get(px, py)
        g_cur = c.get(px, py - 1)
        if g_cur and g_cur[0] in ("white", "coolwhite") and g_below and g_below[0] not in ("white", "coolwhite", "orange", "yellow", "teal", "blue"):
            c.P(px, py - 1, "coolwhite", 2)
            c.P(px, py, g_below[0], max(0, min(1, g_below[1] - 2)))


def paint_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 13) -> None:
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge_penumbra = dx < inset + 3 or dx >= w - inset - 3 or (dy == h - 1 and (dx // 4 + seed) % 2 == 0)
                tone = 1 if (edge_penumbra or ((dx + seed) // 5) % 3 == 0) else 0
                c.P(px, py, "ink", tone)


def polish_craft(c: MaterialCanvas, *, protect_mats: set[str] | None = None) -> None:
    prot = protect_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in prot or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink" or cur[0] in prot:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if dn_e:
                c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, 1))
            elif (up_e or lf_e) and mat in ("white", "coolwhite") and tone >= c.ramp_len(mat) - 1:
                if x > c.w * 0.62 or y > c.h * 0.55:
                    c.P(x, y, "coolwhite", 3)

    for step_seed in range(6):
        opaque = sum(1 for y in range(c.h) for x in range(c.w) if c.on(x, y))
        if opaque == 0:
            break
        budget = max(6, int(opaque * 0.036))
        changed = False
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(0, c.h - 1, 2):
            for x in range(0, c.w - 2, 3):
                g0 = snap[y][x]
                if g0 is None or g0[0] == "ink":
                    continue
                same = 0
                for yy in range(max(0, y - 2), min(c.h, y + 4)):
                    for xx in range(max(0, x - 2), min(c.w, x + 5)):
                        if snap[yy][xx] == g0:
                            same += 1
                if same > budget:
                    mat, tone = g0
                    n = c.ramp_len(mat)
                    nt = tone - 1 if tone > 1 else min(n - 1, tone + 1)
                    if (x // 3 + y // 2 + step_seed) % 2 == 0:
                        for dy in range(2):
                            for dx in range(2):
                                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] == g0:
                                    c.P(x + dx, y + dy, mat, nt)
                                    changed = True
        if not changed:
            break


def build_craft_nordic_campfire(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-craft-nordic-campfire (32x32): 3/4 stone-ringed taiga campfire melting a ring in the snow."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Outer melted snow bank ring + thawed damp dark earth moat (3/4 oval centered at 16, 20)
    for y in range(10, 29):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.8
            ny = (y - 19.5) / 8.8
            d = math.sqrt(nx * nx + ny * ny)
            if d > 1.03:
                continue
            bx, by = x // 3, y // 2
            v = h32(bx, by, 17) % 3
            if d > 0.78:
                # Melted snow rim bank around the firepit
                sun = (x < 18 and y < 21)
                c.P(x, y, "white" if (sun and v == 0) else "coolwhite", 5 if sun else (4 if v == 1 else 3))
            elif d > 0.62:
                # Thawed dark earth & slush ring melted by radiant heat
                c.P(x, y, "soil" if v != 0 else "darkwood", 2 if x < 16 else 1)
            else:
                # Inner ash & glowing charcoal bed
                c.P(x, y, "darkwood" if v == 0 else "brick", 1 if d > 0.35 else 3)

    # 2. 3/4 Stone hearth cobbles (rear stones first, then logs & fire, then front stones!)
    rear_stones = [(8, 11, 6, 3, 2), (14, 10, 6, 3, 2), (20, 12, 6, 3, 2)]
    for sx, sy, sw, st_h, sf_h in rear_stones:
        sculpt_rock_lobe(c, sx, sy, sw, st_h, sf_h, "stone", sec_mat="ibushi", tt=4, ft=2, seed=sx + sy)
        # Warm orange firelight rim on inward stone edge
        c.HL(sx + 1, sy + st_h + sf_h - 1, max(2, sw - 2), "aka", 4)

    # Crossed charred birch/pine firewood billets & glowing red-orange embers
    thick_branch(c, [(8, 22, 3), (16, 18, 4), (23, 15, 3)], "cha", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_branch(c, [(9, 15, 3), (16, 18, 4), (23, 22, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    stamp_cluster(c, 12, 17, 8, 5, "red", 3)
    stamp_cluster(c, 13, 18, 6, 3, "red", 4)

    # 3. Flickering multi-tongued orange-gold campfire flames (vivid orange/yellow animation hooks!)
    # Outer deep orange flame body
    stamp_cluster(c, 11, 11, 10, 8, "orange", 3)
    stamp_cluster(c, 10, 13, 5, 5, "orange", 4)
    stamp_cluster(c, 17, 12, 5, 6, "orange", 3)
    # Tall central & flanking flame tongues (>=2px chunky curls, zero 1px sparks)
    c.R(14, 5, 3, 4, "orange", 4)
    c.R(13, 8, 5, 6, "orange", 4)
    c.R(11, 10, 3, 4, "orange", 5)
    c.R(18, 9, 3, 4, "orange", 4)
    # Bright golden-orange & blazing yellow inner flame core!
    c.R(13, 10, 5, 6, "orange", 5)
    c.R(14, 8, 2, 3, "orange", 5)
    c.R(14, 12, 4, 4, "yellow", 5)
    c.R(13, 14, 5, 3, "yellow", 4)

    # 4. Front 3/4 stone ring cobbles overlapping the ember pit
    front_stones = [(4, 16, 6, 3, 3), (22, 16, 6, 3, 3), (8, 21, 7, 3, 3), (17, 21, 7, 3, 3)]
    for sx, sy, sw, st_h, sf_h in front_stones:
        sculpt_rock_lobe(c, sx, sy, sw, st_h, sf_h, "ibushi", sec_mat="kuro", tt=4, ft=2, seed=sx * 3)
        c.HL(sx + 1, sy, max(2, sw - 2), "aka", 5)

    polish_craft(c, protect_mats={"orange", "yellow", "red"})
    paint_foot_shadow(c, 5, 28, 22, h=2, seed=19)
    return c


def build_ruin_frost_lantern(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-ruin-frost-lantern (32x48): 3/4 stacked slate trail cairn housing a warm glowing amber oil lantern."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Stacked 3/4 cold-slate cairn pedestal (3 stepped dry-stone tiers, y=27..43)
    sculpt_rock_lobe(c, 5, 35, 22, 4, 5, "pavement", sec_mat="kuro", tt=4, ft=2, seed=11)
    sculpt_rock_lobe(c, 6, 30, 20, 4, 4, "ibushi", sec_mat="pavement", tt=4, ft=2, seed=23)
    sculpt_rock_lobe(c, 7, 26, 18, 4, 3, "stone", sec_mat="ibushi", tt=5, ft=3, seed=37)
    # Warm amber lantern glow spilling onto the stone sill at y=26..28!
    c.R(12, 26, 8, 2, "aka", 5)
    c.R(13, 26, 6, 2, "orange", 4)

    # 2. Mid-tier 3/4 stone lantern chamber (x=8..23, y=14..26)
    # Left lit slate pillar (x=8..11), right shaded slate pillar (x=20..23), dark rear wall
    sculpt_rock_lobe(c, 8, 14, 4, 3, 10, "stone", sec_mat="ibushi", tt=4, ft=3, seed=43)
    sculpt_rock_lobe(c, 20, 14, 4, 3, 10, "kuro", sec_mat="pavement", tt=3, ft=1, seed=53)
    c.R(12, 15, 8, 11, "steel", 1)
    # Forged iron lantern frame bars & warm glowing amber oil flame inside!
    c.R(12, 15, 8, 2, "steel", 2)
    c.R(12, 24, 8, 2, "steel", 2)
    # Glowing amber-orange & yellow flame chamber (vivid orange/yellow animation hooks!)
    c.R(13, 17, 6, 7, "orange", 3)
    c.R(13, 18, 6, 5, "orange", 4)
    c.R(14, 18, 4, 5, "orange", 5)
    c.R(15, 19, 2, 3, "yellow", 5)
    c.R(14, 20, 4, 2, "yellow", 4)

    # 3. Overhanging 3/4 pitched slate capstone roof + finial stone (x=5..26, y=5..15)
    sculpt_rock_lobe(c, 5, 8, 22, 5, 3, "ibushi", sec_mat="kuro", tt=5, ft=2, seed=67)
    sculpt_rock_lobe(c, 11, 5, 10, 3, 2, "stone", sec_mat="ibushi", tt=5, ft=3, seed=79)

    # Thick sculpted snow cap crowning the cairn roof & base ledges
    paint_snow_cap(c, 6, 4, 20, 6, lobes=((1, 6, 3), (8, 6, 3), (15, 4, 2)), seed=83)
    paint_snow_cap(c, 5, 33, 7, 3, lobes=((1, 4, 2),), seed=91)
    paint_snow_cap(c, 20, 34, 7, 3, lobes=((2, 4, 2),), seed=97)

    polish_craft(c, protect_mats={"orange", "yellow", "aka"})
    paint_foot_shadow(c, 5, 43, 22, h=2, seed=31)
    return c


def draw_glow_shroom(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    stem_h: int,
    *,
    tilt: int = 0,
    seed: int = 1,
) -> None:
    """Paint a 3/4 bioluminescent aurora-cyan mushroom (curved stalk + glowing teal/blue cap)."""
    # Pale cyan-lit curved stalk + under-cap gill shadow
    for dy in range(stem_h):
        sx = cx + int(round(tilt * (dy / max(1.0, float(stem_h)))))
        py = cy + ry - 1 + dy
        c.P(sx - 1, py, "cream" if dy > 1 else "teal", 5 if dy > 1 else 3)
        c.P(sx, py, "glass", 5 if dy > 1 else 2)
        if rx >= 5:
            c.P(sx + 1, py, "blue", 3 if dy > 1 else 1)

    # Plump 3/4 domed bioluminescent cyan-and-blue cap (bright teal/blue animation hooks!)
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
            if nx * nx + ny * ny <= 1.05:
                px, py = cx + dx, cy + dy
                lit = -0.55 * nx - 0.70 * ny
                if ny > 0.55:
                    c.P(px, py, "blue", 2 if nx > 0 else 3)
                elif lit > 0.35:
                    c.P(px, py, "teal", 5)
                elif lit > -0.10:
                    c.P(px, py, "teal", 4)
                elif lit > -0.45:
                    c.P(px, py, "blue", 4)
                else:
                    c.P(px, py, "blue", 3)

    # Crisp >=2x2 glowing aurora spots on cap crown
    if rx >= 4:
        c.R(cx - rx // 2, cy - ry // 2, 2, 2, "coolwhite", 5)
        c.R(cx + 1, cy - 1, 2, 2, "teal", 5)


def build_fungi_aurora_glow(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-fungi-aurora-glow (32x32): 3/4 bioluminescent cyan-and-blue frost mushrooms beneath a snow overhang."""
    c = MaterialCanvas(32, 32, ramps)

    # Asymmetric organic 3/4 snowy nurse-boulder & gnarled root alcove (no boxy frame!)
    sculpt_rock_lobe(c, 4, 6, 17, 6, 13, "kuro", sec_mat="ibushi", tt=4, ft=2, seed=13)
    sculpt_rock_lobe(c, 17, 10, 12, 5, 12, "ibushi", sec_mat="darkwood", tt=4, ft=1, seed=27)
    thick_branch(c, [(6, 15, 4), (4, 21, 4), (5, 26, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_branch(c, [(25, 16, 4), (27, 22, 4), (26, 26, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0)

    # Recessed dark hollow pocket under the asymmetric overhang so bioluminescent caps blaze!
    stamp_cluster(c, 7, 12, 17, 12, "darkwood", 0)
    stamp_cluster(c, 7, 22, 18, 5, "moss", 2)
    stamp_cluster(c, 9, 23, 14, 3, "teal", 2)
    c.R(11, 24, 9, 2, "teal", 3)

    # Asymmetric stepped 3/4 snow cushions crowning upper-left rock & lower-right shoulder
    paint_snow_cap(c, 4, 3, 17, 6, lobes=((1, 6, 4), (9, 6, 3)), seed=29)
    paint_snow_cap(c, 18, 8, 11, 5, lobes=((2, 5, 3),), seed=37)

    # 4 tiered 3/4 bioluminescent cyan-and-blue frost mushrooms tucked beneath the overhang!
    draw_glow_shroom(c, 10, 17, 4, 3, 7, tilt=-1, seed=41)
    draw_glow_shroom(c, 22, 19, 4, 3, 5, tilt=1, seed=53)
    draw_glow_shroom(c, 16, 14, 5, 4, 10, tilt=0, seed=67)
    draw_glow_shroom(c, 13, 21, 3, 2, 4, tilt=-1, seed=79)

    stamp_cluster(c, 4, 24, 6, 3, "coolwhite", 4)
    c.R(5, 24, 3, 2, "white", 5)

    polish_craft(c, protect_mats={"teal", "blue", "cream"})
    paint_foot_shadow(c, 4, 27, 24, h=2, seed=43)
    return c


def paint_web_segment(c: MaterialCanvas, x0: int, y0: int, x1: int, y1: int, mat: str, t: int) -> None:
    """Paint a frost-beaded 2px silk strand so spiderweb glints cleanly without 1px confetti."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for k in range(steps + 1):
        px = int(round(x0 + (x1 - x0) * k / steps))
        py = int(round(y0 + (y1 - y0) * k / steps))
        if not c.on(px, py):
            c.P(px, py, mat, t)
        if k % 2 == 0 and not c.on(px + 1, py):
            c.P(px + 1, py, "coolwhite", max(3, t - 1))


def build_fauna_icicle_web_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-fauna-icicle-web-snag (32x32): 3/4 forked snowy branch strung with a frost-beaded spiderweb."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Frosted spiderweb spun across the open Y-fork (painted first so branches cleanly anchor its ends!)
    # Hub at (16, 14): 6 radial frost-silk spokes + 2 polygonal frost-beaded rings in bright coolwhite/glass!
    hub_x, hub_y = 16, 14
    spokes = [(8, 8), (24, 8), (7, 15), (25, 15), (11, 21), (21, 21)]
    for sx, sy in spokes:
        paint_web_segment(c, hub_x, hub_y, sx, sy, "coolwhite", 4)
    # Outer & inner concentric frost-silk rings
    outer_ring = [(10, 9), (16, 8), (22, 9), (23, 15), (20, 20), (12, 20), (9, 15), (10, 9)]
    for i in range(len(outer_ring) - 1):
        paint_web_segment(c, outer_ring[i][0], outer_ring[i][1], outer_ring[i + 1][0], outer_ring[i + 1][1], "coolwhite", 5)
    inner_ring = [(13, 11), (19, 11), (20, 15), (18, 17), (14, 17), (12, 15), (13, 11)]
    for i in range(len(inner_ring) - 1):
        paint_web_segment(c, inner_ring[i][0], inner_ring[i][1], inner_ring[i + 1][0], inner_ring[i + 1][1], "glass", 5)
    # Glinting winter-sun frost dew beads (>=2x2 clusters in coolwhite 5 & white 6)
    for bx, by in ((15, 13), (12, 10), (20, 10), (10, 15), (21, 15)):
        c.R(bx, by, 2, 2, "white" if bx <= 16 else "coolwhite", 6 if bx <= 16 else 5)

    # 2. Gnarled 3/4 forked taiga deadwood snag & mossy snow base
    stamp_cluster(c, 5, 23, 22, 4, "moss", 3)
    thick_branch(c, [(16, 26, 6), (16, 20, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_branch(c, [(15, 21, 5), (9, 15, 4), (5, 7, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_branch(c, [(17, 21, 5), (23, 15, 4), (27, 8, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_branch(c, [(13, 24, 4), (7, 26, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_branch(c, [(19, 24, 4), (25, 26, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Sculpted snow caps perched atop the forked branch tips & root base + 2px hanging icicles
    paint_snow_cap(c, 3, 4, 8, 4, lobes=((1, 4, 2),), seed=17)
    paint_snow_cap(c, 22, 5, 8, 4, lobes=((2, 4, 2),), seed=29)
    paint_snow_cap(c, 6, 24, 9, 3, lobes=((2, 4, 2),), seed=41)
    # Small blue-white icicles hanging beneath left & right boughs
    c.R(6, 11, 2, 5, "glass", 5)
    c.R(7, 13, 1, 3, "blue", 4)
    c.R(25, 12, 2, 5, "glass", 4)
    c.R(26, 14, 1, 3, "blue", 3)

    polish_craft(c, protect_mats={"coolwhite", "white", "glass", "blue"})
    paint_foot_shadow(c, 5, 27, 22, h=2, seed=53)
    return c


def build_craft_sled_woodpile(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-craft-sled-woodpile (48x32): 3/4 stacked split birch firewood under snow tarp beside chopping block."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Left/Center: Timber runner skids & 3/4 stacked split birch firewood pile (x=3..31, y=6..27)
    c.R(4, 25, 27, 2, "darkwood", 1)
    c.R(5, 25, 7, 2, "wood", 3)
    c.R(22, 25, 7, 2, "wood", 2)

    # Side 3/4 depth of birch logs extending left-back (x=3..10, y=12..25)
    for y in range(12, 25):
        row_idx = (y - 12) // 3
        for x in range(4, 11):
            is_seam = ((y - 12) % 3 == 2)
            if is_seam:
                c.P(x, y, "wood", 1)
            else:
                notch = ((x + row_idx * 2) % 5 == 0)
                c.P(x, y, "darkwood" if notch else "cream", 2 if notch else (5 if x < 8 else 4))

    # Front face of stacked split birch log ends (x=10..30, y=13..25): round cream bark + warm golden cha heartwood!
    log_centers = [
        (12, 23), (16, 23), (20, 23), (24, 23), (28, 23),
        (14, 19), (18, 19), (22, 19), (26, 19),
        (13, 15), (17, 15), (21, 15), (25, 15),
    ]
    c.R(10, 13, 21, 12, "darkwood", 1)
    for idx, (lx, ly) in enumerate(log_centers):
        c.R(lx - 1, ly - 1, 3, 3, "cha" if idx % 2 == 0 else "floorwood", 5 if lx < 22 else 4)
        c.P(lx - 1, ly - 1, "cream", 6)
        c.P(lx + 1, ly + 1, "wood", 2)

    # Weathered Nordic blue-slate canvas tarpaulin draped across 3/4 top & hanging flaps +thick snow blanket!
    for y in range(9, 15):
        for x in range(4, 31):
            _, ct = tex_cluster(x, y, "tile", 3 if x < 20 else 2, s=37, scale=2, amt=0.35)
            c.P(x, y, "tile", max(1, ct))
    # Hanging triangular tarp corner flaps & rope tie-down
    stamp_cluster(c, 8, 13, 5, 5, "tile", 3)
    stamp_cluster(c, 26, 13, 5, 5, "tile", 2)
    c.R(10, 17, 2, 7, "straw", 3)
    paint_snow_cap(c, 4, 5, 27, 7, lobes=((2, 6, 3), (10, 7, 3), (19, 6, 3)), seed=61)

    # 2. Right: Stout 3/4 timber chopping block + embedded forged splitting axe (x=33..45, y=8..27)
    # Vertical bark cylinder (x=33..44, y=16..27)
    for y in range(16, 27):
        for x in range(33, 45):
            fx = (x - 33) / 11.0
            furrow = (x // 2 + y // 4) % 2
            if fx < 0.30:
                c.P(x, y, "cedar" if furrow == 0 else "wood", 4)
            elif fx < 0.70:
                c.P(x, y, "wood", 3 if furrow == 0 else 2)
            else:
                c.P(x, y, "darkwood", 1)
    # 3/4 horizontal heartwood chopping top (cx=38.5, cy=16, rx=5.5, ry=3)
    for dy in range(-3, 4):
        for dx in range(-5, 7):
            if (dx / 5.6) ** 2 + (dy / 3.1) ** 2 <= 1.0:
                c.P(38 + dx, 16 + dy, "cha" if (dx + dy) < 1 else "floorwood", 6 if dx < 0 else 4)
    # Small snow dust crescent on back-left rim of chopping block
    c.R(33, 13, 5, 2, "coolwhite", 5)
    c.R(34, 13, 3, 1, "white", 6)

    # Forged steel bearded axe wedged into chopping block top + angled ash handle!
    c.R(37, 11, 4, 5, "steel", 4)
    c.R(37, 11, 2, 4, "steel", 6)
    c.R(40, 12, 2, 4, "steel", 2)
    thick_branch(c, [(39, 12, 2), (43, 8, 2), (45, 6, 2)], "cha", "cedar", "wood", lit_t=6, mid_t=4, shd_t=2)

    polish_craft(c, protect_mats={"steel"})
    paint_foot_shadow(c, 4, 27, 41, h=2, seed=73)
    return c


TARGETS = (
    ("sn-w05-craft-nordic-campfire", build_craft_nordic_campfire),
    ("sn-w05-ruin-frost-lantern", build_ruin_frost_lantern),
    ("sn-w05-fungi-aurora-glow", build_fungi_aurora_glow),
    ("sn-w05-fauna-icicle-web-snag", build_fauna_icicle_web_snag),
    ("sn-w05-craft-sled-woodpile", build_craft_sled_woodpile),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in TARGETS:
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
