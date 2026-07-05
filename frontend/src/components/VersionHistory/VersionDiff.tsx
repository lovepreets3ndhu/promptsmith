import { computeLineDiff } from "@/utils/diff";
import type { DiffLine } from "@/utils/diff";

import type { VersionDiffProps } from "./VersionDiffProps";

function diffLineClass(kind: DiffLine["kind"]): string {
  switch (kind) {
    case "removed":
      return "bg-red-100 text-red-900";
    case "added":
      return "bg-green-100 text-green-900";
    default:
      return "bg-white text-gray-800";
  }
}

function diffPrefix(kind: DiffLine["kind"]): string {
  switch (kind) {
    case "removed":
      return "- ";
    case "added":
      return "+ ";
    default:
      return "  ";
  }
}

interface PromptDiffBlockProps {
  title: string;
  textA: string;
  textB: string;
}

function PromptDiffBlock({ title, textA, textB }: PromptDiffBlockProps) {
  const lines = computeLineDiff(textA, textB);

  return (
    <div className="mb-4">
      <h4 className="mb-2 text-sm font-semibold text-gray-700">{title}</h4>
      <div className="overflow-auto rounded-md border border-gray-200 font-mono text-xs">
        {lines.map((line, index) => (
          <div
            key={`${line.kind}-${index}`}
            className={`whitespace-pre-wrap px-2 py-0.5 ${diffLineClass(line.kind)}`}
          >
            {diffPrefix(line.kind)}
            {line.text}
          </div>
        ))}
      </div>
    </div>
  );
}

function VersionDiff({ versionA, versionB }: VersionDiffProps) {
  return (
    <div
      data-testid="version-diff-panel"
      className="rounded-lg border border-gray-200 bg-white p-4"
    >
      <div className="mb-4 flex flex-wrap gap-4 text-xs text-gray-600">
        <span>
          A: v{versionA.versionNumber}
          {versionA.tag ? ` (${versionA.tag})` : ""}
        </span>
        <span>
          B: v{versionB.versionNumber}
          {versionB.tag ? ` (${versionB.tag})` : ""}
        </span>
      </div>
      <PromptDiffBlock
        title="System Prompt"
        textA={versionA.systemPrompt}
        textB={versionB.systemPrompt}
      />
      <PromptDiffBlock
        title="Human Prompt"
        textA={versionA.humanPrompt}
        textB={versionB.humanPrompt}
      />
    </div>
  );
}

export default VersionDiff;
