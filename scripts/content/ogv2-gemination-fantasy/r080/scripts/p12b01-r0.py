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


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_pear_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    def put(x, y, col):
        px[x, y] = col

    def hspan(x0, x1, y, col):
        draw.line([(x0, y), (x1, y)], fill=col)

    # 1. Soft opaque contact shadow underneath lower handle, pleated belly, and brass collar
    sh_core = c("ink", 0)
    sh_soft = c("pavement", 0)

    put(2, 12, sh_soft)
    hspan(3, 4, 12, sh_core)
    put(5, 12, sh_soft)
    put(6, 13, sh_soft)
    put(7, 14, sh_soft)
    put(8, 14, sh_core)
    put(9, 15, sh_soft)
    hspan(10, 14, 15, sh_core)
    put(15, 15, sh_soft)
    hspan(16, 17, 14, sh_core)
    put(18, 14, sh_soft)
    put(19, 13, sh_soft)
    put(20, 12, sh_soft)
    hspan(21, 22, 11, sh_soft)
    put(23, 10, sh_soft)
    put(24, 10, sh_core)
    put(25, 10, sh_soft)
    put(26, 9, sh_soft)

    # 2. Lower short wooden handle at wide end (left, x=1..6, y=8..12)
    put(1, 9, c("wood", 1))
    put(1, 10, c("wood", 1))
    hspan(2, 6, 8, c("wood", 1))
    hspan(2, 3, 9, c("wood", 6))
    hspan(4, 6, 9, c("wood", 5))
    hspan(2, 4, 10, c("wood", 4))
    put(5, 10, c("wood", 3))
    put(6, 10, c("wood", 4))
    hspan(2, 5, 11, c("wood", 0))
    put(6, 11, c("wood", 2))
    put(6, 12, c("wood", 0))

    # 3. Three pleated brown/ochre leather accordion folds along the front face (x=7..23)
    # Left accordion zig-zag edge (x=7..8)
    put(7, 7, c("floorwood", 0))
    put(7, 8, c("floorwood", 4))   # Fold 1 bulge
    put(7, 9, c("floorwood", 0))   # Valley 1 recessed
    put(7, 10, c("floorwood", 3))  # Fold 2 bulge
    put(7, 11, c("floorwood", 0))  # Valley 2 recessed
    put(7, 12, c("floorwood", 2))  # Fold 3 bulge
    put(7, 13, c("floorwood", 0))

    put(8, 8, c("floorwood", 5))
    put(8, 9, c("floorwood", 1))
    put(8, 10, c("floorwood", 5))
    put(8, 11, c("floorwood", 1))
    put(8, 12, c("floorwood", 4))
    put(8, 13, c("floorwood", 0))

    # Main wide belly leather folds (x=9..15, y=9..14)
    # Fold 1 ridge (y=9)
    hspan(9, 11, 9, c("floorwood", 5))
    hspan(12, 14, 9, c("floorwood", 4))
    put(15, 9, c("floorwood", 3))
    # Crease 1 valley (y=10)
    hspan(9, 13, 10, c("floorwood", 1))
    hspan(14, 15, 10, c("floorwood", 0))
    # Fold 2 ridge (y=11)
    hspan(9, 10, 11, c("floorwood", 5))
    hspan(11, 13, 11, c("floorwood", 4))
    hspan(14, 15, 11, c("floorwood", 3))
    # Crease 2 valley (y=12)
    hspan(9, 12, 12, c("floorwood", 1))
    hspan(13, 15, 12, c("floorwood", 0))
    # Fold 3 ridge (y=13)
    hspan(9, 10, 13, c("floorwood", 4))
    hspan(11, 13, 13, c("floorwood", 3))
    hspan(14, 15, 13, c("floorwood", 2))
    # Bottom outline (y=14)
    hspan(9, 15, 14, c("floorwood", 0))

    # Tapered leather folds toward narrow right nose (x=16..23)
    # x=16..18
    hspan(16, 17, 8, c("floorwood", 4))
    put(18, 8, c("floorwood", 3))
    hspan(16, 17, 9, c("floorwood", 1))
    put(18, 9, c("floorwood", 0))
    hspan(16, 17, 10, c("floorwood", 3))
    put(18, 10, c("floorwood", 2))
    put(16, 11, c("floorwood", 1))
    hspan(17, 18, 11, c("floorwood", 0))
    put(16, 12, c("floorwood", 3))
    hspan(17, 18, 12, c("floorwood", 2))
    hspan(16, 18, 13, c("floorwood", 0))

    # x=19
    put(19, 8, c("floorwood", 3))
    put(19, 9, c("floorwood", 0))
    put(19, 10, c("floorwood", 2))
    put(19, 11, c("floorwood", 1))
    put(19, 12, c("floorwood", 0))

    # x=20..21
    put(20, 7, c("floorwood", 3))
    put(21, 7, c("floorwood", 2))
    hspan(20, 21, 8, c("floorwood", 0))
    put(20, 9, c("floorwood", 2))
    put(21, 9, c("floorwood", 1))
    put(20, 10, c("floorwood", 1))
    put(21, 10, c("floorwood", 0))
    put(20, 11, c("floorwood", 0))

    # x=22..23
    hspan(22, 23, 7, c("floorwood", 2))
    put(22, 8, c("floorwood", 0))
    put(23, 8, c("floorwood", 1))
    put(22, 9, c("floorwood", 1))
    put(23, 9, c("floorwood", 0))
    put(22, 10, c("floorwood", 0))

    # 4. Upper short wooden handle (x=1..6) + Teardrop wooden top board (x=7..23)
    # Upper handle
    put(1, 2, c("cedar", 0))
    put(1, 3, c("cedar", 0))
    hspan(2, 7, 1, c("cedar", 0))
    hspan(2, 3, 2, c("cedar", 6))
    hspan(4, 5, 2, c("cedar", 5))
    hspan(2, 4, 3, c("cedar", 4))
    put(5, 3, c("cedar", 3))
    hspan(2, 5, 4, c("cedar", 0))

    # Handle flare at x=6..7
    put(6, 2, c("cedar", 6))
    put(6, 3, c("cedar", 5))
    put(6, 4, c("cedar", 4))
    put(6, 5, c("cedar", 0))

    put(7, 2, c("cedar", 6))
    put(7, 3, c("cedar", 5))
    put(7, 4, c("cedar", 5))
    put(7, 5, c("cedar", 4))
    put(7, 6, c("cedar", 1))

    # Wide teardrop wooden belly (x=8..15)
    hspan(8, 15, 0, c("cedar", 0))
    # Fill wood base inside x=8..15
    draw.rectangle([8, 1, 15, 7], fill=c("cedar", 5))
    # Top-left lit wood rim highlight
    hspan(8, 12, 1, c("cedar", 6))
    put(8, 2, c("cedar", 6))
    # Subtle wood grain & lower-right board shading
    hspan(8, 9, 4, c("cedar", 4))
    put(15, 2, c("cedar", 4))
    hspan(8, 9, 6, c("cedar", 4))
    hspan(14, 15, 6, c("cedar", 4))
    hspan(9, 12, 7, c("cedar", 4))
    hspan(13, 15, 7, c("cedar", 3))
    # Front rim of top board at x=8..15
    put(8, 7, c("cedar", 1))
    hspan(9, 12, 8, c("cedar", 1))
    hspan(13, 15, 8, c("cedar", 0))

    # Teardrop board taper x=16..23
    # x=16..18 (y=1..7)
    hspan(16, 18, 1, c("cedar", 0))
    draw.rectangle([16, 2, 18, 6], fill=c("cedar", 5))
    put(18, 2, c("cedar", 4))
    put(18, 4, c("cedar", 4))
    hspan(16, 18, 5, c("cedar", 4))
    hspan(16, 18, 6, c("cedar", 3))
    hspan(16, 18, 7, c("cedar", 0))

    # x=19 (y=2..7)
    put(19, 2, c("cedar", 0))
    put(19, 3, c("cedar", 5))
    put(19, 4, c("cedar", 4))
    put(19, 5, c("cedar", 3))
    put(19, 6, c("cedar", 3))
    put(19, 7, c("cedar", 0))

    # x=20..21 (y=2..6)
    hspan(20, 21, 2, c("cedar", 0))
    hspan(20, 21, 3, c("cedar", 4))
    put(20, 4, c("cedar", 4))
    put(21, 4, c("cedar", 3))
    hspan(20, 21, 5, c("cedar", 3))
    hspan(20, 21, 6, c("cedar", 0))

    # x=22..23 (y=3..6)
    hspan(22, 23, 3, c("cedar", 0))
    put(22, 4, c("cedar", 4))
    put(23, 4, c("cedar", 3))
    put(22, 5, c("cedar", 3))
    put(23, 5, c("cedar", 2))
    hspan(22, 23, 6, c("cedar", 0))

    # 5. Painted green pear motif centered on the teardrop wooden board (x=10..18, y=2..6)
    # Plump pear base (x=10..13)
    put(10, 3, c("foliage", 4))
    put(10, 4, c("foliage", 4))
    put(10, 5, c("foliage", 3))

    put(11, 2, c("foliage", 4))
    put(11, 3, c("foliage", 6))  # Top-left pear highlight
    put(11, 4, c("foliage", 5))
    put(11, 5, c("foliage", 4))
    put(11, 6, c("foliage", 2))

    put(12, 2, c("foliage", 4))
    put(12, 3, c("foliage", 5))
    put(12, 4, c("foliage", 5))
    put(12, 5, c("foliage", 3))
    put(12, 6, c("foliage", 2))

    put(13, 2, c("foliage", 3))
    put(13, 3, c("foliage", 5))
    put(13, 4, c("foliage", 4))
    put(13, 5, c("foliage", 3))
    put(13, 6, c("foliage", 1))

    # Narrowed pear neck (x=14..16)
    put(14, 3, c("foliage", 4))
    put(14, 4, c("foliage", 5))
    put(14, 5, c("foliage", 2))

    put(15, 3, c("foliage", 3))
    put(15, 4, c("foliage", 4))
    put(15, 5, c("foliage", 2))

    put(16, 4, c("foliage", 3))

    # Painted brown pear stem (x=17..18)
    put(17, 4, c("wood", 2))
    put(18, 3, c("wood", 3))

    # 6. Short stem-shaped brass collar & tapered nozzle at narrow end (x=24..30)
    # Brass collar / ferrule (x=24..25)
    put(24, 3, c("yellow", 0))
    put(24, 4, c("yellow", 5))  # Specular brass glint
    put(24, 5, c("yellow", 4))
    put(24, 6, c("yellow", 3))
    put(24, 7, c("yellow", 2))
    put(24, 8, c("yellow", 1))
    put(24, 9, c("yellow", 0))

    put(25, 4, c("yellow", 0))
    put(25, 5, c("yellow", 4))
    put(25, 6, c("yellow", 3))
    put(25, 7, c("yellow", 2))
    put(25, 8, c("yellow", 1))
    put(25, 9, c("yellow", 0))

    # Tapered brass nozzle tube (x=26..29)
    hspan(26, 27, 4, c("yellow", 0))
    put(26, 5, c("yellow", 4))
    put(27, 5, c("yellow", 3))
    hspan(26, 27, 6, c("yellow", 2))
    hspan(26, 27, 7, c("yellow", 1))
    hspan(26, 27, 8, c("yellow", 0))

    hspan(28, 29, 5, c("yellow", 0))
    put(28, 6, c("yellow", 4))
    put(29, 6, c("yellow", 3))
    hspan(28, 29, 7, c("yellow", 1))
    hspan(28, 29, 8, c("yellow", 0))

    # Nozzle mouth tip (x=30)
    put(30, 6, c("yellow", 2))
    put(30, 7, c("wood", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_pear_bellows()
    validate_sprite(sprite, (32, 16), allowed_rgb)

    out_path = os.path.join(out_dir, "fa-cider-pear-bellows.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()