#!/usr/bin/env python3
"""beodeul_city forest ecosystem micro-batch bd_eco_b02 generator (OPRN v5 + Derek Yu v3.1).

Generates ONLY the 2 target pine sprites without touching pre-existing unrelated PNGs:
  - bd-eco-tree-pine-layered.png (48x64, 3x4 tiles, 버들 층가지 소나무)
  - bd-eco-tree-pine-rugged.png  (48x48, 3x3 tiles, 버들 바위턱 굽은솔)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b02/pieces"
TARGETS = ("bd-eco-tree-pine-layered", "bd-eco-tree-pine-rugged")


def draw_tuft_fan(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, *,
    top_t: int = 5, upper_t: int = 4, mid_t: int = 3, low_t: int = 2,
    shade_t: int = 1, deep_t: int = 0, mat: str = "foliage",
    notch_seed: int = 0, sun_left: bool = True,
) -> None:
    """Sculpt a stepped horizontal pine-needle fan cluster (zero radial rings, zero top-left dark outline)."""
    w, h = max(6, int(w)), max(5, int(h))
    for dy in range(h):
        if dy == 0:
            inset_l, inset_r = max(2, w // 4), max(2, w // 4 + (notch_seed % 2))
        elif dy == 1:
            inset_l, inset_r = max(1, w // 7), max(1, w // 6)
        elif dy == h - 2:
            inset_l, inset_r = 1, 1
        elif dy == h - 1:
            inset_l, inset_r = max(2, w // 5), max(2, w // 6)
        else:
            band = (dy + notch_seed) // 2
            inset_l = 0 if (band % 2 == 0) else 1
            inset_r = 0 if ((band + 1) % 2 == 0) else 1

        x0, x1 = x + inset_l, x + w - inset_r
        span = x1 - x0
        if span < 2:
            continue

        rel_y = dy / float(max(1, h - 1))
        for dx in range(span):
            px, py = x0 + dx, y + dy
            rel_x = dx / float(max(1, span - 1))
            finger = ((dx + notch_seed * 2) // 3) % 3

            if dy == 0:
                t = top_t if (sun_left and 0.12 <= rel_x <= 0.58) else upper_t
                if rel_x > 0.78:
                    t = mid_t
            elif rel_y < 0.36:
                base = top_t if (sun_left and rel_x < 0.44 and finger != 2) else upper_t
                if rel_x > 0.72:
                    base = mid_t
                _, ct = tex_cluster(px, py, mat, base, s=17 + notch_seed, scale=3, amt=0.24)
                t = max(mid_t, min(top_t, ct))
            elif rel_y < 0.68:
                if sun_left and rel_x < 0.26 and finger == 0:
                    t = upper_t
                elif rel_x < 0.62:
                    t = mid_t if (finger != 2) else low_t
                else:
                    t = low_t if (rel_x < 0.84) else shade_t
            elif dy < h - 1:
                if sun_left and rel_x < 0.24:
                    t = low_t
                elif rel_x < 0.66:
                    t = shade_t if (finger != 0) else low_t
                else:
                    t = deep_t if (rel_x > 0.80) else shade_t
            else:
                seg = ((dx + notch_seed) // 3) % 4
                if seg == 3 and span >= 8 and 2 <= dx <= span - 3:
                    continue
                t = shade_t if (sun_left and rel_x < 0.30) else deep_t

            c.P(px, py, mat, t)


def draw_pine_tier(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *,
    bright: int = 5, shade_shift: int = 0, seed: int = 0,
) -> None:
    """Build one multi-lobed 3/4 horizontal pine cloud-pad from 5 overlapping stepped tuft fans."""
    t_top = max(3, min(5, bright + shade_shift))
    t_up = max(3, min(4, 4 + shade_shift))
    t_mid = max(2, min(3, 3 + shade_shift))
    t_low = max(1, min(2, 2 + shade_shift))
    t_shd, t_deep = 1, 0
    w_main, h_main = rx * 2, max(6, ry * 2)

    draw_tuft_fan(
        c, cx - rx // 5, cy - ry + 1, max(7, int(w_main * 0.65)), max(5, int(h_main * 0.78)),
        top_t=t_up, upper_t=t_mid, mid_t=t_low, low_t=t_shd, shade_t=t_shd, deep_t=t_deep,
        notch_seed=seed + 1, sun_left=False,
    )
    draw_tuft_fan(
        c, cx - rx, cy - ry // 3, max(7, int(w_main * 0.62)), max(5, int(h_main * 0.78)),
        top_t=t_top, upper_t=t_up, mid_t=t_mid, low_t=t_low, shade_t=t_shd, deep_t=t_deep,
        notch_seed=seed + 2, sun_left=True,
    )
    draw_tuft_fan(
        c, cx - rx // 7, cy - ry // 4, max(7, int(w_main * 0.60)), max(5, int(h_main * 0.80)),
        top_t=t_up, upper_t=t_mid, mid_t=t_low, low_t=t_shd, shade_t=t_shd, deep_t=t_deep,
        notch_seed=seed + 3, sun_left=False,
    )
    c.R(cx - 1, cy + max(1, ry // 3), max(3, rx // 2), 2, "foliage", t_shd)
    c.R(cx + 1, cy + max(1, ry // 3) + 1, max(2, rx // 3), 1, "foliage", t_deep)
    draw_tuft_fan(
        c, cx - int(rx * 0.76), cy - ry, max(7, int(w_main * 0.72)), max(5, int(h_main * 0.78)),
        top_t=t_top, upper_t=t_up, mid_t=t_mid, low_t=t_low, shade_t=t_shd, deep_t=t_deep,
        notch_seed=seed + 4, sun_left=True,
    )
    crest_w = max(3, int(rx * 0.62))
    c.R(cx - int(rx * 0.52), cy - ry + 1, crest_w, 2, "foliage", t_top)
    c.R(cx - int(rx * 0.36), cy - ry + 3, max(3, crest_w - 1), 1, "foliage", t_up)


def draw_wood_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *, mat: str = "bark", seed: int = 0,
) -> None:
    """Draw a chunky >=2-9px 3D furrowed trunk, crooked pine bough, or gripping root."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dx_seg, dy_seg = x1 - x0, y1 - y0
        steps = max(1, int(math.ceil(max(abs(dx_seg), abs(dy_seg)) * 1.6)))
        horiz = abs(dx_seg) > abs(dy_seg) * 1.15

        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + dx_seg * u, y0 + dy_seg * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            if horiz:
                y_start, px = int(round(cy)) - half, int(round(cx))
                for k in range(w):
                    py = y_start + k
                    if k == 0:
                        t = 3 if (w >= 3 and ((px // 3 + seed) % 3 != 2)) else 2
                    elif k == w - 1:
                        t = 0
                    elif k == 1 and w >= 4:
                        t = 2
                    else:
                        t = 1
                    c.P(px, py, mat, t)
                    c.P(px + 1, py, mat, t)
            else:
                x_start, py = int(round(cx)) - half, int(round(cy))
                for k in range(w):
                    px = x_start + k
                    rel = k / float(max(1, w - 1))
                    plate = ((py + k * 2 + seed) // 3) % 4
                    if k == 0:
                        t = 3 if (w >= 4 and plate != 3) else 2
                    elif k == w - 1:
                        t = 0
                    elif rel < 0.42:
                        t = 3 if (w >= 6 and plate == 0) else 2
                    elif rel < 0.72:
                        t = 0 if (w >= 6 and k == (w // 2) and ((py + seed) // 3) % 2 == 0) else 1
                    else:
                        t = 1 if (plate == 1 and k < w - 2) else 0
                    c.P(px, py, mat, t)


def clean_single_speckles(c: MaterialCanvas) -> None:
    """Eliminate any accidental 1px isolated alpha pixel or 1px single-tone confetti island."""
    for y in range(c.h):
        for x in range(c.w):
            if c.on(x, y) and not any(c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                c.P(x, y, None)

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            cur = snap[y][x]
            if cur is None:
                continue
            nbrs = [snap[y + oy][x + ox] for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy)]
            if any(n == cur for n in nbrs):
                continue
            orth = [snap[y + oy][x + ox] for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if snap[y + oy][x + ox] is not None]
            if len(orth) >= 3:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_pine_layered(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-tree-pine-layered (48x64, 3x4 tiles): Sculpted 3/4 spreading pine with horizontal needle pads."""
    c = MaterialCanvas(48, 64, ramps)

    # Back-layer needle pads (shaded atmospheric depth behind trunk & boughs)
    draw_pine_tier(c, cx=33, cy=25, rx=10, ry=4, bright=4, shade_shift=-1, seed=11)
    draw_pine_tier(c, cx=16, cy=18, rx=9, ry=4, bright=4, shade_shift=-1, seed=23)

    # Grounded root collar fill + S-curved warm furrowed pine trunk + flared exposed roots
    c.R(14, 57, 21, 2, "foliage", 0)
    c.R(17, 56, 15, 3, "bark", 0)
    draw_wood_limb(c, [(26, 53, 4), (32, 56, 3), (37, 58, 2)], seed=3)
    draw_wood_limb(c, [(21, 53, 4), (15, 56, 3), (11, 58, 2)], seed=5)
    draw_wood_limb(
        c, [(24, 56, 9), (24, 50, 7), (23, 44, 6), (21, 35, 6), (22, 27, 5), (24, 19, 4), (23, 12, 3)],
        seed=7,
    )
    draw_wood_limb(c, [(22, 54, 4), (19, 58, 3), (17, 60, 3)], seed=9)
    draw_wood_limb(c, [(26, 54, 4), (29, 58, 3), (31, 60, 3)], seed=13)

    # Mossy tuft tucked into the front root hollow
    c.R(21, 56, 5, 2, "moss", 3)
    c.R(22, 55, 3, 1, "moss", 4)
    c.R(21, 58, 6, 2, "moss", 1)

    # Crooked lateral pine boughs bridging open air gaps between horizontal tiers
    draw_wood_limb(c, [(22, 45, 4), (16, 41, 3), (10, 38, 3)], seed=17)
    draw_wood_limb(c, [(24, 46, 4), (31, 43, 3), (37, 41, 2)], seed=19)
    draw_wood_limb(c, [(21, 30, 4), (15, 26, 3), (11, 24, 2)], seed=21)
    draw_wood_limb(c, [(23, 31, 3), (32, 29, 3), (37, 29, 2)], seed=25)
    draw_wood_limb(c, [(24, 18, 3), (18, 13, 3)], seed=27)
    draw_wood_limb(c, [(24, 18, 3), (30, 13, 3)], seed=29)
    c.R(20, 31, 5, 2, "bark", 0)
    c.R(22, 15, 4, 2, "bark", 0)

    # Foreground & midground staggered horizontal needle pads (층가지)
    draw_pine_tier(c, cx=36, cy=39, rx=9, ry=4, bright=5, shade_shift=0, seed=31)
    draw_pine_tier(c, cx=11, cy=35, rx=9, ry=5, bright=5, shade_shift=0, seed=37)
    draw_pine_tier(c, cx=35, cy=28, rx=10, ry=4, bright=5, shade_shift=0, seed=41)
    draw_pine_tier(c, cx=13, cy=23, rx=10, ry=4, bright=5, shade_shift=0, seed=47)
    draw_pine_tier(c, cx=24, cy=26, rx=8, ry=4, bright=5, shade_shift=0, seed=53)
    draw_pine_tier(c, cx=28, cy=11, rx=9, ry=4, bright=5, shade_shift=0, seed=59)
    draw_pine_tier(c, cx=20, cy=9, rx=10, ry=5, bright=5, shade_shift=0, seed=61)

    c.foot_shadow(11, 59, 27, h=2, mat="foliage", t=0)
    c.foot_shadow(15, 60, 19, h=2, mat="foliage", t=0)
    clean_single_speckles(c)
    return c


def draw_slate_outcrop(c: MaterialCanvas) -> None:
    """Sculpt a natural multi-faceted 3/4 mossy slate boulder (x=11..44, y=24..44) with ~40% sunlit top plane."""
    c.poly(
        [(18, 25), (34, 24), (40, 27), (43, 33), (44, 40), (40, 43), (13, 44), (11, 38), (14, 30)],
        lambda x, y: ("stone", 2 if x < 31 else 1),
    )
    c.poly(
        [(18, 25), (34, 24), (40, 27), (38, 31), (31, 33), (19, 32), (15, 29)],
        lambda x, y: ("stone", 4 if (x + y < 58) else 3),
    )
    c.R(20, 25, 11, 4, "stone", 4)
    c.R(20, 30, 12, 2, "stone", 4)
    c.R(31, 26, 7, 4, "stone", 3)

    c.poly(
        [(14, 32), (21, 32), (21, 36), (12, 37), (12, 34)],
        lambda x, y: ("stone", 4 if x < 18 else 3),
    )
    c.R(12, 37, 9, 5, "stone", 2)
    c.R(12, 37, 8, 1, "stone", 1)

    c.R(20, 32, 12, 1, "stone", 1)
    c.R(21, 34, 9, 4, "stone", 2)
    c.R(22, 34, 7, 1, "stone", 3)
    c.R(33, 31, 7, 5, "stone", 2)
    c.R(34, 31, 5, 1, "stone", 3)
    c.R(33, 36, 9, 5, "stone", 1)
    c.R(21, 39, 11, 4, "stone", 1)

    c.line(23, 32, 22, 43, "stone", 0)
    c.line(24, 33, 23, 43, "stone", 0)
    c.line(32, 32, 34, 42, "stone", 0)
    c.line(33, 33, 35, 42, "stone", 0)
    c.R(38, 38, 5, 5, "stone", 0)
    c.R(25, 42, 16, 2, "stone", 0)
    c.R(13, 43, 12, 1, "stone", 0)

    c.R(16, 26, 9, 3, "moss", 3)
    c.R(17, 25, 6, 2, "moss", 4)
    c.R(18, 25, 3, 1, "moss", 5)
    c.R(17, 29, 7, 1, "moss", 2)
    c.R(33, 28, 6, 3, "moss", 3)
    c.R(34, 27, 4, 2, "moss", 4)
    c.R(33, 31, 6, 1, "moss", 1)
    c.R(13, 35, 5, 2, "moss", 4)
    c.R(14, 37, 4, 1, "moss", 2)


def build_pine_rugged(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-tree-pine-rugged (48x48, 3x3 tiles): Crooked 3/4 mountain pine gripping mossy slate stone."""
    c = MaterialCanvas(48, 48, ramps)
    draw_slate_outcrop(c)
    c.R(35, 25, 5, 2, "stone", 2)

    draw_wood_limb(c, [(19, 26, 4), (15, 30, 3), (14, 35, 3), (11, 40, 3), (10, 44, 3)], seed=3)
    draw_wood_limb(c, [(21, 27, 4), (22, 33, 3), (21, 39, 3), (20, 44, 3)], seed=7)
    draw_wood_limb(c, [(23, 26, 4), (28, 28, 3), (30, 33, 3), (29, 39, 2)], seed=11)
    c.R(15, 31, 2, 5, "stone", 1)
    c.R(25, 29, 4, 1, "stone", 2)
    c.R(31, 31, 2, 7, "stone", 0)

    draw_pine_tier(c, cx=28, cy=13, rx=9, ry=4, bright=4, shade_shift=-1, seed=15)
    draw_wood_limb(
        c, [(21, 27, 6), (18, 23, 5), (14, 19, 5), (15, 14, 4), (20, 10, 4), (23, 7, 3)],
        seed=19,
    )
    draw_wood_limb(c, [(17, 15, 4), (26, 17, 3), (35, 19, 3)], seed=23)
    draw_wood_limb(c, [(14, 19, 4), (9, 22, 3)], seed=29)
    c.R(14, 15, 4, 2, "bark", 0)
    c.R(24, 16, 4, 2, "bark", 0)

    draw_pine_tier(c, cx=36, cy=20, rx=9, ry=4, bright=5, shade_shift=0, seed=33)
    draw_pine_tier(c, cx=9, cy=24, rx=7, ry=4, bright=5, shade_shift=0, seed=39)
    draw_pine_tier(c, cx=12, cy=15, rx=9, ry=4, bright=5, shade_shift=0, seed=43)
    draw_pine_tier(c, cx=22, cy=7, rx=10, ry=4, bright=5, shade_shift=0, seed=51)

    c.foot_shadow(9, 44, 34, h=2, mat="foliage", t=0)
    c.foot_shadow(12, 45, 29, h=2, mat="foliage", t=0)
    clean_single_speckles(c)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "bd-eco-tree-pine-layered": build_pine_layered,
        "bd-eco-tree-pine-rugged": build_pine_rugged,
    }
    for sprite_id in TARGETS:
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builders[sprite_id](ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
