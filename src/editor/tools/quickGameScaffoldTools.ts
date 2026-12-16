// editor/tools/quickGameScaffoldTools.ts
// B급 게임 5분 고속 생산 원클릭 스캐폴드 도구 (`scaffold_quick_game`).
// 5대 장르 뼈대(voyage · village-dungeon · mystery · survival · expedition) × 12+ 세계관 × 7종 선박 아키타입 × UI 룩을
// 1회 호출로 조립해, 오프닝→타이틀→맵1(NPC/상점/회복/단서)→포털→맵2(상자/보스 또는 수수께끼)→엔딩까지
// qa-game check 막힘 0·경고 0으로 즉시 플레이 가능한 게임 골격을 만든다.
import { charsetFrameIndex, type CharsetDirection } from "@/assets/easyrpgRtp";
import { isPassable } from "@/project/collision";
import {
  PIRATE_SHIP_FACINGS,
  PIRATE_SHIP_STYLES,
  PIRATE_SHIP_WEATHERS,
  PIRATE_SHIP_STYLE_KO,
  pirateShipFacingFromText,
  pirateShipStyleFromText,
  type PirateShipFacing,
  type PirateShipStyle,
  type PirateShipWeather,
} from "@/project/pirateIslesComposer";
import { applyUiLook, UI_LOOK_IDS } from "@/project/uiLook";
import type { Command, EventPage, GameEvent, GameMap, Project } from "@/project/types";
import { fnv1a32 } from "./composerSeed";
import { charsetGraphic } from "./eventCompile";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

export const QUICK_GAME_GENRES = ["voyage", "village-dungeon", "mystery", "survival", "expedition"] as const;
export type QuickGameGenre = (typeof QUICK_GAME_GENRES)[number];

let toolLookup: (name: string) => ToolDefinition | undefined = () => undefined;
export function bindQuickGameToolLookup(fn: (name: string) => ToolDefinition | undefined): void {
  toolLookup = fn;
}

interface WorldBlueprint {
  readonly id: string;
  readonly map1Scene: string;
  readonly map1Name: string;
  readonly map2Scene: string;
  readonly map2Name: string;
  readonly uiLook: string;
  readonly defaultTitle: string;
  readonly subtitle: string;
  readonly opening: readonly [string, string];
  readonly heroName: string;
  readonly heroTitle: string;
  readonly heroIndex: number;
  readonly mentorName: string;
  readonly mentorAsk: string;
  readonly shopName: string;
  readonly bossName: string;
  readonly bossFieldSheet: string;
  readonly bossFieldIndex: number;
  readonly bossBattleMonsterId: string;
  readonly troopName: string;
  readonly battleBg: string;
  readonly endingName: string;
  readonly endingText: string;
}

