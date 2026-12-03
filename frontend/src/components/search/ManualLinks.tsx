import { useQuery } from "@tanstack/react-query";
import { fetchSearchLinks } from "../../api/search";

const GROUP_TITLE: Record<string, string> = {
  archive: "Indeksy i archiwa",
  remembrance: "Pamięć",
  commercial: "Serwisy komercyjne",
};

interface Props {
  personId: string;
}

export default function ManualLinks({ personId }: Props) {
  const { data, isError } = useQuery({
    queryKey: ["search-links", personId],
    queryFn: () => fetchSearchLinks(personId),
  });

  if (isError) {
    return (
      <p className="text-sm text-red-600">
        Nie udało się przygotować linków. Sprawdź, czy backend działa.
      </p>
    );
  }
  if (!data) return null;

  const groups = ["archive", "remembrance", "commercial"];

  return (
    <div className="space-y-3">
      <div>
        <h4 className="text-sm font-semibold text-[var(--color-primary)]">
          Otwórz wyszukiwarkę w przeglądarce
        </h4>
        <p className="text-xs text-gray-500 mt-1">
          Te serwisy nie są odpytywane automatycznie. Link otwiera ich własny formularz.
        </p>
      </div>
      {groups.map((group) => {
        const items = data.filter((link) => link.group === group);
        if (items.length === 0) return null;
        return (
          <div key={group}>
            <p className="text-[11px] uppercase tracking-wide text-gray-400 mb-1">
              {GROUP_TITLE[group] ?? group}
            </p>
            <div className="flex flex-wrap gap-1.5">
              {items.map((link) => (
                <a
                  key={link.id}
                  href={link.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  title={link.note}
                  className="text-xs px-2 py-1 rounded-full border border-gray-200 bg-white text-gray-700 hover:border-[var(--color-primary)] hover:text-[var(--color-primary)]"
                >
                  {link.label}
                </a>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}
