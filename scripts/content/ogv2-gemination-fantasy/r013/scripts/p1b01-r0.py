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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(draw, x0, y0, x1, y1, color):
    if x1 >= x0 and y1 >= y0:
        draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    px = img.load()
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_auger_bit():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bl = PAL["tile"]     # Blue-steel ramp (7 shades)
    br = PAL["yellow"]   # Brass ramp (6 shades)
    ch = PAL["cha"]      # Deep warm cavity darks
    sh = PAL["ink"]      # Opaque contact shadow ramp

    # 1. Soft floor contact shadow underneath socket, flights, and tapering nose
    fill_rect(draw, 2, 14, 12, 14, sh[0])
    put_px(img, 2, 14, sh[1])
    fill_rect(draw, 13, 13, 18, 13, sh[0])
    fill_rect(draw, 19, 15, 23, 15, sh[0])
    put_px(img, 18, 14, sh[1])
    put_px(img, 24, 14, sh[1])
    fill_rect(draw, 24, 13, 27, 13, sh[0])
    fill_rect(draw, 28, 14, 32, 14, sh[0])
    put_px(img, 33, 13, sh[1])
    fill_rect(draw, 33, 12, 35, 12, sh[0])
    fill_rect(draw, 36, 13, 40, 13, sh[0])
    fill_rect(draw, 41, 11, 45, 11, sh[0])
    put_px(img, 45, 11, sh[1])

    # 2. Central tapering blue-steel auger core shaft & blunt rock-bit point (x=12..46)
    for x in range(12, 47):
        if x <= 22:
            yt, yb = 4, 12
        elif x <= 35:
            yt, yb = 5, 11
        elif x <= 44:
            yt, yb = 6, 10
        elif x == 45:
            yt, yb = 6, 10
        else:
            yt, yb = 7, 9

        for y in range(yt, yb + 1):
            if x == 46:
                put_px(img, x, y, bl[0])
                continue
            if y == yt or y == yb:
                put_px(img, x, y, bl[0])
            else:
                rel = (y - yt) / float(yb - yt)
                if rel <= 0.30:
                    c = bl[5]
                elif rel <= 0.50:
                    c = bl[4]
                elif rel <= 0.72:
                    c = bl[3]
                else:
                    c = bl[1]
                # Blunt point faceted tip shading (x=42..45)
                if x >= 42:
                    if y == yt + 1 and x <= 44:
                        c = bl[6] if x == 43 else bl[5]
                    elif y == yb - 1:
                        c = bl[1]
                    elif x == 45 and (y == yt or y == yb):
                        c = bl[0]
                    elif x == 45:
                        c = bl[4] if y == 7 else (bl[3] if y == 8 else bl[1])
                put_px(img, x, y, c)

    # Socket cast shadow on blue-steel shank neck
    for y in range(5, 12):
        put_px(img, 13, y, bl[2] if y <= 7 else bl[1])

    # 3. Back-wrap helix shoulders peeking behind top of core shaft between flights
    # Between Flight 1 and Flight 2
    for x, y, c in [
        (22, 3, bl[0]), (23, 3, bl[0]), (24, 3, bl[0]),
        (22, 4, bl[1]), (23, 4, bl[2]), (24, 4, bl[1]),
    ]:
        put_px(img, x, y, c)
    # Between Flight 2 and Flight 3
    for x, y, c in [
        (31, 4, bl[0]), (32, 4, bl[0]), (33, 4, bl[0]),
        (31, 5, bl[1]), (32, 5, bl[2]), (33, 5, bl[1]),
    ]:
        put_px(img, x, y, c)

    # 4. Three broad spiral flights wrapping top-left to bottom-right and tapering
    flights = [
        # (x_top, x_bot, y1, y2, hw_mid)
        (16.8, 21.1, 1, 14, 2.45),
        (25.8, 29.9, 2, 13, 2.35),
        (34.5, 38.1, 3, 12, 2.15),
    ]

    for x_top, x_bot, y1, y2, hw_mid in flights:
        spans = {}
        for y in range(y1, y2 + 1):
            t = (y - y1) / float(y2 - y1)
            s = 0.5 - 0.5 * math.cos(math.pi * t)
            xc = x_top + (x_bot - x_top) * s
            edge_taper = math.sin(math.pi * t)
            hw = 1.15 + (hw_mid - 1.15) * (edge_taper ** 0.45)
            xl = int(round(xc - hw))
            xr = int(round(xc + hw))
            spans[y] = [xl, xr]

        # Ensure clean 1px chamfer at top and bottom crests
        spans[y1][0] = max(spans[y1][0], spans[y1 + 1][0] + 1)
        spans[y1][1] = min(spans[y1][1], spans[y1 + 1][1] - 1)
        spans[y2][0] = max(spans[y2][0], spans[y2 - 1][0] + 1)
        spans[y2][1] = min(spans[y2][1], spans[y2 - 1][1] - 1)

        for y in range(y1, y2 + 1):
            xl, xr = spans[y]
            t = (y - y1) / float(y2 - y1)

            # Cast deep flute shadow onto core shaft immediately right of trailing edge
            yt_core = 4 if xr < 22 else (5 if xr < 35 else 6)
            yb_core = 12 if xr < 22 else (11 if xr < 35 else 10)
            if yt_core < y < yb_core and xr + 1 <= 41:
                put_px(img, xr + 1, y, bl[1])
                if xr + 2 <= 40 and y >= 7:
                    put_px(img, xr + 2, y, bl[2])

            if y == y1 or y == y2:
                for x in range(xl, xr + 1):
                    put_px(img, x, y, bl[0])
                continue

            for x in range(xl, xr + 1):
                if x == xl or x == xr:
                    put_px(img, x, y, bl[0])
                elif x == xl + 1:
                    # Machined helical leading cutting edge
                    if t < 0.35:
                        put_px(img, x, y, bl[6])
                    elif t < 0.72:
                        put_px(img, x, y, bl[5])
                    else:
                        put_px(img, x, y, bl[4])
                else:
                    # Broad 3/4 top plane transitioning into shaded lower front spiral blade
                    u = (x - (xl + 1)) / max(1.0, float((xr - 1) - (xl + 1)))
                    if t < 0.32:
                        # Top plane of spiral flight facing top-left light
                        c = bl[6] if u < 0.35 else bl[5]
                    elif t < 0.58:
                        c = bl[5] if u < 0.30 else (bl[4] if u < 0.80 else bl[3])
                    elif t < 0.80:
                        c = bl[3] if u < 0.60 else bl[2]
                    else:
                        c = bl[2] if u < 0.45 else bl[1]
                    put_px(img, x, y, c)

    # 5. Square brass drive socket at the thick left end (x=1..12, y=2..13)
    # Outer brass silhouette
    fill_rect(draw, 2, 2, 12, 13, br[0])
    fill_rect(draw, 1, 3, 1, 12, br[0])

    # Foreshortened left socket mouth showing recessed square drive pocket (x=2..4)
    fill_rect(draw, 2, 3, 4, 3, br[4])
    fill_rect(draw, 2, 12, 4, 12, br[1])
    fill_rect(draw, 2, 4, 2, 7, br[3])
    fill_rect(draw, 2, 8, 2, 11, br[2])
    # Hollow square socket bore inside brass end face
    fill_rect(draw, 3, 4, 4, 4, br[1])
    fill_rect(draw, 3, 5, 4, 10, ch[0])
    fill_rect(draw, 4, 5, 4, 10, br[0])
    put_px(img, 3, 10, br[0])
    fill_rect(draw, 3, 11, 4, 11, br[2])

    # 3/4 Top plane of square brass socket block (x=5..11, y=3..6)
    fill_rect(draw, 5, 3, 9, 3, br[5])
    fill_rect(draw, 10, 3, 11, 3, br[4])
    fill_rect(draw, 5, 4, 11, 5, br[4])
    put_px(img, 5, 4, br[5])
    put_px(img, 5, 5, br[5])
    # Square locking-pin hole on top plane
    put_px(img, 8, 4, ch[0])
    put_px(img, 9, 4, br[0])
    put_px(img, 8, 5, br[1])
    put_px(img, 9, 5, br[3])
    # Crisp 90-degree front-top horizontal ridge separating top plane from front face
    fill_rect(draw, 5, 6, 10, 6, br[5])
    put_px(img, 11, 6, br[4])

    # Vertical front face of square brass socket block (x=5..11, y=7..12)
    fill_rect(draw, 5, 7, 11, 8, br[3])
    put_px(img, 5, 7, br[4])
    put_px(img, 5, 8, br[4])
    fill_rect(draw, 5, 9, 11, 10, br[2])
    put_px(img, 5, 9, br[3])
    # Locking pin side boss on front face
    put_px(img, 8, 9, br[1])
    put_px(img, 9, 9, br[1])
    put_px(img, 8, 10, br[3])
    put_px(img, 9, 10, br[2])
    fill_rect(draw, 5, 11, 11, 12, br[1])

    # Right stepped collar rim joining steel shank (x=12)
    fill_rect(draw, 12, 3, 12, 6, br[3])
    fill_rect(draw, 12, 7, 12, 10, br[1])
    fill_rect(draw, 12, 11, 12, 12, br[0])

    return img


