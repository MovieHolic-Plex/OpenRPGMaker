import os
import sys
from PIL import Image

PALETTE_HEX = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def draw_elven_birch_scroll_satchel() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    W = PAL["white"]
    CR = PAL["cream"]
    WD = PAL["wood"]
    YL = PAL["yellow"]
    GR = PAL["green"]
    PV = PAL["pavement"]

    # 1. Soft opaque contact shadow under standing satchel & strap overhang
    hline(img, 4, 5, 26, PV[2])
    px(img, 6, 26, PV[1])
    px(img, 22, 26, PV[1])
    px(img, 23, 26, PV[2])
    px(img, 5, 27, PV[2])
    hline(img, 6, 7, 27, PV[1])
    hline(img, 8, 20, 27, PV[0])
    hline(img, 21, 22, 27, PV[1])
    px(img, 23, 27, PV[2])
    hline(img, 9, 19, 28, PV[2])

    # 2. Dark leather shoulder strap arcing behind/above satchel & looping slack on left
    # Top-back arch (y = 3..7) with gold adjustment buckle at x = 13..15
    hline(img, 8, 12, 3, WD[0])
    hline(img, 13, 15, 3, YL[0])
    hline(img, 16, 17, 3, WD[0])

    hline(img, 5, 7, 4, WD[0])
    px(img, 8, 4, WD[4])
    hline(img, 9, 10, 4, WD[5])
    hline(img, 11, 12, 4, WD[4])
    px(img, 13, 4, YL[4])
    px(img, 14, 4, YL[5])
    px(img, 15, 4, YL[3])
    hline(img, 16, 18, 4, WD[3])
    hline(img, 19, 20, 4, WD[0])

    hline(img, 3, 4, 5, WD[0])
    hline(img, 5, 7, 5, WD[4])
    hline(img, 8, 12, 5, WD[2])
    px(img, 13, 5, YL[3])
    px(img, 14, 5, WD[2])
    px(img, 15, 5, YL[2])
    hline(img, 16, 19, 5, WD[2])
    hline(img, 20, 21, 5, WD[0])

    px(img, 2, 6, WD[0])
    hline(img, 3, 4, 6, WD[4])
    px(img, 5, 6, WD[2])
    hline(img, 6, 18, 6, WD[0])
    hline(img, 19, 20, 6, WD[2])
    px(img, 21, 6, WD[3])
    px(img, 22, 6, WD[0])

    px(img, 2, 7, WD[0])
    px(img, 3, 7, WD[4])
    px(img, 4, 7, WD[1])
    px(img, 5, 7, WD[0])
    px(img, 20, 7, WD[1])
    px(img, 21, 7, WD[2])
    px(img, 22, 7, WD[0])

    # Left hanging slack loop (y = 8..23), leaving an airy open window at x = 4..5
    for y in range(8, 11):
        px(img, 1, y, WD[0])
        px(img, 2, y, WD[4])
        px(img, 3, y, WD[2])
        px(img, 4, y, WD[0])

    for y in range(11, 14):
        px(img, 1, y, WD[0])
        px(img, 2, y, WD[4])
        px(img, 3, y, WD[0])

    for y in range(14, 21):
        px(img, 1, y, WD[0])
        px(img, 2, y, WD[3])
        px(img, 3, y, WD[0])

    # U-turn at bottom of left loop curving back up to side D-ring
    px(img, 1, 21, WD[0])
    px(img, 2, 21, WD[3])
    px(img, 3, 21, WD[1])
    px(img, 4, 21, WD[2])
    px(img, 5, 21, WD[0])

    px(img, 2, 22, WD[0])
    px(img, 3, 22, WD[2])
    px(img, 4, 22, WD[3])
    px(img, 5, 22, WD[0])

    hline(img, 3, 4, 23, WD[0])

    px(img, 4, 20, WD[2])
    px(img, 5, 20, WD[0])
    px(img, 4, 19, WD[3])
    px(img, 5, 19, WD[1])

    # 3. Broad white birch-bark satchel lower body & right side gusset (y = 14..26)
    vline(img, 6, 14, 25, W[0])
    hline(img, 7, 21, 26, W[0])
    vline(img, 22, 21, 25, W[0])

    # Lower front face shading (top-left light -> right/bottom shaded)
    rect(img, 7, 19, 11, 22, W[4])
    rect(img, 7, 23, 11, 24, W[3])
    hline(img, 7, 11, 25, W[2])

    rect(img, 12, 19, 15, 21, W[3])
    rect(img, 12, 22, 15, 24, W[2])
    hline(img, 12, 15, 25, W[1])

    rect(img, 16, 19, 19, 21, W[3])
    rect(img, 16, 22, 19, 24, W[2])
    vline(img, 19, 22, 25, W[1])
    hline(img, 16, 19, 25, W[1])

    # Corner crease & right side gusset below scrolls
    vline(img, 20, 20, 25, W[1])
    vline(img, 21, 21, 23, W[2])
    vline(img, 21, 24, 25, W[1])

    # Birch-bark horizontal lenticels on lower pouch
    px(img, 8, 22, W[0])
    px(img, 9, 22, W[1])
    hline(img, 8, 9, 23, W[5])

    px(img, 16, 22, W[1])
    px(img, 17, 22, W[0])
    px(img, 18, 22, W[1])

    px(img, 9, 24, W[1])
    px(img, 10, 24, W[2])

    # 4. Three parchment scroll ends sticking out of the right side (x = 21..30, y = 8..20)
    # Scroll A (upper scroll, x = 21..28, y = 8..12)
    hline(img, 21, 27, 8, CR[0])
    hline(img, 22, 24, 9, CR[6])
    px(img, 25, 9, CR[3])
    px(img, 26, 9, CR[5])
    px(img, 27, 9, CR[4])
    px(img, 28, 9, CR[0])

    hline(img, 22, 24, 10, CR[5])
    px(img, 25, 10, CR[4])
    px(img, 26, 10, CR[0])  # spiral core A
    px(img, 27, 10, CR[4])
    px(img, 28, 10, CR[0])

    hline(img, 22, 24, 11, CR[3])
    px(img, 25, 11, CR[2])
    px(img, 26, 11, CR[3])
    px(img, 27, 11, CR[2])
    px(img, 28, 11, CR[0])

    # Scroll B (middle scroll, sticking out furthest to x = 30, green ribbon at x = 24, y = 12..16)
    hline(img, 21, 29, 12, CR[0])
    px(img, 22, 13, CR[5])
    px(img, 23, 13, CR[6])
    px(img, 24, 13, GR[4])
    hline(img, 25, 26, 13, CR[6])
    px(img, 27, 13, CR[3])
    px(img, 28, 13, CR[5])
    px(img, 29, 13, CR[4])
    px(img, 30, 13, CR[0])

    px(img, 21, 14, CR[3])
    hline(img, 22, 23, 14, CR[5])
    px(img, 24, 14, GR[3])
    hline(img, 25, 26, 14, CR[5])
    px(img, 27, 14, CR[4])
    px(img, 28, 14, CR[0])  # spiral core B
    px(img, 29, 14, CR[4])
    px(img, 30, 14, CR[0])

    px(img, 21, 15, CR[2])
    hline(img, 22, 23, 15, CR[3])
    px(img, 24, 15, GR[1])
    hline(img, 25, 26, 15, CR[3])
    px(img, 27, 15, CR[2])
    px(img, 28, 15, CR[3])
    px(img, 29, 15, CR[2])
    px(img, 30, 15, CR[0])

    # Scroll C (lower scroll, x = 21..28, y = 16..20)
    hline(img, 21, 29, 16, CR[0])
    px(img, 21, 17, CR[3])
    hline(img, 22, 24, 17, CR[5])
    px(img, 25, 17, CR[3])
    px(img, 26, 17, CR[5])
    px(img, 27, 17, CR[4])
    px(img, 28, 17, CR[0])

    px(img, 21, 18, CR[2])
    hline(img, 22, 24, 18, CR[4])
    px(img, 25, 18, CR[4])
    px(img, 26, 18, CR[0])  # spiral core C
    px(img, 27, 18, CR[3])
    px(img, 28, 18, CR[0])

    px(img, 21, 19, CR[1])
    hline(img, 22, 24, 19, CR[2])
    px(img, 25, 19, CR[1])
    px(img, 26, 19, CR[3])
    px(img, 27, 19, CR[2])
    px(img, 28, 19, CR[0])

    hline(img, 21, 27, 20, CR[0])

    # 5. Closed birch-bark top plane (3/4 top-down, y = 7..13) & scalloped front flap (y = 14..20)
    # Top plane (7px tall = 35% of satchel's 20px height)
    hline(img, 8, 19, 7, W[0])

    px(img, 7, 8, W[0])
    hline(img, 8, 14, 8, W[6])
    hline(img, 15, 19, 8, W[5])
    px(img, 20, 8, W[0])

    px(img, 6, 9, W[0])
    hline(img, 7, 15, 9, W[6])
    hline(img, 16, 19, 9, W[5])
    px(img, 20, 9, W[4])
    px(img, 21, 9, W[0])

    px(img, 6, 10, W[0])
    hline(img, 7, 14, 10, W[6])
    hline(img, 15, 18, 10, W[5])
    hline(img, 19, 20, 10, W[4])
    px(img, 21, 10, W[0])

    px(img, 6, 11, W[0])
    hline(img, 7, 18, 11, W[5])
    hline(img, 19, 20, 11, W[4])
    px(img, 21, 11, W[0])

    # Specular front-top fold highlight ridge at y = 12
    px(img, 6, 12, W[0])
    hline(img, 7, 16, 12, W[6])
    hline(img, 17, 19, 12, W[5])
    px(img, 20, 12, W[4])
    px(img, 21, 12, W[0])

    px(img, 6, 13, W[0])
    hline(img, 7, 13, 13, W[5])
    hline(img, 14, 18, 13, W[4])
    hline(img, 19, 20, 13, W[3])
    px(img, 21, 13, W[0])

    # Birch-bark horizontal lenticels on top plane
    px(img, 9, 9, W[0])
    px(img, 10, 9, W[1])
    px(img, 11, 9, W[2])

    px(img, 16, 9, W[1])
    px(img, 17, 9, W[0])

    px(img, 12, 11, W[1])
    px(img, 13, 11, W[2])

    # Scalloped front vertical overhang of closed birch flap (x = 6..20, y = 14..20)
    flap_hem = {
        7: 18,
        8: 19,
        9: 19,
        10: 18,
        11: 19,
        12: 20,
        13: 20,
        14: 20,
        15: 19,
        16: 18,
        17: 19,
        18: 19,
        19: 18,
    }
    vline(img, 6, 14, 18, W[0])
    vline(img, 20, 14, 19, W[0])

    for x, y_end in flap_hem.items():
        for y in range(14, y_end):
            if x <= 11:
                col = W[5] if y <= 15 else W[4]
            elif x <= 14:
                col = W[4]
            else:
                col = W[4] if y <= 15 else W[3]
            px(img, x, y, col)
        # Flap bottom outline
        px(img, x, y_end, W[0])
        # Cast shadow under closed flap onto lower satchel body
        shadow_col = W[1] if x <= 14 else W[0]
        px(img, x, y_end + 1, shadow_col)

    # Birch-bark lenticels on front flap (asymmetric)
    px(img, 8, 15, W[1])
    px(img, 9, 15, W[0])
    px(img, 16, 16, W[0])
    px(img, 17, 16, W[1])

    # 6. Left brass D-ring connecting shoulder strap to left satchel side
    px(img, 5, 16, WD[0])
    px(img, 4, 17, YL[4])
    px(img, 5, 17, YL[5])
    px(img, 4, 18, YL[0])
    px(img, 5, 18, YL[3])

    # 7. Central dark leather vertical closure strap & golden Elven leaf-gem clasp
    for y in range(21, 25):
        px(img, 12, y, WD[0])
        px(img, 13, y, WD[4] if y <= 22 else WD[3])
        px(img, 14, y, WD[0])
    hline(img, 12, 14, 25, WD[0])

    # Diamond/leaf golden clasp fastening the closed flap
    px(img, 12, 17, YL[0])
    px(img, 13, 17, YL[5])
    px(img, 14, 17, YL[0])

    px(img, 11, 18, YL[0])
    px(img, 12, 18, YL[4])
    px(img, 13, 18, GR[4])
    px(img, 14, 18, YL[3])
    px(img, 15, 18, YL[0])

    px(img, 11, 19, YL[0])
    px(img, 12, 19, YL[3])
    px(img, 13, 19, GR[2])
    px(img, 14, 19, YL[2])
    px(img, 15, 19, YL[0])

    px(img, 12, 20, YL[0])
    px(img, 13, 20, YL[3])
    px(img, 14, 20, YL[0])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-birch-scroll-satchel": (draw_elven_birch_scroll_satchel(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        verify_sprite(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()