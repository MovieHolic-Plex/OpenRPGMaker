import sys
import os
import math
import random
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), color)


def draw_ellipse_filled(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    put_px(img, x, y, color)


def draw_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def verify_sprite(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x},{y})")


def draw_peacock_fan(img, cx, base_y, rx, ry, pleats):
    w = P["white"]
    # Draw pleated fan body and 3/4 top scalloped thickness
    mask = set()
    for y in range(base_y - ry - 2, base_y + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - base_y) / max(1.0, float(ry))
            if y <= base_y:
                angle = math.atan2(-(y - base_y), x - cx)
                scallop = 0.07 * math.cos(angle * pleats * 2)
                dist = math.hypot(dx, dy)
                if dist <= 1.0 + scallop and (y <= base_y - 1 or abs(x - cx) <= rx // 2):
                    mask.add((x, y))
    # Also add folded base neck
    for y in range(base_y - 1, base_y + 2):
        for x in range(cx - 2, cx + 3):
            mask.add((x, y))

    # Outline and interior shading
    for (x, y) in mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_edge = True
                break
        if is_edge:
            # Top-left outline slightly lighter than bottom-right outline, still dark ramp
            if y < base_y - ry // 2 and x <= cx:
                put_px(img, x, y, w[1])
            else:
                put_px(img, x, y, w[0])
        else:
            dx = x - cx
            dy = base_y - y
            angle = math.atan2(max(0.1, dy), dx)
            # Radial pleats
            pleat_val = math.sin(angle * pleats * 2)
            # 3/4 top edge plane highlight (top 2-3 px inside top rim)
            is_top_rim = (x, y - 1) not in mask or (x, y - 2) not in mask
            if is_top_rim:
                col = w[6] if dx <= 2 else w[5]
            else:
                # Left-lit overall gradient + pleat ridges
                base_idx = 5 if dx < -1 else (4 if dx <= 2 else 3)
                if pleat_val > 0.35:
                    idx = min(6, base_idx + 1)
                elif pleat_val < -0.35:
                    idx = max(1, base_idx - 1)
                else:
                    idx = base_idx
                if dy <= 2:
                    idx = max(1, idx - 1)
                col = w[idx]
            put_px(img, x, y, col)

    # Folded peacock head/neck tuft in front center of the fan
    put_px(img, cx - 1, base_y - 3, w[6])
    put_px(img, cx, base_y - 4, w[6])
    put_px(img, cx, base_y - 3, w[5])
    put_px(img, cx, base_y - 2, w[4])
    put_px(img, cx + 1, base_y - 2, w[2])
    put_px(img, cx - 1, base_y - 1, w[5])
    put_px(img, cx, base_y - 1, w[4])
    put_px(img, cx + 1, base_y - 1, w[2])


def make_banquet_peacock_napkin():
    # 48x32 px
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    gilt = P["yellow"]
    red = P["red"]
    cloth = P["white"]
    pave = P["pavement"]
    wood = P["wood"]

    # 1. Soft opaque contact shadow on ground (y=28..30)
    draw_ellipse_filled(img, 24, 29, 19, 2, pave[1])
    draw_ellipse_filled(img, 24, 29, 15, 1, pave[0])

    # 2. Back wheels / support legs hinted behind lower shelf for 3/4 depth
    fill_rect(img, 10, 23, 12, 27, gilt[0])
    put_px(img, 11, 24, gilt[1])
    fill_rect(img, 35, 23, 37, 27, gilt[0])
    put_px(img, 36, 24, gilt[1])

    # Lower gilt stretcher bar connecting legs (3/4 shelf under cart)
    fill_rect(img, 9, 24, 38, 26, gilt[0])
    fill_rect(img, 10, 24, 37, 24, gilt[3])
    fill_rect(img, 10, 25, 37, 25, gilt[1])

    # 3. Narrow gilt banquet cart top tray in 3/4 top-down perspective
    # Top plane: y=15..19 (5px tall top plane), front apron: y=20..22 (3px tall)
    # Gilt push handles on left and right
    # Left handle loop
    fill_rect(img, 3, 15, 6, 16, gilt[0])
    put_px(img, 4, 15, gilt[4])
    put_px(img, 5, 15, gilt[3])
    fill_rect(img, 3, 17, 4, 19, gilt[0])
    put_px(img, 3, 17, gilt[3])
    fill_rect(img, 4, 19, 6, 20, gilt[0])
    put_px(img, 5, 19, gilt[2])

    # Right handle loop
    fill_rect(img, 41, 15, 44, 16, gilt[0])
    put_px(img, 42, 15, gilt[3])
    put_px(img, 43, 15, gilt[2])
    fill_rect(img, 43, 17, 44, 19, gilt[0])
    put_px(img, 43, 17, gilt[2])
    fill_rect(img, 41, 19, 43, 20, gilt[0])

    # Cart tray outer box outline
    fill_rect(img, 6, 14, 41, 22, gilt[0])

    # Cart top surface (3/4 visible top plane y=15..18)
    # Back gilt gallery rail
    fill_rect(img, 7, 14, 40, 14, gilt[0])
    fill_rect(img, 7, 15, 40, 15, gilt[4])
    for x in range(9, 40, 4):
        put_px(img, x, 14, gilt[3])

    # Tray surface interior (rich crimson/wood inlay + white runner cloth)
    fill_rect(img, 7, 16, 40, 18, wood[3])
    fill_rect(img, 8, 16, 39, 17, red[2])
    # Narrow white runner strip along tray top
    fill_rect(img, 9, 16, 38, 18, cloth[3])
    fill_rect(img, 10, 17, 37, 17, cloth[5])

    # Front gilt rim of top plane (y=19)
    fill_rect(img, 7, 19, 40, 19, gilt[5])
    put_px(img, 7, 19, gilt[4])
    put_px(img, 40, 19, gilt[2])

    # Front gilt apron with ornate filigree relief (y=20..21)
    fill_rect(img, 7, 20, 40, 21, gilt[2])
    fill_rect(img, 7, 20, 22, 20, gilt[3])
    for x in range(9, 39, 3):
        put_px(img, x, 20, gilt[4] if x < 26 else gilt[3])
        put_px(img, x + 1, 21, gilt[1])
    # Bottom outline of apron
    fill_rect(img, 6, 22, 41, 22, gilt[0])

    # Vertical gilt corner legs descending to wheels (x=8..9 and x=38..39)
    fill_rect(img, 8, 22, 10, 26, gilt[0])
    fill_rect(img, 9, 22, 9, 25, gilt[3])
    fill_rect(img, 37, 22, 39, 26, gilt[0])
    fill_rect(img, 38, 22, 38, 25, gilt[2])

    # 4. Three large white linen peacock fan napkins standing on the cart top plane
    # Left fan (cx=13, base_y=17, rx=6, ry=10)
    draw_peacock_fan(img, 13, 17, 6, 10, 5)
    # Right fan (cx=35, base_y=17, rx=6, ry=10)
    draw_peacock_fan(img, 35, 17, 6, 10, 5)
    # Gilt napkin rings at bases of side fans
    fill_rect(img, 11, 16, 15, 17, gilt[0])
    fill_rect(img, 12, 16, 14, 17, gilt[4])
    put_px(img, 14, 17, gilt[2])

    fill_rect(img, 33, 16, 37, 17, gilt[0])
    fill_rect(img, 34, 16, 36, 17, gilt[3])
    put_px(img, 36, 17, gilt[1])

    # Center tallest fan (cx=24, base_y=17, rx=8, ry=15 -> reaches y=2!)
    draw_peacock_fan(img, 24, 17, 8, 15, 7)
    # Gilt napkin ring / cradle at center fan base
    fill_rect(img, 21, 16, 27, 17, gilt[0])
    fill_rect(img, 22, 16, 25, 17, gilt[4])
    put_px(img, 23, 16, gilt[5])
    put_px(img, 26, 16, gilt[2])
    put_px(img, 26, 17, gilt[1])

    # Re-establish front lip highlight of cart right in front of napkin rings
    fill_rect(img, 8, 19, 39, 19, gilt[4])
    fill_rect(img, 8, 19, 24, 19, gilt[5])

    # 5. Two prominent crimson wheels visible below the cart (front left & front right)
    for wcx in (14, 34):
        wcy = 26
        # Wheel outer tire (radius ~4.2)
        for y in range(wcy - 4, wcy + 5):
            for x in range(wcx - 4, wcx + 5):
                dist = math.hypot(x - wcx, y - wcy)
                if dist <= 4.3:
                    if dist >= 3.2:
                        # Crimson rim outline
                        col = red[0]
                    elif dist >= 2.1:
                        # Crimson wheel felloe shaded top-left to bottom-right
                        if x <= wcx and y <= wcy:
                            col = red[4]
                        elif x < wcx or y < wcy:
                            col = red[3]
                        else:
                            col = red[1]
                    else:
                        # Spokes / dark backing + crimson spokes
                        if x == wcx or y == wcy:
                            col = red[3] if (x <= wcx and y <= wcy) else red[2]
                        else:
                            col = gilt[0]
                    put_px(img, x, y, col)
        # Crimson top-left specular highlight on rim
        put_px(img, wcx - 2, wcy - 3, red[5])
        put_px(img, wcx - 3, wcy - 2, red[4])
        # Gilt hubcap in center
        fill_rect(img, wcx - 1, wcy - 1, wcx + 1, wcy + 1, gilt[1])
        put_px(img, wcx - 1, wcy - 1, gilt[4])
        put_px(img, wcx, wcy, gilt[5])

    return img


def make_heralds_tabard_stand():
    # 32x48 px
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    oak = P["wood"]
    gold = P["yellow"]
    blue = P["blue"]
    white = P["white"]
    pave = P["pavement"]

    # 1. Ground contact shadow (y=43..46)
    draw_ellipse_filled(img, 16, 44, 11, 3, pave[1])
    draw_ellipse_filled(img, 16, 44, 8, 2, pave[0])

    # 2. Broad oak pedestal base in 3/4 top-down view (y=37..45)
    # Top plane of octagonal/stepped oak base: y=37..41, front face: y=42..44
    base_poly_top = [(8, 37), (23, 37), (25, 39), (25, 41), (6, 41), (6, 39)]
    d = ImageDraw.Draw(img)
    d.polygon(base_poly_top, fill=oak[4], outline=oak[0])
    # Shade top plane left-to-right and add wood grain
    for y in range(38, 41):
        for x in range(7, 25):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) != oak[0]:
                col = oak[5] if x < 15 else (oak[4] if x < 21 else oak[3])
                if y == 38 and 8 <= x <= 20:
                    col = oak[6]
                put_px(img, x, y, col)
    # Wood grain lines on top of base
    draw_line(img, 9, 39, 14, 39, oak[3])
    draw_line(img, 17, 40, 22, 40, oak[2])

    # Front vertical thickness of base (y=41..44)
    fill_rect(img, 6, 41, 25, 44, oak[0])
    fill_rect(img, 7, 41, 24, 41, oak[5])  # crisp front top bevel
    fill_rect(img, 7, 42, 16, 43, oak[3])
    fill_rect(img, 17, 42, 24, 43, oak[2])
    fill_rect(img, 22, 42, 24, 43, oak[1])
    # Stepped inner plinth collar around post (y=36..39)
    fill_rect(img, 12, 36, 19, 39, oak[0])
    fill_rect(img, 13, 36, 18, 37, oak[5])
    fill_rect(img, 13, 38, 15, 38, oak[3])
    fill_rect(img, 16, 38, 18, 38, oak[2])

    # 3. Central vertical oak post visible between tabard hem and base (y=31..36)
    fill_rect(img, 14, 30, 17, 36, oak[0])
    fill_rect(img, 15, 30, 15, 36, oak[4])
    fill_rect(img, 16, 30, 16, 36, oak[2])

    # 4. Broad T-shaped oak crossbar at top (ends jutting past sleeves + top neck finial)
    # Crossbar spans x=1..30, y=9..14 (3/4 top face y=9..11, front face y=12..13)
    fill_rect(img, 1, 9, 30, 14, oak[0])
    fill_rect(img, 2, 10, 29, 11, oak[5])  # top plane of T-bar
    fill_rect(img, 2, 10, 12, 10, oak[6])
    fill_rect(img, 2, 12, 29, 13, oak[3])  # front face of T-bar
    fill_rect(img, 24, 12, 29, 13, oak[2])
    # End caps / carved knobs on left (x=1..3) and right (x=28..30)
    fill_rect(img, 1, 8, 3, 14, oak[0])
    fill_rect(img, 2, 9, 2, 11, oak[6])
    fill_rect(img, 2, 12, 2, 13, oak[3])

    fill_rect(img, 28, 8, 30, 14, oak[0])
    fill_rect(img, 29, 9, 29, 11, oak[4])
    fill_rect(img, 29, 12, 29, 13, oak[2])

    # Top oak finial / post head rising at center (x=13..18, y=2..8)
    # 3/4 octagonal knob top plane at y=2..5, neck y=6..8
    fill_rect(img, 13, 3, 18, 8, oak[0])
    fill_rect(img, 14, 2, 17, 2, oak[0])
    fill_rect(img, 14, 3, 17, 4, oak[6])  # top plane of knob
    put_px(img, 17, 4, oak[4])
    fill_rect(img, 14, 5, 16, 6, oak[4])
    fill_rect(img, 17, 5, 17, 6, oak[2])
    fill_rect(img, 14, 7, 17, 8, oak[3])
    put_px(img, 17, 7, oak[1])

    # 5. Square-cut Herald's Tabard resting over the T-stand
    # 3/4 top shoulder plane clearly visible across y=7..12!
    # Left & Right Gold Sleeves jutting sideways (left x=3..9, right x=22..28, y=8..20)
    # First draw back/inside sleeve shadow for 3/4 flare
    # Left Gold Sleeve: top plane y=8..11, front hanging panel y=12..20
    fill_rect(img, 3, 8, 9, 20, gold[0])
    # Top plane of left sleeve (3/4 view sloping slightly)
    fill_rect(img, 4, 9, 9, 11, gold[4])
    fill_rect(img, 4, 9, 8, 10, gold[5])
    # Front face of left sleeve
    fill_rect(img, 4, 12, 8, 19, gold[3])
    fill_rect(img, 4, 12, 6, 18, gold[4])
    # Drape fold & blue/crimson heraldic trim band near cuff
    draw_line(img, 6, 13, 6, 18, gold[2])
    fill_rect(img, 4, 18, 8, 18, blue[2])
    fill_rect(img, 4, 19, 8, 19, gold[4])
    # Open sleeve cuff shadow on outer left edge bottom
    put_px(img, 3, 19, gold[0])

    # Right Gold Sleeve: x=22..28, y=8..20
    fill_rect(img, 22, 8, 28, 20, gold[0])
    # Top plane of right sleeve
    fill_rect(img, 22, 9, 27, 11, gold[4])
    fill_rect(img, 22, 9, 25, 9, gold[5])
    # Front face of right sleeve (shaded slightly darker on right)
    fill_rect(img, 23, 12, 27, 19, gold[2])
    fill_rect(img, 23, 12, 24, 18, gold[3])
    draw_line(img, 25, 13, 25, 18, gold[1])
    fill_rect(img, 23, 18, 27, 18, blue[1])
    fill_rect(img, 23, 19, 27, 19, gold[3])

    # Back panel of tabard slightly visible at sides/bottom gap for 3/4 depth
    fill_rect(img, 8, 21, 9, 31, gold[0])
    fill_rect(img, 22, 21, 23, 31, gold[0])

    # Main Square-Cut Tabard Torso: x=8..23, y=7..32
    # Top shoulder plane: y=7..11 (shows open square collar around oak post!)
    # Front hanging quartered face: y=12..32
    # Gold outer border trim around torso
    fill_rect(img, 8, 7, 23, 32, gold[0])

    # Top shoulder plane (y=8..11)
    # Left shoulder top (blue quarter continues onto shoulder top!)
    fill_rect(img, 9, 8, 12, 11, blue[4])
    fill_rect(img, 9, 8, 11, 9, blue[5])
    # Right shoulder top (white quarter continues onto shoulder top!)
    fill_rect(img, 19, 8, 22, 11, white[6])
    fill_rect(img, 20, 10, 22, 11, white[5])
    # Collar opening around oak post (x=12..19, y=7..11)
    fill_rect(img, 12, 7, 19, 11, gold[0])
    fill_rect(img, 13, 7, 18, 8, oak[3])     # oak post neck inside collar
    fill_rect(img, 14, 7, 16, 8, oak[4])
    fill_rect(img, 13, 9, 18, 10, oak[1])    # inner collar shadow behind post
    # Gold collar rim in front of neck
    fill_rect(img, 12, 11, 19, 11, gold[4])
    put_px(img, 12, 10, gold[5])
    put_px(img, 19, 10, gold[3])

    # Gold trim border framing the square-cut front panel (x=9..22, y=12..31)
    fill_rect(img, 9, 12, 22, 31, gold[3])
    fill_rect(img, 9, 12, 15, 12, gold[5])
    fill_rect(img, 9, 12, 9, 31, gold[4])
    fill_rect(img, 22, 12, 22, 31, gold[2])
    fill_rect(img, 9, 31, 22, 31, gold[3])

    # Quartered Heraldic Front Field: x=10..21 (12px wide -> 6px + 6px), y=13..30 (18px tall -> 9px + 9px)
    # Q1: Top-Left (x=10..15, y=13..21) -> Royal Blue
    for y in range(13, 22):
        for x in range(10, 16):
            col = blue[4] if x <= 12 else blue[3]
            if x == 11 and 14 <= y <= 19:
                col = blue[5]  # vertical cloth fold highlight
            if x == 14 and 14 <= y <= 20:
                col = blue[2]  # cloth fold valley
            put_px(img, x, y, col)
    # Tiny gold fleur-de-lis motif in Q1
    put_px(img, 12, 16, gold[5])
    put_px(img, 11, 17, gold[4])
    put_px(img, 12, 17, gold[5])
    put_px(img, 13, 17, gold[3])
    put_px(img, 12, 18, gold[4])

    # Q2: Top-Right (x=16..21, y=13..21) -> Crisp Heraldic White
    for y in range(13, 22):
        for x in range(16, 22):
            col = white[5] if x <= 18 else white[4]
            if x == 17 and 14 <= y <= 19:
                col = white[6]
            if x == 20 and 14 <= y <= 20:
                col = white[3]
            put_px(img, x, y, col)
    # Tiny blue crosslet motif in Q2
    put_px(img, 18, 16, blue[3])
    put_px(img, 17, 17, blue[3])
    put_px(img, 18, 17, blue[2])
    put_px(img, 19, 17, blue[2])
    put_px(img, 18, 18, blue[2])

    # Q3: Bottom-Left (x=10..15, y=22..30) -> Crisp Heraldic White
    for y in range(22, 31):
        for x in range(10, 16):
            col = white[6] if x <= 12 else white[5]
            if x == 14 and 23 <= y <= 29:
                col = white[3]
            if y == 30:
                col = white[3]
            put_px(img, x, y, col)
    # Tiny blue crosslet motif in Q3
    put_px(img, 12, 25, blue[3])
    put_px(img, 11, 26, blue[4])
    put_px(img, 12, 26, blue[3])
    put_px(img, 13, 26, blue[2])
    put_px(img, 12, 27, blue[2])

    # Q4: Bottom-Right (x=16..21, y=22..30) -> Royal Blue
    for y in range(22, 31):
        for x in range(16, 22):
            col = blue[3] if x <= 18 else blue[2]
            if x == 17 and 23 <= y <= 28:
                col = blue[4]
            if x == 20 and 23 <= y <= 29:
                col = blue[1]
            if y == 30:
                col = blue[1]
            put_px(img, x, y, col)
    # Tiny gold fleur-de-lis motif in Q4
    put_px(img, 18, 25, gold[4])
    put_px(img, 17, 26, gold[4])
    put_px(img, 18, 26, gold[4])
    put_px(img, 19, 26, gold[2])
    put_px(img, 18, 27, gold[3])

    # Bottom gold fringe / tassels along y=32
    for x in range(9, 23):
        if x % 2 == 1:
            put_px(img, x, 32, gold[4] if x < 16 else gold[2])
            put_px(img, x, 33, gold[0])
        else:
            put_px(img, x, 32, gold[0])

    # Material-specific dark outlines along blue/white outer shoulder seams if needed
    draw_line(img, 8, 8, 8, 20, gold[0])
    draw_line(img, 23, 8, 23, 20, gold[0])

    return img


