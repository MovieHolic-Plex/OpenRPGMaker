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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def draw_rope_lashing(px, y_crown):
    straw = RAMPS["straw"]

    # Undulating braided rope over the four round cork cylinders
    for i in range(4):
        x0 = 2 + i * 7
        for dx in (2, 3, 4):
            x = x0 + dx
            px[x, y_crown] = straw[0]
            px[x, y_crown + 1] = straw[5] if (x + y_crown) % 2 == 0 else straw[3]
            px[x, y_crown + 2] = straw[0]
        for dx in (1, 5):
            x = x0 + dx
            px[x, y_crown + 1] = straw[0]
            px[x, y_crown + 2] = straw[4] if dx == 1 else straw[2]
            px[x, y_crown + 3] = straw[0]

    # Outer side wraps cinching left and right ends of the cork raft
    for dy_off in (1, 2, 3):
        px[1, y_crown + dy_off] = straw[0]
        px[30, y_crown + dy_off] = straw[0]

    px[2, y_crown + 1] = straw[0]
    px[2, y_crown + 2] = straw[5]
    px[2, y_crown + 3] = straw[3]
    px[2, y_crown + 4] = straw[0]

    px[29, y_crown + 1] = straw[0]
    px[29, y_crown + 2] = straw[3]
    px[29, y_crown + 3] = straw[1]
    px[29, y_crown + 4] = straw[0]

    # Raised binding knots tucked into the grooves between round cork pieces
    for kx0, kx1 in ((8, 9), (15, 16), (22, 23)):
        px[kx0, y_crown] = straw[0]
        px[kx1, y_crown] = straw[0]
        px[kx0, y_crown + 1] = straw[5]
        px[kx1, y_crown + 1] = straw[3]
        px[kx0, y_crown + 2] = straw[3]
        px[kx1, y_crown + 2] = straw[4]
        px[kx0, y_crown + 3] = straw[0]
        px[kx1, y_crown + 3] = straw[0]
        if y_crown == 17:
            px[kx0, 21] = straw[2]
            px[kx1, 21] = straw[0]


def draw_oil_flask(px, x0, y0, shaded_right=False):
    cedar = RAMPS["cedar"]
    glass = RAMPS["glass"]
    white = RAMPS["white"]
    yellow = RAMPS["yellow"]
    orange = RAMPS["orange"]

    c_top_l = cedar[5] if shaded_right else cedar[6]
    c_top_r = cedar[4] if shaded_right else cedar[5]
    c_mid_l = cedar[3] if shaded_right else cedar[4]
    c_mid_r = cedar[1] if shaded_right else cedar[2]

    # Cork stopper protruding from top of flask (4px wide, cols 2..5)
    for dx, col in ((2, cedar[0]), (3, cedar[1]), (4, cedar[1]), (5, cedar[0])):
        px[x0 + dx, y0 + 0] = col
    for dx, col in ((2, cedar[0]), (3, c_top_l), (4, c_top_r), (5, cedar[0])):
        px[x0 + dx, y0 + 1] = col
    for dx, col in ((2, cedar[0]), (3, c_mid_l), (4, c_mid_r), (5, cedar[0])):
        px[x0 + dx, y0 + 2] = col

    # Flared clear glass lip (6px wide, cols 1..6)
    lip_row = [glass[1], white[6], glass[6], glass[5], glass[3], glass[0]]
    for i, col in enumerate(lip_row):
        px[x0 + 1 + i, y0 + 3] = col

    # Pinched clear glass neck (4px wide, cols 2..5)
    neck_row = [glass[0], glass[6], glass[3], glass[0]]
    for i, col in enumerate(neck_row):
        px[x0 + 2 + i, y0 + 4] = col

    # Sloping clear glass shoulder above oil level (6px wide, cols 1..6)
    shoulder_row = [glass[0], white[6], glass[6], glass[4], glass[2], glass[0]]
    for i, col in enumerate(shoulder_row):
        px[x0 + 1 + i, y0 + 5] = col

    # 3/4 top-down golden oil meniscus & plump glass flask body (8px wide, cols 0..7)
    if not shaded_right:
        belly_rows = [
            [glass[0], glass[6], yellow[5], yellow[5], yellow[4], yellow[4], yellow[2], glass[0]],
            [glass[0], white[6], yellow[5], yellow[4], yellow[4], yellow[3], orange[3], glass[0]],
            [glass[0], glass[6], yellow[4], yellow[4], yellow[3], orange[3], orange[2], glass[0]],
            [glass[0], glass[5], yellow[4], yellow[3], orange[3], orange[2], yellow[1], glass[0]],
            [glass[0], glass[4], yellow[3], orange[3], orange[2], yellow[4], glass[2], glass[0]],
        ]
    else:
        belly_rows = [
            [glass[0], glass[6], yellow[5], yellow[4], yellow[4], yellow[3], yellow[2], glass[0]],
            [glass[0], white[6], yellow[5], yellow[4], yellow[3], orange[3], orange[2], glass[0]],
            [glass[0], glass[6], yellow[4], yellow[3], yellow[3], orange[3], yellow[1], glass[0]],
            [glass[0], glass[5], yellow[3], yellow[3], orange[3], orange[2], yellow[1], glass[0]],
            [glass[0], glass[4], yellow[3], orange[3], yellow[2], yellow[4], glass[1], glass[0]],
        ]

    for r_idx, row in enumerate(belly_rows):
        for dx, col in enumerate(row):
            px[x0 + dx, y0 + 6 + r_idx] = col

    # Thick curved glass base (6px wide -> 4px bottom outline)
    base_row = [glass[0], glass[5], yellow[2], yellow[3], glass[4], glass[0]]
    for i, col in enumerate(base_row):
        px[x0 + 1 + i, y0 + 11] = col

    for dx in (2, 3, 4, 5):
        px[x0 + dx, y0 + 12] = glass[0]


