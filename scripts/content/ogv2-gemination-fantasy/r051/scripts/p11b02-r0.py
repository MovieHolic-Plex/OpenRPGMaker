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


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def draw_birch_bark_bread_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow shifted slightly down-right (top-left light)
    px(img, 3, 29, c("asphalt", 2))
    hline(img, 4, 28, 29, c("asphalt", 0))
    px(img, 29, 29, c("asphalt", 1))
    px(img, 30, 29, c("asphalt", 2))
    px(img, 30, 28, c("asphalt", 2))
    px(img, 5, 30, c("asphalt", 2))
    hline(img, 6, 27, 30, c("asphalt", 1))
    hline(img, 28, 29, 30, c("asphalt", 2))

    # 2. Flat wooden base trim (x=2..29, y=27..28)
    px(img, 2, 27, c("cedar", 0))
    px(img, 3, 27, c("cedar", 5))
    hline(img, 4, 13, 27, c("cedar", 4))
    hline(img, 14, 22, 27, c("cedar", 3))
    hline(img, 23, 28, 27, c("cedar", 2))
    px(img, 29, 27, c("wood", 0))

    hline(img, 2, 13, 28, c("cedar", 0))
    hline(img, 14, 29, 28, c("wood", 0))

    # 3. Rectangular birch-bark front wall (x=3..28, y=19..26)
    vline(img, 3, 19, 26, c("white", 0))
    vline(img, 28, 19, 26, c("white", 0))

    # Under-rim shadow at y=19
    hline(img, 4, 14, 19, c("white", 4))
    hline(img, 15, 23, 19, c("white", 3))
    hline(img, 24, 27, 19, c("white", 2))

    # Main white birch-bark panel shading (top-left bright to bottom-right shaded)
    for y in range(20, 26):
        for x in range(4, 28):
            if x == 4:
                col = c("white", 6)
            elif x <= 12:
                col = c("white", 6) if y <= 22 else c("white", 5)
            elif x <= 20:
                col = c("white", 5) if y <= 24 else c("white", 4)
            elif x <= 25:
                col = c("white", 4) if y <= 23 else c("white", 3)
            else:
                col = c("white", 3) if x == 26 and y <= 22 else c("white", 2)
            px(img, x, y, col)

    # Subtle papery horizontal birch striations
    hline(img, 10, 14, 20, c("cream", 6))
    hline(img, 5, 8, 23, c("cream", 6))
    hline(img, 14, 17, 23, c("white", 4))
    hline(img, 11, 15, 25, c("white", 4))
    hline(img, 20, 23, 21, c("white", 3))

    # Bottom seam shading at y=26
    hline(img, 4, 12, 26, c("white", 4))
    hline(img, 13, 21, 26, c("white", 3))
    hline(img, 22, 27, 26, c("white", 2))

    # Staggered horizontal black birch-bark marks (lenticels) on front face
    # Mark 1 (top-left)
    px(img, 6, 21, c("kuro", 1))
    px(img, 7, 21, c("kuro", 0))
    px(img, 8, 21, c("kuro", 0))
    px(img, 9, 21, c("kuro", 2))
    hline(img, 7, 8, 22, c("white", 6))

    # Mark 2 (upper right-center)
    px(img, 18, 20, c("kuro", 2))
    px(img, 19, 20, c("kuro", 0))
    px(img, 20, 20, c("kuro", 1))
    px(img, 19, 21, c("white", 6))

    # Mark 3 (mid center)
    px(img, 13, 22, c("kuro", 1))
    px(img, 14, 22, c("kuro", 0))
    px(img, 15, 22, c("kuro", 2))
    px(img, 14, 23, c("white", 6))

    # Mark 4 (mid-right)
    px(img, 22, 23, c("kuro", 2))
    px(img, 23, 23, c("kuro", 1))
    px(img, 24, 23, c("kuro", 0))
    px(img, 25, 23, c("kuro", 2))

    # Mark 5 (lower left)
    px(img, 8, 24, c("kuro", 2))
    px(img, 9, 24, c("kuro", 0))
    px(img, 10, 24, c("kuro", 1))
    px(img, 9, 25, c("white", 6))

    # Mark 6 (lower right-center)
    px(img, 16, 25, c("kuro", 2))
    px(img, 17, 25, c("kuro", 0))
    px(img, 18, 25, c("kuro", 1))
    px(img, 19, 25, c("kuro", 3))

    # Tiny secondary bark ticks
    px(img, 5, 23, c("kuro", 3))
    px(img, 11, 20, c("white", 2))
    px(img, 24, 21, c("kuro", 3))
    px(img, 21, 25, c("white", 1))

    # 4. Open 3/4 top-down box mouth & dark cavity (x=3..28, y=11..18)
    # Left & right wooden hoop side walls
    vline(img, 3, 11, 17, c("cedar", 0))
    vline(img, 4, 11, 14, c("cedar", 4))
    vline(img, 4, 15, 17, c("cedar", 5))
    vline(img, 27, 11, 14, c("cedar", 2))
    vline(img, 27, 15, 17, c("cedar", 3))
    vline(img, 28, 11, 17, c("wood", 0))

    # Back rim at y=11 & dark interior cavity
    hline(img, 5, 26, 11, c("wood", 1))
    fill_rect(img, 5, 12, 26, 17, c("darkwood", 0))
    vline(img, 5, 12, 14, c("darkwood", 2))
    hline(img, 6, 10, 12, c("darkwood", 1))

    # 5. Propped-open rectangular birch-bark lid (y=1..10)
    # Top wooden lift handle (x=13..18, y=1..2)
    hline(img, 14, 17, 1, c("cedar", 0))
    px(img, 13, 2, c("cedar", 0))
    hline(img, 14, 15, 2, c("cedar", 5))
    px(img, 16, 2, c("cedar", 4))
    px(img, 17, 2, c("cedar", 2))
    px(img, 18, 2, c("wood", 0))

    # Lid outer white birch outline (x=3..28, y=3..9)
    hline(img, 3, 12, 3, c("white", 0))
    px(img, 13, 3, c("cedar", 0))
    hline(img, 14, 15, 3, c("cedar", 3))
    hline(img, 16, 17, 3, c("cedar", 2))
    px(img, 18, 3, c("wood", 0))
    hline(img, 19, 28, 3, c("white", 0))

    vline(img, 3, 4, 9, c("white", 0))
    vline(img, 28, 4, 9, c("white", 0))

    # Bright sunlit top edge thickness of propped lid (y=4)
    hline(img, 4, 15, 4, c("white", 6))
    hline(img, 16, 22, 4, c("white", 5))
    hline(img, 23, 27, 4, c("white", 4))

    # Lid side birch flanges
    vline(img, 4, 5, 7, c("white", 5))
    vline(img, 4, 8, 9, c("white", 4))
    vline(img, 27, 5, 9, c("white", 2))

    # Inner wooden lid frame (x=5..26, y=5..9)
    hline(img, 5, 17, 5, c("cedar", 2))
    hline(img, 18, 26, 5, c("cedar", 1))
    vline(img, 5, 6, 9, c("cedar", 2))
    vline(img, 26, 6, 9, c("cedar", 1))

    # Recessed inner white birch-bark lid face (x=6..25, y=6..9)
    hline(img, 6, 15, 6, c("white", 3))
    hline(img, 16, 25, 6, c("white", 2))
    for y in (7, 8):
        hline(img, 6, 14, y, c("white", 4))
        hline(img, 15, 21, y, c("white", 3))
        hline(img, 22, 25, y, c("white", 2))
    hline(img, 6, 14, 9, c("white", 3))
    hline(img, 15, 25, 9, c("white", 2))

    # Horizontal black birch-bark marks on inner lid panel
    px(img, 15, 6, c("kuro", 2))
    px(img, 16, 6, c("kuro", 1))
    px(img, 17, 6, c("kuro", 2))

    px(img, 8, 7, c("kuro", 1))
    px(img, 9, 7, c("kuro", 0))
    px(img, 10, 7, c("kuro", 2))

    px(img, 18, 8, c("kuro", 2))
    px(img, 19, 8, c("kuro", 1))
    px(img, 20, 8, c("kuro", 2))

    px(img, 11, 9, c("kuro", 2))
    px(img, 12, 9, c("kuro", 3))

    # Hinge notch row (y=10, indented 1px at x=3 and x=28 to separate lid from box)
    px(img, 4, 10, c("cedar", 0))
    px(img, 5, 10, c("cedar", 2))
    hline(img, 6, 26, 10, c("wood", 1))
    px(img, 27, 10, c("wood", 0))

    # Two small metal hinges at y=10
    px(img, 6, 10, c("steel", 4))
    px(img, 7, 10, c("steel", 2))
    px(img, 21, 10, c("steel", 4))
    px(img, 22, 10, c("steel", 2))

    # 6. Diagonal wooden prop stick on right holding the lid open
    px(img, 23, 6, c("cedar", 4))
    px(img, 24, 6, c("wood", 0))
    px(img, 23, 7, c("cedar", 0))
    px(img, 24, 7, c("cedar", 5))
    px(img, 25, 7, c("wood", 0))
    px(img, 24, 8, c("cedar", 0))
    px(img, 25, 8, c("cedar", 4))
    px(img, 26, 8, c("wood", 0))
    px(img, 24, 9, c("cedar", 0))
    px(img, 25, 9, c("cedar", 4))
    px(img, 26, 9, c("wood", 0))
    px(img, 25, 10, c("cedar", 0))
    px(img, 26, 10, c("cedar", 4))
    px(img, 25, 11, c("cedar", 0))
    px(img, 26, 11, c("cedar", 3))
    px(img, 26, 12, c("cedar", 3))

    # 7. Three nestled round brown bread loaves inside the box
    # Loaf A: Back-center loaf peeking behind the front pair (x=11..18, y=10..14)
    hline(img, 13, 16, 10, c("wood", 1))
    px(img, 12, 11, c("wood", 1))
    hline(img, 13, 15, 11, c("floorwood", 4))
    px(img, 16, 11, c("floorwood", 3))
    px(img, 17, 11, c("wood", 1))

    px(img, 11, 12, c("wood", 1))
    hline(img, 12, 13, 12, c("floorwood", 4))
    px(img, 14, 12, c("cedar", 6))  # Baker's score slash
    hline(img, 15, 16, 12, c("floorwood", 3))
    px(img, 17, 12, c("floorwood", 2))
    px(img, 18, 12, c("wood", 1))

    px(img, 11, 13, c("wood", 1))
    px(img, 12, 13, c("floorwood", 3))
    px(img, 13, 13, c("cedar", 6))  # Baker's score slash
    hline(img, 14, 16, 13, c("floorwood", 2))
    px(img, 17, 13, c("floorwood", 1))
    px(img, 18, 13, c("wood", 1))
    hline(img, 11, 18, 14, c("floorwood", 1))

    # Loaf B: Front-left golden-brown round loaf (x=5..14, y=11..17)
    hline(img, 8, 11, 11, c("floorwood", 0))

    hline(img, 6, 7, 12, c("floorwood", 0))
    hline(img, 8, 10, 12, c("floorwood", 4))
    px(img, 11, 12, c("floorwood", 3))
    hline(img, 12, 13, 12, c("floorwood", 0))

    px(img, 5, 13, c("floorwood", 0))
    px(img, 6, 13, c("floorwood", 4))
    hline(img, 7, 9, 13, c("floorwood", 5))
    hline(img, 10, 11, 13, c("floorwood", 4))
    px(img, 12, 13, c("floorwood", 3))
    px(img, 13, 13, c("floorwood", 2))
    px(img, 14, 13, c("floorwood", 0))

    px(img, 5, 14, c("floorwood", 0))
    hline(img, 6, 7, 14, c("floorwood", 4))
    hline(img, 8, 10, 14, c("floorwood", 3))
    hline(img, 11, 12, 14, c("floorwood", 2))
    px(img, 13, 14, c("floorwood", 1))
    px(img, 14, 14, c("floorwood", 0))

    px(img, 5, 15, c("floorwood", 0))
    hline(img, 6, 7, 15, c("floorwood", 3))
    hline(img, 8, 10, 15, c("floorwood", 2))
    hline(img, 11, 13, 15, c("floorwood", 1))
    px(img, 14, 15, c("floorwood", 0))

    px(img, 5, 16, c("floorwood", 0))
    hline(img, 6, 8, 16, c("floorwood", 2))
    hline(img, 9, 12, 16, c("floorwood", 1))
    hline(img, 13, 14, 16, c("floorwood", 0))

    hline(img, 6, 13, 17, c("floorwood", 0))

    # Diagonal baker's scoring slashes on Front-left loaf
    px(img, 8, 13, c("cream", 5))
    px(img, 7, 14, c("cedar", 6))
    px(img, 11, 13, c("cedar", 6))
    px(img, 10, 14, c("cedar", 5))
    px(img, 9, 15, c("floorwood", 4))

    # Loaf C: Front-right dark rye round loaf (x=15..24, y=11..17)
    hline(img, 18, 21, 11, c("cha", 1))

    hline(img, 16, 17, 12, c("cha", 1))
    hline(img, 18, 20, 12, c("cha", 5))
    px(img, 21, 12, c("cha", 4))
    hline(img, 22, 23, 12, c("cha", 1))

    px(img, 15, 13, c("cha", 1))
    px(img, 16, 13, c("cha", 5))
    hline(img, 17, 19, 13, c("cha", 6))
    hline(img, 20, 21, 13, c("cha", 5))
    px(img, 22, 13, c("cha", 4))
    px(img, 23, 13, c("cha", 3))
    px(img, 24, 13, c("cha", 1))

    px(img, 15, 14, c("cha", 1))
    hline(img, 16, 17, 14, c("cha", 5))
    hline(img, 18, 20, 14, c("cha", 4))
    hline(img, 21, 22, 14, c("cha", 3))
    px(img, 23, 14, c("cha", 2))
    px(img, 24, 14, c("cha", 0))

    px(img, 15, 15, c("cha", 1))
    hline(img, 16, 17, 15, c("cha", 4))
    hline(img, 18, 20, 15, c("cha", 3))
    hline(img, 21, 23, 15, c("cha", 2))
    px(img, 24, 15, c("cha", 0))

    px(img, 15, 16, c("cha", 0))
    hline(img, 16, 18, 16, c("cha", 3))
    hline(img, 19, 22, 16, c("cha", 2))
    hline(img, 23, 24, 16, c("cha", 0))

    hline(img, 16, 23, 17, c("cha", 0))

    # Diagonal baker's scoring slashes on Front-right loaf
    px(img, 18, 13, c("cha", 7))
    px(img, 17, 14, c("cha", 6))
    px(img, 21, 13, c("cha", 7))
    px(img, 20, 14, c("cha", 6))
    px(img, 19, 15, c("cha", 5))

    # 8. Front wooden box rim drawn last so loaves sit cleanly inside (y=18, x=3..28)
    px(img, 3, 18, c("cedar", 0))
    hline(img, 4, 11, 18, c("cedar", 5))
    hline(img, 12, 20, 18, c("cedar", 4))
    hline(img, 21, 26, 18, c("cedar", 3))
    px(img, 27, 18, c("cedar", 2))
    px(img, 28, 18, c("wood", 0))

    return img


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgbs = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed_rgbs.add(rgba[:3])

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in PALETTE")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-lodge-birch-bark-bread-bin"
    img = draw_birch_bark_bread_bin()
    validate_image(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()