import os
import sys
from PIL import Image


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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def put_span(px, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(px, x, y, color)


def put_row(px, x_start, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            put(px, x_start + i, y, c)


def draw_frosted_birdbath_brush():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Shorthand palette tokens
    SH_DEEP = hex_to_rgba(PALETTE["asphalt"][0])
    SH_SOFT = hex_to_rgba(PALETTE["pavement"][1])

    # Stone ramp (birdbath)
    T0 = hex_to_rgba(PALETTE["stone"][0])
    T1 = hex_to_rgba(PALETTE["stone"][1])
    T2 = hex_to_rgba(PALETTE["stone"][2])
    T3 = hex_to_rgba(PALETTE["stone"][3])
    T4 = hex_to_rgba(PALETTE["stone"][4])
    T5 = hex_to_rgba(PALETTE["stone"][5])
    T6 = hex_to_rgba(PALETTE["stone"][6])

    # Snow ramp (coolwhite + bright white peaks)
    S0 = hex_to_rgba(PALETTE["coolwhite"][0])
    S1 = hex_to_rgba(PALETTE["coolwhite"][1])
    S2 = hex_to_rgba(PALETTE["coolwhite"][2])
    S3 = hex_to_rgba(PALETTE["coolwhite"][3])
    S4 = hex_to_rgba(PALETTE["coolwhite"][4])
    W5 = hex_to_rgba(PALETTE["white"][5])
    W6 = hex_to_rgba(PALETTE["white"][6])

    # Frozen water / ice ramp (inside basin)
    G2 = hex_to_rgba(PALETTE["glass"][2])
    G3 = hex_to_rgba(PALETTE["glass"][3])
    G4 = hex_to_rgba(PALETTE["glass"][4])
    G5 = hex_to_rgba(PALETTE["glass"][5])
    G6 = hex_to_rgba(PALETTE["glass"][6])

    # Wood ramp (long handle + brush backplate block)
    W_OUT = hex_to_rgba(PALETTE["wood"][0])
    W_SHD = hex_to_rgba(PALETTE["floorwood"][1])
    W_DRK = hex_to_rgba(PALETTE["floorwood"][2])
    W_MID = hex_to_rgba(PALETTE["floorwood"][3])
    W_LIT = hex_to_rgba(PALETTE["floorwood"][4])
    W_BRT = hex_to_rgba(PALETTE["floorwood"][5])
    W_HGL = hex_to_rgba(PALETTE["cedar"][6])

    # Red binding / mounting ferrule collar
    R0 = hex_to_rgba(PALETTE["red"][0])
    R1 = hex_to_rgba(PALETTE["red"][1])
    R2 = hex_to_rgba(PALETTE["red"][2])
    R3 = hex_to_rgba(PALETTE["red"][3])
    R4 = hex_to_rgba(PALETTE["red"][4])
    R5 = hex_to_rgba(PALETTE["red"][5])

    # Stiff scrubbing bristles ramp
    B0 = hex_to_rgba(PALETTE["straw"][0])
    B1 = hex_to_rgba(PALETTE["straw"][1])
    B2 = hex_to_rgba(PALETTE["straw"][2])
    B3 = hex_to_rgba(PALETTE["straw"][3])
    B4 = hex_to_rgba(PALETTE["straw"][4])
    B5 = hex_to_rgba(PALETTE["straw"][5])
    B6 = hex_to_rgba(PALETTE["yellow"][5])

    # ---------------------------------------------------------
    # 1. Ground contact shadows (opaque dark ramp shades)
    # ---------------------------------------------------------
    # Under stone birdbath plinth
    put(px, 3, 27, SH_SOFT)
    put(px, 17, 27, SH_SOFT)
    put_span(px, 3, 4, 28, SH_SOFT)
    put_span(px, 5, 15, 28, SH_DEEP)
    put_span(px, 5, 6, 29, SH_SOFT)
    put_span(px, 7, 13, 29, SH_DEEP)
    put_span(px, 14, 15, 29, SH_SOFT)

    # Under stiff scrubbing brush bristles
    put_span(px, 15, 16, 28, SH_SOFT)
    put_span(px, 17, 23, 28, SH_DEEP)
    put_span(px, 16, 17, 29, SH_SOFT)
    put_span(px, 18, 29, 29, SH_DEEP)
    put(px, 30, 29, SH_SOFT)
    put_span(px, 22, 23, 30, SH_SOFT)
    put_span(px, 24, 28, 30, SH_DEEP)
    put(px, 29, 30, SH_SOFT)

    # ---------------------------------------------------------
    # 2. Small stone birdbath: plinth base & baluster column
    # ---------------------------------------------------------
    # Stepped stone plinth base (y = 24..28, centered at x = 10)
    put_row(px, 5, 24, [T0, T6, T5, T5, T4, T3, T3, T2, T2, T1, T0])
    put_row(px, 4, 25, [T0, T6, T6, T5, T5, T4, T4, T3, T3, T2, T2, T1, T0])
    put_row(px, 4, 26, [T0, T5, T5, T4, T4, T3, T2, T3, T2, T2, T1, T1, T0])
    put_row(px, 4, 27, [T0, T0, T4, T4, T3, T3, T2, T2, T2, T1, T1, T0, T0])
    put_span(px, 6, 14, 28, T0)

    # Small frost/snow drift settled on top-left ledge of plinth
    put_row(px, 5, 24, [S0, W6, W5])
    put_row(px, 4, 25, [S0, W6, W5, S3, S1])
    put_row(px, 5, 26, [S2, S1, S0])

    # Carved baluster pedestal column (y = 16..23, centered at x = 10)
    put_row(px, 7, 16, [T0, T2, T1, T1, T1, T1, T0])
    put_row(px, 7, 17, [T0, T4, T3, T2, T1, T1, T0])
    put_row(px, 7, 18, [T0, T5, T4, T3, T2, T1, T0])
    put_row(px, 6, 19, [T0, T5, T6, T5, T4, T3, T2, T1, T0])
    put_row(px, 6, 20, [T0, T5, T6, T5, T3, T2, T2, T1, T0])
    put_row(px, 6, 21, [T0, T4, T5, T4, T3, T2, T2, T1, T0])
    put_row(px, 7, 22, [T0, T4, T4, T3, T2, T1, T0])
    put_row(px, 6, 23, [T0, T5, T5, T4, T4, T3, T2, T1, T0])

    # ---------------------------------------------------------
    # 3. Birdbath basin, frozen water center & thick snow cap
    # ---------------------------------------------------------
    # y = 4..15: 3/4 top-down stone bowl capped with pillowy snow
    put_span(px, 5, 14, 4, S0)
    put_row(px, 3, 5, [S0, S0, W6, W6, W6, W6, W6, W6, W5, W5, W5, S4, S0, S0])
    put_row(px, 2, 6, [S0, W6, W6, W6, W6, W6, W6, W5, W5, W5, W5, S4, S4, S3, S0, S0, S0])
    put_row(px, 1, 7, [S0, W6, W6, W6, W6, W6, W5, W5, W5, S3, S3, S3, S3, S2, S2, S3, S3, S2, S0])
    put_row(px, 1, 8, [S0, W6, W6, W6, W6, W5, W5, S2, G2, G3, G3, G2, G2, G2, S1, S3, S2, S1, S0])
    put_row(px, 1, 9, [S0, W5, W5, W5, S4, S4, S2, G3, G4, G5, G6, G6, G4, G3, G2, T2, S2, S1, S0])
    put_row(px, 1, 10, [S0, S4, S4, S3, S3, S2, S1, G4, G5, G4, G5, G4, G3, G3, T3, T1, T2, T1, T0])
    put_row(px, 1, 11, [S0, S3, S3, S3, S2, S2, S0, T4, T5, T6, T5, T4, T4, T3, T2, T1, T1, T0])
    put_row(px, 2, 12, [S0, S1, S1, S1, S0, T2, T4, T5, T4, T4, T3, T3, T2, T2, T1, T1, T0])
    put_row(px, 2, 13, [T0, S0, S0, S0, T2, T2, T4, T4, T4, T3, T3, T2, T2, T2, T1, T0])
    put_row(px, 3, 14, [T0, T3, T3, T3, T3, T3, T3, T2, T2, T2, T1, T1, T1, T0])
    put_row(px, 5, 15, [T0, T0, T2, T2, T2, T1, T1, T1, T0, T0])

    # ---------------------------------------------------------
    # 4. Stiff-bristled scrubbing brush leaning on birdbath
    # ---------------------------------------------------------
    # Wooden brush head block (3/4 top plane + front bevel face, x = 17..29, y = 19..24)
    put_span(px, 18, 20, 19, W_OUT)
    put_row(px, 17, 20, [W_OUT, W_HGL, W_BRT, W_BRT, W_BRT])
    put_span(px, 26, 28, 20, W_OUT)

    put_row(px, 17, 21, [W_OUT, W_BRT, W_BRT, W_BRT, W_LIT, W_LIT, W_LIT, W_LIT, W_LIT, W_LIT, W_MID, W_MID, W_OUT])
    put_row(px, 17, 22, [W_OUT, W_MID, W_MID, W_MID, W_DRK, W_DRK, W_LIT, W_MID, W_MID, W_MID, W_MID, W_DRK, W_OUT])
    put_row(px, 17, 23, [W_OUT, W_OUT, W_OUT, W_OUT, W_OUT, W_OUT, W_DRK, W_DRK, W_DRK, W_SHD, W_SHD, W_SHD, W_OUT])
    put_span(px, 23, 29, 24, W_OUT)

    # Stiff vertical scrubbing bristles flaring below wooden block (x = 16..30, y = 24..29)
    for y in range(24, 28):
        put(px, 16, y, B0)
    for y in range(25, 29):
        put(px, 30, y, B0)

    # Left half bristle bundles & grooves (x = 17..22, starting y = 24)
    left_bristle_cols = {
        17: [B4, B6, B5, B4, B0],
        18: [B4, B5, B5, B4, B0],
        19: [B2, B3, B2, B0],
        20: [B4, B5, B5, B3, B0],
        21: [B2, B3, B2, B0],
        22: [B3, B4, B4, B3, B0],
    }
    for x, col_shades in left_bristle_cols.items():
        for dy, c in enumerate(col_shades):
            put(px, x, 24 + dy, c)

    # Right half bristle bundles & grooves (x = 23..29, starting y = 25)
    right_bristle_cols = {
        23: [B1, B2, B2, B0],
        24: [B3, B4, B4, B3, B0],
        25: [B1, B2, B1, B0],
        26: [B3, B4, B3, B2, B0],
        27: [B1, B2, B1, B0],
        28: [B2, B3, B3, B2, B0],
        29: [B1, B2, B2, B1, B0],
    }
    for x, col_shades in right_bristle_cols.items():
        for dy, c in enumerate(col_shades):
            put(px, x, 25 + dy, c)

    # Long diagonal wooden handle leaning against birdbath right rim (y = 1..16)
    put_row(px, 14, 1, [W_OUT, W_OUT])
    put_row(px, 13, 2, [W_OUT, W_HGL, W_LIT, W_OUT])
    for step_idx, y_top in enumerate(range(3, 17, 2)):
        x0 = 14 + step_idx
        put_row(px, x0, y_top, [W_OUT, W_BRT, W_MID, W_OUT])
        put_row(px, x0, y_top + 1, [W_OUT, W_LIT, W_DRK, W_OUT])

    # Red binding / metal socket collar joining handle to wooden brush block (y = 17..20)
    put_row(px, 21, 17, [R0, R5, R3, R0])
    put_row(px, 21, 18, [R0, R4, R2, R0])
    put_row(px, 21, 19, [R0, R4, R3, R1, R0])
    put_row(px, 22, 20, [R0, R2, R1, R0])

    return img


def validate_sprite(img, allowed_rgb, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    allowed_rgb = build_allowed_rgb()

    sprites = {
        "fa-frosted-birdbath-brush": (draw_frosted_birdbath_brush(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, allowed_rgb, expected_size=size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()