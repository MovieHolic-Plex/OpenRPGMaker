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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    valid_rgb: set[tuple[int, int, int]] = set()
    for name, shades in PALETTE.items():
        rgba_list = [hex_to_rgba(s) for s in shades]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            valid_rgb.add((r, g, b))
    return ramps, valid_rgb


def draw_single_plate(
    draw: ImageDraw.ImageDraw,
    px,
    ramps: dict[str, list[tuple[int, int, int, int]]],
    x0: int,
    width: int,
    y_top: int,
    edge_material: str,
    is_top: bool,
) -> None:
    steel = ramps["steel"]
    cha = ramps["cha"]
    kuro = ramps["kuro"]

    x1 = x0 + width - 1
    y_bevel = y_top + 6
    y_front = y_top + 7
    y_bot = y_top + 8

    # Top plane base fill + outline in darkest steel shade
    draw.rectangle([x0, y_top, x1, y_bevel], fill=steel[4], outline=steel[0])

    # Shade interior top face with smooth top-left directional lighting
    for y in range(y_top + 1, y_bevel):
        dy = y - (y_top + 1)
        for x in range(x0 + 1, x1):
            dx = x - (x0 + 1)
            score = dx + dy * 3
            if is_top:
                if score <= 8:
                    px[x, y] = steel[5]
                elif score <= 21:
                    px[x, y] = steel[4]
                else:
                    px[x, y] = steel[3]
            else:
                # Lower plates get slightly subtler light on exposed outer shoulders
                if dx <= 3:
                    px[x, y] = steel[5] if dy <= 1 else steel[4]
                elif dx >= width - 4:
                    px[x, y] = steel[3]
                else:
                    px[x, y] = steel[4]

    if is_top:
        # Crisp top-left specular edge highlight on the top iron plate
        for x in range(x0 + 1, x0 + 8):
            px[x, y_top + 1] = steel[6]
        for y in range(y_top + 1, y_top + 4):
            px[x0 + 1, y] = steel[6]
        # Subtle diagonal brushed-metal glint near top-left
        px[x0 + 4, y_top + 2] = steel[6]
        px[x0 + 5, y_top + 2] = steel[6]

    # Front horizontal bevel separating top plane from vertical front edge
    for x in range(x0 + 1, x1):
        dx = x - (x0 + 1)
        if is_top:
            if dx <= 6:
                px[x, y_bevel] = steel[6]
            elif dx <= 15:
                px[x, y_bevel] = steel[5]
            elif dx <= 19:
                px[x, y_bevel] = steel[4]
            else:
                px[x, y_bevel] = steel[3]
        else:
            if dx <= 5:
                px[x, y_bevel] = steel[5]
            elif dx <= 16:
                px[x, y_bevel] = steel[4]
            else:
                px[x, y_bevel] = steel[3]

    # Stepped front face (2px thick: 1px lit edge + 1px dark bottom seam/outline)
    if edge_material == "copper":
        px[x0, y_front] = cha[0]
        px[x1, y_front] = cha[0]
        for x in range(x0 + 1, x1):
            dx = x - (x0 + 1)
            if dx <= 2:
                px[x, y_front] = cha[6]
            elif dx <= 7:
                px[x, y_front] = cha[5]
            elif dx <= 13:
                px[x, y_front] = cha[4]
            elif dx <= 18:
                px[x, y_front] = cha[3]
            else:
                px[x, y_front] = cha[2]
        draw.line([x0, y_bot, x1, y_bot], fill=cha[0])
    else:
        px[x0, y_front] = kuro[0]
        px[x1, y_front] = kuro[0]
        for x in range(x0 + 1, x1):
            dx = x - (x0 + 1)
            if dx <= 2:
                px[x, y_front] = kuro[5]
            elif dx <= 7:
                px[x, y_front] = kuro[4]
            elif dx <= 13:
                px[x, y_front] = kuro[3]
            elif dx <= 18:
                px[x, y_front] = kuro[2]
            else:
                px[x, y_front] = kuro[1]
        draw.line([x0, y_bot, x1, y_bot], fill=kuro[0])


