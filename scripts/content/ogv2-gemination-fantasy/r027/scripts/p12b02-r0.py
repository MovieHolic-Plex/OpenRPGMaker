import os
import sys
from PIL import Image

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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_scroll_face(img: Image.Image, x0: int, y0: int, variant: int) -> None:
    c = RAMP["cream"]
    # 8x5 round parchment end with crisp rim and inner spiral curl
    hline(img, x0 + 1, x0 + 6, y0, c[0])
    hline(img, x0 + 1, x0 + 6, y0 + 4, c[0])
    for dy in (1, 2, 3):
        put(img, x0, y0 + dy, c[0])
        put(img, x0 + 7, y0 + dy, c[0])

    # Lit parchment interior (top-left light -> bottom-right shade)
    row1 = [c[6], c[6], c[6], c[5], c[5], c[4]]
    row2 = [c[6], c[5], c[5], c[5], c[5], c[4]]
    row3 = [c[5], c[4], c[5], c[5], c[4], c[3]]
    for i in range(6):
        put(img, x0 + 1 + i, y0 + 1, row1[i])
        put(img, x0 + 1 + i, y0 + 2, row2[i])
        put(img, x0 + 1 + i, y0 + 3, row3[i])

    # Crisp dark spiral curl inside each round scroll end
    if variant == 0:
        put(img, x0 + 3, y0 + 2, c[0])
        put(img, x0 + 4, y0 + 2, c[1])
        put(img, x0 + 5, y0 + 3, c[1])
        put(img, x0 + 2, y0 + 3, c[3])
    else:
        put(img, x0 + 4, y0 + 2, c[0])
        put(img, x0 + 3, y0 + 2, c[1])
        put(img, x0 + 2, y0 + 3, c[1])
        put(img, x0 + 5, y0 + 3, c[3])


