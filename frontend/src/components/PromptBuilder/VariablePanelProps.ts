export interface VariablePanelProps {
  variables: string[];
  values: Record<string, string>;
  onValueChange: (variable: string, value: string) => void;
}
