import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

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
VALID_RGBS = {c[:3] for cols in PAL.values() for c in cols}


def put_grid(img, grid, cmap, ox=0, oy=0):
    px = img.load()
    w, h = img.size
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != "." and ch != " ":
                nx, ny = ox + x, oy + y
                if 0 <= nx < w and 0 <= ny < h:
                    px[nx, ny] = cmap[ch]


def verify_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: Image mode must be RGBA, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_corking_stool():
    # 16x32 px: Tall red cast-iron bottle corker on a broad oak foot,
    # lever raised above a green bottle held in the open front jaw.
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    r = PAL["red"]        # 0..5 (cast iron painted red)
    w = PAL["wood"]       # 0..6 (broad oak foot & wood lever grip)
    c = PAL["cedar"]      # 4..6 (bright oak top highlights & cork)
    g = PAL["green"]      # 0..5 (green glass bottle)
    s = PAL["steel"]      # 0..6 (plunger rod, hinge bolts, brass/steel collar)
    sh = PAL["asphalt"]   # 0..1 (opaque soft contact shadow)

    cmap = {
        # Contact shadow
        "s": sh[0], "S": sh[1],
        # Red cast-iron ramp
        "0": r[0], "1": r[1], "2": r[2], "3": r[3], "4": r[4], "5": r[5],
        # Oak wood ramp + pale top highlights
        "w": w[0], "W": w[2], "o": w[3], "O": w[4], "u": w[5], "U": w[6],
        "c": c[5], "C": c[6],
        # Steel mechanism
        "m": s[0], "M": s[2], "i": s[4], "I": s[6],
        # Green glass bottle
        "g": g[0], "G": g[1], "b": g[2], "B": g[3], "l": g[4], "L": g[5],
    }

    # Strict 3/4 top-down layout:
    # - Raised lever (rows 0-8) angling up-right from top head casting with wooden handle grip
    # - Top plane of iron head casting visible (rows 7-9), plunger rod descending
    # - Open front jaw/collar (rows 12-16) clasping neck of green bottle
    # - Rear cast-iron twin-ribbed column visible behind/beside bottle (rows 10-24)
    # - Green bottle standing on broad 3/4 top-down oak foot platform (rows 22-30)
    # - Soft opaque contact shadow at bottom (rows 29-31)
    grid = [
        "............wWw.",  # 0  wooden grip tip on raised lever
        "...........wUuOw",  # 1  handle grip top/highlight
        "..........wUuOw.",  # 2  handle grip body
        ".........043Ww..",  # 3  lever arm meets wood grip
        "........04310...",  # 4  raised red iron lever arm
        ".......04320....",  # 5  lever arm angling down to pivot
        "....0004320.....",  # 6  upper pivot knuckle
        "...045432mI0....",  # 7  3/4 top plane of head casting + pivot bolt
        "...054332210....",  # 8  head casting top face -> front rim
        "...0321mIm10....",  # 9  head front face + steel plunger guide
        "...0320mIm00....",  # 10 rear column + vertical steel plunger rod
        "...0320.cC.0....",  # 11 cork poised under plunger above bottle lip
        "...04320gg00....",  # 12 upper jaw arm + bottle mouth rim
        "..04543gLlbg0...",  # 13 open front jaw top plane + bottle neck
        "..03320gBlGg0...",  # 14 front jaw clamping ring around neck
        "..0210.gBlGg0...",  # 15 jaw underside + rear frame strut
        "...0320gBlGg....",  # 16 rear column left, bottle shoulder start
        "...032gBLlBGg...",  # 17 bottle shoulder widening (3/4 ellipse)
        "...032gBLllGg...",  # 18 bottle upper body with specular highlight
        "...032gBblBGg...",  # 19 bottle mid body + column behind
        "...032gBbbBGg...",  # 20 bottle mid-lower body
        "...032gBbbGGg...",  # 21 bottle lower body
        "..w032gGbbGGgw..",  # 22 oak base back edge + column foot flange
        ".wUu021gGGGGgOw.",  # 23 3/4 oak platform top plane + bottle base
        ".wCUu011ggggOUw.",  # 24 broad oak foot top plane (lit top-left)
        "wUCcUuOOOOOOuUOw",  # 25 broad oak foot top plane grain
        "wUUUUuUuUuUuOOOw",  # 26 oak foot front bevel edge
        "wOoOoOoOoOoOWWWw",  # 27 oak foot thick front vertical face
        "wWWWWWWWWWWWWwWw",  # 28 oak foot dark bottom thickness
        ".swwwwwwwwwwwws.",  # 29 oak foot outline + side contact shadow
        "..sSSSSSSSSSSs..",  # 30 soft opaque contact shadow
        "....ssssssss....",  # 31 outer contact shadow taper
    ]

    put_grid(img, grid, cmap)
    return img


