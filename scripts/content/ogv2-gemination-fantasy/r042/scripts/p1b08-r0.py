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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_pineapple_half_body(img: Image.Image, x0: int, y0: int, crown_right: bool) -> None:
    """Draws a 16x11 lengthwise pineapple half lying cut-side up in 3/4 view."""
    yel = PAL["yellow"]
    org = PAL["orange"]
    crm = PAL["cream"]

    # Width 16: x0..x0+15, Height 11: y0..y0+10
    # y0: top outline
    hspan(img, y0, x0 + 3, x0 + 12, yel[0])

    # y0+1..y0+5: broad flat golden cut-side top plane
    row_spans = [
        (y0 + 1, 1, 14),
        (y0 + 2, 0, 15),
        (y0 + 3, 0, 15),
        (y0 + 4, 0, 15),
        (y0 + 5, 0, 15),
        (y0 + 6, 1, 14),
    ]
    for ry, lx, rx in row_spans:
        for dx in range(lx, rx + 1):
            px = x0 + dx
            is_left_border = dx == lx
            is_right_border = dx == rx
            if is_left_border and not (not crown_right and ry in (y0 + 2, y0 + 3, y0 + 4, y0 + 5)):
                put(img, px, ry, yel[0])
            elif is_right_border and not (crown_right and ry in (y0 + 2, y0 + 3, y0 + 4, y0 + 5)):
                put(img, px, ry, yel[0])
            else:
                # Juicy gold flesh shading (top-left brighter)
                if ry == y0 + 3:
                    # Central lengthwise fibrous core bar
                    c = crm[5] if 3 <= dx <= 10 else yel[5]
                elif ry == y0 + 1:
                    c = yel[5] if dx < 9 else yel[4]
                elif ry == y0 + 2:
                    c = yel[4] if (dx % 3 != 0) else yel[5]
                elif ry == y0 + 4:
                    c = yel[4] if dx < 10 else yel[3]
                elif ry == y0 + 5:
                    c = yel[3] if (dx % 3 != 1) else yel[4]
                else:
                    # y0+6: front cut rim edge transitioning to rind
                    c = org[4] if dx < 8 else yel[3]
                put(img, px, ry, c)

    # Small brown-amber pineapple seed/eye notches along the cut rim perimeter
    for ex in (x0 + 3, x0 + 6, x0 + 9, x0 + 12):
        put(img, ex, y0 + 1, yel[2])
        put(img, ex + 1, y0 + 6, org[2])
    if crown_right:
        put(img, x0 + 1, y0 + 3, yel[2])
        put(img, x0 + 1, y0 + 5, org[2])
    else:
        put(img, x0 + 14, y0 + 3, yel[2])
        put(img, x0 + 14, y0 + 5, org[2])

    # y0+7..y0+9: 3/4 curved front face showing diamond-patterned rough outer rind
    rind_rows = [
        (y0 + 7, 0, 15),
        (y0 + 8, 1, 14),
        (y0 + 9, 2, 13),
    ]
    for ry, lx, rx in rind_rows:
        for dx in range(lx, rx + 1):
            px = x0 + dx
            if dx == lx or dx == rx:
                put(img, px, ry, org[0])
            else:
                # Crisscross pineapple bract scales shaded left-to-right
                parity = (dx + (ry - y0)) % 2
                if ry == y0 + 9:
                    c = org[2] if parity == 0 and dx < 9 else org[1]
                else:
                    if parity == 0:
                        c = org[4] if dx < 6 else (org[3] if dx < 11 else org[2])
                    else:
                        c = yel[1] if dx < 8 else org[1]
                put(img, px, ry, c)

    # y0+10: bottom outline of rind
    hspan(img, y0 + 10, x0 + 3, x0 + 12, org[0])


