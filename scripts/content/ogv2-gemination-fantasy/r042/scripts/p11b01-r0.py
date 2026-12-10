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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_fa_camp_felt_basin() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def put(x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), rgba)

    def hline(x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
        draw.line([(x1, y), (x2, y)], fill=rgba)

    # 1. Ground contact shadow under inverted hat crown and hanging towel hem
    draw.polygon(
        [(7, 14), (27, 14), (25, 15), (10, 15)],
        fill=c("pavement", 0),
    )
    hline(9, 25, 14, c("ink", 0))
    hline(11, 24, 15, c("ink", 0))

    # 2. Inverted brown felt hat crown resting on the ground (y=10..14, x=8..18)
    draw.polygon(
        [(8, 10), (19, 10), (19, 13), (18, 14), (10, 14), (9, 13), (8, 12)],
        fill=c("wood", 3),
        outline=c("wood", 0),
    )

    # Dark leather hatband right under the overhanging brim + small brass buckle
    put(8, 10, c("darkwood", 0))
    hline(9, 11, 10, c("darkwood", 2))
    put(12, 10, c("yellow", 4))
    put(13, 10, c("yellow", 2))
    hline(14, 17, 10, c("darkwood", 1))
    put(18, 10, c("darkwood", 0))

    # Rounded felt crown front face with top-left lighting and subtle center pinch
    put(8, 11, c("wood", 0))
    put(9, 11, c("wood", 4))
    hline(10, 11, 11, c("wood", 5))
    hline(12, 13, 11, c("wood", 4))
    put(14, 11, c("wood", 2))
    hline(15, 16, 11, c("wood", 3))
    put(17, 11, c("wood", 2))
    put(18, 11, c("wood", 1))

    put(8, 12, c("wood", 0))
    put(9, 12, c("wood", 3))
    hline(10, 11, 12, c("wood", 4))
    hline(12, 13, 12, c("wood", 3))
    hline(14, 16, 12, c("wood", 2))
    hline(17, 18, 12, c("wood", 1))

    put(9, 13, c("wood", 0))
    put(10, 13, c("wood", 2))
    hline(11, 13, 13, c("wood", 3))
    hline(14, 16, 13, c("wood", 2))
    hline(17, 18, 13, c("wood", 1))
    hline(10, 18, 14, c("wood", 0))

    # 3. Wide upturned brown felt brim flaring outward with curled side wings (y=1..9, x=1..30)
    hline(10, 21, 1, c("wood", 0))
    hline(5, 26, 2, c("wood", 0))
    hline(2, 29, 3, c("wood", 0))
    hline(1, 30, 4, c("wood", 0))
    hline(1, 30, 5, c("wood", 0))
    hline(1, 30, 6, c("wood", 0))
    hline(2, 29, 7, c("wood", 0))
    hline(5, 26, 8, c("wood", 0))
    put(9, 9, c("wood", 0))

    # Brim interior shading (curled left/right wings + top-left sunlight + rolled front bevel)
    hline(10, 17, 2, c("wood", 6))
    hline(18, 21, 2, c("wood", 5))

    hline(5, 8, 3, c("cedar", 5))
    put(9, 3, c("wood", 6))
    hline(22, 24, 3, c("wood", 5))
    hline(25, 26, 3, c("wood", 4))

    hline(2, 3, 4, c("cedar", 5))
    hline(4, 5, 4, c("wood", 6))
    hline(6, 7, 4, c("wood", 5))
    hline(24, 27, 4, c("wood", 4))
    hline(28, 29, 4, c("wood", 5))

    put(2, 5, c("cedar", 5))
    hline(3, 4, 5, c("wood", 6))
    hline(5, 6, 5, c("wood", 5))
    put(7, 5, c("wood", 4))
    hline(24, 26, 5, c("wood", 3))
    hline(27, 28, 5, c("wood", 4))
    put(29, 5, c("wood", 3))

    put(2, 6, c("wood", 5))
    hline(3, 5, 6, c("wood", 4))
    hline(6, 7, 6, c("wood", 5))
    hline(24, 27, 6, c("wood", 3))
    hline(28, 29, 6, c("wood", 2))

    hline(5, 7, 7, c("wood", 3))
    hline(8, 9, 7, c("wood", 4))
    put(10, 7, c("wood", 3))
    hline(24, 26, 7, c("wood", 2))

    put(9, 8, c("wood", 3))
    hline(10, 11, 8, c("wood", 5))
    hline(12, 15, 8, c("wood", 6))
    hline(16, 17, 8, c("wood", 5))
    put(18, 8, c("wood", 4))

    hline(10, 14, 9, c("wood", 3))
    hline(15, 18, 9, c("wood", 2))

    # 4. Recessed wet inner felt rim & clear water basin (y=3..7, x=8..23)
    hline(10, 15, 3, c("wood", 1))
    hline(16, 21, 3, c("wood", 2))
    hline(8, 9, 4, c("wood", 1))
    put(22, 4, c("wood", 2))
    put(23, 4, c("wood", 3))
    put(8, 5, c("wood", 1))
    put(23, 5, c("wood", 3))
    put(8, 6, c("wood", 2))
    put(22, 6, c("wood", 3))
    put(10, 7, c("wood", 3))
    put(20, 7, c("wood", 3))

    # Clear water oval with top-left overhang shadow, translucent bottom-right glow, and ripples
    hline(10, 11, 4, c("glass", 1))
    put(12, 4, c("coolwhite", 5))
    put(13, 4, c("glass", 6))
    hline(14, 16, 4, c("glass", 2))
    hline(17, 21, 4, c("glass", 3))

    put(9, 5, c("glass", 1))
    put(10, 5, c("glass", 2))
    put(11, 5, c("glass", 6))
    hline(12, 13, 5, c("glass", 3))
    put(14, 5, c("glass", 4))
    put(15, 5, c("glass", 5))
    put(16, 5, c("glass", 6))
    put(17, 5, c("glass", 5))
    hline(18, 20, 5, c("glass", 4))
    hline(21, 22, 5, c("glass", 3))

    put(9, 6, c("glass", 2))
    hline(10, 11, 6, c("glass", 3))
    hline(12, 13, 6, c("glass", 4))
    put(14, 6, c("glass", 5))
    hline(15, 17, 6, c("glass", 4))
    put(18, 6, c("glass", 5))
    hline(19, 20, 6, c("glass", 5))

    hline(11, 12, 7, c("glass", 4))
    hline(13, 17, 7, c("glass", 5))
    hline(18, 19, 7, c("glass", 4))

    # 5. Folded linen cloth towel draped over the front-right brim (x=19..26, y=6..14)
    draw.rectangle([19, 10, 26, 13], fill=c("white", 4), outline=c("white", 0))

    hline(21, 23, 6, c("white", 0))

    put(20, 7, c("white", 0))
    hline(21, 22, 7, c("white", 6))
    put(23, 7, c("white", 5))
    put(24, 7, c("white", 0))

    put(19, 8, c("white", 0))
    hline(20, 21, 8, c("white", 6))
    put(22, 8, c("white", 4))
    hline(23, 24, 8, c("white", 5))
    put(25, 8, c("white", 0))

    put(19, 9, c("white", 0))
    hline(20, 21, 9, c("white", 5))
    put(22, 9, c("white", 3))
    put(23, 9, c("white", 5))
    put(24, 9, c("white", 4))
    put(25, 9, c("white", 0))

    # Hanging front towel pleats
    put(19, 10, c("white", 0))
    put(20, 10, c("white", 5))
    put(21, 10, c("white", 4))
    put(22, 10, c("white", 2))
    put(23, 10, c("white", 4))
    put(24, 10, c("white", 3))
    put(25, 10, c("white", 1))
    put(26, 10, c("white", 0))

    put(19, 11, c("white", 0))
    hline(20, 21, 11, c("white", 4))
    put(22, 11, c("white", 2))
    put(23, 11, c("white", 4))
    put(24, 11, c("white", 3))
    put(25, 11, c("white", 1))
    put(26, 11, c("white", 0))

    # Woven terracotta camp-towel stripe near the hanging hem
    put(19, 12, c("brick", 1))
    hline(20, 21, 12, c("brick", 5))
    put(22, 12, c("brick", 3))
    put(23, 12, c("brick", 5))
    hline(24, 25, 12, c("brick", 3))
    put(26, 12, c("brick", 1))

    # Pleated lower white hem with 1px wave notch
    put(19, 13, c("white", 0))
    hline(20, 21, 13, c("white", 4))
    put(22, 13, c("white", 0))
    put(23, 13, c("white", 3))
    put(24, 13, c("white", 2))
    put(25, 13, c("white", 1))
    put(26, 13, c("white", 0))

    hline(20, 21, 14, c("white", 0))
    hline(23, 25, 14, c("white", 0))

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-camp-felt-basin"
    sprite = draw_fa_camp_felt_basin()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()