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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def draw_rainbow_xylophone() -> Image.Image:
    """48x32 px: Seven broad rainbow bars crossing a low indigo cradle, stepping down L to R."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    navy = PAL["navy"]
    steel = PAL["steel"]
    sh0, sh1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # Soft opaque contact shadow under the low indigo cradle and corner feet
    for x in range(2, 47):
        t = (x - 2) / 44.0
        y_base = int(round(27 - 5 * t))
        px(img, x, y_base + 1, sh0)
        if 3 <= x <= 45:
            px(img, x, y_base + 2, sh1)
    hspan(img, 2, 7, 29, sh0)
    hspan(img, 3, 8, 30, sh1)
    hspan(img, 41, 46, 24, sh0)
    hspan(img, 42, 46, 25, sh1)

    # Low indigo cradle: back rail + end blocks + front sloped apron & feet
    # Left end cheek (x=1..4)
    rect(img, 1, 6, 4, 28, navy[0])
    # Left cheek top plane (y=7..19)
    vspan(img, 2, 7, 19, navy[5])
    vspan(img, 3, 7, 19, navy[4])
    px(img, 2, 19, navy[5])
    px(img, 3, 19, navy[5])
    # Left cheek front face & stout corner foot (y=20..28)
    rect(img, 2, 20, 3, 27, navy[3])
    vspan(img, 3, 23, 27, navy[2])
    rect(img, 1, 26, 6, 28, navy[0])
    hspan(img, 2, 5, 26, navy[3])
    hspan(img, 2, 5, 27, navy[2])

    # Right end cheek (x=43..46)
    rect(img, 43, 10, 46, 23, navy[0])
    # Right cheek top plane (y=11..16)
    vspan(img, 44, 11, 16, navy[4])
    vspan(img, 45, 11, 16, navy[3])
    # Right cheek front face & corner foot (y=17..23)
    rect(img, 44, 17, 45, 22, navy[2])
    vspan(img, 45, 19, 22, navy[1])
    rect(img, 41, 21, 46, 23, navy[0])
    hspan(img, 42, 45, 21, navy[2])
    hspan(img, 42, 45, 22, navy[1])

    # Cradle upper rail & front resonator box spanning x=4..43
    for x in range(4, 44):
        t = (x - 4) / 39.0
        # Upper indigo rail running under the upper nodal line
        yu = int(round(6 + 4 * t))
        px(img, x, yu, navy[0])
        px(img, x, yu + 1, navy[4])
        px(img, x, yu + 2, navy[2])
        px(img, x, yu + 3, navy[0])

        # Hollow dark interior trough between rails
        yf_top = int(round(19 - 3 * t))
        for y in range(yu + 4, yf_top):
            px(img, x, y, navy[0])

        # Sloped front indigo apron/rail (low profile, ~6px tall)
        yf_bot = int(round(26 - 5 * t))
        px(img, x, yf_top, navy[1])
        px(img, x, yf_top + 1, navy[1])
        if yf_top + 2 < yf_bot:
            px(img, x, yf_top + 2, navy[4] if x < 26 else navy[3])
        for y in range(yf_top + 3, yf_bot):
            shade = navy[3] if (y == yf_top + 3 and x < 30) else navy[2]
            if x > 34 and y == yf_bot - 1:
                shade = navy[1]
            px(img, x, y, shade)
        px(img, x, yf_bot, navy[0])

    # Re-Clean left & right foot highlights so apron merges seamlessly
    hspan(img, 2, 5, 26, navy[3])
    hspan(img, 2, 5, 27, navy[2])
    hspan(img, 42, 45, 21, navy[2])
    hspan(img, 42, 45, 22, navy[1])

    # Seven broad rainbow bars stepping down from long Red (left) to short Violet (right)
    bars = [
        ("red", 4, 9, 2, 18),
        ("orange", 10, 15, 3, 17),
        ("yellow", 16, 21, 4, 17),
        ("green", 22, 27, 5, 16),
        ("teal", 28, 33, 6, 15),
        ("blue", 34, 38, 7, 15),
        ("pink", 39, 43, 8, 14),
    ]

    for idx, (ramp_name, x0, x1, y_top, y_mid) in enumerate(bars):
        r = PAL[ramp_name]
        y_bot = y_mid + 3  # 3px front thickness (y_mid+1, y_mid+2, y_bot outline)

        # Bar outer outline in darkest shade of its own ramp
        rect(img, x0, y_top, x1, y_bot, r[0])

        # Top plane (y_top+1 .. y_mid): top-left lit with bevel highlight
        for y in range(y_top + 1, y_mid + 1):
            for x in range(x0 + 1, x1):
                if y == y_top + 1:
                    col = r[5] if x < x1 - 1 else r[4]
                elif y == y_mid:
                    # Crisp front bevel edge separating top plane from front face
                    col = r[5] if x <= x0 + 2 else r[4]
                else:
                    if x == x0 + 1:
                        col = r[5] if y < (y_top + y_mid) // 2 else r[4]
                    elif x == x1 - 1:
                        col = r[3]
                    else:
                        col = r[4]
                px(img, x, y, col)

        # Front vertical face of bar (y_mid+1 .. y_mid+2)
        for x in range(x0 + 1, x1):
            px(img, x, y_mid + 1, r[3] if x < x1 - 1 else r[2])
            px(img, x, y_mid + 2, r[2] if x == x0 + 1 else r[1])

        # Cast shadow 1px directly under bar onto indigo cradle front
        for x in range(x0, x1 + 1):
            if y_bot + 1 < 31:
                cur = img.getpixel((x, y_bot + 1))
                if cur in navy[2:]:
                    px(img, x, y_bot + 1, navy[1])

        # Metallic resonator pins along upper and lower rail lines
        yp_up = y_top + 2 if idx < 5 else y_top + 2
        yp_lo = y_mid - 2 if (y_mid - y_top) >= 7 else y_mid - 1
        cx = (x0 + x1) // 2
        if (x1 - x0) == 5:  # 6px wide bar -> 2px centered pin
            px(img, cx, yp_up, steel[6])
            px(img, cx + 1, yp_up, steel[4])
            px(img, cx, yp_lo, steel[6])
            px(img, cx + 1, yp_lo, steel[4])
        else:  # 5px wide bar -> 1px centered pin
            px(img, cx, yp_up, steel[6])
            px(img, cx, yp_lo, steel[6])

    return img


def draw_comet_toy_sled() -> Image.Image:
    """48x32 px: Five-pointed gold star raised nose on a low blue sled with forked silver runners."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    gold = PAL["yellow"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    sh0, sh1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # Soft opaque contact shadow on ground under runners and sled belly
    hspan(img, 9, 35, 29, sh0)
    hspan(img, 11, 33, 30, sh1)
    # Shadow under lower forked tail runner
    for x in range(34, 46):
        ys = 29 if x < 39 else 30
        px(img, x, ys, sh0)
        if ys + 1 < 32 and x < 43:
            px(img, x, ys + 1, sh1)
    # Ground shadow under upper/far forked tail runner
    for x in range(29, 45):
        t = (x - 29) / 16.0
        yu_sh = int(round(16 - 5 * t))
        px(img, x, yu_sh, sh1)

    # 1. Far (upper) silver runner: peeks behind prow and sweeps out & up behind sled
    # Front curl peeking behind upper-left sled edge
    hspan(img, 12, 16, 9, steel[0])
    hspan(img, 13, 17, 10, steel[5])
    px(img, 12, 10, steel[0])

    # Far rear strut connecting sled to upper runner
    rect(img, 27, 13, 29, 16, steel[0])
    vspan(img, 28, 13, 15, steel[3])

    # Sweeping upper comet-tail runner blade (x=27..46, arcing upward to y=6..8)
    upper_tail = [
        (27, 11, 15), (28, 11, 15), (29, 11, 15), (30, 11, 15), (31, 10, 14),
        (32, 10, 14), (33, 10, 14), (34, 9, 13), (35, 9, 13), (36, 9, 13),
        (37, 8, 12), (38, 8, 12), (39, 8, 11), (40, 7, 11), (41, 7, 10),
        (42, 7, 10), (43, 6, 9), (44, 6, 8), (45, 6, 8), (46, 6, 7),
    ]
    for x, yt, yb in upper_tail:
        vspan(img, x, yt, yb, steel[0])
        h = yb - yt
        if h >= 4:
            px(img, x, yt + 1, steel[6])
            px(img, x, yt + 2, steel[5])
            px(img, x, yt + 3, steel[3])
        elif h == 3:
            px(img, x, yt + 1, steel[6])
            px(img, x, yt + 2, steel[4])
        elif h == 2:
            px(img, x, yt + 1, steel[6])

    # 2. Low blue sled body (x=11..33): visible 3/4 top deck + front vertical side rail
    # Swallowtail rear notch at x=30..33 to echo the forked comet tail
    for x in range(11, 34):
        # Determine top & bottom of deck and side skirt at column x
        if x <= 14:
            yt_deck = 10
            yb_deck = 18
            yb_side = 22
        else:
            yt_deck = 11
            yb_deck = 18
            yb_side = 23

        # Swallowtail cutout on the rear (x >= 30)
        for y in range(yt_deck, yb_side + 1):
            # Notch indents inward around y=15..17 at the back
            if y in (15, 16) and x > 30:
                continue
            if y in (14, 17) and x > 31:
                continue
            if y in (13, 18, 22, 23) and x > 32:
                continue

            # Outlines vs deck plane vs front face
            is_top_out = (y == yt_deck)
            is_bot_out = (y == yb_side) or (x == 33 and y in (12, 21))
            is_right_out = (
                (y in (15, 16) and x == 30)
                or (y in (14, 17) and x == 31)
                or (y in (13, 18, 22) and x == 32)
                or (x == 33)
            )
            if is_top_out or is_bot_out or is_right_out or x == 11:
                px(img, x, y, blue[0])
            elif y < yb_deck:
                # Top plane of low blue sled (y=12..17): wooden/painted deck slats
                if y == yt_deck + 1:
                    px(img, x, y, blue[5] if x < 24 else blue[4])
                elif y == 15:
                    # Plank groove across deck
                    px(img, x, y, blue[2])
                else:
                    px(img, x, y, blue[4] if x < 21 else blue[3])
            elif y == yb_deck:
                # Front ridge bevel separating top deck from side face
                px(img, x, y, blue[5] if x < 25 else blue[4])
            else:
                # Front side face (y=19..22): shaded darker with gold comet stripe
                if y == 19:
                    px(img, x, y, blue[2])
                elif y == 20 and 13 <= x <= 30:
                    # Gold comet streak trim along blue side
                    gcol = gold[4] if x < 21 else (gold[3] if x < 27 else gold[2])
                    px(img, x, y, gcol)
                elif y == 21:
                    px(img, x, y, blue[2] if x < 20 else blue[1])
                else:
                    px(img, x, y, blue[1])

    # 3. Near (lower) silver runner & support struts
    # Front and rear silver stanchion struts
    for sx in (16, 26):
        rect(img, sx, 23, sx + 2, 25, steel[0])
        vspan(img, sx + 1, 23, 25, steel[4])

    # Near runner sweeping from under gold star nose (x=7) all the way to forked tip (x=46)
    lower_runner = [
        (7, 20, 22), (8, 21, 24), (9, 22, 25), (10, 23, 26), (11, 24, 27),
    ]
    for x in range(12, 31):
        lower_runner.append((x, 25, 28))
    lower_tail = [
        (31, 24, 28), (32, 24, 28), (33, 24, 28), (34, 25, 29), (35, 25, 29),
        (36, 25, 29), (37, 25, 29), (38, 26, 29), (39, 26, 30), (40, 26, 30),
        (41, 26, 30), (42, 27, 30), (43, 27, 30), (44, 27, 29), (45, 27, 29),
        (46, 28, 29),
    ]
    for x, yt, yb in lower_runner + lower_tail:
        vspan(img, x, yt, yb, steel[0])
        h = yb - yt
        if h >= 4:
            px(img, x, yt + 1, steel[6])
            px(img, x, yt + 2, steel[5] if x < 38 else steel[4])
            px(img, x, yt + 3, steel[2])
        elif h == 3:
            px(img, x, yt + 1, steel[6] if x < 40 else steel[5])
            px(img, x, yt + 2, steel[3] if x < 35 else steel[2])
        elif h == 2 and 7 < x < 46:
            px(img, x, yt + 1, steel[5])

    # 4. Five-pointed gold star forming the raised nose (x=1..17, y=3..20)
    # Explicit crisp pixel spans for front star face centered at (8, 11)
    star_rows: dict[int, list[tuple[int, int]]] = {
        3: [(8, 8)],
        4: [(7, 9)],
        5: [(7, 9)],
        6: [(6, 10)],
        7: [(6, 10)],
        8: [(2, 14)],
        9: [(1, 15)],
        10: [(3, 13)],
        11: [(4, 12)],
        12: [(5, 11)],
        13: [(4, 12)],
        14: [(4, 7), (9, 12)],
        15: [(3, 7), (9, 13)],
        16: [(3, 6), (10, 13)],
        17: [(2, 5), (11, 14)],
        18: [(2, 4), (12, 14)],
        19: [(2, 3), (13, 14)],
    }

    front_mask: set[tuple[int, int]] = set()
    for y, spans in star_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                front_mask.add((x, y))

    # Extruded 3D side/back thickness shifted (+2, +1) so the star has 3/4 prow volume
    back_mask: set[tuple[int, int]] = set()
    for (x, y) in front_mask:
        back_mask.add((x + 1, y))
        back_mask.add((x + 2, y + 1))

    for (x, y) in back_mask:
        is_edge = any((x + dx, y + dy) not in back_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            px(img, x, y, gold[0])
        else:
            px(img, x, y, gold[2] if y < 12 else gold[1])

    # Front 5-pointed star face with faceted top-left shading
    cx, cy = 8.0, 11.5
    for (x, y) in front_mask:
        is_edge = any((x + dx, y + dy) not in front_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Use dark outline on outer silhouette, rich dark-gold crease against 3D side extrusion
            if (x + 1, y) in back_mask and (x + 1, y) not in front_mask and x >= 8:
                px(img, x, y, gold[1])
            else:
                px(img, x, y, gold[0])
        else:
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= 1.8:
                col = gold[5]
            elif dy <= -1 and dx <= 1:
                col = gold[5]
            elif dx < 0 and dy < 2:
                col = gold[5] if y <= 9 else gold[4]
            elif dy < 0 and dx > 0:
                col = gold[4] if y == 8 else gold[3]
            elif dx < 0 and dy >= 2:
                col = gold[4] if x <= 5 else gold[3]
            else:
                col = gold[3] if dx < 2.5 else gold[2]
            px(img, x, y, col)

    # Ensure crisp dark star-tip outlines and glowing gold inner tips on all 5 points
    px(img, 8, 4, gold[5])
    px(img, 2, 9, gold[5])
    px(img, 14, 9, gold[4])
    px(img, 3, 18, gold[4])
    px(img, 13, 18, gold[3])

    return img


def draw_winged_hourglass() -> Image.Image:
    """32x32 px: Squat hourglass with lilac sand on a broad brass foot, solid white wings at waist."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    brass = PAL["yellow"]
    glass = PAL["glass"]
    wing = PAL["coolwhite"]
    pure_white = PAL["white"][6]
    sh0, sh1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # Lilac sand 5-shade ramp (all exact palette colors with purple/lavender hue)
    lilac = [
        PAL["ink"][2],       # #3d2f52 deepest violet shadow
        PAL["concrete"][1],  # #544c68 rich violet shadow
        PAL["white"][0],     # #6e6a84 mid dusty lilac
        PAL["white"][1],     # #9490a4 soft lilac
        PAL["white"][2],     # #b4b0be light pastel lilac
        PAL["white"][3],     # #d0ccd4 bright lilac highlight
    ]

    # 1. Soft opaque contact shadow under broad brass foot
    for x in range(6, 27):
        dx = abs(x - 16)
        if dx <= 8:
            px(img, x, 29, sh0)
            px(img, x, 30, sh1)
        elif dx <= 10:
            px(img, x, 29, sh1)

    # 2. Broad brass foot (x=5..25, 21px wide! 3/4 oval top disk + thick front rim)
    # Foot spans y=21..28
    foot_spans = {
        21: (10, 20),
        22: (7, 23),
        23: (6, 24),
        24: (5, 25),
        25: (5, 25),
        26: (5, 25),
        27: (6, 24),
        28: (8, 22),
    }
    for y, (x0, x1) in foot_spans.items():
        for x in range(x0, x1 + 1):
            # Check outer boundary of foot
            is_out = (
                x == x0 or x == x1
                or y == 21
                or y == 28
                or (y - 1 in foot_spans and (x < foot_spans[y - 1][0] or x > foot_spans[y - 1][1]))
                or (y + 1 in foot_spans and (x < foot_spans[y + 1][0] or x > foot_spans[y + 1][1]))
            )
            if is_out:
                px(img, x, y, brass[0])
            else:
                # Top disk plane (y=22..25) vs front vertical stepped rim (y=26..27)
                front_rim = (y == 27) or (y == 26 and 7 <= x <= 23) or (y == 25 and (x <= 7 or x >= 23))
                if not front_rim:
                    # Broad 3/4 top disk surface
                    if x <= 11:
                        col = brass[5] if y <= 23 else brass[4]
                    elif x <= 17:
                        col = brass[4] if y == 25 else brass[3]
                    else:
                        col = brass[2]
                    px(img, x, y, col)
                else:
                    # Molded brass front rim edge
                    if 9 <= x <= 12:
                        col = brass[5]
                    elif 7 <= x <= 15:
                        col = brass[4]
                    elif x <= 19:
                        col = brass[3]
                    elif x <= 21:
                        col = brass[2]
                    else:
                        col = brass[1]
                    px(img, x, y, col)

    # 3. Two solid white wings sweeping outward from the narrow waist (center x=15)
    # Wing columns defined by distance dx = |x - 15| for dx = 3..14 (x=1..12 and x=18..29)
    wing_cols: dict[int, list[tuple[int, int]]] = {
        3: [(14, 17)],
        4: [(13, 17)],
        5: [(12, 18)],
        6: [(10, 18)],
        7: [(8, 18)],
        8: [(7, 18)],
        9: [(7, 18)],
        10: [(7, 17)],
        11: [(7, 14), (16, 17)],
        12: [(7, 14)],
        13: [(7, 10), (12, 13)],
        14: [(8, 9)],
    }

    for side in (-1, 1):  # -1 = left wing, +1 = right wing
        wmask: set[tuple[int, int]] = set()
        for dx, segs in wing_cols.items():
            x = 15 + side * dx
            for y0, y1 in segs:
                for y in range(y0, y1 + 1):
                    wmask.add((x, y))

        for (x, y) in wmask:
            dx = abs(x - 15)
            is_edge = any((x + ox, y + oy) not in wmask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                # Keep feather tips solid white just inside crisp slate-white outline
                if dx == 14 and y == 8:
                    px(img, x, y, wing[0])
                else:
                    px(img, x, y, wing[0])
            else:
                # 3/4 solid wing top ridge (brightest white) + sculpted feather tiers
                if y <= 9:
                    col = pure_white if side == -1 else wing[5]
                elif y == 11 and dx >= 8:
                    # Upper/middle primary feather groove
                    col = wing[2] if side == -1 else wing[1]
                elif y == 14 and dx >= 7:
                    # Middle/lower secondary feather groove
                    col = wing[2] if side == -1 else wing[1]
                elif y <= 13:
                    col = wing[5] if side == -1 else wing[4]
                elif y <= 15:
                    col = wing[4] if side == -1 else wing[3]
                else:
                    col = wing[3] if side == -1 else wing[2]
                px(img, x, y, col)

        # Ensure bright white feather tips read crisply out to the outer feathers
        px(img, 15 + side * 13, 8, pure_white if side == -1 else wing[5])
        px(img, 15 + side * 13, 9, wing[4] if side == -1 else wing[3])
        px(img, 15 + side * 12, 12, wing[5] if side == -1 else wing[4])
        px(img, 15 + side * 12, 13, wing[3] if side == -1 else wing[2])
        px(img, 15 + side * 10, 16, wing[4] if side == -1 else wing[3])

    # 4. Squat hourglass bulbs filled with lilac sand (x=9..21, y=8..24)
    bulb_widths = {
        8: 4,
        9: 5,
        10: 6,
        11: 6,
        12: 5,
        13: 4,
        14: 3,
        15: 2,  # narrow waist (x=13..17)
        16: 2,  # narrow waist (x=13..17)
        17: 3,
        18: 4,
        19: 5,
        20: 6,
        21: 6,
        22: 6,
        23: 5,
        24: 4,
    }

    for y, hw in bulb_widths.items():
        x0, x1 = 15 - hw, 15 + hw
        px(img, x0, y, glass[0])
        px(img, x1, y, glass[0])
        for x in range(x0 + 1, x1):
            # Default dark translucent glass interior
            if x == x0 + 1:
                col = glass[6] if y in (9, 10, 18, 19) else glass[5]
            elif x == x1 - 1:
                col = glass[3] if y in (10, 11, 20, 21) else glass[2]
            else:
                col = glass[1] if x >= 15 else glass[2]
            px(img, x, y, col)

    # Bottom glass outline seated into the broad brass foot
    hspan(img, 11, 19, 24, glass[0])
    hspan(img, 12, 18, 25, brass[1])

    # Upper bulb lilac sand (y=10..14) with 3/4 oval top surface & draining dimple
    # Top oval of upper sand (y=10..11)
    hspan(img, 12, 18, 10, lilac[4])
    px(img, 13, 10, lilac[5])
    px(img, 17, 10, lilac[3])
    px(img, 18, 10, lilac[2])

    for x in range(11, 20):
        if x <= 13:
            px(img, x, 11, lilac[5])
        elif x == 14:
            px(img, x, 11, lilac[4])
        elif x == 15:
            px(img, x, 11, lilac[1])  # central funnel dimple
        elif x <= 17:
            px(img, x, 11, lilac[3])
        else:
            px(img, x, 11, lilac[2])

    # Upper bulb lower sand body tapering into waist (y=12..14)
    for y, (sx0, sx1) in ((12, (11, 19)), (13, (12, 18)), (14, (13, 17))):
        for x in range(sx0, sx1 + 1):
            if x == sx0 and x > 15 - bulb_widths[y]:
                col = glass[5] if x == 15 - bulb_widths[y] + 1 else lilac[4]
            if x < 14:
                col = lilac[4]
            elif x == 14:
                col = lilac[4] if y == 12 else lilac[3]
            elif x == 15:
                col = lilac[3]
            elif x == 16:
                col = lilac[2]
            else:
                col = lilac[1] if x < sx1 else lilac[0]
            px(img, x, y, col)
        # Keep 1px left glass highlight crisp along upper bulb wall
        px(img, 15 - bulb_widths[y] + 1, y, glass[5])

    # Falling stream of lilac sand through narrow waist into lower bulb (x=15, y=15..18)
    px(img, 15, 15, lilac[5])
    px(img, 15, 16, lilac[3])
    px(img, 15, 17, lilac[5])
    px(img, 15, 18, lilac[4])

    # Small brass waist clasps anchoring wings on left & right of narrow waist
    px(img, 12, 15, brass[5])
    px(img, 12, 16, brass[3])
    px(img, 18, 15, brass[4])
    px(img, 18, 16, brass[2])

    # Lower bulb conical mound of lilac sand (y=19..23)
    sand_mound = {
        19: (14, 16),
        20: (12, 18),
        21: (10, 20),
        22: (10, 20),
        23: (11, 19),
    }
    for y, (sx0, sx1) in sand_mound.items():
        for x in range(sx0, sx1 + 1):
            if x <= 13:
                col = lilac[5] if (y <= 21 and x >= 11) else lilac[4]
            elif x == 14:
                col = lilac[5] if y == 19 else lilac[4]
            elif x == 15:
                col = lilac[4] if y <= 20 else lilac[3]
            elif x == 16:
                col = lilac[3] if y <= 20 else lilac[2]
            elif x <= 18:
                col = lilac[2] if y == 20 else lilac[1]
            else:
                col = lilac[0]
            px(img, x, y, col)
        # Preserve left outer glass highlight pixel inside glass outline
        gx = 15 - bulb_widths[y] + 1
        if gx <= sx0:
            px(img, gx, y, glass[5])

    # 5. Top brass cap in 3/4 perspective (x=9..21, y=3..8: visible oval top plane + front rim)
    cap_spans = {
        3: (12, 18),
        4: (10, 20),
        5: (9, 21),
        6: (9, 21),
        7: (9, 21),
        8: (11, 19),
    }
    for y, (x0, x1) in cap_spans.items():
        for x in range(x0, x1 + 1):
            is_out = (
                x == x0 or x == x1
                or y == 3 or y == 8
                or (y == 4 and x in (10, 11, 19, 20))
                or (y == 7 and x in (9, 10, 20, 21))
            )
            if is_out:
                px(img, x, y, brass[0])
            elif y <= 5:
                # Flat oval top plane of cap
                if x <= 13:
                    px(img, x, y, brass[5])
                elif x <= 17:
                    px(img, x, y, brass[4])
                else:
                    px(img, x, y, brass[3])
            elif y == 6:
                # Bevel transition between top plane and front cap rim
                if x <= 14:
                    px(img, x, y, brass[5])
                elif x <= 17:
                    px(img, x, y, brass[4])
                else:
                    px(img, x, y, brass[2])
            else:
                # y == 7: cylindrical front rim face of top brass cap
                if x <= 13:
                    px(img, x, y, brass[4])
                elif x <= 16:
                    px(img, x, y, brass[3])
                else:
                    px(img, x, y, brass[1])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(0)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rainbow-xylophone", (48, 32), draw_rainbow_xylophone()),
        ("fa-comet-toy-sled", (48, 32), draw_comet_toy_sled()),
        ("fa-winged-hourglass", (32, 32), draw_winged_hourglass()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()