/**
 * 『첫사랑: 10년 전의 주파수』 이야기 탭(세계 개요·설정집·인물) 저작.
 *
 * 풀 도트 감성 기억 탐색 어드벤처 리부트 판본의 실제 맵·이벤트·아이템 ID에 맞춰 기록한다.
 */
import { loreExec, writeCodex, type CodexEntry, type CodexRelation, type LoreExec } from "./loreKit";
import type { Project } from "@/project/types";

const MAP = {
  platformAm: "fl_platform_am",
  platformPm: "fl_platform_pm",
  street: "fl_street",
  streetPm: "fl_street_pm",
  office: "fl_office",
  officePm: "fl_office_pm",
  rooftop: "fl_rooftop",
  konbini: "fl_konbini",
  broadcast: "fl_broadcast",
} as const;

const CANON_BODY = [
  "한결선 한결역 맞은편 유리 건물 늘봄 빌딩 7층에 서른 명 남짓한 앱 회사 스튜디오 늘봄이 있다. 프로덕트팀은 밤 10시에 익명 사연 하나와 노래 한 곡을 들려주는 라디오 앱 「하루끝」을 만든다.",
  "신입 UX 디자이너 윤서하는 첫 출근 날 횡단보도에서 부딪힌 남자를 사무실에서 사수로 소개받는다. 그는 10년 전 성하고등학교 방송부 선배 강지후였지만, 처음 보는 사람처럼 인사한다.",
  "서하는 사무실과 회사 앞 거리, 편의점, 노을 지는 옥상을 직접 탐색하며 94.3MHz 녹음 테이프, 옥상 비상문 열쇠, 바나나우유 영수증 같은 기억의 조각을 모은다.",
  "94.3MHz 테이프를 계기로 10년 전 성하고등학교 방송실의 기억 속으로 들어가 주파수를 맞추면, 전학 때문에 방송되지 못했던 마지막 사연과 지후의 답장이 드러난다.",
  "금요일 밤, 지후가 부산행 21시 40분 막차로 떠난다는 사실을 알게 된 서하가 어떤 선택을 내리고 얼마나 많은 기억을 되찾았느냐에 따라 세 가지 도트 엔딩으로 이야기가 갈린다.",
].join("\n\n");

const ENTRIES: readonly CodexEntry[] = [
  {
    id: "fl-place-station", type: "place", name: "한결역 승강장",
    summary: "월요일 첫 출근이 시작되고, 금요일 밤 21시 40분 부산행 막차가 떠나는 승강장.",
    tags: ["장소", "시작"], refs: [{ kind: "map", id: MAP.platformAm }, { kind: "map", id: MAP.platformPm }], source: "한결역 맵",
  },
  {
    id: "fl-place-street", type: "place", name: "늘봄 빌딩 앞 거리",
    summary: "한결역과 늘봄 빌딩, 편의점을 잇는 50×50 한국 도심 거리.",
    tags: ["장소"], refs: [{ kind: "map", id: MAP.street }, { kind: "map", id: MAP.streetPm }], source: "도심 거리 맵",
  },
  {
    id: "fl-place-office", type: "place", name: "스튜디오 늘봄 7층 사무실",
    summary: "프로덕트팀 자리, 탕비실, 화이트보드, 옥상 비상계단이 있는 탐색 허브.",
    tags: ["장소", "회사"],
    refs: [{ kind: "map", id: MAP.office }, { kind: "map", id: MAP.officePm }, { kind: "event", id: "ev_fl_whiteboard" }, { kind: "event", id: "ev_fl_jihu_desk" }],
    source: "사무실 맵",
  },
  {
    id: "fl-place-konbini", type: "place", name: "회사 앞 편의점",
    summary: "지후가 매주 1+1 바나나우유를 사 가는 편의점. 바나나우유 영수증 단서가 놓여 있다.",
    tags: ["장소", "단서"], refs: [{ kind: "map", id: MAP.konbini }, { kind: "event", id: "ev_fl_cooler" }], source: "편의점 맵",
  },
  {
    id: "fl-place-rooftop", type: "place", name: "늘봄 빌딩 옥상",
    summary: "황동 열쇠(R)로 계단실 문을 열어 올라가는 노을 옥상. 지후와 10년 만의 진심을 마주한다.",
    tags: ["장소", "옥상"], refs: [{ kind: "map", id: MAP.rooftop }, { kind: "event", id: "ev_fl_jihu_roof" }], source: "옥상 맵",
  },
  {
    id: "fl-place-broadcast", type: "place", name: "성하고등학교 방송실",
    summary: "10년 전 겨울의 기억 공간. 94.3MHz 주파수를 맞추면 잠긴 사연함이 열린다.",
    tags: ["장소", "과거", "퍼즐"], refs: [{ kind: "map", id: MAP.broadcast }, { kind: "event", id: "ev_fl_bc_booth" }, { kind: "event", id: "ev_fl_mailbox" }], source: "방송실 맵",
  },
  {
    id: "fl-faction-neulbom", type: "faction", name: "스튜디오 늘봄",
    summary: "감성 라디오 사연 앱 「하루끝」을 개발하는 작은 스타트업.",
    tags: ["회사"], refs: [{ kind: "map", id: MAP.office }], source: "사무실 대사",
  },
  {
    id: "fl-char-seoha", type: "character", name: "윤서하",
    summary: "신입 UX 디자이너이자 주인공. 10년 전 필명 「바나나우유」로 매주 사연을 보냈다.",
    tags: ["인물", "주인공"], refs: [{ kind: "actor", id: "actor_hero" }], source: "주인공",
  },
  {
    id: "fl-char-jihu", type: "character", name: "강지후",
    summary: "개발 4년 차 선임이자 10년 전 성하고 방송부 선배. 금요일 밤 부산 지사로 떠날 예정이다.",
    tags: ["인물", "첫사랑"], refs: [{ kind: "event", id: "ev_fl_jihu_roof" }, { kind: "event", id: "ev_fl_p_jihu" }], source: "옥상·승강장",
  },
  {
    id: "fl-char-minho", type: "character", name: "차민호",
    summary: "입사 동기 백엔드 신입. 탕비실 선반에서 94.3MHz 카세트테이프를 발견해 건넨다.",
    tags: ["인물", "동료"], refs: [{ kind: "event", id: "ev_fl_minho" }], source: "탕비실",
  },
  {
    id: "fl-char-lead", type: "character", name: "오정민",
    summary: "프로덕트팀 팀장. 지후의 부산 발령 소식을 조심스럽게 귀띔한다.",
    tags: ["인물", "동료"], refs: [{ kind: "event", id: "ev_fl_lead" }], source: "사무실",
  },
  {
    id: "fl-item-tape", type: "item", name: "녹음 테이프 · 94.3MHz",
    summary: "성하고 방송부 금요일 점심 시그널이 담긴 카세트테이프. 기억 다이브의 열쇠다.",
    tags: ["기억 조각"], refs: [{ kind: "item", id: "item_fl_tape" }], source: "탕비실 탐색",
  },
  {
    id: "fl-secret-letter", type: "item", name: "부치지 못한 마지막 사연",
    summary: "10년 전 겨울 본명으로 적었던 마지막 사연과 봉투 뒷면에 남은 지후의 답장.",
    tags: ["기억 조각", "비밀"], visibility: "ai-hidden", refs: [{ kind: "item", id: "item_fl_letter" }], source: "방송실 퍼즐",
  },
];

