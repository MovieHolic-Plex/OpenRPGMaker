/**
 * 대표 데모 #3 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`).
 *
 * 삭제된 구 `first-love` 데모를 대체하는 신규 플래그십 현대 청춘 연애 시뮬레이션 RPG.
 *  - 해상도 1280×720 (16:9 HD), cameraZoom 3 (26.7×15타일 시야), `cinematic-bust-veil`, 자연스럽고 재치 있는 현대 한국어 대사
 *  - 신규 제작 86종 전용 에셋(주연 5인 걷기 칩 + 5표정 384×384 흉상 + 56종 960×540 실제 맵 건축·시간대 일치 CG)
 *  - 16개 상호연결 맵(교정 전 건물 3동·옥상 + 번화가 전 건물 7동·한빛아파트 101동/301호 우리 집·한빛역 지하철 + 강변공원, 41개 실내 방 100% 개방)
 *  - 7일(D-7 → D-DAY) × 하루 3슬롯 루프 + `timeSystem` + `socialLoop` + `npcSchedule`
 *  - 3대 네이티브 미니게임(라떼아트 `actionGauge` · 옥상 기타 `actionGauge` · 포스터 검수 `Timed Choice`) + 교실 `inspectHotspot`
 *  - 편의점 선물 숍(`shop`) + 맞춤 선물 반응(`presentItem` · `giftPrefs` · 5표정 교체)
 *  - D-4 더블부킹/질투 클라이맥스 + D-5~D-6 사과 회복 루트
 *  - `changeTile` 월드 변화(부실 포스터 · 강변공원 야시장 부스/등불)
 *  - D-DAY 불꽃놀이 클라이맥스 + 6종 멀티 엔딩(`project.endings`) + VN 갤러리(`oprnVnExtras`)
 */
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import {
  ensureFestivalHeartCastCharset,
  FESTIVAL_HEART_CAST_SLOTS,
  FESTIVAL_HEART_CHARSET_ID,
  FH_CG_IDS,
  fhCastBustId,
  type FestivalHeartCastId,
  type FestivalHeartExpression,
} from "@/assets/festivalHeartAssets";
import { createBlankProject } from "@/project/defaults";
import { DEFAULT_ACTOR_ID } from "@/project/defaults/constants";
import { serialize } from "@/project/io";
import { romanceVnExtras } from "@/project/vnExtras";
import type {
  Command,
  Dir,
  EndingDef,
  EventPage,
  EventPageGraphic,
  EventPageMovement,
  GameEvent,
  GiftPrefs,
  GiftResponses,
  ItemRecord,
  NpcScheduleEntry,
  Project,
  Trigger,
} from "@/project/types";
import { FLAGSHIP_BEAT_MANIFESTS } from "./beats";
import { attachFestivalHeartEndingCinematics } from "./festivalHeartEndings";
import { buildFestivalHeartOpening } from "./festivalHeartOpening";
import {
  bgm,
  choices,
  fadeIn,
  fadeOut,
  flash,
  ifCond,
  m2,
  playSe,
  setSw,
  setVar,
  shake,
  stageAtLeast,
  stageBelow,
  stageIs,
  swOff,
  swOn,
  textAtBottom,
  transfer,
  wait,
} from "./cmdKit";
import { applyFestivalHeartLore, FH_CHAR_KEY, FH_ITEM } from "./festivalHeartLore";
import { FH_EXP_SW, installFestivalHeartExploration, registerExplorationState } from "./festivalHeartExploration";
import { buildFestivalHeartMaps, FH_MAP, type FestivalHeartMapSpots, type GridPoint, type TileChangeSpec } from "./festivalHeartMaps";
import type { FlagshipDemoBuildResult } from "./types";

// ── 오디오 (현행 CC0 BGM 카탈로그 + EasyRPG SE) ──────────────────────────────
const FH_AUDIO = {
  title: "cc0-bgm-rtp-flt-002",
  campus: "cc0-bgm-rtp-qui-001",
  rooftop: "cc0-bgm-rtp-lnd-001",
  downtown: "cc0-bgm-rtp-twn-001",
  cafe: "cc0-bgm-rtp-bks-001",
  riverpark: "cc0-bgm-rtp-prk-001",
  endingTrue: "cc0-bgm-rtp-spr-001",
  endingGroup: "cc0-bgm-rtp-brd-001",
  seConfirm: "easyrpg-sound-decision1",
  seChime: "easyrpg-sound-chime2",
  seHeart: "easyrpg-sound-recovery8",
  seItem: "easyrpg-sound-item1",
  seShock: "easyrpg-sound-buzzer1",
  seFirework: "easyrpg-sound-explosion1",
  seDoor: "easyrpg-sound-move",
} as const;

// ── 변수 & 스위치 ID ─────────────────────────────────────────────────────────
export const FH_VAR = {
  day: "var_day",
  slot: "var_slot",
  sense: "var_sense",
  empathy: "var_empathy",
  courage: "var_courage",
  affYuna: "var_aff_yuna",
  affDohyun: "var_aff_dohyun",
  affSora: "var_aff_sora",
  festivalPrep: "var_festival_prep",
  bondScore: "var_bond_score",
  money: "var_money",
  quizResult: "var_quiz_result",
  quizScore: "var_quiz_score",
  comboScore: "var_combo_score",
  jealousTarget: "var_jealous_target",
  jealousCount: "var_jealous_count",
} as const;

export const FH_SW = {
  openingDone: "fh_sw_opening_done",
  yunaEnteredClass: "fh_sw_yuna_entered_class",
  clubIntroDone: "fh_sw_club_intro_done",
  clubPostersUp: "fh_sw_club_posters_up",
  riverStallsUp: "fh_sw_river_stalls_up",
  deskSorted: "fh_sw_desk_sorted",
  latteSuccess: "fh_sw_latte_success",
  guitarSuccess: "fh_sw_guitar_success",
  yunaEvent1: "fh_sw_yuna_ev1",
  yunaEvent2: "fh_sw_yuna_ev2",
  yunaEvent3: "fh_sw_yuna_ev3",
  dohyunEvent1: "fh_sw_dohyun_ev1",
  dohyunEvent2: "fh_sw_dohyun_ev2",
  dohyunEvent3: "fh_sw_dohyun_ev3",
  soraEvent1: "fh_sw_sora_ev1",
  soraEvent2: "fh_sw_sora_ev2",
  soraEvent3: "fh_sw_sora_ev3",
  giftedYunaToday: "fh_sw_gifted_yuna_today",
  giftedDohyunToday: "fh_sw_gifted_dohyun_today",
  giftedSoraToday: "fh_sw_gifted_sora_today",
  d4JealousyDone: "fh_sw_d4_jealousy_done",
  d4DateYuna: "fh_sw_d4_date_yuna",
  d4DateDohyun: "fh_sw_d4_date_dohyun",
  d4DateSora: "fh_sw_d4_date_sora",
  yunaRooftopConfess: "fh_sw_yuna_rooftop_confess",
  jealousActive: "fh_sw_jealous_active",
  jealousResolved: "fh_sw_jealous_resolved",
  ddayReady: "fh_sw_dday_ready",
} as const;

// ── 대화 & 흉상 헬퍼 ─────────────────────────────────────────────────────────

const CAST_DISPLAY: Readonly<Record<FestivalHeartCastId, string>> = {
  siwoo: "한시우",
  yuna: "한유나",
  dohyun: "서도현",
  sora: "채소라",
  minjae: "강민재",
};

function bust(cid: FestivalHeartCastId, expr: FestivalHeartExpression = "base"): Command {
  return {
    kind: "changeFace",
    resourceId: fhCastBustId(cid, expr),
    presentation: "bust",
    position: cid === "siwoo" ? "left" : "right",
    flipHorizontally: false,
  } as Command;
}

function clearBust(position: "left" | "right" = "right"): Command {
  return {
    kind: "changeFace",
    resourceId: "",
    presentation: "bust",
    position,
    flipHorizontally: false,
  } as Command;
}

function clearAllBusts(): Command[] {
  return [clearBust("left"), clearBust("right")];
}

function say(cid: FestivalHeartCastId, body: string, expr: FestivalHeartExpression = "base"): Command[] {
  return [
    bust(cid, expr),
    {
      kind: "text",
      speaker: CAST_DISPLAY[cid],
      body,
    } as Command,
  ];
}

function narrate(body: string): Command[] {
  return [
    ...clearAllBusts(),
    {
      kind: "text",
      body,
      context: "narration",
    } as Command,
  ];
}

const FH_CG_PIC_ID = "fh_climax_cg" as const;

/** RM2K3 픽처 규약(scale=100, opacity=255)으로 16:9 전체화면 CG를 띄우고 추억 앨범에 기록한다.
 *  playSceneInterpreter가 전체화면 CG 위 중복 흉상을 자동 숨겨 정통 비주얼노벨처럼 연출한다. */
function showGalleryCg(resourceId: string, durationMs = 380): Command[] {
  return [
    ...clearAllBusts(),
    {
      kind: "showPicture",
      pictureId: FH_CG_PIC_ID,
      resourceId,
      x: 0,
      y: 0,
      scale: 100,
      opacity: 255,
      durationMs,
      waitForPicture: true,
      recordInGallery: true,
    } as Command,
    wait(180),
  ];
}

function hideGalleryCg(): Command[] {
  return [{ kind: "erasePicture", pictureId: FH_CG_PIC_ID } as Command];
}

/** 미드게임 이벤트 CG 컷씬 래퍼: CG 페이드인 → 대사/내레이션 → 깔끔히 지우고 맵 복귀. */
function cgBeat(resourceId: string, body: Command[], keepAfter = false): Command[] {
  return [
    ...showGalleryCg(resourceId),
    ...body,
    ...(keepAfter ? [] : hideGalleryCg()),
  ];
}

function toastMsg(title: string, subtitle?: string, tone: "item" | "gold" | "quest" | "unlock" | "warning" = "quest"): Command {
  return {
    kind: "toastNotification",
    title,
    ...(subtitle ? { subtitle } : {}),
    tone,
    durationMs: 2200,
    wait: false,
  } as Command;
}

function castGraphic(cid: FestivalHeartCastId, direction: Dir = "down"): EventPageGraphic {
  const characterIndex = FESTIVAL_HEART_CAST_SLOTS[cid];
  return {
    sprite: { type: "uploaded", id: FESTIVAL_HEART_CHARSET_ID },
    direction,
    pattern: charsetFrameIndex({ characterIndex, direction, pattern: 1 }),
  };
}

function addAffection(target: "yuna" | "dohyun" | "sora", delta: number): Command[] {
  const varId = target === "yuna" ? FH_VAR.affYuna : target === "dohyun" ? FH_VAR.affDohyun : FH_VAR.affSora;
  const label = target === "yuna" ? "한유나" : target === "dohyun" ? "서도현" : "채소라";
  const sign = delta >= 0 ? `+${delta}` : `${delta}`;
  // affectionVariables.ts가 var_aff_* 증감을 session.friendship에 1:1 자동 미러링하므로 changeFriendship 중복 호출 금지!
  return [
    setVar(varId, delta >= 0 ? "+=" : "-=", Math.abs(delta)),
    ...(delta > 0 ? [setVar(FH_VAR.bondScore, "+=", delta)] : []),
    playSe(delta >= 0 ? FH_AUDIO.seHeart : FH_AUDIO.seShock),
    toastMsg(`${label} 호감도 ${sign}`, delta >= 15 ? "두근! 마음이 크게 가까워졌다" : undefined, delta >= 0 ? "unlock" : "warning"),
  ];
}

function addStat(stat: "sense" | "empathy" | "courage", amount = 1): Command[] {
  const varId = stat === "sense" ? FH_VAR.sense : stat === "empathy" ? FH_VAR.empathy : FH_VAR.courage;
  const label = stat === "sense" ? "센스" : stat === "empathy" ? "배려" : "용기";
  return [
    setVar(varId, "+=", amount),
    playSe(FH_AUDIO.seChime),
    toastMsg(`${label} +${amount}`, "매력 스탯이 올랐다!", "unlock"),
  ];
}

function addPrep(amount: number): Command[] {
  return [
    ifCond(
      stageBelow(FH_VAR.festivalPrep, 100),
      [
        setVar(FH_VAR.festivalPrep, "+=", amount),
        ifCond(stageAtLeast(FH_VAR.festivalPrep, 100), [
          setVar(FH_VAR.festivalPrep, "=", 100),
          toastMsg("축제 준비도 100% 달성!", "강변 불꽃축제 준비가 완벽하게 끝났다!", "unlock"),
        ], [
          toastMsg(`축제 준비도 +${amount}%`, "강변 불꽃축제 무대가 한 걸음 가까워졌다", "quest"),
        ]),
      ],
      [],
    ),
  ];
}

/** 5~6일차에서 D-DAY(7일차 20:00)로 달력·변수·시간표를 완벽 동기화해 이동한다. */
function syncClockToDdayNight(): Command[] {
  return [
    ifCond(
      stageIs(FH_VAR.day, 5),
      [{ kind: "advanceTime", days: 2 } as Command],
      [ifCond(stageIs(FH_VAR.day, 6), [{ kind: "advanceTime", days: 1 } as Command])],
    ),
    setVar(FH_VAR.day, "=", 7),
    setVar(FH_VAR.slot, "=", 2),
    setSw(FH_SW.ddayReady, true),
    { kind: "setTime", hour: 20, minute: 0 } as Command,
  ];
}

function applyTileChanges(specs: readonly TileChangeSpec[]): Command[] {
  return specs.map(
    (s): Command => ({
      kind: "changeTile",
      mapId: s.mapId,
      layer: s.layer,
      x: s.x,
      y: s.y,
      tile: s.tile,
    }),
  );
}

/** 시간 슬롯 1칸 진행 (0=아침 08:00 → 1=방과후 노을 17:00 → 2=밤 20:00 → 다음 날 아침 08:00).
 *  timeSystem이 시간대별 단일 패스 환경 조명(아침/노을/밤)을 자동 적용하므로 fadeOut → 시간 갱신 → fadeIn으로 깔끔히 복귀한다. */
function advanceOneSlot(spots: FestivalHeartMapSpots): Command[] {
  return [
    setVar(FH_VAR.slot, "+=", 1),
    ifCond(
      stageIs(FH_VAR.slot, 1),
      [
        ...fadeOut(260),
        { kind: "setTime", hour: 17, minute: 0 } as Command,
        ...fadeIn(280),
        toastMsg("방과후 · 노을 (17:00)", "유나(옥상)·도현(커피공방)·소라(강변공원)에 있다."),
        ...buildD4DoubleBookingCheck(spots),
      ],
      [
        ifCond(
          stageIs(FH_VAR.slot, 2),
          [
            ...fadeOut(260),
            { kind: "setTime", hour: 20, minute: 0 } as Command,
            ...fadeIn(280),
            toastMsg("가을 저녁 (20:00)", "유나(교정)·도현(강변공원)·소라(우리마트)에 있다."),
          ],
          [
            // slot >= 3 → 하루 마감 → 다음 날 아침 08:00 (일일 선물 제한 리셋)
            ...fadeOut(320),
            setVar(FH_VAR.slot, "=", 0),
            setVar(FH_VAR.day, "+=", 1),
            setSw(FH_SW.giftedYunaToday, false),
            setSw(FH_SW.giftedDohyunToday, false),
            setSw(FH_SW.giftedSoraToday, false),
            setSw(FH_EXP_SW.fountainWishToday, false),
            setSw(FH_EXP_SW.campusFountainToday, false),
            setSw(FH_EXP_SW.vendingBonusToday, false),
            setSw(FH_EXP_SW.koiFedToday, false),
            { kind: "sleepUntilMorning" } as Command,
            { kind: "setTime", hour: 8, minute: 0 } as Command,
            ...fadeIn(300),
            ifCond(
              stageAtLeast(FH_VAR.day, 7),
              [
                setSw(FH_SW.ddayReady, true),
                toastMsg("D-DAY! 오늘 밤 강변 불꽃축제!", "한빛 강변 불꽃공원으로 향하자!", "unlock"),
              ],
              [toastMsg("새로운 아침 (08:00)", "부실·옥상·교실·체육관·한빛아파트(301호 우리 집)를 둘러보자.", "quest")],
            ),
          ],
        ),
      ],
    ),
  ];
}

// ── 데이터베이스: 아이템 · 배우 · 스위치 · 변수 ───────────────────────────────

function makeGiftItem(id: string, name: string, price: number, description: string): ItemRecord {
  return {
    id,
    name,
    scope: "ally",
    price,
    description,
    type: "normal",
    occasion: "field",
    consumable: true,
    stateEffects: [],
    consumptionLimit: "unlimited",
    usableActorIds: [],
    usableClassIds: [],
    healStateIds: [],
    hpRecovery: { type: "flat", value: 0 },
    mpRecovery: { type: "flat", value: 0 },
    permanentStatBoosts: {},
  } as unknown as ItemRecord;
}

