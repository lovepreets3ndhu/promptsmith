import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";

import SideBySide from "@/components/Comparison/SideBySide";
import CodeSnippet from "@/components/ExportPanel/CodeSnippet";
import ModelSelector from "@/components/ModelRunner/ModelSelector";
import RunButton from "@/components/ModelRunner/RunButton";
import PromptBuilder from "@/components/PromptBuilder";
import VersionDiff from "@/components/VersionHistory/VersionDiff";
import VersionList from "@/components/VersionHistory/VersionList";
import { getVersions, updateVersionTag } from "@/services/promptService";
import { useRunStore } from "@/stores/runStore";
import type { PromptBuilderState, PromptVersion } from "@/types";

function BuilderPage() {
  const [searchParams] = useSearchParams();
  const promptId = searchParams.get("promptId") ?? undefined;

  const [promptState, setPromptState] = useState<PromptBuilderState>({
    systemPrompt: "",
    humanPrompt: "",
    variableValues: {},
  });
  const [selectedModels, setSelectedModels] = useState<string[]>([]);
  const [temperature, setTemperature] = useState(0.7);
  const [maxTokens, setMaxTokens] = useState(1024);
  const [versions, setVersions] = useState<PromptVersion[]>([]);
  const [compareVersion, setCompareVersion] = useState<PromptVersion | null>(
    null,
  );
  const [restoreTarget, setRestoreTarget] = useState<PromptVersion | null>(
    null,
  );

  const {
    currentRun,
    outputs,
    isRunning,
    error: runError,
    runCount,
    runningModels,
    outputErrors,
    executeRun,
    updateOutputScore,
  } = useRunStore();

  const handlePromptStateChange = useCallback((state: PromptBuilderState) => {
    setPromptState(state);
  }, []);

  const handleRestoreApplied = useCallback(() => {
    setRestoreTarget(null);
  }, []);

  useEffect(() => {
    if (!promptState.promptId) {
      setVersions([]);
      setCompareVersion(null);
      return;
    }

    void getVersions(promptState.promptId)
      .then(setVersions)
      .catch(() => setVersions([]));
  }, [promptState.promptId, promptState.versionId]);

  const handleToggleModel = (modelKey: string) => {
    setSelectedModels((prev) =>
      prev.includes(modelKey)
        ? prev.filter((m) => m !== modelKey)
        : [...prev, modelKey],
    );
  };

  const activeVersion = versions.find((v) => v.id === promptState.versionId);

  const canRun =
    selectedModels.length > 0 &&
    promptState.systemPrompt.trim().length > 0 &&
    promptState.humanPrompt.trim().length > 0 &&
    Boolean(promptState.promptId) &&
    Boolean(promptState.versionId);

  const handleRun = async () => {
    if (!promptState.promptId || !promptState.versionId) return;

    await executeRun({
      promptId: promptState.promptId,
      versionId: promptState.versionId,
      systemPrompt: promptState.systemPrompt,
      humanPrompt: promptState.humanPrompt,
      variableValues: promptState.variableValues,
      models: selectedModels,
      temperature,
      maxTokens,
    });
  };

  const handleRetry = async (modelKey: string) => {
    if (!promptState.promptId || !promptState.versionId) return;

    await executeRun({
      promptId: promptState.promptId,
      versionId: promptState.versionId,
      systemPrompt: promptState.systemPrompt,
      humanPrompt: promptState.humanPrompt,
      variableValues: promptState.variableValues,
      models: [modelKey],
      temperature,
      maxTokens,
    });
  };

  const handleTagStable = async (version: PromptVersion) => {
    if (!promptState.promptId) return;
    try {
      await updateVersionTag(promptState.promptId, version.id, "stable");
      const updated = await getVersions(promptState.promptId);
      setVersions(updated);
    } catch {
      // ignore
    }
  };

  return (
    <div className="mx-auto max-w-7xl p-6">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Builder</h1>

      <section className="mb-8">
        <PromptBuilder
          promptId={promptId}
          onStateChange={handlePromptStateChange}
          restoreTarget={restoreTarget}
          onRestoreApplied={handleRestoreApplied}
        />
      </section>

      <div className="mb-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="mb-4 text-lg font-semibold text-gray-900">
            Version History
          </h2>
          <VersionList
            versions={versions}
            activeVersionId={promptState.versionId}
            onSelect={setCompareVersion}
            onRestore={setRestoreTarget}
            onTagStable={(version) => void handleTagStable(version)}
          />
          {compareVersion && activeVersion && compareVersion.id !== activeVersion.id && (
            <div className="mt-4">
              <h3 className="mb-2 text-sm font-semibold text-gray-700">
                Compare with active version
              </h3>
              <VersionDiff versionA={compareVersion} versionB={activeVersion} />
            </div>
          )}
        </section>

        <section className="rounded-lg border border-gray-200 bg-white p-6">
          <h2 className="mb-4 text-lg font-semibold text-gray-900">
            Export Panel
          </h2>
          <CodeSnippet
            systemPrompt={promptState.systemPrompt}
            humanPrompt={promptState.humanPrompt}
            variableValues={promptState.variableValues}
          />
        </section>
      </div>

      <section className="mb-6 space-y-4 rounded-lg border border-gray-200 bg-white p-6">
        <h2 className="text-lg font-semibold text-gray-900">Model Runner</h2>
        <ModelSelector
          selectedModels={selectedModels}
          onToggle={handleToggleModel}
          temperature={temperature}
          maxTokens={maxTokens}
          onTemperatureChange={setTemperature}
          onMaxTokensChange={setMaxTokens}
        />
        <div className="flex flex-col gap-2">
          <RunButton
            isRunning={isRunning}
            disabled={!canRun}
            onClick={() => void handleRun()}
          />
          {!promptState.promptId && (
            <p className="text-sm text-amber-600">
              Save your prompt before running models.
            </p>
          )}
          {runError && (
            <p className="text-sm text-red-600">{runError}</p>
          )}
        </div>
      </section>

      <section>
        <SideBySide
          selectedModels={selectedModels}
          outputs={outputs}
          outputErrors={outputErrors}
          isRunning={isRunning}
          runningModels={runningModels}
          runNumber={runCount}
          runTimestamp={currentRun?.createdAt ?? null}
          onScoreChange={(outputId, score) =>
            void updateOutputScore(outputId, score)
          }
          onRetry={(modelKey) => void handleRetry(modelKey)}
        />
      </section>
    </div>
  );
}

export default BuilderPage;
