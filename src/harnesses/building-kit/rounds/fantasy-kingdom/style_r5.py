"""building-kit fantasy-kingdom style-r5 후보 — 그리기 에이전트가 쓴다(행 문자열 손 도트, 팔레트 램프 글자만).

중세 판타지 왕국 · 화풍 판(줄 글자 A·B·C 가 곧 줄).
한 후보 키의 항목 전부를 같은 에이전트가 그린다. 함수는 (dot.Cv, meta) 를 돌려준다. meta 는 비어 있어도 된다. hex 색 금지.
"""
import dot

ROUND = 'style-r5'
WAVE = 'style'
NOTES = {}

# >>> cand_band_trim_A
def cand_band_trim_A():
    # 버들항식 따뜻한 목조 들보 + 얇은 마름돌 층띠 + 대칭 서까래 코벨 + 양끝 2px 입체 챔퍼(inset=2 벽과 시각적 정렬, 100% 불투명)
    leg = dot.legend('fantasy-kingdom', **{
        '1': ('timber', 1), '2': ('timber', 2), '3': ('timber', 3),
        '4': ('timber', 4), '5': ('timber', 5), '6': ('timber', 6),
        'B': ('stone', 1), 'C': ('stone', 2),
        'G': ('ashlar', 0), 'H': ('ashlar', 1), 'I': ('ashlar', 2),
        'J': ('ashlar', 3), 'K': ('ashlar', 4), 'L': ('ashlar', 5), 'M': ('ashlar', 6),
    })

    def cell(x, y):
        bx = x % 8
        jx = x % 16 == 7
        hx = x % 16 == 8
        if y == 0:
            return '2'
        if y == 1:
            return '6' if bx in (1, 2) else '4' if jx else '5'
        if y == 2:
            return '5' if x % 16 in (3, 11) else '4'
        if y == 3:
            return '3'
        if y == 4:
            return '2'
        if y == 5:
            return '1'
        if y == 6:
            return 'J' if jx else 'M' if hx else 'L'
        if y == 7:
            return 'I' if jx else 'K'
        if y == 8:
            return 'H' if jx else 'J'
        if y == 9:
            return 'H'
        if 10 <= y <= 12:
            if bx == 3:
                return '5' if y == 10 else '4' if y == 11 else '3'
            if bx == 4:
                return '3' if y < 12 else '2'
            if bx == 5 and y < 12:
                return 'G'
            return 'B' if y == 10 else 'H'
        if y == 13:
            return 'H' if bx in (3, 4) else 'I'
        if y == 14:
            return 'H'
        return 'G'

    rows = []
    for y in range(16):
        l = [cell(x, y) for x in range(16)]
        m = [cell(x, y) for x in range(16)]
        r = [cell(x, y) for x in range(16)]
        # 왼끝 2px 입체 단차 베벨(x=0,1) + x=2 밝은 모서리 마감
        if y <= 5:
            l[0] = '1' if y in (0, 5) else '2'
            l[1] = '2' if y in (0, 4, 5) else '3'
            if y in (1, 2):
                l[2] = '6' if y == 1 else '5'
        elif y <= 9:
            l[0] = 'B' if y <= 8 else 'G'
            l[1] = 'I' if y <= 7 else 'H'
            if y in (6, 7):
                l[2] = 'M' if y == 6 else 'L'
        elif y <= 13:
            l[0] = 'G'
            l[1] = 'B' if y <= 12 else 'H'
        else:
            l[0] = 'G'
            l[1] = 'H' if y == 14 else 'G'
        # 오른끝 x=13 모서리 마감 + 2px 입체 단차 베벨(x=14,15)
        if y <= 5:
            if y in (1, 2, 3):
                r[13] = '3' if y < 3 else '2'
            r[14] = '1' if y in (0, 5) else '2'
            r[15] = '1'
        elif y <= 9:
            if y in (6, 7, 8):
                r[13] = 'J' if y == 6 else 'I' if y == 7 else 'H'
            r[14] = 'H' if y <= 7 else 'B'
            r[15] = 'B' if y <= 7 else 'G'
        elif y <= 13:
            r[14] = 'B' if y <= 12 else 'H'
            r[15] = 'G'
        else:
            r[14] = 'H' if y == 14 else 'G'
            r[15] = 'G'
        rows.append(''.join(l + m + r))
    return dot.grid(rows, leg), {}
# <<< cand_band_trim_A

# >>> cand_band_trim_B
def cand_band_trim_B():
    # 층 띠 — 쇠 그늘 · 돌 코니스 · 마름돌 프리즈(흰 세로 테두리 제거, 바깥 2px 은은한 음영으로 인셋 석벽과 정렬)
    rows = [
        'jjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjj',
        'jkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkj',
        'vwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwvu',
        'uvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvuu',
        'tuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuut',
        '346555555552655555526555555265555552655555555432',
        '235444l4444254444442544l44425444444254444l444322',
        '23544jkj44425444444254jkj442544444425444jkj44322',
        '235444k4444254444442544k44425444444254444k444322',
        '235444k4444254444442544k44425444444254444k444322',
        '235444444442544444425444444254444442544444444322',
        '233333333332333333323333333233333332333333333322',
        'uvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvuu',
        'vwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwvu',
        'tuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuut',
        '222222222222222222222222222222222222222222222221',
    ]
    leg = dot.legend('fantasy-kingdom', **{'1': ('ashlar', 1), '2': ('ashlar', 2), '3': ('ashlar', 3), '4': ('ashlar', 4), '5': ('ashlar', 5), '6': ('ashlar', 6), 'j': ('iron', 1), 'k': ('iron', 2), 'l': ('iron', 3), 't': ('stone', 1), 'u': ('stone', 2), 'v': ('stone', 3), 'w': ('stone', 4)})
    return dot.grid(rows, leg), {}
# <<< cand_band_trim_B

# >>> cand_band_trim_C
def cand_band_trim_C():
    """줄 C 너와 통나무 — 다듬은 통나무 층보 + 규칙적인 나무 까치발(장선 머리) · 양끝 2px 어두운 마감."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0),
        'B': ('wood', 1), 'C': ('wood', 2), 'D': ('wood', 3), 'E': ('wood', 4), 'F': ('wood', 5), 'G': ('wood', 6),
    })

    def cell(x, y):
        k = x % 8
        if y == 0:
            return 'B'
        if y == 1:
            return 'C'
        if y == 2:
            return 'E' if x % 16 == 7 else 'F'
        if y == 3:
            return 'E'
        if y == 4:
            return 'G' if x % 16 in (2, 3) else ('E' if x % 8 == 7 else 'F')
        if y == 5:
            return 'E'
        if y == 6:
            return 'D'
        if y == 7:
            return 'B'
        if 8 <= y <= 11:
            ry = y - 8
            if k == 2:
                return ('F', 'E', 'E', 'D')[ry]
            if k == 3:
                return ('E', 'E', 'D', 'D')[ry]
            if k == 4:
                return ('C', 'C', 'C', 'B')[ry]
            if k == 5:
                return '0' if ry < 3 else 'B'
            return '0' if ry == 0 else ('B' if ry < 3 else 'C')
        if y == 12:
            return 'C' if k in (2, 3) else 'B'
        if y == 13:
            return 'D'
        if y == 14:
            return 'C'
        return 'B'

    rows = []
    for y in range(16):
        l = [cell(x, y) for x in range(16)]
        m = [cell(x, y) for x in range(16)]
        r = [cell(x, y) for x in range(16)]
        # Outer 2px dark shading on l (x=0..1) and r (x=14..15) so beam visually aligns with inset=2 walls
        l[0], l[1] = '0', 'B'
        if 2 <= y <= 6:
            l[2] = 'F' if y <= 4 else 'E'
        elif 13 <= y <= 14:
            l[2] = 'E' if y == 13 else 'D'
        if 2 <= y <= 6:
            r[13] = 'C' if y <= 5 else 'B'
        elif 13 <= y <= 14:
            r[13] = 'C' if y == 13 else 'B'
        r[14], r[15] = 'B', '0'
        rows.append(''.join(l + m + r))
    return dot.grid(rows, leg), {}
# <<< cand_band_trim_C

# >>> cand_extra_chimney_A
def cand_extra_chimney_A():
    # 고대비 따뜻한 마름돌/모르타르 엇갈림 조적 굴뚝 + 짙은 실루엣 윤곽 + 하단 지붕 물받이(flashing) 칼라
    leg = dot.legend('fantasy-kingdom', **{
        'A': ('stone', 0), 'B': ('stone', 1), 'C': ('stone', 2),
        'D': ('stone', 3), 'E': ('stone', 4), 'F': ('stone', 5),
        'G': ('ashlar', 0), 'H': ('ashlar', 1), 'I': ('ashlar', 2),
        'J': ('ashlar', 3), 'K': ('ashlar', 4), 'L': ('ashlar', 5), 'M': ('ashlar', 6),
        'p': ('plaster', 0), 'q': ('plaster', 1), 'r': ('plaster', 2),
    })
    rows = [
        '................',
        '................',
        '..EFFFFFFFFFED..',
        '..FMBGGGGGGLED..',
        '..FLGGGGGGGGDC..',
        '..FEEEEEEEEEDC..',
        '..IDDDDDDDDDCB..',
        '...IHHHHHHHHG...',
        '...IrqqLIrJJG...',
        '...IqppKIKJIG...',
        '...IHHHHHHHHG...',
        '...IqrIrqKIJG...',
        '...IpqIqpJIIG...',
        '...IHHHHHHHHG...',
        '...IrqqLIrJJG...',
        '...IqppKIKJIG...',
        '...IHHHHHHHHG...',
        '...IqrIrqKIJG...',
        '...IpqIqpJIIG...',
        '...IHHHHHHHHG...',
        '...IrqqLIrJJG...',
        '...IqppKIKJIG...',
        '...IHHHHHHHHG...',
        '...IqrIrqKIJG...',
        '...IpqIqpJIIG...',
        '...IHHHHHHHHG...',
        '..CIDDDDDDCBBG..',
        '..BGGGGGGGGGGA..',
        '................',
        '................',
        '................',
        '................',
    ]
    return dot.grid(rows, leg), {}
# <<< cand_extra_chimney_A

# >>> cand_extra_chimney_B
def cand_extra_chimney_B():
    # 마름돌 굴뚝 — 갓돌 윗면·연기 구멍, 쇠 띠, 밑동 짙은 청석·쇠 물받이 칼라
    rows = [
        '...vwwwwwwwv....',
        '..wxxxxxxxxwv...',
        '..xwiiiiiijwu...',
        '..xwiiiiiijwu...',
        '..xxwwwwwwwvu...',
        '..wwwwwwwwvvu...',
        '...uuuuuuuut....',
        '...6556553222...',
        '...6556553221...',
        '...6556553221...',
        '...3333333221...',
        '...6553554221...',
        '...6553554221...',
        '...6553554221...',
        '...3333333221...',
        '...6556553221...',
        '...lkkkkkkjjj...',
        '...2223222111...',
        '...6556553221...',
        '...3333333221...',
        '...6553554221...',
        '...6553554221...',
        '...3333333221...',
        '...6556553221...',
        '...6556553221...',
        '...6556553221...',
        '...3332222111...',
        '..llkkkkkkjjjj..',
        '..kjjkkkkjjjDD..',
        '..BCCCCDCCCDDD..',
        '..DCCCDCCCDDDD..',
        '...DDDDDDDDDD...',
    ]
    leg = dot.legend('fantasy-kingdom', **{'1': ('ashlar', 1), '2': ('ashlar', 2), '3': ('ashlar', 3), '4': ('ashlar', 4), '5': ('ashlar', 5), '6': ('ashlar', 6), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0), 'i': ('iron', 0), 'j': ('iron', 1), 'k': ('iron', 2), 'l': ('iron', 3), 't': ('stone', 1), 'u': ('stone', 2), 'v': ('stone', 3), 'w': ('stone', 4), 'x': ('stone', 5)})
    return dot.grid(rows, leg), {}
# <<< cand_extra_chimney_B

# >>> cand_extra_chimney_C
def cand_extra_chimney_C():
    """줄 C 너와 통나무 — 또렷한 1px 암갈·차콜 외곽 윤곽 + 따뜻한 회갈색 강돌 조적 + 테이퍼 너와 물받이 칼라."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        'a': ('stone', 0), 'b': ('stone', 1), 'c': ('stone', 2), 'd': ('stone', 3),
        'z': ('ashlar', 0), 'h': ('ashlar', 2), 'n': ('ashlar', 3),
        'm': ('cobble', 4),
        'p': ('plaster', 0), 'q': ('plaster', 1),
    })
    rows = [
        '................',
        '...hhhhhhhhba...',
        '..hqpddddddnha..',
        '..hqp00000bmha..',
        '..hpn00000bhca..',
        '..hqqppddnnmha..',
        '..bhccccccbbaz..',
        '...bbbbbbbbaz...',
        '...hqpnbnmhbz...',
        '...hpddnbmhcz...',
        '...hdnhbhcbaz...',
        '...bbbhbbbbaz...',
        '...hqdbpnmhbz...',
        '...hpdhdnmhcz...',
        '...hpnbdnhcbz...',
        '...hnhbhccbaz...',
        '...bbbbhbbbaz...',
        '...hpdnbnmhbz...',
        '...hqpddbmhcz...',
        '...hdnhbhcbaz...',
        '...bbhbbbbbaz...',
        '...hqdbpnmhbz...',
        '...hpnbdnhcbz...',
        '...hnhbhccbaz...',
        '...bbbhbbbbaz...',
        '...hqpnbnmhbz...',
        '...hpddnbmhcz...',
        '..2bdnhbbcba10..',
        '..122110000000..',
        '...1211000000...',
        '....11000000....',
        '................',
    ]
    return dot.grid(rows, leg), {}
# <<< cand_extra_chimney_C