function setupDatabaseAndState(project: Project): void {
  // 배우: 주인공 한시우 (비전투 현대 연애 시뮬레이션 — 기본 판타지 장비·적·부대 정리)
  const hero = project.database.actors.find((a) => a.id === DEFAULT_ACTOR_ID) ?? project.database.actors[0]!;
  hero.name = "한시우";
  hero.nickname = "2학년 3반 전학생";
  hero.characterResourceId = FESTIVAL_HEART_CHARSET_ID;
  hero.characterIndex = FESTIVAL_HEART_CAST_SLOTS.siwoo;
  hero.faceResourceId = fhCastBustId("siwoo", "base");
  hero.initialLevel = 1;
  hero.initialEquipment = {};
  const heroClass = project.database.classes.find((c) => c.id === hero.classId) ?? project.database.classes[0];
  if (heroClass) {
    hero.classId = heroClass.id;
    project.database.classes = [
      {
        ...heroClass,
        name: "한빛고 학생",
        promotions: [],
        equipmentPermissions: {
          actorIds: [hero.id],
          classIds: [heroClass.id],
          equipmentIds: [],
        },
      },
    ];
  }
  project.database.actors = [hero];
  project.database.equipment = [];
  project.database.enemies = [];
  project.database.troops = [];
  project.system.startActorIds = [hero.id];
  delete project.system.initialTroopId;
  project.session = { ...project.session, partyActorIds: [hero.id] };

  // 선물 & 키 아이템 (우리마트·커피공방에서 실제로 살 수 있는 현실적인 간식·소품)
  project.database.items = [
    makeGiftItem(FH_ITEM.strawberrySando, "딸기 생크림 샌드위치", 3500, "생크림과 제철 딸기가 꽉 찬 마트 베이커리 한정 간식. 한유나가 당 떨어질 때 제일 좋아한다."),
    makeGiftItem(FH_ITEM.tunaOnigiri, "참치마요 삼각김밥", 1800, "따끈하고 든든한 스테디셀러. 채소라가 미술부 작업과 마트 일손 돕기 사이에 자주 챙겨 먹는다."),
    makeGiftItem(FH_ITEM.guitarPick, "따뜻한 유자꿀차", 2200, "쌀쌀한 10월 저녁, 보컬·기타 연습으로 칼칼한 목을 달래 주는 서도현 선배의 단골 음료."),
    makeGiftItem(FH_ITEM.americano, "아이스 아메리카노", 2500, "카페 '커피공방'에서 갓 내린 깔끔한 아메리카노. 도현 선배와 유나 모두 좋아한다."),
    makeGiftItem(FH_ITEM.sparkler, "손불꽃 스파클러", 3000, "불꽃축제 시즌에 맞춰 마트 계산대 앞에서 파는 미니 불꽃놀이 세트."),
    {
      ...makeGiftItem(FH_ITEM.festivalBudget, "축제 준비 바인더", 0, "한빛시 강변 불꽃축제 학생 부스 발주표와 동선 체크리스트가 꼼꼼히 정리된 파일."),
      consumable: false,
      occasion: "never",
    },
  ];

  // 스위치 등록
  const switchEntries: [string, string][] = [
    [FH_SW.openingDone, "D-7 교실 오프닝 완료"],
    [FH_SW.yunaEnteredClass, "오프닝 유나 교실 등장"],
    [FH_SW.clubIntroDone, "기획부실 첫 모임 완료"],
    [FH_SW.clubPostersUp, "부실 축제 포스터 부착(changeTile)"],
    [FH_SW.riverStallsUp, "강변공원 축제 부스·등불 점등(changeTile)"],
    [FH_SW.deskSorted, "교실 교탁 서류 정리 완료"],
    [FH_SW.latteSuccess, "카페 라떼아트 성공"],
    [FH_SW.guitarSuccess, "옥상 기타 리듬 성공"],
    [FH_SW.yunaEvent1, "한유나 부실 속마음 이벤트 완료"],
    [FH_SW.yunaEvent2, "한유나 옥상 노을 데이트 완료"],
    [FH_SW.yunaEvent3, "한유나 고백 전야 이벤트 완료"],
    [FH_SW.dohyunEvent1, "서도현 기타 합주 이벤트 완료"],
    [FH_SW.dohyunEvent2, "서도현 카페 음악 고민 이벤트 완료"],
    [FH_SW.dohyunEvent3, "서도현 고백 전야 이벤트 완료"],
    [FH_SW.soraEvent1, "채소라 우리마트 저녁 일손 이벤트 완료"],
    [FH_SW.soraEvent2, "채소라 강변 스케치 이벤트 완료"],
    [FH_SW.soraEvent3, "채소라 고백 전야 이벤트 완료"],
    [FH_SW.giftedYunaToday, "오늘 한유나 선물 완료"],
    [FH_SW.giftedDohyunToday, "오늘 서도현 선물 완료"],
    [FH_SW.giftedSoraToday, "오늘 채소라 선물 완료"],
    [FH_SW.d4JealousyDone, "D-4 더블부킹 질투 이벤트 완료"],
    [FH_SW.d4DateYuna, "D-4 옥상 노을 약속 이동"],
    [FH_SW.d4DateDohyun, "D-4 카페 음악 약속 이동"],
    [FH_SW.d4DateSora, "D-4 강변 스케치 약속 이동"],
    [FH_SW.yunaRooftopConfess, "D-DAY 한유나 옥상 고백 씬"],
    [FH_SW.jealousActive, "질투 상태 활성화"],
    [FH_SW.jealousResolved, "질투 사과·화해 완료"],
    [FH_SW.ddayReady, "D-DAY 불꽃축제 개최"],
  ];
  project.switches = switchEntries.map(([id, name]) => ({ id, name }));

  // 변수 등록 (affectionVariables.ts 자동 매핑 규칙 준수: 「한유나 호감도」 등)
  const variableEntries: [string, string][] = [
    [FH_VAR.day, "진행 일수 (1=D-7 .. 7=D-DAY)"],
    [FH_VAR.slot, "오늘 시간대 (0=아침 1=방과후 2=저녁)"],
    [FH_VAR.sense, "센스 스탯"],
    [FH_VAR.empathy, "배려 스탯"],
    [FH_VAR.courage, "용기 스탯"],
    [FH_VAR.affYuna, "한유나 호감도"],
    [FH_VAR.affDohyun, "서도현 호감도"],
    [FH_VAR.affSora, "채소라 호감도"],
    [FH_VAR.festivalPrep, "축제 준비도 (%)"],
    [FH_VAR.bondScore, "전체 인연 점수"],
    [FH_VAR.money, "용돈 (원)"],
    [FH_VAR.quizResult, "제한시간 퀴즈 결과"],
    [FH_VAR.quizScore, "포스터 3연속 교정 점수"],
    [FH_VAR.comboScore, "미니게임 콤보 점수"],
    [FH_VAR.jealousTarget, "질투 대상 (1=유나 2=도현 3=소라)"],
    [FH_VAR.jealousCount, "호감 20 이상 인원 수"],
  ];
  project.variables = variableEntries.map(([id, name]) => ({ id, name }));
  registerExplorationState(project);
}

// ── 시스템 · 타이틀 · 5컷 오프닝 · 6종 엔딩 ─────────────────────────────────

function configureSystemAndTitle(project: Project): void {
  project.meta.title = "D-7: 축제의 밤에 고백할게!";
  project.meta.author = "OPRN Studio";
  project.meta.oprnVnExtras = romanceVnExtras();

  project.system.playResolution = { width: 1280, height: 720 };
  project.system.cameraZoom = 3;
  project.system.playSurfaceScale = "fit";
  project.system.dialogueStyle = "cinematic-bust-veil";
  project.system.portraitStyle = "smooth";
  project.system.dialogueKeepActorsVisible = true;
  project.system.autoLocationBanner = true;
  // 선물은 각 NPC 대화창 내 presentItem(5표정 흉상 + 맞춤 대사)으로 단일 통합 — 이중 선물 팝업 제거!
  project.system.giftSystem = false;
  project.system.gallery = { enabled: true, label: "추억 앨범" };
  project.system.genreLock = {
    preset: "romance",
    mode: "warn",
    allowedFamilies: ["oprn-campus", "oprn-modern"],
  };
  project.system.timeSystem = {
    enabled: true,
    minutesPerRealSecond: 0.05,
    dayStartHour: 8,
    dayEndHour: 24,
    daysPerSeason: 7,
    startSeason: "fall",
    startWeekday: 1,
    forceSleep: false,
  };
  project.system.socialLoop = {
    slotsPerDay: 3,
    dailyFriendshipCap: 100,
  };
  project.system.fieldHud = {
    theme: "minimal",
    font: "clean",
    vitals: false,
    clock: true,
    tools: false,
    objective: true,
    hideEmpty: true,
  };

  project.system.titleScreen = {
    title: "D-7: 축제의 밤에 고백할게!",
    logoSubtitle: "일주일 뒤 불꽃이 터지는 밤",
    backgroundResourceId: FH_CG_IDS.title,
    backgroundFit: "cover",
    backgroundRendering: "smooth",
    musicResourceId: FH_AUDIO.title,
    logoStyle: "glow",
    menuStyle: "plain",
    menuFontPx: 14,
    layout: {
      titleX: 22,
      titleY: 30,
      menuX: 26,
      menuY: 132,
    },
    menuLabels: {
      newGame: "새 학기 시작",
      continueGame: "이어하기",
      quit: "끝내기",
    },
    menuVisibility: {
      newGame: true,
      continueGame: true,
      quit: false,
    },
  };

  // 5컷 에디토리얼 애니메틱 오프닝 시퀀스 (`festivalHeartOpening.ts`, 1280×720 HD · 세로 명조 · 불꽃·조명 입자)
  buildFestivalHeartOpening(project, FH_AUDIO.title);

  // 6종 멀티 엔딩
  const endings: EndingDef[] = [
    {
      id: "fh_ending_yuna",
      name: "노을빛 약속 · 한유나 트루 엔딩",
      priority: 100,
      conditions: [
        { kind: "variable", variableId: FH_VAR.affYuna, op: ">=", value: 70 },
        { kind: "variable", variableId: FH_VAR.empathy, op: ">=", value: 2 },
      ],
      epilogue: [
        { kind: "say", speaker: "한유나", text: "바보야... 작년엔 혼자 다 끌어안다가 망쳤는데, 올해는 네가 옆에 있어서 처음으로 웃으면서 끝냈어." },
        { kind: "say", speaker: "한시우", text: "축제가 끝나고 평범한 하굣길이 돌아와도... 계속 지금처럼 같이 걸어도 될까?" },
        { kind: "say", speaker: "한유나", text: "...응. 나도, 이번 가을이 끝나지 않았으면 좋겠다고 계속 생각했어." },
      ],
      presentation: {
        tone: "warm",
        musicResourceId: FH_AUDIO.endingTrue,
        backgroundResourceId: FH_CG_IDS.yuna,
        badge: "TRUE ENDING · YUNA",
        kicker: "D-DAY · 한빛고 옥상, 불꽃 아래에서",
        finalTitle: "노을빛 약속",
        summary: "함께 뛰어준 일주일이 작년의 후회를 가장 빛나는 기억으로 바꿨다.\n딸기 샌드위치 두 개와 옥상 불꽃놀이, 그리고 두 사람의 가을.",
        portraits: "none",
        textSide: "left",
        credits: [
          "D-7: 축제의 밤에 고백할게!",
          "TRUE ENDING 1/6 — 한유나 · 노을빛 약속",
          "",
          "함께 뛰어준 일주일이 작년의 후회를 가장 빛나는 기억으로 바꿨다.",
          "딸기 샌드위치 두 개와 불꽃놀이, 그리고 두 사람의 가을.",
        ].join("\n"),
      },
    },
    {
      id: "fh_ending_dohyun",
      name: "끝나지 않을 앙코르 · 서도현 트루 엔딩",
      priority: 95,
      conditions: [
        { kind: "variable", variableId: FH_VAR.affDohyun, op: ">=", value: 70 },
        { kind: "variable", variableId: FH_VAR.courage, op: ">=", value: 2 },
      ],
      epilogue: [
        { kind: "say", speaker: "서도현", text: "졸업하면 기타 접으려던 거, 네가 옥상에서 박자 맞춰 준 날 이미 마음 바꿨어." },
        { kind: "say", speaker: "한시우", text: "선배 다음 공연도 맨 앞줄에서 꼭 들을게요." },
        { kind: "say", speaker: "서도현", text: "고마워. 무대 정리 끝나면 따뜻한 유자차 한 잔 사 줄게. 오늘 밤 좀 더 걷자." },
      ],
      presentation: {
        tone: "warm",
        musicResourceId: FH_AUDIO.endingTrue,
        backgroundResourceId: FH_CG_IDS.dohyun,
        badge: "TRUE ENDING · DOHYUN",
        kicker: "D-DAY · 강변 앙코르 무대 위에서",
        finalTitle: "끝나지 않을 앙코르",
        summary: "멈출 뻔했던 기타 선율이 강변 불꽃과 함께 다시 울려 퍼졌다.\n따뜻한 유자꿀차처럼 번져 가는 두 사람의 다음 계절.",
        portraits: "none",
        textSide: "left",
        credits: [
          "D-7: 축제의 밤에 고백할게!",
          "TRUE ENDING 2/6 — 서도현 · 끝나지 않을 앙코르",
          "",
          "멈출 뻔했던 기타 선율이 강변 불꽃과 함께 다시 울려 퍼졌다.",
          "따뜻한 유자꿀차처럼 번져 가는 두 사람의 다음 계절.",
        ].join("\n"),
      },
    },
    {
      id: "fh_ending_sora",
      name: "스케치북의 첫 페이지 · 채소라 트루 엔딩",
      priority: 90,
      conditions: [
        { kind: "variable", variableId: FH_VAR.affSora, op: ">=", value: 70 },
        { kind: "variable", variableId: FH_VAR.sense, op: ">=", value: 2 },
      ],
      epilogue: [
        { kind: "say", speaker: "채소라", text: "...야, 그만 쳐다봐. 스케치북에 제일 많이 그린 게 너라는 거 다 들켰잖아." },
        { kind: "say", speaker: "한시우", text: "그럼 다음 페이지엔 불꽃 보는 우리 둘 같이 그려 줄래?" },
        { kind: "say", speaker: "채소라", text: "흥, 참치마요 사 오면 생각해 볼게. ...고마워, 다시 그림 그리는 게 재밌어졌어." },
      ],
      presentation: {
        tone: "warm",
        musicResourceId: FH_AUDIO.endingTrue,
        backgroundResourceId: FH_CG_IDS.sora,
        badge: "TRUE ENDING · SORA",
        kicker: "D-DAY · 초롱불 강변 벤치에서",
        finalTitle: "스케치북의 첫 페이지",
        summary: "저녁 마트 불빛 아래서 시작된 인연이 불꽃빛 수채화로 번졌다.\n닫혀 있던 스케치북의 새 페이지가 지금 막 열렸다.",
        portraits: "none",
        textSide: "right",
        credits: [
          "D-7: 축제의 밤에 고백할게!",
          "TRUE ENDING 3/6 — 채소라 · 스케치북의 첫 페이지",
          "",
          "저녁 마트 불빛 아래서 시작된 인연이 불꽃빛 수채화로 번졌다.",
          "닫혀 있던 스케치북의 새 페이지가 지금 막 열렸다.",
        ].join("\n"),
      },
    },
    {
      id: "fh_ending_friendship",
      name: "우리 모두의 불꽃 · 우정 엔딩",
      priority: 50,
      conditions: [{ kind: "variable", variableId: FH_VAR.festivalPrep, op: ">=", value: 60 }],
      epilogue: [
        { kind: "say", speaker: "강민재", text: "야, 다들 모여! 셋 하면 점프다! 하나, 둘—!" },
        { kind: "say", speaker: "한유나", text: "올해 한빛고 불꽃축제, 진짜 역대급 대성공이야! 다들 너무 고마워!" },
        { kind: "say", speaker: "한시우", text: "전학 오길 진짜 잘했다. 이 밤은 평생 못 잊을 거야." },
      ],
      presentation: {
        tone: "warm",
        musicResourceId: FH_AUDIO.endingGroup,
        backgroundResourceId: FH_CG_IDS.endingFriendsJump,
        badge: "GROUP ENDING · FRIENDSHIP",
        kicker: "D-DAY · 한빛고 축제 기획부 전원 집합",
        finalTitle: "우리 모두의 불꽃",
        summary: "다섯이 함께 불을 밝힌 한빛 강변의 가을 밤.\n함께 땀 흘린 일주일이 평생 잊지 못할 추억으로 남았다.",
        portraits: "none",
        textSide: "center",
        credits: [
          "D-7: 축제의 밤에 고백할게!",
          "ENDING 4/6 — 우리 모두의 불꽃 (우정 엔딩)",
          "",
          "한시우 · 한유나 · 서도현 · 채소라 · 강민재",
          "다섯이 함께 불을 밝힌 강변의 밤, 청춘은 아직 끝나지 않았다!",
        ].join("\n"),
      },
    },
    {
      id: "fh_ending_normal",
      name: "달콤한 시작 · 노멀 엔딩",
      priority: 30,
      conditions: [{ kind: "variable", variableId: FH_VAR.bondScore, op: ">=", value: 40 }],
      epilogue: [
        { kind: "say", speaker: "한시우", text: "아직 고백까진 한 발 모자랐지만, 오늘 밤 나눈 웃음이 내일로 이어질 것 같다." },
        { kind: "say", speaker: "강민재", text: "오, 시우 표정 좋은데? 축제는 끝났어도 2학기는 아직 길다고!" },
      ],
      presentation: {
        tone: "warm",
        musicResourceId: FH_AUDIO.endingGroup,
        backgroundResourceId: FH_CG_IDS.endingNormalWalk,
        badge: "NORMAL ENDING",
        kicker: "D-DAY · 불꽃이 진 뒤의 산책길",
        finalTitle: "달콤한 시작",
        summary: "고백의 타이밍은 조금 아껴 두었다.\n대신 어제보다 훨씬 가까워진 내일이 기다리고 있다.",
        portraits: "none",
        textSide: "center",
        credits: [
          "D-7: 축제의 밤에 고백할게!",
          "ENDING 5/6 — 달콤한 시작 (노멀 엔딩)",
          "",
          "고백의 타이밍은 조금 아껴 두었다. 대신 더 가까워진 내일이 기다린다.",
        ].join("\n"),
      },
    },
    {
      id: "fh_ending_solo",
      name: "전학생의 첫 축제 · 솔로 엔딩",
      priority: 10,
      conditions: [],
      epilogue: [
        { kind: "say", speaker: "한시우", text: "강물 위로 떨어지는 불꽃을 혼자 바라봤다. 그래도 낯설던 학교가 조금은 내 공간처럼 느껴진다." },
        { kind: "say", speaker: "한시우", text: "다음번엔 조금 더 먼저 다가가 봐야지. 내 첫 한빛고 축제, 안녕!" },
      ],
      presentation: {
        tone: "warm",
        musicResourceId: FH_AUDIO.riverpark,
        backgroundResourceId: FH_CG_IDS.endingSoloRiver,
        badge: "SOLO ENDING",
        kicker: "D-DAY · 전학생의 가을 밤",
        finalTitle: "전학생의 첫 축제",
        summary: "낯설던 학교와 거리가 어느새 익숙한 풍경이 되었다.\n다음번엔 좋아하는 사람에게 한 걸음 먼저 다가가 보자.",
        portraits: "none",
        textSide: "center",
        credits: [
          "D-7: 축제의 밤에 고백할게!",
          "ENDING 6/6 — 전학생의 첫 축제 (솔로 엔딩)",
          "",
          "다음 플레이에서는 좋아하는 사람에게 최애 선물을 건네고 마음을 전해 보자!",
        ].join("\n"),
      },
    },
  ];
  attachFestivalHeartEndingCinematics(endings);
  project.endings = endings;
}

