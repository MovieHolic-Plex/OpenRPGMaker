// 바이옴별 절벽 벽면(relief.style). 손으로 찍은 도트 격자 + 바이옴 색 램프.
//
// 격자 글자: '0'~'5' 벽 램프 명암(0 가장 어두운 외곽선, 5 가장 밝음), 'a'~'f' 윗면 램프 명암 0~5(풀·이끼 드리움),
// 'A'~'F' 강조 램프 명암 0~5(눈·얼음·수정 빛·녹·이끼 빛), '.' 비움(입술: 몸통이 비친다 / 덧그림: 건너뛴다).
// 빛은 북서쪽(왼쪽 위): 덩이마다 왼쪽 위가 밝고 오른쪽 아래가 어둡다. 2화소 이상 덩이, 디더·잡음 없음.
//
// 가족(family)은 벽의 **구조**다 — 흙벽·층리·눈 덮인 바위·다듬은 돌·주상절리·수정. 바이옴은 가족 하나 + 덧그림 + 색 램프를 고른다.
// 렌더(render.ts renderRelief)는 벽 화소마다 입술(윗면 바로 밑 줄) → 몸통(화면 좌표로 이어지는 무늬) → 덧그림(윗단 밑에 매달림) 순서로 고른다.

import type { ReliefRampArt } from "./render";
import { bundledLookJson } from "@/assets/bundledLookJson";
export type ReliefWallFamily = "earth" | "strata" | "snow" | "masonry" | "basalt" | "crystal" | "peat";

export interface ReliefWallArt {
  /** 윗면 바로 밑 줄들(16 폭). 바이옴 절벽의 첫인상 — 풀 드리움, 눈 처마, 덮개돌, 다듬은 갓돌 */
  readonly lip: readonly string[];
  /** 몸통 무늬(여러 벌이면 덩이마다 고른다). 화면 y 로 이어 붙이므로 층리·줄눈이 옆 칸과 맞는다 */
  readonly body: readonly (readonly string[])[];
  /** 입술을 칸마다 0~2줄 들쭉날쭉하게(흙·눈) */
  readonly jitter: boolean;
}

// ── 흙벽: 풀이 처마처럼 드리우고, 흙 속에 박힌 돌 ──
const EARTH: ReliefWallArt = {
  jitter: true,
  lip: [
    "eeeeddeeeeeddeee",
    "dddccddddddccddd",
    "cc1ccc11cccc1cc1",
    "1111111111111111",
    "2222112222221122",
  ],
  body: [[
    "3333333333322333",
    "3334443333322333",
    "3345544333333333",
    "3344442133333223",
    "3322221133332222",
    "3331111333332223",
    "3333333333333333",
    "2233333333444333",
    "2223333334554433",
    "3333333334444213",
    "3333223333222213",
    "3332222333311133",
    "3333223333333333",
    "3333333333333322",
    "4433333223333322",
    "5443333222333333",
  ]],
};

// ── 층리: 붉은 사암·황토. 단단한 덮개돌 아래 가로 띠가 옆으로 길게 이어진다 ──
const STRATA: ReliefWallArt = {
  jitter: false,
  lip: [
    "5555555555555555",
    "4444554444444554",
    "3333333333333333",
    "1111111111111111",
  ],
  body: [[
    "44444444444444444444444444444444",
    "44443333333344444433333333444444",
    "33333333333333333333333333333333",
    "33333322333333333333333322233333",
    "22222222222222332222222222222222",
    "11111111111111111111111111111111",
    "22222111222222222221112222222222",
    "33333333334433333333333333333344",
    "33443333333333333333443333333333",
    "33333333333333222333333333333333",
    "22222333322222222222223333222222",
    "22222222222222222222222222222222",
    "11111111111111111111111111111111",
    "55444444445544444444444455444444",
    "44444444444444444444444444444444",
    "33333333333333333333333333333333",
  ]],
};

// ── 눈 덮인 바위: 두툼한 눈 처마가 흘러내리고, 그 밑은 모난 판으로 쪼개진 찬 바위 ──
const SNOW: ReliefWallArt = {
  jitter: true,
  lip: [
    "FFFFFFFFFFFFFFFF",
    "FFEEFFFFFFEEFFFF",
    "EEEEEEEEEEEEEEEE",
    "DDEEEDDDDEEEEDDD",
    "CDDDC..CDDDDDC..",
    "CC.....CCDC...CC",
    "C.......CC.....C",
  ],
  body: [[
    "4444443333333222",
    "4555443333332222",
    "4544433333322221",
    "4444333333222211",
    "1111111333222111",
    "3333441111111122",
    "3334444333322222",
    "3344554433322222",
    "3344444433222211",
    "3333444333222211",
    "2222111111111111",
    "4433333444433332",
    "4333334455443322",
    "4333334444433322",
    "3333333444333222",
    "1111111111111111",
  ]],
};

// ── 다듬은 돌: 갓돌 한 줄, 그 밑은 엇갈려 쌓은 마름돌(성채·신전·공방 축대) ──
const MASONRY: ReliefWallArt = {
  jitter: false,
  lip: [
    "5555555555555551",
    "4444444444444441",
    "2222222222222221",
    "1111111111111111",
  ],
  body: [[
    "11111111111111111111111111111111",
    "44444444444444214444444444444421",
    "43333333333333214333333333333321",
    "43333333333333214333333333333321",
    "43333333333333214333333333333321",
    "43333333333333214333333333333321",
    "43333333333333214333333333333321",
    "42222222222222214222222222222221",
    "11111111111111111111111111111111",
    "44444421444444444444442144444444",
    "33333321433333333333332143333333",
    "33333321433333333333332143333333",
    "33333321433333333333332143333333",
    "33333321433333333333332143333333",
    "33333321433333333333332143333333",
    "22222221422222222222222142222222",
  ], [
    "11111111111111111111111111111111",
    "44444444444444214444444444444421",
    "43333333333333214333333333333321",
    "43322333333333214333333333333321",
    "43323333333333214333333333333321",
    "43333333333333214333333333333321",
    "43333333333333214333333333333321",
    "42222222222222214222222222222221",
    "11111111111111111111111111111111",
    "44444421444444444444442144444444",
    "33333321433333333333332143333333",
    "33333321433333333333BC2143333333",
    "33333321433333333333CCB143333333",
    "33333321433322333333332143333333",
    "33333321433333333333332143333333",
    "22222221422222222222222142222222",
  ]],
};

// ── 주상절리: 검은 현무암 기둥이 세로로 서고, 기둥마다 다른 높이에서 마디가 끊긴다 ──
const BASALT: ReliefWallArt = {
  jitter: false,
  lip: [
    "5555055555055550",
    "4444044444044440",
    "3332033332033320",
  ],
  body: [[
    "4332043332043320",
    "4332043332043320",
    "4332043332011110",
    "4332043332055530",
    "4332043332043320",
    "1111043332043320",
    "5553043332043320",
    "4332043332043320",
    "4332043332043320",
    "4332043332043320",
    "4332043332043320",
    "4332011111043320",
    "4332055553043320",
    "4332043332043320",
    "4332043332043320",
    "4332043332043320",
  ], [
    "4332043332043320",
    "4332043332043320",
    "4332043332043320",
    "4332011111043320",
    "4332055553043320",
    "4332043332043320",
    "4332043332043320",
    "4332043332043320",
    "4332043332043320",
    "1111043332043320",
    "5553043332043320",
    "4332043332043320",
    "4332043332043320",
    "4332043332011110",
    "4332043332055530",
    "4332043332043320",
  ]],
};

