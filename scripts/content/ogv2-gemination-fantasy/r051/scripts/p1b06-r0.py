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


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_boot_shaped_log_basket() -> Image.Image:
    """32x32 boot-shaped wicker log basket filled with pale split wood."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    ink = PAL["ink"]

    # Soft opaque contact shadow on floor
    hspan(img, 28, 3, 29, ink[1])
    hspan(img, 29, 3, 29, ink[1])
    hspan(img, 29, 4, 28, ink[0])
    hspan(img, 30, 6, 26, ink[1])

    # Back rim and dark wicker interior of open upright shaft
    hspan(img, 8, 6, 15, cha[0])
    hspan(img, 9, 4, 16, cha[0])
    hspan(img, 9, 5, 15, cha[2])
    hspan(img, 10, 4, 16, cha[1])
    hspan(img, 11, 4, 16, cha[1])

    # Pale split firewood logs sticking up from open upright shaft
    # Log 1: Back-left tall split log (x=5..9, y=2..11)
    hspan(img, 2, 6, 8, cream[0])
    hspan(img, 3, 5, 9, cream[0])
    put(img, 6, 3, cream[6])
    put(img, 7, 3, cream[6])
    put(img, 8, 3, cream[5])
    hspan(img, 4, 5, 9, cream[0])
    put(img, 6, 4, cream[5])
    put(img, 7, 4, cream[6])
    put(img, 8, 4, cream[4])
    for y in range(5, 12):
        put(img, 5, y, wood[0])
        put(img, 6, y, wood[3] if y % 2 == 0 else wood[2])
        put(img, 7, y, cream[5])
        put(img, 8, y, cream[4] if y != 7 else cream[3])
        put(img, 9, y, cream[0])

    # Log 2: Back-right tallest split wedge log (x=10..15, y=1..11)
    hspan(img, 1, 11, 14, cream[0])
    hspan(img, 2, 10, 15, cream[0])
    put(img, 11, 2, cream[6])
    put(img, 12, 2, cream[6])
    put(img, 13, 2, cream[5])
    put(img, 14, 2, cream[4])
    hspan(img, 3, 10, 15, cream[0])
    put(img, 11, 3, cream[5])
    put(img, 12, 3, cream[6])
    put(img, 13, 3, cream[4])
    put(img, 14, 3, wood[2])
    for y in range(4, 12):
        put(img, 10, y, cream[0])
        put(img, 11, y, cream[5])
        put(img, 12, y, cream[4] if y % 3 != 0 else cream[3])
        put(img, 13, y, cream[3])
        put(img, 14, y, wood[2] if y % 2 == 0 else wood[1])
        put(img, 15, y, wood[0])

    # Log 3: Front-left split log (x=6..10, y=5..12)
    hspan(img, 5, 7, 9, cream[0])
    hspan(img, 6, 6, 10, cream[0])
    put(img, 7, 6, cream[6])
    put(img, 8, 6, cream[6])
    put(img, 9, 6, cream[5])
    for y in range(7, 12):
        put(img, 6, y, wood[0])
        put(img, 7, y, cream[5])
        put(img, 8, y, cream[4])
        put(img, 9, y, cream[3] if y > 9 else cream[4])
        put(img, 10, y, cream[0])

    # Log 4: Front-right split log (x=11..16, y=4..12)
    hspan(img, 4, 12, 15, cream[0])
    hspan(img, 5, 11, 16, cream[0])
    put(img, 12, 5, cream[6])
    put(img, 13, 5, cream[5])
    put(img, 14, 5, cream[5])
    put(img, 15, 5, wood[2])
    for y in range(6, 12):
        put(img, 11, y, cream[0])
        put(img, 12, y, cream[5] if y < 9 else cream[4])
        put(img, 13, y, cream[4])
        put(img, 14, y, cream[3] if y != 8 else cream[2])
        put(img, 15, y, wood[2] if y % 2 == 1 else wood[1])
        put(img, 16, y, wood[0])

    # Boot wicker silhouette spans (y -> (x_left, x_right))
    boot_spans = {
        12: (4, 17),
        13: (5, 16),
        14: (5, 16),
        15: (5, 16),
        16: (5, 17),
        17: (5, 20),
        18: (5, 23),
        19: (5, 26),
        20: (5, 28),
        21: (4, 29),
        22: (4, 29),
        23: (4, 29),
        24: (4, 29),
        25: (4, 29),
        26: (4, 28),
        27: (4, 28),
        28: (5, 27),
    }

    # 3/4 top plane spans for the boot's instep and long rounded toe
    toe_top_spans = {
        17: (15, 19),
        18: (15, 22),
        19: (15, 25),
        20: (16, 27),
        21: (17, 28),
        22: (19, 27),
        23: (22, 26),
    }

    # Fill boot body with staggered basketweave shading
    for y, (x0, x1) in boot_spans.items():
        for x in range(x0, x1 + 1):
            # Outer boundary check
            prev_span = boot_spans.get(y - 1)
            next_span = boot_spans.get(y + 1)
            is_top_edge = (prev_span is None or x < prev_span[0] or x > prev_span[1]) and y >= 16
            is_bot_edge = next_span is None or x < next_span[0] or x > next_span[1]
            if x == x0 or x == x1 or is_top_edge or is_bot_edge:
                put(img, x, y, cha[0])
                continue

            # Rolled braided sole at y=27
            if y == 27:
                if x < 11:
                    col = cha[5] if x % 2 == 0 else cha[3]
                elif x < 21:
                    col = cha[4] if x % 2 == 0 else cha[2]
                else:
                    col = cha[3] if x % 2 == 0 else cha[1]
                put(img, x, y, col)
                continue

            # Top plane of long rounded toe (3/4 top-down surface)
            t_span = toe_top_spans.get(y)
            if t_span is not None and t_span[0] <= x <= t_span[1]:
                # Curved transverse wicker ribs across top of toe
                rib = (x + y) % 3
                if x <= t_span[0] + 3 and y <= 20:
                    col = cha[7] if rib == 0 else (cha[6] if rib == 1 else cha[5])
                elif x <= 24 and y <= 21:
                    col = cha[6] if rib == 0 else (cha[5] if rib == 1 else cha[4])
                else:
                    col = cha[5] if rib == 0 else (cha[4] if rib == 1 else cha[3])
                # Bright highlight rim along lower edge of top plane before vertical toe wall
                if x == t_span[0] and y >= 20:
                    col = cha[6]
                put(img, x, y, col)
                continue

            # Vertical side/front wicker wall of shaft, heel, and lower toe
            weave_phase = (x + (y % 2) * 2) % 3
            # Directional top-left lighting bias
            if x <= 8 and y <= 22:
                hi, mid, lo = cha[6], cha[5], cha[3]
            elif x <= 14 and y <= 24:
                hi, mid, lo = cha[5], cha[4], cha[2]
            elif x <= 22 and y <= 25:
                hi, mid, lo = cha[4], cha[3], cha[2]
            else:
                hi, mid, lo = cha[3], cha[2], cha[1]

            col = hi if weave_phase == 0 else (mid if weave_phase == 1 else lo)
            put(img, x, y, col)

    # Subtle ankle bend crease between upright shaft and instep
    put(img, 14, 17, cha[2])
    put(img, 13, 18, cha[2])
    put(img, 12, 19, cha[2])
    put(img, 11, 20, cha[3])

    # Thick braided front collar of upright shaft (curves forward in 3/4 view)
    # Left & right collar shoulders (y=10..12)
    for x in (3, 17):
        put(img, x, 10, cha[0])
        put(img, x, 11, cha[0])
    put(img, 4, 9, cha[0])
    put(img, 16, 9, cha[0])
    put(img, 4, 10, cha[6])
    put(img, 5, 10, cha[7])
    put(img, 4, 11, cha[5])
    put(img, 5, 11, cha[4])
    put(img, 4, 12, cha[0])

    put(img, 15, 10, cha[5])
    put(img, 16, 10, cha[4])
    put(img, 15, 11, cha[4])
    put(img, 16, 11, cha[3])
    put(img, 16, 12, cha[0])

    # Front curved braided collar lip (x=5..15, y=11..13)
    hspan(img, 10, 6, 14, cha[0])
    for x in range(5, 16):
        braid_hi = (x % 2 == 0)
        if x <= 9:
            c_top = cha[7] if braid_hi else cha[6]
            c_bot = cha[5] if braid_hi else cha[4]
        elif x <= 13:
            c_top = cha[6] if braid_hi else cha[5]
            c_bot = cha[4] if braid_hi else cha[3]
        else:
            c_top = cha[5] if braid_hi else cha[4]
            c_bot = cha[3] if braid_hi else cha[2]
        put(img, x, 11, c_top)
        put(img, x, 12, c_bot)
        put(img, x, 13, cha[2] if 6 <= x <= 14 else cha[0])

    return img


def draw_bed_with_sled_drawer() -> Image.Image:
    """48x32 pine bed with rust-red blanket and linen drawer on two curled sled runners."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    brick = PAL["brick"]
    white = PAL["white"]
    wood = PAL["wood"]
    ink = PAL["ink"]

    # Contact shadows under bed frame and pulled-out sled runners
    hspan(img, 22, 2, 46, ink[1])
    hspan(img, 23, 2, 46, ink[0])
    hspan(img, 24, 3, 45, ink[1])
    hspan(img, 28, 8, 39, ink[1])
    hspan(img, 29, 8, 39, ink[0])
    hspan(img, 30, 10, 16, ink[1])
    hspan(img, 30, 31, 37, ink[1])
    hspan(img, 29, 16, 31, ink[1])

    # Back-left headboard post (x=3..6, y=1..15)
    fill_rect(img, 3, 1, 6, 15, cedar[0])
    hspan(img, 2, 4, 5, cedar[6])
    hspan(img, 3, 4, 5, cedar[5])
    for y in range(4, 15):
        put(img, 4, y, cedar[5])
        put(img, 5, y, cedar[4])

    # Headboard horizontal pine planks visible in 3/4 view (x=5..8, y=2..17)
    fill_rect(img, 5, 2, 8, 17, cedar[0])
    for y in range(3, 17):
        plank_seam = y in (6, 10, 14)
        put(img, 5, y, cedar[5] if not plank_seam else cedar[3])
        put(img, 6, y, cedar[5] if not plank_seam else cedar[2])
        put(img, 7, y, cedar[4] if not plank_seam else cedar[2])

    # Back-right footboard post (x=42..45, y=3..15)
    fill_rect(img, 42, 3, 45, 15, cedar[0])
    hspan(img, 4, 43, 44, cedar[6])
    for y in range(5, 15):
        put(img, 43, y, cedar[4])
        put(img, 44, y, cedar[3])

    # Mattress back outline
    hspan(img, 4, 7, 16, white[0])
    hspan(img, 4, 17, 41, brick[0])

    # Plump white pillow against pine headboard (x=7..14, y=5..14)
    fill_rect(img, 7, 5, 14, 14, white[0])
    for y in range(6, 14):
        for x in range(8, 14):
            if y <= 8 and x <= 11:
                c = white[6]
            elif y <= 11 and x <= 12:
                c = white[5]
            elif y == 12:
                c = white[4]
            else:
                c = white[3]
            put(img, x, y, c)
    # Soft pillow corner rounding
    put(img, 7, 5, cedar[4])
    put(img, 14, 5, white[0])
    put(img, 8, 7, white[6])
    put(img, 10, 10, white[4])

    # Turned-down pale linen top sheet strip (x=14..17, y=5..18)
    for y in range(5, 19):
        put(img, 14, y, white[0] if y in (5, 18) else white[5])
        put(img, 15, y, white[6] if y < 14 else (white[4] if y < 18 else white[0]))
        put(img, 16, y, white[5] if y < 14 else (white[3] if y < 18 else white[0]))
        put(img, 17, y, brick[0])
    put(img, 15, 14, white[6])
    put(img, 16, 14, white[5])

    # Rust-red blanket top plane (y=5..14) and front overhang drape (y=14..18)
    for y in range(5, 19):
        for x in range(18, 41):
            if y == 18:
                put(img, x, y, brick[0])
                continue
            if y < 14:
                # 3/4 clearly visible top plane (10px tall)
                if y <= 7 and x <= 28:
                    c = brick[5] if (x + y) % 5 != 0 else brick[6]
                elif x <= 34 and y <= 11:
                    c = brick[4] if (x - y) % 7 != 0 else brick[5]
                else:
                    c = brick[3] if (x + y) % 4 != 0 else brick[4]
                # Subtle blanket drape creases on top plane
                if (x == 24 and 8 <= y <= 13) or (x == 32 and 9 <= y <= 13):
                    c = brick[3]
                if (x == 25 and 9 <= y <= 13) or (x == 33 and 10 <= y <= 13):
                    c = brick[5]
            elif y == 14:
                # Top-to-front fold highlight ridge
                c = brick[6] if x < 27 else (brick[5] if x < 36 else brick[4])
            else:
                # Front vertical overhanging face of blanket (y=15..17)
                if y == 16:
                    # Woven lodge border stripe near hem
                    c = brick[5] if x < 31 else brick[4]
                elif x < 26:
                    c = brick[3]
                elif x < 35:
                    c = brick[2]
                else:
                    c = brick[1]
                # Vertical drape folds continuing down overhang
                if x in (24, 32):
                    c = brick[1]
                elif x in (25, 33) and y != 16:
                    c = brick[4] if x == 25 else brick[3]
            put(img, x, y, c)

    # Pine front side rail / apron under blanket (x=5..41, y=19..22)
    for x in range(5, 42):
        put(img, x, 19, cedar[4] if x < 24 else cedar[3])
        put(img, x, 20, cedar[5] if x < 20 else (cedar[4] if x < 34 else cedar[3]))
        put(img, x, 21, cedar[3] if x < 26 else cedar[2])
        put(img, x, 22, cedar[0])

    # Dark recessed drawer cavity in front pine apron (x=11..36, y=19..22)
    fill_rect(img, 11, 19, 36, 22, cedar[0])
    hspan(img, 20, 12, 35, cedar[1])
    hspan(img, 21, 12, 35, cedar[0])

    # Front-left headboard corner post (x=2..5, y=4..23)
    fill_rect(img, 2, 4, 5, 23, cedar[0])
    hspan(img, 5, 3, 4, cedar[6])
    hspan(img, 6, 3, 4, cedar[5])
    for y in range(7, 23):
        put(img, 3, y, cedar[5] if y < 18 else cedar[4])
        put(img, 4, y, cedar[4] if y < 18 else cedar[3])
    put(img, 3, 12, cedar[6])

    # Pine footboard planks & front-right corner post (x=41..46, y=5..23)
    fill_rect(img, 41, 5, 45, 20, cedar[0])
    for y in range(6, 20):
        seam = y in (10, 15)
        put(img, 42, y, cedar[4] if not seam else cedar[2])
        put(img, 43, y, cedar[3] if not seam else cedar[1])
    fill_rect(img, 42, 6, 46, 23, cedar[0])
    hspan(img, 7, 43, 45, cedar[6])
    hspan(img, 8, 43, 45, cedar[5])
    for y in range(9, 23):
        put(img, 43, y, cedar[4])
        put(img, 44, y, cedar[3])
        put(img, 45, y, cedar[2])

    # Shallow linen drawer pulled forward (x=12..35, y=17..25)
    # Pine drawer box rim & open top filled with two stacks of folded pale linens
    fill_rect(img, 12, 18, 35, 25, cedar[0])
    # Left & right pine side walls advancing forward in 3/4 view
    for y in range(18, 22):
        put(img, 13, y, cedar[5])
        put(img, 34, y, cedar[4])

    # Folded white linens visible inside open drawer top plane (x=14..33, y=18..21)
    hspan(img, 17, 13, 34, white[0])
    for y in range(18, 22):
        for x in range(14, 34):
            if x in (23, 24):
                # Center divider crease between two folded linen stacks
                c = white[1] if x == 23 else white[2]
            elif y == 18:
                c = white[6] if x < 23 else white[5]
            elif y == 19:
                c = white[5] if x < 23 else white[4]
            elif y == 20:
                # Layered fold crease in folded linens
                c = white[3] if (15 <= x <= 22 or 25 <= x <= 32) else white[4]
            else:
                c = white[5] if x < 23 else white[4]
            put(img, x, y, c)

    # Shallow pine drawer front face (x=12..35, y=22..25)
    for x in range(13, 35):
        put(img, x, 22, cedar[6] if x < 24 else cedar[5])
        put(img, x, 23, cedar[5] if x < 22 else (cedar[4] if x < 30 else cedar[3]))
        put(img, x, 24, cedar[4] if x < 24 else cedar[3])
        put(img, x, 25, cedar[0])

    # Wooden drawer pull handle centered on front face (x=22..25, y=23..24)
    hspan(img, 23, 22, 25, wood[5])
    put(img, 21, 23, wood[0])
    put(img, 26, 23, wood[0])
    hspan(img, 24, 22, 25, wood[0])

    # Two curled hardwood sled runners underneath pulled-forward drawer
    # Left curled sled runner (x=8..15, y=23..29) - open spiral curl projecting front-left
    # Top arch of curl
    hspan(img, 23, 9, 11, wood[0])
    put(img, 8, 24, wood[0])
    put(img, 9, 24, wood[6])
    put(img, 10, 24, wood[6])
    put(img, 11, 24, wood[5])
    put(img, 12, 24, wood[0])
    # Rising front curve + inward curled tip + open gap underneath curl
    put(img, 8, 25, wood[0])
    put(img, 9, 25, wood[6])
    put(img, 10, 25, wood[0])
    put(img, 11, 25, wood[0])
    put(img, 8, 26, wood[0])
    put(img, 9, 26, wood[5])
    put(img, 10, 26, wood[0])
    # Vertical support strut under left drawer corner
    put(img, 13, 26, wood[0])
    put(img, 14, 26, wood[4])
    put(img, 15, 26, wood[0])
    # Sweeping lower bend into horizontal sled runner blade
    put(img, 8, 27, wood[0])
    put(img, 9, 27, wood[5])
    hspan(img, 27, 10, 13, wood[0])
    put(img, 14, 27, wood[3])
    put(img, 15, 27, wood[0])
    put(img, 9, 28, wood[0])
    put(img, 10, 28, wood[5])
    put(img, 11, 28, wood[5])
    put(img, 12, 28, wood[4])
    put(img, 13, 28, wood[4])
    put(img, 14, 28, wood[3])
    put(img, 15, 28, wood[0])
    hspan(img, 29, 10, 14, wood[0])

    # Right curled sled runner (x=32..39, y=23..29) - matching open spiral curl
    hspan(img, 23, 36, 38, wood[0])
    put(img, 35, 24, wood[0])
    put(img, 36, 24, wood[5])
    put(img, 37, 24, wood[6])
    put(img, 38, 24, wood[5])
    put(img, 39, 24, wood[0])
    put(img, 36, 25, wood[0])
    put(img, 37, 25, wood[0])
    put(img, 38, 25, wood[5])
    put(img, 39, 25, wood[0])
    put(img, 37, 26, wood[0])
    put(img, 38, 26, wood[4])
    put(img, 39, 26, wood[0])
    # Vertical support strut under right drawer corner
    put(img, 32, 26, wood[0])
    put(img, 33, 26, wood[3])
    put(img, 34, 26, wood[0])
    # Sweeping lower bend into horizontal sled runner blade
    put(img, 32, 27, wood[0])
    put(img, 33, 27, wood[2])
    hspan(img, 27, 34, 37, wood[0])
    put(img, 38, 27, wood[4])
    put(img, 39, 27, wood[0])
    put(img, 32, 28, wood[0])
    put(img, 33, 28, wood[3])
    put(img, 34, 28, wood[3])
    put(img, 35, 28, wood[4])
    put(img, 36, 28, wood[4])
    put(img, 37, 28, wood[5])
    put(img, 38, 28, wood[0])
    hspan(img, 29, 33, 37, wood[0])

    return img