def draw_dwarven_plate_stack(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    steel = ramps["steel"]
    kuro = ramps["kuro"]
    asphalt = ramps["asphalt"]

    # Ground contact shadow beneath bottom plate (x=7..29, y=14), shifted slightly down-right
    for x in range(9, 29):
        px[x, 15] = asphalt[0]
    px[7, 15] = asphalt[1]
    px[8, 15] = asphalt[1]
    px[29, 15] = asphalt[1]
    px[30, 15] = asphalt[1]
    px[30, 14] = asphalt[1]

    # 4 identical flat square iron plates (23px wide, 7px foreshortened top plane + 2px front thickness)
    # Drawn bottom-to-top with neat slight horizontal offsets and alternating charcoal/copper stepped edges
    plate_width = 23
    plates = [
        # (x0, y_top, edge_material, is_top)
        (7, 6, "charcoal", False),  # Plate 1 (bottom): x=7..29, y=6..14
        (4, 4, "copper", False),    # Plate 2 (2nd):    x=4..26, y=4..12
        (2, 2, "charcoal", False),  # Plate 3 (3rd):    x=2..24, y=2..10
        (5, 0, "copper", True),     # Plate 4 (top):    x=5..27, y=0..8
    ]

    for x0, y_top, edge_mat, is_top in plates:
        draw_single_plate(draw, px, ramps, x0, plate_width, y_top, edge_mat, is_top)

    # Ambient-occlusion / cast shadows where upper plates overlap lower exposed top planes
    # 1) P4 (left wall at x=5, y=0..8) creases P3's exposed left top strip (x=4, y=3..8)
    for y in range(3, 8):
        px[4, y] = steel[3] if y <= 5 else steel[2]
    px[4, 8] = steel[4]

    # 2) P4 (right wall at x=27, y=0..8) casts right-side shadow onto P1's exposed top strip (x=28, y=7..8)
    px[28, 7] = steel[2]
    px[28, 8] = steel[2]

    # 3) P3 (right wall at x=24, y=9..10) casts shadow onto P2's exposed top corner (x=25, y=9..10)
    px[25, 9] = steel[2]
    px[25, 10] = steel[4]

    # 4) P2 (right wall at x=26, y=9..12) casts shadow onto P1's exposed right top shelf (x=27..28, y=9..12)
    for y in range(9, 12):
        px[27, y] = steel[2]
        px[28, y] = steel[3]
    px[27, 12] = steel[3]
    px[28, 12] = steel[4]

    # One clean foreshortened round hole (bore) centered in the lit top plate (center x=16, y=3)
    # Upper cut rim (y=2, x=14..18)
    for x in range(14, 19):
        px[x, 2] = steel[0]

    # Middle row of round hole (y=3, x=13..19): dark void + right inner bore thickness
    px[13, 3] = steel[0]
    for x in range(14, 18):
        px[x, 3] = kuro[0]
    px[18, 3] = steel[1]
    px[19, 3] = steel[0]

    # Lower row of round hole (y=4, x=14..18) + bottom-right outer rim highlight catching top-left light
    px[13, 4] = steel[4]
    px[14, 4] = kuro[0]
    px[15, 4] = kuro[0]
    px[16, 4] = steel[0]
    px[17, 4] = steel[0]
    px[18, 4] = steel[0]
    px[19, 4] = steel[6]

    for x in range(15, 19):
        px[x, 5] = steel[6]

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], valid_rgb: set[tuple[int, int, int]]) -> None:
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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in valid_rgb:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette")


def main() -> None:
    random.seed(0)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    ramps, valid_rgb = build_ramps()

    sprite_id = "fa-dwarven-plate-stack"
    img = draw_dwarven_plate_stack(ramps)
    validate_sprite(img, (32, 16), valid_rgb)

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()