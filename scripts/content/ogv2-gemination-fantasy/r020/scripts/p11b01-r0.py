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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(draw, x0, y0, x1, y1, col):
    draw.rectangle((x0, y0, x1, y1), fill=col)


def draw_pellet_roller():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    w = PAL["wood"]
    c = PAL["cedar"]
    fw = PAL["floorwood"]
    br = PAL["yellow"]
    st = PAL["steel"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["asphalt"][0]

    # Contact shadows under wooden press feet and projecting pill tray
    rect(d, 2, 21, 5, 21, sh_dark)
    px(img, 1, 21, sh_soft)
    rect(d, 19, 21, 23, 21, sh_dark)
    px(img, 24, 21, sh_soft)
    hline(img, 4, 20, 30, sh_dark)
    px(img, 3, 30, sh_soft)
    px(img, 21, 30, sh_soft)
    px(img, 22, 29, sh_soft)

    # Low rear wooden tie-beam behind the twin rollers
    hline(img, 5, 19, 4, w[0])
    hline(img, 5, 13, 5, c[4])
    hline(img, 14, 19, 5, c[3])

    # Left upright wooden side cheek (3/4 top plane + front pillar + foot)
    hline(img, 3, 4, 4, w[0])
    vline(img, 2, 5, 18, w[0])
    vline(img, 1, 18, 20, w[0])
    hline(img, 1, 5, 20, w[0])
    vline(img, 5, 5, 18, w[1])
    # Left cheek top plane (y=5..11)
    hline(img, 3, 4, 5, c[6])
    rect(d, 3, 6, 3, 10, c[5])
    rect(d, 4, 6, 4, 10, c[4])
    px(img, 3, 11, c[6])
    px(img, 4, 11, c[5])
    # Left cheek front face & bench foot (y=12..19)
    rect(d, 3, 12, 3, 15, c[4])
    rect(d, 4, 12, 4, 15, c[3])
    rect(d, 3, 16, 3, 19, c[3])
    rect(d, 4, 16, 4, 19, c[2])
    px(img, 2, 18, c[4])
    px(img, 2, 19, c[3])
    px(img, 3, 17, w[3])

    # Right upright wooden side cheek (shaded right side)
    hline(img, 20, 21, 4, w[0])
    vline(img, 22, 5, 18, w[0])
    vline(img, 23, 18, 20, w[0])
    hline(img, 19, 23, 20, w[0])
    vline(img, 19, 5, 18, w[0])
    # Right cheek top plane (y=5..11)
    px(img, 20, 5, c[4])
    px(img, 21, 5, c[3])
    rect(d, 20, 6, 20, 10, c[3])
    rect(d, 21, 6, 21, 10, c[2])
    px(img, 20, 11, c[4])
    px(img, 21, 11, c[3])
    # Right cheek front face & bench foot (y=12..19)
    rect(d, 20, 12, 20, 15, c[3])
    rect(d, 21, 12, 21, 15, c[2])
    rect(d, 20, 16, 20, 19, c[2])
    rect(d, 21, 16, 21, 19, c[1])
    px(img, 22, 18, c[2])
    px(img, 22, 19, c[1])
    px(img, 21, 17, w[2])

    # Two horizontal grooved brass rollers sitting side by side on top
    # Steel axle journals at x=5 and x=19
    px(img, 5, 6, st[4])
    px(img, 5, 7, st[3])
    px(img, 5, 8, st[1])
    px(img, 5, 9, st[0])
    px(img, 5, 10, st[4])
    px(img, 5, 11, st[5])
    px(img, 5, 12, st[3])
    px(img, 5, 13, st[1])
    px(img, 5, 14, st[0])

    px(img, 19, 6, st[3])
    px(img, 19, 7, st[2])
    px(img, 19, 8, st[0])
    px(img, 19, 9, st[0])
    px(img, 19, 10, st[3])
    px(img, 19, 11, st[4])
    px(img, 19, 12, st[2])
    px(img, 19, 13, st[1])
    px(img, 19, 14, st[0])

    # Rear horizontal grooved brass roller (y=5..8) and front roller (y=10..14), nip seam at y=9
    for x in range(6, 19):
        is_groove = (x % 2 == 1)
        px(img, x, 5, br[0])
        px(img, x, 9, br[0])
        px(img, x, 14, br[0])

        if is_groove:
            # Semicircular pill-forming flutes cut around both rollers
            px(img, x, 6, br[2] if x <= 11 else br[1])
            px(img, x, 7, br[1])
            px(img, x, 8, br[0])

            px(img, x, 10, br[1] if x <= 13 else br[0])
            px(img, x, 11, br[2] if x <= 13 else br[1])
            px(img, x, 12, br[1])
            px(img, x, 13, br[0])
        else:
            # Gleaming brass lands/ridges with top-left cylindrical specular highlights
            px(img, x, 6, br[5] if x <= 12 else br[4])
            px(img, x, 7, br[4] if x <= 10 else br[3])
            px(img, x, 8, br[2] if x <= 12 else br[1])

            px(img, x, 10, br[4] if x <= 12 else br[3])
            px(img, x, 11, br[5] if x <= 14 else br[4])
            px(img, x, 12, br[3] if x <= 12 else br[2])
            px(img, x, 13, br[2] if x <= 10 else br[1])

    # Wooden scraper bar & recessed pill chute under front roller (y=15..18)
    hline(img, 6, 12, 15, c[3])
    hline(img, 13, 18, 15, c[2])
    hline(img, 6, 18, 16, w[0])
    hline(img, 6, 18, 17, w[1])
    hline(img, 6, 18, 18, c[2])

    # Projecting front wooden catch tray (x=3..21, y=18..29)
    # Outer dark wood outline
    vline(img, 3, 19, 28, w[0])
    vline(img, 21, 19, 28, w[0])
    hline(img, 3, 21, 29, w[0])
    px(img, 4, 18, w[0])
    px(img, 20, 18, w[0])

    # Left & right raised tray rims (3/4 top planes)
    vline(img, 4, 19, 26, c[5])
    vline(img, 5, 19, 26, c[3])
    vline(img, 20, 19, 26, c[3])
    vline(img, 19, 19, 26, c[4])

    # Recessed natural light-wood tray bed so round brown pills read with high contrast
    rect(d, 6, 19, 18, 25, c[5])
    rect(d, 6, 20, 13, 24, c[6])
    hline(img, 6, 18, 19, c[4])
    hline(img, 5, 19, 26, c[3])

    # Front tray lip top bevel (y=27) and front vertical face (y=28)
    hline(img, 4, 12, 27, c[5])
    hline(img, 13, 20, 27, c[4])
    hline(img, 4, 11, 28, c[3])
    hline(img, 12, 17, 28, c[2])
    hline(img, 18, 20, 28, c[1])

    # Round brown pills scattered naturally in the tray and emerging from the chute
    pill_positions = [
        (7, 18), (11, 18), (15, 19),
        (6, 21), (9, 21), (13, 21), (16, 22),
        (8, 24), (12, 24),
    ]
    for qx, qy in pill_positions:
        px(img, qx, qy, fw[3])          # top-left warm chestnut highlight
        px(img, qx + 1, qy, fw[2])      # top-right medium brown
        px(img, qx, qy + 1, fw[1])      # bottom-left shaded brown
        px(img, qx + 1, qy + 1, fw[0])  # bottom-right dark brown core

    # Meshed steel spur gears + crank arm + turned wooden handle on the right end (x=23..30)
    # Rear roller gear (y=5..8)
    px(img, 23, 5, st[0])
    px(img, 23, 6, st[4])
    px(img, 24, 6, st[0])
    px(img, 23, 7, st[5])
    px(img, 24, 7, st[2])
    px(img, 23, 8, st[2])
    px(img, 24, 8, st[0])

    # Front drive gear & horizontal axle boss (y=9..13)
    hline(img, 23, 24, 9, st[0])
    px(img, 23, 10, st[4])
    px(img, 24, 10, st[3])
    hline(img, 25, 26, 10, st[0])

    px(img, 23, 11, st[6])
    px(img, 24, 11, st[4])
    px(img, 25, 11, st[5])
    px(img, 26, 11, st[4])
    px(img, 27, 11, st[0])

    px(img, 23, 12, st[3])
    px(img, 24, 12, st[2])
    px(img, 25, 12, st[2])
    px(img, 26, 12, st[5])
    px(img, 27, 12, st[0])

    hline(img, 23, 25, 13, st[0])
    px(img, 26, 13, st[4])
    px(img, 27, 13, st[0])

    # Vertical steel crank arm descending to y=18
    for y in range(14, 18):
        px(img, 25, y, st[0])
        px(img, 26, y, st[4] if y <= 15 else st[3])
    vline(img, 27, 14, 15, st[0])
    px(img, 25, 18, st[0])
    px(img, 26, 18, st[2])
    px(img, 26, 19, st[0])

    # Turned wooden crank handle grip extending right (x=27..30, y=16..19)
    hline(img, 27, 30, 16, w[0])
    px(img, 27, 17, c[5])
    px(img, 28, 17, c[5])
    px(img, 29, 17, c[4])
    px(img, 30, 17, st[3])
    px(img, 27, 18, fw[3])
    px(img, 28, 18, fw[2])
    px(img, 29, 18, fw[1])
    px(img, 30, 18, st[0])
    hline(img, 27, 30, 19, w[0])

    return img


def draw_pitch_nodule():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Bark & contact shadow colors
    B = PAL["wood"][0]       # #1e1420 bark dark outline & deep fissures
    b = PAL["soil"][1]       # #44282a bark shaded front face
    m = PAL["soil"][2]       # #604034 bark mid brown
    k = PAL["soil"][3]       # #7e5c44 bark lit top ledge
    K = PAL["earth"][4]      # #a98866 bark flaky bright top edge
    s = PAL["ink"][0]        # #1a1226 deep contact shadow
    z = PAL["asphalt"][0]    # #1c1a2c soft outer contact shadow

    # Glossy black-amber resin ramp
    R = PAL["darkwood"][0]   # #140c14 pitch-black resin outline
    r = PAL["darkwood"][1]   # #22141c glossy jet-black pitch core
    q = PAL["floorwood"][0]  # #3c1e24 deep mahogany black-amber transition
    a = PAL["orange"][1]     # #783420 dark glowing burnt amber
    A = PAL["orange"][2]     # #a85420 rich translucent amber
    g = PAL["orange"][3]     # #d07a2c golden-amber subsurface glow
    G = PAL["orange"][4]     # #e8a448 intense amber gloss halo
    H = PAL["yellow"][5]     # #f8eca0 sharp wet specular highlight

    # 1. Grounded contact shadow & bark bottom edge
    px(img, 3, 14, z)
    hline(img, 4, 10, 14, B)
    hline(img, 11, 12, 14, s)
    px(img, 13, 14, z)
    px(img, 13, 13, z)

    # 2. Rugged piece of pine bark underneath (3/4 top shelf on left/right + striated front face)
    d.polygon([(1, 6), (13, 5), (14, 5), (14, 11), (12, 13), (3, 13), (2, 12), (1, 10)], fill=b)
    # Bark outlines
    vline(img, 1, 6, 10, B)
    vline(img, 2, 11, 12, B)
    px(img, 3, 13, B)
    vline(img, 14, 5, 11, B)
    px(img, 13, 12, B)
    px(img, 12, 13, B)
    # Bark 3/4 top planes sticking out on left and upper-right
    px(img, 13, 5, k)
    px(img, 13, 6, K)
    px(img, 13, 7, K)
    px(img, 13, 8, k)
    px(img, 2, 7, k)
    px(img, 2, 8, m)
    # Bark rough vertical striations across front face
    px(img, 3, 9, m)
    px(img, 13, 9, m)
    px(img, 3, 10, B)
    px(img, 8, 10, m)
    px(img, 3, 11, m)
    px(img, 9, 11, m)
    px(img, 4, 12, m)
    px(img, 7, 12, k)
    px(img, 8, 12, m)
    px(img, 6, 13, m)
    px(img, 7, 13, B)
    px(img, 8, 13, m)

    # 3. Lumpy glossy black-amber resin blob oozing asymmetrically over the bark
    # Main upper-left mound + slumping lower-right secondary lobe
    d.polygon([(4, 2), (8, 2), (11, 4), (12, 5), (12, 9), (4, 9), (2, 7), (2, 4)], fill=r)

    # Top & side resin outlines (R = darkwood[0])
    hline(img, 4, 8, 2, R)
    px(img, 3, 3, R)
    hline(img, 9, 10, 3, R)
    px(img, 2, 4, R)
    px(img, 11, 4, R)
    px(img, 2, 5, R)
    px(img, 12, 5, R)
    px(img, 2, 6, R)
    vline(img, 12, 6, 9, R)
    vline(img, 3, 7, 8, R)
    px(img, 4, 9, R)

    # Smooth diagonal black-amber volume shading (zero horizontal band across middle)
    # y=3
    px(img, 4, 3, a)
    hline(img, 5, 6, 3, G)
    px(img, 7, 3, a)
    px(img, 8, 3, q)
    # y=4: Highlight #1 (2px bright glint high on upper-left mound)
    px(img, 3, 4, a)
    hline(img, 4, 5, 4, H)
    px(img, 6, 4, A)
    px(img, 7, 4, q)
    hline(img, 8, 10, 4, r)
    # y=5
    px(img, 3, 5, G)
    px(img, 4, 5, A)
    px(img, 5, 5, a)
    hline(img, 6, 7, 5, q)
    hline(img, 8, 11, 5, r)
    # y=6: Secondary right lobe swells out with amber rim
    hline(img, 3, 4, 6, a)
    hline(img, 5, 6, 6, q)
    hline(img, 7, 8, 6, r)
    px(img, 9, 6, q)
    px(img, 10, 6, G)
    px(img, 11, 6, q)
    # y=7: Highlight #2 (1px bright pinpoint placed unevenly lower on right lobe)
    px(img, 4, 7, a)
    hline(img, 5, 6, 7, q)
    hline(img, 7, 8, 7, r)
    px(img, 9, 7, g)
    px(img, 10, 7, H)
    px(img, 11, 7, q)
    # y=8
    hline(img, 4, 5, 8, a)
    px(img, 6, 8, q)
    hline(img, 7, 8, 8, r)
    px(img, 9, 8, A)
    px(img, 10, 8, a)
    px(img, 11, 8, q)
    # y=9: Pitch pooling over bark lip into uneven hanging drips
    px(img, 5, 9, A)
    px(img, 6, 9, a)
    px(img, 7, 9, q)
    hline(img, 8, 9, 9, r)
    px(img, 10, 9, A)
    px(img, 11, 9, a)

    # 4. Viscous uneven drips hanging down over the bark face with warm translucent amber bellies
    # Left-center drip (x=4..7, reaching y=12)
    px(img, 4, 10, R)
    px(img, 5, 10, g)
    px(img, 6, 10, A)
    px(img, 7, 10, R)
    px(img, 5, 11, R)
    px(img, 6, 11, g)
    px(img, 7, 11, R)
    px(img, 6, 12, R)

    # Longer right-center drip (x=9..12, reaching y=13)
    px(img, 9, 10, R)
    px(img, 10, 10, q)
    px(img, 11, 10, A)
    px(img, 12, 10, R)
    px(img, 10, 11, R)
    px(img, 11, 11, g)
    px(img, 12, 11, R)
    px(img, 10, 12, R)
    px(img, 11, 12, A)
    px(img, 12, 12, R)
    px(img, 11, 13, R)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pellet-roller", (32, 32), draw_pellet_roller()),
        ("fa-pitch-nodule", (16, 16), draw_pitch_nodule()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()