def draw_stone_lathe():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fe = PAL["kuro"]     # Black iron ramp (8 shades)
    st = PAL["brick"]    # Red stone ramp (7 shades)
    pk = PAL["pink"]     # Pink stone chips ramp (6 shades)
    br = PAL["yellow"]   # Brass accents
    sh = PAL["ink"]      # Opaque contact shadow ramp

    # 1. Soft floor contact shadow under headstock feet and front tray
    fill_rect(draw, 3, 30, 12, 30, sh[0])
    put_px(img, 3, 30, sh[1])
    put_px(img, 12, 30, sh[1])
    fill_rect(draw, 35, 30, 44, 30, sh[0])
    put_px(img, 35, 30, sh[1])
    put_px(img, 44, 30, sh[1])
    fill_rect(draw, 11, 29, 36, 29, sh[0])

    # 2. Horizontal black-iron lathe bed ways (y=17..19), leaving open air gap above bed (y=15..16)
    fill_rect(draw, 11, 17, 36, 17, fe[0])
    fill_rect(draw, 11, 18, 36, 18, fe[5])
    fill_rect(draw, 12, 18, 14, 18, fe[3])
    fill_rect(draw, 33, 18, 35, 18, fe[3])
    for gx in (17, 21, 25, 31):
        put_px(img, gx, 18, fe[6])
    fill_rect(draw, 11, 19, 36, 19, fe[2])

    # Compact low tool-rest post on right bed way under rounded stone section (x=28..30, y=16..18)
    fill_rect(draw, 27, 16, 30, 18, fe[0])
    put_px(img, 28, 16, br[4])
    put_px(img, 29, 16, fe[5])
    put_px(img, 28, 17, fe[4])
    put_px(img, 29, 17, fe[3])

    # 3. Left & Right Black Iron Headstocks (towers holding the stone blank horizontally)
    def draw_headstock(x0, x1, is_left):
        # Main block silhouette (y=3..29)
        fill_rect(draw, x0, 3, x1, 29, fe[0])

        # 3/4 Top plane (y=4..8: ~28% of headstock tower height)
        fill_rect(draw, x0 + 1, 4, x1 - 1, 7, fe[4])
        fill_rect(draw, x0 + 1, 4, x1 - 2, 4, fe[5])
        fill_rect(draw, x0 + 1, 4, x0 + 1, 7, fe[5])
        put_px(img, x0 + 1, 4, fe[6])
        put_px(img, x0 + 2, 4, fe[6])

        # Raised spindle bearing cap on top plane
        fill_rect(draw, x0 + 3, 5, x1 - 3, 5, fe[6] if is_left else fe[5])
        fill_rect(draw, x0 + 3, 6, x1 - 3, 6, fe[3])
        put_px(img, x0 + 2, 6, fe[2])
        put_px(img, x1 - 2, 6, fe[2])

        # Crisp front-top horizontal corner ridge at y=8
        fill_rect(draw, x0 + 1, 8, x1 - 1, 8, fe[5])
        put_px(img, x1 - 1, 8, fe[4])

        # Vertical front face (y=9..25)
        fill_rect(draw, x0 + 1, 9, x1 - 1, 25, fe[2])
        fill_rect(draw, x0 + 1, 9, x0 + 1, 24, fe[3])
        fill_rect(draw, x1 - 1, 9, x1 - 1, 25, fe[1])

        # Recessed cast-iron housing panel with corner rivets
        fill_rect(draw, x0 + 2, 11, x1 - 2, 17, fe[1])
        fill_rect(draw, x0 + 2, 11, x1 - 2, 11, fe[0])
        fill_rect(draw, x0 + 2, 17, x1 - 2, 17, fe[3])
        put_px(img, x0 + 2, 10, fe[4])
        put_px(img, x1 - 2, 10, fe[4])
        put_px(img, x0 + 2, 18, fe[4])
        put_px(img, x1 - 2, 18, fe[4])

        # Flared heavy cast-iron base foot (y=26..29)
        fx0 = x0 - 1 if is_left else x0
        fx1 = x1 if is_left else x1 + 1
        fill_rect(draw, fx0, 26, fx1, 29, fe[0])
        fill_rect(draw, fx0 + 1, 26, fx1 - 1, 26, fe[4])
        put_px(img, fx0 + 1, 26, fe[5])
        fill_rect(draw, fx0 + 1, 27, fx1 - 1, 27, fe[2])
        fill_rect(draw, fx0 + 1, 28, fx1 - 1, 28, fe[1])

    draw_headstock(3, 12, True)
    draw_headstock(35, 44, False)

    # Outer left drive spindle boss (x=1..2, y=7..13)
    fill_rect(draw, 1, 8, 2, 12, fe[0])
    put_px(img, 2, 7, fe[0])
    put_px(img, 2, 13, fe[0])
    put_px(img, 2, 8, fe[5])
    put_px(img, 2, 9, fe[4])
    put_px(img, 2, 10, fe[3])
    put_px(img, 2, 11, fe[2])
    put_px(img, 2, 12, fe[1])

    # Outer right handwheel rim (x=45..46, y=6..14)
    fill_rect(draw, 45, 6, 45, 14, fe[0])
    fill_rect(draw, 46, 7, 46, 13, fe[0])
    put_px(img, 45, 7, fe[5])
    put_px(img, 45, 8, fe[5])
    put_px(img, 45, 9, fe[3])
    put_px(img, 45, 10, fe[4])
    put_px(img, 45, 11, fe[2])
    put_px(img, 45, 12, fe[1])
    put_px(img, 45, 13, fe[1])

    # Inner black-iron clamping chucks gripping both ends of the red stone blank
    # Left chuck (x=12..13, y=5..15)
    fill_rect(draw, 12, 5, 13, 15, fe[0])
    fill_rect(draw, 12, 6, 13, 7, fe[5])
    put_px(img, 12, 8, fe[3])
    put_px(img, 13, 8, fe[2])
    fill_rect(draw, 12, 9, 13, 10, fe[4])
    fill_rect(draw, 12, 11, 13, 12, fe[2])
    fill_rect(draw, 12, 13, 13, 14, fe[1])

    # Right chuck (x=34..35, y=6..14)
    fill_rect(draw, 34, 6, 35, 14, fe[0])
    fill_rect(draw, 34, 7, 35, 8, fe[5])
    fill_rect(draw, 34, 9, 35, 10, fe[3])
    fill_rect(draw, 34, 11, 35, 12, fe[2])
    fill_rect(draw, 34, 13, 35, 13, fe[1])

    # 4. Front Chip Tray (x=9..38, y=19..28) with open 3/4 trough full of pink stone chips
    fill_rect(draw, 9, 19, 38, 28, fe[0])
    # Left & right tray side rims
    fill_rect(draw, 10, 20, 10, 25, fe[4])
    put_px(img, 10, 20, fe[5])
    fill_rect(draw, 37, 20, 37, 25, fe[3])
    # Open tray floor interior (x=11..36, y=20..24)
    fill_rect(draw, 11, 20, 36, 21, fe[1])
    fill_rect(draw, 11, 22, 36, 24, fe[2])
    # Front horizontal rim lip at y=25 & vertical front tray face y=26..27
    fill_rect(draw, 10, 25, 37, 25, fe[5])
    fill_rect(draw, 11, 25, 17, 25, fe[6])
    fill_rect(draw, 33, 25, 37, 25, fe[4])
    fill_rect(draw, 10, 26, 37, 26, fe[3])
    fill_rect(draw, 10, 27, 37, 27, fe[1])
    for rx in (14, 24, 33):
        put_px(img, rx, 26, fe[5])

    # Pink stone chips piled inside the open front tray (x=12..35, y=19..24)
    # Base shaded chip bed
    chip_bed = [
        (13, 23, pk[1]), (14, 22, pk[2]), (14, 23, pk[3]), (15, 23, pk[1]),
        (16, 23, pk[0]), (17, 22, pk[2]), (17, 23, pk[4]), (18, 23, pk[1]),
        (18, 24, pk[2]), (19, 22, pk[1]), (19, 23, pk[3]), (19, 24, pk[1]),
    ]
    for cx, cy, cc in chip_bed:
        put_px(img, cx, cy, cc)

    # Main mound of freshly turned pink chips below the cutting shoulder & rounded blank (x=20..35)
    fill_rect(draw, 20, 21, 34, 24, pk[1])
    fill_rect(draw, 21, 20, 32, 23, pk[2])
    fill_rect(draw, 23, 19, 29, 20, pk[2])
    # Sculpted individual faceted pink chips with dark crevices and bright top-left highlights
    chip_pixels = [
        # Dark chip crevices
        (20, 21, pk[0]), (22, 20, pk[0]), (26, 19, pk[0]), (30, 20, pk[0]),
        (24, 22, pk[0]), (28, 22, pk[0]), (32, 22, pk[0]), (21, 24, pk[0]),
        (26, 24, pk[0]), (31, 24, pk[0]), (35, 23, pk[0]),
        # Mid-pink & bright pink angular chips
        (20, 22, pk[3]), (21, 22, pk[4]), (21, 23, pk[3]), (22, 23, pk[2]),
        (23, 20, pk[4]), (24, 19, pk[5]), (24, 20, pk[4]), (25, 19, pk[4]),
        (25, 20, pk[3]), (23, 21, pk[5]), (24, 21, pk[3]), (25, 21, pk[2]),
        (27, 19, pk[4]), (27, 20, pk[5]), (28, 19, pk[3]), (28, 20, pk[4]),
        (29, 20, pk[2]), (26, 21, pk[4]), (27, 21, pk[3]), (28, 21, pk[2]),
        (29, 21, pk[4]), (30, 21, pk[5]), (31, 21, pk[3]), (32, 21, pk[2]),
        (22, 22, pk[4]), (23, 22, pk[3]), (25, 22, pk[4]), (26, 22, pk[5]),
        (27, 22, pk[3]), (29, 22, pk[3]), (30, 22, pk[4]), (31, 22, pk[2]),
        (33, 22, pk[4]), (34, 22, pk[3]), (35, 22, pk[2]),
        (23, 23, pk[4]), (24, 23, pk[3]), (25, 23, pk[2]), (27, 23, pk[4]),
        (28, 23, pk[3]), (29, 23, pk[2]), (30, 23, pk[3]), (31, 23, pk[4]),
        (32, 23, pk[3]), (33, 23, pk[2]), (34, 23, pk[1]),
        (22, 24, pk[3]), (23, 24, pk[2]), (25, 24, pk[3]), (27, 24, pk[2]),
        (28, 24, pk[4]), (29, 24, pk[3]), (30, 24, pk[1]), (32, 24, pk[3]),
        (33, 24, pk[2]),
    ]
    for cx, cy, cc in chip_pixels:
        put_px(img, cx, cy, cc)

    # 5. Horizontal Red Stone Blank (x=14..33) suspended above the bed
    # 5A. Square Uncut Shoulder on left half (x=14..22, y=4..15; y=16 is open gap above y=17 bed!)
    fill_rect(draw, 14, 4, 22, 15, st[0])
    # Flat horizontal top plane (y=5..8)
    fill_rect(draw, 14, 5, 21, 5, st[6])
    put_px(img, 20, 5, st[5])
    put_px(img, 21, 5, st[5])
    fill_rect(draw, 14, 6, 21, 7, st[5])
    # Rough uncut stone grain on top plane
    for sx, sy, sc in [(16, 6, st[4]), (19, 6, st[4]), (15, 7, st[6]), (18, 7, st[4]), (21, 7, st[4])]:
        put_px(img, sx, sy, sc)
    # Crisp 90-degree front-top square edge at y=8
    fill_rect(draw, 14, 8, 20, 8, st[6])
    put_px(img, 21, 8, st[5])

    # Flat vertical front face of square uncut shoulder (y=9..14)
    fill_rect(draw, 14, 9, 21, 10, st[3])
    fill_rect(draw, 14, 11, 21, 12, st[2])
    fill_rect(draw, 14, 13, 21, 14, st[1])
    # Chisel texture flecks on vertical stone shoulder
    for sx, sy, sc in [
        (15, 9, st[4]), (18, 9, st[4]), (20, 10, st[2]), (16, 10, st[4]),
        (15, 11, st[3]), (19, 11, st[3]), (17, 12, st[1]), (20, 12, st[3]),
        (16, 13, st[2]),
    ]:
        put_px(img, sx, sy, sc)
    # Exposed right vertical shoulder step at x=22
    put_px(img, 22, 5, st[1])
    put_px(img, 22, 6, st[2])
    put_px(img, 22, 7, st[2])
    put_px(img, 22, 8, st[3])
    put_px(img, 22, 9, st[2])
    put_px(img, 22, 10, st[1])
    put_px(img, 22, 11, st[1])
    put_px(img, 22, 12, st[1])
    put_px(img, 22, 13, st[0])
    put_px(img, 22, 14, st[0])

    # 5B. Partly Rounded Turned Cylindrical Section on right half (x=23..33, y=6..14; y=15..16 open gap!)
    cyl_rows = [
        (6, st[0], st[0], st[0]),
        (7, st[2], st[3], st[4]),
        (8, st[4], st[5], st[6]),
        (9, st[3], st[4], st[5]),
        (10, st[2], st[3], st[4]),
        (11, st[2], st[2], st[3]),
        (12, st[1], st[1], st[2]),
        (13, st[1], st[1], st[1]),
        (14, st[0], st[0], st[0]),
    ]
    for y, c_step_shadow, c_groove, c_smooth in cyl_rows:
        for x in range(23, 34):
            if x == 23:
                put_px(img, x, y, c_step_shadow)
            elif x in (26, 29, 32):
                put_px(img, x, y, c_groove)
            else:
                put_px(img, x, y, c_smooth)

    # Freshly chipped pink/light dust glint right at the active turning shoulder seam
    put_px(img, 23, 8, pk[4])
    put_px(img, 28, 13, pk[3])

    return img


