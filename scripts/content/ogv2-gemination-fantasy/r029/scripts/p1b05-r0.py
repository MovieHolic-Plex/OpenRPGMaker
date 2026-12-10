import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

PALETTE_HEX = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_row(img, x0, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            set_px(img, x0 + i, y, c)


def draw_contact_shadow(img, cx, cy, rx, ry):
    ink = PAL["ink"]
    w, h = img.size
    for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.56:
                set_px(img, x, y, ink[0])
            elif d2 <= 1.0:
                set_px(img, x, y, ink[1])


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for r, g, b, a in img.getdata():
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} detected")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Pixel RGB {(r, g, b)} is outside locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-fairy-petal-ball-gown (32x48)
# ---------------------------------------------------------------------------
def build_petal_ball_gown():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cedar = PAL["cedar"]
    pink = PAL["pink"]
    fol = PAL["foliage"]

    # 1. Soft contact shadow beneath wooden foot
    draw_contact_shadow(img, 16.0, 44.8, 9.2, 1.9)

    # 2. Inner back underside of hollow bell skirt behind wooden post
    for y in range(37, 40):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.8
            dy = (y - 37.8) / 1.8
            if dx * dx + dy * dy <= 1.0:
                set_px(img, x, y, pink[0] if y == 39 or abs(dx) > 0.82 else pink[1])

    # 3. Hazel wooden foot & turned post
    draw_row(img, 11, 41, [cedar[0], cedar[5], cedar[5], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[2], cedar[0]])
    draw_row(
        img,
        9,
        42,
        [cedar[0], cedar[5], cedar[6], cedar[5], cedar[4], cedar[4], cedar[3], cedar[3], cedar[3], cedar[2], cedar[2], cedar[2], cedar[1], cedar[0]],
    )
    draw_row(
        img,
        8,
        43,
        [
            cedar[0],
            cedar[4],
            cedar[5],
            cedar[5],
            cedar[4],
            cedar[4],
            cedar[3],
            cedar[3],
            cedar[2],
            cedar[2],
            cedar[2],
            cedar[1],
            cedar[1],
            cedar[1],
            cedar[1],
            cedar[0],
        ],
    )
    draw_row(
        img,
        8,
        44,
        [
            cedar[0],
            cedar[3],
            cedar[4],
            cedar[3],
            cedar[0],
            cedar[0],
            cedar[3],
            cedar[3],
            cedar[2],
            cedar[1],
            cedar[0],
            cedar[0],
            cedar[2],
            cedar[1],
            cedar[1],
            cedar[0],
        ],
    )
    draw_row(
        img,
        8,
        45,
        [None, cedar[0], cedar[0], cedar[0], None, None, cedar[0], cedar[0], cedar[0], cedar[0], None, None, cedar[0], cedar[0], cedar[0], None],
    )

    # Central wooden shaft & turned collar
    for y in range(36, 41):
        under_hem = y <= 39
        c_left = cedar[3] if under_hem else cedar[4]
        c_right = cedar[1] if under_hem else cedar[2]
        draw_row(img, 14, y, [cedar[0], c_left, c_right, cedar[0]])
    draw_row(img, 13, 41, [cedar[0], cedar[5], cedar[4], cedar[3], cedar[2], cedar[0]])
    draw_row(img, 14, 42, [cedar[4], cedar[3], cedar[2], cedar[2]])

    # 4. Three tiers of pink petals flaring into a bell skirt
    def render_petal_tier(y_start, y_end_max, hw_top, hw_bot, y_hem_base, ellip_drop, petal_arch, boundaries, prev_mask):
        mask = set()
        meta = {}
        span = float(max(1, y_hem_base - y_start))
        for y in range(y_start, y_end_max + 1):
            t = max(0.0, min(1.25, (y - y_start) / span))
            # Bell curve flare: faster outward flare through mid-skirt
            bell_t = math.sin(min(1.0, t) * math.pi * 0.5) * 0.65 + min(1.0, t) * 0.35
            hw = hw_top + (hw_bot - hw_top) * bell_t
            for x in range(2, 30):
                u = (x - 15.5) / hw
                if abs(u) > 1.0:
                    continue
                p_idx = 0
                for idx in range(len(boundaries) - 1):
                    if boundaries[idx] <= u <= boundaries[idx + 1]:
                        p_idx = idx
                        break
                ua, ub = boundaries[p_idx], boundaries[p_idx + 1]
                uc = 0.5 * (ua + ub)
                uh = max(0.01, 0.5 * (ub - ua))
                v = (u - uc) / uh
                y_hem = y_hem_base + ellip_drop * (1.0 - u * u) - petal_arch * (v * v)
                if y <= y_hem:
                    mask.add((x, y))
                    w_prog = max(0.0, min(1.0, (y - y_start) / max(1.0, y_hem - y_start)))
                    meta[(x, y)] = (u, v, w_prog, p_idx, y_hem - y)

        for x, y in mask:
            u, v, w_prog, p_idx, dist_hem = meta[(x, y)]
            is_edge = (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y + 1) not in mask
                or (y == y_start and (x, y - 1) not in prev_mask)
            )
            if is_edge:
                set_px(img, x, y, pink[0])
                continue

            # Under-tier occlusion shadow
            under_prev = (x, y - 1) in prev_mask or (x, y - 2) in prev_mask

            # Crease between adjacent petals
            is_crease = abs(v) > 0.80 and dist_hem > 0.6

            # Illumination combining 3/4 top-left global bell volume + individual petal convexity + upper top-plane slope
            light = (
                0.52
                - 0.36 * u
                - 0.14 * v
                + 0.14 * (1.0 - v * v)
                + 0.16 * (1.0 - w_prog)
            )
            if under_prev:
                light -= 0.28
            if is_crease:
                light -= 0.24

            if light < 0.24:
                shade = pink[1]
            elif light < 0.44:
                shade = pink[2]
            elif light < 0.66:
                shade = pink[3]
            elif light < 0.84:
                shade = pink[4]
            else:
                shade = pink[5]

            # Crisp rim highlight along lower-left scalloped petal edge
            if not under_prev and not is_crease and 0.9 <= dist_hem <= 1.9 and u < 0.25 and v < 0.35:
                shade = pink[5] if u < -0.15 else pink[4]

            set_px(img, x, y, shade)
        return mask

    tier3_bounds = [-1.0, -0.68, -0.35, 0.0, 0.35, 0.68, 1.0]
    tier2_bounds = [-1.0, -0.60, -0.20, 0.20, 0.60, 1.0]
    tier1_bounds = [-1.0, -0.48, 0.0, 0.48, 1.0]

    # Precompute upper masks so under-tier shadows cast downward onto lower tiers
    def compute_tier_mask(y_start, y_end_max, hw_top, hw_bot, y_hem_base, ellip_drop, petal_arch, boundaries):
        m = set()
        span = float(max(1, y_hem_base - y_start))
        for y in range(y_start, y_end_max + 1):
            t = max(0.0, min(1.25, (y - y_start) / span))
            bell_t = math.sin(min(1.0, t) * math.pi * 0.5) * 0.65 + min(1.0, t) * 0.35
            hw = hw_top + (hw_bot - hw_top) * bell_t
            for x in range(2, 30):
                u = (x - 15.5) / hw
                if abs(u) > 1.0:
                    continue
                p_idx = 0
                for idx in range(len(boundaries) - 1):
                    if boundaries[idx] <= u <= boundaries[idx + 1]:
                        p_idx = idx
                        break
                ua, ub = boundaries[p_idx], boundaries[p_idx + 1]
                v = (u - 0.5 * (ua + ub)) / max(0.01, 0.5 * (ub - ua))
                if y <= y_hem_base + ellip_drop * (1.0 - u * u) - petal_arch * (v * v):
                    m.add((x, y))
        return m

    bodice_shadow_mask = {(x, y) for y in range(10, 19) for x in range(10, 22)}
    bodice_shadow_mask.update({(x, 19) for x in range(13, 19)})

    m1 = compute_tier_mask(17, 26, 4.7, 8.6, 23.2, 2.0, 2.0, tier1_bounds)
    m2 = compute_tier_mask(23, 33, 7.6, 11.6, 30.2, 2.3, 2.2, tier2_bounds)

    # Render bottom-to-top so upper petal tiers naturally overlap lower tiers
    render_petal_tier(29, 40, 10.4, 13.6, 37.6, 2.6, 2.3, tier3_bounds, m2)
    render_petal_tier(23, 33, 7.6, 11.6, 30.2, 2.3, 2.2, tier2_bounds, m1)
    render_petal_tier(17, 26, 4.7, 8.6, 23.2, 2.0, 2.0, tier1_bounds, bodice_shadow_mask)

    # 5. Headless hazel dress stand shoulders & turned neck finial (3/4 top plane)
    # Back strap collar hints behind shoulders
    draw.line([(10, 6), (12, 6)], fill=fol[0])
    draw.line([(19, 6), (21, 6)], fill=fol[0])

    # Wooden shoulder top plane (y=6..10)
    draw_row(img, 11, 6, [cedar[0], cedar[5], cedar[5], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[2], cedar[0]])
    draw_row(img, 10, 7, [cedar[0], cedar[5], cedar[6], cedar[5], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[2], cedar[1], cedar[0]])
    draw_row(img, 10, 8, [cedar[0], cedar[5], cedar[5], cedar[5], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[2], cedar[1], cedar[0]])
    draw_row(img, 11, 9, [cedar[0], cedar[4], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[2], cedar[1], cedar[0]])
    draw_row(img, 13, 10, [cedar[4], cedar[3], cedar[3], cedar[2], cedar[2], cedar[1]])

    # Turned wooden headless neck knob (y=2..6, x=13..18)
    draw_row(img, 14, 2, [cedar[0], cedar[0], cedar[0], cedar[0]])
    draw_row(img, 13, 3, [cedar[0], cedar[6], cedar[6], cedar[5], cedar[4], cedar[0]])
    draw_row(img, 13, 4, [cedar[0], cedar[5], cedar[5], cedar[4], cedar[3], cedar[0]])
    draw_row(img, 13, 5, [cedar[0], cedar[4], cedar[3], cedar[2], cedar[1], cedar[0]])
    draw_row(img, 14, 6, [cedar[2], cedar[2], cedar[1], cedar[1]])

    # 6. Green fairy bodice wrapping the torso (y=7..19)
    # Shoulder straps curving down into sweetheart neckline
    draw_row(img, 9, 7, [fol[0], fol[5], fol[4], fol[0]])
    draw_row(img, 19, 7, [fol[0], fol[3], fol[2], fol[0]])
    draw_row(img, 9, 8, [fol[0], fol[5], fol[6], fol[4], fol[0]])
    draw_row(img, 18, 8, [fol[0], fol[3], fol[2], fol[1], fol[0]])
    draw_row(img, 9, 9, [fol[0], fol[5], fol[5], fol[4], fol[3], fol[0]])
    draw_row(img, 17, 9, [fol[0], fol[3], fol[3], fol[2], fol[1], fol[0]])

    # Sweetheart bust & tapered bodice with central laced seam
    draw_row(img, 9, 10, [fol[0], fol[5], fol[6], fol[5], fol[4], fol[0], fol[0], fol[0], fol[0], fol[3], fol[3], fol[2], fol[1], fol[0]])
    draw_row(img, 9, 11, [fol[0], fol[5], fol[6], fol[5], fol[4], fol[4], fol[2], fol[3], fol[3], fol[3], fol[2], fol[2], fol[1], fol[0]])
    draw_row(img, 9, 12, [fol[0], fol[4], fol[5], fol[5], fol[4], fol[3], fol[5], fol[2], fol[3], fol[3], fol[2], fol[1], fol[1], fol[0]])
    draw_row(img, 10, 13, [fol[0], fol[4], fol[5], fol[4], fol[4], fol[2], fol[3], fol[3], fol[2], fol[2], fol[1], fol[0]])
    draw_row(img, 10, 14, [fol[0], fol[4], fol[5], fol[4], fol[3], fol[5], fol[2], fol[3], fol[2], fol[1], fol[1], fol[0]])
    draw_row(img, 11, 15, [fol[0], fol[4], fol[4], fol[3], fol[2], fol[3], fol[3], fol[2], fol[1], fol[0]])
    draw_row(img, 11, 16, [fol[0], fol[4], fol[4], fol[3], fol[4], fol[2], fol[2], fol[2], fol[1], fol[0]])
    # Leaf-pointed peplum waist overlapping Tier 1 petals
    draw_row(img, 10, 17, [fol[0], fol[5], fol[4], fol[4], fol[3], fol[2], fol[3], fol[2], fol[2], fol[1], fol[1], fol[0]])
    draw_row(img, 11, 18, [fol[0], fol[0], fol[4], fol[3], fol[3], fol[2], fol[2], fol[1], fol[0], fol[0]])
    draw_row(img, 13, 19, [fol[0], fol[0], fol[3], fol[2], fol[0], fol[0]])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-fairy-spinning-sycamore-toy (32x32)
