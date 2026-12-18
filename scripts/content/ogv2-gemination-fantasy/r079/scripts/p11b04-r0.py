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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for shades in PALETTE.values()
    for color in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def put(px, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < 48 and 0 <= y < 32:
        px[x, y] = rgba


def hspan(px, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, x, y, rgba)


def draw_icy_bobsled() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()
    _ = ImageDraw.Draw(img)

    # 1. Opaque soft multi-tone contact shadow on the icy ground plane
    hspan(px, 5, 16, 25, col("kawara", 2))
    hspan(px, 7, 15, 25, col("kawara", 1))
    hspan(px, 27, 40, 25, col("kawara", 2))
    hspan(px, 29, 39, 25, col("kawara", 1))

    hspan(px, 7, 42, 26, col("kawara", 2))
    hspan(px, 9, 40, 26, col("kawara", 1))
    hspan(px, 11, 18, 26, col("kawara", 0))
    hspan(px, 32, 39, 26, col("kawara", 0))

    hspan(px, 10, 41, 27, col("kawara", 2))
    hspan(px, 12, 39, 27, col("kawara", 1))
    hspan(px, 13, 17, 27, col("kawara", 0))
    hspan(px, 33, 38, 27, col("kawara", 0))

    # 2. Four short steel runners (2 far-side at y=23, 2 near-side at y=25 for 3/4 view)
    s0 = col("steel", 0)
    s2 = col("steel", 2)
    s3 = col("steel", 3)
    s4 = col("steel", 4)
    s5 = col("steel", 5)
    s6 = col("steel", 6)

    # Far-front runner (x=4..11, blade at y=23)
    put(px, 4, 21, s0)
    put(px, 4, 22, s4)
    put(px, 5, 22, s3)
    put(px, 4, 23, s0)
    for sx in (6, 9):
        put(px, sx, 21, s0)
        put(px, sx + 1, 21, s2)
        put(px, sx, 22, s0)
        put(px, sx + 1, 22, s2)
    put(px, 8, 22, s0)
    put(px, 11, 22, s0)
    far_front_blade = [s4, s4, s3, s3, s3, s2, s0]
    for i, c_val in enumerate(far_front_blade):
        put(px, 5 + i, 23, c_val)
    hspan(px, 5, 10, 24, s0)

    # Far-rear runner (x=26..33, blade at y=23)
    put(px, 26, 22, s4)
    put(px, 27, 22, s3)
    put(px, 26, 23, s0)
    put(px, 28, 22, s0)
    put(px, 29, 22, s2)
    put(px, 30, 22, s0)
    put(px, 31, 22, s2)
    put(px, 32, 22, s0)
    put(px, 33, 22, s0)
    far_rear_blade = [s4, s4, s3, s3, s3, s2, s0]
    for i, c_val in enumerate(far_rear_blade):
        put(px, 27 + i, 23, c_val)
    hspan(px, 27, 32, 24, s0)

    # Near-front runner (x=9..18, blade at y=25)
    for sy in (22, 23):
        put(px, 11, sy, s0)
        put(px, 12, sy, s4)
        put(px, 13, sy, s0)
        put(px, 15, sy, s0)
        put(px, 16, sy, s3)
        put(px, 17, sy, s0)
    put(px, 9, 23, s0)
    put(px, 9, 24, s6)
    put(px, 10, 24, s5)
    put(px, 9, 25, s0)
    hspan(px, 11, 18, 24, s0)
    put(px, 12, 24, s3)
    put(px, 16, 24, s2)
    near_front_blade = [s6, s6, s5, s5, s5, s4, s4, s3, s0]
    for i, c_val in enumerate(near_front_blade):
        put(px, 10 + i, 25, c_val)
    hspan(px, 10, 17, 26, s0)

    # Near-rear runner (x=31..40, blade at y=25)
    for sy in (22, 23):
        put(px, 33, sy, s0)
        put(px, 34, sy, s4)
        put(px, 35, sy, s0)
        put(px, 37, sy, s0)
        put(px, 38, sy, s3)
        put(px, 39, sy, s0)
    put(px, 31, 23, s0)
    put(px, 31, 24, s6)
    put(px, 32, 24, s5)
    put(px, 31, 25, s0)
    hspan(px, 33, 40, 24, s0)
    put(px, 34, 24, s3)
    put(px, 38, 24, s2)
    near_rear_blade = [s6, s6, s5, s5, s5, s4, s4, s3, s0]
    for i, c_val in enumerate(near_rear_blade):
        put(px, 32 + i, 25, c_val)
    hspan(px, 32, 39, 26, s0)

    # 3. Rear steel push-bar handle at stern (x=44..45)
    put(px, 44, 9, s0)
    put(px, 45, 9, s0)
    put(px, 44, 10, s5)
    put(px, 45, 10, s4)
    put(px, 45, 11, s2)
    put(px, 44, 12, s0)
    put(px, 45, 12, s0)

    # 4. Crimson racing hull silhouette (blunt curved nose on left, sleek tail on right)
    hull_bounds: dict[int, tuple[int, int]] = {}
    for x in range(3, 45):
        if x == 3:
            yt, yb = 12, 16
        elif x == 4:
            yt, yb = 10, 18
        elif x == 5:
            yt, yb = 9, 19
        elif x == 6:
            yt, yb = 8, 19
        elif x in (7, 8):
            yt, yb = 7, 20
        elif x in (9, 10, 11):
            yt, yb = 6, 20
        elif 12 <= x <= 39:
            yt, yb = 6, 21
        elif x in (40, 41, 42):
            yt, yb = 6, 20
        elif x == 43:
            yt, yb = 7, 19
        else:  # x == 44
            yt, yb = 9, 17
        hull_bounds[x] = (yt, yb)

    hull_mask = set()
    for x, (yt, yb) in hull_bounds.items():
        for y in range(yt, yb + 1):
            hull_mask.add((x, y))

    m0 = col("maple", 0)
    m1 = col("maple", 1)
    m2 = col("maple", 2)
    r2 = col("red", 2)
    r3 = col("red", 3)
    r4 = col("red", 4)
    r5 = col("red", 5)

    # Shade hull interior distinguishing 3/4 top plane (y<=14) from side face (y>=15)
    for x, y in hull_mask:
        if x <= 6:
            y_chine = 13
        elif x <= 9:
            y_chine = 13
        elif x <= 40:
            y_chine = 14
        elif x <= 42:
            y_chine = 13
        else:
            y_chine = 12

        if y < y_chine:
            # Top plane (nose dome, cockpit rims, rear deck)
            if x <= 14:
                if 5 <= x <= 9 and 9 <= y <= 11:
                    c_val = r5 if (x <= 7 and y <= 10) else r4
                elif y <= 9 or x <= 8:
                    c_val = r4
                else:
                    c_val = r3
            elif x <= 38:
                c_val = r4 if (y == 7 and x <= 28) else r3
            else:
                c_val = r3 if (y <= 8 and x <= 41) else r2
        elif y == y_chine:
            # Bright chine ridge separating top plane and vertical hull side
            if x <= 33:
                c_val = r4
            elif x <= 41:
                c_val = r3
            else:
                c_val = r2
        else:
            # Front/side hull vertical face showing depth, racing stripe & shading
            dy = y - y_chine
            if dy == 1:
                c_val = r3 if x <= 36 else r2
            elif dy == 2:
                c_val = r3 if x <= 24 else r2
            elif dy == 3:
                # Cream aerodynamic racing stripe with slanted speed breaks
                if 15 <= x <= 41 and x not in (17, 18, 21):
                    if x <= 26:
                        c_val = col("cream", 5)
                    elif x <= 36:
                        c_val = col("cream", 4)
                    else:
                        c_val = col("cream", 2)
                else:
                    c_val = r2 if x <= 34 else m2
            elif dy == 4:
                c_val = r2 if x <= 22 else m2
            elif dy == 5:
                c_val = m2 if x <= 28 else m1
            else:
                c_val = m1
        put(px, x, y, c_val)

    # Crisp 1px material-ramp outline around crimson hull
    for x, y in hull_mask:
        if (
            (x - 1, y) not in hull_mask
            or (x + 1, y) not in hull_mask
            or (x, y - 1) not in hull_mask
            or (x, y + 1) not in hull_mask
        ):
            put(px, x, y, m0)

    # Low rear tail fin catchlight at x=40..42
    hspan(px, 40, 42, 7, r4)

    # 5. Open-top tandem cockpit with two dark seat wells & two sculpted bucket seats
    k0 = col("kuro", 0)
    k1 = col("kuro", 1)
    k2 = col("kuro", 2)
    k3 = col("kuro", 3)
    k4 = col("kuro", 4)
    k5 = col("kuro", 5)

    # Carve Front Seat Well (x=15..25, y=8..13) and Rear Seat Well (x=28..38, y=8..13)
    for wx0, wx1 in ((15, 25), (28, 38)):
        for x in range(wx0, wx1 + 1):
            for y in range(8, 14):
                if (x == wx0 or x == wx1) and y in (8, 13):
                    put(px, x, y, m1)
                elif y in (8, 13) or x == wx0:
                    put(px, x, y, k0)
                else:
                    put(px, x, y, k1)

    # Floor ribs & single dark-steel control bars deep in footwells
    for fy in range(9, 13):
        put(px, 18, fy, k2)
        put(px, 31, fy, k2)
    put(px, 16, 10, s3)
    put(px, 16, 11, s2)
    put(px, 29, 10, s2)
    put(px, 29, 11, k3)

    # Center tandem deck bridge separating the two wells (x=26..27)
    for y in range(8, 14):
        put(px, 26, y, m2 if y in (8, 13) else r2)
        put(px, 27, y, r3 if y < 12 else r2)
    put(px, 26, 7, r4)
    put(px, 27, 7, r4)
    put(px, 26, 14, r4)
    put(px, 27, 14, r4)

    # Draw two tandem bucket seats (Pilot at x=20..25, Brakeman at x=33..38)
    for sx in (20, 33):
        # Seat bottom cushion & side bolster
        for y in range(9, 12):
            put(px, sx, y, k3 if y <= 10 else k2)
            put(px, sx + 1, y, k3 if y == 9 else k2)
            put(px, sx + 2, y, k2)
        hspan(px, sx, sx + 4, 12, k1)

        # Reclined bucket backrest & headrest rising 1px proud of top rim
        bx = sx + 3
        put(px, bx + 1, 5, k0)
        put(px, bx + 2, 5, k0)
        put(px, bx, 6, k0)
        put(px, bx + 1, 6, k5)
        put(px, bx + 2, 6, k4)
        put(px, bx + 3, 6, k0)

        put(px, bx, 7, k4)
        put(px, bx + 1, 7, k4)
        put(px, bx + 2, 7, k2)

        for y in range(8, 12):
            put(px, bx, y, k4 if y <= 9 else k3)
            put(px, bx + 1, y, k3 if y <= 10 else k2)
            put(px, bx + 2, y, k1)

    # 6. Delicate icy frost clinging to nose chin, hull edges, tail & runner struts
    cw0 = col("coolwhite", 0)
    cw2 = col("coolwhite", 2)
    cw3 = col("coolwhite", 3)
    cw4 = col("coolwhite", 4)
    cw5 = col("coolwhite", 5)
    gl6 = col("glass", 6)

    # Leading nose chin frost crust
    frost_pixels = [
        (3, 16, cw0),
        (4, 16, cw4),
        (4, 17, cw5),
        (4, 18, cw0),
        (5, 17, gl6),
        (5, 18, cw4),
        (5, 19, cw0),
        (6, 18, cw3),
        (6, 19, cw2),
        (7, 19, cw4),
        (7, 20, cw0),
        (8, 19, gl6),
        (8, 20, cw0),
        (9, 19, cw3),
        # Upper nose edge rime glint
        (5, 9, cw0),
        (6, 8, cw0),
        (6, 9, cw4),
        (7, 8, cw3),
        # Lower hull chine frost patches
        (13, 20, cw3),
        (14, 20, cw5),
        (14, 21, cw0),
        (15, 20, gl6),
        (15, 21, cw0),
        (16, 20, cw2),
        (23, 20, cw3),
        (24, 20, cw4),
        (24, 21, cw0),
        (25, 20, gl6),
        (34, 20, cw2),
        (35, 20, cw4),
        (35, 21, cw0),
        (36, 20, gl6),
        (36, 21, cw0),
        (37, 20, cw3),
        # Tail edge frost
        (41, 19, cw3),
        (41, 20, cw0),
        (42, 19, cw4),
        (42, 20, cw0),
        (43, 18, gl6),
        (42, 7, gl6),
        (43, 8, cw3),
        # Strut ice rime glints
        (12, 22, cw4),
        (34, 22, cw4),
    ]
    for fx, fy, fc in frost_pixels:
        put(px, fx, fy, fc)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-icy-bobsled"
    img = draw_icy_bobsled()
    validate_sprite(img, (48, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()