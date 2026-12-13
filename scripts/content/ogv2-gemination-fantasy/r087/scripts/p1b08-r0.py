import os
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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_rhubarb_ribbon_pie():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    red = PAL["red"]

    # Soft grounded contact shadow (opaque dark shade)
    rect(d, 2, 12, 4, 12, ink[0])
    rect(d, 6, 15, 30, 15, ink[0])
    rect(d, 31, 7, 31, 14, ink[0])

    # Dark baker's board silhouette & rounded corners
    rect(d, 5, 5, 29, 14, dw[0])
    rect(d, 4, 6, 30, 13, dw[0])

    # Left paddle handle of baker's board
    rect(d, 2, 7, 4, 11, dw[0])
    rect(d, 1, 8, 4, 10, dw[0])
    px(img, 2, 8, dw[5])
    px(img, 3, 8, dw[4])
    px(img, 4, 8, dw[4])
    px(img, 2, 9, dw[0])  # hanging hole
    px(img, 3, 9, dw[3])
    px(img, 4, 9, dw[3])
    px(img, 2, 10, dw[2])
    px(img, 3, 10, dw[2])
    px(img, 4, 10, dw[2])

    # Baker's board top wood plane & grain
    rect(d, 5, 6, 29, 12, dw[3])
    rect(d, 5, 6, 12, 6, dw[5])
    rect(d, 5, 7, 5, 11, dw[4])
    rect(d, 6, 8, 28, 8, dw[4])
    rect(d, 8, 10, 27, 10, dw[2])
    rect(d, 6, 12, 20, 12, dw[4])
    # Shadowed board gap between main pie and pulled-forward slice
    rect(d, 21, 6, 23, 12, dw[1])
    px(img, 22, 6, dw[2])

    # Baker's board front edge thickness
    rect(d, 5, 13, 18, 13, dw[2])
    rect(d, 7, 13, 12, 13, dw[3])
    rect(d, 19, 13, 29, 13, dw[1])

    # Main rectangular pie silhouette (x=5..21, y=1..11)
    rect(d, 6, 1, 20, 11, fw[0])
    rect(d, 5, 2, 21, 10, fw[0])

    # Scalloped golden back & left crust rim
    for x in range(6, 21):
        c = yel[3] if x >= 19 else (yel[5] if x % 2 == 0 else yel[4])
        px(img, x, 2, c)
    px(img, 6, 3, yel[5])
    px(img, 6, 4, yel[4])
    px(img, 6, 5, yel[5])
    px(img, 6, 6, yel[4])

    # Red rhubarb filling top plane (y=3..5)
    rect(d, 7, 3, 20, 5, red[2])
    rhubarb_details = [
        (7, 3, red[4]), (8, 3, red[5]), (7, 4, red[3]), (8, 4, red[2]), (7, 5, red[1]), (8, 5, red[4]),
        (11, 3, red[1]), (12, 3, red[4]), (11, 4, red[1]), (12, 4, red[5]), (11, 5, red[3]), (12, 5, red[3]),
        (15, 3, red[1]), (16, 3, red[5]), (15, 4, red[2]), (16, 4, red[4]), (15, 5, red[1]), (16, 5, red[3]),
        (19, 3, red[1]), (20, 3, red[4]), (19, 4, red[3]), (20, 4, red[2]), (19, 5, red[1]), (20, 5, red[3]),
    ]
    for rx, ry, rc in rhubarb_details:
        px(img, rx, ry, rc)

    # Three thick golden pastry strips crossing the red rhubarb filling
    # Strip 1 (x=9..10)
    rect(d, 9, 2, 9, 6, yel[5])
    px(img, 9, 6, yel[4])
    rect(d, 10, 2, 10, 6, yel[3])
    px(img, 10, 3, yel[4])
    px(img, 10, 5, org[4])

    # Strip 2 (x=13..14)
    rect(d, 13, 2, 13, 6, yel[5])
    px(img, 13, 5, yel[4])
    rect(d, 14, 2, 14, 6, yel[3])
    px(img, 14, 4, org[4])

    # Strip 3 (x=17..18)
    rect(d, 17, 2, 17, 6, yel[4])
    px(img, 17, 3, yel[5])
    rect(d, 18, 2, 18, 6, org[4])
    px(img, 18, 5, yel[3])

    # Front crimped crust lip (y=6)
    front_rim = [
        (7, yel[4]), (8, yel[5]), (11, org[4]), (12, yel[4]),
        (15, org[4]), (16, yel[4]), (19, org[3]), (20, yel[3]),
    ]
    for fx, fc in front_rim:
        px(img, fx, 6, fc)

    # Front baked crust wall (y=7..10)
    for x in range(6, 20):
        px(img, x, 7, org[4] if x % 2 == 0 else yel[3])
        px(img, x, 8, fw[4] if x % 2 == 0 else org[3])
        px(img, x, 9, fw[3] if x % 2 == 0 else fw[2])
        px(img, x, 10, fw[2] if x < 13 else fw[1])
    # Tiny bubbling rhubarb glaze peeks under front crust lip
    px(img, 8, 7, red[3])
    px(img, 15, 7, red[3])

    # Cut right cross-section of main pie showing juicy rhubarb layer inside
    px(img, 20, 7, red[3])
    px(img, 20, 8, red[2])
    px(img, 20, 9, red[1])
    px(img, 20, 10, fw[2])
    rect(d, 21, 3, 21, 9, red[0])

    # Tiny syrup drop & pastry crumb in gap on board
    px(img, 22, 10, red[2])
    px(img, 22, 12, yel[3])

    # Slice pulled forward (x=23..29, y=4..13)
    rect(d, 24, 4, 28, 13, fw[0])
    rect(d, 23, 5, 29, 12, fw[0])
    rect(d, 23, 6, 23, 11, red[0])

    # Slice back crust rim (y=5)
    for sx, sc in [(24, yel[4]), (25, yel[5]), (26, yel[4]), (27, yel[3]), (28, org[4])]:
        px(img, sx, 5, sc)

    # Slice top plane: rhubarb filling + golden ribbon + right crust edge (y=6..8)
    slice_top = [
        (24, 6, red[4]), (25, 6, red[5]), (26, 6, yel[5]), (27, 6, red[3]), (28, 6, yel[3]),
        (24, 7, red[3]), (25, 7, red[4]), (26, 7, yel[4]), (27, 7, red[4]), (28, 7, org[4]),
        (24, 8, red[2]), (25, 8, red[3]), (26, 8, yel[3]), (27, 8, red[2]), (28, 8, org[3]),
    ]
    for sx, sy, sc in slice_top:
        px(img, sx, sy, sc)

    # Slice front crust rim (y=9)
    for sx, sc in [(24, yel[4]), (25, yel[5]), (26, yel[4]), (27, org[4]), (28, org[3])]:
        px(img, sx, 9, sc)

    # Slice left cut rhubarb side & front fluted pastry wall (y=10..12)
    px(img, 24, 10, red[3])
    px(img, 24, 11, red[2])
    px(img, 24, 12, fw[3])
    slice_front = [
        (25, 10, org[3]), (26, 10, fw[4]), (27, 10, org[3]), (28, 10, fw[2]),
        (25, 11, fw[3]), (26, 11, fw[4]), (27, 11, fw[2]), (28, 11, fw[1]),
        (25, 12, fw[2]), (26, 12, fw[2]), (27, 12, fw[1]), (28, 12, fw[1]),
    ]
    for sx, sy, sc in slice_front:
        px(img, sx, sy, sc)

    return img


