import os
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_seam_ripper():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cu = PAL["orange"]
    st = PAL["steel"]
    rd = PAL["red"]
    sh = PAL["asphalt"]

    # Ground contact shadow beneath the diagonally lying tool (opaque dark ramp pixels)
    shadow_spans = [
        (2, 8, 15, sh[1]),
        (3, 7, 15, sh[0]),
        (8, 10, 14, sh[0]),
        (10, 12, 13, sh[0]),
        (12, 16, 12, sh[0]),
        (16, 19, 11, sh[1]),
        (19, 20, 12, sh[1]),
        (21, 23, 13, sh[1]),
        (24, 28, 13, sh[1]),
        (25, 27, 13, sh[0]),
    ]
    for x0, x1, y, col in shadow_spans:
        hspan(img, x0, x1, y, col)

    # Bulbous turned copper grip (x=1..13), rising diagonally from bottom-left toward center
    # Columns specify (y_top, [interior shades top-to-bottom], y_bot) with cu[0] outline caps
    handle_cols = {
        1: (9, [cu[3], cu[1]], 12),
        2: (7, [cu[4], cu[5], cu[3], cu[2], cu[1]], 13),
        3: (6, [cu[4], cu[5], cu[4], cu[3], cu[2], cu[1], cu[1]], 14),
        4: (5, [cu[4], cu[5], cu[5], cu[4], cu[3], cu[2], cu[2], cu[1]], 14),
        5: (5, [cu[4], cu[5], cu[5], cu[4], cu[3], cu[2], cu[2], cu[1]], 14),
        6: (5, [cu[3], cu[4], cu[4], cu[3], cu[2], cu[2], cu[1], cu[1]], 14),  # turned grip groove
        7: (5, [cu[4], cu[5], cu[4], cu[3], cu[3], cu[2], cu[1], cu[1]], 14),
        8: (5, [cu[4], cu[5], cu[4], cu[3], cu[2], cu[2], cu[1]], 13),
        9: (6, [cu[4], cu[5], cu[3], cu[2], cu[2], cu[1]], 13),
        10: (6, [cu[4], cu[5], cu[3], cu[2], cu[1]], 12),
        11: (6, [cu[3], cu[4], cu[3], cu[2], cu[1]], 12),  # neck pinch
        12: (6, [cu[4], cu[5], cu[3], cu[1]], 11),
        13: (5, [cu[4], cu[5], cu[4], cu[3], cu[1]], 11),  # flared collar shoulder
    }
    for x, (yt, body, yb) in handle_cols.items():
        put(img, x, yt, cu[0])
        for idx, c in enumerate(body):
            put(img, x, yt + 1 + idx, c)
        put(img, x, yb, cu[0])

    # Left rounded pommel outline cap
    for y in range(9, 13):
        put(img, 1, y, cu[0])
    put(img, 2, 9, cu[5])
    put(img, 2, 10, cu[3])

    # Curved 3/4 steel ferrule / bolster collar (x=14..16)
    ferrule_cols = {
        14: (5, [st[5], st[6], st[4], st[3], st[1]], 11),
        15: (5, [st[6], st[5], st[4], st[2], st[1]], 11),
        16: (6, [st[5], st[3], st[1]], 10),
    }
    for x, (yt, body, yb) in ferrule_cols.items():
        put(img, x, yt, st[0])
        for idx, c in enumerate(body):
            put(img, x, yt + 1 + idx, c)
        put(img, x, yb, st[0])

    # Steel shank widening into the sharpened inner crescent of the U-fork (x=17..20)
    shank_cols = {
        17: (6, [st[6], st[4], st[2]], 10),
        18: (5, [st[6], st[5], st[3], st[1]], 10),
        19: (4, [st[6], st[5], st[4], st[4], st[3], st[1]], 11),
        20: (3, [st[6], st[5], st[6], st[6], st[6], st[4], st[2]], 11),
    }
    for x, (yt, body, yb) in shank_cols.items():
        put(img, x, yt, st[0])
        for idx, c in enumerate(body):
            put(img, x, yt + 1 + idx, c)
        put(img, x, yb, st[0])

    # Fork split at x=21 (crotch outline between upper and lower tines)
    put(img, 21, 2, st[0])
    put(img, 21, 3, st[6])
    put(img, 21, 4, st[4])
    put(img, 21, 5, st[6])
    put(img, 21, 6, st[0])
    put(img, 21, 7, st[0])
    put(img, 21, 8, st[0])
    put(img, 21, 9, st[6])
    put(img, 21, 10, st[4])
    put(img, 21, 11, st[2])
    put(img, 21, 12, st[0])

    # Upper long razor-sharp steel point sweeping up-right (x=22..30)
    upper_tine = {
        22: (2, [st[6], st[4]], 5),
        23: (1, [st[6], st[4], st[2]], 5),
        24: (1, [st[6], st[4]], 4),
        25: (1, [st[6], st[4]], 4),
        26: (1, [st[6], st[3]], 4),
        27: (0, [st[6], st[4]], 3),
        28: (0, [st[6], st[3]], 3),
        29: (0, [st[6]], 2),
    }
    for x, (yt, body, yb) in upper_tine.items():
        put(img, x, yt, st[0])
        for idx, c in enumerate(body):
            put(img, x, yt + 1 + idx, c)
        put(img, x, yb, st[0])
    put(img, 30, 1, st[0])

    # Lower shorter steel prong leading into the safety ball (x=22..23)
    for x in (22, 23):
        put(img, x, 9, st[0])
        put(img, x, 10, st[6])
        put(img, x, 11, st[3])
        put(img, x, 12, st[0])

    # 3D glossy red ball capping the shorter lower point (x=24..28, y=8..12)
    hspan(img, 25, 27, 8, rd[0])
    put(img, 24, 9, rd[0])
    put(img, 25, 9, rd[5])
    put(img, 26, 9, rd[4])
    put(img, 27, 9, rd[3])
    put(img, 28, 9, rd[0])

    put(img, 24, 10, rd[2])
    put(img, 25, 10, rd[4])
    put(img, 26, 10, rd[3])
    put(img, 27, 10, rd[2])
    put(img, 28, 10, rd[0])

    put(img, 24, 11, rd[0])
    put(img, 25, 11, rd[3])
    put(img, 26, 11, rd[2])
    put(img, 27, 11, rd[1])
    put(img, 28, 11, rd[0])
    hspan(img, 25, 27, 12, rd[0])

    return img