# ---------------------------------------------------------------------------
def build_spinning_sycamore_toy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]

    # 1. Soft contact shadow under bark dish
    draw_contact_shadow(img, 16.2, 26.0, 11.8, 2.8)

    # Organic bark rim perturbation
    def bark_bump(ang):
        return 0.35 * math.sin(7.0 * ang + 0.6) + 0.22 * math.cos(11.0 * ang - 0.4)

    def dish_outer(x, y):
        ang = math.atan2(y - 19.6, x - 15.5)
        b = bark_bump(ang)
        dx = (x - 15.5) / (13.4 + b)
        dy = (y - 19.6) / (7.6 + 0.4 * b)
        return dx * dx + dy * dy <= 1.0

    def dish_rim_outer(x, y):
        ang = math.atan2(y - 18.0, x - 15.5)
        b = bark_bump(ang)
        dx = (x - 15.5) / (13.2 + b)
        dy = (y - 18.0) / (6.5 + 0.35 * b)
        return dx * dx + dy * dy <= 1.0

    def dish_inner(x, y):
        ang = math.atan2(y - 18.2, x - 15.5)
        b = 0.5 * bark_bump(ang)
        dx = (x - 15.5) / (11.1 + b)
        dy = (y - 18.2) / (5.1 + 0.25 * b)
        return dx * dx + dy * dy <= 1.0

    dish_mask = {(x, y) for y in range(10, 29) for x in range(1, 31) if dish_outer(x, y) or dish_rim_outer(x, y)}
    inner_mask = {(x, y) for (x, y) in dish_mask if dish_inner(x, y)}

    def paint_bark_wall(x, y):
        is_edge = (
            (x - 1, y) not in dish_mask
            or (x + 1, y) not in dish_mask
            or (x, y - 1) not in dish_mask
            or (x, y + 1) not in dish_mask
        )
        if is_edge:
            set_px(img, x, y, wood[0])
            return

        # Top rim lip vs rugged outer bark wall
        in_rim_top = dish_rim_outer(x, y) and not dish_inner(x, y) and y <= 23
        u = (x - 15.5) / 13.5
        # Craggy vertical/diagonal bark fissures
        fissure = ((x * 3 + y) % 5 == 0) or ((x - y) % 7 == 0 and y >= 22)

        if in_rim_top and y <= 22:
            if u < -0.25:
                c = wood[6] if not fissure else wood[4]
            elif u < 0.30:
                c = wood[5] if not fissure else wood[3]
            else:
                c = wood[4] if not fissure else wood[2]
            set_px(img, x, y, c)
        else:
            if fissure:
                c = wood[0] if u > 0.2 else wood[1]
            else:
                if u < -0.35:
                    c = wood[4]
                elif u < 0.15:
                    c = wood[3]
                elif u < 0.55:
                    c = wood[2]
                else:
                    c = wood[1]
            set_px(img, x, y, c)

    # 2. Draw full dish base & concave wood interior first
    for x, y in dish_mask:
        if (x, y) not in inner_mask:
            paint_bark_wall(x, y)

    for x, y in inner_mask:
        # 1px inner rim drop crease along top-left lip
        if (x, y - 1) not in inner_mask:
            set_px(img, x, y, wood[1] if x < 18 else cedar[2])
            continue
        dx = (x - 15.5) / 11.1
        dy = (y - 18.2) / 5.1
        r = math.hypot(dx, dy)
        # Concave bowl lit from top-left: bottom-right inner slope faces light
        bowl_light = 0.48 + 0.22 * dx + 0.24 * dy
        # Subtle wood grain rings
        ring = abs(r - 0.58) < 0.08 or abs(r - 0.84) < 0.06
        if ring:
            bowl_light -= 0.12

        # Cast shadow inside dish beneath tilted flower top and sideways stem
        sdx = (x - 14.6) / 6.8
        sdy = (y - 19.3) / 2.7
        stem_shadow = 17 <= x <= 25 and 16 <= y <= 18
        if sdx * sdx + sdy * sdy <= 1.0 or stem_shadow:
            set_px(img, x, y, cedar[0] if sdx * sdx + sdy * sdy <= 0.55 else cedar[1])
        else:
            if bowl_light < 0.36:
                set_px(img, x, y, cedar[2])
            elif bowl_light < 0.56:
                set_px(img, x, y, cedar[3])
            elif bowl_light < 0.74:
                set_px(img, x, y, cedar[4])
            else:
                set_px(img, x, y, cedar[5])

    # 3. Bottom conical yellow spin-tip peeking from underside of tilted top inside left of dish
    peg_pixels = {
        (7, 15): yellow[0],
        (8, 14): yellow[0], (8, 15): yellow[4], (8, 16): yellow[2], (8, 17): yellow[0],
        (9, 14): yellow[0], (9, 15): yellow[3], (9, 16): yellow[1], (9, 17): yellow[0],
    }
    for (px_x, px_y), col in peg_pixels.items():
        set_px(img, px_x, px_y, col)

    # 4. Chunky blue flower-shaped spinning top (tilted in dish)
    ax_x, ax_y = 0.975, -0.222
    up_x, up_y = 0.222, 0.975
    cx_front, cy_front = 16.0, 12.8

    def in_flower_disc(x, y, cx, cy):
        rx = x - cx
        ry = y - cy
        u_p = (rx * ax_x + ry * ax_y) / 0.66
        v_p = rx * up_x + ry * up_y
        r = math.hypot(u_p, v_p)
        ang = math.atan2(v_p, u_p)
        lobe = 0.5 + 0.5 * math.cos(5.0 * (ang - 0.32))
        max_r = 5.2 + 3.7 * (lobe ** 0.65)
        return r <= max_r, r, ang, lobe, u_p, v_p

    front_mask = set()
    front_info = {}
    body_mask = set()
    extrude_steps = [0.0, 0.7, 1.4, 2.1, 2.8, 3.4]

    for y in range(2, 25):
        for x in range(6, 25):
            hit_f, r_f, ang_f, lobe_f, u_f, v_f = in_flower_disc(x, y, cx_front, cy_front)
            if hit_f:
                front_mask.add((x, y))
                body_mask.add((x, y))
                front_info[(x, y)] = (r_f, ang_f, lobe_f, u_f, v_f)
            else:
                for s in extrude_steps[1:]:
                    hit_s, _, _, _, _, _ = in_flower_disc(x, y, cx_front - ax_x * s, cy_front - ax_y * s)
                    if hit_s:
                        body_mask.add((x, y))
                        break

    for x, y in body_mask:
        is_outer = (
            (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y - 1) not in body_mask
            or (x, y + 1) not in body_mask
        )
        if is_outer:
            set_px(img, x, y, blue[0])
            continue

        if (x, y) not in front_mask:
            # Chunky 3D extruded petal sidewall on left/top/bottom
            ny = (y - 13.0) / 8.5
            nx = (x - 13.5) / 6.0
            side_light = 0.56 - 0.42 * ny - 0.16 * nx
            if side_light > 0.78:
                set_px(img, x, y, blue[5])
            elif side_light > 0.56:
                set_px(img, x, y, blue[4])
            elif side_light > 0.34:
                set_px(img, x, y, blue[3])
            elif side_light > 0.16:
                set_px(img, x, y, blue[2])
            else:
                set_px(img, x, y, blue[1])
        else:
            r_f, ang_f, lobe_f, u_f, v_f = front_info[(x, y)]
            is_front_bevel = (x - 1, y) not in front_mask or (x, y - 1) not in front_mask

            # Central socket around stem hub
            if r_f <= 2.1:
                set_px(img, x, y, blue[1] if r_f > 1.3 else blue[0])
                continue

            # 5 radial petal creases separating the 5 flower lobes
            if lobe_f < 0.13 and r_f > 2.1:
                set_px(img, x, y, blue[1] if v_f > -2.0 else blue[2])
                continue

            # Bevel rim between top-left chunky thickness and tilted flower face
            if is_front_bevel and v_f < 2.0 and u_f < 1.5:
                set_px(img, x, y, blue[5] if v_f < -0.5 else blue[4])
                continue

            face_light = 0.56 - 0.24 * (u_f / 6.5) - 0.32 * (v_f / 8.5) + 0.14 * lobe_f
            if face_light > 0.80:
                set_px(img, x, y, blue[5])
            elif face_light > 0.60:
                set_px(img, x, y, blue[4])
            elif face_light > 0.40:
                set_px(img, x, y, blue[3])
            elif face_light > 0.22:
                set_px(img, x, y, blue[2])
            else:
                set_px(img, x, y, blue[1])

    # 5. Short yellow stem pointing sideways out of the flower center
    stem_mask = set()
    stem_coords = {}
    sx0, sy0 = 15.8, 12.8
    stem_len = 9.2
    for y in range(8, 18):
        for x in range(14, 28):
            rx = x - sx0
            ry = y - sy0
            along = rx * ax_x + ry * ax_y
            perp = rx * up_x + ry * up_y
            # Rounded base & slightly flared rounded sideways tip cap
            if -0.6 <= along <= stem_len:
                rad = 2.15 if along < stem_len - 1.4 else 2.25 * math.sqrt(max(0.0, 1.0 - ((along - (stem_len - 1.4)) / 1.6) ** 2)) + 0.55
                if along < 0.3:
                    rad *= 0.82
                if abs(perp) <= rad:
                    stem_mask.add((x, y))
                    stem_coords[(x, y)] = (along, perp, rad)

    for x, y in stem_mask:
        along, perp, rad = stem_coords[(x, y)]
        is_edge = (
            (x - 1, y) not in stem_mask
            or (x + 1, y) not in stem_mask
            or (x, y - 1) not in stem_mask
            or (x, y + 1) not in stem_mask
        )
        if is_edge:
            set_px(img, x, y, yellow[0])
            continue

        # End cap plane at right tip
        if along >= stem_len - 1.5:
            set_px(img, x, y, yellow[4] if perp < 0.0 else yellow[3])
        else:
            if perp < -0.55:
                set_px(img, x, y, yellow[5] if along < 5.5 else yellow[4])
            elif perp < 0.35:
                set_px(img, x, y, yellow[3])
            else:
                set_px(img, x, y, yellow[2] if perp < 0.95 else yellow[1])

    # 6. Re-draw front bark rim lip cradling bottom of resting flower top
    for x, y in dish_mask:
        if (x, y) not in inner_mask and y >= 20:
            # Only redraw front lip (below inner bowl centerline at this x)
            if y >= 18.2 + 2.4 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 13.0) ** 2))):
                paint_bark_wall(x, y)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-fairy-leaf-collared-bottle (32x32)
