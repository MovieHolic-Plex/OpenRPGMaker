#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 1 Batch 2: Exotic Trees, Shrubs, Water Flora & Highland Rocks.

Crafts 10 distinct 16px-grid 3/4 top-down nature & rock assets locked 100% to `fable-city.json`
(pv=0, av=0, #000000=0px, binary alpha 0|255) and renders a 4x Visual QA sheet
`r1_b2_flora_rocks_4x.png` alongside a 24x32 RPG character from `FantasyPeople1.png`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(WORKSPACE / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = WORKSPACE / "harness/object-gen-v2/palettes/fable-city.json"
CHARSET_PATH = WORKSPACE / "public/assets/generated/charsets/FantasyPeople1.png"
OUT_DIR = WORKSPACE / "tiledata/wild-frontier/props/nature"
QA_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa/r1_b2_flora_rocks_4x.png"
)

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, hexes in raw.items():
        out[k] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = load_ramps()


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), CLEAR)


def px(im: Image.Image, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def hspan(im: Image.Image, y: int, x0: int, x1: int, col: RGBA) -> None:
    if 0 <= y < im.height:
        for x in range(max(0, x0), min(im.width - 1, x1) + 1):
            im.putpixel((x, y), col)


def _hash2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def _leaf_wave(angle: float, seed: int) -> float:
    return (
        0.10 * math.sin(angle * 5.0 + seed * 1.1)
        + 0.07 * math.cos(angle * 9.0 - seed * 0.7)
        + 0.045 * math.sin(angle * 14.0 + seed * 2.3)
    )


def paint_dappled_shadow(
    im: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int = 7,
    cool: bool = False,
) -> None:
    """Grounded opaque dappled shadow with 1px feathered checkerboard rim (av=0)."""
    c_core = R["midori"][0] if cool else R["foliage"][0]
    c_mid = R["midori"][1] if cool else R["foliage"][1]
    c_rim = R["tile"][1] if cool else R["moss"][0]

    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 3), int(cx + rx + 4)):
            if not (0 <= x < im.width and 0 <= y < im.height):
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            d = math.hypot(dx, dy) - _leaf_wave(ang, seed) * 0.70
            if d <= 0.62:
                px(im, x, y, c_core if d < 0.36 else c_mid)
            elif d <= 0.86:
                px(im, x, y, c_mid if (x + y) % 2 == 0 else c_rim)
            elif d <= 1.02 and (x + y) % 2 == 0 and _hash2d(x, y, seed + 5) > 0.30:
                px(im, x, y, c_rim)


