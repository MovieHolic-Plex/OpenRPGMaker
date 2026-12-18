import math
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


def hex_to_rgba(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_tin_pail(img: Image.Image, x0: int, y0: int, shaded: bool = False):
    """Draw a 6x9 small cylindrical tin lunch pail with stepped lid, handle loop, and front clasp."""
    s = PAL["steel"]
    hi = s[5] if shaded else s[6]
    mid_hi = s[4] if shaded else s[5]

    # dy = 0: top wire/loop handle outline on lid
    put_px(img, x0 + 2, y0 + 0, s[0])
    put_px(img, x0 + 3, y0 + 0, s[0])

    # dy = 1: upper lid curve + lit handle loop tab
    row1 = [(1, s[0]), (2, hi), (3, s[4]), (4, s[0])]
    for dx, col in row1:
        put_px(img, x0 + dx, y0 + 1, col)

    # dy = 2: 3/4 elliptical lid top plane with 1px micro-shadow under handle tab
    row2 = [(0, s[0]), (1, hi), (2, mid_hi), (3, s[2]), (4, s[4]), (5, s[0])]
    for dx, col in row2:
        put_px(img, x0 + dx, y0 + 2, col)

    # dy = 3: overhanging stepped tin lid front rim
    row3 = [(0, s[0]), (1, s[5]), (2, hi), (3, s[4]), (4, s[2]), (5, s[0])]
    for dx, col in row3:
        put_px(img, x0 + dx, y0 + 3, col)

    # dy = 4: dark under-lid seam + bright 1px front lid clasp at dx=2
    row4 = [(0, s[0]), (1, s[1]), (2, s[5]), (3, s[1]), (4, s[1]), (5, s[0])]
    for dx, col in row4:
        put_px(img, x0 + dx, y0 + 4, col)

    # dy = 5: cylindrical tin pail upper body
    row5 = [(0, s[0]), (1, s[4]), (2, s[5]), (3, s[3]), (4, s[2]), (5, s[0])]
    for dx, col in row5:
        put_px(img, x0 + dx, y0 + 5, col)

    # dy = 6: cylindrical tin pail mid body
    row6 = [(0, s[0]), (1, s[4]), (2, mid_hi), (3, s[3]), (4, s[1]), (5, s[0])]
    for dx, col in row6:
        put_px(img, x0 + dx, y0 + 6, col)

    # dy = 7: cylindrical tin pail lower body curving into base
    row7 = [(0, s[0]), (1, s[3]), (2, s[4]), (3, s[2]), (4, s[1]), (5, s[0])]
    for dx, col in row7:
        put_px(img, x0 + dx, y0 + 7, col)

    # dy = 8: rounded bottom outline resting in wooden seat notch
    for dx in (1, 2, 3, 4):
        put_px(img, x0 + dx, y0 + 8, s[0])


def generate_lunch_carousel() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = PAL["wood"]
    stone = PAL["stone"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    cx, cy = 15.5, 21.5
    rx, ry = 14.8, 10.7

    # Precompute wooden platter top ellipse bounds per column x in 1..30
    platter_bounds = {}
    for x in range(1, 31):
        nx = (x - cx) / rx
        dy = ry * math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(cy - dy))
        y_bot = int(round(cy + dy))
        wall_h = 4 if x in (1, 30) else 5
        platter_bounds[x] = (y_top, y_bot, y_bot + wall_h)

    # 1. Low broad stone foot + iron swivel collar + ground contact shadow (under overhanging platter)
    rx_foot = 10.8
    for x in range(4, 29):
        # Soft side overhang ground shadow wisps
        if x in (4, 27, 28):
            sy = 37 if x == 4 else (38 if x == 27 else 37)
            put_px(img, x, sy, pavement[0])

    for x in range(5, 27):
        nfx = (x - cx) / rx_foot
        dfy = 3.8 * math.sqrt(max(0.0, 1.0 - nfx * nfx))
        y_foot_bot = int(round(37.5 + dfy))
        y_plat_bot = platter_bounds[x][2]

        # Opaque contact shadow hugging underside of stone foot (biased slightly bottom-right)
        if 6 <= x <= 26:
            sh_col = ink[0] if 9 <= x <= 24 else pavement[0]
            put_px(img, x, y_foot_bot + 1, sh_col)
            if 13 <= x <= 23:
                put_px(img, x + 1, y_foot_bot + 1, pavement[0])

        for y in range(y_plat_bot + 1, y_foot_bot + 1):
            if x in (5, 26) or y == y_foot_bot:
                put_px(img, x, y, stone[0])
            elif y == y_plat_bot + 1 and 8 <= x <= 23:
                # Recessed dark iron swivel bearing collar directly under wooden disc
                if x in (8, 23):
                    put_px(img, x, y, asphalt[0])
                elif x in (11, 12):
                    put_px(img, x, y, asphalt[3])
                elif x < 16:
                    put_px(img, x, y, asphalt[2])
                else:
                    put_px(img, x, y, asphalt[1])
            else:
                # Low carved stone foot blocks shaded top-left to bottom-right
                if x <= 9:
                    sc = stone[4]
                elif x <= 15:
                    sc = stone[3]
                elif x <= 21:
                    sc = stone[2]
                else:
                    sc = stone[1]
                # Masonry vertical seams & top under-platter cast shadow
                if x in (10, 17, 22):
                    sc = stone[1]
                if y == y_plat_bot + 1:
                    sc = stone[1]
                put_px(img, x, y, sc)

    # 2. Wooden lazy susan platter front side wall (thick overhanging disc edge)
    for x in range(1, 31):
        y_top, y_bot, y_wall_bot = platter_bounds[x]
        for y in range(y_bot + 1, y_wall_bot + 1):
            dy_w = y - y_bot
            if x in (1, 30) or y == y_wall_bot:
                put_px(img, x, y, wood[0])
                continue

            if x <= 5:
                idx = 4
            elif x <= 12:
                idx = 5
            elif x <= 18:
                idx = 4
            elif x <= 23:
                idx = 3
            elif x <= 27:
                idx = 2
            else:
                idx = 1

            # Horizontal turned-wood molding groove along middle of platter side
            if dy_w == 3:
                idx = max(1, idx - 1)
            # Vertical wood stave seams
            if x in (8, 15, 22):
                idx = max(1, idx - 2)

            col = wood[idx]
            # Small dark iron rivet studs on the wooden rim band
            if dy_w == 2 and x in (5, 12, 19, 25):
                col = asphalt[2] if x < 16 else asphalt[1]
            put_px(img, x, y, col)

    # 3. Wooden lazy susan top platter plane (recessed round deck + raised outer tray lip + plank grain)
    deck_pixels = set()
    for x in range(1, 31):
        y_top, y_bot, _ = platter_bounds[x]
        for y in range(y_top, y_bot + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.sqrt(nx * nx + ny * ny)
            lit = -0.65 * nx - 0.75 * ny

            if x in (1, 30) or y == y_top:
                put_px(img, x, y, wood[0])
                continue

            if y == y_bot:
                # 3D beveled front rim edge separating top surface from vertical wooden side wall
                if 5 <= x <= 13:
                    bcol = wood[6]
                elif x <= 18:
                    bcol = wood[5]
                elif x <= 24:
                    bcol = wood[3]
                else:
                    bcol = wood[2]
                put_px(img, x, y, bcol)
                continue

            if r >= 0.82:
                # Raised outer wooden rim lip
                if lit > 0.25:
                    col = wood[6]
                elif lit >= -0.25:
                    col = wood[5]
                else:
                    col = wood[3] if lit < -0.55 else wood[4]
            elif r >= 0.74:
                # Inner step of the raised wooden tray rim
                if lit > 0.05:
                    col = wood[2]
                elif lit < -0.20:
                    col = wood[5]
                else:
                    col = wood[3]
            else:
                # Recessed rotating wooden deck with plank seams and subtle grain
                deck_pixels.add((x, y))
                if lit > 0.32:
                    idx = 5
                elif lit >= -0.28:
                    idx = 4
                else:
                    idx = 3

                if y in (15, 19, 24, 28):
                    idx = max(2, idx - 1)
                elif y in (16, 20, 25) and (x + y * 3) % 7 == 0 and lit > -0.1:
                    idx = min(6, idx + 1)

                col = wood[idx]

            put_px(img, x, y, col)

    # 4. Completely flush central iron pivot plate (zero post height)
    for dx in (15, 16):
        put_px(img, dx, 20, asphalt[0])
        put_px(img, dx, 22, asphalt[0])
    put_px(img, 14, 21, asphalt[0])
    put_px(img, 15, 21, asphalt[4])
    put_px(img, 16, 21, asphalt[2])
    put_px(img, 17, 21, asphalt[0])

    # 5. Six small tin lunch pails with lids arranged in a 3/4 hexagonal ring on the turntable
    pails = [
        (9, 7, False),    # Back-left
        (17, 7, False),   # Back-right
        (3, 14, False),   # Mid-left
        (23, 14, True),   # Mid-right
        (9, 21, False),   # Front-left
        (17, 21, True),   # Front-right
    ]

    # Recessed wooden seat notches & bottom-right cast shadows on the platter deck
    for px0, py0, _ in pails:
        for sx in range(px0 + 1, px0 + 6):
            for sy in (py0 + 8, py0 + 9):
                if (sx, sy) in deck_pixels:
                    put_px(img, sx, sy, wood[1] if sy == py0 + 8 else wood[2])
        for sy in range(py0 + 6, py0 + 9):
            if (px0 + 6, sy) in deck_pixels:
                put_px(img, px0 + 6, sy, wood[2])

    # Paint the six tin lunch pails back-to-front
    for px0, py0, is_shaded in pails:
        draw_tin_pail(img, px0, py0, shaded=is_shaded)

    return img


def verify_sprite(img: Image.Image, expected_size=(32, 48)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = generate_lunch_carousel()
    verify_sprite(sprite, expected_size=(32, 48))
    out_path = os.path.join(out_dir, "fa-dwarven-hex-lunch-carousel.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()