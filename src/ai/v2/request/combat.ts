// 전투 요청 낱말과 규칙 — 전투가 있는 게임인가, 무작위 조우·싸울 적·약한 적·보스전·상태 이상을 바랐나.
import { kw } from "./text";

/** 전투를 말하는 낱말 — 한 표. core 는 «전투가 있는 게임»(체력 HUD 를 둔다), related 는 전투 도구를 같이 실을 낱말(동료·장비·상태…)이다. */
const COMBAT = {
  core: String.raw`전투|싸우|싸움|싸워|보스|${kw("적", "들")}|몬스터|마물|좀비|스킬|기술|마법|레벨|능력치|공격|체력|\bHP\b|마나|약점|인카운터|조우|무기|${kw("칼")}|검을|검이|갑옷|방패|장비|battle|enemy|skill|boss|monster|weapon|zombie`,
  related: String.raw`무리|주문|직업|방어|피해|데미지|\bMP\b|에테르|약하게|속성|치명타|상태|${kw("독")}|중독|마비|수면|화상|기절|마주치|늑대|멧돼지|슬라임|고블린|드래곤|도마뱀|박쥐|검과|검 |${kw("활")}|창을|장신구|반지|목걸이|연계|합체|협동|콤보|부하|소환|페이즈|레벨 ?업|팡파레|습득|달려들|돌진|동료|파티|합류|armor|class|level|party`,
} as const;
/** 전투를 말하는 낱말(전투가 있으면 체력 HUD 를 둔다). */
export const BATTLE_WORDS = new RegExp(COMBAT.core, "iu");
/** 「약한·쉬운 몬스터」 요청 낱말. */
export const WEAK_FOE_ASK = /약한|약해|쉬운|쉽게|초반|잡몹|weak|easy/iu;

export interface CombatAsk {
  /** 전투가 있는 게임·요청이다. */ readonly mentioned: boolean;
  /** 무작위 조우를 이름 댔다(「랜덤 인카운터」「풀숲에서 마주치는」) — 조우표가 바뀌어야 한다. */ readonly randomEncounters: boolean;
  /** 조우가 있어야 되는 일을 바랐다(사냥·경험치·레벨 올리기). */ readonly grinding: boolean;
  /** 조우를 켜도 된다(randomEncounters 또는 grinding). */ readonly encounters: boolean;
  /** 싸울 적·몬스터를 바랐다. */ readonly foes: boolean;
  /** 보스전을 바랐다. */ readonly boss: boolean;
}