def draw_barrel_footstool():
    # 16x16 px: Thick round chestnut seat showing its pale end grain
    # above three splayed teal legs, with a low wooden rung joining the two front feet.
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    ch = PAL["cha"]       # 0..7 chestnut wood bark/side & warm inner rim
    cr = PAL["cream"]     # 2..6 pale end-grain top plane with growth rings
    tl = PAL["teal"]      # 0..5 splayed painted teal legs
    wd = PAL["wood"]      # 0..6 low wooden stretcher rung
    sh = PAL["asphalt"]   # 0..1 opaque contact shadow

    cmap = {
        # Contact shadow
        "s": sh[0], "S": sh[1],
        # Chestnut seat side & dark wood outline
        "0": ch[0], "1": ch[1], "2": ch[2], "3": ch[3], "4": ch[4], "5": ch[5],
        # Pale end-grain top face (rings + highlight)
        "a": cr[2], "b": cr[3], "c": cr[4], "d": cr[5], "e": cr[6],
        # Teal splayed legs
        "t": tl[0], "T": tl[1], "l": tl[2], "L": tl[3], "q": tl[4], "Q": tl[5],
        # Low wooden rung
        "w": wd[0], "W": wd[2], "r": wd[4], "R": wd[6],
    }

    # Strict 3/4 top-down view:
    # - Rows 1-6: Oval top plane (38% of height) showing concentric pale end-grain rings
    # - Rows 6-9: Thick curved chestnut barrel-slice front face shaded left-to-right
    # - Rows 9-14: Three splayed teal legs (front-left, back-center shorter, front-right)
    # - Rows 12-13: Low wooden rung joining the two front teal feet
    # - Rows 14-15: Opaque contact shadow under legs
    grid = [
        "....00000000....",  # 0  back chestnut rim outline
        "..00deeddcbb00..",  # 1  pale end-grain top outer ring (lit top-left)
        ".0deccbbaabcdd0.",  # 2  concentric end-grain ring
        ".0ecbaebbaaccd0.",  # 3  heartwood center pith + pale rings
        ".0dcbbaaaabbcd0.",  # 4  front half of round end-grain top
        "..05ddccccbb40..",  # 5  front bevel transition from pale top to chestnut bark
        "..055444333220..",  # 6  thick round chestnut side upper band
        "..044433322110..",  # 7  thick chestnut seat front face (vertical stave texture)
        "...0033222100...",  # 8  chestnut seat bottom edge
        "..tQT000000lTt..",  # 9  three leg sockets under seat
        "..tqlT.tLt.tlt..",  # 10 front-left, center-back, front-right splayed teal legs
        ".tqlT..tTt..tlt.",  # 11 back leg touches higher (3/4 depth), front legs splay
        ".tqTwRRRRRRwtlt.",  # 12 low wooden rung top edge joining front feet
        ".tltwwwwwwwwtTt.",  # 13 low wooden rung underside + teal front feet
        ".stts.ssss.stts.",  # 14 front feet tips + contact shadow
        "..ss........ss..",  # 15 soft contact shadow under front feet
    ]

    put_grid(img, grid, cmap)
    return img


