'use client';

interface HintUnlockConfirmProps {
  open: boolean;
  cost: string;
  onCancel: () => void;
  onConfirm: () => void;
}

export function HintUnlockConfirm({ open, cost, onCancel, onConfirm }: HintUnlockConfirmProps) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 bg-black/60 z-50 grid place-items-center p-4" role="dialog" aria-modal="true" aria-label="Confirm hint unlock">
      <div className="bg-white dark:bg-black border-2 border-black dark:border-white p-4 max-w-sm w-full grid gap-3">
        <h3 className="text-xl font-bold">Unlock Hint?</h3>
        <p>This will deduct <strong>{cost}</strong> points.</p>
        <div className="flex gap-2 justify-end">
          <button type="button" className="border p-2" onClick={onCancel}>Cancel</button>
          <button type="button" className="border-2 p-2 bg-accent text-white" onClick={onConfirm}>Unlock</button>
        </div>
      </div>
    </div>
  );
}
