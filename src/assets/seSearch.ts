// 효과음(SE) 전용 시맨틱 검색·점수 계산기.
//
// 왜 BGM·타일과 분리하는가:
//  1) SE 카탈로그 라벨은 "문 열기 — 문 · 자물쇠 · 상자 (0.45s)" 처럼 뒤에 카테고리·길이가 붙어 있어
//     단순 문자열 비교로는 "문 열기" 질의에서 첫 항목인 "나무 상자 열기 — 문 · 자물쇠 · 상자"가 동점으로 이기는 문제가 있었다.
//  2) 한 글자 한국어("문"·"물"·"비"·"활"·"종"·"개"·"검")를 부분 문자열로 매칭하면
//     "문"→"주문 01", "물"→"벌레 물기", "비"→"냄비 01"/"마비", "활"→"원룸 생활 소음", "개"→"안개" 같은 오탐이 났다.
//  3) 청취 초안(descriptionSource === "ai-listening")의 부정 대조문("점프나 돈 소리가 아니라 괴수가 그르렁…")이
//     태그 점수(+20)로 들어가 "점프"·"돈"·"비명"에 괴수 트림/그르렁 소리가 1등으로 뽑혔다.
//  4) 몬스터 수집 전용 8비트 효과음(cc0-sound-monster-*)·데모 오프닝 전용 음원(cc0-sound-mk-op-*·cc0-sound-fs-op-*)·
//     몬스터 음성(cc0-se-orp-npc-*)·트림(cc0-se-orp-misc-burp)이 일반 장면 검색을 오염시키지 않게 장르·의도별로 격리한다.

import type { AudioDescriptionSource, AudioResourceProject } from "@/assets/audioResourceCatalog";
import { usesMonsterSfxSet } from "@/assets/monsterSfxAssets";
import type { Project } from "@/project/types";

export interface SeSearchCandidate {
  readonly id: string;
  readonly label: string;
  readonly tags: readonly string[];
  readonly resourceId?: string;
  readonly description?: string;
  readonly descriptionSource?: AudioDescriptionSource;
}

const SE_STOP_WORDS = new Set([
  "이", "그", "저", "의", "에", "을", "를", "은", "는", "과", "와", "도", "만", "로", "으로", "에서",
  "어울리는", "느낌", "느낌으로", "같은", "처럼", "바꿔", "넣어", "깔아", "해", "줘", "주세요",
  "효과음", "사운드", "소리", "음", "음향", "폴리", "se", "sfx", "sound", "effect",
]);

const CREATURE_VOCAL_QUERY =
  /몬스터|괴수|괴물|짐승|마수|야수|거인|오거|슬라임|망령|유령|원령|악마|벌레|곤충|포효|으르렁|그르렁|울음|소리지르|괴성|물기|깨물|monster|beast|creature|roar|growl|grunt|slime|ogre|giant|ghost|shade|wraith|beetle|insect|bite/iu;

const MONSTER_GENRE_QUERY =
  /몬스터\s*수집|몬스터\s*효과음|포켓|포획|볼\s*던지|볼\s*흔들|진화|배지|체육관|칩튠|monster[\s_-]*sfx|pokeball/iu;

const BURP_QUERY = /트림|burp|belch/iu;

const DEMO_STEM_ALLOW: ReadonlyArray<{ readonly prefix: string; readonly allow: RegExp }> = [
  { prefix: "cc0-sound-mk-op-fluoro", allow: /형광등|네온|전등|깜빡|fluoro/iu },
  { prefix: "cc0-sound-mk-op-scratch", allow: /레코드|스크래치|턴테이블|scratch|record/iu },
  { prefix: "cc0-sound-mk-op-mailslot", allow: /우편함|전단지|편지함|mailslot/iu },
  { prefix: "cc0-sound-mk-op-sad-horn", allow: /슬픈\s*나팔|실패\s*나팔|개그\s*나팔|sad\s*horn/iu },
  { prefix: "cc0-sound-mk-op-", allow: /마왕\s*오프닝|마계\s*굉음|성문\s*박차/iu },
  { prefix: "cc0-sound-fs-op-", allow: /폴른|운석|유성|별똥별|천문대\s*종|알의\s*숨|meteor/iu },
];

