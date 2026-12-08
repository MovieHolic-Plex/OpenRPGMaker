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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_boot_jack_bench():
    """
    32x16 px: A flat rectangular wooden board slanting up from the ground (left)
    to a raised right end with a crisp V-shaped notch cut in it, seen in 3/4
    top-down view, resting on one small wooden block underneath; no dark legs.
    """
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    sh = PAL["asphalt"]

    # Soft ground contact shadows under ground-touching left tail and under the single block
    hline(img, 3, 8, 14, sh[0])
    px(img, 2, 14, sh[1])
    px(img, 9, 14, sh[1])

    hline(img, 17, 20, 14, sh[0])
    px(img, 16, 14, sh[1])
    px(img, 21, 14, sh[1])

    # One small wooden block under the slanted board (x=16..20, y=11..13)
    draw.rectangle([16, 11, 20, 13], fill=fw[0])
    # Top shadow directly under board overhang
    hline(img, 17, 19, 11, wd[2])
    # Warm sunlit wooden block front face (light from top-left)
    px(img, 17, 12, cd[4])
    px(img, 18, 12, cd[3])
    px(img, 19, 12, wd[4])
    # Slight lower bevel above block bottom outline
    px(img, 17, 13, fw[0])
    px(img, 18, 13, fw[0])
    px(img, 19, 13, fw[0])

    # Helper returning vertical slant step lift(x) across x=1..30
    def get_bounds(x):
        if x <= 6:
            # Left tail resting on the ground
            return (4, 5, 11, 12, 13)
        elif x <= 13:
            # Rising off ground
            return (3, 4, 10, 11, 12)
        elif x <= 20:
            # Over the single wooden support block
            return (2, 3, 9, 10, 11)
        else:
            # Raised notched end (top rises to y=1, bottom outline at y=11)
            return (1, 2, 9, 10, 11)

    # Draw solid slanted flat wooden board first (x=1..20 solid, x=21..30 before V-cut)
    for x in range(1, 31):
        y_back, y_top1, y_top2, y_front, y_bot = get_bounds(x)

        if x == 1:
            # Left square-cut end outline
            vline(img, 1, y_back, y_bot, fw[0])
            continue

        # Back outline
        px(img, x, y_back, fw[0])

        # Top plane wood fill with top-left lighting & longitudinal plank grain
        for y in range(y_top1, y_top2 + 1):
            rel_y = y - y_top1
            if x == 2:
                # Bright top-left board edge highlight
                col = cd[6] if rel_y <= 2 else cd[5]
            elif rel_y == 0:
                # Top/back bevel catches top-left light
                col = cd[6] if x < 10 else (cd[5] if x < 22 else fw[5])
            elif rel_y == (y_top2 - y_top1):
                # Crisp front-top lip separating top plane from front thickness
                col = cd[5] if x < 18 else fw[4]
            else:
                # Rich oak/cedar plank wood grain following the upward slant
                grain = (x + rel_y * 5) % 9
                if x < 11:
                    col = cd[5] if grain in (0, 1) else (fw[4] if grain in (4, 5) else cd[4])
                elif x < 21:
                    col = cd[5] if grain == 0 else (fw[3] if grain == 5 else fw[4])
                else:
                    col = cd[4] if grain in (0, 1) else (fw[3] if grain in (4, 6) else fw[4])
            px(img, x, y, col)

        # Front vertical plank face (depth) shaded darker toward right
        front_col = fw[3] if x < 9 else (fw[2] if x < 21 else fw[1])
        px(img, x, y_front, front_col)

        # Bottom plank outline
        px(img, x, y_bot, fw[0])

    # Subtle ground shadow right under the first lift transition (x=7..8, y=13)
    px(img, 7, 13, sh[0])
    px(img, 8, 13, sh[1])

    # Two flush wooden dowel pegs on top surface directly over the support block (x=18)
    px(img, 18, 4, fw[2])
    px(img, 17, 4, cd[5])
    px(img, 18, 8, fw[2])
    px(img, 17, 8, cd[5])

    # Carve the deep V-shaped heel notch into the raised right end (x=20..30)
    # Top surface at x=21..30 spans y=2..9, front=10, bot=11 (center between y=5 and y=6)

    # x=20: sharp V-vertex start
    px(img, 20, 6, fw[0])
    px(img, 19, 6, cd[5])

    # x=21..22: V-throat opens, showing inner vertical cut wall of upper prong
    for x in (21, 22):
        px(img, x, 5, fw[0])   # Upper V inner top outline
        px(img, x, 6, fw[2])   # Upper prong inner vertical wood wall
        px(img, x, 7, fw[0])   # Shared dark V-throat / lower inner outline

    # x=23..25: 1px open transparent gap in V-notch (y=6)
    for x in (23, 24, 25):
        px(img, x, 4, fw[0])           # Upper V inner top outline
        px(img, x, 5, fw[1])           # Upper prong inner vertical face/bottom
        if x == 25:
            px(img, x, 5, fw[0])
        px(img, x, 6, TRANSPARENT)     # Open air inside V-notch
        px(img, x, 7, fw[0])           # Lower prong inner back outline
        px(img, x, 8, cd[4])           # Lower prong lit top surface
        px(img, x, 9, fw[4])           # Lower prong front lip

    # x=26..28: 3px open transparent V-notch (y=5..7)
    for x in (26, 27, 28):
        px(img, x, 1, fw[0])           # Upper prong back outline
        px(img, x, 2, cd[5] if x < 28 else cd[4])  # Upper prong wood top
        px(img, x, 3, fw[2])           # Upper prong inner vertical cut thickness
        px(img, x, 4, fw[0])           # Upper prong bottom outline
        for y in (5, 6, 7):
            px(img, x, y, TRANSPARENT)
        px(img, x, 8, fw[0])           # Lower prong inner back outline
        px(img, x, 9, fw[4])           # Lower prong wood top
        px(img, x, 10, fw[2])          # Lower prong front vertical face
        px(img, x, 11, fw[0])          # Lower prong bottom outline

    # x=29: wider mouth near fork tips (y=4..7 open)
    px(img, 29, 1, fw[0])
    px(img, 29, 2, cd[4])
    px(img, 29, 3, fw[0])
    for y in (4, 5, 6, 7):
        px(img, 29, y, TRANSPARENT)
    px(img, 29, 8, fw[0])
    px(img, 29, 9, fw[4])
    px(img, 29, 10, fw[1])
    px(img, 29, 11, fw[0])

    # x=30: clean wooden end-caps on upper and lower fork prongs
    vline(img, 30, 1, 3, fw[0])
    for y in (4, 5, 6, 7, 8):
        px(img, 30, y, TRANSPARENT)
    vline(img, 30, 9, 11, fw[0])

    return img