def draw_pineapple_crown(img: Image.Image, base_x: int, top_y: int, point_right: bool) -> None:
    """Draws a 14x12 jagged green pineapple crown pointing right or left."""
    fol = PAL["foliage"]
    # Relative rows dy = 0..11, dx = 0..13 from attachment base (dx=0) outward to tip (dx=13)
    # Values are shade indices in PAL["foliage"]
    crown_rows = [
        # dy=0: top sharp leaf tip
        {6: 0, 7: 5, 8: 0},
        # dy=1
        {3: 0, 4: 4, 5: 5, 6: 6, 7: 0},
        # dy=2: notch + upper-mid long spike tip
        {1: 0, 2: 3, 3: 4, 4: 5, 5: 3, 6: 0, 8: 0, 9: 5, 10: 6, 11: 5, 12: 0},
        # dy=3
        {0: 0, 1: 2, 2: 4, 3: 5, 4: 3, 5: 1, 6: 4, 7: 5, 8: 5, 9: 4, 10: 3, 11: 0},
        # dy=4: deep jagged V-notch on outer edge
        {0: 1, 1: 3, 2: 5, 3: 6, 4: 4, 5: 3, 6: 4, 7: 3, 8: 2, 9: 0},
        # dy=5
        {0: 2, 1: 4, 2: 5, 3: 4, 4: 2, 5: 4, 6: 5, 7: 5, 8: 6, 9: 5, 10: 4, 11: 0},
        # dy=6: center hero spike reaching dx=13
        {0: 1, 1: 3, 2: 4, 3: 5, 4: 6, 5: 4, 6: 3, 7: 4, 8: 5, 9: 4, 10: 4, 11: 5, 12: 3, 13: 0},
        # dy=7: deep jagged notch below center spike
        {0: 1, 1: 2, 2: 3, 3: 4, 4: 3, 5: 1, 6: 2, 7: 3, 8: 3, 9: 2, 10: 1, 11: 0},
        # dy=8: lower-mid spike reaching dx=12
        {0: 0, 1: 2, 2: 3, 3: 4, 4: 2, 5: 3, 6: 4, 7: 4, 8: 3, 9: 2, 10: 3, 11: 2, 12: 0},
        # dy=9
        {0: 0, 1: 1, 2: 2, 3: 3, 4: 2, 5: 1, 6: 2, 7: 3, 8: 2, 9: 1, 10: 0},
        # dy=10: lower jagged spike + 3/4 underside thickness
        {2: 0, 3: 1, 4: 2, 5: 3, 6: 2, 7: 1, 8: 0},
        # dy=11
        {5: 0, 6: 1, 7: 2, 8: 0},
    ]

    for dy, row_map in enumerate(crown_rows):
        py = top_y + dy
        for dx, shade in row_map.items():
            px = (base_x + dx) if point_right else (base_x - dx)
            # Adjust slight left-vs-right light intensity while preserving top-down lighting
            adj_shade = shade
            if not point_right and shade in (3, 4) and dy < 6 and dx > 7:
                adj_shade = shade + 1
            put(img, px, py, fol[adj_shade])


