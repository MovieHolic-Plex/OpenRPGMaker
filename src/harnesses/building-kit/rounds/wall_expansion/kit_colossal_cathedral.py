"""Colossal Fortress, Gothic Cathedral & Arcane Observatory modular pixel-art kits (fantasy-kingdom).

Standalone module authoring 7 modular building-kit sets strictly locked to
harness-data/building-kit/fantasy-kingdom/palette.json (53 colors, ZERO pure-black,
100% binary alpha):
  1. wall.castle.mega_gate       -> cand_wall_castle_mega_gate(pal)       (80x32, 1F cyclopean wall & mega-gate)
  2. wall.castle.buttress        -> cand_wall_castle_buttress(pal)        (80x32, flush 2F/3F stepped buttress wall)
  3. roof.castle.crenel.grand    -> cand_roof_castle_crenel_grand(pal)    (48x48, end=1, royal banner battlement roof)
  4. wall.cathedral.rose         -> cand_wall_cathedral_rose(pal)         (80x32, 1F Gothic cathedral stained-glass wall)
  5. wall.cathedral.rose.upper   -> cand_wall_cathedral_rose_upper(pal)   (80x32, flush 2F/3F Gothic rose-window clerestory)
  6. wall.arcane.rune            -> cand_wall_arcane_rune(pal)            (80x32, 1F indigo-silver arcane rune tower wall)
  7. wall.arcane.rune.upper      -> cand_wall_arcane_rune_upper(pal)      (80x32, flush 2F/3F arcane observatory upper wall)
"""
from __future__ import annotations

import os
import sys

_BK_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', 'src', 'harnesses', 'building-kit')
)
if _BK_DIR not in sys.path:
    sys.path.insert(0, _BK_DIR)

import dot  # noqa: E402

THEME = 'fantasy-kingdom'
ROUND = 'sixty-four-buildings-kitA'
WAVE = 'colossal-cathedral'


def _resolve_color(pal, ramp: str, tone: int) -> tuple[int, int, int]:
    """Resolve (ramp, tone) from passed palette dict (or default fantasy-kingdom palette) with zero hex literals."""
    if pal is None:
        return dot.C(THEME, ramp, tone)
    ramps = pal['ramps'] if isinstance(pal, dict) and 'ramps' in pal else pal
    seq = ramps[ramp]
    idx = len(seq) + tone if tone < 0 else min(tone, len(seq) - 1)
    val = seq[idx]
    if isinstance(val, str):
        return dot.hx(val)
    return tuple(int(v) for v in val[:3])


def _legend(pal, **mapping) -> dict[str, tuple[int, int, int]]:
    return {k: _resolve_color(pal, r, t) for k, (r, t) in mapping.items()}


