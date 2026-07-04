import type { PromptBuilderState } from "@/types";

export interface PromptBuilderProps {
  promptId?: string;
  onStateChange?: (state: PromptBuilderState) => void;
}
