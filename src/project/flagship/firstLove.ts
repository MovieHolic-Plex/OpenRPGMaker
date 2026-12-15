/**
 * 『첫사랑: 10년 전의 주파수』 — 풀 도트 감성 기억 탐색 어드벤처 (ID: first-love).
 *
 * 고해상도 AI CG와 일직선 자동 컷신 구조를 완전히 폐기하고, 16px 도트 화풍 하나로 통일한
 * 탐색·조사·퍼즐형 감성 스토리 RPG(To the Moon 결)로 전면 리부트했다.
 *
 * 플레이어 루프:
 *  - 한결역 → 50×50 한국 도심 거리 → 스튜디오 늘봄 7층 → 편의점 → 노을 옥상 → 10년 전 방송실(기억 다이브)
 *    → 금요일 밤 야근·막차 승강장까지 플레이어가 직접 걸어 다니며 5개의 「기억 조각」을 수집한다.
 *  - 방송실에서는 94.3MHz 주파수 조율 퍼즐과 changeTile 사연함 개방으로 10년 전 부치지 못한 사연을 되찾는다.
 *  - 수집한 기억 조각(var_fl_memories)과 솔직한 대화 선택(var_fl_bond)이 3종의 16px 도트 엔딩을 가른다.
 */
import { reviewedFaceIdForCharset } from "@/assets/reviewedCharsetFaces";
import { runTool } from "@/editor/tools/toolRunner";
import "@/editor/tools/toolRegistry";
import { createBlankProject } from "@/project/defaults";
import { DEFAULT_ACTOR_ID } from "@/project/defaults/constants";
import { normalizeItemRecord } from "@/project/databaseRecordModel";
import { enableGenreLock } from "@/project/genreLock";
import { deserialize, serialize } from "@/project/io";
import type { Command, Dir, GameEvent, GameMap, Project } from "@/project/types";
import { FLAGSHIP_BEAT_MANIFESTS } from "./beats";
import {
  bgm,
  caption,
  CAST,
  choices,
  clearTint,
  event,
  faceHero,
  fillListenerBusts,
  flash,
  ifCond,
  m2,
  memoryTint,
  page,
  playSe,
  say,
  setSw,
  setVar,
  shake,
  stageAtLeast,
  stopBgm,
  swOff,
  swOn,
  textAtBottom,
  think,
  transfer,
  voice,
  wait,
  walk,
} from "./firstLoveKit";
import { applyFirstLoveLore } from "./firstLoveLore";
import { buildFirstLoveMaps, FL_MAP, FL_TRAIN_CALL, FL_TRAIN_GO, nearestFree, type Cell } from "./firstLoveMaps";
import { buildFirstLoveOpening, buildFirstLoveOpeningStage } from "./firstLoveOpening";
import type { FlagshipDemoBuildResult } from "./types";

// ── 변수 · 스위치 · 핵심 기억 아이템 ─────────────────────────────────────
const V_MEM = "var_fl_memories";
const V_BOND = "var_fl_bond";
const JIHU_KEY = "jihu";

const SW = {
  opDone: "sw_fl_op_done",
  stationArrived: "sw_fl_station_arrived",
  streetBumped: "sw_fl_street_bumped",
  officeMet: "sw_fl_office_met",
  sawBoard: "sw_fl_saw_board",
  gotTape: "sw_fl_got_tape",
  gotRoofKey: "sw_fl_got_roofkey",
  gotReceipt: "sw_fl_got_receipt",
  roofUnlocked: "sw_fl_roof_unlocked",
  roofTalked: "sw_fl_roof_talked",
  bcEntered: "sw_fl_bc_entered",
  freqTuned: "sw_fl_freq_tuned",
  gotLetter: "sw_fl_got_letter",
  fridayNight: "sw_fl_friday_night",
  pmEntered: "sw_fl_pm_entered",
  gotTicket: "sw_fl_got_ticket",
  choseDinner: "sw_fl_chose_dinner",
  endA: "sw_fl_end_a",
  endB: "sw_fl_end_b",
  endC: "sw_fl_end_c",
} as const;

const ITEM = {
  tape: "item_fl_tape",
  roofKey: "item_fl_roofkey",
  receipt: "item_fl_receipt",
  letter: "item_fl_letter",
  ticket: "item_fl_ticket",
} as const;

const END_A = "end_fl_again";
const END_B = "end_fl_normal_late_reply";
const END_C = "end_fl_normal_team";

// ── 음악 · 효과음 (모두 CC0 번들) ────────────────────────────────────────
const BGM_OFFICE = "cc0-bgm-rtp-qui-001";
const BGM_ROOF = "cc0-bgm-rtp-rad-002";
const BGM_NIGHT = "cc0-bgm-rtp-pon-001";
const BGM_MEMORY = "cc0-bgm-rtp-rst-001";
const BGM_CONFESS = "cc0-bgm-rtp-mys-002";
const BGM_RAIN = "cc0-bgm-rtp-flt-017";
const BGM_HAPPY = "cc0-bgm-rtp-res-002";
const BGM_END_B = "cc0-bgm-rtp-flt-022";
const BGM_END_C = "cc0-bgm-rtp-mgv-004";

const SE_HEART = "cc0-se-orp-interface-interface3";
const SE_MEM = "cc0-se-ors-item-gem-02";
const SE_PAPER = "cc0-se-osx-paper-04";
const SE_CHIME = "cc0-se-osx-dishes-02";
const SE_DOOR = "cc0-se-orp-misc-random4";
const SE_CLICK = "cc0-se-osx-switch-01";
const SE_TRAIN = "cc0-se-orp-misc-random1";
const SE_PULSE = "easyrpg-sound-earth2";

function execTool(project: Project, name: string, args: Record<string, unknown>): { data?: unknown; summary?: string } {
  const ctx = { project, assistantRun: false };
  const res = runTool(ctx, name, args, { dryRun: false, advisory: false, commitLint: false, shareUnchangedMaps: true });
  if (!res.ok) throw new Error(`[first-love] ${name} failed: ${res.summary} ${JSON.stringify(res.issues ?? [])}`);
  Object.assign(project, ctx.project);
  return { data: res.data, summary: res.summary };
}