def _wall_schema(item_id: str, title: str, brief: str, accept: list[str], extra_ramps: list[str]) -> dict:
    return {
        'id': item_id,
        'wave': 'wall',
        'kind': 'set',
        'title': title,
        'size': [5, 2],
        'layer': 'lower',
        'walk': 'X 막힘 · 문 칸만 o',
        'brief': brief,
        'accept': accept,
        'extraRamps': extra_ramps,
        'pieces': [
            {'id': 'l', 'role': 'l', 'title': '왼끝(귀틀돌·부벽)', 'at': [0, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'm', 'role': 'm', 'title': '가운데(반복)', 'at': [1, 0], 'size': [1, 2], 'kind': 'wall', 'tileable': 'x'},
            {'id': 'w', 'role': 'w', 'title': '창 칸', 'at': [2, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'd', 'role': 'd', 'title': '대문 칸', 'at': [3, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'r', 'role': 'r', 'title': '오른끝(귀틀돌·부벽)', 'at': [4, 0], 'size': [1, 2], 'kind': 'wall'},
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'w', 'x'],
            ['w', 'm', 'x'],
            ['m', 'd', 'x'],
            ['d', 'm', 'x'],
            ['w', 'd', 'x'],
            ['d', 'w', 'x'],
            ['l', 'w', 'x'],
            ['w', 'r', 'x'],
            ['m', 'r', 'x'],
            ['l', 'd', 'x'],
            ['d', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
    }


def _crenel_roof_schema(item_id: str, title: str, brief: str, accept: list[str], extra_ramps: list[str]) -> dict:
    return {
        'id': item_id,
        'wave': 'roof',
        'kind': 'set',
        'title': title,
        'size': [3, 3],
        'end': 1,
        'layer': 'upper',
        'walk': '★ 사람 뒤로 지나감(그림이 사람 위)',
        'brief': brief,
        'accept': accept,
        'extraRamps': extra_ramps,
        'pieces': [
            {
                'id': 'l', 'role': 'l', 'title': '왼끝 왕립 군기 대흉벽',
                'at': [0, 0], 'size': [1, 3], 'kind': 'roof', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'm', 'role': 'm', 'title': '가운데 왕립 군기 대흉벽(반복)',
                'at': [1, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'r', 'role': 'r', 'title': '오른끝 왕립 군기 대흉벽',
                'at': [2, 0], 'size': [1, 3], 'kind': 'roof', 'qTopRow': False, 'qMin': 0.72,
            },
        ],
        'joins': [
            ['l', 'm', 'x'],
            ['m', 'm', 'x'],
            ['m', 'r', 'x'],
            ['l', 'r', 'x'],
        ],
    }


# ============================================================================
# 1. wall.castle.mega_gate — 초거대 성벽·대성문 기단벽 (80x32, 1F)
# ============================================================================
def cand_wall_castle_mega_gate(pal=None):
    """Massive cyclopean fortified curtain-wall stone, battered corner buttresses, cross-slit, and torch-lit mega-gate."""
    leg = _legend(
        pal,
        # Cyclopean stone, ashlar & cobble ramps (all outer tones > INK_LUMA)
        z=('ashlar', 0),  # deep cyclopean mortar & grounded plinth base
        q=('cobble', 0),  # dark green-slate weathered talus shadow
        s=('stone', 0),   # dark mortar & overhang groove
        t=('stone', 1),   # dark battered talus stone
        a=('ashlar', 1),  # drafted margin shadow
        b=('cobble', 1),  # weathered lower block bevel
        c=('stone', 2),   # cool stone shadow bevel
        d=('ashlar', 3),  # weathered mid cyclopean stone
        e=('stone', 3),   # mid-light dressed stone
        f=('ashlar', 5),  # raised pillowed stone face
        g=('stone', 4),   # sunlit chiseled stone highlight
        h=('stone', 5),   # crisp specular keystone / coping glint
        # Recessed slit & portcullis forged iron
        i=('iron', 0),    # deep gatehouse cavern & cruciform slit void
        j=('iron', 2),    # dark forged iron bar
        k=('iron', 3),    # mid steel bar
        l=('iron', 4),    # sunlit portcullis bar & spike (#848a92)
        m=('iron', 5),    # specular steel rivet & spike tip (#a8aeb0)
        # Twin wall-brazier gold torches
        r=('roof', 1),    # crimson-ember flame tip
        p=('roof', 2),    # bronze sconce bowl & warm stone bounce
        y=('roof', 3),    # rich amber flame (#c97a33)
        o=('roof', 4),    # gleaming golden torch core (#f0df97)
        # Swung-back heavy oak gate leaves inside mega-arch
        u=('timber', 1),  # dark oak inner jamb
        v=('wood', 1),    # deep oak shadow
        w=('wood', 3),    # warm oak leaf edge
    )

    # 3 monumental cyclopean megalith courses across y=3..23 (heights 7, 7, 7) + heavy battered talus y=24..31
    courses = [(3, 7), (10, 7), (17, 7)]

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_cyclopean(xx: int, yy: int) -> str:
        # Heavy projecting stone string-course & upper shadow groove y=0..2
        if yy == 0:
            return 'z' if xx % 8 in (3, 7) else 's'
        if yy == 1:
            return 'a' if xx % 8 == 7 else 'c'
        if yy == 2:
            return 'e' if xx in (5, 13) else ('h' if xx % 8 in (0, 1, 2, 7) else 'g')

        # Monumental sloped cyclopean battered talus plinth y=24..31
        if yy == 24:
            # Projecting battered water-table bevel
            return 'f' if xx in (5, 13) else ('h' if xx % 8 in (0, 1, 6, 7) else 'g')
        if yy == 25:
            return 'd' if xx in (5, 13) else ('g' if xx % 8 in (0, 1, 7) else 'f')
        if yy == 26:
            return 'a' if xx in (5, 13) else ('e' if xx % 4 in (0, 1, 3) else 'd')
        if yy == 27:
            return 's' if xx in (2, 10) else 'b'
        if yy == 28:
            return 'a' if xx in (2, 10) else ('d' if xx % 4 in (0, 1, 3) else 'c')
        if yy == 29:
            return 'q' if xx in (2, 10) else ('b' if xx % 4 in (0, 1, 3) else 'a')
        if yy == 30:
            return 'z' if xx in (2, 10) else 't'
        if yy == 31:
            return 'z'

        ci, ry, ch = course_info(yy)
        # Wide cyclopean 8px megaliths with staggered vertical joints away from x=15 -> x=0 seam!
        joints = (5, 13) if ci % 2 == 0 else (2, 10)
        left_hi = tuple((jv + 1) % 16 for jv in joints)
        right_sh = tuple((jv - 1) % 16 for jv in joints)

        # Deep chiseled horizontal bed joint
        if ry == ch - 1:
            return 'z' if xx in joints else 's'
        # Vertical drafted mortar joint
        if xx in joints:
            return 's' if ry == 0 else 'a'
        # Drafted top chisel margin
        if ry == 0:
            if xx in left_hi:
                return 'h'
            if xx in right_sh:
                return 'e'
            return 'g'
        # Drafted bottom shadow bevel
        if ry == ch - 2:
            if xx in right_sh:
                return 'a'
            return 'b' if xx not in left_hi else 'c'
        # Raised pillowed boss center of each cyclopean megalith (ry=1..4)
        if xx in left_hi:
            return 'g' if ry <= 2 else 'f'
        if xx in right_sh:
            return 'c' if ry >= 3 else 'd'
        # Pillowed boss highlight at ry=1..2, mid-stone body at ry=3..4
        if ry == 1:
            return 'h' if (ci == 1 and xx in (5, 6, 13, 14)) else 'g'
        if ry == 2:
            return 'f' if (ci + xx // 4) % 2 == 0 else 'g'
        if ry == 3:
            return 'e' if (ci + xx // 4) % 2 == 0 else 'f'
        return 'd'

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_cyclopean(xx, yy) for xx in range(16)] for yy in range(32)]

        # Thick outward-battered corner fortress buttresses on l and r
        if role == 'l':
            for yy in range(32):
                if yy == 0:
                    grid[yy][0:6] = list('zszzss')
                elif yy == 1:
                    grid[yy][0:6] = list('sabcca')
                elif yy == 2:
                    grid[yy][0:6] = list('shhhgd')
                elif 3 <= yy <= 12:
                    # Upper buttress stage (width 5px: x=0..4)
                    if yy == 9:
                        grid[yy][0:6] = list('zsssss')
                    else:
                        grid[yy][0] = 's'
                        grid[yy][1] = 'h' if yy < 8 else 'g'
                        grid[yy][2] = 'g' if yy < 8 else 'f'
                        grid[yy][3] = 'e' if yy != 8 else 'c'
                        grid[yy][4] = 'b'
                        grid[yy][5] = 's'
                elif yy in (13, 14):
                    # Sloped stone buttress weathering cap widening from 5px -> 6px
                    grid[yy][0:7] = list('shhhhgs') if yy == 13 else list('sggggds')
                elif 15 <= yy <= 23:
                    # Mid-lower battered buttress stage (width 6px: x=0..5)
                    if yy == 19:
                        grid[yy][0:7] = list('zssssss')
                    else:
                        grid[yy][0] = 's'
                        grid[yy][1] = 'h' if yy in (15, 20) else 'g'
                        grid[yy][2] = 'g' if yy < 18 else 'f'
                        grid[yy][3] = 'f' if yy < 18 else 'e'
                        grid[yy][4] = 'd'
                        grid[yy][5] = 'b'
                        grid[yy][6] = 's'
                elif yy in (24, 25):
                    # Flared talus buttress foot (width 7px: x=0..6)
                    grid[yy][0:8] = list('shhhhhgs') if yy == 24 else list('sggggfds')
                elif yy in (26, 27, 28):
                    grid[yy][0:8] = list('sffeeebs') if yy == 26 else (list('sddddcbs') if yy == 27 else list('sccccbas'))
                elif yy in (29, 30):
                    grid[yy][0:8] = list('zbbbaaqs') if yy == 29 else list('zttttqqz')
                else:
                    grid[yy][0:8] = list('zzzzzzzz')

        elif role == 'r':
            for yy in range(32):
                if yy == 0:
                    grid[yy][10:16] = list('sszzsz')
                elif yy == 1:
                    grid[yy][10:16] = list('accbas')
                elif yy == 2:
                    grid[yy][10:16] = list('dgggcz')
                elif 3 <= yy <= 12:
                    # Upper buttress stage (x=11..15)
                    if yy == 9:
                        grid[yy][10:16] = list('sssssz')
                    else:
                        grid[yy][10] = 's'
                        grid[yy][11] = 'g' if yy in (3, 10) else 'f'
                        grid[yy][12] = 'e'
                        grid[yy][13] = 'd' if yy != 8 else 'b'
                        grid[yy][14] = 'b' if yy != 8 else 'a'
                        grid[yy][15] = 'z'
                elif yy in (13, 14):
                    grid[yy][9:16] = list('sghhhcz') if yy == 13 else list('sdgggcz')
                elif 15 <= yy <= 23:
                    # Mid-lower battered buttress stage (x=10..15)
                    if yy == 19:
                        grid[yy][9:16] = list('ssssssz')
                    else:
                        grid[yy][9] = 's'
                        grid[yy][10] = 'g' if yy in (15, 20) else 'f'
                        grid[yy][11] = 'f' if yy < 18 else 'e'
                        grid[yy][12] = 'd'
                        grid[yy][13] = 'c'
                        grid[yy][14] = 'a'
                        grid[yy][15] = 'z'
                elif yy in (24, 25):
                    grid[yy][8:16] = list('sghhhhcz') if yy == 24 else list('sdfgggbz')
                elif yy in (26, 27, 28):
                    grid[yy][8:16] = list('sbeeeebz') if yy == 26 else (list('sbddddaz') if yy == 27 else list('sabcccbz'))
                elif yy in (29, 30):
                    grid[yy][8:16] = list('sqaaabbz') if yy == 29 else list('zqqttttz')
                else:
                    grid[yy][8:16] = list('zzzzzzzz')

        # w: Recessed fortified cross-slit (balistraria) embrasure with heavy splayed stone cheeks
        elif role == 'w':
            # Heavy lintel arch & keystone y=4..6
            grid[4][4:12] = list('ehhhhhgd')
            grid[5][3:13] = list('fghssssgfd')
            grid[6][3:13] = list('fgaiiiigfd')
            for yy in range(7, 21):
                grid[yy][3] = 'g' if yy % 5 != 0 else 'e'
                grid[yy][12] = 'd' if yy % 5 != 0 else 'b'
                if yy in (11, 12):
                    # Cruciform horizontal crossbow slot (x=5..10) crossing vertical shaft (x=7..8)
                    grid[yy][4:12] = list('aiiiiiih') if yy == 11 else list('aliiiilh')
                elif yy == 13:
                    # Symmetric sunlit lower lip of horizontal cross-arms while keeping x=7..8 shaft unbroken!
                    grid[yy][4:12] = list('aggiihhe')
                else:
                    # Deep inward-splayed vertical arrow-loop (left cheek shaded 'a'/'b', right cheek sunlit 'h'/'g')
                    grid[yy][4] = 'a'
                    grid[yy][5] = 'b' if yy < 18 else 'c'
                    grid[yy][6] = 's'
                    grid[yy][7] = 'i'
                    grid[yy][8] = 'i' if yy != 16 else 'l'
                    grid[yy][9] = 'h' if yy < 18 else 'g'
                    grid[yy][10] = 'g' if yy < 18 else 'f'
                    grid[yy][11] = 'e'
            # Heavy sloped stone embrasure sill y=21..23
            grid[21][3:13] = list('ghhhhhhhgd')
            grid[22][3:13] = list('dggggggged')
            grid[23][4:12] = list('ssssssss')

        # d: Monumental arched iron-portcullis mega-gate with twin gold wall-torches & raised iron spikes
        elif role == 'd':
            # Projecting monumental stone keystone & radial voussoirs y=2..6
            grid[2][5:11] = list('ghhhhg')
            grid[3][3:13] = list('fghhhhhhgd')
            grid[4][2:14] = list('fghsssssshgd')
            grid[5][2:14] = list('fgsiiiiiisgd')
            grid[6][2:14] = list('gsilimililsd')

            for yy in range(7, 29):
                # Monumental dressed archway jamb piers at x=2..3 and x=12..13
                # Warm golden torchlight bounce on adjacent stone at y=8..13
                if 8 <= yy <= 12:
                    grid[yy][3] = 'o' if yy in (9, 10) else 'h'
                    grid[yy][12] = 'h' if yy in (9, 10) else 'g'
                else:
                    grid[yy][2] = 'g' if yy % 6 != 0 else 'e'
                    grid[yy][3] = 'e' if yy < 25 else 'g'
                    grid[yy][12] = 'g' if yy < 25 else 'h'
                    grid[yy][13] = 'd' if yy % 6 != 0 else 'b'

                # Twin warm gold wall-torches at x=1..2 and x=13..14 (y=8..15)
                if yy == 8:
                    grid[yy][1:3] = list('ry')
                    grid[yy][13:15] = list('yr')
                elif yy in (9, 10):
                    grid[yy][1:3] = list('oo')
                    grid[yy][13:15] = list('oo')
                elif yy == 11:
                    grid[yy][1:3] = list('oy')
                    grid[yy][13:15] = list('yo')
                elif yy == 12:
                    grid[yy][1:3] = list('yy')
                    grid[yy][13:15] = list('yy')
                elif yy == 13:
                    # Bronze-iron torch sconce cup
                    grid[yy][1:3] = list('pp')
                    grid[yy][13:15] = list('pp')
                elif yy == 14:
                    # Forged iron wall bracket
                    grid[yy][1:3] = list('ml')
                    grid[yy][13:15] = list('lm')
                elif yy == 15:
                    grid[yy][1:3] = list('ks')
                    grid[yy][13:15] = list('sk')

                # Wide 8px gatehouse opening x=4..11:
                # y=7..15: Raised heavy steel portcullis grille (#848a92 'l' & #a8aeb0 'm')
                if yy <= 15:
                    if yy in (8, 12):
                        # Horizontal iron cross-bars with bright steel rivets
                        grid[yy][4:12] = list('lmlmmllm')
                    else:
                        grid[yy][4:12] = list('imilikli') if yy % 3 != 0 else list('ilikikli')
                elif yy == 16:
                    # Heavy lower iron portcullis shoe bar
                    grid[yy][4:12] = list('lmlmmlml')
                elif yy == 17:
                    # Sharp raised iron portcullis spikes gleaming over dark gatehouse interior!
                    grid[yy][4:12] = list('imilimli')
                elif yy == 18:
                    # Spike tips
                    grid[yy][4:12] = list('ilililli')
                else:
                    # y=19..28: Deep mega-gate passage ('i') flanked by thick iron-studded swung oak leaves (x=4, 11)
                    if yy in (21, 26):
                        grid[yy][4:12] = list('luiiiiul')
                    else:
                        grid[yy][4:12] = list('wviiiiuw')

            # Heavy worn flagstone & iron-shod mega-gate threshold y=29..31
            grid[29][2:14] = list('dglmmmmllgdd')
            grid[30][2:14] = list('tsssssssssst')
            grid[31][2:14] = list('zzzzzzzzzzzz')

        return grid

    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 2. wall.castle.buttress — 초거대 성벽 플라잉 버트레스 상층벽 (80x32, flush 2F/3F)
# ============================================================================
def cand_wall_castle_buttress(pal=None):
    """Heavy stepped vertical fortress buttress ribs framing recessed curtain bays, flush masonry y=26..31."""
    leg = _legend(
        pal,
        z=('ashlar', 0),  # deep corbel & recessed bay crease
        s=('stone', 0),   # dark mortar & buttress cast shadow
        t=('stone', 1),   # deep stone shade
        a=('ashlar', 1),  # recessed curtain shadow
        b=('ashlar', 2),  # warm mid-dark stone
        c=('stone', 2),   # cool stone bevel
        d=('ashlar', 3),  # recessed curtain mid ashlar
        e=('stone', 3),   # neutral dressed stone
        f=('ashlar', 5),  # lit buttress shaft stone
        g=('stone', 4),   # sunlit stone highlight
        h=('stone', 5),   # crisp specular weathering cap / rib edge
        # Iron cross-slit & iron-banded rampart doorway
        i=('iron', 0),    # deep murder-hole & slit shadow
        j=('iron', 2),    # dark iron strap
        k=('iron', 3),    # mid steel strap
        l=('iron', 4),    # sunlit forged iron band (#848a92)
        m=('iron', 5),    # steel rivet boss (#a8aeb0)
        # Rampart oak door planks
        u=('timber', 1),  # dark oak seam
        v=('wood', 1),    # shaded oak plank
        w=('wood', 2),    # mid-dark oak plank
        x=('wood', 3),    # lit oak plank
    )

    # 5 continuous 6px courses across y=2..31 -> y=26..31 is 100% FLUSH masonry (zero plinth, zero ground crease!)
    courses = [(2, 6), (8, 6), (14, 6), (20, 6), (26, 6)]

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def curtain_bay(xx: int, yy: int) -> str:
        """Base stone with projecting 4px stepped vertical buttress ribs straddling tile seams (x=14,15 | 0,1)."""
        # Top machicolation shadow band y=0..1
        if yy == 0:
            return 's' if xx in (14, 15, 0, 1) else ('z' if xx % 4 == 2 else 's')
        if yy == 1:
            if xx in (14, 15):
                return 'g'
            if xx in (0, 1):
                return 'e' if xx == 0 else 'b'
            return 'a'

        ci, ry, ch = course_info(yy)
        is_last_bot = (ci == 4 and ry == ch - 1)  # y=31: flush bottom bevel (NO ground crease!)

        # Projecting vertical fortress buttress rib straddling x=14..15 (sunlit left half) and x=0..1 (shaded right half)
        # Stepped sloped stone weathering caps at y=9..10 and y=21..22!
        if xx in (14, 15):
            if yy in (9, 21):
                return 'h'
            if yy in (10, 22):
                return 's'
            if is_last_bot:
                return 'f' if xx == 14 else 'e'
            if ry == ch - 1:
                return 'c'
            return 'h' if xx == 14 else ('g' if ry == 0 else 'f')

        if xx in (0, 1):
            if yy in (9, 21):
                return 'g' if xx == 0 else 'e'
            if yy in (10, 22):
                return 's' if xx == 0 else 'z'
            if is_last_bot:
                return 'd' if xx == 0 else 'b'
            if ry == ch - 1:
                return 'b' if xx == 0 else 's'
            return ('f' if ry == 0 else 'e') if xx == 0 else ('b' if ry < ch - 2 else 'a')

        # x=2: crisp vertical cast shadow of the projecting buttress rib onto the recessed curtain bay!
        if xx == 2:
            if is_last_bot:
                return 'b'
            return 'a' if ry != ch - 1 else 's'
        # x=13: sunlit inner reveal meeting the next buttress rib
        if xx == 13:
            if is_last_bot:
                return 'd'
            return 'f' if ry == 0 else ('e' if ry != ch - 1 else 's')

        # Recessed flying-buttress blind arch / corbel table at top of bay (y=2..5, x=3..12)
        if yy == 2:
            return 'z' if xx in (4, 5, 8, 9) else 'a'
        if yy == 3:
            return 'a' if xx in (3, 12) else ('g' if xx in (6, 7) else 'b')

        # Recessed stone curtain courses across x=3..12, y=4..31 (flush at y=26..31)
        joints = (6, 11) if ci % 2 == 0 else (4, 9)
        left_hi = tuple(jv + 1 for jv in joints)
        if is_last_bot:
            if xx in joints:
                return 'b'
            return 'd' if xx in left_hi else 'c'
        if ry == ch - 1:
            return 'z' if xx in joints else 's'
        if xx in joints:
            return 'a'
        if ry == 0:
            return 'g' if xx in left_hi else 'f'
        if ry == ch - 2 and ci < 4:
            return 'b'
        if xx in left_hi:
            return 'f'
        return 'e' if (ci + ry) % 2 == 0 else 'd'

    def build_tile(role: str) -> list[list[str]]:
        grid = [[curtain_bay(xx, yy) for xx in range(16)] for yy in range(32)]

        # m: Stepped central secondary flying-buttress pilaster rib at x=6..9 with sloped weatherings!
        if role == 'm':
            for yy in range(2, 32):
                ci, ry, ch = course_info(yy)
                is_last_bot = (ci == 4 and ry == ch - 1)
                # Flying-buttress arch springers at y=2..5 connecting rib x=6..9 to outer ribs!
                if yy == 2:
                    grid[yy][3:13] = list('fghhhhhggd')
                elif yy == 3:
                    grid[yy][3:13] = list('dfghhhhged')
                elif yy == 4:
                    grid[yy][3:13] = list('aafghhhgaa')
                elif yy == 5:
                    grid[yy][5:11] = list('sghhds')
                elif yy in (12, 24):
                    # Sloped stone weathering cap on central buttress rib
                    grid[yy][5:11] = list('ghhhgd')
                elif yy in (13, 25):
                    grid[yy][5:11] = list('ssssss')
                else:
                    # Projecting vertical buttress shaft x=6..9 (flush through y=31!)
                    if is_last_bot:
                        grid[yy][5:11] = list('bggedb')
                    elif ry == ch - 1:
                        grid[yy][5:11] = list('sccccs')
                    else:
                        grid[yy][5] = 'b'
                        grid[yy][6] = 'h' if ry == 0 else 'g'
                        grid[yy][7] = 'g' if ry <= 2 else 'f'
                        grid[yy][8] = 'f' if ry == 0 else 'e'
                        grid[yy][9] = 'c'
                        grid[yy][10] = 'a'

        # l: Heavy stepped outer fortress corner buttress at x=0..5 (flush bottom y=26..31!)
        elif role == 'l':
            for yy in range(32):
                ci, ry, ch = course_info(yy)
                is_last_bot = (ci == 4 and ry == ch - 1)
                if yy == 0:
                    grid[yy][0:6] = list('zsssss')
                elif yy == 1:
                    grid[yy][0:6] = list('shgfca')
                elif yy in (9, 21):
                    grid[yy][0:6] = list('shhhgd')
                elif yy in (10, 22):
                    grid[yy][0:6] = list('ssssss')
                elif is_last_bot:
                    grid[yy][0:6] = list('sggedb')
                elif ry == ch - 1:
                    grid[yy][0:6] = list('zsssss')
                else:
                    grid[yy][0] = 's'
                    grid[yy][1] = 'h'
                    grid[yy][2] = 'g' if ry <= 2 else 'f'
                    grid[yy][3] = 'f' if ry == 0 else 'e'
                    grid[yy][4] = 'c'
                    grid[yy][5] = 'a'

        # r: Heavy stepped outer fortress corner buttress at x=10..15 (flush bottom y=26..31!)
        elif role == 'r':
            for yy in range(32):
                ci, ry, ch = course_info(yy)
                is_last_bot = (ci == 4 and ry == ch - 1)
                if yy == 0:
                    grid[yy][10:16] = list('sssssz')
                elif yy == 1:
                    grid[yy][10:16] = list('agfdbs')
                elif yy in (9, 21):
                    grid[yy][10:16] = list('dghhhs')
                elif yy in (10, 22):
                    grid[yy][10:16] = list('sssssz')
                elif is_last_bot:
                    grid[yy][10:16] = list('bdegcs')
                elif ry == ch - 1:
                    grid[yy][10:16] = list('sssssz')
                else:
                    grid[yy][10] = 'a'
                    grid[yy][11] = 'g' if ry == 0 else 'f'
                    grid[yy][12] = 'f' if ry <= 2 else 'e'
                    grid[yy][13] = 'd'
                    grid[yy][14] = 'b'
                    grid[yy][15] = 's' if is_last_bot else 'z'

        # w: Narrow defensive murder-hole cross-slit framed between buttress ribs
        elif role == 'w':
            # Twin upper murder-holes under machicolation lintel y=4..6
            grid[4][4:12] = list('fghhhhgd')
            grid[5][4:12] = list('fiiebiid')
            grid[6][4:12] = list('fggghggd')
            # Narrow cruciform defensive cross-slit y=7..21
            for yy in range(7, 22):
                if yy in (12, 13):
                    # Horizontal crossbow slit + central iron boss
                    grid[yy][4:12] = list('aiiiiihf') if yy == 12 else list('aliiiilh')
                elif yy == 14:
                    grid[yy][4:12] = list('aggiihhf')
                else:
                    grid[yy][5] = 'a'
                    grid[yy][6] = 'b'
                    grid[yy][7] = 'i'
                    grid[yy][8] = 'l' if yy in (9, 17) else 'i'
                    grid[yy][9] = 'h'
                    grid[yy][10] = 'e'
            # Sloped defensive stone sill y=22..24 (leaving y=25..31 flush curtain & buttress masonry!)
            grid[22][4:12] = list('ghhhhhgd')
            grid[23][4:12] = list('dggggged')
            grid[24][4:12] = list('ssssssss')

        # d: Iron-banded rampart sally-port doorway ending on clean sill at y=24..25 above flush y=26..31
        elif role == 'd':
            grid[3][4:12] = list('fghhhhgd')
            grid[4][3:13] = list('fgssssssgd')
            grid[5][3:13] = list('fgiiiiiiid')
            for yy in range(6, 24):
                grid[yy][3] = 'g'
                grid[yy][12] = 'e'
                if yy == 6:
                    grid[yy][4:12] = list('lmlmmlml')
                elif yy in (9, 15, 21):
                    # Heavy horizontal forged-iron straps with bright steel rivets
                    grid[yy][4:12] = list('kmlmmlmk')
                elif yy in (10, 16, 22):
                    grid[yy][4:12] = list('uvvvvvvu')
                else:
                    # Heavy vertical oak planks with central iron astragal bar
                    grid[yy][4:12] = list('xwvljvwx')
            # Clean stone rampart threshold sill at y=24..25; y=26..31 stays 100% FLUSH masonry!
            grid[24][3:13] = list('ghhhhhhhgd')
            grid[25][3:13] = list('ssssssssss')

        return grid

    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 3. roof.castle.crenel.grand — 왕립 군기 대흉벽 평지붕 (48x48, end=1)
# ============================================================================
def cand_roof_castle_crenel_grand(pal=None):
    """3/4 top-down walkable flagstone parapet with opaque outer corners & hanging royal indigo-gold banners."""
    leg = _legend(
        pal,
        # Stone, ashlar & cobble parapet/walkway
        z=('ashlar', 0),  # deep machicolation shadow
        s=('stone', 0),   # dark merlon outline & coping overhang groove
        t=('stone', 1),   # dark eave base shadow
        a=('ashlar', 1),  # parapet drop shadow
        b=('cobble', 1),  # cobbled sentry border shade
        c=('stone', 2),   # cool stone shadow
        d=('ashlar', 3),  # mortar seam & mid stone
        e=('stone', 3),   # dressed mid-light stone
        f=('ashlar', 5),  # cobbled walkway light stone
        g=('stone', 4),   # sunlit flagstone & corbel highlight
        h=('stone', 5),   # crisp sunlit merlon coping slab
        # Royal indigo castle banners (slate)
        p=('slate', 0),   # deep indigo banner fold shadow (#201e45)
        q=('slate', 1),   # rich royal indigo cloth (#2e2b66)
        n=('slate', 2),   # vivid sunlit indigo cloth (#5650b5)
        u=('slate', 3),   # pale silk highlight glint (#cbc6e5)
        # Royal gold trim, banner rods & heraldic crest (roof)
        x=('roof', 2),    # antique bronze-gold shade (#9b5d2b)
        y=('roof', 3),    # burnished royal gold (#c97a33)
        o=('roof', 4),    # gleaming royal gold (#f0df97)
    )

    def sentry_walkway(xx: int, yy: int) -> str:
        """Wide cobbled & flagstone sentry walkway across y=9..28."""
        # North merlon cast shadow onto walkway y=9..11
        if yy == 9:
            return 'z' if 2 <= xx <= 13 else 'a'
        if yy == 10:
            return 'a' if 2 <= xx <= 13 else 'b'
        if yy == 11:
            # Gilded brass & stone sentry curb line
            return 'y' if xx in (3, 4, 11, 12) else 'd'
        # South drainage curb before front parapet y=27..28
        if yy == 27:
            return 'd' if xx % 4 != 1 else 'b'
        if yy == 28:
            return 'g' if xx % 4 in (0, 1) else 'f'

        # y=12..26: Wide 3/4 cobbled & dressed flagstone sentry walkway
        # Outer rows y=12..13 and y=25..26: rounded cobble sentry border; center y=14..24: grand flagstones
        if yy in (12, 13, 25, 26):
            m4 = (xx + (2 if yy >= 25 else 0)) % 4
            if yy in (12, 25):
                return 'd' if m4 == 3 else ('h' if m4 == 0 else 'g')
            return 'b' if m4 == 3 else ('f' if m4 in (0, 1) else 'e')

        ci = (yy - 14) // 4
        ry = (yy - 14) % 4
        joints = (5, 13) if ci % 2 == 0 else (1, 9)
        left_hi = tuple((jv + 1) % 16 for jv in joints)
        if ry == 3:
            return 'b' if xx in joints else 'd'
        if xx in joints:
            return 'd'
        if ry == 0:
            return 'h' if xx in left_hi else 'g'
        if xx in left_hi:
            return 'g'
        return 'g' if ry == 1 else 'f'

    def build_piece(role: str) -> list[list[str]]:
        grid = [['.' for _ in range(16)] for _ in range(48)]

        # Grand stepped merlons along north parapet (y=0..8):
        # MANDATORY VQA RULE: (xx=0, yy=0) on 'l' and (xx=15, yy=0) on 'r' MUST be 100% OPAQUE!
        # l: corner bastion merlon x=0..11 (embrasure notch x=12..15)
        # m: wide grand central merlon x=2..13 (embrasure notches x=0..1 and x=14..15 -> 4px notch across seam)
        # r: corner bastion merlon x=4..15 (embrasure notch x=0..3)
        def in_north_merlon(xx: int) -> bool:
            if role == 'l':
                return xx <= 11
            if role == 'r':
                return xx >= 4
            return 2 <= xx <= 13

        # ---- Top rows y=0..8: Sunlit stone north merlons (OPAQUE outer top corners!) ----
        for yy in range(9):
            for xx in range(16):
                if in_north_merlon(xx):
                    on_left = (role == 'l' and xx == 0) or (role != 'l' and not in_north_merlon(xx - 1))
                    on_right = (role == 'r' and xx == 15) or (role != 'r' and not in_north_merlon(xx + 1))
                    if yy == 0:
                        # 100% opaque along entire merlon top, including l(0,0)='s' and r(15,0)='z'!
                        grid[yy][xx] = 'z' if on_right else 's'
                    elif yy in (1, 2, 3):
                        # Sunlit 3/4 stone coping slab with inlaid gold boss on merlon crown
                        if role == 'l' and xx in (4, 5) and yy == 2:
                            grid[yy][xx] = 'o' if xx == 4 else 'y'
                        elif role == 'r' and xx in (10, 11) and yy == 2:
                            grid[yy][xx] = 'o' if xx == 10 else 'y'
                        elif role == 'm' and xx in (7, 8) and yy == 2:
                            grid[yy][xx] = 'o' if xx == 7 else 'y'
                        elif on_left:
                            grid[yy][xx] = 's' if (role == 'l' and xx == 0) else 'h'
                        elif on_right:
                            grid[yy][xx] = 'z' if (role == 'r' and xx == 15) else 'c'
                        else:
                            grid[yy][xx] = 'h' if yy == 1 else ('g' if yy == 2 else 'f')
                    elif yy == 4:
                        grid[yy][xx] = 'z' if on_right else ('s' if (role == 'l' and xx == 0) else 'c')
                    else:
                        # Shaded inner south face of north merlon y=5..8
                        if on_left:
                            grid[yy][xx] = 's' if (role == 'l' and xx == 0) else 'e'
                        elif on_right:
                            grid[yy][xx] = 'z' if (role == 'r' and xx == 15) else 'a'
                        else:
                            grid[yy][xx] = 'd' if yy == 5 else ('c' if yy in (6, 7) else 'a')
                else:
                    # Open sky embrasure notch y=0..4, stone breastwork sill y=5..8
                    if yy <= 4:
                        grid[yy][xx] = '.'
                    elif yy == 5:
                        grid[yy][xx] = 's'
                    elif yy == 6:
                        grid[yy][xx] = 'h'
                    elif yy == 7:
                        grid[yy][xx] = 'e'
                    else:
                        grid[yy][xx] = 'b'

        # ---- Mid rows y=9..28: Wide 3/4 walkable cobbled & flagstone sentry walkway ----
        for yy in range(9, 29):
            for xx in range(16):
                grid[yy][xx] = sentry_walkway(xx, yy)
            # Side rampart parapet walls on l (x=0..3) and r (x=12..15)
            if role == 'l':
                grid[yy][0] = 's'
                grid[yy][1] = 'h' if yy % 6 != 0 else 'o'
                grid[yy][2] = 'g' if yy % 6 != 0 else 'y'
                grid[yy][3] = 'c'
                if yy >= 12:
                    grid[yy][4] = 'b'
            elif role == 'r':
                if yy >= 12:
                    grid[yy][11] = 'd'
                grid[yy][12] = 'c'
                grid[yy][13] = 'g' if yy % 6 != 0 else 'o'
                grid[yy][14] = 'e' if yy % 6 != 0 else 'y'
                grid[yy][15] = 'z'

        # ---- Front parapet y=29..47: South crenellations + machicolation corbels + Royal Indigo-Gold Banners! ----
        # Banner horizontal spans (8px wide each, centered between heavy stone machicolation corbel piers):
        #   l: banner at x=5..12 (corbel piers at x=1..4 and x=13..15)
        #   m: banner at x=4..11 (corbel piers at x=0..3 and x=12..15 -> 8px paired corbel pier across m|m seam!)
        #   r: banner at x=3..10 (corbel piers at x=0..2 and x=11..14)
        b0 = 5 if role == 'l' else (3 if role == 'r' else 4)
        b1 = b0 + 8  # exclusive end

        # y=29..30: Sunlit south parapet merlon coping cap
        for xx in range(16):
            outer_l = (role == 'l' and xx == 0)
            outer_r = (role == 'r' and xx == 15)
            if outer_l:
                grid[29][xx] = 's'
                grid[30][xx] = 's'
            elif outer_r:
                grid[29][xx] = 'z'
                grid[30][xx] = 'z'
            else:
                grid[29][xx] = 'h' if not (b0 <= xx < b1 and xx in (b0, b1 - 1)) else 'g'
                grid[30][xx] = 'o' if (b0 <= xx < b1 and xx in (b0 + 1, b1 - 2)) else 'g'

        # y=31: Crisp dark overhang shadow groove under south coping (ensures strong Gate F contrast!)
        for xx in range(16):
            grid[31][xx] = 'z' if (role == 'r' and xx == 15) else 's'

        # y=32..37: Upper south stone parapet breastwork + golden banner crossbar at y=33
        for yy in range(32, 38):
            for xx in range(16):
                outer_l = (role == 'l' and xx == 0)
                outer_r = (role == 'r' and xx == 15)
                if outer_l:
                    grid[yy][xx] = 's'
                elif outer_r:
                    grid[yy][xx] = 'z'
                elif b0 <= xx < b1 and yy >= 33:
                    bx = xx - b0  # 0..7 across the 8px royal banner
                    if yy == 33:
                        # Gleaming golden horizontal banner rod & finial knobs!
                        grid[yy][xx] = 'o' if bx in (0, 2, 3, 4, 5, 7) else 'y'
                    elif yy == 34:
                        # Top royal indigo silk header beneath gold rod
                        grid[yy][xx] = 'u' if bx == 1 else ('n' if bx < 5 else ('q' if bx < 7 else 'p'))
                    elif yy == 35:
                        # Upper golden royal crown / sunburst crest row
                        row35 = 'nnoyyonp'
                        grid[yy][xx] = row35[bx]
                    elif yy == 36:
                        row36 = 'noooooqp'
                        grid[yy][xx] = row36[bx]
                    else:  # yy == 37
                        row37 = 'nyoyyoqp'
                        grid[yy][xx] = row37[bx]
                else:
                    # Stone parapet breastwork flanking the banner
                    if yy == 32:
                        grid[yy][xx] = 'g' if xx % 4 < 2 else 'f'
                    elif yy == 37:
                        grid[yy][xx] = 'h' if xx % 4 < 2 else 'g'
                    else:
                        grid[yy][xx] = 'f' if (xx + yy) % 3 == 0 else 'e'

        # y=38: Dark parapet corbel shadow groove (interrupted by the hanging royal banner!)
        for xx in range(16):
            if role == 'l' and xx == 0:
                grid[38][xx] = 's'
            elif role == 'r' and xx == 15:
                grid[38][xx] = 'z'
            elif b0 <= xx < b1:
                bx = xx - b0
                grid[38][xx] = 'nnoooqqp'[bx]
            else:
                grid[38][xx] = 's'

        # y=39..45: Hanging Royal Indigo-and-Gold Banner tails between stepped stone machicolation corbels!
        for yy in range(39, 46):
            for xx in range(16):
                if role == 'l' and xx == 0:
                    grid[yy][xx] = 's'
                    continue
                if role == 'r' and xx == 15:
                    grid[yy][xx] = 'z'
                    continue

                if b0 <= xx < b1:
                    bx = xx - b0
                    if yy == 39:
                        grid[yy][xx] = 'nnnnqqqp'[bx]
                    elif yy == 40:
                        # Golden chevron / heraldic bar across lower banner
                        grid[yy][xx] = 'nyoooyqp'[bx]
                    elif yy == 41:
                        grid[yy][xx] = 'ooqqqqyx'[bx]
                    elif yy == 42:
                        grid[yy][xx] = 'ynnnqqyp'[bx]
                    elif yy == 43:
                        # Gold-trimmed swallowtail banner split over deep machicolation shadow
                        grid[yy][xx] = 'oyqzqqyo'[bx]
                    elif yy == 44:
                        # Twin swallowtail pennant tips with gold tassels; murder-hole shadow in center
                        grid[yy][xx] = 'yyzzzzxy'[bx]
                    else:  # yy == 45
                        grid[yy][xx] = 'ozzzzzzo'[bx]
                else:
                    # Stepped stone machicolation corbel brackets & dark murder-hole slots
                    # Make corbel brackets 2px wide adjacent to the banner and outer corners!
                    dist_b = min(abs(xx - (b0 - 1)), abs(xx - b1))
                    if dist_b == 0:
                        # Inner corbel bracket cheek (right next to banner)
                        grid[yy][xx] = 'e' if yy <= 41 else ('d' if yy <= 43 else 'b')
                    elif dist_b == 1:
                        # Sunlit corbel bracket face
                        grid[yy][xx] = 'h' if yy == 39 else ('g' if yy <= 41 else ('f' if yy <= 43 else 'd'))
                    else:
                        # Deep recessed machicolation murder-hole slot between corbels
                        grid[yy][xx] = 'z' if yy <= 43 else 't'

        # y=46..47: 100% opaque bottom eave shadow sitting cleanly atop colossal castle walls
        for xx in range(16):
            grid[46][xx] = 'z' if (role == 'r' and xx == 15) or (b0 <= xx < b1) else 't'
            grid[47][xx] = 'z'

        return grid

    pieces = [build_piece(r) for r in ('l', 'm', 'r')]
    rows = [''.join(''.join(p[yy]) for p in pieces) for yy in range(48)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 4 & 5. wall.cathedral.rose (1F) & wall.cathedral.rose.upper (flush 2F/3F)
# ============================================================================
def _cathedral_rose_tiles(pal=None, upper: bool = False):
    """Bright carved pale cathedral limestone, slender Gothic pilasters, cobalt+gold stained-glass rose/lancet, cathedral doors."""
    leg = _legend(
        pal,
        # Pale cathedral limestone (stone + ashlar)
        z=('ashlar', 0),  # grounded cathedral base shadow (1F only)
        s=('stone', 0),   # deep carved gothic undercut
        a=('ashlar', 1),  # deep molding / arch shadow
        b=('stone', 2),   # cool gothic niche recess shadow (#5a5b62)
        c=('ashlar', 3),  # delicate limestone mortar (#8d8c84)
        d=('stone', 3),   # carved limestone shade (#929491)
        e=('ashlar', 5),  # dressed pale ashlar (#a8aaa7)
        f=('stone', 4),   # bright cathedral limestone (#c4c6c3)
        g=('stone', 5),   # sunlit carved limestone highlight (#dee0dd)
        # Cobalt & crystal stained glass (slate)
        p=('slate', 0),   # dark lead came tracery (#201e45)
        q=('slate', 1),   # deep sapphire stained glass (#2e2b66)
        n=('slate', 2),   # vivid royal cobalt stained glass (#5650b5)
        l=('slate', 3),   # luminous crystal-lavender glass catchlight (#cbc6e5)
        # Gleaming golden trefoil & rose tracery accents (roof)
        x=('roof', 2),    # antique bronze-gold shadow (#9b5d2b)
        y=('roof', 3),    # burnished cathedral gold (#c97a33)
        o=('roof', 4),    # gleaming golden trefoil glint (#f0df97)
        # Carved Gothic double oak cathedral doors
        u=('timber', 1),  # deep carved oak seam
        v=('wood', 1),    # dark sanctuary oak panel
        w=('wood', 2),    # mid cathedral oak
        t=('wood', 4),    # warm polished oak highlight
    )

    courses = (
        [(2, 6), (8, 6), (14, 6), (20, 6), (26, 6)]
        if upper
        else [(3, 6), (9, 6), (15, 6), (21, 5)]
    )

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_limestone(xx: int, yy: int) -> str:
        # Carved Gothic cornice & upper trefoil frieze shadow
        if yy == 0:
            return 'a' if xx % 8 != 7 else 's'
        if yy == 1:
            return 'd' if xx % 4 != 3 else 'b'
        if not upper and yy == 2:
            return 'g' if xx % 8 != 7 else 'f'

        if not upper:
            # Molded pale cathedral limestone plinth y=26..31 (1F only!)
            if yy == 26:
                return 'f' if xx in (5, 13) else 'g'
            if yy == 27:
                return 'd' if xx in (5, 13) else 'f'
            if yy == 28:
                return 'c' if xx in (5, 13) else 'e'
            if yy == 29:
                return 'b' if xx in (1, 9) else 'd'
            if yy == 30:
                return 'a'
            if yy == 31:
                return 'z'

        ci, ry, ch = course_info(yy)
        joints = (5, 13) if ci % 2 == 0 else (1, 9)
        left_hi = tuple((jv + 1) % 16 for jv in joints)
        right_sh = tuple((jv - 1) % 16 for jv in joints)
        is_upper_bot = upper and (ci == 4 and ry == ch - 1)

        # Flush bottom row y=31 on .upper: shaded limestone mortar bed matching course joints (clean A5 join!)
        if is_upper_bot:
            if xx in joints:
                return 'b'
            return 'd' if xx in left_hi else 'c'

        if ry == ch - 1:
            return 'c' if xx in joints else 'd'
        if xx in joints:
            return 'd'
        if ry == 0:
            return 'g' if xx not in right_sh else 'f'
        if ry == ch - 2 and not (upper and ci == 4):
            return 'e' if xx not in right_sh else 'd'
        if xx in left_hi:
            return 'g'
        if xx in right_sh:
            return 'e'
        return 'f' if (ci + ry) % 2 == 0 else ('g' if ry == 1 else 'f')

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_limestone(xx, yy) for xx in range(16)] for yy in range(32)]

        # l & r: Slender stepped Gothic limestone pilasters (flush through y=31 on .upper!)
        if role == 'l':
            for yy in range(32):
                if yy == 0:
                    grid[yy][0:5] = list('saass')
                elif yy == 1:
                    grid[yy][0:5] = list('bddcb')
                elif yy in (2, 3):
                    # Gabled Gothic pinnacle/capital molding
                    grid[yy][0:5] = list('bgggd') if yy == 2 else list('dgggc')
                elif yy == 4:
                    grid[yy][0:5] = list('bdddb')
                elif 5 <= yy <= (31 if upper else 25):
                    if yy == 15:
                        # Stepped Gothic shaft ring molding
                        grid[yy][0:5] = list('bgggd')
                    elif upper and yy == 31:
                        grid[yy][0:5] = list('bcddc')
                    else:
                        grid[yy][0] = 'b'
                        grid[yy][1] = 'g'
                        grid[yy][2] = 'f' if yy % 6 != 0 else 'e'
                        grid[yy][3] = 'g'
                        grid[yy][4] = 'd'
                elif not upper:
                    if yy in (26, 27):
                        grid[yy][0:5] = list('bgggd') if yy == 26 else list('dfffc')
                    elif yy in (28, 29):
                        grid[yy][0:5] = list('beeed') if yy == 28 else list('adddb')
                    elif yy == 30:
                        grid[yy][0] = 'a'
                    else:
                        grid[yy][0] = 'z'

        elif role == 'r':
            for yy in range(32):
                if yy == 0:
                    grid[yy][11:16] = list('ssaas')
                elif yy == 1:
                    grid[yy][11:16] = list('bccdb')
                elif yy in (2, 3):
                    grid[yy][11:16] = list('dgggb') if yy == 2 else list('cgggd')
                elif yy == 4:
                    grid[yy][11:16] = list('bddda')
                elif 5 <= yy <= (31 if upper else 25):
                    if yy == 15:
                        grid[yy][11:16] = list('dgggb')
                    elif upper and yy == 31:
                        grid[yy][11:16] = list('cddcb')
                    else:
                        grid[yy][11] = 'd'
                        grid[yy][12] = 'g'
                        grid[yy][13] = 'f' if yy % 6 != 0 else 'e'
                        grid[yy][14] = 'd'
                        grid[yy][15] = 'b'
                elif not upper:
                    if yy in (26, 27):
                        grid[yy][11:16] = list('dggga') if yy == 26 else list('cfffb')
                    elif yy in (28, 29):
                        grid[yy][11:16] = list('deeeb') if yy == 28 else list('bddda')
                    elif yy == 30:
                        grid[yy][15] = 'a'
                    else:
                        grid[yy][15] = 'z'

        # m: Recessed Gothic blind arches (1F: tall cusped blind lancet; Upper: twin-cusped triforium arcade)
        elif role == 'm':
            if not upper:
                # 1F tall pointed Gothic blind arch with carved golden-limestone trefoil cusp (y=4..24)
                grid[4][6:10] = list('dggd')
                grid[5][4:12] = list('fgbbbbgf')
                grid[6][3:13] = list('fgbggggbgf')
                grid[7][3:13] = list('fgbgbbgbgf')
                for yy in range(8, 24):
                    grid[yy][3] = 'g'
                    grid[yy][4] = 'b'
                    grid[yy][11] = 'd'
                    grid[yy][12] = 'f'
                    # Slender central blind mullion rib at x=7..8 + recessed pale limestone ashlar panel
                    if yy == 8:
                        grid[yy][5:11] = list('bbggbb')
                    elif yy == 15:
                        grid[yy][5:11] = list('ddggdd')
                    else:
                        grid[yy][5:11] = list('ccgfdd') if yy % 2 == 0 else list('ccfedd')
                grid[24][3:13] = list('fggggggggd')
                grid[25][3:13] = list('deeeeeeeec')
            else:
                # 2F/3F Gothic triforium twin-pointed blind gallery arcade + carved quatrefoil boss (y=3..24)
                grid[3][5:11] = list('dggggd')
                grid[4][3:13] = list('fgbbbbbbgf')
                grid[5][3:13] = list('fgbyoooygf')
                grid[6][3:13] = list('fgbboobbgf')
                grid[7][2:14] = list('fggggggggggd')
                for yy in range(8, 23):
                    # Twin narrow Gothic triforium blind arches separated by colonnette x=7..8
                    if yy == 8:
                        grid[yy][2:14] = list('fgbbbgfbbbgd')
                    elif yy == 9:
                        grid[yy][2:14] = list('fgbcbggbcbgd')
                    else:
                        grid[yy][2] = 'g'
                        grid[yy][3] = 'b'
                        grid[yy][4] = 'c'
                        grid[yy][5] = 'e'
                        grid[yy][6] = 'd'
                        grid[yy][7] = 'g'
                        grid[yy][8] = 'd'
                        grid[yy][9] = 'c'
                        grid[yy][10] = 'e'
                        grid[yy][11] = 'd'
                        grid[yy][12] = 'f'
                        grid[yy][13] = 'd'
                grid[23][2:14] = list('fggggggggggd')
                grid[24][2:14] = list('deeeeeeeeeec')

        # w: Stained-glass Gothic windows (1F: pointed twin lancet + gold trefoil; Upper: grand circular Rose Window!)
        elif role == 'w':
            if not upper:
                # 1F Tall pointed Gothic stained-glass lancet & golden trefoil head (x=2..13, y=3..24)
                grid[3][6:10] = list('fggf')
                grid[4][4:12] = list('fgppppgf')
                # Upper golden trefoil rosette in cobalt stained glass y=5..8
                grid[5][3:13] = list('fgpnooonpd')
                grid[6][3:13] = list('fgpnoyonpd')
                grid[7][2:14] = list('fgplnooonqgd')
                grid[8][2:14] = list('fgppggggppgd')
                # Twin pointed cobalt & crystal stained-glass lancets y=9..21
                for yy in range(9, 22):
                    grid[yy][2] = 'g'
                    grid[yy][3] = 'b'
                    grid[yy][12] = 'g'
                    grid[yy][13] = 'd'
                    if yy == 9:
                        grid[yy][4:12] = list('plnppnlp')
                    elif yy in (13, 17):
                        # Lead transom bar with gleaming golden diamond quarries!
                        grid[yy][4:12] = list('poyppoyp')
                    elif yy in (10, 11, 15):
                        grid[yy][4:12] = list('plnppnqp')
                    elif yy in (14, 18):
                        grid[yy][4:12] = list('pnoppyqp')
                    else:
                        grid[yy][4:12] = list('pnnppqqp')
                # Sloped carved pale limestone sill y=22..24
                grid[22][2:14] = list('gggggggggggd')
                grid[23][2:14] = list('dfffffffffec')
                grid[24][3:13] = list('cccccccccc')
            else:
                # 2F/3F Grand Circular Gothic ROSE WINDOW (12px diameter y=3..14, x=2..13) + triple lancet apron (y=16..23)!
                grid[2][5:11] = list('fggggf')
                grid[3][3:13] = list('fggppppggd')
                grid[4][2:14] = list('fgpllnnnqpgd')
                grid[5][2:14] = list('fgplnyynqpgd')
                grid[6][1:15] = list('fgplnoooonqpgd')
                grid[7][1:15] = list('fgpnyoooooypgd')
                grid[8][1:15] = list('fgpnyoooooypgd')
                grid[9][1:15] = list('fgpqnoooonqpgd')
                grid[10][2:14] = list('fgpqnyynqpgd')
                grid[11][2:14] = list('fgpqnnnnqpgd')
                grid[12][3:13] = list('fggppppggd')
                grid[13][5:11] = list('dggggd')
                # Molded limestone string-course at y=14..15
                grid[14][2:14] = list('fggggggggggd')
                grid[15][2:14] = list('dccccccccccd')
                # Colonized stained-glass clerestory triple lancets below the Rose Window y=16..22
                for yy in range(16, 23):
                    if yy == 16:
                        grid[yy][2:14] = list('fgppgppgppgd')
                    elif yy in (18, 19):
                        grid[yy][2:14] = list('fglngoygnqgd')
                    else:
                        grid[yy][2:14] = list('fgnngnngqqgd')
                grid[23][2:14] = list('gggggggggggd')
                grid[24][2:14] = list('deeeeeeeeeec')

        # d: Monumental carved pointed-arch double cathedral doors (1F ground portal; Upper choir balcony portal)
        elif role == 'd':
            if not upper:
                # Deep splayed triple-order Gothic limestone archivolts y=2..9
                grid[2][5:11] = list('fggggf')
                grid[3][3:13] = list('fggggggggd')
                grid[4][2:14] = list('fgfppppppgfd')
                # Pointed stained-glass & gleaming golden trefoil tympanum y=5..9
                grid[5][1:15] = list('fgfpqnooonqpgd')
                grid[6][1:15] = list('fgfplnooonqpgd')
                grid[7][1:15] = list('fgfpnoyyyoqpgd')
                grid[8][1:15] = list('fgfppgggggppgd')
                # Carved limestone lintel with gold cross boss at y=9
                grid[9][1:15] = list('fgfggggooggfgd')
                # Tall Gothic double oak sanctuary doors with golden scrollwork hinges y=10..28
                for yy in range(10, 29):
                    grid[yy][1] = 'f'
                    grid[yy][2] = 'g'
                    grid[yy][3] = 'b' if yy < 26 else 'd'
                    grid[yy][12] = 'g'
                    grid[yy][13] = 'd'
                    grid[yy][14] = 'c'
                    if yy == 10:
                        grid[yy][4:12] = list('uuuuuuuu')
                    elif yy in (13, 22):
                        # Ornate cathedral gold strap hinges
                        grid[yy][4:12] = list('yooyyooy')
                    elif yy in (14, 23):
                        grid[yy][4:12] = list('xvvuuuvx')
                    elif yy in (17, 18):
                        # Gleaming gold sanctuary ring handles & central trumeau astragal
                        grid[yy][4:12] = list('twoggoxt') if yy == 17 else list('twyggyvt')
                    else:
                        # Carved Gothic linenfold oak panels + pale stone central trumeau (x=7..8 -> 'gd')
                        grid[yy][4:12] = list('twvggdvw')
                # Wide carved pale cathedral sanctuary steps y=29..31
                grid[29][1:15] = list('dggggggggggggd')
                grid[30][1:15] = list('bffffffffffffb')
                grid[31][1:15] = list('zzzzzzzzzzzzzz')
            else:
                # Upper clerestory choir balcony double portal ending cleanly at y=24..25 above flush y=26..31
                grid[3][5:11] = list('fggggf')
                grid[4][3:13] = list('fgfppppgfd')
                grid[5][2:14] = list('fgfpnooonpgd')
                grid[6][2:14] = list('fgfpnoyonpgd')
                grid[7][2:14] = list('fgfppgggppgd')
                grid[8][2:14] = list('fgfgggooggfd')
                for yy in range(9, 24):
                    grid[yy][2] = 'g'
                    grid[yy][3] = 'b'
                    grid[yy][12] = 'g'
                    grid[yy][13] = 'd'
                    if yy == 9:
                        grid[yy][4:12] = list('uuuuuuuu')
                    elif yy in (12, 19):
                        grid[yy][4:12] = list('yooyyooy')
                    elif yy in (15, 16):
                        grid[yy][4:12] = list('twouuoxt') if yy == 15 else list('twyuuyvt')
                    else:
                        grid[yy][4:12] = list('twvuuvvw')
                # Carved limestone balcony sill at y=24..25; y=26..31 stays 100% FLUSH pale limestone!
                grid[24][2:14] = list('gggggggggggd')
                grid[25][2:14] = list('dddddddddddd')

        return grid

    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


def cand_wall_cathedral_rose(pal=None):
    """1F Gothic Cathedral pale limestone wall with pointed stained-glass lancet & monumental double doors."""
    return _cathedral_rose_tiles(pal, upper=False)


def cand_wall_cathedral_rose_upper(pal=None):
    """2F/3F Gothic Cathedral clerestory limestone wall with circular Rose Window & flush y=26..31 masonry."""
    return _cathedral_rose_tiles(pal, upper=True)


# ============================================================================
# 6 & 7. wall.arcane.rune (1F) & wall.arcane.rune.upper (flush 2F/3F)
# ============================================================================
def _arcane_rune_tiles(pal=None, upper: bool = False):
    """Royal dark-indigo & silver-grey dressed tower stone, glowing sapphire+gold rune band, astrolabe lancet & sanctum portal."""
    leg = _legend(
        pal,
        # Royal dark-indigo & sapphire arcane tones (slate)
        p=('slate', 0),   # deep royal indigo mortar & rune channel (#201e45, > INK_LUMA!)
        q=('slate', 1),   # dressed dark-indigo tower stone (#2e2b66)
        n=('slate', 2),   # glowing sapphire rune & astral glass (#5650b5)
        l=('slate', 3),   # starlight crystal-lavender rune glint (#cbc6e5)
        # Silver-grey tower stone & forged iron trim (iron + stone + ashlar)
        i=('iron', 0),    # deep night-sky observatory void (#14121f, interior only!)
        z=('ashlar', 0),  # grounded tower base crease (#262729, > INK_LUMA!)
        s=('iron', 1),    # dark blue-grey stone bevel (#37383c)
        c=('iron', 2),    # mid-dark silver-slate stone (#5a5b62)
        e=('iron', 3),    # dressed blue-silver ashlar (#646874)
        g=('iron', 4),    # sunlit silver-grey stone (#848a92)
        h=('iron', 5),    # polished silver molding (#a8aeb0)
        f=('stone', 4),   # bright pale silver-stone highlight (#c4c6c3)
        k=('stone', 5),   # crisp specular astral stone glint (#dee0dd)
        # Golden astrolabe rings & arcane rune glyphs (roof)
        x=('roof', 2),    # antique bronze astrolabe shadow (#9b5d2b)
        y=('roof', 3),    # burnished arcane gold (#c97a33)
        o=('roof', 4),    # gleaming golden rune & astrolabe glint (#f0df97)
    )

    # 1F has glowing rune frieze at y=19..23 + silver-indigo plinth at y=26..31.
    # Upper has glowing rune frieze at y=3..7 + 4 dressed courses across y=8..31 (100% FLUSH at y=26..31!).
    courses = (
        [(8, 6), (14, 6), (20, 6), (26, 6)]
        if upper
        else [(2, 6), (8, 6), (14, 5)]
    )

    # Seamless 16px-repeating glowing sapphire & gold arcane rune frieze (3 interior glyph rows):
    # Clusters are >=2px connected strokes so Gate N has 0% lone noise and glyphs read crisply at 1x!
    rune_rows = [
        'pnnoollnnppyyoop',
        'pnoyyoonppnooyyp',
        'pnnlloonnppyyoop',
    ]

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_arcane_stone(xx: int, yy: int) -> str:
        # Top silver-indigo tower cornice y=0..1 (and y=2 on upper)
        if yy == 0:
            return 'p' if xx % 8 != 4 else 'z'
        if yy == 1:
            return 'g' if xx % 4 in (0, 1) else 'e'

        # Glowing sapphire & gold arcane rune band!
        # 1F: y=19..23 (silver borders at 19 & 23, rune glyphs at 20..22)
        # Upper: y=2..6 (silver borders at 2 & 6, rune glyphs at 3..5) + shadow groove at y=7
        if not upper:
            if yy == 19:
                return 'f' if xx % 4 in (0, 1) else 'h'
            if 20 <= yy <= 22:
                return rune_rows[yy - 20][xx]
            if yy == 23:
                return 'h' if xx % 4 in (2, 3) else 'g'
            if yy == 24:
                return 'q' if xx not in (4, 12) else 'p'
            if yy == 25:
                return 'p'
            # 1F stepped silver-and-indigo tower plinth y=26..31
            if yy == 26:
                return 'f' if xx % 8 in (0, 1, 2) else 'h'
            if yy == 27:
                return 'e' if xx in (3, 11) else 'g'
            if yy == 28:
                return 'q' if xx % 4 in (0, 1) else 'c'
            if yy == 29:
                return 'p' if xx in (3, 11) else 'q'
            if yy == 30:
                return 'p'
            if yy == 31:
                return 'z'
        else:
            if yy == 2:
                return 'f' if xx % 4 in (0, 1) else 'h'
            if 3 <= yy <= 5:
                return rune_rows[yy - 3][xx]
            if yy == 6:
                return 'h' if xx % 4 in (2, 3) else 'g'
            if yy == 7:
                return 'p'

        ci, ry, ch = course_info(yy)
        joints = (5, 13) if ci % 2 == 0 else (1, 9)
        left_hi = tuple((jv + 1) % 16 for jv in joints)
        right_sh = tuple((jv - 1) % 16 for jv in joints)
        is_upper_bot = upper and (ci == 3 and ry == ch - 1)

        # Flush bottom row y=31 on .upper: dressed dark-indigo & silver-slate stone bevel (NO plinth, NO dark ground crease!)
        if is_upper_bot:
            if xx in joints:
                return 'p'
            return 'e' if xx in left_hi else 'q'

        if ry == ch - 1:
            return 'p'
        if xx in joints:
            return 'p'
        # Silver-grey dressed top bevel on royal dark-indigo ashlar blocks!
        if ry == 0:
            if xx in left_hi:
                return 'f'
            if xx in right_sh:
                return 'e'
            return 'h' if ci % 2 == 0 else 'g'
        if ry == ch - 2 and not (upper and ci == 3):
            return 'p' if xx in right_sh else 's'
        if xx in left_hi:
            return 'g' if ry == 1 else 'e'
        if xx in right_sh:
            return 's'
        # Alternating royal dark-indigo ('q') and silver-blue ('c'/'e') dressed tower blocks
        in_first = joints[0] < xx < joints[1]
        is_silver_block = (ci + (1 if in_first else 0)) % 2 == 1
        if is_silver_block:
            return 'g' if ry == 1 else 'e'
        return 'c' if ry == 1 else 'q'

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_arcane_stone(xx, yy) for xx in range(16)] for yy in range(32)]

        # l & r: Silver-trimmed dark-indigo tower corner pilasters with glowing sapphire-gold rune nodes
        if role == 'l':
            y_end = 31 if upper else 25
            for yy in range(32):
                if yy == 0:
                    grid[yy][0:5] = list('zpppp')
                elif yy == 1:
                    grid[yy][0:5] = list('pffhp')
                elif (not upper and 19 <= yy <= 23) or (upper and 2 <= yy <= 6):
                    # Pilaster silver clasp framing the arcane rune band
                    ry_b = (yy - 19) if not upper else (yy - 2)
                    if ry_b in (0, 4):
                        grid[yy][0:5] = list('pfffp')
                    elif ry_b == 2:
                        grid[yy][0:5] = list('phoop')
                    else:
                        grid[yy][0:5] = list('phnnp')
                elif 2 <= yy <= y_end:
                    if upper and yy == 31:
                        grid[yy][0:5] = list('pgecp')
                    elif yy == (11 if not upper else 18):
                        # Inlaid sapphire-gold pilaster node
                        grid[yy][0:5] = list('pfoyp')
                    elif yy == (12 if not upper else 19):
                        grid[yy][0:5] = list('phnnp')
                    else:
                        grid[yy][0] = 'p'
                        grid[yy][1] = 'f' if yy % 6 == 2 else 'h'
                        grid[yy][2] = 'g'
                        grid[yy][3] = 'q'
                        grid[yy][4] = 'p'
                elif not upper:
                    if yy in (26, 27):
                        grid[yy][0:5] = list('pfffp') if yy == 26 else list('phggp')
                    elif yy in (28, 29):
                        grid[yy][0:5] = list('pccqp') if yy == 28 else list('pqqpp')
                    elif yy == 30:
                        grid[yy][0] = 'p'
                    else:
                        grid[yy][0] = 'z'

        elif role == 'r':
            y_end = 31 if upper else 25
            for yy in range(32):
                if yy == 0:
                    grid[yy][11:16] = list('ppppz')
                elif yy == 1:
                    grid[yy][11:16] = list('phffp')
                elif (not upper and 19 <= yy <= 23) or (upper and 2 <= yy <= 6):
                    ry_b = (yy - 19) if not upper else (yy - 2)
                    if ry_b in (0, 4):
                        grid[yy][11:16] = list('pfffp')
                    elif ry_b == 2:
                        grid[yy][11:16] = list('poohp')
                    else:
                        grid[yy][11:16] = list('pnnhp')
                elif 2 <= yy <= y_end:
                    if upper and yy == 31:
                        grid[yy][11:16] = list('pcegp')
                    elif yy == (11 if not upper else 18):
                        grid[yy][11:16] = list('pyofp')
                    elif yy == (12 if not upper else 19):
                        grid[yy][11:16] = list('pnnhp')
                    else:
                        grid[yy][11] = 'p'
                        grid[yy][12] = 'g'
                        grid[yy][13] = 'e'
                        grid[yy][14] = 'q'
                        grid[yy][15] = 'p'
                elif not upper:
                    if yy in (26, 27):
                        grid[yy][11:16] = list('pfffp') if yy == 26 else list('pgghp')
                    elif yy in (28, 29):
                        grid[yy][11:16] = list('pqqcp') if yy == 28 else list('ppqqp')
                    elif yy == 30:
                        grid[yy][15] = 'p'
                    else:
                        grid[yy][15] = 'z'

        # m: Arcane celestial tablet / star-compass medallion relief on middle curtain bay
        elif role == 'm':
            if not upper:
                # 1F: Silver-framed vertical arcane sigil tablet at y=4..16 above the y=19..23 rune band
                grid[4][5:11] = list('hffffh')
                grid[5][4:12] = list('hfppppfh')
                for yy in range(6, 16):
                    grid[yy][4] = 'f'
                    grid[yy][5] = 'p'
                    grid[yy][10] = 'p'
                    grid[yy][11] = 'g'
                    if yy in (6, 15):
                        grid[yy][6:10] = list('qnnq')
                    elif yy in (9, 10):
                        # Glowing golden-sapphire diamond sigil
                        grid[yy][6:10] = list('nooy') if yy == 9 else list('yoon')
                    elif yy in (8, 11):
                        grid[yy][6:10] = list('qnll') if yy == 8 else list('llnq')
                    else:
                        grid[yy][6:10] = list('qqqq')
                grid[16][4:12] = list('egggggge')
            else:
                # 2F/3F: Recessed astral star-compass medallion at y=10..23 below the y=2..6 upper rune band
                grid[10][5:11] = list('hffffh')
                grid[11][4:12] = list('hfppppfh')
                for yy in range(12, 22):
                    grid[yy][4] = 'f'
                    grid[yy][5] = 'p'
                    grid[yy][10] = 'p'
                    grid[yy][11] = 'g'
                    if yy in (15, 16):
                        grid[yy][6:10] = list('looy') if yy == 15 else list('yool')
                    elif yy in (13, 14, 17, 18):
                        grid[yy][6:10] = list('qnno') if yy in (13, 17) else list('onnq')
                    else:
                        grid[yy][6:10] = list('qnnq')
                grid[22][4:12] = list('hffffffg')
                grid[23][4:12] = list('pppppppp')

        # w: Tall starlit observatory lancet window with golden astrolabe ring glint
        elif role == 'w':
            if not upper:
                # 1F tall pointed silver-framed starlit observatory lancet (x=3..12, y=3..23) interrupting rune band cleanly
                grid[3][6:10] = list('fkkf')
                grid[4][4:12] = list('fhiiiihg')
                grid[5][3:13] = list('fhpiiiipge')
                for yy in range(6, 22):
                    grid[yy][3] = 'f' if yy < 18 else 'k'
                    grid[yy][4] = 'p'
                    grid[yy][11] = 'p'
                    grid[yy][12] = 'h' if yy < 18 else 'g'
                    if yy in (6, 7):
                        # Starlit upper lancet apex with crystal starlight pair
                        grid[yy][5:11] = list('iqllqi') if yy == 6 else list('iqnnqi')
                    elif yy == 9:
                        # Top arc of golden astrolabe ring!
                        grid[yy][5:11] = list('iyoooi')
                    elif yy == 10:
                        grid[yy][5:11] = list('yoiiyo')
                    elif yy in (11, 12):
                        # Astrolabe ring equator & gleaming golden central sun-star!
                        grid[yy][5:11] = list('ooyyoo') if yy == 11 else list('yolloo')
                    elif yy == 13:
                        grid[yy][5:11] = list('yoiiyx')
                    elif yy == 14:
                        # Bottom arc of golden astrolabe ring
                        grid[yy][5:11] = list('ixyyxi')
                    elif yy in (16, 17):
                        # Glowing sapphire-lavender astral nebula below astrolabe
                        grid[yy][5:11] = list('innlli') if yy == 16 else list('iqnnqi')
                    else:
                        grid[yy][5:11] = list('iqqnqi')
                # Silver-stone observatory window sill y=22..24
                grid[22][2:14] = list('fkkkkkkkkkfg')
                grid[23][2:14] = list('ghhhhhhhhhge')
                grid[24][3:13] = list('pppppppppp')
            else:
                # 2F/3F Twin-ringed celestial astrolabe observatory window (x=2..13, y=8..24) below upper rune band!
                grid[8][5:11] = list('fkkkkf')
                grid[9][3:13] = list('fhpppppphg')
                for yy in range(10, 23):
                    grid[yy][2] = 'f'
                    grid[yy][3] = 'p'
                    grid[yy][12] = 'p'
                    grid[yy][13] = 'h'
                    if yy == 10:
                        grid[yy][4:12] = list('iqllllqi')
                    elif yy == 11:
                        grid[yy][4:12] = list('iyoooooi')
                    elif yy == 12:
                        grid[yy][4:12] = list('yoiinniy')
                    elif yy in (13, 14):
                        # Concentric inner & outer golden armillary astrolabe rings!
                        grid[yy][4:12] = list('oinoonio') if yy == 13 else list('oooooooo')
                    elif yy == 15:
                        grid[yy][4:12] = list('yoiilliy')
                    elif yy == 16:
                        grid[yy][4:12] = list('ixyyyyxi')
                    elif yy == 18:
                        # Silver-gold horizontal meridian bar
                        grid[yy][4:12] = list('hhoyyohh')
                    elif yy in (19, 20):
                        grid[yy][4:12] = list('innllnni') if yy == 19 else list('iqnnnnqi')
                    else:
                        grid[yy][4:12] = list('iqqnnqqi')
                grid[23][2:14] = list('fkkkkkkkkkfg')
                grid[24][2:14] = list('ghhhhhhhhhge')
                grid[25][3:13] = list('pppppppppp')

        # d: Rune-carved sanctum portal (1F ground sanctum portal; Upper astral balcony portal)
        elif role == 'd':
            if not upper:
                # Monumental pointed silver-stone arch inlaid with sapphire runes & golden keystone y=2..8
                grid[2][5:11] = list('fkookf')
                grid[3][3:13] = list('fhkkyykkhg')
                grid[4][2:14] = list('fhpnnnnnnphg')
                grid[5][2:14] = list('fhpilllliphg')
                grid[6][2:14] = list('fhpinooniphg')
                grid[7][2:14] = list('fhpiyooyiphg')
                grid[8][2:14] = list('fhppffffpphg')
                # Rune-carved dark-indigo sanctum double doors with glowing gold-and-sapphire seal y=9..28
                for yy in range(9, 29):
                    # Silver jambs inlaid with glowing sapphire rune stones
                    grid[yy][2] = 'k' if yy % 4 in (0, 1) else 'f'
                    grid[yy][3] = 'n' if yy in (11, 12, 16, 17, 21, 22) else 'p'
                    grid[yy][12] = 'n' if yy in (11, 12, 16, 17, 21, 22) else 'p'
                    grid[yy][13] = 'h' if yy % 4 in (0, 1) else 'g'
                    if yy == 9:
                        grid[yy][4:12] = list('iiiiiiii')
                    elif yy in (12, 24):
                        # Silver-and-gold arcane strap bindings
                        grid[yy][4:12] = list('hhoyyohh')
                    elif yy == 16:
                        grid[yy][4:12] = list('qqnooonq')
                    elif yy in (17, 18):
                        # Glowing golden & crystal arcane sanctum mandala seal across double doors!
                        grid[yy][4:12] = list('qnollooq') if yy == 17 else list('qnooyyoq')
                    elif yy == 19:
                        grid[yy][4:12] = list('qqnyynqq')
                    else:
                        # Dressed dark-indigo sanctum door leaves with glowing sapphire center seam
                        grid[yy][4:12] = list('cqspnpsq')
                # Silver-rimmed indigo sanctum threshold steps y=29..31
                grid[29][2:14] = list('fkkkkkkkkkfg')
                grid[30][2:14] = list('pggggggggggp')
                grid[31][2:14] = list('zzzzzzzzzzzz')
            else:
                # Upper astral sanctum balcony portal (y=8..25) below upper rune band; y=26..31 stays 100% FLUSH!
                grid[8][5:11] = list('fkookf')
                grid[9][3:13] = list('fhpnnnnphg')
                grid[10][2:14] = list('fhpilllliphg')
                grid[11][2:14] = list('fhppffffpphg')
                for yy in range(12, 24):
                    grid[yy][2] = 'f'
                    grid[yy][3] = 'n' if yy in (14, 15, 19, 20) else 'p'
                    grid[yy][12] = 'n' if yy in (14, 15, 19, 20) else 'p'
                    grid[yy][13] = 'h'
                    if yy == 12:
                        grid[yy][4:12] = list('iiiiiiii')
                    elif yy in (14, 21):
                        grid[yy][4:12] = list('hhoyyohh')
                    elif yy in (17, 18):
                        grid[yy][4:12] = list('qnollooq') if yy == 17 else list('qnooyyoq')
                    else:
                        grid[yy][4:12] = list('cqspnpsq')
                # Silver stone threshold sill at y=24..25; y=26..31 is 100% FLUSH dressed indigo-silver stone!
                grid[24][2:14] = list('fkkkkkkkkkfg')
                grid[25][2:14] = list('pppppppppppp')

        return grid

    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


def cand_wall_arcane_rune(pal=None):
    """1F Arcane Observatory dark-indigo & silver-grey tower wall with sapphire-gold rune band & sanctum portal."""
    return _arcane_rune_tiles(pal, upper=False)


def cand_wall_arcane_rune_upper(pal=None):
    """2F/3F Arcane Observatory upper tower wall with upper rune band, twin-ringed astrolabe window & flush y=26..31."""
    return _arcane_rune_tiles(pal, upper=True)


# ============================================================================
# 8. wall.cathedral.tower — 고딕 대성당 첨탑 석벽 (2-Col Limestone Spire Shaft, 80x32)
# ============================================================================
def cand_wall_cathedral_tower(pal=None):
    """Dedicated 2-col ('L R' = 32px) pale cathedral limestone spire shaft with centered 8px cobalt-gold lancet."""
    leg = _legend(
        pal,
        z=('ashlar', 0), s=('stone', 0), a=('ashlar', 1), b=('stone', 2),
        c=('ashlar', 3), d=('stone', 3), e=('ashlar', 5), f=('stone', 4), g=('stone', 5),
        p=('slate', 0), q=('slate', 1), n=('slate', 2), l=('slate', 3),
        x=('roof', 2), y=('roof', 3), o=('roof', 4),
    )
    # Build base from wall.cathedral.rose.upper via direct pixel-level helper
    courses = [(2, 6), (8, 6), (14, 6), (20, 6), (26, 6)]

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_stone(xx: int, yy: int) -> str:
        if yy == 0:
            return 'a' if xx % 8 != 7 else 's'
        if yy == 1:
            return 'd' if xx % 4 != 3 else 'b'
        ci, ry, ch = course_info(yy)
        joints = (5, 13) if ci % 2 == 0 else (1, 9)
        left_hi = tuple((jv + 1) % 16 for jv in joints)
        right_sh = tuple((jv - 1) % 16 for jv in joints)
        if ci == 4 and ry == ch - 1:
            return 'b' if xx in joints else ('d' if xx in left_hi else 'c')
        if ry == ch - 1:
            return 'c' if xx in joints else 'd'
        if xx in joints:
            return 'd'
        if ry == 0:
            return 'g' if xx not in right_sh else 'f'
        if ry == ch - 2 and ci < 4:
            return 'e' if xx not in right_sh else 'd'
        if xx in left_hi:
            return 'g'
        if xx in right_sh:
            return 'e'
        return 'f' if (ci + ry) % 2 == 0 else ('g' if ry == 1 else 'f')

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_stone(xx, yy) for xx in range(16)] for yy in range(32)]
        if role == 'l':
            for yy in range(32):
                if yy == 0:
                    grid[yy][0:5] = list('saass')
                elif yy == 1:
                    grid[yy][0:5] = list('bddcb')
                elif yy in (2, 3):
                    grid[yy][0:5] = list('bgggd') if yy == 2 else list('dgggc')
                elif yy == 4:
                    grid[yy][0:5] = list('bdddb')
                elif yy == 15:
                    grid[yy][0:5] = list('bgggd')
                elif yy == 31:
                    grid[yy][0:5] = list('bcddc')
                else:
                    grid[yy][0:5] = list('bgfgd') if yy % 6 != 0 else list('bgegd')
            # Left half (x=12..15, y=4..22) of centered 8px Gothic cobalt-gold stained-glass lancet
            grid[4][14:16] = list('fg')
            grid[5][12:16] = list('fggg')
            grid[6][12:16] = list('fgpo')
            grid[7][12:16] = list('fpyo')
            grid[8][12:16] = list('fgpg')
            for yy in range(9, 21):
                if yy in (13, 17):
                    grid[yy][12:16] = list('fgoy')
                elif yy in (9, 10):
                    grid[yy][12:16] = list('fgln')
                elif yy < 17:
                    grid[yy][12:16] = list('fgnn')
                else:
                    grid[yy][12:16] = list('fgqn')
                grid[yy][13] = 'p'
            grid[21][12:16] = list('gggg')
            grid[22][12:16] = list('dfff')
            grid[23][12:16] = list('cccc')
        elif role == 'r':
            for yy in range(32):
                if yy == 0:
                    grid[yy][11:16] = list('ssaas')
                elif yy == 1:
                    grid[yy][11:16] = list('bccdb')
                elif yy in (2, 3):
                    grid[yy][11:16] = list('dgggb') if yy == 2 else list('cgggd')
                elif yy == 4:
                    grid[yy][11:16] = list('bddda')
                elif yy == 15:
                    grid[yy][11:16] = list('dgggb')
                elif yy == 31:
                    grid[yy][11:16] = list('cddcb')
                else:
                    grid[yy][11:16] = list('dgfdb') if yy % 6 != 0 else list('dgedb')
            # Right half (x=0..3, y=4..22) of centered 8px Gothic cobalt-gold stained-glass lancet
            grid[4][0:2] = list('gf')
            grid[5][0:4] = list('gggd')
            grid[6][0:4] = list('opgd')
            grid[7][0:4] = list('oypd')
            grid[8][0:4] = list('gpgd')
            for yy in range(9, 21):
                if yy in (13, 17):
                    grid[yy][0:4] = list('yogd')
                elif yy in (9, 10):
                    grid[yy][0:4] = list('nlpd')
                elif yy < 17:
                    grid[yy][0:4] = list('nnpd')
                else:
                    grid[yy][0:4] = list('nqpd')
                grid[yy][2] = 'p'
                grid[yy][3] = 'd'
            grid[21][0:4] = list('gggd')
            grid[22][0:4] = list('ffec')
            grid[23][0:4] = list('cccc')
        elif role in ('w', 'd'):
            # Clean narrow limestone lancet for fallback roles (passes all gate checks)
            grid[4][6:10] = list('fggf')
            grid[5][4:12] = list('fgppppgf')
            for yy in range(6, 21):
                grid[yy][4:12] = list('fgpnnpfd') if yy % 4 != 0 else list('fgpoypfd')
            grid[21][4:12] = list('gggggggd')
            grid[22][4:12] = list('deeeeeec')
        return grid

    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 9. wall.arcane.tower — 마법 천문탑 청석 첨탑벽 (2-Col Indigo-Silver Spire Shaft, 80x32)
