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
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            pset(img, x, y, color)


def draw_wheel_10x10(img: Image.Image, ox: int, oy: int, is_far: bool = False) -> None:
    """Draws a chunky 10x10 iron-tired wooden trolley wheel in 3/4 view."""
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]

    row_spans = [
        (2, 7),  # dy=0
        (1, 8),  # dy=1
        (0, 9),  # dy=2
        (0, 9),  # dy=3
        (0, 9),  # dy=4
        (0, 9),  # dy=5
        (0, 9),  # dy=6
        (0, 9),  # dy=7
        (1, 8),  # dy=8
        (2, 7),  # dy=9
    ]

    # 1px 3/4 rear tire thickness peeking on upper-right edge
    for dy, (sx, ex) in enumerate(row_spans):
        if dy <= 5:
            pset(img, ox + ex + 1 if dy in (2, 3, 4) else ox + ex, oy + dy - (1 if dy == 0 else 0), kuro[0])

    for dy, (sx, ex) in enumerate(row_spans):
        for dx in range(sx, ex + 1):
            x, y = ox + dx, oy + dy
            on_edge = (dy in (0, 9)) or (dx == sx) or (dx == ex) or (dy in (1, 8) and dx in (sx + 1, ex - 1))
            if on_edge:
                if dy == 0 and 3 <= dx <= 5:
                    col = kuro[3] if not is_far else kuro[2]
                elif dx == sx and 2 <= dy <= 5:
                    col = kuro[3] if not is_far else kuro[2]
                else:
                    col = kuro[0]
                pset(img, x, y, col)
            else:
                # Inner tire ring vs wooden wheel & spokes
                dist = math.hypot(dx - 4.5, dy - 4.5)
                if dist >= 3.3:
                    col = steel[3] if (dx + dy < 8 and not is_far) else kuro[2]
                else:
                    # Wooden felloe and cross spokes
                    on_spoke = (dx in (4, 5)) or (dy in (4, 5))
                    if on_spoke:
                        if is_far:
                            col = wood[3] if dx + dy < 9 else wood[2]
                        else:
                            col = cedar[4] if dx + dy < 9 else wood[3]
                    else:
                        col = wood[1] if not is_far else wood[0]
                pset(img, x, y, col)

    # Outer outline pass so wheel boundary stays crisp
    for dy, (sx, ex) in enumerate(row_spans):
        pset(img, ox + sx, oy + dy, kuro[0])
        pset(img, ox + ex, oy + dy, kuro[0])
    hline(img, ox + 2, ox + 7, oy + 0, kuro[0])
    hline(img, ox + 2, ox + 7, oy + 9, kuro[0])
    # Top-left tire sheen just inside outline
    if not is_far:
        hline(img, ox + 3, ox + 6, oy + 1, steel[4])
        vline(img, ox + 1, oy + 3, oy + 5, steel[3])
        # Center iron axle hubcap
        pset(img, ox + 4, oy + 4, steel[5])
        pset(img, ox + 5, oy + 4, steel[3])
        pset(img, ox + 4, oy + 5, steel[2])
        pset(img, ox + 5, oy + 5, kuro[1])
    else:
        hline(img, ox + 3, ox + 6, oy + 1, kuro[3])
        pset(img, ox + 4, oy + 4, steel[3])


