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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for shades in PAL.values() for (r, g, b, _) in shades
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def bresenham(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: non-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is empty")


# ---------------------------------------------------------------------------
# Sprite 1: fa-cutwater-bookcase (32x48)
# Two teal hull planks meet in a pointed bow at the top and flare apart below,
# exposing two triangular shelves of cream books.
# ---------------------------------------------------------------------------
def draw_cutwater_bookcase() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    teal = PAL["teal"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow at the base (y=44..46)
    hline(img, 3, 28, 45, pavement[0])
    hline(img, 5, 26, 45, ink[0])
    hline(img, 4, 27, 46, pavement[0])
    hline(img, 8, 23, 46, ink[0])

    # Flaring boat-bow hull outer left profile xl[y], symmetric xr[y] = 31 - xl[y]
    xl_map: dict[int, int] = {}
    for y in range(2, 45):
        if y == 2:
            xl = 15
        elif y == 3:
            xl = 14
        elif y == 4:
            xl = 13
        elif y == 5:
            xl = 12
        elif y == 6:
            xl = 11
        elif y == 7:
            xl = 10
        elif y in (8, 9):
            xl = 9
        elif y in (10, 11):
            xl = 8
        elif y in (12, 13, 14):
            xl = 7
        elif y in (15, 16, 17, 18):
            xl = 6
        elif y in (19, 20, 21, 22, 23):
            xl = 5
        elif y in (24, 25, 26, 27, 28, 29):
            xl = 4
        elif y in (30, 31, 32, 33, 34, 35, 36):
            xl = 3
        else:
            xl = 2
        xl_map[y] = xl

    # Interior opening left profile ixl_map[y] for y=14..42 (pointed arch at top, flaring below)
    ixl_map: dict[int, int] = {}
    for y in range(14, 43):
        if y == 14:
            ixl = 14
        elif y == 15:
            ixl = 13
        elif y == 16:
            ixl = 12
        elif y == 17:
            ixl = 11
        else:
            ixl = xl_map[y] + 4
        ixl_map[y] = ixl

    # 2. Draw 3/4 Top-Down Boat-Bow Hood (y=2..16: clearly visible top plane ~32% of height)
    # Two curved clinker teal hull planks meet along the pointed central cutwater stem (x=15..16).
    for y in range(2, 17):
        xl = xl_map[y]
        xr = 31 - xl
        for x in range(xl, xr + 1):
            # If inside open cavity below y=14, skip (handled by interior pass)
            if y >= 14 and ixl_map[y] <= x <= (31 - ixl_map[y]):
                continue

            # Outer silhouette outline in teal[0]
            if x == xl or x == xr or y == 2:
                px(img, x, y, teal[0])
                continue

            # Central pointed bow stem / cutwater seam (x=15..16, y=3..13)
            if y <= 13 and x == 15:
                px(img, x, y, teal[5])
                continue
            if y <= 13 and x == 16:
                px(img, x, y, teal[1] if y > 4 else teal[2])
                continue

            # Left teal hull plank top slope (lit from top-left)
            if x < 15:
                dist_from_edge = x - xl
                # Clinker lapstrake seam separating the two overlapping plank strakes on left bow
                seam_y = 6 + (14 - x)
                if y == seam_y:
                    col = teal[2]
                elif y == seam_y + 1:
                    col = teal[5]
                elif dist_from_edge == 1:
                    col = teal[5] if y <= 11 else teal[4]
                elif y <= 8:
                    col = teal[5] if x >= 12 else teal[4]
                else:
                    col = teal[4]
                px(img, x, y, col)
            else:
                # Right teal hull plank top slope (shaded away from top-left light)
                dist_from_edge = xr - x
                seam_y = 6 + (x - 17)
                if y == seam_y:
                    col = teal[0]
                elif y == seam_y + 1:
                    col = teal[3]
                elif dist_from_edge == 1:
                    col = teal[1]
                elif y <= 8:
                    col = teal[3]
                else:
                    col = teal[2]
                px(img, x, y, col)

    # Front arch brow outline of the top bow hood (y=13..17)
    px(img, 15, 13, teal[0])
    px(img, 16, 13, teal[0])
    for y in range(14, 18):
        ixl = ixl_map[y]
        ixr = 31 - ixl
        px(img, ixl - 1, y, teal[0])
        px(img, ixr + 1, y, teal[0])
        if y >= 15:
            px(img, ixl - 2, y, teal[4])
            px(img, ixr + 2, y, teal[2])

    # 3. Draw Flaring Left & Right Teal Hull Plank Sides (y=17..44)
    for y in range(17, 45):
        xl = xl_map[y]
        xr = 31 - xl
        wall_w = 4 if y <= 42 else 6
        # Left flaring hull plank assembly (outer side + thick plank front face)
        for dx in range(wall_w):
            x = xl + dx
            if dx == 0 or (dx == wall_w - 1 and y <= 42) or y == 44:
                col = teal[0]
            elif dx == 1:
                # Lit outer hull bevel
                col = teal[4] if (y % 7 != 0) else teal[2]
            elif dx == 2:
                # Front-facing plank thickness with clinker lap joints
                if y in (20, 27, 34, 41):
                    col = teal[1]
                elif y in (21, 28, 35, 42):
                    col = teal[5]
                else:
                    col = teal[4]
            else:
                col = teal[3]
            px(img, x, y, col)

        # Right flaring hull plank assembly (shaded side + inner thickness)
        for dx in range(wall_w):
            x = xr - dx
            if dx == 0 or (dx == wall_w - 1 and y <= 42) or y == 44:
                col = teal[0]
            elif dx == 1:
                # Shaded outer-right hull side
                col = teal[1]
            elif dx == 2:
                if y in (20, 27, 34, 41):
                    col = teal[0]
                elif y in (21, 28, 35, 42):
                    col = teal[3]
                else:
                    col = teal[2]
            else:
                col = teal[2] if y % 7 != 0 else teal[1]
            px(img, x, y, col)

    # Subtle wooden trunnel pegs on the flaring teal hull planks
    for peg_y in (19, 26, 33, 40):
        xl = xl_map[peg_y]
        xr = 31 - xl
        px(img, xl + 2, peg_y, cedar[4])
        px(img, xr - 2, peg_y, cedar[2])

    # Extending hull chock feet down to y=45 on far left and far right
    hline(img, 3, 6, 45, teal[0])
    hline(img, 25, 28, 45, teal[0])
    hline(img, 4, 5, 44, teal[3])
    hline(img, 26, 27, 44, teal[1])

    # 4. Recessed Wooden Boat Interior (y=14..42)
    for y in range(14, 43):
        ixl = ixl_map[y]
        ixr = 31 - ixl
        for x in range(ixl, ixr + 1):
            # Central vertical inner keel stempost + diagonal boat ribs
            if x == 15:
                col = darkwood[3]
            elif x == 16:
                col = darkwood[1]
            elif (x + y) % 6 == 0 and x < 15:
                col = darkwood[2]
            elif (x - y) % 6 == 0 and x > 16:
                col = darkwood[2]
            else:
                col = darkwood[1] if x < 15 else darkwood[0]
            px(img, x, y, col)

    # 5. Upper Triangular Shelf (sits at y=24..27 inside flaring bow triangle y=14..27)
    # Visible 3/4 triangular shelf top surface converging toward the inner bow keel
    hline(img, 9, 22, 24, cedar[2])
    hline(img, 8, 15, 25, cedar[4])
    hline(img, 16, 23, 25, cedar[3])
    # Shelf front thickness & shadow
    hline(img, 8, 15, 26, wood[5])
    hline(img, 16, 23, 26, wood[3])
    hline(img, 8, 23, 27, wood[0])
    # Cast shadow below upper shelf
    hline(img, 8, 23, 28, darkwood[0])

    # Helper for upright 3/4 top-down cream book (2px top page plane + vertical spine)
    def draw_upright_book(
        x1: int,
        x2: int,
        y_top: int,
        y_bot: int,
        page_hi: tuple[int, int, int, int],
        spine_main: tuple[int, int, int, int],
        spine_shade: tuple[int, int, int, int],
        band_col: tuple[int, int, int, int],
    ) -> None:
        # Left/top outline or separator
        for y in range(y_top, y_bot + 1):
            for x in range(x1, x2 + 1):
                if y == y_top:
                    px(img, x, y, page_hi)
                elif y == y_top + 1:
                    px(img, x, y, cream[5] if x < x2 else cream[3])
                elif y in (y_top + 3, y_bot - 1):
                    px(img, x, y, band_col)
                else:
                    px(img, x, y, spine_main if x < x2 else spine_shade)
        # Crisp dark cream separator on right side and top corner outline
        vline(img, x2 + 1, y_top + 1, y_bot, cream[0])

    # Cream books on Upper Triangular Shelf (stepped triangular heights matching the bow arch!)
    # Leave 1px glimpse of triangular cedar shelf on left (x=8) & right (x=22..23)
    draw_upright_book(9, 10, 20, 25, cream[6], cream[4], cream[3], cream[2])
    vline(img, 8, 21, 24, cream[0])
    draw_upright_book(11, 13, 17, 25, cream[6], cream[5], cream[4], cream[2])
    draw_upright_book(14, 15, 16, 25, cream[6], kinari[4], kinari[3], cream[1])
    draw_upright_book(16, 18, 17, 25, cream[5], cream[4], cream[3], cream[2])
    px(img, 12, 20, cream[6])  # Spine title label highlight
    px(img, 17, 20, cream[5])

    # Leaning cream book on right side of upper shelf (x=19..22, y=19..25) exposing triangular corner
    bresenham(img, 19, 19, 21, 25, cream[4])
    bresenham(img, 20, 19, 22, 25, cream[3])
    px(img, 19, 18, cream[6])
    px(img, 20, 18, cream[5])
    bresenham(img, 21, 19, 23, 25, cream[0])

    # 6. Lower Triangular Shelf (y=29..43, wider flaring boat-hull bay x=6..25)
    # Visible 3/4 triangular wooden shelf top plane (y=39..40) + front edge (y=41..42)
    hline(img, 7, 24, 39, cedar[2])
    hline(img, 6, 15, 40, cedar[4])
    hline(img, 16, 25, 40, cedar[3])
    hline(img, 6, 15, 41, wood[5])
    hline(img, 16, 25, 41, wood[3])
    hline(img, 6, 25, 42, wood[0])
    # Wooden apron connecting the two flaring teal hull chock feet at y=43
    hline(img, 8, 15, 43, wood[3])
    hline(img, 16, 23, 43, wood[2])
    hline(img, 8, 23, 44, wood[0])

    # Cream books on Lower Triangular Shelf:
    # Left horizontal stack of 2 cream books (x=7..11, y=35..40) showing broad 3/4 top cover plane!
    hline(img, 7, 11, 35, cream[6])
    hline(img, 7, 11, 36, cream[5])
    hline(img, 7, 11, 37, cream[2])  # Cover lip
    hline(img, 7, 11, 38, cream[4])  # Fore-edge pages of lower flat book
    hline(img, 7, 11, 39, cream[5])
    hline(img, 7, 11, 40, cream[1])
    vline(img, 6, 36, 40, cream[0])
    vline(img, 12, 32, 40, cream[0])

    # Row of upright cream books rising in a triangular peak in the wider lower bay (x=13..24)
    draw_upright_book(13, 14, 32, 40, cream[6], cream[4], cream[3], cream[2])
    draw_upright_book(15, 17, 30, 40, cream[6], cream[5], cream[4], cream[2])
    px(img, 16, 34, cream[6])  # Vellum spine emblem
    draw_upright_book(18, 19, 31, 40, cream[5], kinari[4], kinari[3], cream[1])
    draw_upright_book(20, 21, 33, 40, cream[5], cream[3], cream[2], cream[1])

    # Leaning cream tome at right end (x=22..24, y=34..40) exposing right corner of cedar shelf
    bresenham(img, 22, 34, 23, 40, cream[4])
    bresenham(img, 23, 34, 24, 40, cream[2])
    px(img, 22, 33, cream[5])
    px(img, 23, 33, cream[4])
    bresenham(img, 24, 34, 25, 40, cream[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-captains-boot-planter (32x32)
# Three broad yellow blooms rise from the open cuff of a black leather boot
# with a folded red collar and a long upturned toe.
# ---------------------------------------------------------------------------
def draw_captains_boot_planter() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    foliage = PAL["foliage"]
    soil = PAL["soil"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on ground (y=28..30)
    hline(img, 4, 23, 29, pavement[0])
    hline(img, 6, 21, 29, ink[0])
    hline(img, 6, 10, 30, pavement[0])
    hline(img, 15, 21, 30, pavement[0])
    # Hovering ground shadow underneath the long upturned toe (x=24..28)
    hline(img, 24, 27, 29, pavement[0])
    hline(img, 25, 28, 28, pavement[0])

    # 2. Black Leather Boot with Long Upturned Toe (x=5..29, y=15..28)
    # Explicit column bounds (y_top, y_bot) across x=5..29 for crisp silhouette
    col_spans: dict[int, tuple[int, int]] = {
        5: (22, 27),
        6: (17, 28),
        7: (17, 28),
        8: (17, 28),
        9: (17, 28),
        10: (17, 28),
        11: (17, 27),  # Heel breast step
        12: (17, 26),  # Instep arch
        13: (17, 26),  # Instep arch
        14: (17, 27),
        15: (17, 28),
        16: (17, 28),
        17: (18, 28),
        18: (19, 28),
        19: (20, 28),
        20: (20, 28),
        21: (21, 28),
        22: (21, 27),
        23: (21, 27),
        24: (20, 26),  # Long toe begins curling upward
        25: (20, 25),
        26: (19, 24),
        27: (17, 22),
        28: (15, 20),
        29: (15, 18),  # Pointed upturned toe tip
    }

    boot_pixels = set()
    for x, (yt, yb) in col_spans.items():
        for y in range(yt, yb + 1):
            boot_pixels.add((x, y))
    # Slight backward curl tip pip at (27, 16)
    boot_pixels.add((27, 16))

    for (x, y) in sorted(boot_pixels):
        yt, yb = col_spans[x] if x != 27 or y >= 17 else (16, 22)
        is_border = (
            (x - 1, y) not in boot_pixels
            or (x + 1, y) not in boot_pixels
            or (x, y - 1) not in boot_pixels
            or (x, y + 1) not in boot_pixels
        )
        if is_border:
            px(img, x, y, kuro[0])
            continue

        # Stacked wooden/leather sole welt line 1px above bottom outline
        if y == yb - 1 and ((6 <= x <= 10) or (15 <= x <= 23)):
            px(img, x, y, darkwood[3] if x <= 18 else darkwood[2])
            continue

        # Overhang shadow directly beneath the folded red collar (y=17..19)
        if x <= 17 and y <= 19:
            px(img, x, y, kuro[1])
            continue

        # 3/4 Top plane of the long foot vamp/instep & curled toe crest (lit from top-left)
        if x >= 14:
            dy_from_top = y - yt
            if dy_from_top == 1:
                col = kuro[6] if (15 <= x <= 20 or 26 <= x <= 28) else kuro[5]
            elif dy_from_top == 2:
                col = kuro[5] if x <= 22 else kuro[4]
            elif dy_from_top == 3:
                col = kuro[3]
            elif dy_from_top == 4:
                col = kuro[2]
            else:
                col = kuro[1]
            px(img, x, y, col)
        else:
            # Cylindrical ankle shaft & sturdy heel counter (x=6..13)
            if x in (7, 8):
                col = kuro[5] if y <= 23 else kuro[4]
            elif x in (9, 10):
                col = kuro[4] if y <= 24 else kuro[3]
            elif x == 6:
                col = kuro[3]
            elif x in (11, 12):
                col = kuro[3] if y <= 23 else kuro[2]
            else:
                col = kuro[2]
            if y >= 26:
                col = kuro[1] if x >= 9 else kuro[2]
            px(img, x, y, col)

    # Extra crisp specular leather highlights on instep bridge and upturned curl
    px(img, 16, 20, kuro[6])
    px(img, 17, 20, kuro[6])
    px(img, 27, 17, kuro[5])
    px(img, 28, 16, kuro[6])

    # 3. Folded Red Captain's Collar & Open Cuff (x=3..19, y=9..18)
    # Back rim of red collar
    hline(img, 5, 17, 9, red[0])
    hline(img, 4, 18, 10, red[2])
    px(img, 4, 10, red[0])
    px(img, 18, 10, red[0])

    # Open 3/4 elliptical cuff mouth filled with dark potting soil (x=5..17, y=10..13)
    for y in range(10, 14):
        for x in range(5, 18):
            dx = (x - 11.0) / 6.2
            dy = (y - 11.5) / 2.0
            if dx * dx + dy * dy <= 1.0:
                if y == 10:
                    px(img, x, y, soil[0])
                elif x <= 10:
                    px(img, x, y, soil[1])
                else:
                    px(img, x, y, soil[2])

    # Folded red collar hanging skirt & 3/4 rolled top front rim (y=11..18, x=3..19)
    collar_pixels = set()
    for x in range(3, 20):
        # Front rolled top lip arches down in 3/4 perspective
        if x in (3, 19):
            yt, yb = 12, 16
        elif x in (4, 18):
            yt, yb = 11, 17
        elif x == 14:
            # Classic captain's cavalier V-notch in the folded red cuff
            yt, yb = 13, 16
        elif x == 15:
            yt, yb = 13, 15
        else:
            yt = 12 if x in (5, 16, 17) else 13
            yb = 18 if 6 <= x <= 13 else 17
        for y in range(yt, yb + 1):
            collar_pixels.add((x, y))

    for (x, y) in sorted(collar_pixels):
        is_left_or_right = (x - 1, y) not in collar_pixels or (x + 1, y) not in collar_pixels
        is_bottom = (x, y + 1) not in collar_pixels
        is_top = (x, y - 1) not in collar_pixels

        if is_left_or_right or is_bottom:
            px(img, x, y, red[0])
        elif is_top:
            # Rolled 3/4 top rim of the red folded collar (brightly lit on top-left)
            if x <= 9:
                px(img, x, y, red[5])
            elif x <= 14:
                px(img, x, y, red[4])
            else:
                px(img, x, y, red[3])
        else:
            # Vertical folded leather skirt shaded left-to-right
            if x <= 7:
                col = red[4]
            elif x <= 12:
                col = red[3]
            elif x <= 16:
                col = red[2]
            else:
                col = red[1]
            px(img, x, y, col)

    # Dark inner cuff crease separating soil opening from rolled front red lip
    hline(img, 6, 16, 12, red[0])
    px(img, 5, 11, red[0])
    px(img, 17, 11, red[0])
    # Re-highlight top-left rolled collar crest
    hline(img, 5, 9, 13, red[5])
    hline(img, 10, 13, 13, red[4])

    # 4. Lush Green Leaves Spilling from the Open Boot Cuff
    def draw_leaf(pts: list[tuple[int, int]], shade_hi: int, shade_lo: int) -> None:
        pset = set(pts)
        for (lx, ly) in pts:
            edge = (
                (lx - 1, ly) not in pset
                or (lx + 1, ly) not in pset
                or (lx, ly - 1) not in pset
                or (lx, ly + 1) not in pset
            )
            if edge:
                px(img, lx, ly, foliage[0])
            else:
                px(img, lx, ly, foliage[shade_hi] if lx <= 11 else foliage[shade_lo])

    # Backing foliage cluster inside cuff (x=5..17, y=5..12)
    for fy in range(5, 12):
        for fx in range(5, 18):
            if ((fx - 11) / 6.5) ** 2 + ((fy - 8.5) / 3.8) ** 2 <= 1.0:
                px(img, fx, fy, foliage[2] if fx <= 11 else foliage[1])

    # Left overhanging leaf (x=2..6, y=8..11)
    left_leaf = [
        (2, 9), (3, 8), (3, 9), (3, 10),
        (4, 8), (4, 9), (4, 10), (4, 11),
        (5, 9), (5, 10), (5, 11), (6, 10),
    ]
    draw_leaf(left_leaf, 5, 4)
    px(img, 3, 9, foliage[5])
    px(img, 4, 9, foliage[4])

    # Right overhanging leaf (x=16..21, y=7..10)
    right_leaf = [
        (16, 9), (17, 8), (17, 9), (17, 10),
        (18, 7), (18, 8), (18, 9), (18, 10),
        (19, 7), (19, 8), (19, 9), (20, 8), (20, 9), (21, 8),
    ]
    draw_leaf(right_leaf, 4, 3)
    px(img, 18, 8, foliage[4])
    px(img, 19, 8, foliage[3])

    # Front-right small leaf tip lapping cuff rim (x=15..17, y=11..13)
    px(img, 15, 11, foliage[4])
    px(img, 16, 11, foliage[3])
    px(img, 16, 12, foliage[4])
    px(img, 15, 12, foliage[0])
    px(img, 17, 12, foliage[0])
    px(img, 16, 13, foliage[0])

    # 5. Three Broad Yellow Blooms (hand-crafted 9x7 5-petal 3/4 top-down flower heads)
    def draw_broad_yellow_bloom(cx: int, cy: int) -> None:
        # Scalloped 5-petal broad bloom mask (offsets dx in -4..4, dy in -3..3)
        row_spans = {
            -3: [-2, -1, 1, 2],
            -2: [-3, -2, -1, 0, 1, 2, 3],
            -1: [-4, -3, -2, -1, 0, 1, 2, 3, 4],
            0: [-4, -3, -2, -1, 0, 1, 2, 3, 4],
            1: [-3, -2, -1, 0, 1, 2, 3],
            2: [-3, -2, -1, 0, 1, 2, 3],
            3: [-2, -1, 1, 2],
        }
        mask = {(cx + dx, cy + dy) for dy, dxs in row_spans.items() for dx in dxs}

        for (bx, by) in sorted(mask):
            dx = bx - cx
            dy = by - cy
            is_outline = (
                (bx - 1, by) not in mask
                or (bx + 1, by) not in mask
                or (bx, by - 1) not in mask
                or (bx, by + 1) not in mask
            )
            if is_outline:
                px(img, bx, by, yellow[0])
                continue

            # Center cup (2x2 textured warm orange/gold stamen disk)
            if dx in (0, 1) and dy in (-1, 0):
                if dx == 0 and dy == -1:
                    px(img, bx, by, orange[4])
                elif dx == 1 and dy == 0:
                    px(img, bx, by, orange[1])
                else:
                    px(img, bx, by, orange[3])
                continue

            # Broad petals shaded with top-left sunlight + subtle petal divisions
            if (dx == 0 and dy == -2) or (dx == 0 and dy == 2) or (dx == -2 and dy == 0):
                col = yellow[2]
            elif dx + dy <= -2:
                col = yellow[5]
            elif dx + dy <= 0:
                col = yellow[4]
            elif dx + dy <= 2:
                col = yellow[3]
            else:
                col = yellow[2]
            px(img, bx, by, col)

        # Extra bright top-left petal highlights so each bloom pops at 1x
        px(img, cx - 2, cy - 2, yellow[5])
        px(img, cx - 3, cy - 1, yellow[5])
        px(img, cx - 2, cy - 1, yellow[5])
        px(img, cx + 1, cy - 2, yellow[4])

    # Back-left bloom, back-right bloom, then overlapping front-center bloom
    draw_broad_yellow_bloom(6, 5)
    draw_broad_yellow_bloom(16, 4)
    draw_broad_yellow_bloom(11, 9)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-salvaged-trophy-cup (32x32)
# A dented silver trophy leans in the sand on one curled handle, with its wide
# mouth tilted forward and white barnacles crusting the foot.
# ---------------------------------------------------------------------------
def draw_salvaged_trophy_cup() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    cream = PAL["cream"]
    earth = PAL["earth"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the beach sand drift (y=28..30)
    hline(img, 5, 26, 29, pavement[0])
    hline(img, 8, 23, 29, ink[0])
    hline(img, 9, 22, 30, pavement[0])

    # 2. Beach Sand Drift (x=2..29, y=19..28) in 3/4 top-down perspective
    sand_pixels = set()
    for y in range(19, 29):
        for x in range(2, 30):
            d1 = ((x - 10.0) / 8.2) ** 2 + ((y - 24.3) / 4.2) ** 2
            d2 = ((x - 20.5) / 8.8) ** 2 + ((y - 24.3) / 4.4) ** 2
            if d1 <= 1.0 or d2 <= 1.0:
                sand_pixels.add((x, y))

    for (x, y) in sorted(sand_pixels):
        is_border = (
            (x - 1, y) not in sand_pixels
            or (x + 1, y) not in sand_pixels
            or (x, y - 1) not in sand_pixels
            or (x, y + 1) not in sand_pixels
        )
        if is_border:
            # Outline sand with darkest shade of its own ramp on bottom/right, warm dark on top-left
            px(img, x, y, cream[0] if (y >= 25 or x >= 24) else cream[1])
            continue

        # Cast shadow pocket directly beneath the leaning trophy bowl, handle, and foot
        in_cast_shadow = (7 <= x <= 23) and (21 <= y <= 24) and (y - 0.2 * x <= 21.5)
        if in_cast_shadow:
            px(img, x, y, cream[1] if y >= 23 else cream[2])
        elif y <= 22 and x <= 15:
            px(img, x, y, cream[5])
        elif y <= 24 and x <= 21:
            px(img, x, y, cream[4])
        elif y <= 26:
            px(img, x, y, cream[3])
        else:
            px(img, x, y, cream[2])

    # Granular sand highlights & texture speckles
    for (sx, sy, scol) in [
        (5, 23, cream[6]), (6, 22, cream[6]), (12, 26, cream[5]),
        (16, 26, cream[2]), (24, 23, cream[4]), (26, 25, cream[2]),
        (9, 27, earth[2]), (19, 27, earth[1]),
    ]:
        px(img, sx, sy, scol)

    # 3. Upper-Right Curled Handle (x=17..24, y=3..12, curving into open air)
    upper_handle_core = [
        (17, 5), (18, 4), (19, 4), (20, 4), (21, 4),
        (22, 5), (23, 6), (23, 7), (23, 8), (22, 9),
        (21, 10), (20, 10), (19, 10), (18, 11),
        (20, 7), (21, 7), (20, 8),  # Inward curled scroll tip
    ]
    for (hx, hy) in upper_handle_core:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            px(img, hx + ox, hy + oy, steel[0])
    for (hx, hy) in upper_handle_core:
        if hy <= 5 or hx <= 20:
            px(img, hx, hy, steel[6] if hy <= 5 else steel[5])
        else:
            px(img, hx, hy, steel[4])

    # 4. Leaning Silver Pedestal Foot (center ~(21.5, 20.5)) & Turned Stem
    ang = math.radians(-40.0)
    ca, sa = math.cos(ang), math.sin(ang)

    # Turned silver stem connecting bowl base (15.5, 14.5) to foot (20.5, 19.5)
    stem_pixels = set()
    for y in range(13, 22):
        for x in range(13, 23):
            # Transform along trophy axis (-40 deg major, +50 deg axis)
            dx = x - 18.0
            dy = y - 17.0
            along = -dx * 0.64 + -dy * 0.77  # along cup axis
            across = dx * 0.77 - dy * 0.64   # across stem width
            if -3.2 <= along <= 2.8 and abs(across) <= 2.2:
                stem_pixels.add((x, y))

    # Flared bell foot ellipse centered at (21.5, 20.5), perpendicular to cup axis
    foot_pixels = set()
    for y in range(15, 26):
        for x in range(16, 28):
            dx = x - 21.5
            dy = y - 20.5
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / 5.2) ** 2 + (v / 2.8) ** 2 <= 1.0:
                foot_pixels.add((x, y))

    base_metal = stem_pixels | foot_pixels
    for (x, y) in sorted(base_metal):
        is_border = (
            (x - 1, y) not in base_metal
            or (x + 1, y) not in base_metal
            or (x, y - 1) not in base_metal
            or (x, y + 1) not in base_metal
        )
        if is_border:
            px(img, x, y, steel[0])
            continue
        dx = x - 20.0
        dy = y - 19.0
        across = dx * 0.77 - dy * 0.64
        if across <= -1.2:
            px(img, x, y, steel[5])
        elif across <= 0.5:
            px(img, x, y, steel[4])
        elif across <= 2.0:
            px(img, x, y, steel[3])
        else:
            px(img, x, y, steel[2])

    # 5. Silver Bowl Body & Wide Forward-Tilted Mouth (axis from (16, 15) up-left to mouth (11, 8))
    bowl_pixels = set()
    for y in range(3, 20):
        for x in range(4, 20):
            # Interpolate circular cross-sections from mouth (11.0, 8.0) to bowl base (16.0, 14.5)
            for step in range(14):
                t = step / 13.0
                cx = 11.0 + t * 5.0
                cy = 8.0 + t * 6.5
                # Tapered goblet curve: wide at mouth (rx=6.8), rounded belly, narrowing to 3.0 at stem
                rx = 6.8 * (1.0 - 0.56 * (t ** 1.35))
                ry = 4.1 * (1.0 - 0.56 * (t ** 1.35))
                dx = x - cx
                dy = y - cy
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    bowl_pixels.add((x, y))
                    break

    for (x, y) in sorted(bowl_pixels):
        is_border = (
            (x - 1, y) not in bowl_pixels
            or (x + 1, y) not in bowl_pixels
            or (x, y - 1) not in bowl_pixels
            or (x, y + 1) not in bowl_pixels
        )
        if is_border:
            px(img, x, y, steel[0])
            continue

        # Cylindrical silver shading perpendicular to leaning trophy axis
        dx = x - 13.5
        dy = y - 11.5
        across = dx * 0.77 - dy * 0.64
        if across < -2.8:
            col = steel[4]
        elif across < -0.8:
            col = coolwhite[5] if across < -1.8 else steel[6]
        elif across < 1.2:
            col = steel[4]
        elif across < 3.0:
            col = steel[3]
        else:
            col = steel[2] if across < 4.3 else steel[1]
        px(img, x, y, col)

    # Wide Forward-Tilted Mouth Opening (centered at (11.0, 8.0), rx=6.6, ry=3.9, tilted -40 deg)
    mouth_outer = set()
    mouth_inner = set()
    for y in range(2, 15):
        for x in range(4, 19):
            dx = x - 11.0
            dy = y - 8.0
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            # Slight inward dent warp on the lower-front lip (u around +0.5..+2.5, v > 1.5)
            dent_warp = 0.32 if (-0.5 <= u <= 2.8 and v > 1.0) else 0.0
            d_out = (u / 6.7) ** 2 + ((v + dent_warp * 2.2) / 4.1) ** 2
            d_in = (u / 5.3) ** 2 + ((v + dent_warp * 2.5) / 2.8) ** 2
            if d_out <= 1.0:
                mouth_outer.add((x, y))
            if d_in <= 1.0:
                mouth_inner.add((x, y))

    # Draw outer outline and gleaming silver rim of the wide forward-tilted mouth
    for (x, y) in sorted(mouth_outer):
        on_outer_edge = (
            (x - 1, y) not in mouth_outer
            or (x + 1, y) not in mouth_outer
            or (x, y - 1) not in mouth_outer
            or (x, y + 1) not in mouth_outer
        )
        if (x, y) in mouth_inner:
            # Deep concave interior of the silver cup: shaded on top-left inner wall, reflected gleam on right
            dx = x - 11.0
            dy = y - 8.0
            u = dx * ca + dy * sa
            if u < -1.5:
                px(img, x, y, steel[1])
            elif u < 1.0:
                px(img, x, y, steel[2])
            elif u < 3.2:
                px(img, x, y, steel[3])
            else:
                px(img, x, y, steel[4])
        elif on_outer_edge and (x, y) not in bowl_pixels:
            px(img, x, y, steel[0])
        else:
            # Bright 3/4 silver mouth lip
            if x + y <= 18:
                px(img, x, y, coolwhite[5])
            elif x + y <= 22:
                px(img, x, y, steel[6])
            else:
                px(img, x, y, steel[4])

    # Crisp outer steel[0] rim along the back/top arc of the tilted mouth
    for (x, y) in list(mouth_outer):
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + ox, y + oy
            if 0 <= nx < 32 and 0 <= ny < 32 and img.getpixel((nx, ny))[3] == 0:
                px(img, x, y, steel[0])

    # Prominent Concave Dent in the Front Silver Bowl Belly (x=11..16, y=11..16)
    # Inverted concave lighting: dark upper-left cliff, bright lower-right catch-light + dark outer crease
    for (dx_p, dy_p, dcol) in [
        (11, 12, steel[1]), (12, 12, steel[1]), (13, 11, steel[1]),
        (11, 13, steel[1]), (12, 13, steel[2]), (13, 12, steel[2]), (14, 12, steel[2]),
        (12, 14, steel[3]), (13, 13, steel[3]), (14, 13, steel[5]),
        (13, 14, steel[6]), (14, 14, coolwhite[5]), (15, 13, steel[5]),
        (12, 15, steel[5]), (13, 15, coolwhite[5]), (14, 15, steel[1]), (15, 14, steel[1]),
        (13, 16, steel[1]),
    ]:
        px(img, dx_p, dy_p, dcol)

    # 6. Lower-Left Supporting Curled Handle Resting Squarely in the Sand (x=3..10, y=12..24)
    lower_handle_core = [
        (5, 12), (4, 13), (4, 14), (3, 15), (3, 16), (3, 17),
        (3, 18), (3, 19), (4, 20), (4, 21), (5, 22), (6, 22),
        (7, 22), (8, 21), (8, 20), (7, 19), (6, 20),  # Curled loop resting in sand
        (9, 17), (8, 17),  # Lower strut joining bowl base
    ]
    for (hx, hy) in lower_handle_core:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            # Keep sand overlap clean at bottom while giving full steel[0] outline
            if hy + oy <= 23:
                px(img, hx + ox, hy + oy, steel[0])
    for (hx, hy) in lower_handle_core:
        if hx <= 4 and hy <= 19:
            px(img, hx, hy, coolwhite[5] if hy <= 16 else steel[6])
        elif hy >= 21:
            px(img, hx, hy, steel[4])
        else:
            px(img, hx, hy, steel[5])

    # Displaced beach sand lip pushed up around the resting curled handle (y=23..24, x=3..9)
    hline(img, 3, 8, 23, cream[1])
    hline(img, 3, 7, 24, cream[6])
    px(img, 8, 24, cream[5])
    px(img, 9, 23, cream[5])

    # 7. White Barnacles Crusting the Trophy Foot (x=19..28, y=15..24)
    def draw_barnacle_3x3(bx: int, by: int) -> None:
        # 3x3 crusty conical white barnacle with dark central orifice
        for oy in range(3):
            for ox in range(3):
                if ox == 0 and oy == 0:
                    col = white[6]
                elif (ox == 1 and oy == 0) or (ox == 0 and oy == 1):
                    col = white[5]
                elif ox == 1 and oy == 1:
                    col = white[0]  # Volcano aperture pore
                elif ox == 2 and oy == 2:
                    col = white[1]
                else:
                    col = white[3]
                px(img, bx + ox, by + oy, col)
        # Crusty white[0] base rim accents where it protrudes over silver or sand
        px(img, bx + 1, by - 1, white[0])
        px(img, bx + 3, by + 1, white[0])
        px(img, bx + 1, by + 3, white[0])

    def draw_barnacle_2x2(bx: int, by: int) -> None:
        px(img, bx, by, white[6])
        px(img, bx + 1, by, white[4])
        px(img, bx, by + 1, white[4])
        px(img, bx + 1, by + 1, white[1])
        px(img, bx + 2, by + 1, white[0])

    # Cluster of 5 white barnacles crusting across the exposed silver foot
    draw_barnacle_3x3(24, 17)  # Breaking upper-right foot silhouette
    draw_barnacle_3x3(21, 18)  # Center-top of foot dome
    draw_barnacle_3x3(23, 21)  # Lower-right foot rim
    draw_barnacle_2x2(20, 16)  # Upper collar bud
    draw_barnacle_2x2(19, 21)  # Lower-left foot edge near sand

    # Tiny sand grains lapping the buried bottom edge of the barnacled foot
    hline(img, 19, 22, 24, cream[4])
    px(img, 23, 24, cream[3])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-cutwater-bookcase", (32, 48), draw_cutwater_bookcase()),
        ("fa-captains-boot-planter", (32, 32), draw_captains_boot_planter()),
        ("fa-salvaged-trophy-cup", (32, 32), draw_salvaged_trophy_cup()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()