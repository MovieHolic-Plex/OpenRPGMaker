import os
import sys
from PIL import Image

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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for x in range(img.width):
        for y in range(img.height):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_crossed_keel_fins():
    """32x16: Two dark wooden triangular boat keel fins with curved concave back edges,
    standing upright and crossed in an X on a small 3/4 wooden block with bolted base flanges.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow underneath the wooden block
    px[7, 15] = col("asphalt", 1)
    for x in range(8, 24):
        px[x, 15] = col("asphalt", 0)
    px[24, 15] = col("asphalt", 1)
    px[5, 14] = col("asphalt", 1)
    px[26, 14] = col("asphalt", 1)

    # 2. Small 3/4 wooden support block (x=6..25, y=10..14)
    # Back top outline
    for x in range(7, 26):
        px[x, 10] = col("cedar", 0)
    # Top plane (y=11, x=7..23)
    for x in range(7, 24):
        px[x, 11] = col("cedar", 6) if x <= 16 else col("cedar", 5)
    # Left & right vertical outlines of block
    for y in range(11, 15):
        px[6, y] = col("cedar", 0)
    for y in range(10, 14):
        px[25, y] = col("cedar", 0)
    # Shaded 3/4 right side face of block
    for y in range(11, 14):
        px[24, y] = col("cedar", 1)
    # Front vertical face of block (y=12..13, x=7..23) with wood grain
    for x in range(7, 24):
        px[x, 12] = col("cedar", 4) if x <= 15 else col("cedar", 3)
        px[x, 13] = col("cedar", 3) if x <= 14 else col("cedar", 2)
    px[9, 12] = col("cedar", 5)
    px[10, 12] = col("cedar", 5)
    px[15, 12] = col("cedar", 5)
    px[18, 13] = col("cedar", 1)
    px[19, 13] = col("cedar", 1)
    px[22, 13] = col("cedar", 1)
    # Bottom outline of block
    for x in range(6, 25):
        px[x, 14] = col("cedar", 0)

    # Fin B spans (x_left_concave, x_right_spine) per row y=1..10:
    # Sharp hooked tip at top-left (3..6, 1), deeply curved concave back edge on left,
    # widening into a triangular root (17..23, 10) on right side of block.
    fin_b_spans = {
        1: (3, 6),
        2: (5, 9),
        3: (8, 12),
        4: (10, 15),
        5: (11, 17),
        6: (13, 19),
        7: (14, 21),
        8: (15, 22),
        9: (16, 23),
        10: (17, 23),
    }
    # Fin A is the mirrored fin (pointing up-right to 25..28, 1; base at 8..14, 10)
    fin_a_spans = {y: (31 - x1, 31 - x0) for y, (x0, x1) in fin_b_spans.items()}

    fin_a_set = {(x, y) for y, (x0, x1) in fin_a_spans.items() for x in range(x0, x1 + 1)}
    fin_b_set = {(x, y) for y, (x0, x1) in fin_b_spans.items() for x in range(x0, x1 + 1)}

    # 3. Draw Back Fin (Fin A: bottom-left base -> top-right tip)
    for y, (xa0, xa1) in fin_a_spans.items():
        for x in range(xa0, xa1 + 1):
            is_top_edge = (x, y - 1) not in fin_a_set or x == xa0
            is_bot_edge = ((x, y + 1) not in fin_a_set and y < 10) or x == xa1
            if is_top_edge or is_bot_edge:
                px[x, y] = col("darkwood", 0)
            else:
                d_top = x - xa0
                d_bot = xa1 - x
                if d_top == 1:
                    px[x, y] = col("wood", 5) if y <= 6 else col("darkwood", 5)
                elif d_top == 2:
                    px[x, y] = col("darkwood", 4)
                elif d_bot == 1:
                    px[x, y] = col("darkwood", 1)
                elif (x + y) % 3 == 0:
                    px[x, y] = col("darkwood", 4)
                else:
                    px[x, y] = col("darkwood", 3) if d_top <= 3 else col("darkwood", 2)
    # Keep tiny tip highlight inside Fin A's tip at y=1..2
    px[26, 1] = col("darkwood", 5)
    px[24, 2] = col("wood", 5)

    # Cast shadow from Front Fin B onto Back Fin A around the X intersection
    for (x, y) in fin_a_set:
        if (x, y) not in fin_b_set and ((x - 1, y) in fin_b_set or (x, y - 1) in fin_b_set):
            if px[x, y] != col("darkwood", 0):
                px[x, y] = col("darkwood", 1)

    # 4. Draw Front Fin (Fin B: bottom-right base -> top-left tip, crossing in front)
    for y, (xb0, xb1) in fin_b_spans.items():
        for x in range(xb0, xb1 + 1):
            is_top_edge = (x, y - 1) not in fin_b_set or x == xb1
            is_bot_edge = ((x, y + 1) not in fin_b_set and y < 10) or x == xb0
            if is_top_edge or is_bot_edge:
                px[x, y] = col("darkwood", 0)
            else:
                d_spine = xb1 - x
                d_concave = x - xb0
                if d_spine == 1:
                    px[x, y] = col("wood", 5) if y <= 5 else col("darkwood", 5)
                elif d_spine == 2:
                    px[x, y] = col("darkwood", 4)
                elif d_concave == 1:
                    px[x, y] = col("darkwood", 1)
                elif (x - y) % 3 == 0:
                    px[x, y] = col("darkwood", 3)
                else:
                    px[x, y] = col("darkwood", 2)
    # Crisp bevel gleam near Fin B's hooked tip
    px[5, 1] = col("wood", 5)
    px[7, 2] = col("wood", 5)

    # 5. Flat steel mounting flanges & bolts at both square bases on the wooden block (y=11)
    # Left flange (x=7..13, y=11) for Fin A
    px[7, 11] = col("steel", 0)
    px[8, 11] = col("steel", 6)
    px[9, 11] = col("steel", 4)
    px[10, 11] = col("steel", 4)
    px[11, 11] = col("steel", 6)
    px[12, 11] = col("steel", 3)
    px[13, 11] = col("steel", 0)
    for x in range(8, 13):
        px[x, 12] = col("cedar", 2)

    # Right flange (x=18..24, y=11) for Fin B
    px[18, 11] = col("steel", 0)
    px[19, 11] = col("steel", 6)
    px[20, 11] = col("steel", 4)
    px[21, 11] = col("steel", 3)
    px[22, 11] = col("steel", 5)
    px[23, 11] = col("steel", 2)
    px[24, 11] = col("steel", 0)
    for x in range(19, 24):
        px[x, 12] = col("cedar", 1)

    # Exposed wooden block top visible right between the two crossed fin bases (x=14..17)
    px[14, 11] = col("cedar", 5)
    px[15, 11] = col("cedar", 6)
    px[16, 11] = col("cedar", 6)
    px[17, 11] = col("cedar", 5)

    return img


def draw_strapped_banquet_platters():
    """32x16: Three large oval shiny silver platters lying flat and stacked in 3/4 view,
    clear stepped rims and concave top basin, cinched with a buckled leather strap.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    def in_oval(x, y, cy, rx=14.55, ry=4.75):
        return ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0

    p1 = {(x, y) for x in range(32) for y in range(16) if in_oval(x, y, 9.5)}
    p2 = {(x, y) for x in range(32) for y in range(16) if in_oval(x, y, 7.5)}
    p3 = {(x, y) for x in range(32) for y in range(16) if in_oval(x, y, 5.5)}
    well = {(x, y) for x in range(32) for y in range(16) if in_oval(x, y, 5.5, rx=10.5, ry=2.85)}
    all_platters = p1 | p2 | p3

    # 1. Curved contact shadow hugging underneath the bottom platter
    for x in range(32):
        for y in range(12, 16):
            if (x, y) not in all_platters and (x, y - 1) in p1:
                px[x, y] = col("asphalt", 0) if 8 <= x <= 23 else col("asphalt", 1)

    # 2. Lower stacked platters (Platter 1 bottom, then Platter 2 middle)
    for pset in (p1, p2):
        for (x, y) in pset:
            is_edge = (
                (x - 1, y) not in pset
                or (x + 1, y) not in pset
                or (x, y - 1) not in pset
                or (x, y + 1) not in pset
            )
            if is_edge:
                px[x, y] = col("steel", 0)
            else:
                if x <= 6:
                    px[x, y] = col("coolwhite", 5)
                elif x in (8, 9):
                    px[x, y] = col("white", 6)
                elif x <= 12:
                    px[x, y] = col("coolwhite", 4)
                elif x <= 17:
                    px[x, y] = col("steel", 6)
                elif x <= 22:
                    px[x, y] = col("steel", 5)
                elif x <= 26:
                    px[x, y] = col("steel", 4)
                else:
                    px[x, y] = col("steel", 3)

    # 3. Top Platter (Platter 3: outer outline, raised rim, recessed concave inner well)
    specular_rim_pts = {(8, 2), (9, 2), (10, 2), (4, 4), (3, 5)}
    for (x, y) in p3:
        is_edge = (
            (x - 1, y) not in p3
            or (x + 1, y) not in p3
            or (x, y - 1) not in p3
            or (x, y + 1) not in p3
        )
        if is_edge:
            px[x, y] = col("steel", 0)
        elif (x, y) not in well:
            # Raised outer silver rim
            if (x, y) in specular_rim_pts:
                px[x, y] = col("white", 6)
            else:
                light = -(x - 15.5) / 14.5 - (y - 5.5) / 4.7
                if light > 0.55:
                    px[x, y] = col("coolwhite", 5)
                elif light > 0.10:
                    px[x, y] = col("coolwhite", 4)
                elif light > -0.35:
                    px[x, y] = col("steel", 6)
                elif light > -0.80:
                    px[x, y] = col("steel", 5)
                elif light > -1.15:
                    px[x, y] = col("steel", 4)
                else:
                    px[x, y] = col("steel", 3)
        else:
            # Recessed inner dish well
            top_step = (x, y - 1) not in well or (y <= 5 and (x - 1, y) not in well)
            bot_lip = (x, y + 1) not in well or (y >= 6 and (x + 1, y) not in well)
            if top_step:
                px[x, y] = col("steel", 2) if x <= 15 else col("steel", 3)
            elif bot_lip:
                if x <= 16:
                    px[x, y] = col("coolwhite", 5)
                elif x <= 21:
                    px[x, y] = col("coolwhite", 4)
                else:
                    px[x, y] = col("steel", 6)
            else:
                # Polished basin floor with diagonal metallic reflections
                d = x + 2 * y
                if (x, y) == (9, 5):
                    px[x, y] = col("white", 6)
                elif d == 19:
                    px[x, y] = col("coolwhite", 5)
                elif d in (18, 20):
                    px[x, y] = col("coolwhite", 4)
                elif d in (29, 30):
                    px[x, y] = col("steel", 6)
                elif x <= 20:
                    px[x, y] = col("steel", 5)
                else:
                    px[x, y] = col("steel", 4)

    # 4. Cast shadow from strap and buckle onto the silver platters (right side)
    for y in (2, 3, 4, 5, 6):
        px[18, y] = col("steel", 3) if y in (2, 6) else col("steel", 2)
    for y in (8, 9, 10):
        px[19, y] = col("steel", 3)
    px[18, 11] = col("steel", 3)
    px[18, 13] = col("steel", 3)

    # 5. Wide leather strap cinching across the platter stack (x=13..17, y=1..14)
    for x in range(13, 18):
        px[x, 1] = col("cha", 0)
        px[x, 14] = col("cha", 0)

    # Top bend over back rim (y=2) and slight conform dip into inner dish step (y=3)
    px[13, 2], px[14, 2], px[15, 2], px[16, 2], px[17, 2] = (
        col("cha", 0),
        col("cha", 6),
        col("cha", 5),
        col("cha", 4),
        col("cha", 0),
    )
    px[13, 3], px[14, 3], px[15, 3], px[16, 3], px[17, 3] = (
        col("cha", 0),
        col("cha", 3),
        col("cha", 2),
        col("cha", 1),
        col("cha", 0),
    )

    # Taut strap across platter top well (y=4..6)
    for y in (4, 5, 6):
        px[13, y] = col("cha", 0)
        px[14, y] = col("cha", 5)
        px[15, y] = col("cha", 4)
        px[16, y] = col("cha", 3)
        px[17, y] = col("cha", 0)

    # Vertical front strap below buckle across stacked rims (y=11..13) with belt hole
    for y in (11, 12, 13):
        px[13, y] = col("cha", 0)
        px[14, y] = col("cha", 4) if y != 12 else col("cha", 3)
        px[15, y] = col("cha", 0) if y == 12 else col("cha", 3)
        px[16, y] = col("cha", 2)
        px[17, y] = col("cha", 0)

    # 6. Shiny gold/brass rectangular buckle with center prong (x=12..18, y=7..10)
    buckle_rows = {
        7: [
            col("yellow", 0),
            col("yellow", 5),
            col("yellow", 5),
            col("yellow", 4),
            col("yellow", 4),
            col("yellow", 3),
            col("yellow", 0),
        ],
        8: [
            col("yellow", 0),
            col("yellow", 5),
            col("cha", 1),
            col("yellow", 5),
            col("cha", 1),
            col("yellow", 3),
            col("yellow", 0),
        ],
        9: [
            col("yellow", 0),
            col("yellow", 4),
            col("cha", 2),
            col("yellow", 4),
            col("cha", 1),
            col("yellow", 2),
            col("yellow", 0),
        ],
        10: [
            col("yellow", 0),
            col("yellow", 4),
            col("yellow", 3),
            col("yellow", 3),
            col("yellow", 2),
            col("yellow", 1),
            col("yellow", 0),
        ],
    }
    for y, row_cols in buckle_rows.items():
        for i, rgba in enumerate(row_cols):
            px[12 + i, y] = rgba

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-crossed-keel-fins": (draw_crossed_keel_fins(), (32, 16)),
        "fa-strapped-banquet-platters": (draw_strapped_banquet_platters(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()