# >>> cand_roof_hip_A
def cand_roof_hip_A():
    # 45도 정투영 모임지붕 — l(x=31,y=0 → x=0,y=31) · r(x=0,y=0 → x=31,y=31), 서쪽 양지 기와면 · 동쪽 음지 기와면
    leg = dot.legend('fantasy-kingdom', a=('roof', 0), b=('roof', 1), c=('roof', 2), d=('roof', 3), e=('roof', 4))
    H = 48

    def slope(gx, y):
        if y == 0:
            return 'b'
        if y == 1:
            return 'e' if gx % 4 == 1 else 'd'
        if y == 2:
            return 'b' if gx % 4 == 0 else 'c'
        if y == 3:
            return 'a'
        if y == 44:
            return 'c' if gx % 4 < 2 else 'b'
        if y == 45:
            return 'a' if gx % 4 == 3 else 'b'
        if y >= 46:
            return 'a'
        ci, rr = (y - 4) // 4, (y - 4) % 4
        xs = gx + 2 * (ci % 2)
        xx = xs % 4
        if rr == 3:
            lvl = 'g' if xx in (3, 0) else 'l'
        elif rr == 0:
            lvl = 'h' if xs % 8 == 0 else 'm' if xx < 3 else 'l'
        elif rr == 1:
            lvl = 'm' if xx < 3 else 'l'
        else:
            lvl = 'm' if xx < 2 else 'l'
        tone = ({'h': 'd', 'm': 'c', 'l': 'b', 'g': 'a'},
                {'h': 'c', 'm': 'c', 'l': 'b', 'g': 'a'},
                {'h': 'c', 'm': 'b', 'l': 'b', 'g': 'a'})[0 if ci < 3 else 1 if ci < 7 else 2]
        return tone[lvl]

    def west_tile(gx, y):
        ci, rr = (y - 4) // 4, (y - 4) % 4
        xs = gx + 2 * (ci % 2)
        u = xs % 4
        if rr == 3:
            return 'b' if u != 3 else 'a'
        if rr == 0:
            return 'c' if u == 3 else 'd'
        if rr == 1:
            return 'd' if u < 2 else 'c'
        return 'd' if (u == 0 and ci < 6) else 'c'

    def east_tile(gx, y):
        ci, rr = (y - 4) // 4, (y - 4) % 4
        xs = gx + 2 * (ci % 2)
        u = xs % 4
        if rr == 3:
            return 'a'
        if rr == 0:
            return 'c' if (ci < 5 and u in (1, 2)) else 'b'
        if rr == 1:
            return 'a' if u == 0 else 'b'
        return 'a' if u in (0, 3) else 'b'

    def end(xm, gx, y, dark):
        s = 31 - y if y < 32 else 0
        if xm < s:
            return '.'
        if y == 0:
            return 'b'
        if y == 1:
            if xm == s:
                return 'a' if dark else 'b'
            return 'c' if dark else 'd'
        if y >= 44:
            if xm == 0:
                return 'a'
            if xm == 1 and not dark and y == 44:
                return 'c'
            return slope(gx, y)
        h = 30 - (y - 2) * 29 // 41
        if xm > h:
            return slope(gx, y)
        if xm == s:
            return 'a' if (dark or y >= 31) else 'b'
        if xm == h:
            return 'a' if (dark or (y - 4) % 4 == 3) else 'b'
        if y < 4:
            return ('b' if y == 2 else 'a') if dark else ('d' if y == 2 else 'c')
        if not dark and xm == h - 1 and xm > s:
            return 'c' if (y - 4) % 4 == 3 else 'd'
        if not dark and xm == s + 1 and y < 31:
            return 'b' if (y - 4) % 4 == 3 else 'd'
        return east_tile(gx, y) if dark else west_tile(gx, y)

    rows = []
    for y in range(H):
        row = [end(x, x, y, False) for x in range(32)]
        row += [slope(32 + x, y) for x in range(16)]
        row += [end(31 - x, 48 + x, y, True) for x in range(32)]
        rows.append(''.join(row))
    return dot.grid(rows, leg), {}
# <<< cand_roof_hip_A

# >>> cand_roof_hip_B
def cand_roof_hip_B():
    # 청석 모임지붕 — 양끝 45도 모임 베벨((31,0)→(0,31) / (0,0)→(31,31)), 서쪽 밝은 청석 면 · 동쪽 짙은 남보라 청석 면
    rows = [
        '...............................BBBCBBBCBBBCBBBCBB...............................',
        '..............................DAAAAAAAAAAAAAAAAAAD..............................',
        '.............................DCBBBCBBBBBBBCBBBBBBDD.............................',
        '............................DBCBBBCBBBBBBBCBBBBBBDCD............................',
        '...........................DBCBBBBCBBBBBBBCBBBBBBBDDD...........................',
        '..........................DCCCCCCCCCCCCCCCCCCCCCCCCDDD..........................',
        '.........................DBBCBCBBBBBBBCBBBBBBBCBBBBDCCD.........................',
        '........................DBBCBBCBBBBBBBCBBBBBBBCBBBBBDCCD........................',
        '.......................DBBCBBBCBBBBBBBCBBBBBBBCBBBBBBDCDD.......................',
        '......................DCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCDDDDD......................',
        '.....................DBBBCCBBBBBBBCBBBBBBBCBBBBBBBCBBBDCCCD.....................',
        '....................DBBBCBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBDCCCD....................',
        '...................DBBBBCBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBDCCCDD...................',
        '..................DCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCDDDDDD..................',
        '.................DBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBDCCCCD.................',
        '................DBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBDCCCCCD................',
        '...............DBBBBBCCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBDCCCCDD...............',
        '..............DCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCDDDDDDDD..............',
        '.............DBBBBBBCBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCDCCCCCCD.............',
        '............DBBBBBBCBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBDCCCCCCD............',
        '...........DBBBBBBBCBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBDCCCCCCDD...........',
        '..........DCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCDDDDDDDDD..........',
        '.........DBBBBBCBCBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBDDCCCCCCD.........',
        '........DBBBBBBCBCBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBDDCCCCCCCD........',
        '.......DBBBBBBBBCBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCDCCCCCCCDD.......',
        '......DCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCDDDDDDDDDD......',
        '.....DBBBBBCBBBCBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBDCCDCCCCCCD.....',
        '....DBBBBBBCBBCBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBDCDCCCCCCCD....',
        '...DBBBBBBBCBCBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBDDCCCCCCCDD...',
        '..DCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCDDDDDDDDDDDD..',
        '.DBBBBBCBBBBCBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBBBBCBBBBDCCCDCCCCCCD.',
        'DBBBBBBCBBBBCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCDCCCDCCCCCCCD',
        'DBBBBBBCBBBCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCDCCDCCCCCCCD',
        'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD',
        'DBBCBBBBBBDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCDCDCCCDCCCD',
        'DBBCBBBBBDDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCDDCCCDCCCD',
        'DCCCCCCCDCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCDDDDDDDDD',
        'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD',
        'DCCCCCCDCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCDCCDCCCD',
        'DCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCDCDCCCD',
        'DCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCDDDDDDD',
        'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD',
        'DCCDDCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDDCCCD',
        'DCCDDCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDDCCCD',
        'DCCDCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCCCCCCCDCDDDD',
        'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD',
        'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD',
        'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD',
    ]
    leg = dot.legend('fantasy-kingdom', **{'A': ('slate', 3), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0)})
    return dot.grid(rows, leg), {}
# <<< cand_roof_hip_B

