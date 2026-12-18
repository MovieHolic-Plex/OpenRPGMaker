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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def is_border(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_clover_pedal_harp_case():
    """32x48 px: Triangular moss-green harp case standing open on a wide base,
    with a small golden harp in one half and three rounded clover lobes edging the lid."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    moss = PAL["moss"]
    yellow = PAL["yellow"]
    maple = PAL["maple"]
    coolwhite = PAL["coolwhite"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Opaque contact shadow beneath wide base
    for y in range(42, 47):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.8
            dy = (y - 44.0) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                px(img, x, y, asphalt[0] if d < 0.68 else pavement[0])

    # 2. Wide 3/4 wooden base (top deck y=33..40, front plinth y=41..44)
    base_mask = set()
    for y in range(33, 45):
        if y <= 40:
            t = (y - 33) / 7.0
            xl = int(round(5 - 3 * t))
            xr = int(round(26 + 3 * t))
        elif y < 44:
            xl, xr = 2, 29
        else:
            xl, xr = 3, 28
        for x in range(xl, xr + 1):
            base_mask.add((x, y))

    for (x, y) in base_mask:
        if is_border(base_mask, x, y):
            px(img, x, y, wood[0])
        elif y < 40:
            # 3/4 top plane of wide base
            if x < 11:
                col = wood[5] if (y + x) % 5 == 0 else wood[4]
            elif x < 22:
                col = wood[4] if (y + x) % 6 != 0 else wood[3]
            else:
                col = wood[3]
            if y == 34:
                col = wood[5] if x < 16 else wood[4]
            px(img, x, y, col)
        elif y == 40:
            # Bevel edge between top plane and front plinth
            px(img, x, y, wood[6] if x < 14 else (wood[5] if x < 23 else wood[4]))
        else:
            # Front vertical plinth face
            if y == 41:
                col = wood[3] if x < 16 else wood[2]
            else:
                col = wood[2] if x < 14 else wood[1]
            px(img, x, y, col)

    # Brass corner mounts and center clasp on wide base front face
    for bx0, bx1 in ((3, 6), (25, 28)):
        for y in range(41, 44):
            for x in range(bx0, bx1 + 1):
                if x in (bx0, bx1) or y == 43:
                    px(img, x, y, yellow[1])
                elif y == 41 and x == bx0 + 1:
                    px(img, x, y, yellow[5])
                else:
                    px(img, x, y, yellow[3] if bx0 < 15 else yellow[2])
    draw.rectangle([14, 41, 17, 43], fill=yellow[2], outline=yellow[0])
    px(img, 15, 42, yellow[4])
    px(img, 16, 42, yellow[3])

    # Cast shadow on base top deck under the open case
    for y in range(35, 40):
        hline(img, 4, 27, y, wood[2] if y == 39 else wood[1])

    # 3. Left Half of Open Triangular Moss-Green Harp Case (x=3..15, y=3..38)
    left_mask = set()

    def left_top_y(x):
        if x >= 12:
            return 3 + (x - 13) * (x - 13) * 0.45
        return 3.4 + (12 - x) * 1.75

    for x in range(3, 16):
        yt = int(round(left_top_y(x)))
        yb = 38 if x >= 4 else 37
        for y in range(yt, yb + 1):
            left_mask.add((x, y))

    for (x, y) in left_mask:
        yt = int(round(left_top_y(x)))
        if is_border(left_mask, x, y):
            px(img, x, y, moss[0])
        elif y <= yt + 4:
            # Visible 3/4 top thickness plane of left triangular shell
            if y == yt + 1:
                px(img, x, y, moss[5] if x <= 12 else moss[4])
            elif y <= yt + 3:
                px(img, x, y, moss[4] if x <= 11 else moss[3])
            else:
                px(img, x, y, moss[2])
        elif x <= 4:
            # Left front vertical rim of case
            px(img, x, y, moss[4] if x == 4 and y < 29 else moss[3])
        elif x >= 14:
            # Central spine rim
            px(img, x, y, moss[2] if x == 14 else moss[1])
        elif y >= 36:
            # Bottom lip of case sitting on base
            px(img, x, y, moss[3] if y == 36 else moss[2])
        else:
            # Plush burgundy velvet lining inside left cavity
            if y <= yt + 6 or x == 5:
                px(img, x, y, maple[0])
            elif (x + y) % 4 == 0:
                px(img, x, y, maple[2])
            else:
                px(img, x, y, maple[1])

    # 4. Small Golden Harp nestled inside Left Half (x=5..13, y=9..36)
    # Harp strings first (vertical strings between harmonic neck and diagonal soundboard)
    for sx in range(7, 12):
        s_top = int(round(20 - (sx - 6) * 1.7))
        s_bot = int(round(25 + (sx - 6) * 1.8))
        for sy in range(s_top, s_bot + 1):
            px(img, sx, sy, coolwhite[4] if sx % 2 == 1 else coolwhite[2])

    # Angled golden soundboard (from knee x=6,y=24 down-right to base x=11,y=35)
    for sx in range(6, 12):
        sb_y = int(round(24 + (sx - 6) * 2.0))
        px(img, sx, sb_y - 1, yellow[4])
        px(img, sx, sb_y, yellow[3])
        px(img, sx, sb_y + 1, yellow[2])
        if sx >= 8:
            px(img, sx, sb_y + 2, yellow[1])

    # Tall golden pillar on the spine side (x=12..13, y=9..35)
    for py in range(10, 36):
        px(img, 12, py, yellow[4] if py < 24 else yellow[3])
        px(img, 13, py, yellow[1])
    # Pillar crown scroll
    px(img, 11, 9, yellow[5])
    px(img, 12, 9, yellow[5])
    px(img, 13, 9, yellow[3])
    px(img, 12, 10, yellow[5])

    # Sweeping S-curved harmonic neck (from x=11,y=10 down-left to knee x=6,y=21)
    neck_pts = [(11, 10), (10, 12), (9, 14), (8, 16), (7, 18), (6, 20), (6, 21), (6, 22), (6, 23)]
    for nx, ny in neck_pts:
        px(img, nx, ny, yellow[5] if ny < 17 else yellow[4])
        px(img, nx + 1, ny + 1, yellow[2])
    px(img, 5, 21, yellow[3])
    px(img, 5, 22, yellow[2])

    # Golden pedal box at bottom of harp (x=9..13, y=34..36)
    for hx in range(9, 14):
        px(img, hx, 35, yellow[3] if hx < 12 else yellow[2])
        px(img, hx, 36, yellow[1])
    # Tiny bright pedals
    px(img, 10, 36, yellow[5])
    px(img, 12, 36, yellow[4])

    # 5. Right Half: Open Hinged Lid edged with THREE ROUNDED CLOVER LOBES (x=16..30, y=3..38)
    lid_mask = set()
    # Core triangular lid frame
    for x in range(16, 27):
        yt = int(round(5.0 + max(0, x - 18) * 2.25))
        yb = 38 if x <= 25 else 37
        for y in range(yt, yb + 1):
            lid_mask.add((x, y))

    # Three distinct rounded clover lobes edging the lid's arched outer rim
    lobes = [
        (19.6, 6.8, 3.9, 3.8),   # Lobe 1: top crown clover lobe
        (24.4, 13.4, 3.9, 3.7),  # Lobe 2: middle clover lobe
        (26.6, 20.8, 3.6, 3.7),  # Lobe 3: lower clover lobe
    ]
    for cx, cy, rx, ry in lobes:
        for y in range(2, 28):
            for x in range(16, 31):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    lid_mask.add((x, y))

    # Carve slight crisp inward cusp notches between lobes so all 3 rounded lobes read unmistakably
    for notch_pt in ((23, 8), (24, 8), (24, 9), (27, 16), (28, 16), (28, 17), (28, 25), (29, 25)):
        lid_mask.discard(notch_pt)

    # Compute recessed velvet interior mask inside the open lid
    lid_inner = set()
    for (x, y) in lid_mask:
        if 18 <= x <= 24 and 11 <= y <= 35:
            # Keep a thick 3-5 px moss-green clover rim & 3/4 top plane around the interior
            rim_dist_ok = True
            for dx in range(-2, 3):
                for dy in range(-4, 3):
                    if (x + dx, y + dy) not in lid_mask:
                        rim_dist_ok = False
                        break
                if not rim_dist_ok:
                    break
            if rim_dist_ok:
                lid_inner.add((x, y))

    for (x, y) in lid_mask:
        if is_border(lid_mask, x, y):
            px(img, x, y, moss[0])
        elif (x, y) in lid_inner:
            # Recessed plush interior of open lid
            if (x, y - 1) not in lid_inner or (x - 1, y) not in lid_inner:
                px(img, x, y, maple[0])
            elif (x + y) % 4 == 0:
                px(img, x, y, maple[3] if x >= 21 else maple[2])
            else:
                px(img, x, y, maple[2] if x >= 21 else maple[1])
        else:
            # 3/4 top thickness plane & clover-lobed moss-green lid walls
            above_out = any((x, y - k) not in lid_mask for k in (1, 2, 3, 4))
            right_out = (x + 1, y) not in lid_mask or (x + 2, y) not in lid_mask
            if above_out and not ((x + 1, y) not in lid_mask and (x, y - 1) in lid_mask):
                if (x, y - 1) not in lid_mask or (x, y - 2) not in lid_mask:
                    px(img, x, y, moss[5] if x < 24 else moss[4])
                else:
                    px(img, x, y, moss[4] if x < 26 else moss[3])
            elif right_out:
                px(img, x, y, moss[1] if y > 22 else moss[2])
            elif y >= 36:
                px(img, x, y, moss[2])
            else:
                px(img, x, y, moss[3])

    # Highlight accents on each of the 3 rounded clover lobes (top-left illumination)
    for hx, hy in (
        (18, 4), (19, 4), (20, 4), (17, 5), (18, 5),
        (23, 11), (24, 11), (25, 11), (23, 12),
        (26, 18), (27, 18), (26, 19),
    ):
        if (hx, hy) in lid_mask and not is_border(lid_mask, hx, hy):
            px(img, hx, hy, moss[5])

    # Central brass hinges joining the two halves & lid latches
    for hy in (14, 28):
        for dy in range(3):
            px(img, 15, hy + dy, yellow[4] if dy == 0 else yellow[3])
            px(img, 16, hy + dy, yellow[2] if dy == 2 else yellow[3])
    # Matching golden clasp latches on lid outer edge and left edge
    for ly in (23, 32):
        px(img, 25, ly, yellow[4])
        px(img, 25, ly + 1, yellow[2])
        px(img, 4, ly, yellow[5])
        px(img, 4, ly + 1, yellow[3])

    return img


def draw_walnut_cuckoo_bellows():
    """32x32 px: Two ridged walnut halves sandwich cream leather bellows on a flat base,
    with the upper shell raised at the heel and a short brass nozzle pointing forward."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    flagstone = PAL["flagstone"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under flat base & forward-pointing nozzle
    for y in range(25, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 27.2) / 2.8
            d = dx * dx + dy * dy
            nozzle_sh = (15 <= x <= 20 and 27 <= y <= 30)
            if d <= 1.0 or nozzle_sh:
                px(img, x, y, asphalt[0] if (d < 0.65 or (16 <= x <= 19 and y <= 29)) else pavement[0])

    # 2. Flat 3/4 Base (flagstone slab: top plane y=16..24, front vertical edge y=25..27)
    base_mask = set()
    for y in range(16, 28):
        if y <= 24:
            t = (y - 16) / 8.0
            xl = int(round(5 - 2 * t))
            xr = int(round(26 + 2 * t))
        elif y < 27:
            xl, xr = 3, 28
        else:
            xl, xr = 4, 27
        for x in range(xl, xr + 1):
            base_mask.add((x, y))

    for (x, y) in base_mask:
        if is_border(base_mask, x, y):
            px(img, x, y, flagstone[0])
        elif y < 24:
            # 3/4 top plane of flat base
            if 7 <= x <= 24 and 19 <= y <= 23:
                col = flagstone[1] if x > 15 else flagstone[2]
            elif x < 12:
                col = flagstone[4]
            elif x < 21:
                col = flagstone[3]
            else:
                col = flagstone[2]
            px(img, x, y, col)
        elif y == 24:
            px(img, x, y, flagstone[5] if x < 14 else (flagstone[4] if x < 22 else flagstone[3]))
        else:
            px(img, x, y, flagstone[2] if x < 15 else flagstone[1])

    # 3. Lower Ridged Walnut Half resting on the flat base (x=6..24, y=18..24)
    lower_mask = set()
    for y in range(18, 25):
        for x in range(6, 25):
            # Paddle/teardrop tapering forward toward x=17, y=24
            t = max(0.0, (y - 18) / 6.0)
            cx = 14.8 + 1.8 * t
            rx = 9.0 * (1.0 - 0.52 * (t ** 1.6))
            if abs(x - cx) <= rx:
                lower_mask.add((x, y))

    for (x, y) in lower_mask:
        if is_border(lower_mask, x, y):
            px(img, x, y, wood[0])
        else:
            # Carved vertical ridges along the exposed lower walnut rim
            ridge_phase = (x + 1) % 3
            if ridge_phase == 0:
                col = wood[1] if x > 15 else wood[2]
            elif ridge_phase == 1:
                col = wood[5] if x < 15 else wood[4]
            else:
                col = wood[4] if x < 16 else wood[3]
            px(img, x, y, col)

    # 4. Cream Leather Bellows sandwiched between lower & raised upper walnut halves
    # Upper shell rises high at the heel (top-left/back, y~8) and slopes down to front hinge (y~19)
    leather_mask = set()
    for y in range(8, 22):
        # 3 accordion pleats bulging in a zig-zag profile
        fold_idx = (y - 8) % 4
        bulge = 1.0 if fold_idx in (1, 2) else 0.0
        t = max(0.0, min(1.0, (y - 8) / 13.0))
        cx = 14.5 + 1.8 * t
        base_rx = 7.8 * (1.0 - 0.35 * (t ** 1.5)) + bulge
        for x in range(5, 25):
            if abs(x - cx) <= base_rx:
                # Only occupy the wedge below upper shell and above lower rim
                y_bot_lim = 21 if abs(x - 16) <= 4 else 20
                if y <= y_bot_lim:
                    leather_mask.add((x, y))

    for (x, y) in leather_mask:
        if is_border(leather_mask, x, y):
            px(img, x, y, cream[0])
        else:
            fold_row = (y - 8) % 4
            is_left = x < 15
            if fold_row == 0:
                # Deep inward accordion crease valley
                col = cream[2] if is_left else cream[1]
            elif fold_row == 1:
                # Upward-facing lit pleat slope
                if x < 11:
                    col = cream[6]
                elif x < 17:
                    col = cream[5]
                else:
                    col = cream[4]
            elif fold_row == 2:
                # Outer pleat ridge crest
                col = cream[5] if is_left else cream[3]
            else:
                # Downward-facing shaded pleat underside
                col = cream[3] if is_left else cream[2]
            px(img, x, y, col)

    # 5. Upper Ridged Walnut Shell (raised high at the heel y=2..6, sloping forward to y=19)
    upper_mask = set()
    for y in range(2, 20):
        for x in range(5, 24):
            # Heel lug/handle at top-back (y=2..5, x=10..15)
            in_heel = (2 <= y <= 5 and 10 <= x <= 15 and not (y == 2 and x in (10, 15)))
            # Broad teardrop bellows shell sloping from raised heel (13, 5) to front nose (16.5, 19)
            in_body = False
            if y >= 4:
                s = (y - 4) / 15.0  # 0 at back shoulder, 1 at front nose
                cx = 13.6 + 2.9 * s
                if s < 0.38:
                    rx = 4.2 + (8.6 - 4.2) * math.sin((s / 0.38) * (math.pi / 2.0))
                else:
                    u = (s - 0.38) / 0.62
                    rx = 8.6 * (1.0 - 0.62 * (u ** 1.25))
                if abs(x - cx) <= rx:
                    in_body = True
            if in_heel or in_body:
                upper_mask.add((x, y))

    for (x, y) in upper_mask:
        if is_border(upper_mask, x, y):
            px(img, x, y, wood[0])
        else:
            # Front/bottom 2px thickness lip of the upper walnut shell
            below_edge = (x, y + 1) not in upper_mask or (x, y + 2) not in upper_mask
            if below_edge and y >= 11:
                px(img, x, y, wood[3] if x < 15 else wood[1])
                continue

            # Carved transverse curved ridges across the 3/4 top walnut plane
            # Project along axis from heel (13, 3) to front nose (16.5, 19)
            along = (y - 3) * 0.96 + (x - 14) * 0.18 + ((x - 14.5) ** 2) * 0.045
            ridge_mod = int(round(along)) % 3
            light_bias = (15.0 - x) * 0.09 + (11.0 - y) * 0.05

            if y <= 4:
                # Raised heel tab top highlight
                col = wood[6] if x <= 12 else wood[5]
            elif ridge_mod == 0:
                # Carved ridge groove
                col = wood[2] if light_bias > -0.1 else wood[1]
            elif ridge_mod == 1:
                # Sunlit top-left ridge crest
                if light_bias > 0.35:
                    col = wood[6]
                elif light_bias > -0.25:
                    col = wood[5]
                else:
                    col = wood[4]
            else:
                # Midtone walnut slope of ridge
                if light_bias > 0.3:
                    col = wood[5]
                elif light_bias > -0.3:
                    col = wood[4]
                else:
                    col = wood[3]
            px(img, x, y, col)

    # Brass rivets on front nose of upper walnut shell
    px(img, 15, 17, yellow[5])
    px(img, 18, 17, yellow[3])

    # 6. Short Brass Nozzle Pointing Forward (x=14..20, y=20..29)
    nozzle_mask = set()
    for y in range(20, 30):
        t = (y - 20) / 9.0
        cx = 16.6 + 0.8 * t
        if y <= 22:
            # Flanged brass collar ring
            rx = 3.1
        else:
            # Short tapered forward spout
            rx = 2.4 - 0.5 * ((y - 22) / 7.0)
        for x in range(13, 22):
            if abs(x - cx) <= rx:
                nozzle_mask.add((x, y))

    for (x, y) in nozzle_mask:
        if is_border(nozzle_mask, x, y):
            px(img, x, y, yellow[0])
        elif y == 28 and 17 <= x <= 18:
            # Dark forward-facing air bore opening at nozzle tip
            px(img, x, y, yellow[0])
        else:
            cx = 16.6 + 0.8 * ((y - 20) / 9.0)
            off = x - cx
            if y == 21:
                # Bright collar ring highlight
                col = yellow[5] if off <= 0 else yellow[3]
            elif off < -0.6:
                col = yellow[5]
            elif off <= 0.4:
                col = yellow[4]
            elif off <= 1.3:
                col = yellow[3]
            else:
                col = yellow[1]
            px(img, x, y, col)

    # Ensure crisp bore hole at tip facing viewer
    px(img, 17, 28, yellow[0])
    px(img, 18, 28, yellow[0])
    px(img, 16, 27, yellow[5])

    return img


def draw_petal_bolster(img, mask, white_ramp, top_y_cutoff=None, is_lowered=False):
    """Shades a plump 3D white daisy petal bolster with material-ramp outline and top-left light."""
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0
    rx = max(1.0, (max_x - min_x) / 2.0)
    ry = max(1.0, (max_y - min_y) / 2.0)

    for (x, y) in mask:
        if is_border(mask, x, y):
            px(img, x, y, white_ramp[0])
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry

        if top_y_cutoff is not None and y >= top_y_cutoff:
            # Thick front vertical face of front bolsters for 3/4 depth
            front_t = (y - top_y_cutoff) / max(1.0, (max_y - top_y_cutoff))
            shade_val = 0.42 - 0.22 * nx - 0.30 * front_t
        elif is_lowered:
            # Slightly flattened welcoming entrance sill with plump rounded front lip
            if y >= cy + 0.5:
                shade_val = 0.48 - 0.20 * nx - 0.25 * ny
            else:
                # Gentle step-in dip across the top of the lowered petal
                dip = 0.12 * (1.0 - min(1.0, abs(nx) * 1.3))
                shade_val = 0.76 - 0.16 * nx - 0.12 * ny - dip
        else:
            # Plump spherical/cushion top plane lit from top-left
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.75)))
            shade_val = -0.42 * nx - 0.52 * ny + 0.58 * nz

        if shade_val > 0.76:
            col = white_ramp[6]
        elif shade_val > 0.56:
            col = white_ramp[5]
        elif shade_val > 0.36:
            col = white_ramp[4]
        elif shade_val > 0.18:
            col = white_ramp[3]
        elif shade_val > 0.0:
            col = white_ramp[2]
        else:
            col = white_ramp[1]
        px(img, x, y, col)


