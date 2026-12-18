#!/usr/bin/env python3
"""BD_ECO micro-batch bd_eco_b53 generator (OPRN v5 + Derek Yu v3.1 craft).

Target:
  - bd-eco-elder-sakura-queen (96x96 px = 6x6 tiles, 버들 천년 산벚꽃 여왕목)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b53/pieces"


def paint_tuft(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    t: int,
    shape: int = 0,
) -> None:
    """Paint a crisp 2-7px stepped pixel blossom/leaf/moss tuft (zero 1px noise, zero smooth circles)."""
    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            elif w >= 4 and h == 2:
                if dy == 0 and dx == w - 1 and shape % 2 == 0:
                    continue
                if dy == 1 and dx == 0 and shape % 2 == 1:
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_cherry_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "red_cedar",
    lit_bias: int = 0,
    dark_right: bool = True,
    lenticels: bool = True,
) -> None:
    """Sculpt a 3D 45-deg top-left lit ancient cherry bark cylinder with horizontal lenticel bands."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.6), 2)
        for s in range(steps + 1):
            u = s / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0 = int(math.floor(cx - rad))
            ix1 = int(math.ceil(cx + rad))
            iy0 = int(math.floor(cy - rad * 0.65))
            iy1 = int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(1.0, rad)
                    ny = (py - cy) / max(0.8, rad * 0.7)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    ridge = ((py // 4) + (px // 3)) % 3
                    if rel < 0.22:
                        tone = 4 + lit_bias
                    elif rel < 0.46:
                        tone = (5 if ridge == 0 and rad >= 4.5 else 4) + lit_bias
                    elif rel < 0.68:
                        tone = (3 if ridge != 2 else 2) + lit_bias
                    elif rel < 0.86:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1
                    # Cohesive 3-4px horizontal mountain-cherry lenticel dashes (no 1px speckles)
                    if lenticels and rad >= 3.8 and 0.22 <= rel <= 0.62:
                        band_y = py % 7
                        band_x = (px + (py // 7) * 3) % 6
                        if band_y == 0 and band_x in (1, 2, 3):
                            tone = min(5, tone + 1)
                        elif band_y == 3 and band_x in (2, 3, 4) and rel > 0.40:
                            tone = max(1, tone - 1)
                    mc.P(px, py, mat, max(0, min(6, tone)))


def sculpt_sakura_tier(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
    cream_crest: bool = True,
) -> None:
    """Sculpt a sweeping 3/4 Keyaki-tuft sakura blossom tier with pink-and-cream sunlit shelves.

    Built strictly from overlapping notched polygonal tuft blocks (zero radial blob() domes,
    zero dark top-left outline rings, and zero 1px random confetti).
    """
    blocks = [
        (0, 0, rx * 2 - 8, ry * 2 - 4),
        (0, 1, rx * 2 - 4, ry * 2 - 8),
        (-rx // 2 + 2, -ry // 2 + 2, rx - 2, ry - 1),
        (rx // 2 - 2, -ry // 2 + 2, rx - 3, ry - 1),
        (-rx // 2 + 1, ry // 2 - 1, rx - 1, ry - 2),
        (rx // 2 - 1, ry // 2 - 1, rx - 2, ry - 2),
        (-rx + 3, 1, 6, max(4, ry - 2)),
        (rx - 3, 1, 6, max(4, ry - 2)),
        (-3, -ry + 2, max(6, rx - 3), 4),
        (3, -ry + 3, max(5, rx - 4), 4),
        (-1, ry - 2, max(6, rx - 2), 4),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        jy = ((seed + idx * 3) % 2) if idx >= 6 else 0
        bx = cx + ox + jx - bw // 2
        by = cy + oy + jy - bh // 2
        for dy in range(max(3, bh)):
            for dx in range(max(4, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                if bw >= 8 and (dy == 0 or dy == bh - 1) and (dx == 1 or dx == bw - 2):
                    continue
                px, py = bx + dx, by + dy
                if 3 <= px < mc.w - 3 and 3 <= py < mc.h - 3:
                    lobe_pts.add((px, py))

    if not lobe_pts:
        return

    # Cast 1-2px deep inter-tier crevice shadow onto earlier background blossom tiers
    if crevice_top:
        for (px, py) in lobe_pts:
            for ox, oy, drop_hi, drop_lo in ((0, -1, 1, 2), (0, -2, 1, 1), (-1, 0, 1, 1)):
                if (px + ox, py + oy) not in lobe_pts and mc.on(px + ox, py + oy):
                    if oy == 0 and py <= cy - 1:
                        continue
                    g = mc.get(px + ox, py + oy)
                    if g and g[0] in ("cherry_pink", "birch_cream"):
                        base_t = 5 if g[0] == "birch_cream" else g[1]
                        drop = drop_hi if base_t >= 4 else drop_lo
                        mc.P(px + ox, py + oy, "cherry_pink", max(1, base_t - drop))

    # Quantized 45-deg top-left stepped blossom planes across cherry_pink[0..5]
    for (px, py) in lobe_pts:
        qx = (px // 3) * 3 + 1
        qy = (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 3)) % 3
        shelf = (jag - 1) * 0.16
        score = -0.56 * nx - 0.82 * ny + shelf
        if score > 0.54:
            t = 5 if sun_crown else 4
        elif score > 0.16:
            t = 4
        elif score > -0.20:
            t = 3
        elif score > -0.56:
            t = 2
        else:
            t = 1
        _, ct = tex_cluster(px, py, "cherry_pink", t + tone_shift, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in lobe_pts
        is_rt = (px + 1, py) not in lobe_pts
        is_top = (px, py - 1) not in lobe_pts
        is_lf = (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.28) or (is_rt and nx > 0.36 and ny > -0.05):
            tone = 0 if (ny > 0.60 or (nx > 0.60 and ny > 0.24)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.22:
            # Strict sel-out: sunlit top-left blossom rims stay bright pink, never dark-ringed
            tone = max(tone, 4 if sun_crown else 3)
        mc.P(px, py, "cherry_pink", tone)

    # Foreground stepped 4-7px Keyaki petal tuft shelves
    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 7, 3, min(5, 5 + tone_shift)),
        (-1, -ry // 2, 7, 3, min(5, 5 + tone_shift)),
        (rx // 3, -ry // 2 + 2, 6, 3, max(3, min(5, 4 + tone_shift))),
        (-rx // 2 - 1, 0, 6, 3, max(3, min(5, 4 + tone_shift))),
        (2, -1, 7, 3, max(3, min(5, 4 + tone_shift))),
        (-3, 3, 6, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 1, 2, 6, 3, max(1, min(3, 2 + tone_shift))),
        (1, ry // 2 + 1, 7, 3, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, "cherry_pink", tt, shape=seed + idx)
            if 2 <= tt <= 4 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 5, 2, "cherry_pink", max(1, tt - 1), shape=idx)

    # Warm cream blossom crest tufts on sunlit upper-left shelves (pink-and-cream sakura tiers)
    if sun_crown and cream_crest and tone_shift >= 0:
        cream_tufts = [
            (-rx // 2 + 3, -ry // 2 + 1, 5, 2, 6),
            (-1, -ry // 2 + 1, 6, 2, 6),
            (-rx // 3, -ry // 4, 5, 2, 5),
        ]
        for idx, (ox, oy, tw, th, ct) in enumerate(cream_tufts):
            tx, ty = cx + ox, cy + oy
            if (tx, ty) in lobe_pts and (tx, ty + 1) in lobe_pts:
                paint_tuft(mc, tx, ty, tw, th, "birch_cream", ct, shape=seed + idx)


def draw_trunk_shimenawa(mc: MaterialCanvas) -> None:
    """Wrap a 3D braided sacred shimenawa rope, crimson ribbon knot, and white shide around trunk waist."""
    # Find actual opaque trunk span at y=58..61 so rope hugs the bark cylinder tightly without overhang
    xs = [x for x in range(34, 55) if mc.on(x, 59)]
    x_min = min(xs) if xs else 37
    x_max = max(xs) if xs else 50
    span = max(1, x_max - x_min)
    for idx, px in enumerate(range(x_min, x_max + 1)):
        dip = int(round(2.0 * math.sin((idx / float(span)) * math.pi)))
        y_top = 57 + dip
        braid = (idx // 2) % 3
        rel = idx / float(span)
        if rel < 0.25:
            t_hi, t_lo = 6, 4
        elif rel < 0.72:
            t_hi, t_lo = (5, 4) if braid != 2 else (4, 3)
        else:
            t_hi, t_lo = (3, 2) if braid == 0 else (2, 1)
        mc.P(px, y_top, "birch_cream", t_hi)
        mc.P(px, y_top + 1, "birch_cream", t_lo)
        mc.P(px, y_top + 2, "ginkgo_gold", max(1, min(4, t_lo - 1)))
        if mc.on(px, y_top + 3):
            mc.P(px, y_top + 3, "red_cedar", 0)

    # Crimson sacred festival ribbon knot & trailing streamers on sunlit left-front waist
    kx = x_min + 2
    mc.R(kx, 58, 3, 2, "maple_crimson", 5)
    mc.R(kx + 2, 59, 3, 2, "maple_crimson", 4)
    mc.R(kx + 1, 60, 2, 2, "maple_crimson", 2)
    mc.R(kx - 1, 60, 2, 3, "maple_crimson", 5)
    mc.R(kx - 1, 63, 2, 4, "maple_crimson", 4)
    mc.R(kx + 2, 62, 2, 3, "maple_crimson", 4)
    mc.R(kx + 3, 65, 2, 3, "maple_crimson", 3)

    # Two crisp 2px stepped white paper shide (紙垂) zigzags hanging cleanly against the dark bark
    for sx, sy, shade_shift in ((kx + 6, 62, 0), (x_max - 3, 61, -1)):
        hi, lo = 6 + shade_shift, 4 + shade_shift
        mc.R(sx, sy, 2, 2, "roman_marble", hi)
        mc.R(sx + 1, sy + 2, 2, 2, "roman_marble", lo)
        mc.R(sx, sy + 4, 2, 2, "roman_marble", hi)


def draw_root_stone_shrine(mc: MaterialCanvas) -> None:
    """Sculpt a true 3/4 wayside stone shrine (hokora) at the right root bay (30-45%+ top planes)."""
    # 1. Stepped 3/4 stone base plinth (x=58..81, y=83..90)
    # Visible 3/4 sunlit horizontal top terrace plane (y=83..85, 3px deep)
    for py in range(83, 86):
        for px in range(59, 81):
            base_t = 5 if (px < 69 and py < 85) else (4 if px < 76 else 3)
            _, ct = tex_cluster(px, py, "slate_stone", base_t, s=31, scale=3, amt=0.22)
            mc.P(px, py, "slate_stone", max(3, min(5, ct)))
    # Crisp 1px front bevel highlight lip along top terrace front edge (y=85)
    for px in range(58, 81):
        mc.P(px, 85, "slate_stone", 5 if px < 71 else 4)
    # Shaded vertical stone plinth front riser (y=86..89, 4px tall)
    for py in range(86, 90):
        for px in range(58, 82):
            if px == 81 or py == 89:
                t = 0
            elif px < 67:
                t = 2
            elif px < 76:
                t = 1 if py >= 88 else 2
            else:
                t = 1
            # Carved stone block vertical mortar joints
            if px in (65, 74) and 86 <= py <= 88:
                t = max(0, t - 1)
            mc.P(px, py, "slate_stone", t)

    # 2. Shrine sanctuary body & dark offering niche (x=61..78, y=74..83)
    for py in range(74, 84):
        for px in range(61, 79):
            if px <= 64:
                t = 5 if px <= 62 else 4
                mc.P(px, py, "roman_marble", t)
            elif px >= 74:
                t = 0 if px == 78 else (2 if px <= 76 else 1)
                mc.P(px, py, "roman_marble", t)
            else:
                # Deep recessed sacred chamber niche
                mc.P(px, py, "red_cedar", 0)

    # 3/4 carved stone offering sill inside niche (y=82..83) + golden sacred vessel/bell
    mc.R(65, 82, 9, 1, "roman_marble", 5)
    mc.R(65, 83, 9, 1, "roman_marble", 3)
    mc.R(68, 78, 3, 2, "ginkgo_gold", 5)
    mc.R(68, 80, 3, 2, "ginkgo_gold", 3)
    mc.P(70, 80, "ginkgo_gold", 2)

    # 3. Overhanging 3/4 hipped stone roof (x=57..82, y=64..73) — unmistakable 7px 3/4 top roof plane!
    # Stone ridge beam & carved finial end-caps (y=64..65)
    mc.R(63, 64, 13, 1, "roman_marble", 6)
    mc.R(62, 65, 15, 1, "slate_stone", 5)
    mc.R(62, 63, 2, 2, "roman_marble", 6)
    mc.R(75, 63, 2, 2, "slate_stone", 4)

    # Receding 3/4 top roof slope (y=66..70, widening down toward front eaves)
    for dy, py in enumerate(range(66, 71)):
        x_left = 60 - (dy + 1) // 2
        x_right = 78 + (dy + 1) // 2
        for px in range(x_left, x_right + 1):
            rel = (px - x_left) / max(1.0, float(x_right - x_left))
            if rel < 0.34:
                base_t = 5
            elif rel < 0.72:
                base_t = 4
            else:
                base_t = 3
            # Clean 3-4px wide carved stone roof-slab channels
            if px in (64, 69, 74) and py >= 67:
                base_t = max(2, base_t - 1)
            mc.P(px, py, "slate_stone", base_t)

    # Front roof overhang bevel lip (y=71) & shaded eaves fascia (y=72..73) + cast shadow (y=74)
    for px in range(57, 82):
        mc.P(px, 71, "slate_stone", 5 if px < 68 else (4 if px < 76 else 3))
        mc.P(px, 72, "slate_stone", 2 if px < 70 else (1 if px < 79 else 0))
        mc.P(px, 73, "slate_stone", 1 if px < 72 else 0)
    for px in range(61, 79):
        mc.P(px, 74, "slate_stone", 0)

    # Mossy corner pad & fallen sakura petal drift resting flat on the 3/4 roof top plane
    paint_tuft(mc, 76, 69, 5, 2, "moss_olive", 3, shape=1)
    paint_tuft(mc, 75, 68, 3, 2, "moss_olive", 4, shape=0)
    paint_tuft(mc, 63, 68, 4, 2, "cherry_pink", 4, shape=2)
    mc.R(62, 68, 2, 1, "cherry_pink", 5)

    # Miniature crimson shrine ribbon cord & two tiny white paper shide under the shrine eaves
    mc.R(62, 74, 14, 1, "maple_crimson", 4)
    mc.R(67, 74, 4, 2, "maple_crimson", 5)
    mc.R(63, 75, 2, 3, "roman_marble", 6)
    mc.R(74, 75, 2, 3, "roman_marble", 5)


def fill_tiny_pinholes(mc: MaterialCanvas, y_limit: int = 86) -> None:
    """Close accidental 1px interior transparent pinholes surrounded by opaque pixels."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(y_limit, mc.h - 1)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in nbs if g is not None]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Eliminate any accidental 1px single-tone confetti while preserving >=2px crisp clusters."""
    protected = {"maple_crimson", "roman_marble", "ginkgo_gold"}
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None or cur[0] in protected:
                    continue
                nbs: list[tuple[str, int]] = []
                same = 0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    g = mc.get(x + ox, y + oy)
                    if g is not None:
                        nbs.append(g)
                        if g == cur:
                            same += 1
                if same == 0 and len(nbs) >= 3:
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_elder_sakura_queen(ramps: PaletteRamps) -> MaterialCanvas:
    """96x96 monumental 3/4 ancient sakura queen tree with pink-and-cream tiers & shimenawa root shrine."""
    mc = MaterialCanvas(96, 96, ramps)

    # 1. Deep shaded back-canopy blossom tiers behind the ancient gnarled boughs
    sculpt_sakura_tier(mc, 35, 29, 16, 9, seed=7, tone_shift=-1, sun_crown=False, cream_crest=False)
    sculpt_sakura_tier(mc, 57, 28, 16, 9, seed=13, tone_shift=-1, sun_crown=False, cream_crest=False)
    sculpt_sakura_tier(mc, 19, 38, 12, 7, seed=19, tone_shift=-1, crevice_top=True, sun_crown=False, cream_crest=False)
    sculpt_sakura_tier(mc, 75, 41, 13, 7, seed=23, tone_shift=-1, crevice_top=True, sun_crown=False, cream_crest=False)

    # 2. Y-staggered back roots & colossal gnarled 3/4 cherry trunk + sweeping structural limbs
    draw_cherry_limb(mc, [(39, 77, 3.6), (29, 81, 2.8), (20, 83, 1.9)], lit_bias=0, lenticels=False)
    draw_cherry_limb(mc, [(50, 77, 3.5), (57, 81, 2.7), (63, 83, 1.9)], lit_bias=-1, lenticels=False)

    # Colossal S-curved 1000-year cherry trunk (waist x~37..52, ~16px wide cylinder)
    draw_cherry_limb(
        mc,
        [
            (45, 85, 8.2),
            (44, 75, 7.6),
            (43, 64, 7.2),
            (44, 53, 7.0),
            (45, 44, 6.6),
        ],
    )

    # Five monumental sweeping boughs feeding the asymmetric blossom tiers
    draw_cherry_limb(mc, [(40, 50, 4.6), (29, 43, 3.7), (18, 37, 2.8), (11, 34, 2.0)])
    draw_cherry_limb(mc, [(42, 45, 4.8), (34, 33, 3.9), (26, 21, 2.9)])
    draw_cherry_limb(mc, [(45, 43, 4.6), (45, 30, 3.7), (44, 17, 2.8)])
    draw_cherry_limb(mc, [(48, 46, 4.5), (58, 34, 3.6), (67, 23, 2.7)], lit_bias=-1)
    draw_cherry_limb(mc, [(49, 51, 4.4), (62, 44, 3.6), (74, 40, 2.8), (83, 39, 2.0)], lit_bias=-1)

    # Foreground splayed root buttresses staggered lower in Y (y=80..91)
    draw_cherry_limb(mc, [(40, 80, 4.6), (30, 86, 3.5), (21, 89, 2.5), (15, 90, 1.7)], lenticels=False)
    draw_cherry_limb(mc, [(43, 82, 4.5), (39, 88, 3.4), (35, 91, 2.2)], lenticels=False)
    draw_cherry_limb(mc, [(48, 81, 4.2), (52, 87, 3.2), (55, 90, 2.1)], lit_bias=-1, lenticels=False)

    # Ancient bark furrow & shadowed heartwood hollow nestled below the shimenawa
    mc.R(44, 68, 3, 6, "red_cedar", 0)
    mc.R(42, 67, 2, 6, "red_cedar", 4)
    mc.R(47, 69, 2, 5, "red_cedar", 1)
    mc.R(44, 47, 3, 4, "red_cedar", 0)

    # 3. Sacred braided shimenawa, crimson ribbon streamers & white shide around trunk waist
    draw_trunk_shimenawa(mc)

    # 4. Sweeping multi-tiered foreground pink-and-cream sakura blossom crown (8 stepped tiers)
    sculpt_sakura_tier(mc, 66, 20, 16, 9, seed=31, crevice_top=True, sun_crown=True, cream_crest=True)
    sculpt_sakura_tier(mc, 78, 34, 13, 8, seed=37, crevice_top=True, sun_crown=True, cream_crest=False)
    sculpt_sakura_tier(mc, 61, 32, 13, 8, seed=43, crevice_top=True, sun_crown=True, cream_crest=True)
    sculpt_sakura_tier(mc, 43, 13, 18, 9, seed=53, crevice_top=True, sun_crown=True, cream_crest=True)
    sculpt_sakura_tier(mc, 24, 19, 15, 9, seed=61, crevice_top=True, sun_crown=True, cream_crest=True)
    sculpt_sakura_tier(mc, 16, 31, 12, 8, seed=67, crevice_top=True, sun_crown=True, cream_crest=True)
    sculpt_sakura_tier(mc, 32, 28, 13, 8, seed=73, crevice_top=True, sun_crown=True, cream_crest=True)
    sculpt_sakura_tier(mc, 48, 24, 14, 8, seed=79, crevice_top=True, sun_crown=True, cream_crest=True)

    # Graceful lower overhanging blossom bough clusters framing (not hiding) the great cherry fork
    sculpt_sakura_tier(mc, 25, 39, 9, 5, seed=83, crevice_top=True, sun_crown=True, cream_crest=False)
    sculpt_sakura_tier(mc, 72, 44, 10, 5, seed=89, tone_shift=-1, crevice_top=True, sun_crown=False, cream_crest=False)

    # Extra sunlit top-left pink & cream crown tufts ensuring razor-sharp stepped Keyaki silhouette
    for tx, ty, tw, th, mat, tt in (
        (38, 6, 6, 3, "birch_cream", 6),
        (44, 6, 6, 3, "cherry_pink", 5),
        (21, 13, 5, 3, "birch_cream", 6),
        (12, 26, 5, 3, "cherry_pink", 5),
        (62, 14, 6, 3, "cherry_pink", 5),
    ):
        paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=tx + ty)

    # 5. Wayside 3/4 stone shrine nestled in the front-right root bay + mossy root cushions & fallen petals
    draw_root_stone_shrine(mc)

    # Lush mossy cushions & flat 2:1 fallen sakura petal drifts across roots and shrine terrace
    for mx, my, mw, mh, mt in (
        (26, 87, 7, 3, 3),
        (25, 86, 5, 2, 4),
        (46, 88, 6, 3, 3),
        (56, 87, 5, 3, 2),
        (55, 86, 4, 2, 3),
    ):
        paint_tuft(mc, mx, my, mw, mh, "moss_olive", mt, shape=mx)

    for px_c, py_c, pw, pt in ((23, 89, 5, 4), (31, 90, 4, 5), (47, 90, 5, 4), (62, 84, 4, 5), (76, 84, 4, 4)):
        paint_tuft(mc, px_c, py_c, pw, 2, "cherry_pink", pt, shape=px_c)

    fill_tiny_pinholes(mc, y_limit=88)
    clean_isolated_speckles(mc)

    # Grounded 2px foot shadows anchoring splayed roots and 3/4 stone shrine plinth
    mc.foot_shadow(14, 90, 26, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(34, 91, 23, h=2, mat="red_cedar", t=0)
    mc.foot_shadow(58, 90, 24, h=2, mat="slate_stone", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_elder_sakura_queen(ramps)
    out_path = OUT_DIR / "bd-eco-elder-sakura-queen.png"
    canvas.save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