def _gear_2d_info(x, y, cx, cy, r_out, r_root, num_teeth, phase):
    gx = x - cx
    gy = (y - cy) * 2.0
    r = math.hypot(gx, gy)
    ang = math.atan2(gy, gx)
    u = ((ang - phase) * num_teeth / (2.0 * math.pi)) % 1.0

    # Crisp spur-gear tooth profile: broad top land, angled flanks, deep root gullet
    if u < 0.40:
        r_lim = r_out
    elif u < 0.50:
        t = (u - 0.40) / 0.10
        r_lim = r_out + (r_root - r_out) * t
    elif u < 0.90:
        r_lim = r_root
    else:
        t = (u - 0.90) / 0.10
        r_lim = r_root + (r_out - r_root) * t

    return (r <= r_lim), r, gx, gy, u


def _render_single_gear(img, cx, cy, phase, thickness, has_square_bore, bz, sh):
    w, h = img.size
    r_out = 11.35
    r_root = 8.05
    num_teeth = 12

    top_mask = set()
    info_map = {}

    for y in range(h):
        for x in range(w):
            inside, r, gx, gy, u = _gear_2d_info(x, y, cx, cy, r_out, r_root, num_teeth, phase)
            if inside:
                top_mask.add((x, y))
                info_map[(x, y)] = (r, gx, gy, u)

    wall_map = {}  # (x, y) -> y_rim (front-most rim pixel directly above)
    for y in range(h):
        for x in range(w):
            if (x, y) in top_mask:
                continue
            for k in range(1, thickness + 1):
                if (x, y - k) in top_mask:
                    wall_map[(x, y)] = y - k
                    break

    gear_all = top_mask | set(wall_map.keys())

    # Cast 1px contact/drop shadow onto whatever lies directly beneath this gear
    px = img.load()
    for (x, y) in gear_all:
        for sx, sy in ((x, y + 1), (x + 1, y + 1)):
            if 0 <= sx < w and 0 <= sy < h and (sx, sy) not in gear_all:
                if px[sx, sy][3] == 255:
                    # Darken underlying bronze gear top surface
                    put_px(img, sx, sy, bz[1] if sx > x else bz[0])

    # Render Top Plane and Extruded Vertical Tooth/Gullet Walls
    for (x, y) in gear_all:
        # Material-colored outer silhouette outline (cha[0])
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in gear_all:
                is_outline = True
                break
        if is_outline:
            put_px(img, x, y, bz[0])
            continue

        if (x, y) in top_mask:
            r, gx, gy, u = info_map[(x, y)]
            is_front_bevel = (x, y + 1) not in top_mask

            if is_front_bevel:
                # Crisp bright bevel along front edge of top face
                if r >= r_root + 1.1:
                    c = bz[7] if gx <= 3.0 else bz[6]
                else:
                    c = bz[6] if gx <= 0.0 else bz[5]
            else:
                # Directional top-left lighting across flat bronze gear face
                light = -gx * 0.55 - (y - cy) * 1.15
                if light > 4.2:
                    c = bz[6]
                elif light > -2.2:
                    c = bz[5]
                else:
                    c = bz[4]

                # Subtle specular sheen on top-left web
                if -7.0 <= gx <= -2.5 and -3.5 <= (y - cy) <= -1.0 and r < r_root - 0.6:
                    c = bz[7] if (x + y) % 2 == 0 else bz[6]

                # Raised central hub collar bevel on top gear around the square bore
                if has_square_bore and 4.4 <= r <= 5.8:
                    c = bz[6] if (gx + (y - cy) * 2.0) < 0 else bz[4]

            put_px(img, x, y, c)
        else:
            # Vertical extruded front/side tooth & deep gullet walls
            y_rim = wall_map[(x, y)]
            r_rim, gx, gy_rim, u = info_map[(x, y_rim)]

            if gy_rim > -1.0:
                # Front-facing arc: highlight protruding teeth, plunge gullets into deep shadow
                if 0.40 <= u < 0.52:
                    # Left-facing tooth flank catching top-left light
                    c = bz[6] if gx < 2.0 else bz[5]
                elif u < 0.40:
                    # Protruding vertical tooth crest face
                    if u >= 0.27:
                        c = bz[5] if gx <= 4.0 else bz[4]
                    elif u >= 0.13:
                        c = bz[4] if gx <= 4.0 else bz[3]
                    else:
                        c = bz[3] if gx <= 4.0 else bz[2]
                elif u >= 0.88:
                    # Right-facing tooth flank turned away from light
                    c = bz[2] if gx < 0.0 else bz[1]
                else:
                    # Deep recessed gullet between alternating teeth
                    c = bz[0] if u < 0.66 else (bz[1] if gx >= -2.0 else bz[2])
            else:
                # Far left / far right outer side teeth
                if gx < 0:
                    c = bz[5] if r_rim >= r_root + 1.0 else bz[2]
                else:
                    c = bz[2] if r_rim >= r_root + 1.0 else bz[1]

            put_px(img, x, y, c)

    # Cut sharp 3D square bore into center of Top Gear
    if has_square_bore:
        bx0, bx1 = int(round(cx)) - 3, int(round(cx)) + 3  # x = 10..16
        by0, by1 = int(round(cy)) - 2, int(round(cy)) + 2  # y = 5..9

        # Sharp dark top & left cut edges
        for x in range(bx0, bx1):
            put_px(img, x, by0, bz[0])
        put_px(img, bx1, by0, bz[4])
        for y in range(by0, by1):
            put_px(img, bx0, y, bz[0])
        put_px(img, bx0, by1, bz[4])

        # Bright light-catching bottom & right rim edges of the square hole
        for x in range(bx0 + 1, bx1):
            put_px(img, x, by1, bz[7])
        put_px(img, bx1, by1, bz[6])
        for y in range(by0 + 1, by1):
            put_px(img, bx1, y, bz[7])

        # Inner vertical walls & deep dark square bore shaft (x=11..15, y=6..8)
        for x in range(bx0 + 1, bx1 - 1):
            put_px(img, x, by0 + 1, bz[2])
            put_px(img, x, by0 + 2, bz[1])
            put_px(img, x, by0 + 3, bz[0])
        put_px(img, bx0 + 1, by0 + 1, bz[1])
        put_px(img, bx0 + 1, by0 + 2, bz[0])
        # Inner east vertical bore wall catching diagonal top-left light
        put_px(img, bx1 - 1, by0 + 1, bz[4])
        put_px(img, bx1 - 1, by0 + 2, bz[3])
        put_px(img, bx1 - 1, by0 + 3, bz[0])

    return gear_all