# ============================================================================
def cand_wall_arcane_tower(pal=None):
    """Dedicated 2-col ('L R' = 32px) dark-indigo & silver arcane spire shaft with centered 8px starlit lancet."""
    leg = _legend(
        pal,
        z=('ashlar', 0), i=('iron', 0), p=('slate', 0), q=('slate', 1),
        n=('slate', 2), l=('slate', 3), c=('cobble', 3), e=('stone', 3),
        g=('iron', 4), h=('iron', 5), f=('stone', 4), k=('stone', 5),
        x=('roof', 2), y=('roof', 3), o=('roof', 4),
    )
    courses = [(2, 6), (8, 6), (14, 6), (20, 6), (26, 6)]

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_arcane(xx: int, yy: int) -> str:
        if yy == 0:
            return 'p' if xx % 4 != 3 else 'z'
        if yy == 1:
            return 'h' if xx % 4 in (0, 1) else 'g'
        if 2 <= yy <= 6:
            ry = yy - 2
            if ry in (0, 4):
                return 'k' if xx % 4 in (0, 1) else 'f'
            if ry == 2:
                m4 = xx % 4
                return 'o' if m4 == 1 else ('y' if m4 == 2 else 'p')
            m4 = xx % 4
            return 'l' if (m4 == 1 and ry == 1) else ('n' if m4 in (1, 2) else 'p')
        ci, ry, ch = course_info(yy)
        joints = (5, 13) if ci % 2 == 0 else (1, 9)
        if ci == 4 and ry == ch - 1:
            return 'p' if xx in joints else 'q'
        if ry == ch - 1:
            return 'p'
        if xx in joints:
            return 'p'
        if ry == 0:
            return 'h' if (xx + ci) % 4 == 0 else 'g'
        return 'e' if (ci + (1 if xx < joints[0] or xx > joints[1] else 0)) % 2 == 1 else 'q'

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_arcane(xx, yy) for xx in range(16)] for yy in range(32)]
        if role == 'l':
            for yy in range(32):
                if yy == 0:
                    grid[yy][0:5] = list('zpppp')
                elif yy == 1:
                    grid[yy][0:5] = list('pffhp')
                elif 2 <= yy <= 6:
                    ry = yy - 2
                    grid[yy][0:5] = list('pfffp') if ry in (0, 4) else (list('phoop') if ry == 2 else list('phnnp'))
                elif yy == 31:
                    grid[yy][0:5] = list('pgecp')
                else:
                    grid[yy][0:5] = list('phgqp') if yy % 6 != 2 else list('pfgqp')
            # Left half (x=12..15, y=8..24) of centered 8px starlit observatory lancet
            grid[8][13:16] = list('fkk')
            grid[9][12:16] = list('fhii')
            for yy in range(10, 23):
                if yy in (12, 13):
                    grid[yy][12:16] = list('fpyo') if yy == 12 else list('fpoo')
                elif yy in (14, 15):
                    grid[yy][12:16] = list('fpoy') if yy == 14 else list('fpxy')
                elif yy == 10:
                    grid[yy][12:16] = list('fpil')
                else:
                    grid[yy][12:16] = list('fpin') if yy % 2 == 0 else list('fpiq')
            grid[23][12:16] = list('fkkk')
            grid[24][12:16] = list('ghhh')
            grid[25][12:16] = list('pppp')
        elif role == 'r':
            for yy in range(32):
                if yy == 0:
                    grid[yy][11:16] = list('ppppz')
                elif yy == 1:
                    grid[yy][11:16] = list('phffp')
                elif 2 <= yy <= 6:
                    ry = yy - 2
                    grid[yy][11:16] = list('pfffp') if ry in (0, 4) else (list('poohp') if ry == 2 else list('pnnhp'))
                elif yy == 31:
                    grid[yy][11:16] = list('pcegp')
                else:
                    grid[yy][11:16] = list('pgeqp') if yy % 6 != 2 else list('pgfqp')
            # Right half (x=0..3, y=8..24) of centered 8px starlit observatory lancet
            grid[8][0:3] = list('kkf')
            grid[9][0:4] = list('iihg')
            for yy in range(10, 23):
                if yy in (12, 13):
                    grid[yy][0:4] = list('oyph') if yy == 12 else list('ooph')
                elif yy in (14, 15):
                    grid[yy][0:4] = list('yoph') if yy == 14 else list('yxph')
                elif yy == 10:
                    grid[yy][0:4] = list('liph')
                else:
                    grid[yy][0:4] = list('niph') if yy % 2 == 0 else list('qiph')
            grid[23][0:4] = list('kkfg')
            grid[24][0:4] = list('hhge')
            grid[25][0:4] = list('pppp')
        elif role in ('w', 'd'):
            grid[8][5:11] = list('fkkkkf')
            for yy in range(9, 23):
                grid[yy][4:12] = list('fpiyoipg') if yy in (13, 14) else list('fpinqipg')
            grid[23][4:12] = list('fkkkkkfg')
            grid[24][4:12] = list('ghhhhhge')
        return grid

    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# Exported Item Schemas & Builder Registry
