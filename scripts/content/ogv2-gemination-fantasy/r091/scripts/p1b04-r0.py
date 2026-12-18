import math
import os
import pathlib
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


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgba(c)[:3] for ramp in PALETTE.values() for c in ramp
}


def ramp_rgba(name: str) -> list[tuple[int, int, int, int]]:
    return [hex_to_rgba(c) for c in PALETTE[name]]


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_giants_ladle() -> Image.Image:
    """48x16 px: Giant's copper soup ladle lying bowl-up with deep oval hollow at left
    and broad flat handle ending in a hook at right."""
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cp = ramp_rgba("orange")  # 0..5 dark-to-light copper
    sh0 = hex_to_rgba(PALETTE["ink"][0])
    sh1 = hex_to_rgba(PALETTE["pavement"][0])

    # 1. Contact shadow under bowl belly and resting handle
    draw.line([(7, 15), (17, 15)], fill=sh0)
    set_px(img, 6, 15, sh1)
    set_px(img, 18, 15, sh1)
    draw.line([(16, 14), (20, 14)], fill=sh0)
    set_px(img, 21, 14, sh1)

    draw.line([(23, 13), (43, 13)], fill=sh0)
    set_px(img, 22, 13, sh1)
    set_px(img, 44, 13, sh1)
    set_px(img, 44, 12, sh0)
    set_px(img, 45, 11, sh1)

    # 2. Copper bowl mask (3/4 top-down oval rim + deep rounded front belly)
    bowl_mask: set[tuple[int, int]] = set()
    rim_mask: set[tuple[int, int]] = set()
    hollow_mask: set[tuple[int, int]] = set()

    for y in range(1, 15):
        for x in range(1, 23):
            d_rim = ((x - 11.5) / 10.6) ** 2 + ((y - 5.7) / 4.6) ** 2
            d_belly = ((x - 11.5) / 9.8) ** 2 + ((y - 8.4) / 6.0) ** 2
            if d_rim <= 1.0 or (y >= 6 and d_belly <= 1.0):
                bowl_mask.add((x, y))
            if d_rim <= 1.0:
                rim_mask.add((x, y))
            d_hol = ((x - 11.5) / 8.2) ** 2 + ((y - 5.8) / 2.95) ** 2
            if d_hol <= 1.0:
                hollow_mask.add((x, y))

    # Draw bowl exterior belly & outer outline
    for x, y in sorted(bowl_mask):
        is_outline = any(
            (nx, ny) not in bowl_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline and not (x >= 21 and 6 <= y <= 10):
            set_px(img, x, y, cp[0])
            continue

        if (x, y) not in rim_mask:
            # Front 3/4 exterior belly of the ladle bowl (lit from top-left)
            if y >= 13 or x >= 18:
                col = cp[1]
            elif x <= 8 and y <= 11:
                col = cp[4]
            elif x <= 13 and y <= 12:
                col = cp[3]
            elif x <= 16:
                col = cp[2]
            else:
                col = cp[1]
            set_px(img, x, y, col)

    # Specular & hammered copper texture on front belly
    set_px(img, 5, 10, cp[5])
    set_px(img, 6, 10, cp[5])
    set_px(img, 8, 11, cp[4])
    set_px(img, 10, 12, cp[2])
    set_px(img, 13, 11, cp[3])

    # Draw flat/rounded rim lip around hollow
    for x, y in sorted(rim_mask - hollow_mask):
        is_outer = any(
            (nx, ny) not in bowl_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer and not (x >= 21 and 6 <= y <= 10):
            set_px(img, x, y, cp[0])
            continue
        # Rim top plane catches bright top-left light and gleams along front lip ridge
        if y <= 4 and x <= 13:
            col = cp[5] if (5 <= x <= 11 and y == 2) else cp[4]
        elif y >= 9 and 5 <= x <= 14:
            col = cp[5] if (6 <= x <= 10 and y == 9) else cp[4]
        elif x <= 16:
            col = cp[3]
        else:
            col = cp[2]
        set_px(img, x, y, col)

    # Draw deep concave oval hollow (cast shadow under top-left inner wall, lit lower-right slope)
    for x, y in sorted(hollow_mask):
        is_inner_top_edge = (x, y - 1) not in hollow_mask or (x - 1, y) not in hollow_mask
        if is_inner_top_edge and y <= 5 and x <= 15:
            col = cp[0] if (y <= 4 and x <= 13) else cp[1]
        else:
            t = ((x - 4.0) / 15.0) * 0.52 + ((y - 3.0) / 5.2) * 0.62
            if t < 0.30:
                col = cp[1]
            elif t < 0.54:
                col = cp[2]
            elif t < 0.76:
                col = cp[3]
            else:
                col = cp[4]
        set_px(img, x, y, col)

    # Inner bounce highlight on lower-right concave wall & hammered inner detail
    set_px(img, 16, 6, cp[5])
    set_px(img, 17, 6, cp[5])
    set_px(img, 15, 7, cp[4])
    set_px(img, 10, 6, cp[2])
    set_px(img, 8, 5, cp[1])

    # 3. Flared riveted handle bracket (x = 20..23)
    for x in range(20, 24):
        set_px(img, x, 5, cp[0])
        set_px(img, x, 6, cp[4])
        set_px(img, x, 7, cp[3])
        set_px(img, x, 8, cp[3])
        set_px(img, x, 9, cp[4] if x >= 22 else cp[3])
        set_px(img, x, 10, cp[2] if x <= 21 else cp[1])
        set_px(img, x, 11, cp[0])

    # Two copper rivets joining handle to bowl rim
    set_px(img, 21, 6, cp[5])
    set_px(img, 21, 7, cp[1])
    set_px(img, 21, 9, cp[5])
    set_px(img, 21, 10, cp[1])

    # 4. Broad flat handle shaft (x = 23..36) showing 4px-tall top plane + front edge
    for x in range(23, 37):
        set_px(img, x, 6, cp[0])
        set_px(img, x, 7, cp[5] if 25 <= x <= 31 else cp[4])
        set_px(img, x, 8, cp[4] if (27 <= x <= 30 or 34 <= x <= 35) else cp[3])
        set_px(img, x, 9, cp[4] if (26 <= x <= 29 or x == 34) else cp[3])
        set_px(img, x, 10, cp[4] if x <= 33 else cp[3])
        set_px(img, x, 11, cp[2] if x <= 27 else cp[1])
        set_px(img, x, 12, cp[0])

    # Subtle hammered copper marks on flat handle face
    set_px(img, 25, 9, cp[2])
    set_px(img, 32, 8, cp[2])

    # 5. Broad 3D J-hook curving upward and curling back left at right end (x = 37..46, y = 1..12)
    hook_grid = [
        "..000000..",  # y = 1
        ".05544330.",  # y = 2
        "0542124420",  # y = 3
        "0210005420",  # y = 4
        ".00..05420",  # y = 5
        ".....04320",  # y = 6
        "0000044320",  # y = 7
        "4444443310",  # y = 8
        "3333333210",  # y = 9
        "444433210.",  # y = 10
        "11111110..",  # y = 11
        "0000000...",  # y = 12
    ]
    for dy, row in enumerate(hook_grid):
        y = 1 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                set_px(img, 37 + dx, y, cp[int(ch)])

    return img


def draw_forked_anvil() -> Image.Image:
    """32x32 px: Iron anvil with a silver striking face split into two parallel prongs
    at one end, a pinched black waist and a broad square foot."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = ramp_rgba("steel")  # 0..6 silver/steel striking face
    ir = ramp_rgba("kuro")   # 0..7 dark forged iron body/waist/foot
    sh0 = hex_to_rgba(PALETTE["ink"][0])
    sh1 = hex_to_rgba(PALETTE["pavement"][0])

    # 1. Ground contact shadow around broad square foot
    draw.line([(5, 30), (24, 30)], fill=sh0)
    set_px(img, 4, 30, sh1)
    set_px(img, 25, 30, sh1)
    set_px(img, 24, 29, sh0)
    set_px(img, 25, 29, sh1)
    set_px(img, 24, 28, sh1)

    # 2. Broad square foot (3/4 top-down rectangular base: top shelf y=20..25, front face y=26..29)
    draw.line([(4, 20), (22, 20)], fill=ir[0])
    for y in range(21, 23):
        set_px(img, 4, y, ir[0])
        set_px(img, 22, y, ir[0])
        for x in range(5, 22):
            col = ir[4] if x <= 7 else (ir[3] if x <= 14 else ir[2])
            set_px(img, x, y, col)

    for y in range(23, 26):
        set_px(img, 3, y, ir[0])
        set_px(img, 23, y, ir[0])
        for x in range(4, 23):
            if y == 25:
                # Front horizontal bevel edge of the square foot's top plane
                col = ir[4] if x <= 14 else (ir[3] if x <= 20 else ir[2])
            else:
                col = ir[4] if (x <= 6 and y == 23) else (ir[3] if x <= 15 else ir[2])
            set_px(img, x, y, col)

    # Corner anchor lug rivets on the broad square foot's top plane
    set_px(img, 5, 22, ir[4])
    set_px(img, 5, 23, ir[1])
    set_px(img, 20, 22, ir[3])
    set_px(img, 20, 23, ir[1])
    set_px(img, 5, 24, ir[4])
    set_px(img, 21, 24, ir[1])

    # Chunky front vertical block face of broad square foot (y = 26..29)
    for y in range(26, 29):
        set_px(img, 3, y, ir[0])
        set_px(img, 23, y, ir[0])
        for x in range(4, 23):
            if y == 26:
                col = ir[3] if x <= 6 else (ir[2] if x <= 15 else ir[1])
            elif y == 27:
                col = ir[3] if x <= 5 else (ir[2] if x <= 12 else ir[1])
            else:
                if 11 <= x <= 15:
                    col = ir[0]  # Subtle recessed arch shadow under center of foot
                else:
                    col = ir[2] if x <= 5 else (ir[1] if x <= 16 else ir[0])
            set_px(img, x, y, col)
    draw.line([(3, 29), (23, 29)], fill=ir[0])

    # 3. Pinched black waist (y = 15..23), dramatically narrowing at y = 18..19
    waist_spans = {
        15: (3, 24),
        16: (5, 22),
        17: (7, 19),
        18: (8, 18),
        19: (8, 18),
        20: (7, 19),
        21: (6, 20),
        22: (6, 20),
    }
    for y, (x0, x1) in waist_spans.items():
        set_px(img, x0, y, ir[0])
        set_px(img, x1, y, ir[0])
        for x in range(x0 + 1, x1):
            if y == 15:
                col = ir[1] if x <= 7 else ir[0]
            elif y == 16:
                col = ir[2] if x == 6 else (ir[1] if x <= 11 else ir[0])
            elif y in (17, 18, 19, 20):
                if x == x0 + 1 or x == x0 + 2:
                    col = ir[3] if (y in (19, 20) and x == x0 + 2) else ir[2]
                elif x <= (x0 + x1) // 2 + 1:
                    col = ir[1]
                else:
                    col = ir[0]
            elif y == 21:
                col = ir[2] if x <= 11 else (ir[1] if x <= 16 else ir[0])
            else:
                col = ir[1] if x <= 12 else ir[0]
            set_px(img, x, y, col)
    # Front base seam where pinched waist meets top of broad square foot
    draw.line([(7, 23), (19, 23)], fill=ir[0])

    # 4. Silver striking face split into two parallel prongs at right end (x = 2..29, y = 2..15)
    # Top outline & left heel outline
    draw.line([(3, 2), (28, 2)], fill=st[0])
    draw.line([(2, 3), (2, 14)], fill=st[0])

    # Main solid left striking table top plane (x = 3..18, y = 3..13)
    for y in range(3, 14):
        for x in range(3, 19):
            if y == 3 or x == 3 or y == 13:
                col = st[6] if (x <= 15 or y == 3) else st[5]
            elif x + y >= 24:
                col = st[4]
            else:
                col = st[5]
            set_px(img, x, y, col)

    # Brushed diagonal specular highlights across striking face
    for k in range(6):
        set_px(img, 11 - k, 4 + k, st[6])
        set_px(img, 12 - k, 4 + k, st[6])
    for k in range(5):
        set_px(img, 16 - k, 4 + k, st[6])
    set_px(img, 14, 11, st[3])
    set_px(img, 15, 11, st[6])

    # Classic square hardy hole & round pritchel hole on left heel
    for hy in range(6, 9):
        for hx in range(5, 8):
            set_px(img, hx, hy, st[0])
    set_px(img, 7, 7, st[1])
    set_px(img, 6, 8, st[1])
    set_px(img, 7, 8, st[2])
    set_px(img, 8, 7, st[6])
    set_px(img, 8, 8, st[6])
    set_px(img, 6, 9, st[6])
    set_px(img, 7, 9, st[6])

    set_px(img, 10, 5, st[1])
    set_px(img, 11, 6, st[6])

    # Rear (upper) parallel prong (x = 19..29, y = 2..7)
    for y in range(3, 6):
        set_px(img, 29, y, st[0])
        for x in range(19, 29):
            if y == 3:
                col = st[6] if x <= 23 else st[5]
            elif y == 5:
                col = st[5] if x <= 24 else st[4]
            else:
                col = st[5] if x <= 25 else st[4]
            set_px(img, x, y, col)
    set_px(img, 22, 4, st[6])
    set_px(img, 21, 5, st[6])

    # Rear prong vertical front face visible inside the fork gap (y = 6..7)
    set_px(img, 29, 6, st[0])
    for x in range(19, 29):
        set_px(img, x, 6, st[3] if x <= 24 else st[2])
        set_px(img, x, 7, st[0])

    # Inner fork crotch wall (x = 18..20, y = 6..10), leaving x = 21..29, y = 8..9 fully open
    set_px(img, 18, 6, st[4])
    for y in range(7, 10):
        set_px(img, 18, y, st[0])
        set_px(img, 19, y, st[2] if y == 8 else st[1])
        set_px(img, 20, y, st[0])
    set_px(img, 18, 10, st[4])

    # Front (lower) parallel prong (x = 19..29, y = 10..15)
    draw.line([(19, 10), (28, 10)], fill=st[0])
    for y in range(11, 14):
        set_px(img, 29, y, st[0])
        for x in range(19, 29):
            if y == 13:
                col = st[6] if x <= 23 else st[5]
            elif y == 11:
                col = st[5] if x <= 24 else st[4]
            else:
                col = st[5] if x <= 25 else st[4]
            set_px(img, x, y, col)
    set_px(img, 22, 11, st[6])
    set_px(img, 21, 12, st[6])

    # Front vertical thickness of silver striking plate & front prong (y = 14..15)
    set_px(img, 29, 14, st[0])
    for x in range(3, 29):
        if x <= 6:
            col = st[4]
        elif x <= 18:
            col = st[3]
        elif x <= 24:
            col = st[3]
        else:
            col = st[2]
        set_px(img, x, 14, col)
    draw.line([(3, 15), (28, 15)], fill=st[0])

    return img


def draw_pauldron_rack() -> Image.Image:
    """48x32 px: Two domed steel shoulder guards resting on a low oak rack with their
    overlapping blue plates flaring out beyond the ends like short sleeves."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wd = ramp_rgba("wood")   # 0..6 oak rack
    st = ramp_rgba("steel")  # 0..6 domed steel shoulder guards
    bl = ramp_rgba("blue")   # 0..5 overlapping blue plates
    sh0 = hex_to_rgba(PALETTE["ink"][0])
    sh1 = hex_to_rgba(PALETTE["pavement"][0])

    # 1. Contact shadows under low oak rack trestle skid feet
    draw.line([(12, 30), (20, 30)], fill=sh0)
    set_px(img, 11, 30, sh1)
    set_px(img, 21, 30, sh1)
    set_px(img, 20, 29, sh0)

    draw.line([(29, 30), (37, 30)], fill=sh0)
    set_px(img, 28, 30, sh1)
    set_px(img, 38, 30, sh1)
    set_px(img, 37, 29, sh0)

    # 2. Low oak rack: 3/4 splayed skid feet, lower stretcher rail, vertical posts, upper beam
    def draw_skid_foot(x_left: int, is_left_foot: bool) -> None:
        x_right = x_left + 8
        draw.line([(x_left + 1, 22), (x_right - 1, 22)], fill=wd[0])
        set_px(img, x_left, 23, wd[0])
        set_px(img, x_right, 23, wd[0])
        for x in range(x_left + 1, x_right):
            set_px(img, x, 23, wd[4] if is_left_foot else wd[3])

        # Top horizontal plane of skid foot (y = 24..26)
        for y in range(24, 27):
            set_px(img, x_left, y, wd[0])
            set_px(img, x_right, y, wd[0])
            for x in range(x_left + 1, x_right):
                rel = x - (x_left + 1)
                if y == 26:
                    col = wd[6] if (is_left_foot and rel <= 3) else (wd[5] if rel <= 4 else wd[4])
                else:
                    col = wd[5] if rel <= 3 else wd[4]
                set_px(img, x, y, col)

        # Front vertical block face of skid foot (y = 27..28) + bottom outline (y = 29)
        for y in (27, 28):
            set_px(img, x_left, y, wd[0])
            set_px(img, x_right, y, wd[0])
            for x in range(x_left + 1, x_right):
                rel = x - (x_left + 1)
                if y == 27:
                    col = wd[3] if rel <= 3 else wd[2]
                else:
                    col = wd[2] if rel <= 3 else wd[1]
                set_px(img, x, y, col)
        draw.line([(x_left, 29), (x_right, 29)], fill=wd[0])

    draw_skid_foot(11, True)
    draw_skid_foot(28, False)

    # Lower horizontal oak stretcher rail connecting posts (x = 17..30, y = 21..25)
    draw.line([(18, 21), (29, 21)], fill=wd[0])
    for x in range(18, 30):
        set_px(img, x, 22, wd[6] if 20 <= x <= 22 else (wd[5] if x <= 25 else wd[4]))
        set_px(img, x, 23, wd[4] if 21 <= x <= 24 else (wd[3] if x <= 26 else wd[2]))
        set_px(img, x, 24, wd[2] if x <= 24 else wd[1])
    draw.line([(18, 25), (29, 25)], fill=wd[0])

    # Two sturdy low vertical oak posts (x = 13..17 and x = 30..34, y = 16..25)
    for px0, is_left_post in ((13, True), (30, False)):
        px1 = px0 + 4
        for y in range(16, 25):
            if not (not is_left_post and y in (22, 23, 24)):
                set_px(img, px0, y, wd[0])
            else:
                set_px(img, px0, y, wd[1])
            if not (is_left_post and y in (22, 23, 24)):
                set_px(img, px1, y, wd[0])
            else:
                set_px(img, px1, y, wd[1])

            for dx in (1, 2, 3):
                x = px0 + dx
                if y <= 18:
                    col = wd[2] if dx == 1 else wd[1]
                else:
                    if dx == 1:
                        col = wd[5] if is_left_post else wd[4]
                    elif dx == 2:
                        col = wd[4] if (is_left_post and y % 2 == 0) else wd[3]
                    else:
                        col = wd[2] if is_left_post else wd[1]
                set_px(img, x, y, col)
        # Base mortise seam & joinery pegs
        draw.line([(px0 + 1, 25), (px1 - 1, 25)], fill=wd[1])
        set_px(img, px0 + 2, 23, wd[5])
        set_px(img, px0 + 3, 23, wd[1])

    # Upper horizontal oak crossbar (visible in center x = 20..27 between the two pauldrons)
    draw.line([(13, 11), (34, 11)], fill=wd[0])
    for x in range(13, 35):
        in_shadow = x <= 20 or x >= 27
        set_px(img, x, 12, wd[3] if in_shadow else (wd[6] if 22 <= x <= 24 else wd[5]))
        set_px(img, x, 13, wd[4] if in_shadow else (wd[6] if 21 <= x <= 24 else wd[5]))
        set_px(img, x, 14, wd[2] if in_shadow else (wd[4] if 22 <= x <= 24 else wd[3]))
        set_px(img, x, 15, wd[1] if in_shadow else wd[2])
    draw.line([(18, 16), (29, 16)], fill=wd[0])

    # 3. Overlapping blue plates flaring out beyond rack ends like short sleeves
    # Dark hollow sleeve interior opening peeking underneath bottom flared cuff lames
    for x in range(3, 10):
        set_px(img, x, 24, bl[0])
        set_px(img, x, 23, sh0)
    set_px(img, 10, 24, bl[0])

    for x in range(38, 45):
        set_px(img, x, 24, bl[0])
        set_px(img, x, 23, sh0)
    set_px(img, 37, 24, bl[0])

    lame_specs = [
        # (start_x_left, top_ys, bot_ys) from bottom cuff (Lame 3) to upper lame (Lame 1)
        (
            1,
            [18, 16, 15, 15, 15, 15, 16, 16, 16, 17, 17, 18],
            [21, 22, 22, 23, 23, 23, 24, 24, 24, 24, 23, 22],
        ),
        (
            3,
            [14, 12, 11, 11, 11, 11, 12, 12, 12, 13, 13, 14],
            [17, 18, 18, 19, 19, 19, 20, 20, 20, 20, 19, 18],
        ),
        (
            5,
            [10, 9, 8, 8, 8, 8, 8, 9, 9, 9, 10, 10],
            [13, 14, 14, 15, 15, 15, 16, 16, 16, 16, 15, 14],
        ),
    ]

    lame_masks_left: list[set[tuple[int, int]]] = []
    lame_masks_right: list[set[tuple[int, int]]] = []

    for idx, (sx, top_ys, bot_ys) in enumerate(lame_specs):
        # Left flared blue plate
        l_mask: set[tuple[int, int]] = set()
        for dx in range(len(top_ys)):
            x = sx + dx
            for y in range(top_ys[dx], bot_ys[dx] + 1):
                l_mask.add((x, y))
        lame_masks_left.append(l_mask)

        # Cast 1px overlap shadow onto the plate directly beneath
        if idx > 0:
            prev_l = lame_masks_left[idx - 1]
            for dx in range(len(bot_ys)):
                x = sx + dx
                sy = bot_ys[dx] + 1
                if (x, sy) in prev_l:
                    set_px(img, x, sy, bl[1])

        for x, y in sorted(l_mask):
            dx = x - sx
            is_border = any(
                (nx, ny) not in l_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_border:
                set_px(img, x, y, bl[0])
            else:
                # Top-left lit convex blue plate with bright flared lower lip
                if 1 <= dx <= 3 and y <= bot_ys[dx] - 2:
                    col = bl[5] if dx in (2, 3) else bl[4]
                elif dx <= 5:
                    col = bl[4]
                elif dx <= 8:
                    col = bl[4] if y == bot_ys[dx] - 1 else bl[3]
                elif dx <= 9:
                    col = bl[2]
                else:
                    col = bl[1]
                set_px(img, x, y, col)

        # Right flared blue plate (mirrored geometry x' = 47 - x, top-left lit)
        r_mask: set[tuple[int, int]] = set()
        for dx in range(len(top_ys)):
            x = 47 - (sx + dx)
            for y in range(top_ys[dx], bot_ys[dx] + 1):
                r_mask.add((x, y))
        lame_masks_right.append(r_mask)

        if idx > 0:
            prev_r = lame_masks_right[idx - 1]
            for dx in range(len(bot_ys)):
                x = 47 - (sx + dx)
                sy = bot_ys[dx] + 1
                if (x, sy) in prev_r:
                    set_px(img, x, sy, bl[1])

        for x, y in sorted(r_mask):
            dx = (47 - x) - sx  # 0 at rightmost outer cuff tip, 11 at inner rack side
            is_border = any(
                (nx, ny) not in r_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_border:
                set_px(img, x, y, bl[0])
            else:
                # Top-left lighting: inner-left surface & top outer bevel lit, far right shaded
                if 6 <= dx <= 9:
                    col = bl[4] if y == bot_ys[dx] - 1 else bl[3]
                elif 3 <= dx <= 5:
                    col = bl[4] if y <= top_ys[dx] + 2 else bl[3]
                elif 1 <= dx <= 2 and y == top_ys[dx] + 1:
                    col = bl[4]
                elif dx >= 10:
                    col = bl[3]
                else:
                    col = bl[2] if y <= bot_ys[dx] - 2 else bl[1]
                set_px(img, x, y, col)

    # Steel articulation rivets stepping down the flared blue sleeves
    for rx, ry in ((8, 12), (6, 16), (4, 20)):
        set_px(img, rx, ry, st[6])
    for rx, ry in ((39, 12), (41, 16), (43, 20)):
        set_px(img, rx, ry, st[5])

    # 4. Two domed steel shoulder guards perched on left and right ends of the oak rack
    dome_top = [9, 7, 6, 5, 5, 4, 4, 4, 4, 4, 4, 5, 5, 6]
    dome_bot = [11, 12, 13, 13, 14, 14, 15, 15, 15, 15, 15, 15, 15, 14]

    # Left steel dome (x = 7..20)
    left_dome: set[tuple[int, int]] = set()
    for dx in range(14):
        x = 7 + dx
        for y in range(dome_top[dx], dome_bot[dx] + 1):
            left_dome.add((x, y))
        if (x, dome_bot[dx] + 1) in lame_masks_left[2]:
            set_px(img, x, dome_bot[dx] + 1, bl[1])

    for x, y in sorted(left_dome):
        dx = x - 7
        is_border = any(
            (nx, ny) not in left_dome
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            set_px(img, x, y, st[0])
        elif dx == 12:
            # Rolled inner steel collar rim
            set_px(img, x, y, st[4] if y <= 10 else st[3])
        elif dx == 11 and 6 <= y <= 13:
            set_px(img, x, y, st[2])
        elif y == dome_bot[dx] - 1:
            # Raised lower steel border trim
            set_px(img, x, y, st[4] if dx <= 8 else st[3])
        else:
            dist = math.hypot((x - 12.0) / 1.2, (y - 6.8) / 1.0)
            if dist < 2.1:
                col = st[6]
            elif dist < 3.8:
                col = st[5]
            elif dist < 5.6:
                col = st[4]
            elif dist < 7.2:
                col = st[3]
            else:
                col = st[2]
            set_px(img, x, y, col)

    set_px(img, 9, 11, st[6])
    set_px(img, 13, 14, st[6])
    set_px(img, 17, 14, st[5])

    # Right steel dome (x = 27..40, mirrored shape, top-left lit)
    right_dome: set[tuple[int, int]] = set()
    for dx in range(14):
        x = 40 - dx
        for y in range(dome_top[dx], dome_bot[dx] + 1):
            right_dome.add((x, y))
        if (x, dome_bot[dx] + 1) in lame_masks_right[2]:
            set_px(img, x, dome_bot[dx] + 1, bl[1])

    for x, y in sorted(right_dome):
        dx = 40 - x  # 13 at inner-left collar (x=27), 0 at outer-right rim (x=40)
        is_border = any(
            (nx, ny) not in right_dome
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            set_px(img, x, y, st[0])
        elif dx == 12:
            # Inner-left rolled steel collar faces top-left light directly
            set_px(img, x, y, st[6] if y <= 8 else (st[5] if y <= 11 else st[4]))
        elif dx == 11 and 6 <= y <= 13:
            set_px(img, x, y, st[2])
        elif y == dome_bot[dx] - 1:
            set_px(img, x, y, st[5] if dx >= 8 else (st[4] if dx >= 4 else st[3]))
        else:
            dist = math.hypot((x - 31.2) / 1.2, (y - 6.8) / 1.0)
            if dist < 2.1:
                col = st[6]
            elif dist < 3.9:
                col = st[5]
            elif dist < 5.7:
                col = st[4]
            elif dist < 7.3:
                col = st[3]
            else:
                col = st[2]
            set_px(img, x, y, col)

    set_px(img, 30, 14, st[6])
    set_px(img, 34, 14, st[6])
    set_px(img, 38, 11, st[5])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-ladle", 48, 16, draw_giants_ladle),
        ("fa-forked-anvil", 32, 32, draw_forked_anvil),
        ("fa-pauldron-rack", 48, 32, draw_pauldron_rack),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()