const BLUEPRINTS: Readonly<Record<Exclude<QuickGameGenre, "voyage">, readonly WorldBlueprint[]>> = {
  "village-dungeon": [
    {
      id: "snow_north",
      map1Scene: "snow_north:village", map1Name: "서리빛 마을",
      map2Scene: "snow_north:cave", map2Name: "얼음 동굴",
      uiLook: "kingdom",
      defaultTitle: "서리빛 마을과 얼음 동굴",
      subtitle: "북방 설원의 얼어붙은 봉인을 깨워라",
      opening: ["만년설이 덮인 북방 서리빛 마을에 밤마다 냉기가 스며들고 있다.", "얼음 동굴 깊은 곳의 수호자를 쓰러뜨려 마을의 난로를 되살려라."],
      heroName: "아린", heroTitle: "설원 순찰대원", heroIndex: 0,
      mentorName: "촌장 하르만", mentorAsk: "북쪽 얼음 동굴에서 서리 수호자가 깨어났네. 마을이 얼어붙기 전에 막아 주겠나?",
      shopName: "서리빛 보급소", bossName: "서리 결정 슬라임", bossFieldSheet: "tex_easyrpg_charset_monster1", bossFieldIndex: 0, bossBattleMonsterId: "generated-enemy-slime-green", troopName: "얼음 동굴의 서리 수호자",
      battleBg: "battle-scenery-snow",
      endingName: "되살아난 서리빛 마을", endingText: "얼음 동굴의 냉기가 가시고 서리빛 마을에 따뜻한 봄빛이 돌아왔다.",
    },
    {
      id: "desert_east",
      map1Scene: "desert_east:oasis", map1Name: "황금 오아시스",
      map2Scene: "desert_east:pyramid", map2Name: "모래 피라미드",
      uiLook: "gilded",
      defaultTitle: "황금 오아시스와 모래의 왕",
      subtitle: "열사의 모래바람 너머 잠든 봉인을 열어라",
      opening: ["끝없는 사막 한가운데, 오아시스의 샘이 갑자기 마르기 시작했다.", "고대 피라미드 깊은 곳에 잠든 모래 수호자를 잠재워야 한다."],
      heroName: "카림", heroTitle: "사막 길잡이", heroIndex: 2,
      mentorName: "대상인 자파르", mentorAsk: "피라미드에서 불어오는 저주 탓에 오아시스가 메마르고 있네. 도와주겠나?",
      shopName: "오아시스 교역소", bossName: "황사 골렘", bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 4, bossBattleMonsterId: "generated-enemy-golem-stone", troopName: "피라미드의 모래 수호자",
      battleBg: "battle-scenery-desert",
      endingName: "오아시스의 축복", endingText: "피라미드의 저주가 풀리고 황금 오아시스에 맑은 샘물이 다시 솟아올랐다.",
    },
    {
      id: "sengoku_edo",
      map1Scene: "sengoku_edo:village", map1Name: "단풍 산촌",
      map2Scene: "sengoku_edo:temple", map2Name: "안개 고찰",
      uiLook: "hanji",
      defaultTitle: "안개 고찰의 요괴 봉인",
      subtitle: "붉은 단풍 너머 울려 퍼지는 범종 소리",
      opening: ["단풍이 물든 산촌 위로 매 밤 불길한 안개가 내려앉고 있다.", "산 위 고찰에 깃든 원령을 진정시키고 마을의 평화를 되찾아라."],
      heroName: "렌", heroTitle: "떠돌이 검객", heroIndex: 5,
      mentorName: "촌장 겐조", mentorAsk: "안개 고찰에서 요기가 흘러나오고 있소. 검을 들어 마을을 지켜 주시오!",
      shopName: "산촌 만물상", bossName: "안개 요괴 무사", bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-bone-archer", troopName: "고찰의 안개 요괴",
      battleBg: "battle-scenery-forest",
      endingName: "고요한 산촌의 새벽", endingText: "안개가 걷히고 고찰의 종소리가 맑게 울리며 산촌에 평온이 돌아왔다.",
    },
  ],
  mystery: [
    {
      id: "gothic",
      map1Scene: "gothic:manor-grounds", map1Name: "황혼 저택 정원",
      map2Scene: "gothic:library", map2Name: "금지된 고서고",
      uiLook: "haunted",
      defaultTitle: "황혼 저택의 암호",
      subtitle: "두 개의 단서를 모아 고서고의 비밀을 밝혀라",
      opening: ["안개 낀 황혼 저택에서 가문의 회중시계가 감쪽같이 사라졌다.", "정원의 단서를 모아 잠긴 고서고의 암호를 풀어야 한다."],
      heroName: "세라", heroTitle: "초대받은 탐정", heroIndex: 1,
      mentorName: "집사 베른", mentorAsk: "고서고의 문이 잠겼습니다. 정원에 숨겨진 단서 두 개를 찾아 열어 주시겠습니까?",
      shopName: "저택 보관함", bossName: "어둠의 그림자", bossFieldSheet: "tex_easyrpg_charset_monster1", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-bat-cave", troopName: "저택의 그림자",
      battleBg: "battle-scenery-ruins",
      endingName: "풀려난 황혼의 암호", endingText: "정확한 암호를 밝혀낸 세라는 사라진 회중시계와 가문의 진실을 되찾았다.",
    },
    {
      id: "gothic_crypt",
      map1Scene: "gothic:graveyard", map1Name: "안개 묘지",
      map2Scene: "gothic:chapel", map2Name: "폐쇄 예배당",
      uiLook: "haunted",
      defaultTitle: "종탑 아래의 유언장",
      subtitle: "묘비에 새겨진 두 조각의 진실을 이어라",
      opening: ["자정마다 멈춘 종탑에서 알 수 없는 종소리가 울려 퍼진다.", "묘지에 흩어진 단서를 모아 폐쇄된 예배당의 비밀을 밝혀라."],
      heroName: "노아", heroTitle: "기록 보관관", heroIndex: 3,
      mentorName: "묘지기 올리버", mentorAsk: "예배당 문은 두 단서를 모두 확인해야 열립니다. 묘지부터 조사해 보시지요.",
      shopName: "묘지기 창고", bossName: "종탑 망령", bossFieldSheet: "tex_easyrpg_charset_monster1", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-bat-cave", troopName: "종탑의 망령",
      battleBg: "battle-scenery-ruins",
      endingName: "멈춘 종탑의 진실", endingText: "예배당의 숨겨진 유언장이 발견되며 오랫동안 떠돌던 소문이 마침내 끝났다.",
    },
    {
      id: "wizarding",
      map1Scene: "wizarding:shared", map1Name: "마법 학교 중정",
      map2Scene: "wizarding:library", map2Name: "별빛 도서관",
      uiLook: "gilded",
      defaultTitle: "사라진 마도서의 수수께끼",
      subtitle: "별빛 도서관의 금지 서가를 열어라",
      opening: ["시험 전날 밤, 마법 학교의 핵심 마도서가 흔적도 없이 사라졌다.", "중정에 남은 단서를 추적해 별빛 도서관의 암호를 해독하라."],
      heroName: "엘라", heroTitle: "견습 마법사", heroIndex: 4,
      mentorName: "사서 교수", mentorAsk: "별빛 도서관의 봉인이 잠겼단다. 중정에서 마력 단서 두 개를 찾아오렴.",
      shopName: "기숙사 매점", bossName: "폭주 마도서", bossFieldSheet: "tex_easyrpg_charset_monster1", bossFieldIndex: 6, bossBattleMonsterId: "generated-enemy-bat-cave", troopName: "폭주한 마도서",
      battleBg: "battle-scenery-castle",
      endingName: "되찾은 별빛 마도서", endingText: "엘라의 추리로 사라진 마도서가 제자리를 찾았고 학교는 다시 평온해졌다.",
    },
  ],
  survival: [
    {
      id: "wasteland",
      map1Scene: "wasteland:settlement", map1Name: "녹슨 방벽 정착지",
      map2Scene: "wasteland:ruined-city", map2Name: "폐허 고속도로",
      uiLook: "terminal",
      defaultTitle: "녹슨 방벽의 마지막 신호",
      subtitle: "폐허 너머 구조 비콘을 가동하라",
      opening: ["모래폭풍이 몰아치는 황무지 정착지의 발전기가 한계에 다다랐다.", "폐허 도시에 남은 핵심 부품을 회수하고 감시 기계를 돌파하라."],
      heroName: "카이", heroTitle: "황무지 수색대원", heroIndex: 6,
      mentorName: "거점 대장 마크", mentorAsk: "폐허 도시의 중계기가 살아 있어. 보급품을 챙겨 감시 기계를 뚫고 신호를 켜 줘!",
      shopName: "고철 보급상", bossName: "폭주 정찰 드론", bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 4, bossBattleMonsterId: "generated-enemy-golem-stone", troopName: "폐허의 폭주 드론",
      battleBg: "battle-scenery-ruins",
      endingName: "가동된 구조 신호", endingText: "폐허 위로 푸른 구조 신호탄이 솟아오르며 정착지에 새로운 희망이 켜졌다.",
    },
    {
      id: "sf_station",
      map1Scene: "sf_station:station", map1Name: "오르빗 정거장 로비",
      map2Scene: "sf_station:moonbase", map2Name: "달 표면 기지",
      uiLook: "terminal",
      defaultTitle: "오르빗 섹터 9 탈출",
      subtitle: "달 기지의 수동 셔틀 잠금을 해제하라",
      opening: ["경보음과 함께 오르빗 정거장의 자동 항법 AI가 격리 모드를 발동했다.", "달 표면 기지로 넘어가 폭주한 보안 코어를 정지시키고 탈출하라."],
      heroName: "레이", heroTitle: "정비 엔지니어", heroIndex: 7,
      mentorName: "관제사 윤", mentorAsk: "달 표면 기지의 보안 코어를 멈춰야 셔틀이 열립니다. 준비되셨나요?",
      shopName: "자동 보급기", bossName: "보안 코어 센티넬", bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 4, bossBattleMonsterId: "generated-enemy-golem-stone", troopName: "달 기지 보안 센티넬",
      battleBg: "battle-scenery-ruins",
      endingName: "궤도 탈출 성공", endingText: "보안 격리가 해제되고 비상 셔틀이 푸른 행성을 향해 무사히 이륙했다.",
    },
    {
      id: "occult_zombie",
      map1Scene: "occult_zombie:quarantine_district", map1Name: "봉쇄 격리구역",
      map2Scene: "occult_zombie:shaman_cursed_village", map2Name: "당산나무 신당 마을",
      uiLook: "haunted",
      defaultTitle: "봉쇄구역과 당산의 부적",
      subtitle: "붉은 안개가 번지기 전에 근원을 끊어라",
      opening: ["원인 불명의 검은 안개가 도심 격리구역을 집어삼키기 시작했다.", "산 너머 당산나무 마을에 남은 저주의 근원을 정화하고 탈출하라."],
      heroName: "지훈", heroTitle: "야간 구조대원", heroIndex: 2,
      mentorName: "통제소 반장", mentorAsk: "안개의 진원지는 당산나무 마을 쪽이야. 구급약을 챙겨 돌파해 줘!",
      shopName: "비상 구호소", bossName: "원혼 수호령", bossFieldSheet: "tex_easyrpg_charset_monster1", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-bat-cave", troopName: "당산의 폭주 원혼",
      battleBg: "battle-scenery-ruins",
      endingName: "걷혀 가는 검은 안개", endingText: "당산의 저주가 풀리자 봉쇄구역을 덮던 검은 안개가 서서히 사라졌다.",
    },
  ],
  expedition: [
    {
      id: "sky_island",
      map1Scene: "sky_island:village", map1Name: "구름나루 마을",
      map2Scene: "sky_island:shrine", map2Name: "바람의 공중 신전",
      uiLook: "kingdom",
      defaultTitle: "구름나루와 바람의 성유물",
      subtitle: "하늘섬 신전의 잠든 수호자를 깨워라",
      opening: ["구름 바다 위에 떠 있는 구름나루 마을의 부유석이 빛을 잃어 가고 있다.", "바람의 공중 신전으로 건너가 성유물의 수호자를 시험하라."],
      heroName: "소라", heroTitle: "비공정 항해사", heroIndex: 3,
      mentorName: "장로 미르", mentorAsk: "공중 신전의 수호자를 쓰러뜨려야 부유석이 다시 떠오르네. 부탁하네!",
      shopName: "구름나루 잡화점", bossName: "천공 수호 골렘", bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 4, bossBattleMonsterId: "generated-enemy-golem-stone", troopName: "바람 신전의 수호자",
      battleBg: "battle-scenery-plains",
      endingName: "다시 떠오른 구름나루", endingText: "성유물이 찬란히 빛나며 구름나루 마을이 푸른 하늘 위로 힘차게 솟아올랐다.",
    },
    {
      id: "murim_wuxia",
      map1Scene: "murim_wuxia:jianghu_town", map1Name: "청풍 객잔 거리",
      map2Scene: "murim_wuxia:sect_mountain", map2Name: "천산 명문 본산",
      uiLook: "ink-night",
      defaultTitle: "청풍 객잔과 천산 비급",
      subtitle: "강호를 뒤흔든 비급의 주인을 가려라",
      opening: ["강호 제일의 무공 비급이 천산 본산에 나타났다는 소문이 퍼졌다.", "청풍 객잔에서 채비를 갖추고 본산의 수문장과 일전을 겨뤄라."],
      heroName: "백운", heroTitle: "청풍 문하생", heroIndex: 5,
      mentorName: "객잔 주인 장씨", mentorAsk: "천산 본산의 수문장이 무림인을 시험하고 있소. 채비를 마치고 도전해 보시게!",
      shopName: "객잔 행상", bossName: "천산 수문 장로", bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-bone-archer", troopName: "천산 본산 수문장",
      battleBg: "battle-scenery-forest",
      endingName: "강호의 새 이름", endingText: "천산의 시험을 통과한 백운의 이름이 강호 전역에 드높이 울려 퍼졌다.",
    },
    {
      id: "prehistoric",
      map1Scene: "prehistoric:village", map1Name: "불꽃 부족 마을",
      map2Scene: "prehistoric:volcano", map2Name: "붉은 화산 지대",
      uiLook: "storybook",
      defaultTitle: "불꽃 부족과 화산의 포효",
      subtitle: "원시의 화산 너머 부족의 불씨를 지켜라",
      opening: ["붉은 화산이 거칠게 울부짖으며 부족 마을의 사냥터가 흔들리고 있다.", "화산 지대로 들어가 깨어난 원시 야수를 물리치고 부족을 구하라."],
      heroName: "타르", heroTitle: "부족 사냥꾼", heroIndex: 6,
      mentorName: "족장 바루", mentorAsk: "붉은 화산의 야수가 날뛰고 있다. 약초를 챙겨 화산으로 떠나거라!",
      shopName: "부족 교환대", bossName: "화산 갑주 야수", bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 1, bossBattleMonsterId: "generated-enemy-dragon-blue", troopName: "붉은 화산의 야수",
      battleBg: "battle-scenery-desert",
      endingName: "평온해진 원시의 대지", endingText: "화산의 포효가 잦아들고 불꽃 부족 마을에 풍요로운 사냥의 계절이 돌아왔다.",
    },
  ],
};

