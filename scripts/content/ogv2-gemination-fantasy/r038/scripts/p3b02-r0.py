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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < w and 0 <= y < h:
                dx = (x - cx) / rx if rx > 0 else (0 if x == cx else 2)
                dy = (y - cy) / ry if ry > 0 else (0 if y == cy else 2)
                if dx * dx + dy * dy <= 1.0:
                    img.putpixel((x, y), col)


def draw_clock():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ash = PAL["stone"]
    ivory = PAL["cream"]
    gold = PAL["yellow"]
    seed = PAL["floorwood"]
    maple = PAL["maple"]
    leaf = PAL["moss"]
    shadow = PAL["ink"][0]
    shadow2 = PAL["ink"][1]

    # Contact shadow at base under flared roots (opaque dark ink shades)
    fill_ellipse(img, 15.5, 44.5, 13.5, 2.5, shadow2)
    fill_ellipse(img, 15.5, 44.2, 11.0, 1.8, shadow)

    # Flared roots at base (y: 37..46)
    # Left outer root
    left_root = [(10, 36), (5, 40), (3, 44), (6, 45), (10, 42), (12, 39)]
    d.polygon(left_root, fill=ash[4], outline=ash[0])
    put_px(img, 6, 41, ash[6])
    put_px(img, 5, 42, ash[6])
    put_px(img, 4, 43, ash[5])

    # Right outer root (darker shading)
    right_root = [(21, 36), (26, 40), (28, 44), (25, 45), (21, 42), (19, 39)]
    d.polygon(right_root, fill=ash[2], outline=ash[0])
    put_px(img, 25, 41, ash[3])
    put_px(img, 26, 43, ash[1])

    # Back/side small root tendrils
    d.polygon([(7, 37), (2, 40), (3, 41), (8, 39)], fill=ash[3], outline=ash[0])
    d.polygon([(24, 37), (29, 40), (28, 41), (23, 39)], fill=ash[1], outline=ash[0])

    # Center front root bridge / base plinth
    d.polygon([(11, 37), (20, 37), (22, 44), (19, 45), (16, 42), (15, 42), (12, 45), (9, 44)], fill=ash[3], outline=ash[0])
    d.line([(11, 38), (19, 38)], fill=ash[5])
    put_px(img, 11, 43, ash[5])
    put_px(img, 10, 43, ash[5])
    put_px(img, 20, 43, ash[1])

    # Main slim ashwood clock trunk / cradle body (x: 8..23, y: 12..38)
    # 3/4 top-down: visible top hood plane (y: 2..12) + front clock & pendulum case (y: 12..38)
    d.rectangle([8, 13, 23, 38], fill=ash[3], outline=ash[0])
    # Left lit bevel on trunk
    d.line([(9, 14), (9, 37)], fill=ash[5])
    d.line([(10, 14), (10, 37)], fill=ash[4])
    # Right shaded side of trunk (3D thickness on right)
    d.rectangle([21, 13, 23, 37], fill=ash[2])
    d.line([(22, 13), (22, 37)], fill=ash[1])
    d.line([(23, 13), (23, 38)], fill=ash[0])

    # Top plane of the arched elven hood (3/4 top view: y: 2..13, clearly showing deep roof/hood top!)
    # Arched hood back edge & curved top roof
    hood_top = [(9, 4), (13, 2), (18, 2), (22, 4), (24, 10), (22, 13), (9, 13), (7, 10)]
    d.polygon(hood_top, fill=ash[5], outline=ash[0])
    # Top plane shading: bright top-left, mid center, darker right slope
    d.polygon([(9, 5), (13, 3), (17, 3), (15, 11), (8, 10)], fill=ash[6])
    d.polygon([(18, 3), (21, 5), (23, 10), (21, 12), (17, 11)], fill=ash[4])
    # Decorative elven leaf finial / cradle arch crest on top plane
    d.line([(12, 6), (19, 6)], fill=ash[4])
    put_px(img, 15, 2, leaf[4])
    put_px(img, 16, 2, leaf[3])
    put_px(img, 15, 3, leaf[5])
    put_px(img, 16, 3, leaf[4])
    put_px(img, 14, 4, leaf[3])
    put_px(img, 17, 4, leaf[2])

    # Front arch molding separating top plane from front face (y: 10..14)
    d.line([(8, 11), (13, 9), (18, 9), (23, 11)], fill=ash[0])
    d.line([(8, 12), (13, 10), (18, 10), (23, 12)], fill=ash[6])

    # Round ivory dial housing (upper front section y: 11..22, x: 10..21)
    fill_ellipse(img, 15.5, 16.5, 6.0, 5.8, gold[0])
    fill_ellipse(img, 15.5, 16.5, 5.2, 5.0, gold[3])
    put_px(img, 12, 12, gold[5])
    put_px(img, 13, 12, gold[5])
    put_px(img, 11, 13, gold[4])

    # Ivory clock face
    fill_ellipse(img, 15.5, 16.5, 4.2, 4.0, ivory[5])
    fill_ellipse(img, 15.0, 16.0, 3.2, 3.0, ivory[6])
    # Inner dial shadow at top-left under bezel & bottom-right shading
    put_px(img, 18, 18, ivory[4])
    put_px(img, 18, 19, ivory[3])
    put_px(img, 17, 19, ivory[4])

    # Cardinal hour ticks
    put_px(img, 15, 13, ivory[0])
    put_px(img, 16, 13, ivory[0])
    put_px(img, 15, 19, ivory[0])
    put_px(img, 19, 16, ivory[0])
    put_px(img, 12, 16, ivory[0])

    # Clock hands (pointing ~10:10)
    put_px(img, 15, 16, gold[0])
    put_px(img, 14, 15, ivory[0])
    put_px(img, 13, 14, ivory[0])
    put_px(img, 16, 15, ivory[0])
    put_px(img, 17, 14, ivory[0])
    put_px(img, 18, 14, ivory[1])

    # Open pendulum case cavity (y: 23..36, x: 11..20)
    d.rectangle([10, 23, 20, 36], fill=ash[0])
    # Deep interior recess (dark wood / recessed ash interior showing depth from top-left)
    d.rectangle([11, 24, 19, 35], fill=PAL["darkwood"][1])
    # Visible inner bottom floor plane of open case (3/4 top-down depth!)
    d.polygon([(11, 35), (19, 35), (18, 33), (12, 33)], fill=ash[2])
    d.line([(11, 35), (19, 35)], fill=ash[4])
    # Inner right wall lit slightly less, inner left wall in shadow
    d.line([(11, 24), (11, 34)], fill=PAL["darkwood"][0])
    d.line([(19, 24), (19, 34)], fill=ash[1])

    # Pendulum rod & broad winged maple/sycamore seed (samara) swinging inside open case!
    # Thin brass rod
    d.line([(15, 24), (15, 29)], fill=gold[3])
    put_px(img, 15, 25, gold[5])

    # Broad winged maple seed (double-winged samara cradle pendulum, x: 11..19, y: 28..33)
    # Central seed nut
    put_px(img, 15, 29, maple[2])
    put_px(img, 15, 30, maple[4])
    put_px(img, 16, 30, maple[3])
    # Left broad wing sweeping up-left
    put_px(img, 14, 29, seed[4])
    put_px(img, 13, 28, seed[5])
    put_px(img, 12, 28, seed[5])
    put_px(img, 12, 29, seed[4])
    put_px(img, 13, 29, seed[5])
    put_px(img, 14, 30, seed[3])
    put_px(img, 13, 30, seed[4])
    put_px(img, 12, 30, maple[4])
    # Right broad wing sweeping down-right / across
    put_px(img, 16, 29, seed[4])
    put_px(img, 17, 29, seed[5])
    put_px(img, 18, 29, seed[4])
    put_px(img, 17, 30, seed[4])
    put_px(img, 18, 30, seed[3])
    put_px(img, 19, 30, maple[4])
    put_px(img, 17, 31, maple[3])
    put_px(img, 18, 31, maple[3])

    # Delicate elven vine / ashwood grain accents on front frame pillars
    put_px(img, 9, 20, ash[6])
    put_px(img, 9, 26, leaf[4])
    put_px(img, 9, 27, leaf[3])
    put_px(img, 10, 28, leaf[4])
    put_px(img, 21, 25, leaf[2])
    put_px(img, 21, 26, leaf[1])

    return img


