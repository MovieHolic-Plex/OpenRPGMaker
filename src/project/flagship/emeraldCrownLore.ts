/**
 * 『아스트라 호라이즌』 (emerald-crown 데모)의 「이야기」 탭.
 *
 * 14개 맵(물결항구 → 1번 도로 바람언덕 → 솔바람 마을 & 반딧불 숲 → 솔바람 체육관 → 파도 동굴 → 하늘곶 유적)과
 * 실제 이벤트/인물 ID에 맞춘 정본 세계관·백과·인물 프로필을 기록한다.
 */
import type { Project } from "@/project/types";
import { loreExec, writeCodex, type CodexEntry, type CodexRelation, type LoreExec } from "./loreKit";

const MAP = {
  port: "ah_dawning_port",
  home1f: "ah_home_1f",
  portCenter: "ah_dawning_center",
  lab: "ah_orbis_lab",
  route1: "ah_route1",
  silvana: "ah_silvana_town",
  silvanaCenter: "ah_silvana_center",
  woods: "ah_whisper_woods",
  gym: "ah_silvana_gym",
  seaCave: "ah_starsand_cave",
  shrine: "ah_starlight_shrine",
} as const;

const CANON_BODY = [
  "아스트라 제도는 바다와 바람이 어우러진 섬들의 고장이다. 물결항구와 솔바람 마을 곳곳에서 사람과 몬스터가 파트너로 함께 지내며, 트레이너는 캡처볼로 동료를 모아 아스트라 도감을 채우고 체육관 배지에 도전한다.",
  "모험은 물결항구의 아침에 시작한다. 주인공 하늘은 한별 박사의 연구소에서 토리프·숯꼬미·아가핀 중 첫 파트너를 고르고, 주인공 스타터의 약점을 찌르는 파트너를 고른 소꿉친구 라이벌 나루와 첫 배틀을 치른다.",
  "1번 도로 바람언덕에서는 물결항구 등대 중계기를 몰래 뜯어 가려는 악당 조직 이클립스단 조무래기와 마주친다. 솔바람 마을에서 나루와 스파링을 겨루고, 서쪽 반딧불 숲에서 불꽃·비행 동료를 보강한 뒤, 솔바람 체육관의 2단 덩굴·가시 퍼즐을 뚫고 관장 유림에게서 리프 배지를 얻는다.",
  "리프 배지로 열린 파도 동굴을 지나 하늘곶 유적에 오르면 이클립스단 단장 무영이 유적 에너지를 독점하려 하고 있다. 무영을 꺾어 항구 등대를 되살리면 전설의 몬스터 아스트록이 모습을 드러내고, 진화한 에이스를 앞세운 나루와 최종 라이벌전을 치르며 제1막이 마무리된다.",
].join("\n\n");

