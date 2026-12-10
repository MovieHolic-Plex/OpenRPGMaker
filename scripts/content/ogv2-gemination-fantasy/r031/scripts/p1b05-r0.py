import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    if h is None:
        return (0, 0, 0, 0)
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color))


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(color))


def poly(draw, pts, color):
    draw.polygon(pts, fill=hex_to_rgba(color))


def draw_edgewise_platter(img, cx, cy, rx, ry, rim_shift, lobes, y_ramp, rng):
    w, h = img.size
    mask = {}
    for y in range(max(0, int(cy - ry - 3)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 4)), min(w, int(cx + rx + 3))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            th = math.atan2(dy, dx)
            sc = 1.0 + 0.055 * math.cos(lobes * th)
            rn_face = math.hypot(dx, dy) / sc

            dx_r = (x - (cx - rim_shift)) / rx
            th_r = math.atan2(dy, dx_r)
            sc_r = 1.0 + 0.055 * math.cos(lobes * th_r)
            rn_rim = math.hypot(dx_r, dy) / sc_r

            if rn_face <= 1.0 or rn_rim <= 1.0:
                mask[(x, y)] = (rn_face, rn_rim, dx, dy, th)

    for (x, y), (rn_face, rn_rim, dx, dy, th) in mask.items():
        is_border = any(
            (x + ox, y + oy) not in mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, y_ramp[0])
            continue

        if rn_face > 1.0:
            # Thick brass outer rim seen from the left side
            if dy < -0.35:
                col = y_ramp[5] if dy > -0.75 else y_ramp[4]
            elif dy < 0.25:
                col = y_ramp[4]
            elif dy < 0.65:
                col = y_ramp[3]
            else:
                col = y_ramp[2]
            px(img, x, y, col)
        else:
            # Foreshortened front scalloped rim + recessed hammered dish face
            if rn_face >= 0.72:
                light = -0.5 * dx - 0.8 * dy + 0.14 * math.cos(lobes * th)
                if dx < -0.55 and rn_face > 0.84:
                    col = y_ramp[2]
                elif light > 0.45:
                    col = y_ramp[5]
                elif light > 0.10:
                    col = y_ramp[4]
                elif light > -0.30:
                    col = y_ramp[3]
                else:
                    col = y_ramp[2]
            elif rn_face >= 0.58:
                # Concave lip drop shadow on left, bright bounce on lower-right
                if dx < 0.0:
                    col = y_ramp[1] if dy < 0.2 else y_ramp[2]
                else:
                    col = y_ramp[4] if dy > -0.1 else y_ramp[3]
            else:
                # Hammered recessed platter basin
                base_idx = 3 if dy < 0.25 else 2
                if dx > 0.1 and dy < 0.0:
                    base_idx = 4
                if (x + y * 2) % 4 == 0:
                    base_idx = min(5, base_idx + 1)
                elif (x + y * 2) % 4 == 2 and rng.random() < 0.65:
                    base_idx = max(1, base_idx - 1)
                col = y_ramp[base_idx]
            px(img, x, y, col)


