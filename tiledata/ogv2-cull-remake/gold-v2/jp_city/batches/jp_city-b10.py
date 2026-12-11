#!/usr/bin/env python3
"""
Gold-Standard object-gen-v2 Micro-Batch: jp_city-b10 (10 items)
Hand-crafted 3/4 orthographic pixel art using locked fable-city.json palette.
Zero generic box templates; every sprite authored with dedicated pixel grids & layered detail.
"""

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "jp_city-b10_out"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal = {}
    for ramp_name, hex_list in data["ramps"].items():
        pal[ramp_name] = []
        for h in hex_list:
            h = h.lstrip("#")
            pal[ramp_name].append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255))
    return pal


PAL = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x0: int, x1: int, y: int, color):
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color):
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def grid(self, rows: list[str], legend: dict[str, tuple]):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == ".":
                    continue
                self.set(x, y, legend[ch])

    def save(self, name: str):
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-in-kr-sofa-w (16x16) — 노래방 소파 조각(서향 — 동쪽 줄)
# Seamless vertical (y=0..15), faces west (seat on left x=1..9, east backrest x=10..15).
# ---------------------------------------------------------------------------
def make_kr_sofa_w():
    c = Canvas(16, 16)
    L = {
        "K": PAL["ink"][0],       # #1a1226 crisp dark outline
        "M": PAL["maple"][0],     # #2c1024 deep maroon outline/crease
        "D": PAL["maple"][1],     # #4c1428 dark vinyl stitch crease
        "0": PAL["red"][0],       # #3a1030 deep crease shadow
        "1": PAL["red"][1],       # #641a30 dark crimson shade
        "2": PAL["red"][2],       # #8e2a30 mid-dark red vinyl
        "3": PAL["red"][3],       # #b84434 rich karaoke red vinyl
        "4": PAL["red"][4],       # #d86a44 bright vinyl crown
        "5": PAL["red"][5],       # #ee9a6a glossy specular highlight
    }
    rows = [
        ".K4443332045321K",
        ".K5433332045331K",
        ".K4333332044331K",
        ".K433D232045321K",
        ".K4333432044321K",
        ".K3333322034321K",
        ".K3222221033221K",
        ".MD1111100D211DK",
        ".K4443332045321K",
        ".K5433332045331K",
        ".K4333332044331K",
        ".K433D232045321K",
        ".K4333432044321K",
        ".K3333322034321K",
        ".K3222221033221K",
        ".MD1111100D211DK",
    ]
    c.grid(rows, L)
    c.save("jp-in-kr-sofa-w")


# ---------------------------------------------------------------------------
# 2. jp-in-kr-sofa-se (16x16) — 노래방 소파 모서리(남동)
# Connects seamlessly at y=0 to kr-sofa-w (x=1..15) and at x=0 to kr-sofa-n (y=1..15).
# East backrest (x=10..14) bends into south backrest (y=5..9, 5px top!),
# south vertical rear face + black vinyl booth plinth at y=10..15.
# ---------------------------------------------------------------------------
def make_kr_sofa_se():
    c = Canvas(16, 16)
    L = {
        "K": PAL["ink"][0],       # #1a1226 outer outline & shadow
        "D": PAL["maple"][1],     # #4c1428 dark stitch / rear deep shade
        "R": PAL["maple"][2],     # #701c2c rear crimson panel midtone
        "0": PAL["red"][0],       # #3a1030 deep crease
        "1": PAL["red"][1],       # #641a30 dark crimson shade
        "2": PAL["red"][2],       # #8e2a30 mid-dark red vinyl
        "3": PAL["red"][3],       # #b84434 rich red vinyl
        "4": PAL["red"][4],       # #d86a44 bright red vinyl highlight
        "5": PAL["red"][5],       # #ee9a6a glossy vinyl sheen
        "P": PAL["kuro"][2],      # #2f2e42 booth kick-plinth trim
        "B": PAL["kuro"][1],      # #201e30 booth kick-plinth base
    }
    rows = [
        ".K4443332045321K",
        "K45433332045331K",
        "4433D2322044331K",
        "333334221034321K",
        "000000000D34321K",
        "4554444443D4321K",
        "44433333334D321K",
        "333333333334D21K",
        "2222222222233D1K",
        "11111111111122DK",
        "DDDD1DDDDD1DDDDK",
        "2221D22221D2211K",
        "111RD1111RD11DDK",
        "PPPPBPPPPPBPPBBK",
        "BBBBBBBBBBBBBBK.",
        "KKKKKKKKKKKKKK..",
    ]
    c.grid(rows, L)
    c.save("jp-in-kr-sofa-se")


# ---------------------------------------------------------------------------
# 3. jp-in-kr-sofa-sw (16x16) — 노래방 소파 모서리(남서)
# West backrest (x=1..5) bends into south backrest (y=5..9, 5px top!),
# NE inner seat cushion (x=6..15, y=0..4), south rear face y=10..15.
# Strictly top-left lit (bright sheen on NW backrest shoulder & south crown).
# ---------------------------------------------------------------------------
def make_kr_sofa_sw():
    c = Canvas(16, 16)
    L = {
        "K": PAL["ink"][0],       # #1a1226
        "D": PAL["maple"][1],     # #4c1428
        "R": PAL["maple"][2],     # #701c2c
        "0": PAL["red"][0],       # #3a1030
        "1": PAL["red"][1],       # #641a30
        "2": PAL["red"][2],       # #8e2a30
        "3": PAL["red"][3],       # #b84434
        "4": PAL["red"][4],       # #d86a44
        "5": PAL["red"][5],       # #ee9a6a
        "P": PAL["kuro"][2],      # #2f2e42
        "B": PAL["kuro"][1],      # #201e30
    }
    rows = [
        "K4533102333444K.",
        "K55432022333454K",
        "K444320223D23344",
        "K443320122343333",
        "K44332D000000000",
        "K4433D4554444444",
        "K443D44433333333",
        "K43D333333333333",
        "K3D2222222222222",
        "KD21111111111111",
        "KDDDD1DDDDD1DDDD",
        "K2221D22221D2221",
        "K111RD1111RD111R",
        "KPPPPBPPPPPBPPPP",
        ".KBBBBBBBBBBBBBB",
        "..KKKKKKKKKKKKKK",
    ]
    c.grid(rows, L)
    c.save("jp-in-kr-sofa-sw")


