import sys
import os
import math
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def vspan(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def rect_fill(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, col)


def apply_material_outline(img, mask_set, outline_col):
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    border = []
    for (x, y) in mask_set:
        if x == 0 or x == img.width - 1 or y == 0 or y == img.height - 1:
            border.append((x, y))
            continue
        for dx, dy in dirs:
            if (x + dx, y + dy) not in mask_set:
                border.append((x, y))
                break
    for (x, y) in border:
        px(img, x, y, outline_col)


def draw_bowing_ibis():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["stone"]
    wh = PAL["white"]
    ink = PAL["ink"]

    # Soft opaque contact shadow below rectangular plinth
    hspan(img, 3, 28, 29, ink[1])
    hspan(img, 4, 29, 30, ink[0])
    hspan(img, 6, 27, 31, ink[1])
    px(img, 29, 28, ink[1])
    px(img, 29, 29, ink[0])

    # Rectangular plinth in 3/4 top-down perspective
    # Top plane: y = 18..22, x = 3..28 (5px top depth vs 7px front face)
    plinth_pixels = set()
    for y in range(18, 30):
        for x in range(3, 29):
            if (x in (3, 28) and y in (18, 29)):
                continue
            plinth_pixels.add((x, y))

    # Fill plinth top plane (y=18..22)
    for y in range(18, 23):
        for x in range(3, 29):
            if (x, y) not in plinth_pixels:
                continue
            if y == 18 or x == 3 or (x, y) in ((4, 18), (27, 18)):
                col = st[0]
            elif y == 19 and x < 24:
                col = st[6]
            elif x + y < 38:
                col = st[5]
            else:
                col = st[4]
            px(img, x, y, col)

    # Top-front bevel highlight & shadow transition (y=22, 23)
    for x in range(4, 28):
        px(img, x, 22, st[6] if x < 21 else st[5])
        px(img, x, 23, st[2] if x < 22 else st[1])

    # Plinth front face (y=24..29) with carved inset molding and stonework
    for y in range(24, 30):
        for x in range(3, 29):
            if (x, y) not in plinth_pixels:
                continue
            if x == 3 or x == 28 or y == 29 or (x in (4, 27) and y == 29):
                col = st[0]
            elif y == 28:
                col = st[1]
            elif x >= 25:
                col = st[2] if y < 27 else st[1]
            elif 6 <= x <= 23 and 25 <= y <= 27:
                # Carved front sunken panel
                if y == 25:
                    col = st[2]
                elif y == 27 and x < 20:
                    col = st[4]
                else:
                    col = st[3]
            else:
                col = st[4] if x < 16 else st[3]
            px(img, x, y, col)

    # Subtle marble veins / block joints on plinth
    px(img, 14, 20, st[4])
    px(img, 15, 21, st[3])
    vspan(img, 16, 24, 28, st[2])
    px(img, 8, 26, st[4])
    px(img, 20, 26, st[2])

    # Cast shadow of bowing ibis across the plinth top plane
    for x in range(7, 25):
        px(img, x, 20, st[3] if x < 18 else st[2])
        px(img, x, 21, st[2] if x < 20 else st[1])
    for x in range(5, 13):
        px(img, x, 22, st[3])

    # Marble Ibis feet & bowed legs anchored on plinth top (x=15..19, y=17..20)
    ibis_mask = set()

    def put_ibis(x, y, col):
        px(img, x, y, col)
        ibis_mask.add((x, y))

    # Talons / marble plinth anchor pad under belly
    for x in range(14, 21):
        put_ibis(x, 20, wh[0])
    for x in range(15, 20):
        put_ibis(x, 19, wh[2] if x < 18 else wh[1])
        put_ibis(x, 18, wh[1])
    put_ibis(14, 19, wh[0])
    put_ibis(20, 19, wh[0])

    # Ibis body & raised folded wings sweeping up-right (x=10..28, y=3..18)
    # Drawn carefully to read as folded layered wings rising above bowed chest/head
    # Main torso / breast (bowed low in front-left, sweeping up toward tail/wings)
    for y in range(8, 19):
        for x in range(9, 26):
            # Torso + raised folded wing silhouette equation
            # Wing arch peaks near (21, 3) and tapers to tail/wingtips at (27, 6..12)
            in_body = False
            # Lower chest & belly
            if 10 <= x <= 21 and 12 <= y <= 18:
                dx = (x - 15.5) / 6.0
                dy = (y - 14.5) / 4.2
                if dx * dx + dy * dy <= 1.0:
                    in_body = True
            # Raised folded wings (sweeping high over back in 3/4 view)
            if 11 <= x <= 27 and 3 <= y <= 16:
                # Wing upper crest curve and lower trailing feather curve
                top_y = 3 + 0.08 * ((x - 20) ** 2)
                if x < 16:
                    top_y = 4 + (16 - x) * 1.15
                bot_y = 16 - (x - 14) * 0.35 if x >= 14 else 16
                if top_y <= y <= bot_y:
                    in_body = True
            if in_body:
                ibis_mask.add((x, y))

    # Sculpted S-bowed neck & head dipping down-left below the raised wings
    # Shoulder at (11, 13) -> neck arches out to (7..10, 12..16) -> head at (6..10, 14..17)
    neck_head_coords = [
        (9, 11), (10, 11), (11, 11),
        (8, 12), (9, 12), (10, 12), (11, 12),
        (7, 13), (8, 13), (9, 13), (10, 13), (11, 13),
        (6, 14), (7, 14), (8, 14), (9, 14), (10, 14),
        (6, 15), (7, 15), (8, 15), (9, 15), (10, 15),
        (6, 16), (7, 16), (8, 16), (9, 16),
        (7, 17), (8, 17),
    ]
    for c in neck_head_coords:
        ibis_mask.add(c)

    # Thick curved ibis beak curving downward & inward nearly touching front-left plinth corner (4, 22)
    beak_coords = [
        (5, 16), (6, 16),
        (4, 17), (5, 17), (6, 17),
        (4, 18), (5, 18), (6, 18),
        (3, 19), (4, 19), (5, 19),
        (3, 20), (4, 20), (5, 20),
        (4, 21), (5, 21),
        (4, 22),
    ]
    for c in beak_coords:
        ibis_mask.add(c)

    # First apply dark marble outline wh[0] (#6e6a84) around the entire ibis silhouette
    for (x, y) in ibis_mask:
        px(img, x, y, wh[4])
    apply_material_outline(img, ibis_mask, wh[0])

    # Shade white marble ibis interior with 6 shades of white ramp (wh[1]..wh[6])
    # Top-left lighting: upper wing ridge & crown catch wh[6], mid-planes wh[5]/wh[4], under-belly & inner feathers wh[2]/wh[1]
    for (x, y) in sorted(ibis_mask):
        cur = img.getpixel((x, y))
        if cur == wh[0]:
            continue
        # Top plane of raised wings (3/4 top view clearly visible)
        if y <= 6 and 16 <= x <= 24:
            col = wh[6] if x <= 21 else wh[5]
        elif y <= 9 and 13 <= x <= 25:
            if x + y <= 26:
                col = wh[6]
            elif x <= 22:
                col = wh[5]
            else:
                col = wh[3]
        elif y <= 13 and 11 <= x <= 26:
            if x <= 15 and y <= 11:
                col = wh[5]
            elif x >= 23 or y == 13:
                col = wh[2]
            else:
                col = wh[4]
        else:
            # Lower torso, belly, neck, head
            if x <= 8 and 13 <= y <= 15:
                col = wh[6] if y <= 14 else wh[5]
            elif y >= 16:
                col = wh[2] if x >= 13 else wh[3]
            else:
                col = wh[3]
        px(img, x, y, col)

    # Crisp sculpted feather tiers & secondary wing ridge separation (internal dark/mid lines)
    # Far-side raised wing tip peeking behind near wing for clear 3/4 depth
    far_wing = [(15, 3), (16, 2), (17, 2), (18, 2), (19, 2), (14, 4), (15, 4)]
    for (fx, fy) in far_wing:
        px(img, fx, fy, wh[0])
    px(img, 16, 3, wh[4])
    px(img, 17, 3, wh[5])
    px(img, 18, 3, wh[4])
    px(img, 15, 4, wh[3])

    # Near wing top rim highlight & layered covert/primary feather grooves
    feather_highlights = [
        (17, 4), (18, 4), (19, 4), (20, 4), (21, 4),
        (15, 5), (16, 5), (17, 5), (18, 5),
        (13, 7), (14, 7), (15, 7),
        (11, 9), (12, 9),
    ]
    for (hx, hy) in feather_highlights:
        px(img, hx, hy, wh[6])

    # Carved feather grooves across raised wing face
    groove_1 = [(14, 10), (15, 10), (16, 9), (17, 9), (18, 8), (19, 8), (20, 7), (21, 7), (22, 7)]
    groove_2 = [(15, 13), (16, 12), (17, 12), (18, 11), (19, 11), (20, 10), (21, 10), (22, 10), (23, 9), (24, 9)]
    groove_3 = [(17, 15), (18, 14), (19, 14), (20, 13), (21, 13), (22, 12), (23, 12), (24, 11)]
    for (gx, gy) in groove_1:
        px(img, gx, gy, wh[2])
        px(img, gx, gy + 1, wh[5])
    for (gx, gy) in groove_2:
        px(img, gx, gy, wh[1])
        if (gx, gy + 1) in ibis_mask and img.getpixel((gx, gy + 1)) != wh[0]:
            px(img, gx, gy + 1, wh[4])
    for (gx, gy) in groove_3:
        px(img, gx, gy, wh[1])

    # Wing-over-back shadow crease so bowed neck & back read unmistakably under raised wings
    neck_crease = [(11, 12), (12, 13), (13, 14), (14, 15), (15, 15)]
    for (cx, cy) in neck_crease:
        px(img, cx, cy, wh[1])

    # Refine bowed head, carved eye socket, and thick curved marble beak
    px(img, 7, 14, wh[6])
    px(img, 8, 14, wh[6])
    px(img, 7, 15, wh[1])  # Carved marble eye hollow
    px(img, 8, 15, wh[4])
    px(img, 9, 15, wh[3])

    # Re-sculpt thick curved beak cleanly so its curve and thickness read at 1x
    # Outer outline wh[0], sunlit upper ridge wh[5]/wh[6], shaded underside wh[2]
    beak_pixels = {
        (5, 15): wh[0],
        (4, 16): wh[0], (5, 16): wh[5], (6, 16): wh[3], (7, 16): wh[0],
        (3, 17): wh[0], (4, 17): wh[6], (5, 17): wh[4], (6, 17): wh[1],
        (3, 18): wh[0], (4, 18): wh[5], (5, 18): wh[3], (6, 18): wh[0],
        (3, 19): wh[0], (4, 19): wh[5], (5, 19): wh[2], (6, 19): wh[0],
        (3, 20): wh[0], (4, 20): wh[4], (5, 20): wh[1], (6, 20): wh[0],
        (3, 21): wh[0], (4, 21): wh[3], (5, 21): wh[0],
        (4, 22): wh[0],
    }
    for (bx, by), bcol in beak_pixels.items():
        px(img, bx, by, bcol)

    # Restore crisp plinth corner pixel right below beak tip so "nearly touching front corner" reads sharply
    px(img, 4, 23, st[5])
    px(img, 3, 22, st[0])
    px(img, 3, 23, st[0])

    return img


def draw_braided_wax_lamp():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    cop = PAL["rooftile"]  # Rich oxidized/warm copper ramp (#2b203f -> #ecdb95)
    wax = PAL["yellow"]    # Honey-colored wax ramp (#4a3020 -> #f8eca0)
    org = PAL["orange"]    # Warm amber wax transitions & flame outer glow
    red = PAL["red"]

    # Opaque contact shadow beneath round copper plate
    fill_ellipse(img, 16.0, 27.2, 13.2, 3.6, ink[1])
    fill_ellipse(img, 16.5, 27.6, 12.2, 3.0, ink[0])

    # Copper plate in 3/4 top-down perspective (broad ellipse y=20..29, x=2..29)
    plate_mask = set()
    for y in range(19, 30):
        for x in range(2, 30):
            # Rim thickness: upper ellipse centered at (15.5, 23.8), lower front rim at (15.5, 25.4)
            dx = (x - 15.5) / 13.2
            dy_top = (y - 23.6) / 4.4
            dy_bot = (y - 25.0) / 4.6
            if dx * dx + dy_top * dy_top <= 1.0 or (y >= 24 and dx * dx + dy_bot * dy_bot <= 1.0):
                plate_mask.add((x, y))

    for (x, y) in plate_mask:
        # Shade copper dish interior, raised lip, and front thickness
        dx = x - 15.5
        dy = y - 23.6
        dist = math.sqrt((dx / 12.2) ** 2 + (dy / 3.6) ** 2)
        if y >= 27:
            col = cop[1] if x > 14 else cop[2]
        elif dist > 0.86:
            # Raised copper rim: bright specular top-left, rich copper right/bottom
            if x < 12 and y < 25:
                col = cop[6] if (x + y) < 32 else cop[5]
            elif x < 18 and y >= 25:
                col = cop[4]
            else:
                col = cop[3] if y < 24 else cop[2]
        else:
            # Dish basin (darker warm recess holding wax puddle, with warm flame bounce)
            if x < 14 and y < 24:
                col = cop[3]
            elif x > 19:
                col = cop[4]  # Opposite inner wall catches light from top-left
            else:
                col = cop[2]
        px(img, x, y, col)

    apply_material_outline(img, plate_mask, cop[0])
    # Extra copper specular gleam on front-left rim
    px(img, 6, 25, cop[6])
    px(img, 7, 26, cop[6])
    px(img, 8, 26, cop[5])
    px(img, 24, 22, cop[5])

    # Broad puddled honey-wax foot spreading across the copper plate (x=6..25, y=19..26)
    puddle_lobes = [
        (15.5, 23.2, 8.8, 2.9),
        (10.2, 23.8, 3.6, 1.7),
        (20.8, 23.9, 3.8, 1.7),
        (14.0, 24.8, 4.5, 1.6),
        (18.2, 24.7, 3.6, 1.5),
        (15.5, 21.8, 7.2, 2.1),
    ]
    puddle_mask = set()
    for y in range(19, 28):
        for x in range(5, 27):
            for (cx, cy, rx, ry) in puddle_lobes:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    puddle_mask.add((x, y))
                    break

    for (x, y) in puddle_mask:
        if y >= 25:
            col = wax[1] if x >= 17 else wax[2]
        elif y == 24:
            col = wax[3] if x < 16 else wax[2]
        elif x < 13:
            col = wax[4] if y <= 22 else wax[3]
        else:
            col = wax[3] if y <= 22 else wax[2]
        px(img, x, y, col)

    apply_material_outline(img, puddle_mask, wax[0])
    # Soft honey drips & highlights on puddle lobes
    px(img, 9, 23, wax[4])
    px(img, 10, 23, wax[5])
    px(img, 13, 24, wax[4])
    px(img, 21, 23, wax[3])

    # Squat braided candle body formed by THREE thick twisting strands of honey wax (y=10..23, x=8..23)
    # In strict 3/4 top-down view:
    # - Top melted basin / triple-clover crown at y=9..13 clearly visible (~32% of candle height)
    # - Front face at y=13..23 shows 3 thick diagonal helical braid lobes interlocking
    candle_mask = set()
    for y in range(9, 24):
        # Slight squat taper & braided scalloping on left/right silhouettes
        scallop_l = 0.7 * math.sin((y - 10) * 1.15)
        scallop_r = 0.7 * math.sin((y - 11.5) * 1.15)
        half_w = 6.6 + (y - 10) * 0.12
        if y <= 12:
            # Rounded top plane ellipse
            dy = (y - 11.2) / 2.5
            if abs(dy) <= 1.0:
                hw = 6.7 * math.sqrt(max(0.0, 1.0 - dy * dy))
                for x in range(int(math.ceil(15.5 - hw)), int(math.floor(15.5 + hw)) + 1):
                    candle_mask.add((x, y))
        else:
            xl = int(round(15.5 - half_w + scallop_l))
            xr = int(round(15.5 + half_w + scallop_r))
            for x in range(xl, xr + 1):
                if y == 23 and (x <= xl + 1 or x >= xr - 1):
                    continue
                candle_mask.add((x, y))

    # Render base wax volume and outer wax[0] outline
    for (x, y) in candle_mask:
        px(img, x, y, wax[3])

    # Outline candle body (blending cleanly into the puddled foot below)
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for (x, y) in candle_mask:
        is_edge = False
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in candle_mask and not (y >= 21 and (nx, ny) in puddle_mask):
                is_edge = True
                break
        if is_edge:
            px(img, x, y, wax[0])

    # Draw the 3 thick braided strands across the front cylinder (y=12..22)
    # Three interlocking diagonal bands + crossing under-tucks so the 3-strand plait reads immediately at 1x
    # Strand creases (dark honey crevices wax[0]/wax[1] separating the 3 thick cords)
    for y in range(13, 23):
        for x in range(9, 23):
            if (x, y) not in candle_mask or img.getpixel((x, y)) == wax[0]:
                continue
            # Helical braid coordinate: diagonal wave + alternating over-under plait tuck
            u = (x - 9) + (y - 13) * 0.85
            phase = u % 4.6
            # Global cylinder shading (top-left light + warm glow from flame at top center)
            cyl_light = 1 if x < 14 else (0 if x < 18 else -1)
            if y <= 15 and 12 <= x <= 18:
                cyl_light += 1  # Subsurface warm glow near flame

            if phase < 0.95:
                # Deep braid groove between thick wax strands
                shade = 1 if x < 17 else 0
            elif phase < 2.2:
                # Sunlit top-left ridge of each thick wax strand
                shade = 4 + max(0, cyl_light)
            elif phase < 3.5:
                # Rich golden mid-body of strand
                shade = 3 + cyl_light
            else:
                # Lower-right roll into groove
                shade = 2 + min(0, cyl_light)

            shade = max(1, min(5, shade))
            px(img, x, y, wax[shade])

    # Add alternating cross-plait tuck shadows (characteristic V-pattern of a 3-strand braid!)
    tuck_points = [
        # Left-to-center strand tucks
        (12, 14), (13, 15),
        (12, 18), (13, 19),
        (13, 21),
        # Right-to-center strand tucks
        (18, 15), (17, 16),
        (18, 19), (17, 20),
    ]
    for (tx, ty) in tuck_points:
        if (tx, ty) in candle_mask:
            px(img, tx, ty, wax[1])
            if (tx - 1, ty - 1) in candle_mask and img.getpixel((tx - 1, ty - 1)) != wax[0]:
                px(img, tx - 1, ty - 1, wax[5])

    # Smooth melting transition where the 3 braided strands pool into the broad puddled foot (y=21..23)
    for x in range(10, 22):
        if x in (13, 17):
            px(img, x, 22, wax[1])
            px(img, x, 23, wax[2])
        elif x < 16:
            px(img, x, 22, wax[4])
            px(img, x, 23, wax[3])
        else:
            px(img, x, 22, wax[3])
            px(img, x, 23, wax[2])

    # 3/4 Top plane of the braided candle (y=9..13, x=9..22):
    # Three rounded clover-like wax shoulders twisting into a glowing molten wax pool around the wick
    top_rim = set()
    lobe_centers = [(12.2, 11.3, 3.3, 1.9), (18.8, 11.3, 3.3, 1.9), (15.5, 10.6, 3.8, 1.8), (15.5, 12.1, 4.6, 1.8)]
    for y in range(9, 15):
        for x in range(9, 23):
            for (cx, cy, rx, ry) in lobe_centers:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    top_rim.add((x, y))
                    break

    for (x, y) in top_rim:
        dx = x - 15.5
        dy = y - 11.4
        r = math.sqrt((dx / 5.5) ** 2 + (dy / 2.0) ** 2)
        if r > 0.85:
            col = wax[0] if y == 9 or x in (9, 22) else (wax[5] if x < 16 else wax[4])
        elif r > 0.48:
            # Translucent glowing wax rim lit from within by the single flame
            col = wax[5] if y >= 12 or x < 17 else wax[4]
        else:
            # Molten honey pool right around the wick
            col = org[4] if y == 11 else wax[4]
        px(img, x, y, col)

    # Re-enforce top outer outline & clover clefts showing the 3 twisted strands meeting at top
    for x in range(11, 21):
        if (x, 9) in top_rim:
            px(img, x, 9, wax[0])
    px(img, 10, 10, wax[0])
    px(img, 21, 10, wax[0])
    px(img, 9, 11, wax[0])
    px(img, 22, 11, wax[0])
    # Subtle front lip outline/highlight separating 3/4 top plane from braided front cylinder
    for x in range(11, 21):
        px(img, x, 13, wax[5] if x < 18 else wax[4])
    px(img, 13, 10, wax[2])  # Strand twist crease on top
    px(img, 18, 10, wax[2])
    px(img, 15, 13, wax[3])

    # Dark charred braided wick rising from molten pool center (15..16, 9..11)
    px(img, 15, 11, ink[0])
    px(img, 16, 11, org[3])
    px(img, 15, 10, ink[0])
    px(img, 15, 9, red[2])

    # Single bright teardrop flame above (y=1..9, x=13..18)
    # Outlined with dark warm ramp shade org[0] (#4a2028) per Art Rule 2, blazing yellow/white core
    flame_pixels = {
        (15, 1): org[0],
        (14, 2): org[0], (15, 2): org[3], (16, 2): org[0],
        (14, 3): org[0], (15, 3): org[5], (16, 3): org[3], (17, 3): org[0],
        (13, 4): org[0], (14, 4): org[4], (15, 4): wax[5], (16, 4): org[4], (17, 4): org[0],
        (13, 5): org[0], (14, 5): org[5], (15, 5): PAL["white"][6], (16, 5): wax[5], (17, 5): org[3], (18, 5): org[0],
        (13, 6): org[0], (14, 6): wax[5], (15, 6): PAL["white"][6], (16, 6): PAL["white"][6], (17, 6): org[4], (18, 6): org[0],
        (13, 7): org[0], (14, 7): org[5], (15, 7): wax[5], (16, 7): wax[5], (17, 7): org[3], (18, 7): org[0],
        (14, 8): org[0], (15, 8): org[4], (16, 8): wax[4], (17, 8): org[0],
        (14, 9): org[1], (16, 9): org[2],
    }
    for (fx, fy), fcol in flame_pixels.items():
        px(img, fx, fy, fcol)

    return img


def draw_pomegranate_bell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    crm = PAL["cream"]  # Cream felt pad ramp (#5e4f5c -> #faf3dc)
    brz = PAL["aka"]    # Crimson bronze ramp (#2b1430 -> #f0cc9c) with deep crimson-copper metallic range
    red = PAL["red"]    # Rich pomegranate crimson accents (#3a1030 -> #ee9a6a)

    # Opaque contact shadow beneath cream felt pad
    fill_ellipse(img, 16.0, 27.6, 13.4, 3.3, ink[1])
    fill_ellipse(img, 16.4, 28.0, 12.2, 2.7, ink[0])

    # Thick soft cream felt pad in 3/4 top-down perspective (rounded cushion ellipse y=20..29, x=2..29)
    pad_mask = set()
    for y in range(20, 30):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.0
            dy_top = (y - 23.8) / 3.9
            dy_bot = (y - 25.4) / 4.0
            if dx * dx + dy_top * dy_top <= 1.0 or (23 <= y <= 26 and abs(dx) <= 1.0) or dx * dx + dy_bot * dy_bot <= 1.0:
                if y <= 29:
                    pad_mask.add((x, y))

    for (x, y) in pad_mask:
        # Plush felt cushion shading: soft top plane (y<=25) and thick vertical felt edge (y>=26)
        dx = x - 15.5
        if y >= 27:
            col = crm[1] if x >= 17 else crm[2]
        elif y == 26:
            col = crm[3] if x < 15 else crm[2]
        else:
            # Top felt surface
            if x + y < 35:
                col = crm[6]
            elif x < 19 and y < 25:
                col = crm[5]
            else:
                col = crm[4]
        px(img, x, y, col)

    apply_material_outline(img, pad_mask, crm[0])

    # Subtle stitched felt border / soft plush dither on the cream pad rim
    for x in range(6, 26, 2):
        if (x, 26) in pad_mask and img.getpixel((x, 26)) != crm[0]:
            px(img, x, 26, crm[4] if x < 15 else crm[3])
    # Indented shadow depression on the felt cushion where the heavy bronze bell lip rests
    fill_ellipse(img, 15.5, 23.5, 9.8, 2.7, crm[2])
    fill_ellipse(img, 16.0, 23.8, 9.5, 2.5, crm[1])

    # Crimson bronze pomegranate bell resting lip-down on the cream felt pad:
    # Silhouette anatomy (3/4 top-down):
    # - Flared heavy lip resting on pad at y=21..25 (width ~19px: x=6..25)
    # - Waisted skirt flaring out above lip, swelling into plump pomegranate rounded shoulders (y=9..21, max width ~20px at y=14..16: x=6..25)
    # - Clearly visible 3/4 top shoulder dome & recessed calyx basin (y=8..13)
    # - Crown of FIVE blunt pomegranate calyx points rising around the top basin (y=3..10)
    bell_mask = set()
    for y in range(8, 26):
        # Pomegranate-bell profile: rounded bulbous shoulders + slightly flared heavy bronze lip at bottom
        if y <= 12:
            # Upper shoulder dome ellipse
            dy = (12.5 - y) / 4.5
            hw = 9.6 * math.sqrt(max(0.0, 1.0 - dy * dy))
        elif y <= 18:
            # Plump rounded pomegranate belly
            t = (y - 14.5) / 4.5
            hw = 9.8 - 1.1 * (t * t)
        elif y <= 20:
            # Slight waist above the bell lip
            hw = 8.5 + (y - 19) * 0.4
        else:
            # Flared bell lip resting into the felt pad (elliptical bottom curve in 3/4 view)
            if y <= 22:
                hw = 9.5
            else:
                dy = (y - 22.0) / 3.2
                hw = 9.5 * math.sqrt(max(0.0, 1.0 - dy * dy))

        xl = int(math.ceil(15.5 - hw))
        xr = int(math.floor(15.5 + hw))
        for x in range(xl, xr + 1):
            bell_mask.add((x, y))

    # Fill bell body with crimson bronze shading (combining aka & red crimson-bronze tones)
    for (x, y) in bell_mask:
        # 3D spherical/bell lighting from top-left (light source around x=10, y=10)
        lx = (x - 11.0) / 9.5
        ly = (y - 11.5) / 8.5
        d = math.sqrt(lx * lx + ly * ly)

        if y >= 22 and ((x - 15.5) / 9.0) ** 2 + ((y - 21.8) / 2.6) ** 2 >= 0.65:
            # Thick rolled bronze lip at base of bell (catches warm cream bounce + metallic rim highlight)
            if x < 12:
                col = brz[5]
            elif x < 18:
                col = brz[4]
            elif x < 22:
                col = brz[2]
            else:
                col = brz[1]
        else:
            # Rounded pomegranate shoulders & bell wall
            if d < 0.32:
                col = brz[6]  # Bright polished bronze highlight on upper-left shoulder
            elif d < 0.58:
                col = brz[5]
            elif d < 0.88:
                col = red[3] if y > 14 else brz[4]  # Rich crimson-bronze midtone
            elif d < 1.18:
                col = red[2]  # Deep pomegranate crimson shadow
            elif d < 1.45:
                col = brz[2]
            else:
                col = brz[1]  # Core shadow on right/lower-right curve
            # Subtle warm reflected light from cream felt pad along far right edge
            if x >= 23 and 14 <= y <= 21 and col == brz[1]:
                col = brz[2]
        px(img, x, y, col)

    # Subtle pomegranate-lobed vertical ribs & engraved temple band around the lower skirt
    # Engraved horizontal double ring above the flared lip
    for x in range(7, 25):
        rim_y = 20 + int(round(1.4 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 9.5) ** 2))))
        if (x, rim_y) in bell_mask:
            px(img, x, rim_y, brz[1] if x > 15 else brz[2])
        if (x, rim_y + 1) in bell_mask:
            px(img, x, rim_y + 1, brz[6] if x < 14 else (brz[4] if x < 20 else brz[2]))

    # Gentle vertical pomegranate lobe grooves down the rounded shoulders
    for lobe_x_top, lobe_x_bot in [(11, 10), (16, 16), (20, 21)]:
        for step in range(7):
            gy = 13 + step
            gx = int(round(lobe_x_top + (lobe_x_bot - lobe_x_top) * (step / 6.0)))
            if (gx, gy) in bell_mask:
                px(img, gx, gy, red[2] if gx < 17 else brz[1])
                if gx + 1 < 18 and (gx + 1, gy) in bell_mask:
                    px(img, gx + 1, gy, brz[5] if gy < 16 else brz[4])

    # Specular metallic hot-spot on top-left rounded shoulder
    px(img, 10, 11, brz[7])
    px(img, 11, 11, brz[7])
    px(img, 10, 12, brz[7])
    px(img, 9, 12, brz[6])
    px(img, 11, 12, brz[6])

    # Outline bell body with darkest crimson-bronze shade brz[0] (#2b1430)
    apply_material_outline(img, bell_mask, brz[0])

    # Crown of FIVE blunt pomegranate calyx points arranged in a 3/4 perspective ring at top (y=3..11)
    # Back-center & two side-back points first, then recessed bronze crown basin, then two front-facing blunt points!
    # 5 blunt points around ellipse center (15.5, 8.2), rx=4.8, ry=2.0:
    # 1: Back-center (x=15..16, tip y=3)
    # 2: Back-left   (x=10..12, tip y=4)
    # 3: Back-right  (x=19..21, tip y=4)
    # 4: Front-left  (x=11..14, tip y=5, base y=10)
    # 5: Front-right (x=17..20, tip y=5, base y=10)

    # First carve the 3/4 top crown collar / recessed calyx basin on top of the rounded shoulders (y=7..11, x=10..21)
    for y in range(7, 12):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.4
            dy = (y - 9.0) / 2.1
            if dx * dx + dy * dy <= 1.0:
                if dy < 0.1:
                    px(img, x, y, brz[1])  # Shaded inner wall of calyx cup
                else:
                    px(img, x, y, brz[2] if x > 15 else red[2])

    def draw_blunt_point(cols_spec):
        for (cx, cy), ccol in cols_spec.items():
            px(img, cx, cy, ccol)

    # 1. Back-center blunt point (x=14..17, y=3..8)
    draw_blunt_point({
        (15, 3): brz[0], (16, 3): brz[0],
        (14, 4): brz[0], (15, 4): brz[5], (16, 4): brz[4], (17, 4): brz[0],
        (14, 5): brz[0], (15, 5): brz[4], (16, 5): red[2], (17, 5): brz[0],
        (14, 6): brz[1], (15, 6): red[2], (16, 6): brz[1], (17, 6): brz[0],
        (15, 7): brz[1], (16, 7): brz[1],
    })

    # 2. Left-outer blunt point (x=9..12, y=4..9) - catches strong top-left light
    draw_blunt_point({
        (10, 4): brz[0], (11, 4): brz[0],
        (9, 5): brz[0], (10, 5): brz[7], (11, 5): brz[5], (12, 5): brz[0],
        (9, 6): brz[0], (10, 6): brz[6], (11, 6): brz[4], (12, 6): brz[1],
        (9, 7): brz[0], (10, 7): brz[5], (11, 7): red[3], (12, 7): brz[1],
        (10, 8): brz[4], (11, 8): brz[3],
    })

    # 3. Right-outer blunt point (x=19..22, y=4..9) - shaded side
    draw_blunt_point({
        (20, 4): brz[0], (21, 4): brz[0],
        (19, 5): brz[0], (20, 5): brz[4], (21, 5): brz[2], (22, 5): brz[0],
        (19, 6): brz[1], (20, 6): red[2], (21, 6): brz[2], (22, 6): brz[0],
        (19, 7): brz[1], (20, 7): brz[2], (21, 7): brz[1], (22, 7): brz[0],
        (20, 8): brz[2], (21, 8): brz[1],
    })

    # Dark interior hollow of the pomegranate crown center (3/4 top plane clearly visible inside the 5 points!)
    for (hx, hy) in [(13, 7), (14, 7), (15, 7), (16, 7), (17, 7), (18, 7),
                     (13, 8), (14, 8), (15, 8), (16, 8), (17, 8), (18, 8)]:
        px(img, hx, hy, brz[0] if hy == 7 else brz[1])
    # Small bronze suspension boss / stamen bump inside the crown center
    px(img, 15, 7, brz[4])
    px(img, 16, 7, brz[2])

    # 4. Front-left blunt point (x=11..14, y=5..10) - overlaps front rim of crown
    draw_blunt_point({
        (12, 5): brz[0], (13, 5): brz[0],
        (11, 6): brz[0], (12, 6): brz[7], (13, 6): brz[5], (14, 6): brz[0],
        (11, 7): brz[0], (12, 7): brz[6], (13, 7): brz[4], (14, 7): brz[0],
        (11, 8): brz[1], (12, 8): brz[5], (13, 8): red[3], (14, 8): brz[1],
        (12, 9): brz[5], (13, 9): brz[4], (14, 9): brz[2],
    })

    # 5. Front-right blunt point (x=17..20, y=5..10) - overlaps front-right rim of crown
    draw_blunt_point({
        (18, 5): brz[0], (19, 5): brz[0],
        (17, 6): brz[0], (18, 6): brz[5], (19, 6): brz[3], (20, 6): brz[0],
        (17, 7): brz[0], (18, 7): brz[4], (19, 7): red[2], (20, 7): brz[0],
        (17, 8): brz[1], (18, 8): red[3], (19, 8): brz[2], (20, 8): brz[1],
        (17, 9): brz[2], (18, 9): brz[3], (19, 9): brz[2],
    })

    # Molded collar ring connecting the 5-point crown smoothly onto the rounded pomegranate shoulders
    collar_front = [
        (10, 9, brz[4]), (11, 9, brz[5]), (12, 10, brz[6]), (13, 10, brz[5]),
        (14, 10, brz[4]), (15, 9, brz[1]), (16, 9, brz[1]),
        (15, 10, brz[5]), (16, 10, brz[4]), (17, 10, red[3]),
        (18, 10, brz[3]), (19, 10, brz[2]), (20, 9, brz[2]), (21, 9, brz[1]),
    ]
    for (cx, cy, ccol) in collar_front:
        px(img, cx, cy, ccol)

    return img


def validate_sprite(sprite_id, img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-bowing-ibis": draw_bowing_ibis(),
        "fa-temple-braided-wax-lamp": draw_braided_wax_lamp(),
        "fa-temple-pomegranate-bell": draw_pomegranate_bell(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()