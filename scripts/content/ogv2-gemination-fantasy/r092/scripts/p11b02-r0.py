import os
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(draw, x1, y1, x2, y2, color):
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_pretzel_bread_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["white"]
    CON = PAL["concrete"]
    ASP = PAL["asphalt"]
    WD = PAL["wood"]
    CED = PAL["cedar"]
    FW = PAL["floorwood"]
    CRM = PAL["cream"]

    # 1. Soft opaque contact shadow under the bread box & between feet
    hline(img, 4, 28, 30, ASP[2])
    hline(img, 4, 7, 30, ASP[1])
    hline(img, 25, 28, 30, ASP[1])
    px(img, 29, 29, ASP[2])
    hline(img, 7, 24, 28, ASP[0])
    hline(img, 7, 24, 29, ASP[1])

    # 2. Corner wooden feet (white painted)
    # Left foot (x=3..6, y=28..29)
    px(img, 3, 28, W[0])
    px(img, 4, 28, W[4])
    px(img, 5, 28, W[3])
    px(img, 6, 28, CON[1])
    hline(img, 3, 5, 29, W[0])
    px(img, 6, 29, CON[0])

    # Right foot (x=25..28, y=28..29)
    px(img, 25, 28, W[0])
    px(img, 26, 28, W[2])
    px(img, 27, 28, W[1])
    px(img, 28, 28, CON[0])
    hline(img, 25, 28, 29, CON[0])

    # 3. Top plane of the white wooden bread box (3/4 top-down view, y=2..10)
    # Back raised trim lip
    hline(img, 4, 21, 2, W[0])
    hline(img, 22, 27, 2, CON[1])

    px(img, 3, 3, W[0])
    hline(img, 4, 18, 3, W[6])
    hline(img, 19, 25, 3, W[5])
    hline(img, 26, 27, 3, W[4])
    px(img, 28, 3, CON[1])

    # Side borders and cheek top edges on top plane (y=4..9)
    vline(img, 2, 4, 9, W[0])
    vline(img, 3, 4, 9, W[6])
    vline(img, 4, 4, 9, W[5])
    vline(img, 5, 4, 9, W[3])

    vline(img, 26, 4, 9, W[2])
    vline(img, 27, 4, 9, W[4])
    vline(img, 28, 4, 9, W[3])
    vline(img, 29, 4, 9, CON[1])

    # Flat top wooden boards (x=6..25, y=4..9)
    hline(img, 6, 19, 4, W[3])
    hline(img, 20, 25, 4, W[2])

    hline(img, 6, 16, 5, W[6])
    hline(img, 17, 22, 5, W[5])
    hline(img, 23, 25, 5, W[4])

    hline(img, 6, 15, 6, W[6])
    hline(img, 16, 21, 6, W[5])
    hline(img, 22, 25, 6, W[4])

    # Subtle horizontal wood plank seam across top deck
    hline(img, 6, 14, 7, W[4])
    hline(img, 15, 25, 7, W[3])
    px(img, 11, 7, W[5])

    hline(img, 6, 17, 8, W[5])
    hline(img, 18, 23, 8, W[4])
    hline(img, 24, 25, 8, W[3])

    hline(img, 6, 14, 9, W[6])
    hline(img, 15, 21, 9, W[5])
    hline(img, 22, 25, 9, W[4])

    # Crisp front overhang edge of top board (y=10)
    px(img, 2, 10, W[0])
    hline(img, 3, 19, 10, W[6])
    hline(img, 20, 26, 10, W[5])
    hline(img, 27, 28, 10, W[3])
    px(img, 29, 10, CON[0])

    # 4. Left & right vertical wooden side stiles (y=11..24)
    vline(img, 2, 11, 24, W[0])
    vline(img, 3, 11, 18, W[5])
    vline(img, 3, 19, 24, W[4])
    vline(img, 4, 11, 17, W[4])
    vline(img, 4, 18, 24, W[2])
    px(img, 3, 15, W[4])
    px(img, 3, 21, W[3])

    vline(img, 27, 11, 17, W[2])
    vline(img, 27, 18, 24, W[1])
    vline(img, 28, 11, 18, W[3])
    vline(img, 28, 19, 24, W[2])
    vline(img, 29, 11, 24, CON[0])
    px(img, 28, 16, W[2])
    px(img, 28, 22, W[1])

    # 5. Clean straight lower wooden base apron (y=25..27)
    px(img, 2, 25, W[0])
    hline(img, 3, 18, 25, W[5])
    hline(img, 19, 25, 25, W[4])
    hline(img, 26, 28, 25, W[3])
    px(img, 29, 25, CON[0])

    px(img, 2, 26, W[0])
    hline(img, 3, 15, 26, W[4])
    hline(img, 16, 24, 26, W[3])
    hline(img, 25, 28, 26, W[2])
    px(img, 29, 26, CON[0])
    hline(img, 8, 11, 26, W[3])
    hline(img, 20, 22, 26, W[2])

    px(img, 2, 27, W[0])
    hline(img, 3, 18, 27, W[0])
    hline(img, 19, 28, 27, CON[1])
    px(img, 29, 27, CON[0])

    # 6. Half-open roll-up slatted tambour lid (x=5..26, y=11..17)
    def draw_slat(y, c_left, c_mid, c_right):
        px(img, 5, y, W[1])
        hline(img, 6, 15, y, c_left)
        hline(img, 16, 21, y, c_mid)
        hline(img, 22, 25, y, c_right)
        px(img, 26, y, W[0])

    draw_slat(11, W[2], W[1], W[0])
    draw_slat(12, W[5], W[4], W[3])
    draw_slat(13, W[2], W[1], W[0])
    draw_slat(14, W[6], W[5], W[4])
    draw_slat(15, W[2], W[1], W[0])
    draw_slat(16, W[6], W[5], W[4])

    # Bottom pull-rail outline above open compartment
    hline(img, 5, 16, 17, W[0])
    hline(img, 17, 26, 17, CON[1])

    # 7. Open lower compartment & one long crusty loaf inside (x=5..26, y=18..24)
    # Recessed wooden cabinet interior
    hline(img, 5, 26, 18, WD[0])
    rect(draw, 5, 19, 26, 21, WD[1])
    vline(img, 26, 19, 23, WD[0])
    vline(img, 25, 19, 23, WD[2])
    hline(img, 5, 24, 22, WD[2])
    hline(img, 5, 25, 23, CED[2])
    hline(img, 5, 23, 24, CED[3])
    hline(img, 24, 26, 24, CED[1])

    # One long artisan loaf (batard/baguette, x=6..23, y=18..24), angled slightly left-forward
    hline(img, 9, 21, 18, FW[0])

    # y=19 upper crown
    px(img, 7, 19, FW[0])
    px(img, 8, 19, FW[0])
    hline(img, 9, 17, 19, FW[4])
    hline(img, 18, 21, 19, FW[3])
    px(img, 22, 19, FW[0])

    # y=20 plump sunlit crown
    px(img, 6, 20, FW[0])
    hline(img, 7, 8, 20, FW[4])
    hline(img, 9, 18, 20, FW[5])
    hline(img, 19, 22, 20, FW[4])
    px(img, 23, 20, FW[0])

    # y=21 mid golden crust
    px(img, 6, 21, FW[0])
    hline(img, 7, 16, 21, FW[4])
    hline(img, 17, 22, 21, FW[3])
    px(img, 23, 21, FW[0])

    # y=22 lower golden-brown crust
    px(img, 6, 22, FW[0])
    hline(img, 7, 14, 22, FW[3])
    hline(img, 15, 21, 22, FW[2])
    px(img, 22, 22, FW[1])
    px(img, 23, 22, FW[0])

    # y=23 toasted bottom-side crust + shelf shadow on right
    px(img, 7, 23, FW[0])
    hline(img, 8, 15, 23, FW[2])
    hline(img, 16, 21, 23, FW[1])
    px(img, 22, 23, FW[0])
    px(img, 23, 23, WD[1])

    # y=24 bottom loaf outline resting on shelf
    hline(img, 8, 21, 24, FW[0])
    px(img, 22, 24, WD[1])

    # Four diagonal baker's score slashes across the long loaf
    for sx, c_top, c_mid, c_bot in [
        (9, CRM[5], CRM[6], CRM[4]),
        (12, CRM[5], CRM[6], CRM[4]),
        (15, CRM[5], CRM[6], CRM[4]),
        (18, CRM[4], CRM[5], CRM[3]),
    ]:
        px(img, sx + 2, 19, c_top)
        px(img, sx + 1, 20, c_mid)
        px(img, sx, 21, c_bot)
        px(img, sx + 2, 20, FW[3])

    # 8. Single pretzel-shaped wooden handle on the half-open slatted lid (x=10..20, y=12..16)
    # Subtle 1px drop shadow cast onto the white slats down-right
    px(img, 21, 14, W[2])
    px(img, 21, 15, W[1])
    px(img, 20, 16, W[2])
    px(img, 12, 16, W[3])
    px(img, 13, 16, W[3])
    px(img, 17, 16, W[2])
    px(img, 18, 16, W[2])

    # Pretzel top twin arches (y=12)
    px(img, 11, 12, CED[2])
    px(img, 12, 12, CED[6])
    px(img, 13, 12, CED[5])
    px(img, 14, 12, CED[3])
    px(img, 16, 12, CED[4])
    px(img, 17, 12, CED[5])
    px(img, 18, 12, CED[4])
    px(img, 19, 12, CED[1])

    # Pretzel upper loops & center crossover V-join (y=13; holes at 12..13 and 17..18)
    px(img, 10, 13, CED[1])
    px(img, 11, 13, CED[5])
    px(img, 14, 13, CED[2])
    px(img, 15, 13, CED[1])
    px(img, 16, 13, CED[5])
    px(img, 19, 13, CED[3])
    px(img, 20, 13, CED[0])

    # Pretzel wide open loops & twisted center knot (y=14; holes at 12..14 and 16..18)
    px(img, 10, 14, CED[1])
    px(img, 11, 14, CED[4])
    px(img, 15, 14, CED[5])
    px(img, 19, 14, CED[2])
    px(img, 20, 14, CED[0])

    # Pretzel lower crossed arms & center bottom notch (y=15; hole at 15)
    px(img, 11, 15, CED[1])
    px(img, 12, 15, CED[3])
    px(img, 13, 15, CED[4])
    px(img, 14, 15, CED[4])
    px(img, 16, 15, CED[2])
    px(img, 17, 15, CED[3])
    px(img, 18, 15, CED[2])
    px(img, 19, 15, CED[0])

    # Pretzel dough tail nubs & bottom central loop on pull-rail (y=16)
    px(img, 11, 16, CED[0])
    px(img, 14, 16, CED[1])
    px(img, 15, 16, CED[2])
    px(img, 16, 16, CED[0])
    px(img, 19, 16, CED[0])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-pretzel-bread-box": (draw_pretzel_bread_box(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()