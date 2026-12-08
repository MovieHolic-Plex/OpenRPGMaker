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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def ellipse_eq(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2


def draw_magnifier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    yl = PAL["yellow"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the walnut wedge base
    hline(img, 5, 26, 28, ink[0])
    put(img, 4, 28, pav[0])
    put(img, 27, 28, pav[0])
    hline(img, 6, 25, 29, ink[0])
    put(img, 5, 29, pav[0])
    put(img, 26, 29, pav[0])
    hline(img, 8, 23, 30, pav[0])

    # 2. Low wedge-shaped walnut base (thicker at rear y=17..22, tapering forward to y=25..28)
    hline(img, 6, 25, 17, dw[0])
    for y in range(18, 25):
        x_left = 5 if y < 20 else 4
        x_right = 26 if y < 20 else 27
        put(img, x_left, y, dw[0])
        put(img, x_right, y, dw[0])
        for x in range(x_left + 1, x_right):
            # Sloped top deck lit from top-left, tapering toward front-right
            light_score = (24 - y) * 1.4 + (25 - x) * 0.55
            if light_score > 16.5:
                col = wd[5]
            elif light_score > 12.5:
                col = wd[4]
            elif light_score > 8.5:
                col = dw[5]
            elif light_score > 4.8:
                col = dw[4]
            else:
                col = dw[3]
            # Subtle walnut grain streaks
            if y in (19, 22) and (x + y) % 5 in (0, 1) and col != dw[3]:
                col = dw[4] if col in (wd[5], wd[4]) else dw[3]
            put(img, x, y, col)

        # Side wedge taper cheeks (thicker at back, lower toward front)
        if y >= 20:
            put(img, 5, y, wd[4] if y < 23 else dw[5])
            put(img, 26, y, dw[2] if y < 23 else dw[1])

    # Recessed central inspection well on the sloped walnut wedge
    for y in range(20, 24):
        for x in range(10, 22):
            e = ellipse_eq(x, y, 15.5, 21.8, 5.5, 1.9)
            if e <= 1.0:
                if y == 20:
                    put(img, x, y, dw[2])
                elif e > 0.68:
                    put(img, x, y, dw[4])
                else:
                    put(img, x, y, dw[3])

    # Front edge bevel & low vertical apron of the walnut wedge (y=25..28)
    put(img, 4, 25, dw[0])
    put(img, 27, 25, dw[0])
    hline(img, 5, 13, 25, wd[5])
    hline(img, 14, 21, 25, wd[4])
    hline(img, 22, 26, 25, dw[4])

    for y in (26, 27):
        put(img, 4, y, dw[0])
        put(img, 27, y, dw[0])
        for x in range(5, 27):
            if x < 11:
                col = dw[4] if y == 26 else dw[3]
            elif x < 20:
                col = dw[3] if y == 26 else dw[2]
            else:
                col = dw[2] if y == 26 else dw[1]
            if y == 27 and x in (9, 10, 17, 18):
                col = dw[1] if x > 15 else dw[2]
            put(img, x, y, col)
    hline(img, 5, 26, 28, dw[0])

    # Walnut side stanchions rising from the rear sides of the wedge to hold pivots
    for y in range(14, 21):
        put(img, 4, y, dw[0])
        put(img, 5, y, wd[4] if y < 17 else dw[5])
        put(img, 6, y, dw[3])
        put(img, 7, y, dw[0] if y < 18 else dw[2])

        put(img, 24, y, dw[0] if y < 18 else dw[2])
        put(img, 25, y, dw[4] if y < 17 else dw[3])
        put(img, 26, y, dw[2] if y < 17 else dw[1])
        put(img, 27, y, dw[0])

    # Cast shadow of the tilted lens hoop onto the walnut wedge deck
    for x in range(9, 23):
        put(img, x, 22, dw[2] if x < 16 else dw[1])
    for x in range(11, 21):
        put(img, x, 23, dw[2])

    # 3. Tilted thick brass hoop, broad side pivots, and thick round glass lens
    lens_mask = set()
    hoop_top_mask = set()
    hoop_wall_mask = set()
    pivot_mask = set()

    for y in range(32):
        for x in range(32):
            if ellipse_eq(x, y, 15.5, 11.4, 7.6, 5.5) <= 1.0:
                lens_mask.add((x, y))
            elif ellipse_eq(x, y, 15.5, 11.2, 10.5, 7.8) <= 1.0:
                hoop_top_mask.add((x, y))
            elif (
                ellipse_eq(x, y, 15.5, 13.2, 10.5, 7.8) <= 1.0
                or (5 <= x <= 26 and 11 <= y <= 13)
            ):
                hoop_wall_mask.add((x, y))

    # Broad brass pivots at left (x=1..5, y=10..15) and right (x=26..30, y=10..15)
    for y in range(10, 16):
        for x in range(1, 6):
            if (x == 1 and y in (10, 15)) or (x in (4, 5) and y in (10, 15)):
                continue
            pivot_mask.add((x, y))
        for x in range(26, 31):
            if (x == 30 and y in (10, 15)) or (x in (26, 27) and y in (10, 15)):
                continue
            pivot_mask.add((x, y))

    brass_all = hoop_top_mask | hoop_wall_mask | pivot_mask
    solid_all = brass_all | lens_mask

    # Shade brass hoop and broad pivots
    for (x, y) in brass_all:
        is_outer_edge = any(
            (x + dx, y + dy) not in solid_all
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer_edge:
            put(img, x, y, yl[0])
            continue

        if (x, y) in pivot_mask and (x, y) not in hoop_top_mask:
            # Broad knurled thumbscrew + pivot axle collar
            if x in (4, 27):
                col = yl[1] if y >= 13 else yl[2]
            elif x < 16:
                if y == 11:
                    col = yl[5]
                elif y == 12:
                    col = yl[3] if x == 2 else yl[4]
                elif y == 13:
                    col = yl[4] if x == 2 else yl[2]
                else:
                    col = yl[1]
            else:
                if y == 11:
                    col = yl[4] if x == 28 else yl[3]
                elif y == 12:
                    col = yl[2] if x == 28 else yl[1]
                elif y == 13:
                    col = yl[3] if x == 28 else yl[2]
                else:
                    col = yl[1]
            put(img, x, y, col)
        elif (x, y) in hoop_top_mask:
            # Top tilted face of brass hoop
            near_front_lip = (x, y + 1) in hoop_wall_mask
            s = (x - 15.5) * 0.8 + (y - 11.2) * 1.1
            if near_front_lip and y >= 16:
                col = yl[4] if x < 18 else yl[3]
            elif s < -6.5:
                col = yl[5]
            elif s < -1.5:
                col = yl[4]
            elif s < 4.5:
                col = yl[3]
            else:
                col = yl[2]
            # Inner rim seam next to glass
            if any((x + dx, y + dy) in lens_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                if y <= 10:
                    col = yl[1] if x > 14 else yl[2]
                else:
                    col = yl[4] if x < 16 else yl[3]
            put(img, x, y, col)
        else:
            # 3D front vertical thickness wall of the brass hoop
            if x < 11:
                col = yl[3]
            elif x < 18:
                col = yl[2]
            else:
                col = yl[1]
            put(img, x, y, col)

    # Shade thick round lens + pale blue glint across the glass
    for (x, y) in lens_mask:
        is_rim = any(
            (x + dx, y + dy) not in lens_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        e_norm = ellipse_eq(x, y, 15.5, 11.4, 7.6, 5.5)
        if is_rim:
            if y <= 10:
                put(img, x, y, gl[0] if y <= 7 else gl[1])
            else:
                put(img, x, y, gl[4] if x < 18 else gl[3])
            continue

        # Base thick optical glass dome gradient + lower-right refractive caustic
        s = (x - 15.5) * 0.7 + (y - 11.4) * 1.0
        if e_norm > 0.65 and y >= 12 and x >= 12:
            col = gl[5]
        elif s < -3.2:
            col = gl[2]
        elif s < 1.8:
            col = gl[3]
        else:
            col = gl[4]

        # Curved pale blue primary & secondary glint streaks across the convex lens
        dome_curve = ((x - 15.0) ** 2) * 0.045
        band = (x * 0.68 + (y - dome_curve) * 1.0)
        if 17.6 <= band <= 19.3 and 9 <= x <= 20 and 7 <= y <= 14:
            if 18.1 <= band <= 18.8:
                col = cw[5] if (12 <= x <= 15 and 8 <= y <= 11) else gl[6]
            else:
                col = gl[5]
        elif 20.8 <= band <= 21.7 and 12 <= x <= 21 and 9 <= y <= 15:
            col = gl[6] if 14 <= x <= 18 else gl[5]

        put(img, x, y, col)

    return img


def draw_recessed_mesh_tray(img, y_top, shaded_under_overhang=False):
    st = PAL["steel"]
    # Side slide runners & back top edge (x=7..24, y_top..y_top+5)
    for y in range(y_top, y_top + 3):
        put(img, 7, y, st[2] if shaded_under_overhang and y == y_top else st[4])
        put(img, 24, y, st[1] if shaded_under_overhang and y == y_top else st[2])
        for x in range(8, 24):
            if shaded_under_overhang and y == y_top:
                col = st[1] if (x + y) % 2 == 0 else st[0]
            else:
                wire = st[4] if x < 14 else st[3]
                col = wire if (x + y) % 2 == 0 else st[1]
            put(img, x, y, col)

    # Shallow front upper wire rim (y_top + 3)
    y_rim = y_top + 3
    hline(img, 7, 13, y_rim, st[5])
    hline(img, 14, 17, y_rim, st[6])  # Centered pull handle highlight
    hline(img, 18, 21, y_rim, st[4])
    hline(img, 22, 24, y_rim, st[3])

    # Shallow mesh front face (y_top + 4)
    y_face = y_top + 4
    put(img, 7, y_face, st[3])
    put(img, 24, y_face, st[1])
    for x in range(8, 24):
        if 14 <= x <= 17:
            put(img, x, y_face, st[4] if x < 16 else st[3])
        else:
            put(img, x, y_face, st[3] if x % 2 == 0 else st[1])

    # Bottom outline (y_top + 5)
    hline(img, 7, 24, y_top + 5, st[0])


def draw_paper_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cd = PAL["cedar"]
    st = PAL["steel"]
    cr = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Opaque contact shadow beneath feet and lower open frame
    hline(img, 4, 27, 45, ink[0])
    put(img, 3, 45, pav[0])
    put(img, 28, 45, pav[0])
    hline(img, 3, 8, 46, ink[0])
    hline(img, 23, 28, 46, ink[0])
    hline(img, 9, 22, 46, pav[0])

    # 2. Rear posts & rear rails of the tall open beech frame
    # Rear-left post (x=6..8, y=3..43) and rear-right post (x=23..25, y=3..43)
    for y in range(4, 44):
        put(img, 6, y, cd[0])
        put(img, 7, y, cd[2])
        put(img, 8, y, cd[0])

        put(img, 23, y, cd[0])
        put(img, 24, y, cd[1])
        put(img, 25, y, cd[0])

    # Rear bottom horizontal beech stretcher (y=40..42)
    hline(img, 8, 23, 40, cd[0])
    hline(img, 8, 23, 41, cd[2])
    hline(img, 8, 23, 42, cd[0])

    # Top open beech frame plane (3/4 view: y=2..10, x=4..27)
    # Rear top crossbar (y=2..5)
    hline(img, 5, 26, 2, cd[0])
    hline(img, 5, 16, 3, cd[6])
    hline(img, 17, 26, 3, cd[5])
    hline(img, 7, 16, 4, cd[3])
    hline(img, 17, 24, 4, cd[2])
    hline(img, 7, 24, 5, cd[0])

    # Left & right top side-rails connecting rear post to front post (y=3..9)
    for y in range(3, 10):
        put(img, 4, y, cd[0])
        put(img, 5, y, cd[6] if y < 7 else cd[5])
        put(img, 6, y, cd[5] if y < 7 else cd[4])
        if 5 <= y <= 8:
            put(img, 7, y, cd[0])
            put(img, 24, y, cd[0])
        put(img, 25, y, cd[4])
        put(img, 26, y, cd[5] if y < 6 else cd[4])
        put(img, 27, y, cd[0])

    # Through the open top window (x=8..23, y=6..7), show the back rim of extended Tray 1
    # (y=6 remains transparent open gap at x=9..22 to emphasize the open frame!)
    hline(img, 7, 24, 7, st[0])

    # Front top beech crossbar (y=8..11)
    hline(img, 7, 24, 8, cd[0])
    hline(img, 5, 16, 9, cd[6])
    hline(img, 17, 26, 9, cd[5])
    put(img, 4, 9, cd[0])
    put(img, 27, 9, cd[0])
    hline(img, 5, 15, 10, cd[4])
    hline(img, 16, 26, 10, cd[3])
    put(img, 4, 10, cd[0])
    put(img, 27, 10, cd[0])
    hline(img, 7, 24, 11, cd[0])

    # 3. Recessed shallow mesh Trays 2, 3, and 4 (with 1px open air gaps at y=28 and y=35)
    draw_recessed_mesh_tray(img, 22, shaded_under_overhang=True)
    draw_recessed_mesh_tray(img, 29, shaded_under_overhang=False)
    draw_recessed_mesh_tray(img, 36, shaded_under_overhang=False)

    # Front bottom beech crossbar (y=42..44) & front vertical beech posts (x=4..6, x=25..27)
    for y in range(11, 46):
        # Front-left beech upright
        put(img, 4, y, cd[0])
        grain_l = cd[4] if (y % 7 in (0, 1) or y > 38) else cd[5]
        put(img, 5, y, grain_l)
        put(img, 6, y, cd[0] if y < 45 else cd[0])

        # Front-right beech upright
        put(img, 25, y, cd[0])
        grain_r = cd[2] if (y % 7 in (2, 3) or y > 38) else cd[3]
        put(img, 26, y, grain_r)
        put(img, 27, y, cd[0])

    # Bottom front rail connecting front posts at y=42..43, leaving feet at y=44..45
    hline(img, 6, 25, 42, cd[0])
    hline(img, 5, 15, 43, cd[4])
    hline(img, 16, 26, 43, cd[3])
    hline(img, 6, 25, 44, cd[0])
    hline(img, 4, 6, 45, cd[0])
    hline(img, 25, 27, 45, cd[0])

    # 4. Tray 1: Upper shallow mesh tray EXTENDED toward the viewer (x=5..26, y=11..20)
    # Cast overhang shadow onto front posts and top of Tray 2
    put(img, 5, 21, cd[2])
    put(img, 6, 21, cd[0])
    put(img, 25, 21, cd[0])
    put(img, 26, 21, cd[1])
    hline(img, 7, 24, 21, st[0])

    for y in range(11, 18):
        put(img, 5, y, st[0])
        put(img, 6, y, st[5] if y < 15 else st[4])
        put(img, 25, y, st[3] if y < 15 else st[2])
        put(img, 26, y, st[0])
        for x in range(7, 25):
            if y == 11:
                col = st[2] if (x + y) % 2 == 0 else st[0]
            else:
                wire = st[4] if x < 15 else st[3]
                col = wire if (x + y) % 2 == 0 else st[1]
            put(img, x, y, col)

    # Extended Tray 1 front upper wire rim (y=18), shallow mesh front face (y=19), outline (y=20)
    put(img, 5, 18, st[0])
    put(img, 26, 18, st[0])
    hline(img, 6, 12, 18, st[5])
    hline(img, 13, 18, 18, st[6])
    hline(img, 19, 22, 18, st[4])
    hline(img, 23, 25, 18, st[3])

    put(img, 5, 19, st[0])
    put(img, 26, 19, st[0])
    put(img, 6, 19, st[4])
    put(img, 25, 19, st[2])
    for x in range(7, 25):
        if 13 <= x <= 18:
            put(img, x, 19, st[5] if x < 16 else st[3])
        else:
            put(img, x, 19, st[3] if x % 2 == 0 else st[1])

    hline(img, 5, 26, 20, st[0])

    # 5. Single ivory sheet with ragged deckled edges atop the extended upper tray
    # 16-wide (x=8..23) by 7-tall (y=11..17) mask with hand-torn ragged edges
    sheet_rows = [
        ".##.########.###",  # y=11 (emerging from under top front rail)
        "###############.",  # y=12
        ".###############",  # y=13
        "##############..",  # y=14 (torn right notch)
        "###############.",  # y=15
        ".#############.#",  # y=16
        "..###.##.####...",  # y=17 (ragged deckled front edge over mesh)
    ]
    sheet_mask = set()
    for dy, row in enumerate(sheet_rows):
        y = 11 + dy
        for dx, ch in enumerate(row):
            if ch == "#":
                sheet_mask.add((8 + dx, y))

    for (x, y) in sheet_mask:
        is_border = any(
            (x + nx, y + ny) not in sheet_mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border and y > 11:
            # Outline ivory paper with darkest shades of cream ramp
            put(img, x, y, cr[0] if (y == 17 or x >= 21) else cr[1])
        else:
            score = (17 - y) * 1.1 + (23 - x) * 0.45
            if score > 9.5:
                col = cr[6]
            elif score > 6.8:
                col = cr[5]
            elif score > 4.2:
                col = cr[4]
            else:
                col = cr[3]
            # Faint text/fiber texture on the ivory sheet
            if y in (13, 15) and x in (11, 12, 14, 15, 16, 18) and not is_border:
                col = cr[3] if col == cr[5] else cr[4]
            put(img, x, y, col)

    return img


def draw_reading_cradle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    mp = PAL["maple"]
    cr = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the reading cradle
    hline(img, 3, 28, 28, ink[0])
    put(img, 2, 28, pav[0])
    put(img, 29, 28, pav[0])
    hline(img, 5, 27, 29, pav[0])

    # Far edge y_far(x) and near-piping edge y_near(x) across x=3..28
    # Steep triangular wedge on left (x=3..12) joins long flat floor cushion (x=12..28)
    y_far = {
        4: 4,
        5: 4,
        6: 5,
        7: 7,
        8: 8,
        9: 9,
        10: 11,
        11: 12,
        12: 13,
    }
    y_near = {
        3: 15,
        4: 14,
        5: 14,
        6: 15,
        7: 17,
        8: 18,
        9: 19,
        10: 21,
        11: 22,
        12: 23,
    }
    for x in range(13, 29):
        y_far[x] = 13 if x < 28 else 14
        y_near[x] = 23

    # 2. Wine-red top planes (3/4 top crest + steep wedge slope + flat floor cushion top)
    # Left back edge of the wedge receding from near peak (x=3,y=14) to far peak (x=4,y=4)
    put(img, 3, 6, mp[0])
    vline(img, 2, 7, 14, mp[0])
    vline(img, 3, 4, 5, mp[0])

    for x in range(3, 29):
        yf = y_far.get(x, 6)
        yn = y_near[x]
        put(img, x, yf, mp[0])  # Far-edge outline in maple[0]
        for y in range(yf + 1, yn):
            if x <= 5:
                # Top rounded crest of the steep wedge (lit from top-left)
                if x == 3:
                    col = mp[4] if y < 12 else mp[3]
                elif x == 4:
                    col = mp[5] if y < 11 else mp[4]
                else:
                    col = mp[5] if y < 8 else mp[4]
            elif x <= 12:
                # Steep sloped backrest face of the triangular wedge
                rel_d = y - yf
                if x <= 7 and rel_d <= 5:
                    col = mp[4]
                elif x <= 9 and rel_d <= 7:
                    col = mp[3]
                else:
                    col = mp[2]
                # Subtle upholstery seam line across the steep slope
                if y - yf == 5 and 6 <= x <= 10:
                    col = mp[2] if col == mp[3] else mp[3]
            else:
                # Long flat floor cushion 3/4 top plane (y=14..22, x=13..28)
                if x <= 16:
                    # Cast shadow just to the right of the ivory bolster
                    col = mp[1] if x == 15 else mp[2]
                else:
                    score = (22 - y) * 0.8 + (28 - x) * 0.45
                    if score > 8.2:
                        col = mp[4]
                    elif score > 3.8:
                        col = mp[3]
                    else:
                        col = mp[2]
                # Plush highlight lip right above the dark near-edge piping
                if y == 22 and 16 <= x <= 25:
                    col = mp[4] if x < 22 else mp[3]
            put(img, x, y, col)

    # Tailored button tufts on the flat floor cushion top plane
    for tx, ty in ((19, 17), (24, 19)):
        put(img, tx, ty, mp[1])
        put(img, tx - 1, ty, mp[2])
        put(img, tx, ty - 1, mp[2])
        put(img, tx + 1, ty, mp[4])
        put(img, tx, ty + 1, mp[5])

    # 3. Near vertical side face (steep triangular wedge profile + flat floor cushion front)
    vline(img, 2, 15, 26, mp[0])
    vline(img, 29, 15, 26, mp[0])
    for x in range(3, 29):
        yn = y_near[x]
        for y in range(yn + 1, 27):
            if x <= 12:
                # Triangular side cheek of the steep wedge
                if y == yn + 1 and x <= 8:
                    col = mp[3]
                elif y >= 25 or x >= 11:
                    col = mp[1]
                else:
                    col = mp[2]
                # Tailored vertical join seam at x=12 where wedge meets flat cushion
                if x == 12:
                    col = mp[1]
            else:
                # Flat floor cushion front face (y=24..26)
                if y == 24 and x < 23:
                    col = mp[2]
                elif y == 25 and x < 18:
                    col = mp[2]
                else:
                    col = mp[1]
            put(img, x, y, col)

    # Bottom outline of the upholstery (y=27)
    hline(img, 3, 28, 27, mp[0])

    # 4. Prominent dark piping along the near edge (wedge incline + flat cushion seam)
    vline(img, 3, 15, 26, ink[0])
    prev_y = None
    for x in range(4, 29):
        yn = y_near[x]
        # Ensure continuous 4-connected corded dark piping line on steep diagonal
        if prev_y is not None and yn > prev_y + 1:
            for mid_y in range(prev_y + 1, yn):
                put(img, x - 1, mid_y, ink[0])
                put(img, x, mid_y, mp[0])
        cord_col = ink[0] if (x % 3 != 0) else mp[0]
        put(img, x, yn, cord_col)
        if yn + 1 < 27:
            put(img, x, yn + 1, mp[0] if x > 12 else mp[1])
        prev_y = yn

    # 5. Plump ivory bolster tucked snugly into the interior angle (x=10..15, y=10..22)
    # Far rounded top end of cylinder (y=10..11)
    hline(img, 11, 14, 10, cr[0])
    put(img, 10, 11, cr[0])
    put(img, 11, 11, cr[6])
    put(img, 12, 11, cr[6])
    put(img, 13, 11, cr[5])
    put(img, 14, 11, cr[3])
    put(img, 15, 11, cr[0])

    # Cylindrical ivory barrel receding into the angle (y=12..17)
    for y in range(12, 18):
        put(img, 10, y, cr[0])
        put(img, 11, y, cr[5] if y % 4 == 0 else cr[6])
        put(img, 12, y, cr[6])
        put(img, 13, y, cr[5])
        put(img, 14, y, cr[3] if y < 16 else cr[2])
        put(img, 15, y, cr[0])

    # Circular pleated front end-cap of the bolster at the near edge (y=18..22)
    put(img, 10, 18, cr[0])
    put(img, 11, 18, cr[3])
    put(img, 12, 18, cr[4])
    put(img, 13, 18, cr[3])
    put(img, 14, 18, cr[2])
    put(img, 15, 18, cr[0])

    for y in (19, 20, 21):
        put(img, 10, y, cr[0])
        put(img, 15, y, cr[0])
    # Pleated circular face with central button tuft at (12, 20)
    put(img, 11, 19, cr[5])
    put(img, 12, 19, cr[6])
    put(img, 13, 19, cr[4])
    put(img, 14, 19, cr[3])

    put(img, 11, 20, cr[5])
    put(img, 12, 20, cr[1])  # Bolster end button tuft
    put(img, 13, 20, cr[2])
    put(img, 14, 20, cr[3])

    put(img, 11, 21, cr[4])
    put(img, 12, 21, cr[3])
    put(img, 13, 21, cr[4])
    put(img, 14, 21, cr[2])

    hline(img, 11, 14, 22, cr[0])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}; expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Palette violation RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-magnifier", (32, 32), draw_magnifier()),
        ("fa-library-paper-rack", (32, 48), draw_paper_rack()),
        ("fa-library-reading-cradle", (32, 32), draw_reading_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()