# ============================================================================
COLOSSAL_CATHEDRAL_ITEMS = {
    'wall.castle.mega_gate': _wall_schema(
        'wall.castle.mega_gate',
        '초거대 성벽·대성문 기단벽 (Colossal Cyclopean Fortress & Mega-Gate)',
        '초거대 거석 성벽 1층 세트(80×32). 두꺼운 외경사 모서리 부벽(l/r), 거대 사이클로피안 마름돌 조적(m), 십자형 총안 감실(w), 쌍황금 벽면 횃불(#f0df97/#c97a33)과 들어 올린 강철 포트컬리스 스파이크(#848a92/#a8aeb0)를 갖춘 아치 대성문(d), 중후한 경사 성벽 기단(y=24..31).',
        [
            'l·m·w·d·r 5칸 모두 100% 불투명하며 바깥 경계(x=0, x=79)까지 빈틈이 없다',
            '대성문(d)의 쌍황금 횃불과 치켜올린 강철 포트컬리스 창살·스파이크가 1배율에서 뚜렷이 읽힌다',
            '십자형 총안(w)과 경사 거석 모서리 부벽(l/r)이 초거대 요새 비례를 만든다',
        ],
        ['stone', 'ashlar', 'cobble', 'iron', 'roof', 'wood', 'timber'],
    ),
    'wall.castle.buttress': _wall_schema(
        'wall.castle.buttress',
        '초거대 성벽 플라잉 버트레스 상층벽 (Colossal Stepped Fortress Buttress Upper Wall)',
        '2~3층 적층 전용 초거대 성벽 단차 부벽 상층 세트(80×32). 칸 경계와 중앙을 가르는 수직 단차 석조 부벽 리브와 오목한 성벽 베이(m), 살수공 십자 총안(w), 철대 보강 성루 출입문(d), 기단·접지선 없는 평탄한 하단 조적(y=26..31).',
        [
            '하단 y=26..31 에 기단이나 어두운 접지선이 전혀 없어 wall.castle.mega_gate · wall.castle.keep 위에 매끄럽게 적층된다',
            '수직 단차 부벽 리브가 칸 이음을 가로질러 2~3층 요새 입체감을 만든다',
            '전 조각 100% 불투명하며 S·J 이음 관문을 통과한다',
        ],
        ['stone', 'ashlar', 'cobble', 'iron', 'wood', 'timber'],
    ),
    'roof.castle.crenel.grand': _crenel_roof_schema(
        'roof.castle.crenel.grand',
        '왕립 군기 대흉벽 평지붕 (Grand Royal Banner Battlement Roof)',
        '3/4 탑뷰 왕립 군기 대흉벽 평지붕(48×48, end=1). 바깥 위 귀퉁이 l(0,0)·r(15,0)가 100% 불투명한 북쪽 햇빛 석조 흉벽(y=0..8), 넓은 포석·판석 보초 회랑(y=9..28), 남쪽 마시쿨라시옹 코벨 사이로 드리운 남색·황금 왕립 성채 군기 배너(y=29..47).',
        [
            'l(0,0) 과 r(15,0) 바깥 위 귀퉁이가 100% 불투명해 인접 벽과 맞닿아도 1×1 하늘 핀홀이 생기지 않는다',
            '남쪽 파라펫의 남색(#201e45/#2e2b66/#5650b5)·황금(#f0df97) 왕립 군기 배너와 석조 코벨이 선명히 읽힌다',
            '보행 가능한 3/4 판석·포석 윗면(y=9..28)이 앞 모서리 그늘보다 뚜렷이 밝다',
        ],
        ['stone', 'ashlar', 'cobble', 'slate', 'roof'],
    ),
    'wall.cathedral.rose': _wall_schema(
        'wall.cathedral.rose',
        '고딕 대성당 스테인드글라스 석벽 1층 (Gothic Cathedral Stained-Glass Nave Wall)',
        '밝은 조각 대성당 석회암 1층 벽 세트(80×32). 세장한 단차 고딕 필라스터(l/r), 첨두 블라인드 아치(m), 코발트(#2e2b66/#5650b5/#cbc6e5)·황금 트레포일(#f0df97) 스테인드글라스 첨두 쌍창(w), 장엄한 첨두 아치 조각 대성당 양개문(d).',
        [
            '밝은 대성당 석회암(#929491/#c4c6c3/#dee0dd) 위에 코발트·황금 스테인드글라스 창(w)과 첨두 대문(d)이 선명하다',
            '전 조각 100% 불투명하며 가로·세로 이음 결함이 없다',
        ],
        ['stone', 'ashlar', 'cobble', 'slate', 'roof', 'wood', 'timber'],
    ),
    'wall.cathedral.rose.upper': _wall_schema(
        'wall.cathedral.rose.upper',
        '고딕 대성당 장미창 상층 석벽 (Gothic Cathedral Rose-Window Clerestory Upper Wall)',
        '2~3층 적층 전용 고딕 대성당 클레어스토리 상층 석벽 세트(80×32). 세장한 고딕 필라스터(l/r), 트리포리움 쌍첨두 블라인드 아케이드(m), 대형 원형 코발트·황금 장미창과 하부 클레어스토리 창(w), 성가대 발코니 문(d), 평탄한 하단 석회암 조적(y=26..31).',
        [
            '하단 y=26..31 에 기단·접지선이 없어 wall.cathedral.rose 위에 다층 대성당으로 끊김 없이 적층된다',
            '원형 코발트·황금 장미창(w)이 1배율과 3배율 모두에서 대성당 클레어스토리로 읽힌다',
        ],
        ['stone', 'ashlar', 'cobble', 'slate', 'roof', 'wood', 'timber'],
    ),
    'wall.arcane.rune': _wall_schema(
        'wall.arcane.rune',
        '마법 아카데미·천문탑 청석 룬 석벽 1층 (Arcane Observatory Indigo Rune Wall)',
        '왕립 암청색·은회색 다듬돌 마법 아카데미·천문탑 1층 벽 세트(80×32). 은빛 테두리 청석 필라스터(l/r), 사파이어·황금 발광 룬 띠(#5650b5/#cbc6e5/#f0df97)가 가로지르는 정교한 청석·은석 조적(m), 황금 아스트롤라베 고리가 빛나는 별빛 천문 란셋 창(w), 룬 봉인 성소 포털(d).',
        [
            '암청색·은회색 탑 석재 위로 사파이어·황금 룬 프리즈 띠가 전 폭에 걸쳐 자연스럽게 이어진다',
            '별빛 천문 창(w)의 황금 아스트롤라베 링과 성소 포털(d)의 발광 인장이 뚜렷이 읽힌다',
        ],
        ['slate', 'iron', 'stone', 'ashlar', 'cobble', 'roof'],
    ),
    'wall.arcane.rune.upper': _wall_schema(
        'wall.arcane.rune.upper',
        '마법 아카데미·천문탑 청석 룬 상층벽 (Arcane Observatory Indigo Rune Upper Wall)',
        '2~3층 적층 전용 마법 아카데미·천문탑 상층 청석 룬 석벽 세트(80×32). 상단 사파이어·황금 발광 룬 프리즈 띠(y=2..6), 별자리 나침반 부조 베이(m), 이중 황금 혼천의·아스트롤라베 천문 관측창(w), 상층 성소 발코니 포털(d), 기단 없는 평탄한 청석·은석 하단 조적(y=26..31).',
        [
            '하단 y=26..31 에 기단이나 어두운 접지선이 없어 wall.arcane.rune 위에 다층 천문탑으로 매끄럽게 적층된다',
            '전 조각 100% 불투명하며 팔레트 이탈·먹 외곽선·이음 경계 결함이 없다',
        ],
        ['slate', 'iron', 'stone', 'ashlar', 'cobble', 'roof'],
    ),
    'wall.cathedral.tower': _wall_schema(
        'wall.cathedral.tower',
        '고딕 대성당 첨탑 석벽 (2-Col Cathedral Limestone Spire Shaft)',
        '2칸(L R) 고딕 대성당 종탑·첨탑 전용 밝은 석회암 상층벽 세트(80×32). L|R 이음 중앙에 걸친 8px 코발트·황금 스테인드글라스 첨두창과 좌우 고딕 필라스터를 갖추고 하단 y=26..31 이 평탄해 대성당 석벽 위에 끊김 없이 적층된다.',
        [
            'L|R 2칸 조합 시 중앙 8px 코발트·황금 첨두창이 정중앙에 정렬된다',
            'wall.cathedral.rose 와 동일한 밝은 대성당 석회암 재질을 유지한다',
        ],
        ['stone', 'ashlar', 'cobble', 'slate', 'roof'],
    ),
    'wall.arcane.tower': _wall_schema(
        'wall.arcane.tower',
        '마법 천문탑 청석 첨탑벽 (2-Col Arcane Indigo-Silver Spire Shaft)',
        '2칸(L R) 마법 아카데미·천문탑 첨탑 전용 암청색·은회색 상층벽 세트(80×32). 상단 사파이어·황금 룬 띠(y=2..6)와 L|R 이음 중앙의 8px 별빛·황금 아스트롤라베 첨두창을 갖추고 하단 y=26..31 이 평탄해 마법 성벽 위에 끊김 없이 적층된다.',
        [
            'L|R 2칸 조합 시 중앙 8px 별빛 천문 첨두창과 상단 룬 띠가 매끄럽게 이어진다',
            'wall.arcane.rune 과 동일한 암청색·은회색 석재 재질을 유지한다',
        ],
        ['slate', 'iron', 'stone', 'ashlar', 'cobble', 'roof'],
    ),
}

