import type {
  CreateRunApiResponse,
  ExecuteRunPayload,
  Output,
  OutputApiResponse,
  Run,
  RunApiResponse,
  ScoreBreakdown,
} from "@/types";
import apiClient from "./apiClient";

function toOutput(data: OutputApiResponse): Output {
  return {
    id: data.id,
    runId: data.run_id,
    modelName: data.model_name,
    outputText: data.output_text,
    responseTimeMs: data.response_time_ms,
    manualScore: data.manual_score,
    autoScore: data.auto_score,
    scoreBreakdown: data.score_breakdown as ScoreBreakdown | null,
    error: data.error ?? null,
  };
}

function toRun(data: RunApiResponse): Run & { outputs: Output[] } {
  return {
    id: data.id,
    promptId: data.prompt_id,
    versionId: data.version_id,
    variableValues: data.variable_values,
    modelsUsed: data.models_used,
    createdAt: data.created_at,
    outputs: data.outputs.map((o) => ({
      id: o.id,
      runId: o.run_id,
      modelName: o.model_name,
      outputText: o.output_text,
      responseTimeMs: o.response_time_ms,
      manualScore: o.manual_score,
      autoScore: o.auto_score,
      scoreBreakdown: o.score_breakdown,
    })),
  };
}

export interface ExecuteRunParams {
  promptId: string;
  versionId: string;
  systemPrompt: string;
  humanPrompt: string;
  variableValues: Record<string, string>;
  models: string[];
  temperature: number;
  maxTokens: number;
}

export async function executeRun(
  params: ExecuteRunParams,
): Promise<{ run: Run; outputs: Output[]; errors: Record<string, string> }> {
  const payload: ExecuteRunPayload = {
    prompt_id: params.promptId,
    version_id: params.versionId,
    system_prompt: params.systemPrompt,
    human_prompt: params.humanPrompt,
    variable_values: params.variableValues,
    models: params.models,
    temperature: params.temperature,
    max_tokens: params.maxTokens,
  };

  const { data } = await apiClient.post<CreateRunApiResponse>("/runs", payload);

  const run: Run = {
    id: data.run_id,
    promptId: params.promptId,
    versionId: params.versionId,
    variableValues: params.variableValues,
    modelsUsed: params.models,
    createdAt: new Date().toISOString(),
  };

  const errors: Record<string, string> = {};
  const outputs = data.outputs.map((raw) => {
    const output = toOutput(raw);
    if (raw.error) {
      errors[output.modelName] = raw.error;
    }
    return output;
  });

  return {
    run,
    outputs,
    errors,
  };
}

export async function getRuns(
  promptId: string,
): Promise<Array<Run & { outputs: Output[] }>> {
  const { data } = await apiClient.get<RunApiResponse[]>(`/runs/${promptId}`);
  return data.map(toRun);
}

export async function updateScore(
  outputId: string,
  score: number,
): Promise<void> {
  await apiClient.patch(`/outputs/${outputId}/score`, { score });
}
