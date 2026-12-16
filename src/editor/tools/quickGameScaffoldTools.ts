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

export const QUICK_GAME_GENRES = ["voyage", "village-dungeon", "mystery", "survival", "expedition", "heist", "arena"] as const;
export type QuickGameGenre = (typeof QUICK_GAME_GENRES)[number];

let toolLookup: (name: string) => ToolDefinition | undefined = () => undefined;
export function bindQuickGameToolLookup(fn: (name: string) => ToolDefinition | undefined): void {
  toolLookup = fn;
}

interface CompanionSpec {
  readonly name: string;
  readonly title: string;
  readonly sheet: "actor1" | "actor2" | "actor3" | "actor4";
  readonly index: number;
  readonly joinLine: string;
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
  readonly heroSheet?: "actor1" | "actor2" | "actor3" | "actor4";
  readonly heroIndex: number;
  readonly heroBattleOverride?: string;
  readonly companion?: CompanionSpec;
  readonly mentorName: string;
  readonly mentorSheet?: "people1" | "people2" | "people3" | "people4" | "people5";
  readonly mentorIndex: number;
  readonly mentorAsk: string;
  readonly mentorAccept: string;
  readonly mentorWait: string;
  readonly shopName: string;
  readonly bossName: string;
  readonly bossTaunt: string;
  readonly bossSkillId: string;
  readonly bossFieldSheet: string;
  readonly bossFieldIndex: number;
  readonly bossBattleMonsterId: string;
  readonly minionName?: string;
  readonly minionMonsterId?: string;
  readonly troopName: string;
  readonly battleBg: string;
  readonly endingName: string;
  readonly endingText: string;
  readonly altEndingName?: string;
  readonly altEndingText?: string;
  readonly clue1Text?: string;
  readonly clue2Text?: string;
  readonly riddleAnswer?: string;
  readonly riddleWrong?: readonly [string, string];
  readonly vaultCode?: number;
  readonly qualifierName?: string;
  readonly qualifierMonsterId?: string;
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
      heroName: "아린", heroTitle: "설원 순찰대원", heroSheet: "actor1", heroIndex: 0,
      mentorName: "촌장 하르만", mentorSheet: "people1", mentorIndex: 6, mentorAsk: "북쪽 얼음 동굴에서 서리 기사가 깨어났네. 마을이 얼어붙기 전에 막아 주겠나?",
      mentorAccept: "고맙네! 대장간에서 철 검을 벼려 두었으니 얼음 동굴로 향해 주게.",
      mentorWait: "서리빛 보급소에서 방한 물약을 챙겨 두면 큰 도움이 될 걸세.",
      shopName: "서리빛 보급소", bossName: "서리 수호 기사", bossTaunt: "만년설의 봉인을 깨려는 자여, 얼어붙은 검을 받아라!", bossSkillId: "skill_ice",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-frost-knight",
      minionName: "서리 망령", minionMonsterId: "generated-enemy-frost-wraith",
      troopName: "얼음 동굴의 서리 수호대",
      battleBg: "battle-scenery-ice-cave",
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
      heroName: "카림", heroTitle: "사막 길잡이", heroSheet: "actor2", heroIndex: 2,
      mentorName: "대상인 자파르", mentorSheet: "people1", mentorIndex: 4, mentorAsk: "피라미드에서 불어오는 저주 탓에 오아시스가 메마르고 있네. 도와주겠나?",
      mentorAccept: "역시 믿음직하군! 사막 대장장이의 벼린 검을 맡길 테니 모래 피라미드로 떠나게.",
      mentorWait: "오아시스 교역소에서 물약을 먼저 챙겨 두는 편이 안전하네.",
      shopName: "오아시스 교역소", bossName: "아누비스 수호병", bossTaunt: "모래의 성역에 발을 들인 필멸자여, 심판을 견뎌 보아라!", bossSkillId: "skill_earth",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-anubis-guard",
      minionName: "사막 약탈자", minionMonsterId: "generated-enemy-dune-raider",
      troopName: "피라미드의 모래 수호대",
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
      opening: ["단풍이 물든 산촌 위로 매 밤 불길한 안개가 내려앉고 있다.", "산 위 고찰에 깃든 요괴 무사를 진정시키고 마을의 평화를 되찾아라."],
      heroName: "렌", heroTitle: "떠돌이 검객", heroSheet: "actor3", heroIndex: 0, heroBattleOverride: "charset-battler-actor3-0-samurai",
      mentorName: "촌장 겐조", mentorSheet: "people1", mentorIndex: 6, mentorAsk: "안개 고찰에서 요기가 흘러나오고 있소. 검을 들어 마을을 지켜 주시오!",
      mentorAccept: "은혜를 잊지 않겠소! 대장간에서 벼린 명검을 받아 두고 고찰로 올라가 주시오.",
      mentorWait: "산촌 만물상에서 상비약을 챙겨 두면 요기를 버티는 데 보탬이 될 것이오.",
      shopName: "산촌 만물상", bossName: "안개 요괴 무사", bossTaunt: "범종 소리를 끊은 것은 내 검이다! 산 자는 물러가라!", bossSkillId: "skill_sword_slash",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-baram-dokkaebi",
      minionName: "산촌 요호", minionMonsterId: "generated-enemy-baram-fox",
      troopName: "고찰의 안개 요괴 무리",
      battleBg: "battle-scenery-edo-town",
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
      heroName: "세라", heroTitle: "초대받은 탐정", heroSheet: "actor2", heroIndex: 5,
      mentorName: "집사 베른", mentorSheet: "people1", mentorIndex: 6, mentorAsk: "고서고의 봉인이 잠겼습니다. 정원에 숨겨진 단서 두 개를 찾아 열어 주시겠습니까?",
      mentorAccept: "감사합니다. 정원의 빛나는 두 지점을 조사하신 뒤 봉인석으로 향해 주십시오.",
      mentorWait: "정원을 천천히 둘러보신 뒤 준비되시면 다시 말씀해 주십시오.",
      shopName: "저택 보관함", bossName: "어둠의 망령", bossTaunt: "가문의 비밀을 엿보는 자에게 안식은 없다!", bossSkillId: "skill_dark",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 2, bossBattleMonsterId: "generated-enemy-wraith-dark", troopName: "저택의 그림자",
      battleBg: "battle-scenery-tomb",
      endingName: "풀려난 황혼의 암호", endingText: "정확한 암호를 밝혀낸 세라는 사라진 회중시계와 가문의 진실을 되찾았다.",
      clue1Text: "집사의 장부: '사라진 회중시계는 태엽이 7시 정각에서 멈춰 있었다.'",
      clue2Text: "찢어진 초대장: '고서고 금고 문양은 검은 까마귀 인장과 짝을 이룬다.'",
      riddleAnswer: "7시 정각 + 검은 까마귀 인장",
      riddleWrong: ["자정 12시 + 붉은 장미", "새벽 4시 + 은빛 촛대"],
    },
    {
      id: "gothic_crypt",
      map1Scene: "gothic:graveyard", map1Name: "안개 묘지",
      map2Scene: "gothic:chapel", map2Name: "폐쇄 예배당",
      uiLook: "haunted",
      defaultTitle: "종탑 아래의 유언장",
      subtitle: "묘비에 새겨진 두 조각의 진실을 이어라",
      opening: ["자정마다 멈춘 종탑에서 알 수 없는 종소리가 울려 퍼진다.", "묘지에 흩어진 단서를 모아 폐쇄된 예배당의 비밀을 밝혀라."],
      heroName: "노아", heroTitle: "기록 보관관", heroSheet: "actor2", heroIndex: 0,
      mentorName: "묘지기 올리버", mentorSheet: "people1", mentorIndex: 6, mentorAsk: "예배당 봉인은 두 단서를 모두 확인해야 열립니다. 묘지부터 조사해 보시지요.",
      mentorAccept: "잘 부탁드리네. 빛나는 비석 두 곳을 살핀 뒤 예배당 봉인석으로 가 보시게.",
      mentorWait: "안개가 짙으니 서두르지 말고 묘지를 먼저 둘러보시게.",
      shopName: "묘지기 창고", bossName: "종탑 원령", bossTaunt: "멈춘 종소리의 진실을 감당할 수 있겠느냐!", bossSkillId: "skill_dark",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 2, bossBattleMonsterId: "generated-enemy-banshee-wail", troopName: "종탑의 망령",
      battleBg: "battle-scenery-tomb",
      endingName: "멈춘 종탑의 진실", endingText: "예배당의 숨겨진 유언장이 발견되며 오랫동안 떠돌던 소문이 마침내 끝났다.",
      clue1Text: "이끼 낀 묘비명: '종탑이 멈춘 해는 1894년 겨울, 마지막 종지기의 기일이다.'",
      clue2Text: "녹슨 청동 열쇠표: '성가대 석상 아래 동쪽 제단에 유언을 봉인했다.'",
      riddleAnswer: "1894년 겨울 + 동쪽 성가대 제단",
      riddleWrong: ["1912년 가을 + 서쪽 지하실", "1840년 봄 + 북쪽 종탑 계단"],
    },
    {
      id: "wizarding",
      map1Scene: "wizarding:shared", map1Name: "마법 학교 중정",
      map2Scene: "wizarding:library", map2Name: "별빛 도서관",
      uiLook: "gilded",
      defaultTitle: "사라진 마도서의 수수께끼",
      subtitle: "별빛 도서관의 금지 서가를 열어라",
      opening: ["시험 전날 밤, 마법 학교의 핵심 마도서가 흔적도 없이 사라졌다.", "중정에 남은 단서를 추적해 별빛 도서관의 암호를 해독하라."],
      heroName: "엘라", heroTitle: "견습 마법사", heroSheet: "actor1", heroIndex: 5,
      mentorName: "사서 교수", mentorSheet: "people1", mentorIndex: 1, mentorAsk: "별빛 도서관의 봉인이 잠겼단다. 중정에서 마력 단서 두 개를 찾아오렴.",
      mentorAccept: "기특하구나! 중정의 빛나는 두 지점을 살핀 뒤 도서관 봉인석으로 가 보렴.",
      mentorWait: "괜찮단다. 중정을 천천히 둘러보고 준비되면 다시 말을 걸어 주렴.",
      shopName: "기숙사 매점", bossName: "폭주 마도서", bossTaunt: "금지된 주문의 장을 넘긴 대가를 치러라!", bossSkillId: "skill_arcane_bolt",
      bossFieldSheet: "tex_easyrpg_charset_monster1", bossFieldIndex: 6, bossBattleMonsterId: "generated-enemy-cursed-grimoire", troopName: "폭주한 마도서",
      battleBg: "battle-scenery-tomb",
      endingName: "되찾은 별빛 마도서", endingText: "엘라의 추리로 사라진 마도서가 제자리를 찾았고 학교는 다시 평온해졌다.",
      clue1Text: "별자리 메모: '금지 서가는 청금석 별자리(오리온)가 뜰 때만 반응한다.'",
      clue2Text: "잉크 얼룩 쪽지: '주문 첫 구절은 루멘-아스트라(별빛의 개문)다.'",
      riddleAnswer: "오리온 별자리 + 루멘-아스트라",
      riddleWrong: ["카시오페이아 + 이그니스-노바", "큰곰자리 + 녹스-실렌시오"],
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
      heroName: "카이", heroTitle: "황무지 수색대원", heroSheet: "actor2", heroIndex: 0,
      mentorName: "거점 대장 마크", mentorSheet: "people1", mentorIndex: 2, mentorAsk: "폐허 도시의 중계기가 살아 있어. 모래폭풍이 덮치기 전 180초 안에 비콘을 켜 줘!",
      mentorAccept: "무선 연결 완료! 비상 크레딧 90G를 넘길 테니 폐허 고속도로의 전력 코어를 회수해 줘.",
      mentorWait: "고철 보급상에서 구급 키트를 먼저 챙겨 두는 게 좋을 거야.",
      shopName: "고철 보급상", bossName: "폭주 정찰 드론", bossTaunt: "[경고] 미인가 침입자 감지. 고전압 제압 프로토콜 가동!", bossSkillId: "skill_thunder",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-cyber-drone",
      minionName: "폐허 습격자", minionMonsterId: "generated-enemy-cyber-punk",
      troopName: "폐허 감시 기동대",
      battleBg: "battle-scenery-brick-street",
      endingName: "가동된 구조 신호", endingText: "폐허 위로 푸른 구조 신호탄이 솟아오르며 정착지에 새로운 희망이 켜졌다.",
    },
    {
      id: "sf_station",
      map1Scene: "sf_station:station", map1Name: "오르빗 정거장 로비",
      map2Scene: "sf_station:moonbase", map2Name: "달 표면 기지",
      uiLook: "terminal",
      defaultTitle: "오르빗 섹터 9 탈출",
      subtitle: "산소 고갈 전 달 기지 보안 코어를 차단하라",
      opening: ["경보음과 함께 오르빗 정거장의 자동 항법 AI가 격리 모드를 발동했다.", "180초 안에 달 표면 기지의 보조 전력을 복구하고 보안 코어를 정지시켜라."],
      heroName: "레이", heroTitle: "정비 엔지니어", heroSheet: "actor2", heroIndex: 1,
      mentorName: "관제사 윤", mentorSheet: "people1", mentorIndex: 2, mentorAsk: "달 기지 산소 잔량이 3분뿐입니다. 지금 격리 구역으로 내려가 보안 코어를 끊어 주십시오!",
      mentorAccept: "[무선 동기화 완료] 비상 칩과 90G를 전송했습니다. 달 기지 전력 노드를 먼저 확보하세요!",
      mentorWait: "자동 보급기에서 비상 회복제를 챙긴 뒤 출발하시기 바랍니다.",
      shopName: "자동 보급기", bossName: "보안 코어 센티넬", bossTaunt: "[SYSTEM] 격리 구역 이탈 시도를 차단합니다. 드론 편대 동시 타격 개시.", bossSkillId: "skill_thunder",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-security-bot",
      minionName: "경비 드론", minionMonsterId: "generated-enemy-cyber-drone",
      troopName: "달 기지 보안 편대",
      battleBg: "battle-scenery-station",
      endingName: "궤도 탈출 성공", endingText: "카운트다운 0초 직전 보안 격리가 해제되고 비상 셔틀이 푸른 행성을 향해 이륙했다.",
    },
    {
      id: "occult_zombie",
      map1Scene: "occult_zombie:quarantine_district", map1Name: "봉쇄 격리구역",
      map2Scene: "occult_zombie:shaman_cursed_village", map2Name: "당산나무 신당 마을",
      uiLook: "haunted",
      defaultTitle: "봉쇄구역과 당산의 부적",
      subtitle: "붉은 안개가 번지기 전에 근원을 끊어라",
      opening: ["원인 불명의 검은 안개가 도심 격리구역을 집어삼키기 시작했다.", "자정이 넘기 전 당산나무 마을에 남은 저주의 근원을 정화하고 탈출하라."],
      heroName: "지훈", heroTitle: "야간 구조대원", heroSheet: "actor2", heroIndex: 0,
      mentorName: "통제소 반장", mentorSheet: "people1", mentorIndex: 2, mentorAsk: "안개가 3분 안에 방역선을 넘어와! 당산나무 마을로 돌파해 부적 단말을 회수해 줘!",
      mentorAccept: "[무선 채널 4] 비상금 90G와 신호기를 보냈다. 신당 마을로 진입 즉시 카운트다운이 시작된다!",
      mentorWait: "비상 구호소에서 구급약을 넉넉히 챙겨 두는 편이 안전할 거야.",
      shopName: "비상 구호소", bossName: "원혼 강시", bossTaunt: "당산의 금기를 깬 산 자여... 검은 안개 속으로 꺼져라!", bossSkillId: "skill_dark",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 2, bossBattleMonsterId: "generated-enemy-jiangshi",
      minionName: "묘지 망자", minionMonsterId: "generated-enemy-grave-ghoul",
      troopName: "당산의 원혼 무리",
      battleBg: "battle-scenery-swamp",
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
      subtitle: "동료와 함께 하늘섬 신전의 수호자를 시험하라",
      opening: ["구름 바다 위에 떠 있는 구름나루 마을의 부유석이 빛을 잃어 가고 있다.", "정비사 리오와 함께 바람의 공중 신전으로 건너가 성유물을 되살려라."],
      heroName: "소라", heroTitle: "비공정 항해사", heroSheet: "actor2", heroIndex: 5,
      companion: { name: "리오", title: "비공정 기사", sheet: "actor2", index: 7, joinLine: "소라, 혼자 보내진 않겠어! 바람 신전까지 내가 옆에서 엄호할게!" },
      mentorName: "장로 미르", mentorSheet: "people1", mentorIndex: 6, mentorAsk: "공중 신전의 수호자를 쓰러뜨려야 부유석이 다시 떠오르네. 리오와 함께 다녀오겠나?",
      mentorAccept: "고맙네! 기사 리오가 자네 파티에 합류할 걸세. 신전의 바람 제단에서 축복을 받고 결전하게!",
      mentorWait: "구름나루 잡화점에서 채비를 마친 뒤 출발해도 늦지 않네.",
      shopName: "구름나루 잡화점", bossName: "천공 그리핀", bossTaunt: "구름 위의 성유물을 시험할 자격이 있는지 질풍으로 가려 보겠다!", bossSkillId: "skill_wind",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 5, bossBattleMonsterId: "generated-enemy-griffin-sky",
      minionName: "질풍 매", minionMonsterId: "generated-enemy-bird-hawk",
      troopName: "바람 신전의 수호 편대",
      battleBg: "battle-scenery-sky-shrine",
      endingName: "다시 떠오른 구름나루", endingText: "소라와 리오가 성유물을 되살리자 구름나루 마을이 푸른 하늘 위로 힘차게 솟아올랐다.",
    },
    {
      id: "murim_wuxia",
      map1Scene: "murim_wuxia:jianghu_town", map1Name: "청풍 객잔 거리",
      map2Scene: "murim_wuxia:sect_mountain", map2Name: "천산 명문 본산",
      uiLook: "ink-night",
      defaultTitle: "청풍 객잔과 천산 비급",
      subtitle: "사매와 함께 강호 제일의 비급에 도전하라",
      opening: ["강호 제일의 무공 비급이 천산 본산에 나타났다는 소문이 퍼졌다.", "사매 연화와 합공을 맞춰 천산 본산의 수문장들과 일전을 겨뤄라."],
      heroName: "백운", heroTitle: "청풍 문하생", heroSheet: "actor3", heroIndex: 1,
      companion: { name: "연화", title: "청풍 사매", sheet: "actor2", index: 5, joinLine: "사형, 천산 비무는 혼자는 위험해요. 저도 검을 보태겠어요!" },
      mentorName: "객잔 주인 장씨", mentorSheet: "people1", mentorIndex: 4, mentorAsk: "천산 본산의 수문장이 무림인을 시험하고 있소. 연화 소저와 함께 올라가 보시게!",
      mentorAccept: "호쾌하군! 연화 소저가 동행할 테니 본산의 비석 제단에서 내공을 가다듬고 도전하게!",
      mentorWait: "객잔 행상에게 금창약 몇 첩 챙겨 두면 큰 도움이 될 걸세.",
      shopName: "객잔 행상", bossName: "천산 수문 장로", bossTaunt: "천산 비급을 탐하는 젊은 협객들이여, 내 질풍검을 받아 보아라!", bossSkillId: "skill_wind",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 2, bossBattleMonsterId: "generated-enemy-assassin",
      minionName: "천산 호법", minionMonsterId: "generated-enemy-baram-bandit",
      troopName: "천산 본산 수문대",
      battleBg: "battle-scenery-edo-town",
      endingName: "강호의 새 이름", endingText: "천산의 시험을 함께 돌파한 백운과 연화의 이름이 강호 전역에 드높이 울려 퍼졌다.",
    },
    {
      id: "prehistoric",
      map1Scene: "prehistoric:village", map1Name: "불꽃 부족 마을",
      map2Scene: "prehistoric:volcano", map2Name: "붉은 화산 지대",
      uiLook: "storybook",
      defaultTitle: "불꽃 부족과 화산의 포효",
      subtitle: "원시의 화산 너머 부족의 불씨를 지켜라",
      opening: ["붉은 화산이 거칠게 울부짖으며 부족 마을의 사냥터가 흔들리고 있다.", "사냥꾼 카야와 힘을 합쳐 깨어난 원시 야수를 물리치고 부족을 구하라."],
      heroName: "타르", heroTitle: "부족 사냥꾼", heroSheet: "actor2", heroIndex: 4,
      companion: { name: "카야", title: "불꽃 궁수", sheet: "actor2", index: 3, joinLine: "타르, 화산 야수는 협공이 필요해! 내 화살로 등을 지킬게!" },
      mentorName: "족장 바루", mentorSheet: "people1", mentorIndex: 4, mentorAsk: "붉은 화산의 야수가 날뛰고 있다. 카야와 함께 화산으로 떠나거라!",
      mentorAccept: "용맹하구나! 카야가 동행할 테니 화산의 토템 제단에서 불씨의 축복을 받고 싸우거라!",
      mentorWait: "부족 교환대에서 약초를 충분히 챙긴 뒤 출발하거라.",
      shopName: "부족 교환대", bossName: "화산 갑주 야수", bossTaunt: "크아아악! 뜨거운 용암의 대지를 침범한 사냥꾼들을 불태워 주마!", bossSkillId: "skill_fire",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 5, bossBattleMonsterId: "generated-enemy-triceratops",
      minionName: "화염 지네", minionMonsterId: "generated-enemy-centipede-fire",
      troopName: "붉은 화산의 원시 무리",
      battleBg: "battle-scenery-volcano",
      endingName: "평온해진 원시의 대지", endingText: "화산의 포효가 잦아들고 불꽃 부족 마을에 풍요로운 사냥의 계절이 돌아왔다.",
    },
  ],
  heist: [
    {
      id: "steampunk_city",
      map1Scene: "steampunk_city:street", map1Name: "황동 시계탑 거리",
      map2Scene: "steampunk_city:industrial", map2Name: "제국 중앙 금고동",
      uiLook: "gilded",
      defaultTitle: "황동 시계탑 금고 강탈",
      subtitle: "경보를 피해 암호 금고를 열고 태엽 설계도를 탈취하라",
      opening: ["증기 제국의 중앙 금고에 금지된 영구 태엽 설계도가 봉인되었다.", "브로커에게 금고 암호를 입수해 경비 병력을 뚫고 설계도를 손에 넣어라."],
      heroName: "빈센트", heroTitle: "괴도 엔지니어", heroSheet: "actor3", heroIndex: 2,
      mentorName: "정보상 로이드", mentorSheet: "people2", mentorIndex: 0,
      mentorAsk: "제국 중앙 금고 암호가 필요하지? 정보비 대신 설계도 지분을 나누면 3자리 코드를 넘겨주지.",
      mentorAccept: "거래 성립이야. 금고 키패드 암호는 [ 4 1 7 ]이다. 조용히 빼내든, 정면 돌파하든 자네 몫이야.",
      mentorWait: "암시장 상인에게 연막·회복약을 챙겨 둔 뒤 다시 속삭여 주게.",
      shopName: "증기 암시장", bossName: "태엽 중장 경비대장", bossTaunt: "[경보 울림] 침입자 포착! 제국 금고 경비대 전원 출동!", bossSkillId: "skill_thunder",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-clockwork-soldier",
      minionName: "화력 보병", minionMonsterId: "generated-enemy-furnace-trooper",
      troopName: "제국 중앙 금고 경비대",
      battleBg: "battle-scenery-boiler-room",
      endingName: "완벽한 무흔적 강탈", endingText: "단 한 번의 경보도 없이 태엽 설계도를 빼낸 빈센트는 증기 안개 속으로 유유히 사라졌다.",
      altEndingName: "폭발 속 대담한 탈출", altEndingText: "경비대를 정면으로 격파하고 설계도를 챙긴 빈센트의 이름은 제국 전역에 현상수배 전설로 남았다.",
      vaultCode: 417,
    },
    {
      id: "cyberpunk_city",
      map1Scene: "cyberpunk_city:neon_avenue", map1Name: "네온 아케이드 거리",
      map2Scene: "cyberpunk_city:megacorp_plaza", map2Name: "메가코프 보안 코어",
      uiLook: "terminal",
      defaultTitle: "네온 2099: 메가코프 잠입",
      subtitle: "보안 패스코드를 해킹해 기업의 기밀 코어를 탈취하라",
      opening: ["네온 빗속, 거대 기업 아라사카-K가 시민 기억 데이터를 중앙 서버에 가뒀다.", "픽서에게 패스코드를 받아 보안 코어에 잠입하고 데이터를 해방하라."],
      heroName: "제트", heroTitle: "넷러너 잠입자", heroSheet: "actor3", heroIndex: 3,
      mentorName: "픽서 닉스", mentorSheet: "people1", mentorIndex: 2,
      mentorAsk: "메가코프 보안 터미널 암호를 땄어. 잠입 의뢰를 수락하면 3자리 핀 코드를 바로 넘겨줄게.",
      mentorAccept: "수신 완료. 보안 키패드 코드는 [ 8 0 4 ]야. 경비 드론을 피할지 깨부술지는 네 판단에 맡긴다.",
      mentorWait: "뒷골목 리퍼닥 상점에서 부스터를 챙긴 뒤 다시 접속해.",
      shopName: "네온 암거래 상점", bossName: "사이버 집행관", bossTaunt: "[ALERT] 무단 접속 탐지. 치명적 진압 프로토콜 실행!", bossSkillId: "skill_thunder",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-cyber-enforcer",
      minionName: "경비 드론", minionMonsterId: "generated-enemy-cyber-drone",
      troopName: "메가코프 보안 진압대",
      battleBg: "battle-scenery-station",
      endingName: "유령 넷러너의 승리", endingText: "흔적 하나 남기지 않고 기밀 코어를 해방한 제트는 네온 밤거리로 모습을 감췄다.",
      altEndingName: "정면 돌파 해커 전설", altEndingText: "진압대를 완파하고 서버를 폭파시킨 제트의 작전은 도시 전체의 전광판에 새겨졌다.",
      vaultCode: 804,
    },
  ],
  arena: [
    {
      id: "hunter_gate",
      map1Scene: "hunter_gate:guild_awakening_hq", map1Name: "헌터 협회 각성 로비",
      map2Scene: "hunter_gate:abyss_boss_raid", map2Name: "S급 심연 투기장",
      uiLook: "terminal",
      defaultTitle: "S급 헌터 승급 토너먼트",
      subtitle: "예선전과 챔피언전을 연파해 최강 각성자에 올라라",
      opening: ["대한헌터협회에서 1년에 단 한 번 열리는 S급 승급 토너먼트가 개막했다.", "스폰서 강철 무기를 지급받고 심연 투기장의 2연전을 제패하라!"],
      heroName: "진우", heroTitle: "A급 도전자", heroSheet: "actor4", heroIndex: 0,
      mentorName: "협회 중계관", mentorSheet: "people2", mentorIndex: 0,
      mentorAsk: "도전자 진우 선수! S급 승급 토너먼트에 출전하시겠습니까? 통과하면 강철 무기가 후원됩니다!",
      mentorAccept: "관중석이 들끓습니다! 후원 무기 강철 검을 장착했습니다! 지금 바로 S급 투기장으로 입장하십시오!",
      mentorWait: "협회 매점에서 회복약을 먼저 준비하고 오셔도 됩니다.",
      shopName: "협회 장비 매점", bossName: "심연 군주 사령관", bossTaunt: "A급 따위가 S급 투기장의 왕좌를 넘보다니, 전력을 보여라!", bossSkillId: "skill_fire",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 3, bossBattleMonsterId: "generated-enemy-fallen-commander",
      minionName: "심연 키메라", minionMonsterId: "generated-enemy-elder-chimera",
      qualifierName: "예선 문지기 골렘", qualifierMonsterId: "generated-enemy-bronze-golem",
      troopName: "S급 결승 챔피언 조",
      battleBg: "battle-scenery-volcano",
      endingName: "새로운 S급 챔피언", endingText: "예선과 결승을 모두 제패한 진우가 헌터 협회 사상 최연소 S급 챔피언 벨트를 들어 올렸다!",
    },
    {
      id: "murim_dojo",
      map1Scene: "murim_wuxia:jianghu_town", map1Name: "청풍 비무 접수처",
      map2Scene: "murim_wuxia:martial_dojo", map2Name: "천하제일 비무대",
      uiLook: "ink-night",
      defaultTitle: "천하제일 무림 비무대회",
      subtitle: "예선 고수와 천산 패왕을 꺾고 무림맹주에 올라라",
      opening: ["십 년 만에 열리는 천하제일 비무대회에 강호의 절정 고수들이 집결했다.", "후원 보검을 받아 들고 비무대의 연전을 제패해 무림 제일검을 증명하라!"],
      heroName: "청명", heroTitle: "화산 신예 검객", heroSheet: "actor3", heroIndex: 5,
      mentorName: "비무 진행 장로", mentorSheet: "people1", mentorIndex: 6,
      mentorAsk: "젊은 협객, 천하제일 비무대회에 출전할 텐가? 통과하면 명문 후원 보검을 하사하겠네!",
      mentorAccept: "장하구나! 명문 강철 보검을 내어 주었으니 천하제일 비무대로 올라 이름을 떨치게!",
      mentorWait: "객잔 행상에게 금창약을 챙겨 두고 다시 오게나.",
      shopName: "비무대 약방", bossName: "천산 암살 패왕", bossTaunt: "비무대 결승까지 올라온 패기는 가상하군. 목숨 걸고 덤벼라!", bossSkillId: "skill_wind",
      bossFieldSheet: "tex_easyrpg_charset_monster2", bossFieldIndex: 2, bossBattleMonsterId: "generated-enemy-assassin",
      minionName: "비무대 전투 마도사", minionMonsterId: "generated-enemy-battle-mage",
      qualifierName: "예선 도깨비 무사", qualifierMonsterId: "generated-enemy-baram-dokkaebi",
      troopName: "비무대 결승 패왕 조",
      battleBg: "battle-scenery-edo-town",
      endingName: "천하제일 검의 탄생", endingText: "비무대의 모든 고수를 꺾은 청명에게 강호 무림이 일제히 경의를 표했다.",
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
  const hasOverheadPropAt = (x: number, y: number): boolean => {
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
    const idx = y * map.width + x;
    const u1 = map.upperTiles?.[idx] ?? -1;
    const uo = map.upperOverlayTiles?.[idx] ?? -1;
    return u1 >= 0 || uo >= 0;
  };
  const hasAdjacentUpperProp = (c: { x: number; y: number }): boolean =>
    hasOverheadPropAt(c.x, c.y + 1)
    || hasOverheadPropAt(c.x, c.y - 1)
    || hasOverheadPropAt(c.x + 1, c.y)
    || hasOverheadPropAt(c.x - 1, c.y);
  const openNeighbors = (c: { x: number; y: number }): number => {
    let n = 0;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = c.x + dx;
      const ny = c.y + dy;
      if (nx >= 1 && ny >= 1 && nx < map.width - 1 && ny < map.height - 1 && isPassable(project, map, nx, ny)) n++;
    }
    return n;
  };
  // 상층 소품(제단 테이블·노점·정원 돌·기둥) 위나 바로 뒤(인접 칸)를 피해 사방이 트인 광장 칸을 최우선 배치한다.
  free.sort((a, b) => {
    const propDiff = Number(hasOverheadPropAt(a.x, a.y)) - Number(hasOverheadPropAt(b.x, b.y));
    if (propDiff !== 0) return propDiff;
    const adjPropDiff = Number(hasAdjacentUpperProp(a)) - Number(hasAdjacentUpperProp(b));
    if (adjPropDiff !== 0) return adjPropDiff;
    const openDiff = Number(openNeighbors(b) >= 4) - Number(openNeighbors(a) >= 4);
    if (openDiff !== 0) return openDiff;
    return Math.hypot(a.x - cx, a.y - cy) - Math.hypot(b.x - cx, b.y - cy);
  });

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
    heroName: "마르코", heroTitle: "항해사", heroSheet: "actor2", heroIndex: 0,
    mentorName: "항해장 브라운",
    mentorSheet: "people1",
    mentorIndex: 4,
    mentorAsk: useIndoorShip
      ? "선실 아래쪽에서 수상한 놈들이 반란을 일으켰다! 갑판에서 채비를 마치고 내려가 주겠나?"
      : "저 너머 유령 암초에 보물이 잠들어 있네! 갑판 보급을 챙겨 함께 출항하겠나?",
    mentorAccept: useIndoorShip
      ? "좋아, 믿음직하군! 함포 준비를 마쳤으니 바로 선실로 내려가 반란을 진압해 주게!"
      : "역시 훌륭한 항해사야! 돛을 올렸으니 유령 난파선 섬으로 출항하자!",
    mentorWait: "선상 보급고에서 물약을 넉넉히 챙겨 두는 편이 안전하네.",
    shopName: "선상 보급고",
    bossName: shipStyle === "ghost" ? "유령 선장" : shipStyle === "navy" ? "반란 포격 대장" : "해적 두목",
    bossTaunt: shipStyle === "ghost"
      ? "푸른 안개 바다에 발을 들인 산 자여, 영원한 선원이 되어라!"
      : "이 배의 주인은 나다! 칼을 빼 들 각오는 되었나!",
    bossSkillId: shipStyle === "ghost" ? "skill_water" : "skill_sword_slash",
    bossFieldSheet: shipStyle === "ghost" ? "tex_easyrpg_charset_monster1" : "tex_easyrpg_charset_monster2",
    bossFieldIndex: shipStyle === "ghost" ? 4 : 3,
    bossBattleMonsterId: shipStyle === "ghost"
      ? "generated-enemy-ghost-captain"
      : shipStyle === "navy" || shipStyle === "boarding"
        ? "generated-enemy-pirate-gunner"
        : "generated-enemy-corsair-raider",
    minionName: shipStyle === "ghost" ? "저주받은 수병" : "갑판 해적",
    minionMonsterId: "generated-enemy-corsair-raider",
    troopName: `${styleKo} 선단 결전`,
    battleBg: useIndoorShip
      ? (shipStyle === "ghost" ? "battle-scenery-tomb" : "battle-scenery-boiler-room")
      : "battle-scenery-beach",
    endingName: shipStyle === "ghost" ? "해방된 유령선" : "바다를 제패한 항해",
    endingText: shipStyle === "ghost"
      ? `${styleKo}의 저주가 풀리고 묶여 있던 선원들의 영혼이 푸른 새벽빛 속으로 안식을 찾았다.`
      : `${styleKo}의 항해가 승리로 끝나며, 수평선 너머로 황금빛 새벽이 떠올랐다.`,
    altEndingName: "황금 함대의 주인",
    altEndingText: `${styleKo}의 보물 창고를 손에 넣은 마르코의 이름이 일곱 바다에 전설로 남았다.`,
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

    // 3. 주인공 · 동료 · 아이템 · 적(2~3종) · 트룹 · 스위치 · 변수 · 엔딩(분기 포함)
    // EasyRPG Faceset 실물 매핑: Actor1(00~07=actor1, 08~15=actor2), Actor2(00~07=actor3, 08~15=actor4).
    const actorFaceFor = (sheet: "actor1" | "actor2" | "actor3" | "actor4", idx: number): string => {
      const i = idx % 8;
      if (sheet === "actor1") return `easyrpg-faceset-actor1-${String(i).padStart(2, "0")}`;
      if (sheet === "actor2") return `easyrpg-faceset-actor1-${String(8 + i).padStart(2, "0")}`;
      if (sheet === "actor3") return `easyrpg-faceset-actor2-${String(i).padStart(2, "0")}`;
      return `easyrpg-faceset-actor2-${String(8 + i).padStart(2, "0")}`;
    };
    const peopleFaceFor = (sheet: "people1" | "people2" | "people3" | "people4" | "people5", idx: number): string => {
      const fSheet = sheet === "people1" || sheet === "people2" ? sheet : "people1";
      return `easyrpg-faceset-${fSheet}-${String(idx % 8).padStart(2, "0")}`;
    };

    const hero = draft.database.actors[0];
    if (hero) {
      hero.name = typeof args.heroName === "string" && args.heroName.trim() ? args.heroName.trim() : bp.heroName;
      hero.nickname = bp.heroTitle;
      const hSheet = bp.heroSheet ?? "actor1";
      const hIdx = bp.heroIndex % 8;
      hero.characterResourceId = `easyrpg-charset-${hSheet}`;
      hero.characterIndex = hIdx;
      hero.battleCharacterResourceId = bp.heroBattleOverride ?? `charset-battler-${hSheet}-${hIdx}`;
      hero.faceResourceId = actorFaceFor(hSheet, hIdx);
    }

    const companionActor = bp.companion ? draft.database.actors[1] : undefined;
    if (companionActor && bp.companion) {
      companionActor.name = bp.companion.name;
      companionActor.nickname = bp.companion.title;
      const cIdx = bp.companion.index % 8;
      companionActor.characterResourceId = `easyrpg-charset-${bp.companion.sheet}`;
      companionActor.characterIndex = cIdx;
      companionActor.battleCharacterResourceId = `charset-battler-${bp.companion.sheet}-${cIdx}`;
      companionActor.faceResourceId = actorFaceFor(bp.companion.sheet, cIdx);
    }

    const firstItem = draft.database.items[0];
    const etherItem = draft.database.items.find((it) => it.id === "item_ether") ?? firstItem;
    const ironSword = draft.database.equipment.find((eq) => eq.id === "equip_iron_sword");
    const steelSword = draft.database.equipment.find((eq) => eq.id === "equip_steel_sword") ?? ironSword;
    const enemy = draft.database.enemies[0];
    if (enemy) {
      enemy.name = bp.bossName;
      enemy.monsterResourceId = bp.bossBattleMonsterId;
      // 1타 즉사(maxHp=46) 방지 + 세계관 전용 보스 스킬 부여(기본 슬라임 산성 침 상속 제거)
      enemy.stats = { ...enemy.stats, maxHp: 165, maxMp: 60, attack: 13, defense: 6 };
      enemy.rewards = { ...enemy.rewards, exp: 45, gold: 90 };
      const hasBossSkill = draft.database.skills.some((s) => s.id === bp.bossSkillId);
      enemy.actions = [
        {
          skillId: "skill_attack",
          priority: 6,
          condition: { kind: "always" },
          switchOnAfterAction: { enabled: false },
          switchOffAfterAction: { enabled: false },
        },
        ...(hasBossSkill
          ? [{
              skillId: bp.bossSkillId,
              priority: 9,
              condition: { kind: "always" as const },
              switchOnAfterAction: { enabled: false },
              switchOffAfterAction: { enabled: false },
            }]
          : []),
      ];
    }
    const minion = bp.minionMonsterId ? draft.database.enemies[1] : undefined;
    if (minion && bp.minionMonsterId) {
      minion.name = bp.minionName ?? "호위 병력";
      minion.monsterResourceId = bp.minionMonsterId;
      minion.stats = { ...minion.stats, maxHp: 85, maxMp: 30, attack: 9, defense: 4 };
      minion.rewards = { ...minion.rewards, exp: 20, gold: 40 };
      minion.actions = [
        {
          skillId: "skill_attack",
          priority: 8,
          condition: { kind: "always" },
          switchOnAfterAction: { enabled: false },
          switchOffAfterAction: { enabled: false },
        },
      ];
    }
    const troop = draft.database.troops[0];
    if (troop && enemy) {
      troop.name = bp.troopName;
      troop.previewBackgroundResourceId = bp.battleBg;
      troop.members = minion
        ? [
            { enemyId: enemy.id, x: 158, y: 118 },
            { enemyId: minion.id, x: 96, y: 150 },
          ]
        : [{ enemyId: enemy.id, x: 160, y: 120 }];
    }
    const qualifierEnemy = bp.qualifierMonsterId ? draft.database.enemies[2] : undefined;
    if (qualifierEnemy && bp.qualifierMonsterId) {
      qualifierEnemy.name = bp.qualifierName ?? "예선 문지기";
      qualifierEnemy.monsterResourceId = bp.qualifierMonsterId;
      qualifierEnemy.stats = { ...qualifierEnemy.stats, maxHp: 110, maxMp: 30, attack: 11, defense: 5 };
      qualifierEnemy.rewards = { ...qualifierEnemy.rewards, exp: 30, gold: 60 };
      qualifierEnemy.actions = [
        {
          skillId: "skill_attack",
          priority: 8,
          condition: { kind: "always" },
          switchOnAfterAction: { enabled: false },
          switchOffAfterAction: { enabled: false },
        },
      ];
    }
    const qualifierTroop = qualifierEnemy ? draft.database.troops[1] : undefined;
    if (qualifierTroop && qualifierEnemy) {
      qualifierTroop.name = `${bp.qualifierName ?? "예선"} 결투`;
      qualifierTroop.previewBackgroundResourceId = bp.battleBg;
      qualifierTroop.members = [{ enemyId: qualifierEnemy.id, x: 150, y: 128 }];
    }

    if (draft.switches[0]) draft.switches[0].name = "메인 의뢰 수락";
    if (draft.switches[1]) draft.switches[1].name = genre === "mystery" ? "단서 1 확보" : "보스 격파";
    if (draft.switches[2]) draft.switches[2].name = genre === "expedition" ? "성소 축복" : "단서 2 확보";
    if (draft.variables[0]) draft.variables[0].name = genre === "survival" ? "복구 전력 노드" : "수집 단서 수";

    const endingId = `end_qg_${genre.replace(/-/g, "_")}`;
    const altEndingId = `${endingId}_alt`;
    draft.endings = [
      {
        id: endingId,
        name: bp.endingName,
        conditions: [],
        priority: 1,
        presentation: { backgroundResourceId: `map-view:${map1Id}` },
        epilogue: [{ kind: "text", body: bp.endingText }],
      },
      ...(bp.altEndingName && bp.altEndingText
        ? [{
            id: altEndingId,
            name: bp.altEndingName,
            conditions: [],
            priority: 2,
            presentation: { backgroundResourceId: `map-view:${map2Id}` },
            epilogue: [{ kind: "text", body: bp.altEndingText }],
          }]
        : []),
    ];

    // 4. 통행 검증된 이벤트 배치(100% isPassable + 최대 연결 덩이 + 3칸 간격)
    const s1 = findPassableSpots(draft, map1, 6);
    const s2 = findPassableSpots(draft, map2, 5);
    draft.startPos = { x: s1[0]!.x, y: s1[0]!.y };

    const sw0 = draft.switches[0]?.id ?? "sw_0001";
    const sw1 = draft.switches[1]?.id ?? "sw_0002";
    const sw2 = draft.switches[2]?.id ?? "sw_0003";
    const var0 = draft.variables[0]?.id ?? "var_0001";
    const itemId = firstItem?.id ?? "item_potion";
    const etherId = etherItem?.id ?? itemId;
    const heroFace = hero?.faceResourceId;
    const companionFace = companionActor?.faceResourceId;
    const setFace = (resourceId: string): Command => ({
      kind: "changeFace",
      resourceId,
      presentation: "face",
      position: "left",
      flipHorizontally: false,
    });
    const CLEAR_FACE: Command = { kind: "changeFace", resourceId: "", position: "left", flipHorizontally: false };

    const mentorSheet = bp.mentorSheet ?? "people1";
    const mentorIdx = bp.mentorIndex % 8;
    const mentorCharset = `tex_easyrpg_charset_${mentorSheet}`;
    const mentorFace = peopleFaceFor(mentorSheet, mentorIdx);

    if (genre === "mystery") {
      // 추리 장르: 안내인(선택지+초상화) + 단서 2개(스위치/변수) + 2페이지 봉인석 포털(독립 실내 공중문 방지) + 수수께끼 엔딩
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "의뢰", mentorCharset, mentorIdx, [
            setFace(mentorFace),
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk },
            {
              kind: "choices",
              prompt: "조사를 시작할까?",
              options: [
                {
                  text: "단서를 찾아보겠다",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorAccept },
                    CLEAR_FACE,
                  ],
                },
                {
                  text: "잠시 둘러본다",
                  branch: [
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorWait },
                    CLEAR_FACE,
                  ],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_clue1", "첫 번째 단서", s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_clue1_p1", "미조사", "tex_easyrpg_charset_object2", 0, [
            { kind: "text", body: bp.clue1Text ?? "낡은 일기장: '첫 번째 열쇠는 황혼의 종소리(3시)를 가리킨다.'" },
            { kind: "setSwitch", switchId: sw1, value: true },
            { kind: "setVariable", variableId: var0, op: "+=", value: 1 },
          ], { direction: "down" }),
          charPage("ev_qg_clue1_p2", "조사 완료", "tex_easyrpg_charset_object2", 0, [
            { kind: "text", body: `이미 확인한 단서다. ${bp.clue1Text ?? "'황혼의 종소리(3시)'"}` },
          ], { direction: "up", conditions: [{ kind: "switch", switchId: sw1, value: true }] }),
        ]),
        makeEvent("ev_qg_clue2", "두 번째 단서", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_clue2_p1", "미조사", "tex_easyrpg_charset_object2", 1, [
            { kind: "text", body: bp.clue2Text ?? "봉인된 편지: '두 번째 열쇠는 별빛 나침반의 북극성이다.'" },
            { kind: "setSwitch", switchId: sw2, value: true },
            { kind: "setVariable", variableId: var0, op: "+=", value: 1 },
          ], { direction: "down" }),
          charPage("ev_qg_clue2_p2", "조사 완료", "tex_easyrpg_charset_object2", 1, [
            { kind: "text", body: `이미 확인한 단서다. ${bp.clue2Text ?? "'별빛 나침반의 북극성'"}` },
          ], { direction: "up", conditions: [{ kind: "switch", switchId: sw2, value: true }] }),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 봉인석`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_locked", "봉인", "tex_easyrpg_charset_object2", 3, [
            { kind: "text", body: "단단히 잠겨 있는 봉인석이다. 주변에서 단서 두 개를 모두 찾아야 열릴 것 같다." },
          ], { direction: "down" }),
          charPage("ev_qg_portal_open", "해제", "tex_easyrpg_charset_object2", 3, [
            { kind: "text", body: "두 단서의 봉인이 풀리며 빛의 통로가 열렸다. 안쪽으로 들어간다." },
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ], { direction: "up", conditions: [{ kind: "variable", variableId: var0, op: ">=", value: 2 }] }),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_portal_back", `${bp.map1Name} 복귀 진`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "복귀", "tex_easyrpg_charset_object2", 3, [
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
                  text: bp.riddleAnswer ?? "황혼의 종소리(3시) + 북극성",
                  branch: [
                    ...(heroFace ? [setFace(heroFace)] : []),
                    { kind: "text", speaker: hero?.name ?? bp.heroName, body: "정확해! 봉인이 풀리며 숨겨진 진실이 드러난다!" },
                    CLEAR_FACE,
                    { kind: "triggerEnding", endingId },
                  ],
                },
                {
                  text: bp.riddleWrong?.[0] ?? "한밤의 촛불 + 남십자성",
                  branch: [{ kind: "text", body: "틀렸다. 앞서 조사한 두 단서를 다시 떠올려 보자." }],
                },
                {
                  text: bp.riddleWrong?.[1] ?? "새벽의 안개 + 초승달",
                  branch: [{ kind: "text", body: "반응이 없다. 단서를 다시 확인하자." }],
                },
              ],
            } as Command,
          ], { direction: "down" }),
        ]),
      ];
    } else if (genre === "survival") {
      // 생존 장르 전용 구조: 무선 브리핑 + 기술 보급관(비중복 people2:0) + 180초 실시간 카운트다운 HUD + 전력 코어 회수 단말 + 2인 경비 편대 습격
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "비상 브리핑", mentorCharset, mentorIdx, [
            setFace(mentorFace),
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk, context: "radio" },
            {
              kind: "choices",
              prompt: "격리 구역으로 출동할까?",
              options: [
                {
                  text: "카운트다운 내 돌파한다!",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "changeGold", op: "+=", amount: 90 },
                    { kind: "changeItem", itemId, op: "+=", amount: 2 },
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorAccept, context: "radio" },
                    CLEAR_FACE,
                  ],
                },
                {
                  text: "장비를 먼저 점검한다",
                  branch: [
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorWait },
                    CLEAR_FACE,
                  ],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_shop", bp.shopName, s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_shop_p1", "보급 단말", "tex_easyrpg_charset_people2", 0, [
            setFace("easyrpg-faceset-people2-00"),
            { kind: "text", speaker: "보급 담당관", body: "격리 구역 진입 전 구급 키트와 마력 셀을 확보해 두세요." },
            CLEAR_FACE,
            { kind: "shop", shopType: "normal", title: bp.shopName, itemIds: [itemId, etherId], allowSell: true } as Command,
          ]),
        ]),
        makeEvent("ev_qg_healer", "응급 치료실", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_healer_p1", "응급 회복", "tex_easyrpg_charset_people2", 1, [
            setFace("easyrpg-faceset-people2-01"),
            { kind: "text", speaker: "의무관", body: "바이탈 정상화 완료. 제한 시간 안에 무사히 복귀하세요." },
            CLEAR_FACE,
            { kind: "recoverAll" },
          ]),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 에어록`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_p1", "출격", "tex_easyrpg_charset_object2", 3, [
            { kind: "text", body: `[경보] ${bp.map2Name} 격리 해치 개방! 산소 타이머 180초 카운트다운 시작!`, context: "system" },
            { kind: "timer", action: "set", seconds: 180, timerId: "timer1" },
            { kind: "timer", action: "start", timerId: "timer1" },
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ], { direction: "up" }),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_timer_boot", "카운트다운 개시", 0, 0, [
          {
            id: "ev_qg_timer_p1",
            name: "타이머 시작",
            conditions: [],
            graphic: { transparent: true },
            animationType: "fixedGraphic",
            directionFix: true,
            trigger: { kind: "parallel" },
            priority: "below",
            overlapForbidden: false,
            movement: { type: "fixed", speed: 3, frequency: 3 },
            commands: [
              { kind: "timer", action: "set", seconds: 180, timerId: "timer1" },
              { kind: "timer", action: "start", timerId: "timer1" },
              { kind: "setSelfSwitch", key: "A", value: true },
            ],
          } as unknown as EventPage,
          {
            id: "ev_qg_timer_p2",
            name: "가동 중",
            conditions: [{ kind: "selfSwitch", key: "A", value: true }],
            graphic: { transparent: true },
            animationType: "fixedGraphic",
            directionFix: true,
            trigger: { kind: "action" },
            priority: "below",
            overlapForbidden: false,
            movement: { type: "fixed", speed: 3, frequency: 3 },
            commands: [],
          } as unknown as EventPage,
        ]),
        makeEvent("ev_qg_portal_back", `${bp.map1Name} 귀환 해치`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "귀환", "tex_easyrpg_charset_object2", 3, [
            { kind: "timer", action: "stop", timerId: "timer1" },
            { kind: "transfer", mapId: map1Id, x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
          ], { direction: "down" }),
        ]),
        makeEvent("ev_qg_chest", "비상 전력 노드", s2[2]!.x, s2[2]!.y, [
          charPage("ev_qg_chest_p1", "오프라인", "tex_easyrpg_charset_object2", 0, [
            { kind: "text", body: "[단말] 보조 전력 셀 회수 완료! 응급 키트 2개 확보 및 보안 방어막 약화!", context: "system" },
            { kind: "changeItem", itemId, op: "+=", amount: 2 },
            { kind: "setVariable", variableId: var0, op: "+=", value: 1 },
            { kind: "setSelfSwitch", key: "A", value: true },
          ], { direction: "down" }),
          charPage("ev_qg_chest_p2", "복구 완료", "tex_easyrpg_charset_object2", 0, [
            { kind: "text", body: "[단말] 보조 전력 노드는 이미 정상 가동 중이다.", context: "system" },
          ], { direction: "up", conditions: [{ kind: "selfSwitch", key: "A", value: true }] }),
        ]),
        makeEvent("ev_qg_boss", bp.bossName, s2[3]!.x, s2[3]!.y, [
          charPage("ev_qg_boss_p1", "보안 차단", bp.bossFieldSheet, bp.bossFieldIndex, [
            { kind: "text", speaker: bp.bossName, body: bp.bossTaunt, context: "radio" },
            {
              kind: "battleProcessing",
              troopId: troop?.id ?? "troop_001",
              canEscape: true,
              canLose: false,
              branchOnResult: true,
              victoryBranch: [
                { kind: "timer", action: "stop", timerId: "timer1" },
                { kind: "setSwitch", switchId: sw1, value: true },
                ...(heroFace ? [setFace(heroFace)] : []),
                { kind: "text", speaker: hero?.name ?? bp.heroName, body: `${bp.bossName} 격파! 격리 잠금이 풀렸다, 지금 탈출한다!` },
                CLEAR_FACE,
                { kind: "triggerEnding", endingId },
              ],
              escapeBranch: [
                { kind: "text", body: "긴급 후퇴! 산소가 떨어지기 전에 전열을 가다듬자." },
              ],
            } as Command,
          ]),
        ]),
      ];
    } else if (genre === "expedition") {
      // 탐험 장르 전용 구조: 2인 동료 즉시 합류(changeParty -> 2인 파티 ESC/전투) + 성소 제단 축복 + 2인 수호 편대 결전
      const compJoinCmds: Command[] = companionActor && bp.companion
        ? [
            { kind: "changeParty", actorId: companionActor.id, action: "add" },
            ...(companionFace ? [setFace(companionFace)] : []),
            { kind: "text", speaker: bp.companion.name, body: bp.companion.joinLine },
            CLEAR_FACE,
          ]
        : [];
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "원정 편성", mentorCharset, mentorIdx, [
            setFace(mentorFace),
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk },
            {
              kind: "choices",
              prompt: "원정대를 편성할까?",
              options: [
                {
                  text: "동료와 함께 원정을 떠난다!",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "changeGold", op: "+=", amount: 150 },
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorAccept },
                    CLEAR_FACE,
                    ...compJoinCmds,
                  ],
                },
                {
                  text: "마을을 먼저 둘러본다",
                  branch: [
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorWait },
                    CLEAR_FACE,
                  ],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_shop", bp.shopName, s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_shop_p1", "원정 보급", "tex_easyrpg_charset_people2", 3, [
            setFace("easyrpg-faceset-people2-03"),
            { kind: "text", speaker: "원정 보급상", body: "둘이서 떠나는 원정이니 회복약과 마력약을 넉넉히 챙겨 가세요!" },
            CLEAR_FACE,
            { kind: "shop", shopType: "normal", title: bp.shopName, itemIds: [itemId, etherId], allowSell: true } as Command,
          ]),
        ]),
        makeEvent("ev_qg_healer", "야영 천막", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_healer_p1", "휴식", "tex_easyrpg_charset_people2", 2, [
            setFace("easyrpg-faceset-people2-02"),
            { kind: "text", speaker: "원정대 안내승", body: "출발 전 파티 전원의 기력을 온전히 회복시켜 드리겠소." },
            CLEAR_FACE,
            { kind: "recoverAll" },
          ]),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 출정`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_p1", "출정", "tex_easyrpg_charset_people1", 7, [
            setFace("easyrpg-faceset-people1-07"),
            { kind: "text", speaker: "원정 길잡이", body: `${bp.map2Name} 쪽 바람이 거세오. 조심해서 건너가시오!` },
            CLEAR_FACE,
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ]),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_portal_back", `${bp.map1Name} 귀환`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "귀환", "tex_easyrpg_charset_people1", 7, [
            { kind: "transfer", mapId: map1Id, x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
          ]),
        ]),
        makeEvent("ev_qg_chest", "고대 성유물 제단", s2[2]!.x, s2[2]!.y, [
          charPage("ev_qg_chest_p1", "축복", "tex_easyrpg_charset_object2", 2, [
            { kind: "text", body: "고대 제단이 은은히 공명한다! 파티 전원의 체력이 회복되고 마력약 2개를 얻었다!" },
            { kind: "recoverAll" },
            { kind: "changeItem", itemId: etherId, op: "+=", amount: 2 },
            { kind: "setSwitch", switchId: sw2, value: true },
            { kind: "setSelfSwitch", key: "A", value: true },
          ], { direction: "down" }),
          charPage("ev_qg_chest_p2", "공명 완료", "tex_easyrpg_charset_object2", 2, [
            { kind: "text", body: "제단의 온기가 아직 남아 있다. 이제 수호자와 맞설 차례다." },
          ], { direction: "up", conditions: [{ kind: "selfSwitch", key: "A", value: true }] }),
        ]),
        makeEvent("ev_qg_boss", bp.bossName, s2[3]!.x, s2[3]!.y, [
          charPage("ev_qg_boss_p1", "수호자 시험", bp.bossFieldSheet, bp.bossFieldIndex, [
            { kind: "text", speaker: bp.bossName, body: bp.bossTaunt },
            {
              kind: "battleProcessing",
              troopId: troop?.id ?? "troop_001",
              canEscape: true,
              canLose: false,
              branchOnResult: true,
              victoryBranch: [
                { kind: "setSwitch", switchId: sw1, value: true },
                ...(heroFace ? [setFace(heroFace)] : []),
                { kind: "text", speaker: hero?.name ?? bp.heroName, body: `${bp.bossName}의 시험을 통과했다! 성유물이 빛난다!` },
                CLEAR_FACE,
                { kind: "triggerEnding", endingId },
              ],
              escapeBranch: [
                { kind: "text", body: "잠시 숨을 고르고 제단에서 재정비한 뒤 다시 도전하자." },
              ],
            } as Command,
          ]),
        ]),
      ];
    } else if (genre === "voyage") {
      // 항해 장르 전용 구조: 선상 함포/사기 준비 + 갑판장/선의 + 2인 해적/유령 선단 결전 + 승리 후 2갈래 분기 엔딩(해방 vs 보물)
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "항해 지휘", mentorCharset, mentorIdx, [
            setFace(mentorFace),
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk },
            {
              kind: "choices",
              prompt: "선원들에게 어떤 명령을 내릴까?",
              options: [
                {
                  text: "함포를 장전하고 돌입한다!",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "changeGold", op: "+=", amount: 140 },
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorAccept },
                    CLEAR_FACE,
                  ],
                },
                {
                  text: "갑판 보급부터 확인한다",
                  branch: [
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorWait },
                    CLEAR_FACE,
                  ],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_shop", bp.shopName, s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_shop_p1", "선상 창고", "tex_easyrpg_charset_people1", 2, [
            setFace("easyrpg-faceset-people1-02"),
            { kind: "text", speaker: "갑판 보급장", body: "거친 파도엔 럼주 대신 회복약이 최고지! 필요한 만큼 챙겨 가라!" },
            CLEAR_FACE,
            { kind: "shop", shopType: "normal", title: bp.shopName, itemIds: [itemId, etherId], allowSell: true } as Command,
          ]),
        ]),
        makeEvent("ev_qg_healer", "선실 의무대", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_healer_p1", "선의", "tex_easyrpg_charset_people2", 1, [
            setFace("easyrpg-faceset-people2-01"),
            { kind: "text", speaker: "선상 의관", body: "뱃멀미와 상처를 깨끗이 손봐 두었소. 결전에 대비하시오." },
            CLEAR_FACE,
            { kind: "recoverAll" },
          ]),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 진입`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_p1", "이동", "tex_easyrpg_charset_people2", 0, [
            setFace("easyrpg-faceset-people2-00"),
            { kind: "text", speaker: "조타수", body: `키를 고정했습니다! ${bp.map2Name}(으)로 진입합니다!` },
            CLEAR_FACE,
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ]),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_portal_back", `${bp.map1Name} 갑판 복귀`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "복귀", "tex_easyrpg_charset_people2", 0, [
            { kind: "transfer", mapId: map1Id, x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
          ]),
        ]),
        makeEvent("ev_qg_chest", "선장의 밀수 화물함", s2[2]!.x, s2[2]!.y, [
          charPage("ev_qg_chest_p1", "봉인됨", "tex_easyrpg_charset_object1", 6, [
            { kind: "text", body: "녹슨 화물함을 비틀어 열자 은화 150G와 비상 회복약이 쏟아져 나왔다!" },
            { kind: "changeItem", itemId, op: "+=", amount: 2 },
            { kind: "changeGold", op: "+=", amount: 150 },
            { kind: "setSelfSwitch", key: "A", value: true },
          ], { direction: "down" }),
          charPage("ev_qg_chest_p2", "열림", "tex_easyrpg_charset_object1", 6, [
            { kind: "text", body: "화물함 바닥엔 젖은 해도 조각만 남아 있다." },
          ], { direction: "up", conditions: [{ kind: "selfSwitch", key: "A", value: true }] }),
        ]),
        makeEvent("ev_qg_boss", bp.bossName, s2[3]!.x, s2[3]!.y, [
          charPage("ev_qg_boss_p1", "선상 결전", bp.bossFieldSheet, bp.bossFieldIndex, [
            { kind: "text", speaker: bp.bossName, body: bp.bossTaunt },
            {
              kind: "battleProcessing",
              troopId: troop?.id ?? "troop_001",
              canEscape: true,
              canLose: false,
              branchOnResult: true,
              victoryBranch: [
                { kind: "setSwitch", switchId: sw1, value: true },
                ...(heroFace ? [setFace(heroFace)] : []),
                { kind: "text", speaker: hero?.name ?? bp.heroName, body: `${bp.bossName}을(를) 제압했다! 이 배의 운명을 어떻게 결정할까?` },
                CLEAR_FACE,
                ...(bp.altEndingName
                  ? [{
                      kind: "choices",
                      prompt: "승리 후 선택은?",
                      options: [
                        { text: "저주를 풀어 선원들을 해방한다", branch: [{ kind: "triggerEnding", endingId }] },
                        { text: "배의 황금 보물을 모두 차지한다", branch: [{ kind: "triggerEnding", endingId: altEndingId }] },
                      ],
                    } as Command]
                  : [{ kind: "triggerEnding", endingId } as Command]),
              ],
              escapeBranch: [
                { kind: "text", body: "갑판으로 물러났다. 화약을 다시 챙겨 도전하자." },
              ],
            } as Command,
          ]),
        ]),
      ];
    } else if (genre === "heist") {
      // 잠입 강탈 장르 전용 구조: 브로커 속삭임(whisper)으로 3자리 금고 코드 입수 + 맵2 키패드(inputNumber showPad) + 경비대 2인전 + 무흔적/돌파 분기 엔딩
      const code = bp.vaultCode ?? 417;
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "암호 거래", mentorCharset, mentorIdx, [
            setFace(mentorFace),
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk, context: "whisper" },
            {
              kind: "choices",
              prompt: "정보상과 거래할까?",
              options: [
                {
                  text: "설계도 지분을 약속하고 암호를 받는다",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "changeGold", op: "+=", amount: 80 },
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorAccept, context: "whisper" },
                    CLEAR_FACE,
                  ],
                },
                {
                  text: "암시장을 먼저 둘러본다",
                  branch: [
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorWait },
                    CLEAR_FACE,
                  ],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_shop", bp.shopName, s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_shop_p1", "암시장", "tex_easyrpg_charset_people2", 4, [
            setFace("easyrpg-faceset-people2-04"),
            { kind: "text", speaker: "암시장 상인", body: "경보가 울리면 정면 승부야. 비상 약품쯤은 챙겨 두라고." },
            CLEAR_FACE,
            { kind: "shop", shopType: "normal", title: bp.shopName, itemIds: [itemId, etherId], allowSell: true } as Command,
          ]),
        ]),
        makeEvent("ev_qg_healer", "은신처 아지트", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_healer_p1", "정비", "tex_easyrpg_charset_people1", 5, [
            setFace("easyrpg-faceset-people1-05"),
            { kind: "text", speaker: "작전 지원관", body: "침투 전에 컨디션을 최상으로 끌어올려 두었어." },
            CLEAR_FACE,
            { kind: "recoverAll" },
          ]),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 침투구`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_p1", "침투", "tex_easyrpg_charset_object2", 3, [
            { kind: "text", body: `환기구 격자를 열어 ${bp.map2Name} 보안 구역으로 잠입한다...`, context: "whisper" },
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ], { direction: "up" }),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_portal_back", `${bp.map1Name} 탈출구`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "탈출", "tex_easyrpg_charset_object2", 3, [
            { kind: "transfer", mapId: map1Id, x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
          ], { direction: "down" }),
        ]),
        makeEvent("ev_qg_chest", "중앙 금고 키패드", s2[2]!.x, s2[2]!.y, [
          charPage("ev_qg_vault_p1", "잠김", "tex_easyrpg_charset_object2", 0, [
            { kind: "text", body: `[보안 금고] 3자리 암호를 입력하십시오. (정보상 힌트: ${code})`, context: "system" },
            { kind: "inputNumber", variableId: var0, digits: 3, prompt: `금고 3자리 암호 (힌트 ${code})`, showPad: true },
            {
              kind: "fork",
              condition: { kind: "variable", variableId: var0, op: "==", value: code },
              then: [
                { kind: "setSwitch", switchId: sw2, value: true },
                ...(heroFace ? [setFace(heroFace)] : []),
                { kind: "text", speaker: hero?.name ?? bp.heroName, body: "찰칵! 경보 없이 금고가 열렸다! 기밀 설계도를 확보했다!" },
                CLEAR_FACE,
                { kind: "triggerEnding", endingId },
              ],
              else: [
                { kind: "text", body: "[경고] 암호 불일치! 금고 보안 경보가 울리기 시작했다!", context: "system" },
              ],
            } as Command,
          ], { direction: "down" }),
        ]),
        makeEvent("ev_qg_boss", bp.bossName, s2[3]!.x, s2[3]!.y, [
          charPage("ev_qg_boss_p1", "경비대", bp.bossFieldSheet, bp.bossFieldIndex, [
            { kind: "text", speaker: bp.bossName, body: bp.bossTaunt, context: "shout" },
            {
              kind: "battleProcessing",
              troopId: troop?.id ?? "troop_001",
              canEscape: true,
              canLose: false,
              branchOnResult: true,
              victoryBranch: [
                { kind: "setSwitch", switchId: sw1, value: true },
                ...(heroFace ? [setFace(heroFace)] : []),
                { kind: "text", speaker: hero?.name ?? bp.heroName, body: "경비대를 모조리 제압했다! 금고를 강제로 열고 탈출한다!" },
                CLEAR_FACE,
                { kind: "triggerEnding", endingId: bp.altEndingName ? altEndingId : endingId },
              ],
              escapeBranch: [
                { kind: "text", body: "연막탄을 터뜨려 경비대의 시야에서 벗어났다!" },
              ],
            } as Command,
          ]),
        ]),
      ];
    } else if (genre === "arena") {
      // 결투장 토너먼트 장르 전용 구조: 관중 함성(shout) + 스폰서 강철 검 지급·즉시 장착 + 맵2 예선전 결투 -> 결승 2인 챔피언전 2단계 토너먼트
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "대회 접수", mentorCharset, mentorIdx, [
            setFace(mentorFace),
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk, context: "shout" },
            {
              kind: "choices",
              prompt: "토너먼트에 출전할까?",
              options: [
                {
                  text: "출전한다! 후원 강철 검을 장착한다",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "changeGold", op: "+=", amount: 200 },
                    ...(hero && steelSword
                      ? [
                          { kind: "changeItem", itemId: steelSword.id, op: "+=", amount: 1 } as Command,
                          { kind: "changeEquipment", actorId: hero.id, slot: "weapon", equipmentId: steelSword.id } as Command,
                        ]
                      : []),
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorAccept, context: "shout" },
                    CLEAR_FACE,
                  ],
                },
                {
                  text: "워밍업 후 접수한다",
                  branch: [
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorWait },
                    CLEAR_FACE,
                  ],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_shop", bp.shopName, s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_shop_p1", "후원 매점", "tex_easyrpg_charset_people2", 3, [
            setFace("easyrpg-faceset-people2-03"),
            { kind: "text", speaker: "경기장 보급관", body: "연전 토너먼트엔 회복약이 생명입니다! 지금 보충하세요!" },
            CLEAR_FACE,
            { kind: "shop", shopType: "normal", title: bp.shopName, itemIds: [itemId, etherId], allowSell: true } as Command,
          ]),
        ]),
        makeEvent("ev_qg_healer", "선수 대기실", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_healer_p1", "회복", "tex_easyrpg_charset_people2", 1, [
            setFace("easyrpg-faceset-people2-01"),
            { kind: "text", speaker: "전담 트레이너", body: "부상 부위 응급 처치 완료! 링 위에서 최고의 기량을 보여 주세요!" },
            CLEAR_FACE,
            { kind: "recoverAll" },
          ]),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 입장`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_p1", "입장", "tex_easyrpg_charset_people1", 7, [
            setFace("easyrpg-faceset-people1-07"),
            { kind: "text", speaker: "진행 요원", body: `선수 입장합니다! ${bp.map2Name} 중앙 링으로 이동하세요!`, context: "shout" },
            CLEAR_FACE,
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ]),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_portal_back", `${bp.map1Name} 로비`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "로비", "tex_easyrpg_charset_people1", 7, [
            { kind: "transfer", mapId: map1Id, x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
          ]),
        ]),
        makeEvent("ev_qg_chest", bp.qualifierName ?? "예선 문지기", s2[2]!.x, s2[2]!.y, [
          charPage("ev_qg_qual_p1", "예선 1회전", "tex_easyrpg_charset_monster2", 4, [
            { kind: "text", speaker: bp.qualifierName ?? "예선 문지기", body: "결승에 오르려면 먼저 예선 1회전인 나를 꺾어라!", context: "shout" },
            {
              kind: "battleProcessing",
              troopId: qualifierTroop?.id ?? troop?.id ?? "troop_001",
              canEscape: true,
              canLose: false,
              branchOnResult: true,
              victoryBranch: [
                { kind: "setSwitch", switchId: sw2, value: true },
                { kind: "changeItem", itemId, op: "+=", amount: 2 },
                { kind: "recoverAll" },
                { kind: "text", body: "예선 1회전 돌파! 관중의 환호 속에 체력이 회복되고 회복약 2개를 받았다!", context: "shout" },
                { kind: "setSelfSwitch", key: "A", value: true },
              ],
              escapeBranch: [{ kind: "text", body: "링 밖으로 물러섰다. 재정비 후 예선에 재도전하자." }],
            } as Command,
          ], { direction: "down" }),
          charPage("ev_qg_qual_p2", "예선 통과", "tex_easyrpg_charset_object2", 2, [
            { kind: "text", body: "예선전 통과 표식이다. 이제 결승 챔피언과 맞설 차례다!" },
          ], { direction: "up", conditions: [{ kind: "selfSwitch", key: "A", value: true }] }),
        ]),
        makeEvent("ev_qg_boss", bp.bossName, s2[3]!.x, s2[3]!.y, [
          charPage("ev_qg_boss_p1", "결승 챔피언전", bp.bossFieldSheet, bp.bossFieldIndex, [
            { kind: "text", speaker: bp.bossName, body: bp.bossTaunt, context: "shout" },
            {
              kind: "battleProcessing",
              troopId: troop?.id ?? "troop_001",
              canEscape: true,
              canLose: false,
              branchOnResult: true,
              victoryBranch: [
                { kind: "setSwitch", switchId: sw1, value: true },
                ...(heroFace ? [setFace(heroFace)] : []),
                { kind: "text", speaker: hero?.name ?? bp.heroName, body: `결승전 승리!! ${bp.bossName}을(를) 꺾고 정상에 올랐다!`, context: "shout" },
                CLEAR_FACE,
                { kind: "triggerEnding", endingId },
              ],
              escapeBranch: [
                { kind: "text", body: "기권을 선언하고 잠시 물러섰다. 다시 결승에 도전하자." },
              ],
            } as Command,
          ]),
        ]),
      ];
    } else {
      // village-dungeon 전용 구조: 마을 대장장이 무기 단조(changeItem + changeEquipment -> 철 검 장착) + 위험/보상 유물 석관 선택지 + 2인 수호대 보스전
      map1.events = [
        makeEvent("ev_qg_mentor", bp.mentorName, s1[1]!.x, s1[1]!.y, [
          charPage("ev_qg_mentor_p1", "의뢰", mentorCharset, mentorIdx, [
            setFace(mentorFace),
            { kind: "text", speaker: bp.mentorName, body: bp.mentorAsk },
            {
              kind: "choices",
              prompt: "마을의 부탁을 수락할까?",
              options: [
                {
                  text: "맡겨 주세요! 무기를 받아 가겠습니다",
                  branch: [
                    { kind: "setSwitch", switchId: sw0, value: true },
                    { kind: "changeGold", op: "+=", amount: 110 },
                    ...(hero && ironSword
                      ? [
                          { kind: "changeItem", itemId: ironSword.id, op: "+=", amount: 1 } as Command,
                          { kind: "changeEquipment", actorId: hero.id, slot: "weapon", equipmentId: ironSword.id } as Command,
                        ]
                      : []),
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorAccept },
                    CLEAR_FACE,
                  ],
                },
                {
                  text: "마을을 먼저 둘러보겠습니다",
                  branch: [
                    { kind: "text", speaker: bp.mentorName, body: bp.mentorWait },
                    CLEAR_FACE,
                  ],
                },
              ],
            } as Command,
          ]),
        ]),
        makeEvent("ev_qg_shop", bp.shopName, s1[2]!.x, s1[2]!.y, [
          charPage("ev_qg_shop_p1", "교역상", "tex_easyrpg_charset_people2", 3, [
            setFace("easyrpg-faceset-people2-03"),
            { kind: "text", speaker: "마을 상인", body: "던전 안쪽은 험합니다. 회복약과 마력약을 준비해 두세요." },
            CLEAR_FACE,
            { kind: "shop", shopType: "normal", title: bp.shopName, itemIds: [itemId, etherId], allowSell: true } as Command,
          ]),
        ]),
        makeEvent("ev_qg_healer", "여관 휴식처", s1[3]!.x, s1[3]!.y, [
          charPage("ev_qg_healer_p1", "여관", "tex_easyrpg_charset_people1", 5, [
            setFace("easyrpg-faceset-people1-05"),
            { kind: "text", speaker: "여관 주인", body: "따뜻한 차 한 잔 드시고 가세요. 기력을 모두 회복해 드릴게요." },
            CLEAR_FACE,
            { kind: "recoverAll" },
          ]),
        ]),
        makeEvent("ev_qg_portal_to_2", `${bp.map2Name} 입구`, s1[4]!.x, s1[4]!.y, [
          charPage("ev_qg_portal_p1", "출발", "tex_easyrpg_charset_people1", 7, [
            setFace("easyrpg-faceset-people1-07"),
            { kind: "text", speaker: "길잡이", body: `여기서부터 ${bp.map2Name} 영역입니다. 무운을 빕니다!` },
            CLEAR_FACE,
            { kind: "transfer", mapId: map2Id, x: s2[0]!.x, y: s2[0]!.y, direction: "up", fade: "black" },
          ]),
        ]),
      ];

      map2.events = [
        makeEvent("ev_qg_portal_back", `${bp.map1Name} 귀환`, s2[1]!.x, s2[1]!.y, [
          charPage("ev_qg_back_p1", "귀환", "tex_easyrpg_charset_people1", 7, [
            { kind: "transfer", mapId: map1Id, x: s1[0]!.x, y: s1[0]!.y, direction: "down", fade: "black" },
          ]),
        ]),
        makeEvent("ev_qg_chest", "봉인된 유물 석관", s2[2]!.x, s2[2]!.y, [
          charPage("ev_qg_chest_p1", "봉인", "tex_easyrpg_charset_object1", 6, [
            { kind: "text", body: "수상한 기운이 감도는 고대 유물함이다. 열어 볼까?" },
            {
              kind: "choices",
              prompt: "유물함을 어떻게 할까?",
              options: [
                {
                  text: "과감히 연다 (보상 확보)",
                  branch: [
                    { kind: "text", body: "고대 유물함에서 비약 2병과 황금 180G를 손에 넣었다!" },
                    { kind: "changeItem", itemId, op: "+=", amount: 2 },
                    { kind: "changeGold", op: "+=", amount: 180 },
                    { kind: "setSelfSwitch", key: "A", value: true },
                  ],
                },
                {
                  text: "함정일지 모르니 두고 간다",
                  branch: [{ kind: "text", body: "조심스럽게 발걸음을 돌렸다." }],
                },
              ],
            } as Command,
          ], { direction: "down" }),
          charPage("ev_qg_chest_p2", "열림", "tex_easyrpg_charset_object1", 6, [
            { kind: "text", body: "유물함은 이미 비어 있다." },
          ], { direction: "up", conditions: [{ kind: "selfSwitch", key: "A", value: true }] }),
        ]),
        makeEvent("ev_qg_boss", bp.bossName, s2[3]!.x, s2[3]!.y, [
          charPage("ev_qg_boss_p1", "결전", bp.bossFieldSheet, bp.bossFieldIndex, [
            { kind: "text", speaker: bp.bossName, body: bp.bossTaunt },
            {
              kind: "battleProcessing",
              troopId: troop?.id ?? "troop_001",
              canEscape: true,
              canLose: false,
              branchOnResult: true,
              victoryBranch: [
                { kind: "setSwitch", switchId: sw1, value: true },
                ...(heroFace ? [setFace(heroFace)] : []),
                { kind: "text", speaker: hero?.name ?? bp.heroName, body: `${bp.bossName}을(를) 쓰러뜨렸다!` },
                CLEAR_FACE,
                { kind: "triggerEnding", endingId },
              ],
              escapeBranch: [
                { kind: "text", body: "일단 한 발 물러섰다. 마을에서 재정비하고 다시 도전하자." },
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
