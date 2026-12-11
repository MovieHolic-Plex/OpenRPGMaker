import math
import os
import pathlib
import random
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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def draw_peapod_spectacle_case():
    random.seed(42)
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = RAMPS["foliage"]
    yel = RAMPS["yellow"]
    ink = RAMPS["ink"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadow directly underneath the curved pod hull
    shadow_pixels = [
        (6, 12, pav[0]),
        (7, 13, pav[0]),
        (8, 13, ink[1]),
        (9, 13, ink[1]),
        (10, 14, ink[1]),
        (22, 14, pav[0]),
        (22, 13, ink[0]),
        (23, 13, ink[0]),
        (24, 13, ink[1]),
        (25, 12, pav[0]),
        (26, 11, pav[0]),
    ]
    for sx, sy, scol in shadow_pixels:
        img.putpixel((sx, sy), scol)
    draw.rectangle([11, 14, 21, 14], fill=ink[0])

    # 2. Pod silhouette profiles (x = 1..30) in 3/4 top-down view:
    #    Curved crescent belly, pointed pod tips, and subtle 3-pea top swells
    y_top = {
        1: 3, 2: 3, 3: 3, 4: 3,
        5: 2, 6: 2, 7: 2,
        8: 1, 9: 1, 10: 1,          # Pea bump 1 crest
        11: 2, 12: 2, 13: 2,        # Saddle 1
        14: 1, 15: 1, 16: 1, 17: 1, # Pea bump 2 crest
        18: 2, 19: 2, 20: 2,        # Saddle 2
        21: 1, 22: 1, 23: 1,        # Pea bump 3 crest
        24: 2, 25: 2, 26: 2,
        27: 3, 28: 3, 29: 3, 30: 3,
    }
    y_bot = {
        1: 4, 2: 6, 3: 8, 4: 9,
        5: 10, 6: 11, 7: 12, 8: 12, 9: 12,
        10: 13, 11: 13, 12: 13, 13: 13, 14: 13, 15: 13,
        16: 13, 17: 13, 18: 13, 19: 13, 20: 13, 21: 13,
        22: 12, 23: 12, 24: 12, 25: 11, 26: 10,
        27: 9, 28: 8, 29: 6, 30: 4,
    }
    y_seam = {
        2: 5, 3: 6, 4: 7, 5: 7, 6: 7,
        7: 8, 8: 8, 9: 8, 10: 8,
        11: 9, 12: 9, 13: 9, 14: 9, 15: 9, 16: 9, 17: 9, 18: 9, 19: 9, 20: 9,
        21: 8, 22: 8, 23: 8, 24: 8,
        25: 7, 26: 7, 27: 7, 28: 6, 29: 5,
    }

    # Fill base upper lid and lower front face before sculpting domes & seam
    for x in range(1, 31):
        yt, yb = y_top[x], y_bot[x]
        ys = y_seam.get(x, yb)
        for y in range(yt, yb + 1):
            if y < ys:
                # Top lid base plane shaded top-left to bottom-right
                if x <= 8:
                    col = fol[5] if y <= yt + 2 else fol[4]
                elif x <= 20:
                    col = fol[4] if y <= yt + 2 else fol[3]
                else:
                    col = fol[3] if y <= yt + 2 else fol[2]
            elif y == ys:
                # Clamshell parting groove
                col = fol[1] if x <= 9 else fol[0]
            else:
                # Front face of lower hard shell showing depth & roll-off
                dy = y - ys
                if dy == 1:
                    if x <= 12:
                        col = fol[4]
                    elif x <= 23:
                        col = fol[3]
                    else:
                        col = fol[2]
                elif dy == 2:
                    if x <= 10:
                        col = fol[3]
                    elif x <= 23:
                        col = fol[2]
                    else:
                        col = fol[1]
                else:
                    col = fol[1]
            img.putpixel((x, y), col)

    # 3. Moulded upper-lid rim bevel directly above the horizontal seam
    for x in range(4, 28):
        rim_y = y_seam[x] - 1
        if x <= 7:
            img.putpixel((x, rim_y), fol[4])
        elif x <= 10:
            img.putpixel((x, rim_y), fol[5])
        elif x <= 13:
            img.putpixel((x, rim_y), fol[4])
        elif x <= 23:
            img.putpixel((x, rim_y), fol[3])
        else:
            img.putpixel((x, rim_y), fol[2])

    # 4. Sculpt three plump round 3D pea bumps along the top lid plane
    #    Saddle valleys separating the round domes
    for y in range(3, 7):
        img.putpixel((6, y), fol[4] if y == 3 else fol[3])
        img.putpixel((12, y), fol[3] if y <= 4 else fol[2])
        img.putpixel((19, y), fol[3] if y == 3 else fol[2])
        img.putpixel((25, y), fol[3] if y <= 4 else fol[2])
    img.putpixel((11, 7), fol[2])
    img.putpixel((12, 7), fol[3])
    img.putpixel((19, 7), fol[2])
    img.putpixel((20, 7), fol[2])

    # Pea Bump 1 (centered at x=9, y=4)
    bump1 = {
        (8, 2): fol[5], (9, 2): fol[5], (10, 2): fol[4],
        (7, 3): fol[5], (8, 3): fol[6], (9, 3): fol[6], (10, 3): fol[5], (11, 3): fol[3],
        (7, 4): fol[5], (8, 4): fol[6], (9, 4): fol[5], (10, 4): fol[4], (11, 4): fol[3],
        (7, 5): fol[4], (8, 5): fol[5], (9, 5): fol[4], (10, 5): fol[3], (11, 5): fol[2],
        (7, 6): fol[3], (8, 6): fol[3], (9, 6): fol[3], (10, 6): fol[2], (11, 6): fol[2],
    }
    for (bx, by), bcol in bump1.items():
        img.putpixel((bx, by), bcol)

    # Pea Bump 2 (centered at x=15.5, y=4)
    bump2 = {
        (14, 2): fol[5], (15, 2): fol[5], (16, 2): fol[4], (17, 2): fol[4],
        (13, 3): fol[5], (14, 3): fol[6], (15, 3): fol[6], (16, 3): fol[5], (17, 3): fol[4], (18, 3): fol[3],
        (13, 4): fol[5], (14, 4): fol[6], (15, 4): fol[5], (16, 4): fol[4], (17, 4): fol[3], (18, 4): fol[3],
        (13, 5): fol[4], (14, 5): fol[5], (15, 5): fol[4], (16, 5): fol[3], (17, 5): fol[3], (18, 5): fol[2],
        (13, 6): fol[3], (14, 6): fol[3], (15, 6): fol[3], (16, 6): fol[2], (17, 6): fol[2], (18, 6): fol[2],
        (13, 7): fol[4], (18, 7): fol[2],
    }
    for (bx, by), bcol in bump2.items():
        img.putpixel((bx, by), bcol)

    # Pea Bump 3 (centered at x=22, y=4)
    bump3 = {
        (21, 2): fol[5], (22, 2): fol[4], (23, 2): fol[4],
        (20, 3): fol[4], (21, 3): fol[6], (22, 3): fol[5], (23, 3): fol[4], (24, 3): fol[3],
        (20, 4): fol[4], (21, 4): fol[5], (22, 4): fol[4], (23, 4): fol[3], (24, 4): fol[2],
        (20, 5): fol[3], (21, 5): fol[4], (22, 5): fol[3], (23, 5): fol[2], (24, 5): fol[2],
        (20, 6): fol[2], (21, 6): fol[3], (22, 6): fol[2], (23, 6): fol[2], (24, 6): fol[1],
    }
    for (bx, by), bcol in bump3.items():
        img.putpixel((bx, by), bcol)

    # 5. Enforce crisp 1px dark-green outline (foliage[0]) around the entire pod shell
    for x in range(1, 31):
        yt, yb = y_top[x], y_bot[x]
        for y in range(yt, yb + 1):
            is_edge = (
                y == yt
                or y == yb
                or x == 1
                or x == 30
                or y < y_top[x - 1]
                or y > y_bot[x - 1]
                or y < y_top[x + 1]
                or y > y_bot[x + 1]
            )
            if is_edge:
                img.putpixel((x, y), fol[0])

    # 6. Cast shadow from the raised brass clasp onto the green shell (bottom-right)
    clasp_cast = [
        (19, 10, fol[1]),
        (18, 11, fol[1]),
        (19, 11, fol[1]),
        (15, 12, fol[1]),
        (16, 12, fol[1]),
        (17, 12, fol[1]),
        (18, 12, fol[1]),
    ]
    for cx, cy, ccol in clasp_cast:
        img.putpixel((cx, cy), ccol)

    # 7. Brass snap clasp straddling the front seam (x=13..18, y=7..11), outlined in yellow[0]
    clasp_pixels = {
        # Top brass outline
        (14, 7): yel[0], (15, 7): yel[0], (16, 7): yel[0], (17, 7): yel[0],
        # Upper clasp leaf on lid (bright top-left glint)
        (13, 8): yel[0], (14, 8): yel[4], (15, 8): yel[5], (16, 8): yel[4], (17, 8): yel[2], (18, 8): yel[0],
        # Center snap ridge right along the seam (y=9)
        (13, 9): yel[0], (14, 9): yel[2], (15, 9): yel[3], (16, 9): yel[2], (17, 9): yel[1], (18, 9): yel[0],
        # Lower catch plate on front wall
        (13, 10): yel[0], (14, 10): yel[3], (15, 10): yel[4], (16, 10): yel[2], (17, 10): yel[1], (18, 10): yel[0],
        # Bottom brass outline
        (14, 11): yel[0], (15, 11): yel[0], (16, 11): yel[0], (17, 11): yel[0],
    }
    for (cx, cy), ccol in clasp_pixels.items():
        img.putpixel((cx, cy), ccol)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Output directory must be provided as sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_peapod_spectacle_case()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(str(out_dir), "fa-peapod-spectacle-case.png"), format="PNG")


if __name__ == "__main__":
    main()