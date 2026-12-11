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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(c)[:3]
    for shades in PALETTE.values()
    for c in shades
}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def hline(draw, x1, x2, y, color):
    draw.rectangle([(x1, y), (x2, y)], fill=color)


def put_row(draw, y, x_start, colors):
    for i, col in enumerate(colors):
        if col is not None:
            draw.point((x_start + i, y), fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_red_cabbage():
    """fa-market-red-cabbage-halves (32x16):
    One whole round red cabbage head with crisp curled purple outer leaves
    and pale branching veins, sitting in a small woven straw tray; no cut faces.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow
    S0 = c("ink", 0)
    S1 = c("pavement", 0)

    # Woven straw tray ramp
    T0 = c("straw", 0)
    T1 = c("straw", 1)
    T2 = c("straw", 2)
    T3 = c("straw", 3)
    T4 = c("straw", 4)
    T5 = c("straw", 5)

    # Whole red cabbage head (cool violet-plum + purple-magenta + pale veins)
    C0 = c("ink", 0)
    C1 = c("rooftile", 0)
    C2 = c("pink", 0)
    C3 = c("rooftile", 1)
    C4 = c("concrete", 1)
    C5 = c("pink", 1)
    C6 = c("pink", 2)
    W1 = c("white", 1)
    W2 = c("white", 2)
    W3 = c("white", 3)
    V0 = c("cream", 5)

    # 1. Contact shadow beneath tray
    hline(draw, 7, 24, 15, S1)
    hline(draw, 9, 22, 15, S0)
    draw.point([(6, 14), (25, 14), (5, 13), (26, 13)], fill=S1)

    # 2. Small woven straw tray body & side handles
    draw.polygon(
        [(4, 9), (27, 9), (26, 12), (24, 14), (7, 14), (5, 12)],
        fill=T2,
    )
    draw.rectangle([(3, 7), (5, 9)], fill=T0)
    draw.rectangle([(26, 7), (28, 9)], fill=T0)

    # 3. Whole round red cabbage head & flared outer leaves
    # Left & right flared curled outer leaves
    draw.polygon([(5, 4), (8, 4), (8, 9), (6, 9), (4, 7), (4, 5)], fill=C5)
    draw.polygon([(23, 4), (25, 4), (27, 6), (27, 7), (25, 9), (23, 9)], fill=C3)
    # Central tight spherical cabbage head
    draw.polygon(
        [
            (12, 0), (19, 0), (21, 1), (22, 2), (23, 3),
            (23, 8), (22, 9), (9, 9), (8, 8), (8, 3), (9, 2), (10, 1),
        ],
        fill=C5,
    )

    # 4. Crisp row-by-row leaf overlaps, curled rims, pale branching veins & basketweave
    # y = 0..3: Upper crown dome with overlapping cupped leaves
    put_row(draw, 0, 12, [C2, C2, C2, C2, C1, C1, C1, C1])
    put_row(draw, 1, 10, [C2, C2, C6, W2, W2, C6, C5, C5, C3, C3, C1, C1])
    put_row(draw, 2, 9, [C2, C6, W1, W1, C6, C6, W3, C1, C5, C5, C4, C3, C3, C1])
    put_row(draw, 3, 8, [C2, C6, C6, W3, C6, W1, W2, C1, C5, W2, C5, W1, C5, C3, C3, C1])

    # y = 4..6: Flared outer leaves + central round leaves with pale branching veins
    put_row(
        draw, 4, 5,
        [C2, W3, W2, C1, C6, W2, C6, W3, C6, C5, W3, C0, C5, C4, W2, C5, C3, C2, C1, C1, W2],
    )
    put_row(
        draw, 5, 4,
        [C2, W2, C6, C5, C0, C5, C6, W1, V0, W2, C5, W2, C1, C4, W1, W3, C4, C3, C2, C0, C3, W1, C1],
    )
    put_row(
        draw, 6, 4,
        [C2, C6, W3, C3, C1, C5, W2, C5, V0, C5, C4, C5, W2, C0, C5, W2, W1, C3, C2, C0, C3, C5, W2, C1],
    )

    # y = 7..9: Tray handles/back rim framing the lower rounded cabbage & outer leaf curls
    put_row(
        draw, 7, 3,
        [T0, C2, W2, W3, C3, C1, C3, C5, W1, V0, W3, C4, C3, W1, C1, C4, W3, C3, C2, C2, C0, C2, W1, C3, C0, T0],
    )
    put_row(
        draw, 8, 3,
        [T0, T5, T1, C2, W2, C0, C2, C3, C5, V0, V0, C3, C2, C1, C3, W2, W1, C3, C2, C1, C0, C2, C3, C0, T3, T0],
    )
    put_row(
        draw, 9, 3,
        [T0, T4, T5, C2, W2, C1, C1, C2, W2, W3, V0, W2, C5, C3, C2, W1, C3, C2, C1, C1, T1, C1, C2, T4, T2, T0],
    )

    # y = 10: 3/4 front rim of straw tray with ruffled outer leaf tips resting over rim
    put_row(
        draw, 10, 4,
        [T0, T4, T0, C1, T5, T5, T4, C1, C5, W2, C3, C1, T4, T5, T4, T4, T3, T4, T3, T3, T2, T3, T2, T0],
    )

    # y = 11..14: Woven front wall of shallow straw tray (alternating plaited weave)
    put_row(
        draw, 11, 4,
        [T0, T3, T4, T2, T4, T5, T2, T3, T1, T1, T1, T3, T4, T2, T3, T4, T1, T3, T3, T1, T2, T2, T1, T0],
    )
    put_row(
        draw, 12, 5,
        [T0, T2, T4, T3, T1, T4, T4, T2, T3, T4, T1, T3, T3, T1, T3, T2, T1, T2, T2, T1, T1, T0],
    )
    put_row(
        draw, 13, 6,
        [T0, T2, T1, T3, T2, T1, T3, T2, T1, T2, T2, T1, T2, T1, T2, T1, T1, T2, T1, T0],
    )
    hline(draw, 7, 24, 14, T0)

    return img


def draw_felt_bonnet():
    """fa-market-felt-bonnet-stack (32x32):
    One plain blue felt bonnet seen from the side (in 3/4 top-down view) on a small
    wooden hat stand: rounded crown, wide stiff brim, and ribbon bow hanging down.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow
    S0 = c("ink", 0)
    S1 = c("pavement", 0)

    # Wooden hat stand ramp
    W0 = c("wood", 0)
    W1 = c("wood", 1)
    W2 = c("wood", 2)
    W3 = c("wood", 3)
    W4 = c("wood", 4)
    W5 = c("wood", 5)
    W6 = c("wood", 6)

    # Plain blue felt bonnet (outer blue felt + deep navy hollow interior)
    B0 = c("blue", 0)
    B1 = c("blue", 1)
    B2 = c("blue", 2)
    B3 = c("blue", 3)
    B4 = c("blue", 4)
    B5 = c("blue", 5)
    N0 = c("navy", 0)
    N1 = c("navy", 1)
    N2 = c("navy", 2)

    # Pale blue satin ribbon band, bow & hanging tails
    R0 = c("tile", 0)
    R1 = c("tile", 2)
    R2 = c("tile", 4)
    R3 = c("blue", 5)
    R4 = c("coolwhite", 4)
    R5 = c("coolwhite", 5)

    # 1. Soft opaque contact shadow under wooden stand base
    hline(draw, 7, 16, 30, S1)
    hline(draw, 9, 14, 30, S0)
    draw.point([(5, 29), (18, 29)], fill=S1)

    # 2. Small wooden hat stand: 3/4 oval base + turned vertical post
    # Oval base polygon (top plane y=26..27, front rim y=28, bottom outline y=29)
    draw.polygon(
        [(6, 26), (17, 26), (18, 27), (18, 28), (17, 29), (6, 29), (5, 28), (5, 27)],
        fill=W4,
    )
    put_row(draw, 25, 8, [W1, W1, W6, W5, W4, W2, W0, W0])
    put_row(draw, 26, 6, [W1, W6, W6, W5, W5, W4, W3, W2, W3, W4, W4, W0])
    put_row(draw, 27, 5, [W1, W6, W6, W5, W5, W5, W5, W4, W4, W4, W4, W3, W3, W0])
    put_row(draw, 28, 5, [W0, W4, W4, W4, W3, W3, W3, W2, W2, W2, W2, W1, W1, W0])
    hline(draw, 6, 17, 29, W0)

    # Turned vertical post (x=10..13, y=18..25) with turned ring at y=21
    draw.rectangle([(10, 18), (13, 25)], fill=W4)
    put_row(draw, 18, 10, [W0, W2, W1, W0])
    for y in (19, 20, 22, 23, 24):
        put_row(draw, y, 10, [W1, W5, W3, W0])
    put_row(draw, 20, 10, [W1, W6, W4, W0])
    put_row(draw, 21, 9, [W1, W6, W5, W4, W2, W0])

    # 3. Bonnet rounded crown (left, x=4..15, y=5..17)
    draw.polygon(
        [
            (8, 5), (13, 5), (15, 6), (15, 15), (14, 16), (12, 17),
            (8, 17), (6, 16), (5, 15), (5, 14), (4, 13), (4, 10),
            (5, 9), (5, 8), (6, 7), (7, 6),
        ],
        fill=B3,
    )

    # 4. Wide stiff flaring brim (right, x=16..28, y=2..17)
    draw.polygon(
        [
            (19, 2), (24, 2), (25, 3), (26, 4), (27, 5), (28, 6),
            (28, 12), (27, 13), (27, 14), (26, 15), (25, 16),
            (24, 17), (21, 17), (19, 16), (18, 15), (17, 14),
            (16, 12), (16, 4), (17, 3),
        ],
        fill=B3,
    )

    # Dark concave hollow interior inside front opening of stiff brim
    draw.polygon(
        [
            (24, 4), (25, 4), (26, 5), (27, 6), (27, 12), (26, 13),
            (26, 14), (25, 15), (24, 16), (22, 16), (23, 15),
            (23, 13), (24, 12), (24, 10), (25, 9), (25, 5),
        ],
        fill=N0,
    )

    # 5. Detailed 3/4 shading for crown, ribbon waist band, wide stiff brim & bow
    # y = 2..4: Upper arch of wide stiff brim rising above crown
    put_row(draw, 2, 19, [B1, B1, B1, B1, B0, B0])
    put_row(draw, 3, 17, [B1, B1, B4, B5, B5, B4, B5, B1, B0])
    put_row(draw, 4, 16, [B1, B4, B4, B5, B5, B4, B4, B5, N0, N1, B0])

    # y = 5..9: Top plane of rounded crown + 3/4 ribbon band + top arch of stiff brim
    put_row(draw, 5, 8, [B1, B1, B1, B1, B1, B1, B1, B1, B4, B4, B4, B5, B4, B4, B4, B4, B5, N0, N1, B0])
    put_row(draw, 6, 7, [B1, B4, B4, B4, B4, B4, B3, R4, R5, B2, B4, B4, B4, B4, B4, B4, B4, B5, N0, N1, N2, B0])
    put_row(draw, 7, 6, [B1, B4, B5, B5, B5, B4, B4, B3, B1, R5, R4, B2, B4, B4, B4, B4, B3, B4, B5, N0, N1, N2, B0])
    put_row(draw, 8, 5, [B1, B4, B5, B5, B4, B4, B4, B3, B3, B2, R5, R4, B2, B3, B4, B4, B3, B3, B4, B5, N0, N1, N2, B0])
    put_row(draw, 9, 5, [B1, B4, B4, B4, B4, B3, B3, B3, B3, B2, B1, R4, R3, B2, B3, B3, B3, B3, B4, B4, N0, N1, N2, B0])

    # y = 10..13: Side volume of rounded crown + ribbon band + stiff brim cheek & hollow mouth
    put_row(draw, 10, 4, [B1, B3, B4, B4, B3, B3, B3, B3, B3, B2, B2, B1, R4, R3, B2, B3, B3, B3, B3, B4, N0, N0, N1, N2, B0])
    put_row(draw, 11, 4, [B0, B3, B3, B3, B3, B3, B3, B3, B2, B2, B2, B1, R4, R3, B2, B3, B3, B3, B3, B4, N0, N0, N1, N2, B0])
    put_row(draw, 12, 4, [B0, B2, B3, B3, B3, B3, B2, B2, B2, B2, B1, B1, R3, R2, B1, B2, B3, B3, B2, B4, N0, N0, N1, B1, B0])
    put_row(draw, 13, 4, [B0, B2, B2, B2, B2, B2, B2, B2, B2, B1, B1, B1, R3, R2, B1, B2, B2, B3, B4, N0, N0, N1, B1, B0])

    # y = 14..17: Lower crown + tied ribbon bow (two folded loops & knot) + lower brim opening
    put_row(draw, 14, 5, [B0, B2, B2, B2, B2, B1, B1, R0, R4, R5, R3, R1, R1, R3, R4, R2, B1, B3, N0, N0, N1, B1, B0])
    put_row(draw, 15, 5, [B0, B1, B1, B1, B1, B1, B1, R0, R5, R1, R4, R5, R4, R4, R1, R3, R0, B3, N0, N1, B1, B0])
    put_row(draw, 16, 6, [B0, B1, B1, B1, B1, B1, R0, R4, R3, R2, R3, R2, R2, R3, R2, B3, N0, N1, B1, B0])
    put_row(draw, 17, 8, [B0, B0, B0, B0, B0, R0, R0, R0, R4, R3, R2, R0, R0, B0, B0, B0, B0])

    # 6. Two hanging ribbon tails trailing down beside the wooden hat stand (y = 18..25)
    # Tail 1 (left/front tail, x=15..18, y=18..25) & Tail 2 (right flaring tail, x=19..23, y=18..24)
    put_row(draw, 18, 15, [R0, R5, R4, R0, R4, R2, R0])
    put_row(draw, 19, 15, [R0, R4, R3, R0, R4, R2, R0])
    put_row(draw, 20, 15, [R0, R4, R3, R0, R0, R4, R2, R0])
    put_row(draw, 21, 15, [R0, R4, R3, R0, None, R0, R4, R2, R0])
    put_row(draw, 22, 15, [R0, R4, R2, R0, None, R0, R3, R2, R0])
    put_row(draw, 23, 15, [R0, R3, R2, R0, None, R0, R3, R0])
    put_row(draw, 24, 15, [R0, R3, R0, None, None, None, R0, R0])
    put_row(draw, 25, 15, [R0, R0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-red-cabbage-halves", (32, 16), draw_red_cabbage()),
        ("fa-market-felt-bonnet-stack", (32, 32), draw_felt_bonnet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()