const RELATIONS: readonly CodexRelation[] = [
  { a: "fl-place-office", b: "fl-place-street", kind: "locatedIn" },
  { a: "fl-place-konbini", b: "fl-place-street", kind: "locatedIn" },
  { a: "fl-place-rooftop", b: "fl-place-office", kind: "locatedIn" },
  { a: "fl-char-seoha", b: "fl-faction-neulbom", kind: "memberOf" },
  { a: "fl-char-jihu", b: "fl-faction-neulbom", kind: "memberOf" },
  { a: "fl-char-minho", b: "fl-faction-neulbom", kind: "memberOf" },
  { a: "fl-char-lead", b: "fl-faction-neulbom", kind: "memberOf" },
  { a: "fl-char-seoha", b: "fl-char-jihu", kind: "knows", note: "10년 전 방송부 선후배이자 현재 사수·신입" },
  { a: "fl-item-tape", b: "fl-place-broadcast", kind: "causedBy", note: "94.3MHz 기억 다이브를 여는 매개" },
  { a: "fl-secret-letter", b: "fl-place-broadcast", kind: "locatedIn" },
];

const PROFILES = [
  { characterId: "fl_seoha", displayName: "서하", note: "신입 UX 디자이너. 10년 전 방송부 사연의 주인공.", nameColor: "#b884e6" },
  { characterId: "fl_jihu", displayName: "지후", note: "개발 선임이자 10년 전 방송부 선배.", nameColor: "#6da6e8" },
  { characterId: "fl_minho", displayName: "민호", note: "밝은 성격의 백엔드 입사 동기.", nameColor: "#e6b85c" },
  { characterId: "fl_lead", displayName: "오 팀장", note: "프로덕트팀을 이끄는 차분한 팀장.", nameColor: "#63b39f" },
] as const;

export function applyFirstLoveLore(project: Project, exec: LoreExec = loreExec): void {
  exec(project, "set_world_canon", {
    canon: {
      name: "첫사랑: 10년 전의 주파수",
      premise: "첫 출근 날 10년 전 방송부 첫사랑을 사수로 다시 만난 신입 디자이너가 도심과 사무실, 기억 속 방송실을 탐색해 5개의 기억 조각을 되찾는 풀 도트 감성 어드벤처.",
      tones: ["slice", "hopeful"],
      era: "현대 한국 도심(한결역·늘봄 빌딩)과 10년 전 고등학교 방송실",
      techCeiling: "스마트폰 앱·카세트테이프·교내 라디오 송출기",
      absences: ["판타지 마법", "전투 폭력"],
      laws: {
        power: { present: false, note: "초자연 능력 대신 물건에 깃든 기억 회상으로 과거를 탐색한다." },
        gods: { present: false, note: "일상 현대극." },
        death: { present: false, note: "이별과 재회의 정서만 다룬다." },
        money: { present: true, note: "일상적인 직장인과 편의점 경제." },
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
