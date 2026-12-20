/**
 * 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`) 전 맵 탐색·수집·생활 콘텐츠 레이어.
 *
 * 8개 맵 전체에 탐색의 재미와 살아 있는 학교·동네 감각을 채워 넣는다:
 *  1. 8맵 횡단 수집 루프: 「한빛 축제 추억 단서 8종」(맵당 1개, `var_discoveries`) + 지역지 사진기자 4/8·8/8 단계 보상
 *  2. 반복 가능한 필드 소일거리(시간 슬롯 소모 0):
 *     - 운동장 축구부 승부차기 미니게임(`actionGauge`)
 *     - 번화가 「행운의 500원 캡슐 뽑기」 머신(실제 선물 아이템 순환 획득)
 *     - 번화가 「소원의 분수」 500원 동전 던지기(원하는 상대 호감도 부스트, 일 1회)
 *     - 캠퍼스 고양이 「치즈」 쓰다듬기 & 참치마요 간식 선물 / 번화가 코기 「콩이」
 *     - 별관 매점 이모의 오늘의 간식 퀴즈(정답 시 무료 최애 간식)
 *  3. 살아 숨 쉬는 조연 NPC 8인(`ModernCity1~5`) + 동물 2종(`Animal`) + 각 건물·거리 기물 조사 14종
 */
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { FH_CG_IDS } from "@/assets/festivalHeartAssets";
import { propFxId } from "@/project/containerFx";
import { interactivePropSpriteId } from "@/project/interactiveProps";
import type {
  CharacterFootprint,
  Command,
  Dir,
  EventPage,
  EventPageGraphic,
  EventPageMovement,
  GameEvent,
  GameMap,
  Project,
  Trigger,
} from "@/project/types";
import { choices, flash, ifCond, playSe, setSw, setVar, shake, stageAtLeast, stageIs, swOff, swOn, textAtBottom } from "./cmdKit";
import { FH_ITEM } from "./festivalHeartLore";
import { FH_MAP, nearestBlockedObject, nearestPassable, reachablePassableSet, type GridPoint, type TileChangeSpec } from "./festivalHeartMaps";

export const FH_EXP_VAR = {
  discoveries: "var_discoveries",
  gachaCount: "var_gacha_count",
  pkResult: "var_pk_result",
  clawWins: "var_claw_wins",
} as const;

export const FH_EXP_SW = {
  disc1Locker: "fh_sw_disc_1_locker",
  disc2Cafeteria: "fh_sw_disc_2_cafeteria",
  disc3Clover: "fh_sw_disc_3_clover",
  disc4Pick: "fh_sw_disc_4_pick",
  disc5Fountain: "fh_sw_disc_5_fountain",
  disc6Guestbook: "fh_sw_disc_6_guestbook",
  disc7Magazine: "fh_sw_disc_7_magazine",
  disc8RiverFountain: "fh_sw_disc_8_river_fountain",
  discReward4: "fh_sw_disc_reward_4",
  discReward8: "fh_sw_disc_reward_8",
  fountainWishToday: "fh_sw_fountain_wish_today",
  pkWon: "fh_sw_pk_won",
  pkGaugeOk: "fh_sw_pk_gauge_ok",
  catPetted: "fh_sw_cat_petted",
  catGifted: "fh_sw_cat_gifted",
  dogPetted: "fh_sw_dog_petted",
  councilTrophy: "fh_sw_council_trophy",
  councilCopier: "fh_sw_council_copier",
  annexTrophy: "fh_sw_annex_trophy",
  clubSofaCroquis: "fh_sw_club_sofa_croquis",
  martCoolerCoupon: "fh_sw_mart_cooler_coupon",
  riverElderMet: "fh_sw_river_elder_met",
  // ── 라운드 14 능동 탐색 · 연쇄 암호 · 5프레임 인터랙티브 프롭 · 미니게임 스위치 ──
  timeCapsuleClue1: "fh_sw_tc_clue_1",
  timeCapsuleClue2: "fh_sw_tc_clue_2",
  timeCapsuleClue3: "fh_sw_tc_clue_3",
  timeCapsuleClue4: "fh_sw_tc_clue_4",
  timeCapsuleLockTry: "fh_sw_tc_lock_try",
  timeCapsuleOpened: "fh_sw_tc_opened",
  clawGaugeOk: "fh_sw_claw_gauge_ok",
  clawWonFirst: "fh_sw_claw_won_first",
  gachaBoostOk: "fh_sw_gacha_boost_ok",
  parcelPickedUp: "fh_sw_parcel_picked_up",
  campusFountainToday: "fh_sw_campus_fountain_today",
  campusLotusSeen: "fh_sw_campus_lotus_seen",
  vendingBonusToday: "fh_sw_vending_bonus_today",
  koiGaugeOk: "fh_sw_koi_gauge_ok",
  koiFedToday: "fh_sw_koi_fed_today",
  rooftopPanoramaDone: "fh_sw_rooftop_panorama_done",
  rooftopPanoramaReward: "fh_sw_rooftop_panorama_reward",
  rooftopPin1: "fh_sw_roof_pin_1",
  rooftopPin2: "fh_sw_roof_pin_2",
  rooftopPin3: "fh_sw_roof_pin_3",
  rooftopPin4: "fh_sw_roof_pin_4",
} as const;

export interface ExplorationHooks {
  readonly vars: {
    readonly slot: string;
    readonly money: string;
    readonly affYuna: string;
    readonly affDohyun: string;
    readonly affSora: string;
    readonly festivalPrep: string;
  };
  readonly audio: {
    readonly seChime: string;
    readonly seItem: string;
    readonly seHeart: string;
    readonly seShock: string;
  };
  readonly clearBust: () => Command;
  readonly narrate: (body: string) => Command[];
  readonly toastMsg: (title: string, subtitle?: string, tone?: "item" | "gold" | "quest" | "unlock" | "warning") => Command;
  readonly addAffection: (target: "yuna" | "dohyun" | "sora", delta: number) => Command[];
  readonly addStat: (stat: "sense" | "empathy" | "courage", amount?: number) => Command[];
  readonly addPrep: (amount: number) => Command[];
  readonly showGalleryCg: (resourceId: string) => Command[];
  readonly hideGalleryCg: () => Command[];
  readonly clubroomPosterChanges: readonly TileChangeSpec[];
}

const FIXED_MOVEMENT: EventPageMovement = { type: "fixed", speed: 3, frequency: 3 };
/** 살아 숨 쉬는 동네·교정 느낌을 주는 천천히 배회하는 순찰 이동(대화는 엔진 findWalkerLeaving 이 부드럽게 잡는다). */
const GENTLE_ROAM_MOVEMENT: EventPageMovement = { type: "random", speed: 2, frequency: 2 };
const ACTION_TRIGGER: Trigger = { kind: "action" };

function bundledChip(textureKey: string, characterIndex: number, direction: Dir = "down"): EventPageGraphic {
  return {
    sprite: { type: "bundled", id: textureKey },
    direction,
    pattern: charsetFrameIndex({ characterIndex, direction, pattern: 1 }),
  };
}

function ambientSay(hooks: ExplorationHooks, speaker: string, body: string): Command[] {
  return [
    hooks.clearBust(),
    { kind: "text", speaker, body } as Command,
  ];
}

function gainMoney(hooks: ExplorationHooks, amount: number, reason: string): Command[] {
  return [
    { kind: "changeGold", op: "+=", amount } as Command,
    setVar(hooks.vars.money, "+=", amount),
    playSe(hooks.audio.seItem),
    hooks.toastMsg(`용돈 +${amount.toLocaleString()}원!`, reason, "gold"),
  ];
}

function gainItem(hooks: ExplorationHooks, itemId: string, itemLabel: string, reason: string): Command[] {
  return [
    { kind: "changeItem", itemId, op: "+=", amount: 1 } as Command,
    playSe(hooks.audio.seItem),
    hooks.toastMsg(`『${itemLabel}』 획득!`, reason, "item"),
  ];
}

function recordDiscovery(hooks: ExplorationHooks, swId: string, label: string): Command[] {
  return [
    setSw(swId, true),
    setVar(FH_EXP_VAR.discoveries, "+=", 1),
    playSe(hooks.audio.seChime),
    flash("white", 200),
    hooks.toastMsg(`추억 단서 발견! · ${label}`, "번화가 지하철 앞 '이 기자'에게 보여 주면 보상!", "unlock"),
  ];
}

/**
 * 실제 보이는 막힌 기물 타일(`upperTiles >= 0`, `!isPassable`) 위에 직접 조사 이벤트를 올린다.
 * 빈 바닥(허공)에 이벤트를 놓지 않으므로, 플레이어는 항상 실제 가구·기계·분수대·안내판의 정면 한 칸 앞에서
 * 그 물건을 똑바로 바라보며 조사하게 된다(`findEventOnFacedObject` 다중 타일 기물 확장도 자동 연동).
 */
function placePropOnObject(
  project: Project,
  map: GameMap,
  reach: ReadonlySet<number>,
  used: Set<string>,
  id: string,
  name: string,
  objectHint: GridPoint,
  commands: Command[],
  sparkle = true,
): void {
  const at = nearestBlockedObject(project, map, reach, objectHint, { reserved: used });
  used.add(`${at.x},${at.y}`);
  const ev: GameEvent = {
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
        ...(sparkle ? { nearSparkle: { radius: 4, preset: "sparkle" as const } } : {}),
        commands,
      },
    ],
  };
  map.events.push(ev);
}

/**
 * 5프레임 멀티프레임 PNG 스트립 기반 정식 인터랙티브 오브젝트(`iprop:<propId>`)를 맵에 직접 배치한다.
 * `openedSwitchId`를 주면 해제/수령 후 4번(열림) 프레임 상태로 영구 유지되는 2페이지 이벤트가 된다.
 */