def draw_saloon_boot_scraper():
    """
    16x16 px: A low rectangular wooden block with two stiff bristle brushes
    mounted on left and right facing each other inward, and dark scraped mud
    between them in the center slot; strict 3/4 top-down view, no animal shapes.
    """
    img = Image.new("RGBA", (16, 16), TRANSPARENT)

    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    st = PAL["straw"]
    sl = PAL["soil"]
    dw = PAL["darkwood"]
    sh = PAL["asphalt"]

    # Soft opaque ground contact shadow (y=14, x=2..14)
    hline(img, 3, 13, 14, sh[0])
    px(img, 2, 14, sh[1])
    px(img, 14, 14, sh[1])

    # --- Low wooden block base (x=1..14, y=3..13) ---
    # Back outline of central recessed wooden channel (x=6..9, y=3)
    hline(img, 6, 9, 3, fw[0])

    # Outer side outlines & flat flush bottom outline (no feet!)
    vline(img, 1, 3, 13, fw[0])
    vline(img, 14, 3, 13, fw[0])
    hline(img, 1, 14, 13, fw[0])

    # Top outlines of left & right wooden brush-back rails and brushes (y=2)
    px(img, 2, 2, fw[0])
    hline(img, 3, 5, 2, st[0])
    hline(img, 10, 12, 2, st[0])
    px(img, 13, 2, fw[0])

    # Left wooden brush-holder rail (x=2, top plane y=3..7, front y=8..9)
    px(img, 2, 3, cd[6])
    px(img, 2, 4, fw[5])
    px(img, 2, 5, cd[5])
    px(img, 2, 6, fw[5])
    px(img, 2, 7, cd[6])
    px(img, 2, 8, fw[4])
    px(img, 2, 9, fw[3])

    # Right wooden brush-holder rail (x=13, shaded slightly darker on right)
    px(img, 13, 3, fw[5])
    px(img, 13, 4, fw[4])
    px(img, 13, 5, fw[3])
    px(img, 13, 6, fw[4])
    px(img, 13, 7, fw[5])
    px(img, 13, 8, fw[3])
    px(img, 13, 9, fw[2])

    # Central recessed wooden floor before mud overlay (x=6..9, y=4..9)
    for y in range(4, 10):
        for x in range(6, 10):
            px(img, x, y, fw[3] if x < 8 else fw[2])

    # --- Mud clumps and streaks between the facing brushes (x=6..9, y=4..9) ---
    mud_map = {
        (6, 4): fw[3], (7, 4): sl[1], (8, 4): sl[0], (9, 4): fw[2],
        (6, 5): sl[0], (7, 5): sl[2], (8, 5): sl[1], (9, 5): sl[0],
        (6, 6): sl[1], (7, 6): sl[3], (8, 6): dw[1], (9, 6): sl[2],
        (6, 7): dw[1], (7, 7): sl[1], (8, 7): sl[2], (9, 7): sl[0],
        (6, 8): sl[0], (7, 8): sl[2], (8, 8): sl[3], (9, 8): sl[1],
        (6, 9): sl[1], (7, 9): dw[1], (8, 9): sl[1], (9, 9): sl[0],
    }
    for (mx, my), col in mud_map.items():
        px(img, mx, my, col)

    # --- Left bristle brush facing right (x=3..5, plus ragged bristle tips at x=6) ---
    # Top plane (y=3..7): distinct horizontal bristle rows pointing inward ->
    px(img, 3, 3, st[4]); px(img, 4, 3, st[5]); px(img, 5, 3, st[5])
    px(img, 3, 4, st[2]); px(img, 4, 4, st[3]); px(img, 5, 4, st[4]); px(img, 6, 4, st[4])
    px(img, 3, 5, st[4]); px(img, 4, 5, st[5]); px(img, 5, 5, st[4])
    px(img, 3, 6, st[2]); px(img, 4, 6, st[3]); px(img, 5, 6, st[4]); px(img, 6, 6, st[3])
    px(img, 3, 7, st[4]); px(img, 4, 7, st[5]); px(img, 5, 7, st[4])
    # Front face of left bristle block (y=8..9)
    px(img, 3, 8, st[3]); px(img, 4, 8, st[4]); px(img, 5, 8, st[3])
    px(img, 3, 9, st[1]); px(img, 4, 9, st[0]); px(img, 5, 9, st[1])

    # --- Right bristle brush facing left (x=10..12, plus ragged bristle tips at x=9) ---
    # Top plane (y=3..7): distinct horizontal bristle rows pointing inward <-
    px(img, 10, 3, st[4]); px(img, 11, 3, st[4]); px(img, 12, 3, st[3])
    px(img, 10, 4, st[3]); px(img, 11, 4, st[2]); px(img, 12, 4, st[2])
    px(img, 9, 5, st[4]); px(img, 10, 5, st[5]); px(img, 11, 5, st[4]); px(img, 12, 5, st[3])
    px(img, 10, 6, st[3]); px(img, 11, 6, st[2]); px(img, 12, 6, st[1])
    px(img, 9, 7, st[3]); px(img, 10, 7, st[4]); px(img, 11, 7, st[3]); px(img, 12, 7, st[2])
    # Front face of right bristle block (y=8..9)
    px(img, 10, 8, st[2]); px(img, 11, 8, st[3]); px(img, 12, 8, st[2])
    px(img, 10, 9, st[0]); px(img, 11, 9, st[1]); px(img, 12, 9, st[0])

    # --- Continuous front of the low wooden block base (x=2..13, y=10..12) ---
    # y=10: top-front wooden lip bevel with central mud streak
    front_lip = [
        cd[6], fw[5], fw[5], fw[4], fw[4],
        sl[2], sl[1],
        fw[4], fw[4], fw[3], fw[3], fw[3],
    ]
    for i, col in enumerate(front_lip):
        px(img, 2 + i, 10, col)

    # y=11: upper front vertical plank face with wood grain & mud drip in center
    front_mid = [
        fw[4], fw[3], fw[4], fw[3], fw[2],
        sl[1], sl[0],
        fw[3], fw[2], fw[3], fw[2], fw[1],
    ]
    for i, col in enumerate(front_mid):
        px(img, 2 + i, 11, col)

    # y=12: lower front vertical plank face shaded toward bottom-right
    front_low = [
        fw[3], fw[2], fw[2], fw[1], fw[2],
        fw[1], fw[2],
        fw[1], fw[2], fw[1], fw[1], fw[0],
    ]
    for i, col in enumerate(front_low):
        px(img, 2 + i, 12, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-boot-jack-bench", (32, 16), draw_boot_jack_bench()),
        ("fa-saloon-boot-scraper", (16, 16), draw_saloon_boot_scraper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()