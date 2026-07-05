import { useCallback, useEffect } from "react";

import { extractVariables, highlightVariables } from "@/utils/variables";

import type { PromptEditorProps } from "./PromptEditorProps";

function PromptEditor({
  systemPrompt,
  humanPrompt,
  onSystemChange,
  onHumanChange,
  onVariablesChange,
}: PromptEditorProps) {
  const notifyVariables = useCallback(
    (system: string, human: string) => {
      onVariablesChange(extractVariables(system, human));
    },
    [onVariablesChange],
  );

  useEffect(() => {
    notifyVariables(systemPrompt, humanPrompt);
  }, [systemPrompt, humanPrompt, notifyVariables]);

  const handleSystemChange = (value: string) => {
    onSystemChange(value);
    notifyVariables(value, humanPrompt);
  };

  const handleHumanChange = (value: string) => {
    onHumanChange(value);
    notifyVariables(systemPrompt, value);
  };

  const textareaClass =
    "w-full min-h-[9rem] resize-y rounded-md border border-gray-300 bg-white px-3 py-2 font-mono text-sm text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500";

  return (
    <div className="flex flex-col gap-6">
      <div>
        <label className="mb-1 block text-sm font-medium text-gray-700">
          System Prompt
        </label>
        <textarea
          data-testid="system-prompt-editor"
          rows={6}
          className={textareaClass}
          value={systemPrompt}
          onChange={(e) => handleSystemChange(e.target.value)}
          placeholder="You are a helpful assistant..."
        />
        <p className="mt-1 text-xs text-gray-500">
          {systemPrompt.length} characters
        </p>
        {systemPrompt.length > 0 && (
          <div className="mt-2 rounded-md border border-gray-200 bg-gray-50 p-3">
            <p className="mb-1 text-xs font-medium text-gray-500">Preview</p>
            <pre
              className="whitespace-pre-wrap font-mono text-sm text-gray-800"
              dangerouslySetInnerHTML={{
                __html: highlightVariables(systemPrompt),
              }}
            />
          </div>
        )}
      </div>

      <div>
        <label className="mb-1 block text-sm font-medium text-gray-700">
          Human Prompt / User Message
        </label>
        <textarea
          data-testid="human-prompt-editor"
          rows={6}
          className={textareaClass}
          value={humanPrompt}
          onChange={(e) => handleHumanChange(e.target.value)}
          placeholder="Write your prompt here. Use {{variable_name}} for variables."
        />
        <p className="mt-1 text-xs text-gray-500">
          {humanPrompt.length} characters
        </p>
        {humanPrompt.length > 0 && (
          <div className="mt-2 rounded-md border border-gray-200 bg-gray-50 p-3">
            <p className="mb-1 text-xs font-medium text-gray-500">Preview</p>
            <pre
              className="whitespace-pre-wrap font-mono text-sm text-gray-800"
              dangerouslySetInnerHTML={{
                __html: highlightVariables(humanPrompt),
              }}
            />
          </div>
        )}
      </div>
    </div>
  );
}

export default PromptEditor;