def make_plum_pudding_cart() -> Image.Image:
    """48x32: Squat two-wheeled trolley carrying a glazed dark plum pudding with broad rear wooden handle."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    white = PAL["white"]
    stone = PAL["stone"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on ground
    hline(img, 5, 34, 30, pavement[0])
    hline(img, 4, 35, 29, pavement[0])
    hline(img, 6, 33, 29, asphalt[0])
    hline(img, 7, 32, 28, asphalt[0])

    # 2. Far wheel (peeking above/front-left of the squat trolley bed)
    draw_wheel_10x10(img, 3, 10, is_far=True)

    # 3. Rear handle strut (behind trolley bed corner)
    for i in range(11):
        x = 31 + i
        y_top = 14 - (i * 4) // 10
        pset(img, x, y_top, wood[0])
        pset(img, x, y_top + 1, cedar[4] if i < 8 else cedar[5])
        pset(img, x, y_top + 2, wood[4])
        pset(img, x, y_top + 3, wood[0])

    # 4. Rear squat wooden support leg (right-under trolley bed)
    fill_rect(img, 27, 25, 31, 29, wood[0])
    vline(img, 28, 25, 28, wood[4])
    vline(img, 29, 25, 28, wood[3])
    vline(img, 30, 25, 28, wood[2])
    hline(img, 28, 30, 25, wood[1])

    # 5. Squat wooden trolley bed (3/4 top plane y=14..21 + front apron y=21..25)
    fill_rect(img, 5, 14, 32, 25, wood[0])
    # Top raised tray rim
    hline(img, 6, 31, 15, cedar[4])
    vline(img, 6, 15, 20, cedar[5])
    vline(img, 31, 15, 20, wood[4])
    # Recessed wooden plank deck
    fill_rect(img, 7, 16, 30, 20, wood[5])
    hline(img, 7, 30, 17, cedar[4])
    hline(img, 7, 30, 18, wood[3])  # plank seam
    hline(img, 7, 30, 20, wood[4])
    # Platter contact shadow on deck
    hline(img, 9, 29, 19, wood[2])
    hline(img, 10, 28, 20, wood[1])

    # Front rail & sturdy wooden side apron
    hline(img, 6, 23, 21, cedar[5])
    hline(img, 24, 31, 21, cedar[4])
    for y in range(22, 25):
        for x in range(6, 32):
            if x < 15:
                col = wood[4]
            elif x < 26:
                col = wood[3]
            else:
                col = wood[2]
            if y == 23 and x % 7 == 0:
                col = wood[2]
            pset(img, x, y, col)

    # Small iron corner brackets on trolley bed
    for bx in (6, 30):
        fill_rect(img, bx, 21, bx + 1, 24, steel[0])
        pset(img, bx, 21, steel[4])
        pset(img, bx, 22, steel[3])
        pset(img, bx + 1, 22, steel[2])
        pset(img, bx, 23, steel[2])

    # 6. Front handle strut + Broad wooden handle projecting behind trolley (x=31..46)
    for i in range(11):
        x = 31 + i
        y_top = 20 - (i * 4) // 10
        pset(img, x, y_top, wood[0])
        pset(img, x, y_top + 1, cedar[5])
        pset(img, x, y_top + 2, wood[5])
        pset(img, x, y_top + 3, wood[2])
        pset(img, x, y_top + 4, wood[0])

    # Broad wooden crossbar push-handle spanning 3/4 depth (x=40..46, y=9..20)
    draw.polygon([(40, 9), (45, 9), (46, 10), (46, 19), (45, 20), (40, 20), (39, 19), (39, 10)], fill=wood[0])
    # Top 3/4 plane of broad wooden handle slab (y=10..17, x=40..44)
    for y in range(10, 18):
        for x in range(40, 45):
            if x == 40 and y < 16:
                col = cedar[6]
            elif x <= 42:
                col = cedar[5]
            elif x == 43:
                col = cedar[4]
            else:
                col = wood[5]
            # Subtle woodgrain along broad handle
            if x == 42 and y in (12, 15):
                col = wood[5]
            pset(img, x, y, col)
    # Front & outer-right thickness of the broad handle
    hline(img, 40, 44, 18, wood[3])
    hline(img, 40, 44, 19, wood[2])
    vline(img, 45, 10, 18, wood[2])
    pset(img, 45, 18, wood[1])
    pset(img, 45, 19, wood[1])

    # 7. Near squat trolley wheel (in foreground at x=6..15, y=20..29)
    draw_wheel_10x10(img, 6, 20, is_far=False)

    # 8. Shallow serving dish on the cart bed (x=9..29, y=16..20)
    for y in range(16, 21):
        for x in range(9, 30):
            dx = (x - 19.0) / 10.5
            dy = (y - 18.0) / 2.4
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.72 or y == 20:
                    pset(img, x, y, stone[1])
                elif x < 16:
                    pset(img, x, y, white[4] if y <= 18 else white[3])
                elif x < 23:
                    pset(img, x, y, white[3] if y <= 18 else stone[5])
                else:
                    pset(img, x, y, stone[4] if y <= 18 else stone[3])

    # 9. Large Dark Plum Pudding Dome (x=10..28, y=2..19)
    cx, cy_base = 19.0, 18.0
    rx, ry = 9.2, 15.2
    pudding_mask = set()
    for y in range(2, 20):
        for x in range(10, 29):
            if y <= 18:
                dx = (x - cx) / rx
                dy = (y - cy_base) / ry
                # Plump rounded pudding dome
                if dx * dx + (dy * dy) * 1.05 <= 1.0:
                    pudding_mask.add((x, y))
            elif y == 19 and 12 <= x <= 26:
                pudding_mask.add((x, y))

    rng = random.Random(1225)
    for (x, y) in pudding_mask:
        is_outline = any((x + nx, y + ny) not in pudding_mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outline:
            pset(img, x, y, darkwood[0])
        else:
            # Directional 3/4 top-left lighting on dark steamed pudding
            lx = (x - 15.0) / 9.0
            ly = (y - 8.0) / 11.0
            light = -(lx * 0.7 + ly * 0.5)
            if light > 0.25:
                col = darkwood[5]
            elif light > -0.05:
                col = cha[3]
            elif light > -0.35:
                col = darkwood[3]
            elif light > -0.65:
                col = darkwood[2]
            else:
                col = darkwood[1]

            # Embedded dried plum, raisin & candied peel texture flecks
            rval = rng.random()
            if rval < 0.09 and x < 25:
                col = rooftile[1]
            elif rval < 0.16 and x < 26:
                col = brick[2]
            elif rval < 0.20 and light > -0.2:
                col = cha[4]
            pset(img, x, y, col)

    # 10. Thick White Glaze pooling on top dome and running down in plump drips
    # Define bottom drip profile y_max(x) across x=11..27
    drip_bottom = {
        11: 11,
        12: 13,
        13: 12,
        14: 15,
        15: 16,
        16: 14,
        17: 11,
        18: 12,
        19: 11,
        20: 14,
        21: 15,
        22: 14,
        23: 11,
        24: 12,
        25: 14,
        26: 13,
        27: 10,
    }

    glaze_mask = set()
    for (x, y) in pudding_mask:
        if x in drip_bottom and y <= drip_bottom[x]:
            glaze_mask.add((x, y))
    # Swell top of glaze 1px thick at crown (y=2..4)
    for x in range(15, 24):
        glaze_mask.add((x, 2))
    for x in range(13, 26):
        glaze_mask.add((x, 3))

    # 1px thick drop-shadow on dark pudding directly under each white glaze drip
    for (x, y) in glaze_mask:
        if (x, y + 1) in pudding_mask and (x, y + 1) not in glaze_mask:
            pset(img, x, y + 1, darkwood[0])

    for (x, y) in sorted(glaze_mask):
        touches_air = any(
            (x + nx, y + ny) not in glaze_mask and (x + nx, y + ny) not in pudding_mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_drip_bottom = (x, y + 1) not in glaze_mask
        if touches_air:
            # Material-specific darkest white outline against sky
            pset(img, x, y, white[0])
        elif is_drip_bottom:
            pset(img, x, y, white[2] if x < 22 else white[1])
        else:
            # Creamy 3D volume + glossy drips
            if y <= 6 and 14 <= x <= 19:
                col = white[6]
            elif (x == 14 and 8 <= y <= 14) or (x == 20 and 8 <= y <= 13):
                col = white[6]  # vertical drip specular highlight
            elif x <= 20 and y <= 9:
                col = white[5]
            elif x <= 23 and y <= 12:
                col = white[4]
            elif x <= 25:
                col = white[3]
            else:
                col = white[2]
            pset(img, x, y, col)

    # Extra crisp glossy shine cluster on top-left glaze dome
    pset(img, 16, 3, white[6])
    pset(img, 17, 3, white[6])
    pset(img, 15, 4, white[6])

    return img


def make_round_loaf_accordion_case() -> Image.Image:
    """32x32: Round leather case opening like a split loaf, showing a short red accordion with 3 broad folds."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cha = PAL["cha"]
    cream = PAL["cream"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    white = PAL["white"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the round loaf base
    for y in range(28, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 11.0
            dy = (y - 29.0) / 1.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                pset(img, x, y, asphalt[0] if d < 0.55 else pavement[0])

    # 2. Upper split-loaf lid (tilted open at back, x=3..28, y=1..14)
    lid_mask = set()
    for y in range(1, 15):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.6
            dy = (y - 11.5) / 10.2
            if dx * dx + dy * dy <= 1.0 and y <= 13:
                lid_mask.add((x, y))

    for (x, y) in lid_mask:
        is_edge = any((x + nx, y + ny) not in lid_mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        # Inner pale lining cavity of the open upper loaf half
        dx_in = (x - 15.5) / 10.2
        dy_in = (y - 12.2) / 7.2
        in_lining = (dx_in * dx_in + dy_in * dy_in <= 1.0) and (y >= 5)

        if is_edge and y < 13:
            pset(img, x, y, cha[0])
        elif not in_lining:
            # Thick rounded brown-leather loaf crust rim on open lid
            if x < 14 and y <= 5:
                col = cha[6] if (y <= 3 and 8 <= x <= 13) else cha[5]
            elif x < 20:
                col = cha[4]
            elif x < 25:
                col = cha[3]
            else:
                col = cha[2]
            pset(img, x, y, col)
        else:
            # Pale plush lining inside upper lid
            ring_d = dx_in * dx_in + dy_in * dy_in
            if ring_d > 0.84:
                col = cha[2] if x < 16 else cha[3]  # leather interior piping
            elif y >= 12:
                col = cream[2]  # hinge fold crease
            elif y == 5 or x <= 6:
                col = cream[4]
            elif x < 17:
                col = cream[6] if y <= 9 else cream[5]
            elif x < 22:
                col = cream[5]
            else:
                col = cream[3]
            pset(img, x, y, col)

    # Top brass catch tab on center of upper lid rim
    fill_rect(img, 14, 2, 17, 4, yellow[0])
    pset(img, 15, 2, yellow[5])
    pset(img, 16, 2, yellow[3])
    pset(img, 15, 3, yellow[4])
    pset(img, 16, 3, yellow[2])

    # 3. Lower round loaf leather bowl (x=2..29, y=13..29)
    bowl_mask = set()
    for y in range(13, 30):
        for x in range(2, 30):
            if y <= 19:
                dx = (x - 15.5) / 13.5
                dy = (y - 18.2) / 5.4
                if dx * dx + dy * dy <= 1.0:
                    bowl_mask.add((x, y))
            else:
                dx = (x - 15.5) / 13.5
                dy = (y - 19.0) / 10.2
                if dx * dx + dy * dy <= 1.0:
                    bowl_mask.add((x, y))

    for (x, y) in bowl_mask:
        is_edge = any((x + nx, y + ny) not in bowl_mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        # 3/4 oval opening filled with pale lining
        dx_open = (x - 15.5) / 11.6
        dy_open = (y - 17.8) / 4.3
        d_open = dx_open * dx_open + dy_open * dy_open

        if is_edge:
            pset(img, x, y, cha[0])
        elif d_open <= 1.0:
            # Pale plush lining bed in lower half
            if d_open > 0.85:
                col = cream[3] if x > 18 else cream[4]
            elif x < 14:
                col = cream[6] if y >= 19 else cream[5]
            elif x < 21:
                col = cream[5]
            else:
                col = cream[4] if y >= 19 else cream[3]
            pset(img, x, y, col)
        elif d_open <= 1.24 and y <= 23:
            # Rolled loaf-crust leather lip around the pale lining
            if x < 12:
                col = cha[6] if y <= 20 else cha[5]
            elif x < 21:
                col = cha[5]
            else:
                col = cha[4] if y <= 19 else cha[3]
            pset(img, x, y, col)
        else:
            # Plump rounded front leather belly of the split-loaf base
            lx = (x - 11.0) / 13.0
            ly = (y - 21.0) / 8.0
            shade = lx * 0.65 + ly * 0.55
            if shade < -0.15:
                col = cha[5]
            elif shade < 0.20:
                col = cha[4]
            elif shade < 0.55:
                col = cha[3]
            elif shade < 0.88:
                col = cha[2]
            else:
                col = cha[1]
            # Fine saddle-stitch dashes below rim
            if y == 23 and x in (6, 9, 12, 19, 22, 25):
                col = cha[6] if x < 15 else cha[4]
            pset(img, x, y, col)

    # Front brass latch clasp on lower leather wall
    fill_rect(img, 14, 22, 17, 26, yellow[0])
    pset(img, 15, 22, yellow[5])
    pset(img, 16, 22, yellow[4])
    pset(img, 15, 23, yellow[4])
    pset(img, 16, 23, yellow[3])
    pset(img, 15, 24, yellow[0])  # keyhole
    pset(img, 16, 24, yellow[2])
    pset(img, 15, 25, yellow[3])
    pset(img, 16, 25, yellow[1])

    # Recessed cushion shadow directly under the accordion on the pale lining
    hline(img, 7, 24, 20, cream[2])
    hline(img, 8, 23, 21, cream[3])

    # 4. Short Red Accordion with Three Broad Folds (x=6..25, y=9..20)
    # Left treble keyboard end-box (x=6..9, y=10..20)
    fill_rect(img, 6, 11, 9, 19, red[0])
    hline(img, 7, 9, 10, red[0])
    hline(img, 7, 9, 20, red[0])
    # Piano keyboard strip on left side (x=6..7, y=12..18)
    for ky in range(12, 19):
        if ky % 2 == 0:
            pset(img, 6, ky, white[6])
            pset(img, 7, ky, white[5])
        else:
            pset(img, 6, ky, white[3])
            pset(img, 7, ky, kuro[0])  # tiny black sharp key
    # Crimson treble casing top & front (x=8..9)
    pset(img, 8, 11, red[5])
    pset(img, 8, 12, red[5])
    pset(img, 8, 13, red[4])
    for y in range(14, 20):
        pset(img, 8, y, red[3] if y < 18 else red[2])
    vline(img, 9, 11, 13, red[1])
    vline(img, 9, 14, 19, red[0])

    # Three Broad Bellows Folds:
    # Fold 1: x=10..12 | Crease 1: x=13 | Fold 2: x=14..16 | Crease 2: x=17 | Fold 3: x=18..20 | Seam: x=21
    fold_starts = (10, 14, 18)
    for fx in fold_starts:
        # Peaked top outline (3px wide broad fold)
        pset(img, fx, 10, red[0])
        pset(img, fx + 1, 9, red[0])
        pset(img, fx + 2, 10, red[0])

        # 3/4 Top plane of broad fold (y=10..13)
        pset(img, fx + 1, 10, red[5])
        for y in (11, 12):
            pset(img, fx, y, red[4])
            pset(img, fx + 1, y, red[5])
            pset(img, fx + 2, y, red[3])
        # Front-top 3/4 ridge highlight at y=13
        pset(img, fx, 13, red[4])
        pset(img, fx + 1, 13, red[5])
        pset(img, fx + 2, 13, red[3])

        # Front vertical pleated face (y=14..19)
        for y in range(14, 20):
            pset(img, fx, y, red[3] if y < 19 else red[2])
            pset(img, fx + 1, y, red[4] if y < 18 else red[3])
            pset(img, fx + 2, y, red[2] if y < 18 else red[1])

        # Peaked bottom outline at y=20
        pset(img, fx, 20, red[0])
        pset(img, fx + 1, 20, red[0])
        pset(img, fx + 2, 20, red[0])

    # Deep valley creases between the three broad folds (x=13 and x=17)
    for cx_fold in (13, 17):
        pset(img, cx_fold, 10, red[0])
        vline(img, cx_fold, 11, 13, red[1])
        vline(img, cx_fold, 14, 19, red[0])

    # Right bass end-box (x=21..25, y=10..20)
    hline(img, 21, 24, 10, red[0])
    hline(img, 21, 24, 20, red[0])
    vline(img, 21, 11, 13, red[1])
    vline(img, 21, 14, 19, red[0])
    vline(img, 25, 11, 19, red[0])
    # 3/4 top plane of right end-box
    for y in range(11, 14):
        pset(img, 22, y, red[4])
        pset(img, 23, y, red[4] if y < 13 else red[3])
        pset(img, 24, y, red[3] if y == 11 else red[2])
    # Front face of right end-box + pale bass buttons
    for y in range(14, 20):
        pset(img, 22, y, red[3] if y < 18 else red[2])
        pset(img, 23, y, red[2] if y < 18 else red[1])
        pset(img, 24, y, red[1])
    pset(img, 23, 15, cream[6])
    pset(img, 23, 17, cream[6])

    return img


def make_half_moon_supper_gong() -> Image.Image:
    """32x48: Broad black iron pan standing on edge in an oak fork, round underside forward, short brass handle straight up."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under oak base (y=44..46)
    hline(img, 5, 26, 46, pavement[0])
    hline(img, 4, 27, 45, pavement[0])
    hline(img, 6, 25, 45, asphalt[0])
    hline(img, 7, 24, 44, asphalt[0])

    # 2. Heavy Oak Base Block in 3/4 top-down view (x=4..27, y=36..45)
    draw.polygon([(6, 36), (25, 36), (27, 38), (27, 45), (4, 45), (4, 38)], fill=wood[0])
    # 3/4 Top plane of oak base (y=37..40)
    for y in range(37, 41):
        x_start = 6 if y == 37 else 5
        x_end = 25 if y == 37 else 26
        for x in range(x_start, x_end + 1):
            if x < 12:
                col = cedar[5]
            elif x < 20:
                col = cedar[4]
            else:
                col = wood[6]
            if y == 39 and x % 5 == 1:
                col = wood[5]
            # Contact shadow cast onto base top by central fork trunk & pan
            if 10 <= x <= 21 and y in (38, 39):
                col = wood[2] if 12 <= x <= 19 else wood[4]
            pset(img, x, y, col)

    # Front-top highlight bevel of oak base (y=41)
    hline(img, 5, 13, 41, cedar[5])
    hline(img, 14, 21, 41, cedar[4])
    hline(img, 22, 26, 41, wood[5])

    # Front vertical timber face of oak base (y=42..44)
    for y in range(42, 45):
        for x in range(5, 27):
            if x < 11:
                col = wood[4]
            elif x < 20:
                col = wood[3]
            elif x < 25:
                col = wood[2]
            else:
                col = wood[1]
            if y == 43 and x in (8, 9, 15, 16, 22):
                col = wood[2] if x < 18 else wood[1]
            pset(img, x, y, col)

    # 3. Lower Oak Fork Crotch & Sweeping Y-Arms (back structure before pan)
    # Central stem rising out of base (x=11..20, y=34..39)
    fill_rect(img, 11, 34, 20, 39, wood[0])
    for y in range(35, 39):
        pset(img, 12, y, cedar[4])
        pset(img, 13, y, wood[5])
        for x in range(14, 18):
            pset(img, x, y, wood[3])
        pset(img, 18, y, wood[2])
        pset(img, 19, y, wood[1])

    # Left and right curved oak fork branches sweeping outward & upward (y=19..37)
    left_fork = set()
    right_fork = set()
    for y in range(19, 38):
        if y >= 34:
            lx0, lx1 = 8 + (y - 34), 14
        elif y >= 28:
            t = (34 - y) / 6.0
            center_l = 10.5 - t * 6.0
            lx0, lx1 = int(round(center_l - 2.3)), int(round(center_l + 2.2))
        else:
            lx0, lx1 = 2, 6
        for x in range(lx0, lx1 + 1):
            left_fork.add((x, y))
            right_fork.add((31 - x, y))

    for fork_set, is_left in ((left_fork, True), (right_fork, False)):
        for (x, y) in fork_set:
            is_edge = any((x + nx, y + ny) not in fork_set for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                pset(img, x, y, wood[0])
            elif y <= 21:
                # 3/4 Top flat-cut plane of oak prong tips
                pset(img, x, y, cedar[6] if is_left else cedar[4])
            else:
                # Shaded oak limb with top-left light
                if is_left:
                    col = cedar[5] if (x <= 4 or (x - 1, y - 1) not in fork_set) else wood[4]
                else:
                    col = cedar[4] if (x - 1, y) not in fork_set else (wood[3] if x < 28 else wood[2])
                pset(img, x, y, col)

    # 4. Broad Black Iron Pan standing on edge (x=4..27, y=11..35)
    # 3/4 top barrel/wall ellipse centered at (15.5, 21.5) + front round underside centered at (15.5, 24.5)
    pan_barrel = set()
    pan_front = set()
    for y in range(11, 36):
        for x in range(4, 28):
            dx_f = (x - 15.5) / 11.1
            dy_f = (y - 24.5) / 10.3
            if dx_f * dx_f + dy_f * dy_f <= 1.0:
                pan_front.add((x, y))

            dx_b = (x - 15.5) / 11.6
            dy_b = (y - 21.6) / 10.4
            if y <= 24 and dx_b * dx_b + dy_b * dy_b <= 1.0:
                pan_barrel.add((x, y))
            # Bridge tangent sides between back rim and front underside
            if 21 <= y <= 25 and 4 <= x <= 27:
                if abs(x - 15.5) <= 11.1:
                    pan_barrel.add((x, y))

    pan_all = pan_barrel | pan_front

    for (x, y) in pan_all:
        is_outer = any((x + nx, y + ny) not in pan_all for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            pset(img, x, y, kuro[0])
            continue

        if (x, y) not in pan_front:
            # 3/4 Top curved cast-iron sidewall receding backward behind the underside
            if x < 13:
                col = kuro[6] if (9 <= x <= 12 and 12 <= y <= 13) else kuro[5]
            elif x < 18:
                col = kuro[4]
            elif x < 23:
                col = kuro[3]
            else:
                col = kuro[2] if x < 25 else kuro[1]
            pset(img, x, y, col)
        else:
            # Round underside facing forward
            dist = math.hypot((x - 15.5) / 1.0, (y - 24.5) / 0.94)
            is_front_rim = any((x + nx, y + ny) not in pan_front for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            lx = x - 15.5
            ly = y - 24.5
            diag = lx + ly

            if is_front_rim:
                # Crisp beveled edge where flat underside meets 3/4 top barrel
                if y <= 23 and diag < 2:
                    col = kuro[5] if diag < -5 else kuro[4]
                elif diag < 6:
                    col = kuro[3]
                else:
                    col = kuro[1]
            elif 8.3 <= dist < 9.7:
                # Raised cast-iron bottom foot-ring around the underside
                if diag < -4:
                    col = kuro[4]
                elif diag < 4:
                    col = kuro[3]
                else:
                    col = kuro[2]
            elif 7.3 <= dist < 8.3:
                # Step groove inside the underside foot-ring
                col = kuro[1] if diag < 0 else kuro[3]
            else:
                # Broad flat cast-iron underside face with top-left metallic sheen
                if -5 <= (lx - ly * 0.7) <= -1 and diag < -1:
                    col = kuro[4]
                elif diag < -3:
                    col = kuro[3]
                elif diag < 5:
                    col = kuro[2]
                else:
                    col = kuro[1]

                # Subtle burnished gong strike mark in center of iron underside
                if 1.2 <= dist <= 2.6:
                    col = kuro[3] if diag < 1 else kuro[2]
                elif dist < 1.2:
                    col = kuro[4] if (x == 15 and y == 24) else kuro[3]
            pset(img, x, y, col)

    # 5. Front Clamping Cheeks of Oak Fork Prongs & Bottom Saddle Lip (holding pan on edge)
    # Left front wooden prong cheek + iron pin (x=2..5, y=19..27)
    fill_rect(img, 2, 20, 5, 27, wood[0])
    hline(img, 3, 4, 19, wood[0])
    pset(img, 3, 20, cedar[6])
    pset(img, 4, 20, cedar[5])
    for y in range(21, 27):
        pset(img, 3, y, cedar[5] if y < 24 else cedar[4])
        pset(img, 4, y, wood[5] if y < 25 else wood[4])
    # Iron mounting rivet clamping pan edge on left prong
    pset(img, 4, 23, steel[5])
    pset(img, 4, 24, steel[1])

    # Right front wooden prong cheek + iron pin (x=26..29, y=19..27)
    fill_rect(img, 26, 20, 29, 27, wood[0])
    hline(img, 27, 28, 19, wood[0])
    pset(img, 27, 20, cedar[4])
    pset(img, 28, 20, wood[6])
    for y in range(21, 27):
        pset(img, 27, y, wood[4] if y < 24 else wood[3])
        pset(img, 28, y, wood[2])
    pset(img, 27, 23, steel[4])
    pset(img, 27, 24, steel[1])

    # Bottom wooden notch lip at center of fork crotch (x=13..18, y=34..36)
    hline(img, 13, 18, 34, wood[0])
    hline(img, 13, 15, 35, cedar[4])
    hline(img, 16, 18, 35, wood[4])
    hline(img, 13, 18, 36, wood[3])

    # 6. Short Brass Handle pointing straight up (x=12..19, y=2..14)
    # Top rounded brass eyelet lug with 3/4 top face (y=2..5)
    hline(img, 13, 18, 2, yellow[0])
    for y in range(3, 6):
        pset(img, 12, y, yellow[0])
        pset(img, 19, y, yellow[0])
    # 3/4 top bevel of brass tip (y=3)
    pset(img, 13, 3, yellow[5])
    pset(img, 14, 3, yellow[5])
    pset(img, 15, 3, yellow[4])
    pset(img, 16, 3, yellow[4])
    pset(img, 17, 3, yellow[3])
    pset(img, 18, 3, yellow[2])
    # Hanging hole in short brass handle lug (y=4..5)
    pset(img, 13, 4, yellow[4])
    pset(img, 14, 4, yellow[4])
    pset(img, 15, 4, yellow[0])
    pset(img, 16, 4, yellow[0])
    pset(img, 17, 4, yellow[3])
    pset(img, 18, 4, yellow[1])

    pset(img, 13, 5, yellow[4])
    pset(img, 14, 5, yellow[3])
    pset(img, 15, 5, yellow[2])
    pset(img, 16, 5, yellow[2])
    pset(img, 17, 5, yellow[2])
    pset(img, 18, 5, yellow[1])

    # Stout vertical brass neck (x=13..18, y=6..10)
    for y in range(6, 11):
        pset(img, 13, y, yellow[0])
        pset(img, 14, y, yellow[4])
        pset(img, 15, y, yellow[5] if y <= 8 else yellow[4])
        pset(img, 16, y, yellow[3])
        pset(img, 17, y, yellow[1])
        pset(img, 18, y, yellow[0])

    # Riveted brass flange bolted to top edge of black iron pan (x=12..19, y=11..14)
    for y in range(11, 14):
        pset(img, 12, y, yellow[0])
        pset(img, 19, y, yellow[0])
        pset(img, 13, y, yellow[3])
        pset(img, 14, y, yellow[4])
        pset(img, 15, y, yellow[4] if y == 11 else yellow[3])
        pset(img, 16, y, yellow[3] if y == 11 else yellow[2])
        pset(img, 17, y, yellow[2])
        pset(img, 18, y, yellow[1])
    hline(img, 13, 18, 14, yellow[0])
    # Two gleaming brass mounting rivets
    pset(img, 14, 12, yellow[5])
    pset(img, 14, 13, yellow[1])
    pset(img, 17, 12, yellow[4])
    pset(img, 17, 13, yellow[0])

    return img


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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-plum-pudding-cart", (48, 32), make_plum_pudding_cart()),
        ("fa-round-loaf-accordion-case", (32, 32), make_round_loaf_accordion_case()),
        ("fa-half-moon-supper-gong", (32, 48), make_half_moon_supper_gong()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()