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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and color is not None:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def dist_point_to_seg(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    len_sq = dx * dx + dy * dy
    if len_sq == 0:
        return math.hypot(px - x0, py - y0), 0.0, 0.0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / len_sq))
    proj_x = x0 + t * dx
    proj_y = y0 + t * dy
    d = math.hypot(px - proj_x, py - proj_y)
    length = math.sqrt(len_sq)
    nx = -dy / length
    ny = dx / length
    if ny > 0:
        nx, ny = -nx, -ny
    signed = (px - proj_x) * nx + (py - proj_y) * ny
    return d, signed, t


def is_mask_boundary(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_bolt(img, x0, y0, y_bot):
    """Draw one 8px-wide upright bolt of wisteria-violet silk with pale rolled end facing upward."""
    ink = RAMP["ink"]
    navy = RAMP["navy"]
    white = RAMP["white"]

    # Vertical cylinder body (y0+4 .. y_bot)
    body_cols = [
        ink[0],
        navy[4],
        navy[5],
        navy[4],
        navy[3],
        ink[2],
        ink[1],
        ink[0],
    ]
    for y in range(y0 + 4, y_bot + 1):
        x_start = 0
        x_end = 7
        if y == y_bot:
            x_start, x_end = 1, 6
        for dx in range(x_start, x_end + 1):
            if y == y_bot or (y == y_bot - 1 and dx in (0, 7)):
                col = ink[0]
            elif dx in (x_start, x_end):
                col = ink[0]
            else:
                col = body_cols[dx]
                # Top-left vertical silk luster highlight
                if dx == 2 and (y0 + 6 <= y <= y0 + 16 or (y % 7 == 0 and y < y_bot - 3)):
                    col = white[2]
                # Subtle vertical silk wrap overlap seam
                elif dx == 5 and (y - y0) % 5 == 0:
                    col = navy[3]
            put_px(img, x0 + dx, y, col)

    # Pale rolled end facing upward (8x6 3/4 oval with spiral layers)
    O = ink[0]
    V1 = ink[2]
    V3 = navy[4]
    V4 = navy[5]
    P1 = white[1]
    P2 = white[3]
    P3 = white[5]
    P4 = white[6]
    C0 = ink[2]

    top_rows = [
        [None, None, O, O, O, O, None, None],
        [None, O, P3, P4, P4, P2, O, None],
        [O, P4, P1, P1, P3, P2, P2, O],
        [O, P3, P4, C0, P1, P3, P1, O],
        [None, O, P2, P3, P2, P1, O, None],
        [None, None, O, V4, V3, V1, None, None],
    ]
    for dy, row in enumerate(top_rows):
        for dx, col in enumerate(row):
            if col is not None:
                put_px(img, x0 + dx, y0 + dy, col)


def build_wisteria_shuttle_rack():
    """fa-wisteria-shuttle-rack: exactly 32x48 px."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ash = RAMP["cream"]
    ink = RAMP["ink"]
    navy = RAMP["navy"]
    white = RAMP["white"]
    shd = RAMP["asphalt"]

    # 1. Soft opaque ground contact shadow under rack sled feet & base
    hline(img, 3, 28, 43, shd[1])
    hline(img, 2, 10, 44, shd[1])
    hline(img, 21, 29, 44, shd[1])
    hline(img, 3, 9, 45, shd[1])
    hline(img, 22, 28, 45, shd[1])
    fill_rect(img, 3, 43, 8, 44, shd[0])
    fill_rect(img, 23, 43, 28, 44, shd[0])
    hline(img, 9, 22, 42, shd[1])
    hline(img, 11, 20, 43, shd[0])

    # 2. Rear structural bars & rear fork prongs of the forked ash rack
    # Upper rear cradle cross-bar
    hline(img, 4, 27, 13, ash[0])
    hline(img, 4, 27, 14, ash[3])
    hline(img, 4, 27, 15, ash[1])
    hline(img, 4, 27, 16, ash[0])

    # Lower rear cradle bar
    hline(img, 4, 27, 34, ash[0])
    hline(img, 4, 27, 35, ash[2])
    hline(img, 4, 27, 36, ash[0])

    # Left rear Y-fork tine (x=2..4, y=9..19)
    put_px(img, 3, 8, ash[0])
    for y in range(9, 19):
        put_px(img, 2, y, ash[0])
        put_px(img, 3, y, ash[5] if y <= 12 else ash[4])
        put_px(img, 4, y, ash[0] if y <= 14 else ash[2])

    # Right rear Y-fork tine (x=27..29, y=9..19)
    put_px(img, 28, 8, ash[0])
    for y in range(9, 19):
        put_px(img, 27, y, ash[0] if y <= 14 else ash[2])
        put_px(img, 28, y, ash[4] if y <= 11 else ash[2])
        put_px(img, 29, y, ash[0])

    # 3. Three thick bolts of violet silk standing in the rack
    # Center bolt slightly higher/nested back so all three pale rolled ends read distinctly
    draw_bolt(img, 12, 3, 36)
    draw_bolt(img, 5, 5, 37)
    draw_bolt(img, 19, 5, 37)

    # 4. Lower front ash cradle rail & shuttle ledge (x=5..26, y=36..39)
    hline(img, 5, 26, 36, ash[0])
    hline(img, 5, 16, 37, ash[5])
    hline(img, 17, 26, 37, ash[4])
    hline(img, 5, 16, 38, ash[3])
    hline(img, 17, 26, 38, ash[2])
    hline(img, 5, 26, 39, ash[0])

    # Small carved wooden shuttle resting on the left side of the lower shuttle ledge (x=5..9, y=35..37)
    hline(img, 6, 9, 35, ash[0])
    put_px(img, 5, 36, ash[0])
    put_px(img, 6, 36, ash[5])
    put_px(img, 7, 36, navy[4])
    put_px(img, 8, 36, navy[5])
    put_px(img, 9, 36, ash[4])
    put_px(img, 10, 36, ash[0])

    # 5. Main side upright ash posts, 3/4 sled feet, and front Y-fork tines
    # Left main post (x=3..5, y=18..41) + sled foot (x=2..8, y=40..44)
    for y in range(18, 41):
        put_px(img, 2, y, ash[0])
        put_px(img, 3, y, ash[5] if y < 28 else ash[4])
        put_px(img, 4, y, ash[3] if y < 32 else ash[2])
        put_px(img, 5, y, ash[0])

    # Left front Y-fork tine branching forward to support front rail (x=4..7, y=14..21)
    hline(img, 5, 6, 13, ash[0])
    for y in range(14, 21):
        put_px(img, 4, y, ash[4] if y >= 17 else ash[0])
        put_px(img, 5, y, ash[5])
        put_px(img, 6, y, ash[3])
        put_px(img, 7, y, ash[0])

    # Left 3/4 sled foot (projects back-to-front from x=2..8, y=40..44)
    hline(img, 2, 6, 40, ash[0])
    hline(img, 2, 7, 41, ash[5])
    put_px(img, 2, 41, ash[0])
    put_px(img, 8, 41, ash[0])
    hline(img, 3, 7, 42, ash[4])
    put_px(img, 2, 42, ash[0])
    put_px(img, 8, 42, ash[0])
    hline(img, 3, 7, 43, ash[2])
    put_px(img, 2, 43, ash[0])
    put_px(img, 8, 43, ash[0])
    hline(img, 3, 7, 44, ash[0])

    # Right main post (x=26..28, y=18..41) + sled foot (x=23..29, y=40..44)
    for y in range(18, 41):
        put_px(img, 26, y, ash[0])
        put_px(img, 27, y, ash[3] if y < 26 else ash[2])
        put_px(img, 28, y, ash[1])
        put_px(img, 29, y, ash[0])

    # Right front Y-fork tine branching forward (x=24..27, y=14..21)
    hline(img, 25, 26, 13, ash[0])
    for y in range(14, 21):
        put_px(img, 24, y, ash[0])
        put_px(img, 25, y, ash[4])
        put_px(img, 26, y, ash[2])
        put_px(img, 27, y, ash[2] if y >= 17 else ash[0])

    # Right 3/4 sled foot
    hline(img, 25, 29, 40, ash[0])
    hline(img, 24, 28, 41, ash[4])
    put_px(img, 23, 41, ash[0])
    put_px(img, 29, 41, ash[0])
    hline(img, 24, 28, 42, ash[3])
    put_px(img, 23, 42, ash[0])
    put_px(img, 29, 42, ash[0])
    hline(img, 24, 28, 43, ash[1])
    put_px(img, 23, 43, ash[0])
    put_px(img, 29, 43, ash[0])
    hline(img, 24, 28, 44, ash[0])

    # 6. Front horizontal ash rail spanning across the front fork tines (x=5..26, y=18..21)
    hline(img, 6, 25, 18, ash[0])
    for x in range(5, 27):
        put_px(img, x, 19, ash[5] if x < 18 else ash[4])
        put_px(img, x, 20, ash[3] if x < 18 else ash[2])
    hline(img, 6, 25, 21, ash[0])
    # Contact shadow cast by front rail onto the standing silk bolts right below y=21
    for x in (6, 7, 8, 9, 22, 23, 24, 25):
        put_px(img, x, 22, ink[1])

    # 7. One broad length of violet silk draped over the front rail (x=10..21, y=15..41)
    # Feed coming forward from the middle bolt onto the top of the front rail
    hline(img, 11, 20, 15, ink[0])
    for y in (16, 17):
        put_px(img, 10, y, ink[0])
        put_px(img, 21, y, ink[0])
        for x in range(11, 21):
            col = navy[4] if x in (12, 13, 16, 17) else navy[3]
            if x in (14, 18):
                col = ink[2]
            put_px(img, x, y, col)

    # Top-lit arch of the silk curving over the front rail (y=18..19)
    for y in (18, 19):
        put_px(img, 10, y, ink[0])
        put_px(img, 21, y, ink[0])
        for x in range(11, 21):
            if x in (12, 16):
                col = white[2] if y == 18 else navy[5]
            elif x in (11, 13, 15, 17, 19):
                col = navy[5] if y == 18 else navy[4]
            else:
                col = navy[3]
            put_px(img, x, y, col)

    # Shadow cast by draped silk onto the ash front rail to its right
    put_px(img, 22, 19, ash[2])
    put_px(img, 22, 20, ash[1])

    # Broad vertical pleated drape hanging down in front of the rail (y=20..41)
    fold_profile = [
        ink[0],    # x=10 left outline
        navy[4],   # x=11 left crest slope
        navy[5],   # x=12 fold 1 highlight crest
        navy[3],   # x=13 fold 1 shadow slope
        ink[2],    # x=14 valley 1
        navy[4],   # x=15 fold 2 slope
        navy[5],   # x=16 fold 2 highlight crest
        navy[3],   # x=17 fold 2 shadow slope
        ink[1],    # x=18 deep valley 2
        navy[4],   # x=19 fold 3 right ridge
        ink[2],    # x=20 right edge turn
        ink[0],    # x=21 right outline
    ]
    # Wavy bottom hem heights per x in 10..21
    hem_y = [39, 40, 41, 41, 39, 40, 41, 40, 39, 40, 40, 39]

    for idx, x in enumerate(range(10, 22)):
        hy = hem_y[idx]
        for y in range(20, hy + 1):
            if y == hy or idx in (0, 11):
                col = ink[0]
            elif y == hy - 2:
                # Pale woven selvedge border band near hem
                col = white[2] if idx in (2, 6, 9) else (navy[5] if idx in (1, 3, 5, 7) else navy[3])
            else:
                col = fold_profile[idx]
                if idx == 2 and 20 <= y <= 27:
                    col = white[2]
                elif idx == 6 and 20 <= y <= 24:
                    col = white[2]
            put_px(img, x, y, col)

    # Cast shadow of hanging silk onto the lower wooden cradle rail
    put_px(img, 22, 37, ash[2])
    put_px(img, 22, 38, ash[1])

    return img


def draw_ribbon_arm(img, x_top, x_bot, y_top, y_bot, width, ramp, is_front=False):
    """Draw a wide curved ballet-satin ribbon strap forming one diagonal of the X backrest."""
    w, h = img.size
    mask = set()
    row_spans = {}
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1.0, float(y_bot - y_top))
        # Subtle graceful S/arch curve typical of taut satin ribbon
        curve = -0.6 * math.sin(t * math.pi) if x_top < x_bot else 0.6 * math.sin(t * math.pi)
        xc = x_top + (x_bot - x_top) * t + curve
        x0 = int(round(xc - width * 0.5))
        x1 = x0 + width - 1
        row_spans[y] = (x0, x1)
        for x in range(x0, x1 + 1):
            if 0 <= x < w and 0 <= y < h:
                mask.add((x, y))

    # Top rolled loop tip & tiny fluttering outer satin tail
    going_right = x_top > x_bot
    if not going_right:
        # Top-left rolled ribbon loop + outer tail
        for rx in range(x_top - 2, x_top + 3):
            if 0 <= rx < w:
                mask.add((rx, y_top))
                mask.add((rx, y_top + 1))
        for tx, ty in ((x_top - 3, y_top + 2), (x_top - 2, y_top + 2), (x_top - 3, y_top + 3)):
            if 0 <= tx < w and 0 <= ty < h:
                mask.add((tx, ty))
    else:
        # Top-right rolled ribbon loop + outer tail
        for rx in range(x_top - 2, x_top + 3):
            if 0 <= rx < w:
                mask.add((rx, y_top))
                mask.add((rx, y_top + 1))
        for tx, ty in ((x_top + 2, y_top + 2), (x_top + 3, y_top + 2), (x_top + 3, y_top + 3)):
            if 0 <= tx < w and 0 <= ty < h:
                mask.add((tx, ty))

    for (x, y) in sorted(mask):
        if is_mask_boundary(mask, x, y, w, h):
            # Keep bottom anchor integrated into birch collar
            if y == y_bot:
                put_px(img, x, y, ramp[2])
            else:
                put_px(img, x, y, ramp[0])
        else:
            x0, x1 = row_spans.get(y, (x - 2, x + 2))
            rel = (x - x0) / max(1.0, float(x1 - x0))
            if y <= y_top + 2 or rel < 0.35:
                col = ramp[5]
            elif rel < 0.7:
                col = ramp[4]
            else:
                col = ramp[3] if y < (y_top + y_bot) // 2 else ramp[2]
            put_px(img, x, y, col)

    if is_front:
        # Cast subtle shadow onto underlying crossed ribbon right below-right of the crossover
        for y in range(6, 11):
            if y in row_spans:
                _, x1 = row_spans[y]
                sx, sy = x1 + 1, y + 1
                if 0 <= sx < w and 0 <= sy < h:
                    cur = img.getpixel((sx, sy))
                    if cur[3] == 255 and cur != ramp[0]:
                        put_px(img, sx, sy, ramp[1])


def build_birch_ballet_slipper_chair():
    """fa-birch-ballet-slipper-chair: exactly 32x32 px."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    birch = RAMP["cream"]
    rose = RAMP["pink"]
    ribbon = RAMP["kinari"]
    shd = RAMP["asphalt"]

    # 1. Soft opaque ground contact shadow under the four short birch chair legs
    hline(img, 4, 27, 28, shd[1])
    hline(img, 5, 26, 29, shd[1])
    hline(img, 6, 10, 30, shd[1])
    hline(img, 16, 21, 30, shd[1])
    fill_rect(img, 6, 28, 9, 29, shd[0])
    fill_rect(img, 17, 28, 20, 29, shd[0])
    fill_rect(img, 24, 27, 27, 28, shd[0])
    hline(img, 10, 16, 28, shd[0])

    # 2. Rear birch chair legs peeking in 3/4 depth
    for y in range(22, 27):
        put_px(img, 3, y, birch[0])
        put_px(img, 4, y, birch[2] if y < 26 else birch[0])
        put_px(img, 5, y, birch[0])

        put_px(img, 15, y, birch[0])
        put_px(img, 16, y, birch[1] if y < 26 else birch[0])
        put_px(img, 17, y, birch[0])

    # 3. Two wide crossed ribbons forming the chair back (x=3..22, y=2..13)
    # Back ribbon: bottom-right (17, 13) -> top-left (6, 2)
    draw_ribbon_arm(img, x_top=6, x_bot=17, y_top=2, y_bot=13, width=5, ramp=ribbon, is_front=False)
    # Front ribbon crossing over: bottom-left (7, 13) -> top-right (18, 2)
    draw_ribbon_arm(img, x_top=18, x_bot=7, y_top=2, y_bot=13, width=5, ramp=ribbon, is_front=True)

    # 4. Pale birch chair body curving into the blunt toe of a ballet slipper (x=2..29, y=11..25)
    body_mask = set()
    top_deck_bounds = {}

    for x in range(2, 30):
        if x < 5:
            # Rounded heel cup on the left
            u = (5.0 - x) / 3.2
            y_back = int(round(11.5 + 2.2 * (u * u)))
            y_front_rim = int(round(19.8 - 1.6 * (u * u)))
            y_bot = int(round(24.5 - 2.2 * (u * u)))
        elif x <= 20:
            # Wide main chair basin enclosing the slipper opening
            v = (x - 12.5) / 8.5
            y_back = int(round(11.2 + 0.8 * (v * v)))
            y_front_rim = int(round(20.2 - 0.5 * (v * v)))
            y_bot = int(round(25.2 - 0.4 * (v * v)))
        else:
            # Graceful curve & taper rightward into the arched vamp and blunt squared toe box
            t = (x - 20.0) / 9.0
            y_back = int(round(12.0 + 3.1 * (t ** 1.15)))
            y_front_rim = int(round(19.7 - 1.5 * (t ** 1.1)))
            y_bot = int(round(24.8 - 2.0 * (t ** 1.05)))

        # Flat vertical blunt toe box at x=29 (classic squared pointe platform, 7px tall)
        if x == 29:
            y_back = 16
            y_front_rim = 18
            y_bot = 22

        top_deck_bounds[x] = (y_back, y_front_rim, y_bot)
        for y in range(y_back, y_bot + 1):
            body_mask.add((x, y))

    # Paint pale birch shell with 3/4 top plane (collar + arched vamp), front belly, birch grain & blunt toe box
    for (x, y) in sorted(body_mask):
        y_back, y_front_rim, y_bot = top_deck_bounds[x]
        if is_mask_boundary(body_mask, x, y, w, h):
            put_px(img, x, y, birch[0])
            continue

        if x >= 27:
            # Blunt flat toe-box platform of the ballet slipper (facing right-front)
            if x == 27 and y_back + 1 <= y <= y_bot - 1:
                # Raised stitched crown ridge around the flat blunt platform
                col = birch[5] if y <= 18 else birch[4]
            else:
                col = birch[3] if y <= 18 else birch[2]
            put_px(img, x, y, col)
        elif y <= y_front_rim:
            # Top plane: birch collar rim (x<=20) and arched pointe-shoe vamp top deck (x=20..26)
            rel_y = (y - y_back) / max(1.0, float(y_front_rim - y_back))
            if rel_y < 0.35:
                col = birch[6] if x < 23 else birch[5]
            elif rel_y < 0.72:
                col = birch[5] if x < 24 else birch[4]
            else:
                col = birch[4]
            # Subtle radiating pointe-shoe vamp pleats converging toward the blunt toe box
            if 21 <= x <= 26 and ((y == 16 and x in (22, 24, 26)) or (y == 18 and x in (23, 25))):
                col = birch[3]
            put_px(img, x, y, col)
        else:
            # Curved front vertical side wall of the birch slipper
            depth_t = (y - y_front_rim) / max(1.0, float(y_bot - y_front_rim))
            if x <= 7:
                # Top-left lit rounded heel cheek
                col = birch[5] if depth_t < 0.45 else (birch[4] if depth_t < 0.78 else birch[2])
            elif x <= 20:
                col = birch[4] if depth_t < 0.32 else (birch[3] if depth_t < 0.68 else birch[2])
            else:
                col = birch[3] if depth_t < 0.4 else birch[2]

            # Slipper sole welt shadow line right above bottom outline
            if y == y_bot - 1 and x >= 7:
                col = birch[1]
            # Vertical carved heel-seam accent at x=4
            elif x == 4 and y_front_rim <= y <= y_bot - 2:
                col = birch[3]
            put_px(img, x, y, col)

    # Distinctive pale birch bark grain lenticels across the front wall
    for gx, gy, gcol in (
        (9, 22, birch[5]), (10, 22, birch[5]),
        (14, 21, birch[2]), (15, 21, birch[2]),
        (12, 23, birch[2]), (13, 23, birch[2]),
        (22, 21, birch[4]), (23, 21, birch[4]),
    ):
        put_px(img, gx, gy, gcol)

    # 5. Plush rose seat cushion inside the slipper opening (x=5..19, y=12..19)
    seat_mask = set()
    for y in range(12, 20):
        for x in range(5, 20):
            dx = (x - 12.2) / 7.1
            dy = (y - 15.6) / 3.4
            # Slight squared ballet-throat shape at right end (x=18..19)
            if dx * dx + dy * dy <= 1.0 or (17 <= x <= 19 and 14 <= y <= 17 and abs(dy) < 0.72):
                seat_mask.add((x, y))

    for (x, y) in sorted(seat_mask):
        if is_mask_boundary(seat_mask, x, y, w, h):
            put_px(img, x, y, rose[0])
        else:
            # Puffed convex rose velvet cushion lit from top-left
            lx = (x - 10.0) / 7.0
            ly = (y - 14.3) / 3.2
            d_light = lx * lx + ly * ly
            if d_light < 0.25:
                col = rose[4]
            elif d_light < 0.85:
                col = rose[3]
            elif x < 16 and y < 18:
                col = rose[2]
            else:
                col = rose[1]
            put_px(img, x, y, col)

    # Subtle upholstered tuft dimples on the rose seat
    put_px(img, 10, 16, rose[1])
    put_px(img, 9, 15, rose[4])
    put_px(img, 15, 16, rose[1])
    put_px(img, 14, 15, rose[3])

    # Tiny ballet-slipper drawstring bow right at the U-throat edge (x=20..21, y=15..17)
    put_px(img, 20, 15, ribbon[5])
    put_px(img, 20, 16, ribbon[0])
    put_px(img, 21, 16, ribbon[4])
    put_px(img, 20, 17, ribbon[5])

    # 6. Front pale birch chair legs supporting the slipper base
    # Front-left leg (x=6..8, y=24..29)
    for y in range(24, 30):
        if y == 29:
            hline(img, 6, 8, y, birch[0])
        else:
            put_px(img, 6, y, birch[0])
            put_px(img, 7, y, birch[5] if y < 27 else birch[4])
            put_px(img, 8, y, birch[0])

    # Front-center/right seat leg (x=18..20, y=24..29)
    for y in range(24, 30):
        if y == 29:
            hline(img, 18, 20, y, birch[0])
        else:
            put_px(img, 18, y, birch[0])
            put_px(img, 19, y, birch[4] if y < 27 else birch[3])
            put_px(img, 20, y, birch[0])

    # Short toe-support leg under the curved vamp (x=24..26, y=23..28)
    for y in range(23, 29):
        if y == 28:
            hline(img, 24, 26, y, birch[0])
        else:
            put_px(img, 24, y, birch[0])
            put_px(img, 25, y, birch[3] if y < 26 else birch[2])
            put_px(img, 26, y, birch[0])

    return img


def draw_wood_support_beam(img, x0, y0, x1, y1, foot_x0, foot_x1, ramp, over=False):
    """Draw one thick pale-wood diagonal trestle beam with 3D side thickness and flat foot pad."""
    w, h = img.size
    mask = set()
    meta = {}

    for y in range(13, 30):
        for x in range(8, 40):
            d, signed, t = dist_point_to_seg(x, y, x0, y0, x1, y1)
            if d <= 2.15:
                mask.add((x, y))
                meta[(x, y)] = (signed, t)

    # Horizontal 3/4 trestle sled foot pad at the bottom end
    for fy in range(27, 30):
        for fx in range(foot_x0, foot_x1 + 1):
            mask.add((fx, fy))
            if (fx, fy) not in meta:
                meta[(fx, fy)] = (-0.5 if fy == 27 else 0.8, 1.0)

    for (x, y) in sorted(mask):
        if is_mask_boundary(mask, x, y, w, h):
            put_px(img, x, y, ramp[0])
        else:
            signed, t = meta[(x, y)]
            # Under-table shadow near top of beam (y <= 15)
            if y <= 15:
                col = ramp[2] if signed < 0 else ramp[1]
            elif signed < -0.45:
                col = ramp[5]
            elif signed < 0.45:
                col = ramp[4] if x < 26 else ramp[3]
            else:
                col = ramp[2] if x < 24 else ramp[1]
            put_px(img, x, y, col)

    if over:
        # Central wooden lap-joint dowel peg at crossover (23..24, 21..22)
        put_px(img, 23, 21, ramp[5])
        put_px(img, 24, 21, ramp[3])
        put_px(img, 23, 22, ramp[3])
        put_px(img, 24, 22, ramp[1])


def in_lily_notch(x, y):
    """Return True if (x, y) lies inside the deep upper-right lily-pad V-notch."""
    vx, vy = 26.5, 7.6
    if x <= vx:
        return False
    # Upper ray from (26.5, 7.6) through (39.5, 2.6)
    y_upper = vy + (x - vx) * ((2.6 - vy) / (39.5 - vx))
    # Lower ray from (26.5, 7.6) through (44.5, 8.9)
    y_lower = vy + (x - vx) * ((8.9 - vy) / (44.5 - vx))
    return (y > y_upper) and (y < y_lower)


def build_lily_pad_card_table():
    """fa-lily-pad-card-table: exactly 48x32 px."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    green = RAMP["foliage"]
    wood = RAMP["cream"]
    shd = RAMP["asphalt"]

    # 1. Soft opaque ground contact shadow under crossed wood supports
    hline(img, 8, 17, 29, shd[1])
    hline(img, 9, 16, 30, shd[1])
    hline(img, 30, 39, 29, shd[1])
    hline(img, 31, 38, 30, shd[1])
    hline(img, 17, 30, 29, shd[1])
    fill_rect(img, 9, 28, 15, 29, shd[0])
    fill_rect(img, 32, 28, 38, 29, shd[0])
    hline(img, 20, 27, 28, shd[1])
    hline(img, 22, 25, 29, shd[0])

    # 2. Two crossed pale wood supports (x=9..38, y=13..29)
    # Support 2 (top-right -> bottom-left), drawn first
    draw_wood_support_beam(img, 36.5, 13.5, 11.5, 28.0, foot_x0=9, foot_x1=15, ramp=wood, over=False)
    # Support 1 (top-left -> bottom-right), crossing cleanly over Support 2 at (23.5, 21)
    draw_wood_support_beam(img, 10.5, 13.5, 35.5, 28.0, foot_x0=32, foot_x1=38, ramp=wood, over=True)

    # 3. Round green gaming tabletop with deep lily-pad notch (x=3..44, y=2..14)
    cx, cy = 23.5, 7.6
    rx, ry = 20.5, 5.8
    hinge_y = 12
    flap_x0, flap_x1 = 14, 33

    top_mask = set()
    for y in range(1, 15):
        for x in range(2, 46):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                # Truncate front segment along straight drop-leaf hinge chord y=12
                if flap_x0 <= x <= flap_x1 and y > hinge_y:
                    continue
                # Cut out deep radial lily-pad V-notch
                if in_lily_notch(x, y):
                    continue
                top_mask.add((x, y))

    # 3D vertical slab thickness (2px) visible along the front curves AND inside the upper wall of the lily-pad notch
    rim_wall = {}
    for (x, y) in list(top_mask):
        # Front outer curves flanking the folded leaf flap
        if (x < flap_x0 or x > flap_x1) and (x, y + 1) not in top_mask and not in_lily_notch(x, y + 1):
            if y >= 7:
                rim_wall[(x, y + 1)] = green[2] if x < 24 else green[1]
                rim_wall[(x, y + 2)] = green[0]
        # Inside upper wall of the deep lily-pad V-notch (3/4 depth edge)
        if x >= 26 and (x, y + 1) not in top_mask and in_lily_notch(x, y + 1):
            rim_wall[(x, y + 1)] = green[1]
            if in_lily_notch(x, y + 2) or (x, y + 2) not in top_mask:
                rim_wall[(x, y + 2)] = green[0]

    for (wx, wy), wcol in sorted(rim_wall.items()):
        if (wx, wy) not in top_mask:
            put_px(img, wx, wy, wcol)

    # Precompute radiating lily-pad veins from hub (25.0, 7.6) just beside the notch vertex
    vein_pixels = set()
    hub_x, hub_y = 25.0, 7.6
    vein_targets = [(6.0, 7.2), (11.0, 4.0), (21.5, 2.8), (10.5, 10.8), (18.5, 11.5), (29.5, 11.5)]
    for tx, ty in vein_targets:
        steps = 22
        for s in range(2, steps):
            t = s / float(steps)
            vx = int(round(hub_x + (tx - hub_x) * t))
            vy = int(round(hub_y + (ty - hub_y) * t))
            vein_pixels.add((vx, vy))

    # Render tabletop surface with dark-green outline, molded bevel, inlaid gaming ring & lily-pad veins
    for (x, y) in sorted(top_mask):
        if is_mask_boundary(top_mask, x, y, w, h):
            # Top-left outer silhouette & V-notch outline in foliage[0]
            put_px(img, x, y, green[0])
            continue

        dx = (x - cx) / rx
        dy = (y - cy) / ry
        r_norm = math.sqrt(dx * dx + dy * dy)
        light = (-dx * 0.65 - dy * 0.75)

        # Molded outer lip highlight vs recessed gaming-table baize ring
        if r_norm > 0.84:
            col = green[6] if light > 0.28 else (green[5] if light > -0.15 else green[3])
        elif 0.75 <= r_norm <= 0.84 and x < 34:
            # Subtle inlaid gaming-table border groove
            col = green[3] if light > 0.0 else green[2]
        else:
            if light > 0.35:
                col = green[5]
            elif light > -0.25:
                col = green[4]
            else:
                col = green[3]

            if (x, y) in vein_pixels and not is_mask_boundary(top_mask, x + 1, y, w, h):
                col = green[6] if col == green[5] else green[5]

        put_px(img, x, y, col)

    # 4. One leaf flap folded down vertically at the front (x=14..33, y=12..18)
    # Crisp straight horizontal hinge crease along y=12
    hline(img, flap_x0, flap_x1, hinge_y, green[0])

    flap_mask = set()
    flap_cx = 0.5 * (flap_x0 + flap_x1)
    flap_rx = 0.5 * (flap_x1 - flap_x0) + 0.4
    flap_drop = 6.2
    for x in range(flap_x0, flap_x1 + 1):
        u = (x - flap_cx) / flap_rx
        max_dy = int(round(flap_drop * math.sqrt(max(0.0, 1.0 - u * u))))
        for y in range(hinge_y + 1, hinge_y + max_dy + 1):
            flap_mask.add((x, y))

    for (x, y) in sorted(flap_mask):
        if (
            (x - 1, y) not in flap_mask
            or (x + 1, y) not in flap_mask
            or (x, y + 1) not in flap_mask
        ):
            put_px(img, x, y, green[0])
        else:
            # Vertical downward-folded plane receives less zenith light than horizontal tabletop
            if (x - 2, y) not in flap_mask or (x, y + 2) not in flap_mask and x < 24:
                col = green[3]
            elif x < 23:
                col = green[3] if y <= 14 else green[2]
            else:
                col = green[2] if y <= 14 else green[1]

            # Continuation of lily-pad veins down the folded front leaf flap
            if x in (19, 24, 28) and hinge_y + 1 <= y <= hinge_y + 4:
                col = green[4] if x < 25 else green[3]
            put_px(img, x, y, col)

    # Two neat pale-wood drop-leaf hinge plates straddling the front fold crease (y=12..13)
    for hx in (17, 18, 29, 30):
        put_px(img, hx, 12, wood[5])
        put_px(img, hx, 13, wood[2])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGBS:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wisteria-shuttle-rack", (32, 48), build_wisteria_shuttle_rack()),
        ("fa-birch-ballet-slipper-chair", (32, 32), build_birch_ballet_slipper_chair()),
        ("fa-lily-pad-card-table", (48, 32), build_lily_pad_card_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()