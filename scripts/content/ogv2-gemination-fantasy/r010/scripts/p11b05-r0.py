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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def validate_sprite(img, allowed_rgb):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_knotwood_staff_stool():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = [hex_to_rgba(c) for c in PALETTE["wood"]]
    cedar = [hex_to_rgba(c) for c in PALETTE["cedar"]]
    s_dark = hex_to_rgba(PALETTE["asphalt"][1])
    s_soft = hex_to_rgba(PALETTE["pavement"][1])

    tokens = {
        "0": wood[0],
        "1": wood[1],
        "2": wood[2],
        "3": wood[3],
        "4": wood[4],
        "5": wood[5],
        "c2": cedar[2],
        "c3": cedar[3],
        "c4": cedar[4],
        "c5": cedar[5],
        "c6": cedar[6],
        "s0": s_dark,
        "s1": s_soft,
    }

    # Base seat cylinder block via ImageDraw shapes before wood grain & knot detailing
    draw.rectangle([4, 5, 11, 14], fill=wood[0])
    draw.rectangle([2, 6, 13, 13], fill=wood[0])
    draw.rectangle([1, 7, 14, 12], fill=wood[0])
    draw.rectangle([4, 6, 11, 10], fill=cedar[4])
    draw.rectangle([2, 7, 13, 9], fill=cedar[4])
    draw.rectangle([2, 11, 13, 12], fill=wood[3])
    draw.rectangle([4, 13, 11, 13], fill=wood[2])

    # Explicit pixel map for 3/4 top-down round wooden seat (4-5 rows of top face),
    # thick grained slab edge, three wide-splayed gnarled knotted stick legs,
    # pale curled root-stick feet, and soft opaque contact shadows.
    rows = {
        5:  [".", ".", ".", ".", "1", "1", "1", "1", "0", "0", "0", "0", ".", ".", ".", "."],
        6:  [".", ".", "1", "1", "c6", "c6", "c5", "c5", "c5", "c4", "c4", "c3", "0", "0", ".", "."],
        7:  [".", "1", "c6", "c5", "c5", "c4", "c5", "3", "4", "c4", "c4", "c3", "c3", "c2", "0", "."],
        8:  [".", "1", "c5", "3", "4", "c5", "c4", "c4", "c3", "c4", "c3", "4", "3", "c2", "0", "."],
        9:  [".", "0", "c5", "c5", "c4", "c4", "c3", "c3", "c4", "c4", "c3", "c3", "c2", "c2", "0", "."],
        10: [".", "0", "4", "c4", "c5", "c5", "c5", "c4", "c4", "c4", "c3", "c3", "c2", "2", "0", "."],
        11: [".", "0", "4", "5", "4", "4", "3", "4", "3", "3", "2", "2", "2", "1", "0", "."],
        12: [".", "0", "3", "4", "5", "2", "4", "3", "3", "2", "1", "2", "1", "1", "0", "."],
        13: [".", ".", "0", "0", "3", "3", "3", "2", "2", "2", "1", "1", "0", "0", ".", "."],
        14: [".", ".", "0", "2", "0", "0", "0", "0", "0", "0", "0", "0", "1", "0", ".", "."],
        15: [".", ".", "0", "2", "0", ".", "0", "1", "0", ".", ".", "0", "1", "0", ".", "."],
        16: [".", ".", "0", "4", "0", ".", "0", "2", "0", ".", ".", "0", "3", "0", ".", "."],
        17: [".", "0", "c5", "3", "0", ".", "0", "2", "0", ".", ".", "0", "5", "2", "0", "."],
        18: [".", "0", "2", "c4", "0", ".", "0", "3", "2", "0", ".", "0", "c4", "3", "0", "."],
        19: [".", "0", "4", "0", ".", ".", "0", "4", "1", "0", ".", "0", "4", "5", "0", "."],
        20: [".", "0", "c4", "3", "0", ".", "0", "3", "0", ".", ".", ".", "0", "4", "1", "0"],
        21: [".", "0", "c5", "3", "0", ".", "0", "3", "0", ".", ".", ".", "0", "5", "0", "."],
        22: [".", "0", "c4", "0", ".", "0", "c3", "3", "0", ".", ".", ".", "0", "4", "0", "."],
        23: [".", "0", "4", "0", ".", "0", "c4", "2", "0", ".", ".", ".", "0", "5", "0", "."],
        24: [".", "0", "c4", "0", ".", "0", "0", "0", "0", "s1", ".", ".", "0", "c4", "0", "."],
        25: ["0", "c5", "4", "0", ".", ".", "s0", "s0", "s1", ".", ".", ".", "0", "c4", "3", "0"],
        26: ["0", "c6", "c4", "0", ".", ".", ".", ".", ".", ".", ".", ".", "0", "c5", "c4", "0"],
        27: ["0", "c5", "4", "0", ".", ".", ".", ".", ".", ".", ".", ".", "0", "c4", "3", "0"],
        28: ["0", "c4", "3", "0", ".", ".", ".", ".", ".", ".", ".", ".", "0", "4", "2", "0"],
        29: ["0", "0", "0", "s0", "s1", ".", ".", ".", ".", ".", ".", ".", "s1", "0", "0", "0"],
        30: [".", "s0", "s0", "s1", ".", ".", ".", ".", ".", ".", ".", ".", ".", "s0", "s0", "s1"],
    }

    for y, row in rows.items():
        for x, tok in enumerate(row):
            if tok == ".":
                img.putpixel((x, y), (0, 0, 0, 0))
            else:
                img.putpixel((x, y), tokens[tok])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_knotwood_staff_stool()
    if sprite.size != (16, 32):
        raise ValueError(f"Unexpected sprite size: {sprite.size}")
    validate_sprite(sprite, allowed_rgb)

    out_path = os.path.join(out_dir, "fa-knotwood-staff-stool.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()