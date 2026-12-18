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


def apply_pixel_grid(img: Image.Image, grid: list[list[str]], cmap: dict[str, tuple[int, int, int, int]]) -> None:
    if len(grid) != 16 or any(len(row) != 16 for row in grid):
        raise ValueError("Grid must be exactly 16x16")
    for y, row in enumerate(grid):
        for x, tok in enumerate(row):
            img.putpixel((x, y), cmap[tok])


def draw_tumbleweed() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c = {
        ".": (0, 0, 0, 0),
        "W0": hex_to_rgba(PALETTE["wood"][0]),
        "W1": hex_to_rgba(PALETTE["wood"][1]),
        "W2": hex_to_rgba(PALETTE["wood"][2]),
        "C0": hex_to_rgba(PALETTE["cedar"][0]),
        "C1": hex_to_rgba(PALETTE["cedar"][1]),
        "C2": hex_to_rgba(PALETTE["cedar"][2]),
        "C3": hex_to_rgba(PALETTE["cedar"][3]),
        "C4": hex_to_rgba(PALETTE["cedar"][4]),
        "C5": hex_to_rgba(PALETTE["cedar"][5]),
        "C6": hex_to_rgba(PALETTE["cedar"][6]),
        "R0": hex_to_rgba(PALETTE["cream"][0]),
        "R1": hex_to_rgba(PALETTE["cream"][1]),
        "R2": hex_to_rgba(PALETTE["cream"][2]),
        "R3": hex_to_rgba(PALETTE["cream"][3]),
        "R4": hex_to_rgba(PALETTE["cream"][4]),
        "R5": hex_to_rgba(PALETTE["cream"][5]),
        "S0": hex_to_rgba(PALETTE["soil"][0]),
        "S1": hex_to_rgba(PALETTE["soil"][1]),
    }

    # Base structural pass using ImageDraw polygons, rectangles, and crossing twig lines
    draw.polygon([(14, 10), (15, 10), (15, 13), (12, 15), (7, 15), (5, 13), (11, 12)], fill=c["R2"], outline=c["R0"])
    draw.rectangle([0, 9, 4, 12], fill=c["R3"], outline=c["R0"])
    draw.polygon([(6, 1), (11, 1), (14, 4), (14, 9), (11, 11), (6, 11), (3, 8), (3, 3)], fill=c["W1"], outline=c["C0"])
    draw.line([(5, 2), (12, 9)], fill=c["C5"])
    draw.line([(10, 1), (4, 9)], fill=c["C4"])
    draw.line([(4, 2), (3, 7)], fill=c["C4"])
    draw.line([(12, 2), (13, 9)], fill=c["C3"])

    # Exact pixel-level tangle, forked outer twigs, asymmetric 3 background gaps, dust puff, and sand ripple
    grid = [
        [".", ".", ".", ".", ".", ".", "C0", "C0", ".", ".", "C0", "C0", ".", ".", ".", "."],
        [".", ".", ".", ".", "C0", "C0", "C5", "C6", "C0", "C0", "C5", "C4", "C0", ".", ".", "."],
        [".", ".", "C0", "C0", "C5", "C6", "C3", "C4", "C5", "C4", "C0", "C3", "C4", "C0", ".", "."],
        [".", ".", "C0", "C5", "C3", "C4", "C6", "C2", "C4", "W1", "W1", "W1", "C3", "C4", "C0", "."],
        [".", ".", ".", "C0", "C5", "W2", "W2", "C5", "W2", "W1", ".", ".", "W1", "C3", "C0", "."],
        [".", ".", "C0", "C5", "W1", "W1", "W1", "W2", "C4", "W1", ".", "W1", "C4", "C2", "W0", "."],
        [".", ".", "C0", "C4", "W1", ".", ".", "W1", "W2", "C4", "W1", "C3", "W2", "C3", "C2", "W0"],
        [".", ".", "W0", "C3", "W1", ".", "W1", "C4", "W1", "W2", "C3", "W1", "W2", "C2", "W1", "W0"],
        [".", "R0", "R0", "W0", "C3", "W1", "C4", "W1", "W1", "W0", "W1", "C3", "C2", "C3", "W0", "."],
        ["R0", "R5", "R4", "R0", "C3", "C3", "W2", "W1", ".", ".", "W0", "C2", "W2", "C2", "W0", "."],
        ["R0", "R4", "R5", "R3", "R0", "C2", "C3", "C2", "W0", ".", "W0", "C2", "W1", "W0", "R0", "R0"],
        ["R0", "R2", "R3", "R2", "R0", "W0", "W1", "C3", "C2", "W1", "C2", "W1", "W0", "R0", "R4", "R0"],
        [".", "R0", "R0", "R0", "R0", ".", "W0", "W1", "W0", "W1", "W0", "S0", "R3", "R4", "R3", "R0"],
        [".", ".", ".", ".", ".", "R0", "S0", "S0", "S1", "S0", "S1", "R3", "R4", "R2", "R1", "R0"],
        [".", ".", ".", ".", ".", ".", "R0", "R2", "R3", "R3", "R2", "R2", "R1", "R0", "R0", "."],
        [".", ".", ".", ".", ".", ".", ".", "R0", "R0", "R0", "R0", "R0", "R0", ".", ".", "."],
    ]
    apply_pixel_grid(img, grid, c)
    return img


