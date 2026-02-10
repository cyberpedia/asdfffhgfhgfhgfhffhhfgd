import dynamic from 'next/dynamic';
import { HintSystem } from '@/components/hints/HintSystem';
import { MCQChallenge } from '@/components/mcq/MCQChallenge';
import { SolveVisibilityPanel } from '@/components/challenges/SolveVisibilityPanel';
import { GDPRControls } from '@/components/privacy/GDPRControls';
import { PrivacyIndicators } from '@/components/privacy/PrivacyIndicators';

const MonacoEditor = dynamic(() => import('@monaco-editor/react'), { ssr: false });

export default function ChallengeDetailPage({ params }: { params: { id: string } }) {
  return (
    <main className="mx-auto max-w-6xl p-6 grid gap-4">
      <h1 className="text-3xl font-bold">Challenge: {params.id}</h1>
      <PrivacyIndicators mode="anonymous" delayedMinutes={15} />

      <MCQChallenge challengeId={params.id} config={{ timeLimit: 300, allowMultiple: true }} />

      <section className="grid md:grid-cols-2 gap-4">
        <HintSystem challengeId={params.id} challengeStatus="unlocked" />
        <div className="grid gap-4">
          <div className="brutal-card">Attachments and terminal placeholder.</div>
          <SolveVisibilityPanel
            mode="anonymous"
            currentUserTeamId="team-a"
            solves={[
              { teamId: 'team-a', teamName: 'Alpha', solvedAt: new Date().toISOString() },
              { teamId: 'team-b', teamName: 'Beta', solvedAt: new Date(Date.now() - 1000 * 60).toISOString() }
            ]}
          />
          <GDPRControls />
        </div>
      </section>

      <section className="brutal-card">
        <h2 className="text-xl">Code Submission</h2>
        <MonacoEditor height="260px" language="python" defaultValue={'print("flag")'} options={{ minimap: { enabled: false } }} />
      </section>
    </main>
  );
}
