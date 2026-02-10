'use client';

import ReactMarkdown from 'react-markdown';
import { useState } from 'react';
import { OptionList } from '@/components/mcq/OptionList';
import type { MCQQuestion } from '@/types/mcq';

interface QuestionCardProps {
  question: MCQQuestion;
  selectedOptionIds: string[];
  allowMultiple: boolean;
  onChange: (optionIds: string[]) => void;
  showResults?: boolean;
  correctOptionIds?: string[];
}

export function QuestionCard({ question, selectedOptionIds, allowMultiple, onChange, showResults, correctOptionIds }: QuestionCardProps) {
  const [openImage, setOpenImage] = useState(false);

  return (
    <section className="brutal-card grid gap-4" aria-describedby={`question-${question.id}`}>
      <div id={`question-${question.id}`} className="text-lg font-medium leading-relaxed prose dark:prose-invert max-w-none">
        <ReactMarkdown>{question.text}</ReactMarkdown>
      </div>

      {question.codeSnippet ? (
        <pre className="bg-[var(--color-surface-elevated)] text-neutral-100 p-4 rounded font-mono text-sm overflow-x-auto">
          <code>{question.codeSnippet}</code>
        </pre>
      ) : null}

      {question.imageUrl ? (
        <>
          <button type="button" className="underline text-left" onClick={() => setOpenImage(true)}>Open question image</button>
          {openImage ? (
            <div className="fixed inset-0 z-50 bg-black/70 grid place-items-center p-4" role="dialog" aria-modal="true">
              <div className="bg-white dark:bg-black p-3 border-2 border-black dark:border-white max-w-3xl w-full">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={question.imageUrl} alt="Question illustration" className="w-full h-auto" />
                <button type="button" className="mt-3 border p-2" onClick={() => setOpenImage(false)}>Close</button>
              </div>
            </div>
          ) : null}
        </>
      ) : null}

      <OptionList
        options={question.options}
        selected={selectedOptionIds}
        allowMultiple={allowMultiple}
        onChange={onChange}
        showResults={showResults}
        correctOptionIds={correctOptionIds}
      />
    </section>
  );
}
