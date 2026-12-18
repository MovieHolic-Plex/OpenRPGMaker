/**
 * 대표 데모 #3 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`)의 「이야기」 탭.
 *
 * 8개 맵(한빛고 교정·부실·교실·옥상 + 한빛역 번화가·카페·편의점·강변 불꽃공원)과
 * 주연 5인(한시우·한유나·서도현·채소라·강민재)의 관계·선물 취향·축제 7일 규칙을 정본으로 기록한다.
 */
import type { Project } from "@/project/types";
import { FH_MAP } from "./festivalHeartMaps";
import { loreExec, writeCodex, type CodexEntry, type CodexRelation, type LoreExec } from "./loreKit";

export const FH_CHAR_KEY = {
  siwoo: "fh_siwoo",
  yuna: "fh_yuna",
  dohyun: "fh_dohyun",
  sora: "fh_sora",
  minjae: "fh_minjae",
} as const;

export const FH_ITEM = {
  strawberrySando: "fh_item_strawberry_sando",
  tunaOnigiri: "fh_item_tuna_onigiri",
  guitarPick: "fh_item_guitar_pick",
  americano: "fh_item_americano",
  sparkler: "fh_item_sparkler",
  festivalBudget: "fh_item_festival_budget",
} as const;

const CANON_BODY = [
  "한빛고등학교의 가을 불꽃축제까지 남은 시간은 딱 7일(D-7). 전학 온 지 두 달 된 2학년 한시우는 아침 조례 직전, 축제 기획부장 한유나에게 다짜고짜 5만 원짜리 예산 봉투와 부실 열쇠를 떠안으며 축제 준비 한가운데로 끌려 들어간다.",
  "매일 아침·방과후·저녁 세 번의 자유 시간 동안 시우는 교정과 옥상, 한빛역 앞 번화가의 카페 '블루아워'와 24시 편의점 '별빛마트', 그리고 본무대가 설 강변 불꽃공원을 오가며 축제를 준비하고 마음을 키워 간다.",
  "지난해 축제 실패의 기억을 혼자 짊어지려는 부장 한유나, 이번 무대를 끝으로 음악을 접을까 고민하는 3학년 기타리스트 서도현, 입시 슬럼프를 감추고 편의점 야간 알바를 뛰는 미술부 채소라 — 그리고 매일 아침 팁과 연애 작전을 귀띔해 주는 윙맨 강민재까지, 세 사람과의 거리와 센스·배려·용기 스탯에 따라 7일간의 이야기가 매번 다르게 흘러간다.",
  "D-4 저녁에 두 명 이상과 가까워지면 같은 시각 약속이 겹치는 '더블부킹 질투 이벤트'가 터지고, D-DAY 불꽃놀이 밤에는 시우의 선택과 진심에 따라 각 캐릭터의 트루 엔딩, 모두의 우정 엔딩, 달콤한 시작, 첫 축제 솔로 엔딩까지 총 6종의 결말이 기다린다.",
].join("\n\n");