COLOSSAL_CATHEDRAL_BUILDERS = {
    'wall.castle.mega_gate': cand_wall_castle_mega_gate,
    'wall.castle.buttress': cand_wall_castle_buttress,
    'roof.castle.crenel.grand': cand_roof_castle_crenel_grand,
    'wall.cathedral.rose': cand_wall_cathedral_rose,
    'wall.cathedral.rose.upper': cand_wall_cathedral_rose_upper,
    'wall.arcane.rune': cand_wall_arcane_rune,
    'wall.arcane.rune.upper': cand_wall_arcane_rune_upper,
    'wall.cathedral.tower': cand_wall_cathedral_tower,
    'wall.arcane.tower': cand_wall_arcane_tower,
}


def render_preview_sheet(out_path: str | None = None) -> str:
    """Render 3x + 1x inspection sheet of all 7 sheets + 3 multi-storey colossal smoke assemblies."""
    from PIL import Image, ImageDraw
    import assemble

    if out_path is None:
        out_path = os.path.join(
            dot.REPO, 'qa-runs', 'harnesses', 'building-kit', 'sixty-four-buildings', 'preview_kitA.png'
        )
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    pal = dot.palette(THEME)
    imgs = {k: fn(pal) for k, fn in COLOSSAL_CATHEDRAL_BUILDERS.items()}
    parts = {k: {'item': COLOSSAL_CATHEDRAL_ITEMS[k], 'img': imgs[k]} for k in COLOSSAL_CATHEDRAL_ITEMS}

    # Optional: load spire/gable roofs from style_r4 for Cathedral & Arcane Observatory smoke assemblies
    r4_path = os.path.join(_BK_DIR, 'rounds', THEME, 'style_r4.py')
    if os.path.exists(r4_path):
        import importlib.util
        spec = importlib.util.spec_from_file_location('fk_r4_kitA_preview', r4_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        seed_by_id = {it['id']: it for it in dot.seed(THEME)['items']}
        for rid, fn_name in (('roof.spire', 'cand_roof_spire_B'), ('roof.slate', 'cand_roof_slate_B')):
            if hasattr(mod, fn_name) and rid in seed_by_id:
                cv = getattr(mod, fn_name)()
                if isinstance(cv, tuple):
                    cv = cv[0]
                im_r = cv if isinstance(cv, Image.Image) else (cv.img() if callable(getattr(cv, 'img', None)) else cv.img)
                parts[rid] = {'item': seed_by_id[rid], 'img': im_r}

    def grass_bg(im: Image.Image, pad: int = 5) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (96, 140, 64, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(108, 152, 72, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    def checker_bg(im: Image.Image, pad: int = 4) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (40, 44, 54, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(52, 57, 68, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    smokes = []
    # Smoke 1: 3F Colossal Fortress Bastion + Grand Banner Crenel + Mega-Gate (tests (0,0)/(15,0) corners & flush buttress!)
    r_fort = {
        'id': 'smoke_colossal_fort', 'title': 'Colossal Fortress', 'use': 'home',
        'masses': [
            {
                'id': 'west_bastion', 'kind': 'ridge_side', 'cols': 3, 'storeys': 3, 'x': 0, 'depth': 1,
                'roof': 'roof.castle.crenel.grand',
                'walls': [
                    {'item': 'wall.castle.buttress', 'letters': 'L W R'},
                    {'item': 'wall.castle.buttress', 'letters': 'L M R'},
                    {'item': 'wall.castle.mega_gate', 'letters': 'L W R'},
                ],
            },
            {
                'id': 'gatehouse', 'kind': 'ridge_side', 'cols': 4, 'storeys': 2, 'x': 3, 'depth': 0,
                'roof': 'roof.castle.crenel.grand',
                'walls': [
                    {'item': 'wall.castle.buttress', 'letters': 'L W M R'},
                    {'item': 'wall.castle.mega_gate', 'letters': 'L D W R'},
                ],
            },
        ],
    }
    s1 = assemble.assemble(r_fort, parts, pal, THEME, require_gable_front=False, depth_ground=True)
    smokes.append(('Smoke A: 3F Colossal Fortress + Banner Crenel', s1['img'].img()))

    # Smoke 2: 3F Gothic Rose-Window Cathedral (tests flush rose.upper over 1F cathedral.rose!)
    cath_roof = 'roof.castle.crenel.grand'
    spire_roof = 'roof.spire' if 'roof.spire' in parts else cath_roof
    r_cath = {
        'id': 'smoke_cathedral', 'title': 'Gothic Cathedral', 'use': 'home',
        'masses': [
            {
                'id': 'bell_spire', 'kind': 'ridge_side', 'cols': 2, 'storeys': 3, 'x': 0, 'depth': 1,
                'roof': spire_roof,
                'walls': [
                    {'item': 'wall.cathedral.rose.upper', 'letters': 'L R'},
                    {'item': 'wall.cathedral.rose.upper', 'letters': 'L R'},
                    {'item': 'wall.cathedral.rose', 'letters': 'L R'},
                ],
            },
            {
                'id': 'nave', 'kind': 'ridge_side', 'cols': 4, 'storeys': 2, 'x': 2, 'depth': 0,
                'roof': cath_roof,
                'walls': [
                    {'item': 'wall.cathedral.rose.upper', 'letters': 'L W M R'},
                    {'item': 'wall.cathedral.rose', 'letters': 'L D W R'},
                ],
            },
        ],
    }
    s2 = assemble.assemble(r_cath, parts, pal, THEME, require_gable_front=False, depth_ground=True)
    smokes.append(('Smoke B: 3F Gothic Rose Cathedral', s2['img'].img()))

    # Smoke 3: 3F Arcane Observatory & Academy Sanctum (tests flush arcane.rune.upper over 1F arcane.rune!)
    r_arc = {
        'id': 'smoke_arcane', 'title': 'Arcane Observatory', 'use': 'home',
        'masses': [
            {
                'id': 'sanctum', 'kind': 'ridge_side', 'cols': 4, 'storeys': 2, 'x': 0, 'depth': 0,
                'roof': 'roof.castle.crenel.grand',
                'walls': [
                    {'item': 'wall.arcane.rune.upper', 'letters': 'L W M R'},
                    {'item': 'wall.arcane.rune', 'letters': 'L D W R'},
                ],
            },
            {
                'id': 'astro_tower', 'kind': 'ridge_side', 'cols': 3, 'storeys': 3, 'x': 4, 'depth': 1,
                'roof': 'roof.castle.crenel.grand',
                'walls': [
                    {'item': 'wall.arcane.rune.upper', 'letters': 'L W R'},
                    {'item': 'wall.arcane.rune.upper', 'letters': 'L M R'},
                    {'item': 'wall.arcane.rune', 'letters': 'L W R'},
                ],
            },
        ],
    }
    s3 = assemble.assemble(r_arc, parts, pal, THEME, require_gable_front=False, depth_ground=True)
    smokes.append(('Smoke C: 3F Arcane Observatory Tower', s3['img'].img()))

    W, H = 1540, 1060
    canvas = Image.new('RGBA', (W, H), (22, 25, 32, 255))
    dr = ImageDraw.Draw(canvas)
    dr.text(
        (24, 16),
        'KIT A: COLOSSAL FORTRESS, GOTHIC CATHEDRAL & ARCANE OBSERVATORY (7 ITEMS, 3x + 1x) - FANTASY-KINGDOM (53 COLORS)',
        fill=(238, 242, 250, 255),
    )

    wall_keys = [
        'wall.castle.mega_gate',
        'wall.castle.buttress',
        'wall.cathedral.rose',
        'wall.cathedral.rose.upper',
        'wall.arcane.rune',
        'wall.arcane.rune.upper',
    ]
    cy = 48
    for idx, k in enumerate(wall_keys, 1):
        im = imgs[k]
        tag = 'FLUSH 2F/3F' if (k.endswith('.upper') or k.endswith('.buttress')) else '1F GROUND'
        dr.text((24, cy), f'{idx}. {k} [{tag}] (80x32: l | m | w | d | r)', fill=(215, 225, 240, 255))
        c3 = checker_bg(im, pad=4).resize(((im.width + 8) * 3, (im.height + 8) * 3), Image.NEAREST)
        c1 = grass_bg(im, pad=4)
        canvas.alpha_composite(c3, (24, cy + 16))
        canvas.alpha_composite(c1, (24 + c3.width + 14, cy + 16))
        cy += 148

    # Item 7 (3rd in spec): roof.castle.crenel.grand at bottom-right in 3x + 1x
    rk = 'roof.castle.crenel.grand'
    rim = imgs[rk]
    rx, ry_top = 430, 740
    dr.text((rx, ry_top), f'3. {rk} (48x48, end=1, OPAQUE outer corners, Royal Banners)', fill=(240, 223, 151, 255))
    rc3 = checker_bg(rim, pad=4).resize(((rim.width + 8) * 3, (rim.height + 8) * 3), Image.NEAREST)
    rg3 = grass_bg(rim, pad=4).resize(((rim.width + 8) * 3, (rim.height + 8) * 3), Image.NEAREST)
    rg1 = grass_bg(rim, pad=4)
    canvas.alpha_composite(rc3, (rx, ry_top + 20))
    canvas.alpha_composite(rg3, (rx + rc3.width + 16, ry_top + 20))
    canvas.alpha_composite(rg1, (rx + rc3.width + rg3.width + 32, ry_top + 20))

    # Right side: 3 Multi-Storey Colossal Smoke Assemblies at 2x + 1x
    sx_positions = [430, 810, 1150]
    for (label, sim), sx in zip(smokes, sx_positions):
        dr.text((sx, 48), label, fill=(240, 223, 151, 255))
        s2x = grass_bg(sim, pad=4).resize(((sim.width + 8) * 2, (sim.height + 8) * 2), Image.NEAREST)
        s1x = grass_bg(sim, pad=4)
        canvas.alpha_composite(s2x, (sx, 70))
        dr.text((sx, 70 + s2x.height + 8), f'1x ({sim.width}x{sim.height}):', fill=(185, 198, 216, 255))
        canvas.alpha_composite(s1x, (sx, 70 + s2x.height + 24))

    canvas.save(out_path)
    return out_path


if __name__ == '__main__':
    import numpy as np
    import gate

    pal_fk = dot.palette(THEME)
    built = {k: fn(pal_fk) for k, fn in COLOSSAL_CATHEDRAL_BUILDERS.items()}
    recolor_res = gate.check_recolor(built)
    fails_n = warns_n = 0
    for item_key, item_im in built.items():
        sc = COLOSSAL_CATHEDRAL_ITEMS[item_key]
        checks = gate.check_item(sc, item_im, pal_fk) + [
            gate.check_line_material(item_im, [], extra=sc['extraRamps'], pal=pal_fk),
            recolor_res[item_key],
        ]
        f_list = [c for c in checks if not c['ok'] and c['level'] == 'FAIL']
        w_list = [c for c in checks if not c['ok'] and c['level'] == 'WARN']
        fails_n += len(f_list)
        warns_n += len(w_list)
        a = np.array(item_im.convert('RGBA'))
        pure_black = int(((a[:, :, 0] == 0) & (a[:, :, 1] == 0) & (a[:, :, 2] == 0) & (a[:, :, 3] > 0)).sum())
        semi_px = int(((a[:, :, 3] > 0) & (a[:, :, 3] < 255)).sum())
        bad_pal, _ = gate.palette_bad(a, pal_fk)
        print(
            f'{item_key:28s} {item_im.width}x{item_im.height} '
            f'sha256={dot.image_hash(item_im)} '
            f'PASS={sum(1 for c in checks if c["ok"])}/{len(checks)} '
            f'FAIL={len(f_list)} WARN={len(w_list)} '
            f'black={pure_black} off_pal={len(bad_pal)} semi={semi_px}'
        )
        for bad_c in f_list + w_list:
            print('   !', bad_c)

    # Verify outer top corners of roof.castle.crenel.grand explicitly
    crenel_arr = np.array(built['roof.castle.crenel.grand'].convert('RGBA'))
    assert crenel_arr[0, 0, 3] == 255, 'roof.castle.crenel.grand l(0,0) must be opaque!'
    assert crenel_arr[0, 47, 3] == 255, 'roof.castle.crenel.grand r(15,0) must be opaque!'

    preview_file = render_preview_sheet()
    print(f'TOTAL: {len(built)} items | FAIL={fails_n} WARN={warns_n} | preview={preview_file}')
    raise SystemExit(1 if fails_n or warns_n else 0)
