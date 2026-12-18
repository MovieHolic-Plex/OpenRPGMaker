// Synchronous Settings entry point used by tests and preloaded callers.
// Start Screen runtime imports ./settingsShell directly so General/About open instantly
// and the AI tab lazily loads the editor AI form without blocking dialog open.
import { renderAiSettingsForm } from "@/editor/panels/aiSettingsModal";
import { openSettingsShell, type SettingsTab } from "./settingsShell";

export type { SettingsTab } from "./settingsShell";

export function openSettingsDialog(options: {
  readonly tab?: SettingsTab;
  readonly onConnectionChange?: () => void;
  readonly onClose?: () => void;
} = {}): { close(): void } {
  return openSettingsShell({ ...options, renderAiForm: renderAiSettingsForm });
}
