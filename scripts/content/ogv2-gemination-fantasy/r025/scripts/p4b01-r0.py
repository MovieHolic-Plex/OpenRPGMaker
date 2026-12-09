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
VALID_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def bresenham_line(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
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


def draw_shadow_pad(img: Image.Image, cx: float, cy: float, rx: float, ry: float) -> None:
    sh_core = PAL["asphalt"][0]
    sh_outer = PAL["pavement"][0]
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.52:
                put_px(img, x, y, sh_core)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, sh_outer)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def build_corner_chair() -> Image.Image:
    """fa-rush-seated-corner-chair: 32x32 px.
    Two short oak backs meet at a right angle around a triangular woven rush seat,
    with one splayed leg directly beneath its front point.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    st = PAL["straw"]

    # 1. Contact shadows under left splayed foot, right splayed foot, rear post, and front splayed foot
    draw_shadow_pad(img, 4.5, 25.3, 3.0, 1.4)
    draw_shadow_pad(img, 27.5, 25.3, 3.0, 1.4)
    draw_shadow_pad(img, 16.0, 21.8, 2.6, 1.2)
    draw_shadow_pad(img, 16.2, 29.3, 3.6, 1.5)

    # 2. Rear corner leg stub (seen beneath seat in deep shadow)
    for y in range(18, 22):
        put_px(img, 14, y, wd[0])
        put_px(img, 15, y, wd[2])
        put_px(img, 16, y, wd[1])
        put_px(img, 17, y, wd[0])
    hline(img, 14, 17, 22, wd[0])

    # 3. Rear cross-stretcher and V-stretchers connecting the three main legs
    hline(img, 6, 25, 20, wd[1])
    hline(img, 6, 25, 21, wd[0])

    # Left stretcher: from left leg (5,21) down-right to front leg (14,25)
    bresenham_line(img, 5, 20, 14, 24, wd[0])
    bresenham_line(img, 5, 21, 14, 25, wd[4])
    bresenham_line(img, 5, 22, 14, 26, wd[0])

    # Right stretcher: from right leg (26,21) down-left to front leg (17,25)
    bresenham_line(img, 26, 20, 17, 24, wd[0])
    bresenham_line(img, 26, 21, 17, 25, wd[2])
    bresenham_line(img, 26, 22, 17, 26, wd[0])

    # 4. Left splayed leg (splays outward-left from x=5..7,y=15 down to x=3..5,y=25)
    for y in range(15, 26):
        t = (y - 15) / 10.0
        cx = int(round(5.8 - 1.8 * t))
        if y in (19, 23):
            # Turned ring collar
            put_px(img, cx - 1, y, wd[0])
            put_px(img, cx, y, wd[5])
            put_px(img, cx + 1, y, wd[3])
            put_px(img, cx + 2, y, wd[0])
        elif y == 25:
            hline(img, cx - 1, cx + 1, y, wd[0])
            put_px(img, cx, y - 1, wd[5])
        else:
            put_px(img, cx - 1, y, wd[0])
            put_px(img, cx, y, wd[5] if y < 22 else wd[4])
            put_px(img, cx + 1, y, wd[3] if y < 22 else wd[2])
            put_px(img, cx + 2, y, wd[0])

    # 5. Right splayed leg (splays outward-right from x=24..26,y=15 down to x=26..28,y=25)
    for y in range(15, 26):
        t = (y - 15) / 10.0
        cx = int(round(25.2 + 1.8 * t))
        if y in (19, 23):
            put_px(img, cx - 2, y, wd[0])
            put_px(img, cx - 1, y, wd[3])
            put_px(img, cx, y, wd[2])
            put_px(img, cx + 1, y, wd[0])
        elif y == 25:
            hline(img, cx - 1, cx + 1, y, wd[0])
        else:
            put_px(img, cx - 2, y, wd[0])
            put_px(img, cx - 1, y, wd[3] if y < 21 else wd[2])
            put_px(img, cx, y, wd[2] if y < 21 else wd[1])
            put_px(img, cx + 1, y, wd[0])

    # 6. Oak seat aprons (front-left and front-right 3D depth rails below the triangular rush seat)
    def seat_top_y(x: int) -> int:
        return int(round(10.0 + abs(x - 15.5) * 0.31))

    def seat_bot_y(x: int) -> int:
        return int(round(21.4 - abs(x - 15.5) * 0.86))

    for x in range(5, 27):
        yb = seat_bot_y(x)
        if x <= 15:
            # Front-left oak apron (lit from top-left)
            put_px(img, x, yb + 1, wd[5] if x < 14 else wd[6])
            put_px(img, x, yb + 2, wd[4])
            put_px(img, x, yb + 3, wd[0])
        else:
            # Front-right oak apron (shaded on right)
            put_px(img, x, yb + 1, wd[3])
            put_px(img, x, yb + 2, wd[2] if x < 22 else wd[1])
            put_px(img, x, yb + 3, wd[0])
    vline(img, 5, 13, 16, wd[0])
    vline(img, 26, 13, 16, wd[0])

    # 7. Triangular woven rush seat (top plane with 3-sector envelope rush weave)
    cx_seat, cy_seat = 15.5, 14.6
    for x in range(6, 26):
        yt = seat_top_y(x)
        yb = seat_bot_y(x)
        for y in range(yt, yb + 1):
            # Boundary / rolled rush lip vs interior envelope weave
            if y == yt:
                put_px(img, x, y, st[0] if 13 <= x <= 18 else st[1])
                continue
            if y == yb:
                # Rolled rush edge wrapping over the front rails
                put_px(img, x, y, st[4] if x <= 15 else st[2])
                continue

            # Determine envelope weave sector relative to seat centroid
            dx = x - cx_seat
            dy = y - cy_seat
            # Medians to left corner (6,13), right corner (25,13), and front point (15.5,21)
            on_seam_front = abs(dx) <= 0.55 and dy >= -0.2
            on_seam_left = dx < 0 and abs(dy - (dx * (13.0 - cy_seat) / (6.0 - cx_seat))) <= 0.55
            on_seam_right = dx > 0 and abs(dy - (dx * (13.0 - cy_seat) / (25.0 - cx_seat))) <= 0.55

            if on_seam_front or on_seam_left or on_seam_right:
                put_px(img, x, y, st[1] if (x + y) % 2 == 0 else st[2])
            elif dy < (abs(dx) * (13.0 - cy_seat) / 9.5):
                # Rear sector: horizontal rush strands
                shade = st[4] if y % 2 == 0 else st[3]
                if x < 15 and y % 2 == 0:
                    shade = st[5]
                put_px(img, x, y, shade)
            elif dx < 0:
                # Front-left sector (catches top-left light directly)
                band = (x + y) % 3
                if band == 0:
                    shade = st[5]
                elif band == 1:
                    shade = st[4]
                else:
                    shade = st[3]
                put_px(img, x, y, shade)
            else:
                # Front-right sector (shaded away from top-left light)
                band = (26 - x + y) % 3
                if band == 0:
                    shade = st[4]
                elif band == 1:
                    shade = st[3]
                else:
                    shade = st[2]
                put_px(img, x, y, shade)

    # 8. Two short oak backs meeting at a 90-degree corner at the rear corner post
    # Openwork splats first (vertical carved oak balusters between crest rail and seat)
    # Left splat (x=9..11, y=7..12)
    for y in range(7, 13):
        put_px(img, 8, y, wd[0])
        put_px(img, 9, y, wd[5])
        put_px(img, 10, y, wd[4])
        put_px(img, 11, y, wd[0])

    # Right splat (x=20..22, y=7..12)
    for y in range(7, 13):
        put_px(img, 20, y, wd[0])
        put_px(img, 21, y, wd[3])
        put_px(img, 22, y, wd[2])
        put_px(img, 23, y, wd[0])

    # Left short oak crest rail: meets rear corner (14,4) and descends to left post (4,9)
    for x in range(4, 15):
        ry = int(round(9.2 - (x - 4) * 0.5))
        put_px(img, x, ry - 1, wd[0])               # outer top outline
        put_px(img, x, ry, wd[6] if x < 12 else wd[5])  # bright top plane of oak rail
        put_px(img, x, ry + 1, wd[5])               # lower half of top plane
        put_px(img, x, ry + 2, wd[3])               # vertical inner face of rail
        put_px(img, x, ry + 3, wd[0])               # underside outline of rail

    # Right short oak crest rail: meets rear corner (17,4) and descends to right post (27,9)
    for x in range(17, 28):
        ry = int(round(4.2 + (x - 17) * 0.5))
        put_px(img, x, ry - 1, wd[0])               # outer top outline
        put_px(img, x, ry, wd[5] if x < 21 else wd[4])  # top plane of right oak rail
        put_px(img, x, ry + 1, wd[4] if x < 22 else wd[3])
        put_px(img, x, ry + 2, wd[2])               # shaded inner face
        put_px(img, x, ry + 3, wd[0])               # underside outline

    # Rear corner post & turned finial where the two backs meet at a right angle (x=14..17, y=2..10)
    hline(img, 15, 16, 1, wd[0])
    put_px(img, 14, 2, wd[0])
    put_px(img, 15, 2, wd[6])
    put_px(img, 16, 2, wd[5])
    put_px(img, 17, 2, wd[0])
    put_px(img, 14, 3, wd[0])
    put_px(img, 15, 3, wd[5])
    put_px(img, 16, 3, wd[3])
    put_px(img, 17, 3, wd[0])
    for y in range(4, 11):
        put_px(img, 14, y, wd[4] if y < 7 else wd[0])
        put_px(img, 15, y, wd[5] if y < 8 else wd[4])
        put_px(img, 16, y, wd[3] if y < 8 else wd[2])
        put_px(img, 17, y, wd[2] if y < 7 else wd[0])
    hline(img, 14, 17, 10, wd[0])

    # Left end post & arm finial (x=3..6, y=8..14)
    hline(img, 4, 5, 8, wd[0])
    put_px(img, 3, 9, wd[0])
    put_px(img, 4, 9, wd[6])
    put_px(img, 5, 9, wd[5])
    put_px(img, 6, 9, wd[0])
    for y in range(10, 15):
        put_px(img, 3, y, wd[0])
        put_px(img, 4, y, wd[5])
        put_px(img, 5, y, wd[3])
        put_px(img, 6, y, wd[0])
    hline(img, 3, 6, 14, wd[0])

    # Right end post & arm finial (x=25..28, y=8..14)
    hline(img, 26, 27, 8, wd[0])
    put_px(img, 25, 9, wd[0])
    put_px(img, 26, 9, wd[5])
    put_px(img, 27, 9, wd[3])
    put_px(img, 28, 9, wd[0])
    for y in range(10, 15):
        put_px(img, 25, y, wd[0])
        put_px(img, 26, y, wd[4] if y == 10 else wd[3])
        put_px(img, 27, y, wd[2])
        put_px(img, 28, y, wd[0])
    hline(img, 25, 28, 14, wd[0])

    # 9. Front splayed leg directly beneath the front point (x=13..18, y=21..29)
    # Prominent turned & forward-kicking leg anchored under apex (15..16, 21)
    # Top bracket block at apex (y=21..22)
    for y in range(21, 23):
        put_px(img, 14, y, wd[0])
        put_px(img, 15, y, wd[6] if y == 21 else wd[5])
        put_px(img, 16, y, wd[4] if y == 21 else wd[3])
        put_px(img, 17, y, wd[0])
    # Turned neck (y=23)
    put_px(img, 14, 23, wd[0])
    put_px(img, 15, 23, wd[4])
    put_px(img, 16, 23, wd[2])
    put_px(img, 17, 23, wd[0])
    # Turned bobbin swell & forward splay highlight (y=24..27)
    for y in range(24, 28):
        put_px(img, 13, y, wd[0] if y in (25, 26) else (0, 0, 0, 0))
        if y in (25, 26):
            put_px(img, 14, y, wd[6] if y == 25 else wd[5])
            put_px(img, 15, y, wd[5] if y == 25 else wd[4])
            put_px(img, 16, y, wd[3])
            put_px(img, 17, y, wd[1])
            put_px(img, 18, y, wd[0])
        else:
            put_px(img, 14, y, wd[0])
            put_px(img, 15, y, wd[5])
            put_px(img, 16, y, wd[3])
            put_px(img, 17, y, wd[0])
    # Turned ankle & forward-splayed pad foot (y=28..29)
    put_px(img, 14, 28, wd[0])
    put_px(img, 15, 28, wd[6])
    put_px(img, 16, 28, wd[3])
    put_px(img, 17, 28, wd[0])
    put_px(img, 13, 29, wd[0])
    put_px(img, 14, 29, wd[5])
    put_px(img, 15, 29, wd[4])
    put_px(img, 16, 29, wd[2])
    put_px(img, 17, 29, wd[0])
    hline(img, 14, 16, 30, dw[0])

    return img


def build_wassail_bowl() -> Image.Image:
    """fa-wassail-bowl: 32x32 px.
    A red-glazed communal bowl stands on a broad ceramic foot, with two high loop handles
    and three golden apples showing above the dark cider.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rd = PAL["red"]
    cr = PAL["cream"]
    yl = PAL["yellow"]
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    rt = PAL["rooftile"]

    # 1. Soft contact shadow beneath the broad ceramic foot
    draw_shadow_pad(img, 16.0, 29.0, 8.8, 1.9)

    # 2. Two high loop handles (arching high above rim level to y=4 on both sides)
    # Left high loop handle (x=1..6, y=4..19) with clean open hole inside
    left_handle_outer = [
        (3, 4), (4, 4), (5, 4),
        (2, 5), (3, 5), (4, 5), (5, 5), (6, 5),
        (1, 6), (2, 6), (3, 6), (5, 6), (6, 6),
        (1, 7), (2, 7), (6, 7),
        (1, 8), (2, 8),
        (1, 9), (2, 9),
        (1, 10), (2, 10),
        (1, 11), (2, 11),
        (1, 12), (2, 12),
        (1, 13), (2, 13),
        (1, 14), (2, 14), (3, 14),
        (2, 15), (3, 15), (4, 15),
        (2, 16), (3, 16), (4, 16), (5, 16),
        (3, 17), (4, 17), (5, 17), (6, 17),
        (5, 18), (6, 18),
    ]
    left_set = set(left_handle_outer)
    for (x, y) in left_handle_outer:
        is_border = any((x + dx, y + dy) not in left_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if x + dx < 6)
        if (x == 3 and y == 5) or (x == 2 and y == 7):
            put_px(img, x, y, cr[5])  # glossy ceramic glint on high handle arch
        elif not is_border or (x == 2 and 8 <= y <= 13):
            if x == 1 or y == 4 or (y >= 17 and x <= 4):
                put_px(img, x, y, rd[0])
            elif y <= 10:
                put_px(img, x, y, rd[5] if x <= 3 else rd[4])
            else:
                put_px(img, x, y, rd[3])
        else:
            put_px(img, x, y, rd[0])
    # Refine left handle inner clay strip so it reads sleek and rounded
    for y in range(7, 14):
        put_px(img, 1, y, rd[0])
        put_px(img, 2, y, rd[5] if y < 10 else rd[4])
        put_px(img, 3, y, rd[0] if y in (7, 13) else (0, 0, 0, 0))
    put_px(img, 2, 6, rd[5])
    put_px(img, 3, 5, cr[5])
    put_px(img, 4, 5, rd[5])
    put_px(img, 5, 6, rd[4])
    put_px(img, 3, 15, rd[4])
    put_px(img, 4, 16, rd[3])
    put_px(img, 5, 17, rd[2])

    # Right high loop handle (mirrored to x=25..30, y=4..19, shaded for top-left light)
    for (lx, y) in left_handle_outer:
        rx = 31 - lx
        put_px(img, rx, y, rd[0])
    for y in range(7, 14):
        put_px(img, 30, y, rd[0])
        put_px(img, 29, y, rd[3] if y < 10 else rd[2])
        if y not in (7, 13):
            img.putpixel((28, y), (0, 0, 0, 0))
        else:
            put_px(img, 28, y, rd[0])
    put_px(img, 29, 6, rd[4])
    put_px(img, 28, 5, rd[5])
    put_px(img, 27, 5, rd[4])
    put_px(img, 26, 6, rd[3])
    put_px(img, 28, 15, rd[2])
    put_px(img, 27, 16, rd[2])
    put_px(img, 26, 17, rd[1])

    # 3. Broad ceramic foot & pedestal waist (y=22..29)
    foot_rows = [
        (22, 11, 20),
        (23, 12, 19),
        (24, 11, 20),
        (25, 9, 22),
        (26, 8, 23),
        (27, 8, 23),
        (28, 9, 22),
        (29, 11, 20),
    ]
    for y, x0, x1 in foot_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 29:
                put_px(img, x, y, rd[0])
            elif y == 23:
                # Recessed shadow under bowl belly above foot flare
                put_px(img, x, y, rd[1] if x > 14 else rd[2])
            elif y in (25, 26):
                # Upper top-facing flare of the broad ceramic foot
                if x <= 12:
                    put_px(img, x, y, cr[5] if (y == 26 and x in (10, 11)) else rd[5])
                elif x <= 16:
                    put_px(img, x, y, rd[4])
                elif x <= 19:
                    put_px(img, x, y, rd[3])
                else:
                    put_px(img, x, y, rd[2])
            else:
                # Lower rim of broad ceramic foot
                if x <= 13:
                    put_px(img, x, y, rd[4] if y == 27 else rd[2])
                elif x <= 17:
                    put_px(img, x, y, rd[3] if y == 27 else rd[1])
                else:
                    put_px(img, x, y, rd[1])
    hline(img, 9, 10, 28, rd[0])
    hline(img, 21, 22, 28, rd[0])

    # 4. Communal red-glazed bowl exterior body (y=10..22)
    belly_spans = {
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (8, 23),
        21: (9, 22),
        22: (11, 20),
    }
    for y, (x0, x1) in belly_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put_px(img, x, y, rd[0])
                continue
            # Normalized horizontal position for spherical glazed shading
            nx = (x - 15.5) / 10.5
            ny = (y - 14.0) / 8.0
            if y == 22 and (x <= 12 or x >= 19):
                put_px(img, x, y, rd[0])
                continue
            # Molded decorative rib around belly at y=17..18
            if y == 17:
                if nx < -0.25:
                    put_px(img, x, y, cr[5] if x in (8, 9) else rd[5])
                elif nx < 0.25:
                    put_px(img, x, y, rd[4])
                elif nx < 0.65:
                    put_px(img, x, y, rd[3])
                else:
                    put_px(img, x, y, rd[2])
                continue
            if y == 18:
                put_px(img, x, y, rd[2] if nx < 0.1 else rd[1])
                continue

            # Glossy spherical glaze shading (light from top-left)
            light = -0.65 * nx - 0.45 * ny
            if -0.72 <= nx <= -0.42 and 14 <= y <= 16:
                put_px(img, x, y, cr[5] if (y == 15 and x in (8, 9)) else rd[5])
            elif light > 0.22:
                put_px(img, x, y, rd[5])
            elif light > -0.05:
                put_px(img, x, y, rd[4])
            elif light > -0.32:
                put_px(img, x, y, rd[3])
            elif light > -0.56:
                put_px(img, x, y, rd[2])
            else:
                put_px(img, x, y, rd[1])

    # 5. Elliptical 3/4 Bowl Rim & Dark Cider Pool (y=6..15)
    # Outer rim ellipse centered at (15.5, 10.5), rx=10.6, ry=4.6
    for y in range(6, 16):
        for x in range(5, 27):
            d_out = ((x - 15.5) / 10.6) ** 2 + ((y - 10.5) / 4.6) ** 2
            d_in = ((x - 15.5) / 8.8) ** 2 + ((y - 10.7) / 3.3) ** 2
            if d_out <= 1.0:
                if d_out >= 0.78 and y <= 10:
                    put_px(img, x, y, rd[0])
                elif d_in > 1.0:
                    # Glazed ceramic rim lip
                    if y >= 14 and d_out >= 0.82:
                        put_px(img, x, y, rd[1] if x > 16 else rd[2])
                    elif x < 14:
                        put_px(img, x, y, cr[5] if (y in (8, 9) and x in (6, 7)) else rd[5])
                    elif x < 20:
                        put_px(img, x, y, rd[4])
                    else:
                        put_px(img, x, y, rd[3])
                else:
                    # Dark spiced cider interior
                    if y <= 8:
                        put_px(img, x, y, dw[1])  # inner rim cast shadow on dark cider
                    elif y == 9:
                        put_px(img, x, y, fw[0])
                    elif y <= 12:
                        put_px(img, x, y, fw[1] if x > 14 else fw[0])
                    else:
                        put_px(img, x, y, fw[2] if 13 <= x <= 21 else fw[1])

    # Clean top outer outline of back rim
    for x in range(6, 26):
        for y in range(5, 11):
            if img.getpixel((x, y))[3] == 255:
                put_px(img, x, y, rd[0])
                break

    # 6. Three Golden Apples bobbing high above the dark cider
    def draw_golden_apple(ax: int, ay: int) -> None:
        """Draws a plump 6x5 golden apple at top-left (ax, ay) rising out of the cider."""
        # Submerged warm amber cider ripple ring around apple base
        hline(img, ax + 1, ax + 4, ay + 4, rt[4])
        put_px(img, ax, ay + 3, fw[2])
        put_px(img, ax + 5, ay + 3, fw[1])

        # Rounded 6x5 silhouette with yellow[0] outline
        hline(img, ax + 1, ax + 4, ay, yl[0])
        hline(img, ax + 1, ax + 4, ay + 4, yl[0])
        for ry in range(ay + 1, ay + 4):
            put_px(img, ax, ry, yl[0])
            put_px(img, ax + 5, ry, yl[0])

        # Spherical golden apple shading (12 interior pixels)
        # Row 1 (top shoulder + clove/stem dimple)
        put_px(img, ax + 1, ay + 1, yl[5])
        put_px(img, ax + 2, ay + 1, yl[4])
        put_px(img, ax + 3, ay + 1, dw[2])  # dark apple stem/clove dimple
        put_px(img, ax + 4, ay + 1, yl[3])
        # Row 2 (equator)
        put_px(img, ax + 1, ay + 2, yl[5])
        put_px(img, ax + 2, ay + 2, yl[4])
        put_px(img, ax + 3, ay + 2, yl[3])
        put_px(img, ax + 4, ay + 2, yl[2])
        # Row 3 (lower curve dipping into dark cider)
        put_px(img, ax + 1, ay + 3, yl[3])
        put_px(img, ax + 2, ay + 3, yl[3])
        put_px(img, ax + 3, ay + 3, yl[2])
        put_px(img, ax + 4, ay + 3, yl[1])

    # Back-left and back-right apples (peeking high above the y=8 cider surface!)
    draw_golden_apple(8, 6)
    draw_golden_apple(18, 6)
    # Front-center apple nestled forward in the cider pool
    draw_golden_apple(13, 9)

    # Restore front glazed ceramic lip (y=14..15) where it curves in front of the cider pool
    for x in range(9, 23):
        yf = 15 if 11 <= x <= 20 else 14
        put_px(img, x, yf, rd[5] if x < 15 else rd[4])
        if 12 <= x <= 19:
            put_px(img, x, 14, rd[4] if x < 16 else rd[3])
    put_px(img, 11, 15, cr[5])
    put_px(img, 12, 15, cr[5])

    return img


