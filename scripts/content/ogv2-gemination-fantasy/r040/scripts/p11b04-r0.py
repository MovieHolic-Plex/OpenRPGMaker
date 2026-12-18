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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def in_disk(dx: int, dy: int, r: int) -> bool:
    ax, ay = abs(dx), abs(dy)
    if r == 8:
        return (
            (ay == 8 and ax <= 2)
            or (ay == 7 and ax <= 4)
            or (ay == 6 and ax <= 5)
            or (ay == 5 and ax <= 6)
            or (ay in (3, 4) and ax <= 7)
            or (ay <= 2 and ax <= 8)
        )
    if r == 7:
        return (
            (ay == 7 and ax <= 2)
            or (ay == 6 and ax <= 4)
            or (ay == 5 and ax <= 5)
            or (ay in (3, 4) and ax <= 6)
            or (ay <= 2 and ax <= 7)
        )
    if r == 6:
        return (
            (ay == 6 and ax <= 2)
            or (ay == 5 and ax <= 4)
            or (ay in (3, 4) and ax <= 5)
            or (ay <= 2 and ax <= 6)
        )
    if r == 5:
        return (
            (ay == 5 and ax <= 2)
            or (ay in (3, 4) and ax <= 4)
            or (ay <= 2 and ax <= 5)
        )
    return ax * ax + ay * ay <= r * r


def in_annulus(x: int, y: int, cx: int, cy: int) -> bool:
    dx, dy = x - cx, y - cy
    return in_disk(dx, dy, 8) and not in_disk(dx, dy, 5)


