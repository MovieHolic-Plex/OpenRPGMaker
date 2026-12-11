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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= y < img.height:
        lo = max(0, min(x0, x1))
        hi = min(img.width - 1, max(x0, x1))
        for x in range(lo, hi + 1):
            img.putpixel((x, y), color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width:
        lo = max(0, min(y0, y1))
        hi = min(img.height - 1, max(y0, y1))
        for y in range(lo, hi + 1):
            img.putpixel((x, y), color)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(max(0, int(cy - ry - 1)), min(img.height, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(img.width, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_chestnut_shell_bass_drum() -> Image.Image:
    """32x32: Deep chestnut-shell drum tilted forward in a low fork of pale wood,
    showing a cream hide head framed by a glossy brown rim with a pointed tip."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the wooden fork feet & central base
    fill_ellipse(img, 15.5, 29.0, 12.2, 1.8, asphalt[1])
    fill_ellipse(img, 8.5, 29.0, 4.8, 1.5, asphalt[1])
    fill_ellipse(img, 22.5, 29.0, 4.8, 1.5, asphalt[1])
    hspan(img, 29, 6, 25, asphalt[0])
    hspan(img, 28, 7, 24, asphalt[0])

    # 2. Low fork of pale wood (base feet, saddle crotch, and back of Y-arms)
    # Left foot (x=4..12, y=26..29) & Right foot (x=19..27, y=26..29) & Central saddle (x=11..20, y=24..29)
    draw = ImageDraw.Draw(img)
    # Outer wood outline shape for lower cradle
    draw.rectangle([4, 26, 12, 28], fill=cedar[0])
    draw.rectangle([19, 26, 27, 28], fill=cedar[0])
    draw.rectangle([10, 24, 21, 28], fill=cedar[0])
    hspan(img, 29, 5, 11, cedar[0])
    hspan(img, 29, 12, 19, cedar[0])
    hspan(img, 29, 20, 26, cedar[0])

    # Left foot top plane & front face
    hspan(img, 26, 5, 10, cedar[6])
    hspan(img, 27, 5, 11, cedar[5])
    hspan(img, 28, 5, 11, cedar[4])
    px(img, 11, 28, cedar[3])

    # Right foot top plane & front face
    hspan(img, 26, 21, 26, cedar[5])
    hspan(img, 27, 20, 26, cedar[4])
    hspan(img, 28, 20, 26, cedar[2])
    px(img, 20, 28, cedar[3])

    # Central saddle block under the drum's pointed tip
    hspan(img, 25, 11, 20, cedar[4])
    hspan(img, 26, 11, 20, cedar[3])
    hspan(img, 27, 12, 19, cedar[3])
    hspan(img, 28, 12, 19, cedar[2])
    hspan(img, 28, 12, 14, cedar[4])

    # Y-fork diagonal arms sweeping outward & upward (back portion before shell)
    left_arm_rows = {
        25: (7, 11),
        24: (6, 10),
        23: (5, 9),
        22: (4, 8),
        21: (3, 7),
        20: (2, 6),
        19: (2, 5),
        18: (2, 5),
        17: (2, 5),
        16: (2, 5),
        15: (2, 5),
    }
    for y, (x0, x1) in left_arm_rows.items():
        hspan(img, y, x0, x1, cedar[0])
        if x1 - x0 >= 2:
            hspan(img, y, x0 + 1, x1 - 1, cedar[5] if y < 21 else cedar[4])
            px(img, x0 + 1, y, cedar[6] if y <= 19 else cedar[5])
        # Mirror right arm
        rx0, rx1 = 31 - x1, 31 - x0
        hspan(img, y, rx0, rx1, cedar[0])
        if rx1 - rx0 >= 2:
            hspan(img, y, rx0 + 1, rx1 - 1, cedar[3] if y >= 20 else cedar[4])
            px(img, rx1 - 1, y, cedar[2])

    # Top planes of the two fork arm tips (y=15..16)
    hspan(img, 14, 2, 4, cedar[0])
    hspan(img, 15, 3, 4, cedar[6])
    hspan(img, 14, 27, 29, cedar[0])
    hspan(img, 15, 27, 28, cedar[5])

    # 3. Deep chestnut-shell body (3/4 top-down visible dome y=2..17, ~38% top plane above tilted front)
    shell_spans = {
        2: (11, 20),
        3: (8, 23),
        4: (6, 25),
        5: (5, 26),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (5, 26),
        17: (5, 26),
        18: (6, 25),
        19: (7, 24),
        20: (8, 23),
        21: (9, 22),
    }
    for y, (x0, x1) in shell_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or (y - 1 not in shell_spans)
                or (x < shell_spans[y - 1][0] or x > shell_spans[y - 1][1])
                or (y + 1 not in shell_spans)
                or (x < shell_spans[y + 1][0] or x > shell_spans[y + 1][1])
            )
            if is_border:
                px(img, x, y, cha[0])
            else:
                # Smooth 3D spherical dome lighting from top-left (cx=10.5, cy=6.5)
                dx = (x - 10.5) / 13.0
                dy = (y - 6.5) / 10.0
                d = math.sqrt(dx * dx + dy * dy)
                # Subtle curved longitudinal chestnut ribs
                rib_phase = ((x - 15.5) * 0.85) / max(0.55, 1.0 - (12 - y) * 0.04)
                rib = 0.06 * math.cos(rib_phase * 2.1)
                val = d + rib
                if val < 0.20:
                    col = cha[7]
                elif val < 0.36:
                    col = cha[6]
                elif val < 0.56:
                    col = cha[5]
                elif val < 0.78:
                    col = cha[4]
                elif val < 1.02:
                    col = cha[3]
                elif val < 1.28:
                    col = cha[2]
                else:
                    col = cha[1]
                px(img, x, y, col)

    # Matte tan chestnut hilum (basal scar) on the very back-top crown of the shell (y=3..4)
    for x in range(12, 20):
        px(img, x, 3, soil[4] if x < 16 else soil[3])
    for x in range(13, 19):
        if x % 2 == 0:
            px(img, x, 4, soil[3] if x < 16 else soil[2])
    # Extra crisp glossy specular cluster on top-left dome
    px(img, 9, 5, cha[7])
    px(img, 10, 5, cha[7])
    px(img, 8, 6, cha[7])
    px(img, 9, 6, cha[7])
    px(img, 10, 6, cha[6])

    # 4. Tilted front drumhead & glossy brown rim tapering to a pointed tip at (15..16, 27)
    rim_outer = {
        10: (10, 21),
        11: (7, 24),
        12: (6, 25),
        13: (5, 26),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (5, 26),
        18: (5, 26),
        19: (6, 25),
        20: (7, 24),
        21: (8, 23),
        22: (9, 22),
        23: (11, 20),
        24: (12, 19),
        25: (13, 18),
        26: (14, 17),
        27: (15, 16),
    }
    hide_inner = {
        12: (11, 20),
        13: (8, 23),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (8, 23),
        19: (9, 22),
        20: (10, 21),
        21: (11, 20),
        22: (13, 18),
        23: (14, 17),
        24: (15, 16),
    }

    # Cast drop-shadow from overhanging pointed tip onto central pale-wood saddle
    hspan(img, 27, 13, 18, cedar[1])
    hspan(img, 28, 14, 17, cedar[1])

    for y, (x0, x1) in rim_outer.items():
        for x in range(x0, x1 + 1):
            is_outer_edge = (
                x == x0
                or x == x1
                or (y == 10)
                or (y == 27)
                or (x < rim_outer[y - 1][0] or x > rim_outer[y - 1][1])
                or (y + 1 in rim_outer and (x < rim_outer[y + 1][0] or x > rim_outer[y + 1][1]))
            )
            in_hide = y in hide_inner and hide_inner[y][0] <= x <= hide_inner[y][1]

            if in_hide:
                hx0, hx1 = hide_inner[y]
                # Recessed shadow just beneath upper/left rim overhang
                if y == 12 or (y == 13 and (x <= 9 or x >= 22)):
                    col = cream[2]
                else:
                    dx = (x - 11.5) / 12.0
                    dy = (y - 15.0) / 10.0
                    d = math.sqrt(dx * dx + dy * dy)
                    if d < 0.34:
                        col = cream[6]
                    elif d < 0.68:
                        col = cream[5]
                    elif d < 1.00:
                        col = cream[4]
                    else:
                        col = cream[3]
                    # Bottom-right inner rim contact shade
                    if x == hx1 or (y >= 23 and x >= 15):
                        col = cream[3]
                px(img, x, y, col)
            elif is_outer_edge:
                # Outer boundary of the rim: dark outline cha[0], slightly softer cha[1] where rim meets upper dome
                if y <= 12 and 8 <= x <= 23:
                    px(img, x, y, cha[1] if x < 17 else cha[0])
                else:
                    px(img, x, y, cha[0])
            else:
                # Glossy brown rim body
                angle_light = ((15.5 - x) / 12.0) + ((18.5 - y) / 9.0)
                if angle_light > 0.95:
                    col = cha[7]
                elif angle_light > 0.50:
                    col = cha[6]
                elif angle_light > 0.10:
                    col = cha[5]
                elif angle_light > -0.35:
                    col = cha[4]
                elif angle_light > -0.75:
                    col = cha[3]
                else:
                    col = cha[2]
                px(img, x, y, col)

    # Subtle mallet-strike tonal circle in center of cream hide head + rawhide tack dots
    for x, y in [(15, 17), (16, 17), (15, 18), (16, 18)]:
        px(img, x, y, cream[4])
    tack_coords = [
        (11, 13), (15, 12), (20, 13),
        (7, 16), (24, 16),
        (9, 19), (22, 19),
        (12, 21), (19, 21),
        (15, 24),
    ]
    for tx, ty in tack_coords:
        px(img, tx, ty, cream[1])

    # Extra glossy rim highlights & pointed chestnut apex tuft detail
    px(img, 8, 12, cha[7])
    px(img, 9, 11, cha[7])
    px(img, 6, 14, cha[7])
    px(img, 14, 25, cha[6])
    px(img, 15, 25, cha[7])
    px(img, 16, 25, cha[4])
    # Pointed chestnut tip pale stylar point right above bottom outline
    px(img, 15, 26, cedar[6])
    px(img, 16, 26, cha[5])
    px(img, 15, 27, cha[0])
    px(img, 16, 27, cha[0])

    # 5. Front cradling tips & wooden trunnion pegs of the pale-wood fork overlapping outer drum cheeks
    for y in range(15, 21):
        px(img, 2, y, cedar[0])
        px(img, 3, y, cedar[6] if y <= 17 else cedar[5])
        px(img, 4, y, cedar[4])
        px(img, 5, y, cedar[0])

        px(img, 26, y, cedar[0])
        px(img, 27, y, cedar[4] if y <= 16 else cedar[3])
        px(img, 28, y, cedar[2])
        px(img, 29, y, cedar[0])

    # Top bevels of fork prongs
    hspan(img, 15, 3, 4, cedar[6])
    hspan(img, 15, 27, 28, cedar[5])
    # Wooden trunnion pegs locking the drum sides at y=17
    px(img, 4, 17, cedar[6])
    px(img, 27, 17, cedar[5])

    return img


def draw_iris_leaf_painting_easel() -> Image.Image:
    """32x48: Two sword-shaped green iris leaves form the side rails of a pale wooden easel,
    with an ochre canvas resting on its projecting front ledge."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    fol = PAL["foliage"]
    cedar = PAL["cedar"]
    yel = PAL["yellow"]
    roof = PAL["rooftile"]
    org = PAL["orange"]
    asphalt = PAL["asphalt"]

    # 1. Three-point tripod ground contact shadow (rear leg at y=41, front iris-leaf feet at y=45)
    fill_ellipse(img, 15.5, 41.2, 3.6, 1.3, asphalt[1])
    hspan(img, 41, 14, 17, asphalt[0])
    # Diagonal tripod shadow arms connecting rear foot to front feet
    for step in range(5):
        hspan(img, 41 + step, 11 - step, 14 - step, asphalt[1])
        hspan(img, 41 + step, 17 + step, 20 + step, asphalt[1])
    fill_ellipse(img, 5.5, 45.2, 4.2, 1.5, asphalt[1])
    fill_ellipse(img, 25.5, 45.2, 4.2, 1.5, asphalt[1])
    hspan(img, 45, 3, 8, asphalt[0])
    hspan(img, 46, 4, 7, asphalt[0])
    hspan(img, 45, 23, 28, asphalt[0])
    hspan(img, 46, 24, 27, asphalt[0])

    # 2. Rear pale-wood tripod support leg & center mast (recessed in 3/4 space)
    for y in range(4, 42):
        if 11 <= y <= 32:
            continue
        px(img, 14, y, cedar[0])
        px(img, 15, y, cedar[3] if y >= 33 else cedar[5])
        px(img, 16, y, cedar[2] if y >= 33 else cedar[4])
        px(img, 17, y, cedar[0])
    hspan(img, 41, 14, 17, cedar[0])
    hspan(img, 4, 14, 17, cedar[0])
    hspan(img, 5, 15, 16, cedar[6])

    # Upper pale-wood A-frame hinge crossbar (x=9..22, y=5..9) with visible 2px top plane
    hspan(img, 5, 9, 22, cedar[0])
    hspan(img, 6, 10, 21, cedar[6])
    hspan(img, 7, 10, 21, cedar[5])
    hspan(img, 8, 10, 21, cedar[4])
    for x in range(17, 22):
        px(img, x, 8, cedar[3])
    hspan(img, 9, 9, 22, cedar[0])
    vspan(img, 9, 5, 9, cedar[0])
    vspan(img, 22, 5, 9, cedar[0])

    # Lower pale-wood H-frame crossbar (x=6..25, y=36..39) with visible top plane
    hspan(img, 36, 6, 25, cedar[0])
    hspan(img, 37, 7, 24, cedar[5])
    hspan(img, 37, 7, 14, cedar[6])
    hspan(img, 38, 7, 15, cedar[4])
    hspan(img, 38, 16, 24, cedar[3])
    hspan(img, 39, 6, 25, cedar[0])

    # 3. Two sword-shaped green iris leaves forming the side rails (y=1..45)
    # Left iris-leaf sword rail
    for y in range(1, 46):
        if y == 1:
            x0, x1 = 8, 8
        elif y == 2:
            x0, x1 = 8, 9
        elif y == 3:
            x0, x1 = 7, 9
        elif y == 4:
            x0, x1 = 7, 10
        elif y <= 6:
            x0, x1 = 6, 10
        elif y <= 18:
            x0, x1 = 5, 10
        elif y <= 33:
            x0, x1 = 4, 9
        elif y <= 44:
            x0, x1 = 3, 8
        else:
            x0, x1 = 4, 7

        w = x1 - x0 + 1
        if y in (1, 45):
            hspan(img, y, x0, x1, fol[0])
        elif w == 2:
            px(img, x0, y, fol[0])
            px(img, x1, y, fol[0])
            px(img, x0, y, fol[0])
        elif w == 3:
            px(img, x0, y, fol[0])
            px(img, x0 + 1, y, fol[6])
            px(img, x1, y, fol[0])
        elif w == 4:
            px(img, x0, y, fol[0])
            px(img, x0 + 1, y, fol[6])
            px(img, x0 + 2, y, fol[4])
            px(img, x1, y, fol[0])
        elif w == 5:
            px(img, x0, y, fol[0])
            px(img, x0 + 1, y, fol[6])
            px(img, x0 + 2, y, fol[5])
            px(img, x0 + 3, y, fol[3])
            px(img, x1, y, fol[0])
        else:
            # Full 6px double-beveled sword leaf with central midrib ridge
            in_ledge_shadow = 34 <= y <= 35
            px(img, x0, y, fol[0])
            px(img, x0 + 1, y, fol[3] if in_ledge_shadow else (fol[6] if y < 24 else fol[5]))
            px(img, x0 + 2, y, fol[2] if in_ledge_shadow else (fol[5] if y < 32 else fol[4]))
            px(img, x0 + 3, y, fol[1] if in_ledge_shadow else fol[3])
            px(img, x0 + 4, y, fol[1] if (in_ledge_shadow or y > 35) else fol[2])
            px(img, x0 + 5, y, fol[0])

    # Crisp sword-tip highlight at y=2 on left iris leaf
    px(img, 7, 2, fol[0])
    px(img, 8, 2, fol[6])
    px(img, 9, 2, fol[0])

    # Right iris-leaf sword rail
    for y in range(1, 46):
        if y == 1:
            x0, x1 = 23, 23
        elif y == 2:
            x0, x1 = 22, 24
        elif y == 3:
            x0, x1 = 22, 24
        elif y == 4:
            x0, x1 = 21, 24
        elif y <= 6:
            x0, x1 = 21, 25
        elif y <= 18:
            x0, x1 = 21, 26
        elif y <= 33:
            x0, x1 = 22, 27
        elif y <= 44:
            x0, x1 = 23, 28
        else:
            x0, x1 = 24, 27

        w = x1 - x0 + 1
        if y in (1, 45):
            hspan(img, y, x0, x1, fol[0])
        elif w == 3:
            px(img, x0, y, fol[0])
            px(img, x0 + 1, y, fol[5] if y == 2 else fol[6])
            px(img, x1, y, fol[0])
        elif w == 4:
            px(img, x0, y, fol[0])
            px(img, x0 + 1, y, fol[5])
            px(img, x0 + 2, y, fol[3])
            px(img, x1, y, fol[0])
        elif w == 5:
            px(img, x0, y, fol[0])
            px(img, x0 + 1, y, fol[5])
            px(img, x0 + 2, y, fol[6] if y <= 5 else fol[4])
            px(img, x0 + 3, y, fol[2])
            px(img, x1, y, fol[0])
        else:
            in_ledge_shadow = 34 <= y <= 35
            px(img, x0, y, fol[0])
            px(img, x0 + 1, y, fol[2] if in_ledge_shadow else (fol[5] if y < 22 else fol[4]))
            px(img, x0 + 2, y, fol[3] if in_ledge_shadow else (fol[6] if y < 14 else fol[5]))
            px(img, x0 + 3, y, fol[1] if in_ledge_shadow else (fol[3] if y < 26 else fol[2]))
            px(img, x0 + 4, y, fol[1])
            px(img, x0 + 5, y, fol[0])

    # Small wooden joinery pins fastening rails to upper & lower wooden crossbars
    px(img, 7, 7, cedar[5])
    px(img, 24, 7, cedar[4])
    px(img, 5, 37, cedar[5])
    px(img, 26, 37, cedar[4])

    # 4. Ochre canvas (x=8..23, y=10..27) resting tilted back on the easel
    # Thick 3D top stretcher plane of the canvas (y=10..13) clearly visible from 3/4 top-down
    hspan(img, 10, 8, 23, yel[0])
    for y in (11, 12):
        px(img, 8, y, yel[0])
        hspan(img, y, 9, 16, yel[5])
        hspan(img, y, 17, 22, yel[4])
        px(img, 23, y, yel[0])
    # Top-front canvas bevel highlight
    px(img, 8, 13, yel[0])
    hspan(img, 13, 9, 14, yel[5])
    hspan(img, 13, 15, 20, yel[4])
    hspan(img, 13, 21, 22, yel[3])
    px(img, 23, 13, yel[0])

    # Ochre painted canvas front face (y=14..27, x=8..23)
    for y in range(14, 28):
        px(img, 8, y, yel[0])
        px(img, 23, y, yel[0])
        for x in range(9, 23):
            # Warm sunlit golden-ochre gradient from top-left to rich sienna-ochre bottom-right
            t = ((x - 9) * 0.8 + (y - 14) * 1.05) / 24.0
            # Subtle woven linen / brushstroke texture
            weave = 0.04 if ((x + y * 2) % 5 == 0) else (-0.03 if ((x * 2 - y) % 7 == 0) else 0.0)
            v = t + weave
            if v < 0.22:
                col = yel[4]
            elif v < 0.44:
                col = yel[3]
            elif v < 0.62:
                col = roof[5]
            elif v < 0.78:
                col = roof[4]
            elif v < 0.92:
                col = yel[2]
            else:
                col = yel[1]
            px(img, x, y, col)

    # Subtle ochre landscape/impasto study motif on the ochre canvas for unmistakable "painting canvas" read
    hspan(img, 16, 11, 14, yel[5])
    hspan(img, 17, 10, 13, yel[4])
    hspan(img, 21, 10, 19, roof[4])
    hspan(img, 22, 12, 21, org[2])
    hspan(img, 23, 9, 17, yel[2])
    # Contact shadow at base of canvas behind raised shelf lip
    hspan(img, 27, 9, 22, yel[1])

    # Pale-wood top canvas clamp block gripping over the top edge of the ochre canvas (x=14..17, y=8..12)
    for y in range(8, 12):
        px(img, 14, y, cedar[0])
        px(img, 17, y, cedar[0])
    hspan(img, 8, 14, 17, cedar[0])
    hspan(img, 9, 15, 16, cedar[6])
    hspan(img, 10, 15, 16, cedar[5])
    px(img, 15, 11, cedar[4])
    px(img, 16, 11, cedar[3])
    hspan(img, 12, 14, 17, cedar[0])

    # 5. Projecting front ledge of pale wood (x=2..29, y=26..33) with deep visible horizontal top plane
    # Outer wings wrapping back to iris-leaf rails at y=26
    hspan(img, 26, 2, 7, cedar[0])
    hspan(img, 26, 24, 29, cedar[0])
    px(img, 2, 27, cedar[0])
    hspan(img, 27, 3, 7, cedar[6])
    # Crease where canvas rests into the shelf tray
    hspan(img, 27, 8, 23, yel[0])
    hspan(img, 27, 24, 28, cedar[5])
    px(img, 29, 27, cedar[0])

    # Deep projecting horizontal top shelf plane (y=28..30)
    for y in (28, 29, 30):
        px(img, 2, y, cedar[0])
        px(img, 29, y, cedar[0])
    hspan(img, 28, 3, 18, cedar[6])
    hspan(img, 28, 19, 28, cedar[5])
    # Recessed brush/canvas groove along y=29
    hspan(img, 29, 3, 5, cedar[5])
    hspan(img, 29, 6, 20, cedar[4])
    hspan(img, 29, 21, 25, cedar[3])
    hspan(img, 29, 26, 28, cedar[4])
    # Raised front lip bead at y=30
    hspan(img, 30, 3, 20, cedar[6])
    hspan(img, 30, 21, 28, cedar[5])

    # Front vertical fascia of projecting ledge (y=31..32) + bottom outline (y=33)
    for y in (31, 32):
        px(img, 2, y, cedar[0])
        hspan(img, y, 3, 11, cedar[4] if y == 31 else cedar[3])
        hspan(img, y, 12, 21, cedar[3] if y == 31 else cedar[2])
        hspan(img, y, 22, 28, cedar[2])
        px(img, 29, y, cedar[0])
    hspan(img, 33, 2, 29, cedar[0])

    # Two small wooden corbel brackets bracing the projecting ledge underneath (y=34)
    hspan(img, 34, 5, 8, cedar[0])
    hspan(img, 34, 6, 7, cedar[2])
    hspan(img, 35, 5, 8, cedar[0])

    hspan(img, 34, 23, 26, cedar[0])
    hspan(img, 34, 24, 25, cedar[1])
    hspan(img, 35, 23, 26, cedar[0])

    return img


def draw_silver_Wheel(
    img: Image.Image,
    x_left: int,
    is_left_wheel: bool,
) -> None:
    """Draws a 7x21 foreshortened 3/4 top-down silver-rimmed spoked wheel at x_left..x_left+6, y=8..28."""
    st = PAL["steel"]
    cw = PAL["coolwhite"]

    # Wheel vertical profile (y=8..28): 7px wide across middle, rounded top & bottom tread arcs
    spans = {
        8: (2, 4),
        9: (1, 5),
        10: (0, 6),
        11: (0, 6),
        12: (0, 6),
        13: (0, 6),
        14: (0, 6),
        15: (0, 6),
        16: (0, 6),
        17: (0, 6),
        18: (0, 6),
        19: (0, 6),
        20: (0, 6),
        21: (0, 6),
        22: (0, 6),
        23: (0, 6),
        24: (0, 6),
        25: (0, 6),
        26: (1, 5),
        27: (1, 5),
        28: (2, 4),
    }

    for y, (dx0, dx1) in spans.items():
        for dx in range(dx0, dx1 + 1):
            x = x_left + dx
            is_outline = (
                dx == dx0
                or dx == dx1
                or y in (8, 28)
                or (dx < spans[y - 1][0] or dx > spans[y - 1][1])
                or (dx < spans[y + 1][0] or dx > spans[y + 1][1])
            )
            if is_outline:
                px(img, x, y, st[0])
            elif y == 9:
                # Top plane of silver tire rim catching top-left sunlight
                if is_left_wheel:
                    col = cw[5] if dx <= 2 else (st[6] if dx == 3 else st[5])
                else:
                    col = st[6] if dx <= 2 else (st[5] if dx == 3 else st[4])
                px(img, x, y, col)
            elif y in (10, 11):
                # Upper silver rim arch
                col = cw[5] if (is_left_wheel and dx == 1 and y == 10) else (
                    st[6] if dx <= 3 else st[4]
                )
                px(img, x, y, col)
            elif y in (25, 26, 27):
                # Lower silver rim arch
                col = st[4] if dx <= 2 else (st[3] if dx <= 4 else st[2])
                px(img, x, y, col)
            else:
                # Middle section y=12..24: outer silver rim (dx=1), inner silver rim (dx=5), spoked well (dx=2..4)
                if dx == 1:
                    col = st[6] if y < 17 else (st[5] if y < 22 else st[4])
                    px(img, x, y, col)
                elif dx == 5:
                    col = st[5] if y < 16 else (st[4] if y < 21 else st[3])
                    px(img, x, y, col)
                else:
                    # Recessed wheel well (dx in 2, 3, 4) with silver hubcap & radiating spokes
                    if 17 <= y <= 19:
                        # Prominent central silver hubcap
                        if y == 17:
                            col = cw[5] if dx == 2 else (st[6] if dx == 3 else st[4])
                        elif y == 18:
                            col = st[6] if dx == 2 else (cw[5] if dx == 3 else st[3])
                        else:
                            col = st[4] if dx == 2 else (st[3] if dx == 3 else st[2])
                        px(img, x, y, col)
                    else:
                        # Dark recessed metal shadow + crisp silver spokes
                        spoke = (
                            (y == 12 and dx == 3)
                            or (y == 13 and dx == 3)
                            or (y == 14 and dx == 2)
                            or (y == 15 and dx == 4)
                            or (y == 16 and dx in (2, 4))
                            or (y == 20 and dx in (2, 4))
                            or (y == 21 and dx == 2)
                            or (y == 22 and dx == 4)
                            or (y == 23 and dx == 3)
                            or (y == 24 and dx == 3)
                        )
                        if spoke:
                            px(img, x, y, st[5] if y < 18 else st[4])
                        else:
                            px(img, x, y, st[1] if dx == 2 else st[0])


def draw_silver_leaf_wheelchair() -> Image.Image:
    """32x32: A low green chair rides between two large silver-rimmed wheels,
    with a pointed leaf back above the seat and a broad curled footrest at the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = PAL["foliage"]
    grn = PAL["green"]
    st = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under both large wheels & front curled footrest
    fill_ellipse(img, 4.0, 28.6, 3.4, 1.4, asphalt[1])
    fill_ellipse(img, 27.0, 28.6, 3.4, 1.4, asphalt[1])
    fill_ellipse(img, 15.5, 29.5, 9.5, 1.5, asphalt[1])
    hspan(img, 28, 2, 6, asphalt[0])
    hspan(img, 28, 25, 29, asphalt[0])
    hspan(img, 29, 8, 23, asphalt[0])
    hspan(img, 30, 10, 21, asphalt[1])

    # 2. Silver undercarriage cross-axle connecting left & right wheel hubs
    hspan(img, 18, 6, 25, st[0])
    hspan(img, 19, 6, 25, st[4])
    hspan(img, 20, 6, 25, st[0])
    for sx in (10, 21):
        px(img, sx, 21, st[3])

    # 3. Pointed leaf back rising above the low green seat (y=1..14, x=9..22)
    leaf_back_spans = {
        1: (15, 16),
        2: (14, 17),
        3: (13, 18),
        4: (12, 19),
        5: (11, 20),
        6: (10, 21),
        7: (9, 22),
        8: (9, 22),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (9, 22),
        13: (10, 21),
        14: (10, 21),
    }
    for y, (x0, x1) in leaf_back_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 1
                or (x < leaf_back_spans[y - 1][0] or x > leaf_back_spans[y - 1][1])
                or (y + 1 in leaf_back_spans and (x < leaf_back_spans[y + 1][0] or x > leaf_back_spans[y + 1][1]))
            )
            if is_edge:
                px(img, x, y, fol[0])
            else:
                # Rolled top-left leaf rim highlight + concave leaf shading + midrib
                if x == 15:
                    col = fol[6] if y <= 9 else fol[5]
                elif x == 16:
                    col = fol[3] if y <= 11 else fol[2]
                elif x == x0 + 1 and y <= 11:
                    col = fol[6] if y <= 8 else fol[5]
                elif x < 15:
                    col = fol[5] if (y + x) < 22 else fol[4]
                else:
                    col = fol[4] if (x < 19 and y < 9) else (fol[3] if x < 20 else fol[2])
                px(img, x, y, col)

    # Diagonal lateral leaf veins on the pointed backrest
    for vx, vy, vc in [
        (14, 6, fol[6]), (13, 5, fol[6]), (12, 5, fol[5]),
        (14, 10, fol[6]), (13, 9, fol[5]), (11, 8, fol[5]),
        (17, 6, fol[4]), (18, 5, fol[4]), (19, 5, fol[3]),
        (17, 10, fol[4]), (18, 9, fol[4]), (20, 8, fol[3]),
    ]:
        px(img, vx, vy, vc)

    # 4. Low green chair seat (y=14..21, x=8..23) with broad 3/4 top seat plane (y=14..19)
    hspan(img, 14, 9, 22, fol[1])
    px(img, 8, 14, fol[0])
    px(img, 23, 14, fol[0])
    for y in range(15, 20):
        px(img, 8, y, fol[0])
        px(img, 23, y, fol[0])
        for x in range(9, 23):
            if y == 19:
                # Front lip highlight of the low cushion seat
                col = fol[6] if x <= 13 else (fol[5] if x <= 18 else fol[4])
            else:
                # Lush horizontal top seat cushion surface
                t = ((x - 9) * 0.7 + (18 - y) * 0.45) / 11.0
                if x == 15:
                    col = grn[4]
                elif x == 16:
                    col = grn[2]
                elif t < 0.35:
                    col = grn[5] if y >= 17 else fol[5]
                elif t < 0.72:
                    col = grn[4] if y >= 16 else fol[4]
                else:
                    col = grn[3] if x < 20 else grn[2]
            px(img, x, y, col)

    # Shaded front thickness apron of the low seat (y=20..21)
    px(img, 8, 20, fol[0])
    hspan(img, 20, 9, 15, fol[3])
    hspan(img, 20, 16, 20, fol[2])
    hspan(img, 20, 21, 22, fol[1])
    px(img, 23, 20, fol[0])
    hspan(img, 21, 8, 23, fol[0])

    # Low curved green leaf armrests flanking the seat (x=7..9 and x=22..24, y=12..18)
    for ax0, is_left in [(7, True), (22, False)]:
        hspan(img, 12, ax0, ax0 + 2, fol[0])
        px(img, ax0, 13, fol[0])
        px(img, ax0 + 1, 13, fol[6] if is_left else fol[5])
        px(img, ax0 + 2, 13, fol[5] if is_left else fol[0])
        if is_left:
            px(img, ax0 + 2, 13, fol[0])
        px(img, ax0, 14, fol[0])
        px(img, ax0 + 1, 14, fol[5] if is_left else fol[4])
        px(img, ax0 + 2, 14, fol[0])
        for ay in range(15, 18):
            px(img, ax0 if is_left else ax0 + 2, ay, fol[0])
            px(img, ax0 + 1, ay, fol[4] if is_left else fol[2])

    # 5. Two large silver-rimmed wheels (left x=1..7, right x=24..30, y=8..28)
    draw_silver_Wheel(img, 1, True)
    draw_silver_Wheel(img, 24, False)

    # 6. Broad curled footrest at the front (x=7..24, y=21..29)
    # Sloping top leaf platform (y=22..25, x=8..23) emerging from under the seat
    for y in range(22, 26):
        px(img, 8, y, fol[0])
        px(img, 23, y, fol[0])
        for x in range(9, 23):
            if y == 22:
                # Shadow tuck right under seat overhang
                col = fol[2] if x < 17 else fol[1]
            elif y == 25:
                # Valley crease immediately behind the upward scroll curl
                col = fol[2] if x < 16 else fol[1]
            else:
                if x == 15:
                    col = fol[6] if y == 23 else fol[5]
                elif x == 16:
                    col = fol[3]
                elif x < 15:
                    col = fol[5] if x <= 12 else fol[4]
                else:
                    col = fol[4] if x <= 19 else fol[3]
            px(img, x, y, col)

    # Broad upward-curled leaf scroll across the very front (x=7..24, y=26..29)
    # y=26: bright top roll crest of the curled footrest
    px(img, 7, 26, fol[0])
    hspan(img, 26, 8, 14, fol[6])
    px(img, 10, 26, grn[5])
    px(img, 11, 26, grn[5])
    hspan(img, 26, 15, 20, fol[5])
    hspan(img, 26, 21, 23, fol[4])
    px(img, 24, 26, fol[0])

    # y=27: plump rounded front belly of the scroll + visible spiral curl ends at x=8..9 & x=22..23
    px(img, 7, 27, fol[0])
    px(img, 8, 27, fol[5])
    px(img, 9, 27, fol[1])   # left spiral tuck
    hspan(img, 27, 10, 15, fol[4])
    hspan(img, 27, 16, 21, fol[3])
    px(img, 22, 27, fol[1])  # right spiral tuck
    px(img, 23, 27, fol[3])
    px(img, 24, 27, fol[0])

    # y=28: shaded lower curve of the scroll
    px(img, 7, 28, fol[0])
    px(img, 8, 28, fol[3])
    px(img, 9, 28, fol[4])   # spiral bottom wrap
    hspan(img, 28, 10, 15, fol[2])
    hspan(img, 28, 16, 21, fol[1])
    px(img, 22, 28, fol[2])  # spiral bottom wrap
    px(img, 23, 28, fol[1])
    px(img, 24, 28, fol[0])

    # y=29: bottom outline of the broad curled footrest
    hspan(img, 29, 8, 23, fol[0])

    return img


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-chestnut-shell-bass-drum", (32, 32), draw_chestnut_shell_bass_drum()),
        ("fa-iris-leaf-painting-easel", (32, 48), draw_iris_leaf_painting_easel()),
        ("fa-silver-leaf-wheelchair", (32, 32), draw_silver_leaf_wheelchair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()