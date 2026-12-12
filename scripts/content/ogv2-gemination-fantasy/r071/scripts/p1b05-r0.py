import os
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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def hspan(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y, x1, y], fill=color)


def draw_ladle_spout_basin() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    st = PAL["steel"]
    ku = PAL["kuro"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the flattened base (shifted slightly right for top-left light)
    px[5, 13] = asph[1]
    px[26, 13] = asph[0]
    px[27, 13] = asph[1]

    hspan(draw, 6, 7, 14, asph[1])
    px[8, 14] = asph[0]
    hspan(draw, 23, 24, 14, asph[0])
    hspan(draw, 25, 26, 14, asph[1])

    hspan(draw, 8, 9, 15, asph[1])
    hspan(draw, 10, 22, 15, asph[0])
    hspan(draw, 23, 24, 15, asph[1])

    # 2. Flattened pewter base (y = 12..14)
    px[6, 12] = st[0]
    px[7, 12] = st[4]
    hspan(draw, 8, 10, 12, st[5])
    hspan(draw, 11, 12, 12, st[4])
    px[13, 12] = st[3]
    px[14, 12] = st[4]
    hspan(draw, 15, 17, 12, st[3])
    hspan(draw, 18, 21, 12, st[2])
    hspan(draw, 22, 24, 12, st[1])
    px[25, 12] = st[0]

    hspan(draw, 6, 8, 13, st[0])
    hspan(draw, 9, 11, 13, st[3])
    hspan(draw, 12, 15, 13, st[2])
    hspan(draw, 16, 22, 13, st[1])
    hspan(draw, 23, 25, 13, st[0])

    hspan(draw, 9, 22, 14, st[0])

    # 3. Shallow pewter basin waist & exterior curved belly (y = 8..11)
    # y = 11: waist taper with cast shadow under front pouring lip
    px[7, 11] = st[0]
    px[8, 11] = st[2]
    hspan(draw, 9, 10, 11, st[3])
    hspan(draw, 11, 12, 11, st[2])
    hspan(draw, 13, 19, 11, st[1])
    px[20, 11] = st[2]
    hspan(draw, 21, 23, 11, st[1])
    px[24, 11] = st[0]

    # y = 10: lower belly & thick pewter chin of front pouring lip
    px[6, 10] = st[0]
    px[7, 10] = st[3]
    px[8, 10] = st[4]
    px[9, 10] = st[5]
    px[10, 10] = st[4]
    px[11, 10] = st[3]
    px[12, 10] = st[1]
    px[13, 10] = st[4]
    px[14, 10] = st[5]
    px[15, 10] = st[4]
    px[16, 10] = st[3]
    hspan(draw, 17, 18, 10, st[2])
    px[19, 10] = st[1]
    hspan(draw, 20, 21, 10, st[2])
    hspan(draw, 22, 24, 10, st[1])
    px[25, 10] = st[0]

    # y = 9: mid belly sheen & wide front pouring lip lowered rim
    px[5, 9] = st[0]
    px[6, 9] = st[4]
    px[7, 9] = st[5]
    px[8, 9] = st[6]
    px[9, 9] = st[5]
    px[10, 9] = st[3]
    px[11, 9] = st[2]
    px[12, 9] = st[5]
    px[13, 9] = st[6]
    px[14, 9] = st[5]
    hspan(draw, 15, 17, 9, st[4])
    hspan(draw, 18, 19, 9, st[3])
    px[20, 9] = st[1]
    px[21, 9] = st[2]
    px[22, 9] = st[3]
    px[23, 9] = st[2]
    hspan(draw, 24, 25, 9, st[1])
    px[26, 9] = st[0]

    # y = 8: upper bowl wall, overhanging side-lip bottom outlines, and front pouring trough
    hspan(draw, 4, 5, 8, st[0])
    px[6, 8] = st[4]
    hspan(draw, 7, 8, 8, st[5])
    px[9, 8] = st[4]
    px[10, 8] = st[3]
    px[11, 8] = st[5]
    px[12, 8] = st[6]
    px[13, 8] = st[2]
    px[14, 8] = st[1]
    hspan(draw, 15, 16, 8, ku[1])
    px[17, 8] = st[2]
    px[18, 8] = st[3]
    px[19, 8] = st[4]
    hspan(draw, 20, 22, 8, st[3])
    hspan(draw, 23, 24, 8, st[2])
    px[25, 8] = st[1]
    hspan(draw, 26, 27, 8, st[0])

    # 4. Oval top plane pinched into three wide pouring lips around the dark open center (y = 1..7)
    # y = 7: front-left & front-right pinched oval rims, side-lip bevels, and front channel mouth
    px[3, 7] = st[0]
    px[4, 7] = st[3]
    px[5, 7] = st[4]
    px[6, 7] = st[3]
    px[7, 7] = st[5]
    hspan(draw, 8, 9, 7, st[6])
    px[10, 7] = st[5]
    px[11, 7] = st[4]
    px[12, 7] = st[5]
    px[13, 7] = ku[1]
    hspan(draw, 14, 17, 7, ku[0])
    px[18, 7] = ku[2]
    px[19, 7] = st[4]
    px[20, 7] = st[3]
    hspan(draw, 21, 23, 7, st[4])
    px[24, 7] = st[3]
    hspan(draw, 25, 26, 7, st[2])
    px[27, 7] = st[1]
    px[28, 7] = st[0]

    # y = 6: lower rims of left & right wide pouring lips framing the dark open center
    px[2, 6] = st[0]
    px[3, 6] = st[5]
    px[4, 6] = st[6]
    px[5, 6] = st[5]
    px[6, 6] = st[4]
    px[7, 6] = ku[1]
    hspan(draw, 8, 22, 6, ku[0])
    px[23, 6] = ku[1]
    px[24, 6] = ku[2]
    px[25, 6] = st[3]
    hspan(draw, 26, 27, 6, st[4])
    px[28, 6] = st[3]
    px[29, 6] = st[0]

    # y = 5: wide dark open center merging continuously into left & right pouring troughs
    px[1, 5] = st[0]
    px[2, 5] = st[4]
    px[3, 5] = st[5]
    px[4, 5] = ku[1]
    hspan(draw, 5, 24, 5, ku[0])
    px[25, 5] = ku[1]
    hspan(draw, 26, 27, 5, ku[2])
    px[28, 5] = st[4]
    px[29, 5] = st[3]
    px[30, 5] = st[0]

    # y = 4: left & right lowered pouring edges/troughs and shaded inner back basin wall
    px[1, 4] = st[0]
    px[2, 4] = st[5]
    hspan(draw, 3, 4, 4, ku[1])
    hspan(draw, 5, 8, 4, ku[0])
    hspan(draw, 9, 15, 4, st[1])
    hspan(draw, 16, 22, 4, st[2])
    px[23, 4] = ku[1]
    hspan(draw, 24, 25, 4, ku[0])
    px[26, 4] = ku[1]
    hspan(draw, 27, 28, 4, ku[2])
    px[29, 4] = st[3]
    px[30, 4] = st[0]

    # y = 3: pinched back rim top surface & concave inner walls of left and right wide pouring lips
    px[1, 3] = st[0]
    px[2, 3] = st[5]
    px[3, 3] = st[6]
    px[4, 3] = st[2]
    hspan(draw, 5, 7, 3, st[1])
    px[8, 3] = st[2]
    px[9, 3] = st[4]
    hspan(draw, 10, 11, 3, st[5])
    px[12, 3] = st[6]
    hspan(draw, 13, 14, 3, st[5])
    hspan(draw, 15, 17, 3, st[4])
    hspan(draw, 18, 20, 3, st[3])
    px[21, 3] = st[2]
    px[22, 3] = st[3]
    hspan(draw, 23, 24, 3, st[2])
    hspan(draw, 25, 26, 3, st[3])
    px[27, 3] = st[2]
    px[28, 3] = st[4]
    px[29, 3] = st[3]
    px[30, 3] = st[0]

    # y = 2: upper rims of left & right pouring lips flanking the inward-pinched back outline
    hspan(draw, 2, 3, 2, st[0])
    px[4, 2] = st[5]
    hspan(draw, 5, 6, 2, st[6])
    hspan(draw, 7, 8, 2, st[5])
    px[9, 2] = st[4]
    hspan(draw, 10, 21, 2, st[0])
    hspan(draw, 22, 24, 2, st[4])
    hspan(draw, 25, 26, 2, st[3])
    px[27, 2] = st[2]
    hspan(draw, 28, 29, 2, st[0])

    # y = 1: top outlines of the left-back and right-back wide pouring lips
    hspan(draw, 4, 9, 1, st[0])
    hspan(draw, 22, 27, 1, st[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-ladle-spout-basin": (draw_ladle_spout_basin(), (32, 16)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()