# >>> cand_roof_hip_C
def cand_roof_hip_C():
    """줄 C 너와 통나무 — 45도 모임지붕(l: (31,0)->(0,31), r: (0,0)->(31,31)) · 서쪽 햇빛 모임면 보존."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        '4': ('shingle', 4), '5': ('shingle', 5), '6': ('shingle', 6),
    })

    def south_slope(x, y):
        if y == 0:
            return '2' if x % 8 in (2, 3) else '1'
        if y == 1:
            return '6' if x % 8 in (2, 3) else '5'
        if y == 2:
            return '2' if x % 4 == 0 else '3'
        if y == 3:
            return '0' if x % 4 == 0 else '1'
        if y == 44:
            return '1' if x % 4 == 0 else '2'
        if y in (45, 46):
            return '0' if (y == 46 and x % 4 == 0) else '1'
        if y == 47:
            return '0'
        # 4-row wooden shingle courses across y=4..43; butt shadow at rr==0 (y=4,8,12,...,32,...,40)
        ci, rr = (y - 4) // 4, (y - 4) % 4
        xs = x + 3 * (ci % 2)
        u = xs % 5
        upper = ci <= 6  # y=4..31 warmer sky-facing shingle courses; y=32 butt line gives crisp F contrast
        if rr == 0:
            return '0' if u in (0, 1) else '1'
        if rr == 1:
            return ('2' if u == 0 else '3') if upper else ('1' if u == 0 else '2')
        if rr == 2:
            return ('2' if u == 0 else ('4' if u in (1, 2) else '3')) if upper else ('2' if u == 0 else '3')
        return ('3' if u == 0 else ('4' if u in (2, 3) else '3')) if upper else ('2' if u in (0, 4) else '3')

    def west_lit(x, y):
        if y >= 44:
            return '2' if y == 44 else ('1' if y in (45, 46) else '0')
        ci, rr = (y - 4) // 4, (y - 4) % 4
        xs = x + 3 * (ci % 2)
        u = xs % 5
        if rr == 0:
            return '1' if u == 0 else '2'
        if rr == 1:
            return '3' if u == 0 else '4'
        if rr == 2:
            return '3' if u == 0 else ('5' if u in (1, 2) else '4')
        return '4' if u == 0 else ('5' if u in (2, 3) else '4')

    def east_shade(rx, y):
        if y >= 44:
            return '1' if y == 44 else '0'
        ci, rr = (y - 4) // 4, (y - 4) % 4
        xs = rx + 2 * (ci % 2)
        u = xs % 5
        upper = ci <= 6
        if rr == 0:
            return '0'
        if rr == 1:
            return ('1' if u == 0 else '2') if upper else '1'
        if rr == 2:
            return ('2' if u in (0, 3) else '3') if upper else ('1' if u == 0 else '2')
        return ('2' if u == 0 else '3') if upper else ('1' if u in (0, 3) else '2')

    rows = []
    for y in range(48):
        # 1) Left 32x48 piece l: 45-degree bevel from (x=31, y=0) to (x=0, y=31); y=0..15 transparent on x=0..15
        s_l = max(0, 31 - y)
        h_l = round(31 * (46 - y) / 46) if y <= 46 else 0
        l_row = []
        for x in range(32):
            if x < s_l:
                l_row.append('.')
            elif y == 0:
                l_row.append('1')
            elif y == 47:
                l_row.append('0')
            elif x == s_l and y <= 31:
                l_row.append('1')
            elif x == 0 and y > 31:
                l_row.append('1' if y < 46 else '0')
            elif x == s_l + 1 and y <= 30 and s_l + 1 < h_l:
                l_row.append('2' if (y - 4) % 4 == 0 else '3')
            elif y <= 45 and x == h_l:
                l_row.append('0' if (y - 4) % 4 == 0 else '1')
            elif y <= 45 and x == h_l - 1 and x > s_l:
                l_row.append('3' if (y - 4) % 4 == 0 else '5')
            elif x < h_l:
                l_row.append(west_lit(x, y))
            else:
                l_row.append(south_slope(x, y))

        # 2) Middle 16x48 tileable piece m
        m_row = [south_slope(32 + x, y) for x in range(16)]

        # 3) Right 32x48 piece r: 45-degree bevel from (rx=0, y=0) to (rx=31, y=31); y=0..15 transparent on rx=16..31
        s_r = min(31, y)
        h_r = 31 - h_l
        r_row = []
        for rx in range(32):
            if rx > s_r:
                r_row.append('.')
            elif y == 0:
                r_row.append('1')
            elif y == 47:
                r_row.append('0')
            elif rx == s_r and y <= 31:
                r_row.append('0')
            elif rx == 31 and y > 31:
                r_row.append('0')
            elif rx == s_r - 1 and y <= 30 and s_r - 1 > h_r:
                r_row.append('1')
            elif y <= 45 and rx == h_r:
                r_row.append('0')
            elif y <= 45 and rx == h_r + 1 and rx < s_r:
                r_row.append('1' if (y - 4) % 4 == 0 else '2')
            elif rx < h_r:
                r_row.append(south_slope(48 + rx, y))
            else:
                r_row.append(east_shade(rx, y))

        rows.append(''.join(l_row + m_row + r_row))
    return dot.grid(rows, leg), {}
# <<< cand_roof_hip_C

# >>> cand_wall_stone_A
def cand_wall_stone_A():
    # 전폭 16px 100% 불투명 마름돌 벽 — 상단 2px 처마 그늘, l(x=0..4)·r(x=10..15) 장단 엇갈림 모서리 귀틀돌(quoin), 하단 돌 기초
    leg = dot.legend('fantasy-kingdom', **{
        'G': ('ashlar', 0), 'H': ('ashlar', 1), 'I': ('ashlar', 2),
        'J': ('ashlar', 3), 'K': ('ashlar', 4), 'L': ('ashlar', 5), 'M': ('ashlar', 6),
        '1': ('timber', 1), '2': ('timber', 2), '4': ('timber', 4), '5': ('timber', 5),
        'z': ('slate', 0), 'w': ('slate', 1), 'x': ('slate', 2), 'y': ('slate', 3),
        'i': ('iron', 1), 'j': ('iron', 3),
    })
    courses = [(2, 6), (8, 7), (15, 7), (22, 7)]

    def course_at(y):
        for ci, (y0, h) in enumerate(courses):
            if y0 <= y < y0 + h:
                return ci, y - y0, h
        return -1, 0, 1

    def stone(x, y):
        if y == 0:
            return 'G'
        if y == 1:
            return 'G' if x % 8 == 7 else 'H'
        if y == 29:
            return 'H' if x % 16 in (5, 13) else 'I'
        if y == 30:
            return 'H'
        if y == 31:
            return 'G'
        ci, rr, h = course_at(y)
        if ci >= 0:
            bx = (x + 2 + 4 * (ci % 2)) % 8
            if rr == h - 1 or bx == 7:
                return 'H'
            if rr == 0 or bx == 0:
                lvl = 2
            elif rr == h - 2 or bx == 6:
                lvl = 0
            else:
                lvl = 1
            if lvl == 1 and bx == 2 and rr == 2:
                lvl = 2
            return 'IJL'[lvl] if ci else 'HIJ'[lvl]
        return 'H'

    def piece(kind):
        out = []
        for y in range(32):
            g = [stone(x, y) for x in range(16)]

            if kind == 'w':
                if y == 5:
                    g[3:13] = ['M'] * 10
                elif y == 6:
                    g[3:13] = ['K'] * 10
                elif 7 <= y <= 20:
                    g[3], g[12] = 'L', 'I'
                    for x in range(4, 12):
                        if y == 7 or x == 4:
                            g[x] = 'z'
                        elif x == 8 or y == 13:
                            g[x] = 'H'
                        else:
                            g[x] = 'w'
                    if y in (9, 10):
                        g[6] = 'y' if y == 9 else 'x'
                    if y == 9:
                        g[7] = 'x'
                    if y == 15:
                        g[6] = 'x'
                elif y == 21:
                    g[3:13] = ['M'] * 10
                elif y == 22:
                    g[3:13] = ['H'] * 10

            if kind == 'd' and y >= 2:
                if y == 2:
                    g[2:14] = ['M'] * 12
                elif y == 3:
                    g[2:14] = ['K'] * 12
                else:
                    g[2], g[13] = 'L', 'I'
                    for x in range(3, 13):
                        if y == 4:
                            g[x] = '1'
                        elif x in (6, 9):
                            g[x] = '2'
                        elif y == 31:
                            g[x] = '2'
                        else:
                            g[x] = '5' if x in (3, 7, 10) else '4'
                    if y in (8, 25):
                        g[3:7] = ['i'] * 4
                    if y in (17, 18):
                        g[11] = 'j'

            # 왼끝 장단 모서리 귀틀돌(quoin, 짝수 켜 6px x=0..5 · 홀수 켜 4px x=0..3, 100% 불투명)
            if kind == 'l':
                if y in (0, 31):
                    g[0] = 'G'
                elif y in (1, 30):
                    g[0], g[1] = 'G', 'H'
                elif y == 29:
                    g[0], g[1], g[2] = 'H', 'K', 'I'
                else:
                    ci, rr, h = course_at(y)
                    if rr == h - 1:
                        g[0] = 'G'
                        for x in range(1, 6):
                            g[x] = 'H'
                    else:
                        qw = 6 if ci % 2 == 0 else 4
                        hi = 'L' if ci == 0 else 'M'
                        face = 'J' if ci == 0 else 'L' if rr == 0 else 'K'
                        shade = 'H' if ci == 0 else 'I'
                        g[0] = 'H'
                        g[1] = hi if rr < h - 2 else face
                        for x in range(2, qw - 1):
                            g[x] = face if rr < h - 2 else shade
                        g[qw - 1] = shade
                        g[qw] = 'H'
                        # 귀틀돌 바로 오른편 돌 왼쪽 베벨 보정(짝수 켜 x=7..12, 홀수 켜 x=5..8)
                        nx = qw + 1
                        g[nx] = ('K' if ci == 0 else 'L') if rr < h - 2 else ('I' if ci == 0 else 'J')

            # 오른끝 장단 모서리 귀틀돌(quoin, 짝수 켜 4px x=12..15 · 홀수 켜 6px x=10..15, 100% 불투명)
            if kind == 'r':
                if y in (0, 31):
                    g[15] = 'G'
                elif y in (1, 30):
                    g[14], g[15] = 'H', 'G'
                elif y == 29:
                    g[13], g[14], g[15] = 'I', 'H', 'G'
                else:
                    ci, rr, h = course_at(y)
                    if rr == h - 1:
                        for x in range(10, 15):
                            g[x] = 'H'
                        g[15] = 'G'
                    else:
                        qs = 12 if ci % 2 == 0 else 10
                        hi = 'K' if ci == 0 else 'L'
                        face = 'I' if ci == 0 else 'K' if rr == 0 else 'J'
                        g[qs - 1] = 'H'
                        if ci % 2 == 0:
                            # x=6..10(줄눈 x=5..11 사이 5px 온전한 돌) 마감
                            g[10] = 'H' if ci == 0 else 'I'
                            if rr < h - 2:
                                g[9] = 'I' if ci == 0 else 'J'
                        g[qs] = hi if rr < h - 2 else face
                        for x in range(qs + 1, 14):
                            g[x] = face if rr < h - 2 else 'I'
                        g[14] = 'H'
                        g[15] = 'G'

            out.append(g)
        return out

    parts = [piece(k) for k in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(sum((p[y] for p in parts), [])) for y in range(32)]
    return dot.grid(rows, leg), {}
# <<< cand_wall_stone_A

# >>> cand_wall_stone_B
def cand_wall_stone_B():
    # 마름돌 석벽 — 전 조각 16px 100% 불투명(초록 틈 제거), 상단 2px 청석·그늘 처마 홈, 바깥 1px 진한 귀틀돌 테 + 교차 모서리 귀틀돌
    rows = [
        'DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD',
        '0j1jjjjjjj1jjjjjjj1jjjjjjj1jjjjjjj1jjjjjjj1jjjjjjj1jjjjjjj1jjjjjjj1jjjjjjj1jjjj0',
        '1666666266366666663666666636666666366666663666666636wwwwwwww66666636666626555531',
        '166655425536555555365555553655555536555555365555553wwmmmmmmvv5555536555525444431',
        '16555542553555555535555555355555553555555535555555wwmmmmmmmmvv555535555525444431',
        '16555542553555555535555555355555553555555535555555wmnnoonnoonv555535555525444431',
        '16444432443444444434444444344444443444444434444444wmzoozyoozyv444434444423333321',
        '02222222333333333333333333333333333333333333333333wmzoozyoozyv333333333322222220',
        '16666236666666366666663666666636666666wwww66663666wmzoozyoozyv366666663666265531',
        '1666423655555536555555365555553655555wDDDDv5553655wmzoozyoozyv365555553655254431',
        '165542355555553555555535555555355555wDDCCCDv553555wjlkkjlkkjjv355555553555254431',
        '165542355555553555555535555555355555wDCBBCCv553555wmzoozyoozyv355555553555254431',
        '164432344444443444444434444444344444wDCCjCCv443444wmzoozyoozyv344444443444233321',
        '022222333333333333333333333333333333wDCCjCCv333333wmzoozyoozyv333333333333222220',
        '166666626636666666366666663666666636wDjjjjjv666666wmzoozyoozyv666636666626555531',
        '166655425536555555365555553655555536wDCCjCCv555555wmzoozyoozyv555536555525444431',
        '165555425535555555355555553555555535wDCBjCCv555555wmzoozyoozyv555535555525444431',
        '165555425535555555355555553555555535wDCCjCCv555555wmzoozyolzyv555535555525444431',
        '164444324434444444344444443444444434wDCCjCCv444444wmzoozyokzyv444434444423333321',
        '022222223333333333333333333333333333wDDDDDDv333333wmzoozyoozyv333333333322222220',
        '16666236666666366666663666666636666xxxxxxxxxx63666wmzoozyoozyv366666663666265531',
        '16664236555555365555553655555536555uuuuuuuuuu53655wmzoozyoozyv365555553655254431',
        '16554235555555355555553555555535555555355555553555wmzoozyoozyv355555553555254431',
        '16554235555555355555553555555535555555355555553555wjlkkjlkkjjv355555553555254431',
        '16443234444444344444443444444434444444344444443444wmzoozyoozyv344444443444233321',
        '02222233333333333333333333333333333333333333333333wmzoozyoozyv333333333333222220',
        '16666662663666666636666666366666663666666636666666wmzoozyoozyv666636666626555531',
        '16444432443444444434444444344444443444444434444444wmzoozyoozyv444434444423333321',
        '02222222333333333333333333333333333333333333333333wmnnnnnnnnnv333333333322222220',
        '1wwwwwvuvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvuvvvvvvvvvvuvvvvvu1',
        '0uuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuu0',
        '0tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt0',
    ]
    leg = dot.legend('fantasy-kingdom', **{'0': ('ashlar', 0), '1': ('ashlar', 1), '2': ('ashlar', 2), '3': ('ashlar', 3), '4': ('ashlar', 4), '5': ('ashlar', 5), '6': ('ashlar', 6), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0), 'j': ('iron', 1), 'k': ('iron', 2), 'l': ('iron', 3), 'm': ('wood', 1), 'n': ('wood', 2), 'o': ('wood', 3), 't': ('stone', 1), 'u': ('stone', 2), 'v': ('stone', 3), 'w': ('stone', 4), 'x': ('stone', 5), 'y': ('wood', 4), 'z': ('wood', 5)})
    return dot.grid(rows, leg), {}
# <<< cand_wall_stone_B

# >>> cand_wall_stone_C
def cand_wall_stone_C():
    """줄 C 너와 통나무 — 16px 전폭 불투명 막돌 벽 · 모서리 귀틀돌(quoin) · 처마 그늘 · 목조 창 · 판문."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0),
        'B': ('wood', 1), 'C': ('wood', 2), 'D': ('wood', 3), 'E': ('wood', 4), 'F': ('wood', 5), 'G': ('wood', 6),
        'a': ('stone', 0), 'b': ('stone', 1), 'c': ('stone', 2), 'd': ('stone', 3), 'e': ('stone', 4),
        'x': ('iron', 1), 'y': ('iron', 2), 'z': ('iron', 3),
        'p': ('slate', 0), 'q': ('slate', 1), 'r': ('slate', 2),
    })

    # 16px staggered rustic fieldstone courses (vertical joints inside tile at x=4,12 and x=8, seamless x=15->0!)
    m_rows = [
        'aaaaaaaaaaaaaaaa',
        'bbbbabbbbbbbabbb',
        'dddcbceeddddbcee',
        'dddcbbdddddcbbdd',
        'dcccbbddddccbbdd',
        'ccbbaaccccbbaacc',
        'bbbaaabbbbbbaaab',
        'dddbceedddcbbeed',
        'dddcbbddddcbbedd',
        'dcccbbdddcbbdddd',
        'ccbbaaccccbbaacc',
        'bbbaaabbbbbaaabb',
        'dddcbbeeddddbcee',
        'dddcbbdddddcbbdd',
        'dcccbbddddccbbdd',
        'ccbbaaccccbbaacc',
        'bbbaaabbbbbbaaab',
        'dddbceedddcbbeed',
        'dddcbbddddcbbedd',
        'ddccbbddddcbbddd',
        'ccbbaaccccbbaacc',
        'bbbaaabbbbbaaabb',
        'dddcbceeddddbcee',
        'dddcbbdddddcbbdd',
        'dcccbbddddccbbdd',
        'ccbbaaccccbbaacc',
        'bbbaaabbbbbbaaab',
        'dddbceedddcbbeed',
        'dddcbbddddcbbedd',
        'ccccbbaaccccbbaa',
        'bbbbabbbbbbbabbb',
        'aaaaaaaaaaaaaaaa',
    ]

    def piece(kind):
        out = []
        for y in range(32):
            g = list(m_rows[y])

            if kind == 'w':
                if y == 5:
                    g[2:14] = list('deeeeedddddc')
                elif y == 6:
                    g[2:14] = list('ddddddcccccc')
                elif y == 7:
                    g[2:14] = list('cBBBBBBBBBBb')
                elif 8 <= y <= 18:
                    g[2], g[3] = ('e' if (y - 2) % 5 in (0, 1) else 'd'), 'B'
                    g[12], g[13] = 'B', 'b'
                    for x in range(4, 12):
                        if x in (7, 8):
                            g[x] = 'E' if x == 7 else 'C'
                        elif y in (13, 14):
                            g[x] = 'E' if y == 13 else 'B'
                        elif y in (8, 15):
                            g[x] = 'p'
                        else:
                            g[x] = 'q'
                    if y in (9, 10, 16):
                        g[5], g[10] = 'r', 'r'
                elif y == 19:
                    g[2:14] = list('cBBBBBBBBBBb')
                elif y == 20:
                    g[2:14] = list('deeeeedddddc')
                elif y == 21:
                    g[2:14] = list('bbbbbbbbbbbb')

            elif kind == 'd':
                if y == 2:
                    g[2:14] = list('deeeeedddddc')
                elif y == 3:
                    g[2:14] = list('ddddddcccccc')
                elif y == 4:
                    g[2:14] = list('cBBBBBBBBBBb')
                elif y >= 5:
                    ry = (y - 2) % 5
                    g[2] = 'a' if y == 31 else ('b' if y == 30 or ry == 4 else ('e' if ry == 0 else 'd'))
                    g[13] = 'a' if y == 31 else ('b' if y == 30 or ry == 4 else 'c')
                    g[3], g[12] = ('a' if y == 31 else 'B'), ('a' if y == 31 else 'B')
                    for x in range(4, 12):
                        if y == 5:
                            g[x] = 'B'
                        elif y == 30:
                            g[x] = 'c'
                        elif y == 31:
                            g[x] = 'a'
                        elif x in (6, 9):
                            g[x] = 'C'
                        elif x in (4, 7, 10):
                            g[x] = 'F'
                        else:
                            g[x] = 'E'
                    if y in (9, 24):
                        g[4:9] = list('xyxyx')
                    if y == 17:
                        g[10], g[11] = 'z', 'y'
                    elif y == 18:
                        g[10], g[11] = 'x', 'x'

            elif kind == 'l':
                # Full-width rustic corner quoins alternating 6px (long) and 4px (short)
                if y == 0:
                    g[0:6] = list('aaaaaa')
                elif y == 1:
                    g[0:6] = list('abbbba')
                elif y == 30:
                    g[0:6] = list('abbbba')
                elif y == 31:
                    g[0:6] = list('aaaaaa')
                else:
                    ci = (y - 2) // 5
                    ry = (y - 2) % 5
                    if ci % 2 == 0:  # long quoin x=0..5
                        if ry == 0:
                            g[0:7] = list('aeeedda')
                        elif ry in (1, 2):
                            g[0:7] = list('aedddca')
                        elif ry == 3:
                            g[0:7] = list('adcccba')
                        else:
                            g[0:7] = list('abbbbba')
                    else:  # short quoin x=0..3
                        if ry == 0:
                            g[0:5] = list('aeeda')
                        elif ry in (1, 2):
                            g[0:5] = list('aedca')
                        elif ry == 3:
                            g[0:5] = list('adcba')
                        else:
                            g[0:5] = list('abbba')

            elif kind == 'r':
                # Full-width rustic corner quoins alternating 6px (x=10..15) and 4px (x=12..15)
                if y == 0:
                    g[10:16] = list('aaaaaa')
                elif y == 1:
                    g[10:16] = list('abbbba')
                elif y == 30:
                    g[10:16] = list('abbbba')
                elif y == 31:
                    g[10:16] = list('aaaaaa')
                else:
                    ci = (y - 2) // 5
                    ry = (y - 2) % 5
                    if ci % 2 == 0:  # long quoin x=10..15
                        if ry == 0:
                            g[9:16] = list('aeeddda')
                        elif ry in (1, 2):
                            g[9:16] = list('addccba')
                        elif ry == 3:
                            g[9:16] = list('acccbba')
                        else:
                            g[9:16] = list('abbbbba')
                    else:  # short quoin x=12..15
                        if ry == 0:
                            g[11:16] = list('aeeda')
                        elif ry in (1, 2):
                            g[11:16] = list('adcba')
                        elif ry == 3:
                            g[11:16] = list('acbba')
                        else:
                            g[11:16] = list('abbba')

            out.append(''.join(g))
        return out

    parts = [piece(k) for k in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(p[y] for p in parts) for y in range(32)]
    return dot.grid(rows, leg), {}
# <<< cand_wall_stone_C

