import type { ModelOption, ModelSelectorProps } from "./ModelSelectorProps";

const MODEL_OPTIONS: ModelOption[] = [
  {
    key: "groq",
    name: "Groq",
    modelId: "llama3-70b",
    badge: "Fastest",
    logoLabel: "G",
    logoClass: "bg-orange-500",
  },
  {
    key: "gemini",
    name: "Gemini",
    modelId: "gemini-1.5-flash",
    badge: "Google",
    logoLabel: "Ge",
    logoClass: "bg-blue-500",
  },
  {
    key: "cohere",
    name: "Cohere",
    modelId: "command-r",
    badge: "Free",
    logoLabel: "C",
    logoClass: "bg-emerald-500",
  },
];

function ModelSelector({
  selectedModels,
  onToggle,
  temperature,
  maxTokens,
  onTemperatureChange,
  onMaxTokensChange,
}: ModelSelectorProps) {
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        {MODEL_OPTIONS.map((model) => {
          const isSelected = selectedModels.includes(model.key);
          return (
            <button
              key={model.key}
              data-testid={`model-toggle-${model.key}`}
              type="button"
              onClick={() => onToggle(model.key)}
              className={`flex items-center gap-3 rounded-lg border-2 p-4 text-left transition-colors ${
                isSelected
                  ? "border-purple-500 bg-purple-50"
                  : "border-gray-200 bg-white hover:border-gray-300"
              }`}
            >
              <div
                className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-sm font-bold text-white ${model.logoClass}`}
              >
                {model.logoLabel}
              </div>
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-gray-900">
                    {model.name}
                  </span>
                  <span className="rounded bg-gray-100 px-1.5 py-0.5 text-xs text-gray-600">
                    {model.badge}
                  </span>
                </div>
                <p className="truncate text-xs text-gray-500">{model.modelId}</p>
              </div>
              <div
                className={`h-5 w-9 shrink-0 rounded-full p-0.5 transition-colors ${
                  isSelected ? "bg-purple-500" : "bg-gray-300"
                }`}
              >
                <div
                  className={`h-4 w-4 rounded-full bg-white shadow transition-transform ${
                    isSelected ? "translate-x-4" : "translate-x-0"
                  }`}
                />
              </div>
            </button>
          );
        })}
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label className="mb-1 flex justify-between text-sm font-medium text-gray-700">
            <span>Temperature</span>
            <span className="text-gray-500">{temperature.toFixed(1)}</span>
          </label>
          <input
            data-testid="temperature-slider"
            type="range"
            min={0}
            max={1}
            step={0.1}
            value={temperature}
            onChange={(e) => onTemperatureChange(parseFloat(e.target.value))}
            className="w-full accent-purple-600"
          />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium text-gray-700">
            Max Tokens
          </label>
          <input
            data-testid="max-tokens-input"
            type="number"
            min={100}
            max={4000}
            value={maxTokens}
            onChange={(e) => onMaxTokensChange(Number(e.target.value))}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-purple-500 focus:outline-none focus:ring-1 focus:ring-purple-500"
          />
        </div>
      </div>
    </div>
  );
}

export default ModelSelector;
