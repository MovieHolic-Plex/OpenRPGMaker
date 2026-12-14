#!/usr/bin/env python3
"""BD_ECO micro-batch bd_eco_b03 generator (OPRN v5 + Derek Yu v3.1 craft)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b03/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 3-7px stepped pixel leaf/moss cluster (no 1px speckles, no smooth circles)."""
    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "bark",
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a chunky 3/4 tapered trunk/bough/root segment (>=2-8px wide) with bark planes."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0 = int(math.floor(cx - rad))
            ix1 = int(math.ceil(cx + rad))
            iy0 = int(math.floor(cy - rad * 0.65))
            iy1 = int(math.ceil(cy + rad * 0.65))
            span = max(1.0, ix1 - ix0)
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(1.0, rad)
                    ny = (py - cy) / max(0.8, rad * 0.7)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.30:
                        tone = 3 + lit_bias
                    elif rel < 0.62:
                        tone = (3 if plate == 0 and rel < 0.46 else 2) + lit_bias
                    elif rel < 0.84:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1
                    mc.P(px, py, mat, max(0, min(3, tone)))


def sculpt_canopy_lobe(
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
) -> None:
    """Sculpt a 3D stepped Keyaki/Oak foliage lobe from deeply-overlapped leaf-tuft masses.

    Zero radial blob() rings, zero detached perimeter bubbles, and zero dark outline on top-left crowns.
    """
    # Overlapping chunky polygonal sub-clusters (deeply fused so no pinched 1px necks occur)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-2, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx, ry - 1),
        (-rx + 3, -1, 6, ry),
        (rx - 3, 1, 6, ry),
        (-2, -ry + 2, rx, 5),
        (1, ry - 2, rx, 5),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        bx = cx + ox + jx - bw // 2
        by = cy + oy - bh // 2
        for dy in range(max(3, bh)):
            for dx in range(max(4, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                if bw >= 7 and (dy == 0 or dy == bh - 1) and (dx == 1 or dx == bw - 2):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 1:
                    lobe_pts.add((px, py))

    if not lobe_pts:
        return

    # Inter-lobe crevice shadow cast onto background lobes (never bright -> pitch-dark inside sun crown)
    if crevice_top:
        for (px, py) in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] == "foliage":
                    drop = 1 if g[1] >= 4 else 2
                    mc.P(px, py - 1, "foliage", max(1, g[1] - drop))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] == "foliage":
                    mc.P(px - 1, py, "foliage", max(1, g[1] - 1))

    # Quantized 45-deg top-left stepped leaf-tuft planes (rich midtones 3..4 + crisp 5 highlights)
    for (px, py) in lobe_pts:
        qx = (px // 3) * 3 + 1
        qy = (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 3)) % 3
        shelf = (jag - 1) * 0.16
        score = -0.58 * nx - 0.80 * ny + shelf
        if score > 0.56:
            t = 5 if sun_crown else 4
        elif score > 0.16:
            t = 4
        elif score > -0.22:
            t = 3
        elif score > -0.58:
            t = 2
        else:
            t = 1
        _, ct = tex_cluster(px, py, "foliage", t + tone_shift, s=seed + 17, scale=3, amt=0.26)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in lobe_pts
        is_rt = (px + 1, py) not in lobe_pts
        is_top = (px, py - 1) not in lobe_pts
        is_lf = (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.30) or (is_rt and nx > 0.38 and ny > -0.05):
            tone = 0 if (ny > 0.62 or (nx > 0.62 and ny > 0.25)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.20 and ny <= 0.20:
            tone = max(tone, 4 if sun_crown else 3)
        mc.P(px, py, "foliage", tone)

    # Crisp foreground Keyaki leaf-tuft shelves (stepped 1-step or 2-step transitions, no harsh eye-slits)
    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 6, 3, min(5, 5 + tone_shift)),
        (-1, -ry // 2, 6, 3, min(5, 5 + tone_shift)),
        (-rx // 2, 0, 6, 3, max(3, min(5, 4 + tone_shift))),
        (2, -2, 6, 3, max(3, min(5, 4 + tone_shift))),
        (-2, 3, 6, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 1, 2, 5, 3, max(1, min(3, 2 + tone_shift))),
        (1, ry // 2 + 1, 6, 3, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, "foliage", tt, shape=seed + idx)
            # Soft 1-step leaf overhang shelf directly below mid/lower tufts
            if 2 <= tt <= 4 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, "foliage", max(1, tt - 1), shape=idx)


def draw_willow_drape(
    mc: MaterialCanvas,
    x_top: int,
    y_top: int,
    width: int,
    length: int,
    *,
    sway: float,
    top_tone: int,
    bot_tone: int,
    seed: int,
    crevice_left: bool = False,
    dark_right: bool = False,
) -> None:
    """Sculpt a flowing 4-6px wide cascading willow frond curtain (vertical leaf ribbons, no ladder rungs)."""
    for dy in range(length):
        v = dy / max(1.0, float(length))
        shift_x = int(round(sway * (v ** 1.4)))
        cur_w = width if dy < length - 5 else max(2, width - (dy - (length - 6)) // 2)
        x0 = x_top + shift_x
        py = y_top + dy
        if not (0 <= py < mc.h):
            continue
        # Smooth top-to-bottom lighting gradient + staggered vertical leaf-ribbon streaks (7-9px long)
        grad_tone = round(top_tone + (bot_tone - top_tone) * v)
        for dx in range(cur_w):
            px = x0 + dx
            if not (0 <= px < mc.w):
                continue
            ribbon_phase = (dy + dx * 5 + seed * 3) % 11
            rib_dt = 1 if (ribbon_phase < 4 and dx < cur_w - 1 and v < 0.72) else (-1 if ribbon_phase in (7, 8) else 0)
            tone = grad_tone + rib_dt
            if dx == 0 and crevice_left and dy > 3:
                tone = min(tone, max(0 if bot_tone <= 1 else 1, grad_tone - 1))
            elif dx == 0 and top_tone >= 4 and v < 0.55:
                tone = min(5, tone + 1)
            if dx == cur_w - 1 and (dark_right or cur_w >= 4):
                tone = max(0 if (dark_right and v > 0.45) else 1, tone - 1)
            mc.P(px, py, "foliage", max(0, min(5, tone)))


def fill_tiny_pinholes(mc: MaterialCanvas) -> None:
    """Close accidental 1-2px interior transparent pinholes surrounded by opaque foliage/bark."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, mc.h - 1):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in nbs if g is not None]
                if len(valid) >= 3 and y < 54:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Eliminate any accidental 1px single-tone confetti while preserving >=2px crisp clusters."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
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


def build_weeping_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 cascading 3/4 curtain-frond weeping willow with thick gnarled bark trunk."""
    mc = MaterialCanvas(64, 64, ramps)

    # 1. Deep shaded interior back-curtain drapes behind the gnarled trunk (hollow 3/4 willow bell)
    back_drapes = [
        (12, 23, 6, 25, -1.0, 2, 1, 1),
        (17, 24, 6, 26, -0.5, 2, 0, 2),
        (22, 24, 6, 23, 0.0, 1, 0, 3),
        (34, 24, 6, 24, 0.0, 1, 0, 4),
        (39, 23, 6, 27, 0.8, 1, 0, 5),
        (44, 23, 6, 26, 1.2, 1, 0, 6),
    ]
    for x0, y0, w, ln, sw, tt, bt, sd in back_drapes:
        draw_willow_drape(mc, x0, y0, w, ln, sway=sw, top_tone=tt, bot_tone=bt, seed=sd, dark_right=True)

    # 2. Thick gnarled 3/4 bark trunk, staggered root flare & three arched main boughs
    draw_limb(mc, [(34, 53, 3.0), (39, 56, 2.4), (44, 57, 1.6)], lit_bias=-1)
    draw_limb(
        mc,
        [
            (31, 58, 5.2),
            (32, 50, 4.6),
            (30, 42, 4.4),
            (31, 34, 4.1),
            (31, 26, 3.6),
        ],
    )
    draw_limb(mc, [(29, 54, 3.3), (24, 58, 2.5), (19, 59, 1.7)])
    draw_limb(mc, [(32, 55, 2.8), (34, 59, 2.2), (36, 60, 1.6)], lit_bias=-1)
    draw_limb(mc, [(29, 34, 3.2), (23, 27, 2.6), (17, 22, 2.1)])
    draw_limb(mc, [(31, 30, 3.0), (30, 21, 2.5), (29, 16, 2.0)])
    draw_limb(mc, [(33, 33, 3.0), (40, 27, 2.5), (46, 23, 2.0)], lit_bias=-1)

    # Gnarled bark hollow knot & mossy root buttress accents
    mc.R(30, 43, 3, 4, "bark", 0)
    mc.R(28, 42, 2, 3, "bark", 2)
    mc.R(31, 35, 3, 2, "bark", 0)
    paint_tuft(mc, 24, 57, 5, 2, "moss", 4, shape=1)
    paint_tuft(mc, 27, 56, 4, 2, "moss", 3, shape=2)

    # 3. Multi-lobed 3/4 arched upper willow crown dome (6 overlapping Keyaki tuft lobes)
    sculpt_canopy_lobe(mc, 43, 17, 11, 7, seed=11, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 32, 12, 13, 7, seed=19, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 20, 15, 11, 7, seed=23, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 13, 21, 8, 6, seed=31, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 49, 22, 8, 6, seed=37, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 30, 18, 11, 6, seed=43, tone_shift=0, crevice_top=True, sun_crown=True)

    # 4. Overlapping foreground cascading willow curtain bundles with staggered tips
    front_drapes = [
        (5, 20, 5, 27, -1.5, 5, 3, 11, False, False),
        (9, 18, 5, 32, -1.2, 5, 2, 13, True, False),
        (14, 19, 6, 33, -0.8, 4, 2, 15, True, False),
        (19, 20, 5, 28, -0.4, 4, 1, 17, True, True),
        # Central arched valance curtains framing the gnarled trunk fork
        (24, 19, 5, 18, 0.0, 4, 2, 19, True, True),
        (28, 18, 5, 13, 0.0, 4, 3, 21, False, False),
        (32, 19, 5, 15, 0.3, 3, 2, 23, True, True),
        # Right cascading curtains stepping down into cool deep forest shade
        (37, 20, 6, 28, 0.8, 3, 1, 25, True, True),
        (42, 19, 6, 33, 1.2, 3, 1, 27, True, True),
        (47, 20, 5, 32, 1.4, 2, 0, 29, True, True),
        (51, 22, 5, 26, 1.6, 2, 0, 31, True, True),
    ]
    for x0, y0, w, ln, sw, tt, bt, sd, cl, dr in front_drapes:
        draw_willow_drape(
            mc,
            x0,
            y0,
            w,
            ln,
            sway=sw,
            top_tone=tt,
            bot_tone=bt,
            seed=sd,
            crevice_left=cl,
            dark_right=dr,
        )

    # Crisp sunlit upper-left crown & shoulder tuft highlights (zero dark outline on top-left!)
    for tx, ty, tw, th in ((21, 9, 6, 3), (28, 7, 6, 3), (14, 13, 5, 3), (9, 17, 5, 3), (16, 17, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "foliage", 5, shape=tx)

    fill_tiny_pinholes(mc)
    clean_isolated_speckles(mc)
    mc.foot_shadow(18, 59, 27, h=2, mat="foliage", t=0)
    mc.foot_shadow(22, 60, 17, h=2, mat="foliage", t=0)
    return mc


def build_forked_twin(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 V-forked 3/4 twin-trunk woodland tree with asymmetric sunlit canopy domes."""
    mc = MaterialCanvas(64, 64, ramps)

    # 1. Deep back-canopy lobes behind the V-fork
    sculpt_canopy_lobe(mc, 33, 21, 10, 7, seed=5, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 44, 19, 10, 7, seed=9, tone_shift=-1, crevice_top=True, sun_crown=False)

    # 2. Asymmetric Y-staggered 3/4 V-forked twin trunks (front-left closer, back-right deeper)
    draw_limb(mc, [(35, 53, 2.8), (40, 56, 2.3), (45, 57, 1.6)], lit_bias=-1)
    draw_limb(
        mc,
        [
            (33, 51, 4.0),
            (37, 44, 3.4),
            (41, 37, 3.0),
            (45, 30, 2.7),
        ],
        lit_bias=-1,
    )
    draw_limb(mc, [(41, 36, 2.4), (38, 29, 2.0)], lit_bias=-1)
    draw_limb(mc, [(45, 31, 2.5), (50, 27, 2.0)], lit_bias=-1)

    # Fused gnarled base collar + front-left dominant trunk & flared woodland roots
    draw_limb(mc, [(31, 58, 5.2), (31, 52, 5.0)])
    draw_limb(mc, [(28, 55, 3.4), (22, 59, 2.6), (17, 60, 1.7)])
    draw_limb(mc, [(32, 56, 3.0), (34, 60, 2.2), (37, 60, 1.6)], lit_bias=-1)
    draw_limb(
        mc,
        [
            (29, 52, 4.3),
            (26, 44, 3.8),
            (22, 36, 3.4),
            (19, 28, 3.0),
        ],
    )
    draw_limb(mc, [(21, 33, 2.6), (14, 26, 2.2)])
    draw_limb(mc, [(22, 34, 2.6), (27, 25, 2.1)])

    # Inner V-crook saddle thickness & bark crevice shadow showing 3/4 inner side-wall depth
    mc.R(31, 48, 3, 4, "bark", 0)
    mc.R(29, 46, 2, 4, "bark", 1)
    mc.R(25, 36, 2, 5, "bark", 1)

    # Organic mossy root cushion & woodland fern clump nestled at front-left root flare
    paint_tuft(mc, 22, 57, 6, 3, "moss", 3, shape=1)
    paint_tuft(mc, 21, 56, 5, 2, "moss", 4, shape=2)
    paint_tuft(mc, 25, 58, 4, 2, "moss", 2, shape=0)

    # 3. Asymmetric sunlit multi-lobed 3/4 canopy domes (8 overlapping Keyaki/Oak tuft clusters)
    # Left primary crown dome (taller y=5..33, sun-lit 45-deg top-left, cleanly inside x>=3)
    sculpt_canopy_lobe(mc, 22, 12, 11, 7, seed=51, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 13, 20, 9, 7, seed=57, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 15, 27, 9, 6, seed=63, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 28, 21, 9, 7, seed=69, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 20, 19, 10, 7, seed=75, tone_shift=0, crevice_top=True, sun_crown=True)

    # Right secondary crown dome (asymmetric lower height y=14..37, distinct V-saddle notch above fork)
    sculpt_canopy_lobe(mc, 46, 20, 10, 7, seed=81, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 51, 28, 9, 7, seed=87, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 42, 28, 9, 7, seed=93, tone_shift=-1, crevice_top=True, sun_crown=False)

    # Peek-through interior bough glimpses inside deep canopy pockets
    mc.R(23, 24, 2, 2, "bark", 2)
    mc.R(24, 25, 2, 2, "bark", 0)
    mc.R(44, 26, 2, 2, "bark", 1)
    mc.R(45, 27, 2, 2, "bark", 0)

    # Crisp sunlit top-left leaf-tuft highlights (foliage[5] interlocking with foliage[4])
    for tx, ty, tw, th in ((19, 8, 6, 3), (25, 9, 5, 3), (11, 16, 6, 3), (17, 15, 6, 3), (43, 16, 6, 3)):
        paint_tuft(mc, tx, ty, tw, th, "foliage", 5, shape=tx + ty)

    fill_tiny_pinholes(mc)
    clean_isolated_speckles(mc)
    mc.foot_shadow(16, 60, 24, h=2, mat="foliage", t=0)
    mc.foot_shadow(35, 57, 12, h=2, mat="foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-tree-weeping-willow": build_weeping_willow,
        "bd-eco-tree-forked-twin": build_forked_twin,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
