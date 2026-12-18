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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(hex_str):
    r, g, b = hex_to_rgb(hex_str)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def render_grid(width, height, rows, cmap):
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, raw_row in enumerate(rows):
        row = raw_row.replace(" ", "")
        if len(row) != width:
            raise ValueError(f"Row {y} width {len(row)} != {width}: {row!r}")
        x = 0
        while x < width:
            ch = row[x]
            x_end = x
            while x_end + 1 < width and row[x_end + 1] == ch:
                x_end += 1
            if ch != ".":
                if ch not in cmap:
                    raise KeyError(f"Unknown symbol {ch!r} at ({x}, {y})")
                rgba = hex_to_rgba(cmap[ch])
                if x_end > x:
                    draw.rectangle([x, y, x_end, y], fill=rgba)
                else:
                    draw.point((x, y), fill=rgba)
            x = x_end + 1
    return img


def draw_snowdrop_pom_cap():
    cmap = {
        "s": PALETTE["pavement"][0],
        "z": PALETTE["pavement"][1],
        "W": PALETTE["white"][0],
        "w": PALETTE["white"][1],
        "v": PALETTE["white"][2],
        "u": PALETTE["white"][4],
        "y": PALETTE["white"][5],
        "Y": PALETTE["white"][6],
        "R": PALETTE["red"][0],
        "1": PALETTE["red"][1],
        "2": PALETTE["red"][2],
        "3": PALETTE["red"][3],
        "4": PALETTE["red"][4],
        "5": PALETTE["red"][5],
        "C": PALETTE["cream"][0],
        "a": PALETTE["cream"][1],
        "b": PALETTE["cream"][2],
        "c": PALETTE["cream"][3],
        "d": PALETTE["cream"][4],
        "e": PALETTE["cream"][5],
        "f": PALETTE["cream"][6],
    }
    rows = [
        ".... .WWW WWW. ....",
        ".... WYYy yuuW ....",
        "...W YYyu yuuv W...",
        "...W Yyuu vvvw W...",
        "..R4 Wuvv vwwW 2R..",
        "..R5 4WWW WWW2 1R..",
        "..R5 4311 1122 1R..",
        "..R4 5343 3231 2R..",
        "..R3 4232 2121 1R..",
        ".CeC 4332 3121 CcC.",
        ".Cfe CCCC CCCC dcC.",
        ".Ced ffee dddc baC.",
        ".Cdc dcdc bcba baC.",
        ".CCc dcdc bcba bCC.",
        "..zC CCCC CCCC Cs..",
        "...z ssss ssss z...",
    ]
    return render_grid(16, 16, rows, cmap)


def draw_ice_festival_skate_statue():
    cmap = {
        "s": PALETTE["pavement"][0],
        "z": PALETTE["pavement"][1],
        "G": PALETTE["glass"][0],
        "1": PALETTE["glass"][1],
        "2": PALETTE["glass"][2],
        "3": PALETTE["glass"][3],
        "4": PALETTE["glass"][4],
        "5": PALETTE["glass"][5],
        "6": PALETTE["glass"][6],
        "T": PALETTE["tile"][0],
        "a": PALETTE["tile"][1],
        "b": PALETTE["tile"][2],
        "c": PALETTE["tile"][3],
        "d": PALETTE["tile"][4],
        "e": PALETTE["tile"][5],
        "f": PALETTE["tile"][6],
        "g": PALETTE["coolwhite"][4],
        "h": PALETTE["coolwhite"][5],
    }
    rows = [
        ".... .... .... .... .... .... .... ....",
        ".... .... GGGG GG.. .... .... .... ....",
        ".... ..GG 6655 54GG .... .... .... ....",
        ".... .G6G 1112 2334 G... .... .... ....",
        ".... .G61 1122 2334 G... .... .... ....",
        ".... .G56 6665 5543 G... .... .... ....",
        ".... .G45 4433 3222 G... .... .... ....",
        ".... .G32 2221 1123 5G.. .... .... ....",
        ".... .G45 5644 3326 65G. .... .... ....",
        ".... .G45 5643 3224 544G .... .... ....",
        ".... GG45 5543 3323 6665 GG.. .... ....",
        ".... G455 4433 3224 5545 665G .... ....",
        ".... G454 4333 2234 4666 6654 G... ....",
        ".... G344 4332 2234 4555 5443 G.GG G...",
        ".... G343 3322 2123 3443 3322 G.G6 65G.",
        ".... G233 2211 1122 3332 221G ..GG 64G.",
        ".... .G44 3321 1123 3322 21G. ...G 64G.",
        ".... .GGG 32GG GGGG GG43 GG.. ..G6 4G..",
        ".... ..G4 32G. .... .G43 G... .G64 G...",
        "...G GGG4 32G. .... .G43 G..G 653G ....",
        "...G 6544 32G. .... .G43 3GG6 53G. ....",
        "...T GGG5 544G GGGG G455 5653 GTTT T...",
        "..Th hggG 6655 6655 5443 3GGG ggff eT..",
        "..Th hgfG GGGG GGGG GGGG Ggff cccf eT..",
        "..Th hhgg gffd ddff ffgg ggff ffee eT..",
        "..Tg hhhg gggh ggff fgff ffee eedd dT..",
        "..Te egde ddbd dfdd ccdc bccc cbbb aT..",
        "..Td eedd dcbd ddcc cccc bcbb bbba aT..",
        "..Tc ddcc ccbc ccbb bbbb abba aaaa aT..",
        "..zT TTTT TTTT TTTT TTTT TTTT TTTT Ts..",
        "...z ssss ssss ssss ssss ssss ssss z...",
        ".... .... .... .... .... .... .... ....",
    ]
    return render_grid(32, 32, rows, cmap)