# >>> cand_wall_timber_A
def cand_wall_timber_A():
    # 전폭 16px 100% 불투명 반목조 벽 — 상단 2px 처마 그늘, l(x=0..2)·r(x=13..15) 또렷한 모서리 기둥 마감, 중간 띠장·가새·하단 토대
    leg = dot.legend('fantasy-kingdom', **{
        'p': ('plaster', 0), 'q': ('plaster', 1), 'r': ('plaster', 2), 's': ('plaster', 3),
        '1': ('timber', 1), '2': ('timber', 2), '3': ('timber', 3),
        '4': ('timber', 4), '5': ('timber', 5),
        'z': ('slate', 0), 'w': ('slate', 1), 'x': ('slate', 2), 'y': ('slate', 3),
        'i': ('iron', 1), 'j': ('iron', 3),
    })

    def base(y):
        if y == 0:
            return '1'
        if y == 1:
            return '2'
        if y == 2:
            return 'p'
        if y == 3:
            return 'q'
        if y == 14:
            return '5'
        if y == 15:
            return '3'
        if y == 16:
            return 'r'
        if y == 29:
            return '4'
        if y == 30:
            return '2'
        if y == 31:
            return '1'
        return 's'

    def inner_post(g, x, y):
        if y == 0 or y == 31:
            g[x] = '1'
        elif y in (1, 2, 30):
            g[x] = '2'
        else:
            g[x] = '4'

    def piece(kind):
        out = []
        for y in range(32):
            g = [base(y) for _ in range(16)]
            plaster = 3 <= y <= 28 and y not in (14, 15)

            if kind == 'm' and 17 <= y <= 28:
                bx = 30 - y
                g[bx], g[bx + 1] = '4', '3'
                if bx + 2 <= 14:
                    g[bx + 2] = 'r'

            if kind == 'w':
                if y == 4:
                    g[2:14] = ['5'] * 12
                elif 5 <= y <= 18:
                    g[3], g[12] = '3', '3'
                    for x in range(4, 12):
                        if x in (7, 8) or y == 11:
                            g[x] = '3'
                        elif y == 5:
                            g[x] = 'z'
                        else:
                            g[x] = 'w'
                    if y in (6, 7, 12):
                        for x in (4, 9):
                            g[x] = 'y' if y == 6 else 'x'
                        if y == 6:
                            g[5], g[10] = 'x', 'x'
                elif y == 19:
                    g[2:14] = ['5'] * 12
                elif y == 20:
                    g[2:14] = ['2'] * 12
                elif y == 21:
                    g[3:13] = ['r'] * 10

            if kind == 'd' and y >= 2:
                if y == 2:
                    g[2:14] = ['5'] * 12
                elif y == 3:
                    g[2:14] = ['3'] * 12
                else:
                    g[2], g[13] = '4', '3'
                    for x in range(3, 13):
                        if y == 4:
                            g[x] = '1'
                        elif x in (6, 9):
                            g[x] = '2'
                        elif y == 31:
                            g[x] = '2'
                        else:
                            g[x] = '5' if x in (3, 7, 10) else '4'
                    if y in (8, 25):
                        g[3:7] = ['i'] * 4
                    if y in (17, 18):
                        g[11] = 'j'

            # 안쪽 맞닿음 기둥(x=0 / x=15)
            if kind != 'l':
                inner_post(g, 0, y)
                if plaster and g[1] == 's':
                    g[1] = 'r'
            if kind != 'r':
                inner_post(g, 15, y)

            # 왼끝 바깥 모서리 기둥(x=0..2, 100% 불투명)
            if kind == 'l':
                if y in (0, 31):
                    g[0], g[1], g[2] = '1', '1', '1'
                elif y in (1, 30):
                    g[0], g[1], g[2] = '1', '2', '2'
                elif y == 2:
                    g[0], g[1], g[2] = '2', '2', '2'
                elif y == 15:
                    g[0], g[1], g[2] = '1', '3', '2'
                elif y == 29:
                    g[0], g[1], g[2] = '2', '4', '3'
                else:
                    g[0], g[1], g[2] = '2', '5', '4'
                if plaster and g[3] == 's':
                    g[3] = 'r'

            # 오른끝 바깥 모서리 기둥(x=13..15, 100% 불투명)
            if kind == 'r':
                if y in (0, 31):
                    g[13], g[14], g[15] = '1', '1', '1'
                elif y in (1, 30):
                    g[13], g[14], g[15] = '2', '2', '1'
                elif y == 2:
                    g[13], g[14], g[15] = '2', '2', '2'
                elif y == 15:
                    g[13], g[14], g[15] = '3', '2', '1'
                elif y == 29:
                    g[13], g[14], g[15] = '4', '2', '2'
                else:
                    g[13], g[14], g[15] = '4', '3', '2'

            out.append(g)
        return out

    parts = [piece(k) for k in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(sum((p[y] for p in parts), [])) for y in range(32)]
    return dot.grid(rows, leg), {}
# <<< cand_wall_timber_A