# ==============================================================================
# 1. pine-tree-snow.png (48x64, 3x4)
#    Hebra/Mount Lanayru alpine conifer draped in sculpted white/ice-blue snow caps
# ==============================================================================
def gen_pine_tree_snow() -> Image.Image:
    im = new_canvas(48, 64)

    # Cool alpine ground shadow
    paint_dappled_shadow(im, 24.5, 57.5, 18.0, 4.4, seed=19, cool=True)

    # Trunk & splayed pine roots emerging below lowest snow-laden skirt
    w_out = R["darkwood"][0]   # #140c14
    w_shd = R["wood"][1]       # #33202a
    w_mid = R["wood"][2]       # #4a2e2c
    w_lit = R["wood"][3]       # #633f2e
    w_hi = R["cedar"][3]       # #9a7048

    # Splayed alpine roots
    roots = [
        (21.5, 55.0, 14.0, 59.5, 1.9),
        (23.0, 56.0, 19.0, 61.0, 1.8),
        (25.0, 56.0, 29.5, 60.5, 1.8),
        (26.5, 55.0, 33.5, 59.0, 1.7),
    ]
    for rx0, ry0, rx1, ry1, rad0 in roots:
        steps = int(max(abs(rx1 - rx0), abs(ry1 - ry0)) * 2.5)
        going_left = rx1 < rx0
        for s in range(steps + 1):
            t = s / max(1, steps)
            cx = rx0 + (rx1 - rx0) * t
            cy = ry0 + (ry1 - ry0) * t
            rad = max(0.75, rad0 * (1.0 - 0.55 * t))
            for y in range(int(cy - rad - 1), int(cy + rad + 2)):
                for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                    d = math.hypot((x - cx) / rad, (y - cy) / (rad * 0.85))
                    if d <= 1.0:
                        if y < cy - 0.15 * rad:
                            col = w_hi if going_left else w_lit
                        elif y < cy + 0.35 * rad:
                            col = w_lit if going_left else w_mid
                        else:
                            col = w_out
                        px(im, x, y, col)

    # Sturdy lower conifer trunk (x=20..27, y=46..58)
    for y in range(46, 59):
        v = (y - 46) / 12.0
        hw = 3.2 + 1.8 * (v ** 1.7)
        x0, x1 = int(round(23.8 - hw)), int(round(23.8 + hw))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / span
            if x == x0:
                col = w_shd
            elif x == x1 or y < 49:
                col = w_out
            elif u < 0.34:
                col = w_hi if (x + y) % 3 != 0 else w_lit
            elif u < 0.68:
                col = w_mid
            else:
                col = w_shd
            px(im, x, y, col)

    # Small snow drift cushions settled on left & front root buttresses
    for sx, sy, sw in [(14, 58, 4), (18, 59, 4), (27, 59, 3)]:
        hspan(im, sy, sx, sx + sw - 1, R["coolwhite"][4] if sx < 22 else R["coolwhite"][3])
        hspan(im, sy - 1, sx + 1, sx + sw - 2, R["white"][6] if sx < 22 else R["coolwhite"][4])
        px(im, sx + sw - 1, sy, R["coolwhite"][1])

    # Pine needle & alpine snow ramps
    p_deep = R["midori"][0]    # #12222c deep needle shadow
    p_shd = R["green"][0]      # #0e2a2c dark spruce shadow
    p_drk = R["green"][1]      # #164838 rich alpine spruce dark
    p_mid = R["midori"][2]     # #2a4e48 frosted blue-spruce mid
    p_lit = R["green"][2]      # #247048 sunlit spruce needle
    p_hi = R["midori"][4]      # #588868 frosted sunlit pine highlight

    s_out = R["tile"][2]       # #3e5070 deep slate-blue snow contour
    s_lip = R["coolwhite"][1]  # #8088a0 cool snow shadow underside
    s_ice = R["glass"][5]      # #86b8c8 Lanayru ice-blue shadow tint
    s_blu = R["blue"][5]       # #a0c0e0 alpine sky-blue half-shadow
    s_shd = R["coolwhite"][3]  # #c4cad6 cool snow mid-shadow
    s_mid = R["coolwhite"][4]  # #dde2e8 crisp snow mid
    s_lit = R["coolwhite"][5]  # #eef2f2 bright snow plane
    s_hi = R["white"][5]       # #f2eeea warm sunlit snow crest
    s_top = R["white"][6]      # #fcfaf4 brilliant sunlit apex snow

    # 5 conical tiers from wide lower skirt up to pointed spire crown:
    # (apex_y, skirt_y, top_hw, bot_hw, n_fingers, seed)
    tiers = [
        (34, 53, 7.5, 21.0, 5, 11),
        (25, 43, 6.2, 18.0, 5, 23),
        (16, 33, 4.8, 14.6, 4, 37),
        (8,  23, 3.2, 10.8, 3, 53),
        (1,  14, 0.8, 6.8,  3, 71),
    ]

    cx_tree = 23.8

    for t_idx, (ty0, ty1, hw0, hw1, nf, seed) in enumerate(tiers):
        th = max(1, ty1 - ty0)

        # Helper evaluating tier boundary & drooping bough finger scallop at x
        def bough_bot(x: int) -> float:
            rel = (x - cx_tree) / max(1.0, hw1)
            if abs(rel) > 1.06:
                return -1.0
            # 3/4 perspective curve: center-front boughs droop lower than side tips
            persp_bow = 3.2 * max(0.0, 1.0 - rel * rel)
            # Individual drooping bough fingers
            finger_wave = 1.65 * math.cos(rel * nf * math.pi + (0.35 if t_idx % 2 else -0.2))
            needle_jag = 0.65 * math.sin(x * 2.1 + seed)
            return ty1 - 3.0 + persp_bow + finger_wave + needle_jag

        # 0) Cast deep pine occlusion onto the lower tier right beneath this skirt
        if t_idx > 0:
            for x in range(int(cx_tree - hw1 - 1), int(cx_tree + hw1 + 2)):
                if not (0 <= x < 48):
                    continue
                by = bough_bot(x)
                if by < 0:
                    continue
                for oy in range(1, 4):
                    yy = int(round(by)) + oy
                    if 0 <= yy < 64 and im.getpixel((x, yy))[3] == 255:
                        # Darken snow or needles directly under overhanging upper tier!
                        cur = im.getpixel((x, yy))
                        if cur in (s_top, s_hi, s_lit, s_mid, s_shd, s_blu):
                            px(im, x, yy, s_lip if oy == 1 else (s_ice if oy == 2 else s_blu))
                        else:
                            px(im, x, yy, p_deep if oy <= 2 else p_shd)

        # 1) Paint lush dark evergreen spruce boughs & serrated hanging needle tips
        tier_mask: set[tuple[int, int]] = set()
        for y in range(ty0, ty1 + 4):
            v = max(0.0, min(1.2, (y - ty0) / th))
            hw = hw0 + (hw1 - hw0) * (v ** 0.86)
            # Slight ragged pine-branch side silhouette
            side_jag_l = 1.1 * math.sin(y * 1.4 + seed)
            side_jag_r = 1.1 * math.cos(y * 1.3 - seed)
            x_left = cx_tree - hw + side_jag_l * 0.45
            x_right = cx_tree + hw + side_jag_r * 0.45

            for x in range(int(math.floor(x_left)), int(math.ceil(x_right)) + 1):
                if not (0 <= x < 48 and 0 <= y < 64):
                    continue
                by = bough_bot(x)
                if y > by:
                    continue
                tier_mask.add((x, y))

        for (x, y) in tier_mask:
            v = max(0.0, (y - ty0) / th)
            hw = max(1.0, hw0 + (hw1 - hw0) * (min(1.0, v) ** 0.86))
            u = (x - cx_tree) / hw  # -1..+1
            is_edge = (
                (x - 1, y) not in tier_mask
                or (x + 1, y) not in tier_mask
                or (x, y + 1) not in tier_mask
            )
            tuft = _hash2d(x // 2, y // 2, seed) - 0.5
            lit = -0.58 * u - 0.30 * (v - 0.5) + tuft * 0.35
            if is_edge:
                if u < -0.25 and (x, y + 1) in tier_mask:
                    col = p_mid
                elif u > 0.35 or (x, y + 1) not in tier_mask:
                    col = p_deep
                else:
                    col = p_shd
            else:
                if lit > 0.36:
                    col = p_hi if lit > 0.56 else p_lit
                elif lit > 0.04:
                    col = p_mid
                elif lit > -0.24:
                    col = p_drk
                else:
                    col = p_shd
            px(im, x, y, col)

        # 2) Drape thick sculpted white & Lanayru ice-blue snow pillows over upper 62% of tier!
        snow_mask: set[tuple[int, int]] = set()
        for (x, y) in tier_mask:
            by = bough_bot(x)
            rel = (x - cx_tree) / max(1.0, hw1)
            # Snow drapes deeper on the plump crests of bough fingers, leaving dark needle tips & notches peeking out!
            finger_pillow = 1.15 * math.cos(rel * nf * math.pi + (0.35 if t_idx % 2 else -0.2))
            # Leave occasional dark pine-needle breathing window on lower-right side
            drift_bias = -0.8 * rel
            snow_limit = by - (2.8 + 0.55 * (4 - t_idx)) + 0.45 * finger_pillow + drift_bias
            if t_idx == 4 and y <= ty0 + 4:
                snow_limit = by - 1.5
            if y <= snow_limit:
                snow_mask.add((x, y))

        for (x, y) in snow_mask:
            v = max(0.0, (y - ty0) / th)
            hw = max(1.0, hw0 + (hw1 - hw0) * (min(1.0, v) ** 0.86))
            u = (x - cx_tree) / hw
            top_edge = (x, y - 1) not in snow_mask
            bot_edge = (x, y + 1) not in snow_mask
            left_edge = (x - 1, y) not in snow_mask
            right_edge = (x + 1, y) not in snow_mask

            # Soft material-colored snow contours (slate-blue outer edge so snow caps read crisply even on snowfields!)
            if right_edge and (x + 1, y) not in tier_mask:
                px(im, x, y, s_out if u > 0.45 else s_lip)
                continue
            if left_edge and (x - 1, y) not in tier_mask:
                px(im, x, y, s_lip if y < ty0 + th * 0.55 else R["tile"][3])
                continue
            if top_edge and t_idx == 4:
                px(im, x, y, s_lip)
                continue
            if bot_edge:
                # Pillowy overhanging snow lip above dark spruce needles
                px(im, x, y, s_shd if u < -0.20 else (s_ice if u < 0.35 else s_lip))
                # 1px needle shadow immediately underneath snow lip
                if (x, y + 1) in tier_mask:
                    px(im, x, y + 1, p_deep if u > -0.1 else p_shd)
                continue

            # 3D snow pillow shading (sunlit top-left cream-white -> crisp snow -> ice-blue right shadow)
            pillow_bump = 0.18 * math.cos(u * nf * math.pi)
            sun = -0.66 * u - 0.36 * v + 0.28 + pillow_bump
            if sun >= 0.54:
                col = s_top if (sun >= 0.68 and not top_edge) else s_hi
            elif sun >= 0.34:
                col = s_lit
            elif sun >= 0.16:
                col = s_mid
            elif sun >= -0.02:
                col = s_blu if (x + y) % 3 == 0 else s_shd
            elif sun >= -0.22:
                col = s_ice
            else:
                col = s_lip
            px(im, x, y, col)

    # Crisp pointed snow-draped alpine spire tip at (23..24, 1..4)
    px(im, 24, 1, s_lip)
    px(im, 23, 2, s_lip)
    px(im, 24, 2, s_top)
    px(im, 25, 2, s_lip)
    px(im, 23, 3, s_top)
    px(im, 24, 3, s_mid)
    px(im, 25, 3, s_out)

    return im


# ==============================================================================
# 2. palm-tree-coastal.png (48x64, 3x4)
#    Sweeping curved tropical Lurelin/Gerudo coconut palm with ringed trunk,
#    lush radiating green fronds & hanging brown coconuts!
# ==============================================================================
def gen_palm_tree_coastal() -> Image.Image:
    im = new_canvas(48, 64)

    # Tropical frond shadow cast at sandy root base
    paint_dappled_shadow(im, 26.5, 58.0, 15.5, 3.8, seed=31, cool=False)

    # Trunk Bezier curve: bulbous root base (28.5, 58.5) -> graceful leftward bow (18.0, 40.0) -> crown (23.5, 19.5)
    def trunk_pt(t: float) -> tuple[float, float, float]:
        u = 1.0 - t
        x = u * u * 28.5 + 2 * u * t * 18.2 + t * t * 23.5
        y = u * u * 58.5 + 2 * u * t * 39.5 + t * t * 19.5
        # Swollen root bulb at t<0.16, slender mid-waist, slight crown flare at t>0.90
        rad = 2.35 + 1.15 * (1.0 - t) + 1.85 * (max(0.0, 0.20 - t) / 0.20) ** 1.8 + 0.55 * max(0.0, (t - 0.88) / 0.12)
        return x, y, rad

    # Helper to draw a lush arched pinnate palm frond from crown (cx0, cy0)
    f_deep = R["foliage"][0]   # #0e2024
    f_shd = R["foliage"][1]    # #163428
    f_drk = R["foliage"][2]    # #204c2c
    f_em1 = R["foliage"][3]    # #2f6a36
    f_em2 = R["lawn"][2]       # #3d7b39
    f_em3 = R["foliage"][4]    # #4b8c3c
    f_lim1 = R["lawn"][4]      # #5c9c3d
    f_lim2 = R["foliage"][5]   # #73b83e
    f_gold = R["foliage"][6]   # #a4d468

    def paint_palm_frond(
        tip_x: float,
        tip_y: float,
        arch_lift: float,
        pinna_len: float,
        tier: str,  # "back", "mid", "front"
    ) -> None:
        x0, y0 = 23.5, 19.0
        # Control point lifted upward so every frond arches strongly upward then droops at the tip!
        ctrl_x = x0 + (tip_x - x0) * 0.52
        ctrl_y = min(y0, tip_y) - arch_lift

        if tier == "back":
            spine_c = f_em2
            leaf_hi, leaf_mid, leaf_drk, leaf_out = f_em2, f_em1, f_drk, f_shd
        elif tier == "mid":
            spine_c = f_lim2
            leaf_hi, leaf_mid, leaf_drk, leaf_out = f_lim2, f_em3, f_em1, f_drk
        else:
            spine_c = f_gold
            leaf_hi, leaf_mid, leaf_drk, leaf_out = f_gold, f_lim2, f_em3, f_em1

        # 1) Serrated hanging pinnae (feather leaflets) along the arched rachis spine
        n_pinnae = 13
        going_right = tip_x >= x0
        for i in range(2, n_pinnae + 1):
            t = i / (n_pinnae + 1)
            u = 1.0 - t
            sx = u * u * x0 + 2 * u * t * ctrl_x + t * t * tip_x
            sy = u * u * y0 + 2 * u * t * ctrl_y + t * t * tip_y
            # Tangent vector
            tx = 2 * u * (ctrl_x - x0) + 2 * t * (tip_x - ctrl_x)
            ty = 2 * u * (ctrl_y - y0) + 2 * t * (tip_y - ctrl_y)
            tlen = max(0.001, math.hypot(tx, ty))
            tx /= tlen
            ty /= tlen

            # Bell-shaped pinna length curve along frond
            plen = pinna_len * math.sin(t * math.pi * 0.92)
            # Upper-side shorter foreshortened pinnae (3/4 top plane!)
            up_len = max(1.6, plen * 0.45)
            for s in range(1, int(round(up_len * 2)) + 1):
                st = s / max(1.0, up_len * 2)
                # Sweep outward & slightly upward from spine
                lx = sx + (tx * 0.45 + (0.35 if going_right else -0.35)) * st * up_len
                ly = sy - (0.85 - 0.35 * st) * st * up_len
                c = leaf_hi if st < 0.55 else (leaf_mid if st < 0.85 else leaf_drk)
                px(im, int(round(lx)), int(round(ly)), c)

            # Lower-side lush hanging feather pinnae drooping with gravity!
            dn_len = max(2.4, plen)
            for s in range(1, int(round(dn_len * 2.2)) + 1):
                st = s / max(1.0, dn_len * 2.2)
                lx = sx + tx * 0.38 * st * dn_len + (0.25 if going_right else -0.25) * st
                ly = sy + (0.72 + 0.38 * st) * st * dn_len
                if st < 0.38:
                    c = leaf_hi if (not going_right and tier == "front") else leaf_mid
                elif st < 0.76:
                    c = leaf_drk
                else:
                    c = leaf_out
                px(im, int(round(lx)), int(round(ly)), c)
                # Add 1px body thickness near spine so fronds feel lush without merging into blobs
                if st < 0.52:
                    px(im, int(round(lx + (0.6 if going_right else -0.6))), int(round(ly)), leaf_drk)

        # 2) Crisp central rachis midrib spine painted on top so the palm structure sparkles!
        steps = 36
        for s in range(steps + 1):
            t = s / steps
            u = 1.0 - t
            sx = u * u * x0 + 2 * u * t * ctrl_x + t * t * tip_x
            sy = u * u * y0 + 2 * u * t * ctrl_y + t * t * tip_y
            ix, iy = int(round(sx)), int(round(sy))
            if t < 0.16 and tier != "back":
                c = R["straw"][4] if tier == "front" else f_lim2
            elif t < 0.78:
                c = spine_c
            else:
                c = leaf_mid
            px(im, ix, iy, c)
            if t < 0.55:
                px(im, ix, iy + 1, leaf_mid if tier == "front" else leaf_drk)

    # Step 1: Back-tier shaded palm fronds (behind upper trunk neck & coconuts, fanning naturally without vertical spike!)
    paint_palm_frond(7.0, 12.5, arch_lift=7.5, pinna_len=5.2, tier="back")
    paint_palm_frond(39.5, 12.0, arch_lift=7.5, pinna_len=5.2, tier="back")
    paint_palm_frond(17.5, 5.0, arch_lift=4.0, pinna_len=4.6, tier="back")
    paint_palm_frond(30.5, 5.5, arch_lift=4.0, pinna_len=4.6, tier="back")

    # Step 2: Sculpted segmented curved coconut palm trunk & fibrous coastal roots
    b_out = R["wood"][0]       # #1e1420
    b_shd = R["wood"][1]       # #33202a
    b_ring = R["wood"][2]      # #4a2e2c
    b_mid = R["cedar"][3]      # #9a7048
    b_warm = R["cedar"][4]     # #b88e5c
    b_lit = R["straw"][4]      # #cabe7c
    b_hi = R["cedar"][5]       # #d2ac78

    # Exposed fibrous palm root toes gripping sandy soil
    for rx, ry, rw in [(23, 58, 3), (26, 59, 4), (30, 59, 4), (33, 58, 3)]:
        hspan(im, ry, rx, rx + rw - 1, b_warm if rx < 28 else b_mid)
        hspan(im, ry + 1, rx, rx + rw - 1, b_out if rx >= 28 else b_ring)

    trunk_pixels: dict[tuple[int, int], tuple[float, float]] = {}
    samples = 160
    for s in range(samples + 1):
        t = s / samples
        cx, cy, rad = trunk_pt(t)
        for y in range(int(math.floor(cy - rad - 1)), int(math.ceil(cy + rad + 1)) + 1):
            for x in range(int(math.floor(cx - rad - 1)), int(math.ceil(cx + rad + 1)) + 1):
                if not (0 <= x < 48 and 0 <= y < 64):
                    continue
                dx = (x - cx) / rad
                dy = (y - cy) / (rad * 0.85)
                if dx * dx + dy * dy <= 1.0:
                    # Keep closest sample along curve
                    prev = trunk_pixels.get((x, y))
                    if prev is None or abs(y - cy) < abs(y - prev[1]):
                        trunk_pixels[(x, y)] = (t, dx)

    for (x, y), (t, u) in trunk_pixels.items():
        left_edge = (x - 1, y) not in trunk_pixels
        right_edge = (x + 1, y) not in trunk_pixels
        bot_edge = (x, y + 1) not in trunk_pixels

        # Segmented horizontal palm growth rings every ~3.2px up the curved trunk
        ring_phase = (t * 13.5) % 1.0
        is_crease = ring_phase < 0.24

        if right_edge or (bot_edge and y >= 58):
            col = b_out
        elif left_edge:
            col = b_ring if is_crease else b_mid
        elif t > 0.90:
            # Shaded fibrous crown husk under fronds
            col = b_shd if u > 0.0 else b_ring
        elif is_crease:
            col = b_mid if u < -0.25 else (b_ring if u < 0.35 else b_shd)
        else:
            if u < -0.30:
                col = b_hi if ring_phase > 0.58 else b_lit
            elif u < 0.15:
                col = b_warm
            elif u < 0.55:
                col = b_mid
            else:
                col = b_shd
        px(im, x, y, col)

    # Small coastal grass shoots around root collar
    for gx, gy in [(22, 57), (23, 56), (34, 57), (35, 56)]:
        px(im, gx, gy, f_em3 if gx < 28 else f_em1)
        px(im, gx, gy + 1, f_drk)

    # Step 3: Mid-tier sweeping lateral fronds
    paint_palm_frond(3.5, 22.0, arch_lift=9.5, pinna_len=6.4, tier="mid")
    paint_palm_frond(44.5, 21.0, arch_lift=9.5, pinna_len=6.4, tier="mid")
    paint_palm_frond(41.5, 31.0, arch_lift=8.5, pinna_len=5.8, tier="mid")

    # Step 4: Cluster of plump brown coconuts nestled under the frond crown!
    c_out = R["wood"][0]       # #1e1420
    c_drk = R["floorwood"][1]  # #5c3020
    c_mid = R["floorwood"][2]  # #804818
    c_lit = R["floorwood"][3]  # #a4662c
    c_hi = R["cedar"][5]       # #d2ac78

    coconuts = [(20, 20), (25, 20), (22, 23), (26, 23)]
    for nx, ny in coconuts:
        # 4x4 sculpted round coconut
        for dy in range(4):
            for dx in range(4):
                if (dx in (0, 3)) and (dy in (0, 3)):
                    continue
                if dx == 3 or dy == 3:
                    col = c_out
                elif dx == 1 and dy == 1:
                    col = c_hi
                elif dx + dy <= 2:
                    col = c_lit
                elif dx + dy == 3:
                    col = c_mid
                else:
                    col = c_drk
                px(im, nx + dx, ny + dy, col)

    # Step 5: Sunlit front & top-left hero fronds arching overhead!
    paint_palm_frond(5.5, 31.0, arch_lift=9.0, pinna_len=6.2, tier="front")
    paint_palm_frond(13.5, 6.5, arch_lift=5.5, pinna_len=5.4, tier="front")
    paint_palm_frond(34.5, 7.5, arch_lift=5.5, pinna_len=5.2, tier="front")
    paint_palm_frond(18.5, 28.5, arch_lift=5.5, pinna_len=4.6, tier="front")

    return im


# ==============================================================================
# 3. dead-gnarled-tree.png (48x48, 3x3)
#    Dramatic weathered leafless ancient dead tree with twisted skeletal limbs,
#    hollow knot & gnarled roots!
# ==============================================================================
def gen_dead_gnarled_tree() -> Image.Image:
    im = new_canvas(48, 48)

    # Weathered bleached deadwood & deep fissure palette
    d_void = R["darkwood"][0]  # #140c14 hollow void & deepest underside
    d_out = R["wood"][0]       # #1e1420 dark bark contour
    d_shd = R["darkwood"][2]   # #331e22 deep bark shadow
    d_fur = R["wood"][2]       # #4a2e2c bark furrow
    d_mid = R["stone"][2]      # #6d6363 weathered gray-brown deadwood mid
    d_warm = R["cedar"][3]     # #9a7048 warm heartwood grain
    d_lit = R["stone"][4]      # #aa9a94 bleached sunlit driftwood bark
    d_hi = R["stone"][5]       # #c4b8ac crisp silvery-tan sunlit ridge

    # Grounded skeletal shadow at base
    for y in range(40, 46):
        for x in range(8, 41):
            dx = (x - 24.5) / 15.5
            dy = (y - 43.0) / 2.6
            d = math.hypot(dx, dy) + 0.08 * math.sin(x * 0.9 + y * 1.7)
            if d <= 0.72:
                px(im, x, y, R["foliage"][0] if dy > 0.2 else d_out)
            elif d <= 0.98 and (x + y) % 2 == 0:
                px(im, x, y, R["moss"][0])

    # Accumulate continuous skeletal wood field (radius + branch id) so limbs & trunk weld seamlessly!
    # Polyline limbs: list of [(x, y, rad), ...]
    polylines: list[list[tuple[float, float, float]]] = [
        # Main twisted S-curved ancient trunk (root collar up to central fork)
        [(24.5, 41.0, 6.2), (25.2, 36.0, 5.0), (23.2, 30.0, 4.6), (22.5, 24.0, 4.3), (24.0, 19.0, 3.8)],
        # Gnarled claw roots gripping the earth
        [(20.5, 39.5, 2.8), (15.0, 41.0, 2.1), (11.0, 43.0, 1.3), (8.5, 44.0, 0.8)],
        [(22.5, 40.5, 2.6), (18.5, 43.0, 1.8), (15.5, 45.0, 1.0)],
        [(25.5, 41.0, 2.7), (26.5, 44.0, 1.7), (28.5, 45.5, 0.9)],
        [(28.5, 39.5, 2.8), (33.5, 41.5, 2.0), (37.5, 43.0, 1.3), (40.0, 44.0, 0.8)],
        [(29.0, 38.0, 2.0), (34.0, 39.0, 1.3), (37.0, 39.5, 0.8)],
        # Primary left sweeping crooked bough + forked skeletal claws
        [(22.5, 22.0, 3.2), (17.0, 18.5, 2.6), (11.5, 17.5, 2.0), (6.5, 14.5, 1.3), (3.5, 11.0, 0.8)],
        [(11.5, 17.5, 1.7), (7.5, 20.0, 1.2), (4.0, 22.5, 0.8)],
        [(17.0, 18.5, 1.9), (14.5, 13.0, 1.4), (10.5, 9.0, 1.0), (8.0, 5.5, 0.75)],
        [(14.5, 13.0, 1.2), (16.5, 8.5, 0.9), (15.0, 4.5, 0.75)],
        # Upper-center crooked staghorn crown limb
        [(23.8, 19.0, 2.9), (22.0, 13.5, 2.2), (24.0, 8.5, 1.6), (22.0, 4.0, 1.0), (20.0, 2.0, 0.75)],
        [(24.0, 8.5, 1.3), (27.5, 5.5, 0.95), (30.0, 3.0, 0.75)],
        # Primary right twisted bough + jagged drooping & skyward skeletal branches
        [(24.8, 20.0, 3.1), (30.5, 16.5, 2.5), (36.0, 14.5, 1.9), (41.0, 11.0, 1.3), (44.0, 7.5, 0.8)],
        [(36.0, 14.5, 1.6), (40.5, 16.5, 1.2), (44.5, 19.5, 0.8)],
        [(30.5, 16.5, 1.8), (32.5, 11.5, 1.3), (35.5, 7.5, 0.95), (37.5, 4.5, 0.75)],
        # Lower-right broken dead snag stub
        [(25.5, 27.5, 2.1), (30.5, 25.5, 1.5), (34.5, 26.5, 1.0), (37.0, 28.0, 0.75)],
        # Lower-left short snapped stub
        [(21.5, 29.0, 1.8), (17.0, 27.5, 1.2), (14.5, 28.5, 0.8)],
    ]

    wood_mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    # Store (signed_nx, signed_ny, local_rad) relative to nearest branch axis for cylindrical 3/4 shading
    for poly in polylines:
        for i in range(len(poly) - 1):
            x0, y0, r0 = poly[i]
            x1, y1, r1 = poly[i + 1]
            seg_len = max(1.0, math.hypot(x1 - x0, y1 - y0))
            steps = int(math.ceil(seg_len * 3.0))
            for s in range(steps + 1):
                t = s / steps
                cx = x0 + (x1 - x0) * t
                cy = y0 + (y1 - y0) * t
                rad = r0 + (r1 - r0) * t
                ir = int(math.ceil(rad + 1))
                for y in range(int(cy) - ir, int(cy) + ir + 1):
                    for x in range(int(cx) - ir, int(cx) + ir + 1):
                        if not (0 <= x < 48 and 0 <= y < 48):
                            continue
                        dx = x - cx
                        dy = y - cy
                        dist = math.hypot(dx, dy)
                        if dist <= rad:
                            nx = dx / max(0.75, rad)
                            ny = dy / max(0.75, rad)
                            prev = wood_mask.get((x, y))
                            # Larger radius mass (trunk/main bough) dominates at junctions
                            if prev is None or rad > prev[2]:
                                wood_mask[(x, y)] = (nx, ny, rad)

    for (x, y), (nx, ny, rad) in wood_mask.items():
        top_open = (x, y - 1) not in wood_mask
        bot_open = (x, y + 1) not in wood_mask
        left_open = (x - 1, y) not in wood_mask
        right_open = (x + 1, y) not in wood_mask

        # Thin 1-2px twigs need crisp high-contrast upper-left wood + dark lower-right edge
        if rad <= 1.25:
            if bot_open and not top_open:
                col = d_out
            elif right_open and not left_open:
                col = d_shd
            elif top_open or left_open:
                col = d_hi if (x + y) % 2 == 0 else d_lit
            else:
                col = d_mid
            px(im, x, y, col)
            continue

        if bot_open and y < 45:
            col = d_void if ny > 0.4 else d_out
        elif right_open:
            col = d_out
        elif left_open:
            col = d_lit if top_open else d_mid
        elif top_open:
            col = d_hi if nx <= 0.15 else d_lit
        else:
            # Spiraled deadwood bark grain furrows!
            grain = math.sin(x * 1.45 + y * 0.62)
            sun = -0.62 * nx - 0.50 * ny + 0.22 * grain
            if sun >= 0.44:
                col = d_hi
            elif sun >= 0.18:
                col = d_lit
            elif sun >= -0.05:
                col = d_warm if grain > 0.25 else d_mid
            elif sun >= -0.30:
                col = d_fur
            else:
                col = d_shd
        px(im, x, y, col)

    # Sculpted twisted bark grain fissures through the upper trunk fork & bole so no flat gray patch remains!
    bark_seams = [
        [(21, 16), (22, 18), (22, 20), (21, 22), (21, 24)],
        [(24, 15), (24, 17), (25, 19), (24, 21), (24, 23)],
        [(18, 19), (19, 20), (20, 21)],
        [(27, 18), (26, 20), (26, 22), (26, 24)],
        [(21, 34), (20, 36), (19, 38), (17, 40)],
        [(25, 34), (25, 36), (26, 38), (27, 40)],
    ]
    for seam in bark_seams:
        for idx_s, (sx, sy) in enumerate(seam):
            if (sx, sy) in wood_mask:
                px(im, sx, sy, d_fur if idx_s % 2 == 0 else d_mid)
                if (sx - 1, sy) in wood_mask and idx_s % 2 == 1:
                    px(im, sx - 1, sy, d_hi)

    # Carve dramatic dark gaping hollow knot cavity on central trunk (x=21..26, y=25..33)
    for y in range(25, 34):
        for x in range(20, 27):
            dx = (x - 23.3) / 2.5
            dy = (y - 29.2) / 3.8
            r2 = dx * dx + dy * dy
            if r2 <= 0.56:
                px(im, x, y, d_void if y < 31 else R["ink"][0])
            elif r2 <= 0.92:
                # Inner recessed bevel wall: shaded top-left overhang, sunlit lower-right catch lip
                px(im, x, y, d_shd if (dx + dy < 0.15) else d_warm)
            elif r2 <= 1.32 and (x, y) in wood_mask:
                # Raised callused outer bark collar around the hollow knot
                px(im, x, y, d_hi if (dx < 0.0 and dy < 0.2) else (d_lit if dx < 0.4 else d_fur))

    # Subtle weathered dry moss & lichen flecks clinging to root base & lower limb crook
    moss_spots = [
        (17, 17, R["moss"][3]), (18, 17, R["moss"][2]),
        (29, 25, R["moss"][3]), (30, 25, R["moss"][2]),
        (19, 40, R["moss"][2]), (20, 41, R["moss"][1]),
        (29, 40, R["moss"][3]), (30, 41, R["moss"][1]),
    ]
    for mx, my, mc in moss_spots:
        if (mx, my) in wood_mask:
            px(im, mx, my, mc)

    return im


# ==============================================================================
# 4. hollow-log-tunnel.png (48x32, 3x2)
#    Giant mossy fallen hollow tree trunk lying horizontally with dark arched
#    hollow opening on the end, shelf fungi & draped moss!
# ==============================================================================
def gen_hollow_log_tunnel() -> Image.Image:
    im = new_canvas(48, 32)

    w_void = R["darkwood"][0]  # #140c14 deep hollow tunnel void
    w_out = R["wood"][0]       # #1e1420 dark bark contour
    w_shd = R["wood"][1]       # #33202a dark bark shade
    w_fur = R["wood"][2]       # #4a2e2c bark furrow
    w_mid = R["wood"][3]       # #633f2e warm bark mid
    w_lit = R["wood"][4]       # #7e5536 sunlit bark ridge
    w_hi = R["cedar"][4]       # #b88e5c warm sunlit bark highlight

    sap_shd = R["cedar"][2]    # #7a543e inner sapwood shadow
    sap_mid = R["cedar"][4]    # #b88e5c cut wood ring mid
    sap_lit = R["cedar"][5]    # #d2ac78 sunlit heartwood rim
    sap_hi = R["cream"][4]     # #e4d6a8 bright splintered sapwood crest

    # 1) Grounded contact shadow beneath the fallen giant trunk (y=23..30, x=3..45)
    for y in range(23, 31):
        for x in range(3, 46):
            # Follows slight 3/4 tilt of the log from front-left (y~27) to back-right (y~24)
            cy_s = 27.4 - 0.075 * (x - 8)
            dy = (y - cy_s) / 2.7
            dx = (x - 24.5) / 21.0
            if dx * dx * 0.85 + dy * dy <= 1.0:
                px(im, x, y, R["foliage"][0] if dy > 0.25 else w_void)
            elif dx * dx * 0.85 + dy * dy <= 1.18 and (x + y) % 2 == 0 and y >= int(cy_s):
                px(im, x, y, R["moss"][0])

    # 2) Horizontal/slightly 3/4-angled giant log barrel spanning x=9..43
    # Front-left mouth plane centered at (x=10.5, cy=18.2, ry=8.6), tapering gently toward right end (x=42, cy=15.4, ry=7.4)
    log_body: set[tuple[int, int]] = set()
    for x in range(9, 45):
        t = (x - 9) / 35.0
        cy = 18.2 - 2.6 * t + 0.45 * math.sin(t * 4.5)
        ry = 8.6 - 1.1 * t
        # Jagged broken right tail silhouette (x >= 39)
        if x >= 39:
            jag = int(round(2.4 * math.sin((y_seed := x) * 1.9)))
            max_x_row_bias = (x - 39)
        else:
            max_x_row_bias = 0

        y_top = int(round(cy - ry))
        y_bot = int(round(cy + ry * 0.92))
        for y in range(y_top, y_bot + 1):
            if x >= 40:
                # Splintered uneven broken wood fingers at the right end
                notch = ((y * 7 + x * 3) % 5)
                if x >= 42 + (1 if notch < 2 else 0):
                    continue
                if 13 <= y <= 18 and x >= 41:
                    # Broken hollow notch at far right end
                    continue
            log_body.add((x, y))

    # Paint furrowed 3/4 cylindrical bark across the barrel
    for (x, y) in log_body:
        t = (x - 9) / 35.0
        cy = 18.2 - 2.6 * t + 0.45 * math.sin(t * 4.5)
        ry = 8.6 - 1.1 * t
        ny = (y - cy) / ry  # -1.0 at top spine -> +0.92 at grounded belly

        top_edge = (x, y - 1) not in log_body
        bot_edge = (x, y + 1) not in log_body
        right_edge = (x + 1, y) not in log_body

        if bot_edge:
            col = w_void if ny > 0.65 else w_out
        elif top_edge:
            col = w_mid if x < 34 else w_fur
        elif right_edge and x >= 39:
            # Sunlit splintered wood grain on broken right end tips
            col = sap_lit if ny < 0.0 else (sap_mid if ny < 0.45 else w_out)
        else:
            # Longitudinal furrowed bark ridges running along the fallen trunk!
            furrow = math.sin((y + 0.08 * (x - 9)) * 2.15 + 0.5 * math.sin(x * 0.35))
            if ny < -0.52:
                col = w_hi if furrow > 0.15 else w_lit
            elif ny < -0.08:
                col = w_lit if furrow > -0.10 else w_mid
            elif ny < 0.36:
                col = w_mid if furrow > 0.20 else w_fur
            elif ny < 0.68:
                col = w_fur if furrow > 0.25 else w_shd
            else:
                col = w_out
        px(im, x, y, col)

    # Snapped dead branch stub protruding from upper-back right of the trunk (x=32..36, y=5..9)
    stub_rows = [
        (5, 33, [sap_hi, sap_lit, w_fur]),
        (6, 32, [w_lit, sap_mid, sap_lit, w_out]),
        (7, 32, [w_lit, w_mid, w_fur, w_out]),
        (8, 31, [w_mid, w_mid, w_shd, w_out]),
    ]
    for sy, sx0, cols in stub_rows:
        for dx, c in enumerate(cols):
            px(im, sx0 + dx, sy, c)

    # 3) Front-left 3/4 cross-section mouth with LARGE DARK ARCHED HOLLOW TUNNEL OPENING (x=3..16, y=9..27)!
    cx_m, cy_m = 10.0, 18.4
    rx_m, ry_m = 6.2, 8.6
    for y in range(9, 28):
        for x in range(3, 17):
            dx = (x - cx_m) / rx_m
            dy = (y - cy_m) / ry_m
            # Slightly jagged broken outer bark & splintered wood mouth silhouette
            jag = 0.06 * math.sin(y * 1.7 + x * 0.9)
            r = math.hypot(dx, dy) + jag
            if r > 1.03:
                continue

            # Outer bark collar around the cross-section mouth
            if r >= 0.85:
                col = w_lit if (dx < -0.2 and dy < 0.1) else (w_fur if dy < 0.3 else w_out)
                px(im, x, y, col)
                continue

            # Inner arched hollow tunnel opening (wide arched vault + rotted flat-ish tunnel floor at y=24..25)
            in_arch = (
                (math.hypot(dx / 0.60, (dy - 0.10) / 0.64) <= 1.0)
                and (y <= 25)
            )
            if in_arch:
                # Deep vaulted hollow interior receding rightward into shadow!
                if y >= 24:
                    # Rotted dark wood-mulch floor inside tunnel entrance
                    col = R["soil"][1] if (x <= 9 and (x + y) % 2 == 0) else R["soil"][0]
                elif dx > 0.12 or dy < -0.18:
                    # Deep pitch-dark upper-right receding tunnel void
                    col = w_void
                else:
                    # Subtle inner left wall depth inside hollow log
                    col = R["ink"][0] if dy < 0.15 else w_out
                px(im, x, y, col)
            else:
                # Sculpted creamy-ochre splintered sapwood/heartwood ring framing the hollow tunnel!
                ring_wave = math.sin(r * 18.0)
                if dx < 0.15 and dy < 0.25:
                    col = sap_hi if ring_wave > 0.2 else sap_lit
                elif dy < 0.55:
                    col = sap_mid if ring_wave > 0.0 else sap_shd
                else:
                    col = sap_shd if dx < 0.0 else w_fur
                px(im, x, y, col)

    # 4) Lush draped emerald moss blanket across top spine & hanging fringes!
    m_deep = R["foliage"][0]   # #0e2024
    m_shd = R["foliage"][1]    # #163428
    m_drk = R["foliage"][2]    # #204c2c
    m_em1 = R["foliage"][3]    # #2f6a36
    m_em2 = R["foliage"][4]    # #4b8c3c
    m_lim = R["foliage"][5]    # #73b83e
    m_gold = R["foliage"][6]   # #a4d468
    m_oli = R["moss"][3]       # #768644

    moss_mask: set[tuple[int, int]] = set()
    for x in range(8, 39):
        t = (x - 9) / 35.0
        cy = 18.2 - 2.6 * t + 0.45 * math.sin(t * 4.5)
        ry = 8.6 - 1.1 * t
        y_top = int(round(cy - ry)) - (1 if 13 <= x <= 30 else 0)
        # Hanging scalloped moss curtains along the front face!
        drape = (
            4.2
            + 2.1 * math.sin(x * 0.55 + 0.4)
            + 1.3 * math.cos(x * 1.15 - 0.8)
        )
        # Keep clear of the snapped branch stub at x=31..35
        if 31 <= x <= 34:
            drape = min(drape, 3.2)
        # Gentle moss fringe overhanging top of the hollow tunnel arch (x=8..13)
        if x <= 13:
            y_top = max(y_top, 9 + (12 - x) // 2)
            drape = 2.8 + 1.1 * math.sin(x * 1.3)

        y_bot = int(round(y_top + drape))
        for y in range(y_top, y_bot + 1):
            if 0 <= y < 32:
                moss_mask.add((x, y))

    for (x, y) in moss_mask:
        top_e = (x, y - 1) not in moss_mask
        bot_e = (x, y + 1) not in moss_mask
        left_e = (x - 1, y) not in moss_mask
        right_e = (x + 1, y) not in moss_mask

        if bot_e:
            px(im, x, y, m_drk if (x % 3 != 0) else m_shd)
            # 1px dark occlusion shadow on bark or tunnel rim directly beneath hanging moss!
            if y + 1 < 32 and im.getpixel((x, y + 1))[3] == 255 and (x, y + 1) not in moss_mask:
                px(im, x, y + 1, w_void if x <= 13 else w_out)
            continue
        if top_e:
            px(im, x, y, m_em1 if x < 28 else m_drk)
            continue
        if right_e or left_e:
            px(im, x, y, m_em1 if left_e else m_drk)
            continue

        # Clustered mossy tuft lighting
        tuft = _hash2d(x // 2, y // 2, 41)
        rel_y = 0
        wy = y
        while (x, wy - 1) in moss_mask:
            wy -= 1
            rel_y += 1
        if rel_y <= 1 and tuft > 0.38 and x < 31:
            col = m_gold if tuft > 0.68 else m_lim
        elif rel_y <= 3:
            col = m_lim if tuft > 0.62 else (m_em2 if tuft > 0.25 else m_oli)
        else:
            col = m_em1 if tuft > 0.35 else m_drk
        px(im, x, y, col)

    # 5) Crisp warm golden-ochre & cream bracket shelf fungi (polypores) on the shaded front bark!
    f_top = R["cream"][5]      # #f2e8c4 pale cream mushroom rim
    f_ora = R["orange"][4]     # #e8a448 golden polypore cap
    f_mid = R["orange"][3]     # #d07a2c rich amber shelf
    f_gill = R["brick"][2]     # #6b2c2b warm reddish-brown underside
    f_shd = R["darkwood"][1]   # #22141c bark contact shadow

    shelves = [
        (20, 19, 5),  # prominent front shelf fungus
        (24, 21, 4),  # staggered lower sister shelf
        (34, 17, 4),  # right-side shelf fungus cluster
        (36, 19, 3),
    ]
    for fx, fy, fw in shelves:
        hspan(im, fy, fx, fx + fw - 1, f_top)
        px(im, fx, fy, f_ora)
        px(im, fx + fw - 1, fy, f_mid)
        hspan(im, fy + 1, fx, fx + fw - 1, f_ora)
        px(im, fx + fw - 1, fy + 1, f_gill)
        hspan(im, fy + 2, fx + 1, fx + fw - 1, f_shd)

    return im


# ==============================================================================
# 5. bush-plain.png (16x16, 1x1)
#    Plump organic BotW wild shrub with sculpted leaf clusters & soft base shadow
# ==============================================================================
def gen_bush_plain() -> Image.Image:
    im = new_canvas(16, 16)

    c_deep = R["foliage"][0]   # #0e2024
    c_oli = R["moss"][0]       # #232a1c
    c_shd1 = R["foliage"][1]   # #163428
    c_shd2 = R["foliage"][2]   # #204c2c
    c_em1 = R["foliage"][3]    # #2f6a36
    c_em2 = R["lawn"][2]       # #3d7b39
    c_em3 = R["foliage"][4]    # #4b8c3c
    c_lim1 = R["lawn"][4]      # #5c9c3d
    c_lim2 = R["foliage"][5]   # #73b83e
    c_gold = R["foliage"][6]   # #a4d468

    # Soft grounded shadow (y=13..15, x=2..13 — smooth rounded contact shadow, no comb teeth!)
    hspan(im, 13, 2, 13, c_shd1)
    hspan(im, 14, 3, 12, c_deep)
    px(im, 2, 14, c_oli)
    px(im, 13, 14, c_oli)
    hspan(im, 15, 5, 10, c_oli)

    # Subtle woody twigs peeking under shrub base
    px(im, 7, 13, R["wood"][2])
    px(im, 8, 13, R["wood"][1])

    # Multi-lobed organic 3/4 wild shrub (5 overlapping leaf lobes, NOT a circle!)
    lobes = [
        (4.8, 9.2, 4.0, 3.6, -0.06, 13),   # lower-left lobe
        (11.0, 9.4, 3.8, 3.5, -0.16, 29),  # lower-right shaded lobe
        (8.2, 10.0, 4.4, 3.4, -0.10, 43),  # front-center skirt lobe
        (5.5, 5.8, 4.1, 3.6, +0.16, 59),   # sunlit upper-left crown lobe
        (9.8, 6.2, 3.9, 3.5, +0.04, 73),   # upper-right shoulder lobe
    ]
    tones = [c_deep, c_shd1, c_shd2, c_em1, c_em2, c_em3, c_lim1, c_lim2, c_gold]

    for idx, (cx, cy, rx, ry, bias, seed) in enumerate(lobes):
        # Crisp inter-lobe occlusion pocket
        if idx >= 2:
            for y in range(1, 14):
                for x in range(1, 15):
                    if im.getpixel((x, y))[3] == 0:
                        continue
                    dx = (x - (cx + 0.7)) / (rx + 0.6)
                    dy = (y - (cy + 1.1)) / (ry + 0.6)
                    d = math.hypot(dx, dy)
                    if 0.78 <= d <= 1.12 and dy > -0.15:
                        px(im, x, y, c_shd1 if d < 0.96 else c_shd2)

        for y in range(1, 14):
            for x in range(1, 15):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                ang = math.atan2(dy, dx)
                rad = math.hypot(dx, dy)
                edge = 1.0 + 0.08 * math.sin(ang * 5.0 + seed)
                if rad > edge:
                    continue
                rim = edge - rad
                sun = -0.62 * dx - 0.78 * dy
                if rim <= 0.22:
                    is_outer = im.getpixel((x, y))[3] == 0
                    if sun > 0.20:
                        px(im, x, y, c_em1 if is_outer else c_em2)
                    elif sun > -0.22:
                        px(im, x, y, c_shd2 if is_outer else c_shd1)
                    else:
                        px(im, x, y, c_oli if is_outer else c_deep)
                    continue

                dome = max(0.0, 1.0 - 0.50 * ((dx + 0.35) ** 2 + (dy + 0.40) ** 2))
                lit = dome * 0.72 + sun * 0.28 + bias
                ti = max(1, min(8, int(lit * 8.2)))
                px(im, x, y, tones[ti])

    # Hand-sculpted crisp BotW leaf-cluster accents so 1x reads razor-sharp
    for tx, ty, tc in [
        (4, 4, c_gold), (5, 4, c_gold), (6, 3, c_lim2), (5, 5, c_lim2), (3, 5, c_lim1),
        (8, 4, c_lim2), (9, 5, c_lim1), (7, 5, c_shd2),  # crisp crown cleft
        (3, 8, c_lim2), (4, 8, c_lim1), (5, 9, c_em3),
        (7, 8, c_lim1), (8, 8, c_em3), (9, 9, c_em2),
        (6, 10, c_shd1), (10, 8, c_shd1),                # deep leaf pockets
        (11, 10, c_shd2), (12, 11, c_shd1),
    ]:
        px(im, tx, ty, tc)

    return im


# ==============================================================================
# 6. bush-berry.png (16x16, 1x1)
#    Lush wild shrub studded with crisp red/pink wildberries!
# ==============================================================================
def gen_bush_berry() -> Image.Image:
    im = new_canvas(16, 16)

    # Slightly deeper lush forest-emerald foliage ramp so bright crimson/pink berries pop vividly!
    g_deep = R["foliage"][0]   # #0e2024
    g_oli = R["moss"][0]       # #232a1c
    g_shd1 = R["green"][0]     # #0e2a2c
    g_shd2 = R["green"][1]     # #164838
    g_em1 = R["green"][2]      # #247048
    g_em2 = R["foliage"][3]    # #2f6a36
    g_em3 = R["lawn"][3]       # #4b8c3c
    g_lim = R["foliage"][5]    # #73b83e
    g_hi = R["foliage"][6]     # #a4d468

    # Soft grounded shadow (y=13..15 — smooth rounded contact shadow!)
    hspan(im, 13, 2, 13, g_shd1)
    hspan(im, 14, 3, 12, g_deep)
    px(im, 2, 14, g_oli)
    px(im, 13, 14, g_oli)
    hspan(im, 15, 5, 10, g_oli)

    # Distinct broader ruffled bramble-berry shrub silhouette (6 lobes + spiky leaf tips)
    lobes = [
        (4.2, 9.6, 3.6, 3.4, -0.05, 17),
        (11.6, 9.6, 3.6, 3.4, -0.16, 31),
        (7.8, 10.2, 4.5, 3.3, -0.08, 47),
        (4.4, 5.8, 3.6, 3.4, +0.14, 61),
        (11.0, 5.8, 3.6, 3.4, -0.02, 79),
        (7.7, 4.8, 4.0, 3.4, +0.16, 97),
    ]
    tones = [g_deep, g_shd1, g_shd2, g_em1, g_em2, g_em3, g_lim, g_hi]

    for cx, cy, rx, ry, bias, seed in lobes:
        for y in range(1, 14):
            for x in range(1, 15):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                ang = math.atan2(dy, dx)
                rad = math.hypot(dx, dy)
                edge = 1.0 + 0.10 * math.cos(ang * 6.0 + seed)
                if rad > edge:
                    continue
                rim = edge - rad
                sun = -0.60 * dx - 0.80 * dy
                if rim <= 0.23:
                    is_outer = im.getpixel((x, y))[3] == 0
                    if sun > 0.18:
                        px(im, x, y, g_em2 if is_outer else g_em3)
                    elif sun > -0.22:
                        px(im, x, y, g_shd2 if is_outer else g_shd1)
                    else:
                        px(im, x, y, g_deep)
                    continue
                dome = max(0.0, 1.0 - 0.52 * ((dx + 0.32) ** 2 + (dy + 0.38) ** 2))
                lit = dome * 0.70 + sun * 0.30 + bias
                ti = max(1, min(7, int(lit * 7.4)))
                px(im, x, y, tones[ti])

    # Crisp sunlit bramble leaf tufts
    for lx, ly, lc in [
        (6, 2, g_hi), (7, 2, g_lim), (3, 4, g_hi), (4, 4, g_lim),
        (7, 4, g_hi), (8, 5, g_lim), (2, 8, g_lim), (7, 7, g_em3),
        (10, 4, g_lim), (12, 7, g_em2),
    ]:
        px(im, lx, ly, lc)

    # 5 plump crimson-red & blush-pink wildberry clusters tucked into dark emerald leaf pockets!
    b_shd = R["red"][1]        # #641a30 deep berry ruby shadow
    b_red = R["red"][3]        # #b84434 ripe crimson wildberry
    b_lit = R["red"][4]        # #d86a44 bright sunlit berry
    b_pnk = R["pink"][4]       # #e09aa8 rose-pink berry glint
    b_hi = R["pink"][5]        # #f4c8cc crisp pink-pearl highlight

    berries = [
        (4, 5, True),    # upper-left sunlit berry cluster
        (9, 4, True),    # upper-right crown berry
        (6, 8, True),    # center-front hero berry
        (11, 8, False),  # right-side berry
        (3, 10, False),  # lower-left skirt berry
    ]
    for bx, by, bright in berries:
        # Frame berry with dark emerald recess behind/below so it pops cleanly at 1x!
        for ox, oy in [(-1, 0), (0, -1), (2, 1), (1, 2)]:
            nx, ny = bx + ox, by + oy
            if 1 <= nx <= 14 and 1 <= ny <= 13 and im.getpixel((nx, ny))[3] == 255:
                if ox >= 1 or oy >= 1:
                    px(im, nx, ny, g_shd1)
        px(im, bx, by, b_hi if bright else b_pnk)
        px(im, bx + 1, by, b_lit if bright else b_red)
        px(im, bx, by + 1, b_red)
        px(im, bx + 1, by + 1, b_shd)

    return im


# ==============================================================================
# 7. reeds-cluster.png (16x32, 1x2)
#    Tall lakeside cattail reeds with warm brown seed heads & curving green blades
# ==============================================================================
def gen_reeds_cluster() -> Image.Image:
    im = new_canvas(16, 32)

    # Cool dark-teal & marsh-umbra water-line base ripple (y=27..30, zero forced grass halo!)
    w_deep = R["teal"][0]      # #0c2a34
    w_mid = R["teal"][1]       # #144a50
    w_rim = R["teal"][2]       # #20706c
    w_glint = R["glass"][5]    # #86b8c8 subtle water surface meniscus glint

    hspan(im, 28, 3, 12, w_mid)
    hspan(im, 29, 2, 13, w_deep)
    hspan(im, 30, 4, 11, w_mid)
    px(im, 2, 28, w_rim)
    px(im, 13, 28, w_rim)
    px(im, 3, 29, w_glint)
    px(im, 11, 30, w_glint)

    # Foliage & stalk palette
    f_out = R["foliage"][0]    # #0e2024
    f_shd = R["foliage"][1]    # #163428
    f_drk = R["foliage"][2]    # #204c2c
    f_em1 = R["foliage"][3]    # #2f6a36
    f_em2 = R["foliage"][4]    # #4b8c3c
    f_lim = R["foliage"][5]    # #73b83e
    f_hi = R["foliage"][6]     # #a4d468
    s_tan = R["straw"][3]      # #aa9c5c dry reed sheath accent
    s_tip = R["straw"][4]      # #cabe7c golden cattail spike tip
    s_hi = R["straw"][5]       # #e4dca4 sunlit spike tip

    def draw_blade(pts: list[tuple[float, float]], cols: tuple[RGBA, RGBA, RGBA], thick_base: bool = True) -> None:
        c_top, c_mid, c_base = cols
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
            for s in range(steps + 1):
                t_seg = s / steps
                t_all = (i + t_seg) / (len(pts) - 1)
                x = int(round(x0 + (x1 - x0) * t_seg))
                y = int(round(y0 + (y1 - y0) * t_seg))
                c = c_base if t_all < 0.30 else (c_mid if t_all < 0.72 else c_top)
                px(im, x, y, c)
                if thick_base and t_all < 0.45:
                    px(im, x + (1 if x < 8 else -1), y, f_shd if t_all < 0.25 else f_drk)

    # 1) Back-layer shaded reed blades fanning out from marsh base
    draw_blade([(6.5, 28.0), (4.5, 22.0), (2.5, 17.5), (1.0, 15.0)], (f_em1, f_drk, f_shd), thick_base=False)
    draw_blade([(8.0, 28.0), (7.5, 20.0), (6.8, 13.5), (6.0, 9.5)], (f_em1, f_drk, f_shd), thick_base=False)
    draw_blade([(9.5, 28.0), (11.5, 21.5), (13.2, 16.5), (14.5, 13.5)], (f_em1, f_drk, f_shd), thick_base=False)

    # 2) 4 tall cattail stalks + plump velvety warm-brown cylindrical seed heads!
    c_out = R["wood"][0]       # #1e1420
    c_shd = R["wood"][1]       # #33202a
    c_mid = R["floorwood"][2]  # #804818 rich velvety cigar-brown
    c_warm = R["floorwood"][3] # #a4662c sunlit brown cattail
    c_lit = R["cedar"][4]      # #b88e5c soft velvety highlight

    # (stalk_x_bot, stalk_x_top, head_y0, head_y1, spike_len)
    cattails = [
        (5.0,  3.0, 12, 17, 2),  # left outer shorter cattail
        (6.5,  5.5,  5, 11, 2),  # left-center tall cattail
        (9.0,  9.5,  3, 10, 2),  # right-center tallest hero cattail
        (10.5, 12.5, 10, 15, 2), # right outer mid cattail
    ]
    for xb, xt, hy0, hy1, sp_l in cattails:
        # Slender vertical/leaning stalk from y=28 up to spike tip
        top_y = hy0 - sp_l
        for y in range(top_y, 29):
            t = (28 - y) / max(1, 28 - top_y)
            sx = int(round(xb + (xt - xb) * t))
            if y < hy0:
                # Pale golden-beige male spike tip above brown seed cylinder!
                px(im, sx, y, s_hi if y == top_y else s_tip)
            elif y > hy1:
                # Crisp green stem below seed head
                px(im, sx, y, f_em2 if sx <= 8 else f_em1)
                if y >= 24:
                    px(im, sx, y, s_tan if y % 2 == 0 else f_drk)

        # Plump 3px-wide cylindrical velvety brown cattail seed head (hy0..hy1)
        hx = int(round(xb + (xt - xb) * ((28 - (hy0 + hy1) * 0.5) / max(1, 28 - top_y))))
        for y in range(hy0, hy1 + 1):
            is_cap = y in (hy0, hy1)
            if is_cap:
                px(im, hx - 1, y, c_mid)
                px(im, hx, y, c_lit if y == hy0 else c_shd)
                px(im, hx + 1, y, c_out)
            else:
                px(im, hx - 1, y, c_lit if (y - hy0) <= 3 else c_warm)
                px(im, hx, y, c_warm if y == hy0 + 1 else c_mid)
                px(im, hx + 1, y, c_shd if y < hy1 - 1 else c_out)

    # 3) Graceful foreground curving green reed & sedge blades arching left & right!
    draw_blade([(6.0, 28.5), (4.2, 24.5), (2.2, 21.5), (1.0, 22.5)], (f_hi, f_lim, f_em1), thick_base=True)
    draw_blade([(7.2, 28.5), (6.5, 23.0), (5.0, 18.5), (3.5, 16.0)], (f_hi, f_lim, f_em2), thick_base=True)
    draw_blade([(8.2, 28.5), (8.0, 23.5), (8.2, 18.5), (7.5, 14.5)], (f_lim, f_em2, f_em1), thick_base=True)
    draw_blade([(9.5, 28.5), (10.8, 23.5), (12.5, 19.5), (14.2, 18.5)], (f_lim, f_em2, f_em1), thick_base=True)
    draw_blade([(10.5, 28.5), (12.2, 25.5), (13.8, 24.0), (14.5, 25.0)], (f_em2, f_em1, f_drk), thick_base=False)

    # Grounded clump base tie-in
    for bx in range(4, 12):
        px(im, bx, 28, f_out if bx >= 9 else f_shd)

    return im


# ==============================================================================
# 8. lilypad-lotus.png (16x16, 1x1)
#    Floating emerald lily pads with a delicate pink/white lotus blossom
# ==============================================================================
def gen_lilypad_lotus() -> Image.Image:
    im = new_canvas(16, 16)

    w_shd = R["teal"][0]       # #0c2a34 cool water shadow under floating pads
    w_rim = R["teal"][1]       # #144a50
    p_drk = R["green"][0]      # #0e2a2c dark submerged pad edge
    p_shd = R["green"][1]      # #164838 shaded emerald pad
    p_em1 = R["green"][2]      # #247048 rich emerald pad
    p_em2 = R["foliage"][4]    # #4b8c3c warm sunlit pad surface
    p_lim = R["foliage"][5]    # #73b83e sunlit pad rim
    p_hi = R["foliage"][6]     # #a4d468 crisp sunlit pad crest

    def paint_pad(cx: float, cy: float, rx: float, ry: float, notch_ang: float) -> None:
        # 1px cool water contact shadow shifted +1y
        for y in range(1, 16):
            for x in range(1, 15):
                dx = (x - cx) / rx
                dy = (y - (cy + 0.9)) / ry
                ang = math.atan2(dy, dx)
                diff = abs((ang - notch_ang + math.pi) % (2 * math.pi) - math.pi)
                if diff < 0.34:
                    continue
                if dx * dx + dy * dy <= 1.04:
                    if im.getpixel((x, y))[3] == 0:
                        px(im, x, y, w_shd if dy > 0.3 else w_rim)

        # Foreshortened 3/4 emerald lily pad with characteristic V-notch cleft
        pad_pts: set[tuple[int, int]] = set()
        for y in range(1, 15):
            for x in range(1, 15):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                r = math.hypot(dx, dy)
                if r > 1.0:
                    continue
                ang = math.atan2(dy, dx)
                diff = abs((ang - notch_ang + math.pi) % (2 * math.pi) - math.pi)
                if diff < 0.36 and r > 0.24:
                    continue
                pad_pts.add((x, y))

        for (x, y) in pad_pts:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            is_edge = (
                (x - 1, y) not in pad_pts
                or (x + 1, y) not in pad_pts
                or (x, y - 1) not in pad_pts
                or (x, y + 1) not in pad_pts
            )
            sun = -0.55 * dx - 0.65 * dy
            if is_edge:
                if dy > 0.42 or dx > 0.58:
                    col = p_drk
                elif sun > 0.20:
                    col = p_hi if sun > 0.48 else p_lim
                else:
                    col = p_shd
            else:
                # Subtle radial lily-pad vein shading
                vein = ((x + y) % 3 == 0)
                if sun > 0.18:
                    col = p_lim if not vein else p_em2
                elif sun > -0.20:
                    col = p_em2 if not vein else p_em1
                else:
                    col = p_em1 if not vein else p_shd
            px(im, x, y, col)

    # Secondary upper-right pad + generous foreground emerald lily pad framing the lotus
    paint_pad(11.2, 6.8, 3.8, 2.7, notch_ang=0.22)
    paint_pad(7.2, 10.6, 6.2, 4.0, notch_ang=2.55)

    # Cast soft petal shadow onto emerald lily pad around lotus base (cx=8.5, cy=7.5)
    for sx, sy in [(6, 8), (7, 9), (8, 9), (9, 9), (10, 9), (11, 8)]:
        if im.getpixel((sx, sy))[3] == 255:
            px(im, sx, sy, p_shd if sx < 9 else p_drk)

    # Delicate sculpted pink & pearl-white lotus blossom (x=5..12, y=2..8)!
    l_out = R["pink"][1]       # #6a3050 deep rose petal contour
    l_drk = R["pink"][2]       # #984c6a rich rose outer petal
    l_mid = R["pink"][3]       # #c47088 warm lotus pink
    l_lit = R["pink"][4]       # #e09aa8 soft blush petal
    l_prl = R["pink"][5]       # #f4c8cc pearl-blush inner petal
    l_wht = R["white"][6]      # #fcfaf4 crisp ivory-white petal tip
    g_mid = R["yellow"][3]     # #d4ac38 golden stamen base
    g_hi = R["yellow"][5]      # #f8eca0 bright golden lotus heart

    lotus_pixels = [
        # Upper petal tips (y=2..3)
        (8, 2, l_wht), (9, 2, l_prl),
        (6, 3, l_prl), (7, 3, l_lit), (8, 3, l_wht), (9, 3, l_prl), (10, 3, l_lit), (11, 3, l_mid),
        # Cupped inner petals + glowing golden stamen center (y=4..5)
        (5, 4, l_lit), (6, 4, l_wht), (7, 4, l_prl), (8, 4, l_hi if False else g_hi), (9, 4, g_mid), (10, 4, l_wht), (11, 4, l_lit), (12, 4, l_drk),
        (5, 5, l_mid), (6, 5, l_lit), (7, 5, l_wht), (8, 5, g_hi), (9, 5, l_wht), (10, 5, l_prl), (11, 5, l_mid), (12, 5, l_out),
        # Spreading outer rose-pink lotus petals (y=6..8)
        (5, 6, l_drk), (6, 6, l_mid), (7, 6, l_prl), (8, 6, l_wht), (9, 6, l_lit), (10, 6, l_mid), (11, 6, l_drk), (12, 6, l_out),
        (6, 7, l_out), (7, 7, l_drk), (8, 7, l_lit), (9, 7, l_mid), (10, 7, l_drk), (11, 7, l_out),
        (7, 8, l_out), (8, 8, l_drk), (9, 8, l_out),
    ]
    for lx, ly, lc in lotus_pixels:
        px(im, lx, ly, lc)

    return im


# ==============================================================================
# 9. mossy-boulder-lg.png (32x32, 2x2)
#    Sculpted multi-faceted weathered gray-buff highland boulder draped with
#    emerald moss on top & grounded shadow
# ==============================================================================
def gen_mossy_boulder_lg() -> Image.Image:
    im = new_canvas(32, 32)

    r_out = R["asphalt"][0]     # #1c1a2c deep rock base contour
    r_shd = R["flagstone"][0]   # #2a2a30 deep shaded rock plane
    r_drk = R["flagstone"][1]   # #44443e dark weathered slate-buff
    r_mid1 = R["flagstone"][2]  # #605f52 mid-dark gray-buff
    r_mid2 = R["flagstone"][3]  # #7e7c68 warm highland gray-buff
    r_lit1 = R["flagstone"][4]  # #9c9a82 sunlit gray-buff plane
    r_lit2 = R["flagstone"][5]  # #bab8a0 bright sunlit rock plane
    r_hi = R["stone"][6]        # #dcd4c4 crisp sunlit rock ridge bevel

    # 1) Grounded contact shadow (y=25..30, x=2..29)
    for y in range(25, 31):
        for x in range(2, 30):
            dx = (x - 16.2) / 13.5
            dy = (y - 27.6) / 2.8
            if dx * dx + dy * dy <= 1.0:
                px(im, x, y, R["foliage"][0] if dy > 0.30 else r_out)
            elif dx * dx + dy * dy <= 1.16 and (x + y) % 2 == 0 and y >= 28:
                px(im, x, y, R["moss"][0])

    # 2) Broad settled craggy highland erratic silhouette (asymmetric left-center dome + stepped right shoulder)
    rock_masses = [
        (13.5, 16.5, 11.2, 11.2),  # main highland boulder core
        (9.0,  20.5, 7.6,  7.4),   # broad settled lower-left toe
        (21.5, 18.0, 8.2,  8.8),   # stepped right rock shoulder
        (16.5, 21.5, 10.5, 6.8),   # wide grounded belly
    ]
    inside = [[False] * 32 for _ in range(32)]
    for y in range(4, 29):
        for x in range(2, 30):
            crag = 0.055 * math.sin(x * 0.8 + y * 0.5) + 0.04 * math.cos(y * 1.1 - x * 0.6)
            d_min = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in rock_masses)
            if d_min + crag <= 1.0 and y <= 28:
                inside[y][x] = True

    # Chiseled planar Voronoi rock facets + crisp sunlit ridge arrises
    facets = [
        (10.0, 9.0,  5),  # bright upper-left table
        (17.5, 9.5,  4),  # upper-center crown
        (6.5,  16.5, 4),  # sunlit left flank
        (13.5, 16.5, 3),  # front-left weathered facet
        (21.5, 13.5, 3),  # stepped right shoulder shelf
        (8.0,  23.5, 2),  # lower-left base facet
        (16.0, 22.5, 2),  # lower-center front face
        (23.5, 20.5, 1),  # shaded right flank
        (26.5, 24.5, 0),  # deep lower-right undercut
    ]
    facet_tones = [r_shd, r_drk, r_mid1, r_mid2, r_lit1, r_lit2]

    for y in range(4, 29):
        for x in range(2, 30):
            if not inside[y][x]:
                continue
            is_edge = not (
                inside[y - 1][x] and inside[y + 1][x] and inside[y][x - 1] and inside[y][x + 1]
            )
            if is_edge:
                if x + y < 22:
                    px(im, x, y, r_mid2)
                elif x + y < 34:
                    px(im, x, y, r_drk)
                else:
                    px(im, x, y, r_out)
                continue

            dists = sorted((((x - fx) ** 2 + (y - fy) ** 2, fl) for fx, fy, fl in facets), key=lambda t: t[0])
            (d0, l0), (d1, l1) = dists[0], dists[1]
            col = facet_tones[l0]
            # Crisp sunlit stone ridge bevel along upper/mid facet boundaries
            if abs(math.sqrt(d0) - math.sqrt(d1)) < 0.82 and min(l0, l1) >= 2 and y < 22:
                col = r_hi if (l0 + l1 >= 8 and x < 18) else (r_lit2 if l0 + l1 >= 6 else r_lit1)
            px(im, x, y, col)

    # Subtle natural weathered rock joint crevice on lower-front face (distinct from bomb X-fissure!)
    weather_crack = [(18, 16), (17, 17), (17, 18), (16, 19), (15, 20), (15, 21), (14, 22), (14, 23)]
    for cx, cy in weather_crack:
        if inside[cy][cx]:
            px(im, cx, cy, r_shd)
            if inside[cy][cx + 1]:
                px(im, cx + 1, cy, r_lit1 if cy < 20 else r_mid2)

    # 3) Thick velvety emerald highland moss mantle draped over upper crown & right shelf!
    m_shd = R["foliage"][1]     # #163428
    m_drk = R["foliage"][2]     # #204c2c
    m_em1 = R["foliage"][3]     # #2f6a36
    m_em2 = R["foliage"][4]     # #4b8c3c
    m_oli = R["moss"][3]        # #768644
    m_lim = R["foliage"][5]     # #73b83e
    m_gold = R["foliage"][6]    # #a4d468

    moss_lobes = [
        (12.2, 8.2,  6.8, 4.2),  # main upper-left/center moss cap
        (17.8, 9.4,  5.6, 3.8),  # upper-center moss cushion
        (22.2, 12.2, 4.4, 3.0),  # stepped right shoulder moss pad
        (11.0, 12.2, 3.8, 3.2),  # front-left hanging moss tongue
    ]
    moss_pts: set[tuple[int, int]] = set()
    for y in range(4, 18):
        for x in range(4, 28):
            if not inside[y][x]:
                continue
            ang_w = 0.12 * math.sin(x * 0.9 + y * 0.7)
            d_m = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in moss_lobes)
            if d_m + ang_w <= 1.0:
                moss_pts.add((x, y))

    for (x, y) in moss_pts:
        top_e = (x, y - 1) not in moss_pts
        bot_e = (x, y + 1) not in moss_pts
        left_e = (x - 1, y) not in moss_pts
        right_e = (x + 1, y) not in moss_pts

        if bot_e:
            px(im, x, y, m_drk if x < 20 else m_shd)
            # 1px crisp dark stone occlusion shadow directly under hanging moss cushion!
            if y + 1 < 29 and inside[y + 1][x]:
                px(im, x, y + 1, r_shd if x < 18 else r_out)
            continue
        if top_e or left_e:
            px(im, x, y, m_em2 if (x + y < 22) else m_em1)
            continue
        if right_e:
            px(im, x, y, m_drk)
            continue

        tuft = _hash2d(x // 2, y // 2, 67)
        sun = -0.055 * (x - 14.0) - 0.085 * (y - 9.5) + (tuft - 0.42) * 0.58
        if sun >= 0.16:
            col = m_gold if sun >= 0.36 else m_lim
        elif sun >= -0.10:
            col = m_em2 if tuft > 0.32 else m_oli
        else:
            col = m_em1 if sun >= -0.30 else m_drk
        px(im, x, y, col)

    # Small lower-left toe moss tuft & wedged base pebbles
    for mx, my, mc in [(6, 23, m_lim), (7, 23, m_em2), (6, 24, m_drk), (7, 24, m_shd)]:
        if inside[my][mx]:
            px(im, mx, my, mc)

    for px0, py0 in [(3, 26), (26, 26)]:
        px(im, px0, py0, r_lit1)
        px(im, px0 + 1, py0, r_mid1)
        px(im, px0, py0 + 1, r_drk)
        px(im, px0 + 1, py0 + 1, r_out)

    return im


# ==============================================================================
# 10. limestone-spire.png (32x48, 2x3)
#     Tall weathered stratified Great Plateau karst rock pillar/hoodoo with
#     moss tucking into horizontal strata!
# ==============================================================================
def gen_limestone_spire() -> Image.Image:
    im = new_canvas(32, 48)

    # Pale buff-gray weathered Great Plateau karst limestone palette
    k_out = R["asphalt"][0]     # #1c1a2c base/shadow contour
    k_void = R["stone"][0]      # #2b203f deep overhang soffit / bedding crevice
    k_shd = R["flagstone"][0]   # #2a2a30 dark shaded cliff wall
    k_drk = R["flagstone"][1]   # #44443e cool karst shadow
    k_seam = R["cream"][0]      # #5e4f5c warm horizontal bedding seam
    k_mid1 = R["flagstone"][2]  # #605f52 shaded buff-gray face
    k_mid2 = R["flagstone"][3]  # #7e7c68 weathered mid limestone
    k_warm = R["cream"][2]      # #ab9a78 warm sunlit buff limestone
    k_lit1 = R["flagstone"][4]  # #9c9a82 pale gray-buff cliff
    k_lit2 = R["cream"][3]      # #cdbd92 sunlit karst facet
    k_top = R["stone"][6]       # #dcd4c4 3/4 horizontal strata shelf plane
    k_hi = R["cream"][4]        # #e4d6a8 bright sunlit karst cap bevel

    # 1) Grounded contact shadow & fallen angular karst talus chips (y=41..46)
    for y in range(41, 47):
        for x in range(3, 30):
            dx = (x - 16.5) / 13.0
            dy = (y - 43.6) / 2.6
            if dx * dx + dy * dy <= 1.0:
                px(im, x, y, R["foliage"][0] if dy > 0.28 else k_out)
            elif dx * dx + dy * dy <= 1.16 and (x + y) % 2 == 0 and y >= 44:
                px(im, x, y, R["moss"][0])

    # 2) Stratified Great Plateau karst hoodoo courses (bottom-up or unified profile with overhanging caprock!)
    # Each horizontal stratum course: (y0, y1, x_left, x_right, top_plane_rows, overhang_shadow_below)
    # Notice pinched eroded waist (y=22..29, x=9..23) beneath wider overhanging karst cap-table (y=14..21, x=6..25)!
    strata_courses = [
        (36, 44, 4,  28, 2),  # Course 0: wide asymmetric flared pedestal plinth
        (29, 36, 6,  25, 2),  # Course 1: stepped lower karst bench (broader left shoulder)
        (22, 29, 9,  22, 1),  # Course 2: wind/water-eroded pinched hoodoo waist!
        (14, 22, 6,  26, 2),  # Course 3: jutting overhanging karst caprock table!
        (8,  14, 8,  23, 2),  # Course 4: upper stratified limestone drum
        (2,  8,  9,  21, 2),  # Course 5: twin-crag weathered karst spire summit
    ]

    spire_mask = [[False] * 32 for _ in range(48)]
    row_bounds: dict[int, tuple[int, int, int]] = {}

    for c_idx, (y0, y1, xl0, xr0, _) in enumerate(strata_courses):
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            # Natural craggy vertical rock taper/undulation within each sedimentary bed
            if c_idx == 0:
                xl = int(round(xl0 + 1.8 * (1.0 - t)))
                xr = int(round(xr0 - 2.0 * (1.0 - t)))
            elif c_idx == 3:
                # Overhanging table tapers inward slightly at bottom lip
                xl = xl0 + (1 if y >= y1 - 1 else 0)
                xr = xr0 - (2 if y == y1 else (1 if y == y1 - 1 else 0))
            elif c_idx == 5:
                xl = xl0 + (2 if y == 2 else (1 if y == 3 else 0))
                xr = xr0 - (2 if y <= 3 else 0)
            else:
                xl = xl0 + (1 if (y + c_idx) % 4 == 0 else 0)
                xr = xr0 - (1 if (y + c_idx) % 5 == 0 else 0)

            row_bounds[y] = (xl, xr, c_idx)
            for x in range(xl, xr + 1):
                # Twin-crag summit notch at y=2..4, x=15..17!
                if c_idx == 5 and y <= 4 and 15 <= x <= (18 if y == 2 else 17):
                    continue
                # Uneven grounded base notches at y=44
                if y == 44 and x in (4, 5, 13, 14, 26, 27, 28):
                    continue
                spire_mask[y][x] = True

    # Paint stratified karst stone planes, vertical fracture facets & staggered bedding seams
    seam_rows = {8, 11, 14, 18, 22, 26, 29, 33, 36, 40}

    for y in range(2, 45):
        if y not in row_bounds:
            continue
        xl, xr, c_idx = row_bounds[y]
        span = max(1, xr - xl)
        y0, y1, _, _, top_h = strata_courses[c_idx]

        for x in range(xl, xr + 1):
            if not spire_mask[y][x]:
                continue
            u = (x - xl) / span  # 0.0 sunlit left -> 1.0 shaded right

            top_open = not spire_mask[y - 1][x]
            bot_open = not spire_mask[y + 1][x]
            left_open = not spire_mask[y][x - 1]
            right_open = not spire_mask[y][x + 1]

            # Outer silhouette contours
            if right_open:
                px(im, x, y, k_out if y > 20 else k_shd)
                continue
            if bot_open and y >= 43:
                px(im, x, y, k_out)
                continue
            if left_open:
                px(im, x, y, k_lit1 if top_open else (k_mid2 if y not in seam_rows else k_drk))
                continue

            # 3/4 sunlit horizontal strata step ledges & summit cap plane!
            if top_open or (y - y0 < top_h and c_idx in (0, 1, 3, 4, 5) and not spire_mask[y0 - 1][x]):
                col = k_hi if u < 0.42 else (k_top if u < 0.76 else k_lit1)
                px(im, x, y, col)
                continue

            # Deep overhang soffit shadow cast by jutting Course 3 caprock onto pinched Course 2 waist (y=22..24)!
            if 22 <= y <= 24:
                if y == 22:
                    col = k_void if u > 0.25 else k_shd
                elif y == 23:
                    col = k_shd if u > 0.35 else k_drk
                else:
                    col = k_drk if u > 0.50 else k_mid1
                px(im, x, y, col)
                continue

            # Horizontal sedimentary bedding-plane strata seams!
            if y in seam_rows:
                # Staggered eroded bedding groove (broken briefly by vertical ridge arris)
                if 0.34 < u < 0.42 and (y % 2 == 0):
                    col = k_lit2
                else:
                    col = k_seam if u < 0.48 else (k_drk if u < 0.78 else k_void)
                px(im, x, y, col)
                continue

            # Right below a horizontal bedding seam, catch crisp 1px sunlit lower lip on left/front facets!
            if (y - 1) in seam_rows and u < 0.56:
                px(im, x, y, k_hi if u < 0.26 else k_top)
                continue

            # Vertical chiseled karst cliff facets (3 planar columns + erosion flute)
            flute = (x in (13, 19)) and ((y + x) % 5 != 0)
            if flute:
                col = k_mid2 if x == 13 else k_drk
            elif u < 0.28:
                col = k_top if (y % 3 == 0 and u < 0.16) else k_lit2
            elif u < 0.56:
                col = k_warm if (x + y) % 4 != 0 else k_lit1
            elif u < 0.80:
                col = k_mid2 if u < 0.68 else k_mid1
            else:
                col = k_drk
            px(im, x, y, col)

    # Fallen angular karst talus blocks wedged against pedestal base
    talus = [
        (3, 41, [k_top, k_lit2, k_mid1]),
        (3, 42, [k_mid2, k_drk, k_out]),
        (25, 42, [k_lit1, k_mid2, k_drk]),
        (25, 43, [k_drk, k_shd, k_out]),
    ]
    for tx, ty, cols in talus:
        for dx, c in enumerate(cols):
            px(im, tx + dx, ty, c)

    # 3) Highland emerald & olive moss tucking into horizontal karst strata shelves & crowning the caprock!
    m_shd = R["foliage"][1]     # #163428
    m_drk = R["foliage"][2]     # #204c2c
    m_em1 = R["foliage"][3]     # #2f6a36
    m_em2 = R["foliage"][4]     # #4b8c3c
    m_oli = R["moss"][3]        # #768644
    m_lim = R["foliage"][5]     # #73b83e
    m_gold = R["foliage"][6]    # #a4d468

    def paint_strata_moss(x0: int, y0: int, w: int, h: int, bright: bool = True) -> None:
        for dy in range(h):
            for dx in range(w):
                mx, my = x0 + dx, y0 + dy
                if not (0 <= mx < 32 and 0 <= my < 48):
                    continue
                if dy == 0 and (dx == 0 or dx == w - 1) and w >= 4:
                    continue
                if dy == h - 1:
                    col = m_drk if dx < w - 1 else m_shd
                    px(im, mx, my, col)
                    if my + 1 < 48 and spire_mask[my + 1][mx]:
                        px(im, mx, my + 1, k_void if dx >= w // 2 else k_drk)
                elif dy == 0:
                    col = (m_gold if dx < (w + 1) // 2 else m_lim) if bright else (m_lim if dx < w // 2 else m_oli)
                    px(im, mx, my, col)
                else:
                    col = m_em2 if dx < (w + 1) // 2 else m_em1
                    px(im, mx, my, col)

    # Summit crag moss cap + tucked horizontal strata moss cushions
    paint_strata_moss(10, 2, 6, 3, bright=True)    # left summit crag crown
    paint_strata_moss(7, 13, 7, 3, bright=True)    # overhanging caprock upper-left shelf!
    paint_strata_moss(18, 14, 5, 2, bright=False)  # caprock right bedding pocket
    paint_strata_moss(10, 21, 5, 2, bright=False)  # tucked inside eroded waist seam!
    paint_strata_moss(7, 28, 6, 3, bright=True)    # stepped lower karst bench
    paint_strata_moss(18, 35, 6, 2, bright=False)  # lower pedestal right seam
    paint_strata_moss(6, 36, 4, 2, bright=True)    # lower pedestal left shelf

    # Delicate trailing moss/ivy strand hanging off the overhanging karst table (x=9, y=16..21)
    for vy, vc in [(16, m_lim), (17, m_em2), (18, m_em1), (19, m_oli), (20, m_drk)]:
        px(im, 9, vy, vc)

    return im


# ==============================================================================
# 4x Zoomed Multi-Biome QA Sheet (`r1_b2_flora_rocks_4x.png`)
# ==============================================================================
def build_qa_sheet(sprites: dict[str, Image.Image], out_path: Path) -> None:
    """Renders a 4x zoomed multi-biome QA inspection sheet next to a 24x32 RPG character."""
    sw, sh = 312, 164
    scene = Image.new("RGBA", (sw, sh), R["lawn"][3])

    # Low-contrast meadow turf base + alpine snow zone (top-left), coastal sand zone (top-mid-left),
    # and calm lake water basin (bottom-center) so water flora & alpine/coastal trees sit in natural context!
    c_g0, c_g1, c_g2, c_gm = R["lawn"][2], R["lawn"][3], R["lawn"][4], R["moss"][3]
    c_s0, c_s1, c_s2 = R["coolwhite"][3], R["coolwhite"][4], R["coolwhite"][5]
    c_d0, c_d1, c_d2 = R["cream"][3], R["cream"][4], R["straw"][4]
    c_w0, c_w1, c_w2 = R["glass"][2], R["glass"][3], R["teal"][2]

    for y in range(0, sh, 2):
        for x in range(0, sw, 3):
            h = _hash2d(x // 3, y // 2, 91)
            # Alpine snow patch under pine-tree-snow (x=6..66, y=8..78)
            if 6 <= x < 64 and 8 <= y < 78:
                c = c_s0 if h < 0.25 else (c_s1 if h < 0.75 else c_s2)
            # Coastal sand patch under palm-tree-coastal (x=70..130, y=8..78)
            elif 70 <= x < 128 and 8 <= y < 78:
                c = c_d0 if h < 0.25 else (c_d1 if h < 0.78 else c_d2)
            # Calm lakeside water pond under reeds-cluster & lilypad-lotus (x=136..212, y=94..150)
            elif 136 <= x < 212 and 96 <= y < 150:
                c = c_w0 if h < 0.30 else (c_w1 if h < 0.78 else c_w2)
            else:
                c = c_g0 if h < 0.22 else (c_g1 if h < 0.72 else (c_g2 if h < 0.88 else c_gm))
            for dy in range(2):
                for dx in range(3):
                    if x + dx < sw and y + dy < sh:
                        scene.putpixel((x + dx, y + dy), c)

    def paste(sp: Image.Image, x: int, y: int) -> None:
        scene.alpha_composite(sp, (x, y))

    # Row 1: Exotic Trees + 24x32 Hero Scale Anchor + Hollow Log Tunnel
    paste(sprites["pine-tree-snow.png"], 11, 10)
    paste(sprites["palm-tree-coastal.png"], 75, 10)
    if CHARSET_PATH.exists():
        charset = Image.open(CHARSET_PATH).convert("RGBA")
        hero = charset.crop((24, 64, 48, 96))  # 24x32 front-facing idle RPG character
        paste(hero, 134, 40)
    paste(sprites["dead-gnarled-tree.png"], 168, 24)
    paste(sprites["hollow-log-tunnel.png"], 236, 40)

    # Row 2: Wild Shrubs + Lakeside Water Flora + Highland Boulder & Karst Limestone Spire
    paste(sprites["bush-plain.png"], 24, 118)
    paste(sprites["bush-berry.png"], 68, 118)
    if CHARSET_PATH.exists():
        charset = Image.open(CHARSET_PATH).convert("RGBA")
        hero2 = charset.crop((24, 64, 48, 96))
        paste(hero2, 102, 106)

    paste(sprites["reeds-cluster.png"], 148, 108)
    paste(sprites["lilypad-lotus.png"], 182, 122)

    paste(sprites["mossy-boulder-lg.png"], 224, 108)
    paste(sprites["limestone-spire.png"], 268, 92)

    zoomed = scene.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(zoomed)

    labels = [
        (24,  316, "1. pine-tree-snow (48x64)"),
        (280, 316, "2. palm-tree-coastal (48x64)"),
        (524, 316, "Hero 24x32"),
        (652, 316, "3. dead-gnarled-tree (48x48)"),
        (932, 316, "4. hollow-log-tunnel (48x32)"),
        (48,  612, "5. bush-plain (16x16)"),
        (232, 612, "6. bush-berry (16x16)"),
        (544, 612, "7. reeds-cluster (16x32)  &  8. lilypad-lotus (16x16)"),
        (880, 612, "9. mossy-boulder-lg (32x32)"),
        (1058, 594, "10. limestone-spire (32x48)"),
    ]
    for lx, ly, text in labels:
        draw.text((lx + 2, ly + 2), text, fill=(26, 18, 38, 255))
        draw.text((lx, ly), text, fill=(250, 243, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    zoomed.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("pine-tree-snow.png", gen_pine_tree_snow),
        ("palm-tree-coastal.png", gen_palm_tree_coastal),
        ("dead-gnarled-tree.png", gen_dead_gnarled_tree),
        ("hollow-log-tunnel.png", gen_hollow_log_tunnel),
        ("bush-plain.png", gen_bush_plain),
        ("bush-berry.png", gen_bush_berry),
        ("reeds-cluster.png", gen_reeds_cluster),
        ("lilypad-lotus.png", gen_lilypad_lotus),
        ("mossy-boulder-lg.png", gen_mossy_boulder_lg),
        ("limestone-spire.png", gen_limestone_spire),
    ]

    sprites: dict[str, Image.Image] = {}
    all_ok = True
    print(
        f"{'Sprite':<24} {'Size':<8} {'Opaque':>7} {'Cols':>5} "
        f"{'pv':>3} {'av':>3} {'blk':>4} {'dL_span':>8} {'adj_dL':>7}  Status"
    )
    print("-" * 90)
    for fname, fn in builders:
        im = fn()
        out_p = OUT_DIR / fname
        im.save(out_p)
        sprites[fname] = im

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            all_ok = False
        print(
            f"{fname:<24} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    build_qa_sheet(sprites, QA_PATH)
    print("-" * 90)
    print(f"QA Sheet written to: {QA_PATH}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
