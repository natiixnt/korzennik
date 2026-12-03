interface Props {
  onAdd: () => void;
  onLoadDemo: () => void;
  demoLoading?: boolean;
  demoError?: string | null;
}

export default function EmptyCanvas({ onAdd, onLoadDemo, demoLoading, demoError }: Props) {
  return (
    <div className="h-full flex items-center justify-center bg-[var(--color-bg)] px-6">
      <div className="max-w-md text-center">
        <p className="text-xs uppercase tracking-[0.2em] text-[var(--color-secondary)] mb-2">
          Korzennik
        </p>
        <h2 className="text-2xl font-semibold text-[var(--color-primary)]">
          Zacznij drzewo
        </h2>
        <p className="mt-2 text-sm text-gray-500 leading-relaxed">
          Dodaj osobę ręcznie albo wczytaj przykładową rodzinę Wiśniewskich.
          Nazwiska w przykładzie mają łacińskie, niemieckie i żeńskie formy, żeby widać było dopasowanie.
        </p>
        <div className="mt-6 flex flex-col sm:flex-row gap-2 justify-center">
          <button
            onClick={onLoadDemo}
            disabled={demoLoading}
            className="px-4 py-2 rounded-lg bg-[var(--color-primary)] text-white text-sm font-medium hover:bg-[var(--color-primary-light)] disabled:opacity-50"
          >
            {demoLoading ? "Wczytywanie…" : "Wczytaj przykładową rodzinę"}
          </button>
          <button
            onClick={onAdd}
            className="px-4 py-2 rounded-lg border border-gray-300 text-sm text-gray-700 hover:bg-white"
          >
            Dodaj pierwszą osobę
          </button>
        </div>
        {demoError && <p className="mt-3 text-sm text-red-600">{demoError}</p>}
        <p className="mt-4 text-xs text-gray-400">
          Prawy przycisk na płótnie też dodaje osobę.
        </p>
      </div>
    </div>
  );
}
