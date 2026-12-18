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


def set_px(img, x, y, hex_color):
    if not (0 <= x < img.width and 0 <= y < img.height):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")
    r, g, b = hex_to_rgb(hex_color)
    img.putpixel((x, y), (r, g, b, 255))


def hline(img, x1, x2, y, hex_color):
    for x in range(x1, x2 + 1):
        set_px(img, x, y, hex_color)


def draw_crumpet(img, x0, y0, top_rows):
    y_ramp = PALETTE["yellow"]
    o_ramp = PALETTE["orange"]
    Y0, Y1, Y3 = y_ramp[0], y_ramp[1], y_ramp[3]
    O3, O4 = o_ramp[3], o_ramp[4]

    # Top and bottom rounded outline caps (width 4 inside 6x5 bounding box)
    hline(img, x0 + 1, x0 + 4, y0, Y0)
    hline(img, x0 + 1, x0 + 4, y0 + 4, Y0)

    # Left and right side outlines
    for dy in (1, 2, 3):
        set_px(img, x0, y0 + dy, Y0)
        set_px(img, x0 + 5, y0 + dy, Y0)

    # Porous golden crumpet top plane (2 rows x 4 cols)
    for dy in (1, 2):
        row = top_rows[dy - 1]
        for dx, col in enumerate(row, start=1):
            set_px(img, x0 + dx, y0 + dy, col)

    # Thick golden-brown toasted front cylindrical crust (3/4 front face)
    front_row = [Y3, O4, O3, Y1]
    for dx, col in enumerate(front_row, start=1):
        set_px(img, x0 + dx, y0 + 3, col)


