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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgb for ramp in PAL.values() for rgb in ramp}


def put(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img: Image.Image, x1: int, x2: int, y: int, rgb: tuple[int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, rgb)


def ellipse_set(cx: float, cy: float, rx: float, ry: float, w: int, h: int) -> set[tuple[int, int]]:
    pts: set[tuple[int, int]] = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def is_boundary(pt: tuple[int, int], mask: set[tuple[int, int]]) -> bool:
    x, y = pt
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_bookbinding_stool() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    red = PAL["red"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow under the 3 book legs
    for (x, y) in ellipse_set(15.5, 26.8, 11.8, 3.2, w, h):
        put(img, x, y, asphalt[1])
    for (x, y) in ellipse_set(15.5, 26.8, 9.4, 2.2, w, h):
        put(img, x, y, asphalt[0])
    for (x, y) in ellipse_set(7.5, 26.8, 4.0, 1.8, w, h):
        put(img, x, y, asphalt[0])
    for (x, y) in ellipse_set(23.5, 26.8, 4.0, 1.8, w, h):
        put(img, x, y, asphalt[0])
    for (x, y) in ellipse_set(15.5, 28.5, 4.8, 2.1, w, h):
        put(img, x, y, asphalt[1])
    for (x, y) in ellipse_set(15.5, 28.4, 3.8, 1.5, w, h):
        put(img, x, y, asphalt[0])

    # 2. Central dark walnut hub beneath seat connecting the 3 vertical books
    draw.rectangle([10, 14, 21, 22], fill=(*darkwood[1], 255))
    draw.rectangle([11, 15, 20, 21], fill=(*darkwood[2], 255))
    hline(img, 10, 21, 23, darkwood[0])

    # 3. Left closed book leg (curved red spine facing outward-left, pages inward)
    for y in range(14, 28):
        if 16 <= y <= 25:
            put(img, 4, y, red[0])
            put(img, 5, y, red[5] if y <= 20 else red[4])
        elif y in (15, 26):
            put(img, 5, y, red[0])
        if y in (14, 27):
            put(img, 6, y, red[0])
            put(img, 7, y, red[0])
            put(img, 8, y, red[0])
        else:
            put(img, 6, y, red[4] if y <= 20 else red[3])
            put(img, 7, y, red[3] if y <= 19 else red[2])
            put(img, 8, y, red[1])

    # Gold raised binding ribs on left book spine
    for by in (17, 21, 25):
        put(img, 5, by, yellow[4])
        put(img, 6, by, yellow[3])
        put(img, 7, by, yellow[2])

    # Left book inner cream page block & back cover edge facing stool center
    for y in range(14, 26):
        put(img, 9, y, cream[4] if y % 2 == 0 else cream[5])
        put(img, 10, y, cream[2] if y % 2 == 0 else cream[3])
    put(img, 9, 26, cream[0])
    put(img, 10, 26, cream[0])
    for y in range(14, 25):
        put(img, 11, y, red[1])
    put(img, 11, 25, red[0])

    # 4. Right closed book leg (curved red spine facing outward-right, pages inward)
    for y in range(14, 28):
        if 16 <= y <= 25:
            put(img, 27, y, red[0])
            put(img, 26, y, red[1])
        elif y in (15, 26):
            put(img, 26, y, red[0])
        if y in (14, 27):
            put(img, 25, y, red[0])
            put(img, 24, y, red[0])
            put(img, 23, y, red[0])
        else:
            put(img, 25, y, red[2] if y <= 21 else red[1])
            put(img, 24, y, red[3] if y <= 20 else red[2])
            put(img, 23, y, red[2])

    # Gold raised binding ribs on right book spine
    for by in (17, 21, 25):
        put(img, 24, by, yellow[3])
        put(img, 25, by, yellow[2])
        put(img, 26, by, yellow[1])

    # Right book inner cream page block & cover edge facing stool center
    for y in range(14, 26):
        put(img, 22, y, cream[2] if y % 2 == 0 else cream[3])
        put(img, 21, y, cream[1] if y % 2 == 0 else cream[2])
    put(img, 22, 26, cream[0])
    put(img, 21, 26, cream[0])
    for y in range(14, 25):
        put(img, 20, y, red[1])
    put(img, 20, 25, red[0])

    # 5. Front-center closed book leg (curved vertical red spine facing viewer)
    for y in range(15, 29):
        put(img, 12, y, red[0])
        put(img, 19, y, red[0])
        if y < 28:
            put(img, 13, y, red[3])
            put(img, 14, y, red[5] if 18 <= y <= 21 else red[4])
            put(img, 15, y, red[4] if 18 <= y <= 20 else red[3])
            put(img, 16, y, red[2])
            put(img, 17, y, red[2] if y <= 21 else red[1])
            put(img, 18, y, red[1])
    # Rounded bottom contour of curved front spine
    put(img, 13, 28, red[0])
    put(img, 18, 28, red[0])
    put(img, 14, 28, red[3])
    put(img, 15, 28, red[2])
    put(img, 16, 28, red[2])
    put(img, 17, 28, red[1])
    hline(img, 14, 17, 29, red[0])

    # Gold raised binding ribs & stamped emblem on front spine
    for by in (19, 23, 27):
        put(img, 13, by, yellow[3])
        put(img, 14, by, yellow[5])
        put(img, 15, by, yellow[4])
        put(img, 16, by, yellow[3])
        put(img, 17, by, yellow[2])
        put(img, 18, by, yellow[1])
    put(img, 14, 21, yellow[3])
    put(img, 15, 21, yellow[2])

    # Cast shadow under walnut seat onto tops of the 3 books
    hline(img, 5, 10, 15, red[1])
    hline(img, 21, 26, 15, red[0])
    hline(img, 13, 18, 17, red[1])

    # 6. Round Walnut Stool Seat (3/4 top plane + chunky molded rim)
    top_oval = ellipse_set(15.5, 8.2, 12.2, 5.2, w, h)
    bot_oval = ellipse_set(15.5, 11.2, 12.2, 5.2, w, h)
    mid_band = {(x, y) for y in range(8, 12) for x in range(w) if abs(x - 15.5) <= 12.2}
    seat_mask = top_oval | bot_oval | mid_band

    for (x, y) in seat_mask:
        if is_boundary((x, y), seat_mask):
            put(img, x, y, wood[0])
        elif (x, y) not in top_oval:
            # Front thickness of walnut slab shaded left-to-right
            if x < 7:
                col = wood[4]
            elif x < 13:
                col = wood[5]
            elif x < 18:
                col = wood[3]
            elif x < 23:
                col = wood[2]
            else:
                col = wood[1]
            # Turned groove line just beneath top bevel
            if (x, y - 1) in top_oval:
                col = wood[2] if x < 14 else wood[1]
            put(img, x, y, col)
        else:
            # Top plane of walnut seat with elliptical grain & top-left highlight
            dx = (x - 15.5) / 12.2
            dy = (y - 8.2) / 5.2
            r = math.sqrt(dx * dx + dy * dy)
            light = -0.55 * dx - 0.75 * dy
            if light > 0.42:
                col = wood[6]
            elif light > 0.08:
                col = wood[5]
            elif light > -0.32:
                col = wood[4]
            else:
                col = wood[3]

            # Subtle concentric walnut woodgrain rings
            if 0.44 <= r <= 0.50 or 0.74 <= r <= 0.79:
                col = wood[4] if col in (wood[5], wood[6]) else wood[3]

            # Front-left bevel specular along lower lip of top plane
            if (x, y + 1) not in top_oval and y >= 8:
                col = wood[5] if x < 16 else wood[3]
            put(img, x, y, col)

    return img


def draw_clamshell_atlas() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    teal = PAL["teal"]
    glass = PAL["glass"]
    red = PAL["red"]

    # 1. Scalloped clamshell blue cover mask (4 distinct rounded lobes per side + top/bottom scallops)
    cover_mask: set[tuple[int, int]] = set()
    row_spans: dict[int, list[tuple[int, int]]] = {
        5: [(6, 8), (10, 12), (19, 21), (23, 25)],
        6: [(4, 14), (17, 27)],
        7: [(3, 28)],
        8: [(2, 29)],
        9: [(1, 30)],
        10: [(1, 30)],
        11: [(3, 28)],
        12: [(2, 29)],
        13: [(1, 30)],
        14: [(1, 30)],
        15: [(3, 28)],
        16: [(2, 29)],
        17: [(1, 30)],
        18: [(1, 30)],
        19: [(3, 28)],
        20: [(2, 29)],
        21: [(1, 30)],
        22: [(1, 30)],
        23: [(2, 29)],
        24: [(3, 28)],
        25: [(4, 27)],
        26: [(5, 8), (10, 13), (14, 17), (18, 21), (23, 26)],
        27: [(6, 7), (11, 12), (15, 16), (19, 20), (24, 25)],
    }
    for y, spans in row_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                cover_mask.add((x, y))

    # 2. Opaque contact shadow beneath floor atlas
    shadow_mask = {(x, y + 2) for (x, y) in cover_mask if y >= 18 and y + 2 < h}
    for (x, y) in shadow_mask:
        if is_boundary((x, y), shadow_mask):
            put(img, x, y, asphalt[1])
        else:
            put(img, x, y, asphalt[0])

    # 3. Render scalloped blue covers with clamshell flute highlights
    notch_rows = {11, 15, 19}
    lobe_top_rows = {8, 9, 12, 13, 16, 17, 20, 21}
    for (x, y) in cover_mask:
        if is_boundary((x, y), cover_mask):
            put(img, x, y, blue[0])
        else:
            if x <= 15:
                if y in notch_rows:
                    col = blue[2]
                elif y <= 7 or (y in lobe_top_rows and x <= 5):
                    col = blue[5] if (x <= 3 and y in (9, 13, 17)) or y == 6 else blue[4]
                elif y >= 25:
                    col = blue[3] if x in (14, 15) else blue[2]
                else:
                    col = blue[3]
            else:
                if y in notch_rows:
                    col = blue[1]
                elif y <= 7:
                    col = blue[3]
                elif y in lobe_top_rows and x >= 26:
                    col = blue[3]
                elif y >= 25:
                    col = blue[3] if x == 16 else blue[1]
                else:
                    col = blue[2]
            put(img, x, y, col)

    # 4. Double-arched cream pages open in 3/4 view + 3px front stacked page block
    def page_top_y(px: int) -> int:
        if px in (5, 15, 16, 26):
            return 9
        if px in (6, 7, 13, 14, 17, 18, 24, 25):
            return 8
        return 7

    page_h = 12
    for x in range(5, 27):
        ty = page_top_y(x)
        by = ty + page_h

        # Front 3px thickness of stacked pages
        if x <= 15:
            put(img, x, by + 1, cream[2] if x == 15 else cream[3])
            put(img, x, by + 2, cream[1] if x == 15 else (cream[4] if x % 2 == 0 else cream[2]))
        else:
            put(img, x, by + 1, cream[1] if x == 16 else cream[2])
            put(img, x, by + 2, cream[1] if x == 16 else (cream[3] if x % 2 == 0 else cream[1]))
        put(img, x, by + 3, cream[0])

        # Curved top parchment surface
        for y in range(ty, by + 1):
            if y == ty:
                col = cream[1] if x <= 15 else cream[0]
            elif x == 5:
                col = cream[1]
            elif x == 26:
                col = cream[0]
            elif y == by:
                col = cream[2] if x in (15, 16) else (cream[4] if x < 15 else cream[3])
            else:
                if x <= 12:
                    col = cream[6] if y - ty <= 6 else cream[5]
                elif x == 13:
                    col = cream[5]
                elif x == 14:
                    col = cream[4]
                elif x == 15:
                    col = cream[2]
                elif x == 16:
                    col = cream[1]
                elif x == 17:
                    col = cream[4]
                elif x <= 22:
                    col = cream[6] if y - ty <= 5 else cream[5]
                elif x <= 24:
                    col = cream[4]
                else:
                    col = cream[3]
            put(img, x, y, col)

    # 5. Broad turquoise island spanning the center fold (x=8..24, following page arch)
    island_rel_rows: dict[int, list[tuple[int, int]]] = {
        2: [(11, 13), (18, 20)],
        3: [(9, 15), (16, 21), (23, 24)],
        4: [(8, 22), (23, 24)],
        5: [(8, 23)],
        6: [(8, 23)],
        7: [(9, 22)],
        8: [(10, 14), (15, 21), (7, 7)],
        9: [(11, 13), (16, 19)],
    }
    island_mask: set[tuple[int, int]] = set()
    for y_rel, spans in island_rel_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                island_mask.add((x, page_top_y(x) + y_rel))

    # Sea-chart shallow water contour ripples around the island
    for (ix, iy) in island_mask:
        for nx, ny in ((ix - 1, iy), (ix + 1, iy), (ix, iy - 1), (ix, iy + 1)):
            if (nx, ny) not in island_mask and 6 <= nx <= 25:
                ty = page_top_y(nx)
                if ty + 1 <= ny <= ty + page_h - 1:
                    if nx not in (15, 16) and (nx + ny) % 2 == 0:
                        put(img, nx, ny, glass[5] if nx == 14 or nx >= 22 else glass[6])

    # Render turquoise island shaded across the central book crease
    for (x, y) in island_mask:
        y_rel = y - page_top_y(x)
        coast = is_boundary((x, y), island_mask)
        if x == 16:
            col = teal[1] if coast else teal[2]
        elif x == 15:
            col = teal[1] if coast else teal[2]
        elif x == 14:
            col = teal[2] if coast else teal[3]
        elif coast:
            if (x, y + 1) not in island_mask or (x + 1, y) not in island_mask:
                col = teal[1] if x >= 19 else teal[2]
            else:
                col = teal[2]
        else:
            if y_rel in (4, 5) and (10 <= x <= 13 or 18 <= x <= 20):
                col = teal[5]
            elif y_rel <= 6:
                col = teal[4]
            else:
                col = teal[3]
        put(img, x, y, col)

    # Subtle sea-atlas compass rose & chart ticks on parchment corners
    put(img, 7, 10, red[3])
    put(img, 7, 11, cream[2])
    put(img, 6, 11, cream[3])
    put(img, 8, 11, cream[3])
    put(img, 22, 18, cream[2])
    put(img, 24, 18, cream[2])
    put(img, 23, 18, cream[3])

    return img


def draw_oak_leaf_podium() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]

    # 1. Soft opaque contact shadow beneath wooden foot
    for (x, y) in ellipse_set(15.5, 44.0, 11.4, 2.5, w, h):
        put(img, x, y, asphalt[1])
    for (x, y) in ellipse_set(15.5, 43.9, 9.2, 1.7, w, h):
        put(img, x, y, asphalt[0])

    # 2. Wooden lectern foot (3/4 top plane with root socket + turned front plinth)
    foot_top = ellipse_set(15.5, 38.4, 10.0, 3.2, w, h)
    foot_bot = ellipse_set(15.5, 41.6, 10.8, 3.3, w, h)
    foot_mid = {(x, y) for y in range(38, 42) for x in range(w) if abs(x - 15.5) <= 10.4}
    foot_mask = foot_top | foot_bot | foot_mid

    for (x, y) in foot_mask:
        if is_boundary((x, y), foot_mask):
            put(img, x, y, wood[0])
        elif (x, y) not in foot_top:
            if x <= 8:
                col = wood[4]
            elif x <= 13:
                col = wood[5]
            elif x <= 18:
                col = wood[3]
            elif x <= 22:
                col = wood[2]
            else:
                col = wood[1]
            if (x, y - 1) in foot_top:
                col = wood[2] if x < 15 else wood[1]
            put(img, x, y, col)
        else:
            dx = (x - 15.5) / 10.0
            dy = (y - 38.4) / 3.2
            r_sock = math.sqrt(((x - 15.5) / 4.8) ** 2 + ((y - 38.2) / 1.7) ** 2)
            if r_sock <= 1.0:
                col = wood[1] if x >= 15 else wood[2]
            else:
                light = -0.55 * dx - 0.75 * dy
                if light > 0.38:
                    col = wood[6]
                elif light > 0.05:
                    col = wood[5]
                elif light > -0.35:
                    col = wood[4]
                else:
                    col = wood[3]
                if (x, y + 1) not in foot_top and y >= 38:
                    col = wood[5] if x < 15 else wood[3]
            put(img, x, y, col)

    # 3. Stout stalk column & organic root flares gripping the wooden foot
    for y in range(24, 40):
        if y <= 26 or 35 <= y <= 37:
            x1, x2 = 11, 20
        else:
            x1, x2 = 12, 19

        for x in range(x1, x2 + 1):
            if x in (x1, x2) and y <= 37:
                col = moss[0]
            elif x in (x1, x2) and y >= 38:
                col = wood[1]
            else:
                t = (x - x1) / max(1, (x2 - x1))
                if t < 0.25:
                    idx = 3
                elif t < 0.45:
                    idx = 5
                elif t < 0.62:
                    idx = 4
                elif t < 0.80:
                    idx = 2
                else:
                    idx = 1
                # Shadow directly beneath overhanging leaf & book lip
                if y <= 26:
                    idx = max(0, idx - 2)
                elif y == 27:
                    idx = max(1, idx - 1)
                col = moss[idx]
            put(img, x, y, col)

    # Root flares seating into the wooden socket
    put(img, 10, 38, moss[0])
    put(img, 11, 38, moss[3])
    put(img, 11, 39, moss[4])
    put(img, 10, 39, wood[1])
    put(img, 14, 40, moss[4])
    put(img, 15, 40, moss[3])
    put(img, 16, 40, moss[2])
    put(img, 17, 40, wood[1])
    put(img, 20, 38, moss[1])
    put(img, 21, 38, moss[0])
    put(img, 20, 39, moss[1])
    put(img, 21, 39, wood[1])

    # 4. Single broad oak leaf forming the sloping green top of the lectern
    leaf_rows: dict[int, list[tuple[int, int]]] = {
        2: [(14, 17)],
        3: [(12, 19)],
        4: [(12, 19)],
        5: [(13, 18)],
        6: [(7, 10), (13, 18), (21, 24)],
        7: [(6, 25)],
        8: [(6, 25)],
        9: [(7, 24)],
        10: [(10, 21)],
        11: [(4, 8), (10, 21), (23, 27)],
        12: [(3, 28)],
        13: [(3, 28)],
        14: [(4, 27)],
        15: [(6, 25)],
        16: [(10, 21)],
        17: [(6, 8), (10, 21), (23, 25)],
        18: [(5, 26)],
        19: [(6, 25)],
        20: [(7, 24)],
        21: [(8, 23)],
    }
    leaf_top: set[tuple[int, int]] = set()
    for y, spans in leaf_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                leaf_top.add((x, y))

    # Add 2px carved 3D thickness under the oak lobes
    leaf_bevel = {(x, y + 1) for (x, y) in leaf_top if (x, y + 1) not in leaf_top}
    leaf_under = {(x, y + 2) for (x, y) in leaf_top if (x, y + 2) not in leaf_top and (x, y + 2) not in leaf_bevel}
    leaf_full = leaf_top | leaf_bevel | leaf_under

    for (x, y) in leaf_full:
        if (x, y) in leaf_under or (is_boundary((x, y), leaf_full) and (x, y) not in leaf_bevel):
            if (x, y) in leaf_top and not is_boundary((x, y), leaf_top):
                pass
            else:
                put(img, x, y, foliage[0])
                continue

        if (x, y) in leaf_bevel:
            if is_boundary((x, y), leaf_full):
                put(img, x, y, foliage[0])
            else:
                put(img, x, y, foliage[2] if x < 15 else foliage[1])
            continue

        if is_boundary((x, y), leaf_top) and (x, y + 1) in leaf_top:
            put(img, x, y, foliage[0])
            continue

        # Sloping green oak leaf blade shading (top-left light)
        if x <= 14:
            if y <= 14:
                col = foliage[5]
            else:
                col = foliage[4]
        elif x <= 19:
            col = foliage[4] if y <= 13 else foliage[3]
        elif x <= 24:
            col = foliage[3]
        else:
            col = foliage[2]

        # Specular highlights on upper-left rounded crests of oak lobes
        if (
            (13 <= x <= 15 and y == 3)
            or (7 <= x <= 9 and y == 7)
            or (4 <= x <= 7 and y == 12)
            or (6 <= x <= 8 and y == 18)
        ):
            col = foliage[6]

        put(img, x, y, col)

    # Central midrib and branching lateral oak veins
    for y in range(4, 21):
        put(img, 15, y, moss[5] if y <= 11 else moss[4])
        put(img, 16, y, foliage[3] if y <= 13 else foliage[2])

    veins_left = [
        [(14, 8), (12, 7), (10, 7), (8, 7)],
        [(14, 14), (12, 13), (10, 13), (8, 12), (6, 12)],
        [(14, 19), (12, 18), (10, 18), (8, 18)],
    ]
    veins_right = [
        [(17, 8), (19, 7), (21, 7), (23, 7)],
        [(17, 14), (19, 13), (21, 13), (23, 12), (25, 12)],
        [(17, 19), (19, 18), (21, 18), (23, 18)],
    ]
    for v in veins_left:
        for vx, vy in v:
            if (vx, vy) in leaf_top:
                put(img, vx, vy, moss[4])
    for v in veins_right:
        for vx, vy in v:
            if (vx, vy) in leaf_top:
                put(img, vx, vy, foliage[5] if vy <= 13 else foliage[4])

    # 5. Raised book lip across the front lower edge of the sloping leaf top
    for x in range(7, 25):
        ly = 22 if 11 <= x <= 20 else 21
        if x in (7, 24):
            for dy in range(0, 4):
                put(img, x, ly + dy, moss[0])
        else:
            # Shadow furrow directly behind raised lip on the leaf surface
            put(img, x, ly - 1, foliage[1] if x < 16 else foliage[0])
            # Bright lit top ridge of raised book lip
            if x <= 14:
                top_c = moss[5]
            elif x <= 19:
                top_c = moss[4]
            else:
                top_c = moss[3]
            put(img, x, ly, top_c)
            # 2px vertical front face of raised book lip
            if x <= 12:
                put(img, x, ly + 1, moss[3])
                put(img, x, ly + 2, moss[2])
            elif x <= 18:
                put(img, x, ly + 1, moss[2])
                put(img, x, ly + 2, moss[1])
            else:
                put(img, x, ly + 1, moss[1])
                put(img, x, ly + 2, moss[1])
            # Bottom outline of lip
            put(img, x, ly + 3, moss[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-bookbinding-stool", (32, 32), draw_bookbinding_stool()),
        ("fa-library-clamshell-atlas", (32, 32), draw_clamshell_atlas()),
        ("fa-library-oak-leaf-podium", (32, 48), draw_oak_leaf_podium()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()