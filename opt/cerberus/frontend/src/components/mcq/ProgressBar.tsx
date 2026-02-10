interface ProgressBarProps {
  current: number;
  total: number;
}

export function ProgressBar({ current, total }: ProgressBarProps) {
  const percent = total === 0 ? 0 : Math.round(((current + 1) / total) * 100);
  return (
    <div className="grid gap-1" aria-label="question progress">
      <div className="text-sm">Question {current + 1}/{total}</div>
      <div className="h-2 border-2 border-black dark:border-white">
        <div className="h-full bg-accent" style={{ width: `${percent}%` }} />
      </div>
    </div>
  );
}
