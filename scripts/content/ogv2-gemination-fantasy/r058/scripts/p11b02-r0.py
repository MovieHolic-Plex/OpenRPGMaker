import math
import os
import pathlib
import random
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def stamp_rows(img: Image.Image, y_start: int, rows: list[str], ramp_name: str) -> None:
    ramp = RAMPS[ramp_name]
    for dy, row in enumerate(rows):
        if len(row) != img.width:
            raise ValueError(f"Row width mismatch at y={y_start + dy}: {len(row)}")
        y = y_start + dy
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), ramp[int(ch)])


def draw_beech_cupboard() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]
    steel = RAMPS["steel"]
    midori = RAMPS["midori"]

    def px(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        img.putpixel((x, y), col)

    def hline(x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        draw.line([(x1, y), (x2, y)], fill=col)

    def vline(x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        draw.line([(x, y1), (x, y2)], fill=col)

    # 1. Opaque soft contact shadow under root feet and central arch
    contact_shadow = [
        "...........100000001............",  # y=43
        ".100000000000000000000000000001.",  # y=44
        "...100000000011111000000000011..",  # y=45
        ".....1001001........1001001.....",  # y=46
    ]
    stamp_rows(img, 43, contact_shadow, "ink")

    # 2. Broad fan-shaped carved root feet and lower root apron (y=37..45)
    root_feet = [
        "..065.....................430...",  # y=37
        "..0654...................3430...",  # y=38
        ".0651654...............3441430..",  # y=39
        ".0641651543.........2341441330..",  # y=40
        ".06416416545543433443441431330..",  # y=41
        ".05306415420000000002431430320..",  # y=42
        ".0000540530.........0320420000..",  # y=43
        "....0430420.........0320320.....",  # y=44
        "....000.000.........000.000.....",  # y=45
    ]
    stamp_rows(img, 37, root_feet, "cedar")

    # 3. Main cabinet body framing (x=3..27, y=15..36)
    draw.rectangle([3, 15, 27, 36], fill=cedar[4], outline=cedar[0])
    # Overhang cast shadow beneath top cornice (y=15..17)
    hline(4, 26, 15, cedar[1])
    hline(4, 26, 16, cedar[1])
    hline(4, 10, 17, cedar[2])
    hline(11, 26, 17, cedar[1])

    # Outer left and right cabinet structural posts (x=4 and x=26)
    vline(4, 18, 25, cedar[6])
    vline(4, 26, 36, cedar[5])
    px(4, 23, cedar[4])
    px(4, 30, cedar[4])

    vline(26, 18, 24, cedar[4])
    vline(26, 25, 36, cedar[3])
    px(26, 22, cedar[2])
    px(26, 29, cedar[2])

    # 4. Two closed paneled pale-wood doors (y=18..32, split at center x=15)
    # Central vertical door seam
    px(15, 18, cedar[0])
    vline(15, 19, 31, cedar[1])
    px(15, 32, cedar[0])

    # Left Door (x=5..14, y=18..32)
    hline(5, 10, 18, cedar[6])
    hline(11, 14, 18, cedar[5])
    vline(5, 19, 25, cedar[6])
    vline(5, 26, 31, cedar[5])
    vline(14, 19, 31, cedar[5])
    hline(5, 14, 32, cedar[4])

    # Left Door recessed arched panel (x=6..13, y=19..31)
    px(6, 19, cedar[5])
    px(13, 19, cedar[5])
    hline(7, 12, 19, cedar[2])
    vline(6, 20, 25, cedar[2])
    vline(6, 26, 30, cedar[3])
    px(6, 31, cedar[3])
    vline(13, 20, 31, cream[5])
    hline(7, 13, 31, cream[5])

    # Left Door inner pale silver-beech panel (x=7..12, y=20..30)
    for py in range(20, 31):
        for px_i in range(7, 13):
            shade = cream[4] if (px_i + py) < 34 else cream[3]
            px(px_i, py, shade)
    px(7, 20, cedar[3])
    # Subtle pale wood grain streaks on left panel
    vline(8, 21, 25, cream[5])
    vline(9, 24, 28, cream[5])
    vline(10, 22, 26, cream[2])
    vline(11, 26, 29, cream[2])

    # Right Door (x=16..25, y=18..32)
    hline(16, 21, 18, cedar[5])
    hline(22, 25, 18, cedar[4])
    vline(16, 19, 24, cedar[6])
    vline(16, 25, 31, cedar[5])
    vline(25, 19, 31, cedar[4])
    hline(16, 20, 32, cedar[4])
    hline(21, 25, 32, cedar[3])

    # Right Door recessed arched panel (x=17..24, y=19..31)
    px(17, 19, cedar[5])
    px(24, 19, cedar[4])
    hline(18, 23, 19, cedar[2])
    vline(17, 20, 26, cedar[2])
    vline(17, 27, 30, cedar[3])
    px(17, 31, cedar[3])
    vline(24, 20, 31, cream[4])
    hline(18, 24, 31, cream[4])

    # Right Door inner pale silver-beech panel (x=18..23, y=20..30)
    for py in range(20, 31):
        for px_i in range(18, 24):
            if (px_i + py) < 42:
                shade = cream[4]
            elif (px_i + py) < 49:
                shade = cream[3]
            else:
                shade = cream[2]
            px(px_i, py, shade)
    px(18, 20, cedar[3])
    # Subtle pale wood grain streaks on right panel
    vline(19, 21, 25, cream[4])
    vline(20, 25, 29, cream[2])
    vline(22, 22, 26, cream[2])

    # Small mortise hinges on outer door stiles
    for hy in (20, 29):
        px(5, hy, steel[4])
        px(5, hy + 1, steel[1])
        px(25, hy, steel[3])
        px(25, hy + 1, steel[1])

    # Silver elven door handles flanking the center seam
    px(13, 24, steel[6])
    px(13, 25, steel[4])
    px(13, 26, steel[0])

    px(17, 24, steel[6])
    px(17, 25, steel[4])
    px(17, 26, steel[0])

    # 5. Curved wooden mid-rail and bow-front curved green drawer (y=33..40)
    hline(4, 10, 33, cedar[6])
    hline(11, 18, 33, cedar[5])
    hline(19, 25, 33, cedar[4])
    hline(11, 15, 34, cedar[5])
    hline(16, 19, 34, cedar[4])

    curved_drawer = [
        ".....011111.........111110......",  # y=34
        ".....066677111111111554440......",  # y=35
        ".....044556777766655444330......",  # y=36
        ".....022444555554444333220......",  # y=37
        "......0022244443333322200.......",  # y=38
        "........000222222222000.........",  # y=39
        "...........000000000............",  # y=40
    ]
    stamp_rows(img, 34, curved_drawer, "midori")

    # Curved silver pull on the green drawer
    px(13, 37, steel[5])
    px(14, 38, steel[6])
    px(15, 38, steel[6])
    px(16, 38, steel[4])
    px(17, 37, steel[3])
    px(13, 38, midori[1])
    hline(14, 16, 39, midori[1])
    px(17, 38, midori[1])

    # 6. 3/4 Top Plane (y=2..12) + Carved Beech Leaves on Top Edge (y=12..16)
    # Top plane occupies y=2..16 (15px of 44px cupboard height = 34.1%)
    hline(4, 26, 2, cedar[0])
    px(3, 3, cedar[0])
    hline(4, 19, 3, cedar[6])
    hline(20, 26, 3, cedar[5])
    px(27, 3, cedar[0])

    for ty in range(4, 13):
        px(2, ty, cedar[0])
        px(3, ty, cedar[6] if ty < 11 else cedar[5])
        px(27, ty, cedar[4] if ty < 10 else cedar[3])
        px(28, ty, cedar[0])

    # Smooth pale silver-beech tabletop surface (x=4..26, y=4..11)
    hline(4, 12, 4, cream[6])
    hline(13, 22, 4, cream[5])
    hline(23, 26, 4, cream[4])

    for ty in range(5, 11):
        px(4, ty, cream[5] if ty < 9 else cream[4])
        px(26, ty, cream[3] if ty < 8 else cream[2])
        for tx in range(5, 26):
            score = tx + ty * 1.4
            if score < 20.0:
                col = cream[5]
            elif score < 30.5:
                col = cream[4]
            else:
                col = cream[3]
            px(tx, ty, col)

    # Subtle horizontal beech plank seams & wood grain on top plane
    hline(6, 13, 6, cream[3])
    hline(16, 24, 6, cream[3])
    px(10, 6, cream[2])
    px(21, 6, cream[2])
    hline(7, 11, 7, cream[6])

    hline(5, 11, 9, cream[3])
    hline(14, 23, 9, cream[3])
    hline(18, 20, 9, cream[2])
    hline(14, 18, 10, cream[5])

    hline(4, 16, 11, cream[4])
    hline(17, 26, 11, cream[3])

    # Front rim catch-light of tabletop before carved leaf overhang
    hline(5, 14, 12, cream[6])
    hline(16, 24, 12, cedar[5])

    # Carved beech leaves garland sculpting the top front edge & overhang corners (y=12..16)
    leaf_cornice = [
        "..0675.........6.........5540...",  # y=12
        "..062254267652674256542452240...",  # y=13
        "..044331652242543242245133220...",  # y=14
        "...0000104432113112332010000....",  # y=15
        ".........0000..0..0000..........",  # y=16
    ]
    stamp_rows(img, 12, leaf_cornice, "midori")

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_beech_cupboard()
    verify_sprite(sprite, (32, 48))

    out_path = os.path.join(str(out_dir), "fa-elven-silver-beech-cupboard.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()