def build_split_pineapple() -> Image.Image:
    """fa-market-split-pineapple: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    dw = PAL["darkwood"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadow under the low dark board (shifted slightly bottom-right)
    hspan(img, 30, 4, 29, asp[0])
    hspan(img, 30, 6, 27, ink[0])
    for sy in range(7, 30):
        put(img, 30, sy, asp[0])
    put(img, 29, 29, ink[0])

    # Low dark board: top surface x=2..29, y=4..26; front face y=27..29
    draw.rectangle([3, 5, 28, 26], fill=dw[3])
    # Outline of board top & sides
    hspan(img, 4, 3, 28, dw[0])
    for by in range(5, 29):
        put(img, 2, by, dw[0])
        put(img, 29, by, dw[0])

    # Top-left rim highlight & horizontal wood grain on dark board
    hspan(img, 5, 3, 23, dw[4])
    hspan(img, 5, 4, 11, dw[5])
    for by in range(5, 21):
        put(img, 3, by, dw[4])
    for gy in (9, 14, 19, 24):
        for gx in range(4, 28):
            if (gx + gy) % 5 != 0:
                put(img, gx, gy, dw[2] if gx > 14 else dw[4])
    # Subtle carved side handle grooves on board ends
    for hy in range(13, 19):
        put(img, 3, hy, dw[1])
        put(img, 28, hy, dw[1])

    # Front thickness of the low dark board (3/4 front plane: y=26..29)
    hspan(img, 26, 3, 18, dw[4])
    hspan(img, 26, 19, 28, dw[3])
    for bx in range(3, 29):
        put(img, bx, 27, dw[2] if bx < 16 else dw[1])
        put(img, bx, 28, dw[1] if (bx % 4 != 0) else dw[2])
    hspan(img, 29, 3, 28, dw[0])

    # Ambient contact shadows of the two pineapple halves cast onto the dark board
    hspan(img, 14, 5, 25, dw[1])
    hspan(img, 26, 7, 26, dw[1])
    hspan(img, 25, 14, 27, dw[1])

    # Upper lengthwise pineapple half: golden fruit on left (x=3..18, y=3..13), crown pointing right
    draw_pineapple_half_body(img, x0=3, y0=3, crown_right=True)
    draw_pineapple_crown(img, base_x=17, top_y=2, point_right=True)

    # Lower lengthwise pineapple half: crown pointing left, golden fruit on right (x=13..28, y=15..25)
    draw_pineapple_half_body(img, x0=13, y0=15, crown_right=False)
    draw_pineapple_crown(img, base_x=14, top_y=14, point_right=False)

    return img


def draw_baguette_loaf(
    img: Image.Image,
    x0: int,
    x1: int,
    y_top: int,
    has_full_front: bool,
    slash_xs: list[int],
    top_is_crease: bool,
) -> None:
    """Draws one long horizontal scored golden baguette loaf in 3/4 view."""
    fw = PAL["floorwood"]
    org = PAL["orange"]
    crm = PAL["cream"]

    # Top outline / inter-loaf crease
    for x in range(x0 + 2, x1 - 1):
        if top_is_crease and (x0 + 4 <= x <= x1 - 4):
            put(img, x, y_top, fw[1])
        else:
            put(img, x, y_top, fw[0])

    # Tapered golden ends outline
    put(img, x0 + 1, y_top + 1, fw[0])
    put(img, x0, y_top + 2, fw[0])
    put(img, x1 - 1, y_top + 1, fw[0])
    put(img, x1, y_top + 2, fw[0])

    # Row y_top + 1: bright golden baked top plane
    for x in range(x0 + 2, x1 - 1):
        if x < x0 + 6:
            c = org[5] if x > x0 + 3 else fw[5]
        elif x > x1 - 6:
            c = fw[4] if x < x1 - 3 else fw[3]
        else:
            c = fw[5] if x < (x0 + x1) // 2 + 4 else org[4]
        put(img, x, y_top + 1, c)

    # Row y_top + 2: rich warm golden upper-front curve
    for x in range(x0 + 1, x1):
        if x == x0 + 1:
            c = fw[4]
        elif x == x1 - 1:
            c = fw[2]
        elif x < x0 + 5:
            c = org[4]
        elif x > x1 - 5:
            c = fw[3]
        else:
            c = fw[4] if x < (x0 + x1) // 2 + 6 else fw[3]
        put(img, x, y_top + 2, c)

    # Diagonal pale creamy score slashes across the top crust
    for sx in slash_xs:
        if x0 + 3 <= sx <= x1 - 5:
            put(img, sx - 1, y_top + 1, org[5])
            put(img, sx, y_top + 1, crm[6] if sx < 28 else crm[5])
            put(img, sx + 1, y_top + 1, crm[4])
            put(img, sx + 1, y_top + 2, crm[5] if sx < 28 else crm[4])
            put(img, sx + 2, y_top + 2, fw[2])

    if has_full_front:
        # Row y_top + 3: shaded rounded front crust face + tapered end bottoms
        put(img, x0 + 1, y_top + 3, fw[0])
        put(img, x1 - 1, y_top + 3, fw[0])
        for x in range(x0 + 2, x1 - 1):
            c = fw[3] if x < 22 else fw[2]
            if x > x1 - 6:
                c = fw[1]
            put(img, x, y_top + 3, c)
        # Row y_top + 4: bottom crust outline
        hspan(img, y_top + 4, x0 + 2, x1 - 2, fw[0])
    else:
        # Overlapped lower overhanging tip outlines (outside narrower neighbor loaf)
        put(img, x0 + 1, y_top + 3, fw[0])
        put(img, x0 + 2, y_top + 3, fw[0])
        put(img, x1 - 2, y_top + 3, fw[0])
        put(img, x1 - 1, y_top + 3, fw[0])


def build_baguette_sled() -> Image.Image:
    """fa-market-baguette-sled: 48x16 px."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    red = PAL["red"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadows under the two runners and open sled arch
    hspan(img, 15, 10, 16, ink[0])
    hspan(img, 15, 31, 37, ink[0])
    put(img, 9, 15, asp[0])
    put(img, 38, 15, asp[0])
    hspan(img, 14, 16, 19, asp[0])
    hspan(img, 14, 28, 31, asp[0])

    # 2. Rear top edge of the short red delivery sled & rear runner tails (y=0..2)
    hspan(img, 0, 11, 36, red[0])
    for x in range(12, 36):
        if x in (17, 22, 26, 31):
            put(img, x, 1, red[1])  # slatted plank gaps
        elif x < 24:
            put(img, x, 1, red[4])
        else:
            put(img, x, 1, red[3])
    # Rear runner tips flanking the deck
    put(img, 11, 1, red[0])
    put(img, 12, 1, red[5])
    put(img, 35, 1, red[2])
    put(img, 36, 1, red[0])
    put(img, 11, 2, red[0])
    put(img, 36, 2, red[0])

    # 3. Three long scored loaves riding crosswise, overhanging both runners (x=1..46)
    # Loaf 1 (back): x=3..44, y=2..5
    draw_baguette_loaf(
        img,
        x0=3,
        x1=44,
        y_top=2,
        has_full_front=False,
        slash_xs=[8, 14, 20, 26, 32, 38],
        top_is_crease=False,
    )
    # Loaf 2 (middle, longest overhang): x=1..46, y=5..8
    draw_baguette_loaf(
        img,
        x0=1,
        x1=46,
        y_top=5,
        has_full_front=False,
        slash_xs=[5, 11, 17, 23, 29, 35, 41],
        top_is_crease=True,
    )
    # Loaf 3 (front, full 3/4 depth): x=2..45, y=8..12
    draw_baguette_loaf(
        img,
        x0=2,
        x1=45,
        y_top=8,
        has_full_front=True,
        slash_xs=[6, 15, 21, 27, 32, 40],
        top_is_crease=True,
    )

    # 4. Front deck & runner undercarriage of the short red delivery sled (y=12..15)
    # Front slatted red deck face at y=12..13
    put(img, 11, 12, red[0])
    put(img, 36, 12, red[0])
    for x in range(12, 36):
        if x in (17, 22, 26, 31):
            put(img, x, 12, red[1])
        else:
            put(img, x, 12, red[4] if x < 24 else red[3])

    # Raised sled arch at y=13: struts on left/right, recessed shadow beam in center
    hspan(img, 13, 15, 32, red[0])
    hspan(img, 13, 17, 30, ink[0])
    # Left runner base & steel blade (x=10..15, y=13..15)
    hspan(img, 13, 11, 14, red[3])
    put(img, 10, 13, red[0])
    put(img, 15, 13, red[0])
    put(img, 10, 14, stl[0])
    put(img, 11, 14, stl[5])
    put(img, 12, 14, stl[4])
    put(img, 13, 14, stl[3])
    put(img, 14, 14, stl[2])
    put(img, 15, 14, stl[0])
    # Right runner base & steel blade (x=32..37, y=13..15)
    hspan(img, 13, 33, 36, red[2])
    put(img, 32, 13, red[0])
    put(img, 37, 13, red[0])
    put(img, 32, 14, stl[0])
    put(img, 33, 14, stl[3])
    put(img, 34, 14, stl[3])
    put(img, 35, 14, stl[2])
    put(img, 36, 14, stl[1])
    put(img, 37, 14, stl[0])

    # 5. Two upturned front runners curling up in C-scrolls (y=7..13) in front of the loaves
    # Left upturned runner (x=9..13) - loaves overhang to the left at x=1..8
    left_runner_pixels = [
        (11, 7, red[0]), (12, 7, red[0]),
        (10, 8, red[0]), (11, 8, red[5]), (12, 8, red[4]), (13, 8, red[0]),
        (9, 9, red[0]), (10, 9, red[5]), (11, 9, red[4]), (12, 9, red[0]),
        (9, 10, stl[0]), (10, 10, red[5]), (11, 10, red[3]), (12, 10, red[0]),
        (9, 11, stl[4]), (10, 11, red[4]), (11, 11, red[3]), (12, 11, red[0]),
        (9, 12, stl[0]), (10, 12, stl[4]), (11, 12, red[4]), (12, 12, red[2]),
        (10, 13, stl[4]), (11, 13, red[3]),
    ]
    for px, py, col in left_runner_pixels:
        put(img, px, py, col)

    # Right upturned runner (x=34..38) - loaves overhang to the right at x=39..46
    right_runner_pixels = [
        (35, 7, red[0]), (36, 7, red[0]),
        (34, 8, red[0]), (35, 8, red[4]), (36, 8, red[3]), (37, 8, red[0]),
        (35, 9, red[0]), (36, 9, red[4]), (37, 9, red[3]), (38, 9, red[0]),
        (35, 10, red[0]), (36, 10, red[3]), (37, 10, red[2]), (38, 10, stl[0]),
        (35, 11, red[0]), (36, 11, red[3]), (37, 11, red[2]), (38, 11, stl[3]),
        (35, 12, red[2]), (36, 12, red[3]), (37, 12, stl[3]), (38, 12, stl[0]),
        (36, 13, red[2]), (37, 13, stl[2]),
    ]
    for px, py, col in right_runner_pixels:
        put(img, px, py, col)

    return img