# >>> cand_wall_timber_B
def cand_wall_timber_B():
    # 반목조 벽 — 회벽 + 기둥·중인방·버팀대, 처마 그늘, 아래 토대, 판문
    rows = [
        '..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF..',
        '..GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG..',
        '..HGrrrrrrrrrrrrrrrrrrrHGrrrrrrrHGrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGGGGGGGGGGGGPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGGGGGGGGGGPPPPPGmmmmmmmmmmFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGDDDDDDDDGPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGDCCCGCCCGPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGDCBCGCBCGPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGDCCCGCCCGPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGGGGGGGGGGPPPPPGjlkkjlkkjjFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGDCCCGCCCGPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGDCCCGCCCGPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPGDCCCGCCCGPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPHHHHHHHHHHPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGHHHHHHHHHHHHHHHHHHHHGHHHHHHHHHHFFFFFFFFFFHHHHHGmzyozyozyoFHHHHHHHHHHHHHHHF..',
        '..HGGGGGGGGGGGGGGGGGGGGHGGGGGGGGGGGGGGGGGGGGGGGGGGGmzyozyolyoFGGGGGGGGGGGGGGHF..',
        '..HGrrrrrrrrrrrrrrrrrrrHGrrrrrrrHGrrrrrrrrrrrrrrrrGmzyozyokyoFrrrrrrrrrrrrrrHF..',
        '..HGPPPPPPPPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPPPPPPPPPPPHF..',
        '..HGPPPPPPPPPGHPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPHGPPPPPPPPPHF..',
        '..HGPPPPPPPPGHPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPHGPPPPPPPPHF..',
        '..HGPPPPPPPGHPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPPHGPPPPPPPHF..',
        '..HGPPPPPPGHPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPPPHGPPPPPPHF..',
        '..HGPPPPPGHPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPPPPHGPPPPPHF..',
        '..HGPPPPGHPPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGjlkkjlkkjjFPPPPPPPPHGPPPPHF..',
        '..HGPPPGHPPPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPPPPPPHGPPPHF..',
        '..HGPPGHPPPPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPPPPPPPHGPPHF..',
        '..HGPGHPPPPPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPPPPPPPPHGPHF..',
        '..HGGHPPPPPPPPPPPPPPPPPHGPPPPPPPHGPPPPPPPPPPPPPPPPGmzyozyozyoFPPPPPPPPPPPPHGHF..',
        '..HHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHGmnnnnnnnnnFHHHHHHHHHHHHHHHH..',
        '..GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGmnnnnnnnnnFGGGGGGGGGGGGGGGG..',
        '..FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFGvvvvvvvvvvuFFFFFFFFFFFFFFFF..',
    ]
    leg = dot.legend('fantasy-kingdom', **{'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0), 'F': ('timber', 2), 'G': ('timber', 3), 'H': ('timber', 4), 'P': ('plaster', 3), 'j': ('iron', 1), 'k': ('iron', 2), 'l': ('iron', 3), 'm': ('wood', 1), 'n': ('wood', 2), 'o': ('wood', 3), 'r': ('plaster', 2), 'u': ('stone', 2), 'v': ('stone', 3), 'y': ('wood', 4), 'z': ('wood', 5)})
    return dot.grid(rows, leg), {}
# <<< cand_wall_timber_B

# >>> cand_wall_timber_C
def cand_wall_timber_C():
    """줄 C 너와 통나무 — 16px 전폭 불투명 통나무 벽 · 뚜렷한 세로 사개맞춤 모서리 기둥(l/r) · 처마 그늘 · 창 · 판문."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        '4': ('shingle', 4), '5': ('shingle', 5), '6': ('shingle', 6),
        'B': ('wood', 1), 'C': ('wood', 2), 'D': ('wood', 3), 'E': ('wood', 4), 'F': ('wood', 5), 'G': ('wood', 6),
        'x': ('iron', 1), 'y': ('iron', 2), 'z': ('iron', 3),
        'p': ('slate', 0), 'q': ('slate', 1), 'r': ('slate', 2),
    })

    # 16px horizontal round-log tile pattern (4-row log courses)
    m_rows = [
        'BBBBBBBBBBBBBBBB',
        'CCCCCCCCCCCCCCCC',
        'FFFFFFGGFFFFFFFF',
        'EEEEEDDEEEEEEDEE',
        'DDDDDDDDDDDDDDDD',
        'CCCCCCCCBBBBCCCC',
        'FFFFGGFFFFFFFFFF',
        'EEDEEEEEEEDDEEEE',
        'DDDDDDDDDDDDDDDD',
        'CCCCBBBBCCCCCCCC',
        'FFFFFFFFFFGGFFFF',
        'EEEEEDDEEEEEEDEE',
        'DDDDDDDDDDDDDDDD',
        'CCCCCCCCBBBBCCCC',
        'FFGGFFFFFFFFFFFF',
        'EEEEEEDEEEEEEEDD',
        'DDDDDDDDDDDDDDDD',
        'CCCCBBBBCCCCCCCC',
        'FFFFFFFFGGFFFFFF',
        'EDDEEEEEEDEEEEEE',
        'DDDDDDDDDDDDDDDD',
        'CCCCCCCCBBBBCCCC',
        'FFFFFFFFFFFFGGFF',
        'EEEEEDEEEEEEEDDE',
        'DDDDDDDDDDDDDDDD',
        'CCCCBBBBCCCCCCCC',
        'GGFFFFFFFFFFFFFF',
        'EEDDEEEEEEEDEEEE',
        'DDDDDDDDDDDDDDDD',
        'CCCCCCCCBBBBCCCC',
        'CCCCCCCCCCCCCCCC',
        'BBBBBBBBBBBBBBBB',
    ]

    def piece(kind):
        out = []
        for y in range(32):
            g = list(m_rows[y])

            if kind == 'w':
                if y == 6:
                    g[2:14] = list('GGGGGGGGGGGG')
                elif y == 7:
                    g[2:14] = list('FBBBBBBBBBBC')
                elif 8 <= y <= 18:
                    g[2], g[3] = 'F', 'B'
                    g[12], g[13] = 'B', 'C'
                    for x in range(4, 12):
                        if x in (7, 8):
                            g[x] = 'E' if x == 7 else 'C'
                        elif y in (13, 14):
                            g[x] = 'E' if y == 13 else 'B'
                        elif y in (8, 15):
                            g[x] = 'p'
                        else:
                            g[x] = 'q'
                    if y in (9, 10):
                        g[5], g[10] = 'r', 'r'
                    if y == 16:
                        g[5], g[10] = 'r', 'r'
                elif y == 19:
                    g[2:14] = list('FBBBBBBBBBBC')
                elif y == 20:
                    g[2:14] = list('GGGGFFFFEEEE')
                elif y == 21:
                    g[2:14] = list('BBBBBBBBBBBB')

            elif kind == 'd':
                if y == 2:
                    g[2:14] = list('GGGGFFFFEEEE')
                elif y == 3:
                    g[2:14] = list('BBBBBBBBBBBB')
                elif y >= 4:
                    g[2], g[13] = 'F', 'C'
                    g[3], g[12] = 'B', 'B'
                    for x in range(4, 12):
                        if y == 4:
                            g[x] = 'B'
                        elif y == 30:
                            g[x] = 'C'
                        elif y == 31:
                            g[x] = '0'
                        elif x in (6, 9):
                            g[x] = 'C'
                        elif x in (4, 7, 10):
                            g[x] = 'F'
                        else:
                            g[x] = 'E'
                    if y in (8, 24):
                        g[4:9] = list('xyxyx')
                    if y == 17:
                        g[10], g[11] = 'z', 'y'
                    elif y == 18:
                        g[10], g[11] = 'x', 'x'

            elif kind == 'l':
                # Crisp 16px-opaque vertical corner timber post + notched log-end join at x=0..4
                if y == 0:
                    g[0:6] = list('0BBB0B')
                elif y == 1:
                    g[0:6] = list('0CCB0C')
                elif y == 30:
                    g[0:6] = list('0DCB0C')
                elif y == 31:
                    g[0:6] = list('0BBB0B')
                else:
                    ry = (y - 2) % 8
                    if ry in (2, 3):  # interlocking pale wood log-tenon saddle notch
                        g[0:6] = list('0GFDB' + ('E' if ry == 2 else 'D'))
                    elif (y - 2) % 4 == 3:  # chink row
                        g[0:6] = list('0FEC0B')
                    else:  # continuous sunlit vertical corner post shaft
                        g[0:6] = list('0FECB' + ('F' if (y - 2) % 4 == 0 else 'D'))

            elif kind == 'r':
                # Crisp 16px-opaque vertical corner timber post + notched log-end join at x=10..15
                if y == 0:
                    g[10:16] = list('B0BBB0')
                elif y == 1:
                    g[10:16] = list('C0CCB0')
                elif y == 30:
                    g[10:16] = list('C0DCB0')
                elif y == 31:
                    g[10:16] = list('B0BBB0')
                else:
                    ry = (y - 2) % 8
                    if ry in (2, 3):
                        g[10:16] = list(('D' if ry == 2 else 'C') + 'BFDC0')
                    elif (y - 2) % 4 == 3:
                        g[10:16] = list('B0EDC0')
                    else:
                        g[10:16] = list(('D' if (y - 2) % 4 == 0 else 'C') + 'BEDC0')

            out.append(''.join(g))
        return out

    parts = [piece(k) for k in ('l', 'm', 'w', 'd', 'r')]
    rows = [''.join(p[y] for p in parts) for y in range(32)]
    return dot.grid(rows, leg), {}
# <<< cand_wall_timber_C

# >>> cand_gable_front_A
def cand_gable_front_A():
    # 남쪽을 보는 반목조 박공벽 — 박공널 2px, 크림 회벽, 마룻대공·버팀대·평보, 4칸은 환기창
    leg = dot.legend('fantasy-kingdom', **{'a': ('roof', 0), 'b': ('roof', 1), 'c': ('roof', 2), 'd': ('roof', 3),
                                           'p': ('plaster', 0), 'q': ('plaster', 1), 'r': ('plaster', 2),
                                           's': ('plaster', 3),
                                           '1': ('timber', 1), '2': ('timber', 2), '3': ('timber', 3),
                                           '4': ('timber', 4), '5': ('timber', 5),
                                           'w': ('slate', 1), 'x': ('slate', 2), 'y': ('slate', 3)})

    def lit(x, y):
        col, xx = (x + 2) // 4, (x + 2) % 4
        yy = (y + 2 * (col % 2)) % 4
        if xx == 3 or yy == 3:
            return 'b'
        if xx == 0 and yy == 0:
            return 'd'
        return 'c'

    def shade(x, y):
        col, xx = (x + 2) // 4, (x + 2) % 4
        yy = (y + 2 * (col % 2)) % 4
        if xx == 0 or yy == 3:
            return 'a'
        if xx == 1 and yy == 0 and col % 2 == 0:
            return 'c'
        return 'b'

    def gable(x, y, w, el, beam, post, struts, vent):
        er = w - 1 - el
        if x in (el - 1, er + 1):
            return 'a'
        if x in (el - 2, er + 2):
            return 'b'
        if x < el - 2:
            return 'a' if x == 0 else 'b' if x == 1 else lit(x, y)
        if x > er + 2:
            return 'a' if x >= w - 2 else shade(x, y)
        # 박공벽 안쪽
        if y == beam:
            return '5'
        if y > beam:
            return '3'
        c = w // 2
        if x in (c - 1, c) and post[0] <= y <= post[1]:
            return '4' if x == c - 1 else '3'
        if y == struts[0]:                       # 깃보(collar)
            return '4'
        if y == struts[0] + 1:
            return 'r'
        if vent:
            vx0, vx1, vy0, vy1 = vent
            if vx0 <= x <= vx1 and vy0 <= y <= vy1:
                if x in (vx0, vx1) or y in (vy0, vy1):
                    return '3'
                if (x, y) in ((vx0 + 1, vy0 + 1), (vx0 + 2, vy0 + 1)):
                    return 'y'
                if (x, y) == (vx0 + 1, vy0 + 2):
                    return 'x'
                return 'w'
            if vy0 <= y <= vy1 + 1 and x == vx1 + 1 or y == vy1 + 1 and vx0 + 1 <= x <= vx1 + 1:
                return 'r'
        if x in (el, el + 1):
            return 'p'
        if x == er:
            return 'q'
        if y == beam - 1:
            return 'r'
        return 's'

    g3_el = [25, 24, 22, 21, 19, 18, 16, 15, 13, 12, 10, 9, 7, 6, 4, 2]

    def px(x, y):
        if x < 48:
            if y >= 16:
                return '.'
            return gable(x, y, 48, g3_el[y], 14, (6, 13), (9, 13), None)
        return gable(x - 48, y, 64, 33 - y, 30, (19, 29), (21, 29), (29, 34, 9, 15))

    rows = [''.join(px(x, y) for x in range(112)) for y in range(32)]
    return dot.grid(rows, leg), {}
# <<< cand_gable_front_A

# >>> cand_gable_front_B
def cand_gable_front_B():
    # 앞 박공 g3·g4 — 청석 사면 + 쇠·청석 박공 테두리 + 차가운 회색 마름돌 삼각 벽 + 다락 아치창 + 돌 코니스
    rows = [
        'DCBBBCBBBCBBBCBBBCBBBCDljDDCCCDCCCDCCCDCCCDCCCDDDCBBBCBBBCBBBCBBBCBBBCBBBCBBBCDljDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBDljkjDCCCDCCCDCCCDCCCDCCCDDDCBBBCBBBCBBBCBBBCBBBCBBBCBBBDljkjDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCCCCCBBBCCCCCBBBCCDlj2552kjDDDCCCDDDDDCCCDDDDDDDCCCCCBBBCCCCCBBBCCCCCBBBCCCDlj22kjDDDDCCCDDDDDCCCDDDDDCCCDDDDDD',
        'DCBBBCBBBCBBBCBBBCDlj255532kjDDCCCDCCCDCCCDCCCDDDCBBBCBBBCBBBCBBBCBBBCBBBCBDlj2552kjDCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBDlj2444443442kjDCCDCCCDCCCDCCCDDDCBBBCBBBCBBBCBBBCBBBCBBBCDlj244432kjDDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCDlj23333333333332kjDDCCCDCCCDCCCDDDCBBBCBBBCBBBCBBBCBBBCBBBDlj23333332kjDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCCCCCBBBDlj266663wwww666362kjDCCCDDDDDCCCDDDCBBBCCCCCBBBCCCCCBBBCCCDlj2636666662kjDDDDCCCDDDDDCCCDDDDDCCCDD',
        'DCBBBCBBBCBDlj2555555wDDDDv5536552kjDCDCCCDCCCDDDCBBBCBBBCBBBCBBBCBBBCBDlj255365555552kjDCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBDlj236555555wDCBDv553655552kjDCCCDCCCDDDCBBBCBBBCBBBCBBBCBBBCDlj25553655555532kjDDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBDlj2536555555wDCCDv5536555552kjDCCDCCCDDDCBBBCBBBCBBBCBBBCBBBDlj2555536555555362kjDCCCDCCCDCCCDCCCDCCCDD',
        'DCCCCCDlj244434444444xxxxxx443444444432kjDDDDDDDDCCCCCBBBCCCCCBBBCCCDlj2444443wwww4443442kjDDDDCCCDDDDDCCCDDDDDD',
        'DCBBDlj23333333333333uuuuuu33333333333332kjDCCDDDCBBBCBBBCBBBCBBBCBDlj2333333wDDDDv3333332kjDCDCCCDCCCDCCCDCCCDD',
        'DCBDlj266366666663666666636666666366666662kjDCDDDCBBBCBBBCBBBCBBBCDlj2666366wDDCCCDv6666632kjDDCCCDCCCDCCCDCCCDD',
        'DDlj2555536555555365555553655555536555555362kjDDDCBBBCBBBCBBBCBBBDlj25555365wDCBCCCv55555362kjDCCCDCCCDCCCDCCCDD',
        'uvwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwvuDCBBBCCCCCBBBCCCDlj255555365wDCBCCDv555553652kjDDDDCCCDDDDDCCCDD',
        'tuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuutDCBBBCBBBCBBBCBDlj2555555365wDjjjjjv5555536552kjDCDCCCDCCCDCCCDD',
        '................................................DCBBBCBBBCBBBCDlj24444444344wDCCCCCv44444344442kjDDCCCDCCCDCCCDD',
        '................................................DCBBBCBBBCBBBDlj233333333333wDCBCCDv333333333332kjDCCCDCCCDCCCDD',
        '................................................DCCCCCBBBCCCDlj2666663666666wDCCCCCv6366666663662kjDDDDCCCDDDDDD',
        '................................................DCBBBCBBBCBDlj25555553655555wDDDDDDv53655555536552kjDCDCCCDCCCDD',
        '................................................DCBBBCBBBCDlj26555555365555xxxxxxxxxx36555555365552kjDDCCCDCCCDD',
        '................................................DCBBBCBBBDlj236555555365555uuuuuuuuuu365555553655552kjDCCCDCCCDD',
        '................................................DCBBBCCCDlj243444444434444444344444443444444434444442kjDDDDCCCDD',
        '................................................DCBBBCBDlj23333333333333333333333333333333333333333332kjDCDCCCDD',
        '................................................DCBBBCDlj2666666636666666366666663666666636666666366662kjDDCCCDD',
        '................................................DCBBBDlj236555555365555553655555536555555365555553655552kjDCCCDD',
        '................................................DCCCDlj25365555553655555536555555365555553655555536555552kjDDDDD',
        '................................................DCBDlj2553655555536555555365555553655555536555555365555552kjDCDD',
        '................................................DCDlj244434444444344444443444444434444444344444443444444432kjDDD',
        '................................................DDlj23333333333333333333333333333333333333333333333333333332kjDD',
        '................................................uvwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwvu',
        '................................................tuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuut',
    ]
    leg = dot.legend('fantasy-kingdom', **{'2': ('ashlar', 2), '3': ('ashlar', 3), '4': ('ashlar', 4), '5': ('ashlar', 5), '6': ('ashlar', 6), 'A': ('slate', 3), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0), 'j': ('iron', 1), 'k': ('iron', 2), 'l': ('iron', 3), 't': ('stone', 1), 'u': ('stone', 2), 'v': ('stone', 3), 'w': ('stone', 4), 'x': ('stone', 5)})
    return dot.grid(rows, leg), {}
# <<< cand_gable_front_B

# >>> cand_gable_front_C
def cand_gable_front_C():
    """줄 C 너와 통나무 — 앞 박공 g3 · 평행 22px 산장 물매 g4(y=8 꼭대기→y=30 처마, 세로 널벽 + 덧창 다락 환기창)."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        '4': ('shingle', 4), '5': ('shingle', 5), '6': ('shingle', 6),
        'B': ('wood', 1), 'C': ('wood', 2), 'D': ('wood', 3), 'E': ('wood', 4), 'F': ('wood', 5), 'G': ('wood', 6),
        'w': ('iron', 0),
        'p': ('slate', 0), 'q': ('slate', 1),
    })

    g3_rows = [
        '443444443444344444344441122212222212222212221222',
        '212222212222212221222210010000000000000000000000',
        '32333332333332333233110CC01110111011111011111011',
        '4344444344444344431100CECC0011222122222122222122',
        '44444344444344434100CCEECFCC00112222212222212221',
        '222221222221222110CCCFEECFEECC011000000000000000',
        '33333233333233100CEECBBBBFEECFC00111101111101110',
        '444434444434110CCFEECBppBFEECFECC011122222122212',
        '34444454441100CECFEECBBBBFEECFEECC00113222212222',
        '122222212100CCEECFEECFEECFEECFEECFCC001000000000',
        '2333333110CCCFEECFEECFEECFEECFEECFEECC0111110111',
        '344444100CEECFEECFEECFEECFEECFEECFEECFC001212222',
        '4443110CCFEECFEECFEECFEECFEECFEECFEECFECC0112232',
        '221100CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC001100',
        '3100CCFFFGFFFFFFFFFFFFFFFGFFFFFFFFFFFFFFFGCC0011',
        '10CCDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDCC01',
    ]

    slope64 = [
        '1234444434443444443444443444344612122222122212222212222212221210',
        '1222222122222122212222212222212510000000000000000000000000000010',
        '1233333233333233323333323333323510111110111110111011111011111010',
        '1244444344444344434444434444434511222221222221222122222122222110',
        '1244434444434443444443444443444612222122222122212222212222212210',
        '1222212222212221222221222221222510000000000000000000000000000010',
        '1233323333323332333332333332333511111011111011101111101111101110',
        '1244344444344434444434444434443512221222221222122222122222122210',
        '1244445444434444344444544443444612222232222122221222223222212210',
        '1222222122221222122222212222122510000000000000000000000000000010',
        '1233333233332333233333323333233511111110111101110111111011110110',
        '1244443444434444344444344443444512222212222122221222221222212210',
        '1243444434444454444344443444445612212222122222322221222212222210',
        '1221222212222122222122221222212510000000000000000000000000000010',
        '1232333323333233333233332333323511101111011110111110111101111010',
        '1233444334444334443344433444433512112221122221122211222112222110',
    ]

    # Exact matching 22px rise table (y=8 ridge peak -> y=30 outer eaves) parallel to roof.gf.back_C:b4
    lo_by_y = {
        8: 30, 9: 29, 10: 27, 11: 26, 12: 24, 13: 23, 14: 22, 15: 20,
        16: 19, 17: 18, 18: 16, 19: 15, 20: 13, 21: 12, 22: 11, 23: 9,
        24: 8, 25: 7, 26: 5, 27: 4, 28: 3, 29: 1, 30: 0,
    }

    def plank(x, y, inner_l, inner_r):
        # Warm vertical board-and-batten gable face with under-rafter eave shadow
        if x <= inner_l or x >= inner_r:
            return 'C'
        ch = ('F', 'E', 'E', 'C')[x % 4]
        if x <= inner_l + 1 or x >= inner_r - 1:
            return 'C' if ch == 'C' else 'D'
        return ch

    rows = []
    for y in range(32):
        g3 = g3_rows[y] if y < 16 else '.' * 48
        g4 = list(slope64[y % 16])

        if 8 <= y <= 28:
            lo = lo_by_y[y]
            hi = 63 - lo
            prev_lo = 32 if y == 8 else lo_by_y[y - 1]
            if y == 8:
                g4[30:34] = list('0FD0')
            elif y == 9:
                g4[29:35] = list('0FECC0')
            elif y == 10:
                g4[27:37] = list('00FEBBBD00')
            else:
                # Continuous 4-connected dark roof overhang + 2px sloped timber rafters + under-barge shadow
                l_over = max(lo, prev_lo - 1)
                for ox in range(lo, l_over + 1):
                    g4[ox] = '0'
                g4[l_over + 1] = 'F'
                g4[l_over + 2] = 'E'
                g4[l_over + 3] = 'B'

                r_over = min(hi, 63 - prev_lo + 1)
                for ox in range(r_over, hi + 1):
                    g4[ox] = '0'
                g4[r_over - 1] = 'C'
                g4[r_over - 2] = 'D'
                g4[r_over - 3] = 'B'

                inner_l = l_over + 4
                inner_r = r_over - 4
                for x in range(inner_l, inner_r + 1):
                    g4[x] = plank(x, y, inner_l, inner_r)

                # Cozy shuttered attic vent centered at x=26..37, y=17..24
                if y == 17 and inner_l < 26 and inner_r > 37:
                    g4[26:38] = list('GGGGFFFFEEEE')
                elif 18 <= y <= 23 and inner_l < 26 and inner_r > 37:
                    sh_l = 'C' if y in (19, 21) else 'F'
                    sh_r = 'B' if y in (19, 21) else 'D'
                    g4[26], g4[27] = sh_l, 'E' if sh_l == 'F' else 'C'
                    g4[28], g4[35] = 'B', 'B'
                    g4[36], g4[37] = sh_r, 'C' if sh_r == 'D' else 'B'
                    for vx in range(29, 35):
                        if vx in (31, 32):
                            g4[vx] = 'E' if vx == 31 else 'C'
                        elif y in (18, 21):
                            g4[vx] = '0'
                        else:
                            g4[vx] = 'q' if (y == 19 and vx in (29, 33)) else 'p'
                elif y == 24 and inner_l < 26 and inner_r > 37:
                    g4[26:38] = list('FFFFEEEEDDDD')
                elif y == 25 and inner_l < 26 and inner_r > 37:
                    g4[26:38] = list('BBBBBBBBBBBB')

        elif y == 29:
            g4[0], g4[1] = '1', '0'
            g4[2:62] = list('B' * 60)
            g4[62], g4[63] = '0', '0'
        elif y == 30:
            g4[0], g4[1] = '1', '0'
            tie = list('F' * 60)
            for px in (8, 24, 36, 52):
                tie[px], tie[px + 1] = 'G', 'G'
            g4[2:62] = tie
            g4[62], g4[63] = '0', '0'
        elif y == 31:
            g4[0] = '0'
            g4[1:63] = list('CD' + 'D' * 58 + 'CC')
            g4[63] = '0'

        rows.append(g3 + ''.join(g4))
    return dot.grid(rows, leg), {}
