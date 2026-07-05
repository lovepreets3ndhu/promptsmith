export interface ScoreBreakdown {
  relevance: number;
  clarity: number;
  completeness: number;
  judge_model?: string;
}

export interface Prompt {
  id: string;
  name: string;
  category: string;
  description: string;
  createdAt: string;
  updatedAt: string;
}

export interface PromptVersion {
  id: string;
  promptId: string;
  versionNumber: number;
  tag: string;
  systemPrompt: string;
  humanPrompt: string;
  variables: string[];
  createdAt: string;
}

export interface Run {
  id: string;
  promptId: string;
  versionId: string;
  variableValues: Record<string, string>;
  modelsUsed: string[];
  createdAt: string;
}

export interface Output {
  id: string;
  runId: string;
  modelName: string;
  outputText: string;
  responseTimeMs: number;
  manualScore: number | null;
  autoScore: number | null;
  scoreBreakdown: ScoreBreakdown | null;
  error?: string | null;
}

export interface ModelConfig {
  name: string;
  label: string;
  enabled: boolean;
  temperature: number;
  maxTokens: number;
}

export interface PromptApiResponse {
  id: string;
  name: string;
  category: string;
  description: string;
  created_at: string;
  updated_at: string;
}

export interface PromptVersionApiResponse {
  id: string;
  prompt_id: string;
  version_number: number;
  tag: string;
  system_prompt: string;
  human_prompt: string;
  variables: string[];
  created_at: string;
}

export interface CreatePromptApiResponse {
  prompt: PromptApiResponse;
  version: PromptVersionApiResponse;
}

export interface PromptDetailApiResponse {
  prompt: PromptApiResponse;
  latest_version: PromptVersionApiResponse;
}

export interface SaveVersionApiResponse {
  prompt: PromptApiResponse;
  version: PromptVersionApiResponse;
}

export interface ValidationErrorItem {
  field: string;
  message: string;
}

export interface ValidationErrorResponse {
  errors: ValidationErrorItem[];
}

export interface CreatePromptPayload {
  name: string;
  category: string;
  description: string;
  system_prompt: string;
  human_prompt: string;
}

export interface SaveVersionPayload {
  system_prompt: string;
  human_prompt: string;
  tag?: string;
}

export interface ExecuteRunPayload {
  prompt_id: string;
  version_id: string;
  system_prompt: string;
  human_prompt: string;
  variable_values: Record<string, string>;
  models: string[];
  temperature: number;
  max_tokens: number;
}

export interface OutputApiResponse {
  id: string;
  run_id: string;
  model_name: string;
  output_text: string;
  response_time_ms: number;
  manual_score: number | null;
  auto_score: number | null;
  score_breakdown: ScoreBreakdown | null;
  error?: string | null;
}

export interface CreateRunApiResponse {
  run_id: string;
  outputs: OutputApiResponse[];
}

export interface RunOutputApiResponse {
  id: string;
  run_id: string;
  model_name: string;
  output_text: string;
  response_time_ms: number;
  manual_score: number | null;
  auto_score: number | null;
  score_breakdown: ScoreBreakdown | null;
  created_at: string;
}

export interface RunApiResponse {
  id: string;
  prompt_id: string;
  version_id: string;
  variable_values: Record<string, string>;
  models_used: string[];
  created_at: string;
  outputs: RunOutputApiResponse[];
}

export interface PromptBuilderState {
  promptId?: string;
  versionId?: string;
  systemPrompt: string;
  humanPrompt: string;
  variableValues: Record<string, string>;
}

export interface ExportSnippetPayload {
  system_prompt: string;
  human_prompt: string;
  model: string;
  variable_values: Record<string, string>;
}

export interface ExportSnippetResponse {
  python: string;
  typescript: string;
  curl: string;
}

export interface ExportSnippets {
  python: string;
  typescript: string;
  curl: string;
}
