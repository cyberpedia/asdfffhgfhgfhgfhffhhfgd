import { AnonymousBadge } from '@/components/challenges/AnonymousBadge';
import { StealthOverlay } from '@/components/challenges/StealthOverlay';
import type { SolveEntry } from '@/types/solves';

interface SolveVisibilityPanelProps {
  solves: SolveEntry[];
  mode: 'full' | 'anonymous' | 'stealth';
  currentUserTeamId: string;
}

export function SolveVisibilityPanel({ solves, mode, currentUserTeamId }: SolveVisibilityPanelProps) {
  if (mode === 'stealth') {
    return <StealthOverlay solveCount={solves.length} />;
  }

  const firstBlood = solves[0]?.teamId;

  return (
    <section className="brutal-card overflow-x-auto">
      <table className="w-full text-left">
        <thead>
          <tr>
            <th className="p-2">Team</th>
            <th className="p-2">Solved At</th>
            <th className="p-2">Badge</th>
          </tr>
        </thead>
        <tbody>
          {solves.map((solve) => (
            <tr key={`${solve.teamId}-${solve.solvedAt}`} className={solve.teamId === currentUserTeamId ? 'bg-orange-100/40 dark:bg-orange-500/10' : ''}>
              <td className="p-2">
                {mode === 'anonymous' ? <AnonymousBadge teamId={solve.teamId} /> : solve.teamName}
              </td>
              <td className="p-2">{new Date(solve.solvedAt).toLocaleString()}</td>
              <td className="p-2">{solve.teamId === firstBlood ? '🏆 First Blood' : ''}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
