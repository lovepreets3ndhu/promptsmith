import type { VersionListProps } from "./VersionListProps";

function formatDate(iso: string): string {
  return new Date(iso).toLocaleString();
}

function tagBadgeClass(tag: string): string {
  const normalized = tag.trim().toLowerCase();
  if (normalized === "stable") {
    return "bg-green-100 text-green-800";
  }
  if (normalized === "draft") {
    return "bg-gray-100 text-gray-600";
  }
  if (!normalized) {
    return "bg-gray-100 text-gray-500";
  }
  return "bg-purple-100 text-purple-800";
}

function tagLabel(tag: string): string {
  const trimmed = tag.trim();
  return trimmed.length > 0 ? trimmed : "untagged";
}

function VersionList({
  versions,
  activeVersionId,
  onSelect,
  onRestore,
  onTagStable,
}: VersionListProps) {
  if (versions.length === 0) {
    return (
      <p className="text-sm text-gray-500">No saved versions yet.</p>
    );
  }

  return (
    <ul data-testid="version-list" className="divide-y divide-gray-200 rounded-lg border border-gray-200">
      {versions.map((version) => {
        const isActive = version.id === activeVersionId;
        return (
          <li
            key={version.id}
            data-testid={`version-item-${version.versionNumber}`}
            className={`p-3 transition-colors ${
              isActive ? "bg-purple-50" : "bg-white hover:bg-gray-50"
            }`}
          >
            <button
              type="button"
              data-testid={`version-select-${version.versionNumber}`}
              onClick={() => onSelect(version)}
              className={`mb-2 w-full text-left ${
                isActive ? "font-semibold text-purple-900" : "text-gray-900"
              }`}
            >
              <div className="flex flex-wrap items-center gap-1 text-sm">
                <span>v{version.versionNumber} — </span>
                <span
                  data-testid={`version-tag-${version.versionNumber}`}
                  className={`rounded-full px-2 py-0.5 text-xs font-medium ${tagBadgeClass(version.tag)}`}
                >
                  {tagLabel(version.tag)}
                </span>
                <span> — {formatDate(version.createdAt)}</span>
              </div>
            </button>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                data-testid={`restore-version-${version.versionNumber}`}
                onClick={() => onRestore(version)}
                className="rounded-md border border-gray-300 px-2 py-1 text-xs font-medium text-gray-700 hover:bg-gray-100"
              >
                Restore v{version.versionNumber}
              </button>
              {onTagStable && version.tag.trim().toLowerCase() !== "stable" && (
                <button
                  type="button"
                  data-testid={`tag-stable-${version.versionNumber}`}
                  onClick={() => onTagStable(version)}
                  className="rounded-md border border-green-300 px-2 py-1 text-xs font-medium text-green-700 hover:bg-green-50"
                >
                  Tag as stable
                </button>
              )}
            </div>
          </li>
        );
      })}
    </ul>
  );
}

export default VersionList;
