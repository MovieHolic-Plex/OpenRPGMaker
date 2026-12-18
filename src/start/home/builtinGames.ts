// start/home/builtinGames.ts
// 앱에 든 기본 게임 세 편 — 첫 화면 「기본 게임」 선반과 편집기 「새 게임」 덮는 창이 같은 표를 쓴다.
//
// 그림은 출하 플레이어(player.html)로 실제로 띄워 찍은 타이틀 · 오프닝 · 첫 필드다
// (scripts/qa/runtime/home-builtin.scenario.mjs → scripts/content/bake-home-builtin-art.py, public/assets/start/builtin/).
// 2026-10-21 다시 찍음: 폴른 스타 새 타이틀 키아트(감독 선택)·아스트라 오프닝 재연출 판(데모를 다듬는 브랜치의 스냅숏에서 찍었다).
// 소개 글은 하는 사람 기준 한 줄이다 — 「96px 보스전」「30×24 맵」 같은 만든 사람 수치는 쓰지 않는다.

export type BuiltinGameId = "chrono-bell" | "emerald-crown" | "festival-heart";

export type BuiltinGame = {
  readonly id: BuiltinGameId;
  /** 예제 카드 제목의 한국어 원문. */
  readonly title: string;
  /** 장르 · 분량 한 줄. */
  readonly genre: string;
  /** 한두 문장 소개. */
  readonly description: string;
  /** 표지(타이틀 화면). */
  readonly cover: string;
  /** 마우스를 올리면 넘겨 보이는 장면(오프닝·첫 필드). 첫 장은 표지와 같다. */
  readonly frames: readonly string[];
};

const ART = "/assets/start/builtin/";

export const BUILTIN_GAMES: readonly BuiltinGame[] = [
  {
    id: "chrono-bell",
    title: "폴른 스타: 떨어진 별",
    genre: "판타지 JRPG · 제1~2막 완결 · 엔딩 3종",
    description: "북쪽 숲에 떨어진 별에서 깨어난 기계 소녀 이리스. 왕도와 설원, 하늘탑 너머까지 이어지는 대답의 여정.",
    cover: ART + "fallen-title.webp",
    frames: [ART + "fallen-title.webp", ART + "fallen-op1.webp", ART + "fallen-op2.webp", ART + "fallen-field.webp"],
  },
  {
    id: "emerald-crown",
    title: "아스트라 호라이즌: 여명의 등대",
    genre: "몬스터 수집 RPG · 제1막 완결 · 14맵",
    description: "다우닝 항구에서 첫 파트너를 만나고, 해풍 들길과 실바나 체육관을 지나 꺼져 가는 여명의 등대를 되살리는 모험.",
    cover: "/assets/emerald-monster/astra/title-day.png",
    frames: ["/assets/emerald-monster/astra/title-day.png", ART + "astra-op1.webp", ART + "astra-lab.webp"],
  },
  {
    id: "festival-heart",
    title: "D-7: 축제의 밤에 고백할게!",
    genre: "현대 청춘 연애 시뮬레이션 RPG · 8맵 · 엔딩 6종",
    description: "불꽃축제까지 딱 일주일! 한빛고 축제 기획부에서 한유나·서도현·채소라와 마음을 키워 D-DAY 밤에 고백하는 청춘 이야기.",
    cover: "/assets/festival-heart/cg/title-keyart.png",
    frames: [
      "/assets/festival-heart/cg/title-keyart.png",
      "/assets/festival-heart/cg/cg-yuna-rooftop.png",
      "/assets/festival-heart/cg/cg-dohyun-stage.png",
      "/assets/festival-heart/cg/cg-sora-riverside.png",
      "/assets/festival-heart/cg/cg-group-fireworks.png",
    ],
  },
];

export function builtinGameEditUrl(id: BuiltinGameId): string {
  return `/index.html?demo=${id}`;
}
