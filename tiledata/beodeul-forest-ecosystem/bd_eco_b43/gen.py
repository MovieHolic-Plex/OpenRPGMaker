#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b43 (2 sprites).

Generates ONLY the 2 target autumn grove sprites into bd_eco_b43/pieces/<id>.png:
  - bd-eco-grove-autumn-duo.png   (80x64, 5x4 tiles, 버들 단풍·은행 가을 2주 군상)
  - bd-eco-grove-autumn-grand.png (96x80, 6x5 tiles, 버들 만추 단풍·갈참 4주 대군상)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b43/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with optional corner notches (zero radial domes)."""
    tc = max(0, min(c.ramp_len(mat) - 1, t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, tc)


def draw_limb(c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, mat: str = "oak_bark", lit_bias: int = 0, seed: int = 0) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, forked bough, or root buttress."""
    hi = c.ramp_len(mat) - 1
    t_lit, t_mid, t_shd = max(2, hi - 1), max(1, hi - 2), max(1, hi // 3)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.7)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 3 + px // 2) % 3
                    if rel < 0.26:
                        tone = (hi if (plate == 0 and lit_bias >= 0 and rad >= 2.6) else t_lit) + lit_bias
                    elif rel < 0.58:
                        tone = (t_lit if (plate == 0 and rel < 0.44) else t_mid) + lit_bias
                    elif rel < 0.82:
                        tone = (0 if (rad >= 3.2 and plate == 2 and 0.56 < rel < 0.70) else t_shd) + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(hi, tone)))


