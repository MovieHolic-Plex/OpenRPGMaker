import math
import os
from pathlib import Path
import random
import sys
from PIL import Image, ImageDraw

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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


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
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette color {(r, g, b)} at ({x}, {y})")


def draw_rime_cabbage() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Material ramps
    S0, S1, S2, S3 = PAL["soil"][0], PAL["soil"][1], PAL["soil"][2], PAL["soil"][3]
    F0, F1, F2, F3, F4, F5 = (
        PAL["coolwhite"][0],
        PAL["coolwhite"][1],
        PAL["coolwhite"][2],
        PAL["coolwhite"][3],
        PAL["coolwhite"][4],
        PAL["coolwhite"][5],
    )
    FW = PAL["white"][6]
    T0, T1, T2, T3, T4, T5 = (
        PAL["teal"][0],
        PAL["teal"][1],
        PAL["teal"][2],
        PAL["teal"][3],
        PAL["teal"][4],
        PAL["teal"][5],
    )
    M0, M3, M5, M6 = (
        PAL["midori"][0],
        PAL["midori"][3],
        PAL["midori"][5],
        PAL["midori"][6],
    )

    # 1. Base geometric volumes via ImageDraw polygons & lines
    # Snowy soil mound base
    draw.polygon([(3, 13), (6, 12), (25, 12), (28, 13), (27, 14), (4, 14)], fill=S1)
    draw.line([(4, 15), (27, 15)], fill=S0)
    # Left & right snow drift pads on soil mound
    draw.polygon([(3, 12), (5, 11), (8, 11), (8, 13), (2, 13)], fill=F4)
    draw.polygon([(23, 11), (26, 11), (28, 12), (29, 13), (23, 13)], fill=F3)

    # Back upright curly rosette crown fronds
    draw.polygon([(6, 4), (7, 2), (18, 2), (19, 8), (6, 8)], fill=T2)
    draw.polygon([(21, 3), (24, 3), (25, 8), (20, 8)], fill=T2)

    # Arching outer curly blue-green fronds (flaring up and outward above the snow)
    draw.polygon([(3, 6), (5, 5), (10, 5), (10, 9), (4, 9)], fill=T3)
    draw.polygon([(21, 5), (26, 5), (28, 6), (27, 9), (21, 9)], fill=T2)

    # Upright rooted kale stalk and 3 front overlapping upright fronds
    draw.polygon([(11, 10), (20, 10), (17, 13), (13, 13)], fill=M5)
    draw.polygon([(9, 6), (12, 5), (13, 10), (9, 10)], fill=T3)
    draw.polygon([(13, 6), (17, 5), (18, 11), (13, 11)], fill=T3)
    draw.polygon([(19, 5), (22, 6), (22, 10), (18, 10)], fill=T2)

    # Upward-radiating leaf midribs from central stem base
    draw.line([(13, 12), (11, 7)], fill=M6)
    draw.line([(15, 12), (15, 6)], fill=M6)
    draw.line([(17, 12), (20, 7)], fill=M5)
    draw.line([(11, 10), (6, 7)], fill=M5)
    draw.line([(20, 10), (25, 7)], fill=M3)

    # 2. Explicit pixel-level sculpting for crisp curly kale ruffles, rime frost tips,
    #    3/4 rosette crown depth, stem crevices, snowy soil clods, and ramp[0] outlines
    rows: list[dict[int, tuple[int, int, int, int]]] = [
        # y=0: Twin tallest upright crown peaks with sky notches
        {11: F0, 12: F0, 13: F0, 17: F0, 18: F0},
        # y=1: Four distinct jagged frosted leaf peaks
        {
            7: F0, 8: F0,
            11: F0, 12: FW, 13: F5, 14: F0,
            16: F0, 17: F5, 18: F3, 19: F0,
            22: F0, 23: F0,
        },
        # y=2: Rime frost on upper curly tips
        {
            6: F0, 7: FW, 8: F4, 9: F0, 10: F0, 11: FW, 12: F5, 13: T4, 14: F0,
            15: F0, 16: F4, 17: T4, 18: T3, 19: F0,
            21: F0, 22: F4, 23: F3, 24: F0,
        },
        # y=3: Rosette top plane opening into blue-green ruffled fronds
        {
            5: F0, 6: FW, 7: F5, 8: T4, 9: T0, 10: T4, 11: T5, 12: T3, 13: T2,
            14: T0, 15: T3, 16: T5, 17: T3, 18: T2, 19: T1, 20: T0, 21: F4,
            22: T4, 23: T2, 24: F2, 25: F0,
        },
        # y=4: Young upright inner shoots visible in 3/4 rosette heart
        {
            4: F0, 5: F4, 6: T4, 7: T3, 8: T4, 9: T0, 10: T3, 11: T4, 12: M6,
            13: T3, 14: T0, 15: T1, 16: T4, 17: M5, 18: T2, 19: T0, 20: T1,
            21: T3, 22: T2, 23: T1, 24: T2, 25: F3, 26: F0,
        },
        # y=5: Frosted crests of the 3 overlapping front upright leaves & arching side curls
        {
            2: F0, 3: F0, 4: FW, 5: F5, 6: T4, 7: T2, 8: F0, 9: FW, 10: F5,
            11: F3, 12: T0, 13: F0, 14: FW, 15: F5, 16: F4, 17: F0, 18: T0,
            19: F4, 20: F5, 21: F3, 22: F0, 23: T1, 24: T2, 25: F4, 26: F3,
            27: F0, 28: F0,
        },
        # y=6: Wide curly fronds with icy mint transitions under white frost
        {
            2: F0, 3: FW, 4: F5, 5: T5, 6: T4, 7: T3, 8: T1, 9: F4, 10: T5,
            11: T4, 12: T0, 13: F4, 14: T5, 15: M6, 16: T4, 17: F3, 18: T0,
            19: F3, 20: T4, 21: T3, 22: T0, 23: T1, 24: T2, 25: T3, 26: T4,
            27: F4, 28: F2, 29: F0,
        },
        # y=7: Crinkled kale leaf lobes and distinct upward midribs separated by dark crevices
        {
            2: F0, 3: F4, 4: T4, 5: T3, 6: M5, 7: T2, 8: T0, 9: T3, 10: T4,
            11: M6, 12: T2, 13: T0, 14: T4, 15: M6, 16: T3, 17: T2, 18: T0,
            19: T3, 20: M5, 21: T2, 22: T1, 23: T0, 24: T2, 25: M5, 26: T2,
            27: T3, 28: F2, 29: F0,
        },
        # y=8: Mid-lower leaf faces shaded from top-left light
        {
            2: T0, 3: T3, 4: T2, 5: T3, 6: T2, 7: M5, 8: T1, 9: T0, 10: T3,
            11: M5, 12: T2, 13: T0, 14: T3, 15: M6, 16: T2, 17: T1, 18: T0,
            19: T2, 20: M5, 21: T1, 22: T0, 23: T1, 24: M3, 25: T1, 26: T2,
            27: T1, 28: T1, 29: T0,
        },
        # y=9: Lower ruffled undersides tapering toward the central stem
        {
            3: T0, 4: T0, 5: T1, 6: T2, 7: T1, 8: M5, 9: T1, 10: T0, 11: T2,
            12: M5, 13: T1, 14: T2, 15: M5, 16: T2, 17: T1, 18: T1, 19: M3,
            20: T1, 21: T0, 22: T1, 23: M3, 24: T1, 25: T2, 26: T1, 27: T0,
            28: T0,
        },
        # y=10: Tapered petioles & overhanging outer leaf scallops with sky gap at outer edges
        {
            5: T0, 6: T0, 7: T0, 8: T0, 9: T0, 10: T1, 11: M5, 12: M5, 13: T1,
            14: M5, 15: M6, 16: M5, 17: T1, 18: M3, 19: M3, 20: T1, 21: T0,
            22: T0, 23: T0, 24: T0, 25: T0, 26: T0,
        },
        # y=11: Sturdy upright kale stalk emerging between snowy soil humps
        {
            3: F0, 4: F0, 5: F4, 6: FW, 7: F4, 8: F2, 9: S0, 10: T0, 11: M0,
            12: M5, 13: M6, 14: M5, 15: M6, 16: M5, 17: M3, 18: M3, 19: M0,
            20: T0, 21: S0, 22: S0, 23: F1, 24: F3, 25: F4, 26: F3, 27: F0,
            28: F0,
        },
        # y=12: Rooted stalk base & snow drifts blanketing the upper earth ridge
        {
            2: F0, 3: F4, 4: FW, 5: F5, 6: F4, 7: F3, 8: F2, 9: S1, 10: S0,
            11: S0, 12: M0, 13: M5, 14: M6, 15: M5, 16: M3, 17: M0, 18: S0,
            19: S0, 20: S0, 21: S1, 22: F1, 23: F3, 24: F4, 25: F4, 26: F3,
            27: F2, 28: F1, 29: F0,
        },
        # y=13: Rich brown soil clods peeking through snow & deep under-canopy contact shadow
        {
            1: F0, 2: F3, 3: F5, 4: F4, 5: F2, 6: S2, 7: S3, 8: S2, 9: S1,
            10: S0, 11: F2, 12: F3, 13: M0, 14: M3, 15: M5, 16: M3, 17: M0,
            18: S0, 19: F1, 20: F2, 21: S1, 22: S1, 23: S2, 24: S1, 25: F1,
            26: F3, 27: F4, 28: F2, 29: F1, 30: F0,
        },
        # y=14: Front elevation of snowy soil mound with clod texture and stalk root shadow
        {
            1: S0, 2: S0, 3: S0, 4: F1, 5: F2, 6: S2, 7: S3, 8: S2, 9: S1,
            10: S2, 11: F1, 12: F2, 13: S0, 14: S0, 15: S1, 16: S0, 17: S0,
            18: S1, 19: F1, 20: S1, 21: S2, 22: S1, 23: S2, 24: S1, 25: S1,
            26: F1, 27: S1, 28: S0, 29: S0, 30: S0,
        },
        # y=15: Grounded dark soil contact shadow base
        {x: S0 for x in range(4, 28)},
    ]

    px = img.load()
    for y, row_map in enumerate(rows):
        for x in range(32):
            px[x, y] = row_map.get(x, (0, 0, 0, 0))

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_rime_cabbage()
    validate_image(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-rime-cabbage.png"), format="PNG")


if __name__ == "__main__":
    main()