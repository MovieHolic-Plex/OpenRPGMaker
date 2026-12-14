import type { ActionBossHudModel, ActionHudModel } from "@/player/actionCombatTypes";
import { ACTION_CONTROL_BINDINGS, ACTION_CONTROLS_GUIDE } from "@/player/keyBindings";

function el(tag: string, className: string, testId?: string): HTMLElement {
  const node = document.createElement(tag);
  node.className = className;
  if (testId) node.dataset.testid = testId;
  return node;
}

export class ActionHud {
  private readonly root: HTMLElement;
  private readonly bossRoot: HTMLElement;
  private readonly bossName: HTMLElement;
  private readonly bossMeta: HTMLElement;
  private readonly bossHpTrack: HTMLElement;
  private readonly bossHpFill: HTMLElement;
  private readonly bossNotches: HTMLElement;
  private readonly bossPoiseFill: HTMLElement;
  private readonly banner: HTMLElement;
  private readonly weapon: HTMLElement;
  private readonly controls: HTMLElement;
  private readonly hpRow: HTMLElement;
  private readonly hpFill: HTMLElement;
  private readonly hpText: HTMLElement;
  private readonly mpRow: HTMLElement;
  private readonly mpFill: HTMLElement;
  private readonly mpText: HTMLElement;
  private readonly staminaRow: HTMLElement;
  private readonly staminaFill: HTMLElement;
  private readonly slotRow: HTMLElement;

  constructor(host: HTMLElement) {
    this.root = el("div", "action-hud", "action-hud");
    this.weapon = el("div", "action-hud-num", "action-hud-weapon");
    this.controls = el("div", "action-hud-num action-hud-controls", "action-hud-controls");

    this.hpRow = el("div", "action-hud-row action-hud-hp");
    const hpIcon = el("span", "action-hud-icon");
    hpIcon.textContent = "HP";
    const hpBar = el("div", "action-hud-bar");
    this.hpFill = el("div", "action-hud-bar-fill");
    hpBar.append(this.hpFill);
    this.hpText = el("span", "action-hud-num", "action-hud-hp-text");
    this.hpRow.append(hpIcon, hpBar, this.hpText);

    this.mpRow = el("div", "action-hud-row action-hud-mp", "action-hud-mp-row");
    const mpIcon = el("span", "action-hud-icon action-hud-icon-mp");
    mpIcon.textContent = "MP";
    const mpBar = el("div", "action-hud-bar action-hud-bar-st");
    this.mpFill = el("div", "action-hud-bar-fill action-hud-bar-fill-mp");
    mpBar.append(this.mpFill);
    this.mpText = el("span", "action-hud-num");
    this.mpRow.append(mpIcon, mpBar, this.mpText);

    this.staminaRow = el("div", "action-hud-row action-hud-stamina", "action-hud-stamina-row");
    const stIcon = el("span", "action-hud-icon action-hud-icon-st");
    stIcon.textContent = "ST";
    const stBar = el("div", "action-hud-bar action-hud-bar-st");
    this.staminaFill = el("div", "action-hud-bar-fill action-hud-bar-fill-st");
    stBar.append(this.staminaFill);
    this.staminaRow.append(stIcon, stBar);

    this.slotRow = el("div", "action-hud-row action-hud-slots", "action-hud-slot-row");

    // 상단 중앙 멀티페이즈 보스 체력 · 강인도(Break) 바
    this.bossRoot = el("div", "action-boss-hud", "action-boss-hud");
    this.bossRoot.style.display = "none";
    const bossHead = el("div", "action-boss-head");
    this.bossName = el("span", "action-boss-name", "action-boss-name");
    this.bossMeta = el("span", "action-boss-meta", "action-boss-poise");
    bossHead.append(this.bossName, this.bossMeta);
    this.bossHpTrack = el("div", "action-boss-hp-track");
    this.bossHpFill = el("div", "action-boss-hp-fill");
    this.bossNotches = el("div", "action-boss-notches");
    this.bossHpTrack.append(this.bossHpFill, this.bossNotches);
    const poiseTrack = el("div", "action-boss-poise-track");
    this.bossPoiseFill = el("div", "action-boss-poise-fill");
    poiseTrack.append(this.bossPoiseFill);
    this.bossRoot.append(bossHead, this.bossHpTrack, poiseTrack);

    // 아레나 봉인 해제 · 보스 격파 배너
    this.banner = el("div", "action-arena-banner", "action-arena-banner");
    this.banner.style.display = "none";

    this.root.append(this.weapon, this.hpRow, this.mpRow, this.staminaRow, this.slotRow, this.controls);
    host.append(this.root, this.bossRoot, this.banner);
  }

  setHpVisible(visible: boolean): void {
    this.hpRow.style.display = visible ? "" : "none";
  }

