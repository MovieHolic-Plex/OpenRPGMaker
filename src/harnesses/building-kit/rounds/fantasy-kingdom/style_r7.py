"""building-kit fantasy-kingdom style-r7 후보 — 그리기 에이전트가 쓴다(행 문자열 손 도트, 팔레트 램프 글자만).

중세 판타지 왕국 · 화풍 판(줄 글자 A·B·C 가 곧 줄).
한 후보 키의 항목 전부를 같은 에이전트가 그린다. 함수는 (dot.Cv, meta) 를 돌려준다. meta 는 비어 있어도 된다. hex 색 금지.
"""
import dot

ROUND = 'style-r7'
WAVE = 'style'
NOTES = {}

# >>> cand_roof_gf_valley_A
def cand_roof_gf_valley_A():
    # 날개 지붕 골(v4·v5·v6) — 사면 띠(roof.gf.slope A)의 기와 4행 주기를 y=31→0 무봉합으로 정확히 잇고 ^ 골선 1px 마감
    leg = dot.legend('fantasy-kingdom', a=('roof', 0), b=('roof', 1), c=('roof', 2), d=('roof', 3))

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

    def slope_px(x, y, w, c):
        if x == 0:
            return 'a'
        if x == 1:
            return 'b'
        if x >= w - 2:
            return 'a'
        if x == c:
            return 'd'
        if x == c + 1:
            return 'c'
        if x == c + 2:
            return 'a'
        return lit(x, y) if x < c else shade(x, y)

    def valley(x, y, w):
        c = w // 2 - 1
        if y == 31:
            return slope_px(x, 31, w, c)
        if x in (c, c + 1):
            return 'd' if x == c else 'c'
        dist = c - x if x < c else x - (c + 1)
        line = (dist * 31 + c // 2) // c
        if y < line:
            return '.'
        if y == line:
            return 'a'
        base = slope_px(x, y, w, c)
        if y == line + 1 and 2 <= x < w - 2:
            if x < c and base == 'd':
                return 'c'
            if x > c + 2 and base == 'a':
                return 'b'
        return base

    def px(x, y):
        if x < 64:
            return valley(x, y, 64)
        if x < 144:
            return valley(x - 64, y, 80)
        return valley(x - 144, y, 96)

    rows = [''.join(px(x, y) for x in range(240)) for y in range(32)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_valley_A

# >>> cand_roof_gf_valley_B
def cand_roof_gf_valley_B():
    # 청석 날개 골 v4·v5·v6 — 아래는 사면 띠(r5 B)의 결을 그대로 이어 받고, 위는 ^ 접힘선(가장 어두운 단 1px) 위를 비워 본채 지붕이 비친다
    slope = [  # 사면 띠 l|ml|k|k2|mr|r 16행 — 골 32행 = 띠 두 바퀴라 맨 아래 행이 띠 맨 윗행과 이어진다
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
    cut = {'l': (0, 16), 'ml': (16, 32), 'k': (32, 48), 'k2': (48, 80), 'mr': (80, 96), 'r': (96, 112)}
    order = {4: ('l', 'k2', 'r'), 5: ('l', 'ml', 'k', 'mr', 'r'), 6: ('l', 'ml', 'k2', 'mr', 'r')}
    H = 32

    def valley(cells):
        w = cells * 16
        half = w // 2 - 1  # 왼 용마루 열 = 가운데 2px 의 왼쪽
        out = []
        for y in range(H):
            band = ''.join(slope[y % 16][cut[p][0]:cut[p][1]] for p in order[cells])
            row = []
            for x in range(w):
                d = half - x if x <= half else x - (half + 1)  # 용마루에서 떨어진 거리(0 = 용마루 2px)
                edge = (d * (H - 1) + half // 2) // half  # ^ 접힘선이 지나는 행 — 양 끝 d=half 에서 맨 아래 행
                if d == 0:
                    row.append(band[x])  # 용마루는 꼭대기 행부터 끊기지 않는다
                elif y < edge:
                    row.append('.')  # 선 위 귀퉁이 — 본채 지붕이 비친다
                elif y == edge or (y > edge and edge_prev(d, half) > y):
                    row.append('D')  # 골 접힘선 1px — 완만한 폭에서도 화소가 끊기지 않게 이어 찍는다
                else:
                    row.append(band[x])
            out.append(''.join(row))
        return out

    def edge_prev(d, half):
        return ((d - 1) * (H - 1) + half // 2) // half if d > 1 else -1

    rows = [a + b + c for a, b, c in zip(valley(4), valley(5), valley(6))]
    leg = dot.legend('fantasy-kingdom', A=('slate', 3), B=('slate', 2), C=('slate', 1), D=('slate', 0))
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_valley_B

# >>> cand_roof_gf_valley_C
def cand_roof_gf_valley_C():
    # 날개 골 — 사면 띠(style-r5 C)의 널 결을 위로 2행 더 잇고, ^ 골선(가장 어두운 단 1px) 위는 비운다.
    # 사면 띠 한 행(16px, 4행 주기 널 줄). 조각: l 0:16 · ml 16:32 · k 32:48 · k2 48:80 · mr 80:96 · r 96:112
    band = [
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
    cut = {'l': (0, 16), 'ml': (16, 32), 'k': (32, 48), 'k2': (48, 80), 'mr': (80, 96), 'r': (96, 112)}
    order = {4: ('l', 'k2', 'r'), 5: ('l', 'ml', 'k', 'mr', 'r'), 6: ('l', 'ml', 'k2', 'mr', 'r')}

    def piece(cells):
        W, H = cells * 16, 32
        a = W // 2 - 1                      # 용마루 왼 열(밝은 줄), a+1 = 그늘 줄
        # 골선 x(y): 꼭대기 a(행 0) → 0(행 31), 곧은 물매. 한 행에 1px 이상 내려가면 이어 칠한다.
        xs = [round(a * (H - 1 - y) / (H - 1)) for y in range(H)]
        rows = []
        for y in range(H):
            src = ''.join(band[y % 16][cut[p][0]:cut[p][1]] for p in order[cells])
            row = list(src)
            hi = xs[y - 1] - 1 if y > 0 else xs[0]
            lo = xs[y]
            for x in range(a + 1):
                m = W - 1 - x                     # 오른쪽 거울
                if y == 0:
                    # 꼭대기 행: 용마루 끝 2px 만 골선 단, 나머지는 본채 지붕이 비친다
                    row[x] = '0' if x == a else '.'
                    row[m] = '0' if x == a else '.'
                elif x < lo:
                    row[x] = row[m] = '.'
                elif x <= max(lo, hi) and x < a:
                    row[x] = row[m] = '0'
            # 그늘 사면의 어두운 널 줄이 골선과 붙어 계단처럼 끊기지 않게 골선 바로 안쪽 1px 은 한 단 밝힌다
            if y > 0:
                inner = W - 1 - (max(lo, hi) + 1)
                if inner > a + 1 and row[inner] == '0':
                    row[inner] = '1'
            rows.append(''.join(row))
        return rows

    parts = [piece(4), piece(5), piece(6)]
    rows = [parts[0][y] + parts[1][y] + parts[2][y] for y in range(32)]
    leg = dot.legend('fantasy-kingdom', **{str(i): ('shingle', i) for i in range(7)})
    return dot.grid(rows, leg), {}
# <<< cand_roof_gf_valley_C

# >>> cand_roof_lean_left_A
def cand_roof_lean_left_A():
    # 왼쪽(양지) 외쪽 달개지붕 — lb2(내측 y=5 → 외측 y=13, dy=8px, 43.8% 불투명)와 lf2(내측 y=6 → 외측 y=14, dy=8px) 평행 물매,
    # 엇갈린 테라코타 기와 켜(수직 줄무늬 없음) + 반목조 회벽 스팬드럴·어두운 사선 처마널.
    leg = dot.legend('fantasy-kingdom', **{
        'a': ('roof', 0), 'b': ('roof', 1), 'c': ('roof', 2), 'd': ('roof', 3),
        'p': ('plaster', 0), 'q': ('plaster', 1), 'r': ('plaster', 2), 's': ('plaster', 3),
        '1': ('timber', 1), '2': ('timber', 2), '3': ('timber', 3), '4': ('timber', 4), '5': ('timber', 5),
    })

    def lit_tile(x, y):
        ci, ry = (y + 2) // 4, (y + 2) % 4
        u = (x + 1 + 2 * (ci % 2)) % 4
        if ry == 0:
            return 'ddcb'[u]
        if ry == 1:
            return 'dccb'[u]
        if ry == 2:
            return 'ccbb'[u]
        return 'bbaa'[u]

    def lo_px(x, y):
        if x == 0:
            return 'b' if (y + 2) % 4 == 0 else 'a'
        if x == 1:
            return 'c' if (y + 2) % 4 < 2 else 'b'
        return lit_tile(x, y)

    def hi_px(x, y):
        if x == 14:
            return 'c' if (y + 2) % 4 < 2 else 'b'
        if x == 15:
            return 'b' if (y + 2) % 4 == 0 else 'a'
        return lit_tile(16 + x, y)

    def body2(x, y):
        return lo_px(x, y) if x < 16 else hi_px(x - 16, y)

    def lb2(x, y):
        d = 31 - x
        t = 5 + (d * 8 + 15) // 31
        if y < t:
            return '.'
        if y == t:
            return 'a'
        if y == t + 1:
            if d in (0, 30, 31):
                return body2(x, y)
            return 'c' if (x + 2 * ((y // 4) % 2)) % 4 == 3 else 'd'
        return body2(x, y)

    def lf2(x, y):
        d = 31 - x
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
            return '2' if x in (0, 31) else '3'
        if y == 14:
            return '2' if x == 31 else ('5' if d >= 24 else '4')
        if d == 0:
            return '2'
        if d == 1:
            return '4'
        if x in (15, 16):
            return '4' if x == 15 else '3'
        if y == e + 2:
            return 'p'
        if y == e + 3:
            return 'q'
        if x == 17:
            return 'r'
        return 's'

    def px(x, y):
        if x < 32:
            return lb2(x, y)
        if x < 48:
            return hi_px(x - 32, y)
        if x < 64:
            return lit_tile(x - 48, y)
        if x < 80:
            return lo_px(x - 64, y)
        return lf2(x - 80, y)

    rows = [''.join(px(x, y) for x in range(112)) for y in range(16)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_lean_left_A

# >>> cand_roof_lean_left_B
def cand_roof_lean_left_B():
    # 왼쪽 외쪽 지붕(low: left) — 양지 청석 사면 + lf2 낮은 처마 물매(x=31 y=10..12 → x=0 y=14..15, 본채 1F 처마와 무봉합 정렬) + 마름돌 프리즈·코니스
    rows = [
        '................................BCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCBBBCBBBBDD',
        '................................BCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCBBBCBBBBDD',
        '................................BCCCCCBBBCCCCCDDBCCCCCBBBCCCCCBBDCCCCCBBBCCCCCBBDCCCCCBBBCCCCCBBBCCCCCBBBCCCCCDD',
        '................................BCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCBBBCBBBBDD',
        '............................DBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCBBBCBBBBDD',
        '.........................DBBBBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCBBBCBBBBDD',
        '......................DBBBBBBBDDBCBBBCCCCCBBBBDDBCBBBCCCCCBBBCCCDBBBBCCCCCBBBCCCDBBBBCCCCCBBBCCCBCBBBCCCCCBBBBDD',
        '...................DBBBBBCBBBBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCBBBCBBBBDD',
        '................DBBBBCBBBCBBBBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCBBBCBBBBDD',
        '.............DBBBCBBBCBBBCBBBBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCBBBCBBBCDD',
        '..........DBBBBBBCCCCCBBBCCCCCDDBCCCCCBBBCCCCCDDBCCCCCBBBCCCCCBBDCCCCCBBBCCCCCBBDCCCCCBBBCCCCCBBBCCCCCBBBCCCCDDD',
        '.......DBBBBBCBBBCBBBCBBBCBBBBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBBCBBBCCCDDDDDDDD',
        '....DBBBBCBBBCBBBCBBBCBBBCBBBBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCBBBCBBBCCCDDDDDDDDDDDDDDDD',
        '.DBBBCBBBCBBBCBBBCBBBCBBBCBBBBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDBBBBCCCDDDDDDDDDDDDDDDD22344432',
        'DBBBBCCCCCBBBCCCBCBBBCCCCCBBBBDDBCBBBCCCCCBBBBDDBCBBBCCCCCBBBCCCDBBBBCCCCCBBBCCCDDDDDDDDDDDDDDDD22vwwwwwwwwwwwwu',
        'DBBBBCBBBCBBBCBBBCBBBCBBBCBBBBDDBCBBBCBBBCBBBBDDBCBBBCBBBCBBBCBBDBBBBCBBBCBBBCBBDDDDtuuuuuuuuuuuuuuuuuuuuuuuuuut',
    ]
    leg = dot.legend('fantasy-kingdom', **{'1': ('ashlar', 1), '2': ('ashlar', 2), '3': ('ashlar', 3), '4': ('ashlar', 4), '5': ('ashlar', 5), '6': ('ashlar', 6), 'B': ('slate', 2), 'C': ('slate', 1), 'D': ('slate', 0), 't': ('stone', 1), 'u': ('stone', 2), 'v': ('stone', 3), 'w': ('stone', 4)})
    return dot.grid(rows, leg), {}
# <<< cand_roof_lean_left_B

# >>> cand_roof_lean_left_C
def cand_roof_lean_left_C():
    """줄 C 너와 통나무 — 왼쪽(빛 쪽) 대칭 외쪽 지붕 — 4켜 교차 엇갈림(running-bond) 양지 너와 · 대칭 사선 처마널+통나무."""
    leg = dot.legend('fantasy-kingdom', **{
        '0': ('shingle', 0), '1': ('shingle', 1), '2': ('shingle', 2), '3': ('shingle', 3),
        '4': ('shingle', 4), '5': ('shingle', 5), '6': ('shingle', 6),
        'B': ('wood', 1), 'C': ('wood', 2), 'D': ('wood', 3), 'E': ('wood', 4), 'F': ('wood', 5), 'G': ('wood', 6),
    })
    # 4 horizontal wood-shake courses (4px each: y%4==1 under-butt shadow, y%4==2 mid, y%4==3 lower face, y%4==0 butt lip).
    # Alternating L/R running-bond stagger by 4-5px on every successive course (8 unique joint columns, 0 at x=7 or x=12):
    #   Course 0 (y=1..4):   joints at x=2, 10  | sunlit highlights at (y=3,x=3), (y=4,x=11)
    #   Course 1 (y=5..8):   joints at x=6, 14  | sunlit highlights at (y=7,x=15), (y=8,x=7)
    #   Course 2 (y=9..12):  joints at x=1, 9   | sunlit highlights at (y=11,x=2), (y=12,x=10)
    #   Course 3 (y=13..0):  joints at x=5, 13  | sunlit highlights at (y=15,x=14), (y=0,x=6)
    m = [
        '4444435444444344',
        '2212222222122222',
        '3323333333233333',
        '4435444444344444',
        '4434444444354444',
        '2222221222222212',
        '3333332333333323',
        '4444443444444435',
        '4444443544444434',
        '2122222221222222',
        '3233333332333333',
        '4354444443444444',
        '4344444443544444',
        '2222212222222122',
        '3333323333333233',
        '4444434444444354',
    ]
    lo_edge = ('22', '11', '22', '23') * 4
    hi_edge = ('22', '11', '22', '32') * 4
    lo, hi = [], []
    for y in range(16):
        lr = list(lo_edge[y] + m[y][2:])
        if y in (1, 2, 3, 4):
            lr[2] = ('4', '2', '3', '4')[y % 4]
        lo.append(''.join(lr))
        hr = list(m[y][:14] + hi_edge[y])
        if y in (13, 14, 15, 0):
            hr[13] = ('4', '2', '3', '4')[y % 4]
        hi.append(''.join(hr))
    span = [lo[y] + hi[y] for y in range(16)]

    # Exact mirror of cand_roof_lean_side_C lb2 (5px top headroom, 45.1% opaque)
    widths = [0, 0, 0, 0, 0, 6, 9, 12, 15, 19, 22, 25, 28, 31, 32, 32]
    lb2 = []
    for y in range(16):
        w = widths[y]
        if w == 0:
            lb2.append('.' * 32)
            continue
        row = list(span[y])
        s = 32 - w
        if w == 32:
            if y == 14:
                row[0] = '1'
            lb2.append(''.join(row))
            continue
        pw = widths[y - 1]
        cap_end = min(29, 32 - pw) if pw > 0 else 31
        for x in range(32):
            if x < s:
                row[x] = '.'
            elif x <= cap_end:
                row[x] = '1' if x == s else '3'
        lb2.append(''.join(row))

    # Mirror spandrel aligned with wall.timber C:l (corner log-ends at x=2..5, notch C at x=6)
    spandrel = [
        '00DFFECFFFFFFFGFFFFFFFFFFFFFFFGC',
        '00EFFDCEEEEDEEEEEEEDDEEEEEEEDEEC',
        '00DEEDCDDDDDDDDDDDDDDDDDDDDDDDDC',
        '00CDDCBCCCCCCCCCCCCCCCCCCCCCCCCC',
        '00DFFECFFFFFGFFFFFFFFFFFFFFFGFFC',
        '00EFFDCEEEEEEDEEEEEEEDDEEEEEEDEC',
        '00DEEDCDDDDDDDDDDDDDDDDDDDDDDDDC',
        '00CDDCBCCCCCCCCCCCCCCCCCCCCCCCCC',
        '00DFFECFFFFFFFFGFFFFFFFFFFFFFFFC',
        '00EFFDCEEDEEEEEEEDDEEEEEEEDEEEEC',
        '00DEEDCDDDDDDDDDDDDDDDDDDDDDDDDC',
        '00CDDCBCCCCCCCCCCCCCCCCCCCCCCCCC',
        '00CDDCBCCCCCCCCCCCCCCCCCCCCCCCCC',
        '13DFFECFFFFFGFFFFFFFFFFFFFFFGFFC',
        '12EFFDCEEEEEEDEEEEEEEDDEEEEEEDEC',
        '01DEEDCDDDDDDDDDDDDDDDDDDDDDDDDC',
    ]

    lf2 = []
    for y in range(16):
        row = list(span[y])
        if y > 0:
            for x in range(2, 32):
                xm = 31 - x
                e = 1 + (xm * 12) // 31
                if y == e:
                    row[x] = '1' if y % 4 != 1 else '0'
                elif y == e + 1:
                    row[x] = '4' if xm < 24 else '3'
                elif y == e + 2:
                    row[x] = 'B'
                elif y > e + 2:
                    row[x] = spandrel[y][x]
            if y == 13:
                row[0], row[1] = '1', '3'
            elif y == 14:
                row[0], row[1] = '1', '2'
            elif y == 15:
                row[0], row[1] = '0', '1'
        lf2.append(''.join(row))

    rows = [lb2[y] + hi[y] + m[y] + lo[y] + lf2[y] for y in range(16)]
    return dot.grid(rows, leg), {}
# <<< cand_roof_lean_left_C


CANDIDATES = {
    'roof.gf.valley': {'A': cand_roof_gf_valley_A, 'B': cand_roof_gf_valley_B, 'C': cand_roof_gf_valley_C},
    'roof.lean.left': {'A': cand_roof_lean_left_A, 'B': cand_roof_lean_left_B, 'C': cand_roof_lean_left_C},
}