const ENTRIES: readonly CodexEntry[] = [
  {
    id: "ec_place_archipelago", type: "place", name: "아스트라 제도",
    summary: "바다와 바람이 가득한 섬들의 고장. 물결항구와 솔바람 마을, 하늘곶 유적이 이어져 있다.",
    body: "물결항구, 1번 도로 바람언덕, 솔바람 마을, 반딧불 숲, 파도 동굴과 하늘곶 유적이 한 여정으로 연결된다.",
    tags: ["장소", "세계"], source: "오프닝과 마을 표지판",
  },
  {
    id: "ec_place_dawning_port", type: "place", name: "물결항구",
    summary: "주인공 하늘의 고향 항구 마을. 한별 연구소, 몬스터 센터, 프렌들리숍, 빨간 줄무늬 등대가 있다.",
    body: "동쪽 부두에 물결항구 등대가 서 있고, 광장 북동쪽 초록 지붕 건물이 한별 연구소다.",
    tags: ["장소", "시작 마을"], refs: [{ kind: "map", id: MAP.port }, { kind: "event", id: "ev_port_lighthouse" }], source: "물결항구 맵",
  },
  {
    id: "ec_place_lab", type: "place", name: "한별 연구소",
    summary: "한별 박사가 몬스터를 연구하는 곳. 토리프·숯꼬미·아가핀 중 첫 파트너와 도감을 받는다.",
    body: "첫 파트너를 고르면 나루가 상성 카운터 스타터로 곧장 첫 배틀을 걸어온다.",
    tags: ["장소", "첫 파트너"], refs: [{ kind: "map", id: MAP.lab }, { kind: "event", id: "ah_lab_professor" }], source: "연구소 이벤트",
  },
  {
    id: "ec_place_center", type: "place", name: "몬스터 센터",
    summary: "물결항구와 솔바람 마을에 있는 무료 회복소. 간호사 치료와 한별 박사의 PC 보관함을 쓸 수 있다.",
    tags: ["장소", "회복", "PC"], refs: [{ kind: "map", id: MAP.portCenter }, { kind: "map", id: MAP.silvanaCenter }], source: "몬스터 센터",
  },
  {
    id: "ec_place_route1", type: "place", name: "1번 도로 · 바람언덕",
    summary: "물결항구와 솔바람 마을을 잇는 들길. 풀숲 야생 조우와 이클립스단 조무래기 사건이 벌어진다.",
    body: "반바지 꼬마 민준, 이클립스단 조무래기 도윤, 피크닉 걸 소라, 약초 할머니가 기다린다.",
    tags: ["장소", "도로"], refs: [{ kind: "map", id: MAP.route1 }, { kind: "event", id: "ev_r1_scout" }], source: "1번 도로",
  },
  {
    id: "ec_place_silvana", type: "place", name: "솔바람 마을",
    summary: "유리 온실 체육관이 있는 초록빛 마을. 나루와의 중간 스파링과 반딧불 숲·파도 동굴 갈림길이 있다.",
    tags: ["장소", "두 번째 마을"], refs: [{ kind: "map", id: MAP.silvana }], source: "솔바람 마을 맵",
  },
  {
    id: "ec_place_woods", type: "place", name: "반딧불 숲",
    summary: "솔바람 마을 서쪽의 깊은 숲. 풀 체육관 공략에 유리한 불꽃·벌레·비행 몬스터와 불꽃의 돌이 있다.",
    tags: ["장소", "숲"], refs: [{ kind: "map", id: MAP.woods }, { kind: "event", id: "ev_woods_tablet" }], source: "반딧불 숲",
  },
  {
    id: "ec_place_gym", type: "place", name: "솔바람 체육관",
    summary: "관장 유림이 지키는 풀 타입 체육관. 덩굴 스위치와 가시 덤불 2단 퍼즐을 풀고 리프 배지에 도전한다.",
    tags: ["장소", "체육관"], refs: [{ kind: "map", id: MAP.gym }, { kind: "event", id: "ah_gym_leader_yurim" }], source: "체육관 퍼즐",
  },
  {
    id: "ec_place_seacave", type: "place", name: "파도 동굴",
    summary: "리프 배지가 있어야 들어갈 수 있는 해안 동굴. 이클립스단 경비를 뚫고 하늘곶 유적으로 오른다.",
    tags: ["장소", "던전"], refs: [{ kind: "map", id: MAP.seaCave }], source: "파도 동굴",
  },
  {
    id: "ec_place_shrine", type: "place", name: "하늘곶 유적",
    summary: "항구 등대의 에너지가 모이는 절벽 유적. 이클립스단 단장 무영과 라이벌 나루의 최종전이 펼쳐진다.",
    tags: ["장소", "최종 무대"], refs: [{ kind: "map", id: MAP.shrine }, { kind: "event", id: "ah_shrine_muyeong" }], source: "하늘곶 유적",
  },
  {
    id: "ec_faction_eclipse", type: "faction", name: "이클립스단",
    summary: "단장 무영이 이끄는 악당 조직. 등대 중계기와 하늘곶 유적 에너지를 빼앗아 제도를 지배하려 한다.",
    tags: ["세력", "악당"], refs: [{ kind: "event", id: "ah_shrine_muyeong" }], source: "조무래기·무영 대사",
  },
  {
    id: "ec_char_hero", type: "character", name: "하늘",
    summary: "물결항구 출신 신입 트레이너. 첫 파트너와 함께 배지를 따고 이클립스단의 음모를 막는다.",
    tags: ["인물", "주인공"], refs: [{ kind: "actor", id: "actor_hero" }], source: "주인공",
  },
  {
    id: "ec_char_mom", type: "character", name: "엄마",
    summary: "주인공의 엄마. 출발 날 러닝 슈즈와 상처약을 챙겨 주고, 집에 들르면 언제든 공짜로 회복시켜 준다.",
    tags: ["인물", "가족"], refs: [{ kind: "event", id: "ah_home_mom" }], source: "우리 집",
  },
  {
    id: "ec_char_professor", type: "character", name: "한별 박사",
    summary: "유쾌하고 살짝 덜렁대는 한별 연구소 소장. 첫 파트너와 아스트라 도감, PC 보관함을 제공한다.",
    tags: ["인물", "박사"], refs: [{ kind: "event", id: "ah_lab_professor" }], source: "연구소",
  },
  {
    id: "ec_char_naru", type: "character", name: "나루",
    summary: "하늘의 소꿉친구 라이벌. 주인공 스타터의 약점을 찌르는 파트너를 골라 3차례에 걸쳐 뜨겁게 겨룬다.",
    tags: ["인물", "라이벌"], refs: [{ kind: "event", id: "ah_lab_rival" }, { kind: "event", id: "ah_shrine_naru" }], source: "라이벌 이벤트",
  },
  {
    id: "ec_char_yurim", type: "character", name: "유림",
    summary: "솔바람 체육관의 풀 타입 관장. 털털하고 날카로운 배틀 감각을 지녔으며 리프 배지를 수여한다.",
    tags: ["인물", "관장"], refs: [{ kind: "event", id: "ah_gym_leader_yurim" }], source: "솔바람 체육관",
  },
  {
    id: "ec_char_muyeong", type: "character", name: "무영",
    summary: "이클립스단 단장. 하늘곶 유적 에너지를 독점하려다 하늘에게 패하고 철수한다.",
    tags: ["인물", "악당 보스"], refs: [{ kind: "event", id: "ah_shrine_muyeong" }], source: "하늘곶 유적",
  },
  {
    id: "ec_mon_astralhart", type: "concept", name: "아스트록",
    summary: "등대 불빛이 되살아날 때 하늘곶 유적에 나타나는 전설의 풀·고스트 몬스터.",
    tags: ["몬스터", "전설"], visibility: "ai-hidden", refs: [{ kind: "map", id: MAP.shrine }], source: "반딧불 숲 비석·유적 컷신",
  },
];