// ── 수정: 마름모 결정면이 엇갈리고, 몇 곳에서 결정 속 빛이 새어 나온다 ──
const CRYSTAL: ReliefWallArt = {
  jitter: false,
  lip: [
    "eeeeddeeeeeddeee",
    "ddccccddddcccddd",
    "11EE11111111FE11",
    "..DE.......ED...",
  ],
  body: [[
    "1133333333333333",
    "1113333223333331",
    "5511332222333311",
    "5441122222233115",
    "4444112222221155",
    "4443311222211554",
    "4433331122113344",
    "4333333111133334",
    "3333333311333333",
    "2333333111133332",
    "2233331155113322",
    "2223311554411222",
    "2222115544441122",
    "2221155444433112",
    "2211334444333311",
    "1113333443333331",
  ], [
    "4112222223311554",
    "4411222222115544",
    "4331122221155444",
    "3333112211334444",
    "3333311113333443",
    "3333331133333333",
    "3333311DE3333223",
    "33331155DD332222",
    "2331155441122222",
    "2211554444112222",
    "2115544443311222",
    "1133444433331122",
    "1333344333333111",
    "3333333333333311",
    "1333322333333111",
    "1133222233331155",
  ]],
};


// ── 이탄 둑(늪, 2026-09-28): 사초가 처마처럼 늘어진 입술 밑으로 섬유질 이탄 띠가 겹겹이, 가는 뿌리가 띠를 뚫고 내려온다.
// 두 번째 몸통은 무너진 둑 — 떨어져 나간 덩이 자리(어두운 홈)와 박힌 돌. 16px 기둥마다 둘 중 하나.
const PEAT: ReliefWallArt = {
  jitter: true,
  lip: [
    "eeddeeedeeddeeed",
    "dcddcdddcddcdddc",
    "c1cc1cdcc1c1dcc1",
    "1111111111111111",
    "2221122222211222",
  ],
  body: [[
    "33332333333323333333233333332333",
    "32333353233333333233333533333333",
    "22222252222222222222222522222222",
    "11111151111111111111111511111111",
    "44434445444344444443444544434444",
    "43444454344444434444445434444444",
    "33333343333333333333333433333333",
    "23332333332333332333332333332333",
    "22222222222222222222222222222222",
    "11111111111111111111111111111111",
    "33333333334433333333333333333333",
    "33433333345543333334333333333433",
    "33333333334433333333333333333333",
    "22322222222222222322222222232222",
    "22222222222222222222222222222222",
    "11111111111111111111111111111111",
  ], [
    "33332333311111333333233333332333",
    "32333331100001133233333533333333",
    "22222211000000112222222522222222",
    "11111110000000011111111511111111",
    "44434441000000144443444544434444",
    "43444444110011444444445434444444",
    "33333333311113333333333433333333",
    "23332333332333332333332333332333",
    "22222222222222222222222222222222",
    "11111111111111111111111111111111",
    "33333333333333333333334433333333",
    "33433333333333334333345543333433",
    "33333333333333333333334421333333",
    "22322222222222222322222211232222",
    "22222222222222222222222222222222",
    "11111111111111111111111111111111",
  ]],
};

export const RELIEF_WALL_FAMILIES: Readonly<Record<ReliefWallFamily, ReliefWallArt>> = {
  earth: EARTH, strata: STRATA, snow: SNOW, masonry: MASONRY, basalt: BASALT, crystal: CRYSTAL, peat: PEAT,
};

/** 벽에 드문드문 매달리는 덧그림(16 폭, 입술 바로 밑부터). 16px 폭 기둥마다 1/overlayEvery 확률. */
export const RELIEF_WALL_OVERLAYS = {
  roots: [
    "...22.......2...",
    "...12......21...",
    "....1......1....",
    "....12.....1....",
    ".....1.....21...",
    ".....1......1...",
    "....11......1...",
    "....1.......2...",
  ],
  vines: [
    "..cd......dc....",
    "..c.......c.....",
    "..cc......cd....",
    "...c.......c....",
    "..dc.......cc...",
    "..c........c....",
    "..cc............",
    "...c............",
  ],
  icicles: [
    "..FE......EF..F.",
    "..E.......E...E.",
    "..D.......D.....",
    "..........D.....",
  ],
  lichen: [
    "................",
    "..BC........CB..",
    ".BCC........CCB.",
    "..BB.........B..",
  ],
  rust: [
    "....AB......BA..",
    "....AB.......B..",
    "....B........B..",
    "....B...........",
  ],
} as const;
export type ReliefWallOverlay = keyof typeof RELIEF_WALL_OVERLAYS;

