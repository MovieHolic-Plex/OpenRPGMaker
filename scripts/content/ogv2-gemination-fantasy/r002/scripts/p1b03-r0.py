import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols}


def set_pixels(img: Image.Image, y: int, spans: list[tuple[int, tuple[int, int, int, int]]]) -> None:
    for x, color in spans:
        img.putpixel((x, y), color)


def draw_folding_camp_stool() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    maple = RAMPS["maple"]    # oxblood leather (0, 1, 2, 3, 4)
    cream = RAMPS["cream"]    # pale stitched edge (3, 5, 6)
    cedar = RAMPS["cedar"]    # ash wood poles (0, 1, 3, 5, 6)
    yellow = RAMPS["yellow"]  # brass pivot (0, 2, 3, 5)
    ink = RAMPS["ink"]        # contact shadow (0, 1)

    # Contact shadows under rear foot (y=13) and front feet (y=14..15)
    draw.rectangle([6, 13, 9, 13], fill=ink[1])
    draw.rectangle([7, 13, 8, 13], fill=ink[0])
    draw.rectangle([1, 15, 4, 15], fill=ink[1])
    draw.rectangle([2, 15, 3, 15], fill=ink[0])
    draw.rectangle([11, 15, 14, 15], fill=ink[1])
    draw.rectangle([12, 15, 13, 15], fill=ink[0])

    # Base triangular oxblood leather seat polygon (3/4 top-down top plane + front lip)
    draw.polygon([(5, 1), (10, 1), (12, 3), (12, 6), (3, 6), (3, 3)], fill=maple[0])

    # Rear ash pole cap at back apex (y=0..1)
    set_pixels(img, 0, [(7, cedar[0]), (8, cedar[0])])
    set_pixels(
        img,
        1,
        [
            (5, maple[0]),
            (6, cedar[0]),
            (7, cedar[6]),
            (8, cedar[5]),
            (9, cedar[0]),
            (10, maple[0]),
        ],
    )

    # Triangular oxblood leather seat interior with top-left light and slight concave dip (y=2..4)
    set_pixels(
        img,
        2,
        [
            (4, maple[0]),
            (5, maple[4]),
            (6, maple[3]),
            (7, maple[3]),
            (8, maple[2]),
            (9, maple[2]),
            (10, maple[1]),
            (11, maple[0]),
        ],
    )
    set_pixels(
        img,
        3,
        [
            (1, cedar[0]),
            (2, cedar[0]),
            (3, maple[0]),
            (4, maple[4]),
            (5, maple[4]),
            (6, maple[3]),
            (7, maple[2]),
            (8, maple[2]),
            (9, maple[2]),
            (10, maple[1]),
            (11, maple[2]),
            (12, maple[0]),
            (13, cedar[0]),
            (14, cedar[0]),
        ],
    )
    set_pixels(
        img,
        4,
        [
            (1, cedar[0]),
            (2, cedar[6]),
            (3, maple[3]),
            (4, maple[3]),
            (5, maple[3]),
            (6, maple[2]),
            (7, maple[1]),
            (8, maple[1]),
            (9, maple[2]),
            (10, maple[1]),
            (11, maple[1]),
            (12, maple[1]),
            (13, cedar[5]),
            (14, cedar[0]),
        ],
    )

    # Stretched front edge with pale stitching and front pole tips (y=5..6)
    set_pixels(
        img,
        5,
        [
            (1, cedar[0]),
            (2, cedar[3]),
            (3, maple[2]),
            (4, cream[6]),
            (5, maple[3]),
            (6, cream[5]),
            (7, maple[2]),
            (8, cream[5]),
            (9, maple[2]),
            (10, cream[3]),
            (11, maple[1]),
            (12, maple[1]),
            (13, cedar[1]),
            (14, cedar[0]),
        ],
    )
    set_pixels(
        img,
        6,
        [
            (2, cedar[0]),
            (3, maple[0]),
            (4, maple[1]),
            (5, maple[1]),
            (6, maple[0]),
            (7, maple[0]),
            (8, maple[0]),
            (9, maple[0]),
            (10, maple[1]),
            (11, maple[0]),
            (12, maple[0]),
            (13, cedar[0]),
        ],
    )

    # Three ash poles (crossed front legs + shaded rear center pole) & gleaming brass pivot (y=7..14)
    set_pixels(
        img,
        7,
        [
            (3, cedar[0]),
            (4, cedar[6]),
            (5, cedar[3]),
            (6, cedar[0]),
            (7, cedar[1]),
            (8, cedar[0]),
            (9, cedar[0]),
            (10, cedar[5]),
            (11, cedar[3]),
            (12, cedar[0]),
        ],
    )
    set_pixels(
        img,
        8,
        [
            (4, cedar[0]),
            (5, cedar[6]),
            (6, cedar[5]),
            (7, yellow[0]),
            (8, yellow[0]),
            (9, cedar[5]),
            (10, cedar[3]),
            (11, cedar[0]),
        ],
    )
    set_pixels(
        img,
        9,
        [
            (5, cedar[0]),
            (6, yellow[0]),
            (7, yellow[5]),
            (8, yellow[3]),
            (9, yellow[0]),
            (10, cedar[0]),
        ],
    )
    set_pixels(
        img,
        10,
        [
            (5, cedar[0]),
            (6, yellow[0]),
            (7, yellow[3]),
            (8, yellow[2]),
            (9, yellow[0]),
            (10, cedar[0]),
        ],
    )
    set_pixels(
        img,
        11,
        [
            (4, cedar[0]),
            (5, cedar[6]),
            (6, cedar[3]),
            (7, cedar[3]),
            (8, cedar[1]),
            (9, cedar[5]),
            (10, cedar[3]),
            (11, cedar[0]),
        ],
    )
    set_pixels(
        img,
        12,
        [
            (3, cedar[0]),
            (4, cedar[6]),
            (5, cedar[3]),
            (6, cedar[0]),
            (7, cedar[1]),
            (8, cedar[0]),
            (9, cedar[0]),
            (10, cedar[5]),
            (11, cedar[3]),
            (12, cedar[0]),
        ],
    )
    set_pixels(
        img,
        13,
        [
            (2, cedar[0]),
            (3, cedar[6]),
            (4, cedar[3]),
            (5, cedar[0]),
            (10, cedar[0]),
            (11, cedar[5]),
            (12, cedar[1]),
            (13, cedar[0]),
        ],
    )
    set_pixels(
        img,
        14,
        [
            (1, cedar[0]),
            (2, cedar[5]),
            (3, cedar[3]),
            (4, cedar[0]),
            (5, ink[1]),
            (10, ink[1]),
            (11, cedar[0]),
            (12, cedar[3]),
            (13, cedar[1]),
            (14, cedar[0]),
        ],
    )

    return img


