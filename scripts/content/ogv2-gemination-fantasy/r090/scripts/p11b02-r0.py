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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_row(px, ox, y, start_dx, colors):
    for i, col in enumerate(colors):
        if col is not None:
            px[ox + start_dx + i, y] = col


def hfill(px, y, x1, x2, col):
    for x in range(x1, x2 + 1):
        px[x, y] = col


def draw_single_clog(px, ox, oy):
    # 5 shades per material ramp, outlined in darkest shade [0] of each material
    R0 = PAL["red"][0]
    R1 = PAL["red"][2]
    R2 = PAL["red"][3]
    R3 = PAL["red"][4]
    R4 = PAL["red"][5]

    G0 = PAL["yellow"][0]
    G1 = PAL["yellow"][2]
    G2 = PAL["yellow"][3]
    G3 = PAL["yellow"][4]
    G4 = PAL["yellow"][5]

    W0 = PAL["wood"][0]
    W1 = PAL["wood"][2]
    W2 = PAL["wood"][3]
    W3 = PAL["wood"][5]
    W4 = PAL["wood"][6]

    S0 = PAL["asphalt"][0]
    S1 = PAL["asphalt"][1]
    S2 = PAL["asphalt"][2]

    # Soft opaque contact shadow directly under the tall wooden stilt peg
    put_row(px, ox, oy + 16, 5, [S2, S1, S1, S1, S1, S1, S1, S2])
    put_row(px, ox, oy + 17, 4, [S2, S1, S0, S0, S0, S0, S0, S0, S1, S2])
    put_row(px, ox, oy + 18, 5, [S2, S1, S1, S0, S0, S0, S0, S1, S2])

    # Single tall wooden stilt peg / tooth (dx=6..11, dy=9..17) in 3/4 view
    put_row(px, ox, oy + 9, 6, [W0, W1, W1, W1, W1, W0])
    put_row(px, ox, oy + 10, 6, [W0, W4, W3, W3, W1, W0])
    put_row(px, ox, oy + 11, 6, [W0, W4, W3, W2, W1, W0])
    put_row(px, ox, oy + 12, 6, [W0, W4, W2, W3, W1, W0])
    put_row(px, ox, oy + 13, 6, [W0, W4, W3, W3, W2, W0])
    put_row(px, ox, oy + 14, 6, [W0, W4, W3, W2, W1, W0])
    put_row(px, ox, oy + 15, 6, [W0, W3, W2, W3, W1, W0])
    put_row(px, ox, oy + 16, 6, [W0, W3, W3, W2, W1, W0])
    put_row(px, ox, oy + 17, 6, [W0, W0, W0, W0, W0, W0])

    # Clog upper body + thick sculpted sole seen from 3/4 side-top (dx=0..18, dy=0..8)
    # Upturned gold-trimmed toe on left, raised gold strap across arch, broad red lacquer 3/4 top deck
    put_row(px, ox, oy + 0, 7, [G0, G0, G0])
    put_row(px, ox, oy + 1, 1, [G0, G0, G0, R0, R0, R0, G0, G4, G3, G0, R0, R0, R0, R0, R0, R0])
    put_row(px, ox, oy + 2, 0, [G0, G4, G3, G2, R4, R4, R3, G3, G4, G3, G2, R1, R3, R4, R3, R3, R2, R0])
    put_row(px, ox, oy + 3, 0, [G0, G4, G3, G1, R4, R3, R3, G2, G4, G3, G1, R1, R3, R3, R3, R2, R2, R2, R0])
    put_row(px, ox, oy + 4, 0, [G0, G3, G4, G2, R3, R3, R2, R2, G3, G4, G2, R2, R3, R3, R2, R2, R2, R1, R0])
    put_row(px, ox, oy + 5, 0, [G0, G2, G3, G1, R3, R2, R2, R2, G2, G3, G1, R2, R2, R2, R2, R2, R1, R1, R0])
    put_row(px, ox, oy + 6, 1, [G0, G1, R2, R2, R2, R1, R1, G1, G4, G1, R1, R2, R2, R1, R1, R1, R1, R0])
    put_row(px, ox, oy + 7, 2, [G0, R2, R1, R1, R1, R1, G0, G0, G0, R1, R1, R1, R1, R1, R1, R0])
    put_row(px, ox, oy + 8, 3, [R0, R0, R0, R0, R0, R0, R0, R0, R0, R0, R0, R0, R0, R0])


