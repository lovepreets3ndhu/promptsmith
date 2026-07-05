import { Loader2 } from "lucide-react";

import type { RunButtonProps } from "./RunButtonProps";

function RunButton({ isRunning, disabled, onClick }: RunButtonProps) {
  return (
    <button
      data-testid="run-button"
      type="button"
      onClick={onClick}
      disabled={disabled || isRunning}
      className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-green-600 px-6 py-3 text-base font-semibold text-white hover:bg-green-700 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
    >
      {isRunning ? (
        <>
          <Loader2 className="h-5 w-5 animate-spin" />
          Running...
        </>
      ) : (
        <>Run Prompt ▶</>
      )}
    </button>
  );
}

export default RunButton;