function findPassableSpots(project: Project, map: GameMap, count: number): { x: number; y: number }[] {
  const visited = new Uint8Array(map.width * map.height);
  let best: { x: number; y: number }[] = [];
  const occupied = new Set((map.events ?? []).map((e) => `${e.x},${e.y}`));

  for (let y = 1; y < map.height - 1; y++) {
    for (let x = 1; x < map.width - 1; x++) {
      const k = y * map.width + x;
      if (visited[k] || !isPassable(project, map, x, y)) continue;
      const q: { x: number; y: number }[] = [{ x, y }];
      visited[k] = 1;
      const comp: { x: number; y: number }[] = [];
      for (let h = 0; h < q.length; h++) {
        const cur = q[h]!;
        comp.push(cur);
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const nx = cur.x + dx;
          const ny = cur.y + dy;
          if (nx < 1 || ny < 1 || nx >= map.width - 1 || ny >= map.height - 1) continue;
          const nk = ny * map.width + nx;
          if (visited[nk] || !isPassable(project, map, nx, ny)) continue;
          visited[nk] = 1;
          q.push({ x: nx, y: ny });
        }
      }
      if (comp.length > best.length) best = comp;
    }
  }

  const free = best.filter((c) => !occupied.has(`${c.x},${c.y}`));
  if (free.length === 0) {
    return Array.from({ length: count }, (_, i) => ({ x: Math.min(map.width - 2, 3 + i * 2), y: Math.min(map.height - 2, 3) }));
  }
  const cx = free.reduce((s, c) => s + c.x, 0) / free.length;
  const cy = free.reduce((s, c) => s + c.y, 0) / free.length;
  free.sort((a, b) => Math.hypot(a.x - cx, a.y - cy) - Math.hypot(b.x - cx, b.y - cy));

  const picked: { x: number; y: number }[] = [];
  for (const cand of free) {
    if (picked.every((p) => Math.abs(p.x - cand.x) + Math.abs(p.y - cand.y) >= 3)) {
      picked.push(cand);
      if (picked.length >= count) break;
    }
  }
  while (picked.length < count) {
    const fallback = free.find((c) => picked.every((p) => p.x !== c.x || p.y !== c.y)) ?? free[0]!;
    picked.push(fallback);
  }
  return picked;
}

