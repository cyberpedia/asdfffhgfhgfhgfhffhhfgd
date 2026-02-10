export function StealthOverlay({ solveCount }: { solveCount: number }) {
  return (
    <div className="brutal-card bg-black text-white">
      Multiple teams solved this challenge ({solveCount}). Details hidden until event end.
    </div>
  );
}