# ---------------------------------------------------------------------------
# 4. jp-in-kr-front-register (16x32) — 프런트 레지(단말·마이크 바구니)
# Upright sky-blue POS terminal + cash drawer on left, woven basket with
# 2 wireless rental mics on right, karaoke reception counter body below.
# ---------------------------------------------------------------------------
def make_kr_front_register():
    c = Canvas(16, 32)
    K = PAL["ink"][0]         # #1a1226
    SH = PAL["pavement"][0]   # #2a2640

    # --- Counter lower body (y=12..30, x=1..14) ---
    c.rect(1, 12, 14, 30, K)
    c.hline(2, 15, 31, K)
    c.vline(15, 29, 30, SH)

    # 3/4 Countertop slab (y=13..17, x=2..13) — warm cream laminate
    c.rect(2, 13, 13, 16, PAL["cream"][4])   # #e4d6a8
    c.hline(2, 13, 13, PAL["cream"][3])      # back edge tone
    c.hline(2, 11, 16, PAL["cream"][5])      # #f2e8c4 lit top plane
    c.hline(2, 13, 17, PAL["cream"][6])      # #faf3dc crisp 1px front bevel
    c.hline(2, 13, 18, PAL["wood"][1])       # #33202a overhang lip shadow

    # Retro karaoke front neon/signage frieze band (y=19..21)
    c.hline(2, 13, 19, PAL["red"][4])        # #d86a44 bright red stripe
    c.hline(2, 13, 20, PAL["yellow"][4])     # #ecd060 gold pinstripe
    c.hline(2, 13, 21, PAL["red"][2])        # #8e2a30 deep crimson trim
    c.set(3, 19, PAL["red"][5])
    c.set(12, 20, PAL["yellow"][3])

    # Wood-paneled reception counter front face (y=22..28)
    c.rect(2, 22, 13, 28, PAL["wood"][4])    # #7e5536 warm walnut
    for px0, px1 in [(3, 6), (9, 12)]:
        c.rect(px0, 23, px1, 27, PAL["wood"][3])       # #633f2e recessed panel
        c.vline(px0, 23, 27, PAL["wood"][2])           # inner left shadow
        c.hline(px0, px1, 23, PAL["wood"][2])          # inner top shadow
        c.vline(px1, 24, 27, PAL["wood"][5])           # #9b6f44 catchlight
        c.hline(px0 + 1, px1, 27, PAL["wood"][5])
    c.vline(7, 22, 28, PAL["wood"][5])
    c.vline(8, 22, 28, PAL["wood"][3])
    c.vline(2, 22, 28, PAL["cedar"][4])

    # Dark recessed kickplate (y=29..30)
    c.hline(2, 13, 29, PAL["kuro"][2])
    c.hline(2, 13, 30, PAL["kuro"][0])

    # --- Cash Drawer (돈통) on left-center of countertop (x=1..8, y=9..15) ---
    c.rect(1, 9, 8, 15, K)
    c.hline(2, 7, 10, PAL["coolwhite"][4])   # #dde2e8 3/4 drawer top
    c.hline(2, 7, 11, PAL["coolwhite"][5])   # #eef2f2 drawer front bevel
    c.rect(2, 12, 7, 14, PAL["coolwhite"][2])  # #a4acbe drawer front face
    c.hline(2, 7, 12, PAL["coolwhite"][1])
    c.hline(3, 5, 13, PAL["kuro"][1])        # bill slot seam
    c.set(6, 13, PAL["steel"][6])            # silver lock cylinder
    c.hline(2, 8, 15, PAL["cream"][1])       # cast shadow onto countertop

    # --- Upright POS Screen (세운 화면 — 하늘빛, 글자 없음) (x=2..8, y=2..10) ---
    c.rect(2, 2, 8, 9, K)
    c.hline(3, 7, 3, PAL["steel"][4])        # #848a92 3/4 top edge thickness
    c.set(3, 3, PAL["steel"][5])
    c.rect(3, 4, 7, 8, PAL["glass"][5])      # #86b8c8 glowing sky-blue screen
    c.set(3, 4, PAL["glass"][6])             # #c4e0e4 diagonal glass sheen
    c.set(4, 4, PAL["glass"][6])
    c.set(3, 5, PAL["glass"][6])
    c.set(5, 5, PAL["white"][6])             # blank visual total box (no text)
    c.set(6, 5, PAL["white"][5])
    c.set(5, 6, PAL["white"][5])
    c.set(6, 6, PAL["glass"][6])
    c.hline(3, 7, 8, PAL["glass"][3])        # #346a86 bottom status bar
    c.set(7, 8, PAL["teal"][5])              # active dot
    c.set(4, 9, PAL["steel"][4])             # stand neck
    c.set(5, 9, PAL["steel"][2])

    # --- Rental Mic Basket (옆에 대여 마이크 두 개가 든 바구니) (x=8..14, y=4..15) ---
    # Shares crisp 1px outline at x=8 with POS terminal — zero thick black blob!
    # Mic 1 (left mic, red anti-roll ring): mesh ball at x=9..10, y=5..6
    c.rect(8, 4, 11, 9, K)
    c.set(9, 5, PAL["white"][6])
    c.set(10, 5, PAL["steel"][5])
    c.set(9, 6, PAL["steel"][5])
    c.set(10, 6, PAL["steel"][3])
    c.set(9, 7, PAL["red"][4])               # #d86a44 red ring
    c.set(10, 7, PAL["red"][3])
    c.set(9, 8, PAL["kuro"][3])              # dark handle
    c.set(10, 8, PAL["kuro"][1])

    # Mic 2 (right mic, yellow anti-roll ring): mesh ball at x=12..13, y=6..7
    c.rect(11, 5, 14, 9, K)
    c.set(12, 6, PAL["white"][6])
    c.set(13, 6, PAL["steel"][4])
    c.set(12, 7, PAL["steel"][5])
    c.set(13, 7, PAL["steel"][2])
    c.set(12, 8, PAL["yellow"][4])           # #ecd060 yellow ring
    c.set(13, 8, PAL["yellow"][3])

    # Woven Basket sitting on right side of counter (x=8..14, y=9..15)
    c.rect(8, 9, 14, 15, K)
    c.hline(9, 13, 10, PAL["orange"][4])     # back rim of rattan basket
    c.set(9, 10, PAL["orange"][5])
    # Dark interior + mic handles tucked inside basket opening (y=11)
    c.set(9, 11, PAL["kuro"][2])
    c.set(10, 11, PAL["wood"][1])
    c.set(11, 11, PAL["wood"][1])
    c.set(12, 11, PAL["kuro"][2])
    c.set(13, 11, PAL["orange"][3])
    # Front basket rim (y=12) + checkerboard woven front (y=13..14)
    c.hline(9, 13, 12, PAL["orange"][5])     # #f6cc7c crisp front rim
    c.set(13, 12, PAL["orange"][4])
    for bx in range(9, 14):
        c.set(bx, 13, PAL["orange"][3] if bx % 2 == 1 else PAL["wood"][3])
        c.set(bx, 14, PAL["wood"][2] if bx % 2 == 1 else PAL["orange"][2])
    c.hline(9, 13, 15, PAL["cream"][1])      # basket shadow on countertop

    c.save("jp-in-kr-front-register")