def draw_showcase_platter(img, cx, cy, rx, ry, lobes, y_ramp):
    w, h = img.size
    mask = {}
    for y in range(0, h):
        for x in range(0, w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            th = math.atan2(dy, dx)
            sc = 1.0 + 0.078 * math.cos(lobes * th)
            rn_face = math.hypot(dx, dy) / sc

            # Slight upper-left/top 3D brass thickness plane behind the scalloped face
            dx_b = (x - (cx + 0.35)) / rx
            dy_b = (y - (cy - 0.85)) / ry
            th_b = math.atan2(dy_b, dx_b)
            sc_b = 1.0 + 0.078 * math.cos(lobes * th_b)
            rn_back = math.hypot(dx_b, dy_b) / sc_b

            if rn_face <= 1.0 or (dy < -0.15 and rn_back <= 1.0):
                mask[(x, y)] = (rn_face, rn_back, dx, dy, th)

    for (x, y), (rn_face, rn_back, dx, dy, th) in mask.items():
        is_border = any(
            (x + ox, y + oy) not in mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, y_ramp[0])
            continue

        if rn_face > 1.0:
            # Visible top thickness bevel of the standing banquet platter
            px(img, x, y, y_ramp[5] if dx < 0.15 else y_ramp[4])
            continue

        if rn_face >= 0.71:
            # Scalloped embossed banquet rim
            petal = math.cos(lobes * th)
            light = -0.68 * dx - 0.73 * dy + 0.18 * petal
            if petal < -0.72 and 0.75 <= rn_face <= 0.88:
                # Fluted crease between adjacent scallops
                col = y_ramp[2] if light > 0.0 else y_ramp[1]
            elif light > 0.58:
                col = y_ramp[5]
            elif light > 0.20:
                col = y_ramp[4]
            elif light > -0.22:
                col = y_ramp[3]
            elif light > -0.58:
                col = y_ramp[2]
            else:
                col = y_ramp[1]
            px(img, x, y, col)
        elif rn_face >= 0.61:
            # Concave inner step ring (inverted relief lighting)
            inner_l = 0.68 * dx + 0.73 * dy
            if inner_l < -0.25:
                col = y_ramp[1]
            elif inner_l < 0.12:
                col = y_ramp[2]
            elif inner_l < 0.48:
                col = y_ramp[4]
            else:
                col = y_ramp[5]
            px(img, x, y, col)
        else:
            # Broad hammered brass center basin + embossed central boss
            if rn_face < 0.16:
                boss_l = -0.7 * dx - 0.7 * dy
                if rn_face > 0.11:
                    col = y_ramp[2] if boss_l < 0.1 else y_ramp[4]
                else:
                    col = y_ramp[5] if boss_l > 0.15 else y_ramp[4]
                px(img, x, y, col)
                continue

            sheen = abs(0.65 * dx - 0.75 * dy + 0.08)
            light = -0.55 * dx - 0.55 * dy
            if light > 0.25:
                idx = 4
            elif light > -0.22:
                idx = 3
            else:
                idx = 2

            if sheen < 0.14:
                idx = min(5, idx + 1)

            # Hand-hammered planishing facets across the basin
            hx = (x + (y % 2) * 2) % 4
            hy = y % 3
            if hx == 0 and hy == 0:
                idx = max(1, idx - 1)
            elif hx == 1 and hy == 1:
                idx = min(5, idx + 1)

            px(img, x, y, y_ramp[idx])


def make_brass_platter_rack():
    rng = random.Random(101)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PALETTE["wood"]
    Y = PALETTE["yellow"]
    INK = PALETTE["ink"]
    ASP = PALETTE["asphalt"]

    # 1. Ground contact shadow (opaque dark ramp shades only)
    rect(draw, 4, 28, 44, 29, ASP[0])
    hline(img, 5, 43, 28, INK[0])
    rect(draw, 3, 29, 9, 30, INK[0])
    rect(draw, 38, 29, 44, 30, INK[0])
    px(img, 2, 29, ASP[0])
    px(img, 45, 29, ASP[0])
    px(img, 45, 28, ASP[1])

    # 2. Back oak rail & dark slotted rack interior (3/4 top-down frame)
    rect(draw, 4, 14, 43, 18, W[0])
    hline(img, 5, 42, 15, W[5])
    hline(img, 5, 19, 15, W[6])
    rect(draw, 5, 16, 42, 17, W[3])
    hline(img, 5, 42, 18, W[1])

    # Interior bottom cradle slats
    rect(draw, 5, 19, 42, 22, W[1])
    hline(img, 6, 41, 20, W[0])
    vline(img, 8, 18, 22, W[0])
    vline(img, 16, 18, 22, W[0])

    # Left oak cheek (top plane clearly visible running front-to-back)
    poly(draw, [(4, 14), (6, 14), (6, 22), (3, 22), (3, 15)], W[5])
    px(img, 4, 14, W[0])
    vline(img, 3, 15, 22, W[0])
    vline(img, 4, 15, 21, W[6])
    vline(img, 5, 15, 21, W[5])
    vline(img, 6, 15, 21, W[0])

    # 3. Platter 1 (leftmost hammered brass platter standing edgewise)
    draw_edgewise_platter(img, cx=9.3, cy=13.4, rx=3.1, ry=8.9, rim_shift=1.1, lobes=10, y_ramp=Y, rng=rng)

    # Oak slot divider 1 (between platter 1 and platter 2)
    vline(img, 11, 15, 21, W[0])
    vline(img, 12, 15, 21, W[5])
    px(img, 12, 15, W[6])
    vline(img, 13, 15, 21, W[0])

    # 4. Platter 2 (middle-left larger hammered brass platter standing edgewise)
    draw_edgewise_platter(img, cx=16.7, cy=12.8, rx=3.5, ry=9.6, rim_shift=1.2, lobes=10, y_ramp=Y, rng=rng)

    # Oak slot divider 2 (between platter 2 and showcase largest platter)
    vline(img, 19, 15, 21, W[0])
    vline(img, 20, 15, 21, W[5])
    px(img, 20, 15, W[6])
    vline(img, 21, 15, 21, W[0])

    # 5. Platter 3 (largest banquet platter, scalloped face turned toward viewer)
    draw_showcase_platter(img, cx=31.0, cy=12.5, rx=10.5, ry=10.2, lobes=12, y_ramp=Y)

    # 6. Right oak cheek (3/4 top plane + shaded right exterior wall)
    vline(img, 41, 15, 21, W[0])
    vline(img, 42, 15, 21, W[4])
    vline(img, 43, 15, 21, W[3])
    px(img, 43, 14, W[0])
    vline(img, 44, 15, 28, W[0])
    vline(img, 42, 22, 28, W[2])
    vline(img, 43, 21, 28, W[1])

    # 7. Front low oak rack rail & corner feet (overlapping bottom edges of platters)
    hline(img, 3, 42, 21, W[0])
    # Top plane of front rail
    hline(img, 4, 41, 22, W[5])
    hline(img, 4, 10, 22, W[6])
    hline(img, 13, 18, 22, W[6])
    hline(img, 21, 26, 22, W[6])
    # Slight contact darkening on top rail right next to seated brass platters
    hline(img, 8, 10, 22, W[4])
    hline(img, 16, 18, 22, W[4])
    hline(img, 28, 35, 22, W[4])

    # Front rail chamfer + oak woodgrain apron
    hline(img, 4, 41, 23, W[4])
    hline(img, 4, 19, 23, W[5])
    rect(draw, 4, 24, 41, 26, W[3])
    # Woodgrain streaks and right-side shading
    hline(img, 6, 15, 24, W[4])
    hline(img, 22, 31, 25, W[4])
    hline(img, 10, 20, 26, W[2])
    hline(img, 26, 41, 26, W[2])
    rect(draw, 36, 24, 41, 26, W[2])
    hline(img, 38, 41, 26, W[1])

    # Mortise/peg details at rail & divider joints
    for jx in (5, 12, 20, 40):
        px(img, jx, 24, W[1])
        px(img, jx, 25, W[4] if jx < 35 else W[3])

    # Front rail bottom edge and left/right oak feet
    vline(img, 3, 22, 28, W[0])
    hline(img, 8, 38, 27, W[0])

    # Left foot
    rect(draw, 4, 27, 7, 28, W[3])
    hline(img, 5, 7, 28, W[2])
    px(img, 8, 28, W[0])
    hline(img, 3, 8, 29, W[0])

    # Right foot
    rect(draw, 39, 27, 42, 28, W[2])
    hline(img, 40, 42, 28, W[1])
    px(img, 38, 28, W[0])
    hline(img, 38, 44, 29, W[0])

    return img


def draw_broad_loop_handle(img, hx0, s_ramp, top_boost=0):
    # 10px wide x 5px tall broad forged strap-loop handle with hollow slot
    hx1 = hx0 + 9
    hline(img, hx0 + 1, hx1 - 1, 0, s_ramp[0])
    vline(img, hx0, 1, 4, s_ramp[0])
    vline(img, hx1, 1, 4, s_ramp[0])

    # Broad top iron strap surface
    for x in range(hx0 + 1, hx1):
        if x <= hx0 + 3:
            c = s_ramp[min(6, 5 + top_boost)]
        elif x <= hx0 + 6:
            c = s_ramp[min(5, 4 + top_boost)]
        else:
            c = s_ramp[3]
        px(img, x, 1, c)

    # Left and right strap legs
    px(img, hx0 + 1, 2, s_ramp[4])
    px(img, hx0 + 1, 3, s_ramp[4])
    px(img, hx0 + 1, 4, s_ramp[3])

    px(img, hx1 - 1, 2, s_ramp[3])
    px(img, hx1 - 1, 3, s_ramp[2])
    px(img, hx1 - 1, 4, s_ramp[2])

    # Inner outline around the open loop slot
    hline(img, hx0 + 2, hx1 - 2, 2, s_ramp[0])
    hline(img, hx0 + 2, hx1 - 2, 4, s_ramp[0])
    px(img, hx0 + 2, 3, s_ramp[0])
    px(img, hx1 - 2, 3, s_ramp[0])

    # Punch open transparent loop hole (binary alpha 0)
    for x in range(hx0 + 3, hx1 - 2):
        px(img, x, 3, None)


def draw_cowbell_body(img, bx0, bx1, mx0, mx1, s_ramp, cavity_dark):
    # Back crown outline at y=4
    hline(img, bx0, bx1, 4, s_ramp[0])

    # Flared 3/4 top plane sloping & widening from y=5..7 down to mouth at y=8
    for y in range(5, 8):
        t = (y - 4) / 4.0
        lx = int(round(bx0 + (mx0 - bx0) * t))
        rx = int(round(bx1 + (mx1 - bx1) * t))
        px(img, lx, y, s_ramp[0])
        px(img, rx, y, s_ramp[0])
        span = max(1, rx - lx - 1)
        for x in range(lx + 1, rx):
            rel = (x - (lx + 1)) / float(span)
            if rel < 0.28:
                col = s_ramp[5]
            elif rel < 0.68:
                col = s_ramp[4]
            elif rel < 0.86:
                col = s_ramp[3]
            else:
                col = s_ramp[2]
            px(img, x, y, col)
        # Subtle forged center ridge & top-left gleam
        mid_x = (lx + rx) // 2
        if y == 6:
            px(img, mid_x, y, s_ramp[5])
        if y == 7 and lx + 1 < rx:
            px(img, lx + 1, y, s_ramp[6])

    # Square mouth facing forward (y=8..14, width 10px)
    # Top lip of square mouth (y=8)
    px(img, mx0, 8, s_ramp[0])
    px(img, mx1, 8, s_ramp[0])
    for x in range(mx0 + 1, mx1):
        if x <= mx0 + 2:
            c = s_ramp[6]
        elif x <= mx0 + 6:
            c = s_ramp[5]
        else:
            c = s_ramp[4]
        px(img, x, 8, c)

    # Vertical square mouth walls + hollow dark interior + clapper (y=9..12)
    for y in range(9, 13):
        px(img, mx0, y, s_ramp[0])
        px(img, mx1, y, s_ramp[0])
        px(img, mx0 + 1, y, s_ramp[5] if y == 9 else (s_ramp[4] if y < 12 else s_ramp[3]))
        px(img, mx1 - 1, y, s_ramp[3] if y == 9 else (s_ramp[2] if y < 12 else s_ramp[1]))
        for x in range(mx0 + 2, mx1 - 1):
            px(img, x, y, cavity_dark)
        if y == 12:
            px(img, mx0 + 2, 12, s_ramp[0])
            px(img, mx1 - 2, 12, s_ramp[0])

    # Iron clapper rod and forged clapper ball inside the hollow square mouth
    px(img, mx0 + 4, 9, s_ramp[1])
    px(img, mx0 + 4, 10, s_ramp[2])
    px(img, mx0 + 4, 11, s_ramp[5])
    px(img, mx0 + 5, 11, s_ramp[3])
    px(img, mx0 + 4, 12, s_ramp[3])
    px(img, mx0 + 5, 12, s_ramp[2])

    # Bottom metal rim of square mouth (y=13) and dark outline (y=14)
    px(img, mx0, 13, s_ramp[0])
    px(img, mx1, 13, s_ramp[0])
    for x in range(mx0 + 1, mx1):
        if x <= mx0 + 3:
            c = s_ramp[3]
        elif x <= mx0 + 6:
            c = s_ramp[4]
        else:
            c = s_ramp[2]
        px(img, x, 13, c)
    hline(img, mx0, mx1, 14, s_ramp[0])


def make_linked_cowbells():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    S = PALETTE["steel"]
    KURO0 = PALETTE["kuro"][0]
    ASP = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow under the three square mouths
    hline(img, 2, 29, 15, ASP[0])
    hline(img, 3, 9, 15, KURO0)
    hline(img, 13, 19, 15, KURO0)
    hline(img, 23, 29, 15, KURO0)

    # 2. Three broad loop handles overlapping shingle-style behind (right -> center -> left)
    draw_broad_loop_handle(img, hx0=18, s_ramp=S, top_boost=0)
    draw_broad_loop_handle(img, hx0=11, s_ramp=S, top_boost=0)
    draw_broad_loop_handle(img, hx0=4, s_ramp=S, top_boost=1)

    # 3. Three flared iron cowbells resting on their sides in a snug row
    draw_cowbell_body(img, bx0=4, bx1=9, mx0=1, mx1=10, s_ramp=S, cavity_dark=KURO0)
    draw_cowbell_body(img, bx0=13, bx1=18, mx0=11, mx1=20, s_ramp=S, cavity_dark=KURO0)
    draw_cowbell_body(img, bx0=22, bx1=27, mx0=21, mx1=30, s_ramp=S, cavity_dark=KURO0)

    return img


def make_giant_wingnut():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    K = PALETTE["kuro"]
    ASP = PALETTE["asphalt"]
    INK0 = PALETTE["ink"][0]

    # 1. Ground contact shadow beneath hex base and overhanging giant wings
    hline(img, 4, 9, 13, ASP[0])
    hline(img, 8, 11, 14, ASP[0])
    hline(img, 22, 28, 13, ASP[0])
    hline(img, 20, 25, 14, ASP[0])
    hline(img, 10, 22, 15, ASP[0])
    hline(img, 12, 20, 15, INK0)

    # 2. Central hexagonal base & top collar (x=9..22, y=5..14)
    # Back outline and forged fillets bridging into left/right wings
    hline(img, 10, 21, 5, K[0])

    # Hex top deck (y=6..10)
    hline(img, 10, 15, 6, K[6])
    hline(img, 16, 21, 6, K[5])
    hline(img, 10, 11, 7, K[6])
    hline(img, 20, 21, 7, K[5])
    hline(img, 10, 11, 8, K[6])
    hline(img, 20, 21, 8, K[4])

    # Front-left, center, and front-right top hex chamfer ridges
    px(img, 10, 9, K[7])
    px(img, 11, 9, K[6])
    px(img, 12, 9, K[6])
    px(img, 19, 9, K[4])
    px(img, 20, 9, K[4])
    px(img, 21, 9, K[3])

    hline(img, 13, 15, 10, K[7])
    hline(img, 16, 18, 10, K[6])

    # Left angled vertical hex facet (x=10..12, y=10..13)
    px(img, 10, 10, K[5])
    px(img, 10, 11, K[5])
    px(img, 10, 12, K[4])
    px(img, 10, 13, K[0])

    px(img, 11, 10, K[5])
    px(img, 11, 11, K[4])
    px(img, 11, 12, K[4])
    px(img, 11, 13, K[0])

    px(img, 12, 10, K[6])
    px(img, 12, 11, K[5])
    px(img, 12, 12, K[5])
    px(img, 12, 13, K[4])
    px(img, 12, 14, K[0])

    # Center flat front vertical hex facet (x=13..18, y=11..14)
    for y in range(11, 14):
        for x in range(13, 19):
            px(img, x, y, K[4] if x <= 15 else K[3])
    # Weathered iron scale texture pits
    px(img, 16, 12, K[2])
    px(img, 14, 13, K[3])
    px(img, 18, 13, K[2])
    hline(img, 13, 18, 14, K[0])

    # Right angled vertical hex facet (x=19..21, y=10..13)
    px(img, 19, 10, K[4])
    px(img, 19, 11, K[1])
    px(img, 19, 12, K[1])
    px(img, 19, 13, K[1])
    px(img, 19, 14, K[0])

    px(img, 20, 10, K[2])
    px(img, 20, 11, K[2])
    px(img, 20, 12, K[1])
    px(img, 20, 13, K[0])

    px(img, 21, 10, K[2])
    px(img, 21, 11, K[1])
    px(img, 21, 12, K[1])
    px(img, 21, 13, K[0])

    # 3. Dark central threaded bore (x=12..19, y=6..9)
    hline(img, 13, 16, 6, K[0])
    hline(img, 17, 18, 6, K[1])

    hline(img, 12, 14, 7, K[0])
    px(img, 15, 7, K[2])
    px(img, 16, 7, K[4])
    px(img, 17, 7, K[4])
    px(img, 18, 7, K[2])
    px(img, 19, 7, K[1])

    hline(img, 12, 13, 8, K[0])
    hline(img, 14, 15, 8, K[1])
    px(img, 16, 8, K[3])
    px(img, 17, 8, K[4])
    px(img, 18, 8, K[4])
    px(img, 19, 8, K[2])

    px(img, 13, 9, K[2])
    px(img, 14, 9, K[5])
    px(img, 15, 9, K[6])
    px(img, 16, 9, K[7])
    px(img, 17, 9, K[7])
    px(img, 18, 9, K[5])

    # 4. Broad upturned Left Wing (x=1..10, y=1..12)
    # Thick 3/4 top plane (y=1..4)
    hline(img, 3, 7, 1, K[0])

    px(img, 2, 2, K[0])
    px(img, 3, 2, K[6])
    hline(img, 4, 5, 2, K[7])
    hline(img, 6, 7, 2, K[6])
    px(img, 8, 2, K[0])

    px(img, 1, 3, K[0])
    hline(img, 2, 7, 3, K[6])
    px(img, 8, 3, K[5])
    px(img, 9, 3, K[0])

    px(img, 1, 4, K[0])
    px(img, 2, 4, K[6])
    hline(img, 3, 7, 4, K[7])  # Front-top bevel ridge of left wing
    px(img, 8, 4, K[5])
    px(img, 9, 4, K[4])
    px(img, 10, 4, K[0])

    # Sculpted front face & forged recessed web of Left Wing (y=5..12)
    px(img, 1, 5, K[0])
    px(img, 2, 5, K[6])
    hline(img, 3, 7, 5, K[5])
    px(img, 8, 5, K[4])
    px(img, 9, 5, K[3])

    px(img, 1, 6, K[0])
    px(img, 2, 6, K[6])
    px(img, 3, 6, K[5])
    hline(img, 4, 7, 6, K[3])
    px(img, 8, 6, K[4])
    px(img, 9, 6, K[3])

    px(img, 1, 7, K[0])
    px(img, 2, 7, K[5])
    px(img, 3, 7, K[3])
    hline(img, 4, 7, 7, K[4])
    px(img, 8, 7, K[5])
    px(img, 9, 7, K[3])

    px(img, 1, 8, K[0])
    px(img, 2, 8, K[5])
    hline(img, 3, 5, 8, K[4])
    hline(img, 6, 7, 8, K[3])
    px(img, 8, 8, K[4])
    px(img, 9, 8, K[3])

    px(img, 2, 9, K[0])
    px(img, 3, 9, K[4])
    hline(img, 4, 8, 9, K[3])
    px(img, 9, 9, K[2])

    px(img, 3, 10, K[0])
    hline(img, 4, 5, 10, K[3])
    hline(img, 6, 9, 10, K[2])

    hline(img, 4, 5, 11, K[0])
    hline(img, 6, 8, 11, K[1])
    px(img, 9, 11, K[2])

    hline(img, 6, 9, 12, K[0])

    # 5. Broad upturned Right Wing (x=21..30, y=1..12)
    # Thick 3/4 top plane & inner scoop catching top-left light (y=1..4)
    hline(img, 24, 28, 1, K[0])

    px(img, 23, 2, K[0])
    hline(img, 24, 25, 2, K[6])
    hline(img, 26, 28, 2, K[5])
    px(img, 29, 2, K[0])

    px(img, 22, 3, K[0])
    px(img, 23, 3, K[6])
    hline(img, 24, 28, 3, K[5])
    px(img, 29, 3, K[4])
    px(img, 30, 3, K[0])

    px(img, 21, 4, K[0])
    hline(img, 22, 23, 4, K[6])
    hline(img, 24, 26, 4, K[6])  # Front-top bevel ridge of right wing
    hline(img, 27, 28, 4, K[5])
    px(img, 29, 4, K[3])
    px(img, 30, 4, K[0])

    # Shaded front face, inner lit flange, & recessed web of Right Wing (y=5..12)
    px(img, 22, 5, K[6])
    px(img, 23, 5, K[5])
    hline(img, 24, 26, 5, K[4])
    hline(img, 27, 28, 5, K[3])
    px(img, 29, 5, K[2])
    px(img, 30, 5, K[0])

    px(img, 22, 6, K[3])
    px(img, 23, 6, K[5])
    hline(img, 24, 27, 6, K[2])
    px(img, 28, 6, K[3])
    px(img, 29, 6, K[2])
    px(img, 30, 6, K[0])

    px(img, 22, 7, K[2])
    px(img, 23, 7, K[5])
    hline(img, 24, 26, 7, K[3])
    hline(img, 27, 28, 7, K[2])
    px(img, 29, 7, K[1])
    px(img, 30, 7, K[0])

    px(img, 22, 8, K[2])
    px(img, 23, 8, K[4])
    hline(img, 24, 27, 8, K[2])
    hline(img, 28, 29, 8, K[1])
    px(img, 30, 8, K[0])

    px(img, 22, 9, K[1])
    px(img, 23, 9, K[3])
    hline(img, 24, 27, 9, K[2])
    px(img, 28, 9, K[1])
    px(img, 29, 9, K[0])

    px(img, 22, 10, K[1])
    hline(img, 23, 25, 10, K[2])
    hline(img, 26, 27, 10, K[1])
    px(img, 28, 10, K[0])

    hline(img, 22, 25, 11, K[1])
    hline(img, 26, 27, 11, K[0])

    hline(img, 22, 25, 12, K[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(
                f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-brass-platter-rack", (48, 32), make_brass_platter_rack()),
        ("fa-linked-cowbells", (32, 16), make_linked_cowbells()),
        ("fa-giant-wingnut", (32, 16), make_giant_wingnut()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()