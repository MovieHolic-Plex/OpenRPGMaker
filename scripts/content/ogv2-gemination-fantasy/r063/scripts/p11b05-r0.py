import os
import sys
from PIL import Image

PALETTE_RAW = {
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_RAW.values()
    for c in cols
}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def set_row_span(img, x0, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            set_px(img, x0 + i, y, c)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)


def draw_cormorant_statue():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Material ramps:
    # Dark basalt for the cormorant statue
    K0, K1, K2, K3, K4, K5, K6 = PAL["kuro"][:7]
    # Dressed grey stone for the square plinth + pale chisel cut highlight
    S0, S1, S2, S3, S4, S5, S6, S7 = PAL["ibushi"][:8]
    C6 = PAL["concrete"][6]
    # Opaque ground contact shadow
    A0, A1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # -------------------------------------------------------------------------
    # 1. Soft opaque ground contact shadow (shifted bottom-right from top-left light)
    # -------------------------------------------------------------------------
    set_px(img, 14, 31, A1)
    hline(img, 15, 33, 31, A0)
    set_px(img, 34, 31, A1)
    set_px(img, 35, 31, A1)
    set_px(img, 35, 28, A1)
    set_px(img, 35, 29, A0)
    set_px(img, 36, 29, A1)
    set_px(img, 35, 30, A0)
    set_px(img, 36, 30, A1)

    # -------------------------------------------------------------------------
    # 2. 3/4 Top-Down Square Stone Plinth (y = 19..30)
    # -------------------------------------------------------------------------
    # Top cap slab (x = 14..33, y = 19..23) -> visible 3/4 top plane + front bevel
    hline(img, 14, 33, 19, S0)
    for y in (20, 21, 22):
        set_px(img, 14, y, S0)
        set_px(img, 15, y, S6)
        hline(img, 16, 24, y, S5)
        hline(img, 25, 32, y, S4)
        set_px(img, 33, y, S0)
    # Subtle stone surface grain on top plane
    set_px(img, 18, 20, S4)
    set_px(img, 29, 20, S5)
    set_px(img, 17, 21, S4)
    set_px(img, 31, 22, S3)

    # Bright overhanging front-top edge of cap slab (y = 23)
    set_px(img, 14, 23, S0)
    hline(img, 15, 24, 23, S6)
    hline(img, 25, 31, 23, S5)
    set_px(img, 32, 23, S4)
    set_px(img, 33, 23, S0)

    # Recessed central shaft (x = 15..32, y = 24..25)
    set_px(img, 15, 24, S0)
    set_px(img, 16, 24, S3)
    hline(img, 17, 31, 24, S1)  # overhang shadow under cap slab
    set_px(img, 32, 24, S0)

    set_px(img, 15, 25, S0)
    set_px(img, 16, 25, S4)
    hline(img, 17, 23, 25, S3)
    hline(img, 24, 29, 25, S2)
    hline(img, 30, 31, 25, S1)
    set_px(img, 32, 25, S0)
    set_px(img, 18, 25, S4)
    set_px(img, 21, 25, S2)

    # Wider stepped base molding (x = 13..34, y = 26..30)
    # Base top step ledge (y = 26)
    set_px(img, 13, 26, S0)
    set_px(img, 14, 26, S6)
    hline(img, 15, 24, 26, S5)
    hline(img, 25, 31, 26, S4)
    hline(img, 32, 33, 26, S3)
    set_px(img, 34, 26, S0)

    # Base vertical front face (y = 27..29)
    for y in (27, 28, 29):
        set_px(img, 13, y, S0)
        set_px(img, 14, y, S4 if y < 29 else S3)
        hline(img, 15, 22, y, S3 if y < 29 else S2)
        hline(img, 23, 29, y, S2)
        hline(img, 30, 33, y, S1)
        set_px(img, 34, y, S0)

    # Pale chisel cut across the base (x = 15..31, y = 27..29)
    # Upper dark recessed groove + lower bright freshly-chiseled pale stone lip
    set_px(img, 15, 27, S2)
    hline(img, 16, 22, 27, S1)
    set_row_span(img, 15, 28, [S6, C6, C6, C6, C6, S7, S7, S7])
    set_row_span(img, 23, 28, [S0, S0, S0, S0, S0, S1, S1, S1])
    set_row_span(img, 22, 29, [S6, C6, C6, C6, S7, S7, S7, S6, S6, S5])

    # Bottom outline of plinth base (y = 30)
    hline(img, 13, 34, 30, S0)

    # -------------------------------------------------------------------------
    # 3. Contact Shadow on Plinth Top + Cormorant Legs, Webbed Feet & Tail
    # -------------------------------------------------------------------------
    # Contact shadow cast onto the plinth top plane around feet & tail
    hline(img, 22, 25, 20, S2)
    set_px(img, 28, 20, S2)
    hline(img, 23, 24, 21, S3)  # visible stone gap between the two feet
    set_px(img, 30, 21, S2)
    set_px(img, 18, 22, S2)
    set_px(img, 22, 22, S1)
    set_px(img, 25, 22, S2)
    hline(img, 29, 30, 22, S1)

    # Feathered thighs & tail wedge (y = 17..18)
    set_row_span(img, 20, 17, [K0, K4, K3, K2, K1, K3, K1, K0])
    set_row_span(img, 20, 18, [K0, K4, K0, K1, K0, K0, K3, K0])

    # Two distinct slender bird legs standing on plinth top plane (y = 19..20)
    # Notice x = 23..24 remains open plinth stone at y = 20 between the ankles
    set_row_span(img, 20, 19, [K0, K4, K0, K0, K0, K0, K3, K0])
    set_row_span(img, 20, 20, [K0, K4, K0, None, None, K0, K3, K0])

    # Splayed webbed cormorant feet planted flat on plinth top (y = 21..22)
    set_row_span(img, 18, 21, [K0, K5, K4, K3, K0])  # left webbed foot
    set_row_span(img, 25, 21, [K0, K4, K3, K2, K0])  # right webbed foot
    hline(img, 19, 21, 22, K0)  # left foot front contour
    hline(img, 26, 28, 22, K0)  # right foot front contour

    # -------------------------------------------------------------------------
    # 4. Wide Spread Stepped Basalt Wings + Rounded Bird Breast (y = 8..18)
    # -------------------------------------------------------------------------
    # Left wing (x = 1..19): arched M-curve leading edge, 3 stepped feather tiers,
    # 5 splayed stepped outer primaries, upward-curving inner secondaries
    left_wing = {
        8:  (10, [K0, K0, K0, K0, K0, K0]),
        9:  (7,  [K0, K0, K0, K5, K6, K6, K5, K5, K4, K0, K0, K0]),
        10: (4,  [K0, K0, K0, K5, K5, K5, K4, K4, K4, K4, K3, K3, K4, K4, K3, K0]),
        11: (2,  [K0, K0, K5, K5, K4, K4, K4, K3, K1, K1, K2, K2, K2, K1, K3, K3, K3, K2]),
        12: (1,  [K0, K5, K4, K4, K3, K2, K1, K1, K2, K4, K4, K4, K3, K3, K3, K2, K1, K2, K3]),
        13: (1,  [K0, K0, K4, K4, K3, K2, K3, K4, K3, K3, K1, K1, K2, K1, K2, K1, K2, K2, K2]),
        14: (2,  [K0, K4, K3, K1, K3, K3, K1, K3, K3, K1, K3, K2, K1, K3, K2, K1, K2, K1]),
        15: (3,  [K0, K0, K3, K2, K3, K1, K3, K2, K1, K3, K2, K1, K2, K2, K1, K0, K0]),
        16: (5,  [K0, K0, K3, K2, K1, K3, K2, K1, K2, K2, K0, K0, K0]),
        17: (7,  [K0, K0, K3, K2, K2, K0, K0, K0]),
        18: (9,  [K0, K0, K0]),
    }
    for y, (x0, row) in left_wing.items():
        set_row_span(img, x0, y, row)

    # Right wing (x = 28..46): symmetric silhouette, shaded darker on outer-right
    right_wing = {
        8:  (32, [K0, K0, K0, K0, K0, K0]),
        9:  (29, [K0, K0, K0, K4, K5, K5, K4, K4, K3, K0, K0, K0]),
        10: (28, [K0, K3, K4, K4, K3, K4, K4, K4, K3, K3, K3, K3, K2, K0, K0, K0]),
        11: (28, [K2, K3, K3, K2, K1, K1, K2, K1, K1, K1, K3, K3, K3, K3, K3, K2, K0, K0]),
        12: (28, [K2, K2, K1, K3, K3, K4, K3, K3, K2, K2, K2, K1, K1, K2, K3, K3, K3, K2, K0]),
        13: (28, [K1, K2, K2, K1, K2, K1, K2, K1, K1, K2, K3, K3, K2, K2, K2, K3, K2, K0, K0]),
        14: (28, [K1, K2, K1, K2, K3, K1, K2, K3, K1, K2, K3, K1, K2, K3, K1, K2, K3, K0]),
        15: (28, [K0, K0, K1, K2, K2, K1, K2, K3, K1, K2, K3, K1, K2, K2, K3, K0, K0]),
        16: (30, [K0, K0, K0, K2, K2, K1, K2, K3, K1, K2, K2, K0, K0]),
        17: (33, [K0, K0, K0, K2, K2, K2, K0, K0]),
        18: (36, [K0, K0, K0]),
    }
    for y, (x0, row) in right_wing.items():
        set_row_span(img, x0, y, row)

    # Central rounded bird chest/torso (x = 20..27, y = 9..16)
    torso = {
        9:  [K0, K4, K5, K4, K3, K2, K1, K0],
        10: [K2, K4, K5, K5, K4, K3, K2, K1],
        11: [K1, K4, K5, K4, K4, K3, K2, K1],
        12: [K1, K4, K5, K4, K3, K3, K2, K1],
        13: [K1, K4, K4, K5, K3, K2, K1, K1],
        14: [K1, K3, K4, K4, K3, K2, K1, K1],
        15: [K1, K3, K4, K3, K3, K2, K1, K1],
        16: [K0, K3, K4, K3, K2, K2, K1, K0],
    }
    for y, row in torso.items():
        set_row_span(img, 20, y, row)

    # -------------------------------------------------------------------------
    # 5. Long S-Curved Neck, Head in Profile & Long Hooked Beak (y = 1..8)
    # -------------------------------------------------------------------------
    # Crown outline (y = 1)
    hline(img, 21, 24, 1, K0)

    # Upper beak outline, lit forehead/brow, crown & nape crest top (y = 2)
    hline(img, 13, 20, 2, K0)
    set_row_span(img, 21, 2, [K5, K6, K4, K3, K0, K0])

    # Long straight beak ridge, carved eye socket, cheek & nape crest (y = 3)
    set_row_span(img, 12, 3, [K0, K5, K6, K5, K5, K4, K4, K4, K3, K0, K4, K3, K2, K1, K0])

    # Downward-curving beak hook, lower bill outline & gular throat pouch (y = 4)
    set_row_span(img, 12, 4, [K0, K5, K3, K0, K0, K0, K0, K0, K2, K3, K4, K3, K2, K0])

    # Hook tip point + slender upper neck (y = 5..8)
    set_row_span(img, 12, 5, [K0, K2, K0])
    set_row_span(img, 20, 5, [K0, K0, K4, K3, K2, K0])

    set_px(img, 13, 6, K0)  # sharp downward hooked beak point (y = 7 below is open air)
    set_row_span(img, 21, 6, [K0, K5, K4, K2, K0])

    set_row_span(img, 21, 7, [K0, K4, K4, K3, K1, K0])
    set_row_span(img, 21, 8, [K0, K5, K4, K3, K2, K0])

    return img


def validate_sprite(img, expected_size):
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-stone-cormorant-statue"
    img = draw_cormorant_statue()
    validate_sprite(img, (48, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()