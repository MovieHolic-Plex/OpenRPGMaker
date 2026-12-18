import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img, x0, x1, y, col):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: disallowed RGB {(r, g, b)} at ({x},{y})")


def draw_forked_drift_branch():
    """
    32x16 px. Strict 3/4 top-down weathered grey/bleached driftwood branch
    lying on sand, forking cleanly into two long divergent arms on the right
    (broad Y, zero short finger-like stubs), blunt pale tips, dark knots,
    and a caught strip of brown bark nestled inside the Y-crotch.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = PAL["stone"]      # bleached grey driftwood ramp (0..6)
    cr = PAL["cream"]      # sandy bedding / sun-bleached highlights
    wd = PAL["wood"]       # dark waterlogged bark strip caught in fork
    so = PAL["soil"]       # warm sand contact shadow & sand mounds

    # 1. Sandy bed & soft contact shadow beneath lying log (3/4 ground footprint)
    sand_bed = [
        (3, 12, 11, cr[3]),
        (2, 18, 12, cr[2]),
        (4, 17, 13, so[3]),
        (16, 26, 5, cr[3]),
        (18, 30, 6, so[3]),
        (17, 29, 13, cr[2]),
        (20, 30, 14, so[2]),
    ]
    for x0, x1, y, c in sand_bed:
        hspan(img, x0, x1, y, c)

    # Extra sand grains drifted against lower base of trunk and lower fork
    for sx, sy, sc in [
        (2, 11, cr[4]), (5, 13, cr[3]), (9, 13, cr[4]), (13, 13, cr[2]),
        (15, 12, so[2]), (22, 14, cr[3]), (26, 14, cr[2]), (29, 13, cr[3]),
        (24, 6, so[2]), (28, 6, cr[2]),
    ]:
        put(img, sx, sy, sc)

    # 2. Define branch centerline & thickness for clean 2-arm broad Y
    # Main trunk: x=1..15, y gently angled from y=9.2 to y=8.0 (thickness ~4.5 px)
    # Upper arm: x=15..29, rising cleanly from y=7.6 to y=2.6
    # Lower arm: x=15..30, descending cleanly from y=8.6 to y=11.8
    # Each pixel column per arm gets explicit top plane (bright bleached),
    # front cylinder face (mid grey), bottom under-curve (dark stone), and outline (st[0]).

    body_mask = {}  # (x, y) -> role ('top', 'upper_mid', 'front', 'shade', 'tip')

    # Main trunk (x = 2..15)
    trunk_top_y = [9, 8, 8, 7, 7, 7, 7, 6, 6, 6, 6, 6, 6, 5]      # x=2..15
    trunk_bot_y = [11, 11, 12, 11, 11, 11, 11, 11, 10, 10, 10, 10, 10, 10]
    for idx, x in enumerate(range(2, 16)):
        ty = trunk_top_y[idx]
        by = trunk_bot_y[idx]
        for y in range(ty, by + 1):
            if x <= 3:
                body_mask[(x, y)] = "tip" if y < by else "front"
            elif y == ty:
                body_mask[(x, y)] = "top"
            elif y == ty + 1:
                body_mask[(x, y)] = "upper_mid"
            elif y == by:
                body_mask[(x, y)] = "shade"
            else:
                body_mask[(x, y)] = "front"

    # Upper long arm (x = 15..29) -> rises steadily to blunt pale tip at x=28..29
    up_top_y = [5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2]      # x=15..29
    up_bot_y = [8, 8, 7, 7, 7, 6, 6, 6, 5, 5, 5, 5, 4, 4, 3]
    for idx, x in enumerate(range(15, 30)):
        ty = up_top_y[idx]
        by = up_bot_y[idx]
        for y in range(ty, by + 1):
            if x >= 28:
                body_mask[(x, y)] = "tip"
            elif y == ty:
                body_mask[(x, y)] = "top"
            elif y == ty + 1 and (by - ty) >= 3:
                body_mask[(x, y)] = "upper_mid"
            elif y == by:
                body_mask[(x, y)] = "shade"
            else:
                body_mask[(x, y)] = "front"

    # Lower long arm (x = 15..30) -> angles down-right to blunt pale tip at x=29..30
    lo_top_y = [8, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 11, 11]  # x=15..30
    lo_bot_y = [10, 11, 11, 11, 12, 12, 12, 12, 13, 13, 13, 13, 13, 13, 13, 12]
    for idx, x in enumerate(range(15, 31)):
        ty = lo_top_y[idx]
        by = lo_bot_y[idx]
        for y in range(ty, by + 1):
            if x >= 29:
                body_mask[(x, y)] = "tip"
            elif y == ty:
                # preserves priority if trunk already painted top at x=15
                if (x, y) not in body_mask:
                    body_mask[(x, y)] = "top"
            elif y == ty + 1 and (by - ty) >= 3:
                body_mask[(x, y)] = "upper_mid"
            elif y == by:
                body_mask[(x, y)] = "shade"
            else:
                body_mask[(x, y)] = "front"

    # 3. Outline driftwood using darkest ramp shade st[0] (#2b203f)
    for (x, y) in list(body_mask.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in body_mask:
                # Bottom contact shadow uses st[0], top-left outline uses st[1] on very bright tips for softness or st[0]
                put(img, nx, ny, st[0])

    # 4. Paint interior bleached driftwood pixels with longitudinal grain
    for (x, y), role in body_mask.items():
        if role == "tip":
            col = cr[5] if (x + y) % 2 == 0 else st[6]
        elif role == "top":
            col = st[6] if (x % 4 != 0) else cr[5]
        elif role == "upper_mid":
            col = st[5] if ((x + y) % 5 != 0) else st[6]
        elif role == "front":
            col = st[4] if ((x * 3 + y) % 4 != 0) else st[3]
        else:  # shade
            col = st[2] if (x % 3 != 0) else st[1]
        put(img, x, y, col)

    # Smooth wood grain streaks along trunk and both arms (top-left lit)
    grain_highlights = [
        (5, 7, cr[5]), (6, 7, st[6]), (7, 7, st[6]), (10, 6, cr[5]), (11, 6, st[6]), (12, 6, st[6]),
        (17, 4, cr[5]), (18, 4, st[6]), (21, 3, cr[5]), (22, 3, st[6]), (25, 2, cr[5]), (26, 2, st[6]),
        (19, 9, st[6]), (20, 9, st[6]), (24, 10, st[6]), (25, 10, cr[5]), (27, 10, st[6]),
    ]
    for gx, gy, gc in grain_highlights:
        put(img, gx, gy, gc)

    # Blunt pale weathered end-grain on butt end (left) and both forked arm tips (right)
    for bx, by, bc in [
        (2, 9, cr[5]), (2, 10, st[6]), (3, 9, cr[6]), (3, 10, cr[4]),
        (28, 2, cr[6]), (29, 2, cr[5]), (28, 3, st[6]), (29, 3, cr[4]),
        (29, 11, cr[6]), (30, 11, cr[5]), (29, 12, st[6]), (30, 12, cr[4]),
    ]:
        put(img, bx, by, bc)

    # Dark recessed driftwood knots (smooth oval rings, clearly wood texture)
    # Knot 1 on main trunk front/top transition
    put(img, 8, 8, st[0])
    put(img, 9, 8, st[1])
    put(img, 7, 8, st[3])
    put(img, 8, 7, st[4])
    # Knot 2 near fork shoulder
    put(img, 14, 7, st[0])
    put(img, 13, 7, st[2])
    put(img, 14, 8, st[2])
    # Knot 3 on upper arm
    put(img, 22, 4, st[1])
    put(img, 23, 4, st[2])
    # Knot 4 on lower arm
    put(img, 23, 11, st[0])
    put(img, 24, 11, st[2])

    # 5. Strip of dark fibrous bark caught inside the Y-fork crotch (x=16..21, y=6..8)
    bark_pixels = [
        (16, 7, wd[0]), (17, 6, wd[0]), (18, 6, wd[0]), (19, 6, wd[0]), (20, 6, wd[0]),
        (16, 8, wd[1]), (17, 7, wd[3]), (18, 7, wd[4]), (19, 7, wd[5]), (20, 7, wd[3]), (21, 7, wd[0]),
        (17, 8, wd[1]), (18, 8, wd[2]), (19, 8, wd[3]), (20, 8, wd[1]), (21, 8, wd[0]),
        (21, 6, wd[1]), (22, 7, wd[2]), (22, 8, wd[0]),
    ]
    for bx, by, bc in bark_pixels:
        put(img, bx, by, bc)

    return img


def draw_wind_cut_sandstone():
    """
    32x32 px. Strict 3/4 top-down tall sandstone hoodoo / rock pillar:
    - Clearly visible wide flat/stepped cap top plane (y=2..9, ~28% height)
    - Overhanging wider cap rock (y=2..12)
    - Narrow wind-eroded waist in the middle (y=14..20) with continuous
      horizontal wind-carved strata bands wrapping all the way across both sides
      (symmetric/organic pillar silhouette, NEVER finger-like side notches or fist shape)
    - Flared layered base resting on a broad sandy desert foot (y=23..30)
    - Layered warm orange, terracotta, and tan/cream sedimentary bands, top-left lit.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    og = PAL["orange"]     # vibrant orange sandstone (0..5)
    ak = PAL["aka"]        # deep red-orange sandstone shadows & outlines (0..7)
    ch = PAL["cha"]        # tan-brown sandstone transitions (0..7)
    cr = PAL["cream"]      # pale tan strata & desert sand foot (0..6)
    yl = PAL["yellow"]     # warm sunlit sandstone cap rim highlights

    # 1. Broad sandy desert foot / dune apron at base (y = 24..30)
    # Elliptical mound wider than pillar base with soft contact shadow
    for y in range(24, 31):
        dy = (y - 27.0) / 3.4
        half_w = int(round(13.8 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        cx = 15
        x0, x1 = cx - half_w, cx + half_w + 1
        for x in range(x0, x1 + 1):
            if y == 30 or x == x0 or x == x1:
                col = ch[1] if x > cx else ch[2]
            elif y == 29:
                col = cr[1] if x > cx + 2 else cr[2]
            else:
                # Top-left lit sand drift
                if x < cx - 2 and y <= 27:
                    col = cr[5] if (x + y) % 3 != 0 else cr[4]
                elif x < cx + 3:
                    col = cr[4] if (x + y) % 2 == 0 else cr[3]
                else:
                    col = cr[2] if (x + y) % 2 == 0 else cr[3]
            put(img, x, y, col)

    # Small wind-rippled sand highlights on left apron & shadow directly under rock skirt
    hspan(img, 4, 9, 26, cr[5])
    hspan(img, 5, 11, 28, cr[4])
    hspan(img, 9, 23, 27, ch[2])
    hspan(img, 10, 24, 28, ch[1])

    # 2. Sandstone pillar profile: (x_left, x_right) per row y = 2..27
    # Tall balanced mushroom/hoodoo pillar:
    # - Wide cap top plane & overhang: y=2..12 (width up to 22 px: x=5..26)
    # - Tapered overhang underside: y=12..14
    # - Narrow wind-scoured waist: y=15..20 (width 10..12 px: x=10..21)
    # - Flared stratified pedestal base: y=21..27 (widening to x=7..24 into sand)
    profile = {
        2:  (10, 20),
        3:  (7, 23),
        4:  (5, 25),
        5:  (5, 26),
        6:  (5, 26),
        7:  (5, 26),
        8:  (6, 25),
        9:  (6, 25),
        10: (6, 25),
        11: (7, 24),
        12: (8, 23),
        13: (10, 21),
        14: (9, 22),   # subtle horizontal wind-carved collar ring wrapping full width
        15: (11, 20),  # narrowest upper waist groove
        16: (11, 20),
        17: (10, 21),  # thin horizontal sedimentary rib across waist
        18: (11, 20),  # narrowest lower waist groove
        19: (11, 20),
        20: (9, 22),   # lower horizontal collar shelf
        21: (9, 22),
        22: (8, 23),
        23: (7, 24),
        24: (7, 24),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
    }

    rock_set = set()
    for y, (xl, xr) in profile.items():
        for x in range(xl, xr + 1):
            rock_set.add((x, y))

    # 3. Top plane mask (3/4 top-down flat & slightly stepped cap surface: y=2..8)
    # Covers ~28% of the pillar's vertical height (7 rows out of 25 rows of rock)
    top_plane_bottom = {}
    for x in range(5, 27):
        # Curved front lip of the cap's top table
        dx = (x - 15.5) / 11.0
        lip_y = int(round(8.2 - 1.8 * (dx * dx)))
        top_plane_bottom[x] = lip_y

    # 4. Horizontal wind-carved geological strata table for front face (y=8..27)
    # Mixes rich orange, pale tan/cream bands, warm ochre, and deep wind-scoured grooves
    strata_theme = {
        8:  "cap_rim",
        9:  "orange_bright",
        10: "tan_band",
        11: "orange_mid",
        12: "overhang_shadow",
        13: "groove_deep",
        14: "tan_rib",
        15: "groove_deep",
        16: "orange_mid",
        17: "tan_rib",
        18: "groove_deep",
        19: "orange_dark",
        20: "tan_band",
        21: "orange_bright",
        22: "orange_mid",
        23: "groove_mid",
        24: "tan_band",
        25: "orange_mid",
        26: "base_blend",
        27: "base_shadow",
    }

    for y, (xl, xr) in profile.items():
        width = max(1, xr - xl)
        for x in range(xl, xr + 1):
            # Normalized horizontal position across cylinder (0.0 left -> 1.0 right)
            u = (x - xl) / float(width)

            # Outer silhouette outline in darkest sandstone ramp shade (ak[0] / og[0])
            is_left_edge = (x == xl)
            is_right_edge = (x == xr)
            is_top_edge = ((x, y - 1) not in rock_set)
            is_bot_edge = ((x, y + 1) not in rock_set)

            if is_top_edge:
                put(img, x, y, og[0] if x < 16 else ak[0])
                continue
            if is_left_edge:
                put(img, x, y, og[1] if y <= 10 else og[0])
                continue
            if is_right_edge:
                put(img, x, y, ak[0])
                continue
            if is_bot_edge and y >= 26:
                # Soft tucked seam into sand using dark earthy sandstone shade
                put(img, x, y, ch[2] if u < 0.45 else ch[1])
                continue

            # Top plane of the wide sandstone cap (y <= top_plane_bottom[x])
            if y <= top_plane_bottom.get(x, 7):
                if y == top_plane_bottom.get(x, 7):
                    # Crisp sunlit front bevel rim of the flat cap
                    if u < 0.55:
                        col = og[5]
                    elif u < 0.80:
                        col = og[4]
                    else:
                        col = og[3]
                else:
                    # Flat wind-scoured top plateau with subtle concentric tan bed ring
                    dist = math.hypot((x - 14.5) / 8.5, (y - 5.2) / 2.6)
                    if dist < 0.48:
                        col = cr[5] if (x + y) % 3 != 0 else og[5]
                    elif dist < 0.78:
                        col = og[4] if u < 0.65 else og[3]
                    else:
                        col = og[5] if u < 0.45 else og[4]
                put(img, x, y, col)
                continue

            # Front vertical/sculpted cylinder face with 3D left-to-right cylindrical shading
            band = strata_theme.get(y, "orange_mid")
            # Slight natural dip (+1 px in center) so bands wrap around cylindrical volume
            if 0.30 <= u <= 0.72 and y in (10, 14, 17, 20, 24):
                pass

            if band == "cap_rim":
                shades = [og[5], og[4], og[3], og[2]]
            elif band == "orange_bright":
                shades = [og[5], og[4], og[3], og[1]]
            elif band == "orange_mid":
                shades = [og[4], og[3], og[2], og[1]]
            elif band == "orange_dark":
                shades = [og[3], og[2], og[1], ak[1]]
            elif band == "tan_band":
                shades = [cr[5], cr[4], ch[5], ch[3]]
            elif band == "tan_rib":
                shades = [yl[4], cr[4], ch[5], ch[2]]
            elif band == "overhang_shadow":
                shades = [og[2], og[1], ak[1], ak[0]]
            elif band == "groove_deep":
                shades = [og[1], ak[2], ak[1], ak[0]]
            elif band == "groove_mid":
                shades = [og[2], og[1], ak[2], ak[1]]
            elif band == "base_blend":
                shades = [ch[6], ch[5], ch[4], ch[2]]
            else:  # base_shadow
                shades = [ch[4], ch[3], ch[2], ch[1]]

            # Directional light from top-left across curved rock column
            if u < 0.28:
                col = shades[0]
            elif u < 0.60:
                col = shades[1]
            elif u < 0.82:
                col = shades[2]
            else:
                col = shades[3]

            put(img, x, y, col)

    # 5. Add fine geological erosion details: stepped cap plateau ring, vertical weathered cracks,
    #    sunlit left shoulder highlights, and sand dust settled on horizontal ledges
    # Inner flat plateau step on top of cap
    hspan(img, 11, 18, 4, cr[5])
    hspan(img, 10, 19, 5, og[4])
    hspan(img, 11, 17, 6, og[5])
    put(img, 9, 5, yl[5])
    put(img, 8, 6, yl[5])
    put(img, 7, 7, yl[4])

    # Crisp wind-etched horizontal micro-grooves & sunlit shelf ledges
    put(img, 8, 9, yl[4])
    put(img, 9, 9, og[5])
    put(img, 10, 14, yl[4])
    put(img, 11, 14, cr[5])
    put(img, 11, 17, cr[5])
    put(img, 12, 17, cr[4])
    put(img, 10, 20, cr[5])
    put(img, 11, 20, cr[5])
    put(img, 12, 20, cr[4])
    put(img, 8, 24, cr[5])
    put(img, 9, 24, cr[5])

    # Small vertical hairline fracture on cap front & lower pedestal (breaks uniformity organically)
    put(img, 17, 9, og[2])
    put(img, 17, 10, ch[3])
    put(img, 18, 11, og[1])
    put(img, 14, 21, og[2])
    put(img, 14, 22, og[1])
    put(img, 15, 23, ak[1])

    # Wind-blown sand grains resting on flared lower pedestal shelves
    put(img, 9, 25, cr[4])
    put(img, 10, 25, cr[5])
    put(img, 11, 26, cr[4])
    put(img, 8, 26, cr[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-forked-drift-branch": (draw_forked_drift_branch(), (32, 16)),
        "fa-wind-cut-sandstone": (draw_wind_cut_sandstone(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()