def make_seven_league_clogs():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    # Far clog (right foot) and near clog (left foot) staggered side-by-side in 3/4 view
    draw_single_clog(px, 1, 2)
    draw_single_clog(px, 12, 11)
    return img


def make_wishing_coin_purse_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Plum upholstery (5 shades), Brass frame/kiss-clasp (5 shades), Contact shadow (3 shades)
    P0 = PAL["pink"][0]
    P1 = PAL["pink"][1]
    P2 = PAL["pink"][2]
    P3 = PAL["pink"][3]
    P4 = PAL["pink"][4]

    G0 = PAL["yellow"][0]
    G1 = PAL["yellow"][2]
    G2 = PAL["yellow"][3]
    G3 = PAL["yellow"][4]
    G4 = PAL["yellow"][5]

    S0 = PAL["asphalt"][0]
    S1 = PAL["asphalt"][1]
    S2 = PAL["asphalt"][2]

    # 1. Soft opaque contact shadow under the round armchair pouch base
    hfill(px, 27, 7, 25, S2)
    hfill(px, 27, 9, 23, S1)
    hfill(px, 28, 5, 27, S2)
    hfill(px, 28, 7, 25, S1)
    hfill(px, 28, 10, 23, S0)
    hfill(px, 29, 6, 26, S2)
    hfill(px, 29, 8, 24, S1)
    hfill(px, 29, 11, 22, S0)
    hfill(px, 30, 9, 24, S2)
    hfill(px, 30, 12, 21, S1)

    # 2. Arched brass coin-purse frame around the backrest (y=5..13) + side hinge caps
    hfill(px, 5, 10, 21, G0)
    put_row(px, 0, 6, 8, [G0, G0, G4, G4, G3, G3, G3, G3, G2, G2, G2, G2, G1, G1, G0, G0])
    put_row(px, 0, 7, 6, [G0, G0, G4, G3, G2] + [G0] * 10 + [G2, G2, G1, G0, G0])
    put_row(px, 0, 8, 5, [G0, G4, G3, G0, G0, G0] + [None] * 10 + [G0, G0, G0, G2, G1, G0])
    put_row(px, 0, 9, 5, [G0, G4, G2, G0] + [None] * 14 + [G0, G2, G1, G0])
    put_row(px, 0, 10, 4, [G0, G3, G2, G0] + [None] * 16 + [G0, G2, G1, G0])
    put_row(px, 0, 11, 4, [G0, G3, G2, G0] + [None] * 16 + [G0, G2, G1, G0])
    put_row(px, 0, 12, 3, [G0, G4, G3, G0] + [None] * 18 + [G0, G2, G1, G0])
    put_row(px, 0, 13, 3, [G0, G3, G1, G0] + [None] * 18 + [G0, G1, G1, G0])

    # Brass kiss clasp (two touching round ball clasps on crossed necks at top center apex)
    put_row(px, 0, 1, 13, [G0, G0, None, None, G0, G0])
    put_row(px, 0, 2, 12, [G0, G4, G3, G0, G0, G4, G2, G0])
    put_row(px, 0, 3, 12, [G0, G3, G2, G1, G1, G2, G1, G0])
    put_row(px, 0, 4, 13, [G0, G2, G3, G2, G1, G0])
    put_row(px, 0, 5, 13, [G0, G3, G4, G3, G2, G0])

    # 3. Plush padded plum backrest inside the arched brass frame (smooth dome, no marks)
    backrest_spans = {8: (11, 20), 9: (9, 22), 10: (8, 23), 11: (8, 23), 12: (7, 24), 13: (7, 24)}
    for y, (x1, x2) in backrest_spans.items():
        for x in range(x1, x2 + 1):
            if y == 13:
                col = P1
            elif (y == 9 and 10 <= x <= 12) or (y == 10 and 9 <= x <= 11):
                col = P4
            elif x <= 15 and y <= 11:
                col = P3
            elif x <= 13 and y == 12:
                col = P3
            elif x >= 21:
                col = P1
            else:
                col = P2
            px[x, y] = col

    # 4. Smooth plump rounded plum coin-purse front & base (no dots, seams, or marks on front)
    body_rows = [
        (21, 2, 29, 1, 1),
        (22, 2, 29, 1, 1),
        (23, 3, 28, 1, 1),
        (24, 3, 28, 1, 1),
        (25, 4, 27, 1, 1),
        (26, 5, 26, 2, 2),
        (27, 7, 24, 3, 3),
    ]
    for y, x1, x2, l_out, r_out in body_rows:
        for x in range(x1, x2 + 1):
            if x < x1 + l_out or x > x2 - r_out:
                px[x, y] = P0
            elif y == 27:
                px[x, y] = P1
            elif y == 26:
                px[x, y] = P2 if x <= 16 else P1
            elif y == 25:
                if x <= 8:
                    px[x, y] = P3
                elif x <= 18:
                    px[x, y] = P2
                else:
                    px[x, y] = P1
            else:
                if 4 <= x <= 9 and 22 <= y <= 24:
                    px[x, y] = P3
                elif x <= 20:
                    px[x, y] = P2
                else:
                    px[x, y] = P1
    hfill(px, 28, 10, 21, P0)

    # 5. Plain diamond-quilted horizontal seat cushion (3/4 top plane, x=8..23, y=13..21)
    hfill(px, 13, 8, 23, P1)
    for y in range(14, 20):
        px[8, y] = P1
        px[23, y] = P1
        for x in range(9, 23):
            u = (x + y - 1) % 4
            v = (x - y - 1) % 4
            if u == 0 or v == 0:
                px[x, y] = P2 if (y == 14 and x <= 12) else P1
            elif (u == 1 and v == 3) or (u == 1 and v == 1):
                px[x, y] = P4 if x <= 16 else P3
            elif u == 2 and v == 2:
                px[x, y] = P3 if x <= 20 else P2
            else:
                px[x, y] = P3 if x <= 12 else P2
    for x in range(9, 23):
        px[x, 20] = P3 if x <= 16 else P2
        px[x, 21] = P1

    # 6. Plump rolled plum armrests framing left and right sides of the seat (y=14..22)
    put_row(px, 0, 14, 3, [P0, P3, P4, P3, P2, P1])
    for y in range(15, 20):
        put_row(px, 0, y, 2, [P0, P3, P4, P4, P3, P2, P1])
    put_row(px, 0, 20, 2, [P0, P3, P3, P3, P2, P2, P1])
    put_row(px, 0, 21, 2, [P0, P2, P3, P2, P2, P1, P1])
    put_row(px, 0, 22, 2, [P0, P2, P1, P1, P1, P1])

    put_row(px, 0, 14, 23, [P1, P2, P3, P3, P2, P0])
    for y in range(15, 20):
        put_row(px, 0, y, 23, [P1, P3, P3, P2, P2, P1, P0])
    put_row(px, 0, 20, 23, [P1, P2, P3, P2, P2, P1, P0])
    put_row(px, 0, 21, 23, [P1, P2, P2, P2, P1, P1, P0])
    put_row(px, 0, 22, 24, [P1, P1, P1, P1, P1, P0])

    return img


def validate_sprite(name, img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-seven-league-clogs": make_seven_league_clogs(),
        "fa-wishing-coin-purse-seat": make_wishing_coin_purse_seat(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()