def draw_leaf_parcel(img: Image.Image, cx: int, flip_fold: bool) -> None:
    """Draws one plump 9x11 triangular dark-green leaf parcel with crossed pale straw bands."""
    fol = PAL["foliage"]
    grn = PAL["green"]
    stw = PAL["straw"]
    crm = PAL["cream"]

    # Triangular parcel silhouette rows: y = 1..11, dx relative to cx
    # y=1: peaked top outline (straw band crests at dx=-1, +1)
    put(img, cx - 1, 1, stw[0])
    put(img, cx, 1, fol[0])
    put(img, cx + 1, 1, stw[0])

    # y=2..4: 3/4 sloped upper/top planes converging at the peaked top ridge
    # y=2 (dx = -2..2)
    put(img, cx - 2, 2, fol[0])
    put(img, cx - 1, 2, stw[5])  # pale straw band left-top
    put(img, cx, 2, fol[4])      # peaked dark green top ridge
    put(img, cx + 1, 2, stw[4])  # pale straw band right-top
    put(img, cx + 2, 2, fol[0])

    # y=3 (dx = -3..3)
    put(img, cx - 3, 3, fol[0])
    put(img, cx - 2, 3, fol[5])  # top-left leaf highlight
    put(img, cx - 1, 3, fol[4])
    put(img, cx, 3, crm[5])      # pale straw X-crossing knot on peaked top
    put(img, cx + 1, 3, fol[3])
    put(img, cx + 2, 3, fol[2])
    put(img, cx + 3, 3, fol[0])

    # y=4 (dx = -3..3)
    put(img, cx - 3, 4, fol[0])
    put(img, cx - 2, 4, fol[4])
    put(img, cx - 1, 4, stw[5])  # band crossing down-left
    put(img, cx, 4, fol[3])      # front apex of 3/4 top bevel
    put(img, cx + 1, 4, stw[4])  # band crossing down-right
    put(img, cx + 2, 4, fol[2])
    put(img, cx + 3, 4, fol[0])

    # y=5 (dx = -4..4): transition from upper slopes to plump triangular front face
    put(img, cx - 4, 5, fol[0])
    put(img, cx - 3, 5, fol[4])
    put(img, cx - 2, 5, stw[4])  # left straw band
    put(img, cx - 1, 5, fol[3])
    put(img, cx, 5, fol[2])
    put(img, cx + 1, 5, fol[2])
    put(img, cx + 2, 5, stw[3])  # right straw band
    put(img, cx + 3, 5, fol[1])
    put(img, cx + 4, 5, fol[0])

    # y=6 (dx = -4..4): straw bands tuck around the outer left and right edges
    put(img, cx - 4, 6, stw[0])
    put(img, cx - 3, 6, stw[3])
    put(img, cx - 2, 6, fol[3])
    put(img, cx - 1, 6, fol[3] if not flip_fold else fol[2])
    put(img, cx, 6, fol[1])
    put(img, cx + 1, 6, fol[2])
    put(img, cx + 2, 6, fol[1])
    put(img, cx + 3, 6, stw[2])
    put(img, cx + 4, 6, stw[0])

    # y=7..9 (dx = -4..4): plump dark green rhubarb-leaf wrapped front face with diagonal fold seam
    for ry in (7, 8, 9):
        put(img, cx - 4, ry, fol[0])
        put(img, cx + 4, ry, fol[0])
        for dx in range(-3, 4):
            # Base 3D volume shading across plump front face
            if ry == 7:
                c = fol[3] if dx <= -2 else (fol[2] if dx <= 1 else fol[1])
            elif ry == 8:
                c = fol[3] if dx == -3 else (grn[2] if dx == -2 else (fol[2] if dx <= 0 else fol[1]))
            else:
                c = fol[2] if dx <= -1 else fol[1]

            # Diagonal overlapping rhubarb-leaf fold crease & subtle rib highlight
            seam_dx = (ry - 7) if not flip_fold else -(ry - 7)
            if dx == seam_dx:
                c = fol[0] if ry == 9 else fol[1]
            elif dx == seam_dx - 1 and ry < 9:
                c = fol[3]
            put(img, cx + dx, ry, c)

    # y=10 (dx = -3..3): rounded lower base nestled inside the reed tray
    put(img, cx - 3, 10, fol[0])
    put(img, cx - 2, 10, fol[2])
    put(img, cx - 1, 10, fol[1])
    put(img, cx, 10, fol[1])
    put(img, cx + 1, 10, fol[1])
    put(img, cx + 2, 10, fol[0])
    put(img, cx + 3, 10, fol[0])

    # y=11 (dx = -2..2): bottom outline resting on the tray mat
    hspan(img, 11, cx - 2, cx + 2, fol[0])


