import os
import sys
from PIL import Image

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_dwarven_boulder_armchair():
    """
    32x32 3/4 top-down armchair carved from rough grey rock, seen from the front
    at a slight front-left angle: tall narrow craggy backrest, two wide blocky
    projecting stone armrests/legs, open arched leg gap under the front seat
    rail, and a plush red cushion lying flat on the seat between the arms.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rock = PAL["ibushi"]
    red = PAL["red"]
    shd = PAL["kuro"]

    # 1. Soft opaque contact shadow under the legs and arched seat gap
    hline(img, 3, 10, 28, shd[1])
    hline(img, 4, 9, 28, shd[0])
    hline(img, 10, 20, 26, shd[0])
    hline(img, 11, 19, 27, shd[1])
    hline(img, 20, 28, 28, shd[1])
    hline(img, 21, 27, 29, shd[1])
    hline(img, 22, 26, 29, shd[0])

    # 2. Tall carved boulder backrest (narrower than armrests so arms jut out)
    # Irregular craggy rock outline & fill (x=7..25, y=2..16)
    hline(img, 11, 19, 2, rock[0])
    hline(img, 9, 22, 3, rock[0])
    hline(img, 8, 24, 4, rock[0])
    rect(img, 8, 5, 25, 15, rock[0])
    vline(img, 7, 6, 10, rock[0])

    # Top plane of backrest (y=3..6): 3/4 top rock thickness lit from top-left
    hline(img, 11, 19, 3, rock[6])
    hline(img, 20, 21, 3, rock[5])
    hline(img, 9, 17, 4, rock[6])
    hline(img, 18, 22, 4, rock[5])
    px(img, 23, 4, rock[4])
    hline(img, 8, 15, 5, rock[5])
    hline(img, 16, 21, 5, rock[4])
    hline(img, 22, 23, 5, rock[3])
    # Chiseled top-front lip of backrest (y=6)
    hline(img, 8, 14, 6, rock[6])
    hline(img, 15, 20, 6, rock[5])
    px(img, 21, 6, rock[4])

    # Front face of backrest (x=8..21, y=7..15)
    rect(img, 8, 7, 21, 15, rock[3])
    rect(img, 8, 7, 16, 11, rock[4])
    hline(img, 8, 12, 7, rock[5])
    vline(img, 8, 7, 10, rock[5])
    # Rough rock facets & natural boulder chisel lines (no slots or doors)
    px(img, 13, 8, rock[3])
    px(img, 14, 8, rock[2])
    px(img, 15, 9, rock[2])
    px(img, 14, 9, rock[5])
    px(img, 15, 10, rock[4])
    px(img, 18, 8, rock[2])
    px(img, 19, 9, rock[2])
    px(img, 18, 9, rock[4])
    px(img, 11, 12, rock[2])
    px(img, 12, 12, rock[2])
    px(img, 11, 13, rock[4])
    # Subtle ambient shading right behind the cushion
    hline(img, 10, 20, 14, rock[2])
    hline(img, 10, 20, 15, rock[1])

    # Receding right side plane of backrest (x=22..24, y=5..12) for angled view
    rect(img, 22, 6, 24, 12, rock[2])
    vline(img, 24, 6, 12, rock[1])
    hline(img, 22, 24, 11, rock[1])

    # 3. Carved stone seat apron / bridge underneath cushion (x=10..20, y=22..25)
    rect(img, 10, 22, 20, 25, rock[0])
    hline(img, 11, 19, 23, rock[1])
    hline(img, 11, 15, 24, rock[3])
    hline(img, 16, 19, 24, rock[2])
    px(img, 13, 24, rock[4])
    # Slight upward arch in center bottom of seat rail (y=25)
    hline(img, 13, 17, 25, shd[0])
    hline(img, 13, 17, 24, rock[0])
    hline(img, 13, 15, 23, rock[2])
    hline(img, 16, 17, 23, rock[1])

    # 4. Left blocky stone armrest & front-left leg (x=2..10, y=10..27)
    hline(img, 4, 9, 10, rock[0])
    rect(img, 3, 11, 10, 13, rock[0])
    rect(img, 2, 14, 10, 26, rock[0])
    hline(img, 3, 9, 27, rock[0])

    # Left armrest 3/4 top plane (y=11..17)
    rect(img, 4, 11, 9, 16, rock[5])
    rect(img, 3, 14, 8, 16, rock[5])
    hline(img, 4, 8, 11, rock[6])
    hline(img, 4, 7, 12, rock[6])
    px(img, 3, 14, rock[6])
    px(img, 3, 15, rock[6])
    # Rough boulder facet on left armrest top
    px(img, 7, 13, rock[4])
    px(img, 8, 13, rock[4])
    px(img, 8, 14, rock[3])
    rect(img, 6, 15, 9, 16, rock[4])
    # Chiseled front bevel of left armrest top (y=17)
    hline(img, 3, 7, 17, rock[6])
    hline(img, 8, 9, 17, rock[5])
    # Inner right wall of left armrest dropping to seat
    vline(img, 10, 11, 15, rock[1])

    # Left armrest blocky front leg face (x=3..9, y=18..26)
    rect(img, 3, 18, 9, 26, rock[3])
    rect(img, 3, 18, 5, 23, rock[4])
    vline(img, 3, 18, 21, rock[5])
    vline(img, 8, 19, 26, rock[2])
    vline(img, 9, 18, 26, rock[1])
    hline(img, 4, 8, 26, rock[2])
    px(img, 9, 26, rock[1])
    # Craggy stone chisel texture on left leg
    px(img, 5, 21, rock[2])
    px(img, 6, 21, rock[2])
    px(img, 5, 22, rock[4])
    px(img, 7, 24, rock[1])

    # 5. Red cushion lying flat on the seat between the two armrests (x=10..20, y=15..22)
    rect(img, 10, 15, 20, 22, red[0])
    # Plush cushion top plane (y=16..19)
    rect(img, 11, 16, 19, 19, red[3])
    rect(img, 11, 16, 16, 18, red[4])
    hline(img, 12, 15, 16, red[5])
    hline(img, 12, 14, 17, red[5])
    # Center upholstery tuft / crease so it reads as a soft pillow
    px(img, 15, 18, red[2])
    px(img, 16, 18, red[1])
    px(img, 15, 19, red[4])
    # Tucked cushion shading along back-right & right armrest
    hline(img, 17, 19, 16, red[2])
    vline(img, 19, 16, 19, red[2])
    px(img, 19, 19, red[1])
    # Rounded front bolster thickness of cushion (y=20..21)
    hline(img, 11, 15, 20, red[3])
    hline(img, 16, 19, 20, red[2])
    hline(img, 11, 13, 21, red[2])
    hline(img, 14, 19, 21, red[1])

    # 6. Right blocky stone armrest & front-right leg + receding right side (x=20..29, y=11..28)
    hline(img, 21, 26, 11, rock[0])
    rect(img, 20, 12, 28, 15, rock[0])
    rect(img, 20, 16, 29, 24, rock[0])
    rect(img, 20, 25, 28, 25, rock[0])
    rect(img, 20, 26, 27, 27, rock[0])
    hline(img, 21, 26, 28, rock[0])

    # Right armrest 3/4 top plane (x=21..27, y=12..18)
    rect(img, 21, 12, 26, 17, rock[5])
    hline(img, 21, 24, 12, rock[6])
    hline(img, 21, 23, 13, rock[6])
    vline(img, 21, 12, 15, rock[6])
    rect(img, 25, 13, 27, 17, rock[4])
    px(img, 23, 15, rock[4])
    px(img, 24, 15, rock[3])
    px(img, 24, 16, rock[5])
    # Front lip of right armrest top (y=18)
    hline(img, 21, 24, 18, rock[5])
    px(img, 25, 18, rock[4])

    # Right armrest blocky front leg face (x=21..25, y=19..27)
    rect(img, 21, 19, 25, 27, rock[3])
    rect(img, 21, 19, 22, 22, rock[4])
    vline(img, 24, 19, 27, rock[2])
    vline(img, 25, 19, 27, rock[2])
    hline(img, 21, 25, 27, rock[2])
    px(img, 25, 27, rock[1])
    # Craggy stone facet on right leg
    px(img, 22, 23, rock[2])
    px(img, 23, 23, rock[2])
    px(img, 22, 24, rock[4])

    # Receding outer right side plane of right armrest (x=26..28, y=14..26)
    vline(img, 26, 18, 26, rock[2])
    vline(img, 27, 15, 25, rock[1])
    vline(img, 28, 16, 24, rock[1])
    px(img, 26, 18, rock[3])
    px(img, 26, 26, rock[1])

    return img


def draw_dwarven_iron_club_rack():
    """
    32x32 3/4 top-down wooden rack holding three plain wooden clubs upright,
    handles down, each club having a smooth thick rounded upper barrel tapering
    into a narrow lower handle with zero studs or dots.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    club = PAL["cedar"]
    shd = PAL["kuro"]

    # 1. Soft opaque contact shadow under the rack base and end posts
    hline(img, 1, 30, 30, shd[1])
    hline(img, 2, 5, 30, shd[0])
    hline(img, 26, 29, 30, shd[0])
    hline(img, 6, 25, 29, shd[0])

    # 2. Back rim of the slotted horizontal wooden shelf (y=12..14, x=5..26)
    hline(img, 5, 26, 12, wood[0])
    hline(img, 5, 15, 13, wood[5])
    hline(img, 16, 26, 13, wood[4])
    hline(img, 5, 15, 14, wood[4])
    hline(img, 16, 26, 14, wood[3])

    # 3. Bottom wooden base platform in 3/4 view (x=5..26, y=21..28)
    hline(img, 5, 26, 21, wood[0])
    # Top deck surface of base board (y=22..25) where club handles rest
    rect(img, 5, 22, 16, 24, wood[5])
    rect(img, 17, 22, 26, 24, wood[4])
    hline(img, 6, 25, 22, wood[4])
    hline(img, 11, 15, 23, wood[4])
    hline(img, 19, 24, 23, wood[3])
    # Bright top-front bevel edge of base plank (y=25)
    hline(img, 5, 15, 25, wood[6])
    hline(img, 16, 26, 25, wood[5])
    # Cast shadows of the 3 handles onto the wooden base deck
    for c0 in (6, 13, 20):
        px(img, c0 + 4, 23, wood[2])
        px(img, c0 + 4, 24, wood[1])
        px(img, c0 + 5, 24, wood[2])
    # Front face of base plank (y=26..27) and bottom outline (y=28)
    hline(img, 5, 16, 26, wood[3])
    hline(img, 17, 26, 26, wood[2])
    hline(img, 5, 14, 27, wood[2])
    hline(img, 15, 26, 27, wood[1])
    hline(img, 5, 26, 28, wood[0])

    # 4. Three plain smooth wooden clubs upright, handles down (c0 = 6, 13, 20)
    # Completely smooth cylindrical shading; zero studs, knots, or dots.
    for c0 in (6, 13, 20):
        # Smooth rounded top dome (y=3..5, width 4 -> 6)
        hline(img, c0 + 1, c0 + 4, 3, club[0])

        px(img, c0, 4, club[0])
        px(img, c0 + 1, 4, club[6])
        px(img, c0 + 2, 4, club[6])
        px(img, c0 + 3, 4, club[5])
        px(img, c0 + 4, 4, club[4])
        px(img, c0 + 5, 4, club[0])

        px(img, c0, 5, club[0])
        px(img, c0 + 1, 5, club[6])
        px(img, c0 + 2, 5, club[5])
        px(img, c0 + 3, 5, club[4])
        px(img, c0 + 4, 5, club[3])
        px(img, c0 + 5, 5, club[0])

        # Smooth thick cylindrical club barrel (y=6..9, width 6)
        for y in range(6, 10):
            px(img, c0, y, club[0])
            px(img, c0 + 1, y, club[5])
            px(img, c0 + 2, y, club[4])
            px(img, c0 + 3, y, club[3])
            px(img, c0 + 4, y, club[2])
            px(img, c0 + 5, y, club[0])

        # Lower barrel curve tapering smoothly into handle neck (y=10..11)
        px(img, c0, 10, club[0])
        px(img, c0 + 1, 10, club[5])
        px(img, c0 + 2, 10, club[4])
        px(img, c0 + 3, 10, club[3])
        px(img, c0 + 4, 10, club[1])
        px(img, c0 + 5, 10, club[0])

        px(img, c0, 11, club[0])
        px(img, c0 + 1, 11, club[4])
        px(img, c0 + 2, 11, club[3])
        px(img, c0 + 3, 11, club[2])
        px(img, c0 + 4, 11, club[1])
        px(img, c0 + 5, 11, club[0])

        # Tapered handle going straight down into rack & resting on base (y=12..24)
        for y in range(12, 23):
            px(img, c0 + 1, y, club[0])
            px(img, c0 + 2, y, club[4])
            px(img, c0 + 3, y, club[2])
            px(img, c0 + 4, y, club[0])

        # Handle bottom tip resting on the 3/4 wooden base plank (y=23..24)
        px(img, c0 + 1, 23, club[0])
        px(img, c0 + 2, 23, club[3])
        px(img, c0 + 3, 23, club[1])
        px(img, c0 + 4, 23, club[0])
        px(img, c0 + 2, 24, club[0])
        px(img, c0 + 3, 24, club[0])

    # 5. Slotted wooden rack mid-rail / front retaining crossbar (y=15..18, x=5..26)
    # Shelf shadows next to each club neck on the 3/4 rail top (y=13..14)
    for sx in (11, 18, 25):
        px(img, sx, 13, wood[3])
        px(img, sx, 14, wood[2])

    # Slot collar & top-front edge of crossbar (y=15)
    hline(img, 5, 15, 15, wood[6])
    hline(img, 16, 26, 15, wood[5])
    for c0 in (6, 13, 20):
        hline(img, c0 + 1, c0 + 4, 15, wood[0])
        # Cast shadow on handle directly underneath the crossbar (y=19)
        px(img, c0 + 2, 19, club[2])
        px(img, c0 + 3, 19, club[1])

    # Front face of horizontal retaining bar (y=16..18)
    hline(img, 5, 15, 16, wood[5])
    hline(img, 16, 26, 16, wood[4])
    hline(img, 5, 15, 17, wood[3])
    hline(img, 16, 26, 17, wood[2])
    hline(img, 5, 26, 18, wood[0])

    # 6. Sturdy left & right wooden upright end posts in 3/4 perspective
    # Left post (x=1..5, y=10..29)
    rect(img, 1, 10, 5, 29, wood[0])
    # Left post 3/4 top cap (y=11..14)
    rect(img, 2, 11, 4, 13, wood[5])
    hline(img, 2, 3, 11, wood[6])
    px(img, 2, 12, wood[6])
    hline(img, 2, 4, 14, wood[6])
    # Left post front timber face (y=15..28)
    vline(img, 2, 15, 24, wood[5])
    vline(img, 2, 25, 28, wood[4])
    vline(img, 3, 15, 22, wood[4])
    vline(img, 3, 23, 28, wood[3])
    vline(img, 4, 15, 20, wood[3])
    vline(img, 4, 21, 28, wood[2])
    # Clean carpentry mortise seams where rails join left post
    vline(img, 5, 13, 17, wood[1])
    vline(img, 5, 22, 27, wood[1])

    # Right post (x=26..30, y=10..29)
    rect(img, 26, 10, 30, 29, wood[0])
    # Right post 3/4 top cap (y=11..14)
    rect(img, 27, 11, 29, 13, wood[4])
    hline(img, 27, 28, 11, wood[5])
    px(img, 27, 12, wood[5])
    hline(img, 27, 28, 14, wood[5])
    px(img, 29, 14, wood[4])
    # Right post front timber face (y=15..28), shaded slightly darker on right
    vline(img, 27, 15, 22, wood[4])
    vline(img, 27, 23, 28, wood[3])
    vline(img, 28, 15, 20, wood[3])
    vline(img, 28, 21, 28, wood[2])
    vline(img, 29, 15, 19, wood[2])
    vline(img, 29, 20, 28, wood[1])
    # Clean carpentry mortise seams where rails join right post
    vline(img, 26, 13, 17, wood[1])
    vline(img, 26, 22, 27, wood[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-boulder-armchair": (draw_dwarven_boulder_armchair(), (32, 32)),
        "fa-dwarven-iron-club-rack": (draw_dwarven_iron_club_rack(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()