function makeEvent(id: string, name: string, x: number, y: number, pages: EventPage[]): GameEvent {
  return {
    id, name, x, y,
    trigger: pages[0]?.trigger ?? { kind: "action" },
    commands: pages[0]?.commands ?? [],
    pages,
  };
}

function charPage(
  id: string,
  name: string,
  resourceId: string,
  characterIndex: number,
  commands: Command[],
  extra?: Partial<EventPage> & { direction?: CharsetDirection },
): EventPage {
  const isObject = resourceId.includes("object");
  const dir: CharsetDirection = extra?.direction ?? "down";
  const baseGraphic = charsetGraphic(resourceId, characterIndex);
  const graphic = dir === "down"
    ? baseGraphic
    : {
        ...baseGraphic,
        direction: dir,
        pattern: charsetFrameIndex({ characterIndex, direction: dir, pattern: 1 }),
      };
  const { direction: _dir, ...restExtra } = extra ?? {};
  return {
    id,
    name,
    conditions: [],
    graphic,
    animationType: isObject ? "fixedGraphic" : "step",
    directionFix: isObject,
    trigger: { kind: "action" },
    priority: "same",
    overlapForbidden: true,
    movement: { type: "fixed", speed: 3, frequency: 3 },
    commands,
    ...restExtra,
  } as unknown as EventPage;
}

/**
 * 로컬 public/assets/cc0/audio/catalog/ 에 번들된 검증 CC0 BGM만 배정해
 * 오프라인·패키지 내보내기(CDN 미설정)에서도 HTTP 404 에러 0건으로 실제 음악이 재생되게 보장한다.
 */
function bundledBgmForGenre(genre: QuickGameGenre, worldId: string): { map1: string; map2: string } {
  if (genre === "voyage") return { map1: "cc0-bgm-rtp-sea-001", map2: "cc0-bgm-rtp-rst-001" };
  if (genre === "mystery" || worldId.includes("gothic")) return { map1: "cc0-bgm-rtp-rst-001", map2: "cc0-bgm-rtp-pon-001" };
  if (genre === "survival" || worldId.includes("sf") || worldId.includes("wasteland")) return { map1: "cc0-bgm-rtp-wks-001", map2: "cc0-bgm-rtp-rad-002" };
  if (genre === "expedition") return { map1: "cc0-bgm-rtp-fld-003", map2: "cc0-bgm-rtp-pon-001" };
  return { map1: "cc0-bgm-rtp-fld-003", map2: "cc0-bgm-rtp-rst-001" };
}

