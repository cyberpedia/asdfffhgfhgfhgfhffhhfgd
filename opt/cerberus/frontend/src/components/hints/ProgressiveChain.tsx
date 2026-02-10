import type { HintItem } from '@/types/hints';

export function ProgressiveChain({ hints, activeHintId }: { hints: HintItem[]; activeHintId?: string }) {
  return (
    <div className="flex items-center gap-2" aria-label="progressive hint chain">
      {hints.map((hint, index) => (
        <div key={hint.id} className="flex items-center gap-2">
          <span className={`w-6 h-6 rounded-full border-2 grid place-items-center text-xs ${activeHintId === hint.id ? 'bg-accent text-white border-accent' : 'border-black dark:border-white'}`}>
            {index + 1}
          </span>
          {index < hints.length - 1 ? <span className="w-4 h-[2px] bg-black dark:bg-white" /> : null}
        </div>
      ))}
    </div>
  );
}
