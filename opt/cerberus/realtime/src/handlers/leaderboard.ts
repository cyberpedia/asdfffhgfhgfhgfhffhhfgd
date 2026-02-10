import type { Server } from 'socket.io';

export interface LeaderboardRow {
  teamId: string;
  teamName: string;
  score: number;
  position: number;
}

export function diffLeaderboard(prev: LeaderboardRow[], next: LeaderboardRow[]): LeaderboardRow[] {
  const p = new Map(prev.map((row) => [row.teamId, row]));
  return next.filter((row) => {
    const old = p.get(row.teamId);
    return !old || old.score !== row.score || old.position !== row.position;
  });
}

export function emitLeaderboardUpdate(
  io: Server,
  previous: LeaderboardRow[],
  next: LeaderboardRow[],
  opts: { frozen: boolean; anonymous: boolean }
): void {
  if (opts.frozen) return;
  const changed = diffLeaderboard(previous, next).map((row) => ({
    ...row,
    teamName: opts.anonymous ? `Team #${Math.abs(hash(row.teamId)) % 999}` : row.teamName,
  }));
  if (changed.length > 0) io.to('leaderboard:global').emit('leaderboard.update', { changed });
}

function hash(value: string): number {
  let h = 0;
  for (let i = 0; i < value.length; i += 1) h = (h * 33) ^ value.charCodeAt(i);
  return h;
}
