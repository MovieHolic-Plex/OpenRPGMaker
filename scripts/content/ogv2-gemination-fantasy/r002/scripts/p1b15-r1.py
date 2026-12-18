import sys
import os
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

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

VALID_RGBS = set()
for ramp in PALETTE.values():
    for h in ramp:
        rgba = hex_to_rgba(h)
        VALID_RGBS.add(rgba[:3])

def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")

def render_from_grid(grid, legend):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch != '.':
                px[x, y] = legend[ch]
    return img

def build_egg_carrier():
    legend = {
        '0': hex_to_rgba(PALETTE["asphalt"][0]),  # #1c1a2c shadow inner
        '1': hex_to_rgba(PALETTE["asphalt"][1]),  # #2a2838 shadow edge
        'c': hex_to_rgba(PALETTE["cedar"][0]),    # #3b2634 cork outline / deep socket hollow
        'd': hex_to_rgba(PALETTE["cedar"][1]),    # #5a3b38 cork dark / socket inner
        'e': hex_to_rgba(PALETTE["cedar"][2]),    # #7a543e cork mid-dark / front face shadow
        'f': hex_to_rgba(PALETTE["cedar"][3]),    # #9a7048 cork mid / front face base
        'g': hex_to_rgba(PALETTE["cedar"][4]),    # #b88e5c cork mid-light / top face base
        'h': hex_to_rgba(PALETTE["cedar"][5]),    # #d2ac78 cork light / top bevel highlight
        'i': hex_to_rgba(PALETTE["cedar"][6]),    # #e6c898 cork bright highlight / rim glints
        'k': hex_to_rgba(PALETTE["kinari"][0]),   # #6e5a6a cream/tan egg outline
        'l': hex_to_rgba(PALETTE["kinari"][1]),   # #94808a cream/tan egg dark shadow / speckle
        'm': hex_to_rgba(PALETTE["kinari"][2]),   # #b8a49e cream/tan egg mid shadow
        'n': hex_to_rgba(PALETTE["kinari"][3]),   # #d6c4b4 cream/tan egg mid-light
        'o': hex_to_rgba(PALETTE["kinari"][4]),   # #ecd6c6 cream/tan egg light
        'p': hex_to_rgba(PALETTE["kinari"][5]),   # #f6ead8 cream/tan egg bright highlight
        'a': hex_to_rgba(PALETTE["aka"][0]),      # #2b1430 brown egg outline
        'b': hex_to_rgba(PALETTE["aka"][2]),      # #6e2a36 brown egg dark shadow / speckle
        'q': hex_to_rgba(PALETTE["aka"][4]),      # #ac5640 brown egg mid
        'r': hex_to_rgba(PALETTE["aka"][5]),      # #c87850 brown egg light
        's': hex_to_rgba(PALETTE["aka"][6]),      # #e0a070 brown egg highlight
        'u': hex_to_rgba(PALETTE["midori"][0]),   # #12222c sage egg outline
        'v': hex_to_rgba(PALETTE["midori"][2]),   # #2a4e48 sage egg dark shadow / speckle
        'w': hex_to_rgba(PALETTE["midori"][4]),   # #588868 sage egg mid
        'x': hex_to_rgba(PALETTE["midori"][6]),   # #a8c49a sage egg light
        'y': hex_to_rgba(PALETTE["midori"][7]),   # #d0dcb8 sage egg highlight
    }

    # 32x16 grid: 4x2 sockets in a thick cork carrier tray
    # Back row (4 eggs): B0 (kinari), B1 (aka), B2 (kinari), B3 (midori)
    # Front row (3 eggs + 1 empty socket at F1): F0 (aka), F1 (empty dark hollow), F2 (kinari), F3 (kinari)
    grid = [
        "....kk.....aa.....kk.....uu.....",  # y=0: back egg tips
        "...kpok...asra...kpok...uyxu....",  # y=1: back egg upper domes
        "..kolnok.arbsqa.kpolnk.uxvwxu...",  # y=2: back egg bodies with speckles
        ".cknmlmkcabqqbacdknlmkduxwwvuc..",  # y=3: back tray cork edge + back eggs
        ".chdklkdaarbarghdkllkdghuvvuhdc.",  # y=4: back socket bottoms + front egg tips (F0, F2, F3)
        "chgfghgasrqagfghgfkpogfghgfkpodc",  # y=5: cork divider ridge + front eggs + F1 empty socket top rim
        "cghdklkdqbsbadcccddnolnkfghnolnc",  # y=6: F0 egg + F1 dark hollow top + F2, F3 egg domes
        "cgkponkdarqqadccddkmllmkghkpmnkc",  # y=7: F1 deep socket hollow (c,d) + front eggs
        "cgkolmkgdabbadcdfghdkkkdghkmlmkc",  # y=8: F1 socket bottom illuminated edge (f,g,h) + front egg bases
        "cihihihihihihihihihihihihihihedc",  # y=9: thick cork tray front top bevel highlight
        "chgfefgfghgfefgfghgfefgfghgfeddc",  # y=10: cork front wall upper with speckled cork texture
        "cgfefdfefgfefdfefgfefdfefgfedcdc",  # y=11: cork front wall mid with carved handle groove
        "cfefdcccccdddfefefedcccccddfdcdc",  # y=12: cork front recessed grip indents & cork grain
        "cedfefefdfefefdfefefdfefefddcd1.",  # y=13: cork front wall lower shade
        ".cccccccccccccccccccccccccccc01.",  # y=14: cork bottom outline + contact shadow right
        "..1000000000000000000000000001..",  # y=15: contact shadow under tray
    ]
    return render_from_grid(grid, legend)