type SeIntentRule = {
  readonly match: RegExp;
  readonly primary: readonly string[];
  readonly secondary?: readonly string[];
};

/**
 * 한국어·영어 일반 RPG 효과음 의도 → 실제 번들 음원(CC0 카탈로그 우선, 없는 슬롯은 EasyRPG/퍼즐 CC0) 직결 가점 표.
 */
const SE_INTENT_RULES: readonly SeIntentRule[] = [
  // 문 · 자물쇠 · 상자 · 스위치
  {
    match: /(?:^|[\s,·/_-])(?:문\s*닫기|문닫기|문이?\s*닫히|닫히는\s*문|door\s*close|close\s*door)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-door-close-01", "cc0-se-osx-door-close-02"],
    secondary: ["easyrpg-sound-close1", "cc0-se-osx-slam-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:철문|감옥문|감옥|격자문|성문|창살|쇠창살|iron\s*door|iron\s*gate|jail|prison|portcullis)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-ors-lock-01", "cc0-se-ors-chain-01", "cc0-se-osx-door-01"],
    secondary: ["cc0-se-osx-key-open-01", "cc0-se-ors-metal-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:문|문\s*열기|문열기|문\s*여닫기|문이?\s*열리|열리는\s*문|출입문|방문|door|door\s*open|open\s*door)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-door-open", "cc0-se-orp-world-door"],
    secondary: ["cc0-se-osx-door-01", "cc0-se-osx-door-02"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:쾅|문\s*쾅|쾅\s*닫|세게\s*닫|slam|thud)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-slam-01", "cc0-se-osx-slam-02"],
    secondary: ["cc0-se-osx-door-close-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:노크|똑똑|문\s*두드리|두드림|knock|knocking)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-knock"],
    secondary: ["cc0-se-osx-wooden-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:열쇠|자물쇠|잠금|잠기|잠금\s*해제|열쇠로|key|lock|unlock|padlock)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-key-open-01", "cc0-se-ors-lock-01"],
    secondary: ["easyrpg-sound-key", "cc0-se-osx-key-open-02"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:상자|보물\s*상자|보물상자|궤짝|나무\s*상자|chest|treasure\s*chest|box\s*open)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-wooded-box-open"],
    secondary: ["cc0-se-ors-lock-01", "easyrpg-sound-item1"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:스위치|레버|버튼|발판|기믹|장치\s*작동|switch|lever|button|pressure\s*plate)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-switch-01", "cc0-sound-puzzle-switch-clack", "cc0-sound-puzzle-plate-press"],
    secondary: ["cc0-se-osx-switch-02"],
  },
  // UI · 알림 · 종 · 징글 · 아이템 · 돈
  {
    match: /(?:^|[\s,·/_-])(?:결정|확인|승인|선택\s*완료|confirm|decision|accept)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-decision1", "cc0-sound-ui-confirm", "cc0-se-orp-interface-interface1"],
    secondary: ["easyrpg-sound-decision2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:취소|뒤로|되돌아가|cancel|back)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-cancel1", "easyrpg-sound-cancel2"],
    secondary: ["cc0-se-orp-interface-interface2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:커서|메뉴\s*이동|목록\s*이동|cursor|menu\s*move)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-cursor1", "cc0-se-orp-interface-interface1"],
    secondary: ["easyrpg-sound-cursor2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:버저|부저|오류|실패|불가|오답|막힘|거부|buzzer|error|wrong|invalid|denied)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-buzzer1", "cc0-sound-puzzle-wrong"],
    secondary: ["easyrpg-sound-buzzer2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:종|종소리|타종|교회\s*종|성당\s*종|종각|bell|church\s*bell|toll)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-bell-01", "easyrpg-sound-bell"],
    secondary: ["cc0-se-osx-bell-02", "cc0-se-osx-bell-03"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:징|공\s*소리|타징|북소리|gong)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-gong-01", "cc0-se-osx-gong-02"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:차임|알림|알림음|딩동|반짝|단서|발견|힌트|수정|크리스탈|chime|ding|sparkle|clue|ping|crystal)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-chime1", "easyrpg-sound-chime2", "cc0-sound-puzzle-crystal-ping"],
    secondary: ["cc0-se-ors-item-gem-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:징글|팡파레|승리|성공|클리어|해결|퍼즐\s*해결|퀘스트\s*완료|레벨\s*업|레벨업|jingle|fanfare|victory|clear|solved|level\s*up)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-sound-puzzle-secret-solved", "easyrpg-sound-chime2"],
    secondary: ["cc0-se-osx-bell-01", "easyrpg-sound-item1"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:획득|아이템\s*획득|입수|줍기|보상|전리품|item\s*get|pickup|pick\s*up|loot|reward)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-item1", "cc0-se-ors-item-gem-01"],
    secondary: ["easyrpg-sound-item2", "cc0-sound-puzzle-secret-solved"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:돈|동전|골드|금화|은화|보석|상점|구매|구입|판매|계산|지불|coin|coins|gold|money|buy|sell|purchase|shop|gem)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-orp-inventory-coin", "cc0-se-ors-item-coins-01"],
    secondary: ["cc0-se-orp-inventory-coin2", "cc0-se-ors-item-gem-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:포션|물약|영약|유리병|병|마시기|음료|거품|potion|bottle|drink|flask)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-orp-inventory-bottle", "cc0-se-orp-inventory-bubble"],
    secondary: ["easyrpg-sound-item1", "easyrpg-sound-recovery5"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:책|책장|페이지|종이|편지|쪽지|문서|일기|지도\s*펼치|book|page|paper|scroll|letter|note)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-ors-book-01", "cc0-se-osx-paper-01"],
    secondary: ["cc0-se-ors-book-02", "cc0-se-osx-paper-02"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:갑옷|장비\s*착용|장착|옷|천|망토|사슬갑옷|equip|armor|cloth|chainmail)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-orp-inventory-armor-light", "cc0-se-orp-inventory-cloth", "cc0-se-orp-inventory-chainmail1"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:유리|깨짐|파창|유리창|잔|컵|그릇|식기|glass|shatter|dishes)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-glass-01", "cc0-se-osx-dishes-01"],
    secondary: ["cc0-se-osx-glass-02"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:사슬|쇠사슬|족쇄|수갑|chain|chains|shackle)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-ors-chain-01", "cc0-se-ors-chain-02"],
  },
  // 전투 · 무기 · 마법 · 상태
  {
    match: /(?:^|[\s,·/_-])(?:발도|검\s*뽑기|칼\s*뽑기|칼을?\s*뽑|검을?\s*뽑|unsheathe|draw\s*sword)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-orp-battle-sword-unsheathe", "cc0-se-orp-battle-sword-unsheathe2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:검|칼|칼날|베기|참격|검격|휘두르|휘두르기|스윙|단검|창|도끼|sword|blade|slash|swing|cut|cleave)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-ors-blade-01", "cc0-se-orp-battle-swing", "easyrpg-sound-attack1"],
    secondary: ["cc0-se-ors-blade-02", "cc0-se-orp-battle-swing2", "cc0-se-orp-battle-sword-unsheathe"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:타격|공격|때리|주먹|펀치|발차기|충격|피격|데미지|맞음|강타|hit|blow|punch|kick|strike|impact|damage|attack)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-hit-01", "easyrpg-sound-blow2", "easyrpg-sound-damage2"],
    secondary: ["cc0-se-osx-hit-02", "easyrpg-sound-attack1", "easyrpg-sound-blow4"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:방패|막기|방어|패링|가드|튕겨|금속\s*충격|칼\s*부딪|챙|보호막|배리어|결계|shield|block|parry|guard|clang|barrier)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-ors-metal-01", "easyrpg-sound-barrier"],
    secondary: ["cc0-se-ors-metal-02", "cc0-se-orp-inventory-metal-ringing", "easyrpg-sound-barrier1"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:활|화살|석궁|사격|발사|총|총성|권총|소총|투사체|bow|arrow|crossbow|shoot|shot|gun|gunshot|firearm)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-shot-01", "easyrpg-sound-shot1"],
    secondary: ["cc0-se-osx-shot-02", "easyrpg-sound-shot2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:회복|치유|힐|치료|정화|기도|축복|신성|성스러운|부활|강화|버프|heal|healing|recovery|cure|holy|bless|revive|raise|buff)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-recovery5", "easyrpg-sound-recovery7", "easyrpg-sound-holy2"],
    secondary: ["easyrpg-sound-recovery8", "easyrpg-sound-raise2", "easyrpg-sound-buff"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:독|중독|맹독|상태\s*이상|저주|약화|디버프|암흑|어둠|수면|침묵|혼란|흡수|poison|curse|debuff|darkness|sleep|silence|confusion|absorb)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-poison", "easyrpg-sound-debuff", "easyrpg-sound-darkness3"],
    secondary: ["easyrpg-sound-absorb1", "easyrpg-sound-confusion", "easyrpg-sound-sleep"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:마법|주문|시전|캐스팅|비전|마력|magic|spell|cast|arcane)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-orp-battle-magic1", "cc0-se-ors-spell-01", "easyrpg-sound-magic1"],
    secondary: ["cc0-se-ors-spell-02", "cc0-se-orp-battle-spell", "easyrpg-sound-magic2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:불|화염|불꽃|불길|모닥불|장작불|횃불|화재|타오르|fire|flame|blaze|campfire|torch|burn)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-ors-spell-fire-01", "easyrpg-sound-fire1"],
    secondary: ["cc0-se-ors-spell-fire-02", "easyrpg-sound-fire2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:폭발|폭탄|폭파|터지|굉음|포격|대포|explosion|explode|bomb|blast|cannon)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-explosion", "easyrpg-sound-explosion1"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:얼음|냉기|빙결|동결|서리|눈보라|ice|freeze|frost|blizzard)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-ice1", "easyrpg-sound-ice2"],
    secondary: ["easyrpg-sound-ice5"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:번개|천둥|벼락|낙뢰|뇌전|전격|전기|섬광|빛|플래시|thunder|lightning|bolt|electric|flash|glare)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-flash1", "easyrpg-sound-flash3", "easyrpg-sound-explosion1"],
    secondary: ["easyrpg-sound-glare"],
  },
  // 환경 · 자연 · 이동 · 동물
  {
    match: /(?:^|[\s,·/_-])(?:바람|강풍|돌풍|폭풍|바람결|모래바람|모래폭풍|안개|wind|breeze|gust|gale|storm|sandstorm|fog)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-wind8", "easyrpg-sound-sandstorm"],
    secondary: ["easyrpg-sound-fog1"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:물|물소리|물결|물살|물튀김|물\s*튀김|첨벙|풍덩|파도|바다|해변|강물|비|빗소리|소나기|water|splash|wave|waves|ocean|sea|river|rain)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-splash-01", "easyrpg-sound-wave1", "cc0-se-orp-inventory-bubble"],
    secondary: ["cc0-se-osx-splash-02", "easyrpg-sound-wave2"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:채굴|곡괭이|광석|광산|돌\s*캐|mining|pickaxe)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-ors-metal-01", "cc0-se-osx-tools-01", "cc0-se-ors-stones-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:지진|땅울림|진동|붕괴|무너짐|낙석|바위|돌|암석|바위\s*밀기|earth|earthquake|quake|rumble|collapse|rock|stone|boulder)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-earth2", "easyrpg-sound-collapse1", "cc0-sound-puzzle-stone-push"],
    secondary: ["cc0-se-ors-stones-01", "easyrpg-sound-earth6"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:발소리|발걸음|걸음|걸음걸이|걷기|달리기|계단|이동|회피|도주|도망|footstep|footsteps|step|steps|walk|walking|run|move|evade|escape)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-move", "easyrpg-sound-evade1", "easyrpg-sound-escape"],
    secondary: ["cc0-se-osx-wooden-01", "cc0-se-ors-stones-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:점프|도약|뛰어|스프링|탄성|낙하|추락|떨어짐|jump|hop|leap|spring|bounce|fall|falling)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-spring-01", "easyrpg-sound-evade1", "easyrpg-sound-fall1"],
    secondary: ["easyrpg-sound-fall2", "cc0-se-osx-plop-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:순간이동|워프|텔레포트|포탈|차원\s*이동|전송|사라짐|소멸|teleport|warp|portal|vanish)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-teleport2"],
    secondary: ["cc0-se-orp-battle-magic1"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:시계|초침|째깍|시계탑|타이머|clock|tick|ticking|timer)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-clock"],
    secondary: ["cc0-se-osx-bell-01"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:기계|태엽|톱니|장치|공구|망치|대장간|모루|machine|gear|clockwork|tools|anvil|hammer)(?=$|[\s,·/_-])/iu,
    primary: ["cc0-se-osx-machine-01", "cc0-se-osx-tools-01", "cc0-se-ors-metal-01"],
    secondary: ["cc0-se-osx-machine-02", "cc0-se-osx-tools-02"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:개|강아지|멍멍|짖는|늑대|dog|bark|hound)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-dog"],
  },
  {
    match: /(?:^|[\s,·/_-])(?:고양이|야옹|cat|meow)(?=$|[\s,·/_-])/iu,
    primary: ["easyrpg-sound-cat"],
  },
];

