import math
import os
import pathlib
import random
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


RAMP_RGBA = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_lodge_jug_shelf_stool():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    pine = RAMP_RGBA["cha"]
    jug = RAMP_RGBA["green"]
    cork = RAMP_RGBA["straw"]
    shd = RAMP_RGBA["pavement"]

    # 1. Soft opaque floor contact shadow under slab legs and lower shelf
    hline(img, 4, 7, 30, shd[0])
    set_px(img, 8, 30, shd[1])
    set_px(img, 8, 29, shd[1])
    hline(img, 9, 19, 30, shd[1])
    set_px(img, 19, 29, shd[1])
    set_px(img, 20, 30, shd[1])
    hline(img, 21, 24, 30, shd[0])
    set_px(img, 25, 30, shd[1])
    set_px(img, 25, 29, shd[1])

    # 2. Open lower shelf between left slab leg (x=3..7) and right slab leg (x=20..24)
    # Back outline of shelf top plane (leaving y=14..15 open air behind jug neck)
    hline(img, 8, 19, 16, pine[0])

    # Lower shelf top surface (y=17..24) with top-to-front light & jug cast shadow
    hline(img, 8, 19, 17, pine[2])
    hline(img, 8, 19, 18, pine[3])
    hline(img, 8, 19, 19, pine[3])
    hline(img, 8, 19, 20, pine[4])
    hline(img, 8, 19, 21, pine[4])
    hline(img, 8, 19, 22, pine[5])
    hline(img, 8, 19, 23, pine[5])
    hline(img, 8, 19, 24, pine[6])

    # Subtle wood grain and cast shadow from the round jug onto the shelf top
    set_px(img, 9, 20, pine[5])
    set_px(img, 10, 22, pine[4])
    set_px(img, 8, 24, pine[5])
    fill_rect(img, 12, 22, 19, 24, pine[2])
    hline(img, 11, 13, 24, pine[3])
    set_px(img, 11, 23, pine[3])

    # Lower shelf front plank thickness (y=25..26) & bottom outline (y=27)
    hline(img, 8, 13, 25, pine[5])
    hline(img, 14, 19, 25, pine[3])
    set_px(img, 9, 25, pine[6])
    hline(img, 8, 12, 26, pine[4])
    hline(img, 13, 19, 26, pine[3])
    set_px(img, 18, 26, pine[2])
    hline(img, 8, 19, 27, pine[0])

    # 3. Thick vertical pine slab legs (left: x=3..7, right: x=20..24, y=14..29)
    # Left slab leg
    vline(img, 3, 14, 28, pine[0])
    vline(img, 7, 14, 28, pine[0])
    hline(img, 3, 7, 29, pine[0])

    # Left leg wood shading (top-left lit bevel, grain, under-seat shadow)
    set_px(img, 4, 14, pine[2])
    set_px(img, 5, 14, pine[2])
    set_px(img, 6, 14, pine[1])
    set_px(img, 4, 15, pine[3])
    set_px(img, 5, 15, pine[3])
    set_px(img, 6, 15, pine[2])
    vline(img, 4, 16, 22, pine[6])
    vline(img, 4, 23, 28, pine[5])
    vline(img, 5, 16, 21, pine[5])
    vline(img, 5, 22, 28, pine[4])
    vline(img, 6, 16, 20, pine[4])
    vline(img, 6, 21, 28, pine[3])
    # Grain & shelf through-tenon accent on left slab leg
    set_px(img, 5, 18, pine[6])
    set_px(img, 5, 25, pine[3])
    set_px(img, 5, 26, pine[2])

    # Right slab leg (shaded slightly darker on right side)
    vline(img, 20, 14, 28, pine[0])
    vline(img, 24, 14, 28, pine[0])
    hline(img, 20, 24, 29, pine[0])

    set_px(img, 21, 14, pine[2])
    set_px(img, 22, 14, pine[1])
    set_px(img, 23, 14, pine[1])
    set_px(img, 21, 15, pine[3])
    set_px(img, 22, 15, pine[2])
    set_px(img, 23, 15, pine[2])
    vline(img, 21, 16, 20, pine[5])
    vline(img, 21, 21, 28, pine[4])
    vline(img, 22, 16, 20, pine[4])
    vline(img, 22, 21, 28, pine[3])
    vline(img, 23, 16, 18, pine[3])
    vline(img, 23, 19, 28, pine[2])
    # Shelf through-tenon accent on right slab leg
    set_px(img, 22, 25, pine[2])
    set_px(img, 22, 26, pine[1])

    # 4. Thick pine stool top slab (x=2..25, y=1..13)
    # Outlines with gently hewn corners
    hline(img, 4, 23, 1, pine[0])
    set_px(img, 3, 2, pine[0])
    set_px(img, 24, 2, pine[0])
    vline(img, 2, 3, 12, pine[0])
    vline(img, 25, 3, 12, pine[0])
    hline(img, 3, 24, 13, pine[0])

    # Top plane fill (y=2..9 -> ~31% of stool's 29px height)
    hline(img, 4, 18, 2, pine[7])
    hline(img, 19, 23, 2, pine[6])
    fill_rect(img, 3, 3, 24, 8, pine[6])

    # Top-left bright bevel & far-right subtle falloff
    vline(img, 3, 3, 8, pine[7])
    vline(img, 24, 4, 8, pine[5])

    # Plank join seam, natural pine grain waves, knot & wedged slab-leg tenons
    hline(img, 4, 23, 5, pine[5])
    hline(img, 5, 16, 6, pine[7])
    hline(img, 8, 13, 3, pine[7])
    hline(img, 15, 20, 4, pine[5])
    hline(img, 7, 11, 7, pine[5])
    hline(img, 14, 19, 8, pine[5])

    # Small warm pine knot on upper-left board
    set_px(img, 12, 4, pine[4])
    set_px(img, 11, 4, pine[5])
    set_px(img, 13, 4, pine[5])

    # Through-tenon pegs directly over left (x=5) and right (x=22) slab legs
    set_px(img, 5, 3, pine[4])
    set_px(img, 6, 3, pine[5])
    set_px(img, 5, 7, pine[4])
    set_px(img, 6, 7, pine[5])
    set_px(img, 22, 3, pine[4])
    set_px(img, 21, 3, pine[5])
    set_px(img, 22, 7, pine[4])
    set_px(img, 21, 7, pine[5])

    # Front bevel catch-light ridge (y=9)
    set_px(img, 3, 9, pine[6])
    hline(img, 4, 17, 9, pine[7])
    hline(img, 18, 23, 9, pine[6])
    set_px(img, 24, 9, pine[5])

    # Thick front face of pine seat slab (y=10..12)
    set_px(img, 3, 10, pine[6])
    hline(img, 4, 16, 10, pine[5])
    hline(img, 7, 10, 10, pine[6])
    hline(img, 17, 23, 10, pine[4])
    set_px(img, 24, 10, pine[3])

    hline(img, 3, 14, 11, pine[4])
    hline(img, 5, 8, 11, pine[5])
    hline(img, 15, 22, 11, pine[3])
    hline(img, 23, 24, 11, pine[2])

    hline(img, 3, 15, 12, pine[3])
    hline(img, 16, 24, 12, pine[2])

    # 5. Round green water jug sheltered in the open lower shelf (x=11..22, y=14..25)
    # Cork stopper tucked right under the seat slab (y=14)
    set_px(img, 15, 14, cork[0])
    set_px(img, 16, 14, cork[4])
    set_px(img, 17, 14, cork[2])
    set_px(img, 18, 14, cork[0])

    # Flared glazed jug mouth/rim (y=15)
    set_px(img, 14, 15, jug[0])
    set_px(img, 15, 15, jug[5])
    set_px(img, 16, 15, jug[4])
    set_px(img, 17, 15, jug[3])
    set_px(img, 18, 15, jug[2])
    set_px(img, 19, 15, jug[0])

    # Pinched jug neck (y=16)
    set_px(img, 15, 16, jug[0])
    set_px(img, 16, 16, jug[3])
    set_px(img, 17, 16, jug[2])
    set_px(img, 18, 16, jug[1])

    # Plump round green belly rows (y=17..25)
    belly_bounds = {
        17: (13, 20),
        18: (12, 21),
        19: (11, 22),
        20: (11, 22),
        21: (11, 22),
        22: (11, 22),
        23: (12, 21),
        24: (13, 20),
    }
    cx, cy = 15.0, 19.2
    for y, (xl, xr) in belly_bounds.items():
        set_px(img, xl, y, jug[0])
        set_px(img, xr, y, jug[0])
        for x in range(xl + 1, xr):
            dist = math.hypot((x - cx) * 0.92, (y - cy) * 1.08)
            if dist < 1.35:
                col = jug[5]
            elif dist < 2.6:
                col = jug[4]
            elif dist < 4.1:
                col = jug[3]
            elif dist < 5.7:
                col = jug[2]
            else:
                col = jug[1]
            set_px(img, x, y, col)

    # Refine specular highlight & subtle lower-right reflected bounce light
    set_px(img, 14, 18, jug[5])
    set_px(img, 15, 18, jug[5])
    set_px(img, 14, 19, jug[5])
    set_px(img, 15, 19, jug[4])
    set_px(img, 19, 23, jug[2])

    # Jug bottom outline resting on the open lower shelf
    hline(img, 14, 19, 25, jug[0])

    # 6. Projecting green jug handle looping past the right slab leg (x=19..29, y=16..23)
    # Note: loop hole at x=23..25, y=19..20 is left untouched so the right slab leg
    # (x=23..24) AND 1px of open air (x=25) show cleanly inside the handle loop.
    hline(img, 19, 27, 16, jug[0])

    # Upper arched bar (y=17) merging seamlessly from upper shoulder
    set_px(img, 20, 17, jug[3])
    set_px(img, 21, 17, jug[4])
    set_px(img, 22, 17, jug[4])
    set_px(img, 23, 17, jug[4])
    set_px(img, 24, 17, jug[3])
    set_px(img, 25, 17, jug[3])
    set_px(img, 26, 17, jug[3])
    set_px(img, 27, 17, jug[2])
    set_px(img, 28, 17, jug[0])

    # Upper inner outline & upper-right bend (y=18)
    hline(img, 22, 25, 18, jug[0])
    set_px(img, 26, 18, jug[4])
    set_px(img, 27, 18, jug[3])
    set_px(img, 28, 18, jug[2])
    set_px(img, 29, 18, jug[0])

    # Outer handle vertical span projecting past right slab leg (y=19..20, x=26..29)
    set_px(img, 26, 19, jug[0])
    set_px(img, 27, 19, jug[3])
    set_px(img, 28, 19, jug[2])
    set_px(img, 29, 19, jug[0])

    set_px(img, 26, 20, jug[0])
    set_px(img, 27, 20, jug[3])
    set_px(img, 28, 20, jug[1])
    set_px(img, 29, 20, jug[0])

    # Lower inner outline & lower-right bend (y=21)
    hline(img, 23, 25, 21, jug[0])
    set_px(img, 26, 21, jug[2])
    set_px(img, 27, 21, jug[1])
    set_px(img, 28, 21, jug[0])

    # Lower return bar (y=22) merging back into lower jug belly
    set_px(img, 21, 22, jug[1])
    set_px(img, 22, 22, jug[2])
    set_px(img, 23, 22, jug[2])
    set_px(img, 24, 22, jug[2])
    set_px(img, 25, 22, jug[1])
    set_px(img, 26, 22, jug[1])
    set_px(img, 27, 22, jug[0])

    # Bottom outline of handle return bar (y=23)
    hline(img, 22, 26, 23, jug[0])

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-lodge-jug-shelf-stool"
    sprite = draw_lodge_jug_shelf_stool()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()