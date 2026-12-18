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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if not (0 <= x < img.width and 0 <= y < img.height):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds")
    img.putpixel((x, y), color)


def set_row(img: Image.Image, x_start: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, c in enumerate(colors):
        set_px(img, x_start + i, y, c)


def draw_falcon_block() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = RAMPS["ink"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    aka = RAMPS["aka"]
    steel = RAMPS["steel"]
    yellow = RAMPS["yellow"]
    leash = RAMPS["floorwood"]
    foliage = RAMPS["foliage"]
    soil = RAMPS["soil"]
    cream = RAMPS["cream"]
    white = RAMPS["white"]
    cha = RAMPS["cha"]

    # 1. Opaque soft contact shadows under grass clump, leash, and feather
    for x in range(12, 19):
        set_px(img, x, 30, ink[0])
    set_px(img, 10, 29, ink[0])
    set_px(img, 19, 29, ink[0])
    set_px(img, 2, 28, ink[0])
    set_px(img, 4, 29, ink[0])
    set_px(img, 5, 30, ink[0])
    set_px(img, 6, 30, ink[0])

    # 2. Grass patch & soil pocket at base where the pointed iron spike is stuck in
    # Left grass blades
    set_px(img, 11, 23, foliage[0])
    set_row(img, 10, 24, [foliage[0], foliage[6], foliage[0]])
    set_row(img, 9, 25, [foliage[0], foliage[6], foliage[5], foliage[5], foliage[0]])
    set_row(img, 9, 26, [foliage[0], foliage[4], foliage[3], foliage[4], foliage[4]])
    set_row(img, 9, 27, [foliage[0], foliage[3], foliage[4], foliage[2], soil[1]])
    set_row(img, 9, 28, [foliage[0], foliage[1], foliage[2], foliage[1], foliage[2]])
    for x in range(11, 14):
        set_px(img, x, 29, foliage[0])

    # Right grass blades
    set_px(img, 18, 23, foliage[0])
    set_row(img, 17, 24, [foliage[0], foliage[5], foliage[0]])
    set_row(img, 17, 25, [foliage[0], foliage[4], foliage[5], foliage[0]])
    set_row(img, 17, 26, [foliage[4], foliage[3], foliage[3], foliage[0]])
    set_row(img, 17, 27, [foliage[3], foliage[2], foliage[2], foliage[0]])
    set_row(img, 17, 28, [foliage[1], foliage[1], foliage[0]])
    set_px(img, 17, 29, foliage[0])
    set_px(img, 18, 29, foliage[0])

    # Central earth divot and foreground turf below the spike point
    set_row(img, 14, 26, [soil[2], soil[1], soil[1]])
    set_row(img, 14, 27, [soil[0], soil[0], soil[0]])
    set_row(img, 14, 28, [foliage[3], soil[1], foliage[2]])
    set_row(img, 14, 29, [foliage[0], foliage[0], foliage[0]])

    # 3. Forged iron base collar & pointed iron spike driven into the grass
    set_row(img, 12, 20, [steel[0], steel[5], steel[5], steel[4], steel[3], steel[1], steel[0]])
    set_row(img, 13, 21, [steel[0], steel[5], steel[4], steel[2], steel[0]])
    set_row(img, 13, 22, [steel[0], steel[5], steel[3], steel[1], steel[0]])
    set_row(img, 13, 23, [steel[0], steel[4], steel[3], steel[1], steel[0]])
    set_row(img, 14, 24, [steel[0], steel[5], steel[0]])
    set_row(img, 14, 25, [steel[0], steel[4], steel[0]])
    set_row(img, 14, 26, [steel[0], steel[3], steel[0]])
    set_px(img, 15, 27, steel[0])

    # Small foreground grass blade overlapping right edge of spike tip to embed it in turf
    set_px(img, 16, 26, foliage[5])
    set_px(img, 16, 27, foliage[3])

    # 4. Short natural log stump body (taller than wide, rugged bark, knot stub, whittled base)
    # Row 9-10: top of log directly under leather cushion overhang shadow
    set_row(img, 10, 9, [wood[0], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[0]])
    set_row(img, 10, 10, [wood[0], wood[3], wood[3], wood[1], wood[2], wood[2], wood[1], wood[2], wood[1], wood[1], wood[0]])
    set_row(img, 10, 11, [wood[0], wood[6], wood[5], wood[2], wood[4], wood[3], wood[2], wood[3], wood[2], wood[1], wood[0]])

    # Rows 12-15: organic bark bulge on left (x=9) + sawn branch knot stub on right (x=20..22)
    set_row(img, 9, 12, [wood[0], wood[5], wood[6], wood[4], wood[1], wood[5], wood[4], wood[1], wood[3], wood[2], wood[1], wood[3], wood[0]])
    set_row(img, 9, 13, [wood[0], wood[5], wood[5], wood[4], wood[1], wood[4], wood[4], wood[1], wood[3], wood[2], wood[2], wood[3], cedar[5], wood[0]])
    set_row(img, 9, 14, [wood[0], wood[4], wood[5], wood[4], wood[2], wood[4], wood[3], wood[1], wood[2], wood[2], wood[1], wood[2], cedar[3], wood[0]])
    set_row(img, 10, 15, [wood[0], wood[5], wood[4], wood[1], wood[4], wood[3], wood[1], wood[3], wood[2], wood[1], wood[1], wood[0]])

    # Rows 16-17: lower rugged bark trunk
    set_row(img, 10, 16, [wood[0], wood[5], wood[4], wood[2], wood[4], wood[3], wood[2], wood[3], wood[2], wood[1], wood[0]])
    set_row(img, 10, 17, [wood[0], wood[4], wood[4], wood[2], wood[3], wood[3], wood[1], wood[2], wood[1], wood[1], wood[0]])

    # Rows 18-19: axe-hewn bottom wood bevel tapering into the iron spike collar
    set_row(img, 10, 18, [wood[0], cedar[5], cedar[4], wood[3], cedar[4], cedar[3], wood[2], cedar[2], cedar[1], wood[1], wood[0]])
    set_row(img, 11, 19, [wood[0], cedar[5], cedar[4], cedar[4], cedar[3], cedar[2], cedar[1], wood[1], wood[0]])

    # 5. Padded russet-leather top (3/4 domed cushion with center tuft dimple and pleated bolster)
    set_row(img, 12, 2, [aka[0]] * 7)
    set_row(img, 10, 3, [aka[0], aka[0], aka[5], aka[5], aka[5], aka[4], aka[4], aka[4], aka[3], aka[0], aka[0]])
    set_row(img, 9, 4, [aka[0], aka[4], aka[6], aka[6], aka[6], aka[5], aka[3], aka[5], aka[5], aka[3], aka[3], aka[2], aka[0]])
    set_row(img, 9, 5, [aka[0], aka[5], aka[5], aka[5], aka[4], aka[2], aka[1], aka[5], aka[4], aka[4], aka[3], aka[2], aka[0]])
    set_row(img, 9, 6, [aka[0], aka[4], aka[5], aka[5], aka[5], aka[4], aka[4], aka[4], aka[3], aka[3], aka[2], aka[2], aka[0]])
    set_row(img, 9, 7, [aka[0], aka[2], aka[3], aka[2], aka[3], aka[3], aka[1], aka[2], aka[2], aka[1], aka[1], aka[1], aka[0]])
    set_row(img, 10, 8, [aka[0], aka[2], aka[2], aka[2], aka[2], aka[2], aka[1], aka[1], aka[1], aka[1], aka[0]])
    set_row(img, 11, 9, [aka[0]] * 9)

    # 6. Metal ring stapled to base + knotted leather leash trailing onto ground
    # Iron staple mounting ring to base of log/collar
    set_px(img, 11, 18, steel[0])
    set_px(img, 11, 19, steel[5])
    set_px(img, 11, 20, steel[2])

    # Brass tether ring at base (x=6..11, y=17..21)
    set_row(img, 7, 17, [yellow[0], yellow[0], yellow[0], yellow[0]])
    set_row(img, 6, 18, [yellow[0], yellow[5], yellow[5], yellow[4], yellow[3]])
    set_row(img, 6, 19, [yellow[0], yellow[5], yellow[0], ink[0], yellow[3]])
    set_row(img, 6, 20, [yellow[0], yellow[4], ink[0], yellow[0], yellow[2]])
    set_row(img, 9, 21, [yellow[2], yellow[1], yellow[0]])
    set_px(img, 10, 22, yellow[0])

    # Leather leash knotted onto bottom-left of ring and curving across ground
    set_row(img, 6, 21, [leash[0], leash[5], leash[4]])
    set_row(img, 6, 22, [leash[0], leash[4], leash[2], leash[0]])
    set_row(img, 5, 23, [leash[0], leash[4], leash[2], leash[0]])
    set_row(img, 4, 24, [leash[0], leash[4], leash[3], leash[0]])
    set_row(img, 3, 25, [leash[0], leash[5], leash[3], leash[0]])
    set_row(img, 2, 26, [leash[0], leash[5], leash[3], leash[0]])
    set_row(img, 2, 27, [leash[0], leash[4], leash[4], leash[3], leash[0]])
    set_row(img, 3, 28, [leash[0], leash[0], leash[4], leash[5], leash[4], leash[3], leash[0]])
    set_row(img, 5, 29, [leash[0], leash[0], leash[3], leash[2], leash[3], leash[0]])
    set_row(img, 7, 30, [leash[0], leash[0], leash[0]])

    # 7. Single barred falcon feather resting beside the perch on the right
    set_row(img, 26, 21, [cha[0], cha[0], cha[0], cha[0]])
    set_row(img, 24, 22, [cha[0], cha[0], cha[4], cream[5], cha[2], cha[2], cha[0]])
    set_row(img, 23, 23, [cha[0], cream[5], cream[6], cha[3], cream[4], cha[3], cha[1], cha[0]])
    set_row(img, 22, 24, [cha[0], cream[5], cha[4], cream[4], cream[5], cream[3], cha[2], cha[0], ink[0]])
    set_row(img, 22, 25, [cha[0], white[5], cream[5], white[6], cha[3], cream[3], cha[0], ink[0]])
    set_row(img, 21, 26, [cream[0], white[5], white[6], cream[5], cream[3], cha[2], cha[0], ink[0]])
    set_row(img, 21, 27, [cream[0], white[6], cream[3], cha[3], cha[0], cha[0], ink[0]])
    set_row(img, 20, 28, [cream[0], cream[5], cream[0], cha[0], cha[0], ink[0]])
    set_row(img, 21, 29, [cream[0], ink[0], ink[0]])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-falcon-block": (draw_falcon_block(), (32, 32)),
    }

    for sprite_id, (sprite_img, size) in sprites.items():
        validate_sprite(sprite_img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()