export interface ReliefStyleSpec {
  readonly family: ReliefWallFamily;
  readonly overlay?: ReliefWallOverlay;
  /** 덩이마다 덧그림이 붙을 확률의 분모(기본 4 → 1/4) */
  readonly overlayEvery?: number;
  /** 램프는 어두움 → 밝음 6단. top 은 맵 칩셋의 바탕 흙(칸 240)에서 뽑았다 */
  readonly top: readonly string[];
  readonly wall: readonly string[];
  readonly accent: readonly string[];
  /**
   * 뒤·옆 가장자리 턱(선택, 늪 2026-09-28). 없으면 예전 그대로 1px 외곽선 + 밝은 1줄.
   * side: 동·서 가장자리 바깥(낮은 땅 쪽)에 그리는 옆면 띠 폭(px, 벽 램프). lip: 북쪽 가장자리 안쪽 밝은 턱 줄 수.
   * 1px 선이 울타리·경계선으로 읽힌다는 QA(정글 MISREAD 39건, 늪 1차 133건) 때문에 높이를 면으로 보이게 한다.
   */
  readonly rim?: ReliefRim | false;
  /**
   * 윗단 가장자리 눈 처마 테(선택, 2026-09-28 tundra-snow). 벽이 안 보이는 북·동·서 가장자리가 1px 선뿐이라 단 차이가 읽히지 않는다 —
   * 켜면 외곽선 안쪽에 눈 처마(북: 밝은 2줄, 서: 밝은 1열, 동: 그늘 1열)를 더 긋고 계단 디딤판을 돌색으로 칠한다. 없으면 그림이 예전과 같다.
   * (툰드라 브랜치에서는 `rim: boolean` 이었다 — 늪의 `rim` 옆면 띠와 이름이 겹쳐 합칠 때 `cornice` 로 나눴다)
   */
  readonly cornice?: boolean;
  /**
   * 솟은 윗면 가장자리 안쪽 그늘 띠(선택, 기본 꺼짐 — 툰드라 담당이 켠다, 2026-09-29 렌더러 r2). 윗면과 아랫땅이 같은 눈일 때
   * 북·동·서 가장자리 안쪽 band px 를 윗면 램프 0번 색 반투명(alpha 0~255, 가장자리에서 안쪽으로 옅어짐)으로 덮는다.
   * 이 화소는 타일 위(over) 띠로 간다 — 그 줄 상층 기물 위에도 그려지므로 기물 금지 띠(벼랑 윗단 두 칸) 안에서만 쓴다(band ≤ 6 권장).
   */
  readonly tundraTopShade?: { readonly band: number; readonly alpha: number };
  /**
   * 자동 계단 경사로(칸 표기 5~8)를 계단(디딤판·챌면)이 아니라 매끈한 비탈로 그린다(선택, 2026-09-29 r3). 사용자 「그냥 주변 지형이랑
   * 어울리는 느낌의 경사로면 충분함」 — 설원·지층·현무암 같은 바이옴의 경사로가 돌계단으로 읽혔다. 걷기 규칙은 그대로(walk.ts), 들림도
   * 비탈로 보간한다(reliefSlopes 가 steps 를 떼므로 screen.ts 도 같이). 켠 양식은 rampArt.json 에 주변 땅 재질 비탈 도트를 둔다.
   */
  readonly smoothStairs?: boolean;
  /**
   * 벽면에 판 계단(선택, 2026-09-29 r3, 사막·초원 전용 새 양식만 켠다): 계단 경사로(5~8)를 렌더러가 돌 디딤판·챌면·옆 볼돌로 칠하고
   * (칸의 하층 타일은 그리지 않는다 — screen.ts reliefPaintsCell), 단 차 1 단에 두 계단(가파른 계단)으로 끊는다.
   * log: 완만한 계단(길이 > 오르는 단 수)은 통나무 가로 턱으로 — 디딤판은 윗면 풀, 챌면은 통나무(강조 램프). 없으면 전부 돌.
   */
  readonly carvedStairs?: { readonly log?: boolean; readonly tread?: "top" | "wall" };
  /**
   * 자연 면(선택, 2026-11-14 오너 「벽이 그래도 타일 하나를 복사한 느낌은 싫다. 자연스러워야한다」): 절벽 면을 16px 가족 무늬의 되풀이 대신
   * 절대 좌표의 해시·잡음으로 화소마다 만든다(render.ts natural*). 풀 처마도 열마다 다른 길이로 드리우고, 발치는 닿는 선을 풀 포기·잔돌이 끊는다.
   * boulders 흙에 박힌 불규칙한 돌덩이(양식 없는 기본 그림의 덩이) · strata 두께가 제각각이고 물결치며 끊기는 가로 켜 · ledges 층층이 턱진 바위
   * · ribs 폭·높이가 제각각인 세로 바위 갈비 · rock 비스듬한 바위 조각 + 폭이 고르지 않은 세로 금 + 갓돌(참고 그림의 회갈색 바위 절벽).
   * 경사로 옆벽·계단 챌면은 family 무늬를 그대로 쓴다. 없으면 그림이 예전과 한 바이트도 다르지 않다.
   */
  readonly natural?: ReliefNaturalFace;
  /** 원본 바닥으로 그리는 윗면을 단마다 이만큼 밝게(선택, 0.03 = 단마다 3%) — 높은 땅이 낮은 땅과 다른 빛으로 읽힌다. */
  readonly topTone?: number;
  /** 원본 바닥 위에도 절벽이 드리우는 그늘(동쪽으로 긴 그늘·발치 그늘)을 남긴다(선택) — 옆면을 그리지 않고 높이를 알린다. */
  readonly castShadow?: boolean;
  /** 계단·경사로 도트를 빌려 쓸 양식(선택, rampArt.json 의 키) — 절벽 모습 양식은 버들항 칩셋 돌계단 조각(grass-steps)을 쓴다. */
  readonly rampArtOf?: string;
  /**
   * 깎아지른 면(선택, 2026-11-16 오너 「그래 저렇게 해바」 — 허공 위 고원 · 폭포 계단단 · 정상). faceRows: 단 차 1 을 앞면 몇 칸으로 그리나
   * (3 = 48px). 렌더러가 높이를 그 배로 들어 그리고(render.ts renderRelief — 걷기·저장은 단 그대로), 면 무늬는 조각(sheerArt.ts)에서 열마다 읽는다:
   * 윗테 · 몸통 변형 · 밑동, 동·서로 16px 돌아 감기는 옆면, 둥근 모서리, 고원 밝은 테, 0 단은 빈 곳(투명 — 맵 배경이 비친다)과 그 위로 떨어지는 그늘.
   * 없으면 그림이 예전과 한 바이트도 다르지 않다.
   */
  readonly sheer?: { readonly faceRows: number };
}
export type ReliefNaturalFace = "boulders" | "strata" | "ledges" | "ribs" | "rock";

/**
 * 뒤·옆 가장자리 턱. sides: 동·서(옆) 가장자리 옆면 띠를 어디에 그리나 — "all" 모든 옆 가장자리(늪 1차 그대로),
 * "diag" 북쪽이 함께 트인 대각·모서리 화소만, "none" 옆면 없음(북쪽 뒤 둑·안쪽 턱만). 적지 않으면 "all".
 */
export interface ReliefRim {
  readonly side: number; readonly lip: number; readonly soft?: boolean; readonly sides?: "all" | "diag" | "none";
  /**
   * 뒤 비탈(선택, 2026-11-14 오너 「언덕의 위를 표시하지는 못하는거냐 … 위쪽 경사는 잘 구현하질 않네」): 북쪽 가장자리 뒤(낮은 땅) back px 를
   * 흙 둑 2~3줄 대신 **그 땅 자체의 그늘 비탈**로 칠한다 — 마루 바로 뒤가 가장 어둡고 뒤로 갈수록 성기게 흩어져 바닥에 섞인다.
   * 남쪽을 보는 절벽 면만 두껍게 그려져 언덕이 「앞만 잘린 판」으로 읽히던 것을, 마루 너머로 넘어가는 면이 있는 덩이로 보이게 한다.
   * 이 화소는 낮은 땅 칸의 것으로 남는다(주인 줄·집기 칸을 윗단으로 옮기지 않는다) — 언덕 뒤에 선 캐릭터의 발을 덮지 않는다.
   * 없으면 그림이 예전과 한 바이트도 다르지 않다. 부분 굽기(window.ts REACH 24) 안에 들도록 20 이하로 쓴다.
   */
  readonly back?: number;
}

/** rim 을 적지 않은 양식의 기본 옆면 턱(2026-09-29 렌더러 r2: 북·동·서·대각 가장자리가 1px 선으로 읽히던 것을 모든 양식에서 면으로). */
// r3 (2026-09-29, 사용자 「동쪽이랑 서쪽은 없는 게 나은 것 같다」): 기본 턱은 동·서 옆면 띠를 그리지 않는다 — 북쪽 뒤 둑·안쪽 턱만.
export const RELIEF_DEFAULT_RIM: ReliefRim = { side: 4, lip: 2, soft: true, sides: "none" };

/** 버들항 풀 둑(grass-steps 와 그 바닥 재질 변형)의 턱: 기본 턱 + 뒤 비탈 12px. 설원·사막 둑(snow-steps·sand-steps)은 아직 예전 그대로다. */
const GRASS_STEPS_RIM: ReliefRim = { ...RELIEF_DEFAULT_RIM, back: 12 };

