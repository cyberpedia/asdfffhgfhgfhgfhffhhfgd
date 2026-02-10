import type { MCQSubmitResponse } from '@/types/mcq';

export function MCQResults({ result }: { result: MCQSubmitResponse }) {
  return (
    <section className="brutal-card grid gap-2">
      <h2 className="text-2xl font-bold">Submission Review</h2>
      <p>Accepted: {String(result.accepted)}</p>
      <p>Points: {result.points_awarded}</p>
      {result.suspicious.length > 0 ? (
        <ul className="text-sm text-red-700">
          {result.suspicious.map((entry) => (
            <li key={entry.question_id}>{entry.question_id}: {entry.reasons.join(', ')}</li>
          ))}
        </ul>
      ) : <p className="text-sm text-green-700">No suspicious behavior detected.</p>}
    </section>
  );
}