def draw_waterskin() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c = {
        ".": (0, 0, 0, 0),
        "L0": hex_to_rgba(PALETTE["aka"][0]),
        "L1": hex_to_rgba(PALETTE["aka"][1]),
        "L2": hex_to_rgba(PALETTE["aka"][2]),
        "L3": hex_to_rgba(PALETTE["aka"][3]),
        "L4": hex_to_rgba(PALETTE["aka"][4]),
        "L5": hex_to_rgba(PALETTE["aka"][5]),
        "L6": hex_to_rgba(PALETTE["aka"][6]),
        "T0": hex_to_rgba(PALETTE["straw"][0]),
        "T1": hex_to_rgba(PALETTE["straw"][1]),
        "T2": hex_to_rgba(PALETTE["straw"][2]),
        "T3": hex_to_rgba(PALETTE["straw"][3]),
        "T4": hex_to_rgba(PALETTE["straw"][4]),
        "K0": hex_to_rgba(PALETTE["cream"][0]),
        "K3": hex_to_rgba(PALETTE["cream"][3]),
        "K4": hex_to_rgba(PALETTE["cream"][4]),
        "K5": hex_to_rgba(PALETTE["cream"][5]),
        "S0": hex_to_rgba(PALETTE["soil"][0]),
        "S1": hex_to_rgba(PALETTE["soil"][1]),
    }

    # Base structural pass using ImageDraw rectangles, polygons, and lines
    draw.rectangle([3, 14, 12, 15], fill=c["S0"])
    draw.rectangle([2, 0, 5, 2], fill=c["K4"], outline=c["K0"])
    draw.rectangle([1, 3, 5, 5], fill=c["L5"], outline=c["L0"])
    draw.polygon([(1, 5), (12, 5), (13, 8), (13, 13), (4, 14), (1, 13)], fill=c["L3"], outline=c["L0"])
    draw.rectangle([2, 5, 12, 8], fill=c["L5"])
    draw.rectangle([13, 4, 15, 7], fill=c["L4"], outline=c["L0"])
    draw.rectangle([0, 11, 2, 13], fill=c["L3"], outline=c["L0"])
    draw.rectangle([13, 10, 15, 13], fill=c["L3"], outline=c["L0"])
    draw.line([(6, 2), (10, 2), (10, 8), (11, 11), (9, 13)], fill=c["T3"])

    # Exact pixel-level detailing: cork plug, tied neck, top stitch seam, looping strap, and 3 tied-off corners
    grid = [
        [".", ".", "K0", "K0", "K0", "K0", ".", ".", ".", ".", ".", ".", ".", ".", ".", "."],
        [".", ".", "K0", "K5", "K4", "K0", "T0", "T0", "T0", "T0", ".", ".", ".", ".", ".", "."],
        [".", ".", "K0", "K4", "K3", "K0", "T4", "T4", "T3", "T3", "T0", ".", ".", ".", ".", "."],
        [".", "L0", "L5", "L1", "L1", "L0", "T0", "T0", "T0", "T3", "T0", ".", ".", ".", ".", "."],
        [".", "L0", "T0", "T4", "T3", "T2", "T0", ".", ".", "T0", "T3", "T0", ".", "T0", "L0", "."],
        [".", "L0", "L6", "L5", "L5", "L5", "L0", "L0", "L0", "T0", "T4", "L0", "L0", "T3", "L4", "L0"],
        [".", "L0", "L6", "L6", "L5", "L6", "L5", "L5", "L5", "T1", "T4", "L5", "L4", "T1", "L2", "L0"],
        [".", "L0", "L5", "K4", "L2", "K4", "L2", "K4", "L2", "T1", "T3", "K4", "L2", "T0", "L0", "."],
        [".", "L0", "L5", "L5", "L4", "L5", "L4", "L4", "L4", "T1", "T3", "L4", "L3", "L0", ".", "."],
        [".", "L0", "L4", "L4", "L4", "L3", "L3", "L3", "L3", "L3", "T1", "T3", "L3", "L0", ".", "."],
        [".", "L0", "T0", "L3", "L3", "L3", "L3", "L2", "L2", "L2", "T1", "T2", "L2", "T0", "L0", "."],
        ["L0", "L3", "T3", "L3", "L2", "L2", "L2", "L2", "L2", "L2", "T1", "T2", "L2", "T2", "L3", "L0"],
        ["L0", "L1", "T1", "L2", "L2", "L1", "L1", "L1", "L1", "T0", "T1", "L1", "L1", "T1", "L1", "L0"],
        [".", "L0", "T0", "L0", "L1", "L1", "L1", "L1", "L1", "T0", "T0", "L1", "L0", "T0", "L0", "."],
        [".", "S1", "S0", "S0", "L0", "L0", "L0", "L0", "L0", "T0", "L0", "L0", "S0", "S0", "S1", "."],
        [".", ".", ".", "S1", "S0", "S0", "S0", "S0", "S0", "S0", "S0", "S0", "S1", ".", ".", "."],
    ]
    apply_pixel_grid(img, grid, c)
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
                raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-windblown-tumbleweed": draw_tumbleweed(),
        "fa-caravan-waterskin": draw_waterskin(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (16, 16), sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()