/**
 * 절벽 모습(2026-11-14 오너 「언덕의 느낌도 좀 각양각색으로」) — 게임마다 하나(겉모습 cliff, assets/beodeulLooks.json). 여섯 모두 자연 면이고
 * 계단은 버들항 칩셋 돌계단 조각이다. 윗면 색은 풀 둑과 같다(원본 바닥으로 그릴 때는 그 바닥 화소를 쓴다).
 */
const CLIFF_TOP = ["#163824", "#235a32", "#377e3e", "#58a148", "#82c260", "#b0e084"];
const cliffLook = (natural: ReliefNaturalFace, back: number, topTone: number, wall: string[], accent: string[]): ReliefStyleSpec =>
  ({ smoothStairs: true, rampArtOf: "grass-steps", rim: { ...RELIEF_DEFAULT_RIM, back }, topTone, castShadow: true, natural, family: "earth", top: CLIFF_TOP, wall, accent });
// EasyRPG RTP 절벽 명도 원칙(2026-12-11 실측: World/Dungeon 절벽 p50=38~54, IQR=34~51, 최고 하이라이트 ≤115) + Fable 보라먹선(#000000 순흑 0px):
// 짙은 암갈색·슬레이트 바탕이 암벽의 75%를 잡아 위아래 밝은 잔디(luma 135~155)와 단박에 분리되며, 바위마다 하얗게 튀는 카모플라주 얼룩이 생기지 않는다!
const EARTH_WALL = ["#15101c", "#261922", "#3a2722", "#51382a", "#6d4c33", "#8e6642"], EARTH_ACCENT = ["#1a1220", "#2f1e20", "#493022", "#66452c", "#845c39", "#a3764b"];

const MOSS = ["#223319", "#304726", "#415f32", "#56793f", "#6e944f", "#8db266"];
const SNOW_WHITE = ["#6f8aa8", "#93aecb", "#b7cde3", "#d6e4f1", "#ecf3fa", "#ffffff"];