def draw_standing_rose(img, ox, oy, cu, hole_col):
    # Short cylindrical pipe neck + flanged base resting on the ground
    hspan(img, ox + 3, ox + 7, oy + 13, cu[0])
    neck_rows = [
        # Conical funnel underside tapering down from overhanging disk
        (oy + 7, ox + 1, [cu[0], cu[4], cu[3], cu[3], cu[2], cu[2], cu[1], cu[1], cu[0]]),
        (oy + 8, ox + 2, [cu[0], cu[4], cu[3], cu[2], cu[2], cu[1], cu[0]]),
        # Pipe collar ring & short cylindrical pipe neck
        (oy + 9, ox + 3, [cu[0], cu[3], cu[2], cu[1], cu[0]]),
        (oy + 10, ox + 3, [cu[0], cu[5], cu[3], cu[1], cu[0]]),
        (oy + 11, ox + 3, [cu[0], cu[4], cu[3], cu[1], cu[0]]),
        # Flanged pipe socket lip at base
        (oy + 12, ox + 2, [cu[0], cu[4], cu[3], cu[2], cu[1], cu[0]]),
    ]
    for y, x_start, pixels in neck_rows:
        for i, c in enumerate(pixels):
            put(img, x_start + i, y, c)

    # Broad circular 3/4 top perforated disk (13px wide x 7px tall) with rolled metallic bezel
    hspan(img, ox + 3, ox + 9, oy + 0, cu[0])

    top_rim = [cu[0], cu[0], cu[5], cu[5], cu[5], cu[4], cu[4], cu[3], cu[0], cu[0]]
    for i, c in enumerate(top_rim):
        put(img, ox + 1 + i, oy + 1, c)

    # Row oy+2: 4 orthogonal perforation holes separated by gleaming copper
    row2 = [cu[0], cu[5], cu[4], hole_col, cu[5], hole_col, cu[4], hole_col, cu[3], hole_col, cu[3], cu[2], cu[0]]
    for i, c in enumerate(row2):
        put(img, ox + i, oy + 2, c)

    # Row oy+3: solid metallic copper bar with diagonal top-left specular sheen
    row3 = [cu[0], cu[5], cu[5], cu[4], cu[4], cu[4], cu[3], cu[3], cu[3], cu[2], cu[2], cu[2], cu[0]]
    for i, c in enumerate(row3):
        put(img, ox + i, oy + 3, c)

    # Row oy+4: 4 orthogonal perforation holes aligned cleanly in a grid
    row4 = [cu[0], cu[4], cu[4], hole_col, cu[4], hole_col, cu[3], hole_col, cu[3], hole_col, cu[2], cu[1], cu[0]]
    for i, c in enumerate(row4):
        put(img, ox + i, oy + 4, c)

    # Row oy+5: bright overhanging rolled metal flange bezel
    bot_rim = [cu[0], cu[0], cu[4], cu[5], cu[5], cu[4], cu[3], cu[2], cu[1], cu[0], cu[0]]
    for i, c in enumerate(bot_rim):
        put(img, ox + 1 + i, oy + 5, c)

    # Row oy+6: dark overhang crimp edge separating disk from conical funnel below
    hspan(img, ox + 3, ox + 9, oy + 6, cu[0])


