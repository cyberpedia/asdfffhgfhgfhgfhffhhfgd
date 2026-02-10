'use client';

import { useMemo, useState } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { toast } from 'sonner';
import { api } from '@/lib/api-client';
import { HintCard } from '@/components/hints/HintCard';
import { HintUnlockConfirm } from '@/components/hints/HintUnlockConfirm';
import { ProgressiveChain } from '@/components/hints/ProgressiveChain';
import type { HintItem, HintListResponse, HintState } from '@/types/hints';

interface HintSystemProps {
  challengeId: string;
  challengeStatus: 'locked' | 'unlocked' | 'solved';
}

export function HintSystem({ challengeId, challengeStatus }: HintSystemProps) {
  const [confirmHint, setConfirmHint] = useState<HintItem | null>(null);
  const [unlockingId, setUnlockingId] = useState<string | null>(null);
  const [unlockedHints, setUnlockedHints] = useState<Record<string, string>>({});

  const hintsQuery = useQuery({
    queryKey: ['hints', challengeId],
    queryFn: async () => {
      const response = await api.get<HintListResponse>(`/api/v1/challenges/${challengeId}/hints`, { params: { user_id: 'demo-user', attempt_count: 0 } });
      return response.data.hints;
    }
  });

  const unlockMutation = useMutation({
    mutationFn: async (hint: HintItem) => {
      const response = await api.post<{ hint_id: string; content: string }>(`/api/v1/hints/${hint.id}/unlock`, null, { params: { challenge_id: challengeId, user_id: 'demo-user' } });
      return response.data;
    },
    onSuccess: (data) => {
      setUnlockedHints((state) => ({ ...state, [data.hint_id]: data.content }));
      toast.success('Hint unlocked');
    },
    onSettled: () => {
      setUnlockingId(null);
      setConfirmHint(null);
    }
  });

  const hints = hintsQuery.data ?? [];

  const states = useMemo(() => {
    const map: Record<string, HintState> = {};
    for (const hint of hints) {
      if (unlockedHints[hint.id]) {
        map[hint.id] = 'unlocked';
      } else if (unlockingId === hint.id) {
        map[hint.id] = 'unlocking';
      } else {
        map[hint.id] = 'available';
      }
    }
    if (challengeStatus === 'locked') {
      for (const hint of hints) {
        if (map[hint.id] !== 'unlocked') map[hint.id] = 'locked';
      }
    }
    return map;
  }, [challengeStatus, hints, unlockedHints, unlockingId]);

  return (
    <section className="grid gap-3">
      <header className="flex justify-between items-center gap-2 brutal-card">
        <h2 className="text-2xl font-bold">Hint System</h2>
        <span className="text-xs border px-2 py-1">Hints cost 10 points each</span>
      </header>

      <ProgressiveChain hints={hints} activeHintId={unlockingId ?? undefined} />

      {hints.map((hint) => (
        <HintCard
          key={hint.id}
          hint={{ ...hint, content: unlockedHints[hint.id] }}
          state={states[hint.id]}
          pointsLabel={hint.cost}
          onUnlock={(selectedHint) => setConfirmHint(selectedHint)}
        />
      ))}

      <HintUnlockConfirm
        open={Boolean(confirmHint)}
        cost={confirmHint?.cost ?? '0'}
        onCancel={() => setConfirmHint(null)}
        onConfirm={() => {
          if (!confirmHint) return;
          setUnlockingId(confirmHint.id);
          unlockMutation.mutate(confirmHint);
        }}
      />
    </section>
  );
}