def build_pie_peel_rack() -> Image.Image:
    """fa-pie-peel-rack: 32x48 px.
    Three broad wooden bread peels stand blade-up in a low slotted block,
    their flour-dusted paddles forming a staggered fan.
    """
    rng = random.Random(2026)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cd = PAL["cedar"]
    ch = PAL["cha"]
    cr = PAL["cream"]
    wh = PAL["white"]

    # 1. Contact shadow beneath the low slotted wooden block (y=43..46)
    for y in range(43, 47):
        for x in range(3, 30):
            if y == 46 and (x < 6 or x > 27):
                continue
            if (x in (3, 29)) or y == 46:
                put_px(img, x, y, PAL["pavement"][0])
            else:
                put_px(img, x, y, PAL["asphalt"][0])

    # 2. Low slotted oak block in strict 3/4 top-down perspective (x=4..27, y=31..45)
    # Top plane: y=31..38 (8px deep 3/4 top surface)
    # Front face: y=39..44 (6px tall heavy timber block with bracket feet)
    hline(img, 5, 26, 31, wd[0])
    for y in range(32, 39):
        put_px(img, 4, y, wd[0])
        put_px(img, 27, y, wd[0])
        for x in range(5, 27):
            if y == 38:
                # Lit front-top bevel edge of oak block
                put_px(img, x, y, wd[6] if x < 19 else wd[5])
            else:
                # Top surface shaded softly from top-left to bottom-right
                if x + y < 44:
                    put_px(img, x, y, wd[5])
                elif x + y < 56:
                    put_px(img, x, y, wd[4])
                else:
                    put_px(img, x, y, wd[3])
                # Subtle horizontal wood grain on top plane
                if y in (33, 36) and (x * 3 + y) % 7 == 0:
                    put_px(img, x, y, wd[3])

    # Front vertical face of the low slotted block (y=39..44)
    for y in range(39, 45):
        # Bracket foot arch cutout at bottom center (y=44, x=11..20)
        for x in range(4, 28):
            if y == 44 and 11 <= x <= 20:
                put_px(img, x, y, PAL["asphalt"][0])
                continue
            if x in (4, 27) or y == 44 or (y == 43 and 11 <= x <= 20):
                put_px(img, x, y, wd[0])
            elif x == 5:
                put_px(img, x, y, wd[4] if y < 43 else wd[3])
            elif x >= 25:
                put_px(img, x, y, wd[1])
            else:
                base = wd[3] if (x < 17 and y < 42) else wd[2]
                if y == 41 and x in (9, 10, 15, 16, 21):
                    base = wd[1]
                put_px(img, x, y, base)

    # Carpentry dowel pegs on front corners of the block
    put_px(img, 7, 41, dw[1])
    put_px(img, 7, 40, wd[4])
    put_px(img, 24, 41, dw[1])
    put_px(img, 24, 40, wd[3])

    # Three staggered dark mortise slots cut into the 3/4 top plane of the block
    slots = [
        (13, 18, 33),  # Rear-center slot (for Peel 1)
        (8, 12, 35),   # Mid-left slot (for Peel 2)
        (18, 23, 36),  # Front-right slot (for Peel 3)
    ]
    for sx0, sx1, sy in slots:
        hline(img, sx0, sx1, sy, dw[0])
        hline(img, sx0, sx1, sy + 1, wd[0])
        hline(img, sx0 + 1, sx1 - 1, sy + 2, wd[6] if sx0 < 18 else wd[5])

    # Tiny scattered flour specks fallen onto the top of the slotted block
    for fx, fy, fc in [(6, 34, cr[4]), (7, 37, cr[5]), (15, 37, cr[5]), (24, 34, cr[4]), (25, 35, cr[3])]:
        put_px(img, fx, fy, fc)

    # 3. Helper to render a broad wooden bread peel standing blade-up at angle theta
    peel_owner: dict[tuple[int, int], tuple[int, list[tuple[int, int, int, int]], int]] = {}

    def draw_peel(
        peel_id: int,
        cx_mid: float,
        cy_mid: float,
        theta: float,
        hw_blade: float,
        slot_y: int,
        ramp: list[tuple[int, int, int, int]],
        flour_offset: tuple[float, float],
    ) -> None:
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)
        inside: set[tuple[int, int]] = set()
        uv_map: dict[tuple[int, int], tuple[float, float, float]] = {}

        for y in range(1, slot_y + 1):
            for x in range(1, 31):
                dx = x - cx_mid
                dy = y - cy_mid
                u = dx * cos_t + dy * sin_t
                v = -dx * sin_t + dy * cos_t

                v_top = -9.0 + 0.075 * (u * u)
                if v < v_top:
                    continue

                if v <= 5.0:
                    # Broad bread peel paddle with slightly rounded top shoulders
                    corner_trim = max(0.0, 1.3 - (v - v_top)) * 0.55
                    hw = hw_blade - corner_trim
                elif v <= 8.5:
                    # Smooth sloping shoulders tapering into handle shaft
                    t = (v - 5.0) / 3.5
                    smooth = t * t * (3.0 - 2.0 * t)
                    hw = hw_blade * (1.0 - smooth) + 1.42 * smooth
                else:
                    # Sturdy wooden handle shaft plunging into block slot
                    hw = 1.42

                if abs(u) <= hw:
                    inside.add((x, y))
                    uv_map[(x, y)] = (u, v, v_top)

        # Cast subtle 1-2px occlusion shadow onto any rear peel directly behind this peel
        for (x, y) in inside:
            for sdx, sdy in ((-1, 1), (1, 1), (2, 1), (0, 1)):
                nb = (x + sdx, y + sdy)
                if nb not in inside and nb in peel_owner:
                    prev_id, prev_ramp, prev_idx = peel_owner[nb]
                    if prev_id < peel_id and prev_idx > 0:
                        new_idx = max(1, prev_idx - 2)
                        put_px(img, nb[0], nb[1], prev_ramp[new_idx])
                        peel_owner[nb] = (prev_id, prev_ramp, new_idx)

        n_shades = len(ramp)
        uf, vf = flour_offset

        for (x, y) in inside:
            u, v, v_top = uv_map[(x, y)]
            # Watertight 1px outer material outline (open at bottom where shaft enters dark slot)
            is_outline = False
            for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny = y + ndy
                if ny > slot_y:
                    continue
                if (x + ndx, ny) not in inside:
                    is_outline = True
                    break

            if is_outline:
                put_px(img, x, y, ramp[0])
                peel_owner[(x, y)] = (peel_id, ramp, 0)
                continue

            # Interior wood shading: visible 3/4 beveled top scraping lip + broad paddle face + cylindrical shaft
            if v < v_top + 2.2:
                # 3/4 top beveled thickness plane of the blade (catches top-left light)
                idx = (n_shades - 1) if u < 1.2 else (n_shades - 2)
            elif v < v_top + 3.0:
                # Crisp bevel ridge line separating top bevel from flat paddle face
                idx = n_shades - 4
            elif v > 8.2:
                # Cylindrical handle shaft shading
                if u < -0.25:
                    idx = n_shades - 2
                elif u <= 0.55:
                    idx = n_shades - 3
                else:
                    idx = n_shades - 4
            else:
                # Broad wooden paddle face shaded top-left to bottom-right with vertical grain
                if u < -2.0:
                    idx = n_shades - 2
                elif u < 1.8:
                    idx = n_shades - 3
                else:
                    idx = n_shades - 4
                if v > 3.5 and u > 1.5:
                    idx = max(1, idx - 1)
                # Subtle wood grain streaks along paddle length
                g = int(round(u * 1.5))
                if g in (-4, 1, 5) and (int(round(v)) + g) % 3 != 0:
                    idx = max(2, idx - 1)

            put_px(img, x, y, ramp[idx])
            peel_owner[(x, y)] = (peel_id, ramp, idx)

            # Flour dusting across the broad paddle face and upper scraping bevel
            if v <= 5.6:
                d1 = ((u - uf) / 3.4) ** 2 + ((v - vf) / 4.2) ** 2
                d2 = ((u - (uf + 1.8)) / 2.3) ** 2 + ((v - (vf + 2.4)) / 2.6) ** 2
                d_flour = min(d1, d2)
                jitter = (rng.random() - 0.5) * 0.28
                if d_flour + jitter < 0.28:
                    put_px(img, x, y, wh[6] if (u < uf + 0.5 and v < vf + 0.5) else cr[6])
                elif d_flour + jitter < 0.58:
                    put_px(img, x, y, cr[5])
                elif d_flour + jitter < 0.92:
                    put_px(img, x, y, cr[4])
                elif d_flour < 1.45 and (x * 7 + y * 13 + peel_id * 5) % 5 == 0:
                    put_px(img, x, y, cr[5] if u < 0 else cr[4])

    # Render back-to-front so overlapping paddles and handles layer cleanly into staggered slots:
    # Peel 1: Back-center (tallest, cedar beechwood)
    draw_peel(
        peel_id=1,
        cx_mid=15.8,
        cy_mid=11.4,
        theta=-0.02,
        hw_blade=5.7,
        slot_y=33,
        ramp=cd,
        flour_offset=(-0.7, -2.5),
    )
    # Peel 2: Mid-left (fanned left, warm cha honey-wood)
    draw_peel(
        peel_id=2,
        cx_mid=7.6,
        cy_mid=15.0,
        theta=-0.18,
        hw_blade=5.2,
        slot_y=35,
        ramp=ch,
        flour_offset=(-0.9, -2.2),
    )
    # Peel 3: Front-right (fanned right, lowest/closest in staggered fan, cedar wood)
    draw_peel(
        peel_id=3,
        cx_mid=23.4,
        cy_mid=17.5,
        theta=0.19,
        hw_blade=5.2,
        slot_y=36,
        ramp=cd,
        flour_offset=(-1.1, -2.0),
    )

    # Re-assert 1px front slot lip highlights in front of each peel handle base for crisp 3D insertion
    hline(img, 14, 17, 34, wd[6])
    hline(img, 9, 12, 36, wd[6])
    hline(img, 19, 22, 37, wd[5])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rush-seated-corner-chair", (32, 32), build_corner_chair()),
        ("fa-wassail-bowl", (32, 32), build_wassail_bowl()),
        ("fa-pie-peel-rack", (32, 48), build_pie_peel_rack()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()