import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";

import { getAllPrompts } from "@/services/promptService";
import type { Prompt } from "@/types";

function Library() {
  const navigate = useNavigate();
  const [prompts, setPrompts] = useState<Prompt[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadPrompts = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await getAllPrompts();
      setPrompts(data);
    } catch {
      setError("Failed to load prompts.");
      setPrompts([]);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadPrompts();
  }, [loadPrompts]);

  const categories = useMemo(() => {
    const cats = new Set<string>();
    for (const prompt of prompts) {
      if (prompt.category.trim()) {
        cats.add(prompt.category.trim());
      }
    }
    return Array.from(cats).sort();
  }, [prompts]);

  const filteredPrompts = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();
    const category = categoryFilter.trim().toLowerCase();
    return prompts.filter((prompt) => {
      const matchesSearch =
        !query || prompt.name.toLowerCase().includes(query);
      const matchesCategory =
        !category || prompt.category.toLowerCase() === category;
      return matchesSearch && matchesCategory;
    });
  }, [prompts, searchQuery, categoryFilter]);

  const handleOpenPrompt = (promptId: string) => {
    navigate(`/builder?promptId=${promptId}`);
  };

  if (isLoading) {
    return <p className="text-sm text-gray-500">Loading prompts...</p>;
  }

  if (error) {
    return <p className="text-sm text-red-600">{error}</p>;
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-4">
        <div className="min-w-[12rem] flex-1">
          <label className="mb-1 block text-xs font-medium text-gray-600">
            Search
          </label>
          <input
            data-testid="search-input"
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by name..."
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </div>
        <div className="min-w-[10rem]">
          <label className="mb-1 block text-xs font-medium text-gray-600">
            Category
          </label>
          <select
            data-testid="category-filter"
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="">All categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </div>
      </div>

      {prompts.length === 0 && (
        <div
          data-testid="library-empty-state"
          className="rounded-lg border border-dashed border-gray-300 bg-gray-50 p-8 text-center text-sm text-gray-500"
        >
          No prompts saved yet. Create one in the Builder.
        </div>
      )}

      {prompts.length > 0 && filteredPrompts.length === 0 && (
        <div
          data-testid="library-empty-state"
          className="rounded-lg border border-dashed border-gray-300 bg-gray-50 p-8 text-center text-sm text-gray-500"
        >
          No prompts match your search.
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {filteredPrompts.map((prompt) => (
          <button
            key={prompt.id}
            data-testid="prompt-card"
            type="button"
            onClick={() => handleOpenPrompt(prompt.id)}
            className="rounded-lg border border-gray-200 bg-white p-4 text-left transition-colors hover:border-purple-300 hover:bg-purple-50"
          >
            <h3 className="font-semibold text-gray-900">{prompt.name}</h3>
            {prompt.category && (
              <span className="mt-1 inline-block rounded bg-gray-100 px-2 py-0.5 text-xs text-gray-600">
                {prompt.category}
              </span>
            )}
            {prompt.description && (
              <p className="mt-2 line-clamp-2 text-sm text-gray-600">
                {prompt.description}
              </p>
            )}
          </button>
        ))}
      </div>
    </div>
  );
}

export default Library;
