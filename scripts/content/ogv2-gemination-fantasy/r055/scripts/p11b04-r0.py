import math
import os
import pathlib
import random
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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp in PALETTE.values():
    for c in ramp:
        rgba = hex_to_rgba(c)
        ALLOWED_RGB.add(rgba[:3])


def put_px(img, x, y, hx):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hx))


def stamp_with_outline(img, pixel_map, outline_hx):
    for (x, y) in list(pixel_map.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in pixel_map:
                put_px(img, nx, ny, outline_hx)
    for (x, y), hx in pixel_map.items():
        put_px(img, x, y, hx)


def dy_u(u):
    # Clean 3/4 oblique step across the width of the chair (u = 0 near .. 11 far)
    if u < 0:
        return 0
    if u > 11:
        return -6
    return -(u + 1) // 2 if u <= 10 else -6


def draw_inkwave_rocker():
    random.seed(42)
    W, H = 32, 48
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Material shorthand colors
    W0, W1, W2, W3, W4, W5, W6 = PALETTE["wood"]
    C5 = PALETTE["cedar"][5]
    K0, K1, K2, K3, K4, K5 = PALETTE["kuro"][:6]
    B0 = PALETTE["glass"][0]
    G3, G4, G5, G6 = PALETTE["glass"][3:7]
    B1, B2, B3, B4, B5, B6 = PALETTE["blue"]
    CW5 = PALETTE["coolwhite"][5]
    S0, S1 = PALETTE["asphalt"][0], PALETTE["asphalt"][1]

    # -------------------------------------------------------------------------
    # 0. Soft opaque contact shadows under the grounded bellies of both rockers
    # -------------------------------------------------------------------------
    for x in range(15, 25):
        put_px(img, x, 40, S0 if 17 <= x <= 22 else S1)
    for x in (15, 16, 23, 24):
        put_px(img, x, 39, S1)

    for x in range(7, 17):
        put_px(img, x, 46, S0 if 9 <= x <= 14 else S1)
    for x in (7, 8, 15, 16):
        put_px(img, x, 45, S1)

    # -------------------------------------------------------------------------
    # 1. Far Crescent Rocker (x = 9..30, belly at y = 36..39)
    # -------------------------------------------------------------------------
    far_rocker = {}
    for x in range(10, 30):
        dx = (x - 19.5) / 10.5
        lift = int(round((dx * dx) * 6.0))
        yb = 39 - lift
        top_c = W5 if x >= 24 else W4
        far_rocker[(x, yb - 2)] = top_c
        far_rocker[(x, yb - 1)] = W2
    # Crescent scroll tips
    far_rocker[(29, 31)] = W5
    far_rocker[(10, 31)] = W4
    stamp_with_outline(img, far_rocker, W0)

    # -------------------------------------------------------------------------
    # 2. Far Chair Legs & Wooden Cross-Stretchers
    # -------------------------------------------------------------------------
    def build_leg(x_top, y_top, x_bot, y_bot, c_lit, c_mid):
        px = {}
        span = max(1, y_bot - y_top)
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / span
            cx = int(round(x_top + (x_bot - x_top) * t))
            px[(cx, y)] = c_lit
            if y <= y_top + 3:
                px[(cx + 1, y)] = c_mid
        return px

    far_legs = {}
    far_legs.update(build_leg(16, 26, 13, 34, W3, W2))
    far_legs.update(build_leg(25, 26, 26, 34, W4, W2))
    stamp_with_outline(img, far_legs, W0)
    # Clean mortise join into far rocker
    put_px(img, 13, 35, W3)
    put_px(img, 26, 35, W4)

    # Cross-stretchers connecting near legs to far legs
    stretchers = {}
    for i in range(9):
        sy_off = int(round(i * 6 / 8.0))
        stretchers[(6 + i, 39 - sy_off)] = W3
        stretchers[(18 + i, 39 - sy_off)] = W4
    stamp_with_outline(img, stretchers, W0)

    # -------------------------------------------------------------------------
    # 3. Far Wooden Armrest & Spindles
    # -------------------------------------------------------------------------
    far_arm = {}
    # Center spindle & front arm post (open transparent gaps on either side)
    for y in range(19, 25):
        far_arm[(21, y)] = W3
        far_arm[(26, y)] = W4
        far_arm[(27, y)] = W2
    # Top rail of far armrest
    for x in range(15, 28):
        far_arm[(x, 17)] = W5 if 17 <= x <= 25 else W4
        far_arm[(x, 18)] = W3
    far_arm[(28, 18)] = W4
    far_arm[(28, 19)] = W2
    stamp_with_outline(img, far_arm, W0)

    # -------------------------------------------------------------------------
    # 4. Tall Slatted Backrest: Wooden Outer Frame, Painted Blue Ink Wave Slats,
    #    and Glossy Black Wave-Crest Top Curling Forward
    # -------------------------------------------------------------------------
    def lean_x(t):
        if t <= 3:
            return 0
        if t <= 9:
            return -1
        if t <= 15:
            return -2
        return -3

    # 4a. Interior slatted panel (u = 1..10, t = 1..19)
    # Vertical grooves at u = 1, 4, 7, 10 separate three 2px-wide vertical slats:
    # Slat 1: u = 2,3 | Slat 2: u = 5,6 | Slat 3: u = 8,9
    slat_pixels = {}

    # Wave height profile across u = 2..9 for two sweeping Japanese ink waves
    upper_crest = {2: 14, 3: 15, 5: 15, 6: 13, 8: 11, 9: 10}
    lower_crest = {2: 7, 3: 8, 5: 9, 6: 8, 8: 7, 9: 6}

    for u in range(1, 11):
        bx = 5 + u
        by = 31 + dy_u(u)
        for t in range(1, 20):
            px_x = bx + lean_x(t)
            px_y = by - t

            if t <= 2:
                # Lower wooden backrest rail above seat
                slat_pixels[(px_x, px_y)] = W4 if t == 2 else W2
                continue

            if t == 19:
                # Upper mortise groove beneath the glossy black wave crest
                slat_pixels[(px_x, px_y)] = K0 if u in (1, 4, 7, 10) else K1
                continue

            # Vertical slat separation grooves (1px dark recessed channels)
            if u in (1, 4, 7, 10):
                slat_pixels[(px_x, px_y)] = K0
                continue

            is_left_half = u in (2, 5, 8)
            uc = upper_crest[u]
            lc = lower_crest[u]

            # Painted blue ink wave mural across the 3 glossy dark slats
            if (u == 5 and t == 16) or (u == 3 and t == 16):
                # Breaking wave foam spray dot
                c = CW5 if u == 5 else G6
            elif t == uc:
                # Upper wave foam crest
                c = CW5 if (u in (3, 5) and is_left_half) else G6
            elif t == uc - 1:
                c = G5 if is_left_half else B5
            elif uc - 3 <= t <= uc - 2:
                c = B4 if is_left_half else B3
            elif t == lc:
                # Secondary lower wave foam crest
                c = CW5 if u == 5 else (G6 if is_left_half else G5)
            elif lc - 1 <= t < lc:
                c = B5 if is_left_half else B4
            elif t < lc - 1:
                c = B3 if is_left_half else B2
            elif lc < t < uc - 3:
                # Deep indigo wave trough between upper and lower swells
                c = B2 if is_left_half else B1
            else:
                # Glossy black lacquered slat background above the wave
                if t == 17 and is_left_half:
                    c = K3
                else:
                    c = K2 if is_left_half else K1

            slat_pixels[(px_x, px_y)] = c

    stamp_with_outline(img, slat_pixels, K0)

    # 4b. Wooden outer backrest stiles/posts (u = 0 near post, u = 11 far post)
    posts = {}
    for t in range(0, 21):
        lx = lean_x(t)
        # Far wooden post (u = 11)
        fx = 5 + 11 + lx
        fy = 31 + dy_u(11) - t
        posts[(fx, fy)] = W4 if t >= 10 else W3
        # Near wooden post (u = 0)
        nx = 5 + lx
        ny = 31 - t
        posts[(nx, ny)] = W6 if 10 <= t <= 19 else W5
    stamp_with_outline(img, posts, W0)

    # 4c. Glossy black wave-crest top rail curling forward above the backrest
    # Cross-section curls from (-3, 20) up over (-1..+1, 22) and down-forward to (+3, 19..20)
    crest_offsets = [
        (-2, 20), (-2, 21),
        (-1, 20), (-1, 21), (-1, 22),
        (0, 21), (0, 22),
        (1, 21), (1, 22),
        (2, 20), (2, 21),
        (3, 19), (3, 20),
    ]
    crest_pixels = {}
    for u in range(0, 12):
        bx = 5 + u
        by = 31 + dy_u(u)
        for ox, oy in crest_offsets:
            cx = bx + ox
            cy = by - oy
            if oy == 22:
                # Top convex crest catching top-left specular gloss
                if ox == 0 and u <= 7:
                    c = K5
                elif ox in (-1, 0):
                    c = K4 if u <= 8 else K3
                else:
                    c = K3
            elif ox == 3:
                # Forward-curling wave lip accented with blue ink & pale foam trim
                if oy == 20:
                    c = G6 if u in (2, 3, 6, 7) else G5
                else:
                    c = B3
            elif ox == 2 and oy == 20:
                c = B2
            elif ox == -2:
                c = K3 if oy == 21 else K2
            else:
                c = K2 if oy == 21 else K1
            crest_pixels[(cx, cy)] = c

    stamp_with_outline(img, crest_pixels, K0)

    # Carved wooden post scroll finials cradling both ends of the wave crest
    finials = {
        (3, 11): W6, (4, 10): C5, (4, 11): W5,
        (14, 5): W5, (15, 4): W5,
    }
    stamp_with_outline(img, finials, W0)

    # -------------------------------------------------------------------------
    # 5. Wooden Seat Apron & Plump Pale Blue Seat Cushion (3/4 Top Plane)
    # -------------------------------------------------------------------------
    apron = {}
    for f in range(0, 12):
        apron[(5 + f, 32)] = W4 if f <= 8 else W3
    for u in range(0, 12):
        ax = 16 + u
        ay = 32 + dy_u(u)
        apron[(ax, ay - 1)] = W3
        apron[(ax, ay)] = W2
    stamp_with_outline(img, apron, W0)

    cushion = {}
    for u in range(0, 11):
        for f in range(1, 12):
            cx = 5 + u + f
            cy = 31 + dy_u(u)
            if u == 0 and f < 11:
                # Near rounded edge of pale blue cushion
                cushion[(cx, 30)] = B6
                cushion[(cx, 31)] = G4
            elif f == 11:
                # Front-right thickness of cushion
                cushion[(cx, cy - 1)] = B5 if u <= 4 else G4
                cushion[(cx, cy)] = G4 if u <= 4 else G3
            else:
                # Clearly visible 3/4 top plane of the pale blue seat cushion
                top_y = cy - 1
                if f == 1:
                    c = G4
                elif (u == 4 and f == 5) or (u == 7 and f == 6):
                    # Tufted cushion button dimples
                    c = G4
                elif (u == 4 and f == 4) or (u == 7 and f == 5):
                    c = CW5
                elif 2 <= u <= 8 and 2 <= f <= 8:
                    c = G6
                elif u >= 9 or f >= 9:
                    c = G5
                else:
                    c = B6
                cushion[(cx, top_y)] = c
                # Fill sub-row so diagonal steps never leave holes
                cushion[(cx, cy)] = G5 if f < 10 else G4

    stamp_with_outline(img, cushion, B0)
    # Re-assert wooden seat apron directly below the near cushion edge
    for f in range(0, 12):
        put_px(img, 5 + f, 32, W4 if f <= 8 else W3)
        put_px(img, 5 + f, 33, W0)

    # -------------------------------------------------------------------------
    # 6. Foreground Near Wooden Armrest, Spindles, Legs & Crescent Rocker
    # -------------------------------------------------------------------------
    # Thin wooden armrest spindles in front of cushion (open gaps show blue cushion!)
    for y in range(26, 31):
        put_px(img, 9, y, W4)
        put_px(img, 10, y, W1)
        put_px(img, 13, y, W4)
        put_px(img, 14, y, W1)

    near_arm = {}
    # Sturdy front arm post
    for y in range(25, 32):
        near_arm[(16, y)] = W5
        near_arm[(17, y)] = W3
    # Near armrest top plane & side
    for x in range(4, 18):
        if 6 <= x <= 13:
            top_c = C5
        elif x <= 16:
            top_c = W6
        else:
            top_c = W5
        near_arm[(x, 24)] = top_c
        near_arm[(x, 25)] = W3
    # Curved scroll knuckle at front of near armrest
    near_arm[(18, 24)] = W5
    near_arm[(18, 25)] = W3
    near_arm[(18, 26)] = W2
    stamp_with_outline(img, near_arm, W0)
    # Seamless join to near back post
    put_px(img, 4, 24, W6)
    put_px(img, 5, 24, C5)

    # Near foreground legs
    near_legs = {}
    near_legs.update(build_leg(5, 33, 4, 41, W5, W3))
    near_legs.update(build_leg(16, 33, 17, 41, W5, W3))
    stamp_with_outline(img, near_legs, W0)

    # Near foreground curved crescent rocker (x = 1..22, belly at y = 42..45)
    near_rocker = {}
    for x in range(2, 22):
        dx = (x - 11.5) / 10.5
        lift = int(round((dx * dx) * 6.0))
        yb = 45 - lift
        if 17 <= x <= 21:
            top_c = C5
        elif 5 <= x <= 16:
            top_c = W6
        else:
            top_c = W5
        side_c = W4 if x <= 15 else W3
        near_rocker[(x, yb - 2)] = top_c
        near_rocker[(x, yb - 1)] = side_c
    # Upward-curling crescent tips at back and front
    near_rocker[(2, 37)] = W5
    near_rocker[(21, 37)] = C5
    near_rocker[(22, 36)] = C5
    near_rocker[(22, 37)] = W4
    stamp_with_outline(img, near_rocker, W0)

    # Clean mortise joints where near legs meet near rocker & seat apron
    put_px(img, 4, 41, W5)
    put_px(img, 17, 41, W5)
    put_px(img, 5, 33, W5)
    put_px(img, 16, 33, W5)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_inkwave_rocker()
    validate_sprite(sprite, (32, 48))

    out_path = pathlib.Path(out_dir) / "fa-inkwave-rocker.png"
    sprite.save(str(out_path), format="PNG")


if __name__ == "__main__":
    main()