def build_scroll_pyramid() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    c = RAMP["cream"]
    w = RAMP["wood"]
    b = RAMP["blue"]
    r = RAMP["red"]
    ink = RAMP["ink"]

    # Ground contact shadow
    hline(img, 2, 29, 15, ink[0])
    put(img, 1, 15, ink[1])
    put(img, 30, 15, ink[1])

    # Low wooden stand: inner cradle bed, side cradle posts (with 3/4 top planes), base beam, feet
    rect(img, 4, 12, 27, 13, w[1])
    for dx in (11, 12, 19, 20):
        put(img, dx, 13, w[2])

    # Left cradle post (lit from top-left)
    hline(img, 2, 3, 9, w[0])
    put(img, 1, 10, w[0])
    put(img, 2, 10, w[6])
    put(img, 3, 10, w[5])
    for y in range(11, 14):
        put(img, 1, y, w[0])
        put(img, 2, y, w[5] if y == 11 else w[4])
        put(img, 3, y, w[3])

    # Right cradle post (shaded side)
    hline(img, 28, 29, 9, w[0])
    put(img, 28, 10, w[4])
    put(img, 29, 10, w[3])
    put(img, 30, 10, w[0])
    for y in range(11, 14):
        put(img, 28, y, w[3])
        put(img, 29, y, w[2])
        put(img, 30, y, w[0])

    # Front horizontal wooden plank
    put(img, 1, 14, w[0])
    put(img, 30, 14, w[0])
    for x in range(2, 30):
        if x < 10:
            shade = w[6] if x in (3, 4) else (w[4] if x == 8 else w[5])
        elif x < 20:
            shade = w[3] if x == 15 else w[4]
        else:
            shade = w[2] if x >= 26 else w[3]
        put(img, x, 14, shade)

    # Low wooden block feet
    for x, col in ((2, w[0]), (3, w[3]), (4, w[2]), (5, w[1]), (6, w[0])):
        put(img, x, 15, col)
    for x, col in ((25, w[0]), (26, w[2]), (27, w[1]), (28, w[1]), (29, w[0])):
        put(img, x, 15, col)

    # --- Tier 1 (Bottom 3 scrolls): receding outer cylinders, front ends, broad blue belt ---
    # Left bottom scroll receding cylinder
    hline(img, 5, 8, 6, c[0])
    put(img, 4, 7, c[0])
    hline(img, 5, 7, 7, c[5])
    put(img, 8, 7, c[4])
    # Right bottom scroll receding cylinder
    hline(img, 23, 26, 6, c[0])
    put(img, 23, 7, c[3])
    hline(img, 24, 26, 7, c[4])
    put(img, 27, 7, c[0])

    draw_scroll_face(img, 4, 9, variant=1)
    draw_scroll_face(img, 12, 9, variant=0)
    draw_scroll_face(img, 20, 9, variant=0)

    # Blue belt wrapping outer bottom cylinders
    put(img, 4, 8, b[0])
    put(img, 5, 8, b[5])
    put(img, 6, 8, b[4])
    put(img, 7, 8, b[4])
    put(img, 4, 9, b[0])
    put(img, 5, 9, b[3])
    put(img, 6, 9, b[3])
    put(img, 7, 9, b[2])
    put(img, 4, 10, b[0])

    put(img, 24, 8, b[3])
    put(img, 25, 8, b[3])
    put(img, 26, 8, b[2])
    put(img, 27, 8, b[0])
    put(img, 24, 9, b[2])
    put(img, 25, 9, b[1])
    put(img, 26, 9, b[1])
    put(img, 27, 9, b[0])
    put(img, 27, 10, b[0])

    # Belt diagonal step up to middle tier
    put(img, 7, 6, b[0])
    put(img, 7, 7, b[4])
    put(img, 24, 6, b[0])
    put(img, 24, 7, b[2])

    # --- Tier 2 (Middle 2 scrolls): receding cylinders, front ends, broad blue belt ---
    hline(img, 9, 12, 3, c[0])
    put(img, 8, 4, c[0])
    hline(img, 9, 11, 4, c[5])
    put(img, 12, 4, c[4])

    hline(img, 19, 22, 3, c[0])
    put(img, 19, 4, c[3])
    hline(img, 20, 22, 4, c[4])
    put(img, 23, 4, c[0])

    draw_scroll_face(img, 8, 6, variant=0)
    draw_scroll_face(img, 16, 6, variant=1)

    # Blue belt wrapping middle cylinders
    put(img, 8, 5, b[0])
    put(img, 9, 5, b[5])
    put(img, 10, 5, b[4])
    put(img, 11, 5, b[4])
    put(img, 8, 6, b[0])
    put(img, 9, 6, b[3])
    put(img, 10, 6, b[3])
    put(img, 11, 6, b[2])

    put(img, 20, 5, b[3])
    put(img, 21, 5, b[3])
    put(img, 22, 5, b[2])
    put(img, 23, 5, b[0])
    put(img, 20, 6, b[2])
    put(img, 21, 6, b[1])
    put(img, 22, 6, b[1])
    put(img, 23, 6, b[0])

    # Belt diagonal step up to top tier
    put(img, 11, 3, b[0])
    put(img, 11, 4, b[4])
    put(img, 20, 3, b[0])
    put(img, 20, 4, b[2])

    # --- Tier 3 (Top scroll): receding cylinder, front end, broad blue belt ---
    hline(img, 13, 18, 0, c[0])
    put(img, 12, 1, c[0])
    hline(img, 13, 15, 1, c[6])
    hline(img, 16, 18, 1, c[5])
    put(img, 19, 1, c[0])

    draw_scroll_face(img, 12, 3, variant=0)

    # Broad blue belt over top scroll cylinder
    put(img, 12, 2, b[0])
    hline(img, 13, 15, 2, b[5])
    hline(img, 16, 18, 2, b[4])
    put(img, 19, 2, b[0])
    put(img, 12, 3, b[0])
    hline(img, 13, 15, 3, b[3])
    hline(img, 16, 18, 3, b[2])
    put(img, 19, 3, b[0])

    # --- Two scrolls with distinct forked red ribbons ---
    # Ribbon 1 trailing from top scroll into center valley
    put(img, 15, 7, r[2])
    put(img, 15, 8, r[4])
    put(img, 16, 8, r[3])
    put(img, 14, 9, r[4])
    put(img, 16, 9, r[2])
    put(img, 14, 10, r[1])

    # Ribbon 2 draping from bottom-right scroll over the wooden stand front
    put(img, 23, 13, r[2])
    put(img, 24, 13, r[3])
    put(img, 22, 14, r[4])
    put(img, 23, 14, r[3])
    put(img, 25, 14, r[3])
    put(img, 22, 15, r[1])
    put(img, 25, 15, r[0])

    return img


