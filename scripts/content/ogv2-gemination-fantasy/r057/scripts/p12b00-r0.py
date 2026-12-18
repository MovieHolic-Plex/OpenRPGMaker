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


def rgba(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    allowed_rgb = {
        hex_to_rgb(color)
        for shades in PALETTE.values()
        for color in shades
    }
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_split_pine_billet() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Shorthand palette shades
    s0 = rgba("asphalt", 0)
    s1 = rgba("asphalt", 1)

    w0 = rgba("wood", 0)
    w1 = rgba("wood", 1)
    w2 = rgba("wood", 2)
    w3 = rgba("wood", 3)
    w4 = rgba("wood", 4)
    w5 = rgba("wood", 5)

    c2 = rgba("cream", 2)
    c3 = rgba("cream", 3)
    c4 = rgba("cream", 4)
    c5 = rgba("cream", 5)
    c6 = rgba("cream", 6)

    y4 = rgba("yellow", 4)
    y5 = rgba("yellow", 5)

    o0 = rgba("orange", 0)
    o1 = rgba("orange", 1)
    o2 = rgba("orange", 2)
    o3 = rgba("orange", 3)
    o4 = rgba("orange", 4)
    o5 = rgba("orange", 5)

    # 1. Opaque ground contact shadow under the flat split base and receding left edge
    draw.line([(4, 14), (13, 14)], fill=s0)
    img.putpixel((3, 14), s1)
    img.putpixel((14, 14), s1)
    img.putpixel((2, 13), s1)
    img.putpixel((2, 12), s0)
    img.putpixel((1, 10), s1)

    # 2. 3/4 top-down receding half-round bark cylinder (back-left to front-right)
    bark_rows = {
        2: (5, 9),
        3: (3, 11),
        4: (2, 12),
        5: (2, 13),
        6: (1, 13),
        7: (1, 13),
        8: (1, 14),
        9: (1, 14),
        10: (2, 15),
        11: (2, 15),
        12: (3, 15),
        13: (3, 15),
    }
    for py, (x0, x1) in bark_rows.items():
        draw.line([(x0, py), (x1, py)], fill=w0)

    # Lit top-left bark plates, cylindrical falloff, and diagonal pine bark fissures
    bark_detail = {
        # y=3: top crown of receding pine bark
        (5, 3): w5, (6, 3): w5, (7, 3): w2, (8, 3): w4, (9, 3): w3,
        # y=4: upper bark plates with diagonal fissures
        (3, 4): w4, (4, 4): w2, (5, 4): w5, (6, 4): w4, (7, 4): w4,
        (8, 4): w2, (9, 4): w4, (10, 4): w3, (11, 4): w2,
        # y=5: bark ridge right behind the front cut rim
        (3, 5): w4, (4, 5): w5, (5, 5): w2, (6, 5): w5, (7, 5): w4,
        (8, 5): w4, (9, 5): w3, (10, 5): w4, (11, 5): w3, (12, 5): w2,
        # y=6: left flank bark and right shoulder above cut face
        (2, 6): w3, (3, 6): w2, (4, 6): w4, (5, 6): w5, (6, 6): w4,
        (12, 6): w3,
        # y=7..9: left curved bark flank rolling down toward flat split underside
        (2, 7): w3, (3, 7): w4, (4, 7): w4,
        (2, 8): w2, (3, 8): w3,
        (2, 9): w1, (3, 9): w3,
    }
    for pos, col in bark_detail.items():
        img.putpixel(pos, col)

    # 3. Clear half-circle front cut face: thin dark brown bark rim + flat bottom edge
    rim_pixels = {
        (7, 6): w1, (8, 6): w1, (9, 6): w1, (10, 6): w1, (11, 6): w1,
        (5, 7): w1, (6, 7): w1, (12, 7): w1, (13, 7): w0,
        (4, 8): w1, (14, 8): w0,
        (4, 9): w1, (14, 9): w0,
        (3, 10): w1, (15, 10): w0,
        (3, 11): w1, (15, 11): w0,
        (3, 12): w0, (15, 12): w0,
    }
    for pos, col in rim_pixels.items():
        img.putpixel(pos, col)
    draw.line([(3, 13), (15, 13)], fill=w0)

    # 4. Cut face buttery yellow/cream pine wood interior (shaded top-left to bottom-right)
    cut_wood_rows = {
        7: [(7, y5), (8, y5), (9, c5), (10, c5), (11, c4)],
        8: [(5, y5), (6, c6), (7, c5), (8, c5), (9, c5), (10, c4), (11, c4), (12, c4), (13, c3)],
        9: [(5, y5), (6, c5), (7, c5), (8, c5), (9, y4), (10, c4), (11, c4), (12, c4), (13, c3)],
        10: [(4, c5), (5, y5), (6, c5), (7, c5), (8, c5), (9, c4), (10, c4), (11, c4), (12, c4), (13, c4), (14, c3)],
        11: [(4, c5), (5, c5), (6, y4), (7, c5), (8, c5), (9, c4), (10, c4), (11, c4), (12, c4), (13, c3), (14, c3)],
        12: [(4, c4), (5, c4), (6, c4), (7, c4), (8, c3), (9, c3), (10, c3), (11, c3), (12, c3), (13, c3), (14, c2)],
    }
    for py, cols in cut_wood_rows.items():
        for px, col in cols:
            img.putpixel((px, py), col)

    # 5. Concentric semicircular dark tree rings and central pith on the flat split edge
    img.putpixel((9, 12), w1)  # Pith at bottom center of the half-round log

    inner_ring = [
        ((7, 12), w2),
        ((7, 11), w2),
        ((8, 10), w3),
        ((9, 10), w2),
        ((10, 10), w2),
        ((11, 11), w2),
        ((11, 12), w2),
    ]
    outer_ring = [
        ((5, 12), w2),
        ((5, 11), w2),
        ((6, 10), w2),
        ((7, 9), w2),
        ((8, 8), w3),
        ((9, 8), w2),
        ((10, 8), w2),
        ((11, 9), w2),
        ((12, 10), w2),
        ((13, 11), w2),
        ((13, 12), w2),
    ]
    for pos, col in inner_ring + outer_ring:
        img.putpixel(pos, col)

    # 6. Thick gleaming amber resin streak oozing down the blunt cut face
    resin_streak = {
        (10, 9): o3,
        (10, 10): o5, (11, 10): o3,
        (10, 11): o4, (11, 11): o2,
        (10, 12): o3, (11, 12): o2,
        (10, 13): o1, (11, 13): o0,
    }
    for pos, col in resin_streak.items():
        img.putpixel(pos, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-camp-split-pine-billet"
    img = draw_split_pine_billet()
    validate_sprite(img, (16, 16))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()