# <<< cand_gable_front_C

# >>> cand_gable_step_A
def cand_gable_step_A():
    # 앞·뒤 22px 평행 물매 계단박공 — g5(y=8 꼭대기 → y=28..30 처마, 전폭 80px 마름돌 정렬 + 중앙 정대칭 아치창) · b5(y=8→30 직선 ^ 북쪽 기와 갓돌, 42.1% 불투명)
    leg = dot.legend('fantasy-kingdom', **{
        'a': ('roof', 0), 'b': ('roof', 1), 'c': ('roof', 2), 'd': ('roof', 3),
        'B': ('stone', 1), 'C': ('stone', 2), 'D': ('stone', 3), 'E': ('stone', 4),
        'G': ('ashlar', 0), 'H': ('ashlar', 1), 'I': ('ashlar', 2), 'J': ('ashlar', 3),
        'K': ('ashlar', 4), 'L': ('ashlar', 5), 'M': ('ashlar', 6),
        'z': ('slate', 0), 'w': ('slate', 1), 'x': ('slate', 2),
    })
    el = [34, 25, 16, 8, 0]
    g_top = [8, 13, 18, 23, 29]

    def lit(x, y):
        col, xx = (x + 2) // 4, (x + 2) % 4
        yy = (y + 2 * (col % 2)) % 4
        if xx == 3 or yy == 3:
            return 'b'
        if xx == 0 and yy == 0:
            return 'd'
        return 'c'

    def shade(x, y):
        col, xx = (x + 2) // 4, (x + 2) % 4
        yy = (y + 2 * (col % 2)) % 4
        if xx == 0 or yy == 3:
            return 'a'
        if xx == 1 and yy == 0 and col % 2 == 0:
            return 'c'
        return 'b'

    def slope(x, y):
        if x == 0:
            return 'a'
        if x == 1:
            return 'b'
        if x >= 78:
            return 'a'
        if x == 39:
            return 'd'
        if x == 40:
            return 'c'
        if x == 41:
            return 'a'
        return lit(x, y) if x < 39 else shade(x, y)

    def g_level(x):
        for k in range(5):
            if el[k] <= x <= 79 - el[k]:
                return k
        return 4

    def g5(x, y):
        k = g_level(x)
        t = g_top[k]
        if y < t:
            if y == t - 1 and el[k] <= x <= 79 - el[k]:
                return 'b' if x < 39 else 'a'
            return slope(x, y)

        # 하단 전폭 80px 연속 석조 코니스·처마 받침(y=29..31, wall.stone 전폭과 100% 플러시)
        if y == 29:
            if x == 0:
                return 'H'
            if x == 79:
                return 'G'
            return 'E' if x <= 45 else 'D'
        if y == 30:
            if x == 0:
                return 'H'
            if x == 79:
                return 'G'
            if x == 78:
                return 'B'
            if x % 16 == 7 and 8 <= x <= 71:
                return 'B'
            return 'C' if x <= 45 else 'B'
        if y == 31:
            if x in (0, 78, 79):
                return 'G'
            return 'G' if x % 8 == 7 else 'H'

        # 계단 갓돌 윗면(y=t) 및 앞면(y=t+1)
        if y == t:
            return 'E' if x <= 45 else 'D'
        if y == t + 1:
            return 'C' if x <= 45 else 'B'

        # 중앙 정대칭 아치 뾰족창 (x=36..43, y=13..25, 39.5 기준 완벽 거울 대칭)
        if 13 <= y <= 25 and 36 <= x <= 43:
            dx = x - 36 if x <= 39 else 43 - x
            if y == 13:
                return 'K' if dx == 0 else 'H' if dx == 1 else 'M'
            if y == 14:
                return ('H', 'M', 'L', 'z')[dx]
            if y == 15:
                return ('K', 'M', 'z', 'w')[dx]
            if 16 <= y <= 23:
                if dx == 0:
                    return 'K'
                if dx == 1:
                    return 'L'
                if y == 19:
                    return 'H'
                if y in (16, 20):
                    return 'z' if dx == 2 else 'w'
                if y in (17, 18):
                    return 'w' if dx == 2 else 'x'
                return 'w'
            if y == 24:
                return 'M'
            return 'H'

        # 5px 켜 단위 마름돌 조적 + 각 단 모서리 온전한 귀틀돌
        lx, rx = el[k], 79 - el[k]
        if x == lx:
            return 'H' if x == 0 else 'L'
        if x == rx:
            return 'G' if x == 79 else 'H'
        if k == 4 and x == 1:
            return 'L'
        if k == 4 and x == 78:
            return 'H'

        ci, rr = (y - 10) // 5, (y - 10) % 5
        if rr == 0:
            return 'H'
        bx = (x + 2 + 4 * (ci % 2)) % 8
        if bx == 7 and lx + 2 < x < rx - 2:
            return 'H'
        if rr == 1 or (bx == 0 and lx + 2 < x < rx - 1):
            return 'L' if x < 40 else 'K'
        if rr == 4 or (bx == 6 and lx + 2 < x < rx - 2):
            return 'I'
        return 'K' if (rr == 2 and x < 40) else 'J'

    def b5(x, y):
        d = 39 - x if x <= 39 else x - 40
        t = 8 + (d * 22) // 39  # y=8(중앙 x=39..40) → y=30(양끝 x=0,79), 22px 직선 물매, 42.1% 불투명
        if y < t:
            return '.'
        if y == 31:
            return slope(x, 31)
        if x == 39:
            return 'd'
        if x == 40:
            return 'c'
        if y == t:
            return 'a'
        if y == t + 1:
            if x == 41:
                return 'a'
            if x <= 1 or x >= 78:
                return slope(x, y)
            return 'd' if x < 39 else 'b'
        return slope(x, y)

    rows = [''.join(g5(x, y) if x < 80 else b5(x - 80, y) for x in range(160)) for y in range(32)]
    return dot.grid(rows, leg), {}
# <<< cand_gable_step_A

# >>> cand_gable_step_B
def cand_gable_step_B():
    # 계단 박공 g5·b5 — 앞뒤 22px 평행 물매(b5 상단 8px 여백 + 직선 ^ 얇은 청석 뒤끝 테, g5 y=8 꼭대기 + 대칭 창 + 석벽 정렬 코니스)
    rows = [
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD................................................................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD................................................................................',
        'DCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBABCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDD................................................................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD................................................................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD................................................................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD................................................................................',
        'DCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCABDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDD................................................................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBDDDDDDDABDDDDDDDCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD................................................................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBDxxxxxxxxxxxxxxxwDCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD......................................DABD......................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBDwwwwwwwwwwwwwwwvDCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD....................................DDBABCDD....................................',
        'DCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBD3333333333333332DCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDD..................................DDBBBABCDDDD..................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBD6636666666366663DCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD................................DDBBBCBABCDCCCDD................................',
        'DCBBBCBBBCBBBCBBBCBBBCBBDDDDDDDD653655wwww365553DDDDDDDDCCDCCCDCCCDCCCDCCCDCCCDD...............................DBBBBBCBABCDCCCCCD...............................',
        'DCBBBCBBBCBBBCBBBCBBBCBDxxxxxxxx55355wDDDDv55555wwwwwwwwDCDCCCDCCCDCCCDCCCDCCCDD.............................DDBBCBBBCBABCDCCCDCCDD.............................',
        'DCBBBCCCCCBBBCCCCCBBBCCDwwwwwwww4434wDDCCCDv4444vvvvvvvvDDDCCCDDDDDCCCDDDDDCCCDD...........................DDBBCCCBBBCCABDDCCCDDDDDDD...........................',
        'DCBBBCBBBCBBBCBBBCBBBCBD333333333333wDCBBCCv333333333332DCDCCCDCCCDCCCDCCCDCCCDD.........................DDBBCBBBCBBBCBABCDCCCDCCCDCCDD.........................',
        'DCBBBCBBBCBBBCBBBCBBBCBD666666366666wDCCDCCv663655555553DCDCCCDCCCDCCCDCCCDCCCDD........................DBBBBCBBBCBBBCBABCDCCCDCCCDCCCCD........................',
        'DCBBBCBBBCBBBCBBDDDDDDDD655555365555wDCCDCCv553655555553DDDDDDDDCCDCCCDCCCDCCCDD......................DDBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCDD......................',
        'DCCCCCBBBCCCCCBDxxxxxxxx555555355555wDjjjjjv553555555535wwwwwwwvDCDDDDDCCCDDDDDD....................DDBBBCCCCCBBBCCCCCBABCDDDDDCCCDDDDDCDDDD....................',
        'DCBBBCBBBCBBBCBDwwwwwwww444444344444wDCCDCCv443444444434vvvvvvvuDCDCCCDCCCDCCCDD...................DBBBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCCCD...................',
        'DCBBBCBBBCBBBCBD33333333333333333333wDCBCDCv33333333333333333332DCDCCCDCCCDCCCDD.................DDBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCDD.................',
        'DCBBBCBBBCBBBCBD66366666663666666636wDCCDCCv66665535555555355553DCDCCCDCCCDCCCDD...............DDBBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCCDD...............',
        'DCBBBCCCDDDDDDDD65365555553655555536wDCCDCCv55555536555555365553DDDDDDDDDDDCCCDD.............DDBBCBBBCCCCCBBBCCCCCBBBCCABDDCCCDDDDDCCCDDDDDCCCDDDDD.............',
        'DCBBBCBDxxxxxxxx55355555553555555535wDDDDDDv55555535555555355555wwwwwwwvDCDCCCDD............DBBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCCD............',
        'DCBBBCBDwwwwwwww4434444444344444443xxxxxxxxxx4444434444444344444vvvvvvvuDCDCCCDD..........DDBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCDD..........',
        'DCBBBCBD333333333333333333333333333uuuuuuuuuu333333333333333333333333332DCDCCCDD........DDBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD........',
        'DCDDDDDD6666663666666636666666366666663666666636555555355555553555555553DDDDDDDD......DDBBCCCCBBBCCCCCBBBCCCCCBBBCCCCCBABCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDDDD......',
        'DDxxxxxx5555553655555536555555365555553655555536555555365555553655555536wwwwwvDD.....DBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCD.....',
        'DDwwwwww4444443444444434444444344444443444444434444444344444443444444434vvvvvuDD...DDBBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCCDD...',
        'DD3333333333333333333333333333333333333333333333333333333333333333333333333332DD.DDBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCDD.',
        'uvwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwvuDBBBBCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCABDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCDDD',
        'tuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuutDCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
    ]
    leg = dot.legend('fantasy-kingdom', **{'2': ('ashlar', 2), '3': ('ashlar', 3), '4': ('ashlar', 4), '5': ('ashlar', 5), '6': ('ashlar', 6), 'A': ('slate', 3), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0), 'j': ('iron', 1), 't': ('stone', 1), 'u': ('stone', 2), 'v': ('stone', 3), 'w': ('stone', 4), 'x': ('stone', 5)})
    return dot.grid(rows, leg), {}
# <<< cand_gable_step_B

