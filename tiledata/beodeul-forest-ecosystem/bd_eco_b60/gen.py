#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b60 (1 sprite).

Generates ONLY:
  - bd-eco-elder-ranger-lookout.png (96x96 px = 6x6 tiles, 버들 숲지기 나무위 망루거목)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b60/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with optional corner notches (zero smooth circles)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_oak_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    max_t: int = 4,
    lit_bias: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical oak trunk, thick bough, or splayed root buttress."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.7)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 4 + px // 2) % 3
                    if rel < 0.22:
                        tone = 4 + lit_bias
                    elif rel < 0.48:
                        tone = (4 if (plate == 0 and rel < 0.34) else 3) + lit_bias
                    elif rel < 0.74:
                        tone = (1 if (rad >= 4.2 and plate == 2 and 0.56 < rel < 0.68) else 2) + min(0, lit_bias)
                    elif rel < 0.89:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(max_t, tone)))


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt one 3D multi-tuft Keyaki/Oak foliage lobe from deeply-overlapped jagged 2-5px leaf shelves."""
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 6, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 6, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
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
                if w_b >= 8 and (dy in (0, h_b - 1)) and (dx in (1, w_b - 2)):
                    continue
                px, py = bx + dx, by + dy
                if 2 <= px < c.w - 2 and 2 <= py < c.h - 2:
                    pts.add((px, py))

    # Soft 1-step leaf pocket shadow cast onto background foliage above
    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("oak_foliage", "lush_green"):
                c.P(px, py - 1, "oak_foliage", max(1, min(5, g[1] - 1)))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        t = (5 if sun_crown else 4) if score > 0.52 else 4 if score > 0.14 else 3 if score > -0.24 else 2 if score > -0.60 else 1
        _, ct = tex_cluster(px, py, "oak_foliage", t + tone_shift, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.42:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, 4 if sun_crown else 3)
        c.P(px, py, "oak_foliage", tone)

    # Crisp foreground Keyaki leaf-tuft shelves (4-6px wide stepped clusters)
    tufts = [
        (-rx // 2, -ry // 2, 6, 3, min(5, 5 + tone_shift)),
        (0, -ry // 2 - 1, 6, 3, min(5, 5 + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(3, min(5, 4 + tone_shift))),
        (1, -2, 6, 3, max(3, min(5, 4 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(3, 2 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, "oak_foliage", tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= 4 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 4, 2, "oak_foliage", max(1, tt - 2), notch=0)


def draw_woodland_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt an organic 3/4 mossy slate stone nestled at the elder oak's root flare (~40% top plane)."""
    t_h = max(3, int(round(h * 0.42)))
    mid_x = x + (w * 5) // 9
    c.poly(
        [
            (x + 3, y + 1), (mid_x, y), (x + w - 3, y + 1), (x + w - 1, y + 4),
            (x + w - 1, y + h - 2), (x + w - 3, y + h - 1), (x + 2, y + h - 1), (x, y + h - 3), (x, y + 3),
        ],
        lambda px, py: ("slate_stone", 2 if px < mid_x else 1),
    )
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 1), (x + w - 2, y + t_h), (mid_x, y + t_h + 1), (x + 1, y + t_h)],
        lambda px, py: ("slate_stone", 4 if (px - x) < w // 2 else 3),
    )
    c.HL(x + 2, y + t_h, max(3, mid_x - x - 2), "slate_stone", 5)
    c.HL(mid_x, y + t_h + 1, max(3, x + w - mid_x - 2), "slate_stone", 3)
    c.HL(x + 2, y + h - 1, w - 4, "slate_stone", 0)
    pad(c, x + 1, y, max(4, w // 2), 3, "moss_olive", 4, notch=3)
    c.R(x + 2, y, 2, 2, "moss_olive", 5)


def draw_timber_post(c: MaterialCanvas, x: int, y_top: int, h: int, *, shaded: bool = False) -> None:
    """Draw a 3xH 3/4 vertical rustic cedar railing post with unmistakable 3x2 sunlit 3/4 post cap."""
    sh = -1 if shaded else 0
    # Post shaft (lit left edge, mid core, dark right face)
    for dy in range(2, h):
        c.P(x, y_top + dy, "red_cedar", max(1, 4 + sh))
        c.P(x + 1, y_top + dy, "red_cedar", max(1, 3 + sh))
        c.P(x + 2, y_top + dy, "red_cedar", max(0, 1 + sh))
    # 3x2 foreshortened 3/4 top cap plane
    c.HL(x, y_top, 3, "red_cedar", max(3, 6 + sh))
    c.P(x, y_top + 1, "red_cedar", max(3, 5 + sh))
    c.P(x + 1, y_top + 1, "red_cedar", max(2, 5 + sh))
    c.P(x + 2, y_top + 1, "red_cedar", max(2, 4 + sh))


def draw_ranger_lookout_deck(c: MaterialCanvas) -> None:
    """Sculpt the rustic 3/4 timber ranger lookout platform, braces, crate, rope ladder, and lantern."""
    # 1. Diagonal timber knee-braces anchored from trunk saddle up to deck joists (3D lit timber beams)
    for step in range(9):
        # Left brace: (40, 61) -> (34, 53)
        lx, ly = 40 - (step * 6) // 8, 61 - step
        c.R(lx, ly, 2, 2, "red_cedar", 4 if step > 3 else 3)
        c.P(lx + 2, ly + 1, "red_cedar", 1)
        # Right brace: (49, 62) -> (59, 54)
        rx_b, ry_b = 49 + (step * 10) // 8, 62 - step
        c.R(rx_b, ry_b, 2, 2, "red_cedar", 3 if step > 4 else 2)
        c.P(rx_b + 2, ry_b + 1, "red_cedar", 0)

    # Back railing behind the 3/4 deck floor (partially shaded under the oak crown saddle)
    c.R(35, 36, 30, 2, "red_cedar", 3)
    c.HL(35, 36, 18, "red_cedar", 4)
    c.R(35, 39, 30, 2, "red_cedar", 2)
    draw_timber_post(c, 34, 34, 8, shaded=False)
    draw_timber_post(c, 48, 34, 8, shaded=True)
    draw_timber_post(c, 63, 34, 8, shaded=True)

    # 2. Unmistakable 3/4 Horizontal Plank Deck Top Plane (x=31..68, y=40..52 -> 13px deep top surface!)
    # Foreshortened trapezoid receding toward back (top width 32px, front width 38px)
    for dy in range(13):
        py = 40 + dy
        inset = (12 - dy) // 4
        x0, x1 = 31 + inset, 68 - inset
        is_seam = dy in (3, 6, 9, 12)
        for px in range(x0, x1 + 1):
            in_canopy_shade = (px > 57 and dy < 5) or (43 <= px <= 51 and dy < 3)
            plank_idx = (px - x0) // 8 + (dy // 3)
            if is_seam:
                tone = 1 if in_canopy_shade else 2
            else:
                base = 3 if in_canopy_shade else (5 if (px < 52 and dy >= 3) else 4)
                if plank_idx % 2 == 0 and not in_canopy_shade and px < 48:
                    base = min(6, base + (1 if dy in (1, 4, 7, 10) else 0))
                # Board butt-joint notches (2px wide, zero 1px speckles)
                if (
                    (dy in (1, 2) and px in (41, 42, 57, 58))
                    or (dy in (4, 5) and px in (49, 50))
                    or (dy in (7, 8) and px in (38, 39, 55, 56))
                    or (dy in (10, 11) and px in (43, 44))
                ):
                    base = max(2, base - 2)
                tone = base
            c.P(px, py, "red_cedar", tone)

    # Sunlit front-left bevel of deck planks
    c.HL(31, 52, 24, "red_cedar", 5)
    c.HL(55, 52, 13, "red_cedar", 4)

    # 3. Shaded Front Deck Rim Fascia + Protruding Log Support Joist Ends (y=53..55)
    c.R(31, 53, 38, 2, "red_cedar", 2)
    c.HL(31, 54, 38, "red_cedar", 1)
    c.HL(33, 55, 35, "red_cedar", 0)
    for jx in (33, 45, 55, 64):
        c.R(jx, 53, 3, 3, "red_cedar", 1)
        c.R(jx, 53, 2, 2, "red_cedar", 4 if jx < 56 else 3)
        c.P(jx, 53, "red_cedar", 5 if jx < 50 else 4)

    # 4. Small 3/4 Ranger Supply Crate on Back-Right Deck Floor (x=55..62, y=40..46)
    # Clear 3/4 crate top plane (y=40..42) + darker front face (y=43..45)
    c.R(55, 40, 7, 3, "oak_bark", 4)
    c.HL(55, 40, 6, "birch_cream", 4)
    c.R(55, 43, 7, 3, "oak_bark", 2)
    c.HL(55, 45, 7, "oak_bark", 1)
    c.VL(61, 41, 5, "oak_bark", 0)
    c.R(62, 43, 2, 3, "red_cedar", 2)

    # 5. Receding Left & Right Side Rails + Front Guardrail with Ladder Entry Gap (gap at x=36..43)
    # Left receding rail
    c.line(34, 36, 32, 46, "red_cedar", 5)
    c.line(34, 37, 32, 47, "red_cedar", 3)
    draw_timber_post(c, 31, 45, 8, shaded=False)

    # Right receding rail + projecting lantern davit beam!
    c.line(64, 36, 66, 46, "red_cedar", 3)
    c.line(64, 37, 66, 47, "red_cedar", 2)
    # Sturdy horizontal timber lantern arm extending right from the deck (x=65..76, y=48..50)
    c.R(65, 48, 11, 2, "red_cedar", 4)
    c.HL(65, 48, 9, "red_cedar", 5)
    c.HL(66, 50, 10, "red_cedar", 1)
    # Small diagonal brace under lantern arm
    c.line(67, 52, 71, 50, "red_cedar", 2)
    c.line(67, 53, 71, 51, "red_cedar", 1)

    # Front guardrail right of the ladder entry gap (x=44..68)
    c.R(45, 47, 21, 2, "red_cedar", 5)
    c.HL(45, 48, 21, "red_cedar", 3)
    c.R(45, 50, 21, 2, "red_cedar", 3)
    c.HL(45, 51, 21, "red_cedar", 1)
    draw_timber_post(c, 44, 45, 8, shaded=False)
    draw_timber_post(c, 54, 45, 8, shaded=False)
    draw_timber_post(c, 65, 45, 8, shaded=False)

    # Hemp rope lashings wrapping the main front railing joints (2x2 crisp knots)
    for kx, ky in ((31, 47), (44, 47), (54, 47), (65, 47)):
        c.R(kx, ky, 2, 2, "birch_cream", 4)
        c.P(kx + 1, ky + 1, "birch_cream", 2)

    # 6. Rope Ladder Hanging from Front-Left Deck Entry Gap (x=36..43, y=51..87)
    # Two taut 2px hemp ropes curving gently (+2px sway toward bottom) with cast shadow on trunk
    for dy in range(36):
        py = 51 + dy
        sway = 0 if dy < 14 else (1 if dy < 26 else 2)
        lx_r = 36 + sway
        rx_r = 42 + sway
        # Dark cast shadow onto oak bark 2px right of ropes where overlapping trunk
        if c.on(lx_r + 2, py) and (g := c.get(lx_r + 2, py)) and g[0] == "oak_bark":
            c.P(lx_r + 2, py, "oak_bark", 0)
        if c.on(rx_r + 2, py) and (g := c.get(rx_r + 2, py)) and g[0] == "oak_bark":
            c.P(rx_r + 2, py, "oak_bark", 0)
        # Left & right 2px hemp side ropes
        c.P(lx_r, py, "birch_cream", 5 if dy < 24 else 4)
        c.P(lx_r + 1, py, "birch_cream", 2)
        c.P(rx_r, py, "birch_cream", 4 if dy < 24 else 3)
        c.P(rx_r + 1, py, "birch_cream", 1)

    # Chunky 2px wooden ladder rungs every 5px (crisp sunlit top + dark underside)
    for ry_off in (4, 9, 14, 19, 24, 29, 34):
        py = 51 + ry_off
        sway = 0 if ry_off < 14 else (1 if ry_off < 26 else 2)
        rx0 = 37 + sway
        c.HL(rx0, py, 6, "red_cedar", 5)
        c.HL(rx0, py + 1, 6, "red_cedar", 2)
        # Rope knots at rung ends
        c.P(rx0 - 1, py, "birch_cream", 5)
        c.P(rx0 + 5, py, "birch_cream", 4)

    # 7. Hanging Ranger Lantern Suspended from Right Timber Arm (x=69..77, y=51..64)
    # Wrought-iron chain/hook (2px wide, zero 1px isolated pixels)
    c.R(72, 51, 2, 3, "slate_stone", 2)
    c.VL(73, 51, 3, "slate_stone", 0)
    # 3/4 Lantern iron hood/cap (stepped pyramid with sunlit top-left bevel)
    c.R(70, 54, 6, 2, "slate_stone", 3)
    c.HL(71, 54, 3, "slate_stone", 4)
    c.R(69, 56, 8, 2, "slate_stone", 1)
    c.HL(69, 56, 5, "slate_stone", 2)
    c.HL(69, 57, 8, "slate_stone", 0)
    # Warm glowing glass chamber (6x5 px chunky warm flame -> amber glass)
    c.R(70, 58, 6, 5, "autumn_amber", 3)
    c.R(70, 58, 5, 4, "autumn_amber", 4)
    c.R(71, 59, 4, 3, "ginkgo_gold", 4)
    c.R(71, 59, 2, 2, "fungi_berry", 5)
    # Side iron frame bars & 3/4 bottom iron pan
    c.VL(69, 58, 5, "slate_stone", 1)
    c.VL(76, 58, 5, "slate_stone", 0)
    c.R(69, 63, 8, 2, "slate_stone", 1)
    c.HL(70, 63, 4, "slate_stone", 2)
    c.R(72, 65, 2, 1, "slate_stone", 0)

    # Warm golden lantern bounce-light catchlights on nearby right post & right brace
    c.VL(67, 50, 4, "autumn_amber", 4)
    for b_step in range(3):
        bx_lit, by_lit = 57 + b_step, 56 - b_step
        if c.on(bx_lit, by_lit):
            c.P(bx_lit, by_lit, "autumn_amber", 3)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int = 84) -> None:
    """Close accidental 1-2px interior foliage pinholes while keeping ladder gaps intact."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(2, min(c.h - 2, pinhole_max_y)):
            for x in range(2, c.w - 2):
                # Do not fill intentional ladder rung air spaces or lantern bracket opening
                if (35 <= x <= 46 and 46 <= y <= 88) or (66 <= x <= 78 and 48 <= y <= 67):
                    continue
                if not c.on(x, y):
                    valid = [
                        g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if (g := c.get(x + ox, y + oy)) is not None
                    ]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)


def build_elder_ranger_lookout(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-elder-ranger-lookout (96x96, 6x6): Grand 3/4 elder oak + ranger lookout + ladder + lantern."""
    c = MaterialCanvas(96, 96, ramps)

    # 1. Grounded 3/4 Mossy Forest Root Mound (sunlit 3/4 top plane y=79..85 + shaded skirt y=86..89)
    pad(c, 19, 84, 58, 5, "moss_olive", 1, notch=15)
    pad(c, 22, 81, 52, 6, "moss_olive", 2, notch=15)
    pad(c, 25, 79, 44, 5, "moss_olive", 3, notch=15)
    pad(c, 26, 79, 16, 4, "moss_olive", 4, notch=3)
    pad(c, 28, 79, 7, 2, "moss_olive", 5, notch=1)
    pad(c, 54, 81, 13, 3, "moss_olive", 3, notch=3)
    pad(c, 21, 87, 54, 2, "moss_olive", 0, notch=12)

    # 2. Deep Shaded Back-Canopy Foliage Wall Behind the Lookout Saddle (high figure-ground contrast!)
    keyaki_lobe(c, 48, 30, 18, 12, seed=5, tone_shift=-2, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 32, 33, 15, 10, seed=11, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 65, 34, 15, 10, seed=17, tone_shift=-2, sun_crown=False, lower_skirt=True)

    # 3. Massive Gnarled 3/4 Elder Oak Trunk, Splayed Buttress Roots, & Cradling Boughs
    # Back-right & right splayed roots
    draw_oak_limb(c, [(53, 77, 4.8), (62, 82, 3.6), (71, 85, 2.4), (76, 86, 1.6)], lit_bias=-1, seed=3)
    # Main monumental trunk cylinder (flaring from r=9.5 at base collar up to r=7.8 at saddle)
    draw_oak_limb(
        c,
        [(47, 84, 9.4), (47, 75, 8.2), (46, 65, 7.6), (46, 55, 7.8)],
        seed=7,
    )
    # Splayed front-left, mid-left, and front-center buttress roots
    draw_oak_limb(c, [(41, 78, 5.2), (31, 83, 3.8), (23, 86, 2.5), (19, 87, 1.7)], seed=13)
    draw_oak_limb(c, [(45, 80, 4.4), (43, 86, 3.3), (40, 88, 2.2)], seed=19)
    draw_oak_limb(c, [(50, 80, 4.2), (55, 86, 3.2), (59, 88, 2.1)], lit_bias=-1, seed=23)

    # Deep ancient bark hollow & vertical root-flute crevices (chunky, zero floating 2x2 holes)
    c.R(47, 68, 3, 7, "oak_bark", 0)
    c.R(45, 67, 2, 6, "oak_bark", 2)
    c.R(49, 77, 2, 8, "oak_bark", 0)
    c.R(41, 74, 2, 6, "oak_bark", 1)

    # Thick 3/4 Spreading Boughs Forking Around & Behind the Lookout Platform
    # Great left bough sweeping out & upward to support left crown
    draw_oak_limb(c, [(41, 54, 5.6), (31, 46, 4.6), (21, 36, 3.6), (15, 28, 2.8)], seed=29)
    # Central-rear trunk leader continuing up behind the lookout deck into the grand crown apex
    draw_oak_limb(c, [(46, 45, 5.4), (45, 33, 4.5), (43, 22, 3.5)], lit_bias=-1, seed=31)
    # Great right bough cradling the right deck & sweeping out above the hanging lantern
    draw_oak_limb(c, [(52, 54, 5.4), (63, 47, 4.5), (73, 39, 3.5), (80, 32, 2.6)], lit_bias=-1, seed=37)

    # Mossy slate stone & lush moss cushions nestled between the buttress roots
    draw_woodland_boulder(c, 55, 81, 13, 8)
    pad(c, 26, 82, 8, 3, "moss_olive", 4, notch=3)
    c.R(28, 82, 4, 2, "moss_olive", 5)
    pad(c, 45, 85, 7, 3, "moss_olive", 3, notch=3)

    # 4. Grand Multi-Tiered 3/4 Elder Oak Canopy (11 Jagged Stepped Keyaki/Oak Tuft Lobes)
    # Lower lateral bough skirts framing left & right flanks without blocking the lookout or lantern
    keyaki_lobe(c, 16, 34, 12, 8, seed=41, lower_skirt=True)
    keyaki_lobe(c, 80, 34, 12, 8, seed=47, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 69, 27, 13, 8, seed=53, tone_shift=-1, sun_crown=False, lower_skirt=False)

    # Mid-crown sweeping sunlit left & center-right foliage domes
    keyaki_lobe(c, 25, 24, 14, 9, seed=59, lower_skirt=False)
    keyaki_lobe(c, 15, 22, 11, 8, seed=67, lower_skirt=False)
    keyaki_lobe(c, 60, 20, 14, 9, seed=71, lower_skirt=False)
    keyaki_lobe(c, 75, 23, 12, 8, seed=79, tone_shift=-1, sun_crown=False, lower_skirt=False)
    keyaki_lobe(c, 43, 23, 15, 9, seed=83, lower_skirt=False)

    # Towering upper-left & central ancient apex crown lobes (open sunlit top-left, zero dark border!)
    keyaki_lobe(c, 53, 13, 13, 8, seed=89, lower_skirt=False)
    keyaki_lobe(c, 30, 14, 13, 8, seed=97, lower_skirt=False)
    keyaki_lobe(c, 42, 11, 14, 8, seed=103, lower_skirt=False)

    # Peek-through gnarled interior oak bough glimpses inside deep upper canopy pockets
    for bx, by in ((26, 29), (44, 27), (64, 30), (36, 18)):
        c.R(bx, by, 3, 2, "oak_bark", 2)
        c.R(bx + 1, by + 1, 2, 2, "oak_bark", 0)

    # Organic serrated under-canopy leaf tufts overlapping the upper central trunk collar (no straight cut!)
    pad(c, 40, 31, 6, 3, "oak_foliage", 1, notch=12)
    pad(c, 45, 32, 5, 3, "oak_foliage", 0, notch=12)
    pad(c, 41, 30, 5, 2, "oak_foliage", 2, notch=3)

    # 5. Rustic Timber Ranger Lookout Deck, Rope Ladder, Supply Crate & Hanging Lantern
    draw_ranger_lookout_deck(c)

    # 6. Partial Foreground Leaf Clusters Embracing the Left & Upper-Right Bough Saddles
    # Left bough foliage tuft overlapping just the outer-left back post edge so the deck sits IN the tree
    pad(c, 20, 38, 11, 5, "oak_foliage", 2, notch=15)
    pad(c, 19, 36, 11, 5, "oak_foliage", 3, notch=15)
    pad(c, 18, 35, 9, 3, "oak_foliage", 4, notch=3)
    pad(c, 19, 34, 5, 2, "oak_foliage", 5, notch=1)
    pad(c, 22, 41, 9, 2, "oak_foliage", 0, notch=12)

    # Right bough foliage tuft nestled above the lantern arm (y=38..45, leaving lantern 100% clear below)
    pad(c, 69, 40, 12, 5, "oak_foliage", 1, notch=15)
    pad(c, 68, 38, 11, 4, "oak_foliage", 2, notch=15)
    pad(c, 68, 37, 8, 3, "oak_foliage", 3, notch=3)
    pad(c, 71, 43, 10, 2, "oak_foliage", 0, notch=12)

    # Crisp sun-kissed upper-left crown highlights (oak_foliage[5] + sparing lush_green[5] fresh leaf tips)
    for tx, ty, tw, th in (
        (35, 4, 7, 3),
        (43, 5, 6, 3),
        (22, 8, 6, 3),
        (11, 16, 6, 3),
        (26, 17, 6, 3),
        (51, 8, 6, 3),
    ):
        pad(c, tx, ty, tw, th, "oak_foliage", 5, notch=3)
    for lx, ly in ((37, 4), (24, 8), (13, 16)):
        c.R(lx, ly, 3, 2, "lush_green", 5)

    polish_canvas(c, pinhole_max_y=83)

    # Grounded 2px foot shadow anchoring splayed roots, boulder, and rope ladder base
    c.foot_shadow(18, 88, 59, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(24, 89, 46, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_elder_ranger_lookout(ramps)
    out_path = OUT_DIR / "bd-eco-elder-ranger-lookout.png"
    canvas.save(out_path)
    print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