def draw_rainbow_ribbon_wheel() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def px(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            img.putpixel((x, y), col)

    def hline(x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            px(x, y, col)

    def vline(x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            px(x, y, col)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    green = PAL["green"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    pink = PAL["pink"]

    # 1. Soft two-tone opaque contact shadow on the ground (y=26..30)
    draw.rectangle([6, 26, 9, 27], fill=pavement[0])
    draw.rectangle([7, 26, 8, 27], fill=asphalt[0])
    draw.rectangle([22, 26, 25, 27], fill=pavement[0])
    draw.rectangle([23, 26, 24, 27], fill=asphalt[0])

    hline(2, 28, 29, pavement[0])
    hline(3, 27, 30, pavement[0])
    hline(3, 12, 29, asphalt[0])
    hline(14, 21, 29, asphalt[0])
    hline(24, 27, 29, asphalt[0])
    hline(5, 11, 30, asphalt[0])
    hline(15, 20, 30, asphalt[0])
    hline(13, 22, 28, pavement[0])

    # 2. Back legs & 3/4 side stretchers (receding in depth)
    # Back-left leg (x=7..8, y=22..26)
    vline(6, 22, 25, wood[0])
    vline(7, 22, 25, wood[3])
    vline(8, 22, 25, wood[2])
    vline(9, 22, 25, wood[0])
    hline(7, 8, 26, wood[0])

    # Back-right leg (x=23..24, y=22..26)
    vline(22, 22, 25, wood[0])
    vline(23, 22, 25, wood[3])
    vline(24, 22, 25, wood[1])
    vline(25, 22, 25, wood[0])
    hline(23, 24, 26, wood[0])

    # Left receding stretcher (connects front-left leg x=5 to back-left leg x=7)
    px(6, 24, wood[0])
    px(6, 25, wood[4])
    px(6, 26, wood[0])
    px(7, 23, wood[0])
    px(7, 24, wood[4])
    px(7, 25, wood[0])

    # Right receding stretcher (connects front-right leg x=25 to back-right leg x=23)
    px(24, 24, wood[0])
    px(24, 25, wood[3])
    px(24, 26, wood[0])
    px(23, 23, wood[0])
    px(23, 24, wood[3])
    px(23, 25, wood[0])

    # 3. Foot treadle pedal in 3/4 view (top plane y=25..27, front face y=28)
    hline(14, 20, 24, wood[0])
    for y_tr in range(25, 29):
        px(13, y_tr, wood[0])
        px(21, y_tr, wood[0])
    hline(14, 17, 25, cedar[5])
    hline(18, 20, 25, cedar[4])
    hline(14, 16, 26, cedar[4])
    hline(17, 20, 26, cedar[3])
    px(15, 26, wood[4])  # pedal groove detail
    px(17, 26, wood[4])
    hline(14, 17, 27, cedar[5])  # front-top bevel highlight
    hline(18, 20, 27, cedar[4])
    hline(14, 17, 28, wood[3])  # front vertical edge of pedal
    hline(18, 20, 28, wood[2])
    hline(14, 20, 29, wood[0])

    # Treadle hinge bar connecting left end of treadle toward left stretcher
    hline(11, 13, 26, wood[2])
    hline(11, 13, 27, wood[0])

    # Pitman connecting rod (below bench to treadle, and upper rod behind wheel)
    vline(19, 11, 16, wood[2])
    px(20, 11, wood[1])
    vline(18, 22, 25, wood[0])
    vline(19, 22, 25, cedar[4])
    vline(20, 22, 25, wood[2])
    vline(21, 22, 24, wood[0])
    px(19, 26, steel[5])  # steel pivot pin on treadle
    px(20, 26, steel[1])

    # Back wheel support maiden post (behind wheel spokes, x=22..23, y=9..16)
    vline(21, 12, 16, wood[1])
    vline(22, 9, 16, wood[3])
    vline(23, 9, 16, wood[2])
    vline(24, 10, 16, wood[0])

    # 4. Front legs (x=4..5 and x=25..26, y=22..28)
    # Front-left leg
    vline(3, 22, 28, wood[0])
    vline(4, 22, 28, cedar[4])
    px(4, 25, cedar[5])  # turned wood ring highlight
    px(4, 28, wood[4])
    vline(5, 22, 28, wood[3])
    px(5, 25, wood[4])
    px(5, 28, wood[2])
    vline(6, 22, 28, wood[0])
    hline(4, 5, 29, wood[0])

    # Front-right leg
    vline(24, 22, 28, wood[0])
    vline(25, 22, 28, wood[5])
    px(25, 25, cedar[4])
    px(25, 28, wood[3])
    vline(26, 22, 28, wood[2])
    px(26, 28, wood[1])
    vline(27, 22, 28, wood[0])
    hline(25, 26, 29, wood[0])

    # 5. Horizontal 3/4 wooden frame / bench (top plane y=17..19, front face y=20..21)
    hline(4, 26, 16, wood[0])  # back top outline
    vline(3, 17, 21, wood[0])  # left bench end outline
    vline(27, 17, 21, wood[0])  # right bench end outline

    # 3px-deep top wooden plane (y=17..19)
    hline(4, 14, 17, cedar[5])
    hline(15, 25, 17, darkwood[0])  # recessed wheel slot
    px(26, 17, cedar[3])

    hline(4, 8, 18, cedar[6])
    hline(9, 14, 18, cedar[5])
    hline(15, 25, 18, darkwood[1])  # recessed wheel slot
    px(26, 18, cedar[4])

    hline(4, 13, 19, cedar[6])  # bright top-front bevel edge
    hline(14, 22, 19, cedar[5])
    hline(23, 26, 19, cedar[4])

    # 2px-tall front vertical apron of bench (y=20..21)
    hline(4, 11, 20, wood[5])
    hline(12, 20, 20, wood[4])
    hline(21, 26, 20, wood[3])

    hline(4, 12, 21, wood[3])
    hline(13, 21, 21, wood[2])
    hline(22, 26, 21, wood[1])

    hline(4, 26, 22, wood[0])  # bottom outline of bench apron

    # 6. Taut drive band cords linking spindle whorl (x=13) to big wheel
    # Upper cord
    px(13, 5, cream[0])
    px(13, 6, cream[3])
    px(14, 5, cream[5])
    px(14, 6, cream[1])
    px(15, 4, cream[5])
    px(16, 3, cream[4])
    px(17, 2, cream[3])
    # Lower cord
    px(13, 13, cream[2])
    px(14, 14, cream[4])
    px(13, 14, cream[0])

    # 7. Big spoked wooden wheel in 3/4 view (extruded from cy_back=9 to cy_front=11, cx=22)
    cx = 22
    cy_back = 9
    cy_mid = 10
    cy_front = 11

    wheel_union: set[tuple[int, int]] = set()
    for y in range(0, 32):
        for x in range(0, 32):
            if (
                in_annulus(x, y, cx, cy_back)
                or in_annulus(x, y, cx, cy_mid)
                or in_annulus(x, y, cx, cy_front)
            ):
                wheel_union.add((x, y))

    def is_open_hole(x: int, y: int) -> bool:
        return (x, y) not in wheel_union and (
            in_disk(x - cx, y - cy_front, 5)
            or in_disk(x - cx, y - cy_mid, 5)
            or in_disk(x - cx, y - cy_back, 5)
        )

    def is_outside_wheel(x: int, y: int) -> bool:
        return (x, y) not in wheel_union and not is_open_hole(x, y)

    for (x, y) in sorted(wheel_union):
        dx = x - cx
        dy_f = y - cy_front
        in_front = in_annulus(x, y, cx, cy_front)

        touches_ext = any(
            is_outside_wheel(nx, ny)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        touches_hole = any(
            is_open_hole(nx, ny)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )

        if touches_ext:
            # Continuous self-colored dark wood silhouette outline
            if dy_f >= 7 and y == 19:
                px(x, y, wood[0])
            else:
                px(x, y, wood[0])
        elif not in_front:
            if y < cy_front:
                # 3/4 top exterior curved surface of the wooden wheel hoop
                if dx <= -3:
                    px(x, y, cedar[6])
                elif dx <= 2:
                    px(x, y, cedar[5])
                elif dx <= 5:
                    px(x, y, cedar[4])
                else:
                    px(x, y, wood[5])
            else:
                # Inner lower hoop's 3/4 top surface seen through the open wheel
                if touches_hole or (x, y - 1) not in wheel_union:
                    px(x, y, wood[1])
                else:
                    px(x, y, wood[4] if dx <= 0 else wood[3])
        else:
            # Front circular face of the wheel rim
            if not in_disk(dx, dy_f, 7):
                # Front-top bevel crease separating top plane from front face
                if dx <= -2:
                    px(x, y, cedar[5])
                elif dx <= 2:
                    px(x, y, cedar[4])
                else:
                    px(x, y, wood[4])
            elif not in_disk(dx, dy_f, 6):
                # Main front wood face shaded from top-left to bottom-right
                if dx + dy_f <= -4:
                    px(x, y, cedar[5])
                elif dx + dy_f <= 0:
                    px(x, y, cedar[4])
                elif dx + dy_f <= 4:
                    px(x, y, wood[5])
                elif dx + dy_f <= 8:
                    px(x, y, wood[4])
                else:
                    px(x, y, wood[3])
            else:
                # Inner rim bevel outline
                if dx + dy_f >= 3:
                    px(x, y, wood[0])
                else:
                    px(x, y, wood[1])

    # 8 wooden spokes inside open interior of front wheel (cx=22, cy_front=11)
    # Up spoke
    for y_s, c_s in ((6, wood[3]), (7, cedar[4]), (8, cedar[5]), (9, cedar[5])):
        px(22, y_s, c_s)
    # Down spoke
    for y_s, c_s in ((13, wood[5]), (14, wood[5]), (15, cedar[4]), (16, wood[3])):
        px(22, y_s, c_s)
    # Left spoke
    for x_s, c_s in ((17, wood[3]), (18, cedar[4]), (19, cedar[5]), (20, cedar[5])):
        px(x_s, 11, c_s)
    # Right spoke
    for x_s, c_s in ((24, wood[4]), (25, wood[4]), (26, wood[3]), (27, wood[2])):
        px(x_s, 11, c_s)
    # Up-Left spoke
    px(18, 7, wood[4])
    px(19, 8, cedar[5])
    px(20, 9, cedar[5])
    # Up-Right spoke
    px(26, 7, wood[3])
    px(25, 8, wood[5])
    px(24, 9, cedar[4])
    # Down-Left spoke
    px(18, 15, wood[3])
    px(19, 14, cedar[4])
    px(20, 13, wood[5])
    # Down-Right spoke
    px(26, 15, wood[2])
    px(25, 14, wood[4])
    px(24, 13, wood[4])

    # Central 3/4 wooden hub + steel axle pin
    px(21, 9, wood[1])
    px(22, 9, cedar[5])  # 3/4 top cap of hub
    px(23, 9, wood[2])
    px(21, 10, cedar[6])
    px(22, 10, cedar[5])
    px(23, 10, wood[4])
    px(21, 11, cedar[4])
    px(22, 11, steel[6])  # bright steel axle pin
    px(23, 11, wood[3])
    px(21, 12, wood[3])
    px(22, 12, steel[2])
    px(23, 12, wood[1])

    # Small wooden chock / bearing bracket anchoring right bench slot
    px(21, 18, wood[2])
    px(23, 18, wood[1])

    # 8. Spindle uprights (maidens), steel spindle spike & pulley whorl (left half)
    # Left maiden upright (x=3..5, y=8..18)
    hline(4, 5, 8, wood[0])
    px(3, 9, wood[0])
    px(4, 9, cedar[6])  # 3/4 post top cap
    px(5, 9, cedar[4])
    vline(3, 10, 17, wood[0])
    vline(4, 10, 18, cedar[4])
    vline(5, 10, 18, wood[3])

    # Protruding steel spindle tip on far left (x=1..3, y=9..11)
    px(1, 10, steel[0])
    px(2, 9, steel[1])
    px(2, 10, steel[6])
    px(2, 11, steel[0])
    px(3, 9, steel[0])
    px(3, 10, steel[4])
    px(3, 11, steel[0])

    # Right maiden upright & grooved pulley whorl (x=12..13, y=7..18)
    px(12, 8, wood[0])
    px(13, 7, wood[0])
    px(13, 8, cedar[5])  # pulley whorl top
    px(12, 9, cedar[5])  # 3/4 post top cap
    px(13, 9, cedar[4])
    vline(12, 10, 18, cedar[4])
    vline(13, 10, 17, wood[3])
    px(13, 11, wood[2])
    px(13, 12, wood[4])
    px(14, 8, wood[0])
    px(14, 12, wood[0])

    # 9. Plump wound rainbow-ribbon bobbin on spindle (x=5..11, y=6..13)
    bobbin_ramps = [
        (5, red, True),
        (6, orange, False),
        (7, yellow, False),
        (8, green, False),
        (9, blue, False),
        (10, navy, False),
        (11, pink, True),
    ]
    for idx, (bx, ramp, is_end) in enumerate(bobbin_ramps):
        if is_end:
            px(bx, 7, ramp[0])
            px(bx, 8, ramp[4])
            px(bx, 9, ramp[5])
            px(bx, 10, ramp[3])
            px(bx, 11, ramp[2])
            px(bx, 12, ramp[0])
        else:
            px(bx, 6, ramp[0])  # dark self-outline at top
            # Stagger specular highlight slightly for wound spiral ribbon texture
            if idx % 2 == 1:
                px(bx, 7, ramp[5])
                px(bx, 8, ramp[4])
            else:
                px(bx, 7, ramp[4])
                px(bx, 8, ramp[5])
            px(bx, 9, ramp[4])
            px(bx, 10, ramp[3])
            px(bx, 11, ramp[2])
            px(bx, 12, ramp[1])
            px(bx, 13, ramp[0])

    # 10. Trailing rainbow ribbons draping over the 3/4 bench and curling on the floor
    # Vertical/draped section from spindle (y=13..16), across 3/4 bench top (y=17..19),
    # and down bench front apron (y=20..23)
    drape_cols = [
        (6, red),
        (7, orange),
        (8, yellow),
        (9, green),
        (10, blue),
        (11, pink),
    ]
    for dx_i, (rx, ramp) in enumerate(drape_cols):
        # Upper drop from bobbin to bench back
        px(rx, 13, ramp[2])
        px(rx, 14, ramp[3])
        px(rx, 15, ramp[3])
        px(rx, 16, ramp[2])
        # Across flat 3/4 bench top plane (bright top-lit plane!)
        px(rx, 17, ramp[4])
        px(rx, 18, ramp[5])
        px(rx, 19, ramp[5] if dx_i < 4 else ramp[4])
        # Bending down over front face of bench (shaded vertical plane)
        px(rx, 20, ramp[3])
        px(rx, 21, ramp[3])
        px(rx, 22, ramp[2])
        px(rx, 23, ramp[2])

    # Self-outlines along left & right outer edges of the ribbon cascade (y=13..23)
    vline(5, 14, 16, red[0])
    vline(5, 17, 19, red[1])
    vline(5, 20, 23, red[0])
    vline(12, 19, 23, pink[0])

    # Fanned, curling rainbow ribbon tails pooled flat on the 3/4 floor (y=24..30)
    # Tail A: Pink & Navy/Blue ribbon curl on right-front of cascade (x=10..12, y=23..27)
    px(11, 24, pink[4])
    px(12, 24, pink[4])
    px(13, 24, pink[0])
    px(11, 25, pink[5])
    px(12, 25, pink[3])
    px(13, 25, pink[0])
    px(11, 26, pink[0])
    px(12, 26, pink[0])

    px(10, 24, blue[4])
    px(10, 25, blue[5])
    px(11, 25, navy[4])
    px(10, 26, navy[3])
    px(11, 26, navy[2])
    px(12, 26, navy[0])
    px(10, 27, navy[0])
    px(11, 27, navy[0])

    # Tail B: Green ribbon loop curling forward (x=8..10, y=24..29)
    px(9, 24, green[3])
    px(9, 25, green[4])
    px(8, 25, green[3])
    px(8, 26, green[4])
    px(9, 26, green[5])
    px(10, 26, green[3])
    px(11, 26, green[0])
    px(8, 27, green[5])
    px(9, 27, green[4])
    px(10, 27, green[2])
    px(11, 27, green[0])
    px(8, 28, green[2])
    px(9, 28, green[3])
    px(10, 28, green[0])
    px(8, 29, green[0])
    px(9, 29, green[0])

    # Tail C: Sunny Yellow & Orange broad ribbon fold in foreground (x=5..8, y=24..30)
    px(7, 24, orange[3])
    px(8, 24, yellow[3])
    px(6, 25, orange[3])
    px(7, 25, orange[4])
    px(8, 25, yellow[4])
    px(6, 26, orange[4])
    px(7, 26, yellow[5])
    px(5, 27, orange[4])
    px(6, 27, orange[5])
    px(7, 27, yellow[5])
    px(5, 28, orange[5])
    px(6, 28, yellow[5])
    px(7, 28, yellow[4])
    px(8, 28, yellow[2])
    px(4, 29, orange[0])
    px(5, 29, orange[3])
    px(6, 29, yellow[3])
    px(7, 29, yellow[2])
    px(8, 29, yellow[0])
    px(5, 30, orange[0])
    px(6, 30, yellow[0])
    px(7, 30, yellow[0])

    # Tail D: Broad Red ribbon sweeping left across floor in front of front-left leg (x=1..6, y=24..29)
    px(6, 24, red[3])
    px(5, 24, red[0])
    px(5, 25, red[2])
    px(4, 26, red[0])
    px(5, 26, red[4])
    px(2, 26, red[0])
    px(3, 26, red[0])
    px(1, 27, red[0])
    px(2, 27, red[5])  # upturned ribbon curl highlight
    px(3, 27, red[4])
    px(4, 27, red[5])
    px(5, 27, red[3])
    px(1, 28, red[0])
    px(2, 28, red[3])
    px(3, 28, red[5])
    px(4, 28, red[4])
    px(2, 29, red[0])
    px(3, 29, red[0])
    px(4, 29, red[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_rainbow_ribbon_wheel()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-rainbow-ribbon-wheel.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()