def draw_kiwi_basket():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    st = PAL["straw"]
    cha = PAL["cha"]
    ear = PAL["earth"]
    fol = PAL["foliage"]
    crm = PAL["cream"]

    # Soft grounded contact shadow
    rect(d, 7, 15, 24, 15, ink[0])
    rect(d, 5, 14, 8, 14, ink[0])
    rect(d, 23, 14, 26, 14, ink[0])

    # Shallow oval reed tray silhouette (x=2..29, y=4..14)
    tray_rows = [
        (4, 8, 23),
        (5, 5, 26),
        (6, 3, 28),
        (7, 2, 29),
        (8, 2, 29),
        (9, 2, 29),
        (10, 2, 29),
        (11, 3, 28),
        (12, 4, 27),
        (13, 6, 25),
        (14, 9, 22),
    ]
    for y, x0, x1 in tray_rows:
        rect(d, x0, y, x1, y, st[0])

    # Tray interior floor & back rim
    rect(d, 8, 5, 15, 5, st[4])
    rect(d, 16, 5, 23, 5, st[3])
    for y, x0, x1 in [(6, 4, 27), (7, 3, 28), (8, 3, 28), (9, 3, 28)]:
        for x in range(x0, x1 + 1):
            px(img, x, y, st[2] if (x + y) % 3 == 0 else st[1])

    # Left & right curved upper reed rim ends
    for y in range(7, 10):
        px(img, 3, y, st[5] if y < 9 else st[4])
        px(img, 4, y, st[4])
        px(img, 27, y, st[3])
        px(img, 28, y, st[2])

    # Woven front wall of shallow tray (y=10..13)
    weave_rows = [(10, 3, 28), (11, 4, 27), (12, 5, 26), (13, 7, 24)]
    for y, x0, x1 in weave_rows:
        for x in range(x0, x1 + 1):
            if x < 11:
                c = st[3] if (x + y) % 2 == 0 else st[2]
            elif x < 21:
                c = st[3] if (x + y) % 2 == 0 else st[1]
            else:
                c = st[2] if (x + y) % 2 == 0 else st[1]
            px(img, x, y, c)

    # Whole brown kiwi #1 (left-back, x=4..13, y=1..9)
    kiwi_l_rows = [
        (1, 7, 10),
        (2, 5, 12),
        (3, 4, 13),
        (4, 4, 13),
        (5, 4, 13),
        (6, 4, 13),
        (7, 4, 13),
        (8, 5, 12),
        (9, 7, 10),
    ]
    for y, x0, x1 in kiwi_l_rows:
        rect(d, x0, y, x1, y, cha[0])
    for y, x0, x1 in kiwi_l_rows[1:-1]:
        for x in range(x0 + 1, x1):
            if y <= 3 and x <= 9:
                c = cha[5] if (x + y) % 2 == 0 else ear[3]
            elif y <= 6 and x <= 10:
                c = cha[4] if (x + y) % 2 == 0 else ear[1]
            elif y <= 7 and x <= 11:
                c = cha[3] if (x + y) % 2 == 0 else cha[2]
            else:
                c = cha[2] if x < 10 else cha[1]
            px(img, x, y, c)
    px(img, 7, 3, cha[6])
    px(img, 6, 3, cha[5])
    # Blunt left woody stem button
    px(img, 5, 5, cha[1])
    px(img, 6, 5, st[3])

    # Whole brown kiwi #2 (right-back, x=18..27, y=1..9)
    kiwi_r_rows = [
        (1, 21, 24),
        (2, 19, 26),
        (3, 18, 27),
        (4, 18, 27),
        (5, 18, 27),
        (6, 18, 27),
        (7, 18, 27),
        (8, 19, 26),
        (9, 21, 24),
    ]
    for y, x0, x1 in kiwi_r_rows:
        rect(d, x0, y, x1, y, cha[0])
    for y, x0, x1 in kiwi_r_rows[1:-1]:
        for x in range(x0 + 1, x1):
            if y <= 3 and x <= 23:
                c = cha[5] if (x + y) % 2 == 0 else ear[3]
            elif y <= 6 and x <= 24:
                c = cha[4] if (x + y) % 2 == 0 else ear[1]
            elif y <= 7 and x <= 25:
                c = cha[3] if (x + y) % 2 == 0 else cha[2]
            else:
                c = cha[2] if x < 24 else cha[1]
            px(img, x, y, c)
    px(img, 21, 3, cha[6])
    px(img, 20, 3, cha[5])
    # Right woody stem crown
    px(img, 26, 5, cha[1])
    px(img, 25, 5, st[3])

    # Front rolled reed rim cradling the kiwis
    rim_pts = [
        (3, 9), (4, 10), (5, 10), (6, 10), (7, 11), (8, 11), (9, 11),
        (10, 12), (11, 12), (12, 12), (13, 12), (14, 12), (15, 12),
        (16, 12), (17, 12), (18, 12), (19, 12), (20, 12), (21, 12),
        (22, 11), (23, 11), (24, 11), (25, 10), (26, 10), (27, 10), (28, 9),
    ]
    for rx, ry in rim_pts:
        if rx < 16:
            rc = st[5] if (rx // 2) % 2 == 0 else st[4]
        else:
            rc = st[4] if (rx // 2) % 2 == 0 else st[3]
        px(img, rx, ry, rc)

    # Large cut half kiwi in front-center tipped toward viewer (x=10..21, y=2..11)
    cut_rows = [
        (2, 13, 18),
        (3, 11, 20),
        (4, 10, 21),
        (5, 10, 21),
        (6, 10, 21),
        (7, 10, 21),
        (8, 10, 21),
        (9, 10, 21),
        (10, 11, 20),
        (11, 13, 18),
    ]
    for y, x0, x1 in cut_rows:
        rect(d, x0, y, x1, y, cha[0])

    # Brown fuzzy lower skin crescent of tilted half (y=9..10)
    px(img, 11, 9, cha[3])
    px(img, 12, 9, cha[2])
    px(img, 19, 9, cha[2])
    px(img, 20, 9, cha[1])
    for x in range(13, 19):
        px(img, x, 10, cha[3] if x < 15 else (cha[2] if x < 17 else cha[1]))

    # Vibrant green cut flesh face (y=3..9)
    for x in range(13, 19):
        px(img, x, 3, fol[4] if x < 17 else fol[3])
        px(img, x, 9, fol[3] if x < 17 else fol[2])
    for y in range(4, 9):
        for x in range(11, 21):
            if x == 11 or (y == 4 and x == 12):
                c = fol[4]
            elif x == 20 or (y >= 7 and x == 19):
                c = fol[3]
            else:
                c = fol[5]
            px(img, x, y, c)

    # Radiant pale-green inner halo around core
    halo_pts = [
        (15, 4), (16, 4),
        (14, 5), (17, 5),
        (14, 6), (17, 6),
        (14, 7), (17, 7),
        (15, 8), (16, 8),
    ]
    for hx, hy in halo_pts:
        px(img, hx, hy, fol[6])

    # Creamy white kiwi core (columella)
    px(img, 15, 5, crm[6])
    px(img, 16, 5, crm[5])
    px(img, 15, 6, crm[6])
    px(img, 16, 6, crm[6])
    px(img, 15, 7, crm[5])
    px(img, 16, 7, crm[4])

    # Ring of dark kiwi seeds surrounding core
    seeds = [(14, 4), (17, 4), (13, 6), (18, 6), (14, 8), (17, 8)]
    for sx, sy in seeds:
        px(img, sx, sy, ink[0])

    return img


def draw_copper_bedpan_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    org = PAL["orange"]
    fw = PAL["floorwood"]
    yel = PAL["yellow"]

    # Ground contact shadow under pan stack and lowest fanned handle
    rect(d, 5, 15, 16, 15, ink[0])
    px(img, 4, 14, ink[0])
    px(img, 17, 14, ink[0])
    px(img, 24, 15, ink[0])
    px(img, 29, 15, ink[0])

    # --- BOTTOM DEEP COPPER PAN (bowl x=2..19, y=9..14) ---
    # Peeking side rim arcs
    for y in (9, 10):
        px(img, 2, y, org[0])
        px(img, 3, y, org[4])
        px(img, 18, y, org[2])
        px(img, 19, y, org[0])

    # Front rolled copper rim (y=11)
    px(img, 2, 11, org[0])
    rect(d, 3, 11, 4, 11, org[3])
    rect(d, 5, 11, 9, 11, org[5])
    rect(d, 10, 11, 14, 11, org[4])
    rect(d, 15, 11, 17, 11, org[3])
    px(img, 18, 11, org[2])
    px(img, 19, 11, org[0])

    # Deep exterior copper belly (y=12..14)
    px(img, 3, 12, org[0])
    rect(d, 4, 12, 5, 12, org[3])
    rect(d, 6, 12, 8, 12, org[4])
    rect(d, 9, 12, 12, 12, org[3])
    rect(d, 13, 12, 15, 12, org[2])
    rect(d, 16, 12, 17, 12, org[1])
    px(img, 18, 12, org[0])

    px(img, 4, 13, org[0])
    px(img, 5, 13, org[2])
    rect(d, 6, 13, 8, 13, org[3])
    rect(d, 9, 13, 11, 13, org[2])
    rect(d, 12, 13, 15, 13, org[1])
    px(img, 16, 13, fw[1])
    px(img, 17, 13, org[0])

    rect(d, 5, 14, 16, 14, org[0])

    # --- MIDDLE DEEP COPPER PAN (bowl x=2..19, y=6..10) ---
    for y in (6, 7):
        px(img, 2, y, org[0])
        px(img, 3, y, org[4])
        px(img, 18, y, org[2])
        px(img, 19, y, org[0])

    # Front rolled copper rim (y=8)
    px(img, 2, 8, org[0])
    rect(d, 3, 8, 4, 8, org[3])
    rect(d, 5, 8, 9, 8, org[5])
    rect(d, 10, 8, 14, 8, org[4])
    rect(d, 15, 8, 17, 8, org[3])
    px(img, 18, 8, org[2])
    px(img, 19, 8, org[0])

    # Deep exterior copper wall & nesting crease (y=9..10)
    px(img, 3, 9, org[0])
    rect(d, 4, 9, 5, 9, org[3])
    rect(d, 6, 9, 8, 9, org[4])
    rect(d, 9, 9, 12, 9, org[3])
    rect(d, 13, 9, 15, 9, org[2])
    rect(d, 16, 9, 17, 9, org[1])
    px(img, 18, 9, org[0])

    px(img, 4, 10, org[0])
    rect(d, 5, 10, 8, 10, org[2])
    rect(d, 9, 10, 14, 10, org[1])
    rect(d, 15, 10, 17, 10, org[0])

    # --- TOP DEEP COPPER PAN WITH OPEN BOWL (x=2..19, y=0..7) ---
    # Back rim outline & gleaming top lip (y=0..1)
    rect(d, 6, 0, 15, 0, org[0])
    rect(d, 4, 1, 5, 1, org[0])
    rect(d, 6, 1, 10, 1, org[5])
    rect(d, 11, 1, 14, 1, org[4])
    px(img, 15, 1, org[3])
    rect(d, 16, 1, 17, 1, org[0])

    # Open concave copper interior bowl (y=2..4: shaded inner top-left, bright inner right-bottom)
    px(img, 3, 2, org[0])
    px(img, 4, 2, org[4])
    rect(d, 5, 2, 8, 2, org[1])
    rect(d, 9, 2, 12, 2, org[2])
    rect(d, 13, 2, 15, 2, org[3])
    px(img, 16, 2, org[4])
    px(img, 17, 2, org[3])
    px(img, 18, 2, org[0])

    px(img, 2, 3, org[0])
    px(img, 3, 3, org[5])
    rect(d, 4, 3, 7, 3, fw[1])
    rect(d, 8, 3, 11, 3, org[1])
    rect(d, 12, 3, 14, 3, org[3])
    rect(d, 15, 3, 17, 3, org[4])
    px(img, 18, 3, org[2])
    px(img, 19, 3, org[0])

    px(img, 3, 4, org[0])
    px(img, 4, 4, org[5])
    rect(d, 5, 4, 7, 4, org[1])
    rect(d, 8, 4, 10, 4, org[2])
    rect(d, 11, 4, 13, 4, org[4])
    rect(d, 14, 4, 15, 4, org[5])
    rect(d, 16, 4, 17, 4, org[3])
    px(img, 18, 4, org[0])

    # Top pan front rolled copper rim (y=5)
    px(img, 3, 5, org[0])
    px(img, 4, 5, org[4])
    rect(d, 5, 5, 10, 5, org[5])
    rect(d, 11, 5, 14, 5, org[4])
    rect(d, 15, 5, 16, 5, org[3])
    px(img, 17, 5, org[2])
    px(img, 18, 5, org[0])

    # Top pan exterior copper wall & nesting crease (y=6..7)
    px(img, 3, 6, org[0])
    rect(d, 4, 6, 5, 6, org[3])
    rect(d, 6, 6, 8, 6, org[4])
    rect(d, 9, 6, 12, 6, org[3])
    rect(d, 13, 6, 15, 6, org[2])
    rect(d, 16, 6, 17, 6, org[1])
    px(img, 18, 6, org[0])

    px(img, 4, 7, org[0])
    rect(d, 5, 7, 8, 7, org[2])
    rect(d, 9, 7, 14, 7, org[1])
    rect(d, 15, 7, 17, 7, org[0])

    # --- THREE BROAD HANDLES SPREAD IN A FAN (x=18..30) ---
    # 1. Top pan handle fanning UP-RIGHT (to x=29, y=0..3)
    px(img, 18, 3, yel[5])  # brass bracket rivet
    px(img, 18, 4, org[3])
    for x in range(19, 23):
        px(img, x, 1, org[0])
        px(img, x, 2, org[5] if x < 21 else org[4])
        px(img, x, 3, org[3])
        px(img, x, 4, org[0])
    for x in range(23, 29):
        px(img, x, 0, org[0])
        px(img, x, 1, org[5] if x < 25 else (org[4] if x < 28 else org[3]))
        px(img, x, 2, org[3] if x < 27 else org[2])
        px(img, x, 3, org[0])
    px(img, 27, 2, org[0])  # hanging eye hole
    px(img, 29, 1, org[0])
    px(img, 29, 2, org[0])

    # 2. Middle pan handle fanning STRAIGHT-RIGHT (to x=30, y=6..9)
    px(img, 18, 7, org[3])
    px(img, 19, 6, org[0])
    px(img, 19, 7, yel[5])  # brass bracket rivet
    px(img, 19, 8, org[3])
    px(img, 19, 9, org[0])
    for x in range(20, 30):
        px(img, x, 6, org[0])
        px(img, x, 7, org[5] if x < 23 else (org[4] if x < 28 else org[3]))
        px(img, x, 8, org[3] if x < 26 else org[2])
        px(img, x, 9, org[0])
    px(img, 28, 7, org[0])  # hanging eye hole
    px(img, 30, 7, org[0])
    px(img, 30, 8, org[0])

    # 3. Bottom pan handle fanning DOWN-RIGHT (to x=29, y=12..15)
    px(img, 18, 11, yel[5])  # brass bracket rivet
    px(img, 18, 12, org[3])
    for x in range(19, 22):
        px(img, x, 10, org[0])
        px(img, x, 11, org[4])
        px(img, x, 12, org[3])
        px(img, x, 13, org[0])
    for x in range(22, 25):
        px(img, x, 11, org[0])
        px(img, x, 12, org[4])
        px(img, x, 13, org[2])
        px(img, x, 14, org[0])
    for x in range(25, 29):
        px(img, x, 12, org[0])
        px(img, x, 13, org[4] if x < 27 else org[3])
        px(img, x, 14, org[2])
        px(img, x, 15, org[0])
    px(img, 27, 14, org[0])  # hanging eye hole
    px(img, 29, 13, org[0])
    px(img, 29, 14, org[0])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 16)):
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
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-rhubarb-ribbon-pie": draw_rhubarb_ribbon_pie(),
        "fa-market-kiwi-basket": draw_kiwi_basket(),
        "fa-market-copper-bedpan-stack": draw_copper_bedpan_stack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 16))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()