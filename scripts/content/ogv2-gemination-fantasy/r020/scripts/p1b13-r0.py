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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for ramp in RAMPS.values() for rgba in ramp}


def hspan(draw: ImageDraw.ImageDraw, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    if x0 <= x1:
        draw.rectangle([x0, y, x1, y], fill=color)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    img.putpixel((x, y), color)


def draw_sun_prism() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    glass = RAMPS["glass"]
    white = RAMPS["white"]
    coolwhite = RAMPS["coolwhite"]
    yellow = RAMPS["yellow"]
    orange = RAMPS["orange"]
    red = RAMPS["red"]
    pink = RAMPS["pink"]
    pavement = RAMPS["pavement"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow beneath the flat prism base and receding right end
    px(img, 2, 14, pavement[1])
    hspan(draw, 14, 3, 5, pavement[0])
    hspan(draw, 14, 6, 20, asphalt[0])
    hspan(draw, 14, 21, 22, pavement[0])
    px(img, 23, 14, pavement[1])

    px(img, 24, 13, asphalt[0])
    px(img, 25, 13, pavement[1])
    px(img, 26, 12, pavement[0])
    px(img, 27, 12, pavement[1])
    px(img, 28, 11, pavement[0])
    px(img, 29, 11, pavement[1])
    px(img, 30, 10, pavement[1])

    # 2. Top outline above the white prism ridge (y = 1)
    hspan(draw, 1, 7, 14, coolwhite[0])
    hspan(draw, 1, 15, 21, glass[2])
    hspan(draw, 1, 22, 26, glass[1])

    # 3. White top ridge along the prism crest (y = 2..3) + upper right triangle tip
    # Row y = 2
    px(img, 6, 2, coolwhite[0])
    hspan(draw, 2, 7, 17, white[6])
    hspan(draw, 2, 18, 22, white[5])
    hspan(draw, 2, 23, 24, coolwhite[5])
    px(img, 25, 2, coolwhite[4])
    px(img, 26, 2, glass[4])
    px(img, 27, 2, glass[1])

    # Row y = 3
    px(img, 6, 3, glass[2])
    px(img, 7, 3, white[6])
    hspan(draw, 3, 8, 15, white[5])
    hspan(draw, 3, 16, 20, coolwhite[5])
    hspan(draw, 3, 21, 24, coolwhite[3])
    px(img, 25, 3, glass[5])
    px(img, 26, 3, glass[3])
    px(img, 27, 3, glass[1])

    # 4. Near sloped glass face: Band 1 - Sunset Golden Yellow (y = 4..6)
    # Row y = 4
    px(img, 5, 4, glass[1])
    px(img, 6, 4, glass[6])
    hspan(draw, 4, 7, 13, yellow[5])
    hspan(draw, 4, 14, 19, yellow[4])
    hspan(draw, 4, 20, 23, yellow[3])
    hspan(draw, 4, 11, 12, white[6])  # diagonal glass specular sheen
    px(img, 16, 4, yellow[5])         # secondary glass sheen
    px(img, 24, 4, glass[5])          # front-right prism ridge
    px(img, 25, 4, glass[4])
    px(img, 26, 4, glass[3])
    px(img, 27, 4, glass[2])
    px(img, 28, 4, glass[0])

    # Row y = 5
    px(img, 5, 5, glass[1])
    px(img, 6, 5, glass[6])
    hspan(draw, 5, 7, 12, yellow[4])
    hspan(draw, 5, 13, 18, yellow[3])
    hspan(draw, 5, 19, 23, yellow[2])
    px(img, 10, 5, white[6])
    px(img, 11, 5, yellow[5])
    px(img, 15, 5, yellow[4])
    px(img, 24, 5, glass[4])
    px(img, 25, 5, glass[3])
    px(img, 26, 5, glass[3])
    px(img, 27, 5, glass[2])
    px(img, 28, 5, glass[0])

    # Row y = 6
    px(img, 4, 6, glass[1])
    px(img, 5, 6, glass[5])
    hspan(draw, 6, 6, 10, yellow[4])
    hspan(draw, 6, 11, 16, yellow[3])
    hspan(draw, 6, 17, 20, yellow[2])
    hspan(draw, 6, 21, 22, yellow[1])
    hspan(draw, 6, 9, 10, yellow[5])
    px(img, 14, 6, yellow[4])
    px(img, 23, 6, glass[4])
    px(img, 24, 6, glass[3])
    px(img, 25, 6, glass[4])
    hspan(draw, 6, 26, 27, glass[2])
    px(img, 28, 6, glass[1])
    px(img, 29, 6, glass[0])

    # 5. Near sloped glass face: Band 2 - Sunset Warm Orange (y = 7..9)
    # Row y = 7
    px(img, 4, 7, glass[1])
    px(img, 5, 7, glass[5])
    hspan(draw, 7, 6, 10, orange[5])
    hspan(draw, 7, 11, 16, orange[4])
    hspan(draw, 7, 17, 20, orange[3])
    hspan(draw, 7, 21, 22, orange[2])
    px(img, 9, 7, white[5])
    px(img, 10, 7, orange[5])
    px(img, 14, 7, orange[5])
    px(img, 23, 7, glass[3])
    px(img, 24, 7, orange[1])         # warm internal refraction inside shaded glass end
    hspan(draw, 7, 25, 26, glass[3])
    px(img, 27, 7, glass[2])
    px(img, 28, 7, glass[1])
    px(img, 29, 7, glass[0])

    # Row y = 8
    px(img, 3, 8, glass[0])
    px(img, 4, 8, glass[5])
    hspan(draw, 8, 5, 10, orange[4])
    hspan(draw, 8, 11, 16, orange[3])
    hspan(draw, 8, 17, 19, orange[2])
    hspan(draw, 8, 20, 21, orange[1])
    hspan(draw, 8, 8, 9, orange[5])
    px(img, 13, 8, orange[4])
    px(img, 22, 8, glass[3])
    px(img, 23, 8, orange[1])
    hspan(draw, 8, 24, 25, glass[4])  # internal refracted back-edge line
    hspan(draw, 8, 26, 27, glass[3])
    hspan(draw, 8, 28, 29, glass[2])
    px(img, 30, 8, glass[0])

    # Row y = 9
    px(img, 3, 9, glass[0])
    px(img, 4, 9, glass[4])
    hspan(draw, 9, 5, 9, orange[3])
    hspan(draw, 9, 10, 15, orange[2])
    hspan(draw, 9, 16, 21, orange[1])
    hspan(draw, 9, 7, 8, orange[4])
    px(img, 12, 9, orange[3])
    px(img, 22, 9, glass[2])
    hspan(draw, 9, 23, 26, glass[2])
    hspan(draw, 9, 27, 29, glass[1])
    px(img, 30, 9, glass[0])

    # 6. Near sloped glass face: Band 3 - Sunset Crimson & Rose (y = 10..12)
    # Row y = 10
    px(img, 2, 10, glass[0])
    px(img, 3, 10, glass[4])
    hspan(draw, 10, 4, 8, red[5])
    hspan(draw, 10, 9, 13, red[4])
    hspan(draw, 10, 14, 17, red[3])
    hspan(draw, 10, 18, 20, red[2])
    px(img, 7, 10, pink[5])
    px(img, 8, 10, red[5])
    px(img, 12, 10, red[5])
    px(img, 21, 10, glass[2])
    px(img, 22, 10, pink[1])          # subtle refracted crimson glow inside glass end
    hspan(draw, 10, 23, 24, glass[2])
    hspan(draw, 10, 25, 27, glass[1])
    hspan(draw, 10, 28, 29, glass[0])

    # Row y = 11
    px(img, 2, 11, glass[0])
    px(img, 3, 11, glass[3])
    hspan(draw, 11, 4, 7, red[4])
    hspan(draw, 11, 8, 13, red[3])
    hspan(draw, 11, 14, 17, red[2])
    hspan(draw, 11, 18, 20, red[1])
    hspan(draw, 11, 6, 7, pink[4])
    px(img, 11, 11, red[4])
    px(img, 21, 11, glass[2])
    px(img, 22, 11, glass[2])
    hspan(draw, 11, 23, 25, glass[1])
    hspan(draw, 11, 26, 27, glass[0])

    # Row y = 12
    px(img, 1, 12, glass[0])
    px(img, 2, 12, glass[4])
    px(img, 3, 12, glass[3])
    hspan(draw, 12, 4, 7, pink[2])
    hspan(draw, 12, 8, 12, red[2])
    hspan(draw, 12, 13, 19, red[1])
    hspan(draw, 12, 5, 6, pink[3])
    px(img, 10, 12, red[3])
    px(img, 20, 12, glass[1])
    hspan(draw, 12, 21, 23, glass[1])
    hspan(draw, 12, 24, 25, glass[0])

    # 7. Front horizontal bottom edge & right corner base outline (y = 13)
    hspan(draw, 13, 1, 4, glass[0])
    hspan(draw, 13, 5, 17, red[0])
    hspan(draw, 13, 18, 23, glass[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_sun_prism()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-sun-prism.png"), format="PNG")


if __name__ == "__main__":
    main()