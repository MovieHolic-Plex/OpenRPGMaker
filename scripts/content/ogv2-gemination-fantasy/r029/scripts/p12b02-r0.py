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


def build_allowed_rgb():
    allowed = set()
    for ramp in PALETTE.values():
        for hex_color in ramp:
            rgba = hex_to_rgba(hex_color)
            allowed.add(rgba[:3])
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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_storm_anchor():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    S = [hex_to_rgba(c) for c in PALETTE["ibushi"]]  # Grey stone ramp (0..7)
    R = [hex_to_rgba(c) for c in PALETTE["cha"]]     # Thick hemp rope ramp (0..7)
    D = [hex_to_rgba(c) for c in PALETTE["cream"]]   # Sand ramp (0..6)
    G = [hex_to_rgba(c) for c in PALETTE["soil"]]    # Deep contact shadow shades (0..5)

    def put(x, y, color):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = color

    def hline(x1, x2, y, color):
        for x in range(x1, x2 + 1):
            put(x, y, color)

    def set_row(x_start, y, colors):
        for i, c in enumerate(colors):
            if c is not None:
                put(x_start + i, y, c)

    # -------------------------------------------------------------------------
    # 1. Sand drift & opaque contact shadow at the planted base (3/4 top-down)
    # -------------------------------------------------------------------------
    set_row(6, 24, [D[0], D[3], D[4], D[4], D[0]])
    set_row(4, 25, [D[0], D[4], D[5], D[5], D[4], D[3]])
    set_row(3, 26, [D[0], D[4], D[5], D[4], D[4], D[3], D[3], D[4], D[3], D[2], D[2], D[1]])
    set_row(3, 27, [D[0], D[3], D[4], D[3], D[3], D[3], D[2], D[2], G[1], G[1]])
    set_row(4, 28, [D[0], D[2], D[2], D[2], D[1], D[1], D[0], G[1], G[1]])
    set_row(27, 28, [G[1], D[1], D[0]])
    set_row(6, 29, [D[0], D[0], D[1], D[1], D[1], D[0], G[0], G[0], G[0], G[0], G[0]])
    set_row(27, 29, [G[0], D[0]])
    set_row(15, 30, [D[0], D[0], G[0], G[0], G[0], G[0], G[0], G[0], G[0], G[0], G[0], D[0], D[0]])

    # -------------------------------------------------------------------------
    # 2. Tall grey stone anchor standing upright & tapered toward the bottom
    #    Top plane: y = 1..7 (~27% of stone height), Front face: y = 8..25
    # -------------------------------------------------------------------------
    # Top plane (y = 1..7)
    hline(7, 17, 1, S[0])
    set_row(6, 2, [S[0], S[6], S[6], S[6], S[6], S[6], S[5], S[5], S[5], S[5], S[5], S[0]])
    set_row(6, 3, [S[0], S[6], S[6], S[6], S[6], S[5], S[5], S[5], S[5], S[5], S[5], S[4], S[0]])
    set_row(6, 4, [S[0], S[6], S[6], S[6], S[5], S[5], S[5], S[3], S[4], S[5], S[4], S[4], S[0]])
    set_row(6, 5, [S[0], S[6], S[6], S[5], S[5], S[5], S[5], S[5], S[3], S[5], S[4], S[4], S[0]])
    set_row(6, 6, [S[0], S[5], S[5], S[5], S[5], S[5], S[5], S[5], S[5], S[4], S[4], S[4], S[0]])
    # Crisp front-top ridge separating top plane from front face
    set_row(6, 7, [S[0], S[7], S[7], S[7], S[6], S[6], S[6], S[6], S[6], S[5], S[5], S[3], S[0]])

    # Upper front face (y = 8..14, width = 13px: x = 6..18)
    for y in range(8, 15):
        set_row(6, y, [S[0], S[5], S[4], S[4], S[4], S[4], S[4], S[3], S[3], S[3], S[3], S[2], S[0]])

    # Subtle weathered stone nick on upper-left cheek
    put(7, 11, S[4])
    put(8, 11, S[3])
    put(8, 12, S[5])

    # Taper section 1 (y = 15..17, width = 11px: x = 7..17)
    for y in range(15, 18):
        set_row(7, y, [S[0], S[5], S[4], S[4], S[4], S[4], S[3], S[3], S[3], S[2], S[0]])

    # Chisel crack detail on mid face
    put(9, 16, S[2])
    put(10, 16, S[3])
    put(11, 16, S[3])
    put(9, 17, S[5])
    put(10, 17, S[5])

    # Taper section 2 (y = 18..20, width = 9px: x = 8..16)
    for y in range(18, 21):
        set_row(8, y, [S[0], S[4], S[4], S[4], S[3], S[3], S[2], S[1], S[0]])

    # Weathered pit on lower-mid face
    put(12, 19, S[2])
    put(13, 19, S[1])
    put(12, 20, S[4])

    # Taper section 3 (y = 21..23, width = 7px: x = 9..15)
    for y in range(21, 24):
        set_row(9, y, [S[0], S[4], S[4], S[3], S[2], S[1], S[0]])

    # Taper section 4 entering the sand mound (y = 24..25, width = 5px: x = 10..14)
    set_row(10, 24, [S[0], S[4], S[3], S[2], S[0]])
    set_row(10, 25, [S[0], S[3], S[2], S[1], S[0]])
    # Irregular sand overlap across planted foot at y = 26
    set_row(9, 26, [D[3], D[4], S[2], D[3], S[1], D[2]])

    # -------------------------------------------------------------------------
    # 3. Single upper hole carved through the slab (y = 9..14, x = 9..14)
    # -------------------------------------------------------------------------
    set_row(9, 9, [S[4], S[2], S[1], S[1], S[1], S[2]])
    set_row(9, 10, [S[3], S[0], S[0], S[0], R[0], R[0]])
    set_row(9, 11, [S[2], S[0], (0, 0, 0, 0), (0, 0, 0, 0), R[0]])
    set_row(9, 12, [S[2], S[0], (0, 0, 0, 0), (0, 0, 0, 0), R[0]])
    set_row(9, 13, [S[3], S[0], S[0], S[0], R[0]])
    set_row(9, 14, [S[4], S[5], S[6], S[6], R[0]])

    # -------------------------------------------------------------------------
    # 4. Thick rope tied through the hole, hanging down, and coiled at its foot
    # -------------------------------------------------------------------------
    # Hitch knot tied through right side of hole & wrapped around right stone edge
    set_row(13, 10, [R[0], R[0], R[0], R[0], R[0], R[0]])
    set_row(13, 11, [R[0], R[6], R[7], R[6], R[5], R[4], R[0]])
    set_row(13, 12, [R[0], R[7], R[6], R[5], R[2], R[6], R[5], R[0]])
    set_row(13, 13, [R[0], R[5], R[2], R[0], R[7], R[6], R[4], R[0]])
    set_row(13, 14, [R[0], R[2], R[0], R[5], R[6], R[5], R[2], R[0]])
    set_row(16, 15, [R[0], R[4], R[6], R[4], R[0]])

    # Hanging thick twisted rope segment (with visible gap beside tapered stone)
    set_row(17, 16, [R[0], R[6], R[5], R[2], R[0]])
    set_row(18, 17, [R[0], R[5], R[2], R[0]])
    set_row(18, 18, [R[0], R[7], R[5], R[0]])
    set_row(18, 19, [R[0], R[6], R[4], R[2], R[0]])
    set_row(19, 20, [R[0], R[5], R[2], R[0]])
    set_row(19, 21, [R[0], R[6], R[5], R[0]])

    # Thick multi-loop coiled rope resting on the sand at the anchor's foot (3/4 view)
    set_row(18, 22, [R[0], R[0], R[6], R[5], R[0], R[0], R[0]])
    set_row(16, 23, [R[0], R[0], R[6], R[7], R[6], R[2], R[6], R[6], R[5], R[0], R[0]])
    set_row(15, 24, [R[0], R[6], R[7], R[5], R[2], R[0], R[2], R[2], R[4], R[5], R[6], R[4], R[0]])
    set_row(14, 25, [R[0], R[6], R[5], R[2], R[6], R[5], R[0], D[1], R[0], R[5], R[4], R[2], R[5], R[4], R[0]])
    set_row(14, 26, [R[0], R[5], R[4], R[2], R[6], R[7], R[6], R[5], R[2], R[5], R[4], R[2], R[5], R[2], R[0]])
    set_row(13, 27, [R[0], R[6], R[5], R[6], R[7], R[6], R[2], R[7], R[6], R[5], R[6], R[5], R[4], R[4], R[2], R[0]])
    set_row(13, 28, [R[0], R[2], R[0], R[0], R[4], R[5], R[4], R[2], R[4], R[4], R[2], R[4], R[2], R[2], R[0]])
    hline(17, 26, 29, R[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_storm_anchor()
    validate_sprite(sprite, (32, 32), allowed_rgb)

    out_path = os.path.join(out_dir, "fa-stone-storm-anchor.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()