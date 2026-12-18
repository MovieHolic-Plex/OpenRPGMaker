import os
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        img.putpixel((x, y), color)


def set_px(img, x, y, color):
    img.putpixel((x, y), color)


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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_helmet_drip_catcher():
    """32x16 upside-down round iron helmet resting like a bowl, holding blue water with a falling drop."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = PAL["steel"]
    bl = PAL["blue"]
    cw = PAL["coolwhite"]
    sn = PAL["stone"]
    asph = PAL["asphalt"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # Ground contact shadow (y=14..15)
    hspan(img, 15, 6, 8, pav[0])
    hspan(img, 15, 9, 11, asph[0])
    hspan(img, 15, 12, 19, ink[0])
    hspan(img, 15, 20, 22, asph[0])
    hspan(img, 15, 23, 25, pav[0])
    hspan(img, 14, 9, 10, asph[0])
    set_px(img, 21, 14, asph[0])

    # Small low chock stones tucked underneath the curved bowl base so it sits stable
    # Left pebble (x=4..9, y=12..14)
    set_px(img, 5, 12, sn[0])
    hspan(img, 12, 6, 7, sn[4])
    set_px(img, 4, 13, sn[0])
    set_px(img, 5, 13, sn[4])
    set_px(img, 6, 13, sn[3])
    hspan(img, 13, 7, 8, sn[2])
    set_px(img, 9, 13, sn[1])
    hspan(img, 14, 4, 8, sn[0])

    # Right pebble (x=22..26, y=12..14)
    hspan(img, 12, 24, 25, sn[3])
    set_px(img, 26, 12, sn[0])
    set_px(img, 22, 13, sn[1])
    hspan(img, 13, 23, 24, sn[2])
    set_px(img, 25, 13, sn[1])
    set_px(img, 26, 13, sn[0])
    hspan(img, 14, 22, 26, sn[0])

    # Falling water drop from above (y=0..2, x=15..16), with y=3 transparent air gap
    set_px(img, 15, 0, bl[2])
    set_px(img, 15, 1, cw[5])
    set_px(img, 16, 1, bl[4])
    set_px(img, 15, 2, bl[3])
    set_px(img, 16, 2, bl[1])

    # Top plane of overturned round iron helmet: rolled steel rim + interior water pool (y=4..9)
    # y=4: back outer rim edge
    hspan(img, 4, 9, 10, st[0])
    hspan(img, 4, 11, 15, st[4])
    hspan(img, 4, 16, 19, st[3])
    hspan(img, 4, 20, 21, st[2])
    set_px(img, 22, 4, st[0])

    # y=5: rolled back rim + inner concave helmet wall + back edge of water
    set_px(img, 6, 5, st[0])
    set_px(img, 7, 5, st[5])
    set_px(img, 8, 5, st[6])
    set_px(img, 9, 5, st[4])
    hspan(img, 5, 10, 12, st[1])
    hspan(img, 5, 13, 15, bl[1])
    hspan(img, 5, 16, 18, bl[2])
    hspan(img, 5, 19, 21, st[2])
    set_px(img, 22, 5, st[4])
    set_px(img, 23, 5, st[3])
    set_px(img, 24, 5, st[2])
    set_px(img, 25, 5, st[0])

    # y=6: wide rolled rim + blue water + upper arc of ripple
    set_px(img, 4, 6, st[0])
    set_px(img, 5, 6, st[6])
    set_px(img, 6, 6, st[5])
    set_px(img, 7, 6, st[3])
    set_px(img, 8, 6, st[1])
    hspan(img, 6, 9, 10, bl[2])
    hspan(img, 6, 11, 13, bl[3])
    hspan(img, 6, 14, 17, bl[5])
    hspan(img, 6, 18, 21, bl[4])
    set_px(img, 22, 6, bl[3])
    set_px(img, 23, 6, st[3])
    set_px(img, 24, 6, st[4])
    set_px(img, 25, 6, st[3])
    set_px(img, 26, 6, st[2])
    set_px(img, 27, 6, st[0])

    # y=7: widest rim + water surface + splash glint & ripple ring
    set_px(img, 4, 7, st[0])
    set_px(img, 5, 7, st[6])
    set_px(img, 6, 7, st[5])
    set_px(img, 7, 7, st[1])
    hspan(img, 7, 8, 9, bl[2])
    hspan(img, 7, 10, 12, bl[4])
    set_px(img, 13, 7, bl[5])
    set_px(img, 14, 7, bl[3])
    set_px(img, 15, 7, cw[5])
    set_px(img, 16, 7, bl[5])
    set_px(img, 17, 7, bl[3])
    set_px(img, 18, 7, bl[5])
    hspan(img, 7, 19, 22, bl[4])
    set_px(img, 23, 7, bl[3])
    set_px(img, 24, 7, st[3])
    set_px(img, 25, 7, st[4])
    set_px(img, 26, 7, st[2])
    set_px(img, 27, 7, st[0])

    # y=8: front-side rim + lower arc of ripple
    set_px(img, 5, 8, st[0])
    set_px(img, 6, 8, st[5])
    set_px(img, 7, 8, st[6])
    set_px(img, 8, 8, st[4])
    hspan(img, 8, 9, 10, bl[3])
    hspan(img, 8, 11, 13, bl[4])
    hspan(img, 8, 14, 17, bl[5])
    hspan(img, 8, 18, 20, bl[4])
    hspan(img, 8, 21, 22, bl[3])
    set_px(img, 23, 8, st[4])
    set_px(img, 24, 8, st[3])
    set_px(img, 25, 8, st[2])
    set_px(img, 26, 8, st[0])

    # y=9: front rolled steel lip crossing across the bowl opening
    set_px(img, 6, 9, st[0])
    set_px(img, 7, 9, st[4])
    set_px(img, 8, 9, st[5])
    hspan(img, 9, 9, 15, st[6])
    hspan(img, 9, 16, 19, st[5])
    hspan(img, 9, 20, 22, st[4])
    set_px(img, 23, 9, st[3])
    set_px(img, 24, 9, st[2])
    set_px(img, 25, 9, st[0])

    # Front face of rounded iron helmet dome (y=10..14)
    # y=10: dark undercut beneath rolled lip + metallic rivets + central spangenhelm seam
    set_px(img, 6, 10, st[0])
    set_px(img, 7, 10, st[3])
    set_px(img, 8, 10, st[2])
    set_px(img, 9, 10, st[5])
    hspan(img, 10, 10, 11, st[2])
    set_px(img, 12, 10, st[5])
    hspan(img, 10, 13, 14, st[2])
    set_px(img, 15, 10, st[4])
    set_px(img, 16, 10, st[1])
    hspan(img, 10, 17, 18, st[1])
    set_px(img, 19, 10, st[4])
    hspan(img, 10, 20, 21, st[1])
    set_px(img, 22, 10, st[3])
    hspan(img, 10, 23, 24, st[1])
    set_px(img, 25, 10, st[0])

    # y=11: upper curved iron dome belly (lit top-left, shaded right)
    set_px(img, 7, 11, st[0])
    set_px(img, 8, 11, st[4])
    hspan(img, 11, 9, 11, st[5])
    hspan(img, 11, 12, 14, st[4])
    set_px(img, 15, 11, st[4])
    set_px(img, 16, 11, st[2])
    hspan(img, 11, 17, 19, st[3])
    hspan(img, 11, 20, 22, st[2])
    set_px(img, 23, 11, st[1])
    set_px(img, 24, 11, st[0])

    # y=12: mid curved iron dome belly
    set_px(img, 8, 12, st[0])
    set_px(img, 9, 12, st[3])
    hspan(img, 12, 10, 12, st[5])
    hspan(img, 12, 13, 14, st[4])
    set_px(img, 15, 12, st[3])
    set_px(img, 16, 12, st[1])
    hspan(img, 12, 17, 19, st[2])
    hspan(img, 12, 20, 22, st[1])
    set_px(img, 23, 12, st[0])

    # y=13: lower iron dome curve
    set_px(img, 10, 13, st[0])
    hspan(img, 13, 11, 13, st[3])
    hspan(img, 13, 14, 15, st[2])
    hspan(img, 13, 16, 20, st[1])
    set_px(img, 21, 13, st[0])

    # y=14: bottom iron crown outline
    hspan(img, 14, 11, 20, st[0])

    return img


def draw_glowworm_log():
    """32x16 mossy fallen hollow log with many tiny scattered yellow-green glowing specks."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cd = PAL["cedar"]
    ms = PAL["moss"]
    fl = PAL["foliage"]
    lw = PAL["lawn"]
    yl = PAL["yellow"]
    sl = PAL["soil"]
    ink = PAL["ink"]

    # Ground contact shadow underneath the fallen trunk (y=14..15)
    hspan(img, 14, 3, 28, dw[0])
    hspan(img, 15, 6, 15, ink[0])
    hspan(img, 15, 16, 20, sl[0])
    hspan(img, 15, 21, 27, ink[0])

    # Base cylindrical log body (x=1..30, y=3..13) with organic broken left end and branch stub
    # y=3: upper bark outline
    hspan(img, 3, 4, 27, wd[0])
    # Small weathered knot/branch stub at x=13..14, y=2..3
    hspan(img, 2, 13, 14, wd[0])
    set_px(img, 13, 3, cd[4])
    set_px(img, 14, 3, wd[3])

    # y=4: top lit plane of bark
    set_px(img, 3, 4, wd[0])
    hspan(img, 4, 4, 12, wd[5])
    set_px(img, 13, 4, wd[4])
    set_px(img, 14, 4, wd[2])
    hspan(img, 4, 15, 23, wd[5])

    # y=5: top-to-mid lit bark ridges
    set_px(img, 2, 5, wd[0])
    hspan(img, 5, 3, 11, wd[4])
    hspan(img, 5, 12, 14, wd[5])
    set_px(img, 15, 5, wd[3])
    hspan(img, 5, 16, 23, wd[4])

    # y=6: upper bark ridges + broken left splinter
    set_px(img, 1, 6, wd[0])
    set_px(img, 2, 6, wd[4])
    hspan(img, 6, 3, 8, wd[4])
    hspan(img, 6, 9, 11, wd[3])
    hspan(img, 6, 12, 13, wd[4])
    hspan(img, 6, 14, 15, wd[1])
    hspan(img, 6, 16, 22, wd[4])
    set_px(img, 23, 6, wd[3])

    # y=7: upper-front transition with longitudinal bark furrows
    set_px(img, 1, 7, wd[0])
    set_px(img, 2, 7, wd[4])
    hspan(img, 7, 3, 6, wd[3])
    hspan(img, 7, 7, 9, wd[1])
    hspan(img, 7, 10, 14, wd[3])
    hspan(img, 7, 15, 17, wd[2])
    hspan(img, 7, 18, 21, wd[3])
    hspan(img, 7, 22, 23, wd[2])

    # y=8: mid-front bark face with dark crevices
    set_px(img, 1, 8, wd[0])
    set_px(img, 2, 8, wd[2])
    hspan(img, 8, 3, 4, wd[1])
    hspan(img, 8, 5, 9, wd[3])
    hspan(img, 8, 10, 12, wd[1])
    hspan(img, 8, 13, 17, wd[3])
    hspan(img, 8, 18, 20, wd[1])
    hspan(img, 8, 21, 23, wd[2])

    # y=9: mid-front bark ridges
    set_px(img, 2, 9, wd[0])
    hspan(img, 9, 3, 6, wd[2])
    hspan(img, 9, 7, 10, wd[3])
    hspan(img, 9, 11, 14, wd[2])
    hspan(img, 9, 15, 17, wd[1])
    hspan(img, 9, 18, 22, wd[2])
    set_px(img, 23, 9, wd[1])

    # y=10: lower-front shaded bark with deep furrows
    set_px(img, 2, 10, wd[0])
    hspan(img, 10, 3, 7, wd[2])
    hspan(img, 10, 8, 10, wd[1])
    hspan(img, 10, 11, 15, wd[2])
    hspan(img, 10, 16, 19, wd[1])
    hspan(img, 10, 20, 22, wd[1])
    set_px(img, 23, 10, wd[2])

    # y=11: lower curved belly + left root flare
    set_px(img, 1, 11, wd[0])
    set_px(img, 2, 11, wd[3])
    set_px(img, 3, 11, wd[2])
    hspan(img, 11, 4, 6, wd[1])
    hspan(img, 11, 7, 11, wd[2])
    hspan(img, 11, 12, 14, wd[1])
    hspan(img, 11, 15, 19, wd[2])
    hspan(img, 11, 20, 23, wd[1])

    # y=12: deep bottom-shaded bark
    set_px(img, 1, 12, wd[0])
    hspan(img, 12, 2, 10, wd[1])
    hspan(img, 12, 11, 16, dw[1])
    hspan(img, 12, 17, 19, wd[1])
    hspan(img, 12, 20, 23, dw[1])

    # y=13: organic bottom bark outline (slight dip at x=10..15)
    hspan(img, 13, 2, 9, wd[0])
    hspan(img, 13, 10, 15, wd[1])
    hspan(img, 14, 10, 15, wd[0])
    hspan(img, 13, 16, 23, wd[0])

    # Lush moss cushions draped across the top plane (moss ramp, 6 shades)
    # Moss Patch A (left-top cushion, x=4..11, y=2..7)
    hspan(img, 2, 6, 9, ms[0])
    hspan(img, 3, 4, 5, ms[0])
    hspan(img, 3, 6, 8, ms[5])
    set_px(img, 9, 3, ms[4])
    hspan(img, 3, 10, 11, ms[0])

    set_px(img, 4, 4, ms[4])
    hspan(img, 4, 5, 7, ms[5])
    hspan(img, 4, 8, 10, ms[4])
    set_px(img, 11, 4, ms[2])

    set_px(img, 4, 5, ms[3])
    hspan(img, 5, 5, 8, ms[4])
    hspan(img, 5, 9, 10, ms[3])
    set_px(img, 11, 5, ms[1])

    hspan(img, 6, 5, 7, ms[3])
    hspan(img, 6, 8, 10, ms[2])
    hspan(img, 7, 5, 6, ms[1])

    # Moss Patch B (mid-right cushion, x=16..22, y=3..6)
    hspan(img, 3, 16, 21, ms[0])
    set_px(img, 16, 4, ms[4])
    hspan(img, 4, 17, 19, ms[5])
    hspan(img, 4, 20, 21, ms[4])
    set_px(img, 22, 4, ms[0])

    set_px(img, 16, 5, ms[2])
    hspan(img, 5, 17, 19, ms[3])
    hspan(img, 5, 20, 21, ms[2])
    set_px(img, 22, 5, ms[1])

    hspan(img, 6, 18, 20, ms[1])

    # Small damp moss tuft near lower-left base (x=7..9, y=12..13)
    set_px(img, 7, 12, ms[3])
    set_px(img, 8, 12, ms[2])
    set_px(img, 9, 12, ms[1])
    hspan(img, 13, 7, 8, ms[0])

    # Right Hollow End (3/4 cross-section oval, x=24..30, y=3..13)
    # y=3: top bark cap
    hspan(img, 3, 24, 27, wd[0])
    # y=4: upper sapwood ring
    set_px(img, 24, 4, wd[1])
    hspan(img, 4, 25, 27, cd[5])
    set_px(img, 28, 4, cd[3])
    set_px(img, 29, 4, wd[0])
    # y=5: top of dark interior cavity
    set_px(img, 24, 5, cd[5])
    set_px(img, 25, 5, cd[4])
    hspan(img, 5, 26, 27, dw[0])
    set_px(img, 28, 5, cd[3])
    set_px(img, 29, 5, wd[0])
    # y=6: widening dark hollow + splintered right edge
    set_px(img, 24, 6, cd[5])
    hspan(img, 6, 25, 27, dw[0])
    set_px(img, 28, 6, dw[1])
    set_px(img, 29, 6, cd[3])
    set_px(img, 30, 6, wd[0])
    # y=7: deep hollow interior
    set_px(img, 24, 7, cd[4])
    hspan(img, 7, 25, 27, dw[0])
    set_px(img, 28, 7, dw[1])
    set_px(img, 29, 7, cd[2])
    set_px(img, 30, 7, wd[0])
    # y=8: mid hollow cavity
    set_px(img, 24, 8, cd[4])
    set_px(img, 25, 8, dw[0])
    set_px(img, 26, 8, dw[1])
    set_px(img, 27, 8, dw[1])
    set_px(img, 28, 8, dw[2])
    set_px(img, 29, 8, cd[2])
    set_px(img, 30, 8, wd[0])
    # y=9: jagged broken notch on right edge of hollow
    set_px(img, 24, 9, cd[3])
    hspan(img, 9, 25, 26, dw[1])
    hspan(img, 9, 27, 28, dw[2])
    set_px(img, 29, 9, wd[0])
    # y=10: lower hollow floor + lower splinter point
    set_px(img, 24, 10, cd[3])
    hspan(img, 10, 25, 26, dw[1])
    hspan(img, 10, 27, 28, dw[2])
    set_px(img, 29, 10, cd[2])
    set_px(img, 30, 10, wd[0])
    # y=11: lower hollow curve
    set_px(img, 24, 11, cd[2])
    set_px(img, 25, 11, cd[3])
    hspan(img, 11, 26, 27, dw[1])
    set_px(img, 28, 11, cd[2])
    set_px(img, 29, 11, wd[0])
    # y=12: lower sapwood rim
    set_px(img, 24, 12, wd[1])
    hspan(img, 12, 25, 27, cd[2])
    set_px(img, 28, 12, wd[1])
    set_px(img, 29, 12, wd[0])
    # y=13: bottom bark outline of hollow end
    hspan(img, 13, 24, 28, wd[0])

    # Many tiny (1x1 px), irregular scattered yellow-green glowworm specks along bark & inside hollow
    specks = [
        (3, 8, yl[4]),
        (5, 11, fl[6]),
        (8, 7, yl[5]),
        (9, 10, lw[5]),
        (11, 8, fl[6]),
        (13, 11, yl[5]),
        (14, 6, fl[6]),
        (16, 9, yl[4]),
        (18, 12, lw[5]),
        (19, 8, yl[5]),
        (21, 10, fl[6]),
        (23, 7, yl[4]),
        (26, 8, fl[6]),
        (27, 10, lw[5]),
    ]
    for sx, sy, col in specks:
        set_px(img, sx, sy, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-helmet-drip-catcher": ((32, 16), draw_helmet_drip_catcher()),
        "fa-glowworm-log": ((32, 16), draw_glowworm_log()),
    }

    for sprite_id, (expected_size, img) in sprites.items():
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()