function escapeRe(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/gu, "\\$&");
}

function isSingleHangulOrShortAscii(q: string): boolean {
  if (q.length === 1) return true;
  if (q.length <= 2 && /^[a-z0-9]+$/iu.test(q)) return true;
  return false;
}

function hasBoundaryTerm(haystack: string, q: string): boolean {
  return new RegExp(`(?:^|[\\s,·/—–\\-()\\[\\]:;.])${escapeRe(q)}(?=$|[\\s,·/—–\\-()\\[\\]:;.])`, "iu").test(haystack);
}

function matchesTerm(haystack: string, q: string): "exact" | "boundary" | "prefix" | "substring" | null {
  if (!haystack || !q) return null;
  if (haystack === q) return "exact";
  if (hasBoundaryTerm(haystack, q)) return "boundary";
  if (isSingleHangulOrShortAscii(q)) return null;
  // 단어 앞머리 일치(예: "문열기" vs "문 열기", "footstep" vs "footsteps")
  if (new RegExp(`(?:^|[\\s,·/—–\\-()\\[\\]])${escapeRe(q)}`, "iu").test(haystack)) return "prefix";
  // 2글자 한국어의 우연한 중간 음절 일치(예: "마비" 등)는 점수를 낮춘다.
  if (haystack.includes(q)) return "substring";
  return null;
}