def draw_clay_tablet(
    img: Image.Image,
    x0: int,
    y0: int,
    width: int,
    y1: int,
    shades: dict[str, tuple[int, int, int, int]],
    row_offset: int,
) -> None:
    x1 = x0 + width - 1
    # Sharp 90-degree rectangular slab outline (no rounded loaf corners)
    hline(img, x0, x1, y0, shades["out"])
    for y in range(y0, y1 + 1):
        put(img, x0, y, shades["out"])
        put(img, x1, y, shades["out"])

    # Flat 3/4 top thickness plane
    for x in range(x0 + 1, x1):
        put(img, x, y0 + 1, shades["glint"] if x <= x0 + 3 else shades["top"])

    # Sharp horizontal bevel edge between top plane and flat vertical front face
    for x in range(x0 + 1, x1):
        put(img, x, y0 + 2, shades["top"] if x == x0 + 1 else shades["bevel"])

    # Flat rectangular front face with crisp left highlight bevel & right shadow bevel
    for y in range(y0 + 3, y1 + 1):
        put(img, x0 + 1, y, shades["top"] if y < y1 else shades["face"])
        for x in range(x0 + 2, x1 - 1):
            put(img, x, y, shades["shadow"] if y == y1 else shades["face"])
        put(img, x1 - 1, y, shades["bevel"])

    # Horizontal rows of tiny cuneiform wedge marks (broad dark head + tapered tail)
    patterns = [
        [(0, "H"), (1, "t"), (3, "V"), (5, "H"), (6, "t")],
        [(0, "V"), (2, "H"), (3, "t"), (5, "H"), (6, "t")],
        [(0, "H"), (1, "t"), (3, "H"), (4, "t"), (6, "V")],
    ]
    row_idx = 0
    for wy in range(y0 + 3, y1 - 1, 2):
        pat = patterns[(row_idx + row_offset) % len(patterns)]
        for dx, kind in pat:
            px = x0 + 2 + dx
            if px <= x1 - 2:
                if kind == "H":
                    put(img, px, wy, shades["w_dark"])
                elif kind == "t":
                    put(img, px, wy, shades["w_mid"])
                elif kind == "V":
                    put(img, px, wy, shades["w_dark"])
                    if wy + 1 < y1:
                        put(img, px, wy + 1, shades["w_mid"])
        row_idx += 1