const ENTRIES: readonly CodexEntry[] = [
  {
    id: "fh_place_hanbit_school",
    type: "place",
    name: "한빛고등학교 교정 광장",
    summary: "한빛고의 중심 허브. 본관 교실·별관 축제 기획부실·옥상 계단, 그리고 남쪽 정문을 통해 번화가로 이어진다.",
    body: "가을 바람과 은행잎이 흩날리는 학교 정문과 광장. 축제 게시판을 확인하면 오늘 남은 시간과 진행 상황을 점검할 수 있다.",
    tags: ["장소", "학교", "허브"],
    refs: [{ kind: "map", id: FH_MAP.campusPlaza }],
    source: "교정 광장 맵",
  },
  {
    id: "fh_place_clubroom",
    type: "place",
    name: "축제 기획부실",
    summary: "축제 준비의 아지트. 화이트보드에서 D-Day 진척도를 보고, 준비도가 오르면 벽면 포스터와 게시판이 채워진다.",
    body: "한유나가 며칠째 밤을 새워 가며 예산표와 타임테이블을 정리하는 방. 제한시간 포스터 검수 미니게임과 하루 마무리 기능을 지원한다.",
    tags: ["장소", "아지트", "미니게임"],
    refs: [{ kind: "map", id: FH_MAP.clubroom }],
    source: "축제 기획부실 맵",
  },
  {
    id: "fh_place_classroom",
    type: "place",
    name: "2학년 3반 교실",
    summary: "시우와 강민재의 교실. D-7 첫날 오프닝이 시작되며, 교탁 서류 정리 핫스팟으로 배려 스탯을 올릴 수 있다.",
    tags: ["장소", "교실", "오프닝"],
    refs: [{ kind: "map", id: FH_MAP.classroom }],
    source: "교실 맵",
  },
  {
    id: "fh_place_rooftop",
    type: "place",
    name: "한빛고 옥상",
    summary: "노을과 강바람이 한눈에 내려다보이는 비밀 아지트. 서도현의 기타 리듬 연습과 한유나의 노을 데이트가 펼쳐진다.",
    tags: ["장소", "옥상", "데이트"],
    refs: [{ kind: "map", id: FH_MAP.rooftop }],
    source: "옥상 맵",
  },
  {
    id: "fh_place_downtown",
    type: "place",
    name: "한빛역 앞 번화가",
    summary: "학교 정문 남쪽의 활기찬 상점가. 카페 '블루아워', 24시 편의점, 동쪽 강변 불꽃공원으로 이어진다.",
    tags: ["장소", "번화가", "허브"],
    refs: [{ kind: "map", id: FH_MAP.downtown }],
    source: "번화가 맵",
  },
  {
    id: "fh_place_cafe",
    type: "place",
    name: "카페 '블루아워'",
    summary: "벽돌 인테리어와 원두 향이 감도는 동네 카페. 라떼아트 알바 미니게임으로 용돈과 센스 스탯을 얻을 수 있다.",
    tags: ["장소", "카페", "알바"],
    refs: [{ kind: "map", id: FH_MAP.cafe }],
    source: "카페 맵",
  },
  {
    id: "fh_place_konbini",
    type: "place",
    name: "24시 편의점 '별빛마트'",
    summary: "딸기 산도, 참치마요 삼각김밥, 빈티지 기타 피크, 스파클러 등 맞춤 선물을 파는 곳. 저녁엔 채소라가 알바한다.",
    tags: ["장소", "편의점", "선물숍"],
    refs: [{ kind: "map", id: FH_MAP.konbini }],
    source: "편의점 맵",
  },
  {
    id: "fh_place_riverpark",
    type: "place",
    name: "한빛 강변 불꽃공원",
    summary: "D-DAY 불꽃축제의 본무대. 축제 준비도가 오르면 노점 부스와 공원 등불이 하나씩 켜지고, 마지막 밤 고백이 이뤄진다.",
    tags: ["장소", "불꽃축제", "엔딩"],
    refs: [{ kind: "map", id: FH_MAP.riverpark }],
    source: "강변공원 맵",
  },
  {
    id: "fh_char_siwoo",
    type: "character",
    name: "한시우",
    summary: "전학 온 지 두 달 된 2학년 3반 주인공. 엉겁결에 축제 예산 봉투를 떠안으며 일주일간의 청춘을 달린다.",
    tags: ["인물", "주인공"],
    refs: [{ kind: "actor", id: "actor_hero" }],
    source: "주인공 설정",
  },
  {
    id: "fh_char_yuna",
    type: "character",
    name: "한유나",
    summary: "축제 기획부 부장(공략 1). 완벽주의에 책임감이 강하지만 작년 축제 실패 트라우마를 품고 있다. 딸기 산도를 좋아한다.",
    tags: ["인물", "공략", "기획부"],
    source: "캐릭터 설정",
  },
  {
    id: "fh_char_dohyun",
    type: "character",
    name: "서도현",
    summary: "밴드부 3학년 기타리스트 선배(공략 2). 느긋해 보이지만 축제 뒤 음악을 접을지 기로에 서 있다. 빈티지 기타 피크와 아메리카노를 좋아한다.",
    tags: ["인물", "공략", "밴드부"],
    source: "캐릭터 설정",
  },
  {
    id: "fh_char_sora",
    type: "character",
    name: "채소라",
    summary: "미술부원이자 편의점 야간 알바생(공략 3). 시큰둥한 츤데레지만 포스터 채색 실력은 최고다. 참치마요 삼각김밥을 좋아한다.",
    tags: ["인물", "공략", "미술부"],
    source: "캐릭터 설정",
  },
  {
    id: "fh_char_minjae",
    type: "character",
    name: "강민재",
    summary: "시우의 단짝이자 자칭 연애 코치 윙맨. 매일 아침 동선 팁을 주고 D-4 더블부킹 사태 때 구원투수로 나선다.",
    tags: ["인물", "윙맨", "절친"],
    source: "캐릭터 설정",
  },
  {
    id: "fh_item_codex_sando",
    type: "item",
    name: "딸기 산도",
    summary: "생크림과 제철 딸기가 꽉 찬 한정판 샌드위치. 당 떨어질 때 먹는 한유나의 최애 간식이다.",
    tags: ["선물", "한유나"],
    refs: [{ kind: "item", id: FH_ITEM.strawberrySando }],
    source: "편의점 선물 숍",
  },
  {
    id: "fh_item_codex_onigiri",
    type: "item",
    name: "참치마요 삼각김밥",
    summary: "야간 알바와 작업 사이 허기를 달래 주는 소울푸드. 채소라가 제일 반가워하는 선물이다.",
    tags: ["선물", "채소라"],
    refs: [{ kind: "item", id: FH_ITEM.tunaOnigiri }],
    source: "편의점 선물 숍",
  },
  {
    id: "fh_item_codex_pick",
    type: "item",
    name: "빈티지 기타 피크",
    summary: "손에 착 감기는 톨텍스 재질 피크. 서도현이 무대 직전 가장 아끼는 부적 같은 소품이다.",
    tags: ["선물", "서도현"],
    refs: [{ kind: "item", id: FH_ITEM.guitarPick }],
    source: "편의점 선물 숍",
  },
  {
    id: "fh_concept_loop",
    type: "concept",
    name: "D-7 × 3슬롯 청춘 루프",
    summary: "매일 아침·방과후·저녁 세 칸의 행동 시간 동안 대화, 선물, 알바, 미니게임을 선택해 7일 뒤 불꽃축제 밤을 맞는다.",
    tags: ["규칙", "시간"],
    source: "게임 시스템",
  },
  {
    id: "fh_concept_jealousy",
    type: "concept",
    name: "D-4 더블부킹 질투 이벤트",
    summary: "4일차 저녁에 두 사람 이상과 호감도 35 이상이면 같은 시각에 동시 초대를 받는다. 삐진 상대는 D-5~D-6에 사과와 최애 선물로 풀 수 있다.",
    tags: ["이벤트", "분기"],
    visibility: "ai-hidden",
    source: "D-4 분기 설계",
  },
];

