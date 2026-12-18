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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMP.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_accordion_atlas():
    """48x32: Stiff cream atlas standing open in a 3-panel zigzag with red end boards and broad blue river."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    crm = RAMP["cream"]
    red = RAMP["red"]
    blu = RAMP["blue"]
    mos = RAMP["moss"]
    yel = RAMP["yellow"]
    ink = RAMP["ink"]

    def panel_offset(x):
        if x <= 18:
            return int(round((18 - x) * 5.0 / 10.0))
        elif x <= 29:
            return int(round((x - 18) * 5.0 / 11.0))
        else:
            return int(round((40 - x) * 5.0 / 11.0))

    # 1. Soft floor contact shadow under zigzag and end boards
    for x in range(2, 46):
        if x < 8:
            by = 23 + (x - 2)
        elif x <= 40:
            by = 22 + panel_offset(x)
        else:
            by = 22 + (x - 40)
        px(img, x, by + 1, ink[0])
        px(img, x, by + 2, ink[1])
        if 15 <= x <= 21 or 37 <= x <= 41:
            px(img, x, by + 3, ink[1])

    # 2. Three stiff cream zigzag panels (x = 8..40)
    # Panel 1: x=8..18 (angled back-right, facing top-left light)
    # Panel 2: x=19..29 (angled forward-right, shaded)
    # Panel 3: x=30..40 (angled back-right, facing top-left light)
    for x in range(8, 41):
        off = panel_offset(x)
        ty = 6 + off
        by = 21 + off

        # Top outline & 2px stiff cream board top thickness plane (3/4 top-down view)
        px(img, x, ty - 3, crm[0])
        if x <= 18 or x >= 30:
            px(img, x, ty - 2, crm[6])
            px(img, x, ty - 1, crm[5])
        else:
            px(img, x, ty - 2, crm[5])
            px(img, x, ty - 1, crm[4])

        # Front map face of each cream panel
        for dy in range(0, 16):
            y = ty + dy
            if x <= 18:
                base = crm[6] if dy < 3 else (crm[5] if dy < 12 else crm[4])
                if x == 18:
                    base = crm[2]  # recessed inner valley fold
                elif x == 8:
                    base = crm[4]
            elif x <= 29:
                base = crm[4] if dy < 4 else (crm[3] if dy < 13 else crm[2])
                if x == 29:
                    base = crm[6] if dy < 10 else crm[5]  # bright outer ridge fold
                elif x == 19:
                    base = crm[2]
            else:
                base = crm[5] if dy < 5 else (crm[4] if dy < 13 else crm[3])
                if x == 30:
                    base = crm[6] if dy < 8 else crm[5]
                elif x == 40:
                    base = crm[3]
            px(img, x, y, base)

        # Map neatline border (2px from top & bottom of page face)
        if x not in (18, 29):
            border_col = crm[3] if (x < 18 or x > 29) else crm[2]
            if x % 2 == 0:
                px(img, x, ty + 1, border_col)
                px(img, x, by - 1, border_col)

        # Bottom outline of cream panel
        px(img, x, by + 1, crm[0])

    # 3. Subtle cartographic terrain patches & markers before river pass
    terrain_spots = [
        (10, 4, mos[4]), (11, 4, mos[4]), (12, 5, mos[4]), (11, 5, mos[3]),
        (14, 12, mos[4]), (15, 12, mos[4]), (15, 13, mos[3]),
        (22, 4, mos[3]), (23, 4, mos[3]), (23, 5, mos[2]), (24, 5, mos[3]),
        (25, 13, mos[3]), (26, 13, mos[2]),
        (33, 12, mos[4]), (34, 12, mos[4]), (35, 12, mos[3]), (34, 13, mos[3]),
        (36, 3, mos[4]), (37, 4, mos[3]),
    ]
    for tx, ldy, col in terrain_spots:
        px(img, tx, 6 + panel_offset(tx) + ldy, col)

    # Small red compass/town dots and contour ticks
    px(img, 13, 6 + panel_offset(13) + 3, red[3])
    px(img, 26, 6 + panel_offset(26) + 4, red[2])
    px(img, 33, 6 + panel_offset(33) + 4, crm[2])
    px(img, 34, 6 + panel_offset(34) + 3, crm[2])
    px(img, 35, 6 + panel_offset(35) + 4, crm[2])

    # 4. Broad blue river crossing continuously across both folds (5px wide)
    for x in range(8, 41):
        off = panel_offset(x)
        ty = 6 + off
        if x <= 18:
            t = (x - 8) / 10.0
            rc = 9.5 - 1.5 * math.sin(t * math.pi * 0.8)
        elif x <= 29:
            t = (x - 18) / 11.0
            rc = 8.4 + 1.4 * math.sin(t * math.pi * 0.85)
        else:
            t = (x - 29) / 11.0
            rc = 9.0 - 1.5 * t

        r_mid = int(round(rc))
        shaded_panel = 19 <= x <= 28

        for rdy in range(-2, 3):
            ry = ty + r_mid + rdy
            if x == 18:
                # Deep valley fold crossing the river
                col = blu[1] if abs(rdy) == 2 else blu[2]
            elif x == 29:
                # Lit outer crest fold crossing the river
                col = blu[3] if abs(rdy) == 2 else (blu[5] if rdy in (-1, 0) else blu[4])
            elif shaded_panel:
                if abs(rdy) == 2:
                    col = blu[1] if rdy == -2 else blu[2]
                elif rdy == 0:
                    col = blu[4] if x % 3 == 0 else blu[3]
                else:
                    col = blu[2]
            else:
                if abs(rdy) == 2:
                    col = blu[2] if rdy == -2 else blu[3]
                elif rdy == 0:
                    col = blu[5] if x % 2 == 0 else blu[4]
                elif rdy == -1:
                    col = blu[4]
                else:
                    col = blu[3]
            px(img, x, ry, col)

        # Sandy riverbank edge highlight
        bank_hi = crm[4] if shaded_panel else crm[6]
        px(img, x, ty + r_mid + 3, bank_hi)

    # Small river tributary branching on Panel 3
    for tx, ldy in [(36, 5), (37, 4), (38, 4), (39, 3)]:
        ty = 6 + panel_offset(tx)
        px(img, tx, ty + ldy, blu[3])
        px(img, tx, ty + ldy + 1, blu[4])

    # 5. Left red hardcover end board (x = 2..7, splayed forward-right to meet Panel 1)
    vline(img, 2, 4, 22, red[0])
    for x in range(3, 7):
        roff = x - 2  # 1..4
        ty = 3 + roff
        by = 23 + roff
        px(img, x, ty, red[0])
        px(img, x, ty + 1, red[5] if x <= 4 else red[4])
        px(img, x, ty + 2, red[4])
        for y in range(ty + 3, by):
            if y < ty + 7:
                col = red[4] if x <= 4 else red[3]
            elif y < by - 4:
                col = red[3]
            else:
                col = red[2]
            px(img, x, y, col)
        px(img, x, by, red[0])

    # Gold corner trim on left red board
    px(img, 4, 8, yel[4])
    px(img, 5, 9, yel[3])
    px(img, 4, 21, yel[3])
    px(img, 5, 22, yel[2])

    # Left red board thick front-right spine/fore-edge at x = 7
    px(img, 7, 8, red[0])
    px(img, 7, 9, red[4])
    vline(img, 7, 10, 26, red[2])
    px(img, 7, 11, red[3])
    px(img, 7, 12, red[3])
    px(img, 7, 27, red[0])

    # 6. Right red hardcover end board (x = 40..45, projecting forward-right from Panel 3)
    for x in range(40, 45):
        roff = x - 40  # 0..4
        ty = 2 + roff
        by = 22 + roff
        px(img, x, ty, red[0])
        px(img, x, ty + 1, red[4] if x < 43 else red[3])
        px(img, x, ty + 2, red[3])
        for y in range(ty + 3, by):
            if x == 40:
                col = red[1]
            elif x == 44:
                # Thick outer fore-edge of right red board
                col = red[3] if y < ty + 8 else red[2]
            else:
                col = red[2] if y < ty + 10 else red[1]
            px(img, x, y, col)
        px(img, x, by, red[0])

    # Gold accent & outer outline on right red board
    px(img, 42, 9, yel[3])
    px(img, 42, 20, yel[2])
    vline(img, 45, 7, 26, red[0])

    return img


def draw_open_book_seat():
    """32x32: Low stool shaped like an open book with sloping ivory seat halves and curled red cover feet."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    crm = RAMP["cream"]
    red = RAMP["red"]
    yel = RAMP["yellow"]
    ink = RAMP["ink"]

    # 1. Floor contact shadows under the two curled cover feet
    hline(img, 3, 10, 27, ink[0])
    hline(img, 2, 11, 28, ink[1])
    hline(img, 4, 9, 29, ink[1])

    hline(img, 21, 28, 27, ink[0])
    hline(img, 20, 29, 28, ink[1])
    hline(img, 22, 27, 29, ink[1])

    # 2. Back/side red cover wings visible along outer top-sides in 3/4 view
    # Left cover wing sloping from back (x=4,y=7) to front-left (x=2,y=15)
    left_wing = [
        (4, 7, 10),
        (3, 9, 14),
        (2, 12, 16),
    ]
    for wx, y1, y2 in left_wing:
        px(img, wx, y1, red[0])
        for y in range(y1 + 1, y2 + 1):
            px(img, wx, y, red[4] if wx == 3 else red[3])
    vline(img, 2, 13, 16, red[0])
    px(img, 3, 8, red[0])

    # Right cover wing sloping from back (x=27,y=7) to front-right (x=29,y=15)
    right_wing = [
        (27, 7, 10),
        (28, 9, 14),
        (29, 12, 16),
    ]
    for wx, y1, y2 in right_wing:
        px(img, wx, y1, red[0])
        for y in range(y1 + 1, y2 + 1):
            px(img, wx, y, red[3] if wx == 28 else red[2])
    vline(img, 29, 13, 16, red[0])
    px(img, 28, 8, red[0])

    # 3. Sloping ivory seat geometry (x = 5..26)
    # Left half: x=5..15, Right half: x=16..26
    back_y_left = [7, 6, 5, 5, 5, 5, 5, 6, 6, 7, 8]
    ftop_y_left = [15, 14, 13, 13, 13, 13, 14, 14, 15, 15, 16]
    fbot_y_left = [19, 19, 18, 18, 18, 18, 19, 19, 20, 20, 21]

    back_y = back_y_left + list(reversed(back_y_left))
    ftop_y = ftop_y_left + list(reversed(ftop_y_left))
    fbot_y = fbot_y_left + list(reversed(fbot_y_left))

    # 4. Under-seat red cover layer (arching under the ivory halves & spine)
    for idx, x in enumerate(range(5, 27)):
        fb = fbot_y[idx]
        is_spine = 14 <= x <= 17
        thick = 3 if is_spine else 2
        for dy in range(1, thick + 1):
            ry = fb + dy
            if x < 14:
                col = red[3] if dy == 1 else red[2]
            elif is_spine:
                col = red[2] if dy < thick else red[1]
            else:
                col = red[2] if dy == 1 else red[1]
            px(img, x, ry, col)
        px(img, x, fb + thick + 1, red[0])

    # 5. Thick red cover curling down at BOTH ends to form scroll feet
    # Left curled foot (x = 2..9, y = 15..26)
    left_foot_rows = {
        15: "..#54...",
        16: ".#543...",
        17: ".#543...",
        18: ".#4432..",
        19: ".#43321.",
        20: ".#43322#",
        21: ".#43212#",
        22: ".#43###1#",
        23: ".#43#431#",
        24: ".#332##1#",
        25: "..#3322#.",
        26: "...#####.",
    }
    sh_map = {
        "#": red[0],
        "1": red[1],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
    }
    for y, pat in left_foot_rows.items():
        for dx, ch in enumerate(pat):
            if ch != ".":
                px(img, 1 + dx, y, sh_map[ch])

    # Right curled foot (x = 22..29, y = 15..26), mirrored & shaded darker on right
    right_foot_rows = {
        15: "...34#..",
        16: "...234#.",
        17: "...233#.",
        18: "..2233#.",
        19: ".22233#.",
        20: "#22232#.",
        21: "#21222#.",
        22: "#2###22#.",
        23: "#233#21#.",
        24: "#2##121#.",
        25: ".#2221#..",
        26: ".#####...",
    }
    for y, pat in right_foot_rows.items():
        for dx, ch in enumerate(pat):
            if ch != ".":
                px(img, 30 - (len(pat) - dx), y, sh_map[ch])

    # Small gold cover-trim studs on outer red cover shoulders
    px(img, 3, 15, yel[4])
    px(img, 28, 15, yel[3])

    # 6. Two sloping ivory seat halves (top planes + thick page-block front faces)
    for idx, x in enumerate(range(5, 27)):
        by = back_y[idx]
        fty = ftop_y[idx]
        fby = fbot_y[idx]

        # Back outline of ivory seat
        px(img, x, by - 1, crm[0])

        # Sloping top seat surface (approx 40% of object height)
        for y in range(by, fty + 1):
            rel = (y - by) / max(1.0, float(fty - by))
            if x <= 14:
                # Left sloping seat half: warmly lit from top-left, dipping toward x=15
                if x <= 10:
                    col = crm[6] if rel < 0.45 else crm[5]
                    if x in (7, 8, 9) and y == fty:
                        col = crm[6]
                elif x <= 12:
                    col = crm[5] if rel < 0.7 else crm[4]
                else:
                    col = crm[4] if rel < 0.6 else crm[3]
            elif x == 15:
                # Center spine valley left side
                col = crm[2] if y < fty else crm[1]
            elif x == 16:
                # Center spine valley right side
                col = crm[3] if y < fty else crm[2]
            else:
                # Right sloping seat half: rises to rounded crest at x=20..22, shades right
                if x <= 18:
                    col = crm[4]
                elif x <= 21:
                    col = crm[6] if (rel < 0.35 and x in (19, 20)) else crm[5]
                elif x <= 24:
                    col = crm[4] if rel < 0.75 else crm[3]
                else:
                    col = crm[3]
            px(img, x, y, col)

        # Front thickness of ivory seat halves (stacked page striations)
        for y in range(fty + 1, fby + 1):
            dy = y - (fty + 1)
            if x in (15, 16):
                col = crm[1] if x == 15 else crm[2]
            elif x < 15:
                if dy == 0:
                    col = crm[5] if x <= 11 else crm[4]
                elif dy % 2 == 1:
                    col = crm[3] if x <= 12 else crm[2]
                else:
                    col = crm[4] if x <= 12 else crm[3]
            else:
                if dy == 0:
                    col = crm[4] if x <= 22 else crm[3]
                elif dy % 2 == 1:
                    col = crm[2] if x <= 23 else crm[1]
                else:
                    col = crm[3] if x <= 23 else crm[2]
            px(img, x, y, col)

        # Bottom crease separating ivory pages from thick red cover
        px(img, x, fby + 1, crm[0] if x in (5, 15, 16, 26) else red[0])

    # Crisp outer vertical outlines for the ivory page block edges
    vline(img, 4, 7, 19, crm[0])
    vline(img, 27, 7, 19, crm[0])
    # Restore front-left and front-right red cover overlap at y=15..19
    px(img, 4, 16, red[4])
    px(img, 4, 17, red[4])
    px(img, 4, 18, red[3])
    px(img, 4, 19, red[3])
    px(img, 27, 16, red[3])
    px(img, 27, 17, red[3])
    px(img, 27, 18, red[2])
    px(img, 27, 19, red[2])

    return img


