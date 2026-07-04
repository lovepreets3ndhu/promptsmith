import type { PromptBuilderState, PromptVersion } from "@/types";

export interface PromptBuilderProps {
  promptId?: string;
  onStateChange?: (state: PromptBuilderState) => void;
  restoreTarget?: PromptVersion | null;
  onRestoreApplied?: () => void;
}
