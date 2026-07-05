import { isAxiosError } from "axios";
import { Save } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";

import {
  createPrompt,
  getPrompt,
  saveVersion,
} from "@/services/promptService";
import type { ValidationErrorResponse } from "@/types";
import { substituteVariables } from "@/utils/variables";

import PromptEditor from "./PromptEditor";
import type { PromptBuilderProps } from "./PromptBuilderProps";
import VariablePanel from "./VariablePanel";

function formatSavedAt(iso: string): string {
  return new Date(iso).toLocaleString();
}

function variableValuesStorageKey(promptId: string | undefined): string {
  return `promptsmith:var-values:${promptId ?? "draft"}`;
}

function readStoredVariableValues(
  promptId: string | undefined,
): Record<string, string> {
  try {
    const raw = sessionStorage.getItem(variableValuesStorageKey(promptId));
    if (!raw) {
      return {};
    }
    const parsed: unknown = JSON.parse(raw);
    if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
      return {};
    }
    const result: Record<string, string> = {};
    for (const [key, value] of Object.entries(parsed)) {
      if (typeof value === "string") {
        result[key] = value;
      }
    }
    return result;
  } catch {
    return {};
  }
}

function writeStoredVariableValues(
  promptId: string | undefined,
  values: Record<string, string>,
): void {
  try {
    sessionStorage.setItem(
      variableValuesStorageKey(promptId),
      JSON.stringify(values),
    );
  } catch {
    // sessionStorage may be unavailable
  }
}