# ---------------------------------------------------------------------------
def build_leaf_collared_bottle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pink = PAL["pink"]
    green = PAL["green"]
    white = PAL["white"]

    # 1. Soft contact shadow beneath broad base
    draw_contact_shadow(img, 16.0, 27.6, 10.8, 2.2)

    # 2. Broad glass base (y=22..28, x=5..26)
    base_mask = set()
    for y in range(22, 29):
        for x in range(4, 28):
            dx = (x - 15.5) / 10.5
            dy_top = (y - 24.3) / 2.4
            dy_bot = (y - 25.6) / 2.4
            in_top = dx * dx + dy_top * dy_top <= 1.0
            in_bot = dx * dx + dy_bot * dy_bot <= 1.0
            in_mid = abs(dx) <= 1.0 and 24.3 <= y <= 25.6
            if in_top or in_bot or in_mid:
                base_mask.add((x, y))

    for x, y in base_mask:
        is_edge = (
            (x - 1, y) not in base_mask
            or (x + 1, y) not in base_mask
            or (x, y - 1) not in base_mask
            or (x, y + 1) not in base_mask
        )
        if is_edge:
            set_px(img, x, y, pink[0])
            continue
        u = (x - 15.5) / 10.5
        if y <= 24:
            if u < -0.45:
                set_px(img, x, y, white[6] if x in (6, 7) and y == 24 else pink[5])
            elif u < 0.20:
                set_px(img, x, y, pink[4])
            else:
                set_px(img, x, y, pink[3] if u < 0.65 else pink[2])
        else:
            if y == 25 and -0.65 <= u <= -0.05:
                set_px(img, x, y, pink[5])
            elif u < -0.30:
                set_px(img, x, y, pink[4])
            elif u < 0.20:
                set_px(img, x, y, pink[3])
            elif u < 0.60:
                set_px(img, x, y, pink[2])
            else:
                set_px(img, x, y, pink[1])

    # 3. Flattened pink glass perfume bottle body (y=12..25, x=6..25)
    bottle_mask = set()
    for y in range(12, 26):
        for x in range(5, 27):
            dx_top = (x - 15.5) / 9.5
            dy_top = (y - 16.4) / 3.8
            dx_bot = (x - 15.5) / 8.5
            dy_bot = (y - 22.8) / 2.2
            in_sh = dx_top * dx_top + dy_top * dy_top <= 1.0
            in_wa = dx_bot * dx_bot + dy_bot * dy_bot <= 1.0
            if 16.4 <= y <= 22.8:
                t = (y - 16.4) / (22.8 - 16.4)
                rx = 9.5 + (8.5 - 9.5) * (t * t) + 0.35 * math.sin(math.pi * t)
                in_wall = abs(x - 15.5) <= rx
            else:
                in_wall = False
            if in_sh or in_wa or in_wall:
                bottle_mask.add((x, y))

    for x, y in bottle_mask:
        on_left = (x - 1, y) not in bottle_mask
        on_right = (x + 1, y) not in bottle_mask
        on_top = (x, y - 1) not in bottle_mask
        on_bot = (x, y + 1) not in bottle_mask
        if on_left or on_right or on_top:
            set_px(img, x, y, pink[0])
            continue
        if on_bot:
            # Glass seam where flattened flask meets broad pedestal base
            set_px(img, x, y, pink[1] if x >= 15 else pink[2])
            continue

        u = (x - 15.5) / 9.2
        # 3/4 upper shoulder plane vs front face & internal liquid
        in_top_plane = ((x - 15.5) / 8.5) ** 2 + ((y - 16.0) / 3.0) ** 2 <= 1.0 and y <= 18
        in_liquid = ((x - 15.5) / 6.8) ** 2 + ((y - 20.6) / 2.9) ** 2 <= 1.0 and y >= 18
        in_meniscus = ((x - 15.5) / 6.6) ** 2 + ((y - 18.6) / 1.3) ** 2 <= 1.0

        if in_top_plane and not in_meniscus:
            if u < -0.25:
                set_px(img, x, y, pink[5])
            elif u < 0.35:
                set_px(img, x, y, pink[4])
            else:
                set_px(img, x, y, pink[3])
        elif in_meniscus:
            set_px(img, x, y, pink[4] if u < 0.25 else pink[3])
        elif in_liquid:
            if u < -0.28:
                set_px(img, x, y, pink[3])
            elif u < 0.30:
                set_px(img, x, y, pink[2])
            else:
                set_px(img, x, y, pink[1])
        else:
            # Thick translucent outer glass wall around liquid
            if u < -0.45:
                set_px(img, x, y, pink[5])
            elif u < 0.20:
                set_px(img, x, y, pink[4])
            elif u < 0.65:
                set_px(img, x, y, pink[3])
            else:
                set_px(img, x, y, pink[2])

    # Crisp crystal glass specular highlight streak & right-wall inner bounce glint
    for gx, gy, gc in [
        (8, 17, white[6]),
        (8, 18, white[6]),
        (8, 19, white[6]),
        (9, 17, white[5]),
        (8, 20, white[5]),
        (9, 21, pink[5]),
        (22, 20, pink[3]),
        (22, 21, pink[3]),
    ]:
        if (gx, gy) in bottle_mask:
            set_px(img, gx, gy, gc)

    # 4. Two leaf-shaped shoulders & central leaf collar (y=10..18, x=2..29)
    leaf_mask = set()
    leaf_meta = {}

    def eval_leaf_side(x, y, side):
        # side = -1 for left leaf (x=2..13), +1 for right leaf (x=18..29)
        t = (12.5 - x) / 10.5 if side == -1 else (x - 18.5) / 10.5
        if t < -0.10 or t > 1.03:
            return False, 0.0, 0.0
        tc = max(0.0, min(1.0, t))
        my = 12.3 + 2.9 * (tc ** 1.25) - 0.65 * math.sin(math.pi * tc)
        hw = 3.25 * math.sin(math.pi * (tc ** 0.70)) + 0.35 * (1.0 - tc)
        if t > 0.96:
            hw = min(hw, 0.6)
        dy = y - my
        if abs(dy) <= hw:
            return True, tc, dy
        return False, 0.0, 0.0

    for y in range(10, 19):
        for x in range(2, 30):
            hit_l, tl, dyl = eval_leaf_side(x, y, -1)
            hit_r, tr, dyr = eval_leaf_side(x, y, +1)
            # Central collar ring around bottle neck
            in_collar = ((x - 15.5) / 4.7) ** 2 + ((y - 12.6) / 1.9) ** 2 <= 1.0
            if hit_l:
                leaf_mask.add((x, y))
                leaf_meta[(x, y)] = (-1, tl, dyl)
            elif hit_r:
                leaf_mask.add((x, y))
                leaf_meta[(x, y)] = (+1, tr, dyr)
            elif in_collar:
                leaf_mask.add((x, y))
                leaf_meta[(x, y)] = (0, (x - 15.5) / 4.7, y - 12.6)

    # Subtle cast shadow from leaf shoulders onto pink glass bottle
    for x, y in leaf_mask:
        for sy in (y + 1, y + 2):
            if (x, sy) in bottle_mask and (x, sy) not in leaf_mask:
                set_px(img, x, sy, pink[2] if x < 15 else pink[1])

    for x, y in leaf_mask:
        is_edge = (
            (x - 1, y) not in leaf_mask
            or (x + 1, y) not in leaf_mask
            or (x, y - 1) not in leaf_mask
            or (x, y + 1) not in leaf_mask
        )
        if is_edge:
            set_px(img, x, y, green[0])
            continue

        side, t_val, dy_val = leaf_meta[(x, y)]
        if side == -1:
            # Left leaf shoulder (faces top-left light)
            if abs(dy_val) <= 0.42 and 0.15 < t_val < 0.85:
                set_px(img, x, y, green[5])
            elif 0.42 < dy_val <= 1.05 and 0.15 < t_val < 0.82:
                set_px(img, x, y, green[2])
            elif dy_val < 0:
                set_px(img, x, y, green[5] if t_val > 0.25 else green[4])
            else:
                set_px(img, x, y, green[4] if t_val > 0.45 else green[3])
        elif side == +1:
            # Right leaf shoulder (shaded on lower-right slope)
            if abs(dy_val) <= 0.42 and 0.15 < t_val < 0.85:
                set_px(img, x, y, green[4])
            elif 0.42 < dy_val <= 1.05 and 0.15 < t_val < 0.82:
                set_px(img, x, y, green[1])
            elif dy_val < 0:
                set_px(img, x, y, green[4] if t_val < 0.35 else green[3])
            else:
                set_px(img, x, y, green[2] if t_val < 0.55 else green[1])
        else:
            # Central leaf collar
            if t_val < -0.25:
                set_px(img, x, y, green[5])
            elif t_val < 0.25:
                set_px(img, x, y, green[4] if dy_val < 0 else green[3])
            else:
                set_px(img, x, y, green[2] if t_val < 0.6 else green[1])

    # Crisp V-notch crease at front center of leaf collar
    set_px(img, 15, 13, green[2])
    set_px(img, 16, 13, green[1])
    set_px(img, 15, 14, green[0])
    set_px(img, 16, 14, green[0])

    # 5. Short pink glass neck seated inside green leaf collar (y=10..12, x=12..19)
    draw_row(img, 12, 11, [pink[0], pink[5], pink[4], pink[3], pink[3], pink[2], pink[1], pink[0]])
    draw_row(img, 12, 12, [pink[0], pink[4], pink[4], pink[3], pink[2], pink[2], pink[1], pink[0]])
    draw_row(img, 13, 13, [pink[0], pink[3], pink[2], pink[2], pink[1], pink[0]])

    # 6. Large faceted stopper shaped like a rosebud (y=1..11, x=9..22)
    p0, p1, p2, p3, p4, p5 = pink
    w5, w6 = white[5], white[6]

    # Pointed bud apex & 3/4 top spiral petal crown (y=1..4)
    draw_row(img, 15, 1, [p0, p0])
    draw_row(img, 13, 2, [p0, p0, w6, p4, p0, p0])
    draw_row(img, 11, 3, [p0, p5, w6, p5, p4, p3, p2, p3, p2, p0])
    draw_row(img, 10, 4, [p0, p5, p5, p4, p2, p2, p1, p3, p3, p2, p1, p0])

    # Overlapping gem-cut rosebud petals with sharp crystal facet planes & central vertical ridge (y=5..11)
    draw_row(img, 9, 5, [p0, p5, p5, p2, w5, p5, p5, p4, p4, p1, p2, p2, p1, p0])
    draw_row(img, 9, 6, [p0, p5, w6, p5, p2, p4, p5, p3, p3, p1, p2, p2, p1, p0])
    draw_row(img, 9, 7, [p0, p5, p5, p4, p2, p4, p5, p3, p3, p1, p2, p1, p1, p0])
    draw_row(img, 9, 8, [p0, p4, p4, p4, p2, p4, p5, p3, p2, p1, p1, p2, p1, p0])
    draw_row(img, 10, 9, [p0, p4, p3, p2, p4, p4, p3, p2, p1, p1, p1, p0])
    draw_row(img, 11, 10, [p0, p3, p2, p3, p4, p2, p2, p1, p1, p0])
    draw_row(img, 13, 11, [p0, p0, p2, p1, p0, p0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-petal-ball-gown", (32, 48), build_petal_ball_gown()),
        ("fa-fairy-spinning-sycamore-toy", (32, 32), build_spinning_sycamore_toy()),
        ("fa-fairy-leaf-collared-bottle", (32, 32), build_leaf_collared_bottle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()