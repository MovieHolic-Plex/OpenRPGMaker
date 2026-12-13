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


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def px(img, x, y, color_hex):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def hline(img, x1, x2, y, color_hex):
    c = hex_to_rgba(color_hex)
    for x in range(min(x1, x2), max(x1, x2) + 1):
        if 0 <= x < img.width and 0 <= y < img.height:
            img.putpixel((x, y), c)


def vline(img, x, y1, y2, color_hex):
    c = hex_to_rgba(color_hex)
    for y in range(min(y1, y2), max(y1, y2) + 1):
        if 0 <= x < img.width and 0 <= y < img.height:
            img.putpixel((x, y), c)


def rect(img, x1, y1, x2, y2, color_hex):
    c = hex_to_rgba(color_hex)
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= x < img.width and 0 <= y < img.height:
                img.putpixel((x, y), c)


def draw_rocker_blotter_and_inkwell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Material ramps (3-5 shades used per material)
    W0, W1, W2, W3, W4 = (
        PALETTE["cha"][0],
        PALETTE["cha"][2],
        PALETTE["cha"][4],
        PALETTE["cha"][5],
        PALETTE["cha"][6],
    )
    P0, P1, P2, P3, P4 = (
        PALETTE["cream"][0],
        PALETTE["cream"][2],
        PALETTE["cream"][4],
        PALETTE["cream"][5],
        PALETTE["cream"][6],
    )
    B0, B1, B2, B3 = (
        PALETTE["yellow"][0],
        PALETTE["yellow"][2],
        PALETTE["yellow"][3],
        PALETTE["yellow"][5],
    )
    C0, C1, C2, C3 = (
        PALETTE["cedar"][0],
        PALETTE["cedar"][2],
        PALETTE["cedar"][4],
        PALETTE["cedar"][6],
    )
    G0, G1, G2, G3, G4 = (
        PALETTE["glass"][0],
        PALETTE["glass"][2],
        PALETTE["glass"][3],
        PALETTE["glass"][5],
        PALETTE["glass"][6],
    )
    I0, I1, I2, I3 = (
        PALETTE["navy"][0],
        PALETTE["navy"][1],
        PALETTE["navy"][2],
        PALETTE["navy"][3],
    )
    S0, S1, S2 = (
        PALETTE["asphalt"][0],
        PALETTE["asphalt"][1],
        PALETTE["asphalt"][2],
    )

    # ------------------------------------------------------------------
    # 1. SOFT CONTACT SHADOWS (opaque dark ramp shades under both items)
    # ------------------------------------------------------------------
    # Under rocker blotter's resting center belly (ends curve up off desk)
    px(img, 6, 28, S2)
    px(img, 7, 28, S0)
    hline(img, 13, 14, 28, S0)
    px(img, 15, 28, S1)
    px(img, 16, 28, S2)

    px(img, 7, 29, S1)
    hline(img, 8, 13, 29, S0)
    px(img, 14, 29, S1)
    px(img, 15, 29, S2)

    # Under ink bottle (right side, shifted slightly bottom-right)
    px(img, 29, 24, S1)
    px(img, 30, 24, S2)
    px(img, 22, 25, S1)
    hline(img, 23, 28, 25, S0)
    px(img, 29, 25, S1)
    px(img, 30, 25, S2)

    # ------------------------------------------------------------------
    # 2. CURVED WOODEN ROCKER INK BLOTTER (x = 1..19, center x = 10)
    # ------------------------------------------------------------------
    def rocker_y_bot(x):
        dx = abs(x - 10)
        if dx <= 2:
            return 28
        if dx <= 4:
            return 27
        if dx == 5:
            return 26
        if dx == 6:
            return 25
        if dx == 7:
            return 24
        if dx == 8:
            return 23
        return 22

    # Outer wrapped blotting paper silhouettes at x = 1 and x = 19
    vline(img, 1, 17, 22, P0)
    vline(img, 19, 17, 22, P0)

    # Left upturned end of pale blotting paper tucking into clamp slot (x = 2)
    px(img, 2, 17, P2)
    vline(img, 2, 18, 20, P4)
    vline(img, 2, 21, 22, P3)
    px(img, 2, 23, P0)

    # Right upturned end of pale blotting paper tucking into clamp slot (x = 18)
    px(img, 18, 17, P1)
    vline(img, 18, 18, 20, P2)
    vline(img, 18, 21, 22, P1)
    px(img, 18, 23, P0)

    # Interior curved rocker block + 3px pale blotting paper layer (x = 3..17)
    for x in range(3, 18):
        yb = rocker_y_bot(x)
        paper_top = yb - 3

        # Curved wooden rocker belly (y = 18 .. paper_top - 2)
        for y in range(18, paper_top - 1):
            if x == 3:
                c = W1
            elif x <= 7:
                c = W3
            elif x <= 11:
                c = W2
            elif x <= 14:
                c = W2 if y <= 19 else W1
            elif x <= 16:
                c = W1
            else:
                c = W0
            px(img, x, y, c)

        # Recessed clamp overhang shadow at y = 17
        px(img, x, 17, W1 if x <= 11 else W0)

        # Dark wood lower seam separating rocker wood from pale paper
        px(img, x, paper_top - 1, W1 if x <= 11 else W0)

        # Pale blotting paper band wrapped across curved base
        if x <= 9:
            c_top = P4
        elif x <= 14:
            c_top = P3
        else:
            c_top = P2

        if x <= 8:
            c_mid = P3
        elif x <= 13:
            c_mid = P2
        else:
            c_mid = P1

        if x <= 10:
            c_low = P2
        else:
            c_low = P1

        px(img, x, paper_top, c_top)
        px(img, x, paper_top + 1, c_mid)
        px(img, x, paper_top + 2, c_low)
        px(img, x, yb, P0)

    # Curved wood sheen & subtle wood grain on rocker front face
    px(img, 4, 18, W4)
    px(img, 5, 19, W4)
    px(img, 6, 20, W4)
    px(img, 7, 21, W4)
    hline(img, 8, 9, 21, W3)
    hline(img, 10, 11, 22, W1)

    # Flat rectangular 3/4 wooden top deck / lid (y = 8..16, x = 1..19)
    hline(img, 2, 18, 8, W0)
    vline(img, 1, 9, 16, W0)
    vline(img, 19, 9, 16, W0)

    # Top plane back bevel highlight (y = 9)
    hline(img, 2, 7, 9, W4)
    hline(img, 8, 14, 9, W3)
    hline(img, 15, 18, 9, W2)

    # Top plane surface (y = 10..14) shaded from top-left with wood grain
    for y in range(10, 15):
        for x in range(2, 19):
            if x <= 7:
                c = W3
            elif x <= 15:
                c = W2
            elif x <= 17:
                c = W2 if y <= 11 else W1
            else:
                c = W1
            px(img, x, y, c)

    # Top deck wood grain accents
    hline(img, 3, 4, 11, W4)
    px(img, 5, 13, W4)
    hline(img, 5, 6, 10, W2)
    px(img, 3, 13, W2)
    hline(img, 8, 9, 13, W3)
    hline(img, 14, 15, 12, W1)

    # Front top bevel edge catching top-left light (y = 15)
    hline(img, 2, 10, 15, W4)
    hline(img, 11, 15, 15, W3)
    hline(img, 16, 18, 15, W2)

    # Front vertical lip of wooden clamping lid (y = 16)
    hline(img, 2, 8, 16, W2)
    hline(img, 9, 15, 16, W1)
    hline(img, 16, 18, 16, W0)

    # Cast shadow of round knob onto top deck (bottom-right)
    hline(img, 13, 14, 10, W1)
    hline(img, 12, 15, 11, W1)
    hline(img, 10, 13, 12, W1)

    # Brass mounting ferrule / washer at base of knob (y = 10..11, x = 8..12)
    px(img, 9, 10, B2)
    px(img, 10, 10, B1)
    px(img, 11, 10, B0)
    px(img, 8, 11, B0)
    px(img, 9, 11, B3)
    px(img, 10, 11, B2)
    px(img, 11, 11, B1)
    px(img, 12, 11, B0)

    # Round turned wooden knob handle on top (y = 4..9, x = 7..13)
    hline(img, 8, 12, 4, W0)

    px(img, 7, 5, W0)
    hline(img, 8, 9, 5, W4)
    hline(img, 10, 11, 5, W3)
    px(img, 12, 5, W2)
    px(img, 13, 5, W0)

    px(img, 7, 6, W0)
    hline(img, 8, 9, 6, W4)
    px(img, 10, 6, W3)
    px(img, 11, 6, W2)
    px(img, 12, 6, W1)
    px(img, 13, 6, W0)

    px(img, 7, 7, W0)
    hline(img, 8, 9, 7, W3)
    px(img, 10, 7, W2)
    hline(img, 11, 12, 7, W1)
    px(img, 13, 7, W0)

    px(img, 7, 8, W0)
    hline(img, 8, 9, 8, W2)
    hline(img, 10, 12, 8, W1)
    px(img, 13, 8, W0)

    px(img, 8, 9, W0)
    hline(img, 9, 11, 9, W1)
    px(img, 12, 9, W0)

    # ------------------------------------------------------------------
    # 3. GLASS INK BOTTLE BESIDE BLOTTER (x = 21..29, y = 3..24)
    # ------------------------------------------------------------------
    # Cork stopper in 3/4 view (y = 3..6, x = 23..27)
    hline(img, 24, 26, 3, C0)

    px(img, 23, 4, C0)
    hline(img, 24, 25, 4, C3)
    px(img, 26, 4, C2)
    px(img, 27, 4, C0)

    px(img, 23, 5, C0)
    hline(img, 24, 25, 5, C2)
    px(img, 26, 5, C1)
    px(img, 27, 5, C0)

    px(img, 23, 6, C0)
    px(img, 24, 6, C2)
    hline(img, 25, 26, 6, C1)
    px(img, 27, 6, C0)

    # Flared glass bottle lip (y = 7..8, x = 22..28)
    px(img, 22, 7, G0)
    hline(img, 23, 24, 7, G4)
    px(img, 25, 7, G3)
    hline(img, 26, 27, 7, G2)
    px(img, 28, 7, G0)

    px(img, 22, 8, G0)
    px(img, 23, 8, G3)
    hline(img, 24, 25, 8, G2)
    hline(img, 26, 27, 8, G1)
    px(img, 28, 8, G0)

    # Narrow glass neck (y = 9, x = 23..27)
    px(img, 23, 9, G0)
    px(img, 24, 9, G3)
    px(img, 25, 9, G2)
    px(img, 26, 9, G1)
    px(img, 27, 9, G0)

    # 3/4 top plane of glass bottle shoulder (y = 10..13, x = 21..29)
    px(img, 22, 10, G0)
    hline(img, 23, 24, 10, G3)
    hline(img, 25, 26, 10, G2)
    px(img, 27, 10, G1)
    px(img, 28, 10, G0)

    px(img, 21, 11, G0)
    hline(img, 22, 23, 11, G4)
    hline(img, 24, 26, 11, G3)
    hline(img, 27, 28, 11, G2)
    px(img, 29, 11, G0)

    px(img, 21, 12, G0)
    px(img, 22, 12, G4)
    px(img, 23, 12, G3)
    hline(img, 24, 26, 12, I3)  # dark ink visible beneath top shoulder glass
    px(img, 27, 12, G2)
    px(img, 28, 12, G1)
    px(img, 29, 12, G0)

    # Front shoulder bevel highlight (y = 13)
    px(img, 21, 13, G0)
    hline(img, 22, 23, 13, G4)
    hline(img, 24, 26, 13, G3)
    px(img, 27, 13, G2)
    px(img, 28, 13, G1)
    px(img, 29, 13, G0)

    # Vertical front glass body filled with dark ink (y = 14..22, x = 21..29)
    vline(img, 21, 14, 23, G0)
    vline(img, 29, 14, 23, G0)

    # Left glass specular reflection strip (x = 22)
    vline(img, 22, 14, 16, G4)
    vline(img, 22, 17, 20, G3)
    vline(img, 22, 21, 22, G2)

    # Liquid ink interior (y = 14..22, x = 23..28)
    hline(img, 23, 24, 14, I3)
    hline(img, 25, 26, 14, I2)
    px(img, 27, 14, I1)
    px(img, 28, 14, I0)

    for y in range(15, 23):
        hline(img, 23, 24, y, I2)
        hline(img, 25, 26, y, I1)
        hline(img, 27, 28, y, I0)

    # Small cream paper label on front of ink bottle (y = 16..20, x = 23..27)
    px(img, 23, 16, P4)
    hline(img, 24, 25, 16, P3)
    px(img, 26, 16, P2)
    px(img, 27, 16, P1)

    hline(img, 23, 24, 17, P3)
    px(img, 25, 17, I2)
    px(img, 26, 17, P2)
    px(img, 27, 17, P1)

    px(img, 23, 18, P3)
    px(img, 24, 18, I2)
    px(img, 25, 18, I1)
    px(img, 26, 18, I0)
    px(img, 27, 18, P1)

    px(img, 23, 19, P3)
    hline(img, 24, 26, 19, P2)
    px(img, 27, 19, P1)

    hline(img, 23, 25, 20, P2)
    px(img, 26, 20, P1)
    px(img, 27, 20, P0)

    # Thick refracting glass base (y = 23..24)
    hline(img, 22, 23, 23, G3)
    hline(img, 24, 26, 23, G2)
    hline(img, 27, 28, 23, G1)
    hline(img, 22, 28, 24, G0)

    return img


def validate_sprite(img, expected_size):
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
                raise ValueError(f"Pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_rocker_blotter_and_inkwell()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-walking-ink-blotter.png"), "PNG")


if __name__ == "__main__":
    main()