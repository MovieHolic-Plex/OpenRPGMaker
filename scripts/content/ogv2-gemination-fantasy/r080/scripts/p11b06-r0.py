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
    (r, g, b)
    for cols in PAL.values()
    for (r, g, b, _) in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_cider_pear_bellows() -> Image.Image:
    """32x16 3/4 top-down pear-shaped hand bellows with green pear top, 3 ochre pleats, two handles & brass stem nozzle."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    foliage = PAL["foliage"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on the hearth floor
    hspan(img, 3, 7, 14, darkwood[0])
    hspan(img, 8, 16, 15, darkwood[0])
    hspan(img, 16, 19, 14, darkwood[0])
    hspan(img, 19, 21, 13, darkwood[0])
    hspan(img, 21, 23, 11, darkwood[0])
    hspan(img, 24, 26, 8, darkwood[0])

    # 2. Lower wooden board handle (left bottom, x=1..6, y=10..13)
    px(img, 1, 11, wood[0])
    px(img, 1, 12, wood[0])
    hspan(img, 2, 6, 10, wood[0])
    px(img, 2, 11, wood[5])
    hspan(img, 3, 4, 11, wood[4])
    hspan(img, 5, 6, 11, wood[3])
    hspan(img, 2, 5, 12, wood[2])
    px(img, 6, 12, wood[1])
    hspan(img, 2, 6, 13, wood[0])

    # Top-plane vertical bounds (ty, by) defining a plump green pear silhouette from x=7..23
    pear_bounds = {
        7: (2, 7),
        8: (2, 8),
        9: (1, 8),
        10: (1, 8),
        11: (1, 8),
        12: (1, 8),
        13: (1, 8),
        14: (1, 8),
        15: (2, 8),
        16: (2, 7),
        17: (3, 7),
        18: (3, 7),
        19: (3, 6),
        20: (3, 6),
        21: (3, 6),
        22: (3, 6),
        23: (3, 6),
    }

    # 3. Three ochre accordion pleats + lower pear-shaped wooden board on the 3/4 front face
    for x, (_, by) in pear_bounds.items():
        if x <= 15:
            # Full 3 distinct ochre leather ridges + 2 dark creases + lower wooden board
            r1 = yellow[4] if x <= 11 else yellow[3]
            r2 = orange[4] if x <= 12 else orange[3]
            r3 = yellow[3] if x <= 11 else orange[3]
            c1 = orange[1] if x <= 13 else orange[0]
            c2 = orange[1] if x <= 12 else orange[0]

            px(img, x, by + 1, r1)  # Fold 1 ridge
            px(img, x, by + 2, c1)  # Crease 1
            px(img, x, by + 3, r2)  # Fold 2 ridge
            px(img, x, by + 4, c2)  # Crease 2
            px(img, x, by + 5, r3)  # Fold 3 ridge

            # Lower wooden board edge + dark wood outline
            if by + 6 < 15:
                px(img, x, by + 6, wood[3] if x <= 11 else wood[2])
                px(img, x, min(15, by + 7), wood[0])
            else:
                px(img, x, 14, wood[3] if x <= 11 else wood[0])
                px(img, x, 15, wood[0] if x <= 12 else darkwood[0])
        elif x <= 18:
            # Mid waist tapering pleats (still all 3 ochre ridges clearly visible)
            px(img, x, by + 1, yellow[3] if x == 16 else orange[3])  # Fold 1
            px(img, x, by + 2, orange[1])                             # Crease 1
            px(img, x, by + 3, orange[3])                             # Fold 2
            px(img, x, by + 4, orange[0])                             # Crease 2
            px(img, x, by + 5, yellow[2])                             # Fold 3
            px(img, x, by + 6, wood[2])                               # Lower wood board
            px(img, x, by + 7, wood[0])                               # Wood outline
        elif x <= 20:
            # Neck pleats compressing toward hinge
            px(img, x, by + 1, yellow[3] if x == 19 else yellow[2])  # Fold 1
            px(img, x, by + 2, orange[1])                             # Crease 1
            px(img, x, by + 3, orange[3] if x == 19 else orange[2])  # Fold 2
            px(img, x, by + 4, orange[0])                             # Crease 2
            px(img, x, by + 5, yellow[2])                             # Fold 3
            px(img, x, by + 6, wood[0])                               # Lower board outline
        elif x <= 22:
            px(img, x, by + 1, yellow[2])
            px(img, x, by + 2, orange[1])
            px(img, x, by + 3, orange[2])
            px(img, x, by + 4, wood[0])
        else:
            px(img, x, by + 1, orange[2])
            px(img, x, by + 2, wood[0])

    # Left accordion zigzag profile teeth between the two handles (x=6..7)
    px(img, 6, 8, orange[0])
    px(img, 7, 8, yellow[4])   # Tooth 1 juts out
    px(img, 7, 9, orange[0])   # Valley 1 indents
    px(img, 6, 10, orange[0])
    px(img, 7, 10, orange[4])  # Tooth 2 juts out
    px(img, 7, 11, orange[0])  # Valley 2 indents
    px(img, 6, 12, orange[0])
    px(img, 7, 12, yellow[3])  # Tooth 3 juts out
    px(img, 7, 13, wood[0])

    # 4. Upper carved wooden handle (left top, x=1..6, y=3..6)
    px(img, 1, 4, wood[0])
    px(img, 1, 5, wood[0])
    hspan(img, 2, 6, 3, wood[0])
    px(img, 2, 4, cedar[6])
    hspan(img, 3, 4, 4, cedar[5])
    hspan(img, 5, 6, 4, cedar[4])
    hspan(img, 2, 4, 5, cedar[3])
    hspan(img, 5, 6, 5, cedar[2])
    hspan(img, 2, 5, 6, wood[0])
    px(img, 6, 6, wood[1])

    # 5. Big green pear-shaped top board (x=7..23)
    for x, (ty, by) in pear_bounds.items():
        px(img, x, ty, foliage[0])
        px(img, x, by, foliage[0])
        for y in range(ty + 1, by):
            # Smooth 3/4 dome shading from top-left light to bottom-right shadow
            if 9 <= x <= 13 and y == 2:
                col = foliage[6] if 10 <= x <= 11 else foliage[5]
            elif 8 <= x <= 12 and y == 3:
                col = foliage[6] if x == 9 else foliage[5]
            elif y == ty + 1 and x <= 20:
                col = foliage[5]
            elif y == by - 1 or x >= 21:
                col = foliage[2] if (x >= 18 and y == by - 1) else foliage[3]
            elif x >= 17 or y >= 6:
                col = foliage[3]
            else:
                col = foliage[4]
            px(img, x, y, col)

    # Clean pear contour steps on left edge (x=7)
    px(img, 7, 2, foliage[0])
    px(img, 7, 7, foliage[0])
    px(img, 8, 1, foliage[0])
    px(img, 15, 1, foliage[0])

    # Small brass upholstery tacks spaced along the lower rim of the green pear board
    for tx, ty_tack in [(9, 7), (12, 7), (15, 7), (18, 6), (21, 5)]:
        px(img, tx, ty_tack, yellow[4])

    # 6. Short stem-shaped brass nozzle at the narrow right tip (x=24..30)
    # Brass collar ferrule (x=24..25, y=3..7)
    hspan(img, 24, 25, 3, yellow[0])
    px(img, 24, 4, yellow[5])
    px(img, 25, 4, yellow[4])
    hspan(img, 24, 25, 5, yellow[3])
    hspan(img, 24, 25, 6, yellow[1])
    hspan(img, 24, 25, 7, yellow[0])

    # Tapered stem spout curving gently upward like a pear stem (x=26..30)
    hspan(img, 26, 27, 4, yellow[0])
    px(img, 26, 5, yellow[4])
    px(img, 27, 5, yellow[3])
    hspan(img, 26, 27, 6, yellow[2])
    hspan(img, 26, 27, 7, yellow[0])

    hspan(img, 28, 30, 3, yellow[0])
    px(img, 28, 4, yellow[5])
    px(img, 29, 4, yellow[4])
    px(img, 30, 4, yellow[3])
    hspan(img, 28, 29, 5, yellow[2])
    px(img, 30, 5, ink[0])  # Dark nozzle bore opening
    hspan(img, 28, 30, 6, yellow[0])

    return img


def draw_purse_stool() -> Image.Image:
    """32x32 3/4 top-down short round 3-legged wooden stool with a kiss-clasp coin purse and gold coins on top."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Ground contact shadow connecting the three stool legs
    for y in range(25, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 27.6) / 2.6
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, darkwood[0])
    for fx1, fx2, fy in [(4, 8, 29), (23, 27, 29), (14, 17, 26)]:
        hspan(img, fx1, fx2, fy, ink[0])

    # 2. Three splayed wooden legs
    # Back-center leg (x=14..17, y=18..26) - shaded darker in depth
    for y in range(18, 26):
        px(img, 14, y, wood[0])
        px(img, 15, y, wood[1] if y <= 20 else wood[2])
        px(img, 16, y, wood[1])
        px(img, 17, y, wood[0])
    hspan(img, 14, 17, 26, wood[0])

    # Front-left splayed leg (y=18..28)
    for y in range(18, 29):
        x0 = int(round(6.0 - (y - 18) * 0.2))
        if y == 28:
            hspan(img, x0 + 1, x0 + 3, y, wood[0])
            continue
        px(img, x0, y, wood[0])
        px(img, x0 + 4, y, wood[0])
        if y <= 20:
            # Under-seat cast shadow
            px(img, x0 + 1, y, wood[2])
            px(img, x0 + 2, y, wood[1])
            px(img, x0 + 3, y, wood[1])
        elif y == 24:
            # Turned lathe groove
            px(img, x0 + 1, y, wood[2])
            px(img, x0 + 2, y, wood[1])
            px(img, x0 + 3, y, wood[1])
        elif y == 25:
            # Turned ring highlight
            px(img, x0 + 1, y, wood[6])
            px(img, x0 + 2, y, wood[5])
            px(img, x0 + 3, y, wood[3])
        else:
            px(img, x0 + 1, y, wood[5])
            px(img, x0 + 2, y, wood[4])
            px(img, x0 + 3, y, wood[2])

    # Front-right splayed leg (y=18..28)
    for y in range(18, 29):
        x0 = int(round(21.0 + (y - 18) * 0.2))
        if y == 28:
            hspan(img, x0 + 1, x0 + 3, y, wood[0])
            continue
        px(img, x0, y, wood[0])
        px(img, x0 + 4, y, wood[0])
        if y <= 20:
            px(img, x0 + 1, y, wood[1])
            px(img, x0 + 2, y, wood[1])
            px(img, x0 + 3, y, wood[0])
        elif y == 24:
            px(img, x0 + 1, y, wood[1])
            px(img, x0 + 2, y, wood[1])
            px(img, x0 + 3, y, wood[0])
        elif y == 25:
            px(img, x0 + 1, y, wood[5])
            px(img, x0 + 2, y, wood[4])
            px(img, x0 + 3, y, wood[2])
        else:
            px(img, x0 + 1, y, wood[4])
            px(img, x0 + 2, y, wood[3])
            px(img, x0 + 3, y, wood[1])

    # 3. Round wooden stool seat (3/4 top-down cylinder: cx=15.5, cy=14.0, rx=12.3, ry=4.8, thickness=3)
    cx, cy, rx, ry = 15.5, 14.0, 12.3, 4.8
    seat_cols: dict[int, tuple[int, int]] = {}
    for x in range(3, 29):
        dx = (x - cx) / rx
        val = max(0.0, 1.0 - dx * dx)
        half_h = ry * math.sqrt(val)
        ty = int(round(cy - half_h))
        by = int(round(cy + half_h))
        seat_cols[x] = (ty, by)

    # Vertical front edge of the wooden slab
    for x, (ty, by) in seat_cols.items():
        if x in (3, 28):
            for y in range(ty, by + 3):
                px(img, x, y, wood[0])
            continue
        for dy in range(1, 4):
            y = by + dy
            if dy == 3:
                px(img, x, y, wood[0])
            else:
                if x <= 9:
                    col = cedar[3] if dy == 1 else wood[4]
                elif x <= 16:
                    col = cedar[2] if dy == 1 else wood[3]
                elif x <= 22:
                    col = wood[3] if dy == 1 else wood[2]
                else:
                    col = wood[2] if dy == 1 else wood[1]
                px(img, x, y, col)

    # Top elliptical plane of the wooden stool seat
    for x, (ty, by) in seat_cols.items():
        if x in (3, 28):
            continue
        px(img, x, ty, wood[0])
        # Front bevel rim crease
        px(img, x, by, cedar[1] if x <= 19 else wood[1])
        for y in range(ty + 1, by):
            if y == by - 1:
                # Front wooden bevel highlight
                col = cedar[5] if x <= 13 else (cedar[4] if x <= 21 else cedar[3])
            elif x <= 13 and y <= 13:
                col = cedar[6] if (6 <= x <= 9 and y in (11, 12)) else cedar[5]
            elif x >= 22 or y >= 17:
                col = cedar[3]
            else:
                col = cedar[4]

            # Subtle horizontal wood plank grain lines
            if y in (12, 15) and (x + y) % 5 != 0 and col != cedar[6]:
                col = cedar[3] if col in (cedar[4], cedar[5]) else cedar[2]
            px(img, x, y, col)

    # 4. Cast shadows on the wooden seat under the coin purse and coins
    hspan(img, 7, 19, 15, cedar[1])
    hspan(img, 8, 18, 16, cedar[2])
    hspan(img, 19, 25, 15, cedar[1])

    # 5. Plump leather coin purse resting on left-center of the stool seat (x=6..18, y=2..15)
    # Continuous domed belly without any vertical center seam
    purse_rows = {
        7: (8, 16),
        8: (7, 17),
        9: (6, 18),
        10: (6, 18),
        11: (6, 18),
        12: (6, 18),
        13: (6, 18),
        14: (7, 17),
        15: (8, 16),
    }
    for y, (x1, x2) in purse_rows.items():
        if y == 15:
            hspan(img, x1, x2, y, cha[0])
            continue
        px(img, x1, y, cha[0])
        px(img, x2, y, cha[0])
        for x in range(x1 + 1, x2):
            # Smooth spherical top-left lighting across a unified leather pouch belly
            dist_tl = math.hypot((x - 9.2), (y - 9.5) * 1.15)
            if dist_tl < 1.6:
                col = cha[6] if (x == 9 and y == 9) else cha[5]
            elif dist_tl < 3.4:
                col = cha[4]
            elif dist_tl < 5.6 and x <= 15 and y <= 13:
                col = cha[3]
            elif x >= 16 or y >= 14:
                col = cha[1]
            else:
                col = cha[2]
            px(img, x, y, col)

    # Short gathered leather tucks right below the metal clasp collar (only 2px tall at top neck)
    px(img, 10, 7, cha[1])
    px(img, 10, 8, cha[2])
    px(img, 14, 7, cha[1])
    px(img, 14, 8, cha[1])
    px(img, 12, 7, cha[4])

    # Decorative subtle gold-thread bottom stitch dots near base of pouch
    for sx in (9, 11, 13, 15):
        px(img, sx, 13, cha[4] if sx <= 11 else cha[3])

    # Arched rigid brass clasp frame (x=8..16, y=5..7)
    hspan(img, 9, 15, 5, yellow[0])
    px(img, 8, 6, yellow[0])
    px(img, 9, 6, yellow[5])
    hspan(img, 10, 11, 6, yellow[4])
    hspan(img, 12, 13, 6, yellow[3])
    hspan(img, 14, 15, 6, yellow[2])
    px(img, 16, 6, yellow[0])
    px(img, 8, 7, yellow[0])
    hspan(img, 9, 15, 7, yellow[1])
    px(img, 16, 7, yellow[0])

    # Twin brass kiss-clasp knobs on top of the frame (x=10..14, y=2..4)
    hspan(img, 11, 13, 2, yellow[0])
    px(img, 10, 3, yellow[0])
    px(img, 11, 3, yellow[5])  # Left brass clasp ball
    px(img, 12, 3, yellow[1])  # Kissing pinch between knobs
    px(img, 13, 3, yellow[4])  # Right brass clasp ball
    px(img, 14, 3, yellow[0])

    px(img, 10, 4, yellow[0])
    px(img, 11, 4, yellow[3])
    px(img, 12, 4, yellow[4])  # Crossed clasp hinge stem
    px(img, 13, 4, yellow[2])
    px(img, 14, 4, yellow[0])

    # 6. Shiny gold coins resting beside the purse on the right side of the stool seat
    # Neat stack of 3 gold coins (x=20..24, y=10..15)
    hspan(img, 21, 23, 10, yellow[0])
    px(img, 20, 11, yellow[0])
    px(img, 21, 11, yellow[5])
    hspan(img, 22, 23, 11, yellow[4])
    px(img, 24, 11, yellow[0])

    px(img, 20, 12, yellow[0])
    hspan(img, 21, 22, 12, yellow[3])
    px(img, 23, 12, yellow[2])
    px(img, 24, 12, yellow[0])

    px(img, 20, 13, yellow[0])
    px(img, 21, 13, yellow[4])
    px(img, 22, 13, yellow[2])
    px(img, 23, 13, yellow[1])
    px(img, 24, 13, yellow[0])

    px(img, 20, 14, yellow[0])
    px(img, 21, 14, yellow[3])
    hspan(img, 22, 23, 14, yellow[1])
    px(img, 24, 14, yellow[0])
    hspan(img, 21, 23, 15, yellow[0])

    # Loose gold coin #1 on seat (front-left of stack, x=18..21, y=14..16)
    hspan(img, 19, 20, 14, yellow[0])
    px(img, 18, 15, yellow[0])
    px(img, 19, 15, yellow[5])
    px(img, 20, 15, yellow[4])
    px(img, 21, 15, yellow[0])
    hspan(img, 19, 20, 16, yellow[0])

    # Loose gold coin #2 on seat (front-right of stack, x=22..25, y=14..16)
    hspan(img, 23, 24, 14, yellow[0])
    px(img, 22, 15, yellow[0])
    px(img, 23, 15, yellow[5])
    px(img, 24, 15, yellow[3])
    px(img, 25, 15, yellow[0])
    hspan(img, 23, 24, 16, yellow[0])

    # Stray gold coin on the tavern floor beside the right stool leg (x=19..22, y=27..29)
    draw.line([(20, 27), (21, 27)], fill=yellow[0])
    px(img, 19, 28, yellow[0])
    px(img, 20, 28, yellow[5])
    px(img, 21, 28, yellow[3])
    px(img, 22, 28, yellow[0])
    draw.line([(20, 29), (21, 29)], fill=yellow[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cider-pear-bellows", (32, 16), draw_cider_pear_bellows()),
        ("fa-innkeepers-clasp-purse-stool", (32, 32), draw_purse_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()