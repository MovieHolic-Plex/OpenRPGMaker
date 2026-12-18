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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def verify_sprite(img, sprite_id):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r,g,b)} not in palette at ({x},{y})")


def draw_iron_cage():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    st = PAL["steel"]
    kr = PAL["kuro"]
    ib = PAL["ibushi"]
    asph = PAL["asphalt"]

    # 1. Contact shadow on floor (rows 42..46)
    rect(img, 4, 44, 27, 45, asph[0])
    hline(img, 6, 25, 46, asph[0])
    hline(img, 3, 28, 44, asph[0])
    rect(img, 5, 43, 26, 44, asph[1])

    # 2. Rear/interior base platform & back wall (3/4 top-down depth)
    # The cage footprint has its back edge at y=31 and front crossbeam edge at y=40 (top plane)
    # and front face at y=41..43.
    # Back vertical bars (x = 6, 9, 12, 15, 18, 21, 24) from y=14 down to y=32
    for bx in (7, 10, 13, 16, 19, 22, 24):
        vline(img, bx, 15, 32, kr[1])
        vline(img, bx + 1, 15, 32, kr[0])
    # Back mid horizontal strap (y=23..24)
    hline(img, 5, 26, 23, kr[2])
    hline(img, 5, 26, 24, kr[0])

    # 3. Solid iron base floor tray / lower frame with deep visible top plane (y=31..40)
    # Back rim of base tray
    hline(img, 5, 26, 31, st[0])
    hline(img, 5, 26, 32, st[2])
    # Interior top plane of the iron base platform (y=33..37)
    rect(img, 4, 33, 27, 37, st[2])
    rect(img, 5, 33, 25, 36, st[3])
    # Floor plate seam and grate lines on the interior base top plane
    hline(img, 6, 25, 34, st[1])
    hline(img, 6, 25, 35, st[4])
    vline(img, 11, 33, 37, st[1])
    vline(img, 16, 33, 37, st[1])
    vline(img, 21, 33, 37, st[1])

    # 4. Lower front crossbeam & base ledge (y=37..43)
    # The vertical front bars terminate at y=37 (with socket bases at y=37..38).
    # Rows 38, 39, 40 form a wide, clearly exposed 3-row top plane of the bottom crossbeam
    # sitting in front of the bar ends!
    # Inner edge where bar sockets sit (y=37..38)
    hline(img, 3, 28, 37, st[3])
    # Exposed top plane of the lower crossbeam in front of the bars (rows 38..40)
    hline(img, 3, 28, 38, st[4])
    hline(img, 3, 28, 39, st[5])
    hline(img, 4, 21, 39, st[5])
    hline(img, 5, 18, 39, st[6])  # top-left light highlight on exposed top plane
    hline(img, 3, 28, 40, st[4])  # front bevel of the top plane before front face

    # Side borders of the base top plane (x=2, x=29)
    vline(img, 2, 33, 42, st[0])
    vline(img, 3, 33, 37, st[4])
    vline(img, 29, 33, 42, st[0])
    vline(img, 28, 33, 37, st[2])

    # Front vertical face of the bottom crossbeam (y=41..42) and dark underside (y=43)
    hline(img, 3, 28, 41, st[3])
    hline(img, 4, 15, 41, st[4])
    hline(img, 3, 28, 42, st[1])
    hline(img, 20, 28, 42, kr[1])
    hline(img, 3, 28, 43, st[0])

    # Rivets along the front face and top plane of the lower crossbeam
    for rx in (5, 9, 22, 26):
        put(img, rx, 39, st[6])
        put(img, rx, 41, st[5])

    # 5. Four sturdy corner feet (front-left x=2..6, y=41..45; front-right x=25..29, y=41..45)
    # Back-left foot peek (x=2..4, y=34..37)
    rect(img, 1, 34, 2, 37, st[0])
    put(img, 2, 35, st[2])
    # Back-right foot peek (x=29..30, y=34..37)
    rect(img, 29, 34, 30, 37, st[0])
    put(img, 29, 35, st[1])

    # Front-left foot (x=2..6, y=41..45) with visible top step at y=40..41
    rect(img, 2, 41, 6, 45, st[0])
    hline(img, 3, 5, 40, st[5])  # foot top cap
    hline(img, 3, 5, 41, st[4])
    rect(img, 3, 42, 5, 43, st[3])
    put(img, 3, 42, st[5])
    hline(img, 3, 5, 44, st[1])

    # Front-right foot (x=25..29, y=41..45) with visible top step at y=40..41
    rect(img, 25, 41, 29, 45, st[0])
    hline(img, 26, 28, 40, st[4])  # foot top cap
    hline(img, 26, 28, 41, st[3])
    rect(img, 26, 42, 28, 43, st[2])
    put(img, 26, 42, st[3])
    hline(img, 26, 28, 44, st[1])

    # 6. Side walls and corner posts (x=3..5 on left, x=26..28 on right, y=13..37)
    # Left rear post (x=4..5, y=12..34)
    vline(img, 3, 12, 36, st[0])
    vline(img, 4, 12, 36, st[4])
    vline(img, 5, 12, 36, st[2])
    # Side bars on left wall
    vline(img, 6, 14, 35, st[1])

    # Front-left main corner pillar (x=4..6, y=15..38)
    vline(img, 4, 15, 38, st[0])
    vline(img, 5, 15, 38, st[5])
    vline(img, 6, 15, 38, st[2])
    # Socket where front-left pillar meets the base top plane at y=38
    hline(img, 4, 6, 38, st[1])

    # Right rear post (x=26..28, y=12..34)
    vline(img, 26, 12, 36, st[1])
    vline(img, 27, 12, 36, st[3])
    vline(img, 28, 12, 36, st[0])

    # Front-right main corner pillar (x=25..27, y=15..38)
    vline(img, 25, 15, 38, st[0])
    vline(img, 26, 15, 38, st[4])
    vline(img, 27, 15, 38, st[1])
    vline(img, 28, 15, 38, st[0])
    hline(img, 25, 27, 38, st[1])

    # 7. Front fixed cage bars (left side x=8..11 and right side x=22..24)
    # Set back at y=37..38 so rows 39..40 remain uninterrupted exposed iron top plane in front of them!
    for fx in (8, 11, 22):
        vline(img, fx, 16, 37, st[0])
        vline(img, fx + 1, 16, 37, st[4] if fx < 16 else st[3])
        put(img, fx + 1, 17, st[5])
        # Bar base collar at y=37..38 resting on the crossbeam top plane
        put(img, fx, 38, st[1])
        put(img, fx + 1, 38, st[2])

    # Doorframe vertical jambs at x=12..13 (left jamb) and x=20..21 (right hinge jamb)
    # Left door jamb
    vline(img, 12, 16, 37, st[0])
    vline(img, 13, 16, 37, st[4])
    put(img, 12, 38, st[1])
    put(img, 13, 38, st[2])
    # Latch keeper on left jamb at y=26..27
    put(img, 12, 26, st[5])
    put(img, 13, 26, st[6])
    put(img, 12, 27, st[1])

    # Right door jamb (hinge post)
    vline(img, 20, 16, 37, st[0])
    vline(img, 21, 16, 37, st[3])
    put(img, 20, 38, st[1])
    put(img, 21, 38, st[2])

    # Mid-height horizontal iron band on fixed left & right sections (y=26..27)
    rect(img, 4, 26, 13, 27, st[2])
    hline(img, 5, 13, 26, st[5])
    hline(img, 4, 13, 27, st[0])
    rect(img, 20, 26, 27, 27, st[2])
    hline(img, 20, 26, 26, st[4])
    hline(img, 20, 27, 27, st[0])

    # 8. Open door! (x=14..19 is the open doorway showing the interior floor top plane at y=33..37
    # and the uninterrupted threshold top plane at y=38..40!)
    # The door is hinged at x=21 and swings outward and forward-right to x=28..30, y=18..41,
    # angled in 3/4 view so it projects out in front of the right side of the cage.
    # Hinges at x=21, y=20 and y=33
    rect(img, 20, 20, 22, 21, st[5])
    rect(img, 20, 33, 22, 34, st[4])

    # Top bar of open door swinging diagonally down-right from (21,17) to (30,21)
    door_top = [(21, 17), (22, 17), (23, 18), (24, 18), (25, 19), (26, 19), (27, 20), (28, 20), (29, 21), (30, 21)]
    for dx, dy in door_top:
        put(img, dx, dy - 1, st[0])
        put(img, dx, dy, st[5])
        put(img, dx, dy + 1, st[2])

    # Bottom bar of open door swinging diagonally down-right from (21,36) to (30,40)
    door_bot = [(21, 36), (22, 36), (23, 37), (24, 37), (25, 38), (26, 38), (27, 39), (28, 39), (29, 40), (30, 40)]
    for dx, dy in door_bot:
        put(img, dx, dy - 1, st[4])
        put(img, dx, dy, st[2])
        put(img, dx, dy + 1, st[0])

    # Middle lock rail of open door from (21,26) to (30,30)
    door_mid = [(21, 26), (22, 26), (23, 27), (24, 27), (25, 28), (26, 28), (27, 29), (28, 29), (29, 30), (30, 30)]
    for dx, dy in door_mid:
        put(img, dx, dy, st[5])
        put(img, dx, dy + 1, st[1])

    # Vertical bars of the open swung-out door leaf
    for bx, by0, by1, shade in ((24, 18, 37, st[4]), (27, 20, 39, st[5]), (29, 21, 40, st[5])):
        vline(img, bx, by0, by1, shade)
        vline(img, bx + 1, by0, by1, st[0])
    # Protruding door latch bolt at outer edge (x=30..31, y=29..31)
    put(img, 30, 29, st[6])
    put(img, 31, 29, st[4])
    put(img, 30, 30, st[0])
    put(img, 31, 30, st[0])

    # 9. Top iron crown / roof of the cage (y=8..16) with deep 3/4 top plane (y=8..14)
    # Outer top ring outline
    hline(img, 5, 26, 8, st[0])
    hline(img, 4, 27, 9, st[0])
    hline(img, 3, 28, 10, st[0])
    # Lit top plane of the upper iron frame (y=9..14)
    rect(img, 5, 9, 26, 13, st[3])
    hline(img, 5, 25, 9, st[5])
    hline(img, 4, 26, 10, st[4])
    # Top grate openings (dark interior gaps between roof crossbars)
    for gx0, gx1 in ((6, 9), (12, 14), (17, 19), (22, 25)):
        rect(img, gx0, 10, gx1, 12, kr[0])
        hline(img, gx0, gx1, 10, st[1])
    # Highlighted top roof ribs (x=10..11, 15..16, 20..21)
    for rx in (10, 15, 20):
        vline(img, rx, 9, 13, st[5])
        vline(img, rx + 1, 9, 13, st[2])

    # Front lip of top plane (y=13..14) & front face of upper crossbeam (y=15..16)
    hline(img, 4, 27, 13, st[5])
    hline(img, 5, 19, 13, st[6])
    hline(img, 4, 27, 14, st[4])
    hline(img, 3, 28, 15, st[2])
    hline(img, 4, 16, 15, st[3])
    hline(img, 3, 28, 16, st[0])
    # Rivets along the upper crossbeam
    for rx in (6, 11, 16, 21, 25):
        put(img, rx, 14, st[6])
        put(img, rx, 15, st[4])

    # 10. Diagonal arched suspension brackets meeting at top center (y=6..10) and hanging chain (y=0..7)
    # Arched iron yoke on the cage roof
    for dx, dy in ((7, 10), (8, 9), (9, 9), (10, 8), (11, 8), (12, 7), (13, 7)):
        put(img, dx, dy, st[5])
        put(img, dx, dy + 1, st[1])
    for dx, dy in ((24, 10), (23, 9), (22, 9), (21, 8), (20, 8), (19, 7), (18, 7)):
        put(img, dx, dy, st[4])
        put(img, dx, dy + 1, st[0])

    # Center mounting plate & iron ring at y=6..10, x=13..18
    rect(img, 13, 7, 18, 10, st[0])
    rect(img, 14, 7, 17, 9, st[4])
    hline(img, 14, 16, 7, st[6])
    put(img, 15, 8, st[2])
    put(img, 16, 8, st[1])

    # Heavy vertical iron chain links at top (x=14..17, y=0..6)
    # Link 1 (top, y=0..2)
    rect(img, 14, 0, 17, 2, st[0])
    vline(img, 14, 0, 2, st[5])
    put(img, 15, 0, st[6])
    vline(img, 17, 0, 2, st[2])
    # Link 2 (middle, turned sideways, y=2..4)
    rect(img, 15, 2, 16, 4, st[5])
    put(img, 15, 2, st[6])
    put(img, 14, 3, st[0])
    put(img, 17, 3, st[0])
    # Link 3 (shackle loop, y=4..6)
    rect(img, 13, 4, 18, 6, st[0])
    hline(img, 14, 17, 4, st[5])
    put(img, 14, 5, st[6])
    put(img, 17, 5, st[3])
    rect(img, 15, 5, 16, 6, kr[0])

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = Path(".")
    else:
        out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    random.seed(42)
    sprites = {
        "fa-iron-cage": draw_iron_cage(),
    }

    for sprite_id, img in sprites.items():
        verify_sprite(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png")


if __name__ == "__main__":
    main()