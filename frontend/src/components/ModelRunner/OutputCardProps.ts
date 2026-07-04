import type { Output } from "@/types";

export interface OutputCardProps {
  modelKey: string;
  output: Output | null;
  isLoading: boolean;
  error: string | null;
  onScoreChange: (score: number) => void;
  onRetry?: () => void;
}
