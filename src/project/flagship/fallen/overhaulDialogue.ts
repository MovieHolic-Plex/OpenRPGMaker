/**
 * 『폴른 스타』 대사 윤문 (인물별 말투 정본 유지).
 *
 * - 카엘: 담백하고 솔직한 청년 말투
 * - 엘레나: 말 빠르고 재치 있는 친구·학자 말투
 * - 이리스: 맑고 순수한 경어체(`~해요`, 번역투 `~뿐이에요` 정리)
 * - 심문관 발렌: 서늘하고 근엄한 교단 심문관(`하라체·격식체` 유지, 반말/속어 금지)
 * - 천문대장 하넬: 회한과 품격이 묻어나는 노스승(`~구나 / ~게다 / ~다오 / ~거라`)
 * - 늙은 별지기 오스본 · 약재상 오든 · 나루지기 하르마 · 행상 베른: 연륜 있는 어르신 말투(`하게체 / ~구먼`)
 * - 대장장이 로한 · 숲지기 브람 · 기사/문지기: 직분에 맞는 묵직한 하라체
 * - 단말 · 석판 · 고대 기록: 원문 톤 그대로 보존
 */
import type { Command, Project } from "@/project/types";

type Rec = Record<string, unknown>;

/** 인물별 어조를 살리면서 어색한 표현만 정교하게 다듬는 1:1 윤문 표. */
const EXACT_REWRITES: Readonly<Record<string, string>> = {
  // ── 1막 왕도 아스텔 · 심문관 발렌 포고 & 대면 (근엄한 심문관 톤 강화) ──
  "모두 듣거라.": "아스텔의 백성들은 들으라.",
  "어젯밤 북쪽 숲에 떨어진 건 별이 아니다.\n하늘이 내려보낸 불경한 물건이다.": "어젯밤 북쪽 숲에 떨어진 것은 별이 아니다.\n하늘이 내려보낸 불경한 이물이다.",
  "거기 손대는 자는 누구든 이단으로 다스린다.": "그곳에 손을 대는 자는 누구든 이단으로 엄벌한다.",
  "교단보다 먼저 본 자도 마찬가지다.": "교단보다 먼저 발을 들인 자 역시 예외는 없다.",
  "어린 별지기로군.\n하늘에서 떨어진 건 교단 몫이다. 잊지 마라.": "하넬의 어린 별지기인가.\n하늘에서 떨어진 것은 성등 교단의 소관이다. 분수를 알고 물러나라.",
  "…봤으면 소원도 빌었겠구나.\n뭘 빌었느냐.": "…보았다면 소원이라도 빌었겠군.\n무엇을 빌었느냐.",
  "…그래. 소원은 입 밖에 내면\n안 이뤄진다더구나. 가 보거라.": "…그렇다. 소원은 입 밖에 내면\n이루어지지 않는 법이지. 어서 돌아가거라.",

  // ── 1막 속삭이는 숲 · 추락지 발렌 대치 (위엄 있는 대사) ─────────────────
  "쇠 긁는 소리를 따라왔더니\n아이들이 먼저 와 있군.": "쇠 긁는 소리를 쫓아왔더니,\n천문대의 어린것들이 먼저 발을 들였군.",
  "그 관에서 나온 인형을 넘겨라.\n하늘에서 온 것은 교단이 거둔다.": "그 관에서 깨어난 인형을 내놓아라.\n하늘에서 떨어진 것은 모두 교단이 거둔다.",
  "비켜라. 내가 나선다.": "물러서라. 내가 직접 처리한다.",
  "…숲지기로군.\n거둬라. 물러간다.": "…숲지기까지 나섰군.\n병력을 물려라. 오늘은 여기까지다.",

  // ── 1막 엘레나 · 이리스 · 새라 · 브람 · 전투 대사 윤문 ──────────────────
  "…들었지, 카엘? 선생님이 천문대에서 기다리셔. 어서 가자.": "…들었지, 카엘? 선생님께서 천문대에서 기다리실 텐데, 얼른 가자.",
  "이리스예요. 그리고 돌아갈 「집」이 있어요.\n얼굴은 기억 안 나도, 이름표는 있어요.": "이리스예요. 돌아가야 할 집도 있어요.\n얼굴은 잘 안 떠오르는데, 이름표엔 적혀 있어요.",
  "이리스예요. 돌아갈 「집」도 있어요.\n얼굴은 기억 안 나는데, 이름표는 있어요.": "이리스예요. 돌아갈 집도 있어요.\n얼굴은 잘 안 떠오르는데, 이름표엔 적혀 있어요.",
  "저는 물건이 아니에요. 집에 돌아가고 싶을 뿐이에요.": "물건이 아니에요. 그냥… 집에 돌아가고 싶어요.",
  "저는 물건이 아니에요.\n집에 돌아가고 싶을 뿐이에요.": "물건이 아니에요.\n그냥… 집에 돌아가고 싶어요.",
  "아, 이것도요. 알 안쪽에 박혀 있었어요.\n별 모양이에요.": "아, 이것도요. 안쪽에 박혀 있었어요.\n별 모양이에요.",
  "이리스예요.\n하늘에 대답할 렌즈를 찾고 있어요.": "이리스예요.\n하늘에 신호를 보낼 렌즈를 찾고 있어요.",
  "선생님, 렌즈에 답이 떴어요.\n북쪽이에요.": "선생님, 렌즈에 답장이 왔어요.\n북쪽에서요!",
  "저건… 저랑 같은 몸이에요.\n칼도 주문도 튕겨 나가요!": "저건… 저랑 같은 구조예요.\n칼도 마법도 그대로 튕겨 나가요!",
  "발렌은 뒤에서 보고만 있어요.\n병사들부터 쓰러뜨려요!": "발렌은 뒤에서 지켜보기만 해요.\n앞에 병사들부터 정리해요!",

  // ── 2막 이리스 · 새라 · 발렌 정본 윤문 ──────────────────────────────────
  "…갈렸군. 엘레나는 반대쪽 날개야.": "…길이 갈렸군. 엘레나는 반대쪽 날개에 있어.",
  "일지에 그쪽 글씨가 있어요.\n그런데 읽으려고 하면 자꾸 지워져요.": "일지에 카엘 글씨가 적혀 있어요.\n그런데 읽으려고 하면 자꾸 지워져요.",
  "저기, 종이가 떨어져 있어요.\n…제 일지 쪽이에요.": "저기 종이가 떨어져 있어요.\n…제 일지에서 찢어진 쪽이에요.",
  "마차에서 제가 쓴 거예요.\n그때도 알았나 봐요. 카엘이 올 줄.": "마차 안에서 제가 적어 둔 거예요.\n그때도 알았나 봐요. 카엘이 꼭 올 거라는 걸.",
  "들려요. 「돌아오지 마」, 「대답하지 마」.\n…차가운 말이에요.": "들려요… 오지 말래요. 대답하지 말래요.\n…너무 차가워요.",
  "렌즈가 뭔가 보내고 있어요.\n…나쁜 말이에요.": "렌즈가 뭔가를 쏘고 있어요.\n…차갑고, 무서운 말이에요.",
  "…어린 별지기가 날 부리는군.\n좋다. 등은 맡겨라.": "…어린 별지기에게 지시를 받을 줄이야.\n알았다. 뒤는 내게 맡겨라.",
};

