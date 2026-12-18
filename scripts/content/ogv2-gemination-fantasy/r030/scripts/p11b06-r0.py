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


VALID_RGB = {
    hex_to_rgba(color)[:3]
    for shades in PALETTE.values()
    for color in shades
}


def hline(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x, y0), (x, y1)], fill=color)


def draw_bootprint_cast() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Pale plaster / clay ramp & cavern floor contact shadow shades
    SHD0 = hex_to_rgba(PALETTE["ink"][0])       # #1a1226 deepest contact shadow
    SHD1 = hex_to_rgba(PALETTE["ink"][1])       # #2b203f soft edge contact shadow
    C0 = hex_to_rgba(PALETTE["concrete"][0])    # #3a3452 slab outline & deepest tread grooves
    C1 = hex_to_rgba(PALETTE["concrete"][1])    # #544c68 cast shadow inside print & shaded front right
    C2 = hex_to_rgba(PALETTE["concrete"][2])    # #706a80 sunken floor shadow & lower front face
    C3 = hex_to_rgba(PALETTE["concrete"][3])    # #908a94 sunken floor midtone & front face midtone
    C4 = hex_to_rgba(PALETTE["concrete"][4])    # #b0aaa6 lit tread ridges & upper front face
    C5 = hex_to_rgba(PALETTE["concrete"][5])    # #cdc8ba main pale plaster top plane
    C6 = hex_to_rgba(PALETTE["concrete"][6])    # #e6e2d0 lit top-left plaster & cavity rim
    W5 = hex_to_rgba(PALETTE["white"][5])       # #f2eeea bright plaster rim highlight

    def px(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        img.putpixel((x, y), color)

    # 1. Ground contact shadow under the poured plaster slab
    hline(draw, 2, 29, 15, SHD0)
    for sx in (2, 3, 28, 29):
        px(sx, 15, SHD1)
    px(1, 14, SHD1)
    px(2, 14, SHD0)
    px(29, 14, SHD0)
    px(30, 14, SHD1)

    # 2. Poured plaster slab outer silhouette (outlined in concrete[0])
    hline(draw, 6, 17, 0, C0)
    hline(draw, 19, 25, 0, C0)  # organic 1px edge indent at x=18
    hline(draw, 3, 28, 1, C0)
    hline(draw, 2, 29, 2, C0)
    hline(draw, 1, 29, 3, C0)
    draw.rectangle([1, 4, 30, 12], fill=C0)
    hline(draw, 2, 29, 13, C0)
    hline(draw, 3, 15, 14, C0)
    px(16, 14, SHD0)            # organic 1px bottom undulation backed by shadow
    hline(draw, 17, 28, 14, C0)

    # 3. Flat pale plaster top plane (y=1..9)
    hline(draw, 6, 17, 1, C5)
    hline(draw, 19, 25, 1, C5)
    hline(draw, 3, 28, 2, C5)
    hline(draw, 2, 28, 3, C5)
    draw.rectangle([2, 4, 29, 9], fill=C5)

    # Top-left lighting across the flat plaster surface & subtle right falloff
    hline(draw, 6, 14, 1, C6)
    hline(draw, 7, 10, 1, W5)
    hline(draw, 24, 25, 1, C4)

    hline(draw, 3, 11, 2, C6)
    hline(draw, 4, 6, 2, W5)
    px(18, 2, C6)
    hline(draw, 27, 28, 2, C4)

    hline(draw, 2, 4, 3, C6)
    px(3, 3, W5)
    hline(draw, 27, 28, 3, C4)

    vline(draw, 2, 4, 5, W5)
    vline(draw, 3, 4, 6, C6)
    px(4, 4, C6)
    px(4, 5, C6)
    vline(draw, 2, 6, 8, C6)
    px(2, 9, C5)
    px(3, 9, C6)

    vline(draw, 29, 4, 9, C4)
    px(28, 4, C4)
    px(28, 9, C4)

    # Subtle plaster grain pores
    px(22, 2, C4)
    px(13, 9, C4)
    px(27, 9, C4)

    # 4. 3/4 Front bevel (y=10) & thick vertical plaster front face (y=11..13)
    hline(draw, 2, 29, 10, C5)
    px(2, 10, C4)
    px(3, 10, C6)
    hline(draw, 4, 7, 10, W5)
    hline(draw, 8, 12, 10, C6)
    hline(draw, 16, 18, 10, C6)
    hline(draw, 25, 27, 10, C4)
    hline(draw, 28, 29, 10, C3)

    # Front vertical wall shading (top-left lit -> right/bottom shaded)
    px(2, 11, C3)
    hline(draw, 3, 9, 11, C4)
    px(7, 11, C3)
    hline(draw, 10, 18, 11, C3)
    hline(draw, 19, 28, 11, C2)
    px(29, 11, C1)

    px(2, 12, C2)
    hline(draw, 3, 8, 12, C3)
    px(8, 12, C4)               # poured plaster drip highlight
    hline(draw, 9, 22, 12, C2)
    px(11, 12, C3)
    px(14, 12, C1)              # small plaster pit
    hline(draw, 23, 29, 12, C1)

    hline(draw, 3, 13, 13, C2)
    px(12, 13, C1)
    hline(draw, 14, 15, 13, C1)
    px(16, 13, C0)              # preserves bottom outline at the 1px undulation
    hline(draw, 17, 28, 13, C1)

    # Hairline plaster crack on front face
    px(20, 10, C3)
    px(20, 11, C1)
    px(21, 11, C3)
    px(21, 12, C1)
    px(22, 12, C3)

    # 5. Huge sunken bootprint pressed into the top face (x=5..27, y=3..8)
    # A. Squared heel impression (x=5..10, y=3..8)
    draw.rectangle([5, 3, 10, 8], fill=C3)
    hline(draw, 5, 10, 3, C1)
    px(5, 3, C0)
    px(6, 3, C0)
    vline(draw, 5, 4, 8, C1)
    px(5, 4, C0)
    hline(draw, 6, 9, 4, C2)
    px(6, 4, C1)
    vline(draw, 6, 5, 8, C2)
    px(7, 5, C2)
    vline(draw, 10, 4, 8, C2)   # sharp squared heel-breast edge

    # Displaced-plaster highlight lip below heel
    hline(draw, 5, 10, 9, W5)
    px(11, 3, C6)
    px(13, 3, C6)

    # B. Narrowed arch / instep bridge (x=11..13, y=4..6)
    draw.rectangle([11, 4, 13, 6], fill=C3)
    hline(draw, 11, 13, 4, C1)
    px(12, 4, C2)
    vline(draw, 11, 5, 6, C4)   # lit step-up crest from heel pit onto arch bridge

    # Medial arch plaster cutout catching top-left light
    px(11, 7, W5)
    px(12, 7, W5)
    px(13, 7, C6)
    px(14, 7, C5)
    px(11, 8, C6)
    px(12, 8, C6)
    px(14, 8, C6)
    px(15, 8, W5)

    # C. Broad rounded forefoot & toe impression (x=14..27, y=3..8)
    hline(draw, 14, 24, 3, C1)
    px(14, 3, C0)
    hline(draw, 14, 26, 4, C3)
    hline(draw, 14, 27, 5, C3)
    hline(draw, 14, 27, 6, C3)
    hline(draw, 15, 26, 7, C3)
    hline(draw, 16, 24, 8, C3)

    # Left shadow cliff dropping from arch into deep forefoot
    vline(draw, 14, 4, 6, C1)
    px(15, 5, C2)
    px(15, 6, C2)

    # Rounded toe inner boundary crease for crisp contrast against pale rim
    px(26, 4, C2)
    px(27, 5, C2)
    px(27, 6, C2)
    px(26, 7, C2)
    px(24, 8, C2)

    # Bright displaced-plaster outer rim along bottom & rounded toe
    hline(draw, 16, 24, 9, W5)
    px(15, 9, C6)
    px(25, 9, C6)
    px(25, 8, W5)
    px(26, 8, W5)
    px(27, 7, W5)
    px(28, 5, C6)
    px(28, 6, C6)
    px(25, 3, C6)

    # D. Three deep diagonal tread grooves across the forefoot sole print
    # Groove 1: (18,4) -> (15,7)
    px(16, 4, C2)
    for gx, gy in ((17, 4), (16, 5), (15, 6)):
        px(gx, gy, C2)
    for gx, gy in ((18, 4), (17, 5), (16, 6)):
        px(gx, gy, C0)
    px(15, 7, C1)
    for gx, gy in ((19, 4), (18, 5), (17, 6), (16, 7)):
        px(gx, gy, C4)

    # Groove 2: (21,4) -> (17,8)
    for gx, gy in ((20, 4), (19, 5), (18, 6), (17, 7)):
        px(gx, gy, C2)
    for gx, gy in ((21, 4), (20, 5), (19, 6), (18, 7)):
        px(gx, gy, C0)
    px(17, 8, C1)
    for gx, gy in ((22, 4), (21, 5), (20, 6), (19, 7)):
        px(gx, gy, C4)
    px(18, 8, C3)

    # Groove 3: (24,4) -> (20,8)
    for gx, gy in ((23, 4), (22, 5), (21, 6), (20, 7), (19, 8)):
        px(gx, gy, C2)
    for gx, gy in ((24, 4), (23, 5), (22, 6), (21, 7)):
        px(gx, gy, C0)
    px(20, 8, C1)
    px(25, 4, C3)
    for gx, gy in ((24, 5), (23, 6), (22, 7)):
        px(gx, gy, C4)
    px(21, 8, C3)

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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-cavern-bootprint-cast"
    img = draw_bootprint_cast()
    validate_sprite(img, (32, 16))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()