function buildVoyageBlueprint(shipStyle: PirateShipStyle, seed: number): WorldBlueprint {
  const styleKo = PIRATE_SHIP_STYLE_KO[shipStyle];
  const titles: Record<PirateShipStyle, [string, string]> = {
    pirate: ["검은 돛과 유령 암초", "해적 갤리온의 깃발 아래 보물을 쟁취하라"],
    merchant: ["황금 항로의 무역 상선", "폭풍을 뚫고 진귀한 화물을 지켜라"],
    navy: ["왕국 함대와 반란 전함", "포성이 울리는 바다의 질서를 되찾아라"],
    ghost: ["안개 속 저주받은 유령선", "푸른 등불 너머 영원한 항해를 끝내라"],
    passenger: ["달빛 연회선의 비밀", "화려한 선상 파티 뒤에 숨겨진 음모를 막아라"],
    sloop: ["쾌속 슬루프의 보물 항해", "작은 돛에 바람을 싣고 난파선 섬으로"],
    boarding: ["접현 전투! 두 척의 바다", "판자 다리를 건너 적선의 선장을 쓰러뜨려라"],
  };
  const [defaultTitle, subtitle] = titles[shipStyle];
  const useIndoorShip = seed % 2 === 0;
  return {
    id: "pirate_isles",
    map1Scene: "pirate_isles:deck",
    map1Name: styleKo,
    map2Scene: useIndoorShip ? "pirate_isles:ship" : "pirate_isles:wreck",
    map2Name: useIndoorShip ? `${styleKo} 선실` : "유령 난파선 섬",
    uiLook: shipStyle === "ghost" || shipStyle === "boarding" ? "gilded" : "storybook",
    defaultTitle,
    subtitle,
    opening: [
      `${styleKo} 위로 거친 파도와 소금 바람이 불어닥치고 있다.`,
      useIndoorShip
        ? "갑판의 채비를 마치고 선실 깊은 곳의 적대 우두머리를 제압하라."
        : "갑판에서 출항 준비를 마치고 유령 난파선 섬의 보물을 되찾아라.",
    ],
    heroName: "마르코", heroTitle: "항해사", heroIndex: (seed % 7) + 1,
    mentorName: "항해장 브라운",
    mentorAsk: useIndoorShip
      ? "선실 아래쪽에서 수상한 놈들이 반란을 일으켰다! 갑판에서 채비를 마치고 내려가 주겠나?"
      : "저 너머 유령 암초에 보물이 잠들어 있네! 갑판 보급을 챙겨 함께 출항하겠나?",
    shopName: "선상 보급고",
    bossName: shipStyle === "ghost" ? "유령 선장 바르보사" : shipStyle === "navy" ? "반란 포격 대장" : "난파선 해적 두목",
    bossFieldSheet: shipStyle === "ghost" ? "tex_easyrpg_charset_monster1" : "tex_easyrpg_charset_monster2",
    bossFieldIndex: shipStyle === "ghost" ? 4 : 3,
    bossBattleMonsterId: "generated-enemy-bone-archer",
    troopName: `${styleKo}의 결전`,
    battleBg: "battle-scenery-coast",
    endingName: "바다를 제패한 항해",
    endingText: `${styleKo}의 항해가 승리로 끝나며, 수평선 너머로 황금빛 새벽이 떠올랐다.`,
  };
}