// ── 캐릭터 선물 취향 & 맞춤 선물 건네기(`presentItem`) 빌더 ─────────────────

const GIFT_PREFS: Readonly<Record<"yuna" | "dohyun" | "sora", GiftPrefs>> = {
  yuna: {
    loved: [FH_ITEM.strawberrySando],
    liked: [FH_ITEM.americano, FH_ITEM.sparkler],
    disliked: [],
  },
  dohyun: {
    loved: [FH_ITEM.guitarPick],
    liked: [FH_ITEM.americano, FH_ITEM.sparkler],
    disliked: [],
  },
  sora: {
    loved: [FH_ITEM.tunaOnigiri],
    liked: [FH_ITEM.sparkler, FH_ITEM.strawberrySando],
    disliked: [],
  },
};

const GIFT_RESPONSES: Readonly<Record<"yuna" | "dohyun" | "sora", GiftResponses>> = {
  yuna: {
    loved: "헐, 이거 우리마트 딸기 샌드위치잖아?! 오늘 당 떨어졌는데 어떻게 알았어... 진짜 고마워!",
    liked: "와, 고마워 시우야! 준비하느라 지쳤는데 힘이 확 난다!",
    neutral: "어, 나 주는 거야? 챙겨 줘서 고마워!",
    alreadyGifted: "오늘 벌써 간식 받았잖아~ 마음만으로도 충분해!",
    noItems: "번화가 '우리마트'에서 간식을 사 오면 건네 줄 수 있다.",
  },
  dohyun: {
    loved: "오... 따뜻한 유자꿀차잖아. 마침 연습하느라 목이 좀 칼칼했는데, 시우 너 센스 진짜 좋다.",
    liked: "고마워, 시우야. 마침 목 말랐는데 잘 마실게.",
    neutral: "오, 나한테? 고맙게 받을게.",
    alreadyGifted: "오늘은 아까 챙겨 줬잖아. 고마워, 시우야.",
    noItems: "번화가 '우리마트'에서 따뜻한 음료나 커피를 사 올 수 있다.",
  },
  sora: {
    loved: "...잠깐, 참치마요? 작업하다 배고플 때 딱 먹는 건데 어떻게 알았어. ...잘 먹을게, 고마워.",
    liked: "어... 의외로 센스 있네. 잘 쓸게.",
    neutral: "굳이 나한테까지... 뭐, 받긴 받을게.",
    alreadyGifted: "하루에 두 번씩 챙겨 주면 부담스럽거든? 내일 와.",
    noItems: "우리마트 매대에 간식 많던데. 특히 참치마요 삼각김밥.",
  },
};

function buildGiftCommand(target: "yuna" | "dohyun" | "sora"): Command {
  const prefs = GIFT_PREFS[target];
  const lovedId = prefs.loved?.[0] ?? FH_ITEM.strawberrySando;
  const likedIds = prefs.liked ?? [];
  const resp = GIFT_RESPONSES[target];
  const giftedSw =
    target === "yuna"
      ? FH_SW.giftedYunaToday
      : target === "dohyun"
        ? FH_SW.giftedDohyunToday
        : FH_SW.giftedSoraToday;

  const lovedCgId =
    target === "yuna"
      ? FH_CG_IDS.yunaGiftSandwich
      : target === "dohyun"
        ? FH_CG_IDS.dohyunGiftYuja
        : FH_CG_IDS.soraGiftOnigiri;

  return ifCond(
    swOn(giftedSw),
    [...say(target, resp.alreadyGifted!, "happy")],
    [
      {
        kind: "presentItem",
        prompt: `${CAST_DISPLAY[target]}에게 건넬 선물을 고르자. (하루 1회)`,
        itemIds: [
          FH_ITEM.strawberrySando,
          FH_ITEM.tunaOnigiri,
          FH_ITEM.guitarPick,
          FH_ITEM.americano,
          FH_ITEM.sparkler,
        ],
        consume: true,
        options: [
          {
            itemId: lovedId,
            branch: [
              setSw(giftedSw, true),
              ...cgBeat(lovedCgId, [
                ...say(target, resp.loved!, "blush"),
              ]),
              ...addAffection(target, 12),
            ],
          },
          ...likedIds.map((id) => ({
            itemId: id,
            branch: [
              setSw(giftedSw, true),
              ...say(target, resp.liked!, "happy"),
              ...addAffection(target, 6),
            ],
          })),
        ],
        otherwiseBranch: [
          setSw(giftedSw, true),
          ...say(target, resp.neutral!, "surprised"),
          ...addAffection(target, 3),
        ],
        cancelBranch: [
          ...narrate("선물은 다음에 건네기로 했다."),
        ],
      } as Command,
    ],
  );
}

// ── D-4 더블부킹 질투 이벤트 & 사과 회복 블록 ────────────────────────────────

function buildJealousyRecoveryBranch(target: "yuna" | "dohyun" | "sora"): Command[] {
  const targetNum = target === "yuna" ? 1 : target === "dohyun" ? 2 : 3;
  const lovedItem = target === "yuna" ? FH_ITEM.strawberrySando : target === "dohyun" ? FH_ITEM.guitarPick : FH_ITEM.tunaOnigiri;
  const lovedName = target === "yuna" ? "딸기 생크림 샌드위치" : target === "dohyun" ? "따뜻한 유자꿀차" : "참치마요 삼각김밥";

  const coldLine =
    target === "yuna"
      ? "...어, 시우야. 어제 중간 점검 때 바빴던 거지? 괜찮아, 나 혼자서도 다 정리했어..."
      : target === "dohyun"
        ? "아, 시우. 어제 카페에 못 온 거 신경 쓰지 마. 그냥 조금... 아쉬웠을 뿐이야."
        : "...뭐야, 이제 와서. 어제 강변에서 색감 같이 봐 달랬는데 다른 데 갔잖아. 됐어, 말 걸지 마.";

  const forgiveLine =
    target === "yuna"
      ? "...진짜? 미안해서 일부러 이거까지 사 온 거야? 바보, 그렇게 말하면 화를 못 내잖아... 좋아, 풀렸어!"
      : target === "dohyun"
        ? "하하, 유자차까지 들고 그렇게 진심으로 사과하면 내가 더 미안해지잖아. 알았어, 풀렸어."
        : "...참치마요 들고 그렇게 쩔쩔매면 어떻게 계속 화를 내. 흥, 이번 한 번만 봐줄게.";

  const apologyCgId =
    target === "yuna"
      ? FH_CG_IDS.yunaApologyGinkgo
      : target === "dohyun"
        ? FH_CG_IDS.dohyunApologyWalk
        : FH_CG_IDS.soraApologyLantern;

  return [
    ifCond(swOn(FH_SW.jealousActive), [
      ifCond(stageIs(FH_VAR.jealousTarget, targetNum), [
        ...say(target, coldLine, "sad"),
        choices([
          {
            text: `진심으로 사과하고 ${lovedName}을(를) 건넨다`,
            then: [
              {
                kind: "fork",
                condition: { kind: "item", itemId: lovedItem, present: true },
                then: [
                  { kind: "changeItem", itemId: lovedItem, op: "-=", amount: 1 } as Command,
                  ...cgBeat(apologyCgId, [
                    ...say("siwoo", "그날 정말 미안했어. 계속 네 생각만 났어. 이거... 꼭 전해주고 싶었어.", "blush"),
                    ...say(target, forgiveLine, "blush"),
                  ]),
                  setSw(FH_SW.jealousActive, false),
                  setSw(FH_SW.jealousResolved, true),
                  setVar(FH_VAR.jealousTarget, "=", 0),
                  ...addAffection(target, 18),
                  toastMsg("화해 성공!", `${CAST_DISPLAY[target]}의 마음이 활짝 풀렸다!`, "unlock"),
                  ...addStat("courage", 1),
                  ...addStat("empathy", 1),
                  ...say(target, "후, 이제 기분 완전히 풀렸어! 원래 하려던 축제 준비 마저 같이 할까?", "happy"),
                ],
                else: [
                  ...cgBeat(apologyCgId, [
                    ...say("siwoo", "그날 정말 미안해! 마음이 무거워서 하루 종일 신경 쓰였어.", "sad"),
                    ...say(target, `${lovedName}이라도 사 오면 모를까... 그래도 사과하러 와 줘서 조금은 풀렸어.`, "base"),
                  ]),
                  setSw(FH_SW.jealousActive, false),
                  setSw(FH_SW.jealousResolved, true),
                  setVar(FH_VAR.jealousTarget, "=", 0),
                  ...addAffection(target, 10),
                  ...say(target, "자, 분위기 바꾸자! 오늘 일정 얘기해 볼래?", "happy"),
                ],
              } as Command,
            ],
          },
          {
            text: "일단 한 걸음 물러나 나중에 다시 온다",
            then: [...say(target, "...응. 정리 좀 하고 있을게.", "sad")],
          },
        ]),
      ]),
    ]),
  ];
}

function buildD4DoubleBookingCheck(spots: FestivalHeartMapSpots): Command[] {
  return [
    ifCond(swOff(FH_SW.d4JealousyDone), [
      ifCond(stageAtLeast(FH_VAR.day, 4), [
        // 호감도 20 이상 인원 카운트 (4일차 기준 2명 이상 친밀해지면 더블부킹 발동!)
        setVar(FH_VAR.jealousCount, "=", 0),
        ifCond(stageAtLeast(FH_VAR.affYuna, 20), [setVar(FH_VAR.jealousCount, "+=", 1)]),
        ifCond(stageAtLeast(FH_VAR.affDohyun, 20), [setVar(FH_VAR.jealousCount, "+=", 1)]),
        ifCond(stageAtLeast(FH_VAR.affSora, 20), [setVar(FH_VAR.jealousCount, "+=", 1)]),
        ifCond(stageAtLeast(FH_VAR.jealousCount, 2), [
          setSw(FH_SW.d4JealousyDone, true),
          playSe(FH_AUDIO.seShock),
          shake(260),
          // D-4 중간 점검일: 축제 준비 마감 직전, 친해진 동료들의 긴급 도움 요청이 같은 시각에 겹친다.
          ...showGalleryCg(FH_CG_IDS.d4PhoneCrisis),
          ifCond(
            stageAtLeast(FH_VAR.jealousCount, 3),
            [
              ...narrate("【스마트폰 알림 ×3 · D-4 중간 점검일 17:00】\n방과후가 되자마자 단톡방과 개인 메시지가 동시에 울렸다!\n강민재: \"야 한시우! 중간 점검 날이라 다들 비상 걸렸어. 세 사람한테 한꺼번에 호출 왔는데 어떡하냐?!\""),
            ],
            [
              ...narrate("【스마트폰 알림 ×2 · D-4 중간 점검일 17:00】\n방과후가 되자마자 메시지가 동시에 두 통 날아들었다!\n강민재: \"야 한시우! 중간 점검 날이라 다들 급하게 찾는다. 둘 다 지금 당장 와 달래!\""),
            ],
          ),
          ifCond(stageAtLeast(FH_VAR.affYuna, 20), [
            ...narrate("【메신저 · 한유나】\n\"시우야! 조명 업체에서 동선 급하게 바꿔야 한대. 옥상에서 강변 위치 보면서 같이 확인 좀 해 줄 수 있어?\""),
          ]),
          ifCond(stageAtLeast(FH_VAR.affDohyun, 20), [
            ...narrate("【메신저 · 서도현】\n\"시우야, 앙코르 편곡 녹음본 방금 뽑았는데 제일 먼저 네 의견 듣고 싶어. 지금 커피공방으로 잠깐 올 수 있어?\""),
          ]),
          ifCond(stageAtLeast(FH_VAR.affSora, 20), [
            ...narrate("【메신저 · 채소라】\n\"...야, 포스터 인쇄 넘기기 전에 강변 저녁 빛이랑 색감 최종 대조해야 해. 강변 벤치로 잠깐만 와 줄래?\""),
          ]),
          ...hideGalleryCg(),
          choices([
            {
              text: "한유나가 기다리는 옥상으로 달려간다",
              then: [
                setSw(FH_SW.d4DateYuna, true),
                transfer(FH_MAP.rooftop, Math.max(2, spots.rooftopYuna.x - 1), spots.rooftopYuna.y, "right", "black"),
              ],
            },
            {
              text: "서도현 선배가 기다리는 카페 '커피공방'으로 달려간다",
              then: [
                setSw(FH_SW.d4DateDohyun, true),
                transfer(FH_MAP.cafe, spots.cafeEntry.x, spots.cafeEntry.y, "up", "black"),
              ],
            },
            {
              text: "채소라가 기다리는 강변공원으로 달려간다",
              then: [
                setSw(FH_SW.d4DateSora, true),
                transfer(FH_MAP.riverpark, Math.max(2, spots.riverparkSora.x - 1), spots.riverparkSora.y, "right", "black"),
              ],
            },
          ]),
        ]),
      ]),
    ]),
  ];
}

// ── 캐릭터별 스케줄 & 핵심 이벤트 빌더 ───────────────────────────────────────

const FIXED_MOVEMENT: EventPageMovement = { type: "fixed", speed: 3, frequency: 3 };
const ACTION_TRIGGER: Trigger = { kind: "action" };
const AUTO_TRIGGER: Trigger = { kind: "auto" };
const PARALLEL_TRIGGER: Trigger = { kind: "parallel" };

function npcEvent(config: {
  readonly id: string;
  readonly name: string;
  readonly cid: FestivalHeartCastId;
  readonly characterId: string;
  readonly at: GridPoint;
  readonly facing?: Dir;
  readonly commands: Command[];
  readonly pages?: EventPage[];
  readonly schedule?: NpcScheduleEntry[];
  readonly giftPrefs?: GiftPrefs;
  readonly giftResponses?: GiftResponses;
  readonly talkFriendship?: boolean | { delta?: number };
}): GameEvent {
  const dir = config.facing ?? "down";
  const defaultPages: EventPage[] = config.pages ?? [
    {
      id: `${config.id}_p1`,
      name: config.name,
      conditions: [],
      graphic: castGraphic(config.cid, dir),
      trigger: ACTION_TRIGGER,
      priority: "same",
      movement: FIXED_MOVEMENT,
      commands: config.commands,
    },
  ];
  return {
    id: config.id,
    name: config.name,
    characterId: config.characterId,
    placementRole: "npc",
    x: config.at.x,
    y: config.at.y,
    trigger: ACTION_TRIGGER,
    commands: config.commands,
    pages: defaultPages,
    ...(config.schedule ? { schedule: config.schedule } : {}),
    ...(config.giftPrefs ? { giftPrefs: config.giftPrefs } : {}),
    ...(config.giftResponses ? { giftResponses: config.giftResponses } : {}),
    ...(config.talkFriendship !== undefined ? { talkFriendship: config.talkFriendship } : {}),
  };
}