# ---------------------------------------------------------------------------
# 5. jp-in-kr-mic-stand (16x32) — 마이크 스탠드
# Heavy 3/4 elliptical cast-metal base with coiled black cable, razor-crisp
# chrome shaft with height-clutch collar, tilted wireless mic with mesh ball.
# ---------------------------------------------------------------------------
def make_kr_mic_stand():
    c = Canvas(16, 32)
    L = {
        "K": PAL["ink"][0],         # #1a1226 crisp dark outline & shadow
        "C": PAL["kuro"][0],        # #14121f black cable core
        "c": PAL["kuro"][2],        # #2f2e42 black cable/mic highlight
        "m": PAL["kuro"][3],        # #414257 mic body specular
        "1": PAL["steel"][1],       # #30303f dark cast-iron base edge
        "2": PAL["steel"][2],       # #484a58 base shadow
        "3": PAL["steel"][3],       # #646874 mid steel
        "4": PAL["steel"][4],       # #848a92 lit steel
        "5": PAL["steel"][5],       # #a8aeb0 bright silver
        "6": PAL["steel"][6],       # #cdd2d0 chrome gleam
        "W": PAL["white"][6],       # #fcfaf4 pure specular glint
        "G": PAL["green"][4],       # #68bc74 wireless mic power LED
        "R": PAL["red"][4],         # #d86a44 mic channel ring
    }
    rows = [
        "................",
        ".........KKK....",
        "........K6W5K...",
        "........K5463K..",
        ".......K65352K..",
        "......Km6432K...",
        ".....KcmR3KK....",
        "....KcGm63K.....",
        "....KCcK63K.....",
        "....KCKK63K.....",
        ".....KCK63K.....",
        "......KCc3K.....",
        "......K6cCK.....",
        "......K63CK.....",
        "......K63K......",
        ".....K1mc1K.....",
        ".....K1c21K.....",
        "......K63K......",
        "......K63K......",
        "......K63K......",
        "......K63K......",
        "......K63K......",
        "....KKK63KKK....",
        "..KK45563432KK..",
        ".K45654632cC21K.",
        "KCc443C52C3c21K.",
        "KC3cCCcCcc2212K.",
        ".KCC122332211KK.",
        "..KK11111111KKK.",
        "...KKKKKKKKKK...",
        "................",
        "................",
    ]
    c.grid(rows, L)
    c.save("jp-in-kr-mic-stand")


