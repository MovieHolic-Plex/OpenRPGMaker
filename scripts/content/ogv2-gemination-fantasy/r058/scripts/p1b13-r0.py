import math
import os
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in RAMPS.values() for c in ramp
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def frect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def draw_yellow_grapefruit(
    img: Image.Image, cx: int, cy: int, stem_dx: int, stem_dy: int
) -> None:
    ylw = RAMPS["yellow"]
    moss = RAMPS["moss"]

    inside = set()
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                inside.add((dx, dy))

    for dx, dy in inside:
        is_edge = any(
            (dx + nx, dy + ny) not in inside
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        px, py = cx + dx, cy + dy
        if is_edge:
            put(img, px, py, ylw[0])
        else:
            dist2 = (dx + 1.4) ** 2 + (dy + 1.4) ** 2
            if dist2 < 1.6:
                col = ylw[5]
            elif dist2 < 6.8:
                col = ylw[4]
            elif dist2 < 14.0:
                col = ylw[3]
            elif dist2 < 21.5:
                col = ylw[2]
            else:
                col = ylw[1]
            put(img, px, py, col)

    # Subtle citrus rind pore details and calyx dot
    put(img, cx + 1, cy - 1, ylw[4])
    put(img, cx + 2, cy + 1, ylw[2])
    put(img, cx - 1, cy + 2, ylw[2])
    put(img, cx + stem_dx, cy + stem_dy, moss[1])


def draw_pink_grapefruit_half(img: Image.Image, x0: int, y0: int) -> None:
    """Draws a 10x9 outward-turned pink grapefruit half at (x0..x0+9, y0..y0+8)."""
    ylw = RAMPS["yellow"]
    crm = RAMPS["cream"]
    pnk = RAMPS["pink"]

    # Back-left yellow rind dome visible behind the outward-turned cut face
    hline(img, x0 + 2, x0 + 7, y0 + 0, ylw[0])
    put(img, x0 + 1, y0 + 1, ylw[0])
    hline(img, x0 + 2, x0 + 5, y0 + 1, ylw[4])
    hline(img, x0 + 6, x0 + 7, y0 + 1, ylw[3])
    put(img, x0 + 8, y0 + 1, ylw[0])

    for ry in range(2, 7):
        put(img, x0 + 0, y0 + ry, ylw[0])
        put(img, x0 + 1, y0 + ry, ylw[4] if ry <= 4 else ylw[3])
        put(img, x0 + 9, y0 + ry, ylw[0])

    put(img, x0 + 1, y0 + 7, ylw[0])
    put(img, x0 + 8, y0 + 7, ylw[0])
    hline(img, x0 + 2, x0 + 7, y0 + 8, ylw[0])

    # Circular white/cream pith ring on the outward cut plane (x0+2..x0+8, y0+2..y0+8)
    hline(img, x0 + 3, x0 + 7, y0 + 2, crm[6])
    put(img, x0 + 2, y0 + 2, ylw[3])
    put(img, x0 + 8, y0 + 2, crm[5])

    for ry in range(3, 8):
        put(img, x0 + 2, y0 + ry, crm[6] if ry <= 5 else crm[5])
        put(img, x0 + 8, y0 + ry, crm[5] if ry <= 5 else crm[4])

    hline(img, x0 + 3, x0 + 7, y0 + 8, crm[5])
    put(img, x0 + 2, y0 + 8, ylw[0])
    put(img, x0 + 8, y0 + 8, ylw[0])

    # 5x5 ruby-pink segmented citrus flesh interior (x0+3..x0+7, y0+3..y0+7)
    # Top-left segment
    put(img, x0 + 3, y0 + 3, pnk[4])
    put(img, x0 + 4, y0 + 3, pnk[3])
    put(img, x0 + 3, y0 + 4, pnk[3])
    put(img, x0 + 4, y0 + 4, pnk[2])

    # Top-right segment
    put(img, x0 + 6, y0 + 3, pnk[3])
    put(img, x0 + 7, y0 + 3, pnk[2])
    put(img, x0 + 6, y0 + 4, pnk[2])
    put(img, x0 + 7, y0 + 4, pnk[3])

    # Bottom-left segment
    put(img, x0 + 3, y0 + 6, pnk[3])
    put(img, x0 + 4, y0 + 6, pnk[2])
    put(img, x0 + 3, y0 + 7, pnk[2])
    put(img, x0 + 4, y0 + 7, pnk[1])

    # Bottom-right segment
    put(img, x0 + 6, y0 + 6, pnk[2])
    put(img, x0 + 7, y0 + 6, pnk[1])
    put(img, x0 + 6, y0 + 7, pnk[1])
    put(img, x0 + 7, y0 + 7, pnk[1])

    # Radial pith membranes and bright central core star
    put(img, x0 + 5, y0 + 3, pnk[5])
    put(img, x0 + 5, y0 + 4, pnk[4])
    put(img, x0 + 3, y0 + 5, pnk[5])
    put(img, x0 + 4, y0 + 5, pnk[4])
    put(img, x0 + 5, y0 + 5, crm[6])
    put(img, x0 + 6, y0 + 5, pnk[4])
    put(img, x0 + 7, y0 + 5, pnk[4])
    put(img, x0 + 5, y0 + 6, pnk[4])
    put(img, x0 + 5, y0 + 7, pnk[4])


def build_tilted_citrus_chute() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    blu = RAMPS["blue"]
    stl = RAMPS["steel"]
    asp = RAMPS["asphalt"]
    pav = RAMPS["pavement"]

    # 1. Ground contact shadows (under tall rear feet and front crate base)
    hline(img, 3, 6, 21, pav[0])
    hline(img, 2, 7, 22, asp[0])
    hline(img, 3, 7, 23, pav[0])

    hline(img, 41, 44, 21, pav[0])
    hline(img, 40, 45, 22, asp[0])
    hline(img, 40, 44, 23, pav[0])

    # Soft ground shadow under front low stand & elevated chute belly
    hline(img, 8, 39, 26, pav[1])
    hline(img, 6, 41, 27, pav[0])
    hline(img, 6, 41, 28, asp[0])
    hline(img, 7, 13, 29, pav[0])
    hline(img, 34, 40, 29, pav[0])
    hline(img, 14, 33, 29, pav[1])

    # 2. Tall rear feet / posts standing at back-left (x=3..6) and back-right (x=41..44)
    # Left tall rear leg (y=3..22)
    hline(img, 4, 5, 3, blu[0])
    vline(img, 3, 4, 20, blu[0])
    vline(img, 6, 4, 20, blu[0])
    put(img, 4, 4, blu[5])
    put(img, 5, 4, blu[4])
    for y in range(5, 21):
        put(img, 4, y, blu[4] if y < 14 else blu[3])
        put(img, 5, y, blu[3] if y < 13 else blu[2])
    # Flared foot pad on ground
    put(img, 2, 21, blu[0])
    put(img, 3, 21, blu[3])
    put(img, 4, 21, blu[3])
    put(img, 5, 21, blu[2])
    put(img, 6, 21, blu[0])
    hline(img, 2, 6, 22, blu[0])
    # Diagonal rear support brace joining leg to elevated chute side
    put(img, 6, 15, blu[2])
    put(img, 6, 16, blu[1])
    put(img, 6, 17, blu[0])
    # Steel bolts on left rear leg
    put(img, 4, 7, stl[5])
    put(img, 5, 7, stl[2])
    put(img, 4, 11, stl[4])
    put(img, 5, 11, stl[2])

    # Right tall rear leg (y=3..22)
    hline(img, 42, 43, 3, blu[0])
    vline(img, 41, 4, 20, blu[0])
    vline(img, 44, 4, 20, blu[0])
    put(img, 42, 4, blu[4])
    put(img, 43, 4, blu[3])
    for y in range(5, 21):
        put(img, 42, y, blu[3] if y < 13 else blu[2])
        put(img, 43, y, blu[2] if y < 11 else blu[1])
    # Flared foot pad on ground
    put(img, 41, 21, blu[0])
    put(img, 42, 21, blu[2])
    put(img, 43, 21, blu[1])
    put(img, 44, 21, blu[1])
    put(img, 45, 21, blu[0])
    hline(img, 41, 45, 22, blu[0])
    put(img, 41, 15, blu[1])
    put(img, 41, 16, blu[1])
    put(img, 41, 17, blu[0])
    # Steel bolts on right rear leg
    put(img, 42, 7, stl[4])
    put(img, 43, 7, stl[1])
    put(img, 42, 11, stl[4])
    put(img, 43, 11, stl[1])

    # 3. Elevated back headboard slats of crate (x=7..40, y=2..8)
    hline(img, 8, 39, 2, blu[0])
    hline(img, 8, 25, 3, blu[5])
    hline(img, 26, 39, 3, blu[4])
    hline(img, 8, 27, 4, blu[3])
    hline(img, 28, 39, 4, blu[2])
    hline(img, 9, 38, 5, blu[0])  # horizontal slat gap
    hline(img, 9, 24, 6, blu[3])
    hline(img, 25, 38, 6, blu[2])
    hline(img, 9, 24, 7, blu[2])
    hline(img, 25, 38, 7, blu[1])
    hline(img, 9, 38, 8, blu[0])  # joint to sloping bed

    # 4. Sloping slatted interior chute floor (x=8..39, y=9..20)
    slat_gaps = {13, 18, 23, 28, 34}
    for y in range(9, 21):
        for x in range(8, 40):
            if x in slat_gaps:
                put(img, x, y, blu[0])
            elif y == 13:
                # Subtle under-batten shadow across the chute slats
                put(img, x, y, blu[1] if x > 18 else blu[2])
            else:
                if x <= 12:
                    col = blu[1] if x <= 9 else blu[2]
                elif x <= 17:
                    col = blu[4] if (x == 14 and y >= 11) else blu[3]
                elif x <= 22:
                    col = blu[4] if (x in (19, 20) and y < 14) else blu[3]
                elif x <= 27:
                    col = blu[3] if x <= 25 else blu[2]
                elif x <= 33:
                    col = blu[3] if (x == 29 and y < 13) else blu[2]
                else:
                    col = blu[2] if x <= 36 else blu[1]
                put(img, x, y, col)

    # 5. Sloping left & right side slat walls (flaring slightly 2px forward down the slope)
    for y in range(3, 21):
        if y <= 8:
            lx = 7
            rx = 40
        elif y <= 14:
            lx = 6
            rx = 41
        else:
            lx = 5
            rx = 42

        # Left side wall: outer outline, bright sloping top bevel, side slats below
        put(img, lx, y, blu[0])
        put(img, lx + 1, y, blu[5] if y < 15 else blu[4])
        put(img, lx + 2, y, blu[4] if y < 12 else blu[3])
        if y >= 5:
            put(img, lx + 3, y, blu[0])

        # Outer lower side-wall cheek connecting high rear (y=11) down to low front (y=24)
        y_bot = min(24, 11 + (y - 3))
        for sy in range(y + 2, y_bot + 1):
            if sy == y_bot:
                put(img, lx + 1, sy, blu[0])
            elif sy == y + 5:
                put(img, lx + 1, sy, blu[0])  # side slat gap
            else:
                put(img, lx + 1, sy, blu[3] if sy < 19 else blu[2])
            put(img, lx, sy, blu[0])

        # Right side wall
        put(img, rx, y, blu[0])
        put(img, rx - 1, y, blu[3] if y < 14 else blu[2])
        put(img, rx - 2, y, blu[4] if y < 12 else blu[3])
        if y >= 5:
            put(img, rx - 3, y, blu[0])

        for sy in range(y + 2, y_bot + 1):
            if sy == y_bot:
                put(img, rx - 1, sy, blu[0])
            elif sy == y + 5:
                put(img, rx - 1, sy, blu[0])
            else:
                put(img, rx - 1, sy, blu[2] if sy < 18 else blu[1])
            put(img, rx, sy, blu[0])

    # Cast shadows of grapefruits onto the sloping blue slats
    frect(img, 14, 9, 24, 11, blu[1])
    frect(img, 29, 11, 37, 13, blu[1])

    # 6. Citrus crowded against the low front lip: 3 yellow grapefruits + 1 pink half turned outward
    # Back-middle yellow grapefruit
    draw_yellow_grapefruit(img, 19, 14, -1, -2)
    # Front-left yellow grapefruit crowded into front-left corner
    draw_yellow_grapefruit(img, 13, 16, 1, -1)
    # Front-right yellow grapefruit crowded into front-right corner
    draw_yellow_grapefruit(img, 34, 16, -1, 0)
    # Outward-turned pink grapefruit half nestled at front-center-right
    draw_pink_grapefruit_half(img, 20, 11)

    # 7. Low front lip (x=5..42, y=20..25) overlapping the very base of the crowded citrus
    hline(img, 6, 41, 20, blu[0])  # inner rim edge holding fruit back
    put(img, 5, 20, blu[0])
    put(img, 42, 20, blu[0])

    # Top bevel of low front lip
    put(img, 5, 21, blu[0])
    hline(img, 6, 26, 21, blu[5])
    hline(img, 27, 41, 21, blu[4])
    put(img, 42, 21, blu[0])

    # Upper front slat face
    put(img, 5, 22, blu[0])
    hline(img, 6, 28, 22, blu[3])
    hline(img, 29, 41, 22, blu[2])
    put(img, 42, 22, blu[0])

    # Horizontal slat division across front lip
    put(img, 5, 23, blu[0])
    hline(img, 6, 41, 23, blu[1])
    for gx in (10, 16, 22, 28, 34, 38):
        put(img, gx, 23, blu[0])
    put(img, 42, 23, blu[0])

    # Lower front slat face
    put(img, 5, 24, blu[0])
    hline(img, 6, 24, 24, blu[3])
    hline(img, 25, 41, 24, blu[2])
    put(img, 42, 24, blu[0])

    # Steel corner brackets / nails on front lip
    put(img, 7, 22, stl[5])
    put(img, 7, 24, stl[4])
    put(img, 40, 22, stl[4])
    put(img, 40, 24, stl[2])

    # Bottom outline of front lip crate box
    hline(img, 6, 41, 25, blu[0])

    # 8. Short front feet under front corners (y=26..28)
    # Left front foot (x=7..11)
    for y in (26, 27):
        put(img, 7, y, blu[0])
        put(img, 8, y, blu[4] if y == 26 else blu[3])
        put(img, 9, y, blu[3])
        put(img, 10, y, blu[2])
        put(img, 11, y, blu[0])
    hline(img, 7, 11, 28, blu[0])

    # Right front foot (x=36..40)
    for y in (26, 27):
        put(img, 36, y, blu[0])
        put(img, 37, y, blu[3] if y == 26 else blu[2])
        put(img, 38, y, blu[2])
        put(img, 39, y, blu[1])
        put(img, 40, y, blu[0])
    hline(img, 36, 40, 28, blu[0])

    return img


def build_sailors_jumper() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    crm = RAMPS["cream"]
    nvy = RAMPS["navy"]
    asp = RAMPS["asphalt"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under flat-lying jumper & spread sleeves
    hline(img, 2, 5, 19, pav[0])
    hline(img, 5, 7, 18, pav[0])
    hline(img, 24, 26, 18, pav[0])
    hline(img, 26, 29, 19, pav[0])
    hline(img, 7, 24, 27, asp[0])
    hline(img, 8, 23, 28, pav[0])
    put(img, 7, 26, pav[0])
    put(img, 24, 26, pav[0])

    # 2. Spread Left Sleeve (x=1..9, y=7..18) showing top knit plane + chunky front edge
    sleeve_left_rows = [
        (7, 8, 9),
        (8, 6, 9),
        (9, 4, 8),
        (10, 2, 8),
        (11, 1, 8),
        (12, 1, 8),
        (13, 1, 8),
        (14, 1, 8),
        (15, 1, 8),
        (16, 1, 7),
        (17, 1, 5),
        (18, 2, 4),
    ]
    left_pixels = set()
    for y, x0, x1 in sleeve_left_rows:
        for x in range(x0, x1 + 1):
            left_pixels.add((x, y))

    for x, y in left_pixels:
        is_outline = (
            (x < 8)
            and any(
                (x + nx, y + ny) not in left_pixels
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            and not (x == 8)
        )
        if is_outline:
            put(img, x, y, crm[0])
        else:
            # Ribbed cuff at x <= 3, cable sleeve body at x >= 4
            if x <= 3:
                if y >= 16:
                    col = crm[2] if (y % 2 == 0) else crm[1]
                else:
                    col = crm[5] if (y % 2 == 1) else crm[3]
            else:
                # Front-bottom wool thickness along lower 2px of sleeve
                if (x, y + 2) not in left_pixels:
                    col = crm[2]
                elif (x, y + 3) not in left_pixels:
                    col = crm[3]
                else:
                    col = crm[6] if (y in (10, 11) and x in (5, 6)) else crm[5]
            put(img, x, y, col)

    # Sleeve cuff knit seam on left
    vline(img, 4, 10, 16, crm[2])
    put(img, 5, 12, crm[6])
    put(img, 6, 11, crm[6])
    put(img, 7, 11, crm[4])

    # 3. Spread Right Sleeve (x=22..30, y=7..18)
    right_pixels = {(31 - x, y) for (x, y) in left_pixels}
    for x, y in right_pixels:
        is_outline = (
            (x > 23)
            and any(
                (x + nx, y + ny) not in right_pixels
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            and not (x == 23)
        )
        if is_outline:
            put(img, x, y, crm[0])
        else:
            if x >= 28:
                if y >= 16:
                    col = crm[1]
                else:
                    col = crm[4] if (y % 2 == 1) else crm[2]
            else:
                if (x, y + 2) not in right_pixels:
                    col = crm[1]
                elif (x, y + 3) not in right_pixels:
                    col = crm[2]
                else:
                    col = crm[4] if y <= 12 else crm[3]
            put(img, x, y, col)

    vline(img, 27, 10, 16, crm[2])
    put(img, 25, 11, crm[5])
    put(img, 26, 12, crm[5])

    # 4. Main Flat-Lying Torso (y=6..20, subtle 3/4 perspective widening from shoulders to hem)
    for y in range(6, 21):
        if y <= 10:
            lx, rx = 9, 22
        elif y <= 15:
            lx, rx = 8, 23
        else:
            lx, rx = 7, 24

        for x in range(lx, rx + 1):
            if y == 6:
                put(img, x, y, crm[0])
            elif x == lx or x == rx:
                # Raglan armhole seam where sleeve meets torso (y=7..15), outer outline below
                if 8 <= y <= 15:
                    put(img, x, y, crm[2] if x == lx else crm[1])
                else:
                    put(img, x, y, crm[0])
            else:
                # Base lighting across flat wool plane (top-left bright -> right warm shade)
                if x <= 13:
                    col = crm[5]
                elif x <= 18:
                    col = crm[4]
                else:
                    col = crm[3]
                put(img, x, y, col)

    # Armpit notch outlines for crisp silhouette separation
    put(img, 8, 16, crm[0])
    put(img, 7, 17, crm[0])
    put(img, 23, 16, crm[0])
    put(img, 24, 17, crm[0])
    put(img, 8, 7, crm[0])
    put(img, 23, 7, crm[0])

    # Fisherman's Aran cable-knit relief across torso top plane (y=8..19)
    for y in range(8, 20):
        # Purl channels framing the central braided cable (x=13 and x=18)
        put(img, 13, y, crm[2])
        put(img, 18, y, crm[2])

        # Central 4px braided fisherman cable (x=14..17)
        phase = (y - 8) % 3
        if phase == 0:
            put(img, 14, y, crm[6])
            put(img, 15, y, crm[5])
            put(img, 16, y, crm[3])
            put(img, 17, y, crm[5])
        elif phase == 1:
            put(img, 14, y, crm[5])
            put(img, 15, y, crm[6])
            put(img, 16, y, crm[5])
            put(img, 17, y, crm[4])
        else:
            put(img, 14, y, crm[3])
            put(img, 15, y, crm[2])
            put(img, 16, y, crm[4])
            put(img, 17, y, crm[2])

        # Left side rope cable (x=10..11) + purl channel (x=12)
        if y >= 9:
            put(img, 12, y, crm[3] if y % 2 == 0 else crm[2])
            if (y % 2) == 0:
                put(img, 10, y, crm[6])
                put(img, 11, y, crm[5])
            else:
                put(img, 10, y, crm[4])
                put(img, 11, y, crm[3])

        # Right side rope cable (x=20..21) + purl channel (x=19)
        if y >= 9:
            put(img, 19, y, crm[2])
            if (y % 2) == 0:
                put(img, 20, y, crm[5])
                put(img, 21, y, crm[4])
            else:
                put(img, 20, y, crm[3])
                put(img, 21, y, crm[2])

    # Soft shadow cast by raised collar onto upper chest (y=9..10)
    hline(img, 12, 20, 9, crm[2])
    hline(img, 15, 20, 10, crm[2])
    hline(img, 12, 14, 10, crm[3])

    # 5. Broad Ribbed Hem Toward the Viewer (x=7..24, y=20..26)
    # Knit seam groove joining body to broad ribbed waistband
    put(img, 7, 20, crm[0])
    hline(img, 8, 16, 20, crm[2])
    hline(img, 17, 23, 20, crm[1])
    put(img, 24, 20, crm[0])

    # Top plane of broad ribbed hem (y=21..23) + thick vertical front face (y=24..25)
    rib_grooves = {10, 13, 16, 19, 22}
    for y in range(21, 26):
        put(img, 7, y, crm[0])
        put(img, 24, y, crm[0])
        for x in range(8, 24):
            is_groove = x in rib_grooves
            if y <= 23:
                # Top surface of the broad ribbing
                if is_groove:
                    col = crm[2] if x < 18 else crm[1]
                else:
                    if x <= 14:
                        col = crm[6] if y == 21 else crm[5]
                    elif x <= 19:
                        col = crm[5]
                    else:
                        col = crm[4]
            elif y == 24:
                # Upper turn of thick front wool edge
                if is_groove:
                    col = crm[1]
                else:
                    col = crm[4] if x <= 16 else crm[3]
            else:
                # Lower vertical front edge of thick ribbed hem
                if is_groove:
                    col = crm[1]
                else:
                    col = crm[3] if x <= 15 else crm[2]
            put(img, x, y, col)

    # Rounded bottom corners & crisp dark wool bottom outline
    put(img, 7, 25, pav[0])
    put(img, 24, 25, pav[0])
    put(img, 8, 25, crm[0])
    put(img, 23, 25, crm[0])
    hline(img, 8, 23, 26, crm[0])

    # 6. Raised Navy Roll Collar at the Back (x=10..21, y=2..9)
    # Outer outline in navy[0]
    hline(img, 12, 19, 2, nvy[0])
    put(img, 11, 3, nvy[0])
    put(img, 20, 3, nvy[0])
    vline(img, 10, 4, 7, nvy[0])
    vline(img, 21, 4, 7, nvy[0])
    put(img, 11, 8, nvy[0])
    put(img, 12, 8, nvy[0])
    put(img, 19, 8, nvy[0])
    put(img, 20, 8, nvy[0])
    hline(img, 13, 18, 9, nvy[0])

    # Back rolled rim (y=3)
    hline(img, 12, 15, 3, nvy[5])
    hline(img, 16, 18, 3, nvy[4])
    put(img, 19, 3, nvy[3])

    # Dark hollow neck opening inside the roll collar (y=4)
    put(img, 11, 4, nvy[5])
    put(img, 12, 4, nvy[4])
    hline(img, 13, 16, 4, nvy[0])
    hline(img, 17, 18, 4, nvy[1])
    put(img, 19, 4, nvy[3])
    put(img, 20, 4, nvy[2])

    # Front upper rolled rim catching top-left light (y=5)
    hline(img, 11, 14, 5, nvy[5])
    hline(img, 15, 17, 5, nvy[4])
    hline(img, 18, 19, 5, nvy[3])
    put(img, 20, 5, nvy[2])

    # Raised vertical ribbed turtleneck wall (y=6..8)
    collar_cols = {
        11: nvy[4],
        12: nvy[2],
        13: nvy[4],
        14: nvy[3],
        15: nvy[2],
        16: nvy[3],
        17: nvy[3],
        18: nvy[1],
        19: nvy[2],
        20: nvy[1],
    }
    for y in (6, 7, 8):
        for x in range(11, 21):
            if y == 8 and x in (11, 12, 19, 20):
                continue
            col = collar_cols[x]
            if y == 8 and col == nvy[4]:
                col = nvy[3]
            put(img, x, y, col)

    return img


def build_puffin_statue() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    con = RAMPS["concrete"]
    stn = RAMPS["stone"]
    kur = RAMPS["kuro"]
    wht = RAMPS["white"]
    org = RAMPS["orange"]
    asp = RAMPS["asphalt"]
    pav = RAMPS["pavement"]

    # 1. Ground contact shadow under square granite plinth
    put(img, 4, 29, pav[0])
    put(img, 27, 29, pav[0])
    put(img, 5, 30, pav[0])
    hline(img, 6, 25, 30, asp[0])
    put(img, 26, 30, pav[0])

    # 2. Square Granite Plinth in 3/4 Top-Down View (x=5..26, y=18..29)
    # Top plane (y=18..22, subtle perspective flare from x=7..24 at back to x=5..26 at front)
    hline(img, 7, 24, 18, con[0])
    for y, lx, rx in ((19, 6, 25), (20, 6, 25), (21, 5, 26), (22, 5, 26)):
        put(img, lx, y, con[0])
        put(img, rx, y, con[0])
        for x in range(lx + 1, rx):
            if x <= 12 and y <= 20:
                col = con[4]
            else:
                col = con[3]
            put(img, x, y, col)

    # Subtle granite flecks & statue cast shadow on plinth top plane
    put(img, 8, 19, con[5])
    put(img, 9, 19, con[5])
    put(img, 10, 21, con[2])
    put(img, 22, 19, con[2])
    put(img, 23, 21, con[4])
    hline(img, 14, 22, 20, con[2])
    hline(img, 16, 23, 21, con[2])
    hline(img, 17, 21, 22, con[2])

    # Overhanging chiseled granite cornice / top front bevel (y=23)
    put(img, 5, 23, con[0])
    hline(img, 6, 11, 23, con[6])
    hline(img, 12, 18, 23, con[5])
    hline(img, 19, 25, 23, con[4])
    put(img, 26, 23, con[0])

    # Front vertical face of granite plinth (y=24..27, inset 1px to x=6..25)
    for y in range(24, 28):
        put(img, 6, y, con[0])
        put(img, 25, y, con[0])
        if y == 24:
            # Shadow directly beneath overhanging top slab
            hline(img, 7, 24, 24, con[1])
        else:
            # Left granite pilaster, recessed chiseled panel, right shaded pilaster
            put(img, 7, y, con[4] if y == 25 else con[3])
            put(img, 8, y, con[3])
            put(img, 23, y, con[2])
            put(img, 24, y, con[1])
            for x in range(9, 23):
                if y == 25 or x == 9:
                    put(img, x, y, con[1])
                elif y == 27 and x >= 10:
                    put(img, x, y, con[3])
                else:
                    put(img, x, y, con[2])
    # Granite speckles on front panel
    put(img, 12, 26, con[3])
    put(img, 16, 26, con[1])
    put(img, 19, 26, con[3])

    # Flared granite base molding (y=28..29, x=5..26)
    put(img, 5, 28, con[0])
    hline(img, 6, 13, 28, con[4])
    hline(img, 14, 20, 28, con[3])
    hline(img, 21, 25, 28, con[2])
    put(img, 26, 28, con[0])
    hline(img, 5, 26, 29, con[0])

    # 3. Two Carved Stone Feet Joined to the Base (depth-staggered on top plane)
    # Far carved foot (back/left foot at x=10..14, y=19..20)
    put(img, 10, 19, stn[1])
    put(img, 11, 19, stn[6])
    put(img, 12, 19, stn[5])
    put(img, 13, 19, stn[5])
    put(img, 14, 19, stn[4])
    put(img, 10, 20, stn[1])
    hline(img, 11, 13, 20, stn[3])  # chiseled monolithic join fillet into plinth

    # Near carved foot (front/right foot at x=12..18, y=19..22)
    put(img, 16, 19, stn[5])
    put(img, 17, 19, stn[3])
    put(img, 18, 19, stn[0])

    put(img, 15, 20, stn[5])
    put(img, 16, 20, stn[5])
    put(img, 17, 20, stn[3])
    put(img, 18, 20, stn[1])

    put(img, 12, 21, stn[1])
    put(img, 13, 21, stn[6])
    put(img, 14, 21, stn[2])  # carved toe division groove
    put(img, 15, 21, stn[6])
    put(img, 16, 21, stn[5])
    put(img, 17, 21, stn[4])
    put(img, 18, 21, stn[1])

    hline(img, 13, 17, 22, stn[3])  # sculpted base join merging foot into plinth
    put(img, 12, 22, con[1])
    put(img, 18, 22, con[1])

    # 4. Black-and-White Stone Puffin Standing in Profile (facing left, y=2..19)
    # Head & dark basalt crown (y=2..4)
    hline(img, 13, 17, 2, kur[0])
    put(img, 12, 3, kur[0])
    hline(img, 13, 15, 3, kur[5])  # top-left chiseled stone plane on crown
    hline(img, 16, 17, 3, kur[4])
    put(img, 18, 3, kur[0])

    put(img, 11, 4, kur[0])
    hline(img, 12, 14, 4, kur[4])
    hline(img, 15, 17, 4, kur[3])
    put(img, 18, 4, kur[2])
    put(img, 19, 4, kur[0])

    # White stone cheek patch + carved eye + dark nape (y=5..8)
    # Beak basal stone ring at x=11
    vline(img, 11, 5, 8, kur[4])
    put(img, 11, 8, kur[2])

    # Row y=5
    hline(img, 12, 15, 5, wht[6])
    put(img, 16, 5, wht[4])
    put(img, 17, 5, kur[3])
    put(img, 18, 5, kur[2])
    put(img, 19, 5, kur[0])

    # Row y=6 (carved dark eye at x=14, characteristic puffin eye groove at x=15)
    hline(img, 12, 13, 6, wht[5])
    put(img, 14, 6, kur[0])
    put(img, 15, 6, wht[2])
    put(img, 16, 6, wht[4])
    put(img, 17, 6, wht[3])
    put(img, 18, 6, kur[2])
    put(img, 19, 6, kur[0])

    # Row y=7
    hline(img, 12, 14, 7, wht[5])
    hline(img, 15, 16, 7, wht[4])
    put(img, 17, 7, wht[2])
    put(img, 18, 7, kur[2])
    put(img, 19, 7, kur[0])

    # Row y=8
    hline(img, 12, 15, 8, wht[3])
    put(img, 16, 8, kur[3])
    hline(img, 17, 18, 8, kur[2])
    put(img, 19, 8, kur[0])

    # 5. Wedge of Orange Stone Projecting from Beak (x=4..10, y=5..10)
    hline(img, 8, 10, 5, org[0])

    hline(img, 6, 7, 6, org[0])
    put(img, 8, 6, org[5])
    put(img, 9, 6, org[5])
    put(img, 10, 6, org[4])

    hline(img, 4, 5, 7, org[0])
    put(img, 6, 7, org[5])
    put(img, 7, 7, org[4])
    put(img, 8, 7, org[2])  # chiseled puffin beak groove
    put(img, 9, 7, org[4])
    put(img, 10, 7, org[3])

    put(img, 4, 8, org[0])  # sharp projecting wedge tip
    put(img, 5, 8, org[4])
    put(img, 6, 8, org[3])
    put(img, 7, 8, org[2])  # diagonal groove
    put(img, 8, 8, org[3])
    put(img, 9, 8, org[3])
    put(img, 10, 8, org[2])

    hline(img, 5, 6, 9, org[0])
    put(img, 7, 9, org[2])
    hline(img, 8, 10, 9, org[1])

    hline(img, 7, 10, 10, org[0])

    # 6. Black Stone Collar Band, Plump White Stone Breast, Carved Wing & Tail (y=9..19)
    # Row y=9 (black stone collar around neck)
    put(img, 11, 9, kur[0])
    hline(img, 12, 14, 9, kur[4])
    hline(img, 15, 17, 9, kur[3])
    hline(img, 18, 19, 9, kur[2])
    put(img, 20, 9, kur[0])

    # Row y=10 (lower collar + upper back shoulder)
    put(img, 11, 10, kur[0])
    hline(img, 12, 14, 10, kur[2])
    hline(img, 15, 17, 10, kur[4])
    hline(img, 18, 19, 10, kur[3])
    put(img, 20, 10, kur[4])
    put(img, 21, 10, kur[0])

    # Rows y=11..18: White stone puffed chest on left (outlined in white[0]), black stone wing/back on right
    body_rows = [
        # (y, w_l, w_r, k_r) where white spans w_l..w_r and kuro spans (w_r+1)..k_r
        (11, 11, 14, 21),
        (12, 10, 14, 22),
        (13, 10, 15, 22),
        (14, 10, 15, 23),
        (15, 10, 16, 23),
        (16, 11, 16, 25),
        (17, 11, 17, 26),
        (18, 12, 17, 25),
    ]
    for y, wl, wr, kr in body_rows:
        # White stone chest & belly
        for x in range(wl, wr + 1):
            if x == wl or (y == 18 and x <= 15):
                put(img, x, y, wht[0])
            elif y <= 13 and x <= wl + 2:
                put(img, x, y, wht[6])
            elif y <= 15 and x <= wl + 3:
                put(img, x, y, wht[5])
            elif y <= 16:
                put(img, x, y, wht[4])
            else:
                put(img, x, y, wht[3] if x <= 14 else wht[2])

        # Black stone wing, back & projecting tail
        wing_start = wr + 1
        for x in range(wing_start, kr + 1):
            if x == kr or (y == 16 and x >= 24) or (y == 17 and x == 26) or (y == 18 and x >= 21):
                put(img, x, y, kur[0])
            elif x == wing_start:
                # Chiseled relief edge of folded wing against white breast
                put(img, x, y, kur[5] if y <= 15 else kur[4])
            elif x == wing_start + 1 and y <= 16:
                # Carved groove just behind wing leading edge
                put(img, x, y, kur[2])
            elif x == kr - 1 and y <= 15:
                # Lit upper-back top plane edge
                put(img, x, y, kur[4])
            elif y == 17 and 22 <= x <= 25:
                # Upper plane of projecting stone tail
                put(img, x, y, kur[3])
            elif y >= 16 and x >= 19:
                put(img, x, y, kur[1])
            else:
                put(img, x, y, kur[3] if y <= 14 else kur[2])

    # Crisp bottom outline under tail overhang (y=19, hovering cleanly above plinth)
    hline(img, 19, 24, 19, kur[0])
    put(img, 13, 18, wht[0])
    put(img, 14, 18, wht[2])
    put(img, 15, 18, wht[2])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(
                f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-tilted-citrus-chute", (48, 32), build_tilted_citrus_chute()),
        ("fa-harbor-sailors-jumper", (32, 32), build_sailors_jumper()),
        ("fa-harbor-puffin-statue", (32, 32), build_puffin_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()