function splitSeLabel(label: string): { primaryTitle: string; baseTitle: string; category: string } {
  const dashIdx = label.indexOf(" — ");
  if (dashIdx >= 0) {
    const primaryTitle = label.slice(0, dashIdx).trim();
    const category = label.slice(dashIdx + 3).replace(/\(\d+(?:\.\d+)?s\)\s*$/u, "").trim();
    const baseTitle = primaryTitle.replace(/\s+\d+$/u, "").trim();
    return { primaryTitle, baseTitle, category };
  }
  const primaryTitle = label
    .replace(/\s*·\s*효과음\s*·\s*EasyRPG\s*$/iu, "")
    .replace(/\s*\(CC0\)\s*$/iu, "")
    .trim();
  const parts = primaryTitle.split(/\s*·\s*/u);
  const head = (parts[0] ?? primaryTitle).trim();
  const category = parts.slice(1).join(" · ").trim();
  const baseTitle = head.replace(/\s*\d+$/u, "").trim();
  return { primaryTitle: head, baseTitle, category };
}

function projectUsesMonsterSfx(audioProject: AudioResourceProject | undefined): boolean {
  const maybeSystem = (audioProject as Partial<Pick<Project, "system">> | undefined)?.system;
  return Boolean(maybeSystem && usesMonsterSfxSet({ system: maybeSystem }));
}

