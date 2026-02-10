'use client';

import { useState } from 'react';

interface HintRule {
  id: string;
  content: string;
  unlockType: 'time' | 'attempts' | 'previous';
  unlockValue: string;
  cost: number;
}

export default function AdminHintConfiguratorPage({ params }: { params: { id: string } }) {
  const [hints, setHints] = useState<HintRule[]>([
    { id: 'h1', content: 'Read protocol docs', unlockType: 'time', unlockValue: '10', cost: 10 },
    { id: 'h2', content: 'Inspect packet payload', unlockType: 'previous', unlockValue: 'h1', cost: 15 }
  ]);

  return (
    <main className="mx-auto max-w-5xl p-6 grid gap-4">
      <h1 className="text-3xl font-bold">Hint Configurator: {params.id}</h1>
      <section className="brutal-card grid gap-3">
        <h2 className="text-xl">Unlock Condition Builder</h2>
        {hints.map((hint, index) => (
          <div key={hint.id} className="border p-3 grid md:grid-cols-5 gap-2 items-center">
            <div>#{index + 1}</div>
            <input className="border p-2" value={hint.content} onChange={(event) => {
              const next = [...hints];
              next[index] = { ...next[index], content: event.target.value };
              setHints(next);
            }} />
            <select className="border p-2" value={hint.unlockType} onChange={(event) => {
              const next = [...hints];
              next[index] = { ...next[index], unlockType: event.target.value as HintRule['unlockType'] };
              setHints(next);
            }}>
              <option value="time">After time</option>
              <option value="attempts">After attempts</option>
              <option value="previous">After previous hint</option>
            </select>
            <input className="border p-2" value={hint.unlockValue} onChange={(event) => {
              const next = [...hints];
              next[index] = { ...next[index], unlockValue: event.target.value };
              setHints(next);
            }} />
            <input className="border p-2" type="number" value={hint.cost} onChange={(event) => {
              const next = [...hints];
              next[index] = { ...next[index], cost: Number(event.target.value) };
              setHints(next);
            }} />
          </div>
        ))}
      </section>

      <section className="brutal-card">
        <h2 className="text-xl">Cost Preview</h2>
        <p>Total potential deduction: {hints.reduce((sum, hint) => sum + hint.cost, 0)} pts</p>
      </section>
    </main>
  );
}
