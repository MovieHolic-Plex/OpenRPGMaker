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


ALLOWED_RGBS = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put_px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        r, g, b = hex_to_rgb(hex_color)
        img.putpixel((x, y), (r, g, b, 255))


def hspan(img, y, x0, x1, hex_color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, hex_color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_walnut_spectacle_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asp = PALETTE["asphalt"]
    dw = PALETTE["darkwood"]
    cha = PALETTE["cha"]
    ced = PALETTE["cedar"]
    fol = PALETTE["foliage"]
    mos = PALETTE["moss"]
    yel = PALETTE["yellow"]
    blu = PALETTE["blue"]
    gls = PALETTE["glass"]
    cwh = PALETTE["coolwhite"]

    # 1. Soft opaque contact shadow on the ground
    hspan(img, 26, 9, 22, asp[1])
    hspan(img, 27, 6, 25, asp[1])
    hspan(img, 27, 8, 23, asp[0])
    hspan(img, 28, 7, 24, asp[1])
    hspan(img, 28, 9, 22, asp[0])
    hspan(img, 29, 10, 21, asp[1])

    # 2. Forked twig stand trunk and spreading root toes
    twig_rows = {
        21: [(11, dw[0]), (12, dw[4]), (13, dw[4]), (14, dw[3]), (15, dw[3]), (16, dw[2]), (17, dw[1]), (18, dw[0])],
        22: [(11, dw[0]), (12, dw[4]), (13, dw[5]), (14, dw[4]), (15, dw[3]), (16, dw[2]), (17, dw[1]), (18, dw[0])],
        23: [(12, dw[0]), (13, dw[5]), (14, dw[4]), (15, dw[3]), (16, dw[2]), (17, dw[1]), (18, dw[0])],
        24: [
            (10, dw[0]), (11, dw[4]), (12, dw[5]), (13, dw[4]), (14, dw[3]),
            (15, dw[3]), (16, dw[2]), (17, dw[2]), (18, dw[2]), (19, dw[1]), (20, dw[0]),
        ],
        25: [
            (8, dw[0]), (9, dw[4]), (10, dw[5]), (11, mos[4]), (12, mos[3]),
            (13, dw[4]), (14, dw[3]), (15, dw[2]), (16, dw[2]), (17, dw[2]),
            (18, dw[3]), (19, dw[2]), (20, dw[2]), (21, dw[1]), (22, dw[0]),
        ],
        26: [
            (7, dw[0]), (8, dw[5]), (9, dw[4]), (10, dw[3]), (11, mos[2]), (12, dw[1]),
            (13, dw[3]), (14, dw[4]), (15, dw[3]), (16, dw[2]), (17, dw[0]),
            (18, dw[1]), (19, dw[2]), (20, dw[3]), (21, dw[2]), (22, dw[1]), (23, dw[0]),
        ],
        27: [
            (6, dw[0]), (7, dw[4]), (8, dw[3]), (9, dw[2]), (10, dw[1]), (11, dw[0]),
            (13, dw[0]), (14, dw[3]), (15, dw[2]), (16, dw[0]),
            (19, dw[0]), (20, dw[1]), (21, dw[2]), (22, dw[1]), (23, dw[1]), (24, dw[0]),
        ],
        28: [
            (7, dw[0]), (8, dw[0]), (9, dw[0]), (10, dw[0]),
            (14, dw[0]), (15, dw[0]),
            (20, dw[0]), (21, dw[0]), (22, dw[0]), (23, dw[0]),
        ],
    }
    for y, cols in twig_rows.items():
        for x, c in cols:
            put_px(img, x, y, c)

    # 3. Walnut half-shell stand body (horizontal cradle tapering to walnut point on right)
    walnut_spans = {
        2: (9, 19),
        3: (6, 22),
        4: (5, 24),
        5: (4, 26),
        6: (4, 27),
        7: (3, 27),
        8: (3, 28),
        9: (3, 29),
        10: (3, 28),
        11: (3, 27),
        12: (3, 26),
        13: (4, 26),
        14: (4, 25),
        15: (4, 24),
        16: (5, 24),
        17: (6, 23),
        18: (7, 22),
        19: (8, 21),
        20: (10, 19),
        21: (12, 17),
    }

    # Front edge of the horizontal cut top plane (shares 3/4 tilt with spectacles)
    def front_rim_y(x):
        if x <= 4:
            return 11
        if x <= 6:
            return 12
        if x <= 15:
            return 13
        if x <= 22:
            return 12
        if x <= 25:
            return 11
        if x <= 27:
            return 10
        return 9

    for y, (x0, x1) in walnut_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y == 2
                or y == 21
                or (y - 1 in walnut_spans and (x < walnut_spans[y - 1][0] or x > walnut_spans[y - 1][1]))
                or (y + 1 in walnut_spans and (x < walnut_spans[y + 1][0] or x > walnut_spans[y + 1][1]))
            )
            if is_border:
                put_px(img, x, y, cha[0])
                continue

            fry = front_rim_y(x)
            if y <= fry:
                # Top cut woody rim of the walnut half-shell
                if x < 10:
                    c = ced[6] if (y <= 5 or x <= 5) else ced[5]
                elif x < 17:
                    c = ced[5] if y <= 4 else ced[4]
                elif x < 23:
                    c = ced[4]
                else:
                    c = ced[3] if x < 26 else ced[2]
                put_px(img, x, y, c)
            elif y == fry + 1:
                # Raised walnut suture lip right below cut rim
                if x < 9:
                    c = cha[7] if x in (6, 7) else cha[6]
                elif x < 15:
                    c = cha[6] if x < 12 else cha[5]
                elif x < 21:
                    c = cha[4]
                else:
                    c = cha[3] if x < 24 else cha[2]
                put_px(img, x, y, c)
            elif y == fry + 2:
                # Under-lip crease groove
                if x < 10:
                    c = cha[4]
                elif x < 17:
                    c = cha[3]
                elif x < 22:
                    c = cha[2]
                else:
                    c = cha[1]
                put_px(img, x, y, c)
            else:
                # Curved lower exterior dome of walnut shell (top-left lit)
                if y >= 19:
                    c = cha[3] if x < 13 else (cha[2] if x < 17 else cha[1])
                elif x < 9:
                    c = cha[6] if y < 17 else cha[5]
                elif x < 15:
                    c = cha[5] if y < 18 else cha[4]
                elif x < 20:
                    c = cha[4] if y < 17 else cha[3]
                elif x < 23:
                    c = cha[2]
                else:
                    c = cha[1]
                put_px(img, x, y, c)

    # Corrugated walnut shell pits & brainy ridges on the front face
    walnut_texture = [
        # Left lit ridges & pits
        (6, 15, cha[7]), (7, 16, cha[6]), (7, 15, cha[3]), (8, 16, cha[3]),
        (9, 16, cha[6]), (10, 17, cha[5]), (10, 16, cha[2]), (11, 17, cha[2]), (10, 18, cha[3]),
        # Center ridges & pits
        (12, 16, cha[6]), (13, 17, cha[5]), (13, 16, cha[2]), (14, 17, cha[2]), (14, 18, cha[2]),
        (16, 15, cha[5]), (16, 16, cha[4]), (17, 15, cha[2]), (17, 16, cha[2]), (18, 17, cha[1]),
        # Right shaded pits
        (20, 14, cha[3]), (20, 15, cha[3]), (21, 14, cha[1]), (21, 15, cha[1]), (20, 16, cha[1]),
    ]
    for x, y, c in walnut_texture:
        put_px(img, x, y, c)

    # Hollow interior cavity of the walnut top plane
    cavity_spans = {
        4: (8, 21),
        5: (6, 23),
        6: (6, 24),
        7: (5, 25),
        8: (5, 25),
        9: (5, 24),
        10: (6, 23),
        11: (7, 16),
    }
    for y, (x0, x1) in cavity_spans.items():
        for x in range(x0, x1 + 1):
            if y == 4 or x == x0:
                c = dw[0]
            elif y == 5:
                c = dw[1]
            elif x == 15 and 6 <= y <= 10:
                # Subtle natural walnut inner septum divider
                c = dw[3]
            elif x < 15:
                c = dw[2] if y >= 7 else dw[1]
            else:
                c = dw[1]
            put_px(img, x, y, c)

    # 4. Upper clasping fork prongs & small fairy leaf sprout
    fork_clasps = [
        # Left clasping twig fork
        (8, 21, dw[0]), (9, 21, dw[4]), (10, 21, dw[3]), (11, 21, dw[2]),
        (7, 20, dw[0]), (8, 20, dw[5]), (9, 20, dw[4]), (10, 20, dw[3]), (11, 20, dw[0]),
        (6, 19, dw[0]), (7, 19, dw[5]), (8, 19, dw[4]), (9, 19, dw[3]), (10, 19, dw[0]),
        (6, 18, dw[0]), (7, 18, dw[4]), (8, 18, dw[0]),
        # Right clasping twig fork
        (19, 21, dw[2]), (20, 21, dw[2]), (21, 21, dw[1]), (22, 21, dw[0]),
        (19, 20, dw[0]), (20, 20, dw[3]), (21, 20, dw[2]), (22, 20, dw[1]), (23, 20, dw[0]),
        (20, 19, dw[0]), (21, 19, dw[3]), (22, 19, dw[2]), (23, 19, dw[0]),
        (21, 18, dw[0]), (22, 18, dw[2]), (23, 18, dw[0]),
        # Small fairy leaf sprouting left
        (3, 18, fol[0]), (4, 18, fol[0]),
        (2, 19, fol[0]), (3, 19, fol[6]), (4, 19, fol[5]), (5, 19, fol[0]),
        (2, 20, fol[0]), (3, 20, fol[5]), (4, 20, fol[4]), (5, 20, fol[3]),
        (3, 21, fol[0]), (4, 21, fol[0]), (5, 21, fol[0]),
    ]
    for x, y, c in fork_clasps:
        put_px(img, x, y, c)

    # 5. Folded spectacles lying flat across the top of the walnut-shell stand
    # Contact shadow cast by the front wire rims onto the pale walnut cut lip
    for x in range(7, 13):
        put_px(img, x, 13, cha[2])
    for x in range(19, 25):
        put_px(img, x, 12, cha[2])

    # Back folded temple arm (from right hinge at (25, 8) folding flat across top plane)
    back_arm = [
        (25, 7, yel[2]),
        (24, 6, yel[3]), (23, 6, yel[4]),
        (22, 5, yel[4]), (21, 5, yel[4]), (20, 5, yel[3]), (19, 5, yel[3]),
        (18, 5, yel[4]), (17, 5, yel[5]), (16, 5, yel[4]), (15, 5, yel[3]),
        (14, 5, yel[3]), (13, 5, yel[2]),
        (12, 6, yel[1]),  # curved ear-hook tip
    ]
    for x, y, c in back_arm:
        put_px(img, x, y, c)

    # Front folded temple arm (from left hinge at (5, 9), separated by 1px dark hollow gap)
    front_arm = [
        (5, 8, yel[3]), (6, 8, yel[4]),
        (7, 7, yel[5]), (8, 7, yel[5]), (9, 7, yel[4]), (10, 7, yel[4]),
        (11, 7, yel[4]), (12, 7, yel[4]), (13, 7, yel[5]), (14, 7, yel[4]),
        (15, 7, yel[4]), (16, 7, yel[3]),
        (17, 6, yel[3]), (18, 6, yel[2]), (19, 6, yel[2]), (20, 6, yel[1]),  # curved ear-hook tip
    ]
    for x, y, c in front_arm:
        put_px(img, x, y, c)

    # Left thin horizontal oval lens & brass frame (9x4 outer, 7x2 horizontal blue glass)
    left_lens = [
        # Top wire rim (y=9)
        (5, 9, yel[2]), (6, 9, yel[3]), (7, 9, yel[5]), (8, 9, yel[5]),
        (9, 9, yel[4]), (10, 9, yel[4]), (11, 9, yel[3]), (12, 9, yel[2]),
        # Upper lens row (y=10): 7px wide blue glass sliver
        (5, 10, yel[4]),
        (6, 10, gls[5]), (7, 10, cwh[5]), (8, 10, gls[6]), (9, 10, blu[4]),
        (10, 10, blu[4]), (11, 10, blu[3]), (12, 10, blu[3]),
        (13, 10, yel[3]),
        # Lower lens row (y=11): 5px wide curved blue glass sliver
        (5, 11, yel[0]), (6, 11, yel[3]),
        (7, 11, gls[5]), (8, 11, blu[4]), (9, 11, blu[4]), (10, 11, blu[3]), (11, 11, blu[2]),
        (12, 11, yel[2]), (13, 11, yel[1]),
        # Bottom wire rim (y=12)
        (6, 12, yel[0]), (7, 12, yel[3]), (8, 12, yel[4]), (9, 12, yel[3]),
        (10, 12, yel[2]), (11, 12, yel[1]), (12, 12, yel[0]),
    ]
    for x, y, c in left_lens:
        put_px(img, x, y, c)

    # Arched gold nose bridge connecting the flat-lying frames
    bridge = [
        (14, 9, yel[4]), (15, 9, yel[5]), (16, 9, yel[4]),
        (14, 10, yel[0]), (15, 10, yel[1]), (16, 10, yel[0]),
    ]
    for x, y, c in bridge:
        put_px(img, x, y, c)

    # Right thin horizontal oval lens & brass frame (staggered 1px up in 3/4 view: y=8..11)
    right_lens = [
        # Top wire rim (y=8)
        (18, 8, yel[2]), (19, 8, yel[4]), (20, 8, yel[5]), (21, 8, yel[4]),
        (22, 8, yel[4]), (23, 8, yel[3]), (24, 8, yel[2]), (25, 8, yel[2]),
        # Upper lens row (y=9): 7px wide blue glass sliver
        (17, 9, yel[3]),
        (18, 9, gls[5]), (19, 9, cwh[5]), (20, 9, gls[6]), (21, 9, blu[4]),
        (22, 9, blu[4]), (23, 9, blu[3]), (24, 9, blu[3]),
        (25, 9, yel[3]),
        # Lower lens row (y=10): 5px wide curved blue glass sliver
        (17, 10, yel[1]), (18, 10, yel[3]),
        (19, 10, gls[5]), (20, 10, blu[4]), (21, 10, blu[4]), (22, 10, blu[3]), (23, 10, blu[2]),
        (24, 10, yel[2]), (25, 10, yel[0]),
        # Bottom wire rim (y=11)
        (18, 11, yel[0]), (19, 11, yel[3]), (20, 11, yel[4]), (21, 11, yel[3]),
        (22, 11, yel[2]), (23, 11, yel[1]), (24, 11, yel[0]),
    ]
    for x, y, c in right_lens:
        put_px(img, x, y, c)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-fairy-walnut-spectacle-stand"
    img = draw_walnut_spectacle_stand()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()