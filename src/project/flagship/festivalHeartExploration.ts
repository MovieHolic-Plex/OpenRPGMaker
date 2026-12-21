/**
 * 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`) 16개 맵 · 41개 전 실내 호실 탐색·수집·생활 콘텐츠 레이어.
 *
 * 야외의 모든 건물과 실내의 모든 방(교실·학생회실·기획부실·화장실·매점·실내체육관 5구역·
 * 한빛아파트 1층 로비/101호/102호 민재네·301호 한시우네 집 7실·커피공방·우리마트 매장/창고·
 * 한빛 아케이드 5구역·한빛 약국 3구역·한빛 문구화방 3구역·한빛분식 3구역·한빛역 지하철 4구역·강변공원)에
 * 장소 맥락과 100% 어울리는 기물 배치, 배경 일치 CG 연출, 미니게임, 숨은 단서, 이웃 이야기를 채운다.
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
import { choices, flash, ifCond, playSe, setSw, setVar, shake, stageAtLeast, swOff, swOn, textAtBottom } from "./cmdKit";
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
  annexMirror: "fh_sw_annex_mirror",
  clubSofaCroquis: "fh_sw_club_sofa_croquis",
  martCoolerCoupon: "fh_sw_mart_cooler_coupon",
  martBackroomStock: "fh_sw_mart_backroom_stock",
  riverElderMet: "fh_sw_river_elder_met",
  // 타임캡슐 4자리 다이얼 잠금 & 인터랙티브 프롭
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
  rooftopPin1: "fh_sw_rooftop_pin_1",
  rooftopPin2: "fh_sw_rooftop_pin_2",
  rooftopPin3: "fh_sw_rooftop_pin_3",
  rooftopPin4: "fh_sw_rooftop_pin_4",
  // 라운드 15 신규 건물·전 호실 탐색 스위치
  gymSoundChecked: "fh_sw_gym_sound_checked",
  gymHoopGaugeOk: "fh_sw_gym_hoop_gauge_ok",
  gymHoopWon: "fh_sw_gym_hoop_won",
  gymCostumeChecked: "fh_sw_gym_costume_checked",
  gymStorageCanopy: "fh_sw_gym_storage_canopy",
  aptMailboxSeen: "fh_sw_apt_mailbox_seen",
  aptNeighborSikhye: "fh_sw_apt_neighbor_sikhye",
  aptMinjaeMemo: "fh_sw_apt_minjae_memo",
  homeMomEnvelope: "fh_sw_home_mom_envelope",
  homeFridgeSnack: "fh_sw_home_fridge_snack",
  homeDeskDiary: "fh_sw_home_desk_diary",
  homeLaundryCoin: "fh_sw_home_laundry_coin",
  arcadeDanceGaugeOk: "fh_sw_arcade_dance_gauge_ok",
  arcadeDanceWon: "fh_sw_arcade_dance_won",
  arcadeKaraokeSung: "fh_sw_arcade_karaoke_sung",
  arcadeMangaRead: "fh_sw_arcade_manga_read",
  pharmFirstAidKit: "fh_sw_pharm_first_aid_kit",
  pharmBandAid: "fh_sw_pharm_band_aid",
  statSoraPalette: "fh_sw_stat_sora_palette",
  statFoamBoard: "fh_sw_stat_foam_board",
  bunsikWallNote: "fh_sw_bunsik_wall_note",
  bunsikOdenTreat: "fh_sw_bunsik_oden_treat",
  stationLockerCoin: "fh_sw_station_locker_coin",
  stationTrainSchedule: "fh_sw_station_train_schedule",
  stationPlatformMemory: "fh_sw_station_platform_memory",
  aptRecycleHelped: "fh_sw_apt_recycle_helped",
  aptPlaygroundSwing: "fh_sw_apt_playground_swing",
  guardParcelLog: "fh_sw_guard_parcel_log",
  homeVerandaView: "fh_sw_home_veranda_view",
  dohyunStudioDemo: "fh_sw_dohyun_studio_demo",
  yunaRoomBinder: "fh_sw_yuna_room_binder",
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
  readonly advanceOneSlot: () => Command[];
  readonly clubroomPosterChanges: readonly TileChangeSpec[];
}

const FIXED_MOVEMENT: EventPageMovement = { type: "fixed", speed: 3, frequency: 3 };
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
    { kind: "changeFace", resourceId: "", presentation: "bust", position: "left", flipHorizontally: false } as Command,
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
    hooks.toastMsg(`추억 단서 발견! · ${label}`, "한빛역 지하철 대합실 '이 기자'에게 보여 주면 보상!", "unlock"),
  ];
}

function placePropOnObject(
  project: Project,
  map: GameMap,
  reach: ReadonlySet<number>,
  used: Set<string>,
  id: string,
  name: string,
  objectHint: GridPoint,
  commands: Command[],
  _sparkle = false,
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
        commands,
      },
    ],
  };
  map.events.push(ev);
}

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
    [FH_EXP_SW.annexMirror, "별관 세면대 거울 교복 매무새 정돈"],
    [FH_EXP_SW.clubSofaCroquis, "기획부실 소라 미완성 크로키 발견"],
    [FH_EXP_SW.martCoolerCoupon, "우리마트 음료 코너 1+1 쿠폰"],
    [FH_EXP_SW.martBackroomStock, "우리마트 후방 창고 스파클러 박스 정리"],
    [FH_EXP_SW.riverElderMet, "강변 산책 어르신 첫 대화"],
    [FH_EXP_SW.timeCapsuleClue1, "타임캡슐 암호 단서 1번째 자리 [1]"],
    [FH_EXP_SW.timeCapsuleClue2, "타임캡슐 암호 단서 2번째 자리 [0]"],
    [FH_EXP_SW.timeCapsuleClue3, "타임캡슐 암호 단서 3번째 자리 [2]"],
    [FH_EXP_SW.timeCapsuleClue4, "타임캡슐 암호 단서 4번째 자리 [7]"],
    [FH_EXP_SW.timeCapsuleLockTry, "타임캡슐 4자리 다이얼 잠금 해제 시도"],
    [FH_EXP_SW.timeCapsuleOpened, "한빛고 2019 비밀 타임캡슐 사물함 개방"],
    [FH_EXP_SW.clawGaugeOk, "오락실 인형 뽑기 크레인 타이밍 성공"],
    [FH_EXP_SW.clawWonFirst, "오락실 인형 뽑기 첫 성공 보너스"],
    [FH_EXP_SW.gachaBoostOk, "4열 캡슐 뽑기 황금 레버 타이밍 성공"],
    [FH_EXP_SW.parcelPickedUp, "한빛아파트 1층 무인 택배함 축제 소품 수령"],
    [FH_EXP_SW.campusFountainToday, "교정 중앙 분수대 일일 행운 확인"],
    [FH_EXP_SW.campusLotusSeen, "교정 생태 수련연못 영감 발견"],
    [FH_EXP_SW.vendingBonusToday, "별관 자판기 오늘의 보너스 캔 당첨"],
    [FH_EXP_SW.koiGaugeOk, "강변 비단잉어 연못 먹이 던지기 성공"],
    [FH_EXP_SW.koiFedToday, "강변 비단잉어 오늘의 행운 축복 수령"],
    [FH_EXP_SW.rooftopPanoramaDone, "옥상 한빛시 4곳 파노라마 탐색 완료"],
    [FH_EXP_SW.rooftopPanoramaReward, "옥상 파노라마 탐색 첫 보상 수령"],
    [FH_EXP_SW.rooftopPin1, "옥상 파노라마 핀 1 · 한빛고 교정 아치·체육관"],
    [FH_EXP_SW.rooftopPin2, "옥상 파노라마 핀 2 · 번화가·한빛아파트"],
    [FH_EXP_SW.rooftopPin3, "옥상 파노라마 핀 3 · 커피공방 지붕"],
    [FH_EXP_SW.rooftopPin4, "옥상 파노라마 핀 4 · 강변 불꽃 발사대"],
    [FH_EXP_SW.gymSoundChecked, "실내체육관 축제 스페어 음향 점검 완료"],
    [FH_EXP_SW.gymHoopGaugeOk, "실내체육관 농구 자유투 타이밍 판정"],
    [FH_EXP_SW.gymHoopWon, "실내체육관 농구 자유투 첫 성공"],
    [FH_EXP_SW.gymCostumeChecked, "실내체육관 공연팀 분장 대기실 점검"],
    [FH_EXP_SW.gymStorageCanopy, "실내체육관 창고 축제 캐노피 천막 확인"],
    [FH_EXP_SW.aptMailboxSeen, "한빛아파트 101동 세대별 우편함 확인"],
    [FH_EXP_SW.aptNeighborSikhye, "한빛아파트 101호 부녀회 응원 용돈"],
    [FH_EXP_SW.aptMinjaeMemo, "한빛아파트 102호 강민재네 작전 메모 발견"],
    [FH_EXP_SW.homeMomEnvelope, "301호 시우네 거실 어머니 응원 손편지"],
    [FH_EXP_SW.homeFridgeSnack, "301호 시우네 냉장고 간식 획득"],
    [FH_EXP_SW.homeDeskDiary, "301호 시우의 방 책상 일기·체크리스트 점검"],
    [FH_EXP_SW.homeLaundryCoin, "301호 시우네 세탁실 주머니 동전 발견"],
    [FH_EXP_SW.arcadeDanceGaugeOk, "오락실 댄스 리듬 스테이지 판정"],
    [FH_EXP_SW.arcadeDanceWon, "오락실 댄스 리듬 스테이지 첫 클리어"],
    [FH_EXP_SW.arcadeKaraokeSung, "코인노래방 앙코르 곡 보컬 연습"],
    [FH_EXP_SW.arcadeMangaRead, "만화카페 고백 명장면 연구 완료"],
    [FH_EXP_SW.pharmFirstAidKit, "한빛약국 축제 부스 비상 구급함 후원"],
    [FH_EXP_SW.pharmBandAid, "한빛약국 목공용 밴드 챙기기"],
    [FH_EXP_SW.statSoraPalette, "한빛문구화방 소라의 수채화 색상표 발견"],
    [FH_EXP_SW.statFoamBoard, "한빛문구화방 축제 안내판 우드락 지원"],
    [FH_EXP_SW.bunsikWallNote, "한빛분식 포스트잇 응원 벽 확인"],
    [FH_EXP_SW.bunsikOdenTreat, "한빛분식 이모 어묵 서비스"],
    [FH_EXP_SW.stationLockerCoin, "한빛역 코인락커 행운 발견"],
    [FH_EXP_SW.stationTrainSchedule, "한빛역 역무실 불꽃축제 임시열차 확인"],
    [FH_EXP_SW.stationPlatformMemory, "한빛역 승강장 전학 첫날 회상"],
    [FH_EXP_SW.aptRecycleHelped, "한빛 그린빌 아파트 분리수거 정리"],
    [FH_EXP_SW.aptPlaygroundSwing, "한빛 그린빌 단지 놀이터 그네 휴식"],
    [FH_EXP_SW.guardParcelLog, "한빛아파트 관리사무소 상황판 확인"],
    [FH_EXP_SW.homeVerandaView, "301호 남향 통베란다 단지 가을 조망"],
    [FH_EXP_SW.dohyunStudioDemo, "102동 402호 서도현 홈스튜디오 악보 발견"],
    [FH_EXP_SW.yunaRoomBinder, "201동 504호 한유나 방 D-DAY 바인더 발견"],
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
  for (const e of map.events) {
    if (e.id.includes("_tr_") || e.id.includes("_enter_") || e.id.includes("_exit_")) {
      used.add(`${e.x},${e.y - 1}`);
      used.add(`${e.x},${e.y + 1}`);
      used.add(`${e.x - 1},${e.y}`);
      used.add(`${e.x + 1},${e.y}`);
    }
  }
  return { map, reach, used };
}

export function installFestivalHeartExploration(project: Project, hooks: ExplorationHooks): void {
  // ── 1. 한빛고 본관 (`fh_classroom` 30×17: 교실 · 복도 · 학생회실) ─────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.classroom, { x: 14, y: 15 });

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
        hooks.narrate("햇살이 비치는 본관 신발장이다. 아까 발견한 익명 응원 쪽지를 주머니에 고이 넣어 두었다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_water_fountain", "복도 식수대", { x: 1, y: 13 }, [
      textAtBottom(),
      playSe(hooks.audio.seChime),
      ...hooks.narrate("시원한 물을 한 모금 마시니 축제 준비로 뻐근하던 머리가 상쾌하게 맑아졌다!"),
    ], false);

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_council_senior",
      name: "학생회 서기 지은",
      hint: { x: 18, y: 7 },
      textureKey: "tex_oprn_charset_modern_city1",
      characterIndex: 6,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "학생회 서기 지은", "어, 2학년 3반 전학생 시우 맞지? 옥상은 이 복도 동쪽 끝 계단으로 올라가고, 체육관이랑 한빛역 지하철·한빛아파트까지 동네 건물들은 전부 다 들어가 볼 수 있어!"),
        choices([
          {
            text: "작년 축제 때 무슨 일이 있었어요?",
            then: [
              ...ambientSay(hooks, "학생회 서기 지은", "작년엔 유나가 남한테 부탁하는 걸 미안해해서 밤새 혼자 발주표 붙잡고 있다가 조명 업체를 놓쳤거든. 올해는 네가 옆에 있어서 유나 표정이 완전히 밝아졌어!"),
            ],
          },
          {
            text: "추억 단서는 누구에게 보여 주면 되나요?",
            then: [
              ...ambientSay(hooks, "학생회 서기 지은", "번화가 남쪽 한빛역 지하철 1번 출구 계단으로 내려가면 대합실에 지역지 '이 기자'님이 나와 계셔! '추억 단서 8개'를 모아 보여 드리면 푸짐한 취재 사례금을 주신대!"),
            ],
          },
          { text: "알려 주셔서 감사해요!", then: [] },
        ]),
      ],
    });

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
          ...hooks.narrate("윙— 탁탁탁! 축제 부스 안내 전단지 100장과 컬러 포스터를 깔끔하게 출력해 별관 기획부실 코르크 게시판에도 붙여 두었다!"),
          hooks.toastMsg("축제 포스터 100장 출력 & 게시!", "별관 부실 벽면이 축제 포스터로 채워졌다!", "unlock"),
          ...hooks.addStat("sense", 1),
          ...hooks.addPrep(5),
        ],
        hooks.narrate("종이 가득 채워진 복사기다. 아까 뽑아 둔 축제 전단지 100장이 가지런히 쌓여 있다."),
      ),
    ]);

    // 본관 복도 『한빛고 2019 비밀 타임캡슐 사물함』 — D-DAY 스포일러 CG 대신 복도 사물함 전용 `timecapsule2019` CG 연출!
    placeInteractiveProp(map, used, {
      id: "fh_iprop_secret_locker",
      name: "비밀 타임캡슐 사물함",
      propId: "modern-lockers",
      at: { x: 25, y: 13 },
      footprint: { width: 2, height: 2 },
      openedSwitchId: FH_EXP_SW.timeCapsuleOpened,
      commands: [
        textAtBottom(),
        ...hooks.narrate("【한빛고 2019 비밀 타임캡슐 사물함】\n4자리 숫자 다이얼 자물쇠가 걸려 있다. 학교와 동네 4곳의 메모를 모으면 암호를 알 수 있다!"),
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
                  ...hooks.showGalleryCg(FH_CG_IDS.timecapsule2019),
                  ...hooks.narrate("철컥—!! 묵직한 황동 4자리 자물쇠가 풀리며 햇살 비치는 복도 사물함 문이 활짝 열렸다!!"),
                  ...hooks.narrate("틴케이스 안에는 2019년 축제 선배들이 찍은 스파클러 폴라로이드 사진과 리본 편지, 미사용 축제 지원금 3,000원, 손불꽃 스파클러 세트가 고스란히 들어 있었다!\n『우리의 가을을 다음 준비위원들에게 물려줍니다 — 2019 축제위원 일동』"),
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
        ...hooks.showGalleryCg(FH_CG_IDS.timecapsule2019),
        ...hooks.narrate("활짝 열린 2019 비밀 타임캡슐 사물함이다. 선배들이 남긴 스파클러 폴라로이드 사진과 편지가 따스한 가을 햇살을 머금고 있다."),
        ...hooks.hideGalleryCg(),
      ],
    });
  }

  // ── 2. 한빛고 별관 (`fh_clubroom` 32×15: 기획부실 · 화장실 · 급식실매점 · 복도) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.clubroom, { x: 17, y: 13 });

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
            ...ambientSay(hooks, "별관 매점 이모", "어이구, 2학년 3반 전학생 왔구나! 이모가 내는 한빛고 상식 퀴즈 맞히면 특별 간식 하나 공짜로 챙겨 줄게!"),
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
                then: [...ambientSay(hooks, "별관 매점 이모", "하하, 그건 노래 부르기 전에 먹으면 큰일 나지~ 따뜻한 과일차를 떠올려 봐!")],
              },
              {
                text: "탄산 에너지 드링크",
                then: [...ambientSay(hooks, "별관 매점 이모", "아깝다! 도현이는 목 상한다고 탄산은 피하더라구. 다시 도전해 봐!")],
              },
            ]),
          ],
          ambientSay(hooks, "별관 매점 이모", "매점 안쪽 냉장고 옆에 음료 자판기도 새로 들여놨으니 갈증 나면 언제든 뽑아 마셔~"),
        ),
      ],
    });

    // 별관 화장실(`toilet` 9..12, 1..8) 세면대 거울 — 모든 호실 100% 상호작용!
    placePropOnObject(project, map, reach, used, "fh_exp_annex_mirror", "별관 세면대 거울", { x: 10, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.annexMirror),
        [
          setSw(FH_EXP_SW.annexMirror, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("세면대 거울을 보며 삐뚤어진 넥타이와 바람에 헝클어진 앞머리를 단정하게 정돈했다! 기분까지 산뜻해진다."),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("반짝반짝 닦여 있는 별관 화장실 세면대 거울이다. 오늘 교복 핏이 꽤 괜찮다!"),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_annex_trophy", "밴드부 우승 트로피", { x: 29, y: 12 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.annexTrophy),
        [
          setSw(FH_EXP_SW.annexTrophy, true),
          ...hooks.narrate("『제14회 청소년 록 페스티벌 최우수 기타상 — 한빛고 서도현』\n반짝이는 트로피 뒤에 끼워진 공연 티켓에서 도현 선배의 열정이 전해진다."),
          ...hooks.addStat("courage", 1),
        ],
        hooks.narrate("한빛고 밴드부의 빛나는 우승 트로피가 별관 복도 진열장 안에 놓여 있다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_club_sofa", "부실 소파 위 스케치 노트", { x: 1, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.clubSofaCroquis),
        [
          setSw(FH_EXP_SW.clubSofaCroquis, true),
          ...hooks.narrate("파란 부실 소파 옆에 채소라가 그린 축제 포스터 배색 테스트 종이가 놓여 있다. 구석에 조그맣게 '강변 불꽃은 남색+주황빛'이라고 적혀 있다."),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("기획부원들이 쉬어 가는 푹신한 파란 2인용 소파다. 햇살이 따뜻하게 들어온다."),
      ),
    ], false);

    // 야외 벽돌 마당에 뜬금없이 서 있던 학교 음료 자판기를 별관 매점 안쪽 북벽 냉장고 옆(`(27,3)`, footprint 2×2)으로 정위치 배치!
    placeInteractiveProp(map, used, {
      id: "fh_iprop_campus_vending",
      name: "별관 매점 음료 자판기",
      propId: "modern-vending",
      at: { x: 27, y: 3 },
      footprint: { width: 2, height: 2 },
      commands: [
        textAtBottom(),
        ...hooks.narrate("【별관 매점 앞 행운의 음료 자판기】 500원으로 따뜻한 유자꿀차나 아이스 아메리카노를 바로 뽑을 수 있다!"),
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
                  ...gainItem(hooks, FH_ITEM.guitarPick, "따뜻한 유자꿀차", "별관 자판기에서 방금 뽑은 음료!"),
                  ifCond(swOff(FH_EXP_SW.vendingBonusToday), [
                    setSw(FH_EXP_SW.vendingBonusToday, true),
                    flash("white", 180),
                    playSe(hooks.audio.seChime),
                    ...hooks.narrate("띠리링—!! 「777 당첨! 500원 행운 페이백!」 반환구에서 동전이 쏟아졌다!!"),
                    ...gainMoney(hooks, 500, "자판기 777 당첨 페이백!"),
                  ]),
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
                  ...gainItem(hooks, FH_ITEM.americano, "아이스 아메리카노", "별관 자판기에서 방금 뽑은 커피!"),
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

  // ── 3. 한빛고 실내체육관 (`fh_gym` 46×34: 로비 · 농구코트 · 남·여 라커룸 · 기구창고 5실 전부!) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.gym, { x: 29, y: 31 });

    // (1) 체육관 로비 (`gym-lobby` 23..35, 23..32): 우승 트로피 진열장
    placePropOnObject(project, map, reach, used, "fh_exp_gym_trophy", "체육관 우승 트로피 진열장", { x: 24, y: 25 }, [
      textAtBottom(),
      ...hooks.narrate("【한빛고 체육관 명예의 전당】\n도내 고교 농구대회 준우승 트로피와 역대 한빛고 가을 체육제·축제 기념 페넌트가 진열되어 있다!"),
    ]);

    // (2) 농구 코트 본부석 (`gym-court` 중앙 21..24, 18): 축제 대형 PA 스피커 점검 + 신규 `gymStageCheck` CG!
    placePropOnObject(project, map, reach, used, "fh_exp_gym_pa_desk", "축제 예비 음향·스피커 콘솔", { x: 22, y: 18 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.gymSoundChecked),
        [
          setSw(FH_EXP_SW.gymSoundChecked, true),
          playSe(hooks.audio.seChime),
          flash("white", 220),
          ...hooks.showGalleryCg(FH_CG_IDS.gymStageCheck),
          ...hooks.narrate("실내체육관 코트 한쪽에 쌓여 있던 축제 본무대용 대형 PA 스피커와 예비 마이크 케이블을 민재와 함께 꼼꼼히 테스트했다!"),
          ...hooks.narrate("강민재: \"오케이, 출력 빵빵하다! 도현이 형 강변 앙코르 무대에 이 스페어 우퍼 가져가면 사운드 찢어 놓겠는데?!\""),
          ...hooks.hideGalleryCg(),
          ...hooks.addPrep(10),
          ...hooks.addAffection("dohyun", 4),
          ...hooks.addStat("sense", 1),
          hooks.toastMsg("체육관 예비 음향 장비 점검 완료!", "축제 준비도 +10% · 서도현 호감도 +4", "unlock"),
        ],
        [
          ...hooks.showGalleryCg(FH_CG_IDS.gymStageCheck),
          ...hooks.narrate("점검을 마친 축제 예비 PA 스피커와 조명 케이스가 언제든 강변공원으로 옮길 수 있게 세팅되어 있다."),
          ...hooks.hideGalleryCg(),
        ],
      ),
    ]);

    // (3) 농구 코트 주장 태호 NPC — 자유투 클러치 슛 미니게임(`actionGauge`)!
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_basketball_capt",
      name: "농구부 주장 태호",
      hint: { x: 10, y: 12 },
      textureKey: "tex_oprn_charset_modern_city1",
      characterIndex: 2,
      facing: "left",
      sparkle: true,
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "농구부 주장 태호", "오, 2학년 3반 축제 준비위원! 실내체육관 코트 밟은 김에 3점 클러치 슛 한 번 던져 볼래? 깔끔하게 림 통과시키면 우리 농구부가 부스 천막 나르는 거 도와줄게!"),
        choices([
          {
            text: "좋아, 3점 클러치 슛 도전! (시간 소모 없음)",
            then: [
              hooks.clearBust(),
              {
                kind: "actionGauge",
                label: "점프 정점에서 손목 스냅 릴리즈!!",
                durationMs: 1550,
                style: "cast",
                allowCancel: false,
                resultSwitchId: FH_EXP_SW.gymHoopGaugeOk,
              } as Command,
              ifCond(
                swOn(FH_EXP_SW.gymHoopGaugeOk),
                [
                  playSe(hooks.audio.seChime),
                  flash("white", 200),
                  ifCond(
                    swOff(FH_EXP_SW.gymHoopWon),
                    [
                      setSw(FH_EXP_SW.gymHoopWon, true),
                      ...ambientSay(hooks, "농구부 주장 태호", "찰싹—!! 클린 샷!! 폼 완전 예술인데?! 약속대로 농구부 애들이 금요일 강변 천막 설치 도와줄게! 시원한 이온음료 값도 받아 가!"),
                      ...hooks.addStat("courage", 1),
                      ...hooks.addPrep(7),
                      ...gainMoney(hooks, 1500, "농구부 3점슛 내기 승리!"),
                    ],
                    ambientSay(hooks, "농구부 주장 태호", "또 그물만 흔들었어! 손끝 감각 진짜 최고다!"),
                  ),
                ],
                [
                  playSe(hooks.audio.seShock),
                  ...ambientSay(hooks, "농구부 주장 태호", "아깝다, 림 맞고 튀었네! 언제든 다시 던져 봐!"),
                ],
              ),
            ],
          },
          { text: "다음에 던져 볼게!", then: [] },
        ]),
      ],
    });

    // (4) 남자 라커룸 (`gym-locker-m` 1..10, 23..32): 전자 체중계·작전 보드
    placePropOnObject(project, map, reach, used, "fh_exp_gym_locker_m", "남자 라커룸 체중계", { x: 8, y: 31 }, [
      textAtBottom(),
      playSe(hooks.audio.seChime),
      ...hooks.narrate("체육관 라커룸 정밀 체중계 위에 올라서 봤다. 일주일 내내 학교와 동네를 뛰어다닌 덕분에 체력이 한층 탄탄해진 느낌이다!"),
    ], false);

    // (5) 여자·공연팀 분장 대기 라커룸 (`gym-locker-w` 12..21, 23..32): 축제 무대 의상 행거
    placePropOnObject(project, map, reach, used, "fh_exp_gym_locker_w", "축제 공연팀 대기 라커", { x: 18, y: 25 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.gymCostumeChecked),
        [
          setSw(FH_EXP_SW.gymCostumeChecked, true),
          ...hooks.narrate("축제 당일 댄스부와 밴드부가 대기실로 쓸 라커룸이다. 이름표가 떨어진 행거 라벨을 깔끔하게 다시 붙여 두었다!"),
          ...hooks.addStat("empathy", 1),
          ...hooks.addPrep(5),
        ],
        hooks.narrate("축제 공연팀 이름표가 반듯하게 정리된 대기 라커룸이다."),
      ),
    ]);

    // (6) 기구 창고 (`gym-storage` 37..44, 23..30): 접이식 부스 캐노피 천막
    placePropOnObject(project, map, reach, used, "fh_exp_gym_storage", "축제 부스용 캐노피 천막 선반", { x: 38, y: 25 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.gymStorageCanopy),
        [
          setSw(FH_EXP_SW.gymStorageCanopy, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("체육관 기구 창고 안쪽 선반에서 학생 부스용 접이식 천막 4동과 모래주머니 세트가 멀쩡히 보관된 걸 확인해 유나에게 사진으로 공유했다!"),
          ...hooks.addPrep(6),
          ...hooks.addAffection("yuna", 3),
          hooks.toastMsg("창고 부스 천막 수량 확인 완료!", "축제 준비도 +6% · 한유나 호감도 +3", "unlock"),
        ],
        hooks.narrate("체육 매트와 축제 부스용 접이식 캐노피 천막이 가지런히 보관된 기구 창고다."),
      ),
    ]);
  }

  // ── 4. 한빛고 교정 광장 (`fh_campus_plaza` 48×36) ──────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.campusPlaza, { x: 13, y: 26 });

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
        hooks.narrate("가을 햇살을 머금은 한빛고 교훈석이다. 황금빛 은행나무 가로수길과 잘 어우러진다."),
      ),
    ]);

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
        ...ambientSay(hooks, "축구부 재훈", "오, 2학년 3반 전학생! 나랑 승부차기 한 판 차고 갈래? 저 위 실내체육관 문도 활짝 열려 있으니까 농구부 애들도 보러 가 봐!"),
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
                      ...ambientSay(hooks, "축구부 재훈", "와아아—!! 구석에 완벽하게 꽂혔어!! 약속대로 축구부 단톡방에 축제 부스 홍보 쫙 올릴게!"),
                      ...hooks.addStat("courage", 1),
                      ...hooks.addPrep(8),
                      ...gainMoney(hooks, 1500, "축구부 승부차기 승리 내기"),
                    ],
                    ambientSay(hooks, "축구부 재훈", "나이스 골!! 진짜 킥 감각 죽이는데?"),
                  ),
                ],
                [
                  playSe(hooks.audio.seShock),
                  shake(180),
                  ...ambientSay(hooks, "축구부 재훈", "아깝다, 살짝 빗나갔어! 시간 안 깎이니까 다시 차 봐!"),
                ],
              ),
            ],
          },
          { text: "다음에 차 볼게!", then: [] },
        ]),
      ],
    });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_campus_cat",
      name: "고양이 치즈",
      hint: { x: 7, y: 22 },
      textureKey: "tex_easyrpg_charset_animal",
      characterIndex: 1,
      facing: "down",
      sparkle: true,
      roam: true,
      commands: [
        textAtBottom(),
        playSe(hooks.audio.seHeart),
        ...hooks.narrate("【고양이 치즈】 야옹~♪\n은행나무 가로수 벤치 아래서 햇볕을 쬐고 있는 한빛고 명물 삼색 고양이다."),
        choices([
          {
            text: "턱 밑을 살살 쓰다듬어 준다",
            then: [
              ...hooks.narrate("【고양이 치즈】 그르릉… 치즈가 기분 좋게 눈을 감고 손등에 머리를 비볐다!"),
              ifCond(swOff(FH_EXP_SW.catPetted), [setSw(FH_EXP_SW.catPetted, true), ...hooks.addStat("empathy", 1)]),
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
                  ...hooks.narrate("【고양이 치즈】 냐아앙!! 치즈가 맛있게 먹더니 화단 구석에서 반짝이는 물건을 물어왔다!"),
                  ifCond(
                    swOff(FH_EXP_SW.catGifted),
                    [
                      setSw(FH_EXP_SW.catGifted, true),
                      ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "고양이 치즈의 보답!"),
                      ...gainMoney(hooks, 1000, "화단에서 치즈가 물어온 동전"),
                    ],
                    gainMoney(hooks, 500, "치즈가 물어온 500원 동전"),
                  ),
                ],
                else: hooks.narrate("가방에 『참치마요 삼각김밥』이 없다. 번화가 '우리마트'나 '한빛분식'에서 사 올 수 있다!"),
              } as Command,
            ],
          },
          { text: "인사하고 지나간다", then: [] },
        ]),
      ],
    });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_guard",
      name: "교문 경비 아저씨",
      hint: { x: 18, y: 28 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 3,
      facing: "left",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "교문 경비 아저씨", "본관·별관·실내체육관 문 전부 열어 뒀고, 정문 건너 번화가로 나가면 너희 사는 한빛아파트 101동부터 오락실·약국·문구점·분식집·지하철역까지 다 이어진단다!"),
      ],
    });

    placePropOnObject(project, map, reach, used, "fh_exp_campus_fountain", "교정 중앙 분수대", { x: 21, y: 19 }, [
      textAtBottom(),
      playSe(hooks.audio.seChime),
      ifCond(
        swOff(FH_EXP_SW.campusFountainToday),
        [
          setSw(FH_EXP_SW.campusFountainToday, true),
          ...hooks.narrate("시원하게 솟아오르는 교정 분수대 돌턱 틈에서 반짝이는 행운의 500원 동전을 주웠다!"),
          ...gainMoney(hooks, 500, "교정 분수대 돌턱의 행운 동전"),
          ...hooks.addStat("empathy", 1),
        ],
        hooks.narrate("가을 햇살을 받아 찰랑이는 한빛고 중앙 분수대다."),
      ),
    ]);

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
          hooks.toastMsg("수련연못 스케치 영감 공유!", "센스 +1 · 채소라 호감도 +3", "unlock"),
        ],
        hooks.narrate("수련 잎 사이로 잔잔한 물결이 번지는 한빛고 서쪽 생태 연못이다."),
      ),
    ]);
  }

  // ── 5. 한빛고 옥상 (`fh_rooftop` 28×20) ────────────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.rooftop, { x: 14, y: 12 });

    placePropOnObject(project, map, reach, used, "fh_exp_rooftop_tank", "옥상 물탱크 뒤편", { x: 5, y: 6 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc4Pick),
        [
          ...hooks.narrate("물탱크 그늘 아래 낡은 틴케이스가 놓여 있다. 열어 보니 닳아 버린 붉은 기타 피크와 악보 초안, 카페 쿠폰이 들어 있다!"),
          ...hooks.narrate("『강변 불꽃 아래서 부를 마지막 앙코르 — 포기하기 전에 한 번만 더 쳐 보자. S.D.H』"),
          ...recordDiscovery(hooks, FH_EXP_SW.disc4Pick, "물탱크 뒤 도현의 기타 피크"),
          ...hooks.addStat("courage", 1),
          ...hooks.addAffection("dohyun", 5),
          ...gainMoney(hooks, 1500, "틴케이스 속 카페 음료 쿠폰 환급"),
        ],
        hooks.narrate("시원한 바람이 스치는 옥상 물탱크 뒤편이다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_rooftop_bench", "낙서 가득한 옥상 벤치", { x: 5, y: 11 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.timeCapsuleClue2),
        [
          setSw(FH_EXP_SW.timeCapsuleClue2, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("벤치 나무판에 졸업생들의 낙서가 가득하다.\n【타임캡슐 암호 단서 2/4】 본관 비밀 사물함 2번째 자리는 [ 0 ] !"),
          hooks.toastMsg("타임캡슐 암호 단서 2/4 획득!", "2번째 자리: [ 0 ] (본관 복도 사물함)", "quest"),
        ],
        hooks.narrate("졸업생들의 추억이 새겨진 옥상 벤치다.\n【메모】 타임캡슐 사물함 암호 2번째 숫자: [ 0 ]"),
      ),
    ]);
  }

  // ── 6. 한빛역 앞 번화가 (`fh_downtown` 48×36) ──────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.downtown, { x: 20, y: 18 });

    placePropOnObject(project, map, reach, used, "fh_exp_dt_fountain", "번화가 소원의 분수", { x: 9, y: 29 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc5Fountain),
        [
          ...hooks.narrate("물보라가 12프레임으로 살아 숨 쉬는 번화가 광장 분수대다! 벤치 옆 틈새에서 떨어져 있던 1,000원 지폐와 '소원의 분수' 안내 문구를 발견했다."),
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
                  hooks.narrate("동전이 모자란다!"),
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
                  hooks.narrate("동전이 모자란다!"),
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
                  hooks.narrate("동전이 모자란다!"),
                ),
              ],
            },
            { text: "그냥 물보라만 구경한다", then: [] },
          ]),
        ],
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_dt_gacha", "행운의 500원 캡슐 뽑기", { x: 18, y: 22 }, [
      textAtBottom(),
      ...hooks.narrate("【아케이드 앞 명물 · 행운의 500원 캡슐 뽑기!】\n500원으로 인기 간식 교환권 캡슐을 뽑거나 황금 레버 스냅 타이밍에 도전할 수 있다! (더 큰 인형뽑기 크레인은 바로 위 '한빛 아케이드' 실내에 있다!)"),
      choices([
        {
          text: "500원 · 황금 레버 타이밍 도전! (성공 시 딸기 산도 + 500원 페이백!)",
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
                    ...hooks.narrate("찰칵— 완벽한 손맛!! 황금 캡슐과 500원 페이백이 동시에 떨어졌다!!"),
                    ...gainItem(hooks, FH_ITEM.strawberrySando, "딸기 생크림 샌드위치", "황금 레버 대성공!"),
                    ...gainMoney(hooks, 500, "황금 레버 페이백 보너스!"),
                  ],
                  [
                    playSe(hooks.audio.seItem),
                    ...hooks.narrate("기본 캡슐에서 『아이스 아메리카노』 교환권이 나왔다!"),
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

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_gacha_kid",
      name: "뽑기 소년 민수",
      hint: { x: 16, y: 23 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 0,
      facing: "right",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "뽑기 소년 민수", "형! 바로 위 '한빛 아케이드' 안에 들어가면 진짜 대형 인형뽑기 크레인이랑 댄스 리듬게임, 코인노래방까지 다 있어!!"),
      ],
    });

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
        ...hooks.narrate("【강아지 콩이】 멍멍! 왈!\n짧은 다리로 꼬리를 세차게 흔드는 한빛아파트 마스코트 코기다!"),
        ifCond(swOff(FH_EXP_SW.dogPetted), [
          setSw(FH_EXP_SW.dogPetted, true),
          ...hooks.narrate("콩이를 쓰다듬어 주자 발치에 굴러다니던 500원 동전이 반짝 빛났다!"),
          ...gainMoney(hooks, 500, "콩이 옆에서 주운 500원"),
        ]),
      ],
    });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_downtown_walker",
      name: "한빛아파트 주민",
      hint: { x: 38, y: 14 },
      textureKey: "tex_oprn_charset_modern_city2",
      characterIndex: 4,
      facing: "down",
      roam: true,
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "한빛아파트 주민", "북동쪽이 우리 한빛아파트 101동이고, 옆에 한빛약국, 남쪽엔 문구·화방이랑 떡볶이 맛있는 한빛분식이 나란히 있어서 살기 참 좋지. 남서쪽 계단으로 내려가면 바로 한빛역 지하철 대합실이야!"),
      ],
    });
  }

  // ── 7. 『한빛 그린빌 아파트 단지』 야외 단지 & 관리사무소 & 3개 동(101·102·201동) 전 세대 100% 탐색! ──
  // 7-A. 야외 아파트 단지 (`fh_apt_complex` 42×34: 101동 · 102동 · 201동 · 관리사무소 · 경비초소 · 놀이터 · 분리수거장 · 택배탑차)
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.aptComplex, { x: 17, y: 31 });

    placePropOnObject(project, map, reach, used, "fh_exp_cplx_guardbooth", "정문 경비초소 안내창", { x: 14, y: 29 }, [
      textAtBottom(),
      ...hooks.narrate("【한빛 그린빌 아파트 정문 초소】\n• **101동(북서)**: 102호 강민재네 · **301호 한시우네(우리 집)**\n• **102동(북동)**: 402호 서도현네\n• **201동(동쪽 타워)**: 504호 한유나네\n• **관리사무소(남서)**: CCTV 상황실 & 보관 택배/분실물 센터"),
    ], false);

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_cplx_courier",
      name: "택배 기사님",
      hint: { x: 12, y: 17 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 4,
      facing: "left",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "택배 기사님", "101동 301호 학생이지? 한빛고 축제 용품이라고 적힌 상자는 방금 101동 1층 로비 무인 택배함에 안전하게 넣어 뒀어! 수령 번호 누르고 찾아가렴!"),
      ],
    });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_cplx_kid",
      name: "단지 초등학생 지훈",
      hint: { x: 20, y: 19 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 0,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "단지 초등학생 지훈", "형도 한빛고 형이지?! 금요일 저녁에 엄마랑 강변 불꽃축제 놀러 갈 거야! 201동 유나 누나랑 도현이 형 밴드 공연 꼭 보러 갈게요!"),
      ],
    });

    placePropOnObject(project, map, reach, used, "fh_exp_cplx_swing", "단지 놀이터 2인용 그네", { x: 24, y: 18 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.aptPlaygroundSwing),
        [
          setSw(FH_EXP_SW.aptPlaygroundSwing, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("단지 중앙 어린이 놀이터의 2인용 그네에 잠깐 앉아 발을 굴렀다. 삐걱— 가을 바람과 함께 아파트 단지 은행잎이 노랗게 흩날려 마음이 차분해진다."),
          ...hooks.addStat("courage", 1),
          hooks.toastMsg("단지 놀이터에서 한숨 돌리기!", "용기 +1", "unlock"),
        ],
        hooks.narrate("푹신한 청록색 고무매트 위에 미끄럼틀과 2인용 그네, 시소가 놓인 정겨운 아파트 단지 중앙 놀이터다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_cplx_recycle", "단지 재활용 분리수거장", { x: 32, y: 21 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.aptRecycleHelped),
        [
          setSw(FH_EXP_SW.aptRecycleHelped, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("분리수거대 옆에 흩어진 골판지 상자들을 축제 부스 간판 제작용으로 깔끔하게 묶어 정리했더니, 지나가던 경비 아저씨가 고맙다며 시원한 음료수 값을 쥐여 주셨다!"),
          ...hooks.addPrep(4),
          ...gainMoney(hooks, 1000, "분리수거 정리 감사 용돈!"),
        ],
        hooks.narrate("캔·투명 페트병·유리·비닐 마대가 색깔별로 반듯하게 나뉜 한국 아파트 전용 분리수거장이다."),
      ),
    ]);
  }

  // 7-B. 한빛아파트 관리사무소 · 경비실 (`fh_guardhouse` 16×12)
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.guardhouse, { x: 5, y: 10 });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_apt_guard",
      name: "관리소 경비 반장님",
      hint: { x: 6, y: 6 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 7,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "관리소 경비 반장님", "어서 오렴, 101동 301호 시우 학생! 엘리베이터 점검도 다 끝났으니 101동 로비에서 승강기 타면 바로 301호 네 집 현관으로 올라간단다. 1층 오른쪽 방화문은 네 단짝 102호 민재네 집이고!"),
      ],
    });

    placePropOnObject(project, map, reach, used, "fh_exp_guard_cctv", "CCTV 상황판", { x: 4, y: 6 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.guardParcelLog),
        [
          setSw(FH_EXP_SW.guardParcelLog, true),
          ...hooks.narrate("16분할 CCTV 모니터에 정문 차단기, 놀이터, 101·102·201동 공동현관이 선명하게 비치고 있다. 책상 옆 대장에서 『축제 현수막 분실물 없음 — 안전 이상 무』 기록을 확인했다!"),
          ...hooks.addStat("empathy", 1),
        ],
        hooks.narrate("단지 곳곳을 24시간 든든하게 지켜 주는 관리사무소 상황 모니터와 안내방송 마이크다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_guard_storage", "보관 택배 선반", { x: 11, y: 3 }, [
      textAtBottom(),
      ...hooks.narrate("부재중 대형 택배와 어린이 놀이터 분실물(축구공, 우산)이 호수별 이름표와 함께 가지런히 정리되어 있다."),
    ], false);
    // mci-rack 좌측 칸(10,3)이 ★ 타일이라 캐릭터가 선반 안으로 파고들지 않게 동일 조사 이벤트로 막는다.
    const guardRackEv = map.events.find((e) => e.id === "fh_exp_guard_storage");
    if (guardRackEv) {
      map.events.push({
        ...guardRackEv,
        id: "fh_exp_guard_storage_l",
        x: 10,
        y: 3,
        pages: (guardRackEv.pages ?? []).map((pg) => ({ ...pg, id: "fh_exp_guard_storage_l_p1" })),
      });
    }
  }

  // 7-C. 한빛아파트 101동 1층 공동현관 · 엘리베이터 홀 (`fh_apartment` 22×15)
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.apartment, { x: 8, y: 13 });

    // (1) 101동 1층 공동현관 북벽 『무인 택배 보관함』 (`iprop:modern-parcel-locker` @(6, 3) 2×2 밀착!)
    placeInteractiveProp(map, used, {
      id: "fh_iprop_parcel_locker",
      name: "101동 무인 택배함",
      propId: "modern-parcel-locker",
      at: { x: 6, y: 3 },
      footprint: { width: 2, height: 2 },
      openedSwitchId: FH_EXP_SW.parcelPickedUp,
      commands: [
        textAtBottom(),
        ...hooks.narrate("【한빛아파트 101동 공동현관 무인 택배함】\n터치스크린에 『101동 301호 한시우 (발송인: 201동 504호 한유나)』 앞으로 도착한 축제 LED 가랜드 보관 알림이 떠 있다!"),
        choices([
          {
            text: "301호 인증번호를 눌러 무인 택배함을 연다!",
            then: [
              { kind: "showAnimation", target: { eventId: "fh_iprop_parcel_locker" }, animationId: propFxId("modern-parcel-locker"), wait: true } as Command,
              setSw(FH_EXP_SW.parcelPickedUp, true),
              playSe(hooks.audio.seChime),
              flash("white", 220),
              ...hooks.narrate("딸깍—! 무인 택배함 문이 열리며 반짝이는 축제용 LED 가랜드 상자와 유나의 손글씨 메모가 나왔다!\n『시우야, 우리 같은 한빛 그린빌 단지 이웃이더라! 먼저 받아 줘서 고마워, 간식비도 챙겨 뒀어 — 201동 504호 유나』"),
              ...hooks.addPrep(10),
              ...hooks.addAffection("yuna", 4),
              ...gainMoney(hooks, 1500, "유나가 택배에 동봉한 간식비!"),
              hooks.toastMsg("101동 무인택배함 LED 가랜드 수령!", "축제 준비도 +10% · 한유나 호감도 +4", "unlock"),
            ],
          },
          { text: "나중에 찾는다", then: [] },
        ]),
      ],
      openedCommands: [
        textAtBottom(),
        ...hooks.narrate("201동 504호 유나가 보낸 축제 LED 가랜드 택배를 이미 수령한 101동 무인 택배 보관함이다."),
      ],
    });

    // (2) 101동 세대별 우편함 (`mci-mailboxes` @(2..5, 3))
    placePropOnObject(project, map, reach, used, "fh_exp_apt_mailboxes", "101동 세대별 우편함", { x: 3, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.aptMailboxSeen),
        [
          setSw(FH_EXP_SW.aptMailboxSeen, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("【한빛아파트 101동 우편함】\n• 102호: 강민재네 (오른쪽 1층 현관문!) · **301호: 한시우네 (정면 엘리베이터 탑승!)**\n우편함 안에 관리비 고지서와 함께 한빛 강변 불꽃축제 주민 초대 리플릿이 꽂혀 있다!"),
          ...hooks.addAffection("yuna", 2),
        ],
        hooks.narrate("102호 강민재네와 301호 우리 집 우편함이 나란히 있는 101동 공동현관 우편함이다. 정면 엘리베이터를 타면 3층 301호 우리 집으로 올라간다."),
      ),
    ]);

    // (3) 101동 로비 부녀회장 아주머니 NPC
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_apt_auntie",
      name: "동대표 아주머니",
      hint: { x: 4, y: 8 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 5,
      facing: "down",
      sparkle: true,
      commands: [
        textAtBottom(),
        ifCond(
          swOff(FH_EXP_SW.aptNeighborSikhye),
          [
            setSw(FH_EXP_SW.aptNeighborSikhye, true),
            ...ambientSay(hooks, "동대표 아주머니", "어머, 3층 301호 새로 이사 온 시우 학생이지? 어머니한테 자랑 많이 들었어~ 한빛고 축제 준비위원 맡았다며? 친구들이랑 간식 사 먹으라고 응원 용돈 챙겨 줄게!"),
            ...gainMoney(hooks, 1500, "101동 동대표 아주머니의 응원 용돈!"),
            ...hooks.addStat("empathy", 1),
          ],
          ambientSay(hooks, "동대표 아주머니", "옆 동 102동 402호엔 기타 잘 치는 도현이가 살고, 201동 504호엔 유나가 산단다. 한빛고 에이스들이 다 우리 단지에 모였네!"),
        ),
      ],
    });

    // (4) 102호 현관 앞 새벽배송 보냉백
    placePropOnObject(project, map, reach, used, "fh_exp_apt_dawn_bag", "새벽배송 보냉백", { x: 16, y: 13 }, [
      textAtBottom(),
      ...hooks.narrate("102호 강민재네 방화문 옆에 새벽배송 보냉 가방이 놓여 있다. 단백질 보충제와 축구부 간식 상자인 모양이다!"),
    ], false);
  }

  // ── 8. 한빛아파트 101동 301호 · 한시우네 집 (`fh_siwoo_home` 28×24 정통 한국 3-Bay + 남향 통베란다 7실!) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.siwooHome, { x: 24, y: 22 });

    // (1) 301호 현관 & 3연동 중문 (`x=20..26, y=19..23`): 신발장
    placePropOnObject(project, map, reach, used, "fh_exp_home_shoes", "우리 집 현관 신발장", { x: 21, y: 21 }, [
      textAtBottom(),
      ...hooks.narrate("【101동 301호 우리 집 현관】 화강석 현관 타일 위에 가족 신발들이 단정히 놓여 있고, 3연동 유리 중문 너머로 따뜻한 오크 강마루 거실이 펼쳐진다."),
    ], false);

    // (2) 오크 마루 거실 (`x=1..15, y=10..17`): 거실 소파 테이블 위 어머니 손편지 & 비상 용돈!
    placePropOnObject(project, map, reach, used, "fh_exp_home_living_note", "거실 티테이블", { x: 9, y: 14 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.homeMomEnvelope),
        [
          setSw(FH_EXP_SW.homeMomEnvelope, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("거실 소파 앞 티테이블 위에 어머니가 출근 전 남겨 두신 손편지와 흰 봉투가 놓여 있다!\n『시우야, 새 학교 축제 준비위원 맡느라 바쁘지? 친구들이랑 맛있는 간식 사 먹으렴. 주방 냉장고에 샌드위치도 넣어 뒀어! — 엄마가』"),
          ...gainMoney(hooks, 2500, "어머니가 챙겨 주신 축제 응원 용돈!"),
          ...hooks.addStat("empathy", 1),
        ],
        hooks.narrate("와이드 스마트 TV 화면에 금요일 저녁 한빛 강변 불꽃축제 맑음 기상 예보가 나오고 있다."),
      ),
    ]);

    // (3) 남향 통베란다 & 다용도 세탁실 (`x=1..18, y=19..22`) — 한국 아파트 시그니처 공간!
    placePropOnObject(project, map, reach, used, "fh_exp_home_veranda_cafe", "남향 베란다 티테이블", { x: 9, y: 22 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.homeVerandaView),
        [
          setSw(FH_EXP_SW.homeVerandaView, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("슬라이딩 유리 분합문을 열고 남향 통베란다로 나오자 가을 햇살이 가득 쏟아진다!\n창밖으로 한빛 그린빌 아파트 단지 놀이터와 노란 은행나무 산책로, 멀리 201동 타워가 한눈에 내려다보인다."),
          ...hooks.addStat("sense", 1),
          hooks.toastMsg("301호 남향 통베란다 가을 조망!", "센스 +1", "unlock"),
        ],
        hooks.narrate("다육이·몬스테라 3단 선반과 원형 티테이블이 놓인 우리 집 301호 남향 통베란다다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_home_bath", "베란다 드럼세탁기", { x: 17, y: 21 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.homeLaundryCoin),
        [
          setSw(FH_EXP_SW.homeLaundryCoin, true),
          ...hooks.narrate("베란다 다용도실 드럼세탁기 옆 빨래 바구니 속 여벌 교복 셔츠 주머니에서 잊고 있던 1,000원 지폐를 발견했다! 소소한 횡재다!"),
          ...gainMoney(hooks, 1000, "베란다 세탁실 교복 주머니 속 1,000원!"),
        ],
        hooks.narrate("햇볕이 잘 드는 베란다 끝 다용도실에 설치된 드럼세탁기다. 향긋한 섬유유연제 냄새가 난다."),
      ),
    ]);

    // (4) 시스템 주방 · 식당 (`x=15..26, y=10..17`): 냉장고 어머니표 간식!
    placePropOnObject(project, map, reach, used, "fh_exp_home_fridge", "우리 집 주방 냉장고", { x: 25, y: 12 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.homeFridgeSnack),
        [
          setSw(FH_EXP_SW.homeFridgeSnack, true),
          ...hooks.narrate("주방 냉장고 문을 열자 어머니가 예쁘게 포장해 두신 신선한 『딸기 생크림 샌드위치』와 시원한 보리차 병이 들어 있다!"),
          ...gainItem(hooks, FH_ITEM.strawberrySando, "딸기 생크림 샌드위치", "우리 집 냉장고 어머니표 간식!"),
        ],
        hooks.narrate("시원한 보리차와 집반찬 용기가 깔끔하게 정리된 우리 집 주방 냉장고다."),
      ),
    ]);

    // (5) 한시우의 방 (`x=18..26, y=1..8`): 창가 노트북 책상 (`siwooHomeMorning` 배경 1:1 일치 CG!) + 원목 침대 휴식!
    placePropOnObject(project, map, reach, used, "fh_exp_siwoo_desk", "한시우의 노트북 책상", { x: 25, y: 3 }, [
      textAtBottom(),
      ...hooks.showGalleryCg(FH_CG_IDS.siwooHomeMorning),
      ifCond(
        swOff(FH_EXP_SW.homeDeskDiary),
        [
          setSw(FH_EXP_SW.homeDeskDiary, true),
          ...hooks.narrate("햇살이 쏟아지는 내 방 창가 책상에 앉아 노트북과 D-7 축제 준비 체크리스트를 펼쳤다.\n베란다 창밖으로 한빛 그린빌 아파트 단지의 다른 동들과 노란 은행나무들이 가을 바람에 반짝인다."),
          ...hooks.narrate("『낯설기만 하던 전학 첫 달이 지나고, 이제는 함께 웃고 싶은 사람들이 생겼다. 이번 금요일 밤엔 꼭 내 마음을 전하자!』"),
          ...hooks.hideGalleryCg(),
          ...hooks.addStat("sense", 1),
          ...hooks.addStat("empathy", 1),
          hooks.toastMsg("내 방 축제 체크리스트 점검!", "센스 +1 · 배려 +1", "unlock"),
        ],
        [
          ...hooks.narrate("창가 햇살이 포근한 내 공부 책상이다. 노트북 옆 달력에 '금요일 한빛 강변 불꽃축제 D-DAY'가 동그라미 쳐져 있다."),
          ...hooks.hideGalleryCg(),
        ],
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_siwoo_bed", "한시우의 원목 침대", { x: 18, y: 6 }, [
      textAtBottom(),
      ...hooks.narrate("【내 방 슈퍼싱글 침대】 깨끗하게 정돈된 침구에서 포근한 햇볕 냄새가 난다. 잠깐 쉬며 다음 시간대로 넘길 수 있다."),
      choices([
        {
          text: "침대에 누워 다음 시간대까지 푹 쉰다 (1슬롯 진행)",
          then: [
            ...hooks.narrate("푹신한 내 방 침대에 누워 눈을 감았다. 창밖 단지 은행나무 바람 소리를 들으며 기운을 충전했다!"),
            ...hooks.advanceOneSlot(),
          ],
        },
        { text: "아직 돌아다닐 곳이 남았다!", then: [] },
      ]),
    ]);

    // (6) 부모님 안방 (`x=1..9, y=1..8`): 가족 사진 액자
    placePropOnObject(project, map, reach, used, "fh_exp_home_parents", "안방 가족 사진", { x: 8, y: 3 }, [
      textAtBottom(),
      ...hooks.narrate("부모님 안방 장식장 위에 한빛 그린빌 아파트 301호로 이사 오던 날 세 식구가 활짝 웃으며 찍은 가족 사진이 놓여 있다."),
    ], false);

    // (7) 가족 욕실 (`x=11..16, y=1..8`): 세면대·욕조
    placePropOnObject(project, map, reach, used, "fh_exp_home_vanity", "가족 욕실 세면대", { x: 12, y: 3 }, [
      textAtBottom(),
      ...hooks.narrate("반짝이는 타일과 큰 거울이 달린 가족 욕실이다. 찬물로 세수를 하니 정신이 맑아진다."),
    ], false);
  }

  // ── 8-B. 한빛아파트 101동 102호 · 강민재네 집 (`fh_minjae_home` 24×22 서쪽 현관 진입!) ────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.minjaeHome, { x: 2, y: 13 });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_minjae_mom",
      name: "102호 민재 어머님",
      hint: { x: 15, y: 13 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 4,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "102호 민재 어머님", "어머, 위층 301호 시우 왔구나! 우리 민재가 자기 방 책상에서 '시우 이번 축제 때 꼭 좋은 인연 만들어 줘야 한다'고 작전표까지 쓰더구나~ 편하게 구경하다 가렴!"),
      ],
    });

    placePropOnObject(project, map, reach, used, "fh_exp_minjae_table", "민재의 작전 노트", { x: 9, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.aptMinjaeMemo),
        [
          setSw(FH_EXP_SW.aptMinjaeMemo, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("민재의 공부 책상 모니터 앞에 『절친 한시우 D-DAY 고백 성공 윙맨 작전계획서』가 펼쳐져 있다!\n『핵심 조건: 호감도 70 이상 + 유나(배려 2) / 도현 형(용기 2) / 소라(센스 2)! 내가 끝까지 밀어 준다!』"),
          ...hooks.addStat("courage", 1),
          hooks.toastMsg("강민재의 트루엔딩 공략 비법 발견!", "용기 +1 · 트루엔딩 조건 힌트 확인!", "unlock"),
        ],
        hooks.narrate("민재가 책상 위에 정성껏 적어 둔 트루엔딩 조건 노트다. (호감도 70 이상 + 유나:배려2 / 도현:용기2 / 소라:센스2)"),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_minjae_veranda", "1층 정원 베란다", { x: 2, y: 20 }, [
      textAtBottom(),
      ...hooks.narrate("1층 세대 특유의 아늑한 화단 조망이 보이는 102호 남향 베란다다. 민재 어머님이 가꾸시는 허브 화분들이 싱그럽다."),
    ], false);
  }

  // ── 8-C. 한빛아파트 102동 로비 (`fh_apt_102`) & 402호 서도현네 집 (`fh_dohyun_home`) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.apt102, { x: 8, y: 10 });
    placePropOnObject(project, map, reach, used, "fh_exp_apt102_mail", "102동 세대 우편함", { x: 3, y: 3 }, [
      textAtBottom(),
      ...hooks.narrate("【한빛아파트 102동 우편함】 402호 『서도현』 명패가 붙은 우편함에 실용음악 잡지가 꽂혀 있다. 정면 엘리베이터로 4층 402호에 올라갈 수 있다."),
    ], false);
  }
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.dohyunHome, { x: 19, y: 20 });

    placePropOnObject(project, map, reach, used, "fh_exp_dohyun_turntable", "LP 턴테이블", { x: 2, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.dohyunStudioDemo),
        [
          setSw(FH_EXP_SW.dohyunStudioDemo, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("방음 부스와 LP 턴테이블이 갖춰진 도현 선배의 홈스튜디오 방이다!\n책상 위 오선지에 『불꽃놀이 밤의 코러스 — 시우와 함께 무대에 오를 날을 위해』라는 어쿠스틱 편곡 메모가 적혀 있다."),
          ...hooks.addAffection("dohyun", 3),
          ...hooks.addStat("sense", 1),
          hooks.toastMsg("서도현의 홈스튜디오 미공개 악보 발견!", "서도현 호감도 +3 · 센스 +1", "unlock"),
        ],
        hooks.narrate("재즈 LP 음반들과 어쿠스틱 작곡 노트가 정돈된 102동 402호 도현 선배의 음악 작업실 겸 침실이다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_dohyun_living", "거실 티테이블", { x: 10, y: 13 }, [
      textAtBottom(),
      ...hooks.narrate("차분한 월넛 톤 마루가 깔린 402호 거실 탁자 위에 『시우 놀러 오면 냉장고 탄산수 꺼내 마셔 — 도현』 메모가 놓여 있다."),
    ], false);
  }

  // ── 8-D. 한빛아파트 201동 로비 (`fh_apt_201`) & 504호 한유나네 집 (`fh_yuna_home`) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.apt201, { x: 8, y: 10 });
    placePropOnObject(project, map, reach, used, "fh_exp_apt201_mail", "201동 세대 우편함", { x: 3, y: 3 }, [
      textAtBottom(),
      ...hooks.narrate("【한빛아파트 201동 타워 우편함】 504호 『한유나』 가족 우편함이 깔끔하게 정돈되어 있다. 엘리베이터를 타면 5층 504호 유나네 집으로 올라간다."),
    ], false);
  }
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.yunaHome, { x: 19, y: 20 });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_yuna_mom",
      name: "504호 유나 어머님",
      hint: { x: 15, y: 13 },
      textureKey: "tex_oprn_charset_modern_city2",
      characterIndex: 7,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "504호 유나 어머님", "어머나, 네가 유나가 매일 저녁 식탁마다 칭찬하던 101동 301호 전학생 시우구나! 유나가 축제 준비하느라 책상에 기획안을 펴 놓고 갔단다. 베란다에서 강변 불꽃공원도 잘 보이니 편히 보고 가렴~"),
      ],
    });

    placePropOnObject(project, map, reach, used, "fh_exp_yuna_binder", "축제 기획 바인더", { x: 9, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.yunaRoomBinder),
        [
          setSw(FH_EXP_SW.yunaRoomBinder, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("햇살 가득한 유나의 방 책상 위에 색색의 인덱스 탭이 붙은 『한빛제 D-DAY 타임테이블 바인더』가 놓여 있다.\n마지막 페이지 여백에 작고 반듯한 글씨로 『금요일 밤 8시, 강변 첫 불꽃이 터질 때 시우 옆에 있기』라고 적혀 있다!"),
          ...hooks.addAffection("yuna", 3),
          ...hooks.addStat("empathy", 1),
          hooks.toastMsg("유나의 비밀 D-DAY 메모 발견!", "한유나 호감도 +3 · 배려 +1", "unlock"),
        ],
        hooks.narrate("반듯한 글씨로 한빛제 운영 동선과 체크리스트가 정리된 유나의 책상이다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_yuna_veranda", "강변 전망 베란다", { x: 9, y: 20 }, [
      textAtBottom(),
      ...hooks.narrate("201동 504호 남향 통베란다 창문 너머로 동쪽 한빛 강변 불꽃공원 무대까지 시원하게 트여 보인다!"),
    ], false);
  }

  // ── 9. 카페 '커피공방' (`fh_cafe` 16×11) ───────────────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.cafe, { x: 7, y: 9 });

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_cafe_owner",
      name: "사장님 형 서준",
      hint: { x: 4, y: 4 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 2,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "사장님 형 서준", "어서 와, 시우! 도현이가 방과후마다 저쪽 햇살 드는 창가 자리에서 가사 쓰면서 네 얘기 엄청 하더라. 카운터 실습 도우면 수고비 두둑이 챙겨 줄게!"),
      ],
    });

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

  // ── 10. 우리마트 (`fh_konbini` 22×13: 매장 · 후방 물류 창고 2실 전부!) ───────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.konbini, { x: 8, y: 11 });

    placePropOnObject(project, map, reach, used, "fh_exp_mart_magazine", "우리마트 잡지 코너", { x: 7, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.disc7Magazine),
        [
          ...hooks.narrate("『월간 한빛 타운 — 가을 불꽃축제 특집호』를 펼치자 마트 1,500원 할인 쿠폰이 툭 떨어졌다!"),
          ...hooks.narrate("책갈피 메모: 유나=딸기 샌드위치 · 도현=따뜻한 유자꿀차 · 소라=참치마요 삼각김밥!"),
          ...recordDiscovery(hooks, FH_EXP_SW.disc7Magazine, "우리마트 축제 특집호"),
          ...gainMoney(hooks, 1500, "특집호 속 마트 할인 쿠폰"),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("한빛시 가을 불꽃축제 특집호가 진열되어 있다."),
      ),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_mart_cooler", "음료 냉장 쇼케이스", { x: 3, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.martCoolerCoupon),
        [
          setSw(FH_EXP_SW.martCoolerCoupon, true),
          ...hooks.narrate("음료 코너에 붙은 1+1 이벤트 엽서를 챙겨 계산대에서 바로 환급받았다!"),
          ...gainMoney(hooks, 1000, "음료 쇼케이스 1+1 행사 환급"),
        ],
        hooks.narrate("시원한 음료와 따뜻한 유자꿀차 보온고가 가지런히 채워져 있다."),
      ),
    ], false);

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_mart_clerk",
      name: "마트 알바 수진",
      hint: { x: 13, y: 8 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 1,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "마트 알바 수진", "소라 친구지? 오른쪽 옆문으로 들어가면 물류 창고인데, 소라가 축제 주간이라고 스파클러 재고 상자에 귀여운 불꽃 그림까지 그려 놨더라~"),
      ],
    });

    // 후방 물류 창고 (`backroom` 17..20, 4..8): 재고 선반 상호작용!
    placePropOnObject(project, map, reach, used, "fh_exp_mart_backroom", "우리마트 창고 스파클러 재고함", { x: 18, y: 6 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.martBackroomStock),
        [
          setSw(FH_EXP_SW.martBackroomStock, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("물류 창고 선반에 채소라가 매직으로 조그만 고양이와 불꽃 일러스트를 그려 분류해 둔 재고 상자가 쌓여 있다. 무거운 음료 박스 하나를 아래 칸으로 정리해 주자 알바 누나가 고맙다며 간식비를 챙겨 줬다!"),
          ...hooks.addAffection("sora", 3),
          ...gainMoney(hooks, 1000, "우리마트 창고 정리 일손 보너스"),
        ],
        hooks.narrate("소라의 귀여운 손그림 라벨이 붙어 있는 우리마트 후방 물류 창고 선반이다."),
      ),
    ]);
  }

  // ── 11. 한빛 아케이드 · 코인노래방 (`fh_arcade` 40×28: 5개 전 구역 100% 상호작용!) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.arcade, { x: 12, y: 26 });

    // (1) 크레인 존 (`game-crane` 3..13, 1..12): 실내 기기열 옆 제자리에 배치된 5프레임 『인형 뽑기 크레인』 + 신규 `arcadeClawWin` CG!
    placeInteractiveProp(map, used, {
      id: "fh_iprop_claw_machine",
      name: "아케이드 인형 뽑기 크레인",
      propId: "modern-claw-machine",
      at: { x: 7, y: 5 },
      footprint: { width: 2, height: 2 },
      commands: [
        textAtBottom(),
        ...hooks.narrate("【한빛 아케이드 크레인 존 · 스타 베어 인형 뽑기!】\n500원을 넣고 집게를 정확히 내리면 별 리본 곰인형과 축제 경품 세트를 뽑을 수 있다! (시간 소모 없음)"),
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
                    label: "별 리본 곰인형 위로 집게 낙하!!",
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
                      ...hooks.showGalleryCg(FH_CG_IDS.arcadeClawWin),
                      ifCond(
                        swOff(FH_EXP_SW.clawWonFirst),
                        [
                          setSw(FH_EXP_SW.clawWonFirst, true),
                          ...hooks.narrate("우와아—!! 3발 집게가 귀여운 별 리본 곰인형과 『손불꽃 스파클러』 경품 쿠폰을 단번에 들어 올려 경품구로 골인시켰다!!"),
                          ...hooks.hideGalleryCg(),
                          ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "오락실 인형 뽑기 첫 성공 대박!"),
                          ...gainMoney(hooks, 1000, "인형 뽑기 첫 클리어 잭팟 보너스"),
                          ...hooks.addStat("courage", 1),
                        ],
                        [
                          ...hooks.narrate("나이스 캐치!! 별 리본 곰인형과 함께 『딸기 생크림 샌드위치』 교환 쿠폰을 뽑아 올렸다!"),
                          ...hooks.hideGalleryCg(),
                          ...gainItem(hooks, FH_ITEM.strawberrySando, "딸기 생크림 샌드위치", "오락실 크레인 경품 교환!"),
                        ],
                      ),
                    ],
                    [
                      playSe(hooks.audio.seShock),
                      shake(140),
                      ...hooks.narrate("으악, 출구 바로 앞에서 인형이 살짝 미끄러졌다! 대신 위로상 200원 메달 환급을 받았다."),
                      ...gainMoney(hooks, 200, "인형 뽑기 아차상 환급"),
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

    // (2) 아케이드 메인 홀 (`game-floor` 1..24, 14..26): 댄스 리듬 스테이지 `actionGauge` + 매니저 NPC
    placePropOnObject(project, map, reach, used, "fh_exp_arcade_dance", "댄스 리듬 스테이지 기기", { x: 4, y: 16 }, [
      textAtBottom(),
      ...hooks.narrate("【펌프 리듬 스테이지 DX】 현란한 네온 발판이 반짝이는 한빛 아케이드 인기 리듬게임 기기다!"),
      choices([
        {
          text: "신나는 축제 비트로 풀콤보 도전! (무료 프리플레이)",
          then: [
            hooks.clearBust(),
            {
              kind: "actionGauge",
              label: "하이라이트 더블 스텝 퍼펙트 타이밍!!",
              durationMs: 1500,
              style: "cast",
              allowCancel: false,
              resultSwitchId: FH_EXP_SW.arcadeDanceGaugeOk,
            } as Command,
            ifCond(
              swOn(FH_EXP_SW.arcadeDanceGaugeOk),
              [
                playSe(hooks.audio.seChime),
                flash("white", 200),
                ifCond(
                  swOff(FH_EXP_SW.arcadeDanceWon),
                  [
                    setSw(FH_EXP_SW.arcadeDanceWon, true),
                    ...hooks.narrate("PERFECT FULL COMBO—!! 랭킹 1위 『H.S.W』 이니셜을 새기며 경품 티켓 보너스를 획득했다!!"),
                    ...hooks.addStat("sense", 1),
                    ...gainMoney(hooks, 1000, "리듬게임 랭킹 1위 메달 보너스!"),
                  ],
                  hooks.narrate("경쾌한 스텝으로 또 한 번 올 퍼펙트를 달성했다!"),
                ),
              ],
              hooks.narrate("마지막 연타 스텝에서 한 박자 삐끗했다! 다시 도전해 보자."),
            ),
          ],
        },
        { text: "다른 기기도 둘러본다", then: [] },
      ]),
    ]);

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_arcade_staff",
      name: "아케이드 매니저 현우",
      hint: { x: 12, y: 18 },
      textureKey: "tex_oprn_charset_modern_city2",
      characterIndex: 1,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "아케이드 매니저 현우", "어서 와! 왼쪽 위는 인형뽑기·스티커사진 크레인 존, 가운데 위는 코인노래방 부스, 오른쪽 위는 악보·북코너, 오른쪽 아래는 만화카페 라운지야! 다 열려 있으니 마음껏 놀다 가!"),
      ],
    });

    // (3) 코인노래방 부스 (`karaoke-room` 15..25, 1..12)
    placePropOnObject(project, map, reach, used, "fh_exp_arcade_karaoke", "코인노래방 반주기 모니터", { x: 19, y: 2 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.arcadeKaraokeSung),
        [
          setSw(FH_EXP_SW.arcadeKaraokeSung, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("코인노래방 인기 예약 목록에 한빛고 밴드부 추천 록 발라드가 올라와 있다! 마이크를 잡고 한 곡 시원하게 열창하니 고백할 용기가 솟아난다! (점수: 98점 팡파르!!)"),
          ...hooks.addStat("courage", 1),
          ...hooks.addAffection("dohyun", 3),
        ],
        hooks.narrate("방음이 잘 된 아늑한 코인노래방 부스다. 도현 선배도 가끔 여기서 보컬 멜로디를 점검한다고 한다."),
      ),
    ]);

    // (4) 북·음반 코너 (`book-floor` 27..38, 1..12)
    placePropOnObject(project, map, reach, used, "fh_exp_arcade_books", "인디 밴드 악보 & 화집 코너", { x: 29, y: 3 }, [
      textAtBottom(),
      ...hooks.narrate("서브컬처 서적 코너에 가을 어쿠스틱 기타 코드집과 일본 애니메이션 배경 수채화 화집이 나란히 진열되어 있다. 도현 선배와 소라가 좋아할 만한 책들이다."),
    ], false);

    // (5) 만화카페 라운지 (`manga-cafe` 26..38, 14..24)
    placePropOnObject(project, map, reach, used, "fh_exp_arcade_manga", "만화카페 순정만화 베스트 책장", { x: 28, y: 16 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.arcadeMangaRead),
        [
          setSw(FH_EXP_SW.arcadeMangaRead, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("『불꽃놀이 밤의 7초 법칙』이라는 인기 청춘 만화책을 펼쳐 보았다.\n『첫 불꽃이 터지고 밤하늘이 가장 밝아지는 순간, 망설이지 말고 이름을 부를 것!』 꽤 쓸 만한 조언이다!"),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("따뜻한 나무 향과 커피 향이 감도는 만화카페 열람석이다."),
      ),
    ]);
  }

  // ── 12. 한빛 약국 (`fh_pharmacy` 31×20: 매장 · 조제상담실 · 비품보관실 3실 전부!) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.pharmacy, { x: 8, y: 18 });

    // (1) 약국 매장 (`ph-shop` 1..16, 9..18): 목케어 유자꿀차 & 밴드 매대
    placePropOnObject(project, map, reach, used, "fh_exp_pharm_counter", "한빛약국 목케어·비타민 매대", { x: 12, y: 16 }, [
      textAtBottom(),
      ...hooks.narrate("【한빛 약국 · 가을 환절기 목케어 코너】\n보컬·발표 전 목을 보호해 주는 따뜻한 유자·프로폴리스 차와 구급 용품을 판매 중이다."),
      choices([
        {
          text: "목케어 유자꿀차 & 피로회복 음료 구매하기",
          then: [
            {
              kind: "shop",
              title: "한빛 약국 건강 코너",
              itemIds: [FH_ITEM.guitarPick, FH_ITEM.americano],
              allowSell: false,
              shopUiPreset: "story",
            } as Command,
          ],
        },
        {
          text: "무료 시식용 비타민C 한 알 챙겨 먹기",
          then: [
            ifCond(
              swOff(FH_EXP_SW.pharmBandAid),
              [
                setSw(FH_EXP_SW.pharmBandAid, true),
                playSe(hooks.audio.seChime),
                ...hooks.narrate("상큼한 레몬 비타민C와 함께 부스 나무 작업 중 손 베이기 쉬운 유나를 위해 방수 밴드 몇 장을 챙겼다!"),
                ...hooks.addStat("empathy", 1),
                ...hooks.addAffection("yuna", 3),
              ],
              hooks.narrate("새콤달콤한 비타민C 덕분에 피로가 싹 가신다!"),
            ),
          ],
        },
        { text: "그만 보기", then: [] },
      ]),
    ]);

    // (2) 조제·상담실 (`ph-dispense` 18..29, 9..16): 한빛 약사 선생님 NPC
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_pharmacist",
      name: "한빛 약사 선생님",
      hint: { x: 24, y: 12 },
      textureKey: "tex_oprn_charset_modern_city3",
      characterIndex: 2,
      facing: "down",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "한빛 약사 선생님", "한빛고 축제 준비위원 학생이구나! 밴드부 도현 학생도 공연 전엔 늘 여기서 목캔디랑 따뜻한 유자차를 챙겨 간단다. 뒤쪽 비품실에 학교 축제 부스 후원용 구급상자도 준비해 뒀으니 챙겨 가렴!"),
      ],
    });

    // (3) 약국 비품 보관실 (`ph-stock` 20..29, 1..7): 축제 부스 비상 구급함 후원 수령!
    placePropOnObject(project, map, reach, used, "fh_exp_pharm_stock", "축제 후원 비상 구급상자", { x: 24, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.pharmFirstAidKit),
        [
          setSw(FH_EXP_SW.pharmFirstAidKit, true),
          playSe(hooks.audio.seChime),
          flash("white", 180),
          ...hooks.narrate("『한빛고 가을 축제 학생 부스 안전 후원품 — 한빛약국』\n소독약, 밴드, 파스가 알차게 들어 있는 비상 구급함을 수령해 기획부 부스 안전 비품으로 등록했다!"),
          ...hooks.addPrep(8),
          ...hooks.addStat("empathy", 1),
          hooks.toastMsg("축제 부스 비상 구급함 확보!", "축제 준비도 +8% · 배려 +1", "unlock"),
        ],
        hooks.narrate("깔끔하게 라벨링된 의약품과 밴드 박스가 정돈된 약국 비품 보관실이다."),
      ),
    ]);
  }

  // ── 13. 한빛 문구 · 화방 (`fh_stationery` 31×20: 문구화방 홀 · 선물코너 · 화구창고 3실 전부!) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.stationery, { x: 9, y: 18 });

    // (1) 문구·화방 메인 홀 (`st-floor` 1..18, 9..18)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_stationery_owner",
      name: "화방 사장님",
      hint: { x: 13, y: 15 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 4,
      facing: "left",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "화방 사장님", "어, 한빛고 학생! 미술부 채소라 학생 단골 화방이 바로 여기야. 오른쪽 선물 코너에선 불꽃 스파클러도 팔고, 왼쪽 위 재고실엔 학생회 지원용 우드락 자투리도 모아 뒀으니 가져가서 써!"),
      ],
    });

    placePropOnObject(project, map, reach, used, "fh_exp_stat_watercolor", "전문가용 수채화 물감 진열대", { x: 6, y: 13 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.statSoraPalette),
        [
          setSw(FH_EXP_SW.statSoraPalette, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("수채화 시필 종이에 채소라의 익숙한 필체로 『울트라마린 딥 + 카드뮴 오렌지 = 강변 밤하늘 불꽃색!』이라고 테스트 흔적이 남아 있다. 소라가 이 포스터에 얼마나 진심인지 느껴진다!"),
          ...hooks.addAffection("sora", 4),
          ...hooks.addStat("sense", 1),
        ],
        hooks.narrate("형형색색의 수채화 물감과 포스터 마카, 스케치북이 빼곡히 진열된 화방 매대다."),
      ),
    ]);

    // (2) 선물·스파클러 포장 코너 (`st-gift` 20..29, 9..16)
    placePropOnObject(project, map, reach, used, "fh_exp_stat_gift", "선물 포장 & 스파클러 코너", { x: 24, y: 13 }, [
      textAtBottom(),
      ...hooks.narrate("【한빛 문구 · 축제 스파클러 & 선물 리본 코너】\n불꽃축제 밤에 둘이서 함께 불을 붙이기 좋은 손불꽃 스파클러 세트를 판매 중이다!"),
      {
        kind: "shop",
        title: "한빛 문구 · 선물 코너",
        itemIds: [FH_ITEM.sparkler],
        allowSell: false,
        shopUiPreset: "story",
      } as Command,
    ]);

    // (3) 화구 재고실 (`st-back` 1..8, 1..7)
    placePropOnObject(project, map, reach, used, "fh_exp_stat_back", "축제 현수막용 우드락 보관대", { x: 4, y: 3 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.statFoamBoard),
        [
          setSw(FH_EXP_SW.statFoamBoard, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("화방 사장님이 한빛고 축제 부스 표지판에 쓰라고 모아 두신 빳빳한 컬러 우드락 보드 묶음을 챙겨 기획부 부스로 보냈다!"),
          ...hooks.addPrep(6),
          hooks.toastMsg("부스 안내판용 컬러 우드락 확보!", "축제 준비도 +6%", "unlock"),
        ],
        hooks.narrate("캔버스 틀과 대형 우드락 보드가 차곡차곡 쌓인 화방 재고 보관실이다."),
      ),
    ]);
  }

  // ── 14. 학교앞 '한빛분식' (`fh_bunsik` 31×21: 주문홀 · 식당홀 · 오픈주방 3실 전부!) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.bunsik, { x: 7, y: 19 });

    // (1) 주문 홀 (`bs-front` 1..14, 10..19): 무인 키오스크 간식 포장 숍
    placePropOnObject(project, map, reach, used, "fh_exp_bunsik_kiosk", "한빛분식 무인 주문 키오스크", { x: 12, y: 15 }, [
      textAtBottom(),
      ...hooks.narrate("【학교앞 20년 전통 '한빛분식' 테이크아웃 키오스크】\n갓 말아낸 따끈한 참치마요 김밥과 달콤한 디저트 샌드위치를 바로 포장할 수 있다!"),
      {
        kind: "shop",
        title: "학교앞 '한빛분식'",
        itemIds: [FH_ITEM.tunaOnigiri, FH_ITEM.strawberrySando],
        allowSell: false,
        shopUiPreset: "story",
      } as Command,
    ]);

    // (2) 오픈 김밥·떡볶이 주방 (`bs-kitchen` 1..12, 1..8): 분식집 이모 NPC
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_bunsik_auntie",
      name: "한빛분식 이모",
      hint: { x: 5, y: 4 },
      textureKey: "tex_oprn_charset_modern_city5",
      characterIndex: 5,
      facing: "down",
      sparkle: true,
      commands: [
        textAtBottom(),
        ifCond(
          swOff(FH_EXP_SW.bunsikOdenTreat),
          [
            setSw(FH_EXP_SW.bunsikOdenTreat, true),
            playSe(hooks.audio.seItem),
            ...ambientSay(hooks, "한빛분식 이모", "어머, 민재 단짝 전학생이구나! 유나랑 민재가 시험 끝날 때마다 여기서 모둠떡볶이 시켜 먹는 단골이야~ 자, 따끈한 어묵 국물 한 컵 마시고 참치마요 하나 서비스로 들고 가!"),
            ...gainItem(hooks, FH_ITEM.tunaOnigiri, "참치마요 삼각김밥", "한빛분식 이모의 전학생 환영 서비스!"),
          ],
          ambientSay(hooks, "한빛분식 이모", "축제 준비하느라 출출할 땐 언제든 들러! 어묵 국물은 늘 무한 리필이야~"),
        ),
      ],
    });

    // (3) 식당 홀 (`bs-dining` 16..29, 10..17): 한빛고 포스트잇 낙서 벽 & 하굣길 학생 NPC
    placePropOnObject(project, map, reach, used, "fh_exp_bunsik_wall", "한빛고 학생 포스트잇 응원 벽", { x: 20, y: 11 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.bunsikWallNote),
        [
          setSw(FH_EXP_SW.bunsikWallNote, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("분식집 벽면을 가득 채운 알록달록한 포스트잇 메모들 사이에 『올가을 한빛 불꽃축제 학생 부스 대박 나자!! -2학년 한유나·강민재』 메모가 붙어 있다. 그 옆에 내 이름도 나란히 적어 붙였다!"),
          ...hooks.addStat("courage", 1),
        ],
        hooks.narrate("수많은 한빛고 선후배들의 우정과 첫사랑 낙서가 빼곡히 붙어 있는 분식집 추억의 벽이다."),
      ),
    ]);

    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_bunsik_student",
      name: "떡볶이 먹는 1학년생",
      hint: { x: 22, y: 15 },
      textureKey: "tex_oprn_charset_modern_city1",
      characterIndex: 5,
      facing: "up",
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "떡볶이 먹는 1학년생", "선배님 축제 기획부시죠?! 금요일 강변 무대 서도현 선배 공연이랑 채소라 선배가 그린 불꽃 포스터 벌써 1학년 단톡방에서 난리 났어요!"),
      ],
    });
  }

  // ── 15. 한빛역 지하철 (`fh_station` 46×32: 중앙대합실 · 역내매점 · 역무실 · 승강장 4실 전부!) ──
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.station, { x: 22, y: 30 });

    // (1) 중앙 대합실 (`subway-concourse` 9..36, 15..30): 지역지 사진기자 『이 기자』(추억 단서 8종 보상 허브!) + 코인락커!
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_reporter",
      name: "지역지 이 기자",
      hint: { x: 18, y: 24 },
      textureKey: "tex_oprn_charset_modern_city4",
      characterIndex: 6,
      facing: "down",
      sparkle: true,
      commands: [
        textAtBottom(),
        ...ambientSay(hooks, "지역지 이 기자", "안녕, 한빛고 축제 준비위원 학생! 한빛역 대합실에서 축제 특집 취재 중인 지역지 사진기자야. 학교랑 동네 8곳의 『축제 추억 단서』를 모으고 있거든!"),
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
                hooks.toastMsg("칭호 해금: 한빛시 완벽 탐험가!", "추억 단서 8종 100% 수집 완료!", "unlock"),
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
                    ...ambientSay(hooks, "지역지 이 기자", "오! 벌써 추억 단서를 4개 이상 모았네?! 중간 취재 사례금으로 5,000원이랑 스파클러, 매력 올스탯을 챙겨 줄게! 8개 다 모으면 더 큰 선물이 기다려!"),
                    ...gainMoney(hooks, 5000, "추억 단서 4개 달성 취재 사례금"),
                    ...gainItem(hooks, FH_ITEM.sparkler, "손불꽃 스파클러", "이 기자의 중간 보상!"),
                    ...hooks.addStat("sense", 1),
                    ...hooks.addStat("empathy", 1),
                    ...hooks.addStat("courage", 1),
                  ],
                  ambientSay(hooks, "지역지 이 기자", "남은 단서는 (본관 신발장 · 별관 매점 · 교정 교훈석 · 옥상 물탱크 · 번화가 분수 · 커피공방 방명록 · 우리마트 잡지대 · 강변 분수대) 중에 있어!"),
                ),
              ],
              ambientSay(hooks, "지역지 이 기자", "학교·동네 8곳(본관 신발장 · 별관 매점 · 교정 교훈석 · 옥상 물탱크 · 번화가 분수 · 커피공방 방명록 · 우리마트 잡지대 · 강변 분수대)에서 단서를 4개만 모아 와도 5,000원 + 스파클러 + 올스탯을 줄게!"),
            ),
          ],
        ),
      ],
    });

    placePropOnObject(project, map, reach, used, "fh_exp_station_lockers", "한빛역 대합실 코인락커", { x: 33, y: 17 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.stationLockerCoin),
        [
          setSw(FH_EXP_SW.stationLockerCoin, true),
          ...hooks.narrate("대합실 물품보관함 동전 반환구들을 살펴보다가 미처 찾아가지 않은 500원 동전 두 개를 발견했다!"),
          ...gainMoney(hooks, 1000, "한빛역 코인락커 반환구의 행운 동전"),
        ],
        hooks.narrate("불꽃축제 관광객들을 위해 비워 둔 한빛역 대합실 코인락커다."),
      ),
    ]);

    // (2) 역내 매점 (`subway-kiosk` 38..44, 15..27)
    placePropOnObject(project, map, reach, used, "fh_exp_station_kiosk", "한빛역 구내 스낵 매점", { x: 40, y: 25 }, [
      textAtBottom(),
      ...hooks.narrate("【한빛역 익스프레스 매점】 통학·통근 승객을 위한 삼각김밥과 시원한 커피를 판매하고 있다."),
      {
        kind: "shop",
        title: "한빛역 구내 매점",
        itemIds: [FH_ITEM.americano, FH_ITEM.tunaOnigiri],
        allowSell: false,
        shopUiPreset: "story",
      } as Command,
    ]);

    // (3) 역무실 (`subway-office` 1..7, 15..27)
    placeAmbientNpc(project, map, reach, used, {
      id: "fh_amb_station_master",
      name: "한빛역 역무원",
      hint: { x: 4, y: 19 },
      textureKey: "tex_oprn_charset_modern_city3",
      characterIndex: 0,
      facing: "down",
      commands: [
        textAtBottom(),
        ifCond(
          swOff(FH_EXP_SW.stationTrainSchedule),
          [
            setSw(FH_EXP_SW.stationTrainSchedule, true),
            playSe(hooks.audio.seChime),
            ...ambientSay(hooks, "한빛역 역무원", "한빛고 축제 준비위원이군요! 금요일 밤 강변 불꽃축제 관람객 귀가를 위해 막차를 자정까지 임시 증편했습니다. 학생 부스 안내문에도 막차 시각을 적어 두세요!"),
            ...hooks.addPrep(5),
            hooks.toastMsg("불꽃축제 막차 증편 정보 반영!", "축제 준비도 +5%", "unlock"),
          ],
          ambientSay(hooks, "한빛역 역무원", "위쪽 개찰구를 지나면 바로 한빛역 전동차 승강장도 둘러볼 수 있습니다!"),
        ),
      ],
    });

    // (4) 스크린도어 승강장 (`subway-platform` 1..44, 1..13)
    placePropOnObject(project, map, reach, used, "fh_exp_station_psd", "한빛역 스크린도어 & 노선도", { x: 22, y: 5 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.stationPlatformMemory),
        [
          setSw(FH_EXP_SW.stationPlatformMemory, true),
          playSe(hooks.audio.seHeart),
          ...hooks.narrate("전동차가 스쳐 지나가는 스크린도어 앞에 서니, 9월 초 전학 첫날 낯선 교복을 입고 이 승강장에 처음 내렸던 아침이 떠오른다.\n그땐 아는 사람 하나 없던 동네였는데 — 지금은 소중한 사람들의 얼굴이 하나둘 떠오른다!"),
          ...hooks.addStat("empathy", 1),
        ],
        hooks.narrate("『이번 역은 한빛, 한빛역입니다. 강변 불꽃공원과 한빛고등학교로 가실 승객께서는 1번 출구로 나가시기 바랍니다.』"),
      ),
    ]);
  }

  // ── 16. 한빛 강변 불꽃공원 (`fh_riverpark` 36×24) ───────────────────────────
  {
    const { map, reach, used } = buildMapContext(project, FH_MAP.riverpark, { x: 18, y: 14 });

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
        hooks.narrate("강바람에 물보라가 흩날리는 12프레임 애니메이션 강변 분수대다."),
      ),
    ]);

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
                    ...hooks.narrate("첨벙—!! 황금 비단잉어가 힘차게 뛰어올라 먹이를 받아먹으며 금빛 물보라를 일으켰다!"),
                    ...gainMoney(hooks, 1000, "황금 비단잉어 행운 동전 발견!"),
                    ...hooks.addStat("empathy", 1),
                    choices([
                      { text: "한유나와의 축제 성공을 기원한다 (+3)", then: [...hooks.addAffection("yuna", 3)] },
                      { text: "서도현 선배의 공연 성공을 기원한다 (+3)", then: [...hooks.addAffection("dohyun", 3)] },
                      { text: "채소라의 작품 완성을 기원한다 (+3)", then: [...hooks.addAffection("sora", 3)] },
                    ]),
                  ],
                  hooks.narrate("첨벙—! 비단잉어들이 기분 좋게 꼬리를 흔들며 먹이를 받아먹었다."),
                ),
              ],
              hooks.narrate("먹이가 살짝 옆으로 떨어졌다! 시간 안 깎이니 천천히 다시 던져 보자."),
            ),
          ],
        },
        { text: "헤엄치는 잉어만 구경한다", then: [] },
      ]),
    ]);

    placePropOnObject(project, map, reach, used, "fh_exp_river_board", "강변 불꽃 명당 안내판", { x: 24, y: 22 }, [
      textAtBottom(),
      ifCond(
        swOff(FH_EXP_SW.timeCapsuleClue4),
        [
          setSw(FH_EXP_SW.timeCapsuleClue4, true),
          playSe(hooks.audio.seChime),
          ...hooks.narrate("【한빛시 가을 불꽃축제 관람 안내】\n• 발사 시각: 10월 마지막 금요일(D-DAY) 20:00 정각\n【타임캡슐 암호 단서 4/4】 안내판 구석 포스트잇: 'D-7 카운트다운의 마지막 숫자' — 본관 사물함 4번째 자리: [ 7 ] !"),
          hooks.toastMsg("타임캡슐 암호 단서 4/4 획득!", "4번째 자리: [ 7 ] (본관 복도 사물함)", "quest"),
        ],
        hooks.narrate("【한빛시 가을 불꽃축제 관람 안내】\n• 발사 시각: D-DAY 20:00 정각 · 본관 타임캡슐 4번째 암호 숫자: [ 7 ]"),
      ),
    ]);
  }
}
