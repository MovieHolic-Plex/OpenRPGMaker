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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    if x0 <= x1 and y0 <= y1:
        draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def make_dwarven_core_box() -> Image.Image:
    """
    32x32 px: A solid russet clay casting core stands on a low board,
    its stepped bell profile exposed beside a thick wooden sweep cut to the same curve.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    brick = PAL["brick"]
    cedar = PAL["cedar"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]

    # 1. Opaque soft contact shadow under the low wooden board
    fill_rect(draw, 3, 30, 28, 30, kuro[0])
    set_px(img, 2, 30, kuro[1])
    set_px(img, 29, 30, kuro[1])
    fill_rect(draw, 30, 23, 30, 29, kuro[1])
    fill_rect(draw, 30, 26, 30, 28, kuro[0])

    # 2. Low wooden foundry board (3/4 top plane y=19..26, front thickness y=27..29)
    # Top plane body
    fill_rect(draw, 2, 19, 28, 19, wood[0])
    fill_rect(draw, 1, 20, 29, 29, wood[0])

    for y in range(20, 26):
        for x in range(2, 29):
            if x < 9 and y < 23:
                c = wood[5]
            elif x > 23 or y == 25:
                c = wood[3]
            else:
                c = wood[4]
            set_px(img, x, y, c)

    # Wood grain lines on top plane
    fill_rect(draw, 3, 21, 14, 21, wood[5])
    fill_rect(draw, 16, 22, 27, 22, wood[3])
    fill_rect(draw, 4, 24, 19, 24, wood[3])
    set_px(img, 3, 21, steel[4])  # Corner iron nail head
    set_px(img, 27, 21, steel[3])

    # Cast shadows on board top from clay core (left) and sweep (right)
    for y in range(22, 26):
        for x in range(4, 19):
            set_px(img, x, y, wood[2] if x < 16 else wood[1])
    for y in range(22, 26):
        for x in range(21, 28):
            set_px(img, x, y, wood[2] if x < 25 else wood[1])

    # Front-top bevel highlight of board (y=26)
    for x in range(2, 29):
        if x < 12:
            set_px(img, x, 26, wood[6])
        elif x < 22:
            set_px(img, x, 26, wood[5])
        else:
            set_px(img, x, 26, wood[4])

    # Front vertical face of low board (y=27..28, bottom outline y=29)
    for x in range(2, 29):
        c_top = wood[3] if x < 18 else wood[2]
        c_bot = wood[2] if x < 16 else wood[1]
        if x in (9, 20):
            c_top = wood[2]
            c_bot = wood[1]
        set_px(img, x, 27, c_top)
        set_px(img, x, 28, c_bot)
    set_px(img, 4, 27, wood[4])
    set_px(img, 14, 27, wood[4])

    # 3. Solid russet clay casting core (stepped bell profile, centered at cx=10.0)
    clay_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 10.0

    # Four bell tiers from bottom sound-bow up to top crown:
    # (y_top, y_bot, rx_top, rx_bot)
    tiers = [
        (19.0, 22.8, 6.2, 7.6),  # Tier 1: Wide flared bell skirt / sound-bow
        (14.2, 18.8, 4.7, 5.1),  # Tier 2: Stepped lower waist
        (9.6, 14.0, 3.4, 3.6),   # Tier 3: Stepped upper shoulder
        (5.8, 9.4, 2.1, 2.2),    # Tier 4: Top crown tenon
    ]

    def shade_clay_wall(nx: float, turn_groove: bool = False) -> tuple[int, int, int, int]:
        # Cylindrical top-left lighting across nx in [-1, 1]
        if nx < -0.72:
            idx = 3
        elif nx < -0.25:
            idx = 5 if not turn_groove else 4
        elif nx < 0.15:
            idx = 4 if not turn_groove else 3
        elif nx < 0.55:
            idx = 3 if not turn_groove else 2
        else:
            idx = 2 if nx < 0.82 else 1
        return brick[idx]

    for t_idx, (yt, yb, rxt, rxb) in enumerate(tiers):
        # Ambient crease on previous tier's shelf right below this tier
        if t_idx > 0:
            ry_crease = max(1.1, rxb * 0.36)
            for py in range(int(yb - ry_crease) - 1, int(yb + ry_crease) + 3):
                for px_x in range(int(cx - rxb) - 1, int(cx + rxb) + 2):
                    dx = (px_x - cx) / max(0.5, rxb + 0.35)
                    dy = (py - (yb + 0.35)) / max(0.5, ry_crease + 0.25)
                    if dx * dx + dy * dy <= 1.0 and clay_layer.getpixel((px_x, py))[3] == 255:
                        set_px(clay_layer, px_x, py, brick[2] if px_x <= cx else brick[1])

        # Vertical/flared body of tier (bottom to top)
        steps = int((yb - yt) * 6) + 1
        for s in range(steps + 1):
            u = s / max(1, steps)  # 0 at bottom, 1 at top
            yc = yb - u * (yb - yt)
            rx = rxb + u * (rxt - rxb)
            ry = max(1.15, rx * 0.35)
            groove = (int(round(yc)) in (12, 17, 21))
            for py in range(int(yc - ry) - 1, int(yc + ry) + 2):
                for px_x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                    dx = (px_x - cx) / rx
                    dy = (py - yc) / ry
                    if dx * dx + dy * dy <= 1.0:
                        col = shade_clay_wall(dx, groove)
                        # Specular russet highlight strip on left-front curve
                        if -0.58 <= dx <= -0.32 and dy > 0.1 and not groove:
                            col = brick[6]
                        set_px(clay_layer, px_x, py, col)

        # Exposed 3/4 elliptical top terrace of this tier
        ryt = max(1.2, rxt * 0.36)
        for py in range(int(yt - ryt) - 1, int(yt + ryt) + 2):
            for px_x in range(int(cx - rxt) - 1, int(cx + rxt) + 2):
                dx = (px_x - cx) / rxt
                dy = (py - yt) / ryt
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Top plane lit from top-left, bright front terrace lip
                    if dy > 0.45:
                        col = brick[6] if dx < 0.15 else (brick[5] if dx < 0.6 else brick[4])
                    elif dx + dy * 0.4 < -0.15:
                        col = brick[6] if t_idx == 3 else brick[5]
                    elif dx < 0.45:
                        col = brick[5]
                    else:
                        col = brick[4]
                    set_px(clay_layer, px_x, py, col)

    # Small recessed clay center registration dimple on the top crown
    set_px(clay_layer, 10, 5, brick[3])
    set_px(clay_layer, 10, 6, brick[2])

    # Apply crisp 1px brick[0] silhouette outline around the solid russet clay core
    clay_outlined = clay_layer.copy()
    cpx = clay_layer.load()
    for y in range(32):
        for x in range(32):
            if cpx[x, y][3] == 255:
                is_border = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < 32 and 0 <= ny < 32) or cpx[nx, ny][3] == 0:
                        is_border = True
                        break
                if is_border:
                    set_px(clay_outlined, x, y, brick[0])

    # Composite russet clay core onto the board
    opx = clay_outlined.load()
    for y in range(32):
        for x in range(32):
            if opx[x, y][3] == 255:
                set_px(img, x, y, opx[x, y])

    # 4. Thick wooden sweep (cedar ramp) standing right beside the core, cut to the same stepped curve
    # Left carved edge mirrors each bell step across a crisp 2px gap:
    sweep_left_by_y = {
        4: 16,
        5: 15,
        6: 15,
        7: 15,
        8: 15,   # Crown overhang
        9: 17,
        10: 17,
        11: 17,
        12: 17,
        13: 17,  # Upper shoulder notch
        14: 18,
        15: 18,
        16: 18,
        17: 18,
        18: 19,  # Mid waist notch
        19: 20,
        20: 20,
        21: 21,
        22: 21,
        23: 21,
        24: 21,  # Lower flared bell-lip cutout
        25: 21,
    }

    sweep_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for y, xl in sweep_left_by_y.items():
        xr = 28 if y == 4 else 29
        for x in range(xl, xr + 1):
            if y == 4:
                col = cedar[0]
            elif y in (5, 6):
                # 3/4 top horizontal thickness plane of the wooden sweep
                col = cedar[6] if (y == 5 and x < 24) else cedar[5]
            elif y == 7 and x >= xl + 2:
                # Top-front bevel ridge separating top plane from front face
                col = cedar[6] if x < 24 else cedar[5]
            else:
                # Left-facing 2px thick carved profile cheek + broad front plank face
                rel = x - xl
                prev_xl = sweep_left_by_y.get(y - 1, xl)
                if rel <= 2:
                    # Carved inner bevel facing left toward top-left light
                    if xl > prev_xl and rel <= 1:
                        col = cedar[2]  # Downward-facing step notch underside
                    else:
                        col = cedar[6] if rel == 1 else cedar[5]
                elif rel == 3:
                    col = cedar[5]  # Crisp carved inner-front arris
                else:
                    # Front vertical face of thick wooden sweep with vertical wood grain
                    if x >= 28:
                        col = cedar[2]
                    elif x in (23, 26):
                        col = cedar[3] if y < 16 else cedar[2]
                    elif x == 24 and y < 17:
                        col = cedar[5]
                    else:
                        col = cedar[4] if (x + y < 40) else cedar[3]
            set_px(sweep_layer, x, y, col)

    # Sturdy 3/4 wooden foot cleat bolted at base of sweep (x=22..29, y=20..25)
    for x in range(22, 29):
        set_px(sweep_layer, x, 20, cedar[2])
        set_px(sweep_layer, x, 21, cedar[6] if x < 26 else cedar[5])  # Cleat 3/4 top ledge
        set_px(sweep_layer, x, 22, cedar[4] if x < 26 else cedar[3])
        set_px(sweep_layer, x, 23, cedar[3] if x < 27 else cedar[2])
        set_px(sweep_layer, x, 24, cedar[2])
    set_px(sweep_layer, 24, 23, cedar[1])  # Dowel pins
    set_px(sweep_layer, 27, 23, cedar[1])

    # Small upper-right hanging/alignment hole or brass pin detail on sweep spine
    set_px(sweep_layer, 26, 9, steel[5])
    set_px(sweep_layer, 26, 10, steel[2])

    # Outline wooden sweep cleanly with cedar[0]
    spx = sweep_layer.load()
    sweep_outlined = sweep_layer.copy()
    for y in range(32):
        for x in range(32):
            if spx[x, y][3] == 255:
                is_border = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < 32 and 0 <= ny < 32) or spx[nx, ny][3] == 0:
                        is_border = True
                        break
                if is_border:
                    set_px(sweep_outlined, x, y, cedar[0])

    sopx = sweep_outlined.load()
    for y in range(32):
        for x in range(32):
            if sopx[x, y][3] == 255:
                set_px(img, x, y, sopx[x, y])

    return img


def make_dwarven_carved_stone_chain() -> Image.Image:
    """
    48x16 px: A mason's showpiece of three interlocked granite links lies stretched
    across the floor, with the center link upright between two flat square-ended loops.
    """
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    gran = PAL["concrete"]
    kuro = PAL["kuro"]

    # Deterministic subtle granite speckle generator
    rng = random.Random(1337)
    speckle_map = {}
    for y in range(16):
        for x in range(48):
            r = rng.random()
            if r < 0.14:
                speckle_map[(x, y)] = -1
            elif r < 0.25:
                speckle_map[(x, y)] = 1
            else:
                speckle_map[(x, y)] = 0

    def gran_shade(base_idx: int, x: int, y: int, lo: int = 1, hi: int = 6) -> tuple[int, int, int, int]:
        idx = max(lo, min(hi, base_idx + speckle_map[(x, y)]))
        return gran[idx]

    # 1. Opaque soft contact shadows on floor beneath all 3 links
    fill_rect(draw, 3, 13, 13, 13, kuro[0])
    set_px(img, 2, 13, kuro[1])
    fill_rect(draw, 34, 13, 44, 13, kuro[0])
    set_px(img, 45, 13, kuro[1])
    fill_rect(draw, 16, 15, 31, 15, kuro[0])
    set_px(img, 15, 15, kuro[1])
    set_px(img, 32, 15, kuro[1])

    # Helper to draw a flat square-ended granite loop (y=2..12)
    def draw_flat_square_loop(x0: int, x1: int, hole_x0: int, hole_x1: int) -> None:
        # Outer dark granite outline
        fill_rect(draw, x0, 2, x1, 12, gran[0])

        # Top stone surface (y=3..9)
        for y in range(3, 10):
            for x in range(x0 + 1, x1):
                if y == 3 or x == x0 + 1:
                    base = 5
                elif x > x1 - 3:
                    base = 3
                else:
                    base = 4
                col = gran_shade(base, x, y, lo=3, hi=6)
                # Crisp chiseled top-left bevel highlight
                if y == 3 and x < x1 - 3:
                    col = gran[6] if (x % 4 != 0) else gran[5]
                if y == 9:
                    # Front arris separating top plane from front vertical face
                    col = gran[5] if x < (x0 + x1) // 2 else gran[4]
                set_px(img, x, y, col)

        # Front vertical carved granite face (y=10..11)
        for y in (10, 11):
            for x in range(x0 + 1, x1):
                base = 3 if y == 10 else 2
                if x >= x1 - 2:
                    base -= 1
                set_px(img, x, y, gran_shade(base, x, y, lo=1, hi=4))

        # Carved recessed mason groove on outer solid square end-block
        if hole_x0 - x0 >= 6:  # Left loop outer square end
            set_px(img, x0 + 2, 5, gran[3])
            set_px(img, x0 + 2, 6, gran[3])
            set_px(img, x0 + 3, 5, gran[5])
        if x1 - hole_x1 >= 6:  # Right loop outer square end
            set_px(img, x1 - 3, 5, gran[5])
            set_px(img, x1 - 2, 5, gran[3])
            set_px(img, x1 - 2, 6, gran[3])

        # Carve rectangular inner loop opening with 3/4 back-wall depth & transparent hole
        # y=4: inner back bevel, y=5: inner wall outline gran[0], y=6: transparent hole, y=7: front rail back outline gran[0]
        for x in range(hole_x0, hole_x1 + 1):
            set_px(img, x, 4, gran[2] if x > hole_x0 else gran[1])
            set_px(img, x, 5, gran[0])
            img.putpixel((x, 6), (0, 0, 0, 0))
            set_px(img, x, 7, gran[0])
        # Left and right inner vertical walls of the hole
        for y in range(4, 8):
            set_px(img, hole_x0 - 1, y, gran[0])
            set_px(img, hole_x1 + 1, y, gran[0])
        # Light catching right inner cheek of hole (facing top-left light)
        set_px(img, hole_x1 + 1, 5, gran[0])
        set_px(img, hole_x1 + 2, 5, gran[5])

    # 2. Draw Link 1 (left flat square-ended loop, x=1..22) and Link 3 (right flat loop, x=25..46)
    draw_flat_square_loop(1, 22, 7, 16)
    draw_flat_square_loop(25, 46, 31, 40)

    # 3. Draw Link 2 (center upright granite link, x=14..33, y=1..14) with true physical interlocking
    # 3a. Bottom horizontal bar of Link 2 passing UNDER Link 1's right nose and Link 3's left nose
    fill_rect(draw, 14, 12, 33, 14, gran[0])
    for x in range(15, 33):
        # Continuous stone bottom bar visible at y=13 under both flat links
        if x in (23, 24):
            c13 = gran[2]
        elif 18 <= x <= 22 or 25 <= x <= 29:
            c13 = gran[1]  # Shaded directly under the resting flat noses
        elif x < 18:
            c13 = gran[3]
        else:
            c13 = gran[2]
        set_px(img, x, 13, c13)

    # Visible top plane of Link 2's bottom bar inside the 2px gap (x=23..24) between the two noses
    for x in (23, 24):
        set_px(img, x, 9, gran[0])
        set_px(img, x, 10, gran[4] if x == 23 else gran[3])
        set_px(img, x, 11, gran[3] if x == 23 else gran[2])
        set_px(img, x, 12, gran[2])
        # Transparent hollow window through the center of upright Link 2 (y=6..8)
        for y in (6, 7, 8):
            img.putpixel((x, y), (0, 0, 0, 0))

    # Cast shadows from Link 2's upper arch onto the top of Link 1's nose (x=19..21) and Link 3's nose (x=26..28)
    for x in range(19, 22):
        set_px(img, x, 6, gran[2])
    for x in range(26, 29):
        set_px(img, x, 6, gran[2])

    # 3b. Left upright pillar (x=14..17, y=1..6) and right upright pillar (x=30..33, y=1..6)
    # plunging DOWN into Link 1's hole and Link 3's hole (behind front rails at y>=7!)
    for px0, px1, is_left in ((14, 17, True), (30, 33, False)):
        fill_rect(draw, px0, 1, px1, 7, gran[0])
        for y in range(2, 7):
            for x in range(px0 + 1, px1):
                if y <= 3:
                    col = gran[5] if is_left else gran[4]
                else:
                    col = gran[4] if (x == px0 + 1) else gran[3]
                set_px(img, x, y, col)

    # 3c. Upper horizontal arch beam of upright Link 2 (x=14..33, y=1..5) passing OVER both noses
    fill_rect(draw, 14, 1, 33, 5, gran[0])
    # Top plane of upright link (y=2..3)
    for x in range(15, 33):
        c2 = gran[6] if x < 26 else gran[5]
        c3 = gran[5] if x < 25 else gran[4]
        set_px(img, x, 2, c2)
        set_px(img, x, 3, gran_shade(5 if x < 24 else 4, x, 3, lo=4, hi=6))
    # Front carved face of upright link's upper beam (y=4)
    for x in range(15, 33):
        base = 3 if x < 27 else 2
        set_px(img, x, 4, gran_shade(base, x, 4, lo=2, hi=4))
    # Connect pillars smoothly into upper beam at y=5 (no horizontal seam across pillars x=15..16 and x=31..32)
    set_px(img, 15, 5, gran[4])
    set_px(img, 16, 5, gran[3])
    set_px(img, 31, 5, gran[3])
    set_px(img, 32, 5, gran[2])

    # Restore Link 1 & Link 3 front rail back outlines at y=7 in front of pillars
    fill_rect(draw, 14, 7, 17, 7, gran[0])
    fill_rect(draw, 30, 7, 33, 7, gran[0])

    return img


def make_dwarven_ratchet_brace() -> Image.Image:
    """
    32x32 px: A heavy cooper's strap clamp rests open in a broad C on the floor,
    with two bronze winding jaws and a square ratchet housing at the gap.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = PAL["steel"]
    bronze = PAL["yellow"]
    gun = PAL["kawara"]
    kuro = PAL["kuro"]

    # 1. Heavy forged steel C-strap collar in 3/4 top-down view
    cx, cy = 13.0, 13.2
    fy = 0.76
    r_in, r_out = 7.3, 11.0
    strap_h = 4.6
    gap_deg = 34.0

    in_top = [[False] * 32 for _ in range(32)]
    in_wall = [[False] * 32 for _ in range(32)]
    wall_info = {}

    for y in range(32):
        for x in range(32):
            # Check top flat rim plane (z = 0)
            dx = x - cx
            dy = (y - cy) / fy
            r0 = math.hypot(dx, dy)
            ang0 = math.degrees(math.atan2(dy, dx))
            if r_in <= r0 <= r_out and abs(ang0) >= gap_deg:
                in_top[y][x] = True
            else:
                # Check vertical curved band extruded downward z in (0, strap_h]
                for step in range(1, 20):
                    z = (step / 19.0) * strap_h
                    dyz = (y - (cy + z)) / fy
                    rz = math.hypot(dx, dyz)
                    angz = math.degrees(math.atan2(dyz, dx))
                    if r_in <= rz <= r_out and abs(angz) >= gap_deg:
                        in_wall[y][x] = True
                        wall_info[(x, y)] = (dx, dyz, rz, angz, z)
                        break

    def in_strap(x: int, y: int) -> bool:
        return 0 <= x < 32 and 0 <= y < 32 and (in_top[y][x] or in_wall[y][x])

    # Soft opaque contact shadow under the C-strap on the floor
    for y in range(14, 30):
        for x in range(1, 26):
            if in_strap(x, y) and not in_strap(x, y + 1):
                if y + 1 < 32:
                    set_px(img, x, y + 1, kuro[0] if 5 <= x <= 20 else kuro[1])

    # Paint vertical curved steel walls (inner back wall + outer front/left wall)
    for y in range(32):
        for x in range(32):
            if in_wall[y][x]:
                dx, dyz, rz, angz, z = wall_info[(x, y)]
                if y < 14:
                    # Inner concave back wall of the C: right side faces top-left light, left side in cast shadow
                    if dx > 2.5:
                        col = steel[4] if z < 2.5 else steel[3]
                    elif dx > -1.5:
                        col = steel[3] if z < 2.5 else steel[2]
                    else:
                        col = steel[2] if z < 2.0 else steel[1]
                else:
                    # Outer convex front/left wall of the C: left side bright, right/bottom shaded
                    if dx < -6.0:
                        col = steel[5] if z < 2.5 else steel[4]
                    elif dx < 0.0:
                        col = steel[4] if z < 2.8 else steel[3]
                    elif dx < 5.5:
                        col = steel[3] if z < 2.5 else steel[2]
                    else:
                        col = steel[2] if z < 2.2 else steel[1]
                set_px(img, x, y, col)

    # Paint flat 3/4 top rim plane of the heavy C-strap
    for y in range(32):
        for x in range(32):
            if in_top[y][x]:
                dx = x - cx
                dy = (y - cy) / fy
                # Smooth top-left directional lighting across top plane
                lit = (-dx * 0.7 - dy * 0.7) / 11.0
                if lit > 0.45:
                    col = steel[6]
                elif lit > 0.0:
                    col = steel[5]
                elif lit > -0.45:
                    col = steel[4]
                else:
                    col = steel[3]

                # Crisp bevel separation where top plane meets vertical walls below
                if y + 1 < 32 and in_wall[y + 1][x]:
                    if y < 13:
                        col = steel[2]  # Inner back rim edge
                    else:
                        col = steel[6] if dx < 1.0 else steel[5]  # Bright outer-front arris
                set_px(img, x, y, col)

    # Forged cooper's rivets along the outer front vertical wall of the C-strap
    for rx, ry in ((4, 16), (7, 21), (12, 23), (16, 23)):
        set_px(img, rx, ry, steel[6])
        set_px(img, rx, ry + 1, steel[1])

    # Crisp 1px steel[0] outline around the C-strap silhouette
    for y in range(32):
        for x in range(32):
            if in_strap(x, y):
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not in_strap(nx, ny):
                        set_px(img, x, y, steel[0])
                        break

    # 2. Upper Bronze Winding Jaw at upper-right end of the C gap (x=18..25, y=4..12)
    # Winding spindle pin at y=4..6, 3/4 bronze block top plane y=5..8, front jaw face y=9..12
    fill_rect(draw, 18, 5, 25, 12, bronze[0])
    fill_rect(draw, 20, 4, 23, 5, bronze[0])  # Raised bronze winding pin boss

    # Top plane of Upper Bronze Jaw (y=6..8)
    for y in range(6, 9):
        for x in range(19, 25):
            if y == 6 and x < 23:
                col = bronze[4]
            elif y == 8:
                col = bronze[4] if x < 22 else bronze[3]
            else:
                col = bronze[3] if x < 23 else bronze[2]
            set_px(img, x, y, col)
    # Raised winding spindle top highlight
    set_px(img, 21, 5, bronze[5])
    set_px(img, 22, 5, bronze[3])
    set_px(img, 21, 6, bronze[4])
    set_px(img, 22, 6, bronze[2])

    # Front vertical face of Upper Bronze Jaw (y=9..11) with winding strap slot
    for y in range(9, 12):
        for x in range(19, 25):
            if y == 10 and 20 <= x <= 23:
                col = bronze[0] if x in (21, 22) else bronze[1]  # Winding slot
            elif x == 19 and y == 9:
                col = bronze[3]
            elif x >= 23 or y == 11:
                col = bronze[1]
            else:
                col = bronze[2]
            set_px(img, x, y, col)

    # Ensure rows y=13..15 at the mouth (x=16..31) remain 100% open transparent gap
    for y in range(13, 16):
        for x in range(16, 32):
            img.putpixel((x, y), (0, 0, 0, 0))

    # 3. Lower Bronze Winding Jaw at lower-right end of the C gap (x=17..23, y=16..26)
    fill_rect(draw, 17, 17, 23, 26, bronze[0])
    fill_rect(draw, 19, 16, 22, 17, bronze[0])  # Matching bronze winding spindle boss

    # Top plane of Lower Bronze Jaw (y=18..20)
    for y in range(18, 21):
        for x in range(18, 23):
            if y == 18 and x < 21:
                col = bronze[4]
            elif y == 20:
                col = bronze[4] if x < 21 else bronze[3]
            else:
                col = bronze[3] if x < 22 else bronze[2]
            set_px(img, x, y, col)
    # Raised winding spindle top highlight
    set_px(img, 20, 17, bronze[5])
    set_px(img, 21, 17, bronze[3])
    set_px(img, 20, 18, bronze[4])
    set_px(img, 21, 18, bronze[2])

    # Front vertical face of Lower Bronze Jaw (y=21..25) with winding slot
    for y in range(21, 26):
        for x in range(18, 23):
            if y == 23 and 19 <= x <= 21:
                col = bronze[0] if x == 20 else bronze[1]
            elif x == 18 and y <= 22:
                col = bronze[3]
            elif x == 22 or y == 25:
                col = bronze[1]
            else:
                col = bronze[2]
            set_px(img, x, y, col)

    # 4. Square Ratchet Housing bolted right at the gap (x=23..30, y=16..26)
    # Crisp 8x6 foreshortened square top plane (y=16..21) + 8x5 square front box face (y=22..26)
    fill_rect(draw, 23, 16, 30, 26, gun[0])

    # Square top plane of ratchet housing (x=24..29, y=17..21)
    for y in range(17, 22):
        for x in range(24, 30):
            if y == 17 or x == 24:
                col = gun[5]
            elif y == 21:
                col = gun[6] if x < 27 else gun[4]  # Crisp front square edge highlight
            else:
                col = gun[4] if x < 28 else gun[3]
            set_px(img, x, y, col)

    # Recessed ratchet gear well, notched steel ratchet wheel, and bronze pawl on top plane
    fill_rect(draw, 25, 18, 28, 20, gun[1])
    set_px(img, 26, 18, steel[6])  # Toothed ratchet drive gear & square boss
    set_px(img, 27, 18, steel[4])
    set_px(img, 26, 19, steel[5])
    set_px(img, 27, 19, steel[3])
    set_px(img, 25, 20, bronze[4])  # Engaged bronze ratchet pawl

    # Front vertical square casing face (x=24..29, y=22..25)
    for y in range(22, 26):
        for x in range(24, 30):
            if x <= 25 and y <= 24:
                col = gun[3]
            elif x <= 28 and y <= 24:
                col = gun[2]
            else:
                col = gun[1]
            set_px(img, x, y, col)
    # Corner housing rivets on square front face
    set_px(img, 24, 22, gun[5])
    set_px(img, 29, 22, gun[4])

    # Opaque contact shadow beneath Lower Bronze Jaw and Square Ratchet Housing
    fill_rect(draw, 18, 27, 29, 27, kuro[0])
    set_px(img, 30, 27, kuro[1])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-core-box", (32, 32), make_dwarven_core_box()),
        ("fa-dwarven-carved-stone-chain", (48, 16), make_dwarven_carved_stone_chain()),
        ("fa-dwarven-ratchet-brace", (32, 32), make_dwarven_ratchet_brace()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()