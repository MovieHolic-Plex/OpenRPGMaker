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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


ALLOWED_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def validate_sprite(img, expected_size):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_elven_pear_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Material ramps
    fw = [hex_to_rgba(c) for c in PALETTE["floorwood"]]  # Golden wood cheeks & handles
    gr = [hex_to_rgba(c) for c in PALETTE["green"]]      # Deep green pleated leather
    br = [hex_to_rgba(c) for c in PALETTE["yellow"]]     # Bronze/brass nozzle & ferrules
    st = [hex_to_rgba(c) for c in PALETTE["steel"]]      # Small wrought-iron nozzle stand
    sh = [hex_to_rgba(c) for c in PALETTE["asphalt"]]    # Opaque soft contact shadow

    def hspan(x1, x2, y, color):
        draw.line([(x1, y), (x2, y)], fill=color)

    def put(x, y, color):
        img.putpixel((x, y), color)

    # 1. Soft opaque ground contact shadow under stand feet, lower pear board, and lower handle
    for x in (1, 3, 5, 7, 14, 20, 24, 25, 26, 27, 28):
        put(x, 15, sh[1])
    for x in (2, 6, 15, 16, 17, 18, 19):
        put(x, 15, sh[0])
    put(13, 14, sh[1])
    put(21, 14, sh[1])
    put(4, 14, sh[0])

    # 2. Small wrought-iron hearth stand cradling the downward-pointing nozzle (x=1..7, y=11..14)
    hspan(1, 7, 13, st[0])
    put(2, 13, st[3])
    hspan(3, 5, 13, st[2])
    put(6, 13, st[1])
    # Two arched iron feet at y=14
    put(1, 14, st[0])
    put(2, 14, st[1])
    put(3, 14, st[0])
    put(5, 14, st[0])
    put(6, 14, st[1])
    put(7, 14, st[0])
    # Upper U-cradle holding the bronze pipe
    put(3, 12, st[3])
    put(4, 12, st[3])
    put(5, 12, st[2])
    put(6, 12, st[0])
    put(5, 11, st[4])

    # 3. Lower golden-wood pear board rim & lower turned handle (separated from upper handle)
    put(10, 10, fw[3])
    put(11, 10, fw[3])
    put(10, 11, fw[0])
    put(11, 11, fw[0])
    put(12, 11, fw[3])
    put(12, 12, fw[0])
    put(13, 12, fw[4])
    put(13, 13, fw[0])
    hspan(14, 17, 13, fw[4])
    hspan(18, 20, 13, fw[3])
    hspan(14, 20, 14, fw[0])
    put(21, 12, fw[3])
    put(21, 13, fw[0])

    # Lower wooden handle (x=22..30, y=11..14) with brass grip ring & rounded pommel
    draw.rectangle([22, 11, 29, 14], fill=fw[0])
    hspan(22, 23, 12, fw[4])
    hspan(24, 25, 12, fw[3])
    put(26, 12, fw[2])
    hspan(22, 23, 13, fw[2])
    hspan(24, 26, 13, fw[1])
    # Brass ferrule band on lower handle at x=27
    put(27, 11, br[0])
    put(27, 12, br[3])
    put(27, 13, br[1])
    put(27, 14, br[0])
    # Rounded wooden pommel knob at x=28..30
    put(28, 12, fw[4])
    put(29, 12, fw[3])
    put(28, 13, fw[2])
    put(29, 13, fw[1])
    put(30, 12, fw[0])
    put(30, 13, fw[0])

    # 4. Deep green pleated leather accordion chamber (x=10..24, y=5..12)
    # Fanning longitudinal accordion folds between upper and lower boards
    put(10, 8, gr[0])
    put(11, 8, gr[1])
    put(10, 9, gr[1])
    hspan(11, 13, 9, gr[3])
    hspan(14, 17, 9, gr[4])
    hspan(18, 20, 9, gr[3])
    put(21, 9, gr[4])

    # Deep accordion fold valley at y=10
    hspan(12, 21, 10, gr[0])
    put(19, 8, gr[1])
    put(20, 8, gr[1])
    put(21, 8, gr[0])
    put(21, 7, gr[3])

    # Second lit accordion pleat ridge at y=11 & dark bottom leather outline at y=12
    put(13, 11, gr[2])
    hspan(14, 18, 11, gr[3])
    hspan(19, 21, 11, gr[2])
    hspan(14, 20, 12, gr[0])

    # Wide-open rear accordion wall & serrated zig-zag bellows teeth (x=22..24, y=5..10)
    # Leaves x=25..30, y=5..10 completely transparent between the two parallel handles
    put(23, 5, gr[0])
    put(22, 6, gr[4])
    put(23, 6, gr[3])
    put(24, 6, gr[0])   # Pleat tooth 1
    put(22, 7, gr[0])
    put(23, 7, gr[0])   # Pleat valley 1
    put(22, 8, gr[4])
    put(23, 8, gr[3])
    put(24, 8, gr[0])   # Pleat tooth 2
    put(22, 9, gr[0])
    put(23, 9, gr[0])   # Pleat valley 2
    put(22, 10, gr[3])
    put(23, 10, gr[2])
    put(24, 10, gr[0])  # Pleat tooth 3

    # 5. Top pear-shaped golden wood cheek in 3/4 top-down view (x=10..22, y=0..8)
    top_spans = {
        10: (5, 7),
        11: (4, 7),
        12: (3, 8),
        13: (2, 8),
        14: (1, 8),
        15: (0, 8),
        16: (0, 8),
        17: (0, 8),
        18: (0, 8),
        19: (0, 7),
        20: (1, 7),
        21: (1, 6),
        22: (2, 5),
    }
    for x, (yt, yb) in top_spans.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                put(x, y, fw[0])
            elif y == yt + 1 and x <= 19:
                put(x, y, fw[5])
            elif y == yb - 1 and x >= 12:
                put(x, y, fw[1] if x >= 16 else fw[2])
            else:
                put(x, y, fw[4] if (x + y) <= 21 else fw[3])

    # Clean planar shading & carved elven recessed panel on the broad pear belly
    put(19, 1, fw[4])
    put(20, 2, fw[3])
    put(21, 2, fw[1])
    put(21, 3, fw[1])
    put(21, 4, fw[1])
    put(22, 3, fw[4])
    put(22, 4, fw[2])
    # Carved elven golden recess lines on top plane
    hspan(16, 18, 3, fw[2])
    put(15, 4, fw[2])
    hspan(16, 18, 4, fw[5])
    put(19, 4, fw[2])
    hspan(16, 18, 5, fw[2])

    # Upper wooden handle (x=23..30, y=1..4) with brass grip ring & rounded pommel
    draw.rectangle([23, 1, 29, 4], fill=fw[0])
    put(23, 2, fw[5])
    hspan(24, 25, 2, fw[4])
    put(26, 2, fw[3])
    put(23, 3, fw[3])
    hspan(24, 25, 3, fw[2])
    put(26, 3, fw[1])
    # Brass ferrule band on upper handle at x=27
    put(27, 1, br[0])
    put(27, 2, br[4])
    put(27, 3, br[1])
    put(27, 4, br[0])
    # Rounded wooden pommel knob at x=28..30
    put(28, 2, fw[5])
    put(29, 2, fw[4])
    put(28, 3, fw[4])
    put(29, 3, fw[2])
    put(30, 2, fw[0])
    put(30, 3, fw[0])

    # 6. Squared bronze hinge collar (x=8..9, y=5..11) & stem-shaped bronze nozzle pointing down-left
    draw.rectangle([8, 5, 9, 11], fill=br[0])
    put(8, 6, br[5])
    put(9, 6, br[4])
    put(8, 7, br[4])
    put(9, 7, br[3])
    put(8, 8, br[3])
    put(9, 8, br[2])
    put(8, 9, br[1])
    put(9, 9, br[1])
    put(8, 10, br[1])
    put(9, 10, br[1])

    # Cylindrical stem-shaped bronze nozzle sloping down-left into the small iron stand (x=2..7)
    # x=7
    put(7, 6, br[0])
    put(7, 7, br[4])
    put(7, 8, br[2])
    put(7, 9, br[0])
    # x=6
    put(6, 7, br[0])
    put(6, 8, br[4])
    put(6, 9, br[2])
    put(6, 10, br[0])
    # x=5 (above steel stand prong at y=11)
    put(5, 8, br[0])
    put(5, 9, br[4])
    put(5, 10, br[2])
    # x=4 (cradled in steel stand at y=12)
    put(4, 9, br[0])
    put(4, 10, br[4])
    put(4, 11, br[1])
    # x=3 (cradled in steel stand at y=12)
    put(3, 10, br[0])
    put(3, 11, br[3])
    # x=2 (nozzle muzzle tip pointing down-left through stand)
    put(2, 10, br[0])
    put(2, 11, br[4])
    put(2, 12, br[1])
    put(2, 13, br[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_elven_pear_bellows()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-elven-pear-bellows.png"), format="PNG")


if __name__ == "__main__":
    main()