def draw_falcon_bath() -> Image.Image:
    """32x16 low oval stone bath with broad blue water and thick bark perch across back third."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    stone = PAL["stone"]
    blue = PAL["blue"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under oval stone basin
    hspan(img, 13, 2, 29, ink[1])
    hspan(img, 14, 3, 28, ink[0])
    hspan(img, 15, 5, 26, ink[1])
    hspan(img, 15, 8, 23, ink[0])

    # Low oval stone bath outer scanlines (y=3..14, x=1..30)
    outer_spans = {
        3: (8, 23),
        4: (5, 26),
        5: (3, 28),
        6: (2, 29),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
        11: (2, 29),
        12: (3, 28),
        13: (5, 26),
        14: (9, 22),
    }

    # Rim-to-front-wall divide y(x) separating stone top lip from low chiseled front face
    for y, (x0, x1) in outer_spans.items():
        for x in range(x0, x1 + 1):
            prev_s = outer_spans.get(y - 1)
            next_s = outer_spans.get(y + 1)
            is_top = prev_s is None or x < prev_s[0] or x > prev_s[1]
            is_bot = next_s is None or x < next_s[0] or x > next_s[1]
            if x == x0 or x == x1 or is_top or is_bot:
                put(img, x, y, stone[0])
                continue

            # Front rim top edge curve
            dx = abs(x - 15.5)
            rim_front_y = 11 if dx < 8.5 else (10 if dx < 12.0 else 9)

            if y <= rim_front_y:
                # Top chiseled stone lip lit from top-left
                if x < 10 and y <= 8:
                    c = stone[6]
                elif x < 18 and y <= 10:
                    c = stone[5]
                elif x < 24:
                    c = stone[4]
                else:
                    c = stone[3]
                # Chiseled stone block joints on rim
                if x in (7, 15, 23) and y >= 9:
                    c = stone[3] if x < 16 else stone[2]
            else:
                # Low vertical front stone wall showing depth & block masonry
                if x < 10:
                    c = stone[4] if y == rim_front_y + 1 else stone[3]
                elif x < 21:
                    c = stone[3] if y == rim_front_y + 1 else stone[2]
                else:
                    c = stone[2] if y == rim_front_y + 1 else stone[1]
                if x in (8, 16, 23):
                    c = stone[1]
            put(img, x, y, c)

    # Broad recessed blue water surface (y=5..10, x=4..27) + inner stone basin edge
    hspan(img, 4, 8, 23, stone[2])
    water_spans = {
        5: (6, 25),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (6, 25),
        10: (10, 21),
    }

    for y, (wx0, wx1) in water_spans.items():
        # Inner stone bezel pixels at left/right water ends
        put(img, wx0 - 1, y, stone[2] if wx0 < 8 else stone[3])
        put(img, wx1 + 1, y, stone[1] if y < 8 else stone[2])
        for x in range(wx0, wx1 + 1):
            if y == 5:
                # Cast shadow of overhanging bark perch across back edge of water
                c = blue[0] if 7 <= x <= 24 else blue[1]
            elif y == 6:
                c = blue[2] if 7 <= x <= 24 else blue[3]
            elif y == 7:
                c = blue[4] if x < 19 else blue[3]
            elif y == 8:
                c = blue[4] if 6 <= x <= 21 else blue[3]
            elif y == 9:
                c = blue[3] if x > 18 else blue[4]
            else:
                c = blue[3]
            put(img, x, y, c)

    # Crisp surface water ripples and specular sparkles on the open front two-thirds
    hspan(img, 7, 8, 12, blue[5])
    put(img, 13, 7, blue[4])
    hspan(img, 8, 16, 20, blue[5])
    hspan(img, 9, 10, 13, blue[5])
    put(img, 22, 7, blue[4])

    # Thick bark-covered perch spanning ONLY the back third of the bath (y=1..5, x=3..28)
    # Slight natural branch bow: center (x=8..23) at y=1..4, ends (x=3..7, 24..28) resting on rim at y=2..5
    for x in range(3, 29):
        y_top = 1 if 8 <= x <= 23 else 2
        y_bot = y_top + 3

        # Dark wood outline top and bottom of thick branch
        put(img, x, y_top, wood[0])
        put(img, x, y_bot, wood[0])

        # Upper lit bark ridge & lower shaded bark underside
        if x in (3, 28):
            put(img, x, y_top + 1, wood[0])
            put(img, x, y_top + 2, wood[0])
            continue

        # Left cut log end-grain at x=4..5 showing pale inner wood ringed by bark
        if x in (4, 5):
            put(img, x, y_top + 1, cedar[5] if x == 4 else cedar[4])
            put(img, x, y_top + 2, cedar[4] if x == 4 else wood[0])
            continue

        # Furrowed rough bark texture lit from top-left
        fissure = (x in (9, 13, 18, 22, 25))
        knot = (x in (15, 16))
        if x < 14:
            c_hi = wood[6] if not fissure else wood[4]
            c_lo = wood[4] if not fissure else wood[1]
        elif x < 22:
            c_hi = wood[5] if not fissure else wood[3]
            c_lo = wood[3] if not fissure else wood[1]
        else:
            c_hi = wood[4] if not fissure else wood[2]
            c_lo = wood[2] if not fissure else wood[1]

        if knot:
            c_hi = wood[6] if x == 15 else wood[3]
            c_lo = wood[2] if x == 15 else wood[5]

        put(img, x, y_top + 1, c_hi)
        put(img, x, y_top + 2, c_lo)

    # Small rough bark twig stub on back-right of perch
    put(img, 20, 0, wood[0])
    put(img, 21, 0, wood[0])
    put(img, 20, 1, wood[5])
    put(img, 21, 1, wood[3])
    put(img, 22, 1, wood[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    _ = pathlib.Path(out_dir)

    sprites = {
        "fa-lodge-boot-shaped-log-basket": (32, 32, draw_boot_shaped_log_basket),
        "fa-lodge-bed-with-sled-drawer": (48, 32, draw_bed_with_sled_drawer),
        "fa-lodge-falcon-bath": (32, 16, draw_falcon_bath),
    }

    for sprite_id, (expected_w, expected_h, builder) in sprites.items():
        img = builder()
        if img.size != (expected_w, expected_h):
            raise ValueError(
                f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}"
            )
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()