def draw_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    walnut = PAL["wood"]
    darkw = PAL["darkwood"]
    copper = PAL["orange"]
    brick = PAL["brick"]
    cap = PAL["cha"]
    soup = PAL["moss"]
    gold = PAL["yellow"]
    shadow = PAL["ink"][0]
    shadow2 = PAL["ink"][1]

    # Contact shadow underneath wheels, cart frame, and resting front handle
    fill_ellipse(img, 22, 28.0, 14.5, 2.8, shadow2)
    fill_ellipse(img, 21, 28.0, 11.5, 2.0, shadow)
    fill_ellipse(img, 40, 26.5, 5.5, 1.5, shadow2)
    fill_ellipse(img, 41, 26.5, 3.5, 1.0, shadow)

    # Back wheel (partially visible in 3/4 top-down behind upper-right of cart, center ~24, 15)
    fill_ellipse(img, 24, 16, 5.5, 4.5, darkw[0])
    fill_ellipse(img, 24, 16, 4.5, 3.5, walnut[2])
    fill_ellipse(img, 24, 16, 2.8, 2.0, darkw[1])

    # Long push handle extending forward (to the right, resting down at x: 31..45, y: 17..26)
    # Back handle bar (3/4 perspective pair of shafts joining at front crossbar)
    d.line([(28, 15), (41, 22)], fill=darkw[0], width=2)
    d.line([(28, 14), (41, 21)], fill=walnut[3])
    # Front handle bar
    d.line([(28, 20), (43, 25)], fill=darkw[0], width=3)
    d.line([(28, 19), (43, 24)], fill=walnut[4])
    d.line([(29, 19), (38, 22)], fill=walnut[5])
    # Curved crossbar / grip resting at front right tip (x: 41..45, y: 21..26)
    d.polygon([(41, 21), (45, 23), (45, 25), (42, 26), (40, 24)], fill=walnut[5], outline=darkw[0])
    put_px(img, 43, 23, walnut[6])
    put_px(img, 44, 23, walnut[5])
    # Small support foot under front handle
    d.line([(36, 23), (36, 26)], fill=darkw[0])
    put_px(img, 35, 24, walnut[3])
    put_px(img, 35, 25, walnut[2])

    # Walnut cart cradle ring / bed holding the tureen (x: 9..31, y: 14..24)
    # Upper rim top plane of walnut cart frame
    fill_ellipse(img, 20, 18, 11.5, 5.0, darkw[0])
    fill_ellipse(img, 20, 17.5, 10.5, 4.0, walnut[4])
    fill_ellipse(img, 20, 17.5, 8.5, 2.8, darkw[1])
    # Front thickness of walnut cart cradle
    d.polygon([(9, 18), (12, 22), (28, 22), (31, 18), (28, 20), (12, 20)], fill=walnut[3], outline=darkw[0])
    d.line([(11, 19), (18, 20)], fill=walnut[5])
    # Left rear decorative elven scroll on cart tail
    d.polygon([(9, 17), (5, 15), (4, 17), (7, 20), (10, 20)], fill=walnut[4], outline=darkw[0])
    put_px(img, 6, 16, walnut[6])

    # Acorn-shaped copper soup pot sitting upright/nestled in the walnut cart (center x: 20, y: 8..24)
    # Acorn pointed base dipping below cart ring + broad rounded copper belly
    # Lower acorn tip visible under cradle arch
    d.polygon([(16, 22), (24, 22), (21, 26), (19, 26)], fill=copper[2], outline=copper[0])
    put_px(img, 18, 23, copper[4])
    put_px(img, 20, 25, copper[1])

    # Main copper acorn body (x: 11..29, y: 8..22)
    fill_ellipse(img, 20, 15.0, 9.0, 7.2, copper[0])
    fill_ellipse(img, 20, 14.8, 8.0, 6.3, copper[3])
    # Shading right/bottom of copper pot with deeper copper & brick tones
    fill_ellipse(img, 22.0, 16.0, 5.8, 4.8, copper[2])
    fill_ellipse(img, 23.2, 16.8, 4.0, 3.4, brick[3])
    # Bright specular copper highlight on top-left curve
    fill_ellipse(img, 16.5, 13.5, 3.8, 3.0, copper[4])
    fill_ellipse(img, 15.5, 12.8, 2.0, 1.6, copper[5])
    put_px(img, 15, 12, gold[5])
    put_px(img, 16, 12, copper[5])

    # Copper side loop handle on front-right & left
    d.line([(28, 13), (30, 14), (29, 16)], fill=copper[0])
    put_px(img, 29, 14, copper[4])

    # Open top rim of the copper pot (3/4 top-down ellipse at y: 7..13, x: 12..28)
    # Shows glowing herbal elven soup inside!
    fill_ellipse(img, 20.5, 10.0, 7.8, 3.6, copper[0])
    fill_ellipse(img, 20.5, 10.0, 6.8, 2.8, copper[4])
    # Rim highlight front/left
    d.arc([13, 7, 28, 13], start=15, end=175, fill=copper[5])
    # Interior pot wall & steaming green soup surface
    fill_ellipse(img, 20.5, 10.2, 5.8, 2.1, copper[1])
    fill_ellipse(img, 20.5, 10.5, 5.2, 1.7, soup[3])
    fill_ellipse(img, 19.8, 10.5, 3.8, 1.1, soup[4])
    put_px(img, 18, 10, soup[5])
    put_px(img, 22, 11, gold[4])  # floating herb/crouton fleck
    put_px(img, 20, 10, soup[5])

    # Soup ladle handle resting out of pot rim on right
    d.line([(23, 10), (27, 7), (29, 7)], fill=gold[0])
    put_px(img, 25, 9, gold[4])
    put_px(img, 27, 7, gold[5])
    put_px(img, 28, 7, gold[4])

    # Textured acorn cap lid tilted back on the left/rear of the pot (x: 6..19, y: 2..13)
    # Tilted back at ~45 deg so both textured outer dome AND underside rim face somewhat right
    cap_poly = [
        (7, 8), (9, 4), (14, 2), (18, 4),
        (19, 7), (15, 11), (10, 13), (7, 11)
    ]
    d.polygon(cap_poly, fill=cap[3], outline=cap[0])
    # Top-left lit dome of acorn cap
    d.polygon([(8, 8), (10, 4), (14, 3), (16, 4), (13, 8), (9, 10)], fill=cap[5])
    # Checker/scale texture of acorn cupule (knobby woven diamond pattern!)
    for cx, cy in [(10, 5), (12, 4), (14, 5), (9, 7), (11, 6), (13, 7), (10, 9), (12, 8)]:
        put_px(img, cx, cy, cap[6])
        put_px(img, cx + 1, cy + 1, cap[2])
    for cx, cy in [(15, 6), (16, 5), (14, 9), (11, 11)]:
        put_px(img, cx, cy, cap[1])

    # Acorn stem knob sticking out top-left of tilted cap
    d.polygon([(8, 5), (5, 3), (6, 2), (10, 4)], fill=cap[4], outline=cap[0])
    put_px(img, 6, 3, cap[6])

    # Underside lip of the tilted acorn cap bordering the open pot rim
    d.line([(11, 12), (15, 10), (18, 6)], fill=cap[1])
    d.line([(12, 12), (16, 10), (18, 7)], fill=copper[3])

    # Front walnut wheel (prominent in foreground, center x: 18, y: 23, radius ~6x5.5 in 3/4 view)
    # Placed slightly left-of-center on cart axle
    wx, wy = 18, 23
    fill_ellipse(img, wx, wy, 6.2, 5.8, darkw[0])
    fill_ellipse(img, wx, wy, 5.2, 4.8, walnut[4])
    # Outer copper/iron tire band accent & shaded right rim
    fill_ellipse(img, wx + 0.4, wy + 0.4, 4.6, 4.2, walnut[2])
    fill_ellipse(img, wx, wy, 3.6, 3.2, darkw[0])
    # Wheel cutout quadrants (4 spokes) showing pot/shadow behind or deep recess
    for sx, sy in [(-2, -1), (2, -1), (-2, 2), (2, 2)]:
        put_px(img, wx + sx, wy + sy, darkw[1])
    # Spokes (cross + diagonal)
    d.line([(wx - 4, wy), (wx + 4, wy)], fill=walnut[4])
    d.line([(wx, wy - 4), (wx, wy + 4)], fill=walnut[4])
    put_px(img, wx - 3, wy, walnut[5])
    put_px(img, wx, wy - 3, walnut[5])
    # Wheel rim top-left highlight
    put_px(img, wx - 4, wy - 2, walnut[6])
    put_px(img, wx - 3, wy - 3, walnut[6])
    put_px(img, wx - 2, wy - 4, walnut[6])
    put_px(img, wx - 1, wy - 4, walnut[5])
    # Brass axle hubcap
    fill_ellipse(img, wx, wy, 1.6, 1.5, gold[0])
    put_px(img, wx, wy, gold[4])
    put_px(img, wx - 1, wy - 1, gold[5])

    return img


