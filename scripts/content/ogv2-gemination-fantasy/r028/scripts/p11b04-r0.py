import os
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def fill_rect(px, w, h, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, w, h, x, y, color)


def hline(px, w, h, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def vline(px, w, h, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, color)


def draw_tea_brick_cargo():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    straw = PAL["straw"]
    soil = PAL["soil"]
    dw = PAL["darkwood"]
    cha = PAL["cha"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow under the burlap cloth
    hline(px, w, h, 3, 29, 15, ink[0])
    put(px, w, h, 2, 15, ink[1])
    put(px, w, h, 30, 15, ink[1])
    hline(px, w, h, 2, 29, 14, ink[0])

    # 2. Coarse woven rectangular burlap cloth lying flat on ground in 3/4 view
    # Back/top cloth edge
    hline(px, w, h, 17, 28, 5, straw[0])
    hline(px, w, h, 2, 29, 6, straw[0])
    put(px, w, h, 3, 6, straw[3])
    put(px, w, h, 28, 6, straw[2])

    # Cloth body (gently widens 1px toward front for 3/4 ground foreshortening)
    for y in range(7, 14):
        x_left = 2 if y < 10 else 1
        x_right = 29 if y < 10 else 30
        put(px, w, h, x_left, y, straw[0])
        put(px, w, h, x_right, y, straw[0])
        for x in range(x_left + 1, x_right):
            even = ((x + y) % 2 == 0)
            if x < 10:
                col = straw[4] if (even and y < 11) else (straw[3] if even else straw[2])
            elif x < 23:
                col = straw[3] if even else straw[2]
            else:
                col = straw[2] if even else straw[1]
            put(px, w, h, x, y, col)

    # Subtle frayed side threads (1px texture, no flared wrapper triangles)
    put(px, w, h, 1, 8, straw[2])
    put(px, w, h, 1, 11, straw[3])
    put(px, w, h, 30, 9, straw[1])
    put(px, w, h, 30, 12, straw[1])

    # Cast shadow from bricks onto the burlap cloth (right & front base)
    vline(px, w, h, 28, 7, 11, soil[0])
    put(px, w, h, 29, 11, straw[1])
    for x in range(5, 29):
        put(px, w, h, x, 12, straw[1] if x < 17 else straw[0])

    # Folded double-layer burlap corner detail on front-left
    hline(px, w, h, 2, 7, 12, straw[4])
    put(px, w, h, 8, 12, straw[3])
    for x in range(2, 8):
        put(px, w, h, x, 13, straw[2] if (x % 2 == 0) else straw[1])

    # Front hem & short 1px frayed burlap fringe along y=14 over shadow
    for x in range(2, 30):
        if x in (3, 5, 7, 10, 12, 15, 18, 20, 23, 25, 28):
            put(px, w, h, x, 14, straw[3] if x < 14 else straw[2])
        elif x in (2, 8, 14, 21, 29):
            put(px, w, h, x, 14, straw[0])

    # 3. Left neat stack of TWO dark brown pressed tea bricks (x=4..16, y=0..11)
    hline(px, w, h, 5, 15, 0, dw[0])
    vline(px, w, h, 4, 1, 11, dw[0])
    vline(px, w, h, 16, 1, 11, dw[0])
    hline(px, w, h, 4, 16, 11, dw[0])

    # Top plane of upper brick (x=5..15, y=1..5)
    fill_rect(px, w, h, 5, 1, 15, 5, dw[2])
    # Raised outer molded rim
    hline(px, w, h, 5, 15, 1, cha[4])
    vline(px, w, h, 5, 1, 5, cha[4])
    put(px, w, h, 5, 1, cha[5])
    hline(px, w, h, 6, 15, 5, dw[5])
    vline(px, w, h, 15, 2, 5, dw[5])

    # Embossed pressed-tea tablet reliefs in the 4 sunken quadrants
    for qx in (7, 12):
        put(px, w, h, qx, 2, cha[4])
        put(px, w, h, qx + 1, 2, dw[5])
        put(px, w, h, qx, 4, dw[5])
        put(px, w, h, qx + 1, 4, dw[4])

    # Upper brick front face (y=6..7)
    for x in range(5, 16):
        put(px, w, h, x, 6, dw[4] if x < 10 else dw[3])
        put(px, w, h, x, 7, dw[3] if x < 10 else dw[2])
    put(px, w, h, 7, 7, dw[2])
    put(px, w, h, 13, 6, dw[2])

    # Horizontal seam separating upper brick and lower brick (y=8)
    hline(px, w, h, 4, 16, 8, dw[0])

    # Lower brick front face (y=9..10) with top edge catch-light proving 2-brick stack
    for x in range(5, 16):
        put(px, w, h, x, 9, dw[4] if x < 9 else (dw[3] if x < 13 else dw[2]))
        put(px, w, h, x, 10, dw[2] if x < 10 else dw[1])
    put(px, w, h, 6, 10, dw[1])

    # 4. Right dark brown pressed tea brick sitting neatly beside stack (x=17..27, y=2..11)
    hline(px, w, h, 17, 26, 2, dw[0])
    vline(px, w, h, 17, 2, 11, dw[0])
    vline(px, w, h, 27, 3, 11, dw[0])
    hline(px, w, h, 17, 27, 11, dw[0])

    # Top plane (x=18..26, y=3..7) showing full 2x2 embossed tablet ribs & seal pips
    fill_rect(px, w, h, 18, 3, 26, 7, dw[2])
    # Raised outer molded rim (left edge shaded slightly by taller left stack)
    hline(px, w, h, 18, 26, 3, cha[4])
    put(px, w, h, 18, 3, dw[5])
    vline(px, w, h, 18, 4, 7, dw[4])
    hline(px, w, h, 19, 26, 7, dw[5])
    vline(px, w, h, 26, 4, 7, dw[4])

    # Embossed central cross-ribs dividing brick into 4 classic breakable tea tablets
    hline(px, w, h, 19, 25, 5, dw[5])
    vline(px, w, h, 22, 4, 6, dw[5])
    put(px, w, h, 22, 5, cha[4])

    # Embossed seal pips inside each of the 4 sunken compartments
    for sx, sy in ((20, 4), (24, 4), (20, 6), (24, 6)):
        put(px, w, h, sx, sy, cha[4] if sy == 4 else dw[5])

    # Right brick front face (y=8..10) with scored center tablet notch
    for x in range(18, 27):
        if x == 18:
            put(px, w, h, x, 8, dw[2])
            put(px, w, h, x, 9, dw[1])
            put(px, w, h, x, 10, dw[1])
        else:
            put(px, w, h, x, 8, dw[4] if x < 23 else dw[3])
            put(px, w, h, x, 9, dw[3] if x < 22 else dw[2])
            put(px, w, h, x, 10, dw[2] if x < 22 else dw[1])
    put(px, w, h, 22, 9, dw[1])
    put(px, w, h, 22, 10, dw[0])

    # 5. Crisp hemp twine tied around the tea bricks with knot & contact shadow
    # Twine wrapping left 2-brick stack (cross-tie on top + down front faces)
    put(px, w, h, 4, 3, cream[2])
    hline(px, w, h, 5, 9, 3, cream[5])
    hline(px, w, h, 11, 15, 3, cream[4])
    put(px, w, h, 16, 3, cream[1])

    put(px, w, h, 10, 0, cream[2])
    put(px, w, h, 10, 1, cream[5])
    put(px, w, h, 10, 2, cream[5])
    put(px, w, h, 10, 5, cream[5])

    # Twine shadow on top face
    for sx in (6, 9, 14):
        put(px, w, h, sx, 4, dw[1])
    put(px, w, h, 11, 1, dw[3])
    put(px, w, h, 11, 2, dw[1])

    # Tied twine knot at (9..11, 3..4)
    put(px, w, h, 10, 3, cream[6])
    put(px, w, h, 9, 3, cream[5])
    put(px, w, h, 11, 3, cream[3])
    put(px, w, h, 10, 4, cream[4])
    put(px, w, h, 11, 4, cream[2])

    # Vertical twine strap continuing down both stacked front faces
    put(px, w, h, 10, 6, cream[4])
    put(px, w, h, 10, 7, cream[3])
    put(px, w, h, 10, 8, cream[1])  # pinches into seam between bricks
    put(px, w, h, 10, 9, cream[3])
    put(px, w, h, 10, 10, cream[2])
    put(px, w, h, 10, 11, cream[0])
    for sy in (6, 7, 9, 10):
        put(px, w, h, 11, sy, dw[1])

    # Single horizontal twine cord binding around the right brick's front waist (y=9)
    # leaving its embossed top face completely unobstructed
    put(px, w, h, 17, 9, cream[1])
    for x in range(18, 27):
        put(px, w, h, x, 9, cream[4] if x < 23 else cream[3])
    put(px, w, h, 27, 9, cream[1])
    put(px, w, h, 22, 9, cream[5])  # tiny front tie twist

    return img


def draw_angled_plate(px, w, h, x0, y0, cw, wh, shade_right=False):
    c0 = cw[0]
    c1 = cw[1]
    c2 = cw[2]
    c3 = cw[3]
    c4 = cw[4]
    w5 = wh[5]
    w6 = wh[5] if shade_right else wh[6]

    # 6x15 foreshortened upright circular dinner plate seen edge-on at an angle:
    # outer front-left lit rim -> concave inner rim shadow -> lit inner well -> shaded right edge thickness
    rows = [
        (2, [c0, c0, c0]),                      # dy=0  top-back arc
        (1, [c0, w6, w5, c2, c0]),              # dy=1  upper rim + edge thickness
        (0, [c0, w6, w5, c1, c3, c0]),          # dy=2  concave step begins
        (0, [c0, w6, c1, c4, c2, c0]),          # dy=3  rim | inner shadow | lit dish | edge
        (0, [c0, w6, c1, w5, c2, c0]),          # dy=4
        (0, [c0, wh[6] if not shade_right else w5, c2, w5, c2, c0]),  # dy=5
        (0, [c0, w5, c2, c4, c1, c0]),          # dy=6  just above front rail
        (0, [c0, w5, c2, c4, c1, c0]),          # dy=7  (rail passes over dy=7..9)
        (0, [c0, w5, c2, c3, c1, c0]),          # dy=8
        (0, [c0, c4, c2, c3, c1, c0]),          # dy=9
        (0, [c0, c3, c1, c2, c1, c0]),          # dy=10 1px cast shadow right below rail
        (0, [c0, w5, c2, c3, c1, c0]),          # dy=11 lower half visible below rail
        (0, [c0, c4, c3, c2, c0]),              # dy=12 curves forward into bottom slot
        (0, [c0, c3, c2, c0]),                  # dy=13
        (1, [c0, c0]),                          # dy=14 seated inside wooden slot groove
    ]
    for dy, (dx_start, cols) in enumerate(rows):
        for i, col in enumerate(cols):
            put(px, w, h, x0 + dx_start + i, y0 + dy, col)


def draw_plate_wall_rack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    wood = PAL["wood"]
    dw = PAL["darkwood"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]

    # 1. Soft opaque contact shadow beneath rack and side cheeks
    hline(px, w, h, 5, 26, 29, ink[0])
    hline(px, w, h, 3, 29, 30, ink[0])
    put(px, w, h, 2, 30, ink[1])
    put(px, w, h, 30, 30, ink[1])

    # 2. Small iron wall-mounting tabs along top-back edge
    for bx in (7, 23):
        hline(px, w, h, bx, bx + 1, 0, steel[0])
        put(px, w, h, bx, 1, steel[3])
        put(px, w, h, bx + 1, 1, steel[1])

    # 3. 3/4 Top-Down Wooden Top Shelf Plane (x=2..29, y=1..8) - ~28% of object height
    hline(px, w, h, 2, 29, 1, wood[0])
    # Re-apply mounting plate inner rivets on y=1
    put(px, w, h, 7, 1, steel[2])
    put(px, w, h, 23, 1, steel[2])

    for y in range(2, 8):
        put(px, w, h, 2, y, wood[0])
        put(px, w, h, 29, y, wood[0])
        # Left & right side-cheek top end-grain caps
        put(px, w, h, 3, y, wood[6] if y < 5 else wood[5])
        put(px, w, h, 4, y, wood[3] if 2 < y < 7 else wood[5])
        put(px, w, h, 27, y, wood[3] if 2 < y < 7 else wood[4])
        put(px, w, h, 28, y, wood[5] if y < 4 else wood[4])

        # Center wooden top board with top-left lighting & wood grain
        for x in range(5, 27):
            if y == 4:
                col = wood[3]  # plank join seam
            elif y < 4:
                col = wood[5] if x < 19 else wood[4]
            else:
                col = wood[5] if x < 22 else wood[4]
            put(px, w, h, x, y, col)

    # Subtle bright wood grain streaks on top plane
    hline(px, w, h, 6, 13, 2, wood[6])
    hline(px, w, h, 5, 15, 6, wood[6])
    hline(px, w, h, 18, 24, 5, wood[5])

    # Front top bevel highlight of top shelf (y=8)
    put(px, w, h, 2, 8, wood[0])
    hline(px, w, h, 3, 18, 8, wood[6])
    hline(px, w, h, 19, 28, 8, wood[5])
    put(px, w, h, 29, 8, wood[0])

    # Front fascia thickness of top shelf (y=9..10)
    put(px, w, h, 2, 9, wood[0])
    hline(px, w, h, 3, 16, 9, wood[3])
    hline(px, w, h, 17, 28, 9, wood[2])
    put(px, w, h, 29, 9, wood[0])
    put(px, w, h, 4, 9, wood[2])
    put(px, w, h, 27, 9, wood[1])

    hline(px, w, h, 5, 26, 10, wood[0])

    # 4. Left & Right Wooden Side Uprights extending down to shaped feet at y=29
    for y in range(10, 29):
        # Left side post (x=2..4)
        put(px, w, h, 2, y, wood[0])
        put(px, w, h, 3, y, wood[5] if y < 19 else wood[4])
        put(px, w, h, 4, y, wood[2])
        # Right side post (x=27..29)
        put(px, w, h, 27, y, wood[1])
        put(px, w, h, 28, y, wood[3] if y < 19 else wood[2])
        put(px, w, h, 29, y, wood[0])

    hline(px, w, h, 2, 4, 29, wood[0])
    hline(px, w, h, 27, 29, 29, wood[0])

    # 5. Recessed Wooden Backboard & Slotted Bottom Cradle (x=5..26, y=11..25)
    fill_rect(px, w, h, 5, 11, 26, 12, dw[1])
    fill_rect(px, w, h, 5, 13, 26, 21, dw[2])
    hline(px, w, h, 5, 26, 16, dw[1])  # backboard plank seam

    # Visible 3/4 top surface of bottom wooden shelf inside rack (y=22..25)
    hline(px, w, h, 5, 26, 22, dw[1])
    for y in range(23, 26):
        for x in range(5, 27):
            put(px, w, h, x, y, wood[4] if (x < 16 and y == 25) else wood[3])

    # Carved dark slot channels on the bottom shelf where plates stand upright
    for sx in (5, 13, 21):
        fill_rect(px, w, h, sx + 1, 23, sx + 3, 25, dw[0])

    # Vertical wooden slot dividers separating the 3 plate slots (x=11..12, x=19..20)
    for dx in (11, 19):
        for y in range(11, 26):
            if y < 13:
                put(px, w, h, dx, y, wood[2])
                put(px, w, h, dx + 1, y, dw[0])
            elif y < 22:
                put(px, w, h, dx, y, wood[3])
                put(px, w, h, dx + 1, y, dw[1])
            else:
                put(px, w, h, dx, y, wood[4])
                put(px, w, h, dx + 1, y, dw[1])

    # 6. Row of 3 Upright White Ceramic Dinner Plates in Slots (seen edge-on & at an angle)
    draw_angled_plate(px, w, h, 5, 11, cw, wh, shade_right=False)
    draw_angled_plate(px, w, h, 13, 11, cw, wh, shade_right=False)
    draw_angled_plate(px, w, h, 21, 11, cw, wh, shade_right=True)

    # 7. Front Retaining Rail (brass rod mounted across front at y=18..20 keeping plates in slots)
    # Left & right mounting brackets on wooden side posts
    put(px, w, h, 3, 17, yellow[0])
    put(px, w, h, 3, 18, yellow[4])
    put(px, w, h, 3, 19, yellow[5])
    put(px, w, h, 3, 20, yellow[2])
    put(px, w, h, 3, 21, yellow[0])

    put(px, w, h, 28, 17, yellow[0])
    put(px, w, h, 28, 18, yellow[2])
    put(px, w, h, 28, 19, yellow[3])
    put(px, w, h, 28, 20, yellow[1])
    put(px, w, h, 28, 21, yellow[0])

    # Horizontal rail bar passing cleanly in front of all 3 plates & slot dividers
    hline(px, w, h, 4, 27, 18, yellow[0])
    for x in range(4, 28):
        if x < 9:
            c_mid = yellow[5] if x in (5, 6, 7) else yellow[4]
        elif x < 20:
            c_mid = yellow[5] if x in (14, 15) else yellow[4]
        elif x < 26:
            c_mid = yellow[3]
        else:
            c_mid = yellow[2]
        put(px, w, h, x, 19, c_mid)
        put(px, w, h, x, 20, yellow[1] if x < 16 else yellow[0])

    # 1px shadow on vertical wooden dividers directly beneath the rail
    for dx in (11, 19):
        put(px, w, h, dx, 21, wood[1])
        put(px, w, h, dx + 1, 21, dw[0])

    # 8. Bottom Wooden Base Apron (x=5..26, y=26..28)
    for x in range(5, 27):
        put(px, w, h, x, 26, wood[5] if x < 16 else wood[4])
        put(px, w, h, x, 27, wood[3] if x < 16 else wood[2])
        put(px, w, h, x, 28, wood[0])

    return img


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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-tea-brick-cargo", (32, 16), draw_tea_brick_cargo()),
        ("fa-harbor-cork-vest-rack", (32, 32), draw_plate_wall_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()