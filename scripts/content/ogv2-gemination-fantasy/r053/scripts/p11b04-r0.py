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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def stamp_grid(img, ox, oy, rows, token_map):
    for dy, row in enumerate(rows):
        for dx, tok in enumerate(row):
            if tok != ".":
                x, y = ox + dx, oy + dy
                if 0 <= x < img.width and 0 <= y < img.height:
                    img.putpixel((x, y), token_map[tok])


def draw_poppy_seed_bundle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    M = RAMPS["midori"]
    S = RAMPS["straw"]
    W = RAMPS["wood"]
    A = RAMPS["asphalt"]

    tokens = {
        "m0": M[0], "m1": M[1], "m2": M[2], "m3": M[3],
        "m4": M[4], "m5": M[5], "m6": M[6], "m7": M[7],
        "s0": S[0], "s1": S[1], "s2": S[2], "s3": S[3], "s4": S[4], "s5": S[5],
        "w0": W[0], "w1": W[1], "w2": W[2], "w3": W[3],
        "w4": W[4], "w5": W[5], "w6": W[6],
        "a0": A[0], "a1": A[1], "a2": A[2],
    }

    # 8x9 hero center poppy pod: 3/4 flat top crown disc, pinched neck, round ribbed grey-green capsule
    pod_center_8x9 = [
        [".",  "m0", "m1", "m1", "m1", "m1", "m0", "."],
        ["m0", "m7", "m6", "m2", "m1", "m6", "m5", "m0"],
        ["m0", "m6", "m7", "m6", "m6", "m5", "m3", "m0"],
        [".",  "m0", "m2", "m2", "m1", "m1", "m0", "."],
        ["m0", "m5", "m7", "m6", "m5", "m3", "m2", "m0"],
        ["m0", "m5", "m6", "m4", "m5", "m3", "m1", "m0"],
        ["m0", "m3", "m5", "m3", "m4", "m2", "m1", "m0"],
        [".",  "m0", "m3", "m2", "m2", "m1", "m0", "."],
        [".",  ".",  "s0", "s5", "s3", "s0", ".",  "."],
    ]

    # 7x9 left-side poppy pod (lit strongly from top-left)
    pod_left_7x9 = [
        [".",  "m0", "m1", "m1", "m1", "m0", "."],
        ["m0", "m7", "m6", "m1", "m6", "m5", "m0"],
        ["m0", "m6", "m7", "m6", "m5", "m3", "m0"],
        [".",  "m0", "m2", "m2", "m1", "m0", "."],
        ["m0", "m5", "m7", "m5", "m4", "m2", "m0"],
        ["m0", "m5", "m6", "m4", "m3", "m1", "m0"],
        ["m0", "m3", "m4", "m3", "m2", "m1", "m0"],
        [".",  "m0", "m3", "m2", "m1", "m0", "."],
        [".",  ".",  "s0", "s5", "s0", ".",  "."],
    ]

    # 7x9 right-side poppy pod (shaded slightly deeper on right side)
    pod_right_7x9 = [
        [".",  "m0", "m1", "m1", "m1", "m0", "."],
        ["m0", "m6", "m7", "m1", "m6", "m4", "m0"],
        ["m0", "m5", "m6", "m6", "m4", "m2", "m0"],
        [".",  "m0", "m2", "m1", "m1", "m0", "."],
        ["m0", "m5", "m6", "m5", "m3", "m1", "m0"],
        ["m0", "m4", "m6", "m4", "m2", "m1", "m0"],
        ["m0", "m3", "m4", "m3", "m2", "m1", "m0"],
        [".",  "m0", "m2", "m2", "m1", "m0", "."],
        [".",  ".",  "s0", "s4", "s0", ".",  "."],
    ]

    # 1. Soft opaque ground contact shadow under the splayed freestanding base (y=27..30)
    draw.rectangle([9, 27, 22, 27], fill=A[2])
    draw.rectangle([7, 28, 24, 28], fill=A[2])
    draw.rectangle([9, 28, 22, 28], fill=A[1])
    draw.rectangle([11, 28, 20, 28], fill=A[0])

    # 2. Long dry straw stems for back/outer pods (y=10..19)
    # Center stem descending straight from top-center pod (x=14..17)
    img.putpixel((14, 10), S[0])
    img.putpixel((15, 10), S[3])
    img.putpixel((16, 10), S[1])
    img.putpixel((17, 10), S[0])
    for y in range(11, 19):
        img.putpixel((14, y), S[0])
        img.putpixel((15, y), S[5])
        img.putpixel((16, y), S[3])
        img.putpixel((17, y), S[0])

    # Outer-left stem curving smoothly down from upper-left pod (2,3) into sheaf waist
    back_left_stem = {
        12: [(4, "s0"), (5, "s5"), (6, "s2"), (7, "s0")],
        13: [(4, "s0"), (5, "s5"), (6, "s2"), (7, "s0")],
        14: [(5, "s0"), (6, "s5"), (7, "s2")],
        15: [(5, "s0"), (6, "s5"), (7, "s2")],
        16: [(6, "s0"), (7, "s5"), (8, "s2"), (9, "s0")],
        17: [(7, "s0"), (8, "s4"), (9, "s2")],
        18: [(8, "s0"), (9, "s4"), (10, "s2")],
    }
    for y, segs in back_left_stem.items():
        for x, tok in segs:
            img.putpixel((x, y), tokens[tok])

    # Outer-right stem curving smoothly down from upper-right pod (23,4) into sheaf waist
    back_right_stem = {
        13: [(24, "s0"), (25, "s4"), (26, "s2"), (27, "s0")],
        14: [(24, "s0"), (25, "s4"), (26, "s0")],
        15: [(24, "s0"), (25, "s4"), (26, "s0")],
        16: [(23, "s0"), (24, "s4"), (25, "s0")],
        17: [(22, "s3"), (23, "s2"), (24, "s0")],
        18: [(21, "s3"), (22, "s2"), (23, "s0")],
    }
    for y, segs in back_right_stem.items():
        for x, tok in segs:
            img.putpixel((x, y), tokens[tok])

    # 3. Stamp the 3 upper/back poppy seed pods
    stamp_grid(img, 12, 1, pod_center_8x9, tokens)
    stamp_grid(img, 2, 3, pod_left_7x9, tokens)
    stamp_grid(img, 23, 4, pod_right_7x9, tokens)

    # 4. Foreground stems descending from front-left and front-right pods
    front_stems = {
        17: [(9, "s0"), (10, "s5"), (11, "s3"), (12, "s0")],
        18: [
            (10, "s0"), (11, "s5"), (12, "s3"), (13, "s0"),
            (19, "s0"), (20, "s4"), (21, "s2"), (22, "s0"),
        ],
    }
    for y, segs in front_stems.items():
        for x, tok in segs:
            img.putpixel((x, y), tokens[tok])

    # 5. Stamp the 2 staggered foreground poppy seed pods
    stamp_grid(img, 7, 8, pod_left_7x9, tokens)
    stamp_grid(img, 18, 9, pod_right_7x9, tokens)

    # 6. Gathered neck, curved 3/4 brown twine binding with knot/tail, splayed freestanding base & shadow (y=19..30)
    # Columns x=7..24 (width 18)
    lower_sheaf_rows = [
        # y=19: 5 stems converge tightly into sheaf neck
        [".",  ".",  "s0", "s4", "s1", "s5", "s3", "s1", "s5", "s3", "s1", "s1", "s4", "s2", "s2", "s0", ".",  "."],
        # y=20: cinched stem bundle right above twine
        [".",  ".",  ".",  "s0", "s4", "s1", "s5", "s3", "s5", "s3", "s1", "s4", "s2", "s1", "s0", ".",  ".",  "."],
        # y=21: 3/4 elliptical top edge of brown twine binding
        [".",  ".",  ".",  ".",  "w0", "w6", "w0", "w0", "w0", "w0", "w0", "w0", "w3", "w0", ".",  ".",  ".",  "."],
        # y=22: upper twine wrap coil
        [".",  ".",  ".",  ".",  "w0", "w5", "w6", "w5", "w6", "w5", "w4", "w3", "w2", "w0", "w0", ".",  ".",  "."],
        # y=23: twine groove, front-right knot & protruding twine tail
        [".",  ".",  ".",  ".",  "w0", "w3", "w4", "w3", "w2", "w6", "w5", "w2", "w1", "w0", "w4", "w0", ".",  "."],
        # y=24: dipped 3/4 lower twine coil + splayed straw emerging at outer edges
        [".",  ".",  ".",  "s0", "s3", "w0", "w5", "w5", "w4", "w2", "w5", "w3", "w0", "s2", "w0", ".",  ".",  "."],
        # y=25: lower rim outline of twine & knot tail + upper splayed straw stalks
        [".",  ".",  "s0", "s4", "s1", "s3", "w0", "w0", "w0", "s1", "w0", "w0", "s2", "s1", "s2", "s0", ".",  "."],
        # y=26: splayed dry straw stalks fanning outward into freestanding cone
        [".",  ".",  "s0", "s5", "s1", "s5", "s1", "s4", "s3", "s1", "s4", "s1", "s3", "s1", "s2", "s0", ".",  "."],
        # y=27: wider splayed stalks with distinct dark grooves
        [".",  "s0", "s5", "s1", "s5", "s4", "s1", "s5", "s3", "s1", "s4", "s3", "s1", "s3", "s1", "s2", "s0", "."],
        # y=28: outer cut stem tips rest at y=28; front 4 stem legs reach y=28..29
        ["a2", "s0", "s0", "s0", "s5", "s4", "s0", "s5", "s3", "s0", "s4", "s3", "s0", "s3", "s2", "s0", "s0", "a2"],
        # y=29: front cut stem tips & deep contact shadow notches
        [".",  "a2", "a1", "a0", "s0", "s0", "a0", "s0", "s0", "a0", "s0", "s0", "a0", "s0", "s0", "a1", "a2", "."],
        # y=30: soft outer contact shadow rim on ground
        [".",  ".",  ".",  "a2", "a2", "a1", "a1", "a1", "a1", "a1", "a1", "a1", "a1", "a2", "a2", ".",  ".",  "."],
    ]
    stamp_grid(img, 7, 19, lower_sheaf_rows, tokens)

    return img


def verify_sprite(img, expected_size):
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_poppy_seed_bundle()
    verify_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-garden-pumpkin-seed-head.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()