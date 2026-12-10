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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-harbor-cargo-pitchers (48x32)
# Three blue stoneware pitchers sit in a low timber carrier with their beaked
# spouts pointing left and their thick loop handles projecting right.
# ---------------------------------------------------------------------------
def draw_single_pitcher(img: Image.Image, cx: int) -> None:
    b = PAL["blue"]

    # 1. Thick loop handle projecting right (dx = +3 .. +7, y = 5 .. 16)
    # Top arch of handle
    for dx in (3, 4, 5):
        put(img, cx + dx, 5, b[0])
    put(img, cx + 3, 6, b[4])
    put(img, cx + 4, 6, b[5])
    put(img, cx + 5, 6, b[4])
    put(img, cx + 6, 6, b[0])

    put(img, cx + 3, 7, b[2])
    put(img, cx + 4, 7, b[0])
    put(img, cx + 5, 7, b[4])
    put(img, cx + 6, 7, b[3])
    put(img, cx + 7, 7, b[0])

    # Vertical outer loop strap (3px thick: dx=5..7, leaving dx=4 open hole)
    for y in range(8, 14):
        put(img, cx + 5, y, b[0])
        put(img, cx + 6, y, b[4] if y <= 10 else b[3])
        put(img, cx + 7, y, b[0])
    # Extra inner shading on thick loop curve
    put(img, cx + 5, 8, b[1])
    put(img, cx + 5, 13, b[1])

    # Bottom handle join (y = 14..16)
    put(img, cx + 3, 14, b[3])
    put(img, cx + 4, 14, b[3])
    put(img, cx + 5, 14, b[2])
    put(img, cx + 6, 14, b[0])

    put(img, cx + 3, 15, b[1])
    put(img, cx + 4, 15, b[1])
    put(img, cx + 5, 15, b[0])
    put(img, cx + 4, 16, b[0])

    # 2. Pitcher 3/4 mouth, beaked spout pointing left, neck, and belly
    # y=3: Back rim outline
    hline(img, cx - 4, cx + 2, 3, b[0])

    # y=4: Upper spout beak jutting left + dark hollow 3/4 opening
    row4 = {
        -7: b[0], -6: b[0], -5: b[4], -4: b[4],
        -3: b[1], -2: b[0], -1: b[0], 0: b[1], 1: b[2], 2: b[3], 3: b[0],
    }
    for dx, col in row4.items():
        put(img, cx + dx, 4, col)

    # y=5: Sharp beaked spout tip at dx=-7 + spout channel + hollow mouth interior
    row5 = {
        -7: b[0], -6: b[5], -5: b[4], -4: b[1],
        -3: b[0], -2: b[1], -1: b[1], 0: b[2], 1: b[2], 2: b[3], 3: b[0],
    }
    for dx, col in row5.items():
        put(img, cx + dx, 5, col)

    # y=6: Hooked beak tip underside + brightly lit 3/4 front rim ellipse
    row6 = {
        -7: b[0], -6: b[3], -5: b[4], -4: b[5],
        -3: b[5], -2: b[4], -1: b[4], 0: b[3], 1: b[2], 2: b[1],
    }
    for dx, col in row6.items():
        put(img, cx + dx, 6, col)

    # y=7: Under-beak outline + lower lip of mouth collar
    row7 = {
        -6: b[0], -5: b[0], -4: b[2],
        -3: b[3], -2: b[4], -1: b[3], 0: b[2], 1: b[1], 2: b[1],
    }
    for dx, col in row7.items():
        put(img, cx + dx, 7, col)

    # y=8..9: Narrowed stoneware neck (leaves dx=3..4 open inside handle loop!)
    for y in (8, 9):
        row_neck = {
            -4: b[0], -3: b[3], -2: b[4], -1: b[3], 0: b[2], 1: b[1], 2: b[0],
        }
        for dx, col in row_neck.items():
            put(img, cx + dx, y, col)

    # y=10: Raised neck collar ring
    row10 = {
        -4: b[0], -3: b[4], -2: b[5], -1: b[4], 0: b[3], 1: b[2], 2: b[1], 3: b[0],
    }
    for dx, col in row10.items():
        put(img, cx + dx, 10, col)

    # y=11: Top-lit upper shoulder plane (3/4 curvature)
    row11 = {
        -5: b[0], -4: b[4], -3: b[5], -2: b[5], -1: b[4], 0: b[3], 1: b[2], 2: b[1], 3: b[0],
    }
    for dx, col in row11.items():
        put(img, cx + dx, 11, col)

    # y=12..13: Plump glazed upper belly + stoneware rib + specular highlight
    row12 = {
        -5: b[0], -4: b[3], -3: b[5], -2: b[5], -1: b[4], 0: b[3], 1: b[2], 2: b[1], 3: b[0],
    }
    for dx, col in row12.items():
        put(img, cx + dx, 12, col)

    row13 = {
        -5: b[0], -4: b[4], -3: b[5], -2: b[4], -1: b[4], 0: b[3], 1: b[2], 2: b[1], 3: b[0],
    }
    for dx, col in row13.items():
        put(img, cx + dx, 13, col)

    # y=14..19: Lower belly sitting inside carrier
    for y in range(14, 20):
        sh_left = b[3] if y <= 16 else b[2]
        sh_hi = b[4] if y <= 15 else b[3]
        sh_mid = b[3] if y <= 15 else b[2]
        put(img, cx - 5, y, b[0])
        put(img, cx - 4, y, sh_left)
        put(img, cx - 3, y, sh_hi)
        put(img, cx - 2, y, sh_hi)
        put(img, cx - 1, y, sh_mid)
        put(img, cx + 0, y, b[2])
        put(img, cx + 1, y, b[1] if y >= 16 else b[2])
        put(img, cx + 2, y, b[1])
        if y >= 16:
            put(img, cx + 3, y, b[0])


