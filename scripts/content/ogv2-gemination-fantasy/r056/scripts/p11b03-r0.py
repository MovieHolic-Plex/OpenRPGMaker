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


def hex_to_rgba(hex_color, alpha=255):
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def build_allowed_rgb():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            c = hex_to_rgba(h)
            allowed.add((c[0], c[1], c[2]))
    return allowed


def validate_sprite(img, expected_size, allowed_rgb):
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
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def hspan(draw, x0, x1, y, color):
    draw.rectangle([x0, y, x1, y], fill=color)


def draw_split_river_cobble():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Smooth grey river-stone exterior shades (steel ramp)
    ext_out = hex_to_rgba(PALETTE["steel"][0])   # #1c1c2c darkest outline
    ext_sh1 = hex_to_rgba(PALETTE["steel"][1])   # #30303f deep underside shadow
    ext_sh2 = hex_to_rgba(PALETTE["steel"][2])   # #484a58 lower/right front shadow
    ext_mid = hex_to_rgba(PALETTE["steel"][3])   # #646874 main water-worn grey body
    ext_lit = hex_to_rgba(PALETTE["steel"][4])   # #848a92 upper-left lit dome
    ext_hi = hex_to_rgba(PALETTE["steel"][5])    # #a8aeb0 smooth river sheen

    # Pale cleaved inner stone shades (ibushi + white ramps)
    in_out = hex_to_rgba(PALETTE["ibushi"][0])   # #1f1c2e inner stone ramp outline
    in_edge = hex_to_rgba(PALETTE["white"][2])   # #b4b0be base edge near cleft
    in_sh = hex_to_rgba(PALETTE["ibushi"][6])    # #bdbcb6 shaded pale stone plane
    in_mid = hex_to_rgba(PALETTE["white"][3])    # #d0ccd4 mid-light pale stone
    in_lit = hex_to_rgba(PALETTE["ibushi"][7])   # #dcd9cc lit flat split plane
    in_brt = hex_to_rgba(PALETTE["white"][4])    # #e4e0e2 bright flat split plane
    in_rim = hex_to_rgba(PALETTE["white"][5])    # #f2eeea crisp fracture rim

    # Mineral speckles on split inner faces
    sp_dark = hex_to_rgba(PALETTE["concrete"][2])  # #706a80 slate mineral grain
    sp_mid = hex_to_rgba(PALETTE["white"][1])      # #9490a4 soft feldspar grain
    sp_glint = hex_to_rgba(PALETTE["white"][6])    # #fcfaf4 bright quartz fleck

    # Ground contact shadow & deep diagonal cleft occlusion
    cleft_dark = hex_to_rgba(PALETTE["kuro"][0])      # #14121f deep gap shadow
    ground_sh = hex_to_rgba(PALETTE["asphalt"][1])    # #2a2838 soft contact shadow

    # 1. Soft ground contact shadows and dark diagonal cleft floor
    draw.point([(2, 10), (3, 11), (12, 12), (30, 9), (29, 10), (28, 11), (27, 12)], fill=ground_sh)
    hspan(draw, 4, 5, 12, ground_sh)
    hspan(draw, 6, 9, 13, ground_sh)
    hspan(draw, 25, 26, 13, ground_sh)
    hspan(draw, 14, 24, 14, ground_sh)

    for y, (x0, x1) in [
        (4, (15, 16)),
        (5, (14, 15)),
        (6, (14, 15)),
        (7, (13, 14)),
        (8, (13, 14)),
        (9, (12, 13)),
        (10, (12, 13)),
        (11, (12, 12)),
    ]:
        hspan(draw, x0, x1, y, cleft_dark)

    # 2. Left half: smooth rounded grey river-stone dome & shaded front-left base
    hspan(draw, 7, 13, 1, ext_out)

    hspan(draw, 5, 6, 2, ext_out)
    hspan(draw, 7, 8, 2, ext_lit)
    hspan(draw, 9, 11, 2, ext_hi)
    draw.point((12, 2), fill=ext_lit)
    draw.point((13, 2), fill=ext_mid)
    hspan(draw, 14, 15, 2, ext_out)

    hspan(draw, 3, 4, 3, ext_out)
    hspan(draw, 5, 6, 3, ext_lit)
    hspan(draw, 7, 10, 3, ext_hi)
    draw.point((11, 3), fill=ext_lit)
    draw.point((12, 3), fill=ext_mid)

    draw.point((2, 4), fill=ext_out)
    draw.point((3, 4), fill=ext_mid)
    hspan(draw, 4, 5, 4, ext_lit)
    hspan(draw, 6, 8, 4, ext_hi)
    draw.point((9, 4), fill=ext_lit)
    draw.point((10, 4), fill=ext_mid)

    draw.point((1, 5), fill=ext_out)
    hspan(draw, 2, 3, 5, ext_mid)
    hspan(draw, 4, 5, 5, ext_lit)
    draw.point((6, 5), fill=ext_hi)
    hspan(draw, 7, 8, 5, ext_lit)
    draw.point((9, 5), fill=ext_mid)

    draw.point((1, 6), fill=ext_out)
    hspan(draw, 2, 3, 6, ext_mid)
    hspan(draw, 4, 6, 6, ext_lit)
    hspan(draw, 7, 8, 6, ext_mid)

    draw.point((1, 7), fill=ext_out)
    draw.point((2, 7), fill=ext_sh2)
    hspan(draw, 3, 6, 7, ext_mid)
    draw.point((7, 7), fill=ext_sh2)

    draw.point((1, 8), fill=ext_out)
    hspan(draw, 2, 3, 8, ext_sh2)
    hspan(draw, 4, 5, 8, ext_mid)
    hspan(draw, 6, 7, 8, ext_sh2)

    draw.point((2, 9), fill=ext_out)
    draw.point((3, 9), fill=ext_sh1)
    hspan(draw, 4, 7, 9, ext_sh2)

    draw.point((3, 10), fill=ext_out)
    hspan(draw, 4, 5, 10, ext_sh1)
    hspan(draw, 6, 7, 10, ext_sh2)
    draw.point((8, 10), fill=ext_sh1)

    hspan(draw, 4, 5, 11, ext_out)
    hspan(draw, 6, 8, 11, ext_sh1)

    hspan(draw, 6, 10, 12, ext_out)

    # 3. Left half: steep cleanly cleaved flat pale inner face
    draw.point((13, 3), fill=in_rim)
    draw.point((14, 3), fill=in_mid)
    draw.point((15, 3), fill=in_out)

    draw.point((11, 4), fill=in_rim)
    draw.point((12, 4), fill=in_mid)
    draw.point((13, 4), fill=in_sh)
    draw.point((14, 4), fill=in_edge)

    draw.point((10, 5), fill=in_rim)
    draw.point((11, 5), fill=in_mid)
    draw.point((12, 5), fill=in_sh)
    draw.point((13, 5), fill=in_edge)

    draw.point((9, 6), fill=in_brt)
    hspan(draw, 10, 11, 6, in_mid)
    draw.point((12, 6), fill=in_sh)
    draw.point((13, 6), fill=in_edge)

    draw.point((8, 7), fill=in_brt)
    draw.point((9, 7), fill=in_mid)
    hspan(draw, 10, 11, 7, in_sh)
    draw.point((12, 7), fill=in_edge)

    draw.point((8, 8), fill=in_brt)
    hspan(draw, 9, 10, 8, in_mid)
    draw.point((11, 8), fill=in_sh)
    draw.point((12, 8), fill=in_edge)

    draw.point((8, 9), fill=in_mid)
    hspan(draw, 9, 10, 9, in_sh)
    draw.point((11, 9), fill=in_edge)

    draw.point((9, 10), fill=in_mid)
    draw.point((10, 10), fill=in_sh)
    draw.point((11, 10), fill=in_edge)

    draw.point((9, 11), fill=in_sh)
    draw.point((10, 11), fill=in_edge)
    draw.point((11, 11), fill=in_out)

    # 4. Right half: smooth grey river-stone rounded side & front belly
    hspan(draw, 21, 24, 2, ext_out)

    hspan(draw, 22, 23, 3, ext_lit)
    draw.point((24, 3), fill=ext_mid)
    hspan(draw, 25, 26, 3, ext_out)

    draw.point((23, 4), fill=ext_lit)
    draw.point((24, 4), fill=ext_hi)
    draw.point((25, 4), fill=ext_lit)
    draw.point((26, 4), fill=ext_mid)
    hspan(draw, 27, 28, 4, ext_out)

    draw.point((16, 5), fill=ext_sh1)
    hspan(draw, 24, 25, 5, ext_lit)
    hspan(draw, 26, 27, 5, ext_mid)
    draw.point((28, 5), fill=ext_sh2)
    draw.point((29, 5), fill=ext_out)

    hspan(draw, 24, 26, 6, ext_mid)
    hspan(draw, 27, 28, 6, ext_sh2)
    draw.point((29, 6), fill=ext_sh1)
    draw.point((30, 6), fill=ext_out)

    draw.point((15, 7), fill=ext_sh1)
    hspan(draw, 24, 25, 7, ext_mid)
    hspan(draw, 26, 28, 7, ext_sh2)
    draw.point((29, 7), fill=ext_sh1)
    draw.point((30, 7), fill=ext_out)

    hspan(draw, 23, 24, 8, ext_mid)
    hspan(draw, 25, 27, 8, ext_sh2)
    hspan(draw, 28, 29, 8, ext_sh1)
    draw.point((30, 8), fill=ext_out)

    draw.point((14, 9), fill=ext_sh1)
    draw.point((22, 9), fill=ext_mid)
    hspan(draw, 23, 25, 9, ext_sh2)
    hspan(draw, 26, 28, 9, ext_sh1)
    draw.point((29, 9), fill=ext_out)

    draw.point((20, 10), fill=ext_mid)
    hspan(draw, 21, 24, 10, ext_sh2)
    hspan(draw, 25, 27, 10, ext_sh1)
    draw.point((28, 10), fill=ext_out)

    draw.point((13, 11), fill=ext_sh1)
    hspan(draw, 17, 20, 11, ext_sh2)
    hspan(draw, 21, 26, 11, ext_sh1)
    draw.point((27, 11), fill=ext_out)

    draw.point((13, 12), fill=ext_out)
    hspan(draw, 14, 16, 12, ext_sh2)
    hspan(draw, 17, 24, 12, ext_sh1)
    hspan(draw, 25, 26, 12, ext_out)

    hspan(draw, 13, 24, 13, ext_out)

    # 5. Right half: matching tilted flat D-shaped pale inner split face
    hspan(draw, 18, 20, 2, in_out)

    draw.point((17, 3), fill=in_out)
    hspan(draw, 18, 19, 3, in_rim)
    draw.point((20, 3), fill=in_brt)
    draw.point((21, 3), fill=in_lit)

    draw.point((17, 4), fill=in_rim)
    hspan(draw, 18, 20, 4, in_brt)
    draw.point((21, 4), fill=in_lit)
    draw.point((22, 4), fill=in_mid)

    draw.point((17, 5), fill=in_rim)
    hspan(draw, 18, 19, 5, in_brt)
    draw.point((20, 5), fill=in_lit)
    hspan(draw, 21, 22, 5, in_mid)
    draw.point((23, 5), fill=in_sh)

    draw.point((16, 6), fill=in_rim)
    hspan(draw, 17, 19, 6, in_brt)
    hspan(draw, 20, 21, 6, in_lit)
    draw.point((22, 6), fill=in_mid)
    draw.point((23, 6), fill=in_sh)

    hspan(draw, 16, 17, 7, in_brt)
    hspan(draw, 18, 21, 7, in_lit)
    draw.point((22, 7), fill=in_mid)
    draw.point((23, 7), fill=in_sh)

    draw.point((15, 8), fill=in_brt)
    hspan(draw, 16, 18, 8, in_lit)
    hspan(draw, 19, 21, 8, in_mid)
    draw.point((22, 8), fill=in_sh)

    draw.point((15, 9), fill=in_brt)
    draw.point((16, 9), fill=in_lit)
    hspan(draw, 17, 20, 9, in_mid)
    draw.point((21, 9), fill=in_sh)

    hspan(draw, 14, 15, 10, in_lit)
    hspan(draw, 16, 17, 10, in_mid)
    hspan(draw, 18, 19, 10, in_sh)

    draw.point((14, 11), fill=in_lit)
    draw.point((15, 11), fill=in_mid)
    draw.point((16, 11), fill=in_sh)

    # 6. Mineral speckles across both pale cleaved inner faces
    draw.point([(11, 5), (9, 8), (21, 5), (17, 8), (19, 9)], fill=sp_dark)
    draw.point([(11, 7), (10, 9), (18, 6), (21, 8), (15, 10)], fill=sp_mid)
    draw.point([(10, 6), (19, 4), (20, 7)], fill=sp_glint)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite_id = "fa-split-river-cobble"
    img = draw_split_river_cobble()
    validate_sprite(img, (32, 16), allowed_rgb)

    out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
    img.save(str(out_path), format="PNG")


if __name__ == "__main__":
    main()