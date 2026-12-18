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


def build_allowed_rgbs() -> set[tuple[int, int, int]]:
    allowed = set()
    for ramp in PALETTE.values():
        for hex_color in ramp:
            r, g, b, _ = hex_to_rgba(hex_color)
            allowed.add((r, g, b))
    return allowed


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], allowed_rgbs: set[tuple[int, int, int]]) -> None:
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
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(f"Palette violation RGB {(r, g, b)} at ({x}, {y})")


def hspan(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x1, y), (x2, y)], fill=color)


def set_pixels(img: Image.Image, coords: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    for x, y in coords:
        img.putpixel((x, y), color)


def draw_sunken_copper_funnel() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    copper = [hex_to_rgba(c) for c in PALETTE["orange"]]
    mud = [hex_to_rgba(c) for c in PALETTE["soil"]]
    pit_dark = hex_to_rgba(PALETTE["wood"][0])
    shadow_deep = hex_to_rgba(PALETTE["darkwood"][0])

    # 1. Grounded contact shadow beneath the clay/mud mound (opaque dark shades)
    hspan(draw, 5, 19, 15, pit_dark)
    hspan(draw, 6, 11, 15, shadow_deep)
    hspan(draw, 13, 16, 15, shadow_deep)
    set_pixels(img, [(2, 14), (22, 14), (23, 14), (24, 14), (1, 13), (26, 13), (27, 12)], pit_dark)
    set_pixels(img, [(20, 14), (21, 14), (25, 13)], shadow_deep)

    # 2. Mud / clay mound silhouette & 3/4 top-down volume (top plane + textured front face)
    hspan(draw, 1, 2, 8, mud[0])
    hspan(draw, 13, 24, 8, mud[0])
    hspan(draw, 1, 3, 9, mud[0])
    hspan(draw, 10, 26, 9, mud[0])
    draw.rectangle([(1, 10), (27, 11)], fill=mud[0])
    hspan(draw, 1, 26, 12, mud[0])
    hspan(draw, 2, 24, 13, mud[0])
    hspan(draw, 3, 19, 14, mud[0])

    # Front face depth of mud mound (y = 12..14)
    hspan(draw, 8, 9, 14, mud[1])
    hspan(draw, 3, 22, 13, mud[1])
    set_pixels(img, [(5, 13), (6, 13), (11, 13), (16, 13)], mud[2])

    hspan(draw, 2, 20, 12, mud[2])
    hspan(draw, 21, 25, 12, mud[1])
    set_pixels(img, [(4, 12), (5, 12), (8, 12), (9, 12)], mud[3])
    set_pixels(img, [(12, 12), (17, 12), (18, 12)], mud[1])

    # Top plane of mud mound + displaced clay ridges around the embedded funnel (y = 9..11)
    hspan(draw, 2, 20, 11, mud[3])
    hspan(draw, 3, 9, 11, mud[4])
    img.putpixel((7, 11), mud[5])
    set_pixels(img, [(15, 11), (18, 11), (19, 11), (21, 11), (22, 11), (24, 11)], mud[2])
    set_pixels(img, [(23, 11), (25, 11), (26, 11)], mud[1])

    hspan(draw, 2, 3, 10, mud[4])
    hspan(draw, 4, 9, 10, mud[0])  # Wet contact pocket directly under the mouth
    hspan(draw, 10, 21, 10, mud[3])
    hspan(draw, 10, 13, 10, mud[4])
    img.putpixel((12, 10), mud[5])
    hspan(draw, 18, 19, 10, mud[4])
    hspan(draw, 22, 24, 10, mud[2])
    hspan(draw, 25, 26, 10, mud[1])

    img.putpixel((2, 9), mud[4])
    img.putpixel((3, 9), mud[3])
    hspan(draw, 13, 16, 9, mud[4])  # Displaced clay clod pushed up over mid-cone
    img.putpixel((14, 9), mud[5])
    img.putpixel((17, 9), mud[3])
    hspan(draw, 21, 22, 9, mud[3])
    hspan(draw, 23, 24, 9, mud[2])  # Cast shadow under overhanging bent spout

    # 3. Conical copper body (half-sunk into the mud mound) & raised collar seam
    hspan(draw, 10, 13, 2, copper[0])
    hspan(draw, 14, 16, 3, copper[0])
    hspan(draw, 17, 19, 4, copper[0])
    img.putpixel((20, 5), copper[0])

    # Cone metallic shading (top-left light on upper plane, warm mid-copper front, dark base)
    hspan(draw, 12, 13, 3, copper[4])
    hspan(draw, 12, 14, 4, copper[5])
    hspan(draw, 15, 16, 4, copper[4])

    img.putpixel((12, 5), copper[3])
    hspan(draw, 13, 15, 5, copper[5])
    hspan(draw, 16, 19, 5, copper[4])

    hspan(draw, 12, 18, 6, copper[3])
    img.putpixel((19, 6), copper[2])  # Groove beside collar
    img.putpixel((20, 6), copper[5])  # Collar highlight

    hspan(draw, 12, 18, 7, copper[2])
    img.putpixel((19, 7), copper[1])
    img.putpixel((20, 7), copper[3])

    # Lower cone edge dipping beneath the displaced mud clod at x = 13..17
    hspan(draw, 11, 12, 8, copper[1])
    hspan(draw, 18, 19, 8, copper[1])
    img.putpixel((20, 8), copper[0])

    # 4. Narrow emerging neck & upward-bent narrow spout poking out at the back-right
    hspan(draw, 21, 24, 5, copper[0])
    hspan(draw, 21, 24, 6, copper[4])
    hspan(draw, 21, 22, 7, copper[3])
    hspan(draw, 23, 24, 7, copper[2])

    # Upward-angled spout bend (x = 25..30, y = 3..7)
    hspan(draw, 25, 26, 4, copper[0])
    hspan(draw, 27, 29, 3, copper[0])
    hspan(draw, 25, 26, 5, copper[4])
    hspan(draw, 27, 28, 4, copper[5])
    img.putpixel((29, 4), pit_dark)   # Narrow spout tip opening
    img.putpixel((30, 4), copper[0])  # Outer tip rim
    hspan(draw, 25, 26, 6, copper[3])
    hspan(draw, 27, 28, 5, copper[3])
    hspan(draw, 25, 26, 7, copper[0])
    hspan(draw, 27, 28, 6, copper[0])
    hspan(draw, 29, 30, 5, copper[0])

    # 5. Broad round/oval copper mouth facing forward-left (x = 2..11, y = 1..9)
    hspan(draw, 4, 9, 1, copper[0])
    set_pixels(img, [(3, 2), (10, 2), (3, 8), (4, 9), (9, 9)], copper[0])
    draw.line([(2, 3), (2, 7)], fill=copper[0])

    # Shadow groove right behind the thick rolled copper lip
    draw.line([(11, 3), (11, 7)], fill=copper[1])
    img.putpixel((10, 8), copper[1])

    # Gleaming rolled copper rim around the wide mouth
    hspan(draw, 4, 7, 2, copper[5])
    hspan(draw, 8, 9, 2, copper[4])
    set_pixels(img, [(3, 3), (3, 4)], copper[5])
    img.putpixel((3, 5), copper[4])
    set_pixels(img, [(3, 6), (3, 7)], copper[3])
    img.putpixel((4, 8), copper[2])

    set_pixels(img, [(10, 3), (10, 4)], copper[4])
    set_pixels(img, [(10, 5), (10, 6)], copper[3])
    set_pixels(img, [(10, 7), (9, 8)], copper[2])
    hspan(draw, 5, 7, 9, copper[2])
    img.putpixel((8, 9), copper[1])

    # Deep dark hollow mouth interior & curved inner funnel wall
    draw.rectangle([(4, 3), (9, 7)], fill=pit_dark)
    hspan(draw, 5, 8, 8, pit_dark)

    set_pixels(img, [(4, 3), (9, 3), (4, 4), (5, 5), (6, 6), (8, 8)], copper[0])
    set_pixels(img, [(4, 5), (4, 6), (5, 6), (6, 7), (7, 7), (7, 8)], copper[1])
    set_pixels(img, [(4, 7), (5, 7), (5, 8), (6, 8)], copper[2])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgbs = build_allowed_rgbs()
    sprites = {
        "fa-sunken-copper-funnel": ((32, 16), draw_sunken_copper_funnel()),
    }

    for sprite_id, (expected_size, sprite_img) in sprites.items():
        validate_sprite(sprite_img, expected_size, allowed_rgbs)
        sprite_img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()