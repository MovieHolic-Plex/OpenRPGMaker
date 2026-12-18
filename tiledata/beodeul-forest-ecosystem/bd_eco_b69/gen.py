#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b69 generator (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b69/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-5px stepped pixel moss/ivy tuft (zero smooth radial circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 2:
                if dy == 0 and ((dx == 0 and shape % 2 == 0) or (dx == w - 1 and shape % 3 != 1)):
                    continue
                if dy == h - 1 and ((dx == w - 1 and w >= 4) or (dx == 0 and shape % 3 == 2 and h >= 3)):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def paint_moss_cluster(
    mc: MaterialCanvas, cx: int, cy: int, *, mat: str = "moss_olive", size: int = 1, seed: int = 0, sunlit: bool = True
) -> None:
    """Build an organic stepped 3-tone moss/ivy cushion from overlapping 2-5px tufts."""
    n = mc.ramp_len(mat)
    hi = min(n - 1, (n - 1) if sunlit else (n - 2))
    w_b, h_b = 5 + size * 2, 3 + (1 if size >= 2 else 0)
    paint_tuft(mc, cx + 1, cy + 1, w_b, h_b, mat, max(0, hi - 3), shape=seed + 1)
    paint_tuft(mc, cx, cy, w_b, h_b, mat, max(1, hi - 1), shape=seed + 2)
    paint_tuft(mc, cx - 1, cy - 1, max(3, w_b - 2), max(2, h_b - 1), mat, hi, shape=seed + 3)


def paint_white_bloom(mc: MaterialCanvas, x: int, y: int, variant: int = 0) -> None:
    """Paint a chunky 3x3 / 4x3 white forest flower cluster with warm gold center."""
    mc.R(x, y, 3, 2, "birch_cream", 5)
    mc.R(x - 1, y, 2, 2, "roman_marble", 6)
    mc.R(x, y - 1, 2, 2, "birch_cream", 6)
    if variant % 2 == 0:
        mc.R(x + 1, y + 1, 2, 1, "roman_marble", 4)
    mc.P(x, y, "ginkgo_gold", 4)
    mc.P(x + 1, y, "ginkgo_gold", 3)