def draw_boot_jack_bench():
    # 32x16 px: Broad beetle-shaped oak boot jack resting on a wedge,
    # with two upturned black horns forming a deep heel notch at the raised end.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    fw = PAL["floorwood"]  # 0..5 warm golden oak plank body
    cd = PAL["cedar"]      # 0..6 oak bevel highlights & grain
    dw = PAL["darkwood"]   # 0..5 support wedge underneath & recessed shadow
    kr = PAL["kuro"]       # 0..7 cast-iron / black horns (never #000000; kuro[0] is #14121f)
    sh = PAL["asphalt"]    # 0..1 soft opaque contact shadow

    cmap = {
        # Contact shadow
        "s": sh[0], "S": sh[1],
        # Black upturned horns (kuro ramp: dark #14121f outline to cool specular glint)
        "k": kr[0], "K": kr[1], "h": kr[2], "H": kr[3], "g": kr[5], "G": kr[6],
        # Oak board ramp (cedar/floorwood combined for rich 5+ shade oak grain)
        "0": dw[0], "1": fw[0], "2": fw[1], "3": fw[2], "4": fw[3], "5": fw[4], "6": fw[5],
        "7": cd[6],
        # Underneath wedge block (darkwood)
        "d": dw[1], "D": dw[2], "w": dw[3], "W": dw[4],
    }

    # Strict 3/4 top-down view across 32x16:
    # - Oriented slightly angled/horizontal so both the broad beetle carapace top plane
    #   (rows 3-9) and thick sloped front edge + under-wedge (rows 9-14) read clearly.
    # - Left end (cols 1-11) is RAISED on a sturdy cross-wedge block (cols 7-13, rows 10-14),
    #   featuring two upturned black beetle-mandible horns forming a deep U-shaped heel notch!
    # - Right end (cols 12-30) slopes down to rest solidly on the ground as a broad
    #   beetle-shaped oak plank (rounded wing-case tail, subtle center seam & wood grain).
    grid = [
        "....kk..........................",  # 0  back upturned black horn tip
        "...kGHk.........................",  # 1  back horn upper curve (top-left glint)
        "..kGhhKk..1111111111............",  # 2  back horn base + oak upper back outline
        "..kHhKk111677766555411111.......",  # 3  back horn joins raised oak shoulder
        "...kkk1676556665544555443111....",  # 4  deep heel notch gap below back horn + oak top
        ".kk...11554455566554445544321...",  # 5  OPEN U-SHAPED HEEL NOTCH at left + beetle back
        "kGHk....1166543333444433443321..",  # 6  front upturned black horn tip + center seam
        "kGhhk..167655566555444554433221.",  # 7  front horn curves up into raised oak jaw
        ".kHHKk1676554455444554433322211.",  # 8  front horn root + broad oak top plane front bevel
        "..kkkk133222333444333322222111..",  # 9  thick oak front rim sloping down left->right
        "....11221000222222332222111121..",  # 10 raised board underside + wedge top join
        "......s0dWWw01112222221111221s..",  # 11 sturdy wooden wedge block under raised neck
        "......s0dWwD0ss1111111122211ss..",  # 12 wedge front face + sloped oak tail resting low
        ".....ss0dDDd0sssss111111111sss..",  # 13 wedge base on floor + grounded right tail foot
        ".....sss0000sssssssssssssssss...",  # 14 contact shadow connecting wedge & grounded tail
        "......ssssssss....sssssssss.....",  # 15 soft outer contact shadow
    ]

    put_grid(img, grid, cmap)
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-corking-stool": (draw_corking_stool(), (16, 32)),
        "fa-barrel-footstool": (draw_barrel_footstool(), (16, 16)),
        "fa-boot-jack-bench": (draw_boot_jack_bench(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        verify_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()