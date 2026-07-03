import { useSearchParams } from "react-router-dom";

import PromptBuilder from "@/components/PromptBuilder";

function BuilderPage() {
  const [searchParams] = useSearchParams();
  const promptId = searchParams.get("promptId") ?? undefined;

  return (
    <div className="mx-auto max-w-7xl p-6">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Builder</h1>
      <PromptBuilder promptId={promptId} />
    </div>
  );
}

export default BuilderPage;