def clean_isolated_speckles(mc: MaterialCanvas, protect_mats: tuple[str, ...] = ("ginkgo_gold",)) -> None:
    """Eliminate accidental 1px single-tone confetti while keeping >=2px clusters sharp."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None or cur[0] in protect_mats:
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in nbs if g is not None]
                if valid.count(cur) == 0 and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def sculpt_standing_stone(
    mc: MaterialCanvas, cx: int, top_y: int, base_y: int, half_w: int, *, top_depth: int = 5, tilt: int = 0, seed: int = 0, broken_step: bool = False
) -> None:
    """Sculpt a weathered 3/4 megalith with unmistakable 30-40% top bevel plane & 3D facets."""
    mc.foot_shadow(cx - half_w, base_y, half_w * 2 + 1, h=2, mat="oak_foliage", t=0)
    body_top = top_y + top_depth
    for y in range(body_top, base_y + 1):
        v = (y - body_top) / max(1.0, float(base_y - body_top))
        shift = int(round(tilt * (1.0 - v)))
        wf = 1 if v > 0.72 else 0
        x0 = cx - half_w - wf + shift + (2 if y == base_y else (1 if y == base_y - 1 else 0))
        x1 = cx + half_w + wf + shift - (2 if y == base_y else (1 if y == base_y - 1 else 0))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            rel = (x - x0) / float(span)
            bt = 4 if rel < 0.24 else (3 if rel < 0.66 else (2 if rel < 0.86 else 1))
            _, ct = tex_cluster(x, y, "slate_stone", bt, s=seed + 13, scale=3, amt=0.30)
            tone = max(1, min(5, ct))
            if y == body_top and 0.16 <= rel <= 0.84:
                tone = max(1, tone - 1)
            if x == x1 or y == base_y:
                tone = 0
            elif x == x0 and y < base_y - 2:
                tone = max(tone, 4)
            mc.P(x, y, "slate_stone", tone)

    for dy in range(top_depth):
        py = top_y + dy
        inset = 2 if dy == 0 else (1 if dy in (1, top_depth - 1) else 0)
        x0 = cx - half_w + inset + tilt
        x1 = cx + half_w - inset + tilt - (3 if (broken_step and dy < 2) else 0)
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1.0, float(x1 - x0))
            t = 5 if (rel < 0.58 and dy <= top_depth - 2) else 4
            if dy == top_depth - 1 and rel < 0.80:
                t = 5
            if x == x1 and dy > 0:
                t = 2
            mat = "roman_marble" if (t == 5 and rel < 0.42 and dy > 0) else "slate_stone"
            mc.P(x, py, mat, 5 if mat == "roman_marble" else t)

    if broken_step:
        for py in range(top_y + 2, top_y + top_depth + 1):
            for x in range(cx + 1 + tilt, cx + half_w + tilt + 1):
                mc.P(x, py, "slate_stone", 1 if x == cx + half_w + tilt else (4 if py < top_y + top_depth else 2))

    cy_c = body_top + (base_y - body_top) // 2
    mc.R(cx - 2 + tilt, cy_c, 3, 1, "slate_stone", 1)
    mc.R(cx + tilt, cy_c + 1, 3, 1, "slate_stone", 1)
    mc.R(cx - 2 + tilt, cy_c + 1, 2, 1, "slate_stone", 4)


def build_nymph_fountain(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 weathered 3/4 octagonal Roman stone fountain basin with moss & spring water."""
    mc = MaterialCanvas(48, 48, ramps)
    cx, cy = 24, 25

    def oct_d(x: float, y: float, rx: float, ry: float) -> float:
        ax, ay = abs(x - cx) / rx, abs(y - cy) / ry
        return max(ax, ay, (ax + ay) * 0.73)

    # 1. Grounded 3/4 octagonal base plinth & contact shadow
    for y in range(35, 46):
        for x in range(3, 45):
            db = oct_d(x + 0.5, y - 9.0, 19.5, 11.2)
            if db <= 1.04:
                if y >= 44 or db > 0.96:
                    mc.P(x, y, "oak_foliage", 0)
                else:
                    rel = (x - 5) / 38.0
                    mc.P(x, y, "roman_marble", 4 if rel < 0.34 else (3 if rel < 0.68 else 1))

    # 2. Shaded octagonal front walls (3 angled facets + carved recessed relief panel)
    for y in range(25, 43):
        for x in range(4, 44):
            top_y = max((ty for ty in range(max(14, y - 10), min(36, y + 1)) if oct_d(x + 0.5, ty + 0.5, 18.5, 10.4) <= 1.0), default=None)
            if top_y is None or not (1 <= y - top_y <= 9):
                continue
            dy_w = y - top_y
            ft = 4 if x < 16 else (3 if x <= 31 else (2 if x < 39 else 1))
            _, ct = tex_cluster(x, y, "roman_marble", ft, s=31, scale=3, amt=0.28)
            tone = max(1, min(5, ct))
            if dy_w == 1:
                tone = max(1, tone - 2)
            elif dy_w == 9:
                tone = max(0, tone - 1)
            if 18 <= x <= 29 and 3 <= dy_w <= 7:
                tone = 1 if (dy_w == 3 or x == 29) else (4 if dy_w == 7 else 2)
            if x <= 5 or x >= 42:
                tone = 1 if x <= 5 else 0
            mc.P(x, y, "roman_marble", tone)

    # 3. 3/4 Octagonal horizontal stone coping rim (~38% visible top plane) & clear spring water basin
    for y in range(13, 37):
        for x in range(4, 44):
            d_out = oct_d(x + 0.5, y + 0.5, 18.6, 10.5)
            if d_out > 1.0:
                continue
            d_in = oct_d(x + 0.5, y + 0.5, 14.2, 7.6)
            if d_in > 1.0:
                bt = 6 if (x + y < 48 and d_out < 0.93) else (5 if d_out < 0.93 else 4)
                _, ct = tex_cluster(x, y, "roman_marble", min(5, bt), s=17, scale=3, amt=0.25)
                tone = max(3, min(6, ct))
                if (x in (15, 32) and y < 20) or (y == 24 and (x < 11 or x > 36)):
                    tone = 2
                if d_out >= 0.92:
                    tone = 6 if (y >= 26 and 10 <= x <= 35) else (2 if (x > 34 and y > 22) else tone)
                if d_in <= 1.12 and y < 24:
                    tone = 3
                mc.P(x, y, "roman_marble", tone)
            elif y < 19 or oct_d(x + 0.5, y - 2.2, 14.0, 7.5) > 1.0:
                mc.P(x, y, "slate_stone", 2 if x < 24 else 1)
            else:
                wy_n, wx_n = (y - 19) / 13.0, (x - 24) / 14.0
                bw = max(1, (2 if wy_n < 0.28 else (3 if wy_n < 0.68 else 4)) - (1 if wx_n > 0.45 else 0))
                _, cwt = tex_cluster(x, y, "spring_water", bw, s=43, scale=3, amt=0.24)
                mc.P(x, y, "spring_water", max(1, min(5, cwt)))

    for rx, ry, rw, rt in ((13, 24, 4, 5), (15, 25, 3, 6), (30, 25, 4, 5), (29, 26, 3, 6), (18, 29, 5, 5), (25, 30, 4, 5)):
        mc.R(rx, ry, rw, 1, "spring_water", rt)

    # 4. Central 3/4 tiered Roman pedestal, scalloped marble upper bowl & cascading streams
    mc.cyl3(24, 16, 3, 1, 9, "roman_marble", top_t=4, seed=7)
    mc.R(20, 25, 8, 1, "spring_water", 5)
    mc.R(21, 26, 6, 1, "spring_water", 6)
    for y in range(10, 16):
        for x in range(17, 32):
            dx, dy = (x - 24.0) / 7.2, (y - 12.2) / 3.0
            d = dx * dx + dy * dy
            if d <= 1.06:
                if y >= 14 or d > 0.64:
                    t = 6 if (y == 13 and 19 <= x <= 27) else (5 if x < 23 else (3 if x < 28 else 1))
                    mc.P(x, y, "roman_marble", t)
                else:
                    mc.P(x, y, "spring_water", 5 if x < 25 else 4)

    mc.cyl3(24, 6, 2, 1, 5, "roman_marble", top_t=5, seed=11)
    mc.R(23, 5, 2, 2, "roman_marble", 6)
    mc.R(23, 8, 3, 1, "spring_water", 6)
    for dy in range(13, 25):
        mc.P(18, dy, "spring_water", 6 if dy % 3 != 2 else 5)
        mc.P(19, dy, "spring_water", 5 if dy < 21 else 6)
        mc.P(29, dy, "spring_water", 5 if dy % 3 != 0 else 6)
        mc.P(30, dy, "spring_water", 4 if dy < 22 else 5)
    mc.R(16, 23, 5, 2, "spring_water", 6)
    mc.R(28, 23, 4, 2, "spring_water", 6)

    # 5. Overgrown stepped 2-5px moss & ivy drapes + white forest bloom
    for mx, my, mmat, msz, msd, msun in (
        (11, 16, "moss_olive", 2, 1, True),
        (8, 20, "oak_foliage", 1, 2, True),
        (37, 19, "moss_olive", 1, 3, True),
        (39, 23, "oak_foliage", 1, 4, False),
        (13, 32, "moss_olive", 1, 5, True),
        (10, 42, "moss_olive", 1, 6, True),
        (36, 41, "oak_foliage", 1, 7, False),
    ):
        paint_moss_cluster(mc, mx, my, mat=mmat, size=msz, seed=msd, sunlit=msun)
    paint_tuft(mc, 14, 36, 4, 3, "oak_foliage", 3, shape=2)
    paint_tuft(mc, 14, 39, 3, 3, "oak_foliage", 2, shape=1)
    paint_white_bloom(mc, 10, 15, variant=0)

    clean_isolated_speckles(mc)
    return mc


