import sys
import os
import math
import random
from pathlib import Path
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

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}

def validate_image(img, name):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r,g,b)} at ({x},{y})")

def put_row(px, y, x_start, colors):
    for i, c in enumerate(colors):
        if c is not None:
            px[x_start + i, y] = c

def draw_signal_cones():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    px = img.load()

    K = PAL["kuro"]      # Black wicker
    CR = PAL["cream"]    # Pale cord
    ST = PAL["straw"]    # Cord bindings
    SH = PAL["asphalt"]  # Contact shadow

    # 1. Top Hanging Cord & Iron/Rope Loop (y = 0..2)
    put_row(px, 0, 6, [CR[1], CR[5], CR[4], CR[1]])
    put_row(px, 1, 6, [CR[0], CR[4], CR[2], CR[0]])
    put_row(px, 2, 6, [ST[0], ST[4], ST[2], ST[0]])

    # 2. Upper Cone - 3/4 top-down Circular Rim at top (y = 3..7, 5px tall oval)
    # The broad circular opening is seen from 3/4 above, showing the dark inside hollow
    put_row(px, 3, 3, [K[0], K[3], K[5], K[5], K[4], K[4], K[3], K[2], K[1], K[0]])
    put_row(px, 4, 2, [K[0], K[4], K[1], K[0], K[0], K[0], K[1], K[1], K[2], K[2], K[1], K[0]])
    put_row(px, 5, 2, [K[0], K[3], K[0], K[1], CR[1], CR[0], K[0], K[1], K[2], K[3], K[1], K[0]])
    put_row(px, 6, 2, [K[0], K[4], K[5], K[4], K[3], K[3], K[2], K[2], K[3], K[2], K[1], K[0]])
    put_row(px, 7, 3, [K[0], K[2], K[4], K[5], K[4], K[3], K[2], K[2], K[1], K[0]])

    # 3. Upper Cone - Tapered Open-Weave Body (y = 8..13, tapers down to tip)
    # Shows lattice weave texture + occasional pale cord/gap peeking through
    put_row(px, 8,  3, [K[0], K[3], K[1], K[4], K[1], K[3], K[1], K[2], K[1], K[0]])
    put_row(px, 9,  4, [K[0], K[4], K[2], K[4], K[2], K[3], K[1], K[0]])
    put_row(px, 10, 4, [K[0], K[2], K[4], K[1], K[3], K[1], K[2], K[0]])
    put_row(px, 11, 5, [K[0], K[4], K[2], K[3], K[1], K[0]])
    put_row(px, 12, 5, [K[0], K[2], K[4], K[1], K[2], K[0]])
    put_row(px, 13, 6, [K[0], K[3], K[2], K[0]])

    # 4. Tip-to-Tip Pale Cord Lashing / Knot (y = 14..16)
    put_row(px, 14, 6, [CR[0], CR[5], CR[3], CR[0]])
    put_row(px, 15, 5, [CR[0], CR[4], CR[6], CR[4], CR[2], CR[0]])
    put_row(px, 16, 6, [CR[0], CR[4], CR[2], CR[0]])

    # 5. Lower Cone - Tapered Open-Weave Body expanding downwards (y = 17..24)
    put_row(px, 17, 6, [K[0], K[4], K[2], K[0]])
    put_row(px, 18, 5, [K[0], K[3], K[4], K[2], K[1], K[0]])
    put_row(px, 19, 5, [K[0], K[4], K[1], K[3], K[2], K[0]])
    put_row(px, 20, 4, [K[0], K[3], K[4], K[1], K[3], K[1], K[2], K[0]])
    put_row(px, 21, 4, [K[0], K[4], K[1], K[4], K[2], K[3], K[1], K[0]])
    put_row(px, 22, 3, [K[0], K[3], K[4], K[1], K[4], K[1], K[3], K[1], K[2], K[0]])
    put_row(px, 23, 3, [K[0], K[4], K[1], K[4], K[2], K[4], K[1], K[3], K[1], K[0]])
    put_row(px, 24, 2, [K[0], K[3], K[4], K[2], K[4], K[1], K[3], K[1], K[2], K[1], K[1], K[0]])

    # 6. Lower Cone - Broad 3/4 Circular Rim at Bottom (y = 25..29)
    # Upper lip of bottom rim catches top-left light; underside shows shaded depth and tail cord
    put_row(px, 25, 2, [K[0], K[4], K[5], K[5], K[4], K[4], K[3], K[3], K[2], K[2], K[1], K[0]])
    put_row(px, 26, 2, [K[0], K[3], K[4], K[3], K[2], K[2], K[1], K[1], K[2], K[2], K[1], K[0]])
    put_row(px, 27, 2, [K[0], K[2], K[1], K[0], K[0], CR[2], CR[1], K[0], K[0], K[1], K[1], K[0]])
    put_row(px, 28, 3, [K[0], K[1], K[2], K[2], CR[4], CR[2], K[1], K[1], K[1], K[0]])

    # 7. Ground Contact Shadow + Lower Cord Tail (y = 29..31)
    put_row(px, 29, 3, [SH[1], SH[0], SH[0], CR[0], CR[3], CR[1], SH[0], SH[0], SH[1], SH[1]])
    put_row(px, 30, 4, [SH[1], SH[0], SH[0], SH[0], SH[0], SH[0], SH[1], SH[1]])

    return img