# ---------------------------------------------------------------------------
# 6. jp-in-kr-mirror-ball (16x32) — 미러볼
# Ceiling mount + chain + 14x14 curved-latitude mosaic disco sphere +
# organic cyan & yellow projected light sparkles around & below.
# ---------------------------------------------------------------------------
def make_kr_mirror_ball():
    c = Canvas(16, 32)
    L = {
        "K": PAL["ink"][0],         # #1a1226 outline
        "1": PAL["steel"][1],       # #30303f dark steel mount / deep limb
        "2": PAL["steel"][2],       # #484a58 shaded grid seam
        "3": PAL["steel"][3],       # #646874 lit-hemisphere grid seam
        "4": PAL["steel"][4],       # #848a92 silver facet
        "5": PAL["steel"][5],       # #a8aeb0 bright silver facet
        "6": PAL["steel"][6],       # #cdd2d0 chrome facet
        "W": PAL["white"][6],       # #fcfaf4 dazzling white sparkle
        "w": PAL["coolwhite"][5],   # #eef2f2 pale glint
        "B": PAL["glass"][6],       # #c4e0e4 ice-cyan mirror facet
        "b": PAL["glass"][5],       # #86b8c8 sky-blue mirror facet
        "d": PAL["tile"][3],        # #546a88 shaded blue-grey facet
        "D": PAL["navy"][2],        # #262e6c deep shadow facet
        "T": PAL["teal"][5],        # #a4dcc0 bright cyan-teal light dot
        "t": PAL["teal"][4],        # #6cbca0 mid teal light dot
        "s": PAL["teal"][2],        # #20706c outer teal dot
        "Y": PAL["yellow"][5],      # #f8eca0 bright yellow light dot
        "y": PAL["yellow"][4],      # #ecd060 golden yellow facet/dot
        "o": PAL["yellow"][3],      # #d4ac38 warm gold dot
        "P": PAL["pink"][4],        # #e09aa8 party pink reflection facet
    }
    rows = [
        "...KKKKKKKKKK...",
        "...K56544321K...",
        "....KK56421KK...",
        ".....KK431KK....",
        ".......K62K..Y..",
        "..t....K25K.yYo.",
        ".TWT...K61K..y..",
        "..t...KK52KK....",
        "....KK563453KK..",
        "...K5wW63b5432K.",
        "..K36Ww536B4231K",
        ".K54333333222d2K",
        ".K6WW3B62y542D1K",
        "YK5w63b525632d2K",
        "yoK334332222d21K",
        ".K5b36W52P432D1K",
        ".K43256423d22d2K",
        "..K23d2222b521K.",
        "..K43t24523d21KT",
        ".tK3d223d22D11Kt",
        "Ts.KK3d2d2D11KK.",
        "....KK121111KK..",
        "......KKKKKK.yY.",
        "..Yy............",
        "...o......Tt....",
        ".......yY..s....",
        "....tT..........",
        "............Yy..",
        "........Tt...o..",
        ".........t......",
        "................",
        "................",
    ]
    c.grid(rows, L)
    c.save("jp-in-kr-mirror-ball")


# ---------------------------------------------------------------------------
# 7. jp-in-kr-pc-desk (16x32) — PC 책상
# Horizontally tileable open-seat net-cafe PC desk: 3/4 stepped low side
# partitions (x=0..1, x=14..15), sky-blue monitor (no text) & stand at back,
# white keyboard & mouse on light-wood desktop, warm shaded knee well + PC tower.
# ---------------------------------------------------------------------------
def make_kr_pc_desk():
    c = Canvas(16, 32)
    K = PAL["ink"][0]         # #1a1226
    W1 = PAL["wood"][1]       # #33202a dark wood outline

    # --- Under-desk recessed knee space & modesty back board (y=21..30) ---
    c.rect(2, 21, 13, 29, PAL["darkwood"][2])  # #331e22 warm deep shadow cavity
    c.hline(2, 13, 21, PAL["darkwood"][0])     # #140c14 under-apron shadow
    c.hline(2, 9, 22, PAL["darkwood"][1])      # #22141c upper knee shadow
    c.rect(2, 24, 8, 27, PAL["darkwood"][3])   # #462a28 lower wood modesty panel
    c.rect(2, 28, 8, 29, PAL["darkwood"][1])   # recessed floor shadow
    c.hline(0, 15, 30, K)
    c.hline(1, 15, 31, K)

    # Compact black PC tower under right side of desk (x=9..13, y=22..29)
    c.rect(9, 22, 13, 29, K)
    c.rect(10, 22, 12, 28, PAL["kuro"][2])     # #2f2e42 front chassis
    c.vline(10, 22, 28, PAL["kuro"][3])        # left edge catchlight
    c.hline(10, 12, 23, PAL["kuro"][0])        # drive bay slot
    c.set(12, 24, PAL["glass"][5])             # #86b8c8 sky-blue power LED
    c.set(11, 26, PAL["kuro"][0])              # vent grille dots
    c.set(12, 26, PAL["kuro"][0])
    c.set(11, 27, PAL["kuro"][0])
    c.set(12, 27, PAL["kuro"][0])

    # --- 3/4 Stepped Low Side Privacy Partitions & Legs (x=0..1, x=14..15) ---
    # Back half of side partitions is higher (y=6..11), stepping down at front (y=9..19)
    c.vline(0, 6, 30, K)
    c.vline(1, 6, 19, PAL["cedar"][5])         # #d2ac78 lit inner wood
    c.set(1, 6, PAL["cedar"][6])               # back top highlight
    c.set(2, 6, K)
    c.vline(2, 7, 10, PAL["cedar"][4])         # 2px thick back partition wing
    c.set(2, 7, PAL["cedar"][6])
    c.vline(1, 20, 29, PAL["cedar"][3])        # lower left leg

    c.vline(15, 6, 30, K)
    c.vline(14, 6, 19, PAL["cedar"][4])        # right partition wood
    c.set(14, 6, PAL["cedar"][6])
    c.set(13, 6, K)
    c.vline(13, 7, 10, PAL["cedar"][3])        # 2px thick back partition wing
    c.set(13, 7, PAL["cedar"][5])
    c.vline(14, 20, 29, PAL["cedar"][2])       # lower right leg

    # --- 3/4 Light-Wood Desktop (y=11..20, x=2..13) ---
    c.hline(2, 13, 11, W1)                     # back edge outline
    c.rect(2, 12, 13, 18, PAL["cedar"][5])     # #d2ac78 warm light wood
    c.hline(2, 13, 12, PAL["cedar"][4])
    c.hline(4, 11, 14, PAL["cedar"][4])
    c.set(3, 13, PAL["cedar"][6])
    c.set(12, 13, PAL["cedar"][6])
    c.set(2, 16, PAL["cedar"][4])
    c.hline(1, 14, 19, PAL["cedar"][6])        # #e6c898 crisp 1px front lip
    c.set(14, 19, PAL["cedar"][5])
    c.hline(1, 14, 20, PAL["cedar"][3])        # #9a7048 front apron fascia

    # --- Sky-Blue Widescreen Monitor & Stand (x=3..12, y=3..13) ---
    c.hline(5, 10, 13, PAL["kuro"][1])
    c.hline(6, 9, 12, PAL["steel"][3])
    c.set(7, 11, PAL["steel"][4])
    c.set(8, 11, PAL["kuro"][1])

    c.rect(3, 3, 12, 10, K)
    c.hline(4, 11, 3, PAL["kuro"][3])          # #414257 physical top rim
    c.set(4, 3, PAL["steel"][4])
    c.rect(4, 4, 11, 8, PAL["glass"][5])       # #86b8c8 sky-blue screen
    c.set(4, 4, PAL["glass"][6])
    c.set(5, 4, PAL["glass"][6])
    c.set(4, 5, PAL["glass"][6])
    c.set(5, 5, PAL["white"][6])
    c.rect(6, 5, 9, 7, PAL["glass"][6])        # clean blank card (zero text)
    c.hline(6, 9, 5, PAL["white"][5])
    c.hline(4, 11, 8, PAL["glass"][4])         # #5490a8 taskbar strip
    c.set(4, 8, PAL["teal"][5])
    c.hline(4, 11, 9, PAL["kuro"][1])
    c.set(11, 9, PAL["green"][4])              # power LED

    # --- White Keyboard & White Mouse on front of desktop (y=15..18) ---
    c.hline(2, 9, 15, PAL["white"][6])
    c.hline(2, 9, 16, PAL["white"][5])
    for kx in (3, 5, 7, 8):
        c.set(kx, 15, PAL["coolwhite"][3])
    for kx in (3, 9):
        c.set(kx, 16, PAL["coolwhite"][3])
    c.hline(5, 7, 16, PAL["white"][6])         # white spacebar
    c.hline(2, 9, 17, PAL["coolwhite"][1])     # front edge thickness

    c.rect(10, 15, 13, 17, PAL["navy"][1])     # dark mousepad
    c.set(11, 15, PAL["white"][6])             # white mouse
    c.set(12, 15, PAL["white"][5])
    c.set(11, 16, PAL["white"][5])
    c.set(12, 16, PAL["coolwhite"][3])
    c.hline(11, 12, 17, PAL["navy"][0])

    c.save("jp-in-kr-pc-desk")


