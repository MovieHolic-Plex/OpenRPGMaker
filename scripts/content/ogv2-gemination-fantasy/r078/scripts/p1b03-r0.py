import math
import os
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def draw_ballot_drum():
    """fa-dwarven-guild-ballot-drum: 32x32 px.
    A horizontal octagonal ballot drum sits between two squat feet,
    with a wide slot in its copper top facet and a crank on the near end.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    cop = PAL["orange"]
    roof = PAL["rooftile"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]

    # Soft opaque contact shadow on ground
    hline(img, 2, 29, 29, ink[0])
    hline(img, 1, 8, 28, kuro[0])
    hline(img, 23, 30, 28, kuro[0])
    hline(img, 3, 8, 30, kuro[0])
    hline(img, 11, 20, 30, kuro[0])
    hline(img, 23, 28, 30, kuro[0])

    # Low iron cradle tie-bar joining the two squat feet beneath the drum
    rect(img, 7, 27, 24, 28, kuro[1])
    hline(img, 7, 24, 28, steel[0])

    # Left squat foot (sits to left of drum, x=1..7, y=19..28)
    # Upper trunnion block cradling drum side
    rect(img, 3, 19, 6, 23, steel[3])
    hline(img, 3, 6, 19, steel[0])
    hline(img, 4, 6, 20, steel[5])
    vline(img, 3, 19, 23, steel[0])
    px(img, 5, 22, cop[4])  # brass trunnion pin
    # Broad stepped squat pedestal foot
    rect(img, 1, 24, 7, 28, steel[3])
    hline(img, 2, 7, 23, steel[0])
    hline(img, 2, 6, 24, steel[5])
    hline(img, 1, 7, 25, steel[4])
    hline(img, 2, 6, 27, steel[2])
    vline(img, 1, 24, 28, steel[0])
    vline(img, 7, 24, 28, steel[0])
    hline(img, 1, 7, 28, steel[0])
    px(img, 3, 26, steel[6])  # rivet highlight
    px(img, 5, 26, steel[5])

    # Right squat foot (sits to right of drum, x=24..30, y=19..28)
    rect(img, 25, 19, 28, 23, steel[2])
    hline(img, 25, 28, 19, steel[0])
    hline(img, 25, 27, 20, steel[4])
    vline(img, 28, 19, 23, steel[0])
    px(img, 26, 22, cop[3])  # brass trunnion pin
    rect(img, 24, 24, 30, 28, steel[2])
    hline(img, 24, 29, 23, steel[0])
    hline(img, 25, 29, 24, steel[4])
    hline(img, 24, 30, 25, steel[3])
    hline(img, 25, 29, 27, steel[1])
    vline(img, 24, 24, 28, steel[0])
    vline(img, 30, 24, 28, steel[0])
    hline(img, 24, 30, 28, steel[0])
    px(img, 26, 26, steel[4])
    px(img, 28, 26, steel[3])

    # Receding 3/4 top planes of the horizontal octagonal drum (y=2..16)
    # 1) Center horizontal copper top facet (x=11..20, y=2..10)
    hline(img, 11, 20, 2, steel[0])  # back rim outline
    hline(img, 11, 20, 3, steel[4])  # back steel hoop
    px(img, 12, 3, steel[5])
    px(img, 19, 3, steel[3])
    rect(img, 11, 4, 20, 10, cop[3])
    hline(img, 11, 18, 4, cop[4])
    hline(img, 12, 16, 4, cop[5])

    # Wide ballot slot in the copper top facet (x=12..19, y=5..8)
    hline(img, 12, 19, 5, cop[1])     # recessed back bevel of slot frame
    rect(img, 13, 6, 18, 7, ink[0])   # wide dark ballot slot opening (6px wide)
    vline(img, 12, 5, 8, cop[5])      # left raised copper slot bezel
    vline(img, 19, 5, 8, cop[2])      # right copper slot bezel
    hline(img, 12, 18, 8, cop[5])     # bright front copper lip catching top-left light
    px(img, 19, 8, cop[4])
    hline(img, 11, 20, 9, cop[3])
    px(img, 11, 6, roof[5])           # bezel rivets
    px(img, 20, 6, cop[2])

    # 2) Upper-left sloped copper facet (x=6..10, faces top-left light brightly)
    for i in range(1, 6):
        x = 11 - i
        yt = 2 + i
        yb = 11 + i
        px(img, x, yt, steel[0])
        px(img, x, yt + 1, steel[5])
        for y in range(yt + 2, yb):
            shade = cop[5] if (y <= yt + 4 or x >= 9) else cop[4]
            px(img, x, y, shade)
        if x == 6:
            vline(img, 6, yt, yb, cop[0])
            px(img, 6, yt, steel[0])
            px(img, 6, yt + 1, steel[0])

    # 3) Upper-right sloped copper facet (x=21..25, faces away from top-left light)
    for i in range(1, 6):
        x = 20 + i
        yt = 2 + i
        yb = 11 + i
        px(img, x, yt, steel[0])
        px(img, x, yt + 1, steel[2])
        for y in range(yt + 2, yb):
            shade = cop[2] if x <= 22 else cop[1]
            if y == yt + 2 and x <= 23:
                shade = cop[3]
            px(img, x, y, shade)
        if x == 25:
            vline(img, 25, yt, yb, cop[0])
            px(img, 25, yt, steel[0])
            px(img, 25, yt + 1, steel[0])

    # Facet seam ridges running front-to-back
    vline(img, 11, 4, 10, cop[5])
    vline(img, 20, 4, 10, cop[2])

    # Near octagonal end face (x=6..25, y=11..28)
    def oct_span(y):
        if y < 11 or y > 28:
            return None
        if y <= 15:
            d = 15 - y
            return (6 + d, 25 - d)
        if y >= 24:
            d = y - 24
            return (6 + d, 25 - d)
        return (6, 25)

    for y in range(11, 29):
        xl, xr = oct_span(y)
        for x in range(xl, xr + 1):
            # Distance from octagon perimeter for steel rim vs recessed copper head
            on_outer = (
                y == 11
                or y == 28
                or x == xl
                or x == xr
            )
            in_span = None
            if 13 <= y <= 26:
                if y <= 16:
                    d = 16 - y
                    in_span = (8 + d, 23 - d)
                elif y >= 23:
                    d = y - 23
                    in_span = (8 + d, 23 - d)
                else:
                    in_span = (8, 23)

            if on_outer:
                if y == 11:
                    px(img, x, y, steel[5])
                elif y <= 15 and x == xl:
                    px(img, x, y, steel[5])
                elif y == 28 or x == xr or (y >= 24 and x == xl):
                    px(img, x, y, steel[0])
                else:
                    px(img, x, y, steel[0])
            elif in_span is None or x < in_span[0] or x > in_span[1]:
                # 2px steel octagonal rim band
                if y == 12 or (x <= xl + 1 and y <= 22):
                    px(img, x, y, steel[5] if (x + y < 28) else steel[4])
                elif y >= 26 or x >= xr - 1:
                    px(img, x, y, steel[2])
                else:
                    px(img, x, y, steel[3])
            else:
                # Recessed octagonal copper end-plate
                ixl, ixr = in_span
                if y == 13 or (x == ixl and y <= 17):
                    # Cast recess shadow under top-left steel rim
                    px(img, x, y, cop[0])
                elif y == 26 or x == ixr:
                    # Subtle bottom-right bevel highlight catching light inside rim
                    px(img, x, y, cop[3])
                else:
                    dist_tl = (x - 8) + (y - 13)
                    if dist_tl < 9:
                        px(img, x, y, cop[4])
                    elif dist_tl < 16:
                        px(img, x, y, cop[3])
                    elif dist_tl < 22:
                        px(img, x, y, cop[2])
                    else:
                        px(img, x, y, cop[1])

    # Crisp dark separation line between top facets and front steel rim
    hline(img, 11, 20, 10, steel[0])
    for i in range(1, 5):
        px(img, 11 - i, 10 + i, steel[0])
        px(img, 20 + i, 10 + i, steel[0])

    # Dwarven guild radial ribs & inner brass ring on near octagonal face
    hline(img, 9, 22, 19, cop[1])
    hline(img, 9, 14, 18, cop[4])
    vline(img, 15, 14, 25, cop[4])
    vline(img, 16, 14, 25, cop[1])

    # 8 corner rivets around the octagonal steel rim
    for rx, ry, col in [
        (11, 12, steel[6]), (20, 12, steel[5]),
        (7, 16, steel[6]),  (24, 16, steel[4]),
        (7, 23, steel[4]),  (24, 23, steel[3]),
        (11, 27, steel[4]), (20, 27, steel[3]),
    ]:
        px(img, rx, ry, col)

    # Crank on the near end (center hub at x=14..17, y=18..21 + angled crank arm & handle)
    # Cast shadow of crank onto copper drum head
    for sx, sy in [(15, 22), (16, 22), (17, 23), (18, 24), (19, 25), (20, 26)]:
        px(img, sx, sy, cop[0])

    # Center iron axle hub
    rect(img, 14, 18, 17, 21, steel[0])
    px(img, 15, 19, steel[6])
    px(img, 16, 19, steel[4])
    px(img, 15, 20, steel[4])
    px(img, 16, 20, steel[2])

    # Iron crank arm angling down-right from (16, 20) to (20, 24)
    for step in range(1, 5):
        ax = 16 + step
        ay = 20 + step
        px(img, ax, ay - 1, steel[0])
        px(img, ax - 1, ay + 1, steel[0])
        px(img, ax, ay, steel[5])
        px(img, ax - 1, ay, steel[3])

    # Wooden crank grip handle protruding forward on the near end (x=19..24, y=23..26)
    rect(img, 19, 23, 24, 26, wood[0])
    hline(img, 20, 22, 24, cedar[5])
    hline(img, 20, 22, 25, wood[4])
    px(img, 23, 24, cop[5])  # brass end nut
    px(img, 23, 25, cop[3])

    return img


def draw_braided_rug_beater():
    """fa-dwarven-braided-rug-beater: 48x32 px.
    A thick russet rug folds over a broad iron trestle,
    with three braided ends forming deep notches along its front edge.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    brick = PAL["brick"]
    aka = PAL["aka"]
    cha = PAL["cha"]
    ink = PAL["ink"]

    # Contact shadows under trestle legs and beneath hanging braids
    hline(img, 2, 10, 29, ink[0])
    hline(img, 3, 9, 30, kuro[0])
    hline(img, 37, 45, 29, ink[0])
    hline(img, 38, 44, 30, kuro[0])
    hline(img, 10, 37, 29, kuro[0])

    # --- Broad Iron Trestle (back legs & lower stretcher drawn first) ---
    # Back-left splayed iron leg
    for i in range(14):
        ly = 11 + i
        lx = 6 - (i // 4)
        px(img, lx - 1, ly, kuro[0])
        px(img, lx, ly, kuro[2])
        px(img, lx + 1, ly, kuro[3])
        px(img, lx + 2, ly, kuro[0])
    hline(img, 2, 5, 25, kuro[0])

    # Back-right splayed iron leg
    for i in range(14):
        ly = 11 + i
        lx = 40 + (i // 4)
        px(img, lx - 1, ly, kuro[0])
        px(img, lx, ly, kuro[2])
        px(img, lx + 1, ly, kuro[1])
        px(img, lx + 2, ly, kuro[0])
    hline(img, 42, 45, 25, kuro[0])

    # Lower horizontal iron stretcher bar across trestle (x=6..41, y=21..23)
    # Visible at left/right sides AND through the deep notches between the rug's braids!
    hline(img, 6, 41, 21, steel[0])
    hline(img, 6, 41, 22, steel[3])
    hline(img, 6, 41, 23, kuro[1])
    hline(img, 6, 41, 24, steel[0])

    # Back hanging layer of the folded russet rug (visible in deep shadow inside notches y=16..20)
    rect(img, 11, 16, 36, 20, aka[0])
    rect(img, 12, 17, 35, 19, aka[1])

    # Broad iron trestle top horizontal crossbar (x=2..45, y=6..11)
    rect(img, 2, 6, 45, 11, steel[0])
    hline(img, 3, 44, 7, steel[5])   # top plane highlight
    hline(img, 3, 44, 8, steel[4])   # top plane mid
    hline(img, 3, 44, 9, steel[2])   # front flange shadow crease
    hline(img, 3, 44, 10, steel[3])  # front web
    # Flanged iron end-caps & rivets on protruding left (x=2..8) and right (x=39..45) ends
    rect(img, 2, 5, 3, 12, steel[0])
    vline(img, 3, 6, 11, steel[5])
    px(img, 5, 8, steel[6])
    px(img, 7, 10, steel[5])

    rect(img, 44, 5, 45, 12, steel[0])
    vline(img, 44, 6, 11, steel[4])
    px(img, 40, 10, steel[4])
    px(img, 42, 8, steel[5])

    # Front-left heavy splayed iron trestle leg (x=4..9, y=11..28)
    for i in range(17):
        ly = 11 + i
        lx = 6 - (i // 6)
        px(img, lx - 1, ly, steel[0])
        px(img, lx, ly, steel[5] if i < 10 else steel[4])
        px(img, lx + 1, ly, steel[3])
        px(img, lx + 2, ly, steel[2])
        px(img, lx + 3, ly, steel[0])
    # Left leg side gusset & flanged iron foot pad
    hline(img, 3, 7, 18, steel[3])
    hline(img, 3, 7, 19, steel[0])
    rect(img, 3, 27, 8, 28, steel[0])
    hline(img, 4, 7, 27, steel[4])
    px(img, 6, 13, steel[6])
    px(img, 5, 22, steel[5])

    # Front-right heavy splayed iron trestle leg (x=38..44, y=11..28)
    for i in range(17):
        ly = 11 + i
        lx = 39 + (i // 6)
        px(img, lx - 1, ly, steel[0])
        px(img, lx, ly, steel[4] if i < 8 else steel[3])
        px(img, lx + 1, ly, steel[2])
        px(img, lx + 2, ly, steel[1])
        px(img, lx + 3, ly, steel[0])
    hline(img, 40, 44, 18, steel[2])
    hline(img, 40, 44, 19, steel[0])
    rect(img, 39, 27, 44, 28, steel[0])
    hline(img, 40, 43, 27, steel[3])
    px(img, 40, 13, steel[5])
    px(img, 41, 22, steel[4])

    # --- Thick Russet Rug Folded Over the Broad Iron Trestle (x=9..37, 29px wide) ---
    # Top plane of folded rug (y=3..11, ~36% of rug height, clearly showing plush fold thickness)
    hline(img, 10, 36, 3, aka[0])  # back fold crest outline
    for y in range(4, 12):
        px(img, 9, y, aka[0])
        px(img, 37, y, aka[0])
        for x in range(10, 37):
            # Lit from top-left: bright warm russet across top plane
            if y == 4:
                base = brick[5] if x < 30 else brick[4]
            elif y <= 8:
                # Subtle corded weave ribs running front-to-back
                rib = (x - 10) % 3
                if rib == 0:
                    base = aka[6] if x < 28 else aka[5]
                elif rib == 1:
                    base = brick[5] if x < 31 else brick[4]
                else:
                    base = brick[4] if x < 31 else brick[3]
            elif y in (9, 10):
                # Plush front fold roll catching bright top-left light
                base = aka[6] if (x < 26 and (x % 2 == 0)) else brick[6] if x < 30 else brick[5]
            else:
                # y == 11: turning down into front face
                base = brick[4] if x < 28 else brick[3]

            # Dwarven woven geometric border stripes near left and right margins
            if x in (12, 34) and 4 <= y <= 11:
                base = cha[6] if y in (5, 7, 9, 10) else brick[2]
            px(img, x, y, base)

    # Plush thickness highlight on left fold profile wrapping over iron bar
    px(img, 9, 5, aka[0])
    px(img, 8, 6, aka[0])
    px(img, 8, 7, aka[0])
    px(img, 9, 6, brick[5])
    px(img, 9, 7, brick[4])
    px(img, 9, 8, aka[1])  # inner tuck over trestle bar

    # Upper front hanging body of rug before splitting into 3 braids (x=9..37, y=12..16)
    for y in range(12, 17):
        px(img, 9, y, aka[0])
        px(img, 37, y, aka[0])
        for x in range(10, 37):
            if y == 14:
                # Dwarven woven chevron/diamond accent band across front
                base = cha[5] if ((x + y) % 2 == 0) else brick[2]
            elif y in (13, 15):
                base = cha[3] if ((x % 4) == 1) else (brick[4] if x < 28 else brick[3])
            else:
                rib = (x - 10) % 3
                if rib == 0:
                    base = brick[5] if x < 24 else brick[4]
                elif rib == 1:
                    base = brick[4] if x < 28 else brick[3]
                else:
                    base = brick[3] if x < 30 else brick[2]
            if x in (12, 34):
                base = cha[5] if (y % 2 == 1) else brick[2]
            px(img, x, y, base)

    # --- Three Thick Braided Ends Forming Deep Notches Along Front Edge (y=17..28) ---
    # Braid 1: x=9..15 (center 12)
    # Deep Notch 1: x=16..19 (cuts 11px deep from y=28 up to y=17!)
    # Braid 2: x=20..26 (center 23)
    # Deep Notch 2: x=27..30 (cuts 11px deep from y=28 up to y=17!)
    # Braid 3: x=31..37 (center 34)

    # Outline top shoulders of the two deep notches at y=16..17
    px(img, 17, 16, aka[0])
    px(img, 18, 16, aka[0])
    px(img, 28, 16, aka[0])
    px(img, 29, 16, aka[0])
    for nx in (16, 19, 27, 30):
        px(img, nx, 17, aka[0])

    braid_specs = [
        (9, 15, True),    # Left braid (brightest top-left light)
        (20, 26, True),   # Center braid
        (31, 37, False),  # Right braid (slightly shaded on right)
    ]

    for bx1, bx2, bright in braid_specs:
        hi = aka[6] if bright else aka[5]
        mid_hi = brick[5] if bright else brick[4]
        mid = brick[4] if bright else brick[3]
        lo = brick[2] if bright else brick[1]
        crease = aka[1]

        # Interlocking 3-strand plait segments from y=17..24
        for y in range(17, 25):
            row = y - 17
            # Scalloped braided outer silhouette: slight 1px waist pinch every 3 rows
            pinch = (row in (2, 5))
            px(img, bx1, y, aka[0])
            px(img, bx2, y, aka[0])

            # 5 interior columns: c0..c4 (bx1+1 .. bx2-1)
            c0, c1, c2, c3, c4 = bx1 + 1, bx1 + 2, bx1 + 3, bx1 + 4, bx1 + 5
            phase = row % 4
            if phase == 0:
                # Left strand crosses over center
                px(img, c0, y, mid_hi)
                px(img, c1, y, hi)
                px(img, c2, y, mid_hi)
                px(img, c3, y, crease)
                px(img, c4, y, mid)
            elif phase == 1:
                px(img, c0, y, mid)
                px(img, c1, y, crease)
                px(img, c2, y, hi)
                px(img, c3, y, mid_hi)
                px(img, c4, y, lo)
            elif phase == 2:
                # Right strand crosses over center
                px(img, c0, y, lo if pinch else mid)
                px(img, c1, y, crease)
                px(img, c2, y, mid_hi)
                px(img, c3, y, hi if bright else mid_hi)
                px(img, c4, y, mid)
            else:
                px(img, c0, y, hi if bright else mid_hi)
                px(img, c1, y, mid_hi)
                px(img, c2, y, crease)
                px(img, c3, y, mid)
                px(img, c4, y, lo)

            if pinch:
                # Indent outer pixels slightly for unmistakable braided edge scallops
                px(img, bx1, y, (0, 0, 0, 0) if bx1 > 9 else aka[0])
                if bx1 > 9:
                    # Keep underlying stretcher/shadow if present, else outline at c0
                    pass

        # Re-Restore background behind pinched waist pixels and place clean notched braid outline
        for py in (19, 22):
            for side_x, inner_x in ((bx1, bx1 + 1), (bx2, bx2 - 1)):
                if py == 22 and 6 <= side_x <= 41:
                    px(img, side_x, py, steel[2])
                elif py == 19 and 11 <= side_x <= 36:
                    px(img, side_x, py, aka[0])
                else:
                    px(img, side_x, py, (0, 0, 0, 0))
                px(img, inner_x, py, aka[0])

        # Bound cord tie at y=25 and tapered braided tassel tip at y=26..28
        px(img, bx1 + 1, 25, aka[0])
        px(img, bx1 + 2, 25, cha[6] if bright else cha[5])
        px(img, bx1 + 3, 25, cha[5] if bright else cha[4])
        px(img, bx1 + 4, 25, cha[3])
        px(img, bx1 + 5, 25, aka[0])

        px(img, bx1 + 1, 26, aka[0])
        px(img, bx1 + 2, 26, hi)
        px(img, bx1 + 3, 26, mid)
        px(img, bx1 + 4, 26, lo)
        px(img, bx1 + 5, 26, aka[0])

        px(img, bx1 + 1, 27, aka[0])
        px(img, bx1 + 2, 27, mid_hi)
        px(img, bx1 + 3, 27, mid)
        px(img, bx1 + 4, 27, aka[1])
        px(img, bx1 + 5, 27, aka[0])

        hline(img, bx1 + 2, bx1 + 4, 28, aka[0])

    return img


def draw_pastry_crimper_cart():
    """fa-dwarven-pastry-crimper-cart: 32x32 px.
    An open hinged iron pastry press forms two scalloped half circles
    atop a low cart, with a golden half-moon pie in the lower jaw.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    ink = PAL["ink"]

    # Contact shadow under low cart & wheels
    hline(img, 3, 28, 29, ink[0])
    hline(img, 4, 10, 30, kuro[0])
    hline(img, 21, 27, 30, kuro[0])
    hline(img, 11, 20, 28, kuro[0])

    # --- Low Cart (y=15..29) ---
    # Small iron push-bar handle on left end of low cart (x=1..3, y=15..18)
    rect(img, 1, 15, 3, 16, steel[0])
    px(img, 1, 15, steel[5])
    px(img, 2, 15, steel[4])
    px(img, 2, 17, steel[3])
    px(img, 2, 18, steel[0])
    px(img, 3, 17, steel[0])

    # Top plane of low wooden cart deck (visible around the curved lower press jaw, x=3..28, y=15..20)
    rect(img, 3, 15, 28, 20, wood[4])
    hline(img, 3, 28, 15, wood[0])
    hline(img, 4, 27, 16, cedar[5])
    hline(img, 4, 27, 18, wood[5])
    vline(img, 3, 15, 20, wood[0])
    vline(img, 28, 15, 20, wood[0])
    # Steel corner reinforcement plates on cart deck
    rect(img, 3, 19, 5, 20, steel[4])
    vline(img, 3, 19, 20, steel[0])
    rect(img, 26, 19, 28, 20, steel[3])
    vline(img, 28, 19, 20, steel[0])

    # Front wooden apron / chassis beam of low cart (x=3..28, y=21..25)
    rect(img, 3, 21, 28, 25, wood[3])
    hline(img, 4, 27, 21, wood[5])
    hline(img, 4, 27, 23, wood[2])
    hline(img, 4, 27, 24, wood[1])
    hline(img, 3, 28, 25, wood[0])
    vline(img, 3, 21, 25, wood[0])
    vline(img, 28, 21, 25, wood[0])
    # Iron binding strap & axle beam underneath
    rect(img, 10, 25, 21, 26, dwood[1])
    hline(img, 10, 21, 26, wood[0])

    # Back wheels peeking in shadow
    rect(img, 9, 26, 11, 28, kuro[1])
    rect(img, 20, 26, 22, 28, kuro[1])

    # Two stout front iron-rimmed cart wheels (left x=4..9, right x=22..27, y=23..29)
    for wx in (4, 22):
        lit = (wx == 4)
        for dy in range(7):
            for dx in range(6):
                # Rounded 6x7 wheel mask (trim 4 corners)
                if (dx in (0, 5)) and (dy in (0, 6)):
                    continue
                x, y = wx + dx, 23 + dy
                is_edge = (
                    dy in (0, 6)
                    or dx in (0, 5)
                    or (dx in (1, 4) and dy in (1, 5))
                )
                if is_edge:
                    if dy == 0 and dx in (1, 2, 3):
                        px(img, x, y, steel[5] if lit else steel[4])
                    elif dx == 0 and dy in (1, 2, 3):
                        px(img, x, y, steel[4] if lit else steel[3])
                    else:
                        px(img, x, y, steel[0])
                else:
                    # Wooden wheel disk & center iron hub
                    if dx in (2, 3) and dy == 3:
                        px(img, x, y, steel[5] if dx == 2 else steel[3])
                    elif dx + dy <= 5:
                        px(img, x, y, cedar[4] if lit else wood[4])
                    else:
                        px(img, x, y, wood[2] if lit else wood[1])
        # Top tire outline separation against cart apron
        hline(img, wx + 1, wx + 4, 22, steel[0])

    # --- Open Hinged Iron Pastry Press (Two Scalloped Half Circles, x=4..27) ---
    # 7-scallop symmetric profile across x=4..27 (24px wide!)
    # y_top[x] defines the upper jaw's scalloped half-circle arch above hinge (y=12)
    upper_top = {
        4: 10, 27: 10,
        5: 8,  26: 8,
        6: 8,  25: 8,   # Scallop 1 & 7 (outer lobes)
        7: 9,  24: 9,   # Notch
        8: 5,  23: 5,
        9: 5,  22: 5,   # Scallop 2 & 6
        10: 6, 21: 6,   # Notch
        11: 3, 20: 3,
        12: 3, 19: 3,   # Scallop 3 & 5
        13: 4, 18: 4,   # Notch
        14: 2, 17: 2,
        15: 1, 16: 1,   # Scallop 4 (top center peak)
    }

    # Draw Open Upper Scalloped Half-Circle Jaw (y=1..11)
    for x in range(4, 28):
        yt = upper_top[x]
        for y in range(yt, 12):
            is_top_outline = (y == yt)
            is_side_outline = (
                x in (4, 27)
                or (x - 1 in upper_top and y < upper_top[x - 1])
                or (x + 1 in upper_top and y < upper_top[x + 1])
            )
            if is_top_outline or is_side_outline:
                px(img, x, y, steel[0])
            elif y <= yt + 2 or x in (5, 26):
                # Scalloped crimping rim with radial flute ridges
                is_notch_col = x in (7, 10, 13, 18, 21, 24)
                if is_notch_col:
                    px(img, x, y, steel[2])
                elif x <= 16:
                    px(img, x, y, steel[6] if y == yt + 1 else steel[5])
                else:
                    px(img, x, y, steel[4] if y == yt + 1 else steel[3])
            else:
                # Concave inner dish of open upper iron jaw
                # Concave bowl catches top-left light on its right/lower inner wall, shaded on top-left overhang
                if y == yt + 3 and x <= 18:
                    px(img, x, y, steel[1])
                elif x >= 17 and y >= 7:
                    px(img, x, y, steel[4])
                elif x >= 13:
                    px(img, x, y, steel[3])
                else:
                    px(img, x, y, steel[2])

    # Matching foreshortened Lower Scalloped Half-Circle Jaw (y=13..22) resting atop the cart
    lower_front = {
        4: 15, 27: 15,
        5: 17, 26: 17,
        6: 17, 25: 17,  # Scallop 1 & 7
        7: 16, 24: 16,  # Notch
        8: 19, 23: 19,
        9: 19, 22: 19,  # Scallop 2 & 6
        10: 18, 21: 18, # Notch
        11: 21, 20: 21,
        12: 21, 19: 21, # Scallop 3 & 5
        13: 20, 18: 20, # Notch
        14: 22, 17: 22,
        15: 22, 16: 22, # Scallop 4 (front center peak)
    }

    # Cast shadow & vertical front wall thickness of lower iron jaw onto cart (y_front + 1)
    for x in range(4, 28):
        yf = lower_front[x]
        px(img, x, yf + 1, steel[0])
        if x in (14, 15, 16, 17):
            px(img, x, yf + 2, wood[1])  # tiny overhang shadow on cart apron

    # Horizontal top face of scalloped lower iron jaw
    for x in range(4, 28):
        yf = lower_front[x]
        for y in range(13, yf + 1):
            is_front_edge = (y == yf)
            is_side_edge = (
                x in (4, 27)
                or (x - 1 in lower_front and y > lower_front[x - 1])
                or (x + 1 in lower_front and y > lower_front[x + 1])
            )
            if is_front_edge or is_side_edge:
                # 3D rim bevel above the steel[0] vertical thickness
                px(img, x, y, steel[2] if x > 17 else steel[3])
                if x in (4, 27):
                    px(img, x, y, steel[0])
            else:
                # Radial crimping teeth around the scalloped lower rim
                is_notch_col = x in (7, 10, 13, 18, 21, 24)
                if is_notch_col:
                    px(img, x, y, steel[2])
                elif x <= 16:
                    px(img, x, y, steel[5] if (y >= yf - 2) else steel[4])
                else:
                    px(img, x, y, steel[4] if (y >= yf - 2) else steel[3])

    # Straight Hinge Bar & Knuckles joining the two scalloped half-circles (x=5..26, y=12..13)
    hline(img, 4, 27, 12, steel[0])
    hline(img, 5, 26, 13, steel[1])
    for hx1, hx2 in [(6, 8), (14, 17), (23, 25)]:
        hline(img, hx1, hx2, 12, steel[5])
        hline(img, hx1, hx2, 13, steel[2])
        px(img, hx1 - 1, 12, steel[0])
        px(img, hx2 + 1, 12, steel[0])

    # --- Golden Half-Moon Pie Nestled in the Lower Jaw (x=8..23, y=13..19) ---
    pie_front = {
        8: 15,  23: 15,
        9: 16,  22: 16,
        10: 17, 21: 17,
        11: 18, 20: 18,
        12: 18, 19: 18,
        13: 19, 18: 19,
        14: 19, 17: 19,
        15: 19, 16: 19,
    }

    # Back straight edge outline of half-moon pie against hinge pocket
    hline(img, 8, 23, 13, yel[0])

    for x in range(8, 24):
        pf = pie_front[x]
        for y in range(14, pf + 1):
            is_arc_border = (
                y == pf
                or x in (8, 23)
                or (x - 1 in pie_front and y > pie_front[x - 1])
                or (x + 1 in pie_front and y > pie_front[x + 1])
            )
            if is_arc_border:
                # Warm golden-brown crimped pie crust edge
                if x >= 20 or y == 19:
                    px(img, x, y, yel[1])
                else:
                    px(img, x, y, org[3] if (x % 2 == 0) else yel[2])
            elif y == pf - 1 or x in (9, 22):
                # Toasted crimped pastry rim inside the crust outline
                px(img, x, y, org[4] if (x % 2 == 0) else yel[3])
            else:
                # Plump domed golden pie top lit from top-left
                if x <= 15 and y <= 15:
                    px(img, x, y, yel[5])
                elif x <= 19 and y <= 16:
                    px(img, x, y, yel[4])
                else:
                    px(img, x, y, yel[3])

    # Dark recess outline tucking the pie cleanly into the iron lower jaw
    for x in range(8, 24):
        pf = pie_front[x]
        if pf + 1 <= lower_front[x]:
            px(img, x, pf + 1, yel[0] if x in (14, 15, 16, 17) else steel[1])

    # Two baked steam-vent slashes across top of the golden half-moon pie
    px(img, 12, 15, org[1])
    px(img, 13, 16, org[2])
    px(img, 16, 15, org[1])
    px(img, 17, 16, org[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-guild-ballot-drum", (32, 32), draw_ballot_drum()),
        ("fa-dwarven-braided-rug-beater", (48, 32), draw_braided_rug_beater()),
        ("fa-dwarven-pastry-crimper-cart", (32, 32), draw_pastry_crimper_cart()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()