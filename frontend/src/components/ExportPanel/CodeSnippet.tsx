import { Copy, Download, Loader2 } from "lucide-react";
import { useCallback, useEffect, useState } from "react";

import { fetchSnippets } from "@/services/exportService";
import type { ExportSnippets } from "@/types";

import type { CodeSnippetProps, SnippetTab } from "./CodeSnippetProps";

const TABS: { id: SnippetTab; label: string }[] = [
  { id: "python", label: "Python" },
  { id: "typescript", label: "TypeScript" },
  { id: "curl", label: "curl" },
];

function tabExtension(tab: SnippetTab): string {
  if (tab === "typescript") return "ts";
  if (tab === "python") return "py";
  return "sh";
}

function CodeSnippet({
  systemPrompt,
  humanPrompt,
  variableValues,
  model = "llama3-70b-8192",
}: CodeSnippetProps) {
  const [activeTab, setActiveTab] = useState<SnippetTab>("python");
  const [snippets, setSnippets] = useState<ExportSnippets | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const loadSnippets = useCallback(async () => {
    if (!systemPrompt.trim() && !humanPrompt.trim()) {
      setSnippets(null);
      return;
    }

    setIsLoading(true);
    setError(null);
    try {
      const result = await fetchSnippets({
        systemPrompt,
        humanPrompt,
        variableValues,
        model,
      });
      setSnippets(result);
    } catch {
      setError("Failed to generate code snippets.");
      setSnippets(null);
    } finally {
      setIsLoading(false);
    }
  }, [systemPrompt, humanPrompt, variableValues, model]);

  useEffect(() => {
    void loadSnippets();
  }, [loadSnippets]);

  const currentCode = snippets ? snippets[activeTab] : "";

  const handleCopy = async () => {
    if (!currentCode) return;
    await navigator.clipboard.writeText(currentCode);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    if (!currentCode) return;
    const blob = new Blob([currentCode], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `prompt-snippet.${tabExtension(activeTab)}`;
    anchor.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="rounded-lg border border-gray-200 bg-white">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-gray-200 px-4 py-2">
        <div className="flex gap-1">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              data-testid={`export-tab-${tab.id}`}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={`rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? "bg-purple-100 text-purple-800"
                  : "text-gray-600 hover:bg-gray-100"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2">
          <button
            data-testid="copy-export-button"
            type="button"
            onClick={() => void handleCopy()}
            disabled={!currentCode || isLoading}
            className="inline-flex items-center gap-1 rounded-md border border-gray-300 px-2 py-1 text-xs font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            <Copy className="h-3.5 w-3.5" />
            {copied ? "Copied!" : "Copy"}
          </button>
          <button
            data-testid="download-export-button"
            type="button"
            onClick={handleDownload}
            disabled={!currentCode || isLoading}
            className="inline-flex items-center gap-1 rounded-md border border-gray-300 px-2 py-1 text-xs font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            <Download className="h-3.5 w-3.5" />
            Download .{tabExtension(activeTab)}
          </button>
        </div>
      </div>

      <div className="relative min-h-[12rem] p-4">
        {isLoading && (
          <div className="absolute inset-0 flex items-center justify-center bg-white/80">
            <Loader2 className="h-6 w-6 animate-spin text-purple-600" />
          </div>
        )}
        {error && (
          <p className="text-sm text-red-600">{error}</p>
        )}
        {!error && (
          <pre
            data-testid="export-code-block"
            className="overflow-auto whitespace-pre-wrap font-mono text-xs text-gray-800"
          >
            <code>{currentCode || "Enter prompts to generate snippets."}</code>
          </pre>
        )}
      </div>
    </div>
  );
}

export default CodeSnippet;
