#!/usr/bin/env python3
"""Derek Yu v3.1 + OPRN v5 generator for beodeul_city micro-batch bd_eco_b19.

Target (1 sprite):
  - bd-eco-elder-conifer-king (80x96 px = 5x6 tiles):
    Towering 3/4 ancient conifer king with heavy sweeping boughs and root-flared base.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

BATCH_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b19"
PIECES_DIR = BATCH_DIR / "pieces"
PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
TARGETS = {"bd-eco-elder-conifer-king"}


def draw_thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str = "bark",
    tones: tuple[int, int, int, int] = (3, 2, 1, 0),
) -> None:
    """Sculpt a chunky (>=3-6px) 3/4 wooden limb or root along (x, y, radius) points."""
    lit_t, mid_t, shd_t, deep_t = tones
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ir = int(math.ceil(rad)) + 1
            for oy in range(-ir, ir + 1):
                for ox in range(-ir, ir + 1):
                    if math.hypot(ox, oy) > rad:
                        continue
                    proj = (ox * -0.68 + oy * -0.73) / max(1.0, rad)
                    t = lit_t if proj > 0.34 else mid_t if proj > -0.12 else shd_t if proj > -0.54 else deep_t
                    c.P(int(round(cx + ox)), int(round(cy + oy)), mat, t)


def draw_mossy_boulder(c: MaterialCanvas, x0: int, y0: int, w: int, h: int, *, bright: bool = True) -> None:
    """Sculpt a faceted 3/4 slate boulder with a 42% lit top plane and moss cushion."""
    top_h = max(3, int(round(h * 0.42)))
    for dy in range(h):
        corner = (2 - dy) if dy < 2 else (dy - (h - 3)) if dy >= h - 2 else 0
        for dx in range(corner, w - corner):
            if dy < top_h:
                t = (4 if bright else 3) if (dx < w * 0.62 or dy == top_h - 1) else (3 if bright else 2)
            else:
                t = 2 if dx < w * 0.34 else 1 if dx < w * 0.70 else 0
                if dy >= h - 2:
                    t = 0
            c.P(x0 + dx, y0 + dy, "stone", t)
    mw = max(4, w - 4)
    for dx in range(mw):
        th = 3 if ((dx + 1) // 3) % 2 == 0 else 2
        for dy in range(th):
            if c.on(x0 + 1 + dx, y0 + dy):
                t = 4 if (dy == 0 and dx < mw * 0.65) else (3 if dy < th - 1 else 2)
                c.P(x0 + 1 + dx, y0 + dy, "moss", t)


def draw_tuft_pad(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, tone: int, mat: str = "foliage") -> None:
    """Stamp a crisp stepped polygonal pixel tuft (2-5px flat edges, NOT a smooth circle)."""
    for dy in range(-ry, ry + 1):
        ay = abs(dy)
        # Stepped pixel chamfer rather than smooth radial curve
        shrink = 0 if ay <= ry // 2 else (ay - ry // 2) * max(1, rx // max(2, ry))
        span = max(1, rx - shrink)
        for dx in range(-span, span + 1):
            c.P(cx + dx, cy + dy, mat, tone)


def draw_sweeping_frond(
    c: MaterialCanvas,
    x0: int,
    y_peak: int,
    w: int,
    thick: int,
    *,
    sweep: str = "center",
    tier_lit: int = 2,
    seed: int = 0,
    cast_shadow: bool = True,
) -> None:
    """Sculpt a 3/4 sweeping conifer bough out of staggered overlapping shingle tufts.

    - Outer wing tips taper into crisp horizontal/sweeping conifer frond fingers.
    - Staggered horizontal shingle rows prevent vertical corduroy striping.
    - Strictly obeys sel-out: sunlit top-left crowns stay in tones 3..4 (never 0..1).
    """
    half_t = max(3, thick // 2)

    def spine(u: float) -> float:
        drop_scale = max(3.5, thick * 0.60)
        if sweep == "left":
            # Sweeps down-left from trunk (u=1) and kicks gently out at the wingtip (u<0.15)
            d = ((1.0 - u) ** 1.25) * drop_scale - (1.2 if u < 0.14 else 0.0)
        elif sweep == "right":
            d = (u ** 1.25) * (drop_scale + 1.4) - (1.0 if u > 0.86 else 0.0)
        else:
            d = (abs(u - 0.40) / 0.60) ** 1.55 * (drop_scale * 0.58)
        return y_peak + half_t + d

    # 0. Cast deep overhang shadow onto trunk or lower bough tier beneath this frond
    if cast_shadow:
        for dx in range(2, w - 2):
            u = dx / max(1.0, w - 1)
            taper = math.sin(math.pi * min(0.96, max(0.04, u))) ** 0.55
            bot_y = int(round(spine(u) + half_t * taper))
            for sy in range(bot_y, bot_y + 3):
                g = c.get(x0 + dx, sy)
                if g is not None:
                    c.P(x0 + dx, sy, g[0], max(0, g[1] - 2))

    # 1. Base tapered bough volume + drooping serrated skirt fingers (tones 0..2)
    step_w = 4
    n_steps = max(3, (w + step_w - 1) // step_w)
    for k in range(n_steps):
        u = (k + 0.5) / n_steps
        cx = x0 + int(round(u * (w - 1)))
        cy = int(round(spine(u)))
        taper = math.sin(math.pi * min(0.95, max(0.05, u))) ** 0.52
        ry = max(2, int(round(half_t * taper)))
        rx = 3 if (0 < k < n_steps - 1) else 2
        droop = (2 if (k + seed) % 2 == 0 else 0) if (0 < k < n_steps - 1) else 0
        # Shaded under-skirt tuft (tones 0..1 on bottom/right, tone 2 toward sunlit left)
        under_t = 0 if (u > 0.52 or tier_lit == 0 or (k + seed) % 2 == 1) else 1
        if sweep == "left" and u < 0.30 and tier_lit >= 2:
            under_t = 1
        draw_tuft_pad(c, cx, cy + max(1, ry // 2) + droop // 2, rx, max(2, ry // 2 + (droop + 1) // 2), under_t)
        # Core evergreen body (tones 2..3)
        body_t = 3 if (tier_lit >= 2 and u < 0.55) else 2
        if sweep == "right" and u > 0.72:
            body_t = min(body_t, 2 if tier_lit >= 2 else 1)
        draw_tuft_pad(c, cx, cy, rx + 1, max(2, ry - 1), body_t)

    # 2. Staggered mid-shingle needle clusters (offset by half-step so zero vertical stripes!)
    for k in range(n_steps - 1):
        u = (k + 1.0) / n_steps
        cx = x0 + int(round(u * (w - 1)))
        cy = int(round(spine(u))) - 1
        taper = math.sin(math.pi * min(0.94, max(0.06, u))) ** 0.55
        ry = max(2, int(round(half_t * 0.55 * taper)))
        shingle_t = 3 if (u < 0.66 and tier_lit >= 1) else 2
        if tier_lit >= 3 and u < 0.45:
            shingle_t = 4
        draw_tuft_pad(c, cx, cy, 3, ry, shingle_t)

    # 3. True 3/4 sunlit upper needle deck (top-left plane, tones 3..5, zero dark outline!)
    for k in range(n_steps):
        u = (k + 0.45) / n_steps
        if sweep == "right" and u > 0.84 and tier_lit == 0:
            continue
        cx = x0 + int(round(u * (w - 1)))
        taper = math.sin(math.pi * min(0.94, max(0.06, u))) ** 0.55
        ry_full = max(2, int(round(half_t * taper)))
        deck_cy = int(round(spine(u))) - max(1, ry_full // 2)
        deck_ry = max(2, int(round(ry_full * 0.48)))
        if tier_lit >= 2 and u < 0.68:
            deck_t = 4
        elif tier_lit >= 1 and u < 0.52:
            deck_t = 4
        else:
            deck_t = 3
        draw_tuft_pad(c, cx, deck_cy, 3 if 0 < k < n_steps - 1 else 2, deck_ry, deck_t)

        # Sunlit crest catchlight tufts (tone 5) buffered 1px inside sunlit upper deck
        if tier_lit >= 2 and u < (0.58 if sweep != "right" else 0.40) and (k + seed) % 2 == 0 and k < n_steps - 1:
            hl_w = 4 if tier_lit >= 3 else 3
            hl_h = 3 if tier_lit >= 3 else 2
            c.R(cx - 1, deck_cy, hl_w, hl_h, "foliage", 5)


def draw_trunk_and_roots(c: MaterialCanvas) -> None:
    """Sculpt the colossal furrowed trunk, root-flare buttresses, boulders, moss & fungi."""
    # Grounded 2-3px opaque contact shadow contoured under root flare & boulders
    c.foot_shadow(15, 90, 51, h=3, mat="foliage", t=0)
    c.foot_shadow(23, 92, 35, h=2, mat="foliage", t=0)
    c.foot_shadow(32, 93, 17, h=2, mat="foliage", t=0)

    # Mossy slate boulders locked inside the ancient root grip
    draw_mossy_boulder(c, 55, 81, 11, 10, bright=False)
    draw_mossy_boulder(c, 15, 79, 15, 12, bright=True)

    # Outer lateral buttress roots wrapping over boulders
    draw_thick_limb(c, [(35, 72, 3.2), (26, 76, 2.8), (19, 79, 2.3), (17, 85, 1.8)], "bark", (3, 2, 1, 0))
    draw_thick_limb(c, [(45, 73, 3.2), (54, 78, 2.7), (61, 83, 2.2), (64, 88, 1.8)], "bark", (2, 1, 1, 0))

    # Towering central furrowed trunk column (y=18..90), proud 15-19px wide lower trunk
    for y in range(18, 91):
        tn = max(0.0, (y - 18) / 72.0)
        flare = 0.0 if y < 64 else ((y - 64) / 26.0) ** 1.65 * 5.4
        hw = 4.0 + tn * 3.8 + flare
        cx = 40.3 - math.sin(tn * 2.5) * 0.9
        xs, xe = int(round(cx - hw)), int(round(cx + hw))
        span = max(1, xe - xs)
        for x in range(xs, xe + 1):
            u = (x - xs) / span
            ridge = ((x + y // 8) // 3) % 3
            if u < 0.22:
                t = 3 if (y > 60 or ridge != 2) else 2
            elif u < 0.50:
                t = 3 if (ridge == 0 and (y // 5) % 3 != 0) else 2
            elif u < 0.75:
                t = 1 if (ridge == 1 and (y // 5) % 2 == 0) else 2
            else:
                t = 0 if (u > 0.85 or ridge == 2) else 1
            c.P(x, y, "bark", t)

    # Chunky vertical bark crevices & staggered 3/4 root-crotch hollow (shows inner wall!)
    c.R(35, 63, 2, 11, "bark", 1)
    c.R(43, 62, 2, 13, "bark", 0)
    c.R(38, 74, 5, 8, "bark", 0)
    c.R(38, 75, 2, 6, "bark", 1)  # 3/4 inner left side-wall thickness
    c.R(37, 73, 5, 2, "bark", 2)
    c.R(36, 75, 2, 6, "bark", 3)

    # Foreground 3/4 sprawling buttress roots
    draw_thick_limb(c, [(35, 75, 3.6), (30, 82, 3.1), (26, 88, 2.6), (23, 91, 2.0)], "bark", (3, 2, 1, 0))
    draw_thick_limb(c, [(40, 79, 3.5), (39, 86, 3.0), (38, 92, 2.3)], "bark", (3, 2, 1, 0))
    draw_thick_limb(c, [(44, 76, 3.6), (49, 83, 3.0), (53, 89, 2.5), (56, 91, 1.9)], "bark", (2, 2, 1, 0))

    # Heavy sweeping primary bough arms emerging from trunk + weathered deadwood snag
    draw_thick_limb(c, [(35, 60, 3.2), (24, 63, 2.6), (14, 66, 2.0)], "bark", (3, 2, 1, 0))
    draw_thick_limb(c, [(45, 61, 3.2), (56, 64, 2.6), (65, 68, 2.0)], "bark", (2, 1, 0, 0))
    draw_thick_limb(c, [(36, 44, 2.7), (23, 47, 2.1)], "bark", (3, 2, 1, 0))
    draw_thick_limb(c, [(56, 46, 2.4), (67, 45, 2.0), (73, 42, 1.6)], "wood", (3, 2, 1, 0))
    c.R(72, 40, 3, 2, "wood", 3)

    # Stepped moss pads & tiered shelf/bracket fungi on shaded right buttress
    c.R(29, 81, 5, 3, "moss", 3)
    c.R(30, 80, 4, 2, "moss", 4)
    c.R(41, 84, 5, 3, "moss", 2)
    c.R(42, 83, 3, 2, "moss", 3)
    c.R(45, 74, 5, 2, "fungi", 3)
    c.R(46, 75, 5, 2, "fungi", 2)
    c.R(45, 76, 5, 1, "fungi", 0)
    c.R(48, 79, 6, 2, "fungi", 2)
    c.R(49, 78, 4, 2, "fungi", 3)
    c.R(48, 81, 6, 1, "fungi", 0)


def clean_micro_speckles(c: MaterialCanvas) -> None:
    """Guarantee zero 1px transparent whiskers and zero 1px isolated tone confetti."""
    for _ in range(2):
        whiskers = [
            (x, y)
            for y in range(c.h)
            for x in range(c.w)
            if c.on(x, y) and sum(c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))) <= 1
        ]
        for x, y in whiskers:
            c.P(x, y, None)

    for _ in range(2):
        fixes: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                mat, tone = cur
                nbrs = [c.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [n for n in nbrs if n is not None]
                if any(n == cur for n in valid):
                    continue
                same_m = [n[1] for n in valid if n[0] == mat]
                if same_m:
                    fixes.append((x, y, mat, max(set(same_m), key=same_m.count)))
                elif valid:
                    fixes.append((x, y, valid[0][0], valid[0][1]))
        for x, y, m, t in fixes:
            c.P(x, y, m, t)


def build_elder_conifer_king(ramps: PaletteRamps) -> MaterialCanvas:
    """Build 80x96 bd-eco-elder-conifer-king in Derek Yu v3.1 + OPRN v5 craft."""
    c = MaterialCanvas(80, 96, ramps)

    # 1. Deep interior back-canopy masses behind trunk (prevents interior pinholes)
    draw_sweeping_frond(c, 12, 50, 56, 14, sweep="center", tier_lit=0, seed=1, cast_shadow=False)
    draw_sweeping_frond(c, 16, 35, 48, 13, sweep="center", tier_lit=0, seed=2, cast_shadow=False)
    draw_sweeping_frond(c, 22, 21, 36, 12, sweep="center", tier_lit=0, seed=3, cast_shadow=False)

    # 2. Monumental trunk, root-flare buttresses, mossy boulders, shelf fungi & bough arms
    draw_trunk_and_roots(c)

    # 3. Tier 1: Wide sweeping lower wing-boughs + high central collar revealing proud trunk
    draw_sweeping_frond(c, 3, 55, 33, 14, sweep="left", tier_lit=1, seed=0)
    draw_sweeping_frond(c, 45, 57, 32, 14, sweep="right", tier_lit=0, seed=1)
    draw_sweeping_frond(c, 24, 51, 31, 11, sweep="center", tier_lit=1, seed=2)

    # 4. Tier 2: Grand mid-lower sweeping evergreen mantle
    draw_sweeping_frond(c, 7, 40, 34, 13, sweep="left", tier_lit=2, seed=1)
    draw_sweeping_frond(c, 41, 42, 30, 13, sweep="right", tier_lit=0, seed=0)
    draw_sweeping_frond(c, 21, 39, 36, 12, sweep="center", tier_lit=2, seed=2)

    # 5. Tier 3: Upper-mid sweeping boughs (leaving a subtle dark trunk glimpse under tier 4)
    draw_sweeping_frond(c, 12, 26, 29, 12, sweep="left", tier_lit=2, seed=0)
    draw_sweeping_frond(c, 40, 28, 27, 12, sweep="right", tier_lit=1, seed=1)
    draw_sweeping_frond(c, 24, 26, 30, 11, sweep="center", tier_lit=2, seed=3)

    # 6. Tier 4: Sunlit upper crown shoulders
    draw_sweeping_frond(c, 18, 15, 24, 11, sweep="left", tier_lit=3, seed=1)
    draw_sweeping_frond(c, 39, 17, 22, 11, sweep="right", tier_lit=1, seed=0)
    draw_sweeping_frond(c, 26, 14, 26, 10, sweep="center", tier_lit=3, seed=2)

    # 7. Tier 5: Wind-sculpted ancient monarch spire crest (y=3..15)
    draw_sweeping_frond(c, 24, 7, 16, 8, sweep="left", tier_lit=3, seed=0)
    draw_sweeping_frond(c, 39, 8, 16, 8, sweep="right", tier_lit=2, seed=1)
    draw_sweeping_frond(c, 30, 3, 18, 9, sweep="center", tier_lit=3, seed=0)

    clean_micro_speckles(c)
    return c


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for slug, fn in {"bd-eco-elder-conifer-king": build_elder_conifer_king}.items():
        if slug in TARGETS:
            out = fn(ramps).save(PIECES_DIR / f"{slug}.png")
            print(f"Generated {out}")


if __name__ == "__main__":
    main()
