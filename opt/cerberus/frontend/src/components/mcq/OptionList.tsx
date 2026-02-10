'use client';

import { useMemo } from 'react';
import type { MCQOption } from '@/types/mcq';

interface OptionListProps {
  options: MCQOption[];
  selected: string[];
  allowMultiple: boolean;
  onChange: (next: string[]) => void;
  showResults?: boolean;
  correctOptionIds?: string[];
}

export function OptionList({ options, selected, allowMultiple, onChange, showResults = false, correctOptionIds = [] }: OptionListProps) {
  const correctSet = useMemo(() => new Set(correctOptionIds), [correctOptionIds]);

  const toggle = (id: string) => {
    if (allowMultiple) {
      const has = selected.includes(id);
      onChange(has ? selected.filter((value) => value !== id) : [...selected, id]);
      return;
    }
    onChange([id]);
  };

  return (
    <fieldset className="grid gap-2" aria-label="answer options">
      <legend className="sr-only">Choose answer options</legend>
      {options.map((option, index) => {
        const isSelected = selected.includes(option.id);
        const isCorrect = correctSet.has(option.id);
        const wrongSelected = showResults && isSelected && !isCorrect;

        const classes = [
          'p-4 rounded border-2 hover:border-neutral-500 transition text-left',
          isSelected ? 'border-[var(--color-primary,#ff5f00)] bg-orange-100/40 dark:bg-orange-500/10' : 'border-black dark:border-white',
          showResults && isCorrect ? 'border-green-500 bg-green-50 text-black' : '',
          wrongSelected ? 'border-red-500 bg-red-50 text-black' : ''
        ].join(' ');

        return (
          <button
            key={option.id}
            type="button"
            className={classes}
            aria-label={`Option ${index + 1}: ${option.text}`}
            aria-pressed={isSelected}
            onClick={() => toggle(option.id)}
            onKeyDown={(event) => {
              const currentButton = event.currentTarget;
              if (event.key === ' ' || event.key === 'Enter') {
                event.preventDefault();
                toggle(option.id);
                return;
              }
              if (event.key === 'ArrowDown' || event.key === 'ArrowRight') {
                event.preventDefault();
                const next = currentButton.parentElement?.querySelectorAll<HTMLButtonElement>('button[aria-label^="Option"]');
                if (!next) return;
                const idx = Array.from(next).indexOf(currentButton);
                next[(idx + 1) % next.length]?.focus();
              }
              if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') {
                event.preventDefault();
                const prev = currentButton.parentElement?.querySelectorAll<HTMLButtonElement>('button[aria-label^="Option"]');
                if (!prev) return;
                const idx = Array.from(prev).indexOf(currentButton);
                prev[(idx - 1 + prev.length) % prev.length]?.focus();
              }
            }}
          >
            <div className="font-medium">{option.text}</div>
            {wrongSelected && option.explanation ? <p className="text-sm mt-1">{option.explanation}</p> : null}
          </button>
        );
      })}
    </fieldset>
  );
}