function PromptBuilder({
  promptId,
  onStateChange,
  restoreTarget,
  onRestoreApplied,
}: PromptBuilderProps) {
  const [name, setName] = useState("");
  const [category, setCategory] = useState("");
  const [systemPrompt, setSystemPrompt] = useState("");
  const [humanPrompt, setHumanPrompt] = useState("");
  const [variables, setVariables] = useState<string[]>([]);
  const [variableValues, setVariableValues] = useState<Record<string, string>>(
    {},
  );
  const [currentPromptId, setCurrentPromptId] = useState<string | undefined>(
    promptId,
  );
  const [versionId, setVersionId] = useState<string | undefined>(undefined);
  const [versionNumber, setVersionNumber] = useState<number | null>(null);
  const [saveMessage, setSaveMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const isSavingRef = useRef(false);

  const loadPrompt = useCallback(async (id: string) => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const { prompt, latestVersion } = await getPrompt(id);
      setName(prompt.name);
      setCategory(prompt.category);
      setSystemPrompt(latestVersion.systemPrompt);
      setHumanPrompt(latestVersion.humanPrompt);
      setVariables(latestVersion.variables);
      setCurrentPromptId(prompt.id);
      setVersionId(latestVersion.id);
      setVersionNumber(latestVersion.versionNumber);
      const stored = readStoredVariableValues(prompt.id);
      const restored: Record<string, string> = {};
      for (const variable of latestVersion.variables) {
        if (stored[variable] !== undefined) {
          restored[variable] = stored[variable];
        }
      }
      setVariableValues(restored);
    } catch {
      setErrorMessage("Failed to load prompt.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (promptId) {
      void loadPrompt(promptId);
    } else {
      setVariableValues(readStoredVariableValues(undefined));
    }
  }, [promptId, loadPrompt]);

  useEffect(() => {
    writeStoredVariableValues(currentPromptId, variableValues);
  }, [currentPromptId, variableValues]);

  useEffect(() => {
    onStateChange?.({
      promptId: currentPromptId,
      versionId,
      systemPrompt,
      humanPrompt,
      variableValues,
    });
  }, [
    currentPromptId,
    versionId,
    systemPrompt,
    humanPrompt,
    variableValues,
    onStateChange,
  ]);

  useEffect(() => {
    if (!restoreTarget) {
      return;
    }
    setSystemPrompt(restoreTarget.systemPrompt);
    setHumanPrompt(restoreTarget.humanPrompt);
    setVariables(restoreTarget.variables);
    setVersionId(restoreTarget.id);
    setVersionNumber(restoreTarget.versionNumber);
    onRestoreApplied?.();
  }, [restoreTarget, onRestoreApplied]);

  const handleVariableValueChange = (variable: string, value: string) => {
    setVariableValues((prev) => ({ ...prev, [variable]: value }));
  };

  const handleSave = async () => {
    if (isSavingRef.current) {
      return;
    }
    setErrorMessage(null);
    setSaveMessage(null);

    const trimmedName = name.trim();
    if (!trimmedName) {
      setErrorMessage("Prompt name is required.");
      return;
    }
    if (!humanPrompt.trim()) {
      setErrorMessage("Human prompt is required before saving.");
      return;
    }
    if (!systemPrompt.trim()) {
      setErrorMessage("System prompt is required before saving.");
      return;
    }

    isSavingRef.current = true;
    setIsSaving(true);
    try {
      if (currentPromptId) {
        const { version } = await saveVersion(currentPromptId, {
          system_prompt: systemPrompt,
          human_prompt: humanPrompt,
        });
        setVersionId(version.id);
        setVersionNumber(version.versionNumber);
        setSaveMessage(
          `Version ${version.versionNumber} saved at ${formatSavedAt(version.createdAt)}`,
        );
      } else {
        const { prompt, version } = await createPrompt({
          name: trimmedName,
          category: category.trim(),
          description: "",
          system_prompt: systemPrompt,
          human_prompt: humanPrompt,
        });
        setCurrentPromptId(prompt.id);
        setVersionId(version.id);
        setVersionNumber(version.versionNumber);
        writeStoredVariableValues(prompt.id, variableValues);
        setSaveMessage(
          `Version ${version.versionNumber} saved at ${formatSavedAt(version.createdAt)}`,
        );
      }
    } catch (error) {
      if (isAxiosError(error) && error.response?.status === 422) {
        const data = error.response.data as ValidationErrorResponse;
        const msg = data.errors?.map((e) => e.message).join(" ") ?? "Validation failed.";
        setErrorMessage(msg);
      } else if (isAxiosError(error) && error.response?.data?.detail) {
        const detail = error.response.data.detail;
        setErrorMessage(
          typeof detail === "string" ? detail : "Failed to save prompt.",
        );
      } else {
        setErrorMessage("Failed to save prompt.");
      }
    } finally {
      isSavingRef.current = false;
      setIsSaving(false);
    }
  };

  const resolvedSystem = substituteVariables(systemPrompt, variableValues);
  const resolvedHuman = substituteVariables(humanPrompt, variableValues);

  return (
    <div className="flex h-full flex-col">
      <div className="mb-4 flex flex-wrap items-end gap-3 border-b border-gray-200 pb-4">
        <div className="min-w-[12rem] flex-1">
          <label className="mb-1 block text-xs font-medium text-gray-600">
            Prompt Name
          </label>
          <input
            data-testid="prompt-name-input"
            type="text"
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="My prompt"
            disabled={isLoading}
          />
          {!name.trim() && (
            <p
              data-testid="name-validation-hint"
              className="mt-1 text-xs text-red-600"
            >
              Prompt name is required.
            </p>
          )}
        </div>
        <div className="min-w-[10rem] flex-1">
          <label className="mb-1 block text-xs font-medium text-gray-600">
            Category
          </label>
          <input
            type="text"
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            placeholder="e.g. support"
            disabled={isLoading}
          />
        </div>
        <button
          data-testid="save-prompt-button"
          type="button"
          onClick={() => void handleSave()}
          disabled={isSaving || isLoading || !name.trim()}
          className="inline-flex items-center gap-2 rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
        >
          <Save className="h-4 w-4" />
          {isSaving ? "Saving..." : "Save"}
        </button>
        {versionNumber !== null && (
          <span
            data-testid="version-badge"
            className="inline-flex items-center rounded-full bg-purple-100 px-3 py-1 text-sm font-semibold text-purple-800"
          >
            v{versionNumber}
          </span>
        )}
      </div>

      {errorMessage && (
        <p
          data-testid="save-error-banner"
          className="mb-3 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700"
        >
          {errorMessage}
        </p>
      )}
      {saveMessage && (
        <p className="mb-3 rounded-md bg-green-50 px-3 py-2 text-sm text-green-700">
          {saveMessage}
        </p>
      )}

      <div className="grid flex-1 grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          {isLoading ? (
            <p className="text-sm text-gray-500">Loading prompt...</p>
          ) : (
            <PromptEditor
              systemPrompt={systemPrompt}
              humanPrompt={humanPrompt}
              onSystemChange={setSystemPrompt}
              onHumanChange={setHumanPrompt}
              onVariablesChange={setVariables}
            />
          )}
        </div>
        <div>
          <h3 className="mb-3 text-sm font-semibold text-gray-700">
            Variables
          </h3>
          <VariablePanel
            variables={variables}
            values={variableValues}
            onValueChange={handleVariableValueChange}
          />
          {(resolvedSystem || resolvedHuman) && variables.length > 0 && (
            <div className="mt-6">
              <h3 className="mb-2 text-sm font-semibold text-gray-700">
                Substitution Preview
              </h3>
              <div className="rounded-md border border-gray-200 bg-gray-50 p-3 font-mono text-xs text-gray-800">
                <p className="mb-2 font-medium text-gray-600">System</p>
                <pre className="mb-3 whitespace-pre-wrap">{resolvedSystem}</pre>
                <p className="mb-2 font-medium text-gray-600">Human</p>
                <pre className="whitespace-pre-wrap">{resolvedHuman}</pre>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default PromptBuilder;
