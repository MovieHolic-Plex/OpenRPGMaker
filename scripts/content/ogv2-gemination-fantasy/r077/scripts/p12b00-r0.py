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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {rgba[:3] for cols in RAMP.values() for rgba in cols}


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        img.putpixel((x, y), color)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    img.putpixel((x, y), color)


def draw_round_bread_wallet() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cha = RAMP["cha"]
    wood = RAMP["wood"]
    darkwood = RAMP["darkwood"]
    floorwood = RAMP["floorwood"]
    cedar = RAMP["cedar"]
    cream = RAMP["cream"]
    yellow = RAMP["yellow"]
    asphalt = RAMP["asphalt"]

    # 1. Ground contact shadow (opaque dark ramp shades under the round satchel)
    draw.rectangle([9, 14, 10, 14], fill=asphalt[1])
    draw.rectangle([20, 14, 21, 14], fill=asphalt[0])
    draw.rectangle([10, 15, 11, 15], fill=asphalt[1])
    draw.rectangle([12, 15, 19, 15], fill=asphalt[0])
    draw.rectangle([20, 15, 21, 15], fill=asphalt[1])

    # 2. Long leather shoulder strap looping gracefully above and around the sides
    # Top arch (y = 0..2)
    hspan(img, 0, 7, 23, cha[0])

    hspan(img, 1, 5, 6, cha[0])
    hspan(img, 1, 7, 10, cha[5])
    hspan(img, 1, 11, 16, cha[4])
    hspan(img, 1, 17, 20, cha[3])
    hspan(img, 1, 21, 23, cha[2])
    hspan(img, 1, 24, 25, cha[0])

    hspan(img, 2, 3, 4, cha[0])
    hspan(img, 2, 5, 7, cha[5])
    px(img, 8, 2, cha[4])
    hspan(img, 2, 9, 21, cha[0])
    hspan(img, 2, 22, 23, cha[3])
    hspan(img, 2, 24, 25, cha[2])
    hspan(img, 2, 26, 27, cha[0])

    # Left and right looping side drops (y = 3..8), leaving wide negative space around the bread
    # y = 3
    px(img, 2, 3, cha[0])
    hspan(img, 3, 3, 4, cha[5])
    px(img, 5, 3, cha[4])
    hspan(img, 3, 6, 8, cha[0])

    hspan(img, 3, 22, 24, cha[0])
    hspan(img, 3, 25, 26, cha[3])
    px(img, 27, 3, cha[2])
    px(img, 28, 3, cha[0])

    # y = 4
    px(img, 1, 4, cha[0])
    px(img, 2, 4, cha[5])
    px(img, 3, 4, cha[4])
    hspan(img, 4, 4, 5, cha[0])

    hspan(img, 4, 25, 26, cha[0])
    px(img, 27, 4, cha[2])
    px(img, 28, 4, cha[1])
    px(img, 29, 4, cha[0])

    # y = 5
    px(img, 1, 5, cha[0])
    px(img, 2, 5, cha[5])
    px(img, 3, 5, cha[4])
    px(img, 4, 5, cha[0])

    px(img, 26, 5, cha[0])
    px(img, 27, 5, cha[2])
    px(img, 28, 5, cha[1])
    px(img, 29, 5, cha[0])

    # y = 6 (sealing top of inward turn at x=5 and x=25)
    px(img, 1, 6, cha[0])
    px(img, 2, 6, cha[4])
    px(img, 3, 6, cha[3])
    hspan(img, 6, 4, 5, cha[0])

    hspan(img, 6, 25, 26, cha[0])
    px(img, 27, 6, cha[2])
    px(img, 28, 6, cha[1])
    px(img, 29, 6, cha[0])

    # y = 7..8 (connecting into the brass D-rings on left/right sides of satchel)
    px(img, 2, 7, cha[0])
    px(img, 3, 7, cha[4])
    hspan(img, 7, 4, 5, cha[3])

    hspan(img, 7, 25, 26, cha[2])
    px(img, 27, 7, cha[1])
    px(img, 28, 7, cha[0])

    hspan(img, 8, 3, 5, cha[0])
    hspan(img, 8, 25, 27, cha[0])

    # 3. Round scored bread loaf peeking out of the open top of the satchel (y = 4..7)
    # y = 4: top crust outline
    hspan(img, 4, 11, 16, floorwood[0])
    hspan(img, 4, 17, 19, wood[0])

    # y = 5: upper golden dome + two diagonal pale-crumb score slashes
    hspan(img, 5, 9, 10, floorwood[0])
    px(img, 11, 5, cedar[6])
    px(img, 12, 5, cream[6])       # score slash 1 (upper)
    px(img, 13, 5, floorwood[3])
    px(img, 14, 5, floorwood[5])
    px(img, 15, 5, floorwood[4])
    px(img, 16, 5, cream[5])       # score slash 2 (upper)
    px(img, 17, 5, floorwood[3])
    px(img, 18, 5, floorwood[3])
    px(img, 19, 5, floorwood[2])
    hspan(img, 5, 20, 21, wood[0])

    # y = 6: wide mid dome + continuation of score slashes
    px(img, 8, 6, floorwood[0])
    hspan(img, 6, 9, 10, floorwood[5])
    px(img, 11, 6, floorwood[4])
    px(img, 12, 6, floorwood[3])
    px(img, 13, 6, cream[5])       # score slash 1 (lower)
    px(img, 14, 6, floorwood[2])
    px(img, 15, 6, floorwood[4])
    px(img, 16, 6, floorwood[3])
    px(img, 17, 6, cream[4])       # score slash 2 (lower)
    px(img, 18, 6, floorwood[2])
    px(img, 19, 6, floorwood[3])
    px(img, 20, 6, floorwood[2])
    px(img, 21, 6, floorwood[1])
    px(img, 22, 6, wood[0])

    # y = 7: bread base nestled inside open dark mouth of satchel
    px(img, 7, 7, cha[0])
    px(img, 8, 7, cha[4])
    px(img, 9, 7, darkwood[0])
    px(img, 10, 7, floorwood[4])
    hspan(img, 7, 11, 13, floorwood[3])
    hspan(img, 7, 14, 17, floorwood[2])
    hspan(img, 7, 18, 20, floorwood[1])
    px(img, 21, 7, darkwood[0])
    px(img, 22, 7, cha[2])
    px(img, 23, 7, cha[0])

    # 4. Upright round brown leather satchel in 3/4 view (y = 8..14)
    # Brass side D-rings (x = 6 and x = 24, y = 7..9)
    px(img, 6, 7, yellow[0])
    px(img, 6, 8, yellow[4])
    px(img, 6, 9, yellow[0])

    px(img, 24, 7, yellow[0])
    px(img, 24, 8, yellow[3])
    px(img, 24, 9, yellow[0])

    # y = 8: open mouth dark recess & wrapped leather shoulders
    px(img, 7, 8, cha[0])
    px(img, 8, 8, cha[5])
    px(img, 9, 8, cha[4])
    hspan(img, 8, 10, 11, darkwood[1])
    hspan(img, 8, 12, 18, cha[1])
    hspan(img, 8, 19, 20, darkwood[1])
    px(img, 21, 8, cha[3])
    px(img, 22, 8, cha[2])
    px(img, 23, 8, cha[0])

    # y = 9: lit 3/4 top-facing plane of the front leather flap + central billet strap
    px(img, 7, 9, cha[0])
    px(img, 8, 9, cha[5])
    px(img, 9, 9, cha[6])
    px(img, 10, 9, cha[5])
    hspan(img, 9, 11, 14, cha[4])
    px(img, 15, 9, wood[2])
    hspan(img, 9, 16, 20, cha[3])
    hspan(img, 9, 21, 22, cha[2])
    px(img, 23, 9, cha[0])

    # y = 10: front face of curved russet-brown flap
    px(img, 7, 10, cha[0])
    px(img, 8, 10, cha[3])
    px(img, 9, 10, cha[1])
    hspan(img, 10, 10, 11, cha[4])
    hspan(img, 10, 12, 13, cha[3])
    hspan(img, 10, 17, 18, cha[3])
    hspan(img, 10, 19, 20, cha[2])
    px(img, 21, 10, cha[1])
    px(img, 22, 10, cha[2])
    px(img, 23, 10, cha[0])

    # y = 11: curved shadow crease under flap + rounded lower satchel sides
    px(img, 7, 11, cha[0])
    px(img, 8, 11, cha[4])
    px(img, 9, 11, cha[3])
    hspan(img, 11, 10, 13, cha[1])
    hspan(img, 11, 17, 20, cha[1])
    px(img, 21, 11, cha[2])
    px(img, 22, 11, cha[1])
    px(img, 23, 11, cha[0])

    # y = 12: plump rounded lower leather pouch belly
    px(img, 8, 12, cha[0])
    hspan(img, 12, 9, 10, cha[4])
    hspan(img, 12, 11, 13, cha[3])
    hspan(img, 12, 17, 19, cha[2])
    hspan(img, 12, 20, 21, cha[1])
    px(img, 22, 12, cha[0])

    # y = 13: lower curved leather base + dangling buckle strap tip
    hspan(img, 13, 9, 10, cha[0])
    hspan(img, 13, 11, 12, cha[3])
    hspan(img, 13, 13, 14, cha[2])
    px(img, 15, 13, wood[1])
    px(img, 16, 13, cha[2])
    hspan(img, 13, 17, 19, cha[1])
    hspan(img, 13, 20, 21, cha[0])

    # y = 14: curved bottom outline of the round satchel
    hspan(img, 14, 11, 19, cha[0])

    # 5. Central 3x3 brass/gold buckle (x = 14..16, y = 10..12)
    px(img, 14, 10, yellow[5])
    px(img, 15, 10, yellow[4])
    px(img, 16, 10, yellow[3])

    px(img, 14, 11, yellow[4])
    px(img, 15, 11, wood[1])
    px(img, 16, 11, yellow[2])

    px(img, 14, 12, yellow[3])
    px(img, 15, 12, yellow[4])
    px(img, 16, 12, yellow[1])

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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-round-bread-wallet": (draw_round_bread_wallet(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()