function isCandidateGatedOut(resourceId: string, category: string, query: string, monsterMode: boolean): boolean {
  if (resourceId === "cc0-se-orp-misc-burp" && !BURP_QUERY.test(query)) return true;
  if ((resourceId.startsWith("cc0-se-orp-npc-") || category === "몬스터 · 음성") && !CREATURE_VOCAL_QUERY.test(query)) {
    return true;
  }
  if (resourceId.startsWith("cc0-sound-monster-") && !monsterMode) {
    return true;
  }
  for (const rule of DEMO_STEM_ALLOW) {
    if (resourceId.startsWith(rule.prefix)) {
      return !rule.allow.test(query);
    }
  }
  return false;
}

function aiListeningBonus(description: string | undefined, term: string): number {
  if (!description || isSingleHangulOrShortAscii(term)) return 0;
  const lower = description.toLowerCase();
  const idx = lower.indexOf(term);
  if (idx < 0) return 0;
  // 부정 대조 문맥("점프나 돈 소리가 아니라", "~와 달리", "~이 아닌") 차단
  const windowAfter = lower.slice(idx, idx + term.length + 22);
  if (/아니라|아닌|달리|없는|대신|보다는|아니다/u.test(windowAfter)) return 0;
  return hasBoundaryTerm(lower, term) ? 6 : 3;
}

