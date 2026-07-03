const VARIABLE_REGEX = /\{\{(\w+)\}\}/g;
const VALID_IDENTIFIER = /^[A-Za-z_]\w*$/;

function escapeHtml(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export function extractVariables(...texts: string[]): string[] {
  const seen = new Set<string>();
  const result: string[] = [];
  for (const text of texts) {
    for (const match of text.matchAll(VARIABLE_REGEX)) {
      const name = match[1];
      if (!VALID_IDENTIFIER.test(name) || seen.has(name)) {
        continue;
      }
      seen.add(name);
      result.push(name);
    }
  }
  return result;
}

export function highlightVariables(text: string): string {
  const escaped = escapeHtml(text);
  return escaped.replace(
    VARIABLE_REGEX,
    '<span class="bg-yellow-200 text-yellow-900 rounded px-0.5">{{$1}}</span>',
  );
}

export function substituteVariables(
  text: string,
  values: Record<string, string>,
): string {
  return text.replace(VARIABLE_REGEX, (_match, name: string) => {
    return values[name] ?? `{{${name}}}`;
  });
}