export const SCAFFOLD_QUICK_GAME_TOOL: ToolDefinition = {
  name: "scaffold_quick_game",
  mode: "write",
  domains: ["system", "map", "event"],
  description:
    "B급 게임을 1회 호출로 즉시 플레이 가능한 완성 골격(오프닝·라이브 맵 타이틀·맵 2장·NPC 선택지·상점·회복/단서·포털·상자·보스전/수수께끼·엔딩)까지 조립한다. "
    + "genre 5종: voyage(항해/선박 7종 변주: pirate|merchant|navy|ghost|passenger|sloop|boarding) · village-dungeon(마을+던전 JRPG) · mystery(단서 수집·잠긴 문·수수께끼 추리) · survival(생존·보급·탈출) · expedition(비경 탐험·수호자 토벌). "
    + "seed 를 생략하면 제목·장르에서 자동 시드를 뽑아 매번 다른 세계관·선박 스타일·UI 룩으로 생성하며, qa-game check 막힘 0·경고 0 기준을 기본 충족한다. 생성 뒤에는 대사·기믹·특수 이벤트만 덧입혀 3~5분 안에 B급 게임을 완성할 수 있다.",
  parameters: {
    type: "object",
    properties: {
      genre: { type: "string", enum: ["auto", ...QUICK_GAME_GENRES], description: "장르 뼈대(voyage|village-dungeon|mystery|survival|expedition|auto)" },
      title: { type: "string", description: "게임 제목(생략 시 장르·세계관 기본 제목)" },
      seed: { type: "integer", minimum: 0, description: "변주 시드(생략 시 제목·장르 기반 자동 분산)" },
      world: { type: "string", description: "세계관 지정(선택: snow_north|desert_east|sengoku_edo|gothic|wizarding|wasteland|sf_station|occult_zombie|sky_island|murim_wuxia|prehistoric|pirate_isles)" },
      shipStyle: { type: "string", enum: ["auto", ...PIRATE_SHIP_STYLES], description: "voyage 장르 선박 아키타입(7종)" },
      shipFacing: { type: "string", enum: ["auto", ...PIRATE_SHIP_FACINGS], description: "voyage 장르 선박 항해 방향(4방위: east|west|north|south)" },
      weather: { type: "string", enum: ["auto", ...PIRATE_SHIP_WEATHERS], description: "voyage 장르 항해 기후·조명(5종)" },
      uiLook: { type: "string", enum: [...UI_LOOK_IDS], description: "UI 룩 강제 지정(생략 시 세계관 자동 선택)" },
      heroName: { type: "string", description: "주인공 이름(선택)" },
    },
    additionalProperties: false,
  },
  invalidArgsExample: { genre: "voyage", title: "유령선의 마지막 항해", shipStyle: "ghost" },
  run(draft: Project, args): ToolExecResult {
    const createMapTool = toolLookup("create_map");
    const pirateTool = toolLookup("compose_pirate_isles_map");
    if (!createMapTool) {
      throw new ToolError("create_map 도구를 레지스트리에서 찾지 못했습니다.", { code: "tool-missing" });
    }

    const rawTitle = typeof args.title === "string" && args.title.trim() ? args.title.trim() : "";
    const rawGenre = typeof args.genre === "string" ? args.genre.trim() : "auto";
    const baseHash = fnv1a32(`${rawTitle}|${rawGenre}|${draft.meta?.title ?? ""}|${Object.keys(draft.maps).length}`);
    const seed = typeof args.seed === "number" && Number.isInteger(args.seed) && args.seed >= 0
      ? args.seed
      : 1 + (baseHash % 99991);

    const genre: QuickGameGenre = (QUICK_GAME_GENRES as readonly string[]).includes(rawGenre)
      ? (rawGenre as QuickGameGenre)
      : QUICK_GAME_GENRES[seed % QUICK_GAME_GENRES.length]!;

    let bp: WorldBlueprint;
    let chosenShipStyle: PirateShipStyle | undefined;
    let chosenWeather: PirateShipWeather | undefined;

    if (genre === "voyage") {
      const rawStyle = typeof args.shipStyle === "string" ? args.shipStyle.trim() : "auto";
      chosenShipStyle = (PIRATE_SHIP_STYLES as readonly string[]).includes(rawStyle)
        ? (rawStyle as PirateShipStyle)
        : (pirateShipStyleFromText(rawTitle) ?? PIRATE_SHIP_STYLES[seed % PIRATE_SHIP_STYLES.length]!);
      bp = buildVoyageBlueprint(chosenShipStyle, seed);
    } else {
      const pool = BLUEPRINTS[genre];
      const worldArg = typeof args.world === "string" ? args.world.trim() : "";
      bp = pool.find((entry) => entry.id === worldArg || entry.map1Scene.startsWith(`${worldArg}:`))
        ?? pool[seed % pool.length]!;
    }

    const title = rawTitle || bp.defaultTitle;
    const map1Id = `map_qg_${genre.replace(/-/g, "_")}_1_${seed % 1000}`;
    const map2Id = `map_qg_${genre.replace(/-/g, "_")}_2_${seed % 1000}`;

    // 1. 맵 1 & 맵 2 생성 (실제 create_map / compose_pirate_isles_map 구성기 경로 사용)
    if (genre === "voyage" && pirateTool && chosenShipStyle) {
      const rawWeather = typeof args.weather === "string" ? args.weather.trim() : "auto";
      const rawFacing = typeof args.shipFacing === "string" ? args.shipFacing.trim() : "auto";
      const explicitFacing: PirateShipFacing | "auto" = (PIRATE_SHIP_FACINGS as readonly string[]).includes(rawFacing)
        ? (rawFacing as PirateShipFacing)
        : (pirateShipFacingFromText(rawTitle) ?? "auto");
      createMapTool.run(draft, { id: map1Id, name: bp.map1Name, width: 46, height: 30, tilesetId: "pirate_isles", bgm: { mode: "none" } });
      const deckRes = pirateTool.run(draft, {
        mapId: map1Id,
        kind: "deck",
        seed,
        shipStyle: chosenShipStyle,
        shipFacing: explicitFacing,
        weather: (PIRATE_SHIP_WEATHERS as readonly string[]).includes(rawWeather) ? rawWeather : "auto",
      });
      chosenWeather = (deckRes.data as { weather?: PirateShipWeather } | undefined)?.weather;

      if (bp.map2Scene === "pirate_isles:ship") {
        createMapTool.run(draft, { id: map2Id, name: bp.map2Name, width: 36, height: 26, tilesetId: "pirate_isles", bgm: { mode: "none" } });
        pirateTool.run(draft, { mapId: map2Id, kind: "ship", seed: seed + 17, shipStyle: chosenShipStyle });
      } else {
        createMapTool.run(draft, { id: map2Id, name: bp.map2Name, themeScene: bp.map2Scene, seed: seed + 17, bgm: { mode: "none" } });
      }
    } else {
      createMapTool.run(draft, { id: map1Id, name: bp.map1Name, themeScene: bp.map1Scene, seed, bgm: { mode: "none" } });
      createMapTool.run(draft, { id: map2Id, name: bp.map2Name, themeScene: bp.map2Scene, seed: seed + 17, bgm: { mode: "none" } });
    }

    const map1 = draft.maps[map1Id];
    const map2 = draft.maps[map2Id];
    if (!map1 || !map2) {
      throw new ToolError("스캐폴드 맵 생성 후 맵을 찾지 못했습니다.", { code: "scaffold-map-missing" });
    }
    // 일부 테마 구성기(gothic 등)가 CDN 전용 미번들 BGM을 강제 주입해 오프라인 404를 유발하는 문제를 근본 차단.
    const safeBgm = bundledBgmForGenre(genre, bp.id);
    map1.bgm = { mode: "custom", resourceId: safeBgm.map1 };
    map2.bgm = { mode: "custom", resourceId: safeBgm.map2 };

    // 빈 기본 시작 맵 정리
    for (const staleId of ["map_blank_start", "map_001"]) {
      const m = draft.maps[staleId];
      if (m && m.id !== map1Id && m.id !== map2Id && (m.events?.length ?? 0) === 0) {
        delete draft.maps[staleId];
      }
    }

    // 2. 프로젝트 메타 · UI 룩 · 라이브 맵 타이틀 · 2컷 오프닝
    draft.meta = { ...(draft.meta ?? {}), title, author: draft.meta?.author || "OPRN B-Grade Factory" };
    draft.startMapId = map1Id;
    draft.mapTree = { mapId: map1Id, children: [{ mapId: map2Id, children: [] }] };

    const uiLook = typeof args.uiLook === "string" && UI_LOOK_IDS.includes(args.uiLook.trim())
      ? args.uiLook.trim()
      : bp.uiLook;
    applyUiLook(draft, uiLook, { force: true });

    if (draft.system.titleScreen) {
      draft.system.titleScreen.title = title;
      draft.system.titleScreen.logoSubtitle = bp.subtitle;
      draft.system.titleScreen.backgroundResourceId = `map-view:${map1Id}`;
    }
    draft.system.opening = {
      enabled: true,
      skippable: true,
      scenes: [
        { id: "op_slide_1", kind: "text", durationMs: 2600, narration: bp.opening[0] },
        { id: "op_slide_2", kind: "text", durationMs: 2400, narration: `${bp.opening[1]}\n\n— ${title} —` },
      ],
    } as Project["system"]["opening"];

    // 3. 주인공 · 아이템 · 적 · 트룹 · 스위치 · 변수 · 엔딩
    const hero = draft.database.actors[0];
    if (hero) {
      hero.name = typeof args.heroName === "string" && args.heroName.trim() ? args.heroName.trim() : bp.heroName;
      hero.nickname = bp.heroTitle;
      const hIdx = bp.heroIndex % 8;
      hero.characterResourceId = "easyrpg-charset-actor1";
      hero.characterIndex = hIdx;
      hero.battleCharacterResourceId = `charset-battler-actor1-${hIdx}`;
      hero.faceResourceId = `easyrpg-faceset-actor1-0${hIdx}`;
    }

    const firstItem = draft.database.items[0];
    const enemy = draft.database.enemies[0];
    if (enemy) {
      enemy.name = bp.bossName;
      enemy.monsterResourceId = bp.bossBattleMonsterId;
      // 1타 즉사(maxHp=46) 방지: 2~3턴 공방이 성립하는 B급 보스 밸런스
      enemy.stats = { ...enemy.stats, maxHp: 150, attack: 12, defense: 6 };
      enemy.rewards = { ...enemy.rewards, exp: 40, gold: 80 };
    }
    const troop = draft.database.troops[0];
    if (troop && enemy) {
      troop.name = bp.troopName;
      troop.previewBackgroundResourceId = bp.battleBg;
      troop.members = [{ enemyId: enemy.id, x: 160, y: 120 }];
    }

    if (draft.switches[0]) draft.switches[0].name = "메인 의뢰 수락";
    if (draft.switches[1]) draft.switches[1].name = genre === "mystery" ? "단서 1 확보" : "보스 격파";
    if (draft.switches[2]) draft.switches[2].name = "단서 2 확보";
    if (draft.variables[0]) draft.variables[0].name = "수집 단서 수";

    const endingId = `end_qg_${genre.replace(/-/g, "_")}`;
    draft.endings = [
      {
        id: endingId,
        name: bp.endingName,
        conditions: [],
        priority: 1,
        presentation: { backgroundResourceId: `map-view:${map1Id}` },
        epilogue: [{ kind: "text", body: bp.endingText }],
      },
    ];

    // 4. 통행 검증된 이벤트 배치(100% isPassable + 최대 연결 덩이 + 3칸 간격)
    const s1 = findPassableSpots(draft, map1, 6);
    const s2 = findPassableSpots(draft, map2, 4);
    draft.startPos = { x: s1[0]!.x, y: s1[0]!.y };

    const sw0 = draft.switches[0]?.id ?? "sw_0001";
    const sw1 = draft.switches[1]?.id ?? "sw_0002";
    const sw2 = draft.switches[2]?.id ?? "sw_0003";
    const var0 = draft.variables[0]?.id ?? "var_0001";
    const itemId = firstItem?.id ?? "item_potion";

    if (genre === "mystery") {
      // 추리 장르: 안내인(선택지) + 단서 2개(스위치/변수) + 2페이지 잠긴 문 포털 + 고서고/예배당 수수께끼 엔딩
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "의뢰", "tex_easyrpg_charset_people1", 1, [
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk },
            {
              kind: "choices",
              prompt: "조사를 시작할까?",
              options: [
                {
                  text: "단서를 찾아보겠다",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "text", speaker: bp.mentorName, body: "빛나는 두 지점을 조사한 뒤 잠긴 문으로 가 보십시오." },
                  ],
                },
                {
                  text: "잠시 둘러본다",
                  branch: [{ kind: "text", speaker: bp.mentorName, body: "준비가 되시면 언제든 말씀해 주십시오." }],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_clue1", "첫 번째 단서", s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_clue1_p1", "미조사", "tex_easyrpg_charset_object2", 0, [
            { kind: "text", body: "낡은 일기장: '첫 번째 열쇠는 황혼의 종소리(3시)를 가리킨다.'" },
            { kind: "setSwitch", switchId: sw1, value: true },
            { kind: "setVariable", variableId: var0, op: "+=", value: 1 },
          ], { direction: "down" }),
          charPage("ev_qg_clue1_p2", "조사 완료", "tex_easyrpg_charset_object2", 0, [
            { kind: "text", body: "이미 확인한 단서다. '황혼의 종소리(3시)'." },
          ], { direction: "up", conditions: [{ kind: "switch", switchId: sw1, value: true }] }),
        ]),
        makeEvent("ev_qg_clue2", "두 번째 단서", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_clue2_p1", "미조사", "tex_easyrpg_charset_object2", 1, [
            { kind: "text", body: "봉인된 편지: '두 번째 열쇠는 별빛 나침반의 북극성이다.'" },
            { kind: "setSwitch", switchId: sw2, value: true },
            { kind: "setVariable", variableId: var0, op: "+=", value: 1 },
          ], { direction: "down" }),
          charPage("ev_qg_clue2_p2", "조사 완료", "tex_easyrpg_charset_object2", 1, [
            { kind: "text", body: "이미 확인한 단서다. '별빛 나침반의 북극성'." },
          ], { direction: "up", conditions: [{ kind: "switch", switchId: sw2, value: true }] }),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 입구`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_locked", "잠김", "tex_easyrpg_charset_object1", 2, [
            { kind: "text", body: "단단히 잠겨 있는 문이다. 주변에서 단서 두 개를 모두 찾아야 열릴 것 같다." },
          ], { direction: "down" }),
          charPage("ev_qg_portal_open", "열림", "tex_easyrpg_charset_object1", 2, [
            { kind: "text", body: "두 단서의 봉인이 풀리며 문이 열렸다. 안쪽으로 들어간다." },
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ], { direction: "up", conditions: [{ kind: "variable", variableId: var0, op: ">=", value: 2 }] }),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_portal_back", `${bp.map1Name}으로 돌아가기`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "복귀", "tex_easyrpg_charset_object1", 2, [
            { kind: "transfer", mapId: map1Id, x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
          ], { direction: "up" }),
        ]),
        makeEvent("ev_qg_chest", "비밀 기록함", s2[2]!.x, s2[2]!.y, [
          charPage("ev_qg_chest_p1", "닫힘", "tex_easyrpg_charset_object1", 6, [
            { kind: "text", body: "비밀 기록함에서 열쇠 꾸러미와 100G를 발견했다!" },
            { kind: "changeGold", op: "+=", amount: 100 },
            { kind: "setSelfSwitch", key: "A", value: true },
          ], { direction: "down" }),
          charPage("ev_qg_chest_p2", "열림", "tex_easyrpg_charset_object1", 6, [
            { kind: "text", body: "비밀 기록함은 이미 비어 있다." },
          ], { direction: "up", conditions: [{ kind: "selfSwitch", key: "A", value: true }] }),
        ]),
        makeEvent("ev_qg_riddle", "최종 암호 장치", s2[3]!.x, s2[3]!.y, [
          charPage("ev_qg_riddle_p1", "추리 결말", "tex_easyrpg_charset_object1", 7, [
            { kind: "text", body: "고대 암호 장치에 문구가 떠오른다: '두 단서가 가리키는 진실의 조합을 선택하라.'" },
            {
              kind: "choices",
              prompt: "정답은 무엇인가?",
              options: [
                {
                  text: "황혼의 종소리(3시) + 북극성",
                  branch: [
                    { kind: "text", body: "정확하다! 봉인이 풀리며 숨겨진 진실이 드러난다." },
                    { kind: "triggerEnding", endingId },
                  ],
                },
                {
                  text: "한밤의 촛불 + 남십자성",
                  branch: [{ kind: "text", body: "틀렸다. 정원의 두 단서를 다시 떠올려 보자." }],
                },
                {
                  text: "새벽의 안개 + 초승달",
                  branch: [{ kind: "text", body: "반응이 없다. 단서를 다시 확인하자." }],
                },
              ],
            } as Command,
          ], { direction: "down" }),
        ]),
      ];
    } else {
      // 모험/JRPG/항해/생존/탐험 공통 완성 루프: 멘토(선택지) + 상점 + 회복 + 포털 + 상자 + 보스전 엔딩
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "의뢰", "tex_easyrpg_charset_people1", 0, [
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk },
            {
              kind: "choices",
              prompt: "어떻게 답할까?",
              options: [
                {
                  text: "맡겨 주세요!",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "changeGold", op: "+=", amount: 120 },
                    { kind: "text", speaker: bp.mentorName, body: `든든하군! 여비 120G를 받아 두고 ${bp.map2Name}으로 향해 주게.` },
                  ],
                },
                {
                  text: "채비를 먼저 갖추겠습니다",
                  branch: [{ kind: "text", speaker: bp.mentorName, body: `${bp.shopName}에서 회복약을 챙겨 두면 큰 도움이 될 걸세.` }],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_shop", bp.shopName, s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_shop_p1", "상점", "tex_easyrpg_charset_people1", 2, [
            { kind: "text", speaker: "보급 상인", body: "출발하기 전에 필요한 보급품을 챙겨 가세요!" },
            { kind: "shop", shopType: "normal", title: bp.shopName, itemIds: [itemId], allowSell: true } as Command,
          ]),
        ]),
        makeEvent("ev_qg_healer", "휴식처", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_healer_p1", "회복", "tex_easyrpg_charset_people1", 5, [
            { kind: "text", speaker: "치유사", body: "잠시 숨을 고르세요. 체력과 기력을 모두 회복해 드릴게요." },
            { kind: "recoverAll" },
          ]),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 이동`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_p1", "출발", "tex_easyrpg_charset_people1", 7, [
            { kind: "text", speaker: "안내원", body: `${bp.map2Name}(으)로 이동합니다.` },
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ]),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_portal_back", `${bp.map1Name} 복귀`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "복귀", "tex_easyrpg_charset_people1", 7, [
            { kind: "transfer", mapId: map1Id, x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
          ]),
        ]),
        makeEvent("ev_qg_chest", "보급 상자", s2[2]!.x, s2[2]!.y, [
          charPage("ev_qg_chest_p1", "닫힘", "tex_easyrpg_charset_object1", 6, [
            { kind: "text", body: "보급 상자를 열어 회복약과 100G를 손에 넣었다!" },
            { kind: "changeItem", itemId, op: "+=", amount: 1 },
            { kind: "changeGold", op: "+=", amount: 100 },
            { kind: "setSelfSwitch", key: "A", value: true },
          ], { direction: "down" }),
          charPage("ev_qg_chest_p2", "열림", "tex_easyrpg_charset_object1", 6, [
            { kind: "text", body: "상자는 이미 비어 있다." },
          ], { direction: "up", conditions: [{ kind: "selfSwitch", key: "A", value: true }] }),
        ]),
        makeEvent("ev_qg_boss", bp.bossName, s2[3]!.x, s2[3]!.y, [
          charPage("ev_qg_boss_p1", "결전", bp.bossFieldSheet, bp.bossFieldIndex, [
            { kind: "text", speaker: bp.bossName, body: "감히 이곳까지 발을 들이다니! 각오해라!" },
            {
              kind: "battleProcessing",
              troopId: troop?.id ?? "troop_001",
              canEscape: true,
              canLose: false,
              branchOnResult: true,
              victoryBranch: [
                { kind: "setSwitch", switchId: sw1, value: true },
                { kind: "text", speaker: hero?.name ?? bp.heroName, body: `${bp.bossName}을(를) 쓰러뜨렸다!` },
                { kind: "triggerEnding", endingId },
              ],
              escapeBranch: [
                { kind: "text", body: "일단 한 발 물러섰다. 채비를 마치고 다시 도전하자." },
              ],
            } as Command,
          ]),
        ]),
      ];
    }

    return {
      summary: `B급 게임 스캐폴드 완성: 「${title}」 (장르 ${genre} · 세계관 ${bp.id}${chosenShipStyle ? ` · 선박 ${chosenShipStyle}/${chosenWeather ?? "auto"}` : ""} · UI ${uiLook} · seed ${seed}) — 맵 2장(${map1Id}, ${map2Id}) · 이벤트 ${map1.events.length + map2.events.length}개 · 엔딩 1개 즉시 플레이 가능.`,
      data: {
        title,
        genre,
        world: bp.id,
        seed,
        uiLook,
        ...(chosenShipStyle ? { shipStyle: chosenShipStyle } : {}),
        ...(chosenWeather ? { weather: chosenWeather } : {}),
        map1Id,
        map2Id,
        startPos: draft.startPos,
        endingId,
      },
    };
  },
};

export const QUICK_GAME_SCAFFOLD_TOOLS: readonly ToolDefinition[] = [SCAFFOLD_QUICK_GAME_TOOL];