function buildIntentBoostMap(query: string): ReadonlyMap<string, number> {
  const boosts = new Map<string, number>();
  for (const rule of SE_INTENT_RULES) {
    if (!rule.match.test(query)) continue;
    rule.primary.forEach((id, idx) => {
      const bonus = 95 - idx * 4;
      if (bonus > (boosts.get(id) ?? 0)) boosts.set(id, bonus);
    });
    (rule.secondary ?? []).forEach((id, idx) => {
      const bonus = 65 - idx * 3;
      if (bonus > (boosts.get(id) ?? 0)) boosts.set(id, bonus);
    });
  }
  return boosts;
}

function scoreSingleTerm(
  term: string,
  parsed: { primaryTitle: string; baseTitle: string; category: string },
  candidate: SeSearchCandidate,
): number {
  const q = term.toLowerCase();
  const primaryLower = parsed.primaryTitle.toLowerCase();
  const baseLower = parsed.baseTitle.toLowerCase();
  const categoryLower = parsed.category.toLowerCase();

  let score = 0;
  if (primaryLower === q || baseLower === q) {
    score += 110;
  } else {
    const titleHit = matchesTerm(primaryLower, q);
    if (titleHit === "boundary") score += 70;
    else if (titleHit === "prefix") score += 55;
    else if (titleHit === "substring") score += q.length >= 3 ? 40 : 18;
  }

  let tagScore = 0;
  for (const tag of candidate.tags) {
    const tagLower = tag.toLowerCase();
    // SE 카탈로그는 tags 끝에 entry.category 가 들어 있으므로 카테고리 문자열은 낮은 가중치로 처리한다.
    if (categoryLower && tagLower === categoryLower) {
      const catHit = matchesTerm(categoryLower, q);
      if (catHit === "exact" || catHit === "boundary") tagScore = Math.max(tagScore, 12);
      continue;
    }
    const hit = matchesTerm(tagLower, q);
    if (hit === "exact") tagScore += 42;
    else if (hit === "boundary") tagScore += 26;
    else if (hit === "prefix") tagScore += 20;
    else if (hit === "substring") tagScore += q.length >= 3 ? 14 : 6;
  }
  score += Math.min(48, tagScore);

  if (score === 0 && categoryLower) {
    const catHit = matchesTerm(categoryLower, q);
    if (catHit === "exact" || catHit === "boundary") score += 12;
  }

  // 사용자·프로젝트 직접 작성 설명(descriptionSource === "project")은 기존 계약(정확 일치 40점, 부분 일치 20점)을 그대로 보장한다.
  if (candidate.description) {
    if (candidate.descriptionSource === "project") {
      const descLower = candidate.description.toLowerCase();
      if (descLower === q) score += 40;
      else if (matchesTerm(descLower, q) !== null) score += 20;
    } else if (candidate.descriptionSource === "ai-listening") {
      score += aiListeningBonus(candidate.description, q);
    } else if (score === 0 && candidate.descriptionSource !== "metadata-derived") {
      const descLower = candidate.description.toLowerCase();
      if (descLower === q) score += 40;
      else if (hasBoundaryTerm(descLower, q)) score += 18;
    }
  }

  return score;
}

