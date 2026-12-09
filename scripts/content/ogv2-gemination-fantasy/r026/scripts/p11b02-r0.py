import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=color)


def lean_shift(y: int) -> int:
    """Gentle lean to the right/back as rods rise from base trough (y=31) to top (y=1)."""
    if y >= 24:
        return 0
    if y >= 16:
        return 1
    if y >= 8:
        return 2
    return 3


def draw_leaning_rod(
    img: Image.Image,
    base_x: int,
    y_top: int,
    y_bot: int,
    ramp_name: str,
    is_back: bool = False,
) -> None:
    ramp = PAL[ramp_name]
    out_col = ramp[0]

    if is_back:
        cap_l = ramp[5]
        cap_r = ramp[4]
        lit_hi = ramp[5]
        lit_mid = ramp[4]
        lit_ao = ramp[2]
        shd_mid = ramp[2]
        shd_ao = ramp[1]
    else:
        cap_l = ramp[-1]
        cap_r = ramp[-2]
        lit_hi = ramp[-1]
        lit_mid = ramp[-2]
        lit_ao = ramp[3]
        shd_mid = ramp[3]
        shd_ao = ramp[1]

    # Top outline cap aligned with the top row's shift
    top_x = base_x + lean_shift(y_top)
    px(img, top_x, y_top - 1, out_col)
    px(img, top_x + 1, y_top - 1, out_col)

    for y in range(y_top, y_bot + 1):
        x = base_x + lean_shift(y)
        px(img, x - 1, y, out_col)
        px(img, x + 2, y, out_col)

        if y == y_top:
            # 3/4 top-down visible cut cross-section of the iron rod
            px(img, x, y, cap_l)
            px(img, x + 1, y, cap_r)
        elif y in (y_top + 2, y_top + 3) and not is_back:
            # Upper shaft specular glint from top-left light
            px(img, x, y, lit_hi)
            px(img, x + 1, y, shd_mid)
        elif y in (19, 20, 24, 29, 30, 31):
            # Ambient occlusion under the collar rail and inside the wooden trough
            px(img, x, y, lit_ao)
            px(img, x + 1, y, shd_ao)
        else:
            px(img, x, y, lit_mid)
            px(img, x + 1, y, shd_mid)


def draw_ground_rod(
    img: Image.Image,
    x0: int,
    x1: int,
    y_left: int,
    y_right: int,
    x_step: int,
    ramp_name: str,
    lit_left_cap: bool = True,
) -> None:
    ramp = PAL[ramp_name]
    out_col = ramp[0]
    cap_bright = ramp[-1]
    cap_mid = ramp[-2]
    lit_col = ramp[-2]
    lit_glint = ramp[-1]
    shd_col = ramp[2]
    shd_deep = ramp[1]

    # Left & right end outlines
    px(img, x0 - 1, y_left, out_col)
    px(img, x0 - 1, y_left + 1, out_col)
    px(img, x1 + 1, y_right, out_col)
    px(img, x1 + 1, y_right + 1, out_col)

    for x in range(x0, x1 + 1):
        yc = y_left if x <= x_step else y_right
        px(img, x, yc - 1, out_col)
        px(img, x, yc + 2, out_col)

        if x == x0 and lit_left_cap:
            # Visible 3/4 cut end face facing top-left light
            px(img, x, yc, cap_bright)
            px(img, x, yc + 1, cap_mid)
        elif x == x1:
            # Shaded opposite rod tip
            px(img, x, yc, ramp[3])
            px(img, x, yc + 1, shd_deep)
        elif x0 + 3 <= x <= x0 + 6:
            px(img, x, yc, lit_glint)
            px(img, x, yc + 1, shd_col)
        else:
            px(img, x, yc, lit_col)
            px(img, x, yc + 1, shd_col if x < x1 - 3 else shd_deep)


