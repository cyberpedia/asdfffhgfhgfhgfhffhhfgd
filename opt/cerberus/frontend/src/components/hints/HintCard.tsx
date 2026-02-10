'use client';

import { useEffect, useState } from 'react';
import type { HintItem, HintState } from '@/types/hints';

interface HintCardProps {
  hint: HintItem;
  state: HintState;
  onUnlock: (hint: HintItem) => void;
  pointsLabel: string;
}

export function HintCard({ hint, state, onUnlock, pointsLabel }: HintCardProps) {
  const [countdown, setCountdown] = useState<number | null>(hint.unlock_after_minutes ? hint.unlock_after_minutes * 60 : null);

  useEffect(() => {
    if (countdown === null || countdown <= 0) return;
    const id = window.setInterval(() => setCountdown((current) => (current ? current - 1 : 0)), 1000);
    return () => window.clearInterval(id);
  }, [countdown]);

  const hintStateClass = {
    locked: 'opacity-50 grayscale border-black/40',
    available: 'border-dashed border-[var(--color-primary,#ff5f00)] animate-pulse-subtle',
    unlocking: 'border-[var(--color-primary,#ff5f00)]',
    unlocked: 'border-green-500 bg-green-50 text-black'
  }[state];

  return (
    <article className={`border-2 rounded p-4 grid gap-2 ${hintStateClass}`}>
      <header className="flex justify-between items-center gap-2">
        <h3 className="font-semibold">Hint #{hint.sequence_order + 1}</h3>
        <span className="text-xs border px-2 py-1">{state}</span>
      </header>

      {state === 'locked' ? (
        <p className="text-sm">{countdown ? `Unlocks in ${countdown}s` : `Complete prerequisites to unlock.`}</p>
      ) : null}
      {hint.unlock_after_attempts ? <p className="text-sm">Available after {hint.unlock_after_attempts} wrong attempts.</p> : null}

      {state === 'unlocked' ? <div className="text-sm">{hint.content ?? 'Unlocked content.'} <strong>Used (-{pointsLabel} pts)</strong></div> : null}

      {state === 'available' || state === 'unlocking' ? (
        <button type="button" className="border-2 p-2 bg-accent text-white disabled:opacity-70" onClick={() => onUnlock(hint)} disabled={state === 'unlocking'}>
          {state === 'unlocking' ? 'Unlocking…' : `Unlock (-${pointsLabel} pts)`}
        </button>
      ) : null}
    </article>
  );
}
