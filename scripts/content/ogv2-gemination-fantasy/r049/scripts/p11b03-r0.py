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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_span(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        img.putpixel((x, y), color)


def put_row_colors(img, y, x_start, colors):
    for i, c in enumerate(colors):
        img.putpixel((x_start + i, y), c)


def draw_cymbal(img, y_top, shadowed_back=False):
    y = RAMP["yellow"]
    b = RAMP["brick"]

    # y_top + 0: back rim outline (11px: x=10..20)
    put_span(img, y_top + 0, 10, 20, y[0])

    # y_top + 1: upper-back top plane (x=7..23) + button top outline (x=14..16)
    put_span(img, y_top + 1, 7, 9, y[0])
    if shadowed_back:
        put_row_colors(img, y_top + 1, 10, [y[3], y[3], y[2], y[2]])
        put_row_colors(img, y_top + 1, 17, [y[2], y[2], y[1], y[1]])
    else:
        put_row_colors(img, y_top + 1, 10, [y[4], y[5], y[5], y[4]])
        put_row_colors(img, y_top + 1, 17, [y[3], y[3], y[2], y[2]])
    put_span(img, y_top + 1, 14, 16, b[0])
    put_span(img, y_top + 1, 21, 23, y[0])

    # y_top + 2: mid-upper top plane (x=5..25) + small center button upper face (x=13..17)
    put_span(img, y_top + 2, 5, 6, y[0])
    if shadowed_back:
        put_row_colors(img, y_top + 2, 7, [y[3], y[4], y[5], y[4], y[3], y[2]])
        put_row_colors(img, y_top + 2, 18, [y[2], y[2], y[3], y[2], y[2], y[1]])
    else:
        put_row_colors(img, y_top + 2, 7, [y[3], y[4], y[5], y[5], y[4], y[3]])
        put_row_colors(img, y_top + 2, 18, [y[3], y[2], y[3], y[2], y[2], y[1]])
    put_row_colors(img, y_top + 2, 13, [b[0], b[6], b[5], b[4], b[0]])
    put_span(img, y_top + 2, 24, 25, y[0])

    # y_top + 3: equator of top plane (x=4..26) + small center button lower face (x=13..17)
    img.putpixel((4, y_top + 3), y[0])
    put_row_colors(img, y_top + 3, 5, [y[3], y[4], y[4], y[3], y[3], y[4], y[5], y[4]])
    put_row_colors(img, y_top + 3, 13, [b[0], b[4], b[1], b[3], b[0]])
    put_row_colors(img, y_top + 3, 18, [y[4], y[5], y[4], y[3], y[3], y[2], y[2], y[1]])
    img.putpixel((26, y_top + 3), y[0])

    # y_top + 4: front-most bevel of top plane & outer rim start (x=4..26) + button base (x=14..16)
    img.putpixel((4, y_top + 4), y[0])
    put_row_colors(img, y_top + 4, 5, [y[4], y[5], y[4], y[4], y[3], y[4], y[5], y[5], y[4]])
    put_span(img, y_top + 4, 14, 16, b[0])
    put_row_colors(img, y_top + 4, 17, [y[4], y[5], y[5], y[4], y[3], y[3], y[2], y[1], y[1]])
    img.putpixel((26, y_top + 4), y[0])

    # y_top + 5: gleaming brass front edge face (x=5..25)
    put_span(img, y_top + 5, 5, 6, y[0])
    put_row_colors(
        img,
        y_top + 5,
        7,
        [
            y[3], y[3], y[4], y[3], y[3], y[4], y[4], y[3], y[3],
            y[3], y[2], y[2], y[2], y[1], y[1], y[1], y[1],
        ],
    )
    put_span(img, y_top + 5, 24, 25, y[0])

    # y_top + 6: lower front rim face & side bottom outlines (x=7..23)
    put_span(img, y_top + 6, 7, 9, y[0])
    put_row_colors(
        img,
        y_top + 6,
        10,
        [y[3], y[3], y[3], y[4], y[4], y[3], y[2], y[2], y[2], y[1], y[1]],
    )
    put_span(img, y_top + 6, 21, 23, y[0])

    # y_top + 7: bottom dark bronze outline (x=10..20)
    put_span(img, y_top + 7, 10, 20, y[0])


def build_fairy_button_cymbals():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = RAMP["steel"]
    pv = RAMP["pavement"]

    # 1. Soft opaque contact shadows under the three tripod feet
    # Left foot shadow
    draw.rectangle([6, 28, 10, 29], fill=pv[1])
    put_span(img, 29, 7, 9, pv[0])
    # Right foot shadow
    draw.rectangle([20, 28, 24, 29], fill=pv[1])
    put_span(img, 29, 21, 23, pv[0])
    # Center-front foot shadow
    draw.rectangle([13, 29, 18, 30], fill=pv[1])
    img.putpixel((18, 30), (0, 0, 0, 0))
    put_span(img, 30, 14, 16, pv[0])
    img.putpixel((17, 29), pv[0])

    # 2. Straight vertical steel stand shaft (y=19..22) and tripod hub collar (y=23)
    put_row_colors(img, 20, 14, [st[0], st[3], st[0]])
    put_row_colors(img, 21, 14, [st[0], st[6], st[0]])
    put_row_colors(img, 22, 14, [st[0], st[5], st[0]])
    put_row_colors(img, 23, 13, [st[0], st[6], st[4], st[2], st[0]])

    # 3. Three tripod legs (left leg, right leg, front-center leg) with dark rubber feet
    # Left leg (y=24..28)
    put_row_colors(img, 24, 11, [st[0], st[6], st[2]])
    put_row_colors(img, 25, 10, [st[0], st[6], st[2], st[0]])
    put_row_colors(img, 26, 9, [st[0], st[5], st[2], st[0]])
    put_row_colors(img, 27, 8, [st[0], st[5], st[2], st[0]])
    put_row_colors(img, 28, 7, [st[0], st[1], st[0]])

    # Right leg (y=24..28)
    put_row_colors(img, 24, 17, [st[4], st[2], st[0]])
    put_row_colors(img, 25, 17, [st[0], st[4], st[2], st[0]])
    put_row_colors(img, 26, 18, [st[0], st[4], st[2], st[0]])
    put_row_colors(img, 27, 19, [st[0], st[4], st[2], st[0]])
    put_row_colors(img, 28, 21, [st[0], st[1], st[0]])

    # Front-center leg (y=24..29, extending 1px lower in 3/4 view)
    for ry, core in ((24, st[6]), (25, st[6]), (26, st[5]), (27, st[5]), (28, st[2]), (29, st[1])):
        put_row_colors(img, ry, 14, [st[0], core, st[0]])

    # 4. Lower flat shiny brass cymbal (y=12..19) with small center button
    draw_cymbal(img, y_top=12, shadowed_back=True)

    # 5. Thin straight vertical steel rod connecting between the cymbal pair (y=11..13)
    put_row_colors(img, 11, 14, [st[0], st[3], st[0]])
    put_row_colors(img, 12, 14, [st[0], st[5], st[0]])
    put_row_colors(img, 13, 14, [st[0], st[6], st[0]])

    # 6. Upper flat shiny brass cymbal (y=3..10) with small center button
    draw_cymbal(img, y_top=3, shadowed_back=False)

    # 7. Top straight rod finial tip above upper button (y=1..3)
    img.putpixel((15, 1), st[0])
    put_row_colors(img, 2, 14, [st[0], st[6], st[0]])
    put_row_colors(img, 3, 14, [st[0], st[5], st[0]])

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_fairy_button_cymbals()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-fairy-button-cymbals.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()