def draw_fur_hooded_chair():
    cmap = {
        "s": PALETTE["pavement"][0],
        "z": PALETTE["pavement"][1],
        "B": PALETTE["blue"][0],
        "1": PALETTE["blue"][1],
        "2": PALETTE["blue"][2],
        "3": PALETTE["blue"][3],
        "4": PALETTE["blue"][4],
        "5": PALETTE["blue"][5],
        "C": PALETTE["cream"][0],
        "a": PALETTE["cream"][1],
        "b": PALETTE["cream"][2],
        "c": PALETTE["cream"][3],
        "d": PALETTE["cream"][4],
        "e": PALETTE["cream"][5],
        "f": PALETTE["cream"][6],
        "R": PALETTE["red"][0],
        "m": PALETTE["red"][1],
        "n": PALETTE["red"][2],
        "o": PALETTE["red"][3],
        "p": PALETTE["red"][4],
        "q": PALETTE["red"][5],
        "W": PALETTE["cedar"][0],
        "u": PALETTE["cedar"][2],
        "v": PALETTE["cedar"][3],
        "w": PALETTE["cedar"][4],
        "x": PALETTE["cedar"][5],
        "y": PALETTE["cedar"][6],
    }
    rows = [
        ".... .... .... .... .... .... .... ....",
        ".... .... ..BB BBBB BBBB .. .... ....".replace(" .. ", "....") if False else ".... .... ..BB BBBB BB.. .... .... ....",
        ".... ...B BB44 4443 3332 22BB B... ....",
        ".... .BB4 5555 4443 3332 2221 BB.. ....",
        ".... B455 5554 4443 3332 2222 211B ....",
        "...B 4555 5354 4443 3332 2212 2211 B...",
        "...B 4555 5355 4443 3332 2212 2211 B...",
        "..B3 4555 4244 4433 3332 2212 2211 1B..",
        "..B3 4455 4244 4333 3322 2212 2111 1B..",
        "..B3 4444 3244 3333 3222 2112 2111 1B..",
        "..B3 4443 3233 3332 2222 2112 1111 1B..",
        "..B3 3443 3CCC CCCC CCCC CCC1 1111 1B..",
        "..B3 343C Cffe efee eedd dccC C111 1B..",
        "..B3 3CCf feff eeed dedc ddcb bCC1 1B..",
        "..B3 Cffe feed eddc cdcb cbba bbaC 1B..",
        "..B3 Cffe edcC CCCC CCCC CCCb bbaC 1B..",
        "..B3 Cffe dcCC RRmm mmRR CCcb baaC 1B..",
        "..BC ffed cCRm mmmm mmmm mRCc bbaa CB..",
        "..BC feed cCmm nnnn nnmm mmCc bbaa CB..",
        "..B4 Cfed cCmn omoo oomn mmCd cbaC 1B..",
        "..BC ffed cCno pmoo oomn nmCd cbba CB..",
        "..BC eddc bCno ppoo oonn nmCc bbaa CB..",
        "..B3 Cfed cCmn onmo onmn mmCd cbaC 1B..",
        "..BC ffed cCno ppoo ooon nmCd cbba CB..",
        "..BC eddc bCno ppoo oonn nmCc bbaa CB..",
        "..B3 Cfed cCmm nnnn nnmm mmCd cbaC 1B..",
        "..BC feed cCno pppp ooon nnCd cbba CB..",
        "..BC eddc bCop pqpo popo onCc bbaa CB..",
        "..B3 Cffe dcCo ppqp ppoo onCd cbaC 1B..",
        "..B3 Cfed cbCp pnqp ponp oCdc baaC 1B..",
        "..B3 3Cfe dcCC qqqp ppoo CCdc baC1 1B..",
        "..B3 3Ced cbCC qqpp pooo CCcb aaC1 1B..",
        "..B3 32CC CCCp ppoo oonn nCCC CC21 1B..",
        "..B3 3221 11Ro popo nonn mR11 1211 1B..",
        "..B3 3322 22Ro nonn mnmm mR22 2111 1B..",
        "..B2 3322 22Rn mmmm mmmm mR22 1111 1B..",
        "..B2 2322 222R RRRR RRRR R222 1111 1B..",
        "..B2 3332 2211 1111 1111 1122 2111 1B..",
        "..B3 3443 3333 3222 2222 2222 1111 1B..",
        "...B 2222 2221 1111 1111 1111 1111 B...",
        "...B BBBB BBBB BBBB BBBB BBBB BBBB B...",
        ".... .Wwx wuW. .... .... .Wwx wuW. ....",
        ".... .Wyx xvW. .... .... .Wyx wvW. ....",
        ".... .Wyv xwW. .... .... .Wxw vuW. ....",
        ".... .Wyx wvW. .... .... .Wxw wuW. ....",
        ".... zWWW WWWz .... .... zWWW WWWz ....",
        ".... .zss sssz zzzz zzzz zsss ssz. ....",
        ".... .... .... .... .... .... .... ....",
    ]
    return render_grid(32, 48, rows, cmap)


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowdrop-pom-cap", (16, 16), draw_snowdrop_pom_cap()),
        ("fa-ice-festival-skate-statue", (32, 32), draw_ice_festival_skate_statue()),
        ("fa-fur-hooded-chair", (32, 48), draw_fur_hooded_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()