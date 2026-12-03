"""Medieval Castle / Fortress modular pixel-art parts for building-kit (fantasy-kingdom).

Standalone patch module providing 8 castle sets strictly locked to
harness-data/building-kit/fantasy-kingdom/palette.json (53 colors, ZERO pure-black,
100% binary alpha):
  1. wall.castle.keep          -> cand_wall_castle_keep(pal)          (80x32, l/m/w/d/r)
  2. wall.castle.keep.upper    -> cand_wall_castle_keep_upper(pal)    (80x32, l/m/w/d/r)
  3. wall.castle.tower         -> cand_wall_castle_tower(pal)         (80x32, l/m/w/d/r)
  4. wall.castle.obsidian      -> cand_wall_castle_obsidian(pal)      (80x32, l/m/w/d/r)
  5. wall.castle.obsidian.upper-> cand_wall_castle_obsidian_upper(pal)(80x32, l/m/w/d/r)
  6. wall.castle.arcade        -> cand_wall_castle_arcade(pal)        (80x32, l/m/w/d/r)
  7. roof.castle.crenel        -> cand_roof_castle_crenel(pal)        (48x48, l/m/r, end=1)
  8. roof.castle.crenel.dark   -> cand_roof_castle_crenel_dark(pal)   (48x48, l/m/r, end=1)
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
ROUND = 'wall-styles-v2-castle'
WAVE = 'castle'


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
            {'id': 'l', 'role': 'l', 'title': '왼끝(귀틀돌)', 'at': [0, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'm', 'role': 'm', 'title': '가운데(반복)', 'at': [1, 0], 'size': [1, 2], 'kind': 'wall', 'tileable': 'x'},
            {'id': 'w', 'role': 'w', 'title': '창 칸', 'at': [2, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'd', 'role': 'd', 'title': '성문 칸', 'at': [3, 0], 'size': [1, 2], 'kind': 'wall'},
            {'id': 'r', 'role': 'r', 'title': '오른끝(귀틀돌)', 'at': [4, 0], 'size': [1, 2], 'kind': 'wall'},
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
                'id': 'l', 'role': 'l', 'title': '왼끝 성채 보루 흉벽',
                'at': [0, 0], 'size': [1, 3], 'kind': 'roof', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'm', 'role': 'm', 'title': '가운데 흉벽(반복)',
                'at': [1, 0], 'size': [1, 3], 'kind': 'roof', 'tileable': 'x', 'qTopRow': False, 'qMin': 0.72,
            },
            {
                'id': 'r', 'role': 'r', 'title': '오른끝 성채 보루 흉벽',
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
# 1. wall.castle.keep — 성채 거석 성벽 (Fortress Ashlar Keep, 80x32)
# ============================================================================
def cand_wall_castle_keep(pal=None):
    """Heavy running-bond dressed fortress ashlar stone with corner quoins, arrow-slit, and portcullis gate."""
    leg = _legend(
        pal,
        # Stone & Ashlar ramps
        z=('ashlar', 0),  # deep mortar crease
        s=('stone', 0),   # cool dark mortar
        t=('stone', 1),   # dark battered plinth
        a=('ashlar', 1),  # shadow stone
        b=('ashlar', 2),  # mid-dark warm stone
        c=('stone', 2),   # cool mid-dark bevel
        d=('ashlar', 3),  # weathered mid ashlar
        e=('stone', 3),   # neutral mid-light stone
        f=('ashlar', 5),  # light dressed ashlar
        g=('stone', 4),   # top/left chisel highlight
        h=('stone', 5),   # crisp specular quoin/sill glint
        # Iron grate & portcullis
        i=('iron', 0),    # deep slit / gatehouse shadow
        j=('iron', 2),    # dark iron bar
        k=('iron', 3),    # mid iron bar
        l=('iron', 4),    # lit iron bar / stud
        m=('iron', 5),    # steel rivet glint
        # Heavy oak double gate
        u=('timber', 1),  # dark oak seam
        v=('wood', 1),    # deep oak shadow
        w=('wood', 2),    # mid-dark oak plank
        x=('wood', 3),    # mid oak plank
        y=('wood', 4),    # lit oak plank
    )

    # 4 heavy 6px ashlar courses across y=2..25; joints at (6,14) on even courses and (2,10) on odd courses
    # so blocks wrap seamlessly across x=15 -> x=0 with ZERO boundary seam!
    courses = [(2, 6), (8, 6), (14, 6), (20, 6)]

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_masonry(xx: int, yy: int) -> str:
        # Top eave/corbel shadow band y=0..1
        if yy == 0:
            return 'z' if xx % 8 in (3, 7) else 's'
        if yy == 1:
            return 's' if xx % 8 == 6 else 'a'
        # Continuous battered fortress stone plinth y=26..31
        if yy == 26:
            # Beveled water-table ledge
            if xx in (5, 13):
                return 'e'
            return 'h' if xx % 8 in (0, 1, 2) else 'g'
        if yy == 27:
            return 'b' if xx in (5, 13) else ('f' if xx % 4 in (0, 1) else 'e')
        if yy == 28:
            return 'a' if xx in (5, 13) else ('d' if xx % 4 == 0 else 'c')
        if yy == 29:
            return 's' if xx in (1, 9) else ('b' if xx % 4 in (2, 3) else 'a')
        if yy == 30:
            return 'z' if xx in (1, 9) else 't'
        if yy == 31:
            return 'z'

        ci, ry, ch = course_info(yy)
        joints = (6, 14) if ci % 2 == 0 else (2, 10)
        left_hi = ((joints[0] + 1) % 16, (joints[1] + 1) % 16)
        right_sh = ((joints[0] - 1) % 16, (joints[1] - 1) % 16)

        # Horizontal mortar bed at bottom of each course
        if ry == ch - 1:
            return 'z' if xx in joints else 's'
        # Vertical chiseled mortar seam
        if xx in joints:
            return 's' if ry == 0 else 'a'
        # Top chisel highlight of block
        if ry == 0:
            if xx in left_hi:
                return 'h' if ci in (1, 2) else 'g'
            if xx in right_sh:
                return 'e'
            return 'g' if ci > 0 else 'f'
        # Bottom shadow bevel of block
        if ry == ch - 2:
            if xx in left_hi:
                return 'd'
            if xx in right_sh:
                return 'a'
            return 'b'
        # Interior dressed block face with subtle weathered stone variation
        if xx in left_hi:
            return 'g' if ry == 1 else 'f'
        if xx in right_sh:
            return 'c' if ry >= 3 else 'd'
        # Subtle chiseled stone texture pockets (2px wide so zero lone pixels)
        if ci == 0 and ry == 2 and xx in (1, 2, 9, 10):
            return 'd'
        if ci == 1 and ry == 2 and xx in (5, 6, 13, 14):
            return 'f'
        if ci == 2 and ry == 3 and xx in (2, 3, 10, 11):
            return 'd'
        if ci == 3 and ry == 2 and xx in (6, 7):
            return 'd'
        return 'e' if (ci + ry) % 2 == 0 else 'f' if ry == 1 else 'd'

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_masonry(xx, yy) for xx in range(16)] for yy in range(32)]

        # Strong alternating long-and-short corner quoins on l and r (100% opaque to outer edge)
        if role == 'l':
            for yy in range(32):
                if yy == 0:
                    grid[yy][0], grid[yy][1] = 'z', 's'
                elif yy == 1:
                    grid[yy][0], grid[yy][1], grid[yy][2] = 's', 'a', 'b'
                elif 2 <= yy <= 25:
                    ci, ry, ch = course_info(yy)
                    qw = 6 if ci % 2 == 0 else 4
                    if ry == ch - 1:
                        grid[yy][0] = 'z'
                        for xx in range(1, qw + 1):
                            grid[yy][xx] = 's'
                    else:
                        grid[yy][0] = 's'
                        grid[yy][1] = 'h' if ry < ch - 2 else 'f'
                        for xx in range(2, qw - 1):
                            grid[yy][xx] = 'g' if ry == 0 else ('f' if ry < ch - 2 else 'd')
                        grid[yy][qw - 1] = 'd' if ry < ch - 2 else 'b'
                        grid[yy][qw] = 's'
                        if qw + 1 < 16:
                            grid[yy][qw + 1] = 'g' if ry == 0 else ('f' if ry < ch - 2 else 'd')
                elif yy == 26:
                    grid[yy][0], grid[yy][1], grid[yy][2] = 's', 'h', 'h'
                elif yy in (27, 28):
                    grid[yy][0] = 's'
                    grid[yy][1] = 'g' if yy == 27 else 'e'
                elif yy in (29, 30):
                    grid[yy][0] = 'z'
                    grid[yy][1] = 'b' if yy == 29 else 't'
                else:
                    grid[yy][0] = 'z'

        elif role == 'r':
            for yy in range(32):
                if yy == 0:
                    grid[yy][14], grid[yy][15] = 's', 'z'
                elif yy == 1:
                    grid[yy][13], grid[yy][14], grid[yy][15] = 'b', 'a', 'z'
                elif 2 <= yy <= 25:
                    ci, ry, ch = course_info(yy)
                    qw = 4 if ci % 2 == 0 else 6
                    qs = 16 - qw
                    if ry == ch - 1:
                        for xx in range(qs - 1, 15):
                            grid[yy][xx] = 's'
                        grid[yy][15] = 'z'
                    else:
                        grid[yy][qs - 1] = 's'
                        if qs - 2 >= 0:
                            grid[yy][qs - 2] = 'd' if ry < ch - 2 else 'b'
                        grid[yy][qs] = 'g' if ry == 0 else ('f' if ry < ch - 2 else 'd')
                        for xx in range(qs + 1, 14):
                            grid[yy][xx] = 'f' if ry == 0 else ('d' if ry < ch - 2 else 'b')
                        grid[yy][14] = 'b' if ry < ch - 2 else 'a'
                        grid[yy][15] = 'z'
                elif yy == 26:
                    grid[yy][13], grid[yy][14], grid[yy][15] = 'g', 'd', 'z'
                elif yy in (27, 28):
                    grid[yy][14] = 'c' if yy == 27 else 'a'
                    grid[yy][15] = 'z'
                else:
                    grid[yy][14] = 't' if yy < 31 else 'z'
                    grid[yy][15] = 'z'

        # Recessed medieval arrow-slit / narrow lancet window with beveled splay & iron grate
        elif role == 'w':
            # Crisp pointed lancet arch cap y=3..6
            grid[3][6:10] = list('fhhd')
            grid[4][5:11] = list('fgiihe')
            grid[5][4:12] = list('fciiiihd')
            for yy in range(6, 20):
                # Outer dressed surround + inward splayed stone reveal (left shaded, right sunlit)
                grid[yy][4] = 'f' if yy % 6 != 1 else 'd'
                grid[yy][5] = 'a' if yy < 18 else 'b'
                # Deep slit x=6..9 with central iron bar & cross-ties
                grid[yy][6] = 'i'
                if yy in (9, 14):
                    grid[yy][7] = 'l'
                    grid[yy][8] = 'k'
                    grid[yy][9] = 'j'
                else:
                    grid[yy][7] = 'l' if yy % 3 != 0 else 'k'
                    grid[yy][8] = 'j'
                    grid[yy][9] = 'i'
                grid[yy][10] = 'h' if yy < 16 else 'g'
                grid[yy][11] = 'd'
            # Heavy beveled stone sill y=20..22
            grid[20][3:13] = list('ehhhhhhhgd')
            grid[21][3:13] = list('cggggggged')
            grid[22][4:12] = list('ssssssss')

        # Imposing arched castle portcullis oak-and-iron gate
        elif role == 'd':
            # Raised keystone + stone arch voussoirs y=2..8
            grid[2][5:11] = list('dfhhgd')
            grid[3][3:13] = list('efghhhgfdb')
            grid[4][2:14] = list('fgfssssfgfdb')
            grid[5][2:14] = list('fgiiiiiiigdb')
            # Portcullis iron lattice in upper arch y=6..12
            for yy in range(6, 13):
                grid[yy][2] = 'g' if yy % 4 != 0 else 'e'
                grid[yy][3] = 'a'
                grid[yy][12] = 'e' if yy % 4 != 0 else 'c'
                grid[yy][13] = 'b'
                for xx in range(4, 12):
                    if yy == 12:
                        # Spiked iron portcullis teeth casting shadow over oak doors
                        grid[yy][xx] = 'm' if xx in (5, 7, 10) else ('j' if xx in (4, 8, 11) else 'u')
                    elif yy in (7, 10):
                        grid[yy][xx] = 'l' if xx in (5, 7, 10) else 'k'
                    else:
                        grid[yy][xx] = 'l' if xx in (5, 10) else ('k' if xx == 7 else 'i')
            # Heavy iron-studded double oak gate leaves y=13..28
            for yy in range(13, 29):
                grid[yy][2] = 'g' if yy < 26 else ('h' if yy == 26 else 'e')
                grid[yy][3] = 'a' if yy < 26 else 'c'
                grid[yy][12] = 'f' if yy < 26 else ('g' if yy == 26 else 'd')
                grid[yy][13] = 'b'
                for xx in range(4, 12):
                    if yy == 13:
                        grid[yy][xx] = 'u'
                    elif yy in (16, 24):
                        # Forged iron strap hinges with steel studs
                        grid[yy][xx] = 'm' if xx in (5, 10) else ('l' if xx in (4, 6, 9, 11) else 'j')
                    elif yy == 17 or yy == 25:
                        grid[yy][xx] = 'u' if xx in (7, 8) else 'v'
                    elif xx in (7, 8):
                        # Center double-door meeting stile
                        grid[yy][xx] = 'u' if xx == 7 else 'v'
                    elif yy in (20, 21) and xx in (6, 9):
                        # Iron ring pull handles
                        grid[yy][xx] = 'l' if yy == 20 else 'j'
                    else:
                        grid[yy][xx] = 'y' if xx in (4, 9) else ('x' if xx in (5, 10) else 'w')
            # Heavy worn stone threshold y=29..31
            grid[29][2:14] = list('bddddddddddb')
            grid[30][2:14] = list('tsssssssssst')
            grid[31][2:14] = list('zzzzzzzzzzzz')

        return grid

    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 1b. wall.castle.keep.upper — 성채 상층 거석 성벽 (Upper Fortress Ashlar Keep, 80x32)
# ============================================================================
def _keep_upper_tiles(pal=None):
    """Shared upper-storey fortress ashlar tiles (flush running-bond y=26..31, zero plinth/ground crease)."""
    leg = _legend(
        pal,
        # Stone & Ashlar ramps
        z=('ashlar', 0),  # deep mortar crease
        s=('stone', 0),   # cool dark mortar
        t=('stone', 1),   # dark stone shade
        a=('ashlar', 1),  # shadow stone
        b=('ashlar', 2),  # mid-dark warm stone
        c=('stone', 2),   # cool mid-dark bevel
        d=('ashlar', 3),  # weathered mid ashlar
        e=('stone', 3),   # neutral mid-light stone
        f=('ashlar', 5),  # light dressed ashlar
        g=('stone', 4),   # top/left chisel highlight
        h=('stone', 5),   # crisp specular quoin/sill glint
        # Iron grate & portcullis
        i=('iron', 0),    # deep slit / gatehouse shadow
        j=('iron', 2),    # dark iron bar
        k=('iron', 3),    # mid iron bar
        l=('iron', 4),    # lit iron bar / stud
        m=('iron', 5),    # steel rivet glint
        # Heavy oak double gate / shutter
        u=('timber', 1),  # dark oak seam
        v=('wood', 1),    # deep oak shadow
        w=('wood', 2),    # mid-dark oak plank
        x=('wood', 3),    # mid oak plank
        y=('wood', 4),    # lit oak plank
        # Royal cobalt stained-glass accents (used by spire tower lancet)
        p=('slate', 0),   # deep lead came / Gothic lancet recess
        q=('slate', 1),   # rich dark sapphire stained glass
        n=('slate', 2),   # vivid royal cobalt stained glass
        o=('slate', 3),   # pale crystal stained-glass catchlight
    )

    # 5 heavy 6px ashlar courses across y=2..31:
    # ci=0..3 match wall.castle.keep (y=2..25); ci=4 (y=26..31) is flush running-bond ashlar
    # with half-staggered joints (4, 12) and bottom shadow bevel at y=31 (no ground crease!)
    # so 2F/3F keep courses flow straight into the lower storey's y=0 mortar bed!
    courses = [(2, 6), (8, 6), (14, 6), (20, 6), (26, 6)]

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_masonry_upper(xx: int, yy: int) -> str:
        if yy == 0:
            return 'z' if xx % 8 in (3, 7) else 's'
        if yy == 1:
            return 's' if xx % 8 == 6 else 'a'

        ci, ry, ch = course_info(yy)
        joints = (4, 12) if ci == 4 else ((6, 14) if ci % 2 == 0 else (2, 10))
        left_hi = ((joints[0] + 1) % 16, (joints[1] + 1) % 16)
        right_sh = ((joints[0] - 1) % 16, (joints[1] - 1) % 16)

        # Course 4 (y=26..31) sits directly above lower storey's y=0 mortar bed:
        # keep y=31 as bottom block shadow bevel (no dark ground crease!)
        if ci == 4 and ry == ch - 1:
            if xx in joints:
                return 'a'
            if xx in left_hi:
                return 'd'
            if xx in right_sh:
                return 'a'
            return 'b'

        if ry == ch - 1:
            return 'z' if xx in joints else 's'
        if xx in joints:
            return 's' if ry == 0 else 'a'
        if ry == 0:
            if xx in left_hi:
                return 'h' if ci in (1, 2, 4) else 'g'
            if xx in right_sh:
                return 'e'
            return 'g' if ci > 0 else 'f'
        if ry == ch - 2 and ci < 4:
            if xx in left_hi:
                return 'd'
            if xx in right_sh:
                return 'a'
            return 'b'
        if xx in left_hi:
            return 'g' if ry == 1 else 'f'
        if xx in right_sh:
            return 'c' if ry >= 3 else 'd'
        if ci == 0 and ry == 2 and xx in (1, 2, 9, 10):
            return 'd'
        if ci == 1 and ry == 2 and xx in (5, 6, 13, 14):
            return 'f'
        if ci == 2 and ry == 3 and xx in (2, 3, 10, 11):
            return 'd'
        if ci == 3 and ry == 2 and xx in (6, 7):
            return 'd'
        if ci == 4 and ry == 2 and xx in (7, 8, 15, 0):
            return 'd'
        return 'e' if (ci + ry) % 2 == 0 else 'f' if ry == 1 else 'd'

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_masonry_upper(xx, yy) for xx in range(16)] for yy in range(32)]

        if role == 'l':
            for yy in range(32):
                if yy == 0:
                    grid[yy][0], grid[yy][1] = 'z', 's'
                elif yy == 1:
                    grid[yy][0], grid[yy][1], grid[yy][2] = 's', 'a', 'b'
                else:
                    ci, ry, ch = course_info(yy)
                    qw = 5 if ci == 4 else (6 if ci % 2 == 0 else 4)
                    is_mortar = (ry == ch - 1 and ci < 4)
                    is_bot_bevel = (ry == ch - 2 and ci < 4) or (ci == 4 and ry == ch - 1)
                    if is_mortar:
                        grid[yy][0] = 'z'
                        for xx in range(1, qw + 1):
                            grid[yy][xx] = 's'
                    else:
                        grid[yy][0] = 's'
                        grid[yy][1] = 'f' if is_bot_bevel else 'h'
                        for xx in range(2, qw - 1):
                            grid[yy][xx] = 'g' if ry == 0 else ('d' if is_bot_bevel else 'f')
                        grid[yy][qw - 1] = 'b' if is_bot_bevel else 'd'
                        grid[yy][qw] = 's'
                        if qw + 1 < 16:
                            grid[yy][qw + 1] = 'g' if ry == 0 else ('d' if is_bot_bevel else 'f')

        elif role == 'r':
            for yy in range(32):
                if yy == 0:
                    grid[yy][14], grid[yy][15] = 's', 'z'
                elif yy == 1:
                    grid[yy][13], grid[yy][14], grid[yy][15] = 'b', 'a', 's'
                else:
                    ci, ry, ch = course_info(yy)
                    qw = 5 if ci == 4 else (4 if ci % 2 == 0 else 6)
                    qs = 16 - qw
                    is_mortar = (ry == ch - 1 and ci < 4)
                    is_bot_bevel = (ry == ch - 2 and ci < 4) or (ci == 4 and ry == ch - 1)
                    if is_mortar:
                        for xx in range(qs - 1, 15):
                            grid[yy][xx] = 's'
                        grid[yy][15] = 'z'
                    else:
                        grid[yy][qs - 1] = 's'
                        if qs - 2 >= 0:
                            grid[yy][qs - 2] = 'b' if is_bot_bevel else 'd'
                        grid[yy][qs] = 'g' if ry == 0 else ('d' if is_bot_bevel else 'f')
                        for xx in range(qs + 1, 14):
                            grid[yy][xx] = 'f' if ry == 0 else ('b' if is_bot_bevel else 'd')
                        grid[yy][14] = 'a' if is_bot_bevel else 'b'
                        grid[yy][15] = 's' if ci == 4 and ry == ch - 1 else 'z'

        elif role == 'w':
            # Exact same heavy fortress arrow-slit & beveled sill as wall.castle.keep
            grid[3][6:10] = list('fhhd')
            grid[4][5:11] = list('fgiihe')
            grid[5][4:12] = list('fciiiihd')
            for yy in range(6, 20):
                grid[yy][4] = 'f' if yy % 6 != 1 else 'd'
                grid[yy][5] = 'a' if yy < 18 else 'b'
                grid[yy][6] = 'i'
                if yy in (9, 14):
                    grid[yy][7] = 'l'
                    grid[yy][8] = 'k'
                    grid[yy][9] = 'j'
                else:
                    grid[yy][7] = 'l' if yy % 3 != 0 else 'k'
                    grid[yy][8] = 'j'
                    grid[yy][9] = 'i'
                grid[yy][10] = 'h' if yy < 16 else 'g'
                grid[yy][11] = 'd'
            grid[20][3:13] = list('ehhhhhhhgd')
            grid[21][3:13] = list('cggggggged')
            grid[22][4:12] = list('ssssssss')

        elif role == 'd':
            # Upper-storey arched sally-port / parapet door ending on a clean sill above y=26..31 flush ashlar
            grid[2][5:11] = list('dfhhgd')
            grid[3][3:13] = list('efghhhgfdb')
            grid[4][2:14] = list('fgfssssfgfdb')
            grid[5][2:14] = list('fgiiiiiiigdb')
            for yy in range(6, 12):
                grid[yy][2] = 'g' if yy % 4 != 0 else 'e'
                grid[yy][3] = 'a'
                grid[yy][12] = 'e' if yy % 4 != 0 else 'c'
                grid[yy][13] = 'b'
                for xx in range(4, 12):
                    if yy == 11:
                        grid[yy][xx] = 'm' if xx in (5, 7, 10) else ('j' if xx in (4, 8, 11) else 'u')
                    elif yy in (7, 9):
                        grid[yy][xx] = 'l' if xx in (5, 7, 10) else 'k'
                    else:
                        grid[yy][xx] = 'l' if xx in (5, 10) else ('k' if xx == 7 else 'i')
            for yy in range(12, 24):
                grid[yy][2] = 'g'
                grid[yy][3] = 'a'
                grid[yy][12] = 'f'
                grid[yy][13] = 'b'
                for xx in range(4, 12):
                    if yy == 12:
                        grid[yy][xx] = 'u'
                    elif yy in (15, 21):
                        grid[yy][xx] = 'm' if xx in (5, 10) else ('l' if xx in (4, 6, 9, 11) else 'j')
                    elif yy in (16, 22):
                        grid[yy][xx] = 'u' if xx in (7, 8) else 'v'
                    elif xx in (7, 8):
                        grid[yy][xx] = 'u' if xx == 7 else 'v'
                    elif yy in (18, 19) and xx in (6, 9):
                        grid[yy][xx] = 'l' if yy == 18 else 'j'
                    else:
                        grid[yy][xx] = 'y' if xx in (4, 9) else ('x' if xx in (5, 10) else 'w')
            grid[24][2:14] = list('ehhhhhhhhhgd')
            grid[25][2:14] = list('ssssssssssss')

        return grid

    return leg, course_info, build_tile


def cand_wall_castle_keep_upper(pal=None):
    """Upper-storey fortress ashlar stone (80x32): flush running-bond y=26..31 without ground plinth."""
    leg, _, build_tile = _keep_upper_tiles(pal)
    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 1c. wall.castle.tower — 성채 첨탑 세로창 성벽 (2-Col Spire Tower Masonry, 80x32)
# ============================================================================
def cand_wall_castle_tower(pal=None):
    """Dedicated 2-col ('L R' = 32px) castle spire shaft with centered 8px Gothic stained-glass lancet."""
    leg, course_info, build_upper_tile = _keep_upper_tiles(pal)

    def build_tower_tile(role: str) -> list[list[str]]:
        grid = build_upper_tile(role)

        if role == 'l':
            # Re-sculpt outer left corner quoins strictly within x=0..4 (long=5px, short=4px)
            # leaving x=5..11 as clean dressed tower ashlar & x=12..15 for left half of centered 8px Gothic lancet!
            base_m = build_upper_tile('m')
            for yy in range(32):
                grid[yy] = list(base_m[yy])
                if yy == 0:
                    grid[yy][0], grid[yy][1] = 'z', 's'
                elif yy == 1:
                    grid[yy][0], grid[yy][1], grid[yy][2] = 's', 'a', 'b'
                else:
                    ci, ry, ch = course_info(yy)
                    qw = 4 if ci % 2 == 1 else 5  # x=0..3 or x=0..4
                    is_mortar = (ry == ch - 1 and ci < 4)
                    is_bot_bevel = (ry == ch - 2 and ci < 4) or (ci == 4 and ry == ch - 1)
                    if is_mortar:
                        grid[yy][0] = 'z'
                        for xx in range(1, qw + 1):
                            grid[yy][xx] = 's'
                    else:
                        grid[yy][0] = 's'
                        grid[yy][1] = 'f' if is_bot_bevel else 'h'
                        for xx in range(2, qw - 1):
                            grid[yy][xx] = 'g' if ry == 0 else ('d' if is_bot_bevel else 'f')
                        grid[yy][qw - 1] = 'b' if is_bot_bevel else 'd'
                        grid[yy][qw] = 's'
                        grid[yy][qw + 1] = 'g' if ry == 0 else ('d' if is_bot_bevel else 'f')

            # Left half (x=12..15, y=5..21) of centered 8px Gothic lancet / arrow-slit across seam x=15..16:
            # W0(x=12)=pale stone surround, W1(x=13)=dark recessed interior, W2(x=14)=royal cobalt stained glass,
            # W3(x=15)=central vertical forged-iron bar glint!
            grid[5][14:16] = list('gh')
            grid[6][12:16] = list('ehhh')
            grid[7][12:16] = list('ghpi')
            grid[8][12:16] = list('gipm')
            for yy in range(9, 20):
                if yy in (12, 16):
                    # Forged-iron horizontal cross-bar + central iron bar boss
                    grid[yy][12:16] = list('gikm')
                elif yy in (9, 10):
                    # Upper crystal stained-glass sheen + gleaming iron bar
                    grid[yy][12:16] = list('giom')
                elif yy < 16:
                    # Vivid royal cobalt stained glass + lit vertical iron bar
                    grid[yy][12:16] = list('ginm')
                else:
                    # Deep cobalt-sapphire lower pane + forged iron bar
                    grid[yy][12:16] = list('giql') if yy == 19 else list('ginl')
            # Crisp sunlit pale-stone drip sill at y=20..21
            grid[20][12:16] = list('ghhh')
            grid[21][12:16] = list('cggg')

        elif role == 'r':
            # Re-sculpt outer right corner quoins strictly within x=11..15 (short=4px, long=5px)
            # leaving x=0..3 for right half of centered 8px Gothic lancet & x=4..10 as clean tower ashlar!
            base_m = build_upper_tile('m')
            for yy in range(32):
                grid[yy] = list(base_m[yy])
                if yy == 0:
                    grid[yy][14], grid[yy][15] = 's', 'z'
                elif yy == 1:
                    grid[yy][13], grid[yy][14], grid[yy][15] = 'b', 'a', 's'
                else:
                    ci, ry, ch = course_info(yy)
                    qw = 4 if ci % 2 == 0 else 5  # x=12..15 or x=11..15
                    qs = 16 - qw
                    is_mortar = (ry == ch - 1 and ci < 4)
                    is_bot_bevel = (ry == ch - 2 and ci < 4) or (ci == 4 and ry == ch - 1)
                    if is_mortar:
                        for xx in range(qs - 1, 15):
                            grid[yy][xx] = 's'
                        grid[yy][15] = 'z'
                    else:
                        grid[yy][qs - 1] = 's'
                        grid[yy][qs - 2] = 'b' if is_bot_bevel else 'd'
                        grid[yy][qs] = 'g' if ry == 0 else ('d' if is_bot_bevel else 'f')
                        for xx in range(qs + 1, 14):
                            grid[yy][xx] = 'f' if ry == 0 else ('b' if is_bot_bevel else 'd')
                        grid[yy][14] = 'a' if is_bot_bevel else 'b'
                        grid[yy][15] = 's' if ci == 4 and ry == ch - 1 else 'z'

            # Right half (x=0..3, y=5..21) of centered 8px Gothic lancet / arrow-slit across seam x=15..16:
            # W4(x=0)=cobalt glass / shaded bar side, W5(x=1)=dark recessed interior,
            # W6(x=2)=sunlit pale stone reveal, W7(x=3)=dressed stone surround!
            grid[5][0:2] = list('hd')
            grid[6][0:4] = list('hhgd')
            grid[7][0:4] = list('iphe')
            grid[8][0:4] = list('nphe')
            for yy in range(9, 20):
                if yy in (12, 16):
                    grid[yy][0:4] = list('kphd')
                elif yy == 9:
                    grid[yy][0:4] = list('ophe')
                elif yy < 15:
                    grid[yy][0:4] = list('nphd')
                else:
                    grid[yy][0:4] = list('qpgd')
            grid[20][0:4] = list('hhgd')
            grid[21][0:4] = list('gged')

        return grid

    tiles = [build_tower_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 2. wall.castle.obsidian & 2b. wall.castle.obsidian.upper (80x32)
# ============================================================================
def _obsidian_tiles(pal=None, upper: bool = False):
    """Dark charcoal-indigo obsidian fortress masonry, amber-lit Gothic lancet, and torch-lit forged-steel gate."""
    leg = _legend(
        pal,
        # Deep obsidian / iron / slate / cobble ramps
        i=('iron', 0),    # abyssal crevice / iron shadow
        p=('slate', 0),   # dark indigo-slate mortar (non-ink!)
        z=('ashlar', 0),  # charcoal obsidian base (non-ink!)
        q=('cobble', 0),  # dark green-slate basalt
        r=('slate', 1),   # deep royal indigo-slate block
        s=('iron', 1),    # dark forged iron / basalt face
        a=('ashlar', 1),  # dark slate bevel
        b=('cobble', 1),  # mid-dark slate
        c=('iron', 2),    # steel-charcoal highlight
        j=('iron', 2),    # iron mullion bevel
        d=('cobble', 2),  # weathered basalt highlight
        e=('iron', 3),    # steel-blue rim highlight
        f=('slate', 2),   # arcane indigo accent
        g=('iron', 4),    # forged steel bar / voussoir (#848a92)
        h=('iron', 5),    # specular forged steel glint (#a8aeb0)
        # Warm glowing amber-gold interior lancet & wall-brazier torchlight (roof ramp)
        w=('roof', 1),    # deep crimson-ember flame tip
        x=('roof', 2),    # warm bronze brazier bowl
        y=('roof', 3),    # rich amber flame (#c97a33)
        o=('roof', 4),    # bright golden-amber torch core (#f0df97)
    )

    # Ground: 5 courses across y=2..25 + base plinth y=26..31
    # Upper:  6 uniform 5px running-bond courses across y=2..31 (flush dark masonry, zero plinth!)
    courses = (
        [(2, 5), (7, 5), (12, 5), (17, 5), (22, 5), (27, 5)]
        if upper
        else [(2, 5), (7, 5), (12, 5), (17, 5), (22, 4)]
    )
    last_ci = len(courses) - 1

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_obsidian(xx: int, yy: int) -> str:
        if yy == 0:
            return 'p' if xx % 8 in (2, 6) else 'z'
        if yy == 1:
            return 'z' if xx % 8 == 5 else 's'
        if not upper:
            if yy == 26:
                if xx in (4, 12):
                    return 'c'
                return 'e' if xx % 8 in (0, 1) else 'c'
            if yy == 27:
                return 's' if xx in (4, 12) else ('c' if xx % 4 == 0 else 'r')
            if yy == 28:
                return 'p' if xx in (4, 12) else ('s' if xx % 4 in (0, 1) else 'q')
            if yy == 29:
                return 'p' if xx in (0, 8) else 's'
            if yy == 30:
                return 'p' if xx % 4 in (1, 2) else 'z'
            if yy == 31:
                return 'z'

        ci, ry, ch = course_info(yy)
        joints = (5, 13) if ci % 2 == 0 else (1, 9)
        left_hi = ((joints[0] + 1) % 16, (joints[1] + 1) % 16)
        right_sh = ((joints[0] - 1) % 16, (joints[1] - 1) % 16)

        # On upper storey bottom row (y=31), keep non-ink dark block bevel so it meets lower y=0 mortar cleanly
        if upper and ci == last_ci and ry == ch - 1:
            if xx in joints or xx in right_sh:
                return 'p'
            return 'q' if xx not in left_hi else 's'

        if ry == ch - 1:
            return 'i' if (2 <= xx <= 13 and xx in joints and yy <= 29) else 'p'
        if xx in joints:
            return 'p' if ry == 0 else ('i' if (2 <= xx <= 13 and yy <= 29) else 'z')
        if ry == 0:
            if xx in left_hi:
                return 'g' if ci in (1, 3) else 'e'
            if xx in right_sh:
                return 's'
            return 'e' if ci % 2 == 1 else 'c'
        if ry == ch - 2 and not (upper and ci == last_ci):
            if xx in right_sh:
                return 'p'
            return 'z' if ci % 2 == 0 else 'q'
        in_first_block = (joints[0] < xx < joints[1])
        b_alt = (ci + (1 if in_first_block else 0)) % 2
        if xx in left_hi:
            return 'e' if ry == 1 else 'c'
        if xx in right_sh:
            return 'p' if ry >= 2 else 'z'
        if ry == 1:
            return 'c' if b_alt == 0 else 'r'
        return 's' if b_alt == 0 else 'q'

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_obsidian(xx, yy) for xx in range(16)] for yy in range(32)]

        # Subtler dark forged-iron & slate corner buttress bands (ZERO repetitive bright 2px zipper rivets!)
        if role == 'l':
            y_end = 31 if upper else 25
            for yy in range(32):
                if yy == 0 or (not upper and yy == 31):
                    grid[yy][0], grid[yy][1] = 'z', 'p'
                elif yy == 1 or (not upper and yy == 30):
                    grid[yy][0], grid[yy][1], grid[yy][2] = 'p', 's', 'z'
                elif 2 <= yy <= y_end:
                    ci, ry, ch = course_info(yy)
                    qw = 5 if ci % 2 == 0 else 4
                    is_mortar = (ry == ch - 1) and not (upper and ci == last_ci)
                    is_bot = (ry == ch - 2 and not (upper and ci == last_ci)) or (upper and ci == last_ci and ry == ch - 1)
                    if is_mortar:
                        grid[yy][0] = 'z'
                        for xx in range(1, qw + 1):
                            grid[yy][xx] = 'p'
                    else:
                        grid[yy][0] = 'p'
                        grid[yy][1] = 'e' if ry == 0 else ('c' if not is_bot else 's')
                        for xx in range(2, qw - 1):
                            grid[yy][xx] = 'c' if ry == 0 else ('s' if not is_bot else 'q')
                        grid[yy][qw - 1] = 'r' if not is_bot else 'p'
                        grid[yy][qw] = 'p'
                elif yy == 26:
                    grid[yy][0], grid[yy][1], grid[yy][2] = 'p', 'e', 'c'
                elif yy in (27, 28, 29):
                    grid[yy][0] = 'p'
                    grid[yy][1] = 'c' if yy == 27 else 's'

        elif role == 'r':
            y_end = 31 if upper else 25
            for yy in range(32):
                if yy == 0 or (not upper and yy == 31):
                    grid[yy][14], grid[yy][15] = 'p', 'z'
                elif yy == 1 or (not upper and yy == 30):
                    grid[yy][13], grid[yy][14], grid[yy][15] = 'z', 'p', 'z'
                elif 2 <= yy <= y_end:
                    ci, ry, ch = course_info(yy)
                    qw = 4 if ci % 2 == 0 else 5
                    qs = 16 - qw
                    is_mortar = (ry == ch - 1) and not (upper and ci == last_ci)
                    is_bot = (ry == ch - 2 and not (upper and ci == last_ci)) or (upper and ci == last_ci and ry == ch - 1)
                    if is_mortar:
                        for xx in range(qs - 1, 15):
                            grid[yy][xx] = 'p'
                        grid[yy][15] = 'z'
                    else:
                        grid[yy][qs - 1] = 'p'
                        grid[yy][qs] = 'c' if ry == 0 else ('s' if not is_bot else 'q')
                        for xx in range(qs + 1, 14):
                            grid[yy][xx] = 's' if ry == 0 else ('r' if not is_bot else 'p')
                        grid[yy][14] = 'q' if not is_bot else 'p'
                        grid[yy][15] = 'p' if (upper and ci == last_ci and ry == ch - 1) else 'z'
                elif yy == 26:
                    grid[yy][13], grid[yy][14], grid[yy][15] = 'c', 's', 'z'
                elif yy in (27, 28, 29):
                    grid[yy][14] = 's' if yy == 27 else 'p'
                    grid[yy][15] = 'z'

        # Pointed Gothic lancet window with warm glowing amber-gold interior light behind dark iron tracery
        elif role == 'w':
            grid[3][6:10] = list('peep')
            grid[4][5:11] = list('peiiig')
            grid[5][4:12] = list('esiyyige')
            grid[6][3:13] = list('esiyooiyge')
            grid[7][3:13] = list('csiyoiiyge')
            for yy in range(8, 21):
                grid[yy][3] = 'e' if yy % 4 != 0 else 'c'
                grid[yy][4] = 'i'
                if yy == 13:
                    grid[yy][5:11] = list('xiiiiy')
                elif yy in (9, 10, 15, 16):
                    grid[yy][5:11] = list('yoijoy')
                elif yy < 13:
                    grid[yy][5:11] = list('ooijoy')
                elif yy < 19:
                    grid[yy][5:11] = list('yxijxy')
                else:
                    grid[yy][5:11] = list('wxijxw')
                grid[yy][11] = 'g' if yy < 17 else 'e'
                grid[yy][12] = 's'
            grid[21][3:13] = list('egxyyyxgep')
            grid[22][3:13] = list('cgggggggep')
            grid[23][4:12] = list('pppppppp')

        # High-contrast forged-steel arch voussoirs, bold portcullis bars, and twin warm amber wall-brazier torches!
        elif role == 'd':
            # Bright forged-steel keystone & radial arch voussoirs (#a8aeb0 'h' / #848a92 'g') at y=2..5
            grid[2][5:11] = list('ghhhhg')
            grid[3][3:13] = list('eghhhhhhge')
            grid[4][3:13] = list('ghgiiiighg')
            grid[5][3:13] = list('ghihhgihhg')

            gate_bot = 23 if upper else 28
            spike_y = 20 if upper else 25
            for yy in range(6, gate_bot + 1):
                # Forged-steel arch jamb piers (bright #a8aeb0/#848a92 so entrance pops crisply at 1x!)
                grid[yy][3] = 'g' if yy % 5 == 0 else 'h'
                grid[yy][12] = 'e' if yy % 5 == 0 else 'g'

                # Twin warm amber wall-brazier torchlights flanking the arch at x=1..2 and x=13..14 (y=7..13)
                if yy == 7:
                    grid[yy][1:3] = list('wy')
                    grid[yy][13:15] = list('yw')
                elif yy == 8:
                    grid[yy][1:3] = list('oo')
                    grid[yy][13:15] = list('oo')
                elif yy == 9:
                    grid[yy][1:3] = list('oy')
                    grid[yy][13:15] = list('yo')
                elif yy == 10:
                    grid[yy][1:3] = list('yy')
                    grid[yy][13:15] = list('yy')
                elif yy == 11:
                    # Bronze-iron brazier bowl catching firelight
                    grid[yy][1:3] = list('xx')
                    grid[yy][13:15] = list('xx')
                elif yy == 12:
                    # Forged-steel wall sconce bracket
                    grid[yy][1:3] = list('hg')
                    grid[yy][13:15] = list('gh')
                elif yy == 13:
                    grid[yy][1:3] = list('cp')
                    grid[yy][13:15] = list('pc')

                # Portcullis iron lattice: bold #a8aeb0/#848a92 vertical bars (x=5, 7..8, 10) over deep #14121f shadow
                if yy < spike_y:
                    if yy in (9, 14, 19):
                        # Horizontal forged-steel cross-bars with bright rivet intersections
                        grid[yy][4:12] = list('ghghhhhg')
                    else:
                        grid[yy][4:12] = list('igihgigi') if yy % 4 == 0 else list('ihihgihi')
                elif yy == spike_y:
                    # Sharp downward forged-steel portcullis teeth
                    grid[yy][4:12] = list('ihihgihi')
                elif yy == spike_y + 1:
                    grid[yy][4:12] = list('igigigig')
                else:
                    # Deep recessed citadel gateway threshold shadow under raised spikes
                    grid[yy][4:12] = list('iiiiiiii')

            if upper:
                # Upper-storey forged-steel sill at y=24..25 above flush y=26..31 dark masonry
                grid[24][3:13] = list('ghhhhhhhhg')
                grid[25][3:13] = list('pppppppppp')
            else:
                # Ground-floor steel-shod stone threshold catching warm torchlight at y=29..31
                grid[29][2:14] = list('eghxyyyxhgep')
                grid[30][2:14] = list('pscccccccszp')
                grid[31][2:14] = list('zzzzzzzzzzzz')

        return grid

    return leg, build_tile


def cand_wall_castle_obsidian(pal=None):
    """Dark charcoal-indigo obsidian fortress masonry, amber-lit Gothic lancet, and torch-lit forged-steel portcullis."""
    leg, build_tile = _obsidian_tiles(pal, upper=False)
    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


def cand_wall_castle_obsidian_upper(pal=None):
    """Upper-storey obsidian fortress masonry (80x32): flush dark masonry y=26..31 without ground plinth."""
    leg, build_tile = _obsidian_tiles(pal, upper=True)
    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 3. wall.castle.arcade — 성채 회랑·문장 벽 (Royal Castle Cloister & Heraldic Banner, 80x32)
# ============================================================================
def cand_wall_castle_arcade(pal=None):
    """Refined pale royal limestone masonry, Gothic blind arch with blue-gold banner, stained glass, twin portal."""
    leg = _legend(
        pal,
        # Pale royal limestone (stone + ashlar)
        z=('ashlar', 0),  # deep grounded crease
        s=('stone', 0),   # dark shadow
        a=('ashlar', 1),  # deep niche / molding shadow
        b=('stone', 2),   # cool arch recess shadow
        c=('ashlar', 3),  # delicate limestone mortar / niche mid
        d=('stone', 3),   # soft carved stone shade
        e=('ashlar', 5),  # dressed limestone mid-light
        f=('stone', 4),   # main pale royal limestone
        g=('stone', 5),   # sunlit carved limestone highlight
        # Royal blue & stained glass (slate)
        p=('slate', 0),   # deep lead came / banner fold shadow
        q=('slate', 1),   # rich dark sapphire blue
        r=('slate', 2),   # vivid royal heraldic blue
        l=('slate', 3),   # pale stained-glass sheen
        # Royal gold heraldry & trim (roof)
        x=('roof', 2),    # antique bronze-gold shadow
        y=('roof', 3),    # burnished royal gold
        o=('roof', 4),    # bright gleaming gold
        # Royal oak portal doors
        u=('timber', 1),  # deep oak seam
        v=('wood', 1),    # dark oak shadow
        w=('wood', 2),    # mid oak panel
        t=('wood', 4),    # warm polished oak
    )

    courses = [(3, 6), (9, 6), (15, 6), (21, 5)]

    def course_info(yy: int):
        for ci, (y0, ch) in enumerate(courses):
            if y0 <= yy < y0 + ch:
                return ci, yy - y0, ch
        return -1, 0, 1

    def base_limestone(xx: int, yy: int) -> str:
        # Carved royal cornice shadow & fillet y=0..2
        if yy == 0:
            return 'z' if xx % 8 == 7 else 'a'
        if yy == 1:
            return 'b' if xx % 4 == 3 else 'c'
        if yy == 2:
            return 'f' if xx % 8 == 7 else 'g'
        # Molded pale royal plinth y=26..31
        if yy == 26:
            return 'f' if xx in (6, 14) else 'g'
        if yy == 27:
            return 'd' if xx in (6, 14) else 'f'
        if yy == 28:
            return 'c' if xx in (6, 14) else 'e'
        if yy == 29:
            return 'b' if xx in (2, 10) else 'd'
        if yy == 30:
            return 'a'
        if yy == 31:
            return 'z'

        ci, ry, ch = course_info(yy)
        joints = (6, 14) if ci % 2 == 0 else (2, 10)
        left_hi = ((joints[0] + 1) % 16, (joints[1] + 1) % 16)
        right_sh = ((joints[0] - 1) % 16, (joints[1] - 1) % 16)

        if ry == ch - 1:
            return 'd' if xx not in joints else 'c'
        if xx in joints:
            return 'd' if ry == 0 else 'c'
        if ry == 0:
            return 'g' if xx not in right_sh else 'f'
        if ry == ch - 2:
            return 'e' if xx not in right_sh else 'd'
        if xx in left_hi:
            return 'g'
        if xx in right_sh:
            return 'e'
        return 'f' if (ci + ry) % 2 == 0 else 'g' if (ry == 1 and xx % 4 in (0, 1)) else 'f'

    def build_tile(role: str) -> list[list[str]]:
        grid = [[base_limestone(xx, yy) for xx in range(16)] for yy in range(32)]

        # Carved stone corner pilasters with beveled capital & plinth (100% opaque)
        if role == 'l':
            for yy in range(32):
                if yy == 0:
                    grid[yy][0], grid[yy][1] = 'z', 'a'
                elif yy == 1:
                    grid[yy][0:5] = list('abccb')
                elif yy == 2:
                    grid[yy][0:6] = list('bggggd')
                elif yy in (3, 4):
                    # Carved pilaster capital
                    grid[yy][0:6] = list('dggggc') if yy == 3 else list('cddddb')
                elif 5 <= yy <= 24:
                    # Fluted pale limestone pilaster shaft
                    grid[yy][0] = 'b'
                    grid[yy][1] = 'g'
                    grid[yy][2] = 'e' if yy % 4 != 0 else 'd'
                    grid[yy][3] = 'g'
                    grid[yy][4] = 'd'
                    grid[yy][5] = 'c'
                elif yy == 25:
                    grid[yy][0:6] = list('bggggc')
                elif yy in (26, 27):
                    grid[yy][0:6] = list('bggggd') if yy == 26 else list('cffffc')
                elif yy in (28, 29):
                    grid[yy][0] = 'a'
                else:
                    grid[yy][0] = 'z'

        elif role == 'r':
            for yy in range(32):
                if yy == 0:
                    grid[yy][14], grid[yy][15] = 'a', 'z'
                elif yy == 1:
                    grid[yy][11:16] = list('bccba')
                elif yy == 2:
                    grid[yy][10:16] = list('dggggz')
                    grid[yy][15] = 'b'
                elif yy == 3:
                    grid[yy][10:16] = list('cggggb')
                elif yy == 4:
                    grid[yy][10:16] = list('bdddda')
                elif 5 <= yy <= 24:
                    grid[yy][10] = 'c'
                    grid[yy][11] = 'g'
                    grid[yy][12] = 'e' if yy % 4 != 0 else 'd'
                    grid[yy][13] = 'f'
                    grid[yy][14] = 'd'
                    grid[yy][15] = 'a'
                elif yy == 25:
                    grid[yy][10:16] = list('cgggga')
                elif yy in (26, 27):
                    grid[yy][10:16] = list('dgggga') if yy == 26 else list('cffffa')
                elif yy in (28, 29):
                    grid[yy][15] = 'a'
                else:
                    grid[yy][15] = 'z'

        # m: Recessed blind Gothic pointed stone arch + royal blue-and-gold hanging heraldic banner
        elif role == 'm':
            # Pointed Gothic blind arch hood-mold y=3..7 (columns x=2..13; x=0..1 & 14..15 remain seamless piers)
            grid[3][6:10] = list('dggd')
            grid[4][4:12] = list('dggbbggd')
            grid[5][3:13] = list('fgbbbbbbgf')
            # Gold banner crossbar at y=6
            grid[6][2:14] = list('fgbyoooooygf')
            for yy in range(7, 24):
                grid[yy][2] = 'g'
                grid[yy][3] = 'b' if yy < 22 else 'd'
                grid[yy][4] = 'c' if yy < 22 else 'e'
                grid[yy][11] = 'd' if yy < 22 else 'e'
                grid[yy][12] = 'e'
                grid[yy][13] = 'c'
                # Recessed niche background x=5..10
                for xx in range(5, 11):
                    grid[yy][xx] = 'c' if xx >= 8 else 'b'
                # Hanging royal blue & gold heraldic banner x=5..10, y=7..21
                if yy == 7:
                    grid[yy][5:11] = list('rrrqpp')
                elif yy == 8:
                    grid[yy][5:11] = list('roooqp')
                elif yy == 9:
                    grid[yy][5:11] = list('ryoyqp')
                elif yy == 10:
                    grid[yy][5:11] = list('rrrrqp')
                elif yy == 11:
                    # Gold heraldic chevron upper arms
                    grid[yy][5:11] = list('rrooyp')
                elif yy == 12:
                    grid[yy][5:11] = list('royoqp')
                elif yy == 13:
                    grid[yy][5:11] = list('oyrroy')
                elif yy in (14, 15, 16):
                    grid[yy][5:11] = list('rrroqp') if yy == 15 else list('rrrrqp')
                elif yy == 17:
                    # Gold lower border band
                    grid[yy][5:11] = list('ooooyx')
                elif yy == 18:
                    grid[yy][5:11] = list('rrrrqp')
                elif yy == 19:
                    # Swallowtail / pointed banner bottom with gold trim
                    grid[yy][5:11] = list('yrrqyx')
                elif yy == 20:
                    grid[yy][6:10] = list('yroy')
                elif yy == 21:
                    grid[yy][7:9] = list('oy')
            # Molded blind-arch sill at y=24..25
            grid[24][2:14] = list('dggggggggggd')
            grid[25][2:14] = list('ceeeeeeeeeec')

        # w: Tall pointed Gothic arched royal-blue stained-glass mullioned palace window
        elif role == 'w':
            grid[3][6:10] = list('fggf')
            grid[4][5:11] = list('fgppgf')
            grid[5][4:12] = list('fgplrqgf')
            grid[6][3:13] = list('fgploorqgf')
            grid[7][3:13] = list('fgpryorqgf')
            for yy in range(8, 22):
                grid[yy][3] = 'g'
                grid[yy][4] = 'p'
                grid[yy][11] = 'p'
                grid[yy][12] = 'd'
                if yy == 14:
                    # Stone/lead transom bar with gold boss
                    grid[yy][5:11] = list('ppoypp')
                elif yy in (9, 10):
                    # Upper stained glass sheen + central mullion
                    grid[yy][5:11] = list('lrpprq') if yy == 9 else list('rlppqr')
                elif yy in (11, 12, 16, 17):
                    # Gold diamond stained-glass glints inside twin lancets
                    grid[yy][5:11] = list('roppyr') if yy in (11, 16) else list('ryppqq')
                else:
                    grid[yy][5:11] = list('rrppqq')
            # Carved pale palace sill y=22..24
            grid[22][2:14] = list('fggggggggggd')
            grid[23][2:14] = list('deeeeeeeeeec')
            grid[24][3:13] = list('cccccccccc')

        # d: Monumental vaulted twin-arch royal castle portal with dark oak-and-gold double doors
        elif role == 'd':
            # Carved stone keystone & vaulted pointed arch y=2..8
            grid[2][5:11] = list('fggggf')
            grid[3][3:13] = list('efggggggfd')
            grid[4][2:14] = list('fgfppppppgfd')
            # Twin-arch tympanum with royal blue & gold rosette crest y=5..8
            grid[5][2:14] = list('fgprroorrqgd')
            grid[6][2:14] = list('fgprooooyqgd')
            grid[7][2:14] = list('fgpryyyyxqgd')
            grid[8][2:14] = list('fgppppppppgd')
            # Twin-arch oak-and-gold double palace doors y=9..28
            for yy in range(9, 29):
                grid[yy][2] = 'g'
                grid[yy][3] = 'b' if yy < 26 else 'd'
                grid[yy][12] = 'f'
                grid[yy][13] = 'c'
                for xx in range(4, 12):
                    if yy == 9:
                        # Twin sub-arch gold & stone lintel
                        grid[yy][xx] = 'g' if xx in (7, 8) else ('o' if xx in (5, 6, 9, 10) else 'y')
                    elif yy == 10:
                        grid[yy][xx] = 'u' if xx in (4, 7, 8, 11) else 't'
                    elif yy in (13, 23):
                        # Ornate royal gold strap hinges
                        grid[yy][xx] = 'o' if xx in (5, 6, 9, 10) else ('y' if xx in (4, 11) else 'u')
                    elif yy in (14, 24):
                        grid[yy][xx] = 'x' if xx in (5, 10) else ('u' if xx in (7, 8) else 'v')
                    elif xx in (7, 8):
                        # Gold-trimmed central astragal seam
                        grid[yy][xx] = 'y' if (xx == 7 and 15 <= yy <= 22) else 'u'
                    elif yy in (18, 19) and xx in (6, 9):
                        grid[yy][xx] = 'o' if yy == 18 else 'y'
                    else:
                        grid[yy][xx] = 't' if xx in (4, 9) else ('w' if xx in (5, 10) else 'v')
            # Pale carved royal threshold steps y=29..31
            grid[29][2:14] = list('dggggggggggd')
            grid[30][2:14] = list('bddddddddddb')
            grid[31][2:14] = list('zzzzzzzzzzzz')

        return grid

    tiles = [build_tile(r) for r in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(''.join(t[yy]) for t in tiles) for yy in range(32)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 4. roof.castle.crenel — 성채 흉벽 평지붕 (Crenellated Grey-Stone Battlement Roof, 48x48)
# ============================================================================
def cand_roof_castle_crenel(pal=None):
    """Authentic 3/4 top-down grey-stone castle battlement roof with walkable terrace & machicolation corbels."""
    leg = _legend(
        pal,
        z=('ashlar', 0),  # deep shadow / corbel murder-hole
        s=('stone', 0),   # dark merlon outline / overhang shadow
        t=('stone', 1),   # lower eave shadow
        a=('ashlar', 1),  # parapet drop shadow / embrasure shade
        b=('ashlar', 2),  # shaded stone face
        c=('stone', 2),   # cool stone shadow
        d=('ashlar', 3),  # flagstone mortar / mid stone
        e=('stone', 3),   # mid-light stone
        f=('ashlar', 5),  # light terrace flagstone
        g=('stone', 4),   # sunlit terrace flagstone / coping
        h=('stone', 5),   # crisp sunlit merlon coping highlight
    )

    def terrace_stone(xx: int, yy: int) -> str:
        # Inner north parapet drop-shadow at y=9..12
        if yy == 9:
            return 'z' if 3 <= xx <= 12 else 'a'
        if yy == 10:
            return 'a' if 3 <= xx <= 12 else 'b'
        if yy == 11:
            return 'b' if 3 <= xx <= 12 else 'd'
        if yy == 12:
            return 'd' if xx % 8 == 6 else 'f'
        # Subtle recessed drainage channel at y=28 before south parapet
        if yy == 28:
            return 'd' if xx % 4 != 0 else 'b'
        if yy == 29:
            return 'e'
        # 3/4 walkable sunlit flagstone paving (y=13..27): 5px high courses, staggered (6,14) / (2,10)
        ci = (yy - 13) // 5
        ry = (yy - 13) % 5
        joints = (6, 14) if ci % 2 == 0 else (2, 10)
        left_hi = ((joints[0] + 1) % 16, (joints[1] + 1) % 16)
        if ry == 4:
            return 'd' if xx not in joints else 'b'
        if xx in joints:
            return 'd'
        if ry == 0:
            return 'h' if xx in left_hi else 'g'
        if xx in left_hi:
            return 'g'
        if (ci + xx) % 5 == 0 and ry == 2:
            return 'e'
        return 'g' if ry == 1 else 'f'

    def build_piece(role: str) -> list[list[str]]:
        grid = [['.' for _ in range(16)] for _ in range(48)]

        # Determine merlon span along north (y=0..8) and south (y=30..38) parapets:
        # l: wider corner bastion x=0..12 (notch x=13..15)
        # m: centered merlon x=3..12 (notches x=0..2 and x=13..15 -> 6px notch across tile seam!)
        # r: wider corner bastion x=3..15 (notch x=0..2)
        def in_merlon(xx: int) -> bool:
            if role == 'l':
                return xx <= 12
            if role == 'r':
                return xx >= 3
            return 3 <= xx <= 12

        # ---- Top rows y=0..8: North crenellated merlons & transparent embrasure notches ----
        for yy in range(9):
            for xx in range(16):
                if in_merlon(xx):
                    # Outer bastion corners (xx=0 on l, xx=15 on r) stay 100% opaque ('s'/'z') to prevent sky pinholes!
                    on_left = (role == 'l' and xx == 0) or (role != 'l' and xx == 3)
                    on_right = (role == 'r' and xx == 15) or (role != 'r' and xx == 12)
                    if yy == 0:
                        grid[yy][xx] = 'z' if on_right else 's'
                    elif yy in (1, 2, 3):
                        # 3/4 sunlit horizontal top coping slab of merlon
                        if on_left:
                            grid[yy][xx] = 's' if yy == 1 and role == 'l' and xx == 0 else 'h'
                        elif on_right:
                            grid[yy][xx] = 'z' if (role == 'r' and xx == 15) else 'c'
                        else:
                            grid[yy][xx] = 'h' if yy == 1 else ('g' if yy == 2 else 'f')
                    elif yy == 4:
                        # Front lip edge of north merlon coping
                        grid[yy][xx] = 'z' if on_right else ('s' if on_left and role == 'l' else 'b')
                    else:
                        # Shaded south-facing inner back wall of north merlon (y=5..8)
                        if on_left:
                            grid[yy][xx] = 's' if (role == 'l' and xx == 0) else 'd'
                        elif on_right:
                            grid[yy][xx] = 'z' if (role == 'r' and xx == 15) else 'a'
                        else:
                            grid[yy][xx] = 'd' if yy == 5 else ('b' if yy in (6, 7) else 'a')
                else:
                    # Embrasure notch: y=0..5 open transparent sky, y=6..8 lower stone parapet breastwork sill
                    if yy <= 5:
                        grid[yy][xx] = '.'
                    elif yy == 6:
                        grid[yy][xx] = 's'
                    elif yy == 7:
                        grid[yy][xx] = 'g'
                    else:
                        grid[yy][xx] = 'b'

        # ---- Mid rows y=9..29: 100% opaque 3/4 walkable flagstone rampart terrace ----
        for yy in range(9, 30):
            for xx in range(16):
                grid[yy][xx] = terrace_stone(xx, yy)
            # West & East side rampart parapet walls enclosing the terrace on l and r
            if role == 'l':
                grid[yy][0] = 's'
                grid[yy][1] = 'h' if yy % 6 != 0 else 'g'
                grid[yy][2] = 'g' if yy % 6 != 0 else 'e'
                grid[yy][3] = 'b'
                if yy >= 12:
                    grid[yy][4] = 'a'
                    grid[yy][5] = 'd'
            elif role == 'r':
                if yy >= 12:
                    grid[yy][11] = 'd'
                grid[yy][12] = 'b'
                grid[yy][13] = 'g' if yy % 6 != 0 else 'e'
                grid[yy][14] = 'f' if yy % 6 != 0 else 'd'
                grid[yy][15] = 'z'

        # ---- Front rows y=30..47: South crenellated parapet + machicolation corbels ----
        for yy in range(30, 40):
            for xx in range(16):
                outer_l = role == 'l' and xx == 0
                outer_r = role == 'r' and xx == 15
                if in_merlon(xx):
                    on_left = outer_l or (role != 'l' and xx == 3)
                    on_right = outer_r or (role != 'r' and xx == 12)
                    if yy == 30:
                        # Sunlit 3/4 top coping slab of south merlon
                        grid[yy][xx] = 's' if outer_l else ('z' if outer_r else ('h' if xx % 5 != 0 else 'g'))
                    elif yy == 31:
                        # Crisp shadow line directly under south merlon coping cap (ensures strong Gate F contrast!)
                        grid[yy][xx] = 'z' if outer_r else 's'
                    elif yy == 39:
                        # Parapet string-course sunlit molding
                        grid[yy][xx] = 's' if outer_l else ('z' if outer_r else ('h' if xx % 4 < 2 else 'g'))
                    else:
                        # Dressed south merlon vertical face (y=32..38) with narrow slit on bastion/merlon center
                        slit_x = 6 if role == 'l' else (9 if role == 'r' else 7)
                        if xx == slit_x and 33 <= yy <= 36:
                            grid[yy][xx] = 'z'
                        elif xx == slit_x + 1 and 33 <= yy <= 36:
                            grid[yy][xx] = 'h' if yy < 36 else 'g'
                        elif on_left:
                            grid[yy][xx] = 's' if outer_l else 'g'
                        elif on_right:
                            grid[yy][xx] = 'z' if outer_r else 'b'
                        elif yy == 35:
                            grid[yy][xx] = 'd'
                        elif yy == 38:
                            grid[yy][xx] = 'b'
                        else:
                            grid[yy][xx] = 'f' if yy in (32, 36) else 'e'
                else:
                    # Recessed shadowed south embrasure slot between merlons
                    if yy in (30, 31):
                        grid[yy][xx] = 'z'
                    elif yy in (32, 33, 34):
                        grid[yy][xx] = 'a' if yy == 32 else 's'
                    elif yy == 35:
                        # Sunlit embrasure sill top
                        grid[yy][xx] = 'g'
                    elif yy == 36:
                        grid[yy][xx] = 'd'
                    elif yy in (37, 38):
                        grid[yy][xx] = 's' if yy == 37 else 'b'
                    else:
                        grid[yy][xx] = 'g'

        # y=40: dark shadow groove under parapet string-course
        for xx in range(16):
            grid[40][xx] = 'z' if (role == 'r' and xx == 15) else 's'

        # y=41..45: Projecting stone machicolation corbel brackets (4px period: x%4 in (1,2) bracket, (3,0) murder-hole)
        for yy in range(41, 46):
            for xx in range(16):
                if role == 'l' and xx == 0:
                    grid[yy][xx] = 's'
                    continue
                if role == 'r' and xx == 15:
                    grid[yy][xx] = 'z'
                    continue
                m4 = xx % 4
                if m4 == 1:
                    # Left sunlit face of stepped stone corbel bracket
                    grid[yy][xx] = 'g' if yy <= 42 else ('f' if yy == 43 else ('e' if yy == 44 else 'b'))
                elif m4 == 2:
                    # Right shaded face of stepped stone corbel bracket
                    grid[yy][xx] = 'e' if yy <= 42 else ('d' if yy == 43 else ('b' if yy == 44 else 'a'))
                else:
                    # Deep shadowed machicolation arch / murder-hole recess
                    grid[yy][xx] = 'z' if yy <= 43 else ('s' if yy == 44 else 't')

        # y=46..47: 100% opaque bottom eave shadow sitting seamlessly atop castle walls
        for xx in range(16):
            grid[46][xx] = 'z' if (role == 'r' and xx == 15) or xx % 4 in (0, 3) else 't'
            grid[47][xx] = 'z'

        return grid

    pieces = [build_piece(r) for r in ('l', 'm', 'r')]
    rows = [''.join(''.join(p[yy]) for p in pieces) for yy in range(48)]
    return dot.grid(rows, leg).img()


# ============================================================================
# 5. roof.castle.crenel.dark — 흑요·청석 암흑 흉벽 평지붕 (Dark Slate Battlement Roof, 48x48)
# ============================================================================
def cand_roof_castle_crenel_dark(pal=None):
    """Dark charcoal-indigo & slate castle battlement roof with steel-blue rim highlights and gold corner finials."""
    leg = _legend(
        pal,
        i=('iron', 0),    # interior murder-hole / deep slit
        p=('slate', 0),   # dark indigo-slate edge (non-ink!)
        z=('ashlar', 0),  # charcoal obsidian shadow (non-ink!)
        q=('cobble', 0),  # dark slate shadow
        r=('slate', 1),   # deep indigo-slate block
        s=('iron', 1),    # dark forged iron / basalt
        a=('ashlar', 1),  # mid-dark slate bevel
        b=('cobble', 1),  # slate paving shadow
        c=('iron', 2),    # mid steel-slate
        d=('cobble', 2),  # rampart slate slab
        e=('iron', 3),    # sunlit steel-blue terrace slab
        f=('cobble', 3),  # cool lavender-slate paving highlight
        u=('slate', 2),   # royal indigo accent
        g=('iron', 4),    # steel-blue coping rim highlight
        h=('iron', 5),    # bright forged steel glint
        # Gold-studded corner finial accent
        x=('roof', 2),    # bronze-gold base
        y=('roof', 3),    # burnished gold
        o=('roof', 4),    # gleaming gold finial glint
    )

    def dark_terrace(xx: int, yy: int) -> str:
        # North parapet drop shadow y=9..12
        if yy == 9:
            return 'p'
        if yy == 10:
            return 'z' if 4 <= xx <= 11 else 's'
        if yy == 11:
            return 's' if 4 <= xx <= 11 else 'c'
        # Forged steel-riveted walkway border & drainage channel at y=12 and y=28..29
        if yy == 12:
            return 'g' if xx in (2, 3, 10, 11) else 'e'
        if yy == 28:
            return 'p' if xx % 4 == 2 else 's'
        if yy == 29:
            return 'e'
        # Monolithic chiseled dark slate & steel-blue rampart flagstones (y=13..27) — zero zipper banding!
        ci = (yy - 13) // 5
        ry = (yy - 13) % 5
        joints = (3, 11) if ci % 2 == 0 else (7,)
        if ry == 4:
            return 'p' if xx in joints else 'r'
        if xx in joints:
            return 'r' if ry == 0 else 'p'
        left_hi = tuple((j + 1) % 16 for j in joints)
        right_sh = tuple((j - 1) % 16 for j in joints)
        if ry == 0:
            return 'h' if xx in left_hi else ('e' if xx in right_sh else 'g')
        if xx in left_hi:
            return 'g' if ry == 1 else 'f'
        if xx in right_sh:
            return 'c' if ry >= 2 else 'd'
        if ry == 1:
            return 'f'
        if ry == 2:
            return 'e' if (ci == 1 and 8 <= xx <= 13) else 'd'
        return 'c'

    def build_piece(role: str) -> list[list[str]]:
        grid = [['.' for _ in range(16)] for _ in range(48)]

        # Stepped Gothic obsidian merlons:
        # l: corner bastion x=0..11 (notch x=12..15)
        # m: Gothic merlon x=4..11 (8px merlon, 8px notch x=0..3 & x=12..15 with stepped shoulder at y=4..5!)
        # r: corner bastion x=4..15 (notch x=0..3)
        def in_merlon(xx: int, yy: int = 2) -> bool:
            if role == 'l':
                return xx <= (11 if yy < 4 else 12)
            if role == 'r':
                return xx >= (4 if yy < 4 else 3)
            return (4 <= xx <= 11) if yy < 4 else (3 <= xx <= 12)

        # ---- Top rows y=0..8: Stepped Gothic dark-slate merlons + gold corner finials ----
        for yy in range(9):
            for xx in range(16):
                if in_merlon(xx, yy):
                    # Keep outer corners (xx=0 on l, xx=15 on r) 100% opaque ('p'/'z'); chamfer only notch-side tips!
                    if yy == 0 and ((role == 'l' and xx == 11) or (role == 'r' and xx == 4) or (role == 'm' and xx in (4, 11))):
                        grid[yy][xx] = '.'
                        continue
                    on_left = (role == 'l' and xx == 0) or (role != 'l' and not in_merlon(xx - 1, yy))
                    on_right = (role == 'r' and xx == 15) or (role != 'r' and not in_merlon(xx + 1, yy))
                    if yy == 0:
                        grid[yy][xx] = 'z' if (role == 'r' and xx == 15) else 'p'
                    elif yy in (1, 2, 3):
                        # Gold-studded corner finial boss on l (x=4..5) and r (x=10..11)
                        if role == 'l' and xx in (4, 5) and yy in (2, 3):
                            grid[yy][xx] = 'o' if (xx == 4 and yy == 2) else ('y' if yy == 2 or xx == 4 else 'x')
                        elif role == 'r' and xx in (10, 11) and yy in (2, 3):
                            grid[yy][xx] = 'o' if (xx == 10 and yy == 2) else ('y' if yy == 2 or xx == 10 else 'x')
                        elif on_left:
                            grid[yy][xx] = 'p' if (role == 'l' and xx == 0) else 'h'
                        elif on_right:
                            grid[yy][xx] = 'z' if (role == 'r' and xx == 15) else 's'
                        else:
                            grid[yy][xx] = 'g' if yy == 1 else ('e' if yy == 2 else 'u')
                    elif yy == 4:
                        grid[yy][xx] = 'z' if on_right else ('g' if on_left and not (role == 'l' and xx == 0) else 'p')
                    else:
                        if on_left:
                            grid[yy][xx] = 'p' if (role == 'l' and xx == 0) else 'e'
                        elif on_right:
                            grid[yy][xx] = 'z'
                        else:
                            grid[yy][xx] = 'c' if yy == 5 else ('r' if yy in (6, 7) else 'p')
                else:
                    if yy <= 5:
                        grid[yy][xx] = '.'
                    elif yy == 6:
                        grid[yy][xx] = 'p'
                    elif yy == 7:
                        grid[yy][xx] = 'g'
                    else:
                        grid[yy][xx] = 'r'

        # ---- Mid rows y=9..29: 100% opaque dark slate & steel-blue rampart terrace ----
        for yy in range(9, 30):
            for xx in range(16):
                grid[yy][xx] = dark_terrace(xx, yy)
            if role == 'l':
                grid[yy][0] = 'p'
                grid[yy][1] = 'g' if yy not in (16, 23) else 'o'
                grid[yy][2] = 'e' if yy not in (16, 23) else 'y'
                grid[yy][3] = 'r'
                if yy >= 12:
                    grid[yy][4] = 'p'
            elif role == 'r':
                if yy >= 12:
                    grid[yy][11] = 's'
                grid[yy][12] = 'r'
                grid[yy][13] = 'g' if yy not in (16, 23) else 'o'
                grid[yy][14] = 'c' if yy not in (16, 23) else 'y'
                grid[yy][15] = 'z'

        # ---- Front rows y=30..47: Dark obsidian south parapet + steel-rimmed machicolations ----
        for yy in range(30, 40):
            for xx in range(16):
                outer_l = role == 'l' and xx == 0
                outer_r = role == 'r' and xx == 15
                if in_merlon(xx, 4):
                    on_left = outer_l or (role != 'l' and xx == 3)
                    on_right = outer_r or (role != 'r' and xx == 12)
                    if yy == 30:
                        grid[yy][xx] = 'p' if outer_l else ('z' if outer_r else ('h' if on_left else 'g'))
                    elif yy == 31:
                        # Deep overhang shadow under steel-blue coping cap (strong Gate F contrast!)
                        grid[yy][xx] = 'z' if outer_r else 'p'
                    elif yy == 39:
                        grid[yy][xx] = 'p' if outer_l else ('z' if outer_r else ('g' if xx % 4 < 2 else 'e'))
                    else:
                        # Gold-studded corner accent on south bastion face + iron arrow-loop
                        if role == 'l' and xx in (4, 5) and yy in (33, 34):
                            grid[yy][xx] = 'o' if (xx == 4 and yy == 33) else 'y'
                        elif role == 'r' and xx in (10, 11) and yy in (33, 34):
                            grid[yy][xx] = 'o' if (xx == 10 and yy == 33) else 'y'
                        elif xx == 7 and 33 <= yy <= 36:
                            grid[yy][xx] = 'i'
                        elif xx == 8 and 33 <= yy <= 36:
                            grid[yy][xx] = 'g'
                        elif on_left:
                            grid[yy][xx] = 'p' if outer_l else 'g'
                        elif on_right:
                            grid[yy][xx] = 'z' if outer_r else 'p'
                        elif yy == 35:
                            grid[yy][xx] = 'r'
                        elif yy == 38:
                            grid[yy][xx] = 'z'
                        else:
                            grid[yy][xx] = 'e' if yy == 32 else ('c' if yy in (33, 36) else 's')
                else:
                    if yy in (30, 31):
                        grid[yy][xx] = 'p'
                    elif yy in (32, 33, 34):
                        grid[yy][xx] = 'i' if (2 <= xx <= 13 and yy >= 33) else 'p'
                    elif yy == 35:
                        grid[yy][xx] = 'g'
                    elif yy == 36:
                        grid[yy][xx] = 'c'
                    elif yy in (37, 38):
                        grid[yy][xx] = 'p'
                    else:
                        grid[yy][xx] = 'e'

        for xx in range(16):
            grid[40][xx] = 'z' if (role == 'r' and xx == 15) else 'p'

        # y=41..45: Forged steel-rimmed dark machicolation corbels with pointed iron tips
        for yy in range(41, 46):
            for xx in range(16):
                if role == 'l' and xx == 0:
                    grid[yy][xx] = 'p'
                    continue
                if role == 'r' and xx == 15:
                    grid[yy][xx] = 'z'
                    continue
                m4 = xx % 4
                if m4 == 1:
                    grid[yy][xx] = 'h' if yy == 41 else ('g' if yy == 42 else ('e' if yy == 43 else ('c' if yy == 44 else 'g')))
                elif m4 == 2:
                    grid[yy][xx] = 'c' if yy <= 42 else ('r' if yy == 43 else ('s' if yy == 44 else 'p'))
                else:
                    grid[yy][xx] = 'i' if (yy <= 43 and 2 <= xx <= 13) else ('p' if yy <= 44 else 'z')

        # y=46..47: 100% opaque dark obsidian eave shadow sitting seamlessly atop wall.castle.obsidian
        for xx in range(16):
            grid[46][xx] = 'p' if xx % 4 in (1, 2) else 'z'
            grid[47][xx] = 'z'

        return grid

    pieces = [build_piece(r) for r in ('l', 'm', 'r')]
    rows = [''.join(''.join(p[yy]) for p in pieces) for yy in range(48)]
    return dot.grid(rows, leg).img()


# ============================================================================
# Exported Item Schemas & Builder Registry
# ============================================================================
CASTLE_ITEMS = {
    'wall.castle.keep': _wall_schema(
        'wall.castle.keep',
        '성채 거석 성벽 (Fortress Ashlar Keep)',
        '거석 마름돌 성채 벽 1층/본채 세트(80×32). 장단 교차 모서리 귀틀돌(l/r), 이음 없는 거석 조적(m), 총안 세로 창살 창(w), 아치형 쇠창살 포트컬리스 참나무 성문(d), 하단 경사 석조 기단(y=26..31, 전폭 불투명).',
        [
            'l·m·w·d·r 5칸 모두 100% 불투명하며 바깥 세로 틈이 없다',
            '총안 창(w)과 포트컬리스 아치 성문(d)이 1배율에서 성채로 읽힌다',
            'y=26..31 경사 석조 기단이 모든 칸을 끊김 없이 잇는다',
        ],
        ['stone', 'ashlar', 'cobble', 'iron', 'wood', 'timber'],
    ),
    'wall.castle.keep.upper': _wall_schema(
        'wall.castle.keep.upper',
        '성채 상층 거석 성벽 (Upper Fortress Ashlar Keep)',
        '2~3층 적층 전용 거석 성채 상층 벽 세트(80×32). wall.castle.keep 과 동일한 거석 마름돌·세로 창살 창(w)을 유지하되 하단 y=26..31 기단·접지선을 제거하고 평탄한 러닝본드 거석 조적으로 이어 다층 성탑·본성이 끊김 없이 솟아오른다.',
        [
            '하단 y=26..31 에 경사 기단이나 어두운 접지 줄이 없어 2~3층 적층 시 단일 거석 성벽으로 읽힌다',
            '전 조각 100% 불투명하며 모든 가로·세로 조적 이음이 매끄럽다',
        ],
        ['stone', 'ashlar', 'cobble', 'iron', 'wood', 'timber', 'slate'],
    ),
    'wall.castle.tower': _wall_schema(
        'wall.castle.tower',
        '성채 첨탑 세로창 성벽 (Spire Tower Lancet Masonry)',
        '2칸(32px, L+R) 첨탑 몸통 전용 거석 성벽 세트(80×32). l(x=12..15)·r(x=0..3) 경계 중앙(y=6..21)에 밝은 석재 아치 테두리·깊은 감실·코발트 스테인드글라스·수직 쇠창살이 결합된 8px 고딕 란셋 창을 새기고 바깥 모서리 귀틀돌(l 0..4, r 11..15)과 평탄한 하단 석재(y=26..31)로 마감했다.',
        [
            'L+R 2칸(32px) 조합 시 정중앙에 8px 고딕 스테인드글라스·쇠창살 란셋 창이 선명히 맺혀 눈먼 벽이 되지 않는다',
            'm·w·d 는 wall.castle.keep.upper 와 매끄럽게 호환되며 S·J 관문 0 FAIL / 0 WARN 을 만족한다',
        ],
        ['stone', 'ashlar', 'cobble', 'iron', 'wood', 'timber', 'slate'],
    ),
    'wall.castle.obsidian': _wall_schema(
        'wall.castle.obsidian',
        '흑요·청석 암흑 성벽 (Dark Slate Obsidian Citadel)',
        '흑요·청석 암흑 성채 1층 벽 세트(80×32). 절제된 암철 모서리 귀틀돌(l/r), 짙은 현무암·청석 조적(m), 황금 호박빛 고딕 란셋 창(w), 좌우 쌍횃불 화로(#f0df97/#c97a33)와 밝은 단조 강철 쐐기돌·수직 포트컬리스(#848a92/#a8aeb0)가 돋보이는 성문(d), 암흑 철석 기단(y=26..31).',
        [
            '성문(d)의 좌우 호박빛 벽면 횃불과 밝은 강철 아치·수직 창살이 1배율에서도 어두운 성벽 위로 뚜렷이 읽힌다',
            'l·r 모서리 귀틀돌에 지퍼 같은 밝은 리벳 점선이 없어 인접 탑 접합부가 차분하다',
            '전 조각 100% 불투명, 가로·세로 이음 결함이 없다',
        ],
        ['iron', 'slate', 'cobble', 'stone', 'ashlar', 'roof'],
    ),
    'wall.castle.obsidian.upper': _wall_schema(
        'wall.castle.obsidian.upper',
        '흑요·청석 상층 암흑 성벽 (Upper Dark Obsidian Citadel)',
        '2~3층 적층 전용 흑요·청석 암흑 성채 상층 벽 세트(80×32). wall.castle.obsidian 과 동일한 암청석 블록·호박빛 란셋 창(w)·절제된 암철 귀틀돌(l/r)을 유지하되 하단 y=26..31 을 기단 없는 평탄한 암흑 조적으로 마감했다.',
        [
            '하단 y=26..31 기단 없이 2~3층 암흑 성탑이 한 덩어리로 솟아오른다',
            '전 조각 100% 불투명하며 가로·세로 이음 결함이 없다',
        ],
        ['iron', 'slate', 'cobble', 'stone', 'ashlar', 'roof'],
    ),
    'wall.castle.arcade': _wall_schema(
        'wall.castle.arcade',
        '성채 회랑·문장 벽 (Royal Castle Cloister & Heraldic Banner)',
        '밝은 왕실 석회암 성채 회랑 벽 세트(80×32). 조각 주두 모서리 필라스터(l/r), 고딕 블라인드 아치와 청색·황금 왕실 문장 배너(m), 청색 스테인드글라스 고딕 쌍창(w), 쌍아치 왕실 참나무·황금 대문(d).',
        [
            '밝은 왕실 석회암 조적 위에 청색·황금 문장 배너(m)와 스테인드글라스 창(w)이 선명하다',
            '전 조각 100% 불투명하며 wall.castle.keep 위 2층 회랑으로도 자연스럽게 얹힌다',
        ],
        ['stone', 'ashlar', 'cobble', 'slate', 'roof', 'wood', 'timber'],
    ),
    'roof.castle.crenel': _crenel_roof_schema(
        'roof.castle.crenel',
        '성채 흉벽 평지붕 (Crenellated Grey-Stone Battlement Roof)',
        '3/4 탑뷰 회색 석조 성채 흉벽 평지붕(48×48, end=1). 바깥 모서리(0,0 / 15,0)까지 빈틈없이 채운 북쪽 톱니 흉벽과 투명 총안 홈(y=0..8), 보행 가능한 밝은 판석 테라스(y=9..29), 남쪽 흉벽 정면과 돌출 석조 마시쿨라시옹 코벨(y=30..47).',
        [
            '북쪽 총안 홈이 투명하게 열리고 l(0,0)·r(15,0) 바깥 모서리가 불투명해 인접 벽과 맞닿아도 1px 하늘 구멍이 생기지 않는다',
            '가운데 판석 테라스(y=9..29)가 3/4 윗면으로 명확히 읽힌다',
            '남쪽 흉벽과 마시쿨라시옹 코벨 그늘이 아래 성벽과 빈틈 없이 맞물린다',
        ],
        ['stone', 'ashlar', 'cobble', 'iron'],
    ),
    'roof.castle.crenel.dark': _crenel_roof_schema(
        'roof.castle.crenel.dark',
        '흑요·청석 암흑 흉벽 평지붕 (Dark Slate Battlement Roof)',
        '3/4 탑뷰 흑요·청석 암흑 성채 흉벽 평지붕(48×48, end=1). 바깥 모서리(0,0 / 15,0)가 불투명한 강철 청회색 테두리·황금 모서리 장식 북쪽 흉벽(y=0..8), 암청석 판석 통로(y=9..29), 남쪽 흉벽과 철제 스파이크 코벨(y=30..47).',
        [
            'l(0,0)·r(15,0) 바깥 모서리가 불투명(p/z)해 인접 암흑 성탑과 맞닿을 때 1px 핀홀이 없다',
            '모서리 황금 피니얼 장식과 고딕 단차 흉벽으로 일반 회색 흉벽과 구조·인상이 다르다',
        ],
        ['iron', 'slate', 'cobble', 'stone', 'ashlar', 'roof'],
    ),
}

CASTLE_BUILDERS = {
    'wall.castle.keep': cand_wall_castle_keep,
    'wall.castle.keep.upper': cand_wall_castle_keep_upper,
    'wall.castle.tower': cand_wall_castle_tower,
    'wall.castle.obsidian': cand_wall_castle_obsidian,
    'wall.castle.obsidian.upper': cand_wall_castle_obsidian_upper,
    'wall.castle.arcade': cand_wall_castle_arcade,
    'roof.castle.crenel': cand_roof_castle_crenel,
    'roof.castle.crenel.dark': cand_roof_castle_crenel_dark,
}


def render_preview_sheet(out_path: str | None = None) -> str:
    """Render 3x + 1x inspection contact sheet for all 8 castle items + assembled smoke tests."""
    from PIL import Image, ImageDraw
    import assemble

    if out_path is None:
        out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preview_castle.png')

    pal = dot.palette(THEME)
    imgs = {k: fn(pal) for k, fn in CASTLE_BUILDERS.items()}

    # Load roof.spire from style_r4 (line B) for realistic 2-col spire shaft smoke assembly
    parts = {k: {'item': CASTLE_ITEMS[k], 'img': imgs[k]} for k in CASTLE_ITEMS}
    r4_path = os.path.join(_BK_DIR, 'rounds', THEME, 'style_r4.py')
    if os.path.exists(r4_path):
        import importlib.util
        spec = importlib.util.spec_from_file_location('fk_r4_preview', r4_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        seed_by_id = {it['id']: it for it in dot.seed(THEME)['items']}
        if hasattr(mod, 'cand_roof_spire_B') and 'roof.spire' in seed_by_id:
            cv = mod.cand_roof_spire_B()
            if isinstance(cv, tuple):
                cv = cv[0]
            sp_im = cv if isinstance(cv, Image.Image) else (cv.img() if callable(getattr(cv, 'img', None)) else cv.img)
            parts['roof.spire'] = {'item': seed_by_id['roof.spire'], 'img': sp_im}

    def grass_bg(im: Image.Image, pad: int = 6) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (96, 140, 64, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(108, 152, 72, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    def checker_bg(im: Image.Image, pad: int = 6) -> Image.Image:
        bg = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (42, 46, 56, 255))
        dr = ImageDraw.Draw(bg)
        for gy in range(0, bg.height, 8):
            for gx in range(0, bg.width, 8):
                if ((gx // 8) + (gy // 8)) % 2 == 0:
                    dr.rectangle([gx, gy, gx + 7, gy + 7], fill=(52, 57, 68, 255))
        bg.alpha_composite(im, (pad, pad))
        return bg

    # Build 3 diagnostic smoke assemblies verifying all 4 Round 1 fixes
    smokes = []
    # Smoke 1: 3F Keep Tower + 2F Gatehouse (tests crenel (0,0) abutment pinhole fix + keep.upper flush courses!)
    r_keep = {
        'id': 'smoke_keep', 'title': 'Smoke 1', 'use': 'home',
        'masses': [
            {
                'id': 'ltow', 'kind': 'ridge_side', 'cols': 3, 'storeys': 3, 'x': 0, 'depth': 1,
                'roof': 'roof.castle.crenel',
                'walls': [
                    {'item': 'wall.castle.keep.upper', 'letters': 'L W R'},
                    {'item': 'wall.castle.keep.upper', 'letters': 'L W R'},
                    {'item': 'wall.castle.keep', 'letters': 'L W R'},
                ],
            },
            {
                'id': 'main', 'kind': 'ridge_side', 'cols': 4, 'storeys': 2, 'x': 3, 'depth': 0,
                'roof': 'roof.castle.crenel',
                'walls': [
                    {'item': 'wall.castle.keep.upper', 'letters': 'L W W R'},
                    {'item': 'wall.castle.keep', 'letters': 'L D W R'},
                ],
            },
        ],
    }
    s1 = assemble.assemble(r_keep, parts, pal, THEME, require_gable_front=False, depth_ground=True)
    smokes.append(('Smoke 1: 3F/2F Soaring Keep (0 pinhole, flush upper)', s1['img'].img()))

    # Smoke 2: 2-Col (32px) Spire Tower Shaft ('L R' x 3 storeys with centered 8px Gothic stained-glass lancet!)
    spire_roof = 'roof.spire' if 'roof.spire' in parts else 'roof.castle.crenel'
    r_tower = {
        'id': 'smoke_tower', 'title': 'Smoke 2', 'use': 'home',
        'masses': [
            {
                'id': 'spire', 'kind': 'ridge_side', 'cols': 2, 'storeys': 3, 'x': 0, 'depth': 0,
                'roof': spire_roof,
                'walls': [
                    {'item': 'wall.castle.tower', 'letters': 'L R'},
                    {'item': 'wall.castle.tower', 'letters': 'L R'},
                    {'item': 'wall.castle.keep', 'letters': 'L R'},
                ],
            },
        ],
    }
    s2 = assemble.assemble(r_tower, parts, pal, THEME, require_gable_front=False, depth_ground=True)
    smokes.append(('Smoke 2: 2-Col Spire Shaft (L+R Gothic Lancet)', s2['img'].img()))

    # Smoke 3: Torch-Lit Obsidian Citadel (tests crenel.dark (15,0) pinhole fix, obsidian.upper, torch-lit gate [d], subtle quoins!)
    r_obs = {
        'id': 'smoke_obs', 'title': 'Smoke 3', 'use': 'home',
        'masses': [
            {
                'id': 'main', 'kind': 'ridge_side', 'cols': 4, 'storeys': 2, 'x': 0, 'depth': 0,
                'roof': 'roof.castle.crenel.dark',
                'walls': [
                    {'item': 'wall.castle.obsidian.upper', 'letters': 'L W W R'},
                    {'item': 'wall.castle.obsidian', 'letters': 'L D W R'},
                ],
            },
            {
                'id': 'keep', 'kind': 'ridge_side', 'cols': 3, 'storeys': 3, 'x': 4, 'depth': 1,
                'roof': 'roof.castle.crenel.dark',
                'walls': [
                    {'item': 'wall.castle.obsidian.upper', 'letters': 'L W R'},
                    {'item': 'wall.castle.obsidian.upper', 'letters': 'L W R'},
                    {'item': 'wall.castle.obsidian', 'letters': 'L W R'},
                ],
            },
        ],
    }
    s3 = assemble.assemble(r_obs, parts, pal, THEME, require_gable_front=False, depth_ground=True)
    smokes.append(('Smoke 3: Torch-Lit Obsidian Citadel (0 zipper, torch [d])', s3['img'].img()))

    W, H = 1480, 1020
    canvas = Image.new('RGBA', (W, H), (24, 27, 34, 255))
    dr = ImageDraw.Draw(canvas)
    dr.text((24, 16), 'MEDIEVAL CASTLE / FORTRESS PARTS v2 (8 ITEMS: 3x + 1x) - FANTASY-KINGDOM LOCKED PALETTE (53 COLORS)', fill=(235, 240, 248, 255))

    wall_keys = [
        'wall.castle.keep',
        'wall.castle.keep.upper',
        'wall.castle.tower',
        'wall.castle.obsidian',
        'wall.castle.obsidian.upper',
        'wall.castle.arcade',
    ]
    cy = 48
    for idx, k in enumerate(wall_keys, 1):
        im = imgs[k]
        dr.text((24, cy), f'{idx}. {k} (80x32: l | m | w | d | r)', fill=(210, 220, 235, 255))
        c3 = checker_bg(im, pad=4).resize(((im.width + 8) * 3, (im.height + 8) * 3), Image.NEAREST)
        c1 = grass_bg(im, pad=4)
        canvas.alpha_composite(c3, (24, cy + 16))
        canvas.alpha_composite(c1, (24 + c3.width + 14, cy + 16))
        if k == 'wall.castle.tower':
            lr = Image.new('RGBA', (32, 32))
            lr.paste(im.crop((0, 0, 16, 32)), (0, 0))
            lr.paste(im.crop((64, 0, 80, 32)), (16, 0))
            lr3 = grass_bg(lr, pad=3).resize((38 * 3, 38 * 3), Image.NEAREST)
            dr.text((24 + c3.width + 14, cy + 62), 'L+R (32x32) 3x:', fill=(240, 223, 151, 255))
            canvas.alpha_composite(lr3, (24 + c3.width + 120, cy + 12))
        cy += 146

    # Bottom-right: 2 crenellated roofs (7 & 8)
    rx = 560
    ry_top = 740
    for idx, k in enumerate(('roof.castle.crenel', 'roof.castle.crenel.dark'), 7):
        im = imgs[k]
        ox = rx + (idx - 7) * 420
        dr.text((ox, ry_top), f'{idx}. {k} (48x48, opaque corners)', fill=(210, 220, 235, 255))
        g3 = grass_bg(im, pad=4).resize(((im.width + 8) * 3, (im.height + 8) * 3), Image.NEAREST)
        g1 = grass_bg(im, pad=4)
        canvas.alpha_composite(g3, (ox, ry_top + 18))
        canvas.alpha_composite(g1, (ox + g3.width + 12, ry_top + 18))

    # Top-right: 3 Smoke Assemblies at zoomed + 1x RPG scale
    sx_positions = [560, 860, 1110]
    for (label, sim), sx in zip(smokes, sx_positions):
        dr.text((sx, 48), label[:34], fill=(240, 223, 151, 255))
        if len(label) > 34:
            dr.text((sx, 62), label[34:], fill=(180, 192, 210, 255))
        scale = 2 if sim.width > 64 or sim.height > 150 else 3
        s_zoom = grass_bg(sim, pad=4).resize(((sim.width + 8) * scale, (sim.height + 8) * scale), Image.NEAREST)
        s_1x = grass_bg(sim, pad=4)
        canvas.alpha_composite(s_zoom, (sx, 80))
        dr.text((sx, 80 + s_zoom.height + 8), f'1x ({sim.width}x{sim.height}):', fill=(180, 192, 210, 255))
        canvas.alpha_composite(s_1x, (sx, 80 + s_zoom.height + 24))

    canvas.save(out_path)
    return out_path


if __name__ == '__main__':
    import gate

    pal_fk = dot.palette(THEME)
    built = {k: fn(pal_fk) for k, fn in CASTLE_BUILDERS.items()}
    recolor_res = gate.check_recolor(built)
    fails_n = warns_n = 0
    for item_key, item_im in built.items():
        sc = CASTLE_ITEMS[item_key]
        checks = gate.check_item(sc, item_im, pal_fk) + [
            gate.check_line_material(item_im, [], extra=sc['extraRamps'], pal=pal_fk),
            recolor_res[item_key],
        ]
        f_list = [c for c in checks if not c['ok'] and c['level'] == 'FAIL']
        w_list = [c for c in checks if not c['ok'] and c['level'] == 'WARN']
        fails_n += len(f_list)
        warns_n += len(w_list)
        print(f'{item_key:28s} {item_im.width}x{item_im.height} sha256={dot.image_hash(item_im)} FAIL={len(f_list)} WARN={len(w_list)}')
    preview_file = render_preview_sheet()
    print(f'TOTAL: {len(built)} items | FAIL={fails_n} WARN={warns_n} | preview={preview_file}')
    raise SystemExit(1 if fails_n or warns_n else 0)
