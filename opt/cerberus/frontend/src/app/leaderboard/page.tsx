'use client';

import { useEffect, useState } from 'react';

interface ScoreEntry {
  team: string;
  score: number;
}

export default function LeaderboardPage() {
  const [rows, setRows] = useState<ScoreEntry[]>([{ team: 'cerberus-red', score: 1200 }]);

  useEffect(() => {
    const timer = setInterval(() => {
      setRows((current) => current.map((row) => ({ ...row, score: row.score + 1 })));
    }, 5000);
    return () => clearInterval(timer);
  }, []);

  return (
    <main className="mx-auto max-w-4xl p-6 grid gap-4">
      <h1 className="text-3xl font-bold">Leaderboard (Realtime)</h1>
      <ul className="brutal-card" aria-live="polite">
        {rows.map((row) => <li key={row.team}>{row.team}: {row.score}</li>)}
      </ul>
    </main>
  );
}
