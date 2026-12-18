import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}

def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)

def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)

def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, col)

def draw_ellipse_filled(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / (rx + 0.25)
            dy = (y - cy) / (ry + 0.25)
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, col)

def verify_and_save(img, out_path):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y}) in {out_path}")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y}) in {out_path}")
    img.save(out_path, "PNG")


def make_flask_draining_tree():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tc = PAL["brick"]     # Terracotta ramp (0..6)
    gr = PAL["green"]     # Green flask glass (0..5)
    gl = PAL["glass"]     # Cool aqua reflections
    sh = PAL["pavement"]  # Contact shadow

    # 1. Soft contact shadow under the disk foot
    draw_ellipse_filled(img, 15.5, 27.5, 10.5, 3.2, sh[0])
    draw_ellipse_filled(img, 15.5, 27.0, 9.5, 2.5, sh[1])

    # 2. Terracotta disk foot (3/4 top-down ellipse with front thickness)
    # Front rim / depth of disk
    for y in range(25, 29):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.5
            dy = (y - 25.0) / 3.2
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + ((y - 24.0) / 3.2) ** 2 > 1.0 or y >= 26:
                    col = tc[0] if (y == 28 or x in (6, 25)) else (tc[2] if x < 14 else (tc[1] if x > 19 else tc[3]))
                    px(img, x, y, col)

    # Top plane of disk foot (y = 21..26)
    for y in range(21, 27):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.5
            dy = (y - 23.5) / 2.8
            if dx * dx + dy * dy <= 1.0:
                is_edge = ((x - 15.5) / 8.5) ** 2 + ((y - 23.5) / 2.0) ** 2 > 1.0
                if is_edge:
                    col = tc[0] if y >= 25 or x >= 24 or x <= 7 else tc[2]
                else:
                    if x < 13 and y < 24:
                        col = tc[5]
                    elif x < 17 and y < 25:
                        col = tc[4]
                    else:
                        col = tc[3]
                px(img, x, y, col)

    # Water droplets / damp ring on terracotta saucer under flasks
    px(img, 9, 23, gl[2])
    px(img, 10, 24, gl[3])
    px(img, 21, 24, gl[2])
    px(img, 15, 25, gl[3])

    # Molded collar at base of central column
    for y in range(21, 25):
        for x in range(12, 20):
            dx = (x - 15.5) / 3.8
            dy = (y - 22.8) / 1.6
            if dx * dx + dy * dy <= 1.0:
                if x in (12, 19) or y == 24:
                    px(img, x, y, tc[0])
                elif x < 15:
                    px(img, x, y, tc[5])
                elif x == 15:
                    px(img, x, y, tc[4])
                else:
                    px(img, x, y, tc[2])

    # 3. Central terracotta column (x = 13..18, y = 5..22)
    for y in range(5, 23):
        px(img, 13, y, tc[0])
        px(img, 14, y, tc[5] if y % 5 != 0 else tc[6])
        px(img, 15, y, tc[4])
        px(img, 16, y, tc[3])
        px(img, 17, y, tc[2])
        px(img, 18, y, tc[0])
        # Turned decorative terracotta rings on column
        if y in (10, 16):
            px(img, 12, y, tc[0])
            px(img, 13, y, tc[5])
            px(img, 14, y, tc[6])
            px(img, 15, y, tc[5])
            px(img, 16, y, tc[3])
            px(img, 17, y, tc[2])
            px(img, 18, y, tc[1])
            px(img, 19, y, tc[0])

    # Column rounded top cap / finial (3/4 top plane visible at y=3..6)
    hline(img, 14, 17, 2, tc[0])
    hline(img, 13, 18, 3, tc[0])
    px(img, 14, 3, tc[6])
    px(img, 15, 3, tc[5])
    px(img, 16, 3, tc[4])
    px(img, 17, 3, tc[3])
    hline(img, 13, 18, 4, tc[0])
    px(img, 14, 4, tc[5])
    px(img, 15, 4, tc[4])
    px(img, 16, 4, tc[3])
    px(img, 17, 4, tc[2])

    # 4. Three thick terracotta pegs branching out
    # Left peg (branches up-left from y=14..16 to x=7, y=10)
    left_peg_pts = [(13, 15), (12, 14), (11, 13), (10, 13), (9, 12), (8, 11)]
    for bx, by in left_peg_pts:
        px(img, bx, by - 1, tc[0])
        px(img, bx, by, tc[5])
        px(img, bx, by + 1, tc[3])
        px(img, bx, by + 2, tc[0])

    # Right peg (branches up-right from y=13..15 to x=24, y=9)
    right_peg_pts = [(18, 14), (19, 13), (20, 12), (21, 12), (22, 11), (23, 10)]
    for bx, by in right_peg_pts:
        px(img, bx, by - 1, tc[0])
        px(img, bx, by, tc[4])
        px(img, bx, by + 1, tc[2])
        px(img, bx, by + 2, tc[0])

    # Center-front peg (branches forward/up at x=15..16, y=17..19)
    rect(img, 14, 16, 17, 19, tc[0])
    px(img, 15, 16, tc[5])
    px(img, 16, 16, tc[4])
    px(img, 15, 17, tc[6])
    px(img, 16, 17, tc[4])
    px(img, 15, 18, tc[3])
    px(img, 16, 18, tc[2])

    # Helper to draw an inverted pear-shaped green glass flask (bulb on top, narrow neck pointing down)
    def draw_inverted_flask(cx, top_y, peg_tip_x, peg_tip_y):
        # Inverted pear profile:
        # dy from top_y:
        # 0: cap outline (4px)
        # 1..2: rounded top dome (3/4 top plane of inverted flask base, 6-8px)
        # 3..5: widest pear belly (10px)
        # 6..7: tapering shoulder (8px -> 6px)
        # 8..10: narrow neck pointing straight down (4px)
        # 11: flared lip ring at bottom (4-6px)
        widths = [2, 3, 4, 5, 5, 5, 4, 3, 2, 2, 2, 2]
        for dy, half_w in enumerate(widths):
            y = top_y + dy
            x1 = cx - half_w
            x2 = cx + half_w - 1
            for x in range(x1, x2 + 1):
                # Outline conditions
                is_top = (dy == 0)
                is_bot = (dy == len(widths) - 1)
                is_left = (x == x1)
                is_right = (x == x2)
                # Also check if width stepped down/up from adjacent row
                prev_w = widths[dy - 1] if dy > 0 else 0
                next_w = widths[dy + 1] if dy < len(widths) - 1 else 0
                is_step_out = (x < cx - prev_w or x >= cx + prev_w) or (x < cx - next_w or x >= cx + next_w)

                if is_top or is_bot or is_left or is_right or (is_step_out and dy in (1, 6, 7)):
                    # Dark green outline
                    px(img, x, y, gr[0])
                else:
                    # Interior shading: 3/4 top-down dome + translucent glass core
                    rel_x = x - cx
                    if dy <= 2:
                        # Top plane of inverted round bottom catches top-left light
                        col = gr[5] if rel_x <= -1 else (gr[4] if rel_x <= 1 else gr[3])
                    elif dy <= 5:
                        # Wide pear belly
                        if rel_x in (-3, -2) and dy in (3, 4):
                            col = gr[5]  # Specular highlight
                        elif rel_x < 0:
                            col = gr[4]
                        elif rel_x == 0:
                            col = gr[3]
                        elif rel_x == 1:
                            col = gr[2]
                        else:
                            col = gr[1]
                    elif dy <= 7:
                        # Tapered cone
                        col = gr[4] if rel_x < 0 else (gr[2] if rel_x == 0 else gr[1])
                    else:
                        # Narrow neck pointing down
                        col = gr[4] if rel_x < 0 else gr[2]
                    px(img, x, y, col)

        # Internal terracotta peg visible through translucent green glass
        px(img, peg_tip_x, peg_tip_y, tc[4])
        px(img, peg_tip_x, peg_tip_y + 1, tc[3])
        px(img, peg_tip_x, peg_tip_y + 2, tc[2])

        # Bright glass rim highlight at the bottom mouth (pointing down)
        bot_y = top_y + len(widths) - 1
        px(img, cx - 1, bot_y - 1, gr[5])
        px(img, cx, bot_y - 1, gr[3])
        # Water drop hanging from the downward neck
        px(img, cx - 1, bot_y + 1, gl[5])

    # Draw Left Flask (centered around cx=7, top_y=4 -> neck down to y=15)
    draw_inverted_flask(7, 4, 7, 9)

    # Draw Right Flask (centered around cx=25, top_y=3 -> neck down to y=14)
    draw_inverted_flask(25, 3, 24, 8)

    # Draw Front-Center Flask (centered around cx=16, top_y=8 -> neck down to y=19)
    draw_inverted_flask(16, 8, 15, 13)

    return img