  update(model: ActionHudModel): void {
    const baseWeapon = model.weaponName ?? "맨손";
    const suffix = model.statusTag
      ? ` · ${model.statusTag}`
      : model.counterReady
        ? " · ⚡카운터"
        : model.comboLabel
          ? ` · ${model.comboLabel}`
          : "";
    this.weapon.textContent = `${baseWeapon}${suffix}`;
    this.controls.textContent = ACTION_CONTROLS_GUIDE.split("\n").filter((_line, index) => {
      const id = ACTION_CONTROL_BINDINGS[index].id;
      return id === "attack" || (id === "dodge" && model.showStamina);
    }).join("\n");
    const ratio = model.maxHp > 0 ? Math.max(0, Math.min(1, model.hp / model.maxHp)) : 0;
    this.hpFill.style.width = `${Math.round(ratio * 100)}%`;
    this.hpFill.classList.toggle("is-low", ratio <= 0.25);
    this.hpText.textContent = `${Math.max(0, model.hp)}/${model.maxHp}`;

    const showMp = model.skillSlotNames.length > 0 && (model.maxMp ?? 0) > 0;
    this.mpRow.style.display = showMp ? "" : "none";
    if (showMp) {
      const maxMp = model.maxMp ?? 1;
      const mp = Math.max(0, model.mp ?? 0);
      const mpRatio = Math.max(0, Math.min(1, mp / maxMp));
      this.mpFill.style.width = `${Math.round(mpRatio * 100)}%`;
      this.mpText.textContent = "";
    }

    this.staminaRow.style.display = model.showStamina ? "" : "none";
    if (model.showStamina) {
      const stRatio = model.staminaMax > 0 ? Math.max(0, Math.min(1, model.stamina / model.staminaMax)) : 0;
      this.staminaFill.style.width = `${Math.round(stRatio * 100)}%`;
    }
    this.staminaRow.classList.toggle("is-guarding", model.guarding);
    this.renderSlots(model);
    this.renderBoss(model.boss);
    this.renderBanner(model.bannerText);
  }

  private renderSlots(model: ActionHudModel): void {
    const hasEstus = (model.estusMaxCharges ?? 0) > 0;
    const hasSkills = model.skillSlotNames.length > 0;
    this.slotRow.style.display = hasSkills || hasEstus ? "" : "none";
    this.slotRow.replaceChildren();
    if (hasEstus) {
      const estusChip = el("span", "action-hud-slot", "action-hud-estus");
      const charges = model.estusCharges ?? 0;
      const maxCharges = model.estusMaxCharges ?? 0;
      const drinkRatio = Math.max(0, Math.min(1, model.estusDrinkRatio ?? 0));
      estusChip.textContent = drinkRatio > 0 ? "H 음용" : `H:${charges}/${maxCharges}`;
      estusChip.style.flex = "0 0 auto";
      estusChip.style.maxWidth = "none";
      estusChip.style.padding = "0 5px";
      estusChip.classList.toggle("is-active", charges > 0);
      estusChip.classList.toggle("is-cooling", drinkRatio > 0.02 || charges <= 0);
      if (drinkRatio > 0.02) {
        estusChip.style.setProperty("--slot-cd", `${Math.round(drinkRatio * 100)}%`);
      } else if (charges <= 0) {
        estusChip.style.setProperty("--slot-cd", "100%");
      }
      this.slotRow.append(estusChip);
    }
    const cdRatio = Math.max(0, Math.min(1, model.skillCooldownRatio ?? 0));
    model.skillSlotNames.forEach((name, index) => {
      const isActive = index === model.activeSkillSlot;
      const chip = el("span", "action-hud-slot", `action-hud-slot-${index}`);
      chip.textContent = isActive ? `${index + 1} ${name}` : `${index + 1}`;
      chip.title = `${index + 1}: ${name}`;
      chip.classList.toggle("is-active", isActive);
      chip.classList.toggle("is-cooling", cdRatio > 0.02);
      if (cdRatio > 0.02) {
        chip.style.setProperty("--slot-cd", `${Math.round(cdRatio * 100)}%`);
      }
      if (isActive) chip.dataset.active = "true";
      this.slotRow.append(chip);
    });
  }

  private renderBoss(boss: ActionBossHudModel | undefined): void {
    if (!boss || boss.hp <= 0) {
      this.bossRoot.style.display = "none";
      return;
    }
    this.bossRoot.style.display = "";
    const titlePart = boss.title ? `${boss.title} · ` : "";
    const phasePart = boss.phase > 1 ? ` [P${boss.phase}]` : "";
    this.bossName.textContent = `${titlePart}${boss.name}${phasePart}`;
    const broken = boss.brokenMs > 0;
    this.bossRoot.classList.toggle("is-broken", broken);
    this.bossMeta.textContent = broken
      ? `BREAK! ${(boss.brokenMs / 1000).toFixed(1)}s`
      : `HP ${boss.hp}/${boss.maxHp}`;
    const hpRatio = boss.maxHp > 0 ? Math.max(0, Math.min(1, boss.hp / boss.maxHp)) : 0;
    this.bossHpFill.style.width = `${Math.round(hpRatio * 100)}%`;

    this.bossNotches.replaceChildren();
    for (const threshold of boss.thresholds) {
      const notch = el("span", "action-boss-notch");
      notch.style.left = `${Math.max(2, Math.min(98, threshold))}%`;
      this.bossNotches.append(notch);
    }

    const poiseRatio = broken
      ? 0
      : boss.maxPoise > 0
        ? Math.max(0, Math.min(1, boss.poise / boss.maxPoise))
        : 0;
    this.bossPoiseFill.style.width = `${Math.round(poiseRatio * 100)}%`;
  }

  private renderBanner(text: string | undefined): void {
    if (!text) {
      this.banner.style.display = "none";
      return;
    }
    this.banner.style.display = "";
    this.banner.textContent = text;
  }

  destroy(): void {
    this.root.remove();
    this.bossRoot.remove();
    this.banner.remove();
  }
}

export function mountActionHud(host: HTMLElement | null): ActionHud | null {
  if (!host) return null;
  return new ActionHud(host);
}
