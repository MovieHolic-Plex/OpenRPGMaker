import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {
    (r, g, b)
    for cols in PAL.values()
    for (r, g, b, _) in cols
}


def put_rect(px, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = color


def draw_loaf(
    px,
    bx: int,
    slash_variant: int,
    right_shade: bool,
) -> None:
    """Draw one plump 6x8 rounded oval brown bread loaf at x=bx..bx+5, y=13..20."""
    w = PAL["wood"]
    c = PAL["cedar"]

    w0, w1, w2, w3, w4 = w[0], w[1], w[2], w[3], w[4]
    c3, c4, c5, c6 = c[3], c[4], c[5], c[6]

    # Top rounded cap (y=13..14)
    px[bx + 2, 13] = w0
    px[bx + 3, 13] = w0

    px[bx + 1, 14] = w1
    px[bx + 2, 14] = c3
    px[bx + 3, 14] = w3 if right_shade else w4
    px[bx + 4, 14] = w1

    # Main oval loaf body (y=15..19)
    for y in range(15, 20):
        px[bx + 0, y] = w1
        px[bx + 5, y] = w1

    # Base baked golden-brown volume
    rows = {
        15: [c4, c4, c3, w3 if right_shade else w4],
        16: [c4, c4, c3, w3],
        17: [c3, c4, c3, w3],
        18: [c4, c3, w4, w2 if right_shade else w3],
        19: [w4, c3, w3, w2],
    }
    for y, cols in rows.items():
        for i, col in enumerate(cols):
            px[bx + 1 + i, y] = col

    # Diagonal golden flour/crust score slashes so each oval reads clearly as baked bread
    hi_slash = c5 if right_shade else c6
    mid_slash = c4 if right_shade else c5
    if slash_variant == 0:
        px[bx + 2, 15] = hi_slash
        px[bx + 1, 16] = mid_slash
        px[bx + 3, 17] = hi_slash
        px[bx + 2, 18] = mid_slash
    elif slash_variant == 1:
        px[bx + 3, 15] = hi_slash
        px[bx + 2, 16] = mid_slash
        px[bx + 3, 18] = hi_slash
        px[bx + 2, 19] = mid_slash
    else:
        px[bx + 2, 15] = hi_slash
        px[bx + 1, 16] = mid_slash
        px[bx + 3, 17] = mid_slash
        px[bx + 2, 18] = c4

    # Bottom rounded front end tucked behind drawer lip (y=20)
    px[bx + 1, 20] = w1
    px[bx + 2, 20] = w3
    px[bx + 3, 20] = w2
    px[bx + 4, 20] = w1


def make_warming_drawer() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    _ = ImageDraw.Draw(img)

    cop = PAL["aka"]
    stl = PAL["steel"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadows on floor under iron skids and overhanging drawer
    put_rect(px, 2, 26, 4, 26, shd[0])
    px[1, 26] = shd[1]
    put_rect(px, 3, 27, 4, 27, shd[1])

    put_rect(px, 27, 26, 30, 26, shd[0])
    put_rect(px, 27, 27, 29, 27, shd[1])

    put_rect(px, 5, 28, 27, 28, shd[0])
    put_rect(px, 6, 29, 26, 29, shd[1])

    # 2. Low copper cabinet main body & side stiles (x=2..29, y=10..20)
    put_rect(px, 2, 10, 29, 20, cop[4])
    # Outer vertical outlines & bottom cabinet seam
    put_rect(px, 2, 10, 2, 20, cop[0])
    put_rect(px, 29, 10, 29, 20, cop[0])
    put_rect(px, 2, 20, 4, 20, cop[0])
    put_rect(px, 27, 20, 29, 20, cop[0])

    # Upper fascia band under top overhang (y=10..12)
    put_rect(px, 3, 10, 28, 10, cop[1])
    put_rect(px, 3, 11, 17, 11, cop[5])
    put_rect(px, 18, 11, 28, 11, cop[4])
    px[3, 11] = cop[6]
    px[28, 11] = cop[3]

    # Left copper cabinet stile (x=2..4, y=12..19)
    put_rect(px, 3, 12, 3, 17, cop[5])
    put_rect(px, 3, 18, 3, 19, cop[4])
    put_rect(px, 4, 12, 4, 16, cop[4])
    put_rect(px, 4, 17, 4, 19, cop[3])

    # Right copper cabinet stile (x=27..29, y=12..19), with cast shadow from pulled-out drawer
    put_rect(px, 27, 12, 27, 19, cop[2])
    put_rect(px, 28, 12, 28, 16, cop[3])
    put_rect(px, 28, 17, 28, 19, cop[2])

    # Drawer housing upper slot outline (y=12, x=5..26)
    put_rect(px, 5, 12, 26, 12, cop[0])

    # 3. Heavy forged iron skids (left x=1..4, right x=27..30, y=21..25)
    # Left skid with upturned sled-runner toe at x=1
    px[2, 21], px[3, 21], px[4, 21] = stl[0], stl[4], stl[2]
    px[1, 22], px[2, 22], px[3, 22], px[4, 22] = stl[0], stl[5], stl[4], stl[2]
    px[1, 23], px[2, 23], px[3, 23], px[4, 23] = stl[0], stl[4], stl[3], stl[1]
    px[1, 24], px[2, 24], px[3, 24], px[4, 24] = stl[0], stl[3], stl[2], stl[1]
    put_rect(px, 2, 25, 4, 25, stl[0])

    # Right skid (shaded slightly darker on right side)
    px[27, 21], px[28, 21], px[29, 21] = stl[1], stl[3], stl[0]
    px[27, 22], px[28, 22], px[29, 22], px[30, 22] = stl[1], stl[3], stl[4], stl[0]
    px[27, 23], px[28, 23], px[29, 23], px[30, 23] = stl[0], stl[2], stl[3], stl[0]
    px[27, 24], px[28, 24], px[29, 24], px[30, 24] = stl[0], stl[1], stl[2], stl[0]
    put_rect(px, 27, 25, 29, 25, stl[0])

    # 4. Overhanging hammered copper top plane of cabinet (x=1..30, y=2..9)
    put_rect(px, 2, 2, 29, 2, cop[0])
    put_rect(px, 1, 3, 1, 9, cop[0])
    put_rect(px, 30, 3, 30, 9, cop[0])

    # Raised copper outer border of top plane
    put_rect(px, 2, 3, 21, 3, cop[6])
    put_rect(px, 22, 3, 29, 3, cop[5])
    put_rect(px, 2, 4, 2, 8, cop[6])
    put_rect(px, 3, 4, 3, 8, cop[5])
    put_rect(px, 28, 4, 28, 8, cop[4])
    put_rect(px, 29, 4, 29, 8, cop[3])

    # Inset warming top plate (x=4..27, y=4..7)
    put_rect(px, 4, 4, 27, 4, cop[3])
    put_rect(px, 4, 5, 4, 7, cop[3])
    put_rect(px, 5, 5, 16, 7, cop[5])
    put_rect(px, 17, 5, 27, 7, cop[4])

    # Subtle diagonal metallic copper sheen & hammered warmth on top plate
    for sx, sy in [(7, 5), (8, 5), (6, 6), (7, 6), (5, 7), (6, 7), (18, 5), (17, 6), (16, 7)]:
        px[sx, sy] = cop[6]
    px[7, 5] = cop[7]
    px[6, 6] = cop[7]
    for dx_h, dy_h in [(11, 5), (14, 7), (22, 5), (25, 7)]:
        px[dx_h, dy_h] = cop[4] if dx_h < 17 else cop[3]

    # Front top bevel highlight (y=8) & thick overhanging copper slab lip (y=9)
    put_rect(px, 2, 8, 15, 8, cop[7])
    put_rect(px, 16, 8, 24, 8, cop[6])
    put_rect(px, 25, 8, 29, 8, cop[5])

    put_rect(px, 2, 9, 14, 9, cop[5])
    put_rect(px, 15, 9, 23, 9, cop[4])
    put_rect(px, 24, 9, 29, 9, cop[3])

    # 5. Wide pulled-out drawer open top & dark wrought-iron tray (x=5..26, y=13..20)
    # Left drawer side wall
    put_rect(px, 5, 13, 5, 20, cop[0])
    px[6, 13] = cop[3]
    put_rect(px, 6, 14, 6, 16, cop[5])
    put_rect(px, 6, 17, 6, 20, cop[6])

    # Right drawer side wall
    px[25, 13] = cop[2]
    put_rect(px, 25, 14, 25, 17, cop[4])
    put_rect(px, 25, 18, 25, 20, cop[5])
    put_rect(px, 26, 13, 26, 20, cop[0])

    # Dark wrought-iron interior tray liner (x=7..24, y=13..20)
    put_rect(px, 7, 13, 24, 20, stl[0])
    put_rect(px, 7, 16, 7, 20, stl[1])
    put_rect(px, 24, 14, 24, 15, stl[1])
    put_rect(px, 24, 16, 24, 19, stl[2])
    px[24, 20] = stl[1]

    # 6. Row of 3 oval brown bread loaves inside the open drawer from above
    draw_loaf(px, bx=8, slash_variant=0, right_shade=False)
    draw_loaf(px, bx=13, slash_variant=1, right_shade=False)
    draw_loaf(px, bx=18, slash_variant=2, right_shade=True)

    # 7. Plain copper front face of the pulled-out drawer (x=5..26, y=21..27) - no handle/slot
    put_rect(px, 5, 21, 5, 27, cop[0])
    put_rect(px, 26, 21, 26, 27, cop[0])
    put_rect(px, 5, 27, 26, 27, cop[0])

    # Crisp lit top rim of thick drawer front (y=21)
    put_rect(px, 6, 21, 15, 21, cop[7])
    put_rect(px, 16, 21, 22, 21, cop[6])
    put_rect(px, 23, 21, 25, 21, cop[5])

    # Plain beveled solid copper front panel (x=6..25, y=22..26)
    put_rect(px, 6, 22, 16, 25, cop[5])
    put_rect(px, 17, 22, 25, 25, cop[4])

    # Left highlight bevel, right shadow bevel, bottom shadow bevel
    put_rect(px, 6, 22, 6, 25, cop[6])
    put_rect(px, 25, 22, 25, 26, cop[2])
    put_rect(px, 6, 26, 15, 26, cop[3])
    put_rect(px, 16, 26, 24, 26, cop[2])

    # Subtle diagonal metallic sheen on the plain copper drawer front
    for sx, sy in [(8, 22), (9, 22), (7, 23), (8, 23), (7, 24)]:
        px[sx, sy] = cop[6]
    for sx, sy in [(21, 24), (22, 24), (23, 24), (24, 24), (19, 25), (20, 25), (21, 25), (22, 25), (23, 25), (24, 25)]:
        px[sx, sy] = cop[3]

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-dwarven-copper-warming-drawer"
    img = make_warming_drawer()
    verify_sprite(img, (32, 32))
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()