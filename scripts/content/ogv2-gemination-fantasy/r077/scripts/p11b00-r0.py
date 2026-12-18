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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}
TRANSPARENT = (0, 0, 0, 0)


def pset(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        pset(img, x, y, col)


def in_ellipse(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> bool:
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def draw_wood_slat(img: Image.Image, x0: int, x1: int, y0: int) -> None:
    """Draws a 4px-tall horizontal cedar packboard slat in 3/4 view (top bevel + front plank)."""
    c = PAL["cedar"]
    # Top/back outline
    hline(img, x0 + 1, x1 - 1, y0, c[0])
    # 3/4 top thickness plane (lit from top-left)
    for x in range(x0 + 1, x1):
        col = c[6] if x < (x0 + x1) // 2 else c[5]
        pset(img, x, y0 + 1, col)
    # Front plank face with subtle wood grain
    for x in range(x0 + 1, x1):
        if x in (x0 + 3, x1 - 4):
            col = c[3]
        elif x < (x0 + x1) // 2 + 2:
            col = c[4]
        else:
            col = c[3]
        pset(img, x, y0 + 2, col)
    # Bottom outline
    hline(img, x0 + 1, x1 - 1, y0 + 3, c[0])
    # End caps
    for dy in range(1, 3):
        pset(img, x0, y0 + dy, c[0])
        pset(img, x1, y0 + dy, c[0])
    pset(img, x0 + 1, y0 + 2, c[5])
    pset(img, x1 - 1, y0 + 2, c[2])


def draw_leather_lashing(img: Image.Image, x0: int, y0: int, lit_left: bool = True) -> None:
    """Draws a 3x4 wrapped leather joint binding on a wooden crossbar."""
    ch = PAL["cha"]
    for dx in range(3):
        pset(img, x0 + dx, y0, ch[0])
        pset(img, x0 + dx, y0 + 3, ch[0])
    pset(img, x0, y0 + 1, ch[5] if lit_left else ch[4])
    pset(img, x0 + 1, y0 + 1, ch[4] if lit_left else ch[3])
    pset(img, x0 + 2, y0 + 1, ch[3] if lit_left else ch[2])
    pset(img, x0, y0 + 2, ch[3] if lit_left else ch[2])
    pset(img, x0 + 1, y0 + 2, ch[4])
    pset(img, x0 + 2, y0 + 2, ch[1])


def draw_skillet_sling() -> Image.Image:
    """
    32x32 px: Wooden A-frame pack board with leather straps and a round black
    cast-iron skillet with a long handle strapped flat across its front (3/4 top-down).
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    fw = PAL["floorwood"]
    kuro = PAL["kuro"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow under A-frame legs & lower pack shelf (opaque dark shades)
    hline(img, 3, 9, 29, asp[0])
    hline(img, 4, 8, 30, pav[0])
    hline(img, 22, 28, 29, asp[0])
    hline(img, 23, 27, 30, pav[0])
    hline(img, 9, 22, 28, pav[0])
    hline(img, 10, 21, 29, pav[0])

    # 2. Rear leather shoulder harness straps peeking behind the A-frame rails (3D depth)
    for y in range(10, 14):
        pset(img, 5, y, cha[0])
        pset(img, 6, y, cha[2])
        pset(img, 7, y, cha[3])
        pset(img, 24, y, cha[2])
        pset(img, 25, y, cha[1])
        pset(img, 26, y, cha[0])
    for y in range(18, 23):
        pset(img, 3, y, cha[0])
        pset(img, 4, y, cha[2])
        pset(img, 5, y, cha[1])
        pset(img, 26, y, cha[1])
        pset(img, 27, y, cha[1])
        pset(img, 28, y, cha[0])

    # 3. Angled wooden A-frame uprights (left & right timber rails widening top -> bottom)
    for y in range(4, 29):
        t = (y - 4) / 24.0
        xl = int(round(10.0 - t * 5.8))
        xr = int(round(19.0 + t * 5.8))

        # Left upright (4px wide, top-left lit)
        pset(img, xl, y, cedar[0])
        pset(img, xl + 1, y, cedar[5])
        pset(img, xl + 2, y, cedar[4] if y % 5 != 0 else cedar[3])
        pset(img, xl + 3, y, cedar[0])

        # Right upright (4px wide, slightly more shaded)
        pset(img, xr, y, cedar[0])
        pset(img, xr + 1, y, cedar[4])
        pset(img, xr + 2, y, cedar[3] if y % 5 != 2 else cedar[2])
        pset(img, xr + 3, y, cedar[0])

    # 3/4 top square end-grain faces on both A-frame pole tips (y=3..4)
    hline(img, 10, 13, 3, cedar[0])
    pset(img, 10, 4, cedar[0])
    pset(img, 11, 4, cedar[6])
    pset(img, 12, 4, cedar[5])
    pset(img, 13, 4, cedar[0])

    hline(img, 19, 22, 3, cedar[0])
    pset(img, 19, 4, cedar[0])
    pset(img, 20, 4, cedar[5])
    pset(img, 21, 4, cedar[4])
    pset(img, 22, 4, cedar[0])

    # Squared wooden A-frame bottom feet (y=27..29)
    hline(img, 4, 7, 29, cedar[0])
    pset(img, 5, 27, cedar[6])
    pset(img, 6, 27, cedar[5])
    pset(img, 5, 28, cedar[4])
    pset(img, 6, 28, cedar[3])

    hline(img, 24, 27, 29, cedar[0])
    pset(img, 25, 27, cedar[5])
    pset(img, 26, 27, cedar[4])
    pset(img, 25, 28, cedar[3])
    pset(img, 26, 28, cedar[2])

    # 4. Three horizontal wooden cross-slats protruding cleanly past the round skillet
    draw_wood_slat(img, 7, 24, 6)    # Upper header crossbar
    draw_wood_slat(img, 4, 27, 14)   # Middle support slat
    draw_wood_slat(img, 3, 28, 23)   # Lower wide shelf slat

    # Leather corner lashings binding slats to the A-frame uprights
    draw_leather_lashing(img, 9, 6, True)
    draw_leather_lashing(img, 20, 6, False)
    draw_leather_lashing(img, 5, 23, True)
    draw_leather_lashing(img, 24, 23, False)

    # 5. Round Black Cast-Iron Skillet (3/4 cylinder depth + concave interior + pour spouts)
    cx, cy_top, cy_bot = 15.5, 18.2, 20.0
    rx_out, ry_out = 8.6, 6.8
    rx_bot, ry_bot = 8.4, 6.8
    rx_in, ry_in = 6.4, 4.8

    def in_pan_body(px: int, py: int) -> bool:
        return in_ellipse(px, py, cx, cy_top, rx_out, ry_out) or in_ellipse(
            px, py, cx, cy_bot, rx_bot, ry_bot
        )

    for y in range(10, 29):
        for x in range(6, 26):
            if not in_pan_body(x, y):
                continue
            # Outer 1px silhouette outline of cast-iron pan
            is_border = any(
                not in_pan_body(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border:
                pset(img, x, y, kuro[0])
                continue

            in_top = in_ellipse(x, y, cx, cy_top, rx_out, ry_out)
            in_hollow = in_ellipse(x, y, cx, cy_top, rx_in, ry_in)

            if not in_top:
                # Front-bottom exterior cast-iron pan wall (3/4 thickness)
                pset(img, x, y, kuro[2] if x < 15 else kuro[1])
            elif not in_hollow:
                # Raised circular skillet rim ring
                dx = x - cx
                dy = y - cy_top
                if dx < -1.5 and dy < -2.0:
                    col = kuro[6] if (x in (10, 11, 12) and y in (12, 13)) else kuro[5]
                elif dx + dy < 1.5:
                    col = kuro[5] if dy < 0 else kuro[4]
                elif dy >= 3.5:
                    # Front rim highlight lip separating hollow interior from dark outer wall
                    col = kuro[4] if dx < 2.0 else kuro[3]
                else:
                    col = kuro[3]
                pset(img, x, y, col)
            else:
                # Concave seasoned iron cooking interior
                # Inner vertical rim wall visible at top-left due to 3/4 top-down angle
                deep_floor = in_ellipse(x, y, cx + 0.6, cy_top + 1.3, rx_in - 0.3, ry_in - 0.3)
                if not deep_floor:
                    very_edge = not in_ellipse(x, y, cx + 0.3, cy_top + 0.7, rx_in - 0.1, ry_in - 0.1)
                    pset(img, x, y, kuro[0] if very_edge else kuro[1])
                else:
                    dx = x - cx
                    dy = y - cy_top
                    if (x, y) in ((17, 20), (18, 20), (17, 21)):
                        col = kuro[4]
                    elif dx + dy > 1.5:
                        col = kuro[3]
                    else:
                        col = kuro[2]
                    pset(img, x, y, col)

    # Side cast-iron pour spouts on left (x=6..8, y=17..19) and right (x=23..25, y=17..19)
    for sy in (17, 18, 19):
        pset(img, 6, sy, kuro[0])
        pset(img, 25, sy, kuro[0])
    pset(img, 7, 17, kuro[5])
    pset(img, 7, 18, kuro[5])
    pset(img, 8, 18, kuro[2])
    pset(img, 7, 19, kuro[3])

    pset(img, 24, 17, kuro[4])
    pset(img, 24, 18, kuro[3])
    pset(img, 23, 18, kuro[1])
    pset(img, 24, 19, kuro[2])

    # Long cast-iron handle rising straight up above the rim (y=1..12, cx=15.5) with hanging hole
    hline(img, 14, 17, 1, kuro[0])
    for y in (2, 3):
        pset(img, 13, y, kuro[0])
        pset(img, 14, y, kuro[5] if y == 2 else kuro[4])
        pset(img, 15, y, TRANSPARENT)  # Open hanging eye hole
        pset(img, 16, y, TRANSPARENT)
        pset(img, 17, y, kuro[3] if y == 2 else kuro[2])
        pset(img, 18, y, kuro[0])
    # Handle collar under hanging hole (y=4)
    pset(img, 13, 4, kuro[0])
    pset(img, 14, 4, kuro[5])
    pset(img, 15, 4, kuro[4])
    pset(img, 16, 4, kuro[3])
    pset(img, 17, 4, kuro[2])
    pset(img, 18, 4, kuro[0])
    # Handle shaft (y=5..9)
    for y in range(5, 10):
        pset(img, 14, y, kuro[0])
        pset(img, 15, y, kuro[5] if y < 8 else kuro[4])
        pset(img, 16, y, kuro[3] if y < 8 else kuro[2])
        pset(img, 17, y, kuro[0])
    # Flared handle neck joining upper pan rim (y=10..11)
    for y in (10, 11):
        pset(img, 13, y, kuro[0])
        pset(img, 14, y, kuro[5])
        pset(img, 15, y, kuro[4])
        pset(img, 16, y, kuro[3])
        pset(img, 17, y, kuro[2])
        pset(img, 18, y, kuro[0])
    pset(img, 14, 12, kuro[5])
    pset(img, 15, 12, kuro[5])
    pset(img, 16, 12, kuro[4])
    pset(img, 17, 12, kuro[3])

    # 6. Chestnut Leather Strap diagonally crossing the round skillet face + Brass Buckle
    for x in range(7, 25):
        yc = int(round(14.3 + 0.47 * (x - 7)))
        # Arch 1px upward where strap climbs over the thick raised skillet rim
        on_rim = x in (7, 8, 9, 22, 23, 24)
        if x in (8, 9, 22, 23):
            yc -= 1

        # Cast 1px contact drop-shadow onto the recessed pan floor below the strap
        if 10 <= x <= 21 and in_ellipse(x, yc + 3, cx, cy_top, rx_in, ry_in):
            pset(img, x, yc + 3, kuro[0])

        pset(img, x, yc - 1, fw[0])
        pset(img, x, yc, fw[5] if (on_rim and x < 12) else (fw[4] if x < 18 else fw[3]))
        pset(img, x, yc + 1, fw[3] if x < 18 else fw[2])
        pset(img, x, yc + 2, fw[0])

    # Brass buckle on the diagonal strap (x=15..18, y=17..20)
    buckle_pts = {
        (15, 17): yel[5], (16, 17): yel[5], (17, 17): yel[4], (18, 17): yel[0],
        (15, 18): yel[5], (16, 18): fw[2],  (17, 18): yel[5], (18, 18): yel[3],
        (15, 19): yel[4], (16, 19): yel[4], (17, 19): fw[1],  (18, 19): yel[3],
        (15, 20): yel[0], (16, 20): yel[3], (17, 20): yel[2], (18, 20): yel[2],
        (19, 20): yel[0], (18, 21): yel[0],
    }
    for (bx, by), bcol in buckle_pts.items():
        pset(img, bx, by, bcol)

    return img


def draw_trail_corn_popper() -> Image.Image:
    """
    32x16 px: Long-handled wire mesh popcorn basket with a 3/4 hinged lid,
    held over a small glowing campfire, white popped corn visible inside the mesh.
    """
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    white = PAL["white"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    red = PAL["red"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    stone = PAL["stone"]
    soil = PAL["soil"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow & small campfire hearth under the basket (x=2..18, y=12..15)
    hline(img, 3, 17, 15, asp[0])
    hline(img, 5, 15, 15, soil[0])
    hline(img, 2, 18, 14, soil[0])

    # Flanking hearth stones in 3/4 view
    pset(img, 2, 14, stone[1])
    pset(img, 3, 14, stone[3])
    pset(img, 2, 15, stone[0])
    pset(img, 18, 14, stone[1])
    pset(img, 17, 14, stone[2])
    pset(img, 18, 15, stone[0])

    # Crossed small campfire logs (left & right angled logs + dark outlines)
    pset(img, 3, 12, dwood[0])
    pset(img, 4, 12, dwood[0])
    pset(img, 3, 13, dwood[0])
    pset(img, 4, 13, wood[4])
    pset(img, 5, 13, wood[5])
    pset(img, 6, 13, dwood[3])
    pset(img, 4, 14, dwood[2])
    pset(img, 5, 14, dwood[1])
    pset(img, 6, 14, dwood[2])
    hline(img, 3, 6, 15, dwood[0])

    pset(img, 16, 12, dwood[0])
    pset(img, 17, 12, dwood[0])
    pset(img, 14, 13, dwood[3])
    pset(img, 15, 13, wood[4])
    pset(img, 16, 13, wood[3])
    pset(img, 17, 13, dwood[0])
    pset(img, 14, 14, dwood[2])
    pset(img, 15, 14, dwood[1])
    pset(img, 16, 14, dwood[2])
    hline(img, 14, 17, 15, dwood[0])

    # Glowing ember bed (x=7..13, y=14..15)
    embers_14 = [red[2], red[3], org[3], red[4], org[3], red[3], red[1]]
    for i, col in enumerate(embers_14):
        pset(img, 7 + i, 14, col)
    hline(img, 7, 13, 15, dwood[0])
    pset(img, 9, 15, red[0])
    pset(img, 10, 15, red[1])
    pset(img, 11, 15, red[0])

    # Campfire flames rising toward the basket underside (y=12..13)
    flames_13 = [red[3], org[3], yel[4], yel[5], yel[5], yel[4], org[4], org[3], red[2]]
    for i, col in enumerate(flames_13):
        pset(img, 6 + i, 13, col)
    flames_12 = [org[2], org[4], yel[4], org[4], yel[5], yel[4], org[3], org[4], red[3]]
    for i, col in enumerate(flames_12):
        pset(img, 6 + i, 12, col)

    # 2. Wire Mesh Popcorn Basket (x=2..18, y=0..11)
    # 3/4 Top Plane: Hinged Wire Mesh Lid (y=0..5, ~45% of basket height)
    # Small top lid loop knob (x=9..11, y=0..1)
    pset(img, 9, 0, steel[0])
    pset(img, 10, 0, steel[5])
    pset(img, 11, 0, steel[0])

    # Back steel frame of lid (y=1)
    pset(img, 4, 1, steel[0])
    hline(img, 5, 8, 1, steel[4])
    pset(img, 9, 1, steel[5])
    pset(img, 10, 1, steel[1])
    pset(img, 11, 1, steel[3])
    hline(img, 12, 15, 1, steel[3])
    pset(img, 16, 1, steel[0])

    # Recessed top lid mesh window (y=2..3, x=3..17) with white popcorn visible beneath
    for y in (2, 3):
        pset(img, 3, y, steel[0])
        pset(img, 4, y, steel[4] if y == 2 else white[6])
        pset(img, 5, y, white[6] if y == 2 else cream[5])
        pset(img, 6, y, steel[2])  # Top mesh wire
        pset(img, 7, y, white[6])
        pset(img, 8, y, cream[5] if y == 2 else white[5])
        pset(img, 9, y, steel[2])  # Top mesh wire
        pset(img, 10, y, white[6] if y == 2 else cream[5])
        pset(img, 11, y, white[5])
        pset(img, 12, y, steel[2])  # Top mesh wire
        pset(img, 13, y, cream[5] if y == 2 else white[5])
        pset(img, 14, y, cream[4])
        pset(img, 15, y, steel[1])  # Top mesh wire
        pset(img, 16, y, steel[2])
        pset(img, 17, y, steel[0])

    # Bright front-top 3/4 steel rim band separating top lid plane from front wall (y=4..5)
    pset(img, 2, 4, steel[0])
    hline(img, 3, 9, 4, steel[6])
    hline(img, 10, 14, 4, steel[5])
    hline(img, 15, 16, 4, steel[4])
    pset(img, 17, 4, steel[3])
    pset(img, 18, 4, steel[0])

    pset(img, 2, 5, steel[0])
    hline(img, 3, 9, 5, steel[3])
    hline(img, 10, 15, 5, steel[2])
    hline(img, 16, 17, 5, steel[1])
    pset(img, 18, 5, steel[0])

    # Front Face: Wire Mesh Basket Wall packed with Fluffy White Popped Corn (y=6..11)
    # First populate the bright popped-corn mound inside x=3..17, y=6..10
    popcorn_rows = {
        6: [
            kuro[1], white[6], white[5], white[6], white[6], cream[5],
            white[6], white[6], cream[6], white[5], white[6], cream[4],
            kuro[1], kuro[1], kuro[1],
        ],
        7: [
            white[5], cream[5], cream[4], white[6], cream[5], white[6],
            white[5], cream[5], cream[3], white[6], cream[5], cream[3],
            white[4], white[4], cream[3],
        ],
        8: [
            white[5], white[6], white[5], white[6], white[6], white[5],
            white[6], white[5], cream[5], white[5], cream[4], cream[4],
            white[4], cream[3], white[2],
        ],
        9: [
            white[4], white[6], cream[5], white[6], white[6], cream[5],
            white[6], white[6], cream[5], white[5], white[5], cream[4],
            white[4], cream[4], white[2],
        ],
        10: [
            steel[0], cream[5], cream[3], white[5], cream[5], cream[3],
            white[5], cream[4], cream[3], white[5], cream[3], cream[2],
            white[3], white[2], steel[0],
        ],
    }
    for y, row_cols in popcorn_rows.items():
        for idx, col in enumerate(row_cols):
            pset(img, 3 + idx, y, col)

    # Overlay crisp dark steel wire mesh grid bars spaced every 3px so 2x2 white puffs pop cleanly
    for y in range(6, 11):
        pset(img, 6, y, steel[2] if y <= 8 else steel[1])
        pset(img, 9, y, steel[2] if y <= 8 else steel[1])
        pset(img, 12, y, steel[1])
        pset(img, 15, y, steel[1])

    for x in range(3, 18):
        if x in (6, 9):
            pset(img, x, 8, steel[3])  # Wire intersection glint
        elif x < 11:
            pset(img, x, 8, steel[2])
        else:
            pset(img, x, 8, steel[1])

    # Basket left/right steel side outlines (y=6..10)
    for y in range(6, 10):
        pset(img, 2, y, steel[0])
        pset(img, 18, y, steel[0])
    pset(img, 3, 10, steel[0])
    pset(img, 17, 10, steel[0])

    # Basket bottom steel wire frame kissed by small flame tips (y=11, x=4..16)
    hline(img, 4, 16, 11, steel[0])
    pset(img, 6, 11, steel[1])
    pset(img, 7, 11, org[4])   # Flame tongue licking bottom wire
    pset(img, 8, 11, steel[1])
    pset(img, 9, 11, org[2])
    pset(img, 10, 11, yel[4])  # Central bright flame tip
    pset(img, 11, 11, org[4])
    pset(img, 12, 11, steel[1])
    pset(img, 13, 11, org[3])  # Right flame tip
    pset(img, 14, 11, steel[1])

    # 3. Long Steel Shank + Turned Wooden Handle extending right (x=19..31, y=4..8)
    # Twin wire rod & lid latch clasp (x=19..21)
    pset(img, 19, 4, steel[4])
    pset(img, 20, 4, steel[3])
    pset(img, 21, 4, steel[0])
    hline(img, 19, 20, 5, steel[5])
    pset(img, 21, 5, steel[4])
    hline(img, 19, 20, 6, steel[2])
    pset(img, 21, 6, steel[1])
    hline(img, 19, 21, 7, steel[0])

    # Steel ferrule collar (x=22, y=4..8)
    pset(img, 22, 4, steel[0])
    pset(img, 22, 5, steel[6])
    pset(img, 22, 6, steel[4])
    pset(img, 22, 7, steel[2])
    pset(img, 22, 8, steel[0])

    # Cylindrical wooden grip (x=23..29, y=4..8) shaded top-left to bottom-right
    hline(img, 23, 28, 4, wood[0])
    grip_top = [cedar[5], cedar[6], cedar[5], cedar[5], wood[6], wood[5]]
    grip_mid = [wood[5], wood[5], wood[4], wood[5], wood[4], wood[4]]
    grip_bot = [wood[3], wood[3], wood[2], wood[3], wood[2], wood[1]]
    for i in range(6):
        pset(img, 23 + i, 5, grip_top[i])
        pset(img, 23 + i, 6, grip_mid[i])
        pset(img, 23 + i, 7, grip_bot[i])
    hline(img, 23, 28, 8, wood[0])

    # Rounded wooden butt cap (x=29)
    pset(img, 29, 4, wood[0])
    pset(img, 29, 5, wood[4])
    pset(img, 29, 6, wood[3])
    pset(img, 29, 7, wood[1])
    pset(img, 29, 8, wood[0])

    # Small wire hanging ring at handle tip (x=30..31, y=5..7)
    pset(img, 30, 5, steel[4])
    pset(img, 31, 5, steel[0])
    pset(img, 30, 6, TRANSPARENT)
    pset(img, 31, 6, steel[2])
    pset(img, 30, 7, steel[0])
    pset(img, 31, 7, steel[0])

    return img


def verify_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-skillet-sling", (32, 32), draw_skillet_sling()),
        ("fa-trail-corn-popper", (32, 16), draw_trail_corn_popper()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()