def ellipse_mask(cx, cy, rx, ry, x_range=(0, 32), y_range=(0, 32)):
    m = set()
    for y in range(y_range[0], y_range[1]):
        for x in range(x_range[0], x_range[1]):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                m.add((x, y))
    return m


def draw_daisy_quilted_dog_bed():
    """32x32 px: Round golden pet bed with one deep seat hollow,
    a ring of thick white petal bolsters and a single lowered petal at the front entrance."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    white = PAL["white"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath round bed & front lowered petal
    for y in range(23, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 26.2) / 3.8
            d = dx * dx + dy * dy
            front_lobe = ((x - 15.5) / 6.0) ** 2 + ((y - 28.0) / 2.4) ** 2 <= 1.0
            if d <= 1.0 or front_lobe:
                core = d < 0.72 or (((x - 15.5) / 4.6) ** 2 + ((y - 27.6) / 1.7) ** 2 <= 1.0)
                px(img, x, y, asphalt[0] if core else pavement[0])

    # 2. Round Golden Quilted Base Skirt (visible around lower front/side perimeter under petals)
    skirt_mask = set()
    for y in range(15, 28):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.2
            dy = (y - 20.2) / 7.2
            if dx * dx + dy * dy <= 1.0:
                skirt_mask.add((x, y))

    for (x, y) in skirt_mask:
        if is_border(skirt_mask, x, y):
            px(img, x, y, yellow[0])
        else:
            # Quilted golden base wall shaded left-to-right
            quilt_seam = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            if x < 11:
                idx = 2 if quilt_seam else 4
            elif x < 20:
                idx = 1 if quilt_seam else 3
            else:
                idx = 1 if quilt_seam else 2
            if y >= 26:
                idx = max(1, idx - 1)
            px(img, x, y, yellow[idx])

    # 3. Back & Side Ring of Thick White Petal Bolsters (drawn back-to-front)
    back_petals = [
        ellipse_mask(15.5, 5.4, 4.4, 3.6),   # Back-center petal
        ellipse_mask(9.0, 6.8, 4.4, 3.7),    # Back-left petal
        ellipse_mask(22.0, 6.8, 4.4, 3.7),   # Back-right petal
        ellipse_mask(5.2, 12.2, 4.3, 4.1),   # Mid-left petal
        ellipse_mask(25.8, 12.2, 4.3, 4.1),  # Mid-right petal
    ]
    for p_mask in back_petals:
        draw_petal_bolster(img, p_mask, white)

    # 4. One Deep Quilted Golden Seat Hollow (sunk deeply inside the ring of white bolsters)
    hollow_mask = ellipse_mask(15.5, 14.8, 9.2, 6.4)
    # Extend golden inner threshold slightly forward into the entrance gap (x=11..20, y=18..22)
    for y in range(18, 23):
        for x in range(11, 21):
            hollow_mask.add((x, y))

    for (x, y) in hollow_mask:
        if is_border(hollow_mask, x, y):
            px(img, x, y, yellow[0])
            continue

        # Concave bowl lighting: top-left inner wall is cast in deep overhang shadow
        # while the lower-right opposite concave slope catches top-left light
        nx = (x - 15.5) / 9.2
        ny = (y - 14.8) / 6.4
        radial = math.sqrt(nx * nx + ny * ny)

        # Overhang shadow under back & left bolsters
        overhang = (y <= 10) or (x <= 9 and y <= 15) or (y == 11 and x <= 18)
        concave_light = 0.35 * nx + 0.50 * ny + 0.15 * (1.0 - radial)

        if overhang:
            base_idx = 1 if (y >= 10 and x >= 9) else 0
            if y >= 10 and x >= 11:
                base_idx = 1
        elif concave_light < -0.10:
            base_idx = 2
        elif concave_light < 0.22:
            base_idx = 3
        else:
            base_idx = 4

        # Diamond quilting stitch lines & button-tuft dimples across the golden hollow
        u = x + y
        v = x - y
        on_stitch = (u % 5 == 0) or (v % 5 == 0)
        on_tuft = (u % 5 == 0) and (v % 5 == 0)
        on_puff = ((u % 5 == 2) and (v % 5 == 2)) or ((u % 5 == 3) and (v % 5 == 2))

        if on_tuft and 10 <= y <= 19:
            idx = 0
        elif on_stitch:
            idx = max(0, base_idx - 1)
        elif on_puff and not overhang:
            idx = min(5, base_idx + 1)
        else:
            idx = base_idx

        px(img, x, y, yellow[idx])

    # 5. Front-Left & Front-Right Tall Thick White Petal Bolsters (framing the open entrance)
    fl_mask = ellipse_mask(6.6, 17.4, 4.6, 3.8)
    for y in range(18, 25):
        for x in range(2, 12):
            if ((x - 6.8) / 4.5) ** 2 + ((y - 20.2) / 4.4) ** 2 <= 1.0:
                fl_mask.add((x, y))

    fr_mask = ellipse_mask(24.4, 17.4, 4.6, 3.8)
    for y in range(18, 25):
        for x in range(20, 30):
            if ((x - 24.2) / 4.5) ** 2 + ((y - 20.2) / 4.4) ** 2 <= 1.0:
                fr_mask.add((x, y))

    draw_petal_bolster(img, fl_mask, white, top_y_cutoff=20)
    draw_petal_bolster(img, fr_mask, white, top_y_cutoff=20)

    # 6. Single Lowered White Petal at the Front Entrance (x=10..21, y=20..28)
    # Sits 5-6 px lower than the tall flanking bolsters so the golden hollow entrance is wide open
    low_petal_mask = set()
    for y in range(20, 29):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.4
            dy = (y - 24.2) / 4.0
            if dx * dx + dy * dy <= 1.0:
                low_petal_mask.add((x, y))

    draw_petal_bolster(img, low_petal_mask, white, top_y_cutoff=25, is_lowered=True)

    # Extra crisp golden hollow visibility right above the lowered entrance sill (y=19..20, x=12..19)
    for x in range(12, 20):
        px(img, x, 19, yellow[4] if (x % 3 != 0) else yellow[2])
        px(img, x, 20, white[0])
    # Specular cushion highlight on the lowered front petal lip
    hline(img, 12, 15, 22, white[6])
    hline(img, 13, 16, 23, white[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-clover-pedal-harp-case", (32, 48), draw_clover_pedal_harp_case()),
        ("fa-walnut-cuckoo-bellows", (32, 32), draw_walnut_cuckoo_bellows()),
        ("fa-daisy-quilted-dog-bed", (32, 32), draw_daisy_quilted_dog_bed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()