/** 바이옴(칩셋 atlas_biome_<id> 의 id) → 절벽 모양. 새 바이옴은 여기 한 줄을 더한다. */
export const RELIEF_STYLES: Readonly<Record<string, ReliefStyleSpec>> = {
  // jungle: ramps sampled from the jungle chipset itself (lawn 240, grass rim 619, rock face 651-683) so the drawn cliffs sit
  // in the chipset's colours — the earlier hand-picked browns were redder and the greens more saturated than the tiles
  jungle: { carvedStairs: { tread: "wall" }, family: "earth", overlay: "vines", overlayEvery: 2, top: ["#2d531e", "#41792d", "#4c9632", "#579f35", "#62a939", "#73b83e"], wall: ["#1a1615", "#372624", "#4e3324", "#614026", "#6b4e2a", "#8b6a39"], accent: MOSS },
  tropical: { carvedStairs: { tread: "wall" }, family: "earth", overlay: "vines", overlayEvery: 3, top: ["#325220", "#47762e", "#5e9d3e", "#76c44d", "#85dd57", "#99ff64"], wall: ["#3b2d1a", "#543f25", "#6c5130", "#84633a", "#9c7544", "#b68950"], accent: MOSS },
  skyisle: { carvedStairs: { tread: "wall" }, family: "earth", overlay: "roots", overlayEvery: 2, top: ["#345126", "#4a7437", "#639a49", "#7cc15b", "#8cda67", "#a1fb76"], wall: ["#2d251d", "#3f3529", "#514434", "#635340", "#75624c", "#897358"], accent: MOSS },
  swamp: { carvedStairs: { tread: "wall" }, family: "earth", overlay: "roots", overlayEvery: 2, top: ["#373b1f", "#4e542c", "#68703b", "#828c4a", "#939e54", "#a9b660"], wall: ["#241d13", "#34291b", "#423422", "#51402a", "#604c32", "#70583a"], accent: MOSS },
  // swamp relief set (2026-09-28, scripts/content/lib/swamp-plans.mjs th.reliefStyle): peat banks for the marsh fields, and the
  // dead marshes' darker, lichen-grey crumbling banks. New keys — the "swamp" style above (fantasy-500 swamp fields) is unchanged.
  "swamp-peat": { carvedStairs: { tread: "wall" }, family: "peat", overlay: "roots", overlayEvery: 3, rim: { side: 6, lip: 2 }, top: ["#373b1f", "#4e542c", "#68703b", "#828c4a", "#939e54", "#a9b660"], wall: ["#1a1510", "#2a2118", "#3a2d1f", "#4a3a27", "#5b4930", "#6e5a3c"], accent: MOSS },
  "swamp-dead": { carvedStairs: { tread: "wall" }, family: "peat", overlay: "lichen", overlayEvery: 2, rim: { side: 6, lip: 2 }, top: ["#2c3022", "#3c412e", "#4f553b", "#626a48", "#707852", "#838c60"], wall: ["#121112", "#1d1b1a", "#2a2623", "#37322d", "#453f38", "#554e45"], accent: ["#27351f", "#36492b", "#4b6338", "#627f46", "#7c9b58", "#9bb86e"] },
  plague: { carvedStairs: { tread: "wall" }, family: "earth", overlay: "roots", overlayEvery: 3, top: ["#343321", "#4a492f", "#62623e", "#7b7a4e", "#8b8a58", "#a09f65"], wall: ["#201c12", "#2d2819", "#393320", "#463e27", "#53492e", "#615636"], accent: MOSS },
  mushroom: { carvedStairs: { tread: "wall" }, family: "earth", overlay: "lichen", overlayEvery: 2, top: ["#2a3245", "#3d4762", "#515f83", "#6577a4", "#7286b9", "#839bd5"], wall: ["#1f1b2a", "#2c263c", "#39314d", "#453c5e", "#51476f", "#5f5382"], accent: ["#1d4a4f", "#236a70", "#2b8d92", "#3fb3b0", "#6fd6cc", "#b6f2e6"] },
  savanna: { carvedStairs: { tread: "wall" }, family: "strata", top: ["#554928", "#7a683a", "#a28b4d", "#cbae60", "#e5c56c", "#ffe27d"], wall: ["#3c2814", "#55381d", "#6d4825", "#85582d", "#9d6835", "#b8793e"], accent: MOSS },
  badlands: { family: "strata", smoothStairs: true, top: ["#523221", "#76482f", "#9d603e", "#c4784e", "#dd8858", "#ff9c65"], wall: ["#4c2615", "#6d361e", "#8b4527", "#aa542f", "#c96337", "#eb7441"], accent: MOSS },
  // saltflat: top from the salt lawn (240) and salt ramp, wall the travertine of the cliff face (2683)
  saltflat: { carvedStairs: {}, family: "strata", top: ["#8c8194", "#b3a9ae", "#d8d0c5", "#e0d9ce", "#ece6dc", "#faf6ee"], wall: ["#5f4e3f", "#7c6854", "#947c64", "#b69f84", "#d4bfa3", "#ece0cc"], accent: ["#6c2610", "#a44216", "#d06a22", "#e89a40", "#e4cc40", "#fcf8c4"] },
  desert: { carvedStairs: {}, family: "strata", top: ["#5b4d35", "#826e4c", "#ae9366", "#d9b87f", "#f5d090", "#ffefa5"], wall: ["#5a3e22", "#7a5630", "#98703f", "#b58a50", "#cfa566", "#e8c282"], accent: MOSS },
  // desert relief rework (2026-09-28, agent/r3-relief-stairs 브랜치의 openwiki/biome-desert.md): sandstone = the desert walls with the stone-stair ramp
  // art (rampArt.json "sandstone": every road climb one flight of cut steps); dune = the lee faces of the giant dune / dune
  // ridge fields in shaded sand (lib/desert bp 'sand') with the sand-slope ramp art; the pyramid's risers are wall decor
  sandstone: { carvedStairs: {}, family: "strata", top: ["#5b4d35", "#826e4c", "#ae9366", "#d9b87f", "#f5d090", "#ffefa5"], wall: ["#5a3e22", "#7a5630", "#98703f", "#b58a50", "#cfa566", "#e8c282"], accent: MOSS },
  dune: { carvedStairs: {}, family: "strata", top: ["#946234", "#bc8a4e", "#d8aa6a", "#ecc88c", "#f0d49e", "#f8e2b2"], wall: ["#3e2412", "#6a4222", "#946234", "#b07e46", "#c89c62", "#dcb47a"], accent: ["#6a4222", "#946234", "#bc8a4e", "#d8aa6a", "#ecc88c", "#f8e2b2"] },
  // desert r3 (2026-09-29, 사용자 「사막맵 계단이랑 경사로를 너무 못만들었는데」): the same sandstone / dune walls, but every climb is a
  // stair cut into the wall face (carvedStairs: stone treads, risers, cheek stones — no ramp art, the stair cells' tiles are not
  // drawn) and the fields' levels are doubled (lib/relief-carve.mjs) so a cliff is a two-cell face, not a line
  "desert-cut": { family: "strata", carvedStairs: {}, top: ["#5b4d35", "#826e4c", "#ae9366", "#d9b87f", "#f5d090", "#ffefa5"], wall: ["#5a3e22", "#7a5630", "#98703f", "#b58a50", "#cfa566", "#e8c282"], accent: MOSS },
  "dune-cut": { family: "strata", carvedStairs: {}, top: ["#946234", "#bc8a4e", "#d8aa6a", "#ecc88c", "#f0d49e", "#f8e2b2"], wall: ["#3e2412", "#6a4222", "#946234", "#b07e46", "#c89c62", "#dcb47a"], accent: ["#6a4222", "#946234", "#bc8a4e", "#d8aa6a", "#ecc88c", "#f8e2b2"] },
  // grassland high meadow (r3 2026-09-29, agent/r3-relief-stairs 브랜치의 openwiki/biome-grassland.md, reference tiledata/city-refs/grassland): two-to-three-cell
  // earth faces under a lawn lip (top = the pilgrim-meadow sheet's lawn 240), vines on some columns, stairs cut into the faces
  // (stone) and log steps across the gentler climbs (carvedStairs.log: risers in the accent ramp = log wood)
  "grass-cliff": { family: "earth", overlay: "vines", overlayEvery: 4, carvedStairs: { log: true, tread: "wall" }, top: ["#1a4c22", "#276d2d", "#3d8d43", "#5fa84a", "#87c464", "#b4e08a"], wall: ["#24170b", "#432c16", "#634223", "#825a30", "#a2753f", "#c29552"], accent: ["#2e1a0a", "#4a2c12", "#6e4520", "#94632f", "#b98648", "#d8a866"] },
  // 마을 지형 계단(2026-10-30 사용자 「경사로를 전부 계단으로 — 버들항 칩셋 계단 조각」): 바탕 양식과 같은 색·벽에, 자동 계단(5~8)을
  // 칩셋 bd-mpart-stairs 돌계단 화소(rampArt.json *-steps, scripts/content/build-village-stair-art.mts)로 칠한다 — 걷기 규칙은 그대로.
  "grass-steps": { smoothStairs: true, castShadow: true, natural: "boulders", rim: GRASS_STEPS_RIM, family: "earth", overlay: "vines", overlayEvery: 4, top: CLIFF_TOP, wall: EARTH_WALL, accent: EARTH_ACCENT },
  // 게임 겉모습의 바닥 재질에 맞춘 풀 둑 변형(2026-11-12, assets/beodeulLooks.json grounds) — 윗면 가장자리 색만 그 바닥 색이고 벽·계단은 grass-steps 와 같다(reliefStyleForGround).
  "grass-steps@ground-dry": { smoothStairs: true, castShadow: true, natural: "boulders", rim: GRASS_STEPS_RIM, family: "earth", overlay: "vines", overlayEvery: 4, top: ["#5a5630", "#7a743e", "#978c4c", "#a0a44c", "#bca860", "#ccb68e"], wall: EARTH_WALL, accent: EARTH_ACCENT },
  "grass-steps@ground-clover": { smoothStairs: true, castShadow: true, natural: "boulders", rim: GRASS_STEPS_RIM, family: "earth", overlay: "vines", overlayEvery: 4, top: ["#16332e", "#1f463f", "#285b51", "#396b42", "#4c7d48", "#6b8b66"], wall: EARTH_WALL, accent: EARTH_ACCENT },
  "grass-steps@ground-earth": { smoothStairs: true, castShadow: true, natural: "boulders", rim: GRASS_STEPS_RIM, family: "earth", overlay: "vines", overlayEvery: 4, top: ["#3e2616", "#573620", "#71482c", "#8a5e3c", "#967042", "#ab967d"], wall: EARTH_WALL, accent: EARTH_ACCENT },
  "grass-steps@ground-terra": { smoothStairs: true, castShadow: true, natural: "boulders", rim: GRASS_STEPS_RIM, family: "earth", overlay: "vines", overlayEvery: 4, top: ["#5b351f", "#7c3a22", "#8c4a38", "#94562e", "#aa6633", "#b0953d"], wall: EARTH_WALL, accent: EARTH_ACCENT },
  "grass-steps@ground-sand": { smoothStairs: true, castShadow: true, natural: "boulders", rim: GRASS_STEPS_RIM, family: "earth", overlay: "vines", overlayEvery: 4, top: ["#7d6f52", "#9a8a66", "#b3a37f", "#e0cf9a", "#ece2c4", "#f4ecd6"], wall: EARTH_WALL, accent: EARTH_ACCENT },
  // 절벽 모습 여섯(자연 면, Fable-DNA 보라먹선 램프). cliff-earth 돌 박힌 흙 둑 · cliff-strata 켜 절벽 · cliff-rubble 회색 막돌 둑 · cliff-ledge 턱진 바위 · cliff-crag 갈비 바위벽 · cliff-rock 금 간 바위 절벽.
  "cliff-earth": cliffLook("boulders", 12, 0.035, EARTH_WALL, EARTH_ACCENT),
  "cliff-strata": cliffLook("strata", 8, 0.045, ["#16101e", "#281a24", "#402a23", "#5b3d2d", "#795339", "#9a6c48"], EARTH_ACCENT),
  "cliff-rubble": cliffLook("boulders", 8, 0.03, ["#141320", "#222130", "#353442", "#4b4a56", "#64626c", "#827e82"], MOSS),
  "cliff-ledge": cliffLook("ledges", 10, 0.04, ["#151321", "#232030", "#373340", "#4f4a52", "#6b6466", "#8a817c"], MOSS),
  "cliff-crag": cliffLook("ribs", 12, 0.03, ["#14111e", "#231c2a", "#382e36", "#504244", "#6c5953", "#8b7467"], EARTH_ACCENT),
  "cliff-rock": cliffLook("rock", 12, 0.03, ["#15111f", "#241d2b", "#392f36", "#524442", "#6e5c51", "#8e7864"], MOSS),
  // 깎아지른 지형(2026-11-16, 2026-12-11 Fable-DNA 고원 리마스터): 단 하나 = 앞면 3칸, 면은 조각에서 읽는다(sheerArt.ts). 계단은 sheer 계단 조각, 0 단은 빈 곳.
  sheer: { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "earth", top: CLIFF_TOP, wall: ["#14101c", "#2e202e", "#4b3b36", "#6e5b49", "#8e7960", "#bca47e"], accent: MOSS },
  // 버들항 전용 Fable-DNA sheer 4종(beodeulLooks surface 대응: steppe · coast · mosswood · terra)
  "sheer-beodeul-steppe": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "strata", top: ["#4c5128", "#6a6d36", "#898745", "#a49d52", "#bfa962", "#d5c088"], wall: ["#130f1d", "#2c243a", "#433939", "#5c4e45", "#796857", "#9d8972"], accent: ["#1d4c6b", "#2c7198", "#4a9dc2", "#8ad0e8", "#bce8f7", "#daf6fc"] },
  "sheer-beodeul-coast": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "masonry", top: ["#6c6248", "#8a7d5b", "#a89972", "#c9b98c", "#e0d1a6", "#f0e6c8"], wall: ["#121324", "#262b42", "#394158", "#4e586f", "#69758b", "#8b98ac"], accent: ["#165466", "#227d8f", "#3caab8", "#7fd9de", "#b8f0f2", "#d9fbfb"] },
  "sheer-beodeul-mosswood": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "earth", top: ["#15302b", "#1e453e", "#2a5c50", "#3b7348", "#538e52", "#78ad6a"], wall: ["#101120", "#252a3e", "#38414e", "#4d5963", "#67767d", "#89989a"], accent: ["#184e5e", "#247587", "#3fa0b0", "#7fd2dc", "#b2eaef", "#d8f7fa"] },
  "sheer-beodeul-terra": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "strata", top: ["#54311e", "#733c23", "#8e4f32", "#a66838", "#b88844", "#cfac62"], wall: ["#150e1c", "#322136", "#4b3231", "#67453d", "#885e4e", "#ae7f67"], accent: ["#1b4e68", "#2a7596", "#48a3bf", "#88d4e6", "#bceaf5", "#dcf7fc"] },
  // Fable-DNA Carbon 바이옴 sheer 변형(2026-12-11): 64×96 대형 암반 조각은 sheerArt.json biomes[style] 에서 읽는다.
  "sheer-gerudo": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "strata", top: ["#8f6743", "#ae8252", "#c89c66", "#dcb67c", "#ebd098", "#f6e4b8"], wall: ["#120a14", "#4f272c", "#66322b", "#a35538", "#d48952", "#f0c98d"], accent: ["#284a48", "#3a6d68", "#56978e", "#7ec0b2", "#b6e4d8", "#f0faf8"] },
  "sheer-eldin": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "basalt", top: ["#2c2732", "#3e3744", "#544c59", "#6c636f", "#847a85", "#9e949e"], wall: ["#0e0a12", "#221a28", "#352c3b", "#4e4452", "#685c6a", "#857884"], accent: ["#6e1d18", "#a8321c", "#d85824", "#f08832", "#f8be4c", "#fff098"] },
  "sheer-hebra": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "snow", top: ["#7b95b5", "#9db6d2", "#bfd4e8", "#d8e7f4", "#eaf3fa", "#f7fbff"], wall: ["#161a2c", "#273049", "#3c4b69", "#556a8c", "#748eb0", "#9db6d2"], accent: ["#3b6e94", "#5694bc", "#7bbade", "#a8daf2", "#d8f2fc", "#f5fcff"] },
  "sheer-zora": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "crystal", top: ["#557c8c", "#6f9aa8", "#8cb8c4", "#acd2dc", "#cde6ec", "#e8f6f9"], wall: ["#131d2c", "#1e3247", "#2d4c63", "#416c82", "#5c8fa3", "#83b4c4"], accent: ["#266678", "#388c9a", "#56b8be", "#88ddd8", "#c2f4ee", "#ecfcfa"] },
  "sheer-faron": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "earth", top: ["#153b2c", "#1f5a38", "#2f7d42", "#4ca34b", "#7ac655", "#b4e36d"], wall: ["#0e101c", "#243038", "#3d4c46", "#61705a", "#8f9a76", "#c8c9a2"], accent: ["#123e3c", "#185952", "#258774", "#42b898", "#8ce0c2", "#dcfaf0"] },
  "sheer-akkala": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "strata", top: ["#6e1c24", "#9c2824", "#c44424", "#de6c28", "#f09c38", "#fad064"], wall: ["#140b14", "#4d2f33", "#6f4e45", "#9d7964", "#b49178", "#e0ccb0"], accent: ["#1c4878", "#2d6ea8", "#4c98d4", "#88ccf0", "#c4e6fa", "#eef8ff"] },
  "sheer-sky": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "masonry", top: ["#684319", "#946321", "#be892d", "#dfb13f", "#f2d263", "#fcf0a8"], wall: ["#141628", "#3c405a", "#7a7a88", "#bbb3aa", "#d5cbb8", "#f5eedb"], accent: ["#23253b", "#2d6686", "#4a92b6", "#78c2de", "#b4e6f4", "#ecfafe"] },
  "sheer-depths": { sheer: { faceRows: 3 }, smoothStairs: true, rim: false, castShadow: true, topTone: 0.012, family: "basalt", top: ["#1c333f", "#294957", "#3b6574", "#548592", "#78adb6", "#a0e4ea"], wall: ["#0c0a16", "#221d38", "#383654", "#535d7a", "#7784a2", "#a6b0ca"], accent: ["#1c333f", "#226b78", "#359ea8", "#5fd0d6", "#a0e4ea", "#dce6f8"] },
  "snow-steps": { smoothStairs: true, family: "snow", overlay: "icicles", overlayEvery: 2, top: ["#6a7f9e", "#93a9c6", "#b9cce0", "#d6e3ef", "#e9f1f8", "#ffffff"], wall: ["#2a3040", "#3c4658", "#566479", "#71819a", "#93a3bb", "#b9c6d8"], accent: SNOW_WHITE },
  "sand-steps": { smoothStairs: true, family: "strata", top: ["#5b4d35", "#826e4c", "#ae9366", "#d9b87f", "#f5d090", "#ffefa5"], wall: ["#5a3e22", "#7a5630", "#98703f", "#b58a50", "#cfa566", "#e8c282"], accent: MOSS },
  // 던전 높이 단(2026-10-30 「던전 설계에 높이 단 — 마을과 같은 버들항 계단 조각」): 버들항 동굴 바위 앞면 색(칩셋에서 뽑은 6색)의 흙벽 절벽 + 같은 bd-mpart-stairs 돌계단.
  "cave-steps": { smoothStairs: true, family: "earth", top: ["#30242a", "#463a3a", "#604e48", "#6c5c54", "#806a5d", "#8d7766"], wall: ["#30242a", "#463a3a", "#604e48", "#6c5c54", "#806a5d", "#8d7766"], accent: ["#2b3934", "#3c4642", "#525a56", "#595b58", "#6f716e", "#929491"] },
  "peat-steps": { smoothStairs: true, family: "peat", overlay: "roots", overlayEvery: 3, rim: { side: 6, lip: 2 }, top: ["#373b1f", "#4e542c", "#68703b", "#828c4a", "#939e54", "#a9b660"], wall: ["#1a1510", "#2a2118", "#3a2d1f", "#4a3a27", "#5b4930", "#6e5a3c"], accent: MOSS },
  tundra: { carvedStairs: { tread: "wall" }, family: "snow", overlay: "icicles", overlayEvery: 2, top: ["#444335", "#625f4c", "#827f66", "#a39f7f", "#b8b490", "#d4cfa5"], wall: ["#2a3040", "#3c4658", "#566479", "#71819a", "#93a3bb", "#b9c6d8"], accent: SNOW_WHITE },
  // tundra-snow (설원·툰드라 relief fields 2026-09-28, agent/r3-relief-stairs 브랜치의 openwiki/biome-tundra.md): the rebuilt sheet's snow field (cell 240) as the
  // top ramp — the "tundra" row above keeps the old moss-steppe olive for the fantasy-500 fields that already use it
  "tundra-snow": { family: "snow", smoothStairs: true, overlay: "icicles", overlayEvery: 2, cornice: true, top: ["#6a7f9e", "#93a9c6", "#b9cce0", "#d6e3ef", "#e9f1f8", "#ffffff"], wall: ["#2a3040", "#3c4658", "#566479", "#71819a", "#93a3bb", "#b9c6d8"], accent: SNOW_WHITE },
  taiga: { carvedStairs: { tread: "wall" }, family: "snow", overlay: "icicles", overlayEvery: 4, top: ["#29352e", "#3b4c42", "#4e6658", "#627f6e", "#6f907c", "#7fa58f"], wall: ["#23262b", "#33383f", "#454c55", "#5a626c", "#727b86", "#8d97a2"], accent: SNOW_WHITE },
  elf: { carvedStairs: { tread: "wall" }, family: "masonry", overlay: "vines", overlayEvery: 3, top: ["#2b4c34", "#3d6d4a", "#529262", "#66b67b", "#73ce8b", "#85eda0"], wall: ["#2e3a36", "#44544e", "#607269", "#7e9187", "#9fb1a6", "#c6d5cb"], accent: MOSS },
  gothic: { family: "masonry", smoothStairs: true, overlay: "lichen", overlayEvery: 3, top: ["#20241d", "#2e3329", "#3e4437", "#4d5545", "#57604e", "#646e5a"], wall: ["#181614", "#221f1c", "#2b2724", "#35302c", "#3f3934", "#49423d"], accent: ["#27351f", "#36492b", "#4b6338", "#627f46", "#7c9b58", "#9bb86e"] },
  holy: { family: "masonry", smoothStairs: true, top: ["#39522a", "#51763c", "#6c9d50", "#87c464", "#99dd71", "#b0ff82"], wall: ["#4a4238", "#6b6153", "#8c8170", "#aca08b", "#c9bea7", "#e6dcc6"], accent: MOSS },
  steampunk: { family: "masonry", smoothStairs: true, overlay: "rust", overlayEvery: 2, top: ["#353228", "#4c4739", "#655e4c", "#7e765f", "#8e856b", "#a4997c"], wall: ["#2a1d17", "#3d2a20", "#55392a", "#6d4a36", "#865d44", "#a27456"], accent: ["#4a2412", "#6e3518", "#96491f", "#bd6127", "#d98237", "#f0a54f"] },
  dwarf: { family: "basalt", smoothStairs: true, overlay: "rust", overlayEvery: 4, top: ["#37352f", "#4e4c43", "#68655a", "#827e70", "#938e7f", "#a9a492"], wall: ["#1b1a1e", "#27262c", "#35343c", "#45444e", "#595863", "#71707d"], accent: ["#4a2412", "#6e3518", "#96491f", "#bd6127", "#d98237", "#f0a54f"] },
  blight: { carvedStairs: { tread: "wall" }, family: "basalt", overlay: "lichen", overlayEvery: 3, top: ["#29212d", "#3a2f40", "#4e3f56", "#614f6b", "#6e5979", "#7e678b"], wall: ["#1a141d", "#241c2a", "#2f2435", "#392c41", "#43344d", "#4f3d5a"], accent: ["#3b1846", "#56226a", "#74308f", "#9446b2", "#b56ad0", "#d9a0ea"] },
  crystal: { family: "crystal", smoothStairs: true, top: ["#464450", "#646272", "#868298", "#a7a3be", "#bdb8d7", "#d9d4f7"], wall: ["#2b2939", "#3d3b51", "#4f4b67", "#605c7e", "#716d95", "#847fae"], accent: ["#3d5f8a", "#4f82b8", "#6aa8de", "#8fcaf5", "#bfe6ff", "#effaff"] },
};