def draw_copper_watering_roses():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cu = PAL["orange"]
    hole = PAL["ink"][0]
    sh = PAL["asphalt"]

    # Ground contact shadow under the small pile of three roses
    hspan(img, 2, 9, 14, sh[1])
    hspan(img, 3, 8, 14, sh[0])
    hspan(img, 20, 28, 14, sh[1])
    hspan(img, 21, 27, 14, sh[0])
    hspan(img, 9, 21, 15, sh[1])
    hspan(img, 11, 19, 15, sh[0])

    # Two overlapping roses behind, resting upright on their short pipe necks
    draw_standing_rose(img, 1, 0, cu, hole)
    draw_standing_rose(img, 18, 1, cu, hole)

    # Front-center rose tipped forward: hollow short pipe neck at top-back (x=13..17, y=1..3)
    hspan(img, 14, 16, 1, cu[0])
    for i, c in enumerate([cu[0], cu[5], hole, cu[3], cu[0]]):
        put(img, 13 + i, 2, c)
    for i, c in enumerate([cu[0], cu[5], cu[4], cu[2], cu[0]]):
        put(img, 13 + i, 3, c)

    # 3/4 top conical copper shell flaring forward from the neck (x=11..19, y=4)
    cone_top = [cu[0], cu[3], cu[4], cu[3], cu[2], cu[2], cu[1], cu[1], cu[0]]
    for i, c in enumerate(cone_top):
        put(img, 11 + i, 4, c)

    # Forward-facing broad domed perforated disk (x=9..21, y=5..14) with bright rolled flange
    # and an isolated 12-hole orthogonal sprinkler grid
    front_rows = [
        (5, 10, [cu[0], cu[5], cu[5], cu[5], cu[5], cu[4], cu[4], cu[3], cu[3], cu[2], cu[0]]),
        (6, 9, [cu[0], cu[5], cu[5], cu[4], cu[4], hole, cu[4], hole, cu[3], cu[3], cu[2], cu[2], cu[0]]),
        (7, 9, [cu[0], cu[5], cu[5], cu[5], cu[4], cu[4], cu[4], cu[3], cu[3], cu[3], cu[2], cu[2], cu[0]]),
        (8, 9, [cu[0], cu[5], cu[4], hole, cu[5], hole, cu[4], hole, cu[3], hole, cu[3], cu[2], cu[0]]),
        (9, 9, [cu[0], cu[4], cu[5], cu[4], cu[4], cu[4], cu[3], cu[3], cu[3], cu[2], cu[2], cu[1], cu[0]]),
        (10, 9, [cu[0], cu[4], cu[4], hole, cu[4], hole, cu[3], hole, cu[3], hole, cu[2], cu[1], cu[0]]),
        (11, 9, [cu[0], cu[3], cu[4], cu[4], cu[3], cu[3], cu[3], cu[2], cu[2], cu[2], cu[1], cu[1], cu[0]]),
        (12, 9, [cu[0], cu[3], cu[3], cu[3], cu[3], hole, cu[3], hole, cu[2], cu[2], cu[1], cu[1], cu[0]]),
        (13, 10, [cu[0], cu[3], cu[3], cu[3], cu[2], cu[2], cu[2], cu[1], cu[1], cu[1], cu[0]]),
    ]
    for y, x_start, pixels in front_rows:
        for i, c in enumerate(pixels):
            put(img, x_start + i, y, c)
    hspan(img, 11, 19, 14, cu[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-giants-seam-ripper": ((32, 16), draw_seam_ripper()),
        "fa-copper-watering-roses": ((32, 16), draw_copper_watering_roses()),
    }

    for sprite_id, (expected_size, img) in sprites.items():
        validate_image(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()