function addBond(n: number): Command[] {
  return [
    setVar(V_BOND, n >= 0 ? "+=" : "-=", Math.abs(n)),
    { kind: "changeFriendship", npcKey: JIHU_KEY, delta: n * 120 } as Command,
    ...(n > 0 ? [playSe(SE_HEART)] : []),
  ];
}

function collectMemory(itemId: string, flag: string, title: string, detail: string): Command[] {
  return [
    playSe(SE_MEM),
    flash("#ffe8b6", 280),
    m2("Particle Effect", { preset: "sparkle", target: "player", x: 0, y: 0, eventId: "", durationMs: 900, wait: false }),
    { kind: "changeItem", itemId, op: "+=", amount: 1 },
    setSw(flag, true),
    setVar(V_MEM, "+=", 1),
    ...caption(`기억 조각 획득 — 「${title}」\n${detail}`),
  ];
}

function add(map: GameMap, ...events: GameEvent[]): void {
  map.events.push(...events);
}

function door(
  id: string,
  at: Cell,
  go: Command[],
  blocked?: { readonly conds: Parameters<typeof page>[1]; readonly lines: Command[]; readonly back: Dir },
): GameEvent {
  if (!blocked) {
    return event(id, id, at, [page(`${id}_go`, [], go, { trigger: "playerTouch", priority: "same" })]);
  }
  return event(id, id, at, [
    page(`${id}_blocked`, [], [...blocked.lines, walk("@player", [blocked.back])], { trigger: "playerTouch", priority: "same" }),
    page(`${id}_go`, blocked.conds, go, { trigger: "playerTouch", priority: "same" }),
  ]);
}

function addMemoryItems(project: Project): void {
  const specs = [
    {
      id: ITEM.tape,
      name: "녹음 테이프 · 94.3MHz",
      description: "성하고 방송부 라벨이 붙은 카세트. 금요일 점심 시그널과 익명 사연이 담겨 있다.",
      icon: "cc0-jetrel-radio",
    },
    {
      id: ITEM.roofKey,
      name: "옥상 비상문 열쇠(R)",
      description: "늘봄 빌딩 7층 계단실에서 옥상으로 나가는 낡은 황동 열쇠.",
      icon: "cc0-jetrel-old-key",
    },
    {
      id: ITEM.receipt,
      name: "바나나우유 영수증",
      description: "매일 저녁 1+1 바나나우유를 사 간 기록. 10년 전 사연 필명이 아직 남아 있다.",
      icon: "cc0-jetrel-milk",
    },
    {
      id: ITEM.letter,
      name: "부치지 못한 마지막 사연",
      description: "10년 전 겨울, 처음으로 본명을 적어 넣었던 편지. 봉투 뒷면에 지후의 짧은 답장이 적혀 있다.",
      icon: "cc0-jetrel-letter",
    },
    {
      id: ITEM.ticket,
      name: "부산행 21:40 승차권",
      description: "금요일 밤 한결역에서 출발하는 마지막 열차표. 지후의 책상 서랍에 접혀 있었다.",
      icon: "cc0-jetrel-ticket",
    },
  ] as const;

  for (const spec of specs) {
    project.database.items.push(
      normalizeItemRecord({
        id: spec.id,
        name: spec.name,
        description: spec.description,
        type: "special",
        scope: "none",
        occasion: "never",
        occasionField: false,
        occasionBattle: false,
        consumable: false,
        price: 0,
        iconResourceId: spec.icon,
      }),
    );
  }
}

