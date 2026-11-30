import type { WfcThemeId } from "@/editor/wfc/types";
import type { WfcDensity } from "@/editor/wfc/props";

export type RegionPromptPlan = {
  readonly theme: WfcThemeId;
  readonly pond: boolean;
  readonly density: WfcDensity;
  /** True when the text itself named a density, so it wins over the prompt's density buttons. */
  readonly densityNamed?: boolean;
};

/** Short region words become one WFC fill. Anything else is left for the assistant. */
export function interpretRegionPrompt(text: string): RegionPromptPlan | null {
  const trimmed = text.trim();
  if (!trimmed) return null;
  const pond = /연못|호수|웅덩/u.test(trimmed);
  const density: WfcDensity = /빽빽|울창|dense/iu.test(trimmed) ? "dense" : /드문|듬성|몇 그루|sparse/iu.test(trimmed) ? "sparse" : "normal";
  if (/밭|논|경작|농장/u.test(trimmed) && !/숲/u.test(trimmed)) return { theme: "field", pond: false, density };
  if (/마을|골목|마당/u.test(trimmed) && !/숲/u.test(trimmed)) return { theme: "village", pond: false, density };
  const named = /빽빽|울창|dense|드문|듬성|몇 그루|sparse|보통|normal/iu.test(trimmed);
  if (/숲|나무|수풀/u.test(trimmed) || pond) {
    const forestDensity: WfcDensity = /보통|normal/iu.test(trimmed) ? "normal" : density === "normal" ? "dense" : density;
    return named ? { theme: "forest", pond, density: forestDensity, densityNamed: true } : { theme: "forest", pond, density: forestDensity };
  }
  return null;
}