const RELATIONS: readonly CodexRelation[] = [
  { a: "ec_place_dawning_port", b: "ec_place_archipelago", kind: "locatedIn" },
  { a: "ec_place_silvana", b: "ec_place_archipelago", kind: "locatedIn" },
  { a: "ec_place_shrine", b: "ec_place_archipelago", kind: "locatedIn" },
  { a: "ec_place_lab", b: "ec_place_dawning_port", kind: "locatedIn" },
  { a: "ec_place_center", b: "ec_place_dawning_port", kind: "locatedIn" },
  { a: "ec_place_gym", b: "ec_place_silvana", kind: "locatedIn" },
  { a: "ec_place_woods", b: "ec_place_silvana", kind: "custom", note: "서쪽 숲길로 연결" },
  { a: "ec_place_seacave", b: "ec_place_silvana", kind: "custom", note: "리프 배지 획득 후 개방" },
  { a: "ec_place_shrine", b: "ec_place_seacave", kind: "custom", note: "파도 동굴 북쪽 사다리 너머" },
  { a: "ec_char_hero", b: "ec_place_dawning_port", kind: "locatedIn" },
  { a: "ec_char_professor", b: "ec_place_lab", kind: "locatedIn" },
  { a: "ec_char_yurim", b: "ec_place_gym", kind: "locatedIn" },
  { a: "ec_char_muyeong", b: "ec_place_shrine", kind: "locatedIn" },
  { a: "ec_char_muyeong", b: "ec_faction_eclipse", kind: "memberOf" },
  { a: "ec_char_hero", b: "ec_char_naru", kind: "custom", note: "소꿉친구 라이벌" },
  { a: "ec_mon_astralhart", b: "ec_place_shrine", kind: "locatedIn" },
];

const PROFILES = [
  { characterId: "ec_professor", displayName: "한별 박사", note: "한별 연구소 소장. 첫 파트너와 도감을 건네준다.", nameColor: "#3f7c85" },
  { characterId: "ec_naru", displayName: "나루", note: "물결항구 소꿉친구 라이벌. 상성 파트너로 3번 대결한다.", nameColor: "#d9a432" },
  { characterId: "ec_yurim", displayName: "유림", note: "솔바람 체육관 관장. 풀 타입 전문가.", nameColor: "#4f9a56" },
  { characterId: "ec_muyeong", displayName: "무영", note: "이클립스단 단장. 하늘곶 유적의 최종 보스.", nameColor: "#6b5a9e" },
  { characterId: "ec_mom", displayName: "엄마", note: "물결항구에서 하늘을 응원하는 엄마.", nameColor: "#c8667f" },
  { characterId: "ec_center_staff", displayName: "센터 직원", note: "몬스터 센터에서 파티를 무료로 회복해 준다.", nameColor: "#4a9bb5" },
] as const;

export function applyEmeraldCrownLore(project: Project, exec: LoreExec = loreExec): void {
  exec(project, "set_world_canon", {
    canon: {
      name: "아스트라 호라이즌",
      premise: "물결항구에서 첫 파트너를 받은 신입 트레이너 하늘이 라이벌 나루와 경쟁하고, 솔바람 체육관 리프 배지를 따내며 이클립스단의 음모를 막는 정통 몬스터 수집 RPG 제1막.",
      tones: ["hopeful", "slice", "fairytale"],
      era: "바다와 섬, 몬스터 센터가 공존하는 현대 어드벤처",
      techCeiling: "캡처볼·아스트라 도감·PC 보관함·몬스터 센터",
      absences: ["전쟁", "유혈 폭력"],
      laws: {
        power: { present: true, note: "몬스터의 타입 상성과 진화, 특성이 승부를 가른다." },
        gods: { present: false, note: "전설의 몬스터 아스트록의 이야기만 전해진다." },
        death: { present: false, note: "쓰러진 몬스터는 몬스터 센터에서 회복한다." },
        money: { present: true, note: "프렌들리숍에서 캡처볼과 상처약을 거래한다." },
      },
      body: CANON_BODY,
      status: "canon",
    },
  });

  writeCodex(project, exec, ENTRIES, RELATIONS);

  for (const profile of PROFILES) {
    exec(project, "upsert_character_profile", {
      characterId: profile.characterId,
      profile: { displayName: profile.displayName, note: profile.note, nameColor: profile.nameColor },
    });
  }
}