def tuft_lobe(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, mat: str, seed: int,
    tone_shift: int = 0, sun_crown: bool = True, lower_skirt: bool = False, style: str = "broad",
) -> None:
    """Sculpt one 3D multi-tuft foliage lobe from jagged stepped 2-5px pixel shelves."""
    hi = c.ramp_len(mat) - 1
    if style == "maple":
        blocks = [
            (0, 0, rx * 2 - 1, ry * 2 - 3), (-rx // 2 - 1, -1, rx + 1, max(3, ry - 1)),
            (rx // 2 + 1, 0, rx, max(3, ry - 1)), (-rx // 3, -ry // 2, rx, max(3, ry - 1)),
            (rx // 3, ry // 2, max(4, rx - 1), max(3, ry - 2)), (-rx, -1 + (seed % 2), 6, max(3, ry - 2)),
            (rx - 1, 1 - (seed % 2), 6, max(3, ry - 2)), (-4 + (seed % 3), -ry + 1, max(5, rx - 2), 3),
            (3 - (seed % 2), ry - 1, max(5, rx - 2), 3),
        ]
    elif style == "ginkgo":
        blocks = [
            (0, 0, rx * 2 - 3, ry * 2 - 2), (-1, -1, rx * 2 - 4, ry * 2 - 1),
            (-rx // 2, -ry // 2, max(4, rx - 1), ry + 1), (rx // 2, -ry // 2 + 1, max(4, rx - 1), ry),
            (-rx // 2 + 1, ry // 2, max(4, rx - 1), max(3, ry - 1)), (rx // 2, ry // 2, max(4, rx - 2), max(3, ry - 1)),
            (-rx + 1, -2 + (seed % 2), 4, max(4, ry)), (rx - 1, 0 - (seed % 2), 4, max(4, ry - 1)),
            (-2 + (seed % 3), -ry, max(5, rx), 4), (1 - (seed % 2), ry - 1, max(4, rx - 1), 3),
        ]
    else:
        blocks = [
            (0, 0, rx * 2 - 2, ry * 2 - 4), (-1, 0, rx * 2 - 4, ry * 2 - 2),
            (-rx // 2, -ry // 2 + 1, rx, ry), (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
            (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)), (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
            (-rx + 1, -1 + (seed % 2), 5, max(4, ry - 1)), (rx - 1, 1 - (seed % 2), 5, max(4, ry - 1)),
            (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4), (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
        ]

    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if (dy in (0, h_b - 1)) and (dx in (0, w_b - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] == mat:
                c.P(px, py - 1, mat, max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        top_cap = (hi - 1) if (style == "ginkgo" and score < 0.78) else hi
        t = (
            (top_cap if sun_crown else hi - 1) if score > 0.56
            else (hi - 1) if score > 0.20
            else max(2, hi - 2) if score > -0.14
            else max(1, hi - 3) if score > -0.46
            else max(1, hi - 4) if score > -0.74
            else 1
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(top_cap if style == "ginkgo" else hi, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.55 else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > 0.05:
            tone = 0 if (lower_skirt and ny > 0.35) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.25 and ny <= 0.25:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        c.P(px, py, mat, tone)

    g_cap = (hi - 1) if style == "ginkgo" else hi
    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(g_cap, hi + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(g_cap, hi + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(3, min(g_cap, hi - 1 + tone_shift))),
        (1, -2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 2 <= tt <= hi - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def pine_whorl(
    c: MaterialCanvas, cx: int, y_top: int, top_hw: int, bot_hw: int, h: int, *, fingers: int, top_tier: bool, seed: int
) -> None:
    """Sculpt one 3/4 sweeping conifer bough plate with serrated needle notches (never a smooth cone)."""
    mat = "pine_teal"
    hi = c.ramp_len(mat) - 1
    for dy in range(h - 1):
        hw = int(round(top_hw + (bot_hw - top_hw) * (dy / max(1.0, float(h - 2)))))
        for dx in range(-hw, hw + 1):
            px, py = cx + dx, y_top + dy
            rel = dx / max(1.0, float(hw))
            base = (
                ((hi - 1) if dy < h - 3 else (hi - 2)) if rel < -0.36
                else ((hi - 2) if dy < h - 3 else (hi - 3)) if rel < 0.16
                else ((hi - 3) if dy < h - 3 else 1) if rel < 0.60
                else (1 if dy < h - 3 else 0)
            )
            _, ct = tex_cluster(px, py, mat, base, s=seed + 13, scale=3, amt=0.22)
            c.P(px, py, mat, max(1 if (rel < 0.55 and dy < h - 2) else 0, min(hi, ct)))

    total_w, x0 = bot_hw * 2, cx - bot_hw
    for k in range(fingers):
        fx0 = x0 + (k * total_w) // fingers
        fw = max(3, (x0 + ((k + 1) * total_w) // fingers) - fx0 + (1 if k < fingers - 1 else 0))
        rel = ((fx0 + fw * 0.5) - cx) / max(1.0, float(bot_hw))
        tip_y = y_top + h - 2 + int(round((1.0 - min(1.0, abs(rel) ** 1.3)) * 3.0))
        pad(c, fx0 + 1, tip_y, max(2, fw - 1), 2, mat, 0, notch=12)
        if rel < -0.26:
            pad(c, fx0, tip_y - 4, fw, 4, mat, hi - 2, notch=5)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, mat, hi - 1, notch=1)
            pad(c, fx0 + 1, tip_y - 5, max(2, fw - 2), 2, mat, hi, notch=0)
            c.HL(fx0 + 1, tip_y - 1, max(2, fw - 2), mat, 2)
        elif rel < 0.25:
            pad(c, fx0, tip_y - 4, fw, 4, mat, hi - 3, notch=12)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, mat, hi - 2, notch=3)
            pad(c, fx0 + 1, tip_y - 6, max(2, fw - 2), 3, mat, hi - 1, notch=1)
            if top_tier or k == 1:
                c.R(fx0 + 1, tip_y - 6, 2, 2, mat, hi)
        else:
            pad(c, fx0, tip_y - 4, fw, 4, mat, 1, notch=10)
            pad(c, fx0, tip_y - 5, max(2, fw - 1), 3, mat, 2, notch=2)
            if rel < 0.65:
                pad(c, fx0, tip_y - 5, 2, 2, mat, 3, notch=0)
        if k < fingers - 1:
            c.R(fx0 + fw - 1, tip_y - 3, 1, 3, mat, 0)
            c.P(fx0 + fw - 2, tip_y - 2, mat, 1)


def draw_pine_spire(c: MaterialCanvas, cx: int, y_apex: int, y_base: int, max_hw: int, tiers: int, *, seed: int) -> None:
    """Build a complete 3/4 dark Korean pine spire (red_cedar trunk + root flare + serrated pine_teal whorls)."""
    mat = "pine_teal"
    hi = c.ramp_len(mat) - 1
    crown_bot, tw = y_base - 9, (3 if max_hw >= 15 else 2)
    draw_limb(c, [(cx, y_apex + 10, tw * 0.6), (cx, crown_bot, tw * 1.0), (cx, y_base - 2, tw * 1.3)], mat="red_cedar", seed=seed)
    draw_limb(c, [(cx - 1, y_base - 4, tw * 0.85), (cx - 6, y_base - 1, 1.6)], mat="red_cedar", seed=seed + 3)
    draw_limb(c, [(cx + 1, y_base - 4, tw * 0.8), (cx + 6, y_base - 1, 1.6)], mat="red_cedar", lit_bias=-1, seed=seed + 5)
    c.R(cx - tw, crown_bot, tw * 2 + 1, 3, "red_cedar", 0)

    span_y = max(16, crown_bot - (y_apex + 4))
    for i in range(tiers):
        f_bot, f_top = 1.0 - (i / float(tiers)), 1.0 - ((i + 1) / float(tiers))
        y_t = y_apex + 4 + int(round(span_y * f_top * 0.88))
        h_w = max(6, int(round(span_y / float(tiers) + 3.2)))
        b_hw = max(4, int(round(3 + (max_hw - 3) * (f_bot ** 0.88))))
        t_hw = max(2, int(round(1.5 + (max_hw - 3) * (f_top ** 0.92))))
        f_cnt = 6 if b_hw >= 15 else 5 if b_hw >= 11 else 4 if b_hw >= 8 else 3
        pine_whorl(c, cx, y_t, t_hw, b_hw, h_w, fingers=f_cnt, top_tier=(i >= tiers - 2), seed=seed + i * 11)
        if i in (1, 3) and b_hw >= 10:
            c.R(cx - 1, y_t + h_w - 2, 2, 2, "red_cedar", 2 if i == 3 else 1)

    pad(c, cx - 2, y_apex + 2, 5, 4, mat, hi - 2, notch=3)
    c.R(cx - 1, y_apex, 2, 3, mat, hi - 1)
    c.VL(cx - 2, y_apex + 2, 3, mat, hi)
    c.P(cx - 1, y_apex, mat, hi)
    c.VL(cx + 2, y_apex + 3, 3, mat, 1)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background foliage/bark inside an overlapping foreground crown halo for crisp 3/4 depth."""
    foliage_mats = {"ginkgo_gold", "maple_crimson", "autumn_amber", "pine_teal", "moss_olive", "oak_foliage"}
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0 and (g := c.get(px, py)) is not None:
                if g[0] in foliage_mats or g[0] in ("oak_bark", "red_cedar"):
                    c.P(px, py, g[0], 0 if d < 0.65 else min(g[1], 1))


def draw_moss_slate_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt an organic 3/4 woodland slate boulder (~40% top plane + stepped front bevel + moss cap)."""
    t1, t2, mid_x = max(3, int(round(h * 0.38))), max(4, int(round(h * 0.46))), x + (w * 5) // 9
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 1), (x + w - 1, y + 4),
         (x + w - 1, y + h - 2), (x + w - 3, y + h - 1), (x + 2, y + h - 1), (x, y + h - 3), (x + 1, y + 3)],
        lambda px, py: ("slate_stone", 2 if px < mid_x + 1 else 1),
    )
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 1), (x + w - 2, y + t1), (mid_x, y + t2), (x + 2, y + t1), (x + 1, y + 3)],
        lambda px, py: ("slate_stone", 4 if (px - x) + (py - y) < (w // 2 + 3) else 3),
    )
    c.HL(x + 2, y + t1, max(2, mid_x - x - 2), "slate_stone", 4)
    c.HL(mid_x, y + t2, max(2, x + w - mid_x - 2), "slate_stone", 3)
    c.HL(x + 2, y + t1 + 1, max(2, mid_x - x - 2), "slate_stone", 1)
    c.HL(mid_x, y + t2 + 1, max(2, x + w - mid_x - 2), "slate_stone", 0)
    c.HL(x + 2, y + h - 1, max(3, w - 4), "slate_stone", 0)
    pad(c, x + 2, y, max(4, w // 2), 3, "moss_olive", 4, notch=3)
    c.R(x + 3, y, 2, 2, "moss_olive", 5)


def carpet_leaves(c: MaterialCanvas, patches: Sequence[tuple[int, int, int, str, int]]) -> None:
    """Paint flat 2:1 foreshortened fallen leaf drifts ONLY onto moss_olive floor pixels (never cutting roots)."""
    for x, y, w, mat, tone in patches:
        tc = max(1, min(c.ramp_len(mat) - 1, tone))
        for dy in range(2):
            for dx in range(w):
                if (dx == 0 and dy == 1) or (dx == w - 1 and dy == 0):
                    continue
                g = c.get(x + dx, y + dy)
                if g is not None and g[0] in ("moss_olive", "ginkgo_gold", "maple_crimson", "autumn_amber"):
                    c.P(x + dx, y + dy, mat, max(1, tc - 1) if dy == 1 else tc)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and eliminate any isolated 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, pinhole_max_y)):
            for x in range(1, c.w - 1):
                if not c.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                if (cur := c.get(x, y)) is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_grove_autumn_duo(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-autumn-duo (80x64, 5x4): Crimson mountain maple overlapping golden-yellow ginkgo + leaf carpet."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Shared 3/4 Undulating Woodland Floor Mound (two staggered mossy root mounds, zero straight bar)
    for px, py, pw, ph, pt, pn in (
        (11, 54, 30, 5, 1, 15), (13, 51, 26, 5, 2, 15), (15, 50, 20, 4, 3, 15), (16, 50, 11, 3, 4, 3),
        (35, 55, 34, 5, 1, 15), (37, 53, 30, 5, 2, 15), (40, 52, 23, 4, 3, 15), (14, 57, 52, 2, 0, 12),
    ):
        pad(c, px, py, pw, ph, "moss_olive", pt, notch=pn)
    draw_moss_slate_boulder(c, 35, 52, 11, 7)

    # 2. BACK-LEFT GOLDEN-YELLOW GINKGO (tall stately upright fan-tuft crown, rooted at cx=27, y=55)
    tuft_lobe(c, 36, 24, 11, 8, mat="ginkgo_gold", seed=7, tone_shift=-1, sun_crown=False, lower_skirt=True, style="ginkgo")
    for pts, lb, sd in (
        ([(27, 55, 4.6), (27, 47, 4.0), (26, 39, 3.5)], 0, 11), ([(24, 52, 3.0), (18, 56, 2.3), (13, 58, 1.6)], 0, 13),
        ([(27, 53, 2.8), (26, 57, 2.1), (24, 59, 1.5)], 0, 17), ([(30, 52, 2.9), (36, 55, 2.2)], -1, 19),
        ([(25, 39, 2.9), (18, 32, 2.3), (13, 25, 1.8)], 0, 23), ([(26, 38, 2.8), (26, 28, 2.3), (25, 19, 1.9)], 0, 25),
        ([(28, 39, 2.7), (35, 31, 2.2), (40, 24, 1.8)], -1, 29),
    ):
        draw_limb(c, pts, mat="oak_bark", lit_bias=lb, seed=sd)
    c.R(25, 42, 3, 4, "oak_bark", 0)

    for cx, cy, rx, ry, sd, ts, sc, ls in (
        (14, 28, 10, 6, 31, 0, True, True), (28, 29, 11, 6, 37, -1, False, True), (38, 20, 10, 7, 41, 0, True, False),
        (14, 19, 10, 7, 47, 0, True, False), (26, 19, 11, 7, 53, 0, True, False), (20, 11, 10, 7, 59, 0, True, False),
        (30, 10, 9, 7, 63, 0, True, False),
    ):
        tuft_lobe(c, cx, cy, rx, ry, mat="ginkgo_gold", seed=sd, tone_shift=ts, sun_crown=sc, lower_skirt=ls, style="ginkgo")
    for bx, by in ((20, 24), (30, 22), (24, 15)):
        c.R(bx, by, 2, 2, "oak_bark", 2)
        c.P(bx + 1, by + 1, "oak_bark", 0)

    # 3. Deep 3/4 Inter-Tree Overlap Crevice Shadow cast onto Ginkgo behind foreground Crimson Maple
    cast_overlap_crevice(c, 43, 33, 12, 13)

    # 4. FOREGROUND-RIGHT CRIMSON MOUNTAIN MAPLE (staggered closer at cx=52, y=58, overlapping Ginkgo)
    tuft_lobe(c, 46, 33, 10, 6, mat="maple_crimson", seed=65, tone_shift=-1, sun_crown=False, lower_skirt=True, style="maple")
    for pts, lb, sd in (
        ([(51, 58, 3.8), (52, 51, 3.2), (54, 43, 2.7)], 0, 67), ([(49, 55, 2.5), (44, 58, 1.9), (40, 59, 1.5)], 0, 71),
        ([(53, 55, 2.6), (59, 58, 2.0), (64, 59, 1.5)], -1, 73), ([(52, 45, 2.4), (44, 39, 1.9), (38, 35, 1.6)], 0, 79),
        ([(54, 43, 2.3), (53, 34, 1.9), (50, 27, 1.6)], 0, 81), ([(55, 44, 2.3), (63, 38, 1.9), (68, 34, 1.5)], -1, 83),
    ):
        draw_limb(c, pts, mat="red_cedar", lit_bias=lb, seed=sd)
    c.R(51, 44, 4, 2, "red_cedar", 0)

    for cx, cy, rx, ry, sd, ts, sc, ls in (
        (64, 37, 11, 6, 89, -1, False, True), (43, 36, 11, 6, 97, 0, True, True),
        (55, 38, 10, 6, 101, -1, False, True), (63, 29, 11, 6, 107, 0, True, False),
        (45, 27, 11, 6, 113, 0, True, False), (54, 22, 11, 6, 119, 0, True, False),
    ):
        tuft_lobe(c, cx, cy, rx, ry, mat="maple_crimson", seed=sd, tone_shift=ts, sun_crown=sc, lower_skirt=ls, style="maple")
    for bx, by in ((49, 33), (58, 33), (53, 27)):
        c.R(bx, by, 2, 2, "red_cedar", 3)
        c.P(bx + 1, by + 1, "red_cedar", 1)

    # Flat 2:1 foreshortened fallen golden & crimson leaf carpet resting naturally on the moss floor around roots
    carpet_leaves(
        c,
        [
            (13, 52, 7, "ginkgo_gold", 4), (17, 50, 6, "ginkgo_gold", 5), (20, 56, 6, "ginkgo_gold", 3),
            (30, 51, 6, "ginkgo_gold", 4), (32, 53, 4, "maple_crimson", 4), (43, 53, 6, "maple_crimson", 5),
            (46, 55, 5, "ginkgo_gold", 4), (56, 53, 8, "maple_crimson", 5), (60, 55, 7, "maple_crimson", 4),
            (53, 57, 6, "autumn_amber", 4),
        ],
    )

    for tx, ty, tw, th in ((15, 5, 5, 3), (24, 4, 5, 2), (8, 14, 5, 2)):
        pad(c, tx, ty, tw, th, "ginkgo_gold", 5, notch=3)
    for tx, ty, tw, th in ((47, 17, 6, 3), (38, 23, 5, 3), (55, 18, 5, 2)):
        pad(c, tx, ty, tw, th, "maple_crimson", 6, notch=3)

    polish_canvas(c, pinhole_max_y=55)
    c.foot_shadow(11, 58, 57, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(17, 59, 48, h=2, mat="oak_foliage", t=0)
    return c


def build_grove_autumn_grand(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-autumn-grand (96x80, 6x5): 4-tree stand (crimson maple, golden ginkgo, russet oak, dark pine)."""
    c = MaterialCanvas(96, 80, ramps)

    # 1. Shared 3/4 Multi-Depth Undulating Woodland Floor Mounds (staggered Y-depth cushions, zero straight bar)
    for px, py, pw, ph, pt, pn in (
        (9, 67, 26, 6, 1, 15), (11, 65, 22, 5, 2, 15), (13, 64, 15, 4, 3, 15),
        (28, 69, 32, 6, 1, 15), (31, 67, 27, 5, 2, 15), (34, 66, 20, 4, 3, 15),
        (53, 65, 20, 5, 2, 15), (55, 64, 15, 3, 3, 15), (62, 70, 26, 6, 1, 15),
        (65, 68, 21, 5, 2, 15), (68, 67, 15, 4, 3, 15), (13, 72, 71, 3, 0, 12),
    ):
        pad(c, px, py, pw, ph, "moss_olive", pt, notch=pn)
    draw_moss_slate_boulder(c, 25, 66, 11, 7)
    draw_moss_slate_boulder(c, 54, 69, 12, 7)

    # 2. TREE 1 — BACK-RIGHT-CENTER TALL DARK PINE SPIRE (cx=62, apex y=2, base y=67, pine_teal)
    draw_pine_spire(c, cx=62, y_apex=2, y_base=67, max_hw=16, tiers=6, seed=11)

    # 3. TREE 2 — BACK-LEFT STATELY GOLDEN GINKGO (cx=20, crown y=8..44, base y=70, ginkgo_gold)
    tuft_lobe(c, 26, 31, 9, 7, mat="ginkgo_gold", seed=17, tone_shift=-1, sun_crown=False, lower_skirt=True, style="ginkgo")
    draw_limb(c, [(20, 70, 4.1), (20, 60, 3.6), (19, 48, 3.1)], mat="oak_bark", seed=21)
    draw_limb(c, [(18, 67, 2.7), (12, 70, 2.0), (9, 72, 1.5)], mat="oak_bark", seed=23)
    draw_limb(c, [(22, 67, 2.6), (26, 70, 1.9)], mat="oak_bark", lit_bias=-1, seed=27)
    draw_limb(c, [(18, 48, 2.6), (12, 40, 2.0), (9, 32, 1.6)], mat="oak_bark", seed=29)
    draw_limb(c, [(19, 47, 2.5), (19, 35, 2.1), (18, 24, 1.7)], mat="oak_bark", seed=31)
    draw_limb(c, [(21, 48, 2.4), (27, 39, 1.9)], mat="oak_bark", lit_bias=-1, seed=33)
    c.R(18, 49, 4, 3, "oak_bark", 0)

    for cx, cy, rx, ry, sd, ts, sc, ls in (
        (11, 35, 9, 6, 37, 0, True, True), (24, 35, 9, 6, 41, -1, False, True),
        (11, 25, 9, 7, 43, 0, True, False), (24, 25, 10, 7, 47, 0, True, False),
        (16, 15, 9, 7, 53, 0, True, False), (24, 15, 8, 6, 57, 0, True, False),
    ):
        tuft_lobe(c, cx, cy, rx, ry, mat="ginkgo_gold", seed=sd, tone_shift=ts, sun_crown=sc, lower_skirt=ls, style="ginkgo")
    c.R(17, 29, 2, 2, "oak_bark", 2)

    cast_overlap_crevice(c, 31, 35, 9, 14)
    cast_overlap_crevice(c, 51, 36, 10, 15)

    # 4. TREE 3 — MID-CENTER BROAD RUSSET AUTUMN OAK (cx=42, crown y=16..51, base y=73, autumn_amber)
    tuft_lobe(c, 45, 37, 11, 7, mat="autumn_amber", seed=61, tone_shift=-1, sun_crown=False, lower_skirt=True, style="broad")
    draw_limb(c, [(42, 73, 4.6), (42, 62, 4.0), (41, 52, 3.5)], mat="oak_bark", seed=63)
    draw_limb(c, [(39, 69, 3.0), (33, 73, 2.3), (29, 75, 1.6)], mat="oak_bark", seed=67)
    draw_limb(c, [(42, 70, 2.8), (41, 74, 2.2)], mat="oak_bark", seed=71)
    draw_limb(c, [(45, 69, 2.9), (51, 73, 2.2), (55, 75, 1.5)], mat="oak_bark", lit_bias=-1, seed=73)
    draw_limb(c, [(39, 52, 2.8), (32, 45, 2.2), (27, 39, 1.8)], mat="oak_bark", seed=77)
    draw_limb(c, [(41, 51, 2.7), (41, 41, 2.2), (40, 31, 1.8)], mat="oak_bark", seed=79)
    draw_limb(c, [(44, 52, 2.6), (51, 45, 2.1), (56, 39, 1.7)], mat="oak_bark", lit_bias=-1, seed=83)
    c.R(40, 54, 4, 4, "oak_bark", 0)

    for cx, cy, rx, ry, sd, ts, sc, ls in (
        (31, 42, 10, 6, 89, 0, True, True), (50, 42, 10, 6, 93, -1, False, True),
        (31, 32, 10, 7, 97, 0, True, False), (51, 32, 10, 7, 101, 0, True, False),
        (41, 33, 11, 7, 105, 0, True, False), (36, 23, 10, 7, 109, 0, True, False),
        (46, 23, 9, 6, 113, 0, True, False),
    ):
        tuft_lobe(c, cx, cy, rx, ry, mat="autumn_amber", seed=sd, tone_shift=ts, sun_crown=sc, lower_skirt=ls, style="broad")
    for bx, by in ((36, 37), (46, 36), (40, 28)):
        c.R(bx, by, 2, 2, "oak_bark", 2)
        c.P(bx + 1, by + 1, "oak_bark", 0)

    cast_overlap_crevice(c, 67, 45, 11, 13)

    # 5. TREE 4 — FOREGROUND-RIGHT CRIMSON MOUNTAIN MAPLE (cx=76, crown y=28..58, base y=75, maple_crimson)
    tuft_lobe(c, 71, 47, 9, 6, mat="maple_crimson", seed=117, tone_shift=-1, sun_crown=False, lower_skirt=True, style="maple")
    draw_limb(c, [(75, 75, 3.6), (76, 66, 3.1), (78, 57, 2.6)], mat="red_cedar", seed=121)
    draw_limb(c, [(73, 72, 2.4), (68, 75, 1.8), (64, 76, 1.4)], mat="red_cedar", seed=127)
    draw_limb(c, [(77, 72, 2.5), (83, 75, 1.9), (87, 76, 1.4)], mat="red_cedar", lit_bias=-1, seed=131)
    draw_limb(c, [(76, 58, 2.3), (68, 51, 1.8), (63, 47, 1.5)], mat="red_cedar", seed=137)
    draw_limb(c, [(78, 57, 2.2), (76, 47, 1.8), (74, 40, 1.5)], mat="red_cedar", seed=139)
    draw_limb(c, [(79, 58, 2.2), (86, 51, 1.8)], mat="red_cedar", lit_bias=-1, seed=143)
    c.R(75, 57, 4, 2, "red_cedar", 0)

    tuft_lobe(c, 84, 50, 9, 6, mat="maple_crimson", seed=149, tone_shift=-1, sun_crown=False, lower_skirt=True, style="maple")
    tuft_lobe(c, 67, 49, 10, 6, mat="maple_crimson", seed=153, lower_skirt=True, style="maple")
    tuft_lobe(c, 83, 41, 10, 6, mat="maple_crimson", seed=157, lower_skirt=False, style="maple")
    tuft_lobe(c, 68, 40, 10, 6, mat="maple_crimson", seed=163, lower_skirt=False, style="maple")
    tuft_lobe(c, 76, 34, 10, 6, mat="maple_crimson", seed=167, lower_skirt=False, style="maple")
    for bx, by in ((72, 46), (80, 46), (75, 39)):
        c.R(bx, by, 2, 2, "red_cedar", 3)
        c.P(bx + 1, by + 1, "red_cedar", 1)

    # Flat 2:1 foreshortened fallen leaf carpet resting naturally on the moss floor around all 4 trees' roots
    carpet_leaves(
        c,
        [
            (11, 65, 6, "ginkgo_gold", 4), (15, 64, 5, "ginkgo_gold", 5), (15, 70, 6, "ginkgo_gold", 3),
            (32, 67, 6, "autumn_amber", 4), (35, 66, 5, "ginkgo_gold", 4), (46, 67, 7, "autumn_amber", 5),
            (48, 70, 6, "autumn_amber", 3), (66, 68, 7, "maple_crimson", 5), (68, 71, 6, "maple_crimson", 4),
            (79, 69, 7, "maple_crimson", 5), (81, 71, 6, "autumn_amber", 4),
        ],
    )

    for tx, ty, tw, th in ((12, 9, 5, 2), (19, 9, 5, 2), (5, 20, 5, 2)):
        pad(c, tx, ty, tw, th, "ginkgo_gold", 5, notch=3)
    for tx, ty, tw, th in ((31, 17, 6, 3), (40, 17, 5, 2), (24, 27, 5, 3)):
        pad(c, tx, ty, tw, th, "autumn_amber", 5, notch=3)
    for tx, ty, tw, th in ((69, 29, 6, 3), (61, 35, 5, 3), (76, 30, 5, 2)):
        pad(c, tx, ty, tw, th, "maple_crimson", 6, notch=3)

    polish_canvas(c, pinhole_max_y=71)
    c.foot_shadow(9, 73, 78, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(26, 75, 62, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-grove-autumn-duo", build_grove_autumn_duo),
        ("bd-eco-grove-autumn-grand", build_grove_autumn_grand),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
