import type { Output } from "@/types";

import OutputCard from "@/components/ModelRunner/OutputCard";

import type { SideBySideProps } from "./SideBySideProps";

const MODEL_LABELS: Record<string, string> = {
  groq: "Groq",
  gemini: "Gemini",
  cohere: "Cohere",
};

function gridColsClass(count: number): string {
  if (count >= 3) return "grid-cols-1 md:grid-cols-3";
  if (count === 2) return "grid-cols-1 md:grid-cols-2";
  return "grid-cols-1";
}

function SideBySide({
  selectedModels,
  outputs,
  outputErrors,
  isRunning,
  runningModels,
  runNumber,
  runTimestamp,
  onScoreChange,
  onRetry,
}: SideBySideProps) {
  if (
    selectedModels.length === 0 &&
    !isRunning &&
    outputs.length === 0 &&
    Object.keys(outputErrors).length === 0
  ) {
    return null;
  }

  const winner = outputs.reduce<Output | null>((best, current) => {
    if (!current.outputText) return best;
    const currentScore = current.autoScore ?? 0;
    const bestScore = best?.autoScore ?? 0;
    return currentScore > bestScore ? current : best;
  }, null);

  return (
    <div className="mt-6 space-y-4">
      {runNumber > 0 && runTimestamp && (
        <p className="text-sm font-medium text-gray-600">
          Run #{runNumber} — {new Date(runTimestamp).toLocaleString()}
        </p>
      )}

      <div className={`grid gap-4 ${gridColsClass(selectedModels.length)}`}>
        {selectedModels.map((modelKey) => {
          const output = outputs.find((o) => o.modelName === modelKey) ?? null;
          const error = outputErrors[modelKey] ?? null;
          const loading = isRunning && runningModels.includes(modelKey);

          return (
            <OutputCard
              key={modelKey}
              modelKey={modelKey}
              output={output}
              isLoading={loading}
              error={error}
              onScoreChange={(score) => {
                if (output) {
                  onScoreChange(output.id, score);
                }
              }}
              onRetry={() => onRetry(modelKey)}
            />
          );
        })}
      </div>

      {winner && winner.autoScore !== null && (
        <div
          data-testid="winner-badge"
          className="rounded-lg border border-yellow-200 bg-yellow-50 px-4 py-2 text-sm font-medium text-yellow-900"
        >
          Best Output: {MODEL_LABELS[winner.modelName] ?? winner.modelName} (
          {winner.autoScore.toFixed(1)}/10)
        </div>
      )}
    </div>
  );
}

export default SideBySide;
