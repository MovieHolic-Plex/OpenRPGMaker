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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def draw_shadow_ellipse(img, cx, cy, rx, ry, inner_col, outer_col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.55:
                img.putpixel((x, y), inner_col)
            elif d2 <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    img.putpixel((x, y), outer_col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_paddle_table():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    w = RAMPS["wood"]
    c = RAMPS["cedar"]
    sh = RAMPS["asphalt"]
    dw = RAMPS["darkwood"]

    # Soft contact shadows beneath the two squat trestles
    draw_shadow_ellipse(img, 13.0, 28.8, 8.8, 1.8, sh[0], sh[1])
    draw_shadow_ellipse(img, 33.0, 28.8, 8.8, 1.8, sh[0], sh[1])

    def draw_squat_trestle(x0, is_right):
        # Rear bearer bar (handles project directly over this bar at y=5..8)
        draw.rectangle([x0 - 1, 6, x0 + 17, 8], fill=w[0])
        hline(img, x0, x0 + 16, 7, w[3] if is_right else w[4])
        px(img, x0, 7, w[5] if not is_right else w[4])
        px(img, x0 + 16, 7, w[2])

        # Side stringer rails connecting rear bearer to front trestle
        for sx in (x0 + 2, x0 + 14):
            vline(img, sx, 8, 20, w[0])
            vline(img, sx + 1, 8, 20, w[2])

        # Receding rear legs for 3/4 depth
        for rlx in (x0 + 4, x0 + 10):
            draw.rectangle([rlx, 21, rlx + 2, 27], fill=w[0])
            vline(img, rlx + 1, 21, 26, w[1])

        # Lower horizontal stretcher brace
        draw.rectangle([x0 + 2, 24, x0 + 14, 26], fill=w[0])
        hline(img, x0 + 3, x0 + 13, 25, w[3] if is_right else w[4])
        hline(img, x0 + 9, x0 + 13, 25, w[2] if is_right else w[3])

        # Front horizontal bearer beam under scalloped blade overhang
        draw.rectangle([x0 - 1, 19, x0 + 17, 22], fill=w[0])
        hline(img, x0, x0 + 16, 20, w[3])
        hline(img, x0, x0 + 16, 21, w[2])
        px(img, x0, 20, w[4])
        px(img, x0 + 16, 21, w[1])

        # Squat splayed front-left leg
        for y in range(22, 25):
            px(img, x0 + 2, y, w[0])
            px(img, x0 + 3, y, w[4] if is_right else w[5])
            px(img, x0 + 4, y, w[2] if is_right else w[3])
            px(img, x0 + 5, y, w[0])
        for y in range(25, 29):
            px(img, x0 + 1, y, w[0])
            px(img, x0 + 2, y, w[4] if is_right else w[5])
            px(img, x0 + 3, y, w[2] if is_right else w[3])
            px(img, x0 + 4, y, w[0])
        hline(img, x0 + 1, x0 + 4, 29, w[0])

        # Squat splayed front-right leg
        for y in range(22, 25):
            px(img, x0 + 11, y, w[0])
            px(img, x0 + 12, y, w[3] if is_right else w[4])
            px(img, x0 + 13, y, w[1] if is_right else w[2])
            px(img, x0 + 14, y, w[0])
        for y in range(25, 29):
            px(img, x0 + 12, y, w[0])
            px(img, x0 + 13, y, w[3] if is_right else w[4])
            px(img, x0 + 14, y, w[1] if is_right else w[2])
            px(img, x0 + 15, y, w[0])
        hline(img, x0 + 12, x0 + 15, 29, w[0])

    draw_squat_trestle(5, False)
    draw_squat_trestle(25, True)

    # Outer trestle cross-beam tips peeking out on far left & right with lashing
    draw.rectangle([1, 14, 3, 17], fill=w[0])
    px(img, 2, 15, w[5])
    px(img, 2, 16, w[3])
    draw.rectangle([43, 14, 45, 17], fill=w[0])
    px(img, 44, 15, w[3])
    px(img, 44, 16, w[2])

    # Four broad ash paddle blades side-by-side (bx = interior start, width = 9px)
    blade_starts = [4, 14, 24, 34]
    for idx, bx in enumerate(blade_starts):
        cx = bx + 4  # Exact center spine of this 9px paddle blade
        shade_bias = 1 if idx == 3 else 0

        # T-grip handle projecting out back (y = 1..3)
        hline(img, cx - 2, cx + 2, 1, c[0])
        px(img, cx - 3, 2, c[0])
        px(img, cx - 2, 2, c[6])
        px(img, cx - 1, 2, c[6] if idx < 2 else c[5])
        px(img, cx, 2, c[5])
        px(img, cx + 1, 2, c[4])
        px(img, cx + 2, 2, c[3])
        px(img, cx + 3, 2, c[0])

        px(img, cx - 3, 3, c[0])
        px(img, cx - 2, 3, c[2])
        px(img, cx - 1, 3, c[5])
        px(img, cx, 3, c[5])
        px(img, cx + 1, 3, c[3])
        px(img, cx + 2, 3, c[1])
        px(img, cx + 3, 3, c[0])

        # Paddle shaft projecting directly over rear trestle bearer (y = 4..6)
        for y in range(4, 7):
            px(img, cx - 2, y, c[0])
            px(img, cx - 1, y, c[6] if idx < 3 else c[5])
            px(img, cx, y, c[5])
            px(img, cx + 1, y, c[3])
            px(img, cx + 2, y, c[0])
        # Cast shadow from shaft onto rear trestle bearer
        px(img, cx + 3, 7, w[1])

        # Throat flaring into broad ash blade shoulder (y = 7..8)
        px(img, cx - 3, 7, c[0])
        px(img, cx - 2, 7, c[5])
        px(img, cx - 1, 7, c[6])
        px(img, cx, 7, c[6])
        px(img, cx + 1, 7, c[4])
        px(img, cx + 2, 7, c[3])
        px(img, cx + 3, 7, c[0])

        px(img, bx, 8, c[0])
        px(img, bx + 1, 8, c[6] if idx < 2 else c[5])
        px(img, bx + 2, 8, c[5])
        px(img, bx + 3, 8, c[5])
        px(img, bx + 4, 8, c[6])
        px(img, bx + 5, 8, c[5])
        px(img, bx + 6, 8, c[4])
        px(img, bx + 7, 8, c[3])
        px(img, bx + 8, 8, c[0])

        # Broad flat ash blade top plane (y = 9..16)
        for y in range(9, 17):
            px(img, bx - 1, y, c[0])
            px(img, bx + 9, y, c[0])
            for ix in range(9):
                if ix == 0:
                    col = c[6 - shade_bias] if y < 14 else c[5 - shade_bias]
                elif ix in (1, 2, 3):
                    col = c[5 - shade_bias]
                elif ix == 4:
                    # Subtle central paddle spine highlight
                    col = c[6] if (y < 14 and idx < 3) else c[5]
                elif ix in (5, 6, 7):
                    col = c[4] if idx < 3 else c[3]
                else:
                    col = c[3]
                # Deterministic subtle ash grain flecks
                if ix not in (0, 4, 8) and rng.random() < 0.14:
                    col = c[4] if col == c[5] else c[5] if col == c[4] else col
                px(img, bx + ix, y, col)

        # Leather tie lashings holding outer paddle throats to rear bearer
        if idx in (0, 3):
            hline(img, cx - 1, cx + 1, 6, dw[2])
            px(img, cx - 1, 6, dw[4])

        # Scalloped front tip with 2px 3D vertical thickness (y = 17..21)
        # Outer columns ix = 0, 8 end top at y=16 -> front face y=17..18, outline y=19
        px(img, bx, 17, c[3])
        px(img, bx, 18, c[2])
        px(img, bx, 19, c[0])
        px(img, bx + 8, 17, c[2])
        px(img, bx + 8, 18, c[1])
        px(img, bx + 8, 19, c[0])
        px(img, bx - 1, 17, c[0])
        px(img, bx - 1, 18, c[0])
        px(img, bx + 9, 17, c[0])
        px(img, bx + 9, 18, c[0])

        # Columns ix = 1, 7 end top at y=17 -> front face y=18..19, outline y=20
        px(img, bx + 1, 17, c[5])
        px(img, bx + 1, 18, c[3])
        px(img, bx + 1, 19, c[2])
        px(img, bx + 1, 20, c[0])

        px(img, bx + 7, 17, c[4])
        px(img, bx + 7, 18, c[2])
        px(img, bx + 7, 19, c[1])
        px(img, bx + 7, 20, c[0])

        # Center scallop lobe ix = 2..6: top y=17..18, front thickness y=19..20, outline y=21
        for ix in range(2, 7):
            top_c = c[5] if ix <= 4 else c[4]
            lip_c = c[6] if (ix <= 3 and idx < 3) else c[5] if ix <= 4 else c[4]
            f1_c = c[4] if ix <= 3 else c[3] if ix == 4 else c[2]
            f2_c = c[3] if ix <= 3 else c[2] if ix == 4 else c[1]
            px(img, bx + ix, 17, top_c)
            px(img, bx + ix, 18, lip_c)
            px(img, bx + ix, 19, f1_c)
            px(img, bx + ix, 20, f2_c)
            px(img, bx + ix, 21, c[0])

    return img


def draw_pail_sled():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(202)

    g = RAMPS["green"]
    w = RAMPS["wood"]
    s = RAMPS["steel"]
    a = RAMPS["concrete"]
    wh = RAMPS["white"]
    sh = RAMPS["asphalt"]

    # Contact shadows under both sled runners and center sled deck
    draw_shadow_ellipse(img, 6.0, 28.8, 3.5, 1.5, sh[0], sh[1])
    draw_shadow_ellipse(img, 25.0, 28.8, 3.5, 1.5, sh[0], sh[1])
    draw_shadow_ellipse(img, 15.5, 28.0, 8.5, 1.6, sh[0], sh[1])

    # Rear runner side rails & base shoes (receding behind deck in 3/4 view)
    # Left rear runner (x = 4..7, y = 12..28)
    draw.rectangle([4, 12, 7, 20], fill=g[0])
    vline(img, 5, 13, 19, g[4])
    vline(img, 6, 13, 19, g[3])
    draw.rectangle([4, 24, 7, 28], fill=g[0])
    vline(img, 5, 25, 27, g[3])
    vline(img, 6, 25, 27, g[2])
    # Strut connecting rear rail to shoe
    vline(img, 5, 20, 24, g[2])
    vline(img, 6, 20, 24, g[0])

    # Right rear runner (x = 24..27, y = 12..28)
    draw.rectangle([24, 12, 27, 20], fill=g[0])
    vline(img, 25, 13, 19, g[3])
    vline(img, 26, 13, 19, g[2])
    draw.rectangle([24, 24, 27, 28], fill=g[0])
    vline(img, 25, 25, 27, g[2])
    vline(img, 26, 25, 27, g[1])
    vline(img, 25, 20, 24, g[0])
    vline(img, 26, 20, 24, g[1])

    # Wooden sled deck slats spanning between the two green runners
    for sy in (17, 20, 24):
        draw.rectangle([6, sy, 25, sy + 2], fill=w[0])
        hline(img, 7, 24, sy + 1, w[4] if sy == 24 else w[3])
        hline(img, 18, 24, sy + 1, w[3] if sy == 24 else w[2])
    hline(img, 7, 15, 25, w[5])

    # Flared tin pail body (wider at top y=7..11, narrower at base y=21..25)
    for y in range(8, 25):
        if y <= 11:
            x0, x1 = 7, 24
        elif y <= 16:
            x0, x1 = 8, 23
        elif y <= 20:
            x0, x1 = 9, 22
        elif y <= 23:
            x0, x1 = 10, 21
        else:
            x0, x1 = 11, 20

        px(img, x0, y, s[0])
        px(img, x1, y, s[0])
        span = x1 - x0 - 1
        for i in range(1, x1 - x0):
            t = (i - 0.5) / max(1, span)
            if t < 0.14:
                col = s[4]
            elif t < 0.34:
                col = s[6]
            elif t < 0.52:
                col = s[5]
            elif t < 0.72:
                col = s[4]
            elif t < 0.88:
                col = s[3]
            else:
                col = s[2]
            px(img, x0 + i, y, col)

    # Curved pail base resting on sled slats with contact shadow
    hline(img, 12, 19, 25, s[0])
    px(img, 11, 24, s[0])
    px(img, 20, 24, s[0])
    for x in range(12, 20):
        px(img, x, 24, s[3] if x < 16 else s[2])
    hline(img, 11, 20, 26, w[1])

    # Rolled tin stiffening bead partway up the flared wall
    for x in range(9, 23):
        by = 13 if x in (9, 22) else 14
        px(img, x, by - 1, s[6] if x < 15 else s[5] if x < 19 else s[3])
        px(img, x, by, s[2] if x < 18 else s[1])

    # Side bail ears riveted below the rim
    draw.rectangle([5, 7, 7, 9], fill=s[0])
    px(img, 6, 8, s[5])
    draw.rectangle([24, 7, 26, 9], fill=s[0])
    px(img, 25, 8, s[3])

    # Top 3/4 oval rim & mounded pale wood ash (x = 7..24, y = 3..10)
    cx, cy = 15.5, 6.7
    rx, ry = 8.7, 3.7
    for y in range(2, 12):
        for x in range(6, 26):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.hypot(dx, dy)
            if d <= 1.04:
                if d >= 0.87:
                    px(img, x, y, s[0])
                elif d >= 0.72:
                    # Rolled metallic tin rim
                    rim_c = s[6] if (y >= 9 and x < 17) or (x < 12 and y < 7) else s[5] if x < 19 else s[3]
                    px(img, x, y, rim_c)
                else:
                    # Mounded pale wood ash interior shaded from top-left
                    mound_light = -0.55 * dx - 0.65 * dy
                    if mound_light > 0.22:
                        ash_c = wh[5]
                    elif mound_light > 0.02:
                        ash_c = a[6]
                    elif mound_light > -0.20:
                        ash_c = a[5]
                    else:
                        ash_c = a[4]
                    if rng.random() < 0.09:
                        ash_c = a[3]
                    px(img, x, y, ash_c)

    # Deliberate fine ash/char flecks so the pale ash texture reads unmistakably
    for fx, fy, fc in [(12, 6, a[2]), (17, 5, a[3]), (15, 7, a[2]), (19, 7, a[3]), (13, 8, a[4])]:
        px(img, fx, fy, fc)

    # Front rim highlight lip separating ash from front tin wall
    for x in range(10, 22):
        px(img, x, 10, s[6] if x < 16 else s[5] if x < 19 else s[4])
        px(img, x, 11, s[0] if x in (8, 23) else s[3] if x < 17 else s[2])

    # Broad handle folded across the front of the pail (sweeping down from side ears)
    # Left & right bail arms curving down-inward
    left_arm = [(7, 9), (7, 10), (7, 11), (8, 12), (8, 13), (9, 14), (10, 15)]
    right_arm = [(24, 9), (24, 10), (24, 11), (23, 12), (23, 13), (22, 14), (21, 15)]
    for ax, ay in left_arm:
        px(img, ax - 1, ay, s[0])
        px(img, ax, ay, s[6])
        px(img, ax + 1, ay, s[0])
    for ax, ay in right_arm:
        px(img, ax - 1, ay, s[0])
        px(img, ax, ay, s[4])
        px(img, ax + 1, ay, s[0])

    # Broad flat handle band folded across front center (x = 10..21, y = 15..18)
    hline(img, 10, 21, 15, s[0])
    for x in range(10, 22):
        px(img, x, 16, s[6] if x < 17 else s[5])
        px(img, x, 17, s[5] if x < 15 else s[4] if x < 19 else s[3])
    hline(img, 10, 21, 18, s[0])
    px(img, 9, 16, s[0])
    px(img, 9, 17, s[0])
    px(img, 22, 16, s[0])
    px(img, 22, 17, s[0])
    # Cast shadow of broad folded handle onto tin pail belly
    for x in range(10, 22):
        px(img, x, 19, s[2] if x < 16 else s[1])

    # Two upturned green sled runners curving up into scrolled tips in the foreground
    # Left upturned green runner (x = 1..7, y = 15..29)
    hline(img, 4, 7, 29, g[0])
    px(img, 3, 28, g[0]); px(img, 4, 28, g[4]); px(img, 5, 28, g[3]); px(img, 6, 28, g[2]); px(img, 7, 28, g[0])
    px(img, 3, 27, g[0]); px(img, 4, 27, g[5]); px(img, 5, 27, g[3]); px(img, 6, 27, g[0])
    for y in range(22, 27):
        px(img, 3, y, g[0])
        px(img, 4, y, g[5] if y < 25 else g[4])
        px(img, 5, y, g[3])
        px(img, 6, y, g[0])
    for y in range(18, 22):
        px(img, 3, y, g[0])
        px(img, 4, y, g[5])
        px(img, 5, y, g[4] if y < 20 else g[3])
        px(img, 6, y, g[0])
    # Curled upturned scroll crown on left (y = 15..18, curling outward to x = 1..2)
    hline(img, 2, 4, 15, g[0])
    px(img, 1, 16, g[0]); px(img, 2, 16, g[5]); px(img, 3, 16, g[5]); px(img, 4, 16, g[4]); px(img, 5, 16, g[0])
    px(img, 1, 17, g[0]); px(img, 2, 17, g[4]); px(img, 3, 17, g[0]); px(img, 4, 17, g[5]); px(img, 5, 17, g[3]); px(img, 6, 17, g[0])
    px(img, 1, 18, g[0]); px(img, 2, 18, g[0])

    # Right upturned green runner (x = 24..30, y = 15..29)
    hline(img, 24, 27, 29, g[0])
    px(img, 24, 28, g[0]); px(img, 25, 28, g[3]); px(img, 26, 28, g[2]); px(img, 27, 28, g[1]); px(img, 28, 28, g[0])
    px(img, 25, 27, g[0]); px(img, 26, 27, g[3]); px(img, 27, 27, g[2]); px(img, 28, 27, g[0])
    for y in range(22, 27):
        px(img, 25, y, g[0])
        px(img, 26, y, g[4] if y < 24 else g[3])
        px(img, 27, y, g[2])
        px(img, 28, y, g[0])
    for y in range(18, 22):
        px(img, 25, y, g[0])
        px(img, 26, y, g[4])
        px(img, 27, y, g[3] if y < 20 else g[2])
        px(img, 28, y, g[0])
    # Curled upturned scroll crown on right (y = 15..18, curling outward to x = 29..30)
    hline(img, 27, 29, 15, g[0])
    px(img, 26, 16, g[0]); px(img, 27, 16, g[4]); px(img, 28, 16, g[4]); px(img, 29, 16, g[3]); px(img, 30, 16, g[0])
    px(img, 25, 17, g[0]); px(img, 26, 17, g[4]); px(img, 27, 17, g[2]); px(img, 28, 17, g[0]); px(img, 29, 17, g[3]); px(img, 30, 17, g[0])
    px(img, 29, 18, g[0]); px(img, 30, 18, g[0])

    return img


def draw_blanket_yoke():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(303)

    r = RAMPS["aka"]
    br = RAMPS["brick"]
    c = RAMPS["cedar"]
    dw = RAMPS["darkwood"]
    yl = RAMPS["yellow"]
    sh = RAMPS["asphalt"]

    # Contact shadows under the two fat upright blanket rolls
    draw_shadow_ellipse(img, 12.5, 29.0, 9.0, 1.8, sh[0], sh[1])
    draw_shadow_ellipse(img, 34.5, 29.0, 9.0, 1.8, sh[0], sh[1])

    # Exact 10x18 top-oval mask & continuous 1-pixel spiral seam template
    # '#' = outline, 'S' = continuous spiral crease, 'W' = rust-red wool, '.' = outside
    spiral_rows = [
        ".....########.....",
        "...##WWWWWWWW##...",
        "..#WWWSSSSWWWWWW#..",
        ".#WWSSWWWWWSWWWW#.",
        "#WWSWWWSSWWSWWWWW#",
        "#WWSWWSWWWWSWWWWW#",
        ".#WWSWWSSSSWWWWWW#.",
        "..#WWSSWWWWWSWW#..",
        "...#WWWSSSSSWW#...",
        ".....#WWWWWW#.....",
    ]
    # Normalize each row to exact width 18
    norm_spiral = [
        ".....########.....",
        "...##WWWWWWWW##...",
        "..#WWWSSSSWWWW#...",
        ".#WWSSWWWWWSWWWW#.",
        "#WWSWWWSSWWSWWWWW#",
        "#WWSWWSWWWWSWWWWW#",
        ".#WWSWWSSSSWWWWW#.",
        "..#WWSSWWWWWSWW#..",
        "...##WWSSSSSWW##..",
        ".....########.....",
    ]

    def draw_fat_blanket_roll(bx, mirror_spiral, shade_shift):
        flap_dx = 4 if mirror_spiral else 13

        # Plump vertical wool cylinder front face (y = 14..29), cinched by strap at y=22..23
        for y in range(14, 30):
            if y <= 21:
                dx0, dx1 = 0, 17
            elif y <= 23:
                # 1px soft wool waist cinch under the leather strap
                dx0, dx1 = 1, 16
            elif y <= 26:
                dx0, dx1 = 0, 17
            elif y == 27:
                dx0, dx1 = 1, 16
            elif y == 28:
                dx0, dx1 = 3, 14
            else:
                hline(img, bx + 5, bx + 12, 29, r[0])
                continue

            px(img, bx + dx0, y, r[0])
            px(img, bx + dx1, y, r[0])
            if y == 27:
                px(img, bx + 2, y, r[0])
                px(img, bx + 15, y, r[0])
            if y == 28:
                px(img, bx + 4, y, r[0])
                px(img, bx + 13, y, r[0])

            for dx in range(dx0 + 1, dx1):
                if (y == 27 and dx in (2, 15)) or (y == 28 and dx in (4, 13)):
                    continue
                t = dx / 17.0
                if t < 0.14:
                    idx = 4
                elif t < 0.35:
                    idx = 6 if y < 21 else 5
                elif t < 0.58:
                    idx = 5 if y < 26 else 4
                elif t < 0.78:
                    idx = 4 if y < 27 else 3
                else:
                    idx = 3 if y < 26 else 2

                idx = max(1, idx - shade_shift)
                if y == 28:
                    idx = max(1, idx - 1)
                if rng.random() < 0.12 and 2 <= idx <= 5:
                    idx += -1 if rng.random() < 0.5 else 1

                col = r[idx]

                # Subtle crimson-rust woven camp blanket stripe near lower hem (y = 25..26)
                stripe_y = 25 if dx in (2, 3, 14, 15) else 26 if 4 <= dx <= 13 else -1
                if y == stripe_y:
                    col = br[4] if t < 0.45 else br[3] if t < 0.75 else br[2]

                px(img, bx + dx, y, col)

        # Vertical outer blanket flap seam & overlapping wool hem highlight
        for y in range(16, 28):
            if y in (22, 23):
                continue
            px(img, bx + flap_dx, y, r[1])
            hem_x = bx + flap_dx - 1 if not mirror_spiral else bx + flap_dx + 1
            px(img, hem_x, y, r[6] if not mirror_spiral else r[5])

        # Soft wool pinch creases above and below the leather cinch belt
        for cdx in (5, 9, 12):
            px(img, bx + cdx, 21, r[2])
            px(img, bx + cdx, 24, r[2])
            px(img, bx + cdx, 20, r[3])

        # Horizontal dark leather cinch belt around roll belly (y = 22..23)
        px(img, bx + 1, 22, dw[0])
        px(img, bx + 16, 22, dw[0])
        px(img, bx + 1, 23, dw[0])
        px(img, bx + 16, 23, dw[0])
        for dx in range(2, 16):
            px(img, bx + dx, 22, dw[5] if dx < 8 else dw[4] if dx < 13 else dw[3])
            px(img, bx + dx, 23, dw[3] if dx < 8 else dw[2] if dx < 13 else dw[1])
            px(img, bx + dx, 24, r[1] if dx > 10 else r[2])

        # Small brass cinch buckle on front of strap
        bk_x = bx + 8
        px(img, bk_x, 22, yl[4])
        px(img, bk_x + 1, 22, yl[3])
        px(img, bk_x, 23, yl[3])
        px(img, bk_x + 1, 23, yl[1])

        # Top 3/4 oval spiral end plane (y = 8..17, 18x10 px)
        for dy in range(10):
            row = norm_spiral[dy]
            if mirror_spiral:
                row = row[::-1]
            y = 8 + dy
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                x = bx + dx
                if ch == "#":
                    # Front lip of top oval blends warmly as wool bevel over the cylinder
                    if dy == 9:
                        lip_c = r[6] if dx < 9 else r[5] if dx < 12 else r[4]
                        px(img, x, y, lip_c)
                    elif dy == 8 and 4 <= dx <= 13:
                        px(img, x, y, r[5] if dx < 10 else r[4])
                    else:
                        px(img, x, y, r[0])
                elif ch == "S":
                    # Continuous coiled spiral seam
                    seam_c = r[1] if (dx + dy) % 4 != 0 else r[2]
                    px(img, x, y, seam_c)
                else:
                    # Puffed wool coils shaded from top-left
                    light = (8.5 - dx) * 0.08 + (4.5 - dy) * 0.11
                    if light > 0.35:
                        w_idx = 6
                    elif light > 0.0:
                        w_idx = 5
                    elif light > -0.35:
                        w_idx = 4
                    else:
                        w_idx = 3
                    w_idx = max(2, w_idx - shade_shift)
                    px(img, x, y, r[w_idx])

    draw_fat_blanket_roll(4, False, 0)
    draw_fat_blanket_roll(26, True, 0)

    # Bowed ash carrying yoke arching across both roll tops (x = 2..45, y = 2..10)
    for x in range(2, 46):
        dist = abs(x - 23.5)
        if dist <= 2.0:
            # Sculpted central neck hollow & high bowed arch
            yt, yb = 2, 6
        elif dist <= 4.0:
            # Broad carved shoulder pads flanking the neck cutout
            yt, yb = 2, 7
        elif dist <= 6.0:
            yt, yb = 3, 8
        elif dist <= 8.5:
            yt, yb = 5, 9
        elif dist <= 19.5:
            # Yoke arms resting flat across the upper crowns of both blanket rolls
            yt, yb = 6, 10
        else:
            # Tapered rounded ash tips projecting past outer edges of rolls
            yt, yb = 7, 9

        if x in (2, 45):
            vline(img, x, yt, yb, c[0])
            continue

        px(img, x, yt, c[0])
        px(img, x, yb, c[0])
        for y in range(yt + 1, yb):
            rel = (y - yt) / max(1, (yb - yt))
            is_right_half = x > 28
            if rel <= 0.42:
                col = c[5] if is_right_half else c[6]
            elif rel <= 0.72:
                col = c[4] if is_right_half else c[5]
            else:
                col = c[2] if is_right_half else c[3]
            px(img, x, y, col)

        # 1px contact shadow cast by yoke arms onto the blanket roll tops (leaving spirals clear!)
        if 6 <= x <= 19 or 28 <= x <= 41:
            if img.getpixel((x, yb + 1))[3] == 255:
                px(img, x, yb + 1, r[1])

    # Carved neck collar bevel highlight in center of yoke
    hline(img, 21, 26, 3, c[6])
    hline(img, 22, 25, 5, c[3])

    # Dark leather harness straps binding the ash yoke onto both blanket rolls
    # Outer left strap (x = 6..7): wraps over yoke arm and runs down front-left into belly belt
    for y in range(6, 23):
        sx = 7 if y <= 10 else 6
        if y == 6:
            px(img, sx, y, dw[0])
            px(img, sx + 1, y, dw[0])
        elif y <= 10:
            px(img, sx - 1, y, dw[0])
            px(img, sx, y, dw[5])
            px(img, sx + 1, y, dw[3])
            px(img, sx + 2, y, dw[0])
        else:
            px(img, sx, y, dw[4] if y < 16 else dw[5])
            px(img, sx + 1, y, dw[2] if y < 16 else dw[3])

    # Inner left yoke lashing loop (x = 16..17): secures inner yoke shoulder
    hline(img, 16, 17, 5, dw[0])
    for y in range(6, 11):
        px(img, 15, y, dw[0])
        px(img, 16, y, dw[5])
        px(img, 17, y, dw[3])
        px(img, 18, y, dw[0])
    px(img, 16, 11, dw[2])
    px(img, 17, 11, dw[1])

    # Inner right yoke lashing loop (x = 30..31): secures right yoke shoulder
    hline(img, 30, 31, 5, dw[0])
    for y in range(6, 11):
        px(img, 29, y, dw[0])
        px(img, 30, y, dw[4])
        px(img, 31, y, dw[2])
        px(img, 32, y, dw[0])
    px(img, 30, 11, dw[2])
    px(img, 31, 11, dw[1])

    # Outer right strap (x = 40..41): wraps over yoke arm and runs down front-right into belly belt
    for y in range(6, 23):
        sx = 39 if y <= 10 else 40
        if y == 6:
            px(img, sx, y, dw[0])
            px(img, sx + 1, y, dw[0])
        elif y <= 10:
            px(img, sx - 1, y, dw[0])
            px(img, sx, y, dw[4])
            px(img, sx + 1, y, dw[2])
            px(img, sx + 2, y, dw[0])
        else:
            px(img, sx, y, dw[3] if y < 16 else dw[4])
            px(img, sx + 1, y, dw[1] if y < 16 else dw[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-paddle-table", (48, 32), draw_paddle_table),
        ("fa-camp-pail-sled", (32, 32), draw_pail_sled),
        ("fa-camp-blanket-yoke", (48, 32), draw_blanket_yoke),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()