def make_seed_oil_flask_raft():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    ink = RAMPS["ink"]
    cha = RAMPS["cha"]
    straw = RAMPS["straw"]

    # 1. Ground contact shadow following the scalloped bottoms of the 4 cork cylinders
    for x in (3, 7, 8, 9, 10, 14, 15, 16, 17, 21, 22, 23, 24, 28):
        px[x, 28] = ink[0]
    for x in range(3, 29):
        px[x, 29] = ink[1] if x in (3, 8, 9, 15, 16, 22, 23, 28) else ink[0]
    for x in (4, 5, 6, 11, 12, 13, 18, 19, 20, 25, 26, 27):
        px[x, 30] = ink[1]

    # 2. Raft of four round cylindrical cork pieces running front-to-back in 3/4 view
    for i in range(4):
        x0 = 2 + i * 7
        hi = 1 if i == 3 else 0

        # Scalloped rounded back ends of the cork cylinders (y = 10..11)
        for dx in (2, 3, 4):
            px[x0 + dx, 10] = cha[0]
        px[x0 + 1, 11] = cha[0]
        px[x0 + 2, 11] = cha[6 - hi]
        px[x0 + 3, 11] = cha[5 - hi]
        px[x0 + 4, 11] = cha[4 - hi]
        px[x0 + 5, 11] = cha[0]

        # Receding cylindrical cork top surfaces (y = 12..20)
        for y in range(12, 21):
            px[x0 + 0, y] = cha[0]
            px[x0 + 1, y] = cha[5 - hi]
            ridge = cha[7] if (i < 2 and 14 <= y <= 17) else cha[6 - hi]
            px[x0 + 2, y] = ridge
            px[x0 + 3, y] = cha[5 - hi]
            px[x0 + 4, y] = cha[4 - hi]
            px[x0 + 5, y] = cha[3 - hi]
            px[x0 + 6, y] = cha[0] if i == 3 else cha[1]

        # Porous cork flecks on cylinder barrels
        if i % 2 == 0:
            px[x0 + 3, 16] = cha[3]
            px[x0 + 2, 20] = cha[4]
        else:
            px[x0 + 4, 15] = cha[2]
            px[x0 + 4, 20] = cha[2]

        # Crease behind the circular front cut-face (y = 21)
        px[x0 + 0, 21] = cha[0]
        px[x0 + 1, 21] = cha[1]
        px[x0 + 2, 21] = cha[2]
        px[x0 + 3, 21] = cha[2]
        px[x0 + 4, 21] = cha[1]
        px[x0 + 5, 21] = cha[1]
        px[x0 + 6, 21] = cha[0]

        # Round 7x7 circular front cross-section of each cork piece (y = 22..28)
        front_rows = [
            [cha[0], cha[1], cha[7 - hi], cha[6 - hi], cha[5 - hi], cha[1], cha[0]],
            [cha[0], cha[7 - hi], cha[6 - hi], cha[5 - hi], cha[4 - hi], cha[3 - hi], cha[0]],
            [cha[0], cha[6 - hi], cha[5 - hi], cha[5 - hi], cha[4 - hi], cha[2], cha[0]],
            [cha[0], cha[5 - hi], cha[4 - hi], cha[4 - hi], cha[3 - hi], cha[2], cha[0]],
            [cha[0], cha[4 - hi], cha[4 - hi], cha[3 - hi], cha[2], cha[1], cha[0]],
        ]
        for dy, row in enumerate(front_rows):
            for dx, col in enumerate(row):
                px[x0 + dx, 22 + dy] = col

        px[x0 + 1, 27] = cha[0]
        px[x0 + 2, 27] = cha[3 - hi]
        px[x0 + 3, 27] = cha[2]
        px[x0 + 4, 27] = cha[1]
        px[x0 + 5, 27] = cha[0]

        for dx in (2, 3, 4):
            px[x0 + dx, 28] = cha[0]

        # Organic cork end-grain pores on each circular face
        pores = [
            ((4, 23, cha[3]), (2, 25, cha[3])),
            ((2, 24, cha[3]), (4, 25, cha[2])),
            ((3, 23, cha[3]), (2, 26, cha[2])),
            ((2, 24, cha[2]), (3, 25, cha[2])),
        ][i]
        for pdx, py, pcol in pores:
            px[x0 + pdx, py] = pcol

    # 3. Back and front braided rope lashings tying the round cork pieces together
    draw_rope_lashing(px, 12)
    draw_rope_lashing(px, 17)

    # 4. Subtle contact shadows where the three upright flasks rest on the cork raft
    for x in range(13, 19):
        px[x, 14] = straw[0] if px[x, 14] in straw else cha[1]
    for x in range(4, 10):
        px[x, 16] = cha[1]
    for x in range(22, 28):
        px[x, 16] = cha[1]

    # 5. Three upright small glass flasks of golden oil with cork stoppers
    draw_oil_flask(px, 12, 1, shaded_right=False)
    draw_oil_flask(px, 3, 3, shaded_right=False)
    draw_oil_flask(px, 21, 3, shaded_right=True)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = make_seed_oil_flask_raft()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-seed-oil-flask-raft.png"))


if __name__ == "__main__":
    main()