def draw_smiths_length_rack() -> Image.Image:
    random.seed(42)
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque ground contact shadows under rack skids and foreground rods
    rect(draw, 3, 38, 29, 41, asphalt[1])
    rect(draw, 4, 39, 28, 40, asphalt[0])
    rect(draw, 9, 41, 30, 43, asphalt[1])
    rect(draw, 2, 43, 23, 44, asphalt[1])
    rect(draw, 7, 46, 20, 47, asphalt[0])
    px(img, 7, 47, asphalt[1])
    px(img, 20, 47, asphalt[1])
    rect(draw, 21, 45, 29, 46, asphalt[0])
    px(img, 29, 46, asphalt[1])

    # 2. Back structural elements of the oak rack (3/4 top-down view)
    # Rear upright posts connecting base trough back to upper retaining collar
    rect(draw, 4, 15, 6, 26, wood[0])
    rect(draw, 5, 15, 5, 25, wood[3])
    rect(draw, 26, 15, 28, 26, wood[0])
    rect(draw, 27, 15, 27, 25, wood[2])

    # Upper collar back crossbar (top plane clearly visible)
    rect(draw, 4, 14, 28, 14, wood[0])
    rect(draw, 5, 15, 16, 15, wood[5])
    rect(draw, 17, 15, 27, 15, wood[4])
    rect(draw, 5, 16, 16, 16, wood[4])
    rect(draw, 17, 16, 27, 16, wood[3])
    rect(draw, 5, 17, 27, 17, wood[1])
    rect(draw, 5, 18, 27, 18, wood[0])

    # Lower base trough back plank & deep recessed hollow interior
    rect(draw, 4, 25, 28, 25, wood[0])
    rect(draw, 4, 26, 16, 26, wood[5])
    rect(draw, 17, 26, 28, 26, wood[4])
    rect(draw, 5, 27, 27, 27, wood[1])
    rect(draw, 6, 28, 26, 32, dwood[0])
    rect(draw, 6, 28, 26, 28, dwood[1])

    # Lower base trough receding side walls (left & right 3/4 top planes)
    rect(draw, 3, 26, 3, 33, wood[0])
    rect(draw, 4, 27, 4, 32, wood[6])
    rect(draw, 5, 27, 5, 32, wood[5])
    rect(draw, 6, 27, 6, 31, wood[0])

    rect(draw, 26, 27, 26, 31, wood[0])
    rect(draw, 27, 27, 27, 32, wood[4])
    rect(draw, 28, 27, 28, 32, wood[3])
    rect(draw, 29, 26, 29, 33, wood[0])

    # 3. Back row of thin iron rods leaning in the rack (varied lengths)
    back_rods = [
        (8, 4, "ibushi"),
        (11, 2, "kuro"),
        (14, 5, "kuro"),
        (18, 2, "ibushi"),
        (21, 3, "kuro"),
    ]
    for bx, yt, rname in back_rods:
        draw_leaning_rod(img, bx, yt, 31, rname, is_back=True)

    # 4. Upper collar receding side arms & center front-to-back wooden divider
    # Left arm top plane
    rect(draw, 3, 15, 3, 22, wood[0])
    rect(draw, 4, 15, 4, 19, cedar[5])
    rect(draw, 5, 15, 5, 19, wood[5])
    rect(draw, 6, 16, 6, 19, wood[0])

    # Right arm top plane
    rect(draw, 26, 16, 26, 19, wood[0])
    rect(draw, 27, 15, 27, 19, wood[4])
    rect(draw, 28, 15, 28, 19, wood[3])
    rect(draw, 29, 15, 29, 22, wood[0])

    # Center wooden divider bar splitting left and right bays
    rect(draw, 16, 15, 16, 19, wood[5])
    px(img, 16, 15, wood[6])
    rect(draw, 17, 15, 17, 19, wood[1])

    # 5. Front row of thin iron rods leaning in the rack (varied lengths)
    front_rods = [
        (7, 9, "steel"),
        (10, 6, "steel"),
        (13, 8, "ibushi"),
        (17, 5, "steel"),
        (20, 7, "steel"),
        (23, 10, "ibushi"),
    ]
    for bx, yt, rname in front_rods:
        draw_leaning_rod(img, bx, yt, 31, rname, is_back=False)

    # 6. Front structural elements of the oak rack (overlapping front of rods)
    # Front-left and front-right upright corner posts
    rect(draw, 3, 20, 3, 33, wood[0])
    rect(draw, 4, 21, 4, 31, wood[5])
    rect(draw, 5, 21, 5, 31, wood[4])
    rect(draw, 6, 20, 6, 31, wood[0])
    px(img, 4, 23, wood[3])
    px(img, 5, 23, wood[2])

    rect(draw, 26, 20, 26, 31, wood[0])
    rect(draw, 27, 21, 27, 31, wood[3])
    rect(draw, 28, 21, 28, 31, wood[2])
    rect(draw, 29, 20, 29, 33, wood[0])
    px(img, 27, 23, wood[2])
    px(img, 28, 23, wood[1])

    # Upper collar front retaining rail (top plane + front face + iron bolts)
    rect(draw, 6, 19, 26, 19, wood[0])
    rect(draw, 4, 20, 11, 20, cedar[5])
    rect(draw, 12, 20, 20, 20, wood[6])
    rect(draw, 21, 20, 28, 20, wood[5])

    rect(draw, 4, 21, 16, 21, wood[4])
    rect(draw, 17, 21, 28, 21, wood[3])
    rect(draw, 4, 22, 16, 22, wood[3])
    rect(draw, 17, 22, 28, 22, wood[2])
    rect(draw, 6, 23, 26, 23, wood[0])

    # Forged iron bolt heads on upper rail joints
    for bx, hi in ((5, steel[5]), (16, steel[5]), (27, steel[4])):
        px(img, bx, 21, hi)
        px(img, bx, 22, steel[1])

    # Lower base trough front oak retaining board (3/4 top lip + grained front face)
    rect(draw, 6, 31, 26, 31, wood[0])
    rect(draw, 4, 32, 11, 32, cedar[5])
    rect(draw, 12, 32, 20, 32, wood[6])
    rect(draw, 21, 32, 28, 32, wood[5])

    rect(draw, 4, 33, 17, 33, wood[5])
    rect(draw, 18, 33, 28, 33, wood[4])

    # Front board vertical face (y=34..38) with subtle plank seam & oak grain
    rect(draw, 3, 33, 3, 39, wood[0])
    rect(draw, 29, 33, 29, 39, wood[0])
    rect(draw, 4, 34, 17, 35, wood[4])
    rect(draw, 18, 34, 28, 35, wood[3])
    # Horizontal plank join & wood grain texture
    rect(draw, 7, 36, 19, 36, wood[2])
    rect(draw, 20, 36, 25, 36, wood[1])
    rect(draw, 7, 37, 16, 37, wood[4])
    rect(draw, 17, 37, 25, 37, wood[3])
    px(img, 11, 35, wood[3])
    px(img, 12, 35, wood[3])
    px(img, 21, 34, wood[2])
    px(img, 22, 34, wood[2])
    rect(draw, 7, 38, 17, 38, wood[2])
    rect(draw, 18, 38, 25, 38, wood[1])

    # Heavy oak skid feet & base bottom outline
    rect(draw, 3, 39, 29, 39, wood[0])
    rect(draw, 5, 39, 7, 39, wood[2])
    px(img, 7, 39, wood[1])
    rect(draw, 4, 40, 8, 40, wood[0])

    rect(draw, 25, 39, 27, 39, wood[1])
    rect(draw, 24, 40, 28, 40, wood[0])

    # Iron corner reinforcement straps on front corners of the base trough
    # Left iron strap
    rect(draw, 4, 32, 5, 38, steel[0])
    px(img, 4, 32, steel[5])
    px(img, 5, 32, steel[4])
    px(img, 4, 33, steel[4])
    rect(draw, 4, 34, 4, 37, steel[3])
    px(img, 4, 35, steel[6])  # rivet highlight
    px(img, 4, 36, steel[1])

    # Right iron strap
    rect(draw, 27, 32, 28, 38, steel[0])
    px(img, 27, 32, steel[4])
    px(img, 28, 32, steel[3])
    px(img, 28, 33, steel[3])
    rect(draw, 28, 34, 28, 37, steel[2])
    px(img, 28, 35, steel[4])  # rivet highlight
    px(img, 28, 36, steel[1])

    # 7. Three loose thin iron rods lying on the ground in front of the rack
    # Back-right ground rod (21 px long)
    draw_ground_rod(img, 10, 30, 39, 40, 20, "ibushi", lit_left_cap=True)
    # Middle-left ground rod (21 px long, angled slightly opposite)
    draw_ground_rod(img, 2, 22, 41, 40, 12, "steel", lit_left_cap=True)
    # Frontmost ground rod (22 px long)
    draw_ground_rod(img, 7, 28, 44, 43, 19, "kuro", lit_left_cap=True)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-smiths-length-rack"
    sprite = draw_smiths_length_rack()
    validate_sprite(sprite, (32, 48))

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()