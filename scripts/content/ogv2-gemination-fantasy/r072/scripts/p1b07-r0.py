import sys
import os
import math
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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img, x1, x2, y, c):
    if 0 <= y < img.height:
        for x in range(max(0, x1), min(img.width, x2 + 1)):
            img.putpixel((x, y), c)


def vline(img, x, y1, y2, c):
    if 0 <= x < img.width:
        for y in range(max(0, y1), min(img.height, y2 + 1)):
            img.putpixel((x, y), c)


def fill_ellipse(img, cx, cy, rx, ry, c):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, c)


def fill_half_ellipse(img, cx, cy, rx, ry, side, c):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if side == "left" and x > cx:
                continue
            if side == "right" and x < cx:
                continue
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, c)


def validate_and_save(img, path):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}) in {path}")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette in {path}")
    img.save(path, "PNG")


def draw_hatbox_index():
    """
    fa-library-hatbox-index (32x32):
    Low round hatbox case opened flat into two side-by-side semicircles resting on the surface.
    Left semicircle: cream index cards standing in broad radial rows.
    Right semicircle: empty blue-lined lid lying open next to it.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ch = PAL["cha"]
    cr = PAL["cream"]
    bl = PAL["blue"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    rd = PAL["red"]
    yl = PAL["yellow"]

    # Soft opaque contact shadow under both flat halves
    fill_half_ellipse(img, 15, 20, 13.5, 9.2, "left", pv[0])
    fill_half_ellipse(img, 16, 20, 13.5, 9.2, "right", pv[0])
    hline(img, 4, 27, 29, pv[1])

    # --- RIGHT SEMICIRCLE: Blue-lined empty lid lying flat (front wall y +5px depth) ---
    # Front wall extrusion of right semicircle (curved outer wall + flat inner hinge wall)
    for dy in range(5, 0, -1):
        for y in range(8, 26):
            for x in range(16, 31):
                dx_norm = (x - 16) / 13.0
                dy_norm = (y - 16.5) / 8.5
                dist2 = dx_norm * dx_norm + dy_norm * dy_norm
                if dist2 <= 1.0:
                    # Shade right curve darker toward bottom-right
                    if dist2 > 0.84 or dy == 5:
                        col = ch[0]
                    elif x > 25 or y > 21:
                        col = ch[2]
                    elif x > 21 or y > 18:
                        col = ch[3]
                    else:
                        col = ch[4]
                    put(img, x, y + dy, col)

    # Top rim of right lid semicircle
    for y in range(7, 26):
        for x in range(16, 31):
            dx_norm = (x - 16) / 13.0
            dy_norm = (y - 16.5) / 8.5
            dist2 = dx_norm * dx_norm + dy_norm * dy_norm
            if dist2 <= 1.0:
                if dist2 > 0.83 or x == 16:
                    put(img, x, y, ch[0])
                elif dist2 > 0.68:
                    # Tan leather rim top
                    put(img, x, y, ch[6] if (x + y < 38) else ch[4])
                else:
                    # Recessed blue fabric lining inside lid
                    # Inner shadow just below top rim (light from top-left)
                    in_dx = (x - 16) / 10.6
                    in_dy = (y - 16.5) / 6.8
                    if y <= 11 or x == 17:
                        put(img, x, y, bl[1])
                    elif y <= 13 or x == 18:
                        put(img, x, y, bl[2])
                    elif in_dx * in_dx + in_dy * in_dy > 0.78 and x > 23:
                        put(img, x, y, bl[2])
                    elif x < 23 and y > 17:
                        put(img, x, y, bl[4])
                    else:
                        put(img, x, y, bl[3])

    # Subtle quilted stitch/ribbon detail on empty blue lining
    put(img, 20, 16, bl[5])
    put(img, 21, 17, bl[5])
    put(img, 22, 17, bl[4])
    put(img, 19, 19, bl[4])
    put(img, 23, 14, bl[1])
    # Brass clasp on right outer rim front
    put(img, 25, 24, yl[1])
    put(img, 25, 25, yl[4])
    put(img, 26, 25, yl[2])

    # --- LEFT SEMICIRCLE: Base case half with radial rows of standing cream index cards ---
    # Front wall extrusion of left semicircle
    for dy in range(5, 0, -1):
        for y in range(8, 26):
            for x in range(2, 16):
                dx_norm = (15 - x) / 13.0
                dy_norm = (y - 16.5) / 8.5
                dist2 = dx_norm * dx_norm + dy_norm * dy_norm
                if dist2 <= 1.0:
                    if dist2 > 0.84 or dy == 5:
                        col = ch[0]
                    elif y > 22:
                        col = ch[2]
                    elif x < 7 and y < 19:
                        col = ch[5]
                    else:
                        col = ch[3]
                    put(img, x, y + dy, col)

    # Decorative stitched band on front leather wall (both halves)
    for x in range(5, 14):
        if img.getpixel((x, 26))[3] == 255 and img.getpixel((x, 27))[3] == 255:
            put(img, x, 26, ch[5] if x < 10 else ch[4])
    for x in range(18, 27):
        if img.getpixel((x, 26))[3] == 255 and img.getpixel((x, 27))[3] == 255:
            put(img, x, 26, ch[4] if x < 23 else ch[2])

    # Top rim & blue interior well of left semicircle
    for y in range(7, 26):
        for x in range(2, 16):
            dx_norm = (15 - x) / 13.0
            dy_norm = (y - 16.5) / 8.5
            dist2 = dx_norm * dx_norm + dy_norm * dy_norm
            if dist2 <= 1.0:
                if dist2 > 0.83 or x == 15:
                    put(img, x, y, ch[0])
                elif dist2 > 0.68:
                    put(img, x, y, ch[6] if (x + y < 32) else ch[5])
                else:
                    put(img, x, y, bl[1])

    # Central hinge strap / brass hinge hardware joining x=15 and x=16
    vline(img, 15, 8, 28, ch[0])
    vline(img, 16, 8, 28, ch[0])
    for hy in (11, 21):
        put(img, 15, hy, st[4])
        put(img, 16, hy, st[3])
        put(img, 15, hy + 1, st[2])
        put(img, 16, hy + 1, st[1])

    # Standing cream index cards arranged in 4 broad radial rows fanning from center hinge (15, 16)
    # Drawn back-to-front (top-most radial row first, bottom-most front radial row last)
    # Each card stands up 3-4 px above the case plane, showing cream top edge + front card face + tab.
    radial_rows = [
        # Row 1: upper radial fan (angled up-left)
        [(13, 11, 10, 9), (12, 12, 8, 10), (11, 13, 6, 11)],
        # Row 2: upper-mid radial fan (angled slightly up-left)
        [(13, 14, 7, 13), (13, 15, 6, 14), (12, 15, 5, 15)],
        # Row 3: lower-mid radial fan (nearly horizontal / slightly down-left)
        [(13, 17, 6, 17), (13, 18, 5, 18), (12, 19, 6, 19)],
        # Row 4: front lower radial fan (angled down-left)
        [(13, 20, 8, 21), (13, 21, 9, 22), (14, 21, 10, 23)],
    ]

    tab_colors = [rd[3], yl[3], bl[4], rd[4]]

    for r_idx, cards in enumerate(radial_rows):
        for c_idx, (x_in, y_in, x_out, y_out) in enumerate(cards):
            steps = max(abs(x_in - x_out), abs(y_in - y_out), 1)
            for s in range(steps + 1):
                t = s / steps
                cx = int(round(x_in + (x_out - x_in) * t))
                cy = int(round(y_in + (y_out - y_in) * t))
                # Card stands 4 px tall (cy-4 to cy)
                # Dark card base / slot shadow
                put(img, cx, cy, cr[1])
                # Card front face (shaded slightly darker on lower pixels)
                put(img, cx, cy - 1, cr[3] if c_idx < 2 else cr[4])
                put(img, cx, cy - 2, cr[4] if c_idx < 2 else cr[5])
                # Bright top edge of standing cream card
                top_col = cr[6] if (c_idx == len(cards) - 1) else cr[5]
                put(img, cx, cy - 3, top_col)
                # Dark cream outline around outer ends of radial card packet
                if s == 0 or s == steps:
                    put(img, cx, cy - 3, cr[0])
                    put(img, cx, cy - 2, cr[0])
                    put(img, cx, cy - 1, cr[0])

            # Colored index divider tab sticking up 1 px on the front card of each radial row
            if c_idx == len(cards) - 1:
                tx = int(round((x_in + x_out) * 0.5))
                ty = int(round((y_in + y_out) * 0.5)) - 4
                put(img, tx, ty, tab_colors[r_idx])
                put(img, tx - 1, ty, cr[0])
                put(img, tx + 1, ty, cr[0])
                # Tiny ruled ink/text specks on front face of visible card
                put(img, tx, ty + 2, cr[2])
                if tx - 1 > 5:
                    put(img, tx - 1, ty + 2, cr[2])

    # Brass clasp on left front rim to mirror right lid clasp
    put(img, 6, 24, yl[1])
    put(img, 6, 25, yl[4])
    put(img, 5, 25, yl[2])

    return img


def draw_twin_slope_lectern():
    """
    fa-library-twin-slope-lectern (32x48):
    Two sloped oak reading boards meeting back-to-back at a top ridge over a forked oak foot.
    Near slope: open red volume showing two cream pages + red binding/cover edges.
    Far slope: blue book cover projecting visibly over the far upper edge.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    wd = PAL["wood"]
    cd = PAL["cedar"]
    rd = PAL["red"]
    bl = PAL["blue"]
    cr = PAL["cream"]
    pv = PAL["pavement"]
    yl = PAL["yellow"]

    # --- 1. CONTACT SHADOW ON FLOOR ---
    fill_ellipse(img, 16, 44, 12.5, 2.6, pv[0])
    hline(img, 6, 25, 46, pv[1])

    # --- 2. FORKED OAK FOOT & CENTRAL PEDESTAL POST ---
    # Forked oak foot: inverted-Y / double-pronged trestle legs splaying left & right with front/back toes
    # Back-left and back-right foot prongs (slightly higher/darker)
    d.polygon([(13, 36), (6, 40), (6, 42), (13, 39)], fill=wd[2])
    d.polygon([(18, 36), (25, 40), (25, 42), (18, 39)], fill=wd[1])
    hline(img, 6, 12, 39, wd[0])
    hline(img, 19, 25, 39, wd[0])

    # Front-left splayed oak prong (lit on top plane, medium front face)
    left_fork_top = [(14, 35), (5, 41), (8, 42), (15, 37)]
    d.polygon(left_fork_top, fill=wd[5])
    # Front vertical thickness of left prong
    for x in range(5, 15):
        # interpolate bottom y
        y_top = 42 if x <= 8 else int(round(42 - (x - 8) * 5 / 7))
        put(img, x, y_top, wd[4] if x < 10 else wd[3])
        put(img, x, y_top + 1, wd[3] if x < 10 else wd[2])
        put(img, x, y_top + 2, wd[0])
    vline(img, 4, 41, 43, wd[0])
    hline(img, 5, 8, 40, wd[0])
    for x in range(6, 14):
        y_u = int(round(40 - (x - 6) * 5 / 8))
        put(img, x, y_u, wd[0])

    # Front-right splayed oak prong (shaded right side)
    right_fork_top = [(17, 35), (26, 41), (23, 42), (16, 37)]
    d.polygon(right_fork_top, fill=wd[4])
    for x in range(17, 27):
        y_top = 42 if x >= 23 else int(round(37 + (x - 16) * 5 / 7))
        put(img, x, y_top, wd[3] if x < 22 else wd[2])
        put(img, x, y_top + 1, wd[2] if x < 22 else wd[1])
        put(img, x, y_top + 2, wd[0])
    vline(img, 27, 41, 43, wd[0])
    for x in range(18, 26):
        y_u = int(round(35 + (x - 18) * 5 / 8))
        put(img, x, y_u, wd[0])

    # Forked arch cutout under center between the two front prongs (y=38..42, x=13..18)
    hline(img, 14, 17, 38, wd[1])
    put(img, 13, 39, wd[0])
    put(img, 18, 39, wd[0])
    # Highlight along left fork ridge
    put(img, 7, 41, wd[6])
    put(img, 8, 40, wd[6])
    put(img, 9, 40, wd[6])
    put(img, 10, 39, wd[5])

    # Central vertical oak column (x=12..19, y=25..37) with turned collar
    for y in range(25, 38):
        put(img, 12, y, wd[0])
        put(img, 13, y, wd[5])
        put(img, 14, y, wd[6] if y % 5 != 0 else wd[5])
        put(img, 15, y, wd[4])
        put(img, 16, y, wd[3])
        put(img, 17, y, wd[2])
        put(img, 18, y, wd[1])
        put(img, 19, y, wd[0])

    # Turned oak collar ring around middle of post (y=30..32) and base bolster (y=35..36)
    for ry in (30, 35):
        put(img, 11, ry, wd[0])
        put(img, 11, ry + 1, wd[0])
        put(img, 12, ry, wd[5])
        put(img, 13, ry, wd[6])
        put(img, 14, ry, wd[6])
        put(img, 15, ry, wd[5])
        put(img, 16, ry, wd[4])
        put(img, 17, ry, wd[3])
        put(img, 18, ry, wd[2])
        put(img, 19, ry, wd[1])
        put(img, 20, ry, wd[0])
        put(img, 20, ry + 1, wd[0])
        hline(img, 12, 19, ry + 1, wd[2])
        put(img, 13, ry + 1, wd[4])
        put(img, 14, ry + 1, wd[4])

    # Under-desk angled oak brackets supporting the twin slopes (y=25..28)
    for dx in range(1, 6):
        put(img, 12 - dx, 25 + (dx // 2), wd[2])
        put(img, 12 - dx, 26 + (dx // 2), wd[0])
        put(img, 19 + dx, 25 + (dx // 2), wd[1])
        put(img, 19 + dx, 26 + (dx // 2), wd[0])

    # --- 3. FAR BLUE BOOK COVER PROJECTING OVER THE FAR EDGE ---
    # Far reading board top edge sits around y=8..11; blue folio volume rests on far slope
    # and projects conspicuously 5px above the lectern's top ridge (y=3..9, x=11..24)
    # Blue cover outer outline
    d.rectangle([11, 3, 24, 9], fill=bl[0])
    # Lit blue book cover top/back plane projecting above ridge
    for y in range(4, 9):
        for x in range(12, 24):
            if y == 4 or x == 12:
                put(img, x, y, bl[5])
            elif x < 19 and y < 7:
                put(img, x, y, bl[4])
            else:
                put(img, x, y, bl[3])
    # Cream page block edge peeking along the left/top thickness of the projecting blue book
    hline(img, 13, 22, 4, bl[5])
    vline(img, 12, 4, 8, cr[5])
    vline(img, 11, 4, 8, bl[0])
    # Gold corner/border embossing on the projecting blue cover
    put(img, 22, 5, yl[4])
    put(img, 21, 5, yl[3])
    put(img, 22, 6, yl[3])

    # --- 4. TWIN SLOPED BOARDS MEETING BACK-TO-BACK ---
    # Far sloped board: visible foreshortened upper band behind the central crest (y=7..10, x=5..26)
    hline(img, 6, 25, 7, wd[0])
    for y in range(8, 11):
        for x in range(5, 27):
            if x == 5 or x == 26:
                put(img, x, y, wd[0])
            else:
                # Slightly visible far slope + blue book lower half resting on it
                if 11 <= x <= 24:
                    put(img, x, y, bl[0] if (x in (11, 24)) else (bl[3] if x < 18 else bl[2]))
                else:
                    put(img, x, y, wd[3] if x < 16 else wd[2])

    # Central horizontal oak ridge cap where the two sloped boards meet back-to-back (y=10..11, x=4..27)
    hline(img, 4, 27, 10, wd[0])
    hline(img, 5, 26, 11, cd[5])
    hline(img, 5, 16, 11, cd[6])  # bright top-left highlight on crest ridge
    put(img, 4, 11, wd[0])
    put(img, 27, 11, wd[0])

    # Side gable profile visible on right & left showing the inverted-V twin-slope thickness
    # Left end grain of twin slopes
    vline(img, 3, 12, 23, wd[0])
    # Right side gable triangular thickness (shows both slopes meeting at crest x=27..28)
    put(img, 27, 9, wd[0])
    put(img, 27, 10, wd[2])
    put(img, 28, 11, wd[0])

    # Near sloped board surface (y=12..23, widens slightly from x=4..27 at top to x=3..28 at front lip)
    for y in range(12, 24):
        t = (y - 12) / 11.0
        xl = 4 if y < 17 else 3
        xr = 27 if y < 17 else 28
        put(img, xl, y, wd[0])
        put(img, xr, y, wd[0])
        for x in range(xl + 1, xr):
            # Warm oak grain with top-left illumination
            gx = (x + y // 2) % 7
            if x < 11 and y < 18:
                col = cd[5] if gx != 0 else cd[4]
            elif x > 22 or y > 21:
                col = cd[3] if gx != 0 else wd[4]
            else:
                col = cd[4] if gx != 3 else cd[3]
            put(img, x, y, col)

    # Raised front book-stop lip (ledge) along bottom of near slope (y=23..26, x=3..28)
    hline(img, 3, 28, 23, wd[2])
    hline(img, 4, 20, 24, cd[6])  # top highlight of book-stop ledge
    hline(img, 21, 27, 24, cd[4])
    put(img, 3, 24, wd[0])
    put(img, 28, 24, wd[0])
    # Front vertical face of the book-stop lip (y=25..26)
    for x in range(4, 28):
        put(img, x, 25, wd[4] if x < 16 else wd[3])
        put(img, x, 26, wd[0])
    put(img, 3, 25, wd[0])
    put(img, 28, 25, wd[0])

    # --- 5. OPEN RED VOLUME ON THE NEAR SLOPE ---
    # Covers x=7..24, y=13..23 resting against the front book-stop lip
    # Cast shadow of red book onto right/bottom of oak board
    vline(img, 25, 14, 23, wd[2])

    # Outer red leather binding border
    d.rectangle([7, 13, 24, 23], fill=rd[0])
    for y in range(14, 23):
        put(img, 8, y, rd[4] if y < 19 else rd[3])   # left red cover edge sticking out
        put(img, 23, y, rd[2] if y > 17 else rd[3])  # right red cover edge sticking out
    hline(img, 8, 23, 13, rd[0])
    hline(img, 8, 15, 22, rd[3])
    hline(img, 16, 23, 22, rd[2])
    # Red spine dip at top & bottom center (x=15..16)
    put(img, 15, 13, rd[1])
    put(img, 16, 13, rd[1])
    put(img, 15, 23, rd[0])
    put(img, 16, 23, rd[0])

    # Open cream double-page spread inside the red covers (x=9..22, y=14..21)
    for y in range(14, 22):
        # Left page (x=9..15): well-lit cream curving down into center gutter
        for x in range(9, 16):
            if x == 15:
                col = cr[2]  # center gutter crease shadow
            elif x == 14:
                col = cr[4]
            elif y == 14 or x == 9:
                col = cr[6]
            else:
                col = cr[5]
            put(img, x, y, col)

        # Right page (x=16..22): arches up from gutter then shades slightly right
        for x in range(16, 23):
            if x == 16:
                col = cr[1]  # deep gutter shadow
            elif x == 17:
                col = cr[5]
            elif x < 21:
                col = cr[4]
            else:
                col = cr[3]
            put(img, x, y, col)

    # Bottom page block thickness resting above red bottom edge (y=21..22)
    hline(img, 9, 14, 21, cr[3])
    hline(img, 17, 22, 21, cr[2])

    # Tiny red illuminated drop-cap & ruled text lines on open pages
    put(img, 10, 15, rd[3])
    put(img, 10, 16, rd[2])
    for ty in (15, 17, 19):
        hline(img, 12 if ty == 15 else 10, 13, ty, cr[2])
        hline(img, 18, 21, ty, cr[2])

    # Gold ribbon bookmark hanging slightly over the front oak lip from the red spine
    put(img, 15, 22, rd[3])
    put(img, 15, 23, rd[4])
    put(img, 15, 24, rd[3])
    put(img, 15, 25, rd[1])

    return img


def draw_paperboat_bin():
    """
    fa-library-paperboat-bin (32x32):
    A cream wastebasket folded into a broad origami paper boat resting on its flat keel,
    with two pointed bow/stern ends rising high on left and right above three chunky crumpled sheets.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cr = PAL["cream"]
    kn = PAL["kinari"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    pv = PAL["pavement"]

    # --- 1. SOFT CONTACT SHADOW UNDER FLAT KEEL ---
    fill_ellipse(img, 16, 28, 11.5, 2.2, pv[0])
    hline(img, 7, 24, 30, pv[1])

    # --- 2. BACK RIM / FAR INNER WALL OF BROAD PAPER BOAT ---
    # In 3/4 top-down view, the boat opens wide between the rising left bow tip (2, 8)
    # and right stern tip (29, 8). The back wall dips along an arc from (2,8) -> (15,11) -> (29,8).
    back_rim_y = {}
    for x in range(2, 30):
        # Smooth parabolic back gunwale between rising pointed ends
        norm = (x - 15.5) / 13.5
        by = int(round(11.5 - 3.5 * (norm * norm)))
        back_rim_y[x] = by

    # Fill interior cavity of boat behind front wall (shaded cream inside)
    for x in range(3, 29):
        y_top = back_rim_y[x]
        put(img, x, y_top, cr[0])
        for y in range(y_top + 1, 21):
            # Inner far wall shaded by top-left light (left interior darker shadow, right interior lit)
            if x < 10:
                col = cr[1] if y < y_top + 4 else cr[2]
            elif x < 20:
                col = cr[2] if y < y_top + 3 else cr[3]
            else:
                col = cr[4] if y < y_top + 5 else cr[3]
            put(img, x, y, col)

    # Diagonal inner origami pocket fold lines on the back wall
    for i in range(7):
        put(img, 5 + i, 10 + i, cr[1])
        put(img, 26 - i, 10 + i, cr[2])

    # --- 3. THREE CHUNKY CRUMPLED SHEETS INSIDE THE BOAT ---
    # Drawn sitting inside the open boat cavity, rising up to y=9..12 (still below the pointed ends at y=7)
    def draw_crumpled_ball(cx, cy, r, ramp, outline_col):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r - 1, cx + r + 2):
                # Crinkled angular facet distance
                dx = x - cx
                dy = y - cy
                wobble = ((x * 3 + y * 5) % 3) * 0.25
                dist = math.sqrt(dx * dx * 0.85 + dy * dy * 1.1) + wobble
                if dist <= r + 0.3:
                    if dist > r - 0.55:
                        put(img, x, y, outline_col)
                    else:
                        # Faceted crumpled paper planes (sharp light/dark creases)
                        if dx + dy < -1:
                            col = ramp[-1]
                        elif dx < 0 and dy <= 1:
                            col = ramp[-2]
                        elif (dx - dy) == 0 or (dx + 2 * dy) == 2:
                            col = ramp[-4]  # sharp paper crinkle crease
                        elif dx > 1 or dy > 1:
                            col = ramp[-3]
                        else:
                            col = ramp[-2]
                        put(img, x, y, col)

    # Sheet 1 (back-left chunky white crumpled ball)
    draw_crumpled_ball(11, 14, 4, wh, wh[0])
    # Extra crisp crinkle highlight & crease on Sheet 1
    put(img, 10, 12, wh[6])
    put(img, 11, 12, wh[6])
    put(img, 11, 14, wh[2])
    put(img, 12, 13, wh[5])

    # Sheet 2 (back-right chunky coolwhite crumpled ball)
    draw_crumpled_ball(20, 14, 4, cw, cw[0])
    put(img, 19, 12, cw[5])
    put(img, 20, 12, cw[5])
    put(img, 20, 14, cw[2])
    put(img, 21, 13, cw[4])

    # Sheet 3 (front-center chunky kinari/warm-white crumpled ball nestled in front of the other two)
    draw_crumpled_ball(15, 16, 4, wh, wh[0])
    put(img, 14, 14, wh[6])
    put(img, 15, 14, wh[6])
    put(img, 16, 15, wh[5])
    put(img, 15, 16, wh[2])
    put(img, 14, 17, wh[3])

    # --- 4. RISING POINTED BOW & STERN ENDS + FRONT FOLDED PAPER BOAT HULL ---
    # Left pointed end peaks sharply at (1, 6)..(2, 6), right pointed end peaks at (29, 6)..(30, 6)
    # clearly rising 4-5 pixels above the three crumpled sheets (top of sheets ~ y=10..11).
    # Front gunwale dips down to y=17 in the middle so the 3 chunky sheets are clearly visible above it.
    front_rim_y = {}
    for x in range(1, 31):
        if x <= 15:
            t = (x - 1) / 14.0
            fy = int(round(6 + 11.0 * (t ** 0.78)))
        else:
            t = (30 - x) / 14.0
            fy = int(round(6 + 11.0 * (t ** 0.78)))
        front_rim_y[x] = fy

    # Hull bottom edge: flat keel from x=8..23 at y=28, sloping steeply up to pointed tips (1,6) and (30,6)
    hull_bot_y = {}
    for x in range(1, 31):
        if x < 8:
            # Straight crisp origami bow edge from (1,6) to (8,28)
            hull_bot_y[x] = int(round(6 + (x - 1) * 22.0 / 7.0))
        elif x <= 23:
            hull_bot_y[x] = 28
        else:
            # Straight crisp origami stern edge from (23,28) to (30,6)
            hull_bot_y[x] = int(round(28 - (x - 23) * 22.0 / 7.0))

    # Connect top thickness of the two rising pointed ends (from back_rim to front_rim near tips)
    for x in range(2, 8):
        y1 = min(back_rim_y[x], front_rim_y[x])
        y2 = max(back_rim_y[x], front_rim_y[x])
        for y in range(y1, y2 + 1):
            if y == y1:
                put(img, x, y, cr[0])
            else:
                put(img, x, y, cr[6] if x < 6 else cr[5])
    for x in range(24, 30):
        y1 = min(back_rim_y[x], front_rim_y[x])
        y2 = max(back_rim_y[x], front_rim_y[x])
        for y in range(y1, y2 + 1):
            if y == y1:
                put(img, x, y, cr[0])
            else:
                put(img, x, y, cr[5] if x < 27 else cr[4])

    # Sharp peak pixels for the two rising pointed ends at y=6..7
    put(img, 1, 6, cr[0])
    put(img, 2, 6, cr[0])
    put(img, 2, 7, cr[6])
    put(img, 29, 6, cr[0])
    put(img, 30, 6, cr[0])
    put(img, 29, 7, cr[4])

    # Draw the front paper hull with classic origami triangular overlap folds:
    # A paper boat front has:
    # - Left triangular bow facet: (1,6) -> (8,28) -> (15,17)
    # - Right triangular stern facet: (30,6) -> (23,28) -> (16,17)
    # - Central rising keel triangle overlapping from bottom keel: (8,28) -> (23,28) -> apex at (15.5, 19)
    for x in range(1, 31):
        yt = front_rim_y[x]
        yb = hull_bot_y[x]
        for y in range(yt, yb + 1):
            # Outer boundary outlines in darkest cream shade cr[0]
            is_left_edge = (x == 1) or (x < 8 and y >= yb - 1)
            is_right_edge = (x == 30) or (x > 23 and y >= yb - 1)
            is_bottom_keel = (8 <= x <= 23 and y == 28)
            is_top_lip = (y == yt)

            if is_left_edge or is_right_edge or is_bottom_keel:
                put(img, x, y, cr[0])
                continue
            if is_top_lip:
                # Crisp dark outline on outer rim, bright inner highlight right below it
                put(img, x, y, cr[0])
                continue

            # Determine which origami facet pixel (x, y) belongs to
            # Central bottom triangle crease lines from (8,28)->(15,19) and (23,28)->(16,19)
            left_crease_y = 28 - (x - 8) * 9.0 / 7.5
            right_crease_y = 28 - (23 - x) * 9.0 / 7.5

            in_center_flap = (8 <= x <= 23) and (y >= left_crease_y) and (y >= right_crease_y)

            if in_center_flap:
                # Crease border along diagonal fold
                if abs(y - left_crease_y) < 0.9 or abs(y - right_crease_y) < 0.9:
                    put(img, x, y, cr[2] if x <= 15 else cr[1])
                elif y == 27:
                    # Flat keel base fold shadow
                    put(img, x, y, cr[2] if x < 16 else cr[1])
                else:
                    # Center triangular keel flap: lit on left half, shaded on right half
                    if x < 15:
                        put(img, x, y, cr[5] if y < 25 else cr[4])
                    elif x == 15 or x == 16:
                        put(img, x, y, cr[3])  # subtle vertical center crease
                    else:
                        put(img, x, y, cr[3] if y < 25 else cr[2])
            else:
                # Upper/side folded boat wings sweeping up to the two pointed tips
                if y == yt + 1:
                    # Bright paper fold lip highlight
                    put(img, x, y, cr[6] if x < 20 else cr[5])
                elif x <= 15:
                    # Left bow side plane facing top-left light -> bright cream
                    if x < 7 and y < 16:
                        put(img, x, y, cr[6])
                    elif y > yb - 3:
                        put(img, x, y, cr[4])
                    else:
                        put(img, x, y, cr[5])
                else:
                    # Right stern side plane turning away from top-left light -> medium/warm cream
                    if x > 24 and y > 14:
                        put(img, x, y, cr[2])
                    elif x > 21:
                        put(img, x, y, cr[3])
                    else:
                        put(img, x, y, cr[4])

    # Reinforce flat keel resting line & crisp corner vertices at keel ends (8,28) and (23,28)
    hline(img, 8, 23, 28, cr[0])
    hline(img, 9, 15, 27, cr[3])
    hline(img, 16, 22, 27, cr[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-hatbox-index": (draw_hatbox_index(), (32, 32)),
        "fa-library-twin-slope-lectern": (draw_twin_slope_lectern(), (32, 48)),
        "fa-library-paperboat-bin": (draw_paperboat_bin(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id} size {img.size} != {expected_size}")
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        validate_and_save(img, out_path)


if __name__ == "__main__":
    main()