const RELATIONS: readonly CodexRelation[] = [
  { a: "fh_place_clubroom", b: "fh_place_hanbit_school", kind: "locatedIn" },
  { a: "fh_place_classroom", b: "fh_place_hanbit_school", kind: "locatedIn" },
  { a: "fh_place_rooftop", b: "fh_place_hanbit_school", kind: "locatedIn" },
  { a: "fh_place_cafe", b: "fh_place_downtown", kind: "locatedIn" },
  { a: "fh_place_konbini", b: "fh_place_downtown", kind: "locatedIn" },
  { a: "fh_place_riverpark", b: "fh_place_downtown", kind: "custom", note: "동쪽 산책로로 연결" },
  { a: "fh_char_yuna", b: "fh_place_clubroom", kind: "locatedIn" },
  { a: "fh_char_dohyun", b: "fh_place_rooftop", kind: "locatedIn" },
  { a: "fh_char_sora", b: "fh_place_konbini", kind: "locatedIn" },
  { a: "fh_char_minjae", b: "fh_place_classroom", kind: "locatedIn" },
  { a: "fh_char_siwoo", b: "fh_char_minjae", kind: "allyOf", note: "2학년 3반 절친·연애 윙맨" },
  { a: "fh_char_siwoo", b: "fh_char_yuna", kind: "knows", note: "축제 기획부 부장과 파트너" },
  { a: "fh_char_siwoo", b: "fh_char_dohyun", kind: "knows", note: "밴드부 선배와 후배" },
  { a: "fh_char_siwoo", b: "fh_char_sora", kind: "knows", note: "미술부 포스터 협업·편의점 단골" },
];