/**
 * 양식 이름 → 명세. 표에 적힌 이름은 그대로, 절벽 모습의 바닥 재질 변형(`cliff-rock@ground-sand`)은 그 자리에서 만든다 —
 * 절벽 모습(면·계단·턱)에 그 바닥의 풀 둑 변형(grass-steps@ground-…)의 윗면 색만 입힌 것이라 표에 서른 줄을 더 적지 않는다(편집기 양식 목록에도 나오지 않는다).
 */
export function reliefStyleSpec(style: string | undefined): ReliefStyleSpec | undefined {
  if (!style) return undefined;
  const hit = RELIEF_STYLES[style];
  if (hit) return hit;
  const at = style.indexOf("@");
  const base = at > 0 ? RELIEF_STYLES[style.slice(0, at)] : undefined, ground = at > 0 ? RELIEF_STYLES[`grass-steps${style.slice(at)}`] : undefined;
  return base?.natural && ground ? { ...base, top: ground.top } : undefined;
}

/** 칩셋 id(atlas_biome_<biome>) → relief.style. 모르는 칩셋이면 undefined(기본 흙벽 그림). */
export function reliefStyleForTileset(tilesetId: string | undefined): string | undefined {
  const id = tilesetId?.replace(/^atlas_biome_/, "");
  return id && RELIEF_STYLES[id] ? id : undefined;
}

