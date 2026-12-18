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


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def poly(img: Image.Image, pts: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.polygon(pts, fill=color)


def draw_helmeted_rat_statue() -> Image.Image:
    """32x32 squat granite rat statue on a chipped square plinth with oversized bronze helmet."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    plinth = PAL["flagstone"]
    granite = PAL["ibushi"]
    bronze = PAL["yellow"]

    # Soft opaque contact shadow beneath plinth
    hline(img, 5, 26, 30, ink[0])
    px(img, 4, 30, ink[1])
    px(img, 27, 30, ink[1])
    px(img, 3, 29, ink[1])
    px(img, 28, 29, ink[1])

    # --- Chipped Square Plinth (3/4 top-down, x=4..27, y=18..29) ---
    # Top plane of plinth (y=18..23)
    rect(img, 5, 18, 26, 23, plinth[0])
    rect(img, 6, 19, 25, 22, plinth[4])
    rect(img, 6, 19, 15, 21, plinth[5])
    vline(img, 6, 19, 22, plinth[5])
    rect(img, 20, 19, 25, 22, plinth[3])
    # Top-front bevel edge (y=23)
    hline(img, 6, 17, 23, plinth[5])
    hline(img, 18, 25, 23, plinth[4])

    # Plinth front fascia (y=24..26) & stepped base molding (y=27..29)
    rect(img, 5, 24, 26, 26, plinth[0])
    rect(img, 6, 24, 13, 26, plinth[3])
    rect(img, 14, 24, 20, 26, plinth[2])
    rect(img, 21, 24, 25, 26, plinth[1])

    rect(img, 4, 27, 27, 29, plinth[0])
    hline(img, 5, 13, 27, plinth[4])
    hline(img, 14, 21, 27, plinth[3])
    hline(img, 22, 26, 27, plinth[2])
    hline(img, 5, 12, 28, plinth[3])
    hline(img, 13, 20, 28, plinth[2])
    hline(img, 21, 26, 28, plinth[1])

    # Chips and weathered cracks on plinth
    # Front-left bevel chip (x=8..10, y=23..25)
    px(img, 8, 23, plinth[1])
    px(img, 9, 23, plinth[2])
    px(img, 10, 23, plinth[4])
    px(img, 8, 24, plinth[4])
    px(img, 9, 24, plinth[1])
    px(img, 9, 25, plinth[4])
    # Top-right corner chip (x=25..26, y=21..23)
    px(img, 26, 21, TRANSPARENT)
    px(img, 26, 22, plinth[0])
    px(img, 25, 22, plinth[5])
    px(img, 25, 23, plinth[1])
    # Bottom-left molding chip (x=4..5, y=27..29)
    px(img, 4, 27, TRANSPARENT)
    px(img, 4, 28, ink[1])
    px(img, 5, 27, plinth[0])
    px(img, 5, 28, plinth[4])
    # Vertical hairline crack on front face
    px(img, 18, 24, plinth[1])
    px(img, 18, 25, plinth[1])
    px(img, 19, 25, plinth[3])
    px(img, 19, 26, plinth[1])

    # Contact shadow of rat on plinth top surface
    rect(img, 8, 20, 23, 22, plinth[2])
    rect(img, 9, 21, 22, 22, plinth[1])

    # --- Squat Granite Rat Statue (ibushi) ---
    # Thick carved stone tail curling around right haunch onto plinth top
    poly(img, [(23, 18), (26, 19), (27, 21), (25, 22), (22, 22), (22, 20)], granite[0])
    px(img, 24, 19, granite[4])
    px(img, 25, 19, granite[5])
    px(img, 25, 20, granite[4])
    px(img, 26, 20, granite[3])
    px(img, 26, 21, granite[2])
    px(img, 25, 21, granite[4])
    px(img, 24, 21, granite[3])
    px(img, 23, 21, granite[5])
    px(img, 22, 21, granite[4])
    hline(img, 22, 25, 22, granite[0])

    # Squat haunches & body sitting on plinth (x=7..24, y=13..22)
    rect(img, 8, 14, 23, 21, granite[0])
    vline(img, 7, 16, 20, granite[0])
    vline(img, 24, 16, 20, granite[0])
    hline(img, 8, 22, 22, granite[0])

    # Body volume & top-left granite shading
    rect(img, 8, 15, 12, 20, granite[5])
    vline(img, 8, 16, 19, granite[6])
    rect(img, 12, 15, 18, 20, granite[4])
    rect(img, 18, 15, 22, 20, granite[3])
    vline(img, 23, 16, 20, granite[2])

    # Carved hind feet resting on plinth (left x=8..11, right x=20..23, y=20..21)
    hline(img, 8, 11, 20, granite[6])
    hline(img, 8, 11, 21, granite[4])
    px(img, 10, 21, granite[2])  # toe notch
    hline(img, 20, 23, 20, granite[4])
    hline(img, 20, 22, 21, granite[2])
    px(img, 21, 21, granite[1])  # toe notch

    # Carved front paws folded together at chest center (x=12..19, y=18..21)
    vline(img, 11, 18, 21, granite[2])
    vline(img, 20, 18, 21, granite[1])
    rect(img, 12, 18, 14, 20, granite[5])
    px(img, 12, 18, granite[6])
    px(img, 13, 20, granite[3])
    vline(img, 15, 18, 21, granite[1])  # central paw cleft
    vline(img, 16, 18, 21, granite[2])
    rect(img, 17, 18, 19, 20, granite[4])
    px(img, 19, 20, granite[2])
    hline(img, 12, 19, 21, granite[1])

    # Broad cheeks & projecting rat snout beneath helmet (x=9..22, y=11..17)
    rect(img, 9, 12, 22, 16, granite[4])
    vline(img, 9, 12, 15, granite[0])
    vline(img, 22, 12, 15, granite[0])
    rect(img, 10, 12, 13, 15, granite[5])
    rect(img, 18, 12, 21, 15, granite[3])
    vline(img, 21, 13, 15, granite[2])

    # Squinted carved granite eyes peeking out beside nasal guard
    px(img, 11, 13, granite[1])
    px(img, 12, 13, granite[0])
    px(img, 11, 14, granite[6])
    px(img, 12, 14, granite[5])

    px(img, 19, 13, granite[0])
    px(img, 20, 13, granite[1])
    px(img, 19, 14, granite[4])
    px(img, 20, 14, granite[3])

    # Carved whisker ridges on cheeks
    px(img, 10, 15, granite[3])
    px(img, 11, 15, granite[6])
    px(img, 20, 15, granite[2])
    px(img, 21, 15, granite[1])

    # Projecting tapered snout & button rat nose (x=13..18, y=14..17)
    rect(img, 13, 14, 18, 16, granite[5])
    px(img, 13, 14, granite[6])
    px(img, 14, 15, granite[6])
    px(img, 17, 15, granite[4])
    px(img, 18, 15, granite[3])
    # Button nose tip at front of muzzle
    px(img, 14, 16, granite[6])
    px(img, 15, 16, granite[7])
    px(img, 16, 16, granite[5])
    px(img, 17, 16, granite[3])
    hline(img, 14, 17, 17, granite[1])
    px(img, 13, 16, granite[2])
    px(img, 18, 16, granite[2])

    # Subtle granite crystal flecks
    px(img, 9, 17, granite[7])
    px(img, 10, 19, granite[3])
    px(img, 21, 17, granite[5])
    px(img, 22, 19, granite[1])

    # --- Two Round Carved Granite Ears (flanking the helmet, y=5..12) ---
    # Left round ear (x=3..9, y=5..12)
    hline(img, 5, 7, 5, granite[0])
    px(img, 4, 6, granite[0])
    px(img, 8, 6, granite[0])
    vline(img, 3, 7, 10, granite[0])
    px(img, 4, 11, granite[0])
    hline(img, 5, 7, 12, granite[0])
    # Left ear granite rim & hollowed concave inner bowl
    hline(img, 5, 7, 6, granite[6])
    px(img, 5, 6, granite[7])
    vline(img, 4, 7, 10, granite[6])
    px(img, 4, 10, granite[5])
    hline(img, 5, 7, 11, granite[5])
    rect(img, 5, 7, 8, 10, granite[2])  # inner ear scoop
    px(img, 5, 7, granite[1])
    px(img, 6, 7, granite[1])
    px(img, 5, 8, granite[1])
    px(img, 7, 9, granite[3])
    px(img, 7, 10, granite[4])

    # Right round ear (x=22..28, y=5..12)
    hline(img, 24, 26, 5, granite[0])
    px(img, 23, 6, granite[0])
    px(img, 27, 6, granite[0])
    vline(img, 28, 7, 10, granite[0])
    px(img, 27, 11, granite[0])
    hline(img, 24, 26, 12, granite[0])
    # Right ear granite rim & hollowed concave inner bowl
    hline(img, 24, 26, 6, granite[5])
    vline(img, 27, 7, 10, granite[4])
    px(img, 27, 10, granite[3])
    hline(img, 24, 26, 11, granite[3])
    rect(img, 23, 7, 26, 10, granite[1])  # inner ear scoop
    px(img, 25, 8, granite[2])
    px(img, 26, 8, granite[2])
    px(img, 25, 9, granite[2])
    px(img, 26, 9, granite[3])
    px(img, 26, 10, granite[3])

    # --- Oversized Bronze Helmet Rising Between the Ears (x=8..23, y=1..14) ---
    # Dome silhouette (y=1..9)
    hline(img, 14, 17, 1, bronze[0])
    hline(img, 11, 20, 2, bronze[0])
    px(img, 10, 3, bronze[0])
    px(img, 21, 3, bronze[0])
    vline(img, 9, 4, 8, bronze[0])
    vline(img, 22, 4, 8, bronze[0])

    # Dome interior fill & 3/4 metallic shading
    hline(img, 12, 19, 2, bronze[3])
    hline(img, 13, 15, 2, bronze[4])
    rect(img, 11, 3, 20, 8, bronze[2])
    rect(img, 10, 4, 21, 8, bronze[2])

    # Left-top bronze highlight & specular sheen
    rect(img, 10, 4, 14, 8, bronze[3])
    rect(img, 11, 3, 14, 6, bronze[4])
    px(img, 10, 5, bronze[4])
    px(img, 11, 4, bronze[5])
    px(img, 12, 4, bronze[5])
    px(img, 11, 5, bronze[5])

    # Right side deep bronze curvature shadow
    rect(img, 19, 4, 21, 8, bronze[1])
    px(img, 19, 3, bronze[1])
    px(img, 20, 3, bronze[1])
    vline(img, 18, 5, 8, bronze[1])

    # Raised central helmet crest ridge (x=15..16, y=2..8)
    vline(img, 15, 2, 8, bronze[4])
    px(img, 15, 3, bronze[5])
    px(img, 15, 4, bronze[5])
    vline(img, 16, 2, 8, bronze[2])
    px(img, 16, 7, bronze[1])
    px(img, 16, 8, bronze[1])

    # Flared bronze brow band with rivets (x=8..23, y=9..11)
    hline(img, 9, 22, 9, bronze[0])
    vline(img, 8, 9, 11, bronze[0])
    vline(img, 23, 9, 11, bronze[0])
    hline(img, 9, 14, 10, bronze[4])
    hline(img, 15, 18, 10, bronze[3])
    hline(img, 19, 22, 10, bronze[2])
    hline(img, 9, 13, 11, bronze[3])
    hline(img, 14, 18, 11, bronze[2])
    hline(img, 19, 22, 11, bronze[1])
    # Rivet glints along brow band
    px(img, 10, 10, bronze[5])
    px(img, 13, 10, bronze[5])
    px(img, 18, 10, bronze[4])
    px(img, 21, 10, bronze[3])
    hline(img, 9, 22, 12, bronze[0])

    # Short projecting bronze nasal guard between eyes (x=14..17, y=11..14)
    vline(img, 14, 12, 13, bronze[0])
    vline(img, 17, 12, 13, bronze[0])
    vline(img, 15, 11, 13, bronze[4])
    px(img, 15, 11, bronze[5])
    vline(img, 16, 11, 13, bronze[2])
    hline(img, 15, 16, 14, bronze[0])

    return img


def _draw_knee_cup(img: Image.Image, x0: int) -> None:
    """Draws one thick hollowed U-notched leather knee cup (10x8) at (x0..x0+9, y=1..8)."""
    leather = PAL["aka"]
    steel = PAL["steel"]

    # Ergonomic rear U-notch silhouette at top (y=1..2)
    hline(img, x0 + 1, x0 + 3, 1, leather[0])
    hline(img, x0 + 6, x0 + 8, 1, leather[0])
    px(img, x0, 2, leather[0])
    hline(img, x0 + 1, x0 + 3, 2, leather[5])
    hline(img, x0 + 4, x0 + 5, 2, leather[0])  # dipped rear shin entry
    hline(img, x0 + 6, x0 + 8, 2, leather[4])
    px(img, x0 + 9, 2, leather[0])

    # Side walls & concave dark hollowed interior bowl (y=3..4)
    vline(img, x0, 3, 7, leather[0])
    vline(img, x0 + 9, 3, 7, leather[0])

    # Row y=3: thick lit outer-left rim, dark inner-left bowl shadow, lit inner-right bowl
    px(img, x0 + 1, 3, leather[5])
    px(img, x0 + 2, 3, leather[4])
    px(img, x0 + 3, 3, leather[1])
    px(img, x0 + 4, 3, leather[1])
    px(img, x0 + 5, 3, leather[2])
    px(img, x0 + 6, 3, leather[2])
    px(img, x0 + 7, 3, leather[3])
    px(img, x0 + 8, 3, leather[3])

    # Row y=4: deeper cup hollow with inverted concave highlight on inner-right
    px(img, x0 + 1, 4, leather[5])
    px(img, x0 + 2, 4, leather[3])
    px(img, x0 + 3, 4, leather[1])
    px(img, x0 + 4, 4, leather[1])
    px(img, x0 + 5, 4, leather[2])
    px(img, x0 + 6, 4, leather[3])
    px(img, x0 + 7, 4, leather[4])
    px(img, x0 + 8, 4, leather[2])

    # Row y=5: thick padded front knee-bolster top rim
    px(img, x0 + 1, 5, leather[4])
    px(img, x0 + 2, 5, leather[6])
    px(img, x0 + 3, 5, leather[6])
    px(img, x0 + 4, 5, leather[5])
    px(img, x0 + 5, 5, leather[5])
    px(img, x0 + 6, 5, leather[4])
    px(img, x0 + 7, 5, leather[4])
    px(img, x0 + 8, 5, leather[2])

    # Row y=6..7: thick curved front leather face & saddle stitching
    hline(img, x0 + 1, x0 + 3, 6, leather[4])
    hline(img, x0 + 4, x0 + 6, 6, leather[3])
    hline(img, x0 + 7, x0 + 8, 6, leather[2])

    hline(img, x0 + 1, x0 + 2, 7, leather[3])
    hline(img, x0 + 3, x0 + 5, 7, leather[2])
    hline(img, x0 + 6, x0 + 8, 7, leather[1])
    px(img, x0 + 2, 7, leather[5])  # saddle stitch dot
    px(img, x0 + 5, 7, leather[4])  # saddle stitch dot

    # Row y=8: dark leather base outline & steel mounting rivets on oak deck
    hline(img, x0 + 1, x0 + 8, 8, leather[0])
    px(img, x0, 8, steel[1])
    px(img, x0 + 1, 8, steel[5])
    px(img, x0 + 8, 8, steel[3])
    px(img, x0 + 9, 8, steel[1])


def _draw_upturned_runner(img: Image.Image, rx: int) -> None:
    """Draws a 3/4 pale upturned sled runner projecting forward and curling up (rx..rx+5, y=8..13)."""
    runner = PAL["cream"]
    ink = PAL["ink"]

    # Contact shadow under runner base
    hline(img, rx + 2, rx + 5, 14, ink[0])
    px(img, rx + 1, 14, ink[1])
    px(img, rx + 6, 14, ink[1])

    # Forward skid emerging from under front edge of oak sled (y=12..13)
    hline(img, rx + 2, rx + 5, 13, runner[0])
    px(img, rx + 1, 12, runner[0])
    px(img, rx + 2, 12, runner[4])
    px(img, rx + 3, 12, runner[3])
    px(img, rx + 4, 12, runner[2])
    px(img, rx + 5, 12, runner[0])

    # Sweeping upward curve (y=11)
    px(img, rx, 11, runner[0])
    px(img, rx + 1, 11, runner[5])
    px(img, rx + 2, 11, runner[4])
    px(img, rx + 3, 11, runner[3])
    px(img, rx + 4, 11, runner[1])
    px(img, rx + 5, 11, runner[0])

    # Rising upturned prow (y=9..10)
    px(img, rx, 10, runner[0])
    px(img, rx + 1, 10, runner[6])
    px(img, rx + 2, 10, runner[5])
    px(img, rx + 3, 10, runner[2])
    px(img, rx + 4, 10, runner[0])

    px(img, rx, 9, runner[0])
    px(img, rx + 1, 9, runner[6])
    px(img, rx + 2, 9, runner[4])
    px(img, rx + 3, 9, runner[0])

    # Curled tip apex (y=8)
    hline(img, rx + 1, rx + 2, 8, runner[0])


def draw_delvers_kneeling_sled() -> Image.Image:
    """32x16 short oak sled with two thick leather knee cups side by side and pale upturned runners."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = PAL["ink"]
    oak = PAL["cedar"]
    runner = PAL["cream"]
    steel = PAL["steel"]

    # Contact shadow beneath sled deck
    hline(img, 5, 27, 12, ink[0])
    px(img, 4, 12, ink[1])
    px(img, 28, 12, ink[1])

    # Slight rear runner heel peek under left edge of sled for 3/4 depth continuity
    px(img, 2, 10, runner[0])
    px(img, 2, 11, runner[0])
    px(img, 3, 11, runner[3])
    px(img, 3, 12, runner[0])

    # --- Short Oak Sled Platform (x=3..28, y=3..11) ---
    # Top plane of oak deck (y=3..8)
    hline(img, 4, 27, 3, oak[0])
    vline(img, 3, 4, 10, oak[0])
    vline(img, 28, 4, 10, oak[0])

    rect(img, 4, 4, 15, 7, oak[4])
    rect(img, 16, 4, 27, 7, oak[3])
    hline(img, 4, 13, 4, oak[5])
    vline(img, 4, 4, 7, oak[5])

    # Oak plank slat seams on top plane
    vline(img, 15, 4, 8, oak[2])
    vline(img, 16, 4, 7, oak[4])
    px(img, 4, 6, oak[3])
    px(img, 27, 6, oak[2])

    # Front bevel edge of oak deck (y=8)
    hline(img, 4, 16, 8, oak[5])
    hline(img, 17, 27, 8, oak[4])

    # Front face of short oak sled showing plank thickness & iron hardware (y=9..11)
    hline(img, 4, 11, 9, oak[3])
    hline(img, 12, 20, 9, oak[2])
    hline(img, 21, 27, 9, oak[1])

    hline(img, 4, 10, 10, oak[2])
    hline(img, 11, 20, 10, oak[1])
    hline(img, 21, 27, 10, oak[1])

    # Plank joint grooves & steel corner brackets on front edge
    vline(img, 15, 9, 10, oak[1])
    px(img, 4, 9, steel[4])
    px(img, 4, 10, steel[2])
    px(img, 16, 9, steel[4])
    px(img, 27, 9, steel[3])
    px(img, 27, 10, steel[1])

    hline(img, 3, 28, 11, oak[0])

    # Cast shadows from knee cups onto oak top surface
    vline(img, 15, 4, 7, oak[1])
    vline(img, 27, 4, 7, oak[2])

    # --- Two Thick Leather Knee Cups Sitting Side by Side ---
    _draw_knee_cup(img, 5)   # Left knee cup (x=5..14, y=1..8)
    _draw_knee_cup(img, 17)  # Right knee cup (x=17..26, y=1..8)

    # --- Pale Upturned Runners Showing Beyond the Front Edge ---
    _draw_upturned_runner(img, 4)   # Left pale runner (x=4..9, y=8..13)
    _draw_upturned_runner(img, 19)  # Right pale runner (x=19..24, y=8..13)

    return img


def draw_basalt_boot_bath() -> Image.Image:
    """32x32 oversized basalt boot standing heel-down with water in open cuff & chipped square toe."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    basalt = PAL["kuro"]
    water = PAL["glass"]

    # --- Soft Opaque Contact Shadow Beneath Heel, Arch & Projecting Square Toe ---
    hline(img, 5, 12, 28, ink[0])
    px(img, 4, 28, ink[1])
    rect(img, 12, 26, 14, 28, ink[0])
    hline(img, 14, 25, 30, ink[0])
    px(img, 13, 30, ink[1])
    px(img, 26, 30, ink[1])
    px(img, 26, 29, ink[0])
    px(img, 27, 29, ink[1])

    # --- Boot Shaft & Grounded Heel Block (x=4..21, y=10..27) ---
    rect(img, 5, 10, 21, 18, basalt[0])
    rect(img, 6, 10, 20, 18, basalt[3])
    # Top-left cylindrical shaft shading
    rect(img, 6, 11, 8, 18, basalt[5])
    vline(img, 9, 11, 17, basalt[4])
    rect(img, 15, 11, 17, 17, basalt[2])
    rect(img, 18, 11, 20, 16, basalt[1])

    # Heel counter & flat heel-down sole block (x=4..12, y=18..27)
    vline(img, 4, 19, 23, basalt[0])
    vline(img, 5, 19, 23, basalt[5])
    rect(img, 6, 19, 10, 22, basalt[4])
    rect(img, 10, 19, 12, 22, basalt[3])

    # Heel sole welt & sturdy grounded heel block (x=5..12, y=23..27)
    vline(img, 5, 23, 27, basalt[0])
    vline(img, 12, 24, 27, basalt[0])
    hline(img, 6, 11, 23, basalt[1])  # heel welt groove
    rect(img, 6, 24, 8, 26, basalt[4])
    rect(img, 9, 24, 10, 26, basalt[3])
    vline(img, 11, 24, 26, basalt[2])
    hline(img, 5, 12, 27, basalt[0])  # flat grounded heel bottom

    # Sole arch undercut between heel (x=12) and forefoot sole (x=14)
    hline(img, 12, 13, 25, basalt[0])
    rect(img, 12, 19, 14, 24, basalt[3])

    # --- Vamp & Chipped Square Toe Projecting Forward (x=11..27, y=16..29) ---
    # Ankle flexion creases where shaft bends forward into vamp
    hline(img, 11, 18, 15, basalt[1])
    hline(img, 11, 17, 16, basalt[4])
    hline(img, 12, 19, 17, basalt[1])

    # Instep slope & broad flat top plane of square toe box (y=16..23)
    px(img, 22, 16, basalt[0])
    px(img, 23, 17, basalt[0])
    hline(img, 24, 25, 18, basalt[0])
    px(img, 26, 19, basalt[0])
    vline(img, 27, 20, 28, basalt[0])
    vline(img, 13, 25, 29, basalt[0])

    hline(img, 12, 21, 16, basalt[4])
    hline(img, 12, 16, 16, basalt[5])
    hline(img, 12, 22, 17, basalt[5])
    px(img, 21, 17, basalt[3])
    px(img, 22, 17, basalt[2])

    hline(img, 12, 23, 18, basalt[5])
    hline(img, 14, 18, 18, basalt[6])
    px(img, 23, 18, basalt[4])

    # Broad square toe top plane (x=13..26, y=19..22, ~7px deep top plane)
    rect(img, 13, 19, 22, 22, basalt[5])
    rect(img, 14, 19, 19, 21, basalt[6])
    rect(img, 23, 19, 25, 22, basalt[4])
    vline(img, 26, 20, 22, basalt[3])

    # Square toe horizontal front bevel ridge (y=23)
    hline(img, 14, 21, 23, basalt[6])
    hline(img, 22, 26, 23, basalt[5])

    # Square toe vertical front face (x=14..26, y=24..26)
    rect(img, 14, 24, 19, 26, basalt[3])
    rect(img, 20, 24, 24, 26, basalt[2])
    rect(img, 25, 24, 26, 26, basalt[1])

    # Thick forefoot basalt sole (x=13..27, y=27..29)
    hline(img, 14, 26, 27, basalt[1])  # sole welt seam
    hline(img, 14, 19, 28, basalt[4])
    hline(img, 20, 24, 28, basalt[2])
    px(img, 25, 28, basalt[0])
    hline(img, 13, 25, 29, basalt[0])

    # Carved vertical stone panel seam down shaft side
    vline(img, 10, 11, 19, basalt[2])
    vline(img, 11, 11, 18, basalt[4])

    # --- Prominent Chips on the Projecting Square Toe ---
    # Chip 1: Chunk broken out of front-left square toe edge (x=15..17, y=22..24)
    px(img, 15, 22, basalt[7])
    px(img, 16, 22, basalt[2])
    px(img, 15, 23, basalt[2])
    px(img, 16, 23, basalt[6])
    px(img, 17, 23, basalt[5])
    px(img, 16, 24, basalt[1])
    px(img, 17, 24, basalt[4])

    # Chip 2: Knocked-off front-right corner of square toe (x=24..27, y=22..24)
    px(img, 27, 22, TRANSPARENT)
    px(img, 26, 22, basalt[0])
    px(img, 25, 22, basalt[6])
    px(img, 26, 23, basalt[0])
    px(img, 25, 23, basalt[5])
    px(img, 24, 23, basalt[2])
    px(img, 25, 24, basalt[2])

    # Chip 3: Chipped bottom-right sole corner (x=26..27, y=28..29)
    px(img, 26, 28, basalt[0])
    px(img, 27, 28, TRANSPARENT)
    px(img, 26, 27, basalt[0])

    # --- Open Cuff Top Plane & Visible Bathwater (x=4..22, y=2..10) ---
    # Carved stone boot-pull lugs on sides of cuff
    vline(img, 4, 5, 7, basalt[0])
    vline(img, 5, 5, 7, basalt[6])
    px(img, 5, 4, basalt[0])
    px(img, 5, 8, basalt[0])

    vline(img, 22, 5, 7, basalt[0])
    vline(img, 21, 5, 7, basalt[2])
    px(img, 21, 4, basalt[0])
    px(img, 21, 8, basalt[0])

    # Elliptical open stone cuff rim (x=5..21, y=2..10)
    hline(img, 8, 18, 2, basalt[0])
    hline(img, 6, 7, 3, basalt[0])
    hline(img, 19, 20, 3, basalt[0])
    vline(img, 5, 4, 8, basalt[0])
    vline(img, 21, 4, 8, basalt[0])
    hline(img, 6, 7, 9, basalt[0])
    hline(img, 19, 20, 9, basalt[0])
    hline(img, 8, 18, 10, basalt[1])  # outer collar overhang shadow beneath cuff rim

    # Stone cuff top thickness around water pool
    hline(img, 8, 15, 3, basalt[6])
    hline(img, 16, 18, 3, basalt[4])
    px(img, 6, 4, basalt[6])
    px(img, 7, 4, basalt[5])
    px(img, 19, 4, basalt[4])
    px(img, 20, 4, basalt[6])  # tiny rim chip glint
    vline(img, 6, 5, 8, basalt[6])
    vline(img, 20, 5, 8, basalt[3])
    hline(img, 8, 15, 9, basalt[6])
    hline(img, 16, 18, 9, basalt[4])
    px(img, 7, 8, basalt[5])
    px(img, 19, 8, basalt[3])

    # Recessed wet dark basalt inner back rim (y=4)
    hline(img, 8, 18, 4, basalt[1])
    px(img, 7, 5, basalt[1])

    # Water visible inside open cuff (x=7..19, y=5..8)
    hline(img, 8, 13, 5, water[1])
    hline(img, 14, 18, 5, water[2])
    px(img, 19, 5, water[1])

    px(img, 7, 6, water[2])
    hline(img, 8, 10, 6, water[3])
    hline(img, 11, 12, 6, water[6])  # bright surface ripple highlight
    px(img, 13, 6, water[5])
    hline(img, 14, 17, 6, water[4])
    hline(img, 18, 19, 6, water[3])

    hline(img, 7, 9, 7, water[3])
    hline(img, 10, 13, 7, water[4])
    hline(img, 14, 15, 7, water[5])
    px(img, 16, 7, water[6])         # secondary water sparkle
    hline(img, 17, 19, 7, water[4])

    hline(img, 8, 11, 8, water[4])
    hline(img, 12, 16, 8, water[5])  # bright front meniscus against inner cuff wall
    hline(img, 17, 18, 8, water[3])

    return img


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-helmeted-rat-statue", (32, 32), draw_helmeted_rat_statue()),
        ("fa-delvers-kneeling-sled", (32, 16), draw_delvers_kneeling_sled()),
        ("fa-basalt-boot-bath", (32, 32), draw_basalt_boot_bath()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()