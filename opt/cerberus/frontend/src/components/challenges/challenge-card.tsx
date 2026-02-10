import Link from 'next/link';

export interface ChallengeCardProps {
  id: string;
  title: string;
  points: number;
  unlocked: boolean;
}

export function ChallengeCard({ id, title, points, unlocked }: ChallengeCardProps) {
  return (
    <article className="brutal-card">
      <h2 className="text-xl font-semibold">{title}</h2>
      <p>{points} pts</p>
      <p aria-live="polite">{unlocked ? 'Unlocked' : 'Locked'}</p>
      <Link href={`/challenges/${id}`} className="underline">Open</Link>
    </article>
  );
}