def make_lye_hopper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PAL["wood"]      # Oak hopper planks & frame (0..6)
    dw = PAL["darkwood"]  # Deep recesses / shadow wood (0..5)
    ash = PAL["stone"]    # Pale wood ash heap (0..6)
    wt = PAL["white"]     # Brightest pale ash highlights
    cl = PAL["brick"]     # Clay catch bowl (0..6)
    lye = PAL["amber" if "amber" in PAL else "orange"]  # Lye liquid in catch bowl
    sh = PAL["pavement"]  # Contact shadow

    # 1. Ground contact shadow under legs and clay catch bowl
    draw_ellipse_filled(img, 15.5, 28.5, 12.5, 2.5, sh[0])
    draw_ellipse_filled(img, 15.5, 28.0, 9.5, 1.8, sh[1])

    # 2. Back splayed legs (visible behind hopper & bowl)
    # Back-left leg
    for i in range(6):
        lx = 8 - i // 2
        ly = 18 + i
        px(img, lx - 1, ly, dw[0])
        px(img, lx, ly, wd[2])
        px(img, lx + 1, ly, dw[0])
    # Back-right leg
    for i in range(6):
        rx = 23 + i // 2
        ry = 18 + i
        px(img, rx - 1, ry, dw[0])
        px(img, rx, ry, wd[1])
        px(img, rx + 1, ry, dw[0])

    # Horizontal cross-brace beams holding the hopper at y=17..18
    rect(img, 5, 17, 26, 18, wd[0])
    hline(img, 6, 25, 17, wd[4])
    hline(img, 6, 25, 18, wd[2])

    # 3. Clay catch bowl directly beneath the narrow bottom (x=10..21, y=22..29)
    # Bowl body (3/4 rounded terracotta pot)
    for y in range(23, 30):
        half_w = 6 if y in (24, 25, 26, 27) else (5 if y in (23, 28) else 4)
        x1, x2 = 16 - half_w, 15 + half_w
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 29:
                px(img, x, y, cl[0])
            else:
                if x < 14:
                    col = cl[5] if y < 27 else cl[4]
                elif x < 17:
                    col = cl[4] if y < 27 else cl[3]
                elif x < 19:
                    col = cl[3] if y < 27 else cl[2]
                else:
                    col = cl[1]
                px(img, x, y, col)

    # Bowl open top rim & caustic brown-gold lye liquid inside (y=22..24)
    for y in range(22, 25):
        half_w = 5 if y == 23 else 4
        x1, x2 = 16 - half_w, 15 + half_w
        for x in range(x1, x2 + 1):
            if y == 22 or x in (x1, x2):
                px(img, x, y, cl[0] if y == 22 else cl[5])
            elif y == 24:
                px(img, x, y, cl[5] if x < 16 else cl[3])
            else:
                # Lye liquid surface inside bowl
                px(img, x, y, lye[4] if x in (13, 14) else (lye[3] if x < 18 else lye[2]))

    # 4. V-shaped oak hopper body
    # Top opening spans x=4..27, y=3..10 (3/4 top-down rectangular rim + ash heap)
    # Front V-sloped face tapers from x=4..27 at y=9 down to narrow bottom trough x=13..18 at y=20
    for y in range(9, 21):
        t = (y - 9) / 11.0  # 0.0 at top rim, 1.0 at narrow bottom
        x_left = int(round(4 + t * 8.5))
        x_right = int(round(27 - t * 8.5))
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or y == 20:
                px(img, x, y, wd[0])
            elif x == x_left + 1:
                # Left heavy oak corner timber sloping down-inward
                px(img, x, y, wd[5])
            elif x == x_right - 1:
                # Right heavy oak corner timber sloping down-inward
                px(img, x, y, wd[2])
            else:
                # Sloped oak board slats with vertical/diagonal plank seams
                rel = (x - x_left) / max(1, (x_right - x_left))
                # Plank seam lines converging subtly toward bottom
                plank_idx = int(rel * 5)
                is_seam = (int(rel * 20) % 4 == 0)
                if is_seam:
                    col = wd[1] if rel > 0.5 else wd[2]
                else:
                    if rel < 0.35:
                        col = wd[5] if y < 15 else wd[4]
                    elif rel < 0.7:
                        col = wd[4] if y < 16 else wd[3]
                    else:
                        col = wd[3] if y < 14 else wd[2]
                px(img, x, y, col)

    # Bottom wooden discharge trough / spout poking out at y=20..21 (x=13..18)
    rect(img, 12, 19, 19, 21, wd[0])
    hline(img, 13, 18, 19, wd[5])
    hline(img, 13, 15, 20, wd[4])
    hline(img, 16, 18, 20, wd[2])
    # Drips of golden-brown lye trickling from spout into clay catch bowl
    px(img, 15, 21, lye[4])
    px(img, 16, 21, lye[2])
    px(img, 15, 22, lye[5])

    # 5. Top open rectangular wooden frame of the hopper (3/4 perspective: back edge y=3, front edge y=9)
    # Outer back rim (y=3..4, x=6..25)
    hline(img, 6, 25, 3, wd[0])
    hline(img, 6, 25, 4, wd[5])
    # Slanted side rims connecting back (x=6..25, y=3) to front (x=3..28, y=9)
    for dy in range(0, 7):
        y = 3 + dy
        lx = 6 - dy // 2
        rx = 25 + dy // 2
        px(img, lx - 1, y, wd[0])
        px(img, lx, y, wd[6] if dy < 4 else wd[5])
        px(img, lx + 1, y, wd[3])
        px(img, rx - 1, y, wd[2])
        px(img, rx, y, wd[4])
        px(img, rx + 1, y, wd[0])

    # 6. Pale ash heaped inside the open top (mounded above and within y=2..9, x=6..25)
    for y in range(2, 10):
        # Mound dome profile
        if y == 2:
            ax1, ax2 = 11, 20
        elif y == 3:
            ax1, ax2 = 9, 22
        elif y == 4:
            ax1, ax2 = 7, 24
        elif y in (5, 6, 7):
            ax1, ax2 = 6, 25
        elif y == 8:
            ax1, ax2 = 5, 26
        else:
            ax1, ax2 = 5, 26

        for x in range(ax1, ax2 + 1):
            # Outline top of ash mound where it rises above the back wooden rim
            if y == 2 or (y == 3 and x in (9, 10, 21, 22)):
                px(img, x, y, ash[1])
                continue
            # Shade the heaped pale ash mound with top-left light and powdery texture
            dx = (x - 14.0) / 10.0
            dy = (y - 5.0) / 4.0
            dist = dx * dx + dy * dy
            if x < 15 and y <= 6 and dist < 0.45:
                col = wt[6] if (x + y) % 3 != 0 else ash[6]
            elif x < 18 and y <= 7 and dist < 0.85:
                col = ash[6] if (x * 3 + y) % 4 != 0 else ash[5]
            elif x < 21 and y <= 8:
                col = ash[5] if (x + y) % 2 == 0 else ash[4]
            else:
                col = ash[3] if x > 22 or y == 9 else ash[4]
            # Add subtle ash grain clumps
            if (x, y) in ((12, 4), (14, 5), (10, 6)):
                col = wt[6]
            elif (x, y) in ((17, 6), (20, 7), (15, 8), (22, 6)):
                col = ash[2]
            px(img, x, y, col)

    # Front wooden lip of the hopper top plane (y=9..10, x=3..28) overlapping front of ash heap
    hline(img, 4, 27, 9, wd[0])
    hline(img, 4, 16, 10, wd[6])
    hline(img, 17, 27, 10, wd[5])
    hline(img, 4, 27, 11, wd[0])

    # 7. Front splayed oak legs (bolted to the side frame at y=11 down to y=28)
    # Front-left splayed leg: from x=6, y=11 down-left to x=2, y=28
    for dy in range(18):
        y = 11 + dy
        lx = int(round(6 - dy * 0.24))
        px(img, lx - 1, y, wd[0])
        px(img, lx, y, wd[6] if dy < 10 else wd[5])
        px(img, lx + 1, y, wd[4] if dy < 12 else wd[3])
        px(img, lx + 2, y, wd[0])
    hline(img, 1, 4, 28, wd[0])

    # Front-right splayed leg: from x=25, y=11 down-right to x=29, y=28
    for dy in range(18):
        y = 11 + dy
        rx = int(round(25 + dy * 0.24))
        px(img, rx - 2, y, wd[0])
        px(img, rx - 1, y, wd[4] if dy < 10 else wd[3])
        px(img, rx, y, wd[2])
        px(img, rx + 1, y, wd[0])
    hline(img, 27, 30, 28, wd[0])

    return img


