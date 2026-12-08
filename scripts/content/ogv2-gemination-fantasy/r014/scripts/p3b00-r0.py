import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


PALETTE = {
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

VALID_RGBS = {
    (c[0], c[1], c[2])
    for shades in PALETTE.values()
    for c in shades
}


def C(ramp, idx):
    return PALETTE[ramp][idx]


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def get_a(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))[3]
    return 0


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    opaque = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-snow-laden-fir (32x48)
# ---------------------------------------------------------------------------
def draw_fir_tier(
    img,
    x_min,
    x_max,
    y_top,
    y_shoulder,
    front_bow,
    snow_lobes,
    green_lobes,
    cast_shadow_y_max,
):
    cx = 15.5
    half_w = (x_max - x_min) / 2.0

    y_up = {}
    y_sb = {}
    y_gb = {}

    for x in range(x_min, x_max + 1):
        dx = (x - cx) / max(half_w, 1.0)
        adx = min(1.0, abs(dx))

        yu = int(round(y_top + (y_shoulder - y_top) * (adx ** 1.32)))
        y_arc = y_shoulder + front_bow * math.sqrt(max(0.0, 1.0 - dx * dx * 0.88))

        lobe_add = 0.0
        for lx, lw, ld in snow_lobes:
            u = abs(x - lx) / lw
            if u < 1.0:
                lobe_add = max(lobe_add, ld * (1.0 - u * u))
        ysb = int(round(y_arc + lobe_add))
        if ysb < yu + 2:
            ysb = yu + 2

        g_add = 0.0
        for gx, gw, gd in green_lobes:
            u = abs(x - gx) / gw
            if u < 1.0:
                g_add = max(g_add, gd * (1.0 - u * u))

        if x == x_min or x == x_max:
            ygb = ysb + 1
        elif x == x_min + 1 or x == x_max - 1:
            ygb = ysb + max(2, int(round(g_add * 0.65)))
        else:
            ygb = ysb + max(2, int(round(1.4 + g_add)))

        y_up[x] = yu
        y_sb[x] = ysb
        y_gb[x] = ygb

    # 1. Draw dark green fir branch scallops below snow cap
    for x in range(x_min, x_max + 1):
        dx = (x - cx) / max(half_w, 1.0)
        y0 = y_sb[x]
        y1 = y_gb[x]
        for y in range(y0, y1 + 1):
            is_edge = (
                x == x_min
                or x == x_max
                or y == y1
                or (x - 1 >= x_min and y > y_gb[x - 1])
                or (x + 1 <= x_max and y > y_gb[x + 1])
            )
            if is_edge:
                col = C("foliage", 0)
            elif y <= y0 + 1:
                # Deep shadow directly under the thick snow overhang
                col = C("foliage", 0) if dx > 0.25 else C("foliage", 1)
            else:
                # Needle cluster highlights on left-facing scallops, deeper green on right
                scallop_highlight = False
                for gx, gw, _ in green_lobes:
                    if -0.75 * gw <= (x - gx) <= -0.05 * gw and y <= y1 - 2:
                        scallop_highlight = True
                        break
                if dx < -0.25:
                    col = C("foliage", 4) if scallop_highlight else C("foliage", 3)
                elif dx < 0.22:
                    col = C("foliage", 3) if scallop_highlight else C("foliage", 2)
                elif dx < 0.58:
                    col = C("foliage", 2) if scallop_highlight else C("foliage", 1)
                else:
                    col = C("foliage", 1)
            set_px(img, x, y, col)

    # 2. Draw thick 3/4 top-down drooping snow cap
    snow_mask = set()
    for x in range(x_min, x_max + 1):
        for y in range(y_up[x], y_sb[x] + 1):
            snow_mask.add((x, y))

    # Carve tiny needle cleft notches between snow lobes for evergreen detail
    for i in range(len(snow_lobes) - 1):
        nx = int(round((snow_lobes[i][0] + snow_lobes[i + 1][0]) * 0.5))
        if x_min + 2 <= nx <= x_max - 2:
            by = y_sb[nx]
            if (nx, by) in snow_mask and by > y_up[nx] + 3:
                snow_mask.discard((nx, by))
                set_px(img, nx, by, C("foliage", 0))
                set_px(img, nx, by + 1, C("foliage", 2) if nx < cx else C("foliage", 1))

    for (x, y) in sorted(snow_mask):
        dx = (x - cx) / max(half_w, 1.0)
        span = max(1, y_sb[x] - y_up[x])
        vy = (y - y_up[x]) / float(span)

        on_outer_boundary = (
            (x - 1, y) not in snow_mask
            or (x + 1, y) not in snow_mask
            or (x, y - 1) not in snow_mask
            or (x, y + 1) not in snow_mask
        )

        if on_outer_boundary:
            col = C("coolwhite", 0)
        elif y <= cast_shadow_y_max:
            # Cast shadow from upper tier onto top plane of this snow cap
            col = C("coolwhite", 1) if dx > 0.15 else C("coolwhite", 2)
        else:
            # 3/4 top-down lighting from top-left across plump snow lobes
            lobe_crest = 0.0
            for lx, lw, _ in snow_lobes:
                u = (x - lx) / lw
                if abs(u) < 0.85:
                    lobe_crest = max(lobe_crest, (1.0 - u * u) * (0.25 if u < 0 else -0.08))

            light = -0.52 * dx - 0.58 * (vy - 0.35) + lobe_crest
            if vy >= 0.84:
                col = C("coolwhite", 1) if dx > 0.1 else C("coolwhite", 2)
            elif light > 0.28:
                col = C("white", 6)
            elif light > 0.06:
                col = C("coolwhite", 5)
            elif light > -0.16:
                col = C("coolwhite", 4)
            elif light > -0.36:
                col = C("coolwhite", 3)
            else:
                col = C("coolwhite", 2)

        set_px(img, x, y, col)


