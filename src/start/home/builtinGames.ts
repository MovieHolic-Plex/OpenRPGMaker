// start/home/builtinGames.ts
// 앱에 든 기본 게임 세 편 — 첫 화면 「기본 게임」 선반과 편집기 「새 게임」 덮는 창이 같은 표를 쓴다.
//
// 그림은 출하 플레이어(player.html)로 실제로 띄워 찍은 타이틀 · 오프닝 · 첫 필드다
// (scripts/qa/runtime/home-builtin.scenario.mjs → scripts/content/bake-home-builtin-art.py, public/assets/start/builtin/).
// 2026-10-21 다시 찍음: 폴른 스타 새 타이틀 키아트(감독 선택)·아스트라 오프닝 재연출 판(데모를 다듬는 브랜치의 스냅숏에서 찍었다).
// 소개 글은 하는 사람 기준 한 줄이다 — 「96px 보스전」「30×24 맵」 같은 만든 사람 수치는 쓰지 않는다.

export type BuiltinGameId = "chrono-bell" | "emerald-crown" | "first-love";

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
    id: "first-love",
    title: "첫사랑: 10년 전의 주파수",
    genre: "풀 도트 감성 어드벤처 · 기억 탐색 · 엔딩 3종",
    description: "첫 출근 날 사수로 마주친 10년 전 첫사랑. 도심과 기억 속 방송실을 탐색해 5개의 기억 조각과 94.3MHz의 진실을 되찾는다.",
    cover: "/assets/generated/title/first-love-ending-a.jpg",
    frames: [
      "/assets/generated/title/first-love-ending-a.jpg",
      "/assets/generated/title/first-love-memory.jpg",
      "/assets/generated/title/first-love-ending-b.jpg",
      "/assets/generated/title/first-love-ending-c.jpg",
    ],
  },
];

export function builtinGameEditUrl(id: BuiltinGameId): string {
  return `/index.html?demo=${id}`;
}
