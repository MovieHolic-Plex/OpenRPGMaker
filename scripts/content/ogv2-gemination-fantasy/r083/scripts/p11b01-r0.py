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


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def draw_willow_boat_linen_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pix = img.load()

    cedar = [hex_to_rgb(c) for c in PALETTE["cedar"]]
    white = [hex_to_rgb(c) for c in PALETTE["white"]]
    blue = [hex_to_rgb(c) for c in PALETTE["blue"]]
    asphalt = [hex_to_rgb(c) for c in PALETTE["asphalt"]]

    def put(x, y, rgb):
        if 0 <= x < 32 and 0 <= y < 32:
            pix[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def hspan(x0, x1, y, rgb):
        for x in range(x0, x1 + 1):
            put(x, y, rgb)

    # 1. Soft opaque contact shadow under the flat wicker foot
    put(6, 26, asphalt[1])
    put(25, 26, asphalt[0])
    put(26, 26, asphalt[1])

    put(6, 27, asphalt[1])
    put(7, 27, asphalt[0])
    hspan(24, 25, 27, asphalt[0])
    put(26, 27, asphalt[1])

    put(7, 28, asphalt[1])
    put(8, 28, asphalt[0])
    hspan(23, 24, 28, asphalt[0])
    put(25, 28, asphalt[1])

    hspan(9, 10, 29, asphalt[1])
    hspan(11, 21, 29, asphalt[0])
    hspan(22, 23, 29, asphalt[1])

    # 2. Back rim and dark basket interior cavity on left and right of towel stack
    hspan(5, 7, 9, cedar[0])
    put(5, 10, cedar[4])
    put(6, 10, cedar[3])
    put(7, 10, cedar[3])
    put(6, 11, cedar[1])
    put(7, 11, cedar[1])
    put(7, 12, cedar[0])

    hspan(24, 26, 9, cedar[0])
    put(24, 10, cedar[2])
    put(25, 10, cedar[2])
    put(26, 10, cedar[3])
    put(24, 11, cedar[0])
    put(25, 11, cedar[1])
    put(24, 12, cedar[0])

    # 3. Neat horizontal stack of folded white and blue linen towels (x = 8..23, y = 5..15)
    # Top towel: crisp folded white linen towel with 3/4 top plane & woven blue stripes
    hspan(10, 21, 5, white[0])

    put(9, 6, white[0])
    hspan(10, 16, 6, white[6])
    hspan(17, 21, 6, white[5])
    put(11, 6, blue[5])
    put(20, 6, blue[4])
    put(22, 6, white[0])

    put(8, 7, white[0])
    hspan(9, 15, 7, white[6])
    hspan(16, 20, 7, white[5])
    hspan(21, 22, 7, white[4])
    put(11, 7, blue[5])
    put(20, 7, blue[4])
    put(23, 7, white[0])

    put(8, 8, white[0])
    hspan(9, 14, 8, white[6])
    hspan(15, 19, 8, white[5])
    hspan(20, 22, 8, white[4])
    put(11, 8, blue[5])
    put(20, 8, blue[4])
    put(23, 8, white[0])

    # Front folded edge of top white towel (y = 9..10)
    put(8, 9, white[0])
    hspan(9, 13, 9, white[5])
    hspan(14, 18, 9, white[4])
    hspan(19, 22, 9, white[3])
    put(11, 9, blue[4])
    put(20, 9, blue[3])
    put(23, 9, white[0])

    put(8, 10, white[0])
    put(9, 10, white[4])
    put(10, 10, white[3])
    hspan(12, 17, 10, white[2])
    hspan(18, 22, 10, white[1])
    put(11, 10, blue[3])
    put(20, 10, blue[2])
    put(23, 10, white[0])

    # Middle towel: folded blue linen towel with left U-fold loop & horizontal fold crease (y = 11..13)
    put(8, 11, blue[0])
    hspan(9, 12, 11, blue[5])
    hspan(13, 18, 11, blue[4])
    hspan(19, 22, 11, blue[3])
    put(23, 11, blue[0])

    put(8, 12, blue[0])
    put(9, 12, blue[5])
    put(10, 12, blue[4])
    hspan(11, 17, 12, blue[2])
    hspan(18, 22, 12, blue[1])
    put(23, 12, blue[0])

    put(8, 13, blue[0])
    hspan(9, 13, 13, blue[4])
    hspan(14, 18, 13, blue[3])
    hspan(19, 22, 13, blue[2])
    put(23, 13, blue[0])

    # Bottom towel: folded white linen towel tucked behind curved front rim (y = 14..15)
    hspan(9, 14, 14, white[5])
    hspan(15, 18, 14, white[4])
    hspan(19, 22, 14, white[3])
    put(11, 14, blue[4])
    put(20, 14, blue[3])

    hspan(10, 14, 15, white[4])
    hspan(15, 18, 15, white[3])
    hspan(19, 21, 15, white[2])
    put(11, 15, blue[3])
    put(20, 15, blue[2])

    # 4. Boat-shaped willow basket: inward-curling pointed prows (y = 3..9)
    for side in (0, 1):
        def sx(dx):
            return dx if side == 0 else 31 - dx

        is_left = side == 0
        for dx in (3, 4, 5):
            put(sx(dx), 3, cedar[0])

        put(sx(2), 4, cedar[0])
        put(sx(3), 4, cedar[6] if is_left else cedar[3])
        put(sx(4), 4, cedar[6] if is_left else cedar[4])
        put(sx(5), 4, cedar[5] if is_left else cedar[4])
        put(sx(6), 4, cedar[0])

        put(sx(1), 5, cedar[0])
        put(sx(2), 5, cedar[6] if is_left else cedar[2])
        put(sx(3), 5, cedar[5] if is_left else cedar[3])
        put(sx(4), 5, cedar[0])
        put(sx(5), 5, cedar[5] if is_left else cedar[3])
        put(sx(6), 5, cedar[4] if is_left else cedar[4])
        put(sx(7), 5, cedar[0])

        put(sx(1), 6, cedar[0])
        put(sx(2), 6, cedar[6] if is_left else cedar[2])
        put(sx(3), 6, cedar[4] if is_left else cedar[3])
        put(sx(4), 6, cedar[0])
        put(sx(5), 6, cedar[0])
        put(sx(6), 6, cedar[4] if is_left else cedar[3])
        put(sx(7), 6, cedar[0])

        put(sx(1), 7, cedar[0])
        put(sx(2), 7, cedar[6] if is_left else cedar[2])
        put(sx(3), 7, cedar[5] if is_left else cedar[3])
        put(sx(4), 7, cedar[0])
        put(sx(6), 7, cedar[0])

        put(sx(1), 8, cedar[0])
        put(sx(2), 8, cedar[6] if is_left else cedar[2])
        put(sx(3), 8, cedar[5] if is_left else cedar[3])
        put(sx(4), 8, cedar[0])

        put(sx(1), 9, cedar[0])
        put(sx(2), 9, cedar[6] if is_left else cedar[2])
        put(sx(3), 9, cedar[5] if is_left else cedar[3])
        put(sx(4), 9, cedar[4] if is_left else cedar[4])

    # 5. Curved braided near rim and woven willow boat hull (x = 2..29)
    # Per-column geometry from symmetric dx = min(x, 31 - x)
    rim_top_by_dx = {
        3: 10,
        4: 11,
        5: 12,
        6: 13,
        7: 14,
        8: 15,
        9: 15,
        10: 16,
        11: 16,
        12: 16,
        13: 17,
        14: 17,
        15: 17,
    }
    hull_out_by_dx = {
        2: (10, 13),
        3: (14, 16),
        4: (17, 18),
        5: (19, 20),
        6: (21, 21),
        7: (22, 22),
        8: (23, 23),
        9: (24, 24),
        10: (24, 24),
        11: (25, 25),
        12: (25, 25),
        13: (25, 25),
        14: (25, 25),
        15: (25, 25),
    }

    for x in range(2, 30):
        dx = min(x, 31 - x)
        out_y0, out_y1 = hull_out_by_dx[dx]

        if dx == 2:
            for y in range(out_y0, out_y1 + 1):
                put(x, y, cedar[0])
            continue

        rtop = rim_top_by_dx[dx]

        # Inner outline of near rim (for dx >= 4)
        if dx >= 4:
            put(x, rtop - 1, cedar[0])

        # Braided willow rim (1px at prow tip dx==3, 2px rope braid for dx>=4)
        if x <= 12:
            b_hi, b_lo = (6, 5) if (x % 2 == 0) else (5, 4)
        elif x <= 19:
            b_hi, b_lo = (5, 4) if (x % 2 == 0) else (4, 3)
        else:
            b_hi, b_lo = (4, 2) if (x % 2 == 0) else (3, 1)

        put(x, rtop, cedar[b_hi])
        hull_start = rtop + 1
        if dx >= 4:
            put(x, rtop + 1, cedar[b_lo])
            hull_start = rtop + 2

        # Woven willow hull courses curving parallel to gunwale
        for y in range(hull_start, out_y0):
            course = y - rtop
            if x <= 9:
                base = 4
            elif x <= 14:
                base = 4
            elif x <= 18:
                base = 3
            elif x <= 23:
                base = 2
            else:
                base = 1

            if course == 2 and dx >= 4:
                # Subtle shadow groove directly beneath rolled gunwale braid
                shade = max(1, base - 1)
            else:
                phase = (x + (course % 2) * 2) % 4
                if phase == 1:
                    shade = min(6, base + 1)
                    if 4 <= x <= 10 and course in (3, 4):
                        shade = 6
                elif phase == 3:
                    shade = max(1, base - 1)
                else:
                    shade = base

                # Lower hull belly curves into shadow toward the foot
                if y == out_y0 - 1 and dx >= 7:
                    shade = max(1, shade - 1)

            put(x, y, cedar[shade])

        # Outer hull outline
        for y in range(out_y0, out_y1 + 1):
            put(x, y, cedar[0])

    # 6. Flat braided wicker foot resting on the ground (x = 7..24, y = 24..28)
    put(8, 24, cedar[0])
    put(23, 24, cedar[0])

    put(7, 25, cedar[0])
    put(8, 25, cedar[5])
    put(9, 25, cedar[4])
    put(10, 25, cedar[4])
    hspan(11, 14, 25, cedar[1])
    hspan(15, 20, 25, cedar[0])
    put(21, 25, cedar[2])
    put(22, 25, cedar[2])
    put(23, 25, cedar[1])
    put(24, 25, cedar[0])

    put(7, 26, cedar[0])
    for x in range(8, 24):
        if x <= 12:
            s = 5 if (x % 2 == 0) else 4
        elif x <= 18:
            s = 4 if (x % 2 == 0) else 3
        else:
            s = 2 if (x % 2 == 0) else 1
        put(x, 26, cedar[s])
    put(24, 26, cedar[0])

    put(8, 27, cedar[0])
    for x in range(9, 23):
        if x <= 13:
            s = 4 if (x % 2 == 1) else 3
        elif x <= 18:
            s = 3 if (x % 2 == 1) else 2
        else:
            s = 1
        put(x, 27, cedar[s])
    put(23, 27, cedar[0])

    hspan(9, 22, 28, cedar[0])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-willow-boat-linen-hamper"
    img = draw_willow_boat_linen_hamper()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()