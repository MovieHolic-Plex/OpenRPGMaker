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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for ramp in PALETTE.values()
    for color in ramp
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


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
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_mushroom_punnet() -> Image.Image:
    """32x16 3/4 top-down shallow pine box filled with grey-brown oyster mushroom fans."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the pine box (shifted 1px down-right)
    hline(img, 6, 26, 15, c("wood", 0))
    set_px(img, 27, 14, c("wood", 0))

    # 2. Shallow square-proportioned pine punnet box (x=5..26, y=2..14 in 3/4 view)
    draw.rectangle([5, 2, 26, 14], fill=c("cedar", 0))
    # Dark interior hollow of the open wooden box
    draw.rectangle([7, 4, 24, 8], fill=c("wood", 0))
    hline(img, 7, 24, 4, c("cedar", 1))
    vline(img, 7, 4, 8, c("cedar", 1))

    # Top pine box rim (back, left, right, front lips)
    hline(img, 6, 14, 3, c("cedar", 5))
    hline(img, 15, 21, 3, c("cedar", 4))
    hline(img, 22, 25, 3, c("cedar", 3))

    vline(img, 6, 3, 6, c("cedar", 6))
    vline(img, 6, 7, 9, c("cedar", 5))

    vline(img, 25, 3, 6, c("cedar", 4))
    vline(img, 25, 7, 9, c("cedar", 3))

    hline(img, 6, 14, 9, c("cedar", 6))
    hline(img, 15, 20, 9, c("cedar", 5))
    hline(img, 21, 25, 9, c("cedar", 4))

    # Front face of shallow pine crate: two horizontal pine slats + corner posts + nails
    # Upper front slat (y=10..11)
    hline(img, 8, 13, 10, c("cedar", 5))
    hline(img, 14, 19, 10, c("cedar", 4))
    hline(img, 20, 23, 10, c("cedar", 3))
    hline(img, 8, 13, 11, c("cedar", 4))
    hline(img, 14, 19, 11, c("cedar", 3))
    hline(img, 20, 23, 11, c("cedar", 2))
    # Wood grain highlights on upper slat
    set_px(img, 9, 10, c("cedar", 6))
    set_px(img, 10, 10, c("cedar", 6))
    set_px(img, 18, 11, c("cedar", 2))

    # Horizontal slat gap (y=12)
    hline(img, 8, 15, 12, c("cedar", 1))
    hline(img, 16, 23, 12, c("cedar", 0))

    # Lower front slat (y=13)
    hline(img, 8, 13, 13, c("cedar", 4))
    hline(img, 14, 19, 13, c("cedar", 3))
    hline(img, 20, 23, 13, c("cedar", 2))
    set_px(img, 11, 13, c("cedar", 5))

    # Left & right vertical corner posts and nail pins
    vline(img, 6, 10, 13, c("cedar", 4))
    vline(img, 7, 10, 13, c("cedar", 2))
    set_px(img, 6, 10, c("cedar", 1))
    set_px(img, 6, 13, c("cedar", 1))

    vline(img, 24, 10, 13, c("cedar", 1))
    vline(img, 25, 10, 13, c("cedar", 2))
    set_px(img, 25, 10, c("cedar", 0))
    set_px(img, 25, 13, c("cedar", 0))

    # 3. Deep pale stem bases inside the dark crate cavity (leaving dark gaps around clusters)
    for px_x, px_y, col in [
        (11, 7, c("cream", 3)),
        (12, 7, c("white", 4)),
        (12, 8, c("cream", 4)),
        (15, 6, c("cream", 3)),
        (16, 7, c("white", 4)),
        (16, 8, c("cream", 2)),
    ]:
        set_px(img, px_x, px_y, col)

    # 4. LEFT BOUQUET OF OYSTER MUSHROOMS (4 overlapping scalloped grey-brown fans)
    # Cap L1: Back-left fan extending beyond top-left box corner (x=2..10, y=1..5)
    hline(img, 4, 8, 1, c("stone", 0))
    for px_x, px_y, col in [
        (3, 2, c("stone", 0)), (4, 2, c("stone", 6)), (5, 2, c("stone", 6)),
        (6, 2, c("stone", 5)), (7, 2, c("stone", 5)), (8, 2, c("stone", 4)), (9, 2, c("stone", 0)),
        (2, 3, c("stone", 0)), (3, 3, c("stone", 5)), (4, 3, c("stone", 4)), (5, 3, c("stone", 4)),
        (6, 3, c("stone", 3)), (7, 3, c("stone", 3)), (8, 3, c("stone", 3)), (9, 3, c("stone", 2)), (10, 3, c("stone", 0)),
        (3, 4, c("stone", 0)), (4, 4, c("stone", 3)), (5, 4, c("stone", 3)),
        (6, 4, c("stone", 2)), (7, 4, c("stone", 2)), (8, 4, c("stone", 2)),
    ]:
        set_px(img, px_x, px_y, col)

    # Cap L2: Back-inner-left fan (x=9..14, y=2..5), leaving center back rim exposed at x=15..16
    hline(img, 10, 13, 2, c("stone", 0))
    for px_x, px_y, col in [
        (9, 3, c("stone", 1)), (10, 3, c("stone", 5)), (11, 3, c("stone", 5)),
        (12, 3, c("stone", 4)), (13, 3, c("stone", 3)), (14, 3, c("stone", 0)),
        (9, 4, c("stone", 1)), (10, 4, c("stone", 4)), (11, 4, c("stone", 3)),
        (12, 4, c("stone", 3)), (13, 4, c("stone", 2)), (14, 4, c("stone", 0)),
        (10, 5, c("stone", 1)), (11, 5, c("stone", 2)), (12, 5, c("stone", 2)),
        (13, 5, c("stone", 2)), (14, 5, c("stone", 0)),
    ]:
        set_px(img, px_x, px_y, col)

    # Cap L3: Mid-left outward-flaring fan extending past left rim (x=2..8, y=4..8) with pale gills
    hline(img, 3, 7, 4, c("stone", 0))
    set_px(img, 8, 4, c("stone", 1))
    for px_x, px_y, col in [
        (2, 5, c("stone", 0)), (3, 5, c("stone", 5)), (4, 5, c("stone", 5)),
        (5, 5, c("stone", 4)), (6, 5, c("stone", 4)), (7, 5, c("stone", 3)), (8, 5, c("stone", 2)),
        (2, 6, c("stone", 0)), (3, 6, c("stone", 6)), (4, 6, c("stone", 5)),
        (5, 6, c("stone", 4)), (6, 6, c("stone", 3)), (7, 6, c("stone", 2)),
        # Forward-facing striated pale gills beneath upturned cap margin
        (2, 7, c("stone", 0)), (3, 7, c("white", 5)), (4, 7, c("cream", 3)),
        (5, 7, c("white", 5)), (6, 7, c("cream", 3)), (7, 7, c("white", 4)),
        (3, 8, c("cream", 0)), (4, 8, c("cream", 0)), (5, 8, c("cream", 4)),
        (6, 8, c("white", 4)), (7, 8, c("cream", 3)),
        # Cast shadow on left wooden rim
        (5, 9, c("cedar", 0)), (6, 9, c("cedar", 3)),
    ]:
        set_px(img, px_x, px_y, col)

    # Cap L4: Front-left hero tilted oyster fan with broad pale gills overhanging front lip (x=7..14, y=5..10)
    hline(img, 8, 12, 5, c("stone", 0))
    set_px(img, 13, 5, c("stone", 1))
    for px_x, px_y, col in [
        (7, 6, c("stone", 0)), (8, 6, c("stone", 5)), (9, 6, c("stone", 5)),
        (10, 6, c("stone", 4)), (11, 6, c("stone", 4)), (12, 6, c("stone", 3)),
        (13, 6, c("stone", 2)), (14, 6, c("stone", 0)),
        (7, 7, c("stone", 1)), (8, 7, c("stone", 6)), (9, 7, c("stone", 5)),
        (10, 7, c("stone", 5)), (11, 7, c("stone", 4)), (12, 7, c("stone", 3)),
        (13, 7, c("stone", 2)), (14, 7, c("stone", 0)),
        # Forward-facing radial pale cream/white gills
        (7, 8, c("cream", 0)), (8, 8, c("white", 6)), (9, 8, c("cream", 3)),
        (10, 8, c("white", 5)), (11, 8, c("cream", 3)), (12, 8, c("white", 5)),
        (13, 8, c("cream", 2)), (14, 8, c("stone", 0)),
        (8, 9, c("cream", 0)), (9, 9, c("white", 5)), (10, 9, c("cream", 4)),
        (11, 9, c("white", 4)), (12, 9, c("cream", 3)), (13, 9, c("cream", 0)),
        (9, 10, c("cream", 0)), (10, 10, c("cream", 0)), (11, 10, c("cream", 0)),
        (12, 10, c("cream", 0)), (13, 10, c("cedar", 2)),
    ]:
        set_px(img, px_x, px_y, col)

    # 5. RIGHT BOUQUET OF OYSTER MUSHROOMS (4 overlapping scalloped grey-brown fans)
    # Cap R1: Back-right broad fan extending beyond top-right box corner (x=20..29, y=1..4)
    hline(img, 22, 27, 1, c("stone", 0))
    for px_x, px_y, col in [
        (21, 2, c("stone", 0)), (22, 2, c("stone", 6)), (23, 2, c("stone", 5)),
        (24, 2, c("stone", 5)), (25, 2, c("stone", 4)), (26, 2, c("stone", 4)),
        (27, 2, c("stone", 3)), (28, 2, c("stone", 0)),
        (21, 3, c("stone", 4)), (22, 3, c("stone", 4)), (23, 3, c("stone", 4)),
        (24, 3, c("stone", 3)), (25, 3, c("stone", 3)), (26, 3, c("stone", 3)),
        (27, 3, c("stone", 2)), (28, 3, c("stone", 2)), (29, 3, c("stone", 0)),
        (21, 4, c("stone", 3)), (22, 4, c("stone", 2)), (23, 4, c("stone", 2)),
    ]:
        set_px(img, px_x, px_y, col)

    # Cap R2: Back-center-right fan (x=16..22, y=2..5)
    hline(img, 17, 20, 2, c("stone", 0))
    for px_x, px_y, col in [
        (16, 3, c("stone", 0)), (17, 3, c("stone", 5)), (18, 3, c("stone", 5)),
        (19, 3, c("stone", 4)), (20, 3, c("stone", 3)), (21, 3, c("stone", 1)),
        (16, 4, c("stone", 0)), (17, 4, c("stone", 4)), (18, 4, c("stone", 3)),
        (19, 4, c("stone", 3)), (20, 4, c("stone", 2)), (21, 4, c("stone", 1)),
        (16, 5, c("stone", 0)), (17, 5, c("stone", 2)), (18, 5, c("stone", 2)),
        (19, 5, c("stone", 2)), (20, 5, c("stone", 1)),
    ]:
        set_px(img, px_x, px_y, col)

    # Cap R3: Mid-right outward-flaring fan extending past right rim (x=22..29, y=4..8)
    hline(img, 23, 28, 4, c("stone", 0))
    set_px(img, 22, 4, c("stone", 1))
    for px_x, px_y, col in [
        (22, 5, c("stone", 3)), (23, 5, c("stone", 4)), (24, 5, c("stone", 4)),
        (25, 5, c("stone", 4)), (26, 5, c("stone", 3)), (27, 5, c("stone", 3)),
        (28, 5, c("stone", 2)), (29, 5, c("stone", 0)),
        (23, 6, c("stone", 4)), (24, 6, c("stone", 5)), (25, 6, c("stone", 4)),
        (26, 6, c("stone", 3)), (27, 6, c("stone", 3)), (28, 6, c("stone", 2)), (29, 6, c("stone", 0)),
        # Pale underside gills peeking on right overhang
        (24, 7, c("white", 5)), (25, 7, c("cream", 3)), (26, 7, c("white", 4)),
        (27, 7, c("cream", 2)), (28, 7, c("cream", 0)), (29, 7, c("stone", 0)),
        (24, 8, c("cream", 0)), (25, 8, c("cream", 0)), (26, 8, c("cream", 0)), (27, 8, c("cream", 0)),
        (25, 9, c("cedar", 2)),
    ]:
        set_px(img, px_x, px_y, col)

    # Cap R4: Front-right flared oyster fan with forward-facing pale gills (x=16..24, y=5..10)
    hline(img, 17, 22, 5, c("stone", 0))
    for px_x, px_y, col in [
        (16, 6, c("stone", 0)), (17, 6, c("stone", 5)), (18, 6, c("stone", 5)),
        (19, 6, c("stone", 4)), (20, 6, c("stone", 4)), (21, 6, c("stone", 3)),
        (22, 6, c("stone", 2)), (23, 6, c("stone", 0)),
        (16, 7, c("stone", 1)), (17, 7, c("stone", 6)), (18, 7, c("stone", 5)),
        (19, 7, c("stone", 4)), (20, 7, c("stone", 4)), (21, 7, c("stone", 3)),
        (22, 7, c("stone", 2)), (23, 7, c("stone", 0)),
        # Forward-facing radial pale cream/white gills
        (16, 8, c("cream", 0)), (17, 8, c("white", 5)), (18, 8, c("cream", 3)),
        (19, 8, c("white", 5)), (20, 8, c("cream", 3)), (21, 8, c("white", 4)),
        (22, 8, c("cream", 2)), (23, 8, c("cream", 0)),
        (17, 9, c("cream", 0)), (18, 9, c("white", 4)), (19, 9, c("cream", 4)),
        (20, 9, c("white", 4)), (21, 9, c("cream", 3)), (22, 9, c("cream", 0)),
        (18, 10, c("cream", 0)), (19, 10, c("cream", 0)), (20, 10, c("cream", 0)),
        (21, 10, c("cream", 0)), (22, 10, c("cedar", 2)),
    ]:
        set_px(img, px_x, px_y, col)

    return img


def draw_pomegranate_halves() -> Image.Image:
    """32x16 3/4 top-down wooden tray with three pomegranate halves cut-side up at different angles."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the wooden tray
    hline(img, 6, 26, 15, c("darkwood", 0))
    set_px(img, 4, 14, c("darkwood", 0))
    set_px(img, 27, 14, c("darkwood", 0))

    # 2. Low rounded-oval walnut wooden serving tray (x=1..30, y=3..14)
    # Outer dark wood outline
    hline(img, 5, 26, 3, c("wood", 0))
    hline(img, 3, 28, 4, c("wood", 0))
    hline(img, 2, 29, 5, c("wood", 0))
    for y in range(6, 11):
        hline(img, 1, 30, y, c("wood", 0))
    hline(img, 2, 29, 11, c("wood", 0))
    hline(img, 2, 29, 12, c("wood", 0))
    hline(img, 3, 28, 13, c("wood", 0))
    hline(img, 5, 26, 14, c("wood", 0))

    # Tray raised top rim & recessed walnut tray bed
    hline(img, 5, 16, 4, c("wood", 5))
    hline(img, 17, 26, 4, c("wood", 4))
    set_px(img, 3, 5, c("wood", 6))
    set_px(img, 4, 5, c("wood", 5))
    hline(img, 5, 16, 5, c("wood", 3))
    hline(img, 17, 26, 5, c("wood", 2))
    set_px(img, 27, 5, c("wood", 4))
    set_px(img, 28, 5, c("wood", 4))

    for y in range(6, 11):
        set_px(img, 2, y, c("wood", 6))  # Top-left lit raised left rim
        set_px(img, 3, y, c("wood", 2))  # Inner rim shadow
        hline(img, 4, 17, y, c("wood", 4))
        hline(img, 18, 27, y, c("wood", 3))
        set_px(img, 28, y, c("wood", 3))
        set_px(img, 29, y, c("wood", 4))  # Shaded right rim

    # Subtle wood grain on recessed tray bed
    hline(img, 11, 15, 10, c("wood", 5))
    hline(img, 17, 20, 9, c("wood", 2))

    # Front raised tray rim lip (y=11)
    set_px(img, 3, 11, c("wood", 6))
    set_px(img, 4, 11, c("wood", 6))
    hline(img, 5, 16, 11, c("wood", 6))
    hline(img, 17, 24, 11, c("wood", 5))
    hline(img, 25, 28, 11, c("wood", 4))

    # Front face thickness of wooden tray (y=12..13)
    hline(img, 4, 13, 12, c("wood", 4))
    hline(img, 14, 21, 12, c("wood", 3))
    hline(img, 22, 27, 12, c("wood", 2))
    hline(img, 7, 10, 12, c("wood", 5))

    hline(img, 5, 12, 13, c("wood", 3))
    hline(img, 13, 20, 13, c("wood", 2))
    hline(img, 21, 26, 13, c("wood", 1))

    # Cast shadows of the 3 halves on the tray bed
    hline(img, 14, 18, 10, c("wood", 1))
    set_px(img, 10, 10, c("wood", 1))
    set_px(img, 11, 9, c("wood", 1))

    # 3. THREE POMEGRANATE HALVES CUT-SIDE UP AT THREE DIFFERENT ANGLES
    # --- HALF #2 (Drawn first as it sits slightly higher/back: x=11..21, y=1..9) ---
    # Angled UP-RIGHT (calyx crown pointing up-right at x=18..21, y=1..3);
    # 3 parallel diagonal '/' ruby seed bands in white pith (never a cross or face).
    half_2_pixels = [
        # Crown calyx pointing up-right
        (19, 1, c("red", 0)), (20, 1, c("red", 0)),
        (18, 2, c("red", 0)), (19, 2, c("red", 4)), (20, 2, c("red", 2)), (21, 2, c("maple", 0)),
        (18, 3, c("red", 3)), (19, 3, c("red", 2)), (20, 3, c("red", 3)), (21, 3, c("maple", 0)),
        # Top outline & top pith edge
        (13, 2, c("red", 0)), (14, 2, c("red", 0)), (15, 2, c("red", 0)),
        (16, 2, c("red", 0)), (17, 2, c("red", 0)),
        (12, 3, c("red", 0)), (13, 3, c("red", 4)),
        (14, 3, c("cream", 6)), (15, 3, c("cream", 6)), (16, 3, c("cream", 5)), (17, 3, c("cream", 5)),
        # Row y=4: diagonal septum #1 at x=15
        (11, 4, c("red", 0)), (12, 4, c("cream", 6)),
        (13, 4, c("red", 3)), (14, 4, c("maple", 1)),
        (15, 4, c("cream", 5)),
        (16, 4, c("red", 2)), (17, 4, c("red", 4)),
        (18, 4, c("cream", 5)), (19, 4, c("maple", 0)),
        # Row y=5: diagonal septa stepping '/' at x=14 and x=17
        (11, 5, c("red", 0)), (12, 5, c("cream", 5)),
        (13, 5, c("red", 2)),
        (14, 5, c("cream", 5)),
        (15, 5, c("maple", 1)), (16, 5, c("pink", 4)),
        (17, 5, c("cream", 4)),
        (18, 5, c("red", 2)), (19, 5, c("cream", 3)), (20, 5, c("maple", 0)),
        # Row y=6: diagonal septa stepping '/' at x=13 and x=16
        (11, 6, c("maple", 0)), (12, 6, c("red", 3)),
        (13, 6, c("cream", 5)),
        (14, 6, c("red", 3)), (15, 6, c("red", 1)),
        (16, 6, c("cream", 4)),
        (17, 6, c("maple", 1)), (18, 6, c("red", 3)),
        (19, 6, c("cream", 3)), (20, 6, c("maple", 0)),
        # Row y=7: front white pith rim
        (12, 7, c("maple", 0)), (13, 7, c("red", 4)),
        (14, 7, c("cream", 4)), (15, 7, c("cream", 4)), (16, 7, c("cream", 3)),
        (17, 7, c("cream", 3)), (18, 7, c("cream", 3)), (19, 7, c("red", 2)),
        # Row y=8..9: 3D curved scarlet outer rind bowl & bottom outline
        (12, 8, c("maple", 0)), (13, 8, c("red", 3)), (14, 8, c("red", 4)),
        (15, 8, c("red", 3)), (16, 8, c("red", 2)), (17, 8, c("maple", 2)),
        (18, 8, c("maple", 1)), (19, 8, c("maple", 0)),
        (13, 9, c("maple", 0)), (14, 9, c("maple", 0)), (15, 9, c("maple", 0)),
        (16, 9, c("maple", 0)), (17, 9, c("maple", 0)), (18, 9, c("maple", 0)),
    ]
    for px_x, px_y, col in half_2_pixels:
        set_px(img, px_x, px_y, col)

    # --- HALF #1 (Left front-left half: x=2..11, y=2..10) ---
    # Angled UP-LEFT (crown calyx pointing up-left at x=2..5, y=2..4);
    # asymmetric Y-branched white pith dividing 3 ruby seed chambers.
    half_1_pixels = [
        # Crown calyx pointing up-left
        (3, 2, c("red", 0)), (4, 2, c("red", 0)),
        (2, 3, c("red", 0)), (3, 3, c("red", 4)), (4, 3, c("red", 2)), (5, 3, c("red", 3)),
        (2, 4, c("red", 0)), (3, 4, c("red", 2)), (4, 4, c("red", 3)),
        # Top outline & pith
        (6, 3, c("red", 0)), (7, 3, c("red", 0)), (8, 3, c("red", 0)), (9, 3, c("maple", 0)),
        (5, 4, c("red", 4)), (6, 4, c("cream", 6)), (7, 4, c("cream", 5)),
        (8, 4, c("cream", 5)), (9, 4, c("cream", 4)), (10, 4, c("red", 2)), (11, 4, c("maple", 0)),
        # Row y=5: upper-right ruby chamber + neck pith branch
        (3, 5, c("red", 0)), (4, 5, c("red", 3)), (5, 5, c("cream", 6)), (6, 5, c("cream", 5)),
        (7, 5, c("red", 3)), (8, 5, c("maple", 1)), (9, 5, c("red", 2)),
        (10, 5, c("cream", 4)), (11, 5, c("maple", 0)),
        # Row y=6: left chamber + angled Y-branch to right rim
        (3, 6, c("red", 0)), (4, 6, c("cream", 6)),
        (5, 6, c("red", 3)), (6, 6, c("red", 1)),
        (7, 6, c("cream", 5)), (8, 6, c("pink", 4)), (9, 6, c("cream", 4)),
        (10, 6, c("cream", 3)), (11, 6, c("maple", 0)),
        # Row y=7: left chamber & lower-right chamber separated at x=7
        (3, 7, c("red", 0)), (4, 7, c("cream", 5)),
        (5, 7, c("maple", 1)), (6, 7, c("red", 4)),
        (7, 7, c("cream", 4)),
        (8, 7, c("red", 2)), (9, 7, c("maple", 1)),
        (10, 7, c("cream", 3)), (11, 7, c("maple", 0)),
        # Row y=8: lower pith rim & bottom seed peek
        (3, 8, c("maple", 0)), (4, 8, c("red", 3)),
        (5, 8, c("cream", 5)), (6, 8, c("cream", 4)),
        (7, 8, c("red", 3)), (8, 8, c("red", 1)),
        (9, 8, c("cream", 3)), (10, 8, c("red", 2)), (11, 8, c("maple", 0)),
        # Row y=9..10: 3D curved scarlet outer rind bowl & bottom outline
        (4, 9, c("maple", 0)), (5, 9, c("red", 4)), (6, 9, c("red", 3)),
        (7, 9, c("red", 2)), (8, 9, c("red", 2)), (9, 9, c("maple", 2)), (10, 9, c("maple", 0)),
        (5, 10, c("maple", 0)), (6, 10, c("maple", 0)), (7, 10, c("maple", 0)),
        (8, 10, c("maple", 0)), (9, 10, c("maple", 0)),
    ]
    for px_x, px_y, col in half_1_pixels:
        set_px(img, px_x, px_y, col)

    # --- HALF #3 (Right lower-front half: x=19..29, y=4..11) ---
    # Angled RIGHT-DOWN (crown calyx pointing right/down-right at x=27..29, y=6..9);
    # longitudinal '>-' white pith dividing 3 elongated ruby seed pockets.
    half_3_pixels = [
        # Top outline & top pith rim
        (21, 4, c("red", 0)), (22, 4, c("red", 0)), (23, 4, c("red", 0)),
        (24, 4, c("maple", 0)), (25, 4, c("maple", 0)),
        (20, 5, c("red", 0)), (21, 5, c("red", 4)),
        (22, 5, c("cream", 6)), (23, 5, c("cream", 5)), (24, 5, c("cream", 5)),
        (25, 5, c("cream", 4)), (26, 5, c("red", 2)), (27, 5, c("maple", 0)),
        # Row y=6: left pocket + broad upper-right pocket + upper crown outline
        (19, 6, c("red", 0)), (20, 6, c("cream", 6)),
        (21, 6, c("red", 3)), (22, 6, c("maple", 1)),
        (23, 6, c("cream", 5)),
        (24, 6, c("red", 3)), (25, 6, c("red", 1)), (26, 6, c("red", 2)),
        (27, 6, c("cream", 4)), (28, 6, c("red", 0)), (29, 6, c("maple", 0)),
        # Row y=7: longitudinal pith midrib + upper right crown tooth
        (19, 7, c("red", 0)), (20, 7, c("cream", 5)),
        (21, 7, c("red", 2)), (22, 7, c("pink", 4)),
        (23, 7, c("cream", 5)), (24, 7, c("cream", 4)), (25, 7, c("cream", 4)),
        (26, 7, c("maple", 1)), (27, 7, c("cream", 4)),
        (28, 7, c("red", 3)), (29, 7, c("red", 2)),
        # Row y=8: elongated lower ruby pocket + calyx notch
        (19, 8, c("maple", 0)), (20, 8, c("red", 3)),
        (21, 8, c("cream", 5)), (22, 8, c("cream", 4)),
        (23, 8, c("red", 3)), (24, 8, c("maple", 1)), (25, 8, c("red", 2)), (26, 8, c("red", 4)),
        (27, 8, c("red", 2)), (28, 8, c("maple", 1)), (29, 8, c("maple", 0)),
        # Row y=9: front pith rim + lower right crown tooth
        (20, 9, c("maple", 0)), (21, 9, c("red", 4)), (22, 9, c("red", 3)),
        (23, 9, c("cream", 4)), (24, 9, c("cream", 3)), (25, 9, c("cream", 3)), (26, 9, c("cream", 3)),
        (27, 9, c("red", 2)), (28, 9, c("red", 3)), (29, 9, c("maple", 0)),
        # Row y=10..11: 3D curved scarlet outer rind bowl & bottom outline
        (20, 10, c("maple", 0)), (21, 10, c("red", 3)), (22, 10, c("red", 3)),
        (23, 10, c("red", 2)), (24, 10, c("red", 2)), (25, 10, c("maple", 2)),
        (26, 10, c("maple", 1)), (27, 10, c("maple", 0)), (28, 10, c("maple", 0)),
        (21, 11, c("maple", 0)), (22, 11, c("maple", 0)), (23, 11, c("maple", 0)),
        (24, 11, c("maple", 0)), (25, 11, c("maple", 0)), (26, 11, c("maple", 0)),
    ]
    for px_x, px_y, col in half_3_pixels:
        set_px(img, px_x, px_y, col)

    # 4. Loose spilled ruby arils resting on the wooden tray bed in front-center
    for px_x, px_y, col in [
        (12, 10, c("red", 3)),
        (13, 10, c("maple", 1)),
        (16, 10, c("red", 4)),
        (17, 10, c("red", 1)),
    ]:
        set_px(img, px_x, px_y, col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-mushroom-punnet": (draw_mushroom_punnet(), (32, 16)),
        "fa-market-pomegranate-halves": (draw_pomegranate_halves(), (32, 16)),
    }

    for sprite_id, (sprite_img, expected_size) in sprites.items():
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()