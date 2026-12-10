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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, col)


def fill_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
) -> None:
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        dy = (y - cy) / ry
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_scroll_armchair() -> Image.Image:
    """32x32 barrel armchair cut low across front, plum cushion, upright book inside rear staves."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    steel = PAL["steel"]
    pink = PAL["pink"]
    rooftile = PAL["rooftile"]
    teal = PAL["teal"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the barrel base
    fill_ellipse(img, 15.5, 27.6, 11.4, 3.0, pavement[0])
    fill_ellipse(img, 15.5, 27.3, 9.8, 2.3, asphalt[0])

    # Helper curves for barrel geometry
    cx = 15.5

    def back_top_y(x: int) -> int:
        u = (x - cx) / 11.5
        return int(round(2.0 + 7.2 * (u * u)))

    def front_cut_y(x: int) -> int:
        u = (x - cx) / 11.5
        return int(round(20.0 - 10.5 * (u * u)))

    def bottom_y(x: int) -> int:
        u = (x - cx) / 11.0
        return int(round(28.0 - 3.6 * (u * u)))

    def x_bounds_at_y(y: int) -> tuple[int, int]:
        # Barrel bilge profile: widest around y=15..16
        t = (y - 15.5) / 13.5
        half_w = 11.7 - 2.2 * (t * t)
        return int(round(cx - half_w)), int(round(cx + half_w))

    # 2. Rear taller barrel staves & concave interior wall
    stave_seams_inner = {8, 11, 14, 17, 20, 23}
    for x in range(4, 28):
        yt = back_top_y(x)
        yb = min(21, bottom_y(x))
        if yt >= yb:
            continue
        # Top outline of rear stave arch
        put_px(img, x, yt, wood[0])
        # Top thickness plane of rear barrel wall (2px thick)
        if x in stave_seams_inner:
            put_px(img, x, yt + 1, wood[2])
            put_px(img, x, yt + 2, wood[0])
        else:
            rim_col = wood[6] if x < 14 else (wood[5] if x < 21 else wood[4])
            put_px(img, x, yt + 1, rim_col)
            put_px(img, x, yt + 2, wood[4] if x < 19 else wood[3])

        # Concave interior shading: left inner wall is shaded, right inner wall catches top-left light
        for y in range(yt + 3, yb + 1):
            xl, xr = x_bounds_at_y(y)
            if x < xl or x > xr:
                continue
            if x == xl or x == xr:
                put_px(img, x, y, wood[0])
                continue
            if x in stave_seams_inner:
                put_px(img, x, y, wood[0] if x < 15 else wood[1])
            else:
                if x <= 9:
                    col = wood[1]
                elif x <= 13:
                    col = wood[2] if (y + x) % 5 != 0 else wood[1]
                elif x <= 17:
                    col = wood[2] if y > yt + 7 else wood[3]
                elif x <= 22:
                    col = wood[4] if y < yt + 8 else wood[3]
                else:
                    col = wood[5] if y < yt + 7 else wood[4]
                # Subtle highlight adjacent to stave seam on lit right side
                if (x - 1) in stave_seams_inner and x >= 18 and y < yt + 9:
                    col = wood[5]
                put_px(img, x, y, col)

    # 3. Single upright hardcover book tucked inside the taller rear staves (x=9..15, y=5..15)
    # Rear staves above x=9..15 sit at y=2..4, so the book sits cleanly inside the taller backrest.
    draw = ImageDraw.Draw(img)
    # Book outer outline
    draw.rectangle([9, 6, 15, 14], fill=teal[0])
    hline(img, 10, 15, 5, teal[0])
    put_px(img, 16, 6, teal[0])
    vline(img, 16, 6, 14, teal[0])

    # Book 3/4 top plane: cream pages framed by teal boards
    hline(img, 10, 14, 5, teal[3])
    hline(img, 11, 14, 6, cream[6])
    put_px(img, 10, 6, cream[5])
    put_px(img, 15, 6, cream[4])

    # Book rounded spine on left (x=10..11, y=7..14) facing top-left light
    vline(img, 10, 7, 14, teal[3])
    vline(img, 11, 7, 14, teal[2])
    # Gold spine bands
    hline(img, 10, 11, 8, yellow[4])
    put_px(img, 10, 8, yellow[5])
    hline(img, 10, 11, 11, yellow[3])
    put_px(img, 10, 11, yellow[4])

    # Book front cover face (x=12..15, y=7..14)
    for bx in range(12, 16):
        for by in range(7, 15):
            c = teal[3] if (bx + by < 21) else (teal[2] if by < 12 else teal[1])
            put_px(img, bx, by, c)
    # Small gold cover emblem
    put_px(img, 13, 9, yellow[4])
    put_px(img, 14, 9, yellow[3])
    put_px(img, 13, 10, yellow[3])
    put_px(img, 14, 10, yellow[2])

    # 4. Plush plum seat cushion (x=7..24, y=12..20)
    # Back-to-front cushion mass
    fill_ellipse(img, 15.5, 16.0, 9.2, 4.3, pink[0])
    for y in range(12, 21):
        for x in range(7, 25):
            dx = (x - 15.5) / 9.0
            dy = (y - 16.0) / 4.1
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            if d2 > 0.80:
                put_px(img, x, y, pink[0])
            else:
                # Top plane of cushion (y=13..17) vs plump front bolster (y=18..19)
                if y <= 13:
                    col = pink[2] if x < 16 else rooftile[1]
                elif y <= 17:
                    if x <= 12 and y <= 16:
                        col = pink[3]
                    elif x <= 18:
                        col = pink[2]
                    elif x <= 21:
                        col = pink[1]
                    else:
                        col = rooftile[1]
                else:
                    # Front rounded cushion roll above low barrel cut
                    if y == 18:
                        col = pink[3] if x < 14 else (pink[2] if x < 19 else pink[1])
                    else:
                        col = pink[1] if x < 16 else rooftile[1]
                put_px(img, x, y, col)

    # Velvety top-left highlight & two tufted cushion buttons
    hline(img, 9, 12, 14, pink[3])
    put_px(img, 10, 14, pink[4])
    put_px(img, 11, 14, pink[4])
    # Button 1
    put_px(img, 12, 15, pink[0])
    put_px(img, 13, 16, pink[3])
    # Button 2
    put_px(img, 19, 15, pink[0])
    put_px(img, 20, 15, pink[2])

    # 5. Exterior front-cut barrel staves & curved side armrests
    stave_seams_outer = {7, 10, 13, 16, 19, 22, 25}
    for y in range(9, 29):
        xl, xr = x_bounds_at_y(y)
        for x in range(xl, xr + 1):
            y_cut = front_cut_y(x)
            yb = bottom_y(x)
            if y < y_cut or y > yb:
                continue

            # Let the plump center of the plum cushion bulge slightly at y=19..20
            if 10 <= x <= 21 and y == y_cut and y <= 20:
                put_px(img, x, y, pink[0])
                continue

            # Outer boundary outline of the barrel
            if x == xl or x == xr or y == yb:
                put_px(img, x, y, wood[0])
                continue

            # Cutaway scrolled armrest & low front wood rim (2px bevel)
            if y == y_cut:
                put_px(img, x, y, wood[0])
                continue
            if y == y_cut + 1:
                rim_c = wood[6] if x < 11 else (wood[5] if x < 19 else wood[4])
                put_px(img, x, y, wood[2] if x in stave_seams_outer else rim_c)
                continue
            if (x <= 8 or x >= 23) and y == y_cut + 2:
                rim_c2 = wood[5] if x < 16 else wood[3]
                put_px(img, x, y, wood[1] if x in stave_seams_outer else rim_c2)
                continue

            # Convex exterior cylinder shading (top-left light: bright left, dark right)
            if x in stave_seams_outer:
                put_px(img, x, y, wood[1] if x < 16 else wood[0])
            else:
                if x <= 6:
                    col = wood[3]
                elif x <= 11:
                    col = wood[5] if y < yb - 2 else wood[4]
                elif x <= 16:
                    col = wood[4] if y < yb - 2 else wood[3]
                elif x <= 21:
                    col = wood[3] if y < yb - 2 else wood[2]
                else:
                    col = wood[2] if y < yb - 3 else wood[1]
                # Edge highlight beside exterior stave grooves on lit left side
                if (x - 1) in stave_seams_outer and 8 <= x <= 17 and y < yb - 2:
                    col = wood[5]
                put_px(img, x, y, col)

    # Inner armrest outline wrapping beside the cushion on left and right
    for x in range(6, 10):
        yc = front_cut_y(x)
        put_px(img, x + 1, yc + 2, wood[0])
    for x in range(22, 26):
        yc = front_cut_y(x)
        put_px(img, x - 1, yc + 2, wood[0])

    # 6. Iron barrel hoops with rivets
    # Lower continuous hoop across front & sides
    for x in range(5, 27):
        u = (x - cx) / 11.0
        yh = int(round(25.0 - 3.3 * (u * u)))
        yb = bottom_y(x)
        if yh >= yb:
            continue
        if x == 5 or x == 26:
            put_px(img, x, yh - 1, steel[0])
            put_px(img, x, yh, steel[0])
        else:
            top_band = steel[4] if x < 12 else (steel[3] if x < 17 else (steel[2] if x < 22 else steel[1]))
            bot_band = steel[2] if x < 13 else (steel[1] if x < 20 else steel[0])
            put_px(img, x, yh - 1, top_band)
            put_px(img, x, yh, bot_band)
            put_px(img, x, yh + 1, steel[0])
    # Rivets on lower hoop
    for rx, rcol in [(9, steel[5]), (15, steel[4]), (21, steel[3])]:
        u = (rx - cx) / 11.0
        yh = int(round(25.0 - 3.3 * (u * u)))
        put_px(img, rx, yh - 1, rcol)

    # Upper side hoops terminating with rivets before the cutaway arms
    for x in range(3, 8):
        yh = 14 + (1 if x >= 6 else 0)
        if x == 3 or x == 7:
            put_px(img, x, yh, steel[0])
            put_px(img, x, yh + 1, steel[0])
        else:
            put_px(img, x, yh - 1, steel[0])
            put_px(img, x, yh, steel[4] if x < 6 else steel[5])
            put_px(img, x, yh + 1, steel[2])
            put_px(img, x, yh + 2, steel[0])
    for x in range(24, 29):
        yh = 14 + (1 if x <= 25 else 0)
        if x == 24 or x == 28:
            put_px(img, x, yh, steel[0])
            put_px(img, x, yh + 1, steel[0])
        else:
            put_px(img, x, yh - 1, steel[0])
            put_px(img, x, yh, steel[3] if x == 25 else steel[2])
            put_px(img, x, yh + 1, steel[1])
            put_px(img, x, yh + 2, steel[0])

    return img


def draw_shell_lamp() -> Image.Image:
    """32x48 bronze floor lamp with heavy oval foot, bent neck, downward amber shell shade."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    bronze = PAL["straw"]
    amber = PAL["orange"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath heavy oval foot
    fill_ellipse(img, 14.0, 42.2, 10.8, 3.8, pavement[0])
    fill_ellipse(img, 13.8, 41.8, 9.5, 3.1, asphalt[0])

    # 2. Heavy oval bronze foot (x=4..24, y=35..44)
    # Front vertical skirt for weighty 3D thickness (y=39..44)
    for dy_off in range(3, -1, -1):
        fill_ellipse(img, 14.0, 39.2 + dy_off, 9.8, 3.8, bronze[0])
    for y in range(39, 45):
        for x in range(4, 25):
            # Keep 1px outline around bottom & sides
            dx = (x - 14.0) / 9.8
            dy = (y - 42.2) / 3.8
            in_bot = (dx * dx + dy * dy) <= 1.0
            dx_in = (x - 14.0) / 8.8
            dy_in = (y - 41.9) / 3.0
            if in_bot and (dx_in * dx_in + dy_in * dy_in) <= 1.0 and y < 44:
                if x <= 9:
                    c = bronze[3]
                elif x <= 12:
                    c = bronze[4]
                elif x <= 17:
                    c = bronze[2]
                else:
                    c = bronze[1]
                put_px(img, x, y, c)

    # 3/4 oval top plane of heavy foot (cx=14.0, cy=39.0)
    fill_ellipse(img, 14.0, 39.0, 9.8, 3.8, bronze[0])
    for y in range(35, 43):
        for x in range(4, 25):
            dx = (x - 14.0) / 8.8
            dy = (y - 39.0) / 3.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.72:
                    # Beveled rim highlight on top-left, darker bevel on bottom-right
                    c = bronze[4] if (x + y < 53) else bronze[1]
                elif 0.45 < d2 <= 0.72:
                    # Recessed decorative ring
                    c = bronze[2] if (x + y < 53) else bronze[1]
                else:
                    c = bronze[3] if x < 15 else bronze[2]
                put_px(img, x, y, c)
    # Specular glint on top-left rim of oval foot
    hline(img, 8, 11, 36, bronze[5])
    # Warm amber bounce-light reflection on right side of bronze foot under the lamp shade
    put_px(img, 18, 39, bronze[4])
    put_px(img, 19, 39, bronze[4])
    put_px(img, 20, 39, bronze[3])

    # Stepped inner mounting plinth offset slightly back-left (cx=10.5, cy=38.2)
    fill_ellipse(img, 10.5, 38.2, 4.3, 2.0, bronze[0])
    fill_ellipse(img, 10.5, 38.0, 3.4, 1.3, bronze[3])
    put_px(img, 9, 37, bronze[5])
    put_px(img, 10, 37, bronze[4])

    # Turned base collar (x=8..13, y=34..36)
    for y in range(34, 37):
        hline(img, 8, 13, y, bronze[0])
    hline(img, 9, 12, 35, bronze[2])
    put_px(img, 9, 35, bronze[4])
    put_px(img, 10, 35, bronze[5])
    hline(img, 9, 12, 36, bronze[1])
    put_px(img, 9, 36, bronze[3])

    # 3. Vertical bronze column shaft (x=9..12, y=11..34)
    for y in range(11, 35):
        put_px(img, 9, y, bronze[0])
        put_px(img, 10, y, bronze[4] if y % 7 != 0 else bronze[5])
        put_px(img, 11, y, bronze[2])
        put_px(img, 12, y, bronze[0])

    # Turned decorative rings/knops along column
    for ky in (24, 13):
        hline(img, 8, 13, ky - 1, bronze[0])
        hline(img, 8, 13, ky, bronze[0])
        hline(img, 8, 13, ky + 1, bronze[0])
        put_px(img, 9, ky, bronze[5])
        put_px(img, 10, ky, bronze[4])
        put_px(img, 11, ky, bronze[2])
        put_px(img, 12, ky, bronze[1])

    # 4. Sweeping bent bronze gooseneck (cubic Bezier from (10.5, 11.5) over apex to (21.0, 7.0))
    def bezier(t: float) -> tuple[float, float]:
        p0 = (10.5, 11.5)
        p1 = (10.5, 1.5)
        p2 = (20.5, 1.2)
        p3 = (21.0, 7.2)
        u = 1.0 - t
        bx = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
        by = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
        return bx, by

    steps = 120
    # Pass 1: dark bronze outline
    for i in range(steps + 1):
        bx, by = bezier(i / steps)
        fill_ellipse(img, bx, by, 1.95, 1.95, bronze[0])
    # Pass 2: mid-shadow bronze body
    for i in range(steps + 1):
        bx, by = bezier(i / steps)
        fill_ellipse(img, bx, by, 1.05, 1.05, bronze[2])
    # Pass 3: top-left metallic highlight along outer/upper bend
    for i in range(steps + 1):
        t = i / steps
        bx, by = bezier(t)
        put_px(img, int(round(bx - 0.5)), int(round(by - 0.5)), bronze[4])
        if 0.25 <= t <= 0.62:
            put_px(img, int(round(bx - 0.4)), int(round(by - 0.8)), bronze[5])

    # Clean seam where gooseneck joins vertical shaft above knop at y=11..12
    put_px(img, 10, 11, bronze[4])
    put_px(img, 11, 11, bronze[2])

    # 5. Downward-facing amber shell shade with scalloped lip (x=13..29, y=8..22)
    # Centered around x=21 with 5 distinct rounded scallops along bottom lip
    top_profile = {
        13: 16,
        14: 14,
        15: 12,
        16: 11,
        17: 10,
        18: 9,
        19: 9,
        20: 8,
        21: 8,
        22: 8,
        23: 9,
        24: 9,
        25: 10,
        26: 11,
        27: 12,
        28: 14,
        29: 16,
    }
    lip_profile = {
        13: 18,
        14: 20,
        15: 20,
        16: 18,  # scallop notch 1
        17: 21,
        18: 21,
        19: 19,  # scallop notch 2
        20: 21,
        21: 22,
        22: 21,
        23: 19,  # scallop notch 3
        24: 21,
        25: 21,
        26: 18,  # scallop notch 4
        27: 20,
        28: 20,
        29: 18,
    }

    # Fill shell body with 3D dome shading & translucent warm center glow
    for x in range(13, 30):
        yt = top_profile[x]
        yb = lip_profile[x]
        for y in range(yt, yb + 1):
            if x in (13, 29) or y == yt or y == yb:
                put_px(img, x, y, amber[0])
                continue
            # Ensure continuous 1px dark outline along steep side shoulders & scallop notches
            prev_t, next_t = top_profile[x - 1], top_profile[x + 1]
            prev_b, next_b = lip_profile[x - 1], lip_profile[x + 1]
            if y < prev_t or y < next_t or y > prev_b or y > next_b:
                put_px(img, x, y, amber[0])
                continue

            # Determine which of the 5 shell lobes (0..4 from left to right) pixel belongs to
            # Radiating from umbo (21.0, 8.0) to notches at (16,18), (19,19), (23,19), (26,18)
            dy_u = max(1.0, float(y - 8))
            rel_x = (x - 21.0) / (dy_u / 10.5)

            # Rib valley lines at rel_x ~ -5.0, -2.0, +2.0, +5.0
            is_groove = (
                abs(rel_x - (-5.0)) < 0.52
                or abs(rel_x - (-2.0)) < 0.48
                or abs(rel_x - 2.0) < 0.48
                or abs(rel_x - 5.0) < 0.52
            )

            if y == yb - 1:
                # Warm illuminated inner amber glass edge just above the scalloped lip
                if is_groove:
                    col = amber[2]
                elif x <= 22:
                    col = yellow[5] if 17 <= x <= 21 else yellow[4]
                else:
                    col = amber[5] if x <= 25 else amber[4]
            elif is_groove and y >= 10:
                col = amber[2] if x < 21 else amber[1]
            else:
                # Convex shell lobe shading with top-left light + internal bulb warmth
                if x <= 16:
                    col = amber[5] if y <= 16 else amber[4]
                elif x <= 19:
                    col = yellow[4] if (12 <= y <= 15 and x == 17) else (amber[5] if y <= 17 else amber[4])
                elif x <= 22:
                    col = amber[4] if y <= 16 else amber[3]
                elif x <= 25:
                    col = amber[3] if y <= 15 else amber[2]
                else:
                    col = amber[2] if y <= 16 else amber[1]
            put_px(img, x, y, col)

    # Glass specular highlight on upper-left shell dome
    put_px(img, 16, 13, yellow[5])
    put_px(img, 17, 12, yellow[5])
    put_px(img, 18, 11, yellow[4])

    # 6. Stepped bronze socket cap / fitter gripping apex of shell shade (x=19..23, y=6..9)
    hline(img, 19, 23, 7, bronze[0])
    hline(img, 19, 23, 8, bronze[0])
    hline(img, 20, 22, 6, bronze[0])
    hline(img, 20, 22, 9, bronze[0])
    put_px(img, 20, 7, bronze[5])
    put_px(img, 21, 7, bronze[3])
    put_px(img, 22, 7, bronze[2])
    put_px(img, 20, 8, bronze[4])
    put_px(img, 21, 8, bronze[2])
    put_px(img, 22, 8, bronze[1])

    return img


def draw_foldout_chart() -> Image.Image:
    """48x32 stiff navy star atlas in 4-panel zigzag, 4 large gold stars, red cover at near end."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    cream = PAL["cream"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # Vertices: 4 equal-width navy panels (x=1..11, 11..21, 21..31, 31..41) + near red cover (x=40..46)
    # V0(1,7) -> V1(11,3) [Panel 1: faces front-right, shaded]
    # V1(11,3) -> V2(21,9) [Panel 2: faces front-left, lit]
    # V2(21,9) -> V3(31,4) [Panel 3: faces front-right, shaded]
    # V3(31,4) -> V4(41,10) [Panel 4: faces front-left, lit, ends at near corner V4]
    # Near Red Cover wraps V4 spine (x=40..42, y=9..28) and angles back-right to V5(46,6..25)
    panels = [
        (1, 7, 11, 3, False),   # Panel 1 (shaded)
        (11, 3, 21, 9, True),   # Panel 2 (lit)
        (21, 9, 31, 4, False),  # Panel 3 (shaded)
        (31, 4, 41, 10, True),  # Panel 4 (lit)
    ]
    panel_h = 17  # vertical height of stiff chart boards

    def panel_top_y(x0: int, y0: int, x1: int, y1: int, x: int) -> int:
        t = (x - x0) / float(x1 - x0)
        return int(round(y0 + t * (y1 - y0)))

    # 1. Soft opaque contact shadow hugging the zigzag lower edges
    for x0, y0, x1, y1, _ in panels:
        for x in range(x0, x1 + 1):
            yb = panel_top_y(x0, y0, x1, y1, x) + panel_h
            put_px(img, x, yb + 1, asphalt[0])
            put_px(img, x, yb + 2, pavement[0])
            if x > 1:
                put_px(img, x - 1, yb + 1, pavement[0])
    # Contact shadow under near red cover (x=40..46)
    for x in range(40, 47):
        t = max(0.0, (x - 41.0) / 5.0)
        yb = int(round(28.0 - t * 3.0))
        put_px(img, x, yb + 1, asphalt[0])
        put_px(img, x, yb + 2, pavement[0])

    # 2. Draw the four stiff navy star-atlas panels
    for p_idx, (x0, y0, x1, y1, is_lit) in enumerate(panels):
        for x in range(x0, x1 + 1):
            yt = panel_top_y(x0, y0, x1, y1, x)
            yb = yt + panel_h

            # Top outline of stiff board
            put_px(img, x, yt, navy[0])
            # 2px stiff board top plane (cream pasteboard core edged with navy binding)
            put_px(img, x, yt + 1, cream[5] if is_lit else cream[3])
            put_px(img, x, yt + 2, navy[4] if is_lit else navy[2])
            # Bottom outline sitting on table
            put_px(img, x, yb, navy[0])

            # Vertical fold edges
            if x == x0 or x == x1:
                fold_col = navy[0]
                # Mountain folds (V2 at x=21) catch a crisp highlight ridge alongside the crease
                for y in range(yt + 1, yb):
                    put_px(img, x, y, fold_col)
                continue

            # Interior navy chart face
            for y in range(yt + 3, yb):
                if is_lit:
                    # Lit front-left facing panel (Panels 2 & 4)
                    if y == yt + 3 or x == x0 + 1:
                        col = navy[4]
                    elif (x - x0) + (y - yt) < 11:
                        col = navy[4]
                    elif y >= yb - 2 and x >= x1 - 3:
                        col = navy[2]
                    else:
                        col = navy[3]
                else:
                    # Shaded front-right facing panel (Panels 1 & 3)
                    if y == yt + 3 and x <= x0 + 4:
                        col = navy[3]
                    elif y >= yb - 3 or x >= x1 - 2:
                        col = navy[1]
                    else:
                        col = navy[2]
                put_px(img, x, y, col)

            # Subtle inset astronomical border line at top and bottom of chart plate
            if x0 + 2 <= x <= x1 - 2:
                put_px(img, x, yt + 4, navy[5] if is_lit else navy[3])
                put_px(img, x, yb - 2, navy[4] if is_lit else navy[3])

        # Faint celestial constellation dots & orbit ticks in panel corners
        cx = (x0 + x1) // 2  # Exact integer center: 6, 16, 26, 36
        cy_top_c = panel_top_y(x0, y0, x1, y1, cx)
        dot_col = navy[5] if is_lit else navy[4]
        put_px(img, cx - 3, cy_top_c + 6, dot_col)
        put_px(img, cx + 3, cy_top_c + 14, dot_col)
        if p_idx % 2 == 0:
            put_px(img, cx + 3, cy_top_c + 6, yellow[2])
        else:
            put_px(img, cx - 3, cy_top_c + 14, yellow[3])

        # 3. One large 8-pointed gold celestial star centered on each panel (7x9 px, skewed to panel)
        # Center of chart face vertically is yt(x) + 10
        for dx in range(-3, 4):
            sx = cx + dx
            s_yt = panel_top_y(x0, y0, x1, y1, sx)
            sy_mid = s_yt + 10
            for dy in range(-4, 5):
                adx, ady = abs(dx), abs(dy)
                in_cardinal = (dx == 0 and ady <= 4) or (dy == 0 and adx <= 3)
                in_core = adx <= 1 and ady <= 1
                in_diag = adx == 2 and ady == 2
                if not (in_cardinal or in_core or in_diag):
                    continue

                # Top-left gold shading adjusted for lit vs shaded panel
                if dx == 0 and dy == 0:
                    scol = yellow[5]
                elif (dx <= 0 and dy <= 0) and (adx + ady == 1):
                    scol = yellow[5] if is_lit else yellow[4]
                elif in_core:
                    scol = yellow[4] if (dx + dy <= 0) else (yellow[3] if is_lit else yellow[2])
                elif in_diag:
                    scol = yellow[4] if (dx < 0 and dy < 0 and is_lit) else (
                        yellow[3] if (dx + dy <= 0) else yellow[2]
                    )
                else:
                    # Cardinal spikes & tips
                    if (dy < 0 and ady <= 3) or (dx < 0 and adx <= 2):
                        scol = yellow[4] if is_lit else yellow[3]
                    elif dy == -4 or dx == -3:
                        scol = yellow[3] if is_lit else yellow[2]
                    else:
                        scol = yellow[3] if (is_lit and adx + ady <= 2) else yellow[2]

                put_px(img, sx, sy_mid + dy, scol)

    # Highlight mountain ridge on front peak V2 (x=21) so the 3D fold pops cleanly
    y2_top = 9
    vline(img, 21, y2_top + 2, y2_top + panel_h - 1, navy[4])
    put_px(img, 21, y2_top, navy[0])
    put_px(img, 21, y2_top + 1, cream[5])
    put_px(img, 21, y2_top + panel_h, navy[0])

    # 4. Stiff Red Hardcover at the near end (wrapping V4 at x=40..42, extending to x=46)
    # 1px taller top & bottom than the navy pages for authentic hardcover overhang
    # Angled red cover board (x=41..46)
    for x in range(41, 47):
        t = (x - 41.0) / 5.0
        yt = int(round(9.0 - t * 3.0))
        yb = int(round(28.0 - t * 3.0))

        put_px(img, x, yt, red[0])
        # 2px thick hardcover top edge (red cloth outer edge + cream endpaper liner)
        put_px(img, x, yt + 1, red[4] if x < 45 else red[3])
        put_px(img, x, yt + 2, cream[4] if x < 46 else red[0])
        put_px(img, x, yb, red[0])

        if x == 46:
            vline(img, x, yt, yb, red[0])
            continue

        for y in range(yt + 3, yb):
            # Cover board faces front-right (medium crimson with recessed decorative border)
            if x == 44 and (yt + 5 <= y <= yb - 3):
                col = red[1]
            elif y in (yt + 4, yb - 2) and 42 <= x <= 44:
                col = red[3] if y == yt + 4 else red[1]
            elif y < yt + 8 and x <= 43:
                col = red[3]
            elif y >= yb - 4 or x == 45:
                col = red[1]
            else:
                col = red[2]
            put_px(img, x, y, col)

    # Gold corner fillets on the red hardcover board
    put_px(img, 44, 11, yellow[3])
    put_px(img, 44, 23, yellow[2])

    # Rounded crimson spine wrapping the near corner (x=40..41, y=9..28)
    vline(img, 39, 10, 27, red[0])
    for y in range(9, 29):
        if y == 9 or y == 28:
            put_px(img, 40, y, red[0])
            put_px(img, 41, y, red[0])
        elif y == 10:
            # Top rounded spine cap catching top-left light
            put_px(img, 40, y, red[5])
            put_px(img, 41, y, red[4])
        elif y in (13, 25):
            # Gold embossed spine bands
            put_px(img, 40, y, yellow[4])
            put_px(img, 41, y, yellow[3])
        else:
            put_px(img, 40, y, red[4] if y < 22 else red[3])
            put_px(img, 41, y, red[3] if y < 22 else red[2])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-scroll-armchair", (32, 32), draw_scroll_armchair()),
        ("fa-library-shell-lamp", (32, 48), draw_shell_lamp()),
        ("fa-library-foldout-chart", (48, 32), draw_foldout_chart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()