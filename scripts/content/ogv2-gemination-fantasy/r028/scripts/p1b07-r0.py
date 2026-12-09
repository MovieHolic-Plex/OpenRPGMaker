import math
import os
import random
import sys
from PIL import Image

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
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        pset(img, x, y, color)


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def build_elven_birch_sled() -> Image.Image:
    """48x16 px: Narrow green leaf-shaped sled on twin silver runners, forked rear tip, birch handgrip across raised nose."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    fol = PAL["foliage"]
    stl = PAL["steel"]
    wht = PAL["white"]
    ced = PAL["cedar"]
    kur = PAL["kuro"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under runners
    hline(img, 8, 43, 15, asp[1])
    hline(img, 11, 40, 15, asp[0])
    pset(img, 7, 14, asp[1])
    pset(img, 44, 14, asp[1])

    # 2. Far (twin) silver runner: visible curling at front prow & emerging behind forked rear tip
    far_front = [
        (6, 1, stl[0]), (7, 1, stl[0]),
        (5, 2, stl[0]), (6, 2, stl[6]), (7, 2, stl[4]), (8, 2, stl[0]),
        (4, 3, stl[0]), (5, 3, stl[5]), (6, 3, stl[3]),
        (4, 4, stl[0]), (5, 4, stl[4]),
        (5, 5, stl[0]), (6, 5, stl[3]),
    ]
    for x, y, c in far_front:
        pset(img, x, y, c)

    # Far runner extending past the rear fork V-notch with upturned tip
    hline(img, 39, 44, 5, stl[0])
    hline(img, 39, 44, 6, stl[5])
    hline(img, 39, 44, 7, stl[0])
    pset(img, 45, 4, stl[0])
    pset(img, 45, 5, stl[6])
    pset(img, 45, 6, stl[0])
    pset(img, 46, 4, stl[0])
    pset(img, 46, 5, stl[0])

    # 3. Green leaf-shaped sled hull (3/4 top-down deck + front carved hull thickness)
    deck_bounds: dict[int, tuple[int, int]] = {
        5: (3, 5),
        6: (2, 6),
        7: (2, 7),
        8: (3, 8),
        9: (3, 8),
        10: (3, 8),
        11: (3, 8),
        12: (3, 8),
        13: (2, 8),
        14: (2, 8),
        15: (2, 8),
        16: (2, 8),
        17: (2, 8),
        18: (2, 8),
        19: (2, 8),
        20: (2, 8),
        21: (2, 8),
        22: (2, 8),
        23: (2, 8),
        24: (2, 8),
        25: (2, 8),
        26: (2, 8),
        27: (2, 8),
        28: (2, 8),
        29: (2, 8),
        30: (2, 8),
        31: (2, 8),
        32: (2, 8),
        33: (2, 8),
        34: (2, 8),
        35: (3, 8),
        36: (3, 8),
        37: (3, 8),
    }

    # Draw main leaf body (x=5..37)
    pset(img, 4, 4, fol[0])
    pset(img, 4, 5, fol[0])
    for x, (ty, by) in deck_bounds.items():
        # Top outline
        pset(img, x, ty, fol[0])
        # Raised far rim (top-left lit)
        pset(img, x, ty + 1, fol[6] if x <= 23 else fol[5])
        # Interior concave trough
        for y in range(ty + 2, by):
            if y == ty + 2:
                pset(img, x, y, fol[2] if x >= 12 else fol[3])
            elif y == 5:
                # Central leaf midrib
                pset(img, x, y, fol[6] if 9 <= x <= 16 else fol[5])
            else:
                pset(img, x, y, fol[4] if x <= 22 else fol[3])
        # Near raised gunwale rim separating top deck from front side wall
        if by > ty + 1:
            pset(img, x, by, fol[5] if x <= 24 else fol[4])
        # Carved 2px front hull face + dark foliage[0] bottom outline
        side_col = fol[3] if x <= 14 else (fol[2] if x <= 29 else fol[1])
        pset(img, x, by + 1, side_col)
        pset(img, x, by + 2, fol[0])

    # Subtle leaf serration notches on far/near leaf contours for unmistakable leaf silhouette
    pset(img, 18, 2, fol[0])
    pset(img, 19, 1, fol[0])
    pset(img, 20, 1, fol[0])
    pset(img, 19, 2, fol[6])
    pset(img, 20, 2, fol[6])
    pset(img, 27, 1, fol[0])
    pset(img, 28, 1, fol[0])
    pset(img, 27, 2, fol[5])
    pset(img, 28, 2, fol[5])

    # Diagonal lateral leaf veins on the sled deck
    for vx in (13, 19, 25, 31):
        pset(img, vx + 1, 4, fol[4])
        pset(img, vx + 2, 4, fol[4])
        pset(img, vx + 1, 6, fol[5])
        pset(img, vx + 2, 7, fol[5])

    # Forked rear tip (x=38..44): upper prong (y=2..4) and lower prong (y=7..10) with V-notch between
    upper_prong = {
        38: (2, 5),
        39: (2, 5),
        40: (2, 4),
        41: (2, 4),
        42: (3, 4),
        43: (3, 4),
        44: (3, 3),
    }
    for x, (ty, by) in upper_prong.items():
        if ty == by:
            pset(img, x, ty, fol[0])
            pset(img, x - 1, ty, fol[5])
        else:
            pset(img, x, ty, fol[0])
            pset(img, x, by, fol[0])
            for y in range(ty + 1, by):
                pset(img, x, y, fol[5] if y == ty + 1 else fol[3])

    lower_prong = {
        38: (7, 10),
        39: (7, 10),
        40: (8, 10),
        41: (8, 10),
        42: (8, 9),
        43: (9, 9),
    }
    for x, (ty, by) in lower_prong.items():
        if ty == by:
            pset(img, x, ty, fol[0])
        else:
            pset(img, x, ty, fol[0] if x >= 39 else fol[4])
            pset(img, x, by, fol[0])
            for y in range(ty + 1, by):
                pset(img, x, y, fol[4] if y == ty + 1 else fol[1])
    pset(img, 38, 6, fol[0])  # Inner notch vertex outline

    # 4. Near silver runner + 3 vertical struts
    # Horizontal runner blade (y=13..14)
    for x in range(9, 43):
        top_c = stl[6] if 11 <= x <= 21 else (stl[5] if x <= 32 else stl[4])
        pset(img, x, 13, top_c)
        pset(img, x, 14, stl[0])

    # Rear upturned runner tail (x=43..45)
    pset(img, 43, 12, stl[4])
    pset(img, 43, 13, stl[0])
    pset(img, 44, 11, stl[5])
    pset(img, 44, 12, stl[0])
    pset(img, 45, 11, stl[0])

    # Front upturned runner curl cradling the raised nose (x=2..8)
    near_front = [
        (8, 12, stl[5]), (8, 13, stl[0]),
        (7, 12, stl[6]), (7, 13, stl[0]),
        (6, 11, stl[6]), (6, 12, stl[0]),
        (5, 10, stl[6]), (5, 11, stl[0]), (4, 11, stl[0]),
        (4, 9, stl[6]), (4, 10, stl[3]), (3, 10, stl[0]), (3, 9, stl[0]),
        (3, 8, stl[6]), (4, 8, stl[3]), (2, 8, stl[0]),
        (3, 7, stl[6]), (4, 7, stl[2]), (2, 7, stl[0]),
        (3, 6, stl[6]), (2, 6, stl[0]),
        (3, 5, stl[5]), (2, 5, stl[0]),
        (3, 4, stl[0]), (4, 4, stl[5]), (4, 3, stl[0]),
    ]
    for x, y, c in near_front:
        pset(img, x, y, c)

    # Three silver struts connecting hull bottom (y=10) to near runner (y=13)
    for sx in (13, 23, 33):
        for sy in (11, 12):
            pset(img, sx, sy, stl[0])
            pset(img, sx + 1, sy, stl[5])
            pset(img, sx + 2, sy, stl[0])

    # 5. Single birch handgrip across the raised nose (spanning far rim to near rim)
    # Far cedar mount bracket
    pset(img, 9, 1, ced[0])
    pset(img, 10, 1, ced[0])
    pset(img, 9, 2, ced[5])
    pset(img, 10, 2, ced[3])
    pset(img, 11, 2, ced[0])

    # White birch dowel bar with dark lenticel flecks
    handgrip_pixels = [
        (8, 3, wht[0]), (9, 3, wht[6]), (10, 3, wht[4]), (11, 3, wht[0]),
        (8, 4, wht[0]), (9, 4, kur[1]), (10, 4, wht[5]), (11, 4, wht[0]),
        (7, 5, wht[0]), (8, 5, wht[6]), (9, 5, wht[4]), (10, 5, wht[0]),
        (7, 6, wht[0]), (8, 6, wht[5]), (9, 6, kur[1]), (10, 6, wht[0]),
        (6, 7, wht[0]), (7, 7, wht[6]), (8, 7, wht[3]), (9, 7, wht[0]),
    ]
    for x, y, c in handgrip_pixels:
        pset(img, x, y, c)

    # Near cedar mount bracket
    pset(img, 6, 8, ced[0])
    pset(img, 7, 8, ced[5])
    pset(img, 8, 8, ced[2])
    pset(img, 9, 8, ced[0])
    pset(img, 7, 9, ced[0])
    pset(img, 8, 9, ced[0])

    return img


def draw_tulip_shade(img: Image.Image, x0: int, width: int, y0: int) -> None:
    """Draw an open 3/4 top-down glowing amber tulip shade with bronze calyx."""
    org = PAL["orange"]
    yel = PAL["yellow"]
    wht = PAL["white"]
    cha = PAL["cha"]

    if width == 9:
        rows = [
            # dy=0: 3 flared back tulip petal tips
            "  O O O  ",
            # dy=1: open top back rim + inner glow
            " O54Y43O ",
            # dy=2: wide open mouth showing glowing amber bulb
            "O5YYWYY3O",
            # dy=3: scalloped front petal peaks framing the glowing opening
            "O5Y554y3O",
            # dy=4: upper tulip glass petals
            "O5454332O",
            # dy=5: plump tulip belly with warm core transmission
            "O4554221O",
            # dy=6: curving inward
            " O44321O ",
            # dy=7: lower tulip cup
            " O33211O ",
            # dy=8: glass base tapering into calyx
            "  O221O  ",
            # dy=9: bronze sepal calyx upper
            "  C653C  ",
            # dy=10: bronze sepal calyx lower
            "   C5C   ",
        ]
    else:  # width == 10 (highest central cup)
        rows = [
            # dy=0: flared tulip petal tips
            "  O OO O  ",
            # dy=1: open top back rim
            " O54YY43O ",
            # dy=2: wide open mouth with bright glowing core
            "O5YYWWYY3O",
            # dy=3: deep 3/4 open cup interior + side rims
            "O5yYYYYy3O",
            # dy=4: scalloped front tulip petals overlapping open mouth
            "O5Y5544y3O",
            # dy=5: upper tulip glass body
            "O54554332O",
            # dy=6: plump tulip belly
            "O45544221O",
            # dy=7: curving inward
            " O443321O ",
            # dy=8: lower tulip cup
            " O332211O ",
            # dy=9: glass base
            "  O3221O  ",
            # dy=10: bronze calyx upper
            "  C6543C  ",
            # dy=11: bronze calyx lower
            "   C64C   ",
        ]

    cmap = {
        "O": org[0],
        "1": org[1],
        "2": org[2],
        "3": org[3],
        "4": org[4],
        "5": org[5],
        "y": yel[3],
        "Y": yel[5],
        "W": wht[6],
        "C": cha[0],
        "6": cha[6],
    }
    # Add bronze shades specific to calyx rows
    for dy, row in enumerate(rows):
        is_calyx = dy >= len(rows) - 2
        for dx, ch in enumerate(row):
            if ch == " ":
                continue
            if is_calyx:
                calyx_map = {
                    "C": cha[0],
                    "6": cha[6],
                    "5": cha[5],
                    "4": cha[4],
                    "3": cha[2],
                }
                pset(img, x0 + dx, y0 + dy, calyx_map[ch])
            else:
                pset(img, x0 + dx, y0 + dy, cmap[ch])


def build_elven_tulip_lamp() -> Image.Image:
    """32x48 px: Three open amber tulip shades on branching bronze floor lamp, middle cup highest, broad leaf foot."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = PAL["cha"]
    asp = PAL["asphalt"]

    # 1. Broad leaf-shaped bronze foot (x=4..28, y=35..45) in 3/4 top-down view
    # Top plane contour: cleft basal lobes on left (x=4..6), serrated broad belly (x=7..21), pointed tip on right (x=28)
    leaf_spans: dict[int, list[tuple[int, int]]] = {
        4: [(37, 38), (40, 41)],
        5: [(36, 38), (40, 42)],
        6: [(36, 42)],
        7: [(35, 42)],
        8: [(35, 43)],
        9: [(35, 43)],
        10: [(35, 43)],
        11: [(36, 43)],  # top leaf serration notch
        12: [(35, 43)],
        13: [(35, 44)],
        14: [(35, 44)],
        15: [(35, 44)],
        16: [(35, 44)],
        17: [(36, 44)],  # second top leaf serration notch
        18: [(36, 43)],
        19: [(36, 43)],
        20: [(36, 43)],
        21: [(37, 43)],
        22: [(37, 42)],
        23: [(37, 42)],
        24: [(38, 41)],
        25: [(38, 41)],
        26: [(39, 41)],
        27: [(39, 40)],
        28: [(40, 40)],  # pointed leaf apex
    }

    # Soft opaque contact shadow beneath the leaf foot
    for x, segs in leaf_spans.items():
        by = segs[-1][1]
        pset(img, x, by + 2, asp[0])
        pset(img, x, by + 3 if by + 3 < 47 else by + 2, asp[1])
    pset(img, 3, 42, asp[1])
    pset(img, 29, 42, asp[1])

    # Draw 2px front bronze thickness of leaf foot (below top plane)
    for x, segs in leaf_spans.items():
        by = segs[-1][1]
        edge_shade = cha[3] if x <= 13 else (cha[2] if x <= 21 else cha[1])
        pset(img, x, by + 1, edge_shade)
        pset(img, x, by + 2, cha[0])
    pset(img, 3, 38, cha[0])
    pset(img, 3, 41, cha[0])
    pset(img, 29, 40, cha[0])
    pset(img, 29, 41, cha[0])

    # Draw top plane of bronze leaf foot
    for x, segs in leaf_spans.items():
        for ty, by in segs:
            for y in range(ty, by + 1):
                if y == ty or (x == 4 and y in (37, 38, 40, 41)):
                    pset(img, x, y, cha[0])
                elif y == by:
                    # Lit front-top bevel edge separating top plane from front thickness
                    pset(img, x, y, cha[5] if x <= 16 else cha[4])
                else:
                    if x <= 14 and y <= 38:
                        pset(img, x, y, cha[6] if (7 <= x <= 12 and y == 36) else cha[5])
                    elif x <= 19:
                        pset(img, x, y, cha[4])
                    else:
                        pset(img, x, y, cha[3])

    # Cleft notch outline on left base
    pset(img, 5, 39, cha[0])
    pset(img, 6, 39, cha[2])

    # Raised bronze leaf midrib and branching lateral leaf veins on top plane
    for x in range(7, 27):
        my = 39 if x <= 19 else 40
        pset(img, x, my, cha[7] if x <= 13 else cha[6])
        if x <= 24:
            pset(img, x, my + 1, cha[2])

    veins = [
        (9, 38, cha[6]), (10, 37, cha[6]),
        (18, 38, cha[6]), (19, 37, cha[5]),
        (22, 39, cha[5]), (23, 38, cha[5]),
        (9, 41, cha[5]), (10, 42, cha[5]),
        (14, 41, cha[5]), (15, 42, cha[5]),
        (19, 41, cha[4]), (20, 42, cha[4]),
    ]
    for vx, vy, vc in veins:
        pset(img, vx, vy, vc)

    # Molded bronze stem collar on the leaf foot (x=13..18, y=38..40)
    hline(img, 13, 18, 38, cha[0])
    hline(img, 13, 18, 40, cha[0])
    pset(img, 12, 39, cha[0])
    pset(img, 19, 39, cha[0])
    pset(img, 13, 39, cha[7])
    pset(img, 14, 39, cha[6])
    pset(img, 15, 39, cha[5])
    pset(img, 16, 39, cha[4])
    pset(img, 17, 39, cha[3])
    pset(img, 18, 39, cha[2])

    # 2. Branching bronze stem & S-curved arms
    left_arm = [
        (13, 24), (12, 25), (11, 25), (10, 26), (9, 26),
        (8, 25), (7, 24), (6, 23), (5, 21), (5, 20), (5, 19),
    ]
    right_arm = [(31 - x, y) for x, y in left_arm]

    # Pass A: cha[0] dark bronze outlines for arms and central column
    for arm in (left_arm, right_arm):
        for ax, ay in arm:
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    pset(img, ax + ox, ay + oy, cha[0])

    # Small decorative elven under-scroll tendrils beneath the side branches
    for sx, sy, sc in [
        (10, 27, cha[5]), (11, 28, cha[4]), (10, 28, cha[0]), (11, 29, cha[0]), (12, 28, cha[0]),
        (21, 27, cha[4]), (20, 28, cha[3]), (21, 28, cha[0]), (20, 29, cha[0]), (19, 28, cha[0]),
    ]:
        pset(img, sx, sy, sc)

    # Central vertical stem (y=12..38, x=14..17)
    for y in range(12, 39):
        pset(img, 14, y, cha[0])
        pset(img, 15, y, cha[6] if y % 5 != 0 else cha[7])
        pset(img, 16, y, cha[4] if y < 25 else cha[3])
        pset(img, 17, y, cha[0])

    # Pass B: metallic bronze interior highlights along left and right curved arms
    for ax, ay in left_arm:
        pset(img, ax, ay, cha[6])
        pset(img, ax + 1 if ay >= 23 else ax, ay + 1 if ay >= 24 else ay, cha[4])
    for ax, ay in right_arm:
        pset(img, ax, ay, cha[5])
        pset(img, ax - 1 if ay >= 23 else ax, ay + 1 if ay >= 24 else ay, cha[3])

    # Sculpted bronze rings/nodes on central stem (branching clasp at y=23..25, lower ring at y=32..33)
    for ny in (24, 25):
        pset(img, 12, ny, cha[0])
        pset(img, 13, ny, cha[7] if ny == 24 else cha[6])
        pset(img, 14, ny, cha[6])
        pset(img, 15, ny, cha[5])
        pset(img, 16, ny, cha[4])
        pset(img, 17, ny, cha[3])
        pset(img, 18, ny, cha[2])
        pset(img, 19, ny, cha[0])
    hline(img, 13, 18, 23, cha[0])

    for ry in (32, 33):
        pset(img, 13, ry, cha[0])
        pset(img, 14, ry, cha[7] if ry == 32 else cha[5])
        pset(img, 15, ry, cha[6])
        pset(img, 16, ry, cha[4])
        pset(img, 17, ry, cha[2])
        pset(img, 18, ry, cha[0])

    # 3. Three open amber tulip shades (middle cup highest!)
    draw_tulip_shade(img, x0=1, width=9, y0=8)     # Left cup
    draw_tulip_shade(img, x0=22, width=9, y0=8)    # Right cup
    draw_tulip_shade(img, x0=11, width=10, y0=1)   # Highest middle cup

    return img