def build_stone_circle(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 3/4 ring of five weathered mossy standing stones around a central sun-rune slab."""
    mc = MaterialCanvas(64, 64, ramps)
    scx, scy = 32, 36

    # Flat 2:1 weathered stepping flagstones along the forest ring arc
    for fx, fy, fw in ((19, 24, 6), (40, 25, 6), (29, 53, 7)):
        mc.R(fx, fy, fw, 3, "slate_stone", 4)
        mc.HL(fx + 1, fy, fw - 2, "roman_marble", 4)
        mc.HL(fx, fy + 3, fw, "slate_stone", 1)
        paint_tuft(mc, fx + 1, fy + 2, 4, 2, "moss_olive", 4, shape=fx)

    # 1. Central flat 3/4 carved sun-rune altar slab (foreshortened 2:1 octagon)
    for y in range(29, 44):
        for x in range(19, 46):
            dx, dy_b = abs(x - scx) / 12.2, abs(y - 2.0 - scy) / 6.3
            dy_t = abs(y - scy) / 6.3
            dt = max(dx, dy_t, (dx + dy_t) * 0.73)
            db = max(dx, dy_b, (dx + dy_b) * 0.73)
            if dt <= 1.0:
                bt = 4 if (x + y < 68) else 3
                _, ct = tex_cluster(x, y, "roman_marble", bt, s=23, scale=3, amt=0.26)
                tone = max(2, min(5, ct))
                if dt > 0.88:
                    tone = 5 if (y >= 37 and x < 40) else (2 if x > 40 else tone)
                mc.P(x, y, "roman_marble", tone)
            elif db <= 1.0 and y >= 39:
                mc.P(x, y, "oak_foliage" if (y == 43 or db > 0.94) else "slate_stone", 0 if (y == 43 or db > 0.94) else (2 if x < 32 else 1))

    for y in range(31, 41):
        for x in range(23, 42):
            r2 = ((x - scx) / 7.5) ** 2 + ((y - scy) / 3.8) ** 2
            if 0.62 <= r2 <= 1.08:
                mc.P(x, y, "glow_cyan", 3 if x <= scx else 2)
            elif r2 <= 0.22:
                mc.P(x, y, "glow_cyan", 5 if (x <= scx and y <= scy) else 4)
    for rx, ry, rw, rh, rt in ((31, 30, 2, 2, 4), (31, 40, 2, 2, 3), (21, 35, 3, 2, 4), (40, 35, 3, 2, 3)):
        mc.R(rx, ry, rw, rh, "glow_cyan", rt)
    paint_moss_cluster(mc, 23, 39, mat="moss_olive", size=1, seed=11, sunlit=True)
    paint_moss_cluster(mc, 41, 33, mat="oak_foliage", size=1, seed=12, sunlit=False)

    # 2. Five 3/4 Y-staggered standing stones (clear stone top bevels + shoulder/base moss)
    stones = [
        (32, 4, 23, 5, 0, 101, False, (31, 13, 2, 5, 3)),
        (12, 13, 32, 5, -1, 202, False, None),
        (52, 14, 33, 5, 1, 303, True, None),
        (16, 35, 56, 5, -1, 404, False, (15, 44, 2, 5, 4)),
        (47, 36, 57, 5, 1, 505, True, (46, 46, 2, 4, 3)),
    ]
    for sx, sy0, sy1, hw, tlt, sd, brk, rune in stones:
        sculpt_standing_stone(mc, sx, sy0, sy1, hw, top_depth=5, tilt=tlt, seed=sd, broken_step=brk)
        if rune is not None:
            mc.R(rune[0], rune[1], rune[2], rune[3], "glow_cyan", rune[4])
            mc.R(rune[0] - 1, rune[1] + 1, 2, 2, "glow_cyan", min(5, rune[4] + 1))
        # Moss hugs the right/lower shoulder & grounded base so the 3/4 stone top bevel shines clearly!
        paint_tuft(mc, sx + 3 + tlt, sy0 + 5, 5, 3, "moss_olive", 4, shape=sd)
        paint_tuft(mc, sx + 2 + tlt, sy0 + 4, 4, 2, "moss_olive", 5, shape=sd + 1)
        paint_moss_cluster(mc, sx - 4, sy1 - 1, mat="oak_foliage", size=1, seed=sd + 2, sunlit=True)
        paint_moss_cluster(mc, sx + 4, sy1 - 1, mat="moss_olive", size=1, seed=sd + 3, sunlit=sx < 40)

    paint_moss_cluster(mc, 27, 55, mat="moss_olive", size=1, seed=37, sunlit=True)
    paint_white_bloom(mc, 11, 54, variant=0)

    clean_isolated_speckles(mc)
    return mc


def build_rune_menhir(ramps: PaletteRamps) -> MaterialCanvas:
    """32x48 tall beveled 3/4 ancient mossy monolith etched with glowing cyan-teal spiral runes."""
    mc = MaterialCanvas(32, 48, ramps)
    mc.foot_shadow(5, 43, 22, h=2, mat="oak_foliage", t=0)
    mc.box3(6, 37, 20, 4, 3, "slate_stone", tt=4, ft=2, seed=41)

    # 3/4 Beveled top table (y=4..9, 6px deep visible top plane! Zero dark halo on sunlit top-left)
    top_rows = [
        (4, 11, 19, [5, 5, 5, 5, 5, 4, 4, 4, 3]),
        (5, 10, 21, [5, 5, 5, 5, 5, 5, 4, 4, 4, 3, 2]),
        (6, 9, 22, [5, 5, 5, 5, 5, 5, 5, 4, 4, 4, 3, 3, 2]),
        (7, 8, 23, [5, 5, 5, 5, 5, 5, 4, 4, 4, 4, 4, 3, 3, 2, 2]),
        (8, 8, 23, [5, 5, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 2, 1]),
        (9, 8, 23, [5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3, 2, 2, 1]),
    ]
    for py, x0, x1, tones in top_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            t = tones[min(i, len(tones) - 1)]
            mat = "roman_marble" if (t == 5 and py <= 6 and x <= 15) else "slate_stone"
            mc.P(x, py, mat, 5 if mat == "roman_marble" else t)

    # Vertical 3/4 shaft (lit left edge, broad front rune face, chamfer ridge, shaded right side)
    for y in range(10, 40):
        w = 1 if y >= 28 else 0
        x0, x1 = 8 - w, 23 + w
        for x in range(x0, x1 + 1):
            bt = 4 if x <= 9 else (3 if x <= 18 else ((4 if y < 26 else 3) if x == 19 else (1 if x < x1 else 0)))
            _, ct = tex_cluster(x, y, "slate_stone", bt, s=53, scale=3, amt=0.28)
            tone = max(0 if x == x1 else 1, min(5, ct))
            if y == 10 and 9 <= x <= 18:
                tone = 2
            if x == x0 and y >= 32:
                tone = 2
            mc.P(x, y, "slate_stone", tone)

    mc.R(8, 24, 3, 1, "slate_stone", 1)
    mc.R(8, 25, 3, 1, "slate_stone", 4)
    mc.R(20, 21, 3, 1, "slate_stone", 0)

    # Etched glowing cyan-teal druidic double-spiral glyph (curved helical channels)
    for y in range(12, 36):
        for x in range(10, 18):
            if (12 <= y <= 21 or 26 <= y <= 35) and not ((x in (10, 17)) and (y in (12, 21, 26, 35))):
                mc.P(x, y, "glow_cyan", 1)
    mc.R(12, 22, 3, 4, "glow_cyan", 1)
    for rx, ry, rw, rh in ((12, 14, 4, 2), (10, 19, 2, 3), (16, 26, 2, 3), (12, 29, 4, 2)):
        mc.R(rx, ry, rw, rh, "slate_stone", 2)

    rune_bars = [
        (11, 13, 5, 1, 4), (10, 14, 2, 4, 5), (16, 14, 2, 5, 3), (12, 19, 5, 2, 4),
        (12, 16, 3, 2, 5), (13, 21, 2, 5, 4),
        (11, 26, 5, 2, 4), (10, 28, 2, 5, 4), (16, 29, 2, 5, 3), (11, 33, 5, 2, 3), (13, 31, 3, 2, 5),
    ]
    for rx, ry, rw, rh, rt in rune_bars:
        mc.R(rx, ry, rw, rh, "glow_cyan", rt)

    paint_moss_cluster(mc, 19, 9, mat="moss_olive", size=1, seed=41, sunlit=True)
    paint_tuft(mc, 21, 12, 4, 3, "oak_foliage", 3, shape=2)
    mc.box3(4, 38, 6, 3, 3, "slate_stone", tt=4, ft=2, seed=61)
    paint_moss_cluster(mc, 9, 38, mat="moss_olive", size=2, seed=42, sunlit=True)
    paint_moss_cluster(mc, 6, 42, mat="oak_foliage", size=1, seed=43, sunlit=True)
    paint_moss_cluster(mc, 21, 40, mat="moss_olive", size=2, seed=44, sunlit=False)
    paint_tuft(mc, 24, 42, 5, 3, "oak_foliage", 2, shape=3)
    paint_white_bloom(mc, 10, 41, variant=1)

    clean_isolated_speckles(mc)
    return mc


def build_sarcophagus(ramps: PaletteRamps) -> MaterialCanvas:
    """48x32 3/4 carved knight sarcophagus with cracked ajar beveled lid, ivy & white blooms."""
    mc = MaterialCanvas(48, 32, ramps)
    mc.foot_shadow(4, 28, 39, h=2, mat="oak_foliage", t=0)
    mc.box3(4, 24, 38, 2, 3, "roman_marble", tt=4, ft=2, seed=71)

    # Exposed lower trough rim & deep dark tomb cavity revealed by shifted ajar lid
    mc.R(5, 10, 35, 6, "roman_marble", 4)
    mc.R(7, 11, 31, 5, "oak_foliage", 0)
    mc.HL(5, 10, 8, "roman_marble", 5)
    mc.VL(5, 10, 6, "roman_marble", 5)

    # Shaded front chest wall with two carved recessed coffer panels
    for y in range(16, 25):
        for x in range(5, 42):
            bt = 4 if x <= 7 else (1 if x >= 39 else 3)
            _, ct = tex_cluster(x, y, "roman_marble", bt, s=83, scale=3, amt=0.25)
            tone = 0 if x == 41 else (1 if y == 16 else max(1, min(5, ct)))
            mc.P(x, y, "roman_marble", tone)

    for px0, pw in ((9, 12), (24, 13)):
        mc.R(px0, 18, pw, 5, "roman_marble", 2)
        mc.HL(px0, 18, pw, "roman_marble", 1)
        mc.VL(px0 + pw - 1, 18, 5, "roman_marble", 1)
        mc.HL(px0, 22, pw, "roman_marble", 4)
        mc.R(px0 + 3, 19, pw - 6, 2, "slate_stone", 2)

    # Heavy beveled 3/4 stone lid shifted ajar (x=8..44, flat top plane y=4..13, front lip y=14..15)
    for y in range(4, 14):
        for x in range(8, 45):
            if y == 4 or y == 13 or x == 8 or x == 44:
                t = 5 if (y == 4 and x < 42) else (6 if (x == 8 or (y == 13 and x < 43)) else 2)
            else:
                _, ct = tex_cluster(x, y, "roman_marble", 5 if (x < 28 and y < 10) else 4, s=97, scale=3, amt=0.24)
                t = max(3, min(5, ct))
            mc.P(x, y, "roman_marble", t)

    for y in range(14, 16):
        for x in range(8, 45):
            t = 0 if x == 44 else max(1, (4 if x < 12 else (3 if x < 39 else 1)) - (1 if y == 15 else 0))
            mc.P(x, y, "roman_marble", t)

    # Carved low-relief knight shield + broadsword effigy & diagonal lid crack
    mc.HL(11, 6, 30, "roman_marble", 3)
    mc.HL(11, 11, 30, "roman_marble", 5)
    mc.R(13, 7, 6, 4, "roman_marble", 5)
    mc.R(14, 7, 4, 2, "roman_marble", 6)
    mc.HL(13, 10, 6, "roman_marble", 2)
    mc.R(20, 7, 2, 4, "roman_marble", 6)
    mc.R(22, 8, 16, 2, "roman_marble", 5)
    mc.HL(22, 8, 15, "roman_marble", 6)
    mc.HL(22, 10, 16, "roman_marble", 2)
    for cy_p, cx_p in enumerate((28, 28, 29, 29, 30, 30, 29, 29, 30, 30, 30, 30), start=4):
        mc.P(cx_p, cy_p, "roman_marble", 0)
        mc.P(cx_p + 1, cy_p, "roman_marble", 1 if cy_p >= 13 else 6)

    # Draped stepped 2-5px ivy tufts, moss cushions & white forest blooms
    paint_moss_cluster(mc, 12, 6, mat="oak_foliage", size=1, seed=51, sunlit=True)
    for tx, ty, tw, th, tmat, tt, tsh in (
        (10, 9, 5, 3, "lush_green", 5, 1),
        (13, 14, 5, 3, "oak_foliage", 4, 2),
        (12, 17, 5, 3, "lush_green", 4, 0),
        (14, 20, 4, 3, "oak_foliage", 3, 1),
        (11, 23, 5, 3, "oak_foliage", 2, 2),
        (36, 22, 5, 3, "lush_green", 4, 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, tmat, tt, shape=tsh)
    paint_moss_cluster(mc, 7, 26, mat="moss_olive", size=1, seed=52, sunlit=True)
    paint_moss_cluster(mc, 39, 6, mat="moss_olive", size=1, seed=53, sunlit=True)
    paint_moss_cluster(mc, 39, 25, mat="oak_foliage", size=2, seed=54, sunlit=False)
    for bx, by, bv in ((11, 15, 0), (8, 25, 1), (37, 24, 0)):
        paint_white_bloom(mc, bx, by, variant=bv)

    clean_isolated_speckles(mc)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "bd-eco-ruin-nymph-fountain": build_nymph_fountain,
        "bd-eco-ruin-stone-circle": build_stone_circle,
        "bd-eco-ruin-rune-menhir": build_rune_menhir,
        "bd-eco-ruin-sarcophagus": build_sarcophagus,
    }
    for piece_id, fn in builders.items():
        canvas = fn(ramps)
        canvas.save(OUT_DIR / f"{piece_id}.png")


if __name__ == "__main__":
    main()
