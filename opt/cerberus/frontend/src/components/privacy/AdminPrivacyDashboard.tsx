'use client';

import { useState } from 'react';

export function AdminPrivacyDashboard() {
  const [mode, setMode] = useState<'full' | 'anonymous' | 'stealth' | 'delayed'>('anonymous');
  const [revealTime, setRevealTime] = useState('');

  return (
    <section className="brutal-card grid gap-3">
      <h2 className="text-xl font-bold">Privacy Dashboard</h2>
      <label className="grid gap-1">
        Mode selector
        <select className="border p-2" value={mode} onChange={(event) => setMode(event.target.value as typeof mode)}>
          <option value="full">Full</option>
          <option value="anonymous">Anonymous</option>
          <option value="stealth">Stealth</option>
          <option value="delayed">Delayed</option>
        </select>
      </label>
      <label className="grid gap-1">
        Reveal time scheduler
        <input type="datetime-local" className="border p-2" value={revealTime} onChange={(event) => setRevealTime(event.target.value)} />
      </label>
      <p className="text-sm">Retention status: sessions 30d • solves 2y anonymized • audit 7y archived.</p>
    </section>
  );
}
