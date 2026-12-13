import os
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vspan(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect_fill(draw, x1, y1, x2, y2, color):
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_copper_helmet_scoop():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cp = RAMPS["orange"]   # copper helmet
    cl = RAMPS["kuro"]     # black coal lumps
    st = RAMPS["steel"]    # iron handle collar
    wd = RAMPS["soil"]     # thick wooden grip
    sh = RAMPS["ink"]      # opaque contact shadow

    # Opaque grounded contact shadow beneath rounded helmet crown
    hspan(img, 6, 17, 14, sh[1])
    hspan(img, 7, 16, 15, sh[1])
    hspan(img, 8, 15, 15, sh[0])

    # Upside-down copper helmet dome (front face below overhanging flared brim)
    hspan(img, 8, 15, 14, cp[0])

    px(img, 7, 13, cp[0])
    hspan(img, 8, 10, 13, cp[2])
    hspan(img, 11, 15, 13, cp[1])
    px(img, 16, 13, cp[0])

    px(img, 6, 12, cp[0])
    hspan(img, 7, 9, 12, cp[3])
    hspan(img, 10, 13, 12, cp[2])
    hspan(img, 14, 16, 12, cp[1])
    px(img, 17, 12, cp[0])

    # Riveted helmet armor band across crown front face
    px(img, 5, 11, cp[0])
    px(img, 6, 11, cp[3])
    px(img, 7, 11, cp[5])
    px(img, 8, 11, cp[4])
    hspan(img, 9, 10, 11, cp[3])
    px(img, 11, 11, cp[5])
    hspan(img, 12, 13, 11, cp[2])
    px(img, 14, 11, cp[2])
    px(img, 15, 11, cp[4])
    hspan(img, 16, 17, 11, cp[1])
    px(img, 18, 11, cp[0])

    # Upper dome belly with specular copper highlight + under-brim shadow
    px(img, 5, 10, cp[0])
    hspan(img, 6, 7, 10, cp[4])
    px(img, 8, 10, cp[5])
    px(img, 9, 10, cp[4])
    hspan(img, 10, 13, 10, cp[3])
    hspan(img, 14, 16, 10, cp[2])
    hspan(img, 17, 18, 10, cp[1])
    px(img, 19, 10, cp[0])

    px(img, 4, 9, cp[0])
    hspan(img, 5, 9, 9, cp[2])
    hspan(img, 10, 18, 9, cp[1])
    px(img, 19, 9, cp[0])

    # Flared copper brim (top plane + left scooping spout + front rolled lip)
    hspan(img, 7, 16, 1, cp[0])

    hspan(img, 4, 6, 2, cp[0])
    hspan(img, 7, 12, 2, cp[3])
    hspan(img, 13, 16, 2, cp[2])
    hspan(img, 17, 18, 2, cp[0])

    hspan(img, 2, 3, 3, cp[0])
    hspan(img, 4, 6, 3, cp[4])
    hspan(img, 17, 18, 3, cp[2])
    px(img, 19, 3, cp[0])

    # Left flared scoop lip (x=1..5)
    px(img, 1, 4, cp[0])
    hspan(img, 2, 3, 4, cp[5])
    hspan(img, 4, 5, 4, cp[3])
    px(img, 18, 4, cp[2])
    px(img, 19, 4, cp[0])

    px(img, 1, 5, cp[0])
    px(img, 2, 5, cp[5])
    hspan(img, 3, 4, 5, cp[4])
    px(img, 18, 5, cp[3])
    px(img, 19, 5, cp[0])

    px(img, 1, 6, cp[0])
    px(img, 2, 6, cp[5])
    px(img, 3, 6, cp[4])
    px(img, 4, 6, cp[3])
    px(img, 17, 6, cp[3])
    px(img, 18, 6, cp[2])
    px(img, 19, 6, cp[0])

    # Dark cavity bed inside helmet bowl
    rect_fill(draw, 5, 3, 16, 6, cl[0])

    # Black faceted coal lumps piled inside the open flared brim
    # Lump 1 (back-left)
    hspan(img, 7, 8, 2, cl[0])
    px(img, 6, 3, cl[3])
    px(img, 7, 3, cl[4])
    px(img, 8, 3, cl[2])
    px(img, 9, 3, cl[0])
    px(img, 6, 4, cl[2])
    hspan(img, 7, 8, 4, cl[1])

    # Lump 2 (tall center peak breaking slightly over back rim)
    hspan(img, 10, 11, 1, cl[0])
    px(img, 9, 2, cl[0])
    px(img, 10, 2, cl[4])
    px(img, 11, 2, cl[3])
    px(img, 12, 2, cl[1])
    px(img, 13, 2, cl[0])
    px(img, 10, 3, cl[3])
    px(img, 11, 3, cl[2])
    px(img, 12, 3, cl[1])
    hspan(img, 10, 12, 4, cl[0])

    # Lump 3 (back-right)
    hspan(img, 14, 15, 2, cl[0])
    px(img, 13, 3, cl[0])
    px(img, 14, 3, cl[4])
    px(img, 15, 3, cl[3])
    px(img, 16, 3, cl[1])
    px(img, 14, 4, cl[2])
    hspan(img, 15, 16, 4, cl[1])

    # Lump 4 (front-left near scoop chute)
    px(img, 5, 4, cl[0])
    px(img, 6, 4, cl[4])
    px(img, 7, 4, cl[3])
    px(img, 8, 4, cl[0])
    px(img, 4, 5, cl[0])
    px(img, 5, 5, cl[3])
    px(img, 6, 5, cl[2])
    px(img, 7, 5, cl[1])
    px(img, 8, 5, cl[0])
    hspan(img, 5, 7, 6, cl[1])
    px(img, 8, 6, cl[0])

    # Lump 5 & 6 (front-center & front-right chunks)
    px(img, 9, 5, cl[3])
    px(img, 10, 5, cl[4])
    px(img, 11, 5, cl[3])
    px(img, 12, 5, cl[2])
    px(img, 13, 5, cl[0])
    px(img, 14, 5, cl[4])
    px(img, 15, 5, cl[2])
    px(img, 16, 5, cl[1])
    px(img, 9, 6, cl[2])
    hspan(img, 10, 11, 6, cl[1])
    px(img, 12, 6, cl[0])
    hspan(img, 13, 15, 6, cl[1])
    px(img, 16, 6, cl[0])

    # Front flared copper brim wrapping in front of the coal pile
    px(img, 2, 7, cp[0])
    hspan(img, 3, 10, 7, cp[5])
    hspan(img, 11, 15, 7, cp[4])
    hspan(img, 16, 18, 7, cp[3])
    px(img, 19, 7, cp[2])
    px(img, 20, 7, cp[0])

    px(img, 3, 8, cp[0])
    hspan(img, 4, 9, 8, cp[3])
    hspan(img, 10, 15, 8, cp[2])
    hspan(img, 16, 18, 8, cp[1])
    px(img, 19, 8, cp[0])

    # Riveted iron socket bracket joining wooden handle to helmet side
    hspan(img, 19, 21, 5, st[0])
    px(img, 19, 6, st[3])
    px(img, 20, 6, st[5])
    px(img, 21, 6, st[4])
    px(img, 19, 7, st[2])
    hspan(img, 20, 21, 7, st[3])
    px(img, 19, 8, st[1])
    hspan(img, 20, 21, 8, st[2])
    hspan(img, 19, 21, 9, st[1])
    hspan(img, 19, 21, 10, st[0])

    # Thick wooden grip projecting sideways (x=22..30, y=4..10) with turned end knob
    hspan(img, 28, 29, 4, wd[0])
    hspan(img, 22, 27, 5, wd[0])
    hspan(img, 28, 29, 5, wd[5])
    px(img, 30, 5, wd[0])

    # Lit top plane of wooden handle
    hspan(img, 22, 24, 6, wd[5])
    px(img, 25, 6, wd[4])
    hspan(img, 26, 28, 6, wd[5])
    px(img, 29, 6, wd[4])
    px(img, 30, 6, wd[0])

    # Upper-front cylinder curve
    hspan(img, 22, 26, 7, wd[4])
    px(img, 27, 7, wd[3])
    px(img, 28, 7, wd[4])
    px(img, 29, 7, wd[3])
    px(img, 30, 7, wd[0])

    # Lower-front shaded wood grain
    hspan(img, 22, 23, 8, wd[3])
    px(img, 24, 8, wd[2])
    hspan(img, 25, 26, 8, wd[3])
    px(img, 27, 8, wd[2])
    px(img, 28, 8, wd[3])
    px(img, 29, 8, wd[2])
    px(img, 30, 8, wd[0])

    # Underside shadow & bottom outline
    hspan(img, 22, 29, 9, wd[1])
    px(img, 30, 9, wd[0])
    hspan(img, 22, 29, 10, wd[0])

    return img


def draw_iron_handcart_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = RAMPS["steel"]    # iron wheels, push handle, chassis, footrest
    lt = RAMPS["cha"]      # square tufted saddle-leather seat
    br = RAMPS["yellow"]   # brass upholstery tacks
    sh = RAMPS["ink"]      # opaque contact shadows & recessed darks

    # 1. Low curved iron push handle behind the seat (y=2..8, x=9..22)
    hspan(img, 11, 20, 2, st[0])

    px(img, 10, 3, st[0])
    hspan(img, 11, 15, 3, st[6])
    hspan(img, 16, 18, 3, st[5])
    hspan(img, 19, 20, 3, st[4])
    px(img, 21, 3, st[0])

    px(img, 9, 4, st[0])
    px(img, 10, 4, st[5])
    px(img, 11, 4, st[4])
    hspan(img, 12, 19, 4, st[2])
    px(img, 20, 4, st[3])
    px(img, 21, 4, st[2])
    px(img, 22, 4, st[0])

    px(img, 9, 5, st[0])
    px(img, 10, 5, st[4])
    px(img, 11, 5, st[2])
    hspan(img, 12, 19, 5, st[0])
    px(img, 20, 5, st[3])
    px(img, 21, 5, st[1])
    px(img, 22, 5, st[0])

    for y in (6, 7):
        px(img, 9, y, st[0])
        px(img, 10, y, st[4])
        px(img, 11, y, st[2])
        px(img, 12, y, st[0])

        px(img, 19, y, st[0])
        px(img, 20, y, st[3])
        px(img, 21, y, st[1])
        px(img, 22, y, st[0])

    # 2. Square leather seat (x=8..23, y=8..20) + iron under-frame (y=21..22)
    hspan(img, 9, 22, 8, lt[0])
    px(img, 10, 8, st[3])
    px(img, 11, 8, st[1])
    px(img, 20, 8, st[2])
    px(img, 21, 8, st[1])

    # Top plane of square leather cushion (y=9..17)
    px(img, 8, 9, lt[0])
    hspan(img, 9, 16, 9, lt[6])
    hspan(img, 17, 21, 9, lt[5])
    px(img, 22, 9, lt[4])
    px(img, 23, 9, lt[0])

    for y in range(10, 17):
        px(img, 8, y, lt[0])
        px(img, 9, y, lt[5])
        for x in range(10, 22):
            px(img, x, y, lt[4] if (x + y <= 27) else lt[3])
        px(img, 22, y, lt[2])
        px(img, 23, y, lt[0])

    # Quilted creases and 4 tufted leather buttons on cushion top plane
    hspan(img, 13, 18, 11, lt[3])
    hspan(img, 13, 18, 15, lt[2])
    vspan(img, 12, 12, 14, lt[3])
    vspan(img, 19, 12, 14, lt[2])
    rect_fill(draw, 14, 12, 16, 13, lt[5])

    for bx, by in ((12, 11), (19, 11), (12, 15), (19, 15)):
        px(img, bx, by, lt[1])
        px(img, bx - 1, by, lt[2])
        px(img, bx, by - 1, lt[2])
        px(img, bx + 1, by, lt[5])
        px(img, bx, by + 1, lt[5])

    # Front rollover crest of leather pad
    px(img, 8, 17, lt[0])
    hspan(img, 9, 15, 17, lt[5])
    hspan(img, 16, 21, 17, lt[4])
    px(img, 22, 17, lt[3])
    px(img, 23, 17, lt[0])

    # Front vertical skirt of leather seat with brass tacks
    for y in (18, 19):
        px(img, 8, y, lt[0])
        hspan(img, 9, 15, y, lt[2])
        hspan(img, 16, 22, y, lt[1])
        px(img, 23, y, lt[0])
    for tx in (10, 13, 16, 19, 21):
        px(img, tx, 19, br[4])
    hspan(img, 8, 23, 20, lt[0])

    # Heavy iron seat frame underneath cushion
    px(img, 8, 21, st[0])
    px(img, 9, 21, st[5])
    hspan(img, 10, 15, 21, st[3])
    hspan(img, 16, 21, 21, st[2])
    px(img, 22, 21, st[4])
    px(img, 23, 21, st[0])
    hspan(img, 8, 23, 22, st[0])

    # 3. Two small spoked iron cartwheels flanking the seat (y=11..24)
    # Left cartwheel (x=1..7)
    hspan(img, 3, 6, 11, st[0])

    px(img, 2, 12, st[0])
    px(img, 3, 12, st[4])
    px(img, 4, 12, st[6])
    px(img, 5, 12, st[5])
    px(img, 6, 12, st[4])
    px(img, 7, 12, st[0])

    px(img, 2, 13, st[0])
    px(img, 3, 13, st[4])
    px(img, 4, 13, st[3])
    px(img, 5, 13, st[5])
    px(img, 6, 13, st[4])
    px(img, 7, 13, st[0])

    # Upper spoke window
    for y in (14, 15):
        px(img, 2, y, st[0])
        px(img, 3, y, sh[0])
        px(img, 4, y, st[0] if y == 14 else st[1])
        px(img, 5, y, st[5] if y == 14 else st[4])
        px(img, 6, y, st[4] if y == 14 else st[3])
        px(img, 7, y, st[0])
    px(img, 5, 15, st[6])

    # Protruding outer hubcap & axle connection (y=16..19)
    px(img, 1, 16, st[0])
    px(img, 2, 16, st[5])
    px(img, 3, 16, st[4])
    px(img, 4, 16, st[3])
    px(img, 5, 16, st[4])
    px(img, 6, 16, st[3])
    px(img, 7, 16, st[1])

    px(img, 1, 17, st[0])
    px(img, 2, 17, st[6])
    px(img, 3, 17, st[4])
    px(img, 4, 17, st[3])
    px(img, 5, 17, st[4])
    px(img, 6, 17, st[3])
    px(img, 7, 17, st[2])

    px(img, 1, 18, st[0])
    px(img, 2, 18, st[3])
    px(img, 3, 18, st[2])
    px(img, 4, 18, st[2])
    px(img, 5, 18, st[3])
    px(img, 6, 18, st[2])
    px(img, 7, 18, st[1])

    px(img, 1, 19, st[0])
    hspan(img, 2, 3, 19, st[1])
    px(img, 4, 19, st[2])
    px(img, 5, 19, st[4])
    px(img, 6, 19, st[2])
    px(img, 7, 19, st[0])

    # Lower spoke window
    for y in (20, 21):
        px(img, 2, y, st[0])
        px(img, 3, y, sh[0])
        px(img, 4, y, st[0] if y == 20 else st[1])
        px(img, 5, y, st[3] if y == 20 else st[2])
        px(img, 6, y, st[2] if y == 20 else st[1])
        px(img, 7, y, st[0])

    px(img, 2, 22, st[0])
    px(img, 3, 22, st[2])
    px(img, 4, 22, st[1])
    px(img, 5, 22, st[2])
    px(img, 6, 22, st[1])
    px(img, 7, 22, st[0])

    px(img, 2, 23, st[0])
    hspan(img, 3, 6, 23, st[1])
    px(img, 7, 23, st[0])
    hspan(img, 3, 6, 24, st[0])

    # Left wheel contact shadow
    px(img, 2, 25, sh[1])
    hspan(img, 3, 5, 25, sh[0])

    # Right cartwheel (x=24..30)
    hspan(img, 25, 28, 11, st[0])

    px(img, 24, 12, st[0])
    px(img, 25, 12, st[5])
    px(img, 26, 12, st[4])
    px(img, 27, 12, st[3])
    px(img, 28, 12, st[3])
    px(img, 29, 12, st[0])

    px(img, 24, 13, st[0])
    px(img, 25, 13, st[4])
    px(img, 26, 13, st[3])
    px(img, 27, 13, st[3])
    px(img, 28, 13, st[2])
    px(img, 29, 13, st[0])

    for y in (14, 15):
        px(img, 24, y, st[0])
        px(img, 25, y, st[4] if y == 14 else st[3])
        px(img, 26, y, st[3] if y == 14 else st[2])
        px(img, 27, y, st[0] if y == 14 else st[1])
        px(img, 28, y, sh[0])
        px(img, 29, y, st[0])
    px(img, 25, 15, st[5])

    px(img, 24, 16, st[1])
    px(img, 25, 16, st[3])
    px(img, 26, 16, st[2])
    px(img, 27, 16, st[2])
    px(img, 28, 16, st[4])
    px(img, 29, 16, st[3])
    px(img, 30, 16, st[0])

    px(img, 24, 17, st[2])
    px(img, 25, 17, st[3])
    px(img, 26, 17, st[2])
    px(img, 27, 17, st[2])
    px(img, 28, 17, st[3])
    px(img, 29, 17, st[4])
    px(img, 30, 17, st[0])

    px(img, 24, 18, st[1])
    px(img, 25, 18, st[2])
    px(img, 26, 18, st[1])
    px(img, 27, 18, st[1])
    px(img, 28, 18, st[2])
    px(img, 29, 18, st[2])
    px(img, 30, 18, st[0])

    px(img, 24, 19, st[0])
    px(img, 25, 19, st[3])
    px(img, 26, 19, st[1])
    px(img, 27, 19, st[1])
    hspan(img, 28, 29, 19, st[1])
    px(img, 30, 19, st[0])

    for y in (20, 21):
        px(img, 24, y, st[0])
        px(img, 25, y, st[2])
        px(img, 26, y, st[1])
        px(img, 27, y, st[0] if y == 20 else st[1])
        px(img, 28, y, sh[0])
        px(img, 29, y, st[0])

    px(img, 24, 22, st[0])
    hspan(img, 25, 26, 22, st[1])
    px(img, 27, 22, st[2])
    px(img, 28, 22, st[1])
    px(img, 29, 22, st[0])

    px(img, 24, 23, st[0])
    hspan(img, 25, 28, 23, st[1])
    px(img, 29, 23, st[0])
    hspan(img, 25, 28, 24, st[0])

    # Right wheel contact shadow
    hspan(img, 26, 28, 25, sh[0])
    px(img, 29, 25, sh[1])

    # 4. Angled struts + broad footrest projecting in front (x=6..25, y=23..30)
    px(img, 9, 23, st[0])
    px(img, 10, 23, st[4])
    px(img, 11, 23, st[2])
    px(img, 12, 23, st[0])
    hspan(img, 13, 18, 23, sh[0])
    px(img, 19, 23, st[0])
    px(img, 20, 23, st[3])
    px(img, 21, 23, st[1])
    px(img, 22, 23, st[0])

    # Back outline of broad footrest plate with strut welds
    hspan(img, 7, 24, 24, st[0])
    px(img, 10, 24, st[4])
    px(img, 11, 24, st[2])
    px(img, 20, 24, st[3])
    px(img, 21, 24, st[1])

    # Ribbed top plane of broad footrest (y=25..27)
    px(img, 6, 25, st[0])
    px(img, 7, 25, st[5])
    hspan(img, 8, 23, 25, st[4])
    for rx in (9, 12, 15, 18, 21):
        px(img, rx, 25, st[5])
        px(img, rx + 1, 25, st[2])
    px(img, 24, 25, st[3])
    px(img, 25, 25, st[0])

    px(img, 6, 26, st[0])
    px(img, 7, 26, st[5])
    hspan(img, 8, 23, 26, st[3])
    for rx in (10, 13, 16, 19, 22):
        px(img, rx, 26, st[5])
        px(img, rx + 1, 26, st[2])
    px(img, 24, 26, st[3])
    px(img, 25, 26, st[0])

    px(img, 6, 27, st[0])
    hspan(img, 7, 15, 27, st[5])
    hspan(img, 16, 24, 27, st[4])
    px(img, 25, 27, st[0])

    # Thick front vertical face of footrest (y=28..29) + contact shadow (y=30)
    px(img, 6, 28, st[0])
    hspan(img, 7, 15, 28, st[2])
    hspan(img, 16, 24, 28, st[1])
    px(img, 25, 28, st[0])

    px(img, 6, 29, sh[1])
    hspan(img, 7, 24, 29, st[0])
    px(img, 25, 29, sh[1])

    px(img, 6, 30, sh[1])
    hspan(img, 7, 24, 30, sh[0])
    px(img, 25, 30, sh[1])

    return img


def draw_giants_brass_tap_handle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    br = RAMPS["yellow"]   # heavy cast & polished brass
    sh = RAMPS["ink"]      # opaque contact shadow

    # Opaque contact shadow beneath central square socket
    hspan(img, 9, 10, 14, sh[1])
    hspan(img, 21, 22, 14, sh[1])
    hspan(img, 8, 9, 15, sh[1])
    hspan(img, 10, 21, 15, sh[0])
    hspan(img, 22, 23, 15, sh[1])

    # 1. Square socket at bottom center (x=11..20, y=9..14)
    px(img, 11, 9, br[0])
    hspan(img, 12, 15, 9, br[4])
    hspan(img, 16, 19, 9, br[3])
    px(img, 20, 9, br[0])

    px(img, 11, 10, br[0])
    hspan(img, 12, 16, 10, br[4])
    hspan(img, 17, 19, 10, br[3])
    px(img, 20, 10, br[0])

    # Boxy vertical front face of square socket with recessed square stem keyway
    for y in (11, 12, 13):
        px(img, 11, y, br[0])
        px(img, 12, y, br[3])
        px(img, 13, y, br[2])
        px(img, 18, y, br[2])
        px(img, 19, y, br[1])
        px(img, 20, y, br[0])
    hspan(img, 14, 17, 11, br[1])
    for y in (12, 13):
        px(img, 14, y, br[0])
        hspan(img, 15, 16, y, br[1])
        px(img, 17, y, br[0])
    hspan(img, 11, 20, 14, br[0])

    # 2. Left thick paddle-shaped wing rising outward (x=1..12, y=1..10)
    # Top plane of rising left paddle
    hspan(img, 3, 7, 1, br[0])

    px(img, 2, 2, br[0])
    hspan(img, 3, 6, 2, br[5])
    px(img, 7, 2, br[4])
    hspan(img, 8, 9, 2, br[0])

    px(img, 1, 3, br[0])
    hspan(img, 2, 3, 3, br[5])
    hspan(img, 4, 9, 3, br[4])
    px(img, 10, 3, br[0])

    px(img, 1, 4, br[0])
    hspan(img, 2, 3, 4, br[4])
    hspan(img, 4, 6, 4, br[3])  # sculpted grip dish on paddle top
    hspan(img, 7, 9, 4, br[4])
    hspan(img, 10, 11, 4, br[0])

    px(img, 1, 5, br[0])
    hspan(img, 2, 7, 5, br[5])
    hspan(img, 8, 11, 5, br[4])

    px(img, 1, 6, br[0])
    hspan(img, 2, 6, 6, br[5])
    hspan(img, 7, 9, 6, br[4])
    hspan(img, 10, 11, 6, br[3])

    # Thick front vertical face of left paddle wing (y=7..10)
    px(img, 1, 7, br[0])
    hspan(img, 2, 8, 7, br[3])
    hspan(img, 9, 11, 7, br[3])

    px(img, 1, 8, br[0])
    hspan(img, 2, 8, 8, br[2])
    hspan(img, 9, 11, 8, br[2])

    px(img, 2, 9, br[0])
    hspan(img, 3, 10, 9, br[1])

    hspan(img, 3, 10, 10, br[0])

    # 3. Right thick paddle-shaped wing rising outward (x=19..30, y=1..10)
    # Top plane of rising right paddle
    hspan(img, 24, 28, 1, br[0])

    hspan(img, 22, 23, 2, br[0])
    hspan(img, 24, 27, 2, br[4])
    px(img, 28, 2, br[3])
    px(img, 29, 2, br[0])

    px(img, 21, 3, br[0])
    hspan(img, 22, 25, 3, br[4])
    hspan(img, 26, 29, 3, br[3])
    px(img, 30, 3, br[0])

    hspan(img, 20, 21, 4, br[0])
    hspan(img, 22, 24, 4, br[4])
    hspan(img, 25, 27, 4, br[2])  # sculpted grip dish on right paddle top
    hspan(img, 28, 29, 4, br[3])
    px(img, 30, 4, br[0])

    hspan(img, 20, 23, 5, br[3])
    hspan(img, 24, 27, 5, br[4])
    hspan(img, 28, 29, 5, br[3])
    px(img, 30, 5, br[0])

    hspan(img, 20, 23, 6, br[3])
    hspan(img, 24, 28, 6, br[4])
    px(img, 29, 6, br[3])
    px(img, 30, 6, br[0])

    # Thick front vertical face of right paddle wing (y=7..10)
    hspan(img, 20, 22, 7, br[2])
    hspan(img, 23, 27, 7, br[3])
    hspan(img, 28, 29, 7, br[2])
    px(img, 30, 7, br[0])

    hspan(img, 20, 22, 8, br[1])
    hspan(img, 23, 27, 8, br[2])
    hspan(img, 28, 29, 8, br[1])
    px(img, 30, 8, br[0])

    hspan(img, 21, 28, 9, br[1])
    px(img, 29, 9, br[0])

    hspan(img, 21, 28, 10, br[0])

    # 4. Polished central cap rising between the two wings (x=12..19, y=3..8)
    hspan(img, 14, 17, 3, br[0])

    px(img, 13, 4, br[0])
    hspan(img, 14, 15, 4, br[5])
    hspan(img, 16, 17, 4, br[4])
    px(img, 18, 4, br[0])

    px(img, 12, 5, br[0])
    hspan(img, 13, 15, 5, br[5])
    hspan(img, 16, 17, 5, br[4])
    px(img, 18, 5, br[3])
    px(img, 19, 5, br[0])

    px(img, 12, 6, br[0])
    hspan(img, 13, 14, 6, br[4])
    hspan(img, 15, 17, 6, br[3])
    px(img, 18, 6, br[2])
    px(img, 19, 6, br[0])

    px(img, 12, 7, br[1])
    hspan(img, 13, 14, 7, br[5])
    hspan(img, 15, 16, 7, br[3])
    hspan(img, 17, 18, 7, br[2])
    px(img, 19, 7, br[1])

    px(img, 12, 8, br[0])
    hspan(img, 13, 14, 8, br[2])
    hspan(img, 15, 18, 8, br[1])
    px(img, 19, 8, br[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-helmet-scoop", (32, 16), draw_copper_helmet_scoop()),
        ("fa-iron-handcart-seat", (32, 32), draw_iron_handcart_seat()),
        ("fa-giants-brass-tap-handle", (32, 16), draw_giants_brass_tap_handle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()