def draw_harbor_punt_poles():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    px = img.load()

    CR = PAL["cream"]     # Pale wrapped grips
    KI = PAL["kinari"]    # Pale ash wood highlights
    ST = PAL["straw"]     # Ash shaft midtones
    CE = PAL["cedar"]     # Warm wood core/underside
    WD = PAL["wood"]      # Dark wood outline
    YL = PAL["yellow"]    # Brass forked shoes
    OR = PAL["orange"]    # Warm brass shadow
    SH = PAL["pavement"]  # Ground contact shadow

    def draw_pole(x0, x_grip_end, x_ferrule_start, y_base_left, slope_per_px, is_front=False):
        for x in range(x0, x_ferrule_start):
            y = int(round(y_base_left + (x - x0) * slope_per_px))
            is_grip = (x < x_grip_end)
            is_cap = (x == x0)
            is_collar = (x == x_grip_end)

            if is_cap:
                # Rounded end cap of grip
                px[x, y + 1] = CR[0]
                px[x, y + 2] = CR[4]
                px[x, y + 3] = CR[2]
                px[x, y + 4] = CR[0]
                px[x, y + 5] = SH[0]
            elif is_grip:
                # Pale cord/canvas grip with periodic ribbing and 3/4 top plane highlight
                rib = ((x - x0) % 2 == 0)
                px[x, y]     = CR[0]
                px[x, y + 1] = CR[6] if not rib else CR[5]  # Top plane (brightest)
                px[x, y + 2] = CR[4] if not rib else CR[3]  # Upper front face
                px[x, y + 3] = CR[2] if not rib else CR[1]  # Lower front face
                px[x, y + 4] = CR[0]                        # Bottom outline
                px[x, y + 5] = SH[0]                        # Contact shadow
            elif is_collar:
                # Brass/dark leather binding ring separating grip from ash shaft
                px[x, y]     = YL[0]
                px[x, y + 1] = YL[4]
                px[x, y + 2] = YL[3]
                px[x, y + 3] = YL[1]
                px[x, y + 4] = YL[0]
                px[x, y + 5] = SH[0]
            else:
                # Long pale ash wood shaft in 3/4 top-down cylindrical shading
                grain = ((x * 3 + (1 if is_front else 0)) % 7 == 0)
                px[x, y]     = WD[1]
                px[x, y + 1] = KI[5] if not grain else CR[4]  # Top plane catch-light
                px[x, y + 2] = CR[4] if not grain else ST[4]  # Upper front plane
                px[x, y + 3] = CE[4] if not grain else CE[3]  # Shaded lower cylindrical face
                px[x, y + 4] = WD[0]                          # Dark wood bottom edge
                px[x, y + 5] = SH[0]                          # Ground contact shadow

    def draw_brass_shoe(x_start, y_top):
        # Brass socket collar (4 px wide, 5 px tall + contact shadow)
        for dx in range(4):
            x = x_start + dx
            rivet = (dx == 1)
            px[x, y_top]     = YL[0]
            px[x, y_top + 1] = YL[5] if not rivet else YL[3]  # Top plane metallic reflection
            px[x, y_top + 2] = YL[4] if not rivet else YL[5]  # Front cylinder
            px[x, y_top + 3] = OR[2]                          # Warm brass shadow
            px[x, y_top + 4] = YL[0]                          # Bottom outline
            if y_top + 5 < 16:
                px[x, y_top + 5] = SH[0]

        # Brass forked body dividing into two curved prongs (6 px wide)
        xf = x_start + 4
        # Column 0: Thick fork neck (y_top-1 to y_top+5)
        px[xf, y_top - 1] = YL[0]
        px[xf, y_top]     = YL[5]
        px[xf, y_top + 1] = YL[4]
        px[xf, y_top + 2] = YL[2]
        px[xf, y_top + 3] = YL[4]
        px[xf, y_top + 4] = OR[2]
        px[xf, y_top + 5] = YL[0]
        if y_top + 6 < 16:
            px[xf, y_top + 6] = SH[0]

        # Column 1: Fork crotch opening in center
        px[xf + 1, y_top - 1] = YL[0]
        px[xf + 1, y_top]     = YL[5]
        px[xf + 1, y_top + 1] = YL[2]
        px[xf + 1, y_top + 2] = YL[0]  # Inner fork hollow outline
        px[xf + 1, y_top + 3] = YL[4]
        px[xf + 1, y_top + 4] = OR[2]
        px[xf + 1, y_top + 5] = YL[0]
        if y_top + 6 < 16:
            px[xf + 1, y_top + 6] = SH[0]

        # Column 2: Upper & Lower Prongs diverge
        px[xf + 2, y_top - 2] = YL[0]
        px[xf + 2, y_top - 1] = YL[5]
        px[xf + 2, y_top]     = YL[3]
        px[xf + 2, y_top + 1] = YL[0]
        # y_top + 2 is open space between prongs (or shows underlying layer!)
        px[xf + 2, y_top + 3] = YL[0]
        px[xf + 2, y_top + 4] = YL[4]
        px[xf + 2, y_top + 5] = OR[2]
        px[xf + 2, y_top + 6] = YL[0]

        # Column 3: Extended prong blades
        px[xf + 3, y_top - 2] = YL[0]
        px[xf + 3, y_top - 1] = YL[5]
        px[xf + 3, y_top]     = YL[2]
        px[xf + 3, y_top + 1] = YL[0]

        px[xf + 3, y_top + 3] = YL[0]
        px[xf + 3, y_top + 4] = YL[4]
        px[xf + 3, y_top + 5] = YL[2]
        px[xf + 3, y_top + 6] = YL[0]

        # Column 4: Tapered prong tips with blunt punt-shoe ends
        px[xf + 4, y_top - 2] = YL[0]
        px[xf + 4, y_top - 1] = YL[4]
        px[xf + 4, y_top]     = YL[0]

        px[xf + 4, y_top + 4] = YL[0]
        px[xf + 4, y_top + 5] = YL[3]
        px[xf + 4, y_top + 6] = YL[0]

        # Column 5: Extreme tip outline
        px[xf + 5, y_top - 1] = YL[0]
        px[xf + 5, y_top + 5] = YL[0]

    # 1. Draw Rear Pole (starts left at x=1, y=2, slight downward angle to y=4 at x=34)
    draw_pole(x0=1, x_grip_end=11, x_ferrule_start=34, y_base_left=2, slope_per_px=2.0 / 33.0, is_front=False)
    draw_brass_shoe(x_start=34, y_top=4)

    # 2. Draw Front Pole (starts left at x=3, y=9, nearly parallel, angled slightly up to y=7 at x=36 so shoes overlap at right)
    draw_pole(x0=3, x_grip_end=14, x_ferrule_start=36, y_base_left=9, slope_per_px=-2.0 / 33.0, is_front=True)
    draw_brass_shoe(x_start=36, y_top=7)

    # 3. Clean Ground Contact Shadows at fork tips
    px[44, 14] = SH[0]
    px[45, 14] = SH[0]
    px[42, 11] = SH[0]

    return img

def main():
    random.seed(42)
    if len(sys.argv) < 2:
        out_dir = Path(".")
    else:
        out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-signal-cones": draw_signal_cones(),
        "fa-harbor-punt-poles": draw_harbor_punt_poles(),
    }

    for name, img in sprites.items():
        validate_image(img, name)
        img.save(os.path.join(out_dir, f"{name}.png"))

if __name__ == "__main__":
    main()