import type { Output } from "@/types";

export interface SideBySideProps {
  selectedModels: string[];
  outputs: Output[];
  outputErrors: Record<string, string>;
  isRunning: boolean;
  runningModels: string[];
  runNumber: number;
  runTimestamp: string | null;
  onScoreChange: (outputId: string, score: number) => void;
  onRetry: (modelKey: string) => void;
}