export function applyFestivalHeartLore(project: Project, exec: LoreExec = loreExec): void {
  exec(project, "set_world_canon", {
    canon: {
      name: "D-7: 축제의 밤에 고백할게!",
      premise: "한빛고 가을 불꽃축제까지 남은 일주일, 전학생 한시우가 축제 기획부를 도우며 한유나·서도현·채소라와 마음을 키워 D-DAY 밤에 고백하는 현대 청춘 연애 시뮬레이션 RPG.",
      tones: ["hopeful", "slice", "comic"],
      era: "가을 노을과 편의점 불빛이 어우러진 현대 한국 고등학교와 역 앞 번화가",
      techCeiling: "스마트폰·카페 에스프레소 머신·일렉 기타·강변 불꽃축제",
      absences: ["판타지 마법", "유혈 폭력", "과장된 문어체"],
      laws: {
        power: { present: false, note: "전투 대신 센스·배려·용기 세 가지 매력 스탯과 진심이 이야기를 움직인다." },
        gods: { present: false, note: "현실적인 현대 고교 생활." },
        death: { present: false, note: "청춘 일상·연애 시뮬레이션." },
        money: { present: true, note: "카페 '블루아워' 알바로 용돈을 벌어 24시 편의점에서 맞춤 선물을 산다." },
      },
      body: CANON_BODY,
      status: "canon",
    },
  });

  writeCodex(project, exec, ENTRIES, RELATIONS);

  const profiles = [
    {
      characterId: FH_CHAR_KEY.siwoo,
      displayName: "한시우",
      note: "2학년 3반 전학생 주인공. 7일 뒤 불꽃축제의 밤을 향해 달린다.",
      nameColor: "#6ec1ff",
    },
    {
      characterId: FH_CHAR_KEY.yuna,
      displayName: "한유나",
      note: "축제 기획부 부장 · 좋아하는 것: 딸기 산도 · 책임감 넘치는 완벽주의자.",
      nameColor: "#ff7fa8",
    },
    {
      characterId: FH_CHAR_KEY.dohyun,
      displayName: "서도현",
      note: "밴드부 3학년 기타리스트 선배 · 좋아하는 것: 빈티지 기타 피크, 아메리카노.",
      nameColor: "#ffb35c",
    },
    {
      characterId: FH_CHAR_KEY.sora,
      displayName: "채소라",
      note: "미술부 & 편의점 알바 · 좋아하는 것: 참치마요 삼각김밥 · 속정 깊은 츤데레.",
      nameColor: "#9c8cff",
    },
    {
      characterId: FH_CHAR_KEY.minjae,
      displayName: "강민재",
      note: "2학년 3반 절친이자 자칭 연애 작전 참모 윙맨.",
      nameColor: "#6be3a4",
    },
  ] as const;

  for (const p of profiles) {
    exec(project, "upsert_character_profile", {
      characterId: p.characterId,
      profile: {
        displayName: p.displayName,
        note: p.note,
        nameColor: p.nameColor,
      },
    });
  }
}