type Rgb = [number, number, number];
const rgb = (hex: string): Rgb => [parseInt(hex.slice(1, 3), 16), parseInt(hex.slice(3, 5), 16), parseInt(hex.slice(5, 7), 16)];

/** 렌더가 쓰는 꼴: 글자 → 팔레트 번호(윗면 0~5, 벽 6~11, 강조 12~17, 비움 -1). */
export interface ReliefWallStyle {
  readonly family: ReliefWallFamily;
  readonly ramps: [number[][], number[][], number[][]];
  readonly lip: { readonly w: number; readonly rows: Int8Array[] };
  readonly body: { readonly w: number; readonly h: number; readonly rows: Int8Array[] }[];
  readonly jitter: boolean;
  readonly overlay: { readonly w: number; readonly rows: Int8Array[]; readonly every: number } | null;
  readonly rim: ReliefRim | null;
  readonly cornice: boolean;
  readonly smoothStairs: boolean;
  readonly carvedStairs: { readonly log: boolean; readonly tread: "top" | "wall" } | null;
  readonly topShade: { readonly band: number; readonly alpha: number } | null;
  readonly natural: ReliefNaturalFace | null;
  readonly topTone: number;
  readonly castShadow: boolean;
  /** 단 차 1 의 앞면 칸 수(ReliefStyleSpec.sheer, 없으면 1). */
  readonly faceRows: number;
  readonly sheer: boolean;
}