def draw_snow_laden_fir():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Ground snow base and soft opaque contact shadow
    scx, scy = 15.5, 43.8
    srx, sry = 10.2, 2.5
    shadow_pts = set()
    for y in range(41, 47):
        for x in range(5, 27):
            nx = (x - scx) / srx
            ny = (y - scy) / sry
            if nx * nx + ny * ny <= 1.0:
                shadow_pts.add((x, y))

    for (x, y) in shadow_pts:
        edge = any(
            (x + ox, y + oy) not in shadow_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            set_px(img, x, y, C("coolwhite", 0))
        elif 11 <= x <= 22 and 42 <= y <= 44:
            set_px(img, x, y, C("tile", 1) if x >= 15 else C("tile", 2))
        elif x < 14 and y >= 44:
            set_px(img, x, y, C("coolwhite", 3))
        else:
            set_px(img, x, y, C("coolwhite", 1) if x >= 16 else C("coolwhite", 2))

    # 2. Short sturdy brown trunk with root flare
    for y in range(37, 45):
        if y <= 42:
            xl, xr = 13, 18
        elif y == 43:
            xl, xr = 12, 19
        else:
            xl, xr = 13, 18

        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 44:
                col = C("wood", 0)
            elif y <= 39:
                # Bough cast shadow on upper trunk
                col = C("wood", 2) if x <= 14 else C("wood", 1)
            else:
                if x <= 13:
                    col = C("wood", 3)
                elif x == 14:
                    col = C("wood", 5) if y == 41 else C("wood", 4)
                elif x == 15:
                    col = C("wood", 3)
                elif x == 16:
                    col = C("wood", 2)
                else:
                    col = C("wood", 1)
            set_px(img, x, y, col)

    # Small root snow tuck on front-left of trunk base
    set_px(img, 11, 44, C("coolwhite", 4))
    set_px(img, 12, 44, C("coolwhite", 3))
    set_px(img, 19, 44, C("coolwhite", 2))

    # 3. Tier 3 (Bottom widest drooping tier)
    draw_fir_tier(
        img,
        x_min=2,
        x_max=29,
        y_top=22,
        y_shoulder=31,
        front_bow=3.2,
        snow_lobes=[(5.0, 3.2, 2.0), (10.2, 3.3, 2.4), (15.5, 3.5, 2.8), (20.8, 3.3, 2.4), (26.0, 3.2, 2.0)],
        green_lobes=[(5.2, 3.0, 2.6), (10.3, 3.1, 3.2), (15.5, 3.2, 2.6), (20.7, 3.1, 3.2), (25.8, 3.0, 2.6)],
        cast_shadow_y_max=29,
    )

    # 4. Tier 2 (Middle drooping tier)
    draw_fir_tier(
        img,
        x_min=4,
        x_max=27,
        y_top=12,
        y_shoulder=20,
        front_bow=2.8,
        snow_lobes=[(6.8, 3.2, 2.0), (12.4, 3.4, 2.5), (18.6, 3.4, 2.5), (24.2, 3.2, 2.0)],
        green_lobes=[(7.0, 3.0, 2.6), (12.5, 3.2, 3.1), (18.5, 3.2, 3.1), (24.0, 3.0, 2.6)],
        cast_shadow_y_max=18,
    )

    # 5. Tier 1 (Top crown tier)
    draw_fir_tier(
        img,
        x_min=7,
        x_max=24,
        y_top=1,
        y_shoulder=9,
        front_bow=2.5,
        snow_lobes=[(9.5, 3.0, 1.8), (15.5, 3.5, 2.6), (21.5, 3.0, 1.8)],
        green_lobes=[(9.8, 2.8, 2.5), (15.5, 3.2, 3.0), (21.2, 2.8, 2.5)],
        cast_shadow_y_max=-1,
    )

    # Soften extreme peak to a rounded 4px snow hood
    set_px(img, 14, 1, C("coolwhite", 0))
    set_px(img, 15, 1, C("coolwhite", 0))
    set_px(img, 16, 1, C("coolwhite", 0))
    set_px(img, 17, 1, C("coolwhite", 0))
    set_px(img, 14, 2, C("white", 6))
    set_px(img, 15, 2, C("white", 6))
    set_px(img, 16, 2, C("coolwhite", 5))

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-frozen-reed-clump (32x32)
# ---------------------------------------------------------------------------
def draw_frost_blade(img, p0, p1, p2, base_half_w, tip_snow=False):
    steps = 48
    body = {}
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]

        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(1e-5, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen
        if ny > 0 and nx > 0:
            nx, ny = -nx, -ny

        hw = base_half_w * (1.0 - 0.78 * (t ** 1.15))
        samples = max(3, int(math.ceil(hw * 4)) + 1)
        for s in range(samples):
            u = -1.0 + 2.0 * (s / float(samples - 1)) if samples > 1 else 0.0
            px_x = int(round(bx + nx * hw * u))
            px_y = int(round(by + ny * hw * u))
            key = (px_x, px_y)
            # Light favors upper-left normal + higher up on the blade
            lit = (-0.65 * nx - 0.75 * ny) * u + 0.35 * t
            if key not in body or lit > body[key][0]:
                body[key] = (lit, t)

    if not body:
        return

    # 1px dark frost-blue outline around the blade
    outline_pts = set()
    for (x, y) in body:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + ox, y + oy)
            if nb not in body:
                outline_pts.add(nb)

    # Keep blade tight by outlining outer boundary pixels of a slightly thicker mask
    # or using boundary of body when wide, plus direct core pixels
    for (x, y), (lit, t) in body.items():
        is_border = any(
            (x + ox, y + oy) not in body
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border and t < 0.88 and len(body) > 14:
            # Check if removing border leaves core intact; otherwise color core and outline outside
            pass

    for (x, y) in outline_pts:
        if 1 <= x <= 30 and 1 <= y <= 30:
            set_px(img, x, y, C("glass", 0))

    for (x, y), (lit, t) in body.items():
        if t < 0.16:
            idx = 1 if lit < 0.0 else 2
        elif lit > 0.45:
            idx = 6
        elif lit > 0.18:
            idx = 5
        elif lit > -0.08:
            idx = 4
        elif lit > -0.32:
            idx = 3
        else:
            idx = 2
        set_px(img, x, y, C("glass", idx))

    if tip_snow:
        tx, ty = int(round(p2[0])), int(round(p2[1]))
        set_px(img, tx, ty, C("white", 6))
        set_px(img, tx, ty - 1, C("coolwhite", 0))
        set_px(img, tx - 1, ty, C("coolwhite", 0))
        set_px(img, tx + 1, ty, C("coolwhite", 4))
        set_px(img, tx + 1, ty - 1, C("coolwhite", 0))


def draw_cattail(img, x0, x1, y_cap_top, y_head_bot, y_stalk_bot):
    cx = int(round((x0 + x1) * 0.5))

    # Woody frozen stalk beneath head
    for y in range(y_head_bot, y_stalk_bot + 1):
        set_px(img, cx - 1, y, C("wood", 0))
        set_px(img, cx, y, C("wood", 3) if y > y_head_bot + 1 else C("wood", 1))
        set_px(img, cx + 1, y, C("wood", 0))

    # Thick velvety brown cylindrical cattail head
    y_head_top = y_cap_top + 2
    width = x1 - x0 + 1
    for y in range(y_head_top, y_head_bot + 1):
        for x in range(x0, x1 + 1):
            if y == y_head_bot:
                if x0 < x < x1:
                    set_px(img, x, y, C("wood", 0))
                continue
            if x == x0 or x == x1:
                col = C("wood", 0)
            else:
                rel = (x - x0) / float(width - 1)
                under_cap = y <= y_cap_top + 4
                if under_cap:
                    col = C("wood", 2) if rel < 0.45 else C("wood", 1)
                elif rel <= 0.28:
                    col = C("wood", 5) if (y_head_top + 3 <= y <= y_head_bot - 3) else C("wood", 4)
                elif rel <= 0.52:
                    col = C("wood", 3)
                elif rel <= 0.72:
                    col = C("wood", 2)
                else:
                    col = C("wood", 1)
            set_px(img, x, y, col)

    # Plump 3/4 top-down white snow cap on the tip of the cattail head
    y_cap_bot = y_cap_top + 3
    cap_pts = set()
    for y in range(y_cap_top, y_cap_bot + 1):
        for x in range(x0, x1 + 1):
            if (y == y_cap_top or y == y_cap_bot) and (x == x0 or x == x1):
                continue
            cap_pts.add((x, y))

    for (x, y) in cap_pts:
        edge = any(
            (x + ox, y + oy) not in cap_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            col = C("coolwhite", 0)
        else:
            rel_x = (x - x0) / float(max(1, x1 - x0))
            rel_y = (y - y_cap_top) / 3.0
            if rel_x <= 0.45 and rel_y <= 0.55:
                col = C("white", 6)
            elif rel_x <= 0.65 and rel_y <= 0.68:
                col = C("coolwhite", 5)
            elif rel_x <= 0.78:
                col = C("coolwhite", 4)
            else:
                col = C("coolwhite", 2)
        set_px(img, x, y, col)


def draw_bent_front_blade(img, p_root, p_kink, p_tip):
    # Shadow tucked on snow underneath the bent leaf arch
    steps_s = 18
    for i in range(steps_s + 1):
        t = i / float(steps_s)
        sx = int(round((1 - t) * p_root[0] + t * p_tip[0]))
        sy = int(round((1 - t) * (p_root[1] + 1) + t * (p_tip[1] + 1)))
        if 3 <= sx <= 28 and 22 <= sy <= 29 and get_a(img, sx, sy) == 255:
            set_px(img, sx, sy, C("tile", 2) if t < 0.5 else C("coolwhite", 1))

    # Draw rising segment to kink, then folded segment pressed onto front snow
    seg1 = []
    for i in range(12):
        t = i / 11.0
        seg1.append(((1 - t) * p_root[0] + t * p_kink[0], (1 - t) * p_root[1] + t * p_kink[1], 0.4 * t))
    seg2 = []
    for i in range(22):
        t = i / 21.0
        seg2.append(((1 - t) * p_kink[0] + t * p_tip[0], (1 - t) * p_kink[1] + t * p_tip[1], 0.4 + 0.6 * t))

    pts = {}
    for bx, by, prog in seg1 + seg2:
        ix, iy = int(round(bx)), int(round(by))
        pts[(ix, iy)] = max(pts.get((ix, iy), -1.0), prog)
        if prog < 0.78:
            pts[(ix, iy + 1)] = max(pts.get((ix, iy + 1), -1.0), prog - 0.05)

    for (x, y) in list(pts.keys()):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + ox, y + oy)
            if nb not in pts:
                # Near tip pressed into snow, cradle with dark snow groove instead of heavy outline
                if pts[(x, y)] > 0.72 and oy >= 0 and get_a(img, nb[0], nb[1]) == 255:
                    set_px(img, nb[0], nb[1], C("coolwhite", 1))
                else:
                    set_px(img, nb[0], nb[1], C("glass", 0))

    for (x, y), prog in pts.items():
        if 0.30 <= prog <= 0.52:
            col = C("glass", 6)  # Icy highlight right on the bent crease knuckle
        elif prog < 0.30:
            col = C("glass", 3)
        elif prog < 0.75:
            col = C("glass", 5) if (x + y) % 2 == 0 else C("glass", 4)
        else:
            col = C("glass", 4)
        set_px(img, x, y, col)

    # Partial snow overlap at the pressed distal tip so it sits embedded in the snow
    tx, ty = int(round(p_tip[0])), int(round(p_tip[1]))
    set_px(img, tx, ty + 1, C("coolwhite", 4))
    if tx < 16:
        set_px(img, tx - 1, ty, C("coolwhite", 5))
    else:
        set_px(img, tx + 1, ty, C("coolwhite", 3))


def draw_frozen_reed_clump():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. 3/4 top-down snow mound base with ground contact shadow
    mcx, mcy = 15.5, 25.5
    mrx, mry = 13.0, 4.6
    snow_base = set()
    for y in range(20, 31):
        for x in range(2, 30):
            nx = (x - mcx) / mrx
            ny = (y - mcy) / mry
            if nx * nx + ny * ny <= 1.0:
                snow_base.add((x, y))

    for (x, y) in snow_base:
        edge = any(
            (x + ox, y + oy) not in snow_base
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - mcx) / mrx
        ny = (y - mcy) / mry
        if edge:
            col = C("coolwhite", 0)
        elif 10 <= x <= 21 and 22 <= y <= 24:
            # Root crown pit contact shadow
            col = C("tile", 1) if 12 <= x <= 19 else C("coolwhite", 0)
        else:
            lit = -0.45 * nx - 0.65 * ny
            if ny > 0.62:
                col = C("coolwhite", 1) if nx > 0.0 else C("coolwhite", 2)
            elif lit > 0.34:
                col = C("white", 6)
            elif lit > 0.14:
                col = C("coolwhite", 5)
            elif lit > -0.10:
                col = C("coolwhite", 4)
            elif lit > -0.32:
                col = C("coolwhite", 3)
            else:
                col = C("coolwhite", 2)
        set_px(img, x, y, col)

    # 2. Fan of frost-blue blades (background & outer spray)
    draw_frost_blade(img, (13.0, 22.0), (11.5, 16.0), (11.5, 10.0), 0.85, tip_snow=False)
    draw_frost_blade(img, (18.0, 22.0), (19.5, 16.0), (19.5, 10.5), 0.85, tip_snow=False)
    draw_frost_blade(img, (11.5, 22.5), (6.0, 17.5), (2.5, 15.5), 1.05, tip_snow=False)
    draw_frost_blade(img, (19.5, 22.5), (25.0, 18.0), (28.5, 16.0), 1.05, tip_snow=False)
    draw_frost_blade(img, (12.0, 22.0), (7.0, 14.5), (4.0, 9.0), 1.05, tip_snow=True)
    draw_frost_blade(img, (19.0, 22.0), (24.0, 15.0), (27.0, 9.5), 1.05, tip_snow=True)

    # 3. Three thick brown cattail heads with plump white snow caps on their tips
    draw_cattail(img, x0=6, x1=10, y_cap_top=4, y_head_bot=15, y_stalk_bot=22)
    draw_cattail(img, x0=13, x1=18, y_cap_top=1, y_head_bot=13, y_stalk_bot=22)
    draw_cattail(img, x0=21, x1=25, y_cap_top=5, y_head_bot=16, y_stalk_bot=22)

    # Midground frost-blue blades framing the lower stalks
    draw_frost_blade(img, (13.5, 22.5), (12.0, 18.5), (11.2, 15.5), 0.75, tip_snow=False)
    draw_frost_blade(img, (17.5, 22.5), (19.2, 18.5), (20.0, 15.5), 0.75, tip_snow=False)

    # 4. Bent leaves pressed into the snow in front
    draw_bent_front_blade(img, (12.0, 22.5), (9.5, 21.0), (5.0, 26.5))
    draw_bent_front_blade(img, (19.0, 22.5), (21.5, 21.5), (26.0, 26.5))
    draw_bent_front_blade(img, (15.5, 22.5), (15.0, 21.0), (13.5, 28.0))

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-snow-roller-curl (32x32)
# ---------------------------------------------------------------------------
def draw_snow_roller_curl():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Ground snow track & opaque contact shadow beneath the wind-rolled cylinder
    ground_pts = set()
    for y in range(19, 30):
        for x in range(2, 30):
            # Capsule-shaped snow bed following the roller's 3/4 ground footprint
            best_d = 999.0
            for i in range(17):
                t = i / 16.0
                gx = 7.5 + 13.5 * t
                gy = 20.5 + 4.8 * t
                grx = 5.8 + 2.2 * t
                gry = 2.6 + 0.8 * t
                d = ((x - gx) / grx) ** 2 + ((y - gy) / gry) ** 2
                if d < best_d:
                    best_d = d
            if best_d <= 1.0:
                ground_pts.add((x, y))

    for (x, y) in ground_pts:
        edge = any(
            (x + ox, y + oy) not in ground_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            set_px(img, x, y, C("coolwhite", 0))
        elif x <= 6 and y <= 22:
            # Wind-scoured snow trail behind the roller
            set_px(img, x, y, C("coolwhite", 4) if y <= 20 else C("coolwhite", 3))
        elif 7 <= x <= 25 and 21 <= y <= 27:
            # Deep contact shadow directly under cylinder belly & spiral end
            set_px(img, x, y, C("tile", 1) if x >= 14 else C("tile", 2))
        else:
            set_px(img, x, y, C("coolwhite", 2) if x < 15 else C("coolwhite", 1))

    # 2. 3/4 Top-down cylinder geometry: far-left end -> near-right end
    cx0, cy0, rx0, ry0 = 8.6, 12.6, 6.2, 7.4
    cx1, cy1, rx1, ry1 = 20.0, 16.5, 8.0, 8.8
    ax_dx = cx1 - cx0
    ax_dy = cy1 - cy0
    ax_len2 = ax_dx * ax_dx + ax_dy * ax_dy

    barrel_pts = set()
    near_pts = set()

    for y in range(4, 28):
        for x in range(2, 30):
            # Check near-end ellipse
            nu = (x - cx1) / rx1
            nv = (y - cy1) / ry1
            if nu * nu + nv * nv <= 1.0:
                near_pts.add((x, y))

            # Check swept cylinder barrel
            in_b = False
            for i in range(33):
                t = i / 32.0
                cx = cx0 + ax_dx * t
                cy = cy0 + ax_dy * t
                rx = rx0 + (rx1 - rx0) * t
                ry = ry0 + (ry1 - ry0) * t
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    in_b = True
                    break
            if in_b:
                barrel_pts.add((x, y))

    # Add protruding bottom-front rolled snow sheet flap along the base of the barrel
    flap_pts = set()
    for i in range(25):
        t = 0.08 + 0.82 * (i / 24.0)
        fx = int(round(cx0 + ax_dx * t - 2.6))
        fy = int(round(cy0 + ax_dy * t + (ry0 + (ry1 - ry0) * t) * 0.86))
        for ox in range(-1, 2):
            for oy in range(0, 2):
                flap_pts.add((fx + ox, fy + oy))

    roller_all = barrel_pts | near_pts | flap_pts

    # 3. Shade smooth white crest & curved cylindrical flank on the barrel
    for (x, y) in barrel_pts | flap_pts:
        if (x, y) in near_pts:
            continue
        is_silhouette = any(
            (x + ox, y + oy) not in roller_all
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_silhouette:
            set_px(img, x, y, C("coolwhite", 0))
            continue

        t_proj = ((x - cx0) * ax_dx + (y - cy0) * ax_dy) / ax_len2
        t_clamped = max(0.0, min(1.0, t_proj))
        cy_loc = cy0 + ax_dy * t_clamped
        ry_loc = ry0 + (ry1 - ry0) * t_clamped
        vn = (y - cy_loc) / ry_loc

        if (x, y) in flap_pts and vn > 0.72:
            # Tucked outer lip of the wind-rolled snow sheet
            col = C("coolwhite", 4) if (x, y - 1) not in flap_pts else C("coolwhite", 2)
        elif vn < -0.78:
            col = C("coolwhite", 5)
        elif vn < -0.28:
            # Broad, smooth white 3/4 top plane crest catching top-left light
            col = C("white", 6)
        elif vn < 0.06:
            col = C("coolwhite", 5)
        elif vn < 0.36:
            col = C("coolwhite", 4)
        elif vn < 0.64:
            col = C("coolwhite", 3)
        elif vn < 0.84:
            col = C("coolwhite", 2)
        else:
            col = C("coolwhite", 1)

        set_px(img, x, y, col)

    # Subtle crease shadow right above the tucked bottom snow flap
    for i in range(18):
        t = 0.12 + 0.72 * (i / 17.0)
        sx = int(round(cx0 + ax_dx * t - 2.2))
        sy = int(round(cy0 + ax_dy * t + (ry0 + (ry1 - ry0) * t) * 0.74))
        if (sx, sy) in barrel_pts and (sx, sy) not in near_pts:
            set_px(img, sx, sy, C("coolwhite", 1))

    # 4. Shade Near-End outer snow face
    for (x, y) in near_pts:
        is_silhouette = any(
            (x + ox, y + oy) not in roller_all
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_silhouette:
            set_px(img, x, y, C("coolwhite", 0))
            continue

        nu = (x - cx1) / rx1
        nv = (y - cy1) / ry1
        on_inner_rim = any(
            (x + ox, y + oy) not in near_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        if on_inner_rim:
            # Keep top crest seamless white; gently bevel the lower-left barrel seam
            if nv < -0.22:
                col = C("white", 6)
            elif nv < 0.15:
                col = C("coolwhite", 5)
            elif nv < 0.55:
                col = C("coolwhite", 3)
            else:
                col = C("coolwhite", 2)
        else:
            lit = -0.45 * nu - 0.55 * nv
            if lit > 0.30:
                col = C("white", 6)
            elif lit > 0.05:
                col = C("coolwhite", 5)
            elif lit > -0.22:
                col = C("coolwhite", 4)
            elif lit > -0.48:
                col = C("coolwhite", 3)
            else:
                col = C("coolwhite", 2)
        set_px(img, x, y, col)

    # 5. Deep Blue Spiral Hollow inside the near end
    hcx, hcy = 20.2, 16.7
    hrx, hry = 5.6, 6.3
    hollow_pts = set()
    for (x, y) in near_pts:
        hu = (x - hcx) / hrx
        hv = (y - hcy) / hry
        if hu * hu + hv * hv <= 1.0:
            hollow_pts.add((x, y))

    # Base recessed glacier-blue cavity with frosted transition rim
    for (x, y) in hollow_pts:
        hu = (x - hcx) / hrx
        hv = (y - hcy) / hry
        hr = math.hypot(hu, hv)
        is_rim = any(
            (x + ox, y + oy) not in hollow_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_rim:
            # Frosted ice-blue lip dropping into deep blue hollow
            col = C("blue", 5) if (hu + hv > -0.1) else C("blue", 4)
        elif hr < 0.44:
            col = C("blue", 0)
        elif hu + hv < -0.15:
            # Overhung upper-left cavity wall in deeper blue shadow
            col = C("blue", 1) if hr < 0.76 else C("blue", 2)
        else:
            col = C("blue", 2) if hr < 0.68 else C("blue", 3)
        set_px(img, x, y, col)

    # Inner spiral snow-ice curl winding clockwise from outer bottom-left snow wall into hollow
    curl_core = set()
    curl_bevel = set()
    steps_c = 160
    ang_start = 0.72 * math.pi
    ang_span = 1.82 * math.pi

    for i in range(steps_c + 1):
        s = i / float(steps_c)
        ang = ang_start + s * ang_span
        rf = 0.38 + 0.30 * ((1.0 - s) ** 1.35) + 0.32 * math.exp(-s * 7.0)
        px_f = hcx + 5.4 * rf * math.cos(ang)
        py_f = hcy + 6.1 * rf * math.sin(ang)

        # 2px thick continuous spiral snow-ice ribbon
        for ox in (-0.42, 0.42):
            for oy in (-0.42, 0.42):
                ix = int(round(px_f + ox))
                iy = int(round(py_f + oy))
                if (ix, iy) in near_pts:
                    curl_core.add((ix, iy))

    # Bridge the start of the spiral cleanly into the bottom-left snow wall
    for bx, by in ((15, 21), (16, 21), (16, 22), (17, 21)):
        if (bx, by) in near_pts:
            curl_core.add((bx, by))

    for (x, y) in curl_core:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + ox, y + oy)
            if nb in hollow_pts and nb not in curl_core:
                curl_bevel.add(nb)

    # Deepen spiral groove & central hollow core so the blue spiral channel winds uninterrupted
    core_pts = set()
    for y in range(15, 19):
        for x in range(19, 22):
            if ((x - 20.0) / 1.7) ** 2 + ((y - 16.7) / 2.1) ** 2 <= 1.0:
                core_pts.add((x, y))
                curl_core.discard((x, y))

    # Open the spiral throat at bottom-left of core so outer groove flows into central tunnel
    throat_pts = {(18, 17), (18, 18), (18, 19), (19, 18)}
    for tp in throat_pts:
        curl_core.discard(tp)

    for (x, y) in curl_bevel:
        if (x, y) in core_pts or (x, y) in throat_pts:
            continue
        hu = (x - hcx) / hrx
        hv = (y - hcy) / hry
        hr = math.hypot(hu, hv)
        if hr > 0.55:
            set_px(img, x, y, C("blue", 3) if (hu + hv > 0.1) else C("blue", 2))
        else:
            set_px(img, x, y, C("blue", 1))

    for (x, y) in curl_core:
        hu = (x - hcx) / hrx
        hv = (y - hcy) / hry
        # Shade inner snow curl from bright snow near outer rim/top to icy blue inside hollow
        if hv < -0.25:
            col = C("coolwhite", 4)
        elif hu < -0.25 and hv < 0.35:
            col = C("coolwhite", 3)
        elif hv > 0.32 and hu > -0.15:
            # Inner tip curling deep into blue shadow
            col = C("blue", 5) if x >= 20 else C("blue", 4)
        else:
            col = C("coolwhite", 3) if hu > 0.2 else C("blue", 5)
        set_px(img, x, y, col)

    # Crisp deep midnight-blue spiral throat & central tunnel core
    for (x, y) in throat_pts:
        if (x, y) in hollow_pts:
            set_px(img, x, y, C("blue", 1))

    for (x, y) in core_pts:
        if (x == 19 or x == 20) and (y == 16 or y == 17):
            set_px(img, x, y, C("blue", 0))
        else:
            set_px(img, x, y, C("blue", 0) if x == 19 else C("blue", 1))

    # Reinforce deep blue outer spiral channel so every turn reads crisply at 1x
    for i in range(120):
        s = i / 119.0
        ang = 0.80 * math.pi + s * (1.72 * math.pi)
        rf = 0.78 - 0.54 * s
        gx = int(round(hcx + 5.3 * rf * math.cos(ang)))
        gy = int(round(hcy + 6.0 * rf * math.sin(ang)))
        if (gx, gy) in hollow_pts and (gx, gy) not in curl_core:
            if s > 0.74:
                set_px(img, gx, gy, C("blue", 0))
            elif s > 0.35:
                set_px(img, gx, gy, C("blue", 1))
            else:
                set_px(img, gx, gy, C("blue", 2) if gy > 16 else C("blue", 1))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Keep ImageDraw referenced cleanly per allowed Pillow contract
    _ = ImageDraw

    sprites = [
        ("fa-snow-laden-fir", 32, 48, draw_snow_laden_fir),
        ("fa-frozen-reed-clump", 32, 32, draw_frozen_reed_clump),
        ("fa-snow-roller-curl", 32, 32, draw_snow_roller_curl),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()