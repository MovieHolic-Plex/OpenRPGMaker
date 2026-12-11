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
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def slope_offset(x: int) -> int:
    return max(0, min(6, (x - 3) // 6))


def draw_grapefruit(px, w: int, h: int, cx: int, cy: int) -> None:
    """Draw one small 5x5 round grapefruit (exact 3-5-5-5-3 circle) with top-left light."""
    yel = PAL["yellow"]
    org = PAL["orange"]

    # Outer 5x5 circular silhouette outlined in darkest yellow ramp shade
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            put(px, w, h, cx + dx, cy + dy, yel[0])

    # 3x3 lit spherical citrus volume (identical size for all fruits)
    put(px, w, h, cx - 1, cy - 1, yel[5])
    put(px, w, h, cx,     cy - 1, yel[4])
    put(px, w, h, cx - 1, cy,     yel[4])
    put(px, w, h, cx,     cy,     yel[4])
    put(px, w, h, cx + 1, cy - 1, yel[3])
    put(px, w, h, cx - 1, cy + 1, yel[3])
    put(px, w, h, cx + 1, cy,     org[4])
    put(px, w, h, cx,     cy + 1, yel[2])
    put(px, w, h, cx + 1, cy + 1, org[3])


def draw_tilted_citrus_chute() -> Image.Image:
    random.seed(42)
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadows under the four legs and low right end (opaque dark ramp pixels)
    shadow_pads = [
        # Back-left leg shadow
        (9, 25, pavement[0]), (14, 25, pavement[0]),
        (10, 25, asphalt[0]), (11, 25, asphalt[0]), (12, 25, asphalt[0]), (13, 25, asphalt[0]),
        (10, 26, asphalt[1]), (11, 26, asphalt[1]), (12, 26, asphalt[1]), (13, 26, asphalt[1]),
        # Back-right leg shadow
        (33, 27, pavement[0]), (38, 27, pavement[0]),
        (34, 27, asphalt[0]), (35, 27, asphalt[0]), (36, 27, asphalt[0]), (37, 27, asphalt[0]),
        (34, 28, asphalt[1]), (35, 28, asphalt[1]), (36, 28, asphalt[1]), (37, 28, asphalt[1]),
        # Front-left tall leg shadow
        (3, 29, asphalt[1]), (8, 29, asphalt[1]), (9, 29, pavement[0]),
        (4, 29, asphalt[0]), (5, 29, asphalt[0]), (6, 29, asphalt[0]), (7, 29, asphalt[0]),
        (4, 30, asphalt[1]), (5, 30, asphalt[0]), (6, 30, asphalt[0]), (7, 30, asphalt[1]), (8, 30, pavement[0]),
        # Front-right short leg & low catch end shadow
        (38, 29, asphalt[1]), (45, 29, asphalt[1]), (46, 29, pavement[0]),
        (39, 29, asphalt[0]), (40, 29, asphalt[0]), (41, 29, asphalt[0]), (42, 29, asphalt[0]),
        (43, 29, asphalt[0]), (44, 29, asphalt[0]),
        (39, 30, asphalt[1]), (40, 30, asphalt[0]), (41, 30, asphalt[0]), (42, 30, asphalt[0]),
        (43, 30, asphalt[1]), (44, 30, pavement[0]),
    ]
    for sx, sy, scol in shadow_pads:
        put(px, w, h, sx, sy, scol)

    # 2. Rear legs & depth tie-rung (3/4 top-down depth underneath the chute)
    # Back-left leg (x=10..13, y=19..25)
    draw.rectangle([10, 19, 13, 25], outline=wood[0], fill=wood[1])
    for y in range(20, 25):
        put(px, w, h, 11, y, wood[2])
        put(px, w, h, 12, y, wood[1])

    # Side tie-rung connecting front-left leg to back-left leg
    for x in (8, 9):
        put(px, w, h, x, 22, wood[0])
        put(px, w, h, x, 23, wood[3])
        put(px, w, h, x, 24, wood[1])
        put(px, w, h, x, 25, wood[0])

    # Back-right leg (x=34..37, y=23..27)
    draw.rectangle([34, 23, 37, 27], outline=wood[0], fill=wood[1])
    for y in range(24, 27):
        put(px, w, h, 35, y, wood[2])
        put(px, w, h, 36, y, wood[1])

    # 3. Diagonal wooden knee-brace supporting the tall left trestle span
    for dx in range(0, 10):
        bx = 7 + dx
        by = 26 - (dx // 2)
        put(px, w, h, bx, by - 1, wood[0])
        put(px, w, h, bx, by,     wood[4])
        put(px, w, h, bx, by + 1, wood[2])
        put(px, w, h, bx, by + 2, wood[0])

    # 4. Main tilted wooden trough interior & back rail (x=5..43)
    for x in range(5, 44):
        s = slope_offset(x)
        yb = 2 + s

        # Back rail outline & top edge (3/4 top plane)
        put(px, w, h, x, yb, wood[0])
        if x in (6, 7, 8, 12, 13):
            back_top = cedar[6]
        elif x < 28:
            back_top = cedar[5]
        else:
            back_top = cedar[4]
        put(px, w, h, x, yb + 1, back_top)
        put(px, w, h, x, yb + 2, wood[0])

        # Inner face of back plank
        put(px, w, h, x, yb + 3, wood[2])
        put(px, w, h, x, yb + 4, wood[3])

        # Open slanted wooden trough bed (two lengthwise boards with center chute groove)
        upper_plank = cedar[4] if (x + s) % 9 == 0 else wood[5]
        upper_mid = wood[3] if (x * 3) % 11 == 0 else wood[4]
        lower_plank = cedar[4] if (x + 4) % 10 == 0 else wood[5]
        lower_mid = wood[3] if (x * 5 + 2) % 13 == 0 else wood[4]

        put(px, w, h, x, yb + 5, upper_plank)
        put(px, w, h, x, yb + 6, upper_mid)
        put(px, w, h, x, yb + 7, wood[2])  # Center V/U-chute groove
        put(px, w, h, x, yb + 8, lower_plank)
        put(px, w, h, x, yb + 9, lower_mid)
        put(px, w, h, x, yb + 10, wood[3])

    # End-wall interior shadow edges at left (x=5) and right (x=43)
    for y in range(4, 13):
        put(px, w, h, 5, y, wood[2] if y > 6 else wood[1])
    for y in range(10, 19):
        put(px, w, h, 43, y, wood[1])

    # 5. Row of 7 small round grapefruits (all identical 5x5 size) rolling down the chute
    fruit_centers = [
        (8, 8),
        (14, 10),
        (20, 11),
        (25, 13),
        (30, 13),
        (35, 15),
        (40, 16),
    ]

    # Trough-bed contact shadows right beneath each rolling grapefruit
    for cx, cy in fruit_centers:
        for sx, sy in ((cx + 2, cy + 2), (cx, cy + 3), (cx + 1, cy + 3)):
            yb_s = 2 + slope_offset(sx)
            if yb_s + 3 <= sy <= yb_s + 10 and 5 <= sx <= 42:
                put(px, w, h, sx, sy, wood[1])

    for cx, cy in fruit_centers:
        draw_grapefruit(px, w, h, cx, cy)

    # 6. Front wooden side wall of the trough (showing 3/4 depth, double-slat seam & wood grain)
    for x in range(5, 44):
        s = slope_offset(x)
        yb = 2 + s

        # Inner edge & lit top thickness of front rail
        put(px, w, h, x, yb + 11, wood[0])
        if x < 16:
            front_top = cedar[6]
        elif x < 32:
            front_top = cedar[5]
        else:
            front_top = cedar[4]
        put(px, w, h, x, yb + 12, front_top)

        # Upper front plank face
        p_hi = wood[5] if x < 30 else wood[4]
        p_mid = wood[4] if x < 34 else wood[3]
        if x in (13, 26, 36):
            p_mid = wood[3] if x < 34 else wood[2]
        put(px, w, h, x, yb + 13, p_hi)
        put(px, w, h, x, yb + 14, p_mid)

        # Horizontal slat seam between front boards
        put(px, w, h, x, yb + 15, wood[1])

        # Lower front plank face (shaded darker toward bottom-right)
        l_hi = wood[4] if x < 25 else wood[3]
        l_lo = wood[3] if x < 21 else wood[2]
        if x in (11, 22, 33):
            l_hi = wood[3]
        put(px, w, h, x, yb + 16, l_hi)
        put(px, w, h, x, yb + 17, l_lo)

        # Bottom outline of trough side wall
        put(px, w, h, x, yb + 18, wood[0])

    # Vertical plank joints / iron nails along the long front boards
    for jx in (19, 31):
        yb_j = 2 + slope_offset(jx)
        put(px, w, h, jx, yb_j + 13, wood[2])
        put(px, w, h, jx, yb_j + 14, wood[1])
        put(px, w, h, jx, yb_j + 16, wood[2])
        put(px, w, h, jx, yb_j + 17, wood[1])

    # 7. Left high headboard (x=2..4, yb=2) & Right low catch stop-board (x=44..46, yb=8)
    # Left headboard
    for y in range(3, 20):
        put(px, w, h, 2, y, wood[0])
    put(px, w, h, 3, 2, wood[0])
    put(px, w, h, 4, 2, wood[0])
    for y in range(3, 14):
        put(px, w, h, 3, y, cedar[6])
        put(px, w, h, 4, y, cedar[5])
    put(px, w, h, 3, 14, wood[1])
    put(px, w, h, 4, 14, wood[1])
    for y in range(15, 20):
        put(px, w, h, 3, y, wood[4])
        put(px, w, h, 4, y, wood[3])
    put(px, w, h, 3, 20, wood[0])
    put(px, w, h, 4, 20, wood[0])

    # Right stop-board (closes low right end of chute)
    put(px, w, h, 44, 8, wood[0])
    put(px, w, h, 45, 8, wood[0])
    for y in range(9, 20):
        put(px, w, h, 44, y, cedar[4])
        put(px, w, h, 45, y, cedar[3])
    put(px, w, h, 44, 20, wood[1])
    put(px, w, h, 45, 20, wood[1])
    for y in range(21, 26):
        put(px, w, h, 44, y, wood[3])
        put(px, w, h, 45, y, wood[2])
    put(px, w, h, 44, 26, wood[0])
    put(px, w, h, 45, 26, wood[0])
    for y in range(9, 26):
        put(px, w, h, 46, y, wood[0])

    # Steel corner reinforcement brackets at left & right chute corners
    put(px, w, h, 3, 15, steel[5])
    put(px, w, h, 4, 15, steel[3])
    put(px, w, h, 5, 15, steel[0])

    put(px, w, h, 43, 21, steel[0])
    put(px, w, h, 44, 21, steel[4])
    put(px, w, h, 45, 21, steel[2])

    # 8. Front vertical timber legs bolted onto the chute front
    # Front-left tall leg (x=4..7, y=16..29)
    put(px, w, h, 4, 16, wood[0])
    put(px, w, h, 5, 16, cedar[5])
    put(px, w, h, 6, 16, cedar[4])
    put(px, w, h, 7, 16, wood[0])
    for y in range(17, 29):
        put(px, w, h, 4, y, wood[0])
        put(px, w, h, 5, y, wood[5] if y < 23 else wood[4])
        put(px, w, h, 6, y, wood[3] if y < 24 else wood[2])
        put(px, w, h, 7, y, wood[0])
    for x in range(4, 8):
        put(px, w, h, x, 29, wood[0])
    # Steel bolt head on front-left leg
    put(px, w, h, 5, 18, steel[5])
    put(px, w, h, 6, 18, steel[1])

    # Front-right short leg (x=39..42, y=22..29)
    put(px, w, h, 39, 22, wood[0])
    put(px, w, h, 40, 22, cedar[4])
    put(px, w, h, 41, 22, cedar[3])
    put(px, w, h, 42, 22, wood[0])
    for y in range(23, 29):
        put(px, w, h, 39, y, wood[0])
        put(px, w, h, 40, y, wood[4] if y < 26 else wood[3])
        put(px, w, h, 41, y, wood[2])
        put(px, w, h, 42, y, wood[0])
    for x in range(39, 43):
        put(px, w, h, x, 29, wood[0])
    # Steel bolt head on front-right leg
    put(px, w, h, 40, 24, steel[4])
    put(px, w, h, 41, 24, steel[1])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-harbor-tilted-citrus-chute"
    img = draw_tilted_citrus_chute()
    validate_sprite(img, (48, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()