function propHotspotEvent(id: string, name: string, at: GridPoint, commands: Command[], glow = true): GameEvent {
  return {
    id,
    name,
    x: at.x,
    y: at.y,
    trigger: ACTION_TRIGGER,
    commands,
    pages: [
      {
        id: `${id}_p1`,
        name,
        conditions: [],
        graphic: {},
        trigger: ACTION_TRIGGER,
        priority: "same",
        movement: FIXED_MOVEMENT,
        ...(glow ? { nearSparkle: { radius: 3, preset: "sparkle" as const } } : {}),
        commands,
      },
    ],
  };
}

// ── 8개 맵 이벤트 전체 설치 ──────────────────────────────────────────────────

function installAllEvents(project: Project, spots: FestivalHeartMapSpots): void {
  const classroom = project.maps[FH_MAP.classroom]!;
  const clubroom = project.maps[FH_MAP.clubroom]!;
  const plaza = project.maps[FH_MAP.campusPlaza]!;
  const rooftop = project.maps[FH_MAP.rooftop]!;
  const cafe = project.maps[FH_MAP.cafe]!;
  const konbini = project.maps[FH_MAP.konbini]!;
  const riverpark = project.maps[FH_MAP.riverpark]!;

  // ── 1. 2학년 3반 교실 (`fh_classroom`) ───────────────────────────────────
  // (a) 현실적인 고교 도입 오토런: 9월 전학 후 한 달 반 · 반 대표 준비위원 선발 → 유나 바인더 전달 → 부실 회의 이동
  const openingCmds: Command[] = [
    textAtBottom(),
    setSw(FH_SW.openingDone, true),
    setVar(FH_VAR.day, "=", 1),
    setVar(FH_VAR.slot, "=", 0),
    setVar(FH_VAR.money, "=", 8000),
    { kind: "changeGold", op: "=", amount: 8000 } as Command,
    {
      kind: "locationBanner",
      title: "2학년 3반 교실",
      eyebrow: "10월 · D-7 아침",
      subtitle: "한빛시 가을 불꽃축제 학생 부스 준비 첫날",
      theme: "cinematic",
      durationMs: 2400,
      wait: false,
    } as Command,
    ...showGalleryCg(FH_CG_IDS.openClassMorning),
    ...say("minjae", "야, 9월에 전학 와서 겨우 학교 적응했더니 바로 축제 준비위원 뽑힌 거 실화냐? 일단 반 대표 명찰 이름부터 확인해 봐!", "happy"),
    choices([
      {
        text: "그대로 '한시우'로 시작하기",
        then: [...say("siwoo", "한시우 맞지. 근데 우리 학교가 한빛시 강변 불꽃축제 학생 부스까지 맡는 줄은 몰랐어.", "base")],
      },
      {
        text: "내 이름을 직접 입력할래!",
        then: [
          { kind: "enterHeroName", actorId: DEFAULT_ACTOR_ID, maxLength: 6, showInitialName: true, presentation: "window" } as Command,
          ...say("minjae", "오케이, 명찰 인쇄 완료! 이제 빼도 박도 못하는 2학년 3반 준비위원이네!", "happy"),
        ],
      },
    ]),
    playSe(FH_AUDIO.seShock),
    shake(220),
    setSw(FH_SW.yunaEnteredClass, true),
    ...showGalleryCg(FH_CG_IDS.openYunaBinder),
    ...narrate("드르륵—! 교실 문이 열리며 축제 준비위원장 한유나가 서류 바인더를 안고 들어왔다."),
    ...say("yuna", "시우야! 2학년 3반 대표 맡아 줘서 진짜 고마워. 자, 이거 학생 부스 발주표랑 일정 정리해 둔 준비 바인더야!", "happy"),
    { kind: "changeItem", itemId: FH_ITEM.festivalBudget, op: "+=", amount: 1 } as Command,
    playSe(FH_AUDIO.seItem),
    toastMsg("『축제 준비 바인더』 획득!", "한빛시 불꽃축제 학생 부스 준비 시작", "item"),
    ...say("siwoo", "어, 안녕 유나야! 마침 어디부터 도우면 될지 궁금했는데.", "base"),
    ...say("yuna", "지금 별관 기획부실에 도현 선배랑 소라도 모여 있어! 민재 너도 같이 내려와, 첫 회의 시작하자!", "happy"),
    ...hideGalleryCg(),
    setSw(FH_SW.yunaEnteredClass, false),
    transfer(FH_MAP.clubroom, spots.clubroomMeetingEntry.x, spots.clubroomMeetingEntry.y, "up", "black"),
  ];

  // (a0) 오프닝 전용 한유나 교실 난입 스프라이트 (문이 열릴 때 등장해 부실 이동 직전 퇴장! 재방문 시 유령 클론 잔류 원천 차단)
  classroom.events.push({
    id: "fh_opening_yuna",
    name: "한유나(교실 난입)",
    x: spots.classroomYunaEntry.x,
    y: spots.classroomYunaEntry.y,
    trigger: ACTION_TRIGGER,
    commands: [],
    pages: [
      { id: "fh_op_yuna_hidden", name: "대기", conditions: [swOff(FH_SW.yunaEnteredClass)], graphic: { transparent: true }, trigger: ACTION_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: [] },
      { id: "fh_op_yuna_shown", name: "난입", conditions: [swOn(FH_SW.yunaEnteredClass), swOff(FH_SW.openingDone)], graphic: castGraphic("yuna", "up"), trigger: ACTION_TRIGGER, priority: "same", movement: FIXED_MOVEMENT, commands: [] },
      { id: "fh_op_yuna_done", name: "퇴장 완료", conditions: [swOn(FH_SW.openingDone)], graphic: { transparent: true }, trigger: ACTION_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: [] },
    ],
  });

  classroom.events.push({
    id: "fh_ev_opening_autorun",
    name: "D-7 교실 오프닝",
    x: 1,
    y: 1,
    trigger: AUTO_TRIGGER,
    commands: openingCmds,
    pages: [
      { id: "fh_op_p1", name: "오프닝", conditions: [swOff(FH_SW.openingDone)], graphic: {}, trigger: AUTO_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: openingCmds },
      { id: "fh_op_p2", name: "완료", conditions: [swOn(FH_SW.openingDone)], graphic: {}, trigger: ACTION_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: [] },
    ],
  });

  // (b) 강민재 (단일 정규 NPC · D-DAY 강변 집합 + 시간대별 이동: 아침 교실 → 노을 교정 → 밤 번화가)
  const minjaeSchedule: NpcScheduleEntry[] = [
    { when: { dayRange: [7, 7] }, at: { mapId: FH_MAP.riverpark, x: spots.riverparkMinjae.x, y: spots.riverparkMinjae.y }, facing: "right", activity: "D-DAY 불꽃축제 응원" },
    { when: { timePhase: "morning" }, at: { mapId: FH_MAP.classroom, x: spots.classroomMinjae.x, y: spots.classroomMinjae.y }, facing: "left", activity: "아침 윙맨 브리핑" },
    { when: { timePhase: "day" }, at: { mapId: FH_MAP.classroom, x: spots.classroomMinjae.x, y: spots.classroomMinjae.y }, facing: "left", activity: "교실 쉬는 시간" },
    { when: { timePhase: "evening" }, at: { mapId: FH_MAP.campusPlaza, x: spots.plazaMinjae.x, y: spots.plazaMinjae.y }, facing: "down", activity: "교정 첩보 수집" },
    { when: { timePhase: "night" }, at: { mapId: FH_MAP.downtown, x: spots.downtownMinjae.x, y: spots.downtownMinjae.y }, facing: "down", activity: "번화가 산책" },
  ];

  classroom.events.push(
    npcEvent({
      id: "fh_npc_minjae_class",
      name: "강민재",
      cid: "minjae",
      characterId: FH_CHAR_KEY.minjae,
      at: spots.classroomMinjae,
      facing: "left",
      schedule: minjaeSchedule,
      commands: [
        textAtBottom(),
        ifCond(
          stageAtLeast(FH_VAR.day, 7),
          [...say("minjae", "드디어 D-DAY 불꽃축제다!! 야 시우야, 저기 본무대 앞으로 가자! 오늘 밤 제대로 고백해라!", "happy")],
          [
            ifCond(
              stageIs(FH_VAR.slot, 0),
              [...say("minjae", "오, 시우! 아침 브리핑! 지금은 부실에 유나랑 소라, 옥상에 도현 선배가 있어!", "happy")],
              [
                ifCond(
                  stageIs(FH_VAR.slot, 1),
                  [
                    ...cgBeat(FH_CG_IDS.minjaePlazaCheer, [
                      ...say("minjae", "노을 졌다! 지금 옥상에 유나, 카페에 도현 선배, 강변공원에 소라가 있을 타이밍이야!", "happy"),
                    ]),
                  ],
                  [
                    ...cgBeat(FH_CG_IDS.minjaeDowntownSoda, [
                      ...say("minjae", "밤 번화가 느낌 좋지? 자판기 탄산 하나 마시면서 숨 돌려! 지금 교정에 유나, 강변에 도현 선배, 마트에 소라가 있어!", "happy"),
                    ]),
                  ],
                ),
              ],
            ),
            choices([
              {
                text: "다들 요즘 어디서 지내?",
                then: [
                  ...say("minjae", "유나는 아침마다 부실에 틀어박혀서 발주표 정리하더라. 방과후엔 바람 쐴 겸 옥상 가고, 저녁엔 교정 부스 자리 체크해. 우리마트 딸기 샌드위치 사 가면 엄청 좋아할걸?", "base"),
                  ...say("minjae", "도현 선배는 아침엔 옥상에서 기타 튜닝하고, 방과후엔 사촌 형이 하는 '커피공방'에 죽치고 앉아 있어. 저녁엔 강변 무대 음향 체크! 쌀쌀하니까 따뜻한 유자꿀차 챙겨 가면 딱이야.", "base"),
                  ...say("minjae", "소라는 아침엔 부실에서 포스터 그리고, 노을 질 땐 강변공원 벤치에서 스케치해. 저녁엔 이모네 '우리마트' 일손 돕고 있으니까 참치마요 삼각김밥 하나 슬쩍 건네 봐!", "happy"),
                ],
              },
              {
                text: "용돈·간식·우리 동네 명소는 어디서 챙겨?",
                then: [
                  ...cgBeat(FH_CG_IDS.downtownDusk, [
                    ...say("minjae", "해 질 녘 정문 남쪽 한빛역 번화가로 나가면 카페 '커피공방', '우리마트', '한빛 아케이드·코노', '한빛 약국', '문구·화방', '학교앞 한빛분식', 지하철 '한빛역'까지 모든 건물에 다 들어갈 수 있어!", "happy"),
                    ...say("minjae", "그리고 번화가 북동쪽 '한빛 아파트 101동' 알지? 1층에 무인택배함이랑 우리 집(102호)이 있고, 3층 계단 올라가면 바로 네 방 있는 너희 집(301호)이니까 꼭 들러 봐!", "happy"),
                  ]),
                ],
              },
              {
                text: "중간 점검 날 조심할 거 있어?",
                then: [
                  ...say("minjae", "목요일(D-4)이 축제 중간 점검일이라 다들 예민해질 타이밍이야. 혹시 부르는 데가 겹쳐서 못 챙긴 애 있으면, 다음 날 좋아하는 간식 들고 진심으로 사과해 줘!", "blush"),
                ],
              },
              {
                text: "고마워, 바로 움직일게!",
                then: [...say("minjae", "파이팅! 불꽃놀이 밤엔 후회 없게 제대로 말해 봐!", "happy")],
              },
            ]),
          ],
        ),
      ],
    }),
  );

  // (c) 교탁 서류 정리 (`inspectHotspot` → 배려 +1 + 딸기 산도 1개)
  classroom.events.push(
    propHotspotEvent("fh_ev_classroom_desk", "교탁 축제 서류 더미", spots.classroomDesk, [
      textAtBottom(),
      ifCond(
        swOff(FH_SW.deskSorted),
        [
          ...narrate("교탁 위에 축제 부스 신청서와 반 친구들의 건의함이 어지럽게 쌓여 있다."),
          {
            kind: "inspectHotspot",
            title: "2학년 3반 축제 신청서 정리",
            subtitle: "서류 3곳을 꼼꼼히 확인해 빠진 항목을 챙기자!",
            completedSwitchId: FH_SW.deskSorted,
            allowCancel: false,
            hotspots: [
              { label: "예산 영수증 철", x: 25, y: 40, clueText: "유나가 적어 둔 메모: '부스 조명 전선 2개 추가 필요!'" },
              { label: "공연 타임테이블", x: 55, y: 55, clueText: "도현 선배의 밴드 순서가 피날레 직전으로 배정되어 있다." },
              { label: "포스터 시안 봉투", x: 80, y: 38, clueText: "소라가 밤새 그린 수채화 불꽃 포스터 초안이 고이 들어 있다." },
            ],
          } as Command,
          ...cgBeat(FH_CG_IDS.classLostMemo, [
            ...say("siwoo", "깔끔하게 정리 끝! 어, 구석에 반장이 남긴 손글씨 메모랑 간식 쿠폰도 있네?", "happy"),
          ]),
          ...addStat("empathy", 1),
          ...addPrep(10),
          { kind: "changeItem", itemId: FH_ITEM.strawberrySando, op: "+=", amount: 1 } as Command,
          playSe(FH_AUDIO.seItem),
          toastMsg("『딸기 생크림 샌드위치』 획득!", "반장이 남겨 둔 간식 쿠폰으로 챙겼다", "item"),
        ],
        [...narrate("깔끔하게 정리된 교탁이다. 반 친구들의 기대가 담긴 축제 신청서가 가지런하다.")],
      ),
    ]),
  );

  // ── 2. 축제 기획부실 (`fh_clubroom`) ─────────────────────────────────────
  // (a) 부실 첫 모임 전용 임시 엑스트라 (도현·민재가 첫 오리엔테이션 동안 실제 방에 서 있다가 해산 페이드와 함께 퇴장!)
  const makeIntroGuest = (id: string, name: string, cid: FestivalHeartCastId, x: number, y: number, dir: Dir): GameEvent => ({
    id,
    name,
    x,
    y,
    trigger: ACTION_TRIGGER,
    commands: [],
    pages: [
      { id: `${id}_p1`, name: "첫 모임 참석", conditions: [swOff(FH_SW.clubIntroDone)], graphic: castGraphic(cid, dir), trigger: ACTION_TRIGGER, priority: "same", movement: FIXED_MOVEMENT, commands: [] },
      { id: `${id}_p2`, name: "해산 후 퇴장", conditions: [swOn(FH_SW.clubIntroDone)], graphic: { transparent: true }, trigger: ACTION_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: [] },
    ],
  });
  clubroom.events.push(
    makeIntroGuest("fh_intro_dohyun", "서도현(첫 모임)", "dohyun", spots.clubroomDohyun.x, spots.clubroomDohyun.y, "down"),
    makeIntroGuest("fh_intro_minjae", "강민재(첫 모임)", "minjae", spots.clubroomMinjae.x, spots.clubroomMinjae.y, "right"),
  );

  // (a2) 부실 첫 모임 오토런 (전원 5인 집합 → 각자 담당 장소로 해산!)
  const clubIntroCmds: Command[] = [
    textAtBottom(),
    setSw(FH_SW.yunaEnteredClass, false),
    {
      kind: "locationBanner",
      title: "축제 기획부실",
      eyebrow: "D-7 · 아지트",
      subtitle: "한빛고 불꽃축제 준비 본부",
      theme: "cinematic",
      durationMs: 2200,
      wait: false,
    } as Command,
    ...showGalleryCg(FH_CG_IDS.clubWelcome),
    ...say("yuna", "다들 모였네! 이번 2학년 3반 준비위원 한시우야. 9월에 전학 왔는데도 눈치 빨라서 엄청 든든할 거야!", "happy"),
    ...say("dohyun", "어, 시우 반가워. 밴드부 3학년 서도현이야. 강변 불꽃축제 학생 무대 음향 맡고 있어. 난 먼저 옥상 올라가서 기타 튜닝 좀 하고 있을게.", "happy"),
    ...say("sora", "...채소라야. 미술부 포스터 담당. 아침엔 부실에서 작업하고, 저녁엔 이모네 마트 일손 도우러 가니까 급한 건 낮에 말해 줘.", "base"),
    ...say("minjae", "오, 든든하다! 시우야, 저 앞 화이트보드에 포스터 시안이랑 일정표 붙여 놨대. 난 반 애들 신청서 더 걷어 올게!", "happy"),
    ...say("yuna", "좋아, 다들 자기 파트 챙기자! 일주일 뒤 금요일 밤, 한빛시 강변 불꽃축제 학생 부스 꼭 멋지게 해내자!", "blush"),
    ...hideGalleryCg(),
    ...fadeOut(220),
    setSw(FH_SW.clubIntroDone, true),
    ...fadeIn(240),
    toastMsg("자유 행동 시작!", "교정 전 건물(본관·별관·체육관)과 번화가·한빛아파트(301호 우리 집)·한빛역을 모두 탐험하자!", "quest"),
  ];

  clubroom.events.push({
    id: "fh_ev_club_intro",
    name: "부실 첫 모임",
    x: 1,
    y: 1,
    trigger: AUTO_TRIGGER,
    commands: clubIntroCmds,
    pages: [
      { id: "fh_club_intro_p1", name: "첫 모임", conditions: [swOff(FH_SW.clubIntroDone)], graphic: {}, trigger: AUTO_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: clubIntroCmds },
      { id: "fh_club_intro_p2", name: "완료", conditions: [swOn(FH_SW.clubIntroDone)], graphic: {}, trigger: ACTION_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: [] },
    ],
  });

  // (b) 부실 화이트보드: 3연속 포스터 교정 챌린지(`Timed Choice` ×3) + `changeTile` 포스터 장식 + 시간 진행
  clubroom.events.push(
    propHotspotEvent("fh_ev_club_whiteboard", "축제 기획 화이트보드", spots.clubroomWhiteboard, [
      textAtBottom(),
      ...narrate("【한빛고 불꽃축제 D-Day 현황판】\n오늘의 기획부 업무를 선택하거나 시간대를 넘길 수 있다."),
      choices([
        {
          text: "포스터 최종 오타 교정하기",
          then: [
            setVar(FH_VAR.quizScore, "=", 0),
            ifCond(
              stageIs(FH_VAR.slot, 0),
              [...say("yuna", "좋아! 인쇄소 넘기기 전에 최종 3가지 항목만 빠르게 검수하자! 마감 직전이라 시간 안에 정확히 잡아 줘!", "happy"), clearBust()],
              [...narrate("화이트보드에 유나가 빨간 펜으로 붙여 둔 '포스터 최종 교정 체크리스트'가 있다. 인쇄 마감 전 틀린 곳을 잡아내자!")],
            ),
            // Q1: 일시·장소
            m2("Timed Choice", {
              prompt: "[1/3] 메인 포스터의 축제 일시·장소 표기로 올바른 것은?",
              options: "10월 마지막 금요일 19:00 · 한빛 강변 불꽃공원\n10월 마지막 토요일 21:00 · 한빛 강변 불꽃공원\n10월 마지막 금요일 19:00 · 한빛고 운동장 지하",
              timeLimitMs: 5500,
              resultVariableId: FH_VAR.quizResult,
            }),
            ifCond(stageIs(FH_VAR.quizResult, 1), [playSe(FH_AUDIO.seChime), setVar(FH_VAR.quizScore, "+=", 1)], [playSe(FH_AUDIO.seShock)]),
            // Q2: 오타 검수
            m2("Timed Choice", {
              prompt: "[2/3] 하단 공연 안내문 중 오타와 오류가 없는 문구는?",
              options: "밴드부 피날래 무대 · 학생 부스 무료 입장\n밴드부 피날레 무대 · 학생 부스 무료 입장\n밴드부 피날레 무대 · 입장료 5만 원",
              timeLimitMs: 5500,
              resultVariableId: FH_VAR.quizResult,
            }),
            ifCond(stageIs(FH_VAR.quizResult, 2), [playSe(FH_AUDIO.seChime), setVar(FH_VAR.quizScore, "+=", 1)], [playSe(FH_AUDIO.seShock)]),
            // Q3: 현실적인 학생회 부스 지원금 검산 (50만 원)
            m2("Timed Choice", {
              prompt: "[3/3] 학생회 부스 지원금 50만 원 중 조명 대여(20만)·인쇄(15만)·자재(10만) 지출 후 잔액은?",
              options: "15만 원\n0원\n5만 원",
              timeLimitMs: 6000,
              resultVariableId: FH_VAR.quizResult,
            }),
            ifCond(stageIs(FH_VAR.quizResult, 3), [playSe(FH_AUDIO.seChime), setVar(FH_VAR.quizScore, "+=", 1)], [playSe(FH_AUDIO.seShock)]),
            // 결과 판정 (3/3 퍼펙트 · 2/3 양호 · 0~1/3 실패)
            ifCond(
              stageAtLeast(FH_VAR.quizScore, 3),
              [
                ...cgBeat(FH_CG_IDS.clubPosterWork, [
                  ifCond(
                    stageIs(FH_VAR.slot, 0),
                    [...say("yuna", "3문제 전부 퍼펙트!! 시우 너 진짜 교정의 신이야! 바로 인쇄소 넘기고 벽에 붙이자!", "blush")],
                    [...narrate("3/3 퍼펙트 교정 완료! 유나에게 인증샷을 보내자 3초 만에 하트 이모티콘 폭탄이 날아왔다!")],
                  ),
                ]),
                ...addStat("empathy", 2),
                ...addAffection("yuna", 11),
                ...addPrep(15),
                ifCond(swOff(FH_SW.clubPostersUp), [
                  setSw(FH_SW.clubPostersUp, true),
                  ...applyTileChanges(spots.clubroomPosterChanges),
                  flash("white", 260),
                  toastMsg("부실 벽에 축제 포스터가 걸렸다!", "완벽한 교정 덕분에 한층 화사해졌다", "unlock"),
                ]),
              ],
              [
                ifCond(
                  stageAtLeast(FH_VAR.quizScore, 2),
                  [
                    ...cgBeat(FH_CG_IDS.clubPosterWork, [
                      ifCond(
                        stageIs(FH_VAR.slot, 0),
                        [...say("yuna", "3문제 중 2개 정답! 아슬아슬하게 마감 세이프야, 고마워 시우야!", "happy")],
                        [...narrate("2/3 양호! 빠진 한 곳만 메모해 두고 완성본 포스터를 벽에 붙였다.")],
                      ),
                    ]),
                    ...addStat("empathy", 1),
                    ...addAffection("yuna", 7),
                    ...addPrep(10),
                    ifCond(swOff(FH_SW.clubPostersUp), [
                      setSw(FH_SW.clubPostersUp, true),
                      ...applyTileChanges(spots.clubroomPosterChanges),
                      flash("white", 220),
                      toastMsg("부실 벽에 축제 포스터가 걸렸다!", "화이트보드 옆이 한층 화사해졌다", "unlock"),
                    ]),
                  ],
                  [
                    ifCond(
                      stageIs(FH_VAR.slot, 0),
                      [...say("yuna", "으악, 오타를 두 개나 놓쳤잖아! 재인쇄할 뻔했네... 다음엔 정신 바짝 차리고 다시 보자!", "surprised")],
                      [...narrate("교정 실수가 많아 포스터 인쇄가 보류됐다... 다음 슬롯에 다시 꼼꼼히 검수해 보자.")],
                    ),
                    ...addAffection("yuna", 2),
                    ...addPrep(3),
                  ],
                ),
              ],
            ),
            ...advanceOneSlot(spots),
          ],
        },
        {
          text: "다음 시간대로 넘기기 (아침 → 방과후 노을 → 밤 → 다음 날)",
          then: [...advanceOneSlot(spots)],
        },
        {
          text: "남은 준비를 마치고 축제 당일 밤으로 넘어가기",
          then: [
            ifCond(
              stageAtLeast(FH_VAR.day, 5),
              [
                ...cgBeat(FH_CG_IDS.clubLateSnacks, [
                  ...narrate("남은 이틀 동안 부실에서 야식을 나눠 먹으며 부스 설치와 리허설을 모두 마쳤다.\n마침내 10월의 마지막 금요일 밤 — 한빛 강변 불꽃공원으로 향한다!"),
                ]),
                ...fadeOut(280),
                ...syncClockToDdayNight(),
                transfer(FH_MAP.riverpark, spots.riverparkEntry.x, spots.riverparkEntry.y, "right", "black"),
              ],
              [
                ...narrate("아직 목요일 중간 점검도 끝나지 않았다! 조금 더 학교와 번화가를 돌아다니며 축제 준비를 챙기자."),
              ],
            ),
          ],
        },
        {
          text: "그만 보기",
          then: [],
        },
      ]),
    ]),
  );

  // (c) 한유나 (단일 정규 NPC · D-DAY 강변 집합 + 아침 부실 → 노을 옥상 → 밤 교정 광장 · 분신 0)
  const yunaSchedule: NpcScheduleEntry[] = [
    { when: { dayRange: [7, 7] }, at: { mapId: FH_MAP.riverpark, x: spots.riverparkYuna.x, y: spots.riverparkYuna.y }, facing: "right", activity: "D-DAY 불꽃축제 본무대" },
    { when: { timePhase: "morning" }, at: { mapId: FH_MAP.clubroom, x: spots.clubroomYuna.x, y: spots.clubroomYuna.y }, facing: "down", activity: "예산표 정리" },
    { when: { timePhase: "day" }, at: { mapId: FH_MAP.clubroom, x: spots.clubroomYuna.x, y: spots.clubroomYuna.y }, facing: "down", activity: "예산표 정리" },
    { when: { timePhase: "evening" }, at: { mapId: FH_MAP.rooftop, x: spots.rooftopYuna.x, y: spots.rooftopYuna.y }, facing: "up", activity: "노을 보며 휴식" },
    { when: { timePhase: "night" }, at: { mapId: FH_MAP.campusPlaza, x: spots.plazaYuna.x, y: spots.plazaYuna.y }, facing: "down", activity: "교정 부스 야간 실사" },
  ];

  const yunaDialogueCmds: Command[] = [
    textAtBottom(),
    ifCond(
      stageAtLeast(FH_VAR.day, 7),
      [...say("yuna", "시우야!! 드디어 D-DAY 불꽃놀이 밤이야! 본무대 앞으로 와, 곧 카운트다운 시작해!", "blush")],
      [
        ...buildJealousyRecoveryBranch("yuna"),
        ifCond(
          stageIs(FH_VAR.slot, 0),
      [
        ...say("yuna", "어, 시우야! 마침 잘 왔어. 아침부터 타임테이블 때문에 머리가 터질 것 같았거든~", "happy"),
        choices([
          {
            text: "같이 발주표 정리하며 이야기 듣기",
            then: [
              ifCond(
                swOff(FH_SW.yunaEvent1),
                [
                  setSw(FH_SW.yunaEvent1, true),
                  ...cgBeat(FH_CG_IDS.yunaTiredAlone, [
                    ...say("yuna", "사실... 작년 학생 부스 맡았을 때 내가 혼자 다 끌어안다가 조명 발주를 놓쳤거든. 애들한테 너무 미안했어.", "sad"),
                    ...say("siwoo", "올해는 혼자가 아니잖아. 목요일 중간 점검 때도 빠진 거 있으면 내가 같이 뛰어다닐게.", "base"),
                    ...say("yuna", "...너 진짜 반칙이야. 그렇게 담백하게 말해 주면 눈물 나려고 하잖아.", "blush"),
                  ]),
                  ...addAffection("yuna", 11),
                  ...addStat("empathy", 1),
                  ...addPrep(12),
                ],
                [
                  ...cgBeat(FH_CG_IDS.yunaClubSchedule, [
                    ...say("yuna", "시우랑 같이 정리하니까 10분 만에 끝났네! 너 진짜 기획부 에이스야!", "happy"),
                  ]),
                  ...addAffection("yuna", 8),
                  ...addPrep(8),
                ],
              ),
              ...advanceOneSlot(spots),
            ],
          },
          { text: "선물 건네기", then: [buildGiftCommand("yuna")] },
          { text: "잠깐 얼굴만 보러 왔어!", then: [...say("yuna", "히히, 들러 줘서 고마워! 노을 질 때 옥상에서도 보자!", "blush")] },
        ]),
      ],
      [
        ifCond(
          stageIs(FH_VAR.slot, 1),
          [
            ...say("yuna", "시우야! 여기 옥상 난간에 서면 강변 불꽃공원 무대가 저 멀리까지 다 보여!", "happy"),
            choices([
              {
                text: "유나와 나란히 서서 노을 바라보기",
                then: [
                  ifCond(
                    swOff(FH_SW.yunaEvent2),
                    [
                      setSw(FH_SW.yunaEvent2, true),
                      ...cgBeat(FH_CG_IDS.yunaRooftopSunset, [
                        ...say("yuna", "있잖아... 불꽃 터질 때 제일 먼저 네 얼굴 보고 싶을 것 같아. ...방금 건 못 들은 걸로 해!", "blush"),
                      ]),
                      ...addAffection("yuna", 12),
                      ...addStat("empathy", 1),
                      ...addPrep(8),
                    ],
                    [
                      ...cgBeat(FH_CG_IDS.yunaRooftopSunset, [
                        ...say("yuna", "노을 색깔 진짜 예쁘다... 시우랑 여기 서 있으면 준비하느라 지친 게 싹 풀려.", "blush"),
                      ]),
                      ...addAffection("yuna", 8),
                      ...addStat("empathy", 1),
                    ],
                  ),
                  ...advanceOneSlot(spots),
                ],
              },
              { text: "선물 건네기", then: [buildGiftCommand("yuna")] },
              { text: "바람 좀 쐬다 갈게!", then: [...say("yuna", "응! 밤에는 교정 광장 쪽 부스 자리 점검할 거니까 이따 들러!", "happy")] },
            ]),
          ],
          [
            ...say("yuna", "밤바람 진짜 시원하지 않아? 가로등 켜진 교정 보니까 진짜 축제 코앞인 게 실감 나!", "happy"),
            choices([
              {
                text: "교정 부스 동선 같이 점검하기",
                then: [
                  ifCond(
                    swOff(FH_SW.yunaEvent3),
                    [
                      ifCond(
                        stageAtLeast(FH_VAR.affYuna, 38),
                        [
                          setSw(FH_SW.yunaEvent3, true),
                          ...cgBeat(FH_CG_IDS.yunaStage3Smile, [
                            ...say("yuna", "잠깐만, 시우야... 가로등 아래서 말하려니까 좀 떨리는데.", "blush"),
                            ...say("yuna", "축제 끝나고 나서도... 지금처럼 둘이서 하교해도 돼? 부장 권한이 아니라, 그냥 한유나로서 부탁하는 거야.", "blush"),
                            ...say("siwoo", "당연하지. 축제가 끝나도, 그다음 주에도 같이 걷자.", "happy"),
                            ...say("yuna", "...약속했다? D-DAY 불꽃 아래서, 제대로 답 들을 거야!", "blush"),
                          ]),
                          ...addAffection("yuna", 12),
                          ...addStat("empathy", 1),
                          ...addPrep(8),
                        ],
                        [
                          ...cgBeat(FH_CG_IDS.yunaPlazaLamps, [
                            ...say("yuna", "늦은 시간까지 같이 챙겨 줘서 진짜 고마워, 시우야. 내일 아침에도 부실에서 보자!", "blush"),
                          ]),
                          ...addAffection("yuna", 8),
                          ...addStat("empathy", 1),
                          ...addPrep(6),
                        ],
                      ),
                    ],
                    [
                      ...cgBeat(FH_CG_IDS.yunaPlazaLamps, [
                        ...say("yuna", "늦은 시간까지 같이 챙겨 줘서 진짜 고마워, 시우야. 내일 아침에도 부실에서 보자!", "blush"),
                      ]),
                      ...addAffection("yuna", 8),
                      ...addStat("empathy", 1),
                      ...addPrep(6),
                    ],
                  ),
                  ...advanceOneSlot(spots),
                ],
              },
              { text: "선물 건네기", then: [buildGiftCommand("yuna")] },
              { text: "조심해서 들어가!", then: [...say("yuna", "응! 너도 푹 쉬고 내일 아침 부실에서 봐!", "happy")] },
            ]),
          ],
        ),
      ],
    ),
      ],
    ),
  ];

  clubroom.events.push(
    npcEvent({
      id: "fh_npc_yuna_club",
      name: "한유나",
      cid: "yuna",
      characterId: FH_CHAR_KEY.yuna,
      at: spots.clubroomYuna,
      facing: "down",
      schedule: yunaSchedule,
      commands: yunaDialogueCmds,
    }),
  );

  // ── 3. 한빛고 교정 광장 (`fh_campus_plaza`) ───────────────────────────────
  plaza.events.push(
    propHotspotEvent("fh_ev_plaza_notice", "한빛고 축제 안내판", spots.plazaNotice, [
      textAtBottom(),
      ...cgBeat(FH_CG_IDS.plazaGinkgoWalk, [
        ...narrate("【한빛고 캠퍼스 & 한빛역 번화가 전 건물 안내】\n• 별관(서쪽): 급식·매점 · 실내 음료 자판기 · 축제 기획부실 · 화장실\n• 본관(중앙): 복도 · 1027 비밀 사물함 · 2-3 교실 · 학생회실 · 동쪽 옥상 계단\n• 실내체육관(동쪽): 농구 코트 · 축제 음향 리허설 무대 · 기구창고 · 탈의실\n• 번화가(남쪽): 커피공방 · 우리마트 · 한빛 아케이드/코노 · 한빛 약국 · 문구/화방 · 한빛분식 · 한빛역 지하철 · 한빛 아파트 101동(102호 민재네 · 301호 우리 집!)"),
      ]),
    ]),
  );

  // ── 4. 한빛고 옥상 (`fh_rooftop`) ─────────────────────────────────────────
  const dohyunSchedule: NpcScheduleEntry[] = [
    { when: { dayRange: [7, 7] }, at: { mapId: FH_MAP.riverpark, x: spots.riverparkDohyun.x, y: spots.riverparkDohyun.y }, facing: "left", activity: "D-DAY 앙코르 무대 대기" },
    { when: { timePhase: "morning" }, at: { mapId: FH_MAP.rooftop, x: spots.rooftopDohyun.x, y: spots.rooftopDohyun.y }, facing: "down", activity: "아침 기타 리프 연습" },
    { when: { timePhase: "day" }, at: { mapId: FH_MAP.rooftop, x: spots.rooftopDohyun.x, y: spots.rooftopDohyun.y }, facing: "left", activity: "옥상 리프 연습" },
    { when: { timePhase: "evening" }, at: { mapId: FH_MAP.cafe, x: spots.cafeDohyun.x, y: spots.cafeDohyun.y }, facing: "down", activity: "카페 아메리카노 휴식" },
    { when: { timePhase: "night" }, at: { mapId: FH_MAP.riverpark, x: spots.riverparkDohyun.x, y: spots.riverparkDohyun.y }, facing: "up", activity: "강변 무대 사운드 체크" },
  ];

  // (a) 서도현 (단일 정규 NPC · D-DAY 강변 집합 + 아침 옥상 → 노을 카페 → 밤 강변 무대 · 분신 0)
  rooftop.events.push(
    npcEvent({
      id: "fh_npc_dohyun_rooftop",
      name: "서도현",
      cid: "dohyun",
      characterId: FH_CHAR_KEY.dohyun,
      at: spots.rooftopDohyun,
      facing: "down",
      schedule: dohyunSchedule,
      commands: [
        textAtBottom(),
        ifCond(
          stageAtLeast(FH_VAR.day, 7),
          [...say("dohyun", "시우야, 방금 앙코르 곡 튜닝 끝냈어. 본무대 앞에서 불꽃 시작하자!", "blush")],
          [
            ...buildJealousyRecoveryBranch("dohyun"),
            ifCond(
              stageIs(FH_VAR.slot, 0),
          [
            ...cgBeat(FH_CG_IDS.dohyunRooftopMorning, [
              ...say("dohyun", "어, 시우 올라왔네. 마침 피날레 곡 브릿지 부분 박자 맞춰 줄 사람이 필요했는데.", "happy"),
            ]),
            choices([
              {
                text: "기타 3마디 리듬 맞춰 보기",
                then: [
                  setVar(FH_VAR.comboScore, "=", 0),
                  ...say("dohyun", "인트로·브릿지·피날레 3마디 연속으로 간다! 갈수록 템포가 빨라지니까 집중해. 하나, 둘, 셋—!", "happy"),
                  clearBust(),
                  // Beat 1 (인트로)
                  {
                    kind: "actionGauge",
                    label: "[1/3] 인트로 리프 박자!",
                    durationMs: 2100,
                    style: "cast",
                    allowCancel: false,
                    resultSwitchId: FH_SW.guitarSuccess,
                  } as Command,
                  ifCond(swOn(FH_SW.guitarSuccess), [playSe(FH_AUDIO.seChime), setVar(FH_VAR.comboScore, "+=", 1)], [playSe(FH_AUDIO.seShock)]),
                  // Beat 2 (브릿지)
                  {
                    kind: "actionGauge",
                    label: "[2/3] 브릿지 빌드업!",
                    durationMs: 1700,
                    style: "gather",
                    allowCancel: false,
                    resultSwitchId: FH_SW.guitarSuccess,
                  } as Command,
                  ifCond(swOn(FH_SW.guitarSuccess), [playSe(FH_AUDIO.seChime), setVar(FH_VAR.comboScore, "+=", 1)], [playSe(FH_AUDIO.seShock)]),
                  // Beat 3 (피날레 드롭)
                  {
                    kind: "actionGauge",
                    label: "[3/3] 피날레 앙코르 드롭!!",
                    durationMs: 1350,
                    style: "unlock",
                    allowCancel: false,
                    resultSwitchId: FH_SW.guitarSuccess,
                  } as Command,
                  ifCond(swOn(FH_SW.guitarSuccess), [playSe(FH_AUDIO.seChime), setVar(FH_VAR.comboScore, "+=", 1)], [playSe(FH_AUDIO.seShock)]),
                  ifCond(
                    stageAtLeast(FH_VAR.comboScore, 3),
                    [
                      flash("white", 220),
                      ...cgBeat(FH_CG_IDS.dohyunGuitarLesson, [
                        ...say("dohyun", "3마디 풀 콤보 S랭크!! 소름 돋았어. 사실 이번 축제 끝나면 부모님 말씀대로 음악 접으려 했거든...", "blush"),
                        ifCond(swOff(FH_SW.dohyunEvent1), [
                          setSw(FH_SW.dohyunEvent1, true),
                          ...say("siwoo", "선배 기타 소리는 꼭 계속 들려야 해요. 접지 마요, 제가 첫 번째 팬 할게요.", "base"),
                          ...say("dohyun", "...후배한테 이렇게 크게 한 방 맞을 줄 몰랐네. 고마워, 시우야. 진심으로.", "blush"),
                        ], []),
                      ]),
                      ...addAffection("dohyun", 13),
                      ...addStat("courage", 2),
                      ...addPrep(12),
                    ],
                    [
                      ifCond(
                        stageAtLeast(FH_VAR.comboScore, 2),
                        [
                          ...cgBeat(FH_CG_IDS.dohyunGuitarLesson, [
                            ...say("dohyun", "3마디 중 2개 적중! 템포 빨라졌는데 꽤 잘 따라왔네. 사실 이번 축제가 내 마지막 무대일지도 몰라서 신경이 좀 쓰였어.", "happy"),
                            ifCond(swOff(FH_SW.dohyunEvent1), [
                              setSw(FH_SW.dohyunEvent1, true),
                              ...say("siwoo", "선배 기타 소리는 꼭 계속 들려야 해요. 제가 첫 번째 팬 할게요.", "base"),
                              ...say("dohyun", "...그 말, 의외로 큰 힘이 되네. 고마워 시우야.", "blush"),
                            ], []),
                          ]),
                          ...addAffection("dohyun", 9),
                          ...addStat("courage", 1),
                          ...addPrep(8),
                        ],
                        [
                          ...say("dohyun", "하하, 박자가 완전 산으로 갔는데? 그래도 안 도망치고 끝까지 쳐 줬네. 다음엔 내가 템포 맞춰 줄게!", "surprised"),
                          ...addAffection("dohyun", 3),
                          ...addStat("courage", 1),
                          ...addPrep(3),
                        ],
                      ),
                    ],
                  ),
                  ...advanceOneSlot(spots),
                ],
              },
              { text: "선물 건네기", then: [buildGiftCommand("dohyun")] },
              { text: "바람 쐬고 내려갈게요!", then: [...say("dohyun", "응, 방과후엔 사촌 형이 하는 '커피공방'에서 가사 쓸 거니까 시간 되면 들러.", "happy")] },
            ]),
          ],
          [
            ifCond(
              stageIs(FH_VAR.slot, 1),
              [
                ...say("dohyun", "어, 시우. 여기 커피공방 원두 향 좋지? 사촌 형 가게라 가사 막힐 때마다 이 구석 자리에 앉아 있거든.", "base"),
                choices([
                  {
                    text: "새 곡 가사 같이 떠올려 보기",
                    then: [
                      ifCond(
                        swOff(FH_SW.dohyunEvent2),
                        [
                          setSw(FH_SW.dohyunEvent2, true),
                          ...cgBeat(FH_CG_IDS.dohyunCafeCorner, [
                            ...say("siwoo", "'일주일 뒤 터질 불꽃보다 네 눈빛이 더 선명해'... 좀 오글거리나요?", "blush"),
                            ...say("dohyun", "...아니, 딱 좋아. 지금 그 한 줄 후렴에 넣어서 목요일 중간 점검 때 데모 들려줄게.", "blush"),
                          ]),
                          ...addAffection("dohyun", 11),
                          ...addStat("courage", 1),
                          ...addPrep(8),
                        ],
                        [
                          ...cgBeat(FH_CG_IDS.dohyunCafeCorner, [
                            ...say("dohyun", "네가 써 준 구절 덕분에 2절까지 한 번에 풀렸어. 고마워, 시우야.", "blush"),
                          ]),
                          ...addAffection("dohyun", 8),
                          ...addStat("courage", 1),
                        ],
                      ),
                      ...advanceOneSlot(spots),
                    ],
                  },
                  { text: "선물 건네기", then: [buildGiftCommand("dohyun")] },
                  { text: "방해 안 할게요!", then: [...say("dohyun", "방해는 무슨, 밤엔 강변 무대 사운드 체크하러 갈 거야.", "happy")] },
                ]),
              ],
              [
                ...say("dohyun", "강바람 맞으며 앰프 울려 보니까 진짜 공연장 같네. 시우야, 밸런스 좀 들어 줄래?", "happy"),
                choices([
                  {
                    text: "강변 무대 사운드 체크 돕기",
                    then: [
                      ifCond(
                        swOff(FH_SW.dohyunEvent3),
                        [
                          ifCond(
                            stageAtLeast(FH_VAR.affDohyun, 38),
                            [
                              setSw(FH_SW.dohyunEvent3, true),
                              ...cgBeat(FH_CG_IDS.dohyunRiverSoundcheck, [
                                ...say("dohyun", "시우야, 방금 네가 써 준 가사로 데모 녹음 끝냈어. 제일 먼저 들려주고 싶어서.", "blush"),
                                ...say("siwoo", "선배 목소리랑 기타가 강물 소리랑 섞이니까... 진짜 영화 같아요.", "happy"),
                                ...say("dohyun", "부모님한테도 말씀드렸어. 음악 계속 하겠다고. ...네가 내 편 해 줘서 용기가 났어. D-DAY 밤, 무대 끝나고 꼭 기다려 줘.", "blush"),
                              ]),
                              ...addAffection("dohyun", 12),
                              ...addStat("courage", 2),
                              ...addPrep(8),
                            ],
                            [
                              ...cgBeat(FH_CG_IDS.dohyunRiverSoundcheck, [
                                ...say("dohyun", "객석에서 네가 고개 끄덕여 주니까 긴장이 싹 사라지네. 본 공연 때도 거기 서 있어 줘.", "blush"),
                              ]),
                              ...addAffection("dohyun", 8),
                              ...addStat("courage", 1),
                              ...addPrep(6),
                            ],
                          ),
                        ],
                        [
                          ...cgBeat(FH_CG_IDS.dohyunRiverSoundcheck, [
                            ...say("dohyun", "객석에서 네가 고개 끄덕여 주니까 긴장이 싹 사라지네. 본 공연 때도 거기 서 있어 줘.", "blush"),
                          ]),
                          ...addAffection("dohyun", 8),
                          ...addStat("courage", 1),
                          ...addPrep(6),
                        ],
                      ),
                      ...advanceOneSlot(spots),
                    ],
                  },
                  { text: "선물 건네기", then: [buildGiftCommand("dohyun")] },
                  { text: "화이팅이에요 선배!", then: [...say("dohyun", "고마워! 내일 아침엔 또 옥상에서 보자.", "happy")] },
                ]),
              ],
            ),
          ],
        ),
          ],
        ),
      ],
    }),
  );

  // (b) 옥상 난간 전망 스팟 — 인터랙티브 4지점 한빛시 파노라마 탐색(`inspectHotspot`) 탑재!
  rooftop.events.push(
    propHotspotEvent("fh_ev_rooftop_fence", "노을이 보이는 옥상 난간", spots.rooftopFenceSpot, [
      textAtBottom(),
      ifCond(
        stageIs(FH_VAR.slot, 1),
        [
          ...narrate("붉은 노을이 한빛 강변 불꽃공원 무대까지 길게 물들인다. 바로 옆에서 한유나가 난간에 기대어 바람을 맞고 있다."),
        ],
        [
          ...narrate("한빛고 옥상에서 내려다보는 한빛시와 강변 전경이 탁 트여 있다.\n(방과후 노을 시간대인 17:00에 올라오면 한유나와 노을을 함께 볼 수 있다!)"),
        ],
      ),
      choices([
        {
          text: "한빛시 파노라마 전망을 자세히 살핀다 (4곳 인터랙티브 탐색!)",
          then: [
            clearBust(),
            {
              kind: "inspectHotspot",
              title: "한빛고 옥상 파노라마 전망대",
              subtitle: "4곳의 랜드마크를 눌러 한빛시 축제 준비 현황과 숨은 단서를 확인하세요! (숫자키 1~4 가능)",
              allowCancel: true,
              completedSwitchId: FH_EXP_SW.rooftopPanoramaDone,
              hotspots: [
                {
                  label: "한빛고 교정 환영 아치 & 체육관",
                  x: 24,
                  y: 66,
                  clueText: "정문 은행나무 가로수길 위로 '환영' 축제 아치와 분수대가 반짝인다! 동쪽 실내체육관 무대와 서쪽 별관 실내 자판기에도 학생들이 모여 있다.",
                  switchId: FH_EXP_SW.rooftopPin1,
                },
                {
                  label: "한빛역 앞 번화가 & 한빛 아파트",
                  x: 48,
                  y: 44,
                  clueText: "분수 광장을 따라 아케이드·코노, 약국, 문구·화방, 한빛분식, 한빛역, 그리고 우리 집(301호)과 민재네(102호)가 있는 한빛 아파트 101동이 한눈에 보인다! 아파트 1층 무인택배함도 확인해 보자.",
                  switchId: FH_EXP_SW.rooftopPin2,
                },
                {
                  label: "카페 '커피공방' 지붕",
                  x: 68,
                  y: 54,
                  clueText: "따뜻한 원두 볶는 김이 피어오른다. 창가 방명록과 본관 복도 비밀 사물함(4자리 암호) 사이에 뭔가 연결된 이야기가 숨어 있다!",
                  switchId: FH_EXP_SW.rooftopPin3,
                },
                {
                  label: "한빛 강변 불꽃 발사대",
                  x: 84,
                  y: 26,
                  clueText: "강변 무대 양옆 깃발과 청사초롱이 바람에 펄럭이고, 동쪽 비단잉어 연못이 반짝인다. D-DAY 20:00 불꽃이 여기서 터진다!",
                  switchId: FH_EXP_SW.rooftopPin4,
                },
              ],
            } as Command,
            ifCond(
              swOn(FH_EXP_SW.rooftopPanoramaDone),
              [
                ifCond(
                  swOff(FH_EXP_SW.rooftopPanoramaReward),
                  [
                    setSw(FH_EXP_SW.rooftopPanoramaReward, true),
                    playSe(FH_AUDIO.seChime),
                    flash("white", 220),
                    ...narrate("옥상에서 한빛시 전체 동선과 숨은 축제 명소들을 한눈에 파악했다! 가슴이 두근거린다."),
                    ...addStat("sense", 1),
                    ...addPrep(6),
                    { kind: "changeGold", op: "+=", amount: 1000 } as Command,
                    setVar(FH_VAR.money, "+=", 1000),
                    toastMsg("옥상 파노라마 탐색 완료!", "감성 +1 · 축제 준비도 +6 · +1,000원", "unlock"),
                  ],
                  narrate("가을 바람을 맞으며 한빛시 전경을 다시 한 번 눈에 담았다."),
                ),
              ],
              [],
            ),
          ],
        },
        { text: "시원한 가을 바람만 쐰다", then: [] },
      ]),
    ]),
  );

  // ── 5. 한빛역 앞 번화가 (`fh_downtown`) ───────────────────────────────────
  // 강민재는 밤(20:00) 스케줄로 번화가에 자동 이동 — 정적 클론 제거!

  // ── 6. 카페 '커피공방' (`fh_cafe`) ────────────────────────────────────────
  // (a) 축제 음료 부스 시음 연습 & 마감 보조 (도현 사촌 형 가게 · 팁 문화 대신 현실적인 단기 보조 일당!)
  cafe.events.push(
    propHotspotEvent("fh_ev_cafe_counter", "커피공방 카운터 · 음료 부스 실습", spots.cafeCounter, [
      textAtBottom(),
      ...narrate("【카페 '커피공방' · 축제 음료 부스 실습 & 일손 돕기】\n도현 선배 사촌 형이 축제 음료 부스용 스팀·추출 연습을 봐주며 일손을 챙겨 준다."),
      choices([
        {
          text: "음료 부스 실습 & 마감 정리 돕기",
          then: [
            clearBust(),
            setVar(FH_VAR.comboScore, "=", 0),
            {
              kind: "actionGauge",
              label: "[1/2] 우유 스팀 온도 맞추기!",
              durationMs: 1900,
              style: "gather",
              allowCancel: false,
              resultSwitchId: FH_SW.latteSuccess,
            } as Command,
            ifCond(swOn(FH_SW.latteSuccess), [playSe(FH_AUDIO.seChime), setVar(FH_VAR.comboScore, "+=", 1)], [playSe(FH_AUDIO.seShock)]),
            {
              kind: "actionGauge",
              label: "[2/2] 깔끔하게 라떼 붓기!",
              durationMs: 1450,
              style: "cast",
              allowCancel: false,
              resultSwitchId: FH_SW.latteSuccess,
            } as Command,
            ifCond(swOn(FH_SW.latteSuccess), [playSe(FH_AUDIO.seChime), setVar(FH_VAR.comboScore, "+=", 1)], [playSe(FH_AUDIO.seShock)]),
            ifCond(
              stageAtLeast(FH_VAR.comboScore, 2),
              [
                flash("white", 220),
                ...cgBeat(FH_CG_IDS.dohyunCafeBarista, [
                  ...narrate("우유 거품이 곱게 올라가 깔끔한 라떼 한 잔이 완성됐다! 사장님 형이 '축제 부스 에이스네'라며 수고비 6,000원을 쥐여 줬다."),
                ]),
                { kind: "changeGold", op: "+=", amount: 6000 } as Command,
                setVar(FH_VAR.money, "+=", 6000),
                toastMsg("보조 수고비 6,000원 획득!", "음료 부스 실습 퍼펙트!", "gold"),
                ...addStat("sense", 2),
                ...addPrep(10),
              ],
              [
                ifCond(
                  stageAtLeast(FH_VAR.comboScore, 1),
                  [
                    ...cgBeat(FH_CG_IDS.dohyunCafeBarista, [
                      ...narrate("거품이 살짝 두꺼웠지만 맛은 깔끔하다! 설거지까지 마치고 수고비 4,000원을 받았다."),
                    ]),
                    { kind: "changeGold", op: "+=", amount: 4000 } as Command,
                    setVar(FH_VAR.money, "+=", 4000),
                    toastMsg("보조 수고비 4,000원 획득!", "마감 정리까지 무사히 완료!", "gold"),
                    ...addStat("sense", 1),
                    ...addPrep(5),
                  ],
                  [
                    shake(220),
                    ...narrate("푸쉬이이익—! 스팀 노즐 조절을 놓쳐 우유가 넘쳐 버렸다... 카운터 행주질까지 끝내고 간식비 2,000원만 받아 나왔다."),
                    { kind: "changeGold", op: "+=", amount: 2000 } as Command,
                    setVar(FH_VAR.money, "+=", 2000),
                    toastMsg("간식비 2,000원 획득", "스팀 조절 실수... 다음엔 타이밍을 맞추자!", "warning"),
                  ],
                ),
              ],
            ),
            ...advanceOneSlot(spots),
          ],
        },
        {
          text: "아이스 아메리카노 포장하기 (2,500원)",
          then: [
            {
              kind: "shop",
              title: "카페 '커피공방' 테이크아웃",
              itemIds: [FH_ITEM.americano, FH_ITEM.strawberrySando],
              allowSell: false,
              shopUiPreset: "story",
            } as Command,
          ],
        },
        { text: "나중에 올게", then: [] },
      ]),
    ]),
  );

  // ── 7. 우리마트 (`fh_konbini`) ────────────────────────────────────────────
  // (a) 동네 마트 계산대 & 간식 코너
  konbini.events.push(
    propHotspotEvent("fh_ev_konbini_shop", "우리마트 계산대 & 간식 매대", spots.konbiniCounter, [
      textAtBottom(),
      ...narrate("【우리마트 · 동네 간식 & 축제 소품 코너】\n딸기 생크림 샌드위치 · 참치마요 삼각김밥 · 따뜻한 유자꿀차 · 아이스 아메리카노 · 손불꽃 스파클러!"),
      {
        kind: "shop",
        title: "우리마트",
        itemIds: [
          FH_ITEM.strawberrySando,
          FH_ITEM.tunaOnigiri,
          FH_ITEM.guitarPick,
          FH_ITEM.americano,
          FH_ITEM.sparkler,
        ],
        allowSell: false,
        shopUiPreset: "story",
      } as Command,
    ]),
  );

  // (b) 채소라 (단일 정규 NPC · D-DAY 강변 집합 + 아침 부실 → 노을 강변공원 → 밤 편의점 · 분신 0)
  const soraSchedule: NpcScheduleEntry[] = [
    { when: { dayRange: [7, 7] }, at: { mapId: FH_MAP.riverpark, x: spots.riverparkSora.x, y: spots.riverparkSora.y }, facing: "up", activity: "D-DAY 불꽃놀이 스케치" },
    { when: { timePhase: "morning" }, at: { mapId: FH_MAP.clubroom, x: spots.clubroomSora.x, y: spots.clubroomSora.y }, facing: "left", activity: "포스터 스케치" },
    { when: { timePhase: "day" }, at: { mapId: FH_MAP.clubroom, x: spots.clubroomSora.x, y: spots.clubroomSora.y }, facing: "left", activity: "포스터 채색" },
    { when: { timePhase: "evening" }, at: { mapId: FH_MAP.riverpark, x: spots.riverparkSora.x, y: spots.riverparkSora.y }, facing: "up", activity: "강변 노을 스케치" },
    { when: { timePhase: "night" }, at: { mapId: FH_MAP.konbini, x: spots.konbiniSora.x, y: spots.konbiniSora.y }, facing: "down", activity: "우리마트 저녁 일손 돕기" },
  ];

  konbini.events.push(
    npcEvent({
      id: "fh_npc_sora_konbini",
      name: "채소라",
      cid: "sora",
      characterId: FH_CHAR_KEY.sora,
      at: spots.konbiniSora,
      facing: "down",
      schedule: soraSchedule,
      commands: [
        textAtBottom(),
        ifCond(
          stageAtLeast(FH_VAR.day, 7),
          [...say("sora", "...시우야, 강변 등불이랑 하늘 색깔 봐. 얼른 본무대 앞으로 가자, 첫 불꽃 올라오기 전에.", "blush")],
          [
            ...buildJealousyRecoveryBranch("sora"),
            ifCond(
              stageIs(FH_VAR.slot, 0),
          [
            ...say("sora", "...한시우. 포스터 배경색 고르는 중이니까 팔꿈치 건드리지 마.", "base"),
            choices([
              {
                text: "포스터 배색 함께 고르기",
                then: [
                  ...cgBeat(FH_CG_IDS.soraClubDoodle, [
                    ...say("sora", "오... 남색이랑 주황색 섞는 감각, 의외로 괜찮네. 너 미술부 들어올 생각 없어?", "blush"),
                  ]),
                  ...addAffection("sora", 8),
                  ...addStat("sense", 1),
                  ...addPrep(8),
                  ...advanceOneSlot(spots),
                ],
              },
              { text: "선물 건네기", then: [buildGiftCommand("sora")] },
              { text: "방과후엔 어디 있어?", then: [...say("sora", "노을 질 땐 강변공원, 밤엔 편의점 알바. ...궁금해하라고 말한 건 아니야.", "blush")] },
            ]),
          ],
          [
            ifCond(
              stageIs(FH_VAR.slot, 1),
              [
                ...say("sora", "강물에 노을 비치는 거 봐. 이 색깔을 물감으로 꼭 담아 보고 싶었어.", "happy"),
                choices([
                  {
                    text: "스케치 모델 서 주기",
                    then: [
                      ifCond(
                        swOff(FH_SW.soraEvent2),
                        [
                          setSw(FH_SW.soraEvent2, true),
                          ...cgBeat(FH_CG_IDS.soraRiverSketch, [
                            ...say("sora", "움직이지 마... 3분만 그대로 웃어 줘. ...됐다. 제일 잘 그린 그림 나왔네.", "blush"),
                          ]),
                          ...addAffection("sora", 12),
                          ...addStat("sense", 2),
                          ...addPrep(8),
                        ],
                        [
                          ifCond(
                            swOff(FH_SW.soraEvent3),
                            [
                              ifCond(
                                stageAtLeast(FH_VAR.affSora, 38),
                                [
                                  setSw(FH_SW.soraEvent3, true),
                                  ...cgBeat(FH_CG_IDS.soraStage3NightBridge, [
                                    ...say("sora", "...시우야, 잠깐 스케치북 좀 봐. 맨 뒷장, 아직 비워 뒀어.", "blush"),
                                    ...say("siwoo", "여긴 뭘 그리려고 남겨 둔 거야?", "base"),
                                    ...say("sora", "D-DAY 밤, 불꽃 밑에서 나랑 나란히 서 있는 사람. ...바보야, 누구겠어. 그날 밤 꼭 옆에 있어.", "blush"),
                                  ]),
                                  ...addAffection("sora", 12),
                                  ...addStat("sense", 2),
                                  ...addPrep(8),
                                ],
                                [
                                  ...cgBeat(FH_CG_IDS.soraSketchbookPeek, [
                                    ...say("sora", "스케치북에 벌써 네 얼굴이 세 장째야. ...쳐다보지 마, 연습용이니까.", "blush"),
                                  ]),
                                  ...addAffection("sora", 8),
                                  ...addStat("sense", 1),
                                ],
                              ),
                            ],
                            [
                              ...cgBeat(FH_CG_IDS.soraSketchbookPeek, [
                                ...say("sora", "스케치북에 벌써 네 얼굴이 세 장째야. ...쳐다보지 마, 연습용이니까.", "blush"),
                              ]),
                              ...addAffection("sora", 8),
                              ...addStat("sense", 1),
                            ],
                          ),
                        ],
                      ),
                      ...advanceOneSlot(spots),
                    ],
                  },
                  { text: "선물 건네기", then: [buildGiftCommand("sora")] },
                  { text: "멋지게 그려!", then: [...say("sora", "당연하지. 밤엔 편의점 알바니까 심심하면 간식 사러 와.", "happy")] },
                ]),
              ],
              [
                ...say("sora", "어서 오세요— 아, 한시우냐. 이모 잠깐 자리 비운 사이 카운터 봐주는 중인데 괜히 힘줬네.", "base"),
                choices([
                  {
                    text: "매대 정리 거들면서 슬럼프 이야기 듣기",
                    then: [
                      ifCond(
                        swOff(FH_SW.soraEvent1),
                        [
                          setSw(FH_SW.soraEvent1, true),
                          ...cgBeat(FH_CG_IDS.soraMartShelf, [
                            ...say("sora", "요즘 입시 실기 성적이 안 올라서 붓 잡기가 좀 무서웠어. 근데 이번 축제 포스터는 이상하게 손이 가더라.", "sad"),
                            ...say("siwoo", "네 그림 진짜 따뜻해. 목요일 인쇄 넘기기 전에도 색감 같이 봐 줄게.", "base"),
                            ...say("sora", "...뭐야, 갑자기 그런 말 하지 마. 귀 빨개지잖아. 자, 정리 끝났으면 같이 컵라면이나 먹어.", "blush"),
                          ]),
                          ...addAffection("sora", 11),
                          ...addStat("sense", 2),
                          ...addPrep(12),
                        ],
                        [
                          ...cgBeat(FH_CG_IDS.soraMartShelf, [
                            ...say("sora", "네가 도와줘서 물류 정리 금방 끝났다. ...고마워. 내일 강변에서 스케치 모델 한 번만 더 서 줄래?", "blush"),
                          ]),
                          ...addAffection("sora", 8),
                          ...addPrep(8),
                        ],
                      ),
                      ...advanceOneSlot(spots),
                    ],
                  },
                  { text: "선물 건네기", then: [buildGiftCommand("sora")] },
                  { text: "알바 화이팅!", then: [...say("sora", "흥, 너도 감기 걸리지 말고 들어가.", "happy")] },
                ]),
              ],
            ),
          ],
        ),
          ],
        ),
      ],
    }),
  );

  // ── 8. 한빛 강변 불꽃공원 (`fh_riverpark`) ────────────────────────────────
  // (a) 축제 준비도 30% 이상 도달 시 야시장 노점 & 공원 등불 자동 점등(`changeTile`!)
  const riverDecorAutorun: Command[] = [
    ifCond(swOff(FH_SW.riverStallsUp), [
      ifCond(stageAtLeast(FH_VAR.festivalPrep, 30), [
        setSw(FH_SW.riverStallsUp, true),
        ...applyTileChanges(spots.riverparkFestivalChanges),
        playSe(FH_AUDIO.seChime),
        toastMsg("강변공원 축제 부스와 등불이 설치됐다!", "준비한 만큼 공원이 반짝이기 시작했다!", "unlock"),
      ]),
    ]),
  ];

  riverpark.events.push({
    id: "fh_ev_river_decor",
    name: "강변 축제 부스 변화",
    x: 1,
    y: 1,
    trigger: PARALLEL_TRIGGER,
    commands: riverDecorAutorun,
    pages: [
      { id: "fh_river_decor_p1", name: "대기", conditions: [swOff(FH_SW.riverStallsUp)], graphic: {}, trigger: PARALLEL_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: riverDecorAutorun },
      { id: "fh_river_decor_p2", name: "설치 완료", conditions: [swOn(FH_SW.riverStallsUp)], graphic: {}, trigger: ACTION_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: [] },
    ],
  });

  // 채소라(노을)·서도현(밤)은 정규 스케줄로 강변공원에 자동 이동 — 정적 클론 제거!

  // (c) D-DAY 불꽃축제 본무대 클라이맥스 & 6종 멀티 엔딩 트리거!
  const finaleCommands: Command[] = [
    textAtBottom(),
    ifCond(
      stageBelow(FH_VAR.day, 7),
      [
        ...narrate("【한빛 강변 불꽃축제 본무대】\n아직 축제 준비 기간이다! D-DAY(7일차)가 되면 이곳에서 불꽃놀이와 고백의 밤이 열린다."),
        choices([
          {
            text: "축제 부스 미리 점검하기 (준비도 +15% · 강변 부스 점등)",
            then: [
              ...addPrep(15),
              ifCond(
                swOff(FH_SW.riverStallsUp),
                [
                  setSw(FH_SW.riverStallsUp, true),
                  ...applyTileChanges(spots.riverparkFestivalChanges),
                  flash("white", 240),
                  ifCond(
                    stageIs(FH_VAR.slot, 2),
                    [
                      ...cgBeat(FH_CG_IDS.ddayBoothsOpen, [
                        ...narrate("강변 야시장 노점과 공원 초롱불이 밤하늘 아래 일제히 환하게 켜졌다!"),
                      ]),
                    ],
                    [
                      ...narrate("강변 산책로를 따라 축제 노점 천막과 초롱불 배선을 깔끔하게 설치했다! 밤(20:00)에 다시 오면 환하게 켜진 야시장 야경을 볼 수 있다."),
                    ],
                  ),
                  toastMsg("강변 노점과 공원 등불 배선이 설치됐다!", undefined, "unlock"),
                ],
                [
                  ...narrate("이미 강변 노점 부스와 초롱불 배선 점검을 마쳤다. 축제 준비도가 한층 더 탄탄해졌다!"),
                ],
              ),
              ...advanceOneSlot(spots),
            ],
          },
          {
            text: "D-DAY 불꽃놀이 밤으로 바로 넘어가기 (5일차·D-2부터 개방)",
            then: [
              ifCond(
                stageAtLeast(FH_VAR.day, 5),
                [
                  ...fadeOut(280),
                  ...syncClockToDdayNight(),
                  ...fadeIn(300),
                  ...cgBeat(FH_CG_IDS.ddayBoothsOpen, [
                    ...narrate("시간이 흘러 마침내 D-DAY 밤 — 강변 부스가 환히 열리고 첫 불꽃이 치솟는다! 다섯 명이 모두 무대 앞에 모였다! 다시 무대에 말을 걸어 결말을 맞자!"),
                  ]),
                ],
                [
                  ...narrate("아직 축제가 며칠 더 남았다! 4일차 이벤트까지 지나고 5일차(D-2)부터 축제 당일로 넘어갈 수 있다."),
                ],
              ),
            ],
          },
          { text: "더 준비하고 올게", then: [] },
        ]),
      ],
      [
        // D-DAY 클라이맥스!
        bgm(FH_AUDIO.endingGroup, 800),
        playSe(FH_AUDIO.seFirework),
        flash("white", 320),
        ...cgBeat(FH_CG_IDS.ddayFireworksLaunch, [
          ...narrate("펑—! 파아앙—!! 마침내 D-DAY! 한빛 강변 밤하늘을 수놓는 거대한 불꽃이 터져 올랐다!"),
        ]),
        // 고백 거절 또는 「다섯이 함께 불꽃놀이」 선택 시 다른 캐릭터의 트루 엔딩으로 납치되지 않도록 비연애 3종 엔딩을 명시 분기한다.
        ...(() => {
          const triggerNonRomanceEnding = (): Command =>
            ifCond(
              stageAtLeast(FH_VAR.festivalPrep, 60),
              [
                ...showGalleryCg(FH_CG_IDS.endingFriendsJump),
                { kind: "triggerEnding", endingId: "fh_ending_friendship" } as Command,
              ],
              [
                ifCond(
                  stageAtLeast(FH_VAR.bondScore, 40),
                  [
                    ...showGalleryCg(FH_CG_IDS.endingNormalWalk),
                    { kind: "triggerEnding", endingId: "fh_ending_normal" } as Command,
                  ],
                  [
                    ...showGalleryCg(FH_CG_IDS.endingSoloRiver),
                    { kind: "triggerEnding", endingId: "fh_ending_solo" } as Command,
                  ],
                ),
              ],
            );
          return [
            ...say("minjae", "야 시우야! 지금이 딱 고백 타이밍이야! 네 마음이 향하는 사람에게 달려가!!", "happy"),
            choices([
              {
                text: "한유나에게 마음을 전한다",
                then: [
                  ifCond(
                    stageAtLeast(FH_VAR.affYuna, 70),
                    [
                      ifCond(
                        stageAtLeast(FH_VAR.empathy, 2),
                        [
                          bgm(FH_AUDIO.endingTrue, 600),
                          ...cgBeat(FH_CG_IDS.yunaDdayHandhold, [
                            ...say("yuna", "시우야, 잠깐만! 여긴 사람이 너무 많아... 우리 둘이 노을 보던 옥상으로 같이 올라갈래?", "blush"),
                            ...say("siwoo", "응, 손 잡아! 지금 옥상에서 보는 불꽃이 제일 예쁠 거야.", "happy"),
                          ]),
                          setSw(FH_SW.yunaRooftopConfess, true),
                          transfer(FH_MAP.rooftop, Math.max(2, spots.rooftopYuna.x - 1), spots.rooftopYuna.y, "right", "black"),
                        ],
                        [
                          ...say("yuna", "시우야, 고마워! 조금 더 서로를 배려하는 시간을 가져 보고 싶어.", "happy"),
                          ...fadeOut(320),
                          ...showGalleryCg(FH_CG_IDS.title),
                          ...fadeIn(360),
                          triggerNonRomanceEnding(),
                        ],
                      ),
                    ],
                    [
                      ...say("yuna", "어, 시우야! 불꽃 진짜 예쁘지? 우리 더 친해지자!", "happy"),
                      ...fadeOut(320),
                      ...showGalleryCg(FH_CG_IDS.title),
                      ...fadeIn(360),
                      triggerNonRomanceEnding(),
                    ],
                  ),
                ],
              },
              {
                text: "서도현 선배에게 마음을 전한다",
                then: [
                  ifCond(
                    stageAtLeast(FH_VAR.affDohyun, 70),
                    [
                      ifCond(
                        stageAtLeast(FH_VAR.courage, 2),
                        [
                          bgm(FH_AUDIO.endingTrue, 600),
                          ...cgBeat(FH_CG_IDS.dohyunDdayBackstage, [
                            ...say("dohyun", "시우야, 앙코르 마지막 곡 시작하기 전에... 잠깐 무대 앞으로 와 줄래?", "blush"),
                          ]),
                          ...fadeOut(360),
                          ...showGalleryCg(FH_CG_IDS.dohyun),
                          ...fadeIn(420),
                          ...say("dohyun", "네가 먼저 용기 내 줬네. 나도 좋아해, 시우야. 내 음악도, 내 내일도 네 옆에 둘게.", "blush"),
                          ...showGalleryCg(FH_CG_IDS.dohyunEndingWalk),
                          ...say("siwoo", "선배, 오늘 밤 조금 더 같이 걸어요.", "happy"),
                          { kind: "triggerEnding", endingId: "fh_ending_dohyun" } as Command,
                        ],
                        [
                          ...say("dohyun", "고마워, 시우야. 우리 조금 더 천천히 가까워지자.", "happy"),
                          ...fadeOut(320),
                          ...showGalleryCg(FH_CG_IDS.title),
                          ...fadeIn(360),
                          triggerNonRomanceEnding(),
                        ],
                      ),
                    ],
                    [
                      ...say("dohyun", "무대 어땠어? 끝까지 응원해 줘서 고마워, 시우야!", "happy"),
                      ...fadeOut(320),
                      ...showGalleryCg(FH_CG_IDS.title),
                      ...fadeIn(360),
                      triggerNonRomanceEnding(),
                    ],
                  ),
                ],
              },
              {
                text: "채소라에게 마음을 전한다",
                then: [
                  ifCond(
                    stageAtLeast(FH_VAR.affSora, 70),
                    [
                      ifCond(
                        stageAtLeast(FH_VAR.sense, 2),
                        [
                          bgm(FH_AUDIO.endingTrue, 600),
                          ...cgBeat(FH_CG_IDS.soraDdayBooth, [
                            ...say("sora", "...야, 여긴 너무 시끄러워. 저쪽 초롱불 벤치로 잠깐만 따라와.", "blush"),
                          ]),
                          ...fadeOut(360),
                          ...showGalleryCg(FH_CG_IDS.sora),
                          ...fadeIn(420),
                          ...say("sora", "...바보야, 내가 먼저 말하려고 했는데. 좋아해, 시우야. 이제 내 옆에서 도망 못 가.", "blush"),
                          ...showGalleryCg(FH_CG_IDS.soraEndingPage),
                          ...say("siwoo", "응, 네 스케치북 다음 장에도 계속 옆에 있을게.", "happy"),
                          { kind: "triggerEnding", endingId: "fh_ending_sora" } as Command,
                        ],
                        [
                          ...say("sora", "...지금은 아직 쑥스럽거든. 그래도 오늘 밤 같이 있어 줘서 고마워.", "blush"),
                          ...fadeOut(320),
                          ...showGalleryCg(FH_CG_IDS.title),
                          ...fadeIn(360),
                          triggerNonRomanceEnding(),
                        ],
                      ),
                    ],
                    [
                      ...say("sora", "불꽃 색깔 꽤 괜찮네. 나중에 스케치북 구경하러 와.", "happy"),
                      ...fadeOut(320),
                      ...showGalleryCg(FH_CG_IDS.title),
                      ...fadeIn(360),
                      triggerNonRomanceEnding(),
                    ],
                  ),
                ],
              },
              {
                text: "다섯이 함께 불꽃놀이를 올려다본다",
                then: [
                  ...fadeOut(360),
                  ...showGalleryCg(FH_CG_IDS.group),
                  ...fadeIn(420),
                  ...say("siwoo", "일주일 동안 다 같이 뛰어서 만든 이 밤 — 절대 못 잊을 거야!", "happy"),
                  ...showGalleryCg(FH_CG_IDS.endingFriendsAfter),
                  ...say("minjae", "자, 뒤풀이 탄산 한 잔씩 들고! 내년 가을에도 다섯이서 또 모이는 거다!", "happy"),
                  triggerNonRomanceEnding(),
                ],
              },
            ]),
          ];
        })(),
      ],
    ),
  ];

  riverpark.events.push(propHotspotEvent("fh_ev_river_finale", "D-DAY 불꽃축제 본무대", spots.riverparkStage, finaleCommands, true));

  // ── 9. 맵 이동 후속 오토런 (transfer가 이전 맵 이벤트를 종료하므로 도착 맵에서 매끄럽게 인계!) ──
  const makeSwitchAutorun = (id: string, name: string, sw: string, cmds: Command[]): GameEvent => ({
    id,
    name,
    x: 1,
    y: 2,
    trigger: AUTO_TRIGGER,
    commands: cmds,
    pages: [
      { id: `${id}_idle`, name: "대기", conditions: [swOff(sw)], graphic: {}, trigger: ACTION_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: [] },
      { id: `${id}_run`, name: "실행", conditions: [swOn(sw)], graphic: {}, trigger: AUTO_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: cmds },
    ],
  });

  // (a) D-4 옥상 노을 약속 후속 씬
  rooftop.events.push(
    makeSwitchAutorun("fh_ev_d4_date_yuna", "D-4 옥상 노을 약속", FH_SW.d4DateYuna, [
      textAtBottom(),
      setSw(FH_SW.d4DateYuna, false),
      ...cgBeat(FH_CG_IDS.yunaD4RainWait, [
        ...say("yuna", "진짜 나한테 와 준 거야? ...다행이다, 사실 노을 보면서 엄청 기다렸거든.", "blush"),
      ]),
      ...addAffection("yuna", 14),
      ifCond(
        stageAtLeast(FH_VAR.affSora, 20),
        [
          playSe(FH_AUDIO.seShock),
          ...narrate("【메신저 · 채소라】\n\"...그렇구나. 알겠어. 난 혼자 그릴게.\""),
          ...addAffection("sora", -8),
          setSw(FH_SW.jealousActive, true),
          setVar(FH_VAR.jealousTarget, "=", 3),
          ...narrate("【메신저 · 강민재】\n\"휴, 소라 엄청 삐진 것 같은데?! D-5나 D-6에 참치마요 삼각김밥 들고 꼭 사과하러 가라!\""),
        ],
        [
          playSe(FH_AUDIO.seShock),
          ...narrate("【메신저 · 서도현】\n\"아쉽네... 다음엔 꼭 들려줄게, 시우야.\""),
          ...addAffection("dohyun", -8),
          setSw(FH_SW.jealousActive, true),
          setVar(FH_VAR.jealousTarget, "=", 2),
          ...narrate("【메신저 · 강민재】\n\"도현 선배 살짝 서운해 보이더라! 내일 따뜻한 유자꿀차 챙겨서 꼭 사과하러 가라!\""),
        ],
      ),
    ]),
  );

  // (b) D-4 카페 음악 약속 후속 씬
  cafe.events.push(
    makeSwitchAutorun("fh_ev_d4_date_dohyun", "D-4 카페 음악 약속", FH_SW.d4DateDohyun, [
      textAtBottom(),
      setSw(FH_SW.d4DateDohyun, false),
      ...cgBeat(FH_CG_IDS.dohyunD4Studio, [
        ...say("dohyun", "와 줘서 고마워, 시우야. 여기 앉아, 네가 들어줘야 이 곡이 완성되거든.", "blush"),
      ]),
      ...addAffection("dohyun", 14),
      ifCond(
        stageAtLeast(FH_VAR.affYuna, 20),
        [
          playSe(FH_AUDIO.seShock),
          ...narrate("【메신저 · 한유나】\n\"아... 알겠어. 옥상에서 좀 더 있다가 혼자 내려갈게...\""),
          ...addAffection("yuna", -8),
          setSw(FH_SW.jealousActive, true),
          setVar(FH_VAR.jealousTarget, "=", 1),
          ...narrate("【메신저 · 강민재】\n\"야! 유나 엄청 서운해하는 눈치야! 내일 딸기 샌드위치 들고 당장 부실 가서 풀어 줘라!\""),
        ],
        [
          playSe(FH_AUDIO.seShock),
          ...narrate("【메신저 · 채소라】\n\"...그렇구나. 알겠어. 강변 스케치는 혼자 마저 할게.\""),
          ...addAffection("sora", -8),
          setSw(FH_SW.jealousActive, true),
          setVar(FH_VAR.jealousTarget, "=", 3),
          ...narrate("【메신저 · 강민재】\n\"소라 엄청 삐진 것 같은데?! 내일 참치마요 삼각김밥 챙겨서 꼭 사과하러 가라!\""),
        ],
      ),
    ]),
  );

  // (c) D-4 강변 스케치 약속 후속 씬
  riverpark.events.push(
    makeSwitchAutorun("fh_ev_d4_date_sora", "D-4 강변 스케치 약속", FH_SW.d4DateSora, [
      textAtBottom(),
      setSw(FH_SW.d4DateSora, false),
      ...cgBeat(FH_CG_IDS.soraD4SunsetBench, [
        ...say("sora", "...진짜 온 거야? 뭐, 왔으니까 벤치 옆에 앉아. 오늘 강변 노을 색깔 딱 예쁘네.", "blush"),
      ]),
      ...addAffection("sora", 14),
      ifCond(
        stageAtLeast(FH_VAR.affDohyun, 20),
        [
          playSe(FH_AUDIO.seShock),
          ...narrate("【메신저 · 서도현】\n\"아쉽네... 다음엔 꼭 들려줄게, 시우야.\""),
          ...addAffection("dohyun", -8),
          setSw(FH_SW.jealousActive, true),
          setVar(FH_VAR.jealousTarget, "=", 2),
          ...narrate("【메신저 · 강민재】\n\"도현 선배 살짝 서운해 보이더라! 내일 따뜻한 유자꿀차 챙겨서 옥상 가 봐!\""),
        ],
        [
          playSe(FH_AUDIO.seShock),
          ...narrate("【메신저 · 한유나】\n\"아... 알겠어. 타임테이블은 나 혼자 정리할게...\""),
          ...addAffection("yuna", -8),
          setSw(FH_SW.jealousActive, true),
          setVar(FH_VAR.jealousTarget, "=", 1),
          ...narrate("【메신저 · 강민재】\n\"유나 엄청 서운해하는 눈치야! 내일 딸기 샌드위치 들고 당장 부실 가서 풀어 줘라!\""),
        ],
      ),
    ]),
  );

  // (d) D-DAY 한유나 옥상 고백 클라이맥스 (강변 → 옥상 이동 직후 한유나와 마주 서서 전체화면 CG + 트루 엔딩!)
  rooftop.events.push({
    id: "fh_ev_yuna_rooftop_finale_sprite",
    name: "한유나(옥상 고백)",
    x: spots.rooftopYuna.x,
    y: spots.rooftopYuna.y,
    trigger: ACTION_TRIGGER,
    commands: [],
    pages: [
      { id: "fh_yuna_rf_hide", name: "대기", conditions: [swOff(FH_SW.yunaRooftopConfess)], graphic: { transparent: true }, trigger: ACTION_TRIGGER, priority: "below", movement: FIXED_MOVEMENT, commands: [] },
      { id: "fh_yuna_rf_show", name: "고백", conditions: [swOn(FH_SW.yunaRooftopConfess)], graphic: castGraphic("yuna", "left"), trigger: ACTION_TRIGGER, priority: "same", movement: FIXED_MOVEMENT, commands: [] },
    ],
  });

  rooftop.events.push(
    makeSwitchAutorun("fh_ev_yuna_rooftop_confess", "D-DAY 한유나 옥상 고백", FH_SW.yunaRooftopConfess, [
      textAtBottom(),
      bgm(FH_AUDIO.endingTrue, 600),
      playSe(FH_AUDIO.seFirework),
      flash("white", 280),
      ...showGalleryCg(FH_CG_IDS.yuna),
      setSw(FH_SW.yunaRooftopConfess, false),
      ...say("yuna", "시우야...! 나 사실 일주일 내내 이 말만 기다렸어. 좋아해, 한시우!", "blush"),
      ...showGalleryCg(FH_CG_IDS.yunaEndingPromise),
      ...say("siwoo", "나도 좋아해, 유나야. 다음 가을에도 같이 걷자.", "happy"),
      { kind: "triggerEnding", endingId: "fh_ending_yuna" } as Command,
    ]),
  );
}

