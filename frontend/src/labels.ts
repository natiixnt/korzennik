export const SOURCE_LABELS: Record<string, string> = {
  sample: "Przykładowy indeks",
  familysearch: "FamilySearch",
  wikitree: "WikiTree",
};

export function sourceLabel(name: string): string {
  return SOURCE_LABELS[name] ?? name;
}