export function scoreSeCandidate(
  query: string,
  candidate: SeSearchCandidate,
  options: { readonly audioProject?: AudioResourceProject; readonly intentBoosts?: ReadonlyMap<string, number> } = {},
): number {
  const trimmed = query.trim();
  if (!trimmed) return 0;
  const resourceId = candidate.resourceId ?? (candidate.id.startsWith("se:") ? candidate.id.slice(3) : candidate.id);

  // 사용자 프로젝트가 직접 작성한 설명(project override)은 장르 게이트와 무관하게 검색 계약을 보장한다.
  if (candidate.descriptionSource === "project" && candidate.description) {
    const qLower = trimmed.toLowerCase();
    const descLower = candidate.description.toLowerCase();
    if (descLower === qLower) return 40;
  }

  const parsed = splitSeLabel(candidate.label);
  const monsterMode = projectUsesMonsterSfx(options.audioProject) || MONSTER_GENRE_QUERY.test(trimmed);
  if (isCandidateGatedOut(resourceId, parsed.category, trimmed, monsterMode)) {
    return 0;
  }

  const boosts = options.intentBoosts ?? buildIntentBoostMap(trimmed);
  const intentBonus = boosts.get(resourceId) ?? 0;

  const whole = scoreSingleTerm(trimmed, parsed, candidate);
  const rawTerms = trimmed
    .split(/[\s,·/—–()\[\]「」『』"""'':;.!?~]+/u)
    .map((t) => t.trim().toLowerCase())
    .filter((t) => t.length > 0);
  const filtered = [...new Set(rawTerms.filter((t) => !SE_STOP_WORDS.has(t)))];
  const terms = filtered.length > 0 ? filtered : rawTerms;

  let lexical = whole;
  if (terms.length >= 2 || (filtered.length === 1 && filtered[0] !== trimmed.toLowerCase())) {
    const perTerm = terms.map((term) => scoreSingleTerm(term, parsed, candidate));
    const sum = perTerm.reduce((acc, v) => acc + v, 0);
    const allHit = perTerm.every((v) => v > 0);
    lexical = Math.max(whole, sum + (allHit && terms.length >= 2 ? 25 : 0));
  }

  let total = lexical + intentBonus;
  if (total <= 0) return 0;

  // 같은 기본 소리의 변형(01, 02, 03...) 중 대표(변형 없음 또는 01)를 살짝 앞세우고, CC0 카탈로그를 레거시 RTP 보다 약간 우대한다.
  if (resourceId.startsWith("cc0-se-")) total += 3;
  if (/\s0[2-9]$|\s1\d$/u.test(parsed.primaryTitle)) total -= 1;

  return Math.max(1, total);
}

export function createSeIntentBoosts(query: string): ReadonlyMap<string, number> {
  return buildIntentBoostMap(query);
}
