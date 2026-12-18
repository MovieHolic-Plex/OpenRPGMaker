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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def validate_image(img):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_harbor_porters_shoulder_pad():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cedar = RAMP["cedar"]      # Tan canvas cloth ramp
    cream = RAMP["cream"]      # Natural hemp rope & stitch thread ramp
    pavement = RAMP["pavement"]  # Soft ground contact shadow

    def px(x, y, col):
        img.putpixel((x, y), col)

    def hline(x0, x1, y, col):
        draw.line([(x0, y), (x1, y)], fill=col)

    # 1. Soft contact shadow underneath the bolster and rope cinches (shifted bottom-right)
    px(5, 11, pavement[2])
    px(6, 12, pavement[2])
    px(7, 13, pavement[2])
    px(8, 13, pavement[2])
    hline(9, 24, 13, pavement[1])
    px(25, 13, pavement[2])
    px(26, 12, pavement[2])
    px(27, 11, pavement[2])
    px(3, 10, pavement[3])
    px(29, 10, pavement[3])

    # 2. Straight horizontal sausage-shaped tan canvas bolster (x = 6..26, y = 3..12)
    # Top and bottom straight outlines (x = 7..25)
    hline(7, 19, 3, cedar[1])
    hline(20, 25, 3, cedar[0])
    hline(7, 25, 12, cedar[0])

    # Top plane (y = 4..7, 40% of bolster height, top-left lit)
    hline(7, 18, 4, cedar[5])
    hline(19, 25, 4, cedar[4])

    hline(7, 19, 5, cedar[6])
    hline(20, 25, 5, cedar[5])

    hline(7, 22, 6, cedar[5])
    hline(23, 25, 6, cedar[4])

    # 3/4 brow ridge separating top plane from front face
    hline(7, 14, 7, cedar[6])
    hline(15, 21, 7, cedar[5])
    hline(22, 25, 7, cedar[4])

    # Front face (y = 8..11, curving downward into shade)
    hline(7, 21, 8, cedar[4])
    hline(22, 25, 8, cedar[3])

    hline(7, 12, 9, cedar[4])
    hline(13, 22, 9, cedar[3])
    hline(23, 25, 9, cedar[2])

    hline(7, 12, 10, cedar[3])
    hline(13, 25, 10, cedar[2])

    hline(7, 15, 11, cedar[2])
    hline(16, 25, 11, cedar[1])

    # Rounded gathered canvas shoulders at left (x = 6) and right (x = 26)
    px(6, 4, cedar[1])
    px(6, 5, cedar[5])
    px(6, 6, cedar[6])  # Upper gather pleat highlight
    px(6, 7, cedar[4])  # Gather pleat crease
    px(6, 8, cedar[5])  # Lower gather pleat highlight
    px(6, 9, cedar[3])
    px(6, 10, cedar[2])
    px(6, 11, cedar[0])

    px(26, 4, cedar[0])
    px(26, 5, cedar[4])
    px(26, 6, cedar[5])  # Upper gather pleat
    px(26, 7, cedar[3])  # Gather pleat crease
    px(26, 8, cedar[4])  # Lower gather pleat
    px(26, 9, cedar[2])
    px(26, 10, cedar[1])
    px(26, 11, cedar[0])

    # Subtle canvas weave grain & puff crown highlights
    for wx, wy in [(8, 6), (12, 6), (13, 6), (18, 6), (23, 5)]:
        px(wx, wy, cedar[6])
    for wx, wy in [(13, 8), (19, 8), (8, 9)]:
        px(wx, wy, cedar[3])
    px(14, 5, cedar[5])
    px(20, 5, cedar[5])

    # 3. Transverse stitched seams across the bolster (x = 10, 16, 22)
    # Puff bevel shading dipping into each seam on its left (x = 9, 15, 21)
    for sx_left, right_bias in [(9, 0), (15, 0), (21, 1)]:
        px(sx_left, 4, cedar[4 - right_bias])
        px(sx_left, 5, cedar[5 - right_bias])
        px(sx_left, 6, cedar[4])
        px(sx_left, 7, cedar[5 - right_bias])
        px(sx_left, 8, cedar[3])
        px(sx_left, 9, cedar[3 - right_bias])
        px(sx_left, 10, cedar[2])
        px(sx_left, 11, cedar[2 - right_bias])

    # Seam crease + light running-stitch dashes across top plane and front face
    for idx, sx in enumerate([10, 16, 22]):
        is_right = 1 if idx == 2 else 0
        px(sx, 4, cedar[3 - is_right])          # Top crease tuck
        px(sx, 5, cream[6 - is_right])          # Top-plane stitch dash
        px(sx, 6, cedar[3 - is_right])          # Crease gap
        px(sx, 7, cream[5 - is_right])          # Brow stitch dash
        px(sx, 8, cedar[2])                     # Front-face crease gap
        px(sx, 9, cream[4 - is_right])          # Front-face stitch dash
        px(sx, 10, cedar[2 - is_right])         # Lower crease gap
        px(sx, 11, cream[2 - is_right])         # Bottom stitch tuck

    # Lit puff swell rising out of the right side of each seam (x = 11, 17, 23)
    for sx_right, col_top, col_mid in [
        (11, cedar[6], cedar[5]),
        (17, cedar[6], cedar[5]),
        (23, cedar[5], cedar[4]),
    ]:
        px(sx_right, 5, col_top)
        px(sx_right, 6, col_top)
        px(sx_right, 7, col_top)
        px(sx_right, 8, col_mid)

    # 4. Short hemp rope tie at each end
    # Left rope cinch collar (x = 5, y = 5..10)
    px(5, 5, cream[0])
    px(5, 6, cream[5])
    px(5, 7, cream[3])
    px(5, 8, cream[4])
    px(5, 9, cream[1])
    px(5, 10, cream[0])

    # Left knot & short twisted rope tail (x = 1..4, y = 6..9)
    hline(2, 4, 6, cream[0])
    hline(2, 4, 9, cream[0])
    px(4, 7, cream[6])  # Knot top highlight
    px(4, 8, cream[2])  # Knot lower shade
    px(3, 7, cream[4])  # Twisted strand
    px(3, 8, cream[3])
    px(2, 7, cream[5])  # Frayed tip top
    px(2, 8, cream[1])  # Frayed tip bottom
    px(1, 7, cream[0])  # Left tip outline cap
    px(1, 8, cream[0])

    # Right rope cinch collar (x = 27, y = 5..10)
    px(27, 5, cream[0])
    px(27, 6, cream[4])
    px(27, 7, cream[2])
    px(27, 8, cream[3])
    px(27, 9, cream[1])
    px(27, 10, cream[0])

    # Right knot & short twisted rope tail (x = 28..30, y = 6..9)
    hline(28, 29, 6, cream[0])
    hline(28, 29, 9, cream[0])
    px(28, 7, cream[5])  # Knot top
    px(28, 8, cream[2])  # Knot bottom
    px(29, 7, cream[4])  # Rope tail top
    px(29, 8, cream[1])  # Rope tail bottom
    px(30, 7, cream[0])  # Right tip outline cap
    px(30, 8, cream[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-harbor-porters-shoulder-pad"
    img = draw_harbor_porters_shoulder_pad()
    if img.size != (32, 16):
        raise ValueError(f"Expected (32, 16), got {img.size}")
    validate_image(img)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()