def draw_boot_scraper() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = RAMPS["steel"]        # forged iron scraper (0, 1, 2, 4, 5)
    darkwood = RAMPS["darkwood"]  # split log bark top plane (0, 1, 2, 4, 5)
    cream = RAMPS["cream"]        # pale front wood grain (0, 2, 4, 5, 6)
    wood = RAMPS["wood"]          # brown mud on blade & clod (0, 1, 3, 4, 5)
    ink = RAMPS["ink"]            # ground contact shadow (0, 1)

    # Soft dark opaque contact shadow along ground base (y=14)
    draw.rectangle([1, 14, 14, 14], fill=ink[1])
    for x in (2, 3, 6, 7, 10, 12, 13):
        img.putpixel((x, 14), ink[0])

    # Straddling iron side legs and raised horizontal scraper blade frame
    draw.rectangle([1, 2, 3, 13], fill=steel[0])
    draw.rectangle([12, 2, 14, 13], fill=steel[0])
    draw.rectangle([2, 1, 13, 4], fill=steel[0])

    # Split log base: 3/4 bark top plane (y=6..8) + arched pale front grain face (y=9..13)
    draw.rectangle([4, 6, 11, 9], fill=darkwood[0])
    draw.rectangle([4, 10, 11, 13], fill=cream[0])

    # Top outline of raised blade + brown mud ridge (y=1)
    set_pixels(
        img,
        1,
        [(x, wood[0] if 6 <= x <= 9 else steel[0]) for x in range(2, 14)],
    )

    # Raised blade top bevel + sunlit brown mud caked on blade (y=2..4)
    set_pixels(
        img,
        2,
        [
            (1, steel[0]),
            (2, steel[5]),
            (3, steel[5]),
            (4, steel[4]),
            (5, steel[4]),
            (6, wood[5]),
            (7, wood[5]),
            (8, wood[4]),
            (9, wood[3]),
            (10, wood[0]),
            (11, steel[4]),
            (12, steel[2]),
            (13, steel[2]),
            (14, steel[0]),
        ],
    )
    set_pixels(
        img,
        3,
        [
            (1, steel[0]),
            (2, steel[4]),
            (3, steel[2]),
            (4, steel[2]),
            (5, steel[1]),
            (6, wood[4]),
            (7, wood[3]),
            (8, wood[3]),
            (9, wood[1]),
            (10, wood[1]),
            (11, steel[1]),
            (12, steel[1]),
            (13, steel[2]),
            (14, steel[0]),
        ],
    )
    set_pixels(
        img,
        4,
        [
            (1, steel[0]),
            (2, steel[4]),
            (3, steel[0]),
            (4, steel[0]),
            (5, steel[0]),
            (6, wood[0]),
            (7, wood[3]),
            (8, wood[1]),
            (9, wood[0]),
            (10, steel[0]),
            (11, steel[0]),
            (12, steel[0]),
            (13, steel[1]),
            (14, steel[0]),
        ],
    )

    # Open pass-through gap under raised blade (x=4..6 and x=9..11 transparent at y=5) + mud drip tip
    set_pixels(
        img,
        5,
        [
            (1, steel[0]),
            (2, steel[4]),
            (3, steel[0]),
            (7, wood[0]),
            (8, wood[0]),
            (12, steel[0]),
            (13, steel[2]),
            (14, steel[0]),
        ],
    )

    # Split log 3/4 top bark plane straddled by left and right iron legs (y=6..8)
    set_pixels(
        img,
        6,
        [(1, steel[0]), (2, steel[4]), (3, steel[1])]
        + [(x, darkwood[0]) for x in range(4, 12)]
        + [(12, steel[0]), (13, steel[2]), (14, steel[0])],
    )
    set_pixels(
        img,
        7,
        [
            (1, steel[0]),
            (2, steel[4]),
            (3, steel[0]),
            (4, darkwood[5]),
            (5, darkwood[5]),
            (6, darkwood[4]),
            (7, darkwood[2]),
            (8, darkwood[2]),
            (9, darkwood[4]),
            (10, darkwood[4]),
            (11, darkwood[2]),
            (12, steel[0]),
            (13, steel[1]),
            (14, steel[0]),
        ],
    )
    set_pixels(
        img,
        8,
        [
            (1, steel[0]),
            (2, steel[2]),
            (3, steel[0]),
            (4, darkwood[4]),
            (5, darkwood[2]),
            (6, darkwood[4]),
            (7, darkwood[2]),
            (8, darkwood[1]),
            (9, darkwood[2]),
            (10, darkwood[2]),
            (11, darkwood[1]),
            (12, steel[0]),
            (13, steel[1]),
            (14, steel[0]),
        ],
    )

    # Pale front wood grain of split log + chunky mud clod caught against front grain (y=9..14)
    set_pixels(
        img,
        9,
        [
            (1, steel[0]),
            (2, steel[2]),
            (3, darkwood[0]),
            (4, darkwood[2]),
            (5, cream[5]),
            (6, cream[6]),
            (7, cream[5]),
            (8, cream[4]),
            (9, cream[4]),
            (10, cream[2]),
            (11, darkwood[1]),
            (12, darkwood[0]),
            (13, steel[1]),
            (14, steel[0]),
        ],
    )
    set_pixels(
        img,
        10,
        [
            (1, steel[0]),
            (2, steel[4]),
            (3, steel[0]),
            (4, cream[5]),
            (5, cream[2]),
            (6, cream[2]),
            (7, cream[5]),
            (8, wood[0]),
            (9, wood[0]),
            (10, cream[4]),
            (11, cream[2]),
            (12, steel[0]),
            (13, steel[2]),
            (14, steel[0]),
        ],
    )
    set_pixels(
        img,
        11,
        [
            (1, steel[0]),
            (2, steel[2]),
            (3, cream[0]),
            (4, cream[6]),
            (5, cream[5]),
            (6, cream[4]),
            (7, wood[0]),
            (8, wood[5]),
            (9, wood[3]),
            (10, wood[0]),
            (11, cream[4]),
            (12, cream[0]),
            (13, steel[1]),
            (14, steel[0]),
        ],
    )
    set_pixels(
        img,
        12,
        [
            (1, steel[0]),
            (2, steel[4]),
            (3, steel[0]),
            (4, cream[4]),
            (5, cream[2]),
            (6, cream[4]),
            (7, wood[0]),
            (8, wood[4]),
            (9, wood[3]),
            (10, wood[1]),
            (11, wood[0]),
            (12, steel[0]),
            (13, steel[2]),
            (14, steel[0]),
        ],
    )
    set_pixels(
        img,
        13,
        [
            (1, steel[0]),
            (2, steel[0]),
            (3, steel[0]),
            (4, cream[0]),
            (5, cream[0]),
            (6, cream[0]),
            (7, wood[0]),
            (8, wood[3]),
            (9, wood[1]),
            (10, wood[0]),
            (11, cream[0]),
            (12, steel[0]),
            (13, steel[0]),
            (14, steel[0]),
        ],
    )
    set_pixels(img, 14, [(8, wood[0]), (9, wood[0])])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-folding-camp-stool": draw_folding_camp_stool(),
        "fa-boot-scraper": draw_boot_scraper(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (16, 16), sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()