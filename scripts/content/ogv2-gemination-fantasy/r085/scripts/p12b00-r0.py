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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def set_px(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if not (0 <= x < img.width and 0 <= y < img.height):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")
    r, g, b = hex_to_rgb(hex_color)
    img.putpixel((x, y), (r, g, b, 255))


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, hex_color: str) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, hex_color)


def draw_folded_pigment_papers() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    W = PALETTE["white"]
    WD = PALETTE["wood"]
    DW = PALETTE["darkwood"]
    INK = PALETTE["ink"]
    YL = PALETTE["yellow"]
    BL = PALETTE["blue"]
    RD = PALETTE["red"]
    BR = PALETTE["brick"]
    GR = PALETTE["green"]

    # 1. Soft opaque contact shadow under and to the right of the wooden board
    for x in range(2, 31):
        shade = INK[0] if (x <= 3 or x >= 29) else DW[0]
        set_px(img, x, 15, shade)
    set_px(img, 30, 14, DW[0])
    for y in range(3, 15):
        shade = INK[0] if (y <= 4 or y == 14) else DW[0]
        set_px(img, 31, y, shade)

    # 2. Small wooden board in 3/4 top-down perspective (top plane y=1..11, front face y=12..14)
    for x in range(1, 30):
        set_px(img, x, 1, WD[1] if x <= 18 else WD[0])

    for y in range(2, 12):
        set_px(img, 0, y, WD[1] if y <= 9 else WD[0])
        set_px(img, 30, y, WD[0])
        for x in range(1, 30):
            if y <= 4 and x <= 14:
                c = WD[5]
            elif y <= 7 and x <= 22:
                c = WD[4]
            elif y <= 9 and x <= 26:
                c = WD[3]
            else:
                c = WD[2]
            set_px(img, x, y, c)

    # Subtle top-plane wood grain streaks and top-left highlight
    for x in range(2, 9):
        set_px(img, x, 2, WD[6])
    for x in (4, 5, 6, 16, 17, 18):
        set_px(img, x, 5, WD[3])
    for x in (12, 13, 14, 24, 25):
        set_px(img, x, 10, WD[2])

    # Beveled front rim highlight separating top plane (y=11) from vertical front plank (y=12..14)
    for x in range(1, 30):
        if x <= 13:
            set_px(img, x, 11, WD[5])
        elif x <= 24:
            set_px(img, x, 11, WD[4])
        else:
            set_px(img, x, 11, WD[3])

    # Front vertical face of the wooden board (3px thick: y=12, 13, 14)
    for y in (12, 13):
        set_px(img, 0, y, WD[0])
        set_px(img, 30, y, WD[0])

    for x in range(1, 30):
        if x <= 12:
            c12 = WD[3]
        elif x <= 23:
            c12 = WD[2]
        else:
            c12 = WD[1]
        set_px(img, x, 12, c12)

        c13 = WD[2] if x <= 10 else WD[1]
        set_px(img, x, 13, c13)
        set_px(img, x, 14, WD[0])

    # Wood grain & plank joint details on front face
    for x in (3, 4, 5, 10, 11):
        set_px(img, x, 12, WD[4])
    for x in (8, 19):
        set_px(img, x, 12, WD[1])
        set_px(img, x, 13, WD[0])
    for x in (26, 27, 28):
        set_px(img, x, 13, WD[0])

    # 3. Envelope 1 (Far-left white square packet, x=2..9, y=3..9, V-flap apex at (5,7), open bottom-left corner)
    for x in range(5, 9):
        set_px(img, x, 10, WD[1])  # drop shadow on board

    fill_rect(img, 2, 3, 9, 9, W[4])
    for x in range(2, 9):
        set_px(img, x, 3, W[1])
    set_px(img, 9, 3, W[0])
    for y in range(4, 8):
        set_px(img, 2, y, W[1])
    for y in range(4, 10):
        set_px(img, 9, y, W[0])
    for x in range(5, 10):
        set_px(img, x, 9, W[0])

    # Env 1 folded triangle flap & creases
    for x, c in ((3, W[6]), (4, W[6]), (5, W[6]), (6, W[5]), (7, W[5]), (8, W[2])):
        set_px(img, x, 4, c)
    for x, c in ((3, W[1]), (4, W[6]), (5, W[6]), (6, W[5]), (7, W[1]), (8, W[3])):
        set_px(img, x, 5, c)
    for x, c in ((3, W[4]), (4, W[1]), (5, W[6]), (6, W[0]), (7, W[3]), (8, W[3])):
        set_px(img, x, 6, c)
    for x, c in ((3, W[4]), (4, W[3]), (5, W[0]), (6, W[3]), (7, W[3]), (8, W[3])):
        set_px(img, x, 7, c)
    for x, c in ((5, W[4]), (6, W[4]), (7, W[3]), (8, W[3])):
        set_px(img, x, 8, c)
    set_px(img, 2, 8, W[6])  # lifted open corner tab

    # Golden ochre pigment spilling from Env 1's open bottom-left corner
    set_px(img, 3, 8, YL[2])
    set_px(img, 4, 8, YL[4])
    for x, c in ((2, YL[5]), (3, YL[4]), (4, YL[2])):
        set_px(img, x, 9, c)
    for x, c in ((1, YL[3]), (2, YL[5]), (3, YL[4]), (4, YL[3]), (5, YL[1])):
        set_px(img, x, 10, c)
    for x, c in ((2, YL[1]), (3, YL[2]), (4, YL[0]), (6, YL[3])):
        set_px(img, x, 11, c)

    # 4. Envelope 4 (Far-right white square packet, x=21..28, y=2..8, V-flap apex at (25,6), open bottom-right corner)
    for y in range(3, 7):
        set_px(img, 29, y, WD[1])
    for x in range(23, 26):
        set_px(img, x, 9, WD[1])

    fill_rect(img, 21, 2, 28, 8, W[4])
    for x in range(21, 28):
        set_px(img, x, 2, W[1])
    set_px(img, 28, 2, W[0])
    for y in range(3, 9):
        set_px(img, 21, y, W[1])
    for y in range(3, 7):
        set_px(img, 28, y, W[0])
    for x in range(21, 26):
        set_px(img, x, 8, W[0])

    # Env 4 folded triangle flap & creases
    for x, c in ((22, W[2]), (23, W[6]), (24, W[6]), (25, W[5]), (26, W[5]), (27, W[4])):
        set_px(img, x, 3, c)
    for x, c in ((22, W[4]), (23, W[1]), (24, W[6]), (25, W[5]), (26, W[5]), (27, W[1])):
        set_px(img, x, 4, c)
    for x, c in ((22, W[4]), (23, W[3]), (24, W[1]), (25, W[6]), (26, W[0]), (27, W[3])):
        set_px(img, x, 5, c)
    for x, c in ((22, W[4]), (23, W[3]), (24, W[4]), (25, W[0]), (26, W[3]), (27, W[5])):
        set_px(img, x, 6, c)
    for x, c in ((22, W[3]), (23, W[3]), (24, W[4]), (25, W[3]), (26, W[1])):
        set_px(img, x, 7, c)

    # Malachite green pigment spilling from Env 4's open bottom-right corner
    set_px(img, 27, 7, GR[2])
    set_px(img, 28, 7, GR[4])
    for x, c in ((26, GR[3]), (27, GR[5]), (28, GR[4]), (29, GR[2])):
        set_px(img, x, 8, c)
    for x, c in ((26, GR[4]), (27, GR[5]), (28, GR[3]), (29, GR[1])):
        set_px(img, x, 9, c)
    for x, c in ((26, GR[1]), (27, GR[2]), (28, GR[0])):
        set_px(img, x, 10, c)
    set_px(img, 29, 11, GR[3])

    # 5. Envelope 2 (Center-left white square packet overlapping Env 1, x=8..15, y=2..8, V-flap apex at (11,6))
    fill_rect(img, 8, 2, 15, 8, W[4])
    set_px(img, 8, 2, W[0])
    for x in range(9, 15):
        set_px(img, x, 2, W[1])
    set_px(img, 15, 2, W[0])
    for y in range(3, 7):
        set_px(img, 8, y, W[0])
    for y in range(3, 9):
        set_px(img, 15, y, W[0])
    for x in range(11, 16):
        set_px(img, x, 8, W[0])

    # Env 2 folded triangle flap & creases
    for x, c in ((9, W[6]), (10, W[6]), (11, W[6]), (12, W[5]), (13, W[5]), (14, W[2])):
        set_px(img, x, 3, c)
    for x, c in ((9, W[1]), (10, W[6]), (11, W[6]), (12, W[5]), (13, W[1]), (14, W[3])):
        set_px(img, x, 4, c)
    for x, c in ((9, W[4]), (10, W[1]), (11, W[6]), (12, W[0]), (13, W[3]), (14, W[3])):
        set_px(img, x, 5, c)
    for x, c in ((9, W[4]), (10, W[3]), (11, W[0]), (12, W[3]), (13, W[3]), (14, W[3])):
        set_px(img, x, 6, c)
    for x, c in ((11, W[4]), (12, W[4]), (13, W[3]), (14, W[3])):
        set_px(img, x, 7, c)
    set_px(img, 8, 7, W[5])  # lifted open corner tab

    # Azurite blue pigment spilling from Env 2's open bottom-left corner
    set_px(img, 9, 7, BL[2])
    set_px(img, 10, 7, BL[4])
    for x, c in ((8, BL[4]), (9, BL[5]), (10, BL[3]), (11, BL[2])):
        set_px(img, x, 8, c)
    for x, c in ((8, BL[3]), (9, BL[5]), (10, BL[4]), (11, BL[3]), (12, BL[1])):
        set_px(img, x, 9, c)
    for x, c in ((9, BL[1]), (10, BL[2]), (11, BL[0]), (13, BL[3])):
        set_px(img, x, 10, c)

    # 6. Envelope 3 (Front hero white square packet overlapping Env 2 & Env 4, x=14..22, y=3..9, V-flap apex at (18,7))
    for x in range(15, 20):
        set_px(img, x, 10, WD[1])
    for y in range(5, 8):
        set_px(img, 23, y, W[2])  # overlap shadow cast onto Env 4

    fill_rect(img, 14, 3, 22, 9, W[4])
    set_px(img, 14, 3, W[0])
    for x in range(15, 22):
        set_px(img, x, 3, W[1])
    set_px(img, 22, 3, W[0])
    for y in range(4, 10):
        set_px(img, 14, y, W[0])
    for y in range(4, 8):
        set_px(img, 22, y, W[0])
    for x in range(14, 20):
        set_px(img, x, 9, W[0])

    # Env 3 symmetric folded triangle flap & creases
    for x, c in ((15, W[2]), (16, W[6]), (17, W[6]), (18, W[6]), (19, W[5]), (20, W[5]), (21, W[2])):
        set_px(img, x, 4, c)
    for x, c in ((15, W[5]), (16, W[1]), (17, W[6]), (18, W[6]), (19, W[5]), (20, W[1]), (21, W[3])):
        set_px(img, x, 5, c)
    for x, c in ((15, W[5]), (16, W[4]), (17, W[1]), (18, W[6]), (19, W[0]), (20, W[3]), (21, W[3])):
        set_px(img, x, 6, c)
    for x, c in ((15, W[4]), (16, W[4]), (17, W[3]), (18, W[0]), (19, W[3]), (20, W[3]), (21, W[5])):
        set_px(img, x, 7, c)
    for x, c in ((15, W[3]), (16, W[4]), (17, W[4]), (18, W[4]), (19, W[3]), (20, W[1])):
        set_px(img, x, 8, c)

    # Rich brick-red / cinnabar pigment heap spilling from Env 3's open bottom-right corner
    set_px(img, 21, 8, RD[2])
    set_px(img, 22, 8, RD[3])
    for x, c in ((20, RD[3]), (21, RD[5]), (22, RD[4]), (23, RD[2])):
        set_px(img, x, 9, c)
    for x, c in ((19, BR[4]), (20, RD[4]), (21, RD[5]), (22, RD[3]), (23, BR[3]), (24, RD[1])):
        set_px(img, x, 10, c)
    for x, c in ((18, RD[3]), (20, RD[1]), (21, RD[2]), (22, BR[2]), (23, RD[0]), (24, RD[2])):
        set_px(img, x, 11, c)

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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_folded_pigment_papers()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-folded-pigment-papers.png"))


if __name__ == "__main__":
    main()