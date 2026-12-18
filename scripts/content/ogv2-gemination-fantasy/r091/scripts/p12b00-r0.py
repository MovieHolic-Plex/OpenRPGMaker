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


def validate_image(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Pixel RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def hline(px, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px[x, y] = color


def draw_iron_waffle_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # Black cast-iron shades (kuro ramp, 5 shades)
    K0 = hex_to_rgba(PALETTE["kuro"][0])  # #14121f darkest outline / deep seam
    K1 = hex_to_rgba(PALETTE["kuro"][1])  # #201e30 dark iron shadow / lit top-left outline
    K2 = hex_to_rgba(PALETTE["kuro"][2])  # #2f2e42 mid cast-iron body
    K3 = hex_to_rgba(PALETTE["kuro"][3])  # #414257 lit cast-iron bevel
    K4 = hex_to_rgba(PALETTE["kuro"][4])  # #575a6c bright top-left cast-iron highlight

    # Bright grey waffle grid shades (steel ramp, 5 shades)
    S0 = hex_to_rgba(PALETTE["steel"][0])  # #1c1c2c grid pocket cast shadow
    S1 = hex_to_rgba(PALETTE["steel"][1])  # #30303f grid pocket floor
    S4 = hex_to_rgba(PALETTE["steel"][4])  # #848a92 shaded right/front grey ridge
    S5 = hex_to_rgba(PALETTE["steel"][5])  # #a8aeb0 bright grey grid ridge
    S6 = hex_to_rgba(PALETTE["steel"][6])  # #cdd2d0 top-left grid ridge specular

    # Soft opaque contact shadow shades (asphalt ramp)
    SH0 = hex_to_rgba(PALETTE["asphalt"][0])  # #1c1a2c core contact shadow
    SH1 = hex_to_rgba(PALETTE["asphalt"][1])  # #2a2838 soft edge contact shadow

    # 1. Ground contact shadow directly beneath the square iron stack (y=15, x=2..15)
    hline(px, 3, 14, 15, SH0)
    px[2, 15] = SH1
    px[15, 15] = SH1

    # 2. Square black waffle iron stack body (clean straight edges: x=1..15, y=1..14)
    draw.rectangle([1, 1, 15, 14], fill=K0)

    # Top plane outer black cast-iron rim (y=1..6) with top-left light variation
    hline(px, 1, 9, 1, K1)
    hline(px, 10, 15, 1, K0)
    for y in range(2, 5):
        px[1, y] = K1

    # 3. Bright grey square grid on top plate (x=2..14, y=2..6 -> 6px top plane out of 14px height)
    draw.rectangle([2, 2, 14, 6], fill=S5)

    # Right & lower-front shading on bright grey grid ridges
    for y in range(2, 7):
        px[14, y] = S4
    hline(px, 9, 14, 6, S4)
    px[11, 5] = S4

    # Top-left bright specular highlights on grid intersections & top-left corner
    for gx, gy in [(2, 2), (3, 2), (4, 2), (5, 2), (8, 2), (11, 2), (2, 3), (2, 4), (5, 4), (8, 4)]:
        px[gx, gy] = S6

    # 4x2 foreshortened-square waffle pockets inside the grid
    for py in (3, 5):
        for px_left in (3, 6, 9, 12):
            px[px_left, py] = S0      # left pit shadow from top-left light
            px[px_left + 1, py] = S1  # slightly lighter pit floor

    # 4. Top waffle iron front vertical face (y=7..10, 4px thick)
    # y=7: lit front-top bevel
    px[1, 7] = K1
    hline(px, 2, 6, 7, K4)
    hline(px, 7, 11, 7, K3)
    hline(px, 12, 14, 7, K2)
    px[15, 7] = K0

    # y=8: upper front face
    hline(px, 2, 3, 8, K3)
    hline(px, 4, 9, 8, K2)
    hline(px, 10, 14, 8, K1)

    # y=9: lower front face
    hline(px, 2, 5, 9, K2)
    hline(px, 6, 12, 9, K1)
    hline(px, 13, 14, 9, K0)

    # y=10: deep dividing seam under top iron (already K0 across x=1..15)

    # 5. Bottom waffle iron front vertical face (y=11..14, 4px thick)
    # y=11: lit front-top rim of the lower stacked iron
    px[1, 11] = K1
    hline(px, 2, 6, 11, K4)
    hline(px, 7, 10, 11, K3)
    hline(px, 11, 14, 11, K2)

    # y=12: upper front face of bottom iron
    hline(px, 2, 3, 12, K3)
    hline(px, 4, 8, 12, K2)
    hline(px, 9, 14, 12, K1)

    # y=13: lower front face of bottom iron
    hline(px, 2, 4, 13, K2)
    hline(px, 5, 12, 13, K1)
    hline(px, 13, 14, 13, K0)

    # y=14: dark bottom outline of bottom iron (already K0 across x=1..15)

    # 6. Top iron's long straight handle pointing right (x=16..30, y=4..7; straight edges, no bumps)
    draw.rectangle([16, 4, 30, 7], fill=K0)
    # Weld joint at x=15
    px[15, 5] = K2
    px[15, 6] = K1
    # y=4: top outline
    hline(px, 16, 23, 4, K1)
    # y=5: handle 3/4 top plane
    px[16, 5] = K3
    px[17, 5] = K2
    hline(px, 18, 24, 5, K4)
    hline(px, 25, 27, 5, K3)
    px[28, 5] = K0  # hanging hole
    px[29, 5] = K3
    # y=6: handle front vertical face
    px[16, 6] = K2
    px[17, 6] = K1
    hline(px, 18, 23, 6, K2)
    hline(px, 24, 27, 6, K1)
    px[28, 6] = K0  # hanging hole
    px[29, 6] = K1

    # (y=8..9, x=16..31 remains transparent air separating the two parallel handles)

    # 7. Bottom iron's long straight handle pointing right (x=16..30, y=10..13; straight edges, no bumps)
    draw.rectangle([16, 10, 30, 13], fill=K0)
    # Weld joint at x=15
    px[15, 11] = K2
    px[15, 12] = K1
    # y=10: top outline
    hline(px, 16, 21, 10, K1)
    # y=11: lower handle 3/4 top plane
    px[16, 11] = K3
    px[17, 11] = K2
    hline(px, 18, 23, 11, K4)
    hline(px, 24, 27, 11, K3)
    px[28, 11] = K0  # hanging hole
    px[29, 11] = K3
    # y=12: lower handle front vertical face
    px[16, 12] = K2
    px[17, 12] = K1
    hline(px, 18, 22, 12, K2)
    hline(px, 23, 27, 12, K1)
    px[28, 12] = K0  # hanging hole
    px[29, 12] = K1

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_iron_waffle_stack()
    validate_image(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-iron-waffle-stack.png"), format="PNG")


if __name__ == "__main__":
    main()