// ── 최상위 데모 빌더 ─────────────────────────────────────────────────────────

export function createFestivalHeartFlagshipDemo(): FlagshipDemoBuildResult {
  const project = createBlankProject();

  // 1. 주연 5인 288×256 걷기 캐릭터셋 등록
  ensureFestivalHeartCastCharset(project);

  // 2. 데이터베이스(배우·선물 아이템·스위치·변수) 설정
  setupDatabaseAndState(project);

  // 3. 8개 현대 캠퍼스/도시 맵 조립 및 왕복 연결
  const spots = buildFestivalHeartMaps(project);

  // 4. 시스템 · 타이틀 · 5컷 오프닝 · 6종 멀티 엔딩
  configureSystemAndTitle(project);

  // 5. 전 맵 이벤트(오프닝·스케줄 NPC·3대 미니게임·선물 숍·D-4 질투·changeTile·D-DAY 엔딩)
  installAllEvents(project, spots);

  // 5b. 전 맵 탐색·수집·생활 콘텐츠(16맵 41개 방 전 구역 상호작용·타임캡슐 4자리 암호 사물함·실내 프롭 재배치·미니게임·동네 주민 NPC)
  installFestivalHeartExploration(project, {
    vars: {
      slot: FH_VAR.slot,
      money: FH_VAR.money,
      affYuna: FH_VAR.affYuna,
      affDohyun: FH_VAR.affDohyun,
      affSora: FH_VAR.affSora,
      festivalPrep: FH_VAR.festivalPrep,
    },
    audio: {
      seChime: FH_AUDIO.seChime,
      seItem: FH_AUDIO.seItem,
      seHeart: FH_AUDIO.seHeart,
      seShock: FH_AUDIO.seShock,
    },
    clearBust,
    narrate,
    toastMsg,
    addAffection,
    addStat,
    addPrep,
    advanceOneSlot: () => advanceOneSlot(spots),
    showGalleryCg,
    hideGalleryCg,
    clubroomPosterChanges: spots.clubroomPosterChanges,
  });

  // 6. 「이야기」 탭(세계 개요·설정집 18건·인물 프로필 5인)
  applyFestivalHeartLore(project);

  const manifest = FLAGSHIP_BEAT_MANIFESTS["festival-heart"];
  const serialized = serialize(project);

  return {
    id: "festival-heart",
    manifest,
    project,
    serialized,
  };
}
