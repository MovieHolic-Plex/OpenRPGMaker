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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb() -> set[tuple[int, int, int]]:
    allowed: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            allowed.add((r, g, b))
    return allowed


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> None:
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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def draw_timber_wedges() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # Light timber material ramp (cedar) + pale fresh-split accent (cream) + deep shadow (wood)
    c_out = hex_to_rgba(PALETTE["cedar"][0])   # #3b2634 dark timber outline & deep splits
    c_end1 = hex_to_rgba(PALETTE["cedar"][1])  # #5a3b38 battered butt dark shade
    c_end2 = hex_to_rgba(PALETTE["cedar"][2])  # #7a543e battered butt mid & dark grain
    c_side1 = hex_to_rgba(PALETTE["cedar"][3]) # #9a7048 lower front triangular face
    c_side2 = hex_to_rgba(PALETTE["cedar"][4]) # #b88e5c main front face & top wood grain
    c_top1 = hex_to_rgba(PALETTE["cedar"][5])  # #d2ac78 pale oak sloping top main
    c_top2 = hex_to_rgba(PALETTE["cedar"][6])  # #e6c898 bright pale oak top & ridge
    c_hi = hex_to_rgba(PALETTE["cream"][5])    # #f2e8c4 sharpest ridge / split-lip glint
    c_shad = hex_to_rgba(PALETTE["wood"][0])   # #1e1420 ground contact shadow & deepest notch

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 16:
            px[x, y] = col

    # -------------------------------------------------------------------------
    # Ground contact shadows (opaque dark ramp pixels only)
    # -------------------------------------------------------------------------
    # Under Wedge 1 (left)
    draw.line([(3, 11), (4, 11)], fill=c_out)
    draw.line([(5, 12), (7, 12)], fill=c_shad)
    put(8, 12, c_out)

    # Under Wedge 2 (foreground center-right)
    put(10, 15, c_out)
    put(11, 15, c_out)
    draw.line([(12, 15), (25, 15)], fill=c_shad)
    put(26, 15, c_out)
    put(27, 14, c_shad)
    put(28, 13, c_shad)
    put(29, 12, c_out)

    # -------------------------------------------------------------------------
    # WEDGE 1: Back-left sharp triangular oak wedge (x=1..15, y=3..11)
    # Pointed tip at (1, 9), pale sloping top, triangular front, dark split butt
    # -------------------------------------------------------------------------
    y_tb1 = {
        2: 8, 3: 8,
        4: 7, 5: 7,
        6: 6, 7: 6,
        8: 5, 9: 5,
        10: 4, 11: 4, 12: 4,
        13: 3, 14: 3,
    }
    y_ft1 = {
        2: 9, 3: 9,
        4: 8, 5: 8, 6: 8,
        7: 7, 8: 7, 9: 7,
        10: 6, 11: 6,
    }
    y_bot1 = {
        2: 10, 3: 10, 4: 10,
        5: 11, 6: 11, 7: 11, 8: 11, 9: 11, 10: 11, 11: 11,
    }

    # Razor-sharp 1px leading point
    put(1, 9, c_out)

    # Sloping pale top + acute triangular front face (x=2..11)
    for x in range(2, 12):
        yt = y_tb1[x]
        yf = y_ft1[x]
        yb = y_bot1[x]
        put(x, yt, c_out)
        # Pale sloping top plane
        for y in range(yt + 1, yf + 1):
            put(x, y, c_top2 if (y == yf or x % 2 == 0) else c_top1)
        # Triangular front vertical face
        for y in range(yf + 1, yb):
            put(x, y, c_side1 if y == yb - 1 else c_side2)
        put(x, yb, c_out)

    # Wedge 1 visible wood grain streaks
    for gx, gy in [(5, 8), (6, 7), (7, 7), (10, 5)]:
        put(gx, gy, c_side2)
    put(10, 6, c_hi)
    for gx, gy in [(6, 9), (7, 9), (8, 9)]:
        put(gx, gy, c_end2)
    for gx, gy in [(8, 8), (9, 8)]:
        put(gx, gy, c_top1)

    # Wedge 1 dark battered square butt end (x=12..15)
    # Column 11 vertical corner crease shading
    for y in range(7, 11):
        put(11, y, c_end2 if y < 9 else c_side1)
    # Column 12
    put(12, 4, c_out)
    put(12, 5, c_top1)
    for y in range(6, 11):
        put(12, y, c_end2 if y <= 7 else c_end1)
    put(12, 11, c_out)
    # Column 13
    put(13, 3, c_out)
    put(13, 4, c_top1)
    for y in range(5, 10):
        put(13, y, c_end2 if y == 5 else c_end1)
    put(13, 10, c_out)
    # Column 14..15 right butt boundary + interior cavity filler
    for y in range(3, 10):
        put(14, y, c_end1 if 4 <= y <= 8 else c_out)
    for y in range(3, 10):
        put(15, y, c_out)

    # Split crack across Wedge 1's battered butt end
    for sx, sy in [(14, 8), (13, 8), (12, 9), (11, 9), (10, 9)]:
        put(sx, sy, c_out)
    put(11, 10, c_top1)

    # -------------------------------------------------------------------------
    # WEDGE 2: Foreground oversized triangular oak wedge (x=8..30, y=3..14)
    # Pointed tip at (8, 13), long pale top, crisp triangle front, split butt
    # -------------------------------------------------------------------------
    y_tb2 = {}
    for x in range(9, 31):
        y_tb2[x] = 12 - ((x - 9) * 9 + 10) // 21

    y_ft2 = {
        9: 13, 10: 13,
        11: 12, 12: 12, 13: 12,
        14: 11, 15: 11, 16: 11,
        17: 10, 18: 10, 19: 10,
        20: 9, 21: 9, 22: 9,
        23: 8, 24: 8,
        25: 7, 26: 7,
    }

    # Razor-sharp 1px foreground point
    put(8, 13, c_out)

    # Sloping pale top + acute triangular front face (x=9..26)
    for x in range(9, 27):
        yt = y_tb2[x]
        yf = y_ft2[x]
        yb = 14
        put(x, yt, c_out)
        # Pale sloping top plane
        for y in range(yt + 1, yf + 1):
            if y == yf and x >= 11:
                put(x, y, c_top2)
            elif y == yt + 1:
                put(x, y, c_top2 if x < 20 else c_top1)
            else:
                put(x, y, c_top1)
        # Acute right-triangle front vertical face
        for y in range(yf + 1, yb):
            if y == yb - 1 and yb - yf >= 3:
                put(x, y, c_side1)
            else:
                put(x, y, c_side2)
        put(x, yb, c_out)

    # Sharp ridge highlights on Wedge 2
    for hx, hy in [(12, 12), (13, 12), (17, 10), (18, 10), (23, 8), (24, 8), (25, 7)]:
        put(hx, hy, c_hi)

    # Visible oak wood grain streaks on Wedge 2's pale top plane
    for gx, gy in [
        (13, 11), (14, 10), (15, 10), (16, 9),
        (20, 8), (21, 7), (22, 7), (23, 6), (24, 6),
    ]:
        put(gx, gy, c_side2)

    # Visible oak wood grain streaks on Wedge 2's triangular front face
    for gx, gy in [
        (14, 12), (15, 12), (16, 12), (17, 11), (18, 11),
        (20, 12), (21, 12), (22, 12), (23, 11), (24, 11),
    ]:
        put(gx, gy, c_end2)
    for gx, gy in [(15, 11), (16, 11), (20, 10), (21, 10), (22, 10)]:
        put(gx, gy, c_top1)

    # Wedge 2 dark battered square butt end facing front-right (x=26..30)
    # Column 26 front-butt vertical ridge
    put(26, 7, c_top2)
    for y in range(8, 14):
        put(26, y, c_side1 if y in (9, 10) else c_end2)
    put(26, 14, c_out)

    # Column 27: pale top continues at y=5, top-butt edge at y=6, butt face y=7..12
    put(27, 4, c_out)
    put(27, 5, c_top1)
    put(27, 6, c_end2)
    for y in range(7, 13):
        put(27, y, c_end2 if y in (7, 10) else c_end1)
    put(27, 13, c_out)

    # Column 28: pale top tip at y=4, top-butt edge at y=5, butt face y=6..11
    put(28, 4, c_out)
    put(28, 5, c_side2)
    for y in range(6, 12):
        put(28, y, c_end2 if y == 6 else c_end1)
    put(28, 12, c_out)

    # Column 29: top outline y=3, top-butt edge y=4, butt face y=5..10
    put(29, 3, c_out)
    put(29, 4, c_end2)
    for y in range(5, 11):
        put(29, y, c_end1)
    put(29, 11, c_out)

    # Column 30: right vertical outline of butt end with an open V-notch split at (30, 7)
    for y in range(3, 7):
        put(30, y, c_out)
    px[30, 7] = (0, 0, 0, 0)  # open split V-notch breaking the battered edge
    for y in range(8, 12):
        put(30, y, c_out)

    # Deep split crack shooting from the V-notch across the butt and onto the wedge face
    put(29, 7, c_shad)
    for sx, sy in [(28, 7), (27, 8), (26, 8), (25, 9), (24, 9), (23, 10)]:
        put(sx, sy, c_out)
    # Bright freshly split wood lip catching top-left light below the crack
    put(29, 8, c_side1)
    put(28, 8, c_side2)
    put(27, 9, c_side1)
    put(25, 10, c_top2)
    put(24, 10, c_top1)
    # Secondary small hammer check-split near upper butt
    put(28, 5, c_out)

    # Contact shadow cast onto Wedge 2's pale top where Wedge 3 rests on it
    for cx, cy in [(18, 9), (19, 9), (20, 9), (21, 8), (22, 7)]:
        put(cx, cy, c_side1)

    # -------------------------------------------------------------------------
    # WEDGE 3: Top stepped triangular oak wedge resting across the heap (x=6..23, y=1..8)
    # Pointed tip at (6, 4), pale top, triangular front, split square butt end
    # -------------------------------------------------------------------------
    y_tb3 = {
        7: 3, 8: 3, 9: 3, 10: 3, 11: 3,
        12: 2, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2,
        18: 1, 19: 1, 20: 1,
    }
    y_ft3 = {
        7: 4, 8: 4, 9: 4, 10: 4, 11: 4, 12: 4, 13: 4, 14: 4, 15: 4, 16: 4, 17: 4,
        18: 3, 19: 3, 20: 3,
    }
    y_bot3 = {
        7: 5, 8: 5, 9: 5,
        10: 6, 11: 6, 12: 6,
        13: 7, 14: 7, 15: 7,
        16: 8, 17: 8, 18: 8, 19: 8, 20: 8,
    }

    # Razor-sharp 1px upper-left overhanging point
    put(6, 4, c_out)

    # Sloping pale top + acute triangular front face (x=7..20)
    for x in range(7, 21):
        yt = y_tb3[x]
        yf = y_ft3[x]
        yb = y_bot3[x]
        put(x, yt, c_out)
        for y in range(yt + 1, yf + 1):
            put(x, y, c_top2 if y == yf else c_top1)
        for y in range(yf + 1, yb):
            put(x, y, c_side1 if (y == yb - 1 and yb - yf >= 3) else c_side2)
        put(x, yb, c_out)

    # Crisp top-left highlights & wood grain on Wedge 3
    for hx, hy in [(9, 4), (10, 4), (15, 4), (18, 3)]:
        put(hx, hy, c_hi)
    for gx, gy in [(12, 3), (13, 3), (14, 3), (18, 2), (19, 2)]:
        put(gx, gy, c_side2)
    for gx, gy in [(13, 5), (14, 5), (15, 6), (16, 6), (17, 6)]:
        put(gx, gy, c_end2)
    for gx, gy in [(16, 5), (17, 5), (18, 5)]:
        put(gx, gy, c_top1)

    # Wedge 3 dark battered square butt end (x=20..23) with open V-notch split
    # Column 20 corner edge
    put(20, 3, c_top2)
    for y in range(4, 8):
        put(20, y, c_end2 if y < 6 else c_side1)
    put(20, 8, c_out)

    # Column 21
    put(21, 1, c_out)
    put(21, 2, c_top1)
    for y in range(3, 7):
        put(21, y, c_end2 if y == 3 else c_end1)
    put(21, 7, c_out)

    # Column 22
    put(22, 1, c_out)
    put(22, 2, c_end2)
    put(22, 3, c_out)  # inner vertex of V-notch split
    put(22, 4, c_end1)
    put(22, 5, c_end1)
    put(22, 6, c_out)

    # Column 23 right butt edge with open V-notch split at (23, 3)
    put(23, 1, c_out)
    put(23, 2, c_out)
    px[23, 3] = (0, 0, 0, 0)  # open split notch in silhouette
    put(23, 4, c_out)
    put(23, 5, c_out)

    # Split crack continuing from Wedge 3's V-notch across butt & front ridge
    for sx, sy in [(21, 4), (20, 4), (19, 4), (18, 4)]:
        put(sx, sy, c_out)
    put(19, 3, c_hi)
    put(19, 5, c_top2)
    put(21, 5, c_side1)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_timber_wedges()
    validate_sprite(sprite, (32, 16), allowed_rgb)

    out_path = os.path.join(out_dir, "fa-timber-wedges.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()