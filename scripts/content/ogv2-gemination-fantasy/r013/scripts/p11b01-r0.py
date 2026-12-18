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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def draw_boot_scraper():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    pave = RAMPS["pavement"]
    steel = RAMPS["steel"]
    soil = RAMPS["soil"]
    cha = RAMPS["cha"]
    asphalt = RAMPS["asphalt"]

    def put(x, y, col):
        if 0 <= x < 32 and 0 <= y < 16:
            px[x, y] = col

    def hline(x0, x1, y, col):
        for x in range(x0, x1 + 1):
            put(x, y, col)

    # 1. Soft opaque contact shadow (shifted bottom-right from top-left light)
    put(3, 15, asphalt[1])
    hline(4, 28, 15, asphalt[0])
    put(29, 15, asphalt[1])
    put(29, 13, asphalt[0])
    put(29, 14, asphalt[0])
    put(30, 6, asphalt[1])
    for y in range(7, 14):
        put(30, y, asphalt[0])

    # 2. Flat granite stone slab in 3/4 top-down view (x=2..29, y=4..14)
    # Back outline of stone slab
    hline(3, 28, 4, pave[0])

    # Top plane of granite slab (y=5..10)
    for y in range(5, 11):
        put(2, y, pave[0])
        put(29, y, pave[0])
        for x in range(3, 29):
            if x <= 15:
                put(x, y, pave[5])
            elif x <= 25:
                put(x, y, pave[4])
            else:
                put(x, y, pave[3])

    # Top-left chiseled bevel highlight
    hline(3, 14, 5, pave[6])
    hline(15, 24, 5, pave[5])
    hline(25, 28, 5, pave[4])
    for y in range(5, 11):
        put(3, y, pave[6])

    # Front lip bevel highlight separating top plane from front vertical face
    hline(3, 15, 10, pave[6])
    hline(16, 25, 10, pave[5])
    hline(26, 28, 10, pave[4])

    # Subtle granite grain speckles & dwarven stone chisel texture on top plane
    put(4, 7, pave[4])
    put(4, 8, pave[4])
    put(6, 9, pave[4])
    put(8, 8, pave[6])
    put(23, 9, pave[3])
    put(25, 8, pave[3])
    put(26, 9, pave[5])

    # Front vertical face of the thick granite slab (y=11..13) + bottom outline (y=14)
    put(2, 11, pave[0])
    put(29, 11, pave[0])
    hline(3, 13, 11, pave[3])
    hline(14, 23, 11, pave[2])
    hline(24, 28, 11, pave[1])
    put(4, 11, pave[4])
    put(5, 11, pave[4])
    put(10, 11, pave[4])

    put(2, 12, pave[0])
    put(29, 12, pave[0])
    hline(3, 11, 12, pave[3])
    hline(12, 21, 12, pave[2])
    hline(22, 28, 12, pave[1])

    # Subtle carved masonry seams / stone wear on front face
    put(8, 11, pave[2])
    put(8, 12, pave[1])
    put(9, 13, pave[1])
    put(22, 11, pave[1])
    put(22, 12, pave[1])

    # Chamfered lower corners at y=13 and bottom outline at y=14
    put(3, 13, pave[0])
    hline(4, 10, 13, pave[2])
    hline(11, 27, 13, pave[1])
    put(28, 13, pave[0])
    hline(3, 28, 14, pave[0])

    # 3. Cast shadows of posts & raised horizontal blade onto the granite top plane
    # Under-blade clearance gap (y=7, x=9..22): left catches peeking light, right is shadowed
    put(9, 7, pave[3])
    put(10, 7, pave[4])
    put(11, 7, pave[3])
    hline(12, 17, 7, pave[2])
    hline(18, 22, 7, pave[1])
    # Cast shadow falling down-right from blade and right post
    hline(20, 23, 8, pave[3])
    put(28, 6, pave[2])
    put(28, 7, pave[1])
    put(28, 8, pave[2])

    # 4. Earthy ochre-brown mud smears caked on the stone around the scraper zone
    # Clumped mud under the center of the blade (y=7)
    put(12, 7, soil[1])
    put(13, 7, soil[0])
    put(14, 7, soil[1])
    put(15, 7, soil[0])
    put(16, 7, soil[1])
    put(17, 7, soil[2])

    # Scraped mud ridge & smears on the open front granite apron (y=8..10)
    put(10, 8, soil[3])
    put(11, 8, soil[2])
    put(12, 8, cha[5])
    put(13, 8, cha[4])
    put(14, 8, soil[2])
    put(15, 8, soil[1])
    put(16, 8, cha[4])
    put(17, 8, soil[2])
    put(18, 8, soil[1])
    put(19, 8, soil[2])
    put(22, 8, soil[3])

    put(8, 9, soil[4])
    put(9, 9, soil[3])
    put(11, 9, soil[3])
    put(12, 9, cha[5])
    put(13, 9, cha[4])
    put(14, 9, soil[3])
    put(15, 9, soil[2])
    put(16, 9, soil[3])
    put(17, 9, cha[4])
    put(18, 9, soil[2])
    put(19, 9, soil[1])
    put(20, 9, soil[3])

    put(7, 10, soil[4])
    put(12, 10, soil[2])
    put(13, 10, cha[4])
    put(14, 10, soil[2])
    put(15, 10, soil[1])
    put(18, 10, soil[3])
    put(19, 10, soil[2])

    # Mud drip/crust spilling onto the upper front stone edge (y=11)
    put(13, 11, soil[1])
    put(14, 11, soil[2])
    put(15, 11, soil[0])
    put(19, 11, soil[1])

    # 5. Horizontal iron scraper blade standing across between the posts (x=9..22, y=2..6)
    hline(9, 22, 2, steel[0])
    # Gleaming honed top scraping bevel (y=3)
    put(9, 3, steel[4])
    hline(10, 15, 3, steel[6])
    hline(16, 20, 3, steel[5])
    hline(21, 22, 3, steel[4])
    # Upper vertical face of iron blade (y=4)
    put(9, 4, steel[1])
    hline(10, 13, 4, steel[4])
    hline(14, 18, 4, steel[3])
    hline(19, 21, 4, steel[2])
    put(22, 4, steel[1])
    # Lower vertical face of iron blade with tiny scraped mud residue (y=5)
    put(9, 5, steel[1])
    hline(10, 11, 5, steel[3])
    put(12, 5, soil[2])
    put(13, 5, steel[2])
    put(14, 5, cha[4])
    put(15, 5, soil[1])
    hline(16, 17, 5, steel[2])
    put(18, 5, soil[2])
    hline(19, 20, 5, steel[2])
    hline(21, 22, 5, steel[1])
    # Crisp bottom edge of elevated iron blade (y=6), leaving y=7 gap beneath
    hline(9, 22, 6, steel[0])

    # 6. Two short iron posts with bolted base flanges anchored into the stone slab
    # Left post (x=5..8, y=1..7, base flange x=4..8 at y=6..7)
    hline(5, 8, 1, steel[0])
    put(5, 2, steel[0])
    put(6, 2, steel[6])
    put(7, 2, steel[5])
    put(8, 2, steel[0])

    put(5, 3, steel[0])
    put(6, 3, steel[5])
    put(7, 3, steel[3])
    put(8, 3, steel[1])

    put(5, 4, steel[0])
    put(6, 4, steel[4])
    put(7, 4, steel[2])
    put(8, 4, steel[0])

    put(5, 5, steel[0])
    put(6, 5, steel[3])
    put(7, 5, steel[2])
    put(8, 5, steel[0])

    put(4, 6, steel[0])
    put(5, 6, steel[5])
    put(6, 6, steel[3])
    put(7, 6, steel[2])
    put(8, 6, steel[0])
    hline(4, 8, 7, steel[0])

    # Right post (x=23..26, y=1..7, base flange x=23..27 at y=6..7)
    hline(23, 26, 1, steel[0])
    put(23, 2, steel[0])
    put(24, 2, steel[5])
    put(25, 2, steel[4])
    put(26, 2, steel[0])

    put(23, 3, steel[1])
    put(24, 3, steel[4])
    put(25, 3, steel[2])
    put(26, 3, steel[0])

    put(23, 4, steel[0])
    put(24, 4, steel[3])
    put(25, 4, steel[2])
    put(26, 4, steel[0])

    put(23, 5, steel[0])
    put(24, 5, steel[3])
    put(25, 5, steel[1])
    put(26, 5, steel[0])

    put(23, 6, steel[0])
    put(24, 6, steel[3])
    put(25, 6, steel[2])
    put(26, 6, steel[1])
    put(27, 6, steel[0])
    hline(23, 27, 7, steel[0])

    return img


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
                raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_boot_scraper()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-dwarven-stone-boot-scraper.png"))


if __name__ == "__main__":
    main()