def draw_rolltop_desk():
    """48x32: Honey-oak writing desk with half-raised curved slat cover, dark recess, and pulled-out thick drawer."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    oak = RAMP["cha"]
    drk = RAMP["darkwood"]
    yel = RAMP["yellow"]
    ink = RAMP["ink"]

    # 1. Soft opaque floor contact shadow (legs + forward-protruding pulled drawer)
    hline(img, 4, 10, 28, ink[0])
    hline(img, 3, 10, 29, ink[1])
    hline(img, 37, 43, 28, ink[0])
    hline(img, 37, 44, 29, ink[1])
    # Drawer projection shadow on floor
    hline(img, 10, 38, 29, ink[0])
    hline(img, 11, 37, 30, ink[1])

    # 2. Top flat shelf/hood of rolltop cabinet (y = 2..5)
    hline(img, 6, 41, 2, oak[0])
    px(img, 5, 3, oak[0])
    px(img, 42, 3, oak[0])
    hline(img, 6, 29, 3, oak[7])
    hline(img, 30, 41, 3, oak[6])

    px(img, 4, 4, oak[0])
    px(img, 43, 4, oak[0])
    hline(img, 5, 31, 4, oak[6])
    hline(img, 32, 40, 4, oak[5])
    hline(img, 41, 42, 4, oak[4])

    px(img, 4, 5, oak[0])
    px(img, 43, 5, oak[0])
    hline(img, 5, 24, 5, oak[7])
    hline(img, 25, 38, 5, oak[6])
    hline(img, 39, 41, 5, oak[5])
    px(img, 42, 5, oak[3])

    # 3. Curved side hood cheeks framing the tambour slats & dark recess (y = 6..17)
    for y in range(6, 18):
        # Left cheek (x = 4..7)
        px(img, 4, y, oak[0])
        px(img, 5, y, oak[7] if 10 <= y <= 14 else oak[6])
        px(img, 6, y, oak[6] if y >= 12 else oak[5])
        px(img, 7, y, oak[2] if y <= 12 else drk[0])

        # Right cheek (x = 40..43)
        px(img, 40, y, oak[2] if y <= 12 else oak[4])
        px(img, 41, y, oak[5] if y <= 12 else oak[4])
        px(img, 42, y, oak[3] if y <= 10 else oak[2])
        px(img, 43, y, oak[0])

    # 4. Half-raised curved tambour slat cover (x = 8..39, y = 6..12)
    slat_specs = [
        (6, "slat_top"),
        (7, "groove_hi"),
        (8, "slat_mid"),
        (9, "groove_lo"),
        (10, "slat_low"),
        (11, "rail"),
        (12, "lip"),
    ]
    for y, kind in slat_specs:
        for x in range(8, 40):
            track_edge = x in (8, 39)
            near_edge = x in (9, 38)
            left_lit = 11 <= x <= 24
            right_sh = x >= 31
            if kind == "slat_top":
                if track_edge:
                    col = oak[3]
                elif near_edge:
                    col = oak[5] if x == 9 else oak[4]
                elif left_lit:
                    col = oak[7]
                elif right_sh:
                    col = oak[5]
                else:
                    col = oak[6]
            elif kind == "groove_hi":
                col = oak[1] if track_edge else (oak[3] if x <= 27 else oak[2])
            elif kind == "slat_mid":
                if track_edge:
                    col = oak[2]
                elif left_lit:
                    col = oak[7] if 13 <= x <= 19 else oak[6]
                elif right_sh:
                    col = oak[4]
                else:
                    col = oak[5]
            elif kind == "groove_lo":
                col = oak[1] if (track_edge or right_sh) else oak[2]
            elif kind == "slat_low":
                if track_edge:
                    col = oak[2]
                elif left_lit:
                    col = oak[6] if 12 <= x <= 18 else oak[5]
                elif right_sh:
                    col = oak[3]
                else:
                    col = oak[4]
            elif kind == "rail":
                # Thicker bottom bar of the half-raised tambour cover
                if track_edge:
                    col = oak[2]
                elif x <= 26:
                    col = oak[6]
                elif right_sh:
                    col = oak[4]
                else:
                    col = oak[5]
            else:
                # Shadowed bottom lip of raised cover
                col = drk[0]
            px(img, x, y, col)

    # Two small brass tambour lift handles on the half-raised slat rail (y = 11)
    px(img, 15, 11, yel[5])
    px(img, 16, 11, yel[4])
    px(img, 17, 11, yel[2])
    px(img, 30, 11, yel[4])
    px(img, 31, 11, yel[3])
    px(img, 32, 11, yel[2])

    # 5. Dark writing recess beneath the half-raised slat cover (x = 8..39, y = 13..17)
    hline(img, 8, 39, 13, drk[0])
    for x in range(8, 40):
        # Back cubby/pigeonhole shadow row (y = 14)
        if x in (14, 20, 27, 33):
            px(img, x, 14, drk[2])
        else:
            px(img, x, 14, drk[1] if x < 35 else drk[0])

        # Recessed dark writing surface (y = 15..17)
        in_right_shadow = x >= 34 or (x >= 32 and True)
        px(img, x, 15, drk[1] if x >= 31 or x <= 9 else drk[2])
        px(img, x, 16, drk[1] if in_right_shadow else (drk[3] if 12 <= x <= 22 else drk[2]))
        px(img, x, 17, drk[2] if x >= 33 else (drk[4] if 11 <= x <= 24 else drk[3]))

    # 6. Main honey-oak desktop front bullnose rim (y = 18)
    px(img, 4, 18, oak[0])
    hline(img, 5, 22, 18, oak[7])
    hline(img, 23, 35, 18, oak[6])
    hline(img, 36, 41, 18, oak[5])
    px(img, 42, 18, oak[3])
    px(img, 43, 18, oak[0])

    # 7. Lower desk side pedestals / sturdy legs (y = 19..27)
    # Left leg (x = 5..9, y = 19..27)
    for y in range(19, 27):
        px(img, 5, y, oak[0])
        px(img, 6, y, oak[6] if y <= 21 else oak[5])
        px(img, 7, y, oak[5])
        px(img, 8, y, oak[4])
        px(img, 9, y, oak[2])
    hline(img, 5, 9, 27, oak[0])

    # Right leg (x = 38..42, y = 19..27), catching cast shadow from pulled drawer
    for y in range(19, 27):
        px(img, 38, y, oak[1])
        px(img, 39, y, oak[4] if y <= 21 else oak[3])
        px(img, 40, y, oak[3])
        px(img, 41, y, oak[2])
        px(img, 42, y, oak[0])
    hline(img, 38, 42, 27, oak[0])

    # 8. One thick drawer pulled forward beneath the writing surface (x = 10..37, y = 19..28)
    # Under-lip recess gap (y = 19)
    hline(img, 10, 37, 19, drk[0])

    # Exposed open drawer box sides & hollow dark drawer interior (y = 20..21)
    for y in (20, 21):
        px(img, 10, y, oak[0])
        px(img, 11, y, oak[6] if y == 20 else oak[5])
        px(img, 12, y, oak[6])
        for x in range(13, 35):
            if y == 20:
                px(img, x, y, drk[0] if x >= 30 else drk[1])
            else:
                px(img, x, y, drk[1] if x >= 29 else drk[2])
        px(img, 35, y, oak[5])
        px(img, 36, y, oak[2])
        px(img, 37, y, oak[0])

    # Thick pulled-out drawer front top bevel (y = 22)
    px(img, 10, 22, oak[0])
    hline(img, 11, 25, 22, oak[7])
    hline(img, 26, 35, 22, oak[6])
    px(img, 36, 22, oak[4])
    px(img, 37, 22, oak[0])

    # Thick honey-oak drawer front face (y = 23..27) + 3D right edge at x = 36
    for y in range(23, 28):
        px(img, 10, y, oak[0])
        for x in range(11, 36):
            if y == 23:
                col = oak[6] if x <= 26 else oak[5]
            elif y == 27:
                col = oak[3] if x <= 28 else oak[2]
            elif x == 11:
                col = oak[6]
            elif x == 35:
                col = oak[3]
            elif y == 24 and 13 <= x <= 33:
                col = oak[6] if x <= 24 else oak[5]
            elif y == 26 and 13 <= x <= 33:
                col = oak[4] if x <= 24 else oak[3]
            else:
                col = oak[5] if x <= 25 else oak[4]
            px(img, x, y, col)
        # Right thickness plane of the thick drawer front
        px(img, 36, y, oak[3] if y == 23 else oak[2])
        px(img, 37, y, oak[0])

    # Brass bail handle centered on the thick pulled-forward drawer front
    px(img, 21, 24, yel[3])
    px(img, 26, 24, yel[2])
    px(img, 21, 25, yel[4])
    px(img, 22, 25, yel[5])
    px(img, 23, 25, yel[4])
    px(img, 24, 25, yel[4])
    px(img, 25, 25, yel[3])
    px(img, 26, 25, yel[2])
    hline(img, 21, 26, 26, oak[2])

    # Bottom outline of pulled-out thick drawer (y = 28)
    hline(img, 10, 37, 28, oak[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-accordion-atlas", (48, 32), draw_accordion_atlas()),
        ("fa-library-open-book-seat", (32, 32), draw_open_book_seat()),
        ("fa-library-rolltop-desk", (48, 32), draw_rolltop_desk()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()