def build_umbrella_crock():
    legend = {
        '0': hex_to_rgba(PALETTE["asphalt"][0]),   # #1c1a2c shadow inner
        '1': hex_to_rgba(PALETTE["asphalt"][1]),   # #2a2838 shadow outer
        'w': hex_to_rgba(PALETTE["wood"][0]),      # #1e1420 cane handle outline
        'x': hex_to_rgba(PALETTE["wood"][2]),      # #4a2e2c cane handle dark shadow
        'y': hex_to_rgba(PALETTE["wood"][4]),      # #7e5536 cane handle mid
        'z': hex_to_rgba(PALETTE["wood"][5]),      # #9b6f44 cane handle light
        'W': hex_to_rgba(PALETTE["wood"][6]),      # #b88c5c cane handle top highlight
        'r': hex_to_rgba(PALETTE["red"][0]),       # #3a1030 red oilpaper outline
        's': hex_to_rgba(PALETTE["red"][1]),       # #641a30 red oilpaper dark fold
        't': hex_to_rgba(PALETTE["red"][3]),       # #b84434 red oilpaper mid pleat
        'u': hex_to_rgba(PALETTE["red"][4]),       # #d86a44 red oilpaper light
        'v': hex_to_rgba(PALETTE["red"][5]),       # #ee9a6a red oilpaper highlight
        'c': hex_to_rgba(PALETTE["cream"][0]),     # #5e4f5c cream oilpaper outline / binding
        'd': hex_to_rgba(PALETTE["cream"][2]),     # #ab9a78 cream oilpaper dark fold
        'e': hex_to_rgba(PALETTE["cream"][4]),     # #e4d6a8 cream oilpaper mid
        'f': hex_to_rgba(PALETTE["cream"][6]),     # #faf3dc cream oilpaper highlight
        'm': hex_to_rgba(PALETTE["teal"][0]),      # #0c2a34 teal oilpaper outline
        'n': hex_to_rgba(PALETTE["teal"][1]),      # #144a50 teal oilpaper dark fold
        'o': hex_to_rgba(PALETTE["teal"][3]),      # #3c9888 teal oilpaper mid pleat
        'p': hex_to_rgba(PALETTE["teal"][4]),      # #6cbca0 teal oilpaper light
        'q': hex_to_rgba(PALETTE["teal"][5]),      # #a4dcc0 teal oilpaper highlight
        'b': hex_to_rgba(PALETTE["blue"][0]),      # #101a40 stoneware crock outline / dark interior
        'B': hex_to_rgba(PALETTE["blue"][1]),      # #1c3068 stoneware dark shade
        'C': hex_to_rgba(PALETTE["blue"][2]),      # #2c4c90 stoneware mid-dark
        'D': hex_to_rgba(PALETTE["blue"][3]),      # #4470b0 stoneware mid
        'E': hex_to_rgba(PALETTE["blue"][4]),      # #6c98cc stoneware light
        'F': hex_to_rgba(PALETTE["blue"][5]),      # #a0c0e0 stoneware rim highlight
        'g': hex_to_rgba(PALETTE["glass"][4]),     # #5490a8 pale glaze drip transition border
        'G': hex_to_rgba(PALETTE["glass"][5]),     # #86b8c8 pale glaze drip body
        'H': hex_to_rgba(PALETTE["glass"][6]),     # #c4e0e4 pale glaze drip bright bead highlight
    }

    # 16x32 grid: Tall blue stoneware crock in 3/4 view with 3 furled oilpaper umbrellas & pale glaze drip
    grid = [
        "......www.......",  # y=0: center umbrella curved cane J-handle top arch
        ".....wWzzw.www..",  # y=1: center handle curve + right handle arch
        "..wwwwx.wywWzzw.",  # y=2: left handle arch + center stem + right handle
        ".wWzzw..wywx.wyw",  # y=3: three curved cane handles clearly separated
        ".wx.wyw.wxyw.wyw",  # y=4: cane shafts descending
        "..w.wyw.ccf..wxw",  # y=5: center cream umbrella top ferrule & gathering ring
        "....rzxcefec..w.",  # y=6: left red umbrella cap + center cream pleats
        "...rvutsfedcmn..",  # y=7: left red oilpaper + center cream + right teal tip
        "...rutstfedcqpon",  # y=8: furled pleated canopies bundled together
        "...cWWzxyWWxponm",  # y=9: bamboo rib binding ties around furled oilpaper
        "..bFrutstfedpnm.",  # y=10: back-left crock lip + umbrella bundle entering mouth
        ".bFEbrtsfedcpnBb",  # y=11: elliptical 3/4 stoneware mouth visible around umbrellas
        ".bEbbbsfedponbbb",  # y=12: dark interior well of crock + lower umbrella bases
        ".bFEDbbedponbCBb",  # y=13: front inner rim shadow + thick rolled outer rim top
        ".bGHFFEEEEEEEDCb",  # y=14: thick stoneware rolled rim front face + glaze overflow start
        "..bBGHGGDDCBBBb.",  # y=15: recessed neck under rim + pale glaze drip running down
        ".bFEGHGGHGDDCBb.",  # y=16: swelling upper shoulder of crock + glaze streams
        ".bFEGHGGHGDDCBBb",  # y=17: upper belly with pale glaze drip
        "bFEgGHGGHGgDDCBb",  # y=18: wide belly of stoneware crock + glaze drip channels
        "bFEgGHGGHGgDDCBb",  # y=19: mid belly with two glaze drip fingers (left long, right mid)
        "bFEDgGHGgGDDCBBb",  # y=20: right drip bead ends, left main drip continues down belly
        "bFEDgGHHgDDDCBBb",  # y=21: plump lower tear-drop bead on the pale glaze drip
        "bFEDDgGHgDDCCBBb",  # y=22: bottom tip of pale glaze drip on crock belly
        "bFEDDDggDDCCCBBb",  # y=23: glaze drip transition into blue stoneware body
        "bBCEDDDDDCCCBBBb",  # y=24: incised decorative band around lower crock belly
        "bFEDDDDDCCCBBBBb",  # y=25: lower belly curving inward
        ".bFEDDDCCCBBBBb.",  # y=26: tapering lower stoneware wall
        ".bEEDDDCCBBBBbb.",  # y=27: above foot ring
        ".bBCDDCCBBBBBb1.",  # y=28: stoneware base molding + right shadow start
        "..bBCCCBBBBBb01.",  # y=29: heavy stoneware foot resting on ground
        "..1bbbbbbbbb001.",  # y=30: crock bottom outline + contact shadow
        "...11000000011..",  # y=31: soft opaque contact shadow
    ]
    return render_from_grid(grid, legend)

def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-egg-carrier": (build_egg_carrier(), (32, 16)),
        "fa-umbrella-crock": (build_umbrella_crock(), (16, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")

if __name__ == "__main__":
    main()