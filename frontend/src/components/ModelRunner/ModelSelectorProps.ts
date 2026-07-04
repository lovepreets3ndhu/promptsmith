export interface ModelSelectorProps {
  selectedModels: string[];
  onToggle: (modelKey: string) => void;
  temperature: number;
  maxTokens: number;
  onTemperatureChange: (value: number) => void;
  onMaxTokensChange: (value: number) => void;
}

export interface ModelOption {
  key: string;
  name: string;
  modelId: string;
  badge: string;
  logoLabel: string;
  logoClass: string;
}
