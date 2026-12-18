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


ALLOWED_RGB = {
    hex_to_rgba(c)[:3]
    for ramp in PALETTE.values()
    for c in ramp
}


def set_px(img, x, y, hex_color):
    if not (0 <= x < img.width and 0 <= y < img.height):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")
    img.putpixel((x, y), hex_to_rgba(hex_color))


def fill_rect(img, x0, y0, x1, y1, hex_color):
    rgba = hex_to_rgba(hex_color)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not (0 <= x < img.width and 0 <= y < img.height):
                raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")
            img.putpixel((x, y), rgba)


def draw_sewing_frame():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PALETTE["wood"]
    maple = PALETTE["maple"]
    cream = PALETTE["cream"]
    straw = PALETTE["straw"]
    red = PALETTE["red"]
    asphalt = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow under the right and bottom of the base board
    fill_rect(img, 2, 30, 30, 30, asphalt[0])
    set_px(img, 1, 30, asphalt[1])
    set_px(img, 31, 30, asphalt[1])
    fill_rect(img, 31, 15, 31, 26, asphalt[1])
    fill_rect(img, 31, 27, 31, 29, asphalt[0])

    # 2. Flat wooden base board (x=0..30, y=13..29) with large visible top plane (y=14..26)
    fill_rect(img, 1, 13, 29, 13, wood[0])
    fill_rect(img, 0, 14, 0, 29, wood[0])
    fill_rect(img, 30, 14, 30, 29, wood[0])
    fill_rect(img, 1, 29, 29, 29, wood[0])

    # Base board top plane (y=14..26)
    fill_rect(img, 1, 14, 29, 25, wood[5])
    # Top-left light rim on the wooden base board top plane
    fill_rect(img, 1, 14, 19, 14, wood[6])
    fill_rect(img, 1, 14, 1, 25, wood[6])
    # Subtle right-side falloff and wood grain on top plane
    fill_rect(img, 26, 14, 29, 25, wood[4])
    for gx, gy in [
        (8, 15), (9, 15), (10, 15), (18, 14), (19, 14), (20, 14),
        (7, 19), (8, 19), (22, 20), (23, 20),
        (3, 25), (4, 25), (5, 25), (6, 25),
        (20, 25), (21, 25), (22, 25), (23, 25),
    ]:
        set_px(img, gx, gy, wood[4])

    # Crisp sunlit front-top bevel edge of the base board's top plane (y=26)
    fill_rect(img, 1, 26, 21, 26, wood[6])
    fill_rect(img, 22, 26, 29, 26, wood[5])

    # Recessed cord-anchor slot cut into the front of the base board's top plane (y=24)
    fill_rect(img, 9, 24, 21, 24, wood[0])
    set_px(img, 9, 24, wood[1])
    set_px(img, 21, 24, wood[1])

    # Base board front vertical face / thickness (y=27..28)
    fill_rect(img, 1, 27, 19, 27, wood[3])
    fill_rect(img, 20, 27, 26, 27, wood[2])
    fill_rect(img, 27, 27, 29, 27, wood[1])
    set_px(img, 2, 27, wood[4])
    set_px(img, 3, 27, wood[4])
    set_px(img, 4, 27, wood[4])

    fill_rect(img, 1, 28, 15, 28, wood[2])
    fill_rect(img, 16, 28, 29, 28, wood[1])

    # 3. Folded cream pages (signatures) lying flat on the base board's top plane (x=9..21, y=16..23)
    # Cast shadow to the right onto the base board's top plane
    fill_rect(img, 22, 17, 22, 24, wood[3])

    # Page block dark cream outlines on back, left, and right
    fill_rect(img, 9, 16, 21, 16, cream[0])
    fill_rect(img, 9, 16, 9, 23, cream[0])
    fill_rect(img, 21, 16, 21, 23, cream[0])

    # Top plane of folded cream pages (y=17..20)
    fill_rect(img, 10, 17, 17, 17, cream[6])
    fill_rect(img, 18, 17, 20, 17, cream[5])

    fill_rect(img, 10, 18, 15, 18, cream[6])
    fill_rect(img, 16, 18, 20, 18, cream[5])

    fill_rect(img, 10, 19, 13, 19, cream[6])
    fill_rect(img, 14, 19, 18, 19, cream[5])
    fill_rect(img, 19, 19, 20, 19, cream[4])

    # Rounded front-top fold highlight along the spine edge (y=20)
    fill_rect(img, 10, 20, 17, 20, cream[6])
    fill_rect(img, 18, 20, 20, 20, cream[5])

    # Exposed front spine of the stacked folded signatures (y=21..23)
    fill_rect(img, 10, 21, 16, 21, cream[4])
    fill_rect(img, 17, 21, 20, 21, cream[3])

    # Horizontal division seam between stacked signatures (y=22)
    fill_rect(img, 10, 22, 14, 22, cream[2])
    fill_rect(img, 15, 22, 20, 22, cream[1])
    set_px(img, 13, 22, cream[3])
    set_px(img, 17, 22, cream[2])

    # Bottom folded signature spine resting above the sewing slot (y=23)
    fill_rect(img, 10, 23, 15, 23, cream[4])
    fill_rect(img, 16, 23, 20, 23, cream[3])

    # 4. Two threaded maple uprights: lower vertical shafts standing on the base board (y=11..23)
    # Left upright shaft (x=2..6)
    fill_rect(img, 2, 11, 2, 23, maple[0])
    fill_rect(img, 6, 11, 6, 23, maple[0])
    fill_rect(img, 2, 23, 6, 23, maple[0])
    # Collar directly under crossbar
    set_px(img, 3, 11, maple[4])
    set_px(img, 4, 11, maple[3])
    set_px(img, 5, 11, maple[2])
    for y in range(12, 23):
        if y % 2 == 0:
            set_px(img, 3, y, maple[4])
            set_px(img, 4, y, maple[3])
            set_px(img, 5, y, maple[2])
        else:
            set_px(img, 3, y, maple[2])
            set_px(img, 4, y, maple[1])
            set_px(img, 5, y, maple[1])
    # Cast shadow of left upright onto base board top plane
    set_px(img, 7, 22, wood[3])
    set_px(img, 7, 23, wood[3])

    # Right upright shaft (x=24..28)
    fill_rect(img, 24, 11, 24, 23, maple[0])
    fill_rect(img, 28, 11, 28, 23, maple[0])
    fill_rect(img, 24, 23, 28, 23, maple[0])
    set_px(img, 25, 11, maple[3])
    set_px(img, 26, 11, maple[2])
    set_px(img, 27, 11, maple[1])
    for y in range(12, 23):
        if y % 2 == 0:
            set_px(img, 25, y, maple[4])
            set_px(img, 26, y, maple[3])
            set_px(img, 27, y, maple[1])
        else:
            set_px(img, 25, y, maple[2])
            set_px(img, 26, y, maple[1])
            set_px(img, 27, y, maple[1])
    # Cast shadow of right upright onto base board top plane
    set_px(img, 29, 22, wood[3])
    set_px(img, 29, 23, wood[3])

    # 5. Maple crossbar (x=1..29, y=4..10) with an unmistakable 3-row top face (y=5..7)
    fill_rect(img, 1, 4, 29, 4, maple[0])
    fill_rect(img, 1, 5, 1, 10, maple[0])
    fill_rect(img, 29, 5, 29, 10, maple[0])
    fill_rect(img, 1, 10, 29, 10, maple[0])

    # Crossbar 3-row top face seen from above (y=5..7)
    fill_rect(img, 2, 5, 18, 5, maple[5])
    fill_rect(img, 19, 5, 28, 5, maple[4])

    fill_rect(img, 2, 6, 28, 6, maple[4])
    fill_rect(img, 8, 6, 14, 6, maple[5])

    # Bright front-top bevel edge across the entire crossbar top plane (y=7)
    fill_rect(img, 2, 7, 21, 7, maple[5])
    fill_rect(img, 22, 7, 28, 7, maple[4])

    # Crossbar 2-row darker front face (y=8..9)
    fill_rect(img, 2, 8, 16, 8, maple[3])
    fill_rect(img, 17, 8, 25, 8, maple[2])
    fill_rect(img, 26, 8, 28, 8, maple[1])

    fill_rect(img, 2, 9, 14, 9, maple[2])
    fill_rect(img, 15, 9, 28, 9, maple[1])

    # 6. Upper upright post tops poking above the crossbar (y=1..6), each with a 3-row top face (y=2..4)
    # Left upright top (x=2..6)
    fill_rect(img, 2, 1, 6, 1, maple[0])
    fill_rect(img, 2, 2, 2, 6, maple[0])
    fill_rect(img, 6, 2, 6, 6, maple[0])
    # 3-row top face of left upright (y=2..4)
    set_px(img, 3, 2, maple[5])
    set_px(img, 4, 2, maple[5])
    set_px(img, 5, 2, maple[4])

    set_px(img, 3, 3, maple[5])
    set_px(img, 4, 3, maple[4])
    set_px(img, 5, 3, maple[4])

    set_px(img, 3, 4, maple[5])
    set_px(img, 4, 4, maple[5])
    set_px(img, 5, 4, maple[4])

    # Short vertical neck of left upright meeting crossbar top plane (y=5..6)
    set_px(img, 3, 5, maple[3])
    set_px(img, 4, 5, maple[2])
    set_px(img, 5, 5, maple[1])

    set_px(img, 3, 6, maple[2])
    set_px(img, 4, 6, maple[1])
    set_px(img, 5, 6, maple[0])

    # Right upright top (x=24..28)
    fill_rect(img, 24, 1, 28, 1, maple[0])
    fill_rect(img, 24, 2, 24, 6, maple[0])
    fill_rect(img, 28, 2, 28, 6, maple[0])
    # 3-row top face of right upright (y=2..4)
    set_px(img, 25, 2, maple[5])
    set_px(img, 26, 2, maple[4])
    set_px(img, 27, 2, maple[4])

    set_px(img, 25, 3, maple[5])
    set_px(img, 26, 3, maple[4])
    set_px(img, 27, 3, maple[4])

    set_px(img, 25, 4, maple[5])
    set_px(img, 26, 4, maple[5])
    set_px(img, 27, 4, maple[4])

    # Short vertical neck of right upright meeting crossbar top plane (y=5..6)
    set_px(img, 25, 5, maple[2])
    set_px(img, 26, 5, maple[2])
    set_px(img, 27, 5, maple[1])

    set_px(img, 25, 6, maple[1])
    set_px(img, 26, 6, maple[1])
    set_px(img, 27, 6, maple[0])

    # 7. Three vertical flax cords descending from the maple crossbar into the folded cream pages
    for cx in (11, 15, 19):
        # Cord loop hitch on the front/under edge of the crossbar (preserving the 3-row top face)
        set_px(img, cx, 8, straw[5])
        set_px(img, cx, 9, straw[4])
        set_px(img, cx, 10, straw[1])

        # Open window gap beneath crossbar
        set_px(img, cx, 11, straw[3])
        set_px(img, cx, 12, straw[4])

        # Crossing in front of back wooden margin with 1px subtle drop shadow
        set_px(img, cx, 13, straw[2])
        set_px(img, cx, 14, straw[4])
        set_px(img, cx, 15, straw[3])
        set_px(img, cx + 1, 14, wood[4])
        set_px(img, cx + 1, 15, wood[4])

        # Descending onto the folded cream pages and down the spine kerfs
        set_px(img, cx, 16, straw[2])
        set_px(img, cx, 17, straw[3])
        set_px(img, cx, 18, straw[2])
        set_px(img, cx, 19, straw[3])
        set_px(img, cx, 20, straw[4])
        # Subtle 1px shadow cast by vertical cords onto horizontal cream top plane
        set_px(img, cx + 1, 17, cream[4])
        set_px(img, cx + 1, 18, cream[4])
        set_px(img, cx + 1, 19, cream[4])

        # Recessed into the exposed front spine and anchoring into base slot
        set_px(img, cx, 21, straw[2])
        set_px(img, cx, 22, straw[3])
        set_px(img, cx, 23, straw[1])
        set_px(img, cx, 24, straw[0])

    # 8. Red sewing thread stitched on and hanging from the exposed front spine
    set_px(img, 11, 21, red[3])
    set_px(img, 15, 21, red[3])
    set_px(img, 16, 21, red[2])

    set_px(img, 16, 22, red[4])
    set_px(img, 16, 23, red[3])
    set_px(img, 17, 23, red[5])
    set_px(img, 17, 24, red[4])
    set_px(img, 17, 25, red[5])
    set_px(img, 18, 25, wood[3])
    set_px(img, 16, 26, red[5])
    set_px(img, 17, 26, red[3])
    set_px(img, 16, 27, red[4])
    set_px(img, 17, 27, red[0])
    set_px(img, 16, 28, red[5])
    set_px(img, 15, 28, red[3])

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
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-bindery-sewing-frame"
    img = draw_sewing_frame()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()