# ---------------------------------------------------------------------------
# 8. jp-in-kr-manga-island (32x32) — 만화책 양면 서가
# Standalone 2-bay double-sided manga bookcase: 3/4 top reveals opposite-side
# manga volume heads on north side + wood center spine & south top cap;
# south face has 4 deeply recessed shelves of serialized colorful manga spines
# + sturdy wooden kick-plinth base.
# ---------------------------------------------------------------------------
def make_kr_manga_island():
    c = Canvas(32, 32)
    K = PAL["ink"][0]          # #1a1226
    DW0 = PAL["darkwood"][0]   # #140c14 deep shelf cavity shadow
    DW2 = PAL["darkwood"][2]   # #331e22 recessed back shadow

    c.hline(1, 31, 31, K)
    c.rect(0, 1, 31, 30, K)

    # --- 3/4 Top Assembly (y=2..7, 7px interior + back outline = 8px deep!) ---
    c.rect(1, 2, 30, 6, PAL["cedar"][4])
    for bx0, bx1 in [(2, 14), (17, 29)]:
        c.rect(bx0, 2, bx1, 4, DW2)
        north_jackets = [
            PAL["orange"][4], PAL["orange"][4], PAL["orange"][3],
            PAL["blue"][4], PAL["blue"][3], PAL["blue"][4],
            None,
            PAL["red"][4], PAL["red"][3], PAL["red"][4],
            PAL["teal"][4], PAL["yellow"][4], PAL["pink"][4],
        ]
        pages = [PAL["cream"][5], PAL["white"][5], PAL["cream"][4]]
        for idx, x in enumerate(range(bx0, bx1 + 1)):
            jcol = north_jackets[(idx + (5 if bx0 > 10 else 0)) % len(north_jackets)]
            if jcol is None:
                c.set(x, 2, DW0)
                c.set(x, 3, DW0)
                c.set(x, 4, DW2)
            else:
                c.set(x, 2, jcol)
                pcol = pages[(x + idx) % len(pages)]
                c.set(x, 3, pcol)
                c.set(x, 4, PAL["cream"][3] if idx % 3 == 2 else pcol)

    c.hline(1, 30, 5, PAL["cedar"][5])         # top-lit central spine divider
    c.set(15, 5, PAL["cedar"][6])
    c.hline(1, 30, 6, PAL["cedar"][4])         # south top wood cap
    for gx in (4, 5, 11, 19, 20, 26):
        c.set(gx, 6, PAL["cedar"][5])
    c.hline(1, 22, 7, PAL["cedar"][6])         # crisp 1px bright front eave
    c.hline(23, 30, 7, PAL["cedar"][5])

    # --- Clean Vertical Wood Frame Posts (left x=1, center x=15..16, right x=30) ---
    c.vline(1, 2, 27, PAL["cedar"][5])
    c.vline(15, 2, 27, PAL["cedar"][5])
    c.vline(16, 2, 27, PAL["wood"][4])
    c.vline(30, 2, 27, PAL["wood"][4])

    # --- 4 Tiers of Packed Manga Spines (y=8..27) ---
    # Every tier preserves a crisp 1px dark under-shelf overhang shadow at y0!
    O4, O3, O2 = PAL["orange"][4], PAL["orange"][3], PAL["orange"][2]
    R4, R3, R2 = PAL["red"][4], PAL["red"][3], PAL["red"][2]
    B4, B3, B2 = PAL["blue"][4], PAL["blue"][3], PAL["blue"][2]
    T4, T3, T2 = PAL["teal"][4], PAL["teal"][3], PAL["teal"][2]
    Y4, Y3, Y2 = PAL["yellow"][4], PAL["yellow"][3], PAL["yellow"][2]
    G4, G3, G2 = PAL["green"][4], PAL["green"][3], PAL["green"][2]
    P4, P3, P2 = PAL["pink"][4], PAL["pink"][3], PAL["pink"][2]
    W6, W5, C5, C3 = PAL["white"][6], PAL["white"][5], PAL["cream"][5], PAL["cream"][3]
    N3, N2 = PAL["navy"][3], PAL["navy"][2]

    # (main_col, top_shade_col, obi_band_col, tall_crown_bool)
    tier_patterns = [
        # Left bay Tier 1
        [(O4, O2, W6, 0), (O3, O2, W5, 0), (O4, O2, W6, 0), (O3, O2, Y4, 0),
         (W5, C3, R4, 1), (C5, C3, R3, 1), (B4, B2, Y4, 0), (B3, B2, Y4, 0),
         (B4, B2, W6, 0), None, (R4, R2, W6, 0), (R3, R2, Y4, 0), (R4, R2, W5, 0)],
        # Right bay Tier 1
        [(T4, T2, W6, 0), (T3, T2, W5, 0), (T4, T2, Y4, 0), (Y4, Y2, R4, 0),
         (Y3, Y2, R3, 0), (P4, P2, W6, 1), (P3, P2, W5, 1), (P4, P2, W6, 1),
         (N3, N2, Y4, 0), (B3, B2, W5, 0), (W6, C3, B4, 0), (C5, C3, B3, 0), (G4, G2, W6, 0)],
        # Left bay Tier 2
        [(B4, B2, W6, 0), (B3, B2, W5, 0), (B4, B2, W6, 1), (B3, B2, R4, 1),
         (Y4, Y2, R4, 0), (Y3, Y2, R3, 0), (Y4, Y2, R4, 0), (G4, G2, W6, 0),
         (G3, G2, Y4, 0), (W6, C3, R4, 0), (C5, C3, B4, 0), (O4, O2, W6, 0), (O3, O2, W5, 0)],
        # Right bay Tier 2
        [(R4, R2, Y4, 0), (R3, R2, Y4, 0), (R4, R2, W6, 0), (R3, R2, W5, 0),
         None, (W6, C3, T4, 0), (C5, C3, T3, 0), (W5, C3, R4, 0),
         (O4, O2, Y4, 1), (O3, O2, W6, 1), (O4, O2, Y4, 0), (T4, T2, W6, 0), (T3, T2, W5, 0)],
        # Left bay Tier 3
        [(P4, P2, W6, 0), (P3, P2, Y4, 0), (P4, P2, W6, 0), (W6, C3, N3, 0),
         (C5, C3, N3, 0), (W5, C3, R4, 0), (T4, T2, Y4, 1), (T3, T2, W6, 1),
         (T4, T2, Y4, 0), (R4, R2, W6, 0), (R3, R2, W5, 0), (Y4, Y2, B4, 0), (Y3, Y2, B3, 0)],
        # Right bay Tier 3
        [(G4, G2, W6, 0), (G3, G2, W5, 0), (G4, G2, Y4, 0), (B4, B2, W6, 0),
         (B3, B2, R4, 0), (B4, B2, W6, 0), (B3, B2, Y4, 0), (O4, O2, W6, 0),
         (O3, O2, W5, 0), None, (C5, C3, R3, 1), (W6, C3, R4, 1), (P3, P2, W5, 0)],
        # Left bay Tier 4 (consistent overhang shadow at y=23 too!)
        [(N3, N2, Y4, 0), (B3, B2, Y4, 0), (N3, N2, W6, 0), (R4, R2, W6, 1),
         (R3, R2, Y4, 1), (W6, C3, B4, 0), (C5, C3, R3, 0), (O4, O2, W6, 0),
         (O3, O2, Y4, 0), (O4, O2, W5, 0), (G4, G2, W6, 1), (G3, G2, Y4, 1), (Y4, Y2, R3, 0)],
        # Right bay Tier 4
        [(W6, C3, B4, 0), (C5, C3, B3, 0), (W5, C3, B4, 0), (Y4, Y2, R4, 0),
         (Y3, Y2, R3, 0), (T4, T2, W6, 1), (T3, T2, Y4, 1), (R4, R2, W6, 0),
         (R3, R2, W5, 0), (R4, R2, Y4, 0), (B4, B2, W6, 0), (B3, B2, W5, 0), (N3, N2, Y4, 0)],
    ]

    shelf_tops = [8, 13, 18, 23]
    for t_idx, y0 in enumerate(shelf_tops):
        y_board = y0 + 4
        c.hline(2, 14, y_board, PAL["cedar"][5])
        c.hline(17, 29, y_board, PAL["cedar"][4])
        c.set(2, y_board, PAL["cedar"][6])
        c.set(17, y_board, PAL["cedar"][5])

        for bay_idx, bx0 in enumerate((2, 17)):
            pat = tier_patterns[t_idx * 2 + bay_idx]
            for i, spec in enumerate(pat):
                x = bx0 + i
                c.set(x, y0, DW0)
                if spec is None:
                    c.vline(x, y0, y0 + 3, DW0)
                    c.set(x, y0 + 3, DW2)
                else:
                    main_col, shade_col, band_col, is_tall = spec
                    if is_tall:
                        # Tall aizoban crown still shaded under shelf overhang
                        c.set(x, y0, shade_col)
                        c.set(x, y0 + 1, band_col)
                        c.set(x, y0 + 2, main_col)
                        c.set(x, y0 + 3, main_col)
                    else:
                        c.set(x, y0 + 1, band_col if (i % 2 == 0) else main_col)
                        c.set(x, y0 + 2, main_col)
                        c.set(x, y0 + 3, band_col if (i % 2 == 1) else main_col)

    # --- Sturdy Kick-Plinth Base (아래 받침, y=28..29) ---
    c.hline(1, 30, 28, PAL["wood"][2])
    c.hline(2, 29, 29, PAL["wood"][4])
    c.set(1, 29, PAL["wood"][3])
    c.set(30, 29, PAL["wood"][2])
    c.set(15, 29, PAL["cedar"][4])
    c.set(16, 29, PAL["wood"][3])

    c.save("jp-in-kr-manga-island")


