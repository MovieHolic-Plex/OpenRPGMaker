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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {hex_to_rgba(c)[:3] for shades in PALETTE.values() for c in shades}


def put_row(img: Image.Image, y: int, x_start: int, colors: list[tuple[int, int, int, int]]) -> None:
    for idx, col in enumerate(colors):
        x = x_start + idx
        if 0 <= x < img.width and 0 <= y < img.height:
            img.putpixel((x, y), col)


def draw_twin_sunflower_buds() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    F = [hex_to_rgba(c) for c in PALETTE["foliage"]]
    M = [hex_to_rgba(c) for c in PALETTE["moss"]]
    Y = [hex_to_rgba(c) for c in PALETTE["yellow"]]
    S = [hex_to_rgba(c) for c in PALETTE["soil"]]
    I = [hex_to_rgba(c) for c in PALETTE["ink"]]

    # 1. Soft opaque contact shadow & 3/4 root/soil mound at base
    draw.rectangle([8, 28, 23, 29], fill=I[0])
    draw.rectangle([10, 30, 21, 30], fill=I[0])

    put_row(img, 26, 10, [S[0]] * 12)
    put_row(img, 27, 9, [S[0], S[3], S[4], S[5], S[4], M[2], S[4], S[3], M[1], S[3], S[2], S[2], S[1], S[0]])
    put_row(img, 28, 9, [S[0], S[2], S[3], S[2], S[2], S[3], S[2], S[2], S[1], S[1], S[1], S[1], S[1], S[0]])
    put_row(img, 29, 10, [S[0]] * 12)

    # 2. Broad 3/4 top-down outer sunflower leaves (lit top planes + shaded drooping edges)
    # Upper-left leaf
    put_row(img, 13, 3, [F[0], F[0], F[0], F[0], F[0]])
    put_row(img, 14, 2, [F[0], F[6], F[6], F[5], F[5], F[4]])
    put_row(img, 15, 1, [F[0], F[5], F[5], F[3], F[4], F[3], F[4]])
    put_row(img, 16, 1, [F[0], F[3], F[4], F[4], F[2], F[2], F[0], F[0]])
    put_row(img, 17, 1, [F[0], F[1], F[2], F[1], F[0], F[0]])
    put_row(img, 18, 2, [F[0], F[0], F[0]])

    # Lower-left broad leaf
    put_row(img, 19, 4, [F[0], F[0], F[0], F[0], F[0], F[0]])
    put_row(img, 20, 3, [F[0], F[6], F[6], F[5], F[5], F[4], F[4], F[0]])
    put_row(img, 21, 2, [F[0], F[5], F[5], F[5], F[4], F[3], F[4], F[3], F[4]])
    put_row(img, 22, 1, [F[0], F[4], F[5], F[3], F[4], F[4], F[2], F[2], F[1], F[0], F[0]])
    put_row(img, 23, 1, [F[0], F[2], F[3], F[2], F[2], F[1], F[1], F[0], F[0]])
    put_row(img, 24, 2, [F[0], F[1], F[1], F[0], F[0], F[0]])
    put_row(img, 25, 3, [F[0], F[0]])

    # Upper-right leaf
    put_row(img, 14, 24, [F[0], F[0], F[0], F[0], F[0]])
    put_row(img, 15, 24, [F[5], F[5], F[5], F[4], F[4], F[0]])
    put_row(img, 16, 24, [F[4], F[3], F[4], F[3], F[4], F[3], F[0]])
    put_row(img, 17, 23, [F[0], F[0], F[2], F[2], F[3], F[2], F[2], F[0]])
    put_row(img, 18, 25, [F[0], F[0], F[1], F[1], F[1], F[0]])
    put_row(img, 19, 27, [F[0], F[0], F[0]])

    # Lower-right broad leaf
    put_row(img, 20, 22, [F[0], F[0], F[0], F[0], F[0], F[0]])
    put_row(img, 21, 21, [F[0], F[5], F[5], F[5], F[4], F[4], F[3], F[0]])
    put_row(img, 22, 21, [F[4], F[3], F[5], F[4], F[3], F[4], F[3], F[2], F[0]])
    put_row(img, 23, 20, [F[0], F[2], F[2], F[4], F[4], F[3], F[2], F[3], F[2], F[2], F[0]])
    put_row(img, 24, 21, [F[0], F[0], F[1], F[2], F[2], F[1], F[1], F[2], F[1], F[0]])
    put_row(img, 25, 23, [F[0], F[0], F[0], F[1], F[1], F[0], F[0]])
    put_row(img, 26, 26, [F[0], F[0]])

    # 3. Two thick tall stems leaning away from one shared root crown
    # Left leaning stem
    put_row(img, 11, 7, [F[0], F[5], F[3], F[0]])
    put_row(img, 12, 7, [F[0], F[5], F[4], F[2], F[0]])
    put_row(img, 13, 8, [F[0], F[5], F[3], F[0]])
    put_row(img, 14, 8, [F[0], F[5], F[4], F[2], F[0]])
    put_row(img, 15, 8, [F[0], F[5], F[3], F[2], F[0]])
    put_row(img, 16, 9, [F[0], F[5], F[4], F[2], F[0]])
    put_row(img, 17, 9, [F[0], F[5], F[3], F[2], F[0]])
    put_row(img, 18, 10, [F[0], F[5], F[4], F[2], F[0]])
    put_row(img, 19, 10, [F[0], F[5], F[3], F[2], F[0]])
    put_row(img, 20, 11, [F[0], F[5], F[4], F[2], F[0]])
    put_row(img, 21, 11, [F[0], F[4], F[3], F[2], F[0]])
    put_row(img, 22, 12, [F[0], F[4], F[3], F[2], F[0]])

    # Right leaning stem
    put_row(img, 12, 21, [F[0], F[5], F[3], F[0]])
    put_row(img, 13, 20, [F[0], F[5], F[4], F[2], F[0]])
    put_row(img, 14, 20, [F[0], F[5], F[3], F[0]])
    put_row(img, 15, 19, [F[0], F[5], F[4], F[2], F[0]])
    put_row(img, 16, 19, [F[0], F[4], F[3], F[1], F[0]])
    put_row(img, 17, 18, [F[0], F[5], F[3], F[2], F[0]])
    put_row(img, 18, 18, [F[0], F[4], F[3], F[1], F[0]])
    put_row(img, 19, 17, [F[0], F[5], F[3], F[2], F[0]])
    put_row(img, 20, 17, [F[0], F[4], F[3], F[1], F[0]])
    put_row(img, 21, 16, [F[0], F[4], F[3], F[2], F[0]])
    put_row(img, 22, 16, [F[0], F[4], F[3], F[1], F[0]])

    # United root crown where both stems diverge from one root
    put_row(img, 23, 12, [F[0], F[4], F[3], F[2], F[1], F[3], F[2], F[0]])
    put_row(img, 24, 13, [F[0], F[4], F[3], F[2], F[2], F[1], F[0]])
    put_row(img, 25, 13, [F[0], M[3], F[3], M[2], F[2], M[1], F[0]])
    put_row(img, 26, 13, [S[0], M[2], M[2], S[3], M[1], S[2], S[0]])

    # Seamless petiole joins from outer leaves into stalks
    img.putpixel((8, 15), F[4])
    img.putpixel((11, 21), F[4])
    img.putpixel((23, 15), F[3])
    img.putpixel((23, 16), F[2])
    img.putpixel((20, 22), F[2])

    # 4. Foreshortened front 3/4 leaves & basal shoots for volume
    # Inner-left front leaf
    put_row(img, 16, 12, [F[0], F[0], F[0]])
    put_row(img, 17, 11, [F[5], F[6], F[5], F[5], F[0]])
    put_row(img, 18, 11, [F[0], F[5], F[3], F[4], F[0]])
    put_row(img, 19, 12, [F[0], F[2], F[1], F[0]])
    put_row(img, 20, 13, [F[0], F[0]])

    # Inner-right front leaf
    put_row(img, 18, 19, [F[0], F[0], F[0]])
    put_row(img, 19, 18, [F[5], F[6], F[5], F[4], F[0]])
    put_row(img, 20, 18, [F[0], F[4], F[3], F[2], F[0]])
    put_row(img, 21, 19, [F[0], F[2], F[1], F[0]])
    put_row(img, 22, 20, [F[0], F[0]])

    # Basal shoots framing the root collar
    put_row(img, 24, 9, [F[0], F[0], F[0], F[0]])
    put_row(img, 25, 8, [F[0], F[5], F[5], F[4], F[3], F[3]])
    put_row(img, 26, 8, [F[0], F[2], F[2], F[1], F[0], F[0]])
    put_row(img, 27, 9, [F[0], F[0], F[0]])

    put_row(img, 24, 20, [F[0], F[0], F[0]])
    put_row(img, 25, 19, [F[2], F[4], F[4], F[3], F[0]])
    put_row(img, 26, 19, [F[0], F[0], F[2], F[1], F[0]])
    put_row(img, 27, 21, [F[0], F[0]])

    # 5. Two closed pointed green sunflower buds with tightly wrapped green sepals
    #    and only a thin line of yellow petals peeking right at the pointed tips.
    # Left closed bud (tilted slightly up-left, top-left lit)
    put_row(img, 1, 5, [Y[1], Y[1], Y[0]])
    put_row(img, 2, 4, [F[0], Y[5], Y[4], Y[3], F[0]])
    put_row(img, 3, 3, [F[0], F[6], F[5], Y[3], F[4], F[2], F[0]])
    put_row(img, 4, 3, [F[0], F[6], F[5], F[4], F[3], F[2], F[0]])
    put_row(img, 5, 3, [F[0], F[5], F[6], F[4], F[3], F[2], F[0]])
    put_row(img, 6, 3, [F[0], F[5], F[3], F[5], F[4], F[2], F[1], F[0]])
    put_row(img, 7, 3, [F[0], F[4], F[3], F[4], F[3], F[2], F[1], F[0]])
    put_row(img, 8, 4, [F[0], F[4], F[3], F[3], F[2], F[1], F[0]])
    put_row(img, 9, 5, [F[0], F[3], F[2], F[2], F[1], F[0]])
    put_row(img, 10, 6, [F[0], F[2], F[2], F[1], F[0]])

    # Right closed bud (tilted slightly up-right, top-left lit)
    put_row(img, 2, 24, [Y[1], Y[1], Y[0]])
    put_row(img, 3, 23, [F[0], Y[5], Y[4], Y[3], F[0]])
    put_row(img, 4, 22, [F[0], F[6], F[5], Y[3], F[4], F[2], F[0]])
    put_row(img, 5, 22, [F[0], F[6], F[5], F[4], F[3], F[2], F[0]])
    put_row(img, 6, 21, [F[0], F[5], F[5], F[4], F[3], F[2], F[1], F[0]])
    put_row(img, 7, 21, [F[0], F[5], F[3], F[5], F[3], F[2], F[1], F[0]])
    put_row(img, 8, 21, [F[0], F[4], F[3], F[4], F[3], F[2], F[1], F[0]])
    put_row(img, 9, 21, [F[0], F[4], F[3], F[3], F[2], F[1], F[0]])
    put_row(img, 10, 21, [F[0], F[3], F[2], F[2], F[1], F[0]])
    put_row(img, 11, 21, [F[0], F[2], F[2], F[1], F[0]])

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
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-garden-twin-sunflower-buds"
    img = draw_twin_sunflower_buds()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()