function placeInteractiveProp(
  map: GameMap,
  used: Set<string>,
  opts: {
    readonly id: string;
    readonly name: string;
    readonly propId: string;
    readonly at: GridPoint;
    readonly footprint: CharacterFootprint;
    readonly commands: Command[];
    readonly openedSwitchId?: string;
    readonly openedCommands?: Command[];
    readonly sparkle?: boolean;
  },
): void {
  const w = opts.footprint.width;
  const h = opts.footprint.height;
  const left = opts.at.x - Math.floor((w - 1) / 2);
  for (let dy = 0; dy < h; dy += 1) {
    for (let dx = 0; dx < w; dx += 1) {
      used.add(`${left + dx},${opts.at.y - dy}`);
    }
  }
  const closedGraphic: EventPageGraphic = {
    sprite: { type: "bundled", id: interactivePropSpriteId(opts.propId) },
    direction: "down",
    pattern: 0,
  };
  const pages: EventPage[] = [
    {
      id: `${opts.id}_p1`,
      name: opts.name,
      conditions: opts.openedSwitchId ? [swOff(opts.openedSwitchId)] : [],
      graphic: closedGraphic,
      trigger: ACTION_TRIGGER,
      priority: "same",
      movement: FIXED_MOVEMENT,
      footprint: opts.footprint,
      interaction: { kind: "container", propId: opts.propId, searched: false },
      ...(opts.sparkle !== false ? { nearSparkle: { radius: 4, preset: "sparkle" as const } } : {}),
      commands: opts.commands,
    },
  ];
  if (opts.openedSwitchId && opts.openedCommands) {
    pages.push({
      id: `${opts.id}_p2`,
      name: `${opts.name}(열림)`,
      conditions: [swOn(opts.openedSwitchId)],
      graphic: { ...closedGraphic, pattern: 4 },
      trigger: ACTION_TRIGGER,
      priority: "same",
      movement: FIXED_MOVEMENT,
      footprint: opts.footprint,
      interaction: { kind: "container", propId: opts.propId, searched: true },
      commands: opts.openedCommands,
    });
  }
  map.events.push({
    id: opts.id,
    name: opts.name,
    x: opts.at.x,
    y: opts.at.y,
    trigger: ACTION_TRIGGER,
    commands: opts.commands,
    pages,
  });
}

function placeAmbientNpc(
  project: Project,
  map: GameMap,
  reach: ReadonlySet<number>,
  used: Set<string>,
  opts: {
    readonly id: string;
    readonly name: string;
    readonly hint: GridPoint;
    readonly textureKey: string;
    readonly characterIndex: number;
    readonly facing?: Dir;
    readonly commands: Command[];
    readonly sparkle?: boolean;
    readonly roam?: boolean;
  },
): void {
  const at = nearestPassable(project, map, opts.hint, { reachable: reach, reserved: used });
  used.add(`${at.x},${at.y}`);
  const graphic = bundledChip(opts.textureKey, opts.characterIndex, opts.facing ?? "down");
  const ev: GameEvent = {
    id: opts.id,
    name: opts.name,
    x: at.x,
    y: at.y,
    trigger: ACTION_TRIGGER,
    commands: opts.commands,
    pages: [
      {
        id: `${opts.id}_p1`,
        name: opts.name,
        conditions: [],
        graphic,
        trigger: ACTION_TRIGGER,
        priority: "same",
        movement: opts.roam ? GENTLE_ROAM_MOVEMENT : FIXED_MOVEMENT,
        ...(opts.sparkle ? { nearSparkle: { radius: 4, preset: "sparkle" as const } } : {}),
        commands: opts.commands,
      },
    ],
  };
  map.events.push(ev);
}

export function registerExplorationState(project: Project): void {
  const extraSwitches: [string, string][] = [
    [FH_EXP_SW.disc1Locker, "추억 단서 1/8 · 본관 신발장 응원 쪽지"],
    [FH_EXP_SW.disc2Cafeteria, "추억 단서 2/8 · 별관 매점 간식 퀴즈"],
    [FH_EXP_SW.disc3Clover, "추억 단서 3/8 · 교정 교훈석 네잎클로버"],
    [FH_EXP_SW.disc4Pick, "추억 단서 4/8 · 옥상 물탱크 뒤 도현 피크"],
    [FH_EXP_SW.disc5Fountain, "추억 단서 5/8 · 번화가 소원의 분수 동전"],
    [FH_EXP_SW.disc6Guestbook, "추억 단서 6/8 · 커피공방 창가 방명록"],
    [FH_EXP_SW.disc7Magazine, "추억 단서 7/8 · 우리마트 축제 특집호"],
    [FH_EXP_SW.disc8RiverFountain, "추억 단서 8/8 · 강변 분수대 행운 스파클러"],
    [FH_EXP_SW.discReward4, "추억 단서 4개 달성 보상 수령"],
    [FH_EXP_SW.discReward8, "추억 단서 8개 올클리어 보상 수령"],
    [FH_EXP_SW.fountainWishToday, "오늘 분수대 소원 빌기 완료"],
    [FH_EXP_SW.pkWon, "운동장 축구부 승부차기 첫 승"],
    [FH_EXP_SW.pkGaugeOk, "승부차기 슛 게이지 판정"],
    [FH_EXP_SW.catPetted, "고양이 치즈 첫 쓰다듬기"],
    [FH_EXP_SW.catGifted, "고양이 치즈 참치마요 보답"],
    [FH_EXP_SW.dogPetted, "번화가 코기 콩이 첫 쓰다듬기"],
    [FH_EXP_SW.councilTrophy, "학생회실 작년 축제 앨범 열람"],
    [FH_EXP_SW.councilCopier, "학생회실 전단지 100장 출력"],
    [FH_EXP_SW.annexTrophy, "별관 밴드부 우승 트로피 열람"],
    [FH_EXP_SW.clubSofaCroquis, "기획부실 소라 미완성 크로키 발견"],
    [FH_EXP_SW.martCoolerCoupon, "우리마트 음료 코너 1+1 쿠폰"],
    [FH_EXP_SW.riverElderMet, "강변 산책 어르신 첫 대화"],
    [FH_EXP_SW.timeCapsuleClue1, "타임캡슐 암호 단서 1번째 자리 [1]"],
    [FH_EXP_SW.timeCapsuleClue2, "타임캡슐 암호 단서 2번째 자리 [0]"],
    [FH_EXP_SW.timeCapsuleClue3, "타임캡슐 암호 단서 3번째 자리 [2]"],
    [FH_EXP_SW.timeCapsuleClue4, "타임캡슐 암호 단서 4번째 자리 [7]"],
    [FH_EXP_SW.timeCapsuleLockTry, "타임캡슐 4자리 다이얼 잠금 해제 시도"],
    [FH_EXP_SW.timeCapsuleOpened, "한빛고 2019 비밀 타임캡슐 사물함 개방"],
    [FH_EXP_SW.clawGaugeOk, "번화가 인형 뽑기 크레인 타이밍 성공"],
    [FH_EXP_SW.clawWonFirst, "번화가 인형 뽑기 첫 성공 보너스"],
    [FH_EXP_SW.gachaBoostOk, "4열 캡슐 뽑기 황금 레버 타이밍 성공"],
    [FH_EXP_SW.parcelPickedUp, "번화가 무인 택배 보관함 축제 소품 수령"],
    [FH_EXP_SW.campusFountainToday, "교정 중앙 분수대 일일 행운 확인"],
    [FH_EXP_SW.campusLotusSeen, "교정 생태 수련연못 영감 발견"],
    [FH_EXP_SW.vendingBonusToday, "교정 자판기 오늘의 보너스 캔 당첨"],
    [FH_EXP_SW.koiGaugeOk, "강변 비단잉어 연못 먹이 던지기 성공"],
    [FH_EXP_SW.koiFedToday, "강변 비단잉어 오늘의 행운 축복 수령"],
    [FH_EXP_SW.rooftopPanoramaDone, "옥상 한빛시 4곳 파노라마 탐색 완료"],
    [FH_EXP_SW.rooftopPanoramaReward, "옥상 파노라마 탐색 첫 보상 수령"],
    [FH_EXP_SW.rooftopPin1, "옥상 전망 핀 1 · 교정 환영 아치"],
    [FH_EXP_SW.rooftopPin2, "옥상 전망 핀 2 · 번화가 광장"],
    [FH_EXP_SW.rooftopPin3, "옥상 전망 핀 3 · 커피공방 지붕"],
    [FH_EXP_SW.rooftopPin4, "옥상 전망 핀 4 · 강변 불꽃 발사대"],
  ];
  for (const [id, name] of extraSwitches) {
    if (!project.switches.some((s) => s.id === id)) {
      project.switches.push({ id, name });
    }
  }

  const extraVars: [string, string][] = [
    [FH_EXP_VAR.discoveries, "발견한 추억 단서 수 (0~8)"],
    [FH_EXP_VAR.gachaCount, "번화가 캡슐 뽑기 횟수"],
    [FH_EXP_VAR.pkResult, "승부차기 누적 골"],
    [FH_EXP_VAR.clawWins, "인형 뽑기 누적 성공 횟수"],
  ];
  for (const [id, name] of extraVars) {
    if (!project.variables.some((v) => v.id === id)) {
      project.variables.push({ id, name });
    }
  }
}

function buildMapContext(project: Project, mapId: string, anchor: GridPoint): { map: GameMap; reach: Set<number>; used: Set<string> } {
  const map = project.maps[mapId]!;
  const reach = reachablePassableSet(project, map, anchor);
  const used = new Set<string>(map.events.map((e) => `${e.x},${e.y}`));
  // Keep doorway corridors and transfer neighbors open
  for (const e of map.events) {
    if (e.id.includes("_tr_") || e.id.includes("_enter_") || e.id.includes("_exit_")) {
      used.add(`${e.x},${e.y - 1}`);
      used.add(`${e.x},${e.y + 1}`);
    }
  }
  return { map, reach, used };
}

