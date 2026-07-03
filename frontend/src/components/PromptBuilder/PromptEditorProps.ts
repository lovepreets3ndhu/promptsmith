export interface PromptEditorProps {
  systemPrompt: string;
  humanPrompt: string;
  onSystemChange: (value: string) => void;
  onHumanChange: (value: string) => void;
  onVariablesChange: (variableNames: string[]) => void;
}
