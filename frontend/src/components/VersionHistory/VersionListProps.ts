import type { PromptVersion } from "@/types";

export interface VersionListProps {
  versions: PromptVersion[];
  activeVersionId?: string;
  onSelect: (version: PromptVersion) => void;
  onRestore: (version: PromptVersion) => void;
  onTagStable?: (version: PromptVersion) => void;
}
