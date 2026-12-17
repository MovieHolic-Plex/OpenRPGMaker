import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { monsterDexNote } from "@/project/monsterJournal";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import type { Project } from "@/project/types";

type MonsterSpecies = NonNullable<Project["database"]["monsterSpecies"]>[number];

export type StarterShowcaseHandle = {
  readonly root: HTMLElement;
  readonly update: (index: number) => void;
  readonly destroy: () => void;
};

const TYPE_COLORS: Record<string, { readonly bg: string; readonly ring: string; readonly label: string }> = {
  grass: { bg: "#4ea038", ring: "#78d058", label: "풀" },
  fire: { bg: "#e06828", ring: "#ff9848", label: "불꽃" },
  water: { bg: "#3878d8", ring: "#68b0ff", label: "물" },
  electric: { bg: "#d8a818", ring: "#ffe048", label: "전기" },
  psychic: { bg: "#d84888", ring: "#ff78b0", label: "에스퍼" },
  dark: { bg: "#504868", ring: "#8878a8", label: "악" },
  normal: { bg: "#989878", ring: "#c8c8a8", label: "노말" },
};

/**
 * 에메랄드 몬스터 수집 게임에서 선택지 항목들이 스타터 종 이름들로 구성되어 있으면
 * 포켓몬 파이어레드/에메랄드식 3캡슐 받침대 + 능력치 미리보기 UI 로 자동 승격한다.
 */
export function detectStarterChoiceSpecies(
  project: Project,
  options: readonly { readonly text: string }[],
): MonsterSpecies[] | null {
  if (!isEmeraldMonsterStyle(project)) return null;
  if (options.length < 2 || options.length > 4) return null;
  const catalog = project.database.monsterSpecies ?? [];
  if (catalog.length === 0) return null;
  const matched: MonsterSpecies[] = [];
  const seen = new Set<string>();
  for (const option of options) {
    const raw = option.text.trim();
    const hit = catalog.find((species) => {
      const name = species.name?.trim();
      if (!name || seen.has(species.id)) return false;
      if (raw === name) return true;
      if (raw.startsWith(`${name} `) || raw.startsWith(`${name}·`) || raw.startsWith(`${name}(`)) return true;
      return false;
    });
    if (!hit) return null;
    seen.add(hit.id);
    matched.push(hit);
  }
  return matched;
}

function statBarRow(label: string, value: number, color: string): HTMLElement {
  const row = document.createElement("div");
  row.className = "starter-stat-row";
  const lbl = document.createElement("span");
  lbl.className = "starter-stat-lbl";
  lbl.textContent = label;
  const track = document.createElement("div");
  track.className = "starter-stat-track";
  const fill = document.createElement("div");
  fill.className = "starter-stat-fill";
  const pct = Math.max(12, Math.min(100, Math.round((value / 85) * 100)));
  fill.style.width = `${pct}%`;
  fill.style.background = color;
  track.append(fill);
  const num = document.createElement("span");
  num.className = "starter-stat-num";
  num.textContent = String(value);
  row.append(lbl, track, num);
  return row;
}

