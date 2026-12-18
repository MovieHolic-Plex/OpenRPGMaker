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


def hex_to_rgba(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img: Image.Image, x: int, y: int, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)
    else:
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")


def validate_image(img: Image.Image, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_leather_bow_case() -> Image.Image:
    """
    32x16 px, strict 3/4 top-down view:
    Long narrow oxblood leather bow case lying straight horizontally on the floor,
    D-shaped profile tailored to hold a curved bow (gently arched back spine,
    straight lower edge), closed reinforced leather cap on the left, two vertical
    cinch straps with gleaming brass buckles, a tan carrying sling strap lying
    in front on the ground, and a collared open right end with a recurve wooden
    bow tip, horn nock, and taut bowstring sticking out.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    maple = PAL["maple"]
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    fwood = PAL["floorwood"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the horizontal scabbard body
    put_px(img, 1, 10, ink[0])
    draw.rectangle([2, 11, 24, 11], fill=ink[0])
    put_px(img, 25, 10, ink[0])

    # 2. Horizontal bow-shaped leather case profile (x = 1..23)
    # Straight string-side base (y_bot = 10) + gently arched bow-spine top edge
    def y_top_for(x: int) -> int:
        if x <= 2:
            return 5
        if x <= 4:
            return 4
        if x <= 8:
            return 3
        if x <= 18:
            return 2
        return 3

    # Left closed reinforced saddle-leather end cap (x = 1..4)
    put_px(img, 1, 5, cha[0])
    put_px(img, 1, 6, cha[3])
    put_px(img, 1, 7, cha[2])
    put_px(img, 1, 8, cha[1])
    put_px(img, 1, 9, cha[0])

    for x in range(2, 5):
        yt = y_top_for(x)
        put_px(img, x, yt, cha[0])
        for y in range(yt + 1, 10):
            if y == yt + 1:
                c = cha[4] if x < 4 else cha[2]
            elif y <= 6:
                c = cha[3] if x < 4 else cha[1]
            elif y <= 8:
                c = cha[2] if x < 4 else cha[1]
            else:
                c = cha[1]
            put_px(img, x, y, c)
        put_px(img, x, 10, cha[0])
    # Brass stud rivet on the end cap
    put_px(img, 3, 6, yellow[4])

    # Main oxblood leather bow case body (x = 5..21)
    # Top plane: y = yt+1 .. 6 (clearly visible ~45% height)
    # 3/4 vertical front face: y = 7 .. 9
    for x in range(5, 22):
        yt = y_top_for(x)
        put_px(img, x, yt, maple[0])

        for y in range(yt + 1, 6):
            if y == yt + 1:
                c = maple[5] if 9 <= x <= 14 else maple[4]
            elif y == 4 and 6 <= x <= 13:
                c = maple[4]
            else:
                c = maple[3]
            put_px(img, x, y, c)

        # Stitched welt seam along the 3/4 ridge at y = 6
        welt_col = maple[4] if (x % 2 == 1) else maple[2]
        if 10 <= x <= 15 and (x % 2 == 1):
            welt_col = maple[5]
        put_px(img, x, 6, welt_col)

        # 3/4 vertical front wall (y = 7..9), shaded toward right & bottom
        put_px(img, x, 7, maple[2])
        put_px(img, x, 8, maple[2] if x <= 13 else maple[1])
        put_px(img, x, 9, maple[1])
        put_px(img, x, 10, maple[0])

    # Subtle leather grain flecks on top plane
    put_px(img, 11, 5, maple[2])
    put_px(img, 15, 4, maple[2])
    put_px(img, 20, 5, maple[2])

    # Rolled dark-leather mouth collar on the open right end (x = 22..23)
    for x in (22, 23):
        put_px(img, x, 3, cha[0])
        put_px(img, x, 4, cha[4] if x == 22 else cha[3])
        put_px(img, x, 5, cha[3])
        put_px(img, x, 6, cha[3] if x == 22 else cha[2])
        put_px(img, x, 7, cha[2])
        put_px(img, x, 8, cha[2] if x == 22 else cha[1])
        put_px(img, x, 9, cha[1])
        put_px(img, x, 10, cha[0])

    # Open mouth hollow visible in 3/4 perspective at x = 24
    put_px(img, 24, 3, cha[0])
    for y in range(4, 10):
        put_px(img, 24, y, ink[0])
    put_px(img, 24, 10, cha[0])

    # 3. Two vertical tan leather cinch straps + 3x3 brass buckles on front ridge
    for sx, is_left in ((8, True), (17, False)):
        for dx in (0, 1):
            x = sx + dx
            yt = y_top_for(x)
            put_px(img, x, yt, cedar[0])
            put_px(img, x, 3, (cedar[5] if dx == 0 else cedar[4]) if is_left else (cedar[4] if dx == 0 else cedar[3]))
            put_px(img, x, 4, (cedar[4] if dx == 0 else cedar[3]) if is_left else (cedar[3] if dx == 0 else cedar[2]))
            put_px(img, x, 5, cedar[3] if dx == 0 else cedar[2])
            put_px(img, x, 9, cedar[2] if dx == 0 else cedar[1])
            put_px(img, x, 10, cedar[0])

        # Gleaming 3x3 brass buckle centered over the front ridge (y = 6..8)
        bx = sx - 1
        put_px(img, bx + 0, 6, yellow[4])
        put_px(img, bx + 1, 6, yellow[5])
        put_px(img, bx + 2, 6, yellow[3])

        put_px(img, bx + 0, 7, yellow[3])
        put_px(img, bx + 1, 7, cedar[2] if is_left else cedar[1])
        put_px(img, bx + 2, 7, yellow[2])

        put_px(img, bx + 0, 8, yellow[2])
        put_px(img, bx + 1, 8, yellow[3])
        put_px(img, bx + 2, 8, yellow[1])

    # 4. Tan leather carrying shoulder strap resting flat on the floor in front (y = 11..14)
    # Left strap bend (x = 7..8)
    put_px(img, 7, 11, cedar[0])
    put_px(img, 8, 11, cedar[3])
    put_px(img, 7, 12, cedar[0])
    put_px(img, 8, 12, cedar[4])
    put_px(img, 8, 13, cedar[0])

    # Horizontal carrying strap span (x = 9..17), leaving y=11 as dark floor gap ink[0]
    for x in range(9, 18):
        put_px(img, x, 12, cedar[5] if x <= 11 else cedar[4])
        put_px(img, x, 13, cedar[3] if x <= 12 else cedar[2])
        put_px(img, x, 14, cedar[0])

    # Small brass adjuster buckle on the carrying strap (x = 13..14)
    put_px(img, 13, 12, yellow[5])
    put_px(img, 14, 12, yellow[3])
    put_px(img, 13, 13, yellow[3])
    put_px(img, 14, 13, yellow[1])
    put_px(img, 13, 14, yellow[0])
    put_px(img, 14, 14, yellow[0])

    # Right strap bend (x = 18..19)
    put_px(img, 18, 11, cedar[2])
    put_px(img, 19, 11, cedar[0])
    put_px(img, 18, 12, cedar[3])
    put_px(img, 19, 12, cedar[0])
    put_px(img, 18, 13, cedar[0])
    put_px(img, 19, 13, ink[0])

    # 5. Carved wooden recurve bow tip + horn nock + taut bowstring sticking out (x = 24..30)
    # Emerging from inside the open throat at x = 24
    put_px(img, 24, 4, fwood[3])
    put_px(img, 24, 5, fwood[2])
    put_px(img, 24, 6, fwood[1])
    put_px(img, 24, 8, cream[3])

    # x = 25
    put_px(img, 25, 3, fwood[0])
    put_px(img, 25, 4, fwood[4])
    put_px(img, 25, 5, fwood[3])
    put_px(img, 25, 6, fwood[0])
    put_px(img, 25, 7, ink[0])
    put_px(img, 25, 8, cream[4])
    put_px(img, 25, 9, cream[0])

    # x = 26
    put_px(img, 26, 3, fwood[0])
    put_px(img, 26, 4, fwood[5])
    put_px(img, 26, 5, fwood[3])
    put_px(img, 26, 6, fwood[0])
    put_px(img, 26, 7, cream[4])
    put_px(img, 26, 8, cream[0])

    # x = 27 (limb sweeps upward into recurve curve)
    put_px(img, 27, 2, fwood[0])
    put_px(img, 27, 3, fwood[5])
    put_px(img, 27, 4, fwood[4])
    put_px(img, 27, 5, fwood[2])
    put_px(img, 27, 6, fwood[0])
    put_px(img, 27, 7, cream[5])
    put_px(img, 27, 8, cream[0])

    # x = 28
    put_px(img, 28, 2, fwood[0])
    put_px(img, 28, 3, fwood[5])
    put_px(img, 28, 4, fwood[3])
    put_px(img, 28, 5, fwood[0])
    put_px(img, 28, 6, cream[5])
    put_px(img, 28, 7, cream[0])

    # x = 29 (carved pale horn nock + string notch)
    put_px(img, 29, 1, wood[0])
    put_px(img, 29, 2, cream[5])
    put_px(img, 29, 3, cream[4])
    put_px(img, 29, 4, wood[0])
    put_px(img, 29, 5, cream[3])
    put_px(img, 29, 6, cream[0])

    # x = 30 (recurve horn tip point)
    put_px(img, 30, 1, wood[0])
    put_px(img, 30, 2, cream[4])
    put_px(img, 30, 3, wood[0])

    return img


def draw_blanket_poncho() -> Image.Image:
    """
    32x32 px, strict 3/4 top-down view:
    A square forest-green woven wool poncho lying completely flat on the floor
    (subtle 3/4 trapezoidal foreshortening + front wool thickness edge, zero hood
    or standing shape), short knotted cream wool fringe along the front and back
    hems, traditional lodge stripe pattern in cream, oxblood red, and ochre gold,
    and a leather-trimmed dark V-neck opening + laced vertical chest slit right
    in the middle.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    green = PAL["green"]
    foliage = PAL["foliage"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    ink = PAL["ink"]

    def bounds_for_y(y: int):
        # Gentle 1px 3/4 perspective taper toward the back edge
        if y <= 10:
            return 4, 27
        return 3, 28

    # 1. Foreshortened back-hem cream fringe flat on the floor (y = 2..3, x = 4..27)
    for x in range(4, 28):
        slot = (x - 4) % 3
        if x in (4, 27):
            put_px(img, x, 2, cream[0])
            put_px(img, x, 3, cream[1])
        elif slot in (0, 1):
            put_px(img, x, 2, cream[0] if x >= 22 else cream[1])
            if x < 13:
                c = cream[5] if slot == 0 else cream[4]
            elif x < 21:
                c = cream[4] if slot == 0 else cream[3]
            else:
                c = cream[3] if slot == 0 else cream[2]
            put_px(img, x, 3, c)
        else:
            put_px(img, x, 2, cream[0])
            put_px(img, x, 3, cream[0])

    # 2. Main flat wool poncho top surface (y = 4..23) + right-side contact shadow
    for y in range(4, 24):
        xl, xr = bounds_for_y(y)

        # Right-side floor contact shadow (top-left light -> shadow cast bottom-right)
        if y >= 5:
            put_px(img, xr + 1, y, ink[0])

        for x in range(xl, xr + 1):
            # Material outline along outer edges
            if y == 4 or x == xl or x == xr:
                put_px(img, x, y, green[0])
                continue

            # Left lit wool selvedge & right shaded wool selvedge
            if x == xl + 1:
                put_px(img, x, y, green[4] if y <= 12 else green[3])
                continue
            if x == xr - 1:
                put_px(img, x, y, green[1])
                continue

            # Directional top-left lighting + two gentle flat diagonal cloth ripples
            light_zone = 0 if (x + y < 25) else (1 if (x + y < 38) else 2)
            ripple = 0
            if (x + y) in (20, 21) or (x - y) in (7, 8):
                ripple = 1  # soft flat fold crest
            elif (x + y) == 22 or (x - y) == 9:
                ripple = -1  # soft flat fold trough

            # Upper & lower horizontal lodge stripe bands (y = 6..8 and y = 20..22)
            if y in (6, 20):
                idx = 5 if light_zone == 0 else (4 if light_zone == 1 else 3)
                idx = max(2, min(6, idx + ripple))
                put_px(img, x, y, cream[idx])
            elif y in (7, 21):
                if x in (6, 10, 14, 18, 22, 25):
                    y_idx = 4 if light_zone == 0 else (3 if light_zone == 1 else 2)
                    put_px(img, x, y, yellow[y_idx])
                else:
                    m_idx = 4 if light_zone == 0 else (3 if light_zone == 1 else 2)
                    m_idx = max(1, min(5, m_idx + ripple))
                    put_px(img, x, y, maple[m_idx])
            elif y in (8, 22):
                idx = 4 if light_zone == 0 else (3 if light_zone == 1 else 2)
                idx = max(1, min(5, idx + ripple))
                put_px(img, x, y, cream[idx])
            # Mid-field twin lodge accent pinstripes (y = 13..14) flanking central neck slit
            elif y == 13 and (x <= 11 or x >= 20):
                put_px(img, x, y, yellow[4] if x <= 11 else yellow[3])
            elif y == 14 and (x <= 11 or x >= 20):
                put_px(img, x, y, maple[3] if x <= 11 else maple[2])
            # Subtle vertical border weave ticks inside selvedges
            elif 9 <= y <= 19 and (x == xl + 2 or x == xr - 2) and (y % 2 == 1):
                put_px(img, x, y, foliage[2] if x == xr - 2 else foliage[3])
            else:
                # Forest-green woven wool field with twill weave texture & flat cloth volume
                g_idx = 3 if light_zone == 0 else (2 if light_zone == 1 else 1)
                g_idx = max(1, min(4, g_idx + ripple))
                # Subtle diagonal wool twill texture
                if ((x * 3 + y * 2) % 7 == 0) and g_idx >= 2:
                    col = foliage[g_idx]
                else:
                    col = green[g_idx]
                put_px(img, x, y, col)

    # 3. 3/4 Front folded wool blanket edge thickness (y = 24..25, x = 3..28)
    for x in range(3, 29):
        if x in (3, 28):
            put_px(img, x, 24, green[0])
            put_px(img, x, 25, green[0])
        else:
            # Front edge of thick folded wool hem, shaded darker toward right
            if x < 14:
                c24 = green[2] if (x % 4 != 0) else green[1]
            elif x < 22:
                c24 = green[1]
            else:
                c24 = foliage[1]
            put_px(img, x, 24, c24)
            put_px(img, x, 25, green[0])
    put_px(img, 29, 24, ink[0])
    put_px(img, 29, 25, ink[0])

    # 4. Short cream wool fringe tassels along front hem resting on the floor (y = 26..29)
    for x in range(3, 29):
        if x in (3, 28):
            put_px(img, x, 26, cream[0])
            put_px(img, x, 27, cream[0])
            put_px(img, x, 28, ink[0])
            continue

        slot = (x - 4) % 3
        if slot in (0, 1):
            # Plump knotted tassel head at y = 26 + strand at y = 27
            if x < 13:
                k_col = cream[5] if slot == 0 else cream[4]
                s_col = cream[4] if slot == 0 else cream[3]
                t_col = cream[3]
            elif x < 21:
                k_col = cream[4] if slot == 0 else cream[3]
                s_col = cream[3] if slot == 0 else cream[2]
                t_col = cream[2]
            else:
                k_col = cream[3] if slot == 0 else cream[2]
                s_col = cream[2] if slot == 0 else cream[1]
                t_col = cream[1]

            put_px(img, x, 26, k_col)
            put_px(img, x, 27, s_col)
            if slot == 0:
                # Slightly longer strand tip with proper dark ramp outline + floor shadow
                put_px(img, x, 28, t_col)
                put_px(img, x, 29, cream[0])
            else:
                put_px(img, x, 28, cream[0])
                put_px(img, x, 29, ink[0])
        else:
            # Dark recessed interval between individual wool tassels
            put_px(img, x, 26, cream[1])
            put_px(img, x, 27, cream[0])
            put_px(img, x, 28, ink[0])
            put_px(img, x, 29, ink[0])

    put_px(img, 29, 26, ink[0])
    put_px(img, 29, 27, ink[0])
    put_px(img, 29, 28, ink[0])

    # 5. Central flat poncho V-neck opening & laced vertical slit (x = 12..19, y = 10..19)
    # Top outline of flat stitched leather collar placket
    for x in range(13, 19):
        put_px(img, x, 10, cha[0])

    # Upper collar binding (y = 11)
    put_px(img, 12, 11, cha[0])
    put_px(img, 13, 11, cedar[4])
    put_px(img, 14, 11, cedar[4])
    put_px(img, 15, 11, cedar[4])
    put_px(img, 16, 11, cedar[3])
    put_px(img, 17, 11, cedar[3])
    put_px(img, 18, 11, cedar[2])
    put_px(img, 19, 11, cha[0])

    # 1px 3/4 inner collar thickness rim at top of neck opening (y = 12)
    put_px(img, 12, 12, cha[0])
    put_px(img, 13, 12, cedar[4])
    for x in range(14, 18):
        put_px(img, x, 12, cha[1])
    put_px(img, 18, 12, cedar[2])
    put_px(img, 19, 12, cha[0])

    # Open dark neck hole showing floor underneath (y = 13)
    put_px(img, 12, 13, cha[0])
    put_px(img, 13, 13, cedar[4])
    for x in range(14, 18):
        put_px(img, x, 13, ink[0])
    put_px(img, 18, 13, cedar[2])
    put_px(img, 19, 13, cha[0])

    # V-neck taper into chest slit (y = 14)
    put_px(img, 12, 14, cha[0])
    put_px(img, 13, 14, cedar[3])
    put_px(img, 14, 14, cha[1])
    put_px(img, 15, 14, ink[0])
    put_px(img, 16, 14, ink[0])
    put_px(img, 17, 14, cha[1])
    put_px(img, 18, 14, cedar[2])
    put_px(img, 19, 14, cha[0])

    # Vertical chest slit with flat leather binding & cream cross-ties (y = 15..17)
    put_px(img, 13, 15, cha[0])
    put_px(img, 14, 15, cedar[3])
    put_px(img, 15, 15, ink[0])
    put_px(img, 16, 15, cream[4])
    put_px(img, 17, 15, cedar[2])
    put_px(img, 18, 15, cha[0])

    put_px(img, 13, 16, cha[0])
    put_px(img, 14, 16, cedar[3])
    put_px(img, 15, 16, ink[0])
    put_px(img, 16, 16, cha[0])
    put_px(img, 17, 16, cedar[2])
    put_px(img, 18, 16, cha[0])

    put_px(img, 13, 17, cha[0])
    put_px(img, 14, 17, cedar[3])
    put_px(img, 15, 17, ink[0])
    put_px(img, 16, 17, cream[3])
    put_px(img, 17, 17, cedar[1])
    put_px(img, 18, 17, cha[0])

    # Bottom placket reinforcement point (y = 18..19)
    put_px(img, 14, 18, cha[0])
    put_px(img, 15, 18, cedar[2])
    put_px(img, 16, 18, cedar[1])
    put_px(img, 17, 18, cha[0])

    put_px(img, 15, 19, cha[0])
    put_px(img, 16, 19, cha[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-leather-bow-case", (32, 16), draw_leather_bow_case()),
        ("fa-lodge-blanket-poncho", (32, 32), draw_blanket_poncho()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()