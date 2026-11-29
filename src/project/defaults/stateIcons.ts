// 기본 상태가 목록과 편집에서 같은 번들 아이콘을 쓰게 한다. 저자가 이미 고른 아이콘은 덮지 않는다.
import type { StateRecord } from "@/project/types";

export const KNOCKOUT_STATE_ICON_ID = "cc0-jetrel-phoenix-down";

const DEFAULT_STATE_ICONS: Readonly<Record<string, string>> = {
  state_poison: "cc0-jetrel-poison-vial",
  state_sleep: "cc0-jetrel-sleeping-powder",
  state_attack_up: "cc0-jetrel-iron-sword",
  state_defense_up: "cc0-jetrel-iron-shield",
  state_defense_down: "cc0-jetrel-leather-patch",
  state_attack_down: "cc0-jetrel-claw",
  state_agility_up: "cc0-jetrel-boots",
  state_agility_down: "cc0-jetrel-rope",
  state_paralysis: "cc0-jetrel-thunder-stone",
  state_stun: "cc0-jetrel-bomb",
  state_deep_poison: "cc0-jetrel-poison-dart",
  state_regen: "cc0-jetrel-herb-green",
  state_silence: "cc0-jetrel-scroll",
  state_blind: "cc0-jetrel-smoke-bomb",
  state_confusion: "cc0-jetrel-mushroom",
  state_stop: "cc0-jetrel-clock",
  state_protect: "cc0-jetrel-oak-shield",
  state_shell: "cc0-jetrel-gem-sapphire",
  state_berserk: "cc0-jetrel-fang",
  state_petrify: "cc0-jetrel-earth-ore",
  state_wet: "cc0-jetrel-water-flask",
  state_oiled: "cc0-jetrel-oil",
  state_counter: "cc0-jetrel-throwing-knife",
  state_taunt: "cc0-jetrel-bell",
  state_cover: "cc0-jetrel-cloak",
  state_evade: "cc0-jetrel-wind-feather",
  state_reflect: "cc0-jetrel-mirror",
  state_rage: "cc0-jetrel-fire-bomb",
  state_zombie: "cc0-jetrel-bone",
  state_reraise: "cc0-jetrel-elixir",
  state_form_stone: "cc0-jetrel-coal",
  state_doom: "cc0-jetrel-candle",
};

export function withDefaultStateIcons(records: readonly StateRecord[]): StateRecord[] {
  return records.map((record) => {
    const icon = DEFAULT_STATE_ICONS[record.id];
    return icon && !record.iconResourceId ? { ...record, iconResourceId: icon } : record;
  });
}
