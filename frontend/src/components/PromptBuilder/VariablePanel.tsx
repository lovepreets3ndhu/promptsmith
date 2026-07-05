import type { VariablePanelProps } from "./VariablePanelProps";

function VariablePanel({
  variables,
  values,
  onValueChange,
}: VariablePanelProps) {
  if (variables.length === 0) {
    return (
      <div
        data-testid="variable-panel"
        className="rounded-md border border-dashed border-gray-300 bg-gray-50 p-4 text-sm text-gray-500"
      >
        Type {"{{variable_name}}"} in your prompt to add variables here.
      </div>
    );
  }

  return (
    <div data-testid="variable-panel" className="flex flex-col gap-4">
      {variables.map((variable) => (
        <div key={variable} data-testid={`variable-entry-${variable}`}>
          <span className="mb-1 inline-block rounded bg-yellow-200 px-2 py-0.5 font-mono text-xs text-yellow-900">
            {`{{${variable}}}`}
          </span>
          <input
            data-testid={`variable-input-${variable}`}
            type="text"
            className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            value={values[variable] ?? ""}
            placeholder={`Enter test value for {{${variable}}}`}
            onChange={(e) => onValueChange(variable, e.target.value)}
          />
        </div>
      ))}
    </div>
  );
}

export default VariablePanel;
