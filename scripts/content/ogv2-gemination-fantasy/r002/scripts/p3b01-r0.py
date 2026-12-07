import math
import os
import pathlib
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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def build_palette():
    pal = {}
    allowed_rgb = set()
    for ramp_name, shades in PALETTE_HEX.items():
        rgba_list = []
        for s in shades:
            c = hex_to_rgba(s, 255)
            rgba_list.append(c)
            allowed_rgb.add((c[0], c[1], c[2]))
        pal[ramp_name] = rgba_list
    return pal, allowed_rgb


def apply_token_grid(img, rows, cmap):
    w, h = img.size
    if len(rows) != h:
        raise ValueError(f"Expected {h} rows, got {len(rows)}")
    for y, row_str in enumerate(rows):
        tokens = row_str.split()
        if len(tokens) != w:
            raise ValueError(f"Row {y} expected {w} tokens, got {len(tokens)}")
        for x, tok in enumerate(tokens):
            if tok == "..":
                img.putpixel((x, y), (0, 0, 0, 0))
            else:
                img.putpixel((x, y), cmap[tok])


def draw_shell_trumpet(pal):
    """
    fa-shell-trumpet (16x16):
    An ivory conch trumpet resting on a teal cloth ring in 3/4 top-down view,
    with a brass mouthpiece at its raised upper-left tip and a coral-pink
    flared lip facing forward.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = pal["ink"]
    teal = pal["teal"]
    cream = pal["cream"]
    yellow = pal["yellow"]
    pink = pal["pink"]
    red = pal["red"]

    # Base structural shapes with ImageDraw (no anti-aliasing)
    # Contact shadow under teal cloth ring
    draw.rectangle([4, 14, 11, 15], fill=ink[0])
    # Teal cloth ring base polygon
    draw.polygon([(1, 8), (4, 7), (13, 9), (14, 11), (12, 14), (4, 14), (1, 11)], fill=teal[2])
    # Ivory conch body polygon
    draw.polygon([(3, 5), (6, 3), (11, 3), (13, 5), (13, 7), (5, 9), (3, 7)], fill=cream[4])
    # Raised brass mouthpiece polygon
    draw.polygon([(2, 1), (4, 2), (5, 4), (3, 5), (1, 3)], fill=yellow[3])
    # Forward-facing coral-pink flared lip polygon
    draw.polygon([(8, 7), (13, 7), (14, 8), (12, 11), (7, 11), (6, 9)], fill=red[5])

    cmap = {
        "S0": ink[0], "S1": ink[1],
        "B0": yellow[0], "B1": yellow[1], "B2": yellow[2],
        "B3": yellow[3], "B4": yellow[4], "B5": yellow[5],
        "C0": cream[0], "C1": cream[1], "C2": cream[2], "C3": cream[3],
        "C4": cream[4], "C5": cream[5], "C6": cream[6],
        "P0": pink[0], "P1": pink[1], "P2": pink[2],
        "P3": pink[3], "P4": pink[4], "P5": pink[5],
        "R4": red[4], "R5": red[5],
        "T0": teal[0], "T1": teal[1], "T2": teal[2],
        "T3": teal[3], "T4": teal[4], "T5": teal[5],
    }

    # Explicit pixel-level shading, material outlines, spiral sutures, throat & cloth folds
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. B0 B0 .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. B0 B5 B4 B0 .. .. .. .. .. .. .. .. .. .. ..",
        ".. B0 B4 B3 B2 B0 C0 C0 C0 C0 C0 C0 .. .. .. ..",
        ".. .. B0 B2 B3 B1 C6 C5 C2 C6 C5 C4 C0 .. .. ..",
        ".. .. .. B0 C5 C4 C2 C5 C6 C5 C5 C4 C3 C0 .. ..",
        ".. .. .. C0 C4 C1 C5 C4 C5 C5 C4 C3 C2 C0 .. ..",
        ".. .. T0 C0 C3 C2 C4 C3 P3 P5 R5 R5 R4 P0 .. ..",
        ".. T0 T4 T3 C0 C2 C1 P0 P2 P1 P0 R4 R5 P4 P0 ..",
        ".. T0 T5 T4 T1 C0 P0 P3 P2 P1 P2 R5 R4 P0 T0 ..",
        ".. T0 T4 T3 T2 T1 P0 R4 R5 P4 P3 P2 P0 T3 T0 ..",
        ".. T0 T3 T4 T5 T4 T2 P0 P0 P0 P0 P0 T3 T2 T0 ..",
        ".. .. T0 T2 T4 T5 T3 T4 T4 T3 T2 T3 T2 T0 .. ..",
        ".. .. .. T0 T1 T2 T2 T1 T2 T2 T1 T1 T0 .. .. ..",
        ".. .. .. S1 T0 T0 T0 T0 T0 T0 T0 T0 S0 .. .. ..",
        ".. .. .. .. S1 S0 S0 S0 S0 S0 S0 S1 .. .. .. ..",
    ]
    apply_token_grid(img, rows, cmap)
    return img


def draw_votive_footprints(pal):
    """
    fa-votive-footprints (32x16):
    Two bare footprints hollowed into the smooth top plane of a low gray river
    stone in 3/4 top-down view, with a yellow petal resting in the right heel
    and a rough chipped front edge with planar fracture scars and basal notches.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ibushi = pal["ibushi"]
    yellow = pal["yellow"]
    kuro = pal["kuro"]

    # Base structural shapes with ImageDraw (no anti-aliasing)
    # Contact shadow slab
    draw.rectangle([4, 14, 27, 15], fill=kuro[0])
    # Low gray river stone silhouette
    draw.polygon([(6, 0), (25, 0), (30, 3), (30, 11), (27, 14), (4, 14), (1, 11), (1, 3)], fill=ibushi[5])
    # Front chipped face mass
    draw.rectangle([2, 9, 29, 13], fill=ibushi[3])
    # Left and right footprint sole hollows
    draw.rectangle([7, 4, 13, 7], fill=ibushi[2])
    draw.rectangle([18, 4, 24, 7], fill=ibushi[2])

    cmap = {
        "S0": kuro[0], "S1": kuro[1],
        "I0": ibushi[0], "I1": ibushi[1], "I2": ibushi[2], "I3": ibushi[3],
        "I4": ibushi[4], "I5": ibushi[5], "I6": ibushi[6], "I7": ibushi[7],
        "Y0": yellow[0], "Y1": yellow[1], "Y2": yellow[2],
        "Y3": yellow[3], "Y4": yellow[4], "Y5": yellow[5],
    }

    # Explicit pixel-level carving for concave toes/balls/arches/heels, yellow petal,
    # and rough spalled/chipped front stone facets
    rows = [
        ".. .. .. .. .. .. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 .. .. .. .. .. ..",
        ".. .. .. I0 I0 I0 I7 I7 I6 I6 I6 I6 I6 I5 I5 I5 I5 I5 I5 I5 I5 I5 I5 I5 I4 I4 I0 I0 I0 .. .. ..",
        ".. .. I0 I7 I6 I6 I6 I5 I1 I5 I1 I5 I1 I2 I6 I5 I5 I5 I1 I2 I5 I1 I5 I2 I5 I5 I5 I4 I4 I0 .. ..",
        ".. I0 I7 I6 I6 I5 I1 I5 I6 I5 I6 I5 I3 I6 I6 I5 I5 I5 I3 I6 I5 I6 I5 I6 I5 I2 I5 I5 I4 I4 I0 ..",
        ".. I0 I6 I6 I6 I5 I6 I1 I1 I2 I2 I3 I3 I2 I7 I5 I5 I5 I1 I1 I2 I3 I3 I3 I2 I7 I5 I5 I4 I4 I0 ..",
        ".. I0 I6 I6 I5 I5 I5 I2 I2 I3 I3 I7 I6 I6 I5 I5 I5 I5 I6 I6 I5 I1 I2 I3 I3 I7 I5 I4 I4 I3 I0 ..",
        ".. I0 I6 I5 I5 I5 I5 I6 I1 I2 I3 I3 I2 I7 I5 I5 I5 I5 I5 I1 Y4 Y5 Y3 Y1 I7 I5 I5 I4 I4 I3 I0 ..",
        ".. I0 I5 I5 I5 I5 I5 I5 I6 I2 I3 I4 I3 I7 I5 I5 I5 I5 I5 Y0 Y3 Y4 Y2 I3 I7 I5 I4 I4 I3 I3 I0 ..",
        ".. I0 I6 I7 I6 I2 I5 I3 I6 I7 I7 I7 I6 I6 I1 I2 I5 I3 I6 I7 I7 I6 I6 I5 I2 I1 I4 I3 I4 I3 I0 ..",
        ".. I0 I4 I5 I3 I3 I6 I4 I2 I4 I5 I3 I2 I4 I2 I4 I6 I4 I1 I3 I4 I4 I2 I3 I3 I2 I5 I3 I3 I2 I0 ..",
        ".. I0 I3 I4 I2 I4 I5 I3 I3 I4 I4 I2 I1 I3 I3 I5 I4 I2 I2 I3 I4 I3 I1 I2 I4 I3 I4 I2 I2 I1 I0 ..",
        ".. I0 I2 I3 I3 I2 I3 I2 I2 I3 I2 I4 I3 I2 I1 I2 I3 I2 I3 I2 I3 I2 I2 I1 I2 I3 I2 I1 I2 I1 I0 ..",
        ".. .. I0 I2 I2 I1 I2 I2 I1 I2 I1 I3 I2 I1 I0 I1 I2 I1 I2 I2 I1 I2 I1 I1 I1 I2 I1 I1 I1 I0 .. ..",
        ".. .. S1 I0 I1 I1 I0 I0 I1 I2 I1 I2 I1 I0 S0 I0 I1 I2 I1 I1 I2 I1 I0 I0 I1 I1 I1 I0 I0 S0 .. ..",
        ".. .. .. S1 I0 I0 S0 S0 I0 I0 I0 I0 I0 S0 S0 S0 I0 I0 I0 I0 I0 I0 S0 S0 I0 I0 I0 S0 S1 .. .. ..",
        ".. .. .. .. S1 S0 S1 S1 S0 S0 S0 S0 S0 S1 S1 S1 S0 S0 S0 S0 S0 S0 S1 S1 S0 S0 S1 .. .. .. .. ..",
    ]
    apply_token_grid(img, rows, cmap)
    return img


def validate_sprite(img, expected_size, allowed_rgb, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    pal, allowed_rgb = build_palette()

    sprites = [
        ("fa-shell-trumpet", (16, 16), draw_shell_trumpet(pal)),
        ("fa-votive-footprints", (32, 16), draw_votive_footprints(pal)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, allowed_rgb, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()