export function createFirstLoveFlagshipDemo(): FlagshipDemoBuildResult {
  const project = createBlankProject();
  project.meta.title = "첫사랑: 10년 전의 주파수";
  project.meta.author = "OPRN Flagship Studio";

  project.system.dialogueStyle = "pixel-cinematic";
  project.system.dialogueSpeed = 2;
  project.system.menuUiStyle = "pixel";
  project.system.actionCombat = { ...project.system.actionCombat, enabled: false };

  const hero = project.database.actors.find((a) => a.id === DEFAULT_ACTOR_ID)!;
  hero.name = "윤서하";
  hero.characterResourceId = CAST.seoha.resource;
  hero.characterIndex = CAST.seoha.index;
  hero.faceResourceId = reviewedFaceIdForCharset(CAST.seoha.resource, CAST.seoha.index) ?? hero.faceResourceId;

  addMemoryItems(project);

  // 맵 생성 (modern_city 50×50 거리 + jp_city 손 도트 실내 5종 + 야간/금요일 맵)
  const anchors = buildFirstLoveMaps(project, (name, args) => execTool(project, name, args));
  const mapPlatformAm = project.maps[FL_MAP.platformAm]!;
  const mapPlatformPm = project.maps[FL_MAP.platformPm]!;
  const mapStreet = project.maps[FL_MAP.street]!;
  const mapStreetPm = project.maps[FL_MAP.streetPm]!;
  const mapOffice = project.maps[FL_MAP.office]!;
  const mapOfficePm = project.maps[FL_MAP.officePm]!;
  const mapRooftop = project.maps[FL_MAP.rooftop]!;
  const mapKonbini = project.maps[FL_MAP.konbini]!;
  const mapBroadcast = project.maps[FL_MAP.broadcast]!;

  // 안 쓰는 시작 빈 맵·금요일 복제 맵은 정리해 9맵으로 유지 (스타일 잠금 준수)
  delete project.maps["map_blank_start"];
  delete project.maps[FL_MAP.officeFri];

  // BGM 배치
  mapPlatformAm.bgm = { mode: "custom", resourceId: BGM_OFFICE };
  mapStreet.bgm = { mode: "custom", resourceId: BGM_OFFICE };
  mapOffice.bgm = { mode: "custom", resourceId: BGM_OFFICE };
  mapKonbini.bgm = { mode: "custom", resourceId: BGM_NIGHT };
  mapRooftop.bgm = { mode: "custom", resourceId: BGM_ROOF };
  mapBroadcast.bgm = { mode: "custom", resourceId: BGM_MEMORY };
  mapOfficePm.bgm = { mode: "custom", resourceId: BGM_NIGHT };
  mapStreetPm.bgm = { mode: "custom", resourceId: BGM_RAIN };
  mapPlatformPm.bgm = { mode: "custom", resourceId: BGM_CONFESS };

  // ── 1) 한결역 승강장 · 아침 (fl_platform_am) ──────────────────────────
  add(
    mapPlatformAm,
    event("ev_fl_start_intro", "첫 출근 아침", anchors.platform.arrive, [
      page(
        "p_start",
        [swOff(SW.stationArrived)],
        [
          textAtBottom(),
          playSe(SE_CHIME),
          ...caption("월요일 오전 8시 41분, 한결역 승강장."),
          ...think("오늘부터 작은 앱 회사 「스튜디오 늘봄」의 신입 UX 디자이너다.\n동쪽 계단으로 올라가 맞은편 늘봄 빌딩으로 출근하자."),
          setSw(SW.stationArrived, true),
        ],
        { trigger: "auto", priority: "below" },
      ),
    ]),
    event("ev_fl_station_poster", "역내 광고판", nearestFree(project, mapPlatformAm, { x: 24, y: 4 }), [
      page("p_poster", [], [
        ...caption("승강장 광고판: 『밤 10시, 하루 끝의 사연 한 통 — 감성 라디오 앱 하루끝』"),
        ...think("내가 면접 포트폴리오로 냈던 앱 화면이 그대로 걸려 있다.\n왠지 10년 전 고등학교 금요일 점심 방송이 떠오르는 이름이다."),
      ]),
    ]),
    door("ev_fl_platform_exit", anchors.platform.exit, [
      playSe(SE_DOOR),
      transfer(FL_MAP.street, anchors.street.subwayOut.x, anchors.street.subwayOut.y, "down"),
    ]),
  );

  // ── 2) 늘봄 빌딩 앞 거리 · 낮 (fl_street) ─────────────────────────────
  const bumpSpot = nearestFree(project, mapStreet, {
    x: Math.round((anchors.street.subwayOut.x + anchors.street.officeOut.x) / 2),
    y: Math.round((anchors.street.subwayOut.y + anchors.street.officeOut.y) / 2),
  });
  add(
    mapStreet,
    event("ev_fl_street_jihu", "횡단보도의 남자", bumpSpot, [
      page(
        "p_bump",
        [swOff(SW.streetBumped)],
        [
          playSe(SE_PULSE),
          shake(220),
          ...say("seoha", "surprised", "아, 죄송합니다! 출근 시간에 너무 서두르다가…"),
          ...say("jihu", "surprised", "괜찮습니다. 서류 떨어뜨리셨네요 — 여기."),
          ...think("…잠깐. 저 낮고 차분한 목소리.\n10년 전 금요일마다 방송실 스피커에서 흘러나오던 그 목소리랑 똑같다."),
          setSw(SW.streetBumped, true),
        ],
        { who: "jihu", dir: "down", trigger: "playerTouch" },
      ),
      page("p_bump_gone", [swOn(SW.streetBumped)], [], { priority: "below" }),
    ]),
    door("ev_fl_street_office", anchors.street.officeDoor, [
      playSe(SE_DOOR),
      ifCond(
        swOn(SW.fridayNight),
        [transfer(FL_MAP.officePm, anchors.office.elevatorOut.x, anchors.office.elevatorOut.y, "down")],
        [transfer(FL_MAP.office, anchors.office.elevatorOut.x, anchors.office.elevatorOut.y, "down")],
      ),
    ]),
    door("ev_fl_street_konbini", anchors.street.konbiniDoor, [
      playSe(SE_CHIME),
      transfer(FL_MAP.konbini, anchors.konbini.doorOut.x, anchors.konbini.doorOut.y, "up"),
    ]),
    door("ev_fl_street_subway", anchors.street.subway, [
      ifCond(
        swOn(SW.gotTicket),
        [
          ...think("지후 선배가 부산행 21:40 막차를 타러 한결역으로 갔을 거야.\n지금 바로 승강장으로 내려가자!"),
          transfer(FL_MAP.platformPm, anchors.platform.exitOut.x, anchors.platform.exitOut.y, "left"),
        ],
        [...caption("한결역 입구다. 지금은 회사(늘봄 빌딩)와 주변을 더 살펴보자."), walk("@player", ["down"])],
      ),
    ]),
  );

  // ── 3) 회사 앞 편의점 (fl_konbini — 기억 조각 ③ 바나나우유 영수증) ────
  add(
    mapKonbini,
    door("ev_fl_konbini_exit", anchors.konbini.door, [
      playSe(SE_CHIME),
      transfer(FL_MAP.street, anchors.street.konbiniOut.x, anchors.street.konbiniOut.y, "down"),
    ]),
    event("ev_fl_clerk", "편의점 점원", anchors.konbini.counter, [
      page("p_clerk_pre", [swOff(SW.gotReceipt)], [
        faceHero("ev_fl_clerk"),
        ...say("clerk", "happy", "어서 오세요! 늘봄 빌딩 신입 분이시죠?"),
        ...say("clerk", "base", "방금 늘 오시는 회색 후드 개발자 분이 바나나우유 1+1을 사 가셨어요.\n늘 두 개를 사서 하나는 책상에 올려두신대요. 저쪽 냉장고 앞에 영수증을 두고 가셨네?"),
      ], { who: "clerk", dir: "down" }),
      page("p_clerk_post", [swOn(SW.gotReceipt)], [
        faceHero("ev_fl_clerk"),
        ...say("clerk", "happy", "10년째 같은 맛만 찾는다니, 그분한테 바나나우유는 특별한 기억인가 봐요."),
      ], { who: "clerk", dir: "down" }),
    ]),
    event("ev_fl_cooler", "음료 냉장고", anchors.konbini.cooler, [
      page("p_cooler_pre", [swOff(SW.gotReceipt)], [
        playSe(SE_PAPER),
        ...think("냉장고 유리 앞에 접힌 영수증이 놓여 있다. 『바나나우유 1+1 · 매주 월/금 18:40』…"),
        ...think("고등학교 방송부 사연함에 내가 매주 쓰던 필명이 바로 『바나나우유』였는데."),
        ...collectMemory(ITEM.receipt, SW.gotReceipt, "바나나우유 영수증", "지후가 지금도 매주 1+1 바나나우유를 챙겨 온다는 증거."),
      ]),
      page("p_cooler_post", [swOn(SW.gotReceipt)], [
        ...caption("노란 바나나우유 팩이 나란히 진열되어 있다."),
      ]),
    ]),
  );

  // ── 4) 스튜디오 늘봄 7층 사무실 (fl_office — 자유 탐색 허브) ───────────
  add(
    mapOffice,
    // 첫 출근 인사(한 번만)
    event("ev_fl_office_meet", "첫 출근 인사", anchors.office.elevatorOut, [
      page(
        "p_meet",
        [swOff(SW.officeMet)],
        [
          textAtBottom(),
          ...say("lead", "happy", "윤서하 씨, 입사 축하해요! 프로덕트팀 팀장 오정민입니다."),
          ...say("lead", "base", "오늘부터 서하 씨 온보딩을 맡아 줄 개발 선임, 강지후 씨예요."),
          ...say("jihu", "base", "…처음 뵙겠습니다. 강지후입니다."),
          ...say("seoha", "surprised", "(강지후… 정말 10년 전 말없이 전학 갔던 방송부 선배다.\n그런데 왜… 모르는 척하는 걸까?)"),
          ...say("lead", "base", "그럼 천천히 사무실 둘러보고, 탕비실이랑 책상 자리도 익혀 두세요!"),
          ...caption("자유 탐색 시작: 사무실(책상·화이트보드·탕비실)과 바깥 편의점을 조사해 10년 전의 단서를 모아 보세요."),
          setSw(SW.officeMet, true),
        ],
        { trigger: "auto", priority: "below" },
      ),
    ]),
    // 팀장 오정민
    event("ev_fl_lead", "오 팀장", anchors.office.leadDesk, [
      page("p_lead", [], [
        faceHero("ev_fl_lead"),
        ...say("lead", "base", "우리 앱 「하루끝」은 지후 씨가 처음 기획한 프로젝트예요.\n밤 10시에 사연 하나와 노래 한 곡을 들려주는 앱이죠."),
        ...say("lead", "sad", "사실 지후 씨, 이번 주 금요일을 끝으로 부산 지사로 발령이 났어요. 아직 팀원들에겐 말을 못 꺼낸 모양이지만…"),
      ], { who: "lead", dir: "down" }),
    ]),
    // 입사 동기 차민호 (기억 조각 ① 녹음 테이프)
    event("ev_fl_minho", "차민호", anchors.office.pantry, [
      page("p_minho_pre", [swOff(SW.gotTape)], [
        faceHero("ev_fl_minho"),
        ...say("minho", "happy", "서하 씨! 반가워요, 지난주에 들어온 백엔드 차민호예요.\n여기 커피머신 버튼 두 개 같이 누르면 라테 나와요. 회사 최대 기밀!"),
        ...say("minho", "base", "참, 아까 지후 선배가 탕비실 선반에 오래된 카세트테이프를 두고 갔더라고요.\n『94.3MHz』라고 적혀 있던데, 서하 씨가 전해 주실래요?"),
        ...collectMemory(ITEM.tape, SW.gotTape, "녹음 테이프 · 94.3MHz", "성하고등학교 방송부 금요일 점심 시그널이 담긴 낡은 테이프."),
        ...say("minho", "base", "지후 선배는 점심때마다 혼자 옥상에 올라가더라고요. 계단실 열쇠는 선배 책상에 있을 거예요."),
      ], { who: "minho", dir: "down" }),
      page("p_minho_post", [swOn(SW.gotTape)], [
        faceHero("ev_fl_minho"),
        ...say("minho", "happy", "지후 선배 책상이나 화이트보드도 한 번 살펴보세요. 의외로 힌트가 많더라고요!"),
      ], { who: "minho", dir: "down" }),
    ]),
    // 지후의 책상 (기억 조각 ② 옥상 비상문 열쇠 R)
    event("ev_fl_jihu_desk", "지후의 책상", anchors.office.jihuDesk, [
      page("p_jdesk_pre", [swOff(SW.gotRoofKey)], [
        playSe(SE_PAPER),
        ...caption("지후의 모니터 아래에 접힌 포스트잇과 황동 열쇠 하나가 놓여 있다."),
        ...caption("메모: 『R층 옥상 계단실 열쇠. 혼자 바람 쐴 때만 사용. — 강지후』"),
        ...think("선배는 점심때 옥상에 있는 거구나. 이 열쇠로 북쪽 계단실 문을 열어 보자."),
        ...collectMemory(ITEM.roofKey, SW.gotRoofKey, "옥상 비상문 열쇠(R)", "늘봄 빌딩 7층 계단실에서 옥상으로 통하는 열쇠."),
      ]),
      page("p_jdesk_post", [swOn(SW.gotRoofKey)], [
        ...caption("지후의 책상 한쪽에 빈 바나나우유 팩이 깨끗이 씻겨 놓여 있다."),
      ]),
    ]),
    // 서하의 책상
    event("ev_fl_hero_desk", "서하의 책상", anchors.office.heroDesk, [
      page("p_hdesk", [], [
        ...caption("내 모니터에 「하루끝」 리뉴얼 디자인 시안이 띄워져 있다."),
        ...think("10년 전 매주 금요일 점심마다 기다리던 방송을, 지금 이 회사에서 다시 만들고 있다니…"),
      ]),
    ]),
    // 화이트보드
    event("ev_fl_whiteboard", "프로덕트팀 화이트보드", anchors.office.whiteboard, [
      page("p_wb", [], [
        ...caption("화이트보드: 『금 15:00 소리결 하루끝 리뉴얼 발표 · 개발 강지후 / 디자인 윤서하』"),
        ...caption("모서리에 작게 적힌 글씨: 『첫 방송 시그널 = 94.3MHz, 잊지 말 것.』"),
        setSw(SW.sawBoard, true),
      ]),
    ]),
    // 옥상 계단실 문 (열쇠 보유 시 changeTile 개방!)
    event("ev_fl_stairs", "옥상 비상계단 문", anchors.office.stairs, [
      page(
        "p_stairs_locked",
        [swOff(SW.gotRoofKey)],
        [
          playSe(SE_CLICK),
          ...caption("옥상으로 이어지는 철문이 잠겨 있다. 지후의 책상 근처에서 열쇠를 찾아보자."),
          walk("@player", ["down"]),
        ],
        { trigger: "playerTouch", priority: "same" },
      ),
      page(
        "p_stairs_unlock",
        [swOn(SW.gotRoofKey), swOff(SW.roofUnlocked)],
        [
          playSe(SE_DOOR),
          flash("#fff4d2", 250),
          // changeTile 기믹: 잠긴 문 칸을 열린 상태로 기록
          {
            kind: "changeTile",
            mapId: FL_MAP.office,
            x: anchors.office.stairs.x,
            y: anchors.office.stairs.y,
            layer: "upper",
            tile: -1,
          },
          setSw(SW.roofUnlocked, true),
          ...caption("황동 열쇠를 돌리자 묵직한 철문이 열렸다! 옥상으로 올라가자."),
          transfer(FL_MAP.rooftop, anchors.rooftop.doorOut.x, anchors.rooftop.doorOut.y, "down"),
        ],
        { trigger: "playerTouch", priority: "same" },
      ),
      page(
        "p_stairs_open",
        [swOn(SW.roofUnlocked)],
        [
          playSe(SE_DOOR),
          transfer(FL_MAP.rooftop, anchors.rooftop.doorOut.x, anchors.rooftop.doorOut.y, "down"),
        ],
        { trigger: "playerTouch", priority: "same" },
      ),
    ]),
    // 엘리베이터 (거리로)
    door("ev_fl_elev", anchors.office.elevator, [
      playSe(SE_CHIME),
      transfer(FL_MAP.street, anchors.street.officeOut.x, anchors.street.officeOut.y, "down"),
    ]),
  );

  // ── 5) 늘봄 빌딩 옥상 (fl_rooftop — 지후와의 재회 & 10년 전 기억 다이브) ─
  add(
    mapRooftop,
    door("ev_fl_roof_door", anchors.rooftop.door, [
      playSe(SE_DOOR),
      ifCond(
        swOn(SW.fridayNight),
        [transfer(FL_MAP.officePm, anchors.office.stairsOut.x, anchors.office.stairsOut.y, "down")],
        [transfer(FL_MAP.office, anchors.office.stairsOut.x, anchors.office.stairsOut.y, "down")],
      ),
    ]),
    event("ev_fl_jihu_roof", "강지후", anchors.rooftop.rail, [
      page(
        "p_roof_talk",
        [swOff(SW.gotLetter)],
        [
          faceHero("ev_fl_jihu_roof"),
          ...say("jihu", "surprised", "…여긴 어떻게 올라왔어? 아니, 윤서하 씨."),
          ...say("seoha", "base", "선배. 사무실에선 모른 척했지만… 여기서만큼은 솔직하게 말해 주세요."),
          choices([
            {
              text: "「10년 전 그 겨울 금요일, 왜 인사도 없이 사라졌어요?」",
              then: [
                ...addBond(2),
                ...say("jihu", "sad", "…미안해. 그날 집 사정이 갑자기 기울어서 주말 사이에 지방으로 내려가야 했어.\n사연함에 마지막 편지가 들어온 것도, 차마 못 열어 본 채 떠났고."),
              ],
            },
            {
              text: "「회사에선 모르는 사이로 지내자는 뜻인가요?」",
              then: [
                ...addBond(1),
                ...say("jihu", "sad", "네 첫 직장이잖아. 나 때문에 불편해질까 봐… 그리고 어차피 난 이번 주 금요일에 떠나거든."),
              ],
            },
          ]),
          ifCond(
            swOn(SW.gotTape),
            [
              ...say("seoha", "happy", "탕비실에서 이 테이프를 찾았어요 — 『94.3MHz』.\n우리 둘 다 아직 그날의 방송실에 멈춰 있는 거잖아요."),
              ...say("jihu", "surprised", "…그 테이프를 찾았구나. 잠깐만 재생해 볼래?"),
              playSe(SE_CLICK),
              setSw(SW.roofTalked, true),
              ...caption("지직거리는 라디오 잡음 너머로, 10년 전 겨울의 방송실이 눈앞에 펼쳐진다…"),
              transfer(FL_MAP.broadcast, anchors.broadcast.start.x, anchors.broadcast.start.y, "up", "black"),
            ],
            [
              ...say("jihu", "base", "…지금은 할 말이 많지 않아. 탕비실 선반에 내가 두고 온 오래된 테이프가 있을 거야.\n그걸 찾게 되면 다시 얘기하자."),
              setSw(SW.roofTalked, true),
            ],
          ),
        ],
        { who: "jihu", dir: "up" },
      ),
      page(
        "p_roof_after",
        [swOn(SW.gotLetter)],
        [
          faceHero("ev_fl_jihu_roof"),
          ...say("jihu", "happy", "네가 그 마지막 사연을 기억해 줘서 다행이야.\n금요일 저녁 사무실에서 마지막 정리를 마치고 갈게."),
        ],
        { who: "jihu", dir: "up" },
      ),
    ]),
  );

  // ── 6) 10년 전 성하고등학교 방송실 (fl_broadcast — 플레이어블 기억 퍼즐!) ─
  add(
    mapBroadcast,
    event("ev_fl_bc_intro", "기억 다이브 안내", anchors.broadcast.start, [
      page("p_bc_intro", [swOff(SW.bcEntered)], [
        memoryTint(350),
        ...caption("10년 전 겨울, 성하고등학교 방송실.\n기억 속 부스의 주파수(94.3MHz)를 맞추면 잠긴 사연함이 열립니다."),
        setSw(SW.bcEntered, true),
      ], { trigger: "auto", priority: "below" }),
    ]),
    // 1단계: 방송 부스 주파수 조율 퍼즐 (94.3MHz)
    event("ev_fl_bc_booth", "방송실 믹서 콘솔", anchors.broadcast.booth, [
      page(
        "p_booth_tune",
        [swOff(SW.freqTuned)],
        [
          ...caption("낡은 라디오 송출 콘솔이다. 다이얼을 돌려 10년 전 점심 방송의 주파수를 맞추자."),
          choices([
            {
              text: "89.1 MHz로 맞춘다",
              then: [playSe(SE_CLICK), ...caption("치직… 잡음만 흘러나온다. 사무실 화이트보드나 테이프에 적힌 숫자를 떠올려 보자.")],
            },
            {
              text: "94.3 MHz로 맞춘다",
              then: [
                playSe(SE_MEM),
                flash("#ffd699", 350),
                setSw(SW.freqTuned, true),
                ...caption("ON AIR 램프에 따뜻한 주황빛이 켜졌다!\n『금요일 점심 방송, 오늘의 마지막 사연입니다 — 닉네임 바나나우유.』"),
                ...caption("복도 아래 사연함의 잠금이 풀렸다! 열아홉의 지후와 사연함을 확인하자."),
              ],
            },
            {
              text: "101.5 MHz로 맞춘다",
              then: [playSe(SE_CLICK), ...caption("치직… 다른 학교의 시험 방송 소리다. 이 주파수가 아니다.")],
            },
          ]),
        ],
      ),
      page("p_booth_done", [swOn(SW.freqTuned)], [
        ...caption("94.3 MHz — ON AIR 램프가 잔잔하게 빛나며 피아노 선율이 흐른다."),
      ]),
    ]),
    // 2단계: 사연함 조사 → 기억 조각 ④ 「부치지 못한 마지막 사연」 획득 & 현재(금요일 밤)로 복귀
    event("ev_fl_mailbox", "방송부 사연함", anchors.broadcast.mailbox, [
      page("p_mb_locked", [swOff(SW.freqTuned)], [
        ...caption("『성하고 방송부 사연함』 — 기억이 흐릿해 뚜껑이 열리지 않는다.\n먼저 안쪽 방송 부스 콘솔에서 10년 전 주파수를 맞춰 보자."),
      ]),
      page("p_mb_open", [swOn(SW.freqTuned), swOff(SW.gotLetter)], [
        playSe(SE_PAPER),
        ...say("seohaYoung", "embarrassed", "그날 처음으로 닉네임 대신 내 이름 「윤서하」를 적어서 넣었어.\n『선배, 졸업하기 전에 한 번만 같이 하교해요.』"),
        ...say("jihuYoung", "sad", "…미안해, 서하야. 전학 서류가 그날 아침에 나와서 방송을 못 했어.\n그래도 네 편지 뒷면에 답장은 적어 뒀어 — 언젠가 꼭 건네주려고."),
        ...collectMemory(ITEM.letter, SW.gotLetter, "부치지 못한 마지막 사연", "봉투 뒷면의 답장: 「나도 매주 금요일이 제일 좋았어. 다시 만나자, 서하야.」"),
        ...addBond(2),
        setSw(SW.fridayNight, true),
        ...caption("기억에서 깨어나자 어느덧 금요일 저녁, 비 내리는 7층 사무실이다…"),
        transfer(FL_MAP.officePm, anchors.office.heroDesk.x, anchors.office.heroDesk.y, "down", "black"),
      ]),
    ]),
    event("ev_fl_y_jihu", "열아홉의 지후", nearestFree(project, mapBroadcast, { x: 11, y: 8 }), [
      page("p_yj", [], [
        faceHero("ev_fl_y_jihu"),
        ...say("jihuYoung", "happy", "매주 금요일마다 사연함 앞에서 서성이는 애를 모를 수가 있나.\n부스에서 94.3MHz를 켜면, 그날 못 읽은 마지막 사연이 들릴 거야."),
      ], { who: "jihuYoung", dir: "down" }),
    ]),
  );

  // ── 7) 금요일 밤 사무실 (fl_office_pm — 기억 조각 ⑤ 부산행 승차권 & 결단) ─
  add(
    mapOfficePm,
    event("ev_fl_pm_tint_reset", "현실 복귀", anchors.office.heroDesk, [
      page("p_pm_tint", [swOff(SW.pmEntered)], [
        clearTint(300),
        ...caption("창밖으로 빗방울이 흐른다. 금요일 밤 9시 20분 — 맞은편 지후 선배의 책상이 비어 있다."),
        setSw(SW.pmEntered, true),
      ], { trigger: "auto", priority: "below" }),
    ]),
    event("ev_fl_pm_jihu_desk", "정리된 지후의 책상", anchors.office.jihuDesk, [
      page("p_pm_desk_pre", [swOff(SW.gotTicket)], [
        playSe(SE_PAPER),
        ...caption("지후의 책상이 깨끗이 비워져 있다. 서랍 틈에 접힌 열차표 한 장이 끼어 있다."),
        ...caption("『한결역 → 부산역 · 오늘 밤 21:40 출발』"),
        ...think("지금 9시 20분… 선배는 발표를 마치고 말없이 역으로 떠난 거야!"),
        ...collectMemory(ITEM.ticket, SW.gotTicket, "부산행 21:40 승차권", "지후가 오늘 밤 마지막 열차로 떠난다는 사실."),
      ]),
      page("p_pm_desk_post", [swOn(SW.gotTicket)], [
        ...caption("시계는 9시 25분을 가리키고 있다. 엘리베이터를 타고 한결역으로 달려가자!"),
      ]),
    ]),
    event("ev_fl_pm_minho", "차민호", anchors.office.pantry, [
      page("p_pm_minho", [], [
        faceHero("ev_fl_pm_minho"),
        ...say("minho", "surprised", "서하 씨! 오 팀장님이랑 팀 회식 자리 잡았는데, 지후 선배가 짐 싸서 방금 역으로 나갔대요!"),
        choices([
          {
            text: "「회식은 나중에 갈게요 — 지금 역으로 뛰어갈래요!」",
            then: [
              ...addBond(1),
              ...say("minho", "happy", "역시! 9시 40분 막차래요. 엘리베이터 타고 바로 한결역으로 뛰세요!"),
            ],
          },
          {
            text: "「…아니에요. 나도 그냥 팀 회식에 같이 갈게요.」",
            then: [
              setSw(SW.choseDinner, true),
              transfer(FL_MAP.streetPm, anchors.street.officeOut.x, anchors.street.officeOut.y, "down", "black"),
            ],
          },
        ]),
      ], { who: "minho", dir: "down" }),
    ]),
    door("ev_fl_pm_elev", anchors.office.elevator, [
      playSe(SE_CHIME),
      ifCond(
        swOn(SW.gotTicket),
        [transfer(FL_MAP.platformPm, anchors.platform.exitOut.x, anchors.platform.exitOut.y, "left")],
        [...caption("가기 전에 비워진 지후 선배의 책상을 먼저 확인해 보자."), walk("@player", ["down"])],
      ),
    ]),
  );

  // ── 8) 금요일 밤 비 오는 거리 (fl_street_pm — 엔딩 C 루트) ─────────────
  add(
    mapStreetPm,
    event("ev_fl_dinner_ending", "빗속의 10시 방송", anchors.street.officeOut, [
      page(
        "p_end_c",
        [swOn(SW.choseDinner), swOff(SW.endC)],
        [
          stopBgm(),
          bgm(BGM_RAIN),
          ...caption("회식을 마치고 나온 밤 10시. 늘봄 빌딩 앞 거리에 가느다란 비가 내린다."),
          playSe(SE_CHIME),
          ...caption("휴대폰 알림 — 『하루끝 · 오늘의 10시 방송이 도착했습니다』"),
          ...voice("하루끝 · 강지후", "『익명 사연 하나를 전합니다. 10년 전 겨울, 바나나우유 님께 미처 전하지 못한 답장입니다. 늦어서 미안했고, 첫 출근 축하했습니다.』"),
          ...think("우산 없는 빗속에서, 10년 늦게 도착한 목소리를 끝까지 들었다."),
          setSw(SW.endC, true),
          bgm(BGM_END_C),
          { kind: "triggerEnding", endingId: END_C },
        ],
        { trigger: "auto", priority: "below" },
      ),
    ]),
  );

  // ── 9) 금요일 밤 한결역 막차 승강장 (fl_platform_pm — 엔딩 A / B 분기) ─
  add(
    mapPlatformPm,
    event("ev_fl_platform_arrive", "막차 안내 방송", anchors.platform.exitOut, [
      page("p_plat_in", [swOff(FL_TRAIN_CALL)], [
        playSe(SE_TRAIN),
        setSw(FL_TRAIN_CALL, true),
        ...caption("『잠시 후 21시 40분 부산행 마지막 열차가 들어옵니다.』"),
        ...think("저기 승강장 끝, 회색 후드… 지후 선배다!"),
      ], { trigger: "auto", priority: "below" }),
    ]),
    event("ev_fl_p_jihu", "강지후", anchors.platform.jihu, [
      page("p_final_confess", [], [
        faceHero("ev_fl_p_jihu"),
        ...say("jihu", "surprised", "서하야?! 이 시간까지 왜 여기까지 뛰어왔어…"),
        ...say("seoha", "embarrassed", "선배, 10년 전엔 내가 한 박자 늦었잖아요. 이번엔 먼저 말하려고 뛰어왔어요."),
        choices([
          {
            text: "「부치지 못한 마지막 사연을 건네며 — 가지 마요, 선배.」",
            then: [
              ...addBond(1),
              ifCond(
                stageAtLeast(V_MEM, 4),
                [
                  // TRUE ENDING A — 기억 조각 4개 이상 수집 + 솔직한 고백
                  ...say("jihu", "surprised", "…이건 그날 사연함에 넣었던 편지잖아. 뒷면에 내가 쓴 답장까지 다 봤구나."),
                  ...say("jihu", "happy", "하하… 10년이나 기다리게 했는데, 또 도망칠 순 없지. 열차표는 내일 표로 바꿀게.\n이번엔 제대로 인사하자. 다시 만나서 반가워, 윤서하."),
                  playSe(SE_TRAIN),
                  setSw(FL_TRAIN_GO, true),
                  wait(900),
                  ...caption("21시 40분 막차가 불빛을 남기며 떠나가고, 두 사람은 승강장에 나란히 남았다."),
                  setSw(SW.endA, true),
                  bgm(BGM_HAPPY),
                  { kind: "triggerEnding", endingId: END_A },
                ],
                [
                  // NORMAL ENDING B — 기억 조각 부족(<4)으로 완전한 진심에 한 걸음 모자람
                  ...say("jihu", "sad", "고마워, 서하야. 네가 여기까지 와 준 것만으로도 충분해.\n내가 다 말 못 한 이야기는 이 편지에 적어 뒀어. 잘 지내."),
                  playSe(SE_TRAIN),
                  setSw(FL_TRAIN_GO, true),
                  wait(900),
                  ...caption("열차 문이 닫히고, 손에 남은 편지 한 통이 밤바람에 흔들렸다."),
                  setSw(SW.endB, true),
                  bgm(BGM_END_B),
                  { kind: "triggerEnding", endingId: END_B },
                ],
              ),
            ],
          },
          {
            text: "「잘 가요, 선배. 그동안 사수 해 줘서 고마웠어요.」",
            then: [
              ...say("jihu", "sad", "…응. 첫 회사니까 너무 무리하지 말고. 언젠가 다시 마주치면 그땐 바나나우유 내가 살게."),
              playSe(SE_TRAIN),
              setSw(FL_TRAIN_GO, true),
              wait(900),
              setSw(SW.endB, true),
              bgm(BGM_END_B),
              { kind: "triggerEnding", endingId: END_B },
            ],
          },
        ]),
      ], { who: "jihu", dir: "left" }),
    ]),
  );

  // 청자 흉상 자동 보정
  fillListenerBusts(Object.values(project.maps));

  // ── 엔딩 3종 (100% 16px 도트 엔딩 카드) ───────────────────────────────
  project.endings = [
    {
      id: END_A,
      name: "다시 켜진 주파수",
      conditions: [{ kind: "switch", switchId: SW.endA, value: true }],
      priority: 100,
      presentation: {
        tone: "warm",
        musicResourceId: BGM_HAPPY,
        backgroundResourceId: "oprn-first-love-ending-a",
        credits: [
          "첫사랑 · 10년 전의 주파수",
          "HAPPY ENDING — 다시 켜진 주파수",
          "",
          "10년 동안 멈춰 있던 94.3MHz가",
          "노을 지는 옥상 위에서 다시 흐르기 시작했다.",
          "",
          "윤서하 · 강지후 · 차민호 · 오정민",
          "OPRN Flagship Studio",
        ].join("\n"),
      },
    },
    {
      id: END_B,
      name: "늦은 답장",
      conditions: [{ kind: "switch", switchId: SW.endB, value: true }],
      priority: 90,
      presentation: {
        tone: "warm",
        musicResourceId: BGM_END_B,
        backgroundResourceId: "oprn-first-love-ending-b",
        credits: [
          "첫사랑 · 10년 전의 주파수",
          "NORMAL ENDING — 늦은 답장",
          "",
          "막차는 떠났지만, 10년 묵은 답장이 마침내 도착했다.",
          "Tip: 5개의 기억 조각 중 4개 이상을 모으면 진엔딩이 열립니다.",
          "",
          "OPRN Flagship Studio",
        ].join("\n"),
      },
    },
    {
      id: END_C,
      name: "빗속의 10시 방송",
      conditions: [{ kind: "switch", switchId: SW.endC, value: true }],
      priority: 80,
      presentation: {
        tone: "dark",
        musicResourceId: BGM_END_C,
        backgroundResourceId: "oprn-first-love-ending-c",
        credits: [
          "첫사랑 · 10년 전의 주파수",
          "NORMAL ENDING — 빗속의 10시 방송",
          "",
          "비 오는 밤 10시, 휴대폰 너머로 마지막 사연이 흘렀다.",
          "Tip: 금요일 밤 회식 대신 한결역으로 달려가 보세요.",
          "",
          "OPRN Flagship Studio",
        ].join("\n"),
      },
    },
  ];

  // ── HUD · 스위치 · 변수 · 시작점 · 타이틀 · 오프닝 · 로어 ──────────────
  project.switches = [
    ...Object.values(SW).map((id) => ({ id, name: id })),
    { id: FL_TRAIN_CALL, name: "막차 진입" },
    { id: FL_TRAIN_GO, name: "막차 출발" },
  ];
  project.variables = [
    { id: V_MEM, name: "모은 기억 조각" },
    { id: V_BOND, name: "지후와의 마음" },
  ];
  project.session.switches = Object.fromEntries(project.switches.map((s) => [s.id, false]));
  project.session.variables = { [V_MEM]: 0, [V_BOND]: 0 };

  project.startMapId = FL_MAP.platformAm;
  project.startPos = anchors.platform.arrive;
  project.mapTree = {
    mapId: FL_MAP.street,
    children: [
      { mapId: FL_MAP.platformAm, children: [] },
      { mapId: FL_MAP.office, children: [{ mapId: FL_MAP.rooftop, children: [] }] },
      { mapId: FL_MAP.konbini, children: [] },
      { mapId: FL_MAP.broadcast, children: [] },
      { mapId: FL_MAP.officePm, children: [] },
      { mapId: FL_MAP.streetPm, children: [] },
      { mapId: FL_MAP.platformPm, children: [] },
    ],
  };

  execTool(project, "set_project_settings", {
    fieldHud: {
      widgets: [
        {
          id: "memories",
          kind: "gauge",
          source: "variable",
          variableId: V_MEM,
          max: 5,
          shape: "number",
          label: "기억 조각",
          anchor: "top-left",
          x: 8,
          y: 12,
          width: 96,
          height: 28,
          panel: "paper",
          color: "#e69a5a",
        },
      ],
    },
    resources: {
      titleResourceId: "oprn-first-love-memory",
      defaultBgmResourceId: BGM_MEMORY,
    },
  });

  if (project.system.titleScreen) {
    project.system.titleScreen.title = "첫사랑";
    project.system.titleScreen.logoSubtitle = "10년 전의 주파수";
    project.system.titleScreen.backgroundResourceId = "oprn-first-love-memory";
  }

  // 오프닝 5컷 도트 애니메틱 + 실제 거리 오프닝 무대
  buildFirstLoveOpening(project, BGM_MEMORY);
  buildFirstLoveOpeningStage((name, args) => execTool(project, name, args), anchors.street.arrive);

  // 미사용 타일셋 정리
  const keepTilesets = new Set(Object.values(project.maps).map((m) => m.tilesetId));
  for (const id of [...keepTilesets]) {
    for (const graft of project.tilesets[id]?.tileGrafts ?? []) keepTilesets.add(graft.sourceChipset);
  }
  for (const id of Object.keys(project.tilesets)) {
    if (!keepTilesets.has(id)) delete project.tilesets[id];
  }

  enableGenreLock(project, "romance", "enforce");
  applyFirstLoveLore(project, (target, name, args) => execTool(target, name, args));

  const serialized = serialize(project);
  const reloaded = deserialize(serialized);
  return {
    id: "first-love",
    manifest: {
      ...FLAGSHIP_BEAT_MANIFESTS["first-love"],
      mapCount: Object.keys(reloaded.maps).length,
      endingCount: reloaded.endings?.length ?? 0,
    },
    project: reloaded,
    serialized,
  };
}