# >>> cand_gable_step_C
def cand_gable_step_C():
    """줄 C 너와 통나무 — 돌 계단 박공 앞·뒤 — 계단마다 밝은 갓돌 윗면."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        '4': ('shingle', 4), '5': ('shingle', 5), '6': ('shingle', 6),
        'B': ('wood', 1), 'C': ('wood', 2), 'D': ('wood', 3), 'E': ('wood', 4), 'F': ('wood', 5), 'G': ('wood', 6),
        'a': ('stone', 0), 'b': ('stone', 1), 'c': ('stone', 2), 'd': ('stone', 3), 'e': ('stone', 4),
        'w': ('iron', 0), 'x': ('iron', 1), 'y': ('iron', 2), 'z': ('iron', 3),
        'p': ('slate', 0), 'q': ('slate', 1), 'r': ('slate', 2)})
    rows = [
        '44344444344434444434444434443444443444441222122222122222122212222212222212221222................................eeeeeeeeeeeeeeee................................',
        '21222221222221222122222122222122eeeeeeeeeeeeeeee00000000000000000000000000000000................................dddddddddddddddd................................',
        '32333332333332333233333233333233dddddddddddddddd10111110111110111011111011111011................................bbbbbbbbbbbbbbbb................................',
        '43444443444443444344444344444344cccccccccccccccc21222221222221222122222122222122................................4344444512222122................................',
        '44444344444344434444434444434443ccccbcccccccbccc22222122222122212222212222212221................................4444434612212221................................',
        '22222122222122212222212222212221bbbbbbbbbbbbbbbb00000000000000000000000000000000................................2222212510000000................................',
        '33333233333233323333323333323332bedddddcbedddddc11111011111011101111101111101110........................eeeeeeee3333323511101110eeeeeeee........................',
        '444434444434443444443444eeeeeeeebddddddcbddddddceeeeeeee221222122222122222122212........................dddddddd4444344512122212dddddddd........................',
        '344444544443444434444454ddddddddbddddddcbddddddcdddddddd222122221222223222212222........................bbbbbbbb3444445612212222bbbbbbbb........................',
        '122222212222122212222221ccccccccbdddeeeeeeeedddccccccccc000000000000000000000000........................22221222122222251000000000000000........................',
        '233333323333233323333332bcccccccbcccaappppdeccccbccccccc111101110111111011110111........................33332333233333351111011101111110........................',
        '344444344443444434444434bbbbbbbbbbbbaqqrqqdebbbbbbbbbbbb222122221222221222212222........................44434444344444351221222212222212........................',
        '444344443444445444434444dddcbedddddcaqqqqqdebedddddcbedd122222322221222212222232................eeeeeeee34444454444344461222223222212222eeeeeeee................',
        '2221222212222122eeeeeeeedddcbddddddcappppqdebddddddcbdddeeeeeeee0000000000000000................dddddddd12222122222122251000000000000000dddddddd................',
        '3332333323333233dddddddddddcbddddddcaqqqqqdebddddddcbddddddddddd1110111101111011................bbbbbbbb23333233333233351111101111101111bbbbbbbb................',
        '4433444334444334ccccccccdddcbddddddcaqqqrqdebddddddcbdddcccccccc2211222112222112................443344433444433444334445122221122211222112222112................',
        '4434444434443444ccccbcccccccbcccccccaqqqqqdebcccccccbcccccccbccc2212222212221222................443444443444344444344446122212222212222212221222................',
        '2122222122222122bbbbbbbbbbbbbbbbbbbbeeeeeeeebbbbbbbbbbbbbbbbbbbb0000000000000000................212222212222212221222225100000000000000000000000................',
        '3233333233333233bedddddcbedddddcbeddccccccccdddcbedddddcbedddddc1011111011111011........eeeeeeee323333323333323332333335111110111011111011111011eeeeeeee........',
        '43444443eeeeeeeebddddddcbddddddcbddddddcbddddddcbddddddcbddddddceeeeeeee22222122........dddddddd434444434444434443444445122221222122222122222122dddddddd........',
        '44444344ddddddddbddddddcbddddddcbddddddcbddddddcbddddddcbddddddcdddddddd22212221........bbbbbbbb444443444443444344444346122122212222212222212221bbbbbbbb........',
        '22222122ccccccccbddddddcbddddddcbddddddcbddddddcbddddddcbddddddccccccccc00000000........2221222122222122222122212222212510000000000000000000000000000000........',
        '33333233bcccccccbcccccccbcccccccbcccccccbcccccccbcccccccbcccccccbccccccc11101110........3332333233333233333233323333323511101110111110111110111011111011........',
        '44443444bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb22122212........4434443444443444443444344444344512122212222212222212221222221222........',
        '34444454dddcbedddddcbedddddcbedddddcbedddddcbedddddcbedddddcbedddddcbedd22212222eeeeeeee4443444434444454444344443444445612212222122222322221222212222232eeeeeeee',
        'eeeeeeeedddcbddddddcbddddddcbddddddcbddddddcbddddddcbddddddcbddddddcbdddeeeeeeeedddddddd2222122212222221222212221222222510000000000000000000000000000000dddddddd',
        'dddddddddddcbddddddcbddddddcbddddddcbddddddcbddddddcbddddddcbddddddcbdddddddddddbbbbbbbb3333233323333332333323332333333511110111011111101111011101111110bbbbbbbb',
        'ccccccccdddcbddddddcbddddddcbddddddcbddddddcbddddddcbddddddcbddddddcbdddcccccccc34444434444344443444443444434444344444351221222212222212222122221222221222212222',
        'ccccbcccccccbcccccccbcccccccbcccccccbcccccccbcccccccbcccccccbcccccccbcccccccbccc44434444344444544443444434444454444344461222223222212222122222322221222212222232',
        'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb22212222122221222221222212222122222122251000000000000000000000000000000000000000',
        'dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd33323333233332333332333323333233333233351111101111101111011110111110111101111011',
        'cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc44334443344443344433444334444334443344451222211222112221122221122211222112222112',
    ]
    return dot.grid(rows, leg), {}
# <<< cand_gable_step_C

# >>> cand_roof_gf_slope_A
def cand_roof_gf_slope_A():
    # 남북 용마루 박공 지붕 몸통 — 기와 줄이 세로(남북)로, 왼쪽 경사 밝고 오른쪽 경사 어둡게, 용마루 2px
    leg = dot.legend('fantasy-kingdom', a=('roof', 0), b=('roof', 1), c=('roof', 2), d=('roof', 3), e=('roof', 4))

    def lit(x, y):
        col, xx = (x + 2) // 4, (x + 2) % 4
        yy = (y + 2 * (col % 2)) % 4
        if xx == 3 or yy == 3:
            return 'b'
        if xx == 0 and yy == 0:
            return 'd'
        return 'c'

    def shade(x, y):
        col, xx = (x + 2) // 4, (x + 2) % 4
        yy = (y + 2 * (col % 2)) % 4
        if xx == 0 or yy == 3:
            return 'a'
        if xx == 1 and yy == 0 and col % 2 == 0:
            return 'c'
        return 'b'

    def ridge(x, y, c):
        if x < c:
            return lit(x, y)
        if x == c:
            return 'd'
        if x == c + 1:
            return 'c'
        if x == c + 2:
            return 'a'
        return shade(x, y)

    def px(x, y):
        if x < 16:                                   # l — 서쪽 처마
            return 'a' if x == 0 else 'b' if x == 1 else lit(x, y)
        if x < 32:                                   # ml
            return lit(x, y)
        if x < 48:                                   # k — 용마루 국소 7,8
            return ridge(x, y, 39)
        if x < 80:                                   # k2 — 용마루 국소 15,16
            return ridge(x, y, 63)
        if x < 96:                                   # mr
            return shade(x, y)
        return 'a' if x >= 110 else shade(x, y)      # r — 동쪽 처마

    rows = [''.join(px(x, y) for x in range(112)) for y in range(16)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_slope_A

# >>> cand_roof_gf_slope_B
def cand_roof_gf_slope_B():
    # 박공 정면 사면 띠 — 기와 줄은 세로선(처마와 나란), 왼 사면 밝음·오른 사면 어두움, 용마루 2px
    rows = [
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBABCDDDDDCBCCCCCBBBCCCCCBABCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCABDDCCCDDCCBBBCCCCCBBBCCABDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBABCDDDDDCBCCCCCBBBCCCCCBABCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
        'DCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCCCCBBBCCABDDCCCDDCCBBBCCCCCBBBCCABDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDD',
        'DCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDD',
    ]
    leg = dot.legend('fantasy-kingdom', **{'A': ('slate', 3), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0)})
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_slope_B

# >>> cand_roof_gf_slope_C
def cand_roof_gf_slope_C():
    """줄 C 너와 통나무 — 너와 사면 띠 — 왼쪽 밝은·오른쪽 짙은 사면 · 가운데 2px 용마루."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        '4': ('shingle', 4), '5': ('shingle', 5), '6': ('shingle', 6),
        'B': ('wood', 1), 'C': ('wood', 2), 'D': ('wood', 3), 'E': ('wood', 4), 'F': ('wood', 5), 'G': ('wood', 6),
        'a': ('stone', 0), 'b': ('stone', 1), 'c': ('stone', 2), 'd': ('stone', 3), 'e': ('stone', 4),
        'w': ('iron', 0), 'x': ('iron', 1), 'y': ('iron', 2), 'z': ('iron', 3),
        'p': ('slate', 0), 'q': ('slate', 1), 'r': ('slate', 2)})
    rows = [
        '1234444434443444443444443444344444344446122212224434444434443446121222221222122222122222122212222212222212221210',
        '1222222122222122212222212222212221222225100000002122222122222125100000000000000000000000000000000000000000000010',
        '1233333233333233323333323333323332333335111110113233333233333235101111101111101110111110111110111011111011111010',
        '1244444344444344434444434444434443444445122221224344444344444345112222212222212221222221222221222122222122222110',
        '1244434444434443444443444443444344444346122122214444434444434446122221222221222122222122222122212222212222212210',
        '1222212222212221222221222221222122222125100000002222212222212225100000000000000000000000000000000000000000000010',
        '1233323333323332333332333332333233333235111011103333323333323335111110111110111011111011111011101111101111101110',
        '1244344444344434444434444434443444443445121222124444344444344435122212222212221222221222221222122222122222122210',
        '1244445444434444344444544443444434444456122122223444445444434446122222322221222212222232222122221222223222212210',
        '1222222122221222122222212222122212222225100000001222222122221225100000000000000000000000000000000000000000000010',
        '1233333233332333233333323333233323333335111101112333333233332335111111101111011101111110111101110111111011110110',
        '1244443444434444344444344443444434444435122122223444443444434445122222122221222212222212222122221222221222212210',
        '1243444434444454444344443444445444434446122222324443444434444456122122221222223222212222122222322221222212222210',
        '1221222212222122222122221222212222212225100000002221222212222125100000000000000000000000000000000000000000000010',
        '1232333323333233333233332333323333323335111110113332333323333235111011110111101111101111011110111110111101111010',
        '1233444334444334443344433444433444334445122221124433444334444335121122211222211222112221122221122211222112222110',
    ]
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_slope_C

# >>> cand_roof_gf_back_A
def cand_roof_gf_back_A():
    # b4: 남북 용마루의 북쪽 끝 ^ (박공널 2px) · v3: 날개가 본채 경사에 닿는 골 삼각형
    leg = dot.legend('fantasy-kingdom', a=('roof', 0), b=('roof', 1), c=('roof', 2), d=('roof', 3), e=('roof', 4))

    def lit(x, y):
        col, xx = (x + 2) // 4, (x + 2) % 4
        yy = (y + 2 * (col % 2)) % 4
        if xx == 3 or yy == 3:
            return 'b'
        if xx == 0 and yy == 0:
            return 'd'
        return 'c'

    def shade(x, y):
        col, xx = (x + 2) // 4, (x + 2) % 4
        yy = (y + 2 * (col % 2)) % 4
        if xx == 0 or yy == 3:
            return 'a'
        if xx == 1 and yy == 0 and col % 2 == 0:
            return 'c'
        return 'b'

    def body(x, y, c):
        if x < c:
            return lit(x, y)
        if x == c:
            return 'd'
        if x == c + 1:
            return 'c'
        if x == c + 2:
            return 'a'
        return shade(x, y)

    def b4(x, y):
        lo, hi = 31 - y, 32 + y
        if x < lo or x > hi:
            return '.'
        if x == lo or x == hi:
            return 'a'
        if x == lo + 1:
            return 'b'
        if x == hi - 1:
            return 'b' if x > 33 else body(x, y, 31)
        return body(x, y, 31)

    edge = [23, 21, 20, 18, 17, 15, 14, 12, 11, 9, 8, 6, 5, 3, 2, 0]

    def v3(x, y):
        if y >= 16:
            return '.'
        lo, hi = edge[y], 47 - edge[y]
        if x < lo or x > hi:
            return '.'
        plo = edge[y - 1] - 1 if y else lo
        if x <= max(lo, plo) or x >= min(hi, 47 - edge[y - 1] + 1 if y else hi):
            return 'a'
        if x == 0:
            return 'a'
        if x == 1:
            return 'b'
        if x >= 46:
            return 'a'
        return body(x, y, 23)

    rows = [''.join(b4(x, y) if x < 64 else v3(x - 64, y) for x in range(112)) for y in range(32)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_back_A

# >>> cand_roof_gf_back_B
def cand_roof_gf_back_B():
    # 뒤 끝 b4(^ 쇠 테) · 골 v3(본채 지붕 위에서 끝나는 ^ 골)
    rows = [
        '...............................DD......................................................DD.......................',
        '..............................DljD...................................................DDCDDD.....................',
        '.............................DlABjD.................................................DCBABCDD....................',
        '............................DlBABCjD..............................................DDCCBABCDDDD..................',
        '...........................DlCBABCDjD............................................DCBBCBABCDCCDD.................',
        '..........................DlBCBABCDCjD.........................................DDCBBBCBABCDCCCDDD...............',
        '.........................DlBBCCABDDCCjD.......................................DCCCBBBCCABDDCCCDDDD..............',
        '........................DlBBBCBABCDCCCjD....................................DDCBBCBBBCBABCDCCCDCCDDD............',
        '.......................DlCBBBCBABCDCCCDjD..................................DCCBBBCBBBCBABCDCCCDCCCDDD...........',
        '......................DlBCBBBCBABCDCCCDCjD...............................DDCBCBBBCBBBCBABCDCCCDCCCDCDDD.........',
        '.....................DlBBCCCCCBABCDDDDDCCjD.............................DCCCCCBBBCCCCCBABCDDDDDCCCDDDDDD........',
        '....................DlBBBCBBBCBABCDCCCDCCCjD..........................DDCCBBBCBBBCBBBCBABCDCCCDCCCDCCCDDDD......',
        '...................DlCBBBCBBBCBABCDCCCDCCCDjD........................DCBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCDD.....',
        '..................DlBCBBBCBBBCBABCDCCCDCCCDCjD.....................DDCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDDD...',
        '.................DlBBCCCCCBBBCCABDDCCCDDDDDCCjD...................DCBCCCCCBBBCCCCCBBBCCABDDCCCDDDDDCCCDDDDDCDD..',
        '................DlBBBCBBBCBBBCBABCDCCCDCCCDCCCjD................DDCBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCDDD',
        '...............DlCBBBCBBBCBBBCBABCDCCCDCCCDCCCDjD...............................................................',
        '..............DlBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCjD..............................................................',
        '.............DlBBCCCCCBBBCCCCCBABCDDDDDCCCDDDDDCCjD.............................................................',
        '............DlBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCjD............................................................',
        '...........DlCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDjD...........................................................',
        '..........DlBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCjD..........................................................',
        '.........DlBBCCCCCBBBCCCCCBBBCCABDDCCCDDDDDCCCDDDDDCCjD.........................................................',
        '........DlBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCjD........................................................',
        '.......DlCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDjD.......................................................',
        '......DlBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCjD......................................................',
        '.....DlBBCCCCCBBBCCCCCBBBCCCCCBABCDDDDDCCCDDDDDCCCDDDDDCCjD.....................................................',
        '....DlBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCjD....................................................',
        '...DlCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDjD...................................................',
        '..DlBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCjD..................................................',
        '.DlBBCCCCCBBBCCCCCBBBCCCCCBBBCCABDDCCCDDDDDCCCDDDDDCCCDDDDDCCjD.................................................',
        'DlBBBCBBBCBBBCBBBCBBBCBBBCBBBCBABCDCCCDCCCDCCCDCCCDCCCDCCCDCCCjD................................................',
    ]
    leg = dot.legend('fantasy-kingdom', **{'A': ('slate', 3), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0), 'j': ('iron', 1), 'l': ('iron', 3)})
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_back_B

