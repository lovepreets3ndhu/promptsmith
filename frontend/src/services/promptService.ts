import type {
  CreatePromptApiResponse,
  CreatePromptPayload,
  Prompt,
  PromptApiResponse,
  PromptDetailApiResponse,
  PromptVersion,
  PromptVersionApiResponse,
  SaveVersionApiResponse,
  SaveVersionPayload,
} from "@/types";
import apiClient from "./apiClient";

function toPrompt(data: PromptApiResponse): Prompt {
  return {
    id: data.id,
    name: data.name,
    category: data.category,
    description: data.description,
    createdAt: data.created_at,
    updatedAt: data.updated_at,
  };
}

function toPromptVersion(data: PromptVersionApiResponse): PromptVersion {
  return {
    id: data.id,
    promptId: data.prompt_id,
    versionNumber: data.version_number,
    tag: data.tag,
    systemPrompt: data.system_prompt,
    humanPrompt: data.human_prompt,
    variables: data.variables,
    createdAt: data.created_at,
  };
}

export async function createPrompt(
  payload: CreatePromptPayload,
): Promise<{ prompt: Prompt; version: PromptVersion }> {
  const { data } = await apiClient.post<CreatePromptApiResponse>(
    "/prompts",
    payload,
  );
  return {
    prompt: toPrompt(data.prompt),
    version: toPromptVersion(data.version),
  };
}

export async function getPrompt(
  promptId: string,
): Promise<{ prompt: Prompt; latestVersion: PromptVersion }> {
  const { data } = await apiClient.get<PromptDetailApiResponse>(
    `/prompts/${promptId}`,
  );
  return {
    prompt: toPrompt(data.prompt),
    latestVersion: toPromptVersion(data.latest_version),
  };
}

export async function saveVersion(
  promptId: string,
  payload: SaveVersionPayload,
): Promise<{ prompt: Prompt; version: PromptVersion }> {
  const { data } = await apiClient.put<SaveVersionApiResponse>(
    `/prompts/${promptId}/versions`,
    payload,
  );
  return {
    prompt: toPrompt(data.prompt),
    version: toPromptVersion(data.version),
  };
}

export async function getVersions(promptId: string): Promise<PromptVersion[]> {
  const { data } = await apiClient.get<PromptVersionApiResponse[]>(
    `/prompts/${promptId}/versions`,
  );
  return data.map(toPromptVersion);
}

export async function getAllPrompts(): Promise<Prompt[]> {
  const { data } = await apiClient.get<PromptApiResponse[]>("/prompts");
  return data.map(toPrompt);
}

export async function deletePrompt(promptId: string): Promise<void> {
  await apiClient.delete(`/prompts/${promptId}`);
}

export async function updateVersionTag(
  promptId: string,
  versionId: string,
  tag: string,
): Promise<PromptVersion> {
  const { data } = await apiClient.patch<PromptVersionApiResponse>(
    `/prompts/${promptId}/versions/${versionId}/tag`,
    { tag },
  );
  return toPromptVersion(data);
}
