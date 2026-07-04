import type { ExportSnippetPayload, ExportSnippets } from "@/types";
import apiClient from "./apiClient";

export interface ExportSnippetParams {
  systemPrompt: string;
  humanPrompt: string;
  model?: string;
  variableValues: Record<string, string>;
}

export async function fetchSnippets(
  params: ExportSnippetParams,
): Promise<ExportSnippets> {
  const payload: ExportSnippetPayload = {
    system_prompt: params.systemPrompt,
    human_prompt: params.humanPrompt,
    model: params.model ?? "llama3-70b-8192",
    variable_values: params.variableValues,
  };

  const { data } = await apiClient.post<ExportSnippets>(
    "/export/snippet",
    payload,
  );
  return data;
}
