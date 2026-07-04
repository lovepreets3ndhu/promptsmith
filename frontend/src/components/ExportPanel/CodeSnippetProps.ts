export interface CodeSnippetProps {
  systemPrompt: string;
  humanPrompt: string;
  variableValues: Record<string, string>;
  model?: string;
}

export type SnippetTab = "python" | "typescript" | "curl";
