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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    for shades in PALETTE.values()
    for h in shades
}


def draw_d_handle(img: Image.Image, draw: ImageDraw.ImageDraw, x0: int, glint: str) -> None:
    """Draw one big copper D-shaped tub handle lying flat in 3/4 top-down view (14x16 px)."""
    aka = [hex_to_rgba(c) for c in PALETTE["aka"]]
    stl = [hex_to_rgba(c) for c in PALETTE["steel"]]
    shd = hex_to_rgba(PALETTE["ink"][0])
    glint_px = hex_to_rgba(glint)

    # 1. Opaque ground contact shadow directly beneath plates and flat curved bar
    draw.rectangle([x0 + 2, 6, x0 + 4, 6], fill=shd)
    draw.rectangle([x0 + 5, 5, x0 + 7, 5], fill=shd)
    img.putpixel((x0 + 8, 6), shd)
    img.putpixel((x0 + 13, 10), shd)
    img.putpixel((x0 + 12, 12), shd)
    draw.rectangle([x0 + 10, 13, x0 + 11, 13], fill=shd)
    draw.rectangle([x0 + 5, 14, x0 + 9, 14], fill=shd)
    draw.rectangle([x0 + 2, 15, x0 + 4, 15], fill=shd)

    # 2. Thick curved copper D-bar (top plane + 3/4 front face + dark copper self-outline)
    bar_rows = {
        1: [
            (6, aka[1]), (7, aka[1]), (8, aka[1]), (9, aka[0]),
        ],
        2: [
            (6, aka[5]), (7, aka[6]), (8, glint_px), (9, aka[6]), (10, aka[0]), (11, aka[0]),
        ],
        3: [
            (6, aka[3]), (7, aka[3]), (8, aka[4]), (9, aka[6]), (10, aka[5]), (11, aka[3]), (12, aka[0]),
        ],
        4: [
            (6, aka[0]), (7, aka[0]), (8, aka[2]), (9, aka[4]), (10, aka[6]), (11, aka[4]), (12, aka[0]),
        ],
        5: [
            (8, aka[0]), (9, aka[3]), (10, aka[5]), (11, aka[6]), (12, aka[3]), (13, aka[0]),
        ],
        6: [
            (9, aka[0]), (10, aka[4]), (11, aka[6]), (12, aka[4]), (13, aka[0]),
        ],
        7: [
            (9, aka[0]), (10, aka[4]), (11, aka[5]), (12, aka[4]), (13, aka[0]),
        ],
        8: [
            (9, aka[0]), (10, aka[4]), (11, aka[5]), (12, aka[3]), (13, aka[0]),
        ],
        9: [
            (8, aka[1]), (9, aka[3]), (10, aka[5]), (11, aka[5]), (12, aka[3]), (13, aka[0]),
        ],
        10: [
            (6, aka[1]), (7, aka[1]), (8, aka[4]), (9, aka[5]), (10, aka[5]), (11, aka[3]), (12, aka[0]),
        ],
        11: [
            (6, aka[5]), (7, aka[6]), (8, aka[6]), (9, aka[5]), (10, aka[4]), (11, aka[2]), (12, aka[0]),
        ],
        12: [
            (6, aka[3]), (7, aka[3]), (8, aka[3]), (9, aka[2]), (10, aka[0]), (11, aka[0]),
        ],
        13: [
            (6, aka[0]), (7, aka[0]), (8, aka[0]), (9, aka[0]),
        ],
    }
    for y, cols in bar_rows.items():
        for dx, color in cols:
            img.putpixel((x0 + dx, y), color)

    # 3. Round bolted copper mounting plates at both ends (top end y=0..5, bottom end y=9..14)
    for py in (0, 9):
        # Outer dark copper plate outline (lit top-left aka[1], shaded bottom-right aka[0])
        draw.rectangle([x0 + 1, py + 0, x0 + 3, py + 0], fill=aka[1])
        img.putpixel((x0 + 4, py + 0), aka[0])
        draw.rectangle([x0 + 0, py + 1, x0 + 0, py + 3], fill=aka[1])
        img.putpixel((x0 + 0, py + 4), aka[0])
        draw.rectangle([x0 + 1, py + 5, x0 + 4, py + 5], fill=aka[0])

        # Right collar seam joining circular flange to curved bar
        img.putpixel((x0 + 5, py + 1), aka[1])
        img.putpixel((x0 + 5, py + 2), aka[2])
        img.putpixel((x0 + 5, py + 3), aka[2])
        img.putpixel((x0 + 5, py + 4), aka[0])

        # Flat circular copper top face + 1px 3/4 front rim thickness
        img.putpixel((x0 + 1, py + 1), aka[6])
        img.putpixel((x0 + 2, py + 1), glint_px)
        img.putpixel((x0 + 3, py + 1), aka[6])
        img.putpixel((x0 + 4, py + 1), aka[5])

        img.putpixel((x0 + 1, py + 2), aka[6])
        img.putpixel((x0 + 4, py + 2), aka[5])

        img.putpixel((x0 + 1, py + 3), aka[5])
        img.putpixel((x0 + 4, py + 3), aka[4])

        # Front vertical rim face of the round mounting plate
        img.putpixel((x0 + 1, py + 4), aka[3])
        img.putpixel((x0 + 2, py + 4), aka[2])
        img.putpixel((x0 + 3, py + 4), aka[2])
        img.putpixel((x0 + 4, py + 4), aka[3])

        # Raised steel bolt head in center of plate with steel[0] bottom-right outline/shadow
        img.putpixel((x0 + 2, py + 2), stl[6])
        img.putpixel((x0 + 3, py + 2), stl[4])
        img.putpixel((x0 + 2, py + 3), stl[2])
        img.putpixel((x0 + 3, py + 3), stl[0])


def build_copper_tub_handles() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Two big copper D-shaped tub handles lying flat side by side
    draw_d_handle(img, draw, x0=1, glint=PALETTE["aka"][7])
    draw_d_handle(img, draw, x0=17, glint=PALETTE["aka"][7])
    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-copper-tub-handles"
    img = build_copper_tub_handles()
    validate_sprite(img, (32, 16), sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()