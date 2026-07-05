import { Copy, Star } from "lucide-react";
import { useState } from "react";

import type { OutputCardProps } from "./OutputCardProps";

const MODEL_BADGE_STYLES: Record<string, string> = {
  groq: "bg-orange-100 text-orange-800",
  gemini: "bg-blue-100 text-blue-800",
  cohere: "bg-emerald-100 text-emerald-800",
};

const MODEL_LABELS: Record<string, string> = {
  groq: "Groq",
  gemini: "Gemini",
  cohere: "Cohere",
};

function OutputCard({
  modelKey,
  output,
  isLoading,
  error,
  onScoreChange,
  onRetry,
}: OutputCardProps) {
  const [copied, setCopied] = useState(false);
  const displayName = MODEL_LABELS[modelKey] ?? modelKey;

  const handleCopy = async () => {
    if (!output?.outputText) return;
    await navigator.clipboard.writeText(output.outputText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (isLoading) {
    const badgeStyle =
      MODEL_BADGE_STYLES[modelKey] ?? "bg-gray-100 text-gray-800";
    return (
      <div
        data-testid={`output-card-${modelKey}`}
        className="rounded-lg border border-gray-200 bg-white p-4"
      >
        <div className="mb-3 flex items-center gap-2">
          <span
            className={`rounded-full px-2.5 py-0.5 text-xs font-semibold opacity-60 ${badgeStyle}`}
          >
            {displayName}
          </span>
          <div className="h-5 w-12 animate-pulse rounded bg-gray-200" />
        </div>
        <div className="space-y-2" data-testid={`loading-indicator-${modelKey}`}>
          <div className="h-4 w-full animate-pulse rounded bg-gray-200" />
          <div className="h-4 w-full animate-pulse rounded bg-gray-200" />
          <div className="h-4 w-3/4 animate-pulse rounded bg-gray-200" />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div
        data-testid={`error-card-${modelKey}`}
        className="rounded-lg border-2 border-red-300 bg-red-50 p-4"
      >
        <p className="mb-2 text-sm font-medium text-red-800">
          {displayName} failed
        </p>
        <p className="mb-3 text-sm text-red-700">{error}</p>
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="rounded-md bg-red-600 px-3 py-1.5 text-sm text-white hover:bg-red-700"
          >
            Retry
          </button>
        )}
      </div>
    );
  }

  if (!output) {
    return null;
  }

  const badgeStyle =
    MODEL_BADGE_STYLES[output.modelName] ?? "bg-gray-100 text-gray-800";
  const autoScore = output.autoScore ?? 0;
  const judgeModel = output.scoreBreakdown?.judge_model ?? "";

  return (
    <div
      data-testid={`output-card-${modelKey}`}
      className="relative rounded-lg border border-gray-200 bg-white p-4"
    >
      <button
        data-testid={`copy-button-${modelKey}`}
        type="button"
        onClick={() => void handleCopy()}
        className="absolute right-3 top-3 rounded p-1 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
        title="Copy output"
      >
        <Copy className="h-4 w-4" />
      </button>
      {copied && (
        <span className="absolute right-10 top-3 text-xs text-green-600">
          Copied!
        </span>
      )}

      <div className="mb-3 flex flex-wrap items-center gap-2 pr-8">
        <span
          className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${badgeStyle}`}
        >
          {MODEL_LABELS[output.modelName] ?? output.modelName}
        </span>
        <span
          data-testid={`response-time-${modelKey}`}
          className="rounded bg-gray-100 px-2 py-0.5 text-xs text-gray-600"
        >
          {output.responseTimeMs}ms
        </span>
      </div>

      <pre className="mb-4 max-h-64 overflow-auto rounded-md bg-gray-50 p-3">
        <code
          data-testid={`output-text-${modelKey}`}
          className="whitespace-pre-wrap font-mono text-sm text-gray-800"
        >
          {output.outputText || "(empty response)"}
        </code>
      </pre>

      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-gray-100 pt-3">
        <div data-testid={`star-rating-${modelKey}`} className="flex items-center gap-1">
          {[1, 2, 3, 4, 5].map((star) => (
            <button
              key={star}
              type="button"
              data-testid={`star-${modelKey}-${star}`}
              onClick={() => onScoreChange(star)}
              className="p-0.5"
            >
              <Star
                className={`h-5 w-5 ${
                  (output.manualScore ?? 0) >= star
                    ? "fill-yellow-400 text-yellow-400"
                    : "text-gray-300"
                }`}
              />
            </button>
          ))}
        </div>
        <div className="flex flex-col items-end gap-1">
          <div
            data-testid={`auto-score-${modelKey}`}
            className="group relative cursor-default rounded bg-purple-100 px-2 py-1 text-xs font-medium text-purple-800"
            title={
              output.scoreBreakdown
                ? `Relevance ${output.scoreBreakdown.relevance} | Clarity ${output.scoreBreakdown.clarity} | Completeness ${output.scoreBreakdown.completeness}`
                : undefined
            }
          >
            Score: {autoScore.toFixed(1)}/10
            {output.scoreBreakdown && (
              <div className="pointer-events-none absolute bottom-full right-0 z-10 mb-1 hidden whitespace-nowrap rounded bg-gray-900 px-2 py-1 text-xs text-white group-hover:block">
                Relevance {output.scoreBreakdown.relevance} | Clarity{" "}
                {output.scoreBreakdown.clarity} | Completeness{" "}
                {output.scoreBreakdown.completeness}
              </div>
            )}
          </div>
          {judgeModel && (
            <span
              data-testid={`judge-model-${modelKey}`}
              className="text-xs text-gray-500"
            >
              Judge: {judgeModel}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}

export default OutputCard;