def build_tablet_basket() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w = RAMP["wood"]
    dw = RAMP["darkwood"]
    ink = RAMP["ink"]
    cedar = RAMP["cedar"]
    soil = RAMP["soil"]
    aka = RAMP["aka"]
    cream = RAMP["cream"]

    # Soft opaque rectangular contact shadow under basket
    hline(img, 3, 28, 29, ink[0])
    put(img, 2, 29, ink[1])
    put(img, 29, 29, ink[1])
    hline(img, 5, 26, 30, ink[0])
    hline(img, 3, 4, 30, ink[1])
    hline(img, 27, 28, 30, ink[1])

    # Basket back rim & deep dark interior cavity (3/4 top opening)
    hline(img, 3, 28, 10, w[0])
    put(img, 2, 11, w[0])
    put(img, 29, 11, w[0])
    for x in range(3, 29):
        braid = [w[4], w[3], w[2]][x % 3]
        put(img, x, 11, braid)

    rect(img, 4, 12, 27, 17, dw[0])
    # Subtle inner woven wall texture at left/right interior corners
    for y in range(12, 17):
        put(img, 4, y, w[1] if y % 2 == 0 else dw[1])
        put(img, 5, y, dw[1])
        put(img, 26, y, dw[1])
        put(img, 27, y, w[1] if y % 2 == 1 else dw[1])

    # Receding left and right braided side rims of the rectangular basket
    for y in range(12, 18):
        put(img, 2, y, w[0])
        put(img, 3, y, w[5] if y % 2 == 0 else w[4])
        put(img, 28, y, w[4] if y % 2 == 0 else w[3])
        put(img, 29, y, w[0])

    # Clay material shade tables for distinct natural baked/raw clay tablets
    clay_buff = {
        "out": cream[0],
        "w_dark": cream[1],
        "w_mid": cream[2],
        "bevel": cream[2],
        "shadow": cream[2],
        "face": cream[3],
        "top": cream[4],
        "glint": cream[5],
    }
    clay_terracotta = {
        "out": aka[0],
        "w_dark": aka[2],
        "w_mid": aka[4],
        "bevel": aka[4],
        "shadow": aka[4],
        "face": aka[5],
        "top": aka[6],
        "glint": aka[7],
    }
    clay_taupe = {
        "out": soil[0],
        "w_dark": soil[1],
        "w_mid": soil[2],
        "bevel": soil[3],
        "shadow": soil[3],
        "face": soil[4],
        "top": soil[5],
        "glint": soil[5],
    }
    clay_ochre = {
        "out": cedar[0],
        "w_dark": cedar[1],
        "w_mid": cedar[3],
        "bevel": cedar[3],
        "shadow": cedar[4],
        "face": cedar[5],
        "top": cedar[6],
        "glint": cedar[6],
    }

    # Four wide, flat square/rectangular clay tablets standing upright (back-to-front)
    draw_clay_tablet(img, x0=9, y0=2, width=11, y1=11, shades=clay_buff, row_offset=0)
    draw_clay_tablet(img, x0=16, y0=4, width=11, y1=16, shades=clay_terracotta, row_offset=1)
    draw_clay_tablet(img, x0=5, y0=5, width=11, y1=16, shades=clay_taupe, row_offset=2)
    draw_clay_tablet(img, x0=11, y0=7, width=11, y1=16, shades=clay_ochre, row_offset=0)

    # Side woven loop handles on basket
    put(img, 2, 14, w[0])
    put(img, 29, 14, w[0])
    left_handle = [w[6], w[5], w[4], w[3], w[2]]
    right_handle = [w[4], w[3], w[3], w[2], w[1]]
    for i, y in enumerate(range(15, 20)):
        put(img, 1, y, w[0])
        put(img, 2, y, left_handle[i])
        put(img, 29, y, right_handle[i])
        put(img, 30, y, w[0])
    put(img, 2, 20, w[0])
    put(img, 29, 20, w[0])

    # Front braided basket rim (overlaps bottom of upright tablets at y=17..18)
    put(img, 2, 17, w[0])
    put(img, 29, 17, w[0])
    put(img, 2, 18, w[0])
    put(img, 29, 18, w[0])
    for x in range(3, 29):
        if x < 19:
            top_c = [w[6], w[5], w[3]][x % 3]
            bot_c = [w[4], w[3], w[2]][(x - 1) % 3]
        else:
            top_c = [w[5], w[4], w[2]][x % 3]
            bot_c = [w[3], w[2], w[1]][(x - 1) % 3]
        put(img, x, 17, top_c)
        put(img, x, 18, bot_c)

    # Dark woven reed front face (4 brick-offset 2px plait bands, y=19..26)
    for y in range(19, 27):
        x_left = 3 if y == 26 else 2
        x_right = 28 if y == 26 else 29
        put(img, x_left, y, w[0])
        put(img, x_right, y, w[0])

        band = (y - 19) // 2
        is_top_half = (y - 19) % 2 == 0
        for x in range(x_left + 1, x_right):
            seg = (x + 2 * (band % 2)) % 4
            right_shade = 1 if x >= 19 else 0
            under_rim = 1 if y == 19 else 0
            if seg == 3:
                col = w[0] if (x >= 21 or not is_top_half) else w[1]
            elif seg == 0:
                idx = (4 if is_top_half else 3) - right_shade - under_rim
                col = w[max(1, idx)]
            else:
                idx = (5 if is_top_half else 3) - right_shade - under_rim
                col = w[max(1, idx)]
            put(img, x, y, col)

    # Braided bottom base binding of basket (y=27..28)
    put(img, 3, 27, w[0])
    put(img, 28, 27, w[0])
    for x in range(4, 28):
        if x % 3 == 0:
            put(img, x, 27, w[1])
        else:
            put(img, x, 27, w[4] if x < 18 else w[3])
    hline(img, 4, 27, 28, w[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-scroll-pyramid", (32, 16), build_scroll_pyramid()),
        ("fa-library-tablet-basket", (32, 32), build_tablet_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()