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


def build_valid_rgb_set() -> set[tuple[int, int, int]]:
    valid: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for hex_str in shades:
            r, g, b, _ = hex_to_rgba(hex_str)
            valid.add((r, g, b))
    return valid


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], valid_rgbs: set[tuple[int, int, int]]) -> None:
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
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def draw_layered_cabbage() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Plum-purple head shades (pink ramp, 5 shades, no inner wrinkles)
    p0 = hex_to_rgba(PALETTE["pink"][0])  # #3c1c38 outline
    p1 = hex_to_rgba(PALETTE["pink"][1])  # #6a3050 deep plum shadow
    p2 = hex_to_rgba(PALETTE["pink"][2])  # #984c6a rich plum midtone
    p3 = hex_to_rgba(PALETTE["pink"][3])  # #c47088 lit top-left plane
    p4 = hex_to_rgba(PALETTE["pink"][4])  # #e09aa8 small glossy glint

    # Pale-green outer leaves shades (midori ramp, 5 shades)
    g0 = hex_to_rgba(PALETTE["midori"][0])  # #12222c leaf outline
    g1 = hex_to_rgba(PALETTE["midori"][3])  # #3d6a5a leaf shadow & overlap seam
    g2 = hex_to_rgba(PALETTE["midori"][5])  # #7ea67e mid pale-green leaf
    g3 = hex_to_rgba(PALETTE["midori"][6])  # #a8c49a top-left lit pale-green leaf
    g4 = hex_to_rgba(PALETTE["midori"][7])  # #d0dcb8 pale forked vein

    # Dark soil contact shadow shades (soil ramp)
    s0 = hex_to_rgba(PALETTE["soil"][0])  # #2a1a24 core dark soil shadow
    s1 = hex_to_rgba(PALETTE["soil"][1])  # #44282a soft dark soil rim

    # 1. Dark soil contact shadow hugging the underside of the flat outer leaves
    draw.rectangle([6, 14, 9, 14], fill=s0)
    img.putpixel((5, 14), s1)
    img.putpixel((10, 14), s1)
    draw.rectangle([5, 13, 11, 13], fill=s0)
    img.putpixel((4, 13), s1)
    img.putpixel((12, 13), s1)
    img.putpixel((2, 11), s1)
    img.putpixel((3, 12), s0)
    img.putpixel((13, 11), s0)
    img.putpixel((12, 12), s0)
    img.putpixel((13, 12), s1)

    # 2. Three broad pale-green outer leaves spreading flat on the ground
    # Left broad outer leaf
    draw.rectangle([2, 5, 3, 5], fill=g0)
    draw.rectangle([1, 6, 4, 9], fill=g0)
    draw.rectangle([2, 10, 3, 10], fill=g0)
    draw.rectangle([2, 6, 3, 8], fill=g3)
    draw.rectangle([2, 9, 3, 9], fill=g2)
    img.putpixel((4, 7), g2)
    img.putpixel((4, 8), g2)
    img.putpixel((5, 8), g1)

    # Right broad outer leaf
    draw.rectangle([12, 5, 13, 5], fill=g0)
    draw.rectangle([11, 6, 14, 9], fill=g0)
    draw.rectangle([12, 10, 13, 10], fill=g0)
    draw.rectangle([12, 6, 13, 8], fill=g2)
    img.putpixel((11, 7), g1)
    img.putpixel((10, 8), g1)
    img.putpixel((11, 8), g2)
    img.putpixel((13, 8), g1)
    img.putpixel((12, 9), g2)
    img.putpixel((13, 9), g1)

    # Broad front scalloped outer leaf overlapping side leaves
    draw.rectangle([3, 10, 12, 11], fill=g0)
    draw.rectangle([4, 12, 11, 12], fill=g0)
    draw.rectangle([6, 13, 9, 13], fill=g0)
    img.putpixel((4, 9), g1)
    img.putpixel((11, 9), g1)

    draw.rectangle([5, 9, 10, 9], fill=g2)
    draw.rectangle([4, 10, 11, 11], fill=g2)
    draw.rectangle([6, 12, 9, 12], fill=g2)

    # Front leaf top-left lighting and bottom-right shading
    img.putpixel((5, 9), g3)
    img.putpixel((4, 10), g3)
    img.putpixel((5, 10), g3)
    img.putpixel((4, 11), g3)
    img.putpixel((11, 10), g1)
    img.putpixel((10, 11), g1)
    img.putpixel((11, 11), g1)
    img.putpixel((9, 12), g1)

    # Single pale forked vein across the broad front leaf
    img.putpixel((7, 9), g4)
    img.putpixel((7, 10), g4)
    img.putpixel((6, 11), g4)
    img.putpixel((8, 11), g4)

    # 3. Smooth round plum-purple head sitting tight in the middle (no inner wrinkles)
    draw.rectangle([6, 2, 9, 8], fill=p0)
    draw.rectangle([5, 3, 10, 7], fill=p0)
    draw.rectangle([4, 4, 11, 6], fill=p0)

    draw.rectangle([6, 3, 9, 7], fill=p2)
    draw.rectangle([5, 4, 10, 6], fill=p2)

    # Bottom-right volume shading on round dome
    img.putpixel((10, 4), p1)
    draw.rectangle([9, 5, 10, 5], fill=p1)
    draw.rectangle([8, 6, 10, 6], fill=p1)
    draw.rectangle([7, 7, 9, 7], fill=p1)

    # Top-left lit top plane and small specular glint
    draw.rectangle([6, 3, 8, 3], fill=p3)
    draw.rectangle([5, 4, 7, 4], fill=p3)
    img.putpixel((5, 5), p3)
    img.putpixel((7, 3), p4)
    img.putpixel((6, 4), p4)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    valid_rgbs = build_valid_rgb_set()
    sprite = draw_layered_cabbage()
    validate_sprite(sprite, (16, 16), valid_rgbs)
    sprite.save(os.path.join(out_dir, "fa-garden-layered-cabbage.png"), format="PNG")


if __name__ == "__main__":
    main()