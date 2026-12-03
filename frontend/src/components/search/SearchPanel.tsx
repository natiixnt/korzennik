import { useConfirmMatch, useRejectMatch, useSearchResults, useSearchStatus, useTriggerSearch } from "../../hooks/useSearch";
import { sourceLabel } from "../../labels";
import ManualLinks from "./ManualLinks";
import MatchCard from "./MatchCard";

interface Props {
  personId: string | null;
  personName?: string;
}

export default function SearchPanel({ personId, personName }: Props) {
  const trigger = useTriggerSearch();
  const { data: status } = useSearchStatus(personId);
  const { data: results } = useSearchResults(personId);
  const confirm = useConfirmMatch();
  const reject = useRejectMatch();

  if (!personId) {
    return (
      <div className="p-6 text-center text-gray-500">
        Wybierz osobę, aby porównać zapisy i otworzyć wyszukiwarki.
      </div>
    );
  }

  const isSearching = status?.some(
    (t) => t.status === "queued" || t.status === "running"
  );

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold">
          Wyniki dla: {personName ?? personId}
        </h3>
        <button
          onClick={() => trigger.mutate({ personId })}
          disabled={isSearching || trigger.isPending}
          className="px-4 py-2 bg-[var(--color-primary)] text-white rounded-md hover:bg-[var(--color-primary-light)] transition-colors disabled:opacity-50"
        >
          {isSearching ? "Szukanie…" : "Szukaj"}
        </button>
      </div>

      {/* Search status */}
      {status && status.length > 0 && (
        <div className="flex gap-2 flex-wrap">
          {status.map((task) => (
            <div
              key={task.id}
              className={`text-xs px-2 py-1 rounded-full ${
                task.status === "completed"
                  ? "bg-green-100 text-green-700"
                  : task.status === "running"
                  ? "bg-yellow-100 text-yellow-700"
                  : task.status === "failed"
                  ? "bg-red-100 text-red-700"
                  : "bg-gray-100 text-gray-600"
              }`}
            >
              {sourceLabel(task.source_name)}: {task.status === "skipped" ? "pominięte" : task.status === "completed" ? "gotowe" : task.status === "failed" ? "błąd" : task.status === "running" ? "w toku" : task.status}
              {task.result_count > 0 && ` (${task.result_count})`}
              {task.error_message ? `: ${task.error_message}` : ""}
            </div>
          ))}
        </div>
      )}

      {/* Results */}
      {results && results.length > 0 ? (
        <div className="space-y-3">
          {results.map((match) => (
            <MatchCard
              key={match.id}
              match={match}
              onConfirm={(id) => confirm.mutate(id)}
              onReject={(id) => reject.mutate(id)}
            />
          ))}
        </div>
      ) : (
        !isSearching && (
          <p className="text-gray-500 text-center py-4">
            Brak wyników powyżej progu. Szukanie sprawdza przykładowy indeks, WikiTree i FamilySearch (gdy jest klucz).
          </p>
        )
      )}

      {trigger.isError && (
        <p className="text-sm text-red-600">
          Wyszukiwanie nie wystartowało. Sprawdź, czy backend działa i czy osoba ma nazwisko.
        </p>
      )}

      <ManualLinks personId={personId} />
    </div>
  );
}
