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


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def stamp_layer_with_outline(
    img: Image.Image,
    pixels: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_col: tuple[int, int, int, int],
) -> None:
    for (x, y) in pixels:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in pixels:
                put(img, nx, ny, outline_col)
    for (x, y), col in pixels.items():
        put(img, x, y, col)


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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-garden-red-currant-standard (32x48)
# ---------------------------------------------------------------------------
def build_red_currant_standard() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    soil = PAL["soil"]
    moss = PAL["moss"]
    wood = PAL["wood"]
    fol = PAL["foliage"]
    red = PAL["red"]

    # 1. Soft opaque contact shadow under the standard tree base
    draw.ellipse([8, 43, 23, 46], fill=asphalt[1])
    draw.ellipse([10, 43, 21, 45], fill=asphalt[0])

    # Small soil/moss root collar grounding the trunk
    soil_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(11, 21):
        soil_px[(x, 43)] = soil[2] if x < 15 else soil[1]
    for x in range(12, 20):
        soil_px[(x, 44)] = soil[1]
    soil_px[(11, 43)] = moss[3]
    soil_px[(12, 43)] = moss[2]
    soil_px[(13, 43)] = soil[3]
    stamp_layer_with_outline(img, soil_px, soil[0])

    # 2. Short bare trunk (y=24..43 interior, outlined with wood[0])
    trunk_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(24, 44):
        if y <= 26:
            x0, x1 = 12, 19
        elif y <= 39:
            x0, x1 = 14, 17
        elif y <= 41:
            x0, x1 = 13, 18
        else:
            x0, x1 = 12, 19

        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, (x1 - x0))
            if y <= 28:
                # Cast shadow directly beneath crown
                col = wood[2] if rel < 0.35 else wood[1]
            else:
                if rel < 0.26:
                    col = wood[5]
                elif rel < 0.52:
                    col = wood[4]
                elif rel < 0.78:
                    col = wood[3]
                else:
                    col = wood[1]
            trunk_px[(x, y)] = col

    # Bark grain highlights, knot, and root toes
    for hy in (35, 36, 39, 40):
        trunk_px[(14, hy)] = wood[6]
    trunk_px[(13, 41)] = wood[5]
    trunk_px[(12, 42)] = wood[5]
    trunk_px[(13, 42)] = wood[4]
    trunk_px[(15, 37)] = wood[2]
    trunk_px[(15, 38)] = wood[1]
    trunk_px[(15, 43)] = wood[1]
    trunk_px[(16, 43)] = wood[1]
    # Cast shadow from center currant bunch onto trunk shaft
    for cy in (33, 34, 35):
        for cx in (14, 15, 16):
            if (cx, cy) in trunk_px:
                trunk_px[(cx, cy)] = wood[2] if cx == 14 and cy == 35 else wood[1]

    stamp_layer_with_outline(img, trunk_px, wood[0])

    # 3. Flat-topped leafy crown in 3/4 top-down view
    # Top plane plateau: y=4..12 (broad flat horizontal table of foliage)
    # Front face: y=13..24 (deep vertical/curved wall of leaf clusters)
    crown_spans = {
        4: (7, 24),
        5: (5, 26),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (6, 25),
    }
    crown_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y, (x0, x1) in crown_spans.items():
        for x in range(x0, x1 + 1):
            # Subtle scalloped edge cutouts for natural foliage silhouette
            if y == 4 and x in (13, 19):
                continue
            if y == 24 and x in (11, 12, 19, 20):
                continue
            if x == 2 and y in (10, 13, 17):
                continue
            if x == 29 and y in (10, 14, 17):
                continue

            # Determine top flat plane vs front vertical face
            # Flat elliptical plateau centered around (15.5, 8.2)
            dx_top = (x - 15.5) / 12.2
            dy_top = (y - 8.2) / 4.4
            in_top_plane = (dx_top * dx_top + dy_top * dy_top) <= 1.0 and y <= 12

            if in_top_plane:
                # Bright upward-facing flat top plane with top-left light
                if x < 18 and y < 10:
                    col = fol[5]
                elif x < 23:
                    col = fol[4]
                else:
                    col = fol[3]
            else:
                # Front face of crown shaded top-left to bottom-right
                light = (29 - x) * 0.45 + (24 - y) * 1.05
                if light > 18.0:
                    col = fol[4]
                elif light > 12.0:
                    col = fol[3]
                elif light > 6.5:
                    col = fol[2]
                else:
                    col = fol[1]
            crown_px[(x, y)] = col

    # Crisp leaf-tuft clusters across the flat top plane
    top_tufts = [
        (6, 6, fol[6]), (7, 6, fol[6]), (8, 5, fol[6]), (9, 6, fol[5]),
        (11, 5, fol[6]), (12, 5, fol[6]), (12, 6, fol[5]), (10, 7, fol[3]),
        (15, 6, fol[6]), (16, 6, fol[5]), (17, 5, fol[5]), (15, 7, fol[3]),
        (20, 6, fol[5]), (21, 6, fol[5]), (22, 7, fol[4]), (19, 8, fol[3]),
        (5, 8, fol[6]), (6, 8, fol[6]), (7, 9, fol[5]), (9, 9, fol[5]),
        (13, 8, fol[5]), (14, 8, fol[6]), (18, 9, fol[5]), (23, 9, fol[4]),
    ]
    for tx, ty, tcol in top_tufts:
        if (tx, ty) in crown_px:
            crown_px[(tx, ty)] = tcol

    # Front brow ridge where the flat top plane meets the front face (y=11..13)
    brow_clusters = [
        (4, 11, fol[6]), (5, 11, fol[6]), (6, 12, fol[5]), (5, 13, fol[2]),
        (8, 11, fol[6]), (9, 11, fol[6]), (10, 12, fol[5]), (9, 13, fol[2]),
        (12, 12, fol[6]), (13, 12, fol[6]), (14, 12, fol[5]), (13, 13, fol[2]),
        (16, 12, fol[5]), (17, 12, fol[6]), (18, 12, fol[5]), (17, 13, fol[2]),
        (20, 11, fol[5]), (21, 12, fol[5]), (22, 12, fol[4]), (21, 13, fol[2]),
        (24, 11, fol[5]), (25, 11, fol[4]), (26, 12, fol[4]), (25, 13, fol[1]),
    ]
    for bx, by, bcol in brow_clusters:
        if (bx, by) in crown_px:
            crown_px[(bx, by)] = bcol

    # Layered front-face leaf clusters for crisp volume (y=15..22)
    front_tufts = [
        (4, 15, fol[5]), (5, 15, fol[5]), (6, 16, fol[4]), (5, 17, fol[2]),
        (9, 15, fol[5]), (10, 15, fol[4]), (11, 16, fol[4]), (10, 17, fol[2]),
        (14, 15, fol[4]), (15, 15, fol[5]), (16, 16, fol[4]), (15, 17, fol[2]),
        (19, 15, fol[4]), (20, 16, fol[4]), (21, 16, fol[3]), (20, 17, fol[1]),
        (24, 15, fol[4]), (25, 16, fol[3]), (26, 16, fol[3]), (25, 17, fol[1]),
        (6, 18, fol[4]), (7, 18, fol[4]), (11, 18, fol[4]), (12, 19, fol[3]),
        (17, 18, fol[3]), (18, 19, fol[3]), (22, 18, fol[3]), (23, 19, fol[2]),
    ]
    for fx, fy, fcol in front_tufts:
        if (fx, fy) in crown_px:
            crown_px[(fx, fy)] = fcol

    # Deep leaf pockets behind the three currant bunches
    for pocket_x in (7, 8, 9, 14, 15, 16, 17, 22, 23, 24):
        for pocket_y in (19, 20, 21, 22, 23, 24):
            if (pocket_x, pocket_y) in crown_px:
                crown_px[(pocket_x, pocket_y)] = fol[1]

    stamp_layer_with_outline(img, crown_px, fol[0])

    # 4. Three heavy bunches of red currants dropping below the crown's front edge
    def draw_currant_bunch(
        stems: list[tuple[int, int, tuple[int, int, int, int]]],
        berries: list[tuple[int, int, bool]],
    ) -> None:
        bunch_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        # Base fill and dark berry-to-berry crevices
        for bx, by, _ in berries:
            for dy in (-1, 0, 1, 2):
                for dx in (-1, 0, 1, 2):
                    if (dx in (-1, 2)) and (dy in (-1, 2)):
                        continue
                    px_coord = (bx + dx, by + dy)
                    if dx in (0, 1) and dy in (0, 1):
                        bunch_px[px_coord] = red[2]
                    elif px_coord not in bunch_px:
                        bunch_px[px_coord] = red[1]

        # Paint individual glossy 2x2 spherical currants on top
        for bx, by, bright in berries:
            bunch_px[(bx, by)] = red[5] if bright else red[4]
            bunch_px[(bx + 1, by)] = red[4] if bright else red[3]
            bunch_px[(bx, by + 1)] = red[3]
            bunch_px[(bx + 1, by + 1)] = red[2] if bright else red[1]

        stamp_layer_with_outline(img, bunch_px, red[0])
        for sx, sy, scol in stems:
            put(img, sx, sy, scol)

    # Left heavy bunch (drops to y=33, well below y=25 crown front edge)
    draw_currant_bunch(
        stems=[(8, 19, fol[5]), (8, 20, fol[3]), (7, 19, fol[1])],
        berries=[
            (6, 21, True), (9, 21, False),
            (5, 23, True), (8, 23, True), (10, 24, False),
            (6, 26, True), (9, 26, False),
            (6, 28, True), (8, 28, False),
            (7, 30, True),
        ],
    )

    # Center heavy bunch (drops to y=34, leaving bare trunk y=35..44 clearly exposed)
    draw_currant_bunch(
        stems=[(15, 20, fol[5]), (16, 20, fol[3]), (15, 21, fol[4])],
        berries=[
            (13, 22, True), (16, 22, False),
            (13, 24, True), (15, 24, True), (17, 25, False),
            (14, 27, True), (16, 27, False),
            (14, 29, True), (16, 29, False),
            (15, 31, True),
        ],
    )

    # Right heavy bunch (drops to y=32, well below y=25 crown front edge)
    draw_currant_bunch(
        stems=[(23, 19, fol[4]), (23, 20, fol[3]), (24, 19, fol[1])],
        berries=[
            (21, 21, True), (24, 21, False),
            (20, 23, True), (23, 23, True), (25, 24, False),
            (21, 26, True), (24, 26, False),
            (22, 28, True), (24, 28, False),
            (22, 29, True),
        ],
    )

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-garden-potted-strawberry-runner (48x16)
# ---------------------------------------------------------------------------
def build_potted_strawberry_runner() -> Image.Image:
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    brick = PAL["brick"]
    soil = PAL["soil"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    red = PAL["red"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadows under pot, resting berry, and rooted tuft
    hline(img, 3, 18, 14, asphalt[1])
    hline(img, 5, 16, 14, asphalt[0])
    hline(img, 5, 16, 15, asphalt[1])
    hline(img, 7, 14, 15, asphalt[0])

    hline(img, 22, 30, 14, asphalt[1])
    hline(img, 24, 28, 14, asphalt[0])
    hline(img, 24, 28, 15, asphalt[1])

    hline(img, 34, 45, 14, asphalt[1])
    hline(img, 36, 43, 14, asphalt[0])
    hline(img, 36, 43, 15, asphalt[1])

    # 2. Broad red clay pot (x=2..19, y=4..14) with 3/4 top elliptical rim & soil
    pot_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    # Top plane rim & dark soil opening (y=5..8)
    for x in range(4, 18):
        pot_px[(x, 5)] = brick[5] if x < 11 else brick[4]
    for x in range(3, 19):
        if x in (3, 4):
            pot_px[(x, 6)] = brick[6] if x == 3 else brick[5]
        elif x in (17, 18):
            pot_px[(x, 6)] = brick[3] if x == 17 else brick[2]
        else:
            pot_px[(x, 6)] = soil[2] if x < 10 else (soil[1] if x < 14 else soil[0])
    for x in range(3, 19):
        if x in (3, 4):
            pot_px[(x, 7)] = brick[6] if x == 3 else brick[5]
        elif x in (17, 18):
            pot_px[(x, 7)] = brick[3] if x == 17 else brick[2]
        else:
            pot_px[(x, 7)] = soil[3] if x in (8, 9) else (soil[2] if x < 12 else soil[1])
    # Front upper lip of the broad clay rim (y=8)
    for x in range(3, 19):
        if x < 8:
            pot_px[(x, 8)] = brick[6]
        elif x < 13:
            pot_px[(x, 8)] = brick[5]
        elif x < 16:
            pot_px[(x, 8)] = brick[4]
        else:
            pot_px[(x, 8)] = brick[3]
    # Rolled pot collar front face (y=9)
    for x in range(3, 19):
        if x == 3:
            pot_px[(x, 9)] = brick[4]
        elif x < 9:
            pot_px[(x, 9)] = brick[5]
        elif x < 13:
            pot_px[(x, 9)] = brick[4]
        elif x < 16:
            pot_px[(x, 9)] = brick[3]
        else:
            pot_px[(x, 9)] = brick[2] if x == 16 else brick[1]
    # Under-collar recessed shadow groove (y=10)
    for x in range(4, 18):
        pot_px[(x, 10)] = brick[2] if x < 11 else brick[1]
    # Tapered lower terracotta body (y=11..13)
    for y, (x0, x1) in ((11, (4, 17)), (12, (5, 16)), (13, (6, 15))):
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, (x1 - x0))
            if rel < 0.16:
                col = brick[4]
            elif rel < 0.42:
                col = brick[5]
            elif rel < 0.65:
                col = brick[4] if y < 13 else brick[3]
            elif rel < 0.84:
                col = brick[3] if y < 13 else brick[2]
            else:
                col = brick[1]
            pot_px[(x, y)] = col

    stamp_layer_with_outline(img, pot_px, brick[0])

    # 3. Rooted soil pad and visible rootlets under the smaller right tuft (x=35..44, y=11..13)
    tuft_soil_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(36, 44):
        tuft_soil_px[(x, 12)] = soil[3] if x < 39 else (soil[2] if x < 42 else soil[1])
    for x in range(35, 45):
        tuft_soil_px[(x, 13)] = soil[2] if x < 39 else soil[1]
    # Pale fibrous rootlets gripping into the earth
    tuft_soil_px[(37, 11)] = soil[5]
    tuft_soil_px[(36, 12)] = soil[4]
    tuft_soil_px[(39, 11)] = soil[5]
    tuft_soil_px[(39, 12)] = soil[4]
    tuft_soil_px[(42, 11)] = soil[4]
    tuft_soil_px[(43, 12)] = soil[3]
    stamp_layer_with_outline(img, tuft_soil_px, soil[0])

    # 4. Low strawberry mother plant in the pot (x=1..20, y=0..8)
    mother_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    def paint_leaflet(
        target: dict[tuple[int, int], tuple[int, int, int, int]],
        coords: list[tuple[int, int, int]],
    ) -> None:
        for lx, ly, shade in coords:
            target[(lx, ly)] = fol[shade]

    # Back-left broad leaflet
    paint_leaflet(mother_px, [
        (6, 1, 6), (7, 1, 6), (8, 1, 5),
        (5, 2, 6), (6, 2, 5), (7, 2, 6), (8, 2, 5), (9, 2, 4),
        (6, 3, 5), (7, 3, 4), (8, 3, 5), (9, 3, 4), (10, 3, 3),
        (8, 4, 3), (9, 4, 3), (10, 4, 2),
    ])
    # Back-right broad leaflet
    paint_leaflet(mother_px, [
        (13, 1, 5), (14, 1, 5), (15, 1, 4),
        (11, 2, 5), (12, 2, 5), (13, 2, 6), (14, 2, 4), (15, 2, 4), (16, 2, 3),
        (11, 3, 4), (12, 3, 5), (13, 3, 4), (14, 3, 4), (15, 3, 3),
        (11, 4, 2), (12, 4, 3), (13, 4, 2),
    ])
    # Left overhanging leaflet spilling over left rim
    paint_leaflet(mother_px, [
        (3, 3, 6), (4, 3, 6), (5, 3, 5),
        (2, 4, 6), (3, 4, 5), (4, 4, 6), (5, 4, 5), (6, 4, 4), (7, 4, 3),
        (2, 5, 5), (3, 5, 5), (4, 5, 4), (5, 5, 4), (6, 5, 3), (7, 5, 2),
        (3, 6, 4), (4, 6, 3),
    ])
    # Front-left low leaflet resting over front-left pot rim (leaves right soil/rim visible)
    paint_leaflet(mother_px, [
        (8, 5, 4), (9, 5, 5), (10, 5, 4), (11, 5, 2),
        (5, 6, 6), (6, 6, 5), (7, 6, 6), (8, 6, 5), (9, 6, 4), (10, 6, 3),
        (5, 7, 5), (6, 7, 5), (7, 7, 4), (8, 7, 4), (9, 7, 3),
    ])
    # Right leaflet extending over right pot rim where runner launches
    paint_leaflet(mother_px, [
        (14, 4, 5), (15, 4, 5), (16, 4, 4), (17, 4, 4),
        (13, 5, 3), (14, 5, 4), (15, 5, 5), (16, 5, 4), (17, 5, 4), (18, 5, 3), (19, 5, 3),
        (15, 6, 3), (16, 6, 3), (17, 6, 2), (18, 6, 2),
    ])
    # Cast shadow of overhanging front-left leaf on pot collar
    put(img, 5, 9, brick[2])
    put(img, 6, 9, brick[2])
    put(img, 7, 9, brick[3])

    # 5. Smaller rooted tuft on the right (x=33..46, y=3..12)
    tuft_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    # Upper-left leaflet
    paint_leaflet(tuft_px, [
        (35, 4, 6), (36, 4, 6), (37, 4, 5),
        (35, 5, 6), (36, 5, 5), (37, 5, 6), (38, 5, 4),
        (36, 6, 4), (37, 6, 4), (38, 6, 3),
    ])
    # Upper-right leaflet
    paint_leaflet(tuft_px, [
        (41, 4, 5), (42, 4, 5), (43, 4, 4),
        (40, 5, 5), (41, 5, 5), (42, 5, 4), (43, 5, 4), (44, 5, 3),
        (40, 6, 3), (41, 6, 4), (42, 6, 3), (43, 6, 2),
    ])
    # Lower-left leaflet
    paint_leaflet(tuft_px, [
        (34, 8, 6), (35, 8, 5), (36, 8, 5), (37, 8, 4),
        (34, 9, 5), (35, 9, 5), (36, 9, 4), (37, 9, 3),
        (35, 10, 4), (36, 10, 3),
    ])
    # Lower-right leaflet
    paint_leaflet(tuft_px, [
        (41, 8, 4), (42, 8, 5), (43, 8, 4), (44, 8, 3),
        (41, 9, 3), (42, 9, 4), (43, 9, 3), (44, 9, 3), (45, 9, 2),
        (42, 10, 2), (43, 10, 2),
    ])
    # Crown center of the smaller tuft
    paint_leaflet(tuft_px, [
        (38, 7, 5), (39, 7, 6), (40, 7, 4),
        (38, 8, 3), (39, 8, 4), (40, 8, 3),
        (38, 9, 2), (39, 9, 3), (40, 9, 2),
        (39, 10, 2),
    ])

    # 6. One thick runner arching from the potted plant to the smaller rooted tuft
    runner_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    runner_arch = [
        (16, 5), (17, 4), (18, 4), (19, 4),
        (20, 3), (21, 3), (22, 3),
        (23, 2), (24, 2), (25, 2), (26, 2), (27, 2), (28, 2),
        (29, 3), (30, 3), (31, 3),
        (32, 4), (33, 4),
        (34, 5), (35, 6), (36, 7), (37, 7),
    ]
    for rx, ry in runner_arch:
        # 2px thick stolon core (bright yellow-green top, mid-green underside)
        runner_px[(rx, ry)] = moss[5] if 20 <= rx <= 31 else fol[6]
        runner_px[(rx, ry + 1)] = fol[4] if rx < 33 else fol[3]
    # Small stolon node bract midway along the arch & short fruiting pedicel stem
    runner_px[(27, 1)] = fol[6]
    runner_px[(21, 5)] = fol[4]
    runner_px[(22, 6)] = fol[4]

    # Combine plant foliage & runner so their shared fol[0] outline connects smoothly
    all_green_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    all_green_px.update(mother_px)
    all_green_px.update(tuft_px)
    all_green_px.update(runner_px)
    stamp_layer_with_outline(img, all_green_px, fol[0])

    # Re-stamp runner interior + partial separation outline over pot rim so it pops forward
    for rx, ry in runner_arch:
        if 17 <= rx <= 20:
            put(img, rx, ry - 1, fol[0])
            put(img, rx, ry + 2, fol[0])
        put(img, rx, ry, moss[5] if 20 <= rx <= 31 else fol[6])
        put(img, rx, ry + 1, fol[4] if rx < 33 else fol[3])

    # 7. Ripe berry resting on the ground between pot and tuft (x=21..30, y=7..13)
    # Plump red conical strawberry body
    berry_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    berry_rows = {
        8: [(24, red[4]), (25, red[5]), (26, red[5]), (27, red[4])],
        9: [(24, red[4]), (25, yellow[4]), (26, red[4]), (27, red[3]), (28, yellow[3]), (29, red[3])],
        10: [(23, red[3]), (24, red[4]), (25, red[3]), (26, red[3]), (27, yellow[4]), (28, red[3]), (29, red[2])],
        11: [(24, red[2]), (25, yellow[3]), (26, red[3]), (27, red[2]), (28, red[2]), (29, red[1])],
        12: [(24, red[2]), (25, red[1]), (26, red[2]), (27, red[1]), (28, red[1])],
    }
    for by, cols in berry_rows.items():
        for bx, bcol in cols:
            berry_px[(bx, by)] = bcol
    stamp_layer_with_outline(img, berry_px, red[0])

    # Crisp green leafy calyx hugging the berry's upper-left shoulder
    calyx_px: dict[tuple[int, int], tuple[int, int, int, int]] = {
        (22, 8): fol[5], (23, 8): fol[5], (24, 8): fol[4],
        (22, 9): fol[4], (23, 9): fol[6],
        (22, 10): fol[3], (23, 10): fol[4],
    }
    for (cx, cy) in calyx_px:
        for nx, ny in ((cx - 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if (nx, ny) not in calyx_px and (nx, ny) not in berry_px:
                put(img, nx, ny, fol[0])
    for (cx, cy), ccol in calyx_px.items():
        put(img, cx, cy, ccol)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-garden-dahlia (32x32)
# ---------------------------------------------------------------------------
def rasterize_pointed_petal(
    bx: float,
    by: float,
    tx: int,
    ty: int,
    max_hw: float,
    base_shade: int,
) -> dict[tuple[int, int], tuple[int, int, int, int]]:
    orange = PAL["orange"]
    vx = tx - bx
    vy = ty - by
    length = math.hypot(vx, vy)
    if length < 0.5:
        return {(tx, ty): orange[base_shade]}
    ux, uy = vx / length, vy / length
    px, py = -uy, ux

    x_min = max(1, int(math.floor(min(bx, tx) - max_hw - 1)))
    x_max = min(30, int(math.ceil(max(bx, tx) + max_hw + 1)))
    y_min = max(1, int(math.floor(min(by, ty) - max_hw - 1)))
    y_max = min(30, int(math.ceil(max(by, ty) + max_hw + 1)))

    out: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = x - bx
            dy = y - by
            along = dx * ux + dy * uy
            perp = dx * px + dy * py
            t = along / length
            if -0.05 <= t <= 1.02:
                tc = max(0.0, min(1.0, t))
                if tc <= 0.42:
                    hw = max_hw * (0.42 + 0.58 * (tc / 0.42))
                else:
                    hw = max_hw * (((1.0 - tc) / 0.58) ** 0.85)
                if abs(perp) <= hw:
                    # Longitudinal ridge highlight & lateral petal-edge crease
                    if tc > 0.72:
                        s = min(5, base_shade + 1)
                    elif abs(perp) <= 0.65 and tc > 0.30:
                        s = min(5, base_shade + 1)
                    elif abs(perp) > hw - 0.62 and tc < 0.82:
                        s = max(1, base_shade - 1)
                    elif tc < 0.24:
                        s = max(1, base_shade - 1)
                    else:
                        s = base_shade
                    out[(x, y)] = orange[s]

    # Guarantee razor-sharp 1px pointed tip
    out[(tx, ty)] = orange[min(5, base_shade + 1)]
    return out


def petal_base_shade(bx: float, by: float, tx: int, ty: int) -> int:
    # Light comes from top-left (-0.7, -0.7)
    vx, vy = tx - bx, ty - by
    length = max(0.1, math.hypot(vx, vy))
    dot = (vx / length) * (-0.68) + (vy / length) * (-0.73)
    if dot > 0.35:
        return 4
    if dot > -0.25:
        return 3
    return 2


def build_dahlia() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    grn = PAL["green"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow under the paired dark leaves & stem
    draw.ellipse([5, 28, 26, 30], fill=asphalt[1])
    draw.ellipse([8, 28, 23, 30], fill=asphalt[0])

    # 2. Sturdy central stem base between the paired leaves
    stem_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(23, 29):
        stem_px[(13, y)] = grn[3] if y > 25 else grn[2]
        stem_px[(14, y)] = grn[2] if y > 25 else grn[1]
    stamp_layer_with_outline(img, stem_px, grn[0])

    # 3. Paired dark leaves spreading left and right below the bloom (green[0..4])
    leaves_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Left dark leaf (x=2..13, y=19..27, pointed tip at x=2, y=21)
    left_spans = {
        19: (6, 10),
        20: (4, 12),
        21: (2, 13),
        22: (3, 13),
        23: (4, 13),
        24: (5, 13),
        25: (6, 12),
        26: (7, 11),
        27: (8, 10),
    }
    for y, (x0, x1) in left_spans.items():
        for x in range(x0, x1 + 1):
            if y <= 21:
                col = grn[3]
            elif y <= 24:
                col = grn[2]
            else:
                col = grn[1]
            leaves_px[(x, y)] = col
    # Left leaf top-left edge glint & central vein
    for vx, vy in ((5, 19), (6, 19), (4, 20), (3, 21), (5, 21), (7, 22), (9, 23), (11, 24)):
        leaves_px[(vx, vy)] = grn[4] if vx < 8 else grn[3]

    # Right dark leaf (x=15..29, y=20..27, pointed tip at x=29, y=22)
    right_spans = {
        20: (19, 24),
        21: (16, 27),
        22: (15, 29),
        23: (15, 28),
        24: (15, 27),
        25: (16, 25),
        26: (18, 24),
        27: (19, 22),
    }
    for y, (x0, x1) in right_spans.items():
        for x in range(x0, x1 + 1):
            if y <= 21 and x >= 20:
                col = grn[3]
            elif y <= 24:
                col = grn[2]
            else:
                col = grn[1]
            leaves_px[(x, y)] = col
    # Right leaf central midrib vein
    for vx, vy in ((17, 24), (19, 23), (21, 23), (23, 22), (25, 22), (27, 22)):
        leaves_px[(vx, vy)] = grn[3]
    # Cast shadow on inner upper leaf bases directly under the large dahlia
    for sx in range(9, 14):
        for sy in (20, 21, 22, 23):
            if (sx, sy) in leaves_px:
                leaves_px[(sx, sy)] = grn[1]
    for sx in range(15, 20):
        for sy in (21, 22, 23):
            if (sx, sy) in leaves_px:
                leaves_px[(sx, sy)] = grn[1]

    stamp_layer_with_outline(img, leaves_px, grn[0])

    # 4. Smaller round bud at the upper-right shoulder (x=23..30, y=3..11)
    # Short angled bud stem behind the shoulder
    bud_stem_px: dict[tuple[int, int], tuple[int, int, int, int]] = {
        (21, 12): grn[2], (22, 11): grn[2], (23, 10): grn[3], (24, 10): grn[2],
    }
    stamp_layer_with_outline(img, bud_stem_px, grn[0])

    # Globose round orange bud top (x=24..29, y=4..8) cupped by dark green sepals (y=7..9)
    bud_orange_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(4, 9):
        for x in range(24, 30):
            if (x in (24, 29)) and (y in (4, 8)):
                continue
            if x <= 26 and y <= 5:
                col = orange[5] if (x, y) in ((25, 4), (25, 5), (26, 5)) else orange[4]
            elif x <= 27 and y <= 7:
                col = orange[3]
            else:
                col = orange[2]
            bud_orange_px[(x, y)] = col
    # Subtle curled petal seam inside the tight round bud
    bud_orange_px[(27, 5)] = orange[2]
    bud_orange_px[(26, 6)] = orange[2]
    stamp_layer_with_outline(img, bud_orange_px, orange[0])

    # Cupped green calyx bracts hugging the bottom of the round bud
    bud_calyx_px: dict[tuple[int, int], tuple[int, int, int, int]] = {
        (24, 7): grn[3], (24, 8): grn[3], (25, 8): grn[3], (25, 9): grn[2],
        (26, 8): grn[2], (26, 9): grn[2], (27, 8): grn[2], (27, 9): grn[1],
        (28, 8): grn[1], (28, 9): grn[1], (29, 7): grn[1], (29, 8): grn[1],
    }
    for (cx, cy) in bud_calyx_px:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy + 1)):
            if (nx, ny) not in bud_calyx_px and (nx, ny) not in bud_orange_px:
                put(img, nx, ny, grn[0])
    for (cx, cy), ccol in bud_calyx_px.items():
        put(img, cx, cy, ccol)

    # 5. One large orange dahlia in 3/4 view with 3 stepped rings of pointed petals
    # Ring 1 (Outer/lowest tier — 12 pointed petals radiating from (12.0, 11.8))
    ring1_tips = [
        (12, 3), (7, 4), (4, 7), (2, 11), (3, 16), (7, 21),
        (12, 23), (17, 21), (21, 16), (22, 11), (20, 7), (17, 4),
    ]
    ring1_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for tx, ty in ring1_tips:
        bshade = petal_base_shade(12.0, 11.8, tx, ty)
        p_map = rasterize_pointed_petal(12.0, 11.8, tx, ty, 2.45, bshade)
        for coord, col in p_map.items():
            # Keep brighter petal ridge when adjacent petals touch at base
            if coord not in ring1_px or orange.index(col) > orange.index(ring1_px[coord]):
                ring1_px[coord] = col
    stamp_layer_with_outline(img, ring1_px, orange[0])

    # Ring 2 (Middle stepped tier — 10 interleaved pointed petals around (12.0, 10.8))
    ring2_tips = [
        (9, 5), (15, 5),
        (6, 8), (18, 8),
        (5, 12), (19, 12),
        (7, 16), (17, 16),
        (10, 19), (14, 19),
    ]
    ring2_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for tx, ty in ring2_tips:
        bshade = petal_base_shade(12.0, 10.8, tx, ty)
        p_map = rasterize_pointed_petal(12.0, 10.8, tx, ty, 2.05, bshade)
        for coord, col in p_map.items():
            if coord not in ring2_px or orange.index(col) > orange.index(ring2_px[coord]):
                ring2_px[coord] = col

    # Step-shadow collar separating Ring 2 above Ring 1
    for (x, y) in ring2_px:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in ring2_px:
                step_col = orange[0] if (dy > 0 or dx > 0) else orange[1]
                put(img, nx, ny, step_col)
    for (x, y), col in ring2_px.items():
        put(img, x, y, col)

    # Ring 3 (Inner cupped stepped tier — 8 pointed petals around (12.0, 10.0))
    ring3_tips = [
        (12, 6),
        (9, 7), (15, 7),
        (8, 10), (16, 10),
        (9, 13), (15, 13),
        (12, 15),
    ]
    ring3_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for tx, ty in ring3_tips:
        bshade = min(4, petal_base_shade(12.0, 10.0, tx, ty) + 1)
        p_map = rasterize_pointed_petal(12.0, 10.0, tx, ty, 1.55, bshade)
        for coord, col in p_map.items():
            if coord not in ring3_px or orange.index(col) > orange.index(ring3_px[coord]):
                ring3_px[coord] = col

    # Step-shadow collar separating Ring 3 above Ring 2
    for (x, y) in ring3_px:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in ring3_px:
                step_col = orange[0] if (dy > 0 or dx > 0) else orange[1]
                put(img, nx, ny, step_col)
    for (x, y), col in ring3_px.items():
        put(img, x, y, col)

    # Tight golden-orange floret center eye shifted upward for 3/4 perspective (cx=12, cy=10)
    eye_collar = [
        (11, 8), (12, 8), (13, 8),
        (10, 9), (14, 9),
        (10, 10), (14, 10),
        (11, 11), (12, 11), (13, 11),
    ]
    for ex, ey in eye_collar:
        put(img, ex, ey, orange[1] if ey <= 9 else orange[0])

    eye_florets = {
        (11, 9): yellow[5],
        (12, 9): yellow[4],
        (13, 9): yellow[3],
        (11, 10): yellow[4],
        (12, 10): yellow[2],
        (13, 10): yellow[3],
    }
    for (fx, fy), fcol in eye_florets.items():
        put(img, fx, fy, fcol)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-red-currant-standard", (32, 48), build_red_currant_standard()),
        ("fa-garden-potted-strawberry-runner", (48, 16), build_potted_strawberry_runner()),
        ("fa-garden-dahlia", (32, 32), build_dahlia()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()