def build_rhubarb_leaf_parcels() -> Image.Image:
    """fa-market-rhubarb-leaf-parcels: 32x16 px."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    stw = PAL["straw"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the low reed tray
    hspan(img, 15, 3, 29, asp[0])
    hspan(img, 15, 5, 27, ink[0])
    for sy in range(9, 15):
        put(img, 30, sy, asp[0])
    put(img, 29, 14, ink[0])

    # 2. Low woven reed tray: x=1..29, y=6..14
    # Back rim visible between triangular parcel peaks
    hspan(img, 6, 3, 27, stw[0])
    for x in range(3, 28):
        put(img, x, 7, stw[3] if x < 18 else stw[2])
    put(img, 2, 7, stw[0])
    put(img, 28, 7, stw[0])

    # Tray side rims and woven interior bed (y=8..11)
    for y in range(8, 12):
        put(img, 1, y, stw[0])
        put(img, 2, y, stw[4] if y < 10 else stw[3])
        for x in range(3, 28):
            put(img, x, y, stw[2] if (x + y) % 2 == 0 else stw[1])
        put(img, 28, y, stw[2] if y < 10 else stw[1])
        put(img, 29, y, stw[0])

    # 3. Three plump triangular dark-green leaf parcels with crossed pale straw bands
    draw_leaf_parcel(img, cx=6, flip_fold=False)
    draw_leaf_parcel(img, cx=15, flip_fold=True)
    draw_leaf_parcel(img, cx=24, flip_fold=False)

    # 4. Front woven rim & front face of the low reed tray (y=12..14) overlapping parcel bases
    # y=12: top plane of front woven reed rim
    put(img, 1, 12, stw[0])
    put(img, 29, 12, stw[0])
    for x in range(2, 29):
        if x % 4 == 1:
            c = stw[1]  # reed binding notch
        elif x < 16:
            c = stw[4] if (x % 2 == 0) else stw[3]
        else:
            c = stw[3] if (x % 2 == 0) else stw[2]
        put(img, x, 12, c)

    # y=13: 3/4 front face thickness of woven reed tray
    put(img, 1, 13, stw[0])
    put(img, 29, 13, stw[0])
    for x in range(2, 29):
        if x % 4 == 3:
            c = stw[0] if x > 20 else stw[1]
        elif x < 14:
            c = stw[3] if (x % 4 == 0) else stw[2]
        else:
            c = stw[2] if (x % 2 == 1) else stw[1]
        put(img, x, 13, c)

    # y=14: bottom outline of low reed tray
    hspan(img, 14, 2, 28, stw[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-split-pineapple", (32, 32), build_split_pineapple()),
        ("fa-market-baguette-sled", (48, 16), build_baguette_sled()),
        ("fa-market-rhubarb-leaf-parcels", (32, 16), build_rhubarb_leaf_parcels()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()