# ---------------------------------------------------------------------------
# 9. jp-in-laundry-rack (32x32) — 빨래 건조대
# Folding 3/4 stainless-steel gull-wing X-leg drying rack (2x1 footprint)
# with crisp open air below hanging clothes, grounded drop shadows on floor,
# collared blue shirt on hanger + coral towel on back bar, white towel +
# striped mint-green tee + yellow hand towel clipped to front bar.
# ---------------------------------------------------------------------------
def make_laundry_rack():
    c = Canvas(32, 32)
    K = PAL["ink"][0]          # #1a1226 crisp dark outline & contact shadow
    SH = PAL["pavement"][0]    # #2a2640 cast floor shadow
    S1 = PAL["steel"][1]       # #30303f dark metal outline
    S2 = PAL["steel"][2]       # #484a58 shaded back tube
    S3 = PAL["steel"][3]       # #646874 mid steel tube
    S5 = PAL["steel"][5]       # #a8aeb0 bright front steel tube
    S6 = PAL["steel"][6]       # #cdd2d0 chrome gleam

    def draw_line(x0, y0, x1, y1, col):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            c.set(x, y, col)

    # --- Grounded Floor Cast Shadows (y=28..29, leaving y=25..27 open air!) ---
    c.hline(8, 14, 28, SH)
    c.hline(9, 13, 29, SH)
    c.hline(16, 22, 28, SH)
    c.hline(17, 21, 29, SH)

    # --- Lower Back Tie-Rod (y=24) & Back Frame Tubes ---
    c.hline(4, 27, 24, S2)
    # Left back leg: (3, 7) -> (4, 24)
    draw_line(2, 7, 3, 24, S1)
    draw_line(3, 7, 4, 24, S3)
    # Right back leg: (28, 7) -> (27, 24)
    draw_line(28, 7, 27, 24, S3)
    draw_line(29, 7, 28, 24, S1)

    # --- Top Back Horizontal Rail (y=6) & Middle Drying Rod (y=9) ---
    c.hline(3, 28, 5, S1)
    c.hline(3, 28, 6, S5)
    c.hline(3, 28, 9, S3)

    # --- BACK RAIL LAUNDRY ---
    # 1) Back-left: Light-blue collared shirt on hanger (x=5..12, y=3..20)
    c.set(8, 3, S5)
    c.set(9, 3, S1)
    c.set(8, 4, S5)
    c.hline(6, 10, 5, PAL["white"][6])
    c.rect(5, 6, 12, 20, K)
    c.rect(6, 6, 11, 19, PAL["blue"][4])
    c.rect(4, 7, 5, 13, K)
    c.vline(5, 7, 12, PAL["blue"][5])
    c.vline(6, 7, 19, PAL["blue"][5])
    c.vline(11, 7, 19, PAL["blue"][3])
    c.set(7, 6, PAL["white"][6])
    c.set(8, 7, PAL["blue"][2])
    c.set(9, 6, PAL["white"][5])
    c.vline(8, 8, 19, PAL["coolwhite"][5])

    # 2) Back-right: Coral-pink towel draped over back bar (x=19..25, y=5..19)
    c.rect(19, 5, 25, 19, K)
    c.hline(20, 24, 5, PAL["pink"][5])
    c.rect(20, 6, 24, 18, PAL["pink"][4])
    c.vline(20, 6, 18, PAL["pink"][5])
    c.vline(22, 8, 18, PAL["pink"][3])
    c.vline(24, 6, 18, PAL["pink"][3])
    c.hline(20, 24, 17, PAL["pink"][2])

    # --- 3/4 Side Gull-Wing End Bars & Clean X-Legs ---
    # Left 3/4 top side bar (3,6) -> (5,12)
    draw_line(2, 6, 4, 12, K)
    draw_line(3, 6, 5, 12, S6)
    # Right 3/4 top side bar (28,6) -> (26,12)
    draw_line(28, 6, 26, 12, S5)
    draw_line(29, 6, 27, 12, K)

    # Left front vertical/X-leg assembly + crisp 3/4 floor runner (3,24)->(6,28)
    c.vline(4, 13, 27, K)
    c.vline(5, 13, 27, S6)
    c.vline(6, 13, 27, K)
    draw_line(3, 24, 5, 28, S5)
    draw_line(3, 25, 6, 29, K)
    c.set(3, 24, PAL["blue"][3])               # back rubber foot cap
    c.set(5, 28, PAL["blue"][4])               # front rubber foot cap
    c.set(5, 20, PAL["blue"][4])               # folding hinge joint

    # Right front vertical/X-leg assembly + crisp 3/4 floor runner (28,24)->(26,28)
    c.vline(25, 13, 27, K)
    c.vline(26, 13, 27, S5)
    c.vline(27, 13, 27, K)
    draw_line(28, 24, 26, 28, S5)
    draw_line(28, 25, 25, 29, K)
    c.set(28, 24, PAL["blue"][3])
    c.set(26, 28, PAL["blue"][4])
    c.set(26, 20, PAL["blue"][4])

    # --- Top Front Horizontal Rail (y=11..12) ---
    c.hline(4, 27, 11, K)
    c.hline(5, 26, 12, S6)
    c.hline(5, 26, 13, K)

    for jx, jy in [(3, 6), (28, 6), (5, 12), (26, 12)]:
        c.set(jx, jy, PAL["blue"][4])
        if jy == 12:
            c.set(jx, 11, PAL["blue"][5])

    # --- FRONT RAIL LAUNDRY ---
    # 3) Front-left: Crisp White Bath Towel with Blue Stripe (x=8..14, y=10..24)
    c.rect(8, 11, 14, 24, K)
    c.hline(9, 13, 11, PAL["white"][6])
    c.rect(9, 12, 13, 23, PAL["white"][5])
    c.vline(9, 12, 23, PAL["white"][6])
    c.vline(11, 14, 23, PAL["coolwhite"][3])
    c.vline(13, 12, 23, PAL["coolwhite"][2])
    c.hline(9, 13, 21, PAL["blue"][4])
    c.hline(9, 13, 23, PAL["coolwhite"][4])
    c.set(9, 10, PAL["red"][4])
    c.set(9, 11, PAL["red"][3])
    c.set(13, 10, PAL["yellow"][4])
    c.set(13, 11, PAL["yellow"][3])

    # 4) Front-right: Fresh Mint-Green & Cream Striped Tee/Towel (x=16..22, y=10..23)
    c.rect(16, 11, 22, 23, K)
    for ty in range(11, 23):
        is_stripe = ((ty - 11) // 2) % 2 == 1
        if is_stripe:
            c.hline(17, 21, ty, PAL["cream"][5])
            c.set(17, ty, PAL["cream"][6])
            c.set(21, ty, PAL["cream"][3])
        else:
            c.hline(17, 21, ty, PAL["midori"][5])
            c.set(17, ty, PAL["midori"][6])
            c.set(21, ty, PAL["midori"][4])
    c.vline(19, 13, 22, PAL["midori"][4])
    c.set(17, 10, PAL["teal"][5])
    c.set(17, 11, PAL["teal"][4])
    c.set(21, 10, PAL["orange"][4])
    c.set(21, 11, PAL["orange"][3])

    # 5) Right side small yellow hand-towel clipped near end (x=23..25, y=10..17)
    c.rect(23, 11, 25, 17, K)
    c.vline(24, 11, 16, PAL["yellow"][5])
    c.set(24, 15, PAL["orange"][4])
    c.set(24, 10, PAL["red"][4])

    c.save("jp-in-laundry-rack")


# ---------------------------------------------------------------------------
# 10. jp-in-mc-railing (16x16) — 외복도 난간(허리벽 + 철 난간)
# Horizontally seamless (x=0..15) south outer edge of mansion exterior corridor:
# y=0..2: inner drainage gutter (dark channel + iron grate dots)
# y=3..6: steel handrail + vertical iron bars with sky-blue gleaming between
# y=7..10: 4px 3/4 concrete parapet top coping cap + 1px front lip
# y=11..15: concrete waist-wall exterior front face + weathered joints
# ---------------------------------------------------------------------------
def make_mc_railing():
    c = Canvas(16, 16)
    L = {
        "K": PAL["ink"][0],         # #1a1226 dark outline / deep trench
        "A": PAL["asphalt"][0],     # #1c1a2c dark drainage channel
        "a": PAL["asphalt"][2],     # #3a3848 gutter grate slot
        "g": PAL["steel"][4],       # #848a92 metallic drain grate dot / post lit
        "R": PAL["steel"][6],       # #cdd2d0 bright top steel handrail
        "r": PAL["steel"][5],       # #a8aeb0 mid-bright handrail joint
        "P": PAL["steel"][1],       # #30303f dark iron baluster bar
        "S": PAL["glass"][5],       # #86b8c8 upper sky-blue between bars
        "s": PAL["glass"][6],       # #c4e0e4 lower bright sky-blue horizon
        "6": PAL["concrete"][6],    # #e6e2d0 bright concrete coping front lip
        "5": PAL["concrete"][5],    # #cdc8ba concrete coping 3/4 top
        "4": PAL["concrete"][4],    # #b0aaa6 coping grain / curb
        "3": PAL["concrete"][3],    # #908a94 concrete wall front lit
        "2": PAL["concrete"][2],    # #706a80 concrete wall midtone / post shadow
        "1": PAL["concrete"][1],    # #544c68 drip shadow / joint seam
        "0": PAL["concrete"][0],    # #3a3452 deep concrete drip crease
    }
    rows = [
        "3444444434444444",
        "AAgAaAgAPAAgAaAg",
        "KKKKKKKKKKKKKKKK",
        "RRRRRRRRrRRRRRRR",
        "SPSSSPSgPSSSSPSS",
        "sPsssPsgPssssPss",
        "sPsssPsgPssssPss",
        "3P233P2PP2333P23",
        "4525452532545525",
        "4545554555555455",
        "4666666656666666",
        "0111111101111111",
        "1333233313323332",
        "1232223212223222",
        "1221222102212212",
        "KKKKKKKKKKKKKKKK",
    ]
    c.grid(rows, L)
    c.save("jp-in-mc-railing")


def main():
    make_kr_sofa_se()
    make_kr_sofa_sw()
    make_kr_sofa_w()
    make_kr_front_register()
    make_kr_mic_stand()
    make_kr_mirror_ball()
    make_kr_pc_desk()
    make_kr_manga_island()
    make_laundry_rack()
    make_mc_railing()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
