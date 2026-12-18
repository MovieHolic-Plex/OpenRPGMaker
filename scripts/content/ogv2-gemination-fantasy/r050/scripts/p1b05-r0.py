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


def hex_to_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    draw.line([(x1, y), (x2, y)], fill=color)


def vline(draw: ImageDraw.ImageDraw, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    draw.line([(x, y1), (x, y2)], fill=color)


def rect(
    draw: ImageDraw.ImageDraw,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    fill: tuple[int, int, int, int] | None = None,
    outline: tuple[int, int, int, int] | None = None,
) -> None:
    draw.rectangle([(x1, y1), (x2, y2)], fill=fill, outline=outline)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_cave_mud_boot_pair() -> Image.Image:
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    cha = PAL["cha"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]

    # Soft opaque contact shadow beneath mud slab
    hline(draw, 4, 27, 15, kuro[0])
    px(img, 4, 15, ink[0])
    px(img, 27, 15, ink[0])
    hline(draw, 2, 29, 14, ink[0])
    px(img, 1, 13, ink[0])
    px(img, 30, 13, ink[0])

    # Single slab of ochre cave mud (3/4 top plane y=8..11 + thick front edge y=12..14)
    mud_poly = [
        (5, 7), (14, 7), (16, 8), (19, 7), (27, 7),
        (29, 8), (30, 10), (30, 12), (29, 13), (27, 14),
        (18, 14), (16, 13), (14, 14), (4, 14), (2, 13),
        (1, 11), (1, 9), (3, 8),
    ]
    draw.polygon(mud_poly, fill=yellow[1], outline=yellow[0])

    # Bottom darkest mud slab outline and shaded right wall
    hline(draw, 4, 14, 14, straw[0])
    hline(draw, 18, 27, 14, straw[0])
    hline(draw, 15, 17, 13, straw[0])
    rect(draw, 25, 12, 29, 13, fill=yellow[0])
    px(img, 30, 11, straw[0])
    px(img, 30, 12, straw[0])

    # Top plane of ochre mud slab
    mud_top = [
        (5, 8), (14, 8), (17, 9), (20, 8), (27, 8),
        (29, 10), (27, 11), (18, 11), (16, 11), (4, 11),
        (2, 10), (3, 9),
    ]
    draw.polygon(mud_top, fill=yellow[2])

    # Top-left lit mud lobes and viscous front slab lip drips
    rect(draw, 3, 8, 13, 10, fill=yellow[3])
    hline(draw, 4, 13, 11, yellow[3])
    rect(draw, 17, 9, 23, 10, fill=yellow[3])
    hline(draw, 5, 6, 12, yellow[2])
    hline(draw, 12, 13, 12, yellow[2])
    hline(draw, 20, 22, 12, yellow[2])

    # Wet ochre mud specular highlights
    px(img, 3, 9, yellow[4])
    px(img, 5, 11, yellow[4])
    px(img, 16, 10, yellow[4])

    # Mud suction crease and raised mud collar around Left Boot
    hline(draw, 6, 15, 10, yellow[1])
    hline(draw, 5, 7, 10, yellow[3])
    hline(draw, 7, 14, 11, yellow[3])
    px(img, 8, 11, yellow[4])
    px(img, 15, 10, yellow[2])

    # --- Boot 1 (Left): Upright short leather boot with open cuff ---
    rect(draw, 6, 2, 11, 8, fill=cha[2], outline=cha[0])
    draw.polygon([(10, 6), (13, 6), (15, 7), (15, 9), (10, 9)], fill=cha[3], outline=cha[0])

    # Open cuff in 3/4 view (y=1..4)
    hline(draw, 7, 10, 1, cha[0])
    px(img, 6, 2, cha[0])
    px(img, 7, 2, cha[4])
    hline(draw, 8, 10, 2, dwood[0])
    px(img, 11, 2, cha[0])

    px(img, 6, 3, cha[0])
    px(img, 7, 3, cha[3])
    hline(draw, 8, 9, 3, dwood[0])
    px(img, 10, 3, dwood[1])
    px(img, 11, 3, cha[0])

    px(img, 6, 4, cha[0])
    px(img, 7, 4, cha[5])
    hline(draw, 8, 9, 4, cha[4])
    px(img, 10, 4, cha[2])
    px(img, 11, 4, cha[0])

    # Upright ankle shaft, eyelets, and stuck toe box (y=5..9)
    px(img, 6, 5, cha[0])
    px(img, 7, 5, cha[4])
    px(img, 8, 5, cha[3])
    px(img, 9, 5, cha[2])
    px(img, 10, 5, steel[4])
    px(img, 11, 5, cha[0])

    px(img, 6, 6, cha[0])
    px(img, 7, 6, cha[4])
    px(img, 8, 6, cha[3])
    px(img, 9, 6, cha[2])
    px(img, 10, 6, steel[3])
    px(img, 11, 6, cha[4])
    px(img, 12, 6, cha[3])
    px(img, 13, 6, cha[0])

    px(img, 6, 7, cha[0])
    px(img, 7, 7, cha[3])
    px(img, 8, 7, cha[2])
    px(img, 9, 7, cha[3])
    px(img, 10, 7, cha[3])
    hline(draw, 11, 12, 7, cha[4])
    px(img, 13, 7, cha[3])
    px(img, 14, 7, cha[1])
    px(img, 15, 7, cha[0])

    px(img, 6, 8, cha[1])
    px(img, 7, 8, cha[2])
    px(img, 8, 8, cha[1])
    hline(draw, 9, 10, 8, cha[2])
    hline(draw, 11, 13, 8, cha[3])
    px(img, 14, 8, cha[1])
    px(img, 15, 8, cha[0])

    # Submerged base with ochre mud lapping onto leather
    px(img, 6, 9, yellow[3])
    hline(draw, 7, 8, 9, cha[1])
    hline(draw, 9, 10, 9, yellow[3])
    hline(draw, 11, 13, 9, cha[1])
    px(img, 14, 9, cha[0])
    px(img, 15, 9, yellow[2])

    # --- Boot 2 (Right): Pitched forward ~40 deg onto its buried toe ---
    # Shadow under kicked-up heel + taut sticky mud strands + pushed-up toe wave
    px(img, 19, 8, yellow[1])
    px(img, 19, 9, yellow[1])
    px(img, 18, 8, yellow[3])
    px(img, 18, 9, yellow[2])
    px(img, 20, 8, yellow[2])

    px(img, 26, 9, yellow[2])
    px(img, 27, 9, yellow[1])
    hline(draw, 22, 26, 10, yellow[1])
    px(img, 27, 10, yellow[2])
    hline(draw, 21, 26, 11, yellow[3])
    px(img, 23, 11, yellow[4])

    # Tilted open cuff (y=1..4)
    hline(draw, 22, 25, 1, cha[0])

    px(img, 21, 2, cha[0])
    px(img, 22, 2, cha[5])
    px(img, 23, 2, cha[4])
    hline(draw, 24, 25, 2, dwood[0])
    px(img, 26, 2, cha[0])

    px(img, 20, 3, cha[0])
    px(img, 21, 3, cha[4])
    px(img, 22, 3, cha[3])
    hline(draw, 23, 25, 3, dwood[0])
    px(img, 26, 3, cha[2])
    px(img, 27, 3, cha[0])

    px(img, 19, 4, cha[0])
    px(img, 20, 4, cha[4])
    px(img, 21, 4, cha[3])
    px(img, 22, 4, cha[2])
    hline(draw, 23, 25, 4, cha[3])
    px(img, 26, 4, cha[0])

    # Forward-pitched shaft, lifted heel block, and buried toe (y=5..9)
    px(img, 18, 5, cha[0])
    px(img, 19, 5, cha[5])
    px(img, 20, 5, cha[4])
    px(img, 21, 5, cha[3])
    px(img, 22, 5, cha[2])
    px(img, 23, 5, steel[4])
    px(img, 24, 5, cha[2])
    px(img, 25, 5, cha[0])

    px(img, 17, 6, cha[0])
    px(img, 18, 6, cha[4])
    px(img, 19, 6, cha[3])
    px(img, 20, 6, cha[2])
    px(img, 21, 6, cha[3])
    hline(draw, 22, 23, 6, cha[4])
    px(img, 24, 6, cha[2])
    px(img, 25, 6, cha[0])

    px(img, 17, 7, cha[0])
    hline(draw, 18, 19, 7, dwood[0])
    px(img, 20, 7, cha[1])
    px(img, 21, 7, cha[2])
    hline(draw, 22, 24, 7, cha[4])
    px(img, 25, 7, cha[2])
    px(img, 26, 7, cha[0])

    px(img, 21, 8, dwood[0])
    px(img, 22, 8, cha[2])
    hline(draw, 23, 24, 8, cha[3])
    px(img, 25, 8, cha[1])
    px(img, 26, 8, cha[0])

    px(img, 21, 9, yellow[3])
    hline(draw, 22, 24, 9, cha[1])
    px(img, 25, 9, cha[0])

    return img


def draw_tunnel_signal_drum() -> Image.Image:
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    kuro = PAL["kuro"]
    stone = PAL["stone"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]

    # Contact shadows under chocks, overhanging log ends, and suspended center belly
    hline(draw, 4, 11, 15, kuro[0])
    px(img, 4, 15, ink[0])
    px(img, 11, 15, ink[0])
    hline(draw, 16, 23, 15, kuro[0])
    px(img, 16, 15, ink[0])
    px(img, 23, 15, ink[0])
    rect(draw, 12, 12, 15, 13, fill=kuro[0])
    hline(draw, 12, 15, 14, ink[0])
    hline(draw, 2, 3, 12, ink[0])
    rect(draw, 24, 12, 29, 13, fill=ink[0])
    hline(draw, 25, 28, 12, kuro[0])

    # Rear horns of the two stone chocks peeking behind log (y=0..1)
    for cx in (5, 17):
        hline(draw, cx + 1, cx + 4, 0, stone[0])
        px(img, cx, 1, stone[0])
        hline(draw, cx + 1, cx + 3, 1, stone[4])
        px(img, cx + 4, 1, stone[2])
        px(img, cx + 5, 1, stone[0])

    # --- Hollow Log Body (x=1..30, y=2..11) ---
    log_poly = [
        (3, 2), (28, 2), (29, 3), (30, 5), (30, 9),
        (29, 10), (28, 11), (3, 11), (2, 10), (1, 9),
        (1, 5), (2, 3),
    ]
    draw.polygon(log_poly, fill=wood[2], outline=wood[0])

    # Planed flat upper face of the drum (y=3..6, ~40% of log height)
    rect(draw, 4, 3, 24, 6, fill=cedar[4])
    hline(draw, 4, 17, 3, cedar[5])
    hline(draw, 4, 6, 4, cedar[5])
    hline(draw, 7, 16, 6, cedar[6])
    hline(draw, 4, 6, 6, cedar[5])
    hline(draw, 17, 20, 6, cedar[5])

    # Wide resonant slit cut into the flat upper face (x=7..20, y=4..5)
    rect(draw, 7, 4, 19, 5, fill=dwood[0])
    px(img, 20, 4, cedar[2])
    px(img, 20, 5, cedar[1])
    px(img, 7, 4, dwood[1])

    # Rounded front bark cylinder shading and bark fissures (y=7..11)
    hline(draw, 2, 16, 7, wood[4])
    hline(draw, 17, 23, 7, wood[3])
    for bx in (6, 11, 15, 20):
        px(img, bx, 7, wood[2])

    hline(draw, 2, 14, 8, wood[3])
    hline(draw, 15, 23, 8, wood[2])
    hline(draw, 4, 5, 8, wood[4])
    hline(draw, 12, 13, 8, wood[4])
    hline(draw, 8, 9, 8, wood[1])
    hline(draw, 18, 19, 8, wood[1])

    hline(draw, 2, 13, 9, wood[2])
    hline(draw, 14, 23, 9, wood[1])
    hline(draw, 3, 23, 10, wood[1])
    hline(draw, 3, 24, 11, wood[0])

    # Closed rounded bark butt on left end (x=1..3)
    px(img, 2, 4, wood[3])
    px(img, 3, 4, wood[4])
    px(img, 2, 5, wood[3])
    px(img, 2, 6, wood[3])
    px(img, 2, 10, wood[0])

    # Dark open hollow end facing the passage on right (x=23..30, y=3..11)
    # Flat-topped circular end-grain wall matching the planed upper face
    vline(draw, 23, 4, 9, wood[1])
    px(img, 23, 10, wood[0])
    hline(draw, 24, 28, 3, cedar[4])
    vline(draw, 24, 4, 6, cedar[4])
    vline(draw, 24, 7, 9, cedar[3])
    vline(draw, 29, 4, 6, cedar[3])
    vline(draw, 29, 7, 9, cedar[2])
    hline(draw, 24, 27, 10, cedar[2])
    px(img, 28, 10, cedar[1])

    # Deep dark hollow bore inside open end (x=25..28, y=4..9)
    rect(draw, 25, 4, 28, 8, fill=dwood[0])
    px(img, 25, 9, cedar[2])
    hline(draw, 26, 27, 9, dwood[1])
    px(img, 28, 9, cedar[1])

    # --- Front Wedge Horns of the Two Stone Chocks (Left x=4..11, Right x=16..23) ---
    for cx in (4, 16):
        hline(draw, cx + 1, cx + 6, 9, stone[0])
        rect(draw, cx, 10, cx + 7, 14, fill=stone[2], outline=stone[0])
        # Top bevel plane of chock wedge (y=10..11)
        hline(draw, cx + 1, cx + 3, 10, stone[5])
        hline(draw, cx + 4, cx + 5, 10, stone[4])
        px(img, cx + 6, 10, stone[3])
        hline(draw, cx + 1, cx + 4, 11, stone[4])
        px(img, cx + 5, 11, stone[3])
        px(img, cx + 6, 11, stone[2])
        # Front vertical stone block face (y=12..13)
        hline(draw, cx + 1, cx + 3, 12, stone[3])
        hline(draw, cx + 4, cx + 5, 12, stone[2])
        px(img, cx + 6, 12, stone[1])
        px(img, cx + 1, 13, stone[2])
        hline(draw, cx + 2, cx + 6, 13, stone[1])

    return img


def draw_rusty_lift_seat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    orange = PAL["orange"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]

    # Ground contact shadows beneath skids and suspended bucket base
    rect(draw, 5, 30, 10, 31, fill=kuro[0])
    px(img, 4, 30, ink[0])
    px(img, 11, 30, ink[0])
    px(img, 5, 31, ink[0])
    px(img, 10, 31, ink[0])

    rect(draw, 21, 30, 26, 31, fill=kuro[0])
    px(img, 20, 30, ink[0])
    px(img, 27, 30, ink[0])
    px(img, 21, 31, ink[0])
    px(img, 26, 31, ink[0])

    rect(draw, 11, 28, 20, 29, fill=kuro[0])
    hline(draw, 12, 19, 30, ink[0])

    # Rear runner heels peeking behind lower bucket sides (y=23..25)
    rect(draw, 3, 23, 5, 25, fill=steel[2], outline=steel[0])
    px(img, 4, 23, steel[4])
    px(img, 4, 24, orange[2])

    rect(draw, 26, 23, 28, 25, fill=steel[1], outline=steel[0])
    px(img, 27, 23, steel[3])

    # Recessed under-bucket tie-bar between skids (y=27..28)
    hline(draw, 11, 20, 27, steel[1])
    hline(draw, 11, 20, 28, steel[0])

    # --- Heavy Lifting Bow Folded Back Above the Rim (y=0..17, x=2..29) ---
    # Central hoisting ring / shackle at apex (x=12..19, y=0..5) with 2x2 eye hole
    hline(draw, 14, 17, 0, steel[0])
    px(img, 13, 1, steel[0])
    hline(draw, 14, 15, 1, steel[5])
    px(img, 16, 1, steel[4])
    px(img, 17, 1, orange[2])
    px(img, 18, 1, steel[0])

    for ry, lc, rc in ((2, steel[4], steel[3]), (3, orange[2], steel[2])):
        px(img, 12, ry, steel[0])
        px(img, 13, ry, lc)
        px(img, 14, ry, steel[0])
        px(img, 15, ry, TRANSPARENT)
        px(img, 16, ry, TRANSPARENT)
        px(img, 17, ry, steel[0])
        px(img, 18, ry, rc)
        px(img, 19, ry, steel[0])

    px(img, 12, 4, steel[0])
    px(img, 13, 4, steel[4])
    px(img, 14, 4, steel[3])
    hline(draw, 15, 16, 4, steel[0])
    px(img, 17, 4, steel[3])
    px(img, 18, 4, steel[2])
    px(img, 19, 4, steel[0])

    # Upper folded-back bow span (y=4..7, cleanly separated above rear rim at y=8)
    hline(draw, 9, 11, 4, steel[0])
    hline(draw, 20, 22, 4, steel[0])

    hline(draw, 7, 8, 5, steel[0])
    hline(draw, 9, 11, 5, steel[5])
    px(img, 12, 5, orange[3])
    hline(draw, 13, 18, 5, steel[4])
    hline(draw, 19, 20, 5, steel[3])
    px(img, 21, 5, orange[2])
    px(img, 22, 5, steel[3])
    hline(draw, 23, 24, 5, steel[0])

    hline(draw, 5, 6, 6, steel[0])
    hline(draw, 7, 8, 6, steel[4])
    hline(draw, 9, 12, 6, steel[2])
    hline(draw, 13, 18, 6, steel[0])
    hline(draw, 19, 22, 6, steel[1])
    hline(draw, 23, 24, 6, steel[3])
    hline(draw, 25, 26, 6, steel[0])

    # Left & right bow shoulders and side arms sweeping down to trunnions (y=7..12)
    px(img, 4, 7, steel[0])
    px(img, 5, 7, steel[5])
    px(img, 6, 7, steel[4])
    px(img, 7, 7, orange[2])
    px(img, 8, 7, steel[1])
    px(img, 9, 7, steel[0])

    px(img, 22, 7, steel[0])
    px(img, 23, 7, steel[1])
    px(img, 24, 7, steel[3])
    px(img, 25, 7, orange[2])
    px(img, 26, 7, steel[2])
    px(img, 27, 7, steel[0])

    px(img, 3, 8, steel[0])
    px(img, 4, 8, steel[5])
    px(img, 5, 8, steel[4])
    px(img, 6, 8, steel[1])
    px(img, 7, 8, steel[0])

    px(img, 24, 8, steel[0])
    px(img, 25, 8, steel[1])
    px(img, 26, 8, steel[3])
    px(img, 27, 8, steel[2])
    px(img, 28, 8, steel[0])

    px(img, 3, 9, steel[0])
    px(img, 4, 9, steel[4])
    px(img, 5, 9, orange[2])
    px(img, 6, 9, steel[0])

    px(img, 25, 9, steel[0])
    px(img, 26, 9, steel[3])
    px(img, 27, 9, orange[1])
    px(img, 28, 9, steel[0])

    for ay in range(10, 13):
        px(img, 2, ay, steel[0])
        px(img, 3, ay, steel[4])
        px(img, 4, ay, steel[2])
        px(img, 5, ay, steel[0])

        px(img, 26, ay, steel[0])
        px(img, 27, ay, steel[3])
        px(img, 28, ay, steel[1])
        px(img, 29, ay, steel[0])

    # --- Riveted Rusty Iron Bucket Body (x=5..26, y=8..27) ---
    bucket_poly = [
        (8, 8), (23, 8), (25, 10), (26, 13), (26, 23),
        (25, 25), (23, 26), (20, 27), (11, 27), (8, 26),
        (6, 25), (5, 23), (5, 13), (6, 10),
    ]
    draw.polygon(bucket_poly, fill=steel[2], outline=steel[0])

    # Interior curved back iron wall (visible above wooden seat, y=10..14)
    rect(draw, 7, 10, 11, 14, fill=steel[1])
    rect(draw, 7, 11, 9, 14, fill=kuro[1])
    rect(draw, 12, 10, 16, 14, fill=steel[2])
    rect(draw, 17, 10, 22, 14, fill=steel[3])
    rect(draw, 23, 10, 24, 14, fill=steel[2])
    vline(draw, 16, 10, 14, steel[1])
    for rx, ry in ((15, 11), (17, 11), (15, 13), (17, 13)):
        px(img, rx, ry, steel[4])
    vline(draw, 13, 11, 13, orange[1])
    vline(draw, 19, 11, 12, orange[2])
    px(img, 20, 12, orange[1])

    # Rolled iron rear & side rim (y=8..15)
    hline(draw, 8, 23, 8, steel[0])
    hline(draw, 8, 15, 9, steel[5])
    hline(draw, 16, 18, 9, orange[3])
    hline(draw, 19, 23, 9, steel[4])

    px(img, 6, 10, steel[0])
    px(img, 7, 10, steel[5])
    hline(draw, 8, 23, 10, steel[1])
    px(img, 24, 10, steel[4])
    px(img, 25, 10, steel[0])

    for sy in range(11, 15):
        px(img, 6, sy, steel[5])
        px(img, 7, sy, steel[3])
        px(img, 24, sy, steel[1])
        px(img, 25, sy, steel[4] if sy != 13 else orange[2])

    # --- Wooden Seat Inside Low-Cut Front Opening (x=8..23, y=14..19) ---
    hline(draw, 8, 23, 14, wood[1])
    # Top plane of wooden bench seat (y=15..17)
    px(img, 8, 15, wood[2])
    px(img, 9, 15, wood[4])
    hline(draw, 10, 18, 15, cedar[4])
    hline(draw, 19, 21, 15, cedar[3])
    hline(draw, 22, 23, 15, wood[3])

    px(img, 8, 16, wood[2])
    px(img, 9, 16, steel[2])
    hline(draw, 10, 15, 16, cedar[5])
    hline(draw, 16, 17, 16, wood[4])
    hline(draw, 18, 21, 16, cedar[4])
    px(img, 22, 16, steel[2])
    px(img, 23, 16, wood[3])

    px(img, 8, 17, wood[3])
    hline(draw, 9, 16, 17, cedar[5])
    px(img, 12, 17, cedar[6])
    hline(draw, 17, 21, 17, cedar[4])
    hline(draw, 22, 23, 17, wood[4])

    # Front thickness of wooden seat board (y=18) and under-seat recess shadow (y=19)
    hline(draw, 9, 15, 18, wood[4])
    hline(draw, 16, 20, 18, wood[3])
    hline(draw, 21, 22, 18, wood[2])
    hline(draw, 9, 22, 19, wood[0])

    # --- Exterior Cylindrical Iron Shading, Low-Cut Rim, Rust & Rivets ---
    # Left cheek wall (x=6..8, y=15..24)
    vline(draw, 6, 15, 21, steel[4])
    vline(draw, 6, 22, 24, steel[3])
    vline(draw, 7, 15, 18, steel[5])
    vline(draw, 7, 19, 22, steel[4])
    vline(draw, 7, 23, 24, orange[2])
    vline(draw, 8, 19, 24, steel[3])

    # Right cheek wall (x=23..25, y=15..24)
    vline(draw, 23, 19, 21, steel[2])
    vline(draw, 23, 22, 24, steel[1])
    vline(draw, 24, 15, 20, steel[2])
    vline(draw, 24, 21, 24, steel[1])
    vline(draw, 25, 15, 24, steel[1])

    # Rolled reinforcement trim around the low-cut U-opening (y=16..20)
    px(img, 8, 16, steel[4])
    px(img, 8, 17, steel[4])
    px(img, 8, 18, orange[3])
    px(img, 8, 19, orange[2])
    px(img, 9, 19, steel[4])

    px(img, 23, 16, steel[3])
    px(img, 23, 17, orange[2])
    px(img, 23, 18, steel[3])
    px(img, 22, 19, steel[3])

    hline(draw, 9, 15, 20, steel[5])
    hline(draw, 16, 18, 20, orange[3])
    hline(draw, 19, 22, 20, steel[3])

    # Lower front iron belly (x=9..22, y=21..26)
    rect(draw, 9, 21, 15, 25, fill=steel[3])
    rect(draw, 9, 21, 12, 22, fill=steel[4])
    rect(draw, 17, 21, 20, 25, fill=steel[2])
    rect(draw, 21, 21, 22, 25, fill=steel[1])
    vline(draw, 16, 21, 26, steel[1])
    hline(draw, 11, 20, 26, steel[1])

    # Rust patches and streaks across iron plates
    px(img, 9, 21, orange[2])
    px(img, 10, 21, orange[3])
    px(img, 9, 22, orange[1])

    px(img, 12, 23, orange[2])
    px(img, 12, 24, orange[1])
    px(img, 13, 24, orange[2])
    px(img, 13, 25, orange[1])

    px(img, 18, 21, orange[2])
    px(img, 19, 21, orange[1])
    px(img, 18, 22, orange[1])
    px(img, 20, 23, orange[1])
    px(img, 21, 23, orange[0])
    px(img, 20, 24, orange[0])

    px(img, 24, 15, orange[2])
    px(img, 24, 16, orange[1])
    px(img, 25, 16, orange[0])

    # Rivets along cheeks, center lap seam, and lower chime
    rivets = [
        (6, 15, steel[5], steel[2]),
        (6, 19, steel[5], steel[2]),
        (7, 21, steel[5], steel[2]),
        (11, 23, steel[4], steel[1]),
        (14, 22, steel[5], steel[1]),
        (14, 24, steel[4], steel[1]),
        (18, 22, orange[3], orange[0]),
        (18, 24, steel[3], steel[0]),
        (21, 22, steel[3], steel[0]),
        (24, 18, steel[3], steel[0]),
        (24, 21, steel[3], steel[0]),
    ]
    for rx, ry, hi, sh in rivets:
        px(img, rx, ry, hi)
        px(img, rx, ry + 1, sh)

    # Side pivot trunnion brackets bolted onto left and right walls (y=13..17)
    rect(draw, 2, 13, 5, 17, fill=steel[3], outline=steel[0])
    hline(draw, 3, 4, 13, steel[5])
    px(img, 3, 15, steel[5])
    px(img, 4, 15, orange[1])
    px(img, 3, 16, steel[1])

    rect(draw, 26, 13, 29, 17, fill=steel[2], outline=steel[0])
    hline(draw, 27, 28, 13, steel[3])
    px(img, 28, 15, steel[4])
    px(img, 27, 15, steel[1])
    px(img, 28, 16, orange[0])

    # --- Front Projecting Upturned Skid Runners (Left x=5..10, Right x=21..26, y=25..30) ---
    # Left skid nose
    rect(draw, 5, 25, 10, 30, fill=steel[2], outline=steel[0])
    px(img, 5, 30, ink[0])
    px(img, 10, 30, kuro[0])
    hline(draw, 6, 8, 26, steel[4])
    px(img, 9, 26, orange[2])
    px(img, 6, 27, steel[5])
    hline(draw, 7, 8, 27, steel[4])
    px(img, 9, 27, steel[3])
    px(img, 6, 28, steel[3])
    px(img, 7, 28, orange[2])
    px(img, 8, 28, orange[1])
    px(img, 9, 28, steel[1])
    hline(draw, 6, 9, 29, steel[1])

    # Right skid nose
    rect(draw, 21, 25, 26, 30, fill=steel[1], outline=steel[0])
    px(img, 21, 30, kuro[0])
    px(img, 26, 30, ink[0])
    hline(draw, 22, 24, 26, steel[3])
    px(img, 25, 26, steel[2])
    px(img, 22, 27, steel[4])
    px(img, 23, 27, orange[2])
    px(img, 24, 27, steel[3])
    px(img, 25, 27, steel[2])
    px(img, 22, 28, steel[2])
    px(img, 23, 28, orange[1])
    hline(draw, 24, 25, 28, steel[1])
    hline(draw, 22, 25, 29, steel[1])

    return img


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-mud-boot-pair", (32, 16), draw_cave_mud_boot_pair()),
        ("fa-tunnel-signal-drum", (32, 16), draw_tunnel_signal_drum()),
        ("fa-rusty-lift-seat", (32, 32), draw_rusty_lift_seat()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()