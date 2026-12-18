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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_boot_scraper() -> Image.Image:
    """
    fa-saloon-boot-scraper (16x16):
    Strict 3/4 top-down view of one horizontal iron blade held between two short
    iron posts set into a flat stone, with scraped mud on the stone under the blade.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    I = PAL["steel"]
    S = PAL["stone"]
    M = PAL["soil"]
    K = PAL["ink"]

    # 1. Soft opaque contact shadow beneath and at bottom-right of flat stone
    put(img, 2, 15, K[1])
    draw.rectangle([3, 15, 13, 15], fill=K[0])
    put(img, 14, 15, K[1])
    put(img, 15, 14, K[0])

    # 2. Flat stone slab (3/4 top plane y=7..11, front vertical face y=12..13, outlines y=6 & y=14)
    draw.rectangle([1, 6, 14, 6], fill=S[1])
    put(img, 14, 6, S[0])
    draw.rectangle([0, 7, 15, 13], fill=S[0])
    draw.rectangle([1, 14, 14, 14], fill=S[0])

    # Stone top plane fill (lit from top-left)
    draw.rectangle([1, 7, 7, 10], fill=S[5])
    draw.rectangle([8, 7, 14, 10], fill=S[4])
    put(img, 1, 7, S[6])
    put(img, 1, 8, S[6])
    put(img, 2, 7, S[6])
    put(img, 14, 9, S[3])
    put(img, 14, 10, S[3])

    # Stone top-front bevel highlight row (y=11)
    for x, col in enumerate([S[6], S[6], S[5], S[6], S[5], S[5], S[5], S[5], S[5], S[5], S[4], S[4], S[4], S[3]], start=1):
        put(img, x, 11, col)

    # Stone vertical front face (y=12..13) showing slab depth and chiseled stone texture
    front_row_12 = [S[3], S[4], S[3], S[3], S[2], S[2], S[2], S[3], S[2], S[2], S[2], S[1], S[1], S[1]]
    front_row_13 = [S[2], S[2], S[2], S[1], S[2], S[1], S[1], S[1], S[2], S[1], S[1], S[1], S[0], S[0]]
    for idx, x in enumerate(range(1, 15)):
        put(img, x, 12, front_row_12[idx])
        put(img, x, 13, front_row_13[idx])

    # 3. Scraped mud clump sitting on the flat stone directly beneath the blade (y=9..11, x=5..10)
    # Row y=8 remains exposed light stone (x=5..10) so the clearance gap under the blade reads clearly at 1x
    mud_pixels = [
        (5, 9, M[1]), (6, 9, M[3]), (7, 9, M[4]), (8, 9, M[3]), (9, 9, M[2]), (10, 9, M[0]),
        (5, 10, M[0]), (6, 10, M[2]), (7, 10, M[3]), (8, 10, M[2]), (9, 10, M[1]), (10, 10, M[0]),
        (6, 11, M[0]), (7, 11, M[1]), (8, 11, M[0]),
    ]
    for mx, my, mc in mud_pixels:
        put(img, mx, my, mc)

    # 4. Two short iron posts set into sockets on the flat stone (left x=2..4, right x=11..13, y=1..10)
    # Post socket shading on stone around bases
    put(img, 1, 10, S[4])
    put(img, 3, 11, S[4])
    put(img, 12, 11, S[3])

    # Left post outline & shading
    draw.rectangle([2, 1, 4, 10], fill=I[0])
    put(img, 3, 2, I[6])  # 3/4 post top cap glint
    put(img, 3, 3, I[5])
    put(img, 3, 4, I[5])
    put(img, 3, 5, I[4])
    put(img, 3, 6, I[4])
    put(img, 3, 7, I[4])
    put(img, 3, 8, I[3])
    put(img, 3, 9, I[2])
    put(img, 3, 10, I[1])

    # Right post outline & shading
    draw.rectangle([11, 1, 13, 10], fill=I[0])
    put(img, 12, 2, I[5])  # 3/4 post top cap
    put(img, 12, 3, I[4])
    put(img, 12, 4, I[4])
    put(img, 12, 5, I[3])
    put(img, 12, 6, I[2])
    put(img, 12, 7, I[3])
    put(img, 12, 8, I[2])
    put(img, 12, 9, I[2])
    put(img, 12, 10, I[1])

    # 5. Horizontal iron scraper blade suspended between the two posts (y=3..7, x=4..11)
    # Top outline of blade (y=3)
    draw.rectangle([5, 3, 10, 3], fill=I[0])
    # Sharp 3/4 top scraping bevel of blade (y=4) + post bracket joints at x=4, 11
    blade_top = {4: I[4], 5: I[6], 6: I[6], 7: I[5], 8: I[5], 9: I[4], 10: I[4], 11: I[3]}
    for bx, bc in blade_top.items():
        put(img, bx, 4, bc)
    # Upper vertical front face of blade (y=5)
    blade_mid1 = {4: I[2], 5: I[4], 6: I[4], 7: I[3], 8: I[3], 9: I[2], 10: I[2], 11: I[1]}
    for bx, bc in blade_mid1.items():
        put(img, bx, 5, bc)
    # Lower vertical front face of blade (y=6)
    blade_mid2 = {4: I[1], 5: I[3], 6: I[3], 7: I[2], 8: I[2], 9: I[1], 10: I[1], 11: I[1]}
    for bx, bc in blade_mid2.items():
        put(img, bx, 6, bc)
    # Bottom dark iron outline of suspended blade (y=7)
    draw.rectangle([5, 7, 10, 7], fill=I[0])

    return img


def stamp_basket_onion(
    img: Image.Image,
    x0: int,
    y0: int,
    wide: bool = False,
    protrude_top: bool = False,
) -> None:
    """
    Draws a round golden onion inside the basket with dark golden-brown crevices,
    4-5 warm golden shades under top-left light, and a visible pale papery top crown.
    """
    Y = PAL["yellow"]
    O = PAL["orange"]
    C = PAL["cream"]
    T = PAL["straw"]

    if not wide:
        # 4x5 footprint (x0..x0+3, y0..y0+4)
        grid = [
            [Y[0], C[6], T[4], Y[0]],
            [Y[4], Y[5], Y[4], O[4]],
            [Y[3], Y[4], O[4], O[3]],
            [Y[1], O[3], O[2], Y[1]],
            [Y[0], Y[0], Y[0], Y[0]],
        ]
        if protrude_top:
            put(img, x0 + 1, y0 - 1, T[0])
            put(img, x0 + 2, y0 - 1, T[0])
    else:
        # 5x6 hero onion footprint (x0..x0+4, y0..y0+5)
        grid = [
            [Y[0], Y[0], C[6], T[4], Y[0]],
            [Y[0], Y[4], Y[5], Y[4], Y[0]],
            [Y[4], Y[5], Y[4], O[4], O[3]],
            [Y[3], Y[4], Y[3], O[4], O[2]],
            [Y[1], O[3], O[3], O[2], Y[1]],
            [Y[0], Y[0], Y[0], Y[0], Y[0]],
        ]

    for dy, row in enumerate(grid):
        for dx, col in enumerate(row):
            put(img, x0 + dx, y0 + dy, col)


def stamp_braid_onion(img: Image.Image, x0: int, y0: int, side: str) -> None:
    """
    Draws a 5x5 round golden onion braided onto the hanging straw cord,
    with its papery neck angled inward toward the central plait.
    """
    Y = PAL["yellow"]
    O = PAL["orange"]
    T = PAL["straw"]

    if side == "left":
        grid = [
            [None, Y[0], Y[0], T[4], None],
            [Y[0], Y[4], Y[5], Y[4], Y[0]],
            [Y[0], Y[3], Y[4], O[3], Y[0]],
            [Y[0], Y[1], O[3], O[2], Y[0]],
            [None, Y[0], Y[0], Y[0], None],
        ]
    else:
        grid = [
            [None, T[4], Y[0], Y[0], None],
            [Y[0], Y[5], Y[4], O[4], Y[0]],
            [Y[0], Y[4], Y[3], O[3], Y[0]],
            [Y[0], O[3], O[2], Y[1], Y[0]],
            [None, Y[0], Y[0], Y[0], None],
        ]

    for dy, row in enumerate(grid):
        for dx, col in enumerate(row):
            if col is not None:
                put(img, x0 + dx, y0 + dy, col)


def draw_onion_braid_basket() -> Image.Image:
    """
    fa-onion-braid-basket (16x32):
    Strict high 3/4 top-down view of a wide, low woven wicker basket full of
    round golden onions with visible papery tops, and one braided onion string
    laid over the front-right rim and draping down onto the ground.
    """
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    C = PAL["cream"]
    T = PAL["straw"]
    K = PAL["ink"]

    # 1. Soft ground contact shadow under the low wicker basket and hanging braid
    for sx in (2, 3, 12, 13):
        put(img, sx, 23, K[1])
    draw.rectangle([3, 24, 6, 24], fill=K[0])
    put(img, 2, 24, K[1])
    draw.rectangle([6, 26, 8, 26], fill=K[0])
    draw.rectangle([11, 28, 13, 28], fill=K[0])
    put(img, 8, 29, K[1])
    put(img, 11, 29, K[1])
    put(img, 12, 29, K[1])
    draw.rectangle([8, 30, 11, 30], fill=K[0])

    # 2. Wide, low wicker basket silhouette & dark interior bed (x=0..15, y=4..23)
    draw.rectangle([4, 4, 11, 4], fill=W[0])
    draw.rectangle([2, 5, 13, 5], fill=W[0])
    draw.rectangle([1, 6, 14, 6], fill=W[0])
    draw.rectangle([0, 7, 15, 19], fill=W[0])
    draw.rectangle([1, 20, 14, 21], fill=W[0])
    draw.rectangle([2, 22, 13, 22], fill=W[0])
    draw.rectangle([4, 23, 11, 23], fill=W[0])

    # Fill inner basket cavity with dark onion-crevice shade so no holes appear between bulbs
    draw.rectangle([2, 6, 13, 14], fill=Y[0])

    # Back and side wicker rim arcs framing the open top plane
    for x in range(4, 8):
        put(img, x, 5, W[5])
    for x in range(8, 12):
        put(img, x, 5, W[4])
    put(img, 2, 6, W[5])
    put(img, 3, 6, W[5])
    put(img, 12, 6, W[3])
    put(img, 13, 6, W[3])

    for y in range(7, 15):
        put(img, 1, y, W[5] if y < 12 else W[4])
        put(img, 14, y, W[3] if y < 11 else W[2])
    put(img, 2, 14, W[5])
    put(img, 13, 14, W[2])

    # 3. Low woven wicker front wall (y=17..22, only 6px high across 16px width)
    # Row y=17: under-rim overhang shadow + vertical wicker stakes
    for x in range(1, 15):
        if x % 3 == 0:
            col = W[3] if x < 9 else W[2]
        else:
            col = W[1]
        put(img, x, 17, col)

    # Rows y=18..22: alternating horizontal wicker plait weave shaded top-left to bottom-right
    for y in range(18, 23):
        x_start, x_end = (1, 14) if y <= 19 else ((2, 13) if y <= 21 else (4, 11))
        shift = (y % 2) * 2
        for x in range(x_start, x_end + 1):
            phase = (x + shift) % 3
            if x <= 5:
                hi, mid, lo = W[6], W[5], W[3]
            elif x <= 10:
                hi, mid, lo = W[5], W[4], W[2]
            else:
                hi, mid, lo = W[3], W[2], W[1]
            if y >= 21:
                hi, mid, lo = mid, lo, W[1]
            col = hi if phase == 0 else (mid if phase == 1 else lo)
            put(img, x, y, col)

    # 4. Round golden onions packed into the open top of the wide basket (y=4..14)
    # Back row of 3 round golden onions
    stamp_basket_onion(img, 2, 5, wide=False, protrude_top=False)
    stamp_basket_onion(img, 10, 5, wide=False, protrude_top=False)
    stamp_basket_onion(img, 6, 4, wide=False, protrude_top=True)

    # Front/middle staggered row of 3 plump round golden onions + side tuck
    put(img, 3, 13, Y[4])
    put(img, 4, 13, O[3])
    stamp_basket_onion(img, 2, 9, wide=False, protrude_top=False)
    stamp_basket_onion(img, 10, 9, wide=False, protrude_top=False)
    stamp_basket_onion(img, 5, 8, wide=True, protrude_top=False)

    # Re-establish left/right inner rim edges cleanly where stamps touched x=2,13 at corners
    put(img, 1, 9, W[5])
    put(img, 14, 9, W[3])
    put(img, 2, 14, W[5])
    put(img, 13, 14, W[2])

    # 5. Thick rolled braided wicker front rim (y=15..16) enclosing the onions
    rim_y15 = [W[5], W[6], W[5], W[6], W[5], W[4], W[6], W[5], W[4], W[5], W[4], W[3], W[3], W[2]]
    rim_y16 = [W[3], W[4], W[5], W[3], W[5], W[4], W[2], W[4], W[3], W[2], W[3], W[2], W[2], W[1]]
    for idx, x in enumerate(range(1, 15)):
        put(img, x, 15, rim_y15[idx])
        put(img, x, 16, rim_y16[idx])

    # 6. One braided onion string laid over the front-right rim and hanging down (y=12..29)
    # Contact shadow cast by the draped braid onto the wicker rim & front wall
    for sy in range(15, 20):
        put(img, 12, sy, W[0] if sy <= 16 else W[1])
    put(img, 5, 18, W[1])
    put(img, 5, 21, W[0])

    # Top of braided straw cord resting on the onions inside the rim (y=12..14)
    put(img, 8, 12, T[0])
    put(img, 9, 12, T[0])
    braid_top = [
        (8, 13, T[0]), (9, 13, C[6]), (10, 13, T[3]), (11, 13, T[0]),
        (8, 14, T[0]), (9, 14, T[4]), (10, 14, C[5]), (11, 14, T[0]),
        # Crossing directly OVER the front wicker rim (y=15..17)
        (8, 15, T[0]), (9, 15, C[6]), (10, 15, T[4]), (11, 15, T[0]),
        (8, 16, T[0]), (9, 16, T[3]), (10, 16, C[5]), (11, 16, T[0]),
        (8, 17, T[0]), (9, 17, C[5]), (10, 17, T[3]), (11, 17, T[0]),
    ]
    for bx, by, bc in braid_top:
        put(img, bx, by, bc)

    # Four staggered round golden onions braided left-right-left-right down the plait
    stamp_braid_onion(img, 5, 17, side="left")
    stamp_braid_onion(img, 10, 19, side="right")
    stamp_braid_onion(img, 5, 21, side="left")
    stamp_braid_onion(img, 10, 23, side="right")

    # Continuous woven straw plait spine running down x=9..10 between the braided bulbs + tassel tail
    spine_rows = [
        (17, C[6], T[3]),
        (18, T[4], C[5]),
        (19, C[5], T[3]),
        (20, T[3], C[5]),
        (21, C[5], T[4]),
        (22, T[4], C[5]),
        (23, C[5], T[3]),
        (24, T[3], C[5]),
        (25, C[5], T[4]),
        (26, T[4], C[5]),
        (27, C[5], T[3]),
        (28, T[4], T[3]),
    ]
    for sy, c_left, c_right in spine_rows:
        put(img, 9, sy, c_left)
        put(img, 10, sy, c_right)

    # Straw outline around bottom braided tail (y=27..29)
    put(img, 8, 27, T[0])
    put(img, 8, 28, T[0])
    put(img, 11, 28, T[0])
    put(img, 9, 29, T[0])
    put(img, 10, 29, T[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-saloon-boot-scraper", (16, 16), draw_boot_scraper()),
        ("fa-onion-braid-basket", (16, 32), draw_onion_braid_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()