def draw_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cream = PAL["cream"]
    white = PAL["white"]
    seat = PAL["midori"]
    leaf = PAL["foliage"]
    wood = PAL["cedar"]
    slipper = PAL["pink"]
    gold = PAL["yellow"]
    shadow = PAL["ink"][0]
    shadow2 = PAL["ink"][1]

    # Soft contact shadow beneath lily bench legs and shoe shelf (y: 25..30)
    fill_ellipse(img, 23.5, 27.5, 19.5, 3.0, shadow2)
    fill_ellipse(img, 23.5, 27.2, 16.0, 2.0, shadow)

    # Back lily petal crest / subtle upper-back collar (frames the green seat like an open blossom)
    back_collar = [
        (11, 10), (16, 6), (23, 5), (31, 6), (36, 10),
        (35, 13), (12, 13)
    ]
    d.polygon(back_collar, fill=cream[4], outline=cream[0])
    # Scalloped central lily petal tip at back top
    d.polygon([(18, 6), (23, 4), (24, 4), (29, 6), (27, 9), (20, 9)], fill=cream[5], outline=cream[0])
    d.line([(19, 6), (23, 5), (27, 6)], fill=cream[6])
    # Gentle petal ribs on back collar
    d.line([(23, 6), (23, 10)], fill=cream[3])
    d.line([(17, 7), (19, 10)], fill=cream[5])
    d.line([(30, 7), (28, 10)], fill=cream[3])

    # Low shoe shelf underneath the seat (x: 11..36, y: 20..26) - clearly visible in 3/4 top-down!
    # Shelf top plane (tilted 3/4 rectangle/trapezoid)
    shelf_top = [(13, 21), (34, 21), (36, 24), (11, 24)]
    d.polygon(shelf_top, fill=wood[4], outline=wood[0])
    # Slatted ash/cedar shelf texture lines
    d.line([(13, 22), (34, 22)], fill=wood[5])
    d.line([(12, 23), (35, 23)], fill=wood[3])
    for sx in range(15, 34, 4):
        put_px(img, sx, 22, wood[2])
        put_px(img, sx, 23, wood[1])
    # Shelf front edge thickness
    d.rectangle([11, 24, 36, 25], fill=wood[2], outline=wood[0])
    d.line([(12, 24), (25, 24)], fill=wood[3])

    # Pair of dainty elven slippers resting on the low shoe shelf underneath! (visual storytelling + unmistakable read)
    # Left slipper pair at x: 16..22, y: 20..23
    d.polygon([(16, 22), (18, 20), (20, 21), (19, 23), (16, 23)], fill=slipper[3], outline=slipper[0])
    put_px(img, 17, 21, slipper[5])
    d.polygon([(20, 22), (22, 20), (24, 21), (23, 23), (20, 23)], fill=slipper[3], outline=slipper[0])
    put_px(img, 21, 21, slipper[4])
    # Tiny second green/gold leaf slipper on right side of shelf (x: 28..32)
    d.polygon([(28, 22), (30, 21), (32, 22), (31, 23), (28, 23)], fill=gold[3], outline=gold[0])
    put_px(img, 29, 22, gold[5])

    # Left sweeping lily petal armrest & leg (sweeps outward up-left to x=2, y=7, curves down to leg at x=9..12, y=28)
    left_petal = [
        (13, 12), (9, 8), (4, 6), (2, 7), (3, 10),
        (6, 14), (8, 19), (8, 27), (11, 28), (12, 24), (13, 18)
    ]
    d.polygon(left_petal, fill=cream[5], outline=cream[0])
    # Top plane of sweeping left petal (broad curled upper surface lit from top-left!)
    left_petal_top = [(13, 12), (9, 8), (4, 6), (3, 8), (7, 12), (11, 15)]
    d.polygon(left_petal_top, fill=cream[6], outline=cream[0])
    # Bright white-cream highlight along upper petal curl
    d.line([(4, 7), (8, 8), (12, 12)], fill=white[6])
    put_px(img, 3, 7, white[6])
    put_px(img, 5, 8, cream[6])
    # Front/underside curve shading of left petal & tapered floral leg
    d.line([(4, 10), (7, 14), (9, 19), (9, 27)], fill=cream[4])
    d.line([(10, 17), (10, 27)], fill=cream[5])
    d.line([(11, 18), (11, 27)], fill=cream[3])

    # Right sweeping lily petal armrest & leg (sweeps outward up-right to x=45, y=7, shaded darker on right)
    right_petal = [
        (34, 12), (38, 8), (43, 6), (45, 7), (44, 10),
        (41, 14), (39, 19), (39, 27), (36, 28), (35, 24), (34, 18)
    ]
    d.polygon(right_petal, fill=cream[3], outline=cream[0])
    # Top plane of sweeping right petal (facing up-left into light!)
    right_petal_top = [(34, 12), (38, 8), (43, 6), (44, 8), (40, 12), (36, 15)]
    d.polygon(right_petal_top, fill=cream[5], outline=cream[0])
    d.line([(35, 12), (39, 9), (42, 7)], fill=cream[6])
    # Shaded outer-right curl & leg depth
    d.line([(43, 10), (40, 14), (38, 19), (38, 27)], fill=cream[2])
    d.line([(37, 18), (37, 27)], fill=cream[3])
    put_px(img, 38, 26, cream[1])
    put_px(img, 37, 27, cream[2])

    # Flat green seat between the two sweeping petals!
    # 3/4 top-down view: prominent flat green top plane (y: 10..17, x: 11..36) + front cushion & apron face (y: 17..20)
    seat_top = [
        (13, 10), (34, 10),
        (36, 16), (11, 16)
    ]
    d.polygon(seat_top, fill=seat[4], outline=seat[0])
    # Top-left bright highlight & subtle leaf-vein / woven cushion texture on flat green seat
    d.polygon([(14, 11), (28, 11), (25, 15), (12, 15)], fill=seat[5])
    d.line([(14, 11), (32, 11)], fill=seat[6])
    d.line([(13, 12), (22, 12)], fill=seat[6])
    # Subtle tufted / leaf-seam detail across flat seat top
    for tx in [17, 23, 29]:
        put_px(img, tx, 13, seat[3])
        put_px(img, tx + 1, 13, seat[6])
    d.line([(29, 15), (35, 15)], fill=seat[3])

    # Front thickness of green seat cushion (y: 16..18)
    d.rectangle([11, 16, 36, 18], fill=seat[2], outline=seat[0])
    d.line([(12, 17), (26, 17)], fill=seat[3])
    d.line([(27, 17), (35, 17)], fill=seat[1])

    # Cream sculpted lily calyx apron directly under green seat (y: 18..20, x: 11..36)
    d.polygon([(11, 18), (36, 18), (35, 20), (24, 21), (23, 21), (12, 20)], fill=cream[4], outline=cream[0])
    d.line([(12, 19), (24, 19)], fill=cream[5])
    d.line([(25, 19), (35, 19)], fill=cream[3])
    # Golden stamen / lily motif medallion at front center of apron
    put_px(img, 23, 19, gold[4])
    put_px(img, 24, 19, gold[3])
    put_px(img, 23, 20, gold[2])

    # Overlapping inner petal tips embracing the front corners of the green seat
    d.polygon([(9, 13), (13, 15), (12, 19), (9, 17)], fill=cream[5], outline=cream[0])
    put_px(img, 10, 15, cream[6])
    put_px(img, 11, 16, cream[5])

    d.polygon([(38, 13), (34, 15), (35, 19), (38, 17)], fill=cream[3], outline=cream[0])
    put_px(img, 36, 15, cream[4])
    put_px(img, 36, 17, cream[2])

    # Small green sepal accents hugging base of outer lily legs
    for lx, col_hi, col_lo in [(9, leaf[4], leaf[2]), (37, leaf[3], leaf[1])]:
        put_px(img, lx, 24, col_hi)
        put_px(img, lx + 1, 25, col_lo)
        put_px(img, lx, 25, col_hi)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode is {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size is {img.size}, expected {expected_size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-sycamore-cradle-clock", (32, 48), draw_clock()),
        ("fa-elven-acorn-tureen-cart", (48, 32), draw_cart()),
        ("fa-elven-lily-slipper-bench", (48, 32), draw_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()