def build_elven_birch_hatbox() -> Image.Image:
    """32x32 px: Short oval birchbark hatbox with lid tipped behind it, broad green hat brim above black-flecked white front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wht = PAL["white"]
    kur = PAL["kuro"]
    fol = PAL["foliage"]
    ced = PAL["cedar"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the oval hatbox base
    for y in range(24, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.6
            dy = (y - 25.8) / 4.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                pset(img, x, y, asp[0] if d < 0.78 else asp[1])

    # 2. Tipped oval birchbark lid resting angled behind the box (x=6..27, y=1..13)
    angle = math.radians(-11.0)
    ca, sa = math.cos(angle), math.sin(angle)

    def tilted_ellipse_dist(px: float, py: float, cx: float, cy: float, rx: float, ry: float) -> float:
        ux = px - cx
        uy = py - cy
        tx = ux * ca + uy * sa
        ty = -ux * sa + uy * ca
        return (tx / rx) ** 2 + (ty / ry) ** 2

    lid_mask: set[tuple[int, int]] = set()
    face_mask: set[tuple[int, int]] = set()
    for y in range(1, 15):
        for x in range(5, 28):
            d_skirt = tilted_ellipse_dist(x, y, 16.5, 6.4, 10.2, 5.2)
            d_face = tilted_ellipse_dist(x, y, 16.2, 8.0, 10.2, 5.2)
            if d_skirt <= 1.0 or d_face <= 1.0:
                lid_mask.add((x, y))
            if d_face <= 1.0:
                face_mask.add((x, y))

    for x, y in lid_mask:
        is_border = any((x + nx, y + ny) not in lid_mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            pset(img, x, y, wht[0])
        elif (x, y) not in face_mask:
            # Cylindrical 3D skirt of the tipped lid along upper arch
            if x <= 14:
                pset(img, x, y, wht[6])
            elif x <= 20:
                pset(img, x, y, wht[4])
            else:
                pset(img, x, y, wht[2])
        else:
            # Check seam between lid face and lid skirt
            is_seam = any((x + nx, y + ny) not in face_mask and (x + nx, y + ny) in lid_mask for nx, ny in ((0, -1), (1, 0), (-1, 0)))
            if is_seam:
                pset(img, x, y, wht[2] if x >= 16 else wht[3])
            else:
                shade_v = (x - 7) * 0.6 + (y - 3) * 0.8
                if shade_v < 5.5:
                    pset(img, x, y, wht[6])
                elif shade_v < 10.5:
                    pset(img, x, y, wht[5])
                elif shade_v < 14.5:
                    pset(img, x, y, wht[4])
                else:
                    pset(img, x, y, wht[3])

    # Black birchbark flecks + small bentwood loop handle on the tipped lid
    lid_flecks = [
        (11, 5, kur[0]), (12, 5, kur[2]),
        (15, 4, kur[0]), (16, 4, kur[0]),
        (20, 5, kur[0]), (21, 5, kur[2]),
        (10, 8, kur[1]),
        (22, 7, kur[0]), (23, 7, kur[2]),
    ]
    for fx, fy, fc in lid_flecks:
        if (fx, fy) in face_mask:
            pset(img, fx, fy, fc)

    # Small birch/cedar handle loop in center of tipped lid
    pset(img, 15, 7, ced[1])
    pset(img, 16, 6, ced[5])
    pset(img, 17, 6, ced[4])
    pset(img, 18, 7, ced[1])

    # 3. Short oval birchbark hatbox body (x=2..29, y=14..29)
    # Top rim ellipse: center (15.5, 18.0), rx=13.5, ry=4.0
    # Bottom base ellipse: center (15.5, 24.5), rx=13.2, ry=4.5
    box_mask: set[tuple[int, int]] = set()
    top_ellipse: set[tuple[int, int]] = set()
    for y in range(13, 30):
        for x in range(2, 30):
            dt = ((x - 15.5) / 13.5) ** 2 + ((y - 18.0) / 4.0) ** 2
            db = ((x - 15.5) / 13.2) ** 2 + ((y - 24.5) / 4.5) ** 2
            in_cyl = (2.3 <= x <= 28.7) and (18.0 <= y <= 24.5)
            if dt <= 1.0:
                top_ellipse.add((x, y))
            if dt <= 1.0 or db <= 1.0 or in_cyl:
                # Clip cylinder sides cleanly between top and bottom ellipses
                max_rx = 13.5 if y <= 18.0 else (13.5 - 0.3 * min(1.0, (y - 18.0) / 6.5))
                if abs(x - 15.5) <= max_rx:
                    # Only include points at or below top ellipse upper arch and at or above bottom ellipse lower arch
                    top_arch_y = 18.0 - 4.0 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 13.5) ** 2))
                    bot_arch_y = 24.5 + 4.5 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 13.2) ** 2)))
                    if top_arch_y - 0.2 <= y <= bot_arch_y + 0.2:
                        box_mask.add((x, y))

    for x, y in box_mask:
        is_border = any((x + nx, y + ny) not in box_mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            pset(img, x, y, wht[0])
        elif (x, y) in top_ellipse:
            # Open box top plane: birchbark rim lip outside, dark hollow interior inside
            dt_inner = ((x - 15.5) / 11.8) ** 2 + ((y - 18.2) / 3.0) ** 2
            if dt_inner <= 1.0:
                pset(img, x, y, ink[0])
            else:
                pset(img, x, y, ced[4] if x < 16 else ced[2])
        else:
            # Cylindrical white birchbark front face shaded left-to-right for 3D volume
            if x <= 4:
                c = wht[4]
            elif x <= 6:
                c = wht[5]
            elif x <= 13:
                c = wht[6]
            elif x <= 18:
                c = wht[5]
            elif x <= 22:
                c = wht[4]
            elif x <= 25:
                c = wht[3]
            elif x <= 27:
                c = wht[2]
            else:
                c = wht[1]

            # Subtle bent-birch bottom hoop seam 1px above bottom outline
            if (x, y + 2) not in box_mask and (x, y + 1) in box_mask:
                if x <= 13:
                    c = wht[4]
                elif x <= 21:
                    c = wht[3]
                else:
                    c = wht[2]
            pset(img, x, y, c)

    # Front rim highlight separating open top of hatbox from front face (visible at left/right ends)
    for x in range(3, 29):
        front_rim_y = int(round(18.0 + 4.0 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 13.5) ** 2))))
        if (x, front_rim_y) in box_mask and 3 < x < 28:
            pset(img, x, front_rim_y, wht[6] if x <= 16 else wht[3])

    # 4. Broad green hat brim + crown nested in the open top of the hatbox (x=4..27, y=9..21)
    brim_mask: set[tuple[int, int]] = set()
    for y in range(11, 23):
        for x in range(4, 28):
            # Gentle front wave gives supple elven brim curvature
            wave = 0.45 * math.cos((x - 11.0) * 0.35) if y >= 16 else 0.0
            dx = (x - 15.5) / 11.8
            dy = (y - (16.2 + wave)) / 4.5
            if dx * dx + dy * dy <= 1.0:
                brim_mask.add((x, y))

    # Cast soft 1px overhang shadow from broad green brim onto the white hatbox front
    for x, y in brim_mask:
        if (x, y + 1) not in brim_mask and (x, y + 1) in box_mask and y >= 18:
            pset(img, x, y + 1, wht[2] if x <= 18 else wht[1])

    # Render broad green hat brim
    for x, y in brim_mask:
        is_border = any((x + nx, y + ny) not in brim_mask for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            pset(img, x, y, fol[0])
        else:
            # Cast shadow on right wing of brim from the hat crown
            in_crown_shadow = (19 <= x <= 24) and (13 <= y <= 16)
            if in_crown_shadow:
                pset(img, x, y, fol[1] if x <= 22 else fol[2])
            elif x <= 12 and y >= 14:
                # Bright top-left / front-left sweeping brim shelf
                is_near_lip = (x, y + 2) not in brim_mask
                pset(img, x, y, fol[6] if is_near_lip else fol[5])
            elif x <= 15:
                pset(img, x, y, fol[5])
            elif x <= 20:
                pset(img, x, y, fol[4])
            elif x <= 24:
                pset(img, x, y, fol[3])
            else:
                pset(img, x, y, fol[2])

    # Render elven hat crown rising out of the center of the broad green brim (x=10..21, y=9..15)
    crown_top = {
        10: 12, 11: 10, 12: 9, 13: 9, 14: 9,
        15: 9, 16: 9, 17: 9, 18: 9, 19: 9, 20: 10, 21: 12,
    }
    crown_bot = {
        10: 14, 11: 15, 12: 15, 13: 15, 14: 15,
        15: 15, 16: 15, 17: 15, 18: 15, 19: 15, 20: 15, 21: 14,
    }
    for x in range(10, 22):
        ty = crown_top[x]
        by = crown_bot[x]
        for y in range(ty, by + 1):
            if x in (10, 21) or y == ty:
                pset(img, x, y, fol[0])
            elif y == by:
                # Warm cedar hatband with tiny gold leaf clasp at base of crown
                if x == 14:
                    pset(img, x, y, yel[4])
                elif x <= 13:
                    pset(img, x, y, ced[5])
                elif x <= 17:
                    pset(img, x, y, ced[4])
                else:
                    pset(img, x, y, ced[2])
            elif y == by - 1 and 12 <= x <= 19:
                # Upper edge of hatband curving across front
                if x == 14:
                    pset(img, x, y, yel[5])
                elif x <= 13:
                    pset(img, x, y, ced[4])
                elif x <= 17:
                    pset(img, x, y, ced[3])
                else:
                    pset(img, x, y, ced[1])
            else:
                # Crown dome shading with subtle center elven pinch
                if x <= 13:
                    pset(img, x, y, fol[6] if (x <= 12 and y <= 11) else fol[5])
                elif x == 15 and y <= 11:
                    pset(img, x, y, fol[3])  # Crown pinch crease
                elif x == 16 and y <= 11:
                    pset(img, x, y, fol[5])
                elif x <= 17:
                    pset(img, x, y, fol[4])
                elif x <= 19:
                    pset(img, x, y, fol[3])
                else:
                    pset(img, x, y, fol[2])

    # 5. Crisp horizontal black birchbark lenticel flecks across the white front (y=21..27)
    front_flecks = [
        (5, 21, kur[0]), (6, 21, kur[2]),
        (7, 24, kur[0]), (8, 24, kur[0]), (9, 24, kur[2]),
        (11, 22, kur[0]), (12, 22, kur[2]),
        (10, 26, kur[2]), (11, 26, kur[0]),
        (14, 24, kur[0]), (15, 24, kur[0]), (16, 24, kur[2]),
        (13, 27, kur[1]),
        (18, 23, kur[0]), (19, 23, kur[2]),
        (18, 26, kur[0]), (19, 26, kur[0]), (20, 26, kur[2]),
        (22, 24, kur[0]), (23, 24, kur[2]),
        (25, 22, kur[0]), (26, 22, kur[1]),
        (24, 26, kur[1]),
    ]
    for fx, fy, fc in front_flecks:
        pset(img, fx, fy, fc)

    # Subtle vertical birchbark lacing stitch on right-front
    pset(img, 21, 23, ced[3])
    pset(img, 21, 25, ced[3])
    pset(img, 21, 27, ced[2])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-birch-sled", (48, 16), build_elven_birch_sled()),
        ("fa-elven-tulip-lamp", (32, 48), build_elven_tulip_lamp()),
        ("fa-elven-birch-hatbox", (32, 32), build_elven_birch_hatbox()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()