function polishBody(body: string, style?: string, speaker?: string): string {
  // 단말·비문·석판·고대 기록은 원문 톤을 유지한다.
  if (style === "terminal" || speaker === "단말" || speaker === "석판" || speaker === "옛 저수조 석판" || speaker === "물지기 석판") return body;
  if (EXACT_REWRITES[body]) return EXACT_REWRITES[body]!;

  // 줄바꿈 조합 중 부분 일치하는 항목만 정확히 교체한다(무차별 어미 치환 금지 — 인물별 위엄·연륜 훼손 방지).
  let next = body;
  for (const [from, to] of Object.entries(EXACT_REWRITES)) {
    if (next.includes(from)) next = next.split(from).join(to);
  }
  return next;
}

function walkCommands(commands: Command[] | undefined, stats: { touched: number }): void {
  if (!Array.isArray(commands)) return;
  for (const cmd of commands) {
    if (!cmd || typeof cmd !== "object") continue;
    const rec = cmd as unknown as Rec;
    if (rec.kind === "text" && typeof rec.body === "string") {
      const updated = polishBody(rec.body, typeof rec.style === "string" ? rec.style : undefined, typeof rec.speaker === "string" ? rec.speaker : undefined);
      if (updated !== rec.body) {
        rec.body = updated;
        stats.touched += 1;
      }
    }
    for (const key of ["then", "else", "cancelBranch", "commands", "victoryBranch", "defeatBranch", "escapeBranch"]) {
      if (Array.isArray(rec[key])) walkCommands(rec[key] as Command[], stats);
    }
    if (Array.isArray(rec.options)) {
      for (const opt of rec.options as { branch?: Command[] }[]) {
        if (Array.isArray(opt.branch)) walkCommands(opt.branch, stats);
      }
    }
  }
}

export function applyFallenDialogueOverhaul(project: Project): { touched: number } {
  const stats = { touched: 0 };
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      walkCommands(event.commands as Command[] | undefined, stats);
      for (const page of event.pages ?? []) walkCommands(page.commands as Command[] | undefined, stats);
    }
  }
  for (const common of project.commonEvents ?? []) walkCommands(common.commands as Command[] | undefined, stats);
  for (const troop of project.database.troops ?? []) {
    for (const page of troop.battleEventPages ?? []) walkCommands(page.commands as Command[] | undefined, stats);
  }
  for (const ending of project.endings ?? []) {
    const ep = (ending as unknown as { epilogue?: { kind?: string; text?: string; speaker?: string }[] }).epilogue;
    if (!Array.isArray(ep)) continue;
    for (const beat of ep) {
      if (typeof beat.text === "string") {
        const updated = polishBody(beat.text, undefined, beat.speaker);
        if (updated !== beat.text) {
          beat.text = updated;
          stats.touched += 1;
        }
      }
    }
  }
  return stats;
}
