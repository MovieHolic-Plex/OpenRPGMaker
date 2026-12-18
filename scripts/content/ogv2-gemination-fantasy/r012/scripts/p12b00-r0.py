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


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for ramp in PALETTE.values()
    for color in ramp
}


def draw_fa_camp_rain_cloak() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = [hex_to_rgba(c) for c in PALETTE["yellow"]]
    S = [hex_to_rgba(c) for c in PALETTE["ibushi"]]
    W = [hex_to_rgba(c) for c in PALETTE["wood"]]
    SH = [hex_to_rgba(c) for c in PALETTE["asphalt"]]

    def hspan(y: int, x1: int, x2: int, color: tuple[int, int, int, int]) -> None:
        draw.line([(x1, y), (x2, y)], fill=color)

    def px(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        img.putpixel((x, y), color)

    # 1. Soft opaque ground contact shadow beneath the low round boulder
    px(29, 24, SH[1])
    px(6, 25, SH[1])
    px(28, 25, SH[0])
    px(29, 25, SH[1])
    px(7, 26, SH[1])
    px(27, 26, SH[0])
    px(28, 26, SH[1])
    hspan(27, 8, 9, SH[1])
    hspan(27, 24, 25, SH[0])
    hspan(27, 26, 27, SH[1])
    hspan(28, 10, 11, SH[1])
    hspan(28, 12, 22, SH[0])
    hspan(28, 23, 25, SH[1])

    # 2. Squat, rounded gray boulder (clearly exposed across the entire bottom and right side)
    boulder_spans = {
        6: (11, 18),
        7: (9, 22),
        8: (8, 25),
        9: (7, 27),
        10: (6, 28),
        11: (6, 28),
        12: (6, 29),
        13: (6, 29),
        14: (6, 29),
        15: (6, 29),
        16: (6, 29),
        17: (6, 29),
        18: (6, 29),
        19: (6, 29),
        20: (6, 29),
        21: (6, 29),
        22: (6, 28),
        23: (6, 28),
        24: (7, 28),
        25: (7, 27),
        26: (8, 26),
        27: (10, 23),
    }

    # Fill boulder silhouette with stone outline S[0] first, then shade interior volume
    for y, (x1, x2) in boulder_spans.items():
        hspan(y, x1, x2, S[0])

    # Interior fill base
    for y in range(7, 27):
        x1, x2 = boulder_spans[y]
        prev_x1, prev_x2 = boulder_spans.get(y - 1, (32, -1))
        next_x1, next_x2 = boulder_spans.get(y + 1, (32, -1))
        for x in range(x1 + 1, x2):
            is_top_edge = x < prev_x1 or x > prev_x2
            is_bot_edge = x < next_x1 or x > next_x2
            if not (is_top_edge or is_bot_edge):
                px(x, y, S[3])

    # Exposed upper-right top plane of the boulder (3/4 top surface catching top-left light)
    hspan(8, 21, 22, S[2])
    px(22, 9, S[2])
    hspan(9, 23, 24, S[6])
    px(25, 9, S[5])
    px(22, 10, S[1])
    hspan(10, 23, 24, S[6])
    hspan(10, 25, 26, S[5])
    px(27, 10, S[4])
    px(22, 11, S[1])
    hspan(11, 23, 25, S[5])
    hspan(11, 26, 27, S[4])
    px(22, 12, S[1])
    hspan(12, 23, 25, S[5])
    hspan(12, 26, 27, S[4])
    px(28, 12, S[3])
    px(23, 13, S[1])
    hspan(13, 24, 26, S[4])
    hspan(13, 27, 28, S[3])

    # Right boulder flank facets, rocky ledge crack, and right-side shading
    px(23, 14, S[1])
    hspan(14, 24, 25, S[4])
    hspan(14, 26, 27, S[3])
    px(28, 14, S[2])
    px(23, 15, S[1])
    px(24, 15, S[3])
    hspan(15, 25, 26, S[4])
    px(27, 15, S[3])
    px(28, 15, S[2])
    px(23, 16, S[1])
    hspan(16, 24, 26, S[4])
    px(27, 16, S[3])
    px(28, 16, S[2])
    px(22, 17, S[1])
    px(23, 17, S[1])
    hspan(17, 24, 25, S[3])
    hspan(17, 26, 28, S[2])
    px(22, 18, S[1])
    hspan(18, 23, 24, S[2])  # horizontal rock fissure on right flank
    hspan(18, 25, 27, S[3])
    px(28, 18, S[2])
    px(21, 19, S[1])
    hspan(19, 22, 24, S[4])  # lit lower lip of rock fissure
    hspan(19, 25, 27, S[2])
    px(28, 19, S[1])
    hspan(20, 19, 20, S[1])  # cast shadow under cloak right-front hem
    hspan(20, 21, 23, S[3])
    hspan(20, 24, 26, S[2])
    hspan(20, 27, 28, S[1])

    # Exposed lower-front rounded belly of the boulder underneath the cloak hem
    # Row y=21: 1px cast shadow directly beneath the wavy oilcloth hem
    hspan(21, 7, 8, S[1])
    hspan(21, 13, 18, S[1])
    hspan(21, 19, 23, S[3])
    hspan(21, 24, 26, S[2])
    hspan(21, 27, 28, S[1])

    # Row y=22: cast shadow under front-left fold wave + lit stone lobes and diagonal fissure
    hspan(22, 7, 8, S[4])
    hspan(22, 9, 12, S[1])
    px(13, 22, S[4])
    px(14, 22, S[2])  # rock crack
    hspan(22, 15, 17, S[5])  # facet highlight right of crack
    hspan(22, 18, 20, S[4])
    px(21, 22, S[3])
    hspan(22, 22, 25, S[2])
    hspan(22, 26, 27, S[1])

    # Row y=23: rounded lower-left boulder bulge catching top-left light
    px(7, 23, S[3])
    hspan(23, 8, 11, S[5])
    hspan(23, 12, 14, S[4])
    px(15, 23, S[2])  # rock crack continues diagonally
    hspan(23, 16, 18, S[4])
    hspan(23, 19, 21, S[3])
    hspan(23, 22, 25, S[2])
    hspan(23, 26, 27, S[1])

    # Row y=24: mid-lower rounded rock curving toward base
    px(8, 24, S[3])
    hspan(24, 9, 13, S[4])
    hspan(24, 14, 15, S[3])
    px(16, 24, S[1])  # crack base
    hspan(24, 17, 20, S[3])
    hspan(24, 21, 24, S[2])
    hspan(24, 25, 27, S[1])

    # Rows y=25..26: underside core shadow of squat boulder
    hspan(25, 8, 21, S[2])
    hspan(25, 22, 26, S[1])
    hspan(26, 10, 23, S[1])

    # 3. Mustard oilcloth cloak draped loosely over the upper-left and center of the boulder
    # Main cloak body (smooth dome top following the boulder, wavy overlapping front folds, no tent gap)
    hspan(5, 11, 17, Y[0])

    hspan(6, 8, 10, Y[0])
    hspan(6, 11, 17, Y[4])
    hspan(6, 18, 19, Y[0])

    px(7, 7, Y[0])
    hspan(7, 8, 9, Y[4])
    hspan(7, 10, 12, Y[5])  # waxy oilcloth sheen on top-left dome
    hspan(7, 13, 17, Y[4])
    hspan(7, 18, 19, Y[3])
    px(20, 7, Y[0])

    px(6, 8, Y[0])
    hspan(8, 7, 9, Y[4])
    px(10, 8, Y[5])
    hspan(8, 11, 16, Y[4])
    hspan(8, 17, 19, Y[3])
    px(20, 8, Y[0])

    px(6, 9, Y[0])
    hspan(9, 7, 15, Y[4])
    hspan(9, 16, 19, Y[3])
    px(20, 9, Y[2])
    px(21, 9, Y[0])

    px(5, 10, Y[0])
    hspan(10, 6, 9, Y[4])
    hspan(10, 10, 13, Y[1])  # gathered collar depression
    hspan(10, 14, 15, Y[3])
    hspan(10, 16, 17, Y[4])
    hspan(10, 18, 19, Y[3])
    px(20, 10, Y[2])
    px(21, 10, Y[0])

    px(5, 11, Y[0])
    hspan(11, 6, 9, Y[3])
    hspan(11, 10, 11, Y[4])  # left collar lapel
    hspan(11, 12, 13, Y[2])  # collar pinch above toggle
    hspan(11, 14, 15, Y[3])  # right collar lapel
    hspan(11, 16, 17, Y[4])
    hspan(11, 18, 19, Y[3])
    px(20, 11, Y[2])
    px(21, 11, Y[0])

    px(5, 12, Y[0])
    hspan(12, 6, 8, Y[3])
    hspan(12, 9, 11, Y[4])
    hspan(12, 12, 14, Y[2])
    hspan(12, 15, 18, Y[3])
    hspan(12, 19, 20, Y[2])
    px(21, 12, Y[0])

    px(5, 13, Y[0])
    hspan(13, 6, 8, Y[3])
    hspan(13, 9, 11, Y[4])
    px(12, 13, Y[3])
    px(13, 13, Y[1])
    px(14, 13, Y[2])
    hspan(13, 15, 18, Y[3])
    hspan(13, 19, 20, Y[2])
    px(21, 13, Y[1])
    px(22, 13, Y[0])

    # Front draped folds & closed overlapping vertical seam (x=13..14)
    px(5, 14, Y[0])
    hspan(14, 6, 7, Y[3])
    px(8, 14, Y[2])
    px(9, 14, Y[3])
    px(10, 14, Y[5])  # waxy sheen on front lapel ridge
    px(11, 14, Y[4])
    px(12, 14, Y[3])
    px(13, 14, Y[0])  # overlapping front seam
    px(14, 14, Y[1])
    px(15, 14, Y[2])
    hspan(14, 16, 18, Y[3])
    hspan(14, 19, 20, Y[2])
    px(21, 14, Y[1])
    px(22, 14, Y[0])

    px(5, 15, Y[0])
    hspan(15, 6, 7, Y[3])
    px(8, 15, Y[2])
    px(9, 15, Y[3])
    hspan(15, 10, 11, Y[4])
    px(12, 15, Y[3])
    px(13, 15, Y[0])  # overlapping front seam
    px(14, 15, Y[1])
    px(15, 15, Y[2])
    hspan(15, 16, 18, Y[3])
    px(19, 15, Y[2])
    hspan(15, 20, 21, Y[1])
    px(22, 15, Y[0])

    px(5, 16, Y[0])
    hspan(16, 6, 7, Y[3])
    px(8, 16, Y[1])  # deep fold trough
    px(9, 16, Y[3])
    hspan(16, 10, 11, Y[4])
    px(12, 16, Y[3])
    px(13, 16, Y[2])
    px(14, 16, Y[0])  # seam curves gently
    px(15, 16, Y[1])
    hspan(16, 16, 18, Y[3])
    px(19, 16, Y[2])
    hspan(16, 20, 21, Y[1])
    px(22, 16, Y[0])

    px(5, 17, Y[1])
    px(6, 17, Y[2])
    px(7, 17, Y[2])
    px(8, 17, Y[1])
    px(9, 17, Y[2])
    hspan(17, 10, 11, Y[3])
    hspan(17, 12, 13, Y[2])
    px(14, 17, Y[0])
    px(15, 17, Y[1])
    hspan(17, 16, 17, Y[3])
    hspan(17, 18, 19, Y[2])
    px(20, 17, Y[1])
    px(21, 17, Y[0])

    px(5, 18, Y[0])
    hspan(18, 6, 7, Y[2])
    px(8, 18, Y[1])
    px(9, 18, Y[2])
    hspan(18, 10, 11, Y[3])
    hspan(18, 12, 13, Y[2])
    px(14, 18, Y[0])
    px(15, 18, Y[1])
    hspan(18, 16, 17, Y[3])
    px(18, 18, Y[2])
    hspan(18, 19, 20, Y[1])
    px(21, 18, Y[0])

    # Wavy horizontal/curved bottom hem across middle of boulder (revealing solid rock below)
    px(5, 19, Y[0])
    hspan(19, 6, 8, Y[1])
    px(9, 19, Y[2])
    hspan(19, 10, 11, Y[3])
    px(12, 19, Y[2])
    px(13, 19, Y[1])
    px(14, 19, Y[0])
    px(15, 19, Y[1])
    hspan(19, 16, 17, Y[2])
    px(18, 19, Y[1])
    hspan(19, 19, 20, Y[0])

    hspan(20, 5, 8, Y[0])
    px(9, 20, Y[1])
    hspan(20, 10, 11, Y[2])
    px(12, 20, Y[1])
    hspan(20, 13, 18, Y[0])

    hspan(21, 9, 12, Y[0])

    # 4. Collapsed hood hanging loosely down the left side of the boulder
    px(6, 8, Y[0])
    px(7, 8, Y[4])
    px(8, 8, Y[3])
    px(9, 8, Y[2])

    hspan(9, 4, 5, Y[0])
    hspan(9, 6, 8, Y[4])
    px(9, 9, Y[3])
    px(10, 9, Y[2])

    px(3, 10, Y[0])
    px(4, 10, Y[4])
    hspan(10, 5, 6, Y[5])  # sheen on hanging hood upper curve
    px(7, 10, Y[4])
    px(8, 10, Y[3])  # folded hood rim
    px(9, 10, Y[0])  # dark hood opening hollow
    px(10, 10, Y[1])

    px(3, 11, Y[0])
    hspan(11, 4, 5, Y[4])
    px(6, 11, Y[3])
    px(7, 11, Y[4])  # folded hood rim edge
    px(8, 11, Y[0])  # hood interior hollow
    px(9, 11, Y[1])

    px(2, 12, Y[0])
    px(3, 12, Y[3])
    px(4, 12, Y[4])
    px(5, 12, Y[3])
    px(6, 12, Y[4])  # folded hood rim edge
    px(7, 12, Y[0])  # hood interior hollow
    hspan(12, 8, 9, Y[1])

    px(2, 13, Y[0])
    hspan(13, 3, 4, Y[4])
    px(5, 13, Y[3])
    px(6, 13, Y[2])
    px(7, 13, Y[0])
    px(8, 13, Y[1])  # shadow cast by hood onto cloak side

    px(2, 14, Y[0])
    hspan(14, 3, 4, Y[3])
    px(5, 14, Y[2])
    px(6, 14, Y[0])
    px(7, 14, Y[1])

    px(2, 15, Y[0])
    px(3, 15, Y[3])
    px(4, 15, Y[2])
    px(5, 15, Y[0])
    px(6, 15, Y[1])

    px(2, 16, Y[0])
    px(3, 16, Y[2])
    px(4, 16, Y[1])
    px(5, 16, Y[0])

    px(2, 17, Y[0])
    px(3, 17, Y[1])
    px(4, 17, Y[0])

    # Drooping pointed hood tip hanging free on the left (x=4, y=18 stays transparent)
    hspan(18, 2, 3, Y[0])

    # 5. Wooden toggle clasp & cord loops fastening the cloak front below the collar
    px(11, 12, W[0])  # left cord knot
    px(12, 12, W[4])
    px(13, 12, W[6])  # lit top center of wooden toggle peg
    px(14, 12, W[3])
    px(15, 12, W[0])  # right cord knot
    px(12, 13, W[1])
    px(13, 13, W[0])  # shaded underside of toggle peg
    px(14, 13, W[1])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_fa_camp_rain_cloak()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-camp-rain-cloak.png"), format="PNG")


if __name__ == "__main__":
    main()