def draw_gear_blanks():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    bz = PAL["cha"]      # Rich 8-shade antique bronze ramp
    sh = PAL["ink"]      # Opaque contact shadow ramp

    # Phase angles calibrated so protruding teeth & deep gullets strictly alternate down the 3 offset gears
    pitch = (2.0 * math.pi) / 12.0
    phase_top = (math.pi / 2.0) - 0.20 * pitch     # Teeth at x ~ 7, 13, 19; Gullets at x ~ 10, 16, 22
    phase_mid = 1.703 - 0.20 * pitch               # Teeth at x ~ 10, 16, 22; Gullets at x ~ 13, 19
    phase_bot = 1.641 - 0.20 * pitch               # Teeth at x ~ 8, 13, 19; Gullets at x ~ 10, 16, 22

    # Pre-compute bottom gear footprint to lay down floor contact shadow first
    r_out, r_root = 11.35, 8.05
    cx1, cy1, t1 = 14.0, 19.0, 5
    bot_foot = set()
    for y in range(32):
        for x in range(32):
            inside, _, _, _, _ = _gear_2d_info(x, y, cx1, cy1, r_out, r_root, 12, phase_bot)
            if inside:
                for k in range(0, t1 + 1):
                    if y + k < 32:
                        bot_foot.add((x, y + k))

    for (x, y) in bot_foot:
        if y + 1 < 32 and (x, y + 1) not in bot_foot:
            put_px(img, x, y + 1, sh[0])
        if x + 1 < 32 and y + 1 < 32 and (x + 1, y + 1) not in bot_foot:
            if img.getpixel((x + 1, y + 1))[3] == 0:
                put_px(img, x + 1, y + 1, sh[1])

    # Draw Bottom, Middle (offset right), and Top (offset left, exposing square bore) bronze gears
    _render_single_gear(img, cx=14.0, cy=19.0, phase=phase_bot, thickness=5, has_square_bore=False, bz=bz, sh=sh)
    _render_single_gear(img, cx=17.5, cy=13.0, phase=phase_mid, thickness=5, has_square_bore=False, bz=bz, sh=sh)
    _render_single_gear(img, cx=13.0, cy=7.5, phase=phase_top, thickness=5, has_square_bore=True, bz=bz, sh=sh)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-auger-bit", (48, 16), draw_auger_bit()),
        ("fa-dwarven-stone-lathe", (48, 32), draw_stone_lathe()),
        ("fa-dwarven-gear-blanks", (32, 32), draw_gear_blanks()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()