def draw_fireside_crumpet_griddle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    K = PALETTE["kuro"]
    K0, K1, K2, K3, K4, K5, K6 = K[0], K[1], K[2], K[3], K[4], K[5], K[6]

    S0 = PALETTE["asphalt"][0]
    S1 = PALETTE["pavement"][0]

    Y = PALETTE["yellow"]
    Y2, Y3, Y4, Y5 = Y[2], Y[3], Y[4], Y[5]

    # 1. Soft opaque ground contact shadow under flat pan and straight handle
    set_px(img, 22, 11, S1)
    set_px(img, 21, 12, S1)
    set_px(img, 3, 13, S1)
    set_px(img, 20, 13, S0)
    set_px(img, 21, 13, S1)
    hline(img, 4, 5, 14, S1)
    set_px(img, 18, 14, S0)
    set_px(img, 19, 14, S1)
    set_px(img, 6, 15, S1)
    hline(img, 7, 16, 15, S0)
    hline(img, 17, 18, 15, S1)

    # Contact shadow directly beneath the straight horizontal handle
    hline(img, 23, 28, 9, S0)
    hline(img, 29, 30, 9, S1)

    # 2. Heavy cast-iron griddle front face (3/4 depth) and bottom outline
    set_px(img, 1, 9, K0)
    set_px(img, 22, 9, K0)

    set_px(img, 1, 10, K0)
    set_px(img, 2, 10, K3)
    set_px(img, 21, 10, K1)
    set_px(img, 22, 10, K0)

    set_px(img, 2, 11, K0)
    set_px(img, 3, 11, K3)
    set_px(img, 20, 11, K1)
    set_px(img, 21, 11, K0)

    set_px(img, 3, 12, K0)
    hline(img, 4, 5, 12, K3)
    hline(img, 18, 19, 12, K1)
    set_px(img, 20, 12, K0)

    hline(img, 4, 5, 13, K0)
    hline(img, 6, 10, 13, K3)
    hline(img, 11, 13, 13, K2)
    hline(img, 14, 17, 13, K1)
    hline(img, 18, 19, 13, K0)

    hline(img, 6, 17, 14, K0)

    # 3. Round flat griddle top surface, low raised rim, and recessed inner lip
    hline(img, 6, 17, 0, K0)

    hline(img, 4, 5, 1, K0)
    hline(img, 6, 7, 1, K5)
    hline(img, 8, 9, 1, K6)
    hline(img, 10, 11, 1, K5)
    hline(img, 12, 14, 1, K4)
    hline(img, 15, 17, 1, K3)
    hline(img, 18, 19, 1, K0)

    set_px(img, 3, 2, K0)
    hline(img, 4, 5, 2, K5)
    hline(img, 6, 17, 2, K1)
    hline(img, 18, 19, 2, K3)
    set_px(img, 20, 2, K0)

    set_px(img, 2, 3, K0)
    set_px(img, 3, 3, K5)
    set_px(img, 4, 3, K1)
    hline(img, 5, 12, 3, K3)
    hline(img, 13, 18, 3, K2)
    set_px(img, 19, 3, K1)
    set_px(img, 20, 3, K3)
    set_px(img, 21, 3, K0)

    set_px(img, 1, 4, K0)
    set_px(img, 2, 4, K5)
    set_px(img, 3, 4, K1)
    hline(img, 4, 11, 4, K3)
    hline(img, 12, 20, 4, K2)
    set_px(img, 21, 4, K3)
    set_px(img, 22, 4, K0)

    set_px(img, 1, 5, K0)
    set_px(img, 2, 5, K5)
    set_px(img, 3, 5, K1)
    hline(img, 4, 10, 5, K3)
    hline(img, 11, 20, 5, K2)
    set_px(img, 21, 5, K4)

    set_px(img, 1, 6, K0)
    set_px(img, 2, 6, K4)
    set_px(img, 3, 6, K1)
    hline(img, 4, 9, 6, K3)
    hline(img, 10, 20, 6, K2)
    set_px(img, 21, 6, K5)

    set_px(img, 1, 7, K0)
    set_px(img, 2, 7, K4)
    set_px(img, 3, 7, K1)
    hline(img, 4, 20, 7, K2)
    set_px(img, 21, 7, K3)

    set_px(img, 1, 8, K0)
    set_px(img, 2, 8, K4)
    hline(img, 3, 20, 8, K2)
    set_px(img, 21, 8, K2)

    set_px(img, 2, 9, K4)
    hline(img, 3, 20, 9, K2)
    set_px(img, 21, 9, K3)

    set_px(img, 3, 10, K4)
    hline(img, 4, 19, 10, K2)
    set_px(img, 20, 10, K3)

    hline(img, 4, 5, 11, K4)
    hline(img, 6, 17, 11, K2)
    hline(img, 18, 19, 11, K3)

    hline(img, 6, 12, 12, K4)
    hline(img, 13, 17, 12, K3)

    # 4. Long straight horizontal cast-iron pan handle (x=22..30, y=5..8)
    hline(img, 22, 29, 5, K0)
    hline(img, 22, 24, 6, K5)
    hline(img, 25, 27, 6, K4)
    set_px(img, 28, 6, K0)  # hanging slot near end of handle
    set_px(img, 29, 6, K4)
    set_px(img, 30, 6, K0)

    set_px(img, 22, 7, K3)
    hline(img, 23, 27, 7, K2)
    set_px(img, 28, 7, K1)
    set_px(img, 29, 7, K2)
    set_px(img, 30, 7, K0)

    hline(img, 22, 29, 8, K0)

    # 5. Subtle sear/contact shadows on griddle bed under bottom-right of crumpets
    for sx, sy in (
        (10, 6), (11, 5), (11, 6),
        (18, 6), (19, 5), (19, 6),
        (10, 11), (11, 10), (11, 11),
        (19, 10),
    ):
        set_px(img, sx, sy, K1)

    # 6. Four round golden porous crumpets arranged neatly on the flat griddle
    draw_crumpet(
        img,
        5,
        2,
        [
            [Y5, Y4, Y2, Y4],
            [Y4, Y2, Y5, Y3],
        ],
    )
    draw_crumpet(
        img,
        13,
        2,
        [
            [Y5, Y2, Y4, Y3],
            [Y4, Y5, Y2, Y3],
        ],
    )
    draw_crumpet(
        img,
        5,
        7,
        [
            [Y5, Y4, Y2, Y3],
            [Y4, Y5, Y4, Y2],
        ],
    )
    draw_crumpet(
        img,
        13,
        7,
        [
            [Y5, Y2, Y4, Y4],
            [Y4, Y4, Y2, Y3],
        ],
    )

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_fireside_crumpet_griddle()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-fireside-crumpet-griddle.png"), format="PNG")


if __name__ == "__main__":
    main()