export function mountStarterShowcase(
  overlay: HTMLElement,
  project: Project,
  speciesList: readonly MonsterSpecies[],
  onSelectIndex: (index: number) => void,
  onConfirmIndex: (index: number) => void,
): StarterShowcaseHandle {
  const root = document.createElement("div");
  root.className = "emerald-starter-stage";
  root.dataset.testid = "emerald-starter-stage";

  // 1. 중앙 스타터 미리보기 카드 (스프라이트 + 타입 배지 + 종족값 바 + 설명)
  const card = document.createElement("div");
  card.className = "starter-card";

  const artPane = document.createElement("div");
  artPane.className = "starter-art-pane";
  const pad = document.createElement("div");
  pad.className = "starter-art-pad";
  const img = document.createElement("img");
  img.className = "starter-art-img";
  img.alt = "";
  img.draggable = false;
  artPane.append(pad, img);

  const infoPane = document.createElement("div");
  infoPane.className = "starter-info-pane";
  const header = document.createElement("div");
  header.className = "starter-info-head";
  const nameEl = document.createElement("div");
  nameEl.className = "starter-info-name";
  const badgesEl = document.createElement("div");
  badgesEl.className = "starter-info-badges";
  header.append(nameEl, badgesEl);

  const statsEl = document.createElement("div");
  statsEl.className = "starter-info-stats";
  const noteEl = document.createElement("div");
  noteEl.className = "starter-info-note";
  infoPane.append(header, statsEl, noteEl);
  card.append(artPane, infoPane);

  // 2. 하단 3캡슐 받침대 (좌/우 화살표로 전환)
  const tray = document.createElement("div");
  tray.className = "starter-capsule-tray";
  const capsules: HTMLButtonElement[] = [];

  speciesList.forEach((species, idx) => {
    const typeKey = species.types?.[0] ?? "normal";
    const theme = TYPE_COLORS[typeKey] ?? TYPE_COLORS.normal!;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "starter-capsule-btn";
    btn.dataset.testid = `starter-capsule-${idx}`;
    btn.dataset.playInputOwner = "play-ui";
    btn.style.setProperty("--cap-accent", theme.bg);
    btn.style.setProperty("--cap-ring", theme.ring);

    const pointer = document.createElement("span");
    pointer.className = "starter-capsule-pointer";
    pointer.setAttribute("aria-hidden", "true");

    const ball = document.createElement("span");
    ball.className = "starter-capsule-orb";
    ball.setAttribute("aria-hidden", "true");

    const capName = document.createElement("span");
    capName.className = "starter-capsule-label";
    capName.textContent = species.name ?? species.id;

    btn.append(pointer, ball, capName);
    btn.addEventListener("mouseenter", () => onSelectIndex(idx));
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      onConfirmIndex(idx);
    });
    tray.append(btn);
    capsules.push(btn);
  });

  root.append(card, tray);
  overlay.append(root);

  const update = (index: number): void => {
    const species = speciesList[index];
    if (!species) return;
    const typeKey = species.types?.[0] ?? "normal";
    const theme = TYPE_COLORS[typeKey] ?? TYPE_COLORS.normal!;
    card.style.setProperty("--starter-accent", theme.bg);
    card.style.setProperty("--starter-ring", theme.ring);

    const artId = species.graphic?.monsterResourceId;
    const url = artId ? resolveAssetResourceUrl(artId, { project }) : undefined;
    if (url) {
      img.src = url;
      img.hidden = false;
    } else {
      img.hidden = true;
    }

    nameEl.textContent = species.name ?? species.id;
    badgesEl.replaceChildren();
    for (const t of species.types ?? ["normal"]) {
      const elName = project.database.elements?.find((e) => e.id === t)?.name ?? TYPE_COLORS[t]?.label ?? t;
      const pill = document.createElement("span");
      pill.className = "starter-type-pill";
      pill.textContent = elName;
      pill.style.background = TYPE_COLORS[t]?.bg ?? "#788078";
      badgesEl.append(pill);
    }

    const base = species.baseStats ?? { hp: 50, atk: 50, def: 50, spd: 50 };
    statsEl.replaceChildren(
      statBarRow("HP", base.maxHp ?? 50, "#50b868"),
      statBarRow("공격", base.attack ?? 50, "#e06838"),
      statBarRow("방어", base.defense ?? 50, "#4888d8"),
      statBarRow("스피드", base.agility ?? 50, "#d8a828"),
    );

    const note = monsterDexNote(project, species.id);
    noteEl.textContent = note ?? `${species.name}와 함께 모험을 시작한다.`;

    capsules.forEach((btn, i) => {
      btn.classList.toggle("is-selected", i === index);
      btn.setAttribute("aria-pressed", i === index ? "true" : "false");
    });
  };

  return {
    root,
    update,
    destroy: () => root.remove(),
  };
}
