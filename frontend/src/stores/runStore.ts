import { create } from "zustand";

import {
  executeRun,
  type ExecuteRunParams,
  updateScore,
} from "@/services/runService";
import type { Output, Run } from "@/types";

interface RunStoreState {
  currentRun: Run | null;
  outputs: Output[];
  isRunning: boolean;
  error: string | null;
  runCount: number;
  runningModels: string[];
  outputErrors: Record<string, string>;
  executeRun: (params: ExecuteRunParams) => Promise<void>;
  updateOutputScore: (outputId: string, score: number) => Promise<void>;
  setOutputError: (modelName: string, error: string | null) => void;
  clearRun: () => void;
}

export const useRunStore = create<RunStoreState>((set) => ({
  currentRun: null,
  outputs: [],
  isRunning: false,
  error: null,
  runCount: 0,
  runningModels: [],
  outputErrors: {},

  executeRun: async (params) => {
    set((state) => ({
      isRunning: true,
      error: null,
      runningModels: params.models,
      outputErrors: Object.fromEntries(
        Object.entries(state.outputErrors).filter(
          ([key]) => !params.models.includes(key),
        ),
      ),
    }));
    try {
      const { run, outputs, errors } = await executeRun(params);
      set((state) => {
        const isPartialRetry =
          params.models.length === 1 &&
          state.outputs.some((o) => o.modelName === params.models[0]);

        const mergedOutputs = isPartialRetry
          ? state.outputs.map(
              (existing) =>
                outputs.find((o) => o.modelName === existing.modelName) ??
                existing,
            )
          : outputs;

        const mergedErrors: Record<string, string> = isPartialRetry
          ? {
              ...Object.fromEntries(
                Object.entries(state.outputErrors).filter(
                  ([key]) => !params.models.includes(key),
                ),
              ),
              ...errors,
            }
          : errors;

        return {
          currentRun: run,
          outputs: mergedOutputs,
          isRunning: false,
          runningModels: [],
          runCount: isPartialRetry ? state.runCount : state.runCount + 1,
          outputErrors: mergedErrors,
        };
      });
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Failed to execute run";
      set({
        error: message,
        isRunning: false,
        runningModels: [],
        outputErrors: Object.fromEntries(
          params.models.map((model) => [model, message]),
        ),
      });
    }
  },

  updateOutputScore: async (outputId, score) => {
    set((state) => ({
      outputs: state.outputs.map((o) =>
        o.id === outputId ? { ...o, manualScore: score } : o,
      ),
    }));
    try {
      await updateScore(outputId, score);
    } catch {
      // Keep optimistic UI update when persistence fails (e.g. mocked E2E runs).
    }
  },

  setOutputError: (modelName, error) => {
    set((state) => ({
      outputErrors: error
        ? { ...state.outputErrors, [modelName]: error }
        : Object.fromEntries(
            Object.entries(state.outputErrors).filter(
              ([key]) => key !== modelName,
            ),
          ),
    }));
  },

  clearRun: () => {
    set({
      currentRun: null,
      outputs: [],
      error: null,
      runningModels: [],
      outputErrors: {},
    });
  },
}));
