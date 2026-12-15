/**
 * 아스트라 호라이즌: 여명의 등대(emerald-crown 데모)의 「이야기」 탭.
 *
 * 14개 전용 맵(다우닝 항구 → 해풍 들길 → 실바나 숲마을 & 별이슬 숲 → 신록의 온실 체육관 → 별모래 해식동굴 → 여명의 성소)과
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
  "아스트라 군도는 맑은 바다 위에 흩어진 섬들의 나라다. 항구 도시 다우닝 항구와 숲마을 실바나에서 사람과 몬스터는 함께 살아간다. 트레이너는 포획 구슬로 야생 몬스터와 동료가 되고, 기록은 별빛 도감에 남긴다.",
  "군도의 길잡이는 다우닝 항구 동쪽 부두에 선 여명의 등대다. 해마다 철새 여명의 날개 새떼가 등대 불빛을 따라 섬과 섬을 오가지만, 최근 등대가 깜빡이며 새들이 길을 잃기 시작했다.",
  "이야기는 다우닝 항구의 아침에 시작한다. 주인공 하늘은 오르비스 천문 연구소에서 천문박사에게 토리프·숯꼬미·아가핀 중 첫 파트너를 받고, 소꿉친구 나루와 첫 실전 승부를 겨룬다.",
  "1번 도로 해풍 들길에서는 밤막회사 정찰원이 등대 중계기를 회수하려는 현장을 마주친다. 실바나 숲마을과 서쪽 별이슬 숲에서 동료를 키운 뒤, 신록의 온실 체육관에서 2단 덩굴·가시 덤불 퍼즐을 풀고 관장 유림에게서 새잎 배지를 받는다.",
  "새잎 배지로 열린 별모래 해식동굴을 지나 여명의 성소에 오르면, 밤막회사 대표 무영이 별빛을 제단에 가두려 하고 있다. 무영을 꺾어 등대를 되살리면 수호 몬스터 아스트록이 별빛 속에 모습을 드러내고, 복구된 여명 아래서 나루와 마지막 승부를 겨루며 제1막이 마무리된다.",
].join("\n\n");

const ENTRIES: readonly CodexEntry[] = [
  {
    id: "ec_place_archipelago", type: "place", name: "아스트라 군도",
    summary: "바다 위에 흩어진 섬들의 군도. 여명의 등대가 길잡이가 되어 주고, 철새 여명의 날개가 오간다.",
    body: "다우닝 항구, 해풍 들길, 실바나 숲마을, 별이슬 숲, 별모래 해식동굴과 여명의 성소가 이어진다.",
    tags: ["장소", "세계"], source: "오프닝과 마을 대사",
  },
  {
    id: "ec_place_dawning_port", type: "place", name: "다우닝 항구",
    summary: "주인공 하늘의 고향 항구 도시. 부두와 돛배, 여명의 등대, 오르비스 천문 연구소가 있다.",
    body: "동쪽 방파제 끝에 빨간 줄무늬 여명의 등대가 서 있고, 광장 북동쪽 초록 지붕 건물이 오르비스 천문 연구소다.",
    tags: ["장소", "시작 마을"], refs: [{ kind: "map", id: MAP.port }, { kind: "event", id: "ev_port_lighthouse" }], source: "다우닝 항구 맵",
  },
  {
    id: "ec_place_lab", type: "place", name: "오르비스 천문 연구소",
    summary: "천문박사가 몬스터와 별빛을 연구하는 곳. 토리프·숯꼬미·아가핀 중 첫 파트너를 고른다.",
    body: "첫 파트너를 받은 직후 소꿉친구 나루와 첫 승부를 겨루고 포획 구슬을 얻는다.",
    tags: ["장소", "첫 동료"], refs: [{ kind: "map", id: MAP.lab }, { kind: "event", id: "ah_lab_professor" }], source: "연구소 이벤트",
  },
  {
    id: "ec_place_center", type: "place", name: "회복 센터",
    summary: "다우닝 항구와 실바나 숲마을에 있는 몬스터 치료소. 파티 전원의 HP와 PP를 회복한다.",
    tags: ["장소", "회복"], refs: [{ kind: "map", id: MAP.portCenter }, { kind: "map", id: MAP.silvanaCenter }], source: "회복 센터",
  },
  {
    id: "ec_place_route1", type: "place", name: "1번 도로 · 해풍 들길",
    summary: "다우닝 항구와 실바나 숲마을을 잇는 해안 들길. 풀숲 야생 조우와 밤막회사 정찰원 사건이 벌어진다.",
    body: "산책 소년 민준, 밤막회사 정찰원 도윤, 조련사 소라와 만나며 약초 아주머니에게 중간 회복을 받을 수 있다.",
    tags: ["장소", "도로"], refs: [{ kind: "map", id: MAP.route1 }, { kind: "event", id: "ev_r1_scout" }], source: "1번 도로",
  },
  {
    id: "ec_place_silvana", type: "place", name: "실바나 숲마을",
    summary: "온실 체육관과 꽃밭이 어우러진 숲마을. 서쪽 별이슬 숲과 북동쪽 별모래 해식동굴의 갈림길이다.",
    tags: ["장소", "두 번째 마을"], refs: [{ kind: "map", id: MAP.silvana }], source: "실바나 맵",
  },
  {
    id: "ec_place_woods", type: "place", name: "별이슬 숲",
    summary: "실바나 서쪽의 깊은 숲길. 풀 체육관 공략에 유용한 불꽃·벌레·비행 몬스터와 아스트록 비석이 있다.",
    tags: ["장소", "숲"], refs: [{ kind: "map", id: MAP.woods }, { kind: "event", id: "ev_woods_tablet" }], source: "별이슬 숲",
  },
  {
    id: "ec_place_gym", type: "place", name: "실바나 체육관 · 신록의 온실",
    summary: "관장 유림이 지키는 풀 타입 체육관. 새싹 돌 받침과 가시 덤불 2단 장치를 열어 안쪽 온실로 들어간다.",
    tags: ["장소", "체육관"], refs: [{ kind: "map", id: MAP.gym }, { kind: "event", id: "ah_gym_leader_yurim" }], source: "체육관 퍼즐",
  },
  {
    id: "ec_place_seacave", type: "place", name: "별모래 해식동굴",
    summary: "새잎 배지가 있어야 진입할 수 있는 해안 동굴. 등대 수맥이 흐르며 여명의 성소로 이어진다.",
    tags: ["장소", "던전"], refs: [{ kind: "map", id: MAP.seaCave }], source: "해식동굴",
  },
  {
    id: "ec_place_shrine", type: "place", name: "별모래 신전 · 여명의 성소",
    summary: "아스트라 군도의 등대 수맥이 모이는 고대 제단. 무영과의 결전과 나루와의 최종 승부가 펼쳐진다.",
    tags: ["장소", "최종 무대"], refs: [{ kind: "map", id: MAP.shrine }, { kind: "event", id: "ah_shrine_muyeong" }], source: "여명의 성소",
  },
  {
    id: "ec_faction_nightcurtain", type: "faction", name: "밤막회사",
    summary: "대표 무영이 이끄는 조직. 별빛을 한곳에 모아 통제된 질서를 만들려 한다.",
    tags: ["세력", "악역"], refs: [{ kind: "event", id: "ah_shrine_muyeong" }], source: "정찰원·무영 대사",
  },
  {
    id: "ec_char_hero", type: "character", name: "하늘",
    summary: "다우닝 항구에서 첫 파트너를 만나 등대의 빛을 되찾는 젊은 트레이너.",
    tags: ["인물", "주인공"], refs: [{ kind: "actor", id: "actor_hero" }], source: "주인공",
  },
  {
    id: "ec_char_mom", type: "character", name: "엄마",
    summary: "주인공의 어머니. 여행 출발 날 회복약을 챙겨 주고, 포획 구슬이 떨어지면 비상용을 건넨다.",
    tags: ["인물", "가족"], refs: [{ kind: "event", id: "ah_home_mom" }], source: "우리 집",
  },
  {
    id: "ec_char_professor", type: "character", name: "천문박사",
    summary: "오르비스 천문 연구소장. 세 스타터 중 첫 파트너를 맡기고 등대 조사를 부탁한다.",
    tags: ["인물", "안내자"], refs: [{ kind: "event", id: "ah_lab_professor" }], source: "연구소",
  },
  {
    id: "ec_char_naru", type: "character", name: "나루",
    summary: "같은 항구 출신 소꿉친구 라이벌. 볼트온과 함께 여행하며 여명의 성소에서 마지막 승부를 겨룬다.",
    tags: ["인물", "라이벌"], refs: [{ kind: "event", id: "ah_lab_rival" }, { kind: "event", id: "ah_shrine_naru" }], source: "라이벌 이벤트",
  },
  {
    id: "ec_char_yurim", type: "character", name: "유림",
    summary: "실바나 체육관의 풀 타입 관장. 파트너와의 신뢰를 시험하고 새잎 배지를 수여한다.",
    tags: ["인물", "관장"], refs: [{ kind: "event", id: "ah_gym_leader_yurim" }], source: "실바나 체육관",
  },
  {
    id: "ec_char_muyeong", type: "character", name: "무영",
    summary: "밤막회사 대표. 빛을 독점해 질서를 세우려다 주인공에게 패한 뒤 군도를 다시 걷기로 한다.",
    tags: ["인물", "악역"], refs: [{ kind: "event", id: "ah_shrine_muyeong" }], source: "여명의 성소",
  },
  {
    id: "ec_mon_astralhart", type: "concept", name: "수호자 아스트록",
    summary: "등대의 빛이 되살아날 때 별모래 성소에 내려오는 전설의 풀·고스트 수호 몬스터.",
    tags: ["몬스터", "전설"], visibility: "ai-hidden", refs: [{ kind: "map", id: MAP.shrine }], source: "별이슬 숲 비석 및 성소 컷신",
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
  { a: "ec_place_seacave", b: "ec_place_silvana", kind: "custom", note: "새잎 배지 획득 후 개방" },
  { a: "ec_place_shrine", b: "ec_place_seacave", kind: "custom", note: "해식동굴 북쪽 사다리 너머" },
  { a: "ec_char_hero", b: "ec_place_dawning_port", kind: "locatedIn" },
  { a: "ec_char_professor", b: "ec_place_lab", kind: "locatedIn" },
  { a: "ec_char_yurim", b: "ec_place_gym", kind: "locatedIn" },
  { a: "ec_char_muyeong", b: "ec_place_shrine", kind: "locatedIn" },
  { a: "ec_char_muyeong", b: "ec_faction_nightcurtain", kind: "memberOf" },
  { a: "ec_char_hero", b: "ec_char_naru", kind: "custom", note: "소꿉친구 라이벌" },
  { a: "ec_mon_astralhart", b: "ec_place_shrine", kind: "locatedIn" },
];

const PROFILES = [
  { characterId: "ec_professor", displayName: "천문박사", note: "오르비스 천문 연구소장. 첫 파트너와 등대 조사를 맡긴다.", nameColor: "#3f7c85" },
  { characterId: "ec_naru", displayName: "나루", note: "다우닝 항구의 소꿉친구 라이벌. 여명의 성소에서 최종 승부를 겨룬다.", nameColor: "#d9a432" },
  { characterId: "ec_yurim", displayName: "유림", note: "실바나 체육관 관장. 풀 타입 전문가.", nameColor: "#4f9a56" },
  { characterId: "ec_muyeong", displayName: "무영", note: "밤막회사 대표. 별빛을 독점하려다 패배한다.", nameColor: "#6b5a9e" },
  { characterId: "ec_mom", displayName: "엄마", note: "다우닝 항구에서 주인공을 응원하는 어머니.", nameColor: "#c8667f" },
  { characterId: "ec_center_staff", displayName: "센터 직원", note: "회복 센터에서 몬스터 파티를 치료한다.", nameColor: "#4a9bb5" },
] as const;

export function applyEmeraldCrownLore(project: Project, exec: LoreExec = loreExec): void {
  exec(project, "set_world_canon", {
    canon: {
      name: "아스트라 호라이즌: 여명의 등대",
      premise: "깜빡이는 여명의 등대를 되살리기 위해 다우닝 항구에서 출발한 트레이너가 첫 파트너와 함께 실바나 체육관, 별모래 해식동굴, 여명의 성소를 돌파하는 몬스터 수집 RPG 제1막.",
      tones: ["hopeful", "slice", "fairytale"],
      era: "바다와 등대, 별빛이 공존하는 섬나라 현대 판타지",
      techCeiling: "포획 구슬·별빛 도감·회복 센터",
      absences: ["전쟁", "유혈 폭력"],
      laws: {
        power: { present: true, note: "몬스터의 속성 기술과 별빛 수맥의 공명." },
        gods: { present: false, note: "수호 몬스터 아스트록의 전설만 전해진다." },
        death: { present: false, note: "쓰러진 몬스터는 회복 센터에서 치료한다." },
        money: { present: true, note: "도구점에서 구슬과 회복 도구를 거래한다." },
      },
      body: CANON_BODY,
      status: "canon",
    },
  });

  writeCodex(project, exec, ENTRIES, RELATIONS);

  for (const profile of PROFILES) {
    exec(project, "upsert_character_profile", {
      characterId: profile.characterId,
      profile: {
        displayName: profile.displayName,
        note: profile.note,
        dialogue: { nameColor: profile.nameColor },
      },
    });
  }
}
