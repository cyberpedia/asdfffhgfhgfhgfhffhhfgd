interface PrivacyIndicatorsProps {
  mode: 'full' | 'anonymous' | 'stealth' | 'delayed';
  delayedMinutes?: number;
}

export function PrivacyIndicators({ mode, delayedMinutes = 15 }: PrivacyIndicatorsProps) {
  return (
    <div className="grid gap-2">
      {mode === 'anonymous' ? <div className="brutal-card">Anonymous Mode Active: team identities are masked.</div> : null}
      {mode === 'stealth' ? <div className="brutal-card">Stealth Mode Active: solve details hidden until reveal.</div> : null}
      {mode === 'delayed' ? <div className="brutal-card">Scoreboard Frozen: updates released every {delayedMinutes} minutes.</div> : null}
    </div>
  );
}
