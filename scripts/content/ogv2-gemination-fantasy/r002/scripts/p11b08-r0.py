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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {(r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols}


def draw_parchment_scraper() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    dw = RAMPS["darkwood"]
    cr = RAMPS["cream"]
    fl = RAMPS["floorwood"]
    st = RAMPS["steel"]
    ch = RAMPS["cha"]
    ink = RAMPS["ink"]
    asp = RAMPS["asphalt"]

    def px(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 16:
            img.putpixel((x, y), color)

    def hspan(x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            px(x, y, color)

    # 1. Soft opaque contact shadow beneath the flat board (shifted slightly right for top-left light)
    px(3, 15, asp[1])
    px(4, 15, ink[1])
    hspan(5, 27, 15, ink[0])
    px(28, 15, ink[1])
    px(29, 15, ink[1])
    px(30, 15, asp[1])
    px(30, 14, asp[1])

    # 2. Foreshortened horizontal darkwood board:
    #    Top plane tapers in 3/4 view (y = 4..10), above a 4-row vertical dark front edge (y = 11..14)
    # Row y = 4: back edge of top plane (x = 4..27)
    hspan(4, 27, 4, dw[0])

    # Row y = 5: top plane (x = 3..28)
    px(3, 5, dw[0])
    px(4, 5, dw[5])
    px(5, 5, dw[4])
    hspan(6, 25, 5, dw[3])
    px(26, 5, dw[3])
    px(27, 5, dw[2])
    px(28, 5, dw[0])

    # Row y = 6: top plane (x = 2..29)
    px(2, 6, dw[0])
    px(3, 6, dw[5])
    px(4, 6, dw[4])
    px(5, 6, dw[4])
    px(6, 6, dw[3])
    hspan(7, 24, 6, dw[3])
    px(25, 6, dw[3])
    px(26, 6, dw[2])
    px(27, 6, dw[3])
    px(28, 6, dw[2])
    px(29, 6, dw[0])

    # Row y = 7: top plane (x = 2..29)
    px(2, 7, dw[0])
    px(3, 7, dw[4])
    px(4, 7, dw[3])
    px(5, 7, dw[4])
    hspan(6, 25, 7, dw[3])
    px(26, 7, dw[2])
    px(27, 7, dw[2])
    px(28, 7, dw[1])
    px(29, 7, dw[0])

    # Row y = 8: top plane widens toward near edge (x = 1..30)
    px(1, 8, dw[0])
    px(2, 8, dw[5])
    px(3, 8, dw[4])
    px(4, 8, dw[3])
    hspan(5, 26, 8, dw[3])
    px(27, 8, dw[3])
    px(28, 8, dw[2])
    px(29, 8, dw[1])
    px(30, 8, dw[0])

    # Row y = 9: near-edge top plane (x = 1..30)
    px(1, 9, dw[0])
    px(2, 9, dw[4])
    px(3, 9, dw[3])
    px(4, 9, dw[3])
    hspan(5, 26, 9, dw[2])
    px(27, 9, dw[2])
    px(28, 9, dw[2])
    px(29, 9, dw[1])
    px(30, 9, dw[0])

    # Row y = 10: lit front-top bevel ridge separating horizontal top plane from vertical thickness
    px(1, 10, dw[0])
    hspan(2, 6, 10, dw[5])
    hspan(7, 13, 10, dw[4])
    hspan(14, 22, 10, dw[3])
    hspan(23, 29, 10, dw[2])
    px(30, 10, dw[0])

    # Rows y = 11..14: 4-row dark front edge showing slab thickness and horizontal wood grain
    # y = 11
    px(1, 11, dw[0])
    hspan(2, 17, 11, dw[2])
    hspan(3, 5, 11, dw[3])
    hspan(10, 12, 11, dw[3])
    hspan(18, 29, 11, dw[1])
    hspan(22, 24, 11, dw[2])
    px(30, 11, dw[0])

    # y = 12
    px(1, 12, dw[0])
    hspan(2, 14, 12, dw[2])
    hspan(6, 8, 12, dw[1])
    hspan(15, 29, 12, dw[1])
    hspan(19, 20, 12, dw[2])
    px(30, 12, dw[0])

    # y = 13
    px(1, 13, dw[0])
    hspan(2, 4, 13, dw[2])
    hspan(5, 26, 13, dw[1])
    hspan(27, 29, 13, dw[0])
    px(30, 13, dw[0])

    # y = 14 (bottom outline of darkwood front thickness with 1px corner bevel)
    hspan(2, 29, 14, dw[0])

    # 3. Pale hide stretched taut across the top plane (organic concave waist & scalloped front edge)
    # Back border where hide wraps over center of board
    hspan(8, 23, 4, cr[0])

    # y = 5 (with back corner ties)
    px(6, 5, fl[3])
    px(7, 5, cr[1])
    hspan(8, 13, 5, cr[6])
    hspan(14, 20, 5, cr[5])
    hspan(21, 23, 5, cr[4])
    px(24, 5, cr[0])
    px(25, 5, fl[2])

    # y = 6 (slightly pulled-in waist between back and front tension points)
    px(7, 6, cr[1])
    hspan(8, 12, 6, cr[6])
    hspan(13, 19, 6, cr[5])
    hspan(20, 23, 6, cr[4])
    px(24, 6, cr[0])

    # y = 7 (flaring outward toward front)
    px(6, 7, cr[1])
    hspan(7, 11, 7, cr[6])
    hspan(12, 18, 7, cr[5])
    hspan(19, 24, 7, cr[4])
    px(23, 7, cr[3])
    px(24, 7, cr[3])
    px(25, 7, cr[0])

    # y = 8 (wide front span of pale hide)
    px(5, 8, cr[1])
    hspan(6, 10, 8, cr[5])
    px(7, 8, cr[6])
    hspan(11, 19, 8, cr[5])
    hspan(20, 23, 8, cr[4])
    hspan(24, 25, 8, cr[3])
    px(26, 8, cr[0])

    # y = 9 (near edge of stretched hide with scalloped tension ripples between lace eyelets)
    px(5, 9, cr[0])
    px(6, 9, cr[4])
    hspan(7, 14, 9, cr[4])
    hspan(15, 22, 9, cr[3])
    hspan(23, 25, 9, cr[2])
    px(26, 9, cr[0])
    # Subtle recessed scallops between the 5 lace anchor peaks (x = 7, 11, 15, 19, 23)
    for gap_x in (9, 13, 17, 21):
        px(gap_x, 9, cr[2])

    # 4. Tight leather laces crossing the near edge (eyelet holes at y=9, bending over y=10 onto y=11..12)
    eyelets = [7, 11, 15, 19, 23]
    for xe in eyelets:
        # Dark punched eyelet on hide & taut scalloped hide tip pulled to y=10
        px(xe, 9, fl[0])
        px(xe, 10, cr[2])

        # Left diagonal tight lace crossing near edge
        lx = xe - 1
        px(lx, 10, fl[5] if xe <= 15 else fl[4])
        px(lx, 11, fl[4] if xe <= 15 else fl[3])

        # Right diagonal tight lace crossing near edge
        rx = xe + 1
        px(rx, 10, fl[4] if xe <= 15 else fl[3])
        px(rx, 11, fl[3] if xe <= 15 else fl[2])

    # Bottom anchor pegs/knots on the dark front face where V-laces meet (y = 12, shadow at y = 13)
    pegs = [5, 9, 13, 17, 21, 25]
    for xp in pegs:
        px(xp, 12, fl[3] if xp <= 13 else fl[2])
        px(xp, 13, dw[0])

    # 5. Cast shadow of the half-moon steel scraper & raised handle on the pale hide
    px(10, 6, cr[3])
    px(12, 7, cr[2])
    px(13, 8, cr[2])
    hspan(14, 18, 8, cr[1])
    px(19, 8, cr[2])
    hspan(18, 20, 7, cr[1])
    px(21, 6, cr[2])

    # 6. Half-moon steel scraper blade resting on the pale hide (x = 8..22, y = 3..7)
    #    Smooth 1-2-2-5-2-2-1 curved cutting arc resting on the hide
    # y = 3: top chord outline of steel wings
    hspan(9, 12, 3, st[0])
    hspan(19, 21, 3, st[0])

    # y = 4: left & right horn points + upper steel face
    px(8, 4, st[0])
    px(9, 4, st[6])
    px(10, 4, st[5])
    px(11, 4, st[5])
    px(12, 4, st[4])
    px(18, 4, st[2])
    px(19, 4, st[3])
    px(20, 4, st[3])
    px(21, 4, st[2])
    px(22, 4, st[0])

    # y = 5: mid steel blade + central steel collar/ferrule where handle attaches
    px(9, 5, st[0])
    px(10, 5, st[0])
    px(11, 5, st[6])
    px(12, 5, st[5])
    px(13, 5, st[4])
    px(14, 5, st[5])  # ferrule left highlight
    px(15, 5, st[3])  # ferrule center
    px(16, 5, st[1])  # ferrule right shade
    px(17, 5, st[2])  # handle shadow across blade
    px(18, 5, st[3])
    px(19, 5, st[2])
    px(20, 5, st[0])
    px(21, 5, st[0])

    # y = 6: gleaming honed bevel along the curved half-moon edge
    px(11, 6, st[0])
    px(12, 6, st[0])
    px(13, 6, st[6])
    px(14, 6, st[6])
    px(15, 6, st[5])
    px(16, 6, st[4])
    px(17, 6, st[3])
    px(18, 6, st[0])
    px(19, 6, st[0])

    # y = 7: sharp bottom arc of half-moon blade resting on hide
    hspan(13, 17, 7, st[0])

    # 7. Turned wooden handle rising upward and toward the viewer (y = 0..4, x = 13..19)
    #    Foreshortened shaft at y = 3..4 topped by a viewer-facing oval end-cap at y = 0..3
    # y = 4: wooden shaft rising from the steel ferrule
    px(13, 4, ch[0])
    px(14, 4, ch[5])
    px(15, 4, ch[3])
    px(16, 4, ch[2])
    px(17, 4, ch[0])

    # y = 3: lit upper-left shaft + overhanging dark lower rim of the viewer-facing pommel oval
    px(13, 3, ch[0])
    px(14, 3, ch[5])
    px(15, 3, ch[2])
    px(16, 3, ch[1])
    px(17, 3, ch[1])
    px(18, 3, ch[0])

    # y = 2: viewer-facing oval wooden end-cap with centered peened steel tang pin
    px(14, 2, ch[0])
    px(15, 2, ch[6])
    px(16, 2, st[1])
    px(17, 2, ch[4])
    px(18, 2, ch[2])
    px(19, 2, ch[0])

    # y = 1: top-left lit end-grain face of pommel cap
    px(14, 1, ch[0])
    px(15, 1, ch[7])
    px(16, 1, ch[6])
    px(17, 1, ch[5])
    px(18, 1, ch[3])
    px(19, 1, ch[0])

    # y = 0: top outline of raised wooden handle
    hspan(15, 18, 0, ch[0])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_parchment_scraper()
    verify_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-parchment-scraper.png"))


if __name__ == "__main__":
    main()