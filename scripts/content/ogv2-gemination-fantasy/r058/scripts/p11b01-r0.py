import os
import random
import sys
from PIL import Image

random.seed(42)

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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def vline(px, w, h, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, color)


def rect(px, w, h, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, w, h, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_letterbox():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asp = PAL["asphalt"]
    stn = PAL["stone"]
    wd = PAL["wood"]
    stl = PAL["steel"]
    cha = PAL["cha"]
    crm = PAL["cream"]
    red = PAL["red"]

    # 1. Soft opaque ground contact shadow
    hline(px, w, h, 8, 19, 43, asp[2])
    hline(px, w, h, 6, 21, 44, asp[2])
    hline(px, w, h, 8, 19, 44, asp[1])
    hline(px, w, h, 10, 17, 44, asp[0])
    hline(px, w, h, 6, 21, 45, asp[2])
    hline(px, w, h, 8, 19, 45, asp[1])
    hline(px, w, h, 10, 17, 45, asp[0])
    hline(px, w, h, 8, 19, 46, asp[2])

    # 2. Stone post collar plinth (3/4 top plane y=39..41, front y=42..44)
    hline(px, w, h, 9, 18, 39, stn[0])
    for y in (40, 41, 42, 43):
        put(px, w, h, 8, y, stn[0])
        put(px, w, h, 19, y, stn[0])
    hline(px, w, h, 9, 13, 40, stn[5])
    hline(px, w, h, 14, 18, 40, stn[4])
    hline(px, w, h, 9, 14, 41, stn[5])
    hline(px, w, h, 15, 18, 41, stn[3])
    # Plinth front face
    hline(px, w, h, 9, 11, 42, stn[4])
    hline(px, w, h, 12, 15, 42, stn[3])
    hline(px, w, h, 16, 18, 42, stn[2])
    put(px, w, h, 14, 42, stn[1])
    hline(px, w, h, 9, 11, 43, stn[3])
    hline(px, w, h, 12, 15, 43, stn[2])
    hline(px, w, h, 16, 18, 43, stn[1])
    put(px, w, h, 14, 43, stn[1])
    hline(px, w, h, 9, 18, 44, stn[0])

    # 3. Oak wooden post (x=10..17, y=29..41) & diagonal wooden support brackets
    vline(px, w, h, 10, 29, 40, wd[0])
    vline(px, w, h, 17, 29, 40, wd[0])
    hline(px, w, h, 11, 16, 41, wd[0])

    for y in range(31, 41):
        put(px, w, h, 11, y, wd[5])
        put(px, w, h, 12, y, wd[4])
        put(px, w, h, 13, y, wd[4])
        put(px, w, h, 14, y, wd[3])
        put(px, w, h, 15, y, wd[2])
        put(px, w, h, 16, y, wd[1])

    # Wood grain highlights and dark streaks
    vline(px, w, h, 11, 32, 36, wd[6])
    vline(px, w, h, 12, 35, 38, wd[3])
    vline(px, w, h, 14, 32, 34, wd[2])
    vline(px, w, h, 13, 37, 39, wd[3])

    # Cast shadow directly beneath iron letterbox
    for y in (29, 30):
        put(px, w, h, 11, y, wd[2])
        put(px, w, h, 12, y, wd[1])
        put(px, w, h, 13, y, wd[1])
        put(px, w, h, 14, y, wd[1])
        put(px, w, h, 15, y, wd[0])
        put(px, w, h, 16, y, wd[0])

    # Post iron bolts
    put(px, w, h, 12, 32, stl[5])
    put(px, w, h, 12, 33, stl[1])
    put(px, w, h, 14, 38, stl[4])
    put(px, w, h, 14, 39, stl[1])

    # Left diagonal oak bracket (x=6..9, y=29..33)
    put(px, w, h, 6, 29, wd[0])
    put(px, w, h, 7, 29, wd[3])
    put(px, w, h, 8, 29, wd[2])
    put(px, w, h, 9, 29, wd[1])
    put(px, w, h, 6, 30, wd[0])
    put(px, w, h, 7, 30, wd[5])
    put(px, w, h, 8, 30, wd[4])
    put(px, w, h, 9, 30, wd[3])
    put(px, w, h, 7, 31, wd[0])
    put(px, w, h, 8, 31, wd[5])
    put(px, w, h, 9, 31, wd[3])
    put(px, w, h, 8, 32, wd[0])
    put(px, w, h, 9, 32, wd[4])
    put(px, w, h, 9, 33, wd[0])

    # Right diagonal oak bracket (x=18..21, y=29..33)
    put(px, w, h, 18, 29, wd[1])
    put(px, w, h, 19, 29, wd[1])
    put(px, w, h, 20, 29, wd[2])
    put(px, w, h, 21, 29, wd[0])
    put(px, w, h, 18, 30, wd[2])
    put(px, w, h, 19, 30, wd[2])
    put(px, w, h, 20, 30, wd[1])
    put(px, w, h, 21, 30, wd[0])
    put(px, w, h, 18, 31, wd[2])
    put(px, w, h, 19, 31, wd[1])
    put(px, w, h, 20, 31, wd[0])
    put(px, w, h, 18, 32, wd[1])
    put(px, w, h, 19, 32, wd[0])
    put(px, w, h, 18, 33, wd[0])

    # 4. Plain rectangular iron letterbox (x=3..24, y=2..28)
    # Outer steel[0] outline
    hline(px, w, h, 3, 24, 2, stl[0])
    hline(px, w, h, 3, 24, 28, stl[0])
    vline(px, w, h, 3, 2, 28, stl[0])
    vline(px, w, h, 24, 2, 28, stl[0])

    # Top plane (y=3..9, ~30% of box height)
    for y in range(3, 9):
        for x in range(4, 24):
            if x <= 5 or (y <= 4 and x <= 13):
                c = stl[5]
            elif x <= 16:
                c = stl[4]
            elif x <= 21:
                c = stl[3]
            else:
                c = stl[2]
            put(px, w, h, x, y, c)
    # Top-left specular highlight and subtle top lid seam
    hline(px, w, h, 5, 10, 3, stl[6])
    hline(px, w, h, 6, 20, 6, stl[3])
    hline(px, w, h, 6, 15, 7, stl[5])

    # Front-top horizontal ridge separating top plane and front face
    hline(px, w, h, 4, 12, 9, stl[6])
    hline(px, w, h, 13, 19, 9, stl[5])
    hline(px, w, h, 20, 23, 9, stl[4])

    # Front face base fill (y=10..27, x=4..23)
    for y in range(10, 28):
        for x in range(4, 24):
            if x == 4:
                c = stl[4]
            elif x <= 14 and y <= 20:
                c = stl[3]
            elif x <= 20:
                c = stl[2]
            elif x <= 22:
                c = stl[2] if y <= 16 else stl[1]
            else:
                c = stl[1]
            put(px, w, h, x, y, c)
    hline(px, w, h, 4, 23, 27, stl[1])

    # Recessed lower front door panel (x=5..22, y=16..26)
    hline(px, w, h, 5, 21, 16, stl[1])
    vline(px, w, h, 5, 16, 26, stl[1])
    hline(px, w, h, 6, 17, 26, stl[4])
    hline(px, w, h, 18, 22, 26, stl[3])
    vline(px, w, h, 22, 16, 25, stl[3])
    rect(px, w, h, 6, 17, 21, 25, stl[2])
    rect(px, w, h, 6, 17, 11, 20, stl[3])

    # Carved hammer emblem on lower front panel (x=10..18, y=19..25)
    # Broad horizontal hammerhead (x=10..17, y=19..21)
    hline(px, w, h, 10, 14, 19, stl[6])
    hline(px, w, h, 15, 17, 19, stl[5])
    put(px, w, h, 18, 19, stl[1])

    put(px, w, h, 10, 20, stl[6])
    hline(px, w, h, 11, 15, 20, stl[4])
    hline(px, w, h, 16, 17, 20, stl[3])
    put(px, w, h, 18, 20, stl[0])

    put(px, w, h, 10, 21, stl[5])
    hline(px, w, h, 11, 12, 21, stl[3])
    hline(px, w, h, 13, 14, 21, stl[4])
    hline(px, w, h, 15, 17, 21, stl[3])
    put(px, w, h, 18, 21, stl[0])

    # Carved under-shadow flanking vertical handle
    hline(px, w, h, 10, 12, 22, stl[0])
    hline(px, w, h, 15, 18, 22, stl[0])

    # Vertical hammer handle (x=13..14, y=22..25)
    for y in range(22, 26):
        put(px, w, h, 13, y, stl[5])
        put(px, w, h, 14, y, stl[3])
        put(px, w, h, 15, y, stl[0])
    hline(px, w, h, 13, 15, 26, stl[1])

    # 5. Hinged bronze/copper weather flap over upper mail slot (x=5..22, y=10..12)
    put(px, w, h, 5, 10, cha[0])
    put(px, w, h, 22, 10, cha[0])
    hline(px, w, h, 6, 21, 10, cha[2])
    # 3-knuckle piano hinge sleeves (avoids 2-dot symmetry)
    for hx in (6, 7, 13, 14, 20, 21):
        put(px, w, h, hx, 10, cha[5])

    put(px, w, h, 5, 11, cha[0])
    hline(px, w, h, 6, 11, 11, cha[6])
    hline(px, w, h, 12, 17, 11, cha[5])
    hline(px, w, h, 18, 21, 11, cha[4])
    put(px, w, h, 22, 11, cha[0])

    put(px, w, h, 5, 12, cha[0])
    hline(px, w, h, 6, 13, 12, cha[4])
    hline(px, w, h, 14, 19, 12, cha[3])
    hline(px, w, h, 20, 21, 12, cha[2])
    put(px, w, h, 22, 12, cha[0])

    # Dark mail slot opening under flap
    hline(px, w, h, 6, 21, 13, stl[0])
    hline(px, w, h, 16, 21, 14, stl[0])
    hline(px, w, h, 16, 21, 15, stl[4])

    # 6. Cream envelope protruding asymmetrically from left half of slot (x=6..15, y=13..17)
    vline(px, w, h, 6, 13, 17, crm[0])
    vline(px, w, h, 15, 13, 17, crm[0])
    hline(px, w, h, 6, 15, 17, crm[0])

    hline(px, w, h, 7, 13, 13, crm[3])
    put(px, w, h, 14, 13, crm[2])

    put(px, w, h, 7, 14, crm[6])
    put(px, w, h, 8, 14, crm[2])
    hline(px, w, h, 9, 12, 14, crm[6])
    put(px, w, h, 13, 14, crm[2])
    put(px, w, h, 14, 14, crm[5])

    hline(px, w, h, 7, 8, 15, crm[6])
    put(px, w, h, 9, 15, crm[2])
    put(px, w, h, 10, 15, red[4])
    put(px, w, h, 11, 15, red[2])
    put(px, w, h, 12, 15, crm[2])
    hline(px, w, h, 13, 14, 15, crm[5])

    hline(px, w, h, 7, 10, 16, crm[5])
    hline(px, w, h, 11, 14, 16, crm[4])

    # Drop shadow under protruding envelope
    hline(px, w, h, 7, 15, 18, stl[1])

    # 7. Small red mailbox signal flag on the right side (x=25..30, y=4..19)
    # Pivot bracket attached to right wall
    put(px, w, h, 25, 17, stl[0])
    put(px, w, h, 25, 18, stl[4])
    put(px, w, h, 25, 19, stl[0])

    # Vertical flag staff
    vline(px, w, h, 25, 4, 16, red[0])
    vline(px, w, h, 26, 5, 11, red[4])
    vline(px, w, h, 26, 12, 16, red[3])
    vline(px, w, h, 26, 17, 18, red[2])
    put(px, w, h, 26, 19, red[0])
    vline(px, w, h, 27, 9, 18, red[0])

    # Flag banner at top (x=25..30, y=4..9)
    hline(px, w, h, 25, 29, 4, red[0])
    vline(px, w, h, 30, 5, 8, red[0])
    hline(px, w, h, 27, 29, 9, red[0])

    hline(px, w, h, 26, 27, 5, red[5])
    hline(px, w, h, 28, 29, 5, red[4])
    put(px, w, h, 26, 6, red[5])
    hline(px, w, h, 27, 28, 6, red[4])
    put(px, w, h, 29, 6, red[3])
    hline(px, w, h, 26, 27, 7, red[3])
    hline(px, w, h, 28, 29, 7, red[2])
    put(px, w, h, 26, 8, red[3])
    hline(px, w, h, 27, 29, 8, red[1])

    return img


def draw_runner_curl(px, w, h, ox, oy, shades):
    """Draw a broad curled iron runner tip offset by (ox, oy)."""
    s0, s1, s2, s3, s4, s5 = shades
    pattern = {
        (41, 15): s0, (42, 15): s0, (43, 15): s0,
        (40, 16): s0, (41, 16): s4, (42, 16): s5, (43, 16): s5, (44, 16): s0,
        (40, 17): s3, (41, 17): s2, (42, 17): s3, (43, 17): s3, (44, 17): s4, (45, 17): s0,
        (40, 18): s4, (41, 18): s3, (42, 18): s0, (43, 18): s0, (44, 18): s4, (45, 18): s0,
        (40, 19): s0, (41, 19): s0, (42, 19): s0,               (44, 19): s3, (45, 19): s2, (46, 19): s0,
                                                                 (44, 20): s3, (45, 20): s2, (46, 20): s0,
                                                   (43, 21): s0, (44, 21): s2, (45, 21): s1, (46, 21): s0,
                                                   (43, 22): s4, (44, 22): s2, (45, 22): s0,
                                     (42, 23): s0, (43, 23): s3, (44, 23): s0,
                       (41, 24): s0, (42, 24): s4, (43, 24): s1, (44, 24): s0,
        (39, 25): s0,  (40, 25): s0, (41, 25): s4, (42, 25): s2, (43, 25): s0,
        (38, 26): s0,  (39, 26): s4, (40, 26): s4, (41, 26): s3, (42, 26): s0,
        (37, 27): s0,  (38, 27): s4, (39, 27): s3, (40, 27): s2, (41, 27): s0,
        (37, 28): s3,  (38, 28): s3, (39, 28): s0, (40, 28): s0,
        (37, 29): s0,  (38, 29): s0,
    }
    for (x, y), col in pattern.items():
        put(px, w, h, x + ox, y + oy, col)


def draw_barrel_sled():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asp = PAL["asphalt"]
    stl = PAL["steel"]
    cdr = PAL["cedar"]
    wd = PAL["wood"]
    dwd = PAL["darkwood"]
    brk = PAL["brick"]

    # 1. Opaque ground contact shadow under flat sled runners (leaves front curls elevated)
    hline(px, w, h, 6, 34, 23, asp[2])
    hline(px, w, h, 7, 36, 24, asp[1])
    hline(px, w, h, 8, 37, 27, asp[2])
    hline(px, w, h, 9, 39, 28, asp[1])
    hline(px, w, h, 10, 39, 29, asp[1])
    hline(px, w, h, 12, 37, 29, asp[0])
    hline(px, w, h, 10, 38, 30, asp[2])
    hline(px, w, h, 13, 36, 30, asp[1])

    # 2. Far broad iron runner (offset -5, -6 in 3/4 depth, slightly darker steel shades)
    # Rear far runner tail peeking left
    put(px, w, h, 4, 20, stl[0])
    put(px, w, h, 5, 20, stl[0])
    put(px, w, h, 5, 21, stl[3])
    put(px, w, h, 5, 22, stl[0])
    hline(px, w, h, 6, 11, 21, stl[0])
    hline(px, w, h, 6, 11, 22, stl[3])
    hline(px, w, h, 6, 11, 23, stl[0])
    # Far rear stanchion
    put(px, w, h, 7, 19, stl[0])
    put(px, w, h, 8, 19, stl[3])
    put(px, w, h, 9, 19, stl[0])
    put(px, w, h, 7, 20, stl[0])
    put(px, w, h, 8, 20, stl[2])
    put(px, w, h, 9, 20, stl[0])

    # Far runner emerging at front and curling above the ground
    draw_runner_curl(
        px, w, h, -5, -6,
        (stl[0], stl[1], stl[2], stl[3], stl[4], stl[5])
    )

    # 3. Low wooden sled platform / deck (3/4 top plane y=15..21, front rail y=22..23)
    for dy in range(0, 7):
        y = 15 + dy
        x0 = 5 + dy
        x1 = 35 + dy
        for x in range(x0, x1 + 1):
            if dy == 0:
                c = cdr[0]
            elif x == x0 or x == x1:
                c = cdr[0]
            elif dy == 6:
                c = cdr[5] if x < 34 else cdr[4]
            elif dy in (2, 4):
                c = cdr[2]  # horizontal sled plank seams
            else:
                c = cdr[4] if x < 33 else cdr[3]
            put(px, w, h, x, y, c)

    # Footrest batten across exposed front wooden sled deck
    for dy in range(1, 6):
        put(px, w, h, 32 + dy, 15 + dy, wd[2])
        put(px, w, h, 33 + dy, 15 + dy, cdr[5])

    # Front/near vertical side rail of wooden sled deck (y=22..23, x=11..41)
    put(px, w, h, 11, 22, cdr[0])
    hline(px, w, h, 12, 26, 22, cdr[3])
    hline(px, w, h, 27, 36, 22, cdr[2])
    hline(px, w, h, 37, 40, 22, cdr[1])
    put(px, w, h, 41, 22, cdr[0])
    hline(px, w, h, 11, 41, 23, cdr[0])

    # Front wooden crossbar joining the two curled iron runners
    for i in range(5):
        bx = 37 + i
        by = 13 + i
        put(px, w, h, bx, by, wd[0])
        put(px, w, h, bx + 1, by, wd[4])
        put(px, w, h, bx, by + 1, wd[2])

    # 4. Three vertical iron runner stanchions (y=24..26) with open gap between deck and runner
    for sx, core in ((14, stl[4]), (24, stl[4]), (34, stl[3])):
        for sy in range(24, 27):
            put(px, w, h, sx, sy, stl[0])
            put(px, w, h, sx + 1, sy, core if sy < 26 else stl[3])
            put(px, w, h, sx + 2, sy, stl[0])

    # Near broad iron runner horizontal ground blade (x=8..37, y=25..29)
    put(px, w, h, 8, 25, stl[0])
    put(px, w, h, 9, 25, stl[0])
    put(px, w, h, 9, 26, stl[4])
    put(px, w, h, 9, 27, stl[0])
    put(px, w, h, 10, 26, stl[0])
    put(px, w, h, 10, 27, stl[5])
    put(px, w, h, 10, 28, stl[0])

    hline(px, w, h, 11, 36, 27, stl[0])
    # Blend stanchions seamlessly into top of runner blade
    for sx in (15, 25, 35):
        put(px, w, h, sx, 27, stl[4])
    hline(px, w, h, 11, 25, 28, stl[5])
    hline(px, w, h, 26, 36, 28, stl[4])
    hline(px, w, h, 14, 19, 28, stl[6])
    hline(px, w, h, 11, 36, 29, stl[0])

    # Near front broad iron runner curling above the ground (x=37..46, y=15..29)
    draw_runner_curl(
        px, w, h, 0, 0,
        (stl[0], stl[2], stl[3], stl[4], stl[5], stl[6])
    )

    # 5. Half barrel lying horizontally on sled deck as a seat (x=14..32, y=9..20)
    # Darkwood cradle chocks anchoring curved barrel bottom to flat sled deck
    hline(px, w, h, 16, 18, 20, dwd[1])
    hline(px, w, h, 29, 31, 20, dwd[1])

    # Curved lower half-barrel wooden body (y=15..20, x=15..32)
    for y in range(15, 21):
        for x in range(15, 33):
            # Rounded cylindrical barrel bilge contour at left/right ends
            if y == 20 and (x <= 17 or x >= 30):
                continue
            if y == 19 and (x == 15 or x == 32):
                continue
            # Outline along bottom and curved ends
            is_outline = (
                (x == 15 and y <= 18)
                or (x == 32 and y <= 18)
                or (y == 19 and x in (16, 17, 30, 31))
                or (y == 20 and 18 <= x <= 29)
            )
            if is_outline:
                put(px, w, h, x, y, wd[0])
            elif y == 17:
                put(px, w, h, x, y, wd[1])  # horizontal barrel stave seam
            elif y <= 16:
                put(px, w, h, x, y, wd[5] if x <= 25 else wd[4])
            elif y == 18:
                put(px, w, h, x, y, wd[4] if x <= 25 else wd[3])
            else:
                put(px, w, h, x, y, wd[2])

    # Two vertical curved iron barrel hoops strapping the lying half-barrel (x=19..20, x=27..28)
    for hx in (19, 27):
        put(px, w, h, hx, 15, stl[5])
        put(px, w, h, hx + 1, 15, stl[4])
        put(px, w, h, hx, 16, stl[6])  # bright rivet highlight
        put(px, w, h, hx + 1, 16, stl[3])
        put(px, w, h, hx, 17, stl[3])
        put(px, w, h, hx + 1, 17, stl[2])
        put(px, w, h, hx, 18, stl[4])
        put(px, w, h, hx + 1, 18, stl[3])
        put(px, w, h, hx, 19, stl[2])
        put(px, w, h, hx + 1, 19, stl[1])
        put(px, w, h, hx, 20, stl[0])
        put(px, w, h, hx + 1, 20, stl[0])

    # Open 3/4 top plane of lying half-barrel + padded oxblood leather seat (y=9..15)
    for dy in range(0, 7):
        y = 9 + dy
        x0 = 12 + (dy // 2)
        x1 = 29 + (dy // 2)
        for x in range(x0, x1 + 1):
            if dy == 0:
                put(px, w, h, x, y, wd[0])
            elif dy == 6:
                if x == x0 or x == x1:
                    put(px, w, h, x, y, wd[0])
                else:
                    put(px, w, h, x, y, wd[5] if x <= 26 else wd[4])
            elif x == x1:
                put(px, w, h, x, y, wd[0])
            elif x == x1 - 1:
                put(px, w, h, x, y, wd[4])
            elif x == x0:
                put(px, w, h, x, y, wd[0])
            else:
                # Single padded oxblood leather seat cushion inside hollow
                if dy == 1:
                    c = brk[5] if x <= 24 else brk[3]
                elif dy == 2:
                    c = brk[6] if x <= 21 else brk[4]
                elif dy in (3, 4):
                    c = brk[4] if x <= 25 else brk[3]
                else:
                    c = brk[2]
                put(px, w, h, x, y, c)

    # Leather seat button tufts
    put(px, w, h, 18, 12, brk[1])
    put(px, w, h, 17, 11, brk[6])
    put(px, w, h, 24, 12, brk[1])
    put(px, w, h, 23, 11, brk[6])
    # Iron hoop clips wrapping over near top lip of barrel
    for hx in (19, 27):
        put(px, w, h, hx, 14, stl[0])
        put(px, w, h, hx + 1, 14, stl[0])

    # 6. Straight upright slatted backrest made of 4 vertical wooden boards (x=3..15, y=2..21)
    # Drawn dead-vertical (dx=0) with square flat tops, horizontal cross-rails and slat gaps
    board_specs = [
        (4, 2, 15),   # Board 1 (far)
        (7, 4, 17),   # Board 2
        (10, 6, 19),  # Board 3
        (13, 8, 21),  # Board 4 (near)
    ]

    # Far-left outer vertical outline of Board 1
    vline(px, w, h, 3, 3, 15, cdr[0])

    # Horizontal cross-rails visible in the 1px vertical gaps (x=6, 9, 12) between vertical boards
    gap_specs = [
        (6, 4, 16, 6, 11),
        (9, 6, 18, 8, 13),
        (12, 8, 20, 10, 15),
    ]
    for gx, gy0, gy1, r1, r2 in gap_specs:
        for gy in range(gy0, gy1 + 1):
            if gy in (r1, r1 + 1, r2, r2 + 1):
                put(px, w, h, gx, gy, wd[3] if gy in (r1, r2) else wd[1])
            else:
                put(px, w, h, gx, gy, cdr[0])

    # Draw the 4 straight vertical boards
    for idx, (bx, by0, by1) in enumerate(board_specs):
        # Square top outline and bright top end-grain cap
        put(px, w, h, bx, by0, cdr[0])
        put(px, w, h, bx + 1, by0, cdr[0])
        put(px, w, h, bx, by0 + 1, cdr[6])
        put(px, w, h, bx + 1, by0 + 1, cdr[5])
        # Straight vertical plank columns
        for by in range(by0 + 2, by1):
            put(px, w, h, bx, by, cdr[5])
            put(px, w, h, bx + 1, by, cdr[4] if idx == 3 else cdr[3])
        # Bottom joint on sled deck
        put(px, w, h, bx, by1, cdr[0])
        put(px, w, h, bx + 1, by1, cdr[0])
        # Small iron rivets securing vertical board to upper & lower cross-rails
        put(px, w, h, bx, by0 + 4, stl[4])
        put(px, w, h, bx, by0 + 9, stl[4])

    # Near-right side thickness & crisp vertical outline of Board 4
    put(px, w, h, 15, 8, cdr[0])
    vline(px, w, h, 15, 9, 20, cdr[2])
    put(px, w, h, 15, 21, cdr[0])
    vline(px, w, h, 16, 9, 20, cdr[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-hammerhead-letterbox", (32, 48), draw_letterbox()),
        ("fa-dwarven-slat-backed-barrel-sled", (48, 32), draw_barrel_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()