def make_cargo_pitchers() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    w = PAL["wood"]
    dw = PAL["darkwood"]
    st = PAL["straw"]
    sl = PAL["steel"]
    asp = PAL["asphalt"]

    # Soft contact shadow beneath timber carrier
    hline(img, 4, 45, 30, asp[1])
    hline(img, 3, 45, 29, asp[1])
    hline(img, 5, 44, 29, asp[0])
    hline(img, 4, 44, 28, asp[0])

    # Back timber rail & dark crate interior (3/4 perspective back plane at y=13..20)
    hline(img, 4, 43, 13, w[0])
    hline(img, 4, 43, 14, w[4])
    hline(img, 4, 43, 15, w[2])
    fill_rect(img, 4, 16, 43, 20, dw[0])
    hline(img, 5, 42, 16, dw[1])

    # Left and right receding 3/4 side walls of the carrier
    for y in range(14, 20):
        # Left side wall (x=2..4)
        put(img, 2, y, w[0])
        put(img, 3, y, w[5])
        put(img, 4, y, w[4])
        put(img, 5, y, w[0])
        # Right side wall (x=42..45)
        put(img, 42, y, w[0])
        put(img, 43, y, w[4])
        put(img, 44, y, w[3])
        put(img, 45, y, w[0])
    hline(img, 2, 5, 13, w[0])
    hline(img, 42, 45, 13, w[0])

    # Rope side grab-handles on carrier ends
    for y in range(21, 26):
        put(img, 1, y, st[0] if y in (21, 25) else st[3])
        put(img, 0, y, st[0]) if False else None  # keep 1px margin at x=0,47
        put(img, 46, y, st[0] if y in (21, 25) else st[2])
    put(img, 1, 22, st[4])
    put(img, 46, 22, st[3])

    # Straw cushioning wisps tucked in carrier slots
    straw_pts = [
        (6, 18, st[2]), (13, 18, st[3]), (14, 17, st[4]),
        (18, 18, st[3]), (27, 18, st[2]), (28, 17, st[3]),
        (32, 18, st[3]), (41, 18, st[2]),
    ]
    for sx, sy, scol in straw_pts:
        put(img, sx, sy, scol)

    # Interior wooden compartment dividers (x=15..16 and x=29..30)
    for dx0 in (15, 29):
        vline(img, dx0, 15, 19, w[4])
        vline(img, dx0 + 1, 15, 19, w[3])
        put(img, dx0, 14, w[0])
        put(img, dx0 + 1, 14, w[0])

    # Draw the three blue stoneware pitchers (left, center, right compartments)
    for cx in (9, 23, 37):
        draw_single_pitcher(img, cx)

    # Front timber wall & corner posts of the low carrier (occluding lower bellies y=19..28)
    # Inner lip outline of front plank
    hline(img, 5, 42, 19, w[0])
    # Visible 3/4 top plane of front rail (y=20..21)
    for x in range(5, 43):
        top_c = w[6] if x < 24 else w[5]
        if x in (11, 21, 34):
            top_c = w[4]
        put(img, x, 20, top_c)
        put(img, x, 21, w[5] if x < 28 else w[4])

    # Upper front timber slat (y=22..24)
    for y in range(22, 25):
        for x in range(5, 43):
            base = w[4] if x < 26 else w[3]
            if y == 24:
                base = w[3] if x < 26 else w[2]
            if (x + y * 3) % 11 == 0:
                base = w[2]
            put(img, x, y, base)

    # Horizontal slat gap / shadow groove (y=25)
    hline(img, 5, 42, 25, w[0])
    for x in (15, 16, 29, 30):
        put(img, x, 23, w[2])
        put(img, x, 25, w[1])

    # Lower front timber slat (y=26..27) + bottom outline (y=28)
    for x in range(5, 43):
        put(img, x, 26, w[4] if x < 22 else w[3])
        put(img, x, 27, w[2] if x < 30 else w[1])
    hline(img, 2, 45, 28, w[0])

    # Stout front corner posts (left x=2..5, right x=42..45, y=18..28)
    # Left post
    hline(img, 2, 5, 18, w[0])
    put(img, 2, 19, w[0])
    put(img, 3, 19, w[6])
    put(img, 4, 19, w[5])
    put(img, 5, 19, w[0])
    for y in range(20, 28):
        put(img, 2, y, w[0])
        put(img, 3, y, w[5] if y < 25 else w[4])
        put(img, 4, y, w[3] if y < 26 else w[2])
        put(img, 5, y, w[1])

    # Right post
    hline(img, 42, 45, 18, w[0])
    put(img, 42, 19, w[0])
    put(img, 43, 19, w[5])
    put(img, 44, 19, w[4])
    put(img, 45, 19, w[0])
    for y in range(20, 28):
        put(img, 42, y, w[1])
        put(img, 43, y, w[3] if y < 25 else w[2])
        put(img, 44, y, w[2] if y < 25 else w[1])
        put(img, 45, y, w[0])

    # Iron corner straps / rivets on posts
    for py in (22, 26):
        put(img, 3, py, sl[5])
        put(img, 4, py, sl[1])
        put(img, 43, py, sl[4])
        put(img, 44, py, sl[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-harbor-cask-lid-rack (32x32)
# Three solid oak cask lids stand on edge in a short red rack, their staggered
# round tops and the pale crossbar of the front lid clearly exposed.
# ---------------------------------------------------------------------------
def draw_oak_lid(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    has_crossbar: bool = False,
) -> None:
    w = PAL["wood"]
    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]

    # 3/4 top-edge thickness offset (2px upward thickness plane)
    back_cy = cy - 2.0

    for y in range(0, 32):
        for x in range(0, 32):
            dx = (x - cx) / rx
            dy_front = (y - cy) / ry
            dy_back = (y - back_cy) / ry
            d_front = dx * dx + dy_front * dy_front
            d_back = dx * dx + dy_back * dy_back

            # Check if inside the 3D disc (front ellipse union upper thickness arc)
            in_front = d_front <= 1.0
            in_thickness = (y <= cy) and (d_back <= 1.0 or (abs(dx) <= 1.0 and back_cy <= y <= cy and d_front > 1.0 and d_back <= 1.08))

            if not (in_front or in_thickness):
                continue

            # Check 4-neighbor boundary for crisp wood[0] outline
            is_outer = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                ndx = (nx - cx) / rx
                ndf = ndx * ndx + ((ny - cy) / ry) ** 2
                ndb = ndx * ndx + ((ny - back_cy) / ry) ** 2
                n_in = (ndf <= 1.0) or ((ny <= cy) and (ndb <= 1.0))
                if not n_in:
                    is_outer = True
                    break

            if is_outer:
                put(img, x, y, w[0])
                continue

            # Top thickness rim plane (between back arc and front face arc)
            if not in_front:
                if x < cx - 2:
                    col = cd[6]
                elif x < cx + 3:
                    col = fw[5]
                elif x < cx + 6:
                    col = fw[4]
                else:
                    col = fw[3]
                put(img, x, y, col)
                continue

            # Bevel highlight separating top rim thickness from vertical front face
            up_in_front = (dx * dx + ((y - 1 - cy) / ry) ** 2) <= 1.0
            if not up_in_front and y < cy:
                put(img, x, y, cd[6] if x <= cx + 1 else fw[4])
                continue

            # Vertical fitted oak plank staves across the circular front face
            rel_x = int(round(x - cx + 12))
            plank_id = rel_x // 4
            is_seam = (rel_x % 4 == 0)

            if is_seam:
                put(img, x, y, fw[0] if y > cy else w[2])
            else:
                # Directional top-left to bottom-right oak lighting + plank variation
                light = (cx - x) * 0.6 + (cy - y) * 0.5 + ((plank_id % 2) * 1.2)
                if light > 3.2:
                    col = fw[5]
                elif light > 0.5:
                    col = fw[4]
                elif light > -2.5:
                    col = cd[4] if (plank_id % 2 == 0) else fw[3]
                elif light > -5.5:
                    col = fw[2]
                else:
                    col = fw[1]
                # Subtle vertical wood grain fleck
                if (x * 7 + y * 3) % 13 == 0 and light > -3.0:
                    col = fw[3] if col == fw[4] else fw[2]
                put(img, x, y, col)

    # Pale horizontal crossbar / batten doweled across the front oak lid
    if has_crossbar:
        # y = 16..20, x = 6..24
        hline(img, 7, 23, 16, cr[0])
        # y=17: 3/4 top edge of protruding pale crossbar
        put(img, 6, 17, cr[0])
        for x in range(7, 24):
            put(img, x, 17, cr[6] if x < 17 else cr[5])
        put(img, 24, 17, cr[0])

        # y=18..19: Front face of pale crossbar with dowel pegs pinning each stave
        for y in (18, 19):
            put(img, 6, y, cr[0])
            for x in range(7, 24):
                if y == 18:
                    c = cr[5] if x < 16 else cr[4]
                else:
                    c = cr[4] if x < 15 else cr[3]
                put(img, x, y, c)
            put(img, 24, y, cr[0])

        # Wooden pegs / rivets aligned with oak planks
        for px_peg in (9, 13, 17, 21):
            put(img, px_peg, 18, cr[0])
            put(img, px_peg + 1, 18, cr[6])

        # Bottom outline of pale crossbar + 1px drop shadow on oak staves below
        hline(img, 7, 23, 20, cr[0])
        for x in range(8, 23):
            put(img, x, 21, fw[0] if x % 4 == 0 else w[2])


def make_cask_lid_rack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rd = PAL["red"]
    sl = PAL["steel"]
    asp = PAL["asphalt"]

    # Contact shadow under red rack feet and skids
    hline(img, 3, 29, 30, asp[1])
    hline(img, 2, 29, 29, asp[1])
    hline(img, 4, 28, 29, asp[0])

    # Back red rack corner posts & bottom cradle skids (drawn behind lids)
    fill_rect(img, 4, 14, 7, 22, rd[2])
    vline(img, 4, 14, 22, rd[0])
    hline(img, 4, 7, 13, rd[0])

    fill_rect(img, 25, 14, 28, 22, rd[1])
    vline(img, 28, 14, 22, rd[0])
    hline(img, 25, 28, 13, rd[0])

    # Bottom cradle skids supporting the round cask lids
    for sx in (8, 21):
        fill_rect(img, sx, 26, sx + 2, 28, rd[2])
        vline(img, sx, 26, 28, rd[0])
        vline(img, sx + 2, 26, 28, rd[0])
        hline(img, sx, sx + 2, 29, rd[0])

    # Draw three solid oak cask lids back-to-front with staggered round tops
    # Back lid (top reaches y=2)
    draw_oak_lid(img, cx=17.0, cy=11.5, rx=9.0, ry=8.0, has_crossbar=False)
    # Middle lid (top reaches y=6)
    draw_oak_lid(img, cx=16.0, cy=15.5, rx=9.0, ry=8.0, has_crossbar=False)
    # Front lid (top reaches y=10, bottom peeks at y=28, pale crossbar at y=16..20)
    draw_oak_lid(img, cx=15.0, cy=19.5, rx=9.2, ry=8.2, has_crossbar=True)

    # Short red rack side rails (receding 3/4 steps with divider pegs between lids)
    # Left side stepped 3/4 rail (x=2..6, y=14..21)
    # Divider 1 (between back and middle lid)
    hline(img, 4, 7, 14, rd[0])
    put(img, 4, 15, rd[0])
    put(img, 5, 15, rd[5])
    put(img, 6, 15, rd[4])
    put(img, 7, 15, rd[0])
    for y in (16, 17):
        put(img, 3, y, rd[0])
        put(img, 4, y, rd[4])
        put(img, 5, y, rd[3])
        put(img, 6, y, rd[0])

    # Divider 2 (between middle and front lid)
    put(img, 3, 18, rd[0])
    put(img, 4, 18, rd[5])
    put(img, 5, 18, rd[4])
    put(img, 6, 18, rd[0])
    for y in (19, 20):
        put(img, 2, y, rd[0])
        put(img, 3, y, rd[5])
        put(img, 4, y, rd[4])
        put(img, 5, y, rd[0])

    # Right side stepped 3/4 rail (x=25..29, y=14..21)
    hline(img, 25, 28, 14, rd[0])
    put(img, 25, 15, rd[0])
    put(img, 26, 15, rd[4])
    put(img, 27, 15, rd[3])
    put(img, 28, 15, rd[0])
    for y in (16, 17):
        put(img, 25, y, rd[0])
        put(img, 26, y, rd[3])
        put(img, 27, y, rd[2])
        put(img, 28, y, rd[0])

    put(img, 24, 18, rd[0])
    put(img, 25, 18, rd[4])
    put(img, 26, 18, rd[3])
    put(img, 27, 18, rd[2])
    put(img, 28, 18, rd[0])
    for y in (19, 20):
        put(img, 25, y, rd[0])
        put(img, 26, y, rd[4])
        put(img, 27, y, rd[3])
        put(img, 28, y, rd[2])
        put(img, 29, y, rd[0])

    # Front horizontal retaining bar of short red rack (y=23..27, low so crossbar is clear!)
    hline(img, 5, 26, 23, rd[0])
    for x in range(5, 27):
        put(img, x, 24, rd[5] if x < 17 else rd[4])  # 3/4 lit top plane
        put(img, x, 25, rd[3] if x < 19 else rd[2])  # front face upper
        put(img, x, 26, rd[2] if x < 18 else rd[1])  # front face lower
    hline(img, 5, 26, 27, rd[0])

    # Front left corner post & foot (x=2..5, y=21..29)
    hline(img, 2, 5, 21, rd[0])
    put(img, 2, 22, rd[0])
    put(img, 3, 22, rd[5])
    put(img, 4, 22, rd[5])
    put(img, 5, 22, rd[0])
    for y in range(23, 29):
        put(img, 2, y, rd[0])
        put(img, 3, y, rd[4] if y < 27 else rd[3])
        put(img, 4, y, rd[3] if y < 27 else rd[2])
        put(img, 5, y, rd[0] if y >= 27 else rd[1])
    hline(img, 2, 5, 29, rd[0])

    # Front right corner post & foot (x=26..29, y=21..29)
    hline(img, 26, 29, 21, rd[0])
    put(img, 26, 22, rd[0])
    put(img, 27, 22, rd[4])
    put(img, 28, 22, rd[3])
    put(img, 29, 22, rd[0])
    for y in range(23, 29):
        put(img, 26, y, rd[0] if y >= 27 else rd[1])
        put(img, 27, y, rd[3] if y < 27 else rd[2])
        put(img, 28, y, rd[2] if y < 27 else rd[1])
        put(img, 29, y, rd[0])
    hline(img, 26, 29, 29, rd[0])

    # Hardware bolts on front rack posts
    put(img, 3, 25, sl[5])
    put(img, 4, 25, sl[1])
    put(img, 27, 25, sl[4])
    put(img, 28, 25, sl[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-harbor-engine-telegraph (32x48)
# A broad brass half-disc rises from a flared deck pedestal, with red and cream
# wedges across its front and a black-handled lever above the rim.
# ---------------------------------------------------------------------------
def make_engine_telegraph() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    br = PAL["yellow"]
    rd = PAL["red"]
    cr = PAL["cream"]
    kr = PAL["kuro"]
    sl = PAL["steel"]
    asp = PAL["asphalt"]

    # 1. Soft elliptical contact shadow under deck flange (y=41..46)
    for y in range(40, 47):
        for x in range(2, 30):
            d = ((x - 16.0) / 13.0) ** 2 + ((y - 43.2) / 3.4) ** 2
            if d <= 1.0:
                put(img, x, y, asp[0] if d <= 0.68 else asp[1])

    # 2. Flared deck pedestal base flange (3/4 ellipse: top surface + thick front rim)
    flange_cx, flange_top_cy, flange_bot_cy = 15.5, 40.3, 41.8
    flange_rx, flange_ry = 11.4, 3.4

    for y in range(36, 46):
        for x in range(3, 29):
            dx = (x - flange_cx) / flange_rx
            dt = dx * dx + ((y - flange_top_cy) / flange_ry) ** 2
            db = dx * dx + ((y - flange_bot_cy) / flange_ry) ** 2
            in_flange = (dt <= 1.0) or (db <= 1.0 and flange_top_cy <= y <= flange_bot_cy + flange_ry)
            if not in_flange:
                continue

            # Check outline
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                ndx = (nx - flange_cx) / flange_rx
                ndt = ndx * ndx + ((ny - flange_top_cy) / flange_ry) ** 2
                ndb = ndx * ndx + ((ny - flange_bot_cy) / flange_ry) ** 2
                if not ((ndt <= 1.0) or (ndb <= 1.0 and flange_top_cy <= ny <= flange_bot_cy + flange_ry)):
                    is_edge = True
                    break

            if is_edge:
                put(img, x, y, br[0])
            elif dt <= 1.0:
                # 3/4 top flange surface
                score = (flange_cx - x) * 0.45 + (flange_top_cy - y) * 1.1
                if score > 2.2:
                    col = br[5]
                elif score > -0.5:
                    col = br[4]
                elif score > -3.2:
                    col = br[3]
                else:
                    col = br[2]
                put(img, x, y, col)
            else:
                # Vertical front edge of deck flange
                if x < 12:
                    col = br[4]
                elif x < 17:
                    col = br[3]
                elif x < 22:
                    col = br[2]
                else:
                    col = br[1]
                put(img, x, y, col)

    # Deck mounting bolts around the 3/4 elliptical flange
    bolts = [(6, 40), (10, 42), (16, 43), (21, 42), (25, 40), (9, 38), (22, 38)]
    for bx, by in bolts:
        put(img, bx, by, sl[5] if bx < 18 else sl[4])
        put(img, bx + 1, by, sl[1])

    # 3. Smoothly flared cylindrical brass pedestal column (y=27..41)
    for y in range(28, 41):
        if y in (28, 29):
            hw = 5.4  # Upper neck collar under half-disc
        elif y in (33, 34):
            hw = 5.5  # Decorative mid-column brass ring
        else:
            t_y = max(0.0, (y - 30.0) / 10.0)
            hw = 4.1 + 3.9 * (t_y ** 1.65)

        x_min = int(math.ceil(15.5 - hw))
        x_max = int(math.floor(15.5 + hw))
        span = max(1, x_max - x_min)

        for x in range(x_min, x_max + 1):
            if x == x_min or x == x_max:
                # Blend bottom flare cleanly onto brass base flange without dark cut
                if y >= 39 and x_min < x < x_max:
                    col = br[2]
                elif y == 40:
                    col = br[1] if x > 15 else br[2]
                else:
                    col = br[0]
            else:
                u = (x - x_min) / span
                if u < 0.22:
                    col = br[3]
                elif u < 0.44:
                    col = br[5]
                elif u < 0.65:
                    col = br[4]
                elif u < 0.84:
                    col = br[2]
                else:
                    col = br[1]
                if y in (28, 33) and 0.15 < u < 0.75:
                    col = br[5] if u < 0.5 else br[4]
                elif y in (29, 34) and u > 0.45:
                    col = br[1]
            put(img, x, y, col)

    # Curved 3/4 elliptical base fillet where flared shaft meets flange
    for x in range(8, 24):
        fy = 40 + (1 if 11 <= x <= 20 else 0)
        put(img, x, fy, br[2] if x < 17 else br[1])

    # 4. Broad brass half-disc casing (x=2..29, y=7..27)
    # Back arch centered at (15.5, 20.5), Front arch centered at (15.5, 25.0) -> 4.5px deep 3/4 top barrel!
    hc_x = 15.5
    back_y = 20.5
    front_y = 25.0
    rx_outer = 13.6
    ry_outer = 13.0

    def in_half_disc(px: int, py: int) -> bool:
        if py > 27 or py < 7 or px < 2 or px > 29:
            return False
        # Flat bottom sill chord (y=25..27)
        if 25 <= py <= 27 and 2 <= px <= 29:
            if py == 27 and (px == 2 or px == 29):
                return False
            return True
        dx = (px - hc_x) / rx_outer
        if abs(dx) > 1.0:
            return False
        # Front upper semicircle
        if py <= front_y and (dx * dx + ((py - front_y) / ry_outer) ** 2) <= 1.0:
            return True
        # Back upper semicircle (3/4 top barrel)
        if py <= back_y and (dx * dx + ((py - back_y) / ry_outer) ** 2) <= 1.0:
            return True
        # Side wall tangent between back_y and front_y
        if back_y < py <= front_y and abs(dx) <= 1.0:
            return True
        return False

    for y in range(7, 28):
        for x in range(2, 30):
            if not in_half_disc(x, y):
                continue

            # Outer silhouette outline in yellow[0]
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not in_half_disc(nx, ny):
                    is_outline = True
                    break

            if is_outline:
                put(img, x, y, br[0])
                continue

            dx_n = (x - hc_x) / rx_outer
            dy_f = (y - front_y) / ry_outer
            r_front = math.hypot(dx_n, dy_f)

            # Bottom horizontal brass sill (y=25..26)
            if y >= 25:
                if y == 25 and 5 <= x <= 26:
                    put(img, x, y, br[0])  # Inner bottom dial border
                else:
                    if x < 11:
                        col = br[4]
                    elif x < 19:
                        col = br[5] if y == 26 else br[4]
                    elif x < 24:
                        col = br[3]
                    else:
                        col = br[2]
                    put(img, x, y, col)
                continue

            # Top curved 3/4 brass barrel surface (outside front arch: r_front > 1.0)
            if r_front > 1.0:
                if x < 10:
                    col = br[4]
                elif x < 18:
                    col = br[5]
                elif x < 23:
                    col = br[3]
                elif x < 26:
                    col = br[2]
                else:
                    col = br[1]
                put(img, x, y, col)
                continue

            # Front bezel ridge & frame (0.77 <= r_front <= 1.0)
            if r_front >= 0.84:
                # Front arch bevel highlight separating top barrel from front face
                if r_front >= 0.92 and x < 22:
                    col = br[5] if x < 17 else br[4]
                else:
                    col = br[4] if x < 16 else (br[3] if x < 23 else br[2])
                put(img, x, y, col)
                continue

            if r_front >= 0.76:
                # Crisp dark brass inner bezel ring framing the dial wedges
                put(img, x, y, br[0])
                continue

            # 5. Red and cream radial wedges across the semicircular dial face!
            dial_dx = x - hc_x
            dial_dy = 24.8 - y
            theta = math.degrees(math.atan2(dial_dy / 9.6, -dial_dx / 10.3))
            theta = max(0.0, min(179.99, theta))
            wedge_idx = int(theta // 36.0)  # 5 bold wedges: Red, Cream, Red, Cream, Red

            overhang_shadow = (r_front > 0.67 and y < 22)
            right_shade = (x > 20)

            if wedge_idx in (0, 2, 4):
                # Red wedge
                if overhang_shadow:
                    col = rd[1] if right_shade else rd[2]
                elif right_shade:
                    col = rd[2]
                elif x < 14 and y < 21:
                    col = rd[4]
                else:
                    col = rd[3]
                # Tiny dark telegraph order mark in middle of wedge
                if 0.45 < r_front < 0.56 and abs((theta % 36.0) - 18.0) < 5.5:
                    col = rd[0]
            else:
                # Cream wedge
                if overhang_shadow:
                    col = cr[3] if right_shade else cr[4]
                elif right_shade:
                    col = cr[4]
                elif x < 16:
                    col = cr[6]
                else:
                    col = cr[5]
                # Tiny dark telegraph order mark in middle of wedge
                if 0.45 < r_front < 0.56 and abs((theta % 36.0) - 18.0) < 5.5:
                    col = cr[1]

            put(img, x, y, col)

    # Recessed dark lever slot curving along the 3/4 top brass barrel plane
    for x in range(11, 22):
        dx_s = (x - hc_x) / rx_outer
        y_mid = int(round(22.7 - ry_outer * math.sqrt(max(0.0, 1.0 - dx_s * dx_s))))
        put(img, x, y_mid, kr[0])
        put(img, x, y_mid + 1, kr[1] if x < 17 else kr[0])

    # Dark order indicator needle on dial pointing to upper-right cream wedge (matching lever)
    needle_pts = [(16, 23), (17, 22), (17, 21), (18, 20), (19, 19), (19, 18)]
    for nx, ny in needle_pts:
        put(img, nx, ny, kr[0])

    # Central brass pointer hub at base of dial (x=13..18, y=23..25)
    hline(img, 14, 17, 22, br[0])
    put(img, 13, 23, br[0])
    put(img, 14, 23, br[5])
    put(img, 15, 23, br[4])
    put(img, 16, 23, br[3])
    put(img, 17, 23, br[2])
    put(img, 18, 23, br[0])

    put(img, 13, 24, br[0])
    put(img, 14, 24, br[4])
    put(img, 15, 24, br[3])
    put(img, 16, 24, br[3])
    put(img, 17, 24, br[1])
    put(img, 18, 24, br[0])

    # 6. Black-handled lever rising clearly above the curved brass rim (y=1..10)
    # Brass lever arm emerging from top slot at x=18..19, y=9..10 up to y=6
    put(img, 17, 9, br[0])
    put(img, 18, 9, br[4])
    put(img, 19, 9, br[2])
    put(img, 20, 9, br[0])

    put(img, 18, 8, br[0])
    put(img, 19, 8, br[5])
    put(img, 20, 8, br[3])
    put(img, 21, 8, br[0])

    put(img, 18, 7, br[0])
    put(img, 19, 7, br[5])
    put(img, 20, 7, br[3])
    put(img, 21, 7, br[0])

    put(img, 19, 6, br[0])
    put(img, 20, 6, br[4])
    put(img, 21, 6, br[3])
    put(img, 22, 6, br[0])

    # Chunky black cylindrical grip handle above the rim (x=17..24, y=1..5)
    hline(img, 18, 23, 1, kr[0])

    put(img, 17, 2, kr[0])
    for x in range(18, 22):
        put(img, x, 2, kr[5])
    put(img, 22, 2, kr[4])
    put(img, 23, 2, kr[3])
    put(img, 24, 2, kr[0])

    put(img, 17, 3, kr[0])
    for x in range(18, 21):
        put(img, x, 3, kr[3])
    for x in range(21, 24):
        put(img, x, 3, kr[2])
    put(img, 24, 3, kr[0])

    put(img, 17, 4, kr[0])
    for x in range(18, 24):
        put(img, x, 4, kr[1])
    put(img, 24, 4, kr[0])

    hline(img, 18, 23, 5, kr[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-cargo-pitchers", (48, 32), make_cargo_pitchers()),
        ("fa-harbor-cask-lid-rack", (32, 32), make_cask_lid_rack()),
        ("fa-harbor-engine-telegraph", (32, 48), make_engine_telegraph()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()