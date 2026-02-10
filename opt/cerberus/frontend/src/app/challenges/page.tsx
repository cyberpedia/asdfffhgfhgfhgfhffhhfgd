import { ChallengeCard } from '@/components/challenges/challenge-card';

const CHALLENGES = [
  { id: 'warmup', title: 'Warmup Protocols', points: 100, unlocked: true },
  { id: 'forensics', title: 'Forensics Pipeline', points: 200, unlocked: false }
];

export default function ChallengesPage() {
  return (
    <main className="mx-auto max-w-6xl p-6 grid gap-4">
      <h1 className="text-3xl font-bold">Challenge Registry</h1>
      <input aria-label="search challenges" className="border p-2" placeholder="Search (press g)" />
      <section className="grid md:grid-cols-2 gap-4">
        {CHALLENGES.map((challenge) => <ChallengeCard key={challenge.id} {...challenge} />)}
      </section>
    </main>
  );
}
