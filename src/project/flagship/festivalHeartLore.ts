/**
 * 대표 데모 #3 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`)의 「이야기」 탭.
 *
 * 16개 맵(한빛고 교정·부실·교실·실내체육관·옥상 + 한빛역 번화가·한빛아파트 101동·301호 한시우네 집·카페·우리마트·아케이드/코노·약국·문구/화방·한빛분식·지하철 한빛역·강변 불꽃공원)과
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
  "한빛시 가을 강변 불꽃축제에 한빛고등학교 학생 부스와 밴드 무대가 함께 참여하기로 결정된 지 일주일 전(D-7). 9월 초 전학 와 이제 막 반 친구들과 가까워진 2학년 3반 한시우는, 반 대표 준비위원으로 뽑혀 축제 준비위원장 한유나가 건넨 부스 발주 바인더를 받아 들며 바쁜 일주일을 시작한다.",
  "매일 아침·방과후·저녁 세 번의 자유 시간 동안 시우는 교정(본관·별관·실내체육관·옥상)과 한빛역 앞 번화가(한빛아파트 101동과 시우네 집 301호, 민재네 집 102호, 카페 '커피공방', '우리마트', 아케이드·코노, 약국, 문구·화방, 한빛분식, 지하철 한빛역), 그리고 무대가 설 강변 불꽃공원을 오가며 축제를 준비하고 마음을 키워 간다.",
  "작년 학생 부스 조명 사고를 혼자 짊어지려는 위원장 한유나, 이번 강변 무대를 끝으로 음악을 접을까 고민하는 3학년 기타리스트 서도현, 입시 실기 슬럼프를 숨긴 채 저녁마다 이모 마트를 돕는 미술부 채소라 — 그리고 같은 반 단짝 강민재까지, 세 사람과 쌓는 시간과 센스·배려·용기에 따라 7일간의 이야기가 달라진다.",
  "D-4 방과후 중간 점검일에는 세 사람의 긴급 요청이 같은 시간에 겹치는 위기가 찾아오고, D-DAY 불꽃놀이 밤에는 시우의 선택과 진심에 따라 각 인물의 트루 엔딩, 모두의 우정 엔딩, 달콤한 시작, 첫 축제 솔로 엔딩까지 총 6종의 결말이 기다린다.",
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
    id: "fh_place_gym",
    type: "place",
    name: "한빛고 실내체육관",
    summary: "서쪽 체육관 건물. 농구 코트 자유투 미니게임과 축제 음향·조명 리허설 무대, 기구창고·탈의실이 열려 있다.",
    tags: ["장소", "체육관", "리허설"],
    refs: [{ kind: "map", id: FH_MAP.gym }],
    source: "실내체육관 맵",
  },
  {
    id: "fh_place_downtown",
    type: "place",
    name: "한빛역 앞 번화가",
    summary: "학교 정문 남쪽의 생활 상점가. 한빛 아파트 101동, 커피공방, 우리마트, 아케이드·코노, 약국, 문구·화방, 한빛분식, 한빛역, 동쪽 강변 불꽃공원으로 이어진다.",
    tags: ["장소", "번화가", "허브"],
    refs: [{ kind: "map", id: FH_MAP.downtown }],
    source: "번화가 맵",
  },
  {
    id: "fh_place_apartment",
    type: "place",
    name: "한빛 그린빌 아파트 단지 (101·102·201동 & 301호 우리 집)",
    summary: "정문 경비초소·관리사무소·어린이 놀이터·분리수거장을 갖춘 한국형 대단지 아파트. 101동(301호 한시우네 3-Bay 남향 베란다 세대 · 102호 강민재네), 102동(402호 서도현네 홈스튜디오), 201동(504호 한유나네) 전 동·전 호실을 엘리베이터로 오가며 탐색할 수 있다.",
    tags: ["장소", "아파트단지", "우리집"],
    refs: [
      { kind: "map", id: FH_MAP.aptComplex },
      { kind: "map", id: FH_MAP.guardhouse },
      { kind: "map", id: FH_MAP.apartment },
      { kind: "map", id: FH_MAP.siwooHome },
      { kind: "map", id: FH_MAP.minjaeHome },
      { kind: "map", id: FH_MAP.apt102 },
      { kind: "map", id: FH_MAP.dohyunHome },
      { kind: "map", id: FH_MAP.apt201 },
      { kind: "map", id: FH_MAP.yunaHome },
    ],
    source: "한빛 그린빌 아파트 단지 9개 맵",
  },
  {
    id: "fh_place_arcade",
    type: "place",
    name: "한빛 아케이드 · 코인노래방",
    summary: "실내 인형뽑기 크레인, 댄스 리듬 아케이드, 코인노래방 부스, 만화카페 다락까지 갖춘 방과후 핫플레이스.",
    tags: ["장소", "오락실", "코노"],
    refs: [{ kind: "map", id: FH_MAP.arcade }],
    source: "아케이드 맵",
  },
  {
    id: "fh_place_shops",
    type: "place",
    name: "한빛 약국 · 문구화방 · 학교앞 한빛분식",
    summary: "축제 구급함을 후원해 주는 동네 약국, 채소라의 수채화 재료를 파는 문구·화방, 따뜻한 어묵국물과 떡볶이가 있는 학교앞 분식집.",
    tags: ["장소", "동네상점", "탐색"],
    refs: [
      { kind: "map", id: FH_MAP.pharmacy },
      { kind: "map", id: FH_MAP.stationery },
      { kind: "map", id: FH_MAP.bunsik },
    ],
    source: "동네 상점 3종 맵",
  },
  {
    id: "fh_place_station",
    type: "place",
    name: "지하철 한빛역",
    summary: "한빛시와 강변 불꽃축제를 잇는 지하철역. 대합실 물품보관함, 매점, 역무실 막차 연장 안내, 승강장까지 모두 열려 있다.",
    tags: ["장소", "지하철역", "탐색"],
    refs: [{ kind: "map", id: FH_MAP.station }],
    source: "한빛역 맵",
  },
  {
    id: "fh_place_cafe",
    type: "place",
    name: "카페 '커피공방'",
    summary: "도현 선배의 사촌 형이 운영하는 동네 로스터리 카페. 축제 음료 부스 시음·마감 보조로 용돈과 센스를 키울 수 있다.",
    tags: ["장소", "카페", "알바"],
    refs: [{ kind: "map", id: FH_MAP.cafe }],
    source: "카페 맵",
  },
  {
    id: "fh_place_konbini",
    type: "place",
    name: "우리마트",
    summary: "딸기 생크림 샌드위치, 참치마요 삼각김밥, 따뜻한 유자꿀차, 스파클러 등 간식을 파는 동네 마트. 저녁엔 채소라가 이모 가게를 돕는다.",
    tags: ["장소", "마트", "간식"],
    refs: [{ kind: "map", id: FH_MAP.konbini }],
    source: "우리마트 맵",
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
    summary: "9월 초 전학 와 이제 막 학교에 익숙해진 2학년 3반 학생. 반 대표 축제 준비위원이 되며 일주일간의 청춘을 달린다.",
    tags: ["인물", "주인공"],
    refs: [{ kind: "actor", id: "actor_hero" }],
    source: "주인공 설정",
  },
  {
    id: "fh_char_yuna",
    type: "character",
    name: "한유나",
    summary: "축제 준비위원장. 책임감이 강해 작년 부스 조명 실수를 혼자 만회하려 애쓴다. 딸기 생크림 샌드위치를 좋아한다.",
    tags: ["인물", "공략", "기획부"],
    source: "캐릭터 설정",
  },
  {
    id: "fh_char_dohyun",
    type: "character",
    name: "서도현",
    summary: "밴드부 3학년 기타리스트 선배. 느긋해 보이지만 졸업 전 음악을 계속할지 고민 중이다. 따뜻한 유자꿀차와 아메리카노를 좋아한다.",
    tags: ["인물", "공략", "밴드부"],
    source: "캐릭터 설정",
  },
  {
    id: "fh_char_sora",
    type: "character",
    name: "채소라",
    summary: "미술부원이자 저녁마다 이모네 우리마트를 돕는 동급생. 무심해 보이지만 포스터 색감 감각은 최고다. 참치마요 삼각김밥을 좋아한다.",
    tags: ["인물", "공략", "미술부"],
    source: "캐릭터 설정",
  },
  {
    id: "fh_char_minjae",
    type: "character",
    name: "강민재",
    summary: "2학년 3반 단짝. 시우가 전학 온 첫날부터 먼저 말을 걸어 준 분위기 메이커로, 축제 기간 내내 발 빠르게 소식을 물어다 준다.",
    tags: ["인물", "절친"],
    source: "캐릭터 설정",
  },
  {
    id: "fh_item_codex_sando",
    type: "item",
    name: "딸기 생크림 샌드위치",
    summary: "생크림과 제철 딸기가 꽉 찬 마트 베이커리 한정 간식. 당 떨어질 때 먹는 한유나의 최애다.",
    tags: ["선물", "한유나"],
    refs: [{ kind: "item", id: FH_ITEM.strawberrySando }],
    source: "우리마트",
  },
  {
    id: "fh_item_codex_onigiri",
    type: "item",
    name: "참치마요 삼각김밥",
    summary: "미술부 작업과 마트 저녁 일손 돕기 사이 허기를 달래 주는 채소라의 단골 간식이다.",
    tags: ["선물", "채소라"],
    refs: [{ kind: "item", id: FH_ITEM.tunaOnigiri }],
    source: "우리마트",
  },
  {
    id: "fh_item_codex_pick",
    type: "item",
    name: "따뜻한 유자꿀차",
    summary: "쌀쌀한 10월 강바람 속 노래와 기타 연습으로 칼칼한 목을 달래 주는 서도현 선배의 최애 음료.",
    tags: ["선물", "서도현"],
    refs: [{ kind: "item", id: FH_ITEM.guitarPick }],
    source: "우리마트",
  },
  {
    id: "fh_concept_loop",
    type: "concept",
    name: "D-7 × 3슬롯 청춘 루프",
    summary: "매일 아침·방과후·저녁 세 번의 시간 동안 대화, 간식 선물, 카페 보조, 축제 준비를 하며 7일 뒤 불꽃놀이 밤을 맞는다.",
    tags: ["규칙", "시간"],
    source: "게임 시스템",
  },
  {
    id: "fh_concept_jealousy",
    type: "concept",
    name: "D-4 중간 점검일 일정 겹침",
    summary: "4일차 방과후에 두 사람 이상과 가까워지면 같은 시각에 긴급 도움이 겹친다. 미처 못 간 상대는 D-5~D-6에 진심 어린 사과와 간식으로 마음을 풀 수 있다.",
    tags: ["이벤트", "분기"],
    visibility: "ai-hidden",
    source: "D-4 분기 설계",
  },
];

const RELATIONS: readonly CodexRelation[] = [
  { a: "fh_place_clubroom", b: "fh_place_hanbit_school", kind: "locatedIn" },
  { a: "fh_place_classroom", b: "fh_place_hanbit_school", kind: "locatedIn" },
  { a: "fh_place_rooftop", b: "fh_place_hanbit_school", kind: "locatedIn" },
  { a: "fh_place_gym", b: "fh_place_hanbit_school", kind: "locatedIn" },
  { a: "fh_place_apartment", b: "fh_place_downtown", kind: "locatedIn" },
  { a: "fh_place_cafe", b: "fh_place_downtown", kind: "locatedIn" },
  { a: "fh_place_konbini", b: "fh_place_downtown", kind: "locatedIn" },
  { a: "fh_place_arcade", b: "fh_place_downtown", kind: "locatedIn" },
  { a: "fh_place_shops", b: "fh_place_downtown", kind: "locatedIn" },
  { a: "fh_place_station", b: "fh_place_downtown", kind: "locatedIn" },
  { a: "fh_place_riverpark", b: "fh_place_downtown", kind: "custom", note: "동쪽 산책로로 연결" },
  { a: "fh_char_siwoo", b: "fh_place_apartment", kind: "locatedIn" },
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
        power: { present: false, note: "전투 대신 센스·배려·용기 세 가지 매력과 진심이 이야기를 움직인다." },
        gods: { present: false, note: "현실적인 현대 고교 생활." },
        death: { present: false, note: "청춘 일상·연애 시뮬레이션." },
        money: { present: true, note: "카페 '커피공방' 보조 알바로 용돈을 모아 우리마트에서 좋아하는 간식을 챙겨 줄 수 있다." },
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
      note: "축제 준비위원장 · 좋아하는 것: 딸기 생크림 샌드위치 · 책임감 강한 완벽주의자.",
      nameColor: "#ff7fa8",
    },
    {
      characterId: FH_CHAR_KEY.dohyun,
      displayName: "서도현",
      note: "밴드부 3학년 기타리스트 선배 · 좋아하는 것: 따뜻한 유자꿀차, 아메리카노.",
      nameColor: "#ffb35c",
    },
    {
      characterId: FH_CHAR_KEY.sora,
      displayName: "채소라",
      note: "미술부 & 우리마트 일손 돕기 · 좋아하는 것: 참치마요 삼각김밥 · 속정 깊은 츤데레.",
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