export function installFestivalHeartExploration(project: Project, hooks: ExplorationHooks): void {
  // ── 1. 한빛고 본관 (`fh_classroom` 30×17) ──────────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.classroom, { x: 14, y: 15 });

    // 단서 1/8: 본관 복도 신발장 (`mc-ogv2-in-sc-shoe-locker` @(8,13))
    placePropOnObject(project, map, reach, used, "fh_exp_shoe_locker", "본관 신발장", { x: 8, y: 13 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc1Locker),
        [
          ...hooks.narrate("2학년 3반 신발장 칸을 열어 보니, 곱게 접힌 응원 쪽지와 반짝이는 500원 동전 두 개가 들어 있다!"),
          ...hooks.narrate("『전학생, 축제 준비위원 파이팅! 유나가 겉으론 씩씩해도 딸기 샌드위치 먹으면 금방 힘내더라 — 익명의 반 친구』"),
          ...recordDiscovery(hooks, FH_EXP_SW.disc1Locker, "신발장 익명 응원 쪽지"),
          ...gainMoney(hooks, 1000, "신발장 행운의 간식비"),
          ...hooks.addStat("empathy", 1),
        ],
        [
          ifCond(
            stageIs(hooks.vars.slot, 0),
            hooks.narrate("아침 햇살이 비치는 본관 신발장이다. 실내화로 갈아 신는 학생들의 웃음소리가 들리는 듯하다."),
            hooks.narrate("해 질 녘 고요한 신발장이다. 아까 발견한 익명 응원 쪽지를 주머니에 고이 넣어 두었다."),
          ),
        ],
      ),
    ]);

    // 본관 복도 식수대 (`mc-c-campus-in-fountain` @(1,13))
    placePropOnObject(project, map, reach, used, "fh_exp_water_fountain", "복도 식수대", { x: 1, y: 13 }, [
      textAtBottom(),
      playSe(hooks.audio.seChime),
      ...hooks.narrate("시원한 물을 한 모금 마시니 축제 준비로 뻐근하던 머리가 상쾌하게 맑아졌다!"),
    ], false);

    // 학생회실 서기 선배 NPC (`ModernCity1[6]`)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_council_senior",
      name: "학생회 서기 지은",
      hint: { x: 18, y: 7 },
      textureKey: "tex_oprn_charset_modern_city1",
      characterIndex: 6,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "학생회 서기 지은", "어, 2학년 3반 전학생 시우 맞지? 유나 도와줘서 진짜 고마워. 옥상 올라가려면 이 복도 동쪽 끝 계단으로 올라가면 돼!"),
        choices([
          {
            text: "작년 축제 때 무슨 일이 있었어요?",
            then: [
              ...ambientSay(hooks, "학생회 서기 지은", "작년엔 유나가 남한테 부탁하는 걸 미안해해서 밤새 혼자 발주표 붙잡고 있다가 조명 업체를 놓쳤거든. 올해는 네가 옆에 있어서 유나 표정이 완전히 밝아졌어!"),
            ],
          },
          {
            text: "학교랑 동네에서 놓치면 아쉬운 곳 있나요?",
            then: [
              ...ambientSay(hooks, "학생회 서기 지은", "한빛역 지하철 입구 앞에 지역지 '이 기자'님이 나와 계셔! 학교·동네 곳곳의 '추억 단서 8개'를 모아 보여 드리면 푸짐한 취재 사례금을 주신대!"),
            ],
          },
          { text: "알려 주셔서 감사해요!", then: [] },
        ]),
      ],
    });

    // 학생회실 트로피 진열장 (`mc-c-campus-trophy-shelf` @(16,3)) + 타임캡슐 1번째 자리 단서 [1]
    placePropOnObject(project, map, reach, used, "fh_exp_council_trophy", "학생회실 트로피 진열장", { x: 16, y: 3 }, [
      textAtBottom(),
      setSw(FH_EXP_SW.timeCapsuleClue1, true),
      ifCond(
        swOff(FH_EXP_SW.councilTrophy),
        [
          setSw(FH_EXP_SW.councilTrophy, true),
          ...hooks.narrate("트로피 옆에 꽂힌 작년 한빛고 축제 기록 앨범을 펼쳤다. 불꽃이 꺼진 무대 앞에서 아쉬워하던 유나의 메모와 비밀 사물함 쪽지가 남아 있다."),
          ...hooks.narrate("『내년엔 꼭 다 같이 웃으면서 불꽃놀이 끝내자!』\n【타임캡슐 암호 단서 1/4】 본관 복도 자물쇠 사물함 1번째 숫자 — 첫 불꽃축제가 열린 10월의 앞자리: [ 1 ]"),
          hooks.toastMsg("타임캡슐 암호 단서 1/4 획득!", "1번째 자리: [ 1 ] (본관 복도 사물함)", "quest"),
          ...hooks.addStat("empathy", 1),
          ...hooks.addPrep(6),
        ],
        hooks.narrate("한빛고 학생회실의 역사가 담긴 트로피 진열장이다.\n【메모】 타임캡슐 사물함 암호 1번째 숫자: [ 1 ]"),
      ),
    ]);

    // 학생회실 복사기 (`mc-ogv2-in-sc-copy-machine` @(24,3)) — 인쇄 시 실제 부실 코르크 보드에 포스터가 붙는 changeTile 연출!
    placePropOnObject(project, map, reach, used, "fh_exp_council_copier", "학생회실 복사기", { x: 24, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.councilCopier),
        [
          setSw(FH_EXP_SW.councilCopier, true),
          playSe(hooks.audio.seChime),
          flash("white", 180),
          ...hooks.clubroomPosterChanges.map((c) => ({
            kind: "changeTile",
            mapId: c.mapId,
            layer: c.layer,
            x: c.x,
            y: c.y,
            tile: c.tile,
          }) as Command),
          ...hooks.narrate("윙— 탁탁탁! 축제 부스 안내 전단지 100장과 컬러 포스터를 깔끔하게 출력해 별관 기획부실 게시판에도 붙여 두었다!"),
          hooks.toastMsg("축제 포스터 100장 출력 & 게시!", "별관 부실 벽면이 축제 포스터로 채워졌다!", "unlock"),
          ...hooks.addStat("sense", 1),
          ...hooks.addPrep(5),
        ],
        hooks.narrate("종이 가득 채워진 복사기다. 아까 뽑아 둔 축제 전단지 100장이 가지런히 쌓여 있다."),
      ),
    ]);

    // 5프레임 애니메이션 인터랙티브 프롭 #1: 본관 복도 동쪽 벽면 『한빛고 2019 비밀 타임캡슐 사물함』(`iprop:modern-lockers` @(25,13) — 학생회실 문(19..20) 완전 개방!)
    placeInteractiveProp(map, used, {
      id: "fh_iprop_secret_locker",
      name: "비밀 타임캡슐 사물함",
      propId: "modern-lockers",
      at: { x: 25, y: 13 },
      footprint: { width: 2, height: 2 },
      openedSwitchId: FH_EXP_SW.timeCapsuleOpened,
      commands: [
        textAtBottom(),
        ...hooks.narrate("【한빛고 2019 비밀 타임캡슐 사물함】\n4자리 숫자 다이얼 자물쇠가 걸려 있다. 학교와 동네 곳곳의 메모 4개를 모으면 암호를 알 수 있다!"),
        ifCond(
          swOn(FH_EXP_SW.timeCapsuleClue1),
          hooks.narrate("• 1번째 단서 (학생회실 트로피): [ 1 ]"),
          hooks.narrate("• 1번째 단서: [ ? ] (힌트: 본관 학생회실 트로피 진열장)"),
        ),
        ifCond(
          swOn(FH_EXP_SW.timeCapsuleClue2),
          hooks.narrate("• 2번째 단서 (옥상 낙서 벤치): [ 0 ]"),
          hooks.narrate("• 2번째 단서: [ ? ] (힌트: 한빛고 옥상 낡은 벤치)"),
        ),
        ifCond(
          swOn(FH_EXP_SW.timeCapsuleClue3),
          hooks.narrate("• 3번째 단서 (커피공방 방명록): [ 2 ]"),
          hooks.narrate("• 3번째 단서: [ ? ] (힌트: 번화가 카페 '커피공방' 방명록)"),
        ),
        ifCond(
          swOn(FH_EXP_SW.timeCapsuleClue4),
          hooks.narrate("• 4번째 단서 (강변 불꽃 안내판): [ 7 ]"),
          hooks.narrate("• 4번째 단서: [ ? ] (힌트: 한빛 강변공원 불꽃 안내판)"),
        ),
        choices([
          {
            text: "4자리 다이얼 자물쇠를 돌려 본다!",
            then: [
              hooks.clearBust(),
              setSw(FH_EXP_SW.timeCapsuleLockTry, false),
              {
                kind: "combinationLock",
                prompt: "한빛고 2019 타임캡슐 4자리 암호를 맞추세요",
                mode: "digits",
                answer: "1027",
                allowCancel: true,
                successSwitchId: FH_EXP_SW.timeCapsuleLockTry,
              } as Command,
              ifCond(
                swOn(FH_EXP_SW.timeCapsuleLockTry),
                [
                  { kind: "showAnimation", target: { eventId: "fh_iprop_secret_locker" }, animationId: propFxId("modern-lockers"), wait: true } as Command,
                  setSw(FH_EXP_SW.timeCapsuleOpened, true),
                  playSe(hooks.audio.seChime),
                  flash("white", 280),
                  ...hooks.showGalleryCg(FH_CG_IDS.group),
                  ...hooks.narrate("철컥—!! 묵직한 4자리 자물쇠가 풀리며 사물함 문이 활짝 열렸다!!"),
                  ...hooks.narrate("안에는 선배들이 남긴 2019 한빛 불꽃축제 기념 단체 사진과 미사용 축제 지원금 3,000원, 특제 스파클러가 고스란히 들어 있었다!\n『우리의 불꽃을 다음 준비위원들에게 물려줍니다 — 2019 축제위원 일동』"),
                  ...hooks.hideGalleryCg(),
                  ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "2019 타임캡슐 비밀 보상!"),
                  ...gainMoney(hooks, 3000, "2019 타임캡슐 축제 지원금!"),
                  ...hooks.addAffection("yuna", 6),
                  ...hooks.addAffection("dohyun", 6),
                  ...hooks.addAffection("sora", 6),
                  ...hooks.addStat("sense", 1),
                  ...hooks.addStat("empathy", 1),
                  ...hooks.addStat("courage", 1),
                  ...hooks.addPrep(12),
                  hooks.toastMsg("비밀 사물함 해금 성공!! (1027)", "전원 호감도 +6 · 올스탯 +1 · 축제 준비도 +12!", "unlock"),
                ],
                hooks.narrate("자물쇠가 풀리지 않았다. 4곳의 단서(학생회실 트로피 · 옥상 벤치 · 커피공방 방명록 · 강변 안내판)를 확인한 뒤 다시 도전해 보자!"),
              ),
            ],
          },
          { text: "단서를 더 찾아보고 온다", then: [] },
        ]),
      ],
      openedCommands: [
        textAtBottom(),
        ...hooks.narrate("활짝 열린 2019 비밀 타임캡슐 사물함이다. 선배들이 남긴 축제 사진과 따뜻한 응원 문구가 아직도 가슴을 울린다."),
      ],
    });
  }

  // ── 2. 한빛고 별관 (`fh_clubroom` 32×15) ───────────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.clubroom, { x: 17, y: 13 });

    // 단서 2/8: 별관 급식실·매점 이모 (`ModernCity5[5]`) + 오늘의 간식 퀴즈!
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_cafeteria_auntie",
      name: "별관 매점 이모",
      hint: { x: 16, y: 4 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 5,
      facing: "down",
      sparkle: true,
      commands: [
        textAtBottom(),
        ifCond(
          swOff(FH_EXP_SW.disc2Cafeteria),
          [
            ...ambientSay(hooks, "별관 매점 이모", "어이구, 2학년 3반 전학생 왔구나! 축제 준비하느라 고생이 많지? 이모가 내는 한빛고 상식 퀴즈 맞히면 특별 간식 하나 공짜로 챙겨 줄게!"),
            ...ambientSay(hooks, "별관 매점 이모", "문제! 우리 학교 밴드부 서도현 선배가 목 풀 때 제일 자주 찾는 가을 음료는 뭘까?"),
            choices([
              {
                text: "따뜻한 유자꿀차",
                then: [
                  ...ambientSay(hooks, "별관 매점 이모", "딩동댕!! 눈치 백 단이네! 자, 여학생들한테 인기 최고인 딸기 샌드위치 하나 서비스로 줄게. 친구랑 나눠 먹어!"),
                  ...recordDiscovery(hooks, FH_EXP_SW.disc2Cafeteria, "별관 매점 이모의 퀴즈"),
                  ...gainItem(hooks, FH_ITEM.strawberrySando, "딸기 생크림 샌드위치", "매점 이모 퀴즈 정답 서비스!"),
                ],
              },
              {
                text: "매운 떡볶이 국물",
                then: [
                  ...ambientSay(hooks, "별관 매점 이모", "하하, 그건 노래 부르기 전에 먹으면 큰일 나지~ 힌트는 달콤하고 따뜻한 과일차란다! 다시 도전해 봐!"),
                ],
              },
              {
                text: "탄산 에너지 드링크",
                then: [
                  ...ambientSay(hooks, "별관 매점 이모", "아깝다! 도현이는 목 상한다고 탄산은 피하더라구. 따뜻한 과일차를 떠올려 봐!"),
                ],
              },
            ]),
          ],
          [
            ...ambientSay(hooks, "별관 매점 이모", "축제 준비 잘 되고 있지? 배고플 땐 언제든 별관 매점 들러! 소라는 참치마요, 유나는 딸기 샌드위치 좋아하니까 참고하고~"),
          ],
        ),
      ],
    });

    // 별관 복도 트로피 진열장 (`mc-c-campus-trophy-shelf` @(29,12))
    placePropOnObject(project, map, reach, used, "fh_exp_annex_trophy", "밴드부 우승 트로피", { x: 29, y: 12 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.annexTrophy),
        [
          setSw(FH_EXP_SW.annexTrophy, true),
          ...hooks.narrate("『제14회 청소년 록 페스티벌 최우수 기타상 — 한빛고 서도현』"),
          ...hooks.narrate("반짝이는 트로피 뒤에 끼워진 공연 티켓을 보니, 도현 선배가 얼마나 음악을 사랑하는지 전해진다."),
          ...hooks.addStat("courage", 1),
        ],
        hooks.narrate("한빛고 밴드부의 빛나는 우승 트로피가 별관 복도 진열장 안에 놓여 있다."),
      ),
    ]);

    // 기획부실 소파 (`mc-c-campus-lounge-sofa` @(1,3))
    placePropOnObject(project, map, reach, used, "fh_exp_club_sofa", "부실 소파 위 스케치 노트", { x: 1, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.clubSofaCroquis),
        [
          setSw(FH_EXP_SW.clubSofaCroquis, true),
          ...hooks.narrate("부실 소파 옆에 채소라가 그린 축제 포스터 배색 테스트 종이가 놓여 있다. 구석에 조그맣게 '강변 불꽃은 주황+금빛'이라고 적혀 있다."),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("동아리 선배들이 쓰던 푹신한 소파다. 10분만 누워 있어도 잠들 것 같다."),
      ),
    ], false);
  }

  // ── 3. 한빛고 교정 광장 (`fh_campus_plaza` 48×36) ──────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.campusPlaza, { x: 13, y: 26 });

    // 단서 3/8: 교정 교훈석 (`mc-c-campus-school-stone` @(8,28))
    placePropOnObject(project, map, reach, used, "fh_exp_school_stone", "한빛고 교훈석", { x: 8, y: 28 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc3Clover),
        [
          ...hooks.narrate("『스스로 빛나는 별이 되라 — 한빛고등학교』\n교훈석 아래 노란 은행잎을 들춰 보니, 선명한 네잎클로버와 1,000원 지폐가 접혀 있다!"),
          ...recordDiscovery(hooks, FH_EXP_SW.disc3Clover, "교훈석 밑 네잎클로버"),
          ...gainMoney(hooks, 1000, "은행잎 아래 행운의 1,000원"),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("가을 햇살을 머금은 한빛고 교훈석이다. 왠지 이번 축제가 꼭 잘 풀릴 것 같은 기분이 든다."),
      ),
    ]);

    // 운동장 축구부 친구 재훈 (`ModernCity1[1]`) — 즉석 승부차기 미니게임(`actionGauge`)!
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_soccer_friend",
      name: "축구부 재훈",
      hint: { x: 33, y: 22 },
      textureKey: "tex_oprn_charset_modern_city1",
      characterIndex: 1,
      facing: "up",
      sparkle: true,
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "축구부 재훈", "오, 2학년 3반 전학생! 축제 준비하느라 뻐근하지? 나랑 승부차기 한 판 차고 갈래? 골 넣으면 우리 축구부 애들이 축제 부스 홍보 쫙 돌려 줄게!"),
        choices([
          {
            text: "좋아, 승부차기 슛 도전! (시간 소모 없음)",
            then: [
              hooks.clearBust(),
              {
                kind: "actionGauge",
                label: "골대 구석으로 강슛 타이밍!!",
                durationMs: 1650,
                style: "cast",
                allowCancel: false,
                resultSwitchId: FH_EXP_SW.pkGaugeOk,
              } as Command,
              ifCond(
                swOn(FH_EXP_SW.pkGaugeOk),
                [
                  playSe(hooks.audio.seChime),
                  flash("white", 220),
                  setVar(FH_EXP_VAR.pkResult, "+=", 1),
                  ifCond(
                    swOff(FH_EXP_SW.pkWon),
                    [
                      setSw(FH_EXP_SW.pkWon, true),
                      ...ambientSay(hooks, "축구부 재훈", "와아아—!! 구석에 완벽하게 꽂혔어!! 약속대로 축구부 단톡방에 축제 부스 홍보 쫙 올릴게! 시원한 음료수 사 먹으라고 용돈도 챙겨 가!"),
                      ...hooks.addStat("courage", 1),
                      ...hooks.addPrep(8),
                      ...gainMoney(hooks, 1500, "축구부 승부차기 승리 내기"),
                    ],
                    [
                      ...ambientSay(hooks, "축구부 재훈", "나이스 골!! 진짜 킥 감각 죽이는데? 축제 끝나면 축구부 한 번 놀러 와!"),
                    ],
                  ),
                ],
                [
                  playSe(hooks.audio.seShock),
                  shake(180),
                  ...ambientSay(hooks, "축구부 재훈", "아깝다, 골대 살짝 빗나갔어! 시간 안 깎이니까 감 잡힐 때까지 얼마든지 다시 차 봐!"),
                ],
              ),
            ],
          },
          { text: "다음에 차 볼게!", then: [...ambientSay(hooks, "축구부 재훈", "오케이, 축제 준비 파이팅!")] },
        ]),
      ],
    });

    // 캠퍼스 명물 삼색 고양이 「치즈」 (`Animal[1]` · 교정 잔디를 천천히 거니는 살아 있는 펫!)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_campus_cat",
      name: "고양이 치즈",
      hint: { x: 8, y: 21 },
      textureKey: "tex_easyrpg_charset_animal",
      characterIndex: 1,
      facing: "down",
      sparkle: true,
      roam: true,
      commands: [
        textAtBottom(),
        playSe(hooks.audio.seHeart),
        ...hooks.narrate("【고양이 치즈】 야옹~♪\n은행나무 벤치 아래서 햇볕을 쬐고 있는 한빛고 명물 삼색 고양이다."),
        choices([
          {
            text: "턱 밑을 살살 쓰다듬어 준다",
            then: [
              ...hooks.narrate("【고양이 치즈】 그르릉… 그르릉…\n치즈가 기분 좋게 눈을 감고 손등에 머리를 비볐다!"),
              ifCond(swOff(FH_EXP_SW.catPetted), [
                setSw(FH_EXP_SW.catPetted, true),
                ...hooks.addStat("empathy", 1),
              ]),
            ],
          },
          {
            text: "『참치마요 삼각김밥』을 조금 나눠 준다",
            then: [
              {
                kind: "fork",
                condition: { kind: "item", itemId: FH_ITEM.tunaOnigiri, present: true },
                then: [
                  { kind: "changeItem", itemId: FH_ITEM.tunaOnigiri, op: "-=", amount: 1 } as Command,
                  ...hooks.narrate("【고양이 치즈】 냐아앙!!\n치즈가 참치마요를 맛있게 먹더니, 화단 구석에서 반짝이는 물건을 물어와 발 앞에 내려놓았다!"),
                  ifCond(
                    swOff(FH_EXP_SW.catGifted),
                    [
                      setSw(FH_EXP_SW.catGifted, true),
                      ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "고양이 치즈의 보답!"),
                      ...gainMoney(hooks, 1000, "화단에서 치즈가 물어온 동전"),
                      ...hooks.addStat("empathy", 1),
                    ],
                    [
                      ...gainMoney(hooks, 500, "치즈가 물어온 반짝이는 500원 동전"),
                    ],
                  ),
                ],
                else: [
                  ...hooks.narrate("가방에 『참치마요 삼각김밥』이 없다. 번화가 '우리마트'에서 사 오면 치즈가 아주 좋아할 것 같다!"),
                ],
              } as Command,
            ],
          },
          { text: "인사하고 지나간다", then: [] },
        ]),
      ],
    });

    // 교문 경비 아저씨 (`ModernCity5[3]`)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_guard",
      name: "교문 경비 아저씨",
      hint: { x: 18, y: 28 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 3,
      facing: "left",
      commands: [
        textAtBottom(),
        ifCond(
          stageIs(hooks.vars.slot, 2),
          ambientSay(hooks, "교문 경비 아저씨", "밤공기가 제법 쌀쌀해졌구나. 번화가 '우리마트'나 강변공원 갈 때 차 조심하고, 너무 늦지 않게 들어가거라!"),
          ambientSay(hooks, "교문 경비 아저씨", "올가을 불꽃축제 준비한다면서? 정문 건너 횡단보도만 지나면 바로 한빛역 앞 번화가랑 강변공원이니 동선 챙기기 딱 좋지!"),
        ),
      ],
    });

    // 실내체육관 정문 (`mc-bld-gym-green` 정면 @(36,13))
    placePropOnObject(project, map, reach, used, "fh_exp_gym_door", "실내체육관", { x: 36, y: 13 }, [
      textAtBottom(),
      ifCond(
        stageIs(hooks.vars.slot, 0),
        hooks.narrate("실내체육관 안에서 농구공 튀기는 소리와 응원 구호가 힘차게 울려 퍼진다."),
        hooks.narrate("체육관 창문 너머로 축제 당일 쓸 접이식 테이블과 조명 스탠드가 쌓여 있는 모습이 보인다."),
      ),
    ], false);

    // 살아 움직이는 교정 중앙 분수대 (`mc-fountain-anim` 3×3 @(20..22, 17..19))
    placePropOnObject(project, map, reach, used, "fh_exp_campus_fountain", "교정 중앙 분수대", { x: 21, y: 19 }, [
      textAtBottom(),
      playSe(hooks.audio.seChime),
      ifCond(
        swOff(FH_EXP_SW.campusFountainToday),
        [
          setSw(FH_EXP_SW.campusFountainToday, true),
          ...hooks.narrate("시원하게 솟아오르는 교정 분수대 물보라를 바라보다가, 돌턱 틈에서 반짝이는 행운의 500원 동전을 주웠다!"),
          ...gainMoney(hooks, 500, "교정 분수대 돌턱의 행운 동전"),
          ...hooks.addStat("empathy", 1),
        ],
        hooks.narrate("가을 햇살을 받아 찰랑이는 한빛고 중앙 분수대다. 물소리를 들으니 마음이 차분해진다."),
      ),
    ], true);

    // 살아 움직이는 교정 서쪽 잔디 생태 수련연못 (`mc-w04-water-eco-lotus-pond` 4×3 @(2..5, 16..18))
    placePropOnObject(project, map, reach, used, "fh_exp_campus_lotus", "교정 생태 수련연못", { x: 3, y: 18 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.campusLotusSeen),
        [
          setSw(FH_EXP_SW.campusLotusSeen, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("분홍 수련꽃 위로 잔물결이 동그랗게 퍼진다! 스마트폰으로 예쁜 색감을 찍어 채소라에게 포스터 참고용으로 보내 주었다."),
          ...hooks.addStat("sense", 1),
          ...hooks.addAffection("sora", 3),
          hooks.toastMsg("수련연못 스케치 영감 공유!", "감성 +1 · 채소라 호감도 +3", "unlock"),
        ],
        hooks.narrate("수련 잎 사이로 잔잔한 물결이 계속 번지는 한빛고 동쪽 생태 연못이다."),
      ),
    ], true);

    // 5프레임 애니메이션 인터랙티브 프롭 #2: 교정 『행운의 음료 자판기』(`iprop:modern-vending` @(29, 16))
    placeInteractiveProp(map, used, {
      id: "fh_iprop_campus_vending",
      name: "교정 행운의 자판기",
      propId: "modern-vending",
      at: { x: 29, y: 16 },
      footprint: { width: 2, height: 3 },
      commands: [
        textAtBottom(),
        ...hooks.narrate("【교정 행운의 음료 자판기】 500원으로 시원·따뜻한 인기 음료를 바로 뽑을 수 있다! 가끔 '당첨! 한 캔 더' 행운 보너스도 터진다."),
        choices([
          {
            text: "500원 · 『따뜻한 유자꿀차』 뽑기 (도현 최애)",
            then: [
              ifCond(
                stageAtLeast(hooks.vars.money, 500),
                [
                  { kind: "changeGold", op: "-=", amount: 500 } as Command,
                  setVar(hooks.vars.money, "-=", 500),
                  { kind: "showAnimation", target: { eventId: "fh_iprop_campus_vending" }, animationId: propFxId("modern-vending"), wait: true } as Command,
                  ...gainItem(hooks, FH_ITEM.guitarPick, "따뜻한 유자꿀차", "교정 자판기에서 방금 뽑은 음료!"),
                  ifCond(
                    swOff(FH_EXP_SW.vendingBonusToday),
                    [
                      setSw(FH_EXP_SW.vendingBonusToday, true),
                      flash("white", 180),
                      playSe(hooks.audio.seChime),
                      ...hooks.narrate("띠리링—!! 「777 당첨! 500원 행운 페이백!」 자판기 반환구에서 동전이 쏟아졌다!!"),
                      ...gainMoney(hooks, 500, "자판기 777 당첨 페이백!"),
                      ...hooks.addStat("sense", 1),
                    ],
                    [],
                  ),
                ],
                hooks.narrate("500원이 모자란다!"),
              ),
            ],
          },
          {
            text: "500원 · 『아이스 아메리카노』 뽑기",
            then: [
              ifCond(
                stageAtLeast(hooks.vars.money, 500),
                [
                  { kind: "changeGold", op: "-=", amount: 500 } as Command,
                  setVar(hooks.vars.money, "-=", 500),
                  { kind: "showAnimation", target: { eventId: "fh_iprop_campus_vending" }, animationId: propFxId("modern-vending"), wait: true } as Command,
                  ...gainItem(hooks, FH_ITEM.americano, "아이스 아메리카노", "교정 자판기에서 방금 뽑은 커피!"),
                  ifCond(
                    swOff(FH_EXP_SW.vendingBonusToday),
                    [
                      setSw(FH_EXP_SW.vendingBonusToday, true),
                      flash("white", 180),
                      playSe(hooks.audio.seChime),
                      ...hooks.narrate("띠리링—!! 「777 당첨! 500원 행운 페이백!」 자판기 반환구에서 동전이 쏟아졌다!!"),
                      ...gainMoney(hooks, 500, "자판기 777 당첨 페이백!"),
                      ...hooks.addStat("sense", 1),
                    ],
                    [],
                  ),
                ],
                hooks.narrate("500원이 모자란다!"),
              ),
            ],
          },
          { text: "다음에 마신다", then: [] },
        ]),
      ],
    });
  }

  // ── 4. 한빛고 옥상 (`fh_rooftop` 28×20) ────────────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.rooftop, { x: 14, y: 12 });

    // 단서 4/8: 옥상 물탱크 (`mc-roof-water-tank` @(5,6))
    placePropOnObject(project, map, reach, used, "fh_exp_rooftop_tank", "옥상 물탱크 뒤편", { x: 5, y: 6 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc4Pick),
        [
          ...hooks.narrate("물탱크 그늘 아래 낡은 틴케이스가 놓여 있다. 열어 보니 닳아 버린 붉은 기타 피크와 악보 초안, 그리고 카페 쿠폰이 들어 있다!"),
          ...hooks.narrate("『강변 불꽃 아래서 부를 마지막 앙코르 — 포기하기 전에 한 번만 더 쳐 보자. S.D.H』"),
          ...recordDiscovery(hooks, FH_EXP_SW.disc4Pick, "물탱크 뒤 도현의 기타 피크"),
          ...hooks.addStat("courage", 1),
          ...hooks.addAffection("dohyun", 5),
          ...gainMoney(hooks, 1500, "틴케이스 속 카페 음료 쿠폰 환급"),
        ],
        hooks.narrate("시원한 바람이 스치는 옥상 물탱크 뒤편이다. 도현 선배가 홀로 기타를 치며 고민했을 흔적이 남아 있다."),
      ),
    ]);

    // 낡은 낙서 벤치 (`mc-roof-bench-weathered` @(5,11)) + 타임캡슐 2번째 자리 단서 [0]
    placePropOnObject(project, map, reach, used, "fh_exp_rooftop_bench", "낙서 가득한 옥상 벤치", { x: 5, y: 11 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.timeCapsuleClue2),
        [
          setSw(FH_EXP_SW.timeCapsuleClue2, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("벤치 나무판에 졸업생들이 새겨 둔 낙서가 가득하다.\n『2019 가을 축제 여기서 고백 성공!!』『불꽃 터질 때 손 잡으면 평생 간대』"),
          ...hooks.narrate("【타임캡슐 암호 단서 2/4】 벤치 모서리에 또렷이 동그라미 친 숫자: 본관 비밀 사물함 2번째 자리는 [ 0 ] !"),
          hooks.toastMsg("타임캡슐 암호 단서 2/4 획득!", "2번째 자리: [ 0 ] (본관 복도 사물함)", "quest"),
        ],
        hooks.narrate("졸업생들의 추억이 새겨진 옥상 벤치다.\n【메모】 타임캡슐 사물함 암호 2번째 숫자: [ 0 ]"),
      ),
    ], true);
  }

  // ── 5. 한빛역 앞 번화가 (`fh_downtown` 48×36) ──────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.downtown, { x: 20, y: 18 });

    // 단서 5/8 + 반복 소원 빌기: 번화가 공원 분수대 (`mc-ogv2-prop-fountain-a` @(9,29))
    placePropOnObject(project, map, reach, used, "fh_exp_dt_fountain", "번화가 소원의 분수", { x: 9, y: 29 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc5Fountain),
        [
          ...hooks.narrate("물보라가 반짝이는 번화가 광장 분수대다! 벤치 옆 틈새에서 떨어져 있던 1,000원 지폐와 '소원의 분수' 안내 문구를 발견했다."),
          ...recordDiscovery(hooks, FH_EXP_SW.disc5Fountain, "번화가 소원의 분수"),
          ...gainMoney(hooks, 1000, "분수대 벤치 옆 행운의 1,000원"),
        ],
        [],
      ),
      ...hooks.narrate("【소원의 분수】 500원을 던져 좋아하는 사람의 이름을 빌면 마음이 닿는다는 동네 전설이 있다. (하루 1회)"),
      ifCond(
        swOn(FH_EXP_SW.fountainWishToday),
        hooks.narrate("오늘은 이미 분수대에 소원을 빌었다. 내일 다시 들러 보자!"),
        [
          choices([
            {
              text: "500원을 던져 '한유나'와의 약속을 빈다",
              then: [
                ifCond(
                  stageAtLeast(hooks.vars.money, 500),
                  [
                    { kind: "changeGold", op: "-=", amount: 500 } as Command,
                    setVar(hooks.vars.money, "-=", 500),
                    setSw(FH_EXP_SW.fountainWishToday, true),
                    ...hooks.narrate("퐁당—! 반짝이는 물결 위로 한유나의 웃는 얼굴이 스쳐 지나갔다."),
                    ...hooks.addAffection("yuna", 4),
                  ],
                  hooks.narrate("동전이 모자란다! (500원 필요)"),
                ),
              ],
            },
            {
              text: "500원을 던져 '서도현' 선배의 무대를 빈다",
              then: [
                ifCond(
                  stageAtLeast(hooks.vars.money, 500),
                  [
                    { kind: "changeGold", op: "-=", amount: 500 } as Command,
                    setVar(hooks.vars.money, "-=", 500),
                    setSw(FH_EXP_SW.fountainWishToday, true),
                    ...hooks.narrate("퐁당—! 강변 무대에서 울려 퍼질 기타 선율이 귀에 맴도는 듯하다."),
                    ...hooks.addAffection("dohyun", 4),
                  ],
                  hooks.narrate("동전이 모자란다! (500원 필요)"),
                ),
              ],
            },
            {
              text: "500원을 던져 '채소라'의 그림이 빛나길 빈다",
              then: [
                ifCond(
                  stageAtLeast(hooks.vars.money, 500),
                  [
                    { kind: "changeGold", op: "-=", amount: 500 } as Command,
                    setVar(hooks.vars.money, "-=", 500),
                    setSw(FH_EXP_SW.fountainWishToday, true),
                    ...hooks.narrate("퐁당—! 노을빛 수채화처럼 따뜻한 색이 물결 위에 번졌다."),
                    ...hooks.addAffection("sora", 4),
                  ],
                  hooks.narrate("동전이 모자란다! (500원 필요)"),
                ),
              ],
            },
            { text: "그냥 물보라만 구경한다", then: [] },
          ]),
        ],
      ),
    ]);

    // 행운의 500원 캡슐 뽑기 머신 (`mo2k-c13-gacha-row-4` @(17..19, 20..22) 중앙 본체 `(18,22)`) — 황금 레버 타이밍 미니게임 탑재!
    placePropOnObject(project, map, reach, used, "fh_exp_dt_gacha", "행운의 500원 캡슐 뽑기", { x: 18, y: 22 }, [
      textAtBottom(),
      ...hooks.narrate("【번화가 명물 · 행운의 500원 캡슐 뽑기!】\n500원을 넣고 레버를 돌리면 인기 선물 캡슐이 나온다! 황금 레버 타이밍에 도전하면 추가 보너스 동전까지! (시간 소모 없음)"),
      choices([
        {
          text: "500원 넣고 레버를 돌린다! (일반 뽑기)",
          then: [
            ifCond(
              stageAtLeast(hooks.vars.money, 500),
              [
                { kind: "changeGold", op: "-=", amount: 500 } as Command,
                setVar(hooks.vars.money, "-=", 500),
                setVar(FH_EXP_VAR.gachaCount, "+=", 1),
                playSe(hooks.audio.seChime),
                ifCond(
                  stageIs(FH_EXP_VAR.gachaCount, 1),
                  [
                    ...hooks.narrate("데구르르— 초록 캡슐 당첨!! 『참치마요 삼각김밥』 교환권이 나왔다!"),
                    ...gainItem(hooks, FH_ITEM.tunaOnigiri, "참치마요 삼각김밥", "500원 캡슐 뽑기 대박!"),
                  ],
                  [
                    ifCond(
                      stageIs(FH_EXP_VAR.gachaCount, 2),
                      [
                        ...hooks.narrate("데구르르— 노란 캡슐 당첨!! 『따뜻한 유자꿀차』 교환권이 나왔다!"),
                        ...gainItem(hooks, FH_ITEM.guitarPick, "따뜻한 유자꿀차", "500원 캡슐 뽑기 대박!"),
                      ],
                      [
                        ifCond(
                          stageIs(FH_EXP_VAR.gachaCount, 3),
                          [
                            flash("white", 220),
                            ...hooks.narrate("데구르르— 황금 캡슐 초대박!! 한정 『딸기 생크림 샌드위치』 교환권이 나왔다!!"),
                            ...gainItem(hooks, FH_ITEM.strawberrySando, "딸기 생크림 샌드위치", "황금 캡슐 레어 당첨!!"),
                          ],
                          [
                            ifCond(
                              stageIs(FH_EXP_VAR.gachaCount, 4),
                              [
                                flash("white", 220),
                                ...hooks.narrate("데구르르— 별빛 캡슐 당첨!! 『손불꽃 스파클러』 세트가 나왔다!!"),
                                ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "별빛 캡슐 레어 당첨!"),
                              ],
                              [
                                setVar(FH_EXP_VAR.gachaCount, "=", 0),
                                ...hooks.narrate("데구르르— 깔끔한 커피 캡슐! 『아이스 아메리카노』 교환권이 나왔다!"),
                                ...gainItem(hooks, FH_ITEM.americano, "아이스 아메리카노", "500원 캡슐 뽑기 당첨!"),
                              ],
                            ),
                          ],
                        ),
                      ],
                    ),
                  ],
                ),
              ],
              hooks.narrate("500원이 모자란다! 카페 '커피공방'에서 실습을 돕거나 동네를 탐색해 동전을 모아 보자."),
            ),
          ],
        },
        {
          text: "500원 · 황금 레버 타이밍 도전! (성공 시 레어 캡슐 + 500원 보너스!)",
          then: [
            ifCond(
              stageAtLeast(hooks.vars.money, 500),
              [
                { kind: "changeGold", op: "-=", amount: 500 } as Command,
                setVar(hooks.vars.money, "-=", 500),
                hooks.clearBust(),
                {
                  kind: "actionGauge",
                  label: "황금 캡슐 레버 스냅 타이밍!!",
                  durationMs: 1550,
                  style: "cast",
                  allowCancel: false,
                  resultSwitchId: FH_EXP_SW.gachaBoostOk,
                } as Command,
                ifCond(
                  swOn(FH_EXP_SW.gachaBoostOk),
                  [
                    flash("white", 220),
                    playSe(hooks.audio.seChime),
                    ...hooks.narrate("찰칵— 완벽한 손맛!! 황금 캡슐과 행운의 500원 페이백이 동시에 떨어졌다!!"),
                    ...gainItem(hooks, FH_ITEM.strawberrySando, "딸기 생크림 샌드위치", "황금 레버 대성공!"),
                    ...gainMoney(hooks, 500, "황금 레버 페이백 보너스!"),
                  ],
                  [
                    playSe(hooks.audio.seItem),
                    ...hooks.narrate("아깝다, 살짝 빗나갔지만 기본 캡슐은 챙겼다! 『아이스 아메리카노』 교환권을 받았다."),
                    ...gainItem(hooks, FH_ITEM.americano, "아이스 아메리카노", "캡슐 뽑기 기본 상품"),
                  ],
                ),
              ],
              hooks.narrate("500원이 모자란다!"),
            ),
          ],
        },
        { text: "다음에 뽑아 보자", then: [] },
      ]),
    ]);

    // 5프레임 애니메이션 인터랙티브 프롭 #3: 번화가 『인형 뽑기 크레인』(`iprop:modern-claw-machine` @(33, 22))
    placeInteractiveProp(map, used, {
      id: "fh_iprop_claw_machine",
      name: "번화가 인형 뽑기 크레인",
      propId: "modern-claw-machine",
      at: { x: 33, y: 22 },
      footprint: { width: 2, height: 2 },
      commands: [
        textAtBottom(),
        ...hooks.narrate("【번화가 아케이드 · 인형 뽑기 크레인!】\n500원을 넣고 타이밍에 맞춰 집게를 내리면 귀여운 인형과 축제 인기 선물을 한 번에 낚아 올릴 수 있다! (시간 소모 없음)"),
        choices([
          {
            text: "500원 넣고 크레인 집게 낙하 도전!",
            then: [
              ifCond(
                stageAtLeast(hooks.vars.money, 500),
                [
                  { kind: "changeGold", op: "-=", amount: 500 } as Command,
                  setVar(hooks.vars.money, "-=", 500),
                  hooks.clearBust(),
                  {
                    kind: "actionGauge",
                    label: "인형 머리 위로 집게 낙하!!",
                    durationMs: 1600,
                    style: "gather",
                    allowCancel: false,
                    resultSwitchId: FH_EXP_SW.clawGaugeOk,
                  } as Command,
                  { kind: "showAnimation", target: { eventId: "fh_iprop_claw_machine" }, animationId: propFxId("modern-claw-machine"), wait: true } as Command,
                  ifCond(
                    swOn(FH_EXP_SW.clawGaugeOk),
                    [
                      flash("white", 240),
                      playSe(hooks.audio.seChime),
                      setVar(FH_EXP_VAR.clawWins, "+=", 1),
                      ifCond(
                        swOff(FH_EXP_SW.clawWonFirst),
                        [
                          setSw(FH_EXP_SW.clawWonFirst, true),
                          ...hooks.narrate("우와아—!! 집게가 귀여운 곰인형과 『손불꽃 스파클러』 세트를 단번에 낚아 올렸다!! 주변 행인들이 박수를 보낸다!"),
                          ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "인형 뽑기 첫 성공 대박!"),
                          ...gainMoney(hooks, 1000, "인형 뽑기 첫 성공 행운 보너스"),
                          ...hooks.addStat("courage", 1),
                        ],
                        [
                          ...hooks.narrate("나이스 캐치!! 집게가 한정 『딸기 생크림 샌드위치』 교환 쿠폰 인형을 뽑아 올렸다!"),
                          ...gainItem(hooks, FH_ITEM.strawberrySando, "딸기 생크림 샌드위치", "인형 뽑기 성공 보상!"),
                        ],
                      ),
                    ],
                    [
                      playSe(hooks.audio.seShock),
                      shake(140),
                      ...hooks.narrate("으악, 출구 바로 앞에서 인형이 살짝 미끄러졌다! 대신 위로상 200원 할인 동전이 나왔다."),
                      ...gainMoney(hooks, 200, "인형 뽑기 아차상 위로 동전"),
                    ],
                  ),
                ],
                hooks.narrate("500원이 모자란다!"),
              ),
            ],
          },
          { text: "유리창 너머 인형만 구경한다", then: [] },
        ]),
      ],
    });

    // 5프레임 애니메이션 인터랙티브 프롭 #4: 번화가 『축제 소품 무인 택배 보관함』(`iprop:modern-parcel-locker` @(37, 22))
    placeInteractiveProp(map, used, {
      id: "fh_iprop_parcel_locker",
      name: "축제 소품 무인 택배 보관함",
      propId: "modern-parcel-locker",
      at: { x: 37, y: 22 },
      footprint: { width: 2, height: 2 },
      openedSwitchId: FH_EXP_SW.parcelPickedUp,
      commands: [
        textAtBottom(),
        ...hooks.narrate("【한빛역 앞 무인 택배 보관함】 화면에 『한빛고 축제 준비위원회 — 한유나 외 1인』 앞으로 도착한 LED 가랜드 택배 알림이 떠 있다!"),
        choices([
          {
            text: "수령 번호를 입력해 축제 소품 택배를 꺼낸다!",
            then: [
              { kind: "showAnimation", target: { eventId: "fh_iprop_parcel_locker" }, animationId: propFxId("modern-parcel-locker"), wait: true } as Command,
              setSw(FH_EXP_SW.parcelPickedUp, true),
              playSe(hooks.audio.seChime),
              flash("white", 220),
              ...hooks.narrate("딸깍—! 보관함 문이 활짝 열리며 반짝이는 축제용 LED 가랜드와 유나의 감사 메모가 들어 있는 상자를 찾았다!\n『시우야, 대신 찾아 줘서 진짜 고마워!! 간식비 챙겨 뒀어 — 유나』"),
              ...hooks.addPrep(10),
              ...hooks.addAffection("yuna", 4),
              ...gainMoney(hooks, 1500, "유나가 택배 안에 넣어 둔 간식비!"),
              hooks.toastMsg("축제 LED 가랜드 택배 수령!", "축제 준비도 +10 · 한유나 호감도 +4", "unlock"),
            ],
          },
          { text: "나중에 찾으러 온다", then: [] },
        ]),
      ],
      openedCommands: [
        textAtBottom(),
        ...hooks.narrate("이미 유나의 축제 LED 가랜드 택배를 찾아 둔 무인 택배 보관함이다. 문이 깔끔하게 열려 있다."),
      ],
    });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_gacha_kid",
      name: "뽑기 소년 민수",
      hint: { x: 16, y: 23 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 0,
      facing: "right",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "뽑기 소년 민수", "우와 형! 저 500원 뽑기 기계 혜자야!! 세 번째엔 꼭 황금 캡슐에서 딸기 샌드위치 나오고, 네 번째엔 불꽃 스파클러가 나온다니까?!"),
      ],
    });

    // 추억 단서 8종 수집 보상 NPC: 한빛시 지역지 사진기자 이 기자 (`ModernCity4[6]`)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_reporter",
      name: "지역지 이 기자",
      hint: { x: 14, y: 31 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 6,
      facing: "up",
      sparkle: true,
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "지역지 이 기자", "안녕, 한빛고 축제 준비위원 학생! 난 한빛시 지역지 사진기자야. 학교랑 동네 8곳에 숨겨진 『축제 추억 단서』를 모으고 있거든!"),
        ifCond(
          stageAtLeast(FH_EXP_VAR.discoveries, 8),
          [
            ifCond(
              swOff(FH_EXP_SW.discReward8),
              [
                setSw(FH_EXP_SW.discReward8, true),
                flash("white", 280),
                ...ambientSay(hooks, "지역지 이 기자", "세상에, 8곳 추억 단서를 전부 찾아오다니!! 이번 한빛고 불꽃축제 특집 기사는 완전 대박이야! 여기 특별 취재 보너스 전부 챙겨 가!!"),
                ...hooks.addAffection("yuna", 8),
                ...hooks.addAffection("dohyun", 8),
                ...hooks.addAffection("sora", 8),
                ...hooks.addPrep(15),
                ...gainMoney(hooks, 5000, "8/8 완벽 탐험 특집 기사 사례금"),
                hooks.toastMsg("칭호 해금: 한빛고 완벽 탐험가!", "8개 맵 추억 단서 100% 수집 완료!", "unlock"),
              ],
              ambientSay(hooks, "지역지 이 기자", "8곳 단서를 전부 모아 줘서 정말 고마워! D-DAY 불꽃놀이 밤에 멋진 사진 찍어 줄게!"),
            ),
          ],
          [
            ifCond(
              stageAtLeast(FH_EXP_VAR.discoveries, 4),
              [
                ifCond(
                  swOff(FH_EXP_SW.discReward4),
                  [
                    setSw(FH_EXP_SW.discReward4, true),
                    flash("white", 240),
                    ...ambientSay(hooks, "지역지 이 기자", "오! 벌써 추억 단서를 4개 이상 모았네?! 중간 취재 사례금으로 5,000원이랑 스파클러, 그리고 자신감 듬뿍 챙겨 줄게! 8개 다 모으면 더 큰 선물이 기다려!"),
                    ...gainMoney(hooks, 5000, "추억 단서 4개 달성 취재 사례금"),
                    ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "이 기자의 중간 보상!"),
                    ...hooks.addStat("sense", 1),
                    ...hooks.addStat("empathy", 1),
                    ...hooks.addStat("courage", 1),
                  ],
                  ambientSay(hooks, "지역지 이 기자", "절반 넘게 모았네! 남은 장소는 본관 신발장 · 별관 매점 · 교정 교훈석 · 옥상 물탱크 · 번화가 분수 · 커피공방 방명록 · 우리마트 잡지대 · 강변 분수대 중 안 가 본 곳을 둘러봐!"),
                ),
              ],
              [
                ...ambientSay(hooks, "지역지 이 기자", "8개 맵마다 하나씩 숨겨진 반짝이는 단서를 찾아 봐! (본관 신발장 · 별관 매점 · 교정 교훈석 · 옥상 물탱크 · 번화가 분수 · 커피공방 방명록 · 우리마트 잡지대 · 강변 분수대)\n4개만 모아 와도 5,000원 + 스파클러 + 매력 올스탯을 챙겨 줄게!"),
              ],
            ),
          ],
        ),
      ],
    });

    // 번화가 산책 코기 「콩이」 (`Animal[0]` · 공원을 종종거리며 산책!)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_downtown_dog",
      name: "강아지 콩이",
      hint: { x: 13, y: 28 },
      textureKey: "tex_easyrpg_charset_animal",
      characterIndex: 0,
      facing: "left",
      roam: true,
      commands: [
        textAtBottom(),
        playSe(hooks.audio.seHeart),
        ...hooks.narrate("【강아지 콩이】 멍멍! 왈!\n짧은 다리로 꼬리를 세차게 흔드는 동네 마스코트 코기다!"),
        ifCond(swOff(FH_EXP_SW.dogPetted), [
          setSw(FH_EXP_SW.dogPetted, true),
          ...hooks.narrate("콩이를 쓰다듬어 주자 발치에 굴러다니던 500원 동전이 반짝 빛났다!"),
          ...gainMoney(hooks, 500, "콩이 옆에서 주운 500원"),
        ]),
      ],
    });

    // 거리 산책 회사원 (`ModernCity2[4]` · 번화가 보도를 산책!)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_downtown_walker",
      name: "퇴근길 직장인",
      hint: { x: 32, y: 12 },
      textureKey: "tex_oprn_charset_modern_city2",
      characterIndex: 4,
      facing: "down",
      roam: true,
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "퇴근길 직장인", "아, 금요일 밤 한빛 강변 불꽃축제 때문에 온 동네가 들떠 있네. 동쪽 길로 쭉 걸어가면 바로 강변공원이라 퇴근하고 보러 가기 딱 좋지."),
      ],
    });
  }

  // ── 6. 카페 '커피공방' (`fh_cafe` 16×11) ───────────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.cafe, { x: 7, y: 9 });

    // 커피공방 사장님 (도현 사촌 형 · 서준, `ModernCity4[2]`)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_cafe_owner",
      name: "사장님 형 서준",
      hint: { x: 4, y: 4 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 2,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "사장님 형 서준", "어서 와, 시우! 도현이가 요즘 네 얘기 엄청 하더라. 방과후마다 저쪽 구석 자리에서 가사 쓰면서 웃는 거 오랜만에 봐. 카운터 실습 도우면 수고비 두둑이 챙겨 줄게!"),
      ],
    });

    // 단서 6/8 + 타임캡슐 3번째 자리 단서 [2]: 카페 창가 손님 방명록 (`mc-ogv2-in-mci-cafe-table` @(2,8))
    placePropOnObject(project, map, reach, used, "fh_exp_cafe_guestbook", "창가 테이블 손님 방명록", { x: 2, y: 8 }, [
      textAtBottom(),
      setSw(FH_EXP_SW.timeCapsuleClue3, true),
      ifCond(
        swOff(FH_EXP_SW.disc6Guestbook),
        [
          ...hooks.narrate("창가 햇살 아래 놓인 손님 방명록을 펼치자 익숙한 필체 셋이 나란히 적혀 있다!"),
          ...hooks.narrate("『올가을 불꽃 대성공 기원! -유나』『유자꿀차 리필 좀요 형 -도현』『포스터 마감 살려 줘 -소라』\n【타임캡슐 암호 단서 3/4】 표지 스탬프 '2학년 축제 기념' — 본관 사물함 3번째 숫자: [ 2 ]"),
          ...recordDiscovery(hooks, FH_EXP_SW.disc6Guestbook, "커피공방 창가 방명록"),
          hooks.toastMsg("타임캡슐 암호 단서 3/4 획득!", "3번째 자리: [ 2 ] (본관 복도 사물함)", "quest"),
          ...gainItem(hooks, FH_ITEM.americano, "아이스 아메리카노", "사장님 형 방명록 기념 서비스!"),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("유나·도현·소라의 낙서가 나란히 적힌 커피공방 방명록이다.\n【메모】 타임캡슐 사물함 암호 3번째 숫자: [ 2 ]"),
      ),
    ]);
  }

  // ── 7. 우리마트 (`fh_konbini` 22×13) ───────────────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.konbini, { x: 8, y: 11 });

    // 단서 7/8: 우리마트 잡지·만화 코너 (`mc-c-magazine` @(7,3))
    placePropOnObject(project, map, reach, used, "fh_exp_mart_magazine", "우리마트 잡지 코너", { x: 7, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc7Magazine),
        [
          ...hooks.narrate("『월간 한빛 타운 — 가을 불꽃축제 특집호』를 펼치자 마트 1,500원 할인 쿠폰이 툭 떨어졌다!"),
          ...hooks.narrate("책갈피 메모: 유나=딸기 샌드위치 · 도현=따뜻한 유자꿀차 · 소라=참치마요 삼각김밥이 각자 최고의 취향 저격 간식이다!"),
          ...recordDiscovery(hooks, FH_EXP_SW.disc7Magazine, "우리마트 축제 특집호"),
          ...gainMoney(hooks, 1500, "특집호 속 마트 할인 쿠폰"),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("한빛시 가을 불꽃축제 특집호가 진열되어 있다. 올해 불꽃 발사 규모가 역대 최대라고 적혀 있다."),
      ),
    ]);

    // 음료 쇼케이스 1+1 행사 쿠폰 (`mc-in-mci-cooler` @(3,3))
    placePropOnObject(project, map, reach, used, "fh_exp_mart_cooler", "음료 냉장 쇼케이스", { x: 3, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.martCoolerCoupon),
        [
          setSw(FH_EXP_SW.martCoolerCoupon, true),
          ...hooks.narrate("음료 코너에 붙은 1+1 이벤트 엽서를 챙겨 계산대에서 바로 환급받았다!"),
          ...gainMoney(hooks, 1000, "음료 쇼케이스 1+1 행사 환급"),
        ],
        hooks.narrate("시원한 탄산음료와 따뜻한 유자꿀차 보온고가 가지런히 채워져 있다."),
      ),
    ], false);

    // 우리마트 알바 선배 수진 (`ModernCity4[1]`) — 계산대(`(12..14, 9..10)`) 바로 뒤 `(13,8)`에서 손님을 맞는다.
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_mart_clerk",
      name: "마트 알바 수진",
      hint: { x: 13, y: 8 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 1,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "마트 알바 수진", "소라 친구지? 소라가 말은 무뚝뚝해도 저녁마다 이모 일손 도와주면서 한 번도 투정 안 부려. 참치마요 하나 사다 주면 속으로 엄청 좋아할걸?"),
      ],
    });
  }

  // ── 8. 한빛 강변 불꽃공원 (`fh_riverpark` 36×24) ───────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.riverpark, { x: 18, y: 14 });

    // 단서 8/8: 강변 분수대 행운의 스파클러 묶음 (`mc-ogv2-prop-fountain-a` @(17,20))
    placePropOnObject(project, map, reach, used, "fh_exp_river_fountain", "강변 공원 분수대", { x: 17, y: 20 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc8RiverFountain),
        [
          ...hooks.narrate("강변 분수대 옆 행사 박스에서 축제 스태프가 나눠 주는 『손불꽃 스파클러』 여분 세트를 발견했다!"),
          ...recordDiscovery(hooks, FH_EXP_SW.disc8RiverFountain, "강변 분수대 스파클러"),
          ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "강변 분수대 스태프 나눔!"),
          ...hooks.addPrep(6),
        ],
        hooks.narrate("강바람에 물보라가 흩날리는 강변 분수대다. D-DAY 밤이면 이 위로 불꽃이 반사되어 장관을 이룰 것이다."),
      ),
    ]);

    // 강변 산책 어르신 (`ModernCity5[6]` · 강변 잔디를 여유롭게 산책!)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_river_elder",
      name: "강변 산책 어르신",
      hint: { x: 26, y: 18 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 6,
      facing: "up",
      roam: true,
      commands: [
        textAtBottom(),
        ifCond(
          swOff(FH_EXP_SW.riverElderMet),
          [
            setSw(FH_EXP_SW.riverElderMet, true),
            ...ambientSay(hooks, "강변 산책 어르신", "허허, 한빛고 학생들이 올해도 불꽃축제 부스를 준비하는구나. 30년째 여기서 불꽃을 보지만, 젊은 친구들 웃음소리 섞인 밤이 제일 멋지단다."),
            ...hooks.addStat("empathy", 1),
          ],
          ambientSay(hooks, "강변 산책 어르신", "좋은 사람과 함께 올려다보는 불꽃은 평생 기억에 남는 법이야. 용기 내서 마음을 전해 보거라!"),
        ),
      ],
    });

    // 살아 움직이는 강변 비단잉어 수경 연못 (`mc-ul-water-park-koi-pond` 3×2 @(28..30, 16..17)) — 먹이 던지기 미니게임!
    placePropOnObject(project, map, reach, used, "fh_exp_river_koi", "황금 비단잉어 연못", { x: 29, y: 17 }, [
      textAtBottom(),
      ...hooks.narrate("【한빛 강변 황금 비단잉어 연못】 붉고 금빛인 비단잉어들이 맑은 물결 속을 유유히 헤엄치고 있다!"),
      choices([
        {
          text: "황금 비단잉어에게 먹이 던지기 도전! (시간 소모 없음)",
          then: [
            hooks.clearBust(),
            {
              kind: "actionGauge",
              label: "황금 잉어가 수면 위로 올라오는 순간 던지자!!",
              durationMs: 1650,
              style: "gather",
              allowCancel: false,
              resultSwitchId: FH_EXP_SW.koiGaugeOk,
            } as Command,
            ifCond(
              swOn(FH_EXP_SW.koiGaugeOk),
              [
                playSe(hooks.audio.seChime),
                flash("white", 220),
                ifCond(
                  swOff(FH_EXP_SW.koiFedToday),
                  [
                    setSw(FH_EXP_SW.koiFedToday, true),
                    ...hooks.narrate("첨벙—!! 황금 비단잉어가 힘차게 뛰어올라 먹이를 받아먹으며 금빛 물보라를 일으켰다! 행운이 찾아온 기분이다!"),
                    ...gainMoney(hooks, 1000, "황금 비단잉어 행운 동전 발견!"),
                    ...hooks.addStat("empathy", 1),
                    choices([
                      { text: "한유나와의 축제 성공을 기원한다 (+3)", then: [...hooks.addAffection("yuna", 3)] },
                      { text: "서도현 선배의 공연 성공을 기원한다 (+3)", then: [...hooks.addAffection("dohyun", 3)] },
                      { text: "채소라의 작품 완성을 기원한다 (+3)", then: [...hooks.addAffection("sora", 3)] },
                    ]),
                  ],
                  hooks.narrate("첨벙—! 비단잉어들이 기분 좋게 꼬리를 흔들며 먹이를 받아먹었다. (오늘의 행운 보너스는 이미 받았다!)"),
                ),
              ],
              [
                playSe(hooks.audio.seShock),
                ...hooks.narrate("먹이가 살짝 옆으로 떨어졌다! 시간 안 깎이니 천천히 다시 던져 보자."),
              ],
            ),
          ],
        },
        { text: "헤엄치는 잉어만 구경한다", then: [] },
      ]),
    ], true);

    // 강변 불꽃 명당 안내판 (`mc-ogv2-prop-board-b-c` @(24,22)) + 타임캡슐 4번째 자리 단서 [7]
    placePropOnObject(project, map, reach, used, "fh_exp_river_board", "강변 불꽃 명당 안내판", { x: 24, y: 22 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.timeCapsuleClue4),
        [
          setSw(FH_EXP_SW.timeCapsuleClue4, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("【한빛시 가을 불꽃축제 관람 안내】\n• 발사 시각: 10월 마지막 금요일(D-DAY) 20:00 정각\n• 추천 명당: 강변 본무대 중앙 산책로 · 한빛고 옥상 난간 · 비단잉어 연못"),
          ...hooks.narrate("【타임캡슐 암호 단서 4/4】 안내판 구석 포스트잇: 'D-7 카운트다운의 마지막 숫자' — 본관 사물함 4번째 자리: [ 7 ] !"),
          hooks.toastMsg("타임캡슐 암호 단서 4/4 획득!", "4번째 자리: [ 7 ] (본관 복도 사물함)", "quest"),
        ],
        hooks.narrate("【한빛시 가을 불꽃축제 관람 안내】\n• 발사 시각: D-DAY 20:00 정각 · 본관 타임캡슐 4번째 암호 숫자: [ 7 ]"),
      ),
    ], true);
  }
}