def make_queen_bee_statue():
    # 32x32 px
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    marble = P["concrete"]
    m_hi = P["white"]
    bronze = P["cha"]
    gold = P["yellow"]
    pave = P["pavement"]

    # 1. Soft opaque contact shadow under hexagonal plinth (y=27..30)
    draw_ellipse_filled(img, 16, 28, 12, 2, pave[1])
    draw_ellipse_filled(img, 16, 29, 9, 1, pave[0])

    # 2. Hexagonal Marble Plinth in strict 3/4 top-down perspective
    # Top hexagonal face vertices:
    # Back edge: (10, 17) to (21, 17)
    # Mid-left & Mid-right corners: (5, 20) and (26, 20)
    # Front edge: (10, 23) to (21, 23)
    # Vertical plinth walls drop 5px from y_front to y+5 (bottom at y=25..28)
    d = ImageDraw.Draw(img)

    # Left front-angled facet: (5,20)-(10,23)-(10,28)-(5,25)
    left_face = [(5, 20), (10, 23), (10, 28), (5, 25)]
    d.polygon(left_face, fill=marble[4], outline=marble[0])

    # Center front facet: (10,23)-(21,23)-(21,28)-(10,28)
    center_face = [(10, 23), (21, 23), (21, 28), (10, 28)]
    d.polygon(center_face, fill=marble[3], outline=marble[0])

    # Right front-angled facet: (21,23)-(26,20)-(26,25)-(21,28)
    right_face = [(21, 23), (26, 20), (26, 25), (21, 28)]
    d.polygon(right_face, fill=marble[1], outline=marble[0])

    # Top hexagonal plane: (10,17)-(21,17)-(26,20)-(21,23)-(10,23)-(5,20)
    top_hex = [(10, 17), (21, 17), (26, 20), (21, 23), (10, 23), (5, 20)]
    d.polygon(top_hex, fill=marble[5], outline=marble[0])

    # Refine top plane shading, crisp front bevel highlights, and marble veining
    for y in range(18, 23):
        for x in range(6, 26):
            if img.getpixel((x, y)) == marble[5]:
                col = marble[6] if (x + y < 36) else marble[5]
                if x > 21:
                    col = marble[4]
                put_px(img, x, y, col)

    # Subtle marble veins on top and front facets
    draw_line(img, 8, 20, 11, 19, marble[4])
    draw_line(img, 19, 21, 22, 20, marble[3])
    draw_line(img, 12, 25, 15, 27, marble[2])
    draw_line(img, 17, 24, 19, 26, marble[4])

    # Crisp specular highlight along front-left hex rim (y=20..23)
    draw_line(img, 6, 20, 10, 22, m_hi[5])
    draw_line(img, 11, 22, 18, 22, marble[6])
    # Vertical facet ridge highlights/shadows
    draw_line(img, 10, 24, 10, 27, marble[4])
    draw_line(img, 21, 24, 21, 27, marble[1])
    # Plinth bronze nameplate on front center facet
    fill_rect(img, 13, 25, 18, 26, bronze[1])
    fill_rect(img, 14, 25, 17, 25, bronze[5])

    # Cast shadow of bee statue onto marble top plane
    draw_ellipse_filled(img, 16, 20, 6, 2, marble[3])
    draw_ellipse_filled(img, 16, 20, 4, 1, marble[2])

    # 3. Bronze Queen Bee Statue sitting on plinth (facing front-left in 3/4 top-down)
    # Bronze legs gripping the marble plinth
    # Back/side legs
    draw_line(img, 11, 18, 9, 20, bronze[0])
    put_px(img, 10, 19, bronze[3])
    draw_line(img, 14, 19, 12, 21, bronze[0])
    put_px(img, 13, 20, bronze[4])
    draw_line(img, 19, 19, 21, 21, bronze[0])
    put_px(img, 20, 20, bronze[2])
    draw_line(img, 21, 18, 23, 19, bronze[0])

    # Striped Bronze Abdomen (extending back-right: cx~19, cy~16, rx=6, ry=4)
    abd_mask = set()
    for y in range(11, 21):
        for x in range(13, 26):
            # Slightly tilted plump queen abdomen tapering toward stinger at (25, 18)
            dx = (x - 19.0) / 5.8
            dy = (y - 16.0 - 0.25 * (x - 19.0)) / 3.8
            if dx * dx + dy * dy <= 1.0:
                abd_mask.add((x, y))
    abd_mask.add((25, 17))  # stinger tip

    for (x, y) in abd_mask:
        is_edge = any((nx, ny) not in abd_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, bronze[0])
        else:
            # Diagonal stripes across abdomen: alternating dark bronze & bright polished gold-bronze
            stripe = ((x - 14) + (y - 12) // 2) % 3
            is_top = (y - 16.0 - 0.25 * (x - 19.0)) < -0.6
            if stripe == 0:
                # Dark oxidized bronze band
                col = bronze[3] if is_top else (bronze[2] if y < 17 else bronze[1])
            else:
                # Bright polished bronze/gold band
                if is_top and x < 22:
                    col = bronze[7] if stripe == 1 else bronze[6]
                elif y < 17:
                    col = bronze[5]
                else:
                    col = bronze[3]
            put_px(img, x, y, col)

    # Fuzzy Bronze Thorax (center: cx=14, cy=14, rx=3.8, ry=3.4)
    thorax_mask = set()
    for y in range(10, 19):
        for x in range(10, 19):
            dx = (x - 14.0) / 3.8
            dy = (y - 14.2) / 3.3
            if dx * dx + dy * dy <= 1.0:
                thorax_mask.add((x, y))

    for (x, y) in thorax_mask:
        is_edge = any((nx, ny) not in thorax_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, bronze[0])
        else:
            if y <= 12 and x <= 15:
                col = bronze[6] if (x + y) % 2 == 0 else bronze[5]
            elif y <= 14:
                col = bronze[4]
            else:
                col = bronze[2]
            put_px(img, x, y, col)
    put_px(img, 13, 12, bronze[7])  # thorax top-left gleam

    # Two Broad Raised Bronze Wings!
    # Back/Right Raised Wing (sweeping up-right from thorax: x=14..26, y=2..12)
    right_wing_poly = [(15, 11), (16, 6), (20, 3), (25, 3), (26, 6), (23, 10), (18, 12)]
    rw_img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rw_d = ImageDraw.Draw(rw_img)
    rw_d.polygon(right_wing_poly, fill=bronze[4], outline=bronze[0])
    for y in range(2, 14):
        for x in range(14, 28):
            px = rw_img.getpixel((x, y))
            if px[3] == 255:
                if px == bronze[0]:
                    put_px(img, x, y, bronze[0])
                else:
                    # Top leading edge highlight + sculpted wing veins
                    if y <= 4:
                        col = bronze[6]
                    elif (x + y) % 4 == 0:
                        col = bronze[3]  # cast wing vein
                    else:
                        col = bronze[5] if x < 21 else bronze[4]
                    put_px(img, x, y, col)

    # Front/Left Broad Raised Wing (sweeping up-back-left / center: x=7..18, y=2..12)
    # Wait: leave head at (9..12, 11..16) and crown at (8..12, 7..11) completely clear!
    # So front-left wing arches gracefully up from thorax (13,12) toward top-left/top-center (9..17, 2..9)
    # Let's position the two broad raised wings clearly V-splayed upward:
    # Left/Upper-Left wing: arches to (6..14, 2..10), crown sits at front-left head (6..11, 9..12) -> let's place head at x=7..11, y=12..16 and crown at x=7..11, y=8..11!
    # Then Left Wing rises up behind/above thorax at x=10..17, y=1..10, and Right Wing spreads wide at x=16..27, y=3..12!
    # Let's redraw wings cleanly so BOTH broad raised wings AND the gold crown on the head have crisp, unoccluded silhouettes!
    # Clear and rebuild statue cleanly on top of plinth:
    return make_queen_bee_statue_clean()


def make_queen_bee_statue_clean():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    marble = P["concrete"]
    m_hi = P["white"]
    bronze = P["cha"]
    gold = P["yellow"]
    pave = P["pavement"]

    # 1. Soft opaque contact shadow under hexagonal plinth (y=27..30)
    draw_ellipse_filled(img, 16, 28, 13, 2, pave[1])
    draw_ellipse_filled(img, 16, 29, 10, 1, pave[0])

    # 2. Hexagonal Marble Plinth in strict 3/4 top-down perspective
    d = ImageDraw.Draw(img)
    left_face = [(4, 20), (10, 23), (10, 28), (4, 25)]
    center_face = [(10, 23), (21, 23), (21, 28), (10, 28)]
    right_face = [(21, 23), (27, 20), (27, 25), (21, 28)]
    top_hex = [(10, 17), (21, 17), (27, 20), (21, 23), (10, 23), (4, 20)]

    d.polygon(left_face, fill=marble[4], outline=marble[0])
    d.polygon(center_face, fill=marble[3], outline=marble[0])
    d.polygon(right_face, fill=marble[1], outline=marble[0])
    d.polygon(top_hex, fill=marble[5], outline=marble[0])

    # Top plane gradient + marble veining
    for y in range(18, 23):
        for x in range(5, 27):
            if img.getpixel((x, y)) == marble[5]:
                col = marble[6] if (x + y < 35) else marble[5]
                if x > 21:
                    col = marble[4]
                put_px(img, x, y, col)

    draw_line(img, 7, 20, 11, 19, marble[4])
    draw_line(img, 20, 21, 23, 20, marble[3])
    draw_line(img, 12, 25, 14, 27, marble[2])
    draw_line(img, 18, 24, 20, 26, marble[2])

    # Front rim highlights & facet edges
    draw_line(img, 5, 20, 10, 22, m_hi[5])
    draw_line(img, 11, 22, 19, 22, marble[6])
    draw_line(img, 10, 24, 10, 27, marble[4])
    draw_line(img, 21, 24, 21, 27, marble[1])

    # Small bronze plaque on front face of plinth
    fill_rect(img, 13, 25, 18, 26, bronze[0])
    fill_rect(img, 14, 25, 17, 25, bronze[5])

    # Cast shadow of bronze bee onto top marble plane
    draw_ellipse_filled(img, 16, 20, 7, 2, marble[3])
    draw_ellipse_filled(img, 16, 20, 5, 1, marble[2])

    # 3. Back Raised Bronze Wing (up and behind thorax: x=12..21, y=1..11)
    w_back_poly = [(14, 11), (12, 5), (14, 2), (18, 1), (20, 3), (19, 8), (16, 11)]
    wb = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ImageDraw.Draw(wb).polygon(w_back_poly, fill=bronze[4], outline=bronze[0])
    for y in range(1, 13):
        for x in range(11, 22):
            px = wb.getpixel((x, y))
            if px[3] == 255:
                if px == bronze[0]:
                    put_px(img, x, y, bronze[0])
                else:
                    if y <= 3 or x <= 14:
                        col = bronze[6]
                    elif (x + y) % 3 == 0:
                        col = bronze[3]
                    else:
                        col = bronze[5]
                    put_px(img, x, y, col)

    # 4. Bronze legs on marble top
    draw_line(img, 10, 17, 8, 20, bronze[0])
    put_px(img, 9, 19, bronze[4])
    draw_line(img, 13, 18, 12, 21, bronze[0])
    put_px(img, 12, 20, bronze[5])
    draw_line(img, 18, 19, 19, 21, bronze[0])
    put_px(img, 18, 20, bronze[3])
    draw_line(img, 21, 18, 23, 20, bronze[0])

    # 5. Striped Bronze Abdomen (x=14..26, y=12..20)
    abd_mask = set()
    for y in range(12, 21):
        for x in range(14, 27):
            dx = (x - 19.8) / 5.8
            dy = (y - 16.2 - 0.22 * (x - 19.5)) / 3.7
            if dx * dx + dy * dy <= 1.0:
                abd_mask.add((x, y))
    abd_mask.add((26, 18))  # stinger point

    for (x, y) in abd_mask:
        is_edge = any((nx, ny) not in abd_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, bronze[0])
        else:
            # Distinct queen bee stripes!
            band = (x - 14 + (y - 14) // 3) % 3
            top_zone = (y - 16.2 - 0.22 * (x - 19.5)) < -0.5
            if band == 1:
                # Dark bronze stripe
                col = bronze[2] if top_zone else bronze[1]
            else:
                # Bright burnished golden-bronze stripe
                if top_zone:
                    col = bronze[7] if x < 22 else bronze[6]
                elif y <= 17:
                    col = bronze[5]
                else:
                    col = bronze[3]
            put_px(img, x, y, col)

    # 6. Bronze Thorax (x=10..17, y=11..18)
    thorax_mask = set()
    for y in range(11, 19):
        for x in range(10, 18):
            dx = (x - 13.5) / 3.6
            dy = (y - 14.5) / 3.3
            if dx * dx + dy * dy <= 1.0:
                thorax_mask.add((x, y))
    for (x, y) in thorax_mask:
        is_edge = any((nx, ny) not in thorax_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, bronze[0])
        else:
            if y <= 13 and x <= 14:
                col = bronze[6] if (x + y) % 2 == 0 else bronze[5]
            elif y <= 15:
                col = bronze[4]
            else:
                col = bronze[2]
            put_px(img, x, y, col)
    put_px(img, 12, 12, bronze[7])

    # 7. Front/Right Broad Raised Wing (sweeping up-right from thorax: x=15..27, y=3..13)
    w_front_poly = [(15, 13), (17, 8), (21, 4), (26, 4), (27, 7), (24, 11), (19, 13)]
    wf = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ImageDraw.Draw(wf).polygon(w_front_poly, fill=bronze[5], outline=bronze[0])
    for y in range(3, 15):
        for x in range(14, 29):
            px = wf.getpixel((x, y))
            if px[3] == 255:
                if px == bronze[0]:
                    put_px(img, x, y, bronze[0])
                else:
                    if y <= 5 and x <= 25:
                        col = bronze[7] if x <= 22 else bronze[6]
                    elif (x - y) % 4 == 0:
                        col = bronze[3]  # wing vein detail
                    elif y >= 11:
                        col = bronze[4]
                    else:
                        col = bronze[6] if x < 22 else bronze[5]
                    put_px(img, x, y, col)

    # 8. Bronze Bee Head (front-left: cx=9, cy=14, rx=3.2, ry=3.0)
    head_mask = set()
    for y in range(11, 18):
        for x in range(6, 13):
            dx = (x - 9.0) / 3.1
            dy = (y - 14.3) / 2.8
            if dx * dx + dy * dy <= 1.0:
                head_mask.add((x, y))
    for (x, y) in head_mask:
        is_edge = any((nx, ny) not in head_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, bronze[0])
        else:
            col = bronze[6] if (y <= 13 and x <= 9) else (bronze[4] if y <= 15 else bronze[2])
            put_px(img, x, y, col)

    # Sculpted compound eye on side of head (dark polished bronze + specular dot)
    fill_rect(img, 7, 13, 8, 15, bronze[1])
    put_px(img, 7, 13, bronze[6])
    # Curved bronze antennae jutting forward-left
    put_px(img, 5, 13, bronze[0])
    put_px(img, 4, 12, bronze[4])
    put_px(img, 4, 11, bronze[0])
    put_px(img, 6, 15, bronze[0])
    put_px(img, 5, 16, bronze[3])

    # 9. Small Gold Crown cast onto the Queen Bee's head! (x=6..12, y=7..12)
    # Drawn with distinct gold ramp so it gleams unmistakably above the head
    # Crown base band sitting on head (x=6..11, y=10..11)
    fill_rect(img, 6, 9, 11, 11, gold[0])
    fill_rect(img, 7, 10, 10, 10, gold[4])
    put_px(img, 7, 10, gold[5])
    put_px(img, 10, 10, gold[3])
    # Three crown spikes rising at x=6..7, x=8..9, x=10..11
    # Left spike
    put_px(img, 6, 7, gold[0])
    put_px(img, 6, 8, gold[0])
    put_px(img, 7, 8, gold[5])
    put_px(img, 7, 9, gold[5])
    # Center tallest spike
    put_px(img, 8, 6, gold[0])
    put_px(img, 9, 6, gold[0])
    put_px(img, 8, 7, gold[5])
    put_px(img, 9, 7, gold[4])
    put_px(img, 8, 8, gold[5])
    put_px(img, 9, 8, gold[4])
    put_px(img, 8, 9, gold[4])
    put_px(img, 9, 9, gold[3])
    # Right spike
    put_px(img, 11, 7, gold[0])
    put_px(img, 10, 8, gold[4])
    put_px(img, 11, 8, gold[0])
    put_px(img, 10, 9, gold[3])
    # Tiny crimson/bright gold jewel accent on crown center
    put_px(img, 8, 10, P["red"][3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-banquet-peacock-napkin": (48, 32, make_banquet_peacock_napkin),
        "fa-heralds-tabard-stand": (32, 48, make_heralds_tabard_stand),
        "fa-queen-bee-statue": (32, 32, make_queen_bee_statue),
    }

    for sprite_id, (w, h, builder) in sprites.items():
        img = builder()
        if img.mode != "RGBA" or img.size != (w, h):
            raise ValueError(f"{sprite_id}: Expected RGBA {(w, h)}, got {img.mode} {img.size}")
        verify_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()