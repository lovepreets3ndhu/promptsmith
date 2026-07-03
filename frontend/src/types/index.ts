export interface ScoreBreakdown {
  relevance: number;
  clarity: number;
  completeness: number;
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
