export type CompareItem = { slug: string; name: string };

const KEY = "lumira_compare";

export function readCompare(): CompareItem[] {
  if (typeof window === "undefined") return [];
  try {
    const parsed = JSON.parse(window.localStorage.getItem(KEY) ?? "[]");
    if (!Array.isArray(parsed)) return [];
    return parsed
      .filter((item) => item && typeof item.slug === "string" && typeof item.name === "string")
      .slice(0, 3);
  } catch {
    return [];
  }
}

export function toggleCompare(item: CompareItem): CompareItem[] {
  if (typeof window === "undefined") return [];
  const current = readCompare();
  const exists = current.some((entry) => entry.slug === item.slug);
  const next = exists
    ? current.filter((entry) => entry.slug !== item.slug)
    : [...current, item].slice(0, 3);
  window.localStorage.setItem(KEY, JSON.stringify(next));
  window.dispatchEvent(new Event("pp-compare"));
  return next;
}

export function clearCompare(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(KEY);
  window.dispatchEvent(new Event("pp-compare"));
}