# >>> cand_roof_gf_back_C
def cand_roof_gf_back_C():
    """줄 C 너와 통나무 — 평행 22px 산장 물매 뒤 끝 b4(y=0..7 투명, y=8..30 직선 사선, 41.6% 채움) · 골 v3."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        '4': ('shingle', 4), '5': ('shingle', 5), '6': ('shingle', 6),
    })
    slope64 = [
        '1234444434443444443444443444344612122222122212222212222212221210',
        '1222222122222122212222212222212510000000000000000000000000000010',
        '1233333233333233323333323333323510111110111110111011111011111010',
        '1244444344444344434444434444434511222221222221222122222122222110',
        '1244434444434443444443444443444612222122222122212222212222212210',
        '1222212222212221222221222221222510000000000000000000000000000010',
        '1233323333323332333332333332333511111011111011101111101111101110',
        '1244344444344434444434444434443512221222221222122222122222122210',
        '1244445444434444344444544443444612222232222122221222223222212210',
        '1222222122221222122222212222122510000000000000000000000000000010',
        '1233333233332333233333323333233511111110111101110111111011110110',
        '1244443444434444344444344443444512222212222122221222221222212210',
        '1243444434444454444344443444445612212222122222322221222212222210',
        '1221222212222122222122221222212510000000000000000000000000000010',
        '1232333323333233333233332333323511101111011110111110111101111010',
        '1233444334444334443344433444433512112221122221122211222112222110',
    ]
    # Straight 22px drop from ridge (x=30..33, y=8) to outer eaves (x=0 & 63, y=30); 852/2048 = 41.6% opaque
    lo_by_y = {
        8: 30, 9: 29, 10: 27, 11: 26, 12: 24, 13: 23, 14: 22, 15: 20,
        16: 19, 17: 18, 18: 16, 19: 15, 20: 13, 21: 12, 22: 11, 23: 9,
        24: 8, 25: 7, 26: 5, 27: 4, 28: 3, 29: 1, 30: 0, 31: 0,
    }
    v3_rows = [
        '.......................00.......................',
        '......................0210......................',
        '....................00251100....................',
        '..................002245121100..................',
        '.................02243461221110.................',
        '...............002222125100000100...............',
        '..............02233332351110111110..............',
        '............002444443445121222122100............',
        '..........0022443444445612212222121100..........',
        '.........022122212222225100000000000110.........',
        '.......0023323332333333511110111011111100.......',
        '......022443444434444435122122221222221110......',
        '....0024344444544443444612222232222122221100....',
        '..00222212222122222122251000000000000000001100..',
        '.0223333233332333332333511111011111011110111110.',
        '023344433444433444334445122221122211222112222110',
    ]

    rows = []
    for y in range(32):
        if y < 8:
            b4 = '.' * 64
        else:
            src = list(slope64[y % 16])
            lo = lo_by_y[y]
            hi = 63 - lo
            prev_lo = 32 if y == 8 else lo_by_y[y - 1]
            for x in range(64):
                if x < lo or x > hi:
                    src[x] = '.'
            if y == 8:
                src[30], src[31], src[32], src[33] = '1', '5', '1', '0'
            elif y < 31 and (lo > 0 or prev_lo > 0):
                l_end = min(30, max(lo + 1, prev_lo - 1))
                for x in range(lo, l_end + 1):
                    src[x] = '1' if x == lo else '2'
                r_start = max(33, 63 - l_end)
                for x in range(r_start, hi + 1):
                    src[x] = '0' if x == hi else '1'
            b4 = ''.join(src)
        v3 = v3_rows[y] if y < 16 else '.' * 48
        rows.append(b4 + v3)
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_back_C

# >>> cand_roof_lean_side_A
def cand_roof_lean_side_A():
    # 오른쪽(음지) 외쪽 달개지붕 — cand_roof_lean_left_A 와 100% 세로 기하 거울 쌍(lb2 y=5→13, lf2 y=6→14, dy=8px 평행 물매),
    # 본채 오른쪽 그늘을 받는 차분한 테라코타 엇갈림 기와 켜 + 대칭 반목조 회벽 스팬드럴·어두운 사선 처마널.
    leg = dot.legend('fantasy-kingdom', **{
        'a': ('roof', 0), 'b': ('roof', 1), 'c': ('roof', 2), 'd': ('roof', 3),
        'p': ('plaster', 0), 'q': ('plaster', 1), 'r': ('plaster', 2), 's': ('plaster', 3),
        '1': ('timber', 1), '2': ('timber', 2), '3': ('timber', 3), '4': ('timber', 4), '5': ('timber', 5),
    })

    def shade_tile(x, y):
        ci, ry = (y + 2) // 4, (y + 2) % 4
        u = (x + 1 + 2 * (ci % 2)) % 4
        if ry == 0:
            return 'ccbb'[u]
        if ry == 1:
            return 'cbba'[u]
        if ry == 2:
            return 'bbba'[u]
        return 'baaa'[u]

    def hi_px(x, y):
        if x == 0:
            return 'a'
        if x == 1:
            return 'b' if (y + 2) % 4 < 2 else 'a'
        return shade_tile(x, y)

    def lo_px(x, y):
        if x == 14:
            return 'b' if (y + 2) % 4 < 2 else 'a'
        if x == 15:
            return 'a'
        return shade_tile(16 + x, y)

    def body2(x, y):
        return hi_px(x, y) if x < 16 else lo_px(x - 16, y)

    def lb2(x, y):
        d = x
        t = 5 + (d * 8 + 15) // 31
        if y < t:
            return '.'
        if y == t:
            return 'a'
        if y == t + 1:
            if d in (0, 30, 31):
                return body2(x, y)
            return 'b' if (x + 2 * ((y // 4) % 2)) % 4 == 3 else 'c'
        return body2(x, y)

    def lf2(x, y):
        d = x
        e = 6 + (d * 8 + 15) // 31
        if y < e:
            if y == e - 1 and 1 <= d <= 30:
                return 'b'
            return body2(x, y)
        if y == e:
            return 'a'
        if y == e + 1:
            return '2'
        if y == 15:
            return '1' if x == 31 else ('2' if x == 0 else '2')
        if y == 14:
            return '2' if x == 0 else ('4' if d >= 24 else '3')
        if d == 0:
            return '2'
        if d == 1:
            return '3'
        if x in (15, 16):
            return '4' if x == 15 else '3'
        if y == e + 2:
            return 'p'
        if y == e + 3:
            return 'q'
        if x in (2, 17):
            return 'r'
        return 's'

    def px(x, y):
        if x < 32:
            return lb2(x, y)
        if x < 48:
            return hi_px(x - 32, y)
        if x < 64:
            return shade_tile(x - 48, y)
        if x < 80:
            return lo_px(x - 64, y)
        return lf2(x - 80, y)

    rows = [''.join(px(x, y) for x in range(112)) for y in range(16)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_lean_side_A

# >>> cand_roof_lean_side_B
def cand_roof_lean_side_B():
    # 오른쪽 외쪽 지붕(low: right) — 그늘 청석 사면 + lf2 낮은 처마 물매(x=0 y=10..12 → x=31 y=14..15, lean.left 와 100% 거울 대칭 쌍)
    rows = [
        '................................DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD',
        '................................DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD',
        '................................DDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCDDDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCD',
        '................................DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD',
        'DDCD............................DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD',
        'DDCCCCD.........................DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD',
        'DDCCCDCCCD......................DDCCCDDDDDCCCDDCCDCCCDDDDDCCCDDCCDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDCCDCCCDDDDDCCCDDD',
        'DDCCCDCCCCCCD...................DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD',
        'DDCCCDCCCDCCCCCD................DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD',
        'DDCCCDCCCDCCCDCCCCD.............DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD',
        'DDDDDDCCCDDDDDCCCDCCCD..........DDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCDDDDDDDCCCDDDDDCCCDDDDDCCCDDDDDCD',
        'DDCCCDCCCDCCCDCCCDCCCCCCD.......DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDDDDDDDCDCCCDCCCDCCCDCCCDCCCDCD',
        'DDCCCDCCCDCCCDCCCDCCCDCCCCCD....DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDDDDDDDDDDDDDDDCDCCCDCCCDCCCDCD',
        'DDCCCDCCCDCCCDCCCDCCCDCCCDCCCCD.DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCD23444322DDDDDDDDDDDDDDDDCDCCCDCD',
        'DDCCCDDDDDCCCDDCCDCCCDDDDDCCCDDDDDCCCDDDDDCCCDDCCDCCCDDDDDCCCDDCCDCCCDDDDDCCCDDDuwwwwwwwwwwwwv22DDDDDDDDDDDDDDDD',
        'DDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDDDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCCCDCDtuuuuuuuuuuuuuuuuuuuuuuuuuutDDDD',
    ]
    leg = dot.legend('fantasy-kingdom', **{'1': ('ashlar', 1), '2': ('ashlar', 2), '3': ('ashlar', 3), '4': ('ashlar', 4), '5': ('ashlar', 5), '6': ('ashlar', 6), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0), 't': ('stone', 1), 'u': ('stone', 2), 'v': ('stone', 3), 'w': ('stone', 4)})
    return dot.grid(rows, leg), {}
# <<< cand_roof_lean_side_B

# >>> cand_roof_lean_side_C
def cand_roof_lean_side_C():
    """줄 C 너와 통나무 — 오른쪽 외쪽 지붕 — 세로 황갈색 줄 없는 깔끔한 물받이 · 또렷한 사선 처마널+그늘 · 통나무 무봉합."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        '4': ('shingle', 4), '5': ('shingle', 5), '6': ('shingle', 6),
        'B': ('wood', 1), 'C': ('wood', 2), 'D': ('wood', 3), 'E': ('wood', 4), 'F': ('wood', 5), 'G': ('wood', 6),
    })
    m = [
        '2212222212221222',
        '0000000000000000',
        '1101111101110111',
        '2212222212221222',
        '2222122222122212',
        '0000000000000000',
        '1111011111011101',
        '2221222221222122',
        '2222232222122221',
        '0000000000000000',
        '1111101111011101',
        '2222122221222212',
        '2122221222223222',
        '0000000000000000',
        '1011110111101111',
        '2112221122221122',
    ]
    hi_edge = ('01', '00', '01', '01') * 4
    lo_edge = ('10', '00', '10', '10') * 4
    hi = [hi_edge[y] + m[y][2:] for y in range(16)]
    lo = [m[y][:14] + lo_edge[y] for y in range(16)]
    span = [hi[y] + lo[y] for y in range(16)]

    # lb2: 5px transparent top headroom (y=0..4), smooth north slope (45.1% opaque), seamless bottom into [hi, lo]
    widths = [0, 0, 0, 0, 0, 6, 9, 12, 15, 19, 22, 25, 28, 31, 32, 32]
    lb2 = []
    for y in range(16):
        w = widths[y]
        if w == 0:
            lb2.append('.' * 32)
            continue
        row = list(span[y])
        if w == 32:
            if y == 14:
                row[31] = '0'
            lb2.append(''.join(row))
            continue
        pw = widths[y - 1]
        cap_start = max(2, pw - 1) if pw > 0 else 0
        for x in range(32):
            if x >= w:
                row[x] = '.'
            elif x >= cap_start:
                row[x] = '0' if x == w - 1 else '1'
        lb2.append(''.join(row))

    # Horizontal 4-row logs aligned with wall.timber C (y=13..15 = F, E, D -> meets wall.timber y=0 'B' chink cleanly!)
    spandrel = [
        'CFFFFFFFFFFFFFFFGFFFFFFFFCDDFG00',
        'CEEEEDEEEEEEDEEEEEEEDDEEECDEED00',
        'CDDDDDDDDDDDDDDDDDDDDDDDDCDEDC00',
        'CCCCCCCCCCCCCCCCCCCCCCCCCCCDCB00',
        'CFFFFFGFFFFFFFFFFFFFFFGFFCDFFE00',
        'CEEEEEEDEEEEEEEDDEEEEEEDECDEED00',
        'CDDDDDDDDDDDDDDDDDDDDDDDDCDEDC00',
        'CCCCCCCCCCCCCCCCCCCCCCCCCCCDCB00',
        'CFFFFFFFFGFFFFFFFFFFFFFFFCDFFE00',
        'CEEDEEEEEEEDDEEEEEEEDEEEECDEED00',
        'CDDDDDDDDDDDDDDDDDDDDDDDDCDEDC00',
        'CCCCCCCCCCCCCCCCCCCCCCCCCCCDCB00',
        'CFFFFFGFFFFFFFFFFFFFFFGFFCDFFE00',
        'CEEEEEEDEEEEEEEDDEEEEEEDECDEED10',
        'CDDDDDDDDDDDDDDDDDDDDDDDDCDEDC10',
        'CEEEEEEEEEEEEEEEEEEEEEEEECEEDD10',
    ]
    # Wait: y=13, 14, 15 = F, E, D! Let's set spandrel[13..15] to exact F, E, D log profile:
    spandrel[12] = 'CCCCCCCCCCCCCCCCCCCCCCCCCCCDCB00'
    spandrel[13] = 'CFFFFFGFFFFFFFFFFFFFFFGFFCDFFE20'
    spandrel[14] = 'CEEEEEEDEEEEEEEDDEEEEEEDECDEED10'
    spandrel[15] = 'CDDDDDDDDDDDDDDDDDDDDDDDDCDEDC10'

    lf2 = []
    for y in range(16):
        row = list(span[y])
        if y > 0:
            for x in range(30):
                e = 1 + (x * 12) // 31
                if y == e:
                    row[x] = '0'
                elif y == e + 1:
                    row[x] = '3' if x < 24 else '2'
                elif y == e + 2:
                    row[x] = 'B'
                elif y > e + 2:
                    row[x] = spandrel[y][x]
            if y == 13:
                row[30], row[31] = '2', '0'
            elif y == 14:
                row[30], row[31] = '1', '0'
            elif y == 15:
                row[30], row[31] = '1', '0'
        lf2.append(''.join(row))

    rows = [lb2[y] + hi[y] + m[y] + lo[y] + lf2[y] for y in range(16)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_lean_side_C


CANDIDATES = {
    'band.trim': {'A': cand_band_trim_A, 'B': cand_band_trim_B, 'C': cand_band_trim_C},
    'extra.chimney': {'A': cand_extra_chimney_A, 'B': cand_extra_chimney_B, 'C': cand_extra_chimney_C},
    'roof.hip': {'A': cand_roof_hip_A, 'B': cand_roof_hip_B, 'C': cand_roof_hip_C},
    'wall.stone': {'A': cand_wall_stone_A, 'B': cand_wall_stone_B, 'C': cand_wall_stone_C},
    'wall.timber': {'A': cand_wall_timber_A, 'B': cand_wall_timber_B, 'C': cand_wall_timber_C},
    'gable.front': {'A': cand_gable_front_A, 'B': cand_gable_front_B, 'C': cand_gable_front_C},
    'gable.step': {'A': cand_gable_step_A, 'B': cand_gable_step_B, 'C': cand_gable_step_C},
    'roof.gf.slope': {'A': cand_roof_gf_slope_A, 'B': cand_roof_gf_slope_B, 'C': cand_roof_gf_slope_C},
    'roof.gf.back': {'A': cand_roof_gf_back_A, 'B': cand_roof_gf_back_B, 'C': cand_roof_gf_back_C},
    'roof.lean.side': {'A': cand_roof_lean_side_A, 'B': cand_roof_lean_side_B, 'C': cand_roof_lean_side_C},
}