const code = (ch: string): number => {
  if (ch >= "0" && ch <= "5") return 6 + ch.charCodeAt(0) - 48;
  if (ch >= "a" && ch <= "f") return ch.charCodeAt(0) - 97;
  if (ch >= "A" && ch <= "F") return 12 + ch.charCodeAt(0) - 65;
  return -1;
};
const grid = (rows: readonly string[]) => rows.map((r) => Int8Array.from(r, code));

const compiled = new Map<string, ReliefWallStyle>();
/** relief.style → 렌더 꼴. 모르는 이름이면 null(기본 그림). */
export function compileReliefStyle(style: string | undefined): ReliefWallStyle | null {
  if (!style) return null;
  const hit = compiled.get(style);
  if (hit) return hit;
  const spec = reliefStyleSpec(style);
  if (!spec) return null;
  const art = RELIEF_WALL_FAMILIES[spec.family];
  const over = spec.overlay ? RELIEF_WALL_OVERLAYS[spec.overlay] : null;
  const out: ReliefWallStyle = {
    family: spec.family,
    ramps: [spec.top.map(rgb), spec.wall.map(rgb), spec.accent.map(rgb)],
    lip: { w: art.lip[0]!.length, rows: grid(art.lip) },
    body: art.body.map((b) => ({ w: b[0]!.length, h: b.length, rows: grid(b) })),
    jitter: art.jitter,
    overlay: over ? { w: over[0]!.length, rows: grid(over), every: spec.overlayEvery ?? 4 } : null,
    rim: spec.rim === false ? null : spec.rim ?? RELIEF_DEFAULT_RIM,
    cornice: !!spec.cornice,
    topShade: spec.tundraTopShade ?? null,
    natural: spec.natural ?? null, topTone: spec.topTone ?? 0, castShadow: !!spec.castShadow,
    faceRows: Math.max(1, Math.floor(spec.sheer?.faceRows ?? 1)), sheer: !!spec.sheer,
    smoothStairs: !!spec.smoothStairs,
    carvedStairs: spec.carvedStairs ? { log: !!spec.carvedStairs.log, tread: spec.carvedStairs.tread ?? "top" } : null,
  };
  compiled.set(style, out);
  return out;
}

/** 바이옴 경사로 도트(tiledata/relief-art/<style>-ramp.ase → scripts/content/build-relief-ramp-art.mjs → rampArt.json). 없으면 undefined. */
export function reliefRampArt(style: string | undefined): ReliefRampArt | undefined {
  // 바닥 재질 변형(grass-steps@ground-…)은 원래 양식의 계단 도트를, 절벽 모습 양식은 빌려 쓰는 양식(rampArtOf)의 도트를 쓴다
  if (!style) return undefined;
  const art = bundledLookJson("reliefRampArt") as Record<string, ReliefRampArt>, base = style.split("@")[0];
  return art[style] ?? art[base!] ?? art[reliefStyleSpec(base)?.rampArtOf ?? ""];
}

/**
 * 게임 겉모습의 바닥 재질에 맞춘 둑 양식 이름(2026-11-12). 풀 둑(grass-steps)의 윗면 가장자리 풀 색만 그 바닥 색으로 바꾼 변형이 있으면
 * 그 이름(`grass-steps@ground-sand`), 없으면 원래 양식. 벽·계단·통행은 같다.
 */
export function reliefStyleForGround(style: string, ground: string | undefined): string {
  const name = ground ? `${style}@${ground}` : style;
  return reliefStyleSpec(name) ? name : style;
}

/** 단 차 1 을 앞면 몇 칸으로 그리는 양식인가(ReliefStyleSpec.sheer.faceRows, 없으면 1). 걷기·저장 단은 그대로이고 그림·들림만 이 배다. */
export const reliefFaceRows = (style: string | undefined): number => compileReliefStyle(style)?.faceRows ?? 1;

/** 깎아지른(sheer) 절벽 양식 id 목록(원본 sheer + Fable-DNA 바이옴 변형 전부). */
export const SHEER_STYLE_IDS: readonly string[] = Object.keys(RELIEF_STYLES).filter((k) => !!RELIEF_STYLES[k]?.sheer);

/** 깎아지른 절벽 양식 이름·짧은 바이옴명("gerudo" 등)을 정규 RELIEF_STYLES 키로 해석한다. 아니면 undefined. */
export function resolveSheerStyle(raw: string | undefined): string | undefined {
  const s = (raw ?? "").trim().toLowerCase();
  if (!s) return undefined;
  if (RELIEF_STYLES[s]?.sheer) return s;
  const prefixed = s.startsWith("sheer-") ? s : `sheer-${s}`;
  if (RELIEF_STYLES[prefixed]?.sheer) return prefixed;
  const beodeul = `sheer-beodeul-${s.replace(/^beodeul-/, "")}`;
  return RELIEF_STYLES[beodeul]?.sheer ? beodeul : undefined;
}

/** 자동 계단 경사로를 비탈로 그리는 양식인가(ReliefStyleSpec.smoothStairs). */
// 양식 없는 맵(기본 흙벽)과 벽면에 판 계단이 없는 양식은 모두 비탈로 잇는다 — 렌더러가 디딤판을 회색 벽돌로 칠하던 길을 없앴다
// (2026-11-14 오너 「계단을 이딴 식으로 하면 절대 안 된다니까 ?」). 계단 그림은 그 양식의 경사로 도트(없으면 버들항 칩셋 돌계단 조각, screen.ts)다.
export const reliefSmoothStairs = (style: string | undefined): boolean => !reliefStyleSpec(style)?.carvedStairs;
/** 벽면에 판 계단을 칠하는 양식이면 그 설정({ log }), 아니면 null(ReliefStyleSpec.carvedStairs). */
export const reliefCarvedStairs = (style: string | undefined): { readonly log: boolean } | null =>
  reliefStyleSpec(style)?.carvedStairs ? { log: !!reliefStyleSpec(style)!.carvedStairs!.log } : null;
