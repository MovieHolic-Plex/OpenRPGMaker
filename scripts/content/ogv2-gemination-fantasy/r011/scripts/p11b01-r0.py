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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(shade) for shades in PALETTE.values() for shade in shades
}


def apply_pixel_grid(
    img: Image.Image,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    w, h = img.size
    if len(rows) != h:
        raise ValueError(f"Expected {h} rows, got {len(rows)}")
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch == ".":
                img.putpixel((x, y), (0, 0, 0, 0))
            else:
                img.putpixel((x, y), cmap[ch])


def draw_raven_trap() -> Image.Image:
    """32x16 tilted light-wicker dome cage trap propped on a forked stick over scattered seeds."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Base shapes for shadow, dome mass, and forked prop stick before lattice/seed pixel detailing
    draw.polygon([(3, 14), (11, 11), (23, 11), (28, 14), (20, 15), (6, 15)], fill=col("soil", 1))
    draw.polygon([(2, 12), (4, 5), (10, 2), (15, 2), (23, 6), (23, 8), (8, 13)], fill=col("straw", 3))
    draw.line([(22, 8), (25, 14)], fill=col("wood", 3), width=2)

    cmap = {
        # Light straw wicker dome + top sunlit cream glint
        "t": col("straw", 0),
        "1": col("straw", 1),
        "2": col("straw", 2),
        "3": col("straw", 3),
        "4": col("straw", 4),
        "5": col("straw", 5),
        "6": col("cream", 6),
        # Warm braided wicker bottom rim hoop
        "r": col("cedar", 0),
        "a": col("cedar", 2),
        "b": col("cedar", 3),
        "c": col("cedar", 4),
        "d": col("cedar", 5),
        "e": col("cedar", 6),
        # Open cage lattice holes & ground contact shadow
        "h": col("wood", 0),
        "s": col("soil", 0),
        "g": col("soil", 1),
        "m": col("soil", 2),
        # Y-forked wooden prop stick
        "w": col("wood", 0),
        "u": col("wood", 2),
        "v": col("wood", 3),
        "x": col("wood", 4),
        "z": col("wood", 5),
        # Scattered seeds under and leading into the propped cage
        "Y": col("yellow", 5),
        "y": col("yellow", 4),
        "j": col("yellow", 3),
        "p": col("cream", 5),
    }

    rows = [
        "................................",
        "..........ttt...................",
        "........tt653ttt................",
        "......tt65432443ttt.............",
        ".....t564h434433h32tt...........",
        "....t56h45544h33h3222tt.........",
        "...t55654h4h434433h2221tw.......",
        "...t5h4h4444333h3h32bbaazw......",
        "..t54h45444h4h3h3bbawzrrxw......",
        "..t5544h4h4h33cbbrrr1wzxvw......",
        "..t4h4h44h3ccbrrrhh11twzvw......",
        "..r44343dccrrrhh1ssysswxvw......",
        "..reedddrrrhh1sspsssYsswxuw..y..",
        "...rrrrrsssYjssYjsspsYswxuwgYg..",
        "...ggggssssssyssspjssggswwggg...",
        "......mmmmgggggggggggmmmmm......",
    ]
    apply_pixel_grid(img, rows, cmap)
    return img


def draw_tooth_stool() -> Image.Image:
    """16x16 white molar tooth stool in 3/4 view with four top bumps and two thick roots."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Base crown and root blocks before pixel-precise cusp, fissure, and outline shading
    draw.rectangle([2, 2, 13, 8], fill=col("white", 4))
    draw.rectangle([2, 9, 6, 13], fill=col("white", 3))
    draw.rectangle([9, 9, 13, 13], fill=col("white", 2))

    cmap = {
        "o": col("white", 0),
        "1": col("white", 1),
        "2": col("white", 2),
        "3": col("white", 3),
        "4": col("white", 4),
        "5": col("white", 5),
        "6": col("white", 6),
        "k": col("concrete", 0),
        "s": col("pavement", 0),
        "c": col("pavement", 1),
    }

    rows = [
        "................",
        "...oooo..oook...",
        "..o6654oo4654k..",
        ".o565432235543k.",
        ".o432221122233k.",
        ".o566542235653k.",
        ".o455543234542k.",
        ".o344332123321k.",
        "..o3432112321k..",
        "..o3432ks2221k..",
        "..o342k..k231k..",
        "..o342k..k121k..",
        "..k332k..k121k..",
        "..k22k....k11k..",
        "..ckksc..cskksc.",
        "...ssc....cssc..",
    ]
    apply_pixel_grid(img, rows, cmap)
    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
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
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-raven-trap", (32, 16), draw_raven_trap()),
        ("fa-tooth-stool", (16, 16), draw_tooth_stool()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()