def make_pumice_sponge():
    # 32x16 px: A pale peach lump of pumice sits on its sawn flat base,
    # with three thumb-sized black cavities breaking up its domed top and blunt front face.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    pm = PAL["kinari"]    # Pale peach-cream pumice ramp (0..5)
    ak = PAL["aka"]       # Warm peach-terracotta accents (4..7)
    cv = PAL["ink"]       # Deep black-violet cavities (0..2)
    sh = PAL["pavement"]  # Contact shadow

    # 1. Flat contact shadow directly beneath the sawn flat base (y=14..15)
    hline(img, 4, 28, 14, sh[0])
    hline(img, 6, 26, 15, sh[1])

    # 2. Pumice lump silhouette:
    # Sawn flat horizontal base at y=13 (x=4..27)
    # Blunt steep front face from y=8..13
    # Domed top surface visible in 3/4 view from y=2..8
    row_spans = {
        2: (10, 21),
        3: (7, 24),
        4: (6, 26),
        5: (5, 27),
        6: (4, 27),
        7: (4, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (4, 28),
        12: (4, 27),
        13: (4, 27),
    }

    for y, (x1, x2) in row_spans.items():
        for x in range(x1, x2 + 1):
            # Outer outline check
            prev_span = row_spans.get(y - 1, (99, -99))
            next_span = row_spans.get(y + 1, (99, -99))
            is_top_edge = (y == 2) or (x < prev_span[0] or x > prev_span[1])
            is_bot_edge = (y == 13) or (x < next_span[0] or x > next_span[1])
            is_side_edge = (x == x1 or x == x2)

            if is_top_edge or is_bot_edge or is_side_edge:
                # Darkest shade of kinari/aka ramp for outline
                col = pm[0] if (y >= 11 or x >= 25) else (pm[1] if y <= 4 and x < 18 else pm[0])
                px(img, x, y, col)
            else:
                # 3/4 top-down lighting:
                # Top domed plane: y=3..7
                # Blunt front face transition ridge: y=8
                # Blunt front face down to sawn flat base: y=9..12
                if y <= 7:
                    # Domed top plane (lit from top-left)
                    if x < 14 and y <= 5:
                        col = pm[5]
                    elif x < 20 and y <= 6:
                        col = pm[4] if (x + y) % 4 != 0 else ak[7]
                    elif x < 24:
                        col = pm[3] if (x + y) % 3 != 0 else ak[6]
                    else:
                        col = pm[2]
                elif y == 8:
                    # Ridge between domed top and blunt front face (highlighted brow)
                    if x < 16:
                        col = pm[5]
                    elif x < 22:
                        col = pm[4]
                    else:
                        col = pm[2]
                else:
                    # Blunt front face (y=9..12) sitting on sawn flat base
                    if y == 12:
                        # Sharp bevel above sawn flat bottom
                        col = pm[1] if x > 16 else pm[2]
                    elif x < 11:
                        col = pm[3] if (x + y) % 3 != 0 else ak[6]
                    elif x < 20:
                        col = pm[2] if (x * 2 + y) % 4 != 0 else pm[3]
                    else:
                        col = pm[1] if (x + y) % 2 == 0 else pm[2]

                # Porous pumice micro-pitting across the sponge
                if (x * 7 + y * 13) % 11 == 0 and 5 < x < 25 and 3 < y < 12:
                    col = pm[1] if y >= 8 else pm[2]
                elif (x * 5 + y * 3) % 13 == 0 and 6 < x < 18 and 3 < y < 8:
                    col = pm[5]

                px(img, x, y, col)

    # Emphasize the crisp horizontal sawn flat base at y=12..13
    hline(img, 5, 16, 12, pm[2])
    hline(img, 17, 26, 12, pm[1])
    hline(img, 4, 27, 13, pm[0])

    # 3. Three thumb-sized black cavities breaking up the domed top and blunt front face
    def draw_cavity(cx, cy, rx, ry):
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                dx = (x - cx) / (rx + 0.2)
                dy = (y - cy) / (ry + 0.2)
                d2 = dx * dx + dy * dy
                if d2 <= 0.85:
                    # Deep black-purple interior of thumb-sized cavity (palette-locked ink[0] / ink[1])
                    if dx < 0 and dy < 0:
                        px(img, x, y, cv[0])  # Cast shadow inside upper-left wall
                    elif dx > 0.2 or dy > 0.2:
                        px(img, x, y, cv[1])  # Faint bounce inside lower-right of deep pore
                    else:
                        px(img, x, y, cv[0])
                elif d2 <= 1.35:
                    # Rim bevel around the cavity
                    if dy < 0 or dx < 0:
                        # Upper-left rim is in shadow (recessed edge)
                        px(img, x, y, pm[1] if y < 8 else pm[0])
                    else:
                        # Bottom-right lip catches direct top-left light
                        px(img, x, y, pm[5] if y <= 8 else pm[4])

    # Cavity 1: Thumb-sized cavity on the left-top dome (cx=9, cy=5, rx=2, ry=1)
    draw_cavity(9, 5, 2, 1)

    # Cavity 2: Thumb-sized cavity breaking the brow between domed top and blunt front face (cx=16, cy=8, rx=2, ry=2)
    draw_cavity(16, 8, 2, 2)

    # Cavity 3: Thumb-sized cavity on the right dome / upper front flank (cx=22, cy=6, rx=2, ry=1)
    draw_cavity(22, 6, 2, 1)

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = Path(".")
    else:
        out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-flask-draining-tree": make_flask_draining_tree(),
        "fa-lye-hopper": make_lye_hopper(),
        "fa-pumice-sponge": make_pumice_sponge(),
    }

    for sprite_id, img in sprites.items():
        verify_and_save(img, out_dir / f"{sprite_id}.png")


if __name__ == "__main__":
    main()